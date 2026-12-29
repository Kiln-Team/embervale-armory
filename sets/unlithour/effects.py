"""python effects.py <the effects mod's folder, a copy>: adds the candle staff's cold flames: two blocks in blocks/gear_effects.json and the item in data/effects.json. Twice changes nothing new.
The flames carry no lamp: five lamps 14 cm above the drip plates lit those white at night, brighter than the flames. One weak lamp hangs above the middle candle instead.
The places are read from glb/staff.glb; the staff hangs on HandR, the default."""
import json, os, re, struct, sys
import numpy as np
ME = os.path.dirname(os.path.abspath(__file__)); D = sys.argv[1]; P = json.load(open(os.path.join(ME, "pack_guids.json"))); f, g = os.path.join(D, "data", "effects.json"), os.path.join(D, "blocks", "gear_effects.json")
BLOCKS = {
    "candle_flame": {"comment": "a small cold flame without a light", "particles": [
        {"rate": 24, "lifetime": [0.26, 0.46], "speed": [0.01, 0.05], "shape": {"sphere": 0.006}, "spread": "sphere", "size": {"linear": [0.062, 0.012]}, "color": ["#d8c8ff", "#8a58ff", "#3a14b0"], "intensity": 3, "alpha": {"keys": [[0, 0], [0.15, 0.8], [0.6, 0.5], [1, 0]]}, "blend": "additive", "emissive": 1, "gravity": 0.9, "drag": 1.0, "maxCount": 14},
        {"rate": 1.5, "lifetime": [0.8, 1.5], "speed": [0.02, 0.08], "shape": {"sphere": 0.01}, "spread": "sphere", "size": {"keys": [[0, 0.012], [0.7, 0.008], [1, 0]]}, "color": ["#e0d0ff", "#8a58ff"], "intensity": 5, "alpha": {"keys": [[0, 1], [0.7, 0.8], [1, 0]]}, "blend": "additive", "emissive": 1, "gravity": 0.35, "drag": 0.9, "maxCount": 4}]},
    "candle_lamp": {"comment": "the light of a few candles, hung away from the metal", "particles": [
        {"rate": 2, "lifetime": [0.9, 1.4], "speed": 0.01, "shape": {"sphere": 0.02}, "spread": "sphere", "size": {"keys": [[0, 0.2], [0.5, 0.26], [1, 0.2]]}, "color": ["#8a58ff", "#5a2ce0"], "intensity": 0.6, "alpha": {"keys": [[0, 0], [0.4, 0.12], [0.6, 0.12], [1, 0]]}, "blend": "additive", "emissive": 1, "maxCount": 4}],
        "light": {"color": "#a080ff", "radius": 2.5, "brightness": 0.35, "fadeIn": 0.25, "fadeOut": 0.4, "flicker": 0.25}}}


def tips():
    """the five highest points that stand by themselves"""
    b = open(os.path.join(ME, "..", "unlithour_f", "glb", "staff.glb"), "rb").read(); n = struct.unpack("<I", b[12:16])[0]; j = json.loads(b[20:20 + n]); p = []
    for m in j["meshes"]:
        for q in m["primitives"]: a = j["accessors"][q["attributes"]["POSITION"]]; v = j["bufferViews"][a["bufferView"]]; p.append(np.frombuffer(b, np.float32, a["count"] * 3, 28 + n + v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, 3))
    p = np.concatenate(p); p = p[p[:, 1] > .60]; o = []
    while len(o) < 5: t = p[p[:, 1].argmax()]; k = np.hypot(p[:, 0] - t[0], p[:, 2] - t[2]) < .05; o += [t] if k.sum() > 150 and all(np.hypot(*(t - q)[[0, 2]]) > .08 for q in o) else []; p = p[~k]
    return o


T = tips(); at = lambda q, d: ", ".join("%g" % round(float(x), 3) for x in q + np.array([0, d, 0])); L = ['        { "id": "flame%d", "block": "candle_flame", "at": [%s], "size": %g }' % (i + 1, at(t, -.044), 1. if not i else .85) for i, t in enumerate(T)] + ['        { "id": "lamp", "block": "candle_lamp", "at": [%s] }' % at(T[0], .16)]
new = '''    // five candles that burn cold
    "FiveToTwelve": {
      "guids": ["%s", "%s"],
      "effects": [
%s
      ]
    },
''' % (P["fivetotwelve"]["item"], P["kindled"]["fivetotwelve"]["item"], ",\n".join(L))
s = open(f, encoding="utf-8").read(); s = re.sub(r'    // five candles that burn cold\n    "FiveToTwelve": \{.*?\n    \},\n', "", s, flags=re.S); a = '    "HaloHelmet": {'; assert s.count(a) == 1 and "FiveToTwelve" not in s; open(f, "w", encoding="utf-8", newline="\n").write(s.replace(a, new + a))
raw = open(g, encoding="utf-8").read()
if "candle_flame" not in raw: a = '    "ember_fire": {'; assert raw.count(a) == 1; raw = raw.replace(a, "".join("    %s: %s,\n" % (json.dumps(k), json.dumps(v)) for k, v in BLOCKS.items()) + a); json.loads(raw); open(g, "w", encoding="utf-8", newline="\n").write(raw)
print("\n".join(L))
