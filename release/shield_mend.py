"""shield_mend.py <shield.glb> <new.glb>: gives an inner side to what closed_check.py names HOLE: places where the first surface looks away from the eye, in its 26 views (straight and slanted, front and back).
Those triangles come a second time, turned round, with the same picture and places; shape, picture and ids stay. Prints closed_check's largest hole before and after"""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); import gear_paths  # noqa: E402
import json, os, sys
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), (gear_paths.WORK + "/py")]
import numpy as np, closed_check as cc
from scipy import ndimage as nd
CT = {5121: "u1", 5123: "<u2", 5125: "<u4", 5126: "<f4"}; WD = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}
VIEWS = [(side, d, an) for side in (1, -1) for d, an in [(0, 0)] + [(d, k) for d in (25, 45) for k in np.arange(6) * np.pi / 3]]


def turned(f, out, turn):
    """turn: which triangles, over all parts in the file's order"""
    b = open(f, "rb").read(); n = int.from_bytes(b[12:16], "little"); J = json.loads(b[20:20 + n]); B = bytearray(b[28 + n:]); o = nv = 0
    def get(i): c = J["accessors"][i]; v = J["bufferViews"][c["bufferView"]]; w = np.dtype(CT[c["componentType"]]).itemsize * WD[c["type"]]; assert v.get("byteStride", w) == w; return np.frombuffer(bytes(B), CT[c["componentType"]], c["count"] * WD[c["type"]], v.get("byteOffset", 0) + c.get("byteOffset", 0)).reshape(-1, WD[c["type"]])
    def put(i, x):
        c = J["accessors"][i]; B.extend(b"\0" * (-len(B) % 4)); d = x.astype(CT[c["componentType"]]).tobytes(); v = {k: q for k, q in J["bufferViews"][c["bufferView"]].items() if k == "target"}; v.update(buffer=0, byteOffset=len(B), byteLength=len(d)); B.extend(d); J["bufferViews"].append(v); c["bufferView"] = len(J["bufferViews"]) - 1; c.pop("byteOffset", None); c["count"] = len(x)
        if "min" in c: c["min"], c["max"] = x.min(0).tolist(), x.max(0).tolist()
    for m in J["meshes"]:
        for p in m["primitives"]:
            I = get(p["indices"]).reshape(-1, 3).astype(np.int64); t = turn[o:o + len(I)]; o += len(I); n0 = J["accessors"][p["attributes"]["POSITION"]]["count"]; nv += n0
            if not t.any(): continue
            u, inv = np.unique(I[t], return_inverse=True); nv += len(u)
            for k, i in p["attributes"].items(): x = get(i); y = -x[u] if k == "NORMAL" else x[u]; put(i, np.concatenate([x, y]))
            if n0 + len(u) > 65535 and J["accessors"][p["indices"]]["componentType"] == 5123: J["accessors"][p["indices"]]["componentType"] = 5125
            put(p["indices"], np.concatenate([I, inv.reshape(-1, 3)[:, ::-1] + n0]).reshape(-1, 1))
    assert o == len(turn); B.extend(b"\0" * (-len(B) % 4)); J["buffers"][0]["byteLength"] = len(B); t = json.dumps(J, separators=(",", ":")).encode(); t += b" " * (-len(t) % 4)
    open(out, "wb").write(b"glTF" + (2).to_bytes(4, "little") + (28 + len(t) + len(B)).to_bytes(4, "little") + len(t).to_bytes(4, "little") + b"JSON" + t + len(B).to_bytes(4, "little") + b"BIN\0" + bytes(B)); return nv


def points(f): b = open(f, "rb").read(); J = json.loads(b[20:20 + int.from_bytes(b[12:16], "little")]); return sum(J["accessors"][p["attributes"]["POSITION"]]["count"] for m in J["meshes"] for p in m["primitives"])


def away(P, F, ax, step=.002):
    """how often each triangle is the first thing in the way, looks away, and nothing behind it is drawn either: daylight"""
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sets", "pose")); import raster as r
    hit = np.zeros(len(F), int); o = [i for i in range(3) if i != ax]; Q = P - (P.min(0) + P.max(0)) / 2
    for side, d, an in VIEWS:
        v = np.zeros(3); v[ax] = side; v[o[0]], v[o[1]] = np.tan(np.radians(d)) * np.array([np.cos(an), np.sin(an)]); v /= np.linalg.norm(v); u = np.cross(v, np.eye(3)[o[1]]); u /= np.linalg.norm(u); w = np.cross(v, u); S = np.stack([Q @ u, Q @ w, 9 - Q @ v], -1); lo = S[:, :2].min(0) - 4 * step; n = np.ceil((S[:, :2].max(0) - lo) / step).astype(int) + 6; S[:, :2] = (S[:, :2] - lo) / step; T = S[F]; front = (T[:, 1, 0] - T[:, 0, 0]) * (T[:, 2, 1] - T[:, 0, 1]) - (T[:, 1, 1] - T[:, 0, 1]) * (T[:, 2, 0] - T[:, 0, 0]) > 0; I = {}
        for k, m in ((0, np.ones(len(F), bool)), (1, front)): j = np.flatnonzero(m); Z = np.full((n[1], n[0]), 1e9); i = np.full(Z.shape, -1); r.raster(T[j].reshape(-1, 9), n[0], n[1], Z, i, np.zeros(Z.shape), np.zeros(Z.shape)); I[k] = np.where(i >= 0, j[i], -1)
        M = nd.binary_opening((I[0] >= 0) & (I[1] < 0), np.ones((2, 2))); L, c = nd.label(M); big = np.bincount(L.ravel()) * step * step * 1e4 > .3; big[0] = False; hit += np.bincount(I[0][big[L]], minlength=len(F))
    return hit


def worst(P, F, ax): return max([x[1] for side, d, an in VIEWS for x in cc.through(P, F, ax, side, (d, an)) if x[0] == "HOLE"] or [0.])


if __name__ == "__main__":
    f, out = sys.argv[1:3]; P, F = cc.load(f); ax = int(np.argmin(np.ptp(P, axis=0))); w0 = worst(P, F, ax); t = np.zeros(len(F), bool); G = F
    for _ in range(3):                                               # what is drawn now may show the next one
        h = away(P, np.concatenate([F, F[t][:, ::-1]]), ax)[:len(F)] >= 2
        if not (h & ~t).any(): break
        t |= h
    nv = turned(f, out, t); P, F = cc.load(out); print("%s: %d of %d triangles have an inner side now, %d points; largest hole %.1f -> %.1f cm2" % (out, t.sum(), len(t), nv, w0, worst(P, F, ax)))
