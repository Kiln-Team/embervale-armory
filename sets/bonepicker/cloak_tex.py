"""The Bonepicker's cloak: soot feathers in fifteen rows, longer and rust-tipped toward the hem; no two the same."""
import os, sys
ME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ME, "..", "kit3"))
from cloak3 import *  # noqa


def own(col, h):
    rng = np.random.default_rng(5); col, h, mask = np.zeros((Q, Q, 3)) + .02, np.zeros((Q, Q)), np.zeros((Q, Q), bool); mask[:200] = True; R = 15
    for r in range(R - 1, -1, -1):
        k = r / (R - 1); n = int(17 - 5 * k); W = Q / n; y0 = -90 + (Q * .74) * k ** .95
        for i in range(-1, n + 1):
            ln = (250 + 330 * k) * rng.uniform(.86, 1.12); cx = (i + .5 + .5 * (r % 2)) * W + rng.normal(0, 7); lean = rng.normal(0, .035); hw = W * .70; y_ = int(max(y0, 0)); y1 = int(min(y0 + ln, Q)); x0, x1 = int(max(cx - hw * 1.5, 0)), int(min(cx + hw * 1.5, Q))
            if x1 <= x0 or y1 <= y_: continue
            Y, X = np.mgrid[y_:y1, x0:x1]; t = np.clip((Y - y0) / ln, 0, 1); d = (X - cx - lean * ln * t ** 2) / hw; w = np.sin(np.pi * np.clip(.20 + .74 * t ** 1.2, 0, 1)) ** .5 * np.where(t > .86, 1 - .8 * (t - .86) / .14, 1); on = np.abs(d) < w; a = np.abs(d) / np.maximum(w, 1e-3)
            barb = .5 + .5 * np.sin((Y + np.abs(X - cx) * .9 * -1) * 2 * np.pi / 8.5); quill = np.exp(-(d / .045) ** 2); tone = rng.uniform(.7, 1.25); tip = np.clip((t - .62 - .05 * np.sin(X * .3)) / .2, 0, 1) * np.clip((k - .45) * 2.2, 0, 1); base = np.array([.055, .050, .056]) * tone; rust = np.array([.26, .115, .060]) * tone
            c = (base * (1 - tip[..., None]) + rust * tip[..., None]) * (.55 + .45 * barb)[..., None] * (1 - .55 * a ** 6)[..., None]; c = c * (1 - quill)[..., None] + np.array([.34, .28, .21]) * quill[..., None]; S_ = np.s_[y_:y1, x0:x1]
            shade_ = np.clip((np.abs(d) - w) * 14 + 1, 0, 1); sh = (~on) & (np.abs(d) < w + .12); col[S_] = np.where(sh[..., None], col[S_] * .55, col[S_]); col[S_] = np.where(on[..., None], c, col[S_]); h[S_] = np.where(on, .5 + .4 * barb + .8 * quill + .5 * (1 - a ** 2), h[S_]); mask[S_] |= on
    return col, h, mask


cloak(ME, (.05, .05, .05), (.1, .1, .1), (.3, .3, .3), lambda line, dot: None, seed=21, own=own, dirt=.2)
