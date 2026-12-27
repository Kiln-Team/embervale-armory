"""numpy: the painters of the zone 3 sets. A = Atlas(); each paints one place r; glows go into E, linear, 1024 x 1024 x 3."""
import os, sys
KIT = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [KIT, os.path.join(KIT, "..", "harvest")]
from kit_paint import *  # noqa
from types import SimpleNamespace as NS
import places
BRONZE = [(38, 27, 16), (84, 60, 32), (134, 98, 52), (186, 146, 84)]; PATINA = [(34, 52, 44), (62, 92, 76), (104, 134, 110), (146, 168, 140)]
GOLD = [(92, 62, 24), (156, 112, 44), (208, 162, 76), (240, 206, 128)]; LEATHER = [(34, 22, 15), (62, 41, 27), (92, 62, 41), (124, 88, 60)]


def start(folder, piece): return Atlas(), np.zeros((1024, 1024, 3), np.float32), NS(**places.of(piece)), os.path.join(folder, "tex_src", piece)


def finish(A, E, out, name): A.save(out, 1.9); np.save(os.path.join(out, "emissive_linear.npy"), E); print("TEX", name, "ok")


def metal(A, r, seed, wide=.30, tall=.30, cols=BRONZE, patina=PATINA, green=.7, dents=1.0, lines=(), rough=.38):
    """beaten metal; wide, tall = the metres it covers; patina in the grooves and along the lower edge (v = 0)"""
    h, w, yy, xx, u, v = size(r); px, py = w / wide, h / tall; n = lambda s, k, a=1.0: noise(h, w, max(s * py, .5), max(s * a * px, .5), seed + k); big, mid, fine, dent = n(.018, 0), n(.0036, 1), n(.0007, 2), n(.0034, 3); pits = smooth(n(.0010, 4), 1.6, 2.4)
    grv = sum((np.exp(-((u - .5 - s) * wide / .0018) ** 2) for s in lines), np.zeros((h, w))); c = ramp(.50 + .13 * big + .07 * mid + .03 * fine + .12 * (v - .5), cols)
    g = np.clip(.9 * grv + .85 * smooth(v * tall + .004 * mid, .014, .001) + .75 * smooth(.6 * big + .5 * mid, .5, 1.4) + .7 * pits, 0, 1) * np.clip(.75 + .25 * fine, 0, 1) * green
    scr = smooth(n(.0003, 5, 24) + .3 * mid, 2.3, 3.2); c = c * (1 - .3 * scr)[..., None] + np.array(cols[-1]) / 255 * 1.1 * (.3 * scr)[..., None]
    A.set(r, c * (1 - .82 * g)[..., None] + ramp(.5 + .2 * mid + .12 * fine, patina) * (.82 * g)[..., None], 1.0 * dents * dent - 3 * grv - .8 * pits, np.clip(rough + .05 * mid + .45 * g, .2, .95), 1 - .85 * g)


def rim(A, r, cols=GOLD, rough=.36): c, n = streaks(r, cols, 40, 3, 10, .22); A.set(r, c, .5 * n, rough, .95)


def cloth(A, r, cols, seed, pitch=5.0, dirt=.45, fold=0.0, border=None, stripes=None):
    """woven cloth; border = (colour, from, to in v) woven bands; stripes = the same in u"""
    c, ht = weave(r, cols, pitch, seed, .32, .62); h, w, yy, xx, u, v = size(r); d = smooth(v, .22, 0) * np.clip(.6 + .5 * noise(h, w, 20, 20, seed + 7), 0, 1)
    for x, L in ((v, border or ()), (u, stripes or ())):
        for col, a, b in L: k = ((x > a) & (x < b)) * (.75 + .25 * np.clip(ht, 0, 1)); c = c * (1 - k)[..., None] + np.array(col) / 255 * (.7 + .3 * ht)[..., None] * k[..., None]
    if fold: c = c * (1 + fold * noise(h, w, 60, 14, seed + 9))[..., None]
    A.set(r, c * (1 - dirt * d)[..., None], ht * .5, .9)


def hide(A, r, seed, cols=LEATHER, grain=.8, stitch=False):
    c, ht, ro = leather(r, cols, seed, grain); h, w, yy, xx, u, v = size(r)
    if stitch:
        for x in (.1, .9): c, ht = seam(c, ht, (u - x) * w, along=yy, pitch=15, width=2.0)
    A.set(r, c, ht, ro)


def glow(A, r, E, col, power=1.6, base=(.7, .9, .8), even=False):
    """light: brighter in the middle across v, in uneven grains; even: a lump, brighter in its middle"""
    h, w, yy, xx, u, v = size(r); g = noise(h, w, 2.5, 5, 90); body = np.exp(-(((u - .5) / .36) ** 2 + ((v - .5) / .36) ** 2)) * 1.1 + .25 if even else np.exp(-((v - .5) / .34) ** 2); k = np.clip(.75 + .3 * noise(h, w, 9, 24, 91), .3, 1.5) * body
    A.set(r, np.array(base) * (.55 + .45 * np.clip(k, 0, 1))[..., None], .5 * g, .5); emit(r, E, np.array(col) * power * (k * (1 + .2 * np.clip(g, -1, 2)))[..., None])


def emit(r, E, e): ys, xs = [slice(s.start // 2, s.stop // 2) for s in box(r)]; e = e[::2, ::2]; E[ys, xs] = e[: ys.stop - ys.start, : xs.stop - xs.start]


def bone(A, r, seed, cols=((96, 74, 46), (160, 134, 92), (212, 188, 142), (238, 222, 184)), along=True):
    """fossil bone, v = 1 at its root: long cracks, brown in the pores, a worn pale tip"""
    h, w, yy, xx, u, v = size(r); cr = np.exp(-(noise(h, w, 60, 5, seed) / .07) ** 2) * smooth(noise(h, w, 30, 20, seed + 1), -.3, .8); n = noise(h, w, 26, 3, seed + 2); big = noise(h, w, 50, 40, seed + 3); pore = smooth(noise(h, w, 2.2, 1.6, seed + 4), 1.3, 2.3)
    c = ramp(.52 + .10 * n + .14 * big - .22 * smooth(v, .6, 1) + .12 * smooth(v, .35, 0), list(cols)) * (1 - .55 * cr - .35 * pore)[..., None]; A.set(r, c, .6 * n - 1.6 * cr - pore, np.clip(.62 + .1 * big, .4, .9))


def shell(A, r, E, seed, power=1.0, light=(.18, 1.0, .62), ribs=48, W=2.15, turns=3.2):
    """the fossil of a coiled shell, v = 1 at its mouth, u round the whorl: ribbed limestone broken open over mother-of-pearl, light in the sutures.
    The whorl gets thinner inwards, so the noise runs along v in the measure of its middle"""
    h, w, yy, xx, u, v = size(r); n, big, fine = noise(h, w, 4, 11, seed), noise(h, w, 15, 44, seed + 1), noise(h, w, .8, 2.0, seed + 2); wob = .10 * np.sin(u * TAU_ * 2 + 1) + .05 * n
    rb = np.abs(np.sin(np.pi * (v * ribs + wob))) ** .7; sut = np.exp(-((((v * ribs / 2 + .5 * wob + .16 * np.sin(u * TAU_ * 6)) % 1) - .5) / .10) ** 2); open_ = smooth(big + .5 * n, .0, .5)
    t = np.clip(.5 + .22 * big + .30 * np.sin(v * 26 + 1.5 * big + u * 5), 0, 1); pearl = ramp(t, [(22, 84, 78), (30, 140, 92), (140, 178, 70), (214, 148, 56), (190, 70, 50)]); stone = ramp(.50 + .12 * n + .10 * fine + .1 * big + .18 * (rb - .6), [(98, 82, 56), (150, 132, 98), (200, 182, 142), (228, 214, 180)]); edge = np.exp(-((big + .5 * n - .1) / .16) ** 2)
    c = (stone * (.62 + .38 * rb)[..., None] * (1 - open_)[..., None] + pearl * (.7 + .3 * rb)[..., None] * open_[..., None]) * (1 - .35 * edge - .3 * sut * open_)[..., None]; A.set(r, c, 4.5 * rb + 1.4 * (1 - open_) + .5 * n * (1 - open_) - 1.0 * sut * open_, np.clip(.78 - .54 * open_ + .05 * n, .15, .95), .3 * open_)
    emit(r, E, np.array(light) * power * (sut * open_ * np.clip(.7 + .4 * big, .1, 1.4))[..., None])


TAU_ = 2 * np.pi


def plume(A, r, seed, cols, tip=None, bars=0, barcol=(30, 22, 18)):
    """one feather over the whole place: v = 1 at the root, the quill at u = .5, barbs that slant to the tip; tip: another colour at the end"""
    h, w, yy, xx, u, v = size(r); d = np.abs(u - .5) * 2; s = v * h / 7.0 + d * w * .5 / 7.0; barb = .5 + .5 * np.sin(TAU_ * s + .8 * noise(h, w, 12, 12, seed)); n, big = noise(h, w, 3, 8, seed + 1), noise(h, w, 40, 30, seed + 2); quill = np.exp(-(d / .045) ** 2)
    split = smooth(noise(h, w, 2.4, 200, seed + 3) + 1.1 * d, 2.1, 2.7); c = ramp(.45 + .16 * big + .10 * n + .14 * (1 - d), cols)
    if tip is not None: k = smooth(v + .06 * n + .04 * big, .42, .16); c = c * (1 - k)[..., None] + ramp(.5 + .14 * n, tip) * k[..., None]
    if bars: b = smooth(np.sin(TAU_ * (v * bars + .25 * d ** 2) + .4 * n), .45, .8); c = c * (1 - .85 * b)[..., None] + np.array(barcol) / 255 * (.85 * b)[..., None]
    c = c * (.62 + .38 * barb)[..., None] * (1 - .7 * split)[..., None]; c = c * (1 - quill)[..., None] + np.array([.62, .54, .42]) * quill[..., None]; A.set(r, c, .8 * barb + 2.2 * quill - 1.2 * split, .78 - .10 * barb)


def dark(A, r): A.set(r, np.array([.016, .013, .011]), 0, .95)


def straw(A, r, E_=None, seed=1, length=.50, plait=.0135, radius=None, cols=((92, 70, 38), (150, 120, 70), (196, 164, 104), (222, 196, 140), (238, 218, 170))):
    """plaited straw sewn round and round: v runs along the hat's profile (1 = the crown's middle), length = the profile's metres, radius(v) = how far out"""
    h, w, yy, xx, u, v = size(r); rng = np.random.default_rng(seed); s = (1 - v) * length; row = np.floor(s / plait + u).astype(int); f = s / plait + u - row; rad = radius(1 - v) if radius else np.full_like(v, .15)
    line_r = rad[:, :1]; count = np.maximum(np.round(TAU_ * line_r / .0125), 6); half = f < .5; g = np.where(half, f * 2, (1 - f) * 2); q = u * count + rng.random(4000)[row % 4000] + np.where(half, 0, .5) + g * .85; k = np.floor(q); fq = q - k
    stalk = 1 - np.abs(fq * 2 - 1) ** 3; sid = ((k * 7919 + row * 104729 + half * 15485863).astype(np.int64)) % 100003; tone = rng.random(100003)[sid]; fib = noise(h, w, .6, 6, seed + 1); big = noise(h, w, 26, 60, seed + 2); edge = np.minimum(f, 1 - f)
    c = ramp(.22 + .60 * tone + .06 * fib, list(cols)) * ((.55 + .45 * smooth(stalk, .05, .8)) * (.64 + .36 * smooth(edge, 0, .10)))[..., None]; d = np.clip(.5 + .35 * big, 0, 1); A.set(r, c * (1 - .22 * d)[..., None], (stalk * .8 + .5 * (1 - (np.abs(f - .5) * 2) ** 4) + .1 * fib) * 1.35, .74 + .1 * d)


ICE = [(16, 46, 84), (52, 118, 168), (142, 200, 226), (226, 243, 249)]


def ice(A, r, E, seed, light=(.10, .55, 1.35), power=1.0, cols=ICE, frost=.5, deep=.55, base=None):
    """clear ice: v = 1 at its root, deep blue and lit from within; pale and frosted at the tip; white breaks through it"""
    h, w, yy, xx, u, v = size(r); big, mid, fine = noise(h, w, 60, 40, seed), noise(h, w, 16, 9, seed + 1), noise(h, w, 1.4, 1.4, seed + 2); br = np.exp(-(noise(h, w, 34, 22, seed + 3) / .035) ** 2) * smooth(noise(h, w, 40, 40, seed + 4), -.2, .9); br2 = np.exp(-(noise(h, w, 70, 12, seed + 5) / .03) ** 2) * smooth(noise(h, w, 30, 50, seed + 6), .2, 1.1)
    c = ramp(np.clip(.78 - deep * v + .12 * big + .07 * mid, 0, 1), list(cols)); k = np.clip(.75 * br + .6 * br2, 0, 1); f = np.clip(smooth(v + .10 * mid, .42, .05) * .8 + smooth(big + .5 * fine, .9, 1.9) * .6, 0, 1) * frost
    c = c * (1 - .7 * k)[..., None] + np.array([.90, .97, 1.0]) * (.7 * k)[..., None]; c = c * (1 - f)[..., None] + np.array([.88, .94, .97]) * f[..., None]; A.set(r, c, .5 * mid + 1.1 * k + .7 * f * fine, np.clip(.16 + .5 * f + .2 * k, .08, .9), 0.0)
    emit(r, E, np.array(light) * power * (smooth(v + .12 * big, .45, 1.05) * np.clip(.65 + .35 * mid + .5 * k, .1, 1.6) + .05 + .10 * k)[..., None])


def pelt(A, r, seed, cols=((150, 150, 150), (200, 200, 198), (232, 232, 230), (250, 250, 248)), root=.30):
    """one tuft of fur over the whole place: hairs along v, darker at the root (v = 1)"""
    h, w, yy, xx, u, v = size(r); n, m, big = noise(h, w, 26, 1.1, seed), noise(h, w, 60, 3.4, seed + 1), noise(h, w, 40, 30, seed + 2); c = ramp(np.clip(.62 + .16 * n + .14 * m + .06 * big - root * smooth(v, .55, 1.0), 0, 1), list(cols)); A.set(r, c, 1.1 * n + .9 * m, .88)


def obsidian(A, r, E, seed, light=(.62, .12, 1.55), power=1.0, cols=((13, 11, 19), (30, 25, 44), (62, 50, 92), (124, 104, 170)), veins=.55):
    """volcanic glass: black, a violet sheen in it, the ripples that run out from every blow, light in its deepest breaks"""
    h, w, yy, xx, u, v = size(r); rng = np.random.default_rng(seed); big, mid, fine = noise(h, w, 70, 50, seed), noise(h, w, 18, 12, seed + 1), noise(h, w, 1.6, 1.6, seed + 2); near = np.full((h, w), 1e9); rip = np.zeros((h, w)); s = min(h, w)
    for _ in range(14): cy, cx = rng.uniform(-.1, 1.1) * h, rng.uniform(-.1, 1.1) * w; d = np.hypot(yy - yy.min() - cy, xx - xx.min() - cx) / s; m = d < near; rip = np.where(m, np.sin(d * 42 + 1.2 * mid) * np.exp(-d * 2.2), rip); near = np.minimum(near, d)
    c = ramp(np.clip(.30 + .17 * big + .10 * rip + .05 * mid, 0, 1), list(cols)); sheen = smooth(big + .7 * rip, .5, 1.7); c = c * (1 - .5 * sheen)[..., None] + np.array([.30, .20, .50]) * (.5 * sheen)[..., None]
    k = np.exp(-(noise(h, w, 46, 34, seed + 5) / .030) ** 2) * smooth(noise(h, w, 50, 50, seed + 6), .1, 1.0) * veins; c = c * (1 - .8 * k)[..., None] + np.array([.72, .50, 1.0]) * (.8 * k)[..., None]
    A.set(r, c, 1.0 * rip - .7 * k, np.clip(.20 + .06 * mid + .05 * np.abs(fine), .06, .4), 0.0); emit(r, E, np.array(light) * power * (1.1 * k + .10 * smooth(v + .1 * big, .75, 1.05))[..., None])


NORTH = [(.10, 1.25, .55), (.08, 1.05, .95), (.18, .55, 1.35), (.75, .22, 1.35)]


def north(u, v, h, w, seed, streak=3.0):
    """the northern light over u, v: green below (v = 1), violet above, folds that run along v -> colour (linear), strength"""
    t = np.clip((1 - v) * 1.02 + .10 * noise(h, w, 90, 60, seed), 0, 1) * (len(NORTH) - 1); i = np.clip(t.astype(int), 0, len(NORTH) - 2); f = (t - i)[..., None]; C = np.array(NORTH); c = C[i] * (1 - f) + C[i + 1] * f
    return c, np.clip(.55 + .30 * noise(h, w, 200, streak * 4, seed + 1) + .28 * noise(h, w, 120, streak, seed + 2), .06, 1.5)


def aurora(A, r, E, seed, power=1.2):
    """a curtain of northern light, nothing but light"""
    h, w, yy, xx, u, v = size(r); c, k = north(u, v, h, w, seed); k = k * (.35 + .65 * smooth(v, .02, .55)); g = c / c.max(-1, keepdims=True); A.set(r, .25 + .65 * np.clip(g * (.5 + .5 * k)[..., None], 0, 1), .3 * k, .45); emit(r, E, c * (power * k)[..., None])


def lit_cloth(A, r, E, cols, seed, pitch=4.4, power=.5, border=None, low=0.0):
    """woven cloth with the northern light in its threads; low = only below that v from the hem (0 = all over)"""
    cloth(A, r, cols, seed, pitch, dirt=.1, fold=.06, border=border); h, w, yy, xx, u, v = size(r); c, k = north(u, 1 - v, h, w, seed + 3, 5.0); m = smooth(noise(h, w, 80, 26, seed + 5), -.3, 1.2) * (smooth(v, low, low * .25) if low else 1); ys, xs = box(r); q = (.45 * m * np.clip(k, 0, 1))[..., None]; A.base[ys, xs] = A.base[ys, xs] * (1 - q) + np.clip(c / c.max(-1, keepdims=True), 0, 1) * q; emit(r, E, c * (power * k * m)[..., None])


def rose(n=8):
    """the eight-petalled rose of the mitten knitters, 17 x 17 stitches"""
    y, x = np.mgrid[-n:n + 1, -n:n + 1]; a, b = np.maximum(np.abs(x), np.abs(y)), np.minimum(np.abs(x), np.abs(y)); return ((a <= 7) & (b >= 1) & (a - b >= 1) & (a + b <= 11)).astype(int)


def knit_chart(wide=20):
    """rows of roses, zigzags and dots, a repeat of wide x 36 stitches: 0 the ground, 1 the pattern, 2 the third yarn"""
    C = np.zeros((36, wide), int); r = rose(); x0 = (wide - 17) // 2; C[1:18, x0:x0 + 17] = r; C[9, x0 + 8] = 2; C[8:11, 0] = 2; C[9, [1, wide - 1]] = 2; C[19] = 1; C[21, ::2] = 2; C[23] = 1
    for i in range(wide): k = abs((i % 10) - 5); C[25 + k, i] = 1; C[26 + k, i] = 1
    C[25, ::10] = 2; C[33] = 1; C[35, 1::2] = 2; return C


def knit(A, r, yarns, seed, nx, ny, chart=None, dirt=.2, shift=0):
    """stocking stitch: nx stitches across the place, ny rows; yarns = three colours; chart = which yarn each stitch takes (None = plain ribs of the first)"""
    h, w, yy, xx, u, v = size(r); a, b = u * nx, (1 - v) * ny; i = np.floor(a).astype(int); f = a - i; arm = np.abs(f - .5) * 2; b2 = b + .55 * (1 - arm); j = np.floor(b2).astype(int); g = b2 - j; leg = np.exp(-((f - np.where(f < .5, .27, .73)) / .17) ** 2); ht = leg * (.55 + .45 * np.sin(np.pi * g)); ply = .5 + .5 * np.sin((g * 2.2 + np.where(f < .5, f, 1 - f) * 3) * TAU_)
    k = np.zeros((h, w), int) if chart is None else chart[(j + shift) % chart.shape[0], i % chart.shape[1]]; Y = np.array(yarns, float) / 255; rng = np.random.default_rng(seed); tone = 1 + .10 * (rng.random(9973)[(i * 131 + j * 17) % 9973] - .5) + .05 * noise(h, w, 60, 60, seed); d = smooth(v, .2, 0) * dirt
    c = Y[k] * (tone * (.36 + .64 * ht) * (.90 + .10 * ply))[..., None]; A.set(r, c * (1 - d)[..., None], 2.2 * ht + .25 * ply, .92)


# ---------------------------------------------------------------- the sea (zone 6)
def nacre(A, r, seed, cols=((108, 150, 156), (188, 212, 206), (238, 230, 218), (236, 198, 204), (178, 186, 226), (150, 206, 198)), bands=26, crust=.0, E=None, light=(.2, 1.0, .9), power=.0):
    """mother-of-pearl: v = 1 at the hinge; the colours wander over it, fine lines of growth, crust: a rough green-brown edge"""
    h, w, yy, xx, u, v = size(r); big, mid, fine = noise(h, w, 70, 60, seed), noise(h, w, 20, 14, seed + 1), noise(h, w, 1.2, 1.2, seed + 2); t = np.clip(.5 + .26 * big + .10 * mid + .22 * np.sin(v * 9 + 1.6 * big + u * 4), 0, 1); c = ramp(t, list(cols)); g = np.abs(np.sin(np.pi * (v * bands + .25 * mid))) ** .35
    c = c * (.80 + .20 * g)[..., None]; k = smooth(v + .05 * mid + .04 * big, .26, .02) * crust; c = c * (1 - k)[..., None] + ramp(.5 + .2 * mid + .1 * fine, [(48, 52, 40), (92, 90, 66), (142, 132, 100), (186, 176, 144)]) * k[..., None]; A.set(r, c, .9 * g + 1.4 * k * mid, np.clip(.20 + .05 * mid + .55 * k, .1, .9), .28 * (1 - k))
    if E is not None and power: emit(r, E, np.array(light) * power * (smooth(v, .55, 1.0) * (.5 + .5 * g))[..., None])


def coral_(A, r, E, seed, cols=((96, 20, 24), (176, 44, 40), (226, 92, 66), (250, 176, 140)), light=(1.3, .35, .16), power=.35):
    """coral: v = 1 at the root, pale growing tips, a skin of tiny cups"""
    h, w, yy, xx, u, v = size(r); big, cup = noise(h, w, 34, 30, seed), noise(h, w, 2.6, 2.6, seed + 1); k = smooth(cup, .7, 1.7); c = ramp(np.clip(.40 + .10 * big + .42 * smooth(v, .32, .02) - .12 * smooth(v, .7, 1), 0, 1), list(cols)); c = c * (1 - .30 * k)[..., None]; A.set(r, c, .5 * cup - 1.6 * k, .72)
    emit(r, E, np.array(light) * power * (smooth(v, .20, .02) + .10)[..., None])


def scales(A, r, seed, cols, nx=14, ny=20, sheen=(.30, .62, .70), E=None, light=None, lights=(), power=1.0, rough=.30, metal_=.15):
    """the skin of a fish: scales in rows, the free edge down (v = 0), light catching their middles; lights = rows of glowing spots at these u"""
    h, w, yy, xx, u, v = size(r); b = (1 - v) * ny; near = np.full((h, w), -1.0); tone = np.zeros((h, w)); rng = np.random.default_rng(seed); T = rng.random(4096)
    for dj in (1, 0):                                               # the row above lies over the one below
        j = np.floor(b) - dj; a = u * nx + .5 * (j % 2); i = np.floor(a); x, y = (a - i - .5) * 2, b - j; d = np.where(y < 1, np.abs(x) * .98, np.hypot(x, (y - 1) * 1.0)); m = (d < 1) if dj else (near < 0); s = 1 - d; near = np.where(m, s, near) if dj == 0 else np.where(m, s, near); tone = np.where(m, T[((i * 131 + j * 37) % 4096).astype(int)], tone)
        if dj == 1: grown = np.where(m, y / 2, 0)
        else: grown = np.where(m, y / 2, grown)
    big, fine = noise(h, w, 60, 50, seed + 1), noise(h, w, 1.5, 4, seed + 2); e = smooth(near, 0, .22); c = ramp(np.clip(.34 + .20 * (tone - .5) + .16 * big + .30 * grown + .04 * fine, 0, 1), list(cols)) * (.34 + .66 * e)[..., None]; q = smooth(big + 1.2 * grown, .5, 1.6) * .35 * e; c = c * (1 - q)[..., None] + np.array(sheen) * q[..., None]; A.set(r, c, 2.6 * e + 1.0 * grown, np.clip(rough + .25 * (1 - e), .1, .9), metal_ * e)
    if E is not None and lights:
        g = sum(np.exp(-(((u - x) * w) ** 2 + (((v * 11) % 1 - .5) * h / 11) ** 2) / (.011 * w + 3) ** 2 / 2) for x in lights); ys, xs = box(r); q = np.clip(g, 0, 1)[..., None]; A.base[ys, xs] = A.base[ys, xs] * (1 - q) + np.clip(np.array(light) / max(light), 0, 1) * .8 * q + .15 * q; emit(r, E, np.array(light) * power * g[..., None])


def jelly(A, r, E, seed, inner=(1.25, .30, .85), outer=(.14, .95, 1.25), power=1.0, canals=16, body=.55, bright=.9):
    """the body of a jellyfish: v = 1 in its middle (rose), 0 at the hem (cyan); canals run out, cells of light at the hem"""
    h, w, yy, xx, u, v = size(r); big, mid = noise(h, w, 60, 50, seed), noise(h, w, 12, 7, seed + 1); f = smooth(v + .08 * big, .18, .85)[..., None]; col = np.array(outer) * (1 - f) + np.array(inner) * f; ca = np.exp(-(((u * canals + .10 * mid) % 1 - .5) / .085) ** 2) * smooth(v, .02, .2); spots = smooth(mid + .4 * big, .7, 1.5) * .5; hem = np.exp(-((v - .035) / .025) ** 2) * (.55 + .45 * np.cos(u * canals * 3 * TAU_)); k = np.clip(.30 + .14 * big + .75 * ca + spots + 1.2 * hem, .05, 1.9)
    g = col / col.max(-1, keepdims=True); A.set(r, np.clip(g * body + (1 - body) * .55, 0, 1) * np.clip(.45 + .45 * k, 0, 1)[..., None], .8 * ca + .4 * mid, .22); emit(r, E, col * (power * bright * k)[..., None])


def wing(A, r, E, seed, tint=((26, 74, 82), (52, 140, 138), (132, 206, 178), (222, 238, 196)), light=(.25, 1.25, .75), power=.8, cells=1.0):
    """an insect's wing over the whole place: v = 1 at the root; long veins that fan out, cells between them, a dark spot near the tip"""
    h, w, yy, xx, u, v = size(r); rng = np.random.default_rng(seed); big = noise(h, w, 80, 50, seed); s = (u - .5) / (.16 + .84 * np.clip((1 - v) * 1.6, 0, 1) ** .7); long_ = sum(np.exp(-((s - x) * w * .30 / 2.1) ** 2) for x in (-.46, -.34, -.20, -.05, .10, .24, .37, .47)); m = int(90 * cells); py, px = rng.random(m * 4) * h, rng.random(m * 4) * w; d1 = np.full((h, w), 1e9); d2 = d1.copy()
    for a, b in zip(py, px): d = np.hypot((yy - yy.min() - a) * .8, xx - xx.min() - b); d2 = np.where(d < d1, d1, np.minimum(d2, d)); d1 = np.minimum(d1, d)
    cell = np.exp(-((d2 - d1) / 3.0) ** 2) * smooth(v, .95, .75); k = np.clip(long_ + .75 * cell, 0, 1); t = np.clip(.42 + .22 * big + .25 * np.sin(u * 7 + v * 9 + big), 0, 1); c = ramp(t, list(tint)); spot = np.exp(-(((v - .10) / .035) ** 2 + ((u - .74) / .10) ** 2)); c = c * (1 - .72 * k)[..., None] + np.array([.05, .12, .11]) * (.72 * k)[..., None]; c = c * (1 - .9 * spot)[..., None]; A.set(r, c, 1.6 * k, .16 + .2 * k, .15); emit(r, E, np.array(light) * power * (k * (.35 + .65 * smooth(v, .1, .9)) + .07)[..., None])


def bamboo(A, r, seed, cols=((78, 84, 34), (134, 138, 62), (182, 176, 96), (220, 210, 146)), nodes=3):
    """split or whole bamboo, its fibres along v, a pale ring and a dark line at every node"""
    h, w, yy, xx, u, v = size(r); f, big = noise(h, w, 90, 1.6, seed), noise(h, w, 70, 26, seed + 1); q = np.abs((v * nodes) % 1 - .5) * h / nodes; ring_ = np.exp(-(q / 3.0) ** 2); pale = np.exp(-((q - 9) / 6) ** 2); c = ramp(np.clip(.50 + .13 * f + .16 * big, 0, 1), list(cols)); c = c * (1 - .65 * ring_)[..., None]; c = c * (1 - .4 * pale)[..., None] + np.array([.80, .78, .62]) * (.4 * pale)[..., None]; A.set(r, c, .35 * f + 2.0 * pale - 2.5 * ring_, .42 + .06 * f)


# ---------------------------------------------------------------- the endgame
def void(A, r, E, seed, light=(1.35, .86, .26), power=.6, cols=((10, 10, 12), (22, 21, 24), (40, 38, 42), (74, 70, 72)), cracks=1.0, scale=1.0, rough=.42):
    """black plate, brushed and worn at the edges; hair-thin breaks in it with light behind them, dense in places, absent in others"""
    h, w, yy, xx, u, v = size(r); big, mid, fine = noise(h, w, 80, 80, seed), noise(h, w, 16, 16, seed + 1), noise(h, w, 1.2, 9, seed + 2); c = ramp(np.clip(.40 + .14 * big + .08 * mid + .10 * fine, 0, 1), list(cols)); rng = np.random.default_rng(seed); m = max(int(h * w / (46 * scale) ** 2), 6); py, px = rng.random(m) * h, rng.random(m) * w; d1 = np.full((h, w), 1e9); d2 = d1.copy(); y0, x0 = yy - yy.min() + 5 * mid, xx - xx.min() + 5 * noise(h, w, 14, 14, seed + 3)
    for a, b in zip(py, px): d = np.hypot(y0 - a, x0 - b); d2 = np.where(d < d1, d1, np.minimum(d2, d)); d1 = np.minimum(d1, d)
    g = smooth(big + .5 * mid, .35, 1.3) * cracks; k = np.exp(-((d2 - d1) / 1.5) ** 2) * g; halo = np.exp(-((d2 - d1) / 7) ** 2) * g; c = c * (1 - k)[..., None] + np.array([1.0, .82, .46]) * k[..., None]; A.set(r, c, .5 * fine - 2.0 * k, rough + .05 * mid, .55); emit(r, E, np.array(light) * (power * (k * 1.6 + .10 * halo))[..., None])


def porcelain(A, r, E, seed, ink=(38, 74, 150), light=(1.5, 1.02, .38), power=.8, cracks=1.0, paint=1.0, scale=1.0):
    """white glaze with cobalt vines and hair cracks filled with gold that shines a little"""
    h, w, yy, xx, u, v = size(r); big, mid, fine = noise(h, w, 70, 70, seed), noise(h, w, 14, 14, seed + 1), noise(h, w, 2, 2, seed + 2); c = ramp(np.clip(.62 + .10 * big + .05 * mid, 0, 1), [(196, 200, 206), (222, 224, 226), (240, 240, 238), (250, 249, 245)]); y0, x0 = yy - yy.min(), xx - xx.min(); rng = np.random.default_rng(seed); q = np.zeros((h, w)); step = 74 * scale
    for i in range(int(h / step) + 2):                              # vines in rows that wind, leaves by turns, a flower where they turn
        yl = i * step + step * .5; ph = rng.uniform(0, 6.28); line = np.abs(y0 - yl - step * .22 * np.sin(x0 / (step * .42) + ph)); q = np.maximum(q, .85 * np.exp(-(line / (1.5 * scale)) ** 2))
        for j in range(int(w / (step * .33)) + 2):
            xl = j * step * .33 + rng.uniform(-3, 3); yc = yl + step * .22 * np.sin(xl / (step * .42) + ph); s_ = 1 if j % 2 else -1
            if xl - step > w or yc - step > h or yc + step < 0: continue
            y1, y2, x1, x2 = max(int(yc - step * .4), 0), min(int(yc + step * .4), h), max(int(xl - step * .4), 0), min(int(xl + step * .4), w)
            if y1 >= y2 or x1 >= x2: continue
            Y, X = y0[y1:y2, x1:x2] - yc, x0[y1:y2, x1:x2] - xl
            if j % 4 == 0: R, T = np.hypot(X, Y + s_ * step * .13), np.arctan2(Y + s_ * step * .13, X); rr = step * .105 * (1 + .28 * np.cos(5 * T)); m = np.where(R < rr, .55 + .45 * smooth(R / rr, .55, .95), 0) * (R > step * .022)
            else: Yl, Xl = Y + s_ * step * .12, X - step * .05; m = .9 * ((np.abs(Xl + Yl * .4 * s_) / (step * .042)) ** 1.6 + (np.abs(Yl) / (step * .105)) ** 2 < 1)
            q[y1:y2, x1:x2] = np.maximum(q[y1:y2, x1:x2], m)
    q = np.clip(q * (.80 + .16 * mid) * paint * smooth(big, -1.4, .3), 0, 1)[..., None]; c = c * (1 - q) + (np.array(ink) / 255.0 * (1 + .10 * mid[..., None])) * q
    m = max(int(h * w / (92 * scale) ** 2), 5); py, px = rng.random(m) * h, rng.random(m) * w; d1 = np.full((h, w), 1e9); d2 = d1.copy(); yj, xj = y0 + 5 * mid, x0 + 5 * noise(h, w, 14, 14, seed + 3)
    for a, b in zip(py, px): d = np.hypot(yj - a, xj - b); d2 = np.where(d < d1, d1, np.minimum(d2, d)); d1 = np.minimum(d1, d)
    k = np.exp(-((d2 - d1) / (2.0 * scale)) ** 2) * np.clip(smooth(big + .4 * mid, -.6, .4) * cracks, 0, 1); c = c * (1 - k)[..., None] + np.array([.86, .62, .22]) * k[..., None]; A.set(r, c, .25 * mid + 1.2 * k, .14 + .03 * fine + .16 * k, .05 + .85 * k); emit(r, E, np.array(light) * (power * k)[..., None])


def rust(A, r, E, seed, heat=.0, light=(2.2, .62, .10), cols=((24, 22, 22), (46, 42, 40), (78, 72, 68), (134, 126, 118))):
    """hammered old iron: dark, worn bright at its edges, rust in its pits, here and there still hot"""
    h, w, yy, xx, u, v = size(r); big, mid, fine = noise(h, w, 50, 50, seed), noise(h, w, 11, 11, seed + 1), noise(h, w, 1.6, 1.6, seed + 2); ed = np.minimum(np.minimum(u, 1 - u) * w, np.minimum(v, 1 - v) * h); wear = np.exp(-ed / 7.0) * (.6 + .4 * np.clip(mid, -1, 1)); c = ramp(np.clip(.36 + .10 * big + .13 * mid + .06 * fine + .45 * wear, 0, 1), list(cols)); q = np.clip(smooth(big * .7 + mid * .6 + .25 * fine, .55, 1.5), 0, 1); R_ = ramp(np.clip(.5 + .28 * fine + .2 * mid, 0, 1), [(58, 26, 14), (112, 50, 22), (158, 82, 36)]); c = c * (1 - .8 * q[..., None]) + R_ * (.8 * q)[..., None]
    A.set(r, c, 1.5 * mid + .5 * fine - .6 * q, np.clip(.46 + .10 * fine + .32 * q - .18 * wear, .1, 1), .85 * (1 - .75 * q))
    if heat: k = smooth(-big - .4 * mid, .8, 1.8) * heat; emit(r, E, np.array(light) * k[..., None])


def coals(A, r, E, seed, light=(2.6, .74, .10), power=1.0, scale=1.0):
    """a bed of coals: dark lumps, fire in the gaps between them, hotter towards the middle"""
    h, w, yy, xx, u, v = size(r); mid, fine = noise(h, w, 9, 9, seed + 1), noise(h, w, 2, 2, seed + 2); rng = np.random.default_rng(seed); m = max(int(h * w / (15 * scale) ** 2), 14); py, px = rng.random(m) * h, rng.random(m) * w; d1 = np.full((h, w), 1e9); d2 = d1.copy(); y0, x0 = yy - yy.min() + 2.2 * mid, xx - xx.min() + 2.2 * noise(h, w, 9, 9, seed + 3)
    for a, b in zip(py, px): d = np.hypot(y0 - a, x0 - b); d2 = np.where(d < d1, d1, np.minimum(d2, d)); d1 = np.minimum(d1, d)
    e = (d2 - d1) / (6.5 * scale); hot = np.clip(1.15 - 1.1 * np.hypot((u - .5) * 1.7, (v - .5) * 1.7), .25, 1); k = np.clip(np.exp(-e ** 1.3) * (.75 + .5 * hot) + .22 * hot * np.clip(mid, 0, 1), 0, 1); c = ramp(np.clip(k * 1.05 + .04 * fine, 0, 1), [(22, 14, 12), (96, 26, 10), (222, 92, 20), (255, 196, 92)]); A.set(r, c, 2.0 * np.clip(e, 0, 1) + .3 * fine, .85, 0)
    f = np.stack([k ** 1.1, k ** 1.7, k ** 2.6], -1); emit(r, E, np.array(light) * f * power)


def hem(A, r, E, motif, thread, second, light, turn=False, n=4, seed=1, top=.27, power=1.0):
    """a wide embroidered hem over cloth that is painted already. turn: the panel lies on its side in the atlas (soft_panel's turn), its hem at u = 1.
    motif: waves, spears, cells or storm; thread, second: colours of the stitching; light: what glows in it; n: repeats over a panel's width"""
    h, w, yy, xx, u, v = size(r); ys, xs = box(r); a, b = (v, 1 - u) if turn else (u, v); b = b / top; L = (h if turn else w); W = (w if turn else h) * top
    line = lambda d, half: smooth(d, half, half * .45); q = (a * n) % 1; t = np.abs(q - .5) * 2; per = L / n; k2 = W / per * 2           # b runs 0..1 over the band; k2: b to t
    M = np.maximum(line(np.abs(b - .075), .030), np.maximum(line(np.abs(b - .15), .010), line(np.abs(b - .93), .014))); S = np.zeros_like(b); G = np.zeros_like(b)
    if motif == "waves":
        for c_, a_, p_ in ((.34, .085, 0), (.42, .085, .06)): M = np.maximum(M, line(np.abs(b - c_ - a_ * np.sin((a * n + p_) * 6.283)), .022))
        rows = (b - .55) / .13; j = np.floor(rows); qx = ((a * n * 3 + .5 * (j % 2)) % 1 - .5) * 2; d = np.hypot(qx, (rows - j) * 1.0); up = (b > .55) & (b < .90); S = np.where(up, line(np.abs(d - .86), .12), 0)
        d = np.hypot((q - .25) * per, (b - .235) * W) / (per * .055); G = smooth(d, 1.1, .7); M = np.maximum(M, line(np.abs(d - 1.45), .25))
    elif motif == "spears":
        for c_, tall, wide, k in ((.50, .33, .62, 1), (.50, .22, .34, 2)): d = t / wide + np.abs(b - c_) / tall; M = np.maximum(M, line(np.abs(d - 1), .085)); G = np.where((k == 2) & (d < .62), 1.0, G)
        t2 = 1 - t; S = np.maximum(line(np.abs(t2 / .30 + np.abs(b - .34) / .16 - 1), .16), line(np.abs(t2 - .02), .05) * ((b > .50) & (b < .86))); S = np.maximum(S, line(np.abs(np.abs(t2) - (b - .56) * .9), .05) * ((b > .56) & (b < .82)))
    elif motif == "cells":
        m = n * 3; x, y = a * m, b * W / L * m / .866; j = np.floor(y); f1 = np.full_like(b, 9.); f2 = f1.copy(); who = np.zeros_like(b)
        for dj in (-1, 0, 1, 2):
            for di in (-1, 0, 1, 2): jj = j + dj; cx = np.floor(x) + di + .5 * (jj % 2); d = np.hypot(x - cx, (y - jj) * .866); who = np.where(d < f1, (np.floor(cx * 2) * 7.13 + jj * 3.77 + seed) * .618 % 1, who); f2 = np.minimum(np.maximum(f1, d), f2); f1 = np.minimum(f1, d)
        fade = smooth(b, 1.0, .35) * (b > .19); S = line(f2 - f1, .13) * fade; M = np.maximum(M, S * smooth(b, .60, .30)); G = smooth(f1, .40, .30) * (who < .30) * (b > .20) * smooth(b, .92, .60)
    elif motif == "flames":
        for k, (m, tall, lean, lo) in enumerate(((n * 2, .62, .22, .20), (n * 2, .36, .22, .20))): f = np.clip((b - lo) / tall, 0, 1); x = np.abs((a * m + lean * np.sin(f * 4.2) * f - .5) % 1 - .5) * 2; g = (1 - f) ** .8 * (.86 if k == 0 else .50); d = (x - g) * (b > lo) * (b < lo + tall) + 9 * ((b <= lo) | (b >= lo + tall)); M = np.maximum(M, line(np.abs(d), .10) * (k == 0)); G = np.maximum(G, smooth(d, .06, -.10) * (k == 1)); S = np.maximum(S, smooth(d, .0, -.08) * (k == 0) * .8)
    elif motif == "spirals":
        for ph, c_, big in ((0, .50, .40), (.5, .32, .17)): x, y = ((a * n + ph) % 1 - .5) * per, (b - c_) * W; d = np.hypot(x, y) / (W * big * .86); th = np.arctan2(y, x) / 6.283; ribs = .5 + .5 * np.sin(th * 6.283 * 16); M = np.maximum(M, line(np.abs(((np.log(np.maximum(d, .02)) * 1.6 - th) % 1) - .5), .17) * (d < 1)); S = np.maximum(S, .45 * ribs * (d < 1)); G = np.maximum(G, smooth(d, .16, .10) * (big > .3))
    elif motif == "teeth":
        for ph, lo, hi, wide in ((0, .22, .82, .82), (.5, .22, .52, .60)): x = np.abs((a * n * 1.5 + ph + .10 * np.sin(b * 5)) % 1 - .5) * 2; f = np.clip((b - lo) / (hi - lo), 0, 1); d = x - wide * (1 - f) ** .7 + 9 * ((b < lo) | (b > hi)); M = np.maximum(M, line(np.abs(d + .04), .11)); S = np.maximum(S, smooth(d, -.05, -.12) * (.45 + .4 * f)); G = np.maximum(G, smooth(np.abs(x - .02 + .16 * np.sin(b * 34)), .12, .05) * (d < -.12) * (ph == 0))
    elif motif == "cracks":
        m = n * 2; x, y = a * m, b * W / L * m; f1 = np.full_like(b, 9.); f2 = f1.copy(); hsh = lambda i, j, k: (np.sin((i % m) * 127.1 + j * 311.7 + k * 74.7 + seed) * 43758.5) % 1
        for dj in (-1, 0, 1):
            for di in (-1, 0, 1): i, jj = np.floor(x) + di, np.floor(y) + dj; d = np.hypot(x - i - .1 - .8 * hsh(i, jj, 1), y - jj - .1 - .8 * hsh(i, jj, 2)); f2 = np.minimum(np.maximum(f1, d), f2); f1 = np.minimum(f1, d)
        ln = line(f2 - f1, .060) * (b > .16) * smooth(b, 1.0, .60); M = np.maximum(M, ln); G = ln * smooth(b, .62, .30) * .8; S = .16 * (b < .93) * (b > .16) * (hsh(np.floor(x), np.floor(y), 5) > .5) * 0
    else:
        z = lambda ph: np.abs(((a * n + ph) % 1) - .5) * 2; M = np.maximum(M, line(np.abs(b - .66 - .13 * z(.25)), .020)); S = line(np.abs(b - .56 - .13 * z(.25)), .014)
        d = np.hypot((q - .5) * per, (b - .33) * W) / (per * .30); th = np.arctan2((b - .33) * W, (q - .5) * per) / 6.283; S = np.maximum(S, line(np.abs(((d * 2.2 - th) % 1) - .5), .16) * (d < 1)); G = line(np.abs(b - .66 - .13 * z(.25)), .012)
    rib = .82 + .18 * np.sin((a * L + b * W) * 1.5); worn = np.clip(.88 + .14 * noise(h, w, 26, 26, seed + 3), .5, 1); M, S = M * worn, S * worn; base = A.base[ys, xs] * (1 - .22 * smooth(b, 1.0, .9))[..., None]
    c = base * (1 - S)[..., None] + np.array(second) / 255 * (rib * S)[..., None]; c = c * (1 - M)[..., None] + np.array(thread) / 255 * (rib * M)[..., None]; lit = np.array(light) / max(light); c = c * (1 - .8 * G)[..., None] + (lit * .5 + .4) * (.8 * G)[..., None]
    A.base[ys, xs] = c; A.height[ys, xs] += .9 * np.maximum(M, .7 * S) * rib; A.rough[ys, xs] = A.rough[ys, xs] * (1 - .35 * M); A.metal[ys, xs] = .45 * M; e = E[slice(ys.start // 2, ys.stop // 2), slice(xs.start // 2, xs.stop // 2)]; g = (np.array(light, np.float32) * power) * G[::2, ::2, None]; e += g[:e.shape[0], :e.shape[1]].astype(e.dtype)
