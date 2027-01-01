"""The valley of ForkTown. Original pixel artwork, CC BY 4.0.

All coordinates are in native pixels. The two banks share a fixed geometry
across turns and forks. Buildings are anchored at the foot of the front wall.
"""
from __future__ import annotations

from random import Random

from PIL import Image, ImageDraw, ImageEnhance


SITES = ((257, 165), (61, 129), (331, 161), (127, 199),
         (342, 111), (69, 181), (245, 91), (293, 205))
CABINS = ((134, 105), (108, 148), (292, 116))
INK, WOOD, OAK, HONEY = '#283941', '#633c31', '#ad633e', '#e4a04f'
IVORY, SNOW, ICE = '#fff2ca', '#fffdf0', '#b8d5df'
GRASS = {
    # Half-light, sun, tips of grass, cast shadows.
    'spring': ('#89bd62', '#a8cf64', '#d2e779', '#548b59'),
    'summer': ('#97b749', '#bfd657', '#f3e474', '#6e9340'),
    'autumn': ('#c59646', '#e6b458', '#f8d471', '#966947'),
    'winter': ('#c4dce4', '#e8eee8', '#fffdf1', '#91b3c9'),
}
LEAVES = {
    'spring': ('#276554', '#479453', '#8fc94b', '#c4e163'),
    'summer': ('#19574c', '#348644', '#6db73e', '#badd55'),
    'autumn': ('#853f32', '#c25931', '#ee9034', '#ffd05d'),
    'winter': ('#386169', '#629294', '#b0d1db', '#fffdf1'),
}
BLOSSOMS = ('#904153', '#d56370', '#f9958c', '#ffcfad')
PINE = ('#153f42', '#1d6452', '#338461', '#70ad62')
ROOF = ('#853531', '#c34a2b', '#f17435', '#ffab46')
SLATE = ('#293e54', '#375874', '#4b8193', '#7cafb3')
STRAW = ('#995129', '#c98030', '#efac3a', '#f8d16a')


class _Valley:
    def __init__(self, season, inhabited):
        self.inhabited = inhabited
        self.image = Image.new('RGB', (400, 232))
        self.pen = ImageDraw.Draw(self.image)
        self.winter = season == 'winter'
        self.spring = season == 'spring'
        self.grass, self.sun, self.tips, self.shadow = GRASS[season]
        self.leaves = LEAVES[season]
        self.rng = Random(31)

    def poly(self, color, *points, edge=None):
        self.pen.polygon(points, fill=color, outline=edge)

    def line(self, color, *points, w=1):
        self.pen.line(points, fill=color, width=w, joint='curve')

    def box(self, color, x, y, w, h):
        self.pen.rectangle((x, y, x + w - 1, y + h - 1), color)

    def oval(self, color, x, y, rx, ry):
        self.pen.ellipse((x - rx, y - ry, x + rx, y + ry), color)

    def sky(self):
        for y in range(65):
            t = min(y, 40)/40
            top = (95, 183, 203) if not self.winter else (95, 151, 192)
            horizon = (255, 234, 167)
            tone = tuple(round(a+(b-a)*t) for a, b in zip(top, horizon))
            self.box(tone, 0, y, 400, 1)
        for radius, color in [(18, '#ffecb3'), (16, '#fff7ca')]:
            self.oval(color, 267, 25, radius, radius)
        for x, y, s in [(234, 17, 4), (28, 12, 7), (185, 29, 6), (376, 8, 6),
                        (305, 22, 5), (59, 24, 5), (143, 13, 3)]:
            for j in range(9):
                self.oval(IVORY, x+self.rng.randint(-3*s, 3*s), y-1, s, self.rng.randint(1, s))
            self.box('#ffe0ae', x-4*s, y, 8*s, 2)
            self.box('#ffe0ae', x-3*s, y+1, 6*s, 2)
            self.box('#ffe0ae', x-6*s, y+1, 13*s, 1)
        for x, y in [(197, 15), (207, 10), (214, 18), (222, 13)]:
            self.line('#365868', x-3, y-1, x, y+1, x+2, y-1, x+3, y-1)
        # Three planes of mountain ridges.
        self.poly('#7eb0b6', 0, 64, 46, 26, 73, 47, 134, 22, 158, 38, 172, 28,
                  207, 46, 224, 36, 228, 37, 245, 29, 285, 44, 337, 22, 399, 33, 399, 68)
        for x, y in [(278, 33), (320, 16), (101, 7), (53, 20)]:
            self.poly('#698e9a', x-73, y+49, x-18, y+13, x-13, y+13, x, y,
                      x+24, y+17, x+30, y+18, x+80, y+54)
            self.poly('#456979', x, y, x+24, y+17, x+30, y+18, x+80, y+54,
                      x-12, y+52, x-1, y+26, x+9, y+29)
            self.poly(ICE, x-27, y+19, x-18, y+13, x-13, y+13, x, y, x+24, y+17,
                      x+9, y+12, x+11, y+17, x+1, y+10, x-10, y+20, x-9, y+14)
            self.poly(SNOW, x-27, y+19, x-18, y+13, x-13, y+13, x, y, x+2, y+7,
                      x-7, y+11, x-13, y+17, x-12, y+13)
        self.poly('#458378', 0, 35, 38, 39, 72, 32, 132, 43, 149, 42, 207, 60,
                  259, 50, 306, 39, 343, 41, 399, 20, 399, 96, 0, 96)
        for x in range(0, 400, 3):
            y = int(63 - abs(x-211)*.13)
            h = self.rng.randint(2, 10)
            self.poly('#316a60', x-4, y+12, x, y-h, x+4, y+12)
        self.poly(self.grass, 0, 57, 51, 53, 152, 62, 208, 59, 284, 64, 394, 47, 400, 57,
                  400, 232, 0, 232)
        self.poly(self.sun, 0, 123, 107, 81, 160, 79, 204, 63, 263, 76, 281, 70, 380, 95,
                  400, 171, 319, 226, 93, 222, 0, 186)
        for _ in range(1700):
            x, y = self.rng.randrange(400), self.rng.randrange(67, 232)
            color = self.rng.choice((self.grass, self.sun, self.tips))
            self.box(color, x, y, self.rng.randint(1, 5), 1)
            if self.rng.randrange(5) == 0:
                self.line(color, x-1, y-2, x+1, y, x+2, y-2)

    def river(self):
        left = [205, 59, 176, 77, 208, 94, 167, 114, 201, 133, 156, 157, 221, 192, 132, 232]
        right = [211, 59, 189, 77, 224, 94, 192, 114, 232, 133, 191, 157, 261, 192, 182, 232]
        shore = left + [v for i in range(len(right)-2, -1, -2) for v in right[i:i+2]]
        for color, thickness in [(self.shadow, 6), ('#965d3d', 4), ('#d48a4a', 2)]:
            self.line(color, *shore, w=thickness)
        self.poly('#39aeb4', *shore, edge='#205976')
        self.line('#297e9c', *left, w=2)
        self.line('#89e4d7', *right, w=2)
        for _ in range(2000):
            x, y = self.rng.randrange(138, 259), self.rng.randrange(63, 232)
            if self.image.getpixel((x, y)) == (57, 174, 180):
                self.box(self.rng.choice(('#6fded1', '#228da3', '#adebd7', '#3cc6bb')),
                         x-1, y, self.rng.randint(1, 5), 1)
        for x, y in [(177, 77), (216, 95), (170, 115), (168, 155), (214, 192), (148, 229)]:
            self.oval('#257e91', x, y+1, 6, 2)
            self.oval('#405e66', x, y, 4, 2)
            self.box('#91a695', x-3, y-2, 5, 2)
            self.box('#ceefdf', x-4, y+2, 7, 1)

    def roads(self):
        roads = [(13, 157, 66, 133, 91, 117, 111, 118, 124, 111, 145, 111, 166, 100),
                 (51, 202, 79, 185, 92, 169, 106, 158, 129, 160, 172, 137, 224, 110, 253, 106,
                  272, 121, 301, 121, 334, 128, 398, 96),
                 (111, 118, 146, 136, 172, 137), (108, 158, 135, 173, 158, 188, 128, 203),
                 (334, 128, 290, 149, 274, 142, 252, 131, 229, 110),
                 (286, 121, 269, 139, 289, 149, 275, 166, 311, 184, 343, 164, 397, 189),
                 (311, 184, 339, 208, 387, 218)]
        for col, w in [('#c59259', 7), ('#f1c978', 5)]:
            for path in roads:
                self.line(col, *path, w=w)
        for _ in range(3500):
            x, y = self.rng.randrange(400), self.rng.randrange(100, 231)
            if self.image.getpixel((x, y)) == (241, 201, 120):
                self.box(self.rng.choice(('#ffe3a0', '#d99f58')), x, y, 2, 1)

    def bridge(self):
        # A low arch, with railings on both sides.
        def rail(x, y):
            self.line(WOOD, x, y-6, x+24, y-21, x+46, y-29, w=2)
            self.line(HONEY, x, y-7, x+24, y-22, x+46, y-30)
            for i in (0, 12, 24, 36, 46):
                h = y-i//2-min(i, 46-i)//4
                self.box(WOOD, x+i-1, h-7, 3, 10)
                self.box('#ffd279', x+i-1, h-8, 3, 2)
        rail(171, 129)
        for i in range(47):
            x, y = 171+i, 129-i//2-min(i, 46-i)//4
            self.line(INK, x, y, x+13, y+7, x+13, y+10)
            self.line(OAK if i%4 else WOOD, x, y, x+12, y+6, w=2)
            if i%4 == 1:
                self.line('#f5b859', x, y, x+12, y+6)
        rail(184, 136)

    def pine(self, x, y, h):
        a, b, d, e = PINE
        if self.winter:
            d, e = ICE, SNOW
        self.oval(self.shadow, x+3, y, h//3, h//9)
        self.box(WOOD, x-1, y-h//2, 3, h//2+1)
        for n in (10, 8, 6, 4):
            r = max(2, h*n//38)
            yp = y-h + (n-4)*h//11
            base = yp + 2*r - 1
            self.poly(a, x, yp, x+r, base-1, x+2, base+2, x-r, base-1)
            self.poly(b, x, yp, x+1, base+1, x-r, base-1)
            self.poly(d, x, yp, x+r//2, base-r//2, x, base-r//2,
                      x-r//2, base-2, x-r//2, base-4, x-r, base-2)
            self.line(e, x-r+1, base-3, x, yp)
            self.line(a, x+1, base-2, x+r//2, base-4)
            for i in range(-r+1, r, 3):
                tip = base-1-abs(i)//4
                self.line(a if i > 0 else b, x+i, tip-1, x+i-1, tip+1)
                self.line(d if i > 0 else e, x+i+1, tip-3, x+i, tip-2)
            self.line(d, x+1, yp+4, x+2, yp+6)

    def tree(self, x, y, size, blossom=False, fruit=False):
        a, b, d, e = BLOSSOMS if blossom and self.spring else self.leaves
        s = size
        self.oval(self.shadow, x+4, y, s+1, 4)
        self.box(WOOD, x-2, y-s*2, 5, s*2+1)
        self.box(OAK, x-1, y-s*2, 2, s*2)
        self.line(WOOD, x, y-3, x+s//2, y-s-1, w=2)
        rng = Random(x+257*y)
        for dx, dy in [(1, 1), (5, 0), (-5, 1), (3, -5), (-4, -4), (0, -8)]:
            u, v = x+dx*s//8, y-2*s+dy*s//8
            r = s*2//3+rng.randrange(2)
            self.oval(a, u, v, r+1, r)
            self.oval(b, u, v-1, r, r-1)
            self.oval(d, u-1, v-2, r-1, r-2)
            self.oval(e, u-2, v-r+1, r//2, r//3)
            for _ in range(9):
                du = rng.randint(-r+1, r-2)
                dv = rng.randint(-r+1, r-2)
                tone = e if du+dv < 0 else b
                if du*du+dv*dv < r*r:
                    self.box(tone, u+du, v+dv, 2, 2)
                    self.box(tone, u+du+1, v+dv-1, 2, 1)
            self.box(e, u-4, v-1, 2, 1)
            if blossom and self.spring:
                self.box('#ffebc5', u-1, v-2, 2, 1)
                self.box('#ffebc5', u-3, v-4, 1, 1)
            if fruit:
                self.oval('#d64222', u+1, v, 1, 1)
                self.box('#ffd568', u, v-1, 1, 1)

    def house(self, x, y, kind, mirror):
        """Draw a half-timbered gable, then add the trades' distinctive signs."""
        roof = {'school': SLATE, 'workshop': SLATE, 'granary': STRAW,
                'inn': ('#722e3d', '#973645', '#c84642', '#f47c4c')}.get(kind, ROOF)
        if kind == 'cabin' and x == 108:
            roof = ('#953730', '#c04830', '#e8603e', '#ffb54d')
        if self.winter:
            roof = (roof[0], '#85acbf', ICE, SNOW)
        a, b, d, e = roof
        frame = Image.new('RGBA', (65, 65))
        pen = ImageDraw.Draw(frame)
        self.oval(self.shadow, x+4, y-4, 23, 7)
        # Front faces down and left. The ridge runs to the right, uphill.
        pen.polygon([13, 56, 31, 64, 50, 55, 50, 40, 13, 39], WOOD, INK)
        pen.polygon([14, 54, 31, 62, 31, 47, 22, 32, 14, 39], '#ffe0a2', WOOD)
        pen.polygon([31, 62, 49, 54, 49, 39, 31, 47], '#d09359', WOOD)
        pen.line([15, 40, 15, 54, 30, 61, 30, 44], OAK)
        pen.line([31, 60, 31, 46, 49, 38, 49, 53], WOOD, 2)
        pen.line([31, 51, 48, 43], WOOD)
        # Door and loft window.
        pen.polygon([19, 56, 19, 46, 25, 48, 25, 59], OAK, WOOD)
        pen.line([21, 48, 21, 56], HONEY)
        pen.point((23, 54), IVORY)
        pen.rectangle([20, 38, 24, 43], WOOD)
        pen.rectangle([21, 39, 23, 42], '#ffb52e')
        pen.line([22, 39, 22, 42], OAK)
        pen.line([18, 56, 25, 59], '#fae2ad')
        for u, v in [(34, 53), (42, 49)]:
            pen.polygon([u, v, u+4, v-2, u+4, v+3, u, v+5], '#ffcc51', WOOD)
            pen.line([u+1, v+2, u+3, v+1], IVORY)
            pen.line([u-1, v+6, u+5, v+3], WOOD)
            pen.line([u-1, v+5, u+2, v+4], '#4f7833')
            pen.point((u, v+4), '#f95141')
        pen.line([40, 47, 40, 56], WOOD)
        # Overhanging tiles. Keep the outlines continuous when mirrored.
        pen.polygon([10, 42, 10, 39, 22, 24, 42, 15, 54, 34, 54, 37, 33, 48, 22, 31], a, INK)
        pen.polygon([11, 39, 22, 25, 41, 17, 31, 32], e)
        pen.line([10, 40, 22, 27, 33, 45], WOOD, 2)
        pen.polygon([22, 26, 42, 16, 54, 34, 33, 45], b, WOOD)
        for k in range(4):
            u, v = 23+3*k, 26+4*k
            pen.line([u, v, u+18, v-9], d, 2)
            pen.line([u+1, v+2, u+19, v-7], a)
            for i in range(2+k%2*2, 19, 5):
                pen.line([u+i, v-i//2, u+i+1, v-i//2+2], b)
                pen.point((u+i-1, v-i//2), e)
        pen.line([11, 39, 22, 25, 42, 15], e, 2)
        pen.line([22, 26, 33, 44], d, 2)
        pen.line([33, 45, 54, 34], a, 2)
        if kind in ('cabin', 'bakery', 'inn', 'workshop'):
            pen.rectangle([36, 13, 41, 24], WOOD, INK)
            pen.rectangle([37, 14, 39, 23], OAK)
            pen.rectangle([35, 12, 42, 15], INK)
            pen.rectangle([36, 12, 41, 13], HONEY)
            if kind in ('bakery', 'workshop'):
                pen.rectangle([43, 9, 47, 27], WOOD, INK)
                pen.rectangle([42, 9, 48, 11], OAK)
            if self.inhabited:
                for i, (u, v, r) in enumerate([(39, 9, 2), (41, 6, 2), (45, 3, 3), (50, 1, 1)]):
                    pen.ellipse([u-r, v-r, u+r, v+r], (255, 247, 217, 180-i*26))
        if kind == 'school':
            pen.rectangle([27, 11, 36, 22], HONEY, WOOD)
            pen.polygon([24, 12, 31, 3, 39, 12], SLATE[1], INK)
            pen.ellipse([28, 13, 35, 20], IVORY, WOOD)
            pen.line([31, 14, 31, 17, 33, 18], INK)
            pen.line([31, 1, 31, 6], INK)
            pen.polygon([32, 1, 39, 2, 32, 4], ROOF[2])
        if kind in ('inn', 'bakery', 'workshop'):
            pen.line([47, 40, 56, 40, 56, 44], WOOD, 2)
            pen.rectangle([50, 43, 59, 51], WOOD, INK)
            if kind == 'inn':
                pen.polygon([52, 44, 57, 44, 56, 48, 55, 48, 55, 50, 54, 50, 54, 48, 53, 48], IVORY)
                pen.line([19, 44, 29, 48], ROOF[1], 3)
            elif kind == 'workshop':
                pen.line([52, 49, 56, 45], HONEY, 2)
                pen.line([54, 44, 57, 47], ICE, 2)
                pen.rectangle([18, 48, 26, 56], INK)
                pen.rectangle([19, 53, 25, 56], '#ed5320')
                pen.polygon([19, 56, 21, 51, 22, 54, 24, 52, 25, 56], '#ffce43')
            else:
                pen.line([52, 49, 57, 45], '#ffc452', 3)
                for i in (0, 2, 4):
                    pen.line([52+i, 48-i, 53+i, 49-i], IVORY)
                for i in range(6):
                    pen.polygon([32+3*i, 48-i, 35+3*i, 47-i, 39+3*i, 51-i, 36+3*i, 52-i],
                                IVORY if i%2 else ROOF[2])
        if kind == 'granary':
            pen.polygon([15, 44, 28, 49, 28, 59, 15, 53], OAK, WOOD)
            pen.line([16, 45, 27, 58], HONEY, 2)
            pen.line([16, 53, 27, 49], HONEY, 2)
            for u, v in [(42, 55), (49, 52), (45, 49)]:
                pen.rectangle([u, v, u+7, v+5], STRAW[2], WOOD)
                pen.line([u+3, v+1, u+3, v+4], STRAW[0])
        if kind == 'cabin' and x == 292:
            pen.line([47, 40, 47, 50], WOOD)
            pen.rectangle([46, 45, 48, 48], '#ffb32a', WOOD)
            pen.point((47, 46), IVORY)
            pen.line([48, 54, 51, 51, 53, 52, 55, 49], '#446a34', 3)
            pen.point((51, 50), ROOF[-1])
            pen.point((53, 52), IVORY)
        if mirror:
            frame = frame.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        self.image.paste(frame, (x-32, y-64), frame)

    def fence(self, x, y, n, sign):
        for h in (2, 5):
            self.line(WOOD, x, y-h, x+n*8, y+n*4*sign-h, w=2)
            self.line(HONEY, x, y-h-1, x+n*8, y+n*4*sign-h-1)
        for i in range(n+1):
            u, v = x+i*8, y+i*4*sign
            self.box(WOOD, u-1, v-8, 3, 9)
            self.box(OAK, u-1, v-7, 1, 7)
            self.box('#ffd88b', u-1, v-8, 3, 1)

    def garden(self, x, y):
        self.poly(WOOD, x-24, y-12, x, y-24, x+24, y-12, x, y)
        for j in range(5):
            u, v = x-19+5*j, y-11-2*j
            self.line('#c58843', u, v, u+18, v+9, w=3)
            for i in range(5):
                a, b = u+4*i, v+2*i
                self.oval('#5e582d', a, b, 2, 1)
                self.line('#87b734', a-1, b-2, a, b, a+1, b-2, w=2)
                self.box(['#d84922', '#f7a338', '#d1e856'][j%3], a, b-1, 2, 2)
        self.fence(x-22, y-13, 3, -1)

    def stall(self, x, y, tone):
        self.oval(self.shadow, x, y-4, 14, 5)
        for i in range(-9, 10, 9):
            self.box(WOOD, x+i, y-18, 2, 15)
        self.poly(WOOD, x-11, y-8, x+4, y-4, x+11, y-7, x+11, y-3, x+4, y, x-11, y-4)
        self.line(HONEY, x-10, y-7, x+4, y-3, x+10, y-6)
        for i in range(7):
            self.oval(('#79ac30', '#e74821', '#ffd75d')[i%3], x-9+3*i, y-9+i%4, 1, 1)
        self.poly(INK, x-14, y-19, x-5, y-26, x+13, y-21, x+13, y-16,
                  x+5, y-11, x-14, y-16)
        for i in range(6):
            u, v = x-13+i*3, y-19+i
            color = tone if i%2 else IVORY
            self.poly(color, u, v, u+3, v+1, u+11, v-6, u+8, v-7)
            self.box(color, u, v, 3, 3)

    def well(self, x, y):
        self.oval(self.shadow, x+2, y-3, 16, 5)
        for i in range(7, 0, -1):
            self.oval('#927767' if i%3 else WOOD, x, y-10+i, 11, 5)
        for i in range(-9, 11, 4):
            self.box('#6d524b', x+i, y-5-abs(i)//4, 1, 4)
        self.oval('#ddc593', x, y-10, 11, 5)
        self.oval('#276a82', x, y-10, 8, 3)
        for i in (-8, 7):
            self.box(WOOD, x+i, y-24, 3, 16)
            self.box(HONEY, x+i, y-24, 1, 15)
        self.line(WOOD, x-8, y-18, x+7, y-18, w=2)
        self.line(WOOD, x+1, y-18, x+1, y-12)
        self.poly(ROOF[1], x-15, y-23, x-7, y-32, x+4, y-35, x+14, y-24, x+3, y-20,
                  x-6, y-29, x-12, y-21, edge=INK)
        self.line(ROOF[3], x-15, y-23, x-7, y-32, x+4, y-35)
        for i in range(0, 8, 2):
            self.line(ROOF[2], x-6+i, y-31+i, x+4+i, y-34+i)
        self.line(WOOD, x+3, y-21, x+13, y-24)
        self.box(OAK, x-4, y-15, 7, 5)
        self.box(WOOD, x-4, y-14, 7, 1)
        self.box(HONEY, x-3, y-13, 1, 3)

    def tower(self, x, y, mill):
        self.oval(self.shadow, x+2, y-4, 17, 6)
        if mill:
            self.poly('#fbd59a', x-13, y-5, x-8, y-42, x+8, y-42, x+13, y-5,
                      x, y, edge=WOOD)
            self.poly('#c78c59', x, y-34, x+8, y-42, x+13, y-5, x, y)
            self.box(WOOD, x-6, y-13, 6, 10)
            self.box(INK, x+3, y-17, 4, 5)
            self.line(WOOD, x-12, y-6, x, y-1, x+12, y-6, w=2)
            self.line(OAK, x-11, y-8, x, y-4, x+11, y-8)
            self.line(WOOD, x-9, y-27, x, y-23, x+10, y-27, w=2)
            self.box(HONEY, x-4, y-12, 2, 8)
            self.box(IVORY, x-4, y-10, 1, 1)
            self.box(IVORY, x+4, y-16, 2, 3)
        else:
            for i in (-8, 6):
                self.box(WOOD, x+i, y-31, 4, 29)
                self.box(OAK, x+i, y-30, 2, 28)
            for j in (0, 12):
                self.line(WOOD, x-6, y-3-j, x+8, y-15-j, w=2)
                self.line(WOOD, x-6, y-15-j, x+8, y-3-j, w=2)
            self.box(WOOD, x-12, y-42, 25, 16)
            self.box(INK, x-10, y-39, 21, 7)
            self.box(HONEY, x-1, y-39, 2, 7)
            self.box('#ffc63f', x+5, y-36, 3, 4)
            self.fence(x-12, y-29, 2, 1)
            self.line(INK, x, y-60, x, y-50)
            self.poly(ROOF[2], x+1, y-60, x+12, y-57, x+1, y-54)
        self.poly(ROOF[1], x-15, y-39, x, y-53, x+15, y-39, x, y-36, edge=INK)
        self.poly(ROOF[2], x-13, y-40, x, y-51, x-3, y-39)
        if mill:
            u, v = x-3, y-32
            for dx, dy in [(1, 1), (-1, 1), (1, -1), (-1, -1)]:
                a, b = u+dx*19, v+dy*19
                self.poly(IVORY, a, b, a-5*dy, b+5*dx, u+5*dx-4*dy, v+5*dy+4*dx,
                          u+5*dx, v+5*dy, edge=WOOD)
                self.line(WOOD, u, v, a, b, w=2)
                for i in (9, 14):
                    p, q = u+i*dx, v+i*dy
                    self.line('#c69458', p, q, p-4*dy, q+4*dx)
            self.oval(WOOD, u, v, 3, 3)
            self.oval(HONEY, u-1, v-1, 1, 1)

    def building(self, kind, x, y):
        if kind == 'garden':
            self.garden(x, y)
        elif kind == 'market':
            self.stall(x+8, y-9, '#248379')
            self.stall(x-8, y, '#de4126')
        elif kind == 'park':
            self.tree(x+7, y-10, 12, blossom=True)
            self.oval('#faedc1', x-10, y-6, 10, 4)
            self.oval('#69cdd0', x-10, y-6, 8, 3)
            self.line(IVORY, x-15, y-7, x-13, y-12, x-10, y-10, x-10, y-15,
                      x-10, y-10, x-7, y-12, x-5, y-7)
            self.oval(IVORY, x-10, y-6, 4, 1)
            self.box('#c98c5d', x-11, y-10, 3, 5)
            self.fence(x+3, y-5, 2, -1)
        elif kind == 'orchard':
            for dx, dy in [(0, 18), (-12, 10), (11, 6), (-3, 0)]:
                self.tree(x+dx, y-dy, 8, fruit=True)
        elif kind == 'well':
            self.well(x, y)
        elif kind in ('mill', 'watchtower'):
            self.tower(x, y, kind == 'mill')
        else:
            self.house(x, y, kind, x > 200)

    def duck(self, x, y):
        self.oval('#216d80', x, y+1, 4, 1)
        self.oval(IVORY, x, y-1, 3, 2)
        self.box(SNOW, x+1, y-6, 3, 6)
        self.box(INK, x+3, y-5, 1, 1)
        self.box('#ff9933', x+4, y-4, 2, 1)
        self.box(ICE, x-3, y-1, 4, 1)
        self.box(SNOW, x-6, y+1, 3, 1)

    def sheep(self, x, y):
        self.oval(self.shadow, x+1, y, 6, 2)
        self.box(INK, x-3, y-3, 2, 4)
        self.box(INK, x+2, y-3, 2, 4)
        self.oval('#a88768', x, y-4, 5, 3)
        self.oval(IVORY, x, y-5, 5, 3)
        self.box(SNOW, x-2, y-8, 4, 2)
        self.oval(INK, x+4, y-5, 2, 3)
        self.box(IVORY, x+2, y-8, 4, 1)
        self.box(SNOW, x+5, y-6, 1, 1)

    def villager(self, x, y, color):
        self.oval(self.shadow, x+1, y, 4, 1)
        self.box(INK, x-2, y-3, 2, 4)
        self.box(INK, x+1, y-3, 2, 4)
        self.box(INK, x-3, y-8, 7, 6)
        self.box(color, x-2, y-8, 5, 5)
        self.box('#ef9f67', x-3, y-5, 1, 2)
        self.box('#ef9f67', x+3, y-5, 1, 2)
        self.box(HONEY, x-1, y-6, 1, 1)
        self.box(IVORY, x-2, y-8, 4, 1)
        self.box(WOOD, x-3, y-13, 6, 6)
        self.box('#feb376', x-3, y-11, 4, 3)
        self.box(INK, x-2, y-10, 1, 1)
        self.box(color, x-3, y-14, 6, 3)
        self.box('#ffce4d', x-4, y-12, 7, 1)
        self.box(IVORY, x-2, y-14, 2, 1)

    def haystacks(self, x, y):
        self.oval(self.shadow, x+2, y-2, 12, 4)
        for u, v in [(x+4, y-5), (x-4, y)]:
            self.poly(STRAW[1], u-7, v-2, u-5, v-11, u, v-16, u+5, v-11,
                      u+7, v-2, u, v, edge=WOOD)
            self.poly(STRAW[2], u-6, v-3, u-4, v-10, u, v-15, u+2, v-3)
            for dx in (-5, -2, 1, 4):
                self.line(STRAW[3], u+dx, v-4, u+dx//2, v-11)
            self.line(IVORY if self.winter else '#ffeb78', u-4, v-10, u, v-14, u+3, v-11)
            self.line(WOOD, u-5, v-8, u, v-7, u+5, v-8)

    def timber(self, x, y):
        self.oval(self.shadow, x+1, y-6, 13, 5)
        # Six logs stacked by the roadside, cut ends facing the bridge.
        ends = [(x+11-5*i-2*row, y-8+2*i-4*row) for row in range(3) for i in range(3-row)]
        for u, v in ends:
            self.line(WOOD, u-11, v-5, u, v, w=6)
            self.line(OAK, u-11, v-6, u, v-1, w=3)
            self.line(SNOW if self.winter else HONEY, u-11, v-7, u, v-2)
        for u, v in ends:
            self.oval(WOOD, u, v, 3, 3)
            self.oval('#ffdb91', u, v, 2, 2)
            self.box(OAK, u, v, 1, 2)

    def riverside_hut(self, x, y):
        self.oval(self.shadow, x, y-4, 12, 4)
        self.poly(OAK, x-11, y-5, x-11, y-13, x+10, y-13, x+10, y-4,
                  x, y+1, edge=INK)
        self.poly('#ffe09a', x-11, y-5, x-11, y-13, x-6, y-18,
                  x, y-9, x, y, edge=WOOD)
        self.box(WOOD, x-8, y-10, 5, 7)
        self.box(HONEY, x-7, y-9, 1, 6)
        self.box(INK, x+3, y-9, 5, 5)
        self.box('#ffce49', x+4, y-8, 3, 3)
        self.line(IVORY, x+5, y-8, x+5, y-6)
        self.poly(ICE if self.winter else ROOF[1], x-12, y-12, x-6, y-20,
                  x+5, y-24, x+12, y-14, x+1, y-9, x-6, y-17,
                  x-11, y-11, edge=INK)
        for i in (0, 2, 4):
            self.line(SNOW if self.winter else ROOF[2], x-5+i, y-19+i*2,
                      x+5+i, y-23+i*2)
        self.line(SNOW if self.winter else ROOF[3], x-12, y-13, x-6, y-20, x+5, y-24)

    def signpost(self, x, y):
        self.oval(self.shadow, x+2, y, 5, 2)
        self.box(WOOD, x-2, y-18, 4, 19)
        self.box(HONEY, x-1, y-17, 1, 17)
        for dx, v, tone in [(1, y-14, '#e95e31'), (-1, y-7, '#258e95')]:
            self.poly(tone, x-5*dx, v-3, x+6*dx, v-3, x+10*dx, v,
                      x+6*dx, v+3, x-5*dx, v+3, edge=INK)
            self.line(IVORY, x+4*dx, v-1, x+6*dx, v, x+4*dx, v+1)
            self.box(IVORY, x, v, 1, 1)

    def infirmary(self, x, y):
        self.oval(self.shadow, x, y-4, 11, 4)
        self.poly(SNOW, x-11, y-6, x-4, y-20, x+5, y-23, x+11, y-6,
                  x+2, y, edge=INK)
        self.poly('#c3dfcf', x-3, y-19, x+4, y-22, x+10, y-6, x+3, y-1)
        self.poly(INK, x-8, y-5, x-4, y-14, x-2, y-3)
        self.line('#216365', x-11, y-6, x-4, y-20, x+5, y-23)
        self.line('#247e72', x+2, y-2, x+10, y-7, w=2)
        self.box('#057463', x+3, y-16, 3, 8)
        self.box('#057463', x, y-13, 8, 3)

    def new_year_tree(self, x, y, stage):
        """One planting by the upper path. The little sign marks it even in winter."""
        mature = stage in ('tree', 'blossom')
        if mature:
            self.tree(x, y, 9)
        self.oval(self.shadow, x, y+1, 11, 4)
        self.oval(WOOD, x, y, 8, 3)
        self.oval('#a85d36', x, y-1, 7, 3)
        self.line('#dd8e4a', x-6, y-1, x-3, y-3, x+3, y-3)
        for dx, dy in [(-5, 0), (-3, 1), (3, 0), (5, -2)]:
            self.box(WOOD, x+dx, y+dy, 2, 1)
            self.box(HONEY, x+dx, y+dy-1, 1, 1)

        # A painted sprout on a little red arrow, shared by both languages.
        u, v = x-15, y+1
        self.oval(self.shadow, u+1, v, 4, 1)
        self.box(WOOD, u-1, v-15, 3, 16)
        self.box(HONEY, u-1, v-15, 1, 15)
        self.poly('#b8352a', u-5, v-14, u+3, v-14, u+8, v-10,
                  u+3, v-5, u-5, v-5, edge=INK)
        self.line('#ff9441', u-4, v-13, u+3, v-13, u+6, v-10)
        self.line(IVORY, u, v-6, u, v-9, u+3, v-12)
        self.box(IVORY, u+2, v-12, 3, 2)
        self.box(IVORY, u+1, v-11, 2, 2)
        self.box(IVORY, u-3, v-10, 2, 2)
        self.box(IVORY, u-2, v-9, 2, 2)

        if stage == 'seed':
            # A golden kernel peeking out of the furrow under a glint of light.
            self.oval(WOOD, x, y-2, 4, 3)
            self.poly('#ffac24', x-3, y-2, x-1, y-4, x+3, y-5, x+2, y-2, x, y)
            self.line(IVORY, x-2, y-2, x, y-4, x+2, y-4)
            self.line(OAK, x-3, y, x+1, y-1, x+4, y)
            for dx, dy, r in [(0, -11, 3), (6, -7, 1)]:
                self.oval('#e89321', x+dx, y+dy, r-1, r-1)
                self.line('#ffce31', x+dx-r, y+dy, x+dx+r, y+dy)
                self.line('#ffce31', x+dx, y+dy-r, x+dx, y+dy+r)
                self.line(SNOW, x+dx, y+dy-r+1, x+dx, y+dy+r-1)
                self.box(SNOW, x+dx-1, y+dy, 3, 1)
        elif not mature:
            # The first pair of leaves; the young tree then puts out two branches.
            young = stage == 'sapling'
            height = 17 if young else 8
            self.box(WOOD if young else PINE[0], x-1, y-height, 3, height)
            self.box(HONEY if young else '#94c73c', x, y-height, 1, height-1)
            leaves = [(0, 0, -1), (0, -2, 1)]
            if young:
                # The medic's wooden stake, fastened with a red cloth tie.
                self.box(WOOD, x+4, y-10, 3, 10)
                self.box(HONEY, x+4, y-10, 1, 10)
                self.box(IVORY, x+4, y-10, 3, 1)
                self.line(ROOF[0], x-1, y-6, x+6, y-4, w=2)
                self.line(ROOF[2], x-1, y-7, x+6, y-5)
                leaves.extend([(-2, 7, -1), (3, 6, 1)])
            for dx, dy, side in leaves:
                a, b = x+dx, y-height+dy
                self.line(PINE[0], x, b+3, a, b, w=2)
                self.poly('#55aa46', a, b, a+side, b-3, a+6*side, b-4,
                          a+5*side, b, a+2*side, b+1, edge=PINE[0])
                self.line('#e3ef62', a+2*side, b-2, a+4*side, b-3)
        else:
            self.box(WOOD, x-2, y-5, 5, 5)
            self.box(OAK, x-1, y-5, 2, 5)
            self.line(WOOD, x-1, y-3, x-4, y)
            self.line(WOOD, x+1, y-3, x+4, y-1)
            if stage == 'blossom':
                for dx, dy in [(-1, -28), (-6, -23), (4, -23), (-1, -19),
                               (8, -17), (-8, -16), (3, -13)]:
                    a, b = x+dx, y+dy
                    self.oval(BLOSSOMS[0], a, b, 3, 3)
                    self.oval(BLOSSOMS[1], a, b-1, 3, 2)
                    for i, j in [(-2, 0), (0, -2), (1, 0), (0, 1)]:
                        self.box('#ffdfce', a+i, b+j, 2, 2)
                    self.box('#ff9f1e', a, b, 1, 1)
                for dx, dy in [(-6, -5), (7, -7), (10, -2), (6, 2), (-4, 2)]:
                    self.box(BLOSSOMS[1], x+dx, y+dy, 2, 1)
                    self.box('#ffdfce', x+dx, y+dy-1, 1, 1)

    def empty_plot(self, x, y):
        # A separate RNG keeps unrelated meadows identical after a vote.
        rng = Random(x)
        for _ in range(19):
            u, v = x+rng.randint(-19, 18), y-rng.randint(3, 19)
            self.line(self.shadow, u, v, u+1, v+2, u+2, v)
            self.box(rng.choice((IVORY, '#ffb132', '#fa6742')), u, v, 2, 2)
        if x in (257, 69, 342):
            self.sheep(x-4, y-9)
            self.sheep(x+10, y-4)
        elif x in (61, 331):
            self.tree(x+7, y-10, 9, blossom=True)
        else:
            self.pine(x-10, y-12, 16)
            self.pine(x, y-8, 20)

    def highlight(self, x, y):
        points = [x-27, y-10, x, y-24, x+27, y-10, x, y+4, x-27, y-10]
        self.line(INK, *points, w=5)
        self.line('#ffcb28', *points, w=3)
        self.line(IVORY, *points)
        self.poly('#ffcf28', x-6, y-38, x+6, y-38, x+6, y-31, x+12, y-31,
                  x, y-18, x-12, y-31, x-6, y-31, edge=INK)
        self.line(IVORY, x-5, y-32, x-5, y-37, x+5, y-37)
        self.line(IVORY, x-9, y-30, x, y-21)

    def draw(self, buildings, preview, roles, tree_stage=None):
        self.sky()
        self.river()
        self.roads()
        planted = tree_stage in ('seed', 'sprout', 'sapling', 'tree', 'blossom')
        # Small groups of rushes break up the angular banks.
        for x, y in [(175, 87), (196, 99), (160, 119), (228, 139), (191, 149),
                    (150, 160), (175, 175), (213, 190), (248, 182), (271, 196),
                    (217, 219), (124, 221)]:
            if planted and (x, y) == (175, 87):
                continue  # Clear the rushes behind the new planting.
            for i in (0, 3, 6):
                h = 3+(x+i)%5
                self.line('#427343', x+i-1, y-h, x+i, y)
                self.line('#6a9a44', x+i+2, y-h+2, x+i, y)
                self.box('#ac6337', x+i-1, y-h-2, 1, 3)
        self.bridge()
        for x, y in [(205, 132), (181, 154), (235, 188), (221, 197)]:
            self.duck(x, y)
        for x, y in [(62, 94), (76, 137), (108, 132), (113, 167), (140, 134),
                    (166, 125), (172, 193), (144, 215), (240, 101), (236, 132),
                    (224, 177), (274, 171), (317, 122), (335, 174), (348, 188)]:
            for j in range(6):
                u, v = x+(j*5)%9, y+(j*7)%5
                self.line(self.shadow, u-1, v-1, u+1, v)
                self.box((IVORY, '#ffb123', '#ed6642')[j%3], u, v-2, 2, 1)
        for x, y, n, d in [(19, 110, 4, -1), (88, 95, 3, -1), (281, 89, 4, -1),
                        (360, 144, 3, -1), (151, 153, 2, -1), (310, 180, 4, -1),
                        (36, 177, 3, -1), (86, 202, 3, -1), (266, 192, 2, -1)]:
            self.fence(x, y, n, d)
        # Painter's order. Each object in the scene is rooted at (x, y).
        items = []
        for x in range(-4, 411, 8):
            if 166 < x < 234:
                continue
            y = int(69-abs(x-205)*.045) + self.rng.randrange(8)
            items.append((y, self.pine, (x, y, self.rng.randint(11, 28))))
        for x, y in [(13, 77), (33, 73), (53, 76), (73, 83), (96, 78), (162, 83),
                    (237, 73), (275, 74), (309, 80), (354, 77), (379, 86), (397, 69),
                    (16, 109), (381, 128), (388, 149), (25, 160), (37, 202), (368, 186),
                    (377, 214), (82, 238), (116, 242), (254, 238), (324, 241)]:
            blossom = x in (33, 73, 96, 162, 275, 309, 379, 381, 25, 368, 82, 116, 324)
            items.append((y, self.tree, (x, y, self.rng.randint(8, 12), blossom)))
        for x, y in [(0, 99), (9, 132), (27, 123), (8, 168), (33, 173), (21, 195),
                    (395, 107), (372, 105), (362, 125), (398, 158), (384, 173),
                    (316, 94), (160, 97), (93, 114), (77, 155), (272, 100), (210, 88),
                    (150, 176), (173, 200), (247, 223), (349, 195)]:
            items.append((y, self.pine, (x, y, self.rng.randint(20, 36))))
        for x in list(range(0, 123, 12)) + list(range(247, 421, 12)):
            y = 247-max(0, 70-min(x, 400-x))//2 + self.rng.randrange(11)
            items.append((y, self.pine, (x, y, self.rng.randint(29, 55))))
        for x, y in CABINS:
            items.append((y, self.building, ('cabin', x, y)))
        # Trades use gaps along the paths, never the eight public sites.
        for role, detail, x, y in [
                ('farmer', self.haystacks, 101, 96),
                ('carpenter', self.timber, 142, 131),
                ('builder', self.riverside_hut, 167, 210),
                ('scout', self.signpost, 226, 110),
                ('medic', self.infirmary, 294, 135)]:
            if role in roles:
                items.append((y, detail, (x, y)))
        if planted:
            items.append((98, self.new_year_tree, (180, 97, tree_stage)))
        for i, (x, y) in enumerate(SITES):
            if i < len(buildings):
                items.append((y, self.building, (buildings[i], x, y)))
            elif not preview or i != len(buildings):
                items.append((y, self.empty_plot, (x, y)))
        for x, y, color in [(94, 113, ROOF[2]), (152, 143, '#4e86a2'), (271, 126, ROOF[2]),
                          (301, 149, '#559641'), (128, 164, '#ab4763'), (315, 185, ROOF[2])]:
            if self.inhabited:
                items.append((y, self.villager, (x, y, color)))
        for _, fn, args in sorted(items, key=lambda item:item[0]):
            fn(*args)
        if preview and len(buildings) < len(SITES):
            self.highlight(*SITES[len(buildings)])


def render(state, preview=False) -> Image.Image:
    """Return a static map. Preview marks the next available plot, if any."""
    inhabited = state.get('population', 10) > 0
    valley = _Valley(state['season'], inhabited)
    valley.draw(state['buildings'], preview, state.get('roles', ()),
                state.get('new_year_tree', {}).get('stage'))
    if not inhabited:
        valley.image = ImageEnhance.Color(valley.image).enhance(.25)
    return valley.image.resize((1200, 696), Image.Resampling.NEAREST)
