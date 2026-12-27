"""The cloak's pictures (python): dark red wool, a gold hem and a sun with a lion's mane of rays in gold thread, a torn
cut-out lower edge. Writes tex_src/cloak/{base_color,normal,metallic,roughness}.png (base_color with alpha)."""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "tex_src", "cloak"); os.makedirs(OUT, exist_ok=True)
S = 1024; rng = np.random.default_rng(7)
LENGTH, TOP, BOTTOM = 1.18, 0.40, 0.86
v, u = (np.mgrid[0:S, 0:S] + .5) / S
wide = TOP + (BOTTOM - TOP) * v ** .8
x, y = (u - .5) * wide, v * LENGTH                             # metres on the cloth


def noise(cells, seed):
    a = np.random.default_rng(seed).random((cells[0], cells[1]))
    return np.asarray(Image.fromarray((a * 255).astype(np.uint8)).resize((S, S), Image.BICUBIC), dtype=float) / 255 - .5


big, mid, fine = noise((7, 7), 1), noise((40, 40), 2), noise((S // 2, S // 2), 3)
weave = np.sin(x * 2 * np.pi / .004) * np.sin(y * 2 * np.pi / .004)
wool = np.array([0.36, 0.055, 0.045])[None, None] * (1 + .35 * big + .22 * mid + .16 * fine + .05 * weave)[..., None]
dirt = np.clip((v - .72) / .28, 0, 1) * (.75 + 1.2 * mid)
wool = wool * (1 - .55 * np.clip(dirt, 0, 1))[..., None] + np.array([.10, .075, .05]) * (.55 * np.clip(dirt, 0, 1))[..., None]
# gold thread: hem lines down both sides, the sun at the shoulder blades
side = wide / 2 - np.abs(x)
gold = ((side > .012) & (side < .034)) | ((side > .042) & (side < .047))
gold |= (np.abs(side - .064) + np.abs(((y / .05) % 1) - .5) * .05 < .013)     # small diamonds along the border
cx, cy = 0.0, .43; r = np.hypot(x - cx, y - cy); a = np.arctan2(x - cx, -(y - cy))
n = 16; k = (a / (2 * np.pi) * n + .5) % 1; long = (np.floor(a / (2 * np.pi) * n + .5) % 2 == 0)
tip = np.where(long, .185, .135); base = .073
half = .5 * np.clip((tip - r) / (tip - base), 0, 1) ** .8 * .86
ray = (r > base) & (np.abs(k - .5) < half)
spine = ray & (np.abs(k - .5) < .035 * .1 / np.maximum(r, .05))
gold |= ray & ~spine
gold |= (r > .055) & (r < .066) | (r < .046) & (r > .040) | (r < .022)
face = (r < .040) & (r > .022) & (np.abs(((a / (2 * np.pi) * 24) % 1) - .5) < .27); gold |= face
g = np.asarray(Image.fromarray((gold * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.8)), dtype=float) / 255
worn = np.clip(1 - 1.5 * np.clip(noise((90, 90), 5) - .16, 0, 1) * 2 - .5 * np.clip(dirt, 0, 1), .25, 1)
g = g * worn
stitch = .82 + .18 * np.sin((x + y) * 2 * np.pi / .0032)
thread = np.array([0.80, 0.56, 0.24])[None, None] * (stitch * (1 + .25 * mid))[..., None]
col = wool * (1 - g[..., None]) + thread * g[..., None]
# the torn lower edge and a few holes near it
cut = .955 + .05 * np.interp(u, np.linspace(0, 1, 34), rng.random(34) - .5) * 2 + .035 * np.interp(u, np.linspace(0, 1, 120), rng.random(120) - .5) * 2
for c0, d, w in ((.17, .13, .018), (.43, .09, .014), (.71, .16, .02), (.90, .08, .012)):
    cut = np.minimum(cut, 1 - d * np.clip(1 - np.abs(u - c0) / w, 0, 1))
alpha = v < cut
fray = np.clip((cut - v) / .02, 0, 1); col *= (.6 + .4 * fray)[..., None]
Image.fromarray((np.clip(np.dstack([col, alpha]), 0, 1) * 255).astype(np.uint8), "RGBA").save(os.path.join(OUT, "base_color.png"))
h = .55 * g + .10 * weave + .25 * fine + .5 * mid
gy, gx = np.gradient(h); nx, ny, nz = -gx * 1.6, gy * 1.6, np.ones_like(h); l = np.sqrt(nx ** 2 + ny ** 2 + 1)
Image.fromarray(((np.dstack([nx / l, ny / l, nz / l]) * .5 + .5) * 255).astype(np.uint8)).save(os.path.join(OUT, "normal.png"))
Image.fromarray((np.clip(g * .75, 0, 1) * 255).astype(np.uint8)).convert("RGB").save(os.path.join(OUT, "metallic.png"))
Image.fromarray((np.clip(.92 - .45 * g, 0, 1) * 255).astype(np.uint8)).convert("RGB").save(os.path.join(OUT, "roughness.png"))
