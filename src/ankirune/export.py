"""Compile the authoring model into one portable Anki note type."""
from __future__ import annotations

from collections import Counter
from contextlib import closing
from hashlib import sha256
from html import escape
from importlib.resources import files
from itertools import count
import json
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
from time import time
from zipfile import ZIP_DEFLATED, ZipFile

import genanki

from .cards import Card, Deck, Mutation, ProceduralCard, Question, Recall, Step
from .content import Assets


def model() -> genanki.Model:
    resources = files("ankirune").joinpath("templates")
    script = resources.joinpath("review.js").read_text(encoding="utf-8")
    template = (
        '<main id="ankirune" data-side="SIDE" data-id="{{Identity}}">'
        '<div class="problem">{{Prompt}}</div><div class="state"></div>'
        '<section class="interaction"></section><template>{{Review}}</template></main>'
        '<script>' + script + '</script>'
    )
    return genanki.Model(
        1618569201, "Ankirune",
        fields=[{"name": name} for name in ("Prompt", "Review", "Identity")],
        templates=[{"name": "Review", "qfmt": template.replace("SIDE", "front", 1),
                    "afmt": template.replace("SIDE", "back", 1)}],
        css=resources.joinpath("review.css").read_text(encoding="utf-8"),
    )


def mutations(updates: list[Mutation], assets: Assets) -> str:
    fragments = []
    for update in updates:
        key = "" if update.key is None else f' data-key="{escape(update.key)}"'
        content = assets.render(update.content) if update.action == "reveal" else ""
        fragments.append(f'<div data-action="{update.action}"{key}>{content}</div>')
    return "".join(fragments)


def step_html(step: Step, assets: Assets, standalone: bool) -> str:
    interaction = step.interaction
    choices = [assets.render(choice) for choice in interaction.choices]
    if len(set(choices)) != len(choices):
        raise ValueError(f"Duplicate choices for {interaction.question!r}")
    prompt = "" if standalone else assets.render(interaction.question)
    options = "".join(f"<div>{choice}</div>" for choice in choices)
    feedback = "".join(f"<div>{assets.render(item)}</div>" for item in step.explanations)
    updates = mutations(step.updates, assets)
    return (f'<article><div class="ask">{prompt}</div><div class="choices">{options}</div>'
            f'<div class="explanation">{feedback}</div><div class="updates">{updates}</div></article>')


def compile_card(item: Card, assets: Assets) -> tuple[str, str, str]:
    if isinstance(item, Recall):
        return "recall", assets.render(item.question), f'<div class="answer">{assets.render(item.answer)}</div>'
    if isinstance(item, Question):
        return "mcq", assets.render(item.question), step_html(Step(item), assets, True)
    if not isinstance(item, ProceduralCard) or not item.steps:
        raise ValueError("A procedural card requires at least one ask()")
    body = f'<div class="initial">{mutations(item.initial, assets)}</div>'
    body += "".join(step_html(step, assets, False) for step in item.steps)
    return "procedure", assets.render(item.problem), body


def write_package(decks: tuple[Deck, ...], path: Path) -> None:
    note_type = model()
    # Stage everything on the destination filesystem so failed exports preserve an existing deck.
    with TemporaryDirectory(dir=path.parent) as directory:
        assets = Assets(Path(directory))
        output = []
        for authored in decks:
            if not authored.cards:
                raise ValueError(f"Deck {authored.name!r} is empty")
            deck_id = int.from_bytes(sha256(authored.name.encode()).digest()[:6], "big")
            target = genanki.Deck(deck_id, authored.name)
            occurrences: Counter[tuple[str, str]] = Counter()
            easy, good = authored.thresholds
            for position, item in enumerate(authored.cards, start=1):
                kind, prompt, body = compile_card(item, assets)
                occurrences[kind, prompt] += 1
                identity = genanki.guid_for(json.dumps(
                    ["ankirune", authored.name, kind, prompt, occurrences[kind, prompt]]
                ))
                token = sha256(identity.encode()).hexdigest()
                review = f'<div data-kind="{kind}" data-easy="{easy}" data-good="{good}">{body}</div>'
                target.add_note(genanki.Note(model=note_type, fields=[prompt, review, token],
                                             guid=identity, due=position))
            output.append(target)
        archive = Path(directory) / "output.apkg"
        database = Path(directory) / "collection.anki2"
        with closing(sqlite3.connect(database)) as connection:
            timestamp = time()
            genanki.Package(output).write_to_db(connection.cursor(), timestamp, count(int(timestamp * 1000)))
            connection.commit()
        with ZipFile(archive, "w", compression=ZIP_DEFLATED) as bundle:
            bundle.write(database, database.name)
            manifest = {}
            for index, (name, asset) in enumerate(assets.files.items()):
                manifest[str(index)] = name
                bundle.write(asset, str(index))
            bundle.writestr("media", json.dumps(manifest))
        archive.replace(path)
