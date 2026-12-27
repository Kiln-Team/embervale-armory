"""Blender (headless): the Kintsugi Saint: white porcelain once broken and mended with gold; roses grow through the breaks:
make.py -- helm|chest|hands|feet|legs|shield|mace. -> glb/, work/"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from kit3 import *  # noqa
import kit3 as k3, soft
from soft import soft_panel
which = sys.argv[-1]; p = begin(ME, which)


def rose(c, n, r, seed=0, leaves=2, turns=((3, .28, .95), (4, .62, .62), (5, 1.0, .22))):
    """a rose looking along n: petals in turns, each (count, how far out, how upright), leaves under it"""
    n = unit(np.asarray(n, float)); c = np.asarray(c, float); s = unit(np.cross(n, Z_ if abs(n[2]) < .9 else X_)); u = np.cross(s, n); rng = np.random.default_rng(seed); pearl(c + n * r * .30, r * .24, p.S2, 8, n)
    for j, (m, out, up_) in enumerate(turns):
        for i in range(m):
            a = TAU * (i + .5 * (j % 2)) / m + .5 * j + rng.uniform(-.1, .1); d = u * math.cos(a) + s * math.sin(a); t = -u * math.sin(a) + s * math.cos(a); x = np.linspace(-1, 1, 7); q = np.linspace(0, 1, 6); G = np.zeros((6, 7, 3)); w = r * (.42 + .42 * out) * np.interp(q, [0, .35, .75, 1], [.45, .95, 1, .70])
            for k in range(6): h = r * (up_ * 1.0 * q[k] + .06 - (1 - up_) * .10 * q[k] ** 2); o = r * (out * .22 + out * .80 * q[k] ** (1.1) * (1.15 - up_ * .6) + .10 * q[k] ** 4); G[k] = c + n * (h - .10 * r * (x[:, None] ** 2) * q[k]) + d * (o - r * .26 * out * x[:, None] ** 2) + t * (w[k] * x)[:, None]
            N_ = np.cross(np.gradient(G, axis=1), np.gradient(G, axis=0)); N_ = unit(N_); N_ = N_ * np.sign((N_ * (n * .8 - d * .6)).sum(-1, keepdims=True) + 1e-9); slab(G, r * .035, p.S2, "petal", None, N_)
    for i in range(leaves): a = rng.uniform(0, TAU) + i * TAU / max(leaves, 1); d = u * math.cos(a) + s * math.sin(a); q = np.linspace(0, 1, 7)[:, None]; C = c + d * r * (.5 + 1.25 * q) + n * r * (.10 * np.sin(q * 3) - .25 * q ** 2); leafy(C, np.cross(d, n) * (r * .36 * np.sin(np.pi * np.clip(q * .9 + .08, 0, 1)) ** .8), n, p.S4, "leaf", cup=-.12, thick=.0022, cols=5)


def crack(P, r=.0030, place=None):
    """a gold seam that stands up a little from the porcelain, thick and thin as it was poured"""
    P = np.asarray(P, float); k = np.arange(len(P)); w = r * (1 + .28 * np.sin(k * 1.9) + .18 * np.sin(k * .7 + 1)); w[-1] *= .35; tube(P, w, place or p.S5, "seam", 6, 6)


def walk(a, b, f, n=13, j=.10, seed=0):
    """points of a jagged way from a to b in the two numbers of f; the way is bent in metres, whatever the two numbers mean"""
    a, b = np.array(a, float), np.array(b, float); rng = np.random.default_rng(seed); q = np.linspace(0, 1, n)[:, None]; d = b - a; m0 = (a + b) / 2; sc = np.array([np.linalg.norm(np.array(f(*(m0 + e))) - np.array(f(*(m0 - e)))) / .02 for e in (np.array([.01, 0]), np.array([0, .01]))]); D = d * sc; m = np.array([-D[1], D[0]]) / sc
    o = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, 6), [0, *(rng.choice([-1, 1]) * np.array([1, -.7, .9, -.8]) * rng.uniform(.5, 1, 4)), 0]) + rng.uniform(-.18, .18, n) * np.sin(np.pi * q[:, 0]); return np.array([f(*c) for c in a + d * q + m * (o * j * .9)[:, None]])


def jag(k, rows, amp, seed):
    """how far each of k breaks strays (radians) at each row from the hub to the rim"""
    rng = np.random.default_rng(seed); r_ = np.linspace(0, 1, rows); return [np.interp(r_, [0, .22, .42, .62, .82, 1], [0, *(rng.choice([-1, 1]) * np.array([.8, -.9, 1, -.6, .5]) * rng.uniform(.4, 1, 5))]) * amp * 1.0 + rng.uniform(-.12, .12, rows) * amp for _ in range(k)]


if which == "helm":
    dark_inside(p.S3, off=-.012); low = lambda a: 1.595 + .012 * np.cos(a * 2); skull(low, .012, p.M1, rows=24, cols=89)
    a = np.linspace(-.92, .92, 41); k = np.linspace(0, 1, 22)[:, None]; T_ = 1.895 - .050 * (np.abs(a) / .92) ** 1.8; B_ = 1.572 + .085 * (np.abs(a) / .92) ** 1.7; Zq = T_[None] + (B_ - T_)[None] * k; Af = np.broadcast_to(a, Zq.shape)       # a calm face: brow, nose, closed lids, a small mouth
    nose = np.exp(-(Af / .105) ** 2) * np.interp(Zq, [1.690, 1.705, 1.775, 1.800], [0, 1, .45, .10]) * .022; sock = -.007 * np.exp(-((np.abs(Af) - .36) / .20) ** 2 - ((Zq - 1.772) / .024) ** 2); chin = .010 * np.exp(-(Af / .26) ** 2 - ((Zq - 1.615) / .026) ** 2); cheek = .006 * np.exp(-((np.abs(Af) - .46) / .22) ** 2 - ((Zq - 1.710) / .035) ** 2); OFF = .022 + nose + sock + chin + cheek
    fo = lambda x, z, o=.0: head(np.asarray(x, float), np.asarray(z, float), .022 + o, .030); P = head(Af, Zq, OFF, .030); slab(P, .005, p.M1, "mask", None, hn(P)); tube(hoop(P), .0040, p.S1, "rim", 6, 8)
    for sd in (1, -1):                                              # the lids are closed; light comes out under the lashes
        q = np.linspace(-1, 1, 17); x = sd * (.36 + .185 * q); z = 1.766 - .0125 * (1 - q ** 2) + .002 * q; crack(fo(x, z, -.001), .0038); z2 = 1.808 + .0135 * (1 - (q * .95 + .15) ** 2); tube(fo(sd * (.36 + .22 * q), z2, .002), .0024 * np.interp(np.abs(q), [0, 1], [1.2, .3]), p.S1, "brow", 5, 7); [tube(np.stack([fo(sd * (.36 + .185 * t), 1.766 - .0125 * (1 - t * t), .001), fo(sd * (.375 + .215 * t), 1.752 - .0125 * (1 - t * t), .008)]), np.array([.0016, .0004]), p.S1, "lash", 4, 4) for t in np.linspace(-.7, .9, 6)]
    b_ = fo(0, 1.842, .003); lathe([(.0105, -.003), (.0100, .003), (.006, .0065), (0, .0075)], p.S5, b_, -Y_, 16); [lathe([(.0045, -.002), (.004, .002), (0, .0035)], p.S5, fo(0, 1.842 + dz, .003), -Y_, 10) for dz in (.020, -.020)]
    x = np.linspace(-.145, .145, 13); tube(fo(x, 1.655 + .0045 * (x / .145) ** 2 - .0018 * np.cos(x / .145 * 4), .006), .0036 * np.interp(np.abs(x), [0, .145], [1.3, .3]), p.S2, "mouth", 5, 7)
    crack(walk((.62, 1.862), (.16, 1.700), lambda x, z: fo(x, z, .001 if abs(x) > .2 else .008), 15, .10, 3)); crack(walk((.42, 1.785), (.80, 1.720), lambda x, z: fo(x, z, .002), 9, .1, 4), .0024); crack(walk((.27, 1.735), (.44, 1.600), lambda x, z: fo(x, z, .006), 11, .1, 5), .0026); crack(walk((-.58, 1.640), (-.30, 1.700), lambda x, z: fo(x, z, .006), 9, .1, 6), .0022)
    for i, (x0, z0, x1, z1) in enumerate(((1.1, 1.90, 1.9, 1.70), (1.5, 1.80, 1.25, 1.63), (-1.2, 1.86, -2.1, 1.75), (3.0, 1.93, 2.4, 1.66), (-2.6, 1.90, -2.9, 1.64))): crack(walk((x0, z0), (x1, z1), lambda x, z: head(np.array(x), np.array(z), .015), 13, .12, 10 + i))
    # behind the head a great plate in shards, held apart by gold; one shard is lost, there the roses are
    c = np.array([0, .150, 1.865]); R = .215; cuts = [-2.75, -1.95, -1.05, -.30, .42, 1.30, 2.05, 2.80]; rng = np.random.default_rng(5); hub = np.array([-.045, 0, .030]); J = jag(8, 11, .15, 7)
    for i, a0 in enumerate(cuts):
        a1 = cuts[(i + 1) % len(cuts)] + (TAU if i == len(cuts) - 1 else 0)
        if i == 4: continue                                         # the lost one (up and to the right)
        q = np.linspace(0, 1, 13); r_ = np.linspace(0, 1, 11)[:, None]; A0 = a0 + .016 + (a1 - a0 - .032) * q[None] + J[i][:, None] * (1 - q[None]) + J[(i + 1) % 8][:, None] * q[None]; d = np.stack([np.sin(A0), 0 * A0, np.cos(A0)], -1); out = 1 + rng.uniform(.0, .045); G = c + hub * 1.0 + (unit(np.array([math.sin((a0 + a1) / 2), 0, math.cos((a0 + a1) / 2)])) * .008) + (d * R * out - hub) * (.10 + .90 * r_)[..., None] + Y_ * -(.040 * (r_ ** 2.4))[..., None]; slab(G, .0065, p.M2, "shard", np.stack(np.broadcast_arrays(np.linspace(.02, .98, 13)[None], .98 - .96 * r_), -1), np.broadcast_to(-Y_, G.shape)); tube(G[-1], .0052, p.S1, "rim", 6, 8)
        for e in (0, -1): crack(G[:, e] - Y_ * .001, .0040)
    lathe([(.030, -.006), (.036, .004), (.022, .012), (0, .014)], p.S1, c + hub - Y_ * .006, -Y_, 16); q = np.linspace(0, 1, 7)[:, None]; lathe([(.030, -.006), (.036, .004), (.022, .012), (0, .014)], p.S1, c + hub + Y_ * .004, Y_, 16); [tube(head(np.array(math.pi - sd * .30), np.array(1.86), .004) * (1 - q) + (c + np.array([sd * .030, 0, 0])) * q, .0065, p.S1, "stay", 7, 8) for sd in (1, -1)]
    am = (.42 + 1.30) / 2; dm = np.array([math.sin(am), 0, math.cos(am)]); dt = np.array([math.cos(am), 0, -math.sin(am)])
    for i, (o, t, y, r) in enumerate(((.150, .010, -.030, .042), (.090, -.022, -.034, .032), (.205, -.034, -.036, .030), (.200, .052, -.030, .026), (.108, .036, -.024, .024))): rose(c + dm * o + dt * t + Y_ * y, (dm * .35 + dt * .2 * (t * 20) - Y_), r, 20 + i, 2)
    q = np.linspace(0, 1, 15); [tube(c + dm[None] * (.03 + L * q)[:, None] + dt[None] * (b * np.sin(q * 3 + b * 20))[:, None] - Y_ * (.010 + .012 * np.sin(q * 5))[:, None], .0030 * (1.2 - .8 * q), p.S4, "stem", 5, 6) for L, b in ((.23, .02), (.20, -.03), (.17, .05))]
    for i, (x, z, r) in enumerate(((.86, 1.868, .026), (1.06, 1.835, .020), (.70, 1.902, .018))): rose(head(np.array(x), np.array(z), .020), nr(np.array(x)) + Z_ * .25, r, 40 + i, 2)
    end(views=[("front", (0, -1, .05)), ("tq", (.85, -1, .15)), ("side", (-1, -.05, .05)), ("back", (.35, 1, .30))], target=(0, .05, 1.82), dist=2.8)
elif which == "chest":
    z = np.linspace(1.480, 1.100, 21); k = np.linspace(0, 1, 21)
    for m in (0, math.pi): plate(1.36 - .12 * np.sin(np.pi * k), z, .018 + .044 * np.sin(np.pi * np.clip(.10 + .80 * k, 0, 1)) ** 1.1, p.M2 if m == 0 else p.M1, mid=m, keel=0, drop=.014, cols=33)
    o_ = lambda z_: .024 + .044 * math.sin(math.pi * min(max(.10 + .80 * (1.480 - z_) / .38, 0), 1)) ** 1.1
    for m, ways in ((0, (((-.55, 1.455), (.20, 1.330)), ((.20, 1.330), (.95, 1.365)), ((.20, 1.330), (-.10, 1.215)), ((-.10, 1.215), (-.85, 1.190)), ((-.10, 1.215), (.30, 1.115)), ((-.32, 1.415), (-1.05, 1.330)))), (math.pi, (((-.5, 1.450), (.1, 1.300)), ((.1, 1.300), (.9, 1.240)), ((.1, 1.300), (-.4, 1.130))))):
        for i, (a, b) in enumerate(ways): crack(walk(a, b, lambda x, z_: on_body(m + x, z_, o_(z_)), 14, .09, 50 + i + int(m)), .0036)
    b = on_body(.20, 1.330, o_(1.330)); rose(b, unit(nr(np.array(.20)) + Z_ * .1), .040, 60, 3); rose(on_body(.40, 1.300, o_(1.300)), nr(np.array(.40)), .026, 61, 2); rose(on_body(.02, 1.372, o_(1.372)), nr(np.array(.02)) + Z_ * .2, .022, 62, 2)
    for sd in (1, -1):
        for z_ in (1.36, 1.25, 1.14): band(np.concatenate([skin(np.array([[x]]), np.array([z_]), .036, False)[0] for x in sd * np.linspace(1.08, 2.06, 9)]), nr(sd * np.linspace(1.08, 2.06, 9)), .010, p.S3); stud(on_body(sd * 1.10, z_, .048), nr(np.array(sd * 1.10)), .0066, p.S1, 8)
    # robes under it, porcelain plates over the hips like the petals of a cup
    # the robe is cloth, edge to edge, sewn fast as far down as the porcelain over it reaches (pin); under the cloak it is held close
    for m, hf in ((.80, .74), (-.80, .74), (2.42, .84), (-2.42, .84)): panel(m, hf, 1.075, .950, .004, p.S3, .004, .003, 9)
    soft_panel(0, .575, 1.075, .420, .027, p.S3, .058, .018, 5, pin=5, grow=0, cols=13)
    for m in (1.16, -1.16): soft_panel(m, .585, 1.075, .470, .027, p.S3, .058, .018, 5, pin=8, grow=0, cols=13)
    for m in (2.445, -2.445): soft_panel(m, .695, 1.075, .410, .027, p.S3, .058, .018, 5, pin=6, grow=0, cols=13, free=.12)
    for m, wd, z1, r in ((.62, .33, .845, p.M1), (-.62, .33, .845, p.M2), (1.42, .40, .790, p.M2), (-1.42, .40, .790, p.M1), (2.30, .38, .830, p.M1), (-2.30, .38, .830, p.M2)):
        P, N_ = panel(m, wd, 1.054, z1, .034, r, .050, 0, 3, cols=15, rows=11, hem=p.S1, edge=p.S1, point=.045, thick=.006); j0 = 4 if m > 0 else 10; crack(P[np.arange(1, 10), np.clip(j0 + np.array([0, 1, 1, 0, -1, -1, 0, 1, 2]) * (1 if m > 0 else -1), 0, 14)] + N_[np.arange(1, 10), 7] * .004, .0030); crack(P[np.array([4, 4, 5, 5]), np.array([7, 9, 11, 13])] + N_[4, [7, 9, 11, 13]] * .004, .0024)
    collar(1.480, 1.590, .018, p.M1, p.S1, .030)
    for sd in (1, -1):                                              # bowls for shoulders; the left one has lost a piece to the roses
        lames(sd, ((.180, .262, .098, .108, 1.65), (.100, .205, .110, .124, 1.80)), p.M1, rim=.0046); D1 = np.array(d1) * [sd, 1, 1]; x = np.linspace(-1.85, 1.85, 37); q = np.linspace(0, 1, 13)[:, None]; T_ = -.105 + .230 * q; R_ = .060 + .120 * np.sin(np.pi / 2 * q ** .75); gone = np.zeros((13, 37))
        if sd > 0: gone = np.clip(1 - np.hypot((x[None] - .25) / .62, (q - 1.02) / .55), 0, 1)
        T2 = T_ - gone * .150; G = np.array([[on_sh(sd, T2[i, j], x[j], .060 + .120 * math.sin(np.pi / 2 * np.clip((T2[i, j] + .105) / .230, 0, 1) ** .75)) for j in range(37)] for i in range(13)]); slab(G, .006, p.M2, "bowl", np.stack(np.broadcast_arrays(np.linspace(.02, .98, 37)[None], .98 - .96 * q), -1), np.array([[out_sh(sd, y) for y in x]] * 13)); tube(G[-1], .0052, p.S1 if sd < 0 else p.S5, "rim", 7, 7)
        lathe([(.040, -.014), (.050, -.004), (.040, .010), (.018, .020), (0, .022)], p.S1, on_sh(sd, -.100, 0, .060), unit(out_sh(sd, 0) - D1 * .6), 18)
        for i, (a, b) in enumerate((((-.095, -.6), (.115, -1.05)), ((-.090, .5), (.110, 1.25)), ((-.09, 0), (.115 if sd < 0 else -.01, -.10)), ((.02, -.80), (.03, -.15 if sd < 0 else -.45)))): crack(walk(a, b, lambda t, y: on_sh(sd, t, y, .064 + .120 * math.sin(np.pi / 2 * np.clip((t + .105) / .230, 0, 1) ** .75)), 13, .08, 70 + i), .0034)
        if sd > 0: [rose(on_sh(sd, t, y, r_), unit(out_sh(sd, y) + D1 * .45), r, 80 + i, 2) for i, (t, y, r_, r) in enumerate(((.050, .25, .138, .044), (.082, -.12, .150, .030), (.030, .62, .140, .028), (.098, .52, .150, .024), (.010, .02, .132, .022)))]
    P, n = belt(1.088, .044, .040, p.S3); tube(P + Z_ * .034 + n * .005, .0040, p.S1, "cord", 6, 6); tube(P - Z_ * .034 + n * .005, .0040, p.S1, "cord", 6, 6)
    for a_, L in ((-.32, .18), (-.44, .25)):                        # small bells at the belt
        b = on_body(a_, 1.060, .086); n_ = nr(np.array(a_))
        def bell_(P): e = P[-1]; q = unit(P[-1] - P[0]); tube(np.linspace(P[0], e, 13), .0026, p.S1, "cord", 5, 14); lathe([(0, .034), (.010, .033), (.017, .022), (.019, .008), (.029, -.004), (.026, -.004), (.014, .010)], p.S1, e + q * .030, -q, 14); pearl(e + q * .037, .0078, p.S5, 8)
        soft.swing(b, -Z_ + n_ * .15, L, 4, bell_)
    soft.save(S.arm); k3.BEFORE_SHOTS = soft.show; end(target=(0, .02, 1.08), dist=3.4)
elif which == "hands":
    at_ = lambda t, s, o: (lambda c, d: np.array(c + d * ((reach(c, d) or .05) + o)))(S.W + S.UP * t, S.OUT * math.cos(s) + S.SIDE * math.sin(s)); U = np.array(S.UP); O = np.array(S.OUT)
    wrap(arm_ax(.240, .030), S.OUT, S.SIDE, 0, 1.95, .013, p.M2, 14, 27, belly=.014, drop=.010); [crack(walk(a, b, lambda t, s: at_(t, s, .029), 11, .06, 90 + i), .0028) for i, (a, b) in enumerate((((.222, -.5), (.120, .15)), ((.120, .15), (.045, -.35)), ((.120, .15), (.150, 1.0))))]; rose(at_(.120, .15, .028), O, .022, 95, 2); hand_lames(4, p.M1, .024)
    h = on_hand(.030, 0, .010)
    if h: rose(h[0], h[1], .013, 96, 0)
    end()
elif which == "feet":
    sh = lambda z, s, o: (lambda c, d: np.array(c + d * ((reach(c, d) or .06) + o)))(Vector((-.153, .062, z)), S.Y * math.cos(s) + S.X * math.sin(s)); wrap(shin_ax(.400, .130), S.Y, S.X, math.pi, 1.45, .012, p.M1, 12, 21, belly=.006); wrap(shin_ax(.440, .120), S.Y, S.X, 0, 1.75, .017, p.M2, 14, 27, belly=.013, drop=.020)
    [crack(walk(a, b, lambda z, s: sh(z, s, .035), 11, .06, 100 + i), .0030) for i, (a, b) in enumerate((((.415, .5), (.300, -.10)), ((.300, -.10), (.165, .35)), ((.300, -.10), (.260, -1.0))))]; rose(sh(.300, -.10, .034), np.array(S.Y), .024, 105, 2)
    for i in range(4): y0, y1 = .010 - .044 * i, -.050 - .042 * i; wrap(foot_ax(y0, y1), S.Z, S.X, 0, (1.45, 1.5, 1.5, 1.4)[i], .005 + .002 * (3 - i), p.M1, 5, 17, belly=.002, rimr=.0030, thick=.004)
    end()
elif which == "legs":
    wrap(thigh_ax(.62, .06), S.F, S.S, .30, 1.30, .0065, p.M1, 13, 23, rimr=0, thick=.002)      # slim: nothing hard may stand out under the cloth skirt
    F, D_ = np.array(S.F), np.array(S.D); wrap(thigh_ax(-.02, -.17), S.F, S.S, .10, 1.15, .010, p.M1, 6, 19); r0 = knee(p.M2, keel=0); lathe([(.034, -.004), (.038, .002), (.030, .008), (0, .010)], p.S1, np.array(S.KNEE + S.F * (r0 + .006)), F, 18); rose(np.array(S.KNEE + S.F * (r0 + .012)), F, .020, 115, 0); end()
elif which == "shield":                                             # a great painted plate, broken and mended, one shard short
    CY, CZ = .150, .06; c = np.array([.075, CY, CZ]); R = .46; dish = lambda r_: .050 * np.cos(np.clip(r_, 0, 1) * np.pi / 2) ** .8 + .020 * np.clip((r_ - .80) / .2, 0, 1) ** 1.5; cuts = [-2.9, -2.2, -1.55, -.75, -.15, .55, 1.25, 1.85, 2.6]; hub = np.array([0, -.105, .070]); rng = np.random.default_rng(8); J = jag(9, 15, .17, 9)
    for i, a0 in enumerate(cuts):
        a1 = cuts[(i + 1) % 9] + (TAU if i == 8 else 0); q = np.linspace(0, 1, 15); r_ = np.linspace(.04, 1 if i != 5 else .55, 15)[:, None]; jr = lambda k: np.interp(r_[:, 0], np.linspace(.04, 1, 15), J[k]); A0 = a0 + .003 + (a1 - a0 - .006) * q[None] + jr(i)[:, None] * (1 - q[None]) + jr((i + 1) % 9)[:, None] * q[None]; d = np.stack([0 * A0, np.sin(A0), np.cos(A0)], -1); W = hub * (1 - r_)[..., None] + (d * R) * r_[..., None]; rr = np.linalg.norm(W, axis=-1) / R; G = c + W + X_ * dish(rr)[..., None]
        if i == 5: G[-1] += d[-1] * (.020 * np.sin(q * 11) + .012 * np.sin(q * 23))[:, None]
        U = np.stack(put(p.M1, .5 + .49 * W[..., 1] / R, .5 + .49 * W[..., 2] / R), -1); slab(G, .012, p.M1, "shard", None, np.broadcast_to(X_, G.shape)) if False else [face(G, U, np.broadcast_to(X_, G.shape), "shard"), face(G - X_ * .012, np.stack(put(p.S3, np.broadcast_to(np.linspace(.02, .98, 15)[None], r_.shape[:1] + (15,)), np.broadcast_to(np.linspace(.98, .02, 15)[:, None], (15, 15))), -1), np.broadcast_to(-X_, G.shape), "back")]
        jit = G[:, 0] + X_ * .002; crack(jit, .0056); tube(G[-1] - X_ * .006, .0125 if i != 5 else .0060, p.S1 if i != 5 else p.S5, "rim", 8, 7)
        if i in (1, 3, 7): m = 8; f = lambda u, v: c + (lambda w: w + X_ * (float(dish(np.linalg.norm(w) / R)) + .003))(hub * (1 - u) + np.array([0, math.sin(v), math.cos(v)]) * R * u); crack(walk((.55, a0), (.80, a1), f, 11, .12, 120 + i), .0055); crack(walk((.70, (a0 + a1) / 2), (.98, (a0 + a1) / 2 + .1), f, 7, .1, 130 + i), .0045)
    rose(c + hub + X_ * .052, X_, .034, 140, 2)
    am = .90; dm = np.array([0, math.sin(am), math.cos(am)]); dt = np.array([0, math.cos(am), -math.sin(am)])
    for i, (o, t, r) in enumerate(((.300, .000, .064), (.395, .060, .048), (.385, -.075, .050), (.300, .105, .038), (.290, -.100, .036), (.455, -.010, .036), (.225, .030, .034))): rose(c + dm * o + dt * t + X_ * (.030 + .008 * (i % 3)), X_ + dm * .25 + dt * t * 2, r, 150 + i, 3)
    q = np.linspace(0, 1, 19); [tube(c + dm * (.16 + L * q)[:, None] + dt * (b + .035 * np.sin(q * 5 + b * 30))[:, None] + X_ * (.012 + .010 * np.sin(q * 7))[:, None], .0050 * (1.2 - .8 * q), p.S4, "stem", 6, 6) for L, b in ((.34, .0), (.30, .07), (.29, -.08), (.25, .03))]
    shield_back(CY, CZ, .062); end(views=SHIELD_V, target=(.06, CY, CZ), dist=3.0)
else:                                                               # a temple bell on a staff: porcelain, mended; it rings when it lands
    grip(-.115, .110, .0175, p.S3, flat=1.05, turns=12); lathe([(.0150, -.112), (.024, -.124), (.024, -.140), (.014, -.150), (0, -.152)], p.S1); shaft(.095, .470, .0150, p.S4, 0, .0010, 1.2); [lathe([(.0160, z), (.024, z + .008), (.0160, z + .016)], p.S1, seg=16) for z in (.112, .240, .368)]
    b = np.array([0, 0, .585]); prof = [(.096, -.110), (.100, -.100), (.094, -.082), (.084, -.050), (.078, 0), (.074, .045), (.062, .078), (.040, .098), (.016, .106), (0, .108)]; lathe(prof, p.M1, b, (0, 0, 1), 40); lathe([(.090, -.108), (.072, -.050), (.060, .030), (0, .060)][::-1], p.S3, b, (0, 0, 1), 24); lathe([(.097, -.118), (.106, -.110), (.103, -.098), (.094, -.094)], p.S5, b, (0, 0, 1), 40); lathe([(.0835, .010), (.088, .017), (.0815, .024)], p.S1, b, (0, 0, 1), 36); rp = lambda z: np.interp(z, [q[1] for q in prof], [q[0] for q in prof])
    f = lambda t, z: b + np.array([math.cos(t), math.sin(t), 0]) * (rp(z) + .0012) + Z_ * z; [crack(walk(a, e, f, 12, .10, 160 + i), .0036) for i, (a, e) in enumerate((((.3, -.092), (-.25, .070)), ((.05, -.02), (.9, .050)), ((3.4, -.092), (2.9, .070)), ((3.1, -.01), (3.9, .055)), ((1.8, -.092), (1.5, .030)), ((4.9, -.09), (5.2, .07))))]
    lathe([(.030, .100), (.034, .112), (.022, .124), (.012, .132)], p.S1, b, (0, 0, 1), 20); a = np.linspace(0, TAU, 25); tube(b + Z_ * .160 + np.stack([0 * a, .026 * np.cos(a), .030 * np.sin(a)], -1), .0060, p.S1, "ring", 7, 6); pearl(b - Z_ * .118, .026, p.S1, 16)
    for i, (t, z, r) in enumerate(((-.05, .020, .030), (.42, .036, .021), (-.42, -.004, .019), (3.1, .015, .030), (3.6, .034, .020))): d = np.array([math.cos(t), math.sin(t), 0]); rose(f(t, z), d + Z_ * .1, r, 170 + i, 2)
    end(views=EDGE_V, target=(0, 0, .26), dist=2.5)
