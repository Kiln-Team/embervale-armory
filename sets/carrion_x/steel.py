"""python carrion_x/steel.py <shape folder> <piece>: the blade's patch in the working copy of the old picture painted anew: a pale ground bevel, a darker flat, soot in the hollow (u runs from edge to back, see forge.py)"""
import os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
d = os.path.join(sys.argv[1], "tex_src", sys.argv[2]); H = .20; r = np.random.default_rng(3); im = Image.open(d + "/base_color.png").convert("RGB"); S = im.size[0]
x1, y0 = int(.565 * S), H + .001 + (1 - H - .001) * .335; h = int((1 - y0) * S); u = np.clip((np.arange(x1) / S / .56 - .01) / .98, 0, 1)[None]
def cloud(a, b): q = nd.gaussian_filter(r.normal(size=(h, x1)), (a, b), mode="wrap"); return q / q.std()
big, long_, fine = cloud(60, 40), cloud(90, 1.6), cloud(1.2, 1.2); k = lambda *p: np.interp(u, *zip(*p))
t = k((0, .95), (.10, .90), (.225, .78), (.25, .30), (.40, .36), (.555, .30), (.58, .52), (.645, .46), (.67, .10), (.79, .10), (.82, .50), (.93, .42), (1, .36)) + .035 * big + .030 * long_ + .012 * fine
C = np.interp(np.clip(t, 0, 1)[..., None] * 1.0, [0, 1], [0, 1]); ramp = np.array([(34, 25, 18), (78, 58, 36), (118, 92, 58), (170, 142, 98), (222, 200, 156)], float) / 255; c = np.stack([np.interp(C[..., 0], np.linspace(0, 1, 5), ramp[:, i]) for i in range(3)], -1)
def lay(f, a, mode):
    p = d + "/" + f
    if os.path.exists(p): q = np.asarray(Image.open(p).convert("RGB")).copy(); q[:h, :x1] = (np.clip(np.broadcast_to(a if a.ndim == 3 else a[..., None], (h, x1, 3)), 0, 1) * 255 + .5).astype(np.uint8); Image.fromarray(q).save(p)
for f in ("base_color.png", "base_painted.png"): lay(f, c, 0)
lay("roughness.png", k((0, .24), (.22, .28), (.26, .46), (.6, .42), (.67, .72), (.79, .72), (.83, .40), (1, .48)) + .04 * big + .03 * long_, 0); lay("metallic.png", np.ones((h, x1)) * np.where((u > .66) & (u < .80), .75, 1.0), 0); lay("normal.png", np.broadcast_to(np.array([.5, .5, 1.]), (h, x1, 3)), 0); print("STEEL", sys.argv[2])
