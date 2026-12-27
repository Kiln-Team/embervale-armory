"""python old.py: the weapons as they are now, laid out like a finished set in work/old, for the same pictures (their normal, metal and gloss pictures are flat: metal 0, roughness .7 is a guess)"""
import os, shutil
import numpy as np
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); F = os.path.join(H, "..", "..", "flameguard"); O = os.path.join(H, "work", "old"); os.makedirs(O + "/glb", exist_ok=True)
for k, (g, t) in {"falchion": ("meshy/falchion_fit.glb", "tex_meshy/falchion"), "sickle": ("sickle.glb", "tex"), "morning_star": ("morning_star.glb", "tex"), "scythe": ("scythe.glb", "tex"), "war_pick": ("war_pick.glb", "tex"), "shield": ("meshy/shield_fit.glb", "tex_meshy/shield"), "bow": ("bow_rigged.glb", "tex"), "flail": ("flail.glb", "tex")}.items():
    shutil.copy(os.path.join(F, g), os.path.join(O, "glb", k + ".glb")); d = os.path.join(O, "tex_src", k); os.makedirs(d, exist_ok=True); im = Image.open(os.path.join(F, t, "albedo_mip00.png")).convert("RGB"); im.save(d + "/base_color.png"); s = im.size
    for n, c in (("normal", (128, 128, 255)), ("metallic", (0, 0, 0)), ("roughness", (178,) * 3)): Image.new("RGB", s, c).save(d + "/%s.png" % n)
    np.save(d + "/emissive_linear.npy", np.zeros((s[1], s[0], 3), np.float32))
