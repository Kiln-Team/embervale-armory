"""embers.py <out.mov>: a burst of embers on black (0.8 s, 1920x1080, 60 a second), laid over each change of armour with blend=screen: sparks rise from the ground round the wearer, gold to red, and go out."""
import subprocess, sys
import numpy as np
W, H, N, FPS = 1920, 1080, 48, 60
r = np.random.default_rng(7); K = 700
born = np.clip(r.gamma(2, .035, K), 0, .3); life = r.uniform(.3, .62, K); x0 = W / 2 + r.normal(0, 130, K); y0 = H * r.uniform(.25, .97, K); vx = (x0 - W / 2) * r.uniform(.6, 2.2, K) + r.normal(0, 90, K); vy = -r.uniform(120, 620, K)
size = r.uniform(1.6, 5.2, K); hue = r.uniform(0, 1, K); wob = r.uniform(0, 6.28, K)
p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H), "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "12", "-pix_fmt", "yuv444p", sys.argv[1]], stdin=subprocess.PIPE)
for f in range(N):
    im = np.zeros((H, W, 3), np.float32)
    for s in range(4):                                             # four moments of one picture: the streak of a moving spark
        t = (f + s / 4) / FPS; a = t - born; on = np.nonzero((a > 0) & (a < life))[0]
        for k in on:
            u = a[k] / life[k]; x = x0[k] + vx[k] * a[k] * (1 - .4 * u) + 14 * np.sin(wob[k] + 9 * a[k]); y = y0[k] + vy[k] * a[k] + 60 * a[k] ** 2; R = int(size[k] * 7) + 2; xi, yi = int(x), int(y)
            if not (R < xi < W - R and R < yi < H - R): continue
            g, h = np.mgrid[-R:R + 1, -R:R + 1]; d = (g + yi - y) ** 2 + (h + xi - x) ** 2; e = (1 - u) ** 1.3
            core = np.exp(-d / (size[k] ** 2 * .7)) * 1.0 * e; halo = np.exp(-d / (size[k] * 3.2) ** 2) * .2 * e
            im[yi - R:yi + R + 1, xi - R:xi + R + 1] += core[..., None] * np.array([1, .86 - .25 * u, .55 - .4 * u]) + halo[..., None] * np.array([1, .5 - .2 * u - .1 * hue[k], .12])
    p.stdin.write((np.clip(im, 0, 1) * 255).astype(np.uint8).tobytes())
p.stdin.close(); p.wait()
