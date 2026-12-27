"""The Tuskreaver's cloak (python): a whole boar hide, hair side out, a boar's head painted on it in pale clay, the hem torn to strips.
-> tex_src/cloak/{base_color,normal,metallic,roughness}.png (base_color with alpha)"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "tex_src", "cloak"); os.makedirs(OUT, exist_ok=True)
S, Q = 1024, 2048; yy, xx = np.mgrid[0:Q, 0:Q].astype(float); v, u = yy / Q, xx / Q


def noise(ny, nx, seed): return np.asarray(Image.fromarray(np.random.default_rng(seed).random((ny, nx)).astype(np.float32)).resize((Q, Q), Image.BICUBIC)) - .5
def sm(x, a, b): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)


lean = noise(9, 9, 1) * 60; X = np.clip(xx + lean * np.sin(yy / 160), 0, Q - 1).astype(int); hair = noise(60, 700, 2)[np.arange(Q)[:, None], X] + .5 * noise(110, 1000, 3)[np.arange(Q)[:, None], X]; tuft = np.zeros((Q, Q))
for q, (lane, ln) in enumerate(((13, 120), (22, 170), (9, 80))):
    ph = np.random.default_rng(20 + q).random(4096)[(X / lane).astype(int) % 4096]; c_ = np.abs((X / lane) % 1 - .5) * 2; f = (yy / ln + ph + .1 * c_ ** 2) % 1; tuft += (1 - sm(f, .5, 1)) * (1 - .35 * c_ ** 3) / 3
big = noise(7, 7, 5); spine = np.exp(-((u - .5 + .02 * np.sin(v * 9)) / .055) ** 2) * (1 - sm(v, .55, .85)); k = np.clip(.18 + .30 * hair + .34 * tuft + .28 * big - .16 * spine, 0, 1); R = np.array([[16, 11, 9], [38, 26, 20], [68, 48, 35], [104, 79, 58], [142, 116, 90]]) / 255.
col = np.stack([np.interp(k, np.linspace(0, 1, 5), R[:, c] ** 2.2) for c in range(3)], -1); col = np.clip(col, 0, 1) ** (1 / 2.2) * (.60 + .40 * tuft)[..., None]; h = .6 * hair + tuft + .8 * spine
im = Image.new("L", (Q, Q), 0); dr = ImageDraw.Draw(im); P = lambda x, y, s=1: ((.5 + s * x * 1.72) * Q, y * Q)                   # the cloth is much taller than wide: painted wide


def stroke(pts, w0, w1, s):
    pts = np.array(pts, float); t = np.linspace(0, len(pts) - 1, 60); q = np.stack([np.interp(t, range(len(pts)), pts[:, i]) for i in range(2)], -1)
    for _ in range(6): q[1:-1] = .5 * q[1:-1] + .25 * (q[:-2] + q[2:])
    for i, (x, y) in enumerate(q): r = (w0 + (w1 - w0) * i / 59) / 2 * (1 + .25 * np.sin(i * .9)); a, b = P(x, y, s); dr.ellipse([a - 1.6 * r, b - r, a + 1.6 * r, b + r], fill=255)


for s in (1, -1):                                                                       # the head from the front, charging: mane, ears, brow, eyes, snout, tusks
    for x, top, lean_ in ((.012, .095, .000), (.036, .112, .012), (.060, .140, .026)): stroke([(x, .225), (x + .5 * lean_, .5 * (top + .225)), (x + lean_, top)], 22, 3, s)
    stroke([(.078, .235), (.120, .185), (.176, .160), (.168, .215), (.118, .280)], 22, 10, s)
    stroke([(.118, .285), (.124, .350), (.100, .430), (.070, .490), (.058, .530)], 24, 12, s)
    stroke([(.006, .372), (.040, .338), (.080, .305), (.116, .292)], 40, 12, s)              # the brow, low in the middle
    stroke([(.030, .392), (.054, .372), (.084, .348)], 34, 5, s)                              # the eye under it
    stroke([(.006, .432), (.030, .424), (.052, .404)], 12, 4, s); stroke([(.006, .462), (.028, .456), (.050, .440)], 12, 4, s)
    stroke([(.000, .500), (.040, .500), (.058, .540), (.040, .580), (.000, .588)], 22, 22, s); stroke([(.020, .530), (.028, .552)], 26, 16, s)
    stroke([(.050, .606), (.110, .622), (.172, .570), (.200, .470), (.186, .370)], 66, 4, s); stroke([(.030, .618), (.052, .655), (.082, .660)], 30, 6, s)
g = np.asarray(im.filter(ImageFilter.GaussianBlur(3)), float) / 255 * np.clip(.92 + 1.1 * hair - .9 * np.clip(noise(40, 40, 7) + noise(14, 14, 8), 0, 1), .10, 1)
col = col * (1 - g[..., None]) + np.array([.70, .63, .50]) * (.70 + .30 * tuft)[..., None] * g[..., None]; mud = sm(v, .70, 1.0) * np.clip(.6 + 1.2 * noise(16, 16, 9), 0, 1); col = col * (1 - .5 * mud)[..., None] + np.array([.10, .08, .06]) * (.5 * mud)[..., None]
strip = np.random.default_rng(31).random(400); lane = (u * 19 + .25 * np.sin(v * 14)); cut = np.abs(lane % 1 - .5) * 2; deep = .80 + .13 * strip[np.floor(lane).astype(int) % 400]; edge = .955 - .055 * strip[(np.floor(lane).astype(int) + 90) % 400] - .030 * cut ** 2 + .018 * noise(1, 260, 11)
alpha = (v < edge) & ~((cut > 1 - .34 * sm(v, 0, 1) * np.clip((v - deep) / .12, 0, 1)) & (v > deep)); side = .012 + .010 * np.abs(noise(90, 1, 12)) + .018 * np.abs(noise(14, 1, 13)); alpha &= (u > side) & (u < 1 - side)
small = lambda q, m="RGB": np.asarray(Image.fromarray((np.clip(q, 0, 1) * 255).astype(np.uint8), m).resize((S, S), Image.BOX), float) / 255
c, al = small(col), small(alpha.astype(float), "L") > .5; c = np.where(al[..., None], c, c[al].mean(0))
Image.fromarray((np.dstack([c, al]) * 255).astype(np.uint8), "RGBA").save(os.path.join(OUT, "base_color.png"))
hh = small((h + .6) / 2.6, "L"); gy, gx = np.gradient(hh); nx, ny = -gx * 3, gy * 3; l = np.sqrt(nx ** 2 + ny ** 2 + 1)
Image.fromarray(((np.dstack([nx / l, ny / l, 1 / l]) * .5 + .5) * 255).astype(np.uint8)).save(os.path.join(OUT, "normal.png"))
Image.new("RGB", (S, S), (0, 0, 0)).save(os.path.join(OUT, "metallic.png")); Image.new("RGB", (S, S), (225, 225, 225)).save(os.path.join(OUT, "roughness.png"))
Image.composite(Image.fromarray((c * 255).astype(np.uint8)), Image.new("RGB", (S, S), (120, 130, 145)), Image.fromarray((al * 255).astype(np.uint8))).save(os.path.join(HERE, "work", "cloak_tex.png")); print("TEX cloak ok")
