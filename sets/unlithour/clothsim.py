"""python clothsim.py [stand|sprint ...] <cloth.json[:shapes.json]> ...: any set's cloth as the game has it (the cooked record itself: particles, pairs, rest lengths, weights, joints), hung on a bent body and
looked at for faces that turned over. The solver follows NvCloth: 300 steps a second, one pass over the pairs, stiffness .9 both ways, tethers, leash, body shapes. numpy only.
Prints for every pose: faces turned over (against the smoothed cloth), faces nearly edge-on, stretch, and how far the cloth stands off its own smoothed self."""
import json, os, sys
import numpy as np
ME = os.path.dirname(os.path.abspath(__file__)); GEAR = os.path.normpath(os.path.join(ME, "..", "..")); sys.path[:0] = [ME, os.path.join(ME, "..", "kit3")]
import drape
bl = lambda p: np.stack([-np.asarray(p)[..., 0], -np.asarray(p)[..., 2], np.asarray(p)[..., 1]], -1); v3 = lambda L: np.array([[p[k] for k in "xyz"] for p in L])
X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
ARMS = [(40, [(Y, 18), (X, 2)]), (42, [(X, -8)]), (70, [(Y, -18), (X, 2)]), (72, [(X, -8)])]
# sprint: read off the pictures of run 129: hips and back lie at 45 to 50 degrees, one thigh forward, one back, an elbow raised
POSES = {"stand": ARMS, "sprint": [(1, [(X, 34)]), (13, [(X, 7)]), (15, [(X, 9), (Z, -10)]), (17, [(X, -30)]), (2, [(X, -82)]), (3, [(X, 60)]), (6, [(X, -6)]), (7, [(X, 58)]), (40, [(Y, 22), (X, 52)]), (42, [(X, -70)]), (70, [(Y, -20), (X, -44)]), (72, [(X, -60)])]}
POSES["sprint2"] = [(1, [(X, 34)]), (13, [(X, 7)]), (15, [(X, 9), (Z, 10)]), (17, [(X, -30)]), (6, [(X, -82)]), (7, [(X, 60)]), (2, [(X, -6)]), (3, [(X, 58)]), (70, [(Y, -22), (X, 52)]), (72, [(X, -70)]), (40, [(Y, 20), (X, -44)]), (42, [(X, -60)])]
POSES["armback"] = [(j, t) if j != 40 else (40, [(Y, 26), (X, 80)]) for j, t in POSES["sprint"]]; POSES["armback2"] = [(j, t) if j != 70 else (70, [(Y, -26), (X, 80)]) for j, t in POSES["sprint2"]]
POSES["crouch"] = [(1, [(X, 24)]), (2, [(X, -108)]), (3, [(X, 112)]), (6, [(X, -84)]), (7, [(X, 120)]), (17, [(X, -18)]), (40, [(Y, 20), (X, -40)]), (70, [(Y, -18), (X, -28)]), (42, [(X, -60)]), (72, [(X, -50)])]
WIND = {"sprint": (0, 7., 0), "sprint2": (0, 7., 0)}
HIER = json.load(open(os.path.join(GEAR, "export_2026-12-22", "models", "armor_w_ear_tank_01_chest.hierarchy.json")))


def skeleton():
    import chains
    n = HIER["jointCount"]; par = [int(q) if int(q) < n else -1 for q in HIER["jointParentIndices"][:n]]; par[0] = -1; return [bl(chains.joint_frame(HIER, i)[1]) for i in range(n)], par


def turn(ax, g, o):
    a = np.asarray(ax, float); c, s = np.cos(np.radians(g)), np.sin(np.radians(g)); K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]); M = np.eye(4); M[:3, :3] = np.eye(3) + s * K + (1 - c) * K @ K; M[:3, 3] = o - M[:3, :3] @ o; return M


def mats(pose, k=1.):
    H, par = skeleton(); n = len(H); M = np.stack([np.eye(4)] * n); kids = lambda j: [i for i in range(n) if any(q == j for q in line(i))]
    def line(i):
        while i >= 0: yield i; i = par[i]
    for j, turns in pose:
        sub = kids(j)
        for ax, g in turns: T = turn(ax, g * k, M[j][:3, :3] @ H[j] + M[j][:3, 3]); M[sub] = T @ M[sub]
    return M


def load(f):
    f, _, sh = f.partition("|"); out = []
    for m in json.load(open(f))["meshes"]:
        d = m.get("data", m); fb = d["fabric"]; P = bl(v3(d["simulationPositions"])); T = np.array([[t[k] for k in "xyz"] for t in d["simulationTriangles"]]); W = np.array(d["simulationVertexWeights"], float); im = (np.array(d["simulationInvMasses"]) > 0) * 1.; ix = np.array(fb["indices"]).reshape(-1, 2); L = np.array(fb["restValues"]); se = [0] + list(fb["sets"])
        J = np.array([s["jointIndices"] if isinstance(s["jointIndices"], list) else [s["jointIndices"][k] for k in "xyzw"] for s in d["simulationSkinningData"]]); w = np.array([s["jointWeights"] if isinstance(s["jointWeights"], list) else [s["jointWeights"][k] for k in "xyzw"] for s in d["simulationSkinningData"]], float); w /= w.sum(1, keepdims=True)
        out.append(dict(P=P, T=T, W=W, im=im, sets=[(ix[a:b], L[a:b]) for a, b in zip(se, se[1:])], anchor=np.array(fb["anchors"]), tet=np.array(fb["tetherLengths"]), J=J, w=w))
    return out, json.load(open(sh)) if sh else []


def join(ms):                                                        # all sheets of a chest in one go
    o = 0; r = dict(P=[], T=[], W=[], im=[], anchor=[], tet=[], J=[], w=[]); sets = []
    for m in ms: [r[k].append(m[k] + (o if k in ("T", "anchor") else 0)) for k in r]; sets += [(i + o, L) for i, L in m["sets"]]; o += len(m["P"])
    return dict({k: np.concatenate(v) for k, v in r.items()}, sets=sets)


def run(m, extra, pose, who="male", sec=2.6, feel=dict(damping=.35, reach=1.), wind=(0, 0, 0), room=0.):
    P0, im, W = m["P"], m["im"], m["W"]; n = len(P0); caps = drape.shapes(who) + [(bl(q["a"]), q["ra"], bl(q["b"]), q["rb"], "j%03d" % q["joint"]) for q in extra]; cj = [int(c[4][1:]) for c in caps]; cache = {}; H0 = np.c_[P0, np.ones(n)]; X = P0.copy(); V = np.zeros_like(X); sub = 5; dt = 1 / 300; g = np.array([0, 0, -9.81]) + wind; fr = int(sec * 60); up = 40; free = im > 0
    for t in range(fr):
        k = min((t + 1) / up, 1); k = round(k * k * (3 - 2 * k), 4)
        if k not in cache: M = mats(pose, k); cache = {k: (np.einsum("nk,nkab,nb->na", m["w"], M[m["J"]], H0)[:, :3], [(M[j][:3, :3] @ a + M[j][:3, 3], ra, M[j][:3, :3] @ b + M[j][:3, 3], rb) for (a, ra, b, rb, _), j in zip(caps, cj)])}
        A, C = cache[k]; A0 = m.get("_A", P0)
        for s in range(sub):
            a = A0 + (A - A0) * (s + 1) / sub; Q = X.copy(); X = X + (V * (1 - feel["damping"]) ** (dt * 10) * dt + g * dt * dt) * im[:, None]; X[~free] = a[~free]
            i = free; d = X[i] - X[m["anchor"][i]]; r = np.linalg.norm(d, axis=1); over = np.maximum(0, r - m["tet"][i]) / np.maximum(r, 1e-9); X[i] -= d * over[:, None]
            for ix, L in m["sets"]: p, q = ix[:, 0], ix[:, 1]; d = X[q] - X[p]; r = np.linalg.norm(d, axis=1); c = d * (.9 * (r - L) / np.maximum(r, 1e-9) / np.maximum(im[p] + im[q], 1e-9))[:, None]; X[p] += c * im[p][:, None]; X[q] -= c * im[q][:, None]
            d = X - a; r = np.linalg.norm(d, axis=1); lim = W * feel["reach"]; o = free & (r > lim); X[o] = a[o] + d[o] * (lim[o] / np.maximum(r[o], 1e-9))[:, None]; X[free] = drape.push(X[free], C, room); V = (X - Q) / dt
        m["_A"] = A
    m.pop("_A", None); return X


def look(X, m):
    T = m["T"]; n = len(X); e = np.unique(np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1), axis=0); cnt = {}
    S = X.copy(); deg = np.bincount(e.ravel(), minlength=n); bd = np.zeros(n, bool)
    allE = np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1); u, c = np.unique(allE, axis=0, return_counts=True); be = u[c == 1]; bd[be.ravel()] = True; nb = np.bincount(be.ravel(), minlength=n)
    for _ in range(260):                                             # the cloth without its folds: smoothed, the edges only along themselves
        s = np.zeros_like(S); np.add.at(s, e[:, 0], S[e[:, 1]]); np.add.at(s, e[:, 1], S[e[:, 0]]); q = s / np.maximum(deg, 1)[:, None]; s2 = np.zeros_like(S); np.add.at(s2, be[:, 0], S[be[:, 1]]); np.add.at(s2, be[:, 1], S[be[:, 0]]); q[bd] = (s2 / np.maximum(nb, 1)[:, None])[bd]; q[m["im"] == 0] = q[m["im"] == 0] * .5 + X[m["im"] == 0] * .5; S = S + .5 * (q - S)
    f = lambda P: (lambda k: (k / np.maximum(np.linalg.norm(k, axis=1), 1e-12)[:, None], np.linalg.norm(k, axis=1) / 2))(np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])); a, area = f(X); b, _ = f(S); d = (a * b).sum(1); P0 = m["P"]; r = np.linalg.norm(X[e[:, 0]] - X[e[:, 1]], axis=1) / np.linalg.norm(P0[e[:, 0]] - P0[e[:, 1]], axis=1)
    return dict(over=100 * area[d < 0].sum() / area.sum(), edge=100 * area[np.abs(d) < .2].sum() / area.sum(), depth=1000 * np.quantile(np.linalg.norm(X - S, axis=1), .9), stretch=np.quantile(r, .98), d=d, S=S)


if __name__ == "__main__":
    want = [a for a in sys.argv[1:] if a in POSES] or ["stand", "sprint"]
    for f in [a for a in sys.argv[1:] if a not in POSES]:
        ms, ex = load(f); m = join(ms); r = look(m["P"], m); line = "rest %4.1f/%4.1f" % (r["over"], r["edge"])
        for p in want:      # a cloak (it has shapes of its own) takes the adventurer cloth's radius of 2 m
            for who in ("male", "female"): r = look(run(m, ex, POSES[p], who, wind=WIND.get(p, (0, 0, 0)), feel=dict(damping=.6, reach=2.) if ex else dict(damping=.35, reach=1.)), m); line += " | %s %s over %4.1f edge %4.1f" % (p, who[0], r["over"], r["edge"])
        print("%-26s %s" % (f.split("|")[0].replace("\\", "/").replace("/cloth.json", ""), line), flush=True)
