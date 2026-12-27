"""python steel.py <shape folder> <piece> <weapon>: the blade's patch (place M1) in the working copy of the old picture painted anew: a pale ground bevel, a dark flat, a deep hollow,
so that edge and body part from each other at three metres. u runs from the edge (0) to the back (1), as forge.py lays it. STEEL: ramp = five colours from dark to bright,
t = (u, brightness), rough and metal = (u, value); a weapon that is not in it keeps its picture."""
import os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
bone = dict(ramp=[(34, 25, 18), (78, 58, 36), (118, 92, 58), (170, 142, 98), (222, 200, 156)], t=[(0, .95), (.10, .90), (.225, .78), (.25, .30), (.40, .36), (.555, .30), (.58, .52), (.645, .46), (.67, .10), (.79, .10), (.82, .50), (.93, .42), (1, .36)],
            rough=[(0, .24), (.22, .28), (.26, .46), (.6, .42), (.67, .72), (.79, .72), (.83, .40), (1, .48)], metal=[(.66, 1), (.661, .75), (.80, .75), (.801, 1)])
STEEL = {"glaive": bone, "khopesh": bone,
         "kukri": dict(bone, ramp=[(26, 19, 13), (62, 41, 22), (112, 78, 40), (186, 148, 88), (244, 220, 170)], t=[(0, 1), (.12, .96), (.262, .86), (.285, .20), (.42, .28), (.555, .20), (.58, .52), (.645, .46), (.67, .04), (.79, .04), (.82, .50), (.93, .40), (1, .34)],
                      rough=[(0, .36), (.25, .42), (.29, .44), (.6, .40), (.67, .72), (.79, .72), (.83, .38), (1, .46)]),
         "stagknife": dict(ramp=[(16, 27, 26), (40, 58, 55), (96, 116, 114), (166, 184, 184), (232, 240, 240)], t=[(0, 1), (.12, .96), (.205, .86), (.225, .16), (.31, .26), (.41, .20), (.43, .74), (.452, .68), (.468, .04), (.532, .04), (.548, .68), (.57, .74), (.59, .20), (.69, .26), (.775, .16), (.795, .86), (.88, .96), (1, 1)],
                       rough=[(0, .34), (.21, .40), (.23, .46), (.41, .44), (.43, .32), (.468, .70), (.532, .70), (.57, .32), (.59, .44), (.77, .46), (.79, .40), (1, .34)], metal=[(0, 1)]),
         "darner": dict(ramp=[(4, 18, 15), (10, 56, 42), (28, 118, 80), (160, 200, 124), (240, 242, 196)], t=[(0, 1), (.14, .95), (.255, .84), (.275, .10), (.40, .24), (.56, .44), (.72, .24), (.85, .10), (.87, .55), (1, .62)],
                        rough=[(0, .34), (.26, .38), (.28, .24), (.85, .24), (.87, .36), (1, .40)], metal=[(0, 1)]),
         "sandclaw": dict(ramp=[(22, 11, 7), (66, 32, 16), (132, 72, 32), (206, 152, 86), (246, 226, 180)], t=[(0, 1), (.10, .95), (.225, .80), (.25, .24), (.40, .30), (.555, .16), (.58, .46), (.645, .40), (.67, .03), (.79, .03), (.82, .40), (.93, .26), (1, .20)],
                          rough=[(0, .34), (.23, .36), (.26, .30), (.6, .28), (.67, .6), (.79, .6), (.83, .28), (1, .34)], metal=[(0, 0)])}
d, piece = os.path.join(sys.argv[1], "tex_src", sys.argv[2]), sys.argv[3]
if piece not in STEEL: print("STEEL none for", piece); sys.exit()
R = STEEL[piece]; H = .201 if os.path.isdir(os.path.join(sys.argv[1], "work", "strip")) else 0.0; r = np.random.default_rng(3); im = Image.open(d + "/base_color.png").convert("RGB"); S = im.size[0]
x1, y0 = int(.565 * S), H + (1 - H) * .335; h = int((1 - y0) * S); u = np.clip((np.arange(x1) / S / .56 - .01) / .98, 0, 1)[None]
def cloud(a, b): q = nd.gaussian_filter(r.normal(size=(h, x1)), (a, b), mode="wrap"); return q / q.std()
big, long_, fine = cloud(60, 40), cloud(90, 1.6), cloud(1.2, 1.2); k = lambda p: np.interp(u, *zip(*p))
t = np.clip(k(R["t"]) + .035 * big + .030 * long_ + .012 * fine, 0, 1); ramp = np.array(R["ramp"], float) / 255; c = np.stack([np.interp(t, np.linspace(0, 1, 5), ramp[:, i]) for i in range(3)], -1)
def lay(f, a):
    p = d + "/" + f
    if os.path.exists(p): q = np.asarray(Image.open(p).convert("RGB")).copy(); q[:h, :x1] = (np.clip(np.broadcast_to(a if a.ndim == 3 else a[..., None], (h, x1, 3)), 0, 1) * 255 + .5).astype(np.uint8); Image.fromarray(q).save(p)
for f in ("base_color.png", "base_painted.png"): lay(f, c)
lay("roughness.png", k(R["rough"]) + .04 * big + .03 * long_); lay("metallic.png", np.ones((h, x1)) * k(R["metal"])); lay("normal.png", np.broadcast_to(np.array([.5, .5, 1.]), (h, x1, 3))); print("STEEL", piece)
