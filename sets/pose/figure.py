"""The figures the wings are shown on and measured against, in two spaces.
S = standing (Blender's: front -y, up z, the wearer's right hand at -x), D = flying (the glider pictures': ahead y, up z, the right hand at +x).
A wing is drawn once, for the right side, in W = (r outwards, h towards the head, b away from the back): S = (-r, b, h), D = (r, h, b).
body(name) -> parts with weights; stand(parts, pose) / fly(parts, clip, frame) -> points. Names: plain (the game's own leather armour, no skirt), or a finished set: ivoryrook, ivoryrook_fem ..."""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); import gear_paths  # noqa: E402
import os, sys
import numpy as np
ME = os.path.dirname(os.path.abspath(__file__)); GEAR = os.path.normpath(os.path.join(ME, "..", "..")); GL = os.path.join(GEAR, "gliders"); sys.dont_write_bytecode = True
sys.path[:0] = [p for p in ((gear_paths.WORK + "/py"), ME, GL, os.path.join(GEAR, "sets", "ivoryrook"), os.path.join(GEAR, "sets", "unlithour")) if p not in sys.path]
import gamepose as g, pilot as pl, gltf_in, clothsim as cs, stance as st
S2W = lambda V: np.stack([-V[..., 0], V[..., 2], V[..., 1]], -1); W2S = lambda V: np.stack([-V[..., 0], V[..., 2], V[..., 1]], -1)
C = np.array([[-1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, -.42], [0, 0, 0, 1.]]); CI = np.linalg.inv(C); TURN = np.diag([-1., 1., -1., 1.])      # game space of the glider -> D; the player's space is the glider's turned half round
H4 = g.hier(4); GB = g.binds(H4); PB = g.binds(pl.PH); X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
B2G = np.array([[-1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.]])      # S -> the player's game space


def body(name="plain"):
    """[(piece, points in the player's game space, weights, triangles)]"""
    if name == "plain": F = [(k, os.path.join(GEAR, "flameguard/armour/game_%s.glb" % k)) for k in ("chest", "hands", "legs", "feet", "head")]
    else: n, _, fem = name.partition("_"); R = os.path.join(GEAR, "sets", n + "_f", "glb"); F = [(k, os.path.join(R, (k + "_fem" if fem and k == "chest" else k) + "_rigged.glb")) for k in ("chest", "helm", "hands", "legs", "feet")]
    if name != "plain" and not os.path.isdir(R): R = os.path.join(GEAR, "sets", n); F = [(k, os.path.join(R, "fem" if fem and k == "chest" else "", "glb", k + "_rigged.glb")) for k in ("chest", "helm", "hands", "legs", "feet")]      # shapes that have no finer mesh yet
    out = []
    for k, f in F:
        G, _ = gltf_in.load_groups(f, pl.PH, warn=lambda *a: 0)
        for i, x in enumerate(G):
            if name == "plain" and k == "chest" and i == 0: continue      # its skirt is cloth
            V = np.array(x["pos"]); W = np.zeros((len(V), 102)); key = "skin" if "skin" in x else "joints"
            for a, s in enumerate(x[key]):
                for j, w in zip(*s): W[a, int(j)] += w
            out.append((k, V, W / W.sum(1, keepdims=True), np.array(x["lods"][0]).reshape(-1, 3)[:, ::-1]))
    return out


FIST = [(b + k + o, [(Y, -a if b == 75 else a)]) for b in (75, 45) for k, a in ((4, 50), (5, 62), (6, 38)) for o in (0, 4, 8, 12)]
ROLL = [(1, [(X, 62)]), (13, [(X, 26)]), (15, [(X, 30)]), (17, [(X, 34)]), (2, [(X, -128)]), (3, [(X, 128)]), (6, [(X, -122)]), (7, [(X, 132)]), (40, [(Y, 26), (X, -72)]), (42, [(X, -84)]), (70, [(Y, -26), (X, -72)]), (72, [(X, -84)])]      # curled up; no clip of the roll is exported
HEAVY = [(15, [(Z, 10)]), (2, [(X, -22)]), (3, [(X, 14)]), (6, [(X, 18)]), (70, [(Y, 128), (X, -10)]), (72, [(X, -40)]), (40, [(Y, 14), (X, -34)]), (42, [(X, -46)])]
WIND = [(1, [(X, 6)]), (15, [(Z, -34)]), (2, [(X, -30)]), (3, [(X, 26)]), (6, [(X, 16)]), (7, [(X, 14)]), (70, [(Y, -44), (X, 74)]), (72, [(X, -74)]), (40, [(Y, 20), (X, -58)]), (42, [(X, -70)])]      # arm drawn far back before a blow
BLADES = [(39, [(Z, -14), (Y, 10)]), (69, [(Z, 14), (Y, -10)])]      # both shoulder blades pulled back and up: in the glide clip they turn 10 to 18 degrees against the spine
P = dict(stand=st.P_["stand"], run=st.P_["run"], run2=st.P_["run2"], crouch=st.P_["crouch"], block=st.P_["block"], blow=HEAVY, wind=WIND, armback=cs.POSES["armback"], armback2=cs.POSES["armback2"], roll=ROLL, blades=st.P_["stand"] + BLADES, bladesrun=st.P_["run"] + BLADES[:1])
mats = lambda pose: cs.mats(P[pose] + FIST)


def bend(V, W, M): return np.einsum("vj,jab,vb->va", W, M, np.c_[V, np.ones(len(V))], optimize=True)[:, :3]
def stand(parts, pose):
    M = mats(pose); M = np.concatenate([M, np.repeat(np.eye(4)[None], max(0, 102 - len(M)), 0)]); return [(k, bend(cs.bl(V), W, M), T) for k, V, W, T in parts]
def fly(parts, clip, frame):
    M = pl.posed(pl.LOOP if clip == "fly" else pl.START, frame) @ PB; return [(k, (np.c_[V2, np.ones(len(V2))] @ (C @ TURN).T)[:, :3], T[:, ::-1] if 0 else T) for k, V, W, T in parts for V2 in [bend(V, W, M)]]


_c = {}
def glider(clip, frame):
    """the glider's ten joints as they carry points of the rest pose (in D's axes) into D"""
    if (clip, frame) not in _c: _c[clip, frame] = C @ (g.posed(g.FLY if clip == "fly" else g.START, frame, 4, h=H4) @ GB) @ CI
    return _c[clip, frame]
