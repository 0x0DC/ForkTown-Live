"""Rehearse the first proposal with real save files and an offline GitHub double."""
import unittest
from copy import deepcopy
from datetime import datetime, timedelta, timezone
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image

from forktown import art, proposals
from forktown.github import sync
from forktown.press import publish
from forktown.town import ROME, Town
from tests.test_foundation import roster
from tests.test_town import FakeGitHub


class CitizenProposals(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.api = FakeGitHub()
        self.api.repo = "founder/town"
        self.today = datetime(2027, 1, 1, 21, 7, tzinfo=ROME)
        self.api.votes = roster(1)
        self.town = Town.create(self.root, self.api.repo)
        for day in [-3, -2, -1]:
            self.run_job(day)
        self.idea = dict(number=2, html_url="https://github.com/founder/town/issues/2",
                         user={"type": "User", "login": "founder"}, state="open",
                         title="Citizen proposal", body="A seed",
                         labels=[{"name": "proposal"}, {"name": "accepted"}])
        self.api.issues.append(self.idea)

    def run_job(self, day=0, action="daily", when=None):
        def persist(town, _message):
            publish(town)
            return "commit"
        self.town = Town(self.root)
        sync(self.town, self.api, when or self.today + timedelta(days=day), action, persist=persist)
        self.town = Town(self.root)

    def planted(self):
        proposals.plant(self.town, self.idea)
        publish(self.town)
        self.town = Town(self.root)

    def check_stage(self, stage):
        scene = proposals.scene(self.town)
        self.assertEqual(scene["new_year_tree"]["stage"], stage)
        preview = any(o.get("building") for o in self.town.current["offer"]["options"])
        with Image.open(self.root / "town/valley.png") as picture:
            self.assertEqual(picture.tobytes(), art.render(scene, preview=preview).tobytes())
        for lang, page in (("it", "README.md"), ("en", "README.en.md")):
            text = (self.root / page).read_text(encoding="utf-8")
            self.assertIn(self.idea["html_url"], text)
            self.assertIn(proposals.STAGES[stage][int(lang == "en")], text)
            self.assertIn(proposals.links(self.api.repo, lang), text)

    def test_planting_is_explicit_has_no_cost_and_cannot_be_duplicated(self):
        before = deepcopy(self.town.current)
        session = self.town.path.read_bytes()
        original = (self.root / "town/valley.png").read_bytes()
        self.run_job(action="sync")
        self.assertNotIn("new_year_tree", self.town.state)
        self.planted()
        self.check_stage("seed")
        self.assertNotEqual(original, (self.root / "town/valley.png").read_bytes())
        self.assertEqual(self.town.path.read_bytes(), session)
        self.assertEqual(self.town.current["offer"], before["offer"])
        self.assertEqual({k:v for k,v in self.town.state.items() if k != "new_year_tree"}, before["state"])
        save = self.town.day(0)
        self.planted()
        self.assertEqual(self.town.day(0), save)
        with self.assertRaises(ValueError):
            proposals.plant(self.town, dict(self.idea, number=3, html_url="https://github.com/founder/town/issues/3"))

    def test_rejects_registration_unreviewed_or_unrelated_issue(self):
        for changes in (dict(number=1), dict(labels=[{"name":"proposal"}]), dict(user=None),
                        dict(pull_request={}), dict(html_url="https://github.com/fork/town/issues/2")):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                proposals.plant(self.town, dict(self.idea, **changes))
        self.assertNotIn("new_year_tree", Town(self.root).state)

    def test_growth_gates_and_registration_remain_independent(self):
        self.planted()
        self.api.votes = roster(9)
        self.run_job()
        self.check_stage("sprout")
        self.run_job(when=self.today + timedelta(hours=5))
        self.check_stage("sprout")
        self.run_job(1)
        self.check_stage("sapling")
        self.assertEqual(self.town.state["food"], 105)
        self.assertEqual(self.town.state["population"], 15)
        self.assertIsNone(self.town.meta["poll"])
        self.api.votes = roster(10)
        self.run_job(2, "sync")
        self.check_stage("sapling")
        self.run_job(2)
        self.check_stage("tree")
        self.assertEqual(self.town.meta["poll"]["number"], 3)
        self.assertEqual(self.api.issues[0]["state"], "closed")
        self.assertEqual(self.idea["state"], "open")
        self.assertEqual(self.town.meta["turn"], 0)

    def test_anniversary_in_rome_during_an_open_poll_and_pause(self):
        self.planted()
        self.api.votes = roster(10)
        self.run_job()
        self.run_job(1)
        self.check_stage("tree")
        self.api.votes = [{"user":{"id":7,"type":"User"},"content":"heart"}]
        self.run_job(2)
        self.check_stage("tree")
        frame = self.root / "town/days/0001.png"
        before = frame.read_bytes()
        historic = self.town.day(1)
        poll = deepcopy(self.town.meta["poll"])
        self.town.meta["idle"] = 7
        self.town.commit()
        midnight = datetime(2027, 12, 31, 23, tzinfo=timezone.utc)
        self.run_job(action="sync", when=midnight-timedelta(seconds=1))
        self.check_stage("tree")
        self.run_job(action="sync", when=midnight)
        self.check_stage("blossom")
        self.run_job(action="sync", when=midnight+timedelta(days=1))
        self.assertEqual(self.town.meta["first_bloom"], "2028-01-01")
        self.assertEqual(self.town.meta["poll"], poll)
        self.assertTrue(self.town.paused)
        self.assertEqual(self.town.day(1), historic)
        self.assertEqual(frame.read_bytes(), before)
        self.run_job(when=midnight+timedelta(hours=22))
        self.check_stage("blossom")
        self.assertEqual(self.town.day(2)["state"]["new_year_tree"]["bloomed_on"], "2028-01-01")
        self.assertNotIn("first_bloom", self.town.meta)
        self.assertEqual(frame.read_bytes(), before)

    def test_forks_keep_credit_but_have_their_own_board(self):
        self.planted()
        self.town.branch(0, "neighbor/village")
        publish(self.town)
        en = (self.root / "README.en.md").read_text(encoding="utf-8")
        it = (self.root / "README.md").read_text(encoding="utf-8")
        self.assertIn("neighbor/village/issues/new?template=proposta.yml", it)
        self.assertIn("neighbor/village/issues/new?template=proposal.yml", en)
        self.assertIn("neighbor/village/issues?q=is%3Aissue%20label%3Aproposal", en)
        self.assertIn("Planted by founder", en)
        self.assertIn(self.idea["html_url"], en)
        self.assertNotIn("founder/town/issues/new", it)
        local = self.town.fork_to(self.root/"demo", 0, "offline")
        publish(local)
        self.assertNotIn("issues/new", (local.root/"README.md").read_text(encoding="utf-8"))
