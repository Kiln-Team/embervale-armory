"""Offline estimate of the carry pose: the first greataxe's idle in fit run 21 seen from behind and from in front
(fit/shots/r21_greataxe.png, cells 1 and 5) solved for both cameras, the axe in the body's frame and the elbows, then how
close a weapon glb comes to a simple body (capsules). Body frame: x to the character's left, y up, z forward, metres.
python carry_check.py"""
import glob, json, struct
import numpy as np
from PIL import Image, ImageDraw

def rot(v):
    a = np.linalg.norm(v)
    if a < 1e-9: return np.eye(3)
    k = v / a; K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + np.sin(a) * K + (1 - np.cos(a)) * K @ K

SL, SR = np.array([.183, 1.437, -.074]), np.array([-.183, 1.437, -.074])
HEAD, CHIN, CROTCH, NECK = np.array([0, 1.87, -.03]), np.array([0, 1.64, .08]), np.array([0, .86, 0]), np.array([0, 1.50, -.09])
# weapon points (x, y, z) of the first greataxe -> picture, cell coordinates
FW = [((0, 1.035, .385), (205, 415)), ((0, .83, .385), (262, 482)), ((0, .785, .215), (295, 493)), ((0, .68, .14), (333, 512)), ((0, 1.11, .265), (215, 388)),
      ((0, .785, -.215), (358, 497)), ((0, .83, -.385), (346, 452)), ((0, -.45, 0), (622, 813)), ((0, .25, 0), (454, 623)), ((0, .36, .055), (420, 590))]
BW = [((0, 1.035, -.385), (648, 458)), ((0, .83, -.385), (583, 512)), ((0, .785, -.215), (563, 497)), ((0, 1.11, -.265), (645, 420)),
      ((0, -.45, 0), (295, 677)), ((0, .68, .14), (547, 395))]
FB = [(HEAD, (459, 352)), (CHIN, (459, 456)), (SL, (540, 478)), (SR, (387, 474)), (CROTCH, (454, 727))]
BB = [(HEAD, (449, 345)), (NECK, (440, 457)), (SL, (355, 482)), (SR, (514, 490)), (CROTCH, (433, 713))]

def cam(p, X, f):
    q = X @ rot(p[:3]).T + p[3:6]
    return np.stack([450 - f * q[:, 0] / q[:, 2], 475 + f * q[:, 1] / q[:, 2]], 1)

def split(p):
    return p[0:6], p[6:12], p[12] * 1000, rot(p[13:16]) @ R0, p[16:19], p[19:22], p[22:25], p[25]
R0 = None

def resid(p):
    cf, cb, f, R, t, er, el, yr = split(p)
    r = []
    for c, W, B, els in ((cf, FW, FB, [(el, (582, 578))]), (cb, BW, BB, [(er, (570, 568)), (el, (322, 545))])):
        X = np.array([a for a, _ in W], float) @ R.T + t
        r.append(((cam(c, X, f) - np.array([b for _, b in W])) / 6).ravel())
        X = np.array([a for a, _ in B], float)
        r.append(((cam(c, X, f) - np.array([b for _, b in B])) / 9).ravel())
        X = np.array([a for a, _ in els], float)
        r.append(((cam(c, X, f) - np.array([b for _, b in els])) / 9).ravel())
    pr, pl = R @ [0, yr, 0] + t, t
    r.append(np.array([np.linalg.norm(SR - er) - .285, np.linalg.norm(er - pr) - .29, np.linalg.norm(SL - el) - .285, np.linalg.norm(el - pl) - .29]) / .015)
    r.append([(yr - .69) / .03, (p[12] - 1.6) / .8])
    return np.concatenate(r)

def solve(p):
    lam = 1e-2; r = resid(p); c = r @ r
    for _ in range(400):
        J = np.stack([(resid(p + h) - r) / 1e-5 for h in np.eye(len(p)) * 1e-5], 1)
        A = J.T @ J; d = np.linalg.solve(A + lam * np.diag(np.diag(A) + 1e-6), -J.T @ r)
        r2 = resid(p + d)
        if r2 @ r2 < c:
            done = c - r2 @ r2 < 1e-9; p, r, c, lam = p + d, r2, r2 @ r2, lam * .4
            if done: break
        else: lam *= 4
        if lam > 1e12: break
    return p, c

def show(p):
    cf, cb, f, R, t, er, el, yr = split(p)
    for n, cc, L in (("front", cf, FW), ("back", cb, BW)):
        for a, b in L: print("   ", n, a, b, (cam(cc, np.array([a], float) @ R.T + t, f)[0] - b).round(0))
    for n, cc, L in (("front", cf, FB), ("back", cb, BB)):
        for a, b in L: print("   ", n, np.round(a, 2), b, (cam(cc, np.array([a], float), f)[0] - b).round(0))

def load(path):
    b = open(path, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; j = json.loads(b[20:20 + n]); bi = b[28 + n:]
    q = j["meshes"][0]["primitives"][0]
    def acc(i, t, k):
        a = j["accessors"][i]; v = j["bufferViews"][a["bufferView"]]
        return np.frombuffer(bi, t, a["count"] * k, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, k)
    ia = q["indices"]; ty = {5125: np.uint32, 5123: np.uint16}[j["accessors"][ia]["componentType"]]
    return acc(q["attributes"]["POSITION"], np.float32, 3).astype(float), acc(ia, ty, 1).reshape(-1, 3).astype(int)

best = None
rng = np.random.default_rng(1)
y = np.array([-.65, .7, .0]); y /= np.linalg.norm(y)
z = np.array([0, 0, 1.]); R0 = np.stack([np.cross(y, z), y, z], 1)
seen = []
for k in range(40):             # starts: the haft from the left hip to over the right shoulder, one blade roughly forward
    p0 = np.concatenate([[rng.uniform(0, .6), rng.normal(0, .2), 0], [0, -1.2, -4], [rng.uniform(0, .6), np.pi + rng.normal(0, .2), 0], [0, -1.2, -4],
                         [rng.uniform(.9, 2.2)], rng.normal(0, .5, 3), [.15, 1.0, .25], [-.35, 1.2, -.1], [.4, 1.2, -.1], [.69]])
    try: p, c = solve(p0)
    except np.linalg.LinAlgError: continue
    seen.append(round(float(c), 1))
    if best is None or c < best[1]: best = (p, c)
print("costs of the starts:", sorted(seen)[:12])
p, c = best

cf, cb, f, R, t, er, el, yr = split(p)
print("cost %.1f, focal %.0f, cameras' distance %.2f %.2f, haft dir %s, blade dir %s, grip %s, right elbow %s, left elbow %s, right hand at y %.2f" % (
    c, f, cf[5], cb[5], R[:, 1].round(2), R[:, 2].round(2), t.round(2), er.round(2), el.round(2), yr))
show(p)
pr = R @ [0, yr, 0] + t
# body: capsules (from, to, radius)
BODY = {"head": ((0, 1.68, -.02), (0, 1.77, -.02), .105), "neck": ((0, 1.50, -.07), (0, 1.62, -.03), .065),
        "chest": ((-.09, 1.34, -.05), (.09, 1.34, -.05), .15), "belly": ((-.05, 1.05, -.02), (.05, 1.05, -.02), .14),
        "right shoulder": (SR, SR + (er - SR) * .3, .075), "left shoulder": (SL, SL + (el - SL) * .3, .075),
        "right upper arm": (SR, er, .058), "right forearm": (er, er + (pr - er) * .85, .045), "left upper arm": (SL, el, .058), "left forearm": (el, t, .045)}

def report(name, w, tri):
    pts = np.concatenate([w, w[tri].mean(1)] + [(w[tri] * k).sum(1) for k in (np.array([[.6, .2, .2]]).T[None], np.array([[.2, .6, .2]]).T[None], np.array([[.2, .2, .6]]).T[None])])
    X = pts @ R.T + t
    print(name)
    for b, (a, e, r) in BODY.items():
        a, e = np.array(a, float), np.array(e, float); d = e - a
        s = np.clip((X - a) @ d / (d @ d), 0, 1); dist = np.linalg.norm(X - a - s[:, None] * d, axis=1) - r
        blade = np.hypot(pts[:, 0], pts[:, 2]) > .125
        i = np.where(blade)[0][dist[blade].argmin()]
        print("  %-16s blades %+5.1f cm (nearest at weapon y %.2f z %+.2f)%s" % (b, 100 * dist[i], pts[i, 1], pts[i, 2], "  CUTS" if dist[i] < 0 else ""))

src = Image.open("../../fit/shots/r21_greataxe.png").convert("RGB")
def draw(w, tri, out):
    im = Image.new("RGB", (1800, 950))
    for k, (cc, x0) in enumerate(((cf, 3600), (cb, 0))):
        im.paste(src.crop((x0, 0, x0 + 900, 950)), (900 * k, 0))
    d = ImageDraw.Draw(im)
    for k, cc in enumerate((cf, cb)):
        for q in cam(cc, w @ R.T + t, f): d.point((q[0] + 900 * k, q[1]), fill=(0, 255, 255))
        for a, e, r in BODY.values():
            s = cam(cc, np.array([a, e], float), f); d.line([(x + 900 * k, y) for x, y in s], fill=(255, 0, 255), width=3)
            for (x, y) in s:
                rr = r * f / 4 if False else r * f / -cc[5]; d.ellipse((x + 900 * k - rr, y - rr, x + 900 * k + rr, y + rr), outline=(255, 0, 255))
    im.crop((100, 280, 1700, 900)).save(out)

old = load("../weapons_trial/glb/greataxe.glb"); report("first greataxe", *old); draw(*old, "work/carry_old.png")
g = glob.glob("glb/greataxe2.glb")
if g: w, tri = load(g[0])
else:
    m, tri = load(glob.glob("../meshy_text/G3_twin_howler_greataxe/mesh2_tex2/*.glb")[0])
    w = np.stack([m[:, 2], m[:, 1], -m[:, 0]], 1); w *= 1.65 / np.ptp(w[:, 1]); w[:, 1] -= w[:, 1].min() + .45
report("new greataxe", w, tri); draw(w, tri, "work/carry_new.png")
np.savez("work/carry_pose.npz", R=R, t=t, er=er, el=el, yr=yr)
