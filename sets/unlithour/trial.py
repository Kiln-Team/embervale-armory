"""python trial.py: a pack with nothing but our models, textures and pictures, taken from what gen_pack.py wrote on the copies (try.sh): unlithour.json beside it, built into $GEAR_WORK/unlithour/mod"""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); import gear_paths  # noqa: E402
import json
T = (gear_paths.WORK + "/unlithour/try/gear/sets/sets_v1/"); J = json.load(open(T + "sets_v1.json", encoding="utf-8")); mine = lambda n: n.startswith(("unlithour_", "set_fivetotwelve"))
J.update(id="emf_unlithour_trial", title="Lady of the Unlit Hour (trial)", version="0.1.0", out=(gear_paths.WORK + "/unlithour/mod"), description="The Lady of the Unlit Hour's models by themselves, for release/add_prop.py.", notes="", creatures=[], content_scripts=[],
         props=[p for p in J["props"] if mine(p["name"])], icons={k: v for k, v in J["icons"].items() if mine(k)})
assert len(J["props"]) == 8 and len(J["icons"]) == 7, (len(J["props"]), sorted(J["icons"]))
json.dump(J, open(T + "unlithour.json", "w", encoding="utf-8"), indent=1); print("trial pack:", [p["name"] for p in J["props"]], sorted(J["icons"]))
