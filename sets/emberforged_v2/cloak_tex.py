"""The Emberforged cloak: soot-black wool, singed below, a fire door in brass thread with flames that climb out of it."""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from cloak3 import *  # noqa


def draw(line, dot):
    cx, y0, w, h = .5, .60, .150, .150; a = np.linspace(0, np.pi, 40)
    for k, wd in ((1.0, 11), (1.14, 5)): line([(cx - w * k, y0 + .02)] + [(cx - w * k * np.cos(t), y0 - h - w * .72 * k * np.sin(t)) for t in a] + [(cx + w * k, y0 + .02), (cx - w * k, y0 + .02)], wd)
    for i in range(5): x = -w + 2 * w * (i + 1) / 6; line([(cx + x, y0 + .02), (cx + x, y0 - h - .72 * np.sqrt(w * w - x * x))], 8)
    for y in (.50, .555): line([(cx - w, y), (cx + w, y)], 7)
    for sd in (1, -1):
        for y in (.46, .57): line([(cx + sd * w * 1.02, y), (cx + sd * w * 1.36, y)], 8); dot(cx + sd * w * 1.36, y, 9)
    q = np.linspace(0, 1, 40)                                       # tongues of flame above the door
    for x0, L, s in ((0, .235, 1), (-.075, .180, -1), (.075, .180, 1), (-.145, .125, -1), (.145, .125, 1)):
        for e in (1, -1): line([(cx + x0 + s * .020 * np.sin(q_ * 5) * q_ + e * .030 * np.sin(np.pi * q_ ** .6) * (1 - q_ * .6), y0 - h - .72 * np.sqrt(max(w * w - x0 * x0, 0)) - .016 - L * q_) for q_ in q], 7 if L > .2 else 5)
    for i in range(13): c = (i + .5) / 13; [line([(c + e * .030 * (1 - x), .862 - .070 * x) for x in q], 6) for e in (1, -1)]; dot(c, .845, 5)
    for y, wd in ((.035, 9), (.055, 5), (.872, 9), (.892, 4), (.915, 8)): line([(0, y), (1, y)], wd)


cloak(ME, (.040, .034, .031), (.135, .115, .102), (.80, .46, .16), draw, (.12, .030, .014), (.40, .115, .045), seed=61, notches=((.18, .03), (.44, .02), (.70, .04), (.88, .02)), fringe=.012, dirt=.45, bold=1.8, cut=points(((.20, .03, .01), (.62, .13, .02), (.95, .42, .06), (1.0, .82, .34)), (1.0, .70, .24), 7, rows=2, fat=.86, deep=.30, side=.08, start=.60, rib=False))
