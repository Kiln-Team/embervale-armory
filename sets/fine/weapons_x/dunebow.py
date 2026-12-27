"""Blender (headless): the Dunewalker's bow, second look: a hawk's wing along the back of each limb, long barred feathers under a row of bronze ones; the limb itself layered, dark wood between
bronze lips with the light in a groove down its sides; bronze hawks' heads for tips, a wound grip between turned collars. The line, the string and the nocks are the first one's (the game's
joints bend it). dunebow.py -- <folder for the shape>"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ME)
from forge import *  # noqa
OUT = sys.argv[-1]; p = begin(OUT, "bow"); exec(borrow("dunewalker", "plumes", "seed", "rng")); B = Recurve(); B.parts(p.S2, p.S1, p.S5, p.S3, p.S4); y, wd, th, at = B.y, B.wd, B.th, B.at
for sd, C, T, e2 in B.limbs:
    for x in (1, -1):                                               # the wing: real feathers first, bronze ones over their roots
        for j in range(6): yy = .135 + .072 * j; t, e = at(T, yy), at(e2, yy); d = unit(t + e * (.62 - .045 * j)); b = at(C, yy) + e * ip(yy, y, th) * .55; vane((b[1], b[2]), (d[1], d[2]), x, .172 - .014 * j, .0168 - .0010 * j, p.M2, None, .0030 + .0004 * (j % 2), .0012, .0010, -.10 * sd, 9)
        for j in range(7): yy = .120 + .066 * j; t, e = at(T, yy), at(e2, yy); d = unit(t + e * (.42 - .028 * j)); b = at(C, yy) + e * ip(yy, y, th) * .75; vane((b[1], b[2]), (d[1], d[2]), x, .108 - .008 * j, .0138 - .0008 * j, p.M1, p.S1, .0068 + .0005 * (j % 2), .0016, .0018, -.06 * sd, 7)
    for a, b, o in ((10, 22, .0045), (20, 32, .0038), (30, 42, .0032), (40, 52, .0026)):      # bronze plates over the back, one under the next, a keel down their middle
        j = np.arange(a, b); m = len(j); s = np.linspace(-1, 1, 9); q = np.linspace(0, 1, m); taper = np.sin(np.pi * np.clip(.20 + .78 * q, 0, 1)) ** .38; P = C[j][:, None] + X_ * (s[None] * (wd[j] * .98 * taper)[:, None])[..., None] + e2[j][:, None] * ((th[j] + o)[:, None] + .0030 * np.clip(1 - np.abs(s[None]) * 3, 0, 1) - (th[j] * .42)[:, None] * np.abs(s[None]) ** 3)[..., None]
        slab(P, .0028, p.M1, "plate", None, np.broadcast_to(e2[j][:, None], P.shape)); H = hoop(P); tube(np.concatenate([H[:-1:2], H[:1]]), .0016, p.S1, "rim", 5, 8)
    c, t, e = at(C, .758), at(T, .758), at(e2, .758); hawk_(c + t * .010, unit(t * .9 + e * .55), e, .046, p.S1, p.S1, p.S5)
    c = at(C, .655)
    for q in range(3): plumes(c + X_ * (ip(.655, y, wd) * (q - 1)) - at(e2, .655) * ip(.655, y, th), -Z_ + X_ * (q - 1) * .25 - at(e2, .655) * .1, -at(e2, .655), .120 - .02 * abs(q - 1), .0110, p.M2, .03)
save(OUT, "bow")
