"""The mended bell's numbers, for its shape and its painter: profile, chip, cracks. a: the angle round it (0: +x), z along the weapon; the mouth looks to the hand"""
import numpy as np
Z0, Z1 = .475, .690; TAU = 2 * np.pi
_o = np.array([(.475, .1005), (.4785, .1062), (.485, .1085), (.493, .1072), (.503, .1010), (.516, .0932), (.535, .0858), (.560, .0798), (.590, .0752), (.618, .0712), (.640, .0655), (.658, .0565), (.671, .0445), (.680, .0310), (.686, .0170), (.690, .0060)])
zs = np.linspace(Z0, Z1, 400); _r = np.interp(zs, _o[:, 0], _o[:, 1])
for _ in range(14): _r[1:-1] = .25 * _r[:-2] + .5 * _r[1:-1] + .25 * _r[2:]
R = lambda z: np.interp(z, zs, _r)
thick = lambda z: .0052 + .0085 * np.exp(-((np.asarray(z) - .480) / .014) ** 2)
CHIP = .62                                                            # where the lip has lost a piece
def cut(a):
    d = (np.asarray(a, float) - CHIP + np.pi) % TAU - np.pi; x = np.clip(np.abs(d) / .30, 0, 1); return Z0 + np.where(x < 1, .0300 * (1 - x ** 1.7) * (1 + .20 * np.sin(d * 31 + 1) + .10 * np.sin(d * 73)), 0)
_q = np.random.default_rng(4)
def _crack(a0, z0, a1, z1, n=33, amp=.09):
    t = np.linspace(0, 1, n); j = np.interp(t, np.linspace(0, 1, 9), np.r_[0, _q.normal(size=7), 0]); k = np.interp(t, np.linspace(0, 1, 17), np.r_[0, _q.normal(size=15), 0]); return np.stack([a0 + (a1 - a0) * t + amp * (j + .35 * k), z0 + (z1 - z0) * t + .0040 * k], -1)
CRACKS = [_crack(CHIP - .10, .503, CHIP - .55, .672), _crack(CHIP + .16, .498, CHIP + 1.05, .640), _crack(-2.35, .4752, -1.95, .660), _crack(2.75, .4752, 2.30, .625)]
CRACKS += [_crack(*CRACKS[0][15], *CRACKS[1][17], 21, .05), _crack(*CRACKS[2][14], -3.05, .600, 21, .05), _crack(*CRACKS[0][11], -.95, .520, 25, .05)]
