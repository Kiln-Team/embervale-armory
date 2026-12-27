"""Blender (headless): the Flameguard's eight weapons, forged anew. weapons.py -- <name>  -> shape/glb/<name>.glb (then fine/mesh.py, smith.py; run.sh does all of it)"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from w2 import *  # noqa
W = sys.argv[-1]; p = P_


def section(ab=.24, tb=.0082, fl=.0036, f0=.665, f1=.80, rib=1.0):
    """a forged blade: micro bevel, ground bevel, a flat, a raised shoulder, the fuller, a second shoulder, the chamfered back. fl: half the thickness left in the fuller"""
    t = tb / .0082; r = 1 + .28 * rib; return [[(0, .0003, .0003), (.045, .0011 * t, .0011 * t), (ab, .0052 * t, .0052 * t)], [(ab, .0052 * t, .0052 * t), (ab + .012, .0058 * t, .0058 * t), (.42, .0060 * t, .0062 * t), (f0 - .035, .0064 * t, .0068 * t)], [(f0 - .035, .0064 * t, .0068 * t), (f0 - .010, .0064 * r * t, .0070 * t)],
            [(f0 - .010, .0064 * r * t, .0070 * t), (f0 + .012, fl * 1.25, .0072 * t), ((f0 + f1) / 2, fl, .0074 * t), (f1 - .012, fl * 1.25, .0076 * t), (f1 + .010, .0066 * r * t, .0078 * t)], [(f1 + .010, .0066 * r * t, .0078 * t), (.90, .0084 * t, .0082 * t), (.965, .0082 * t, .0080 * t)], [(.965, .0082 * t, .0080 * t), (1, .0056 * t, .0056 * t)]]


def chips(k, seed, a=.12, b=.96, n=9, deep=.0028):
    """nicks along an edge: a few deep ones, many shallow"""
    q = np.random.default_rng(seed); return [(x, x + w, d) for x, w, d in zip(q.uniform(a, b, n), q.uniform(.004, .016, n), deep * q.uniform(.15, 1, n) ** 1.8)]


def wavy(P, O, amount, seed, turns=5):
    """the outline a hammer leaves: not quite straight"""
    q = np.random.default_rng(seed); w = smoothed(q.normal(size=(len(P), 1)), turns); return P + O * (w / w.std() * amount * np.clip(np.linspace(0, 1, len(P)) * 12, 0, 1)[:, None])


def lay_blade(E, B, sec, place, tp, fade, E2, B2, rows=5):
    """forge() with a back that has room of its own in the picture"""
    forge(E, B, sec, place, tp, fade, back=False, E2=E2, B2=B2); t = sec[-1][-1][2] * tp; x = np.linspace(-1, 1, rows); k = np.r_[0, np.cumsum(np.linalg.norm(np.diff(B2, axis=0), axis=1))]; k /= k[-1]; o = unit(B2 - E2); P = grid_(np.stack([B2 + X_ * (t * y)[:, None] + o * (t * .10 * (1 - y * y))[:, None] for y in x])); face(P, uvs(p.IRON, np.linspace(.3, .7, rows)[:, None], (.02 + .96 * k)[None]), np.broadcast_to(o, P.shape), "back")


def falchion():
    n = 170; yz = lambda A: np.stack([0 * A[:, 0], -A[:, 1], A[:, 0]], -1)
    E = yz(curve([(.030, .034), (.12, .0355), (.30, .0455), (.50, .061), (.68, .081), (.82, .098), (.90, .1025), (.955, .093), (1.0, .066), (1.032, .026), (1.05, -.020)], n, 2)); B = yz(curve([(.030, -.031), (.30, -.0305), (.60, -.031), (.78, -.033), (.835, -.0385), (.850, -.0375), (.885, -.0245), (.93, -.0165), (.985, -.0155), (1.028, -.0185), (1.05, -.0245)], n, 0)); E[-1], B[-1] = (0, .021, 1.0495), (0, .0235, 1.05)
    s = np.linspace(0, 1, n); O = unit(E - B); O[-3:] = O[-4]; E2 = outline(wavy(E, O, .0004, 1), B, s, notches=chips(s, 5, .15, .93, 13, .0034) + [(.402, .420, .0052), (.655, .668, .0042), (.742, .764, .0046)], back=False); B2 = outline(E, wavy(B, -O, .0005, 2), s, notches=[(.31, .325, .0012), (.52, .53, .0010), (.60, .618, .0016)]); B2[-3:], E2[-3:] = B[-3:], E[-3:]
    tp = ip(s, [0, .15, .55, .80, .95, 1], [1.02, .98, .80, .66, .42, .12]); fade = sm(s, .085, .125) * (1 - sm(s, .60, .68)); lay_blade(E, B, section(), p.BLADE, tp, fade, E2, B2)
    # the tongue of the guard over the blade's root, the mark on it
    for x in (1, -1):
        z = np.linspace(.030, .112, 18); far = .112 - z; w = .0235 * np.clip(far / .040, 0, 1) ** .62 + .0008; sweep(np.stack([0 * z + x * .0095, 0 * z + .001, z], -1), Y_ * x, X_ * x, cham(.16, .8), w, .0032, p.IRON, "tongue"); flame((x * .0124, .001, .036), Y_ * x, Z_, .062, p.BRONZE, .0032, X_ * x, .80); 
    # the guard: one bar bent to an S, its ends beaten broad and rolled
    G = curve([(-.113, .079), (-.113, .060), (-.100, .036), (-.072, .022), (-.036, .0185), (0, .018), (.036, .0175), (.066, .013), (.090, -.003), (.101, -.026), (.099, -.043)], 60, 1); C = np.stack([0 * G[:, 0], G[:, 0], G[:, 1]], -1); T = unit(np.gradient(C, axis=0)); e = np.cross(X_, T); k = np.linspace(-1, 1, 60); ends = np.exp(-((np.abs(k) - .93) / .10) ** 2)
    sweep(C, X_, e, cham(.42), .0165 - .0070 * np.abs(k) + .0030 * ends, .0118 - .0058 * np.abs(k) + .0028 * ends, p.IRON, "guard")
    for i, sg in ((0, -1), (-1, 1)): turned_([(.0100, -.004), (.0128, .000), (.0135, .0045), (.0112, .0085), (.0060, .0110), (0, .0114)], p.BRONZE, C[i], T[i] * sg, 1, 20, up=X_)
    for x in (.50, -.50): i = int((x + 1) / 2 * 59); turned_([(.0090, -.0068), (.0150, -.0058), (.0162, 0), (.0150, .0058), (.0090, .0068)], p.BRONZE, C[i], T[i], .80, 22, up=e[i])
    turned_([(.0150, -.0060), (.0205, -.0045), (.0225, .0010), (.0225, .0300), (.0205, .0355), (.0130, .0370)], p.IRON, flat=1.62, seg=28); [turned_([(.0215, z - .0030), (.0236, z - .0018), (.0236, z + .0018), (.0215, z + .0030)], p.BRONZE, flat=1.62, seg=28) for z in (.0045, .0268)]
    leather(-.134, -.012, .0160 , 1.24, .0165, .0022, p.BRONZE)
    for z, sg in ((-.0085, 1), (-.1365, -1)): turned_([(.0155, -.0045), (.0196, -.0036), (.0206, 0), (.0196, .0036), (.0155, .0045)], p.BRONZE, (0, 0, z), flat=1.22, seg=26)
    turned_([(.0150, -.1390), (.0190, -.1395), (.0190, -.1440), (.0185, -.148), (.0215, -.1505), (.0282, -.1640), (.0290, -.1700), (.0262, -.1775), (.0165, -.1845)][::-1], p.IRON, flat=1.16, seg=8, faces=True, twist=np.pi / 8); turned_([(0, -.1900), (.0072, -.1894), (.0100, -.1865), (.0112, -.1830)], p.BRONZE, flat=1.1, seg=16)
    for x in (1, -1): rivet((x * .0252, 0, -.1655), (x, 0, -.10), .0052, p.BRONZE)


def head_star(zc, R, r, L, low=True, k=1.0):
    """the ember in its cage: six bent bars, a belt, rivets and spikes on every crossing; k: how heavy the iron is"""
    c = np.array([0, 0, zc]); ember(c, r, p.EMBER); sp = p.STEEL
    for i in range(6):
        a = TAU * i / 6; t = np.linspace(-1.27, 1.33, 25); o = np.array([np.cos(a), np.sin(a), 0]); C = c + o * (R * np.cos(t))[:, None] + Z_ * (R * np.sin(t))[:, None]; m = o * np.cos(t)[:, None] + Z_ * np.sin(t)[:, None]; w = k * (.0072 + .0030 * np.exp(-(t / .22) ** 2) + .0014 * np.exp(-((t - .72) / .18) ** 2)); sweep(C, np.cross(Z_, o), m, cham(.30, .55), w, .0044 * k, p.BAR, "bar")
    a = np.linspace(0, TAU, 73); C = c + np.stack([np.cos(a), np.sin(a), 0 * a], -1) * (R + .0028 * k); sweep(C, Z_, C - c, cham(.22, .6), .0098 * k, .0040 * k / R, p.BAR, "belt", caps=False)
    for i in range(6):
        a = TAU * i / 6; o = np.array([np.cos(a), np.sin(a), 0]); spike(c + o * (R + .0050 * k), o, L, .0142 * k, sp, collar=p.IRON); u = unit(o * np.cos(.74) + Z_ * np.sin(.74)); spike(c + u * (R + .0025 * k), u, L * .78, .0112 * k, sp, collar=p.IRON)
        if i % 2 and low: u = unit(o * np.cos(.72) - Z_ * np.sin(.72)); spike(c + u * (R + .0025 * k), u, L * .62, .0100 * k, sp, collar=p.IRON)
        b = a + TAU / 12; o = np.array([np.cos(b), np.sin(b), 0]); [rivet(c + unit(np.array([np.cos(b + e), np.sin(b + e), 0])) * (R + .0064 * k), o, .0046 * k, p.BRONZE) for e in (-.13, .13)]
    turned_([(.036 * k, -.010 * k), (.036 * k, -.003 * k), (.030 * k, .003 * k), (.018 * k, .006 * k), (0, .007 * k)], p.IRON, c + Z_ * (R - .001), seg=6, faces=True)


def pommel(z, r, flat=1.0):
    """an eight-sided nut under the grip, a bronze rivet head beneath it; z: its lower end"""
    q = r / .0262; turned_([(.0120 * q, z + .003), (.0225 * q, z + .008), (r, z + .018), (r, z + .026), (.0225 * q, z + .035), (.0165 * q, z + .038)], p.IRON, seg=8, faces=True, twist=np.pi / 8, flat=flat); turned_([(0, z), (.0070 * q, z + .0005), (.0098 * q, z + .004)], p.BRONZE, seg=14)


def bead(z, r, place=None, h=.0052, flat=1.0):
    """a small turned ring round a haft of the radius r"""
    turned_([(r - .001, z - h), (r + .0040, z - h * .8), (r + .0052, z), (r + .0040, z + h * .8), (r - .001, z + h)], place or p.BRONZE, seg=26, flat=flat)


def hoop_(z, r, h=.0085, th=.0045, place=None):
    """a flat iron band"""
    turned_([(r - .002, z - h), (r + th * .75, z - h * .92), (r + th, z - h * .60), (r + th, z + h * .60), (r + th * .75, z + h * .92), (r - .002, z + h)], place or p.IRON, seg=26)


def morning_star():
    zc, R = .830, .0880; head_star(zc, R, .0665, .0665); spike((0, 0, zc + R + .004), Z_, .0675, .0165, p.STEEL, up=Y_, collar=p.BRONZE)
    haft(-.156, .722, lambda z: .0168 + .0022 * float(sm(z, .30, .70)) + .0006 * np.sin(z * 9), p.OAK, seed=5); leather(-.134, .066, .0177, 1.0, .0168, .0023, p.BRONZE)
    for z in (-.1375, .0700): turned_([(.0160, -.0052), (.0208, -.0042), (.0220, 0), (.0208, .0042), (.0160, .0052)], p.BRONZE, (0, 0, z), seg=26)
    turned_([(.0165, -.1420), (.0225, -.1450), (.0262, -.1540), (.0262, -.1620), (.0225, -.1720), (.0120, -.1770)][::-1], p.IRON, seg=8, faces=True, twist=np.pi / 8); turned_([(0, -.1800), (.0070, -.1795), (.0098, -.1760)], p.BRONZE, seg=14)
    # the socket under the cage: a skirt that takes the bars' feet, tongues down the oak, two bands
    turned_([(.0195, .690), (.0275, .692), (.0290, .697), (.0290, .706), (.0268, .710), (.0268, .722), (.0330, .734), (.0370, .744), (.0370, .751), (.0320, .756), (.0100, .758)], p.IRON, seg=12, faces=True); turned_([(.0268, .7105), (.0302, .7125), (.0312, .7160), (.0302, .7195), (.0268, .7215)], p.BRONZE, seg=28)
    for x in (0, np.pi): strap(.698, .452, x, .0184, .0140, .0040, p.IRON, tip=.045, rivets=(.490, .678), rp=p.BRONZE)
    for x in (np.pi / 2, -np.pi / 2): strap(.698, .500, x, .0186, .0078, .0036, p.IRON, tip=.026, rivets=(.525, .600, .672), rp=p.BRONZE)
    turned_([(.0195, .5440), (.0258, .5450), (.0270, .5485), (.0270, .5575), (.0258, .5610), (.0195, .5620)], p.IRON, seg=26)
    for x in (0, np.pi): flame((.0222 * np.cos(x), 0, .580), Y_ * np.cos(x), Z_, .078, p.BRONZE, .0036, X_ * np.cos(x), .66)
    for z in (.250,): turned_([(.0165, -.0110), (.0206, -.0100), (.0216, -.0060), (.0206, -.0030), (.0206, .0030), (.0216, .0060), (.0206, .0100), (.0165, .0110)], p.IRON, (0, 0, z), seg=26)


def sickle():
    n = 150; s = np.linspace(0, 1, n); a = np.radians(-9 + 214 * s); R = .23; c = np.array([0, -.23, .37]); o = np.stack([0 * a, np.cos(a), np.sin(a)], -1); T = np.stack([0 * a, -np.sin(a), np.cos(a)], -1); push = .012 * (1 - sm(s, .0, .22)); w = ip(s, [0, .06, .22, .38, .62, .85, 1], [.040, .044, .076, .084, .062, .030, .0016]); w = smoothed(w[:, None], 8)[:, 0]
    B = c + o * (R + push)[:, None]; E = B - o * w[:, None]; E2 = outline(wavy(E, -o, .0004, 7), B, s, notches=chips(s, 9, .16, .97, 30, .0016) + [(.33, .345, .0034), (.52, .532, .0028), (.71, .722, .0024)], back=False); B2 = outline(E, wavy(B, o, .0003, 8, 14), s, notches=[(.44, .452, .0010)]); B2[-3:], E2[-3:] = B[-3:], E[-3:]
    tp = ip(s, [0, .3, .7, .93, 1], [1.0, .92, .68, .40, .14]); fade = sm(s, .16, .22) * (1 - sm(s, .72, .80)); lay_blade(E, B, section(.30, .0080, .0030, .70, .83), p.BLADE, tp, fade, E2, B2)
    k = s > .10; g = sm(s[k], .10, .20); C = (B2 + o * .0006)[k]; sweep(C, X_, o[k], cham(.5), .0095 * tp[k] * (.80 + .20 * g), (.0042 * tp[k] + .0004) * (.15 + .85 * g), p.IRON, "rib")        # the back is folded over and beaten round
    for x in (1, -1): q = (E + B)[10] / 2; flame((x * .0066, -.020, .4080), Y_ * x, Z_ - Y_ * .22, .056, p.BRONZE, .0036, X_ * x, .74)
    haft(-.158, .330, lambda z: .0156 + .0022 * float(sm(z, .10, .30)) + .0012 * np.exp(-((z - .03) / .03) ** 2), p.OAK, seed=8); leather(-.128, -.004, .0164, 1.0, .0165, .0022, p.BRONZE); [bead(z, .0160) for z in (-.1310, -.0005)]
    turned_([(.0120, -.1675), (.0205, -.1640), (.0225, -.1570), (.0225, -.1480), (.0195, -.1400), (.0160, -.1370)], p.IRON, seg=8, faces=True, twist=np.pi / 8); turned_([(0, -.1700), (.0066, -.1696), (.0092, -.1660)], p.BRONZE, seg=14)
    # the ferrule the tang is driven into, cleft for the blade, a wedge collar over it
    turned_([(.0170, .2600), (.0206, .2620), (.0212, .2680), (.0212, .3560), (.0228, .3620), (.0228, .3700), (.0205, .3760), (.0060, .3780)], p.IRON, seg=8, faces=True, twist=np.pi / 8)
    for z in (.2720, .3520): turned_([(.0200, z - .0045), (.0232, z - .0036), (.0240, z), (.0232, z + .0036), (.0200, z + .0045)], p.BRONZE, seg=26)
    for x in (1, -1): rivet((x * .0196, 0, .312), (x, 0, 0), .0060, p.BRONZE); z = np.linspace(.352, .406, 14); sweep(np.stack([0 * z + x * .0088, 0 * z - .006, z], -1), Y_ * x, X_ * x, cham(.2, .7), .0190 * np.clip((.407 - z) / .026, 0, 1) ** .55, .0032, p.IRON, "cheek")
    hoop_(.150, .0170, .0070, .0036)


def scythe():
    n = 170; s = np.linspace(0, 1, n); B = np.stack([0 * s, -(-.010 + .960 * s), 1.603 - .012 * np.sin(np.pi * np.clip(s * 3, 0, 1)) - .243 * s ** 2.05], -1); B = smoothed(B, 220); w = ip(s, [0, .045, .10, .16, .30, .50, .70, .86, .96, 1], [.060, .066, .108, .124, .109, .083, .054, .028, .010, .0016]); w = smoothed(w[:, None], 5)[:, 0]; T = unit(np.gradient(B, axis=0)); o = np.cross(T, X_); o *= np.sign(-o[:, 2:3]); E = B + o * w[:, None]
    E2 = outline(wavy(E, o, .0004, 12), B, s, notches=chips(s, 14, .14, .95, 16, .0030) + [(.36, .372, .0045), (.61, .620, .0036)], back=False); B2 = wavy(B, -o, .0004, 13, 12); B2[-3:], E2[-3:] = B[-3:], E[-3:]; tp = ip(s, [0, .3, .7, .93, 1], [1.05, .95, .72, .42, .14]); fade = sm(s, .12, .16) * (1 - sm(s, .62, .72)); lay_blade(E, B, section(.30, .0082, .0032, .68, .81), p.HOTBLADE, tp, fade, E2, B2)
    k = s > .035; sweep((B2 - o * .0008)[k], X_, o[k], cham(.45), .0102 * tp[k], .0062 * tp[k] + .0004, p.IRON, "rib")
    haft(-.505, 1.600, lambda z: .0188 + .0016 * np.sin(z * 5.2 + .6) * (abs(z) > .14) + .0012 * float(sm(z, 1.0, 1.45)), p.OAK, step=.030, seed=21)
    for z0, z1 in ((-.112, .112), (.480, .628)): leather(z0, z1, .0200, 1.0, .0170, .0023, p.BRONZE); [bead(z, .0196) for z in (z0 - .003, z1 + .003)]
    turned_([(.0195, -.4300), (.0235, -.4320), (.0240, -.4400), (.0240, -.4900), (.0262, -.4960), (.0262, -.5080), (.0205, -.5160), (.0100, -.5330), (0, -.5400)][::-1], p.IRON, seg=8, faces=True); bead(-.4440, .0215)
    # the socket: a block forged round shaft and tang, a hook behind it, a point above
    z = np.array([1.462, 1.470, 1.492, 1.505, 1.590, 1.603, 1.625, 1.634]); sweep(np.stack([0 * z, 0 * z, z], -1), X_, Y_, cham(.40), [.0225, .0275, .0275, .0250, .0250, .0290, .0290, .0230], [.0240, .0310, .0310, .0345, .0345, .0320, .0320, .0250], p.IRON, "socket")
    for z in (1.4810, 1.6140): sweep(np.array([[0, 0, z - .0050], [0, 0, z - .0038], [0, 0, z + .0038], [0, 0, z + .0050]]), X_, Y_, cham(.40), [.0275, .0310, .0310, .0275], [.0310, .0345, .0345, .0310], p.BRONZE, "band")
    H = curve([(0, .020, 1.565), (0, .062, 1.572), (0, .102, 1.560), (0, .128, 1.528), (0, .1375, 1.492)], 22, 1); q = np.linspace(0, 1, 22); Th = unit(np.gradient(H, axis=0)); sweep(H, X_, np.cross(X_, Th), cham(.55), .0150 * (1 - q) ** .75 + .0008, .0225 * (1 - q) ** .70 + .0010, p.STEEL, "hook")
    turned_([(.0165, 1.630), (.0200, 1.634), (.0200, 1.641), (.0150, 1.646), (.0040, 1.647)], p.BRONZE, seg=20); z = np.linspace(1.642, 1.740, 9); k = np.linspace(0, 1, 9); sweep(np.stack([0 * z, 0 * z, z], -1), X_, Y_, [(-1, 0), (0, 1), (1, 0), (0, -1)], ip(k, [0, .18, .40, 1], [.0090, .0100, .0125, .0006]), ip(k, [0, .18, .40, 1], [.0100, .0115, .0205, .0006]), p.STEEL, "point")
    for x in (1, -1): flame((x * .0247, .002, 1.5060), Y_ * x, Z_, .084, p.BRONZE, .0042, X_ * x, .84); [rivet((x * .0245, y, z), (x, 0, 0), .0044, p.BRONZE) for y in (-.0235, .0235) for z in (1.5145, 1.5800)]
    for i in range(4): a = np.pi / 2 * i; strap(1.470, 1.235 + .05 * (i % 2), a, .0198, .0098, .0038, p.IRON, tip=.030, rivets=(1.300 + .02 * (i % 2), 1.425), rp=p.BRONZE)
    hoop_(1.365, .0222, .0085, .0040); hoop_(.900, .0186, .0075, .0036)


def war_pick():
    haft(-.505, 1.180, lambda z: .0192 + .0014 * np.sin(z * 6.1 + .9) * (abs(z) > .14) + .0016 * float(sm(z, .75, 1.10)), p.OAK, step=.030, seed=31)
    for z0, z1 in ((-.112, .112), (.450, .605)): leather(z0, z1, .0205, 1.0, .0170, .0024, p.BRONZE); [bead(z, .0201) for z in (z0 - .003, z1 + .003)]
    turned_([(.0200, -.4300), (.0245, -.4320), (.0250, -.4400), (.0250, -.4900), (.0275, -.4960), (.0275, -.5080), (.0215, -.5160), (.0100, -.5330), (0, -.5400)][::-1], p.IRON, seg=8, faces=True); bead(-.4440, .0225)
    # the head: an eye beaten out round the shaft, a long beak, a hammer behind
    z = np.array([1.128, 1.138, 1.160, 1.172, 1.256, 1.268, 1.284, 1.292]); sweep(np.stack([0 * z, 0 * z, z], -1), X_, Y_, cham(.42), [.0235, .0300, .0300, .0335, .0335, .0300, .0300, .0240], [.0260, .0330, .0330, .0420, .0420, .0330, .0330, .0260], p.IRON, "eye")
    for z in (1.1490, 1.2760): sweep(np.array([[0, 0, z - .0050], [0, 0, z - .0038], [0, 0, z + .0038], [0, 0, z + .0050]]), X_, Y_, cham(.42), [.0300, .0335, .0335, .0300], [.0330, .0365, .0365, .0330], p.BRONZE, "band")
    H = curve([(0, -.030, 1.2170), (0, -.110, 1.2235), (0, -.200, 1.2120), (0, -.300, 1.1720), (0, -.380, 1.1160), (0, -.440, 1.0560)], 46, 2); Th = unit(np.gradient(H, axis=0)); e = np.cross(X_, Th); k = np.linspace(0, 1, 46); a = ip(k, [0, .12, .20, .55, .62, .90, 1], [.0300, .0265, .0225, .0170, .0175, .0070, .0008]); b = ip(k, [0, .12, .20, .55, .62, .90, 1], [.0400, .0350, .0300, .0235, .0245, .0105, .0010]); D = [(-1, .10), (-.42, .72), (0, 1), (.42, .72), (1, .10), (.55, -.62), (0, -1), (-.55, -.62)]
    m = 27; sweep(H[:m + 1], X_, e[:m + 1], D, a[:m + 1], b[:m + 1], p.IRON, "beak", caps=False); sweep(H[m:], X_, e[m:], D, a[m:], b[m:], p.STEEL, "beak")
    for i in (8, m): sweep(np.stack([H[i] + Th[i] * d for d in (-.0060, -.0045, .0045, .0060)]), X_, e[i], D, np.array([1.0, 1.16, 1.16, 1.0]) * a[i], np.array([1.0, 1.14, 1.14, 1.0]) * b[i], p.BRONZE if i == 8 else p.IRON, "collar")
    y = np.array([.030, .060, .074, .096, .112, .124]); sweep(np.stack([0 * y, y, 0 * y + 1.214], -1), X_, Z_, cham(.50), [.0320, .0290, .0265, .0265, .0330, .0400], [.0430, .0390, .0330, .0330, .0410, .0500], p.IRON, "neck"); y = np.array([.124, .127, .131, .168, .1755, .1800]); sweep(np.stack([0 * y, y, 0 * y + 1.214], -1), X_, Z_, cham(.45), [.0400, .0440, .0465, .0465, .0430, .0360], [.0500, .0560, .0590, .0590, .0550, .0470], p.STEEL, "face")
    y = np.array([.079, .081, .089, .091]); sweep(np.stack([0 * y, y, 0 * y + 1.214], -1), X_, Z_, cham(.50), [.0265, .0305, .0305, .0265], [.0330, .0370, .0370, .0330], p.BRONZE, "band")
    turned_([(.0200, 1.290), (.0225, 1.293), (.0225, 1.300), (.0160, 1.305), (.0040, 1.306)], p.BRONZE, seg=20); z = np.linspace(1.300, 1.400, 9); k = np.linspace(0, 1, 9); sweep(np.stack([0 * z, 0 * z, z], -1), X_, Y_, [(-1, 0), (0, 1), (1, 0), (0, -1)], ip(k, [0, .18, .36, 1], [.0110, .0120, .0150, .0006]), ip(k, [0, .18, .36, 1], [.0120, .0130, .0215, .0006]), p.STEEL, "point")
    for x in (1, -1): flame((x * .0338, 0, 1.1745), Y_ * x, Z_, .078, p.BRONZE, .0040, X_ * x, .62)
    for i in range(4): a = np.pi / 2 * i; strap(1.135, .880 + .05 * (i % 2), a, .0204, .0102, .0040, p.IRON, tip=.030, rivets=(.945 + .02 * (i % 2), 1.085), rp=p.BRONZE)
    hoop_(1.015, .0230, .0085, .0042); hoop_(.250, .0196, .0075, .0036)


def shield():
    CY, CZ, R = .180, -.100, .390; hx = lambda r: .0800 - .034 * (r / R) ** 2; q = np.random.default_rng(4); c = np.array([0, CY, CZ]); disc = lambda rows, place, **k: turned_(rows, place, c, X_, up=Z_, **k)
    ed = np.array([-.374, -.268, -.163, -.056, .052, .160, .266, .374])                       # the planks: each its own width, height and cut
    for i in range(7):
        y0, y1 = ed[i] + .0002, ed[i + 1] - .0002; g = np.array([0, .035, .10, .3, .5, .7, .90, .965, 1.0]); y = y0 + (y1 - y0) * g; top = np.sqrt(np.clip(.374 ** 2 - y ** 2, .020 ** 2, None)); K_ = np.linspace(-1, 1, 25)[:, None]; Z = top[None] * K_; Y = np.broadcast_to(y, Z.shape); r = np.hypot(Y, Z); lift = q.uniform(-.0014, .0014); bow = .0010 * np.sin(K_ * 2.2 + i); drop = np.array([.0048, .0012, 0, 0, 0, 0, 0, .0012, .0048])
        X = hx(r) + lift + bow - drop; u = .05 + .9 * g; P = np.stack([X, CY + Y, CZ + Z], -1); face(P, uvs(p.PLANK, u[None], (.5 + .48 * K_)), np.broadcast_to(X_, P.shape), "plank"); Q = P.copy(); Q[..., 0] = hx(r) - .0150 + .4 * lift + drop * .6; face(Q, uvs(p.PLANK, u[None], (.5 + .48 * K_)), np.broadcast_to(-X_, P.shape), "plank")
        for j, sg in ((0, -1), (-1, 1)): L_ = np.stack([P[:, j], Q[:, j]], 1); face(off(L_), uvs(p.PLANK, np.array([[.1, .2]]), .5 + .48 * K_), np.broadcast_to(Y_ * sg, L_.shape), "plank")
    i0 = len(V); e = hx(.378); disc([(.3500, hx(.35) - .012), (.3500, hx(.35) + .0025), (.3535, hx(.353) + .0068), (.3760, e + .0085), (.3860, e + .0050), (.3900, e - .0010), (.3900, e - .0135), (.3860, e - .0190), (.3700, e - .0215), (.3560, hx(.356) - .0195), (.3530, hx(.353) - .0130)], p.IRON, seg=72)
    for k in range(i0, len(V)):                                       # a rim that has been hit: a little out of round, three cuts
        A = V[k]; a = np.arctan2(A[:, 2] - CZ, A[:, 1] - CY); r = np.hypot(A[:, 2] - CZ, A[:, 1] - CY); m = 1 - .0024 * (.5 + .5 * np.sin(5 * a + 1) * np.sin(3 * a)) - sum(d * np.exp(-((np.angle(np.exp(1j * (a - x)))) / .035) ** 2) for x, d in ((1.05, .016), (2.62, .011), (.32, .010))) * (r > .37); A[:, 1] = CY + (A[:, 1] - CY) * m; A[:, 2] = CZ + (A[:, 2] - CZ) * m
    for j in range(16): a = TAU * (j + .5) / 16; r = .3640; rivet((hx(r) + .0072, CY + r * np.cos(a), CZ + r * np.sin(a)), (1, .10 * np.cos(a), .10 * np.sin(a)), .0074, p.BRONZE, 12)
    # the boss
    h0 = hx(.10); disc([(.1240, h0 - .004), (.1240, h0 + .0030), (.1210, h0 + .0060), (.0980, h0 + .0065), (.0950, h0 + .0100), (.0905, h0 + .0100)][::-1][::-1], p.IRON, seg=40); disc([(.1262, h0 - .004), (.1290, h0 - .001), (.1290, h0 + .0030), (.1262, h0 + .0056), (.1238, h0 + .0040)], p.BRONZE, seg=40)
    t = np.linspace(0, np.pi / 2, 12); a = np.linspace(0, TAU, 49); prof = np.stack([.0915 * np.cos(t) ** .92, h0 + .0080 + .0600 * np.sin(t) ** 1.05], -1); prof[-1, 0] = 0; P = np.stack([np.stack([0 * a + x, CY + r * np.cos(a), CZ + r * np.sin(a)], -1) for r, x in prof]); face(P, uvs(p.IRON, .5 + .47 * (prof[:, :1] / .0915) * np.cos(a)[None], .5 + .47 * (prof[:, :1] / .0915) * np.sin(a)[None]), P - np.array([h0, CY, CZ]), "boss")
    xt = h0 + .0660; disc([(.0290, xt - .0080), (.0290, xt - .0010), (.0265, xt + .0015), (.0190, xt + .0022), (.0165, xt + .0050), (.0085, xt + .0085), (0, xt + .0092)], p.BRONZE, seg=24)
    for j in range(8): a = TAU * (j + .5) / 8; rivet((h0 + .0062, CY + .1095 * np.cos(a), CZ + .1095 * np.sin(a)), X_, .0068, p.BRONZE, 12)
    # the wardens' flame over the boss, on its own iron ground
    def onto(s, u): return np.array([hx(np.hypot(s, u + .100)) + .0015, CY + s, CZ + .100 + u])
    flame((0, 0, 0), Y_, Z_, .222, p.IRON, .0040, X_, .985, lambda s, u: onto(s * 1.10, u * 1.045 - .004) - X_ * .0008, 25, .002); flame((0, 0, 0), Y_, Z_, .214, p.BRONZE, .0098, X_, .90, lambda s, u: onto(s, u) + X_ * .0010, 25, .002)
    for s_, u in ((-.004, .150), (-.038, .085), (.041, .078)): rivet(onto(s_, u) + X_ * .0088, X_, .0052, p.IRON)
    # behind: two oak battens, nails, and the grip: a bar on two feet, no straps
    for dz in (.252, -.232):
        w = np.sqrt(.340 ** 2 - dz ** 2); y = np.linspace(-w, w, 21); C = np.stack([hx(np.hypot(y, dz)) - .0215, CY + y, 0 * y + CZ + dz], -1); sweep(C, Z_, X_, cham(.25, .5), .0225, .0080, p.PLANK, "batten"); [rivet((hx(np.hypot(v, dz)) - .0292, CY + v, CZ + dz), -X_, .0060, p.IRON) for v in np.array([-.80, -.42, 0, .42, .80]) * w]
    xb = hx(np.hypot(.18, .10)) - .0150; leather(-.050, .050, .0118, 1.0, .0150, .0020)
    for sg in (1, -1):
        turned_([(.0110, sg * .0470), (.0150, sg * .0485), (.0156, sg * .0520), (.0140, sg * .0560), (.0105, sg * .0580)][::sg], p.BRONZE, seg=20); g = np.linspace(0, 1, 12); C = np.stack([(xb - .001) * g ** 1.7, 0 * g, sg * (.054 + .040 * np.sin(g * 1.5))], -1); Tg = unit(np.gradient(C, axis=0)); sweep(C, Y_, np.cross(Tg, Y_), cham(.5), .0112 + .0030 * g, .0088 - .0018 * g, p.IRON, "foot"); y = np.array([0, .004, .0056]); z = sg * .100
        sweep(np.stack([xb + .001 - y, 0 * y, 0 * y + z], -1), Y_, Z_, cham(.3), [.0235, .0235, .0205], [.0250, .0250, .0220], p.IRON, "pad"); [rivet((xb - .0044, e, z + sg * .0135), -X_, .0048, p.BRONZE) for e in (-.0140, .0140)]


def bow():
    y = np.linspace(0, .755, 74); a_ = np.clip((y - .06) / .68, 0, None); line_ = .30 * np.minimum(a_, 1.02) ** 2 - .05 * np.clip(a_ - .8, 0, 1) / .2; line_ = smoothed(line_[:, None], 24)[:, 0]; wd = ip(y, [0, .085, .115, .17, .40, .62, .72, .755], [.0150, .0155, .0185, .0215, .0190, .0135, .0100, .0060]); th = ip(y, [0, .085, .115, .17, .40, .62, .72, .755], [.0215, .0220, .0225, .0170, .0140, .0110, .0095, .0060]); wd, th = (smoothed(q[:, None], 3)[:, 0] for q in (wd, th))
    a = np.linspace(0, TAU, 21); cs, sn = np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .62, np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .72
    for sd in (1, -1):
        C = np.stack([0 * y, -line_, sd * y], -1); T = unit(np.gradient(C, axis=0)); e = np.cross(T, X_) * sd; e *= np.sign(e[:, 1:2]); f = lambda A_, q: np.array([ip(q, y, A_[:, m]) for m in range(3)]) if A_.ndim > 1 else float(ip(q, y, A_)); i = np.flatnonzero((y > .070) & (y < .690)); ridge = 1 + .12 * np.exp(-((a - np.pi / 2) / .35) ** 2)
        grid(np.stack([C[j] + X_ * (cs * wd[j])[:, None] + e[j] * (sn * ridge * th[j])[:, None] for j in i]), uvs(p.OAK, np.linspace(.02, .98, 21)[None], np.linspace(.02, .98, len(i))[:, None]), "limb")
        def band(q, h, up_, place, rows=((-1, -.7), (-.80, 1), (.80, 1), (1, -.7))): sweep(np.stack([f(C, q) + f(T, q) * h * r for r, _ in rows]), X_, unit(f(e, q)), np.stack([cs, sn], -1)[:-1], [f(wd, q) * 1.02 + up_ * k for _, k in rows], [f(th, q) * 1.09 + up_ * k for _, k in rows], place, "band", hard=False, caps=False)
        for q, h, up_, pl in ((.0940, .0070, .0032, p.IRON), (.0940, .0032, .0046, p.BRONZE), (.1075, .0056, .0034, p.IRON), (.2520, .0070, .0026, p.IRON), (.2520, .0030, .0038, p.BRONZE), (.6300, .0060, .0024, p.BRONZE)): band(q, h, up_, pl)
        for m in range(9): band(.4300 + .0058 * m, .0029, .0014, p.CORD, ((-1, -.4), (-.5, .85), (.5, .85), (1, -.4)))
        # the iron shoe: a sleeve over the limb's end, a beak that holds the string
        i = np.flatnonzero(y > .655); g = np.linspace(0, 1, len(i)); sweep(C[i], X_, e[i], cham(.55), wd[i] * 1.0 + .0030 * (1 - g) + .0006, th[i] * 1.05 + .0032 * (1 - g) + .0006, p.IRON, "shoe")
        tip = f(C, .738); H = curve([tip + e[-6] * .002, tip + e[-4] * .014 + T[-4] * .012, tip + e[-2] * .022 + T[-2] * .008, tip + e[-2] * .029 - T[-2] * .002], 12, 1); g = np.linspace(0, 1, 12); Th = unit(np.gradient(H, axis=0)); sweep(H, X_, np.cross(X_, Th), cham(.55), .0062 * (1 - g) ** .6 + .0008, .0076 * (1 - g) ** .6 + .0008, p.IRON, "beak"); rivet(f(C, .690) + X_ * (f(wd, .690) + .0022), X_, .0042, p.BRONZE); rivet(f(C, .690) - X_ * (f(wd, .690) + .0022), -X_, .0042, p.BRONZE)
        # the mark on the limb's back
        flame((0, 0, 0), X_ * sd, Z_ * sd, .074, p.BRONZE, .0030, unit(f(e, .17)), .56, lambda s, u: f(C, .136 + u) + X_ * s * sd + unit(f(e, .136 + u)) * (f(th, .136 + u) * (1.12 - .10 * abs(s) / .012) - .0004))
        for m in (-1, 1): q = np.linspace(-.0040, .0040, 7) * 0 + np.linspace(-1, 1, 7)
    leather(-.1040, .1040, .0158, 1.42, .0165, .0021, p.BRONZE, 16)
    st = lambda z: -.2590; z = np.linspace(-.722, .722, 25); S_ = np.stack([0 * z, 0 * z - .2590, z], -1); tube(S_, .0022, p.CORD, "string", 7, .98 / 1.45); z = np.linspace(-.042, .042, 7); tube(np.stack([0 * z, 0 * z - .2590, z], -1), .0029, p.LEATHER, "serving", 8, .98 / .16)
    for sd in (1, -1): link((0, -.2500, sd * .7260), Z_, Y_, .0130, .0125, .0021, p.CORD, 20); z = np.linspace(.664, .712, 6) * sd; tube(np.stack([0 * z, 0 * z - .2590, z], -1), .0033, p.CORD, "serving", 8, .98 / .06)


def flail():
    haft(-.156, .462, lambda z: .0168 + .0018 * float(sm(z, .12, .40)) + .0005 * np.sin(z * 11), p.OAK, seed=41); leather(-.134, .040, .0177, 1.0, .0168, .0023, p.BRONZE); [bead(z, .0172) for z in (-.1370, .0435)]; pommel(-.180, .0262)
    for x in (0, np.pi): strap(.455, .255, x, .0182, .0130, .0038, p.IRON, tip=.042, rivets=(.290, .425), rp=p.BRONZE); flame((.0218 * np.cos(x), 0, .338), Y_ * np.cos(x), Z_, .070, p.BRONZE, .0034, X_ * np.cos(x), .66)
    for x in (np.pi / 2, -np.pi / 2): strap(.455, .310, x, .0184, .0076, .0034, p.IRON, tip=.024, rivets=(.335, .415), rp=p.BRONZE)
    hoop_(.316, .0218, .0072, .0038); turned_([(.0195, .436), (.0265, .438), (.0275, .443), (.0275, .468), (.0245, .476), (.0170, .4805), (.0070, .4820)], p.IRON, seg=8, faces=True, twist=np.pi / 8); turned_([(.0240, .4500), (.0292, .4515), (.0300, .4555), (.0292, .4595), (.0240, .4610)], p.BRONZE, seg=28)
    link((0, 0, .4800), Z_, X_, .0138, .0130, .0055, p.IRON, 24)                                                                     # the staple; every part must stay inside its own stretch of the chain
    for k in range(2): z = .2 * k; link((0, 0, .5525 + z), Z_, Y_, .0458, .0165, .0058, p.IRON); link((0, 0, .6450 + z), Z_, X_, .0486, .0165, .0058, p.IRON)
    zc, R = .985, .0690; head_star(zc, R, .0525, .0615, k=.88); spike((0, 0, zc + R + .004), Z_, .0620, .0145, p.STEEL, up=Y_, collar=p.BRONZE)
    link((0, 0, .9160), Z_, Y_, .0095, .0095, .0055, p.IRON, 24); turned_([(.0100, .9095), (.0200, .9120), (.0255, .9170), (.0255, .9230), (.0180, .9270)], p.IRON, seg=6, faces=True)


begin_(); globals()[W](); save_(W)
