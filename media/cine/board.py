"""board.py <storyboard folder>: the seven stills on one sheet with shot number, seconds and name; and the title tried on the last one"""
import sys, glob; from PIL import Image, ImageDraw, ImageFont
d = sys.argv[1]; P = sorted(glob.glob(d + "/[1-7]_*.png")); f = ImageFont.truetype("georgia.ttf", 22); L = (2.4, 2.0, 1.4, 2.0, 2.2, 2.0, 2.6); N = ("The village under the black sun", "The Duelist, the Tidesinger behind", "Three Vukah come", "Four Minutes meets bone", "Slow Moon", "Her light, his blade", "Title"); t = 0
im = Image.open(P[6]).convert("RGB"); q = ImageDraw.Draw(im); b = ImageFont.truetype("georgia.ttf", 62); s = "EMBERVALE  ARMORY"; w = q.textlength(s, font=b); q.text(((960 - w) / 2 + 2, 172), s, font=b, fill=(20, 8, 4)); q.text(((960 - w) / 2, 170), s, font=b, fill=(255, 226, 178)); im.save(d + "/title_tried.jpg", quality=93); P.append(d + "/title_tried.jpg")
S = Image.new("RGB", (1920, 4 * 576), (14, 14, 18)); D = ImageDraw.Draw(S)
for i, p in enumerate(P):
    x, y = i % 2 * 960, i // 2 * 576; S.paste(Image.open(p).convert("RGB"), (x, y)); c = "%d   %.1f-%.1f s   %s" % (i + 1, t, t + L[i], N[i]) if i < 7 else "the title tried on 7"; D.text((x + 14, y + 545), c, font=f, fill=(225, 215, 200)); t += L[i] if i < 7 else 0
S.save(d + "/storyboard.jpg", quality=92); print("total", round(t, 1))
