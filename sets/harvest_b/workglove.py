"""Blender: sewn work gloves for the farmer sets, over the game's glove: a leather back with darts, a knuckle guard, a strap with a buckle, a turned-down cuff.
t = metres above the wrist along the arm (the hand is below 0), the angle a goes round it (0 = the back of the hand, + towards the thumb)."""
from workboot import *  # noqa
import workboot as WB


def ready():
    """the axis through the glove, from its own points; straps, cuffs and pieces of leather go round it"""
    mw = S.body.matrix_world; P = np.array([mw @ v.co for v in S.body.data.vertices]); P = P[P[:, 0] < 0]; W, U, O, D = (np.array(x) for x in (S.W, S.UP, S.OUT, S.SIDE)); t = (P - W) @ U; T = np.arange(-.115, .216, .010); C = []
    for x in T: q = P[np.abs(t - x) < .009] - W; o, d = q @ O, q @ D; C.append((.5 * (o.min() + o.max()), np.median(d) if x < -.005 else .5 * (d.min() + d.max())))
    C = np.array(C)
    for _ in range(4): C[1:-1] = .5 * C[1:-1] + .25 * (C[2:] + C[:-2])
    tip = np.median((P[t < -.19] - W) @ D); d0 = float(np.interp(.0, T, C[:, 1])); C[:, 1] = np.where(T < 0, d0 + (tip - d0) * T / -.205, d0 * np.clip(1 - T / .04, 0, 1)); C[:, 0] *= np.clip(1 - T / .04, 0, 1)      # the hand: straight from the wrist to the tips of the fingers, the thumb left out; the arm: its own axis
    S.Y, S.X = S.OUT.copy(), S.SIDE.copy(); at_ = lambda x: W + U * x + O * np.interp(x, T, C[:, 0]) + D * np.interp(x, T, C[:, 1]); WB.LIMB_ = NS(at=lambda x: W + U * x, up=U, top=.205, spine=lambda x: (at_(x), O)); S.top = float(t.max()); print("PARTS glove top %.3f, lowest %.3f" % (t.max(), t.min())); return WB.LIMB_


def glove(back, guard, belt, metal_, thread, linen, straw, wheat=0, seed=5, patch=None, buttons=False):
    import hand
    L = ready(); sp = L.spine; hand.body(S.p.L_A, S.p.L_B, S.p.L_SOLE, tips=(.028, .025)); hand.sew(belt, thread)
    for i in range(4): hand.pad(i, .06, .32, .78, guard, off=.0034)
    cut(-.006, lambda x: -.074 + .010 * abs(2 * x - 1) ** 2, lambda k: -.80 - .06 * k, lambda k: .85 + .05 * k, .0030, back, 13, 21, .0026, spine=sp, puff=.0008, part="back")
    for a in (-.42, .0, .42):                                                                                                               # three darts down the back of the hand
        q = [on(x, a * (1 + .25 * i / 9), .0062) for i, x in enumerate(np.linspace(-.016, -.060, 10))]; P, n = np.array([b for b, _ in q]), np.array([d for _, d in q]); tube(P - n * .0010, np.interp(np.arange(10), [0, 2, 7, 9], [.0008, .0021, .0021, .0008]), back, "dart", 6, 9); s_ = np.cross(n, L.up); stitches(P + s_ * .0040, n, thread, .0085, .0050, .0008); stitches(P - s_ * .0040, n, thread, .0085, .0050, .0008)
    cut(lambda x: -.066 - .004 * math.cos((2 * x - 1) * 2), lambda x: -.094 + .006 * abs(2 * x - 1) ** 2, -.82, .84, .0060, guard, 7, 23, .0030, spine=sp, puff=.0024, part="guard")
    for a in (-.66, -.22, .22, .66): b, n = on(-.081, a, .0082); stud(b, n, .0042, metal_, 9)
    for a0, a1, r, o in ((-1.25, 1.30, guard, .0044),): cut(.090, .028, a0, a1, o, r, 9, 23, .0030, spine=sp, puff=.002, part="wrist")               # a stiffer piece over the wrist, the strap over it
    strap(.024, belt, .0085, .0100, .75, metal_, buckle=(.0118, .0112), tail=1.05)
    top = min(S.top, .225); G, D, R = cuff(top + .004, .130, linen, seed=seed, split=-2.2, hang=.005, puff=.010, off=.006, wave=.003); C0 = L.at(top)
    if patch: Q, N1 = cut(.046, .086, -.84, -.16, .0100, patch, 7, 9, .0020, spine=sp, amount=.10, part="patch"); O_ = np.concatenate([Q[0], Q[1:, -1], Q[-1, ::-1][1:], Q[::-1, 0][1:]]); M = np.concatenate([N1[0], N1[1:, -1], N1[-1, ::-1][1:], N1[::-1, 0][1:]]); m = O_.mean(0); [tube(c + unit(c - m) * .0040 * w_ + n * (.0016 * (1 - w_ ** 2)), .0009, thread, "stitch", 4, 40) for c, n in zip(O_[::2], M[::2]) for w_ in (np.linspace(-1, 1, 5)[:, None],)]
    if buttons:
        for x in (.056, .074): b, n = on(x, .95, .0085); lathe([(.0066, -.0012), (.0068, .0010), (.0056, .0020), (.0040, .0014), (0, .0026)], metal_, b, n, 12, "button")
    U = L.up; r_of = lambda a: R[int(((a + 2.2 + np.pi) % TAU) / TAU * 60)] - .002
    for i in range(18): a = rng.normal(-.4, 1.3); d = np.array(S.Y) * math.cos(a) + np.array(S.X) * math.sin(a); g = unit(U + d * rng.normal(.18, .14) + rng.normal(size=3) * .12); x = np.linspace(0, 1, 5)[:, None]; tube(C0 + d * r_of(a) - U * .02 + g * (.022 + rng.uniform(.014, .036)) * x + d * .006 * x ** 2, rng.uniform(.0011, .0016), straw, "straw", 4, 5)
    for a, ln in ((-.55, .072), (-.25, .086))[:wheat]: d = np.array(S.Y) * math.cos(a) + np.array(S.X) * math.sin(a); x = np.linspace(0, 1, 16)[:, None]; ear(C0 + d * r_of(a) - U * .03 + unit(U + d * .28) * ln * x + d * .014 * x ** 2, .85, straw, 7, .034)
    tally(); end()
