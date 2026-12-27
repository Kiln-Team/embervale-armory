"""Blender (headless): the Stormcrown Warden, round N: stormcrown_v2/make.py with a mask and clouds of its own: make.py -- helm|chest. The mask: a thunderbird of beaten copper: a face that curves round
the head with full cheeks and deep eyes, brows like folded wings, a hooked beak with its cere and a lower jaw. The clouds: flat scrolls cut from sheet metal, a bead along both edges, no thicker than they
need to be. Everything new lies in the place S4 (S4 is not used by the old helm; on the chest it was the clouds'), so that repaint.py finds it. All else is the old script, unchanged."""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); V2 = os.path.join(ME, "..", "stormcrown_v2", "make.py"); s = open(V2, encoding="utf8").read()
def once(a, b):
    global s; assert s.count(a) == 1, (s.count(a), a[:80]); s = s.replace(a, b)
i, j = s.index("    lit = lambda x, z, o=.02, b=.0"), s.index("    # feathers swept back over the skull"); s = s[:i] + "    lit = lambda x, z, o=.02, b=.0: head(np.asarray(x, float), np.asarray(z, float), o, b); mask()\n" + s[j:]
i, j = s.index("    # the collar of cloud: rolls all round the neck"), s.index("    collar(1.470, 1.585"); s = s[:i] + "    cloud_collar()\n" + s[j:]
once("; th = np.linspace(-np.pi, np.pi, 49); tube(skin(th[None], np.array([1.492]), .046, False)[0], 0.0300 * (1 + .16 * np.sin(th * 9)), p.S4, \"cloud\", 9, 5)", "")
i, j = s.index("def volute("), s.index("def rod("); s = s[:i] + s[i:j].replace("def volute(", "def rolled(") + "import own\nfrom own import *  # noqa\ndef volute(c, n, up, R, r, hand=1, place=None, *a, **k): (own.volute if place == S.p.S4 else rolled)(c, n, up, R, r, hand, place, *a, **k)      # the small brass curls on the belt stay\n\n\n" + s[j:]; sys.path.insert(0, ME)
exec(compile(s, V2, "exec"), {"__name__": "__main__", "__file__": os.path.join(ME, "make.py")})
