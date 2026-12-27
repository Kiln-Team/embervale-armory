"""The leaf cloak's pictures (python): rows of overlapping oak leaves, moss green to russet, each with veins and its own
height, the lowest row hanging free as a cut-out edge. Writes tex_src/cloak/{base_color,normal,metallic,roughness}.png."""
import math
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "tex_src", "cloak"); os.makedirs(OUT, exist_ok=True)
S, Q = 1024, 2048                                           # drawn at twice the size
LENGTH, TOP, BOTTOM = 1.08, 0.40, 0.80
rng = np.random.default_rng(25)
col = Image.new("RGBA", (Q, Q), (0, 0, 0, 0)); hgt = Image.new("F", (Q, Q), 0.0)
GREENS = [(84, 104, 44), (70, 92, 38), (98, 112, 50), (60, 82, 36), (110, 112, 52), (76, 96, 46)]
BROWNS = [(128, 82, 42), (112, 72, 38), (138, 100, 52), (98, 66, 38)]


def leaf(L, W):
    """an oak leaf's outline, stem at 0,0, tip at (0, L): lobes left and right"""
    n = 90
    t = np.linspace(0, 1, n)
    env = np.sin(np.pi * t ** .80) ** .8 * (1 - .25 * t)
    lob = 1 - .40 * np.abs(np.sin(t * np.pi * 4.6 + .4)) ** 2.2
    r = W / 2 * env * lob * (1 + .05 * rng.standard_normal(n)) + .0012
    l = W / 2 * env * np.roll(lob, 2) * (1 + .05 * rng.standard_normal(n)) + .0012
    return np.concatenate([np.stack([r, t * L], 1), np.stack([-l, t * L], 1)[::-1]])


def wide(v):
    return TOP + (BOTTOM - TOP) * v ** .8


def put(u, v, size, turn, base, level):
    sx, sy = Q / wide(min(max(v, 0), 1)), Q / LENGTH         # pixels a metre
    c, s = math.cos(turn), math.sin(turn)
    W = size * rng.uniform(.52, .66)
    pts = leaf(size, W)
    at = np.array([u * Q, v * Q])
    f = lambda p: [(at[0] + (x * c - y * s) * sx, at[1] + (x * s + y * c) * sy) for x, y in p]
    out = f(pts)
    xs, ys = [p[0] for p in out], [p[1] for p in out]
    box = (int(min(xs)) - 14, int(min(ys)) - 14, int(max(xs)) + 14, int(max(ys)) + 14)
    w, h = box[2] - box[0], box[3] - box[1]
    loc = lambda ps: [(x - box[0], y - box[1]) for x, y in ps]
    mask = Image.new("L", (w, h), 0); ImageDraw.Draw(mask).polygon(loc(out), fill=255)
    shade = mask.filter(ImageFilter.GaussianBlur(7)).point(lambda a: int(a * .60))
    dark = Image.new("RGBA", (w, h), (14, 16, 8, 0)); dark.putalpha(shade)
    under = col.crop(box); keep = under.getchannel("A")       # the shadow falls on leaves only, never on the open air
    sh = Image.alpha_composite(under, dark); sh.putalpha(keep); col.paste(sh, box[:2])
    a = np.asarray(mask, float) / 255
    yy, xx = np.mgrid[0:h, 0:w]
    X, Y = (xx + box[0] - at[0]) / sx, (yy + box[1] - at[1]) / sy
    lx, ly = X * c + Y * s, -X * s + Y * c                    # back on the leaf
    edge = np.asarray(mask.filter(ImageFilter.GaussianBlur(5)), float) / 255
    vein = np.exp(-(lx / (.0016 * (1.4 - np.clip(ly / size, 0, 1)))) ** 2)
    side = ((ly - np.abs(lx) * .85) / size * 6.5) % 1
    vein = np.maximum(vein, .6 * np.exp(-((side - .5) / .06) ** 2) * (np.abs(lx) > .001))
    k = (.70 + .42 * edge) * (1 + .10 * np.sin(ly * 90 + u * 50)) * (.86 + .22 * np.clip(ly / size, 0, 1))
    rgb = np.array(base, float)[None, None] * k[..., None]
    rgb = rgb * (1 - .42 * vein[..., None]) + np.array((176, 170, 104.)) * (.42 * vein[..., None])
    rim = np.clip((1 - edge) * 1.7, 0, 1) * a; rgb = rgb * (1 - .22 * rim[..., None]) + np.array((150, 132, 70.)) * (.22 * rim[..., None])
    im = Image.fromarray(np.dstack([np.clip(rgb, 0, 255), a * 255]).astype(np.uint8), "RGBA")
    part = col.crop(box); col.paste(Image.alpha_composite(part, im), box[:2])
    H = np.asarray(hgt.crop(box)).copy()
    mine = level + .55 * edge + .22 * np.clip(ly / size, 0, 1) - .16 * vein + .10 * np.sin(np.clip(np.abs(lx) / (W / 2), 0, 1) * 3)
    hgt.paste(Image.fromarray(np.where(a > .5, mine, H).astype(np.float32)), box[:2])


# the moss under the leaves, down to where the last row hangs
base = np.zeros((Q, Q, 4), np.uint8); base[: int(.86 * Q)] = (46, 54, 26, 255); col = Image.fromarray(base, "RGBA")
rows = 17
for r in range(rows, -1, -1):                                 # from the hem up: each row lies over the one below
    v = -.03 + r * .865 / rows
    big = .105 + .05 * (r / rows)
    n = int(wide(max(v, 0)) / (big * .40)) + 2
    for i in rng.permutation(n):
        u = (i + .5 + .5 * (r % 2) + rng.uniform(-.22, .22)) / n - .25 / n
        low = r / rows
        brown = rng.random() < .10 + .42 * low ** 2.2
        c = (BROWNS if brown else GREENS)[rng.integers(4 if brown else 6)]
        c = tuple(np.array(c) * rng.uniform(.82, 1.16))
        put(u, v + rng.uniform(-.008, .008), big * rng.uniform(.88, 1.18), rng.uniform(-.24, .24) - (u - .5) * .25, c, rng.uniform(-.06, .06))
im = col.resize((S, S), Image.LANCZOS); a = np.asarray(im).copy(); f = a[..., :3].astype(float); m = f.mean(-1, keepdims=True); a[..., :3] = np.clip((m + (f - m) * .82) * .92, 0, 255)
a[..., 3] = np.where(a[..., 3] > 127, 255, 0)
solid = a[..., 3] > 0                                          # colour spread under the cut-out, so no dark rim in the small levels
fill = np.asarray(Image.fromarray(np.where(solid[..., None], a[..., :3], (80, 74, 40)).astype(np.uint8))); a[..., :3] = fill
Image.fromarray(a, "RGBA").save(os.path.join(OUT, "base_color.png"))
h = np.asarray(hgt.resize((S, S), Image.BOX), float)
gy, gx = np.gradient(h); nx, ny = -gx * 3.2, gy * 3.2; l = np.sqrt(nx ** 2 + ny ** 2 + 1)
Image.fromarray(((np.dstack([nx / l, ny / l, 1 / l]) * .5 + .5) * 255).astype(np.uint8)).save(os.path.join(OUT, "normal.png"))
Image.new("RGB", (S, S), (0, 0, 0)).save(os.path.join(OUT, "metallic.png"))
g = np.asarray(im.convert("L"), float) / 255
Image.fromarray((np.clip(.86 - .25 * g, 0, 1) * 255).astype(np.uint8)).convert("RGB").save(os.path.join(OUT, "roughness.png"))
v = Image.new("RGB", (S * 2, S), (120, 130, 145)); v.paste(im, (0, 0), Image.fromarray(a[..., 3])); v.paste(Image.open(os.path.join(OUT, "normal.png")), (S, 0)); v.save(os.path.join(HERE, "work", "cloak_tex.png"))
