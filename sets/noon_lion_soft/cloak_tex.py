"""The Noon Lion cloak (python): the cloth and the sun of ../noon_lion, its torn edge replaced by a hem of gold-edged sun rays, two rows deep."""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from cloak3 import *  # noqa
OLD = os.path.join(ME, "..", "noon_lion", "tex_src", "cloak")
def big(f, m="RGB"): return np.asarray(Image.open(os.path.join(OLD, f)).convert(m).resize((Q, Q), Image.LANCZOS), float) / 255
def own(col, h):
    c = big("base_color.png"); s = smooth(v, .74, .66)[..., None]; y = np.minimum(yy, .72 * Q).astype(int); c = c[y, xx.astype(int)] * (1 - s) + c * s; return c, .6 * c.mean(-1) + .25 * h, None
cloak(ME, (.2, .03, .03), (.4, .06, .05), (.8, .56, .24), lambda line, dot: [line([(0, y), (1, y)], w) for y, w in ((.655, 9), (.672, 4))], seed=7, dirt=.15, own=own, cut=points(((.50, .07, .05), (.62, .16, .06), (.80, .40, .10), (.94, .68, .24)), (.92, .70, .32), n=9, deep=.22, side=.07, start=.68, rows=2))
