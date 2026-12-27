"""opening.py: the video's opening, shot by shot. blender -b --factory-startup --python opening.py -- <out png or folder> shot=<n> [t=seconds into the shot] [film=a-b] w= h= s=
Uses scene.py (surfaces, plants, fog, cloth) and rig.py/play.py; the place here is a ruined village under a black sun. Blender axes: the heroes look along -Y."""
import sys, os, math, random, time
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D); sys.dont_write_bytecode = True
import scene as S, rig as R, play, bpy, numpy as np, bmesh
from mathutils import Vector, Matrix, noise, Euler
K, g, sc, W3, light, mat, mesh, new = S.K, S.g, S.sc, S.W3, S.light, S.mat, S.mesh, S.new; T0 = time.time(); FPS = g("fps", 30)
rnd = S.rnd; sm = lambda u: (lambda v: v * v * (3 - 2 * v))(max(0, min(1, u)))


# ------------------------------------------------ the place
def height(x, y):
    r = math.hypot(x * .9, y * .55); n = noise.fractal(Vector((x * .35, y * .35, 1.7)), 1, 2, 4); return .035 * n + .02 * noise.noise(Vector((x * 2.1, y * 2.1, 0))) + max(0, r - 11) ** 1.25 * .10 * (.7 + .6 * noise.noise(Vector((x * .1, y * .1, 5)))) + max(0, abs(x) - 3.2) ** 1.1 * .05 * (1 + noise.noise(Vector((x * .3, y * .3, 8))))


S.height = height; S.free = lambda x, y: abs(x - .3 * math.sin(y * .3)) > 2.9 + .6 * noise.noise(Vector((y * .4, 1, 0)))


def ground():
    S.ground(); o = bpy.data.objects["ground"]; m = o.data.materials[0]; nt = m.node_tree; b = R.PRINC(m); N, L = nt.nodes.new, nt.links.new            # a trodden cobble street through the mud
    c = N("ShaderNodeTexCoord"); mp = N("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (.9,) * 3; L(c.outputs["UV"], mp.inputs[0]); T = {}
    for f, col in (("Diffuse", True), ("Rough", False), ("nor_gl", False)): T[f] = N("ShaderNodeTexImage"); T[f].image = R.img(S.DL + "mossy_cobblestone/%s.jpg" % f, col); L(mp.outputs[0], T[f].inputs[0])
    s = N("ShaderNodeSeparateXYZ"); L(c.outputs["Object"], s.inputs[0]); ab = N("ShaderNodeMath"); ab.operation = "ABSOLUTE"; L(s.outputs[0], ab.inputs[0]); nz = N("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = .9; nz.inputs["Detail"].default_value = 5; L(c.outputs["Object"], nz.inputs["Vector"]); ad = N("ShaderNodeMath"); ad.operation = "MULTIPLY_ADD"; ad.inputs[1].default_value = 5.0; ad.inputs[2].default_value = -2.5; L(nz.outputs[0], ad.inputs[0]); su = N("ShaderNodeMath"); L(ab.outputs[0], su.inputs[0]); L(ad.outputs[0], su.inputs[1]); mr = N("ShaderNodeMapRange"); [setattr(mr.inputs[i], "default_value", v) for i, v in ((1, 1.7), (2, 2.7), (3, .93), (4, 0))]; L(su.outputs[0], mr.inputs[0])
    dk = N("ShaderNodeMix"); dk.data_type = "RGBA"; dk.blend_type = "MULTIPLY"; dk.inputs[0].default_value = 1; dk.inputs[7].default_value = (.52, .60, .70, 1); L(T["Diffuse"].outputs[0], dk.inputs[6])
    for sock, src in (("Base Color", dk.outputs[2]), ("Roughness", None), ("Normal", None)):
        old = b.inputs[sock].links[0].from_socket
        if src is None and sock == "Roughness": w = N("ShaderNodeMath"); w.operation = "SUBTRACT"; w.inputs[1].default_value = .28; L(T["Rough"].outputs[0], w.inputs[0]); src = w.outputs[0]
        if src is None: nm = N("ShaderNodeNormalMap"); nm.inputs[0].default_value = 1.4; L(T["nor_gl"].outputs[0], nm.inputs["Color"]); src = nm.outputs[0]
        x = N("ShaderNodeMix"); x.data_type = {"Base Color": "RGBA", "Roughness": "FLOAT", "Normal": "VECTOR"}[sock]; i, o_ = {"RGBA": ((6, 7), 2), "FLOAT": ((2, 3), 0), "VECTOR": ((4, 5), 1)}[x.data_type]; L(mr.outputs[0], x.inputs[0]); L(old, x.inputs[i[0]]); L(src, x.inputs[i[1]]); L(x.outputs[o_], b.inputs[sock])


BL = []; GLOW = []


def block(M, w, d, h, m):
    if not BL:
        for i in range(12): V, F = S.stone(1, 1, 1, i, .038); o = mesh("blk", V, F, m); BL.append(o.data); bpy.data.objects.remove(o)
    o = new("b", rnd.choice(BL)); o.matrix_world = M @ Matrix.Diagonal((w, d, h, 1)); return o


def beam(a, b, r, m):
    a, b = Vector(a), Vector(b); d = b - a; V, F = S.stone(1, 1, 1, rnd.randrange(99), .05); o = mesh("beam", V, F, m); o.matrix_world = Matrix.Translation((a + b) / 2) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Diagonal((r, r, d.length, 1)); return o


def wall(X, l, h, m, broken, holes=(), c=.42):
    """courses of hewn stone, windows left open, the top broken off along a noise line"""
    sd = rnd.uniform(0, 99); z = 0; k = 0
    while z < h:
        x = -l / 2 - (.3 if k % 2 else 0)
        while x < l / 2:
            w = rnd.uniform(.55, 1.0); a, b = max(x, -l / 2), min(x + w, l / 2); mx = (a + b) / 2; top = h * (1 - broken * max(0, .5 + 1.2 * noise.noise(Vector((mx * .45, sd, 0))) + .3 * noise.noise(Vector((mx * 2, sd, 4)))))
            if b - a > .12 and z < top and not any(hx - hw / 2 < mx < hx + hw / 2 and hz < z + c / 2 < hz + hh for hx, hz, hw, hh in holes): block(X @ Matrix.Translation((mx, rnd.uniform(-.03, .03), z + c / 2)), b - a - .015, .55 + rnd.uniform(-.04, .06), c - .012, m)
            x += w
        z += c; k += 1


def house(x, y, turn, w, d, h, m, wood, broken=.35, roof=.7, lit=0):
    X = Matrix.Translation((x, y, height(x, y) - .3)) @ Matrix.Rotation(math.radians(turn), 4, "Z")
    win = lambda l: [(hx, 1.4, .95, 1.5) for hx in ((-l * .27, l * .27) if l > 5 else (0,))] + ([(hx, 4.3, .85, 1.3) for hx in (-l * .25, l * .25)] if h > 5 else [])
    wall(X @ Matrix.Translation((0, -d / 2, 0)), w, h, m, broken, [(0, 0, 1.3, 2.7)] + (win(w) if w > 6 else [])); wall(X @ Matrix.Translation((0, d / 2, 0)), w, h, m, broken, win(w)); R4 = Matrix.Rotation(math.pi / 2, 4, "Z")
    for s in (-1, 1): wall(X @ Matrix.Translation((s * w / 2, 0, 0)) @ R4, d, h, m, broken * .6, win(d))
    P = lambda a, b, c: (X @ Vector((a, b, c)))[:]; top = h - .2; peak = h + d * .62; n = int(w / .8)            # rafters, most of them still up, over the length of the house
    for i in range(n + 1):
        a = -w / 2 + w * i / n
        for s in (-1, 1):
            if rnd.random() < roof: e = 1 if rnd.random() < .7 else rnd.uniform(.35, .8); beam(P(a, s * (d / 2 + .35), top - .25), P(a, s * (d / 2 + .35) * (1 - e), top - .25 + (peak - top) * e), .15, wood)
    if roof > .4: beam(P(-w / 2, 0, peak), P(w * rnd.uniform(.1, .5), 0, peak - rnd.uniform(0, .3)), .2, wood)
    for i in range(10):
        q = X @ Vector((rnd.uniform(-w * .7, w * .7), rnd.choice((-1, 1)) * (d / 2 + rnd.uniform(.5, 1.6)), 0)); q.x = math.copysign(max(abs(q.x), 3.9), x); block(Matrix.Translation((q.x, q.y, height(q.x, q.y) + .08)) @ Euler((rnd.uniform(-.6, .6), rnd.uniform(-.6, .6), rnd.uniform(0, 6))).to_matrix().to_4x4(), rnd.uniform(.4, .9), rnd.uniform(.4, .6), rnd.uniform(.3, .42), m)
    if lit: light("POINT", "hearth", P(0, 0, 1.6), None, lit, (1.0, .36, .09), .5); GLOW.append(P(0, 0, 1.0))


def tower(x, y, r, h, m, lit=0):
    z = -.5; k = 0; n = int(6.283 * r / .85); sd = rnd.uniform(0, 50)
    while z < h:
        for i in range(n):
            a = 6.2832 * (i + (k % 2) * .5) / n; top = h * (1 - .34 * max(0, .45 + 1.1 * noise.noise(Vector((math.cos(a) * 1.1, math.sin(a) * 1.1, sd)))))
            if z > top or (k % 9 in (4, 5, 6) and i % (n // 4) == 0): continue
            rr = r * (1.16 if z < 1 else 1.0 if z < h * .72 else 1.12); block(Matrix.Translation((x + math.cos(a) * rr, y + math.sin(a) * rr, height(x, y) + z)) @ Matrix.Rotation(a + math.pi / 2, 4, "Z"), 6.2832 * rr / n - .02, .6, .43, m)
        z += .45; k += 1
    if lit: light("POINT", "hearth", (x, y, height(x, y) + h * .55), None, lit, (1.0, .36, .09), .5)


def lamp(x, y, wood, e=26, side=1):
    z = height(x, y); beam((x, y, z - .3), (x + .05, y, z + 2.6), .13, wood); beam((x, y, z + 2.45), (x + .62 * side, y, z + 2.55), .09, wood); q = (x + .52 * side, y, z + 2.05); o = mesh("lamp", *S.ball(.085, 10, 8), mat("lampglass", (1, .6, .3), .4, (1, .42, .12), 30)); o.location = q
    for a in range(4): beam((q[0] + .1 * math.cos(a * 1.57 + .78), q[1] + .1 * math.sin(a * 1.57 + .78), q[2] - .16), (q[0] + .1 * math.cos(a * 1.57 + .78), q[1] + .1 * math.sin(a * 1.57 + .78), q[2] + .16), .018, wood)
    beam((q[0], q[1], q[2] + .16), (q[0], q[1], q[2] + .5), .03, wood); block(Matrix.Translation((q[0], q[1], q[2] + .19)), .3, .3, .06, None).data = BL[0]; light("POINT", "lamp", q, None, e, (1, .45, .14), .1)


def fence(x0, y0, x1, y1, wood):
    n = int(math.hypot(x1 - x0, y1 - y0) / 1.3); last = None
    for i in range(n + 1):
        x, y = x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n; z = height(x, y); lean = rnd.uniform(-.12, .12); p = Vector((x + lean, y + rnd.uniform(-.1, .1), z + rnd.uniform(.9, 1.2))); beam((x, y, z - .3), p, .11, wood)
        if last and rnd.random() < .8: beam(last - Vector((0, 0, .18)), p - Vector((0, 0, .18 if rnd.random() < .8 else .7)), .07, wood); beam(last - Vector((0, 0, .6)), p - Vector((0, 0, .6)), .07, wood)
        last = p


def place(end=True):
    ground(); st = S.surface("mossy_stone_wall", .5, (.80, .90, 1.0), .75, .9); wood = S.surface("tree_bark_03", 1.6, (.50, .48, .46), .5); bark = S.surface("tree_bark_03", .9, (.55, .66, .76), .55); BL.clear()
    for a in ((-8.6, -7.5, 82, 7.5, 5.5, 5.4, .30, .8, 160), (8.8, -9.5, -96, 8, 5.5, 5.8, .34, .75, 0), (-9.6, -18, 74, 8, 6, 6.2, .3, .8, 0), (9.6, -20.5, -80, 7.5, 6, 5.2, .45, .5, 200), (8.6, 2.0, -88, 7, 5.2, 3.8, .55, .45, 90), (-8.8, 4.5, 95, 7.5, 5.5, 5.4, .30, .85, 130), (9.2, 13.5, -84, 8, 6, 5.8, .3, .8, 160), (-9.4, 15.5, 100, 8, 6, 5.2, .4, .7, 0), (2.6, 23, 6, 10, 7, 6.4, .3, .8, 220))[:None if end else -1]: house(*a[:6], st, wood, *a[6:])
    tower(-6.4, -28, 2.7, 17, st, 260); tower(15, 25, 3.0, 19, st, 200); S.ARCH = (3.6, -25); S.ruin(st)
    lamp(-3.9, -4.6, wood, 30, 1); lamp(3.9, 5.2, wood, 30, -1); lamp(4.1, -14, wood, 40, -1); lamp(-4.0, 11.5, wood, 40, 1); fence(-4.4, -2.6, -4.7, 1.6, wood); fence(4.6, -5.2, 4.2, -1.2, wood); fence(4.4, 7, 4.8, 11, wood); fence(-4.6, -13.5, -4.5, -9, wood)
    rocks = S.asset("rock_moss_set_01") + S.asset("rock_moss_set_02") + S.asset("boulder_01"); roots = S.asset("root_cluster_01") + S.asset("root_cluster_02"); logs = S.asset("dead_tree_trunk") + S.asset("dead_tree_trunk_02") + S.asset("tree_stump_01"); ferns = S.asset("fern_02"); weeds = S.asset("nettle_plant") + S.asset("shrub_02"); twigs = S.asset("dry_branches_medium_01"); put, free = S.put, S.free
    for i in range(110):
        x, y = rnd.uniform(-15, 15), rnd.uniform(-26, 20)
        if free(x, y): put(rnd.choice(rocks), x, y, rnd.uniform(.35, 1.3), tilt=.2, sink=.15)
    for x, y, s in ((-4.6, -6.6, 2.6), (4.4, -3.4, 2.2), (-4.4, 3.2, 2.4), (4.6, 7.8, 2.6)): put(rnd.choice(roots), x, y, s, sink=.12)
    put(logs[0], 4.6, .8, 3.0, turn=1.3, sink=.05); put(logs[1], -4.8, -10.8, 3.4, turn=1.9, sink=.05)
    for i in range(700):
        x, y = rnd.uniform(-10, 10), rnd.uniform(-24, 17); a = free(x, y)
        if a or rnd.random() < .12: put(rnd.choice(ferns if rnd.random() < .6 else weeds), x, y, rnd.uniform(.3, .85) if a else rnd.uniform(.1, .22), tilt=.2, sink=.04)
    for i in range(260): x, y = rnd.uniform(-4.5, 4.5), rnd.uniform(-16, 12); put(rnd.choice(rocks), x, y, rnd.uniform(.04, .16), tilt=.4, sink=.25)
    for i in range(120): x, y = rnd.uniform(-7, 7), rnd.uniform(-16, 12); put(rnd.choice(twigs), x, y, rnd.uniform(.3, .8), tilt=.1, sink=.02)
    trees = []
    for i in range(46):
        a = rnd.uniform(0, 6.28); r = rnd.uniform(15, 34); x, y = math.cos(a) * r * .8, math.sin(a) * r
        if abs(x) < 5: continue
        if len(trees) < 12: V, F = S.dead_tree(rnd.uniform(9, 16), i); o = mesh("tree", V, F, bark); trees.append(o)
        else: o = new("tree", rnd.choice(trees).data)
        o.location = (x, y, height(x, y)); o.rotation_euler = (0, 0, a)
    straw = [mat("grass%d" % i, c, .7) for i, c in enumerate(((.12, .15, .11), (.21, .19, .12), (.11, .16, .17)))]; tufts = []
    for i in range(9):
        r = random.Random(i); V, F = [], []
        for _ in range(26):
            x, y, w, h = r.gauss(0, .07), r.gauss(0, .07), r.uniform(0, 6.28), r.uniform(.12, .42); dx, dy = math.cos(w), math.sin(w); b0 = len(V); lean = r.uniform(.05, .6)
            for k in range(5): u = k / 4; wd = .0055 * (1 - u) + .0004; q = lean * h * u * u; V += [(x + dx * q - dy * wd, y + dy * q + dx * wd, h * u * (1 - .25 * lean * u)), (x + dx * q + dy * wd, y + dy * q - dx * wd, h * u * (1 - .25 * lean * u))]
            F += [(b0 + 2 * k, b0 + 2 * k + 1, b0 + 2 * k + 3, b0 + 2 * k + 2) for k in range(4)]
        o = mesh("tuft", V, F, straw[i % 3]); tufts.append(o.data); bpy.data.objects.remove(o)
    for i in range(11000):
        x, y = rnd.uniform(-10, 10), rnd.uniform(-20, 14); n = noise.noise(Vector((x * .45, y * .45, 9))); f = free(x, y)
        if n < (-.15 if f else .22): continue
        o = new("tuft", rnd.choice(tufts)); s = rnd.uniform(.5, 1.2) * (1 if f else .45); o.location = (x, y, height(x, y) - .015); o.rotation_euler = (rnd.uniform(-.15, .15), rnd.uniform(-.15, .15), rnd.uniform(0, 6.28)); o.scale = (s, s, s)


# ------------------------------------------------ sky, black sun, far ridges
def sky(sun, size=.075, warm=1.0):
    """sun: direction to the black sun; the world shader paints dusk, cloud and corona for the eye, a dim blue for the light"""
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; nt = w.node_tree; N, L = nt.nodes.new, nt.links.new; bg = next(x for x in nt.nodes if x.type == "BACKGROUND"); sun = Vector(sun).normalized()
    def M(op, a, b=None, c=None, clamp=False):
        n = N("ShaderNodeMath"); n.operation = op; n.use_clamp = clamp
        for i, v in enumerate((a, b, c)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: L(v, n.inputs[i])
        return n.outputs[0]
    e = N("ShaderNodeTexEnvironment"); e.image = bpy.data.images.load(S.DL + "misty_pines/misty_pines_2k.hdr"); mx = N("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1; mx.inputs[7].default_value = (.36, .62, .95, 1); L(e.outputs[0], mx.inputs[6]); L(mx.outputs[2], bg.inputs[0]); bg.inputs[1].default_value = g("amb", .20)
    tc = N("ShaderNodeTexCoord"); v = tc.outputs["Generated"]; dt = N("ShaderNodeVectorMath"); dt.operation = "DOT_PRODUCT"; nn = N("ShaderNodeVectorMath"); nn.operation = "NORMALIZE"; L(v, nn.inputs[0]); L(nn.outputs[0], dt.inputs[0]); dt.inputs[1].default_value = sun; ang = M("ARCCOSINE", M("MINIMUM", dt.outputs["Value"], .9999999)); r = M("DIVIDE", ang, size)         # 1 at the moon's edge
    up = sun.cross(Vector((0, 0, 1))).normalized(); vv = sun.cross(up)
    def dot(c): d = N("ShaderNodeVectorMath"); d.operation = "DOT_PRODUCT"; L(nn.outputs[0], d.inputs[0]); d.inputs[1].default_value = c; return d.outputs["Value"]
    th = M("ARCTAN2", dot(up), dot(vv)); cb = N("ShaderNodeCombineXYZ"); L(M("COSINE", th), cb.inputs[0]); L(M("SINE", th), cb.inputs[1]); L(M("MULTIPLY", r, .10), cb.inputs[2]); nz = N("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.2; nz.inputs["Detail"].default_value = 6; nz.inputs["Roughness"].default_value = .62; L(cb.outputs[0], nz.inputs["Vector"])
    ray = M("ADD", .25, M("MULTIPLY", M("POWER", nz.outputs[0], 3.0), 7.0)); out = M("MAXIMUM", M("SUBTRACT", r, 1.0), 0.0); disc = M("GREATER_THAN", r, 1.0)
    ring = M("MULTIPLY", M("EXPONENT", M("MULTIPLY", out, -11.0)), 16.0); cor = M("MULTIPLY", M("EXPONENT", M("MULTIPLY", out, -1.5)), M("MULTIPLY", ray, 2.2)); halo = M("MULTIPLY", M("EXPONENT", M("MULTIPLY", out, -.42)), .22)
    cl = N("ShaderNodeTexNoise"); cl.inputs["Scale"].default_value = 2.3; cl.inputs["Detail"].default_value = 7; cl.inputs["Roughness"].default_value = .58; mp = N("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1, 1, 3.4); L(nn.outputs[0], mp.inputs[0]); L(mp.outputs[0], cl.inputs["Vector"]); cloud = N("ShaderNodeMapRange"); [setattr(cloud.inputs[i], "default_value", x) for i, x in ((1, .40), (2, .72), (3, 0), (4, 1))]; L(cl.outputs[0], cloud.inputs[0])
    sep = N("ShaderNodeSeparateXYZ"); L(nn.outputs[0], sep.inputs[0]); ramp = N("ShaderNodeValToRGB"); q = ramp.color_ramp.elements; q[0].position = .0; q[0].color = (.060, .135, .200, 1); q[1].position = .55; q[1].color = (.010, .030, .070, 1); L(sep.outputs[2], ramp.inputs[0])
    warmc = N("ShaderNodeCombineColor"); tot = M("ADD", M("ADD", M("MULTIPLY", M("ADD", ring, cor), disc), 0), M("MULTIPLY", halo, M("ADD", disc, .10))); near = M("MULTIPLY", M("MULTIPLY", cloud.outputs[0], M("EXPONENT", M("MULTIPLY", out, -.55))), M("MULTIPLY", disc, .80)); al = M("ADD", tot, near)
    for i, k in enumerate((1.0, .31, .055)): L(M("MULTIPLY", al, k * warm), warmc.inputs[i])
    cc = N("ShaderNodeMix"); cc.data_type = "RGBA"; cc.blend_type = "ADD"; cc.inputs[0].default_value = 1; L(ramp.outputs[0], cc.inputs[6]); cx = N("ShaderNodeMix"); cx.data_type = "RGBA"; cx.inputs[6].default_value = (0, 0, 0, 1); cx.inputs[7].default_value = (.030, .052, .075, 1); L(cloud.outputs[0], cx.inputs[0]); L(cx.outputs[2], cc.inputs[7])
    dm = N("ShaderNodeMix"); dm.data_type = "RGBA"; dm.inputs[6].default_value = (*eval(K.get('disc', '(.004, .006, .010)')), 1); L(M("GREATER_THAN", r, 1.0), dm.inputs[0]); L(cc.outputs[2], dm.inputs[7]); fin = N("ShaderNodeMix"); fin.data_type = "RGBA"; fin.blend_type = "ADD"; fin.inputs[0].default_value = 1; L(dm.outputs[2], fin.inputs[6]); L(warmc.outputs[0], fin.inputs[7])
    eye = N("ShaderNodeBackground"); L(fin.outputs[2], eye.inputs[0]); eye.inputs[1].default_value = g("skyk", 1.0); lp = N("ShaderNodeLightPath"); ms = N("ShaderNodeMixShader"); L(lp.outputs["Is Camera Ray"], ms.inputs[0]); L(bg.outputs[0], ms.inputs[1]); L(eye.outputs[0], ms.inputs[2]); L(ms.outputs[0], next(x for x in nt.nodes if x.type == "OUTPUT_WORLD").inputs[0])
    # ridges, each further one paler, warmer under the sun
    for i, (d, h, c) in enumerate(((62, 9, (.020, .036, .052)), (90, 17, (.034, .060, .082)), (130, 30, (.052, .088, .115)))):
        V, F = [], []; n = 260
        for k in range(n + 1): a = 6.2832 * k / n; q = Vector((math.cos(a) * 2.2, math.sin(a) * 2.2, i * 7.1)); z = h * (.55 + .8 * noise.fractal(q, .9, 2.1, 6)); V += [(math.cos(a) * d, math.sin(a) * d, -12), (math.cos(a) * d, math.sin(a) * d, max(1.5, z))]
        F = [(2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1) for k in range(n)]; m = bpy.data.materials.new("ridge%d" % i); m.use_nodes = True; t = m.node_tree; b = R.PRINC(m); b.inputs["Base Color"].default_value = (0, 0, 0, 1); b.inputs["Specular IOR Level"].default_value = 0; b.inputs["Emission Color"].default_value = (*c, 1); b.inputs["Emission Strength"].default_value = 1; o = mesh("ridge", V, F, m, False); o.visible_shadow = False


def fog(dens):
    o = S.fog(dens); o.scale = (76, 86, 18); o.location = (0, -4, 7.5); m = o.data.materials[0]; nt = m.node_tree            # thin where they fight, thicker with the distance both ways
    for n in nt.nodes:
        if n.type == "MAP_RANGE" and n.inputs[0].links and n.inputs[0].links[0].from_node.type == "SEPXYZ" and n.inputs[0].links[0].from_socket.name == "Y":
            s = n.inputs[0].links[0].from_node; a = nt.nodes.new("ShaderNodeMath"); a.operation = "ABSOLUTE"; nt.links.new(s.outputs[1], a.inputs[0]); nt.links.new(a.outputs[0], n.inputs[0]); [setattr(n.inputs[i], "default_value", v) for i, v in ((1, 3), (2, 22), (3, .32), (4, 1.25))]; return o


def spores(c=(0, 0), n=240):
    ms = [mat("mote", (1, .6, .2), .5, (1, .30, .05), 9), mat("mote2", (.6, .9, 1), .5, (.20, .60, 1), 7)]; V, F = S.ball(1, 6, 4); src = [mesh("m", V, F, m) for m in ms]
    for i in range(n): o = new("mote", src[0 if rnd.random() < .7 else 1].data); o.location = (c[0] + rnd.uniform(-7, 7), c[1] + rnd.uniform(-10, 8), rnd.uniform(.1, 4.5)); o.scale = (rnd.choice((.003, .005, .005, .008)),) * 3; S.MOTES.append((o, o.location.copy(), rnd.uniform(0, 6.28), rnd.uniform(.1, .35)))
    [bpy.data.objects.remove(o) for o in src]


# ------------------------------------------------ magic
def bell_mat(c, e):
    """a jelly's bell: see-through in the middle, lit at its rim"""
    m = bpy.data.materials.get("bell")
    if m: return m
    m = bpy.data.materials.new("bell"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, L = nt.nodes.new, nt.links.new; w = N("ShaderNodeLayerWeight"); w.inputs[0].default_value = .35; r = N("ShaderNodeMapRange"); [setattr(r.inputs[i], "default_value", x) for i, x in ((1, 0), (2, .8), (3, .22), (4, 1))]; L(w.outputs[1], r.inputs[0]); em = N("ShaderNodeEmission"); em.inputs[0].default_value = (*c, 1); em.inputs[1].default_value = e; t = N("ShaderNodeBsdfTransparent"); x = N("ShaderNodeMixShader"); L(r.outputs[0], x.inputs[0]); L(t.outputs[0], x.inputs[1]); L(em.outputs[0], x.inputs[2]); o = N("ShaderNodeOutputMaterial"); L(x.outputs[0], o.inputs[0]); m.surface_render_method = "BLENDED"; return m


def glow_mat(name, c, e): return bpy.data.materials.get(name) or mat(name, (0, 0, 0), .5, c, e)


def spray(at, push, n, seed, age, c=(1, .24, .03), size=1.0, speed=6.0, e=7, spread=.8, life=.6):
    """sparks as streaks along their flight, `age` seconds after the blow (a still's or a frame's own mesh)"""
    r = random.Random(seed); V, F = [], []; at = Vector(at)
    for i in range(n):
        v = (Vector(push) + Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(.15, .9))) * spread) * speed * r.uniform(.15, 1.0) ** 1.4; T = r.uniform(.12, life)
        if age <= 0 or age > T: continue
        pos = lambda t: at + v * (1 - math.exp(-3 * t)) / 3 + Vector((0, 0, -4.9 * t * t)); p, q = pos(age), pos(max(0, age - .028)); d = p - q; w = r.uniform(.0018, .006) * size * (1 - age / T) ** .5; a = d.cross(Vector((.3, .5, .8))).normalized() * w; b = d.cross(a).normalized() * w; k = len(V); V += [q, p - d * .25 + a, p - d * .25 + b, p - d * .25 - a, p - d * .25 - b, p]; F += [(k, k + 1 + i, k + 1 + (i + 1) % 4) for i in range(4)] + [(k + 5, k + 1 + (i + 1) % 4, k + 1 + i) for i in range(4)]
    return mesh("spray", V, F, glow_mat("spark%.2f%.2f" % c[1:], c, e)) if V else None


def dust(at, age, eye, n=46, size=1.0, seed=0, spread=2.2, life=1.6, c=(.34, .22, .15)):
    """a ring of dust thrown out along the ground: soft cards towards the eye, thinning as they grow"""
    if age <= 0: return
    r = random.Random(seed); at = Vector(at)
    for i in range(n):
        a = 6.2832 * i / n + r.uniform(-.2, .2); v = spread * r.uniform(.35, 1.0); T = life * r.uniform(.6, 1.0); d = (1 - math.exp(-3.2 * age)) / 3.2 * v * 2.2; k = age / T
        if k >= 1: continue
        p = at + Vector((math.cos(a) * d, math.sin(a) * d, .08 + r.uniform(.05, .5) * (1 - math.exp(-2.5 * age)) * size)); w = size * r.uniform(.28, .55) * (.45 + 1.5 * (1 - math.exp(-2.5 * age))); q = (Vector(eye) - p).to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Rotation(r.uniform(0, 6), 4, "Z"); o = mesh("dust", [(-w, -w, 0), (w, -w, 0), (w, w, 0), (-w, w, 0)], [(0, 1, 2, 3)], dust_mat(c)); o.data.uv_layers.new(name="UVMap"); [setattr(o.data.uv_layers[0].data[j], "uv", ((0, 0), (1, 0), (1, 1), (0, 1))[j]) for j in range(4)]; o.matrix_world = Matrix.Translation(p) @ q; o.visible_shadow = False; o.color = (r.uniform(0, 9), 0, 0, min(1, age * 14) * (1 - k) ** 1.6 * .2)


def dust_mat(c):
    m = bpy.data.materials.get("dust")
    if m: return m
    m = bpy.data.materials.new("dust"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, L = nt.nodes.new, nt.links.new; uv = N("ShaderNodeUVMap"); oi = N("ShaderNodeObjectInfo"); sp = N("ShaderNodeSeparateColor"); L(oi.outputs["Color"], sp.inputs[0]); gr = N("ShaderNodeTexGradient"); gr.gradient_type = "SPHERICAL"; mp = N("ShaderNodeMapping"); mp.vector_type = "TEXTURE"; mp.inputs["Location"].default_value = (.5, .5, 0); mp.inputs["Scale"].default_value = (.5, .5, 1); L(uv.outputs[0], mp.inputs[0]); L(mp.outputs[0], gr.inputs[0]); nz = N("ShaderNodeTexNoise"); nz.noise_dimensions = "4D"; nz.inputs["Scale"].default_value = 3.2; nz.inputs["Detail"].default_value = 5; L(uv.outputs[0], nz.inputs["Vector"]); L(sp.outputs[0], nz.inputs["W"]); r = N("ShaderNodeMapRange"); [setattr(r.inputs[i], "default_value", x) for i, x in ((1, .34), (2, .68), (3, 0), (4, 1.4))]; L(nz.outputs[0], r.inputs[0])
    x = N("ShaderNodeMath"); x.operation = "MULTIPLY"; L(gr.outputs[1], x.inputs[0]); L(r.outputs[0], x.inputs[1]); y = N("ShaderNodeMath"); y.operation = "MULTIPLY"; y.use_clamp = True; L(x.outputs[0], y.inputs[0]); L(oi.outputs["Alpha"], y.inputs[1]); em = N("ShaderNodeEmission"); em.inputs[0].default_value = (*c, 1); em.inputs[1].default_value = .55; df = N("ShaderNodeBsdfDiffuse"); df.inputs[0].default_value = (*c, 1); ad = N("ShaderNodeAddShader"); L(em.outputs[0], ad.inputs[0]); L(df.outputs[0], ad.inputs[1]); tr = N("ShaderNodeBsdfTransparent"); mx = N("ShaderNodeMixShader"); L(y.outputs[0], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(ad.outputs[0], mx.inputs[2]); o = N("ShaderNodeOutputMaterial"); L(mx.outputs[0], o.inputs[0]); m.surface_render_method = "BLENDED"; return m


def arc_trail(t, who, j, a, b, dur, c, glow, n=36):
    """the air behind a swung blade: a strip between two points of it over the last `dur` seconds, bright at the blade"""
    e = 1 / 60; ks = range(-2, int(dur / e) + 3); K_ = [who.world(t - k * e)[j] for k in ks]; ends = [np.array([(W @ np.array([0, y, 0, 1]))[:3] for W in K_]) for y in (a, b)]; P = []           # the clip's own 60 poses a second, joined by a curve
    def curve(E, x): i = int(x); u = x - i; p0, p1, p2, p3 = E[max(i - 1, 0)], E[i], E[min(i + 1, len(E) - 1)], E[min(i + 2, len(E) - 1)]; return W3(.5 * (2 * p1 + (p2 - p0) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (3 * p1 - p0 - 3 * p2 + p3) * u ** 3))
    for i in range(n + 1): x = 2 + dur / e * i / n; P.append((curve(ends[0], x), curve(ends[1], x)))
    V = [p for q in P for p in (q[0], q[0].lerp(q[1], .6), q[1])]; F = [(3 * i + k, 3 * i + k + 1, 3 * i + k + 4, 3 * i + k + 3) for i in range(n) for k in (0, 1)]; o = mesh("trail", V, F, fade_mat("trail%.2f" % c[2], c, glow)); u = o.data.uv_layers.new(name="UVMap")
    for l in o.data.loops: i, k = divmod(l.vertex_index, 3); u.data[l.index].uv = (i / n, (0, .6, 1)[k])
    o.visible_shadow = False; return o


def fade_mat(name, c, e):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, L = nt.nodes.new, nt.links.new; uv = N("ShaderNodeUVMap"); s = N("ShaderNodeSeparateXYZ"); L(uv.outputs[0], s.inputs[0]); inv = N("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1; L(s.outputs[0], inv.inputs[1]); p = N("ShaderNodeMath"); p.operation = "POWER"; p.inputs[1].default_value = 1.8; L(inv.outputs[0], p.inputs[0]); nz = N("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 5; mp = N("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (.5, 7, 1); L(uv.outputs[0], mp.inputs[0]); L(mp.outputs[0], nz.inputs["Vector"]); q = N("ShaderNodeMath"); q.operation = "MULTIPLY"; L(p.outputs[0], q.inputs[0]); L(s.outputs[1], q.inputs[1]); z = N("ShaderNodeMath"); z.operation = "MULTIPLY"; z.use_clamp = True; L(q.outputs[0], z.inputs[0]); k = N("ShaderNodeMapRange"); [setattr(k.inputs[i], "default_value", x) for i, x in ((1, .35), (2, .7), (3, .15), (4, 1))]; L(nz.outputs[0], k.inputs[0]); L(k.outputs[0], z.inputs[1])
    em = N("ShaderNodeEmission"); em.inputs[0].default_value = (*c, 1); em.inputs[1].default_value = e; tr = N("ShaderNodeBsdfTransparent"); mx = N("ShaderNodeMixShader"); L(z.outputs[0], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(em.outputs[0], mx.inputs[2]); o = N("ShaderNodeOutputMaterial"); L(mx.outputs[0], o.inputs[0]); m.surface_render_method = "BLENDED"; return m


def noon(a, b, age):
    """High Noon: a lance of sun-gold from the wand's disc to b, gone in a fifth of a second"""
    if age > .22: return
    k = math.exp(-age * 16); d = b - a; n = d.to_track_quat("Z", "Y").to_matrix().to_4x4()
    for w, c, e in ((.045, (1, .20, .02), 5), (.016, (1, .62, .25), 14)):
        V, F = [], []; S.tube([a + d * (i / 12) for i in range(13)], [w * k * (.25 + .75 * math.sin(math.pi * min(1, i / 12 * .85 + .15))) for i in range(13)], 8, V, F); o = mesh("noon", V, F, glow_mat("noon%.2f" % c[1], c, e)); o.visible_shadow = False
    for i in range(16):
        w = 6.2832 * i / 16; l = (.30 if i % 2 else .17) * k; p = n.to_3x3() @ Vector((math.cos(w), math.sin(w), 0)); q = n.to_3x3() @ Vector((-math.sin(w), math.cos(w), 0)) * .012; o = mesh("ray", [a + p * .05 - q, a + p * .05 + q, a + p * (.05 + l)], [(0, 1, 2)], glow_mat("noon0.20", (1, .20, .02), 5)); o.visible_shadow = False
    spray(b, (0, .2, .3), 90, 21, age, (1, .34, .05), .7, 4, 8, .8, .35); light("POINT", "noon", a.lerp(b, .15), None, 90 * k, (1, .55, .18), .1); light("POINT", "noon2", b + Vector((0, .35, 0)), None, 110 * k, (1, .55, .18), .1)


def bolt(path, u, r=.13, c=(.18, .62, 1.0), length=.32, seed=0, power=60):
    """a jelly-blue bolt at share u of its path: a bright bell with threads streaming behind it"""
    P = lambda x: path(max(0, x)); head = P(u); d = (P(u) - P(u - .02)).normalized(); r_ = random.Random(seed); q = d.to_track_quat("Z", "Y").to_matrix().to_4x4(); V, F = S.ball(1, 20, 14); V = [(x * r, y * r, (z if z > 0 else z * .25) * r * .9) for x, y, z in V]; o = mesh("bolt", V, F, bell_mat((.04, .34, 1.0), 5)); o.matrix_world = Matrix.Translation(head) @ q; o.visible_shadow = False
    V, F = S.ball(1, 14, 10); i = mesh("boltin", [tuple(a * r * .36 for a in v) for v in V], F, glow_mat("bolthot", (.40, .80, 1), 14)); i.matrix_world = Matrix.Translation(head + d * r * .35); i.visible_shadow = False
    for k in range(8):
        a = 6.28 * k / 8; off = q.to_3x3() @ Vector((math.cos(a), math.sin(a), 0)) * r * (.75 if k % 2 else .35); n = 18; pts = []; l = length * r_.uniform(.55, 1.1); ph = r_.uniform(0, 6)
        for j in range(n): s = j / (n - 1); w = Vector((math.sin(s * 9 + ph), math.cos(s * 7 + ph), math.sin(s * 8 + 2 * ph))) * .04 * s; pts.append(P(u - l * s) + off * (1 - .3 * s) + w)
        V, F = [], []; S.tube(pts, [r * .075 * (1 - s / n) + .001 for s in range(n)], 5, V, F); t = mesh("thread", V, F, glow_mat("boltthread%d" % (k % 3), ((.04, .32, 1), (.42, .10, 1), (.06, .60, 1))[k % 3], 3)); t.visible_shadow = False
    light("POINT", "bolt", head, None, power, c, .12); return head


def rings(at, t, r=1.0):
    """the caster's circles of light on the ground and round her"""
    for k, (rr, z, tilt, w) in enumerate(((1.25, .05, 0, .010), (1.05, .06, 0, .005), (.70, .05, 0, .004))):
        V, F = [], []; pts = [Vector((math.cos(a) * rr * r, math.sin(a) * rr * r, 0)) for a in (6.2832 * i / 96 for i in range(97))]; S.tube(pts, [w * (.4 + .6 * abs(math.sin(i * .13 + k))) for i in range(97)], 5, V, F)
        o = mesh("ring", V, F, glow_mat("ring%d" % (k % 2), ((.2, .66, 1), (.55, .34, 1))[k % 2], 10)); o.location = Vector(at) + Vector((0, 0, z)); o.rotation_euler = (tilt, tilt * .6, t * (1 if k % 2 else -1.4)); o.visible_shadow = False


def key(loc, to, p, c, size=1.4):
    """a light for the heroes alone: the fur stays with its own cold front and lit edges"""
    o = light("AREA", "rim%d" % len(bpy.data.lights), loc, to, p, c, size); col = bpy.data.collections.get("heroes") or bpy.data.collections.new("heroes"); o.light_linking.receiver_collection = col; return o


def low_sun(s, power, volume=.22, at=(0, 0, .5)): l = light("SPOT", "low sun", tuple(Vector(s.sun).normalized() * 72 + Vector((0, 0, .5))), at, power * 4, WARM, 1.2, spot_size=.36, spot_blend=.8); l.data.volume_factor = volume


# ------------------------------------------------ the shots: who does what, from where it is seen
def F(x, y, yaw, *p): return play.Fighter(x, -y, yaw, [tuple(list(q) + [0] * (6 - len(q))) for q in p])       # yaw 0 looks along -Y


def meet(b, j, when, p):
    """moves fighter b so that its joint j is at p (Blender's x, y) at that second"""
    q = b.world(when)[j][:3, 3]; b.x += p[0] - q[0]; b.z += -p[1] - q[2]; return b


class Shot:
    ramp = ((-99, 1),); jolts = ()          # ramp: (second of the action, speed from there on); jolts: (second of the action, metres)

    def clock(s, u):
        """the action's second at second u of the film (the two agree at 0)"""
        if u <= 0: return u
        t = 0.0
        for i, (a, v) in enumerate(s.ramp):
            b = s.ramp[i + 1][0] if i + 1 < len(s.ramp) else 1e9
            if b <= t: continue
            need = (b - max(t, a)) / v
            if u <= need: return max(t, a) + u * v
            u -= need; t = b
        return t

    def view(s, u):
        """the camera at second u of the film, with a hand's unrest and a jolt at each blow"""
        a, f, l, foc = s.cam(u); j = Vector((math.sin(u * 1.7), math.sin(u * 2.3 + 1), math.sin(u * 1.9 + 2))) * .008; t = s.clock(u)
        for h, k in s.jolts:
            d = t - h
            if d >= 0: j += Vector((math.sin(d * 61 + .6), math.sin(d * 47 + 1.2), math.sin(d * 73 + 2))) * k * math.exp(-d * 7)
        return Vector(a) + j, Vector(f) + j * .5, l, foc


exec(open(os.path.join(D, "shots.py")).read())


def rim(loc, to, p, c, size=2.0): light("AREA", "rim%d" % len(bpy.data.lights), loc, to, p, c, size)


def build(n, times):
    """times: [(scene frame, second)]"""
    s = s0; fast = g("fast", 0); place(getattr(s, 'end', True)) if not fast else ground(); print("place", round(time.time() - T0, 1), flush=True); sky(s.sun, getattr(s, "sunsize", .075)); spores(getattr(s, "motes", (0, 0))); cols = []; frames = [f for f, _ in times]
    for who, a in (("eclipse", s.duelist), ("moonjelly", s.tide)):
        if a is None: continue
        rh, parts, held = R.hero(who, *(getattr(s, "glow", {}).get(who, (1.8, 1.8) if who == "eclipse" else (1.0, 1.4)))); HW = [(f, a.world(t)) for f, t in times]; rh.key(HW)
        for k, (o, j) in held.items():
            o.rotation_mode = "QUATERNION"; last = None
            for f, W in HW: l, q, _ = R.hold(o, W[j]).decompose(); q = -q if last and q.dot(last) < 0 else q; last = q; o.location, o.rotation_quaternion = l, q; o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_quaternion", frame=f)
        if who == "moonjelly": o = held["staff"][0]; l = light("POINT", "staff glow", (0, 0, 0), None, getattr(s, "staff", 14), (.25, .62, 1.0), .12); l.parent = o; l.location = (0, .82, 0)
        else: l = light("POINT", "wand glow", (0, 0, 0), None, getattr(s, "wand", 2.5), (1, .55, .2), .06); l.parent = held["wand"][0]; l.location = (0, .27, 0)
        if g("cloak", 0 if g("fast", 0) else 1): S.body(rh, R.clip("h_idle")["B"]); S.cloak(rh, math.floor(frames[0]), math.ceil(frames[-1]) + 1, who); S.cloak(rh, math.floor(frames[0]), math.ceil(frames[-1]) + 1, who, "skirt")
    for i, (b, size) in enumerate(s.beasts):
        rv, ms = R.vukah(); rv.key([(f, size_of(b.world(t), size)) for f, t in times])
        for o in ms: o["beast"] = i
    if g("cloak", 0 if g("fast", 0) else 1): w = getattr(s, "wind", (.4, 1, .1)); e = bpy.data.objects.new("wind", None); sc.collection.objects.link(e); bpy.context.view_layer.objects.active = e; e.select_set(True); bpy.ops.object.forcefield_toggle(); e.field.type = "WIND"; e.field.strength = getattr(s, "gust", 260); e.field.noise = 1.0; e.field.flow = 0; e.location = (0, 0, 1); e.rotation_euler = Vector(w).to_track_quat("Z", "Y").to_euler()
    if g("fog", 0 if g("fast", 0) else 1): fog(g("dens", getattr(s, "dens", .045)))
    s.lights(); col = bpy.data.collections.get("heroes")
    if col: [col.objects.link(o) for o in bpy.data.objects if o.type == "MESH" and o.name.split("_")[0] in ("eclipse", "moonjelly")]
    return s


def size_of(W, k):
    """a creature k times as big, about its own spot on the ground"""
    if k == 1: return W
    O = W[0][:3, 3].copy(); O[1] = 0; M = np.eye(4) * k; M[3, 3] = 1; M[:3, 3] = O * (1 - k); return np.array([M @ w for w in W])


def info(s, t):
    """where the players' chests, hands, blade and heads are, for setting the camera"""
    for who, a in (("duelist", s.duelist), ("tide", s.tide)):
        if a: W = a.world(t); print(who, "chest", [round(v, 2) for v in W3(W[13][:3, 3])], "tip", [round(v, 2) for v in W3((W[94] @ np.array([0, .9, 0, 1]))[:3])], "mid", [round(v, 2) for v in W3((W[94] @ np.array([0, .5, 0, 1]))[:3])])
    for o in [o for o in bpy.data.objects if o.type == "ARMATURE" and "beast" in str([c.get("beast") is not None and "beast" for c in o.children])]:
        P = {b.name: o.matrix_world @ b.head for b in o.pose.bones}; top = max(P.items(), key=lambda q: q[1].z); far = max(P.items(), key=lambda q: q[1].y); print("beast top", top[0], [round(v, 2) for v in top[1]], "foremost", far[0], [round(v, 2) for v in far[1]], "chest", [round(v, 2) for n, p in P.items() if n[1:4] == "012" for v in p])


if __name__ == "__main__":
    n = g("shot", 1); s0 = SHOTS[n](); film = "film" in K; still = g("t", s0.still); f0 = 100; sc.render.fps = FPS; lead = g("lead", 1.6); u1 = s0.length if film else still; fr = lambda u: f0 + u * FPS        # u and t= : seconds of the film
    m = int((u1 + lead + .2) * 60) + 1; times = [(fr(-lead + i / 60), s0.clock(-lead + i / 60)) for i in range(m)]; sc.frame_start = math.floor(fr(-lead)); sc.frame_end = math.ceil(fr(u1 + .1)); s = build(n, times); print("built", round(time.time() - T0, 1), flush=True)
    c = new("cam", bpy.data.cameras.new("cam")); sc.camera = c; c.data.clip_end = 400; S.finish(g("eng", "E")); sc.render.motion_blur_shutter = g("shutter", getattr(s, "shutter", .3)); sc.eevee.volumetric_end = 75; sc.eevee.volumetric_samples = 128; c.data.dof.use_dof = True; c.data.dof.aperture_fstop = g("stop", getattr(s, "stop", 2.8)); c.rotation_mode = "QUATERNION"; last = None
    for k in range(-2, int(s.length * FPS) + 3):            # the camera's path, for its blur too
        a, f, l, foc = s.view(k / FPS); a = Vector(eval(K["at"])) if "at" in K else a; f = Vector(eval(K["from"])) if "from" in K else f; q = (a - f).to_track_quat("-Z", "Y"); q = -q if last and q.dot(last) < 0 else q; last = q; c.location, c.rotation_quaternion = f, q; c.data.lens = g("lens", float(l)); c.data.dof.focus_distance = (Vector(foc) - f).length; [c.keyframe_insert(p, frame=f0 + k) for p in ("location", "rotation_quaternion")]; [c.data.keyframe_insert(p, frame=f0 + k) for p in ("lens", "dof.focus_distance")]
    sc.render.motion_blur_position = "START"            # the blur looks forward only, so a cut inside a shot stays clean
    for act in (c.animation_data.action, c.data.animation_data.action):
        for fc in act.layers[0].strips[0].channelbags[0].fcurves:
            for p in fc.keyframe_points: p.interpolation = "CONSTANT" if round(p.co[0]) - f0 + 1 in getattr(s, "cuts", ()) else "LINEAR"
    for t in np.linspace(0, s.length, 7):            # nothing big between the lens and the players
        a, f, l, foc = s.cam(t); f, foc = Vector(f), Vector(foc); d = foc - f
        for o in [o for o in bpy.data.objects if o.name.startswith("p_") or o.name.startswith("tuft")]:
            k = max(o.dimensions); q = o.location - f; v = max(0, min(.8, q.dot(d) / d.length_squared)); near = (q - d * v).length
            if (k > .22 and near < .55 + k * .55) or (q.length < .7): bpy.data.objects.remove(o)
    made = []; drift = next((x for m_ in bpy.data.materials if m_.name.startswith("fog") for x in m_.node_tree.nodes if x.type == "MAPPING"), None); busy = 0
    def picture(u, path, step=True):
        global busy
        t = s.clock(u); f = fr(u); sc.frame_set(int(f), subframe=f - int(f)); s.u = u; s.eye = sc.camera.matrix_world.translation.copy()
        for o in made: bpy.data.objects.remove(o)
        old = set(bpy.data.objects); s.fx(t); made[:] = [o for o in bpy.data.objects if o not in old]
        for o, p, a, v in S.MOTES: o.location = p + Vector((math.sin(a + u * 1.3) * v, math.cos(a + u) * v, v * u * .7))
        if drift: drift.inputs["Location"].default_value = (u * .10, u * .06, -u * .05)
        sc.render.filepath = path; q = time.time(); bpy.ops.render.render(write_still=True); q = time.time() - q; busy += q; info(s, t) if g("info", 0) else 0; print("PICTURE", n, round(u, 2), round(t, 2), round(q, 1), "s", flush=True)
        if busy > 45: time.sleep(g("rest", 0)); busy = 0            # never a minute of the graphics card in one go
    if g("diag", 0):            # how fast the cloths' vertices move (m/s): jitter shows as a high middle value
        prev = {}
        for f in range(sc.frame_start, sc.frame_end):
            sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); line = []
            for o in [o for o in bpy.data.objects if o.name.endswith("_cloak") or o.name.endswith("_skirt")]:
                e = o.evaluated_get(dg); P = np.empty(len(e.data.vertices) * 3); e.data.vertices.foreach_get("co", P); P = P.reshape(-1, 3); q = prev.get(o.name); prev[o.name] = P
                if q is not None: v = np.linalg.norm(P - q, axis=1) * FPS; line.append("%s %.2f %.2f %.2f" % (o.name[:12], np.median(v), np.percentile(v, 95), v.max()))
            if f % 6 == 0: print(f, line, flush=True)
        sys.exit()
    for f in range(sc.frame_start, sc.frame_end + 1): sc.frame_set(f)            # the cloth runs right to the end first: the blur looks half a frame ahead
    if film:
        import json; from bpy_extras.object_utils import world_to_camera_view as WC; sd = Vector(s.sun).normalized(); disc = {}; os.makedirs(S.OUT, exist_ok=True)
        for k in range(int(round(s.length * FPS))):            # where the black sun stands in each picture (parts of its size, from the top left): finish.py takes the haze off it
            sc.frame_set(f0 + k); M_ = sc.camera.matrix_world; o = M_.translation; p = WC(sc, sc.camera, o + sd * 300); e = WC(sc, sc.camera, o + (sd + sd.cross(Vector((0, 0, 1))).normalized() * math.tan(getattr(s, "sunsize", .075))) * 300); disc[k] = (p.x, 1 - p.y, math.hypot(e.x - p.x, (e.y - p.y) * sc.render.resolution_y / sc.render.resolution_x), p.z)
        json.dump(disc, open(os.path.join(S.OUT, "%d_disc.json" % n), "w"))
        a, b, e = (list(map(int, K["film"].split("-"))) + [1])[:3]
        for k in range(0, min(b, int(round(s.length * FPS)) - 1) + 1):
            p = os.path.join(S.OUT, "%d_%03d.png" % (n, k))
            if k < a or (k - a) % e or os.path.exists(p): continue
            picture(k / FPS, p)
    elif "round" in K:            # the still from all round: azimuth, distance, height round a point
        p = Vector(eval(K["round"]))
        for u in map(float, K["ts"].split(",")):
            for z in map(float, K["az"].split(",")): c.animation_data_clear(); c.location = p + Vector((math.sin(math.radians(z)) * g("dist", 3.8), -math.cos(math.radians(z)) * g("dist", 3.8), g("up", -.7))); c.rotation_quaternion = (p - c.location).to_track_quat("-Z", "Y"); picture(u, S.OUT.replace(".png", "_%02d_%03d.png" % (int(u * 30), z + 180)))
    else: picture(still, S.OUT)
