"""Contract checks for the language-neutral scene rendered in the README."""
from __future__ import annotations

import unittest
from copy import deepcopy
from io import BytesIO

from PIL import Image, ImageChops

from forktown.art import render


WORKS = ('garden', 'market', 'park', 'mill', 'well', 'bakery', 'school',
         'orchard', 'watchtower', 'workshop', 'granary', 'inn')
ROLES = ['farmer', 'carpenter', 'builder', 'scout', 'medic']


class ArtTests(unittest.TestCase):
    def test_map_is_a_reproducible_png_and_leaves_save_untouched(self):
        state = {'season': 'spring', 'buildings': ['market'], 'turn': 8}
        saved = deepcopy(state)
        first = render(state)
        second = render(state)
        self.assertEqual(state, saved)
        self.assertIsNot(first, second)
        self.assertEqual(first.mode, 'RGB')
        self.assertEqual(first.size, (1200, 696))
        stream = BytesIO()
        first.save(stream, format='PNG')
        with Image.open(stream) as reopened:
            self.assertEqual(reopened.tobytes(), second.tobytes())

    def test_four_distinct_seasons(self):
        seasons = ['spring', 'summer', 'autumn', 'winter']
        images = {render({'season': s, 'buildings': []}).tobytes() for s in seasons}
        self.assertEqual(len(images), 4)

    def test_each_work_changes_the_same_site_differently(self):
        def footprint(buildings):
            image = render({'season': 'summer', 'buildings': buildings})
            return image.crop((680, 300, 870, 510)).tobytes()
        places = {footprint([])}
        places.update(footprint([kind]) for kind in WORKS)
        self.assertEqual(len(places), len(WORKS)+1)

    def test_preview_predicts_the_changed_area_and_stops_when_full(self):
        for i in range(9):
            with self.subTest(count=i):
                state = {'season': 'winter', 'buildings': list(WORKS[:i])}
                now = render(state)
                preview = render(state, preview=True)
                highlighted = ImageChops.difference(now, preview).getbbox()
                if i == 8:
                    self.assertIsNone(highlighted)
                    break
                self.assertIsNotNone(highlighted)
                state['buildings'].append(WORKS[i])
                changed = ImageChops.difference(now, render(state)).getbbox()
                self.assertIsNotNone(changed)
                for axis in (0,1):
                    self.assertLess(changed[axis], highlighted[axis+2])
                    self.assertGreater(changed[axis+2], highlighted[axis])
                    self.assertLessEqual(changed[axis+2]-changed[axis], 210)

    def test_population_zero_signals_abandonment(self):
        state = {'season': 'autumn', 'buildings': [], 'population': 10}
        initial = render(state)
        abandoned = render(dict(state, population=0))
        self.assertNotEqual(initial.tobytes(), abandoned.tobytes())

    def test_arrivals_add_five_independent_details(self):
        state = {'season': 'spring', 'buildings': []}
        original = render(state)
        previous = render(dict(state, roles=[]))
        self.assertEqual(original.tobytes(), previous.tobytes())
        for i, role in enumerate(ROLES):
            with self.subTest(role=role):
                current = render(dict(state, roles=ROLES[:i+1]))
                change = ImageChops.difference(previous, current)
                self.assertIsNotNone(change.getbbox())
                alone = render(dict(state, roles=[role]))
                self.assertEqual(change.tobytes(), ImageChops.difference(original, alone).tobytes())
                previous = current

    def test_trades_stay_out_of_public_sites_and_previews(self):
        def details(works, preview=False):
            state = {'season': 'winter', 'buildings': works}
            before = render(state, preview=preview)
            after = render(dict(state, roles=ROLES), preview=preview)
            return ImageChops.difference(before, after).tobytes()

        expected = details([])
        for i in range(9):
            with self.subTest(filled=i):
                self.assertEqual(expected, details(WORKS[:i], preview=True))
        full = {'season': 'winter', 'buildings': WORKS[:8], 'roles': ROLES}
        self.assertEqual(render(full).tobytes(), render(full, preview=True).tobytes())

    def test_new_year_tree_is_local_and_distinct_in_every_season(self):
        for season in ('spring', 'summer', 'autumn', 'winter'):
            state = {'season': season, 'buildings': [], 'roles': ROLES}
            original = render(state)
            empty = render(dict(state, new_year_tree={}))
            self.assertEqual(original.tobytes(), empty.tobytes())
            stages = set()
            for stage in ('seed', 'sprout', 'sapling', 'tree', 'blossom'):
                with self.subTest(season=season, stage=stage):
                    planted = dict(state, new_year_tree={'stage': stage})
                    saved = deepcopy(planted)
                    image = render(planted)
                    self.assertEqual(planted, saved)
                    change = ImageChops.difference(original, image)
                    # Only the small clearing at the upper end of the path may change.
                    box = (159*3, 60*3, 196*3, 104*3)
                    self.assertIsNotNone(change.getbbox())
                    stages.add(image.crop(box).tobytes())
                    change.paste('black', box)
                    self.assertIsNone(change.getbbox())
            self.assertEqual(len(stages), 5)

    def test_new_year_tree_stays_clear_of_trades_buildings_and_previews(self):
        def footprint(works, roles, preview, stage):
            state = {'season': 'spring', 'buildings': works, 'roles': roles}
            planted = dict(state, new_year_tree={'stage': stage})
            return ImageChops.difference(render(state, preview), render(planted, preview))

        for stage in ('seed', 'blossom'):
            expected = footprint([], [], False, stage)
            for i in range(9):
                with self.subTest(filled=i, stage=stage):
                    actual = footprint(WORKS[:i], ROLES, True, stage)
                    self.assertIsNone(ImageChops.difference(expected, actual).getbbox())
