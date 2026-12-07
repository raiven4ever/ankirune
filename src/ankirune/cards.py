"""Public builders for cards, decks, and packages."""
from __future__ import annotations

from dataclasses import dataclass, field
from math import isfinite
from pathlib import Path

from .content import Content, nonempty


@dataclass(frozen=True)
class Recall:
    question: Content
    answer: Content


def recall(question: Content, answer: Content) -> Recall:
    return Recall(question, answer)


@dataclass(frozen=True)
class Question:
    question: Content
    choices: tuple[Content, ...]


def mcq(question: Content, correct: Content, *wrong: Content) -> Question:
    if not wrong:
        raise ValueError("Supply at least one distractor after the correct answer")
    return Question(question, (correct, *wrong))


@dataclass(frozen=True)
class Mutation:
    action: str
    key: str | None = None
    content: Content | None = None


@dataclass
class Step:
    interaction: Question
    updates: list[Mutation] = field(default_factory=list)
    explanations: list[Content] = field(default_factory=list)


class ProceduralCard:
    def __init__(self, problem: Content):
        self.problem = problem
        self.initial: list[Mutation] = []
        self.steps: list[Step] = []
        self._keys: set[str] = set()

    @property
    def _updates(self) -> list[Mutation]:
        return self.steps[-1].updates if self.steps else self.initial

    def ask(self, question: Content, correct: Content, *wrong: Content) -> ProceduralCard:
        self.steps.append(Step(mcq(question, correct, *wrong)))
        return self

    def reveal(self, content: Content, key: str | None = None) -> ProceduralCard:
        if key is not None:
            self._keys.add(nonempty(key, "State key"))
        self._updates.append(Mutation("reveal", key, content))
        return self

    def explain(self, content: Content) -> ProceduralCard:
        if not self.steps:
            raise ValueError("explain() requires a preceding ask()")
        self.steps[-1].explanations.append(content)
        return self

    def remove(self, key: str) -> ProceduralCard:
        if nonempty(key, "State key") not in self._keys:
            raise ValueError(f"No working-state entry with key {key!r}")
        self._keys.remove(key)
        self._updates.append(Mutation("remove", key))
        return self

    def clear(self) -> ProceduralCard:
        self._keys.clear()
        self._updates.append(Mutation("clear"))
        return self


def card(problem: Content) -> ProceduralCard:
    return ProceduralCard(problem)


Card = Recall | Question | ProceduralCard


class Deck:
    def __init__(self, name: str):
        self.name = nonempty(name, "Deck name")
        if any(not part.strip() or part != part.strip() for part in name.split("::")):
            raise ValueError("Each deck name component must be nonempty and trimmed")
        self.cards: list[Card] = []
        self.thresholds = (5.0, 15.0)

    def add(self, *cards: Card) -> Deck:
        if not all(isinstance(item, (Recall, Question, ProceduralCard)) for item in cards):
            raise TypeError("add() accepts recall(), mcq(), and card() objects")
        self.cards.extend(cards)
        return self

    def rating_times(self, easy: float, good: float) -> Deck:
        if not (isfinite(easy) and isfinite(good) and 0 < easy < good):
            raise ValueError("Rating cutoffs must satisfy 0 < easy < good in seconds")
        self.thresholds = (easy, good)
        return self

    def export(self, path: str | Path) -> None:
        package(self).export(path)


def deck(name: str) -> Deck:
    return Deck(name)


@dataclass(frozen=True)
class Package:
    decks: tuple[Deck, ...]

    def export(self, path: str | Path) -> None:
        from .export import write_package
        write_package(self.decks, Path(path))


def package(*decks: Deck) -> Package:
    if not decks or not all(isinstance(item, Deck) for item in decks):
        raise ValueError("package() requires one or more decks")
    if len({item.name.casefold() for item in decks}) != len(decks):
        raise ValueError("Deck names in a package must be distinct")
    return Package(decks)
