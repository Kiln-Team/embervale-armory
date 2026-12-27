"""Inputs of the cloak trial (then gen_pack.py, build.sh).   python make_inputs.py
  cape_only/cape_only.json + .render.bin, cape_only/cloth.json
        run 15's cape (../../clothtest/cape_dump, its back cloth: 261 particles, 60 x 110 cm) without the chest and the
        collar. It is written over a copy of the game's armor_w_ear_tank_01_chest, whose record has exactly one cloth
        mesh and uses the body's shared collision shapes already (ignoreClothCollider false, no shapes of its own).
  helm/helm.json + .render.bin   a plain closed helm of our own on the head joint: outer shell with two real eye slits,
        a near-black shell 2 cm inside, a closed near-black bottom
  helm_tex/albedo_mipNN.png      its four flat colours
Prints how deep the cape's free particles start inside the body's shapes."""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); import gear_paths  # noqa: E402
import copy, json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
GEAR = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, gear_paths.EMF)
import encode  # noqa: E402
import rendermodel as rm  # noqa: E402
from PIL import Image  # noqa: E402

def load(stem):
    with open(stem + ".render.bin", "rb") as f:
        return rm.load_record(stem + ".json"), f.read()

def save(folder, name, model, groups, palette, raw, box=None):
    blob, fields = encode.build(groups, palette=palette, raw_palette=raw, box=box)
    m = copy.deepcopy(model)
    m.update({k: fields[k] for k in ("boundingBox", "boundingSphere", "positionScale", "positionOffset", "meshes", "lods",
              "vertexData", "skinningData", "indexData", "meshletData", "blendShapeData", "skinningMap", "jointCount")})
    m["debugName"] = name
    os.makedirs(os.path.join(HERE, folder), exist_ok=True)
    stem = os.path.join(HERE, folder, name)
    with open(stem + ".json", "w", encoding="utf-8") as f:
        json.dump(m, f)
    with open(stem + ".render.bin", "wb") as f:
        f.write(blob)
    return m, blob

def cape():
    m, blob = load(os.path.join(GEAR, "clothtest", "cape_dump", "armor_w_mid_adventurer_01_chest_tint_cape"))
    g = [x for x in encode.groups_from_model(m, blob, raw_palette=True) if x["cloth"] == 1]
    assert len(g) == 1 and len(g[0]["pos"]) == 261
    g[0]["material"] = 0
    with open(os.path.join(GEAR, "clothtest", "cape_cloth.json"), encoding="utf-8") as f:
        rec = json.load(f)["meshes"][0]
    tank, _ = load(os.path.join(GEAR, "export_2026-12-22", "models", "armor_w_ear_tank_01_chest"))
    assert len(tank["cloth"]["meshes"]) == 1 and tank["hierarchy"] == m["hierarchy"]
    of, sc = m["positionOffset"], m["positionScale"]
    save("cape_only", "cape_only", tank, g, m["skinningMap"], True, ([of[k] for k in "xyz"], [sc[k] for k in "xyz"]))
    with open(os.path.join(HERE, "cape_only", "cloth.json"), "w", encoding="utf-8") as f:
        json.dump({"meshes": [rec]}, f)
    # the body's shared shapes (keen::Game38ClientResources.maleClothCollider / femaleClothCollider): starting depth
    path = os.path.join(HERE, "work", "body_colliders.json")
    if os.path.exists(path):
        with open(path) as f:
            for who, c in json.load(f).items():
                deep = []
                for p, w in zip(rec["simulationPositions"], rec["simulationInvMasses"]):
                    if w == 0:
                        continue
                    q = [p[k] for k in "xyz"]
                    d = min([math.dist(q, s[0]) - s[1] for s in c["spheres"]] + [seg(q, *s) for s in c["capsules"]])
                    deep.append((d, q))
                bad = sorted(x for x in deep if x[0] < 0)
                print("cape against the %s shapes: %d of %d free particles start inside, deepest %.3f m %s"
                      % (who, len(bad), len(deep), -min(0, min(deep)[0]), [round(v, 2) for v in min(deep)[1]]))

def seg(q, a, ra, b, rb):
    ab = [b[k] - a[k] for k in range(3)]
    n = sum(x * x for x in ab) or 1e-9
    t = max(0, min(1, sum((q[k] - a[k]) * ab[k] for k in range(3)) / n))
    return math.dist(q, [a[k] + t * ab[k] for k in range(3)]) - (ra + (rb - ra) * t)

STEEL, BRASS, BLACK, EDGE = range(4)
COLOURS = [(92, 90, 86), (176, 132, 58), (5, 5, 6), (54, 52, 50)]

class Mesh:
    def __init__(self):
        self.p, self.n, self.c, self.t = [], [], [], []

    def quad(self, a, b, c, d, colour, out):
        """a b c d around; `out`: a direction its front faces."""
        u = [b[k] - a[k] for k in range(3)]; v = [d[k] - a[k] for k in range(3)]
        n = [u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2], u[0]*v[1]-u[1]*v[0]]
        if math.hypot(*n) < 1e-12:
            u = [c[k] - b[k] for k in range(3)]; n = [u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2], u[0]*v[1]-u[1]*v[0]]
        L = math.hypot(*n); n = [x / L for x in n]
        flip = sum(x * y for x, y in zip(n, out)) < 0
        if flip:
            n = [-x for x in n]
        i = len(self.p)
        self.p += [a, b, c, d]; self.n += [tuple(n)] * 4; self.c += [colour] * 4
        self.t += [(i, i + 2, i + 1), (i, i + 3, i + 2)] if flip else [(i, i + 1, i + 2), (i, i + 2, i + 3)]

def helm():
    src, blob = load(os.path.join(GEAR, "export_2026-12-22", "models", "armor_w_ear_tank_01_head"))
    sg = encode.groups_from_model(src, blob)[0]
    agree = 0   # does the game wind its triangles the way cross(b-a, c-a) points along the normal?
    for t in sg["lods"][0][:400]:
        a, b, c = (sg["pos"][i] for i in t)
        u = [b[k]-a[k] for k in range(3)]; v = [c[k]-a[k] for k in range(3)]
        n = [u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2], u[0]*v[1]-u[1]*v[0]]
        agree += 1 if sum(x*y for x, y in zip(n, sg["nrm"][t[0]])) > 0 else -1
    print("helm: the game's winding agrees with its normals on %+d of 400 triangles" % agree)
    S = 48
    # height, half width x, half depth z, centre z: a barrel that widens a little, then a shallow dome
    rows = [(1.555,.122,.150,-.004), (1.590,.124,.153,-.002), (1.660,.127,.158,0), (1.722,.129,.160,0), (1.742,.129,.160,0),
            (1.775,.129,.160,0), (1.830,.126,.156,-.002), (1.870,.112,.138,-.004), (1.898,.080,.098,-.006), (1.912,.036,.044,-.008), (1.915,0,0,-.008)]
    slit = 3                                      # the row band 1.722 to 1.742 is open at the front
    ang = [2 * math.pi * k / S for k in range(S + 1)]      # 0 = straight ahead (+z)
    def pt(r, k, off=0.0):
        y, x, z, c = rows[r]
        return (max(x - off, 0) * math.sin(ang[k]), y - (off if r >= len(rows) - 3 else 0), max(z - off, 0) * math.cos(ang[k]) + c)
    def is_open(k):
        deg = min((k + .5) * 360 / S, 360 - (k + .5) * 360 / S)
        return 7.4 < deg < 56                     # a solid bar stands in the middle, over the nose
    m = Mesh(); IN = .02
    for r in range(len(rows) - 1):
        for k in range(S):
            mid = math.pi * (2 * k + 1) / S
            out = (math.sin(mid), 0.35 if r > 5 else 0, math.cos(mid))
            m.quad(pt(r, k, IN), pt(r, k+1, IN), pt(r+1, k+1, IN), pt(r+1, k, IN), BLACK, out)
            if r == slit and is_open(k):          # the four edges of the slit's plate
                for rr, d in ((r, 1), (r + 1, -1)):
                    m.quad(pt(rr, k), pt(rr, k+1), pt(rr, k+1, IN), pt(rr, k, IN), EDGE, (0, d, 0))
                for kk, near, s in ((k, k - 1, 1), (k + 1, k + 1, -1)):
                    if not is_open(near % S):
                        m.quad(pt(r, kk), pt(r+1, kk), pt(r+1, kk, IN), pt(r, kk, IN), EDGE, (s*math.cos(ang[kk]), 0, -s*math.sin(ang[kk])))
                continue
            deg = min((k + .5) * 360 / S, 360 - (k + .5) * 360 / S)
            m.quad(pt(r, k), pt(r, k+1), pt(r+1, k+1), pt(r+1, k), BRASS if r in (0, 6) or deg < 7.4 else STEEL, out)
    for k in range(S):                            # the bottom, closed: the neck passes through it
        m.quad(pt(0, k), pt(0, k+1), (0, 1.575, 0), (0, 1.575, 0), BLACK, (0, -1, 0))
    tris = [t if agree > 0 else (t[0], t[2], t[1]) for t in m.t]
    tris = [t for t in tris if len({tuple(round(v, 6) for v in m.p[i]) for i in t}) == 3]
    tan = []
    for n in m.n:
        a = (0, 1, 0) if abs(n[1]) < .9 else (1, 0, 0)
        t = [a[1]*n[2]-a[2]*n[1], a[2]*n[0]-a[0]*n[2], a[0]*n[1]-a[1]*n[0]]; L = math.hypot(*t)
        tan.append((t[0]/L, t[1]/L, t[2]/L, 1.0))
    g = {"material": 0, "cloth": 0, "lods": [tris], "pos": m.p, "nrm": m.n, "tan": tan, "col": [(255,)*4] * len(m.p),
         "uv": [((c + .5) / 4, .5) for c in m.c], "skin": [((17,), (1.0,))] * len(m.p)}
    save("helm", "helm", src, [g], [17], False)
    print("helm: %d vertices, %d triangles" % (len(m.p), len(tris)))
    w, i = 64, 0
    while True:
        img = Image.new("RGBA", (w, w)); px = img.load()
        for y in range(w):
            for x in range(w):
                px[x, y] = COLOURS[min(x * 4 // w, 3)] + (255,)
        img.save(os.path.join(HERE, "helm_tex", "albedo_mip%02d.png" % i))
        if w == 1:
            break
        w //= 2; i += 1

cape(); helm()
