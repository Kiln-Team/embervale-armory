"""python: a zone 3 cloak's cloth. cloak(folder, lo, hi, thread, draw, ...) weaves it, embroiders what draw(line, dot) puts down, tears the hem.
-> tex_src/cloak/{base_color,normal,metallic,roughness}.png (base_color with alpha), work/cloak_tex.png"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
S, Q = 1024, 2048; yy, xx = np.mgrid[0:Q, 0:Q].astype(float); v, u = yy / Q, xx / Q


def noise(n, seed, m=None): return np.asarray(Image.fromarray(np.random.default_rng(seed).random((m or n, n)).astype(np.float32)).resize((Q, Q), Image.BICUBIC)) - .5


def cloak(folder, lo, hi, thread, draw, lo2=None, hi2=None, seed=1, pitch=9.0, notches=((.18, .06), (.44, .035), (.63, .07), (.86, .04)), fringe=.035, dirt=.45, edge=.945, blur=1.6, own=None, cut=None, bold=1.0):
    """lo, hi = the cloth's dark and light (0..1), lo2, hi2 = the same at the hem; own(col, h) may repaint the whole cloth first;
    cut(col, h) -> (col, h, mask) works on the finished, embroidered cloth: a hem of its own shape; bold: the thread's thickness"""
    rng = np.random.default_rng(seed); wob = noise(60, seed) * 7; a, b = (xx + wob) / pitch, (yy + noise(60, seed + 1) * 7) / pitch; over = ((np.floor(a) + np.floor(b)) % 2) > 0; ta, tb = rng.random(400)[np.floor(a).astype(int) % 400], rng.random(400)[np.floor(b).astype(int) % 400]
    h = np.where(over, np.abs(np.sin(np.pi * a)), np.abs(np.sin(np.pi * b))); k = np.clip(.45 + .4 * (np.where(over, ta, tb) - .5) + .5 * noise(8, seed + 2) + .35 * noise(34, seed + 3), 0, 1)[..., None]; g = np.clip(v * 1.5 - .25 + .5 * noise(7, seed + 7), 0, 1)[..., None]
    lo, hi = np.array(lo), np.array(hi); L = lo * (1 - g) + np.array(lo2 if lo2 is not None else lo) * g; H = hi * (1 - g) + np.array(hi2 if hi2 is not None else hi) * g; col = (L * (1 - k) + H * k) * (.55 + .45 * h[..., None])
    mask = None
    if own: col, h, mask = own(col, h)
    im = Image.new("L", (Q, Q), 0); d = ImageDraw.Draw(im)
    def line(pts, w): q = [(x * Q, y * Q) for x, y in pts]; ws = w if hasattr(w, "__len__") else [w] * len(q); [d.line([q[i], q[i + 1]], fill=255, width=max(int(ws[i] * bold), 1)) for i in range(len(q) - 1)]; [d.ellipse([x - r * bold / 2, y - r * bold / 2, x + r * bold / 2, y + r * bold / 2], fill=255) for (x, y), r in zip(q, ws)]
    def dot(x, y, r): d.ellipse([x * Q - r, y * Q - r, x * Q + r, y * Q + r], fill=255)
    draw(line, dot); m = np.asarray(im.filter(ImageFilter.GaussianBlur(blur)), float) / 255 * np.clip(1.15 - 1.2 * np.clip(noise(70, seed + 4) + noise(20, seed + 5), 0, 1), .3, 1); s = .74 + .26 * np.sin((xx + yy) * 2 * np.pi / 9)
    col = col * (1 - m[..., None]) + np.array(thread) * s[..., None] * m[..., None]; h = h * (1 - m) + (1.2 + .4 * s) * m; dd = np.clip((v - .72) / .28, 0, 1) * np.clip(.7 + 1.2 * noise(16, seed + 6), 0, 1); col = col * (1 - dirt * dd)[..., None] + np.array([.10, .085, .06]) * (dirt * dd)[..., None]
    fr = np.random.default_rng(seed + 8).random(Q // 9 + 1)[(xx / 9).astype(int)]; e = edge + .022 * np.sin(u * 23 + seed) * np.sin(u * 9.1 + 1) - sum(t * np.exp(-((u - c) / .014) ** 2) for c, t in notches); al = (v < e) | ((v < e + fringe * fr) & (np.abs((xx + wob * 1.6) / 9 % 1 - .5) < .27)); col = col * np.where(v > e - .010, .7, 1)[..., None]
    if mask is not None: al = mask
    if cut: col, h, al = cut(col, h)
    small = lambda q, t="RGB": np.asarray(Image.fromarray((np.clip(q, 0, 1) * 255).astype(np.uint8), t).resize((S, S), Image.BOX), float) / 255
    c, al = small(col), small(al.astype(float), "L") > .5; c = np.where(al[..., None], c, c[al].mean(0)); out = os.path.join(folder, "tex_src", "cloak"); os.makedirs(out, exist_ok=True); os.makedirs(os.path.join(folder, "work"), exist_ok=True)
    Image.fromarray((np.dstack([c, al]) * 255).astype(np.uint8), "RGBA").save(os.path.join(out, "base_color.png")); hh = small(h / 1.7, "L"); gy, gx = np.gradient(hh); nx, ny = -gx * 2.2, gy * 2.2; l = np.sqrt(nx ** 2 + ny ** 2 + 1); Image.fromarray(((np.dstack([nx / l, ny / l, 1 / l]) * .5 + .5) * 255).astype(np.uint8)).save(os.path.join(out, "normal.png"))
    Image.new("RGB", (S, S), (0, 0, 0)).save(os.path.join(out, "metallic.png")); Image.new("RGB", (S, S), (220, 220, 220)).save(os.path.join(out, "roughness.png")); Image.composite(Image.fromarray((c * 255).astype(np.uint8)), Image.new("RGB", (S, S), (120, 130, 145)), Image.fromarray((al * 255).astype(np.uint8))).save(os.path.join(folder, "work", "cloak_tex.png")); print("TEX cloak ok")


# ---------------------------------------------------------------- hems with a shape of their own, for cut=
def smooth(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def tone(cols, t):
    """0..1 -> a colour between the given ones"""
    cols = np.array(cols, float); t = np.clip(t, 0, 1) * (len(cols) - 1); i = np.minimum(t.astype(int), len(cols) - 2); f = (t - i)[..., None]; return cols[i] * (1 - f) + cols[i + 1] * f


def frill(cols, spine, n=9, top=.60, low=.985, sag=.13, side=.10):
    """a lizard's frill: n spines that fan out from the cloth, a skin between them that hangs in arcs"""
    def f(col, h):
        a = (u - .5) / (.62 + .38 * smooth(v, top - .1, 1)); x = (a + .5) * (n - 1); q = x % 1; i = np.clip(np.round(x), 0, n - 1); L = low - side * (np.abs(i / (n - 1) - .5) * 2) ** 2; L2 = low - side * (np.abs((x / (n - 1)) - .5) * 2) ** 2; e = L2 - sag * np.sin(np.pi * q) ** .75
        w = smooth(v, top, top + .10) ; vein = np.exp(-(((x * 5) % 1 - .5) / .10) ** 2) * .28; k = tone(cols, (v - top) / (low - top) * .9 + .25 * noise(9, 41) + .12 * noise(40, 42)) * (1 - vein)[..., None]; rim_ = smooth(v, e - .022, e - .008); k = k * (1 - .55 * rim_)[..., None]
        c = col * (1 - w)[..., None] + k * w[..., None]; d = np.abs(x - np.round(x)) / (n - 1) * (1.0); sp = (d < .0085 * (1.25 - .75 * v)) & (v > top - .03); hl = np.clip(1 - d / .0085, 0, 1); c = np.where(sp[..., None], np.array(spine) * (.55 + .6 * hl)[..., None], c); return c, np.where(sp, 1.6 * hl, h * (1 - .6 * w) + .3 * vein), (v < e) | (sp & (v < L))
    return f


def plumes(cols, bar, rows=((.52, .20), (.64, .24), (.76, .235)), n=9, low=.99, side=.16, bars=5, quill=(.80, .70, .52)):
    """rows of long feathers that overlap like a bird's tail, the longest in the middle; rows = (where a row begins, how long it is)"""
    def f(col, h):
        al = v < rows[0][0] + .03; c, hh = col.copy(), h.copy()
        for j, (z0, L) in list(enumerate(rows))[::-1]:
            m = n + (j % 2); x = u * m - .5 * (j % 2) * 0; i = np.floor(x); q = (x - i - .5) * 2; mid = np.abs((i + .5) / m - .5) * 2; end = z0 + L - side * mid ** 1.7 * (z0 + L) / low * (.35 + .65 * (j / max(len(rows) - 1, 1))); k = np.clip((v - z0) / np.maximum(end - z0, 1e-3), 0, 1.01); W = np.where(k < .72, 1.06, 1.06 * np.sqrt(np.clip(1 - ((k - .72) / .28) ** 2, 0, 1))); on = (v >= z0) & (k < 1) & (np.abs(q) < W)
            t = np.random.default_rng(j + 5).random(64)[(i.astype(int) + 8) % 64]; barb = .5 + .5 * np.sin((v * 260 + np.abs(q) * 16) * 2.2); b = smooth(np.sin((k * bars + .10 * np.abs(q) ** 2) * 2 * np.pi), .35, .75); y = tone(cols, .35 + .35 * (t - .5) + .35 * k + .2 * noise(30, 50 + j)) * (.72 + .28 * barb)[..., None]; y = y * (1 - .82 * b)[..., None] + np.array(bar) * (.82 * b)[..., None]; y = y * (1 - .55 * smooth(np.abs(q) / np.maximum(W, 1e-3), .72, 1) - .35 * smooth(k, .16, 0))[..., None]; ql = np.exp(-(q / .055) ** 2); y = y * (1 - ql)[..., None] + np.array(quill) * ql[..., None]
            c = np.where(on[..., None], y, c); hh = np.where(on, .8 * barb + 1.4 * ql, hh); al = al | on
        top = v < rows[0][0] + .012 * np.sin(u * 40) ; c = np.where(top[..., None], col, c); hh = np.where(top, h, hh); return c, hh, al | top
    return f


def lobes(trim, n=7, low=.985, deep=.085, side=.06, rib=.30, band=.030):
    """a scallop shell's hem: round lobes, ribs that run up from between them, a border of thread"""
    def f(col, h):
        x = u * n; q = x % 1; e = low - side * (np.abs(u - .5) * 2) ** 2 - deep * (1 - np.sqrt(np.clip(1 - ((q - .5) * 2) ** 2, 0, 1))); r = np.exp(-((np.minimum(q, 1 - q)) / .045) ** 2) * smooth(v, .60, .80); c = col * (1 - rib * 1.6 * r + .22 * np.sin(np.pi * q) * smooth(v, .55, .9))[..., None]; b = (v > e - band) & (v < e); b2 = np.abs(v - (e - band * 1.9)) < .0045; c = np.where((b | b2)[..., None], np.array(trim) * (.70 + .30 * np.sin((xx + yy) * 2 * np.pi / 9))[..., None], c); return c, np.where(b | b2, 1.4, h - .8 * r), v < e
    return f


def shards(cols, line, seed=1, n=9, low=.99, up=.62, deep=.20, side=.10, start=.70, uneven=.5):
    """a hem of long splinters, each with its own facets; start = where they begin to show in the cloth"""
    def f(col, h):
        g = np.random.default_rng(seed); w = 1 + uneven * (g.random(n) - .5) * 1.6; X = np.concatenate([[0], np.cumsum(w) / w.sum()]); tip = X[:-1] + (X[1:] - X[:-1]) * g.uniform(.25, .75, n); L = low - side * (np.abs(tip - .5) * 2) ** 1.6 - uneven * .22 * g.random(n) * deep; top = start + .10 * g.random(n) - .04; al = v < up + .0; c, hh = col.copy(), h.copy(); i = np.clip(np.searchsorted(X, u.ravel(), side="right").reshape(u.shape) - 1, 0, n - 1)
        a, b, t, l = X[i], X[i + 1], tip[i], L[i]; tp = top[i] + .115 * np.abs(u - t) / np.maximum(np.where(u < t, t - a, b - t), 1e-4); e = np.where(u < t, l - deep * (t - u) / np.maximum(t - a, 1e-4), l - deep * (u - t) / np.maximum(b - t, 1e-4)); left = u < t + (v - l) * .10; f_ = np.where(left, .72, .30) + .25 * (g.random(n)[i] - .5) + .30 * noise(12, seed + 60); y = tone(cols, f_ + .35 * smooth(v, .8, 1)); y = y * (.90 + .10 * np.sin((u * 60 + v * 25) * 2))[..., None]; k = smooth(v, tp, tp + .006)
        c = c * (1 - k)[..., None] + y * k[..., None]; ed = ((np.minimum(u - a, b - u) < .0030) | (np.abs(u - t - (v - l) * .10) < .0022) | (np.abs(v - tp - .005) < .0040) | (v > e - .007)) & (v > tp); c = np.where(ed[..., None], np.array(line), c); hh = np.where(k > .5, .4 + .5 * left, hh); return c, np.where(ed, 1.3, hh), v < e
    return f


def teeth(steel, dark, n=8, low=.99, deep=.115, band=.075):
    """a steel jaw along the hem: a riveted bar and pointed teeth under it"""
    def f(col, h):
        z = low - deep; x = u * n; q = np.abs(x % 1 - .5) * 2; e = low - deep * q ** 1.0; b = v > z - band; m = tone(steel, .5 + .55 * noise(50, 71) + .25 * noise(200, 72, 12) + .25 * np.where(x % 1 < .5, 1, -1) * (v > z)); riv = np.hypot((x % 1 - .5) / n, (v - (z - band * .5)) * 1.0); c = np.where(b[..., None], m, col); ln = (np.abs(v - (z - band)) < .005) | (np.abs(v - z) < .0035) & b; c = np.where(ln[..., None], np.array(dark), c); r = riv < .0125; c = np.where((r | (b & (riv < .017)))[..., None], np.where(r[..., None], np.array(steel[-1]), np.array(dark)), c); return c, np.where(r, 1.7, np.where(b, .9, h)), v < e
    return f


def points(cols, trim, n=7, low=.985, deep=.24, side=.10, fat=1.0, start=.66, rows=1, rib=True):
    """petals or rays along the hem: n pointed leaves side by side (a second row lies between and behind them); fat < 1 = slimmer, like rays"""
    def f(col, h):
        c, hh, al = col.copy(), h.copy(), v < low - side - deep - .05
        for j in range(rows)[::-1]:
            x = u * n + .5 * (j % 2); i = np.floor(x); q = (x - i - .5) * 2; mid = np.abs((i + .5 - .5 * (j % 2)) / n - .5) * 2; l = low - side * mid ** 1.8 - .05 * j; z0 = l - deep; k = (v - z0) / deep; W = np.where(k < 0, 1, np.clip(1 - np.clip(k, 0, 1) ** 2.0, 0, 1) ** .8) * (fat + (1.01 - fat) * np.exp(-(np.maximum(k, 0) / .10) ** 1.2)); on = (k < 1) & (np.abs(q) < np.where(k < 0, 1.01, W)); y = tone(cols, .15 + .75 * k - .10 * j + .16 * noise(20, 90 + j)) * (.80 + .20 * np.cos(q * 1.4))[..., None]
            if rib: y = y * (1 - .30 * np.exp(-(q / .05) ** 2) - .12 * (np.sin(q * 26 / np.maximum(W, .2)) > .75))[..., None]
            w = smooth(v, start + .04 * mid, start + .04 * mid + .10); t = on & (k > -.05) & (np.abs(q) > W - .075) ; y = np.where(t[..., None], np.array(trim), y); m = (w * on)[..., None]; c = c * (1 - m) + y * m; hh = np.where(t, 1.3, np.where(on, hh * (1 - w) + w * (.5 + .4 * np.cos(q * 1.4)), hh)); al = al | on
        return c, hh, al
    return f


def tendrils(cols, light, n=13, top=.60, low=.99, seed=1):
    """long arms that hang free from a scalloped edge, each with a bright thread; no two of one length"""
    def f(col, h):
        g = np.random.default_rng(seed); e = top + .030 * np.abs(np.sin(u * n * np.pi / 2)); al = v < e; c, hh = col.copy(), h.copy(); b = (np.abs(v - e) < .009); c = np.where(b[..., None], np.array(light), c)
        for i in range(n):
            x0 = (i + .5) / n; L = (low - top) * g.uniform(.62, 1.0); k = (v - top + .03) / L; m = x0 + (.012 * np.sin(k * 7 + g.uniform(0, 6)) + .010 * np.sin(k * 15 + g.uniform(0, 6))) * np.clip(k, 0, 1); w = (.030 if i % 2 else .019) * np.clip(1 - np.maximum(k, 0) ** 2.2, 0, 1) * (1 + .20 * np.sin(k * 34 + i)); on = (v > top - .01) & (k < 1) & (np.abs(u - m) < w); r = np.abs(u - m) / np.maximum(w, 1e-4); y = tone(cols, k + .2 * noise(30, 95)) * (1.12 - .5 * r)[..., None]; y = np.where((r < .20)[..., None], np.array(light) * .95, y); c = np.where(on[..., None], y, c); hh = np.where(on, 1 - .6 * r, hh); al = al | on
        return c, hh, al
    return f

