"""Paints the Moonjelly's gloves."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lapis_g"))
from glovepaint import *  # noqa
c = opened("moonjelly"); DEEP = [(26, 26, 62), (42, 42, 92), (64, 62, 124), (100, 98, 160)]; DARK = [(22, 20, 40), (38, 34, 60), (58, 52, 86), (88, 80, 118)]; VEIL = [(92, 52, 118), (140, 84, 158), (184, 126, 190), (220, 180, 218)]; CY = (150, 232, 240)
two(DEEP, DARK, 0, grain=.35, rough=.42); k = np.zeros(c.size)
for i, F in enumerate(D.F): m = c.f == i; k = np.maximum(k, m * st(c.s, F.L[-1] * .10, F.L[-1] * .85))
mix(k * .72, ramp([(48, 40, 98), (78, 58, 132), (116, 82, 164), (164, 130, 196)], .10 + .55 * k + .25 * fbm(.012, 1)), .30)
folds(.8); gathered(.004); hub = (-.0165, -.0560); d = np.hypot((c.x - hub[0]) * .95, c.t - hub[1]); a = np.arctan2(c.x - hub[0], c.t - hub[1]); q = (c.f < 0) * st(c.n[:, 2], .3, .8) * st(d, .018, .026) * (1 - st(d, .040, .052)); c.col *= (1 - .22 * q * (.5 - .5 * np.cos(a * 14)))[:, None]; mix(np.exp(-(d / .034) ** 2) * .5 * (c.back > 0), ramp(VEIL, .3 + .3 * fbm(.02, 1)))
for i, F in enumerate(D.F):                                          # a row of small lights down the back of each finger
    m = c.f == i; L = F.L[-1]
    for n, s in enumerate(np.linspace(L * .20, L * .60, 4)): e = np.hypot(c.s - s, c.a * .0078); R = .0014 - .00015 * n; q = m * st(R - e, -.0003, .0003); mix(q * .8, CY, .25, 0); c.h += m * np.sqrt(np.clip(1 - (e / R) ** 2, 0, 1)) * .0008; c.e += (q[:, None] * (np.array(CY) / 255) ** 2.2 * .30 + (m * np.exp(-(e / (R * 2.4)) ** 2) * .025)[:, None] * np.array((.3, .8, .9)))
lay()
u, v = uv2(B[0]); k = np.clip(1 - v + .10 * grain2(B[0], 24, 10, 1), 0, 1); q = np.abs(np.sin(u * 18 * np.pi)) ** 5; col = ramp([(206, 158, 204), (150, 104, 176), (92, 76, 152), (84, 128, 176), (164, 212, 226)], k) * (1 - .14 * q)[..., None]; put(B[0], col, -q * .0003, .20, 0, col ** 2.2 * .16)
u, v = uv2(B[1]); k = np.clip(1 - v + .10 * grain2(B[1], 16, 8, 2), 0, 1); q = np.abs(np.sin(u * 26 * np.pi)) ** 6; col = ramp([(50, 42, 98), (92, 64, 140), (160, 100, 168), (206, 150, 196)], k) * (1 - .20 * q)[..., None]; put(B[1], col, -q * .0003, .28, 0, col ** 2.2 * .16)
p_gem(B[2], [(110, 190, 210), (156, 220, 232), (200, 240, 244), (240, 252, 252)], 3, .35, .2, .3); u, v = uv2(B[3]); k = np.clip(1 - v + .08 * grain2(B[3], 20, 20, 4), 0, 1); col = ramp([(48, 42, 96), (84, 62, 134), (132, 92, 168), (170, 150, 204)], k); put(B[3], col, grain2(B[3], 9, 9, 5) * .00005, .26, 0, col ** 2.2 * .12); p_leather(B[4], VEIL[:1] + [(80, 60, 120), (104, 80, 146), (138, 112, 176)], 6, .4); p_gem(B[5], [(110, 76, 146), (154, 110, 178), (190, 150, 202), (222, 196, 226)], 7, .12, .24, .3); p_metal(B[6], [(92, 62, 26), (158, 114, 50), (206, 164, 84), (240, 210, 138)], 8)
save({"B0": "jelly", "B1": "jelly", "B2": "glow", "B3": "jelly", "B4": "hide", "B5": "jelly", "B6": "rim"})
