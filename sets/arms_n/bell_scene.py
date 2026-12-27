"""The picture round the bell in cobalt: waves at the lip, hills and water with cranes over them, a border of lappets on the shoulder. -> 0 (white) .. 1 (deep blue); rows: z upwards, columns: the angle from -pi to pi"""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
M = 8600; W, H = int(.490 * M), int(.215 * M)      # points to the metre at the waist
def draw():
    q = np.random.default_rng(8); T = 2 * np.pi; acc = np.zeros((H, W), np.float32); Xp = lambda P: [(W / 2 + x * M, H - y * M) for x, y in P]      # metres round the waist (0: the front), metres over the mouth
    def lay(f, k, blur=0):
        nonlocal acc
        im = Image.new("L", (W, H)); f(ImageDraw.Draw(im)); im = im.filter(ImageFilter.GaussianBlur(blur)) if blur else im; acc = np.maximum(acc, np.asarray(im, np.float32) / 255 * k)
    def cover(f, v=0.):
        nonlocal acc
        im = Image.new("L", (W, H)); f(ImageDraw.Draw(im)); a = np.asarray(im.filter(ImageFilter.GaussianBlur(1.5)), np.float32) / 255; acc = acc * (1 - a) + v * a
    def stroke(d, P, w0, w1=None):
        P = np.asarray(P, float); n = len(P); w = np.interp(np.linspace(0, 1, n), [0, .5, 1], [w0 * .45, w0, (w1 if w1 is not None else w0 * .25)])
        for i in range(n - 1): a, b = Xp(P[i:i + 2]); r = w[i] * M; d.line([a, b], fill=255, width=max(int(2 * r), 1)); d.ellipse([a[0] - r, a[1] - r, a[0] + r, a[1] + r], fill=255)
    def sm(P):
        P = np.asarray(P, float)
        for _ in range(3): Q = np.empty((2 * len(P) - 2, 2)); Q[0::2] = .75 * P[:-1] + .25 * P[1:]; Q[1::2] = .25 * P[:-1] + .75 * P[1:]; P = np.r_[P[:1], Q, P[-1:]]
        return P
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); X, Y = (xx - W / 2) / M, (H - yy) / M; an = X / (W / M) * T      # an: whole turns fit
    ridge = lambda a, n, ph: sum(a / 2 ** i * np.sin(an * n * 2 ** i + ph * (i + 1) ** 1.3) for i in range(5))
    for s in (0, 1): c = (.030 if s == 0 else -.215); sun = np.hypot(X - c, Y - .128); acc = np.maximum(acc, .55 * (np.abs(sun - .0125) < .0007)); acc = np.maximum(acc, .20 * (sun < .012))
    for y0, a, n, ph, k, foot in ((.092, .010, 4, .4, .36, .034), (.078, .011, 3, 2.6, .62, .030), (.066, .006, 5, 4.1, .92, .022)):
        top = y0 + ridge(a, n, ph); m = Y < top; g = np.clip(1 - (top - Y) / foot, 0, 1); acc = np.where(m, k * (.85 * g ** 1.4 + .75 * ((top - Y) < .0011)), acc)
    acc = np.where(Y < .046, 0, acc)
    def ripples(d):
        for i in range(60): x = q.uniform(-.245, .235); y = q.uniform(.040, .056); w = q.uniform(.008, .022); t = np.linspace(0, 1, 12); stroke(d, np.c_[x + w * t, y + .0006 * np.sin(t * 9 + i)], .0005)
    lay(ripples, .75)
    # cranes: white, a blue line round them, dark ends to the feathers
    def crane(cx, cy, s, fl=1):
        J = lambda P: [(cx + fl * x * s, cy + y * s) for x, y in P]; lw = max(.00075, .013 * s)
        body = sm([(-.34, -.02), (-.18, .10), (.05, .10), (.24, .05), (.12, -.06), (-.12, -.09), (-.34, -.02)]); neck = sm([(.18, .05), (.36, .06), (.44, .16), (.58, .17), (.66, .20)]); w1 = sm([(.10, .06), (.02, .35), (-.16, .62), (-.42, .80), (-.40, .55), (-.32, .30), (-.18, .05)]); w2 = sm([(.16, .08), (.28, .38), (.24, .66), (.10, .92), (.03, .62), (-.02, .34), (.02, .06)])
        def feathers(d):
            for w, a, b in ((w1, (-.42, .80), (-.18, .05)), (w2, (.10, .92), (.02, .06))):
                for t in np.linspace(.03, .92, 8): e = np.array(a) * (1 - t) + np.array(b) * t; r = np.array((.10, .06) if w is w1 else (.16, .08)); d.polygon(Xp(J([e + (0, .036), e + (r - e) * .36, e - (0, .034)])), fill=255) if t < .74 else stroke(d, J([e, e + (r - e) * .4]), lw * .7)
        for w in (w2, w1): cover(lambda d: d.polygon(Xp(J(w)), fill=255)); lay(lambda d: stroke(d, J(np.r_[w, w[:1]]), lw, lw), .95)
        lay(feathers, .98); cover(lambda d: (d.polygon(Xp(J(body)), fill=255), stroke(d, J(neck), .036 * s, .028 * s))); lay(lambda d: stroke(d, J(np.r_[body, body[:1]]), lw, lw), .95)
        lay(lambda d: (stroke(d, J(neck + (0, .034)), lw * .9, lw * .9), stroke(d, J(neck - (0, .034)), lw * .9, lw * .9), stroke(d, J([(.64, .20), (.90, .22)]), .020 * s), stroke(d, J(neck[-8:] + (0, .018)), .026 * s)), .95)
        lay(lambda d: [stroke(d, J(sm([(-.30, -.02 - y), (-.55, -.06 - y), (-.85, -.05 - 1.6 * y)])), lw * 1.1) for y in (0, .05)] + [stroke(d, J(sm([(-.20, .03 * y), (-.34, .04 * y - .01), (-.46, .07 * y - .02)])), lw * 1.3) for y in (-1, 0, 1, 2)], .95)
    crane(-.010, .086, .060); crane(.052, .110, .030); crane(.180, .087, .056, -1); crane(-.172, .110, .030, -1)
    # reeds at the water, a boat
    def reeds(d):
        for c in (-.075, .088, -.165, .150):
            for i in range(9): x = c + q.uniform(-.012, .012); h_ = q.uniform(.012, .034); l = q.uniform(-.010, .010); t = np.linspace(0, 1, 10); stroke(d, np.c_[x + l * t ** 2, .040 + h_ * t], .0010, .0002)
    lay(reeds, .9)
    def boat(d, c=.035): t = np.linspace(-1, 1, 20); d.polygon(Xp(np.r_[np.c_[c + .012 * t, .047 + .0035 * t ** 2], np.c_[c + .009 * t[::-1], .0435 + 0 * t]]), fill=255); d.polygon(Xp([(c, .048), (c, .066), (c + .009, .052)]), fill=150); stroke(d, [(c, .047), (c, .068)], .0006)
    cover(boat); lay(boat, .95)
    # the lip: two lines, a row of waves within waves
    acc = np.where(Y < .036, 0, acc)
    n = 30; w = W / M / n
    for r_, off in ((1, 0), (0, .5)):
        for i in range(-1, n + 1):
            c = -W / M / 2 + (i + off) * w; y0 = .0155 if r_ else .0085
            for k_, v in ((.62, .0), (.62, .92), (.44, .92), (.26, .92), (.10, .95)):
                e = [*Xp([(c - k_ * w, y0 + k_ * w)])[0], *Xp([(c + k_ * w, y0 - k_ * w)])[0]]
                if v == 0: cover(lambda d: d.ellipse(e, fill=255))
                elif k_ < .2: lay(lambda d: d.ellipse(e, fill=255), v)
                else: lay(lambda d: d.ellipse(e, outline=255, width=int(.0009 * M)), v)
    acc = np.where((Y > .0290) & (Y < .0375), 0, acc); acc = np.where(Y < .0065, 0, acc)
    for y, t, v in ((.0305, .0009, .95), (.0350, .0018, .95), (.0060, .0008, .9), (.0030, .0016, .95)): acc = np.maximum(acc, v * (np.abs(Y - y) < t))
    # the shoulder: a line, keys, lappets with a flower in each
    acc = np.where(Y > .143, 0, acc)
    for y, t, v in ((.1435, .0011, .95), (.1465, .0004, .8), (.1595, .0004, .8), (.1625, .0010, .95)): acc = np.maximum(acc, v * (np.abs(Y - y) < t))
    f = np.modf(an * 44 / T + 60)[0]; g = (Y - .1482) / .0098; key = (np.abs(g - .5) < .5) & (((np.abs(f - .12) < .06) & (g < .85)) | ((np.abs(g - .80) < .08) & (f > .12) & (f < .82)) | ((np.abs(f - .80) < .06) & (g > .25) & (g < .85)) | ((np.abs(g - .30) < .08) & (f > .42) & (f < .82)) | (np.abs(g - .03) < .07)); acc = np.maximum(acc, .92 * key)
    f = np.modf(an * 18 / T + 60)[0] - .5; h = (Y - .1650) / .030; edge_ = .44 * np.sqrt(np.clip(1 - np.clip(h, 0, 1) ** 2.2, 0, 1)); m = (h > 0) & (h < 1); acc = np.maximum(acc, .95 * (m & (np.abs(np.abs(f) - edge_) < .035))); acc = np.maximum(acc, .55 * (m & (np.abs(f) < .27 * np.sqrt(np.clip(1 - (np.clip(h, 0, 1) / .76) ** 2, 0, 1))))); acc = np.maximum(acc, .98 * (m & (np.hypot(f / .13, (h - .26) / .24) < 1)))
    return acc[::-1].copy()
if __name__ == "__main__":
    import sys; A = draw(); Image.fromarray((255 - 215 * A[::-1]).astype(np.uint8)).resize((W // 2, H // 2)).save(sys.argv[1])
