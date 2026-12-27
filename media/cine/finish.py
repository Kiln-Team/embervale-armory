"""finish.py <folder of frames 1_000.png ... with 1_disc.json ...> <out.mp4> [frame step of the folder]: haze off the black sun, the film finish, the title on shot 7, one silent film.
Finished pictures go to <folder>/done; those that are newer than their frame are kept."""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); import gear_paths  # noqa: E402
import glob, json, os, subprocess, sys; import numpy as np; from PIL import Image, ImageDraw, ImageFilter, ImageFont
D, OUT = sys.argv[1], sys.argv[2]; FPS = 30; FONT = (gear_paths.WORK + "/beta/font/Cinzel.ttf"); TITLE, T0, FADE = "EMBERVALE ARMORY", .30, .5; GOLD = np.array((255, 222, 150), np.float32) / 255; TY = .345
rng = np.random.default_rng(7); sm = lambda a: np.clip(a, 0, 1) ** 2 * (3 - 2 * np.clip(a, 0, 1))


def blur(a, r): return np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r)), np.float32) / 255


def black_sun(x, disc):
    """inside the disc, what looks like plain haze goes to near black; whatever stands or flies in front of it stays"""
    h, w = x.shape[:2]; cx, cy, r, z = disc
    if z < 0: return x
    yy, xx = np.mgrid[0:h, 0:w]; d = np.hypot(xx + .5 - cx * w, yy + .5 - cy * h) / (r * w); core = d < .93
    if core.sum() < 60: return x
    haze = np.zeros((h, 3), np.float32); rows = np.where(core.any(1))[0]; med = np.array([np.median(x[y][core[y]], 0) for y in rows]); lum = med.mean(1); ok = np.abs(lum - np.median(lum)) < .12; ok = ok if ok.sum() > 5 else lum > -1
    for c in range(3): haze[:, c] = np.polyval(np.polyfit(rows[ok], med[ok, c], 1), np.arange(h))
    e = np.abs(x - haze[:, None]).max(2); m = blur((1 - sm((e - .05) / .09)).astype(np.float32), .0008 * w) * (1 - sm((d - .955) / .05)); dark = np.array((.030, .022, .024), np.float32); return x * (1 - m[..., None] * .86) + dark * m[..., None] * .5


def finish(x):
    h, w = x.shape[:2]; br = np.clip(x - .62, 0, 1) * 1.5; k = sum(q * blur(br, r * w) for r, q in ((.004, .5), (.014, .35), (.045, .30)))
    x = 1 - (1 - x) * (1 - np.clip(k, 0, 1) * .8); l = (x @ np.array([.21, .72, .07], np.float32))[..., None]; x = x + (x - .5) * .16 * (1 - np.abs(2 * x - 1) * .3); x = l + (x - l) * 1.10
    y, z = np.mgrid[-1:1:h * 1j, -1:1:w * 1j]; return x * (1 - .30 * np.clip((y * y * .7 + z * z) / 1.7, 0, 1) ** 1.6)[..., None]


def title(x, t):
    a = float(sm((t - T0) / FADE))
    if a <= 0: return x
    h, w = x.shape[:2]; f = ImageFont.truetype(FONT, int(h * .098 * 2)); f.set_variation_by_axes([480]); gap = h * .017 * 2; wide = [f.getlength(c) for c in TITLE]; full = sum(wide) + gap * (len(TITLE) - 1); im = Image.new("L", (w * 2, h * 2)); d = ImageDraw.Draw(im); px = w - full / 2; cap = f.getbbox("E", anchor="ls"); base = h * 2 * TY - (cap[1] + cap[3]) / 2
    for c, q in zip(TITLE, wide): d.text((px, base), c, font=f, fill=255, anchor="ls"); px += q + gap
    m = np.asarray(im.resize((w, h), Image.LANCZOS), np.float32) / 255; near = blur(np.clip(blur(m, h * .03) * 9, 0, 1), h * .045); glow = blur(m, h * .009) * .45 + blur(m, h * .028) * .5
    soft = blur(x.max(2), h * .012); x = x * (1 - a * np.clip(near, 0, 1) ** .8 * (1 - np.minimum(1, .40 / np.maximum(soft, .01))))[..., None] ** np.array((.75, 1.25, 1.7), np.float32); x = 1 - (1 - x) * (1 - (glow * a * .55)[..., None] * np.array((1, .56, .20), np.float32)); return x * (1 - m[..., None] * a) + GOLD * m[..., None] * a


if __name__ == "__main__":
    os.makedirs(D + "/done", exist_ok=True); L = []
    for p in sorted(glob.glob(D + "/[1-7]_[0-9][0-9][0-9].png")):
        n, k = os.path.basename(p)[:-4].split("_"); q = "%s/done/%s_%s.png" % (D, n, k); L.append(q)
        if os.path.exists(q) and os.path.getmtime(q) > max(os.path.getmtime(p), os.path.getmtime(__file__)): continue
        x = np.asarray(Image.open(p).convert("RGB"), np.float32) / 255; j = "%s/%s_disc.json" % (D, n); x = black_sun(x, json.load(open(j))[str(int(k))]) if os.path.exists(j) else x; x = finish(x); x = title(x, int(k) / FPS) if n == "7" else x
        x = x + rng.normal(0, .009, (*x.shape[:2], 1)).astype(np.float32); Image.fromarray((np.clip(x, 0, 1) * 255).astype(np.uint8)).save(q)
    if OUT.endswith(".mp4"):
        t = D + "/done/list.txt"; open(t, "w").write("".join("file '%s'\nduration %.6f\n" % (os.path.basename(q), 1 / FPS) for q in L)); subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-r", str(FPS), "-f", "concat", "-i", t, "-an", "-c:v", "libx264", "-crf", "15", "-preset", "slow", "-threads", "3", "-pix_fmt", "yuv420p", "-r", str(FPS), "-movflags", "+faststart", OUT], check=True)
    print(len(L), "pictures", round(len(L) / FPS, 2), "s")
