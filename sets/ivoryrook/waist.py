"""python ivoryrook/waist.py [<folder of the finished set>]: after twin.py, on both finished chests (glb/chest_rigged.glb, chest_fem_rigged.glb), so that no picture has to be painted again.
1. The waist bends as one piece. Undershirt and turned rings go from the spine's share at the breastplate's edge (j013: 1) evenly down to the belt's (skirt.BELT: .25), by their height alone: two bands that touch have the same share where they touch.
   Before, kit3's w_of gave the rings the spine's share down to 1.10 m and the belt under them had .25: bent 45 degrees they stood 6 to 8 cm apart behind (game, sneak and deep crouch).
2. Behind the lower edge of each ring lies a strip of the ring's own leather, painted as the ring is (the same places in the picture): what a bend opens shows leather.
A chest that has it already is left alone. Check: waist_check.py."""
import json, os, struct, sys
import numpy as np
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ME)
import layout
Z_SHARE, SHARE = [1.035, 1.075, 1.098, 1.166], [0, .25, .25, 1]; RINGS = [1.186 - .0235 * i for i in range(4)]      # as in make.py's chest()
sm = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); share = lambda z: np.interp(z, Z_SHARE, SHARE)
DT = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}; TY = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}


def load(f): b = open(f, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; return json.loads(b[20:20 + n]), b[28 + n:]
def arr(J, B, i): a = J["accessors"][i]; v = J["bufferViews"][a["bufferView"]]; k = TY[a["type"]]; assert "byteStride" not in v; return np.frombuffer(B, DT[a["componentType"]], a["count"] * k, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, k).copy()
def skin(J, B): p = [p for m in J["meshes"] for p in m["primitives"] if "JOINTS_0" in p["attributes"]]; assert len(p) == 1; return p[0]


def leather(fem):
    """the rough chest: its points, and which of them lie in the leather's place of the old picture, and which in no place of the armour (the undershirt)"""
    J, B = load(os.path.join(ME, *(("fem",) if fem else ()), "glb", "chest_rigged.glb")); P, U = [], []
    for m in J["meshes"]:
        for p in m["primitives"]:
            if "JOINTS_0" in p["attributes"]: P.append(arr(J, B, p["attributes"]["POSITION"])); U.append(arr(J, B, p["attributes"]["TEXCOORD_0"]))
    P, U = np.concatenate(P), np.concatenate(U); u, v = U[:, 0], 1 - U[:, 1]; L = layout.of("chest"); at = lambda n: (u > L[n][0]) & (u < L[n][2]) & (v > L[n][1]) & (v < L[n][3]); return P, at("S3"), ~np.any([at(n) for n in ("S1", "S2", "S3", "S5", "COP", "PEARL", "M1", "M2")], axis=0)


def mend(f, fem):
    from scipy.spatial import cKDTree
    J, B = load(f)
    if J["asset"].get("extras", {}).get("waist"): return print("WAIST", os.path.basename(f), "has it already")
    p = skin(J, B); A = {k: arr(J, B, i) for k, i in p["attributes"].items()}; T = arr(J, B, p["indices"]).reshape(-1, 3).astype(int); names = [J["nodes"][i]["name"].split("_")[0] for i in J["skins"][0]["joints"]]; j1, j13, j15 = (names.index(x) for x in ("j001", "j013", "j015")); P = np.stack([A["POSITION"][:, 0], -A["POSITION"][:, 2], A["POSITION"][:, 1]], 1); W, K = A["WEIGHTS_0"], A["JOINTS_0"]
    full = lambda j: (W * (K == j)).sum(1); z = P[:, 2]; low, up = 1 - sm(z, 1.02, 1.12), sm(z, 1.15, 1.32); arm = sum(full(i) for i, n in enumerate(names) if n[1:].isdigit() and 40 <= int(n[1:]) < 90)
    R0, l_, u_ = leather(fem); d, i = cKDTree(R0).query(A["POSITION"]); hide, bare = (d < 5e-4) & l_[i], u_[i];
    belt = (np.abs(full(j13) - .25) < .003) & (np.abs(full(j1) - .75) < .003)
    ok = (z > 1.035) & (z < 1.187) & (np.abs(full(j13) - (1 - up) * (1 - low)) < .02) & (np.abs(full(j15) - up) < .02) & (arm < .02) & ~belt & (bare | (z > 1.089))      # undershirt and rings, which go as w_of says; not the belt, the clasp, the skirt, the straps, the elbows
    def give(i, z): u = sm(z, 1.15, 1.32); s = (1 - u) * share(z); K[i], W[i] = 0, 0; K[i, 0], K[i, 1], K[i, 2] = j13, j1, j15; W[i, 0], W[i, 1], W[i, 2] = s, 1 - u - s, u; K[i, 2] = np.where(u > 0, j15, 0)
    give(np.flatnonzero(ok), z[ok])
    n = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12; cy = .02; out = (n * (P[T].mean(1) - [0, cy, 0]) * [1, 1, 0]).sum(1) > 0; th = np.arctan2(P[:, 0], P[:, 1] - cy); r = np.hypot(P[:, 0], P[:, 1] - cy)
    walls = [np.flatnonzero(np.all(hide[T] & ok[T] & (z[T] < q - .0043) & (z[T] > q - .0193), axis=1) & out & (np.abs(n[:, 2]) < .75)) for q in RINGS]; mids = []
    for t in walls: i = np.unique(T[t]); o = i[np.argsort(th[i])]; g = np.linspace(-np.pi, np.pi, 181); k = np.exp(-(np.angle(np.exp(1j * (g[:, None] - th[o][None]))) / .05) ** 2); mids.append((g, (k * r[o]).sum(1) / k.sum(1)))
    zm = np.array([q - .0100 for q in RINGS])[::-1]; shirt = P[ok & bare & (z > 1.08)]; sth, sr = np.arctan2(shirt[:, 0], shirt[:, 1] - cy), np.hypot(shirt[:, 0], shirt[:, 1] - cy); newV, newT, o_ = [], [], len(P); near = []
    for a in range(3):                                               # the strip behind the lower edge of ring a: its own wall, taller, set back under it and under the next one
        t = walls[a]; i, inv = np.unique(T[t], return_inverse=True); lo, hi = z[i].min(), z[i].max(); zn = RINGS[a] - .0245 + ((z[i] - lo) / (hi - lo) * 2 - 1) * .0130; R = np.stack([np.interp(th[i], *mids[k]) for k in (3, 2, 1, 0)], 1); rn = np.array([np.interp(h, zm, q) for h, q in zip(zn, R)]) - .0062; m = np.exp(-(np.angle(np.exp(1j * (th[i][:, None] - sth[None]))) / .06) ** 2 - ((zn[:, None] - shirt[None, :, 2]) / .012) ** 2) > .4; s = np.array([sr[q].max() if q.any() else 0 for q in m]); near.append((rn - s).min()); rn = np.minimum(np.maximum(rn, s + .0010), rn + .0045)
        e = {k: v[i].copy() for k, v in A.items()}; e["POSITION"] = np.stack([rn * np.sin(th[i]), zn, -(cy + rn * np.cos(th[i]))], 1).astype(np.float32); newV.append((e, zn)); newT.append(inv.reshape(-1, 3) + o_); o_ += len(i)
    n0 = len(P); zs = np.concatenate([q for _, q in newV]); A = {k: np.concatenate([v, *[e[k] for e, _ in newV]]) for k, v in A.items()}; W, K = A["WEIGHTS_0"], A["JOINTS_0"]; give(np.arange(n0, len(W)), zs); T = np.concatenate([T, *newT]); assert len(W) < 63000 and np.abs(W.sum(1) - 1).max() < 1e-3
    # ---- written with new places at the end of the file for what changed
    B = bytearray(B)
    def put(i, x):
        while len(B) % 4: B.append(0)
        a = J["accessors"][i]; J["bufferViews"].append({"buffer": 0, "byteOffset": len(B), "byteLength": x.nbytes, "target": J["bufferViews"][a["bufferView"]].get("target", 34962)}); a.update(bufferView=len(J["bufferViews"]) - 1, byteOffset=0, count=len(x)); B.extend(x.tobytes())
        if "min" in a and i == p["attributes"]["POSITION"]: a.update(min=x.min(0).tolist(), max=x.max(0).tolist())
    for k, i in p["attributes"].items(): put(i, A[k].astype(DT[J["accessors"][i]["componentType"]]))
    put(p["indices"], T.reshape(-1, 1).astype(DT[J["accessors"][p["indices"]]["componentType"]]))
    while len(B) % 4: B.append(0)
    J["buffers"][0]["byteLength"] = len(B); J["asset"].setdefault("extras", {})["waist"] = 1; j = json.dumps(J).encode(); j += b" " * (-len(j) % 4); open(f, "wb").write(struct.pack("<4sII", b"glTF", 2, 28 + len(j) + len(B)) + struct.pack("<I4s", len(j), b"JSON") + j + struct.pack("<I4s", len(B), b"BIN\0") + bytes(B))
    print("WAIST %s: %d points of undershirt and rings with an even bend, strips of %s points (%.1f mm clear of the undershirt), %d points in all" % (os.path.basename(f), ok.sum(), [len(q) for _, q in newV], 1000 * min(near), len(W)))


if __name__ == "__main__":
    D = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ME, "..", "ivoryrook_f")
    for fem, n in ((0, "chest_rigged.glb"), (1, "chest_fem_rigged.glb")): mend(os.path.join(D, "glb", n), fem)
