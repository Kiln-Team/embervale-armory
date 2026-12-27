"""Blender (headless): the Dunesting's claw, made anew: a pincer's long finger as a blade: a body of chitin with tubercles, plates that overlap along its back and carry the spines, an edge of
clear horn, light under the shell; the short finger, the scorpion's tail as the pommel. Size, curve and grip as before. -> claw_n/shape/glb/claw.glb"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wild import *  # noqa
begin_(); S.p = NS(S1=p.GOLD, S2=p.TUSK, S3=p.HIDE)
n = 72; k = np.linspace(0, 1, n); ang = ip(k, [0, .30, .70, 1], [-.16, -.05, .22, .62]); st_ = .640 / (n - 1); y = -np.cumsum(np.sin(ang)) * st_; z = .090 + np.cumsum(np.cos(ang)) * st_; C = np.stack([0 * k, y, z], -1); T = unit(np.gradient(C, axis=0)); O = np.cross(T, X_); O *= np.sign(-O[:, 1:2] + 1e-9); hw = ip(k, [0, .06, .25, .5, .75, .92, 1], [.020, .030, .036, .044, .036, .016, .0006]); we = hw.copy()
for i in range(9): c = .14 + .080 * i; we -= .0042 * np.exp(-((k - c) / .010) ** 2)      # the edge runs in shallow bites, as on a claw's finger
E, B = C + O * we[:, None], C - O * hw[:, None]; tp = ip(k, [0, .10, .85, 1], [1.25, 1.15, .85, .10]); on = sm(k, .06, .08) * (1 - sm(k, .80, .83)); blade(E, B, tp, ip(k, [0, .1, .5, .9, 1], [.20, .30, .34, .40, .5]), 1 - .455 * 2 * hw / (we + hw), on, 5, .0088, .024, body=p.CHITIN, edge=p.PORC)
at = lambda q, a: np.array([np.interp(q, k, (E + (B - E) * a)[:, i]) for i in range(3)]); vec = lambda q, M: unit(np.array([np.interp(q, k, M[:, i]) for i in range(3)])); tk = lambda q: float(np.interp(q, k, tp)) * .0088
N = 10; edges = np.linspace(.035, .945, N + 1)
for i in range(N - 1, -1, -1):                                       # plates, each one's end over the next
    k0, k1 = edges[i] - .006, edges[i + 1] + .016; t = np.linspace(0, 1, 7); al = np.array([.655, .672, .76, .87, .96, 1.035, 1.075]); xl = np.array([1.02, 1.26, 1.42, 1.36, 1.10, .62, .0]); R = []
    for v in t: q = min(k0 + (k1 - k0) * v, .985); o = -vec(q, O); lf = .0004 + .0040 * v ** 1.6 * (1 - .35 * i / N); half = [at(q, a) + X_ * (tk(q) * x + (lf if x > .1 else 0)) + o * (lf * (a - .60) * 2.6) for a, x in zip(al, xl)]; R.append(half + [h * [-1, 1, 1] for h in half[:-1][::-1]])
    R = np.array(R); mid = np.array([at(min(k0 + (k1 - k0) * v, .985), .80) for v in t]); pl = p.ELYTRA; face(R, uvs(pl, np.linspace(.02, .98, 13)[None], .02 + .96 * t[:, None]), R - mid[:, None], "plate"); In = R[-1] + (mid[-1] - R[-1]) * .16 - vec(k1, T) * .002; F = np.stack([R[-1], In]); face(off(F), uvs(pl, np.linspace(.02, .98, 13)[None], np.array([[.95], [.99]])), vec(k1, T) + 0 * F, "lip")
    if 1 <= i <= 8: q = (k0 + k1) / 2; o, t_ = -vec(q, O), vec(q, T); b = at(q, 1.05); s_ = 1.1 - .055 * i; horn(np.array([b - o * .006, b + o * .008 * s_ + t_ * .002, b + o * .017 * s_ + t_ * .008, b + o * .023 * s_ + t_ * .018]), .0088 * s_, rope_=0, seg=10, place=p.TUSK)
    for x in (1, -1):
        for j, v in enumerate((.30, .55, .78)): q = k0 + (k1 - k0) * v; c = at(q, .80) + X_ * x * (tk(q) * 1.42 + .0004 + .0040 * v ** 1.6 * (1 - .35 * i / N)); lathe([(.0024, -.0006), (.0019, .0010), (0, .0018)], p.TUSK, c, (x, 0, 0), 7, "bead")
for x in (1, -1):
    for i in range(22): q = .07 + .036 * i; c = at(q, .435 + .018 * math.sin(i * 2.2)) + X_ * x * tk(q) * 1.03; r = .0021 - .0004 * (i % 3); lathe([(r, -.0006), (r * .8, r * .5), (0, r * .8)], p.CHITIN, c, (x, 0, 0), 6, "bead")
# ---- the short finger
q = np.linspace(0, 1, 40); F_ = np.stack([0 * q, -.024 - .091 * np.sin(q * 2.2) + .020 * q + .016 * np.clip(1 - q / .12, 0, 1), .088 + .232 * q], -1); T1 = unit(np.gradient(F_, axis=0)); e = np.cross(T1, X_); r = .0210 * (1 - q) ** .62 * ip(q, [0, .03, .08], [.35, .8, 1]) * (1 + .10 * np.abs(np.sin(q * np.pi * 5)) ** .5 * (q < .8)) + .0004; a = np.linspace(0, TAU, 15); Gf = F_[:, None] + (e[:, None] * np.cos(a)[None, :, None] + X_ * np.sin(a)[None, :, None] * .72) * r[:, None, None]; face(Gf, uvs(p.ELYTRA, .02 + .96 * a[None] / TAU, .02 + .96 * q[:, None]), Gf - F_[:, None], "finger"); s = np.sign(e[:, 1:2])
for j, L in ((9, .013), (14, .016), (19, .014), (24, .011), (28, .008)): o = e[j] * s[j]; b = F_[j] + o * r[j] * .8; horn(np.array([b, b + o * L * .5 + T1[j] * .001, b + o * L * .85 + T1[j] * L * .3, b + o * L + T1[j] * L * .7]), L * .38, rope_=0, seg=8)
# ---- the knuckle, the grip, the tail
q = np.linspace(-1, 1, 15); a = np.linspace(0, TAU, 25); rk = .0315 * np.sqrt(np.clip(1 - (q * .93) ** 2, 0, 1)) + .004; Gk = np.stack([np.outer(rk, np.cos(a)) * .82, np.outer(rk, np.sin(a)) * 1.12 - .004, np.repeat((.092 + .021 * q)[:, None], 25, 1)], -1); face(Gk, uvs(p.ELYTRA, .02 + .96 * a[None] / TAU, .02 + .96 * (q[:, None] + 1) / 2), Gk - np.array([0, -.004, .092]), "knuckle")
collar([(.0150, .0580), (.0205, .0595), (.0232, .0640), (.0232, .0690), (.0212, .0725), (.0245, .0760), (.0245, .0800), (.0200, .0830)], (0, 0, 0), 1.2); wound(-.072, .058, .0146, 1.25, p.HIDE, p.GOLD, .0150, .0016, 0, 14); [rivet((x * .0252, -.004 + sg * .013, .092), (x, 0, 0), .0036, p.GOLD, 9) for x in (1, -1) for sg in (-1, 1)]
def seg(c, d, r, h, place=None):
    d = unit(np.asarray(d, float)); rows = [(r * .62, -h), (r * .90, -h * .72), (r, -h * .25), (r * 1.04, h * .15), (r * .96, h * .55), (r * .72, h * .92), (r * .4, h)]; lathe([(a_, b_) for a_, b_ in rows], place or p.ELYTRA, c, d, 16, "segment")
    e1 = unit(np.cross(d, X_)); [lathe([(r * .15, -r * .1), (r * .11, r * .12), (0, r * .2)], p.TUSK, np.asarray(c) + (X_ * math.cos(A) + e1 * math.sin(A)) * r * 1.0 + d * h * .1, X_ * math.cos(A) + e1 * math.sin(A), 6, "bead") for A in np.linspace(0, TAU, 9)[:-1]]
collar([(.0150, -.0850), (.0190, -.0830), (.0205, -.0790), (.0190, -.0750), (.0150, -.0730)], (0, 0, 0), 1.16); seg((0, .002, -.096), (0, .06, -1), .0200, .0150); seg((0, .006, -.122), (0, .18, -1), .0182, .0140)
c = np.array([0, .0135, -.1545]); q = np.linspace(-np.pi / 2, np.pi / 2, 11); d = unit(np.array([0, .25, -1.])); lathe([(max(.0190 * math.cos(v), 0), .0215 * math.sin(v)) for v in q], p.LIGHT, c, d, 18, "venom"); e1 = np.cross(d, X_)
for A in np.linspace(0, TAU, 8)[:-1]: v = np.linspace(-1.35, 1.35, 11); o = X_ * math.cos(A) + e1 * math.sin(A); L = c + o * (.0200 * np.cos(v))[:, None] + d * (.0226 * np.sin(v))[:, None]; T1 = unit(np.gradient(L, axis=0)); s_ = np.cross(d, o); sweep(L, s_ + 0 * L, np.cross(T1, s_), cham(.45, .45), .0026 * (1.5 - np.cos(v) * .6), .0017, p.ELYTRA, "rib", hard=False)
horn(np.array([c + d * .017, c + d * .029 + Y_ * .001, c + d * .041 + Y_ * .010, c + d * .046 + Y_ * .024, c + d * .043 + Y_ * .040]), .0125, rope_=0, place=p.ELYTRA)
save(os.path.join(SETS, "claw_n", "shape"), "claw")
