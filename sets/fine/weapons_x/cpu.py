"""blender ... --python cpu.py -- <script> <its args>: runs a script of sets/fine with the processor in place of the graphics card (far less memory), pictures with fewer samples"""
import os, sys
i = sys.argv.index("--"); f = os.path.abspath(sys.argv[i + 1]); sys.argv = sys.argv[:i + 1] + sys.argv[i + 2:]
s = open(f, encoding="utf8").read().replace('"OPTIX"', '"NONE"').replace('device = "GPU"', 'device = "CPU"').replace("S.cycles.samples = 48", "S.cycles.samples = 8").replace("samples = 32", "samples = 20; sc.cycles.use_denoising = True")
sys.path.insert(0, os.path.dirname(f)); exec(compile(s, f, "exec"), {"__name__": "__main__", "__file__": f})
