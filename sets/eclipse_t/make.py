"""Blender: Eclipse, the foot: a duelist's pointed sabaton of black plate, a black sun on the instep whose rays run out over the toes; the shaft is the set's own"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ME]
from toes import *  # noqa
g = shaft("eclipse", ME); p = S.p; sun = g["sun"]
F_ = Foot([(-.272, -.271, .0225, -.166, .0012, .0205), (-.238, -.232, .044, -.168, .024, .014), (-.196, -.186, .068, -.171, .047, .012), (-.150, -.136, .089, -.173, .066, .011), (-.100, -.088, .114, -.175, .078, .011), (-.045, -.048, .148, -.176, .079, .011), (.012, -.030, .182, -.172, .076, .011)], front=-0.211, keel=.0035)
ground(F_, p.S3, p.L_SOLE, lift=.008)
counter(p.M1, .013, drop=-.020)
V = lambda d: (lambda u: -d * max(1 - abs(u) * 1.25, 0) ** 1.2)            # the front edges run out in a point over the ridge
lame(F_, -.95, 2.35, .0030, p.M1, None, .0026, rows=9, cols=21, seed=1, rim_at=None)
# its gilded point: a cap whose back edge runs up the ridge in a flame
lame(F_, -.95, .55, .0052, p.M2, p.S1, .0024, rows=9, cols=19, seed=2, back=lambda u: .95 * max(1 - abs(u) * 1.25, 0) ** 1.3 - .25 * abs(u), thick=.0040, rim_at=0)
lame(F_, 1.75, 2.85, .0066, p.M1, p.S1, .0030, rows=5, cols=23, seed=3, front=V(.55), back=V(.2), puff=.0015)
lame(F_, 2.75, 5.55, .0105, p.M1, p.S1, .0036, rows=9, cols=23, seed=5, front=V(.95), puff=.0030)      # one great plate over the instep, it carries the sun
c, n = F_.at(3.95, 0, .0205); up = F_.at(4.45, 0)[0] - F_.at(3.45, 0)[0]
sun(c, n, up, .0350, 11, .95, flat=.30)
for i, (u, k1) in enumerate(((-.66, 1.25), (-.40, .95), (-.16, .70), (.16, .70), (.40, .95), (.66, 1.25))): x = np.linspace(0, 1, 13); k = 1.95 - .28 * (1 - abs(u)) + (k1 + .45 - 1.9) * x; line_on(F_, k, u * (1 - .25 * x), .0052, .0030 * np.interp(x, [0, .15, .7, 1], [.5, 1, .7, .12]), p.S5)      # rays of light run out to the point
for sd in (1, -1): c0 = Vector((-.165, .030, .062)); d = np.array(S.X) * sd; b = np.array(c0) + d * ((reach(c0, Vector(d), .13) or .075) + .0100); lathe([(.0225, -.002), (.0225, .0025), (.0200, .0045), (.0185, .0030), (.0110, .0045), (0, .0060)], p.M2, b, d, 24, "disc"); lathe([(.0090, .004), (.0085, .0070), (0, .0085)], p.S5, b, d, 14, "disc")      # the ankle's joint
# flames stand up behind the heel
for i, x in enumerate(np.linspace(-.62, .62, 5)):
    d = np.array(-S.Y * math.cos(x) + S.X * math.sin(x)); c0 = Vector((-.153, .062, .118)); b = np.array(c0) + d * ((reach(c0, Vector(d), .13) or .085) + .016); q = np.linspace(0, 1, 9); L = (.048, .066, .088)[2 - abs(i - 2)]
    leafy(b + Z_ * (L * q)[:, None] + d * (L * .35 * q ** 1.6)[:, None], unit(np.cross(d, Z_)) * (.0110 * np.interp(q, [0, .25, .7, 1], [.8, 1, .5, .03]))[:, None], d, p.M2, "ray", cup=-.10, thick=.0030, cols=5)
quarter(p.M1)                  # closes the side between the counter and the toe
close()
