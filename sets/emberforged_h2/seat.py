"""What the furnace's chimneys stand on: bolted flanges, elbows in rings, clamps and stays. flue(): a chimney that leaves a plate; chest_seat(p, pipe, back): the
smallest addition that seats the four chimneys behind the shoulders, called at the end of the chest in make.py."""
from sculpt import *  # noqa


def around(c, d, r, n=25):
    """a circle round d, and its two directions"""
    d = unit(d); e1 = unit(np.cross(d, X_ if abs(d[0]) < .8 else Y_)); e2 = np.cross(d, e1); q = np.linspace(0, TAU, n); return np.asarray(c, float) + (e1 * np.cos(q)[:, None] + e2 * np.sin(q)[:, None]) * r


def flange(c, d, r, iron, brass, bolts=8, thick=.009):
    """a round plate bolted to what lies behind it, a welded collar on it"""
    lathe([(r * 1.62, -.012), (r * 1.62, thick * .7), (r * 1.55, thick), (r * 1.30, thick), (r * 1.24, thick * 1.5), (r * 1.18, thick * 3.0), (r * 1.10, thick * 3.4), (r * .98, thick * 3.4)], iron, c, d, 28, "flange"); ring(np.asarray(c) + unit(d) * thick * 3.1, d, r * 1.13, .0036, brass)
    for q in around(np.asarray(c) + unit(d) * thick, d, r * 1.42, bolts + 1)[:-1]: lathe([(.0062, -.001), (.0062, .0042), (.0050, .0056), (0, .0058)], brass, q, d, 6, "bolt")


def clamp(c, d, r, iron, brass, ear):
    """a band round a chimney, closed with a bolt on the side of ear"""
    d = unit(d); h = .0105; P = np.stack([around(c + d * z, d, r + o, 27) for z, o in ((-h, .0005), (-h, .0040), (h, .0040), (h, .0005))]); face(P, np.stack(put(iron, *np.broadcast_arrays(np.linspace(.05, .95, 27)[None], np.linspace(.2, .8, 4)[:, None])), -1), unit(P - np.asarray(c)), "clamp")
    [tube(around(c + d * z, d, r + .0036, 25), .0022, brass, "rim", 5, 9) for z in (-h, h)]
    e = unit(np.asarray(ear, float) - d * np.dot(ear, d)); s = np.cross(d, e); b = np.asarray(c) + e * (r + .010); [loft(np.stack([b + s * g - e * .010, b + s * g, b + s * g + e * .008]), d, s, np.full(3, h * .9), np.full(3, .0022), iron, "ear", 6, 8, .4) for g in (.0055, -.0055)]; tube(np.stack([b - s * .013, b + s * .013]), .0030, brass, "bolt", 6, 8); [stud(b + s * g, s * np.sign(g), .0056, brass, 6) for g in (.0085, -.0085)]
    return b + e * .004


def stay(a, b, iron, brass, w=.0085, up=(0, 0, 1), foot=None):
    """a flat bar from a to b with a bolted foot along foot"""
    a, b = np.asarray(a, float), np.asarray(b, float); d = unit(b - a); s = unit(np.cross(d, up)); k = np.linspace(0, 1, 5)[:, None]; loft(a + (b - a) * k, unit(np.cross(s, d)), s, np.full(5, w), np.full(5, .0026), iron, "stay", 6, 8, .4)
    if foot is not None: lathe([(.0145, -.004), (.0145, .0035), (.0115, .0050), (0, .0055)], iron, b, foot, 14, "foot"); stud(b + unit(foot) * .004, foot, .0060, brass, 8)


def flue(c, d, end, r, iron, brass, pipe, out=.060, flare=1.35, rings=3, lean=(0, 0, 1)):
    """from the plate at c straight out along d, round a bend of rings, up to end with a mouth of brass"""
    c, d, end = (np.asarray(x, float) for x in (c, d, end)); d = unit(d); flange(c, d, r, iron, brass); u = unit(np.asarray(lean, float)); k = np.linspace(0, 1, 9)[:, None]; p0, p1 = c + d * .024, c + d * out; p2 = p1 + u * out * .95; bend = p0 * (1 - k) ** 2 + 2 * p1 * k * (1 - k) + p2 * k ** 2; top = p2 + (end - p2) * np.linspace(0, 1, 9)[1:, None]; C = np.concatenate([bend, top]); C[8:-2] = smoothline(C[7:-1], len(C[7:-1]), 2)[1:-1]
    pipe(C, r, flare); T = unit(np.gradient(C, axis=0)); [tube(around(C[i], T[i], r * 1.04, 23), .0042, iron, "weld", 6, 9) for i in np.linspace(1, 8, rings + 1).round().astype(int)]
    return C, T


def chest_seat(p, pipe, neck):
    """the four chimneys behind the shoulders: a bolted iron foot where each comes out of the armour, a clamp on each, a bar between the two and a stay to the gorget;
    neck(a, z) = a point on the outside of the gorget. Nothing stands out further to the back than the chimneys themselves, so the cloak is not touched"""
    for sd in (1, -1):
        way = lambda x, y, L, q: np.array([sd * x, y, 1.420]) + np.array([sd * (.110 if x > .2 else .055), .035, 1.0]) * L * q + np.array([0, .020, 0]) * np.sin(q * 3); ends = []
        for x, y, L, r, qf, qc in ((.150, .128, .200, .0290, .405, .80), (.232, .118, .395, .0330, .206, .433)):
            c, d = way(x, y, L, qf), unit(way(x, y, L, qf + .03) - way(x, y, L, qf - .03)); lathe([(r * 1.52, -.070), (r * 1.52, -.007), (r * 1.46, -.002), (r * 1.24, -.002), (r * 1.17, .017), (r * 1.13, .021), (r * .98, .021)], p.S2, c, d, 24, "foot"); ring(c + d * .019, d, r * 1.13, .0036, p.S1)
            for b in around(c - d * .002, d, r * 1.35, 9)[:-1]: lathe([(.0058, -.001), (.0058, .0040), (.0046, .0054), (0, .0056)], p.S1, b, d, 6, "bolt")
            c, d = way(x, y, L, qc), unit(way(x, y, L, qc + .03) - way(x, y, L, qc - .03)); clamp(c, d, r, p.S2, p.S1, (sd * .3, 1, 0)); ends.append((c, r))
        (a, ra), (b, rb) = ends; w = unit(b - a); stay(a + w * (ra + .001), b - w * (rb + .001), p.S2, p.S1, .0100, (0, 1, 0)); g = math.pi - sd * 1.02; n = nr(np.array(g)); h = neck(g, 1.560); stay(a - w * (ra + .001), h, p.S2, p.S1, .0090, (0, 1, 0), foot=n)
