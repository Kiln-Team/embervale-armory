"""Paints the Aurora's gloves."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lapis_g"))
from glovepaint import *  # noqa
c = opened("aurora"); WHITE = [(138, 146, 158), (178, 186, 196), (208, 214, 221), (232, 236, 240)]; PALE = [(58, 84, 108), (88, 120, 146), (124, 156, 180), (166, 194, 212)]; SIL = [(98, 104, 114), (152, 160, 170), (200, 208, 216), (238, 243, 247)]; BLUE = [(44, 70, 96), (70, 102, 130), (100, 134, 162), (142, 174, 198)]
leather(WHITE, 0, .25, rough=.60); palm = 1 - st(c.back, -.35, .15); mix(palm * .55, ramp(PALE, .45 + .5 * fbm(.02, 1)), .70); ends = np.zeros(c.size, np.float32)
for i, F in enumerate(D.F): L = F.L[-1]; m = c.f == i; ends = np.maximum(ends, m * st(c.s + .010 * (fbm(.006, 3) - .5) * 2, L * .52, L * .97))
mix(ends * .85, ramp([(64, 104, 138), (96, 142, 174), (142, 184, 208), (200, 226, 238)], .35 + .45 * fbm(.010, 2) + .2 * ends), .34); fern = st(fbm(.0022, 5, 3, (1, .5, 1)), .50, .72) * st(ends, .02, .35) * (1 - st(ends, .75, 1) * .6); mix(fern * .60, (232, 242, 248), .30); c.h += fern * .00010       # frost grows up from the finger ends
on = (c.f < 0) * st(c.n[:, 2], .45, .85) * st(c.t, -.104, -.090) * (1 - st(c.t, -.020, -.008)); CELL = .0135; a, b = (np.abs(np.mod((c.x + s * c.t * .80) / CELL + .5, 1) - .5) * CELL for s in (1, -1)); c.h += on * .0011 * (np.clip(np.minimum(a, b) / (CELL * .5), 0, 1) ** .55 - .5)        # quilted, finely, over the back of the hand
for d, o in ((a, b), (b, a)): c.col *= (1 - .20 * on * np.exp(-(d / .0011) ** 2))[:, None]; m = on * np.sqrt(np.clip(1 - (d / .0005) ** 2, 0, 1)) * (np.mod(o / CELL * 5, 1) < .62); mix(m, (128, 160, 188), .5, 0); c.h += m * .0002
knot = on * np.sqrt(np.clip(1 - (np.hypot(a, b) / .0014) ** 2, 0, 1)); mix(st(knot, 0, .3), (214, 222, 230), .3, .9); c.h += knot * .0008; folds(.7); gathered(-.004); lay()
p_metal(B[0], [(140, 148, 158), (184, 192, 202), (216, 223, 230), (244, 248, 252)], 1, .34, .7); p_gem(B[1], [(96, 150, 190), (150, 198, 224), (202, 232, 244), (240, 250, 253)], 3, .10, .12); p_gem(B[5], [(84, 148, 184), (132, 192, 216), (184, 226, 238), (232, 248, 250)], 13, .14, .12); p_leather(B[2], [(96, 128, 154), (124, 158, 182), (152, 184, 204), (186, 212, 226)], 5, .50, .3); p_leather(B[3], BLUE, 6); p_leather(B[4], PALE, 7, .55, .5)
save({"B0": "rim", "B1": "ice", "B5": "ice", "B2": "hide", "B3": "hide", "B4": "set"})
