"""python flameguard2/room.py: how far the armour's back stays from the resting cloak, mm (fine/mends/under.py for this one set)"""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); import gear_paths  # noqa: E402
import json, os, sys, numpy as np
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); sys.path[:0] = [(gear_paths.WORK + "/py"), os.path.join(H, "fine")]; import clearance as c
from scipy.interpolate import LinearNDInterpolator
R = np.array([[-p["x"], p["y"], p["z"]] for p in json.load(open(H + "/flameguard2/cloak/cloth.json"))["meshes"][0]["renderPositions"]]); f = LinearNDInterpolator(R[:, :2], R[:, 2])
for k in ("chest", "helm", "legs", "feet"):
    P = c.load(H + "/flameguard2_f/glb/%s_rigged.glb" % k, .004)[0]; P = P[P[:, 2] < 0]; d = (P[:, 2] - f(P[:, :2])) * 1000; ok = ~np.isnan(d); print(k, *["%.2f-%.2f: least %d, 1%% %d, 5%% %d |" % (a, b, d[m].min(), np.percentile(d[m], 1), np.percentile(d[m], 5)) for a, b in ((1.3, 1.6), (1.1, 1.3), (.8, 1.1), (.4, .8)) for m in [ok & (P[:, 1] >= a) & (P[:, 1] < b)] if m.sum() > 20])
