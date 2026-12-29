"""fine/paint.py with the third paint of the Dusk Swallow, for the second mesh (make2.py): python duskswallow/paint3.py <src> <piece> <dst>. paint2.py goes on from here.
Copper only where a real rim is (collar, belt, knee, the leading feather of each wing), worn and tarnished; every other raised border belongs to its feather: the barbs run over it to the edge.
Feathers: vanes in metres, parted barbs, a blue-black shimmer of its own for each. Plates: dark grey steel, hammered, scratched; the belly embossed with small feathers. Leather brown and dull. The red of the swallow's throat: throat, breast, belt."""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); F = os.path.join(ME, "..", "fine", "paint.py"); T = open(F, encoding="utf8").read(); sys.path[:0] = [ME]
SET = {"all": dict(inlay=None, engrave=0, etch=None, lift=1.0, stitch=0, thread=.003, folds=.9, wear=.35, dents=0, scratches=0, dirt=.18, tool=None, edge=[.42, .42, .45], old_metal=0., even=1.)}


def put(old, new):
    global T
    assert T.count(old) == 1, (T.count(old), old); T = T.replace(old, new)


put("J = J.get(BASE, {});", "J = %r;" % SET)
put("m * st(small, .66, .76) * .30", "0")
put("# ---- one normal map: old pattern (turned)", '''import layout; from scipy.spatial import cKDTree; R_ = layout.of(piece); A3 = lambda *c: np.array(c, np.float32); lerp = lambda a, b, k: a * (1 - k[..., None]) + b * k[..., None]
inr = lambda n: ((ouv[..., 0] > R_[n][0] - .004) & (ouv[..., 0] < R_[n][2] + .004) & (ouv[..., 1] > R_[n][1] - .004) & (ouv[..., 1] < R_[n][3] + .004)).astype(np.float32) * inside if n in R_ else np.zeros_like(h)
VAN, PLA, RIM, COP_, DAR, LTH, SLK = inr("M2"), np.clip(inr("M1") + inr("BEAK"), 0, 1), inr("S1"), inr("COP"), inr("S2"), np.clip(inr("S3") + (inr("L_A") if piece == "feet" else 0) + (inr("L_B") + inr("L_SOLE") if piece in ("hands", "legs", "feet") else 0) + (inr("L_A") if piece == "hands" else 0) + (inr("S4") if piece == "rapier" else 0), 0, 1), np.clip(inr("TORSO") + inr("SLEEVE_L") + inr("SLEEVE_R") + (inr("S4") if piece != "rapier" else 0) + (inr("L_A") if piece == "legs" else 0), 0, 1); BLD = inr("BLADE")
X_, Y_, Z_ = pos[..., 0], pos[..., 1], pos[..., 2]
# ---- a feather's own places: x = across (-1..1), vv = metres from its tip, len_ = its length; the border takes them from the vane beside it
r_ = R_["M2"]; x_ = np.clip((ouv[..., 0] - r_[0]) / (r_[2] - r_[0]), 0, 1) * 2 - 1; ft_ = np.clip((ouv[..., 1] - r_[1]) / (r_[3] - r_[1]), 0, 1); len_ = np.clip(mv[I] * (r_[3] - r_[1]), .02, .6); wid_ = np.clip(mu[I] * (r_[2] - r_[0]) / 2, .004, .06); who_ = I.copy(); BRD = np.zeros_like(h)
if VAN.any() and RIM.any():
    k_ = np.argwhere(VAN > .5)[::3]; to_ = np.argwhere((RIM + DAR) > .5); d_, g_ = cKDTree(pos[k_[:, 0], k_[:, 1]]).query(pos[to_[:, 0], to_[:, 1]], workers=1, distance_upper_bound=.0075); hit = np.isfinite(d_); to_, g_ = to_[hit], k_[g_[hit]]; a, b, c, d = to_[:, 0], to_[:, 1], g_[:, 0], g_[:, 1]
    ft_[a, b] = ft_[c, d]; x_[a, b] = np.sign(x_[c, d]) * 1.; len_[a, b] = len_[c, d]; wid_[a, b] = wid_[c, d]; who_[a, b] = who_[c, d]; BRD[a, b] = RIM[a, b]
rg = np.random.default_rng(12); own1, own2, own3 = (rg.random(len(idx))[who_].astype(np.float32) for _ in range(3)); cx_, cy_, cz_ = (np.nan_to_num(nd.mean(q, lab, idx + 1))[who_] for q in (X_, Y_, Z_)); top_ = np.nan_to_num(nd.maximum(Z_, lab, idx + 1))[who_]; wide_x = np.nan_to_num(nd.maximum(np.abs(X_), lab, idx + 1))[who_]
# ---- which borders are copper
if piece == "chest": lead = BRD * ((top_ > 1.545) & (cy_ > .10)); real = RIM * (1 - BRD) * (((Z_ > 1.555) | ((Z_ > 1.050) & (Z_ < 1.112))) | ((np.abs(X_) < .02) & (Y_ < 0) & (Z_ < 1.40))); real = np.maximum(real, RIM * (Z_ > 1.555))
elif piece == "helm": lead = 0 * h; real = RIM * (np.abs(Z_ - 1.790) < .045) * (Y_ < -.02) * (1 - BRD) * .0
elif piece == "legs": lead = 0 * h; real = RIM * (1 - BRD) * (np.abs(Z_ - .530) < .105)
elif piece == "feet": lead = 0 * h; real = RIM * (1 - BRD) * ((Z_ > .43) | (np.hypot(nor[..., 0], nor[..., 1]) * 0 > 1))
elif piece == "rapier": lead = BRD * 0; real = RIM * (1 - BRD)
else: lead = 0 * h; real = 0 * h
# ---- small feathers embossed on plates that were bare: the belly, the nape
def scales(a, b, W, H):
    tone, hh, id_, ca_, cb_ = (np.zeros_like(h) for _ in range(5)); done = np.zeros(h.shape, bool)
    for back in (0, 1):
        r = np.floor(b / H) + 1 - back; x = a / W + .5 * np.mod(r, 2); q = (x - np.floor(x) - .5) * 2; k = 1 - (b - (r - 1) * H) / (H * 1.75); k = (r * H + .75 * H * 0 - b) / (H * 1.0) if False else ((r + .60) * H - b) / (H * 1.60); w = np.where(k < .45, 1., np.sqrt(np.clip(1 - ((k - .45) / .55) ** 2, 0, 1))); on_ = (k >= 0) & (k < 1) & (np.abs(q) <= w) & ~done
        e = np.clip((w - np.abs(q)), 0, 1) * W / 2; e = np.minimum(e, np.clip(1 - k, 0, 1) * H); u_ = np.mod(np.floor(x) * .618034 + r * .7548776, 1); hh = np.where(on_, .0010 * st(e, 0, .0022) + .0007 * np.clip(k, 0, 1) + .0005 * np.exp(-(q / .09) ** 2) + .00013 * np.cos((b / .0034 + np.abs(q) * W / 2 / .0034) * 2 * np.pi), hh); tone = np.where(on_, st(e, .0004, .0030) * (.55 + .45 * np.clip(k, 0, 1)), tone); id_ = np.where(on_, u_, id_); ca_ = np.where(on_, (np.floor(x) + .5 - .5 * np.mod(r, 2)) * W, ca_); cb_ = np.where(on_, r * H, cb_); done |= on_
    return tone, hh, id_, ca_, cb_
s_t = s_h = s_i = s_a = s_b = 0 * h; ra_ = .150 if piece == "chest" else .100
if piece in ("chest", "helm"): s_t, s_h, s_i, s_a, s_b = scales(np.arctan2(X_, -(Y_ - .02)) * ra_, Z_, .0300 if piece == "chest" else .0190, .0215 if piece == "chest" else .0150)
CUP = np.clip(lead + real + COP_, 0, 1); FEA = np.clip(VAN + BRD * (1 - lead), 0, 1); EDG = RIM * (1 - BRD) * (1 - np.clip(real, 0, 1))      # EDG: the rim of a plate, in the plate's own steel
if piece == "chest": RED = FEA * ((cy_ < -.02) & (np.abs(cx_) < .115) & (cz_ > 1.345) & (cz_ < 1.46))
elif piece == "helm": ang_ = np.abs(np.arctan2(X_, -Y_)); lo_z = np.nan_to_num(nd.minimum(Z_, lab, idx + 1))[I]; hi_z = np.nan_to_num(nd.maximum(Z_, lab, idx + 1))[I]; ac = np.abs(np.arctan2(cx_, -cy_)) + .20 * (own3 - .5); RED = FEA * ((cz_ > 1.800) & (cz_ < 1.848 + .006 * (own3 - .5)) & (cy_ < -.070) & (wide_x < .055) | (cz_ > 1.640) & (top_ < 1.775) & (ac < .50 + .55 * st(cz_, 1.64, 1.72)))
else: RED = np.zeros_like(h)
BRE = 0 * h; STE = np.clip(PLA + EDG + DAR * (1 - BRD), 0, 1) * (1 - BRE); STE = STE * (1 - np.clip(CUP, 0, 1))
# ---- vanes: barbs from the shaft outwards and to the tip, metres; some parted, the edge ragged where they end
fx_ = np.abs(x_); sp = .0044; vm = ft_ * len_; q_ = (vm + fx_ * wid_ * .95 + .0016 * (noise(.012, 1) - .5) + .0008 * np.sin(fx_ * 6)) / sp; barb = .5 + .5 * np.cos(q_ * 2 * np.pi); part_ = np.zeros_like(h); side = x_ > 0
for i_ in range(4):
    v0 = (np.mod(own1 * (3.1 + i_) + .27 * i_, 1) * .72 + .06) * len_; s_ = np.mod(own2 * 7 + i_ * .5, 1) > .5; dd = vm + fx_ * wid_ * .95 - v0; part_ = np.maximum(part_, st(np.abs(dd), .0012 + .0022 * fx_, .0004) * st(fx_, .35 + .4 * np.mod(own3 * (2 + i_), 1), 1.) * (side == s_))
part_ *= FEA; shaft = np.exp(-(fx_ / .070) ** 2) * VAN; groove = np.exp(-((fx_ - .17) / .06) ** 2) * VAN; rag = BRD * (1 - lead) * st(noise(.0042, 0) + .35 * (barb - .5), .56, .70)
h += FEA * ((barb - .5) * .00052 * st(fx_, .06, .22) - part_ * .00115 + shaft * .0011 - groove * .0004) - rag * .0006
EMB = np.zeros_like(h)
if piece in ("chest", "helm"):
    EMB = 0 * PLA * ((Z_ < 1.400) & (Z_ > 1.095) & (np.abs(X_) < .24) & (np.abs(nor[..., 2]) < .75) & (wide[I] > .030)) if piece == "chest" else 0 * h; EMB = EMB * st(D, .0035, .0065); h += s_h * EMB
# ---- steel: hammer marks, broad dents, nicks, scratches; copper: small blows
def cells(size, seed):
    p_ = pos / size; b_ = np.floor(p_).astype(int); d1 = np.full_like(h, 9.); id_ = np.zeros_like(h)
    for ox_ in (-1, 0, 1):
        for oy_ in (-1, 0, 1):
            for oz_ in (-1, 0, 1):
                c_ = b_ + [ox_, oy_, oz_]; k_ = (c_[..., 0] * 73856093 ^ c_[..., 1] * 19349663 ^ c_[..., 2] * 83492791 ^ seed) & 0xffff; r_ = np.stack([np.mod(k_ * .7548776662, 1), np.mod(k_ * .5698402910, 1), np.mod(k_ * .8191725134, 1)], -1); d_ = np.linalg.norm(c_ + r_ - p_, axis=-1); n_ = d_ < d1; id_ = np.where(n_, np.mod(k_ * .6180339887, 1), id_); d1 = np.where(n_, d_, d1)
    return d1.astype(np.float32), id_.astype(np.float32)
c1, cid = cells(.0155, 5); beat = (.35 + .65 * st(fbm(.10, 2, 2), .36, .60)) * (1 - EMB); h += STE * ((fbm(.060, 0, 3) - .5) * .0026 + beat * (np.minimum(c1, .9) ** 2 * .00062)); nk = cells(.016, 91); chip = np.clip(STE + CUP, 0, 1) * st(nk[0], .30, .16) * (nk[1] > .55) * st(edge + .6 * RIM, .15, .5); h -= chip * .00055; h += CUP * (fbm(.012, 1, 3) - .5) * .0007
bend = .004 * (noise(.05, 0) - .5); ac_ = np.where(np.abs(nor[..., 0]) > .7, Y_, X_)
def fine(i, w_, l_, lo, hi, s=0.): return st(nd.map_coordinates(G[i], [(ac_ + s * Z_ + bend) / w_, Z_ / l_ + 3.1 * i, I * .37 + 1.7 * i], order=1, mode="grid-wrap"), lo, hi)
scr = np.clip(np.maximum(fine(0, .0010, .045, .86, .96, .5) * st(fbm(.055, 1, 2), .48, .62), fine(1, .0012, .060, .90, .98, -.8) * st(fbm(.07, 2, 2), .48, .62)), 0, 1).astype(np.float32) * np.clip(STE + CUP, 0, 1); h -= scr * .00008
# ---- leather: creases
h -= LTH * st(np.abs(fbm(.030, 1, 3) - .5), .014, 0) * .00022
# ---- one normal map: old pattern (turned)''')
put('if C["inlay"]: q = st(cut', '''sh = lambda k: (1 - k + k * shade)[..., None]; cloud = st(fbm(.070, 2, 4), .30, .70); fleck = st(fbm(.011, 1, 3), .34, .66); hol = np.clip(hollow, 0, 1)
# feathers: from blue to teal and violet, feather by feather, black to the edge and the root; the gloss lies along the shaft
hue = own1[..., None]; ca, cb, cc = A3(.019, .034, .092), A3(.015, .042, .076), A3(.029, .029, .084); fc = np.where(hue < .5, ca + (cb - ca) * hue * 2 * .9, ca + (cc - ca) * (hue - .5) * 2 * .9); fc = fc * ((.60 + .75 * own2) if piece != "helm" else (.95 + .40 * (own2 - .5) * np.where(wid_ < .013, 1, .4)))[..., None]; gl_ = np.exp(-((fx_ - .34 - .12 * (own3 - .5)) / .16) ** 2) * st(ft_, .05, .35) * st(ft_, 1., .7) * (.5 + own3); fc = fc + (A3(.016, .040, .085) * gl_[..., None] + A3(.020, .008, .030) * (gl_ * st(ft_, .5, .2))[..., None]); lay = np.clip(1.10 - .62 * st(fx_, .25, 1.) , 0, 2) * (.50 + .62 * st(ft_, 1., .45)) * (1 + .30 * (noise(.030, 0) - .5)) * (1 + .22 * (barb - .5) * st(fx_, .06, .2))
fc = lerp(A3(.0095, .0105, .0150) * np.ones_like(fc), fc, np.clip(lay, 0, 1)); fc = fc * (1 - .75 * part_)[..., None] * (1 + .5 * shaft - .3 * groove)[..., None]
rc_ = lerp(A3(.085, .0160, .0085), A3(.235, .050, .0200), np.clip(.30 + .9 * (own2 - .3) + .5 * (cloud - .5), 0, 1)); rb = rc_ * (np.clip(1.15 - .55 * st(fx_, .3, 1), 0, 2) * (1 + .30 * (barb - .5)) * (1 - .7 * part_) * (1 + .3 * shaft))[..., None]; rb = lerp(rb, A3(.030, .012, .014) * np.ones_like(rb), .8 * st(ft_, .10, .0) * 0 + .55 * st(ft_, .70, 1.))
isred = np.clip(RED * FEA, 0, 1); lin = lerp(lin, lerp(fc, rb, isred) * sh(.75), FEA); met = np.where(FEA > .5, .85 * (1 - isred), met); rou = np.where(FEA > .5, np.clip(.47 + .10 * (small - .5) - .07 * shaft + .10 * part_ + .10 * st(fx_, .5, 1.) + .06 * (own3 - .5) + .16 * isred + .06 * (barb - .5), .30, .8), rou)
# steel: cool dark grey, each plate its own tone, bright at worn edges
tone_ = (np.random.default_rng(4).uniform(-1, 1, len(idx))[I] * .5 + (noise(.21, 2) - .5) * 1.2) * .22; sc = lerp(A3(.022, .033, .062), A3(.058, .080, .135), .45 * cloud + .40 * fleck + .15 * (.5 + (cid - .5) * (1 - EMB))) * (1 + tone_)[..., None]; sc = lerp(sc, A3(.030, .040, .062) * np.ones_like(sc), .40 * st(fbm(.040, 0, 4), .54, .70)); emb_ = EMB * (s_t > 0); sc = sc * (1 - EMB * (1 - (.38 + .78 * s_t) * (.62 + .72 * s_i)))[..., None]
if piece == "helm": sc = lerp(sc, sc * A3(.30, .34, .46), 1 - inr("BEAK")); sc = lerp(sc, sc * A3(.42, .40, .40), inr("BEAK"))      # the mask nearly black, the beak dark horn
rub = np.clip(st(edge, .10, .40) * st(small + .30 * (cloud - .5), .44, .60) * .75 + EDG * st(small, .40, .60) * st(fbm(.040, 2, 2), .42, .58) * .75 + .60 * scr + .40 * chip + .25 * EMB * st(s_t, .8, 1.) * st(small, .5, .65), 0, 1) * (1 - .9 * st(hol, .3, .7)); sc = lerp(sc, A3(.008, .012, .022) * np.ones_like(sc), .70 * hol); sc = lerp(sc, A3(.30, .35, .45) * np.ones_like(sc), .80 * rub)
lin = lerp(lin, sc * sh(.7), STE); met = np.where(STE > .5, 1., met); rou = np.where(STE > .5, np.clip(.50 + .12 * (small - .5) - .06 * (cloud - .5) + .045 * (cid - .5) * (1 - EMB) + .10 * (fleck - .5) - .13 * rub + .16 * hol + .04 * EMB, .33, .8), rou)
# the belly's laid feathers: cream at the breast, as the bird has it, through grey-blue to blue-black at the waist; their edges polished
if piece == "chest":
    q_id = PLA * (mv[I] > 0) * (wide_x < .245) * ((top_ > 1.10) & (top_ < 1.405)) * (np.nan_to_num(nd.maximum(Z_, lab, idx + 1) - nd.minimum(Z_, lab, idx + 1))[I] < .085) * (wid_ * 0 + 1); LAI = q_id; sx_ = np.clip((ouv[..., 0] - R_["M1"][0]) / (R_["M1"][2] - R_["M1"][0]), 0, 1) * 2 - 1; sv_ = np.clip((ouv[..., 1] - R_["M1"][1]) / (R_["M1"][3] - R_["M1"][1]), 0, 1); front_ = st(-cy_, -.01, .05); cream = LAI * front_ * st(cz_ + .035 * (own1 - .5) - .30 * np.maximum(np.abs(cx_) - .07, 0), 1.205, 1.300)
    bb_ = .5 + .5 * np.cos((sv_ * .060 + np.abs(sx_) * .016) / .0040 * 2 * np.pi); cr = lerp(A3(.300, .235, .160), A3(.520, .430, .310), np.clip(.5 + .7 * (own2 - .5) + .3 * (cloud - .5), 0, 1)) * ((.66 + .45 * st(sv_, 1., .35)) * (.92 + .14 * bb_))[..., None]; sc = lerp(sc, sc * (.70 + .60 * own2)[..., None], LAI); sc = lerp(sc, A3(.30, .37, .50) * np.ones_like(sc), .55 * LAI * st(np.abs(sx_), .86, .97) * st(small, .42, .60)); lin = lerp(lin, sc * sh(.7), LAI * STE); lin = lerp(lin, cr * sh(.8), cream); met = met * (1 - cream); rou = rou * (1 - cream) + .74 * cream; print("PAINT laid %.1f%%, cream %.1f%%" % (100 * LAI.mean(), 100 * (cream > .5).mean()))
# the throat: red felted feathers under the beak
if BRE.any(): fe = (.70 + .55 * s_t) * (1 + .25 * (s_i - .5)); rc2 = lerp(A3(.070, .0135, .0075), A3(.180, .038, .0160), np.clip(cloud * .7 + .3 * fleck, 0, 1)) * fe[..., None]; lin = lerp(lin, rc2 * sh(.75), BRE); met = met * (1 - BRE); rou = rou * (1 - BRE) + .72 * BRE
# copper: brown and dull, bright only where hands and cloth rub it; green in the corners; gone in places down to dark iron
worn_ = np.clip(st(small + .35 * (cloud - .5), .44, .62) * (.45 + .55 * st(edge, .05, .3)) + .45 * scr, 0, 1); lost = RIM * st(fbm(.026, 2, 3), .57, .64); cc_ = lerp(A3(.105, .046, .025), A3(.225, .098, .050), cloud); cc_ = lerp(cc_, A3(.560, .290, .165) * np.ones_like(cc_), .75 * worn_ * (1 - hol)); cc_ = lerp(cc_, A3(.050, .072, .055) * np.ones_like(cc_), .45 * st(fbm(.018, 1, 4), .56, .68) * (1 - worn_)); cc_ = lerp(cc_, A3(.034, .030, .029) * np.ones_like(cc_), np.clip(.75 * hol + .9 * lost, 0, .92))
lin = lerp(lin, cc_ * sh(.7), CUP); met = np.where(CUP > .5, 1 - .5 * st(fbm(.018, 1, 4), .56, .68) * (1 - worn_), met); rou = np.where(CUP > .5, np.clip(.50 - .16 * worn_ + .12 * (small - .5) + .12 * hol + .12 * lost, .28, .8), rou)
# leather: brown, matt, paler where it bends; the belt red
lc = lerp(A3(.0200, .0150, .0150), A3(.050, .0370, .0350), np.clip(.7 * cloud + .3 * fleck, 0, 1)); lc = lerp(lc, A3(.110, .082, .070) * np.ones_like(lc), .55 * st(edge, .10, .45) * st(small, .40, .58)); 
if piece == "chest": belt_ = LTH * ((Z_ > 1.045) & (Z_ < 1.12)); lc = lerp(lc, lerp(A3(.048, .0115, .0075), A3(.120, .028, .0140), cloud), belt_)
lin = lerp(lin, lc * sh(.7), LTH); met = np.where(LTH > .5, 0., met); rou = np.where(LTH > .5, np.clip(.74 + .14 * (small - .5) - .08 * st(edge, .1, .45), .62, .92), rou)
# cloth: midnight blue, clearly not leather and not steel
k_ = lin.mean(-1, keepdims=True); k_ = k_ / max(float(np.median(k_[SLK > .5])) if (SLK > .5).any() else 1., 1e-4); lin = lerp(lin, A3(.0070, .0125, .0360) * np.clip(k_, .45, 1.8), .85 * SLK); met = np.where(SLK > .5, 0., met); rou = np.where(SLK > .5, np.clip(.86 + .08 * (small - .5), .7, .95), rou)
if BLD.any(): lin = lerp(lin, lin * (1 - .35 * st(fbm(.030, 1, 4), .50, .66) - .25 * scr)[..., None], BLD); rou = np.where(BLD > .5, np.clip(rou + .06 + .10 * (small - .5), .20, .6), rou)
if C["inlay"]: q = st(cut''')
put("emi = emi * (shade", '''for n_, on_ in (("feathers", FEA), ("copper", CUP), ("steel", STE), ("embossed", EMB), ("red", RED), ("leather", LTH), ("cloth", SLK)):
    if (on_ > .5).sum() > 300: import gamelight; m_ = (on_ > .5) & inside; a_ = np.median(lin[m_], 0); print("PAINT made tone %s %.1f%%: albedo %s, noon sRGB %s, rough %s, metal %.2f" % (n_, 100 * m_.sum() / inside.sum(), a_.round(3), (gamelight.game(a_) * 255).round().astype(int), np.percentile(rou[m_], [5, 50, 95]).round(2), met[m_].mean()))
emi = emi * (shade''')
sys.path.append(os.path.join(ME, "..", "pose")); sys.argv[0] = F; exec(compile(T, F, "exec"), {"__name__": "__main__", "__file__": F})
