"""python kit3/graft_tex.py <set>: the chest's textures of a finished set squeezed into the upper four fifths, a strip of new cloth, trim and
charms painted below. ../<set>/tex_src/chest -> ../<set>_soft/tex_src/chest. The strip's places are in graft_places.py."""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ME)
from paint3 import *  # noqa
from PIL import Image
import graft_places as g


def foliage(A, r, seed, cols, nx=6, ny=8, most=.80):
    """overlapping leaves, tips down (v = 0): a pointed outline with teeth, a pale middle rib and side veins; each leaf in a tone of its own"""
    h, w, yy, xx, u, v = size(r); rng = np.random.default_rng(seed); T, X, Y = rng.random(4096), rng.normal(size=4096), rng.normal(size=4096); C, ht, ro = np.zeros((h, w, 3)), np.zeros((h, w)), np.full((h, w), .8); C[:] = np.array(cols[0][0]) / 255 * .5; fine = noise(h, w, 2, 5, seed + 2)
    for row in range(-1, int(ny) + 2):                                      # from the hem up, so that a higher row lies over the lower one
        for odd in (0, 1):
            t = v * ny - row - .5 * odd; a = u * nx + .5 * odd + .25 * (row % 2); i = np.floor(a).astype(int); k = (i * 131 + row * 37 + odd * 911) % 4096; x = (a - i - .5) * 2 + .12 * X[k] - .22 * Y[k] * (t - .8); y = (t + .10 * Y[k]) / 1.65
            wide = .92 * np.sin(np.pi * np.clip(y, 0, 1) ** .72) ** .8 * (1 + .13 * np.sin(y * 34)); m = (y > 0) & (y < 1) & (np.abs(x) < wide); d = np.where(m, 1 - np.abs(x) / np.maximum(wide, .02), 0); rib = np.exp(-(x / .055) ** 2); vein = np.exp(-((((y * 7 - np.abs(x) * 1.7) % 1) - .5) / .09) ** 2) * (1 - rib) * smooth(d, 0, .3)
            tone = T[k]; q = np.clip(.42 + .34 * (tone - .5) + .10 * fine + .16 * (1 - y), 0, 1); c = np.where((T[(k * 7 + 3) % 4096] > most)[..., None], ramp(q, list(cols[1])), ramp(q, list(cols[0]))) * (.42 + .58 * smooth(d, 0, .22) * smooth(1 - y, .02, .45))[..., None] * (1 + .30 * rib + .12 * vein)[..., None]
            C, ht, ro = np.where(m[..., None], c, C), np.where(m, 2.2 * smooth(d, 0, .4) + 1.0 * rib - .5 * vein + 1.2 * (1 - y), ht), np.where(m, .62 + .12 * fine, ro)
    A.set(r, np.clip(C, 0, 1), ht, np.clip(ro, .3, .95))


def coat(A, r, seed, cols, nx=9, ny=8):
    """a wild animal's fur: locks in rows, their tips lighter and frayed, hairs along each"""
    h, w, yy, xx, u, v = size(r); rng = np.random.default_rng(seed); T, X = rng.random(4096), rng.normal(size=4096); hair, frizz, big = noise(h, w, 9, 1.0, seed), noise(h, w, 5, 2.2, seed + 1), noise(h, w, 70, 60, seed + 2); C, ht = np.zeros((h, w, 3)), np.zeros((h, w)); C[:] = np.array(cols[0]) / 255 * .6
    for row in range(-1, int(ny) + 2):
        for odd in (0, 1):
            t = v * ny - row - .5 * odd; a = u * nx + .5 * odd + .3 * (row % 3); i = np.floor(a).astype(int); k = (i * 131 + row * 37 + odd * 911) % 4096; x = (a - i - .5) * 2 + .45 * X[k] * (t - .9) * .5; y = (t + .30 * T[(k + 9) % 4096]) / 1.9; m = (y > 0) & (y < 1) & (np.abs(x) < 1.05 * np.clip(y, 0, 1) ** .55 + .20 * frizz)
            q = np.clip(.40 + .20 * (T[k] - .5) + .07 * hair + .08 * frizz + .12 * big + .30 * (1 - y) - .12 * np.abs(x), 0, 1); C, ht = np.where(m[..., None], ramp(q, list(cols)) * (.60 + .40 * smooth(1 - y, .05, .55))[..., None], C), np.where(m, 1.1 * hair + 1.6 * (1 - np.abs(x)) + .8 * (1 - y), ht)
    A.set(r, np.clip(C, 0, 1), ht, .90)


s = sys.argv[1]; src, out = (os.path.join(ME, "..", d, "tex_src", "chest") for d in (s, s + "_soft")); os.makedirs(out, exist_ok=True); A, E = Atlas(), np.zeros((1024, 1024, 3), np.float32)
SUN = (2.4, 1.10, .22); CYAN = (.20, 1.25, 1.35)
if s == "noon_lion": cloth(A, g.M1, [(84, 14, 12), (134, 26, 20), (176, 44, 32), (214, 86, 62)], 10, 4.6, dirt=.15, fold=.07, border=[((222, 170, 78), .040, .085), ((222, 170, 78), .110, .125), ((222, 170, 78), .150, .160)]); cloth(A, g.M2, [(84, 14, 12), (134, 26, 20), (176, 44, 32), (214, 86, 62)], 20, 4.6); rim(A, g.S1); metal(A, g.S2, 30, .1, .1); hide(A, g.S3, 40, stitch=True); glow(A, g.S5, E, SUN, 1.4, (1, .72, .30), True)
elif s == "greenwood": foliage(A, g.M1, 10, ([(22, 34, 14), (38, 56, 24), (56, 76, 34), (86, 102, 52)], [(50, 36, 20), (84, 58, 30), (116, 82, 44), (148, 112, 66)]), 4.0, 4.4, .90); foliage(A, g.M2, 20, ([(50, 36, 20), (84, 58, 30), (116, 82, 44), (148, 112, 66)], [(22, 34, 14), (38, 56, 24), (56, 76, 34), (86, 102, 52)]), 2.4, 4.6, .60); rim(A, g.S1, [(74, 52, 30), (118, 88, 54), (160, 126, 84), (196, 166, 122)], .8); bone(A, g.S2, 30, ((96, 58, 26), (140, 90, 42), (178, 124, 64), (206, 160, 96))); hide(A, g.S3, 40, stitch=True); pelt(A, g.S5, 50, ((40, 62, 22), (70, 100, 36), (108, 138, 56), (156, 178, 92)))
elif s == "wolfskin": hide(A, g.M1, 10, [(58, 36, 22), (98, 62, 38), (134, 90, 56), (168, 122, 80)], stitch=True); coat(A, g.M2, 20, [(52, 50, 48), (76, 73, 70), (98, 94, 90), (126, 121, 114)]); rim(A, g.S1, [(60, 48, 36), (104, 86, 66), (150, 128, 100), (190, 170, 140)], .7); bone(A, g.S2, 30); hide(A, g.S3, 40); pelt(A, g.S5, 50, ((150, 142, 130), (190, 182, 170), (220, 214, 204), (242, 238, 230)))
elif s in ("harvest", "copperwarden"):
    L, C = {"harvest": ([(62, 38, 24), (98, 62, 40), (130, 84, 54), (160, 110, 74)], [(150, 138, 112), (180, 168, 140), (200, 188, 160), (218, 208, 182)]), "copperwarden": ([(46, 35, 28), (72, 56, 46), (96, 76, 62), (124, 100, 82)], [(98, 114, 130), (126, 144, 160), (146, 163, 177), (168, 184, 196)])}[s]
    hide(A, g.M1, 10, L, stitch=True); cloth(A, g.M2, C, 20, 3.6, dirt=.30, fold=.05, border=[(L[1], .020, .040)]); rim(A, g.S1, [(70, 50, 30), (120, 86, 50), (160, 120, 72), (200, 160, 104)] if s == "harvest" else [(96, 46, 24), (150, 76, 40), (196, 108, 62), (226, 150, 100)], .8); hide(A, g.S2, 30, L); hide(A, g.S3, 40, [tuple(int(x * .75) for x in c) for c in L]); hide(A, g.S5, 50, L)
elif s == "sporecap": cloth(A, g.M1, [(142, 134, 116), (170, 162, 143), (190, 182, 163), (208, 201, 183)], 10, 3.2, dirt=.30, fold=.05, border=[((92, 196, 200), .035, .060), ((92, 196, 200), .085, .095)]); h, w, yy, xx, u, v = size(g.M1); emit(g.M1, E, np.array(CYAN) * (.55 * ((v > .035) & (v < .060)) + .35 * ((v > .085) & (v < .095)))[..., None]); cloth(A, g.M2, [(92, 86, 74), (146, 138, 120), (186, 178, 158), (216, 210, 192)], 20, 4.6); rim(A, g.S1, [(74, 52, 36), (112, 80, 54), (150, 112, 78), (186, 150, 112)], .8); bone(A, g.S2, 30, ((150, 140, 120), (190, 182, 160), (216, 210, 192), (238, 234, 222))); hide(A, g.S3, 40); glow(A, g.S5, E, CYAN, 1.3, (.62, .96, .98), True)
tmp = os.path.join(ME, "..", s + "_soft", "work", "strip"); os.makedirs(tmp, exist_ok=True); A.save(tmp, 1.9); cut = int(round(2048 * (1 - g.H)))
for f in ("base_color", "normal", "metallic", "roughness"):
    a, b = Image.open(os.path.join(src, f + ".png")).convert("RGB"), Image.open(os.path.join(tmp, f + ".png")).convert("RGB").resize((2048, 2048)); c = Image.new("RGB", (2048, 2048)); c.paste(a.resize((2048, cut), Image.LANCZOS), (0, 0)); c.paste(b.crop((0, cut, 2048, 2048)), (0, cut)); c.save(os.path.join(out, f + ".png"))
e = np.zeros((1024, 1024, 3), np.float32); h = 1024 - int(round(1024 * g.H)); p = os.path.join(src, "emissive_linear.npy")
if os.path.exists(p):                                                # rows run upwards, as in Blender
    o = np.load(p); n = o.shape[0]; o = o.reshape(n, 2, n // 2, 2, 3).mean((1, 3)) if n == 2048 and False else o[::n // 1024, ::n // 1024]; e[1024 - h:] = o[np.linspace(0, 1023, h).astype(int)]
e[:1024 - h] = E[:1024 - h]; np.save(os.path.join(out, "emissive_linear.npy"), e.astype(np.float32)); print("GRAFT textures", s)
