"""python trial.py: a pack with nothing but our models, textures and pictures, taken from what gen_pack.py wrote on the copies (try.sh): ivoryrook.json beside it, built into $GEAR_WORK/ivoryrook/mod"""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); import gear_paths  # noqa: E402
import json
T = (gear_paths.WORK + "/ivoryrook/try/gear/sets/sets_v1/"); J = json.load(open(T + "sets_v1.json", encoding="utf-8")); mine = lambda n: n.startswith(("ivoryrook_", "set_checkplease", "set_lightinthewindow"))
J.update(id="emf_ivoryrook_trial", title="Ivory Rook (trial)", version="0.1.0", out=(gear_paths.WORK + "/ivoryrook/mod"), description="The Ivory Rook's models by themselves, for release/add_prop.py.", notes="", creatures=[], content_scripts=[],
         props=[p for p in J["props"] if mine(p["name"])], icons={k: v for k, v in J["icons"].items() if mine(k)})
assert len(J["props"]) == 9 and len(J["icons"]) == 8, (len(J["props"]), sorted(J["icons"]))
json.dump(J, open(T + "ivoryrook.json", "w", encoding="utf-8"), indent=1); print("trial pack:", [p["name"] for p in J["props"]], sorted(J["icons"]))
