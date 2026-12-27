"""Blender (headless): the Amberback hammer, made anew: a cut block of amber with a wasp and bubbles in it, held by two forged hoops with claws and straps over top and bottom; a striking head of steel in a
ribbed copper socket, a smaller face behind between the stag beetle's jaws. Length, grip, charms as before. -> amberhammer_n/shape/glb/hammer.glb"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from charms import *  # noqa
begin_(); S.p = NS(S1=p.GOLD, S2=p.CHITIN, S3=p.HIDE); Z = .620; C0 = np.array([0, 0, Z])
z = np.linspace(-.160, .560, 33); a = np.linspace(0, TAU, 15)[None]; r = (.0162 + .0022 * np.sin(np.linspace(0, 1, 33) * 9) * (z > .15))[:, None]; H = np.stack(np.broadcast_arrays(r * np.cos(a), r * np.sin(a), z[:, None]), -1); face(H, uvs(p.HAFT, .02 + .96 * a / TAU, .02 + .96 * (z[:, None] + .16) / .72), H - np.stack([0 * z, 0 * z, z], -1)[:, None], "haft")
wound(-.132, .112, .0192, 1.05, p.HIDE, p.GOLD, .0165, .0018, 0, 16)
for v in (-.136, .117): collar_([(.0190, v - .008), (.0250, v - .005), (.0262, v), (.0250, v + .005), (.0190, v + .008)], p.GOLD, 1.04)
collar_([(.0165, -.142), (.0200, -.148), (.0262, -.160), (.0275, -.172), (.0230, -.186), (.0130, -.196), (0, -.200)], p.CHITIN); collar_([(.0268, -.170), (.0290, -.167), (.0290, -.161), (.0262, -.158)], p.GOLD)
for v in (.300, .318): collar_([(.0170, v - .008), (.0240, v - .005), (.0252, v), (.0240, v + .005), (.0170, v + .008)], p.GOLD)
# ---- the socket under the head
turned_([(.0190, .478), (.0250, .484), (.0250, .494), (.0215, .500), (.0290, .520), (.0370, .538), (.0370, .552)], p.CHITIN, seg=8, faces=True, twist=math.pi / 8); collar_([(.0195, .470), (.0262, .474), (.0262, .482), (.0195, .486)], p.GOLD)
# ---- the amber: cut like a gem, lying along y
Y3 = lambda *a: np.array([(0, y, Z) for y in a], float); oct_ = cham(.36, .34); AX, AZ = .0565, .0660
sweep(Y3(-.074, -.066, -.044, .040, .058, .066), X_, Z_, oct_, AX * np.array([.72, .84, 1, 1, .84, .72]), AZ * np.array([.74, .85, 1, 1, .85, .74]), p.AMBER, "amber", caps=False)
def hoop_(y, s, w, t, place):
    """a forged band round the block"""
    L = np.array([(x * AX * s, y, Z + v * AZ * s) for x, v in oct_ + oct_[:1]]); O = L - [0, y, Z]
    for i in range(8):
        A, B = L[i], L[i + 1]; n = unit(np.cross(B - A, Y_)); n *= np.sign(n @ (A + B - 2 * C0) + 1e-9); a0, b0 = O[i] / np.linalg.norm(O[i]) * t, O[i + 1] / np.linalg.norm(O[i + 1]) * t
        ring_ = [(-1, -.4), (-1, .55), (-.62, 1), (.62, 1), (1, .55), (1, -.4)]; G = np.stack([np.stack([P + d * h_ + Y_ * (w * e) for e, h_ in ring_]) for P, d in ((A, a0), (B, b0))])
        for j in range(5): q = G[:, j:j + 2]; o = n * (ring_[j][1] + ring_[j + 1][1]) / 2 + Y_ * (ring_[j][0] + ring_[j + 1][0]) / 2 * (1.5 if j in (0, 4) else .4); face(off(q), uvs(place, np.array([[.05 + .18 * j, .05 + .18 * (j + 1)]]), np.array([[(i + .02) / 8], [(i + .98) / 8]])), np.broadcast_to(o, q.shape), "hoop")
hoop_(-.056, .985, .0125, .0085, p.BRONZE); hoop_(.050, .975, .0125, .0085, p.BRONZE)
for sx in (1, -1):                                                   # claws from the hoops over the big facets
    for y0, sg in ((-.046, 1), (.040, -1)):
        for v in (-.030, .030): k = np.linspace(0, 1, 8); C = np.stack([sx * (AX + ip(k, [0, .3, .75, 1], [.0060, .0085, .0060, .0010])), y0 + sg * .030 * k, Z + v * (1 - .28 * k)], -1); sweep(C, Z_, X_ * sx, cham(.4, .5), .0078 * ip(k, [0, .4, .8, 1], [1, .72, .55, .08]), .0036 * ip(k, [0, .8, 1], [1, .8, .3]), p.BRONZE, "claw")
        [rivet((sx * (AX + .0085), y0 - sg * .010, Z + v), (sx, 0, 0), .0058, p.GOLD, 10) for v in (-.030, 0, .030)]
for sg in (1, -1): y = np.linspace(-.062, .056, 9); k = np.linspace(-1, 1, 9); sweep(np.stack([0 * y, y, Z + sg * (AZ + .0040 + .002 * (1 - k ** 2))], -1), X_, Z_ * sg, cham(.2, .5), .0190 - .003 * (1 - k ** 2), .0042, p.BRONZE, "strap"); [rivet((0, v, Z + sg * (AZ + .0098)), (0, 0, sg), .0058, p.GOLD, 10) for v in (-.030, .024)]
# ---- the striking head: a copper socket with ribs, a steel face with its edge beaten over
near_ = lambda y: np.where(np.asarray(y, float) < -.064, -.064 + (np.asarray(y, float) + .064) * .575, y)      # the face stands where the old one stood
def along(rows, place, sx=.90, sz=1.0, part="head", caps=False): rows = np.array(rows, float); rows[:, 0] = near_(rows[:, 0]); sweep(np.c_[0 * rows[:, 0], rows[:, 0], 0 * rows[:, 0] + Z], X_, Z_, cham(.40, .40), rows[:, 1] * sx, rows[:, 1] * sz, place, part, caps=caps)
along([(-.064, .052), (-.070, .060), (-.080, .064), (-.088, .061), (-.094, .058), (-.100, .063), (-.110, .064), (-.116, .060), (-.122, .058), (-.128, .063), (-.138, .066), (-.148, .066)], p.CHITIN); along([(-.143, .064), (-.146, .0705), (-.156, .0705), (-.159, .065)], p.GOLD)
along([(-.150, .064), (-.166, .067), (-.186, .074), (-.200, .0770), (-.208, .0775), (-.216, .0735), (-.2205, .0660)], p.STEEL); a = np.array(cham(.40, .40) + cham(.40, .40)[:1]); f = np.array([1, .72, .36, 0])[:, None, None]; G = np.stack(np.broadcast_arrays(a[None, :, :1] * .0660 * .90 * f, float(near_(-.2205)) + .0012 * (1 - f), Z + a[None, :, 1:] * .0660 * f), -1).reshape(4, 9, 3); face(G, uvs(p.STEEL, np.linspace(.02, .98, 9)[None], np.array([.7, .8, .9, .98])[:, None]), np.broadcast_to(-Y_, G.shape), "strike")
along([(.058, .052), (.064, .059), (.072, .061), (.080, .057), (.086, .054), (.090, .057), (.096, .055), (.102, .046)], p.CHITIN); along([(.098, .046), (.104, .052), (.114, .053), (.119, .049), (.121, .044)], p.STEEL); G2 = G.copy(); G2[..., 0] *= .044 / .066; G2[..., 2] = Z + (G2[..., 2] - Z) * .044 / .066; G2[..., 1] = .121 - .001 * (1 - f[:, :, 0]); face(G2, uvs(p.STEEL, np.linspace(.02, .98, 9)[None], np.array([.7, .8, .9, .98])[:, None]), np.broadcast_to(Y_, G2.shape), "strike")
def jaw(H, r0, n=11): H = curve(H, 20); T = unit(np.gradient(H, axis=0)); e1 = unit(np.cross(T, Z_)); e2 = np.cross(T, e1); k = np.linspace(0, 1, 20); R = r0 * (1 - k) ** .6 * (1 + .05 * np.sin(k * 50) * (1 - k)) + .0007 + .010 * np.exp(-(k / .09) ** 2) * (r0 > .01); a = np.linspace(0, TAU, n + 1); G = H[:, None] + (e1[:, None] * np.cos(a)[None, :, None] * .8 + e2[:, None] * np.sin(a)[None, :, None]) * R[:, None, None]; face(G, uvs(p.CHITIN, .02 + .96 * a[None] / TAU, .55 + .4 * k[:, None]), G - H[:, None], "jaw")
for sx in (1, -1): jaw([(sx * .040, .072, Z + .022), (sx * .068, .108, Z + .032), (sx * .074, .160, Z + .044), (sx * .058, .2200, Z + .056)], .0135); jaw([(sx * .073, .142, Z + .040), (sx * .062, .160, Z + .044), (sx * .048, .166, Z + .047)], .0058, 8)
turned_([(.0300, Z + .068), (.0330, Z + .074), (.0300, Z + .084), (.0190, Z + .092), (.0150, Z + .098), (.0170, Z + .102), (.0140, Z + .108), (.0060, Z + .122), (0, Z + .130)], p.CHITIN, seg=8, faces=True, twist=math.pi / 8)
join("amberhammer_n", "hammer", "resin_soft/glb/hammer.glb", dict(BRONZE=gp.M1, GOLD=gp.S1, CORD=gp.S3, LIGHT=gp.S5))
