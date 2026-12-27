"""Blender: Viper, the foot: the snake's flat head: brows, slit eyes, two fangs over the edge of the sole and a forked tongue; its rattle stands behind"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ME, os.path.join(ME, "..", "eclipse_t")]
from toes import *  # noqa
g = shaft("viper", ME); p = S.p
F_ = Foot([(-.226, -.222, .032, -.170, .028, .012), (-.212, -.202, .050, -.171, .046, .011), (-.176, -.160, .072, -.172, .070, .011), (-.132, -.114, .096, -.174, .084, .011), (-.086, -.074, .121, -.176, .082, .011), (-.040, -.044, .151, -.176, .080, .011), (.014, -.030, .183, -.172, .077, .011)], front=-0.212, arch=.74, box=.80)
P, M, up = ground(F_, p.S3, p.L_SOLE, out=.0050, smooth=4); counter(p.M1, .012)
lame(F_, -.95, 3.55, .0045, p.M1, None, rows=11, cols=27, thick=.0045, front=lambda u: .55 * (1 - abs(u)) ** .7)      # the head, its lip a little over the jaw
lame(F_, -.95, .75, .0020, p.S2, None, rows=5, cols=19, thick=.0035)                          # the pale lower jaw
E = np.array([F_.at(-.95 + .55 * (1 - abs(u)) ** .7, u, .0050)[0] for u in np.linspace(-.97, .97, 25)]); tube(E, .0034, p.M1, "lip", 6, 8)
for i, (a, b, o) in enumerate(((3.35, 4.65, .0095), (4.4, 5.55, .0125))): lame(F_, a, b, o, p.M1, p.S1, .0032, rows=5, cols=23, seed=i + 3, puff=.0020, front=lambda u: -.45 * max(1 - abs(u) * 1.3, 0))
for sd in (1, -1):
    k = np.linspace(3.3, 1.15, 13); C = np.array([F_.at(a, sd * (.50 - .06 * (3.3 - a)), .0085 + .0045 * math.sin(math.pi * x))[0] for a, x in zip(k, np.linspace(0, 1, 13))]); tube(C, .0066 * np.sin(np.linspace(.35, np.pi - .25, 13)) ** .7, p.M1, "brow", 8, 8)      # brows
    c, n = F_.at(2.15, sd * .64, .0065); lathe([(.0115, -.004), (.0110, .0020), (.0070, .0060), (0, .0075)], p.S5, c, n, 14, "stone"); up_ = unit(np.cross(n, S.Y)); tube(np.stack([c + n * .0076 + up_ * x for x in np.linspace(-.0085, .0085, 5)]), .0017 * np.array([.3, 1, 1.2, 1, .3]), p.S3, "slit", 4, 6)
    c, n = F_.at(.45, sd * .30, .0055); stud(c, n, .0030, p.S3, 6)                              # a nostril
    a, n = F_.at(.05, sd * .74, .0070); q = np.linspace(0, 1, 9); tusk(a + n * (.006 * np.sin(q * 3))[:, None] + np.array(S.Y) * (.010 * q)[:, None] - Z_ * (.034 * q)[:, None] + Z_ * .008, .0062, p.S2, p.S1, 8)
q = np.linspace(0, 1, 9); b = np.array([-.170, -.208, .013]); T = b + np.array(S.Y) * (.017 * q)[:, None] + Z_ * (.012 * np.sin(q * 3))[:, None]; tube(T, .0030 * (1 - .4 * q), p.S5, "tongue", 5, 7); [tube(T[-1] + np.stack([sd * .011 * q, -.008 * q, .010 * q], -1), .0018 * (1 - .8 * q), p.S5, "tongue", 4, 7) for sd in (1, -1)]
for i in range(5): b, d = behind(0, .052 + .0155 * i, .0150 + .0045 * i); r = .0125 - .0014 * i; lathe([(r * .55, -.009), (r, -.004), (r * 1.05, .002), (r * .6, .0075)], p.S2, b, Z_ + d * .32, 12, "rattle")
quarter(p.M1)
close()
