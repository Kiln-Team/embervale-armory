"""material_mipNN.png (red metal, green roughness) for every weapon of sets_v1, from Meshy's metallic and roughness
pictures, into the texture folders the pack reads; four Blenders at a time.   python metal_maps.py [key ...]"""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); import gear_paths  # noqa: E402
import importlib.util, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
SETS = os.path.dirname(HERE)
B = gear_paths.BLENDER
T = (gear_paths.EMF + "/blender/material_maps.py")


def config(folder):
    s = importlib.util.spec_from_file_location(folder, os.path.join(SETS, folder, "weapon_config.py"))
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    return m.WEAPONS


jobs = {}
for folder in ("weapons_trial", "greataxe_v2"):
    for k, w in config(folder).items():
        jobs[k] = (os.path.join(SETS, folder, "tex", k), os.path.join(SETS, "meshy_text", w["folder"], w["sub"], w["id"] + "_tex0_"))
jobs.pop("greataxe", None)   # replaced by greataxe2
jobs["axe"] = (os.path.join(SETS, "axe_trial", "tex"), os.path.join(SETS, "meshy_text/A3_howler_axe/tex1/01a2a3c8-3993-7588-9527-f00598469226_tex0_"))
jobs["mace"] = (os.path.join(SETS, "mace_trial", "tex"), os.path.join(SETS, "meshy_text/M4_armillary_sun/tex2/01a2a438-e2d0-7654-9c2c-410ebd6b8611_tex0_"))


def one(k):
    out, src = jobs[k]
    if not os.path.isdir(out):
        return "%s: no folder %s" % (k, out)
    r = subprocess.run([B, "-b", "--factory-startup", "--python-exit-code", "1", "--python", T, "--", out, "--roughness", src + "roughness.png",
                        "--metallic", src + "metallic.png", "--material-size", "1024"], capture_output=True, text=True)
    return "%s: %s" % (k, next((l for l in r.stdout.splitlines() if l.startswith("MAPS")), "FAILED " + r.stdout[-300:] + r.stderr[-300:])[:60])


with ThreadPoolExecutor(4) as ex:
    for line in ex.map(one, sys.argv[1:] or list(jobs)):
        print(line)
