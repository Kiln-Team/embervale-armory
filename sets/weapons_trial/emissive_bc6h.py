"""The emissive map's levels as BC6H (unsigned float) blocks, with values above 1.0 kept.
(From sets/mace_trial/emissive_bc6h.py; the choice of a block's end colours is new here, for maps of more than one hue.)

  python emissive_bc6h.py <emissive_linear.npy> <out_dir> [--size 1024]

Why a writer of our own: EML's image type is 8 bits a channel (set_pixel refuses more) and its encode_texture reads
those 8 bits as sRGB, so 255 becomes linear 1.0 and nothing brighter can be said that way (measured in the offline
stage: sets/mace_trial/work/stage_probe, work/bc6h_read.py). The game's own emissive maps are BC6H_ufloat and go above 1.0.

Reads   the LINEAR float RGB map of make_axe.py (rows from the bottom, as Blender keeps them).
Writes  <out_dir>/emissive_mipNN.bc6h  the level's blocks, rows from the TOP (as a PNG's rows are), 16 bytes a block
        <out_dir>/emissive_mipNN.png   the same level as an 8-bit sRGB picture cut off at 1.0: for viewing, and so that
                                       make_mod.py sees an emissive map in the folder (build_pack.py then puts the
                                       .bc6h bytes in its place)
Every level is box filtered in linear light from the level above, down to 1x1 (levels under 4x4 are one block that
repeats their texels, as the generated mod.lua does for PNG levels).

The blocks are BC6H mode 3 (bits 00011): one region, two end colours of 10 bits a channel written as they are, a
4-bit index a texel. Per block the end colours are chosen among a few candidates by the error in linear light (see
encode), each texel takes the nearest of the 16 steps between them. This is where this file differs from the mace's.
"""
import os
import sys

import numpy as np
from PIL import Image

LEAK = 0.04
WEIGHTS = np.array([0, 4, 9, 13, 17, 21, 26, 30, 34, 38, 43, 47, 51, 55, 60, 64], dtype=np.int64)


def half_bits(x):
    """linear float -> the 16 bits of the nearest half float (0 .. 0x7BFF)"""
    return np.clip(x, 0, 65504.0).astype(np.float16).view(np.uint16).astype(np.int64)


def unquantize(e):
    """a 10-bit end value -> the 16-bit value the decoder interpolates (unsigned BC6H)"""
    return np.where(e == 0, 0, np.where(e == 1023, 0xFFFF, ((e << 16) + 0x8000) >> 10))


def palette(e0, e1):
    """end values (N, 3) -> the 16 half-float bit patterns a texel can take, (N, 16, 3)"""
    a, b = unquantize(e0)[:, None, :], unquantize(e1)[:, None, :]
    wts = WEIGHTS[None, :, None]
    return (((a * (64 - wts) + b * wts + 32) >> 6) * 31) >> 6


def encode(rgb):
    """rgb: (H, W, 3) linear float, rows from the top, H and W multiples of 4 -> the level's BC6H bytes"""
    h, w, _ = rgb.shape
    blocks = rgb.reshape(h // 4, 4, w // 4, 4, 3).transpose(0, 2, 1, 3, 4).reshape(-1, 16, 3)
    hb = half_bits(blocks)
    n = len(blocks)
    # End colours: several candidates a block, the one with the least error in LINEAR light wins.
    #   0  the smallest and the largest value of each channel (the mace's way: right for one hue, black to bright)
    #   1+ from a dim lit texel's colour to the brightest texel's colour. The decoder interpolates the half floats'
    #      BITS (near a logarithm), so a line from black to a yellow-white core passes through grey: a block that
    #      holds black, a deep red rim and a white core (the axe's eyes at the 512 and 256 levels) lost the red.
    #      A line that starts at the dim red keeps it; the block's black texels then decode to that dim colour,
    #      which is allowed up to LEAK of the block's brightest value and weighed against the gain.
    # a half's bits h come out of the decoder as (v * 31) >> 6, so v = h * 64 / 31; an end value is v / 64
    lum = blocks.sum(-1)                                            # (N, 16)
    order = np.argsort(lum, axis=1)
    take = lambda idx_: np.take_along_axis(hb, idx_[:, None, None].repeat(3, 2), axis=1)[:, 0, :]
    bright = take(order[:, -1])
    lit_n = (lum > 0.02).sum(1)
    first_lit = np.clip(16 - lit_n, 0, 15)                          # position in `order` of the dimmest lit texel
    cands = [(np.clip(np.floor(hb.min(1) / 31.0 + 0.5), 0, 1023).astype(np.int64),
              np.clip(np.ceil(hb.max(1) / 31.0), 0, 1023).astype(np.int64))]
    for frac in (0.0, 0.25, 0.5):
        pos_ = np.clip(first_lit + np.floor(frac * np.maximum(lit_n - 1, 0)).astype(np.int64), 0, 15)
        dim = take(np.take_along_axis(order, pos_[:, None], axis=1)[:, 0])
        cands.append((np.clip(np.floor(dim / 31.0 + 0.5), 0, 1023).astype(np.int64),
                      np.clip(np.floor(bright / 31.0 + 0.5), 0, 1023).astype(np.int64)))
    src = blocks.astype(np.float64)
    best_err = np.full(n, np.inf)
    e0 = np.zeros((n, 3), dtype=np.int64); e1 = np.zeros((n, 3), dtype=np.int64); idx = np.zeros((n, 16), dtype=np.int64)
    used = np.zeros(n, dtype=np.int64)
    for c, (a0, a1) in enumerate(cands):
        pal = palette(a0, a1)                                       # (N, 16, 3) half bits
        palf = pal.astype(np.uint16).view(np.float16).astype(np.float64)
        err = np.abs(palf[:, None, :, :] - src[:, :, None, :]).sum(-1)   # (N, 16 texels, 16 steps), linear light
        ix = err.argmin(-1)
        tot = np.take_along_axis(err, ix[:, :, None], axis=2)[:, :, 0].sum(1)
        if c:   # not at the price of a glow where there is none: an unlit texel may come out at LEAK of the block's
                # brightest value at most (a faint spill of the same colour right beside a bright texel)
            got = np.take_along_axis(palf.max(-1), ix, axis=1)             # (N, 16) the texels' decoded brightness
            cap = np.maximum(LEAK * src.max((1, 2)), 0.03)[:, None]
            tot = np.where(((src.max(-1) < 0.02) & (got > cap)).any(1), np.inf, tot)
        better = tot < best_err - 1e-9
        best_err = np.where(better, tot, best_err)
        e0[better], e1[better], idx[better], used[better] = a0[better], a1[better], ix[better], c
    encode.used = np.bincount(used[lum.max(1) > 0.02], minlength=len(cands))
    # the first texel's index is stored in 3 bits: where it is 8 or more, swap the ends and turn the indices
    swap = idx[:, 0] >= 8
    e0s, e1s = np.where(swap[:, None], e1, e0), np.where(swap[:, None], e0, e1)
    idx = np.where(swap[:, None], 15 - idx, idx)
    n = len(blocks)
    bits = np.zeros((n, 128), dtype=np.uint8)
    bits[:, 0] = bits[:, 1] = 1                                     # mode 00011, low bit first
    pos = 5
    for ends in (e0s, e1s):                                         # rw gw bw, then rx gx bx, 10 bits each
        for c in range(3):
            for k in range(10):
                bits[:, pos] = (ends[:, c] >> k) & 1
                pos += 1
    for t in range(16):
        for k in range(3 if t == 0 else 4):
            bits[:, pos] = (idx[:, t] >> k) & 1
            pos += 1
    assert pos == 128
    return np.packbits(bits, axis=1, bitorder="little").tobytes()


def decode(data, w, h):
    """The reverse, for mode-3 blocks only (a check of this file's own output): (h, w, 3) float, rows from the top."""
    raw = np.frombuffer(data, dtype=np.uint8).reshape(-1, 16)
    bits = np.unpackbits(raw, axis=1, bitorder="little").astype(np.int64)
    assert (bits[:, :5] == [1, 1, 0, 0, 0]).all()
    pos = 5
    ends = np.zeros((len(raw), 2, 3), dtype=np.int64)
    for e in range(2):
        for c in range(3):
            ends[:, e, c] = (bits[:, pos:pos + 10] << np.arange(10)).sum(1)
            pos += 10
    idx = np.zeros((len(raw), 16), dtype=np.int64)
    for t in range(16):
        nb = 3 if t == 0 else 4
        idx[:, t] = (bits[:, pos:pos + nb] << np.arange(nb)).sum(1)
        pos += nb
    pal = palette(ends[:, 0], ends[:, 1])
    hb = np.take_along_axis(pal, idx[:, :, None].repeat(3, 2), axis=1).astype(np.uint16)
    px = hb.view(np.float16).astype(np.float32)
    return px.reshape(h // 4, w // 4, 4, 4, 3).transpose(0, 2, 1, 3, 4).reshape(h, w, 3)


def to_srgb8(lin):
    lin = np.clip(lin, 0, 1)
    s = np.where(lin <= 0.0031308, lin * 12.92, 1.055 * lin ** (1 / 2.4) - 0.055)
    return (s * 255 + 0.5).astype(np.uint8)


def main():
    src, out = sys.argv[1], sys.argv[2]
    size = int(sys.argv[sys.argv.index("--size") + 1]) if "--size" in sys.argv else 1024
    lin = np.load(src).astype(np.float64)[::-1]                    # rows from the top
    assert lin.shape[0] == lin.shape[1] and lin.shape[0] % size == 0, lin.shape
    f = lin.shape[0] // size
    level = lin.reshape(size, f, size, f, 3).mean((1, 3))
    os.makedirs(out, exist_ok=True)
    k, worst, total = 0, 0.0, 0
    while True:
        s = level.shape[0]
        img = level if s >= 4 else np.tile(level, (4 // s, 4 // s, 1))  # a level under 4x4 repeats its texels
        data = encode(img)
        back = decode(data, img.shape[1], img.shape[0])
        lit = img.max(-1) > 0.02
        if lit.any():
            rel = np.abs(back - img).max(-1)[lit] / img.max(-1)[lit]
            worst = max(worst, float(np.percentile(rel, 99)))
        with open(os.path.join(out, "emissive_mip%02d.bc6h" % k), "wb") as fh:
            fh.write(data)
        Image.fromarray(to_srgb8(level), "RGB").save(os.path.join(out, "emissive_mip%02d.png" % k))
        total += len(data)
        if k == 0:
            print("BC6H level 0 %dx%d: max %s, lit texels %d (%.2f %%), of them above 1.0: %d; decoded back: max %s" % (
                s, s, np.round(level.reshape(-1, 3).max(0), 3), lit.sum(), 100 * lit.mean(),
                (img.max(-1) > 1.0).sum(), np.round(back.reshape(-1, 3).max(0), 3)))
        if s == 1:
            break
        level = level.reshape(s // 2, 2, s // 2, 2, 3).mean((1, 3))
        k += 1
    print("BC6H %d levels, %d bytes, mode 3; 99th percentile of the error on lit texels, worst level: %.1f %%" % (
        k + 1, total, 100 * worst))


if __name__ == "__main__":
    main()
