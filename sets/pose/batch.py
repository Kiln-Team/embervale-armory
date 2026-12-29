"""blender --python sets/pose/batch.py -- "script.py arg arg" "script.py arg" ...: several short jobs in one Blender, one after the other, each with its own modules; so only one turn at the shared lock is needed"""
import os, runpy, sys, time, traceback
SETS = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); ME = os.path.join(SETS, os.environ.get("SET", "pose")); PATH, ENV = list(sys.path), dict(os.environ)
for job in sys.argv[sys.argv.index("--") + 1:]:
    a = job.split(); env = [x for x in a if "=" in x and not x.endswith(".py")]; a = [x for x in a if x not in env]; t = time.time(); os.environ.clear(); os.environ.update(ENV); os.environ.update(x.split("=", 1) for x in env); sys.path[:] = PATH; sys.argv = [os.path.join(ME, a[0]), "--", *a[1:]]
    for n, m in list(sys.modules.items()):
        if os.path.normcase(getattr(m, "__file__", None) or "").startswith(os.path.normcase(SETS)): del sys.modules[n]
    print("BATCH", job, flush=True)
    try: runpy.run_path(sys.argv[0], run_name="__main__")
    except SystemExit: pass
    except Exception: traceback.print_exc()
    print("BATCH done %.0f s" % (time.time() - t), flush=True)
