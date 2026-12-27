"""Blender: parts that several of the "_g" gloves use, on top of glovekit.py"""
from glovekit import *  # noqa
KX = np.array([-.0595, -.0343, -.0085, .0168]); KT = np.array([-.0990, -.1110, -.1170, -.1160]); XS = np.array([-.0720, -.0470, -.0215, .0045, .0290])      # the knuckles, the gaps between them


def rolls(c, h=.0011):
    """the leather pushed up on both sides of each joint of the fingers"""
    r = np.zeros(len(c.x))
    for i, F in enumerate(G.F):
        up = (c.f == i) * st(np.cos(c.a), .0, .6)
        for j in F.L[(0 if i == 4 else 1):-1]: r += up * h * np.cos(np.clip((c.s - j) / .0085, -1.5, 1.5) * np.pi) * (np.abs(c.s - j) < .0128)
    return r


def gathers(c, t=.010, amp=.0016, n=17): a = np.arctan2(c.x, c.o + .004); d = np.abs(c.t - t); return (np.cos(a * n + 1.5 * np.sin(a * 3)) * amp + amp * .9) * st(d, .006, .010) * (1 - st(d, .012, .028)) - .0012 * (1 - st(d, .004, .010))
def sewn(place, a_=1.22, stop=.0085, r=.0012):
    seam_lines(a_=a_, stop=lambda i: G.F[i].L[-2] + stop)
    for n, (P, N) in G.lines.items(): tube("seam", P + N * .0002, r, place, 4, vs=60, n=N, ends=False)
def tips(place, rimplace=None, s=.0085, **k): return [cap(i, G.F[i].L[-2] + s, place, rimplace=rimplace, **k) for i in range(5)]
def kn(i, off=0.0, dt=0.0, dx=0.0): return bk(KX[i] + dx, KT[i] + dt, off)


def panel(place, thick=.0022, x0=(-.0300, .0230), x1=(-.0720, .0290), t0=-.0125, deep=.0085, fall=0.0, edge=None, er=.0011, nu=17, nv=13, spread=.62, arc=1.8, record="panel", crown=0.0, off=.0003):
    """a second skin on the back of the hand, from x0 at the wrist to x1 at the knuckles, its lower edge in a scallop over each; edge: a cord round it"""
    def low(x): i = int(np.clip(np.searchsorted(XS, x) - 1, 0, 3)); k = (x - XS[i]) / (XS[i + 1] - XS[i]) * 2 - 1; return float(np.interp(x, KX, KT)) - fall - deep * (1 - min(abs(k), 1) ** arc)
    def fn(u, v): b, a = x1[0] + (x1[1] - x1[0]) * u, x0[0] + (x0[1] - x0[0]) * u; t = t0 - .0045 * math.sin(math.pi * u); return bk(a + (b - a) * v ** spread, t + (low(b) - t) * v, off)
    q = (nu - 1) // 4; us = np.clip((np.unique(np.concatenate([np.linspace(XS[i], XS[i + 1], q + 1) for i in range(4)])) - x1[0]) / (x1[1] - x1[0]), 0, 1); us = np.unique(np.r_[0, us, 1].round(5)); sheet("panel", fn, thick, place, nu, nv, .0018, .0012, record=record, us=us, crown=crown)
    if edge:
        fine = np.unique(np.concatenate([us, .5 * (us[1:] + us[:-1])])); z = np.linspace(0, 1, 9); h = thick(np.array(.5), np.array(.02)) if callable(thick) else thick
        for P, N in (many(fn, fine, 1.), many(fn, 0., z), many(fn, 1., z), many(fn, z, 0.)): tube("panel edge", P + N * min(float(h), .0022) * .3, er, edge, 4, vs=70, n=N, ends=False)
    return fn


def pads(place, thick=.0018, crown=.0016, wide=1.45, point=.28, s0=.0185, seg=0, less=.0285, name="pad", nu=6, nv=5, who=range(4), weight="skin", rim=None):
    """a padded piece on a finger's first (seg 0) or second bone, its lower edge in a bow"""
    for i in who:
        a = s0 if seg == 0 else G.F[i].L[1] + .0070; ln = G.F[i].L[1] - less if seg == 0 else G.F[i].L[2] - G.F[i].L[1] - .0135; f = lambda u, v: fin(i, a + ln * v * (1 + point * (1 - abs(2 * u - 1) ** 1.6)) - .004 * (seg == 0) * (1 - v) * (1 - (2 * u - 1) ** 2), (u - .5) * (wide - .2 * v), .0002); w = bone_of(i, a + ln * .5) if weight == "bone" else weight; sheet(name, f, thick, place, nu, nv, .0018, .0010, crown=crown, weight=w)
        if rim: q = np.linspace(0, 1, 7); P, N = many(f, np.r_[q, np.ones(5), q[::-1][1:], np.zeros(5)], np.r_[np.zeros(7), np.linspace(.17, 1, 5), np.ones(6), np.linspace(.83, 0, 5)]); tube(name + " rim", loop(P + N * thick * .3), .0009, rim, 4, w, ends=False)


def petal(name, root, tip, wide, place, thick=.0016, off=.0004, crown=.0016, nu=5, nv=9, power=.62, lift=0.0, bow=0.0, blunt=0.0, weight="whole", rib=None, ribr=.0009, taper=1.0, widest=.45, record=None):
    """a petal or leaf that lies on the back of the hand from root (x, t) to tip, half as broad as wide; lift: how far its end stands off; bow: it bends sideways"""
    r, q = np.asarray(root, float), np.asarray(tip, float); d = q - r; s = unit(np.array([d[1], -d[0]])); s = s if s[0] > 0 else -s; e = math.log(.5) / math.log(widest)
    def w(v): x = min(max(v, 0), 1) ** e; return wide * max(math.sin(math.pi * (.10 + .90 * x)) if x < .5 else math.sin(math.pi * (.10 + .90 * x)) * (1 - blunt) + blunt * (1 - (2 * x - 1) ** 6), 0) ** power * (1 if v < 1 else 1)
    def f(u, v): c = r + d * v + s * bow * math.sin(math.pi * v); c = c + s * (2 * u - 1) * max(w(v), .0006); return bk(c[0], c[1], off + lift * v ** 2)
    sheet(name, f, thick, place, nu, nv, .0014, .0010, weight, crown=crown, record=record)
    if rib: P, N = many(lambda v: f(.5, v), np.linspace(.04, .97, 9)); tube(name + " rib", P + N * (thick + crown * .95), np.linspace(ribr * 1.3, ribr * .5, 9), rib, 4, weight, ends=False, n=N)
    return f


def buckle(t, a, place, rx=.0095, ry=.0115, r=.0016, off=.003, bar=True):
    p, m = rnd(t, a, off); s = unit(np.cross(T_, m)); q = np.linspace(0, TAU, 17); sq = lambda x: np.sign(x) * np.abs(x) ** .55; tube("buckle", loop(p + T_ * (sq(np.cos(q)) * ry)[:, None] + s * (sq(np.sin(q)) * rx)[:, None] + m * .001), r, place, 5, ("at", p), ends=False)
    if bar: k = np.linspace(-1, 1, 4)[:, None]; tube("buckle", p + s * k * rx * .95 + m * (.0020 + .001 * (1 - k ** 2)), r * .75, place, 5, ("at", p))
    return p, m, s


def fur(name, spots, d, ln, wd, place, seed=0, n=3, lift=.35, bend=.10, rows=4):
    """tufts at spots [(point, normal)], combed along d (or d(point)): slim strands that part and end at different lengths"""
    q = np.random.default_rng(seed); k = np.linspace(0, 1, rows)[:, None]
    for p, m in spots:
        e0 = d(p) if callable(d) else np.asarray(d, float); e0 = unit(e0 - m * m.dot(e0) + m * lift * q.uniform(.6, 1.4) + np.cross(e0, m) * q.normal() * .20); way = q.normal() * .28
        for j in range(n): x = (j - (n - 1) / 2) / max((n - 1) / 2, 1) + q.normal() * .15; g = unit(m - e0 * m.dot(e0)); s = np.cross(e0, g); L = ln * q.uniform(.75, 1.2) * (1.05 - .25 * abs(x)); C = p + s * wd * x * (1.1 - .7 * k ** 1.5) + g * wd * .3 * q.random() + e0 * L * k + g * L * bend * (k * 1.8 - 2.7 * k ** 2) + s * L * way * k ** 2; w = wd * 2.0 / n * q.uniform(.8, 1.2) * np.interp(k[:, 0], [0, .3, .7, 1], [.8, 1, .62, .04]); leaf(name, C, s * w[:, None], unit(g + s * x * .4), place, cup=.8, cols=3, both=False, weight="whole")


def segments(place, rim=None, s0=.0205, less=.0085, thick=.0016, crown=.0010, half=1.12, bow=.0035, name="segment", who=range(4), second=False, r=.0009):
    """the finger's back between the seams covered from the web to the first joint (second: also between the two joints), a cord along both edges that runs down in a bow"""
    for i in who:
        for a, b in ((s0, G.F[i].L[1] - less),) + (((G.F[i].L[1] + .0080, G.F[i].L[2] - .0065),) if second else ()):
            f = lambda u, v: fin(i, a + (b - a) * v + bow * (1 - (2 * u - 1) ** 2) - bow * .5, (2 * u - 1) * half, .0002); w = "skin"; sheet(name, f, thick, place, 7, 4, .0016, .0012, crown=crown, weight=w)
            if rim:
                for v in (0., 1.): P, N = many(f, np.linspace(0, 1, 7), v); tube(name + " rim", P + N * thick * .45, r, rim, 4, w, ends=False, n=N)
