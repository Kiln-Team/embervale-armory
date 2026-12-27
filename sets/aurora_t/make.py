"""Blender: Aurora, the foot: a soft shoe drawn to a point; bands of northern light stand up over the instep in folds, small pipes of ice before the ankle"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ME, os.path.join(ME, "..", "eclipse_t")]
from toes import *  # noqa
g = shaft("aurora", ME, lambda t: t.replace("p.S4, 300,", "p.S4, 170,")); p = S.p
F_ = Foot([(-.246, -.243, .034, -.167, .014, .017), (-.226, -.218, .052, -.169, .036, .014), (-.186, -.174, .074, -.172, .057, .011), (-.140, -.126, .095, -.174, .070, .011), (-.092, -.080, .118, -.176, .079, .011), (-.042, -.046, .150, -.176, .079, .011), (.012, -.030, .182, -.172, .076, .011)], front=-.206)
ground(F_, p.S1, p.L_SOLE, lift=.012, smooth=3); counter(p.S3, .0105, rimr=.0030); lame(F_, -.95, 5.5, .0035, p.M1, None, rows=13, cols=23, thick=.0040)
lame(F_, -.95, .85, .0055, p.S3, p.S1, .0024, rows=7, cols=19, seed=2, back=lambda u: .8 * max(1 - abs(u) * 1.3, 0), thick=.0035, rim_at=0)      # a leather cap in silver
def light(k, u0, u1, high, waves, seed, lean=.35):
    n = 41; U = np.linspace(u0, u1, n); G, D = np.zeros((5, n, 3)), np.zeros((5, n, 3)); T = np.linspace(0, 1, 5)
    for j, u in enumerate(U):
        x = j / (n - 1); w = .20 * math.sin(x * waves * TAU + seed); b, m = F_.at(k + w, u, .0040); a, _ = F_.at(k + w - .5, u, .0040); f = unit(a - b); h = high * (.45 + .55 * math.sin(math.pi * x)) * (1 + .18 * math.sin(x * waves * 2 * TAU + 1 + seed))
        for i, t in enumerate(T): G[i, j] = b + m * h * t + f * (h * lean * t * t + .004 * t * math.sin(x * waves * TAU * 1.5 + seed)); D[i, j] = f
    uv = np.stack(np.broadcast_arrays(np.linspace(.03, .97, n)[None], (.96 - .92 * T)[:, None]), -1); slab(G, .0016, p.S5, "light", uv, D); tube(G[0], .0026, p.S1, "rim", 5, 8)
light(4.75, -.86, .86, .034, 3, 0); light(3.55, -.80, .80, .029, 2.5, 2); light(2.35, -.68, .68, .022, 2, 4)
for i, u in enumerate((-.36, -.18, 0, .18, .36)): c, n = F_.at(5.45, u, .0080); g["rod"](c, unit(n * .55 + Z_ * .8), (.028, .040, .052, .040, .028)[i], .0060, 30 + i)
quarter(p.M1)
close()
