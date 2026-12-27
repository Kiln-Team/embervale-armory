"""The Harvest Warden's apron as heavy waxed canvas, without the plank grain. Shape, bones, moving cloth and the layout of everything else stay as in harvest_soft.
python harvest_b/apron.py : the picture; blender -b --factory-startup --python harvest_b/apron.py -- mesh : the uv of the apron, bib and pockets in true measure, evenly in both directions, and those of the moving panel"""
import os, shutil, sys
import numpy as np
ME = os.path.dirname(os.path.abspath(__file__)); OLD = os.path.join(ME, "..", "harvest_soft"); K = .62; APRON = (0, .201, .44, .5925); STRIP = (0, .006, .40, .194); LOW, BIB, ZC = .112, .328, (.780, 1.250); YC = (APRON[1] + APRON[3]) / 2
def lay(x, z): b = z > 1.065; return np.clip(np.where(b, BIB, LOW) + x * K, .004, .436), np.clip(YC + (z - np.where(b, ZC[1], ZC[0])) * K, APRON[1] + .004, APRON[3] - .004)
if "mesh" in sys.argv:
    sys.path[:0] = [os.path.join(ME, "..", "kit3")]
    from kit3 import *  # noqa
    from kit_mesh import export
    ME = os.path.dirname(os.path.abspath(__file__)); OLD = os.path.join(ME, "..", "harvest_soft"); K = .62; APRON = (0, .201, .44, .5925); STRIP = (0, .006, .40, .194); LOW, BIB, ZC = .112, .328, (.780, 1.250); YC = (APRON[1] + APRON[3]) / 2      # again: kit3 brings a K and a ZC of its own
    bpy.ops.wm.read_factory_settings(use_empty=True); new_ = new(os.path.join(OLD, "glb", "chest_rigged.glb")); arm = next(o for o in new_ if o.type == "ARMATURE"); n = {"apron": 0, "strip": 0}
    for o in new_:
        if o.type != "MESH" or not o.data.materials or "game_material_0" not in o.data.materials[0].name: continue
        uv = o.data.uv_layers.active.data; mw = o.matrix_world
        for f in o.data.polygons:
            c = np.mean([uv[l].uv for l in f.loop_indices], 0); w = "strip" if STRIP[0] - .002 < c[0] < STRIP[2] + .002 and c[1] < STRIP[3] + .002 else "apron" if c[0] < APRON[2] + .002 and APRON[1] - .001 < c[1] < APRON[3] + .001 else None
            if not w: continue
            n[w] += 1; Q = np.array([mw @ o.data.vertices[o.data.loops[l].vertex_index].co for l in f.loop_indices]); up_ = Q[:, 2].mean() > 1.065; u, v = lay(Q[:, 0], np.where(up_, np.maximum(Q[:, 2], 1.0651), np.minimum(Q[:, 2], 1.0649)))
            for l, a, b in zip(f.loop_indices, u, v): uv[l].uv = (a, b)
    print("APRON faces laid anew", n); os.makedirs(os.path.join(ME, "glb"), exist_ok=True); export(os.path.join(ME, "glb", "chest_rigged.glb"), [o for o in new_ if o.type == "MESH" and not o.name.startswith("Ico")], arm)
    z = dict(np.load(os.path.join(OLD, "work", "chest_soft.npz"), allow_pickle=True)); P = z["P0"].astype(float); a, b = P.shape[:2]; down = np.concatenate([np.zeros((1, b)), np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2), 0)]); across = np.concatenate([np.zeros((a, 1)), np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2), 1)], 1); x = across - across[:, -1:] / 2
    if P[0, -1, 0] < P[0, 0, 0]: x = -x
    U = np.stack(lay(x, np.minimum(1.0649, 1.0649 - down)), -1); z["U0"] = U.astype(z["U0"].dtype).reshape(z["U0"].shape); np.savez(os.path.join(ME, "work", "chest_soft.npz"), **z); shutil.copy(os.path.join(OLD, "work", "chest_chains.json"), os.path.join(ME, "work")); print("APRON done"); sys.exit()
sys.path[:0] = [os.path.join(ME, "..", "kit3")]
from paint3 import *  # noqa
from PIL import Image
CAN = [(92, 52, 30), (132, 78, 46), (164, 104, 64), (194, 138, 92)]; A = Atlas(); cloth(A, APRON, CAN, 811, 5.0, dirt=0); h, W, yy, xx, u, v = size(APRON); ys, xs = box(APRON); c = A.base[ys, xs].copy(); ht = A.height[ys, xs].copy()
low = u < .5; s = np.where(low, u - LOW / .44, u - BIB / .44) * .44 / K; q = v                                     # s = metres from the middle
wave = np.sin(s * 34 + 1.6 * np.sin(q * 5.2) + .7 * noise(h, W, 80, 50, 812)) * np.where(low, smooth(q, .95, .35), .25); pull = np.sin((q * 11 + s ** 2 * 60) * np.pi + .9 * noise(h, W, 34, 60, 813)) * np.where(low, smooth(q, .74, .95), smooth(q, .42, .20)) * .6
c = c * (1 + .12 * wave + .10 * pull + .06 * noise(h, W, 60, 50, 814))[..., None]; worn = (np.exp(-(s / .10) ** 2 - ((q - np.where(low, .42, .55)) / .16) ** 2) * np.clip(.7 + .4 * noise(h, W, 16, 16, 815), 0, 1))[..., None]; c = c * (1 - .22 * worn) + np.array([.80, .63, .46]) * .22 * worn
soil = smooth(noise(h, W, 30, 26, 816) + np.where(low, 1.5 * smooth(q, .24, .02), 0), .9, 2.0)[..., None]; c = c * (1 - .34 * soil * np.array([.75, .9, 1.05])); crease = np.exp(-(noise(h, W, 26, 40, 817) / .05) ** 2) * smooth(noise(h, W, 50, 50, 818), .1, 1.0); c = c * (1 + .14 * crease)[..., None]
A.set(APRON, np.clip(c, 0, 1), ht + 1.4 * wave + 1.2 * pull + .5 * crease, .90); tmp = os.path.join(ME, "work", "apron_tex"); A.save(tmp, 1.9); out = os.path.join(ME, "tex_src", "chest"); os.makedirs(out, exist_ok=True); src = os.path.join(OLD, "tex_src", "chest")
for f in ("base_color", "normal", "metallic", "roughness"):
    a = np.array(Image.open(os.path.join(src, f + ".png")).convert("RGB")); b = np.array(Image.open(os.path.join(tmp, ("base_painted" if f == "base_color" and os.path.exists(os.path.join(tmp, "base_painted.png")) else f) + ".png")).convert("RGB").resize((a.shape[1], a.shape[0]))); H = a.shape[0]; r = slice(int((1 - APRON[3]) * H), int(np.ceil((1 - APRON[1]) * H)) - 1), slice(0, int(APRON[2] * H)); a[r] = b[r]; Image.fromarray(a).save(os.path.join(out, f + ".png"))
shutil.copy(os.path.join(src, "emissive_linear.npy"), out)
import json
sq = lambda r: [r[0], .201 + .799 * r[1], r[2], .201 + .799 * r[3]]
PL = dict(TORSO=sq((0, .5, .60, 1)), SLEEVE_L=sq((.61, .755, 1, 1)), SLEEVE_R=sq((.61, .5, 1, .745)), APRON=list(APRON), STRAP=sq((.45, 0, .60, .49)), ROPE=sq((.62, .42, 1, .49)), POUCH=sq((.62, .02, .86, .30)), IRON=sq((.62, .32, .78, .41)), WOOD=sq((.80, .32, 1, .41)), WHEAT=sq((.88, .16, .99, .30)), STRAND=sq((.88, .02, .99, .14)), XM1=list(STRIP), XM2=[.41, .006, .62, .194], XS1=[.63, .104, .80, .194], XS2=[.63, .006, .80, .094], XS3=[.81, .104, .995, .194], XS5=[.81, .006, .995, .094])
KD = dict(TORSO="cloth", SLEEVE_L="cloth", SLEEVE_R="cloth", APRON="cloth", STRAP="hide", ROPE="set", POUCH="cloth", IRON="metal", WOOD="wood", WHEAT="set", STRAND="set", XM1="hide", XM2="cloth", XS1="rim", XS2="hide", XS3="hide", XS5="hide")
for d in (os.path.join(ME, "work"),): json.dump({**KD, "_places": PL}, open(os.path.join(d, "chest_kinds.json"), "w"))
print("APRON painted")
