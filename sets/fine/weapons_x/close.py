"""blender -b --factory-startup --python cpu.py -- close.py <out.png> <piece> <folder> <z from> <z to>: two near views (from the side and from half in front) of one stretch of a weapon, with its finished pictures"""
import os, re, sys
A = sys.argv[sys.argv.index("--") + 1:]; out, piece, d, a, b = A[0], A[1], A[2], float(A[3]), float(A[4]); L = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "look.py"); s = open(L, encoding="utf8").read(); m = re.search(r"; STILL_ = True\n", s)
s = s[:m.start()] + '; c[2] = %f; O = [("a", side, c, %f), ("b", side + oth * 1.1 + np.eye(3)[2] * .25, c, %f)]' % ((a + b) / 2, b - a, b - a) + s[m.start():]; sys.argv = ["x", "--", out[:-4], piece, d]
for x, y in (('"OPTIX"', '"NONE"'), ('device = "GPU"', 'device = "CPU"'), ("samples = 32", "samples = 20; sc.cycles.use_denoising = True")): s = s.replace(x, y)
exec(compile(s, L, "exec"), {"__name__": "__main__", "__file__": L})
