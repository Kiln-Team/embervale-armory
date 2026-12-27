"""python springjaw_n/cloak_light.py : Springjaw's cloak from springjaw_f, made readable on the back in the game's shade: the trap, chains and jaw as pale worn steel (less mirror, more own colour), stitches of light sinew, warmer hides -> springjaw_n_f/tex_src/cloak. Alpha and relief stay"""
import os, shutil
import numpy as np
from PIL import Image
S = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); A, B = (os.path.join(S, "springjaw%s_f" % x, "tex_src", "cloak") for x in ("", "_n")); os.makedirs(B, exist_ok=True)
rd = lambda n: np.asarray(Image.open(os.path.join(A, n + ".png")), np.float32) / 255; b, m, r = rd("base_color"), rd("metallic"), rd("roughness"); m1 = m if m.ndim == 2 else m[..., 0]
sm = lambda x, a, c: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (c - a), 0, 1)); L = b[..., :3] ** 2.2; lum = L @ np.array([.3, .6, .1]); steel = sm(m1, .25, .6); sat = (L.max(-1) - L.min(-1)) / np.maximum(L.max(-1), 1e-4)
thread = sm(lum, .16, .34) * (1 - steel); hide = (1 - steel) * (1 - thread); pale = np.array([.60, .61, .60]); clean = 1 - sm(sat, .35, .7)
S1 = np.clip(L * 1.9 + pale * .34 * clean[..., None], 0, .86); H1 = np.clip(L * 1.55 + np.array([.010, .006, .003]), 0, .5); T1 = np.clip(L * 1.5 + .06, 0, .85); N = S1 * steel[..., None] + H1 * hide[..., None] + T1 * thread[..., None]
o = b.copy(); o[..., :3] = np.clip(N, 0, 1) ** (1 / 2.2); m2 = m * (1 - .62 * (steel if m.ndim == 2 else steel[..., None])); st_ = steel if r.ndim == 2 else steel[..., None]; r2 = np.maximum(r, .46 * st_)
wr = lambda n, a: Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(os.path.join(B, n + ".png")); wr("base_color", o); wr("metallic", m2); wr("roughness", r2); shutil.copyfile(os.path.join(A, "normal.png"), os.path.join(B, "normal.png")); print("CLOAK steel %.0f %%, thread %.1f %%" % (100 * (steel > .5).mean(), 100 * (thread > .5).mean()))
