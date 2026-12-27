"""Blender: Stormcrown, the foot: an eagle's: three scaled toes of bronze with great talons, a fourth talon behind, feathers down over the instep"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ME, os.path.join(ME, "..", "eclipse_t")]
from toes import *  # noqa
g = shaft("stormcrown", ME); p = S.p
F_ = Foot([(-.186, -.182, .030, -.170, .034, .011), (-.176, -.168, .050, -.171, .054, .011), (-.150, -.140, .070, -.172, .067, .011), (-.116, -.106, .092, -.174, .074, .011), (-.080, -.072, .117, -.176, .080, .011), (-.038, -.044, .149, -.176, .079, .011), (.014, -.030, .182, -.172, .076, .011)])
ground(F_, p.S3, p.L_SOLE, smooth=6); counter(p.M1, .013); lame(F_, -.95, 5.5, .0030, p.M1, None, rows=13, cols=25, thick=.0035)
for t, (u0, u1, x1, L) in enumerate(((-.40, -.62, .036, .066), (0, 0, 0, .078), (.40, .62, -.036, .066))):      # u0 at the instep, u1 at the front; x1 = how far the talon turns out
    k = np.linspace(4.2, .35, 30); q = np.linspace(0, 1, 30); C, N_ = (np.array(a) for a in zip(*[F_.at(a, u0 + (u1 - u0) * b ** .8, .001) for a, b in zip(k, q)])); T = unit(np.gradient(C, axis=0)); sd = unit(np.cross(T, N_)); f = q * 5 % 1; R = .0180 * np.interp(q, [0, .15, .6, 1], [.55, .85, 1.05, 1.0]) * (1 + .13 * np.sin(np.pi * f) ** .7) - .0012 * (f < .12)
    loft(C + N_ * .001, sd, N_, R * 1.05, R * .92, p.M2, "toe", 6.0, 14, .9)
    e = C[-1] + N_[-1] * .003; d = unit(np.array([x1 * 6, -1, 0])); H_ = np.array([e - d * .012, e + d * L * .38 + Z_ * .010, e + d * L * .78 - Z_ * .002, e + d * L]); H_[-1][2] = .003; w = np.linspace(0, 1, 13); b = np.stack([(1 - w) ** 3, 3 * w * (1 - w) ** 2, 3 * w * w * (1 - w), w ** 3], -1); tusk(b @ H_, .0165, p.M2, p.S1, n=12, power=.62)
c0 = Vector((-.153, .062, .052)); d = np.array(-S.Y); b0 = np.array(c0) + d * ((reach(c0, Vector(d), .14) or .09) + .010); w = np.linspace(0, 1, 11); H_ = np.array([b0 - d * .010 + Z_ * .012, b0 + d * .028 + Z_ * .020, b0 + d * .048 - Z_ * .004, b0 + d * .044 - Z_ * .046]); tusk(np.stack([(1 - w) ** 3, 3 * w * (1 - w) ** 2, 3 * w * w * (1 - w), w ** 3], -1) @ H_, .0165, p.M2, p.S1, n=12)
for r_, (k, us, L, o) in enumerate(((3.75, (-.90, -.66, -.42, -.21, 0, .21, .42, .66, .90), .062, .0095), (4.40, (-.80, -.55, -.32, -.10, .12, .34, .57, .80), .066, .0130), (5.00, (-.72, -.46, -.22, 0, .22, .46, .72), .070, .0165), (5.50, (-.56, -.30, -.08, .16, .38, .60), .070, .0195))):
    for i, u in enumerate(us): c, n = F_.at(k, u, o); a = F_.at(k - .8, u * 1.06, o)[0]; feather(c, a - c, n, L * (1 - .15 * abs(u)), .0165, p.S2, i + 9 * r_, .05, 0, .03, 7, .62)
line_on(F_, 5.42, np.linspace(-.93, .93, 25), .0235, .0050, p.S1, 6)      # a bronze cord holds the roots
quarter(p.M1, disc=p.M2)                  # closes the side between the counter and the toe
close()
