"""The Aurora cloak: night-blue at the shoulders, the northern light woven down it, snow at the hem; staves of music in silver thread."""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from cloak3 import *  # noqa


def sky(col, h):
    def n(a, b, s): return np.asarray(Image.fromarray(np.random.default_rng(s).random((a, b)).astype(np.float32)).resize((Q, Q), Image.BICUBIC)) - .5
    low = .50 + .10 * np.sin(u * 7 + 1) + .05 * np.sin(u * 15) + .06 * n(3, 9, 5); k = (low - v) / .46; C = np.array([(.20, .92, .52), (.16, .74, .74), (.24, .40, .86), (.52, .20, .78)]); t = np.clip(k, 0, .999) * 3; i = t.astype(int); f = (t - i)[..., None]; c = C[i] * (1 - f) + C[np.minimum(i + 1, 3)] * f
    fold = np.clip(.55 + 1.3 * n(3, 70, 6) + .8 * n(4, 150, 7), 0, 1.3); m = np.clip(k / .05, 0, 1) * np.clip((1 - k) / .75, 0, 1) * fold; weave = (.62 + .38 * h)[..., None]; col = col * (1 - .85 * m[..., None]) + c * weave * (.85 * m)[..., None]
    snow = np.clip((v - .80) / .16 + .5 * n(20, 40, 8), 0, 1)[..., None]; return col * (1 - snow) + np.array([.82, .87, .91]) * weave * snow, h, None


def draw(line, dot):
    q = np.linspace(0, 1, 60); wave = lambda x, j: .60 + .020 * j + .045 * np.sin(x * 6.5 + .4)
    for j in range(5): line([(x, wave(x, j)) for x in q], 4)        # five lines, and what is sung on them
    rng = np.random.default_rng(5)
    for i, x in enumerate(np.linspace(.07, .93, 15)):
        j = rng.integers(0, 9) / 2; y = wave(x, j); dot(x, y, 15); up = j > 2; line([(x + (.007 if up else -.007), y), (x + (.007 if up else -.007), y - .075 if up else y + .075)], 5)
        if i % 3 == 0: e = y - .075 if up else y + .075; line([(x + (.007 if up else -.007), e), (x + .03, e + (.022 if up else -.022))], [7, 3])
    for _ in range(80): x, y = rng.uniform(.03, .97), rng.uniform(.07, .52); dot(x, y, rng.uniform(1.5, 4.5))
    for y, w in ((.030, 9), (.048, 4), (.80, 4), (.90, 6)): line([(0, y), (1, y)], w)


cloak(ME, (.030, .070, .125), (.085, .165, .250), (.88, .92, .95), draw, (.030, .075, .120), (.085, .170, .240), seed=101, notches=((.5, .015),), fringe=.015, dirt=.06, own=sky, cut=points(((.03, .10, .16), (.10, .52, .50), (.52, .96, .80)), (.80, .98, .96), 15, fat=.80, deep=.22, start=.70, rib=False), bold=1.6)
