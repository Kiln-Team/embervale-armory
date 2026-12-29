"""Scrimshaw of the Ivory Rook, third paint: a strip of ink drawings (battlements over small chess men, rules above and below) as an array, 0..1 ink, and where it lies on each piece.
python scrim.py out.png: the strip to look at. All drawn here, no pictures from elsewhere."""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
K, SLOT, HIGH = 6, 200, 220                                            # drawn six times too large; one man stands in 200 x 220 units, 1 unit = .25 mm on the armour (50 x 55 mm)
mir = lambda half: half + [(-x, y) for x, y in half[::-1]]            # right half from bottom to top -> closed outline
MEN = {
    "rook": [mir([(46, 0), (46, 14), (34, 22), (27, 34), (24, 78), (36, 86), (36, 118), (22, 118), (22, 104), (10, 104), (10, 118)])],
    "pawn": [mir([(42, 0), (42, 12), (30, 20), (18, 34), (12, 60), (24, 64), (24, 71), (14, 74)]), "o", (0, 88, 20)],
    "bishop": [mir([(44, 0), (44, 12), (32, 20), (18, 34), (13, 64), (26, 68), (26, 76), (16, 79), (25, 94), (19, 112), (4, 128)]), "o", (0, 134, 7)],
    "king": [mir([(46, 0), (46, 12), (34, 20), (20, 34), (16, 72), (30, 76), (30, 84), (22, 87), (34, 114), (6, 117), (6, 126), (15, 126), (15, 135), (6, 135), (6, 146)])],
    "knight": [[(46, 0), (46, 14), (34, 22), (36, 50), (33, 82), (20, 104), (4, 114), (-2, 126), (-10, 113), (-24, 102), (-42, 78), (-47, 64), (-38, 55), (-26, 62), (-10, 66), (-16, 54), (-32, 36), (-34, 22), (-46, 14), (-46, 0)]],
}
ORDER = ("rook", "pawn", "knight", "bishop", "king", "pawn")


def strip():
    W, H = SLOT * len(ORDER), HIGH; im = Image.new("L", (W * K // 2, H * K // 2), 0); d = ImageDraw.Draw(im); k = K / 2; P = lambda x, y: (x * k, (H - y) * k)
    line = lambda pts, w, c=255: d.line([P(*p) for p in pts], fill=c, width=int(w * k), joint="curve")
    for y, w in ((8, 9), (24, 4), (170, 4)): line([(-5, y), (W + 5, y)], w)
    x = -20                                                               # the wall above them
    while x < W + 40: line([(x, 186), (x, 210), (x + 25, 210), (x + 25, 186), (x + 50, 186)], 9); x += 50
    for n, m in enumerate(ORDER):
        cx = SLOT * (n + .5); parts = MEN[m]; f = .98; at = lambda p: P(cx + p[0] * f, 32 + p[1] * f)
        body = [at(p) for p in parts[0]]; shade = Image.new("L", im.size, 0); q = ImageDraw.Draw(shade); q.polygon(body, fill=255)
        if len(parts) > 2: x_, y_, r = parts[2]; a, b = at((x_ - r, y_ + r)), at((x_ + r, y_ - r)); q.ellipse([*a, *b], fill=255)
        s = np.asarray(shade, np.float32) / 255; xx = (np.arange(im.size[0]) / k - cx)[None]; tone = np.clip(.80 + xx / 90, .62, 1)                       # filled, lighter to the left as if lit from there
        inner = np.asarray(shade.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(3.2 * k)), np.float32) / 255; rim = np.clip((1 - inner) * 2.6, 0, 1); v = s * np.maximum(tone, rim) * 255
        im = Image.fromarray(np.maximum(np.asarray(im, np.float32), v).astype(np.uint8)); d = ImageDraw.Draw(im)
        for y0 in ((20, 82) if m == "rook" else (18, 68) if m != "knight" else (18,)): d.line([at((-34 if y0 < 30 else -22, y0)), at((34 if y0 < 30 else 22, y0))], fill=30, width=int(4 * k))
        if m == "knight": a, b = at((-19, 90)), at((-11, 82)); d.ellipse([*a, *b], fill=20)
        for t in (-1, 1): a = at((t * 98 / f * .97, 60)); d.ellipse([a[0] - 6 * k, a[1] - 6 * k, a[0] + 6 * k, a[1] + 6 * k], fill=255)
    return np.asarray(im.filter(ImageFilter.GaussianBlur(k * 1.2)).resize((W, H), Image.LANCZOS), np.float32)[::-1] / 255            # row 0 = the lower rule


def read(S, s, v, scale=1.0):
    """ink at s metres along the band and v above its lower rule"""
    from scipy import ndimage as nd
    x, y = s / (.00025 * scale), v / (.00025 * scale); H, W = S.shape; q = nd.map_coordinates(S, [np.clip(y, 0, H - 1), np.mod(x, W)], order=1, mode="grid-wrap", output=np.float32); return q * ((y > 0) & (y < H - 1))


if __name__ == "__main__": Image.fromarray(np.uint8(255 - 255 * strip()[::-1])).save(sys.argv[1])
