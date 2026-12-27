"""Swinging charms for a weapon that is finished (a still one-piece glb, grip at the origin): textures first, then the model.
  python kit3/graft_weapon.py tex <name>;   blender -b --factory-startup --python kit3/graft_weapon.py -- <name>;   then rebind_to_rig.py --in-place and
  swingweapon.py <name>_soft <piece> (graft_weapon.sh does all of it). WHAT: name -> the finished weapon. The strip's places: graft_places.py."""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ME); SETS = os.path.join(ME, "..")
WHAT = {"wolfaxe": dict(piece="axe", glb="axe_trial/axe_trial.glb", src="axe_trial/tex_src", maps="meshy_text/A3_howler_axe/tex1/01a2a3c8-3993-7588-9527-f00598469226_tex0_%s.png"),
        "twinhowler": dict(piece="greataxe", glb="greataxe_v2/glb/greataxe2.glb", src="greataxe_v2/tex_src/greataxe2", maps="meshy_text/G3_twin_howler_greataxe/mesh2_tex2/01a2a540-b39e-73f9-9d25-f9a085fd9664_tex0_%s.png"),
        "twintusk": dict(piece="greataxe", glb="tuskreaver/glb/greataxe.glb", src="tuskreaver/tex_src/greataxe", maps="none_%s"),
        "ringing": dict(piece="mace", glb="kintsugi/glb/mace.glb", src="kintsugi/tex_src/mace", maps="none_%s"),
        "resin": dict(piece="hammer", glb="amberback/glb/hammer.glb", src="amberback/tex_src/hammer", maps="none_%s"),
        "antlerhat": dict(piece="hatchet", glb="weapons_trial/glb/hatchet.glb", src="weapons_trial/tex_src/hatchet", maps="meshy_text/T2_antler_hatchet/tex1/01a2a4ba-3fac-736f-b4fd-c82fffc8492d_tex0_%s.png"),
        "armillary": dict(piece="mace", glb="mace_trial/mace_trial.glb", src="mace_trial/tex_src", maps="meshy_text/M4_armillary_sun/tex2/01a2a438-e2d0-7654-9c2c-410ebd6b8611_tex0_%s.png"),
        "gristle": dict(piece="cleaver", glb="tuskreaver/glb/cleaver.glb", src="tuskreaver/tex_src/cleaver", maps="none_%s"),
        "caged": dict(piece="mace", glb="stonecoil/glb/mace.glb", src="stonecoil/tex_src/mace", maps="none_%s"),
        "frost": dict(piece="mace", glb="glacierheart/glb/mace.glb", src="glacierheart/tex_src/mace", maps="none_%s"),
        "landlub": dict(piece="gaff", glb="lanternjaw/glb/gaff.glb", src="lanternjaw/tex_src/gaff", maps="none_%s"),
        "holdfast": dict(piece="mace", glb="regent/glb/mace.glb", src="regent/tex_src/mace", maps="none_%s"),
        "longmeal": dict(piece="sawfish", glb="lanternjaw/glb/sawfish.glb", src="lanternjaw/tex_src/sawfish", maps="none_%s"),
        "fourmin": dict(piece="sword", glb="eclipse/glb/sword.glb", src="eclipse/tex_src/sword", maps="none_%s"),
        "carrion": dict(piece="glaive", glb="bonepicker/glb/glaive.glb", src="bonepicker/tex_src/glaive", maps="none_%s"),
        "rites": dict(piece="khopesh", glb="bonepicker/glb/khopesh.glb", src="bonepicker/tex_src/khopesh", maps="none_%s"),
        "shift": dict(piece="hammer", glb="emberforged/glb/hammer.glb", src="emberforged/tex_src/hammer", maps="none_%s"),
        "summer": dict(piece="stinger", glb="dunesting/glb/stinger.glb", src="dunesting/tex_src/stinger", maps="none_%s"),
        "years": dict(piece="axe", glb="nightglass/glb/axe.glb", src="nightglass/tex_src/axe", maps="none_%s"),
        "word": dict(piece="sword", glb="nightglass/glb/sword.glb", src="nightglass/tex_src/sword", maps="none_%s"),
        "talon": dict(piece="pick", glb="weapons_trial/glb/pick.glb", src="weapons_trial/tex_src/pick", maps="@pick_%s"),
        "fangback": dict(piece="falchion", glb="weapons_trial/glb/falchion.glb", src="weapons_trial/tex_src/falchion", maps="meshy_text/F2_fang_back_falchion/tex1/01a2a4b3-7943-703e-96af-6344b20e22fa_tex0_%s.png"),
        "snapdec": dict(piece="hatchet", glb="springjaw/glb/hatchet.glb", src="springjaw/tex_src/hatchet", maps="none_%s")}
import glob
WHAT["talon"]["maps"] = [f for f in glob.glob(os.path.join(SETS, "meshy_text/P4_zenith_talon/*/*_tex0_metallic.png"))][-1].replace("metallic", "%s")
import graft_places as g  # noqa


def textures(name):
    from paint3 import Atlas, rim, metal, hide, glow, bone, pelt, plume, porcelain, ice, nacre, coral_, np
    from PIL import Image
    w = WHAT[name]; out = os.path.join(SETS, name + "_soft", "tex_src", w["piece"]); tmp = os.path.join(SETS, name + "_soft", "work", "strip"); [os.makedirs(d, exist_ok=True) for d in (out, tmp)]; A, E = Atlas(), np.zeros((1024, 1024, 3), np.float32)
    if name in ("wolfaxe", "twinhowler"): hide(A, g.M1, 10); pelt(A, g.M2, 20, ((40, 38, 37), (70, 67, 64), (100, 96, 91), (134, 128, 120))); metal(A, g.S1, 30, .1, .1); bone(A, g.S2, 31); hide(A, g.S3, 40, [(34, 22, 15), (60, 40, 27), (86, 58, 38), (112, 78, 52)]); glow(A, g.S5, E, (3.0, .85, .12), 1.0, (1, .55, .18), True)
    CORD = [(34, 22, 15), (60, 40, 27), (86, 58, 38), (112, 78, 52)]
    if name == "twintusk": hide(A, g.M1, 10); pelt(A, g.M2, 20, ((58, 34, 20), (92, 58, 36), (126, 86, 56), (160, 118, 82))); metal(A, g.S1, 30, .1, .1, [(74, 34, 18), (136, 66, 36), (190, 104, 60), (232, 160, 108)]); bone(A, g.S2, 31); hide(A, g.S3, 40, CORD); glow(A, g.S5, E, (1.25, .30, 2.5), 1.0, (.72, .45, 1), True)
    IRON, COAL = [(26, 24, 24), (48, 44, 42), (80, 74, 70), (128, 120, 112)], (2.4, .80, .10)
    if name in ("carrion", "rites"): plume(A, g.M1, 10, ((22, 18, 18), (44, 34, 30), (96, 48, 28), (176, 84, 40)), None, 5, (120, 104, 84)); plume(A, g.M2, 20, ((20, 18, 20), (36, 32, 34), (60, 52, 50), (96, 84, 76)), None, 5, (110, 96, 78)); rim(A, g.S1); bone(A, g.S2, 31); hide(A, g.S3, 40, CORD); glow(A, g.S5, E, (2.2, .75, .12), 1.0, (.98, .62, .28), True)
    if name in ("shift", "snapdec"): metal(A, g.M1, 10, .1, .1, IRON); hide(A, g.M2, 20, [(70, 26, 16), (112, 44, 26), (150, 66, 38), (190, 104, 66)]); metal(A, g.S1, 30, .1, .1, IRON); metal(A, g.S2, 31, .1, .1, [(96, 96, 98), (140, 140, 142), (184, 184, 186), (224, 224, 226)]); metal(A, g.S3, 40, .1, .1, IRON); glow(A, g.S5, E, COAL, 1.0, (1., .56, .16), True)
    if name == "summer": hide(A, g.M1, 10, [(120, 62, 14), (172, 98, 24), (212, 140, 44), (240, 188, 96)]); hide(A, g.M2, 20, [(72, 30, 14), (112, 50, 24), (150, 76, 38), (190, 116, 70)]); rim(A, g.S1); bone(A, g.S2, 31); hide(A, g.S3, 40, CORD); glow(A, g.S5, E, (2.2, 1.15, .10), 1.0, (1., .78, .24), True)
    if name in ("years", "word"): ice(A, g.M1, E, 10); hide(A, g.M2, 20, [(44, 16, 66), (70, 28, 104), (104, 48, 146), (150, 92, 190)]); metal(A, g.S1, 30, .1, .1, [(24, 20, 30), (46, 40, 56), (78, 70, 92), (124, 114, 140)]); metal(A, g.S2, 31, .05, .05, [(12, 8, 18), (24, 16, 36), (46, 32, 66), (96, 74, 124)]); hide(A, g.S3, 40, [(22, 18, 28), (38, 32, 48), (58, 50, 70), (84, 74, 98)]); glow(A, g.S5, E, (1.15, .22, 1.7), 1.0, (.86, .48, 1.), True)
    if name == "talon": plume(A, g.M1, 10, ((120, 24, 18), (168, 40, 26), (214, 84, 40), (244, 170, 84)), None, 5, (200, 150, 70)); hide(A, g.M2, 20, [(96, 18, 16), (146, 32, 26), (190, 60, 44), (222, 110, 84)]); rim(A, g.S1); bone(A, g.S2, 31); hide(A, g.S3, 40, CORD); glow(A, g.S5, E, (2.2, 1.05, .18), 1.0, (1., .74, .30), True)
    if name == "fangback": hide(A, g.M1, 10); pelt(A, g.M2, 20, ((40, 38, 37), (70, 67, 64), (100, 96, 91), (134, 128, 120))); metal(A, g.S1, 30, .1, .1); bone(A, g.S2, 31); hide(A, g.S3, 40, CORD); glow(A, g.S5, E, (2.2, .85, .12), 1.0, (1., .66, .24), True)
    if name == "ringing": porcelain(A, g.M1, E, 10, cracks=.8, scale=2.4); hide(A, g.M2, 20, [(110, 20, 28), (160, 36, 42), (200, 66, 62), (230, 120, 104)]); rim(A, g.S1); rim(A, g.S2); hide(A, g.S3, 40, [(26, 44, 100), (38, 66, 140), (60, 96, 180), (100, 140, 210)]); glow(A, g.S5, E, (1.5, 1.02, .38), .9, (1, .80, .42), True)
    if name == "resin": metal(A, g.M1, 10, .1, .1, [(74, 34, 18), (136, 66, 36), (190, 104, 60), (232, 160, 108)]); hide(A, g.M2, 20); rim(A, g.S1); bone(A, g.S2, 31); hide(A, g.S3, 40, [(22, 30, 66), (34, 48, 98), (52, 72, 136), (84, 106, 172)]); glow(A, g.S5, E, (1.70, .72, .10), 1.0, (1, .60, .14), True)
    if name == "antlerhat": plume(A, g.M1, 10, ((104, 76, 50), (150, 114, 78), (206, 184, 150), (240, 232, 214)), None, 5, (58, 38, 24)); plume(A, g.M2, 20, ((34, 62, 28), (62, 98, 44), (98, 138, 66), (150, 186, 104))); rim(A, g.S1); bone(A, g.S2, 31); hide(A, g.S3, 40, CORD); glow(A, g.S5, E, (.42, 1.30, .50), .9, (.72, 1, .66), True)
    KELP = [(12, 54, 62), (22, 90, 96), (40, 126, 126), (86, 172, 160)]; LAMP = (.95, 1.25, .35)
    if name == "armillary": rim(A, g.M1); hide(A, g.M2, 20, [(96, 18, 16), (146, 32, 26), (190, 60, 44), (222, 110, 84)]); rim(A, g.S1); bone(A, g.S2, 31); hide(A, g.S3, 40, CORD); glow(A, g.S5, E, (2.2, 1.05, .18), 1.0, (1, .74, .28), True)
    if name == "gristle": metal(A, g.M1, 10, .1, .1, [(40, 40, 44), (74, 74, 78), (112, 112, 116), (160, 160, 162)]); pelt(A, g.M2, 20, ((58, 34, 20), (92, 58, 36), (126, 86, 56), (160, 118, 82))); metal(A, g.S1, 30, .1, .1, [(40, 40, 44), (74, 74, 78), (112, 112, 116), (160, 160, 162)]); bone(A, g.S2, 31); hide(A, g.S3, 40, CORD); glow(A, g.S5, E, (1.25, .30, 2.5), 1.0, (.72, .45, 1), True)
    if name == "caged": bone(A, g.M1, 10, ((96, 88, 66), (150, 140, 110), (196, 188, 156), (228, 222, 196))); hide(A, g.M2, 20); rim(A, g.S1); bone(A, g.S2, 31); hide(A, g.S3, 40, CORD); glow(A, g.S5, E, (.20, 1.30, .80), 1.0, (.62, 1, .86), True)
    if name == "frost": ice(A, g.M1, E, 10); hide(A, g.M2, 20); metal(A, g.S1, 30, .1, .1, [(96, 104, 112), (146, 156, 166), (194, 204, 212), (236, 242, 248)], ((90, 110, 130),) * 4, .1); ice(A, g.S2, E, 31, frost=.8); hide(A, g.S3, 40, [(40, 44, 50), (66, 72, 80), (96, 104, 114), (134, 144, 156)]); glow(A, g.S5, E, (.10, .55, 1.35), 1.0, (.70, .90, 1), True)
    if name in ("landlub", "longmeal"): hide(A, g.M1, 10, KELP); hide(A, g.M2, 20, [(20, 66, 52), (34, 104, 80), (62, 146, 112), (120, 190, 150)]); rim(A, g.S1); bone(A, g.S2, 31); hide(A, g.S3, 40, [(26, 40, 44), (44, 64, 68), (66, 92, 96), (98, 128, 130)]); glow(A, g.S5, E, LAMP, 1.0, (.92, .98, .72), True)
    if name == "holdfast": nacre(A, g.M1, 10, bands=10); nacre(A, g.M2, 20, bands=5); rim(A, g.S1); coral_(A, g.S2, E, 31); hide(A, g.S3, 40, KELP); glow(A, g.S5, E, (.12, 1.05, .95), 1.0, (.80, .97, .93), True)
    if name == "fourmin": hide(A, g.M1, 10, [(10, 10, 12), (20, 19, 23), (34, 32, 38), (58, 55, 62)]); hide(A, g.M2, 20, [(120, 112, 96), (170, 162, 144), (210, 204, 188), (238, 234, 224)]); rim(A, g.S1); bone(A, g.S2, 31); hide(A, g.S3, 40, [(10, 10, 12), (20, 19, 23), (34, 32, 38), (58, 55, 62)]); glow(A, g.S5, E, (1.35, .86, .26), 1.0, (1, .86, .55), True)
    A.save(tmp, 1.9); cut = int(round(2048 * (1 - g.H))); plain_ = {"normal": (128, 128, 255), "metallic": (0, 0, 0), "roughness": (190, 190, 190)}
    for f in ("base_color", "normal", "metallic", "roughness"):
        p = os.path.join(SETS, w["src"], f + ".png"); p = p if os.path.exists(p) else os.path.join(SETS, w["maps"] % f); a = Image.open(p).convert("RGB") if os.path.exists(p) else Image.new("RGB", (2048, 2048), plain_[f]); print("GRAFT", f, "from", os.path.basename(p) if os.path.exists(p) else "a flat colour")
        c = Image.new("RGB", (2048, 2048)); c.paste(a.resize((2048, cut), Image.LANCZOS), (0, 0)); c.paste(Image.open(os.path.join(tmp, f + ".png")).convert("RGB").resize((2048, 2048)).crop((0, cut, 2048, 2048)), (0, cut)); c.save(os.path.join(out, f + ".png"))
    h = 1024 - int(round(1024 * g.H)); e = np.zeros((1024, 1024, 3), np.float32); o = np.load(os.path.join(SETS, w["src"], "emissive_linear.npy")); o = o[::o.shape[0] // 1024, ::o.shape[1] // 1024]; e[1024 - h:] = o[np.linspace(0, 1023, h).astype(int)]; e[:1024 - h] = E[:1024 - h]; np.save(os.path.join(out, "emissive_linear.npy"), e)


if sys.argv[1] == "tex": textures(sys.argv[2]); sys.exit()
from kit3 import *  # noqa
import kit3 as k3, kit_mesh, soft
name = sys.argv[-1]; w = WHAT[name]; HERE = os.path.join(SETS, name + "_soft"); begin(HERE, w["piece"])
OLD = [o for o in new(os.path.join(SETS, w["glb"])) if o.type == "MESH"]; assert len(OLD) == 1; old = OLD[0]
for k_ in ("M1", "M2", "S1", "S2", "S3", "S5"): setattr(S.p, k_, getattr(g, k_))
p = S.p; kit_mesh.use(ROPE=p.S3, IRON=p.S1, STRAND=p.S3, WHEAT=p.S1); mw = old.matrix_world.copy(); TREE = BVHTree.FromPolygons([mw @ v.co for v in old.data.vertices], [tuple(f.vertices) for f in old.data.polygons])


def side(a, z, off):
    """a point off the shaft: a = 0 towards the blade (-y), a quarter turn = +x"""
    d = Vector((math.sin(a), -math.cos(a), 0)); o = Vector((0, 0, z)); h = TREE.ray_cast(o + d * .12, -d, .12)
    if not h[0]:                                                              # a bent grip: aim at its own middle at this height
        near = [mw @ v.co for v in old.data.vertices if abs((mw @ v.co).z - z) < .014]; o = Vector((sum(v.x for v in near) / len(near), sum(v.y for v in near) / len(near), z)); h = TREE.ray_cast(o + d * .12, -d, .12)
    return np.array(h[0] if h[0] else o + d * .03) + np.array(d) * off, np.array(d)


def cord(P, r=.0024): tube(np.linspace(P[0], P[-1], 13), r, p.S3, "chain", 5, 12)
def ring(c, d, R=.0075): s = np.cross(d, Z_); tube(np.array([c + R * (math.cos(t) * np.array(d) + math.sin(t) * Z_) for t in np.linspace(0, TAU, 13)]), .0020, p.S1, "ring", 5, 6)


def fly(q): s = unit(np.cross(q, [.3, .2, 0])); return s, np.cross(s, q)                 # two ways across a cord


def bead(c, q, R, r): lathe([(0, -R), (R * .72, -R * .7), (R, 0), (R * .72, R * .7), (0, R)], r, c, q, 12, "bead")


if name in ("wolfaxe", "twinhowler"):
    BIG = 1.35 if name == "twinhowler" else 1.0

    def fangs(*at):
        def f(P):
            cord(P); q = unit(P[-1] - P[0]); s = unit(np.cross(q, [.3, .2, 0])); m = np.cross(s, q)
            for i, x in enumerate(at): e = P[0] + (P[-1] - P[0]) * x; o = s * math.cos(i * 2.4) + m * math.sin(i * 2.4); tusk(e + np.array([(o * .28 * (1 - .4 * k) + q) * .040 * k * BIG for k in np.linspace(0, 1, 8)]), .0070 * BIG, p.S2, p.S1, 8)
        return f
    def ember(P): cord(P); q = unit(P[-1] - P[0]); lathe([(0, -.010), (.0062, -.007), (.0085, 0), (.0062, .007), (0, .010)], p.S5, P[-1] + q * .008, q, 14, "lamp"); [tube(np.array([P[-1] + q * .008 + (unit(np.cross(q, [.3, .2, 0])) * math.cos(t) + unit(np.cross(q, np.cross(q, [.3, .2, 0]))) * math.sin(t)) * .0085 for t in np.linspace(0, TAU, 13)]), .0016, p.S1, "ring", 5, 6)]
    def tail(P):
        t = np.linspace(0, 1, len(P)); cord(P[:2], .0050); q = unit(P[-1] - P[0]); s = unit(np.cross(q, [.3, .2, 0])); m = np.cross(s, q)
        for i in range(14):
            x = .06 + .88 * i / 13; c = P[0] + (P[-1] - P[0]) * x; a = np.linspace(0, TAU, 8)[:-1] + .45 * (i % 2); o = s * np.cos(a)[:, None] + m * np.sin(a)[:, None]; r = .019 * math.sin(math.pi * min(.18 + .78 * x, 1)) ** .7; fur(c + o * r, o, q, .046, .0105, p.M2, 70 + i, .30)
    LOOSE = dict(damping=.30, dragCoefficient=.25)
    for a, z, L, d in ((1.30, .640, .120, fangs(.55, .98)), (1.95, .640, .165, ember), (-1.30, .640, .160, fangs(.40, .70, .98)), (-1.95, .640, .110, ember)) if name == "twinhowler" else ((1.30, .400, .085, fangs(.55, .98)), (1.95, .400, .120, ember), (-1.30, .400, .115, fangs(.40, .70, .98)), (-1.95, .400, .080, ember)): b, o = side(a, z, .007); ring(b, o); soft.swing(b, -Z_ + o * .06, L, 4, d, LOOSE, 1)
    b, o = side(math.pi, -.215 if name == "twinhowler" else -.098, .010); ring(b, o); soft.swing(b, -Z_ + o * .35, .185 * BIG, 5, tail, dict(damping=.35, dragCoefficient=.4), 1)
LOOSE = dict(damping=.30, dragCoefficient=.25); HEAVY = dict(damping=.22, dragCoefficient=.12)
def hang(rows, feel):
    for a, z, L, n, d in rows: b, o = side(a, z, .007); ring(b, o); soft.swing(b, -Z_ + o * .06, L, n, d, feel, 1)
if name == "twintusk":
    def tusks(*at):
        def f(P):
            cord(P, .0030); q = unit(P[-1] - P[0]); s, m = fly(q)
            for i, x in enumerate(at): e = P[0] + (P[-1] - P[0]) * x; o = s * math.cos(i * 2.6) + m * math.sin(i * 2.6); bead(e, q, .0095, p.S5 if i == len(at) - 1 else p.S1); tusk(e + np.array([(o * .55 * math.sin(k * 1.9) + q * k) * .062 for k in np.linspace(0, 1, 10)]), .0100, p.S2, p.S1, 10)
        return f
    def tuft(P):
        cord(P, .0045); q = unit(P[-1] - P[0]); s, m = fly(q); bead(P[0] + q * .012, q, .013, p.S1)
        for i in range(12): x = .10 + .82 * i / 11; c = P[0] + (P[-1] - P[0]) * x; a = np.linspace(0, TAU, 9)[:-1] + .4 * (i % 2); o = s * np.cos(a)[:, None] + m * np.sin(a)[:, None]; fur(c + o * .021 * math.sin(math.pi * min(.2 + .75 * x, 1)) ** .7, o, q, .060, .012, p.M2, 170 + i, .30)
    hang(((1.35, .520, .120, 4, tusks(.98,)), (1.95, .520, .170, 5, tusks(.45, .98)), (-1.35, .520, .165, 5, tusks(.50, .98)), (-1.95, .520, .110, 4, tusks(.98,))), LOOSE); hang(((math.pi, -.225, .230, 5, tuft),), dict(damping=.35, dragCoefficient=.4))
elif name == "ringing":
    def bell(P):
        cord(P, .0022); q = unit(P[-1] - P[0]); c = P[-1] - q * .006; lathe([(.0005, 0), (.0070, .001), (.0110, .007), (.0125, .018), (.0150, .028), (.0190, .034), (.0172, .0335), (.0120, .026), (.0100, .010), (.0005, .004)], p.M1, c, q, 20, "bell"); s, m = fly(q)
        for z, R, t in ((.034, .0186, .0018), (.003, .0082, .0015)): tube(np.array([c + q * z + (s * math.cos(a) + m * math.sin(a)) * R for a in np.linspace(0, TAU, 21)]), t, p.S1, "ring", 5, 6)
        tube(np.array([c + q * .006, c + q * .036]), .0014, p.S1, "clapper", 5, 6); bead(c + q * .038, q, .0062, p.S5)
    def tassel(P):
        cord(P, .0022); q = unit(P[-1] - P[0]); s, m = fly(q); c = P[0] + (P[-1] - P[0]) * .42; bead(c, q, .0085, p.S1)
        for i in range(14): a = TAU * i / 14; o = s * math.cos(a) + m * math.sin(a); tube(np.array([c + o * .004, c + q * .012 + o * .008, c + (P[-1] - c) * .6 + o * .010, P[-1] + o * .012]), .0016, p.M2, "tassel", 4, 12)
    hang(((.5, .435, .070, 4, bell), (2.07, .435, .100, 4, bell), (3.64, .435, .078, 4, bell), (5.21, .435, .110, 4, bell)), HEAVY); hang(((math.pi, -.120, .120, 4, tassel),), LOOSE)
elif name == "resin":
    def drop(P):
        cord(P, .0026); q = unit(P[-1] - P[0]); c = P[-1] - q * .008; lathe([(.0006, 0), (.0060, .006), (.0112, .016), (.0132, .026), (.0108, .036), (.0050, .042), (.0006, .043)], p.S5, c, q, 16, "drop"); s, m = fly(q); lathe([(.0004, -.005), (.0060, -.003), (.0090, .006), (.0098, .012), (.0078, .008), (.0004, .002)], p.M1, c, q, 14, "cap")
        for i in range(3): a = TAU * i / 3; o = s * math.cos(a) + m * math.sin(a); tube(np.array([c + q * z + o * R for z, R in ((.010, .0098), (.026, .0142), (.038, .0110), (.046, .0020))]), .0013, p.S1, "claw", 5, 6)
    hang(((1.25, .455, .080, 4, drop), (1.90, .455, .125, 4, drop), (-1.25, .455, .118, 4, drop), (-1.90, .455, .074, 4, drop)), HEAVY)
elif name == "antlerhat":
    def feathers(k, r):
        def f(P):
            cord(P, .0018); q = unit(P[-1] - P[0]); s, m = fly(q); c = P[0] + (P[-1] - P[0]) * .40; bead(c, q, .0062, p.S5); bead(c + q * .011, q, .0050, p.S2)
            for i in range(k): a = 2.2 * i + .4; o = s * math.cos(a) + m * math.sin(a); feather(c + q * .012 + o * .002, q + o * (.16 + .08 * i), np.cross(q, o), .085 - .012 * i, .0125, r if i else p.M1, 60 + i)
        return f
    hang(((1.45, .275, .105, 4, feathers(2, p.M2)), (-1.45, .275, .125, 4, feathers(3, p.M2)), (math.pi, -.115, .110, 4, feathers(2, p.M1))), dict(damping=.40, dragCoefficient=.45))
Q = lambda P: (unit(P[-1] - P[0]), *fly(unit(P[-1] - P[0])))
def disc(c, q, s, m, R, r, r2, n=10):
    """a flat piece on its cord, its face along m: a disc with n small points round it"""
    lathe([(.0004, -.0022), (R * .8, -.0022), (R, 0), (R * .8, .0022), (.0004, .0022)], r, c, m, 20, "disc"); lathe([(.0004, -.0040), (R * .42, -.0032), (R * .46, 0), (R * .42, .0032), (.0004, .0040)], r2, c, m, 14, "disc")
    for i in range(n): a = TAU * i / n; o = q * math.cos(a) + s * math.sin(a); tusk(np.array([c + o * (R * .92 + R * .62 * k) for k in np.linspace(0, 1, 5)]), R * .17, p.S1, None, 6)
def ribbon(P, w, r, side_=0.0, wave=.004):
    q, s, m = Q(P); k = np.linspace(0, 1, 16)[:, None]; e = s * math.cos(side_) + m * math.sin(side_); f = np.cross(q, e); C = P[0] + (P[-1] - P[0]) * k + f * wave * np.sin(k * 9 + side_ * 2) * k; W_ = w * np.clip(1 - k ** 5 * .85, .1, 1); leafy(C, e * W_, f, r, "ribbon", cup=.12, thick=.0010, cols=5)
def strand(P, r, R=.0062, n=6):
    cord(P, .0014); q = unit(P[-1] - P[0])
    for i in range(n): bead(P[0] + (P[-1] - P[0]) * (i + .8) / n, q, R * (.75 + .45 * i / n), r)
if name == "armillary":
    def sun(P): cord(P, .0028); q, s, m = Q(P); disc(P[-1] + q * .010, q, s, m, .0240, p.S1, p.S5)
    def tassel(P):
        cord(P, .0034); q, s, m = Q(P); c = P[0] + (P[-1] - P[0]) * .35; bead(c, q, .0140, p.S1)
        for i in range(18): a = TAU * i / 18; o = s * math.cos(a) + m * math.sin(a); tube(np.array([c + o * .006, c + q * .018 + o * .013, c + (P[-1] - c) * .6 + o * .016, P[-1] + o * .019]), .0025, p.M2, "tassel", 4, 12)
    hang(((1.30, .545, .095, 4, sun), (1.95, .545, .150, 4, sun), (-1.30, .545, .140, 4, sun), (-1.95, .545, .090, 4, sun)), HEAVY); hang(((math.pi, -.300, .190, 5, tassel),), LOOSE)
elif name == "gristle":
    def hook(P):
        cord(P[:3], .0030); q, s, m = Q(P); c = P[0] + (P[-1] - P[0]) * .60; a = np.linspace(0, 1, 16); H = np.array([c + q * (.044 * min(x * 2, 1) + .012 * math.sin(max(x * 2 - 1, 0) * math.pi)) + s * (.026 * (1 - math.cos(max(x * 2 - 1, 0) * math.pi)) / 2 * 1.2) - q * .016 * max(x * 2 - 1, 0) for x in a]); tube(H, .0040 * np.clip(1.25 - a ** 4 * 1.15, .1, 1), p.M1, "hook", 7, 8); bead(c, q, .0070, p.S1)
    def toe(P): cord(P, .0026); q, s, m = Q(P); bead(P[-1], q, .0080, p.S5); tusk(np.array([P[-1] + (s * .5 * math.sin(k * 1.9) + q * k) * .046 for k in np.linspace(0, 1, 10)]), .0078, p.S2, p.S1, 10)
    hang(((2.4, -.118, .140, 4, hook), (3.9, -.118, .085, 4, toe)), HEAVY)
elif name == "caged":
    def coil(P):
        cord(P, .0026); q, s, m = Q(P); c = P[-1] + q * .016; a = np.linspace(0, TAU * 2.3, 46); R = .0044 + .0215 * (a / a[-1]) ** 1.5; tube(np.array([c + q * math.cos(x + math.pi - a[-1]) * y + s * math.sin(x + math.pi - a[-1]) * y for x, y in zip(a, R)]), .0014 + .0074 * (a / a[-1]) ** 1.2, p.M1, "coil", 8, 14); bead(c, m, .0085, p.S5)
    hang(((1.25, .270, .085, 4, coil), (1.92, .270, .130, 4, coil), (-1.25, .270, .122, 4, coil), (-1.92, .270, .078, 4, coil)), HEAVY)
elif name == "frost":
    def icicle(k, L):
        def f(P):
            cord(P, .0022); q, s, m = Q(P); bead(P[-1] - q * .004, q, .0072, p.S1)
            for i in range(k): a = 2.3 * i; o = (s * math.cos(a) + m * math.sin(a)) * (i > 0); tusk(np.array([P[-1] + o * (.006 + .010 * x) + q * L * (1 - .35 * (i > 0)) * x for x in np.linspace(0, 1, 7)]), .0066 * (1 - .25 * (i > 0)), p.S2 if i else p.M1, None, 6, power=.8)
        return f
    hang(((1.25, .270, .070, 4, icicle(3, .055)), (1.92, .270, .115, 4, icicle(1, .062)), (-1.25, .270, .108, 4, icicle(3, .060)), (-1.92, .270, .062, 4, icicle(1, .050))), HEAVY)
elif name == "landlub":
    def float_(P):
        cord(P, .0026); q, s, m = Q(P); c = P[-1] + q * .008; lathe([(.0004, -.0170), (.0100, -.0138), (.0162, -.005), (.0162, .005), (.0100, .0138), (.0004, .0170)], p.S5, c, q, 18, "float")
        for i in range(4): a = math.pi * i / 4; o = s * math.cos(a) + m * math.sin(a); tube(np.array([c + (o * math.sin(x) - q * math.cos(x)) * .0182 for x in np.linspace(0, TAU, 19)]), .0014, p.S3, "net", 4, 12)
        tube(np.array([c + (s * math.cos(x) + m * math.sin(x)) * .0184 for x in np.linspace(0, TAU, 19)]), .0014, p.S3, "net", 4, 12)
    def weed(P): ribbon(P, .0085, p.M1, .5, .006); ribbon(P[0] + (P - P[0]) * .8, .0065, p.M2, 1.8, .007); bead(P[0] + unit(P[-1] - P[0]) * .008, unit(P[-1] - P[0]), .0075, p.S1)
    hang(((2.4, -.140, .100, 4, float_),), HEAVY); hang(((3.9, -.140, .150, 5, weed),), dict(damping=.40, dragCoefficient=.45))
elif name == "holdfast":
    def pearls(P): strand(P, p.M2, .0066, 6); q = unit(P[-1] - P[0]); bead(P[-1] + q * .008, q, .0095, p.S5)
    def clam(P):
        cord(P, .0022); q, s, m = Q(P); bead(P[-1], q, .0075, p.M2)
        for z in (1, -1): k = np.linspace(0, 1, 7)[:, None]; leafy(P[-1] + q * .036 * k + m * z * .004 * np.sin(k * 3), s * (.004 + .018 * np.sin(np.clip(k * 1.9, 0, 1.75))), m * z, p.M1, "shell", cup=.22, wave=.0016, thick=.0016)
    hang(((1.25, .420, .125, 5, pearls), (2.00, .420, .080, 4, clam), (-1.25, .420, .090, 4, clam), (-2.00, .420, .145, 5, pearls)), HEAVY)
elif name == "longmeal":
    def weed(P): ribbon(P, .0130, p.M1, .5, .009); ribbon(P[0] + (P - P[0]) * .82, .0105, p.M2, 1.8, .010); ribbon(P[0] + (P - P[0]) * .66, .0090, p.M1, 2.9, .010); bead(P[0] + unit(P[-1] - P[0]) * .012, unit(P[-1] - P[0]), .0125, p.S1)
    def lamp(P):
        cord(P, .0030); q, s, m = Q(P); c = P[-1]; lathe([(.0004, -.004), (.0080, .000), (.0135, .012), (.0120, .026), (.0050, .034), (.0004, .035)], p.S5, c, q, 16, "lamp"); lathe([(.0004, -.010), (.0080, -.006), (.0125, .004), (.0110, .006), (.0004, .002)], p.S1, c, q, 14, "cap")
        for i in range(6): a = TAU * i / 6; o = s * math.cos(a) + m * math.sin(a); tusk(np.array([c + o * .0125 + q * .004 + (q * x + o * .25 * math.sin(x * 3)) * .040 for x in np.linspace(0, 1, 7)]), .0022, p.S2, None, 5)
    hang(((2.3, -.300, .150, 4, lamp),), HEAVY); hang(((3.9, -.300, .240, 6, weed),), dict(damping=.40, dragCoefficient=.45))
elif name == "fourmin":
    def sash(P): ribbon(P, .0095, p.M1, .5, .006); ribbon(P[0] + (P - P[0]) * .78, .0075, p.M2, 1.9, .007); bead(P[0] + unit(P[-1] - P[0]) * .008, unit(P[-1] - P[0]), .0080, p.S1)
    def eclipse(P): cord(P, .0020); q, s, m = Q(P); c = P[-1] + q * .012; lathe([(.0004, -.0024), (.0100, -.0024), (.0110, 0), (.0100, .0024), (.0004, .0024)], p.M1, c, m, 20, "disc"); tube(np.array([c + (q * math.cos(a) + s * math.sin(a)) * .0118 for a in np.linspace(0, TAU, 25)]), .0020, p.S5, "corona", 6, 8); [tusk(np.array([c + (q * math.cos(a) + s * math.sin(a)) * (.0130 + .0080 * k) for k in np.linspace(0, 1, 4)]), .0020, p.S1, None, 5) for a in np.linspace(0, TAU, 9)[:-1]]
    hang(((2.4, -.140, .085, 4, eclipse),), HEAVY); hang(((3.9, -.140, .170, 5, sash),), dict(damping=.40, dragCoefficient=.45))
elif name in ("carrion", "rites", "talon"):
    def quills(k, big, r2):
        def f(P):
            cord(P, .0022); q, s, m = Q(P); c = P[0] + (P[-1] - P[0]) * .42; bead(c, q, .0085 * big, p.S5); bead(c + q * .014 * big, q, .0070 * big, p.S2)
            for i in range(k): a = 2.2 * i + .4; o = s * math.cos(a) + m * math.sin(a); feather(c + q * .016 * big + o * .003, q + o * (.12 + .09 * i), np.cross(q, o), (.120 - .014 * i) * big, .0165 * big, r2 if i % 2 else p.M1, 60 + i)
        return f
    def claw(*at):
        def f(P):
            cord(P, .0026); q, s, m = Q(P)
            for i, x in enumerate(at): e = P[0] + (P[-1] - P[0]) * x; o = s * math.cos(i * 2.5) + m * math.sin(i * 2.5); bead(e, q, .0088, p.S1); tusk(e + np.array([(o * .60 * math.sin(k * 2.0) + q * k) * .052 for k in np.linspace(0, 1, 10)]), .0085, p.S1 if name == "talon" else p.S2, p.S1, 9)
        return f
    def beads(P): strand(P, p.S2, .0066, 7); q = unit(P[-1] - P[0]); bead(P[-1] + q * .008, q, .0090, p.S5)
    if name == "carrion": hang(((1.35, .400, .170, 5, quills(3, 1.25, p.M2)), (1.95, .400, .120, 4, beads), (-1.35, .400, .130, 4, claw(.5, .98)), (-1.95, .400, .185, 5, quills(3, 1.25, p.M2)), (math.pi, -.440, .200, 5, quills(4, 1.3, p.M2))), dict(damping=.38, dragCoefficient=.42))
    elif name == "rites": hang(((2.4, -.120, .100, 4, beads),), HEAVY); hang(((3.9, -.120, .140, 5, quills(3, .95, p.M2)),), dict(damping=.40, dragCoefficient=.45))
    else: hang(((1.35, .400, .165, 5, quills(3, 1.15, p.M1)), (1.95, .400, .105, 4, claw(.98,)), (-1.35, .400, .125, 4, claw(.5, .98)), (-1.95, .400, .170, 5, quills(3, 1.15, p.M1))), dict(damping=.38, dragCoefficient=.42))
elif name in ("shift", "snapdec"):
    def lantern(P):
        cord(P, .0028); q, s, m = Q(P); c = P[-1] + q * .016; lathe([(.0004, -.0125), (.0090, -.0085), (.0125, 0), (.0090, .0085), (.0004, .0125)], p.S5, c, q, 9, "coal")
        for i in range(5): a = TAU * i / 5; o = s * math.cos(a) + m * math.sin(a); tube(np.array([c + q * z + o * R for z, R in ((-.022, .003), (-.014, .0125), (0, .0162), (.014, .0125), (.022, .003))]), .0018, p.S1, "bar", 5, 8)
        [bead(c + q * z, q, .0050, p.S1) for z in (-.022, .022)]; tube(np.array([c + (s * math.cos(a) + m * math.sin(a)) * .0166 for a in np.linspace(0, TAU, 17)]), .0017, p.S1, "band", 5, 8)
    def teeth(P):
        cord(P, .0030); q, s, m = Q(P)
        for i in range(5): c = P[0] + (P[-1] - P[0]) * (.28 + .18 * i); o = s * (1 if i % 2 else -1); tusk(np.array([c + (o + q * .55) * .024 * k for k in np.linspace(0, 1, 6)]), .0056, p.S2, p.S1, 6)
    if name == "shift": hang(((1.30, .410, .085, 4, lantern), (1.95, .410, .135, 4, teeth), (-1.30, .410, .130, 4, lantern), (-1.95, .410, .080, 4, lantern)), HEAVY)
    else: hang(((1.35, .245, .080, 4, lantern), (-1.35, .245, .115, 4, teeth)), HEAVY)
elif name == "summer":
    def sash(P): ribbon(P, .0125, p.M1, .5, .009); ribbon(P[0] + (P - P[0]) * .80, .0100, p.M2, 1.9, .010); bead(P[0] + unit(P[-1] - P[0]) * .010, unit(P[-1] - P[0]), .0115, p.S1)
    def sting(P): cord(P, .0030); q, s, m = Q(P); bead(P[-1] - q * .002, q, .0130, p.S5); bead(P[-1] - q * .018, q, .0085, p.S1); tusk(np.array([P[-1] + q * .008 + (s * .55 * math.sin(k * 2.1) + q * k) * .050 for k in np.linspace(0, 1, 10)]), .0075, p.S2, p.S1, 9)
    hang(((2.4, -.260, .130, 4, sting),), HEAVY); hang(((3.9, -.260, .230, 6, sash),), dict(damping=.40, dragCoefficient=.45))
elif name in ("years", "word"):
    def shard(big):
        def f(P):
            cord(P, .0022); q, s, m = Q(P); bead(P[-1] - q * .003, q, .0068 * big, p.S1); X = ((0, .0035), (.020, .0125), (.034, .0100), (.066, .0008))
            k = np.array([P[-1] + q * z * big for z, _ in X]); wide = np.array([s * w for _, w in X]) * big; leafy(k, wide, m, p.S2, "shard", cup=.0, wave=0., thick=.0050 * big); tube(np.array([a + b for a, b in zip(k, wide)] + [a - b for a, b in zip(k[::-1], wide[::-1])]), .0016 * big, p.S5, "edge", 5, 24)
        return f
    def sash(P): ribbon(P, .0110, p.M2, .5, .008); ribbon(P[0] + (P - P[0]) * .76, .0085, p.M2, 1.9, .009); bead(P[0] + unit(P[-1] - P[0]) * .009, unit(P[-1] - P[0]), .0095, p.S1)
    if name == "years": hang(((1.35, .140, .090, 4, shard(1.25)), (1.95, .140, .140, 4, shard(1.0)), (-1.35, .140, .130, 4, shard(1.25)), (-1.95, .140, .080, 4, shard(1.0))), HEAVY); hang(((math.pi, -.640, .220, 5, sash),), dict(damping=.40, dragCoefficient=.45))
    else: hang(((2.4, -.180, .090, 4, shard(1.0)),), HEAVY); hang(((3.9, -.180, .190, 5, sash),), dict(damping=.40, dragCoefficient=.45))
elif name == "fangback":
    def fang(P):
        cord(P, .0024); q, s, m = Q(P)
        for i, x in enumerate((.5, .98)): e = P[0] + (P[-1] - P[0]) * x; o = s * math.cos(i * 2.6) + m * math.sin(i * 2.6); bead(e, q, .0075, p.S5 if i else p.S1); tusk(e + np.array([(o * .5 * math.sin(k * 1.9) + q * k) * .046 for k in np.linspace(0, 1, 10)]), .0078, p.S2, p.S1, 9)
    def tuft(P):
        cord(P, .0036); q, s, m = Q(P); bead(P[0] + q * .010, q, .0095, p.S1)
        for i in range(11): x = .12 + .80 * i / 10; c = P[0] + (P[-1] - P[0]) * x; a = np.linspace(0, TAU, 8)[:-1] + .45 * (i % 2); o = s * np.cos(a)[:, None] + m * np.sin(a)[:, None]; fur(c + o * .015 * math.sin(math.pi * min(.2 + .75 * x, 1)) ** .7, o, q, .040, .0095, p.M2, 270 + i, .30)
    hang(((2.4, -.105, .110, 4, fang),), HEAVY); hang(((3.9, -.105, .150, 5, tuft),), dict(damping=.35, dragCoefficient=.4))
Z0, Z1 = (f((mw @ v.co).z for v in old.data.vertices) for f in (min, max)); Z0 -= .16; extra = build("extra"); soft.save_weapon(); u = old.data.uv_layers.active; u.name = "UVMap"
for d in u.data: d.uv[1] = g.H + .001 + (1 - g.H - .001) * d.uv[1]
mat = bpy.data.materials.new("game_material_0")
for o in (old, extra): o.data.materials.clear(); o.data.materials.append(mat)
old.parent = None; old.matrix_world = mw; bpy.ops.object.select_all(action="DESELECT"); extra.select_set(True); old.select_set(True); bpy.context.view_layer.objects.active = old; bpy.ops.object.join(); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); old.name = w["piece"]
bpy.ops.export_scene.gltf(filepath=os.path.join(HERE, "glb", w["piece"] + ".glb"), export_format="GLB", use_selection=True, export_tangents=False, export_yup=True); print("GRAFT", name, len(old.data.vertices), "points")
textured(mat, S.out, 2); bpy.ops.export_scene.gltf(filepath=os.path.join(HERE, "glb", w["piece"] + "_icon.glb"), export_format="GLB", use_selection=True, export_yup=True)      # for its bag picture
k3._light_up(mat); light(); X = os.path.join(HERE, "work", w["piece"] + "_%s.png"); shoot([(X % n, d) for n, d in (("front", (1, 0, .05)), ("tq", (.8, -.7, .15)), ("side", (-1, .25, .05)), ("back", (.2, 1, .10)))], (0, 0, (Z0 + Z1) / 2), 2.05 * max(Z1 - Z0, .7), 900); print("KIT done")
