"""python fine/cloak_designs.py <set ...> [--out folder]: a cloak with a design of its own for each set, no two of one plan -> <set>_cx/tex_src/cloak, <set>_cx/work/cloak_hang.png.
Families: a great motif over the whole cloth, a stripe down the spine, an all-over pattern, heraldic parts, rows of real scales or petals, a heavy border round a plain field, a small crest high up, the helm's crest (four sets).
Lengths in metres on the hanging cloth, x from the middle, y down from the collar; see cloak_loom.py"""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); import gear_paths  # noqa: E402
import os, subprocess, sys, time, traceback
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cloak_loom import *  # noqa
from cloak_loom import F, HERE, PX, SETS, Loom, cKDTree, curve, mix, nd, ramp, rgb, st
D = {}
def design(f): D[f.__name__] = f; return f
GOLD = (.95, .72, .30)


def shards(c, g, cuts, hit, wob=.004, near=.10):
    """the cloth broken by long cracks, one after the other, each through the largest shard left: a number for each shard, the distance to the nearest crack, how early that crack came (0 = first), the place of the nearest corner"""
    X, Y = c.X + wob * c.fbm(.045, 11), c.Y + wob * c.fbm(.045, 21); cell = np.zeros(X.shape, int); gap, age, second = np.full(X.shape, 9, F), np.zeros(X.shape, F), np.full(X.shape, 9, F); live = [c.body]; ang = g.uniform(0, 3)
    for n in range(cuts):
        size = np.bincount(cell[c.body], minlength=n + 1); k = int(size.argmax()); on = cell == k; q = on & c.body; mx, my = X[q].mean(), Y[q].mean(); t = np.exp(-np.hypot(mx - hit[0], my - hit[1]) / .30); p = np.array([mx, my]) + g.uniform(-.03, .03, 2)
        d = np.stack([X[q] - mx, Y[q] - my]); ev, v = np.linalg.eigh(np.cov(d[:, ::97])); long = v[:, 1]; to = np.array(hit) - p; to = to / (np.linalg.norm(to) + 1e-6); a = np.arctan2(long[1], long[0]) + np.pi / 2 + g.uniform(-.55, .55)       # across the longest side, or towards the blow
        if g.random() < .35 + .4 * t: a = np.arctan2(to[1], to[0]) + g.uniform(-.12, .12)
        s = (X - p[0]) * np.sin(a) - (Y - p[1]) * np.cos(a) + g.uniform(-.25, .25) * ((X - p[0]) * np.cos(a) + (Y - p[1]) * np.sin(a)) ** 2; s = s.astype(F); e = np.where(on, np.abs(s), 9); second = np.where(on, np.minimum(second, np.maximum(e, gap)), second); age = np.where(e < gap, n / cuts, age); gap = np.minimum(gap, e); cell = np.where(on & (s > 0), n + 1, cell)
    return cell, gap, age, second


@design
def kintsugi(c):
    """a porcelain cloth, broken and mended: long cracks full of gold, blue shards among the white, the hem is the edge of the break"""
    g = np.random.default_rng(31); hit = (.07, .36); cell, gap, age, second = shards(c, g, 21, hit); n = cell.max() + 1; far = np.hypot(c.X - hit[0], c.Y - hit[1])
    c.ground((.74, .75, .77), (.90, .89, .86), (.64, .67, .74), (.84, .84, .84), folds=.7); cy = np.array([c.Y[cell == i].mean() if (cell == i).any() else 0 for i in range(n)]); size = np.bincount(cell[c.body], minlength=n); blue = g.random(n) < .20 + .25 * (cy > .7); tone = 1 + .12 * (g.random(n) - .5); tilt = g.uniform(-1, 1, (n, 2)); B = blue[cell]
    c.dye(B, ramp([(.045, .080, .235), (.095, .165, .420)], .5 + .5 * c.fbm(.16, 40))); c.sh *= (tone[cell] + (tilt[cell] * np.stack([c.X, c.Y - cy[cell]], -1)).sum(-1) * .45).astype(F)
    o = np.maximum(st(c.orn("scroll", .24, c.X + .04 * tilt[cell, 0], c.Y + .1 * tilt[cell, 1]), .30, .60), 0) * st(gap, .009, .016); wash = np.clip(.75 + .6 * c.fbm(.05, 41), .25, 1); c.dye(o * ~B * wash, (.12, .21, .54), .88); c.dye(o * B * wash, (.55, .64, .82), .50); c.dye(st(gap, .016, .003) * ~B, (.36, .42, .60), .28)
    x = np.linspace(-.55, .55, 12); y = c.L - .022 - np.array([.02, .085, .01, .055, .125, .03, .0, .10, .035, .075, .005, .05]) * .95; c.cut(np.interp(c.X + .003 * c.fbm(.03, 9), x, y)); 
    run = (.0046 * (1 - age) + .0014) * (1 + .45 * c.fbm(.05, 42)) + .0016 * st(far, .25, 0) + .0022 * st(c.noise(.04, 43), .55, .9); run += st(second, .016, .002) * .0030; seam = st((gap - run) * PX, .8, -.8); rim = (c.edge < .0055 + .002 * c.fbm(.05, 44)) & c.mask & (c.side > .012); fine = []
    for _ in range(30):                                              # hair cracks that run out into the shards
        a = g.uniform(0, 2 * np.pi); r = g.uniform(.03, .6) ** 1.2; p = np.array(hit) + np.array([np.cos(a), np.sin(a)]) * r; b = a + g.uniform(-.7, .7); L = [p]
        for _k in range(8): b += g.uniform(-.45, .45); L.append(L[-1] + np.array([np.cos(b), np.sin(b)]) * g.uniform(.008, .022))
        fine.append((L, np.linspace(.0026, .0008, 9)))
    gold = np.maximum(np.maximum(seam, rim), c.stroke(*fine)); c.metal(gold, ramp([(.66, .40, .12), (.95, .70, .30), (1, .86, .52)], .52 + .6 * c.fbm(.05, 45)), .0024, .5, rough=.30); c.sh *= 1 - .22 * st(c.side, .032, .028); c.cord(st(np.abs(c.side - .030) * PX, 3.2, 1.8) * c.mask, (.12, .20, .50), 0); c.cord(st(np.abs(c.side - .004) * PX, 4.5, 3) * c.mask, GOLD)
    c.wear(.30, .0)


def blade(x, y, a, l, w, bend=0.0, wave=0.0, n=26, fat=.35, k0=0.0):
    """a tapering tongue: from (x, y) in direction a (0 = down, + = to the left seen from behind), fat = where it is widest"""
    k = np.linspace(k0, 1, n); mid = np.stack([bend * k ** 2 + wave * np.sin(k * np.pi * 2.2) * k, l * k], 1); W = w / 2 * np.where(k < fat, .55 + .45 * np.sin(np.pi / 2 * k / fat), np.cos(np.pi / 2 * (k - fat) / (1 - fat)) ** 1.1); P = np.concatenate([mid + np.stack([W, 0 * W], 1), (mid - np.stack([W, 0 * W], 1))[::-1]]); c, s = np.cos(a), np.sin(a); return np.stack([x + P[:, 0] * c - P[:, 1] * s, y + P[:, 0] * s + P[:, 1] * c], 1)
def fur(a, b, g_, strands=15):
    """one tuft: strands of their own length and light -> mask, light 0..1"""
    k, l = g_.random(strands + 4), g_.random(strands + 4); q = (a * (1 + .5 * b) + 1.2) / 2.4 * strands + .5 * np.sin(b * 2.2 + g_.uniform(0, 6)); i = np.clip(q.astype(int), 0, strands + 2); f = np.abs(np.mod(q, 1) - .5) * 2; w_ = np.clip(1 - np.clip(b, 0, 1) ** 1.6, 0, 1) ** .8 * np.clip(b * 7, 0, 1); m = (np.abs(a) < w_) & (b > 0) & (b < .62 + .38 * l[i] - .10 * f); return m, np.clip(.25 + .75 * k[i], 0, 1) * (1 - .55 * f ** 2)
def star(x, y, r, n=8, inner=.38, turn=0, long=1.0): a = np.arange(2 * n) * np.pi / n + turn; q = np.where(np.arange(2 * n) % 2, inner, np.where(np.arange(2 * n) % 4, .62, 1.0) if n >= 8 else 1.0) * r; return np.stack([x + q * np.sin(a), y - q * np.cos(a) * long], 1)
def polar(c, x, y): return np.hypot(c.X - x, c.Y - y), np.arctan2(-(c.X - x), c.Y - y)       # distance, direction (0 = down)


@design
def eclipse(c):
    """the black sun: a dark disc with a burning rim, tongues of its corona over the whole cloth, a swallow's tail"""
    g = np.random.default_rng(7); y0 = .435; R = .118; r, a = polar(c, 0, y0)
    c.ground((.030, .024, .024), (.085, .066, .058), (.050, .024, .014), (.120, .060, .032)); f = st(c.orn("sun", .075), .35, .6); c.dye(f, (.30, .20, .10), .16 + .0 * r); c.dye(np.exp(-((r - R) / .16) ** 2) * (.8 + .3 * c.fbm(.08, 9)), (.50, .19, .035), .55)
    c.cut(lambda x: c.L - .012 - .175 * np.clip(1 - np.abs(x) / .30, 0, 1) ** 1.1 - .06 * np.clip((np.abs(x) - .30) / .14, 0, 1) ** 1.6)
    col = lambda k: ramp([(1.0, .86, .46), (.98, .66, .20), (.84, .38, .08), (.46, .14, .035)], k)
    n = 26; back, front = [], []
    for i in range(n):
        b = i * 2 * np.pi / n; down = .5 + .5 * np.cos(b); L = (.27 + .10 * down ** 2) * g.uniform(.9, 1.1); (front if i % 2 else back).append(blade(-np.sin(b) * R * .9, y0 + np.cos(b) * R * .9, b, L if i % 2 == 0 else .50 * L, .046 if i % 2 == 0 else .036, g.uniform(-.02, .02), .016 * (1 if i % 4 < 2 else -1), 34, .22))
    for S, dim in ((back, .86), (front, 1.0)): m = c.shape(*S) * c.mask; c.satin(m, col((r - R) / .30) * dim, a + np.pi / 2 + .5 * np.sin(r * 30), .0026, .0020, gold=.55); k = c.inside(m); c.dye(st(k, .0032, .0015) * m, (.30, .09, .02), .75)
    d = c.disc(0, y0, R); c.patch(d, (.022, .018, .020), .0020, 1, .0024, shade=.2, lumps=.5); c.dye(d * st(r, R * .4, R), (.26, .09, .03), .5); c.metal(c.ring(0, y0, R * 1.0, .013) , ramp([(.80, .48, .14), (1, .82, .44)], .5 + .5 * np.cos(a - 2.6)), .003, .25)
    lune = d * (np.hypot(c.X + .030, c.Y - y0 - .024) > R * .93); c.satin(lune, (1.0, .82, .42), a, .0024, .0018, gold=.7); c.cord(c.ring(0, y0, R * .70, .0028) * (1 - st(lune, 0, .5)), (.50, .30, .10), .6)
    dots = [star(x, y, q, 4, .30) for x, y, q in ((g.uniform(-.42, .42), g.uniform(.05, c.L), g.uniform(.005, .010)) for _ in range(90)) if np.hypot(x, y - y0) > .27]; c.metal(c.shape(*dots) * (c.edge > .035) * (1 - c.shape(*back, *front)), GOLD, .001, 0, .3)
    c.border(.017, .5, ((0, .0042), (1, .0024)), (.90, .60, .22)); c.wear(.35)


@design
def sunlily(c):
    """a golden flower hangs from the collar: rows of long petals, one over the other, the last row is the hem"""
    c.ground((.52, .44, .31), (.78, .70, .54), (.50, .38, .20), (.74, .58, .33)); y0 = -.30; c.dye(st(c.orn("sun", .10), .35, .6), (.80, .52, .16), .5); base = np.array([(.40, .13, .030), (.70, .33, .060), (.88, .56, .14), (.95, .74, .34), (.96, .84, .58)], F)
    def petal(a, b, it, g):
        B_ = np.clip(b, 0, 1); w = np.where(b < .50, .60 + .40 * np.sin(np.pi / 2 * B_ / .50), np.clip(np.cos(np.pi / 2 * np.clip((b - .50) / .50, 0, 1)), 0, 1) ** .62) * (1 + .035 * np.sin(b * 11 + it[5])); q = np.abs(a) / np.maximum(w, 1e-3); m = (b > 0) & (b < 1) & (q < 1); t = g.uniform(-.10, .10); u = a / np.maximum(w, .12); k = np.random.default_rng(int(it[5])).random(64); x = u * 7 + .25 * np.sin(b * 6 + it[5]) + 20; f = mix(1, st(np.abs(np.mod(x, 1) - .5) * 2, .0, .55), .35 + .65 * k[np.floor(x).astype(int) % 64]); mid = st(np.abs(a), .10, .02); cup = np.sqrt(np.clip(1 - q ** 2, 0, 1))
        c_ = ramp(base, .02 + .80 * B_ ** .75 + t + .16 * cup * B_ - .16 * q ** 3 + .10 * (k[(np.floor(x).astype(int) + 9) % 64] - .5)); s = (.80 + .20 * f) * (.72 + .36 * cup) * (.50 + .50 * st(b, .0, .45)) * (1 - .30 * mid) * (1 + .10 * a * np.sign(it[2] + .01)); rim = st(q, .915, .96); c_ = c_ * (1 - rim[..., None]) + rgb((.93, .72, .36)) * rim[..., None]; s = s * (1 - rim) + rim * (.72 + .25 * np.sin(b * 150)); return m, c_, s, .0050 * cup + .0007 * f - .0016 * mid + .0008 * rim, .35 * rim + .08, .60
    rows = []
    for j, (r, l, w, n) in enumerate(((1.02, .42, .150, 15), (.80, .40, .135, 14), (.60, .36, .112, 14), (.44, .30, .090, 13), (.33, .22, .070, 13))):
        span = .84; A_ = (np.arange(n) - (n - 1) / 2 + .5 * (j % 2)) / n * 2 * span; long = r + l; row = [(-np.sin(q) * r, y0 + np.cos(q) * r, q, l + min(0, (c.L - .012 - y0 - .02 * (i % 2)) - (r + l) * np.cos(q)) / max(np.cos(q), .3), w, j * 100 + i) for i, q in enumerate(A_)]; rows.append(row[::2]); rows.append(row[1::2])
    keep = c.body & (c.Y < 0.80); m = c.pieces(rows, petal, .75); c.mask = c.body & ((m > .5) | keep) & (c.Y < c.L - .006); c.edge_()
    r, a = polar(c, 0, y0); d = (r < .385) & c.body; c.patch(st((.385 - r) * PX, -.7, .7), (.36, .17, .06), .0024, 1, .0020, hide=True); f = st(c.orn("fern", .060, a * .385, r), .32, .56) * (r < .376); c.cord(f, GOLD, .7, .0010); c.metal(st(np.abs(r - .385) * PX, 5.6, 4.2), GOLD, .003); n = np.mod(a / .070 + .5, 1) - .5; c.metal(st(np.hypot(n * .070 * .385, r - .404) * PX, 9.5, 8), (1, .82, .42), .004)
    side = c.side; c.sh *= 1 - .35 * st(side, .012, .009); c.cord(st(np.abs(side - .0035) * PX, 5, 3.6) * c.mask, GOLD); c.wear(.25, .04)


@design
def lapis(c):
    """a chart of the sky: rings of gold round a great star, the ecliptic, constellations, the moon's faces; a straight hem with a gold fringe"""
    g = np.random.default_rng(5); c.ground((.022, .034, .125), (.055, .090, .270), (.020, .022, .090), (.050, .060, .200)); y0 = .455; r, a = polar(c, 0, y0); way = np.exp(-(((c.X * .80 + (c.Y - .55) * .60) + .05 * c.fbm(.2, 30)) / .13) ** 2) * np.clip(.55 + .9 * c.fbm(.09, 31), 0, 1.3); c.dye(way, (.20, .30, .62), .62); c.dye(way * st(c.fbm(.05, 33), .15, .6), (.52, .55, .82), .5)
    c.cut(c.L - .070); pale, gold = (.78, .84, .97), (.93, .72, .32); d = .30
    dust = c.shape(*[star(g.uniform(-.5, .5), g.uniform(.02, c.L), g.uniform(.0018, .0040), 4, .5) for _ in range(420)]); c.dye(dust, pale, .8)
    for R, w in ((.092, .0040), (.150, .0060), (.158, .0022), (.232, .0036), (.300, .0070), (.312, .0026)): c.cord(c.ring(0, y0, R, w), gold)
    t = np.mod(a / (np.pi / 36) + .5, 1) - .5; big = np.mod(np.round(a / (np.pi / 36)), 6) == 0; c.cord(st(np.abs(t) * np.pi / 36 * r * PX, 2.6, 1.4) * (r > np.where(big, .262, .284)) * (r < .300), gold, .7, .0010); t = np.mod(a / (np.pi / 12) + .5, 1) - .5; c.cord(st(np.abs(t) * np.pi / 12 * r * PX, 2.4, 1.2) * (r > .158) * (r < .178), gold, .7, .0010)
    e = np.hypot((c.X - .045) * np.cos(.5) + (c.Y - y0 + .02) * np.sin(.5), (-(c.X - .045) * np.sin(.5) + (c.Y - y0 + .02) * np.cos(.5)) * 1.9); c.cord(st(np.abs(e - .262) * PX, 5.0, 3.6), pale, .35)       # the ecliptic
    big_ = c.shape(star(0, y0, .150, 8, .30)); half = np.mod(a / (np.pi / 8), 2) < 1; c.satin(big_, np.where(half[..., None], rgb((.99, .82, .42)), rgb((.60, .38, .12))), a + np.pi / 2, .0024, .0022, gold=.65); c.metal(c.disc(0, y0, .026), (.20, .34, .78), .006, .1, rough=.25, met=.2); c.cord(c.ring(0, y0, .028, .005), gold)
    for q, R, s in ((.9, .232, .016), (2.5, .232, .012), (4.0, .232, .020), (5.4, .158, .011), (.2, .312, .020)): x, y = -np.sin(q) * R, y0 + np.cos(q) * R; c.metal(c.disc(x, y, s), (.92, .74, .40) if s > .012 else (.62, .70, .90), .006, .3); c.cord(c.ring(x, y, s + .003, .0035), gold)
    links, stars = [], []                                              # the figures of the sky
    for P, L in ((((-.185, .115), (-.120, .075), (-.055, .110), (.010, .085), (.070, .125), (.150, .100), (.170, .165)), ((0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (4, 6))), (((-.330, .800), (-.255, .765), (-.200, .820), (-.225, .895), (-.310, .905), (-.120, .850)), ((0, 1), (1, 2), (2, 3), (3, 4), (4, 0), (2, 5))), (((.140, .840), (.205, .800), (.270, .830), (.330, .785), (.300, .910), (.215, .930)), ((0, 1), (1, 2), (2, 3), (2, 4), (4, 5), (5, 0)))):
        links += [((P[i], P[j]), .0026) for i, j in L]; stars += [star(x, y, .0165 if k % 3 == 0 else .011, 8, .34, 0, 1.15) for k, (x, y) in enumerate(P)]
    c.cord(c.stroke(*links), pale, .2, .0010); c.satin(c.shape(*stars), (.97, .95, .86), 0, .0022, .0018, gold=.4)
    for i in range(5):                                               # the moon, waxing and waning, along the hem
        x, y, R = (i - 2) * .066, .985 - .012 * abs(i - 2) - (1.150 - c.L) , .021; m = c.disc(x, y, R); c.patch(m, (.075, .095, .24), .002, 1, .001, shade=.3); k = (i - 2) * .021; lit = m if i == 2 else m * (np.hypot(c.X - x - k * .8, c.Y - y) > R); c.satin(lit * (lit > .3), pale, .4, .0022, .0014, gold=.35); c.cord(c.ring(x, y, R + .002, .003), gold)
    c.border(.030, .45, ((0, .0050), (1, .0040), (1.25, .0018)), gold, "star", .058); c.fringe(c.L - .070, (.86, .62, .24), .060, .0056, .6); c.wear(.18)


def coral(g, x, y, a, l, w, depth, out):
    """a branching stem as strokes"""
    P = [np.array([x, y])]; n = 7; b = a
    for i in range(n): b += g.uniform(-.17, .17); P.append(P[-1] + np.array([-np.sin(b), np.cos(b)]) * l / n)
    out.append((curve(P, 30), np.linspace(w, w * .66, len(curve(P, 30)))))
    if depth:
        for s in (1, -1) if g.random() < .72 or depth > 2 else (g.choice([1, -1]),): coral(g, *P[-1], b + s * g.uniform(.30, .62), l * g.uniform(.66, .88), w * .68, depth - 1, out)
        if depth > 1 and g.random() < .8: k = g.integers(3, 6); coral(g, *P[k], a + g.choice([1, -1]) * g.uniform(.7, 1.0), l * .6, w * .52, depth - 2, out)


@design
def regent(c):
    """the drowned king: two great corals grow up the cloth out of rolling waves, pearls between; the hem is a shell's edge"""
    g = np.random.default_rng(16); c.ground((.022, .100, .105), (.055, .200, .195), (.012, .055, .075), (.030, .110, .130)); ray = st(np.sin(np.arctan2(c.X - .02, c.Y + .45) * 34 + 1.2 * c.fbm(.3, 8)), .1, .9) * st(c.Y, .75, .0); c.dye(ray, (.16, .42, .38), .35); c.dye(st(c.orn("wave", .12), .35, .6), (.24, .46, .40), .16)
    n = 9; W_ = float(c.w(c.L)); c.cut(lambda x: c.L - .010 - .045 * (1 - np.sqrt(np.clip(1 - (2 * np.mod(x / (W_ / n) + .5 * (n % 2 == 0) + .5, 1) - 1) ** 2, 0, 1))) - .05 * np.abs(x / W_ * 2) ** 2.5)
    for seed, dim in ((0, .55), (1, 1.0)):
        S = []; [coral(g, x * (1 if seed else .62) , c.L - .17, a, l * (.95 if seed else .75), w, 5, S) for x, a, l, w in ((-.27, np.pi - .10 - .10 * seed, .235, .040), (.27, np.pi + .10 + .10 * seed, .235, .040))]; m = c.stroke(*S) * (c.edge > .040); tip = np.clip((c.L - .2 - c.Y) / .7, 0, 1); c.satin(m, ramp([(.40, .055, .045), (.80, .20, .12), (.96, .44, .27), (1, .70, .52)], tip * .8 + .18 * c.noise(.02, 12) + .08) * dim, .6 + 1.2 * c.noise(.10, 13), .0024, .0034, shade=.75, gold=.05)
        if seed: k = c.inside(m); c.dye(m * st(np.mod(k * PX / 5 + c.noise(.006, 14), 1), .8, 1) * .4, (1, .74, .58)); c.metal(c.stroke(*[(((x, y), (x + 1e-4, y)), w * 1.0) for x, y, w in ((P[-1][0], P[-1][1], q[-1] * 1.7) for P, q in S) ]) * 0 * m, (1, .8, .6))
    def wave(a, b, it, g_):
        r = np.where(b < .5, np.hypot(a, (b - .5) * 2), np.abs(a)); m = (r < 1) & (b > 0) & (b < 1); j = int(it[5]) // 1000; q = np.clip(1 - r, 0, 1); ringed = np.mod(q * 4.0, 1); line = st(np.abs(ringed - .12), .13, .07); y = ramp([(.030, .150, .180), (.060, .270, .285), (.150, .420, .400)], .15 + .28 * j * .6 + .5 * q); foam = q < .10; col = np.where((line > .5)[..., None], rgb((.88, .74, .40)), y); col = np.where(foam[..., None], rgb((.86, .84, .70)), col); return m, col, (.78 + .22 * np.sin(np.arctan2(a, .5001 - b) * 60) * (1 - line)) * (.66 + .34 * st(q, 0, .10) + .1 * foam), .0022 * np.sqrt(np.clip(1 - (1 - q) ** 4, 0, 1)) + .0012 * line, .45 * line * (1 - foam), .6
    s = .118; rows = []
    for j in range(6): y = c.L - .295 + .052 * j; rows.append([(x * s + s / 2 * (j % 2), y - s / 2 + .028 * np.sin((x + .5 * (j % 2)) * 1.1) * (1 - j / 6), 0, s, s, j * 1000 + x + 50) for x in range(-6, 6)])
    c.pieces(rows, wave, .7)                                         # the nearest waves lie in front
    for x, y, r in ((.0, .150, .015), (-.03, .215, .010), (.045, .245, .012), (-.015, .300, .008), (.02, .365, .011), (-.035, .42, .009), (.03, .50, .008), (0, .57, .012), (-.02, .66, .009)): c.metal(c.disc(x, y, r), (.88, .84, .74), r * .5, .05, .6, .25, .15); c.dye(c.disc(x - r * .3, y - r * .35, r * .3), (1, 1, .97), .8); c.cord(c.ring(x, y, r + .002, .0028), GOLD)
    c.border(.028, .5, ((0, .0050), (1, .0034)), (.90, .70, .32), "wave", .05); c.wear(.25)


@design
def stormcrown(c):
    """thunderclouds under the collar, forked lightning down to a torn hem"""
    g = np.random.default_rng(23); c.ground((.040, .062, .150), (.095, .140, .290), (.020, .028, .075), (.050, .075, .170)); rain = st(c.noise(.0045, 7, .22) + .25 * c.noise(.09, 8, .5), .45, .95) * st(c.Y, .2, .5); c.dye(rain, (.34, .46, .70), .38); c.ragged(c.L - .075, .075, 0, .032)
    def bolt(x, y, a, l, w, out, depth=2):
        P = [np.array([x, y])]; b = a; n = max(int(l / .042), 3)
        for i in range(n): b = a + g.uniform(.25, .75) * (1 if i % 2 else -1); P.append(P[-1] + np.array([-np.sin(b), np.cos(b)]) * l / n * g.uniform(.75, 1.25))
        out.append((P, np.linspace(w, w * .30, n + 1)))
        if depth: [bolt(*P[k], a + g.choice([1, -1]) * g.uniform(.45, .85), l * g.uniform(.28, .45) * (1 - k / n * .4), w * (1 - .6 * k / n) * .55, out, depth - 1) for k in range(1, n, 2 if depth == 2 else 3) if g.random() < .85]
    B = []; bolt(.01, .17, .03, .90, .0260, B); bolt(-.10, .20, .26, .62, .0170, B); bolt(.11, .20, -.28, .66, .0180, B); m = c.stroke(*B); wide = c.stroke(*[(P, w * 1.0 + .010) for P, w in B]); glow = np.clip(nd.gaussian_filter(wide, 40) * 2.2, 0, 1); c.dye(glow * np.clip(.75 + .7 * c.fbm(.07, 15), .2, 1), (.18, .29, .52), .75); c.dye(np.clip(nd.gaussian_filter(wide, 9) * 1.1, 0, 1), (.36, .52, .78), .50); d = c.inside(m); c.satin(m, ramp([(.40, .58, .82), (.72, .84, .95), (.93, .96, .97)], d / .0060 + .10 * c.noise(.02, 16)), .8, .0026, .0026, shade=.45, sheen=.22, gold=.35, wear=.3); c.cord(m * st(d, .0022, .0014) * (d > 0), (.80, .88, 1.0), .5, .0008, shade=0)
    def puff(a, b, it, g_):                                          # a billow of cloud: rolled rings of thread
        r = np.hypot(a, (b - .5) * 2); m = r < 1; th = np.arctan2(b - .5, a); sp = np.mod(r ** .8 * (2.0 + 1.3 * g_.random()) - th / (2 * np.pi) * (1 if it[5] % 2 else -1), 1); line = st(np.abs(sp - .5), .16, .08) * (r > .10); low = st((b - .5) * 2, -.9, .9); col = ramp([(.72, .80, .92), (.42, .53, .74), (.17, .24, .43)], low * .85 + .12 * g_.uniform(-1, 1)); rim = r > .92; col = np.where((line > .5)[..., None], col * .55 + .0, col); col = np.where(rim[..., None], rgb((.86, .91, .98)) * (1 - .35 * low)[..., None], col); return m, col, (.80 + .20 * np.abs(np.sin(r * 34))) * (1.06 - .2 * low), .0034 * np.sqrt(np.clip(1 - r ** 2, 0, 1)) - .0012 * line + .0008 * rim, .12 * rim, .7
    rows, k = [], 0
    for y, lo_, hi_ in ((.235, .055, .100), (.190, .080, .150), (.120, .100, .190), (.050, .090, .150)):
        x = -.36; row = []
        while x < .36: s = g.uniform(lo_, hi_); row.append((x + s / 2, y - s * .42 + .9 * x ** 2 + g.uniform(-.012, .012), g.uniform(-.2, .2), s * .80, s, k)); x += s * .66; k += 1
        rows.append([row[i] for i in g.permutation(len(row))])
    c.pieces(rows, puff, .85, .014)
    c.border(.012, .5, ((0, .0052), (1, .0022)), (.78, .64, .36)); c.wear(.30)


@design
def mothoracle(c):
    """a moon moth with folded wings: scales of thread, veins, four eyes, a furred body, the wings' long tails for a hem"""
    X, Y = np.abs(c.X), c.Y; L = c.L; c.ground((.150, .300, .245), (.330, .540, .420), (.200, .340, .250), (.420, .600, .440))
    c.cut(lambda x: np.minimum(L - .012 - .30 * np.clip(1 - np.abs(x) / .115, 0, 1) ** .9 - .125 * np.clip(np.abs(np.abs(x) - .195) / .13, 0, 1) ** 1.25 - .11 * st(np.abs(x), .24, .42) - .010 * np.sin(np.abs(x) * 85) * st(np.abs(x), .24, .30), L))
    root = np.array([.0, .02]); r, a = np.hypot(X - root[0], Y - root[1]), np.arctan2(X, Y - root[1] + .02); grain = np.abs(np.mod(r / .0125 + .5 * np.mod(np.floor(a / .022), 2), 1) - .15); f = c.noise(.05, 5); c.sh *= .88 + .20 * grain + .05 * np.random.default_rng(3).random(4096)[(np.floor(r / .0125) * 31 + np.floor(a / .022)).astype(int) % 4096].astype(F)      # the dust of the wing lies in rows
    c.dye(st(np.abs(np.mod(a / .20 + .5, 1) - .5) * .20 * r, .030, .0) * st(r, .1, .5), (.12, .27, .23), .45); up = Y < .60 + .25 * (X - .2)       # upper and lower wing
    edge = lambda y0, wob: y0 + .030 * np.sin(X * 46 + wob) + .012 * np.sin(X * 118 + wob) - .16 * X; zone = lambda q, w: st(np.abs(q), w, w * .35)
    d1, d2 = Y - edge(.235, 0), Y - edge(.56, 1.2); c.dye(st(d1, .0, -.12) * .5, (.085, .200, .180)); c.dye(st(d2, -.14, .0) * (d2 < 0), (.62, .74, .50), .45); veins = [(curve([(s * .02, .05), (s * q[0], q[1]), (s * q[2], q[3])], 40), np.linspace(.0065, .0022, 40)) for s in (1, -1) for q in ((.12, .20, .30, .30), (.13, .28, .36, .46), (.11, .34, .30, .66), (.085, .45, .22, .84), (.06, .52, .155, 1.0), (.05, .60, .10, .92))]; veins = [(P, np.linspace(.0065, .0022, len(P))) for P, _ in veins]; c.cord(c.stroke(*veins) * c.mask, (.38, .30, .20), .1, .0014)
    for d, w, col in ((d1, .0075, (.20, .070, .060)), (d1 - .022, .0030, (.86, .80, .56)), (d2, .0095, (.20, .070, .060)), (d2 - .026, .0034, (.86, .80, .56))): c.satin(st(np.abs(d) * PX, w * PX / 2 + .7, w * PX / 2 - .7) * c.mask * (X > .02), col, .2 + .5 * np.sign(c.X), .0024, .0014)
    for y, x, R, R2, t in ((.405, .165, .098, .066, .35), (.785, .150, .060, .045, -.35)):
        for s in (1, -1):
            for k, col, g_ in ((1.0, (.105, .050, .045), 0), (.86, (.90, .84, .58), .1), (.70, (.34, .58, .46), 0), (.56, (.115, .055, .045), 0), (.46, (.98, .70, .22), .5)): u, v = c.X - s * x, Y - y; q = np.arctan2(v * R / R2, u); c.satin(c.disc(s * x, y, R * k, R2 * k, s * t), ramp([col, np.array(col) * 1.25], .5 + .5 * np.sin(q * 2)), q, .0024, .0016, gold=g_, shade=.35)
            c.satin(c.disc(s * x, y, R * .13, R2 * .40, s * t), (.05, .03, .03), 0, .0022, .0014, shade=.2); c.dye(c.disc(s * x - R * .10, y - R2 * .20, R * .07), (1, .98, .85), .9)
    side = c.edge * (Y > .03); c.dye(st(c.edge, .050, .006), (.33, .115, .085), .80); c.cord(st(np.abs(c.edge - .040 - .003 * np.sin((X + Y) * 90)) * PX, 4.6, 3.2) * c.mask, (.86, .80, .56), .1); c.cord(st(np.abs(c.edge - .003) * PX, 5.5, 4) * c.mask, (.24, .085, .065), 0)
    g = np.random.default_rng(4); rows = []                          # the furred body
    def tuft(a, b, it, g_): m, k = fur(a, b, g_); return m, ramp([(.26, .17, .11), (.60, .49, .33), (.93, .87, .70)], .02 + .40 * b + .42 * k + g_.uniform(-.12, .12) + .26 * (np.sin(it[1] * 52) > .1) - 1.2 * abs(it[0])), .60 + .44 * k, .0032 * k + .002 * (1 - np.abs(a)), 0, .95
    for y in np.arange(.68, .0, -.020): w = .074 * (1 - y / .70) ** .75 + .004; rows.append([(x + g.uniform(-.005, .005), y + g.uniform(-.008, .008) - .01, -x * 2.4 + g.uniform(-.1, .1), .066, .026, g.integers(1e6)) for x in np.arange(-w, w + .001, .0105)])
    c.pieces(rows, tuft, .55); c.wear(.22, .05)


@design
def moonjelly(c):
    """a great jellyfish drifts under the shoulders, its arms trail down the cloth and hang free below it"""
    g = np.random.default_rng(9); X, Y, L = c.X, c.Y, c.L; c.ground((.040, .045, .155), (.095, .095, .280), (.130, .040, .165), (.260, .085, .290)); c.dye(np.clip(np.exp(-((np.hypot(X / .30, (Y - .36) / .34)) ** 2)) * (.8 + .4 * c.fbm(.1, 3)), 0, 1), (.30, .24, .62), .55); motes = c.shape(*[star(g.uniform(-.5, .5), g.uniform(.03, L), g.uniform(.002, .0052), 4, .55) for _ in range(170)]); c.dye(motes, (.70, .86, 1.0), .75)
    cy, rx, ry = .335, .205, .185; top = L - .185; arms, thin = [], []
    for i in range(15):
        k = (i - 7) / 7; x0 = k * rx * .80; e = k * .40 + g.uniform(-.02, .02); y1 = L - .014 - .10 * g.random() - .04 * abs(k); n = 60; q = np.linspace(0, 1, n); P = np.stack([x0 + (e - x0) * q ** 1.3 + (.020 * np.sin(q * 8 + i * 1.9) + .010 * np.sin(q * 19 + i)) * np.sqrt(q), cy - .01 + (y1 - cy) * q], 1); (arms if i % 2 else thin).append((P, (np.linspace(.0085, .0060, n) if i % 2 == 0 else (.034 - .020 * q) * (1 + .22 * np.sin(q * 60 + i))) * np.sqrt(np.clip((1 - q) * 14, 0, 1)) + .0012))
    ma, mt = c.stroke(*arms), c.stroke(*thin); free = Y > top - .02 + .020 * np.abs(np.sin(X * 33)); line = top + .020 * np.abs(np.sin(X * 33)); d = c.inside(ma); fade = (Y - cy) / (L - cy); cols = ((.86, .56, .76), (.64, .34, .68), (.38, .36, .74), (.28, .64, .80)); extra = []       # below the scalloped edge only the arms go on
    for i in range(12): x0 = (i - 5.5) / 5.5 * .43; y1 = L - .03 - .09 * g.random(); q = np.linspace(0, 1, 30); extra.append((np.stack([x0 * (1 + .05 * q) + .010 * np.sin(q * 7 + i * 2.2) * q, top - .01 + (y1 - top) * q], 1), .017 * np.sqrt(np.clip(1 - q, 0, 1)) + .0016))
    me = c.stroke(*extra); c.mask = c.body & (Y < L - .005) & ((Y < line) | (np.maximum(np.maximum(ma, mt), me) > .5)); body = c.body & (Y < line); keep = c.mask; c.mask = body & (Y < L - .005); c.edge_(); c.border(.020, .4, ((0, .0050), (1, .0030)), (.72, .78, .95), gold=.45); c.mask = keep; c.edge_()
    c.satin(me * ~body, ramp(cols[2:], (Y - top) / .17), 0, .0024, .0022, gold=.1); c.satin(mt, ramp(((.80, .92, 1.0), (.62, .60, .95), (.40, .84, .95)), fade), 0, .0024, .0018, gold=.2)
    c.satin(ma, ramp(cols, fade) * (.72 + .34 * st(d, 0, .010))[..., None], .5, .0024, .0030, shade=.7); c.dye(ma * st(d, .0060, .0105), (1, .90, .96), .45)
    u, v = X / rx, (Y - cy) / ry; r = np.hypot(u, v); skirt = cy + .024 + .017 * np.cos(X / rx * 6 * np.pi * .95) ; bell = ((r < 1) & (v <= 0)) | ((v > 0) & (np.abs(u) < 1 - .5 * v) & (Y < skirt)); bell = nd.gaussian_filter(bell.astype(F), .7); lon = u / np.sqrt(np.clip(1 - np.minimum(v, 0) ** 2, .06, 1)); rib = np.abs(np.mod(lon * 4 + .5, 1) - .5) * 2; h_ = np.clip(-v, 0, 1); tone = ramp([(.50, .16, .42), (.68, .34, .68), (.38, .42, .76), (.26, .62, .74), (.66, .90, .92)], .05 + .80 * h_ + .22 * (1 - np.abs(u)) - .10 + .06 * c.fbm(.05, 12))
    c.satin(bell, tone, np.pi / 2 - .9 * u, .0025, .0050, shade=.85, tone=(.62 + .42 * st(rib, .02, .6)) * (1.06 - .42 * st(np.abs(u), .4, 1.0)), wear=.05); c.cord(bell * st(np.abs(np.abs(np.mod(lon * 4 + .5, 1) - .5)), .055, .030) * (v < .02), (.52, .44, .78), .25, .0008, shade=.15)
    for y, w in ((cy + .001, .0050), (cy - .022, .0028)): c.cord(st(np.abs(Y - y - .10 * (1 - np.sqrt(np.clip(1 - u ** 2, 0, 1))) * -.25) * PX, w * PX / 2 + .7, w * PX / 2 - .7) * bell, (1, .86, .95), .3)
    k = c.inside(bell, .03); c.cord(bell * st(k, .0042, .0030), (.95, .88, 1.0), .35); beads = [(-.86 + i * .1911) * rx for i in range(10)]; [c.metal(c.disc(x, cy + .004, .0062), (.88, .96, 1.0), .004, .05, .5, .22, .1) for x in beads]
    for x, y in ((-.085, .235), (-.03, .215), (.035, .222), (.09, .245), (0, .268)): c.dye(c.disc(x, y, .012, .016), (.96, .99, 1.0), .55); c.cord(c.ring(x, y, .015, .0024), (1, .95, 1), .2)
    c.wear(.12, .04)


@design
def nightglass(c):
    """parted black and violet; a crystal of dark glass stands on the line, violet on the black side and black on the violet; splinters for a hem"""
    g = np.random.default_rng(14); X, Y, L = c.X, c.Y, c.L; c.ground((.024, .018, .034), (.070, .050, .095), (.016, .012, .026), (.048, .034, .070)); zig = .012 * (np.abs(np.mod(Y / .085, 1) - .5) * 4 - 1); right = st((X - zig) * PX, -.7, .7); mid_ = X > 0; v = ramp([(.115, .035, .235), (.260, .095, .480)], .45 + .5 * c.fbm(.18, 6) - .25 * st(Y, .7, L)); c.patch(right * c.body, v, .0024, 1, .0012, shade=.8); eye = st(c.orn("eye", .085), .35, .62); c.dye(eye, np.where((right > .5)[..., None], rgb((.40, .20, .66)), rgb((.17, .10, .27))), .50); c.cord(st(np.abs(X - zig) * PX, 5.4, 4), (.66, .50, .92), .5)
    tips = np.sort(g.uniform(-.46, .46, 9)); tips = np.linspace(-.44, .44, 9) + g.uniform(-.022, .022, 9); low = L - .02 - .10 * g.random(9); x = X; e = np.full(X.shape, 0, F); lit = np.zeros(X.shape, F)
    for tx, ty in zip(tips, low): q = ty - np.where(x < tx, 5.0, 3.3) * np.abs(x - tx); lit = np.where(q > e, np.where(x < tx, 1.18, .80), lit); e = np.maximum(e, q)
    e = np.maximum(e, L - .27); c.cut(np.where(nd.binary_opening(c.body & (Y < e), np.ones((3, 3)), 9) | (Y < L - .28), 9, -1).astype(F)); w = st(Y, L - .33, L - .20); c.sh *= 1 + w * (lit - 1) * (lit > 0)
    def crystal(P, tone, m_all):                                     # one long prism: three faces, a bright edge
        (x, y), a, l, w_ = P; d, n_ = np.array([np.sin(a), -np.cos(a)]), np.array([np.cos(a), np.sin(a)]); pt = lambda s, k: (x + n_[0] * w_ * s + d[0] * l * k, y + n_[1] * w_ * s + d[1] * l * k); faces = (([pt(-.5, 0), pt(-.12, .03), pt(-.10, .80), pt(.06, 1), pt(-.5, .74)], 1.0), ([pt(-.12, .03), pt(.28, 0), pt(.26, .70), pt(-.10, .80)], .60), ([pt(.28, 0), pt(.5, .02), pt(.5, .66), pt(.06, 1), pt(-.10, .80), pt(.26, .70)], .28)); whole = c.shape([pt(-.5, 0), pt(.5, .02), pt(.5, .66), pt(.06, 1), pt(-.5, .74)])
        c.shadow(whole, .016, .8)
        for F_, k in faces: m = c.shape(F_); on_black = ramp([(.13, .04, .27), (.42, .18, .78), (.80, .62, 1.0)], k * .85 + .10 * c.fbm(.04, 9)); on_violet = ramp([(.016, .012, .026), (.085, .064, .130), (.40, .33, .54)], k * .95 + .10 * c.fbm(.04, 9)); c.satin(m, np.where(mid_[..., None], on_violet, on_black) * tone, a + k * 1.1, .0026, .0022, shade=.2, gold=.35, sheen=.3, wear=.2)
        c.cord(np.clip(c.stroke(*[(np.array(F_ + [F_[0]]), .0030) for F_, k in faces]), 0, 1), (.80, .66, 1.0), .5, .0010, shade=.3)
    base = np.array([0, .72])
    for x, a, l, w_, t in ((-.105, -.62, .30, .060, .7), (.110, .60, .32, .062, .7), (-.075, -.34, .42, .078, .85), (.082, .33, .40, .076, .85), (-.150, -.98, .20, .044, .8), (.150, .98, .20, .046, .8), (.0, .02, .56, .108, 1.0), (-.050, -.16, .24, .060, 1.05), (.056, .20, .22, .058, 1.05)): crystal(((x, base[1] + .10 * abs(x)), a, l, w_), t, None)
    for x, w_ in ((-.13, .10), (-.045, .11), (.045, .11), (.13, .10)): P = [(x - w_ / 2, .745), (x - w_ * .2, .700), (x + w_ * .3, .705), (x + w_ / 2, .75), (x + .01, .81 - abs(x) * .3)]; m = c.shape(P); c.satin(m, np.where(mid_[..., None], rgb((.070, .054, .105)), rgb((.27, .10, .52))), x * 6, .0026, .0022, gold=.3); c.cord(c.stroke((np.array(P + [P[0]]), .0030)), (.70, .55, .95), .5, .0010)
    for _ in range(26): x, y, s = g.uniform(-.34, .34), g.uniform(.10, .98), g.uniform(.008, .020); P = [(x, y - s * 1.6), (x + s * .5, y), (x, y + s), (x - s * .45, y - s * .1)]; c.satin(c.shape(P), np.where((right > .5)[..., None], rgb((.05, .04, .08)), rgb((.45, .22, .80))), 0, .0022, .0014, gold=.4) if np.hypot(x / 1.0, y - .48) > .30 else None
    c.border(.018, .4, ((0, .0050), (1, .0026)), (.62, .46, .88), gold=.5); c.wear(.20)


@design
def emberforged(c):
    """a smith's apron: black hide, a long tabard of glowing cloth down the middle with forged chevrons, straps and rivets; the tabard's tongue is the longest"""
    g = np.random.default_rng(3); X, Y, L = c.X, c.Y, c.L; c.ground((.050, .036, .032), (.120, .085, .070), (.040, .024, .020), (.100, .058, .042)); f = c.fbm(.012, 4, 3); c.sh *= .90 + .20 * f; c.h += .0006 * f; half = lambda y: .072 + .060 * y / L; tab = np.abs(X) < half(Y)
    low = np.where(np.abs(X) < .150, L - .012 - np.abs(X) * .75, L - .165 + .010 * c.noise(.05, 2, 9)[9][None] - .16 * np.clip(np.abs(X) - .15, 0, 1)); c.cut(low); heat = st(Y, .25, L); 
    m = nd.gaussian_filter(tab.astype(F), .7) * c.mask; flame = np.clip(heat * .85 + .20 * c.fbm(.09, 8, sy=.2) + .10 * st(np.abs(X), .07, 0), 0, 1); c.patch(m, ramp([(.20, .040, .020), (.44, .085, .026), (.78, .23, .040), (.98, .52, .12)], flame), .0024, 1, .0016, shade=.8, lumps=.1); fl = st(c.orn("flame", .125, X, -Y), .35, .60) * m; c.dye(fl, (1.0, .62, .20), .45)
    iron = ramp([(.10, .095, .10), (.24, .22, .22), (.38, .35, .33)], .45 + .5 * c.fbm(.03, 12)); H = lambda y: float(half(y))
    for i, y in enumerate(np.arange(.150, L - .16, .118)): w = H(y) + .034; t = .021; d = .070; c.metal(c.shape([(-w, y - d), (0, y), (w, y - d), (w, y - d + t * 1.25), (0, y + t * 1.35), (-w, y - d + t * 1.25)]), iron, .0036, .9, .85, .50, .55); [c.metal(c.disc(s * (w - .011), y - d + .016, .0068), (.80, .48, .22), .0050, .2, .6, .38) for s in (1, -1)]; c.cord(c.stroke((np.array([(-H(y), y - d * H(y) / w + t * 1.6), (0, y + t * 1.95), (H(y), y - d * H(y) / w + t * 1.6)]), .0036)), (1.0, .56, .16), .5)
    for s in (1, -1): c.metal(st((np.abs(X - s * (half(Y) + .003)) * PX), 7.5, 6) * c.mask, iron * 1.05, .0030, .7, .7, .5, .55)
    for s in (1, -1):                                                # hammered plates along the sides, tongs' marks burnt into the hide
        for y in np.arange(.30, L - .20, .150): e = s * (float(c.w(y)) / 2 - .066); c.metal(c.shape([(e - s * .024, y - .034), (e + s * .020, y - .040), (e + s * .030, y + .034), (e - s * .024, y + .040)]), iron, .0032, 1.0, .8, .5, .55); [c.metal(c.disc(e + s * .002, y + q, .0056), (.80, .48, .22), .0045, .2, .5, .38) for q in (-.020, .020)]
    em = c.shape(*[star(g.uniform(-.45, .45), L - .17 - .62 * g.random() ** 1.6, g.uniform(.002, .006), 4, .5) for _ in range(150)]) * (1 - m); c.dye(em, (1.0, .52, .14), .9); c.dye(st(c.edge, .050, .002) * st(Y, .45, .85) * np.clip(.7 + c.fbm(.05, 20), 0, 1), (.80, .20, .03), .75); c.dye(st(c.edge, .010, .001) * st(Y, .5, .85), (1, .60, .18), .8)
    c.border(.022, .15, ((1, .0030),), (.70, .30, .10), gold=.3); c.stitch(c.mask.astype(F), (.74, .44, .20), .011, c.edge); c.cord(st(np.abs(c.edge - .003) * PX, 5.5, 4) * c.mask, (.62, .34, .14), .5); c.wear(.25)


@design
def dunesting(c):
    """a scorpion's tail runs down the spine, plate under plate, its legs reach round the sides, the sting curls over the hem's zigzag"""
    X, Y, L = c.X, c.Y, c.L; c.ground((.230, .115, .045), (.420, .235, .095), (.260, .140, .050), (.500, .300, .120)); c.dye(st(c.orn("sun", .105), .35, .6), (.72, .48, .20), .28); wide = float(c.w(L)); z = np.abs(np.mod(X / .092 + .5, 1) - .5) * 2; c.cut(lambda x: L - .010 - .060 * np.abs(np.mod(x / .092 + .5, 1) - .5) * 2)
    for k, y, col in ((1, L - .125, (.86, .62, .28)), (0, L - .098, (.10, .045, .025)), (0, L - .062, (.62, .22, .06))): q = (Y - y) / .092 + (1 - z) * .32 * -1 + .32; m = ((Y > y - .030 + .030 * (1 - z)) & c.mask).astype(F); c.patch(m, col, .0024, 1, .0010, shade=.5, lumps=.15); c.cord(st(np.abs(Y - y + .030 - .030 * (1 - z)) * PX, 3.6, 2.4) * c.mask, (.98, .78, .40), .6)
    dark, mid, light, gold = (.090, .036, .018), (.300, .120, .040), (.700, .360, .110), (.98, .72, .30); shell = lambda t: ramp([dark, mid, light, (.96, .66, .28)], t)
    for i, (y, r) in enumerate(((.200, 1.0), (.290, .96), (.385, .92), (.480, .84))):
        for s in (1, -1):                                            # legs, jointed
            k = r * (float(c.w(y)) / 2 - .040); P = curve([(s * .055, y - .02), (s * k * .60, y - .062 - .01 * i), (s * k * .98, y + .010), (s * k * .90, y + .110)], 45); w = np.interp(np.linspace(0, 1, len(P)), [0, .30, .36, .64, .70, 1], [.030, .024, .017, .020, .012, .002]); m = c.stroke((P, w)); d = c.inside(m); c.satin(m, shell(.22 + 70 * d * .7), .6 * s, .0025, .0036, shade=.8, gold=.2); c.cord(c.stroke((P, .0022)), gold, .5, .0008, shade=0); c.cord(m * st(d, .0030, .0020), (.92, .60, .22), .5, .0010, shade=0)
    segs = []; y = -.030; n = 10
    for i in range(n): w = .200 - .0135 * i; h_ = .099 - .0015 * i; segs.append((y, w, h_)); y += h_ * .78
    x_end = [0.0] * n
    def plate(a, b, it, g_):
        w = np.where(b < .62, .70 + .30 * np.sin(np.pi / 2 * np.clip(b / .62, 0, 1)), 1 - .55 * np.clip((b - .62) / .38, 0, 1) ** 2.2); low = 1 - .16 * a ** 2 - .05 * np.abs(np.sin(a * 6)); q = np.maximum(np.abs(a) / w, np.clip(b / low, 0, 2)); m = (b > 0) & (q < 1); keel = st(np.abs(np.abs(a) - .42), .075, .03) + st(np.abs(a), .07, .02); t = .16 + .62 * (1 - np.abs(a)) ** .8 * st(b, .05, .75) + .10 * np.sin(b * 34) * (1 - b) + g_.uniform(-.05, .05); rim = q > .925; bumps = st(np.abs(np.mod(b * 7, 1) - .5), .35, .15) * keel * (b > .2) * (b < .85); col = shell(t); col = col * (1 - .25 * keel[..., None]) + rgb(gold) * (.9 * np.clip(bumps, 0, 1) + 0 * a)[..., None] * .8; col = np.where(rim[..., None], rgb(gold), col); return m, col, (.80 + .20 * np.abs(np.sin(a * w * 60))) * np.where(rim, .8 + .2 * np.sin(b * 90 + a * 60), .62 + .45 * st(b, .0, .30)), .0055 * np.sqrt(np.clip(1 - np.minimum(np.abs(a) / w, 1) ** 2, 0, 1)) + .002 * b + .0012 * rim + .001 * bumps, .45 * rim + .08, .55
    c.pieces([[(0, y_, 0, h_, w, i)] for i, (y_, w, h_) in reversed(list(enumerate(segs)))], plate, .95, .016)
    yb = segs[-1][0] + segs[-1][2] * .90; bulb = c.disc(0, yb + .058, .058, .068); r = np.hypot(X / .058, (Y - yb - .058) / .068); P = curve([(.0, yb + .105), (-.045, yb + .150), (-.030, yb + .205), (.035, yb + .218), (.075, yb + .180)], 50); st_ = c.stroke((P, np.linspace(.046, .0025, len(P)))); d = c.inside(st_); c.satin(st_, shell(.15 + 34 * d), .8, .0024, .0050, shade=.9, gold=.25); c.cord(st_ * st(d, .0032, .0022), gold, .6, shade=0); c.satin(bulb, ramp([(1.0, .82, .34), (.94, .52, .12), (.40, .14, .035)], 1.15 * np.hypot(X + .016, Y - yb - .040) / .062 + .10 * c.noise(.02, 5)), .5, .0024, .0060, shade=.9, gold=.3); c.cord(st(np.abs(r - .96) * PX * .06, 4, 2.6), gold, .6)
    c.border(.026, .42, ((0, .0050), (1, .0032)), (.90, .62, .26), "chevron", .048); c.wear(.40)


@design
def viper(c):
    """snakeskin: every scale sewn on by itself, a chain of dark diamonds with gold edges down the back as on the serpent"""
    X, Y, L = c.X, c.Y, c.L; c.ground((.030, .085, .030), (.070, .160, .050)); s = .030; keep = c.body & (Y < L - .11); step = .0205; tone = np.array([(.022, .058, .030), (.060, .155, .052), (.145, .300, .090), (.52, .58, .20)], F); P = .232
    def scale(a, b, it, g_):
        x, y = it[0], it[1] + it[3] * .6; w = float(c.w(min(y, L))); amp = .30 * w; q = (np.mod((y - .02) / P, 1) - .5) * 2; d = abs(x) / amp + abs(q) * 1.02; e = abs(abs(x) - w * .5) / (.17 * w) + abs((np.mod((y - .02) / P + .5, 1) - .5) * 2)
        W = np.where(b < .42, .82 + .18 * np.sin(np.pi / 2 * np.clip(b / .42, 0, 1)), np.clip(1 - (np.maximum(b - .42, 0) / .58) ** 1.7, 0, 1) ** .72); q_ = np.abs(a) / np.maximum(W, 1e-3); m = (b > 0) & (b < 1) & (q_ < 1); t = g_.uniform(-.09, .09)
        if d < .56: base, gl = ramp(tone, .06 + t * .5 + .22 * b), .05
        elif d < .93: base, gl = ramp(np.array([(.38, .26, .06), (.80, .60, .20), (.94, .80, .42)], F), .30 + t + .5 * b), .45
        elif d < 1.10: base, gl = ramp(tone, .02 + .1 * b), 0
        elif e < .80: base, gl = ramp(tone, .78 + t + .18 * b), .15
        else: base, gl = ramp(tone, .36 + t + .30 * b), .05
        keel = st(np.abs(a), .16, .03) * (b > .15); rim = st(q_, .80, .95); return m, base * (1 + .35 * keel - .40 * rim)[..., None], (.62 + .46 * st(b, .10, .60)) * (.9 + .1 * np.abs(np.sin(b * 22))), .0026 * np.sqrt(np.clip(1 - q_ ** 2, 0, 1)) + .0016 * b + .0010 * keel, gl, .42
    rows = []; n = int((L - .012) / step)
    for j in range(n, -1, -1): y = j * step - .012; k = .86 + .32 * y / L; w = s * k; rows.append([((i + .5 * (j % 2)) * w, y - (.0 if y < L - .16 else .0), 0, .046 * k, w * 1.06, j * 100 + i + 50) for i in range(-22, 23) if abs((i + .5 * (j % 2)) * w) < float(c.w(max(y, 0))) / 2 + .02 and y + .046 * k < L - .006 - .07 * (abs((i + .5 * (j % 2)) * w) / .43) ** 2.2])
    m = c.pieces(rows, scale, .75, .007); c.mask = c.body & ((m > .5) | (Y < .10)) & (Y < L - .005); c.edge_(); e = c.side; r = c.body & (e < .0085); c.patch(st((.017 - e) * PX, -.7, .7) * c.mask, (.10, .055, .028), .0024, 1, .0020, hide=True); c.cord(st(np.abs(e - .0185) * PX, 4.4, 3), (.88, .70, .26), .6); c.stitch((c.body & (Y < L)).astype(F), (.80, .66, .30), .009, e); c.wear(.22, .05)


@design
def fenstalker(c):
    """a great fish's back: round scales that grow towards the hem, a spined fin of orange skin along the spine and another for a hem"""
    X, Y, L = c.X, c.Y, c.L; g = np.random.default_rng(8); c.ground((.020, .060, .110), (.050, .120, .180)); teal = np.array([(.018, .050, .100), (.035, .120, .190), (.070, .260, .310), (.200, .480, .480), (.62, .80, .70)], F); org = np.array([(.24, .045, .020), (.60, .155, .035), (.90, .36, .080), (1.0, .66, .26)], F); top = L - .31
    def scale(a, b, it, g_): r = np.where(b > .5, np.hypot(a, (b - .5) * 2), np.abs(a)); m = (b > 0) & (r < 1); k = it[1] / L; ring = np.abs(np.sin(r * 15)); t = .22 + .30 * k + g_.uniform(-.07, .07) + .30 * st(r, .2, .9) * (b > .3) - .18 * st(abs(it[0]), .10, .32); rim = r > .90; col = ramp(teal, t); col = np.where(rim[..., None], col * .6 + rgb((.40, .60, .52)) * .55, col); return m, col, (.80 + .22 * ring) * (.58 + .50 * st(b, .12, .60)), .0032 * np.sqrt(np.clip(1 - r ** 2, 0, 1)) + .0020 * b + .0005 * ring, .22 + .15 * rim, .40
    rows = []; y, j = -.03, 0
    while y < top - .035: s = .048 + .040 * max(y, 0) / L; rows.append([((i + .5 * (j % 2)) * s, y, 0, s * 1.10, s * 1.05, j * 100 + i + 50) for i in range(-9, 10)]); y += s * .50; j += 1
    n = 11; fan = lambda x, y_: x / (.60 + .40 * st(y_, top - .1, L)); q = (X / c.W + .5) * (n - 1); near = np.abs(q - np.round(q)); f = q % 1; k = np.clip((Y - top + .02) / (L - top), 0, 1); end = L - .010 - .035 * np.abs(q / (n - 1) * 2 - 1) ** 2; sag = .135 * np.clip(np.sin(np.pi * f), 0, 1) ** .8; vein = st(np.abs(np.mod(f * 5, 1) - .5), .18, .05); mem = (Y > top - .03) & (Y < end - sag); c.patch(mem.astype(F) * c.body, ramp(org, .12 + .70 * k + .14 * c.fbm(.05, 5)) * (1 - .30 * vein * k - .35 * st(end - sag - Y, .020, .002))[..., None], .0024, 0, .0010, lumps=.05, shade=.3)
    spine = st((near / (n - 1) * c.W - (.0062 - .0045 * k)) * PX, .8, -.8) * (Y > top - .03) * (Y < end); c.pieces(rows[::-1], scale, .8, .010); c.satin(spine, ramp([(.60, .20, .05), (.96, .78, .48)], k + .2), 0, .0024, .0036, gold=.1); c.mask = c.body & (Y < L - .005) & ((Y < end - sag) | (spine > .5) | (Y < top)); c.edge_()
    N = 10; y0, y1 = .055, top + .02; S, w1 = [], .060                  # the fin along the spine, folded to one side and the other
    t = (Y - y0) / (y1 - y0) * N; tooth = np.abs(np.mod(t, 1)); up = np.clip(np.sin(np.pi * np.clip((Y - y0) / (y1 - y0), 0, 1)), 0, 1) ** .5; for_s = w1 * up * (1 - .42 * np.clip(np.sin(np.pi * tooth), 0, 1) ** .8) + .004; m = st((np.abs(X) - for_s) * PX, .8, -.8) * (Y > y0) * (Y < y1); c.patch(m, ramp(org, .05 + 13.5 * np.abs(X)) * (1 - .25 * st(np.abs(np.mod(t * 4 + np.abs(X) * 60, 1) - .5), .2, .05))[..., None], .0024, 0, .0018, lumps=.1, shade=.95)
    rays = [((( 0, y0 + (i + .5) * 0 + i * (y1 - y0) / N), (s * w1 * float(np.sin(np.pi * np.clip(i / N, .02, .98)) ** .5) * 1.10, y0 + i * (y1 - y0) / N + .0)), (.0070, .0022)) for i in range(1, N) for s in (1, -1)]; c.satin(c.stroke(*rays), (.98, .80, .50), 0, .0022, .0026, gold=.1, shade=.5); c.satin(c.stroke((np.array([(0, y0 - .01), (0, y1 + .01)]), .012)), (.42, .11, .035), 0, .0026, .0036); c.cord(m * st(c.inside(m), .0034, .0022) , (.98, .62, .25), .2, .0010, shade=0)
    c.edge = np.where(Y < top - .01, c.side, 9).astype(F); c.border(.013, .3, ((0, .0055), (1, .0024)), (.36, .62, .66), gold=.4); c.edge_(); c.cord(st(np.abs(c.edge - .003) * PX, 4.5, 3) * c.mask * (Y > top) * (1 - spine), (.98, .66, .28), .2); c.wear(.22, .05)


@design
def lanternjaw(c):
    """the deep: a lure hangs from the collar and lights the cloth, under it a great jaw of needle teeth opens; torn weed for a hem"""
    X, Y, L = c.X, c.Y, c.L; g = np.random.default_rng(5); c.ground((.010, .030, .045), (.028, .080, .100), (.006, .040, .046), (.020, .110, .110)); lx, ly = .012, .345; r = np.hypot(X - lx, (Y - ly) * .92); c.ragged(L - .075, .070, 3, .024)
    c.dye(np.exp(-(r / .20) ** 2) * (.85 + .3 * c.fbm(.08, 4)), (.10, .40, .32), .85); c.dye(np.exp(-(r / .095) ** 2), (.58, .86, .40), .60); sc = c.orn("wave", .070); c.dye(st(sc, .35, .6), (.12, .36, .34), .35)
    cx, cy, a_, b_ = 0, .800, .345, .285; q = np.hypot((X - cx) / a_, (Y - cy) / b_) + .018 * c.fbm(.05, 6); throat = st(q, 1.02, .97); c.shadow(throat, .02, .7); c.dye(st(q, 1.25, 1.0) * (1 - throat), (.030, .120, .120), .7); c.dye(throat, ramp([(.002, .006, .010), (.006, .020, .026), (.030, .085, .085)], q ** 4), .97); c.h -= .001 * throat
    fold = st(np.abs(np.mod((q - 1.0) / .045, 1) - .5), .10, .40) * st(q, 1.30, 1.04) * (q > 1.0); c.sh *= 1 - .40 * fold; c.cord(st(np.abs(q - 1.0) * a_ * PX, 6.0, 4.5), (.120, .340, .290), .1)
    back, front = [], []                                             # needle teeth in two rows, no two alike
    for i in range(23):
        for sg in (1, -1):
            th = (i - 11) / 11 * 1.32 + g.uniform(-.03, .03); x, y = np.sin(th) * a_ * 1.0, cy - sg * np.cos(th) * b_ * 1.0; l = g.uniform(.070, .205) * (.35 + .65 * np.cos(th)); d = (0 if sg > 0 else np.pi) + sg * (x * 1.1 + g.uniform(-.14, .14)); (front if i % 2 else back).append(blade(x, y, d, l * (1 if i % 2 else .7), .010 + .050 * l, g.uniform(-.030, .030), 0, 24, .08))
    for S, dim in ((back, .55), (front, 1.0)): m = c.shape(*S); d = c.inside(m); tip = 1 - np.clip(q, 0, 1); near = np.exp(-(r / .30) ** 2); c.satin(m, ramp([(.10, .20, .17), (.44, .52, .36), (.80, .84, .62), (.95, .98, .80)], .08 + d / .006 * .35 + .55 * near + .5 * tip) * dim, np.pi / 2, .0022, .0036, shade=.6, gold=.05, wear=.1)
    P = curve([(.05, -.005), (.085, .08), (.070, .16), (.030, .23), (.012, .295)], 60); st_ = c.stroke((P, np.linspace(.017, .009, len(P)))); c.satin(st_, (.16, .42, .34), .3, .0024, .0040, shade=.9); c.cord(c.stroke((P + [.0015, 0], .0026)), (.62, .84, .46), .2, shade=0); c.cord(c.stroke(*[(curve([(lx, .295), (lx + s * .040, .317), (lx + s * .046, .360), (lx + s * .020, .407), (lx, .415)], 30), .0060) for s in (1, -1, .25)]), (.30, .50, .36), .4)
    bulb = c.disc(lx, ly + .010, .036, .046); rr = np.hypot((X - lx) / .036, (Y - ly - .010) / .046); c.satin(bulb * (1 - .0), ramp([(1, 1, .86), (.95, 1, .62), (.62, .90, .34), (.22, .52, .28)], rr), .5, .0024, .0060, shade=.6, gold=.1, wear=0); c.cord(st(np.abs(rr - 1.03) * PX * .04, 4, 2.6), (.40, .62, .40), .4)
    for _ in range(46): x, y, s = g.uniform(-.42, .42), g.uniform(.05, L - .1), g.uniform(.0025, .0055); c.dye(c.disc(x, y, s), (.62, .94, .56), .9) if np.hypot(x / a_, (y - cy) / b_) > 1.2 else None
    c.border(.015, .35, ((0, .0050), (1, .0024)), (.24, .50, .42), gold=.3); c.wear(.15)


@design
def aurora(c):
    """a night sky dyed into the cloth: curtains of northern light over snow peaks, no crest; a straight hem with a white fringe"""
    X, Y, L = c.X, c.Y, c.L; g = np.random.default_rng(19); c.ground((.030, .050, .115), (.070, .110, .210), (.040, .090, .135), (.080, .160, .220), folds=.6); c.cut(L - .055); c.dye(c.shape(*[star(g.uniform(-.5, .5), .02 + .60 * g.random(), g.uniform(.0018, .0050), 4, .45) for _ in range(260)]), (.92, .96, 1.0), .9)
    fibre = .62 + .38 * c.noise(.006, 3, .5) + .20 * c.noise(.022, 4, .6)
    for y0, amp, f, ph, h_, low_, mid_, top_, p in ((.60, .055, 9, .4, .46, (.70, .98, .74), (.16, .70, .56), (.30, .26, .66), .85), (.47, .075, 7, 2.3, .40, (.62, 1.0, .80), (.12, .62, .62), (.46, .24, .68), .95), (.34, .050, 11, 4.4, .30, (.55, .95, .86), (.22, .52, .74), (.60, .30, .70), .75)):
        e = y0 + amp * np.sin(X * f + ph) + amp * .35 * np.sin(X * f * 2.7 + ph * 2) + .15 * X; k = (e - Y) / (h_ * (.75 + .35 * np.sin(X * f * 1.7 + ph))); on = st(k, -.03, .012) * np.clip(1 - k, 0, 1) ** 1.15; bright = np.clip(fibre + .35 * np.cos(X * f + ph), 0, 1.3); c.dye(np.clip(on * bright * p, 0, 1), ramp([low_, mid_, mid_, top_, (.12, .10, .34)], k)); hot = st(np.abs(k - .02), .035, .0) * np.clip(bright, 0, 1); c.dye(hot, (.86, 1.0, .88), .55)
    for j, (y0, h_, col, lit) in enumerate(((.800, .115, (.100, .170, .260), (.34, .48, .62)), (.880, .130, (.060, .105, .175), (.70, .80, .88)), (.985, .085, (.030, .058, .105), (.44, .56, .68)))):
        n = 12; n = (7, 5, 8)[j]; x = np.linspace(-.60, .60, n * 2 + 1) + g.uniform(-.018, .018, 2 * n + 1) + (0, .03, -.02)[j]; y = np.where(np.arange(2 * n + 1) % 2, -h_ * g.uniform(.40, 1.25, 2 * n + 1), h_ * .10 * g.uniform(-1, 1, 2 * n + 1)); ridge = y0 - (1.151 - L) + np.interp(X[0], x, y) + .010 * c.noise(.022, 30 + j, 9)[5] + .004 * c.noise(.006, 40 + j, 9)[5]; m = st((Y - ridge[None]) * PX, -.7, .7) * c.mask; slope = np.gradient(nd.gaussian_filter1d(ridge, 5))[None] * 1.0; d = Y - ridge[None]; sun = np.clip(.5 + .6 * nd.gaussian_filter1d(slope, 14, axis=1) + .22 * c.fbm(.025, 50 + j, sy=.05), 0, 1); snow = st(d + .022 * c.noise(.012, 60 + j, .06) + .012 * c.noise(.004, 65 + j, .04), h_ * .85, h_ * .30)
        c.shadow(m, .010, .45, -.003, 0); c.satin(m, mix(rgb(col), rgb(lit), (snow * (.30 + .70 * st(sun, .35, .65)))[..., None]), 1.2, .0025, .0016, shade=0, gold=.05, wear=.2); c.cord(st(np.abs(d - .001) * PX, 3.4, 2.2) * c.mask, lit, .2, .0009, shade=.2)
    c.border(.034, .50, ((0, .0050), (1, .0036), (1.2, .0018)), (.76, .84, .90), "snow", .066, gold=.5); c.fringe(L - .055, (.86, .92, .95), .048, .0058, .15); c.wear(.12)


@design
def glasswing(c):
    """a dragonfly's wings, folded: two long panes to each side, their cells leaded in gold thread, the cloth ends where the wings do"""
    X, Y, L = np.abs(c.X), c.Y, c.L; g = np.random.default_rng(17); c.ground((.030, .085, .055), (.075, .175, .105), (.040, .110, .050), (.100, .220, .090)); c.dye(st(c.orn("fern", .11), .35, .6), (.26, .42, .18), .35); keep = c.body & (Y < L - .235); allw = np.zeros(X.shape, F); s = np.sign(c.X)
    for (x0, y0), (x1, y1), w_, cols, seed in (((.060, .060), (.355, L - .015), .235, ((.035, .200, .150), (.080, .400, .280), (.300, .660, .460)), 1), ((.030, .045), (.105, L - .012), .215, ((.055, .260, .185), (.140, .520, .370), (.480, .820, .600)), 2)):
        d = np.array([x1 - x0, y1 - y0]); l = np.hypot(*d); d = d / l; b = ((X - x0) * d[0] + (Y - y0) * d[1]) / l; a = ((X - x0) * d[1] - (Y - y0) * d[0]); W = w_ / 2 * np.where(b < .80, .22 + .78 * np.sin(np.pi / 2 * np.clip(b / .80, 0, 1)) ** .8, np.sqrt(np.clip(1 - (np.maximum(b - .80, 0) / .20) ** 2.2, 0, 1))); m = st((W - np.abs(a)) * PX, -.8, .8) * (b > 0) * c.body; k = a / np.maximum(W, .004)       # -1 inner .. 1 outer edge
        P = np.stack([g.uniform(-1, 1, 170) * w_ / 2, g.uniform(-.02, 1.03, 170) * l], 1); q = np.stack([(a).ravel(), (b * l).ravel() * .50], 1); D_, I = cKDTree(P * [1, .50]).query(q, k=2); P2 = P * [1, .50]; gap = ((D_[:, 1] ** 2 - D_[:, 0] ** 2) / (2 * np.linalg.norm(P2[I[:, 1]] - P2[I[:, 0]], axis=1))).reshape(X.shape).astype(F); cell = I[:, 0].reshape(X.shape); tone = g.uniform(-.16, .16, 170)[cell]
        c.shadow(m, .016, .85, .006, 0); c.patch(m, ramp(cols, .20 + .55 * b + tone + .18 * c.fbm(.08, 20 + seed)) * (1 + .16 * st(gap, .0, .012))[..., None], .0022, 1, .0012, shade=0, lumps=.08); c.put(m, None, None, None, .16, .40);
        c.cord(m * st(gap, .0016, .0009), (.36, .52, .28), .25, .0010, shade=.35); ribs = np.zeros(X.shape, F)                      # fine leading, then the long veins
        for v, w1 in ((-.62, .0032), (-.30, .0042), (.04, .0036), (.36, .0046), (.70, .0052)): ribs = np.maximum(ribs, st(np.abs(a - v * W * (.35 + .65 * np.clip(b * 1.4, 0, 1))), w1 * .62, w1 * .40))
        c.cord(m * ribs * (b < .97), (.70, .64, .30), .55, .0014, shade=.5); e = (W - np.abs(a)); e = c.inside(m, .03); c.cord(m * st(e, .0072, .0060), (.90, .74, .32), .7, .0024); spot = st(np.hypot((k - .45) * W, (b - .87) * l * .6) * PX, .028 * PX, .024 * PX); c.dye(m * spot, (.92, .74, .28), .80); c.dye(m * spot * st(np.hypot((k - .45) * W, (b - .87) * l * .6), .018, .012), (.12, .09, .03), .8); allw = np.maximum(allw, m)
    c.mask = c.body & (Y < L - .005) & ((allw > .5) | keep & (Y < .84)); c.mask = nd.binary_opening(c.mask, np.ones((3, 3)), 7); lab, n = nd.label(c.mask); c.mask = lab == np.bincount(lab[c.mask]).argmax(); c.edge_()
    y = .052; body = [[(0, y + i * .040, 0, .058, .062 - .0045 * i, i)] for i in range(9)]
    def seg(a, b, it, g_): r = np.hypot(a, np.maximum(b - .55, 0) / .45); m = (b > 0) & (r < 1); rim = r > .86; col = ramp([(.030, .110, .070), (.090, .330, .200), (.42, .70, .40)], .15 + .75 * (1 - np.abs(a)) * b); return m, np.where(rim[..., None], rgb((.90, .74, .32)), col), .75 + .25 * np.abs(np.sin(a * 30)), .005 * np.sqrt(np.clip(1 - r ** 2, 0, 1)), .5 * rim + .15, .5
    c.pieces(body[::-1], seg, .9); r = c.side; c.sh *= 1 - .4 * st(r, .015, .012) * (Y < .5); c.cord(st(np.abs(r - .0035) * PX, 5.4, 4) * c.mask * (Y < .80), (.88, .74, .32), .7); c.cord(st(np.abs(r - .0145) * PX, 3.4, 2.2) * (Y < .40) * (1 - allw), (.88, .74, .32), .6); c.wear(.15)


@design
def silverhart(c):
    """a plain field of green wool, a heavy border of silver leaves, the stag small and high between the shoulders; the hem one round tongue with fur along it"""
    X, Y, L = c.X, c.Y, c.L; c.ground((.045, .125, .100), (.105, .225, .180), (.038, .095, .080), (.090, .185, .150), folds=1.5, lumps=1.2); w = float(c.w(L)) / 2; c.cut(lambda x: L - .030 - .200 * (1 - np.sqrt(np.clip(1 - (np.abs(x) / (w * 1.02)) ** 2.3, 0, 1)))); low = c.mask.copy(); silver = (.80, .86, .84)
    c.border(.062, 0, ((0, .0060), (1, .0050), (1.10, .0022)), silver, "knot", .105, (.76, .83, .81), field=(.036, .062, .058), gold=.55, off=.006); d = c.edge; c.cord(st(np.abs(d - .080) * PX, 2.6, 1.6), silver, .5)
    c.crest(.232, .300, .300, (.050, .125, .100), (.86, .92, .90), silver, ring=False, tone0=.62)
    g = np.random.default_rng(6)
    def tuft(a, b, it, g_): m, k = fur(a, b, g_); return m, ramp([(.26, .28, .29), (.60, .62, .62), (.95, .96, .95)], .10 + .55 * b + .45 * k + g_.uniform(-.12, .12)), .62 + .42 * k, .0034 * k + .003 * (1 - np.abs(a)), 0, .95
    x = np.linspace(-w * 1.02, w * 1.02, 400); y = L - .030 - .200 * (1 - np.sqrt(np.clip(1 - (np.abs(x) / (w * 1.02)) ** 2.3, 0, 1))); s = np.concatenate([[0], np.cumsum(np.hypot(np.diff(x), np.diff(y)))]); rows = []
    for off, n in ((-.004, 74), (-.022, 72), (-.038, 70)): u = np.linspace(0, s[-1], n) + g.uniform(-.004, .004, n); px, py = np.interp(u, s, x), np.interp(u, s, y); rows.append([(a_, b_ + off, -a_ * 1.5 + g.uniform(-.16, .16), .060, .030, g.integers(1e6)) for a_, b_ in zip(px, py)])
    m = c.pieces(rows, tuft, .7, .008); c.mask = c.body & (low | (m > .5)) & (Y < L - .004); c.edge_(); c.wear(.28)


@design
def tuskreaver(c):
    """a boar's pelt, tuft on tuft; two great tusks lashed across it with red hide, clan marks in ochre between them"""
    X, Y, L = c.X, c.Y, c.L; g = np.random.default_rng(10); c.ground((.060, .035, .024), (.130, .080, .052)); bristle = np.exp(-(X / .055) ** 2); rows = []; y = L - .070
    def tuft(a, b, it, g_): m, q = fur(a, b, g_); k = np.exp(-(it[0] / .055) ** 2); return m, ramp([(.036, .020, .015), (.125, .072, .046), (.290, .185, .112), (.52, .38, .25)], .02 + .42 * b * (1 - .55 * k) + .42 * q + g_.uniform(-.12, .12) + .10 * np.sin(it[0] * 21 + it[1] * 9)), .58 + .46 * q, .0036 * q + .0025 * (1 - np.abs(a)), 0, .92
    while y > -.05: n = 62; rows.append([(x + g.uniform(-.007, .007), y + g.uniform(-.012, .012), -x * .55 + g.uniform(-.20, .20), g.uniform(.062, .092) * (1.15 if abs(x) < .06 else 1), .030, g.integers(1e6)) for x in np.arange(-.44, .441, .0150)]); y -= .026
    m = c.pieces(rows, tuft, .50, .007); c.mask = c.body & ((m > .5) | (Y < L - .10)) & (Y < L - .004) ; side = c.side + .010 * c.noise(.008, 9, .03); c.mask &= (side > .006) | (Y < .10); c.edge_()
    mark = c.shape(*[blade(s * (.030 + .055 * i), .585 - .030 * i, -s * .10, .245 - .050 * i, .030, s * .012, 0, 26, .3) for i in range(3) for s in (1, -1)], star(0, .520, .040, 4, .55, 0, 1.6)); rub = np.clip(.75 + .8 * c.noise(.010, 11, .05), 0, 1); c.dye(mark * rub, (.86, .42, .13), .90); c.dye(st(np.abs(np.hypot(X, (Y - .335)) - .082), .010, .006) * rub, (.86, .42, .13), .85); c.dye(c.disc(0, .335, .030) * rub, (.86, .42, .13), .9)
    for s in (1, -1):
        P = curve([(s * .045, .700 + .165), (s * .175, .835), (s * .262, .690), (s * .262, .520), (s * .205, .375)], 80); w = np.linspace(.074, .003, len(P)) ** 1.0 * np.linspace(1, 1.0, len(P)); m = c.stroke((P, w)); d = c.inside(m); k = nd.gaussian_filter(d, 2); t = np.clip((.87 - Y) / .5, 0, 1); grain = c.noise(.004, 14, .06); c.metal(m, ramp([(.36, .22, .11), (.70, .56, .36), (.90, .82, .64), (.96, .92, .80)], .15 + .55 * t + 14 * d * .8 + .10 * grain), .0085, .25, .95, .42, .0); crack = m * st(np.abs(c.fbm(.05, 15)), .030, .008) * st(t, .7, .1); c.dye(crack, (.20, .12, .06), .7)
        for i in (12, 17, 22, 40, 44): p, q = P[i], P[i + 1] - P[i]; q = q / np.hypot(*q); nn = np.array([-q[1], q[0]]); W = w[i] * .62; c.satin(c.stroke((curve([p - nn * W, p + q * .006, p + nn * W], 12), .0120)), ramp([(.26, .055, .030), (.52, .13, .065)], .5 + .5 * c.noise(.01, 17)), np.arctan2(nn[1], nn[0]) + 1.57, .0040, .0060, shade=.8)
        [c.metal(c.shape([(x, y0 - h_), (x + .011, y0 - h_ * .3), (x + .006, y0 + .012), (x - .008, y0 + .010), (x - .010, y0 - h_ * .4)]), ramp([(.26, .09, .46), (.60, .32, .88), (.88, .70, 1.0)], .5 + 25 * (X - x)), .006, .2, .8, .25, .15) for x, y0, h_ in ((s * .088, .870, .050), (s * .066, .882, .036), (s * .110, .872, .034))]
    e = st(c.edge, .030, 0) * (Y < .10); c.patch((Y < .045) * (c.side < 9) * c.body, (.30, .085, .045), .0024, 1, .003, (.76, .58, .36), .008, hide=True, shade=.8); c.wear(.35, .05)


def hexes(c, s):
    """honeycomb: distance from the cell's middle 0..1 (1 = the wall), the middle's place, a number for each cell"""
    a, b = c.X / s, c.Y / (s * .8660); r0 = np.round(b / 1.0); best = None
    for dj in (-1, 0, 1):
        j = r0 + dj; i = np.round(a - .5 * np.mod(j, 2)) + .5 * np.mod(j, 2); dx, dy = np.abs(a - i), np.abs(b - j) * .8660; d = np.maximum(dx, dx * .5 + dy * .8660) * 2; best = (d, i, j) if best is None else tuple(np.where(d < best[0], n, o) for n, o in ((d, best[0]), (i, best[1]), (j, best[2])))
    d, i, j = best; return d, i * s, j * s * .8660, (np.abs(i * 2 * 7919 + j * 104729).astype(int) % 100003)


@design
def amberback(c):
    """the beetle knight's crest on night blue, and honeycomb full of amber that climbs from the hem; the hem breaks along the cells"""
    X, Y, L = c.X, c.Y, c.L; c.ground((.060, .080, .160), (.150, .195, .340), (.045, .055, .120), (.115, .145, .260)); c.dye(st(c.orn("comb", .085), .35, .6), (.24, .30, .50), .40); d, hx, hy, k = hexes(c, .066); g = np.random.default_rng(12).random(100003).astype(F); q = g[k]; p = st(hy + .50 * np.abs(hx) + .035 * np.sin(hx * 17 + 1), .66, 1.02); on = q < p * 1.08; full = on & (g[(k * 7) % 100003] < .82); gone = hy > L - .055 - .075 * g[(k * 13) % 100003] - .035 * (np.abs(hx) > .3); c.cut(np.where(gone, -1, 9).astype(F)); lab, n = nd.label(c.mask); c.mask = lab == np.bincount(lab[c.mask]).argmax(); c.edge_()
    c.crest(.375, .43, .400, (.070, .092, .175), (.86, .54, .18), (.90, .62, .24))
    free = 1 - st(nd.gaussian_filter(c.crest_mask, 10), .02, .10); on_ = on * (free > .5) * c.mask; full = full * on_; cell = st((.90 - d) * .033 * PX, -.7, .7); m = full * cell; c.shadow(on_ * 1.0, .010, .3); lens = np.sqrt(np.clip(1 - np.minimum(d, 1) ** 2, 0, 1)); lx, ly = X - hx, Y - hy; glow = st(np.hypot(lx + .008, ly + .010), .030, .004)
    c.satin(m, ramp([(.42, .13, .020), (.80, .36, .050), (.98, .64, .16), (1.0, .88, .50)], .22 + .42 * glow + .30 * lens + .35 * (g[(k * 17) % 100003] - .5)), 1.05 * np.round(q * 2.9), .0025, .0045, shade=.3, gold=.22, wear=.06); c.dye(m * st(np.hypot(lx + .010, ly + .012), .0055, .003), (1, .97, .80), .75); c.patch(on_ * (1 - full) * cell * (g[(k * 3) % 100003] < .45), (.040, .046, .080), .0024, 1, .0004, shade=.1); wall = on_ * st(np.abs(d - .965), .075, .045); c.cord(wall, (.80, .52, .20), .65, .0022)
    c.cord(st(np.abs(c.edge - .0035) * PX, 5.6, 4.2) * c.mask, (.86, .57, .22), .7); c.edge = np.where(Y < L - .20, c.side, 9).astype(F); c.border(.032, .45, ((0, .0050), (1, .0038)), (.90, .60, .22), "comb", .056); c.edge_(); c.wear(.25)


@design
def stonecoil(c):
    """quartered, wine red and the green of old bronze, a key pattern along the seams, the ram's crest where the quarters meet; a straight hem, a heavy fringe"""
    X, Y, L = c.X, c.Y, c.L; c.ground((.150, .036, .028), (.340, .095, .064), (.110, .030, .026), (.270, .080, .058)); c.cut(L - .080); y0 = .440; green = (X * (Y - y0) > 0).astype(F); c.patch(green * c.body, ramp([(.040, .125, .100), (.095, .240, .185)], .5 + .5 * c.fbm(.15, 5)), .0024, 0, .0008, shade=.3); c.dye(st(c.orn("spiral", .105), .35, .6), np.where((green > .5)[..., None], rgb((.30, .50, .36)), rgb((.60, .26, .15))), .45); gold = (.88, .70, .38)
    for along, across in ((Y, X), (X, Y - y0)):                      # the band on the seams
        b = st(np.abs(across), .0268, .0262); c.patch(b * c.mask, (.075, .040, .030), .0022, 1, .0010, shade=.5); s = .040; u = np.mod(along / s, 1); v = across / .021; key = np.zeros(X.shape, F)
        for a0, a1, b0, b1 in ((0, 1, .62, .86), (0, .14, -.86, .86), (.0, .80, -.86, -.62), (.66, .80, -.86, .30), (.34, .80, .08, .30), (.34, .48, -.34, .30)): key = np.maximum(key, ((u >= a0) & (u < a1) & (v > b0) & (v < b1)).astype(F))
        c.cord(nd.gaussian_filter(key, .8) * (b > .5) * c.mask, gold, .7, .0010, shade=.3); c.cord(st(np.abs(np.abs(across) - .0275) * PX, 4.4, 3.2) * c.mask, gold, .7)
    r, a = polar(c, 0, y0 - .015); disc = st((.205 - r) * PX, -.7, .7); c.patch(disc, ramp([(.040, .024, .022), (.110, .060, .045)], r / .2 + .3 * c.fbm(.1, 8)), .0024, 1, .0020, shade=.85); c.cord(c.ring(0, y0 - .015, .203, .0080), gold, .8, .0026); c.cord(c.ring(0, y0 - .015, .186, .0030), gold, .7); bead = np.mod(a / (np.pi / 30) + .5, 1) - .5; c.metal(st(np.hypot(bead * np.pi / 30 * .1945, r - .1945) * PX, 8.4, 7), gold, .0040, .1, .3, .4)
    c.crest(y0 - .030, .345, .365, (.10, .035, .026), (.86, .72, .42), (.88, .74, .46), ring=False, tone0=.56)
    c.border(.026, .5, ((0, .0060), (1, .0040)), gold); c.fringe(L - .080, (.66, .46, .20), .070, .0066, .5, tip=.15); c.wear(.38)


@design
def glacierheart(c):
    """the ice king's crest; frost grows up from the hem in ferns, the hem is a row of ice crystals"""
    X, Y, L = c.X, c.Y, c.L; g = np.random.default_rng(4); c.ground((.040, .085, .140), (.100, .180, .265), (.110, .230, .330), (.250, .410, .520)); n = 13; tips = np.linspace(-.42, .42, n) + g.uniform(-.02, .02, n); low = L - .015 - .13 * g.random(n) - .03 * (np.arange(n) % 2); wide = g.uniform(.058, .088, n); m_, lit, inner = np.zeros(X.shape, bool), np.ones(X.shape, F), np.zeros(X.shape, F)
    cloth = L - .200 + .012 * np.sin(X * 50) + .010 * c.noise(.012, 3, 9)[7][None]
    S = []
    def fern(x, y, a, l, w, depth):
        P = [np.array([x, y])]; n_ = 14; bend = g.uniform(-.05, .05)
        for _k in range(n_): a += bend + g.uniform(-.03, .03); P.append(P[-1] + np.array([-np.sin(a), np.cos(a)]) * l / n_)
        S.append((P, np.linspace(w, w * .35, n_ + 1)))
        if depth: [fern(*P[k], a + s * .92, l * (.36 if depth > 1 else .28) * (1.05 - k / n_), w * .62, depth - 1) for k in range(1, n_, 1 if depth > 1 else 3) for s in (1, -1)]
    for x in np.linspace(-.42, .42, 9): x += g.uniform(-.02, .02); fern(x, L - .19, np.pi - x * .5 + g.uniform(-.12, .12), g.uniform(.18, .27) * (.75 + 1.0 * abs(x)), .0040, 2)
    m = c.stroke(*S); c.dye(np.clip(nd.gaussian_filter(m, 14) * 1.6, 0, 1) * (Y > .5), (.42, .62, .76), .55); c.cord(m * (Y > .50), (.66, .80, .90), .15, .0008, shade=.2); ice = np.array([(.10, .26, .42), (.28, .54, .72), (.62, .84, .94), (.93, .98, 1.0)], F); keep = c.body & (Y < cloth)
    for i in g.permutation(n):
        x, y, w = tips[i], low[i], wide[i]; top = y - g.uniform(.20, .28); sk = g.uniform(-.3, .3) * w; P = [(x - w * .30, top + .045), (x + sk * .4, top), (x + w * .34, top + .055), (x + w * .5, y - .095), (x + sk, y), (x - w * .5, y - .080)]; mid = [(x + sk * .4, top), (x - w * .02, top + .075), (x + w * .06, y - .10), (x + sk, y)]; whole = c.shape(P); L_ = c.shape([P[0], P[1], mid[1], mid[2], P[4], P[5]]); c.shadow(whole, .012, .7); c.metal(whole, ramp(ice, .10 + .12 * c.fbm(.06, 9) + .22 * st(Y, top, y)), .0050, .3, 0, .22, .12); c.metal(L_, ramp(ice, .78 + .14 * c.fbm(.05, 10) - .18 * st(Y, top, y)), .0050, .3, 0, .20, .12); c.metal(c.stroke((np.array(P + [P[0]]), .0030), (np.array(mid), .0022)), (.86, .95, 1.0), .0012, .1, 0, .2, .1); m_ |= whole > .5
    c.mask = c.body & (Y < L - .005) & (keep | m_); c.edge_(); c.crest(.375, .43, .420, (.050, .110, .180), (.74, .85, .92), (.80, .90, .96)); c.edge = np.where(keep & (Y < L - .24), c.side, 9).astype(F); c.border(.030, .45, ((0, .0050), (1, .0036)), (.72, .84, .92), "snow", .060, gold=.4); c.edge_(); c.wear(.10)


@design
def springjaw(c):
    """scrap and hide: a patched dark cloth, the trap's crest, chains from the collar, a steel jaw riveted along the hem"""
    X, Y, L = c.X, c.Y, c.L; g = np.random.default_rng(2); c.ground((.060, .046, .040), (.135, .105, .086), (.052, .036, .028), (.150, .090, .056), lumps=1.5)
    for P, col, k in (([(-.34, .60), (-.10, .63), (-.13, .87), (-.42, .84)], (.170, .075, .042), 1), ([(.13, .70), (.36, .67), (.42, .90), (.10, .89)], (.105, .090, .078), 2), ([(.10, .06), (.24, .09), (.25, .24), (.12, .20)], (.150, .070, .040), 3)): c.patch(c.shape(P) * (c.side > .035), col, .0030, k % 2, .0018, (.62, .52, .38), .007, hide=k != 2, shade=.75, seed=k)
    c.crest(.395, .43, .350, (.070, .055, .048), (.78, .72, .62), (.62, .56, .48), low=.93); n = 8; w = float(c.w(L)); z = L - .125; x = X / w * n + (n % 2) * .5; q = np.abs(np.mod(x, 1) - .5) * 2; j = np.floor(x).astype(int) + 9; l = (.108 - .030 * g.random(24))[j]; tooth = Y < z + l * (1 - q ** 1.15) + .006; c.mask = c.body & (Y < L - .004) & tooth; c.edge_(); steel = ramp([(.10, .10, .11), (.27, .27, .285), (.48, .475, .47), (.72, .70, .66)], .46 + .45 * c.fbm(.035, 5) + .20 * c.noise(.10, 6, .004)); rust = st(c.fbm(.045, 7), .05, .50)[..., None]; steel = mix(steel, rgb((.42, .165, .060)) * (.8 + .3 * c.noise(.008, 8))[..., None], rust * .75)
    m = (c.mask & (Y > z - .010)).astype(F); c.metal(m, steel * (np.where(np.mod(x, 1) < .5, 1.18, .72))[..., None], .0046, .7, .6, .42, .70); c.dye(st(c.edge, .004, .001) * m, (.80, .78, .74), .6); bar = st(np.abs(Y - z + .034 - .003 * np.sin(X * 31)) * PX, .031 * PX + .7, .031 * PX - .7) * c.body; c.metal(bar, steel, .0052, 1.1, .9, .42, .70)
    for i in range(-5, 6): X0 = i * w / n * .96; c.metal(c.disc(X0, z - .034, .0108), (.60, .56, .50), .0075, .3, .9, .38)
    for s in (1, -1):                                                # chains hang in an arc from the collar
        P = curve([(s * .17, .02), (s * .225, .20), (s * .245, .42), (s * .200, .60)], 120); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
        for i, u in enumerate(np.arange(.012, d[-1], .021)): p = np.array([np.interp(u, d, P[:, k]) for k in (0, 1)]); a = np.arctan2(*(np.array([np.interp(u + .01, d, P[:, k]) for k in (0, 1)]) - p)); o, h_ = c.disc(*p, .0088, .0152, a), c.disc(*p, .0040, .0095, a); c.metal(np.clip(o - h_, 0, 1) if i % 2 == 0 else c.disc(*p, .0034, .0150, a), (.44, .42, .40) if i % 3 else (.42, .24, .14), .0040, .4, .8, .42, .75)
        p = P[-1]; hook = c.stroke((curve([p, p + (0, .035), p + (-s * .018, .062), p + (-s * .040, .048), p + (-s * .040, .030)], 30), np.linspace(.0105, .0030, 28)[:len(curve([p, p + (0, .035), p + (-s * .018, .062), p + (-s * .040, .048), p + (-s * .040, .030)], 30))] if len(curve([p, p + (0, .035), p + (-s * .018, .062), p + (-s * .040, .048), p + (-s * .040, .030)], 30)) <= 28 else .008)); c.metal(hook, (.46, .44, .42), .0050, .4, .9, .40, .75)
    e = np.where(Y < z - .066, c.side, 9).astype(F); c.edge = e; c.patch(st(e, .0246, .0240) * c.body * (Y < z - .064), (.120, .064, .040), .0024, 1, .0018, (.66, .55, .40), .008, hide=True, shade=.7); c.edge_(); c.wear(.55)


if __name__ == "__main__":
    A = sys.argv[1:]
    for s in (A or list(D)):
        t = time.time(); out = os.path.join(SETS, s + "_cx"); big = (gear_paths.WORK + "/fine/") + s + "_cx"; os.makedirs(big, exist_ok=True)
        if not os.path.exists(out): subprocess.run(["cmd", "/c", "mklink", "/J", os.path.abspath(out), os.path.abspath(big)], check=True, stdout=subprocess.DEVNULL)
        c = Loom(s, seed=sum(map(ord, s)) % 97 + 1)
        try: D[s](c)
        except Exception: traceback.print_exc(limit=-1); print('FAIL', s); continue
        c.finish(os.path.join(out, "tex_src", "cloak"), os.path.join(out, "work")); print("CLOAK %s %.0f s" % (s, time.time() - t), flush=True)
