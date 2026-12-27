"""A keen::RenderModelChainData of our own: straight swinging chains hung on joints of the player's skeleton (research_chain_length.md has the
record's rules). A frame is (R, p): R's rows are the frame's axes in the model, p its place; the bones of a chain look along their x axis.
python chains.py: the game's own chains worked out again from their joints' places, and compared."""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); import gear_paths  # noqa: E402
import json, os, sys, uuid
import numpy as np
GEAR = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
FEEL = {"stiffness": 10000.0, "bendStiffness": 2.0, "stretchLimit": 1.0, "inverseMass": 1.0, "damping": .25, "friction": .1, "linearInertiaHorizontal": 9830,
        "linearInertiaVertical": 9830, "angularInertia": .3, "centrifugalInertia": .3, "dragCoefficient": .1, "restCurvatureScale": 0.0, "compressionLimit": 1.0,
        "motionRadius": [1.0, 2.0, 2.0, 2.0, 2.0, 2.0, 2.0], "particleRadius": 0, "bendStiffnessTipScale": 255, "gravityScale": 100, "angleLimitCos": [0] * 7}
v3 = lambda v: {k: float(x) for k, x in zip("xyz", v)}
m43 = lambda R, p: {"rot": {k: v3(r) for k, r in zip("xyz", R)}, "pos": v3(p)}
get = lambda m: (np.array([[m["rot"][a][k] for k in "xyz"] for a in "xyz"]), np.array([m["pos"][k] for k in "xyz"]))


def joint_frame(hier, j):
    """a joint of the skeleton as it stands: the inverse of its skin to joint matrix"""
    R, p = get(hier["skinToJointMatrices"][j]); return R.T, -R @ p


def frame_along(d, hint=(0, 0, 1)):
    x = np.array(d, float); x /= np.linalg.norm(x); z = np.array(hint, float); z = z - x * z.dot(x)
    if np.linalg.norm(z) < 1e-3: return frame_along(d, (1, 0, 0))
    z /= np.linalg.norm(z); return np.stack([x, np.cross(z, x), z])


def record(chains, colliders, hier):
    """chains: {"joint": hierarchy joint, "points": the joints' places (straight, 2 to 8), "slots": their palette slots, "feel": {}, "collider": number,
    "frames": optional} ; colliders: lists of (centre, radius, hierarchy joint), at most 4 spheres each as in the game"""
    out = {k: [] for k in ("chains", "chains2", "configs", "chainColliders", "anchorHierarchyJoints", "anchorDefaultPose", "anchorRestPosition", "joints", "modelMatrices",
                           "skinToJointMatrix", "restPosition", "constraintJoints", "constraints")}
    for c in colliders:
        assert len(c) <= 4; out["chainColliders"].append({"hasSkinning": bool(c), "capsules": [], "spheres": [{"center": v3(p), "radius": float(r), "skinningData": {"jointIndices": [j, 0, 0, 0], "jointWeights": [255, 0, 0, 0]}} for p, r, j in c]})
    for i, c in enumerate(chains):
        P = np.array(c["points"], float); n = len(P); assert 2 <= n <= 8 and len(c["slots"]) == n; R0, p0 = c.get("anchor") or joint_frame(hier, c["joint"]); b = len(out["joints"])
        F = c.get("frames") or [frame_along(P[1] - P[0])] * n; far = np.linalg.norm(P - P[0], axis=1); along = (P - P[0]) @ (P[1] - P[0]) / far[1]; assert np.abs(along - far).max() < 1e-3 * max(1, far[-1]), "a chain's rest is not straight"
        for k in range(n):
            out["modelMatrices"].append(m43(F[k] @ R0.T, R0 @ (P[k] - p0))); out["skinToJointMatrix"].append(m43(F[k].T, -F[k] @ P[k])); R0, p0 = F[k], P[k]
        feel = dict(FEEL, **c.get("feel", {})); ext = int(along[-1] * 1000 + 1e-4)
        cfg = dict(feel, count=n, extentRestPosition=ext, extentMaxAllowedDist=int(2000 * feel["stretchLimit"] * far[-1] + 1e-4), restPosition=[(max(-511, -int(a * 1000 / ext * 511 + .5)) & 1023) << 10 for a in along[1:]])
        out["chains2"].append({"propagateRotation": True, "gravity": 9.81, "config": cfg, "guid": str(uuid.uuid5(uuid.UUID("5a0c5f0e-8f3d-4c1e-9a59-0c1fd6d3b9a1"), "%s %d" % (c.get("name", "chain"), i))),
                               "colliderIndex": c.get("collider", 0), "jointBeginIndex": b, "jointEndIndex": b + n})
        out["joints"] += [int(s) for s in c["slots"]]; A = c.get("anchor") or joint_frame(hier, c["joint"]); out["anchorHierarchyJoints"].append(int(c["joint"])); out["anchorDefaultPose"].append(m43(*A))
    return out


ARMS = {*range(40, 69), *range(70, 100)}                           # upper arms and everything on them


def torso(pos, skin):
    """the sides of the body let go of the arms: the models stand with the arms out, and a waist that hangs on the upper arms is pulled in when they drop"""
    ramp = lambda v, a, b: float(np.clip((v - a) / (b - a), 0, 1)); out = []; n = 0
    for p, (js, ws) in zip(pos, skin):
        a = sum(w for j, w in zip(js, ws) if j in ARMS); k = max(ramp(p[1], 1.22, 1.36), ramp(abs(p[0]), .205, .240))
        if a <= .004 or k >= 1: out.append((js, ws)); continue
        d = {}; rest = {j: w for j, w in zip(js, ws) if j not in ARMS} or {13 if p[1] < 1.3 else 15: 1.0}; s = sum(rest.values()); n += 1
        for j, w in zip(js, ws):
            if j in ARMS: d[j] = w * k
        for j, w in rest.items(): d[j] = w / s * (1 - a * k)
        t = sum(d.values()); d = {j: w / t for j, w in d.items() if w / t > .004}; out.append((list(d), list(d.values())))
    return out, n


def whole(rigid, chains_):
    """a chain's list of points gets every point of the parts it names: the finishing pass rounds the charms and gives them points the list does not know"""
    at = {}; up = []
    def top(i):
        while up[i] != i: up[i] = up[up[i]]; i = up[i]
        return i
    keys = [[at.setdefault(tuple(k), len(at)) for k in np.round(np.array(r["pos"]) / 2e-5).astype(int).tolist()] for r in rigid]; up = list(range(len(at)))
    for r, k in zip(rigid, keys):
        for t in r["lods"][0]:
            a = top(k[t[0]])
            for i in t[1:]: up[top(k[i])] = a
    P = np.concatenate([np.array(r["pos"]) for r in rigid]); part = np.array([top(i) for k in keys for i in k]); back = lambda Q: np.stack([-Q[:, 0], -Q[:, 2], Q[:, 1]], -1)
    for c in chains_:
        V = np.array(c["verts"]); T = np.stack([-V[:, 0], V[:, 2], -V[:, 1]], -1); lo, hi = T.min(0) - .004, T.max(0) + .004; d = np.full(len(P), 9.0); near = ((P > lo) & (P < hi)).all(1); d[near] = [np.abs(T - p).max(1).min() for p in P[near]]
        u, k = np.unique(part[d < 1.5e-4], return_counts=True); u = u[k > .2 * np.array([(part == x).sum() for x in u])]; mine = np.isin(part, u);          # two charms may share a point or two at the hanger
        q = P[mine]; assert len(q) and ((q > lo) & (q < hi)).all(), "a swinging part is joined to a solid one"
        c["verts"] = back(q).tolist()


def attach(every, rigid, chains_, tag="SOFT"):
    """the groups' skins from hierarchy joints to palette slots, and each point of a swinging part (soft.swing's list, Blender space) onto the joints
    beside it along its chain, whose places and slots go into the list; -> (the hierarchy joints of the first slots, the number of slots)"""
    game = lambda P: np.stack([-P[..., 0], P[..., 2], -P[..., 1]], -1)
    q = [np.array(r["pos"]) for r in rigid]; mine = [np.zeros(len(x), bool) for x in q]
    for c in chains_:
        T = game(np.array(c.pop("verts"))); lo, hi = T.min(0) - 1e-3, T.max(0) + 1e-3; keys = {tuple(k) for o in np.ndindex(2, 2, 2) for k in np.floor(T / 1e-4 + np.array(o) - .5).astype(int).tolist()}
        c["at"] = [[i for i in np.nonzero(((x > lo) & (x < hi)).all(1))[0] if tuple(np.floor(x[i] / 1e-4).astype(int).tolist()) in keys] for x in q]; c["drawn"] = len(T); assert any(c["at"])
        for m, at in zip(mine, c["at"]): m[at] = True
    for c in chains_:                                                # it hangs on the joint that carries the solid part nearest to its first point
        P = c["points"] = game(np.array(c["points"])); d, k, i = min((float(e.min()), k, int(e.argmin())) for k, x in enumerate(q) for e in [np.linalg.norm(x - P[0], axis=1) + 9 * mine[k]]); js, ws = rigid[k]["skin"][i]; c["joint"] = js[int(np.argmax(ws))]
    used = sorted({j for r in every for js, ws in r["skin"] for j in js}); slot = {j: i for i, j in enumerate(used)}; total = len(used)
    for r in every: r["skin"] = [([slot[j] for j, w in zip(js, ws) if w > 0], [w for w in ws if w > 0]) for js, ws in r["skin"]]
    for c in chains_:
        P = c["points"]; n = len(P); c["slots"] = list(range(total, total + n)); total += n; L = np.linalg.norm(P[-1] - P[0])
        for r, x, at in zip(rigid, q, c.pop("at")):
            for i in at:
                t = float(np.clip((x[i] - P[0]) @ (P[-1] - P[0]) / L ** 2, 0, 1)) * (n - 1); k = min(int(t), n - 1); u = t - k          # a link follows the joint above it; near the next joint it bends over
                w = np.clip((u - .7) / .6, 0, 1) if k < n - 1 else 0; w2 = np.clip((.3 - u) / .6, 0, 1) if 0 < k else 0; m_ = {k: 1 - w - w2, k + 1: w, k - 1: w2}; m_ = {a: float(b) for a, b in m_.items() if b > .004}
                r["skin"][i] = ([c["slots"][a] for a in m_], list(m_.values()))
    print("%s %d chains, joints each %s, hung on %s" % (tag, len(chains_), [len(c["points"]) for c in chains_], [c["joint"] for c in chains_]))
    return used, total


if __name__ == "__main__":
    sys.path.insert(0, gear_paths.EMF); import rendermodel as rm
    hier = rm.load_record(os.path.join(GEAR, "export_2026-12-22", "models", "armor_w_ear_tank_01_chest.hierarchy.json")); worst = {}; tested = bent = 0
    for l in open(os.path.join(GEAR, "export_chain2", "chains.tsv"), encoding="utf-8"):
        l = l.rstrip("\n").split("\t"); g = json.loads(l[9])
        if not l[2].startswith("87b29df6"): continue
        for i, ch in enumerate(g["chains2"]):
            b, e = ch["jointBeginIndex"], ch["jointEndIndex"]; S = [get(m) for m in g["skinToJointMatrix"][b:e]]; P = np.array([-R @ p for R, p in S]); d = P - P[0]
            j = g["anchorHierarchyJoints"][i]; A, Ag = joint_frame(hier, j), get(g["anchorDefaultPose"][i])
            for n, q in (("anchor turn", np.abs(A[0] - Ag[0]).max()), ("anchor place", np.abs(A[1] - Ag[1]).max())): worst[n] = max(worst.get(n, 0), q)
            if np.linalg.norm(np.cross(d, d[1] / np.linalg.norm(d[1])), axis=1).max() > 4e-4: bent += 1; continue
            r = record([{"joint": j, "points": P, "slots": g["joints"][b:e], "frames": [R.T for R, p in S], "anchor": Ag, "feel": {k: ch["config"][k] for k in FEEL}}], [[]], hier); tested += 1
            for k in ("modelMatrices", "skinToJointMatrix"):
                for x, y in zip(r[k], g[k][b:e]): (Rx, px), (Ry, py) = get(x), get(y); worst[k + " turn"] = max(worst.get(k + " turn", 0), np.abs(Rx - Ry).max()); worst[k + " place"] = max(worst.get(k + " place", 0), np.abs(px - py).max())
            c, q = r["chains2"][0]["config"], ch["config"]; assert sorted(c) == sorted(q) and sorted(r) == sorted(g); un = lambda v: ((v >> 10 & 1023) + 512) % 1024 - 512
            for k, z in (("extentRestPosition", 0), ("extentMaxAllowedDist", 0)): worst[k] = max(worst.get(k, 0), abs(c[k] - q[k]))
            worst["rest"] = max([worst.get("rest", 0)] + [abs(un(x) - un(y)) for x, y in zip(c["restPosition"], q["restPosition"])])
    print("%d straight chains of worn game models worked out again, %d bent ones left out; worst differences:" % (tested, bent)); [print("  %-28s %.5f" % x) for x in worst.items()]
