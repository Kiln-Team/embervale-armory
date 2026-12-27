"""PYTHONPATH=$GEAR_WORK/py python fine/helmback.py <set ...>: a motif of the set's own engraved on the bare back of a sculpted helm (<set>_m).
Drawn flat, laid on from behind; the first picture is kept in tex_src/helm_plain and always the one painted on."""
import json, math, os, shutil, struct, sys
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFilter
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
W, SZ = .26, 3072                                                    # the drawing: metres across, pixels
TAU = 2 * math.pi
sm = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))


class Pen:
    """lines in metres round the motif's middle, y up"""
    def __init__(s): s.i = Image.new("L", (SZ, SZ)); s.d = ImageDraw.Draw(s.i)
    def p(s, x, y): return (SZ / 2 + x / W * SZ, SZ / 2 - y / W * SZ)
    def line(s, P, w0, w1=None):                                     # a stroke that runs from one width to another, round at the ends
        P = np.asarray(P, float); n = max(2, int(np.linalg.norm(np.diff(P, axis=0), axis=1).sum() / .0004)); k = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; q = np.linspace(0, k[-1], n); w1 = w0 if w1 is None else w1
        for x, y, r in zip(np.interp(q, k, P[:, 0]), np.interp(q, k, P[:, 1]), np.linspace(w0, w1, n)): a, b = s.p(x, y); r *= SZ / W / 2; s.d.ellipse((a - r, b - r, a + r, b + r), fill=255)
    def ring(s, r, w): a = np.linspace(0, TAU, 200); s.line(np.stack([r * np.cos(a), r * np.sin(a)], 1), w)
    def fill(s, P, v=255): s.d.polygon([s.p(*q) for q in P], fill=v)
    def out(s): return np.asarray(s.i.filter(ImageFilter.GaussianBlur(1.2)), np.float32) / 255


def pol(a, r): return np.array([math.sin(a) * r, math.cos(a) * r])   # a from the top, clockwise


def eclipse(d):                                                      # a dark sun: ring, wavy and straight rays, small moons round it
    d.ring(.026, .0022); d.ring(.0215, .0009); d.ring(.064, .0014)
    for i in range(16):
        a = TAU * i / 16; k = np.linspace(0, 1, 40)
        if i % 2 == 0: r = .029 + .031 * k; b = a + .085 * np.sin(k * TAU) * (1 - k * .3); d.line(np.stack([np.sin(b) * r, np.cos(b) * r], 1), .0044, .0006)
        else: d.line([pol(a, .030), pol(a, .047)], .0022, .0005)
    for i in range(8):
        a = TAU * (i + .5) / 8; c = pol(a, .056); t = np.linspace(.6, TAU - .6, 30) + a; d.line(np.stack([c[0] + .0030 * np.sin(t), c[1] + .0030 * np.cos(t)], 1), .0011)


def glacierheart(d):                                                 # a snowflake with six branched arms
    d.ring(.0085, .0014)
    for i in range(6):
        a = TAU * i / 6; d.line([pol(a, .011), pol(a, .062)], .0030, .0012); q = pol(a, .067); d.fill([q + pol(a, .006), q + pol(a + 1.57, .0028), q - pol(a, .006), q + pol(a - 1.57, .0028)])
        for r, l in ((.024, .013), (.037, .018), (.050, .011)):
            for s in (-1, 1): d.line([pol(a, r), pol(a, r) + pol(a + s * 1.0, l)], .0022, .0007)
        b = a + TAU / 12; d.line([pol(b, .009), pol(b, .022)], .0016, .0008); d.fill([pol(b, .034), pol(b, .029) + pol(b + 1.57, .0024), pol(b, .024), pol(b, .029) - pol(b + 1.57, .0024)])


def kintsugi(d):                                                     # the bowl broke here once: gold runs from the blow outwards
    rng = np.random.default_rng(11)
    def crack(p, a, l, w, deep):
        P = [np.array(p, float)]; n = max(3, int(l / .006))
        for _ in range(n): a += rng.normal(0, .30); P.append(P[-1] + pol(a, l / n))
        d.line(P, w, w * .35)
        if deep:
            for j in rng.choice(np.arange(1, n), min(n - 1, 2), replace=False): crack(P[j], a + rng.choice([-1, 1]) * rng.uniform(.6, 1.1), l * rng.uniform(.35, .55), w * .6, deep - 1)
    c = np.array([.012, .010])
    for i in range(7): crack(c, TAU * i / 7 + rng.uniform(-.25, .25), rng.uniform(.060, .095), .0030, 2)
    d.fill([c + pol(TAU * i / 7 + .3, .0062 * rng.uniform(.7, 1.2)) for i in range(7)])


def aurora(d):                                                       # the crown again: a fan of light over a star, and its mirror in the ice below
    c = np.array([0, -.008])
    for i in range(-5, 6):
        a = i * .285; r = .058 if i % 2 == 0 else .043; w = .0042 if i % 2 == 0 else .0028; p, q = pol(a, 1), pol(a + 1.5708, 1)
        d.line([c + p * .021, c + p * (r - .016)], .0009, .0014); d.fill([c + p * r, c + p * (r - .010) + q * w, c + p * (r - .022), c + p * (r - .010) - q * w])
    for r, w, e in ((.0185, .0013, 1.75), (.0155, .0007, 1.75)): t = np.linspace(-e, e, 60); d.line(np.stack([c[0] + r * np.sin(t), c[1] + r * np.cos(t)], 1), w)
    for i in range(8): a = TAU * i / 8; r = .0125 if i % 2 == 0 else .0065; d.fill([c + pol(a, r), c + pol(a + .39, .0030), c, c + pol(a - .39, .0030)])
    for j, x0 in enumerate((-.022, -.011, 0, .011, .022)): k = np.linspace(0, 1, 50); d.line(np.stack([x0 * (1 - .55 * k), -.030 + .006 * abs(x0) / .022 - (.040 - .75 * abs(x0)) * k], 1), .0022, .0004)


#        drawing, middle above the floor, line colour, shine, light in the lines, depth of the relief, scale
SETS = {"eclipse": (eclipse, 1.800, (.90, .62, .22), .38, None, .0012, 1.40), "glacierheart": (glacierheart, 1.822, (.72, .88, 1.0), .34, (.05, .22, .40), .0012, 1.45),
        "kintsugi": (kintsugi, 1.835, (.98, .74, .28), .40, None, .0008, 1.35), "aurora": (aurora, 1.838, (.70, .88, .95), .35, (.04, .26, .26), .0013, 1.80)}

GLAZE = {"kintsugi": ("scroll", .110, (.10, .22, .62))}


def glb(f):
    b = open(f, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; j = json.loads(b[20:20 + n]); B = b[28 + n:]
    def acc(i):
        a = j["accessors"][i]; v = j["bufferViews"][a["bufferView"]]; t = {5123: "<u2", 5125: "<u4", 5126: "<f4", 5121: "u1"}[a["componentType"]]; c = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]; assert "byteStride" not in v
        return np.frombuffer(B, t, a["count"] * c, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, c)
    P, N, U, k = [], [], [], 0
    for m in j["meshes"]:
        if m["name"].startswith("Ico"): continue
        for p in m["primitives"]:
            if "material" in p and j["materials"][p["material"]]["name"].startswith("game_material_1"): continue
            q = acc(p["indices"])[:, 0].astype(int); A = p["attributes"]; P.append(acc(A["POSITION"])[q]); N.append(acc(A["NORMAL"])[q]); U.append(acc(A["TEXCOORD_0"])[q])
    return [np.concatenate(x).reshape(-1, 3, w) for x, w in ((P, 3), (N, 3), (U, 2))]


from numba import njit
@njit(cache=True)
def raster(uv, S):
    who = np.full((S, S), -1, np.int32); bc = np.zeros((S, S, 3), np.float32)
    for t in range(len(uv)):
        a, b, c = uv[t, 0] * S - .5, uv[t, 1] * S - .5, uv[t, 2] * S - .5; d = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
        if abs(d) < 1e-9: continue
        for y in range(max(int(np.floor(min(a[1], b[1], c[1]))), 0), min(int(np.ceil(max(a[1], b[1], c[1]))), S - 1) + 1):
            for x in range(max(int(np.floor(min(a[0], b[0], c[0]))), 0), min(int(np.ceil(max(a[0], b[0], c[0]))), S - 1) + 1):
                l0 = ((b[1] - c[1]) * (x - c[0]) + (c[0] - b[0]) * (y - c[1])) / d; l1 = ((c[1] - a[1]) * (x - c[0]) + (a[0] - c[0]) * (y - c[1])) / d; l2 = 1 - l0 - l1
                if l0 >= -1e-4 and l1 >= -1e-4 and l2 >= -1e-4: who[y, x] = t; bc[y, x, 0] = l0; bc[y, x, 1] = l1; bc[y, x, 2] = l2
    return who, bc


for s in sys.argv[1:]:
    draw, z0, col, shine, light, deep, big = SETS[s]; k = "hood" if os.path.exists(s + "_m/glb/hood_rigged.glb") else "helm"; D = s + "_m/tex_src/" + k; K = D + "_plain"
    if not os.path.isdir(K): shutil.copytree(D, K)
    im = {n: np.asarray(Image.open(f"{K}/{n}.png").convert("RGB"), np.float32) / 255 for n in ("base_color", "normal", "metallic", "roughness")}; S = im["base_color"].shape[0]; e = np.load(K + "/emissive_linear.npy").astype(np.float32)
    P, N, U = glb(f"{s}_m/glb/{k}_rigged.glb"); who, bc = raster(U.astype(np.float64), S); near = nd.distance_transform_edt(who < 0, return_distances=False, return_indices=True); T = who[near[0], near[1]]; b = bc[near[0], near[1]][..., None]
    pos, nor = (P[T] * b).sum(2), (N[T] * b).sum(2)                  # x across, y up, z to the front
    pen = Pen(); draw(pen); M = pen.out(); x, y = pos[..., 0] / big, (pos[..., 1] - z0) / big
    back = sm(-nor[..., 2], .22, .42) * sm(-pos[..., 2], -.02, .01)
    at = lambda A: nd.map_coordinates(A, [SZ / 2 + y * -SZ / W, SZ / 2 - x * SZ / W], order=1, mode="constant")        # seen from behind: x runs the other way
    m = at(M) * back; g = np.clip(at(nd.gaussian_filter(M, .0011 / W * SZ)) * 1.9, 0, 1) * back
    e1, e2 = P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]; ar = np.linalg.norm(np.cross(e1, e2), axis=1); u1, u2 = U[:, 1] - U[:, 0], U[:, 2] - U[:, 0]; ua = np.abs(u1[:, 0] * u2[:, 1] - u1[:, 1] * u2[:, 0]); mpt = np.sqrt(ar / np.maximum(ua, 1e-12)) / S; mpt = np.clip(mpt, *np.percentile(mpt, [5, 95]))[T]
    h = deep * (nd.gaussian_filter(m, .8) - .55 * np.clip(g - m, 0, 1)); gy, gx = np.gradient(h); n = im["normal"] * 2 - 1; flat = m[..., None] * .5; n = n * (1 - flat) + np.array([0, 0, 1]) * flat; n[..., 0] -= gx / mpt; n[..., 1] += gy / mpt; n /= np.linalg.norm(n, axis=-1, keepdims=True)
    if s in GLAZE:                                                   # the set's under-glaze painting round the dome and the neck, the face left clean
        n_, z_, c_ = GLAZE[s]; o = np.asarray(Image.open("fine/ornaments/" + n_ + ".png"), np.float32) / 255; c0 = -.012; an = np.arctan2(pos[..., 0], -(pos[..., 2] - c0)); u = an * .105 / z_; v = pos[..., 1] / z_
        white = sm(im["base_color"].min(-1), .42, .60) * (1 - sm(im["base_color"].max(-1) - im["base_color"].min(-1), .16, .28)) * (1 - sm(im["metallic"][..., 0], .3, .6)); white = np.clip(nd.gaussian_filter(white, 3) * 2 - 1, 0, 1)
        behind = np.where((pos[..., 1] < 1.572) | (pos[..., 1] > 1.868), 1, sm(np.abs(an), 1.75, 1.60)); o = nd.map_coordinates(o, [np.mod(-v, 1) * 1024, np.abs(np.mod(u + .5, 1) - .5) * 2 * 511], order=1, mode="grid-wrap") * white * behind * (1 - g) * .90; b_ = im["base_color"] ** 2.2; im["base_color"] = (b_ * (1 - o[..., None]) + np.array(c_) ** 2.2 * o[..., None]) ** (1 / 2.2)
    q = m[..., None]; lin = im["base_color"] ** 2.2; lin = lin * (1 - .55 * np.clip(g - m, 0, 1))[..., None]; lin = lin * (1 - q) + np.array(col) ** 2.2 * q; met = im["metallic"] * (1 - q) + q; rou = im["roughness"] * (1 - q) + shine * q
    if light: e = e + (q * np.array(light, np.float32)).astype(np.float32)[::-1]      # this one is kept from the bottom up
    save = lambda a, f: Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(f"{D}/{f}.png", compress_level=3)
    save(lin ** (1 / 2.2), "base_color"); save(n * .5 + .5, "normal"); save(met, "metallic"); save(rou, "roughness"); np.save(D + "/emissive_linear.npy", e); save(np.clip(e, 0, 1)[::-1] ** (1 / 2.2), "emissive")
    q = pos[(who >= 0) & (nor[..., 2] < -.8)]; print("BACK", s, "covers %.2f%% of the picture; the back stands from %.3f to %.3f" % (100 * m.mean(), *np.percentile(q[:, 1], [3, 97])), "%.2f mm a pixel" % (1000 * np.median(mpt[m > .5])))
