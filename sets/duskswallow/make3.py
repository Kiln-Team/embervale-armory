"""Blender (headless): the Dusk Swallow's helm with a bigger face. make3.py -- helm      -> $GEAR_WORK/duskswallow/mesh3/src (or OUT3)
make2.py's text with another mask, beak, eyes and brows; the head itself, its feathers, crest and tail feathers stay. FACE=<json> changes single numbers for a trial."""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); import gear_paths  # noqa: E402
import json, os
FACE_ = dict(top=1.806, low=1.675, rise=.156, bow=2.0, eye=(1.7560, .036, .0112), brow=(1.762, 1.794, 1.829, 1.850), bw=.0420, btop=1.780, gape=1.714, jaw=.029, tip=1.680, out=-.217, hook=.020, lore=((.30, .52, .84, 1.24), (1.727, 1.733, 1.760, 1.802)), HF=(.0440, .0580, .0850, .1060, .1230, .1320, .1290))
FACE_.update(json.loads(os.environ.get("FACE") or "{}")); ME = os.path.dirname(os.path.abspath(__file__)); OUT3 = os.environ.get("OUT3", (gear_paths.WORK + "/duskswallow/mesh3/src")); T3 = open(os.path.join(ME, "make2.py"), encoding="utf8").read()
cut_ = lambda a, b: T3[T3.index(a):T3.index(b)]
for old, new in (('OUT = (gear_paths.WORK + "/duskswallow/mesh2/src")', "OUT = OUT3"), ("HF = [.0440, .0560, .0800, .0990, .1185, .1310, .1290]", 'HF = list(FACE_["HF"])'),
    ("up, dn = 1.803 + .032 * np.abs(x) ** 1.2, 1.727 + .105 * np.abs(x) ** 1.5;", 'up, dn = FACE_["top"] + (1.835 - FACE_["top"]) * np.abs(x) ** 1.2, FACE_["low"] + FACE_["rise"] * np.abs(x) ** FACE_["bow"];'),
    ("(z < 1.795 + .032 * np.abs(a / 1.5) ** 1.2) & (z > 1.735 + .105 * np.abs(a / 1.5) ** 1.5)", '(z < FACE_["top"] - .008 + (1.835 - FACE_["top"]) * np.abs(a / 1.5) ** 1.2) & (z > FACE_["low"] + .008 + FACE_["rise"] * np.abs(a / 1.5) ** FACE_["bow"])'),
    ("C[j, 1] < -.050 and 1.79 < C[j, 2] < 1.874", "C[j, 1] < -.050 and abs(C[j, 0]) < .066 and 1.79 < C[j, 2] < 1.874"),      # the temples behind the mask were bare
    # feathers may begin under the mask as long as their ends come out; a turned edge closes the mask against the head, and a slim blade runs from the corner of the beak under the eye
    ("masked(C[j] + unit(D[j]) * w[j] * .5): continue", "masked(C[j]) and masked(C[j] + unit(D[j]) * min(step[j] * 1.6, .034)): continue"),
    ("    masked = lambda P:", """    e_ = hoop(M); b_ = hoop(bird_(x * 1.50, up - (up - dn) * k, -.004)); G = np.stack([e_, (e_ + b_) / 2, b_]); face(G, sq(3, G.shape[1], p.S2), np.broadcast_to(unit(e_ - e_.mean(0)), G.shape), "edge")
    for sd in (1, -1): C, N_ = along_head([sd * c for c in FACE_["lore"][0]], FACE_["lore"][1], [.0150, .0150, .0140, .0125], 19); quill(C, N_, .0085, p.M1, ([0, .14, .45, .8, 1], [.45, .90, 1, .60, 0.]), thick=.0060, border=0, crown=.0030, shaft=0.)
    masked = lambda P:"""),
    (cut_("    s = L01(0, 1, 17); q = L01(-1, 1, 17); W = .0330", "    A_ = half(top, p.BEAK)"), '''    # its root lies in the mask from between the eyes down to the cheeks, its ridge comes down in one bow to the tip before the mouth
    s = L01(0, 1, 21); q = L01(-1, 1, 21); W = FACE_["bw"] * (1 - s) ** .80 * (1 - .10 * np.sin(s * pi)) + .0004; mid = FACE_["gape"] - (FACE_["gape"] - FACE_["tip"] - FACE_["hook"]) * s ** 1.3 - FACE_["hook"] * s ** 6; top = FACE_["btop"] - (FACE_["btop"] - FACE_["tip"] - .0012) * (.62 * s ** 1.45 + .38 * s ** 5)
    def half(hi, place):
        b = q * pi / 2; si, co = np.sign(b) * np.abs(np.sin(b)) ** .9, np.abs(np.cos(b)) ** .85; H = (hi - mid)[:, None] * (.60 * co + .40 * np.clip(1 - np.abs(q) * 1.6, 0, 1) ** 1.2); X = W[:, None] * si; Z = mid[:, None] + H; rx, rf, _ = radii(Z[:1]); y0 = -rf * np.sqrt(np.clip(1 - (X[:1] / rx) ** 2, 0, 1)) + .006; P = np.stack([X, y0 + (FACE_["out"] - y0) * s[:, None], Z], -1); face(P, np.stack(put(place, *np.broadcast_arrays((.5 + .47 * q)[None], (.98 - .96 * s)[:, None])), -1), np.stack([si * W[:, None], 0 * H - .001, H], -1) + 1e-6, "beak"); return P
'''),
    ("half(mid - .021 * (1 - s) ** .7 - .0004, p.BEAK)", 'half(mid - FACE_["jaw"] * (1 - s) ** .7 - .0004, p.BEAK)'),
    ("np.array([sd * .0125, -.1400, 1.7715]), (sd * .7, -.35, .8), 10)", 'A_[4, 10 + sd * 4] * [1, 1, 1], (sd * .75, -.30, .75), 10)'),
    ("z = 1.7740 + .030 * t;", 'z = FACE_["eye"][0] + FACE_["eye"][1] * t;'), ("z + e * .0076 * np.sin", 'z + e * FACE_["eye"][2] * np.sin'), ("[1.766, 1.796, 1.826, 1.846], [.0175", 'list(FACE_["brow"]), [.0175')):
    assert T3.count(old) == 1, (T3.count(old), old[:70]); T3 = T3.replace(old, new)
__file__ = os.path.join(ME, "make2.py"); exec(compile(T3, __file__, "exec"))
