"""Blender: Springjaw, the foot: a riveted box of iron with a gin trap set round the toes, its spring and its pan still on it"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ME, os.path.join(ME, "..", "eclipse_t")]
from toes import *  # noqa
g = shaft("springjaw", ME); p = S.p
F_ = Foot([(-.214, -.212, .046, -.170, .044, .012), (-.206, -.200, .070, -.171, .061, .011), (-.172, -.160, .086, -.172, .071, .011), (-.130, -.116, .103, -.174, .077, .011), (-.086, -.076, .124, -.176, .082, .011), (-.040, -.044, .152, -.176, .080, .011), (.014, -.030, .184, -.172, .077, .011)], arch=.62, box=.66)
jaw, spring = g["jaw"], g["spring"]; P, M, up = ground(F_, p.S4, p.L_SOLE, out=.0070, thick=.016, smooth=6); counter(p.S4, .012)
lame(F_, -.95, 2.3, .0030, p.M1, p.S1, .0032, rows=9, cols=25, thick=.0040, rim_at=0); lame(F_, 2.0, 5.5, .0010, p.S4, None, rows=9, cols=25, thick=.0035, seed=1); lame(F_, 3.9, 5.5, .0060, p.M1, p.S1, .0036, rows=6, cols=25, seed=3)
for u in np.linspace(-.80, .80, 7): c, n = F_.at(2.08, u, .0030); stud(c, n, .0042, p.S1, 7)
U = np.linspace(-1, 1, 27); C, N_ = (np.array(a) for a in zip(*[F_.at(2.95 + .15 * abs(u), u * .97, .0145) for u in U])); a = np.array([F_.at(2.0, u * .92, .012)[0] for u in U]); jaw(C, unit(a - C + N_ * .012), N_, 9, .050, .0100, .0060, ends=.03, seed=3)
E, m = round_toe(P, up, .0150, -.085); K_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(E, axis=0), axis=1))]; K_ /= K_[-1]; X = np.linspace(0, 1, 27); E, m = (np.stack([np.interp(X, K_, q[:, i]) for i in range(3)], -1) for q in (E, m)); m = unit(m)
jaw(E + m * .0110 + Z_ * .002, unit(Z_ + m * .10), m, 9, .040, .0100, .0060, ends=.03, seed=4)
for sd in (1, -1):
    c, n = F_.at(2.95, sd * .80, .0200); lathe([(.0150, -.012), (.0150, .002), (.0125, .0050), (.0070, .0050), (.0060, .0090), (0, .0100)], p.M2, c, n, 14, "disc"); a, b = (F_.at(k, sd * .74, .0170)[0] for k in (3.25, 5.0)); spring(a, b, .0098, .0032, 6)      # the hinge and the spring that shuts the jaws
c, n = F_.at(3.55, 0, .010); lathe([(.0230, -.004), (.0230, .001), (.0210, .0030), (.0150, .0020), (.0135, .0036), (0, .0050)], p.S2, c, n, 20, "disc"); stud(c + n * .0045, n, .0048, p.S1, 8)
quarter(p.S4, strap=p.S3)                  # closes the side between the counter and the toe
close()
