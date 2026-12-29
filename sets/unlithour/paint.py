"""fine/paint.py with this set's own settings and its embroidery: python unlithour/paint.py <src> <piece> <dst>.
The gown: a border of dull silver over the hem (broken rings with eleven strokes, stars between them, small flames above), a narrow band up both sides of the slit; a running vine along the edges of the bodice, the bell sleeves, the hennin's band. The mask: a hairline crack mended with silver over the left cheek. The hem's rings glow faintly."""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); F = os.path.join(ME, "..", "fine", "paint.py"); T = open(F, encoding="utf8").read(); sys.path.insert(0, ME); PIECE = sys.argv[2]
SET = {"all": dict(inlay=None, engrave=0, etch=None, lift=1.0, stitch=0, thread=.0026, weave=.55, folds=.35, wear=.40, dents=.06, scratches=.14, dirt=.34, tool=None, edge=[.56, .55, .60], old_metal=1.0, even=.5, grime=[.045, .040, .055], brocade="star", brocade_size=.085, brocade_power=.13),
       "staff": dict(dents=.10, scratches=.18, wear=.5, dirt=.28)}


def put(old, new):
    global T
    assert T.count(old) == 1, (T.count(old), old); T = T.replace(old, new)


put("m * st(small, .66, .76) * .30", "0"); put("J = J.get(BASE, {});", "J = %r;" % SET)
put('st(D, .040, .045)); h += weave * .00035', 'st(D, .040, .045)) * np.maximum(soft, inr("M1") * (np.abs(pos[..., 0]) < .235) * (pos[..., 1] < 9)); h += weave * .00004')
put('if C["brocade"] and piece in ("chest", "hood", "hat"):', 'if C["brocade"] and piece in ("chest", "hands"):')
put("weave = np.zeros_like(h); hem = np.zeros_like(h)", '''import layout; R_ = layout.of(piece); inr = lambda n: ((ouv[..., 0] > R_[n][0] - .004) & (ouv[..., 0] < R_[n][2] + .004) & (ouv[..., 1] > R_[n][1] - .004) & (ouv[..., 1] < R_[n][3] + .004)).astype(np.float32) if n in R_ else np.zeros_like(h)
weave = np.zeros_like(h); hem = np.zeros_like(h)''')
put("# ---- one normal map: old pattern (turned)", '''silver = np.zeros_like(h); ember = np.zeros_like(h); aa = lambda d, w: st(d, w + .00075, w - .00045)
if piece == "chest" and (soft > 0).any():                             # the gown, measured on the cloth: q metres along the hem from the middle of the back, b metres above it
    g_ = (soft > 0).astype(np.float32); r_ = R_["M2"]; s_ = np.abs(np.clip(((ouv[..., 0] - r_[0]) / (r_[2] - r_[0]) - .02) / .96, 0, 1) * 2 - 1); kk = (.985 - (ouv[..., 1] - r_[1]) / (r_[3] - r_[1])) / .955; zz_ = dict(np.load(os.path.join(dst, "work", "chest_soft.npz"))); P0 = zz_["P0"]; half = np.linalg.norm(np.diff(P0, axis=1), axis=2).sum(1) / 2; rowk = (.985 - .955 * 0 - 0) * 0 + np.r_[0, .028, .075, np.linspace(.14, 1, len(P0) - 4), 1.013]; HALF = float(half[-2]); wide_ = np.interp(kk, rowk, half); b = (1 - kk) * .98; q = s_ * HALF; n_ = round(HALF / .098 - .5) + .5; cell = HALF / n_; c_ = np.mod(q / cell + .5, 1) - .5; a = c_ * cell; a2 = (np.abs(c_) - .5) * cell; B0 = .064
    rr = np.hypot(a, b - B0); an = np.arctan2(a, b - B0); ring = aa(np.abs(rr - .0270), .0016) * (np.abs(an) > .30); t_ = np.mod(an / (2 * np.pi) * 12 + .5, 1) - .5; stroke = aa(np.abs(t_) * rr * 2 * np.pi / 12, .0011) * st(rr, .0172, .0184) * st(rr, .0238, .0226) * (np.abs(an) > .27); flame = aa(np.abs(a) - .0046 * np.clip(np.sin(np.clip((b - B0 + .0105) / .0240, 0, 1) * np.pi), 0, 1) ** .8, 0.) * (b > B0 - .0105) * (b < B0 + .0135)
    x_, y_ = np.abs(a2), np.abs(b - B0); star = aa(np.sqrt(x_ + 1e-9) + np.sqrt(y_ + 1e-9) - .128, 0.) if False else aa((np.sqrt(x_) + np.sqrt(y_)) ** 2 - .0165, 0.); dots = aa(np.hypot(x_, y_ - .0255), .0022)
    cords = np.maximum.reduce([aa(np.abs(b - .0170), .0024), aa(np.abs(b - .0235), .0010), aa(np.abs(b - .1045), .0010), aa(np.abs(b - .1100), .0024)]); up = b - .113; fin = np.maximum(aa(np.abs(a) - .0060 * np.clip(np.sin(np.clip(up / .036, 0, 1) * np.pi), 0, 1) ** 1.2 * (1 - .25 * up / .036), 0.) * (up > 0) * (up < .036), aa(np.abs(a2) - .0038 * np.sin(np.clip(up / .020, 0, 1) * np.pi), 0.) * (up > 0) * (up < .020))
    e_ = (1 - s_) * wide_; band = np.maximum.reduce([aa(np.abs(e_ - .0085), .0020), aa(np.abs(e_ - .0330), .0011), aa((np.sqrt(np.abs(e_ - .0208)) + np.sqrt(np.abs(np.mod(b / .034, 1) - .5) * .034)) ** 2 - .0098, 0.)]) * (kk > .05); low_ = np.maximum.reduce([ring, stroke, flame, star, dots, cords, fin]) * (e_ > .036); low_ = np.maximum(low_, np.maximum.reduce([aa(np.abs(b - .0170), .0024)]) * (e_ > .0085)); band = band * (b > .0170)
    silver = np.maximum(low_, band) * g_ * (b > .004); ember = np.maximum.reduce([ring, stroke, flame, star]) * (e_ > .036) * g_ * (b > .03) * (b < .10); weave = weave * (1 - g_ * st(b, .150, .135)) * (1 - g_ * st(e_, .045, .037))
if piece in ("chest", "hands", "helm"):                                # a vine between two threads along the edges of the stiff pieces
    big_i = nd.maximum(D, lab, idx + 1); on_ = of("cloth") * (soft < .5) * lit[I] * (big_i[I] > .024)
    if piece == "chest": on_ = on_ * inr("M1") * (pos[..., 2] > .99) * (pos[..., 2] < 1.462) * (np.abs(pos[..., 0]) < .235)
    if piece == "hands": on_ = on_ * inr("M1")
    if piece == "helm": on_ = on_ * inr("M2") * (big_i[I] < .035) * 0
    gy, gx = np.gradient(nd.gaussian_filter(D / px, 2)); run3 = np.where(np.abs(gx) > np.abs(gy), np.arange(S)[:, None], np.arange(S)[None]) * px; k_ = 1.35 if piece == "hands" else 1.; w3 = 2 * np.pi * run3 / (.030 * k_); y3 = (D - .0150 * k_) / (.0050 * k_)
    vine = aa(np.abs(y3 - .62 * np.sin(w3)) * .0050 * k_ * .72, .0010); leaf = aa(np.hypot((np.mod(run3 / (.015 * k_) + .5, 1) - .5) * .015, (y3 + .45 * np.sign(np.sin(w3))) * .0050 * k_ * .8), .0022 * k_)
    silver = np.maximum(silver, np.maximum(np.maximum(vine, leaf) * (np.abs(y3) < 1.4), np.maximum(aa(np.abs(D - .0062 * k_), .0009), aa(np.abs(D - .0240 * k_), .0009))) * on_)
threads = .5 + .5 * np.sin((pos[..., 0] + pos[..., 1] + pos[..., 2] * .8) / .00042); h += nd.gaussian_filter(silver, .6) * (.0011 + .00025 * threads); h -= (nd.gaussian_filter(silver, 2.4) * (1 - silver)) * .0004
crack = np.zeros_like(h)
if piece == "helm":                                                   # the hairline crack: from the brow over the left cheek to the jaw, two short branches
    x, zz = pos[..., 0], pos[..., 2]; on_ = inr("FACE") * (nor[..., 1] < .2)
    def mended(crack):                                              # in a function: the short names are the painter's, too
        def rough(L, n, a, rg):                                           # each stretch broken again and again, less each time: no even zigzag
            L = [np.array(q) for q in L]
            for _ in range(n): L = [q for p0, p1 in zip(L, L[1:]) for q in (p0, p0 + (p1 - p0) * rg.uniform(.34, .66) + np.array([p0[1] - p1[1], p1[0] - p0[0]]) * rg.normal(0, a))] + [L[-1]]
            return L
        rg = np.random.default_rng(1107)
        for L_, w0, w1, n in (([(.0575, 1.7490), (.0500, 1.7330), (.0462, 1.7185), (.0385, 1.7050), (.0372, 1.6900), (.0312, 1.6760), (.0290, 1.6640)], .00046, .00012, 3), ([(.0481, 1.7255), (.0405, 1.7225), (.0352, 1.7165)], .00026, .00004, 3), ([(.0385, 1.7050), (.0440, 1.6985), (.0462, 1.6905)], .00022, .00004, 3), ([(.0372, 1.6900), (.0325, 1.6880), (.0298, 1.6845)], .00020, .00004, 2)):
            L_ = rough(L_, n, .13, rg); m = len(L_) - 1; wd = [(w0 + (w1 - w0) * i / m) * rg.uniform(.55, 1.6) for i in range(m + 1)]
            for i, ((x0, z0), (x1, z1)) in enumerate(zip(L_, L_[1:])): t_ = np.clip(((x - x0) * (x1 - x0) + (zz - z0) * (z1 - z0)) / ((x1 - x0) ** 2 + (z1 - z0) ** 2), 0, 1); d_ = np.hypot(x - x0 - t_ * (x1 - x0), zz - z0 - t_ * (z1 - z0)); w_ = wd[i] + (wd[i + 1] - wd[i]) * t_; crack = np.maximum(crack, st(d_, w_ + .00048, w_ - .00012) * np.clip(w_ / .00026, .35, 1))
        return crack
    crack = mended(crack)
    crack = crack * on_; h += crack * .00030
# ---- one normal map: old pattern (turned)''')
put('if C["inlay"]: q = st(cut', '''q = np.clip(silver, 0, 1)[..., None] * .94; lin = lin * (1 - q) + np.array([.235, .228, .262], np.float32) * (.62 + .5 * threads + .35 * (small - .5))[..., None] * shade[..., None] * q; met = met * (1 - q[..., 0]) + .72 * q[..., 0]; rou = rou * (1 - q[..., 0]) + .46 * q[..., 0]
q = crack[..., None]; lin = lin * (1 - q) + np.array([.20, .195, .23], np.float32) * q; met = met * (1 - crack) + .9 * crack; rou = rou * (1 - crack) + .36 * crack; emi = emi + (ember[..., None] * np.array([.075, .020, .235], np.float32)).astype(np.float32)
if piece == "helm": up_ = st(pos[..., 2], 1.86, 2.17) * inr("S4") * (pos[..., 1] > .13); lin = lin * (1 - .62 * up_)[..., None]      # the veil: darker towards its top
if C["inlay"]: q = st(cut''')
sys.argv[0] = F; exec(compile(T, F, "exec"), {"__name__": "__main__", "__file__": F})
