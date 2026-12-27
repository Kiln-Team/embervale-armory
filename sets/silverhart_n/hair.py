"""The picture of the fur: locks of single hairs, drawn hair over hair, with a see-through outline, and a field of short dense undercoat.
Array rows run upwards (row 0 = the tip, v = 0). 1024 x 1024: 8 locks above, 4 locks, 2 thin wisps and the undercoat below."""
import numpy as np
from numba import njit
from scipy import ndimage as nd


@njit(cache=True)
def draw(H, C, A, NX, x, w, h0, col, tone, L0, L1):
    """one hair: x[r], w[r] centre and half width in pixels for the rows L0..L1; the higher one covers"""
    for r in range(L0, L1):
        for c in range(max(int(x[r] - w[r]), 0), min(int(x[r] + w[r]) + 2, H.shape[1])):
            t = (c - x[r]) / max(w[r], .6)
            if abs(t) > 1: continue
            h = h0[r] + .5 * np.sqrt(1 - t * t)
            if h > H[r, c]:
                H[r, c] = h; A[r, c] = 1; NX[r, c] = t
                for k in range(3): C[r, c, k] = col[r, k] * tone * (1 - .30 * t * t)


def ramp(t, cols): t = np.clip(t, 0, 1) * (len(cols) - 1); i = np.minimum(t.astype(int), len(cols) - 2); return cols[i] + (cols[i + 1] - cols[i]) * (t - i)[:, None]


def lock(w, h, cols, seed, hairs=70, thick=2.3, tips=3, wave=.05, short=.45, margin=.07, ss=2, dark=.12, spread=1.0):
    """one lock: hairs from a wide root that draw together into a few points of unequal length -> colour (linear), alpha, normal x, height"""
    q = np.random.default_rng(seed); W, HH = w * ss, h * ss; H = np.full((HH, W), -1e9); C = np.zeros((HH, W, 3)); A = np.zeros((HH, W)); NX = np.zeros((HH, W)); r = np.arange(HH); v = r / (HH - 1); k = 1 - v      # k: 0 at the root, 1 at the tip
    tx = np.sort(q.uniform(-.62, .62, tips)) * spread; te = q.uniform(.80, .985, tips); te[q.integers(tips)] = .985; ph = q.uniform(0, 6.3, tips); cx = W / 2; R = W * (.5 - margin); order = np.sort(q.random(hairs))
    for i in range(hairs):
        lay = order[i]; x0 = q.uniform(-1, 1); j = int(np.argmin(np.abs(tx - x0 * .75) + .25 * q.random(tips))); end = te[j] * (1 - short * (1 - lay * .6) * q.random() ** 1.6); s = np.clip(k / end, 0, 1); pull = s ** 1.7 * (.86 + .10 * q.random()); swing = wave * np.sin(k * 5.2 + ph[j]) * k + .025 * np.sin(k * 11 + q.uniform(0, 6.3)) * k
        x = cx + R * (x0 * (1 - pull) + tx[j] * pull * .95 + q.normal() * .10 * s ** 1.2 + swing); wd = ss * thick * q.uniform(.75, 1.35) * np.interp(s, [0, .3, .8, .97, 1], [.9, 1, .72, .30, .12])
        L0 = int((1 - end) * (HH - 1)); tone = (.52 + .50 * lay) * q.uniform(.86, 1.14); cc = cols[q.integers(len(cols))]
        if q.random() < dark: tone *= .62
        draw(H, C, A, NX, x, wd, lay * 9 + 1.5 * np.sin(np.pi * np.clip(k, 0, 1)), ramp(s * .82 + .18 * k + q.normal() * .05, cc) ** 2.2, tone, L0, HH - int(HH * .07 * q.random() ** 1.5))
    H = np.where(A > 0, H, np.nan); return down(C, A, NX, H, ss)


def solid(w, h, cols, seed, hairs=110, thick=2.3, tips=1, ss=2, dark=.10):
    """one lock without any see-through part: hairs side by side over the whole width, dark at the root, light at the tip; the shape is cut by the mesh (tips = into how many points it splits: a dark line between them)"""
    q = np.random.default_rng(seed); W, HH = w * ss, h * ss; H = np.full((HH, W), -1e9); C = np.zeros((HH, W, 3)); A = np.zeros((HH, W)); NX = np.zeros((HH, W)); r = np.arange(HH); k = 1 - r / (HH - 1); order = np.sort(q.random(hairs)); n0 = 26
    for i in range(hairs + n0):
        base = i < n0; lay = 0. if base else order[i - n0]; x0 = (i + .5) / n0 * 2.2 - 1.1 if base else q.uniform(-1.05, 1.05); end = 1. if base else 1 - .55 * q.random() ** 2.2; s = np.clip(k / end, 0, 1); x = W / 2 + W / 2 * (x0 + .045 * np.sin(k * 4 + q.uniform(0, 6.3)) * k + .02 * np.sin(k * 11 + q.uniform(0, 6.3)) + q.normal() * .06 * s)
        wd = ss * (W / ss / n0 * .75 if base else thick * q.uniform(.75, 1.4)) * (1 if base else np.interp(s, [0, .3, .85, 1], [.9, 1, .8, .25])); tone = (.50 + .50 * lay) * q.uniform(.86, 1.14) * (1.10 if base else 1); cc = cols[q.integers(len(cols))]
        if q.random() < dark: tone *= .62
        draw(H, C, A, NX, x, np.broadcast_to(wd, HH).astype(float), lay * 9 + 0 * k - (4 if base else 0), ramp(.86 * k + .10 + q.normal() * .05, cc) ** 2.2, tone, 0 if base else int((1 - end) * (HH - 1)), HH)
    i = nd.distance_transform_edt(A < .5, return_distances=False, return_indices=True); s_ = tuple(i); C, NX, H = C[s_], NX[s_], H[s_]; x = (np.arange(W) + .5) / W * tips; e = np.abs(x - np.round(x)) / tips * W / ss; e = np.minimum(e, 99)     # pixels from the nearest edge of a point
    edge = np.exp(-(e / 7.) ** 2)[None] * np.clip((k - .15) / .45, 0, 1)[:, None]; root = np.interp(k, [0, .25, .6], [.62, .85, 1])[:, None]; C = C * (root * (1 - .42 * edge))[..., None]
    return down(C, np.ones_like(A), NX, H, ss)


def down(C, A, NX, H, ss):
    f = lambda a: a.reshape(a.shape[0] // ss, ss, a.shape[1] // ss, ss, *a.shape[2:]).mean((1, 3)); a = f(A); m = np.maximum(a, 1e-3); c = f(C * A[..., None]) / m[..., None]; n = f(NX * A) / m; h = f(np.where(A > 0, np.nan_to_num(H), 0)) / m; return c, a, n, h


def bleed(c, a, n, h):
    """colour carried out under the see-through part, so that nothing dark creeps in"""
    i = nd.distance_transform_edt(a < .35, return_distances=False, return_indices=True); s = tuple(i); return c[s], a, np.where(a < .05, 0, n[s]), h[s]


def under(w, h, cols, seed):
    """short dense fur, the same up and down and left and right"""
    q = np.random.default_rng(seed); ss = 2; W, HH = w * ss, h * ss; H = np.full((HH * 3, W * 3), -1e9); C = np.zeros((HH * 3, W * 3, 3)); A = np.zeros((HH * 3, W * 3)); NX = np.zeros((HH * 3, W * 3)); N = 1500; L = int(HH * .30)
    cl = q.uniform(0, 1, (26, 2)) * [W, HH]
    for i in range(N):
        x0, y0 = q.uniform(0, W), q.uniform(0, HH); d = np.abs(cl - [x0, y0]); d = np.minimum(d, [W, HH] - d); j = np.argmin((d ** 2).sum(1)); dx = (cl[j, 0] - x0 + W / 2) % W - W / 2; ln = int(L * q.uniform(.7, 1.2)); s = np.linspace(1, 0, ln); tone = q.uniform(.45, 1.0); cc = cols[q.integers(len(cols))]; col = ramp(.12 + .70 * s, cc) ** 2.2
        for ox in (0, W, 2 * W):
            for oy in (0, HH, 2 * HH):
                a, b = int(y0 + oy), int(y0 + oy) + ln
                if b >= 3 * HH: continue
                x = np.zeros(3 * HH); w_ = np.zeros(3 * HH); h0 = np.zeros(3 * HH); c3 = np.zeros((3 * HH, 3)); x[a:b] = x0 + ox + dx * .45 * s ** 1.6 + 5 * np.sin(s * 4 + i) * s; w_[a:b] = ss * 2.2 * np.interp(s, [0, .5, 1], [1, .9, .2]); h0[a:b] = 6 * s + 3 * q.random(); c3[a:b] = col; draw(H, C, A, NX, x, w_, h0, c3, tone, a, b)
    s = np.s_[HH:2 * HH, W:2 * W]; C, A, NX, H = C[s], A[s], NX[s], H[s]; i = nd.distance_transform_edt(A < .5, return_distances=False, return_indices=True); t = tuple(i); return down(C[t] * np.where(A > .5, 1, .5)[..., None], np.ones_like(A), NX[t], H[t], ss)


def picture(pal, seed=1, thick=2.3, wave=.05, tips=3):
    """pal: a list of colour ramps root -> tip (sRGB 0..255), the first ones for most locks. -> colour linear, alpha, normal, rough; UV boxes (u0, v0, u1, v1) in 0..1 of the picture"""
    P = [np.array(p, float) / 255 for p in pal]; S = 1024; C, A, N, HT = np.zeros((S, S, 3)), np.zeros((S, S)), np.zeros((S, S)), np.zeros((S, S)); box = {"lock": [], "wisp": []}
    def put(x, y, w, h, r): s = np.s_[y:y + h, x:x + w]; C[s], A[s], N[s], HT[s] = r
    for i in range(12):         # 0-5 split into two points, 6-8 into three, 9-11 one
        x, y = (i % 8) * 128, 512 if i < 8 else 0; mix = [P[i % len(P)], P[i % len(P)], P[(i + 1) % len(P)]]; put(x, y, 128, 512, solid(128, 512, mix, seed * 100 + i, 110, thick, 2 if i < 6 else 3 if i < 9 else 1)); box["lock"].append(((x + 3) / S, (y + 2) / S, (x + 125) / S, (y + 509) / S))
    for i in range(4): x = 512 + i * 64; put(x, 0, 64, 512, solid(64, 512, [P[i % len(P)]], seed * 100 + 40 + i, 55, thick, 1)); box["wisp"].append(((x + 3) / S, 2 / S, (x + 61) / S, 509 / S))
    put(768, 0, 256, 512, under(256, 512, P, seed + 7)); box["under"] = (770 / S, 2 / S, 1022 / S, 510 / S)
    gy, gx = np.gradient(nd.gaussian_filter(HT, 1.2)); a = nd.gaussian_filter(A, .5); nx, ny = np.clip(N * .62 - gx * .10, -.85, .85), np.clip(-gy * .12, -.5, .5); nz = np.sqrt(np.maximum(1 - nx ** 2 - ny ** 2, .15)); n = np.stack([nx, ny, nz], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    return C, A, n, np.clip(.74 + .10 * (1 - nd.gaussian_filter(C.mean(-1), 3)), 0, 1), box


if __name__ == "__main__":
    import sys; sys.path.insert(0, "."); from PIL import Image; import pals
    C, A, n, r, b = picture(**pals.PAL[sys.argv[1]]); g = np.array([.10, .20, .16]); im = np.clip(C * A[..., None] + g * (1 - A[..., None]), 0, 1) ** (1 / 2.2); Image.fromarray((im[::-1] * 255).astype(np.uint8)).save("hair_%s.png" % sys.argv[1]); print("under mean", C[2:510, 770:].mean((0, 1)) ** (1 / 2.2) * 255, "lock", C[A > .5].mean(0) ** (1 / 2.2) * 255)
