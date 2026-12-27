# the first zone's six: every kind's look in the chosen colours. Run inside paint_a.py; WHAT: veil, vial, gillhook, fangback, heart, thorn
K = lambda k: K_[k]; h = h * 1.; X0, Y0, Z0 = pos[..., 0], pos[..., 1], pos[..., 2]
def own(m, t, cols, r, me=0., relief=0., worn=None, k=.2):
    """a kind painted from nothing"""
    global h, met, emi
    if not m.any(): return
    h = np.where(m > 0, relief, h); emi = np.where(m[..., None] > 0, 0, emi); lay(ramp(np.clip(t, 0, 1), cols), m); tone(m, r); met = np.where(m > 0, me, met); WEAR[...] = np.where(m > 0, 0, WEAR); used(m, worn or cols[-1], k)
def glow(m, k, c):
    global emi
    emi = emi + (m * k)[..., None] * np.array(c, np.float32)
fib = lambda a, b, g=0: n2(u * a, v * b, g); base_ = lambda a=.5, b=.3: a * (small - .5) + b * (big - .5) - .5 * hollow
ink, spots, ed = st(np.abs(fbm(.018, 1, 3) - .5), .030, .004), st(fbm(.012, 2, 3), .60, .68), np.abs(u - .5) * 2
tu, ch, pe, ha, ca, sl = K("TUSK"), K("CHITIN"), K("PETAL"), K("HAFT"), K("CAST"), K("STEEL")
if WHAT in ("veil", "vial", "gillhook"):
    # the stalk: fibres, ochre in the hollows, bruises; warts and shelf caps: rings of growth; gills: dark roots, light that fades towards the rim
    g1, g2 = fib(26, 9), fib(60, 24, 1); own(tu, .60 + .42 * (g1 - .5) + .20 * (g2 - .5) + base_(.40, .25), ["3a2a1a", "8a6e4a", "cdb68c", "eee0c0", "fbf5e2"], .62 - .12 * g1, 0, .00038 * g1 + .00012 * g2, "fff8e6", .35); lin = lerp(lin, lin * hexa("a8744a"), tu * spots * .45)
    if ch.any():
        morel = (ch > 0) & (Z0 > .655) & (WHAT == "veil"); cap = {"veil": ["2a160c", "6a3c20", "a86c3c", "d8aa72", "f4e2bc"], "vial": ["3a2414", "865a34", "c49a64", "e8cfa0", "fbf0d6"], "gillhook": ["22140e", "5c3a24", "a47c50", "dcc298", "f6ead0"]}[WHAT]; ring = np.modf(v * 4.2 + .22 * (noise(.02, 0) - .5) * 2)[0]; ra = fib(46, 3); t = .20 + .52 * v ** 1.6 + .26 * (ring - .5) + .22 * (ra - .5) + base_(.40, .22); own(ch, t, cap, .50 + .15 * ra, 0, .00022 * ring + .00012 * ra, "fff2da", .35); lin = lerp(lin, hexa("1c1210"), ch * ~morel * (st(np.abs(v - .80), .045, .015) * .55))
        if morel.any():
            t = np.where(morel, .06 + .66 * st(v, .10, .85) + .42 * np.clip((Z0 - .70) / .14, 0, 1) * v + .3 * (small - .5) + .15 * (ra - .5), 0); m_ = morel.astype(np.float32); lay(ramp(np.clip(t, 0, 1), ["100a0a", "3c2214", "84522c", "c8965a", "f2e0b8"]), m_); h = np.where(morel, .0003 * small + .0002 * ra, h); d1, i1 = cells(.0044, 61, 2, m_); sp_ = st(d1[..., 0], .34, .16) * (i1 > .55) * st(v, .42, .12); glow(m_, 1.0 * sp_ + .10 * st(v, .30, .02), [.12, .62, 1.35]); lin = lerp(lin, hexa("8cd8ff"), m_ * sp_ * .8)
    if pe.any():
        lam = np.abs(np.modf(u * 40)[0] - .5) * 2; own(pe, .20 + .50 * v + .35 * lam + .3 * (small - .5), {"veil": ["3a2c22", "8a7458", "d0bc98", "f4e8cc"], "vial": ["3c2c22", "94785a", "dcc49c", "f8ecd0"], "gillhook": ["0a1c30", "1c5484", "58a8d0", "d0f0fa"]}[WHAT], .5, 0, .00025 * lam)
        glow(pe, {"veil": .16, "vial": .04, "gillhook": .62}[WHAT] * st(v, 1.0, .25) * (.35 + .65 * lam) * (.6 + .8 * small), [.10, .55, 1.15])
    cl, co, hd = K("CLOTH"), K("CORD"), K("HIDE")
    if cl.any(): w1, w2 = np.abs(np.sin(6.283 * (u * 26 + v * 3))), np.abs(np.sin(6.283 * (v * (70 if WHAT == "veil" else 46)))); weave = np.maximum(w1, w2); own(cl, .32 + .34 * weave + base_(.45, .4), ["0c1626", "1e3a5c", "3e6a92", "86aac4"] if WHAT == "veil" else ["2c241c", "6c5c46", "a89672", "dccdaa"], .78, 0, .0002 * weave, "a8c4d8" if WHAT == "veil" else "f0e4c8", .35)
    if hd.any(): g3 = noise(.0032, 0); own(hd, .40 + .35 * (g3 - .5) + base_(.55, .4) - .45 * ink, ["14161c", "343a44", "626a74", "9aa2a8"] if WHAT == "vial" else ["160c08", "3c2216", "6a4028", "a06e48"], .60, 0, .00016 * g3 - .0002 * ink, "b4bcc0" if WHAT == "vial" else "c08a5c", .5)
    if co.any(): tw = np.sin(6.283 * (u * 3 + v * 40)); own(co, .46 + .28 * tw + base_(.4, .2), {"veil": ["1c140c", "54402a", "9a7e56", "d0b688"], "vial": ["1c140c", "54402a", "9a7e56", "d0b688"], "gillhook": ["1a120c", "4c3826", "86694a", "bca07a"]}[WHAT], .8, 0, .0002 * tw)
if WHAT == "veil":
    fl, wi, pr = K("FLANGE"), K("WING"), K("PEARL"); own(fl, .74 + base_(.35, .15), ["7a98a8", "b8d0dc", "e4f0f4", "ffffff"], .42); glow(fl, .16 + .14 * small, [.30, .75, 1.10])
    if wi.any(): vn = st(np.abs(np.abs(np.modf(u * 24)[0] - .5) - .5), .10, .02); own(wi, .18 + .50 * v + .30 * (small - .5) + .25 * vn, ["0c2240", "1c4c80", "4a90c0", "a8dcf0"], .38, 0, .0001 * vn); glow(wi, .10 + .55 * v ** 2.0 * (.4 + small) + .14 * vn, [.08, .50, 1.10]); far = np.where(wi > 0, .5 + .5 * far, far); close = np.where(wi > 0, .6 + .4 * close, close)
    own(pr, .62 + .3 * (small - .5) + .3 * v, ["2a6ca0", "78c0e4", "d8f4fc", "ffffff"], .10); glow(pr, .55 + .2 * small, [.16, .72, 1.25])
if WHAT == "vial":
    ro, cr, pn, fa = K("ROSE"), K("CORE"), K("PANE"), K("FAN"); wx = Z0 > .42
    if ro.any(): g1 = fib(50, 4); own(ro, .36 + .34 * v + .30 * (g1 - .5) * ~wx + base_(.4, .2), ["2c0408", "7c1014", "c42c24", "f08058"], np.where(wx, .24, .50), 0, .0002 * g1 * ~wx, "f89a78", .4)
    if cr.any():
        aa = np.arctan2(Y0, X0); swirl = fbm(.020, 1, 4); st_ = .5 + .5 * np.sin(aa * 2 + Z0 * 150 + 7 * (swirl - .5)); mist = np.clip(st_ * .55 + .75 * (swirl - .3), 0, 1) * ip(Z0, [.350, .375, .425, .455], [.75, 1, .75, .10]); d1, i1 = cells(.0052, 71, 3, cr); sp_ = st(d1[..., 0], .13 + .16 * i1, .04) * (i1 > .30); d2, i2 = cells(.0110, 72, 3, cr); sp2 = st(d2[..., 0], .20, .06) * (i2 > .45)
        t = .06 + .58 * mist + .2 * (small - .5); own(cr, t, ["061a30", "0f4470", "2c88bc", "8cd8f0"], .07); lin = lerp(lin, hexa("e8fcff"), cr * np.maximum(sp_, sp2) * .85); glow(cr, .05 + .42 * mist ** 1.6, [.05, .42, .95]); glow(cr, np.maximum(sp_ * .75, sp2 * 1.1), [.45, .95, 1.25]); streak = st(np.abs(np.modf(aa / 6.2832 * 2 + .62)[0] - .5), .045, .02) * st(Z0, .358, .368) * st(Z0, .448, .438); lin = lerp(lin, hexa("f4fdff"), cr * streak * .45); far = np.where(cr > 0, .6 + .4 * far, far); close = np.where(cr > 0, 1, close)
    own(pn, .7 + .3 * (small - .5), ["3c6c84", "8cbccc", "d8f0f4", "ffffff"], .08)
    if fa.any(): d1, i1 = cells(.0026, 81, 3, fa); pit = st(d1[..., 0], .34, .20) * (i1 > .68); own(fa, .52 + .45 * (i1 - .5) + base_(.35, .2) - .6 * pit, ["3a1c0a", "8a4a1c", "cc8440", "ecb878"], .78, 0, -.0006 * pit + .0002 * small, "f4d0a0", .4)
if WHAT == "gillhook":
    if ca.any():
        wv = Z0 * 190 + 26 * (Y0 + .02) + 5 * np.exp(-((Z0 - .372) / .03) ** 2); lm = np.abs(np.modf(wv + 50)[0] - .5) * 2; cut = st(lm, .22, .05) * st(v, .02, .10) * st(v, .97, .90); g1 = n2(Z0 / .012, Y0 / .0013, 0); own(ca, .46 + .24 * (g1 - .5) + base_(.42, .32) + .10 * st(lm, .3, .5), ["12181e", "36424c", "707e8a", "b4c0c8"], .30 + .15 * small, .95, -.00022 * cut + .00004 * g1, "e4ecf0", .9); lin = lerp(lin, hexa("0c1a24"), ca * cut * .65)
    if sl.any(): g1 = n2(Z0 / .0012, v * 2, 0); own(sl, .66 + .20 * (g1 - .5) + .2 * (small - .5) - .22 * st(v, .75, 1), ["4c5a66", "9cacb8", "dae4ea", "ffffff"], .20 + .12 * g1, .97, .00003 * g1, "ffffff", .9)
def feathers(m, cols):
    x_ = np.abs(u - .5) * 2; b2 = n2((v * 60 - x_ * 9) * .8, x_ * 2, 0); own(m, .40 + .55 * (b2 - .5) + base_(.4, .2) + .2 * v, cols, .6, 0, .0001 * (b2 - .5))
if WHAT == "fangback":
    head, blade_ = Z0 < -.045, Z0 > .162; gu = ~head & ~blade_
    if ca.any():
        g1, sc_ = n2(Z0 / .016, Y0 / .0014, 0), st(fbm(.016, 1, 4), .55, .64); wrp = noise(.045, 0) + .45 * noise(.016, 1); fold = np.exp(-((np.modf(wrp * 11 + v * 3)[0] - .5) / .12) ** 2); d1, i1 = cells(.0085, 41, 2, ca); dish = np.clip(1 - (d1[..., 0] / .70) ** 2, 0, 1)
        t = np.where(blade_, .34 + .26 * (fold - .3) + .20 * (g1 - .5), .30 + .20 * (dish - .5) + .22 * (i1 - .5)) + base_(.40, .32); own(ca, t, ["080c12", "1c2632", "44566a", "90a6b8"], .32 + .18 * sc_ * ~blade_ + .10 * small, .94, np.where(blade_, .00003 * g1, .00034 * dish), "c8d6e0", .95); lin = lerp(lin, lin * hexa("9a7a60") * 1.2, ca * sc_ * ~blade_ * .4); bl_ = (ca > 0) & blade_; rr = np.full_like(h, 1.)
    if sl.any(): g1 = n2(Z0 / .0012, v * 2, 0); lip_ = K("LIGHT") * 0; own(sl, .60 + .22 * (g1 - .5) + .25 * (small - .5) - .30 * st(v, .75, 1), ["3a4654", "8a9aa8", "d2dee6", "ffffff"], .20 + .12 * g1, .97, .00003 * g1, "ffffff", .9)
    g1 = fib(18, 3); crk = st(np.abs(n2(u * 9, v * 2.2, 1) - .5), .035, .004); own(tu, .44 + .42 * st(v, .10, .75) + .22 * (g1 - .5) + base_(.35, .2) - .35 * crk, ["38261a", "8c7050", "cdb890", "f0e6cc", "fdf8ea"], .42 - .1 * v, 0, .0002 * g1 - .0003 * crk, "fffaf0", .4)
    ir, fa, hd, co = K("IRON"), K("FAN"), K("HIDE"), K("CORD"); own(ir, .36 + base_(.5, .3), ["0a0b0d", "24272c", "50565e", "9aa2aa"], .42, .92, .0001 * small, "c8ccd0", .9); feathers(fa, ["0e0f12", "2c2e34", "5c6068", "a0a4a8"]); g3 = noise(.0032, 0); own(hd, .40 + .35 * (g3 - .5) + base_(.55, .4) - .45 * ink, ["180b06", "46220f", "7c4522", "b87a48"], .56, 0, .00016 * g3 - .0002 * ink, "d09a66", .55); tw = np.sin(6.283 * (u * 3 + v * 40)); own(co, .46 + .28 * tw + base_(.4, .2), ["1c140c", "54402a", "9a7e56", "d0b688"], .8, 0, .0002 * tw)
if WHAT in ("heart", "thorn"):
    if ha.any():
        g1, g2 = fib(13, 9), fib(34, 26, 1); fur = st(np.abs(fib(9, 5, 2) - .5), .045, .006); t = .44 + .42 * (g1 - .5) + .24 * (g2 - .5) + base_(.42, .30) - .42 * fur; own(ha, t, ["140b07", "3c2415", "72492c", "ac7c50", "d8b488"] if WHAT == "heart" else ["12060a", "3a1412", "6c2a20", "a05238", "d49468"], .64, 0, .00055 * g1 + .00022 * g2 - .0005 * fur, "e4c294" if WHAT == "heart" else "dca47c", .45); ms = ha * st(fbm(.022, 0, 4) + .35 * hollow + .18 * nor[..., 2], .60, .72) * (WHAT == "heart"); lin = lerp(lin, ramp(tiny, ["1c2c0e", "4c6a22", "8aa444"]), ms * .70); h += ms * .00035 * tiny
    if tu.any():
        if WHAT == "heart": gr = fib(16, 7); g2 = fib(40, 16, 1); pol = st(v, .65, .97); own(tu, .48 + .50 * (gr - .5) + .2 * (g2 - .5) + .4 * (small - .5) - .6 * hollow * (1 - pol) + .30 * pol, ["3a281a", "8a7050", "c8b48e", "ece0c2", "fcf8ea"], .52 - .24 * pol, 0, (1 - pol) * .0005 * (gr - .5), "fffaf0", .5)
        else: gr = fib(16, 4); own(tu, .10 + .74 * v ** 1.15 + .24 * (gr - .5) + base_(.3, .2), ["2c0e0c", "6c2c20", "b0704a", "e6c290", "fbf0d4"], .40 - .14 * v, 0, .00022 * gr, "fff4dc", .3)
    lf, se, pr, hd, co, rp = K("LEAF"), K("SEAM"), K("PEARL"), K("HIDE"), K("CORD"), K("ROPE")
    if lf.any(): br = v * 7 - ed * 1.3; ln = np.maximum(st(np.abs(np.modf(br + 9)[0] - .5), .42, .485) * st(ed, .98, .85), st(ed, .09, .03)); aut = idh(own_ * 91.7) if WHAT == "heart" else own_ * 0; t = .40 + .30 * (small - .5) + .22 * (own_ - .5) + .26 * st(ed, .5, 1) + .20 * v; c0 = ramp(np.clip(t, 0, 1), ["0c2408", "245414", "4c8a26", "98bc4c"]); own(lf, t, ["0c2408", "245414", "4c8a26", "98bc4c"], .44, 0, -.0003 * ln, "c8dc80", .15); lin = lerp(lin, ramp(np.clip(t, 0, 1), ["3a2408", "8a5a14", "c89428", "ecd070"]), lf * st(aut, .60, .72) * .9); lin = lerp(lin, hexa("c4d87c"), lf * ln * .55); lin = lerp(lin, hexa("8a5a20"), lf * st(ed + .35 * (small - .5), .92, 1.05) * .5)
    if se.any(): g1 = fib(9, 18); own(se, .42 + .4 * (g1 - .5) + base_(.4, .2), ["10200c", "2e4c1a", "5c8030", "a0b45c"] if WHAT == "heart" else ["1a1e1a", "444c42", "78806c", "b4b89c"], .60, 0, .0003 * g1)
    if pr.any(): own(pr, .52 + .5 * (fbm(.010, 1, 3) - .5) + .3 * nor[..., 2] * .5, ["5c1c08", "b8480c", "f09024", "ffdc90"] if WHAT == "heart" else ["1c5448", "4c9484", "9cd0bc", "ecfaee"], .16); lin = lerp(lin, ramp(small, ["6c0c10", "c42a1c", "f48058"]), pr * (WHAT == "thorn") * (Z0 > 0))
    if hd.any(): g3 = noise(.0032, 0); own(hd, .42 + .35 * (g3 - .5) + base_(.55, .4) - .45 * ink, ["1c0f08", "4c2c16", "80502a", "b88650"], .58, 0, .00016 * g3 - .0002 * ink, "d2a068", .55)
    for m_, c_ in ((co, ["241a10", "5c4830", "a08860", "dcc69c"]), (rp, ["6a5438", "a88c60", "d8c294", "f4e8c8"])):
        if m_.any(): tw = np.sin(6.283 * (u * 3 + v * 40)); own(m_, .48 + .26 * tw + base_(.4, .2), c_, .8, 0, .0002 * tw)
    ir, go = K("IRON"), K("GOLD"); own(ir, .50 + base_(.5, .3), ["1c1e20", "4c5054", "8c9296", "d0d6d8"], .36, .92, .0001 * small, "f0f4f4", .9)
    if go.any() and WHAT == "thorn": own(go, .50 + .30 * (n2(v * 90, u * 4, 0) - .5) + base_(.5, .3), ["2c1a08", "7a5420", "c0923e", "f2d888"], .30, .95, .0001 * small, "fff0b8", .95)
    for m_ in (ca, sl):
        if m_.any(): g1 = n2(u * 220, v * 2.5, 0); own(m_, (.36 if m_ is ca else .64) + .24 * (g1 - .5) + .25 * (small - .5) + .14 * (big - .5) - .22 * st(v, .75, 1) * (m_ is sl), ["1c2420", "56645c", "a4b2a4", "e8f0e2"] if m_ is ca else ["48544c", "9aa89c", "dce6d8", "ffffff"], .22 + .12 * g1, .96, .00003 * g1, "ffffff", .9)
li = K("LIGHT")
if li.any() and WHAT != "gillhook":
    f_ = np.clip(.45 + 1.1 * (fbm(.010, 1, 3) - .5), 0, 1); core_ = st(ed, 1.0, .25); lam_ = {"fangback": ["7a1c02", "e8600c", "ffb03c", "ffe8a0"], "heart": ["2c5a08", "74b814", "ccf048", "f8ffc0"], "thorn": ["2c5a08", "6cb018", "c0ec48", "f4ffc0"]}.get(WHAT, ["0f5888", "58c0ec", "d8f8ff"]); own(li, .15 + .55 * f_ + .30 * core_, lam_, .24); glow(li, {"fangback": 1.05, "heart": .62, "thorn": .50}.get(WHAT, .6) * (.40 + .60 * f_), {"fangback": [1.8, .52, .06], "heart": [.62, 1.15, .10], "thorn": [.50, 1.10, .12]}.get(WHAT, [.2, .8, 1.3]))
