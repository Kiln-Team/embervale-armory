"""blender --python duskswallow/gap3.py -- <out> <pose ...>: view.py's distances (helm to chest, hand, weapon; both bodies) for a finished set out of any folder, SET_=<folder of duskswallow_f>. NOSHOT=1: no pictures"""
import os
ME = os.path.dirname(os.path.abspath(__file__)); T = open(os.path.join(ME, "view.py"), encoding="utf8").read(); a = "FINE = os.path.join(ME, '..', 'duskswallow_f') if os.environ.get('FINE') else None"; assert T.count(a) == 1
T = T.replace(a, "FINE = %r" % os.environ["SET_"]); f = os.path.join(ME, "view.py"); exec(compile(T, f, "exec"), {"__name__": "__main__", "__file__": f})
