"""Blender (headless): the Storm Crown's bow, made anew: limbs of burnt wood between bronze and steel, bound; along the back two rows of real feathers as on a wing, long ones under short ones; lightning runs
in the limb's side; steel scrolls at the grip, storm stones in claws at the tips. Line, size, grip and string as before. -> storm_n/shape/glb/bow.glb"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wild import *  # noqa
from bows import *  # noqa
begin_(); S.p = NS(S1=p.GOLD, S2=p.TUSK, S3=p.HIDE)
b = Bow([.004, .000, -.012, -.012, .006, .042, .100, .166, .222, .258, .272, .262, .238], [.0145, .0160, .0205, .0200, .0165, .0120, .0092, .0045], [.019, .019, .0230, .0165, .0140, .0112, .0088, .0040])
for sd in (1, -1):
    b.side(sd); b.layers(p.BRONZE, p.HAFT, p.STEEL)
    b.cuff([.074, .078, .084, .097, .110, .116, .120], [-.001, .0022, .0040, .0026, .0040, .0026, -.0002], p.GOLD); b.cuff([.318, .321, .325, .335, .339, .342], [.0002, .0026, .0032, .0032, .0026, .0002], p.GOLD); b.cuff([.548, .551, .555, .565, .569, .572], [.0002, .0024, .0030, .0030, .0024, .0002], p.GOLD); b.cuff([.698, .701, .705, .714, .718, .722], [.0002, .0026, .0034, .0030, .0036, .0004], p.GOLD)
    for y0, m in ((.226, 3), (.440, 3), (.640, 3)): b.lash(y0, m)
    for y0, y1 in ((.130, .212), (.242, .312), (.350, .426), (.456, .540), (.580, .626)): b.inlay(y0, y1, .0011, p.LIGHT, 14)
    # the tip: a claw round a storm stone
    c, t, e, w, h_ = b.at(np.array([.722, .745, .765, .782, .797])); r = np.array([.0090, .0078, .0072, .0080, .0070]); sweep(c, np.broadcast_to(X_, c.shape), e, cham(.4, .4), r, r * 1.05, p.BRONZE, "tip"); c1 = c[-1] + t[-1] * .0095; v = np.linspace(-np.pi / 2, np.pi / 2, 9); lathe([(max(.0120 * math.cos(x), 0), .0120 * math.sin(x)) for x in v], p.CORE, c1, t[-1], 14, "stone")
    for A in np.linspace(0, TAU, 5)[:-1] + .6: o = X_ * math.cos(A) + e[-1] * math.sin(A); v = np.linspace(-1.3, .75, 7); L = c1 + o * (.0128 * np.cos(v))[:, None] + t[-1] * (.0128 * np.sin(v))[:, None]; T1 = unit(np.gradient(L, axis=0)); s = np.cross(t[-1], o); sweep(L, s + 0 * L, np.cross(T1, s), cham(.4, .5), .0032 * ip(np.arange(7), [0, 3, 6], [1.2, 1, .12]), .0017, p.GOLD, "claw", hard=False)
    # the wing
    ys = np.linspace(.128, .690, 15)
    for i, y in enumerate(ys):
        c, t, e, w, h_ = b.at(np.array([y])); f = i / 14; d = t[0] * (.62 + .85 * f) + e[0] * (.80 - .22 * f); x = 1 if i % 2 else -1; plume(c[0] + e[0] * h_[0] * .80 + X_ * x * .0030, d + X_ * x * .035, X_ * x + e[0] * .12, (.205 - .100 * f ** 1.3) * (1 + .05 * math.sin(i * 2)), .0190 - .0068 * f, p.WING, i + 40 * (sd > 0), .05 * x, True)
    for i, y in enumerate(np.linspace(.134, .676, 12)):
        c, t, e, w, h_ = b.at(np.array([y])); f = i / 11
        for x in (1, -1): d = t[0] * (.85 + .75 * f) + e[0] * (.72 - .25 * f); plume(c[0] + e[0] * h_[0] * .72 + X_ * x * (w[0] * .66), d - X_ * x * .02, X_ * x + e[0] * .15, (.092 - .036 * f) * (1 + .07 * math.sin(i * 2.3 + x)), .0132 - .0044 * f, p.FAN, 200 + i * 2 + (x > 0) + 60 * (sd > 0), .10, True)
    y = np.linspace(.125, .690, 34); c, t, e, w, h_ = b.at(y); sweep(c + e * (h_ * 1.02)[:, None], np.broadcast_to(X_, c.shape), e, [(-1, -1), (-1, .1), (-.5, .8), (0, 1.1), (.5, .8), (1, .1), (1, -1)], w * .74, np.full(34, .0030), p.STEEL, "ridge")       # a rail of steel holds the quills
    c, t, e, w, h_ = b.at(np.array([.098])); [scroll(c[0] + X_ * x * (w[0] + .0045) - e[0] * .002, X_ * x, Y_ * sd * 1.0, .0230, .0066, x * sd, p.STEEL, 1.35) for x in (1, -1)]
    for i, (y0, y1) in enumerate(((.125, .315), (.345, .545), (.575, .700))): (c0, *_), (c1, *_) = b.at(np.array([y0])), b.at(np.array([y1])); (_, _, e0, _, h0), (_, _, e1, _, h1) = b.at(np.array([y0])), b.at(np.array([y1])); mid = b.at(np.array([(y0 + y1) / 2])); sag_ = mid[0][0] - (c0[0] + c1[0]) / 2 - mid[2][0] * (mid[4][0] + .010); bolt(c0[0] - e0[0] * h0[0] * .9, c1[0] - e1[0] * h1[0] * .9, .0065, 60 + i + 5 * (sd > 0), .0019, 11, 2, sag_)
b.grip(p.HIDE, p.GOLD); b.string(.262, .69, p.LIGHT)
save(os.path.join(SETS, "storm_n", "shape"), "bow")
