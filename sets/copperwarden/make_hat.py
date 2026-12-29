"""Blender (headless): the Copper Warden's straw hat with field flowers and a checked neckerchief, the face free, modelled from nothing (hat_shape.py, hat_tex.py).
  blender -b --factory-startup --python make_hat.py [-- quick]
Writes glb/hat_rigged.glb, tex_src/hat/base_color.png (the painted one with baked shade), work/hat_*.png."""
import math, os, sys
import bpy, numpy as np
from mathutils import Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "noon_lion")]
from nl_common import *  # noqa
from hat_shape import *  # noqa
from hat_shape import smooth as sm
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "tex_src", "hat")
rng = np.random.default_rng(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
arm = next(o for o in new(os.path.join(GEAR, "flameguard", "armour", "game_head.glb")) if o.type == "ARMATURE")
arm.data.pose_position = "REST"
for o in [o for o in bpy.data.objects if o.type == "MESH"]: bpy.data.objects.remove(o, do_unlink=True)
V, F, U, PART = [], [], [], []                               # points, faces, uv per corner, which part a face is


def put(r, u, v): return r[0] + (r[2] - r[0]) * u, r[1] + (r[3] - r[1]) * v


def grid(P, UV, part):
    """P, UV: (rows, columns, 3 / 2) -> faces between them, turned so that they look away from the middle of their rings"""
    d0, d1 = P[1:, :-1] - P[:-1, :-1], P[:-1, 1:] - P[:-1, :-1]
    flip = float((np.cross(d1, d0) * (P[:-1, :-1] - P.mean(1, keepdims=True)[:-1])).sum()) < 0
    n0 = sum(len(x) for x in V); a, b = P.shape[:2]
    V.append(P.reshape(-1, 3))
    for i in range(a - 1):
        for j in range(b - 1):
            q = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]
            if flip: q = q[::-1]
            F.append([n0 + x * b + y for x, y in q]); U.append([tuple(UV[x, y]) for x, y in q]); PART.append(part)


def tube(path, radius, r, part, sides=6, vscale=8.0, twist=0.0):
    """a tube along points; radius a number or one per point"""
    path = np.asarray(path, float); n = len(path); rad = np.broadcast_to(radius, n)
    tan = np.gradient(path, axis=0); tan /= np.linalg.norm(tan, axis=1)[:, None] + 1e-9
    up = np.array([0, 0, 1.0]) if abs(tan[0][2]) < .9 else np.array([1.0, 0, 0])
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
    P, UV = np.zeros((n, sides + 1, 3)), np.zeros((n, sides + 1, 2))
    for i in range(n):
        x = np.cross(up, tan[i]); x /= np.linalg.norm(x) + 1e-9; y = np.cross(tan[i], x); up = np.cross(x, tan[i]) * -1 if False else up
        for j in range(sides + 1):
            a = 2 * np.pi * j / sides + twist * L[i]
            P[i, j] = path[i] + rad[i] * (x * np.cos(a) + y * np.sin(a))
            m = (L[i] * vscale) % 2
            UV[i, j] = put(r, min(max(m if m < 1 else 2 - m, .01), .99), .05 + .9 * j / sides)
    grid(P, UV, part)


# ---- the hat: the profile turned round, then worn: sagging brim, a dented crown, a nibbled edge
C, TILT = Vector((0, .012, 1.803)), math.radians(-6)
TURN = (Matrix.Translation(C) @ Matrix.Rotation(TILT, 4, "X") @ Matrix.Rotation(math.radians(3), 4, "Y"))
PH = rng.random(12) * 6.28


def worn(a, r, z):
    """angle (0 = front), radius, height on the plain profile -> the worn hat"""
    k = sm(r, .13, .285)
    front = np.cos(a)
    z = z + k * (.013 * np.cos(2 * a) + .006 + .008 * np.sin(3 * a + PH[0]) + .0045 * np.sin(5 * a + PH[1]) + .003 * np.sin(9 * a + PH[2]))
    z = z - .014 * k * np.exp(-((a - 2.25) / .38) ** 2)                                     # a broken, hanging place behind
    z = z - .020 * (1 - sm(r, .0, .070)) * (1 + .3 * np.cos(a)) + .004 * (1 - k) * np.sin(2 * a + PH[3]) * sm(r, .02, .09)
    dent = .016 * np.exp(-((np.abs(a) - .75) / .30) ** 2) * sm(z, .03, .10) * (1 - k)       # pinched left and right in front
    r = (r - dent) * (1 + .012 * np.sin(2 * a + PH[4]) + .006 * np.sin(5 * a + PH[5]))
    return np.stack([r * np.sin(a), -r * np.cos(a) * 1.06, z], -1)


def w_(p): return (np.c_[p.reshape(-1, 3), np.ones(p.size // 3)] @ np.array(TURN).T)[:, :3].reshape(p.shape)


t = np.r_[np.linspace(0, EDGE - .06, 34), np.linspace(EDGE - .06, EDGE + .015, 16)[1:], np.linspace(EDGE + .015, 1, 14)[1:]]
a = np.linspace(-np.pi, np.pi, 121)
R, Z = profile(t)
nib = 1 + (.010 * np.sin(23 * a + PH[6]) + .008 * np.sin(41 * a + PH[7]) - .030 * np.exp(-((a - 1.3) / .06) ** 2) - .024 * np.exp(-((a + 2.6) / .05) ** 2)) * np.exp(-((t[:, None] - EDGE) / .035) ** 2)
P = w_(worn(np.broadcast_to(a, (len(t), len(a))), R[:, None] * nib, np.broadcast_to(Z[:, None], (len(t), len(a)))))
UV = np.stack(np.broadcast_arrays(((a + np.pi) / (2 * np.pi))[None], (.5 + .5 * np.clip(t, .001, .999))[:, None]), -1)
grid(P, UV, "hat")

# loose straws at the edge and out of the crown
def strand(p, d, length, width, bend, part="straw"):
    d = d / np.linalg.norm(d); side = np.cross(d, rng.normal(size=3)); side /= np.linalg.norm(side)
    s = np.linspace(0, 1, 4 if part == "straw" else 3); pts = p + d * (s * length)[:, None] + np.array(bend) * (s ** 2)[:, None]
    wd = width * (1 - .65 * s)[:, None] * side; n = np.cross(side, d) * width * .55 * (1 - .65 * s)[:, None]
    v0 = rng.random() * .85; P3 = np.stack([pts - wd, pts + n, pts + wd, pts - wd], 1)        # three-sided: seen from everywhere
    UV3 = np.stack([np.stack([np.array(put(STRAND, .02 + .96 * x, v0 + .15 * y / 3)) for y in range(4)]) for x in s])
    grid(P3, UV3, part)


for i in range(70):
    ang = rng.uniform(-np.pi, np.pi); clump = .5 + .5 * np.sin(5 * ang + PH[8]) * np.sin(13 * ang + PH[9])
    r0 = .278 + rng.uniform(-.012, .006)
    p = w_(worn(np.array([ang]), np.array([r0]), np.array([profile(EDGE - .012)[1]])))[0]
    d = np.array([np.sin(ang + rng.normal(0, .75)), -np.cos(ang + rng.normal(0, .75)), rng.normal(-.12, .22)])
    strand(p, d, rng.uniform(.012, .030) + .040 * clump * rng.random() ** 2, rng.uniform(.0011, .0019), (0, 0, -rng.uniform(0, .016)))
for i in range(46):
    ang, tt = rng.uniform(-np.pi, np.pi), rng.uniform(.03, EDGE - .05); r0, z0 = profile(tt)
    p = w_(worn(np.array([ang]), np.array([r0]), np.array([z0])))[0]
    d = np.array([np.sin(ang), -np.cos(ang), .5]) * .5 + rng.normal(size=3) * .7
    strand(p, d, rng.uniform(.012, .032), rng.uniform(.0010, .0016), (0, 0, -.004))

# ---- the band: three turns of twisted rope, a knot and two ends on the left
def around(ang, z, off): return w_(worn(ang, np.interp(z, [0, .016, .045, .080], [.131, .118, .111, .104]) + off, np.full_like(ang, z)))


def rope(path, rad, part="rope", turns=26):
    """three strands laid round each other"""
    path = np.asarray(path); n = len(path); tan = np.gradient(path, axis=0); tan /= np.linalg.norm(tan, axis=1)[:, None]
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
    ref = np.array([0, 0, 1.0]) if abs(tan[n // 2][2]) < .8 else np.array([1.0, 0, 0])
    x = np.cross(ref, tan); x /= np.linalg.norm(x, axis=1)[:, None]; y = np.cross(tan, x)
    for k in range(3):
        ph = 2 * np.pi * k / 3 + L * turns * 2 * np.pi
        tube(path + (x * np.cos(ph)[:, None] + y * np.sin(ph)[:, None]) * rad * .52, rad * .62, ROPE, part, 4, 9.0)


for z0 in (.024, .037, .050):
    ang = np.linspace(-np.pi, np.pi, 118); rope(around(ang, z0, .0055), .0066)
KNOT = 1.25
kp = around(np.array([KNOT]), .037, .013)[0]; out = kp - around(np.array([KNOT]), .037, -.02)[0]; out /= np.linalg.norm(out); side = np.cross([0, 0, 1.0], out)
th = np.linspace(0, 2 * np.pi, 28)
rope(kp + out * (.004 + .008 * np.cos(th))[:, None] + np.array([0, 0, 1]) * (.021 * np.sin(th))[:, None], .0062)
rope(kp + out * (.009 + .006 * np.sin(2 * th))[:, None] + side * (.013 * np.cos(th))[:, None] + np.array([0, 0, 1]) * (.013 * np.sin(th))[:, None], .0060)
for sgn, ln in ((-1, .105), (.6, .078)):
    s = np.linspace(0, 1, 26); e = kp + out * (.012 + .055 * s)[:, None] + side * (sgn * .050 * s)[:, None] + np.array([0, 0, 1]) * (-.012 - .030 * s - .012 * s ** 2)[:, None]
    e[:, 2] = np.maximum(e[:, 2], w_(worn(np.full(26, KNOT), np.hypot(*(e[:, :2] - np.array(C)[:2]).T) , np.interp(np.hypot(*(e[:, :2] - np.array(C)[:2]).T), PROFILE[7:14, 0], PROFILE[7:14, 1])))[:, 2] + .008)
    rope(e, .0056)
    for i in range(16): strand(e[-1], (e[-1] - e[-4]) / .01 + rng.normal(size=3) * .9, rng.uniform(.012, .024), .0009, (0, 0, -.006), "rope")

# ---- wheat tucked behind the band on the right, one ear broken over the brim
def grain(p, d, side, size):
    d, side = d / np.linalg.norm(d), side / np.linalg.norm(side); n = np.cross(d, side)
    s = np.linspace(0, 1, 5); wd = np.sin(np.pi * np.clip(s * .92 + .06, 0, 1)) ** .75
    aa = np.linspace(0, 2 * np.pi, 6)
    P = np.stack([p + d * size * x + (side[None] * np.cos(aa)[:, None] * .30 + n[None] * np.sin(aa)[:, None] * .22) * size * q for x, q in zip(s, wd)])
    u0 = rng.random() * .8
    grid(P, np.stack([np.stack([np.array(put(WHEAT, u0 + .2 * j / 5, .02 + .96 * x)) for j in range(6)]) for x in s]), "wheat")


def ear(path, size=1.0):
    path = np.asarray(path); tube(path[: len(path) * 2 // 3 + 1], .0016, WHEAT, "wheat", 5, 5)
    top = path[len(path) * 2 // 3:]; m = 11
    for i in range(m):
        f = i / (m - 1) * (len(top) - 1); j = min(int(f), len(top) - 2); p = top[j] + (top[j + 1] - top[j]) * (f - j); ax = top[j + 1] - top[j]; ax /= np.linalg.norm(ax)
        s0 = np.cross(ax, [.3, .2, 1.0]); s0 /= np.linalg.norm(s0); s1 = np.cross(ax, s0)
        for k in range(4):
            a_ = np.pi / 2 * k + (np.pi / 4) * (i % 2); o = s0 * np.cos(a_) + s1 * np.sin(a_)
            g = (.0155 - .004 * i / m) * size
            grain(p + o * .0018, ax * .92 + o * .42, np.cross(ax, o), g)
            strand(p + (ax * .9 + o * .4) * g * .9, ax + o * rng.uniform(.16, .34) + rng.normal(size=3) * .05, rng.uniform(.034, .056) * size, .00055, (0, 0, -.004), "wheat")


W0 = -1.15
for i, (da, rise, reach, droop, sz) in enumerate(((-.16, .105, .050, .010, 1.05), (-.04, .125, .030, .004, 1.15), (.10, .112, .060, .018, 1.0), (.22, .088, .085, .034, 1.1), (-.30, .070, .095, .040, 1.0), (.36, .045, .120, .050, .95))):
    b = around(np.array([W0 + da * .35]), .012, .012)[0]; o = b - np.array(C); o[2] = 0; o /= np.linalg.norm(o); back = np.array([o[1], -o[0], 0]) * (1 if o[0] < 0 else -1)
    back = np.array([0, 1.0, 0])
    s = np.linspace(0, 1, 19)
    ear(b + np.array([0, 0, 1]) * (rise * s * 1.25 - droop * 1.6 * s ** 3)[:, None] + o * (reach * s ** 1.6)[:, None] + back * ((.050 + da * .20) * s)[:, None], sz)

# ---- a small iron lantern charm hanging under the brim's edge on the left
def turned(prof, part, r, c, seg=10):
    aa = np.linspace(0, 2 * np.pi, seg + 1); P = np.stack([np.stack([c + np.array([q * np.sin(x), -q * np.cos(x), z]) for x in aa]) for q, z in prof])
    grid(P, np.stack([np.stack([np.array(put(r, j / seg, .02 + .96 * i / (len(prof) - 1))) for j in range(seg + 1)]) for i in range(len(prof))]), part)
for at_ in (1.02, -1.02):                                   # two of them, one on each side
    hp = w_(worn(np.array([at_]), np.array([.262]), np.array([-.040])))[0]
    tube(np.stack([hp + np.array([0, 0, .001 - .041 * s]) for s in np.linspace(0, 1, 6)]), .0009, IRON, "iron", 5)
    lc = hp + np.array([0, 0, -.070])
    turned([(0, .033), (.003, .032), (.004, .027), (.010, .022), (.0165, .015), (.0165, .012), (0, .012)], "iron", IRON, lc)
    turned([(0, -.014), (.0145, -.014), (.0165, -.017), (.0165, -.020), (.010, -.023), (0, -.026)], "iron", IRON, lc)
    turned([(0, .011), (.008, .009), (.0112, .002), (.0108, -.007), (.006, -.013), (0, -.014)], "ember", EMBER, lc)
    for k in range(6):
        x = 2 * np.pi * k / 6; tube([lc + np.array([.0142 * np.sin(x), -.0142 * np.cos(x), z]) for z in (.014, .007, 0, -.008, -.016)], .0013, IRON, "iron", 5)
# ---- the brim bound in copper: a rolled edge, rivets, and a hammered band with a buckle round the crown
rq = np.linspace(-np.pi, np.pi, 181); zE = float(profile(EDGE)[1]); tube(w_(worn(rq, np.full_like(rq, .2865), np.full_like(rq, zE))), .0052, IRON, "iron", 8, 9)
for x_ in np.linspace(-np.pi, np.pi, 25)[:-1]:
    turned([(.0050, .000), (.0044, .0022), (.0022, .0038), (0, .0042)], "iron", IRON, w_(worn(np.array([x_]), np.array([.268]), np.array([float(np.interp(.268, PROFILE[4:14, 0], PROFILE[4:14, 1])) + .001])))[0], 8)

# ---- field flowers in front of the wheat: ox-eye daisies and cornflowers
def blade(p, d, side, length, width, r, lift=0.0, part="flower"):
    """a flat petal or leaf with two faces"""
    d, side = np.asarray(d) / np.linalg.norm(d), np.asarray(side) / np.linalg.norm(side); n = np.cross(side, d)
    s = np.linspace(0, 1, 5); wd = np.sin(np.pi * np.clip(.12 + .80 * s, 0, 1)) ** .6 * width * .5
    c_ = p + d * (s * length)[:, None] + n * (lift * length * s ** 2)[:, None]
    P = np.stack([c_ - side * wd[:, None], c_ + n * width * .10, c_ + side * wd[:, None], c_ - n * width * .06, c_ - side * wd[:, None]], 1)
    u0 = rng.random() * .3
    grid(P, np.stack([np.stack([np.array(put(r, u0 + .35 * (1 - abs(1 - k / 2)) + .2, .03 + .94 * x)) for k in range(5)]) for x in s]), part)


def flower(p, face, size, kind):
    f = np.asarray(face, float); f /= np.linalg.norm(f); x = np.cross(f, [.1, .2, 1.0]); x /= np.linalg.norm(x); y = np.cross(f, x)
    for ring, (m, ln, cup) in enumerate(((13, 1.0, .10),) if kind == "daisy" else ((9, 1.0, .35), (7, .66, .9))):
        for i in range(m):
            q = 2 * np.pi * (i + .5 * ring) / m + rng.normal(0, .07); o = x * np.cos(q) + y * np.sin(q)
            blade(p + o * size * .16, o + f * (cup + rng.normal(0, .10)), np.cross(f, o), size * ln * rng.uniform(.88, 1.05), size * (.34 if kind == "daisy" else .42), PETAL if kind == "daisy" else BLUE, -.10)
    aa = np.linspace(0, 2 * np.pi, 8); R = size * (.27 if kind == "daisy" else .16)
    P = np.stack([np.stack([p + f * z * R + (x * np.cos(k) + y * np.sin(k)) * R * q for k in aa]) for q, z in ((1, -.1), (.95, .35), (.6, .62), (0, .72))])
    grid(P, np.stack([np.stack([np.array(put(WHEAT if kind == "daisy" else BLUE, .1 + .1 * k, (.5 + .12 * i) if kind == "daisy" else .05 + .05 * i)) for k in range(8)]) for i in range(4)]), "flower")


for q, zz_, sz, kind in ((-.80, .036, .025, "daisy"), (-.99, .054, .021, "daisy"), (-.62, .050, .018, "corn"), (-1.17, .030, .022, "daisy"), (-.92, .018, .017, "corn"), (-1.33, .050, .017, "corn")):
    p = around(np.array([q]), zz_, .020)[0]; o = p - around(np.array([q]), zz_, -.01)[0]
    flower(p, o / np.linalg.norm(o) + np.array([0, -.12, .42]) + rng.normal(size=3) * .10, sz, kind)
for q, zz_, dq in ((-.52, .034, .9), (-.72, .016, .4), (-1.08, .012, -.2), (-1.42, .034, -.8), (-.88, .068, .3), (-1.20, .070, -.4)):
    p = around(np.array([q]), zz_, .010)[0]; o = p - around(np.array([q]), zz_, -.01)[0]; o /= np.linalg.norm(o); tn = np.cross([0, 0, 1.0], o)
    d = tn * dq + o * .55 + np.array([0, 0, .25 if zz_ > .03 else -.05]); blade(p, d, np.cross(d, o), .048, .015, LEAF, -.12)

# ---- the neckerchief: rolled round the neck, its point on the breast, tied at the left
mz, mx, my, mc = MASK[::-1].T
a = np.linspace(-np.pi, np.pi, 113); s = np.linspace(0, 1, 40); A, S_ = np.meshgrid(a, s)
front = np.clip(np.cos(A), 0, 1); low = 1.548 - .105 * front ** 3.2 - .012 * np.sin(5 * A + PH[10])       # how far it hangs
top = 1.612 - .020 * front ** 2 + .004 * np.sin(3 * A + PH[11])
Zr = np.where(S_ < .14, top - .030 + .030 * np.sin(S_ / .14 * np.pi / 2), np.where(S_ < .24, top - .004 * ((S_ - .14) / .10) ** 2, top - .004 - (top - .004 - low) * ((S_ - .24) / .76) ** .95))
off = np.where(S_ < .14, .000 + .008 * S_ / .14, .008 + .020 * sm(S_, .14, .28)) - .014 * sm(S_, .45, .95)
wrap = .0062 * np.sin(2 * np.pi * (S_ * 3.6 + .10 * np.sin(2 * A) + .16 * A)) * sm(S_, .16, .26) * (1 - sm(S_, .55, .75))
sag = .0062 * front ** 1.5 * np.sin(2 * np.pi * (S_ * 3.2 + .62 * np.cos(1.5 * A))) * sm(S_, .5, .7) + .0050 * (1 - front) * np.sin(11 * A + 2 * np.sin(2 * A)) * sm(S_, .5, .9)
ex = off + wrap + sag + .0025 * np.sin(6 * A + 9 * S_)
bx, by, bc = (np.interp(Zr, mz, q) for q in (mx, my, mc)); by = by + .022 * sm(-np.cos(A), .1, .8)
P = np.stack([(bx + ex) * np.sin(A), bc - (by + ex) * np.cos(A), Zr], -1)
grid(P, np.stack([.62 * np.clip((A + np.pi) / (2 * np.pi), .001, .999), .5 * np.clip(1 - S_, .02, .99)], -1), "scarf")
In = P * 1.0; In[..., 0] *= .985; In[..., 1] = (In[..., 1] - .03) * .985 + .03                              # its inner side, seen at the hem
grid(np.concatenate([P[-1:], In[-1:], In[-10:-9]]), np.stack([.62 * np.clip((A[:3] + np.pi) / (2 * np.pi), .001, .999), np.full_like(A[:3], .485) - np.array([0, .004, .024])[:, None]], -1), "scarf")
KA = .62; kz = 1.578; kq = [np.interp(kz, mz, q) for q in (mx, my, mc)]
kn = np.array([(kq[0] + .034) * np.sin(KA), kq[2] - (kq[1] + .034) * np.cos(KA), kz]); ko = np.array([np.sin(KA), -np.cos(KA), 0]); ks = np.array([np.cos(KA), np.sin(KA), 0])
aa = np.linspace(0, 2 * np.pi, 17); bb = np.linspace(0, np.pi, 10)
P = np.stack([np.stack([kn + (ks * np.cos(y) * .021 + (ko * np.cos(x) * .015 + np.array([0, 0, 1]) * np.sin(x) * .018) * np.sin(y) ** .8 * (1 + .10 * np.sin(4 * x + 5 * y))) for x in aa]) for y in bb])
grid(P, np.stack([np.stack([np.array([.62 * (.30 + .10 * i / 16), .5 * (.45 + .14 * k / 9)]) for i in range(17)]) for k in range(10)]), "scarf")
for sg, ln, sp in ((1, .092, .55), (-1, .110, -.12)):                                                       # the two tails
    s = np.linspace(0, 1, 13); mid = kn + ks * sg * .010 + (ks * sp * .5 + np.array([0, 0, -1.0]))[None] * (ln * s)[:, None] + ko * (.010 + .016 * np.sin(np.pi * s) - .010 * s)[:, None]
    wd = .009 + .021 * s ** .8; cs = np.linspace(-1, 1, 7)
    f = np.stack([mid + ks * (wd * x)[:, None] * (1 - .1 * abs(x)) + ko * (.0055 * np.sin(2.4 * x * np.pi + sg) * (1 - .4 * s) + .003 * np.sin(5 * s + x))[:, None] + np.array([0, 0, 1]) * (.020 * x * sg * s ** 3)[:, None] for x in cs], 1)
    P = np.concatenate([f + ko * .0010, f[:, ::-1] - ko * .0010, f[:, :1] + ko * .0010], 1); q = np.r_[cs, cs[::-1], cs[0]]
    grid(P, np.stack([np.stack([np.array([.62 * (.55 + .06 * x + .15 * (sg > 0)), .5 * (.96 - .62 * z)]) for x in q]) for z in s]), "scarf")

# ---- one mesh
me = bpy.data.meshes.new("hat"); allv = np.concatenate(V); me.from_pydata(allv.tolist(), [], F); hat = bpy.data.objects.new("hat", me); bpy.context.collection.objects.link(hat)
u = me.uv_layers.new(name="UVMap"); u.data.foreach_set("uv", np.array([c for f in U for c in f], dtype=np.float32).ravel())
import bmesh
b = bmesh.new(); b.from_mesh(me)
bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-6); bmesh.ops.dissolve_degenerate(b, edges=b.edges, dist=1e-7)
b.to_mesh(me); b.free()
for p in me.polygons: p.use_smooth = True
print("HAT", len(me.vertices), "points", sum(len(p.vertices) - 2 for p in me.polygons), "triangles")
mat = bpy.data.materials.new("game_material_0"); me.materials.append(mat)
tb, bsdf = textured(mat, OUT, 2)

# ---- weights: the hat with the head, the collar with the chest
joint = {x.name.split("_")[0]: x.name for x in arm.data.bones}; g = {j: hat.vertex_groups.new(name=joint[j]) for j in ("j015", "j016", "j017")}
for v in me.vertices:
    c = v.co; hd = max(sm(c.z, 1.59, 1.66), 1.0 if math.hypot(c.x, c.y) > .20 and c.z > 1.62 else 0); ch = (1 - hd) * (1 - sm(c.z, 1.50, 1.60))
    for j, x in (("j017", hd), ("j016", 1 - hd - ch), ("j015", ch)):
        if x > .003: g[j].add([v.index], float(x), "REPLACE")
hat.parent = arm; hat.modifiers.new("arm", "ARMATURE").object = arm

# ---- the shade baked into the colours (straw and sackcloth have places of their own in the atlas; the small things share theirs)
sc = bpy.context.scene; sc.render.engine = "CYCLES"
try:
    pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "OPTIX"; pr.get_devices()
    for d in pr.devices: d.use = True
    sc.cycles.device = "GPU"
except Exception as e: print("HAT no gpu", e)
im = bpy.data.images.new("ao", 1024, 1024, float_buffer=True); nd = mat.node_tree.nodes.new("ShaderNodeTexImage"); nd.image = im; mat.node_tree.nodes.active = nd
w = bpy.data.worlds.new("ao"); sc.world = w; w.light_settings.distance = .10
sc.cycles.samples = 96; bpy.ops.object.select_all(action="DESELECT"); hat.select_set(True); bpy.context.view_layer.objects.active = hat
bpy.ops.object.bake(type="AO", margin=6)
ao = np.empty(1024 * 1024 * 4, dtype=np.float32); im.pixels.foreach_get(ao); ao = ao.reshape(1024, 1024, 4)[..., 0]; ao = ao.repeat(2, 0).repeat(2, 1)
own = np.zeros((N, N), bool); own[N // 2:] = True; own[: N // 2, : int(.62 * N)] = True
pal = load(os.path.join(OUT, "base_painted.png")); k = np.where(own, .32 + .68 * np.clip(ao, 0, 1) ** .9, .86)
save(np.concatenate([pal[..., :3] * k[..., None], np.ones((N, N, 1))], -1).astype(np.float32), os.path.join(OUT, "base_color.png"))
tb.image.reload(); mat.node_tree.nodes.remove(nd)
bpy.ops.object.select_all(action="DESELECT"); hat.select_set(True); arm.select_set(True)
bpy.ops.export_scene.gltf(filepath=os.path.join(HERE, "glb", "hat_rigged.glb"), export_format="GLB", use_selection=True)

# ---- pictures: soft daylight, a camera with depth
for x in [x for x in mat.node_tree.nodes if x.type == "TEX_IMAGE" and not x.image]: mat.node_tree.nodes.remove(x)
w.use_nodes = True; bg = next(x for x in w.node_tree.nodes if x.type == "BACKGROUND"); bg.inputs[0].default_value = (.36, .44, .55, 1); bg.inputs[1].default_value = .75
for d, e, col, ang in (((.9, -1.3, 1.5), 3.6, (1, .93, .82), 3), ((-1, 1.2, .8), 2.2, (.85, .92, 1), 8)):
    l = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); l.data.energy, l.data.color, l.data.angle = e, col, math.radians(ang); l.rotation_euler = (-Vector(d)).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(l)
for o in new(os.path.join(GEAR, "flameguard", "armour", "game_chest.glb")):
    if o.name.startswith("Ico"): o.hide_render = True
    elif o.type == "MESH":
        m = bpy.data.materials.new("cloth"); m.use_nodes = True; next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (.10, .075, .055, 1); o.data.materials.clear(); o.data.materials.append(m)
bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=1, location=(0, -.002, 1.715)); f = bpy.context.object      # a stand-in for the face
for p in f.data.polygons: p.use_smooth = True
f.scale = (.078, .098, .120); bpy.ops.mesh.primitive_cylinder_add(radius=.058, depth=.16, location=(0, .03, 1.58)); nk = bpy.context.object
k = bpy.data.materials.new("skin"); k.use_nodes = True; q = next(x for x in k.node_tree.nodes if x.type == "BSDF_PRINCIPLED"); q.inputs["Base Color"].default_value = (.42, .24, .16, 1); q.inputs["Roughness"].default_value = .55
f.data.materials.append(k); nk.data.materials.append(k)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 75
sc.view_settings.view_transform = "AgX"; sc.cycles.samples = 48; sc.cycles.use_denoising = sc.cycles.denoising_use_gpu = True; sc.render.resolution_x = sc.render.resolution_y = 1000
for n, d in (("front", (0, -1, .08)), ("tq", (.85, -1, .30)), ("side", (-1, -.15, .10)), ("back", (.25, 1, .35))):
    d = Vector(d).normalized(); cam.location = Vector((0, .01, 1.71)) + d * 1.75; cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = os.path.join(HERE, "work", "hat_%s.png" % n); bpy.ops.render.render(write_still=True)
print("HAT done")
