"""Blender (headless): the Nightglass axe, made anew: a bearded fan of knapped obsidian with a worked edge, a vein of light where its core was split, steel jaws, a beak and a crown of splinters.
Haft, grips, length and charms as before. -> glass_n/shape/glb/axe.glb"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glass import *  # noqa
from kit3 import shaft
begin_(); S.p = NS(S1=p.IRON, S2=p.HAFT, S3=p.HIDE); Z = .500
shaft(-.640, .640, .0165, p.HAFT, 0, vs=1.2)
for a_, b_, r in ((-.125, .125, .0202), (-.520, -.330, .0192)): wound(a_, b_, r, 1.05, p.HIDE, p.IRON, .0175, .0018, 0, 14)
by = lambda z: 0.0
for z in (-.525, -.325, -.130, .130, .18, .25, .37): turned_([(.0165, z - .0085), (.0232, z - .0060), (.0250, z), (.0232, z + .0060), (.0165, z + .0085)], p.IRON, (0, by(z), 0), seg=8, faces=True)
turned_([(.0060, -.735), (.0150, -.722), (.0262, -.690), (.0272, -.668), (.0205, -.644), (.0170, -.630)], p.IRON, seg=8, faces=True); shard((0, 0, -.715), (0, 0, -1), .105, .0190, 1, flat=.9)
# ---- the blade: horn, belly, beard; its vein lies across it
E_ = curve(np.c_[0 * np.arange(9), [(-.196, .834), (-.243, .775), (-.279, .700), (-.299, .610), (-.303, .515), (-.292, .420), (-.268, .330), (-.233, .245), (-.186, .172)]], 80)[:, 1:]; k = np.linspace(0, 1, 80); I_ = np.c_[-.030 + 0 * k, Z + .100 - .190 * k]
def at2(a, k_): e, i = (np.stack([ip(k_, k, A[:, v]) for v in (0, 1)], -1) for A in (E_, I_)); P = i + (e - i) * np.asarray(a)[..., None]; P[..., 1] = Z + (P[..., 1] - Z) * (1 - .40 * np.sin(np.pi * np.clip(a, 0, 1)) ** 1.1); return P
V0, V1 = .350, .395; kv = np.linspace(0, 1, 80); prof_in = lambda a: ip(a, [0, 1], [.0200, .0150]); prof_out = lambda a: ip(a, [0, .10, .45, .80, 1], [.0142, .0142, .0098, .0040, .0004])
bowed = lambda E, I: None
def fan(a0, a1, prof, seed, big, small, depth, m, edge=True):
    """a stretch of the fan between two lines across it, bowed with its outline"""
    import glass as g; n0 = len(BLOWS); q = np.random.default_rng(seed); cut_ = np.sort((np.arange(big) + .5 + q.uniform(-.2, .2, big)) / big); mid = np.r_[0, (cut_[1:] + cut_[:-1]) / 2, 1]; kk = np.unique(np.r_[np.linspace(0, 1, 64), mid[1:-1]]); j = np.clip(np.searchsorted(mid, kk, "right") - 1, 0, big - 1); f = (kk - mid[j]) / (mid[j + 1] - mid[j]); nick = depth * np.sin(np.pi * np.clip(f, 0, 1)) ** .8 * (.7 + .6 * q.random(big)[j]) * np.clip(np.minimum(kk, 1 - kk) * 14, 0, 1)
    M = np.asarray(m, float); Lk = np.linalg.norm(at2(np.full(len(kk), 1.), kk) - at2(np.full(len(kk), .9), kk), axis=1) * 10; side = np.clip(np.minimum(kk, 1 - kk) / .035, 0, 1) ** .6
    for x in (1, -1):
        P = np.stack([np.c_[x * np.maximum(prof(b) * (.12 + .88 * side), .0005), at2(a0 + (a1 - a0) * b - (nick / Lk) * b ** 3, kk)] for b in M], 1); face(off(P), uvs(p.GLASS, (.02 + .96 * M)[None] if edge else (.02 + .50 * M)[None], (.02 + .96 * kk)[:, None]), np.broadcast_to(X_ * x, P.shape), "glass")
    for e_ in (0, -1):                                               # the thin upper and lower sides
        P = np.stack([np.c_[x * np.maximum([prof(b) * .12 for b in M], .0005), at2(a0 + (a1 - a0) * M, np.full(len(M), kk[e_]))] for x in (1, -1)], 1); face(off(P), uvs(p.GLASS, np.array([[.9, .98]]), (.02 + .96 * M)[:, None]), np.broadcast_to(np.array([0, 0, 1. if e_ == 0 else -1.]), P.shape), "side")
    for x in (1, -1):
        for c0 in cut_: e, i_ = at2(np.array([a1]), np.array([c0]))[0], at2(np.array([a0]), np.array([c0]))[0]; ln = np.linalg.norm(i_ - e); BLOWS.append(dict(x=x, p=e.tolist(), d=((i_ - e) / ln + q.normal(0, .10, 2)).tolist(), L=float(ln * q.uniform(.70, 1.12)), W=float(np.linalg.norm(at2(np.array([a1]), np.array([min(c0 + .5 / big, 1)]))[0] - at2(np.array([a1]), np.array([max(c0 - .5 / big, 0)]))[0]) * q.uniform(1.2, 1.6)), big=1, z=float(q.random() * .35)))
        for c0 in (np.arange(small) + q.random(small)) / max(small, 1): e, i_ = at2(np.array([a1]), np.array([c0]))[0], at2(np.array([a0]), np.array([c0]))[0]; ln = np.linalg.norm(i_ - e); BLOWS.append(dict(x=x, p=e.tolist(), d=((i_ - e) / ln + q.normal(0, .22, 2)).tolist(), L=float(q.uniform(.012, .040)), W=float(q.uniform(.9, 1.7) * .70 / small), big=0, z=float(q.random() * .3)))
fan(V1, 1.0, prof_out, 5, 11, 46, .0075, (0, .08, .22, .40, .58, .76, .90, 1)); fan(0, V0, prof_in, 9, 5, 0, .0, (0, .3, .6, .9, 1), False)
kk = np.linspace(.0, 1, 40); seam(at2(np.full(40, (V0 + V1) / 2), kk), ip(kk, [0, .1, .9, 1], [.0035, .0075, .0075, .0035]), .0095 * np.clip(np.minimum(kk, 1 - kk) / .06 + .1, 0, 1))
for c0 in (.20, .5, .80): A = np.linspace(V0 - .12, V1 + .10, 7); C2 = at2(A, np.full(7, c0)); t = np.linspace(-1, 1, 7); C = np.c_[0 * t + .0176 - .0022 * t ** 2, C2]; T = unit(np.gradient(C, axis=0)); [sweep(C * [x, 1, 1], np.cross(T, X_), X_, cham(.3, .5), .0070 * (1.1 - .6 * np.abs(t)), .0022, p.IRON, "stitch") for x in (1, -1)]
# ---- the socket with its jaws, the eye
t = np.linspace(-1, 1, 11); sweep(np.stack([0 * t, 0 * t, Z + .150 * t], -1), X_, Y_, cham(.45, .30), .0250 * ip(np.abs(t), [0, .6, 1], [1, .98, .74]), .0440 * ip(np.abs(t), [0, .55, .85, 1], [1.08, 1, .70, .55]), p.IRON, "socket")
for sg in (1, -1):
    eye((sg * .0250, 0, Z), (sg, 0, 0), .050, .0285)
    for s in (1, -1): q = np.linspace(0, 1, 10); C = np.stack([sg * ip(q, [0, .4, 1], [.0245, .0235, .0185]), -.030 - .100 * q, Z + s * (.060 + .045 * q + .030 * q ** 2)], -1); T = unit(np.gradient(C, axis=0)); sweep(C, np.cross(T, X_), X_, cham(.35, .5), .0165 * ip(q, [0, .5, .85, 1], [1.1, .8, .55, .05]), .0045 * ip(q, [0, .7, 1], [1, .8, .3]), p.IRON, "jaw", caps=False); [rivet(C[i] + X_ * sg * .0040, (sg, 0, 0), .0048, p.IRON, 10) for i in (2, 5)]
    [rivet((sg * .0245, y_, Z + z_), (sg, 0, 0), .0056, p.IRON, 10) for y_, z_ in ((.026, .078), (.026, -.078))]
# ---- the beak behind, the crown of splinters
yb = np.linspace(.028, .186, 24); kb = np.linspace(0, 1, 24); mid = Z + .012 + .010 * np.sin(kb * 2.2) - .046 * kb ** 2; wu = .058 * (1 - kb) ** .62 + .0006; pb = lambda a: ip(a, [0, .4, .8, 1], [.0165, .0125, .0050, .0004]); C2 = np.c_[yb, mid]
for sg, sd in ((1, 31), (-1, 32)): half(np.c_[yb, mid + sg * wu], C2, pb, sd, 4, 12, .0040, m=(0, .3, .6, .85, 1), n=22)
for i, (c, d, L, r) in enumerate((((0, -.004, Z + .100), (0, -.06, 1), .234, .0290), ((0, -.022, Z + .100), (0, -.55, 1), .120, .0200), ((0, .024, Z + .100), (0, .50, 1), .130, .0215))): shard(c, d, L, r, 20 + i, flat=.55)
turned_([(.0200, Z + .118), (.0300, Z + .124), (.0300, Z + .138), (.0220, Z + .146)], p.IRON, flat=1.1, seg=8, faces=True)
done("axe", "years_soft/glb/axe.glb")
