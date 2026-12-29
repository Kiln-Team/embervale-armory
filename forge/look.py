"""The forge's materials: node trees fed by each point's own numbers (loc, wp, rnd). use(material name) builds one;
channel(m, "colour"|"mrc"|"glow"|"shaded") chooses what the surface gives, for baking or for looking."""
import bpy

SOFT = "SMOOTHSTEP"


class E:
    """A value in the node tree, with arithmetic."""
    def __init__(s, t, o): s.t, s.o = t, o
    def _m(s, op, *v):
        n = s.t.nodes.new("ShaderNodeMath"); n.operation = op
        for i, x in enumerate((s, *v)):
            if isinstance(x, E): s.t.links.new(x.o, n.inputs[i])
            else: n.inputs[i].default_value = x
        return E(s.t, n.outputs[0])
    def __add__(s, v): return s._m("ADD", v)
    def __sub__(s, v): return s._m("SUBTRACT", v)
    def __mul__(s, v): return s._m("MULTIPLY", v)
    def __truediv__(s, v): return s._m("DIVIDE", v)
    __radd__, __rmul__ = __add__, __mul__
    def __rsub__(s, v): return (s * -1.) + v
    def __pow__(s, v): return s._m("POWER", v)
    def abs(s): return s._m("ABSOLUTE")
    def sin(s): return s._m("SINE")
    def clip(s): return s._m("MAXIMUM", 0.)._m("MINIMUM", 1.)
    def max(s, v): return s._m("MAXIMUM", v)
    def step(s, a, b):
        """0 at a, 1 at b, smooth between (a may be the larger)."""
        x = ((s - a) * (1. / (b - a))).clip(); return x * x * (3. - 2. * x)


class Tree:
    def __init__(s, m):
        m.use_nodes = True; s.t = m.node_tree; s.t.nodes.clear(); s.P = s.attr("loc"); s.W = s.attr("wp"); s.R = s.attr("rnd"); g = s.n("ShaderNodeNewGeometry"); s.point = E(s.t, g.outputs["Pointiness"]); s.N = g.outputs["Normal"]
        s.r = s.xyz(s.R); s.w = s.xyz(s.W); s.p = s.xyz(s.P); s.nz = s.xyz(s.N)[2]
        a = s.vec("SCALE", s.R, scale=37.); s.Q = s.vec("ADD", s.P, a)                                     # every part its own piece of the pattern
        s.edge, s.pit = s.point.step(.505, .56), s.point.step(.495, .43)
    def n(s, k): return s.t.nodes.new(k)
    def attr(s, name): n = s.n("ShaderNodeAttribute"); n.attribute_name = name; return n.outputs["Vector"]
    def xyz(s, o): n = s.n("ShaderNodeSeparateXYZ"); s.t.links.new(o, n.inputs[0]); return [E(s.t, x) for x in n.outputs]
    def vec(s, op, a, b=None, scale=None):
        n = s.n("ShaderNodeVectorMath"); n.operation = op; s.t.links.new(a, n.inputs[0])
        if isinstance(b, tuple): n.inputs[1].default_value = b
        elif b is not None: s.t.links.new(b, n.inputs[1])
        if scale is not None: n.inputs["Scale"].default_value = scale
        return n.outputs[0]
    def noise(s, scale, detail=4, rough=.55, stretch=(1, 1, 1), warp=0., at=None):
        n = s.n("ShaderNodeTexNoise"); s.t.links.new(s.vec("MULTIPLY", at or s.Q, tuple(map(float, stretch))), n.inputs["Vector"]); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = detail; n.inputs["Roughness"].default_value = rough; n.inputs["Distortion"].default_value = warp; return E(s.t, next(o for o in n.outputs if o.type == "VALUE"))
    def cells(s, scale, kind="F1", stretch=(1, 1, 1)):
        n = s.n("ShaderNodeTexVoronoi"); n.feature = kind; s.t.links.new(s.vec("MULTIPLY", s.Q, tuple(map(float, stretch))), n.inputs["Vector"]); n.inputs["Scale"].default_value = scale; return E(s.t, n.outputs["Distance"])
    def far(s, c, k=(1, 1, 1)):
        """Distance in the finished forge from the place c, its axes stretched by k."""
        n = s.n("ShaderNodeVectorMath"); n.operation = "LENGTH"; s.t.links.new(s.vec("MULTIPLY", s.vec("SUBTRACT", s.W, tuple(c)), tuple(map(float, k))), n.inputs[0]); return E(s.t, n.outputs["Value"])
    def mix(s, f, a, b):
        n = s.n("ShaderNodeMix"); n.data_type = "RGBA"; i = [x for x in n.inputs if x.type == "RGBA"]; fac = next(x for x in n.inputs if x.type == "VALUE")
        if isinstance(f, E): s.t.links.new(f.o, fac)
        else: fac.default_value = f
        for x, v in zip(i, (a, b)):
            if isinstance(v, tuple): x.default_value = (*v, 1)
            else: s.t.links.new(v, x)
        return next(o for o in n.outputs if o.type == "RGBA")
    def gain(s, c, f):
        n = s.n("ShaderNodeVectorMath"); n.operation = "SCALE"; s.t.links.new(c, n.inputs[0]); s.t.links.new(f.o, n.inputs["Scale"]); return n.outputs[0]
    def ramp(s, f, stops):
        n = s.n("ShaderNodeValToRGB"); e = n.color_ramp.elements
        while len(e) < len(stops): e.new(.5)
        for x, (p, c) in zip(e, stops): x.position = p; x.color = (*c, 1)
        s.t.links.new(f.o, n.inputs[0]); return n.outputs[0]
    def done(s, colour, rough, metal, height=None, depth=.001, glow=None):
        """height 0-1 over `depth` metres; glow: a colour, already as strong as the game shall show it."""
        def val(v):
            if isinstance(v, E): return v.clip().o
            n = s.n("ShaderNodeValue"); n.outputs[0].default_value = v; return n.outputs[0]
        L = s.t.links; b = s.n("ShaderNodeBsdfPrincipled"); b.name = "surface"; i = b.inputs; r, m = val(rough), val(metal)
        if isinstance(colour, tuple): n = s.n("ShaderNodeRGB"); n.outputs[0].default_value = (*colour, 1); colour = n.outputs[0]
        L.new(colour, i["Base Color"]); L.new(r, i["Roughness"]); L.new(m, i["Metallic"])
        if height is not None: n = s.n("ShaderNodeBump"); n.inputs["Strength"].default_value = 1; n.inputs["Distance"].default_value = depth; L.new(height.o, n.inputs["Height"]); L.new(n.outputs[0], i["Normal"])
        if glow is not None: L.new(glow, i["Emission Color"]); i["Emission Strength"].default_value = 1
        e = {}
        for k in ("colour", "mrc", "glow"): e[k] = s.n("ShaderNodeEmission"); e[k].name = k
        L.new(colour, e["colour"].inputs[0]); c = s.n("ShaderNodeCombineColor"); L.new(m, c.inputs[0]); L.new(r, c.inputs[1]); L.new((1. - s.pit * .75).o, c.inputs[2]); L.new(c.outputs[0], e["mrc"].inputs[0])
        if glow is not None: L.new(glow, e["glow"].inputs[0])
        else: e["glow"].inputs[0].default_value = (0, 0, 0, 1)
        s.n("ShaderNodeOutputMaterial").name = "out"; L.new(b.outputs[0], s.t.nodes["out"].inputs[0])


def channel(m, k): m.node_tree.links.new(m.node_tree.nodes["surface" if k == "shaded" else k].outputs[0], m.node_tree.nodes["out"].inputs[0])


FIRE = (-.34, .185, .83)                                                 # the middle of the coals


def soot(T):
    """Where smoke and heat have blackened the forge: the back wall, the table round the pot, over the ash mouth."""
    n = T.noise(5, 5, .6, at=T.W); up = T.far((-.34, .30, 1.10), (1., .9, .75)).step(.66, .18); mouth = T.far((-.34, -.24, .42), (1., 1., 1.)).step(.34, .10) * T.w[2].step(.26, .48)
    return ((up * T.w[2].step(.60, .80)).max(mouth) * (.45 + n * 1.1)).clip()


def stone(T):
    a, b, c = T.noise(6, 6, .62), T.noise(38, 6, .65), T.noise(190, 3, .6); pits = T.cells(48).step(.0, .32); vein = (T.noise(7, 4, .6, warp=1.2) - .5).abs().step(.030, .0) * .26
    base = T.mix(a.step(.30, .70), (.150, .135, .116), (.262, .240, .205)); base = T.mix(T.r[0].step(.25, .95) * .55, base, (.200, .206, .205)); base = T.mix(T.r[1].step(.6, 1.) * .55, base, (.235, .185, .130)); base = T.gain(base, .72 + b * .50 + (c - .5) * .45)
    base = T.mix(vein, base, (.33, .31, .27)); base = T.mix(T.edge * (.30 + b * .5), base, (.37, .345, .30)); base = T.mix(T.pit * .75, base, (.055, .047, .038)); low = T.w[2].step(.26, .0) * (a + b * .6).step(.55, 1.0); base = T.mix(low * .60, base, (.062, .070, .030)); k = soot(T); base = T.mix(k * .90, base, (.014, .012, .011))
    T.done(base, .80 + (b - .5) * .25 - k * .06, 0., b * .55 + a * .5 + c * .12 + pits * .30, .0050)


def mortar(T): b = T.noise(60, 5, .7); T.done(T.mix(soot(T) * .85, T.mix(b.step(.3, .7), (.070, .060, .048), (.145, .127, .102)), (.012, .010, .009)), .93, 0., b, .005)


def ash(T):
    b = T.noise(45, 6, .7); a = T.noise(9, 4); base = T.mix(b.step(.35, .68), (.055, .050, .046), (.285, .270, .250)); base = T.mix(a.step(.5, .7) * .6, base, (.022, .019, .017)); heat = T.far((-.34, -.02, .13), (1., 1., 1.)).step(.22, .05) * (T.noise(55, 4, .7) - .02).step(.50, .66)
    T.done(base, .95, 0., b, .006, glow=T.gain(T.ramp(heat, ((0, (0, 0, 0)), (.5, (.45, .05, .004)), (1, (1., .30, .04)))), heat * 1.6))


def coal(T):
    b, c = T.noise(26, 5, .65), T.noise(95, 4, .7); crack = T.cells(34, "DISTANCE_TO_EDGE").step(.10, .0)
    pot = T.far(FIRE, (2.3, 3.0, 1.2)).step(1.0, .22); mouth = T.far((-.34, -.03, .15), (1.0, .9, 1.2)).step(.21, .04) * T.w[2].step(.5, .4) * .85; hot = pot.max(mouth)
    under = 1. - T.nz * .85; g = (hot * (under * .62 + crack * .45 + (b - .5) * 1.5 + T.pit * .35 + T.r[1] * .75 - .46)).clip()
    top = T.nz.step(.05, .7) * c.step(.40, .60) * hot; base = T.mix(b.step(.35, .7), (.010, .0095, .010), (.030, .029, .030)); base = T.mix(T.edge * .5, base, (.075, .073, .073)); base = T.mix(top * .80, base, (.25, .235, .22)); base = T.mix(g.step(.45, .9), base, (.16, .03, .006))
    T.done(base, .50 + top * .4 + (c - .5) * .3, 0., b * .8 + c * .3 - crack * .5, .003, glow=T.gain(T.ramp(g * (1. - top * .75), ((0, (0, 0, 0)), (.30, (.16, .008, .001)), (.58, (.75, .080, .006)), (.85, (1., .20, .018)), (1, (1., .36, .06)))), .30 + g * 2.6))


def iron(T):
    a, b, c = T.noise(9, 5, .6), T.noise(45, 5, .65), T.noise(230, 2); dents = T.cells(26, "SMOOTH_F1"); rust = (a * .7 + b * .5).step(.66, .84) * .7
    base = T.mix(b.step(.3, .7), (.030, .029, .030), (.066, .063, .062)); base = T.mix(rust, base, (.105, .044, .018)); wear = (T.edge * (b * 1.5 - .25)).clip(); base = T.mix(wear, base, (.20, .19, .18)); base = T.mix(T.pit * .8, base, (.012, .010, .009)); hot = T.far(FIRE, (2.4, 3.1, 2.)).step(1.2, .8); base = T.mix(hot * .5, base, (.018, .016, .016))
    T.done(base, .52 + (b - .5) * .45 + rust * .25 - wear * .16, .85 - rust * .55, dents * .8 + b * .16 + c * .03, .0022)


def soot_black(T): b = T.noise(20, 5, .7); T.done(T.mix(b, (.006, .0055, .005), (.024, .021, .019)), .95, 0., b, .003)


def copper(T):
    a, b, c = T.noise(8, 5, .6), T.noise(42, 5, .65), T.noise(260, 2); dents = T.cells(34, "SMOOTH_F1"); dull = (a * .8 + b * .45).step(.50, .86); base = T.mix(a.step(.3, .7), (.60, .255, .100), (.74, .355, .155)); base = T.mix(dull * .80, base, (.215, .085, .036)); green = (T.noise(17, 5, .7) * .8 + T.pit * .35).step(.60, .78) * .42; base = T.mix(green, base, (.085, .165, .120))
    wear = (T.edge * (.4 + b * .8)).clip(); base = T.mix(wear * .8, base, (.90, .53, .27)); base = T.mix(T.pit * .85, base, (.045, .019, .010)); base = T.mix(T.far((-.34, .1, 1.05), (1, 1, 1)).step(.62, .25) * .55, base, (.030, .018, .013))
    T.done(base, .30 + dull * .24 + (b - .5) * .20 + green * .3, 1. - green * .8 - T.pit * .3, dents * .8 + b * .12 + c * .03, .0016)


def steel(T):
    a, b = T.noise(9, 5, .6), T.noise(55, 5, .65); lines = T.noise(14, 4, .7, (1, 22, 22)); face = T.nz.step(.75, .97); marks = T.cells(60).step(.12, .0) * face; base = T.mix(b.step(.3, .7), (.075, .073, .072), (.135, .131, .127)); base = T.mix(face * .85, base, (.46, .45, .435)); base = T.mix((a * .7 + b * .4).step(.62, .82) * .45 * (1. - face * .7), base, (.120, .062, .032)); base = T.mix((T.edge * (.4 + b)).clip(), base, (.60, .59, .57)); base = T.mix(T.pit * .7, base, (.030, .027, .024))
    T.done(base, .50 - face * .20 + (lines - .5) * .22 + (b - .5) * .2, .95, b * .4 + lines * .12 - marks * .5, .0014)


def wood(T, bark=False):
    s = (1, 1, .07); f1, f2, a = T.noise(38, 5, .65, s, .6), T.noise(170, 3, .6, (1, 1, .035)), T.noise(5, 4, .6); split = (T.noise(24, 3, .5, (1, 1, .045)) - .5).abs().step(.020, .0); knot = 0.
    base = T.mix(f1.step(.32, .70), (.056, .029, .014), (.158, .088, .042)); base = T.mix(a.step(.45, .75) * .45, base, (.118, .088, .062)); base = T.gain(base, .72 + f2 * .60 + (T.r[2] - .5) * .25)
    if bark:                                                             # the cut top of the stump: rings, scale and scorched spots
        r = (T.p[0] * T.p[0] + T.p[1] * T.p[1]) ** .5; ring = ((r * 520. + a * 9.).sin() * .5 + .5); top = T.nz.step(.6, .9); burn = T.noise(22, 4, .6).step(.60, .70); base = T.mix(top, base, T.mix(burn * .8, T.mix(ring, (.115, .066, .034), (.235, .150, .083)), (.016, .011, .009))); f1 = f1 * (1. - top) + ring * top * .35; split = split * (1. - top)
    base = T.mix((T.edge * (.3 + f1 * .8)).clip(), base, (.275, .180, .102)); base = T.mix((split * (.85 if bark else .5)).max(T.pit * .8), base, (.014, .008, .005)); base = T.mix(T.w[2].step(.12, .0) * .45, base, (.040, .030, .020))
    T.done(base, .74 + (f1 - .5) * .22, 0., f1 * .75 + f2 * .25 - split * .9, .0030 if bark else .0020)


def hide(T, dark, light, worn, stripe=False):
    a, b = T.noise(8, 5, .6), T.noise(60, 4, .6); grain = T.cells(230, "DISTANCE_TO_EDGE").step(.0, .16); crease = (T.noise(16, 5, .65, warp=.8) - .5).abs().step(.022, .0); base = T.mix((a * .7 + b * .3).step(.32, .68), dark, light); base = T.mix((T.edge * .75).max(b.step(.60, .74) * .30), base, worn); base = T.mix((T.pit * .75).max(crease * .35), base, tuple(x * .25 for x in dark))
    T.done(base, .60 + (b - .5) * .28 + a * .08, 0., grain * .35 + b * .5 - crease * .5, .0011)


def paint(T): b = T.noise(70, 5, .7); a = T.noise(14, 4); gone = (b * .8 + a * .4).step(.66, .76); T.done(T.mix(gone * .85, T.mix(a, (.52, .255, .075), (.68, .385, .135)), (.105, .020, .013)), .55 + gone * .15, 0., b * .4 - gone * .5, .0008)


def rope(T):
    n = T.n("ShaderNodeMath"); n.operation = "ARCTAN2"; T.t.links.new(T.p[1].o, n.inputs[0]); T.t.links.new(T.p[0].o, n.inputs[1]); w = ((E(T.t, n.outputs[0]) * 3. + T.p[2] * 420.).sin() * .5 + .5) ** .6; b = T.noise(160, 3); T.done(T.gain(T.mix(w, (.070, .046, .022), (.345, .250, .140)), .7 + b * .6), .90, 0., w + b * .2, .0030)


def blade(T):
    b = T.noise(40, 5, .65); z = T.p[2] + (b - .5) * .10; heat = z.step(-.13, .17); scale = T.noise(85, 4, .7).step(.52, .64) * (1. - heat * .55); base = T.mix(heat, (.075, .070, .068), (.22, .055, .018)); g = (heat * (1. - scale * .45)).clip()
    T.done(base, .55 + scale * .25, .7 - heat * .4, scale * .5 + b * .4, .0012, glow=T.gain(T.ramp(g, ((0, (0, 0, 0)), (.22, (.05, .003, .0)), (.5, (.55, .055, .005)), (.8, (1., .22, .022)), (1, (1., .42, .085)))), .25 + g * 2.6))


LOOK = dict(STONE=stone, MORTAR=mortar, ASH=ash, COAL=coal, IRON=iron, SOOT=soot_black, COPPER=copper, STEEL=steel, WOOD=wood, BARK=lambda T: wood(T, True), LEATHER=lambda T: hide(T, (.070, .024, .011), (.150, .058, .026), (.260, .125, .062)), RED=lambda T: hide(T, (.070, .0085, .0065), (.150, .020, .014), (.235, .058, .036)), PAINT=paint, THREAD=lambda T: T.done((.42, .30, .15), .8, 0.), ROPE=rope, HOT=blade,
            WATER=lambda T: T.done((.010, .014, .015), .06, 0., T.noise(9, 3), .004))


def use():
    for m in bpy.data.materials:
        if m.name in LOOK: LOOK[m.name](Tree(m))
