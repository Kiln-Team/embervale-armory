"""The Amberback cloak (python): dark indigo linen, a stag beetle and a border of wing ribs in amber thread, a worn cut-out hem.
-> tex_src/cloak/{base_color,normal,metallic,roughness}.png (base_color with alpha)"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "tex_src", "cloak"); os.makedirs(OUT, exist_ok=True); os.makedirs(os.path.join(HERE, "work"), exist_ok=True)
S, Q = 1024, 2048; rng = np.random.default_rng(31); yy, xx = np.mgrid[0:Q, 0:Q].astype(float); v, u = yy / Q, xx / Q


def noise(n, seed): return np.asarray(Image.fromarray(np.random.default_rng(seed).random((n, n)).astype(np.float32)).resize((Q, Q), Image.BICUBIC)) - .5


P = 9.0; wob = noise(60, 1) * 7; a, b = (xx + wob) / P, (yy + noise(60, 2) * 7) / P; over = ((np.floor(a) + np.floor(b)) % 2) > 0
ta, tb = rng.random(400)[np.floor(a).astype(int) % 400], rng.random(400)[np.floor(b).astype(int) % 400]
h = np.where(over, np.abs(np.sin(np.pi * a)), np.abs(np.sin(np.pi * b))); th = np.where(over, ta, tb)
k = np.clip(.45 + .4 * (th - .5) + .5 * noise(8, 3) + .35 * noise(34, 4), 0, 1)[..., None]
col = (np.array([.055, .070, .125]) * (1 - k) + np.array([.150, .185, .300]) * k) * (.55 + .45 * h[..., None])
im = Image.new("L", (Q, Q), 0); dr = ImageDraw.Draw(im); C, M = .5, .47                 # the beetle: middle and the seam of its wing cases


def line(pts, w, close=False): q = [(x * Q, y * Q) for x, y in pts]; dr.line(q + (q[:1] if close else []), fill=255, width=w, joint="curve"); [dr.ellipse([x - w / 2, y - w / 2, x + w / 2, y + w / 2], fill=255) for x, y in q]


t = np.linspace(0, np.pi, 40)
for s in (1, -1):
    X = lambda x: C + s * x
    line([(X(.006), .385)] + [(X(.004 + .118 * np.sin(q) ** .8), .385 + .235 * (1 - np.cos(q)) / 2) for q in t] + [(X(.006), .62)], 13)        # a wing case
    for i in range(1, 4): line([(X(.005 + i * .029 * np.sin(q) ** .8), .395 + .212 * (1 - np.cos(q)) / 2) for q in t[3:-3]], 7)
    line([(X(0), .330), (X(.050), .332), (X(.088), .350), (X(.096), .378), (X(0), .378)], 12); line([(X(0), .285), (X(.036), .288), (X(.050), .305), (X(.046), .328)], 12)          # breast and head
    line([(X(.034), .288), (X(.070), .250), (X(.084), .212), (X(.070), .172), (X(.040), .150)], 17); line([(X(.080), .214), (X(.052), .204)], 13); line([(X(.050), .300), (X(.100), .290), (X(.124), .268)], 6)      # jaw and feeler
    for y0, pts in ((.36, ((.150, .325), (.176, .268), (.198, .262))), (.44, ((.168, .450), (.214, .430), (.236, .444))), (.53, ((.160, .565), (.196, .628), (.220, .634)))): line([(X(.10 if y0 < .5 else .112), y0)] + [(X(x), y) for x, y in pts], 10)
for y0, n in ((.800, 15), (.030, 15)):                                                                          # a border of ribs, below and above
    line([(0, y0), (1, y0)], 11); line([(0, y0 + .070), (1, y0 + .070)], 11)
    for i in range(n): x = (i + .5) / n; [line([(x + s * .024 * np.sin(q), y0 + .008 + .054 * (1 - np.cos(q)) / 2) for q in t], 6) for s in (1, -1)]
for x in (.030, .970): line([(x, .1), (x, .8)], 9)
g = np.asarray(im.filter(ImageFilter.GaussianBlur(1.6)), float) / 255 * np.clip(1.15 - 1.2 * np.clip(noise(70, 5) + noise(20, 6), 0, 1), .3, 1); s = .74 + .26 * np.sin((xx + yy) * 2 * np.pi / 9)
col = col * (1 - g[..., None]) + np.array([.80, .47, .13]) * s[..., None] * g[..., None]; h = h * (1 - g) + (1.2 + .4 * s) * g
dirt = np.clip((v - .72) / .28, 0, 1) * np.clip(.7 + 1.2 * noise(16, 7), 0, 1); col = col * (1 - .5 * dirt)[..., None] + np.array([.11, .085, .06]) * (.5 * dirt)[..., None]
fr = np.random.default_rng(9).random(Q // 9 + 1)[(xx / 9).astype(int)]; edge = .945 + .020 * np.sin(u * 17 + 1) * np.sin(u * 7.3) - .05 * np.exp(-((u - .27) / .02) ** 2) - .035 * np.exp(-((u - .71) / .015) ** 2)
alpha = (v < edge) | ((v < edge + .035 * fr) & (np.abs((xx + wob * 1.6) / 9 % 1 - .5) < .27)); col *= np.where(v > edge - .010, .7, 1)[..., None]
small = lambda q, m="RGB": np.asarray(Image.fromarray((np.clip(q, 0, 1) * 255).astype(np.uint8), m).resize((S, S), Image.BOX), float) / 255
c, al = small(col), small(alpha.astype(float), "L") > .5; c = np.where(al[..., None], c, c[al].mean(0))
Image.fromarray((np.dstack([c, al]) * 255).astype(np.uint8), "RGBA").save(os.path.join(OUT, "base_color.png"))
hh = small(h / 1.7, "L"); gy, gx = np.gradient(hh); nx, ny = -gx * 2.2, gy * 2.2; l = np.sqrt(nx ** 2 + ny ** 2 + 1)
Image.fromarray(((np.dstack([nx / l, ny / l, 1 / l]) * .5 + .5) * 255).astype(np.uint8)).save(os.path.join(OUT, "normal.png"))
Image.new("RGB", (S, S), (0, 0, 0)).save(os.path.join(OUT, "metallic.png")); Image.new("RGB", (S, S), (215, 215, 215)).save(os.path.join(OUT, "roughness.png"))
Image.composite(Image.fromarray((c * 255).astype(np.uint8)), Image.new("RGB", (S, S), (120, 130, 145)), Image.fromarray((al * 255).astype(np.uint8))).save(os.path.join(HERE, "work", "cloak_tex.png")); print("TEX cloak ok")
