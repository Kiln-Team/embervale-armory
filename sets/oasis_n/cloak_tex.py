"""python cloaks_n.py <set ...> [--out folder]: new cloaks on fine/cloak_loom.py's cloth (points, weights and uv of the cloth are only read) -> <out>/<set>/tex_src/cloak, <out>/<set>/work/cloak_hang.png
bonepicker: the feathers of its new coat, a cord of talons; silverhart: the white hart over a winter wood, fur at collar and hem; harvest: a sheaf of wheat with field flowers, a hem of the scarf's check;
oasis: date palms over water, woven bands; lilypad: a pond of lily pads, the hem is cut along their leaves"""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); import gear_paths  # noqa: E402
import os, sys, time
import numpy as np
SETS = (gear_paths.ROOT + "/sets"); sys.path.insert(0, SETS + "/fine")
from cloak_loom import *  # noqa
from cloak_loom import F, PX, Loom, curve, mix, nd, ramp, rgb, st
from PIL import Image, ImageDraw
D = {}
def design(f): D[f.__name__] = f; return f


def sew(c, shapes, gold=0.0, puff=.0014, pitch=.0022, line=(.05, .04, .03), dark=.55, shade=.6, gap=1.6, sheen=.22, wear=.16, clip=None):
    """many small shapes of thread at once, each with its own direction, colour and light, the later ones on top, a dark line round each: shapes = (points in metres, direction, colour, light)"""
    z = (c.nx, c.ny); M, E, A, K = Image.new("L", z, 0), Image.new("L", z, 0), Image.new("F", z, 0), Image.new("I", z, 0); dm, de, da, dk = map(ImageDraw.Draw, (M, E, A, K)); pal = [(0, 0, 0)]
    for P, a, col, t in shapes: q = [tuple(p) for p in c.px(P)]; dm.polygon(q, fill=255); de.polygon(q, fill=0); de.line(q + [q[0]], fill=255, width=max(int(round(gap)), 1)); da.polygon(q, fill=float(a)); dk.polygon(q, fill=len(pal)); pal.append(tuple(np.asarray(col, float) * t))
    m, e = np.asarray(M, F) / 255, np.asarray(E, F) / 255
    if clip is not None: m = m * clip
    a, k = np.asarray(A, F), np.asarray(K); idx = nd.distance_transform_edt(k == 0, return_distances=False, return_indices=True); a, k = a[tuple(idx)], k[tuple(idx)]; C = np.asarray(pal, F)[k]; m2 = nd.gaussian_filter(m * (1 - e), .6); c.shadow(m, .008, shade); c.put(m, rgb(line), dark, c.h * .3, 0, .85); c.satin(m2, C, a, pitch, puff, sheen, 0, gold=gold, wear=wear); return m


def leafp(x, y, a, l, w, fat=.4, n=9, bend=0.0, tip=1.0):
    """a pointed leaf from (x, y) in direction a (0 = up, + = to the right), its outline"""
    k = np.linspace(0, 1, n); W = w / 2 * np.where(k < fat, np.sin(np.pi / 2 * np.clip(k / fat, 0, 1)) ** .8, np.clip(np.cos(np.pi / 2 * (k - fat) / (1 - fat)), 0, 1) ** tip); mid = bend * k ** 2; P = np.concatenate([np.stack([mid + W, l * k], 1), np.stack([mid - W, l * k], 1)[::-1][1:-1]]); s, q = np.sin(a), np.cos(a); return np.stack([x + P[:, 0] * q + P[:, 1] * s, y + P[:, 0] * s - P[:, 1] * q], 1)
def lie(a): return a + np.pi / 2      # satin's direction for threads that run along a shape pointing to a
def oval(x, y, rx, ry, a=0, n=18): t = np.linspace(0, 2 * np.pi, n, endpoint=False); X, Y = rx * np.cos(t), ry * np.sin(t); return np.stack([x + X * np.cos(a) - Y * np.sin(a), y + X * np.sin(a) + Y * np.cos(a)], 1)


@design
def bonepicker(c):
    g = np.random.default_rng(3); c.ground((.040, .034, .034), (.085, .072, .070), folds=.4)
    soot = [(.045, .040, .045), (.110, .098, .102), (.190, .170, .170), (.300, .275, .262)]; rust = [(.150, .072, .048), (.300, .140, .080), (.440, .225, .132), (.580, .360, .225)]
    def quill(a, b, it, r):
        x, y, t, l, w, n = it; red = (n % 10) / 9.; B = np.clip(b, 0, 1); wid = np.interp(B, [0, .06, .20, .40, .72, .88, .95, 1], [.45, .62, .84, .96, 1, .84, .60, .06]); u_ = a / np.maximum(wid, .05); q = np.abs(a); sd = a > 0; p = b * l - q * w / 2 * 1.05 * (1 + .3 * q); m = (b > 0) & (b < 1) & (q < wid); cutd = np.zeros(a.shape, bool); near_ = np.zeros(a.shape, F)
        for s_ in (True, False):
            for pc in r.uniform(.34, .90, r.integers(2, 5)) * l: dp = r.uniform(.35, .72); wd = np.clip(q - dp, 0, 1) * r.uniform(.006, .018); e = np.abs(p - pc); cutd |= (sd == s_) & (e < wd) & (q > dp); near_ = np.maximum(near_, (sd == s_) * np.clip(1 - np.maximum(e - wd, 0) / .0022, 0, 1) * st(q, dp - .25, dp + .1))
        m = m & ~cutd; k = r.random(512); ix = np.clip(((p + .1) / .0021).astype(int), 0, 255) + 256 * sd; tone = k[ix]; strand = np.abs(np.sin(np.pi * p / .0042)) ** .8; soft = nd.gaussian_filter1d(k, 5)[ix] - .5; v = .40 + .30 * (tone - .5) + 1.4 * soft + .12 * r.normal() + .16 * B - .10 * q; col = ramp(soot, v); tip = st(b - .10 * q + .10 * (tone - .5) + .5 * soft, .80 - .16 * red, .90 - .12 * red) * (red > .05); col = mix(col, ramp(rust, v + .08), tip[..., None])
        rim = st(np.abs(u_), .80, 1.0); s = (.62 + .38 * strand) * (.55 + .50 * st(b, 0, .5)) * (1 - .35 * rim) * (1 - .55 * near_) * (1 + .14 * np.sign(a) * np.clip(q * 4, 0, 1)); Q = st(q * w / 2, .0021 * (1.15 - .8 * B), .0008 * (1.15 - .8 * B)) * (b < .96); col = mix(col, rgb((.42, .35, .27)) * (.95 - .55 * B)[..., None], Q[..., None]); s = mix(s, .95, Q); h = .0042 * np.sqrt(np.clip(1 - u_ ** 2, 0, 1)) + .0005 * strand + .0016 * Q - .0014 * near_; return m, col, s, h, np.zeros(a.shape), np.full(a.shape, .60)
    rows, k = [], 0; y = -.045; R = 15; ys = []
    for r in range(R): ys.append(y); y += .034 + .0024 * r
    f = (c.L - .015 - .235 - ys[0]) / (ys[-1] - ys[0]); ys = [ys[0] + (q - ys[0]) * f for q in ys]
    for r, y in enumerate(ys):
        l, w = np.interp(r, [0, 5, R - 1], [.115, .160, .235]), np.interp(r, [0, R - 1], [.036, .058]); red = {4: 7, 5: 5, 9: 2, 12: 4, 13: 7, 14: 9}.get(r, 0); W = float(c.w(max(y, 0) + l * .5)) + .06; n = int(W / (w * .70)); row = []
        for i in range(n + 1): x = (i + .5 * (r % 2) - n / 2) * W / n; k += 1; red_ = red if g.random() > .15 else 0; row.append((x + g.normal() * .003, y + g.normal() * .006, -x * .24 + g.normal() * .05, l * (g.uniform(.90, 1.10) if r < R - 1 else g.uniform(.95, 1.04)), w * (g.uniform(.95, 1.12) if r < R - 2 else g.uniform(1.12, 1.25)), k * 10 + red_))
        rows.append(row)
    m = c.pieces(rows[::-1], quill, .9, .012); c.mask = c.body & ((c.Y < ys[-1] + .05) | (m > .5)) & (c.Y < c.L - .003); c.edge_()
    # the coat's cord of talons, over the shoulders
    arc = lambda x: .108 - .9 * x ** 2; xs = np.linspace(-.15, .15, 40) * 1.0; W = float(c.w(.09)) / 2; xs = np.linspace(-W, W, 60); c.cord(c.stroke((np.stack([xs, arc(xs)], 1), .0085)), (.26, .165, .115), 0, .0030, .006, .8); bone = [(.36, .27, .18), (.60, .49, .34), (.80, .70, .52), (.92, .85, .70)]
    for i, x in enumerate(np.linspace(-W * .80, W * .80, 9)):
        y = arc(x); l = .074 - .10 * abs(x); b = np.sign(x) * .010; K = np.linspace(0, 1, 16); P = np.stack([x + b * np.sin(K * 2.2), y + .004 + l * K], 1); T = c.stroke((P, .0150 * (1 - K) ** .75 + .0012)); c.metal(T, ramp(bone, .62 + .5 * c.noise(.0035, 60 + i, .05) - .45 * st(c.Y, y + .035, y + .006)), .0060, .15, .9, .50, 0); ring = c.shape([(x - .0085, y - .006), (x + .0085, y - .006), (x + .0085, y + .008), (x - .0085, y + .008)]); c.metal(ring, ramp([(.30, .18, .08), (.66, .44, .20), (.90, .68, .36)], .5 + .5 * c.fbm(.01, 70)), .0040, .4, .8, .35, .85)
    c.wear(.22, .02, .15)


@design
def silverhart(c):
    g = np.random.default_rng(11); L = c.L; c.ground((.040, .105, .085), (.085, .190, .150), (.030, .085, .085), (.075, .165, .155)); SIL = (.80, .86, .87)
    f = st(c.orn("scroll", .15), .32, .60); c.dye(f, (.150, .290, .240), .55); y0, R = .335, .165; r = np.hypot(c.X, c.Y - y0); a = np.arctan2(-c.X, c.Y - y0)
    c.dye(np.exp(-np.clip(r - R, 0, 9) / .07), (.18, .34, .33), .55); moon = c.disc(0, y0, R); c.satin(moon, ramp([(.10, .19, .20), (.17, .30, .31), (.26, .41, .42)], .45 + .9 * c.fbm(.09, 5) + .3 * (y0 - c.Y) / R), .35 + .25 * c.fbm(.12, 6), .0024, .0012, .10, wear=.1)
    for q, w in ((R + .004, .0050), (R + .017, .0024)): c.cord(c.ring(0, y0, q, w), SIL, .8)
    for i in range(32):
        t = i * 2 * np.pi / 32; q = R + .034; l = .021 if i % 4 == 0 else .010; sew(c, [(leafp(q * np.sin(t), y0 - q * np.cos(t), t, l, .008, .35), lie(t), SIL, 1.0)], .4) if i % 4 == 0 else c.cord(c.disc(q * np.sin(t), y0 - q * np.cos(t), .0030), SIL, .7, .0020)
    # the winter wood: three rows of firs, the far ones dim
    def fir(x, y, h, w, col, k):
        out = [([(x - .010 * h, y), (x + .010 * h, y), (x + .010 * h, y + .06 * h), (x - .010 * h, y + .06 * h)], 0, (.10, .10, .09), 1)]; n = max(int(5 + h * 16), 5)
        for i in range(n):          # the lowest branches first
            t = 1 - i / n; yt = y - h * (1 - t); up = y - h * min(1 - t + 1.75 / n, 1.0); hw = w / 2 * (t ** .85) * g.uniform(.88, 1.1)
            for s in (-1, 1):
                m = 4; J = np.linspace(0, 1, m + 1); low = [(x + s * hw * (1 - j) * 1.0, yt + .010 * h * np.sin(j * 40 + i) + .16 * h / n * (2 - 2 * (1 - j)) * -.6 + (.20 * h / n if q % 2 else 0)) for q, j in enumerate(np.repeat(J, 1))]; P = [(x, up)] + low; out.append((P, .95 * s + np.pi / 2 * 0, col, k * g.uniform(.80, 1.08) * (1.0 if s < 0 else .78)))
                sn = [(x, up + .002), (x + s * hw * .92, yt - .010 * h / n), (x + s * hw * .55, yt - .20 * h / n), (x, up + .30 * h / n)]; out.append((sn, .95 * s, mix(rgb(col), rgb((.93, .97, .98)), .72), k * 1.05))
        return out
    base = L - .050; hills = lambda x, k: .016 * np.sin(x * 9 + k * 2) + .010 * np.sin(x * 21 + k)
    for k, (dy, h, n, col) in enumerate(((.150, .20, 11, (.150, .270, .250)), (.085, .25, 8, (.290, .430, .410)), (.010, .30, 6, (.480, .610, .600)))):
        yb = lambda x: base - dy + hills(x, k); snow = (c.Y > yb(c.X)).astype(F) * c.body; c.satin(nd.gaussian_filter(snow, .7), mix(rgb(col), rgb((.80, .88, .90)), .25 + .22 * k), np.pi / 2 * 0 + .10 * np.cos(c.X * 12), .0026, .0010, .10, wear=.12); S = []
        for i in range(n):
            x = (i + .5 - n / 2) / n * float(c.w(L)) * 1.02 + g.normal() * .010; mid = np.exp(-(x / .10) ** 2) * .40; S += fir(x, float(yb(x)) + .010, h * g.uniform(.75, 1.05) * (1 - mid), .105 * g.uniform(.85, 1.1) * (.8 + .2 * k), col, 1.0)
        sew(c, S, .15, .0012, .0020, (.03, .07, .065), .6, clip=c.body)
    for _ in range(70):
        x, y, q = g.uniform(-.40, .40), g.uniform(.13, L - .30), g.uniform(.0014, .0032)
        if np.hypot(x, y - y0) > R + .06: c.put(c.disc(x, y, q), (.86, .92, .94), 1.0, c.h + .0010, .1, .6)
    c.crest(y0 - .012, .345, .40, (.05, .10, .10), (.72, .80, .82), (.90, .94, .95), tone0=.62, ring=False); b = c.border(.026, .55, ((0, .0040), (1, .0030)), SIL, "knot", None, (.62, .72, .72)) if False else c.border(.024, .55, ((0, .0042), (1, .0028)), SIL)
    def tuft(a, b_, it, r): m, k = furm(a, b_, r); return m, ramp([(.56, .57, .56), (.70, .71, .70), (.80, .81, .80), (.88, .89, .88)], .30 + .55 * k + .07 * r.normal()), (.66 + .36 * st(b_, 0, .5)) * (.88 + .14 * k), .0036 * np.sqrt(np.clip(1 - a ** 2, 0, 1)) * (1 - .5 * b_) + .0005 * k, 0 * a, np.full(a.shape, .85)
    def rowsf(y0_, y1_, l, w, n_, drop):
        out = []
        for j, y in enumerate(np.linspace(y0_, y1_, n_)): W = float(c.w(y)) + .02; n = int(W / (w * .52)); out.append([((i + .5 * (j % 2) - n / 2) * W / n + g.normal() * .003, y + drop(((i - n / 2) * W / n)) + g.normal() * .004, g.normal() * .16 - ((i - n / 2) / n) * .5, l * g.uniform(.8, 1.15), w * g.uniform(.85, 1.2), g.integers(1 << 30)) for i in range(n + 1)])
        return out[::-1]
    c.pieces(rowsf(-.012, .055, .058, .026, 5, lambda x: .10 * x * x), tuft, .55, .010); m = c.pieces(rowsf(L - .092, L - .060, .056, .028, 3, lambda x: 0), tuft, .55, .010); c.mask = c.body & ((c.Y < L - .062) | (m > .5)) & (c.Y < L - .003); c.edge_(); c.wear(.18, .0, .1)


def furm(a, b, r, strands=17):
    k, l = r.random(strands + 6), r.random(strands + 6); q = (a * (1 + .55 * b) + 1.3) / 2.6 * strands + .6 * np.sin(b * 2.4 + r.uniform(0, 6)); i = np.clip(q.astype(int), 0, strands + 4); f = np.abs(np.mod(q, 1) - .5) * 2; w = np.clip(1 - np.clip(b, 0, 1) ** 1.8, 0, 1) ** .7; return (np.abs(a) < w) & (b > 0) & (b < .66 + .34 * l[i] - .12 * f), np.clip(.2 + .8 * k[i], 0, 1) * (1 - .5 * f ** 2)


def flower(x, y, r, g, kind):
    out = []
    if kind == "corn":
        for ring, n, q in ((1.0, 9, .95), (.62, 7, 1.15)):
            for i in range(n):
                a = i * 2 * np.pi / n + g.normal() * .08 + (ring < 1) * .3; l, w = r * ring, r * .50 * ring ** .5; s, k = np.sin(a), np.cos(a); P = np.array([(-.10, .10), (-.36, .78), (-.50, 1.0), (-.18, .86), (0, 1.02), (.18, .86), (.50, 1.0), (.36, .78), (.10, .10)]) * [w, l]; out.append((np.stack([x + P[:, 0] * k + P[:, 1] * s, y + P[:, 0] * s - P[:, 1] * k], 1), lie(a), (.20, .30, .68) if ring == 1 else (.30, .42, .80), q * g.uniform(.85, 1.1)))
        out.append((oval(x, y, r * .20, r * .20), .5, (.16, .10, .34), 1))
    else:
        for i in range(4): a = i * np.pi / 2 + .5 + g.normal() * .1; out.append((oval(x + np.sin(a) * r * .48, y - np.cos(a) * r * .48, r * .60, r * .52, a), lie(a), (.72, .12, .075), g.uniform(.82, 1.08)))
        out.append((oval(x, y, r * .24, r * .24), .5, (.09, .06, .06), 1)); out += [(oval(x + np.sin(t) * r * .33, y - np.cos(t) * r * .33, r * .05, r * .05, 0, 6), 0, (.82, .66, .28), 1) for t in np.arange(8) * np.pi / 4]
    return out


@design
def harvest(c):
    g = np.random.default_rng(5); L = c.L; c.ground((.50, .41, .27), (.72, .62, .44), (.46, .36, .23), (.66, .55, .38), p=.0032); GO = [(.52, .33, .10), (.74, .50, .16), (.90, .67, .26), (.98, .82, .44)]; GR = (.26, .34, .13)
    # the hem: a broad band of the scarf's check, turned under and sewn on, below it a fringe
    low = L - .058; band = c.body * ((c.Y > low - .082) & (c.Y < low)).astype(F); p = .034; sx, sy = (np.mod(c.X / p, 1) < .5), (np.mod(c.Y / p, 1) < .5); red = np.array([(.60, .50, .36), (.46, .16, .11), (.26, .060, .050)], F)[sx.astype(int) + sy.astype(int)]; thin = (np.abs(np.mod(c.X / p, 1) - .25) < .045) | (np.abs(np.mod(c.Y / p, 1) - .25) < .045); red = np.where(thin[..., None], rgb((.78, .66, .42)), red); c.fringe(low, (.70, .56, .32), .052, .0060); c.patch(band, red, .0030, 1, .0020, (.88, .76, .48), .0060, .6, .12)
    yt = low - .125; S, H = [], []; tie = np.array([0, yt - .035]); tops = []
    for i, t in enumerate(np.linspace(-1, 1, 19)):
        a = t * .62 + g.normal() * .02; l = (L * .54) * (1 - .20 * abs(t) ** 1.5) * g.uniform(.90, 1.04); P = curve([tie + (t * .010, 0), tie + (t * .024, -l * .35), tie + (np.sin(a) * l * .80, -np.cos(a) * l * .75), tie + (np.sin(a) * l, -np.cos(a) * l * .97)], 24); tops.append((abs(t) + g.random() * .5, P, a)); H.append((P, .0036)); Q = tie + np.array([[-t * .008, 0], [-t * .034, .035], [-t * .070 + g.normal() * .003, .070 - .018 * t * t]]); H.append((curve(Q, 10), .0040))
    for h in range(0, len(H), 2): c.cord(c.stroke(*H[h:h + 2]), ramp(GO, .35 + .3 * g.random()), .1, .0014, .005, .45)
    for k, P, a in sorted(tops, key=lambda q: -q[0]):
        e = P[-1]; d = P[-1] - P[-4]; b = np.arctan2(d[0], -d[1]); s, q = np.sin(b), np.cos(b); aw = [(np.array([e + (s * .01 + j * .0035 * q, -q * .01 + j * .0035 * s), e + (s * .062 + j * .013 * q, -q * .062 + j * .013 * s)]), np.array([.0014, .0006])) for j in range(-3, 4)]; c.cord(c.stroke(*aw), GO[2], .1, .0006, .005, .25)
        for j in range(6):
            for sd in (-1, 1): z = -.012 + j * .0085; S.append((leafp(e[0] + s * z + sd * .0016 * q, e[1] - q * z + sd * .0016 * s, b + sd * .42, .0175, .0088, .45), lie(b + sd * .42), ramp(GO, np.float32(.30 + .09 * j + .2 * g.random())), 1.0))
        S.append((leafp(e[0] + s * .038, e[1] - q * .038, b, .0165, .0080), lie(b), GO[3], 1)); 
        if k > .1: sew(c, S, .22, .0018, .0018, (.22, .12, .04), .7, .7); S = []
    if S: sew(c, S, .22, .0018, .0018, (.22, .12, .04), .7, .7)
    Lf = [(leafp(tie[0] + sx_ * .012, tie[1] - .01, sx_ * a, l, .017, .35, 11, sx_ * .02), lie(sx_ * a), GR, q) for sx_ in (-1, 1) for a, l, q in ((1.30, .105, .9), (1.00, .125, 1.1), (1.62, .080, 1.0))]; sew(c, Lf, 0, .0014)
    for sx_, x, y, r, kind in ((1, .052, -.020, .023, "pop"), (-1, -.050, -.016, .023, "corn"), (1, .088, -.050, .018, "corn"), (-1, -.090, -.048, .019, "pop"), (1, .014, -.052, .017, "corn"), (-1, -.030, -.060, .015, "corn")): sew(c, flower(tie[0] + x, tie[1] + y, r, g, kind), 0, .0016, .0018)
    rib = [(np.array([(-.020, -.008), (.020, -.008), (.022, .010), (-.022, .010)]) + tie, 1.2, (.62, .13, .085), 1.0)] + [(np.array(P) * [s, 1] + tie + (0, .002), .4 * s, (.62, .13, .085), q) for s in (-1, 1) for P, q in (([(.006, 0), (.030, -.017), (.046, -.010), (.043, .008), (.026, .010)], 1.05), ([(.004, .006), (.024, .030), (.031, .060), (.020, .056), (.012, .064), (.006, .030)], .82))]; sew(c, rib, .05, .0022, .0018, (.20, .03, .02))
    e = c.side; c.patch(c.body * (e < .020) * (c.Y < low), (.42, .150, .105), .0026, 1, .0018, (.88, .76, .48), .0060, .6, .15); c.wear(.42, .06, .25)


@design
def oasis(c):
    g = np.random.default_rng(9); L = c.L; TE, OR, GN, CR = (.075, .345, .365), (.800, .400, .110), (.150, .330, .165), (.850, .790, .660); c.ground((.66, .58, .45), (.86, .80, .67), (.62, .52, .38), (.82, .73, .58), p=.0028); low = L - .052; c.fringe(low, (.80, .70, .50), .046, .0062, 0)
    def band(y0, y1, col): m = c.body * ((c.Y > y0) & (c.Y < y1)); c.dye(m, col, .94); c.h += m * .0006; return m
    y = low - .150                                                    # woven bands: stripes, a row of stepped diamonds, stripes
    for a, b, col in ((0, .012, TE), (.016, .021, OR), (.025, .037, GN), (.043, .107, TE), (.113, .125, GN), (.129, .134, OR), (.138, .150, (.60, .18, .09))): band(y + a, y + b, col)
    px_ = .0042; X, Yq = np.floor(c.X / px_ + .5) * px_, np.floor((c.Y - y - .075) / px_ + .5) * px_; n = .076; q = np.abs(np.mod(X / n + .5, 1) - .5) * n + np.abs(Yq); inb = c.body * (np.abs(c.Y - y - .075) < .031)
    for a, b, col in ((.0, .008, OR), (.008, .015, CR), (.015, .022, (.60, .18, .09)), (.027, .033, CR), (.047, .062, OR)): c.dye(inb * ((q >= a) & (q < b)), col, .95)
    sun = c.disc(0, .150, .070); c.satin(sun, ramp([(.86, .42, .11), (.95, .62, .22), (.98, .78, .42)], .5 + (.150 - c.Y) / .14), 0.12, .0024, .0016, .12); c.cord(c.ring(0, .150, .0765, .0030), (.72, .30, .08), .3)
    for i in range(20): t = i * 2 * np.pi / 20; q = .087; sew(c, [(leafp(q * np.sin(t), .150 - q * np.cos(t), t, .026 if i % 2 else .016, .0075, .3), lie(t), (.86, .46, .14), 1)], .1, .0010, .0018) if np.cos(t) > -.75 else None
    yw = y - .034                                                     # sand and water under the palms
    for k in range(4):
        z = yw - .012 + k * .0105; xs = np.linspace(-.20, .20, 160) * (1 - .0 * k); W = .135 + .030 * np.sin(k * 2.0 + .7); xs = np.linspace(-W, W, 160); c.cord(c.stroke((np.stack([xs, z + .0028 * np.sin(xs * 150 + k * 1.7)], 1), .0052 * np.sqrt(np.clip(1 - (xs / W) ** 2, .02, 1)))), (.10, .42, .47) if k % 2 == 0 else (.42, .66, .66), .05, .0016, .006, .35)
    def palm(x0, y0, x1, y1, r, n):
        P = curve([(x0, y0), ((x0 * .7 + x1 * .3) + .01 * np.sign(x1 - x0), y0 * .55 + y1 * .45), (x1, y1)], 40); m = 17; S = []
        for i in range(m): a, b = P[int(i / m * 39)], P[int((i + 1) / m * 39)]; w0, w1 = np.interp([i, i + 1], [0, m], [.0105, .0062]) * r / .10; S.append(([(a[0] - w0 * .85, a[1]), (a[0] + w0 * .85, a[1]), (b[0] + w1 * 1.25, b[1]), (b[0] - w1 * 1.25, b[1])], .25 if i % 2 else -.25, (.46, .29, .15), 1.1 if i % 2 else .85))
        sew(c, S, 0, .0020, .0018, (.14, .08, .04)); F_ = []; o = np.array([x1, y1])
        for t in sorted(np.linspace(-1, 1, n), key=lambda t: -abs(abs(t) - .3)):
            a = t * 1.95; l = r * g.uniform(.92, 1.08) * (1 - .10 * abs(t)); d = np.array([np.sin(a), -np.cos(a)]); C = curve([o, o + d * l * .50 + (0, -.10 * l), o + d * l * .88 + (0, .10 * l + .16 * l * abs(t)), o + d * l * 1.0 + (0, .34 * l + .10 * l * abs(t))], 22); one = []
            for i in range(2, len(C) - 1):
                e = C[i + 1] - C[i]; b = np.arctan2(e[0], -e[1]); k = i / (len(C) - 1); ll = r * .27 * np.sin(np.pi * np.clip(.16 + .80 * k, 0, 1)) ** .7
                for s in (-1, 1): one.append((leafp(C[i][0], C[i][1], b + s * .80, ll, .0078 * r / .10, .35, 7), lie(b + s * .80), ramp([(.10, .215, .095), (.19, .355, .135), (.36, .52, .21)], np.float32(.25 + .45 * (s * np.sign(d[0] + 1e-3) < 0) + .25 * g.random())), 1.0))
            F_ += one + [(np.concatenate([C + (0, -.0011), (C + (0, .0011))[::-1]]), .3, (.62, .60, .30), .95)]
        sew(c, F_, 0, .0010, .0017, (.045, .085, .04), .7, .55, 1.0)
        D_ = [(oval(x1 + s * (.010 + .006 * (j % 3)) * r / .10, y1 + (.012 + .0062 * j) * r / .10, .0042 * r / .10, .0056 * r / .10, 0, 10), 1.57, (.78, .36, .08), g.uniform(.8, 1.1)) for s in (-1, 1) for j in range(5)]; sew(c, D_, .05, .0018, .0016, (.24, .08, .02))
    palm(-.118, yw - .004, -.142, .245, .068, 7); palm(.112, yw - .004, .140, .262, .062, 7); palm(-.010, yw + .004, .004, .165, .125, 9)
    e = c.side; c.patch(c.body * (e < .019) * (c.Y < low), TE, .0026, 1, .0018, (.88, .80, .62), .0058, .6, .15); c.wear(.36, .06, .2)


@design
def lilypad(c):
    g = np.random.default_rng(14); L = c.L; W = float(c.w(L)); c.ground((.030, .110, .150), (.070, .200, .235), (.020, .070, .105), (.050, .145, .170), folds=.5); PG = [(.105, .225, .075), (.190, .355, .110), (.330, .510, .170), (.520, .660, .270)]
    rip = np.sin((c.Y + .006 * np.sin(c.X * 30 + 3 * c.fbm(.1, 3))) * 2 * np.pi / .020 + 4 * c.fbm(.12, 4)); c.dye(st(rip, .72, .95) * st(c.fbm(.06, 8), -.15, .25), (.16, .40, .43), .75)
    def pad(x, y, r, turn, n=13):
        S = []; gap_ = .17; t = np.linspace(gap_, 2 * np.pi - gap_, n + 1) + turn; tone = g.uniform(.30, .62)
        for i in range(n):
            q = np.linspace(t[i], t[i + 1], 5); R = r * (1 + .025 * np.sin(q * 7 + x * 90)); P = np.concatenate([[(x, y)], np.stack([x + R * np.sin(q), y - R * .93 * np.cos(q)], 1)]); m = (t[i] + t[i + 1]) / 2; S.append((P, lie(m), ramp(PG, np.float32(np.clip(tone + .16 * np.cos(m + .7) + .12 * (g.random() - .5), 0, 1))), 1.0))
        return S
    def rim(x, y, r, turn): t = np.linspace(.17, 2 * np.pi - .17, 60) + turn; R = r * (1 + .025 * np.sin(t * 7 + x * 90)); P = np.stack([x + R * np.sin(t), y - R * .93 * np.cos(t)], 1); P = np.concatenate([[(x, y)], P, [(x, y)]]); return P, .0034
    pads = []                                                         # the hem's own row first, they hang over each other
    n = 7
    for i in range(n): u = (i + .5) / n - .5; pads.append((u * W * .94, L - .075 - (.014 if i % 2 else .0), .066 if i % 2 else .072, g.uniform(-2.4, 2.4) * .5))
    hem = list(pads); free = [(-.105, .315, .062, .9), (.120, .290, .070, -.8), (.008, .250, .078, .25), (-.120, .175, .050, 2.2), (.108, .165, .040, -2.0), (-.030, .105, .038, 1.2), (.050, .370, .034, 2.8), (-.040, .372, .030, -.6), (.055, .085, .024, .3)]; sc = (L - .02) / .50; free = [(x, y * sc, r, t) for x, y, r, t in free if abs(x) + r * .3 < float(c.w(y)) / 2]
    for x, y, r, t in free:
        for k, q in ((1.16, .45), (1.32, .28)): c.dye(st(np.abs(np.hypot(c.X - x, (c.Y - y) / .93) - r * k) * PX, 2.4, 1.0), (.36, .62, .62), q)
    m = np.zeros(c.X.shape, F)
    for grp in (free, hem[1::2], hem[0::2]):
        for x, y, r, t in grp: q = sew(c, pad(x, y, r, t), 0, .0016, .0021, (.045, .115, .045), .75, .85, 1.4, clip=c.body); m = np.maximum(m, q) if grp is not free else m; c.cord(c.stroke(rim(x, y, r, t)) * c.body, (.55, .56, .20), .1, .0016, .0044, .3)
    c.mask = c.body & ((c.Y < L - .088) | (m > .5)) & (c.Y < L - .003); c.edge_()
    def lotus(x, y, r):
        S = []
        for k, (l, w, y_, cols) in enumerate(((1.0, .46, .10, (.80, .36, .50)), (.90, .46, .04, (.90, .54, .65)), (.70, .42, .0, (.96, .74, .80)))):
            N = (9, 7, 5)[k]; ang = np.linspace(-1.45 + .18 * k, 1.45 - .18 * k, N)
            for a in sorted(ang, key=lambda v: -abs(v)): S.append((leafp(x + np.sin(a) * r * .10, y - np.cos(a) * r * .05, a, r * l * (1 - .16 * abs(a)), r * w, .52, 11, 0, .8), lie(a), cols, 1.02 - .10 * abs(a) + .05 * g.normal())); q = leafp(x + np.sin(a) * r * .10, y - np.cos(a) * r * .05, a, r * l * (1 - .16 * abs(a)), r * w * .46, .40, 9, 0, .9); S.append((q, lie(a), mix(rgb(cols), rgb((1, .95, .93)), .60), 1.0))
        for a in (-1.5, -.9, .9, 1.5): S.insert(0, (leafp(x, y + r * .06, a * 1.12, r * .92, r * .40, .5), lie(a), (.30, .43, .17), .9))
        S += [(oval(x + d * r * .075, y - r * .10 - .02 * r * (2 - abs(d)), r * .040, r * .085, 0, 8), 1.57, (.95, .74, .26), 1) for d in range(-2, 3)]; sew(c, S, .04, .0017, .0018, (.36, .10, .18), .8, .8, 1.0)
    lotus(.012, .262 * sc, .070); lotus(-.098, .322 * sc, .042); lotus(.106, .168 * sc, .030); lotus(hem[5][0], hem[5][1] - .005, .036); lotus(hem[1][0], hem[1][1] - .002, .030)
    # a frog on the right pad
    x, y = .124, .292 * sc; fg = (.36, .56, .16); S = []
    for s in (-1, 1): S += [(oval(x + s * .0190, y + .011, .0115, .0068, s * .9), .8 * s, fg, .80), (leafp(x + s * .022, y + .014, s * 2.2, .020, .0070), 1, fg, .95), (leafp(x + s * .0115, y - .006, s * 1.2, .020, .0060), 1, fg, .88)]
    S += [(oval(x, y + .004, .0150, .0205), 1.57, fg, 1.0), (oval(x, y - .014, .0128, .0100), 0, fg, 1.12), (leafp(x, y + .020, 0, .030, .0055), 1.57, (.66, .72, .30), 1)] + [(oval(x + s * .0085, y - .0205, .0046, .0046, 0, 10), 0, (.90, .70, .20), 1) for s in (-1, 1)] + [(oval(x + s * .0088, y - .0208, .0020, .0026, 0, 8), 0, (.03, .03, .02), 1) for s in (-1, 1)]; sew(c, S, .03, .0024, .0018, (.07, .13, .03), .8, .9, 1.2)
    x, y = -.052, .060 * sc + .012; S = [(leafp(x, y, a, l, .0125, .6), lie(a), (.55, .78, .80), q) for a, l, q in ((-1.25, .042, 1.0), (1.25, .042, 1.0), (-1.80, .038, .85), (1.80, .038, .85))] + [(oval(x, y, .0040, .0068), 1.57, (.16, .42, .62), 1)] + [(oval(x + .0006 * j, y + .009 + .0068 * j, .0021, .0036, 0, 8), 1.57, (.20, .52, .72), 1.1 if j % 2 else .85) for j in range(6)] + [(oval(x, y - .008, .0042, .0034), 0, (.72, .30, .16), 1)]; sew(c, S, .15, .0014, .0016)
    e = c.side; b = (e < .017) * (c.Y < L - .10); c.patch(c.body * b, (.70, .55, .17), .0026, 1, .0020, (.30, .24, .08), .0055, .7, .2); c.wear(.18, .03, .12)


if __name__ == "__main__":
    A = sys.argv[1:]; out = (gear_paths.WORK + "/scratch/round_n/cloaks/out")
    if "--out" in A: i = A.index("--out"); out = A[i + 1]; A = A[:i] + A[i + 2:]
    for s in A: t = time.time(); c = Loom(s, seed=21); D[s](c); c.finish(out + "/%s/tex_src/cloak" % s, out + "/%s/work" % s, relief=.9); print("CLOAK %s %.0f s, cloth %.2f long, %.2f..%.2f wide" % (s, time.time() - t, c.L, c.wr[0], c.wr[-1]), flush=True)
