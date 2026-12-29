"""python duskswallow/hipweights.py: how the trousers' cloth goes with the bones, for the skirt that lies over it (after go.sh legs make). -> work/hipweights.npz"""
import os, sys
import numpy as np
from twin import load, prims
import layout
ME = os.path.dirname(os.path.abspath(__file__)); J, B = load(os.path.join(ME, "glb", "legs_rigged.glb")); r = layout.of("legs")["L_A"]; names = [J["nodes"][i]["name"].split("_")[0] for i in J["skins"][0]["joints"]]; P, W = [], []


def arr(a): c = J["accessors"][a]; v = J["bufferViews"][c["bufferView"]]; k = {"VEC2": 2, "VEC3": 3, "VEC4": 4}[c["type"]]; t = {5126: np.float32, 5121: np.uint8, 5123: np.uint16}[c["componentType"]]; q = np.frombuffer(bytes(B), t, c["count"] * k, v.get("byteOffset", 0) + c.get("byteOffset", 0)).reshape(-1, k); return q / np.iinfo(t).max if c.get("normalized") else q
for p in prims(J):
    a = p["attributes"]; q, uv, j, w = (arr(a[x]) for x in ("POSITION", "TEXCOORD_0", "JOINTS_0", "WEIGHTS_0")); u, v = uv[:, 0], 1 - uv[:, 1]; ok = (u > r[0]) & (u < r[2]) & (v > r[1]) & (v < r[3]); full = np.zeros((len(q), len(names))); [np.add.at(full, (np.arange(len(q)), j[:, k].astype(int)), w[:, k]) for k in range(4)]; P.append(np.stack([q[:, 0], -q[:, 2], q[:, 1]], -1)[ok]); W.append(full[ok])
P, W = np.concatenate(P), np.concatenate(W); ok = P[:, 2] > .80; P, W = P[ok], W[ok]; use = W.max(0) > .01; np.savez(os.path.join(ME, "work", "hipweights.npz"), P=P, W=W[:, use], names=np.array(names)[use])
for z in (1.05, 1.0, .95, .90): k = (np.abs(P[:, 2] - z) < .015) & (P[:, 1] < -.03) & (P[:, 0] > .05); print("KIT trousers at %.2f in front, left:" % z, dict(zip(np.array(names)[use], W[k][:, use].mean(0).round(2))) if k.any() else "none")
