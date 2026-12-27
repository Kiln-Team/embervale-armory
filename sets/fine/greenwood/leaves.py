"""Leaves drawn as shapes, not as flat pictures: each has lobes, a quilted face between its side veins, a fine net of small veins, a curl, its own age (green, turning, dry), bites and spots; laid in rows
from the hem up on any piece of cloth whose size in metres is known, each throwing a shadow on those under it. Also the stag's head: carved on the cloak, branded into the coat's front panel."""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")); import gear_paths  # noqa: E402
import math, sys
import numpy as np
sys.path.insert(0, (gear_paths.WORK + "/py")); from scipy import ndimage as nd; from scipy.spatial import cKDTree  # noqa
st = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
LH, LW = 420, 320                                            # one leaf's own picture: stem at the top, tip at the bottom; 1 = its length
ly, lx = np.mgrid[0:LH, 0:LW].astype(np.float32); lt, ls = (ly + .5) / LH * 1.04 - .02, ((lx + .5) / LW - .5) * LW / LH * 1.04
def fbm(rng, shape, cell, n=4): return sum(nd.zoom(rng.random((int(shape[0] / cell * 2 ** i) + 3, int(shape[1] / cell * 2 ** i) + 3)).astype(np.float32), (cell / 2 ** i,) * 2, order=1)[:shape[0], :shape[1]] / 2 ** i for i in range(n)) / sum(.5 ** i for i in range(n))
def pad(a, shape): return np.pad(a, [(0, max(0, s - q)) for s, q in zip(shape, a.shape)], mode="edge")[:shape[0], :shape[1]]
def make_leaf(rng):
    from PIL import Image, ImageDraw
    n = int(rng.integers(4, 6)); wide = rng.uniform(.30, .37); tips = np.linspace(.30, .84, n) + rng.uniform(-.015, .015, n); env = lambda t: wide * math.sin(math.pi * min(max(t, 0), 1) ** .82) ** .75; outline, veins = [], []
    for sg in (1, -1):
        pts = [(0, .02), (sg * .012, .06), (sg * env(.12) * .62, .12)]
        for k, t in enumerate(tips):
            t = t + rng.uniform(-.015, .015); w = env(t) * rng.uniform(.92, 1.06); a = pts[-1]; tip = (sg * w, t + .035); q = (sg * w * .98, t - .055)
            pts += [((1 - s) ** 2 * a[0] + 2 * s * (1 - s) * q[0] + s * s * tip[0], (1 - s) ** 2 * a[1] + 2 * s * (1 - s) * q[1] + s * s * tip[1]) for s in np.linspace(.15, 1, 8)]; veins.append(((0, t - .17 - .04 * (1 - t)), (sg * w * .96, t + .025)))
            nx = (tips[k + 1] if k + 1 < n else .93); w2 = env((t + nx) / 2) * rng.uniform(.60, .70); pts.append((sg * w2, t + .042 + .012 * rng.random()))
        pts += [(sg * .030, .955), (0, 1.0)]; outline += pts if sg > 0 else pts[::-1]
    im = Image.new("L", (LW * 3, LH * 3), 0); ImageDraw.Draw(im).polygon([((x / 1.04 / LW * LH + .5) * LW * 3, (y + .02) / 1.04 * LH * 3) for x, y in outline], fill=255); mask = np.asarray(im.resize((LW, LH), Image.BOX), np.float32) / 255; ed = nd.distance_transform_edt(mask > .5) / LH
    bend = rng.uniform(-.05, .05); mid = np.abs(ls - bend * np.sin(lt * 3)) ; side = np.full_like(ls, 9)
    for (ax, ay), (bx, by) in veins:
        dx, dy = bx - ax, by - ay; s = np.clip(((ls - ax) * dx + (lt - ay) * dy) / (dx * dx + dy * dy), 0, 1); bow = .018 * np.sin(np.pi * s); side = np.minimum(side, np.hypot(ls - ax - s * dx, lt - ay - s * dy + bow) / (1.0 - .55 * s))
    p = rng.random((520, 2)) * [1.04, LW / LH * 1.04] - [.02, LW / LH * .52]; d = cKDTree(p).query(np.stack([lt.ravel(), ls.ravel()], 1), k=2)[0]; net = st(.0045 - (d[:, 1] - d[:, 0]).reshape(LH, LW), 0, .0035).astype(np.float32)
    v1 = np.exp(-(mid / (.0085 * (1.25 - .9 * lt))) ** 2); v2 = np.exp(-(side / .0050) ** 2); quilt = np.minimum(np.minimum(side, mid * 1.4) / .045, 1) ** .7; cup = rng.uniform(-.10, .16); warp = nd.gaussian_filter(rng.standard_normal((LH, LW)).astype(np.float32), 34); warp /= np.abs(warp).max()
    h = .020 * quilt + cup * (ls / wide) ** 2 * .35 + .035 * warp * st(mid, 0, .2) + .05 * rng.uniform(-.3, 1) * lt ** 2 - .010 * v1 - .007 * v2 - .0022 * net + .012 * st(ed, .012, 0) * rng.uniform(-1, 1)
    bite = np.zeros_like(mask)
    if rng.random() < .16:
        for _ in range(int(rng.integers(1, 4))): cy, cx, r = rng.uniform(.3, .85), rng.uniform(-.2, .2), rng.uniform(.010, .026); bite = np.maximum(bite, (np.hypot(ls - cx, (lt - cy) * rng.uniform(.7, 1.3)) + .010 * warp < r) & (mid > .025))
    return dict(mask=mask * (1 - bite), h=h.astype(np.float32), v1=v1, v2=v2, net=net, ed=np.minimum(ed, nd.distance_transform_edt(bite < .5) / LH), q=quilt, rough=pad(fbm(rng, (LH, LW), 60), (LH, LW)), rim=st(nd.gaussian_filter(bite.astype(np.float32), 5), .02, .3))
GREEN = np.array([(.235, .325, .135), (.265, .350, .160), (.205, .290, .125), (.300, .365, .165), (.225, .315, .165), (.330, .375, .150)]); TURN = np.array([(.42, .38, .15), (.40, .33, .13), (.46, .36, .15)]); DRY = np.array([(.40, .245, .115), (.35, .215, .115), (.46, .30, .145), (.30, .19, .11)])
class Cloth:
    """a picture whose rows and columns are known in metres: X[y, x], Y[y, x]"""
    def __init__(s, wide, long, shape, seed=1, Y=None):
        s.H, s.W = shape; s.v = (np.arange(s.H) + .5) / s.H; s.wide, s.long = np.interp(s.v, *wide), np.interp(s.v, *long); s.len = float(long[1][-1]); s.rng = np.random.default_rng(seed); s.Y = np.repeat(s.long[:, None], s.W, 1).astype(np.float32); s.X = (((np.arange(s.W) + .5) / s.W - .5)[None] * s.wide[:, None]).astype(np.float32)
        s.dev, s.slack = np.zeros(s.W), 0
        if Y is not None: s.Y = nd.zoom(Y, (s.H / Y.shape[0], s.W / Y.shape[1]), order=1, grid_mode=True, mode="nearest").astype(np.float32); s.dev = s.Y[-1] - s.len; s.slack = float(np.abs(s.dev).max())      # a hem that is not level: every column its own depth
        s.lib = [make_leaf(s.rng) for _ in range(26)]; n = fbm(s.rng, shape, 24, 3); n = pad(n, shape); m = fbm(s.rng, shape, 150, 3); m = pad(m, shape); s.col = np.array([.085, .095, .040], np.float32) * (.5 + 1.0 * n[..., None]) + np.array([.05, .06, .01], np.float32) * m[..., None]; s.h = n * .0015; s.ao = np.full(shape, .85, np.float32); s.rough = np.full(shape, .95, np.float32); s.alpha = np.zeros(shape, np.float32); s.leafy = np.zeros(shape, np.float32)
        s.px = np.stack([s.wide / s.W, np.maximum(np.gradient(s.long), s.len / s.H * .5)], 1)      # metres a pixel, across and down, by row
    def leaf(s, x, y, size, turn, age, light=1.0, level=0.0):
        """age 0 green, 1 turning, 2 dry; x, y: the stem in metres"""
        rng = s.rng; L = s.lib[int(rng.integers(len(s.lib)))]; flip = rng.choice((-1, 1)); c, q = math.cos(turn), math.sin(turn); r = size * 1.05; r0, r1 = np.searchsorted(s.long, [y - size * .25 - s.slack, y + r + s.slack]); r0, r1 = max(r0 - 12, 0), min(r1 + 14, s.H)
        if r1 - r0 < 4: return
        w = s.wide[(r0 + r1) // 2]; c0, c1 = int(((x - r * .75) / w + .5) * s.W) - 14, int(((x + r * .75) / w + .5) * s.W) + 14; c0, c1 = max(c0, 0), min(c1, s.W)
        if c1 - c0 < 4: return
        sl = np.s_[r0:r1, c0:c1]; X, Y = s.X[sl] - x, s.Y[sl] - y; a, b = (X * c + Y * q) / size * flip, (-X * q + Y * c) / size; at = [(b + .02) / 1.04 * LH - .5, (a / 1.04 / LW * LH + .5) * LW - .5]; g = lambda k, o=1: nd.map_coordinates(L[k], at, order=o, mode="constant" if k == "mask" else "nearest"); m = g("mask"); on = m > .5
        if not on.any(): return
        px = float(s.px[(r0 + r1) // 2].mean()); wide_, tight = (nd.gaussian_filter(np.roll(m, (int(o / px), 0), (0, 1)), k / px) for o, k in ((.0055, .0055), (.0015, .0016))); s.ao[sl] = s.ao[sl] * (1 - .55 * wide_) * (1 - .38 * tight)
        ed, v1, v2, net, qu, no, rim = (g(k) for k in ("ed", "v1", "v2", "net", "q", "rough", "rim")); lt_ = np.clip(b, 0, 1)
        g0, t0, d0 = GREEN[rng.integers(6)], TURN[rng.integers(3)], DRY[rng.integers(4)]; k = rng.uniform(.84, 1.16) * light; far = np.clip(1 - ed / .13, 0, 1); grow = far * .7 + no * .8 + .25 * lt_ - .25 * qu * 0
        base = np.broadcast_to(np.array(g0, np.float32), m.shape + (3,)); lv = lambda a_, b_, t: a_ * (1 - t[..., None]) + np.array(b_, np.float32) * t[..., None]
        base = lv(base, t0, st(grow, 1.15 - .62 * min(age, 1), 1.55 - .60 * min(age, 1)) * .9); base = lv(base, d0, st(grow, 1.42 - .62 * age, 1.75 - .60 * age)); base = lv(base, d0 * .55, st(ed, .010, .002) * .75 * st(no, .30, .55) * st(age, -.1, .6)); base = lv(base, (.16, .10, .055), rim * .9)
        spot = st(no * qu, .66, .76); base = base * (1 - .30 * spot[..., None] * (age > .3)); base = base * ((.80 + .26 * qu) * (.90 + .22 * no) * (.80 + .26 * lt_))[..., None] * k
        pale = np.clip(base * 1.30 + np.array([.060, .060, .015]), 0, 1); base = lv(base, 0, .30 * np.maximum(st(np.abs(v1 - .35), .30, .0), .8 * v2)); base = base * (1 - .16 * net[..., None]); base = base * (1 - .75 * (v1 > .55)[..., None] * v1[..., None]) + pale * (.75 * (v1 > .55) * v1)[..., None]
        s.col[sl] = np.where(on[..., None], base, s.col[sl]); s.h[sl] = np.where(on, g("h") * size + level, s.h[sl]); s.ao[sl] = np.where(on, .72 + .28 * st(lt_, .15, .75), s.ao[sl]); s.rough[sl] = np.where(on, .66 + .14 * no - .10 * v1 + .10 * (age > 1), s.rough[sl]); s.leafy[sl] = np.where(on, 1, s.leafy[sl]); s.alpha[sl] = np.maximum(s.alpha[sl], m)
    def rows(s, size0, size1, step, age, bottom=0.0, top=-.05, light=lambda x, y: 1.0, skip=None, near=.50, wild=.42):
        """rows from the hem up; age(x, y) -> how dry; the ground ends a leaf above the hem"""
        s.alpha = np.maximum(s.alpha, (s.Y < s.len + s.dev[None] - bottom - size1 * .80).astype(np.float32)); y = s.len - bottom - size1 * 1.02; r = 0
        while y > top:
            z = size0 + (size1 - size0) * np.clip(y / s.len, 0, 1); w = np.interp(y, s.long, s.wide); n = int(w / (z * near)) + 2
            for i in s.rng.permutation(n):
                x = ((i + .5 * (r % 2) + s.rng.uniform(-.18, .18)) / (n - 1.5) - .5 + .02) * w; yy = y + np.interp(x / w + .5, (np.arange(s.W) + .5) / s.W, s.dev) * np.clip(y / s.len, 0, 1) ** 2 + s.rng.uniform(-.10, .06 if r else 0) * z
                if skip and skip(x, yy): continue
                s.leaf(x, yy, z * s.rng.uniform(.88, 1.14) if r else z * s.rng.uniform(.86, 1.0), s.rng.normal(0, .17) - x / max(w, .1) * .15, float(np.clip(age(x, yy) + s.rng.normal(0, wild), 0, 2)), light(x, yy))
            y -= z * step; r += 1
    def lay(s, m, col, h, rough, shadow=.008):
        """something solid on top"""
        px = float(s.px.mean()); sh = nd.gaussian_filter(np.roll(m, int(shadow * .8 / px), 0), shadow / px); s.ao = s.ao * (1 - .70 * sh); t = nd.gaussian_filter(m, .0016 / px); s.ao = s.ao * (1 - .4 * t); k = m[..., None]; s.col = s.col * (1 - k) + col * k; s.ao = np.where(m > .5, 1, s.ao); s.h = np.where(m > .5, h, s.h); s.rough = np.where(m > .5, rough, s.rough); s.leafy = s.leafy * (1 - m)
    def out(s):
        q = s.alpha > .5; e = max(int(.0028 / float(s.px.mean())), 1); yy, xx = np.mgrid[-e:e + 1, -e:e + 1]; k = nd.binary_opening(np.pad(q, ((e, e), (0, 0)), mode="edge"), yy ** 2 + xx ** 2 <= e * e)[e:-e]; n, m = nd.label(k); s.alpha = np.where((n == n[0, s.W // 2]) & k, s.alpha, 0)      # no threads, no loose crumbs at the hem
        gx, gy = np.gradient(s.h, axis=1) / s.px[:, :1], np.gradient(s.h, axis=0) / s.px[:, 1:]; gx, gy = np.clip(gx, -1.3, 1.3), np.clip(gy, -1.3, 1.3); L = np.sqrt(gx ** 2 + gy ** 2 + 1); ao = np.clip(s.ao, .12, 1); return np.clip(s.col, 0, 1) * (ao ** .55)[..., None], np.dstack([-gx / L, gy / L, 1 / L]), np.clip(s.rough, .05, 1), s.alpha      # the second part of the normal: up the picture
# ---- the stag's head, in units of its own: the brow at 0, 0, the muzzle down (+y), 1 = the length of the face
def limb(X, Y, pts, radii):
    """a round branch: its height above the ground, and the distance along it"""
    h = np.zeros_like(X); along = np.zeros_like(X); run = 0
    p = np.array(pts, float); t = np.linspace(0, 1, len(p)); q = np.linspace(0, 1, 26); from scipy.interpolate import PchipInterpolator as F; p = np.stack([F(t, p[:, i])(q) for i in (0, 1)], 1); r = np.interp(q, t, radii)
    for a, b, ra, rb in zip(p[:-1], p[1:], r[:-1], r[1:]):
        d = b - a; n = max(d @ d, 1e-9); s = np.clip(((X - a[0]) * d[0] + (Y - a[1]) * d[1]) / n, 0, 1); rr = ra + (rb - ra) * s; e = np.hypot(X - a[0] - s * d[0], Y - a[1] - s * d[1]); z = np.sqrt(np.clip(rr ** 2 - e ** 2, 0, None)); along = np.where(z > h, run + s * math.sqrt(n), along); h = np.maximum(h, z); run += math.sqrt(n)
    return h, along
def stag(X, Y):
    """-> height, kind (0 none, 1 face, 2 antler, 3 ear), distance along an antler"""
    A = np.abs(X); H, K, al = np.zeros_like(X), np.zeros_like(X), np.zeros_like(X); sm = lambda a, b, k=.03: np.where((a > 0) | (b > 0), k * np.logaddexp(a / k, b / k), 0) * ((a > 0) | (b > 0))
    for pts, r in ((((.10, -.10), (.26, -.34), (.50, -.52), (.72, -.78), (.74, -1.08), (.60, -1.34)), (.062, .054, .048, .042, .030, .008)), (((.17, -.24), (.20, -.42), (.12, -.62)), (.040, .030, .007)), (((.46, -.49), (.44, -.72), (.32, -.94)), (.040, .030, .007)), (((.68, -.72), (.88, -.88), (.98, -1.12)), (.036, .026, .007)), (((.74, -.98), (.86, -1.14), (.88, -1.34)), (.028, .020, .006)), (((.30, -.38), (.44, -.36), (.56, -.24)), (.032, .022, .006))):
        h, a = limb(A, Y, pts, r); al = np.where(h > H, a, al); H = np.maximum(H, h * .9); K = np.where(h > 0, 2, K)
    c, s = math.cos(1.02), math.sin(1.02); ex, ey = (A - .16) * s - (Y - .02) * c * -.35, (Y - .02) + (A - .16) * .22; t = np.clip((A - .14) / .34, 0, 1); w = .085 * np.clip(np.sin(np.pi * t ** .75), 0, 1) ** .8; e = np.abs(Y - .02 + (A - .14) * .20); ear = np.where((A > .14) & (A < .48) & (e < w), .05 * (1 - .75 * np.exp(-(e / np.maximum(w * .5, 1e-3)) ** 2)) + .01, 0); K = np.where((ear > 0) & (ear > H), 3, K); H = np.maximum(H, ear)
    from scipy.interpolate import PchipInterpolator as F
    Y, A = Y * np.where(Y > 0, 1.20, 1), A / 1.14      # the face a little shorter and broader than drawn
    half = F((-.17, -.15, -.10, 0, .10, .20, .30, .45, .62, .76, .84, .90, .945, .965), (0, .06, .115, .160, .180, .178, .152, .122, .102, .098, .106, .098, .060, 0))(np.clip(Y, -.17, .965)); rise = F((-.17, -.10, .02, .2, .5, .8, .9, .965), (.02, .10, .150, .150, .125, .130, .115, .02))(np.clip(Y, -.17, .965)); in_ = (A < half) & (Y > -.17) & (Y < .965); q = np.clip(A / np.maximum(half, 1e-3), 0, 1); face = np.where(in_, rise * (1 - q ** 2.6) ** .55, 0)
    g = lambda cx, cy, rx, ry, rot=0: np.exp(-(((A - cx) * math.cos(rot) + (Y - cy) * math.sin(rot)) / rx) ** 2 - ((-(A - cx) * math.sin(rot) + (Y - cy) * math.cos(rot)) / ry) ** 2)
    face = np.where(in_, face + .035 * g(.108, .125, .060, .026, -.35) - .085 * g(.118, .195, .036, .017, -.35) + .018 * g(.105, .245, .05, .02, -.35) + .020 * np.exp(-(A / .040) ** 2) * st(Y, .10, .3) * st(Y, .82, .7) - .022 * np.exp(-((A - .066) / .016) ** 2) * st(Y, .30, .42) * st(Y, .76, .66) - .050 * g(.050, .862, .013, .024, .5) - .030 * np.exp(-(A / .006) ** 2) * st(Y, .875, .89) - .012 * np.exp(-((Y - .905 - A * .25) / .006) ** 2) - .012 * np.exp(-((np.hypot(A, (Y - .02) * 1.0) - .070) / .006) ** 2) * (Y > -.1) - .012 * np.exp(-((np.hypot(A, Y - .02) - .035) / .006) ** 2), 0)
    on = in_; H = np.where(on, np.maximum(face, .015) + .03, H); K = np.where(on, 1, K); return H.astype(np.float32), K, al
