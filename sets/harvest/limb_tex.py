"""Paints the Harvest Warden's gloves or boots: limb_tex.py hands|feet -> tex_src/<piece>/*.png"""
import sys
from kit_paint import *  # noqa
from limb_shape import *  # noqa
K = sys.argv[1]; A = Atlas()
TAN = [(84, 54, 30), (134, 92, 54), (170, 124, 78), (196, 154, 106)]; BOOT = [(38, 24, 16), (66, 42, 27), (94, 62, 40), (126, 88, 58)]
for i, r in enumerate((A_, B_)):
    c, ht, ro = leather(r, TAN if K == "hands" else BOOT, 70 + 9 * i); h, w, yy, xx, u, v = size(r)
    if K == "hands":                                        # v runs from the elbow (1) to the finger tips (0)
        c = c * (1 - .38 * smooth(v, .34, .02) * (.6 + .5 * noise(h, w, 14, 14, 75 + i)))[..., None]
        for at in (.60, .965): c, ht = seam(c, ht, (v - at) * h, along=xx, pitch=14, width=2.2)
        if i == 0:
            for at in (.36, .50, .64): c, ht = seam(c, ht, np.where((v > .36) & (v < .50), (u - at) * w, 99), along=yy, pitch=12, width=1.8)
        else:                                               # a sewn-on palm
            d = np.maximum(np.abs(u - .5) * w - .20 * w, np.abs(v - .36) * h - .12 * h); inside = smooth(d, 2, -2); c = c * (1 - .16 * inside)[..., None]; ht = ht + .9 * inside
            c, ht = seam(c, ht, d + 9, along=np.where(np.abs(u - .5) * w > .18 * w, yy, xx), pitch=13, width=2.0)
    else:
        mud = smooth(v, .32, .02) if i == 0 else .35 + .3 * noise(h, w, 30, 30, 77); mud = np.clip(mud * (.7 + .5 * noise(h, w, 20, 20, 78 + i)), 0, .8)
        c = c * (1 - mud[..., None]) + np.array([.30, .22, .145]) * mud[..., None]; ro = ro + .2 * mud
        for at in ((.90, .10) if i == 0 else (.40, .60)): c, ht = seam(c, ht, ((v if i == 0 else v) - at) * h, along=xx, pitch=14, width=2.2)
    A.set(r, c, ht, ro)
c, ht, ro = leather(SOLE, [(26, 18, 13), (44, 31, 22), (62, 45, 32), (84, 64, 46)], 90); A.set(SOLE, c, ht, ro)
c, ht = weave(WRAP, [(120, 98, 66), (160, 136, 98), (188, 166, 128), (208, 190, 154)], 6, 33, .36, .60); A.set(WRAP, c, ht * .7, .93)
rope_(A, ROPE); strand_(A, STRAND); iron_(A, IRON)
A.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "tex_src", K)); print("TEX", K, "ok")
