"""Blender (headless): the Moon Jelly's staff, made anew: a clear bell with canals and the four horseshoes of its kind, lappets and fine tentacles at its hem; it hangs from a bronze crook over a staff of
driftwood; frilled arms and glowing threads swing under it. Size, hanging points and grip as before. -> jelly_n/shape/glb/staff.glb"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wild import *  # noqa
from swing import hung, done_
import soft, json
begin_(); hung("jelly_n", "staff"); S.p = NS(S1=p.GOLD, S2=p.HAFT, S3=p.HIDE)
pole(-.615, .500, .0138, p.HAFT, 78); wound(-.105, .105, .0160, 1.0, p.HIDE, p.BRONZE, .0165, .0018, 0, 14); [collar([(.0145, zc - .0085), (.0195, zc - .0072), (.0218, zc), (.0195, zc + .0072), (.0145, zc + .0085)], seg=18) for zc in (-.110, .110)]
collar([(0, -.7195), (.0090, -.7170), (.0128, -.7090), (.0118, -.7000), (.0090, -.6960), (.0165, -.6920), (.0205, -.6800), (.0212, -.6640), (.0185, -.6540), (.0170, -.6500), (.0192, -.6440), (.0192, -.6180), (.0212, -.6140), (.0212, -.6080), (.0145, -.6020)], place=p.BRONZE, seg=18)
for zc in (-.36, .175): collar([(.0145, zc - .0130), (.0185, zc - .0115), (.0185, zc - .0070), (.0222, zc - .0045), (.0234, zc), (.0222, zc + .0045), (.0185, zc + .0070), (.0185, zc + .0115), (.0145, zc + .0130)], place=p.BRONZE, seg=18)
collar([(.0145, .4400), (.0195, .4415), (.0215, .4470), (.0195, .4525), (.0180, .4560), (.0180, .4680), (.0215, .4720), (.0240, .4800), (.0225, .4880), (.0170, .4950), (.0120, .4970)], place=p.BRONZE, seg=20)
# ---- the crook: a branch of bronze, ridged, its end curled in
q = np.linspace(0, 1, 41); th = -.35 + 3.70 * q; R_ = .205; C = np.stack([-R_ + .100 + R_ * np.cos(th), 0 * q, .720 + R_ * 1.12 * np.sin(th)], -1); C = np.concatenate([[[0, 0, .485], [.010, 0, .530], [.055, 0, .590]], C]); C = curve(C, 60); q = np.linspace(0, 1, 60); r = ip(q, [0, .5, 1], [.0150, .0122, .0062]) * (1 + .10 * np.abs(np.sin(q * np.pi * 15)) ** .5); T = unit(np.gradient(C, axis=0)); sweep(C, Y_, np.cross(T, Y_), [(math.cos(a), math.sin(a)) for a in np.linspace(0, TAU, 10)[:-1]], r, r, p.BRONZE, "crook", hard=False)
e = C[-1]; m = np.linspace(0, 1, 30); L = e + np.stack([.034 * (1 - (1 - .62 * m) * np.cos(m * 9.5)), 0 * m, -.034 * np.sin(m * 9.5) * (1 - .62 * m)], -1); T = unit(np.gradient(L, axis=0)); sweep(L, Y_, np.cross(T, Y_), [(math.cos(a), math.sin(a)) for a in np.linspace(0, TAU, 9)[:-1]], .0062 * (1 - .45 * m), .0062 * (1 - .45 * m), p.BRONZE, "curl", hard=False); orb(L[-1], .0075, p.LIGHT, Y_, 12, 7)
i0 = [int(np.argmin(np.abs(q - v))) for v in (.12, .30)]
for i in i0: t = unit(C[i + 1] - C[i - 1]); a = np.linspace(0, TAU * 4, 57); o = np.cross(t, Y_); rope(C[i] + t * ((a / TAU - 2) * .0044)[:, None] + (Y_ * np.cos(a)[:, None] + o * np.sin(a)[:, None]) * (r[i] * 1.12 + .0020), .0022, 6, p.ROPE)
top = np.array([-.105, 0, .720 + R_ * 1.12]); it_ = int(np.argmin(np.abs(C[:, 0] + .105) + (C[:, 2] < .8))); a = np.linspace(0, TAU * 3, 43); rope(C[it_] + X_ * ((a / TAU - 1.5) * .0046)[:, None] + np.stack([0 * a, np.cos(a), np.sin(a)], -1) * (r[it_] * 1.12 + .0020), .0022, 6, p.ROPE)
c = top - Z_ * .175; rope(np.array([top - Z_ * .010, top - Z_ * .020, top - Z_ * .036]), .0024, 6, p.ROPE); collar([(.0040, .160), (.0075, .158), (.0085, .152), (.0070, .147), (.0120, .143), (.0185, .137), (.0235, .131), (.0225, .127)][::-1], c, 1, 18, p.BRONZE)
# ---- the bell
nc, nr, lob = 97, 24, 16; a = np.linspace(0, TAU, nc); k = np.linspace(.07, 1, nr)[:, None]; an = k * np.pi / 2 * 1.16; f = np.cos(a * lob)[None]; r = .148 * (np.sin(np.clip(an, 0, np.pi / 2)) - np.where(an > np.pi / 2, .10 * (an - np.pi / 2) / .25, 0)) * (1 + .05 * np.clip((k - .8) / .2, 0, 1) + .020 * f * np.clip((k - .35) / .65, 0, 1) + .015 * np.sin(a[None] * 3 + 1) * k); h = .128 * np.cos(an) - .0125 * (np.abs(np.cos(a * lob / 2))[None] ** .7 - .5) * np.clip((k - .86) / .14, 0, 1) ** 1.3 * 1.6
G = c + np.stack([r * np.cos(a)[None], r * np.sin(a)[None], h], -1); nn = unit(np.stack([np.sin(an) * np.cos(a)[None], np.sin(an) * np.sin(a)[None], np.cos(an) + 0 * a[None]], -1)); face(G, uvs(p.GLASS, .02 + .96 * a[None] / TAU, .02 + .96 * k), nn, "bell"); I = G - nn * .0042; I[-1] = G[-1] * [1, 1, 1] - nn[-1] * .0012; face(I, uvs(p.PANE, .02 + .96 * a[None] / TAU, .02 + .96 * k), -nn, "under")
for i in range(32): A = TAU * (i + .5) / 32; b = np.array([G[-1][:, j][int(round(A / TAU * (nc - 1)))] for j in range(3)]); d = np.array([math.cos(A), math.sin(A), 0]); L = .034 + .030 * abs(math.sin(i * 2.4)); s = np.cross(Z_, d); thread(np.array([b + Z_ * .004 - d * .001, b - Z_ * L * .3 + d * .003, b - Z_ * L * .65 + s * .004 * math.sin(i), b - Z_ * L - d * .003 + s * .006 * math.sin(i * 1.7)]), .0012, p.LIGHT, 7)
# ---- a tentacle winds down the wood
m = np.linspace(0, 1, 56); g = m * TAU * 2.6; L = np.stack([.0170 * np.cos(g), .0170 * np.sin(g), .436 - .245 * m], -1); T = unit(np.gradient(L, axis=0)); o = np.stack([np.cos(g), np.sin(g), 0 * g], -1); s = np.cross(T, o); w = .0085 * ip(m, [0, .1, .7, 1], [.7, 1, .6, .06]); x = np.linspace(-1, 1, 5); Q = L[:, None] + s[:, None] * (w[:, None] * x)[..., None] + o[:, None] * (.0018 + .0024 * (1 - x ** 2)[None] * ip(m, [0, .8, 1], [1, .7, .2])[:, None] + .0016 * (np.sin(m * 70)[:, None] * x * np.abs(x)))[..., None]; face(Q, uvs(p.WING, (.5 + .47 * x)[None], .02 + .96 * m[:, None]), o[:, None] + 0 * Q, "tentacle")
# ---- what swings: six bundles from the hem, three frilled arms from the middle
for i, ch_ in enumerate(json.load(open(os.path.join(SETS, "moonjelly_f", "work", "staff_chains.json")))):
    P0, P1 = np.array(ch_["points"][0]), np.array(ch_["points"][-1])
    def bundle(P, i=i):
        d = unit(P[-1] - P[0]); o = unit((P[0] - c) * [1, 1, 0]); s = unit(np.cross(d, o)); L = np.linalg.norm(P[-1] - P[0]); f = lambda t, a1, b1: P[0] + d * (L * t) + s * (a1 * math.sin(t * 5.5 + i)) * t + o * (b1 * math.sin(t * 4.4 + i * 1.3)) * t
        if i < 6: frill(np.array([f(t, .020, .012) for t in np.linspace(-.04, 1, 9)]), o + s * .4 * (-1) ** i, .0125, p.WING, i, 27, .55); [thread(np.array([f(t, .026, .020) + s * (.012 + .020 * t) * x + o * .006 * x for t in np.linspace(-.02, 1.0 - .12 * (x > 0), 7)]), .0016, p.LIGHT, 15, .0032) for x in (1, -1)]
        else: [frill(np.array([f(t, .016, .014) for t in np.linspace(-.10, .98 - .10 * j, 9)]), o * math.cos(j * 1.6) + s * math.sin(j * 1.6), .0215 - .003 * j, p.WING, i + 3 * j, 33, .70, 5, 13.) for j in (0, 1)]
    soft.swing(P0, unit(P1 - P0), np.linalg.norm(P1 - P0), len(ch_["points"]), bundle, ch_["feel"], ch_["joint"])
done_("jelly_n", "staff")
