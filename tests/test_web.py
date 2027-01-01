"""Public Pages snapshots must not advance, leak or misrepresent the game."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from forktown import foundation
from forktown.press import publish
from forktown.town import Town
from forktown.web import ASSETS, PUBLIC, build, chronicle, snapshot


class VillageMap(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.town = Town.create(self.root, PUBLIC)
        self.phase = self.town.meta["foundation"]
        self.phase.update(players=2, register={"number": 1, "url": "https://github.com/" + PUBLIC + "/issues/1",
                                              "marker": "private-marker"})
        self.town.commit()

    def record(self, stamp="2027-01-01T00:18:58Z"):
        return "a"*40, stamp, json.loads(self.town.path.read_text()), self.town.day(self.town.state["turn"])

    def test_map_reads_committed_aggregate_with_correct_job_order(self):
        for _ in range(3):
            foundation.settle(self.town.state)
        self.town.save_settlement()
        publish(self.town)
        before = {p: p.read_bytes() for p in self.town.folder.rglob("*") if p.is_file()}
        output = self.root / "output"
        with patch("forktown.web.history",return_value=[self.record()]):
            build(self.root, output)
        self.assertEqual(set(p.name for p in output.iterdir()), {*ASSETS, "valley.png", "village.json"})
        self.assertEqual((output/"valley.png").read_bytes(), before[self.town.folder/"valley.png"])
        for path, contents in before.items():
            self.assertEqual(path.read_bytes(), contents)
        text = (output / "village.json").read_text()
        self.assertNotIn("private-marker", text)
        self.assertNotIn("Ponteluna", text)
        d = json.loads(text)
        self.assertEqual((d["players"],d["stats"]["population"],d["stats"]["food"]),(2,13,91))
        self.assertEqual(d["jobOrder"][len(d["roles"])], "scout")
        self.assertEqual(d["registration"], 1)
        self.assertIsNone(d["poll"])

    def test_roles_use_logical_evening_and_registrations_use_rome_time(self):
        rows = [self.record("2026-12-29T11:00:00Z")]
        self.phase.update(last_evening="2026-12-31", players=3)
        foundation.settle(self.town.state)
        self.town.save_settlement()
        self.town.commit()
        rows.append(self.record("2026-12-31T23:15:00Z"))
        rows.append(self.record("2027-01-01T10:00:00Z"))
        events = chronicle(rows)
        self.assertEqual([(e["date"], e["value"]) for e in events],
                         [("2027-01-01",3),("2026-12-31","farmer")])

    def test_founding_vote_and_bloom_use_the_live_scene(self):
        for _ in foundation.JOBS:
            foundation.settle(self.town.state)
        self.phase.update(complete=True, register=None, players=10)
        self.town.state["new_year_tree"] = {"stage":"tree", "proposal":f"https://github.com/{PUBLIC}/issues/2"}
        self.town.save_settlement()
        self.town.meta.update(poll={"number":3, "due":"2028-01-02T21:00:00+01:00"},
                              first_bloom="2028-01-01")
        self.town.commit()
        d = snapshot(self.town,[self.record()])
        self.assertFalse(d["founding"])
        self.assertIsNone(d["registration"])
        self.assertEqual(d["poll"]["number"],3)
        self.assertIn("Ponteluna",json.dumps(d["poll"]))
        self.assertEqual(d["tree"]["stage"],"blossom")
        self.assertEqual(self.town.state["new_year_tree"]["stage"],"tree")

    def test_unrelated_or_inconsistent_save_is_refused(self):
        rows = [self.record()]
        self.phase["players"] = 20
        with self.assertRaises(ValueError):
            snapshot(self.town, rows)
        with self.assertRaises(ValueError):
            snapshot(Town.create(self.root/"lab","0x0DC/ForkTown"),rows)
        self.phase["register"] = None
        self.town.commit()
        with self.assertRaises(ValueError):
            snapshot(self.town,[self.record()])
