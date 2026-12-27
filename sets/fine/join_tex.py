"""python fine/join_tex.py <a> <b> <out>: two pieces' pictures side by side, each half as wide (join.py)"""
import os, sys
import numpy as np
from PIL import Image
a, b, out = sys.argv[1:]; os.makedirs(out, exist_ok=True); S = 2048; Image.MAX_IMAGE_PIXELS = None
for f in ("base_color.png", "normal.png", "metallic.png", "roughness.png"):
    s = Image.new("RGB", (S, S)); [s.paste(Image.open(os.path.join(d, f)).convert("RGB").resize((S // 2, S), Image.BOX), (i * S // 2, 0)) for i, d in enumerate((a, b))]; s.save(os.path.join(out, f), compress_level=3)
def glow(d):
    f = os.path.join(d, "emissive_linear.npy")
    if not os.path.exists(f): return np.zeros((S, S // 2, 3), np.float32)
    e = np.load(f).astype(np.float32); return np.stack([np.asarray(Image.fromarray(e[..., i]).resize((S // 2, S), Image.BOX if e.shape[0] >= S else Image.BILINEAR)) for i in range(3)], -1)
e = np.concatenate([glow(a), glow(b)], 1); np.save(os.path.join(out, "emissive_linear.npy"), e); Image.fromarray((np.clip(e[::-1], 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)).save(os.path.join(out, "emissive.png")); print("JOIN pictures ok")
