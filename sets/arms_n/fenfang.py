"""Blender (headless): the Fen Stalker's knife, made anew and still light (a pair of them is worn): a blade of watered steel ground on its belly, light in its channel, a pike's fin along the back with
skin between the spines, a grip of eel skin, a twisted ring. Size, curve and grip as before. -> fenfang_n/shape/glb/knife.glb"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wild import *  # noqa
begin_(); S.p = NS(S1=p.GOLD, S2=p.TUSK, S3=p.HIDE)
n = 26; k = np.linspace(0, 1, n); z = .082 + .332 * k; ed = ip(z, [.082, .114, .174, .214, .254, .294, .314, .334, .354, .374, .394, .414], [-.030, -.035, -.038, -.0365, -.031, -.0225, -.0145, -.0035, .009, .0235, .0420, .0700]); bk = ip(z, [.082, .114, .154, .214, .254, .294, .334, .374, .414], [.004, .005, .0065, .012, .019, .0275, .0385, .0525, .0706]); ed = ed + .010 * np.clip(1 - np.abs(k - .02) / .06, 0, 1)
E, B = np.stack([0 * k, ed, z], -1), np.stack([0 * k, bk, z], -1); tp = ip(k, [0, .6, .9, 1], [1.05, 1, .7, .06]); blade(E, B, tp, ip(k, [0, .5, 1], [.30, .34, .5]), .64, sm(k, .04, .09) * (1 - sm(k, .68, .73)), 4, .0062, .040)
at = lambda q, a: np.array([np.interp(q, k, (E + (B - E) * a)[:, i]) for i in range(3)]); qs = np.linspace(.12, .80, 8); L = .021 * np.array([.55, .85, 1, 1.05, 1, .9, .75, .5]); R = []
for q, l in zip(qs, L): b = at(q, .97); t = unit(at(q + .02, 1) - at(q - .02, 1)); o = np.array([0, t[2], -t[1]]); m = np.linspace(0, 1, 5)[:, None]; R.append(b + o * l * m + t * (l * .95) * m ** 1.5)
for i in range(7):
    u = np.linspace(0, 1, 4); G = np.stack([R[i] + (R[i + 1] - R[i]) * v for v in u]); cut = 1 - .34 * np.sin(np.pi * u); G = np.stack([np.stack([np.interp(np.linspace(0, 1, 4) * c_, np.linspace(0, 1, 5), G[j][:, a]) for a in range(3)], -1) for j, c_ in enumerate(cut)])
    for x in (1, -1): face(G + X_ * x * .0006, uvs(p.WING, ((i + u) / 7 * .94 + .03)[:, None], np.linspace(.02, .98, 4)[None]), X_ * x + 0 * G, "fin")
for r_ in R: T = unit(np.gradient(r_, axis=0)); w = np.array([.0028, .0024, .0018, .0011, .0003]); sweep(r_, X_, np.cross(T, X_), [(1, 0), (0, 1), (-1, 0), (0, -1)], w, w, p.TUSK, "spine", hard=False)
sway = lambda z_: .0035 * np.sin((z_ + .02) * 38); m = np.linspace(-.068, .060, 25); tw = 1 + .055 * np.abs(np.sin((m + .068) * np.pi / .0128)) ** .6; a = np.linspace(0, TAU, 13); G = np.stack([.0126 * tw[:, None] * np.cos(a), .0170 * tw[:, None] * np.sin(a) + sway(m)[:, None], m[:, None] + .0035 * np.sin(a)], -1); face(G, uvs(p.HIDE, .02 + .96 * a[None] / TAU, .02 + .96 * np.linspace(0, 1, 25)[:, None]), G * [1, 1, 0], "grip")
collar([(.0125, .0560), (.0170, .0575), (.0190, .0620), (.0165, .0660), (.0165, .0700), (.0205, .0735), (.0205, .0800), (.0170, .0840), (.0050, .0860)], (0, -.004, 0), 1.38, 14, p.GOLD); collar([(.0120, -.0740), (.0155, -.0725), (.0165, -.0690), (.0150, -.0650), (.0125, -.0640)], (0, float(sway(-.069)), 0), 1.28, 12, p.GOLD)
a = np.linspace(0, TAU, 27); C = np.stack([0 * a, .003 + .0212 * np.cos(a), -.0885 + .0175 * np.sin(a)], -1); T = np.roll(C[:-1], -1, 0) - np.roll(C[:-1], 1, 0); T = unit(np.concatenate([T, T[:1]])); o = np.cross(T, X_); tw = a * 4; r = .0046; e = X_ * np.cos(tw)[:, None] + o * np.sin(tw)[:, None]; sweep(C, e, np.cross(T, e), [(1, 1), (-1, 1), (-1, -1), (1, -1)], np.full(27, r * .82), np.full(27, r * .82), p.GOLD, "ring", caps=False)
for x in (1, -1): lathe([(.0050, 0), (.0038, .0022), (0, .0032)], p.LIGHT, (x * .0200, -.004, .0765), (x, 0, 0), 9, "eye")
save(os.path.join(SETS, "fenfang_n", "shape"), "knife")
