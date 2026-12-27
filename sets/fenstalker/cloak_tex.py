"""The Fen Stalker's cloak (python): moss-dark linen that darkens to indigo, reeds and a heron-necked fen lizard in glow-dust thread, a torn hem.
-> tex_src/cloak/{base_color,normal,metallic,roughness}.png (base_color with alpha)"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "tex_src", "cloak"); os.makedirs(OUT, exist_ok=True)
S, Q = 1024, 2048; rng = np.random.default_rng(41); yy, xx = np.mgrid[0:Q, 0:Q].astype(float); v, u = yy / Q, xx / Q


def noise(n, seed): return np.asarray(Image.fromarray(np.random.default_rng(seed).random((n, n)).astype(np.float32)).resize((Q, Q), Image.BICUBIC)) - .5


P = 9.0; wob = noise(60, 1) * 7; a, b = (xx + wob) / P, (yy + noise(60, 2) * 7) / P; over = ((np.floor(a) + np.floor(b)) % 2) > 0
ta, tb = rng.random(400)[np.floor(a).astype(int) % 400], rng.random(400)[np.floor(b).astype(int) % 400]
h = np.where(over, np.abs(np.sin(np.pi * a)), np.abs(np.sin(np.pi * b))); th = np.where(over, ta, tb); k = np.clip(.45 + .4 * (th - .5) + .5 * noise(8, 3) + .35 * noise(34, 4), 0, 1)[..., None]
g_ = np.clip(v * 1.5 - .25 + .5 * noise(7, 8), 0, 1)[..., None]; lo = np.array([.060, .085, .130]) * (1 - g_) + np.array([.055, .080, .066]) * g_; hi = np.array([.150, .215, .310]) * (1 - g_) + np.array([.150, .215, .165]) * g_; col = (lo * (1 - k) + hi * k) * (.55 + .45 * h[..., None])
im = Image.new("L", (Q, Q), 0); dr = ImageDraw.Draw(im)


def line(pts, w): q = [(x * Q, y * Q) for x, y in pts]; ws = w if hasattr(w, "__len__") else [w] * len(q); [dr.line([q[i], q[i + 1]], fill=255, width=max(int(ws[i]), 1)) for i in range(len(q) - 1)]; [dr.ellipse([x - r / 2, y - r / 2, x + r / 2, y + r / 2], fill=255) for (x, y), r in zip(q, ws)]


t = np.linspace(0, 1, 120)                                                              # the lizard: a long S from the snout down to the curled tail
cx = .5 + .085 * np.sin(t * 7.2 + .3) * (.35 + .65 * t); cy = .20 + .47 * t; body = 9 + 62 * np.sin(np.pi * np.clip((t - .10) / .62, 0, 1)) ** 1.3; hd = np.clip(t / .15, 0, 1); body = np.where(t < .15, np.maximum(46 * np.sin(np.pi * hd ** .75) ** .8, np.where(hd > .6, 17, 0)), np.maximum(body, 17 * (t < .5))); L = list(zip(cx, cy))
for s in (1, -1):
    d = np.stack([np.gradient(cx), np.gradient(cy)], -1); d /= np.linalg.norm(d, axis=1)[:, None]; e = np.stack([cx + s * d[:, 1] * body / Q / 2 * 1.2, cy - s * d[:, 0] * body / Q / 2 * 1.2], -1); line([tuple(x) for x in e], 8)
    for i0, up in ((38, -1), (68, 1)):                                                  # legs with three toes
        p0 = e[i0]; p1 = p0 + [s * .060, up * .012]; p2 = p1 + [s * .022, .040]; line([tuple(p0), tuple(p1), tuple(p2)], 9); [line([tuple(p2), (p2[0] + s * tx, p2[1] + ty)], 6) for tx, ty in ((.022, .010), (.010, .026), (-.008, .024))]
line([(cx[-1], cy[-1])] + [(cx[-1] + .030 * np.sin(q) * (1 - q / 8), cy[-1] + .030 * (1 - np.cos(q)) * (1 - q / 9)) for q in np.linspace(0, 6.0, 40)], 7)
for i in range(16, 100, 5): line([(cx[i] - .004, cy[i] + .004), (cx[i], cy[i] - .004), (cx[i] + .004, cy[i] + .004)], 5)
for i in range(26):                                                                     # reeds along the hem, some with a head
    x = (i + .5) / 26 + rng.normal(0, .008); ln = rng.uniform(.08, .21) * (1 + .8 * abs(x - .5)); lean = rng.normal(0, .020); q = np.linspace(0, 1, 14); line([(x + lean * r ** 2, .90 - ln * r) for r in q], [8 - 5 * r for r in q])
    if i % 3 == 0: line([(x + lean * .9, .90 - ln * .97), (x + lean * 1.0, .90 - ln * .97 - .026)], 17)
line([(0, .905), (1, .905)], 8); line([(0, .035), (1, .035)], 9); line([(0, .055), (1, .055)], 5)
g = np.asarray(im.filter(ImageFilter.GaussianBlur(1.6)), float) / 255 * np.clip(1.15 - 1.2 * np.clip(noise(70, 5) + noise(20, 6), 0, 1), .3, 1); s = .74 + .26 * np.sin((xx + yy) * 2 * np.pi / 9)
col = col * (1 - g[..., None]) + np.array([.42, .82, .84]) * s[..., None] * g[..., None]; h = h * (1 - g) + (1.2 + .4 * s) * g
dirt = np.clip((v - .72) / .28, 0, 1) * np.clip(.7 + 1.2 * noise(16, 7), 0, 1); col = col * (1 - .45 * dirt)[..., None] + np.array([.08, .075, .055]) * (.45 * dirt)[..., None]
fr = np.random.default_rng(9).random(Q // 9 + 1)[(xx / 9).astype(int)]; edge = .945 + .022 * np.sin(u * 23) * np.sin(u * 9.1 + 1) - sum(d_ * np.exp(-((u - c_) / .014) ** 2) for c_, d_ in ((.18, .06), (.44, .035), (.63, .07), (.86, .04)))
alpha = (v < edge) | ((v < edge + .035 * fr) & (np.abs((xx + wob * 1.6) / 9 % 1 - .5) < .27)); col *= np.where(v > edge - .010, .7, 1)[..., None]
small = lambda q, m="RGB": np.asarray(Image.fromarray((np.clip(q, 0, 1) * 255).astype(np.uint8), m).resize((S, S), Image.BOX), float) / 255
c, al = small(col), small(alpha.astype(float), "L") > .5; c = np.where(al[..., None], c, c[al].mean(0))
Image.fromarray((np.dstack([c, al]) * 255).astype(np.uint8), "RGBA").save(os.path.join(OUT, "base_color.png"))
hh = small(h / 1.7, "L"); gy, gx = np.gradient(hh); nx, ny = -gx * 2.2, gy * 2.2; l = np.sqrt(nx ** 2 + ny ** 2 + 1)
Image.fromarray(((np.dstack([nx / l, ny / l, 1 / l]) * .5 + .5) * 255).astype(np.uint8)).save(os.path.join(OUT, "normal.png"))
Image.new("RGB", (S, S), (0, 0, 0)).save(os.path.join(OUT, "metallic.png")); Image.new("RGB", (S, S), (220, 220, 220)).save(os.path.join(OUT, "roughness.png"))
Image.composite(Image.fromarray((c * 255).astype(np.uint8)), Image.new("RGB", (S, S), (120, 130, 145)), Image.fromarray((al * 255).astype(np.uint8))).save(os.path.join(HERE, "work", "cloak_tex.png")); print("TEX cloak ok")
