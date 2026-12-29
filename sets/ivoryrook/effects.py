"""python effects.py <the effects mod's folder, a copy>: adds the lamp behind the tower shield's window: a block in blocks/gear_effects.json and the item in data/effects.json. Twice changes nothing new.
The window's glass glows by itself (its picture); this is only the little light it throws. It hangs 18 cm in front of the glass, or it would bleach the shield (the candle staff). Its place is read from glb/shield.glb and
the picture; a shield hangs on ArmL and x is its front."""
import json, os, re, struct, sys
import numpy as np
ME = os.path.dirname(os.path.abspath(__file__)); D = sys.argv[1]; P = json.load(open(os.path.join(ME, "pack_guids.json"))); f, g = os.path.join(D, "data", "effects.json"), os.path.join(D, "blocks", "gear_effects.json"); FINE = os.path.join(ME, "..", "ivoryrook_f")
BLOCK = {"comment": "the light a small lit window throws; next to nothing to see of itself", "particles": [
    {"rate": 2, "lifetime": [0.9, 1.4], "speed": 0.01, "shape": {"sphere": 0.02}, "spread": "sphere", "size": {"keys": [[0, 0.16], [0.5, 0.2], [1, 0.16]]}, "color": ["#ffb040", "#e08a20"], "intensity": 0.5, "alpha": {"keys": [[0, 0], [0.4, 0.08], [0.6, 0.08], [1, 0]]}, "blend": "additive", "emissive": 1, "maxCount": 4}],
    "light": {"color": "#ffb048", "radius": 2.2, "brightness": 0.3, "fadeIn": 0.3, "fadeOut": 0.4, "flicker": 0.12}}


def window():
    """the middle of the lit glass, in the shield's own frame"""
    b = open(os.path.join(FINE, "glb", "shield.glb"), "rb").read(); n = struct.unpack("<I", b[12:16])[0]; j = json.loads(b[20:20 + n]); a = j["meshes"][0]["primitives"][0]["attributes"]
    def get(k, c): q = j["accessors"][a[k]]; v = j["bufferViews"][q["bufferView"]]; return np.frombuffer(b, np.float32, q["count"] * c, 28 + n + v.get("byteOffset", 0) + q.get("byteOffset", 0)).reshape(-1, c)
    p, uv = get("POSITION", 3), get("TEXCOORD_0", 2); e = np.load(os.path.join(FINE, "tex_src", "shield", "emissive_linear.npy")).max(2); S = len(e); q = p[e[np.clip(((1 - uv[:, 1]) * S).astype(int), 0, S - 1), np.clip((uv[:, 0] * S).astype(int), 0, S - 1)] > .2]; assert len(q) > 20 and np.ptp(q[:, 2]) < .12, (len(q), q.min(0), q.max(0)); return (q.min(0) + q.max(0)) / 2


w = window() + [.18, 0, 0]; line = '        { "id": "window", "block": "window_lamp", "slot": "ArmL", "at": [%s] }' % ", ".join("%g" % (round(float(x), 3) + 0.) for x in w)
new = '''    // somebody left a light on
    "LightInTheWindow": {
      "guids": ["%s", "%s"],
      "effects": [
%s
      ]
    },
''' % (P["lightinthewindow"]["item"], P["kindled"]["lightinthewindow"]["item"], line)
s = open(f, encoding="utf-8").read(); s = re.sub(r'    // somebody left a light on\n    "LightInTheWindow": \{.*?\n    \},\n', "", s, flags=re.S); a = '    "HaloHelmet": {'; assert s.count(a) == 1 and "LightInTheWindow" not in s; open(f, "w", encoding="utf-8", newline="\n").write(s.replace(a, new + a))
raw = open(g, encoding="utf-8").read()
if "window_lamp" not in raw: a = '    "ember_fire": {'; assert raw.count(a) == 1; raw = raw.replace(a, "    %s: %s,\n" % (json.dumps("window_lamp"), json.dumps(BLOCK)) + a); json.loads(raw); open(g, "w", encoding="utf-8", newline="\n").write(raw)
print(line)
