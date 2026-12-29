"""fine/paint.py with this set's own settings and its ivory: python ivoryrook/paint.py <src> <piece> <dst>.
The ivory (bone.py): old polished bone, not wood: no grain and no closed line; hairline cracks along each plate, a few branching ones from edges and rivets, small groups of pores, a cloudy yellow to grey-brown patina, brown dirt in every carved depth, high points polished. The gilt is thin: rubbed off to a dark ground on the ridges. The skirt's hem: two gilt bands with a row of battlements."""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); F = os.path.join(ME, "..", "fine", "paint.py"); T = open(F, encoding="utf8").read(); sys.path.insert(0, ME)
SET = {"all": dict(inlay=None, engrave=0, etch=None, lift=1.0, stitch=.55, thread=.0030, weave=.9, folds=.55, wear=.45, dents=.10, scratches=.22, dirt=.55, tool=None, edge=[.72, .66, .55], old_metal=1.0, even=.5, grime=[.095, .080, .064]),
       "sword": dict(dents=.05, scratches=.25, dirt=.35), "shield": dict(folds=0, stitch=0)}


def put(old, new):
    global T
    assert T.count(old) == 1, (T.count(old), old); T = T.replace(old, new)


put("m * st(small, .66, .76) * .30", "0"); put("J = J.get(BASE, {});", "J = %r;" % SET)
put("band_ = (SEWN > .5)", "band_ = (HIDE_ > .5)")
put("weave = np.zeros_like(h); hem = np.zeros_like(h)", '''import layout; R_ = layout.of(piece); inr = lambda n: ((ouv[..., 0] > R_[n][0] - .004) & (ouv[..., 0] < R_[n][2] + .004) & (ouv[..., 1] > R_[n][1] - .004) & (ouv[..., 1] < R_[n][3] + .004)).astype(np.float32) if n in R_ else np.zeros_like(h)
weave = np.zeros_like(h); hem = np.zeros_like(h)''')
put("# ---- one normal map: old pattern (turned)", '''IV = of("bone") * inside; NEW = inr("M1"); import bone
al_, ac_, way_ = bone.lay(lab, boxes, px, pos[..., 2], wide); cloud = fbm(.075, 2, 3); fine_ = fbm(.006, 1, 2); r_i = np.isin(np.arange(len(idx)), np.unique(I[of("rim", "metal") * inside > 0])) & (wide > .0012) & (wide < .0075); ext = [np.ptp(np.stack([nd.minimum(pos[..., a], lab, idx + 1), nd.maximum(pos[..., a], lab, idx + 1)]), axis=0) for a in range(3)]; riv = np.stack([nd.mean(pos[..., a], lab, idx + 1) for a in range(3)], 1)[r_i & (np.max(ext, axis=0) < .020)]
warp = (noise(.050, 0) - .5) * .010 + (noise(.017, 1) - .5) * .0016; old_ = st(noise(.055, 2) + .22 * st(D, .022, .003), .44, .66); hair = bone.hairlines(al_, ac_, I, px, warp, .0125, .110, .55, 3) * old_ * IV * lit[I] * st(wide[I], .010, .020)
age = bone.cracks(lab, boxes, px, D, way_, IV * lit[I], pos, riv, .0024, 21) * IV; dots = bone.pores(px, st(fbm(.013, 0, 2), .62, .78) * st(noise(.070, 1), .50, .72) * lit[I], 5) * IV * st(wide[I], .004, .010); print("PAINT ivory: %d rivets, hairlines %.3f, cracks %.4f, pores %.4f" % (len(riv), hair[IV > 0].mean(), age[IV > 0].mean(), dots[IV > 0].mean()))
chip = st(edge, .20, .55) * st(fbm(.013, 2, 3), .56, .66) * IV; h += IV * (fine_ - .5) * .00010; h -= hair * .00010 + age * .00050 + dots * .00022 + chip * .00055
gild = of("rim", "metal") * st(met, .4, .7) * (1 - inr("S2")) * (1 - inr("BLADE")); rub = np.clip(st(fbm(.022, 1, 3) + .28 * edge, .56, .74), 0, 1) * gild; h -= rub * .00006
band = np.zeros_like(h); thr = np.zeros_like(h)
if piece == "chest" and (soft > 0).any():                             # the skirt's hem, measured on the cloth: q metres along it from the middle of the back, b metres above it
    g_ = (soft > 0).astype(np.float32); r_ = R_["S4"]; s_ = np.clip((np.clip((ouv[..., 0] - r_[0]) / (r_[2] - r_[0]), 0, 1) - .02) / .96, 0, 1); s_ = np.abs(2 * s_ - 1); b = ((ouv[..., 1] - r_[1]) / (r_[3] - r_[1]) - .030) / .955 * .36; P0 = np.load(os.path.join(dst, "work", "chest_soft.npz"))["P0"]; HALF = float(np.linalg.norm(np.diff(P0[-1], axis=0), axis=1).sum() / 2); q = s_ * HALF; e_ = (1 - s_) * HALF; aa = lambda d, w: st(d, w + .0007, w - .0004)
    n_ = max(round(HALF / .030), 1); t_ = np.abs(np.mod(q / HALF * n_, 1) - .5) * HALF / n_; tower = np.maximum(aa(np.abs(b - .0325), .0032), aa(t_, .0075) * (b > .032) * aa(b - .0450, 0.)); low_ = np.maximum.reduce([aa(np.abs(b - .0110), .0052), aa(np.abs(b - .0225), .0012), tower]); side_ = np.maximum(aa(np.abs(e_ - .0075), .0034), aa(np.abs(e_ - .0160), .0011)) * (b > .006); band = np.maximum(low_ * (e_ > .0075), side_) * g_ * (b > .003)
if piece == "shield": b_ = inr("S4") * lit[I] * (wide[I] > .02); band = np.maximum(st(np.abs(D - .0065), .0016, .0008), 0) * b_
thr = .5 + .5 * np.sin((pos[..., 0] + pos[..., 1] + pos[..., 2] * .8) / .00042); h += nd.gaussian_filter(band, .6) * (.0009 + .00025 * thr)
# ---- one normal map: old pattern (turned)''')
put('if C["inlay"]: q = st(cut', '''rg_ = np.random.default_rng(77); own_t = rg_.normal(0, 1, len(idx))[I].clip(-1.8, 1.8); own_h = rg_.normal(0, 1, len(idx))[I].clip(-1.8, 1.8); own_t = own_t * st(wide[I], .006, .016); own_h = own_h * st(wide[I], .006, .016)
deep = np.clip(st(1 - close, .03, .40) * 1.2 + st(1 - far, .10, .60) * .80, 0, 1); high = st(close, .86, .99) * st(far, .55, .95)
tone = 1 + .075 * own_t + .10 * (fine_ - .5) + .42 * (cloud - .5) + .22 * (big - .5); yel = np.clip(st(fbm(.050, 0, 3), .42, .60) * .95 + .16 * np.clip(own_h, 0, 2), 0, .8); tea = np.clip(st(fbm(.080, 1, 4), .50, .66) * .85 + .16 * np.clip(-own_h, 0, 2) + .60 * st(D, .013, .0015) * st(small, .30, .60) * (wide[I] > .012), 0, .85)
iv = lin * (tone * (1.07 - .07 * st(1.0 - pos[..., 2], 0, .9) * (piece not in ('sword', 'shield'))))[..., None]; iv = iv * (1 - yel[..., None]) + iv * np.array([.98, .925, .80], np.float32) * yel[..., None]; iv = iv * (1 - tea[..., None]) + iv * np.array([.75, .695, .615], np.float32) * tea[..., None]
pale = np.where(NEW > .5, 1., .30) * np.clip(st(edge, .10, .42) * st(small + .25 * edge, .34, .56) * .85 + .20 * high * st(cloud, .46, .66), 0, .85) * (.40 + .60 * st(wide[I], .006, .016)) * (.6 if piece == 'feet' else 1); iv = iv * (1 - pale[..., None]) + np.array([.74, .715, .665], np.float32) * shade[..., None] * pale[..., None]
q = (np.clip(deep * 1.15, 0, 1) * (.62 + .38 * st(small, .25, .6)) * .93)[..., None]; iv = iv * (1 - q) + np.array([.062, .047, .034], np.float32) * (.55 + .6 * cloud)[..., None] * q
q = np.clip(hair * .60 + age * .95 + dots * .55 + chip * .30, 0, .9)[..., None]; iv = iv * (1 - q) + np.array([.050, .039, .029], np.float32) * q; k_ = IV[..., None]; lin = lin * (1 - k_) + iv * k_
q = (inr('S2') * (piece == 'helm') * .85)[..., None]; lin = lin * (1 - q) + np.array([.0035, .0030, .0028], np.float32) * q; rou = np.maximum(rou, .8 * q[..., 0]); met = met * (1 - q[..., 0])
rou = np.clip(rou + .13 * HIDE_ * (1 - m), .2, .92)
rou = rou * (1 - IV) + IV * np.clip(np.where(NEW > .5, .52, .66) + .22 * deep + .16 * (cloud - .5) + .10 * (fine_ - .5) + .10 * tea + .12 * (hair + age) - .06 * pale - .05 * high, .45, .78)
q = (rub * .80)[..., None]; lin = lin * (1 - q) + np.array([.050, .024, .012], np.float32) * (.6 + .8 * small)[..., None] * q; met = met * (1 - .85 * rub); rou = np.clip(rou + .24 * rub + .10 * gild * (cloud - .3), .2, .95)
q = np.clip(band, 0, 1)[..., None] * .93; lin = lin * (1 - q) + np.array([.290, .172, .060], np.float32) * (.55 + .55 * thr + .5 * (small - .5))[..., None] * (.45 + .55 * shade)[..., None] * q; met = met * (1 - q[..., 0])
if C["inlay"]: q = st(cut''')
put("emi = emi * (shade", '''hard_ = of("rim", "metal") * inside; met = met * (nd.maximum_filter(hard_, 3) > 0); rou = np.where(of("cloth") > 0, np.maximum(rou, .87), np.where(of("hide") > 0, np.maximum(rou, .66), rou)); emi = emi * (shade''')
sys.argv[0] = F; exec(compile(T, F, "exec"), {"__name__": "__main__", "__file__": F})
