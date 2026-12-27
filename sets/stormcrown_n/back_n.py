"""fine/back.py for this folder's chest, with the set's own cloak (stormcrown/cloak): what lies under the cloak on the upper back goes in, as on the current chest"""
import os, sys
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); f = os.path.abspath(os.path.join(H, "fine", "back.py")); s = open(f, encoding="utf8").read(); a = 'os.path.join(H, s, "cloak", "cloth.json")'; assert a in s
d = os.path.join(H, "stormcrown_n_f", "work", "chest_deep.glb"); [os.remove(d) for _ in "x" if os.path.exists(d)]      # the start is always the chest that was just finished
sys.argv = [f, "stormcrown_n"]; exec(compile(s.replace(a, 'os.path.join(H, "stormcrown", "cloak", "cloth.json")'), f, "exec"), {"__name__": "__main__", "__file__": f})
