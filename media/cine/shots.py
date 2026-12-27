# shots.py (run inside opening.py): each shot's length in film seconds, still, players, camera, light, magic. Metres; the heroes look along -Y.
# The players' times are the action's seconds, cam's are the film's; s.ramp turns one into the other (slow motion and holds).
WARM, COLD, JELLY = (1.0, .40, .11), (.42, .70, 1.0), (.20, .58, 1.0); lerp = lambda a, b, u: tuple(Vector(a).lerp(Vector(b), u)); none = lambda *a: None
SUN = (1, .62, .32)


def steps(*p):
    """a clip played unevenly: pairs (second since its start, clip frame), straight lines between"""
    return lambda x: float(np.interp(x, [a for a, _ in p], [b for _, b in p])) - p[0][1]


class Wide(Shot):
    """1: the village, the black sun, two against three"""
    length, still = 2.2, 1.6; sun = (.02, -1, .30); sunsize = .085; stop = 5.6; shutter = .3; staff = 9; gust = 45; wind = (1, .5, .1); dens = .040
    duelist = F(-1.55, 1.6, -4, (-9, "e_idle", 0, 60)); tide = F(1.75, 2.2, 4, (-9, "m_idle", 0, 60))
    beasts = [(F(.05, -6.8, 180, (-9, "v_idle", 0, 60), (.55, "v_shout", 0, 45, .25)), 1.2), (F(-2.6, -13.2, 175, (-2, "v_run2", 20, 26, 0, 0, 2.5)), .85), (F(2.7, -14.0, 185, (-2, "v_run2", 70, 26, 0, 0, 2.5)), .85)]
    def cam(s, t): u = t / 2.4; return lerp((0, -6, 2.5), (0, -6, 2.3), u), lerp((-.45, 9.8, 1.45), (.10, 8.3, 1.05), u), 30, (0, 1, 1.2)
    def lights(s): low_sun(s, 90000); rim((-5, -5, 5), (0, 1, 1), 300, COLD); rim((4.8, -1.5, 3.4), (-1.5, 1.6, 1), 260, WARM); rim((4.5, 6, 3.5), (0, 1.5, 1), 90, COLD, 3)
    fx = none


class Hero(Shot):
    """2: the Duelist comes on, low, from the front; the Tidesinger's light behind"""
    length, still = 2.0, 1.0; sun = (-.20, 1, .42); motes = (0, 0); shutter = .3; staff = 14; gust = 60; wind = (.4, 1, .15); V = 2.1
    duelist = F(-.25, 2.1 * 1.6, 1, (-1.6, "e_walk", 0, 60, 0, 0, 2.1)); tide = F(1.25, 1.1 + 2.1 * 1.6, 1, (-1.6, "m_walk", 30, 60, 0, 0, 2.1)); beasts = []
    def cam(s, t): y = -2.1 * t; u = t / 2; return lerp((.20, y, 1.18), (.14, y, 1.27), u), lerp((-.60, y - 3.25, .50), (-.42, y - 2.65, .58), u), 34, (-.25, y - .3, 1.5)
    def lights(s): low_sun(s, 40000, .12); key((-3.6, -5.4, 2.6), (-.2, -2.2, 1.2), 330, (1, .60, .30), 2.4); rim((4.5, 2.2, 3.8), (.3, -1.6, 1.3), 900, COLD, 3); rim((-4.2, 2.2, 3.4), (-.2, -1.6, 1.3), 900, WARM, 3); rim((3, -6, 1.8), (.4, -2, 1), 60, COLD, 2.5)
    fx = none


class Beast(Shot):
    """3: the elite, close, and it comes"""
    length, still = 1.2, .85; sun = (.42, -1, .40); motes = (0, -6); duelist = tide = None; shutter = .2; jolts = ((.80, .05),)
    beasts = [(F(0, -9.2, 180, (-9, "v_dash", 0, 0), (-.15, "v_dash", 0, 60, .1)), 1.0), (F(-3.0, -15.0, 172, (-1.6, "v_run2", 20, 34, 0, 0, 3.1)), .8), (F(2.8, -14.4, 188, (-1.6, "v_run2", 80, 34, 0, 0, 3.1)), .8)]
    def cam(s, t): u = sm((t - .2) / .7); return lerp((0, -9, 2.35), (-.2, -5.2, 1.95), u), lerp((-1.0, -1.9, 1.15), (-.85, -1.55, 1.05), t / 1.2), 30, lerp((0, -8.6, 2.4), (0, -5, 2.1), u)
    def lights(s): low_sun(s, 60000, .15, (0, -6, 1)); rim((3.6, -8.5, 4.2), (0, -5, 2), 1000, WARM); rim((-4.5, -7.5, 4), (0, -5, 2), 900, COLD); rim((-3.2, -1.4, 3.0), (0, -5.5, 2), 330, (.75, .86, 1), 1.6)
    fx = none


class Clash(Shot):
    """4: High Noon goes off in its face, then blade against bone"""
    length, still = 1.7, .94; sun = (.92, .60, .43); hit = .85; noon = .39; motes = (0, -1); stop = 3.5; shutter = .22; gust = 40; ramp = ((-99, 1), (.845, .12), (.86, .5), (.94, .9)); jolts = ((.39, .018), (.85, .06))
    duelist = F(0, 7.4, 6, (-1.6, "e_run", 0, 60, 0, 0, 3.6), (.10, "e_c3", 0, 60, .12), (.55, "e_c4", 0, 60, .03)); tide = F(2.2, 4.6, -14, (-9, "m_a2", 0, 0), (-.3, "m_a2", 0, 60))
    duelist.look = (((16, .4), (17, 1.0)), ((.45, 0), (.70, 1), (9, 1)), (1.0, 2.1, .9))
    blade = W3((duelist.world(.85)[94] @ np.array([0, .74, 0, 1]))[:3]); beasts = [(meet(F(.5, -8.0, 180, (-1.6, "v_run2", 0, 40, 0, 0, 3.5), (-.2, "v_a1", 58, 60, .2), (.88, "v_a1", 121, steps((0, 121), (.12, 118.6), (.35, 116.6), (.95, 115.4)), .05, .15)), 19, .85, blade + Vector((.10, -.30, 0))), 1.0)]
    def cam(s, t): u = t / 2.2; b = s.blade; return lerp((b.x + .15, b.y + .15, 1.45), (b.x + .15, b.y - .05, 1.38), u), lerp((b.x - 3.2, b.y - 1.75, .72), (b.x - 2.9, b.y - 1.7, .62), u), 25, (b.x, b.y + .5, 1.4)
    def lights(s):
        b = s.blade; o = (b.x, b.y - .8, 1.6); low_sun(s, 60000, .15, (b.x, b.y, .5)); key((b.x - 3.4, b.y - 1.6, 2.8), (b.x, b.y + 1.2, 1.2), 330, (1, .64, .36)); rim((b.x + 4.4, b.y + 2.6, 3.4), o, 1700, WARM); rim((b.x + 2.2, b.y - 5.2, 4.2), o, 1300, COLD); rim((b.x - 3.4, b.y - 4.2, 3.0), o, 45, (.70, .84, 1), 1.2); rim((b.x - 3.6, b.y + 3.6, 3.6), (b.x, b.y + 1, 1.3), 500, COLD)
    def fx(s, t):
        b = s.blade; arc_trail(t, s.duelist, 94, .25, .92, .09, (1, .22, .025), 3); spray(b, (.9, -.25, .15), 240, 4, t - s.hit + .012, spread=.42, speed=7.5, size=.8, life=.55)
        if 0 <= t - s.hit + .012 < .3: light("POINT", "flash", b, None, 55 * math.exp(-(t - s.hit) * 12), (1, .40, .10), .1)
        a = t - s.noon
        if a >= 0: noon(W3((s.duelist.world(s.noon + min(a, .05))[64] @ np.array([0, .27, 0, 1]))[:3]), W3(s.beasts[0][0].world(s.noon)[19][:3, 3]) + Vector((-.05, .15, .05)), a)


class Spell(Shot):
    """5: Slow Moon: she rises, the staff comes down, three bolts leave it"""
    length, still = 1.75, 1.3; sun = (-.42, 1, .50); motes = (1, 1); shutter = .25; staff = 14; gust = 40; wind = (.2, .6, 1)
    duelist = None; tide = F(.4, 1.2, 12, (-9, "m_a1", 52, 0), (-.1, "m_a1", 52, steps((0, 52), (.35, 86), (.70, 128), (1.03, 172), (2.0, 226)))); beasts = []
    def cam(s, t): u = t / 2.2; return lerp((.34, 1.1, 1.72), (.34, .95, 1.42), sm(u)), lerp((-.55, -2.95, .62), (-1.0, -2.35, .55), u), 30, (.4, .8, 1.6)
    def lights(s): low_sun(s, 40000, .15); rim((4.2, 4.6, 3.8), (.4, 1.2, 1.4), 700, COLD); rim((-3.6, 4.4, 3.2), (.4, 1.2, 1.4), 520, WARM); rim((-3, -2.8, 2.2), (.4, 1.2, 1.3), 90, (.7, .85, 1), 1.8)
    def fx(s, t):
        rings((.4, 1.2, height(.4, 1.2)), t)
        for k, (d, sd) in enumerate(((0, 1), (.15, 2), (.30, 3))):
            t0 = 0.93 + d; u = (t - t0) / .62; tip = W3((s.tide.world(t0)[94] @ np.array([0, .95, 0, 1]))[:3])
            if 0 < u < 1: bolt(lambda x, k=k: tip.lerp(Vector((-3.0 + k * 1.3, -4.6, 1.7)), x) + Vector((math.sin(x * 3.14) * (.5 - .5 * k), 0, math.sin(x * 3.14) * (.55 - .25 * k))), u, seed=sd, r=.05, length=.22, power=30)
        if 0 <= t - 0.93 < .8: light("POINT", "cast", W3((s.tide.world(t)[94] @ np.array([0, .9, 0, 1]))[:3]), None, 40 * math.exp(-(t - 0.93) * 5), JELLY, .15)


class Final(Shot):
    """6: it rears, her light stops the claw, the Duelist comes down on it, it falls"""
    length, still = 3.3, 1.2; cuts = (24, 47); sun = (1, .56, .43); hit = 1.13; motes = (0, -1); staff = 14; stop = 3.5; shutter = .16; gust = 40; ramp = ((-99, 1), (.80, .30), (.93, 1), (1.125, .12), (1.14, .6), (1.24, 1)); jolts = ((.62, .015), (1.13, .06), (2.06, .09))
    duelist = F(-.35, 2.0, 14, (-9, "e_a2", 0, 0), (0, "e_a2", 0, 60), (1.2, "e_a2", 72, steps((0, 72), (.5, 84), (1.6, 112)), .05)); tide = F(2.6, 4.6, -22, (-9, "m_a1", 205, 0), (0, "m_a1", 205, 30))
    duelist.look = (((16, .4), (17, 1.0)), ((.60, 0), (.82, .8), (1.15, .6), (1.4, 0)), (-1.4, 1.5, 3.4))
    blade = W3((duelist.world(1.13)[94] @ np.array([0, .74, 0, 1]))[:3]); beasts = [(meet(F(1.15, 1.5, 192, (-9, "v_a1", 80, 0), (.0, "v_a1", 80, steps((0, 80), (.25, 97), (.52, 113), (1.2, 115)), 0), (1.13, "v_dead", 1, steps((0, 1), (.30, 24), (.55, 80), (.98, 108), (1.4, 128)), .07, 1.0)), 19, 1.13, blade + Vector((.10, -.75, 0))), 1.0)]
    chest = W3(beasts[0][0].world(1.13)[12][:3, 3])
    def cam(s, u):
        if .795 < u < 1.56: v = (u - .8) / .77; h = W3(s.duelist.world(s.clock(u))[17][:3, 3]); return lerp((h.x + .02, h.y, h.z + .02), (h.x + .06, h.y, h.z - .03), v), lerp((-.62, -3.0, .82), (-.42, -2.85, .74), v), 42, (h.x, h.y - .1, h.z)       # the cut to his mask as he lands
        v = u / 3.3; return lerp((.40, -1.0, 1.55), (.62, -2.0, .98), sm(v * 1.1)), lerp((-2.9, -3.45, .60), (-2.45, -3.75, .60), v), 22.5, (0, -1.0, 1.3)
    def lights(s): o = (.9, -2.6, 1.6); low_sun(s, 60000, .15); key((-3.4, -3.4, 2.8), (0, -.8, 1.4), 330, (1, .64, .36)); rim((4.4, 1.6, 3.4), o, 1700, WARM); rim((3.4, -6.2, 4.2), o, 1300, COLD); rim((-2.8, -5.4, 3.0), o, 45, (.70, .84, 1), 1.2); rim((-3.8, 2.6, 3.6), (0, -.6, 1.3), 500, COLD)
    def fx(s, t):
        c = W3(s.beasts[0][0].world(.62)[12][:3, 3]) + Vector((-.25, .45, .25)); arc_trail(t, s.duelist, 94, .25, .92, .09, (1, .22, .025), 3)
        for k in range(2):
            a = Vector((2.0, 3.9, 1.6)); u = (t - .06 - .13 * k) / .56
            if 0 < u < 1: bolt(lambda x, k=k: a.lerp(c, x) + Vector((math.sin(x * 3.14) * (-.7 + 1.2 * k), 0, math.sin(x * 3.14) * (.9 - .3 * k))), u, seed=k, r=.05, length=.25, power=30)
        spray(c, (-.2, .6, .3), 150, 8, t - .61, (.10, .45, 1.0), .8, 4.5, 8); b = W3((s.duelist.world(s.hit)[94] @ np.array([0, .7, 0, 1]))[:3]); spray(b, (.5, -.5, .1), 220, 9, t - s.hit + .012, spread=.45, speed=7, size=.8, life=.55)
        if 0 <= t - .61 < .35: light("POINT", "flash", c + Vector((-.1, .3, 0)), None, 60 * math.exp(-(t - .61) * 9), JELLY, .15)
        if 0 <= t - s.hit + .012 < .3: light("POINT", "flash2", b, None, 55 * math.exp(-(t - s.hit) * 12), (1, .40, .10), .1)
        dust((.0, -1.2, 0), t - .93, s.eye, 22, .55, 1, 1.3, 1.0); dust((s.chest.x, s.chest.y, 0), t - 2.06, s.eye, 70, 1.25, 2, 2.6, 1.8)


class Title(Shot):
    """7: both before the black sun, room for the title"""
    length, still = 2.6, 1.2; sun = (0, 1, .30); sunsize = .125; stop = 4; shutter = .3; staff = 12; gust = 55; end = False; wind = (1, .2, .15); motes = (0, 2); dens = .035
    duelist = F(-1.0, .6, 14, (-9, "e_idle", 0, 60)); tide = F(1.0, .8, -16, (-9, "m_idle", 0, 60)); beasts = [(F(-3.4, -.6, 150, (-9, "v_dead", 131, 0)), 1.0)]
    def cam(s, t): u = t / 2.8; return (0, .6, 1.62), lerp((-.10, -4.9, .55), (.04, -4.25, .55), u), 32, (0, .4, 1.3)
    def lights(s): low_sun(s, 60000, .12); rim((-2.6, 4.4, 3.4), (-1, .6, 1.2), 900, WARM); rim((2.6, 4.4, 3.4), (1, .8, 1.2), 900, WARM); rim((-4, -3, 2.6), (-1, .6, 1.2), 260, (1, .72, .46)); rim((5, -2.6, 3), (1, .8, 1.2), 160, COLD)
    fx = none


SHOTS = {1: Wide, 2: Hero, 3: Beast, 4: Clash, 5: Spell, 6: Final, 7: Title}
