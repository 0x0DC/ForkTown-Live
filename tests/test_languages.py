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

    def test_sign_up_instructions_distinguish_reactions_from_comments(self):
        t = self.town
        t.meta["foundation"]["register"] = {"url":"https://example.org/join"}
        publish(t)
        marker, _, body = foundation.registration(t.meta["repo"])
        self.assertTrue(body.startswith(marker + "\n"))
        issue_en, issue_it = body.split("## Italiano")
        main_it, main_en = self.read("README.md").split("## English")
        for text in (main_it, issue_it):
            for hint in ("🎉", "menu della faccina", "sei iscritto", "ritiri l’iscrizione",
                         "commento non ti iscrive", "controllo successivo"):
                self.assertIn(hint, text)
        for text in (main_en, self.read("README.en.md"), issue_en):
            for hint in ("🎉", "smiley menu", "you’re signed up", "cancels your sign-up",
                         "comment containing 🎉", "next check"):
                self.assertIn(hint, text)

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
        self.assertIn("town/days/0007.en.md", en)
        self.assertIn("## English", self.read("town/days/0007.md"))
        self.assertIn("Week in review", self.read("town/README.md"))
        english_archive = self.read("town/README.en.md")
        self.assertIn("Week in review", english_archive)
        self.assertIn("days/0007.en.md", english_archive)
        self.assertNotIn("La settimana", english_archive)
        report = self.read("town/days/0007.en.md")
        self.assertIn("The Valley Post", report)
        self.assertIn("Voting results", report)
        self.assertNotIn("Urne", report)
        self.assertIn(t.current["story"]["body"]["en"], report)
        self.assertNotIn(t.current["story"]["body"]["it"], report)
        title, body = ballot_text(t, "03/01/2027 · 21:00", "marker", "image")
        for lang, section in zip(("it","en"),main.split("## English")):
            question = t.current["offer"]["title"][lang]
            self.assertIn(link, section)
            self.assertIn(question, section)
            self.assertIn(question, title)
            self.assertIn(question, body)
        self.assertEqual(body.count("📅 "), 1)
        self.assertLess(body.index("## English"), body.index("## Italiano"))
        self.assertNotIn("Iscriviti", main)

    def test_english_reports_follow_the_correct_timeline(self):
        original = Town.create(self.root/"first")
        for i in range(1, 4):
            original.resolve(i, [1,0,0])
            publish(original)
        (original.folder/"days/0001.en.md").unlink()
        child = original.fork_to(self.root/"fork", 2, "second")
        publish(child)
        self.assertTrue((child.folder/"days/0001.en.md").exists())
        self.assertFalse((child.folder/"days/0003.en.md").exists())
        child.resolve(3, [0,1,0])
        publish(child)
        self.assertNotEqual(self.read("first/town/days/0003.en.md"), self.read("fork/town/days/0003.en.md"))
        child.branch(1, "third")
        self.assertFalse((child.folder/"days/0002.en.md").exists())
        self.assertTrue((child.folder/"days/0001.en.md").exists())

    def test_english_tie_and_abstention(self):
        town = Town.create(self.root/"local")
        town.resolve(1, [1,1,0], invalid=2)
        publish(town)
        report = self.read("local/town/days/0001.en.md")
        self.assertIn("Invalid 2", report)
        self.assertIn("Reproducible draw", report)
        town.resolve(2, [0,0,0])
        publish(town)
        self.assertIn("No decision", self.read("local/town/days/0002.en.md"))
