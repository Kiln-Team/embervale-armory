"""The ammonite's own numbers: coil.py is read by the shape (coilshield.py) and by the painter, so that ribs, chambers and broken places fall on the same spots."""
import numpy as np
TAU = 2 * np.pi; R0, TURNS, GROW, NRIB = .318, 3.9, .57, 25; C = (.110, -.110)      # the shell's middle (y, z); a: how far back from the mouth, in radians
ALL = TURNS * TAU; A0 = 1.95                                          # where the mouth stands
st = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
Ro = lambda a: R0 * np.exp(-GROW * a / TAU) * (1 + .05 * np.exp(-a / .10))
Ri = lambda a: Ro(a + TAU) * .965
W0, W1, NCH = 1.62, 3.02, 6                                           # the window where the shell is cut open, and its chambers
BROKEN = ((.52, .25, .30, .62), (4.35, .10, .42, .75), (7.9, .0, .55, .8), (5.55, -.35, .24, .45))      # (a, t, half sizes): the outer shell has come off, mother-of-pearl lies bare


def wob(a, t): return .5 * np.sin(a * 9 + 3 * t) + .3 * np.sin(a * 21 - 7 * t + 1) + .2 * np.sin(t * 17 + a * 5)
def window(a, t):
    """1 inside the cut"""
    x = np.minimum((a - W0), (W1 - a)) / .06 + .55 * wob(a * 1.3, t); y = (.74 - np.abs(t - .02)) / .06 + .35 * wob(a, t * 2); return st(np.minimum(x, y), -.35, .35)
def septa(a, t):
    """1 on the walls between the chambers: they bow back in the middle"""
    c = (a - W0) / (W1 - W0) * NCH + .42 * (1 - t ** 2); d = np.abs(c - np.round(c)); return 1 - st(d, .055, .105)
def bare(a, t): return np.max([st(1 - np.hypot((a - a0) / da, (t - t0) / dt) + .22 * wob(a * 2.2, t * 1.7), -.02, .05) for a0, t0, da, dt in BROKEN], 0)
def ribs(a, t):
    """0..1: strong ribs that sweep forward over the back, a second one put in between from the middle outwards"""
    ph = NRIB * a / TAU + .55 * t ** 2 - .30 * np.sin(2.4 * t); r = lambda p: np.clip(.5 + .5 * np.cos(TAU * p), 0, 1) ** 1.5
    return np.maximum(r(ph) * (.55 + .45 * st(t, -.95, -.2)), .85 * r(ph + .5) * st(t, .02, .42)) * st(1 - np.abs(t), .0, .14)
def height(a, t):
    """how far the shell stands over the plate, in metres; wall of a chamber, floor of a chamber, broken place, rib"""
    w = Ro(a) - Ri(a); h0 = .440 * w * np.clip(1 - np.abs(t) ** 2.5, 0, 1) ** .55; h = h0 + .060 * w * ribs(a, t) * (1 - bare(a, t)) * (1 + .6 * np.exp(-a / .06)) - .020 * w * bare(a, t); cut = window(a, t); s = septa(a, t); return h * (1 - cut) + cut * (np.minimum(h0 * .80, .82 * .44 * w) * s + .10 * w * (1 - s))
