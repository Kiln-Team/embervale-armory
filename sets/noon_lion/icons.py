"""Blender (headless): item pictures of the Noon Lion's pieces: ../sets_v1/icons/noonlion_<key>/icon.png (1024, clear ground).
  blender -b --factory-startup --python icons.py;   then python icons.py --mips
ICON_NEW=_m: the helm Meshy made, into ../sets_v1/icons_m. ICON_NEW=_v2 or _soft: the same set's second version, what it has of its own only, into ../sets_v1/icons_v2"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); DST = os.path.join(HERE, "..", "sets_v1", "icons")
VIEW = {"helm": ((.55, -1, .12), (0, 0, 1.74), .56), "chest": ((.45, -1, .12), (0, 0, 1.23), 1.05), "hands": ((-.55, -1, .15), (-.43, .08, 1.10), .52),
        "feet": ((-.8, -1, .15), (-.155, -.02, .31), .70), "cloak": ((-.25, 1, .05), (0, .25, .93), 1.32)}
PRE = "noonlion_"
if "greenwood" in sys.argv:
    HERE, PRE = os.path.normpath(os.path.join(HERE, "..", "greenwood")), "greenwood_"
    del VIEW["helm"]
    VIEW = {"hood": ((.45, -1, .1), (0, 0, 1.70), .84), **VIEW, "chest": ((.45, -1, .12), (0, 0, 1.12), 1.18), "hands": ((-.75, .8, .15), (-.43, .08, 1.10), .52), "feet": ((-.8, -1, .15), (-.155, -.02, .33), .76)}
for s, head in (("wolfskin", "pelt"), ("sporecap", "cap")):
    if s in sys.argv:
        HERE, PRE = os.path.normpath(os.path.join(HERE, "..", s)), s + "_"
        del VIEW["helm"]
        VIEW = {head: ((.45, -1, .1), (0, 0, 1.66), .90), **VIEW, "chest": ((.45, -1, .12), (0, 0, 1.12 if s == "wolfskin" else .97), 1.05 if s == "wolfskin" else 1.35),
                "hands": ((-.75, -.8 if s == "wolfskin" else .8, .15), (-.43, .08, 1.10), .52), "feet": ((-.8, -1, .15), (-.155, -.02, .33), .76)}
if "harvest" in sys.argv:
    HERE, PRE = os.path.normpath(os.path.join(HERE, "..", "harvest")), "harvest_"
    del VIEW["helm"]
    VIEW = {"hat": ((.35, -1, .10), (.0, 0, 1.70), .92), **VIEW, "chest": ((.45, -1, .12), (0, 0, 1.10), 1.18), "hands": ((-.9, -1, .25), (-.47, .08, 1.03), .56), "feet": ((-.6, -1, .15), (0, -.02, .25), .82), "cloak": ((-.25, 1, .05), (0, .25, 1.22), .78)}
if "copperwarden" in sys.argv:
    HERE, PRE = os.path.normpath(os.path.join(HERE, "..", "copperwarden")), "copperwarden_"
    del VIEW["helm"]
    VIEW = {"hat": ((.35, -1, .10), (.0, 0, 1.70), .92), **VIEW, "chest": ((.45, -1, .12), (0, 0, 1.10), 1.18), "hands": ((-.9, -1, .25), (-.47, .08, 1.03), .56), "feet": ((-.6, -1, .15), (0, -.02, .25), .82), "cloak": ((-.25, 1, .05), (0, .25, 1.22), .78)}
if "amberback" in sys.argv:
    HERE, PRE = os.path.normpath(os.path.join(HERE, "..", "amberback")), "amberback_"
    VIEW.update(helm=((.55, -1, .12), (0, 0, 1.80), .52), chest=((.45, -1, .12), (0, 0, 1.19), 1.16), legs=((-.55, -1, .10), (0, 0, .60), 1.05), feet=((-.8, -1, .15), (-.02, -.02, .25), .82))
if "fenstalker" in sys.argv:
    HERE, PRE = os.path.normpath(os.path.join(HERE, "..", "fenstalker")), "fenstalker_"
    del VIEW["helm"]
    VIEW = {"hood": ((.6, -1, .1), (0, 0, 1.70), .56), **VIEW, "chest": ((.45, -1, .12), (0, 0, 1.12), 1.16), "hands": ((-.9, -.9, .15), (-.44, .08, 1.07), .62), "legs": ((-.55, -1, .10), (0, 0, .60), 1.05), "feet": ((-.8, -1, .15), (-.02, -.02, .25), .82)}
if "tuskreaver" in sys.argv:
    HERE, PRE = os.path.normpath(os.path.join(HERE, "..", "tuskreaver")), "tuskreaver_"
    VIEW.update(helm=((.55, -1, .12), (0, -.01, 1.77), .60), chest=((.45, -1, .12), (0, 0, 1.18), 1.24), hands=((-.9, -.9, .15), (-.46, .08, 1.09), .68), legs=((-.55, -1, .10), (0, 0, .60), 1.05), feet=((-.8, -1, .15), (-.02, -.02, .27), .88))
if "mothoracle" in sys.argv:
    HERE, PRE = os.path.normpath(os.path.join(HERE, "..", "mothoracle")), "mothoracle_"
    del VIEW["helm"]
    VIEW = {"hood": ((.6, -1, .1), (0, .02, 1.80), .74), **VIEW, "chest": ((.45, -1, .12), (0, 0, 1.02), 1.36), "hands": ((-1, -.8, .15), (-.44, .08, 1.12), .66), "legs": ((-.55, -1, .10), (0, 0, .60), 1.05), "feet": ((-1, -.8, .15), (-.02, -.02, .25), .84)}
Z3 = dict(chest=((.45, -1, .12), (0, 0, 1.10), 1.24), hands=((-.9, -.9, .15), (-.45, .08, 1.08), .66), legs=((-.55, -1, .10), (0, 0, .60), 1.05), feet=((-.8, -1, .15), (-.02, -.02, .25), .84), cloak=VIEW["cloak"])
for s, head in (("stonecoil", {"helm": ((.55, -1, .12), (0, 0, 1.76), .56)}), ("bonepicker", {"helm": ((.85, -1, .10), (0, .02, 1.76), .66)}), ("sunlily", {"hood": ((.45, -1, .1), (0, .03, 1.78), .74)}),
                ("dunewalker", {"hood": ((-.5, -1, .1), (0, .02, 1.74), .68)}), ("steppewarden", {"hat": ((.35, -1, .10), (0, 0, 1.72), .86)}),
                ("emberforged", {"helm": ((.55, -1, .12), (0, .02, 1.77), .60)}), ("dunesting", {"helm": ((.75, -1, .10), (0, .02, 1.84), .70)}), ("lapis", {"hood": ((.35, -1, .08), (0, .01, 1.76), .72)}),
                ("flameguard2", {"helm": ((.55, -1, .12), (0, 0, 1.78), .60)}), ("viper", {"hood": ((.55, -1, .08), (0, 0, 1.73), .70)}), ("oasis", {"hat": ((.35, -1, .10), (0, 0, 1.76), .72)}),
                ("glacierheart", {"helm": ((.55, -1, .12), (0, .02, 1.79), .62)}), ("nightglass", {"helm": ((.55, -1, .08), (0, .03, 1.83), .78)}), ("aurora", {"hood": ((.30, -1, .06), (0, .04, 1.86), .92)}),
                ("silverhart", {"hood": ((.55, -1, .08), (0, -.02, 1.93), .98)}), ("snowdrift", {"hat": ((.40, -1, .10), (0, 0, 1.76), .64)}),
                ("regent", {"helm": ((.55, -1, .10), (0, .03, 1.86), .74)}), ("lanternjaw", {"helm": ((.80, -1, .08), (0, -.04, 1.84), .72)}), ("moonjelly", {"helm": ((.45, -1, .04), (0, .02, 1.76), .66)}),
                ("glasswing", {"helm": ((.55, -1, .10), (0, .02, 1.84), .62)}), ("lilypad", {"hat": ((.40, -1, .22), (0, 0, 1.80), .76)}), ("eclipse", {"helm": ((.45, -1, .08), (0, .06, 1.86), .90)}),
                ("kintsugi", {"helm": ((.50, -1, .08), (0, .03, 1.84), .76)}), ("springjaw", {"helm": ((.60, -1, .10), (0, .02, 1.82), .74)}), ("stormcrown", {"helm": ((.80, -1, .08), (0, .03, 1.88), .80)})):
    if s in sys.argv:
        HERE, PRE = os.path.normpath(os.path.join(HERE, "..", s)), s + "_"; VIEW = {**head, **Z3}
        if s == "steppewarden": VIEW.update(cloak=((-.25, 1, .05), (0, .25, 1.22), .78), chest=((.45, -1, .12), (0, 0, 1.10), 1.18))
        if s in ("nightglass", "silverhart", "regent", "lanternjaw", "eclipse", "kintsugi", "springjaw"): VIEW.update(chest=((.45, -1, .12), (0, 0, 1.12), 1.46))
        if s == "stormcrown": VIEW.update(chest=((.45, -1, .12), (0, .10, 1.18), 1.66))
        if s == "glasswing": VIEW.update(chest=((.45, -1, .12), (0, .10, 1.10), 1.62))
        if s in ("sunlily", "lapis", "aurora", "moonjelly"): VIEW.update(chest=((.45, -1, .12), (0, 0, 1.06 if s in ("aurora", "moonjelly") else 1.00), 1.52 if s in ("aurora", "moonjelly") else 1.36))
NEW = os.environ.get("ICON_NEW", ""); at = lambda *p: os.path.join(HERE, *p)
VIEW.setdefault("legs", ((-.55, -1, .10), (0, 0, .60), 1.05))
if not NEW and not os.path.exists(at("glb", "legs_rigged.glb")): del VIEW["legs"]
if NEW:
    BASE, HERE = HERE, HERE + NEW; DST += NEW if NEW in ("_m", "_f") else "_v2"; at = lambda *p: os.path.join(HERE if os.path.exists(os.path.join(HERE, *p)) else BASE, *p)
    VIEW = {k: v for k, v in VIEW.items() if os.path.exists(os.path.join(HERE, *((("tex_src", "cloak", "base_color.png") if NEW == "_f" else ("cloak_tex.py",)) if k == "cloak" else ("glb", k + "_rigged.glb"))))}
if "--mips" in sys.argv:
    from PIL import Image
    for k in VIEW:
        d = os.path.join(DST, PRE + k); im = Image.open(os.path.join(d, "icon.png")).convert("RGBa")
        if NEW:                                                      # drawn with room to spare, cut to the piece
            if k == "hands":                                         # one hand: the shapes that lie in the middle, without what comes in from the side
                import numpy as np
                q = np.array(im); m = np.pad(np.asarray(Image.fromarray(q[..., 3]).resize((384, 384), Image.BOX)) > 0, 1); f = np.zeros_like(m); f[1, :] = f[-2, :] = f[:, 1] = f[:, -2] = True; f &= m; n = 0
                while f.sum() != n: n = f.sum(); g = f.copy(); g[1:] |= f[:-1]; g[:-1] |= f[1:]; g[:, 1:] |= f[:, :-1]; g[:, :-1] |= f[:, 1:]; f = g & m
                q[np.asarray(Image.fromarray(np.uint8(f[1:-1, 1:-1]) * 255).resize(im.size, Image.NEAREST)) > 0] = 0; im = Image.fromarray(q, "RGBa")
            b = im.convert("RGBA").getchannel("A").point(lambda a: 255 * (a > 8)).getbbox(); assert b and min(b[:2]) > 0 and max(b[2:]) < im.width, k + " is wider than its picture"; e = int(max(b[2] - b[0], b[3] - b[1]) * 1.05); x, y = (b[0] + b[2] - e) // 2, (b[1] + b[3] - e) // 2; im = im.crop((x, y, x + e, y + e))
        s = 256; n = 0
        while s: im.resize((s, s), Image.BOX if not NEW else Image.LANCZOS).convert("RGBA").save(os.path.join(d, "albedo_mip%02d.png" % n)); s //= 2; n += 1
    s = Image.new("RGB", (256 * len(VIEW), 256), (70, 74, 88))
    for i, k in enumerate(list(VIEW)[:5] if len(VIEW) < 6 else VIEW):
        im = Image.open(os.path.join(DST, PRE + k, "albedo_mip00.png")); s.paste(im, (i * 256, 0), im)
    s.save(os.path.join(HERE, "work", "icons.png")); sys.exit()
if NEW and not os.environ.get("ICON_ALL"):                          # only what changed since its picture was drawn
    def old(k):
        pic = os.path.join(DST, PRE + k, "icon.png"); src = [at("glb", k + "_rigged.glb"), at("tex_src", k, "base_color.png")] + ([at("work", "chest_soft.npz")] if k == "chest" else [])
        return not os.path.exists(pic) or any(os.path.exists(f) and os.path.getmtime(f) > os.path.getmtime(pic) for f in src)
    VIEW = {k: v for k, v in VIEW.items() if old(k)}; print("DRAW", PRE, *VIEW, flush=True)
    if not VIEW: sys.exit()
import bpy, numpy as np
ME, AT = HERE, at
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nl_common import *
HERE, at_ = ME, AT
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
for k, (d, at, scale) in VIEW.items():
    for o in list(bpy.data.objects):
        if not o.name.startswith("nl_cam") and o.type != "LIGHT": bpy.data.objects.remove(o, do_unlink=True)
    ours = bpy.data.materials.new("ours_" + k); second = bpy.data.materials.new("second_" + k); second.use_nodes = True
    next(x for x in second.node_tree.nodes if x.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (.11, .06, .035, 1)
    cloth = {"greenwood": "tuskreaver", "sporecap": "harvest"}.get(os.path.basename(HERE).split("_soft")[0]) if k == "chest" else None
    if cloth: textured(second, os.path.join(HERE, "..", cloth, "tex_src", "chest"), 2)              # undershirt.py's cloth
    b, bsdf = textured(ours, at_("tex_src", k), 2)
    if k == "cloak":
        z = np.load(at_("work", "cloak_mesh.npz")); me = bpy.data.meshes.new(k)
        me.from_pydata([(-p[0], -p[2], p[1]) for p in z["pos"].tolist()], [], z["tri"].tolist())
        u = me.uv_layers.new(name="UVMap")
        for l in me.loops: u.data[l.index].uv = (z["uv"][l.vertex_index][0], 1 - z["uv"][l.vertex_index][1])
        for p in me.polygons: p.use_smooth = True
        o = bpy.data.objects.new(k, me); sc.collection.objects.link(o); me.materials.append(ours)
        ours.node_tree.links.new(b.outputs["Alpha"], bsdf.inputs["Alpha"])
    else:
        for o in new(at_("glb", k + "_rigged.glb")):
            if o.type != "MESH": continue
            for i, m in enumerate(o.data.materials): o.data.materials[i] = second if m and m.name.startswith("game_material_1") else ours
            if o.name.startswith("Ico") or (k in ("hands", "feet") and False): o.hide_render = True
    sheets = os.path.join(HERE, "work", "chest_soft.npz")
    if k == "chest" and NEW and os.path.exists(sheets):                 # the cloth of the skirt, as it was sewn
        z = np.load(sheets); v_, f_, u_ = [], [], []
        for i in range(int(z["count"])):
            P, U = z["P%d" % i], z["U%d" % i].reshape(-1, 2); a, b_ = P.shape[:2]; n0 = len(v_); v_ += P.reshape(-1, 3).tolist()
            for r in range(a - 1):
                for c in range(b_ - 1): q = [r * b_ + c, r * b_ + c + 1, (r + 1) * b_ + c + 1, (r + 1) * b_ + c]; f_.append([n0 + x for x in q]); u_ += [tuple(U[x]) for x in q]
        me = bpy.data.meshes.new("cloth"); me.from_pydata(v_, [], f_); w = me.uv_layers.new(name="UVMap"); w.data.foreach_set("uv", np.array(u_, np.float32).ravel()); me.materials.append(ours); o = bpy.data.objects.new("cloth", me); sc.collection.objects.link(o)
        for p in me.polygons: p.use_smooth = True
    sc.render.film_transparent = True
    d_ = os.path.join(DST, PRE + k); os.makedirs(d_, exist_ok=True)
    render([(os.path.join(d_, "icon.png"), d)], at, scale * ((2.1 if k == "chest" else 1.6) if NEW else 1), 1536 if NEW else 1024)
