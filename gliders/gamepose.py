"""What the game does with a glider: skeleton, clips and skinning in game space (x, y up, z ahead; left-handed). `python gamepose.py` prints the joints."""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); import gear_paths  # noqa: E402
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, gear_paths.EMF); sys.dont_write_bytecode = True
import joint_animation as ja, own_skeleton as ow, rendermodel as rm
X = os.path.join(HERE, "export")
START, FLY, FAST, LEFT, RIGHT = "59d2f77f-a9a5-43a5-a1ea-f043cc56883c", "c0f4193f-ac85-4cf2-9422-1f07cb8f3930", "10a4dc93-ddc3-496c-a41a-ec6de8ed83b7", "fa6a321f-9817-4a49-9b62-c7e66816ff29", "665c1655-fd0e-4615-9d5f-a990f400f9a5"
START1, FLY1 = "141480d9-0f59-4791-950d-bad5947bef75", "125068a9-b883-4e5f-80cb-597bae791eb6"
hier = lambda k=4: rm.load_record(X + "/models/tool_glider_0%d.hierarchy.json" % k)
clip = lambda g: rm.load_record(X + "/clips/%s.json" % g)


def mats(pose, parents):
    out = []
    for (q, p, s), a in zip(pose, parents):
        R = np.array(ow.qmat(q), float).reshape(3, 3) * np.array(s); M = np.eye(4); M[:3, :3] = R; M[:3, 3] = p; out.append(M if a in (65535, -1) else out[a] @ M)
    return np.array(out)


def posed(g, frame, k=4, extra=(), h=None):
    """world matrix of every joint at a frame of a clip; extra: additive clips laid over it, (guid, weight)"""
    h = h or hier(k); rest, _ = ow.rest_of(h); par = h["jointParentIndices"]; pose = ja.sample(clip(g), frame, rest); pose = [list(x) for x in pose]
    for e, w in extra:
        for j, (q, p, s) in enumerate(ja.sample(clip(e), 0, [((0, 0, 0, 1), (0, 0, 0), (0, 0, 0))] * len(rest))):
            q = np.array(q) * w + np.array((0, 0, 0, 1)) * (1 - w); q /= np.linalg.norm(q); pose[j][0] = ow.qmul(pose[j][0], tuple(q)); pose[j][1] = tuple(np.array(pose[j][1]) + np.array(p) * w)
    return mats(pose, par)


def binds(h):
    out = []
    for e in h["skinToJointMatrices"]: M = np.eye(4); M[:3, :3] = np.array([[e["rot"][c][r] for c in "xyz"] for r in "xyz"]); M[:3, 3] = [e["pos"][c] for c in "xyz"]; out.append(M)
    return np.array(out)


def model(k, lod=0):
    m = rm.load_record(X + "/models/tool_glider_0%d.json" % k); b = open(X + "/models/tool_glider_0%d.render.bin" % k, "rb").read(); l = m["lods"][lod]; d = rm.decode_mesh(m, b, l["meshOffset"]); W = np.zeros((len(d["pos"]), 10))
    for i, s in enumerate(d["skin"]):
        for j, w in zip(*s): W[i, j] += w
    return np.array(d["pos"]), np.array(d["tris"]), np.array(d["uv"]), W


def skin(V, W, M, B): T = np.einsum("vj,jab->vab", W, M @ B); return np.einsum("vab,vb->va", T, np.c_[V, np.ones(len(V))])[:, :3]


if __name__ == "__main__":
    np.set_printoptions(precision=3, suppress=True)
    for k, S, F in ((4, START, FLY), (3, START1, FLY1)):
        h = hier(k); B = binds(h); V, T, uv, W = model(k); print("glider", k, "weights per joint", W.sum(0).round(0), "joints per point up to", (W > 0).sum(1).max())
        for j in range(10):
            w = V[W[:, j] > .5]
            if len(w): print("  joint", j, "points box", w.min(0), w.max(0))
        print("rest place", np.linalg.inv(B)[:, :3, 3])
        for name, g, fr in [("start", S, f) for f in (0, 3, 6, 9, 12, 14)] + [("fly", F, f) for f in (0, 15, 30, 45)]:
            M = posed(g, fr, k, h=h); P = skin(V, W, M, B); print(name, fr, "box", P.min(0), P.max(0), "scale", np.linalg.norm(M[:, :3, 0], axis=1))
            if fr in (0,): print(M[:, :3, 3])
