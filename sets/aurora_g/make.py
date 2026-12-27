"""Blender: the Aurora's gloves: thin white kid, finely quilted over the back, ice crystals in a silver setting on each knuckle, no seam anywhere: thin kid that turns to frost at the finger ends."""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "lapis_g"))
from gloveparts import *  # noqa
SILVER, ICE, TIP, CORD_, PAD, ICE2 = B[:6]
begin(ME, os.path.join(ME, "..", "aurora_fur", "glb", "hands_rigged.glb"), top=.10, less=.90)
shape(lambda c: rolls(c) + gathers(c, -.004, .0016))
P, _ = many(lambda a: rnd(-.004, a, .0010), np.linspace(-np.pi, np.pi, 25)); tube("wrist cord", loop(P), .0017, SILVER, 5, ends=False)
for i in range(4):                                                   # crystals low on the knuckle, the middle one longest, out of a silver claw setting
    p, n = kn(i, .0008, .0045); e = kn(i, .0030, -.0165, (KX[i] + .012) * .20)[0]; d = unit(e - p); n = unit(n - d * n.dot(d)); lathe("setting", [(.0066, -.0012), (.0068, .0014), (.0052, .0024), (.0040, .0022)], p, n, SILVER, 12, sx=.85); s = np.cross(d, n)
    for j, (a, L, r, up) in enumerate(((0, .0215, .0038, .30), (.62, .0150, .0030, .42), (-.62, .0155, .0030, .38), (1.45, .0095, .0026, .70), (-1.45, .0100, .0026, .66))): crystal("ice", p + n * .0002 + (d * math.cos(a) + s * math.sin(a)) * .0012, d * math.cos(a) + s * math.sin(a) + n * up * .45, L, r * 1.08, ICE if j % 2 == 0 else ICE2, 6, .60, seed=i * 7 + j, weight=("at", p))
end()
