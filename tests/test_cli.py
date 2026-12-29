import io
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory

from forktown import engine, foundation
from forktown.__main__ import exhibit, main
from forktown.town import Town


class CommandLine(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def output(self, *args):
        capture = io.StringIO()
        with redirect_stdout(capture):
            main([str(arg) for arg in args])
        return capture.getvalue()

    def test_default_and_explicit_languages(self):
        town = self.root / "valley"
        initial = self.output("new", town)
        self.assertIn("Che nome diamo al borgo?", initial)
        self.assertEqual(initial, self.output("--lang", "it", "show", town))
        self.assertTrue(initial.endswith(str(town / "README.md") + "\n"))
        english = self.output("--lang", "en", "show", town)
        self.assertEqual(english, self.output("show", town, "--lang", "en"))
        self.assertIn("What shall we call our village?", english)
        self.assertNotIn("Che nome", english)
        self.assertTrue(english.endswith(str(town / "README.en.md") + "\n"))

    def test_vote_and_fork_leave_both_languages_available(self):
        town, branch = self.root / "valley", self.root / "branch"
        self.assertIn("What shall we call", self.output("new", "--lang", "en", town))
        voted = self.output("--lang", "en", "vote", town, 1, 1, 0, 0)
        self.assertIn("How do we fill the pantry?", voted)
        self.assertIn("Gather chestnuts", voted)
        forked = self.output("fork", town, 1, branch, "--lang", "en")
        self.assertIn("Gather chestnuts", forked)
        self.assertIn(str(branch / "README.en.md"), forked)
        self.assertIn("Raccogliere castagne", self.output("show", branch, "--lang", "it"))
        for folder in (town, branch):
            for name in ("README.md", "README.en.md"):
                self.assertTrue((folder / name).is_file())

    def test_show_foundation_is_read_only_and_hides_ballot(self):
        town = Town.create(self.root, "example/town")
        link = "https://example.org/signup"
        town.meta["foundation"].update(players=8, register={"url": link})
        foundation.settle(town.state)
        town.save_settlement()
        town.commit()
        before = town.path.read_bytes()
        for lang, present, expected in (("en", "Farmer · Here", "Carpenter · Expected"),
                                        ("it", "Contadino · Presente", "Falegname · In arrivo")):
            output = self.output("show", self.root, "--lang", lang)
            for item in (present, expected, "8/10", "1/5", link):
                self.assertIn(item, output)
            self.assertNotIn(town.current["offer"]["title"][lang], output)
            for name in engine.NAMES:
                self.assertNotIn(name, output)
        self.assertEqual(before, town.path.read_bytes())
        self.assertFalse((town.root / "README.md").exists())

    def test_demo_paths_and_bilingual_exhibit(self):
        root = self.root / "demo"
        output = self.output("--lang", "en", "demo", root)
        self.assertIn("Food", output)
        self.assertNotIn("Cibo", output)
        towns = [Town(root / route) for route in ("orto", "mercato")]
        for town in towns:
            self.assertIn(str(town.root / "README.en.md"), output)
        exhibit(towns, self.root / "exhibit")
        page = (self.root / "exhibit/README.md").read_text(encoding="utf-8")
        for item in ("../../README.md", "../../README.en.md", "different harvests"):
            self.assertIn(item, page)

    def test_invalid_language_rejected_before_creation(self):
        town = self.root / "valley"
        with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            self.output("new", town, "--lang", "fr")
        self.assertFalse(town.exists())
