import json
import random
import unittest
from copy import deepcopy

from forktown.engine import advance, initial, offer


def play(state, votes):
    for vote in votes:
        state, _ = advance(state, vote)
    return state


class TestEngine(unittest.TestCase):
    def bilingual(self, text):
        self.assertEqual(set(text), {"it", "en"})
        for value in text.values():
            self.assertTrue(value.strip())

    def test_idle_uses_exactly_one_week_and_defers_name(self):
        start = initial()
        dormant = play(start, [None] * 7)
        self.assertEqual(dormant["food"], 0)
        self.assertEqual(dormant["population"], 10)
        self.assertEqual(dormant["buildings"], [])
        self.assertEqual(offer(dormant), offer(start))
        names = {advance(dormant, i)[0]["name"] for i in range(3)}
        self.assertEqual(len(names), 3)
        self.assertNotIn(start["name"], names)

    def test_all_openings_including_abstentions(self):
        # Walk the 4**7 possible openings without replaying identical prefixes.
        def check(state):
            self.assertGreaterEqual(state["food"], 0)
            if state["turn"] < 7:
                return sum(check(advance(state, vote)[0]) for vote in (0, 1, 2, None))
            if state["name"] == "ForkTown":
                self.assertEqual(offer(state), offer(initial()))
                return 0
            self.assertEqual([o["building"] for o in offer(state)["options"]],
                             ["garden", "market", "park"])
            self.assertGreaterEqual(state["wood"], 10)
            return 1

        self.assertEqual(check(initial()), 4**7 - 1)

    def test_granary_protects_the_garden_and_law_starts_tomorrow(self):
        state = play(initial(), [0]*8)
        fed, _ = advance(state, 1)
        self.assertEqual(fed["food"] - state["food"], 3 + 3)  # Immediate vote plus garden.
        next_day, _ = advance(fed, 0)
        self.assertEqual(next_day["food"] - fed["food"], 3 + 2)
        before = play(state, [0]*5)
        plain, _ = advance(before, 0)
        protected = dict(before, buildings=before["buildings"] + ["granary"])
        safe, journal = advance(protected, 0)
        self.assertEqual(safe["food"], plain["food"] + 8)
        self.assertIn("granary", journal["body"]["en"])

    def test_no_construction_or_spending_on_empty_stores(self):
        s = dict(initial(), name="Valleoca", turn=7, food=0, wood=0, coins=0, joy=0)
        for i, action in enumerate(offer(s)["options"]):
            self.assertIsNone(action["building"])
            after, _ = advance(s, i)
            self.assertTrue(all(after[k] >= 0 for k in ("food", "wood", "coins", "joy")))

    def test_different_forks_from_a_saved_week(self):
        week = play(initial(), [0]*7)
        self.assertEqual([week[k] for k in ("population", "food", "wood", "coins", "joy")],
                         [10, 20, 15, 12, 70])
        checkpoint = deepcopy(week)
        garden, story = advance(week, 0)
        market, other = advance(week, 1)
        self.assertNotEqual(story, other)
        self.assertEqual((garden["food"], garden["wood"], garden["coins"]), (24, 7, 12))
        self.assertEqual((market["food"], market["wood"], market["coins"]), (20, 5, 18))
        self.assertEqual(garden["season"], "summer")
        self.assertEqual(garden["buildings"], ["well", "garden"])
        self.assertEqual(market["buildings"], ["well", "market"])
        before = play(garden, [0]*5)
        self.assertIn("river", offer(before)["hint"]["en"])
        crop, story = advance(before, 0)
        self.assertIn("piena", story["body"]["it"])
        trade = play(market, [0]*6)
        self.assertEqual((crop["food"], crop["coins"]), (34, 12))
        self.assertEqual((trade["food"], trade["coins"]), (20, 30))
        self.assertEqual(week, checkpoint)

    def test_forced_shortage_warning_then_rebuild(self):
        s = dict(initial(), name="Valleoca", turn=21, food=0, coins=0,
                 population=25, buildings=["market"])
        s, _ = advance(s, None)
        self.assertIn("1/3", offer(s)["hint"]["it"])
        self.assertFalse(advance(s, 0)[0]["shortages"])
        s = play(s, [None, None])
        self.assertTrue(s["ruins"])
        self.assertTrue(advance(s, None)[0]["ruins"])
        for vote in range(3):
            new, _ = advance(s, vote)
            self.assertFalse(new["ruins"])
            self.assertEqual(new["population"], 10)
            self.assertEqual(new["turn"], 25)
            self.assertEqual(new["buildings"], [])
            self.assertEqual(new["name"], s["name"])

    def test_full_map_and_regular_reviews(self):
        buildings = ["well", "market", "garden", "park", "mill", "school", "granary", "inn"]
        s = dict(initial(), name="Test", turn=7, buildings=buildings, food=200)
        for t in range(8, 61):
            self.assertFalse(any(o["building"] for o in offer(s)["options"]))
            s, story = advance(s, 1)
            self.assertEqual("30-turn review" in story["body"]["en"], t % 30 == 0)
            if t % 30 == 0:
                for k, v in s["baseline"].items():
                    self.assertEqual(s[k], v)
        self.assertEqual(s["buildings"], buildings)

    def test_invalid_choices(self):
        for vote in (True, False, 3, -1, 0.5, "1"):
            with self.assertRaises(ValueError):
                advance(initial(), vote)

    def test_replay_and_resource_bounds(self):
        rng = random.Random(123)
        for _ in range(15):
            s = dict(initial(), extra={"test": [True]})
            for turn in range(1, 151):
                original = deepcopy(s)
                poll = offer(s)
                self.bilingual(poll["title"])
                self.bilingual(poll["hint"])
                self.assertEqual(len(poll["options"]), 3)
                for option in poll["options"]:
                    self.bilingual(option["label"])
                    self.bilingual(option["effect"])
                i = rng.choice([None, 0, 1, 2])
                new, story = advance(s, i)
                self.bilingual(story["title"])
                self.bilingual(story["body"])
                self.assertEqual(s, original)
                self.assertEqual(new["extra"], s["extra"])
                self.assertIsNot(new["extra"], s["extra"])
                self.assertEqual((new, story), advance(json.loads(json.dumps(s)), i))
                self.assertEqual(new["turn"], turn)
                for k in ("food", "wood", "joy", "coins", "population"):
                    self.assertGreaterEqual(new[k], 0)
                self.assertLessEqual(new["joy"], 100)
                self.assertEqual(len(set(new["buildings"])), len(new["buildings"]))
                self.assertLessEqual(len(new["buildings"]), 8)
                s = new
