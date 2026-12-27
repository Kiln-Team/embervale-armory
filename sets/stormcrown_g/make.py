"""Blender: the Stormcrown gauntlets: rows of storm-blue feathers over the back of the hand, from under which ringed bronze talons run out along the fingers; a bolt of light in the clasp."""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "lapis_g"))
from platekit import *  # noqa
HAND = open_(ME, "stormcrown", twins=("M2",)); under(M2, thick=.0012); wrists(M1, S1, .0014, .0020, .0012, bow=.003)
g = lame_h(-.012, -.1010, .0010, .0010, front=scallop(.0030, 2.0), skew=1.0, droop=.0020, waist=.0030); slab("bed", g, .0010, M1, 0, 7, .0008, seed=3, weight=HAND, us=ku(3), amount=.26)
feathered([(-.1110, 8), (-.0940, 7), (-.0770, 6), (-.0600, 5), (-.0430, 4)], S2, HAND, w=.0090, ln=.040, off=.0030, step=.0014, seed=3, skew=.95)
f = lame_h(-.001, -.0230, .0098, .0018, front=POINT(.0100, 1.5), x0=.0045, x1=-.0045, droop=.002); slab("clasp", f, .0020, M2, 13, 7, .0018, seed=9, weight=HAND, amount=.20); rim(f, "all", .0014, S1, .0014, 17, HAND)
p, n = f(.5, .55); z = np.array([(.0022, .0098), (-.0030, .0002), (.0012, .0004), (-.0022, -.0110), (.0044, .0030), (.0004, .0028), (.0050, .0098)]); s = unit(np.cross(n, T_)); s = s if s[0] > 0 else -s; t = unit(T_ - n * n.dot(T_)); B1_ = p + s * z[:, :1] + t * z[:, 1:] + n * .0058; B0_ = B1_ - n * .0030; add("bolt", np.r_[B1_, B0_], [[0, 1, 2, 5, 6], [2, 3, 4, 5]] if np.cross(B1_[1] - B1_[0], B1_[2] - B1_[1]) @ n > 0 else [[6, 5, 2, 1, 0], [5, 4, 3, 2]], np.full((14, 2), .5) + np.r_[z, z] * 20, S5, HAND); add("bolt side", np.r_[B1_, B0_], outw(np.r_[B1_, B0_], [[i, (i + 1) % 7, (i + 1) % 7 + 7, i + 7] for i in range(7)], np.r_[B1_, B0_] - p), np.full((14, 2), .5) + np.r_[z, z] * 20, S5, HAND)
rings = lambda u, v: .0007 * (math.cos(v * TAU * 2.0) > .55) + .0
fingers(M2, S1, .0012, thick=.0018, crown=.0024, front=BOW(.0022), back=BOW(-.0010), rise=.0010, relief=lambda u, v: .0009 * max(math.cos(v * TAU * 2.0), 0) ** 2, segs=(0, 1), nu=8, nv=9)
claws(M2, S1, .0100, .92, .72, keel=.0022, thick=.0024, dive=.0055)
end()
