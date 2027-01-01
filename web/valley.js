// The same native pixel grid as forktown/art.py. Artwork: 0x0DC and contributors,
// CC BY 4.0. Transient gestures are local, never part of a vote or a town save.
const WIDTH = 400, HEIGHT = 232;
const WINDOWS = [[124,82,2,4], [147,91,3,4], [120,131,3,4], [303,93,3,4], [287,105,4,3], [172,203,2,3]];
const REFLECTIONS = [[189,162], [212,181], [209,152], [217,137], [195,191], [228,204], [178,159], [194,79]];
// Keep the scout's sign at (226,110) and the New Year tree clear.
const LANTERNS = [[175,123], [214,107], [195,114], [163,136], [238,114],
  [254,115], [138,157], [115,164], [260,139], [280,150]];
const WALK = [[278,121], [264,114], [253,106], [239,108], [225,110], [205,118]];
const HEART = ['.xx...xx.', 'xrrx.xrrx', 'xrwrrrfrx', 'xrrrrrrrx', '.xrrrrrx.', '..xrrrx..', '...xrx...', '....x....'];
const TRAVELER = ['...dddd...', '..dbllld..', '.dbbblbbd.', '.dbbbbbbd.', 'ddllllllld', '.dhsssshd.',
  '.dsdssdsd.', '.dmssssmd.', '..dssssd..', '.drrrrryd.', 'dldbbybbld', 'dbdbbbydbd', 'dsdbbbydsd',
  '.ddbblbdd.', '..dddddd..', '..dh..hd..', '..dd..dd..'];
const LAMP = ['....ddd....', '...dyyyd...', '...d...d...', '..ddddddd..', '.drrrrrrrd.', 'ddddddddddd',
  '.doyyyyyod.', '.dywwwwwyd.', '.dywwwwwyd.', '.dywwwwwyd.', '.doyyyyyod.', '..ddddddd..', '...dyyyd...', '....ddd....'];
const SMALL_LAMP = ['..ddd..', '.dryrd.', 'ddddddd', 'dywwwyd', 'dywwwyd', 'doyyyod', '.ddddd.'];
const BELL = ['......d......', '.....drd.....', '....drrrd....', '...drhrrrd...', '..drhrrrrrd..',
  '.drhrrrrrrrd.', 'ddddddddddddd', '.dh.......hd.', '.dh.......hd.', '.dh.......hd.',
  '.dh.......hd.', '.dh.......hd.', '.dh.......hd.', '.dh.......hd.', '.dh.......hd.', '.dh.......hd.'];
const SHEEP = ['..wwwiww...', '.wwwwwwwwi.', 'wwwwwwwwwii', 'wiiiiiiiiii', '.iiiiiiaaa.', '..aaaaaaa..'];
const DUCK = ['........wwi..', '........wdioo', '........wio..', '.w......wi...', '..wwwwwwwi...',
  '...wccccii...', '....iiiii....'];
const HEART_PALETTE = {x:'#742c29', w:'#fff2d6', r:'#fd6756', f:'#ff9a72'};
const COAT = {d:'#302d35', b:'#345da9', l:'#80ccfa', s:'#ffcd8b', h:'#563337', m:'#c87440', r:'#cb4332', y:'#ffe382'};
const WOOD = {d:'#4c2b21', r:'#b84027', h:'#da8b48', o:'#f59a28', y:'#ffcf4b', w:'#fffde0'};
const WOOL = {w:'#fffdf0', i:'#fff2ca', d:'#283941', a:'#a88768', c:'#b8d5df', o:'#ff9933'};
const {round, floor, sin, cos, PI} = Math;
const clamp = x => Math.min(1, Math.max(0, x));

export function createValley(canvas) {
  canvas.width = WIDTH;
  canvas.height = HEIGHT;
  const c = canvas.getContext('2d');
  if (!c) return { update() {}, play() {}, destroy() {} };
  c.imageSmoothingEnabled = false;
  const doc = canvas.ownerDocument;
  let scene = { light: 'day', players: 0, stage: null, motion: false, season: 'spring' };
  let elapsed = 0, frame = null, last = null, destroyed = false;
  let effect = '', began = 0;

  function box(x, y, w, h, color) {
    c.fillStyle = color;
    c.fillRect(round(x), round(y), w, h);
  }

  function glow(x, y, radius, center, edge = 'rgba(255,176,44,0)') {
    const g = c.createRadialGradient(x, y, 0, x, y, radius);
    g.addColorStop(0, center);
    g.addColorStop(1, edge);
    box(x - radius, y - radius, 2 * radius, 2 * radius, g);
  }

  function sprite(x, y, rows, colors, mirror = false) {
    rows.forEach((row, j) => {
      for (let i = 0; i < row.length; i++) {
        const color = colors[row[i]];
        if (color) box(x + (mirror ? row.length - 1 - i : i), y + j, 1, 1, color);
      }
    });
  }

  function star(x, y, bright) {
    if (bright) {
      box(x - 1, y, 3, 1, '#fff7c0');
      box(x, y - 2, 1, 5, '#fff7c0');
    }
    box(x, y, 1, 1, '#fffef5');
  }

  function heart(x, y) {
    sprite(x - 4, y - 4, HEART, HEART_PALETTE);
  }

  function nightSky(t) {
    glow(267, 24, 34, 'rgba(158,196,255,.52)', 'rgba(111,154,255,0)');
    for (let j = -15; j <= 15; j++) {
      const dx = round(Math.sqrt(225 - j * j));
      box(267 - dx, 24 + j, dx * 2 + 1, 1, '#e1edff');
    }
    box(258,18,4,3,'#c4d6ef');
    box(262,16,2,3,'#c4d6ef');
    box(270,31,5,2,'#c4d6ef');
    box(274,28,3,3,'#c4d6ef');
    for (let i = 0; i < 42; i++) {
      const x = (i * 59 + 12) % 397, y = (i * 13 + 2) % 23 + 1;
      if (Math.abs(x - 267) < 20) continue;
      c.globalAlpha = .6 + .35 * sin(i + t * 1.35);
      star(x, y, i % 10 === 1);
    }
    c.globalAlpha = 1;
  }

  function atmosphere(t) {
    const night = scene.light === 'night';
    if (night || scene.light === 'dusk') {
      const g = c.createLinearGradient(0, 0, 0, HEIGHT);
      g.addColorStop(0, night ? 'rgba(12,21,69,.92)' : 'rgba(151,52,84,.58)');
      g.addColorStop(.21, night ? 'rgba(15,30,87,.68)' : 'rgba(251,127,42,.27)');
      g.addColorStop(.56, night ? 'rgba(8,23,67,.64)' : 'rgba(105,43,69,.21)');
      g.addColorStop(1, night ? 'rgba(5,21,59,.72)' : 'rgba(70,28,69,.36)');
      box(0, 0, WIDTH, HEIGHT, g);
      if (night) nightSky(t);
      else glow(267, 25, 75, 'rgba(255,229,117,.69)');
      for (const [x, y, w, h] of WINDOWS) {
        glow(x + 1, y + 1, night ? 13 : 8, night ? 'rgba(255,169,50,.72)' : 'rgba(255,191,55,.52)');
        box(x, y, w, h, '#ffd25a');
        box(x, y, 1, h - 1, '#fff5b4');
      }
      if (scene.season !== 'winter') {
        for (let i = 0; i < 11; i++) {
          const x = 50 + (i * 131) % 296 + 5 * sin(t * .7 + i * 3);
          const y = 100 + (i * 37) % 109 + 4 * cos(t * .8 + i);
          c.globalAlpha = (night ? .6 : .32) + .28 * sin(t * 2 + i);
          glow(x, y, 4, '#fff682');
          box(x, y, 1, 1, '#ffffd4');
        }
      }
    }
    if (scene.season === 'winter') {
      c.globalAlpha = .72;
      for (let i = 0; i < 44; i++) {
        box((i * 97) % WIDTH + 4 * sin(t + i), (i * 17 + (4 + i % 4) * t) % HEIGHT, 1, 1, '#fffdf0');
      }
    }
    for (const [x, y] of REFLECTIONS) {
      const s = sin(1.8 * t + x);
      c.globalAlpha = .3 + .26 * s;
      box(x + s * 2, y, 4, 1, '#ecffff');
      box(x - 2 + s * 2, y + 2, 2, 1, '#e2ffff');
    }
    for (const [x, y] of [[141,52], [115,95], [286,65]]) {
      for (let i = 0; i < 4; i++) {
        const f = (t * .22 + i * .25 + x * .01) % 1;
        const r = 2 + floor(f * 4);
        c.globalAlpha = (1 - f) * .4;
        box(x + 8 * f + 2 * sin(f * 7 + t * .4) - 1, y - 3 - f * 17, r, r - 1, '#ffe5cf');
      }
    }
    c.globalAlpha = 1;
  }

  function lanterns(t, age) {
    const count = Math.min(LANTERNS.length, scene.players);
    for (let i = 0; i < count; i++) {
      const [x, y] = LANTERNS[i];
      const s = sin(t * 4 + i * 3);
      const flash = effect === 'arrival' && i === count - 1 && age < 2.2
        ? clamp(1 - Math.abs(age - 1.4) / .8) : 0;
      const small = i >= 3, center = y - (small ? 7 : 10);
      box(x - 1, y - 6, 3, 8, '#583727');
      box(x, y - 5, 1, 6, '#d88946');
      glow(x, center, (small ? 10 : 15) + round(s + flash * 6),
        scene.light === 'day' ? 'rgba(255,225,96,.85)' : 'rgba(255,187,52,.96)');
      const colors = s < -.65 ? {...WOOD, w:'#fff0a5'} : WOOD;
      if (small) sprite(x - 3, y - 10, SMALL_LAMP, colors);
      else sprite(x - 5, y - 18, LAMP, colors);
      if (flash) {
        for (let j = 0; j < 7; j++) {
          const a = j * PI * 2 / 7, radius = 9 + 13 * (1 - flash);
          star(x + cos(a) * radius, center + sin(a) * radius, flash > .6);
        }
      }
    }
    // A single shared constellation after the ten founding lanterns.
    if (scene.players > LANTERNS.length) {
      for (let i = 0; i <= 8; i++) {
        const angle = PI * i / 8;
        star(203 + cos(angle) * 29, 119 - sin(angle) * 35, sin(t * 2 + i) > .5);
      }
    }
  }

  function welcome(t, age) {
    const wave = effect === 'wave';
    if (!wave && effect !== 'arrival') return;
    if (age >= 7) return;
    // Keep an unanimated, final pose for visitors who prefer less motion.
    const progress = wave || !scene.motion ? 1 : clamp(age / 1.9);
    const pos = progress * (WALK.length - 1), i = Math.min(WALK.length - 2, floor(pos));
    const a = WALK[i], b = WALK[i + 1], fraction = pos - i;
    const x = round(a[0] + (b[0] - a[0]) * fraction);
    const y = round(a[1] + (b[1] - a[1]) * fraction);
    const step = progress < 1 ? floor(age * 8) % 2 : 0;
    const figure = TRAVELER.slice();
    if (step) figure[16] = '.dd....dd.';
    c.globalAlpha = clamp(7 - age);
    box(x - 6, y - 1, 12, 2, 'rgba(35,25,53,.36)');
    if (wave && age < 2.5) {
      figure[10] = 'dldbbybbd.';
      figure[11] = 'dbdbbbyd..';
      figure[12] = 'dsdbbbyd..';
      box(x + 3, y - 8, 3, 2, COAT.d);
      box(x + 4, y - 9, 2, 2, COAT.l);
      box(x + 4 + floor(age * 5) % 2, y - 11, 2, 2, COAT.s);
    }
    sprite(x - 5, y - 17 - step, figure, COAT);
    if (progress === 1) heart(x, y - 24 + sin(2 * t));
    if (wave) {
      const shift = scene.motion ? 7 * clamp(age * 1.8) : 7;
      for (const [u, v] of [[152,127], [128,146], [271,108], [301,131]]) {
        heart(u, v - shift + sin(t * 2 + u));
      }
    }
    c.globalAlpha = 1;
  }

  function animals(t, age) {
    // The lamb follows the path without crossing any of the eight buildable plots.
    const phase = sin(t * .48), along = cos(t * .48);
    const x = round(94 + 7 * phase), y = round(171 - 6 * phase);
    const facing = along < 0 ? -1 : 1;
    const step = Math.abs(along) > .25 ? round(sin(5 * phase)) : 0;
    const excited = effect === 'sheep' && age < 2.6;
    const jump = excited && age < 1.2 ? round(5 * Math.abs(sin(age * PI / .6))) : 0;
    const top = y - jump;
    box(x - 5, y, 11, 2, 'rgba(38,59,48,.36)');
    for (const dir of [-1, 1]) box(x + dir * (2 + step), top - 3, 2, 4, WOOL.d);
    sprite(x - 5, top - 8, SHEEP, WOOL, facing < 0);
    const head = top - (Math.abs(along) < .24 && !excited ? 5 : 8);
    sprite(x + facing * 4 - 2, head, ['.www.', 'ddddd', '.ddwd', '.dddd', '..dd.'], WOOL, facing < 0);
    if (excited) heart(x, top - 15);
    // The duckling swims within the two banks of the lower bend.
    const u = round(208 + 10 * sin(t * .52)), v = round(206 - 4 * sin(t * .52) + cos(t * .95));
    const left = cos(t * .52) < 0;
    box(u - 5, v, 10, 2, '#216d80');
    box(u + (left ? 5 : -8), v + 1, 4, 1, '#d5ffff');
    sprite(u - 6, v - 6, DUCK, WOOL, left);
    if (effect === 'duck' && age < 2.6) {
      const swell = scene.motion ? (age * 1.5) % 1 : .4;
      for (const side of [-1, 1]) {
        box(u + side * (7 + 4 * swell) - 2, v, 4, 1, '#e1ffff');
        box(u + side * (5 + 2 * swell) - 2, v + 2, 4, 1, '#e1ffff');
      }
      heart(u, v - 13);
    }
  }

  function belfry(age) {
    sprite(162, 174, BELL, WOOD);
    const ringing = effect === 'bell' && age < 2;
    const dx = ringing ? round(sin(age * 13)) : 0;
    if (ringing) glow(168, 184, 12, 'rgba(255,220,75,.72)');
    sprite(165 + dx, 181, ['...d...', '..yyd..', '.ywwyd.', '.ywoyd.', 'yyyyyyo', 'ddddddd', '...o...'], WOOD);
    if (ringing) {
      for (const side of [-1, 1]) {
        const offset = scene.motion ? floor(age * 8) % 4 : 0;
        box(168 + (9 + offset) * side, 181, 1, 6, '#fff5a6');
        box(168 + (8 + offset) * side, 180, 1, 1, '#fff5a6');
        box(168 + (8 + offset) * side, 187, 1, 1, '#fff5a6');
      }
    }
  }

  function painting(t) {
    const age = t - began;
    c.clearRect(0, 0, WIDTH, HEIGHT);
    atmosphere(t);
    belfry(age);
    animals(t, age);
    if (scene.stage === 'seed') {
      glow(180, 94, 10, 'rgba(255,221,64,.78)');
      star(180, 86 + sin(2 * t), true);
    }
    if (scene.stage && effect === 'seed' && age < 2.25) {
      for (let i = 0; i < 5; i++) star(166 + i * 7, 85 - i % 2 * 4 - 10 * age, age < 1);
    }
    lanterns(t, age);
    welcome(t, age);
  }

  // Advance the animation clock only while visible. A motion-free scene renders
  // on interaction and updates alone, with no background timers or frame loop.
  function tick(now) {
    if (last == null) last = now;
    if (now - last >= 1000 / 16) {
      elapsed += (now - last) / 1000;
      last = now;
      painting(elapsed);
    }
    frame = requestAnimationFrame(tick);
  }

  function refresh() {
    if (frame !== null) cancelAnimationFrame(frame);
    frame = last = null;
    if (destroyed || doc.hidden) return;
    painting(elapsed);
    if (scene.motion) frame = requestAnimationFrame(tick);
  }

  doc.addEventListener('visibilitychange', refresh);
  return {
    update(options) {
      if (destroyed) return;
      scene = {...scene, ...options};
      refresh();
    },
    play(name) {
      if (destroyed) return;
      effect = name;
      began = elapsed;
      refresh();
    },
    destroy() {
      if (destroyed) return;
      destroyed = true;
      doc.removeEventListener('visibilitychange', refresh);
      refresh();
      c.clearRect(0, 0, WIDTH, HEIGHT);
    }
  };
}
