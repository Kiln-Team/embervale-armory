"""What the two bows share: the limb's line and size (as before), its three layers, lashings, the grip, the string exactly as before. bows.py is for dunebow.py and fenbow.py"""
from more import *  # noqa
from kit3 import leafy
bl = lambda P: np.stack([P[..., 0], -P[..., 2], P[..., 1]], -1)      # the game bow's frame: y along it, z to the archer -> Blender


class Bow:
    def __init__(b, zk, wd, th, end=.722):
        yk = [0, .06, .12, .20, .30, .40, .50, .58, .64, .69, .735, .775, .80]; b.y = np.concatenate([np.linspace(0, .60, 30), np.linspace(.615, .80, 18)]); z = np.interp(b.y, yk, zk)
        for _ in range(6): z[1:-1] = .5 * z[1:-1] + .25 * (z[:-2] + z[2:])
        b.z = z; k = [0, .07, .10, .16, .45, .66, .76, .80]; b.wd, b.th = np.interp(b.y, k, wd), np.interp(b.y, k, th); b.end = end
    def side(b, sd):
        b.sd = sd; b.C = bl(np.stack([0 * b.y, sd * b.y, b.z], -1)); b.T = unit(np.gradient(b.C, axis=0)); e = np.cross(b.T, X_); b.E = e * np.sign(e[:, 1:2] + 1e-9)      # E: away from the archer
    def at(b, y): f = lambda M: np.stack([np.interp(y, b.y, M[:, i]) for i in range(3)], -1); return f(b.C), unit(f(b.T)), unit(f(b.E)), np.interp(y, b.y, b.wd), np.interp(y, b.y, b.th)
    def layers(b, belly, core, back_, y0=.075):
        """horn to the archer, wood in the middle, the third on the back: each a strip of its own, the wood standing a little proud"""
        y = np.linspace(y0, b.end, 44); c, t, e, w, h_ = b.at(y); tip = np.interp(y, [b.end - .05, b.end], [1, .8]); X = np.broadcast_to(X_, c.shape)
        for place, off_, half, wide, sec in ((core, 0., .42, 1.0, cham(.10, .4)), (belly, -.71, .32, .90, [(-1, 1), (-1, -.3), (-.62, -1), (.62, -1), (1, -.3), (1, 1)]), (back_, .70, .31, .92, [(-1, -1), (-1, .2), (-.60, 1), (.60, 1), (1, .2), (1, -1)])): sweep(c + e * (h_ * off_)[:, None], X, e, sec, w * wide * tip, h_ * half + .0004, place, "layer")
    def lash(b, y0, turns, r=.0021, step=None, place=None):
        a = np.linspace(0, TAU * turns, int(turns * 18) + 1); y = y0 + (step or r * 2.05) * (a / TAU - turns / 2); c, t, e, w, h_ = b.at(y); co, si = np.cos(a), np.sin(a); f = lambda x: np.sign(x) * np.abs(x) ** .55; rope(c + X_ * ((w + r * .8) * f(co))[:, None] + e * ((h_ * 1.02 + r * .8) * f(si))[:, None], r, 7, place)
    def cuff(b, ys, grow, place, sec=None): y = np.asarray(ys, float); c, t, e, w, h_ = b.at(y); g = np.asarray(grow, float); sweep(c, np.broadcast_to(X_, c.shape), e, sec or cham(.42, .42), w + g, h_ + g, place, "cuff")
    def inlay(b, y0, y1, r, place, n=26):
        y = np.linspace(y0, y1, n); c, t, e, w, h_ = b.at(y)
        for x in (1, -1): sweep(c + X_ * (x * (w * 1.0 + r * .1))[:, None], e, np.broadcast_to(X_ * x, c.shape), cham(.5, .5), np.full(n, r) * np.interp(np.linspace(0, 1, n), [0, .06, .94, 1], [.3, 1, 1, .3]), np.full(n, r * .6), place, "inlay", caps=False)
    def grip(b, place, metal_):
        g = np.linspace(-.080, .080, 97); C = bl(np.stack([0 * g, g, np.interp(np.abs(g), b.y, b.z)], -1)); w = 1 + .075 * np.abs(np.sin((g + .08) * np.pi / .0145)) ** .6; a = np.linspace(0, TAU, 21); s = lambda x: np.sign(x) * np.abs(x) ** .8; G = C[:, None] + X_ * (.0160 * w[:, None] * s(np.cos(a))[None])[..., None] + Y_ * (.0218 * w[:, None] * s(np.sin(a))[None])[..., None] + Z_ * (.0042 * np.sin(a))[None, :, None]; face(G, uvs(place, .02 + .96 * a[None] / TAU, .02 + .96 * np.linspace(0, 1, 97)[:, None]), G - C[:, None], "grip")
    def string(b, zs, yn, place):
        """as it was, point by point"""
        g = np.linspace(-yn, yn, 21); S_ = bl(np.stack([0 * g, g, np.full(21, zs - .012)], -1)); S_[0], S_[-1] = (bl(np.array([0, s * yn, np.interp(yn, b.y, b.z) + .004])) for s in (-1, 1)); tube(S_, .0021, place, "string", 6, 6); q = np.abs(g) < .07; tube(S_[q], .0036, place, "string", 6, 14)
