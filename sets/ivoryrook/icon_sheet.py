"""python icon_sheet.py: ours beside pictures of other sets -> ../ivoryrook_f/work/icons.png"""
import os
from PIL import Image
ME = os.path.dirname(os.path.abspath(__file__)); I = os.path.join(ME, "icons"); O = os.path.join(ME, "..", "sets_v1", "icons_f"); a = ["ivoryrook_" + k for k in ("helm", "chest", "hands", "legs", "feet", "cloak")] + ["set_checkplease", "set_lightinthewindow"]; b = ["stormcrown_" + k for k in ("helm", "chest", "hands", "legs", "feet", "cloak")] + ["w_stormstaff", "w_heartshield"]
s = Image.new("RGB", (256 * 8, 512), (52, 48, 46))
for y, (d, L) in enumerate(((I, a), (O, b))):
    for x, k in enumerate(L):
        f = os.path.join(d, k, "albedo_mip00.png")
        if os.path.exists(f): im = Image.open(f).convert("RGBA").resize((256, 256)); s.paste(im, (x * 256, y * 256), im)
s.save(os.path.join(ME, "..", "ivoryrook_f", "work", "icons.png"))
