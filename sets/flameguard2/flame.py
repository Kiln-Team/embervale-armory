"""numpy: the sign of the Flameguard, a bowl with a fire in it, as a height field (make.py beats it into the breast plate, tex.py gilds it and sews it on the tabard).
sign(x, y): metres from the middle of the bowl's lip, y up -> how far inside each point lies (0 = outside), which tongue"""
import numpy as np
W, H = .078, .200                                                    # it reaches so far to both sides, and up


def tongues():
    k = np.linspace(0, 1, 40); T = []
    def add(x0, y0, x1, y1, w, sway, turns=1.0, fat=.30): T.append((np.stack([x0 + (x1 - x0) * k + sway * np.sin(k * np.pi * 2 * turns) * (1 - .35 * k), y0 + (y1 - y0) * k], -1), w * np.interp(k, [0, .06, fat, .62, 1], [.05, .60, 1, .60, 0])))
    add(.002, .006, .006, .196, .0300, .0170, .95, .22); add(-.026, .008, -.050, .136, .0200, -.0135, .80, .24); add(.028, .008, .052, .108, .0190, .0120, .80, .24); add(-.048, .012, -.080, .078, .0125, -.0085, .75, .24); add(.049, .012, .078, .060, .0115, .0080, .75, .24)
    a = np.linspace(-1, 1, 40); T.append((np.stack([.066 * np.sin(a * 1.15) / np.sin(1.15), .006 - .034 * (np.cos(a * 1.15) - np.cos(1.15)) / (1 - np.cos(1.15))], -1), .0085 * (1 - .35 * a ** 2)))      # the bowl
    return T


def sign(x, y):
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)); best, who, second = np.zeros(x.shape), np.full(x.shape, -1), np.zeros(x.shape)
    for i, (C, w) in enumerate(tongues()):
        d = np.full(x.shape, -9.)
        for c, r in zip(C, w): d = np.maximum(d, r - np.hypot(x - c[0], y - c[1]))
        m = d > best; second = np.where(m, best, np.maximum(second, d)); best = np.where(m, d, best); who = np.where(m, i, who)
    return np.where(second > 0, np.minimum(best, (best - second) * .55), best), who             # a groove where two tongues meet


HALF, ZT, ZB, RX, Y0 = 1.10, 1.462, 1.140, .190, 1.268               # the breast plate: half angle, heights, metres for one radian, where the bowl's lip lies
