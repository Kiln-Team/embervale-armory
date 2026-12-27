"""The picture on the plate, drawn once in cobalt: a crane over water, hills, a tower, a pine; a border of leaves on the flange. -> an array 0 (white) .. 1 (deep blue), y to the right, z up, -R..R"""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
N = 3000
def draw():
    q = np.random.default_rng(5); T = 2 * np.pi; acc = np.zeros((N, N), np.float32); R_ = N / 2; XY = lambda P: [((x + 1) * R_, (1 - y) * R_) for x, y in P]
    def lay(f, k, blur=0):
        nonlocal acc
        im = Image.new("L", (N, N)); f(ImageDraw.Draw(im)); im = im.filter(ImageFilter.GaussianBlur(blur)) if blur else im; a = np.asarray(im, np.float32) / 255 * k; acc = np.maximum(acc, a) if np.isscalar(k) else acc
    def cover(f, v=0.):
        nonlocal acc
        im = Image.new("L", (N, N)); f(ImageDraw.Draw(im)); a = np.asarray(im.filter(ImageFilter.GaussianBlur(1.2)), np.float32) / 255; acc = acc * (1 - a) + v * a
    def stroke(d, P, w0, w1=None):
        P = np.asarray(P, float); n = len(P); w = np.interp(np.linspace(0, 1, n), [0, .5, 1], [w0 * .4, w0, (w1 if w1 is not None else w0 * .2)])
        for i in range(n - 1): a, b = XY(P[i:i + 2]); r = w[i] * R_; d.line([a, b], fill=255, width=max(int(2 * r), 1)); d.ellipse([a[0] - r, a[1] - r, a[0] + r, a[1] + r], fill=255)
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32); X, Y = xx / R_ - 1, 1 - yy / R_; ridge = lambda x, a, s, ph: sum(a / 2 ** i * np.sin(x * s * 2 ** i * 1.13 + ph * (i + 1) ** 1.3) for i in range(6))
    # the sun, hills in three washes, each paler towards its foot
    sun = np.hypot(X + .06, Y - .30); acc = np.maximum(acc, .30 * (np.abs(sun - .115) < .004)); acc = np.maximum(acc, .13 * np.clip((sun < .113) * (1 - (Y - .20) / .3), 0, 1))
    for y0, a, s, ph, k, foot in ((.13, .10, 5.0, .4, .34, .24), (.02, .11, 4.2, 2.6, .60, .22), (-.10, .07, 6.5, 4.1, .90, .16)):
        top = y0 + ridge(X, a, s, ph) + (.10 * np.exp(-((X - .32) / .12) ** 2) if k < .5 else .12 * np.exp(-((X + .33) / .15) ** 2) if k < .8 else 0); m = Y < top; acc = np.where(m, 0, acc); g = np.clip(1 - (top - Y) / foot, 0, 1); hat = .5 + .5 * np.sin((X * 90 + (top - Y) * 60 + 3 * np.sin(X * 31))); acc = np.where(m, k * (g ** 1.5 * (.65 + .35 * hat * (g > .15)) + .75 * ((top - Y) < .006)), acc)
    sea = Y < -.17; acc = np.where(sea, 0, acc)
    def waves(d):
        for i in range(46): y = -.19 - .36 * (i / 46) ** 1.3; x = q.uniform(-.52, .5); w = q.uniform(.05, .20) * (1 + i / 46); t = np.linspace(0, 1, 24); stroke(d, np.c_[x + w * t, y + .004 * np.sin(t * 14 + i)], .0024)
    lay(waves, .62)
    def rocks(d): t = np.linspace(0, T, 60); [d.polygon(XY(np.c_[x + a * np.cos(t) * (1 + .12 * np.sin(5 * t)), y + b * np.maximum(np.sin(t), -.15) * (1 + .2 * np.sin(3 * t + 1))]), fill=255) for x, y, a, b in ((.30, -.30, .13, .055), (.40, -.31, .07, .09))]
    lay(rocks, .72, 3)
    def tower(d):
        x0, y0 = .335, -.235
        for i in range(5): w = .066 - .009 * i; y = y0 + .056 * i; d.polygon(XY([(x0 - w * .62, y), (x0 + w * .62, y), (x0 + w * .58, y + .036), (x0 - w * .58, y + .036)]), fill=130); t = np.linspace(-1, 1, 15); d.polygon(XY(np.r_[np.c_[x0 + t * w * 1.25, y + .036 + .016 * np.abs(t) ** 2.2], np.c_[x0 + t[::-1] * w * .55, y + .056 + 0 * t]]), fill=255); d.line(XY([(x0 - w * .2, y), (x0 - w * .2, y + .036)]), fill=255, width=5); d.line(XY([(x0 + w * .2, y), (x0 + w * .2, y + .036)]), fill=255, width=5)
        stroke(d, [(x0, y0 + .28), (x0, y0 + .34)], .003)
    cover(tower); lay(tower, .92)
    def boat(d): t = np.linspace(-1, 1, 20); d.polygon(XY(np.r_[np.c_[-.10 + .075 * t, -.335 + .020 * t ** 2], np.c_[-.10 + .055 * t[::-1], -.352 + 0 * t]]), fill=255); d.polygon(XY([(-.10, -.325), (-.10, -.215), (-.045, -.300)]), fill=120); stroke(d, [(-.10, -.33), (-.10, -.205)], .0025)
    cover(lambda d: d.ellipse([(1 - .20) * R_, (1 + .19) * R_, (1 + .0) * R_, (1 + .37) * R_], fill=255)); lay(boat, .9)
    # the crane, large, in front of the hills: white body with a blue line round it, dark wing ends
    def crane(cx, cy, s, fl=1):
        J = lambda P: [(cx + fl * x * s, cy + y * s) for x, y in P]; cv = lambda P, n=50: (lambda p: np.stack([np.interp(np.linspace(0, len(p) - 1, n), np.arange(len(p)), p[:, i]) for i in (0, 1)], -1))(sm(P)); 
        def sm(P):
            P = np.asarray(P, float)
            for _ in range(3): Q = np.empty((2 * len(P) - 2, 2)); Q[0::2] = .75 * P[:-1] + .25 * P[1:]; Q[1::2] = .25 * P[:-1] + .75 * P[1:]; P = np.r_[P[:1], Q, P[-1:]]
            return P
        body = sm([(-.34, -.02), (-.18, .10), (.05, .10), (.24, .05), (.12, -.06), (-.12, -.09), (-.34, -.02)]); neck = sm([(.18, .05), (.36, .06), (.44, .16), (.58, .17), (.66, .20)]); w1 = sm([(.10, .06), (.02, .35), (-.16, .62), (-.42, .80), (-.40, .55), (-.32, .30), (-.18, .05)]); w2 = sm([(.16, .08), (.28, .38), (.24, .66), (.10, .92), (.03, .62), (-.02, .34), (.02, .06)])
        for w in (w2, w1): cover(lambda d: d.polygon(XY(J(w)), fill=255)); lay(lambda d: stroke(d, J(np.r_[w, w[:1]]), .0036), .95)
        def feathers(d):
            for w, a, b in ((w1, (-.42, .80), (-.18, .05)), (w2, (.10, .92), (.02, .06))):
                for t in np.linspace(.02, .95, 13): e = np.array(a) * (1 - t) + np.array(b) * t; r = np.array((.10, .06) if w is w1 else (.16, .08)); d.polygon(XY(J([e + (0, .025), e + (r - e) * .34, e - (0, .022)])), fill=255) if t < .72 else stroke(d, J([e, e + (r - e) * .4]), .0024)
        lay(feathers, .98); cover(lambda d: (d.polygon(XY(J(body)), fill=255), stroke(d, J(neck), .030 * s, .022 * s))); lay(lambda d: stroke(d, J(np.r_[body, body[:1]]), .0036), .95); lay(lambda d: (stroke(d, J(neck + (0, .030)), .0032), stroke(d, J(neck - (0, .030)), .0032), stroke(d, J([(.64, .20), (.86, .22)]), .010 * s + .001), d.ellipse([*XY(J([(.60, .245)]))[0], *XY(J([(.60, .245)]))[0]], fill=255)), .95); lay(lambda d: stroke(d, J(neck[-7:] + (0, .02)), .020 * s), .8); lay(lambda d: [stroke(d, J(sm([(-.30, -.02 - y), (-.55, -.06 - y), (-.85, -.05 - 1.6 * y)])), .0045) for y in (0, .035)] + [stroke(d, J(sm([(-.20, .03 * y), (-.34, .04 * y - .01), (-.44, .07 * y - .02)])), .0050) for y in (-1, 0, 1, 2)], .95)
    crane(-.05, .10, .40); crane(.24, .36, .13)
    def pine(d):
        B = [[(-.56, -.36), (-.50, -.10), (-.44, .06), (-.47, .24)], [(-.46, .02), (-.34, .05), (-.24, .03)], [(-.45, .12), (-.36, .20), (-.28, .21)], [(-.51, -.12), (-.42, -.16), (-.30, -.14)]]; [stroke(d, [(np.interp(t, range(len(b)), [x[0] for x in b]) + .006 * np.sin(t * 9), np.interp(t, range(len(b)), [x[1] for x in b])) for t in np.linspace(0, len(b) - 1, 40)], .012 if i == 0 else .006) for i, b in enumerate(B)]
        for x, y, r in ((-.24, .04, .055), (-.31, .075, .05), (-.28, .22, .05), (-.36, .225, .05), (-.47, .27, .06), (-.41, .30, .045), (-.30, -.13, .05), (-.37, -.13, .045), (-.52, .14, .045)):
            for a in np.linspace(-.25, np.pi + .25, 27): L = r * q.uniform(.75, 1.05); d.line(XY([(x, y), (x + L * np.cos(a), y + .62 * L * np.sin(a))]), fill=255, width=5)
    lay(pine, .95); rr = np.hypot(X, Y); an = np.arctan2(X, Y); acc = np.where(rr > .555, 0, acc); acc = np.maximum(acc, .95 * (np.abs(rr - .562) < .0065)); acc = np.maximum(acc, .8 * (np.abs(rr - .580) < .0022))
    # the flange: a band of keys, six sprays of peony between waves of leaves
    k = an * 30 / T * 2; f = np.modf(k + 60)[0]; g = (rr - .605) / .034; key = (np.abs(g - .5) < .5) & ((np.minimum(np.abs(g - .02), np.abs(g - .98)) < .07) | ((np.abs(f - .12) < .05) & (g < .8)) | ((np.abs(g - .76) < .07) & (f > .12) & (f < .82)) | ((np.abs(f - .80) < .05) & (g > .28) & (g < .8)) | ((np.abs(g - .32) < .07) & (f > .42) & (f < .82))); acc = np.maximum(acc, .85 * key)
    def sprays(d):
        P = lambda a, r: (r * np.sin(a), r * np.cos(a)); vine = lambda a: .772 + .048 * np.sin(a * 9); a = np.linspace(0, T, 900); [d.line(XY([P(a[i], vine(a[i])), P(a[i + 1], vine(a[i + 1]))]), fill=255, width=9) for i in range(899)]
        for i in range(54):
            b = T * (i + .5) / 54; s = 1 if i % 2 else -1; c = np.array(P(b, vine(b))); u_ = np.array([np.sin(b), np.cos(b)]); t_ = np.array([np.cos(b), -np.sin(b)]); dr = u_ * s * .8 + t_ * .75; dr /= np.linalg.norm(dr); sd = np.array([-dr[1], dr[0]]); L = .066; t = np.linspace(0, 1, 14); w = .017 * np.sin(np.pi * t ** .8); m = c + np.outer(t * L, dr) + np.outer(.010 * np.sin(t * 3), sd); d.polygon(XY(np.r_[m + sd * w[:, None], (m - sd * w[:, None])[::-1]]), fill=170); d.line(XY(m), fill=255, width=5); d.line(XY(m + sd * w[:, None]), fill=255, width=5)
    lay(sprays, .9)
    for i in range(9):
        b = T * (i + .25) / 9; c = .772 * np.array([np.sin(b), np.cos(b)]) + .048 * np.array([np.sin(b), np.cos(b)]) * np.sin(b * 9)
        for r, m, v in ((.082, 9, .20), (.060, 8, .42), (.040, 6, .66), (.020, 5, .95)):
            for j in range(m): a = T * j / m + r * 20; t = np.linspace(0, T, 24); pc = c + r * .56 * np.array([np.cos(a), np.sin(a)]); R2 = r * .46; pts = np.c_[pc[0] + R2 * np.cos(t), pc[1] + R2 * np.sin(t)]; cover(lambda d: d.polygon(XY(pts), fill=255), v * .55); lay(lambda d: d.line(XY(np.r_[pts, pts[:1]]), fill=255, width=4), .92)
    for r, w, v in ((.925, .0035, .9), (.945, .0090, .95), (.965, .0025, .8)): acc = np.maximum(acc, v * (np.abs(rr - r) < w))
    return acc[::-1].copy()
if __name__ == "__main__":
    import sys; A = draw(); Image.fromarray((255 - 215 * A[::-1]).astype(np.uint8)).resize((1000, 1000)).save(sys.argv[1])
