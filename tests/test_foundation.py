from datetime import datetime, timedelta, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from forktown import engine, foundation, health
from forktown.github import sync
from forktown.press import front, publish
from forktown.town import ROME, Town, registrations
from tests.test_town import FakeGitHub


def roster(n):
    return [{"content": "hooray", "user": {"id": 100+i, "type": "User"}} for i in range(n)]


class Founding(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.api = FakeGitHub()
        self.town = Town.create(self.root, self.api.repo)
        self.now = datetime(2026, 12, 27, 21, 3, tzinfo=ROME)

    def run_job(self, day=0, command="daily", hour=21, issue=""):
        self.town = Town(self.root)
        def commit(town, _message):
            publish(town)
            return "commit"
        now = (self.now.replace(hour=hour) + timedelta(days=day)).astimezone(timezone.utc)
        sync(self.town, self.api, now, command, issue, persist=commit)

    def test_only_unique_personal_accounts(self):
        entries = roster(9) + roster(7) + [
            {"content": "hooray", "user": {"id": 10, "type": "Bot"}},
            {"content": "hooray", "user": {"id": 11, "type": "User", "login": "foo[bot]"}},
            {"content": "hooray", "user": {"id": 12, "type": "Organization"}},
            {"content": "+1", "user": {"id": 13, "type": "User"}},
            {"content": "hooray", "user": None}, {}]
        self.assertEqual(registrations(entries), 9)

    def test_only_registration_before_first_evening(self):
        self.api.votes = roster(12)
        self.run_job(command="sync")
        self.run_job(command="sync")
        self.run_job(hour=20)
        self.assertEqual(len(self.api.issues), 1)
        self.assertIn("registration:", self.api.issues[0]["body"])
        self.assertEqual(self.town.state, engine.initial())
        self.assertEqual(self.town.meta["foundation"]["players"], 12)
        self.assertIsNone(self.town.meta["poll"])
        for lang in ("it", "en"):
            page = front(self.town, lang)
            self.assertIn("12/10", page)
            self.assertIn("0/5", page)
            self.assertIn(self.api.issues[0]["html_url"], page)
            self.assertNotIn("Ponteluna", page)
        with self.assertRaises(ValueError):
            self.town.resolve(1, [1, 0, 0])
        for cmd in ("close", "rerun"):
            with self.assertRaises(ValueError):
                self.run_job(command=cmd, issue="1")

    def test_one_arrival_per_evening_even_across_retries(self):
        self.api.votes = roster(10)
        for day in range(4):
            self.run_job(day)
            self.run_job(day, hour=22)
            self.assertEqual(self.town.state["turn"], 0)
            self.assertEqual(self.town.state["population"], 11+day)
            self.assertEqual(self.town.state["roles"], list(foundation.JOBS)[:day+1])
            self.assertEqual(len(self.api.issues), 1)
        self.run_job(4)
        self.assertEqual(self.town.meta["poll"]["number"], 2)
        self.assertEqual(self.town.meta["poll"]["due"], "2027-01-01T21:00:00+01:00")
        self.assertEqual(self.api.issues[0]["state"], "closed")
        self.assertIn("Ponteluna", self.api.issues[1]["body"])
        self.run_job(4, hour=22)
        self.assertEqual(len(self.api.issues), 2)
        self.assertEqual(self.town.state["turn"], 0)
        self.assertEqual(self.town.state["food"], 105)
        self.assertEqual(self.town.state["population"], 15)

    def test_wait_for_tenth_without_starvation_or_mock_votes(self):
        self.api.votes = roster(9)
        for day in range(5):
            self.run_job(day)
        self.assertTrue(self.town.founding)
        before = self.town.state
        self.api.votes = roster(10)
        self.run_job(5, command="sync")
        self.assertTrue(self.town.founding)
        self.api.votes = roster(9)
        self.run_job(5)
        self.run_job(100)
        self.assertEqual(self.town.state, before)
        self.assertEqual(self.town.meta["idle"], 0)
        self.assertIsNone(self.town.meta["poll"])
        self.api.votes = roster(10)
        self.run_job(101)
        self.assertEqual(self.town.meta["poll"]["number"], 2)
        self.api.votes = [{"user":{"type":"User","id":123}, "content":"heart"}]
        self.run_job(102)
        self.assertEqual(self.town.state["turn"], 1)
        self.assertEqual(self.town.state["food"], 90)
        self.assertEqual(self.town.state["name"], "Ponteluna")
        self.assertEqual(self.town.current["ballot"]["counts"], [0,1,0])

    def test_growing_does_not_depend_on_registered_players(self):
        for day in range(6):
            self.run_job(day)
        self.assertTrue(self.town.founding)
        self.assertEqual(len(self.town.state["roles"]), 5)
        self.assertEqual(self.town.state["population"], 15)
        self.assertEqual(self.town.meta["foundation"]["players"], 0)
        self.assertEqual(len(self.api.issues), 1)

    def test_midnight_retries_recover_one_missed_evening(self):
        self.run_job(0)
        self.run_job(2, hour=3)
        self.run_job(2, hour=5)
        self.assertEqual(self.town.meta["foundation"]["last_evening"], "2026-12-28")
        self.assertEqual(self.town.state["roles"], ["farmer", "carpenter"])
        self.assertEqual((self.town.state["food"], self.town.state["population"]), (84, 12))
        health.check(self.town, self.api, self.now.replace(day=29, hour=7))
        self.run_job(2)
        self.assertEqual(self.town.state["roles"][-1], "builder")

    def test_overnight_registration_does_not_backdate_a_town(self):
        self.run_job(hour=2)
        self.run_job(hour=5)
        self.assertIsNone(self.town.meta["foundation"]["last_evening"])
        health.check(self.town, self.api, self.now.replace(hour=8))
        self.run_job()
        self.assertEqual(self.town.state["roles"], ["farmer"])

    def test_overdue_check_after_overnight_window(self):
        self.run_job()
        self.run_job(day=2, hour=6)
        self.assertEqual(self.town.state["roles"], ["farmer"])
        health.check(self.town, self.api, self.now.replace(day=29, hour=5))
        with self.assertRaisesRegex(ValueError, "Missed roll call"):
            health.check(self.town, self.api, self.now.replace(day=29, hour=6))
        self.run_job(4)
        self.assertEqual(self.town.state["roles"], ["farmer", "carpenter"])

    def test_tenth_signup_after_evening_must_wait_for_next_evening(self):
        self.api.votes = roster(9)
        for day in range(5):
            self.run_job(day)
        self.api.votes = roster(10)
        self.run_job(day=5, hour=3)
        self.assertIsNone(self.town.meta["poll"])
        self.run_job(day=5)
        self.assertEqual(self.town.meta["poll"]["number"], 2)

    def test_overnight_fifth_arrival_opens_one_full_length_ballot(self):
        self.api.votes = roster(10)
        for day in range(4):
            self.run_job(day)
        self.run_job(day=5, hour=3)
        self.run_job(day=5, hour=4)
        self.assertEqual(len(self.api.issues), 2)
        self.assertEqual(self.town.meta["poll"]["due"], "2027-01-02T21:00:00+01:00")
        self.assertEqual(self.town.meta["foundation"]["last_evening"], "2026-12-31")

    def test_new_fork_needs_its_own_players(self):
        self.api.votes = roster(10)
        for day in range(5):
            self.run_job(day)
        self.api = FakeGitHub()
        self.api.repo = "elsewhere/valley"
        self.run_job(5, command="activate", issue="0")
        self.assertTrue(self.town.founding)
        self.assertEqual(self.town.meta["foundation"]["players"], 0)
        self.assertEqual(self.town.state["population"], 15)
        self.assertIsNone(self.town.meta["poll"])

    def test_recover_after_creating_register_or_ballot(self):
        self.api.fail_once = True
        with self.assertRaises(ConnectionError):
            self.run_job(command="sync")
        self.api.votes = roster(10)
        for day in range(4):
            self.run_job(day)
        self.api.fail_once = True
        with self.assertRaises(ConnectionError):
            self.run_job(4)
        self.run_job(4, command="sync")
        self.assertEqual(len(self.api.issues), 2)
        self.assertEqual(self.town.meta["poll"]["number"], 2)
        self.assertEqual(self.town.state["turn"], 0)

    def test_original_food_balance_after_arrivals(self):
        for day in range(5):
            self.run_job(day)
        for choice, expected in [(0, (34,12)), (1, (20,30))]:
            state = self.town.state
            for day in range(1,15):
                state, _ = engine.advance(state, choice if day == 8 else 0)
            self.assertEqual((state["food"], state["coins"]), expected)
