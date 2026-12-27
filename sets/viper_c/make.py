"""Blender: Viper, the back: the snake's pale belly scutes run down the calf to the rattle at the heel"""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ME, os.path.join(ME, "..", "eclipse_t")]
from backs import *  # noqa
g = boot("viper", ME); p = S.p
calf(p.M1); B = Back()
for i in range(8):
    k, w = 3.55 + .68 * i, .27 + .021 * i; lame(B, k - .42, k + .52, lambda x: .0025 + .0065 * x, p.S2, p.S5 if i % 2 else p.S1, .0021 if i % 2 else .0017, rows=3, cols=9, u0=-w, u1=w, front=lambda u: -.26 * (1 - (u / w) ** 2), back=lambda u: -.20 * (1 - (u / w) ** 2), thick=.0035, seed=i, part="scute", rim_at=-1)
done()
