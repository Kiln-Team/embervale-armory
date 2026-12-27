"""Blender: the Stonecoil gauntlets: a great ribbed ammonite sleeps on the back of the hand on layers of bronze, its mouth open to the knuckles; ribbed shell and bronze on the fingers."""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "lapis_g"))
from platekit import *  # noqa
HAND = open_(ME, "stonecoil", twins=("M1",)); under(M1, rimplace=S1); wrists(M1, S1, .0015, .0022, .0012, bow=.003)
g = lame_h(-.003, -.1085, .0030, .0014, front=scallop(.0045, 2.0), skew=1.0, droop=.0030, waist=.0040); slab("bed plate", g, .0024, M1, 0, 11, .0020, seed=3, weight=HAND, us=ku(4), amount=.26); rim(g, "all", .0017, S1, .0019, 25, HAND)
# the ammonite: one ribbed whorl that winds in, each turn against the last
TN = 3.2; ST, SD_ = 116, 8; k = np.linspace(0, 1, ST); a = k * TAU * TN - .35; R = .60 ** (k * TN); RO = .0335; W = RO * R * .205; Rm = RO * R - W; c0 = np.array([-.0165, -.0560]); rib = 1 + .09 * np.cos(np.arange(ST) * math.pi); prof = np.linspace(-1.9, 1.9, SD_); Q = []
for j in range(ST):
    e = np.array([math.sin(a[j]), math.cos(a[j])]); row = []
    for h in prof: q = c0 + e * (Rm[j] + W[j] * .98 * math.sin(h) * rib[j]); lift = max(math.cos(h), -.25) * W[j] * 1.05 * rib[j]; row.append(hb(q[0], q[1], .0056 + lift + .0022 * k[j])[0])
    Q.append(row)
Q = np.array(Q); _, n0 = hb(c0[0], c0[1]); arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q[:, SD_ // 2], axis=0), axis=1))]; UV = np.stack(np.broadcast_arrays(.10 + .8 * np.linspace(0, 1, SD_)[None], (.03 + .94 * (1 - arc / arc[-1]))[:, None]), -1); add("ammonite", Q, outw(Q, gridfaces(ST, SD_), n0), UV, M2, HAND)
j_ = np.arange(int(ST / TN), ST - 6); L = [hb(c0[0] + RO * R[j] * 1.02 * math.sin(a[j]), c0[1] + RO * R[j] * 1.02 * math.cos(a[j]), .0056 + W[j] * .62 + .0022 * k[j]) for j in j_]; tube("suture", np.array([p for p, _ in L]), .0008 * np.linspace(1, .55, len(j_)), S5, 5, HAND, n=np.array([n for _, n in L]))
m_ = Q[0]; tube("lip", m_, .0017, S1, 6, HAND, n=n0); add("mouth", np.r_[m_, [m_.mean(0) + n0 * .0005]], [[i, i + 1, SD_] for i in range(SD_ - 1)] + [[i + 1, i, SD_] for i in range(SD_ - 1)], np.full((SD_ + 1, 2), .5), S5, HAND)
p, n = hb(c0[0], c0[1], .0056 + .0040); gem(p, n, .0022, S1, None, HAND, 1., 10)
for x, t, d in ((.0145, -.026, (.42, .30)), (-.0390, -.032, (-.55, .20))): p, n = hb(x, t, .0052); e = unit(np.array([d[0], d[1], 0])); lathe("socket", [(.0044, -.002), (.0046, .0016), (.0034, .0030)], p, unit(e * .5 + n), S1, 9, HAND); tooth(p + n * .0010, unit(e * .7 + n * .75), .0230, .0040, S2, HAND, bend=-.30, n=n, sides=7, rows=7, name="horn")
ribs = lambda u, v: .0007 * math.cos(v * TAU * 3)
fingers([M2, M1, M1], S1, .0011, thick=.0018, crown=.0022, front=[BOW(.0030), BOW(.0024), BOW(.0024)], back=BOW(-.0010), rise=.0012, relief=[ribs, None, None], nu=8, nv=7)
end()
