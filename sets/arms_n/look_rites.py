# the khopesh: as the glaive's, and a raptor's scaled toes. Run inside paint_a.py
exec(compile(open(os.path.join(ME, "look_carrion.py"), encoding="utf8").read(), "look_carrion.py", "exec"))
ch = K_["CHITIN"]
if ch.any(): d_, i_ = cells(.0030, 7, 2, ch); g_ = st(d_[..., 1] - d_[..., 0], .02, .22); lay(ramp(np.clip(.40 + .35 * (i_ - .5) + .5 * (small - .5) + .2 * g_ - .5 * hollow, 0, 1), ["1a120a", "4e3a1e", "8e7038", "ccae6a"]), ch); h += ch * .00030 * g_; tone(ch, .48 + .2 * (1 - g_)); used(ch, "e6cc90", .4)
