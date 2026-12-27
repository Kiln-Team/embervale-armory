"""python kit3/count.py <glb ...>: vertices and triangles as the pack will hold them (limit 65,535 vertices a piece)"""
import json, struct, sys
for f in sys.argv[1:]:
    b = open(f, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; j = json.loads(b[20:20 + n]); v = t = 0
    for m in j["meshes"]:
        for q in m["primitives"]: v += j["accessors"][q["attributes"]["POSITION"]]["count"]; t += j["accessors"][q["indices"]]["count"] // 3
    print("%-50s %6d vertices %6d triangles%s" % (f, v, t, "   TOO MANY" if v > 65535 else ""))
