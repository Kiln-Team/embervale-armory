"""The split tail's second picture (2026-12-29): python duskswallow/cloak_tex2.py <dst folder>. Same cut and uvs. Clean midnight blue wool, matt, a fine twill, rows of feathers woven in only just to be seen; the red band broad along the hem, a dull dark cord at its edge, no copper. Folds soft; no satin (its streaks looked like stains)."""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); DST = sys.argv[1]; T = open(os.path.join(ME, "cloak_tex.py"), encoding="utf8").read()


def put(old, new):
    global T
    assert T.count(old) == 1, (T.count(old), old); T = T.replace(old, new)


put("BAND = .050", "BAND = .066")
a = T.index("def own(col, h):"); b = T.index("def finish(d):")
T = T[:a] + '''def own(col, h):
    f, fh = feathers(); tw_ = .5 + .5 * np.sin((X_ + Y_) * 2 * np.pi / .0030); n_ = noise(60, 5); k = np.clip(.42 + .34 * (f - .4) + .05 * n_, 0, 1)[..., None]; dark = np.array([.088, .096, .138]) * (1 - k) + np.array([.150, .164, .235]) * k; dark = dark * (.90 + .16 * tw_)[..., None]
    g = np.clip(.5 + .16 * noise(40, 6), 0, 1)[..., None]; red = np.array([.36, .115, .070]) * (1 - g) + np.array([.46, .165, .100]) * g; red = red * (.88 + .18 * tw_)[..., None] * (1 - .30 * t_(hem, BAND * .55, BAND))[..., None]; b = t_(hem, BAND + .0008, BAND - .0008)[..., None]; c = dark * (1 - b) + red * b
    a = np.maximum(.8 * cord(edge_ - .0050, .0030), cord(hem - BAND, .0026) * (side > .004)); tw = .75 + .25 * np.sin((u * WIDE * 2 + v * L) * 2 * np.pi / .0052); c = c * (1 - .35 * t_(np.minimum(np.abs(edge_ - .0050), np.abs(hem - BAND)), .0085, .0030))[..., None]; m = (a > .05).astype(float)[..., None]; c = c * (1 - m) + np.array([.235, .165, .125]) * (tw * (.55 + .45 * a))[..., None] * m
    own.shine = 0 * u; return c, (.40 * fh * (1 - b[..., 0]) + .30 * tw_ + .1 * h) * (1 - a) + 1.8 * a, None


''' + T[b:]
put("(.84 - .34 * w)", "(.88 - .34 * w)"); put("* 1.65 * .42", "* 1.65 * .26")
put('cloak(ME, ', 'cloak(DST, '); put('d = os.path.join(ME, "tex_src", "cloak"); finish(d)', 'd = os.path.join(DST, "tex_src", "cloak"); finish(d)'); T = T[:T.index("    import shutil")] + '    print("TEX tail ok")\n'
exec(compile(T, os.path.join(ME, "cloak_tex.py"), "exec"), {"__name__": "__main__", "__file__": os.path.join(ME, "cloak_tex.py"), "DST": DST})
