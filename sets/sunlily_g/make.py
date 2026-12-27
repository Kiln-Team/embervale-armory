"""Blender: the Sunlily's gloves: cream kid, golden lily petals laid over the back of the hand in two layers, gilded finger ends drawn to a soft point, an amber stone where the petals spring from."""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "lapis_g"))
from gloveparts import *  # noqa
PET, PET2, GILT, CAPS, AMBER, CORD_, STRAP = B[:7]
begin(ME, os.path.join(ME, "..", "sunlily_fur", "glb", "hands_rigged.glb"), top=.10, less=.40)
shape(lambda c: rolls(c) + gathers(c, .010, .0016)); sewn(CORD_, 1.22); tips(CAPS, GILT, off=.0011, arch=.0085, rim=.0012, rows=10, seg=14, tip=.0045, sharp=2.0, bend=.3)
for i, (kx, kt, w) in enumerate(((-.0660, -.0900, .0158), (.0225, -.1080, .0165), (-.0420, -.1120, .0172), (-.0085, -.1200, .0176))): petal("petal", (-.003 + (kx + .02) * .30, -.006), (kx, kt), w, PET, .0017, .0004 + .0007 * (i > 1) + .0004 * (i == 3), .0040, 7, 9, lift=.0018, rib=GILT, ribr=.0010, widest=.52, power=.72)
for i, (kx, kt, w) in enumerate(((-.0460, -.0690, .0128), (.0090, -.0790, .0132), (-.0200, -.0800, .0138))): petal("petal", (-.002 + (kx + .02) * .20, -.003), (kx, kt), w, PET2, .0017, .0040 + .0008 * (i == 2), .0036, 7, 8, lift=.0022, rib=GILT, ribr=.0009, widest=.50, power=.72)
strap(.010, .0070, STRAP, .0022, nu=26, nv=2)
for t in (.0032, .0168): P, _ = many(lambda a: rnd(t, a, .0022), np.linspace(-np.pi, np.pi, 27)); tube("strap edge", loop(P), .0011, GILT, 5, ends=False)
p, m = rnd(.004, .0, .0045); lathe("setting", [(.0105, -.004), (.0110, .0012), (.0092, .0030), (.0076, .0026)], p, m, GILT, 16); disc("stone", p + m * .0012, m, .0078, .0036, AMBER, 14, .9)
for x in np.linspace(0, TAU, 12, False): s = unit(np.cross(T_, m)); disc("bead", p + (T_ * math.cos(x) + s * math.sin(x)) * .0102 + m * .0012, m, .0014, .0014, GILT, 6, .8, ("at", p))
end()
