"""The public map follows aggregate sign-ups without advancing the game."""
from copy import deepcopy
from datetime import datetime, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

from forktown import foundation, press
from forktown.github import sync
from forktown.town import ROME, Town
from tests.test_foundation import roster
from tests.test_town import FakeGitHub


class LiveRegistration(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.api = FakeGitHub()
        self.api.repo = "0x0DC/ForkTown-Live"
        self.api.private = Mock(return_value=False)
        self.town = Town.create(self.root, self.api.repo)
        self.evening = datetime(2027, 1, 1, 21, 22, tzinfo=ROME)
        self.persist = Mock(return_value="commit")

    def run_job(self, action="count", day=0):
        self.town = Town(self.root)
        sync(self.town, self.api, self.evening + timedelta(days=day), action, persist=self.persist)

    def test_only_aggregate_changes_with_no_republish_on_retry(self):
        self.run_job("sync")
        before = deepcopy(self.town.meta)
        day = self.town.day(0)
        issues = deepcopy(self.api.issues)
        self.persist.reset_mock()
        self.api.votes = roster(4) + roster(2) + [
            {"content": "hooray", "user": {"id": 5, "type": "Bot"}}]
        self.run_job()
        before["foundation"]["players"] = 4
        self.assertEqual(Town(self.root).meta, before)
        self.persist.assert_called_once()
        self.persist.reset_mock()
        with patch.object(Town, "commit") as save:
            self.run_job(day=1)
            save.assert_not_called()
        self.persist.assert_not_called()
        self.api.votes = roster(2)
        self.run_job(day=2)
        before["foundation"]["players"] = 2
        self.assertEqual(Town(self.root).meta, before)
        self.assertEqual(self.town.day(0), day)
        self.assertEqual(self.api.issues, issues)

    def test_registration_still_requires_an_evening_to_open_voting(self):
        self.api.votes = roster(9)
        for day in range(5):
            self.run_job("daily", day)
        self.api.votes = roster(11)
        self.run_job(day=5)
        phase = self.town.meta["foundation"]
        self.assertEqual(phase["players"], 11)
        self.assertEqual(phase["last_evening"], "2027-01-05")
        self.assertTrue(self.town.founding)
        self.assertIsNone(self.town.meta["poll"])
        self.run_job("daily", 5)
        self.assertEqual(self.town.meta["poll"]["number"], 2)
        self.assertFalse(self.town.founding)
        self.persist.reset_mock()
        before = deepcopy(self.town.meta)
        self.api.private.reset_mock()
        with patch.object(self.api, "request") as request:
            self.run_job(day=8)
            request.assert_not_called()
        self.api.private.assert_not_called()
        self.persist.assert_not_called()
        self.assertEqual(Town(self.root).meta, before)

    def test_missing_register_private_game_and_forks_are_skipped(self):
        self.run_job()
        self.assertEqual(self.api.issues, [])
        self.run_job("sync")
        self.persist.reset_mock()
        self.api.votes = roster(2)
        self.api.private.return_value = True
        self.run_job()
        self.api.private.return_value = False
        self.api.repo = "other/ForkTown-Live"
        self.town.meta["repo"] = self.api.repo
        self.town.commit()
        self.run_job()
        self.assertEqual(Town(self.root).meta["foundation"]["players"], 0)
        self.persist.assert_not_called()

    def test_public_map_stays_visible_after_founding_in_both_languages(self):
        url = "https://0x0dc.github.io/ForkTown-Live/"
        self.api.votes = roster(10)
        self.run_job("sync")
        for stage in ("founding", "naming", "playing"):
            if stage == "naming":
                for day in range(5):
                    self.run_job("daily", day)
            elif stage == "playing":
                self.run_job("daily", 6)
                self.assertEqual(self.town.state["turn"], 1)
            it, en = press.home(self.town).split("## English")
            for text, link in ((it, url), (en, url + "?lang=en"),
                               (press.front(self.town, "en"), url + "?lang=en")):
                self.assertIn(f"]({link})", text)
                self.assertLess(text.index(link), text.index("town/valley.png"))
                self.assertEqual("30 minut" in text, stage == "founding")
        for repo in ("0x0DC/ForkTown", "another/ForkTown-Live", "local"):
            other = Town.create(self.root / repo, repo)
            self.assertNotIn(url, press.home(other))
            self.assertNotIn("30 minut", press.home(other))
            self.assertNotIn(url, foundation.registration(repo)[2])
        body = foundation.registration(self.api.repo)[2]
        self.assertIn(f"]({url})", body)
        self.assertIn(f"]({url}?lang=en)", body)
