"""paint.py with the Lady's second paint (2026-12-29), only the chest differs: python unlithour/paint2.py <src> chest <dst>. Same mesh, same uvs.
The fan's outside was a pale brown sheet like cardboard: now violet-black velvet, worn on its folds, with silver threads: arcs from rib to rib, a star in each field."""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); src_ = open(os.path.join(ME, "paint.py"), encoding="utf8").read(); a_, b_ = src_[:src_.index("sys.argv[0] = F; exec")], src_[src_.index("sys.argv[0] = F; exec"):]
MORE = '''
put("# ---- one normal map: old pattern (turned)", """FAN = np.zeros_like(h); fth = np.zeros_like(h)
if piece == "chest":
    fx, fy, fz = pos[..., 0], pos[..., 1] - .030, pos[..., 2]; fr = np.hypot(fx, fy); FAN = inr("M1") * (fz > 1.496) * (fr > .118 + .10 * np.clip(fz - 1.5, 0, 1)) * (soft < .5); FAN = FAN * inside
    fa = np.arctan2(fx, fy); pn = fa / .424; pc = pn - np.floor(pn) - .5; kf = np.clip((fz - 1.494) / .30, 0, 1); sagz = .040 * (1 - (2 * pc) ** 2)      # ten fields of .424 rad between eleven ribs; threads sag between them
    for z0_ in (.055, .105, .155, .205): dz_ = np.abs(fz - 1.494 - z0_ + sagz * (.5 + z0_ * 3)); fth = np.maximum(fth, aa(dz_ * .85, .0011))
    ws_ = fr * .424; sx_, sy_ = np.abs(pc) * ws_, np.abs(fz - 1.494 - .152 + .0); fth = np.maximum(fth * (np.hypot(sx_, sy_) > .017), aa((np.sqrt(sx_) + np.sqrt(sy_ * .75)) ** 2 - .0150, 0.)); fth = np.maximum(fth, aa(np.abs(D - .0085), .0012)); fth = fth * FAN * st(D, .0035, .0050) * np.clip(1.25 - .9 * st(fbm(.030, 1, 3), .52, .66), 0, 1); h += nd.gaussian_filter(fth, .6) * .0010; print("PAINT fan %.2f%% of the picture, threads on %.0f%% of it" % (100 * FAN.mean(), 100 * (fth > .5).sum() / max(FAN.sum(), 1)))
# ---- one normal map: old pattern (turned)""")
put('if C["inlay"]: q = st(cut', """if FAN.any():
    nap = np.clip(.45 + 1.1 * (fbm(.045, 2, 4) - .5) + .4 * (noise(.006, 1) - .5), 0, 1); vel = (np.array([.0050, .0046, .0250], np.float32) * (1 - nap[..., None]) + np.array([.0135, .0115, .0640], np.float32) * nap[..., None]) * (.62 + .62 * np.clip((fz - 1.494) / .25, 0, 1))[..., None]; rubf = np.clip(st(edge, .08, .4) * .6 + st(np.abs(pc), .16, .03) * st(small, .46, .62) * .55, 0, 1)[..., None]; vel = vel * (1 - rubf) + np.array([.036, .033, .092], np.float32) * rubf
    q = FAN[..., None]; lin = lin * (1 - q) + vel * shade[..., None] * q; q = np.clip(fth, 0, 1)[..., None] * .95; lin = lin * (1 - q) + np.array([.360, .350, .400], np.float32) * (.70 + .45 * threads)[..., None] * shade[..., None] * q; met = met * (1 - FAN) + .45 * fth; rou = rou * (1 - FAN) + FAN * (.90 - .40 * fth)
if piece == "chest": gown_ = (st(lin.mean(-1), .12, .07) * (1 - np.clip(met * 3, 0, 1)) * (1 - FAN))[..., None]; lin = lin * (1 - gown_) + lin * np.array([.70, .72, 1.22], np.float32) * gown_      # the noon sun is warm: black cloth needs less red to look violet-black in the game
if C["inlay"]: q = st(cut""")
'''
exec(compile(a_ + MORE + b_, os.path.join(ME, "paint.py"), "exec"), {"__name__": "__main__", "__file__": os.path.join(ME, "paint.py")})
