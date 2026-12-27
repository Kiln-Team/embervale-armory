"""Blender: legs.py -- <set>: trousers of settled cloth (legs_l/legs3.py) for dunewalker, sunlily, lapis, glasswing -> <set>_n/glb/legs_rigged.glb. Angles: 0 = front, - = the leg's outer side"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "legs_l"))
from legs3 import *  # noqa
name = sys.argv[-1]; p = begin(os.path.abspath(os.path.join(HERE, "..", name + "_n")), "legs"); hard = None; around0 = around; around = lambda z, hw, off, r, **k: around0(z, hw, off, r, **dict(k, cols=min(k.get("cols", 61), 41), rows=min(k.get("rows", 5), 4)))


def thin(o, most):
    """fewer triangles: flat stretches first, edges and pictures stay"""
    n = sum(len(q.vertices) - 2 for q in o.data.polygons)
    if n > most: m = o.modifiers.new("thin", "DECIMATE"); m.ratio = most / n; m.use_collapse_triangulate = True; bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier="thin"); [setattr(q, "use_smooth", True) for q in o.data.polygons]
    print("PARTS thinned from", n, "to", sum(len(q.vertices) - 2 for q in o.data.polygons)); return o


def leafy_(root=.34, mid=-.15, tip=.05): return lambda u, v: (u * np.interp(v, [-1, mid - .35, mid, .35, .75, 1], [root, .86, 1, .80, .42, tip]), v)
def disc_(u, v): return u * np.sqrt(1 - v * v / 2), v * np.sqrt(1 - u * u / 2)
def star_(n=8, deep=.38, odd=.62):
    def f(u, v):
        r, a = np.maximum(np.abs(u), np.abs(v)), np.arctan2(u, v); k = a / TAU * n; i = np.round(k); q = np.abs(k - i) * 2; top = np.where(np.mod(i, 2) == 0, 1.0, odd); R = 1 / (q / deep + (1 - q) / top); return r * R * np.sin(a), r * R * np.cos(a)
    return f
def petal_(zc, ac, h, w, t, r, off, rim=p.S1, puff=.003, rows=13, cols=9, thick=.0026, **k):
    """a petal whose root lies at (zc, ac), lying on the cloth, pointing to t (0 = up, + = inwards)"""
    x = math.sin(t) * h * .92; return patch(zc + math.cos(t) * h * .92, ac + x / .072, h, w, r, off=off, puff=puff, turn=-t, rag=0, thick=thick, rows=rows, cols=cols, fit=leafy_(**k), cover=.9, soft_=4, rim=rim)
def gem(z, a, off, r, stone, setting): c, n = dot(a, z, off); lathe([(r * 1.25, -.002), (r * 1.45, .001), (r * 1.30, .0034), (r * .95, .0034)], setting, c, n, 16, "setting"); lathe([(r, .002), (r * .86, .0046), (r * .5, .0066), (0, .0072)], stone, c, n, 14, "stone")
def bound(z0, z1, n, off, r, hw=.0125, tilt=.006, seed=0):
    """a wrapped bandage: turns one over the other, each a little askew"""
    q = np.random.default_rng(seed)
    for i, z in enumerate(np.linspace(z1, z0, n)): around(z, hw * q.uniform(.92, 1.08), off + .0007 * (i % 2), r, tilt=tilt * (1 if i % 2 else -1) * q.uniform(.6, 1.2), wave=.0014, thick=.0024, cover=.75, cols=57, rows=4, shingle=.0016, phase=q.uniform(0, 6), vs=.20)


if name == "dunewalker":
    # wide desert trousers, caught under the knee by an ochre wrap; hide on the knees, a teal strip of hawk's stitching down the side
    drape(.44, long=((.40, 0), (.47, .12), (.53, .25), (.60, .18), (.70, .15), (.80, .08), (.92, .03)), wide=((.43, 0), (.49, .10), (.56, .26), (.70, .22), (.82, .06), (.88, 0)), room=((.44, .004), (.475, .010), (.53, .028), (.64, .030), (.74, .023), (.80, .013), (.88, .006), (.96, .002), (1.05, .0006)), bands=((.468, .016, .0020),), seed=4)
    def parts(s):
        seamline(IN + .15, .80, .49, p.S4); K_ = .562
        a_ = OUT + .05; Z = np.linspace(.965, .505, 46); st_ = np.linspace(-1, 1, 5); R = reachz(np.full(46, a_), Z); lay(a_ + st_[None] * .0165 / R[:, None], Z[:, None], .0024 - .0010 * st_[None] ** 2, p.M2, "stripe", np.stack(np.broadcast_arrays(.5 + .46 * st_[None], .02 + .96 * np.linspace(1, 0, 46)[:, None]), -1), 2, .0016)
        for sd in (-1, 1): cord(np.full(60, a_) + sd * .0178 / np.interp(np.linspace(0, 1, 60), np.linspace(0, 1, 46), R[::1]), np.linspace(.965, .505, 60), .0014, .0011, p.S2, 4, "piping")
        P, n = patch(K_ + .004, .02, .066, .056, p.S3, off=.0040, puff=.0052, stitch=None, seed=3 + s, rag=.03, rows=19, cols=19, fit=lambda u, v: (u * (1 - .16 * np.clip(-v, 0, 1) ** 2) * np.sqrt(1 - .30 * v * v), v * np.sqrt(1 - .22 * u * u)), cover=.7, soft_=3, thick=.0034); sew(hoop(P), hoop(n), P.reshape(-1, 3).mean(0), p.S4, .0088, .0046, .0010, 4)
        for z, w in ((K_ + .022, .046), (K_ - .000, .050), (K_ - .022, .044)): a = np.linspace(-w, w, 9) / .078 + .02; cord(a, z + .003 * np.cos(np.linspace(-1.5, 1.5, 9)), .0104, .0013, p.S4, 4, "quilting")
        for z, t in ((K_ + .046, .010), (K_ - .046, -.004)): around(z, .0072, .0030, p.S3, tilt=-t, cover=.9, cols=53, a0=.70, a1=TAU - .66, thick=.0028, rows=4); c, n = dot(OUT + .30, z + t * .95, .0070); K2 = np.cross(n, Z_); q = np.linspace(0, TAU, 19); sq = lambda x: np.sign(x) * np.abs(x) ** .5; tube(c + K2 * (.0105 * sq(np.cos(q)))[:, None] + Z_ * (.0112 * sq(np.sin(q)))[:, None], .0017, p.S1, "buckle", 6, 9); tube(np.stack([c + K2 * .010, c + n * .002, c - K2 * .010]), .0012, p.S1, "buckle", 5, 9)
        bound(.452, .487, 4, .0032, p.S2, .0112, .005, 3 + s)
        around(.735, .0105, .0032, p.S3, tilt=.012, cover=1, cols=57, thick=.0030, rows=4); P, n = patch(.700, OUT + .10, .044, .030, p.S3, off=.0070, puff=.0100, seed=8, rag=.0, rows=13, cols=11, cover=1, soft_=4, thick=.004); P2, n2 = patch(.722, OUT + .10, .021, .032, p.S3, off=.0135, puff=.0085, seed=9, rag=0, rows=9, cols=11, cover=1, soft_=4, thick=.003, fit=lambda u, v: (u * (1 - .35 * np.clip(-v, 0, 1) ** 2), v)); sew(hoop(P), hoop(n), P.reshape(-1, 3).mean(0), p.S4, .0080, .0036, .0008, 5); gem(.708, OUT + .10, .0215, .0046, p.S1, p.S1)      # a small pouch
    tris, laid = 16500, 9000
elif name == "sunlily":
    # cream linen in soft long folds, a lily opens over each knee, saffron silk wound under it. Kept slim above the knee: a cloth skirt hangs over it
    drape(.43, long=((.40, 0), (.45, .06), (.52, .16), (.60, .10), (.70, .10), (.82, .05), (.92, .02)), wide=((.43, 0), (.50, .07), (.60, .13), (.75, .12), (.86, 0)), room=((.44, .003), (.50, .012), (.56, .014), (.62, .010), (.74, .009), (.80, .008), (.88, .005), (.96, .002), (1.05, .0006)), bands=((.470, .018, .0018),), seed=7)
    def parts(s):
        seamline(OUT, .985, .50, p.S4, hw=.0058, off=.0026, soft_=3); seamline(IN + .15, .80, .50, p.L_B); r_ = .076
        for sd in (-1, 1): cord(OUT + sd * .0072 / r_ + 0 * np.linspace(0, 1, 60), np.linspace(.975, .505, 60), .0022, .0011, p.S1, 4, "piping")
        around(.512, .0150, .0036, p.M2, tilt=.003, cover=.8, cols=61, thick=.0022, rows=5, puff=.0014); [around(z, .0021, .0062, p.S1, tilt=.003, cover=.8, cols=57, thick=.0016, rows=3) for z in (.4985, .5265)]
        b = .5300
        for t, h, w, o in ((-1.02, .036, .0165, .0044), (1.02, .036, .0165, .0044), (-.52, .047, .0190, .0066), (.52, .047, .0190, .0066), (0, .054, .0205, .0088)): petal_(b, 0, h, w, t, p.M1, o)
        for t in (-.42, -.14, .14, .42): q = np.linspace(0, 1, 7); cord(math.sin(t) * (.012 + .036 * q) / r_, b + .004 + math.cos(t) * (.012 + .036 * q) + 0 * q, .0128, np.linspace(.0010, .0008, 7), p.S1, 4, "stamen"); c, n = dot(math.sin(t) * .050 / r_, b + .004 + math.cos(t) * .050, .0136); lathe([(0, -.0026), (.0024, -.0010), (.0024, .0010), (0, .0026)], p.S5, c, n, 8, "anther")
        gem(b - .002, 0, .0098, .0068, p.S5, p.S1); bound(.443, .488, 5, .0030, p.S4, .0112, .005, 5 + s)
        c, n = dot(OUT + .5, .480, .0078); lathe([(0, -.0062), (.0060, -.0036), (.0070, 0), (.0060, .0036), (0, .0062)], p.S4, c, np.cross(n, Z_), 10, "knot")
        for k, ln in ((-.30, .056), (.22, .068)): q = np.linspace(0, 1, 9)[:, None]; sd = np.cross(n, Z_); C = c + (-Z_ + sd * k) * ln * q + n * (.0035 * np.sin(q * 4) + .001); loft(C, sd, n, np.linspace(.0036, .0078, 9), .0011, p.S4, "tail", 6, 8, .4)
    tris, laid = 16000, 9400
elif name == "lapis":
    # night-blue cloth, quilted over the thigh; on the knee a brass star of eight points on a padded disc of sky, pale bandages below
    def quilt(a, z, r, side): u, v = a / TAU * 14, z / .040; k = np.abs(np.sin(np.pi * (u + v)) * np.sin(np.pi * (u - v))); return (.0036 * k ** .55 - .0008) * (sm_(z, .60, .625) * (1 - sm_(z, .775, .80)))
    drape(.43, long=((.40, 0), (.46, .08), (.53, .17), (.60, .07), (.72, .04), (.86, .02)), wide=((.43, 0), (.50, .06), (.58, .09), (.75, .06), (.86, 0)), room=((.44, .003), (.50, .012), (.56, .013), (.62, .008), (.74, .007), (.80, .007), (.88, .005), (.96, .002), (1.05, .0006)), bands=((.468, .016, .0018), (.607, .006, .0028)), relief=quilt, seed=9)
    def parts(s):
        seamline(OUT, .985, .50, p.S1, hw=.0030, off=.0014); seamline(IN + .15, .80, .50, p.S4, hw=.0036)
        for z, o in ((.607, .0034), (.790, .0030)): around(z, .0088, o, p.M1, tilt=.002, cover=.8, cols=61, thick=.0022, rows=5); [around(z + d, .0017, o + .0022, p.S1, tilt=.002, cover=.8, cols=57, thick=.0014, rows=3) for d in (-.0078, .0078)]
        P, n = patch(.552, .0, .043, .043, p.M1, off=.0046, puff=.0060, rag=0, rows=17, cols=17, fit=disc_, cover=.8, soft_=4, thick=.0034); tube(np.concatenate([hoop(P), hoop(P)[:2]]) + np.concatenate([hoop(n), hoop(n)[:2]]) * .0008, .0026, p.S1, "rim", 6, 9)
        a = np.linspace(0, TAU, 25)
        for t in a[:-1:2]: c, n_ = dot(math.sin(t) * .0360 / .078, .552 + math.cos(t) * .0360, .0096); lathe([(.0021, -.001), (.0021, .0006), (0, .0018)], p.S1, c, n_, 7, "stud")
        patch(.552, 0, .034, .034, p.S1, off=.0092, puff=.0050, rag=0, rows=17, cols=17, fit=star_(8, .30, .60), cover=1, soft_=6, thick=.0024); gem(.552, 0, .0150, .0066, p.S5, p.S1)
        for z in (.578, .524): around(z, .0052, .0030, p.S3, cover=.9, cols=49, a0=.50, a1=TAU - .50, thick=.0026, rows=4)
        bound(.443, .497, 6, .0030, p.S4, .0112, .005, 7 + s)
        for i, (da, z) in enumerate(((-.62, .735), (-.18, .690), (.34, .742), (.62, .675), (-.80, .655), (.10, .640))): patch(z, da + .1 * s, .0066 + .0022 * (i % 2), .0066 + .0022 * (i % 2), p.S1, off=.0030, puff=.0012, rag=0, rows=9, cols=9, fit=star_(4, .24, 1), cover=1, soft_=3, thick=.0014)
    tris, laid = 15000, 9900
else:
    # moss-green cloth, over each knee two wing cases of a rose chafer; reeds bound to the thigh's outer side
    drape(.44, long=((.40, 0), (.46, .10), (.52, .22), (.60, .13), (.70, .12), (.80, .07), (.92, .02)), wide=((.43, 0), (.49, .10), (.58, .16), (.72, .14), (.86, 0)), room=((.44, .004), (.47, .012), (.52, .022), (.62, .022), (.74, .018), (.80, .012), (.88, .006), (.96, .002), (1.05, .0006)), bands=((.474, .008, .0022), (.660, .007, .0030), (.735, .008, .0030)), seed=12)
    def parts(s):
        seamline(IN + .15, .80, .49, p.S4)
        for z, t in ((.735, .006), (.660, .002), (.496, 0)): around(z, .0076, .0030, p.S3, tilt=t, cover=1, cols=57, thick=.0030, rows=4)
        for i in range(5):                                           # five reeds, cut at a slant, tied to two straps
            a = OUT + (i - 2) * .135; z1, z0 = .782 - .010 * abs(i - 2) + .006 * (i % 2), .630 + .009 * abs(i - 2); q = np.linspace(0, 1, 13); Z = z0 + (z1 - z0) * q; kn = 1 + .16 * (np.exp(-((q - .33) / .03) ** 2) + np.exp(-((q - .70) / .03) ** 2)); R = np.maximum.accumulate(reachz(np.full(13, a), Z)[::-1])[::-1] * 0 + reachz(np.full(13, a), Z).max(); C = legx(Z) + ways(np.full(13, a)) * (R + .0085)[..., None] if np.ndim(R) else legx(Z) + ways(np.full(13, a)) * (R + .0085); tube(C, .0050 * kn, p.S2, "reed", 8, 7); e = unit(C[-1] - C[-2]); lathe([(.0050, 0), (.0036, .0006), (.0032, -.004), (0, -.004)], p.S2, C[-1], e, 8, "reed")
        for z in (.735, .660): a = np.linspace(OUT - .36, OUT + .36, 15); [cord(a, z + d + 0 * a, .0148, .0015, p.S4, 5, "binding", ease_=6) for d in (-.0036, 0, .0036)]
        for sd in (-1, 1):                                           # the wing cases, their seam in front, a small shield over their root
            f = lambda u, v, sd=sd: ((u * .5 + .5) * np.interp(v, [-1, -.6, 0, .6, 1], [.18, .72, 1.0, .92, .52]) * sd + .03 * sd, v); P, n = patch(.557, 0, .061, .055, p.M1, off=.0060, puff=.0088, rag=0, rows=19, cols=13, fit=f, cover=.95, soft_=5, thick=.0036); E_ = hoop(P); tube(np.concatenate([E_, E_[:2]]) + np.concatenate([hoop(n), hoop(n)[:2]]) * .0006, .0021, p.S1, "rim", 6, 9)
            for k in (.30, .62): j = int(round(k * 12)); j = j if sd > 0 else j; tube(P[2:-2, j] + n[2:-2, j] * .0008, .0010, p.S1, "vein", 4, 9)
        P, n = patch(.612, 0, .0165, .036, p.M1, off=.0098, puff=.0050, rag=0, rows=11, cols=17, fit=lambda u, v: (u * np.sqrt(1 - .55 * np.clip(v, 0, 1) ** 2), v * np.sqrt(1 - .5 * u * u)), cover=1, soft_=5, thick=.0032); tube(np.concatenate([hoop(P), hoop(P)[:2]]) + np.concatenate([hoop(n), hoop(n)[:2]]) * .0006, .0020, p.S1, "rim", 6, 9); gem(.612, 0, .0150, .0052, p.S5, p.S1)
        bound(.447, .470, 3, .0030, p.S4, .0100, .004, 6 + s)
    tris, laid = 14000, 8300
O = dress(parts, hard); [thin(o, laid) for o, _, _ in O]; end_legs(O, tris)
