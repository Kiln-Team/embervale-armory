"""Blender: the Moth Oracle's gloves: maroon suede, the back furred like a moth's shoulders, below the fur a moth's eye set in brass between two pairs of jade wings, the finger ends dusted with the wings' jade."""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "lapis_g"))
from gloveparts import *  # noqa
FUR_, JADE, IVORY_, EYE, TIP, CORD_, STRAP, BRASS = B
begin(ME, os.path.join(ME, "..", "mothoracle_fur", "glb", "hands_rigged.glb"), top=.12, less=.55)
shape(lambda c: rolls(c) + gathers(c, .012, .0014)); sewn(CORD_, 1.22)
q = np.random.default_rng(8)
for sg in (-1, 1):                                                   # the wings, two on each side, broad and blunt; they spring from under the eye
    x = lambda q: -.0165 + q * sg * (1 if sg > 0 else 1.10)
    petal("wing", (x(.004), -.066), (x(.0165), -.1165 if sg > 0 else -.1110), .0118, JADE, .0014, .0006, .0014, 7, 9, lift=.0018, widest=.66, blunt=.55, rib=CORD_, ribr=.0008); petal("wing", (x(.004), -.060), (x(.0410), -.1010 if sg > 0 else -.0900), .0142, JADE, .0014, .0026, .0016, 7, 9, lift=.0026, widest=.68, blunt=.55, rib=CORD_, ribr=.0009)
c, n = bk(-.0165, -.0640, .0050); lathe("eye ring", [(.0128, -.004), (.0131, .0010), (.0114, .0030), (.0094, .0024)], c, n, BRASS, 18, sx=.82); lathe("eye", [(.0100, .0010), (.0092, .0034), (.0066, .0054), (.0034, .0063), (0, .0065)], c, n, EYE, 18, sx=.82)
for k in range(10): a = TAU * k / 10; s = unit(np.cross(T_, n)); disc("bead", c + (T_ * math.cos(a) + s * .82 * math.sin(a)) * .0131 + n * .0008, n, .0013, .0013, BRASS, 6, .8, ("at", c))
spots = []
for r, t in enumerate(np.linspace(-.0400, .0045, 7)):
    hw = np.interp(t, [-.045, .003], [.034, .0265]); cx = np.interp(t, [-.045, .003], [-.0100, -.0010]); m = 8
    for j in range(m): x = cx + ((j + .5 * (r % 2)) / (m - .5) * 2 - 1) * hw + q.normal() * .0012; spots.append(bk(x, t - .010 * (1 - ((x - cx) / hw) ** 2) * (r < 3) + q.normal() * .0012, .0004))
fur("fur", spots, lambda p: np.array([(p[0] - .0) * 9 * .8, -1, 0]), .0265, .0050, FUR_, 4, 3, lift=.30, bend=.16, rows=3)
strap(.012, .0075, STRAP, .0022, nu=26, nv=2); buckle(.012, .0, BRASS, .0085, .0105, .0014, .0030)
for t in (.0050, .0190): P, _ = many(lambda a: rnd(t, a, .0020), np.linspace(-np.pi, np.pi, 25)); tube("strap edge", loop(P), .0009, BRASS, 4, ends=False)
end()
