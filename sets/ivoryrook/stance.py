"""python ivoryrook/stance.py [pose ...]: the skirt as the game hangs it (the cooked cloth, unlithour/clothsim.py), with the armour's own shapes, in the stances the game shows all the time; how far the legs' plates come
through the cloth and the cloth through the lowest course of plates, in millimetres, on both bodies. The cape against the plates behind, too. Writes work/stance_<pose>_<body>.npz for view.py (GAME=1)."""
import json, os, struct, sys
import numpy as np
ME = os.path.dirname(os.path.abspath(__file__)); D = os.environ.get("STATE") or os.path.join(ME, "..", "ivoryrook_f"); CLOAK = os.path.join(os.environ["STATE"] if os.environ.get("STATE") else ME, "cloak"); sys.path[:0] = [os.path.join(ME, "..", "unlithour"), ME]
import clothsim as cs
X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1); lat = lambda g: (float(np.cos(np.radians(g))), float(np.sin(np.radians(g))), 0.)
# the block and the fighting stance off the pictures of run 133: wide, thighs turned out, front knee about 45 degrees; the run as the game runs with a shield
P_ = {"block": [(1, [(X, 10)]), (13, [(X, 6)]), (15, [(Z, -14)]), (2, [(X, -46), (Y, -34), (Z, 26)]), (3, [(lat(26), 46)]), (6, [(X, -30), (Y, 36), (Z, -34)]), (7, [(lat(-34), 34)]), (40, [(Y, 22), (X, -52)]), (42, [(X, -58), (Z, -34)]), (70, [(Y, -6), (X, 24)]), (72, [(X, -60)])]}
P_["fight"] = [(1, [(X, 14)]), (13, [(X, 8)]), (6, [(X, -58), (Y, 30), (Z, -30)]), (7, [(lat(-30), 50)]), (2, [(X, -34), (Y, -36), (Z, 32)]), (3, [(lat(32), 40)]), (40, [(Y, 20), (X, -20)]), (42, [(X, -50)]), (70, [(Y, -26), (X, 0)]), (72, [(X, -20)])]
P_["blockb"] = [(j, t) for j, t in P_["block"] if j not in (2, 3, 6, 7)] + [(6, [(X, -46), (Y, 34), (Z, -26)]), (7, [(lat(-26), 46)]), (2, [(X, -30), (Y, -36), (Z, 34)]), (3, [(lat(34), 34)])]
P_["run"] = cs.POSES["sprint"]; P_["run2"] = cs.POSES["sprint2"]; P_["run3"] = [(j, t if j != 6 else [(X, -102), (Y, 14)]) for j, t in P_["run2"]]; P_["stand"] = cs.POSES["stand"]; P_["idle"] = [(2, [(X, -9), (Y, -6), (Z, 14)]), (3, [(lat(14), 9)]), (6, [(X, 2), (Y, 7), (Z, -18)]), (7, [(lat(-18), 6)])] + P_["stand"]; P_["crouch"] = cs.POSES["crouch"]
# the spine as the game bends it in sneak and deep crouch (off the pictures of shape4/game: the belt opened 6 to 8 cm behind; the crouch above keeps it straight, and nothing showed). Joints 11 to 15; the poses with 13: all in one joint, the worst case
SPINE = lambda g, k=(.10, .20, .40, .20, .10): [(j, [(X, g * q)]) for j, q in zip((11, 12, 13, 14, 15), k) if q]; ONE = (0, 0, 1, 0, 0); LEGS_ = lambda n: [t for t in P_[n] if t[0] not in (1, 13, 15)]
P_["sneak"] = [(1, [(X, 20)])] + SPINE(35) + LEGS_("run2"); P_["sneak13"] = [(1, [(X, 20)])] + SPINE(35, ONE) + LEGS_("run2"); P_["runlow"] = [(1, [(X, 34)])] + SPINE(38) + LEGS_("run2"); P_["deep"] = [(1, [(X, 24)])] + SPINE(50) + LEGS_("crouch"); P_["deep13"] = [(1, [(X, 24)])] + SPINE(45, ONE) + LEGS_("crouch"); P_["bow"] = [(1, [(X, 20)])] + SPINE(60) + P_["stand"]
P_["twist"] = [(11, [(Z, 8)]), (12, [(Z, 10)]), (13, [(Z, 25)])] + LEGS_("fight"); P_["lean"] = [(12, [(Y, 8)]), (13, [(Y, 18)])] + P_["stand"]; P_["leanback"] = SPINE(-18) + P_["stand"]
WIND = {"run": (0, 7., 0), "run2": (0, 7., 0), "run3": (0, 7., 0)}; TY = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}; DT = {5121: "u1", 5123: "<u2", 5125: "<u4", 5126: "<f4"}


def glb(name):
    b = open(os.path.join(D, "glb", name + "_rigged.glb"), "rb").read(); n = struct.unpack("<I", b[12:16])[0]; j = json.loads(b[20:20 + n]); B = b[28 + n:]
    def acc(i):
        a = j["accessors"][i]; v = j["bufferViews"][a["bufferView"]]; k = TY[a["type"]]; d = np.dtype(DT[a["componentType"]]); assert v.get("byteStride", d.itemsize * k) == d.itemsize * k; q = np.frombuffer(B, d, a["count"] * k, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, k); return q / 255. if a.get("normalized") and d.itemsize == 1 else q / 65535. if a.get("normalized") else q
    jn = np.array([int(j["nodes"][q]["name"].split("_")[0][1:]) for q in j["skins"][0]["joints"]]); P, F, J, W, o = [], [], [], [], 0
    for m in j["meshes"]:
        for p in m["primitives"]:
            a = p["attributes"]
            if "JOINTS_0" not in a: continue
            q = acc(a["POSITION"]); P.append(np.stack([q[:, 0], -q[:, 2], q[:, 1]], 1)); J.append(jn[acc(a["JOINTS_0"]).astype(int)]); W.append(acc(a["WEIGHTS_0"]).astype(float)); F.append(acc(p["indices"]).reshape(-1, 3).astype(int) + o); o += len(q)
    P, F, J, W = map(np.concatenate, (P, F, J, W)); return P, F, J, W / W.sum(1, keepdims=True)


bend = lambda P, J, W, M: np.einsum("nk,nkab,nb->na", W, M[J], np.c_[P, np.ones(len(P))])[:, :3]


MARGIN = float(os.environ.get('MARGIN', 0))                          # so many metres of room asked for: every plate thought that much thicker
thick = lambda O, q: q + (q - O) / np.maximum(np.linalg.norm(q - O, axis=1), 1e-6)[:, None] * MARGIN


def hits(O, E, V, T, lo=0.):
    """for each point E seen from O: how far short of E the surface V, T is met (metres, 0 = not met on the way); lo = from what share of the way on"""
    A, B, C = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]; e1, e2 = B - A, C - A; out = np.zeros(len(O))
    for s in range(0, len(O), 400):
        o, d = O[s:s + 400, None], (E - O)[s:s + 400, None]; h = np.cross(d, e2[None]); a = (e1[None] * h).sum(-1); a = np.where(np.abs(a) < 1e-12, 1e-12, a); q = o - A[None]; u = (q * h).sum(-1) / a; r = np.cross(q, e1[None]); v = (d * r).sum(-1) / a; t = (e2[None] * r).sum(-1) / a; ok = (u >= 0) & (v >= 0) & (u + v <= 1) & (t > lo) & (t < 1); L = np.linalg.norm(d, axis=-1)[:, 0]; out[s:s + 400] = np.where(ok.any(1), (1 - np.where(ok, t, 9.).min(1)) * L, 0)
    return out


def axis_of(P, H, M):
    """the nearest place on the bones hip - knee - ankle of either leg, for seeing outwards from inside the leg"""
    best = np.full(len(P), 9.); O = np.zeros_like(P); N = np.zeros(len(P), int)
    for k, (a, b) in enumerate(((2, 3), (3, 4), (6, 7), (7, 8))):
        A, B = (M[a] @ np.r_[H[a], 1])[:3], (M[b] @ np.r_[H[b], 1])[:3]; d = B - A; t = np.clip(((P - A) @ d) / (d @ d), 0, 1); c = A + d * t[:, None]; r = np.linalg.norm(P - c, axis=1); i = r < best; best[i] = r[i]; O[i] = c[i]; N[i] = k
    return O, N


def shapes():
    c = json.load(open(os.path.join(D, "soft", "chest.json")))["collider"]; v = lambda p: [p[k] for k in "xyz"]; return [dict(joint=q["skinningData"]["jointIndices"][0], a=v(q["center0"]), ra=q["radius0"], b=v(q["center1"]), rb=q["radius1"]) for q in c["capsules"]]


BODY_ = cs.drape.shapes


def limit(extra, who):
    """the game's cloth library (NvCloth) takes 32 spheres for one piece of cloth, a capsule counting as two. Either body has 28 already: two capsules of our own fit, as all our cloaks have them; a third makes 34 and NOTHING
    is collided with any more, not the body either (run 134: cape 34, skirt 40; run 133: 32 and 28). So: over it, no shapes at all"""
    n = sum(1 if np.allclose(a, b) else 2 for a, _, b, _, _ in BODY_(who)) + 2 * len(extra)
    if n > 32: print("STANCE %d spheres: over the game's 32, nothing collides" % n)
    cs.drape.shapes = (lambda w: []) if n > 32 else BODY_; return [] if n > 32 else extra


def play(m, extra, who, step, frames, keep, wind=(0, 0, 0)):
    """the cloth through a movement: step(frame) -> the joints' matrices; keep: the frames to hand back"""
    extra = limit(extra, who); d = cs.drape; P0, im, W = m["P"], m["im"], m["W"]; n = len(P0); caps = d.shapes(who) + [(cs.bl(q["a"]), q["ra"], cs.bl(q["b"]), q["rb"], "j%03d" % q["joint"]) for q in extra]; cj = [int(c[4][1:]) for c in caps]; H0 = np.c_[P0, np.ones(n)]; X_ = P0.copy(); V = np.zeros_like(X_); dt = 1 / 300; g = np.array([0, 0, -9.81]) + wind; free = im > 0; A0 = P0; out = []
    for t in range(frames):
        M = step(t); A = np.einsum("nk,nkab,nb->na", m["w"], M[m["J"]], H0)[:, :3]; C = [(M[j][:3, :3] @ a + M[j][:3, 3], ra, M[j][:3, :3] @ b + M[j][:3, 3], rb) for (a, ra, b, rb, _), j in zip(caps, cj)]
        for s in range(5):
            a = A0 + (A - A0) * (s + 1) / 5; Q = X_.copy(); X_ = X_ + (V * .65 ** (dt * 10) * dt + g * dt * dt) * im[:, None]; X_[~free] = a[~free]; i = free; e = X_[i] - X_[m["anchor"][i]]; r = np.linalg.norm(e, axis=1); X_[i] -= e * (np.maximum(0, r - m["tet"][i]) / np.maximum(r, 1e-9))[:, None]
            for ix, L in m["sets"]: p, q = ix[:, 0], ix[:, 1]; e = X_[q] - X_[p]; r = np.linalg.norm(e, axis=1); c = e * (.9 * (r - L) / np.maximum(r, 1e-9) / np.maximum(im[p] + im[q], 1e-9))[:, None]; X_[p] += c * im[p][:, None]; X_[q] -= c * im[q][:, None]
            e = X_ - a; r = np.linalg.norm(e, axis=1); o = free & (r > W); X_[o] = a[o] + e[o] * (W[o] / np.maximum(r[o], 1e-9))[:, None]; X_[free] = d.push(X_[free], C, 0.); V = (X_ - Q) / dt
        A0 = A
        if t in keep: out.append((M, X_.copy()))
    return out


def swing(m, extra, who, T=.62, turns=5, at=8):
    """the run as a movement: from one leg's stride to the other's and back, as fast as the game's; the cloth at eight moments of the last turn"""
    a_, b_ = dict(P_["run"]), dict(P_["run2"]); fr = int(round(T * 60)); tot = fr * turns; mid = lambda k: [(j, [(ax, p * (1 - k) + q * k) for (ax, p), (_, q) in zip(a_[j], b_[j])]) for j in sorted(a_)]
    return play(m, extra, who, lambda t: cs.mats(mid(.5 - .5 * np.cos(2 * np.pi * t / fr)), min((t + 1) / 24, 1)), tot, {tot - fr + int(np.ceil(i * fr / at)) for i in range(at)}, (0, 7., 0))


def after(m, extra, who):
    """standing again after the block: cloth that a leg has got through stays behind it, as at rest in run 134"""
    e = lambda x: float(np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))); f = lambda t: cs.mats(P_["block"], e(t / 30)) if t < 75 else cs.mats(P_["block"], 1 - e((t - 75) / 18)) if t < 93 else cs.mats(P_["idle"], e((t - 93) / 18)); return play(m, extra, who, f, 200, {199})


def measure(w, who, m, M, x, H, parts):
    T = m["T"]; line = "%-7s %-6s" % (w, who)
    for k in ("legs", "feet"):
        P, F, J, W = parts[k]; i = np.flatnonzero((P[:, 2] > .36) & (P[:, 2] < .95))[::3]
        if not len(i): continue
        q = bend(P[i], J[i], W[i], M); O, _ = axis_of(q, H, M); h = hits(O, thick(O, q), x, T, .15); line += " | %s through the cloth %4d of %d, deepest %4.1f, mean %4.1f" % (k, (h > .002).sum(), len(h), h.max() * 1000, 1000 * h[h > .002].mean() if (h > .002).any() else 0)
        if k == "legs":                                              # and no cloth at all before a plate that lies well above the hem: seen outwards, the slit in front left out
            u = P[i]; o = (u[:, 2] > .52) & (u[:, 2] < .69) & (np.abs(u[:, 0]) > .13) & (u[:, 1] < .06); e = q[o] - O[o]; e /= np.linalg.norm(e, axis=1)[:, None]; n_ = hits(q[o] + e * .30, q[o], x, T) + hits(q[o], q[o] + e * .30, x, T); line += ", bare above the hem %4.1f %%" % (100 * (n_ == 0).mean())
        if h.max() > .004: line += " at rest %s" % P[i][h.argmax()].round(2)
    P, F, J, W = parts["chest" if who == "male" else "chest_fem"]; i = np.flatnonzero((P[:, 2] < .872) & (P[:, 2] > .69)); q = bend(P, J, W, M); f = F[np.all((P[F][..., 2] < 1.07) & (np.abs(P[F][..., 0]) < .40), axis=1) & (W * np.isin(J, (40, 41, 42, 43, 44, 70, 71, 72, 73, 74)))[F[:, 0]].sum(1).__lt__(.1)]
    free = m["im"] > 0; O, _ = axis_of(x[free], H, M); h = hits(O, x[free], q, f, .25); h[h > .09] = 0; up = m["P"][free][:, 2]; line += " | cloth out through the plates %3d of %d, deepest %4.1f" % ((h > .002).sum(), free.sum(), h.max() * 1000)
    if h.max() > .003: line += " at rest %s" % m["P"][free][h.argmax()].round(2)
    r = cs.look(x, m); line += " | over %.1f stretch %.2f" % (r["over"], r["stretch"]); print(line, flush=True); np.savez(os.path.join(ME, "work", "stance_%s_%s.npz" % (w, who)), rest=m["P"], x=x)


def cape(want, H, parts):
    """the plates behind against the cape that lies on them"""
    for w in want:
        if w in ("swing", "after"): continue
        M = cs.mats(P_[w]); ms, ex = cs.load(os.path.join(CLOAK, "cloth.json") + "|" + os.path.join(CLOAK, "shapes.json")); m = cs.join(ms)
        for who, c in (("male", "chest"), ("female", "chest_fem")):
            x = cs.run(m, limit(ex, who), P_[w], who, wind=WIND.get(w, (0, 0, 0)), feel=dict(damping=.6, reach=2.)); P, F, J, W = parts[c]; i = np.flatnonzero((P[:, 1] > .06) & (P[:, 2] < 1.36) & (P[:, 2] > .69) & (np.abs(P[:, 0]) < .34) & ((W * np.isin(J, (40, 41, 42, 70, 71, 72))).sum(1) < .1)); q = bend(P[i], J[i], W[i], M)
            A, B = (M[1] @ np.r_[H[1] + [0, 0, -.30], 1])[:3], (M[15] @ np.r_[H[15], 1])[:3]; t = np.clip(((q - A) @ (B - A)) / ((B - A) @ (B - A)), 0, 1); o_ = A + (B - A) * t[:, None]; h = hits(o_, thick(o_, q), x, m["T"], .2); h[h > .3] = 0
            print("%-7s %-6s | plates through the cape %4d of %d, deepest %.1f mm%s" % (w, who, (h > .001).sum(), len(q), h.max() * 1000, " at rest %s" % P[i][h.argmax()].round(2) if h.max() > .001 else ""), flush=True)


def main(want):
    H, _ = cs.skeleton(); H = np.array(H); parts = {k: glb(k) for k in ("legs", "feet", "chest", "chest_fem")}; 
    if os.environ.get("CAPE"): return cape(want, H, parts)
    for w in want:
        if w == "swing":
            for who, end in (("male", ""), ("female", "fem")):
                m = cs.join(cs.load(os.path.join(D, "soft", "cloth%s.json" % end))[0])
                for i, (M, x) in enumerate(swing(m, shapes(), who)): measure("swing%d" % i, who, m, M, x, H, parts)
            continue
        if w == "after":
            for who, end in (("male", ""), ("female", "fem")): m = cs.join(cs.load(os.path.join(D, "soft", "cloth%s.json" % end))[0]); M, x = after(m, shapes(), who)[0]; measure(w, who, m, M, x, H, parts)
            continue
        M = cs.mats(P_[w])
        for who, end in (("male", ""), ("female", "fem")):
            m = cs.join(cs.load(os.path.join(D, "soft", "cloth%s.json" % end))[0]); measure(w, who, m, M, cs.run(m, limit(shapes(), who), P_[w], who, wind=WIND.get(w, (0, 0, 0))), H, parts)


if __name__ == "__main__": main([a for a in sys.argv[1:] if a in P_ or a in ("swing", "after")] or ["idle", "after", "block", "blockb", "fight", "run", "run2", "run3", "stand", "crouch"])
