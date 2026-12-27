"""grade.py <in png> <out png|jpg> ...pairs: glow round the lights, a little more contrast, darker corners, fine grain (the finish of a film picture)"""
import sys; import numpy as np; from PIL import Image, ImageFilter
for a, b in zip(sys.argv[1::2], sys.argv[2::2]):
    im = Image.open(a).convert("RGB"); x = np.asarray(im, np.float32) / 255; h, w = x.shape[:2]; br = np.clip(x - .62, 0, 1) * 1.5; g = np.zeros_like(x)
    for r, k in ((.004, .5), (.014, .35), (.045, .30)): g += k * np.asarray(Image.fromarray((np.clip(br, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r * w)), np.float32) / 255
    x = 1 - (1 - x) * (1 - np.clip(g, 0, 1) * .8); l = x @ np.array([.21, .72, .07], np.float32); x = x + ((x - .5) * .16 + (l[..., None] - .5) * 0) * (1 - np.abs(2 * x - 1) * .3); x = l[..., None] + (x - l[..., None]) * 1.10
    y, z = np.mgrid[-1:1:h * 1j, -1:1:w * 1j]; x *= (1 - .30 * np.clip((y * y * .7 + z * z) / 1.7, 0, 1) ** 1.6)[..., None]; x += np.random.default_rng(len(a) + hash(a) % 999).normal(0, .010, (h, w, 1)).astype(np.float32); Image.fromarray((np.clip(x, 0, 1) * 255).astype(np.uint8)).save(b, quality=95)
