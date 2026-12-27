"""Blender: the Glacierheart Bulwark's gauntlets: a heavy steel plate over the back of the hand, burst open along its middle by a ridge of ice that grows towards the elbow; a bar with a stud of ice over each knuckle, thick keeled finger plates."""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "lapis_g"))
from platekit import *  # noqa
SEAM = B[0]; q_ = np.random.default_rng(4)
begin(ME, os.path.join(ME, "..", "glacierheart_fur", "glb", "hands_rigged.glb"), top=.12, less=.55)
ME_[0] = ME; twin("M1"); shape(lambda c: rolls(c)); forms(); sewn(SEAM, 1.45); HAND = at_hand(-.02, -.05)
under(M1, rimplace=S1)
f = lame_h(.034, .002, .0010, .0012, x0=.004, x1=-.004); slab("wrist", f, .0022, M1, 11, 5, .0010, seed=1, weight="skin"); rim(f, "front", .0014, S1, .0014, 13, "skin")
f = lame_h(.012, -.022, .0034, .0014, x0=.001, x1=-.001); slab("wrist", f, .0022, M1, 11, 5, .0010, seed=2, weight="skin"); rim(f, "front", .0014, S1, .0014, 13, "skin")
# the great plate in two halves, bent up along the crack
V_ = [0, .14, .30, .44, .58, .74, .88, 1]; JAG = [.0005, .0030, -.0020, .0034, -.0012, .0032, -.0026, .0]; T0, T1 = -.008, -.0930
crack = lambda v: -.0085 - .0100 * v + float(np.interp(v, V_, JAG)); gap = lambda v: .0012 + .0052 * math.sin(math.pi * min(v * 1.02, 1)) ** .7
def half_(sg):
    def fn(u, v): k = line_k(u * .5 if sg < 0 else .5 + .5 * u); t = T0 + (T1 + k * .7 - T0) * v; c = crack(v) + sg * gap(v); a, b = (hand_x(t, -1), c) if sg < 0 else (c, hand_x(t, 1)); w = u if sg < 0 else 1 - u; return hb(a + (b - a) * u, t, .0052 + .0042 * w ** 4 * math.sin(math.pi * min(v + .1, 1)) - .0020 * (1 - w) ** 6)
    return fn
for sg in (-1, 1): f = half_(sg); slab("great plate", f, .0036, M1, 8, 15, .0034, seed=3 + sg, weight=HAND, vs=np.unique(np.r_[np.linspace(0, 1, 9), V_]), amount=.24, deep=.0015); rim(f, "right" if sg > 0 else "left", .0021, S1, .0022, 13, HAND); rim(f, "back", .0021, S1, .0022, 9, HAND)
# the ice in it
for i, v in enumerate(np.linspace(.07, .95, 9)):                      # blades, one behind the other, the greatest in the middle
    t = T0 + (T1 + .002 - T0) * v; big = math.sin(math.pi * (.16 + .74 * v)); p, n = hb(crack(v) + q_.normal() * .0010, t, .0015); d = n * (.85 - .25 * v) + T_ * .95 + X_ * q_.normal() * .16; crystal("ice", p, d, (.0190 + .0200 * big) * (1 if i % 2 else .80), .0050 + .0026 * big, M2, 6, .40, .72, up=X_, seed=i, weight=HAND, root=.8, lean=.05)
for i in range(14): v = q_.uniform(.08, .94); sg = 1 if i % 2 else -1; t = T0 + (T1 + .003 - T0) * v; p, n = hb(crack(v) + sg * gap(v) * .6, t, .0030); crystal("ice", p, n * .75 + X_ * sg * q_.uniform(.45, .85) + T_ * q_.uniform(.1, .7), q_.uniform(.0105, .0165), q_.uniform(.0024, .0034), M2, 5, .4, .8, up=T_, seed=40 + i, weight=HAND, lean=.05)
# the knuckle bar
def step(x): u = (x + 1) / 2; k = int(np.clip(np.searchsorted((.255, .505, .745), u), 0, 3)); a, b = (0, .255, .505, .745, 1)[k:k + 2]; q = abs((u - a) / (b - a) * 2 - 1); return -.0055 * (1 - max(q - .35, 0) / .65)
US = np.unique(np.concatenate([a + (b - a) * np.array([0, .17, .33, .67, .83, 1]) for a, b in ((0, .255), (.255, .505), (.505, .745), (.745, 1))]))
f = lame_h(-.0850, -.1080, .0062, .0006, front=step, skew=1.0, droop=.0022); slab("knuckle bar", f, .0036, M1, 0, 6, .0016, seed=7, weight=HAND, us=US, amount=.24, deep=.0010); rim(f, "all", .0020, S1, .0026, 29, HAND)
for i in range(4):                                                   # a low spur of ice over each knuckle, pointing back
    k = knuck(i)[0]; p, n = hb(k[0], k[1] + .0045, .0070)
    for j, (x, y, l, r) in enumerate(((0, -.4, .0190, .0050), (-.8, .5, .0120, .0032), (.8, .3, .0130, .0034))): crystal("ice", p + (X_ * x + T_ * y) * .0042, n * .62 + T_ * .85 + X_ * x * .35, l, r, M2, 6, .40, .72, up=X_, seed=80 + 4 * i + j, weight=HAND, lean=.05)
# the fingers
def rime(i, k, f, w):
    if k == 0 and i < 4: p, n = f(.5, .42); crystal("ice", p + n * .0015, n * .50 + unit(f(.5, .1)[0] - f(.5, .8)[0]) * .9, .0135, .0036, M2, 5, .4, .7, up=n, seed=120 + i, weight=w)
fingers(M1, S1, .0012, thick=.0024, crown=.0008, keel=.0010, front=[POINT(.0035), POINT(.0030), BOW(.0030)], rise=.0014, fn=rime)
end()
