"""blender --background --factory-startup --python arms_n/pair_icons.py -- [key ...]: the bag pictures of the new pairs, pairs_n/icons/<key>, as pairs_throw_trial/icons.py (FINE=1) makes them"""
import os
os.environ["FINE"] = "1"; H0 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pairs_throw_trial"); F0 = os.path.join(H0, "icons.py"); W0 = os.path.join(H0, "..", "pairs_n"); s = open(F0, encoding="utf8").read()
def once(a, b):
    global s; assert s.count(a) == 1, a; s = s.replace(a, b)
for a, b in (("fenstalker_f/tex_src/knife", "fenfang_n/tex_src/knife"), ("dunewalker_f/tex_src/kukri", "kukri_n/tex_src/kukri"), ("glasswing_f/tex_src/knife", "darner_n/tex_src/knife"), ("silverhart_f/tex_src/knife", "stagknife_n/tex_src/knife"), ("viper_f/tex_src/fang", "fang_n/tex_src/fang"), ("snapdec_f/tex_src/hatchet", "snap_n/tex_src/hatchet"), ("springjaw_f/tex_src/trap", "springtrap_n/tex_src/trap")): once(a, b)
once('sc.render.film_transparent = True;', 'H = W0; os.makedirs(os.path.join(H, "work"), exist_ok=True); sc.render.film_transparent = True;'); once('"icons_f" if FINE else "icons"', '"icons"')
exec(compile(s, F0, "exec"), {"__name__": "__main__", "__file__": F0, "W0": W0})
