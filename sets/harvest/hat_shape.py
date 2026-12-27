"""The Harvest Warden's hat and mask as numbers, used by the painter (hat_tex.py) and the modeller (make_hat.py). Metres, the wearer faces -y."""
import numpy as np

N = 2048
# atlas, v from the bottom: straw u 0-1 v .5-1 | neckerchief u 0-.62 v 0-.5 | rope .64-1 .40-.49 | wheat .64-.80 .20-.38 | iron .82-1 .20-.38
#        ember .64-.72 .02-.18 | strand .74-1 .02-.18
STRAW, SACK = (0, .5, 1, 1), (0, 0, .62, .5)
ROPE, WHEAT, IRON, EMBER, STRAND = (.64, .40, 1, .49), (.64, .20, .80, .38), (.82, .20, .90, .38), (.64, .02, .72, .18), (.74, .02, .93, .18)
PETAL, BLUE, LEAF = (.91, .20, .95, .38), (.96, .20, 1, .38), (.94, .02, 1, .18)

# the hat's profile from the middle of the crown over the brim's edge and back underneath: (radius, height)
PROFILE = np.array([(0, .150), (.030, .152), (.060, .147), (.082, .134), (.095, .112), (.103, .080), (.110, .045), (.117, .016), (.130, .004),
                    (.165, -.006), (.205, -.016), (.245, -.030), (.280, -.047), (.287, -.053), (.280, -.055), (.245, -.040), (.205, -.026), (.165, -.016), (.128, -.006)])
_s = np.r_[0, np.cumsum(np.hypot(*np.diff(PROFILE, axis=0).T))]
LENGTH = _s[-1]
EDGE = _s[13] / LENGTH                                       # where the brim's edge lies on the path


def profile(t):
    """smooth curve through PROFILE, t 0-1 along the path"""
    s = np.asarray(t) * LENGTH
    out = []
    for k in (0, 1):
        f = np.linspace(0, LENGTH, 400)
        y = np.interp(f, _s, PROFILE[:, k])
        w = np.hanning(17); w /= w.sum()
        y = np.convolve(np.pad(y, 8, "edge"), w, "valid")
        out.append(np.interp(s, f, y))
    return np.maximum(out[0], 0), out[1]


def smooth(x, a, b):
    t = np.clip((np.asarray(x, dtype=float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


# the body under the neckerchief: half width, half depth, middle's y at each height
MASK = np.array([(1.640, .084, .092, .022), (1.605, .087, .098, .026), (1.578, .092, .098, .028), (1.555, .104, .106, .030), (1.520, .138, .124, .030), (1.480, .172, .142, .028), (1.440, .190, .152, .026)])
