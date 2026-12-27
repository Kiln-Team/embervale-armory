"""blender ... --python fast.py -- <script> <its args>: a script of sets/fine as it is, but with at most $MOST triangles after rounding"""
import os, sys
i = sys.argv.index("--"); f = os.path.abspath(sys.argv[i + 1]); sys.argv = sys.argv[:i + 1] + sys.argv[i + 2:]; s = open(f, encoding="utf8").read(); m = os.environ.get("MOST")
if m and "most=45000" in s: s = s.replace("most=45000", "most=" + m)
sys.path.insert(0, os.path.dirname(f)); exec(compile(s, f, "exec"), {"__name__": "__main__", "__file__": f})
