"""python ivoryrook/count.py [set_f folder]: points and triangles of the finished pieces"""
import glob, json, os, struct, sys
D = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ivoryrook_f")
for f in sorted(glob.glob(os.path.join(D, "glb", "*.glb"))):
    b = open(f, "rb").read(); j = json.loads(b[20:20 + struct.unpack("<I", b[12:16])[0]]); p = [q for m in j["meshes"] for q in m["primitives"]]; print(os.path.basename(f), sum(j["accessors"][q["attributes"]["POSITION"]]["count"] for q in p), "points", sum(j["accessors"][q["indices"]]["count"] for q in p) // 3, "triangles", len(p), "parts")
