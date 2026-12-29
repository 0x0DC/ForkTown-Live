"""Both editions share the same state and open issue after every publication."""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from forktown import engine, foundation
from forktown.press import ballot_text, publish
from forktown.town import Town


class Languages(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.town = Town.create(self.root, "example/town")

    def read(self, file):
        return (self.root / file).read_text(encoding="utf-8")

    def test_registration_is_visible_in_both_languages(self):
        town = self.town
        signup = "https://github.com/example/town/issues/1"
        town.meta["foundation"].update(players=3, register={"url": signup})
        town.commit()
        publish(town)
        main, en = self.read("README.md"), self.read("README.en.md")
        self.assertIn("[English](README.en.md)", main.split("## Italiano")[0])
        italian, english = main.split("## English")
        self.assertIn("Iscriviti al borgo", italian)
        self.assertIn("Join the village", english)
        self.assertIn(english.strip(), en)
        self.assertNotIn("Iscriviti", en)
        self.assertIn("docs/play.md#english", en)
        self.assertIn("docs/design.en.md", en)
        for part in (italian, english, en):
            self.assertIn("3/10", part)
            self.assertIn("0/5", part)
            self.assertIn(signup, part)
            for name in engine.NAMES:
                self.assertNotIn(name, part)
        marker, _, body = foundation.registration("example/town")
        self.assertTrue(body.startswith(marker + "\n"))
        self.assertIn("React with 🎉", body.split("## Italiano")[0])
        self.assertIn("## English", body)
        self.assertIn("/blob/main/README.en.md", body)

    def test_single_bilingual_poll_and_newspaper_after_turn_seven(self):
        t = self.town
        for _ in foundation.JOBS:
            foundation.settle(t.state)
        t.save_settlement()
        t.meta["foundation"].update(players=10, complete=True)
        for day in range(1,8):
            t.resolve(day,[2,0,0])
        link = "https://github.com/example/town/issues/9"
        t.meta["poll"] = {"url":link, "deadline":"03/01/2027 · 21:00"}
        t.commit()
        publish(t)
        main, en = self.read("README.md"), self.read("README.en.md")
        self.assertIn("Turn 08", main)
        self.assertIn("Summer", en)
        self.assertIn("Estate", main)
        self.assertIn("town/days/0007.md#english", en)
        self.assertIn("## English", self.read("town/days/0007.md"))
        self.assertIn("Week in review", self.read("town/README.md"))
        title, body = ballot_text(t, "03/01/2027 · 21:00", "marker", "image")
        for lang, section in zip(("it","en"),main.split("## English")):
            question = t.current["offer"]["title"][lang]
            self.assertIn(link, section)
            self.assertIn(question, section)
            self.assertIn(question, title)
            self.assertIn(question, body)
        self.assertEqual(body.count("📅 "), 1)
        self.assertNotIn("Iscriviti", main)
