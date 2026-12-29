"""The long veil's second picture (2026-12-29): python unlithour/cloak_tex2.py <dst folder>. Same cut and uvs. The panel was one dark empty area: now the moon's phases go down its middle in silver thread, thin to full to thin; the full one is the Unlit Hour's own sign, a broken ring with eleven strokes. Stars beside them, a branch on both sides, a violet band with strokes for the hours."""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); DST = sys.argv[1]; T = open(os.path.join(ME, "cloak_tex.py"), encoding="utf8").read(); a = T.index("def own(col, h):"); b = T.index("def finish(d):")
T = T[:a] + '''aa = lambda d, w: t_(d, w + .0007, w - .0004)
def moons():
    """silver 0..1 (thread), pale 0..1 (the lit part of a moon, sewn full), metres"""
    th, lit = np.zeros_like(u), np.zeros_like(u)
    for y0, r, ph in ((.150, .021, -.80), (.226, .026, -.42), (.318, .032, .12), (.604, .032, .12), (.696, .026, -.42), (.772, .021, -.80)):      # ph: where the shadow's edge stands, -1 new to 1 full
        x, y = X_, Y_ - y0; low = y0 > .46; x = -x if low else x; d = np.hypot(x, y); edge = -ph * np.sqrt(np.clip(r * r - y * y, 0, None)); on_ = (d < r) * t_(x - edge, -.0006, .0006); lit = np.maximum(lit, on_ * t_(d, r + .0004, r - .0006)); th = np.maximum(th, aa(np.abs(d - r), .0011))
    x, y = X_, Y_ - .461; d = np.hypot(x, y); w = np.arctan2(x, -y); q = np.mod(w / (2 * np.pi) * 12 + .5, 1) - .5; far_ = np.abs(q) * d * .5236; th = np.maximum(th, np.maximum(aa(np.abs(d - .0660), .0024), aa(np.abs(d - .0590), .0009)) * (np.abs(w) > .20)); th = np.maximum(th, aa(far_, .0019) * (d > .0400) * (d < .0540) * (np.abs(w) > .25)); ray = aa(far_, .0026 * np.clip((.0960 - d) / .024, 0, 1)) * (d > .0715) * (d < .0960); th = np.maximum(th, ray); f_ = np.clip((y + .031) / .052, 0, 1); lit = np.maximum(lit, aa(np.abs(x) - .0112 * np.sin(np.pi * f_ ** 1.5) ** .9, 0.) * (f_ > 0) * (f_ < 1))      # the unlit candle's flame inside it
    for sx, sy, r in ((.052, .188, 1.), (-.060, .262, .7), (.066, .330, .8), (-.050, .375, .55), (.056, .560, .6), (-.068, .600, .9), (.060, .668, .7), (-.050, .735, .6), (.046, .800, .5), (-.054, .165, .5), (0, .862, 1.1)): th = np.maximum(th, aa((np.sqrt(np.abs(X_ - sx)) + np.sqrt(np.abs(Y_ - sy) * .75)) ** 2 - .0215 * r, 0.))
    for sg in (1, -1):                                              # a bare branch up each side, its twigs turned inwards
        base = side_ = wide - .062 - .0045 * np.sin(Y_ * 21); d = sg * X_ - base; on_ = t_(Y_, .10, .13) * t_(hem, .100, .125); th = np.maximum(th, aa(np.abs(d), .0010) * on_); k = np.mod(Y_ / .058 + .25 * sg, 1); th = np.maximum(th, aa(np.abs(d + (k * .024) ** 1.15 * 1.6 * (k < .62)), .0008) * (k < .62) * on_ * (d < 0)); k2 = np.mod(Y_ / .058 + .5 + .25 * sg, 1); th = np.maximum(th, aa(np.abs(d - (k2 * .015) * 1.0), .0008) * (k2 < .55) * on_ * (d > 0)); th = np.maximum(th, aa(np.hypot(d + .0195, (k - .64) * .058), .0022) * on_)
    return th, lit


def own(col, h):
    n, m = noise(26, 5), noise(9, 6); k = np.clip(.5 + .22 * n, 0, 1)[..., None]; tw_ = .5 + .5 * np.sin((X_ + Y_) * 2 * np.pi / .0030); black = np.array([.105, .084, .150]) * (1 - k) + np.array([.145, .116, .205]) * k; black = black * (.90 + .14 * tw_)[..., None]; th, lit = moons(); worn = np.clip(1.05 - .5 * np.clip(m - .35, 0, 1), .45, 1); th = th * worn; stitch = .76 + .24 * np.sin((Y_ + .35 * X_) * 2 * np.pi / .0030)
    black = black * (1 - .45 * t_(np.abs(Y_ - .461), .30, .05) * 0)[..., None]; black = black * (1 - lit)[..., None] + np.array([.70, .68, .76]) * (stitch * (.90 + .10 * n))[..., None] * lit[..., None]; black = black * (1 - th)[..., None] + np.array([.66, .645, .72]) * (.8 + .2 * tw_)[..., None] * th[..., None]
    b = t_(edge_, BAND + .0008, BAND - .0008) * (v > .012); g = np.clip(.5 + .22 * m, 0, 1)[..., None]; violet = np.array([.235, .130, .345]) * (1 - g) + np.array([.300, .180, .420]) * g; run = np.where(side < hem, Y_, X_); st_ = aa(np.abs(np.mod(run / .0190, 1) - .5) * .0190, .0013) * (np.abs(edge_ - .0200) < np.where(np.mod(np.floor(run / .0190), 3) < 1, .0085, .0045)) * worn
    c = black * (1 - b)[..., None] + violet * (.84 + .16 * h)[..., None] * b[..., None]; c = c * (1 - st_ * b)[..., None] + np.array([.50, .47, .58]) * (st_ * b)[..., None]; c = c * (1 - .45 * t_(np.abs(edge_ - BAND - .003), .010, .001) * (edge_ > BAND))[..., None]
    a = np.maximum(np.sqrt(np.clip(1 - ((edge_ - .0040) / .0032) ** 2, 0, 1)), .7 * np.sqrt(np.clip(1 - ((edge_ - BAND) / .0022) ** 2, 0, 1))) * (v > .012); on = (a > .05).astype(float)[..., None]; tw = .72 + .28 * np.sin((X_ + Y_) * 2 * np.pi / .0064); c = c * (1 - on) + np.array([.50, .49, .55]) * (tw * (.55 + .45 * a))[..., None] * on
    own.silver, own.shine = np.maximum(on[..., 0], .45 * np.maximum(th, lit * .8)), np.clip(1 - on[..., 0] - .30 * np.maximum(th, lit), 0, 1); return c, .25 * h + .20 * tw_ + 1.2 * np.maximum(th, lit * (.7 + .3 * stitch)) + .8 * b + 2.2 * a, None


''' + T[b:]
def put(old, new):
    global T
    assert T.count(old) == 1, (T.count(old), old); T = T.replace(old, new)
put('cloak(ME, ', 'cloak(DST, '); put('d = os.path.join(ME, "tex_src", "cloak"); finish(d)', 'd = os.path.join(DST, "tex_src", "cloak"); finish(d)'); T = T[:T.index("    import shutil")] + '    print("TEX veil ok")\n'
exec(compile(T, os.path.join(ME, "cloak_tex.py"), "exec"), {"__name__": "__main__", "__file__": os.path.join(ME, "cloak_tex.py"), "DST": DST})
