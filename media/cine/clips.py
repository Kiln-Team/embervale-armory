"""clips.py: decodes game clips (EML dumps) to <work>/clips/<name>.npz: W (frames, joints, 4, 4) world matrices in glTF space, parents, B (bind world matrices).
The hero's moves are the skeleton warriors' clips (77 joints, all of them also in the player's skeleton) put on the player's own skeleton by joint name hash."""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); import gear_paths  # noqa: E402
import glob, json, os, sys
import numpy as np
A = (gear_paths.DUMPS + "/"); OUT = (gear_paths.WORK + "/beta/cine/clips/")
sys.path.insert(0, gear_paths.EMF)
import gamegltf, joint_animation as ja  # noqa: E402
PLAYER, HERO, ELITE, VUKAH, MAGE = "87b29df6-6518-43ef-9298-e3f85a6204b9", "6d3d9870-fbfd-41bd-abc0-8cd9388b117c", "ac959ced-4979-46ad-a64c-a9328e79f703", "94262157-730c-4daf-b672-54915c550b45", "5a4d9d98-ca0c-4ff6-abf7-6200ffbe9a09"
V4 = lambda q, k="xyzw": tuple(q[c] for c in k)


def hier(g):
    j = json.load(open(A + "model_survey/hierarchies/%s.json" % g)); n = [x if isinstance(x, int) else x["value"] for x in j["jointNames"]]
    p = [-1 if x == 65535 else x for x in j["jointParentIndices"]]; r = [(V4(d["orientation"]), V4(d["position"], "xyz"), V4(d["scale"], "xyz")) for d in j["defaultPoseJoints"]]
    return n, p, r


def mat(q, t, s):
    x, y, z, w = np.array(q, float) / np.linalg.norm(q); M = np.eye(4)
    M[:3, :3] = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]) * np.array(s); M[:3, 3] = t; return M


def world(pose, par):
    out = []
    for j, (q, t, s) in enumerate(pose[:len(par)]):
        M = mat(gamegltf.mirror_quat(q), gamegltf.mirror_vec(t), s); out.append(M if par[j] < 0 else out[par[j]] @ M)
    return np.array(out)


def find(prefix): return glob.glob(A + "models/anim/export_*/clips/*_%s*.json" % prefix)[0]


def rootmotion(prefix, n):
    f = glob.glob(A + "models/anim/export_*/root_motion/*_%s*.json" % prefix)
    if not f: return np.tile(np.eye(4), (n, 1, 1))
    j = json.load(open(f[0])); q, p = j["orientations"], j["positions"]; out = []
    for i in range(n):
        k = min(int(i * (len(p) - 1) / max(n - 1, 1) + .5), len(p) - 1); out.append(mat(gamegltf.mirror_quat(V4(q[k])), gamegltf.mirror_vec(V4(p[k], "xyz")), (1, 1, 1)))
    return np.array(out)


def main():
    pn, pp, pr = hier(PLAYER)
    for a in sys.argv[1:]:
        name, who, prefix = a.split(":"); n, p, r = hier({"hero": HERO, "elite": ELITE, "vukah": VUKAH, "mage": MAGE}[who]); c = json.load(open(find(prefix))); F = c["frameCount"]; Ws = []; par, rest = (p, r) if who == "vukah" else (pp, pr)
        for f in range(F):
            pose = ja.sample(c, f, r)
            if who != "vukah":
                at = {h: i for i, h in enumerate(n)}; mine = []; size = pr[1][1][1] / r[1][1][1]
                for j, h in enumerate(pn):
                    if h not in at: mine.append(pr[j]); continue
                    k = at[h]; q, t, s = pose[k]; off = (np.array(t) - np.array(r[k][1])) * size if j <= 1 else np.zeros(3)
                    mine.append((pr[j][0] if j in (64, 94, 66, 96) else q, tuple(np.array(pr[j][1]) + off), pr[j][2]))       # the player's own bone lengths and grips, the clip's turns; the hips move as far as the shorter legs allow
                pose = mine
            Ws.append(world(pose, par))
        W = np.array(Ws); R = rootmotion(prefix, F)
        if who != "vukah": R[:, :3, 3] *= pr[1][1][1] / r[1][1][1]
        np.savez(OUT + name + ".npz", W=W, parents=np.array(par), B=world(rest, par), R=R)
        print(name, "frames", F, "loop", c["flags"], "low", W[:, :, 1, 3].min().round(2), "high", W[:, :, 1, 3].max().round(2), "root motion", R[-1, :3, 3].round(2), "scale", np.linalg.norm(W[0, 1, :3, 0]).round(2))


if __name__ == "__main__": main()
