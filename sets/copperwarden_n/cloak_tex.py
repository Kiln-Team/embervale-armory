"""python copperwarden_n/cloak_tex.py: the Copper Warden's cape: a tinker's roll of oiled leather, bound in blue wool, tools in its pockets, a hammered copper beech leaf on the back, a hem of
pocket ends. Painted on fine/cloak_loom.py's cloth (the cloth itself is not changed) -> copperwarden_n_f/tex_src/cloak"""
import os, sys
import numpy as np
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "fine"))
from cloak_loom import *  # noqa
from cloak_loom import F, PX, Loom, curve, mix, nd, ramp, rgb, st
c = Loom("copperwarden", seed=17); X, Y, L = c.X, c.Y, c.L; g = np.random.default_rng(5); print("cloth %.3f long, wide %.3f .. %.3f" % (L, c.wr[0], c.wr[-1]))
THREAD, BLUE = (.66, .53, .35), ramp([(.075, .120, .235), (.165, .235, .400)], .5 + .5 * c.fbm(.10, 5)); COPPER = [(.24, .095, .050), (.52, .235, .130), (.76, .400, .245), (.95, .66, .47)]
STEEL = [(.10, .10, .11), (.28, .28, .29), (.50, .49, .47), (.74, .72, .68)]; WOOD = [(.22, .12, .06), (.44, .27, .14), (.62, .42, .24)]


def leather(m, cols, seed, thick=.0014, crease=.5, shade=.7, grain=1.0):
    """oiled hide: pebbled grain, long soft creases, pale where it is rubbed, dark where the oil sits"""
    n = c.fbm(.0045, 100 + seed, 3); big = c.fbm(.13, 101 + seed); cr = np.abs(c.fbm(.06, 102 + seed, 3, .030)); line = st(cr, .055, .0) * st(c.fbm(.12, 103 + seed), -.1, .35); d = c.inside(m); lip = np.clip(d / .004, 0, 1); rub = st(d, .011, .001) * np.clip(.6 + c.fbm(.025, 104 + seed), 0, 1)
    t = .48 + .30 * big + .10 * n + .07 * c.noise(.004, 105 + seed, .03) + .22 * rub - .13 * line * crease; c.shadow(m, .012, shade, .005, .003); c.put(m, ramp(cols, t), (.90 + .10 * n * grain) * (.74 + .26 * lip) * (1 - .10 * line * crease), c.h * .15 + thick * np.sqrt(np.clip(1 - (1 - lip) ** 2, 0, 1)) + .00030 * n * grain - .0005 * line * crease, 0, .58 - .10 * big); return d


def stitches(m, inset, d=None, row2=None):
    d = c.inside(m) if d is None else d; c.sh = c.sh * (1 - .35 * st(np.abs(d - inset), .0024, .0008) * (m > .5)); c.h = c.h - .0006 * st(np.abs(d - inset), .0022, .0006) * (m > .5); c.stitch(m, THREAD, inset, d, .0072, .0019)
    if row2: c.stitch(m, THREAD, row2, d, .0072, .0019)


def rivet(x, y, r=.0068): c.metal(c.disc(x, y, r), ramp(COPPER, .72 + .5 * c.fbm(.01, 61)), .0050, .3, .9, .30, .80); c.sh *= 1 + .5 * c.disc(x - r * .3, y - r * .35, r * .30)


HIDE, DARK, PALE = [(.150, .068, .034), (.290, .140, .068), (.430, .225, .112), (.590, .355, .200)], [(.085, .046, .030), (.170, .094, .058), (.265, .152, .094), (.400, .250, .158)], [(.20, .105, .05), (.36, .205, .105), (.50, .315, .175), (.64, .44, .27)]
leather(c.body.astype(F), HIDE, 1, crease=1.0, shade=0)
# ---- the pockets: seven, each with an end of its own; the hem follows them
n = 7; top = .372; wid = lambda y: np.interp(y, c.lr, c.wr).astype(F); q = X / c.W * n + n / 2; i = np.clip(np.floor(q).astype(int), 0, n - 1); f = q - np.floor(q); half = np.abs(f - .5) * 2; low = (L - np.array([.040, .012, .034, .006, .030, .010, .046]))[i]; cell = c.W / n
round_ = low - .030 * (1 - np.sqrt(np.clip(1 - np.clip((half - .15) / .85, 0, 1) ** 2, 0, 1))); split = st((half - 1) * cell / 2 + .0075 * st(Y, low - .085, low - .02), -.0004, .0004) * (Y > low - .080)
c.mask = c.body & (Y < round_) & (split < .5) & (Y < L - .003); c.edge_()
# tools first: they stand in the pockets
def at(k, y): return ((k + .5) / n - .5) * float(c.w(y))
def tool(k, lean, fn): x = at(k, top); fn(lambda P: np.stack([x + np.asarray(P, float)[:, 0] + lean * (top - np.asarray(P, float)[:, 1]), np.asarray(P, float)[:, 1]], 1))
def wood(P): c.metal(c.shape(P), ramp(WOOD, .5 + .35 * c.noise(.004, 41, .06) + .25 * c.fbm(.04, 42)), .0060, .2, .8, .55, 0)
def steel(P, met=.75, cols=STEEL, k=.5): m = c.shape(P); c.metal(m, ramp(cols, k + .35 * c.fbm(.02, 43) + .15 * c.noise(.05, 44, .003)), .0045, .5, .8, .40, met); return m
def box(x, y0, y1, w0, w1): return [(x - w0 / 2, y0), (x + w0 / 2, y0), (x + w1 / 2, y1), (x - w1 / 2, y1)]
def hammer(T): wood(T(box(0, .300, .40, .013, .016))); steel(T([(-.030, .276), (.012, .273), (.027, .280), (.034, .291), (.027, .300), (.012, .303), (-.030, .304)]), .85, COPPER, .55); c.cord(c.stroke((T([(-.022, .275), (-.022, .304)]), .0024)), COPPER[0], .4, .0010)
def tongs(T):
    for s in (1, -1): steel(T(np.concatenate([curve([(s * .003, .322), (s * .017, .335), (s * .012, .41)], 24) + (.0032, 0), curve([(s * .012, .41), (s * .017, .335), (s * .003, .322)], 24) - (.0032, 0)])))
    for s in (1, -1): steel(T([(s * .001, .322), (s * .011, .306), (s * .009, .290), (s * .002, .277), (s * .004, .300)]))
    c.metal(c.disc(*T([(0, .322)])[0], .0060), COPPER[2], .004, .2, .8, .3, .8)
def chisels(T):
    for x, y, w in ((-.019, .306, .011), (.000, .290, .009), (.018, .312, .012)): wood(T(box(x, y + .018, .40, w, w * 1.15))); steel(T(box(x, y, y + .020, w * .95, w * .75)), .85, COPPER, .5)
def awls(T):
    for x, y in ((-.013, .318), (.013, .304)): p = T([(x, y)])[0]; wood(T(box(x, y, .40, .011, .012))); m = c.disc(p[0], p[1], .0110, .0125); c.metal(m, ramp(WOOD, .62 + .3 * c.fbm(.02, 47)), .0080, .1, .8, .5, 0); c.cord(c.stroke((T([(x - .006, y + .016), (x + .006, y + .016)]), .0034)), COPPER[2], .8, .0012)
def shears(T):
    for s in (1, -1): o = c.disc(*T([(s * .0135, .305)])[0], .0145, .0190, s * .35); c.metal(np.clip(o - c.disc(*T([(s * .0135, .305)])[0], .0085, .0125, s * .35), 0, 1), ramp(STEEL, .55 + .4 * c.fbm(.02, 48)), .0040, .4, .8, .4, .75); steel(T([(s * .010, .322), (s * .002, .325), (-s * .004, .41), (s * .006, .41)]))
tool(0, .10, awls); tool(1, .05, hammer); tool(5, -.05, tongs); tool(6, -.14, chisels)
panel = c.mask & (Y > top + .004 * np.sin(q * np.pi) ** 2)
for k in range(n):
    m = (panel & (i == k) & (half * cell / 2 < cell / 2 - .0012)).astype(F); d = leather(nd.gaussian_filter(m, .7), DARK if k % 2 else PALE if k in (2, 4) else HIDE, 10 + k, .0036, .5, .75); belly = (1 - half ** 2) * np.sin(np.clip((Y - top) / (low - top), 0, 1) * np.pi) ** .6 * m
    c.h += .0050 * belly; c.sh *= 1 + .16 * belly - .20 * half ** 4 * m; stitches(m, .0062, d)
bind = c.mask & (Y > top - .003) & (Y < top + .017); c.patch(bind.astype(F), BLUE, .0024, 0, .0014, None, shade=.4); c.stitch(bind.astype(F), THREAD, .0050, None, .0066, .0017)
for k in range(1, n): rivet((k / n - .5) * float(c.w(top + .007)), top + .007, .0062); rivet((k / n - .5) * float(c.w(L - .100)), L - .100, .0050)
# ---- the strap that ties the roll, its buckle
ys = .462 + .010 * np.cos(X * 7); s_ = (np.abs(Y - ys) < .0120) & c.body; d = leather(nd.gaussian_filter(s_.astype(F), .7), DARK, 30, .0032, .4, .85); stitches(s_, .0034, d)
for x in np.arange(.052, .130, .017): c.put(c.disc(x, .4715, .0024), (.03, .015, .01), .5, 0, 0, .9)
bx, by = -.004, .472; o = c.shape([(bx - .024, by - .021), (bx + .024, by - .021), (bx + .024, by + .021), (bx - .024, by + .021)]); h_ = c.shape([(bx - .0155, by - .0130), (bx + .0155, by - .0130), (bx + .0155, by + .0130), (bx - .0155, by + .0130)]); c.metal(np.clip(o - h_, 0, 1), ramp(COPPER, .60 + .5 * c.fbm(.02, 50)), .0050, .5, .9, .32, .85); c.metal(c.shape([(bx - .020, by - .0024), (bx + .022, by - .0018), (bx + .022, by + .0018), (bx - .020, by + .0024)]), COPPER[2], .0040, .3, .7, .32, .85)
sl = c.shape([(bx + .036, by - .017), (bx + .046, by - .017), (bx + .046, by + .017), (bx + .036, by + .017)]); leather(sl, HIDE, 33, .0040, .2)
# ---- a yoke of darker hide over the shoulders, scalloped
yo = c.body & (Y < .088 + .024 * (np.abs(np.cos(X / .072 * np.pi)) ** .7 - .5) + .10 * np.clip(np.abs(X) - .06, 0, 1)); d = leather(nd.gaussian_filter(yo.astype(F), .7), DARK, 40, .0026, .8, .8); stitches(yo, .0060, d, .0105)
# ---- the leaf: a copper beech's, hammered, on a dark hide of its own shape
def leaf(cx, cy, a, l, w):
    x, y = (X - cx) * np.cos(a) + (Y - cy) * np.sin(a), -(X - cx) * np.sin(a) + (Y - cy) * np.cos(a); t = .5 - y / l; x = x - .10 * w * np.sin(t * np.pi * 1.1); env = np.where((t > 0) & (t < 1), np.clip(np.sin(np.pi * np.clip(t, 0, 1) ** .82), 0, 1) ** .74 * (1 - .20 * t), 0) * w / 2      # t: 0 at the stalk, 1 at the tip
    s = t - np.abs(x) / l * .95; m = 9; z = s * m * 1.12; wave = .5 - .5 * np.cos(2 * np.pi * z); edge = env * (1 - .085 * np.clip(1 - wave, 0, 1) ** 2 * (t > .06)); r = np.abs(x) - edge; return st(r * PX, .7, -.7) * (env > 0), x, t, z, edge
lx, ly, la, ll, lw = .004, .226, -.20, .226, .168; m, x, t, z, edge = leaf(lx, ly, la, ll, lw); back = nd.gaussian_filter((nd.distance_transform_edt(m < .5) / PX < .0115).astype(F), 1.0)
base = np.array([lx, ly]) + np.array([-np.sin(la) * ll * .48, np.cos(la) * ll * .48]); stalk = curve([base - (.0, .012), base + (.006, .008), base + (.022, .020)], 30); S = c.stroke((stalk, np.linspace(.0070, .0095, len(stalk)))); back = np.maximum(back, nd.gaussian_filter((nd.distance_transform_edt(S < .5) / PX < .0085).astype(F), 1.0)); d = leather(back, DARK, 50, .0030, .2, .9); stitches(back, .0048, d)
rib, vein = st(np.abs(x) - (.0034 - .0022 * t), .0008, -.0008), st(np.abs(z - np.round(z)) / (9 * 1.12) * ll, .0021, .0007) * st(np.abs(x) / np.maximum(edge, 1e-4), .97, .80); bulge = np.abs(np.sin(np.pi * z)) ** .7; g2 = np.random.default_rng(9); pts = np.stack([g2.uniform(-.13, .13, 900), g2.uniform(-.14, .14, 900)], 1); D = np.stack([X[m > .5] - lx, Y[m > .5] - ly], 1); from scipy.spatial import cKDTree
dist, idx = cKDTree(pts).query(D); dent = np.zeros(X.shape, F); dent[m > .5] = np.clip(1 - (dist / .0062) ** 2, 0, 1); flat = np.zeros(X.shape, F); flat[m > .5] = g2.random(900)[idx]; ribs = np.maximum(rib, vein * .8)
green = st(c.fbm(.018, 52, 4) + .9 * (1 - bulge) * .5 + .4 * st(edge - np.abs(x), .010, .0), .18, .80); tone = .54 + .22 * (bulge - .5) + .10 * (flat - .5) + .30 * ribs + .20 * c.fbm(.05, 53) - .16 * (x > 0); col = mix(ramp(COPPER, tone), rgb((.16, .34, .28)) * (.8 + .4 * c.fbm(.01, 54))[..., None], (.62 * green * (1 - ribs))[..., None])
c.metal(m, col, .0042, .2, .85, .30, .85, tone=.84 + .22 * bulge + .04 * flat); c.h += m * (.0030 * bulge + .0034 * ribs - .0010 * dent); c.sh *= 1 - .30 * m * (1 - bulge) ** 3 * (1 - ribs); c.met *= 1 - .6 * green * m; c.rough += .3 * green * m; c.metal(S, ramp(COPPER, .50 + .3 * c.fbm(.02, 55)), .0040, .3, .7, .32, .85)
# ---- bound in blue wool at the collar and down the sides, riveted at the corners
e = np.where(Y < L - .085, c.side, 9).astype(F); b = st(e, .0205, .0200) * c.mask * (Y < L - .082); c.patch(b, BLUE, .0026, 1, .0024, None, shade=.7, lumps=.2); c.stitch(b, THREAD, .0042, None, .0070, .0018); c.dye(st(np.abs(e - .0165), .0016, .0010) * c.mask * (Y < L - .082), (.62, .34, .20), .7)
for s in (1, -1): rivet(s * (float(c.w(.040)) / 2 - .026), .034, .0085); rivet(s * (float(c.w(.36)) / 2 - .010), .392, .0070)
c.wear(.34, .05, .25); D_ = os.path.join(ME, "..", "copperwarden_n_f"); c.finish(os.path.join(D_, "tex_src", "cloak"), os.path.join(D_, "work"), relief=.9); print("CLOAK copperwarden ok")
