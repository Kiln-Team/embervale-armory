"""Per-weapon facts for make_weapons.py: where the Meshy model lies in its file, how long it is made, where the hand
goes, which views are drawn. Lengths in metres; places in the weapon frame (glTF: grip at the origin, length along
+y, cutting edge towards +z, thin in x). The game-side facts (class, clone source) are in weapons.py."""

def W(folder, sub, id_, **kw):
    d = {"folder": folder, "sub": sub, "id": id_}
    d.update(kw)
    return d

WEAPONS = {
    # round lion shield: the face looks along +x, the hand is at the origin behind it (as flameguard/meshy/shield_fit.glb:
    # box x -0.02..0.158, y -0.49..0.29, z -0.569..0.209)
    "shield": W("S4_zenith_sun", "tex1", "01a2a4a7-6fcc-7083-b6e6-a6ed1cdfccbb", glow="shield",
                axes=("z", "y", "-x"), length=0.87, center=(0.109, -0.10, -0.18),
                views=(("front", (1, 0, 0)), ("threeq", (0.8, 0.2, 0.55)), ("side", (0, 0, 1)), ("back", (-1, 0, 0))),
                hero=("hero", (1, 0.12, 0.25)),
                probe_close=(("face", (0.2, -0.07, -0.18), (1, 0, 0), 0.30),),
                close=(("face", (0.2, -0.07, -0.18), (1, 0, 0), 0.30), ("face_tq", (0.2, -0.07, -0.18), (0.8, 0.1, 0.6), 0.30))),
    # two-hand war pick, as the mace trial (fit/maul.glb: 1.62 long, hand 0.40 above the butt)
    "pick": W("P4_zenith_talon", "tex1", "01a2a4b2-dc7b-752e-bcd9-deab6cfab3ef", glow="pick",
              axes=("z", "y", "-x"), length=1.60, grip_from_butt=0.40,
              probe_close=(("orb", (0, 0.984, 0), (1, 0, 0), 0.30), ("orb_side", (0, 0.984, 0), (0, 0, 1), 0.30)),
              close=(("orb", (0, 0.984, 0), (1, 0, 0), 0.30), ("orb_back", (0, 0.984, 0), (-1, 0, 0), 0.30), ("orb_tq", (0, 0.984, 0), (0.7, 0.2, 0.7), 0.30))),
    "greataxe": W("G3_twin_howler_greataxe", "tex2", "01a2a4ac-cf80-7209-9fd0-824a7116ff14", glow="greataxe",
                  axes=("z", "y", "-x"), length=1.65, grip_from_butt=0.45, slim={"factor": 0.70, "below": 0.84, "fade": 0.06},
                  probe_close=(("head_p", (0, 1.0, 0.33), (1, 0, 0), 0.50), ("head_n", (0, 1.0, -0.33), (1, 0, 0), 0.50),
                               ("face_p", (0, 1.0, 0.4), (0, 0, 1), 0.40), ("face_n", (0, 1.0, -0.4), (0, 0, -1), 0.40)),
                  close=(("head_p", (0, 1.0, 0.33), (1, 0, 0), 0.50), ("head_n", (0, 1.0, -0.33), (1, 0, 0), 0.50),
                         ("face_p", (0, 1.0, 0.4), (0.5, 0, 1), 0.40), ("back_p", (0, 1.0, 0.33), (-1, 0, 0), 0.50))),
    "falchion": W("F2_fang_back_falchion", "tex1", "01a2a4b3-7943-703e-96af-6344b20e22fa", glow="falchion",
                  axes=("-z", "-y", "-x"), tilt=45, length=1.12, grip_from_butt=0.17, grip_fit=(-0.06, 0.07),
                  close=(("runes", (0, 0.48, 0.0), (1, 0, 0), 0.60), ("runes_b", (0, 0.48, 0.0), (-1, 0, 0), 0.60))),
    # flail: modelled stretched out as flameguard/flail.glb (handle to 0.498, chain 0.50..0.90, head beyond)
    "flail": W("L4_caged_ember", "tex1", "01a2a4b4-1735-76a6-a76c-2502f8cfe81c", glow="flail",
               axes=("z", "x", "y"), length=1.15, grip_from_butt=0.15, slim={"factor": 0.66, "below": 0.44, "fade": 0.04},
               remap_y=((0.468, 0.498), (0.478, 0.502), (0.790, 0.898), (0.802, 0.902)), coal_center=(0.0, 0.995, 0.0),
               close=(("head", (0, 0.995, 0), (1, 0, 0), 0.34), ("head_z", (0, 0.995, 0), (0, 0, 1), 0.34), ("head_tq", (0, 0.995, 0), (0.6, 0.5, 0.6), 0.34))),
    "staff": W("V4_veiled_lady", "tex2", "01a2a4ad-7f99-7292-a5ac-5e8fc1e5d1c8", glow="staff",
               length=1.50, grip_from_butt=0.66, slim={"factor": 0.75, "below": 0.20, "fade": 0.08},
               probe_close=(("head", (0, 0.62, 0), (0, 0, 1), 0.50), ("head_x", (0, 0.62, 0), (1, 0, 0), 0.50), ("under", (0, 0.50, 0), (0.0, -1, 0.0), 0.40)),
               close=(("head", (0, 0.64, 0), (0, 0, 1), 0.50), ("head_tq", (0, 0.64, 0), (0.7, -0.45, 0.6), 0.50), ("under", (0, 0.50, 0), (0.0, -1, 0.0), 0.40))),
    "wand": W("W3_spore_vial", "tex1", "01a2a4b4-b582-72f4-8836-e18bf4ad6430", glow="wand",
              length=0.72, grip_from_butt=0.17,
              probe_close=(("head", (0, 0.44, 0), (0, 0, 1), 0.24), ("head_x", (0, 0.44, 0), (1, 0, 0), 0.24)),
              close=(("head", (0, 0.44, 0), (0, 0, 1), 0.24), ("head_x", (0, 0.44, 0), (1, 0, 0), 0.24), ("head_tq", (0, 0.44, 0), (-0.7, 0.3, -0.7), 0.24))),
    # ritual knife, built as a short one-hand sword (the ward route is unproven)
    "knife": W("D1_gill_hook", "tex1", "01a2a4b8-fb6d-76d9-84e4-545fe387cadc", glow="knife",
               axes=("-z", "-y", "-x"), tilt=42, length=0.50, grip_from_butt=0.11, shift=(0, 0, 0.033),
               close=(("caps", (0, 0.16, 0.0), (1, -0.6, -0.5), 0.30), ("caps_dn", (0, 0.16, 0.0), (0.3, -1, -0.6), 0.30), ("bead", (0, -0.03, 0.03), (1, 0, 0), 0.22)),
               probe_close=(("caps", (0, 0.2, 0.06), (1, 0, 0), 0.26), ("caps_b", (0, 0.2, 0.06), (-1, 0, 0), 0.26), ("caps_spine", (0, 0.2, 0.06), (0, 0, -1), 0.26), ("caps_up", (0, 0.2, 0.06), (0, -1, -0.5), 0.26), ("caps_dn", (0, 0.2, 0.06), (0, 1, -0.5), 0.26))),
    # bow: limbs along y, the string side towards +z (game bow: y -0.793..0.792, z -0.045..0.303)
    "bow": W("B4_heartwood_stag", "tex2", "01a2a4ae-2fb7-7232-a9e6-a7bc20d9ab9f", glow="bow",
             axes=("-z", "y", "x"), length=1.58, grip_from_butt=0.79, grip_slice=0.06,
             probe_close=(("grip", (0, 0, 0), (1, 0, 0), 0.50), ("grip_z", (0, 0, 0), (0, 0, 1), 0.50), ("grip_zn", (0, 0, 0), (0, 0, -1), 0.50)),
             close=(("grip", (0, 0, 0.1), (1, 0, 0), 0.55), ("grip_tq", (0, 0, 0.1), (0.7, 0.1, 0.7), 0.55), ("grip_zn", (0, 0, 0), (0.3, 0, -1), 0.55))),
    "sickle": W("K4_thornmother_claw", "tex1", "01a2a4b9-980b-7499-b44b-158557e34dd2", glow="sickle",
                axes=("z", "y", "-x"), length=0.80, grip_from_butt=0.27, slim={"factor": 0.80, "below": 0.12, "fade": 0.06},
                close=(("blade", (0, 0.38, 0.32), (1, 0, 0), 0.50), ("blade_b", (0, 0.38, 0.32), (-1, 0, 0), 0.50), ("edge", (0, 0.38, 0.32), (0.4, -1, 0.3), 0.50))),
    "hatchet": W("T2_antler_hatchet", "tex1", "01a2a4ba-3fac-736f-b4fd-c82fffc8492d", glow="hatchet",
                 axes=("z", "y", "-x"), length=0.66, grip_from_butt=0.17,
                 probe_close=(("blade", (0, 0.41, 0.09), (1, 0, 0), 0.20), ("blade_b", (0, 0.41, 0.09), (-1, 0, 0), 0.20)),
                 close=(("blade", (0, 0.41, 0.09), (1, 0, 0), 0.20), ("blade_b", (0, 0.41, 0.09), (-1, 0, 0), 0.20))),
}
