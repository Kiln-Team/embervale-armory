"""python ribs/soft_r.py <set>: kit3/softchest.py on <set>_r_f. The stiff coat keeps the weights ribs.py gave it (chains.torso would cut the armpit hard again); the cloth goes through chains.torso as always"""
import os, runpy, sys
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "kit3"); sys.path.insert(0, H); import chains
old = chains.torso
def torso(pos, skin): f = sys._getframe(1); return old(pos, skin) if f.f_locals["r"] is f.f_globals["g"] else (skin, 0)
chains.torso = torso; s = sys.argv[1]; sys.argv = ["softchest.py", s + "_r_f"]; runpy.run_path(os.path.join(H, "softchest.py"), run_name="__main__")
f = os.path.join(H, "..", s + "_r_f", "soft", "chest.json"); t = open(f).read().replace('"%s_r_f' % s, '"%s_f' % s); open(f, "w").write(t)
