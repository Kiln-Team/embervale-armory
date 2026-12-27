# tooth, scales, chitin, coral, storm: the round's last weapons. Run inside paint_a.py, WHAT is fang, claw, coralwand, gaff or storm
K = lambda k: K_[k]
def irid(x): return ramp(np.modf(np.abs(x))[0], ["f0c4cc", "f6e6d2", "c4ecd6", "a4d4ea", "c0b4ea", "eab8d8", "f0c4cc"])
tu = K("TUSK")
if tu.any():
    gr = n2(u * 18, v * 2.4 + own_ * 9, 0); g2 = n2(u * 46, v * 3, 1); ck = st(np.abs(fbm(.020, 1, 3) - .5), .010, .002) * st(small, .50, .66); P_ = {"claw": ["1c0f0a", "4a2614", "8a4c22", "d09048"], "viperbow": ["4a4024", "a89a68", "e0d6b0", "fbf6e4"], "gaff": ["3a3626", "8a8260", "c8c09a", "eeeacc"]}.get(WHAT, ["4a3218", "a08050", "dcc89c", "f8f0d8"]); t = np.clip(.60 + .30 * (gr - .5) + .14 * (g2 - .5) + .45 * (small - .5) + .25 * (big - .5) + .16 * st(v, .3, 1.) - .7 * hollow - .4 * ck, 0, 1); c = ramp(t, P_)
    if WHAT == "fang": rt = st(pos[..., 2], .22, .11) * (pos[..., 2] > .09); c = lerp(c, c * np.array([.72, .50, .28], np.float32), rt * .85); ring_ = np.exp(-((np.modf(pos[..., 2] * 95 + .5 * noise(.02, 0))[0] - .5) / .14) ** 2) * st(pos[..., 2], .24, .12); c = lerp(c, c * .7, ring_ * .5); h -= tu * .00025 * ring_
    lay(c, tu); h -= tu * (.00012 * gr + .00026 * ck); tone(tu, .36 if WHAT == "fang" else .48); used(tu, "fff6e0", .5)
po = K("PORC")
if po.any():
    ln = n2(pos[..., 2] / .0024, v * 2, 0); ed_ = st(v, .30, .0)
    if WHAT == "claw": t = np.clip(.30 + .62 * ed_ + .35 * (small - .5) + .16 * (ln - .5) - .30 * st(v, .6, 1.), 0, 1); lay(ramp(t, ["2a0e06", "7a3410", "c87a22", "f2bc58", "ffe6a4"]), po); emi = np.where(po[..., None] > 0, hexa("c86a14") * (.05 + .10 * ed_ * small)[..., None], emi); tone(po, .16 + .10 * (ln - .5))
    else: t = np.clip(.62 + .35 * ed_ + .3 * (small - .5) + .14 * (ln - .5), 0, 1); c = ramp(t, ["8a6c40", "d2bc8c", "f4ead0", "fffaf0"]); rt = st(pos[..., 2], .22, .11); lay(lerp(c, c * np.array([.72, .50, .28], np.float32), rt * .8), po); tone(po, .20)
    h -= po * .00004 * ln; used(po, "fff4dc", .4)
ch = K("CHITIN")
if ch.any():
    if WHAT in ("fang", "viperbow"):
        d_, i_ = cells(.0036, 7, 2, ch); g_ = st(d_[..., 1] - d_[..., 0], .02, .20); dm = np.clip(1 - (d_[..., 0] / .7) ** 2, 0, 1); ban = st(np.sin(pos[..., 2] * 150 + 3.2 * fbm(.03, 0, 2)), .15, .45); t = np.clip(.38 + .30 * (i_ - .5) + .34 * (dm - .5) + .3 * (small - .5) - .6 * hollow, 0, 1); c = ramp(t, ["04140c", "0e3a20", "2c7238", "8cb450"]); c2 = ramp(t, ["0a0c06", "2a2c12", "6a6424", "d0be62"]); c = lerp(c, c2, ban * .8); lay(c, ch); lin = lerp(lin, lin * .30, ch * (1 - g_) * .8); h += ch * (.00055 * g_ * (.5 + .5 * dm)); tone(ch, .30 + .3 * (1 - g_)); used(ch, "d8e08a", .3)
    else: d_, i_ = cells(.0075, 7, 2, ch); d2, i2 = cells(.0028, 9, 2, ch); pit = st(d2[..., 0], .30, .12); t = np.clip(.36 + .4 * (small - .5) + .35 * (big - .5) + .2 * (i_ - .5) + .3 * line(n2(u * 7, v * 40, 0) - .5, .12) - .5 * hollow, 0, 1); lay(ramp(t, ["120604", "3a160a", "7a3414", "c0702c"]), ch); lin = lerp(lin, lin * .5, ch * pit * .6); h += ch * (-.00022 * pit + .00020 * np.clip(1 - (d_[..., 0] / .7) ** 2, 0, 1)); tone(ch, .28 + .2 * (small - .5)); used(ch, "e8a858", .45)
el = K("ELYTRA")
if el.any():
    if WHAT in ("fang", "viperbow"): d_, i_ = cells(.0030, 17, 2, el); g_ = st(d_[..., 1] - d_[..., 0], .02, .20); lay(ramp(np.clip(.55 + .4 * (i_ - .5) + .4 * (small - .5) - .5 * hollow, 0, 1), ["1a1c08", "56581c", "a89a3c", "ecdc8a"]), el); lin = lerp(lin, lin * .35, el * (1 - g_) * .7); h += el * .00030 * g_; tone(el, .32)
    else: gl = n2(u * 40, v * 2.2, 0); rg_ = np.modf(v * 9)[0]; en = st(v, .70, .98); t = np.clip(.30 + .35 * (small - .5) + .3 * (big - .5) + .24 * (gl - .5) + .42 * en - .5 * hollow, 0, 1); lay(ramp(t, ["100604", "35120a", "74290f", "bc6420", "eeae50"]), el); pit = st(noise(.0024, 1), .74, .86); h -= el * (.00022 * pit + .00006 * gl + .00010 * line(rg_ - .5, .08)); lin = lerp(lin, lin * .55, el * pit * .5); tone(el, .20 + .16 * (small - .5)); used(el, "f0b060", .5)
pt = K("PETAL")
if pt.any(): lay(ramp(np.clip(.45 + .5 * (small - .5) + .25 * line(n2(u * 14, v * 3, 0) - .5, .1) - .5 * hollow, 0, 1), ["2a0a10", "6e2430", "b05a58", "dc9a86"]), pt); tone(pt, .25)
co = K("CORAL")
if co.any(): pd_, pi_ = cells(.0050, 31, 2, co); pol = st(pd_[..., 0], .30, .14); ringp = np.exp(-((pd_[..., 0] - .34) / .07) ** 2); gr = n2(u * 9, v * 22, 0); t = np.clip(.16 + .66 * v ** 1.2 + .35 * (small - .5) + .20 * (gr - .5) - .45 * hollow, 0, 1); c = ramp(t, ["4a0c2c", "9a2458", "d8508a", "f496b4", "ffe4ea"]); c = lerp(c, hexa("ffe0ea"), pol * .30 * (pi_ > .45)); c = lerp(c, c * .55, ringp * .30); lay(c, co); h += co * (.00038 * ringp - .00028 * pol + .00018 * (gr - .5)); tone(co, .50 - .1 * pol); used(co, "ffd4e2", .35)
for nm, m in (("WING", K("WING")), ("FAN", K("FAN"))):
    if not m.any(): continue
    s_ = np.abs(u - .5) * 2
    if WHAT == "coralwand": vn = line(n2(u * 9, v * 26, 0) - .5, .10); t = np.clip(.30 + .55 * v + .4 * (small - .5) - .2 * vn, 0, 1); lay(ramp(t, ["7a2458", "b8589a", "5a9ab0", "2ec4b8", "a8f4e4"]), m); h -= m * .0002 * vn; tone(m, .30)
    elif WHAT == "gaff": ry = st(np.abs(np.modf(u * 7)[0] - .5), .36, .48); t = np.clip(.38 + .4 * (small - .5) + .3 * (big - .5) - .3 * ry + .2 * v, 0, 1); lay(ramp(t, ["04181c", "0c4048", "1e7c78", "6ac8ac"]), m); h += m * .0002 * ry; tone(m, .34)
    else:
        br = v * 60 - s_ * 9; b2 = n2(br * .8, s_ * 2, 0); C_ = ["0a1224", "1c3054", "3c5c8c", "86a4c8"] if nm == "WING" else ["2c3440", "5c6876", "98a4b0", "dce4ea"]; t = np.clip(.42 + .55 * (b2 - .5) + .4 * (small - .5) + .35 * (own_ - .5) + .2 * (big - .5), 0, 1); c = ramp(t, C_); bar_ = st(np.abs(np.modf(v * 4.5 + .35 * s_)[0] - .5), .28, .40); c = lerp(c, c * .42, bar_ * .55); tp_ = st(v + .12 * (b2 - .5) - .10 * s_, .74, .92); c = lerp(c, ramp(b2, ["b8c8d8", "f2f8fc"]) if nm == "WING" else hexa("16243e") * (.7 + .8 * b2)[..., None], tp_ * .85); lay(c, m); h += m * .00010 * (b2 - .5); tone(m, .46 + .2 * (b2 - .5)); used(m, "b0bcc8", .1)
ca = K("CAST")
if ca.any(): d1, i1 = cells(.0135, 41, 2, ca); dish = np.clip(1 - (d1[..., 0] / .72) ** 2, 0, 1); wrp = noise(.050, 0) + .45 * noise(.018, 1) + .20 * noise(.007, 2); fold = np.modf(wrp * 11 + v * 5)[0]; fl_ = np.exp(-((fold - .5) / .12) ** 2); pat = ca * st(fbm(.040, 0, 4) + .25 * hollow, .64, .74); t = np.clip(.34 + .18 * fl_ + .40 * (small - .5) + .30 * (big - .5) + .14 * (i1 - .5) - .4 * hollow, 0, 1); lay(ramp(t, ["0a1014", "1e2c34", "445862", "94a8ae"]), ca); lay(ramp(np.clip(.45 + .8 * (small - .5), 0, 1), ["0e3a38", "2c7a6c", "74baa0"]), pat * .55); h += ca * (-.00060 * dish + .00008 * fl_ + .00010 * pat); tone(ca, .34 + .3 * pat); met = np.where(ca > 0, .92 - .6 * pat, met); used(ca, "c4d4d6", .8)
sl = K("STEEL")
if sl.any(): L_ = pos[..., 2] + .45 * pos[..., 1]; gl = n2(L_ / .0011, v * 1.4, 0); g2 = n2(L_ / .0032 + 7, v * 1.6, 1); t = np.clip(.62 + .20 * (gl - .5) + .13 * (g2 - .5) + .14 * (small - .5) + .40 * st(v, .16, .11) - .34 * st(v, .78, .98), 0, 1); lay(ramp(t, ["343c42", "87929a", "cbd4da", "f8fbfc"]), sl); h -= sl * .00006 * gl; tone(sl, .28 + .16 * (gl - .5)); met = np.where(sl > 0, .82, met); used(sl, "ffffff", .8)
ro_ = K("ROPE")
if ro_.any(): f_ = np.sin(6.283 * (u * 9 + v * 160)); lay(ramp(np.clip(.45 + .22 * f_ + .6 * (small - .5) - .4 * hollow, 0, 1), ["141a20", "36424e", "6c7c8a", "aab8c2"] if WHAT in ("storm", "fenfang") else ["1a120a", "4a3a22", "86704a", "c0a878"]), ro_); h += ro_ * .00010 * f_; tone(ro_, .82)
ha = K("HAFT")
if ha.any(): gr = n2(u * 24, v * 7, 0); g2 = n2(u * 8, v * 4, 1); t = np.clip(.42 + .42 * (gr - .5) + .55 * (g2 - .5) + .4 * (small - .5) + .2 * e, 0, 1); lay(ramp(t, ["0c0d10", "26282e", "4c4e54", "84868a"]), ha); burn = ha * st(np.abs(fbm(.030, 1, 3) - .5), .014, .002) * st(small, .5, .62); lin = lerp(lin, hexa("06080c"), burn); emi += (burn * .5)[..., None] * hexa("4aa0ff"); h -= ha * (.00026 * gr + .0003 * burn); tone(ha, .58 + .15 * (gr - .5)); used(ha, "9a9c9e", .5)
cr = K("CORE")
if cr.any():
    if WHAT == "storm": wx = pos + (np.stack([noise(.050, 0), noise(.050, 1), noise(.050, 2)], -1) - .5) * .05; cl = fbm(.040, 0, 5); sw = np.modf(2.2 * noise(.060, 1) + 1.3 * cl)[0]; cloud = np.clip(.5 + 1.6 * (cl - .5) + .5 * (sw - .5), 0, 1); vein = st(np.abs(fbm(.045, 1, 4) - .5), .030, .002) * st(noise(.05, 2), .42, .55); vein = np.maximum(vein, .8 * st(np.abs(fbm(.026, 2, 3) - .5), .018, .001) * st(noise(.04, 0), .5, .62)); lay(lerp(ramp(cloud, ["0c1630", "24407a", "5a8cc8", "c8e4fa"]), hexa("ffffff"), vein), cr); emi = np.where(cr[..., None] > 0, ramp(cloud, ["061030", "143a8a", "3c8ce0", "a8dcff"]) * (.20 + .55 * cloud ** 1.5)[..., None] + hexa("d8f0ff") * (vein * 1.5)[..., None], emi); h += cr * .0004 * (cloud - .5); tone(cr, .18)
    else: sw = noise(.045, 0) * 2.0 + noise(.018, 1) * .8 + v * .8; hue = irid(sw); swl = st(np.abs(np.modf(sw * 2.2)[0] - .5), .28, .02); lay(hue * .60 + hexa("bfeef2") * .35, cr); emi = np.where(cr[..., None] > 0, (hexa("6cdcf0") * .75 + hue * .25) * (.20 + .60 * swl * (.5 + small) + .35 * st(noise(.03, 2), .55, .8))[..., None], emi); tone(cr, .10)
