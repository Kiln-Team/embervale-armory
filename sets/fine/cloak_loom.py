"""The loom for cloaks with a design of their own (cloak_designs.py). A cloak is painted flat, in metres, as it hangs: x from the middle, y down from the collar;
the finished picture is then laid into the cloth's own uv (the cloth's shape is read from <set>/cloak/cloth.json and never changed).
Layers keep apart what they are made of: col = dye, sh = light and dark of the threads, h = height in metres, met, rough, mask = where there is cloth."""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); import gear_paths  # noqa: E402
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, (gear_paths.WORK + "/py"))
from scipy import ndimage as nd
from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__)); SETS = os.path.join(HERE, "..")
PX = 1800                                                            # pixels a metre
F = np.float32


def st(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def rgb(c): return np.asarray(c, F)
def mix(a, b, t): return a * (1 - t) + b * t


def ramp(cols, t):
    """0..1 -> a colour between the given ones"""
    cols = np.asarray(cols, F); t = np.nan_to_num(np.clip(t, 0, 1)) * (len(cols) - 1); i = np.minimum(t.astype(int), len(cols) - 2); f = (t - i)[..., None].astype(F); return cols[i] * (1 - f) + cols[i + 1] * f


def curve(P, n=60):
    """a smooth line through the points (Catmull-Rom)"""
    P = np.asarray(P, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); out = []; k = max(n // (len(P) - 1), 3)
    for i in range(1, len(Q) - 2):
        t = np.linspace(0, 1, k, endpoint=i == len(Q) - 3)[:, None]; a, b, c, d = Q[i - 1:i + 3]; out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    return np.vstack(out)


class Loom:
    def __init__(self, name, seed=1, corner=.055):
        self.name, self.seed = name, seed
        m = json.load(open(os.path.join(SETS, name, "cloak", "cloth.json")))["meshes"][0]; R = np.array([[p["x"], p["y"], p["z"]] for p in m["renderPositions"]]); uv = np.array([[p["x"], p["y"]] for p in m["renderUvs"]])
        nc = int((np.abs(uv[:, 1] - uv[0, 1]) < 1e-3).sum()); G = R.reshape(-1, nc, 3); self.vr = uv.reshape(-1, nc, 2)[:, 0, 1]; self.wr = np.linalg.norm(np.diff(G, axis=1), axis=2).sum(1)
        self.lr = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(G[:, nc // 2], axis=0), axis=1))]); self.L = float(self.lr[-1]); self.w = lambda y: np.interp(y, self.lr, self.wr)
        self.pad = 12; self.nx = int(self.wr.max() * PX) + 2 * self.pad; self.ny = int(self.L * PX) + 2 * self.pad
        yy, xx = np.mgrid[0:self.ny, 0:self.nx].astype(F); self.X = (xx - (self.nx - 1) / 2) / PX; self.Y = (yy - self.pad) / PX; self.W = np.interp(self.Y[:, 0], self.lr, self.wr).astype(F)[:, None]
        body = (np.abs(self.X) < self.W / 2) & (self.Y >= 0); r = corner * PX; big = np.pad(body, ((4, 0), (0, 0))); core = nd.distance_transform_edt(big)[4:] > r; core |= body & (self.Y > .25) & (np.abs(self.X) < self.W / 2 - corner); round_ = nd.distance_transform_edt(~core) < r
        self.body = np.where(self.Y < .25, round_ & body, body)       # the collar's two corners are round
        self.mask = self.body & (self.Y < self.L - .004); self.edge_()
        z = (self.ny, self.nx); self.col = np.zeros(z + (3,), F); self.sh = np.ones(z, F); self.h = np.zeros(z, F); self.met = np.zeros(z, F); self.rough = np.full(z, .88, F)

    # ---------------------------------------------------------------- measures
    def edge_(self):
        """distance from the cloth's edge in metres, again after a hem was cut (the canvas below the hem counts as outside)"""
        self.edge = (nd.distance_transform_edt(np.pad(self.mask, 2))[2:-2, 2:-2] / PX).astype(F); self.side = (nd.distance_transform_edt(np.pad(self.body, ((2, 0), (2, 2))))[2:, 2:-2] / PX).astype(F); return self.edge
    def noise(self, size, seed=0, sy=None):
        """soft noise, -1..1 or so; size = metres of one lump, sy = its height if other"""
        g = np.random.default_rng(self.seed * 1000 + seed); a, b = max(int(self.ny / PX / (sy or size)) + 3, 3), max(int(self.nx / PX / size) + 3, 3); return (np.asarray(Image.fromarray(g.random((a, b)).astype(F)).resize((self.nx, self.ny), Image.BICUBIC)) - .5) * 2
    def fbm(self, size, seed=0, n=4, sy=None): return sum(self.noise(size / 2 ** i, seed + i * 7, sy and sy / 2 ** i) * .5 ** i for i in range(n)) / 1.6
    def px(self, P): P = np.asarray(P, float); return np.stack([P[..., 0] * PX + (self.nx - 1) / 2, P[..., 1] * PX + self.pad], -1)

    # ---------------------------------------------------------------- shapes -> a mask 0..1
    def shape(self, *polys):
        im = Image.new("L", (self.nx, self.ny), 0); d = ImageDraw.Draw(im); [d.polygon([tuple(q) for q in self.px(p)], fill=255) for p in polys]; return nd.gaussian_filter(np.asarray(im, F) / 255, .7)
    def stroke(self, *lines):
        """lines = (points, width or widths): round ends, any widths, in metres"""
        im = Image.new("L", (self.nx, self.ny), 0); d = ImageDraw.Draw(im)
        for P, w in lines:
            q = self.px(P); w = np.broadcast_to(np.asarray(w, float), (len(q),)) * PX / 2
            for i in range(len(q) - 1):
                t = q[i + 1] - q[i]; l = np.hypot(*t)
                if l < 1e-6: continue
                s = np.array([-t[1], t[0]]) / l; d.polygon([tuple(q[i] + s * w[i]), tuple(q[i + 1] + s * w[i + 1]), tuple(q[i + 1] - s * w[i + 1]), tuple(q[i] - s * w[i])], fill=255)
            for (x, y), r in zip(q, w): d.ellipse([x - r, y - r, x + r, y + r], fill=255)
        return nd.gaussian_filter(np.asarray(im, F) / 255, .7)
    def disc(self, x, y, r, r2=None, a=0): X, Y = self.X - x, self.Y - y; c, s = np.cos(a), np.sin(a); X, Y = X * c + Y * s, -X * s + Y * c; r2 = r2 or r; q = np.hypot(X / r, Y / r2); return st((q - 1) * min(r, r2) * PX, .8, -.8).astype(F)
    def ring(self, x, y, r, w): return st(np.abs(np.hypot(self.X - x, self.Y - y) - r) * PX, w * PX / 2 + .7, w * PX / 2 - .7).astype(F)
    def inside(self, m, far=.03):
        """distance from the shape's edge, inwards, metres"""
        ys, xs = np.flatnonzero((m > .5).any(1)), np.flatnonzero((m > .5).any(0)); out = np.zeros(m.shape, F)
        if len(ys): a, b, c, d = ys[0], ys[-1] + 1, xs[0], xs[-1] + 1; out[a:b, c:d] = nd.distance_transform_edt(np.pad(m[a:b, c:d] > .5, 1))[1:-1, 1:-1] / PX
        return out
    def orn(self, name, size, x=None, y=None, turn=0):
        """an ornament of the finishing pass, repeated: size = metres"""
        o = np.asarray(Image.open(os.path.join(HERE, "ornaments", name + ".png")).convert("L"), F) / 255; a, b = (self.X if x is None else x) / size, (self.Y if y is None else y) / size
        if turn: a, b = a * np.cos(turn) + b * np.sin(turn), -a * np.sin(turn) + b * np.cos(turn)
        return nd.map_coordinates(o, [np.mod(b, 1) * o.shape[0], np.abs(np.mod(a + .5, 1) - .5) * 2 * (o.shape[1] - 1)], order=1, mode="grid-wrap")

    # ---------------------------------------------------------------- cloth and thread
    def twill(self, p=.0028, turn=0, seed=0):
        """a woven surface: light 0..1 and height"""
        g = np.random.default_rng(self.seed + 50 + seed); a, b = self.X / p + 400, self.Y / p + 400
        if turn: a, b = (a - b) * .7071 + 600, (a + b) * .7071
        i, j = np.floor(a).astype(int), np.floor(b).astype(int); over = ((i + j) % 4) < 2; ta, tb = g.random(2048).astype(F)[i % 2048], g.random(2048).astype(F)[j % 2048]; h = np.where(over, np.abs(np.sin(np.pi * a)), np.abs(np.sin(np.pi * b))); return (.80 + .20 * h + .14 * (np.where(over, ta, tb) - .5)).astype(F), h.astype(F)
    def ground(self, dark, light, dark2=None, light2=None, p=.0024, lumps=1.0, folds=1.0):
        """the cloth: a twill, unevenly dyed, long soft folds, another tone at the hem if given"""
        t = .42 + .30 * self.fbm(.20, 1) * lumps + .10 * self.noise(.012, 3, .10) * lumps + .06 * self.noise(.10, 4, .008) + .16 * folds * np.sin(self.X / self.W * 38 + 2.2 * self.noise(.5, 5, .7)); g = st(self.Y / self.L + .10 * self.fbm(.2, 6), .25, .98)[..., None]
        a, b = (mix(rgb(x), rgb(y if y is not None else x), g) for x, y in ((dark, dark2), (light, light2))); self.col = mix(a, b, np.clip(t, 0, 1)[..., None]).astype(F); self.sh, w = self.twill(p); self.h = w * .00028; return self
    def put(self, m, col=None, sh=None, h=None, met=None, rough=None):
        """a new material inside the mask"""
        m = np.asarray(m, F)
        if col is not None: self.col = mix(self.col, np.broadcast_to(np.asarray(col, F), self.col.shape), m[..., None])
        for k, q in (("sh", sh), ("h", h), ("met", met), ("rough", rough)):
            if q is not None: setattr(self, k, mix(getattr(self, k), np.asarray(q, F), m).astype(F))
        return self
    def dye(self, m, col, power=1.0):
        """colour in the threads, the weave stays"""
        m = np.asarray(m, F) * power; self.col = mix(self.col, np.broadcast_to(np.asarray(col, F), self.col.shape), m[..., None]).astype(F); return self
    def shadow(self, m, r=.008, power=.6, down=.004, right=.002):
        s = nd.gaussian_filter(nd.shift(np.asarray(m, F), (down * PX, right * PX), order=0), r * PX / 2); self.sh = self.sh * (1 - power * np.clip(s * 1.3, 0, 1) * (1 - m)); return self
    def satin(self, m, col, ang=0.0, pitch=.0024, puff=.0016, sheen=.22, shade=.6, tone=None, gold=0.0, wear=.28):
        """filled with thread, side by side in the direction ang (radians, 0 = the threads lie across, or a field); padded in the middle; gold = how much of it is metal"""
        m = np.asarray(m, F); self.shadow(m, .007, shade); ang = np.asarray(ang, F); q = (self.Y * np.cos(ang) - self.X * np.sin(ang)) / pitch + 3000; r = (self.X * np.cos(ang) + self.Y * np.sin(ang)); g = np.random.default_rng(self.seed + 77).random(8192).astype(F); jag = g[np.floor(q).astype(int) % 8192]; line = np.abs(np.sin(np.pi * q)) ** .7
        run = g[(np.floor(q).astype(int) * 7 + np.floor(r / .022 + jag * 5).astype(int)) % 8192]; d = np.clip(self.inside(m) / max(puff * 3.2, .003), 0, 1); dome = np.sqrt(np.clip(1 - (1 - d) ** 2, 0, 1)); light = .5 + .5 * np.cos(2 * (ang - .9))       # threads shine by their direction
        s = (.66 + .34 * line) * (.86 + .16 * jag + .14 * run) * (.72 + .28 * dome) * (1 - sheen + 2 * sheen * light); s = s if tone is None else s * tone; worn = m * (1 - wear * st(.45 * self.fbm(.09, 91) + .75 * self.noise(.0035, 92, .012), .45, .95)); self.put(worn, col, s, self.h * .35 + puff * dome + .00035 * line, .62 * gold, .62 - .22 * gold); return self
    def cord(self, m, col, gold=.8, thick=.0016, twist=.0046, shade=.55):
        """a twisted cord laid along a line"""
        m = np.asarray(m, F); self.shadow(m, .005, shade, .002, .001); t = .5 + .5 * np.sin((self.X + self.Y) * 2 * np.pi / twist); d = np.clip(self.inside(m) / max(thick, .0008), 0, 1); dome = np.sqrt(np.clip(1 - (1 - d) ** 2, 0, 1)); self.put(m * (1 - .40 * st(.6 * self.fbm(.05, 95) + .6 * self.noise(.004, 96), .55, .95)), col, (.42 + .42 * t + .34 * dome), self.h * .3 + thick * (.4 + .6 * dome) + .0004 * t, .62 * gold, .60 - .22 * gold); return self
    def patch(self, m, col, p=.0024, turn=1, thick=.0014, seam=None, inset=.006, shade=.7, lumps=.30, hide=False, seed=0):
        """a piece of another cloth (or hide) sewn on: it lies on top, its edge is turned under, seam = colour of its stitches"""
        m = np.asarray(m, F); self.shadow(m, .012, shade, .005, .003); d = self.inside(m); lip = np.clip(d / .004, 0, 1); c = np.broadcast_to(np.asarray(col, F), self.col.shape); f = 1 + lumps * self.fbm(.11, 30 + seed) + .10 * self.noise(.010, 31 + seed, .08)
        if hide: g = self.fbm(.010, 33 + seed, 3); s, w = .88 + .16 * g, .5 + .7 * g
        else: s, w = self.twill(p, turn, seed + 3)
        self.put(m, c * f[..., None], s * (.70 + .30 * lip), self.h * .15 + thick * np.sqrt(np.clip(1 - (1 - lip) ** 2, 0, 1)) + .00026 * w, 0, .62 if hide else .85)
        if seam is not None: self.stitch(m, seam, inset, d)
        return self
    def stitch(self, m, col, inset=.006, d=None, long=.0085, w=.0020):
        """a running stitch inside the edge of a shape"""
        d = self.inside(m) if d is None else d; gy, gx = np.gradient(nd.gaussian_filter(d, 3)); ang = np.arctan2(gy, gx); t = np.where(np.abs(gx) > np.abs(gy), self.Y, self.X); on = st(np.abs(d - inset), w * .75, w * .35) * st(np.abs(np.mod(t / long, 1) - .5), .36, .28) * (m > .5); self.put(on, col, 1.0 + 0 * d, self.h + .0009, 0, .7); return self
    def metal(self, m, col, puff=.0022, dents=.3, shade=.6, rough=.34, met=.85, tone=None):
        """a plate or bead of metal"""
        m = np.asarray(m, F); self.shadow(m, .008, shade); d = np.clip(self.inside(m) / (puff * 1.8), 0, 1); dome = np.sqrt(np.clip(1 - (1 - d) ** 2, 0, 1)); n = self.fbm(.03, 97); s = (.62 + .42 * dome) * (1 + dents * .5 * n); self.put(m, col, s if tone is None else s * tone, self.h * .1 + puff * dome + .0006 * dents * n, met, rough + .15 * np.abs(n)); return self

    # ---------------------------------------------------------------- borders: they follow the cut, also along the hem
    def border(self, wide=.036, ground=.45, cords=((.0, .0032), (1.0, .0032)), colour=(.9, .7, .3), orn=None, size=None, orn_col=None, field=None, gold=.8, top=None, off=.003):
        """a band along the edge: ground = how dark, field = its own cloth colour, cords at these parts of its width, an ornament of thread between"""
        e = self.edge - off; band = st(e, wide + .0008, wide - .0008) * st(e, -.0008, .0008)
        if field is not None: self.patch(band * self.mask, field, thick=.0010, shade=.6, lumps=.15)
        elif ground: self.sh = self.sh * (1 - ground * band)
        if orn:
            gy, gx = np.gradient(nd.gaussian_filter(self.edge, 5)); side = np.abs(gx) > np.abs(gy); along = np.where(side, self.Y, self.X); L = size or wide * 2; o = np.asarray(Image.open(os.path.join(HERE, "ornaments", orn + ".png")).convert("L"), F) / 255; q = np.clip(e / wide, 0, 1); t = nd.map_coordinates(o, [np.mod(along / L, 1) * o.shape[0], np.abs(q - .5) * 2 * (o.shape[1] - 1)], order=1, mode="grid-wrap") * st(q, .10, .17) * st(q, .90, .83) * band; self.cord(st(t, .32, .58), orn_col or colour, gold, .0009, shade=.4)
        for a, w in cords: self.cord(st(np.abs(e - a * wide) * PX, w * PX / 2 + .7, w * PX / 2 - .7) * self.mask, colour, gold)
        return self

    # ---------------------------------------------------------------- hems
    def cut(self, low):
        """low = the lowest y as a field or a function of x (metres)"""
        y = low(self.X) if callable(low) else low; self.mask = self.body & (self.Y < y) & (self.Y < self.L - .004); self.edge_(); return self
    def fringe(self, y, col, long=.05, p=.0052, gold=0.0, knots=True, tip=.25):
        """a cloth that ends at y (field or number), threads in tassels hang from it"""
        y = np.broadcast_to(np.asarray(y, F), self.X.shape); n = int(self.nx / PX / p) + 4; g = np.random.default_rng(self.seed + 5); q = (self.X + self.nx / PX / 2) / p + .22 * np.sin(self.Y * 95 + np.floor((self.X + 1) / (p * 6)) * 1.7) * st(self.Y - y, 0, long); i = np.clip(np.floor(q).astype(int), 0, n - 1); L = long * (1 - tip * g.random(n))[i]; r = np.abs(q - np.floor(q) - .5) * 2; k = (self.Y - y) / L; on = (k >= 0) & (k < 1) & (r < .86 - .25 * np.clip(k, 0, 1)); m = on & self.body & (self.Y < self.L - .002)
        c = rgb(col) * (.72 + .40 * g.random(n))[i][..., None]; self.mask = (self.mask & (self.Y < y)) | m; self.put(m.astype(F), c, (1.05 - .45 * r ** 2) * (1 - .30 * np.exp(-np.maximum(k, 0) * 9)), .0022 * np.sqrt(np.clip(1 - r ** 2, 0, 1)), .55 * gold, .62)
        if knots: b = st(np.abs(self.Y - y + .001) * PX, .0038 * PX, .0022 * PX) * self.body; self.cord(b * (self.Y < self.L), col, gold, .0022)
        return self
    def ragged(self, y, deep=.05, seed=0, wide=.03):
        """a torn hem: tongues of cloth of all lengths, frayed threads"""
        x = self.X; a = self.noise(wide * 2.2, 60 + seed, 9)[self.ny // 2]; b = self.noise(wide * .6, 61 + seed, 9)[self.ny // 2]; c = np.random.default_rng(self.seed + seed).random(self.nx // 4 + 1).repeat(4)[:self.nx]; low = np.broadcast_to(np.asarray(y, F), x.shape) + deep * (a * 1.0 + .35 * b)[None] + .010 * c[None]; self.mask = self.body & (self.Y < np.minimum(low, self.L - .004)); self.edge_(); e = self.edge; f = st(e, .012, 0) * (self.Y > .3) * (self.side > .012); self.sh *= 1 - .35 * f; return self

    # ---------------------------------------------------------------- rows of scales, feathers, petals: each a piece of its own, the upper lies on the lower
    def pieces(self, items, draw, shade=.6, r=.010):
        """items = rows, the lowest first; a row = [(x, y, turn, long, wide, n)]; draw(a, b, item, rng) -> (mask, colour, light, height, metal, rough) with a = across -1..1, b = 0 at the root .. 1 at the tip; returns the mask of all"""
        allm = np.zeros(self.X.shape, F)
        for row in items:
            rowm = np.zeros(self.X.shape, F)
            for it in row:
                x, y, t, l, w, n = it; c0 = np.array([x + np.sin(-t) * l * .5, y + np.cos(t) * l * .5]); R = np.hypot(l * 1.1, w * 1.3) / 2 + .004; (cx, cy) = self.px(c0); R *= PX; y0, y1, x0, x1 = max(int(cy - R), 0), min(int(cy + R) + 1, self.ny), max(int(cx - R), 0), min(int(cx + R) + 1, self.nx)
                if y1 <= y0 or x1 <= x0: continue
                sl = (slice(y0, y1), slice(x0, x1)); dx, dy = self.X[sl] - x, self.Y[sl] - y; a, b = (dx * np.cos(t) + dy * np.sin(t)) / (w / 2), (-dx * np.sin(t) + dy * np.cos(t)) / l; m, c, s, h, me, ro = draw(a, b, it, np.random.default_rng(int(n) + self.seed * 131)); m = np.asarray(m, F)
                self.sh[sl] *= 1 - shade * .55 * np.clip(nd.gaussian_filter(nd.shift(m, (.004 * PX, .001 * PX), order=0), r * PX / 3), 0, 1) * (1 - m)
                for k, q in (("sh", s), ("h", h), ("met", me), ("rough", ro)): z = getattr(self, k); z[sl] = z[sl] * (1 - m) + np.asarray(q, F) * m
                self.col[sl] = self.col[sl] * (1 - m[..., None]) + np.asarray(c, F) * m[..., None]; rowm[sl] = np.maximum(rowm[sl], m)
            allm = np.maximum(allm, rowm)
        return allm

    # ---------------------------------------------------------------- the set's helm as a crest, as fine/cloak.py sews it
    def crest(self, y, tall, wide, dark, thread, trim, low=.93, tone0=.50, colour=.45, ring=True):
        d = os.path.join(SETS, self.name + "_f", "work"); n = 1100; E = {f: np.asarray(Image.open(os.path.join(d, "emblem_%s.png" % f)).convert("RGBA"), F) / 255 for f in ("clay", "colour", "normal", "depth")}; E = {f: np.stack([np.asarray(Image.fromarray(x).resize((n, n), Image.LANCZOS)) for x in np.moveaxis(a, 2, 0)], 2) for f, a in E.items()}
        al = E["clay"][..., 3]; ey, ex = np.mgrid[0:n, 0:n] / n; al = al * (ey < low - .10 * (np.abs(ex - .5) * 2.4) ** 2 + .012 * np.sin(ex * 60)); ys, xs = np.flatnonzero((al > .5).any(1)), np.flatnonzero((al > .5).any(0)); m_ = min(wide / (max(n / 2 - xs[0], xs[-1] - n / 2) * 2), tall / (ys[-1] - ys[0])); at = [(self.Y - y) / m_ + (ys[0] + ys[-1]) / 2, self.X / m_ + n / 2]; samp = lambda a: nd.map_coordinates(np.asarray(a, F), at, order=1, mode="constant")
        lo, th, trim = rgb(dark), rgb(thread), rgb(trim); clay, col, nn, dep = E["clay"][..., 0], np.clip(E["colour"][..., :3], 0, 1), E["normal"][..., :3] * 2 - 1, E["depth"][..., 0]; solid = al > .5; idx = tuple(nd.distance_transform_edt(~solid, return_distances=False, return_indices=True)); clay, col, nn, dep = clay[idx], col[idx], nn[idx], dep[idx]
        g1 = lambda x, s: nd.gaussian_filter(x, s if x.ndim == 2 else (s, s, 0)); lum = col.mean(2); sat = col - lum[..., None]; ry, rx = np.mgrid[0:n, 0:n].astype(F); ang = np.arctan2(g1(nn[..., 2], 7), g1(nn[..., 0], 7) + 1e-4); ang = np.round(ang / (np.pi / 6)) * (np.pi / 6) + np.pi / 2; q = rx * np.cos(ang) + ry * np.sin(ang); pt = .0026 / m_; line = np.abs(np.sin(np.pi * q / pt)); jag = np.random.default_rng(3).random(4096).astype(F)[np.floor(q / pt).astype(int) % 4096]
        t = tone0 + 1.5 * (g1(clay, 2) - g1(clay, 40)) + .55 * (g1(lum, 2) - .45) + .35 * (g1(clay, 40) - .62) + .10 * (jag - .5); t = np.clip(np.floor(np.clip(t, 0, .999) * 6) / 5, 0, 1); R = np.array([lo * .35, lo * .55 + th * .20, th * .52, th * .78, th * .98, np.clip(th * .55 + .50, 0, 1)], F); c = R[np.clip((t * 5).round().astype(int), 0, 5)]; c = np.clip(c + sat * colour * 2.2 * (.35 + t[..., None]), 0, 1); s = (.66 + .34 * line) * (.92 + .16 * jag)
        ed = np.maximum(nd.morphological_gradient(dep, 3) * 22, sum(np.linalg.norm(np.stack([nd.sobel(g1(nn, 1.2)[..., j], k) for j in range(3)]), axis=0) for k in (0, 1)) / 4.2); ed = st(g1(ed, 1.0), .45, .95) * solid; c = c * (1 - .72 * ed[..., None]) + lo * .30 * (.72 * ed[..., None]); rim = solid & (nd.distance_transform_edt(solid) * m_ < .0028); tw = .5 + .5 * np.sin((rx + ry) * 2 * np.pi * m_ / .0046); c = np.where(rim[..., None], trim, c); s = np.where(rim, .55 + .55 * tw, s); keep = samp(al); self.shadow(keep, .016, .75, .005, .003)
        self.put(keep, np.stack([samp(c[..., j]) for j in range(3)], 2), samp(s), .0012 + .0004 * samp(line) - .0008 * samp(ed) + .0008 * samp(rim) + samp(g1(1 - dep, 1.5)) * 0, samp(.12 + .30 * t), .55); self.crest_n = (samp(g1(nn[..., 0], 1.5) * al) * .55, samp(g1(nn[..., 2], 1.5) * al) * .55)
        if ring: far = nd.distance_transform_edt(keep < .5) / PX; self.cord(st(np.abs(far - .0095) * PX, .0016 * PX + .7, .0016 * PX - .7) * (far > 0), trim)
        self.crest_mask = keep; return self

    # ---------------------------------------------------------------- wear, and into the cloth's uv
    def wear(self, dirt=.45, fade=.10, rub=.35, dust=(.12, .10, .075)):
        """dust and mud from the hem up, sun on the shoulders, rubbed edges"""
        low = nd.gaussian_filter1d(np.where(self.mask, self.Y, 0).max(0), 20)[None]; up = low - self.Y; d = st(up, .26, 0) * np.clip(.45 + 1.0 * self.fbm(.07, 70) + .35 * self.noise(.008, 71), 0, 1) * dirt; self.col = mix(self.col, rgb(dust), (.75 * d)[..., None]); self.met *= 1 - .8 * d; self.rough = np.clip(self.rough + .25 * d, 0, 1)
        f = (fade * st(self.Y, .30, 0) + .06 * np.clip(self.fbm(.13, 72), 0, 1))[..., None]; self.col = mix(self.col, self.col * .80 + .16, f); e = rub * st(self.edge, .005, 0) * np.clip(.5 + self.fbm(.03, 73), 0, 1); self.col = self.col * (1 + .5 * e[..., None]); return self
    def finish(self, out, work, S=1024, relief=1.0):
        hh = nd.gaussian_filter(self.h, .7); hollow = np.clip(1 - (nd.gaussian_filter(self.h, .004 * PX) - self.h) / .0030, .55, 1.12); col = np.clip(self.col * (self.sh * hollow)[..., None], 0, 1); gy, gx = np.gradient(hh * PX * relief); nx, ny = -gx, gy
        if hasattr(self, "crest_n"): nx, ny = nx + self.crest_n[0], ny + self.crest_n[1]
        l = np.sqrt(nx ** 2 + ny ** 2 + 1); N = np.stack([nx / l, ny / l, 1 / l], 2); Q = 2 * S; v = (np.arange(Q) + .5) / Q; u = v; y, w = np.interp(v, self.vr, self.lr), np.interp(v, self.vr, self.wr); at = [np.broadcast_to((y * PX + self.pad)[:, None], (Q, Q)), (u[None] - .5) * w[:, None] * PX + (self.nx - 1) / 2]
        box = lambda q: np.asarray(Image.fromarray(q.astype(F)).resize((S, S), Image.BOX)); take = lambda q: nd.map_coordinates(q, at, order=1, mode="nearest"); m = take(self.mask.astype(F)); a = box(m); A = a > .5; pre = lambda q: box(take(q) * m) / np.maximum(a, 1e-3); C = np.stack([pre(col[..., j]) for j in range(3)], 2); n = np.stack([pre(N[..., j]) for j in range(3)], 2); me, ro = pre(self.met), pre(self.rough); ix = tuple(nd.distance_transform_edt(~A, return_distances=False, return_indices=True)); C, n, me, ro = C[ix], n[ix], me[ix], ro[ix]; n /= np.linalg.norm(n, axis=2, keepdims=True)
        os.makedirs(out, exist_ok=True); os.makedirs(work, exist_ok=True); b8 = lambda q: (np.clip(q, 0, 1) * 255 + .5).astype(np.uint8); Image.fromarray(b8(np.dstack([C, A])), "RGBA").save(os.path.join(out, "base_color.png")); Image.fromarray(b8(n * .5 + .5)).save(os.path.join(out, "normal.png")); [Image.fromarray(b8(np.dstack([q] * 3))).save(os.path.join(out, f + ".png")) for q, f in ((me, "metallic"), (ro, "roughness"))]
        hang(out, os.path.join(work, "cloak_hang.png"), self); return self


def hang(folder, png, lo):
    """the finished pictures on the cloth as it hangs, simply lit"""
    c = np.asarray(Image.open(os.path.join(folder, "base_color.png")), F) / 255; n = np.asarray(Image.open(os.path.join(folder, "normal.png")).convert("RGB"), F) / 127.5 - 1; me = np.asarray(Image.open(os.path.join(folder, "metallic.png")).convert("L"), F) / 255; S = len(c); L = np.array([-.45, .5, .74]); H = np.array([-.24, .27, .93]); lit = np.clip(n @ L, 0, 2)[..., None] * .95 + .18; sp = np.clip(n @ H, 0, 1)[..., None] ** 12 * me[..., None] * .5; q = np.where(c[..., 3:] > .5, np.clip(c[..., :3], 0, 1) ** 2.2 * (lit + sp), .10)
    hy, hx = np.mgrid[0:1200, 0:1100] / 1000. - .02; vv, uu = np.interp(hy, lo.lr, lo.vr) * S, ((hx - .53) / np.interp(hy, lo.lr, lo.wr) + .5) * S; ok = (uu > 0) & (uu < S - 1) & (hy < lo.L) & (hy > 0); Image.fromarray((np.clip(np.stack([np.where(ok, nd.map_coordinates(q[..., j], [vv, uu], order=1, mode="nearest"), .10) for j in range(3)], 2), 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)).save(png)
