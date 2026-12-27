"""The Steppe Warden's cape (python): coarse burlap with two sewn patches, wheat ears in golden thread, a frayed cut-out hem.
-> tex_src/cloak/{base_color,normal,metallic,roughness}.png (base_color with alpha)"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "tex_src", "cloak"); os.makedirs(OUT, exist_ok=True)
S, Q = 1024, 2048; rng = np.random.default_rng(21); yy, xx = np.mgrid[0:Q, 0:Q].astype(float); v, u = yy / Q, xx / Q


def noise(n, seed): return np.asarray(Image.fromarray(np.random.default_rng(seed).random((n, n)).astype(np.float32)).resize((Q, Q), Image.BICUBIC)) - .5


P = 14.0; wob = noise(60, 1) * 7; a, b = (xx + wob) / P, (yy + noise(60, 2) * 7) / P; over = ((np.floor(a) + np.floor(b)) % 2) > 0
ta, tb = rng.random(400)[np.floor(a).astype(int) % 400], rng.random(400)[np.floor(b).astype(int) % 400]
h = np.where(over, np.abs(np.sin(np.pi * a)), np.abs(np.sin(np.pi * b))); th = np.where(over, ta, tb)


def cloth(lo, hi, seed): k = np.clip(.5 + .5 * (th - .5) + .45 * noise(9, seed) + .3 * noise(40, seed + 1), 0, 1)[..., None]; return (np.array(lo) * (1 - k) + np.array(hi) * k) * (.50 + .50 * h[..., None])


col = cloth((.44, .39, .30), (.76, .70, .57), 3)
for x0, y0, x1, y1, lo, hi, sd in ((.13, .56, .36, .80, (.24, .08, .045), (.52, .22, .13), 8), (.66, .20, .85, .39, (.34, .24, .13), (.60, .45, .27), 11)):
    d = np.maximum(np.abs(u - (x0 + x1) / 2 + .02 * (v - .5)) - (x1 - x0) / 2, np.abs(v - (y0 + y1) / 2 - .05 * (u - .5)) - (y1 - y0) / 2) * Q; on = d < 0
    col = np.where(on[..., None], cloth(lo, hi, sd), col); h = np.where(on, h * .7 + .5, h); col *= (1 - .45 * np.exp(-(np.maximum(d, 0) / 10) ** 2) * ~on)[..., None]
    st = (np.abs(d + 14) < 26) & (np.abs((np.where(np.abs(u - (x0 + x1) / 2) * (y1 - y0) > np.abs(v - (y0 + y1) / 2) * (x1 - x0), yy, xx) / 46) % 1 - .5) < .11)
    col = np.where(st[..., None], np.array([.86, .78, .60]), col); h = np.where(st, 1.6, h)
im = Image.new("L", (Q, Q), 0); dr = ImageDraw.Draw(im)
for cx, lean in ((.42, -.10), (.50, 0), (.58, .10)):                                # three ears between the shoulders and the hem
    top = .30 if lean == 0 else .36
    for k in np.linspace(0, 1, 60):
        y = .80 - (.80 - top) * k; x = .5 + (cx - .5) * k ** 1.2; dr.ellipse([x * Q - 6, y * Q - 6, x * Q + 6, y * Q + 6], fill=255)
    for i in range(9):
        k = .52 + .48 * i / 8; y = .80 - (.80 - top) * k; x = .5 + (cx - .5) * k ** 1.2
        for s in (-1, 1):
            g = np.linspace(0, 1, 12); px = x + s * (.004 + .026 * np.sin(g * 1.9)) + lean * .05 * g; py = y - .036 * g; w = 13 * np.sin(np.pi * (.12 + .82 * g))
            for q, r_, r in zip(px, py, w): dr.ellipse([q * Q - r, r_ * Q - r, q * Q + r, r_ * Q + r], fill=255)
            dr.line([(px[-1] * Q, py[-1] * Q), ((px[-1] + s * .012) * Q, (py[-1] - .045) * Q)], fill=255, width=5)
dr.line([(.455 * Q, .72 * Q), (.545 * Q, .70 * Q)], fill=255, width=22)
g = np.asarray(im.filter(ImageFilter.GaussianBlur(1.6)), float) / 255 * np.clip(1.15 - 1.3 * np.clip(noise(70, 5) + noise(20, 6), 0, 1), .3, 1); s = .78 + .22 * np.sin((xx + yy) * 2 * np.pi / 9)
col = col * (1 - g[..., None]) + np.array([.60, .22, .12]) * s[..., None] * g[..., None]; h = h * (1 - g) + (1.2 + .4 * s) * g
dirt = np.clip((v - .70) / .30, 0, 1) * np.clip(.7 + 1.2 * noise(16, 7), 0, 1); col = col * (1 - .5 * dirt)[..., None] + np.array([.13, .095, .06]) * (.5 * dirt)[..., None]
fr = np.random.default_rng(9).random(Q // 14 + 1)[(xx / 14).astype(int)]; edge = .93 + .03 * np.sin(u * 21) * np.sin(u * 8.7 + 1); loose = (v < edge + .055 * fr) & (np.abs((xx + wob * 1.6) / 14 % 1 - .5) < .27)
alpha = (v < edge) | loose; col *= np.where(v > edge - .012, .75, 1)[..., None]
small = lambda q, m="RGB": np.asarray(Image.fromarray((np.clip(q, 0, 1) * 255).astype(np.uint8), m).resize((S, S), Image.BOX), float) / 255
c, al = small(col), small(alpha.astype(float), "L") > .5; c = np.where(al[..., None], c, c[al].mean(0))
Image.fromarray((np.dstack([c, al]) * 255).astype(np.uint8), "RGBA").save(os.path.join(OUT, "base_color.png"))
hh = small(h / 1.7, "L"); gy, gx = np.gradient(hh); nx, ny = -gx * 2.6, gy * 2.6; l = np.sqrt(nx ** 2 + ny ** 2 + 1)
Image.fromarray(((np.dstack([nx / l, ny / l, 1 / l]) * .5 + .5) * 255).astype(np.uint8)).save(os.path.join(OUT, "normal.png"))
Image.new("RGB", (S, S), (0, 0, 0)).save(os.path.join(OUT, "metallic.png")); Image.new("RGB", (S, S), (228, 228, 228)).save(os.path.join(OUT, "roughness.png"))
Image.composite(Image.fromarray((c * 255).astype(np.uint8)), Image.new("RGB", (S, S), (120, 130, 145)), Image.fromarray((al * 255).astype(np.uint8))).save(os.path.join(HERE, "work", "cloak_tex.png")); print("TEX cloak ok")
