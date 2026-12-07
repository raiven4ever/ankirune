import json
from contextlib import closing
from pathlib import Path
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

from ankirune import card, deck, html, image, mcq, mermaid, package, recall, svg, svg_file


def read_package(path):
    with ZipFile(path) as archive, TemporaryDirectory() as temp:
        database = Path(temp) / "collection.anki2"
        database.write_bytes(archive.read(database.name))
        with closing(sqlite3.connect(database)) as db:
            assert db.execute("pragma integrity_check").fetchone() == ("ok",)
            notes = db.execute("select guid, flds from notes order by id").fetchall()
            cards = db.execute("select did, due from cards order by id").fetchall()
        manifest = json.loads(archive.read("media"))
        media = {name: archive.read(index) for index, name in manifest.items()}
        return notes, cards, media


class ExportTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.path = self.root / "study.apkg"

    def test_multi_deck_order_media_and_content(self):
        drawing = '<svg xmlns="http://www.w3.org/2000/svg"><circle r="1"/></svg>'
        path = self.root / "circle.svg"
        path.write_text(drawing, encoding="utf-8")
        raster = self.root / "picture.png"
        raster.write_bytes(b"example image bytes")
        first = deck("Demo::Recall").add(recall(("x < y", image(raster)), svg_file(path)))
        first.add(mcq("Choose", (html("<b>Circle</b>"), svg(drawing)), image(raster)))
        procedure = (card("Problem").reveal("Old", "given").remove("given")
                     .ask("Decision?", "Yes", "No").explain("Reason").clear()
                     .reveal(svg_file(path), "diagram").reveal("Done", "diagram"))
        package(first, deck("Demo::Steps").add(procedure)).export(self.path)
        notes, cards, media = read_package(self.path)
        self.assertEqual([due for _, due in cards], [1, 2, 1])
        self.assertEqual(len({did for did, _ in cards}), 2)
        self.assertEqual(set(media.values()), {drawing.encode(), raster.read_bytes()})
        fields = [note[1] for note in notes]
        self.assertIn("x &lt; y", fields[0])
        self.assertIn("<b>Circle</b>", fields[1])
        self.assertIn('data-action="clear"', fields[2])
        for name in media:
            self.assertIn(f'src="{name}"', fields[0])

    def test_examples_export_from_their_normal_entry_points(self):
        examples = Path(__file__).resolve().parents[1] / "examples"
        for filename, steps in [("01_ode", 9), ("02_induction", 8), ("03_half_adder", 5)]:
            with self.subTest(example=filename):
                subprocess.run([sys.executable, examples / f"{filename}.py"], cwd=self.root, check=True)
                notes, cards, _ = read_package(self.root / f"{filename}.apkg")
                self.assertEqual(len(cards), 1)
                self.assertEqual(len(notes), 1)
                self.assertEqual(notes[0][1].count("<article>"), steps)

    def test_stable_identity_with_reordering_and_answer_edits(self):
        original = deck("Demo").add(recall("Q", "A"), mcq("Q", "A", "B"), recall("Q", "Other"))
        original.export(self.path)
        first, _, _ = read_package(self.path)
        deck("Demo").add(mcq("Q", "C", "D"), recall("Q", "Updated"), recall("Q", "Other")).export(self.path)
        second, _, _ = read_package(self.path)
        self.assertEqual(len({guid for guid, _ in first}), 3)
        self.assertEqual([first[i][0] for i in (1, 0, 2)], [guid for guid, _ in second])

    def test_invalid_input_preserves_previous_export(self):
        self.path.write_bytes(b"previous export")
        for invalid in (deck("Empty"), deck("No interactions").add(card("Problem")),
                        deck("Duplicates").add(mcq("Q", "A", " A ")),
                        deck("Missing asset").add(recall("Q", image(self.root / "absent.png")))):
            with self.subTest(deck=invalid.name), self.assertRaises((ValueError, FileNotFoundError)):
                invalid.export(self.path)
            self.assertEqual(self.path.read_bytes(), b"previous export")
        for invalid in (lambda: card("P").explain("Why"), lambda: card("P").remove("missing"),
                        lambda: mcq("Q", "A"), lambda: deck("Bad::"),
                        lambda: package(deck("Name"), deck("name"))):
            with self.assertRaises(ValueError):
                invalid()

    def test_mermaid_is_compiled_and_deduplicated(self):
        try:
            import mermaidx
        except ImportError:
            self.skipTest("Install the mermaid extra to verify diagram generation")
        diagram = mermaid("flowchart LR; A-->B")
        deck("Graphs").add(recall(diagram, diagram)).export(self.path)
        notes, _, media = read_package(self.path)
        self.assertEqual(len(media), 1)
        name, data = next(iter(media.items()))
        self.assertIn(b"<svg", data)
        self.assertEqual(notes[0][1].count(name), 2)
