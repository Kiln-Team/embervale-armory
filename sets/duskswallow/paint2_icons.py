"""The bag pictures from a second paint: blender -b --factory-startup --python duskswallow/paint2_icons.py -- <set> <folder of the paint2 set> ; then python duskswallow/paint2_icons.py --mips <set> <folder>. The set's own icons.py with other folders; -> <folder>/../icons"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); MIPS_ = "--mips" in sys.argv; s, F = [a for a in sys.argv if not a.startswith("-")][-2:]; OUT_ = os.path.normpath(os.path.join(F, "..", "icons")).replace("\\", "/"); T = open(os.path.join(ME, "..", s, "icons.py"), encoding="utf-8").read()
def put(a, b):
    global T
    assert T.count(a) == 1, (a, T.count(a)); T = T.replace(a, b)
put('OUT = os.path.join(ME, "icons")', 'OUT = %r' % OUT_); put("""('DST += NEW if""", "('BASE, HERE = HERE, HERE + NEW', %r), ('DST += NEW if" % ("BASE, HERE = HERE, %r" % F)); put('["%s_f", ' % s, '["%s", ' % F)
if s == "unlithour": put('WANT = [a for a in sys.argv if a in ("armour", "staff")] or ["armour", "staff"]', 'WANT = ["armour"]')
os.makedirs(OUT_, exist_ok=True); sys.argv = ["icons.py"] + (["--mips"] if MIPS_ else []); f = os.path.join(ME, "..", s, "icons.py"); exec(compile(T, f, "exec"), {"__name__": "__main__", "__file__": os.path.abspath(f)})
