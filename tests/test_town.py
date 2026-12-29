import hashlib
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from tempfile import TemporaryDirectory

from forktown import foundation, health
from forktown.github import GitHub, sync
from forktown.press import publish
from forktown.town import ROME, Town, ballot, next_deadline, tally


class Voting(unittest.TestCase):
    def test_vote_once(self):
        def vote(i, emoji, kind="User"):
            return {"user": {"id": i, "type": kind}, "content": emoji}
        self.assertEqual(tally([vote(1, "+1"), vote(1, "heart"), vote(2, "rocket"),
                                 vote(2, "rocket"), vote(3, "+1", "Bot"),
                                 vote(2, "eyes"), {"user": None}, vote(4, "heart")]),
                         ([0, 1, 1], 1))
        self.assertEqual(tally([vote(1, "heart")]), ([0, 1, 0], 0))

    def test_draw(self):
        result = ballot([7, 4, 7], 1, "one/8/1")
        index = int(hashlib.sha256(b"one/8/1:7,4,7").hexdigest(), 16) % 2
        self.assertEqual(result["choice"], [0, 2][index])
        self.assertIsNone(ballot([0, 0, 0], 3, "id")["choice"])
        with self.assertRaises(ValueError):
            ballot([-1, 1, 2], 0, "id")

    def test_dst(self):
        for m, d, offset in [(3,28,2), (10,24,1)]:
            due = next_deadline(datetime(2026, m, d, 21, 2, tzinfo=ROME))
            self.assertEqual((due.hour, due.day, due.utcoffset().total_seconds()), (21,d+1,3600*offset))

    def test_deadlines_allow_at_least_eighteen_elapsed_hours(self):
        for month, day in [(3,29), (10,25), (12,29)]:
            start = datetime(2026, month, day, 0, tzinfo=ROME).astimezone(timezone.utc)
            for minute in range(0, 25 * 60, 7):
                opened = start + timedelta(minutes=minute)
                due = next_deadline(opened)
                self.assertEqual(due.hour, 21)
                self.assertGreaterEqual(due - opened, timedelta(hours=18))
                self.assertLess((due - timedelta(days=1)) - opened, timedelta(hours=18))
        opened = datetime(2026,12,29,20,58,tzinfo=ROME)
        self.assertEqual(next_deadline(opened), datetime(2026,12,30,21,tzinfo=ROME))


class FakeGitHub(GitHub):
    def __init__(self):
        super().__init__("local/town")
        self.issues = []
        self.votes = []
        self.fail_once = False

    def private(self):
        return True

    def request(self, route, payload=None, pages=False):
        if route.startswith("?"):
            return [i for i in self.issues if i["state"] == "open"]
        if route == "":
            n = len(self.issues)+1
            self.issues.append(dict(payload, user={"login": "github-actions[bot]"},
                                    html_url="https://example.org/"+str(n), number=n, state="open"))
            if self.fail_once:
                self.fail_once = False
                raise ConnectionError
            return self.issues[-1]
        if "reactions" in route:
            return self.votes
        issue = self.issues[int(route[1:])-1]
        issue.update(payload or {})
        return issue


class Save(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.api = FakeGitHub()
        self.live = Town.create(self.root, self.api.repo)
        # These tests cover the ordinary game after the founding period.
        for _ in foundation.JOBS:
            foundation.settle(self.live.state)
        self.live.save_settlement()
        self.live.meta["foundation"].update(players=10, complete=True)
        self.live.commit()
        self.now = datetime(2026, 12, 27, 16, tzinfo=ROME)

    def sync(self, action="sync", issue="", reason="", now=None):
        def save(town, _message):
            publish(town)
            return "commit"
        sync(self.live, self.api, now or self.now, action, issue, reason, save)

    def test_retry_after_issue_created(self):
        self.api.fail_once = True
        with self.assertRaises(ConnectionError):
            self.sync()
        self.sync()
        self.sync()
        self.assertEqual(len(self.api.issues), 1)
        self.assertIn(self.api.issues[0]["html_url"], (self.root / "README.md").read_text())

    def test_interrupted_close(self):
        self.sync()
        self.api.votes = [{"user":{"type":"User","id":123}, "content":"rocket"}]
        self.api.fail_once = True
        with self.assertRaises(ConnectionError):
            self.sync("close", "1")
        self.live = Town(self.root)
        self.sync()
        self.assertEqual(len(self.api.issues), 2)
        self.assertEqual(self.api.issues[0]["state"], "closed")
        self.assertEqual(self.live.state["name"], "Valleoca")
        self.assertEqual(self.live.state["turn"], 1)
        self.assertEqual(self.live.state["food"], 90)
        with self.assertRaises(ValueError):
            self.sync("close", "1")
        with self.assertRaises(ValueError):
            self.live.resolve(1, [1,0,0])

    def test_restart_after_voiding(self):
        self.sync()
        self.api.fail_once = True
        with self.assertRaises(ConnectionError):
            self.sync("rerun", "1", "Prova")
        self.live = Town(self.root)
        self.sync()
        self.assertIn("Prova", self.api.issues[0]["body"])
        self.assertEqual(len(self.api.issues), 2)
        self.assertEqual(self.live.meta["turn"], 0)
        self.assertEqual(self.live.meta["poll"]["number"], 2)

    def test_deadline_and_moderation(self):
        self.sync()
        self.sync("daily", now=self.now.replace(hour=20))
        self.assertEqual(len(self.api.issues), 1)
        self.sync("rerun", "1", "Incongruenza")
        self.assertIn("Incongruenza", self.api.issues[0]["body"])
        self.assertEqual(self.live.meta["turn"], 0)
        self.sync("daily", now=self.now.replace(hour=21))
        self.assertEqual(self.live.meta["turn"], 0)
        tomorrow = self.now + timedelta(days=1)
        self.sync("daily", now=tomorrow.replace(hour=21))
        self.sync("daily", now=tomorrow.replace(hour=22))
        self.assertEqual(self.live.meta["turn"], 1)
        self.assertEqual(len(self.api.issues), 3)

    def test_paused_until_single_vote(self):
        for n in range(1,8):
            self.live.resolve(n, [0,0,0])
        self.assertTrue(self.live.paused)
        self.assertFalse(self.live.resolve(8,[0,0,0]))
        self.live.resolve(8,[0,1,0])
        self.assertEqual(self.live.state["name"], "Ponteluna")
        self.assertFalse(self.live.paused)

    def test_public_close_refused_even_for_correct_issue(self):
        self.api.private = lambda: False
        self.sync()
        with self.assertRaisesRegex(ValueError, "private"):
            self.sync("close", "1")
        self.assertEqual(self.live.meta["turn"], 0)
        self.assertEqual(self.api.issues[0]["state"], "open")

    def test_creation_delay_crosses_minimum_duration_boundary(self):
        create = self.api.create_or_find
        def delayed(*args):
            issue = create(*args)
            issue["created_at"] = "2026-12-27T02:00:02Z"
            return issue
        self.api.create_or_find = delayed
        self.sync(now=self.now.replace(hour=3))
        self.assertEqual(self.live.meta["poll"]["deadline"], "28/12/2026 · 21:00")
        self.assertIn("📅 28/12/2026 · 21:00", self.api.issues[0]["body"])

    def test_health_detects_missing_count_and_closed_issue(self):
        self.sync()
        health.check(self.live, self.api, self.now)
        with self.assertRaisesRegex(ValueError, "Overdue"):
            health.check(self.live, self.api, self.now + timedelta(days=2))
        self.api.issues[0]["state"] = "closed"
        with self.assertRaisesRegex(ValueError, "closed"):
            health.check(self.live, self.api, self.now)

    def test_pause_checks_once_per_logical_evening(self):
        for n in range(1,8):
            self.live.resolve(n,[0,0,0])
        self.sync()
        late = (self.now + timedelta(days=2)).replace(hour=2)
        self.sync("daily", now=late)
        self.assertEqual(self.live.meta["poll"]["last_check"], "2026-12-28")
        health.check(self.live, self.api, late.replace(hour=8))
        self.api.votes = [{"user":{"type":"User","id":123}, "content":"heart"}]
        self.sync("daily", now=late.replace(hour=4))
        self.assertEqual(self.live.meta["turn"], 7)
        self.sync("daily", now=late + timedelta(days=1))
        self.assertEqual(self.live.meta["turn"], 8)
        self.assertFalse(self.live.paused)

    def test_historic_fork(self):
        for n in range(1,10):
            self.live.resolve(n,[4,1,0])
        publish(self.live)
        old = self.live.day(7)
        other = self.live.fork_to(self.root/"branch",7,"child")
        self.assertEqual(other.current, old)
        self.assertFalse((other.folder/"days/0009.json").exists())
        self.assertFalse((other.folder/"days/0009.png").exists())
        other.resolve(8, [0,3,1])
        self.assertNotEqual(self.live.day(8), other.day(8))
        self.assertEqual(self.live.day(7), old)
        self.assertEqual(self.live.state["turn"], 9)
        self.assertIsNone(other.meta["poll"])

    def test_accelerated_polls_and_fork_history(self):
        self.sync()
        for i in range(1, 8):
            self.api.votes = [{"user":{"type":"User","id":j}, "content":"+1"}
                              for j in range(1, 4)]
            self.sync("close", str(i))
            self.live = Town(self.root)
            self.assertTrue((self.live.folder / f"days/{i:04}.md").is_file())
            self.assertTrue((self.live.folder / f"days/{i:04}.png").is_file())
        self.assertIn("Week in review", (self.live.folder / "README.md").read_text())
        self.assertEqual(self.live.state["name"], "Rivafoglia")
        child = self.live.fork_to(self.root/"market", 7, "market")
        self.sync("close", "8")
        child.resolve(8,[0,3,1])
        publish(child)
        self.assertEqual(self.live.state["food"],24)
        self.assertEqual(child.state["coins"],18)
        self.assertNotEqual((self.live.folder/"days/0008.png").read_bytes(),
                            (child.folder/"days/0008.png").read_bytes())
        self.assertNotIn("docs/demo", (child.root / "README.md").read_text())
        self.assertEqual(len([v for v in self.api.issues if v["state"] == "open"]),1)
        self.assertIn("Risultato e cronaca", self.api.issues[7]["body"])

    def test_reject_foreign_poll(self):
        self.sync()
        self.api.issues[0]["user"]["login"] = "stranger"
        with self.assertRaises(ValueError):
            self.sync("close", "1")
        self.assertEqual(Town(self.root).meta["turn"],0)

    def test_unknown_format(self):
        self.live.meta["format"] = 99
        self.live.commit()
        with self.assertRaises(ValueError):
            Town(self.root)

    def test_fork_must_opt_in(self):
        self.api.repo = "other/repo"
        self.sync("daily")
        self.assertEqual(self.api.issues, [])
        self.sync("activate","0")
        self.assertEqual(len(self.api.issues),1)
        with self.assertRaises(ValueError):
            self.sync("activate","0")
