"""Ornaments for the finishing pass, drawn as lines and leaves: python ornament.py -> ornaments/<name>.png (white = raised or etched). Each is the right half of a mirrored pattern (x = 0 the middle
line) that repeats upwards; 512 wide, 1024 high."""
import math, os
import numpy as np
from PIL import Image, ImageDraw
W, H, K = 512, 1024, 3; HERE = os.path.dirname(os.path.abspath(__file__))
class Pen:
    def __init__(s): s.i = Image.new("L", (W * K, H * K * 3)); s.d = ImageDraw.Draw(s.i)
    def dot(s, x, y, r):
        for o in (0, 1, 2): c = ((x) * K, (y + o * H) * K); s.d.ellipse([c[0] - r * K, c[1] - r * K, c[0] + r * K, c[1] + r * K], fill=255)
    def line(s, P, w0, w1=None):
        P = np.asarray(P, float); w1 = w0 if w1 is None else w1; n = len(P)
        for i in range(n): s.dot(P[i][0], P[i][1], w0 + (w1 - w0) * i / max(n - 1, 1))
    def leaf(s, x, y, a, L, w, bend=.4, vein=True):
        k = np.linspace(0, 1, 40); C = np.stack([x + np.cumsum(np.cos(a + bend * k)) * L / 40, y + np.cumsum(np.sin(a + bend * k)) * L / 40], 1); n = np.stack([-np.sin(a + bend * k), np.cos(a + bend * k)], 1); h = w * np.sin(np.pi * k ** .75) ** .9; Q = np.concatenate([C + n * h[:, None], (C - n * h[:, None])[::-1]])
        for o in (0, 1, 2): s.d.polygon([(p[0] * K, (p[1] + o * H) * K) for p in Q], fill=255)
        if vein:
            for o in (0, 1, 2): s.d.line([(p[0] * K, (p[1] + o * H) * K) for p in C[4:30]], fill=0, width=int(3 * K))
    def ring(s, x, y, r, w): s.line([(x + r * math.cos(t), y + r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 240)], w)
    def save(s, n): i = s.i.crop((0, H * K, W * K, 2 * H * K)).resize((W, H), Image.LANCZOS); os.makedirs(os.path.join(HERE, "ornaments"), exist_ok=True); i.save(os.path.join(HERE, "ornaments", n + ".png")); return i


def bez(p, n=260): t = np.linspace(0, 1, n)[:, None]; a, b, c, d = map(np.array, p); return a * (1 - t) ** 3 + 3 * b * t * (1 - t) ** 2 + 3 * c * t * t * (1 - t) + d * t ** 3
def curl(x, y, a, R, turns, hand, n=520):                              # a spiral that starts at x, y going in direction a and rolls up
    k = np.linspace(0, 1, n); r = R * (1 - k) ** .85 + R * .10; th = hand * np.cumsum(np.full(n, 2 * math.pi * turns / n)); c = np.array([x, y]) + R * 1.10 * np.array([-math.sin(a), math.cos(a)]) * hand; p0 = math.atan2(y - c[1], x - c[0]); return np.stack([c[0] + r * 1.0 * np.cos(p0 + th), c[1] + r * np.sin(p0 + th)], 1)


def scroll():
    p = Pen(); up = -math.pi / 2
    for y, s in ((H * .99, 1.62), (H * .49, 1.40)):                      # two tiers: great scrolls and lesser ones between
        A = bez([(4, y), (60, y - 120 * s), (150, y - 60 * s), (235 * s + 20, y - 150 * s)]); p.line(A, 9 * s, 7 * s); S = curl(*A[-1], math.atan2(*(A[-1] - A[-9])[::-1]), 118 * s, 1.65, -1); p.line(S, 7.5 * s, 3.5 * s); p.dot(*S[-1], 13 * s)
        for i, (j, a, L, w, b) in enumerate(((60, -.9, 92, 17, -.7), (120, 1.35, 84, 15, .8), (185, -.7, 88, 16, -.7), (235, .9, 74, 14, .7))): q = A[j]; d = math.atan2(*(A[min(j + 6, 259)] - A[j])[::-1]); p.leaf(*q, d + a, L * s, w * s, b)
        for j in (40, 105, 170, 235, 300, 365): q = S[j]; d = math.atan2(*(S[j + 6] - S[j])[::-1]); p.leaf(*q, d + .75, (86 - j * .13) * s, (16 - j * .018) * s, .55)
        B = curl(A[90][0], A[90][1], -.2, 46 * s, 1.35, 1); p.line(B, 5 * s, 3 * s); p.dot(*B[-1], 8 * s)
    for y, s in ((H * .665, 1.45), (H * .205, 1.25)):                      # flowers on the middle line
        for a in np.linspace(-math.pi / 2, math.pi / 2, 5): p.leaf(0, y, a, 96 * s, 21 * s, 0)
        p.dot(0, y, 24 * s)
    return p.save("scroll")


def flame():
    p = Pen()
    for y in (H * .97, H * .47):
        for i, (x, a, L, w) in enumerate(((0, -1.57, 330, 34), (70, -1.25, 290, 27), (150, -1.0, 240, 23), (235, -.8, 210, 20), (320, -.75, 170, 16), (395, -.9, 130, 13))):
            k = np.linspace(0, 1, 90); c = np.stack([x + k * L * math.cos(a) + 24 * np.sin(k * 7.5 + i) * k, y - 12 * i + k * L * math.sin(a)], 1); w_ = w * (1 - k) ** .8 + 1.2; [p.dot(*c[j], w_[j]) for j in range(90)]
            q = Pen
        p.line([(t, y + 16 + 9 * math.sin(t / 26)) for t in range(0, 512, 2)], 5); [p.dot(t, y + 44, 8) for t in range(0, 512, 42)]
    return p.save("flame")


def knot():
    p = Pen(); T = np.linspace(0, 2 * math.pi, 1500); 
    for f in (0, math.pi / 2, math.pi, 3 * math.pi / 2): P = [(256 + 190 * math.sin(2 * t + f), H * t / (2 * math.pi)) for t in T]; p.line(P, 13)
    a = np.asarray(p.i); from_ = Image.fromarray(a); inner = Pen(); [inner.line([(256 + 190 * math.sin(2 * t + f), H * t / (2 * math.pi)) for t in T], 6) for f in (0, math.pi / 2, math.pi, 3 * math.pi / 2)]; p.i = Image.fromarray(np.where(np.asarray(inner.i) > 0, 0, a).astype(np.uint8)); p.d = ImageDraw.Draw(p.i)
    for y in (H / 8, 3 * H / 8, 5 * H / 8, 7 * H / 8): p.dot(256, y, 17); p.dot(6, y, 15); p.dot(506, y, 15)
    return p.save("knot")


def wave():
    p = Pen()
    for r in range(8):
        y = H * (r + .5) / 8
        for c in range(-1, 4): x = c * 170 + (r % 2) * 85; S = curl(x, y + 40, -1.0, 40, 1.35, 1); p.line(S, 7, 3.5); p.line(bez([(x - 110, y + 46), (x - 60, y + 52), (x - 20, y + 60), (x, y + 40)]), 3, 7); p.leaf(x + 14, y + 52, .1, 60, 7, -.5, False); p.dot(*S[-1], 8)
    return p.save("wave")


def fern():
    p = Pen()
    for y0, x0, a, L in ((H, 0, -1.20, 620), (H * .5, 0, -1.20, 620), (H * .78, 470, -1.95, 420), (H * .28, 470, -1.95, 420)):
        k = np.linspace(0, 1, 260); th = a + 1.5 * k ** 2 * (1 if x0 == 0 else -1); C = np.stack([x0 + np.cumsum(np.cos(th)) * L / 260, y0 + np.cumsum(np.sin(th)) * L / 260], 1); p.line(C, 7, 3)
        for j in range(18, 250, 17):
            for sd in (1, -1): p.leaf(*C[j], th[j] + sd * 1.0, (100 * (1 - k[j]) + 26) * .8, (15 * (1 - k[j]) + 5) * .9, -sd * .5, False)
    return p.save("fern")


def spots(f, rows=2):                                                # half drop: on the middle line, and between on the outer line
    for r in range(rows): f(0, H * (r + .25) / rows, 0); f(W, H * (r + .75) / rows, 1)


def comb():
    p = Pen(); R = 92; dx = W / 3; dy = H / 6; hexa = lambda x, y, r, w: p.line(np.concatenate([np.linspace((x + r * math.cos(a), y + r * math.sin(a)), (x + r * math.cos(a + math.pi / 3), y + r * math.sin(a + math.pi / 3)), 40) for a in np.arange(6) * math.pi / 3]), w)
    for c in range(-1, 5):
        for r in range(6):
            x, y = c * dx, (r + .5 * (c % 2)) * dy; hexa(x, y, R, 5)
            if (c + 2 * r) % 3 == 0: hexa(x, y, R * .62, 4); p.dot(x, y, 13)
            elif (c + 2 * r) % 3 == 1: [p.leaf(x, y, a, 48, 11, 0, False) for a in np.arange(6) * math.pi / 3 + .52]
    return p.save("comb")


def star():
    p = Pen()
    def f(x, y, k):
        for a in range(8): p.leaf(x, y, a * math.pi / 4, 205 if a % 2 == 0 else 112, 24 if a % 2 == 0 else 15, 0, False)
        p.ring(x, y, 64, 4); p.ring(x, y, 138, 3); [p.dot(x + 138 * math.cos(a), y + 138 * math.sin(a), 9) for a in np.arange(8) * math.pi / 4 + math.pi / 8]
    spots(f); [([p.leaf(256, H * r / 4, a * math.pi / 2, 52, 9, 0, False) for a in range(4)]) for r in range(4)]
    return p.save("star")


def snow():
    p = Pen()
    def f(x, y, k):
        R = 200 if not k else 165
        for a in np.arange(6) * math.pi / 3 + math.pi / 6:
            e = np.array([math.cos(a), math.sin(a)]); p.line([np.array([x, y]) + e * t for t in np.linspace(0, R, 90)], 7, 5)
            for t, L in ((.38, .26), (.60, .30), (.80, .17)):
                for sd in (1, -1): b = np.array([math.cos(a + sd * 1.05), math.sin(a + sd * 1.05)]); q = np.array([x, y]) + e * R * t; p.line([q + b * u for u in np.linspace(0, R * L, 50)], 5.5, 4)
            p.dot(*(np.array([x, y]) + e * R), 10)
        p.ring(x, y, R * .20, 5)
    spots(f); [p.leaf(256, H * r / 4, a * math.pi / 2, 34, 7, 0, False) for r in range(4) for a in range(4)]
    return p.save("snow")


def spiral():                                                        # ammonites
    p = Pen()
    def f(x, y, k):
        t = np.linspace(0, 2 * math.pi * 3.1, 900); r = 178 * np.exp(-.105 * t); C = np.stack([x + r * np.cos(t + 1), y + r * np.sin(t + 1)], 1); p.line(C, 9, 3.5)
        for j in range(0, 620, 17): q = r[j] * math.exp(-.105 * 2 * math.pi) * 1.12; a = t[j] + 1; p.line([(x + u * math.cos(a + .10 * (u - q) / r[j]), y + u * math.sin(a + .10 * (u - q) / r[j])) for u in np.linspace(q, r[j], 30)], 3.4)
    spots(f); [p.ring(256, H * r / 4, 18, 5) for r in range(4)]
    return p.save("spiral")


def sun():
    p = Pen()
    def f(x, y, k):
        R = 78 if not k else 62; p.ring(x, y, R, 7); p.ring(x, y, R * .72, 3); p.dot(x, y, R * .34)
        for i in range(16):
            a = i * math.pi / 8; L = (R * 1.25 if i % 2 == 0 else R * .78); t = np.linspace(0, 1, 60); w = (13 if i % 2 == 0 else 9) * (1 - t) ** .8 + 1; [p.dot(x + (R + 14 + L * u) * math.cos(a + (.16 * math.sin(u * 6) if i % 2 == 0 else 0)), y + (R + 14 + L * u) * math.sin(a + (.16 * math.sin(u * 6) if i % 2 == 0 else 0)), v) for u, v in zip(t, w)]
    spots(f); [p.dot(256, H * r / 4, 9) for r in range(4)]
    return p.save("sun")


def eye():                                                           # an ogee net with a moth's eye in every mesh
    p = Pen()
    for s_ in (1, -1): p.line([(256 + s_ * 232 * math.cos(2 * math.pi * y / H * 1.0), y) for y in np.linspace(0, H, 1400)], 7)
    def f(x, y, k):
        for r, w in ((92, 6), (54, 9)): p.line([(x + r * math.cos(t), y + r * 1.25 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 300)], w)
        p.dot(x, y, 22); [p.leaf(x + 104 * math.cos(a), y + 130 * math.sin(a), a, 70 if abs(math.sin(a)) > .5 else 46, 12, 0) for a in np.arange(10) * math.pi / 5 + math.pi / 10]
    [f(x, y, 0) for x, y in ((256, 0), (256, H / 2), (0, H / 4), (0, H * .75), (W, H / 4), (W, H * .75))]; return p.save("eye")


def chevron():
    p = Pen()
    for r in range(4):
        y = H * (r + 1) / 4
        for o, w in ((0, 9), (26, 4), (118, 4)): p.line([(x, y - o - abs(((x / 256) % 2) - 1) * 120) for x in np.linspace(0, W, 700)], w)
        for x in (0, 256, 512): p.leaf(x, y - 40 - (120 if x != 256 else 0) - 8, -math.pi / 2, 62, 13, 0, False); p.leaf(x, y - 40 - (120 if x != 256 else 0) - 8, math.pi / 2, 40, 13, 0, False)
    return p.save("chevron")


def plume():                                                         # overlapping feathers, half drop
    p = Pen()
    for r in range(4):
        for c in range(0, 4):
            x, y = c * W / 3 + (r % 2) * W / 6, H * (r + .92) / 4; p.leaf(x, y, -math.pi / 2, 236, 60, 0, False); q = Pen(); q.line([(x, y - t) for t in np.linspace(4, 214, 90)], 4)
            for j in range(9): [q.line(bez([(x, y - 24 - j * 21), (x + s_ * 18, y - 34 - j * 21), (x + s_ * 40, y - 52 - j * 21), (x + s_ * 62, y - 74 - j * 21)], 60), 2.4) for s_ in (1, -1)]
            p.i = Image.fromarray(np.where(np.asarray(q.i) > 0, 0, np.asarray(p.i)).astype(np.uint8)); p.d = ImageDraw.Draw(p.i)
    return p.save("plume")


if __name__ == "__main__":
    F = (scroll, flame, knot, wave, fern, comb, star, snow, spiral, sun, eye, chevron, plume); I = [f() for f in F]; s = Image.new("L", (7 * 400, 800))
    for i, m in enumerate(I): t = Image.new("L", (1024, 1024)); t.paste(m, (512, 0)); t.paste(m.transpose(0), (0, 0)); s.paste(t.resize((392, 392), Image.LANCZOS), (i % 7 * 400, i // 7 * 400 + 4))
    s.save(os.path.join(HERE, "ornaments", "sheet.png"))
