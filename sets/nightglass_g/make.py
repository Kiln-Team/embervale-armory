"""Blender: the Nightglass's gloves: black hide with a violet glow in its cuts, a splinter of obsidian along every finger bone and in a fan over the back of the hand, claws of glass on the finger ends."""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "lapis_g"))
from gloveparts import *  # noqa
OBS, CLAW, STEEL, CORD_, STRAP, GLOW, OBS2 = B[:7]
begin(ME, os.path.join(ME, "..", "nightglass_fur", "glb", "hands_rigged.glb"), top=.12, less=.75)
shape(lambda c: rolls(c) + gathers(c, .012, .0012)); sewn(CORD_, 1.25); tips(CLAW, STEEL, off=.0011, arch=.0060, rim=.0013, rows=10, seg=12, tip=.0165, sharp=1.35, bend=.55)
def lie(name, a, b, w, h, place, seed, up=.0, sides=6, soft=False): (p, n), (q, m) = a, b; d = q - p; ln = np.linalg.norm(d); crystal(name, p, d / ln + n * up, ln, w, place, sides, .66, h / w, up=n, seed=seed, weight="skin" if soft else ("at", .5 * (p + q)), root=.62, lean=.25)
for i in range(4):                                                   # the fingers: a broad splinter along each bone
    F = G.F[i].L; one = lambda s, a=0., o=.0012: fin(i, s, a, o); w = (.0082, .0092, .0095, .0090)[i]; lie("splinter", one(.0175, 0, .0026), one(F[1] - .0015, 0, .0018), w, .0056, OBS, 10 + i, soft=True); lie("splinter", one(F[1] + .0085), one(F[2] - .0005), w * .88, .0044, OBS2, 20 + i)
one = lambda s, a=0.: fin(4, s, a, .0006); lie("splinter", one(.0560), one(.0980), .0072, .0052, OBS, 51); lie("splinter", one(.0180), one(.0480), .0068, .0050, OBS2, 52)
for i, (kx, kt) in enumerate(zip(KX, KT)):                           # the back: a long splinter to each knuckle, shorter ones over their roots
    lie("splinter", bk(kx * .62 - .004, -.0520, .0022), bk(kx, kt - .0040, .0030), .0084, .0070, OBS if i % 2 else OBS2, 60 + i)
for i, (x0, t0, x1, t1, w) in enumerate(((-.0270, -.030, -.0440, -.0700, .0074), (-.0130, -.022, -.0190, -.0740, .0086), (.0040, -.027, .0080, -.0700, .0074))): lie("splinter", bk(x0, t0, .0050), bk(x1, t1, .0066), w, .0066, OBS2 if i % 2 else OBS, 70 + i)
for i, (x, t, x1, t1) in enumerate(((-.0310, -.018, -.0560, -.0560), (.0150, -.018, .0230, -.0600), (-.0060, -.012, -.0070, -.0420))): lie("chip", bk(x, t, .0024), bk(x1, t1, .0040 + .004 * (i == 2)), .0052, .0052, OBS, 80 + i)
strap(.012, .0080, STRAP, .0024, nu=26, nv=2)
for t in (.0045, .0195): P, _ = many(lambda a: rnd(t, a, .0022), np.linspace(-np.pi, np.pi, 25)); tube("strap edge", loop(P), .0010, STEEL, 4, ends=False)
p, m, s = buckle(.012, 0, STEEL, .0080, .0105, .0018, .0036, False); crystal("buckle stone", p - T_ * -.0080 + m * .0014, -T_, .0160, .0052, GLOW, 6, .55, .5, up=m, seed=5, weight=("at", p), root=.45)
end()
