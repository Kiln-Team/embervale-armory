"""Shapes both shields share: the outline's frame, the back"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); SETS = os.path.join(HERE, ".."); sys.path[:0] = [HERE, os.path.join(SETS, "flameguard_w2")]
from w2 import *  # noqa
from kit3 import shield_back
from kinds_a import KIND
p = NS(**KIND)


def loop(E): E = np.asarray(E, float); E = E[np.r_[True, np.linalg.norm(np.diff(E, axis=0), axis=1) > 1e-5]]; return E if np.linalg.norm(E[0] - E[-1]) < 1e-5 else np.concatenate([E, E[:1]])
def even(E, n): E = loop(E); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(E, axis=0), axis=1))]; return np.stack([ip(np.linspace(0, L[-1], n), L, E[:, i]) for i in range(3)], -1)
def frame(E, a, b, place, sec=None, c=(0, 0)):
    """a hard-edged bar all round the outline: a half its width across, b half its depth along x"""
    T = np.roll(E[:-1], -1, 0) - np.roll(E[:-1], 1, 0); T = unit(np.concatenate([T, T[:1]])); o = unit(np.cross(T, X_)); o = o * np.sign((o * (E - E[:-1].mean(0))).sum(1).mean()); return sweep(E + o * c[0] + X_ * c[1], o, X_, sec or cham(.40, .40), a, b, place, "frame", caps=False)
def back(bx, inside_y, zs, x_, place, rivet_, cz):
    """crossed bars of metal over the planks where the front's bands sit, a plate behind the hand's bar"""
    for z in zs:
        w = inside_y(z); y = np.linspace(w[0], w[1], 15); C = np.stack([bx(y, 0 * y + z) + x_ - .003, y, 0 * y + z], -1); sweep(C, Z_, X_, cham(.16, .5), .0165, .0038, place, "backbar"); [rivet((bx(v, z) + x_ - .0062, v, z), (-1, 0, 0), .0062, rivet_) for v in ip([.05, .28, .5, .72, .95], [0, 1], w)]
