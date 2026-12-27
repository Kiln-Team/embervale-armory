"""Paints the Harvest Warden's shirt (linen), apron and straps (leather) and the small things on them. -> tex_src/chest/*.png"""
from kit_paint import *  # noqa
from chest_shape import *  # noqa
A = Atlas()
LINEN = [(136, 120, 94), (176, 160, 130), (206, 193, 164), (224, 214, 190)]
HIDE = [(58, 34, 20), (94, 58, 35), (126, 82, 50), (156, 108, 70)]
for i, r in enumerate((TORSO, SLEEVE_L, SLEEVE_R)):
    c, ht = weave(r, LINEN, 5.0, 10 + 7 * i, .34, .70); h, w, yy, xx, u, v = size(r)
    st = np.clip(.5 * noise(h, w, 50, 45, 80 + i) + .15 * noise(h, w, 8, 8, 90 + i), 0, 1)
    low = smooth(v, .30, 0) if i == 0 else smooth(v, .75, 1)                    # earth on the tails and at the cuffs
    c = c * (1 - (.26 * st + .34 * low * (.6 + .4 * st))[..., None] * np.array([.55, .72, .95]))
    if i:                                                                      # a sewn cuff
        for at in (.86, .955): c, ht = seam(c, ht, (v - at) * h, along=xx, thread=(.55, .47, .34))
    A.set(r, c, ht * .55, .92)
c, ht, ro = leather(APRON, HIDE, 60); h, w, yy, xx, u, v = size(APRON)
use_ = np.exp(-((u - .5) / .20) ** 2 - ((v - .42) / .16) ** 2) * (.7 + .3 * noise(h, w, 12, 12, 70)); c = c * (1 - .30 * np.clip(use_, 0, 1))[..., None]
c = c * (1 - .35 * smooth(v, .16, 0) * (.7 + .3 * noise(h, w, 16, 16, 71)))[..., None]
d = np.minimum(np.minimum(u, 1 - u) * w, np.minimum(v, 1 - v) * h)              # pixels from the edge
side = np.minimum(u, 1 - u) * w < np.minimum(v, 1 - v) * h
c, ht = seam(c, ht, d - 26, along=np.where(side, yy, xx), pitch=15, width=2.2)
c *= (.62 + .38 * smooth(d, 0, 12))[..., None]
A.set(APRON, c, ht, ro)
c, ht, ro = leather(STRAP, [(48, 28, 17), (78, 48, 30), (106, 68, 42), (138, 94, 60)], 62); h, w, yy, xx, u, v = size(STRAP)
for at in (.09, .91): c, ht = seam(c, ht, (u - at) * w, along=yy, pitch=15, width=2.0)
A.set(STRAP, c, ht, ro)
c, ht = weave(POUCH, [(92, 80, 50), (128, 112, 74), (156, 140, 98), (180, 164, 122)], 7.0, 31, .36, .55); A.set(POUCH, c, ht * .8, .93)
rope_(A, ROPE); iron_(A, IRON); wood_(A, WOOD); wheat_(A, WHEAT); strand_(A, STRAND)
A.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "tex_src", "chest"))
print("TEX chest ok")
