"""Blender: panels of a chest piece that the game simulates as cloth. soft_panel() takes panel()'s shape as one single sheet and keeps it out of
the rigid mesh; save() writes them to work/chest_soft.npz (Blender space, with uv and weights) for softchest.py, and stands them in the preview."""
import json, os
import numpy as np
import kit3 as k3
from kit3 import *  # noqa
SHEETS, CHAINS = [], []
FREE = {}                                                            # a panel's number -> how free it is, when not wholly


def soft_panel(mid, half, z0, z1, off, r, flare=.03, ruffle=.012, waves=7, grow=.10, rows=15, cols=9, point=0.0, pin=2, turn=False, free=1.0):
    """panel() as a sheet; its first pin rows are sewn to the belt; turn: the picture lies on its side in the atlas, its top to the left;
    free: how far it may leave the body, 0..1 (low under a cloak: two cloths do not stop each other, a free panel flaps through it)"""
    zs, s, k = np.linspace(z0, z1, rows), np.linspace(-1, 1, cols), np.linspace(0, 1, rows)[:, None]
    T = np.broadcast_to(mid + half * s[None] * (1 + grow * k), (rows, cols)); P = skin(T, zs, off); n = nr(T)
    P = P + n * (k ** 1.15 * (flare + ruffle * np.sin(T * waves + mid)))[..., None]; P[..., 2] -= k ** 2 * point * (1 - np.abs(s) ** 1.5)
    uv = np.stack(np.meshgrid(np.linspace(.02, .98, cols), np.linspace(.98, .02, rows)), -1); uv = np.stack([1 - uv[..., 1], uv[..., 0]], -1) if turn else uv; uv = np.stack(put(r, uv[..., 0], uv[..., 1]), -1)
    SHEETS.append((P, uv, n, pin)); FREE[len(SHEETS) - 1] = free; return P, n


def soft_cord(p, n, L, w, r, end_=None, head=.045, headw=.011, rows=9, lean=.10):
    """a cord with a seed head: two narrow ribbons, the second begins on the first one's last points and is welded to it"""
    n = unit(n); s = unit(np.cross(-Z_, n)); k = np.linspace(0, 1, rows)[:, None]; C = np.asarray(p) - Z_ * L * k + n * lean * L * k; x = np.linspace(-1, 1, 3)
    def sheet(C, w_, r, pin): W_ = np.broadcast_to(w_, len(C)); P = C[:, None] + s * (x[None] * W_[:, None])[..., None]; uv = np.stack(np.broadcast_arrays(.5 + .42 * x[None], np.linspace(.95, .05, len(C))[:, None]), -1); SHEETS.append((P, np.stack(put(r, uv[..., 0], uv[..., 1]), -1), np.broadcast_to(n, P.shape), pin))
    sheet(C, w, r, 1)
    if end_: q = np.linspace(0, 1, 5)[:, None]; d = unit(C[-1] - C[-2]); sheet(C[-1] + d * head * q, np.array([w, headw * .9, headw, headw * .7, .0012]), end_, 0)


def swing(p, d, L, n, draw, feel=None, joint=None):
    """a part that swings on a chain of the game's: hung at p, along d, L long to its last joint, n joints (the first stays where it is); draw(points)
    lays its shapes down with the usual pieces, and every point of them follows the joints beside it. joint: the hierarchy joint it hangs on (a weapon's:
    the grip is 1); without it the one that carries the wearer's clothes at p"""
    from kit_mesh import V as pts
    P = np.asarray(p, float) + unit(np.asarray(d, float)) * (L * np.linspace(0, 1, n))[:, None]; before = len(pts); draw(P); w = None if joint is not None else w_of(Vector(P[0]), False, True)
    CHAINS.append(dict(points=P.tolist(), joint=joint if joint is not None else int(max(w, key=w.get)[1:]), feel=feel or {}, verts=np.concatenate(pts[before:]).round(6).tolist()))


def save_weapon(): json.dump(CHAINS, open(os.path.join(S.dir, "work", S.piece + "_chains.json"), "w"))


def save(arm):
    """-> work/chest_soft.npz and one object for the pictures"""
    d = {}
    for i, (P, uv, n, pin) in enumerate(SHEETS):
        d["P%d" % i], d["U%d" % i], d["N%d" % i], d["pin%d" % i], d["free%d" % i] = P, uv, np.broadcast_to(n, P.shape), pin, FREE.get(i, 1.0)
        j, w = np.zeros(P.shape[:2] + (4,), int), np.zeros(P.shape[:2] + (4,))
        for a in np.ndindex(P.shape[:2]):
            q = sorted(w_of(Vector(P[a]), False, True).items(), key=lambda x: -x[1])[:4]; t = sum(x for _, x in q)
            for c, (nm, x) in enumerate(q): j[a][c], w[a][c] = int(nm[1:]), x / t
        d["J%d" % i], d["W%d" % i] = j, w
    np.savez(os.path.join(S.dir, "work", "chest_soft.npz"), count=len(SHEETS), **d); json.dump(CHAINS, open(os.path.join(S.dir, "work", "chest_chains.json"), "w"))


def show(mat):
    """the sheets as a plain object, for the pictures only"""
    v, f, u = [], [], []
    for P, uv, n, pin in SHEETS:
        a, b = P.shape[:2]; o = len(v); v += P.reshape(-1, 3).tolist(); U_ = uv.reshape(-1, 2)
        for i in range(a - 1):
            for j in range(b - 1): q = [i * b + j, i * b + j + 1, (i + 1) * b + j + 1, (i + 1) * b + j]; f.append([o + x for x in q]); u += [tuple(U_[x]) for x in q]
    me = bpy.data.meshes.new("soft"); me.from_pydata(v, [], f); l = me.uv_layers.new(name="UVMap"); l.data.foreach_set("uv", np.array(u, np.float32).ravel()); o = bpy.data.objects.new("soft", me); bpy.context.collection.objects.link(o)
    for p in me.polygons: p.use_smooth = True
    me.materials.append(mat); return o
