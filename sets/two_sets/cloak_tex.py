"""The wolf hide's and the spore veil's cloak pictures (python): cloak_tex.py wolfskin|sporecap. Writes
../<set>/tex_src/cloak/{base_color,normal,metallic,roughness}.png, work/cloak_tex.png. Drawn at twice the size."""
import math
import os
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
SET = sys.argv[1]
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", SET); OUT = os.path.join(HERE, "tex_src", "cloak"); os.makedirs(OUT, exist_ok=True)
S, Q = 1024, 2048
rng = np.random.default_rng(44)


def noise(cells, seed):
    g = np.random.default_rng(seed).random((cells, cells)).astype(np.float32)
    return np.asarray(Image.fromarray(g).resize((Q, Q), Image.BICUBIC))


def fur():
    """locks of hair from the hem up, each a tapering wedge: dark along the spine, pale at the sides and tips"""
    col = Image.new("RGBA", (Q, Q), (0, 0, 0, 0)); hgt = Image.new("L", (Q, Q), 0)
    dc, dh = ImageDraw.Draw(col), ImageDraw.Draw(hgt)
    n1, n2 = noise(7, 1), noise(24, 2)
    hem = lambda u: .885 + .055 * math.sin(u * 19 + 1) * math.sin(u * 7.3) - .05 * abs(math.sin(u * 11))
    rows = 150
    for k in range(rows, -1, -1):
        v = k / rows * .93
        for u in np.arange(-.01, 1.01, .0085) + rng.uniform(-.004, .004):
            u = u + rng.uniform(-.004, .004)
            if v > hem(u): continue
            L = rng.uniform(.045, .085) * (1 + .5 * (v > hem(u) - .06)); bend = rng.normal(0, .010) + (u - .5) * .03
            x, y = min(max(int(u * Q), 0), Q - 1), min(int(v * Q), Q - 1)
            spine = math.exp(-((u - .5) / .13) ** 2)
            b = .47 - .20 * spine + .16 * (n1[y, x] - .5) + .12 * (n2[y, x] - .5) + rng.normal(0, .045)
            warm = .5 + .5 * n1[y, x]
            c = np.array([b * (1.0 + .10 * warm), b * (.95 + .02 * warm), b * (.90 - .08 * warm)])
            w = rng.uniform(.0035, .0065)
            for s, (lift, frac) in enumerate(((.62, 1.0), (1.0, .80), (1.22, .45))):    # shadow, hair, lit tip line
                ww = w * (1.5 if s == 0 else 1 if s == 1 else .30)
                pts = [(u - ww, v), (u + ww, v), (u + ww * .5 + bend * .5, v + L * .6 * frac), (u + bend, v + L * frac), (u - ww * .5 + bend * .5, v + L * .6 * frac)]
                pts = [(a * Q, z * Q) for a, z in pts]
                dc.polygon(pts, fill=tuple(int(np.clip(q * lift, 0, 1) * 255) for q in c) + (255,))
                dh.polygon(pts, fill=int(np.clip(70 + 60 * s + rng.normal(0, 18), 0, 255)))
    return col, hgt, 3.0


def veil():
    """torn grey-green gauze: threads, folds, a net of roots thickening to the hem, holes and pale spore caps"""
    yy, xx = np.mgrid[0:Q, 0:Q] / Q
    n1, n2, n3 = noise(6, 3), noise(18, 4), noise(60, 5)
    thread = .5 + .25 * np.sin(xx * 1500) + .25 * np.sin(yy * 1500)
    fold = .5 + .5 * np.sin((xx + .03 * n1) * 52)
    b = .60 + .10 * (n1 - .5) + .10 * (n2 - .5) + .05 * thread + .07 * fold - .10 * yy
    c = np.stack([b * (.90 + .06 * yy), b * (1.0 - .05 * yy), b * (.93 - .12 * yy)], -1)
    col = Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)).convert("RGBA")
    hgt = Image.fromarray((np.clip(.35 + .25 * thread + .25 * fold, 0, 1) * 150).astype(np.uint8))
    dc, dh = ImageDraw.Draw(col), ImageDraw.Draw(hgt)
    for i in range(95):                                       # roots climb from the hem
        u, v, a, w = rng.random(), 1.0, -math.pi / 2 + rng.normal(0, .3), rng.uniform(5, 15)
        for _ in range(int(rng.uniform(40, 190))):
            a = -math.pi / 2 + (a + math.pi / 2) * .93 + rng.normal(0, .22)
            u2, v2 = u + math.cos(a) * .0062, v + math.sin(a) * .0062
            for d, f, g in ((dc, (92, 78, 54, 255), 2), (dh, 200, 0)):
                d.line([(u * Q, v * Q), (u2 * Q, v2 * Q)], fill=f, width=max(1, int(w)))
            u, v, w = u2, v2, w * .988
    for i in range(260):                                      # small caps, more of them low down
        u, v = rng.random(), 1 - abs(rng.normal(0, .33)); r = rng.uniform(12, 40) * (.6 + .6 * v)
        if v < .04: continue
        for k in range(8):
            f = 1 - k / 8; t = np.array([150, 172, 150]) * (.62 + .55 * k / 8)
            dc.ellipse([u * Q - r * f, v * Q - r * f * .75, u * Q + r * f, v * Q + r * f * .75], fill=tuple(int(min(q, 235)) for q in t) + (255,))
            dh.ellipse([u * Q - r * f, v * Q - r * f * .75, u * Q + r * f, v * Q + r * f * .75], fill=int(170 + 85 * k / 8))
    edge = .90 + .06 * np.sin(xx * 23) * np.sin(xx * 9.1 + 1) - .09 * np.abs(np.sin(xx * 17 + 2)) ** 3 + .05 * (n3 - .5)
    hole = (n2 * .6 + n3 * .4) > (1.02 - .36 * np.clip((yy - .45) / .5, 0, 1))
    a = np.where((yy > edge) | hole, 0, 255).astype(np.uint8)
    col.putalpha(Image.fromarray(a))
    return col, hgt, 2.4


col, hgt, k = fur() if SET == "wolfskin" else veil()
im = col.resize((S, S), Image.LANCZOS); a = np.asarray(im).copy(); solid = a[..., 3] > 127
mean = a[..., :3][solid].mean(0)                               # colour under the cut-out, so no dark rim in the small levels
a[..., :3] = np.where(solid[..., None], a[..., :3], mean); a[..., 3] = np.where(solid, 255, 0)
Image.fromarray(a, "RGBA").save(os.path.join(OUT, "base_color.png"))
h = np.asarray(hgt.filter(ImageFilter.GaussianBlur(1.2)).resize((S, S), Image.BOX), float) / 255
gy, gx = np.gradient(h); nx, ny = -gx * k, gy * k; l = np.sqrt(nx ** 2 + ny ** 2 + 1)
Image.fromarray(((np.dstack([nx / l, ny / l, 1 / l]) * .5 + .5) * 255).astype(np.uint8)).save(os.path.join(OUT, "normal.png"))
Image.new("RGB", (S, S), (0, 0, 0)).save(os.path.join(OUT, "metallic.png"))
Image.new("RGB", (S, S), (218, 218, 218)).save(os.path.join(OUT, "roughness.png"))
v = Image.new("RGB", (S * 2, S), (120, 130, 145)); v.paste(im, (0, 0), Image.fromarray(a[..., 3])); v.paste(Image.open(os.path.join(OUT, "normal.png")), (S, 0)); v.save(os.path.join(HERE, "work", "cloak_tex.png"))
