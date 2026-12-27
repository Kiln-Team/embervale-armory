"""The Oracle's cloak (python): the folded wings of a luna moth, jade with maroon edges, four lantern eyes, a furred back and two long tails.
-> tex_src/cloak/{base_color,normal,metallic,roughness}.png (base_color with alpha), emissive_linear.npy"""
import os
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "tex_src", "cloak"); os.makedirs(OUT, exist_ok=True)
S, Q = 1024, 2048; yy, xx = np.mgrid[0:Q, 0:Q].astype(float); v, u = yy / Q, xx / Q


def noise(ny, nx, seed): return np.asarray(Image.fromarray(np.random.default_rng(seed).random((ny, nx)).astype(np.float32)).resize((Q, Q), Image.BICUBIC)) - .5
def sm(x, a, b): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
def mix(c, k, col): return c * (1 - k)[..., None] + np.array(col) * k[..., None]


x = np.abs(u - .5) * 2; half = .21 + .20 * v; X, Y = x * half, v * 1.12                                # metres on the cloth, one wing on each side
g, n, dust = noise(26, 26, 1), noise(300, 300, 2), noise(1024, 1024, 3); fold = sm(Y - (.60 + .16 * x + .02 * np.sin(x * 9)), -.004, .004)        # 0 = the fore wing, 1 = the hind wing below it
r1, a1 = np.hypot(X + .02, Y + .03), np.arctan2(X + .02, Y + .03); r2, a2 = np.hypot(X + .02, Y - .30), np.arctan2(X + .02, np.maximum(Y - .30, 1e-3)); r_, a_ = np.where(fold > .5, r2, r1), np.where(fold > .5, a2, a1)
P = np.array([[.20, .46, .38], [.34, .64, .52], [.54, .80, .65], [.78, .92, .76]]); k = np.clip(.42 + .30 * g + .10 * n + .14 * dust + .12 * sm(r_, .2, .8) - .22 * fold * sm(Y - .60 - .16 * x, .10, 0), 0, 1); c = np.stack([np.interp(k, np.linspace(0, 1, 4), P[:, i]) for i in range(3)], -1)
vein = np.exp(-((((a_ * np.where(fold > .5, 10.5, 15.0)) % 1) - .5) / .035) ** 2) * sm(r_, .10, .22); c = c * (1 - .28 * vein)[..., None]
w1 = r1 + .012 * np.sin(a1 * 46) + .02 * g; w2 = r2 + .012 * np.sin(a2 * 40) + .02 * g
for at, wd, a in ((.30, .006, .75), (.325, .003, .5), (.555, .010, .55), (.585, .005, .8)): c = mix(c, a * np.exp(-((w1 - at) / wd) ** 2) * (1 - fold), (.29, .15, .14))
for at, wd, a in ((.36, .008, .55), (.62, .012, .6), (.655, .005, .85)): c = mix(c, a * np.exp(-((w2 - at) / wd) ** 2) * fold, (.29, .15, .14))
c = mix(c, .8 * np.exp(-((Y - (.60 + .16 * x + .02 * np.sin(x * 9))) / .0065) ** 2), (.26, .14, .13)); e = np.zeros((Q, Q, 3)); h = .9 * vein + .25 * dust + .2 * n + .8 * (1 - fold) * 0
for ex, ey, R, tilt in ((.165, .400, .066, .35), (.150, .830, .046, -.3)):
    dx, dy = X - ex, Y - ey; p, q = dx * np.cos(tilt) + dy * np.sin(tilt), -dx * np.sin(tilt) + dy * np.cos(tilt); d = np.hypot(p, q / 1.25) / R + .05 * g; core = 1 - sm(d, .30, .62); pup = np.exp(-((p / (R * .10)) ** 2 + (q / (R * .42)) ** 2))
    c = mix(c, .92 * np.exp(-((d - 1.0) / .13) ** 2), (.17, .09, .10)); c = mix(c, .9 * np.exp(-((d - .74) / .10) ** 2), (.92, .85, .60)); c = mix(c, core, (.97, .76, .34)); c = mix(c, .85 * pup, (.10, .05, .06)); e += np.array([2.2, 1.4, .38]) * (core * (1 - .85 * pup))[..., None]
fur = sm(X, .052 * (1 - sm(v, .10, .62)) + .012, .030 * (1 - sm(v, .10, .62))) * (1 - sm(v, .50, .64)); hair = noise(70, 900, 6); c = c * (1 - fur)[..., None] + (np.array([.80, .73, .60]) * (.72 + .55 * np.clip(hair + .3 * g, -.5, .5) + .1)[..., None]) * fur[..., None]; h = h * (1 - fur) + (1.2 + 1.2 * hair) * fur
ruff = .006 * np.sin(x * 40) + .004 * np.sin(x * 23 + 1); edge = .800 + .165 * np.exp(-((x - .34) / .125) ** 2) - .085 * x ** 3 + ruff - .10 * np.exp(-(x / .07) ** 2); side = .985 - .030 * np.exp(-((v - .60) / .035) ** 2) + .006 * np.sin(v * 70); m = np.minimum((edge - v) * 1.12, (side - x) * half)
c = mix(c, 1 - sm(m, .006, .014), (.36, .18, .16)); c = mix(c, .7 * np.exp(-((m - .020) / .003) ** 2), (.90, .84, .62)); alpha = m > 0
small = lambda q, mode="RGB": np.asarray(Image.fromarray((np.clip(q, 0, 1) * 255).astype(np.uint8), mode).resize((S, S), Image.BOX), float) / 255
c, al = small(c), small(alpha.astype(float), "L") > .5; c = np.where(al[..., None], c, c[al].mean(0))
Image.fromarray((np.dstack([c, al]) * 255).astype(np.uint8), "RGBA").save(os.path.join(OUT, "base_color.png"))
hh = small((h + .6) / 3, "L"); gy, gx = np.gradient(hh); nx, ny = -gx * 2.2, gy * 2.2; l = np.sqrt(nx ** 2 + ny ** 2 + 1)
Image.fromarray(((np.dstack([nx / l, ny / l, 1 / l]) * .5 + .5) * 255).astype(np.uint8)).save(os.path.join(OUT, "normal.png")); np.save(os.path.join(OUT, "emissive_linear.npy"), e[::2, ::2].astype(np.float32))
Image.new("RGB", (S, S), (0, 0, 0)).save(os.path.join(OUT, "metallic.png")); Image.new("RGB", (S, S), (205, 205, 205)).save(os.path.join(OUT, "roughness.png"))
im = Image.composite(Image.fromarray((c * 255).astype(np.uint8)), Image.new("RGB", (S, S), (120, 130, 145)), Image.fromarray((al * 255).astype(np.uint8))); im.resize((620, 1000)).save(os.path.join(HERE, "work", "cloak_tex.png")); print("TEX cloak ok")
