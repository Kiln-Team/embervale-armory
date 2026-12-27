"""Blender (headless): The Long Summer, made anew: a scorpion's tail that lies along the back of a great blade. Its joints lessen towards the point, the last one swells and
draws out into the sting, and the blade is the sting's edge: pale and ground, under dark overlapping shell. Grip, length, pommel and charms where they were. stinger.py  -> shape/glb/stinger.glb"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ME, os.path.join(ME, "..", "flameguard_w2")]
from w2 import *  # noqa
from kinds_n import KIND
p = NS(**KIND); begin_(); S.p = NS(S1=p.BRASS, S2=p.HORN, S3=p.HIDE); K.use(ROPE=p.CORD, IRON=p.BRASS, STRAND=p.CORD, WHEAT=p.BRASS)
OLD = os.path.join(SETS, "summer_soft", "glb", "stinger.glb")


def smooth_line(z, pts, turns=30):
    q = np.array(pts, float); y = ip(z, q[:, 0], q[:, 1])
    for _ in range(turns): y[1:-1] = .5 * y[1:-1] + .25 * (y[:-2] + y[2:])
    return y


def joint(C, e1, e2, a, b, place=p.SHELL, seg=32, keels=8, deep=.13, lip=1.0, rows=10, cap=True):
    """one joint of a scorpion's tail: narrow where it comes out of the last, wide and lipped at its end, long keels along it. C: rows of its middle line; a, b: half sizes along e1, e2"""
    n = len(C); k = np.linspace(0, 1, n); f = .70 + .24 * np.sin(np.pi * np.clip(k * .60, 0, .5)) + .10 * lip * np.exp(-((k - .90) / .075) ** 2) - .16 * np.clip((k - .955) / .045, 0, 1) ** 1.5
    q = np.linspace(0, TAU, seg + 1); c, s = np.cos(q), np.sin(q); ridge = np.clip(np.cos(q * keels), 0, 1) ** 3; side = np.sign(c) * np.abs(c) ** .85, np.sign(s) * np.abs(s) ** .85
    r = 1 + deep * ridge[None] * np.sin(np.pi * np.clip(k * .9 + .08, 0, 1))[:, None] ** .5; P = C[:, None] + e1[:, None] * ((a * f)[:, None] * r * side[0])[..., None] + e2[:, None] * ((b * f)[:, None] * r * side[1])[..., None]
    grid(P, uvs(place, np.linspace(.02, .98, seg + 1)[None], (.02 + .96 * k)[:, None]), "joint")
    if cap: face(off(np.stack([P[-1], C[-1] + (P[-1] - C[-1]) * .02])), uvs(place, np.linspace(.02, .98, seg + 1)[None], np.array([.985, .999])[:, None]), np.broadcast_to(C[-1] - C[-2], (2, seg + 1, 3)), "joint")
    return P


def tail_(C, T, e1, e2, a, b, marks, spine=0, out=None, glow=True):
    """joints between the places marks (0..1 along C), each over the root of the next, soft skin and a thread of light in the gaps"""
    x = np.linspace(0, 1, len(C)); at_ = lambda M, k: np.stack([ip(k, x, M[:, i]) for i in range(3)], -1)
    for i, (m0, m1) in enumerate(zip(marks[:-1], marks[1:])):
        w = m1 - m0; k = np.linspace(m0, m1 - .045 * w, 10); joint(at_(C, k), unit(at_(e1, k)), unit(at_(e2, k)), ip(k, x, a), ip(k, x, b))
        if i < len(marks) - 2:
            k = np.linspace(m1 - .10 * w, m1 + .10 * w, 4); loft(at_(C, k), unit(at_(e1, k)), unit(at_(e2, k)), ip(k, x, a) * .80, ip(k, x, b) * .80, p.JOINT, "skin", 6, 24, .85)
            if glow:
                m = m1 - .012 * w; q = np.linspace(0, TAU, 25); c, s = np.cos(q), np.sin(q); tube(at_(C, m) + unit(at_(e1, m)) * (ip(m, x, a) * .835 * np.sign(c) * np.abs(c) ** .85)[:, None] + unit(at_(e2, m)) * (ip(m, x, b) * .835 * np.sign(s) * np.abs(s) ** .85)[:, None], .0019, p.GLOW, "glow", 5, 8)
        if spine and i:
            k = m1 - .16 * w; o, t = unit(at_(out, k)), unit(at_(T, k)); g = np.linspace(0, 1, 9)[:, None]; h = spine * (1 - .45 * i / len(marks)); tusk(at_(C, k) + o * ip(k, x, b) * .90 + (o + t * .55) * h * g + t * h * .42 * g ** 2, .0105 * (.5 + h / spine * .5), p.HORN, None, 9, .75, .62, side=X_)


# ---- the blade
n = 104; z = .180 + 1.270 * np.linspace(0, 1, n); back = smooth_line(z, [(.205, .052), (.36, .058), (.60, .073), (.85, .076), (1.00, .072), (1.14, .050), (1.26, .010), (1.37, -.054), (1.45, -.1290)]); edge = smooth_line(z, [(.205, -.040), (.30, -.050), (.45, -.052), (.62, -.064), (.82, -.088), (.98, -.100), (1.12, -.098), (1.25, -.090), (1.35, -.098), (1.42, -.1155), (1.45, -.1296)])
w_ = np.clip((back - edge), .0006, 1); z_ = z.copy(); E_ = np.stack([0 * z, edge, z_], -1); B_ = np.stack([0 * z, back, z_], -1); k = np.linspace(0, 1, n); tp = ip(k, [0, .55, .85, .95, 1], [1.25, 1.1, .85, .55, .10])
teeth = [(a, a + .030, .0085) for a in (.085, .118, .151, .184, .217)]; bite = [(.40, .423, .0035), (.533, .548, .0022), (.66, .672, .0028)]
E2 = outline(E_, B_, k, teeth, bite, back=False)
SEC = [[(0, .0003, .0003), (.09, .0024, .0024), (.215, .0052, .0052)], [(.215, .0052, .0052), (.228, .0066, .0066)], [(.228, .0066, .0066), (.40, .0076, .0076), (.62, .0086, .0086)], [(.62, .0086, .0086), (.80, .0090, .0090), (.93, .0074, .0074), (1, .0030, .0030)]]
forge(E_, B_, SEC, p.EDGE, tp, E2=E2)
# ---- shell plates: from under the tail towards the edge, one over the next like a scorpion's back
marks = np.array([0, .128, .250, .367, .478, .583, .682]); Kt = lambda m: m
def on(a, kk, h): return np.stack([ip(kk, k, E_[:, i] + 0) for i in range(3)], -1) * (1 - a)[..., None] + np.stack([ip(kk, k, B_[:, i]) for i in range(3)], -1) * a[..., None] + X_ * h[..., None]
pl = np.linspace(.035, .800, 11); half = lambda a, kk: ip(a, [0, .215, .228, .62, .8, 1], [0, .0052, .0066, .0086, .009, .003]) * ip(kk, k, tp)
for x in (1, -1):
    for i, (a0, a1) in enumerate(zip(pl[:-1], pl[1:])):
        L = a1 - a0; q = np.linspace(0, 1, 7)[:, None]; s = np.linspace(0, 1, 8)[None]; reach_ = .275 + .045 * np.sin(i * 1.7) * 0 + .02 * (i > 6)
        kk = a0 - .10 * L + q * 1.24 * L - .30 * L * (s - .55) ** 2 * q + .22 * L * (1 - s) * q                        # its end sweeps forward at the front, like a scale
        a = .84 - (.84 - reach_ - .055 * (1 - np.sin(np.pi * np.clip(q * .82 + .12, 0, 1)) ** .6)) * s
        h = half(a, kk) + (.0006 + .0042 * q ** 1.3 + .0018 * np.sin(np.pi * s) * np.sin(np.pi * q * .8)) * (1 - .30 * i / 10) * (1 - .72 * np.clip((s - .80) / .20, 0, 1) ** 2); P = on(a, kk, h * x)
        slab(P, .0019, p.LAME, "lame", np.stack(np.broadcast_arrays(.03 + .94 * s, .03 + .94 * q), -1), np.broadcast_to(X_ * x, P.shape), None)
# ---- the tail along the back, and the last joint: a bulb that draws out into the sting
m = 120; kt = np.linspace(0, 1, m); zt = .190 + .890 * kt; e_b = lambda q: ip(q, z, back); C = np.stack([0 * zt, e_b(zt) - ip(kt, [0, .08, 1], [.026, .018, .010]), zt], -1); C = smoothed(C, 6); T = unit(np.gradient(C, axis=0)); O = unit(np.cross(X_, T)); O *= np.sign(O[:, 1:2]); a = ip(kt, [0, .5, 1], [.0245, .0215, .0165]); b = ip(kt, [0, .5, 1], [.0350, .0310, .0240])
J = np.r_[0, np.cumsum(np.array([1.0, 1.06, 1.06, 1.02, .96, .90, .82, .75]))]; J /= J[-1]; tail_(C, T, np.broadcast_to(X_, C.shape), O, a, b, J, .046, O)
m = 70; zb = np.linspace(1.066, 1.4475, m); kb = np.linspace(0, 1, m); y_ = e_b(zb); wd = np.clip(e_b(zb) - ip(zb, z, edge), .0008, 1); hb = ip(kb, [0, .04, .16, .30, .45, .62, .82, 1], [.0170, .0235, .0365, .0360, .0240, .0155, .0082, .0006]); ab = ip(kb, [0, .04, .16, .30, .45, .62, .82, 1], [.0135, .0180, .0270, .0258, .0165, .0118, .0066, .0006])
hb = smoothed(hb[:, None], 3)[:, 0]; ab = smoothed(ab[:, None], 3)[:, 0]; Cb = np.stack([0 * zb, y_ - ip(kb, [0, .16, .45, 1], [.010, .006, .010, .0]) - .2 * hb * (kb > .5) * (kb - .5), zb], -1); Cb = smoothed(Cb, 5); Tb = unit(np.gradient(Cb, axis=0)); Ob = unit(np.cross(X_, Tb)); Ob *= np.sign(Ob[:, 1:2]); q = np.linspace(0, TAU, 29); c, s = np.cos(q), np.sin(q); rg = np.clip(np.cos(q * 6), 0, 1) ** 3
P = Cb[:, None] + X_ * (ab[:, None] * c * (1 + .07 * rg * np.sin(np.pi * np.clip(kb * 2.2, 0, 1))[:, None]))[..., None] + Ob[:, None] * (hb[:, None] * s * (1 + .07 * rg * np.sin(np.pi * np.clip(kb * 2.2, 0, 1))[:, None]))[..., None]; i = 30; grid(P[:i + 1], uvs(p.SHELL, np.linspace(.02, .98, 29)[None], np.linspace(.03, .90, i + 1)[:, None]), "bulb"); grid(P[i:], uvs(p.HORN, np.linspace(.03, .97, 29)[None], (.98 - .96 * np.linspace(0, 1, m - i))[:, None]), "sting")
tube(P[i] + Tb[i] * .0004, .0013, p.BRASS, "seam", 6, 8)
for x in (1, -1): g = np.linspace(0, 1, 15); j = 5 + 17 * g; f = lambda M: np.stack([ip(j, range(m), M[:, v]) for v in range(3)], -1); tube(f(Cb) + X_ * (x * ip(j, range(m), ab) * .965)[:, None] + f(Ob) * (ip(j, range(m), hb) * .16 * np.sin(g * 3))[:, None], .0021 * np.sin(np.linspace(.15, np.pi - .15, 15)) + .0002, p.GLOW, "slit", 6, 8)      # the poison shows through one slit
g = np.linspace(0, 1, 8)[:, None]; tusk(Cb[24] - Ob[24] * hb[24] * -.86 + (Ob[24] + Tb[24] * .9) * .030 * g + Tb[24] * .012 * g ** 2, .0078, p.HORN, None, 9, .75, .62, side=X_)
# ---- the guard: two pincers on short arms, out of one shell knuckle
a_ = np.linspace(0, 1, 41); c = np.stack([0 * a_, .008 * a_, .139 + .108 * a_], -1); ka = lambda *v: ip(a_, np.linspace(0, 1, len(v)), v); tail_(c, np.broadcast_to(Z_, c.shape), np.broadcast_to(X_, c.shape), np.broadcast_to(Y_, c.shape), smoothed(ka(.036, .0385, .0385, .0375, .0365, .0360, .0355)[:, None], 3)[:, 0], smoothed(ka(.042, .052, .058, .060, .0625, .0650, .0660)[:, None], 3)[:, 0], (0, .40, 1.0))      # two shells, one in the other
for e in (1, -1):
    d = lambda y0, z0: np.array([0, e * y0, z0]); A = curve([d(.034, .172), d(.056, .163), d(.078, .166)], 12); Tq = unit(np.gradient(A, axis=0)); Oq = unit(np.cross(Tq, X_)); r = np.linspace(.0150, .0165, 12); joint(A, np.broadcast_to(X_, A.shape), Oq, r, r * 1.05, seg=22, keels=6, deep=.06)
    ring(A[-1] + Tq[-1] * .0010, Tq[-1], .0128, .0017, p.GLOW, n=21, sides=5, up=X_)
    H = curve([d(.074, .164), d(.096, .172), d(.120, .188), d(.134, .204)], 16); Tq = unit(np.gradient(H, axis=0)); Oq = unit(np.cross(Tq, X_)); kq = np.linspace(0, 1, 16); r = ip(kq, [0, .15, .45, .8, 1], [.0120, .0200, .0245, .0190, .0120]); joint(H, np.broadcast_to(X_, H.shape), Oq, r * .80, r * 1.08, seg=26, keels=6, deep=.07, lip=.0)
    for pts, r0, sg in ((((.122, .184), (.152, .190), (.178, .214), (.186, .252), (.170, .284)), .0150, -1), (((.112, .196), (.122, .224), (.138, .246), (.156, .270)), .0125, 1)):
        Hq = curve([d(*q) for q in pts], 22); kq = np.linspace(0, 1, 22); i = 13; Tq = unit(np.gradient(Hq, axis=0)); Oq = unit(np.cross(Tq, X_)); r = r0 * (1 - kq) ** .62 + .0006; q = np.linspace(0, TAU, 15); P = Hq[:, None] + X_ * (.72 * r[:, None] * np.cos(q))[..., None] + Oq[:, None] * (r[:, None] * np.sin(q))[..., None]
        grid(P[:i + 1], uvs(p.SHELL, np.linspace(.02, .98, 15)[None], np.linspace(.10, .97, i + 1)[:, None]), "finger"); grid(P[i:], uvs(p.HORN, np.linspace(.03, .97, 15)[None], (.80 - .78 * np.linspace(0, 1, 22 - i))[:, None]), "finger")
        inn = Oq * (sg * (1 if e > 0 else -1)); mid = np.array([0, e * .155, .235]); inn = Oq * np.sign(((mid - Hq) * Oq).sum(1))[:, None]
        for j in (7, 10, 13, 16): g = np.linspace(0, 1, 5)[:, None]; tusk(Hq[j] + inn[j] * r[j] * .80 + (inn[j] + Tq[j] * .3) * .0075 * g, .0034, p.HORN, None, 6, .8, .7, side=X_)
# ---- grip and pommel
wound(-.235, .128, .0158, 1.25, p.HIDE, p.BRASS, .0190, .0018, 0, 11)
collar_([(.0165, .108), (.0225, .111), (.0262, .117), (.0262, .124), (.0235, .127), (.0235, .131), (.0280, .135), (.0280, .141), (.0200, .146)], p.BRASS, 1.2); collar_([(.0160, -.243), (.0215, -.240), (.0232, -.234), (.0215, -.228), (.0162, -.226)], p.BRASS, 1.12)
C = curve([(0, 0, -.236), (0, .004, -.290), (0, .020, -.345)], 60, 4); T = unit(np.gradient(C, axis=0)); O = unit(np.cross(X_, T)); O *= np.sign(O[:, 1:2]); kt = np.linspace(0, 1, 60); tail_(C, T, np.broadcast_to(X_, C.shape), O, .0250 - .0050 * kt, .0245 - .0050 * kt, np.linspace(0, 1, 4), .016, O)
e = np.linspace(0, 1, 17); B0 = C[-1]; t = T[-1]; bulb = B0 + t * (.043 * e)[:, None] - t * .002; rr = .0215 * np.sin(np.pi * np.clip(.14 + .72 * e, 0, 1)) ** .7; joint(bulb, np.broadcast_to(X_, bulb.shape), np.broadcast_to(O[-1], bulb.shape), rr, rr * 1.05, seg=26, keels=6, deep=.07, lip=0)
for x in (1, -1): g = np.linspace(.18, .80, 11); tube(B0 + t * (.043 * g - .002)[:, None] + X_ * (x * .0217 * np.sin(np.pi * (.14 + .72 * g)) ** .7)[:, None], .0014 * np.sin(np.linspace(.2, np.pi - .2, 11)) + .0002, p.GLOW, "slit", 5, 8)
g = np.linspace(0, 1, 15)[:, None]; tusk(bulb[-2] + t * .036 * np.sin(g * 1.7) + np.array([0, .99, .1]) * .065 * g ** 1.7, .0125, p.HORN, None, 11, .85, .72, side=X_)
# ---- the charms stay as they are: only their places move
import graft_places as gp
OUT = os.path.join(ME, "shape"); mine = build("extra"); have = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=OLD); o = next(x for x in set(bpy.data.objects) - have if x.type == "MESH" and not x.name.startswith("Ico")); mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw; b = bmesh.new(); b.from_mesh(o.data); l = b.loops.layers.uv.active
bmesh.ops.delete(b, geom=[f for f in b.faces if np.mean([x[l].uv.y for x in f.loops]) > gp.H], context="FACES"); src = dict(SASH=gp.M1, SASH2=gp.M2, BRASS=gp.S1, HORN=gp.S2, CORD=gp.S3, GLOW=gp.S5)
for f in b.faces:
    u, v = np.mean([x[l].uv[:] for x in f.loops], 0); nm = min(src, key=lambda q: max(src[q][0] - u, 0, u - src[q][2]) + max(src[q][1] - v, 0, v - src[q][3])); r0, r1 = src[nm], KIND[nm]
    for x in f.loops: x[l].uv = [r1[i] + (r1[i + 2] - r1[i]) * min(max((x[l].uv[i] - r0[i]) / (r0[i + 2] - r0[i]), .01), .99) for i in (0, 1)]
b.to_mesh(o.data); b.free(); print("FORGE charms", len(o.data.vertices)); o.data.uv_layers[0].name = "UVMap"; mat = bpy.data.materials.new("game_material_0"); [(x.data.materials.clear(), x.data.materials.append(mat)) for x in (o, mine)]
bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); mine.select_set(True); bpy.context.view_layer.objects.active = mine; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); bpy.ops.object.join(); mine.name = "stinger"
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "glb", "stinger.glb"), export_format="GLB", use_selection=True, export_tangents=False, export_yup=True); Q = np.array([v.co[:] for v in mine.data.vertices]); print("FORGE stinger", sum(len(x.vertices) - 2 for x in mine.data.polygons), "triangles", Q.min(0).round(4), Q.max(0).round(4))
