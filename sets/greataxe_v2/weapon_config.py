"""Twin Howler greataxe, second model (the big crescents), for make_weapons.py. Metres; weapon frame as in
../weapons_trial/weapon_config.py (grip at the origin, length along +y, edges along +-z, thin in x)."""
WEAPONS = {
    # The hand sits 0.35 above the butt (the first greataxe: 0.45) and the lower horns are 75 mm shorter than Meshy
    # made them: else the rear horn stands 5-8 cm inside the right shoulder and chest in the carry pose (carry_check.py).
    # Its tip is now as far from the hand (0.68) as the first greataxe's. Haft slimmed from 72 to 51 mm.
    "greataxe2": {"folder": "G3_twin_howler_greataxe", "sub": "mesh2_tex2", "id": "01a2a540-b39e-73f9-9d25-f9a085fd9664",
                  "glow": "greataxe2", "axes": ("z", "y", "-x"), "length": 1.65, "grip_from_butt": 0.35,
                  "slim": ((0.50, 0.71), (0.56, 0.84), (0.86, 0.84), (0.95, 1.0)),
                  "horns": {"z": 0.125, "top": 0.98, "lift": 0.075},
                  "close": (("head", (0, 1.0, 0), (1, 0, 0), 0.95), ("wolf_p", (0, 1.08, 0.2), (1, 0, 0), 0.30), ("wolf_n", (0, 1.08, -0.2), (1, 0, 0), 0.30),
                            ("back_p", (0, 1.08, 0.2), (-1, 0, 0), 0.30), ("back_n", (0, 1.08, -0.2), (-1, 0, 0), 0.30),
                            ("jaw_tq", (0, 1.06, 0.2), (0.6, -0.35, 0.8), 0.30), ("horn", (0, 0.80, 0.28), (0.8, 0.1, 0.5), 0.34), ("edge", (0, 0.98, 0.4), (0.35, 0.1, 1), 0.34))},
}
