# the Armourer's portrait: cut out of the dialogue close-up with GrabCut, small bust on nothing, as the game's portraits
import cv2, numpy as np
im = cv2.imread("port.png"); h, w = im.shape[:2]
m = np.full((h, w), cv2.GC_BGD, np.uint8)
def poly(pts, v): cv2.fillPoly(m, [np.array(pts, np.int32)], v)
poly([(355,120),(640,120),(660,470),(800,560),(880,900),(870,1079),(100,1079),(110,900),(190,600),(370,500)], cv2.GC_PR_FGD)
poly([(385,200),(480,150),(600,180),(615,330),(600,430),(560,470),(450,465),(400,360)], cv2.GC_FGD)
poly([(420,500),(590,500),(730,600),(760,800),(790,900),(690,1020),(330,1000),(190,900),(200,700),(260,620)], cv2.GC_FGD)
b, f = np.zeros((1,65)), np.zeros((1,65))
cv2.grabCut(im, m, None, b, f, 8, cv2.GC_INIT_WITH_MASK)
g = im.astype(int); m[(g[...,1] > g[...,2]*1.04) & (g[...,1] > g[...,0]*1.45) & (np.arange(h)[:,None] > 490) & (np.arange(w)[None,:] < 705)] = 0
a = np.where((m == 1) | (m == 3), 255, 0).astype(np.uint8)
n, lab, st, _ = cv2.connectedComponentsWithStats(a); a = np.where(lab == 1 + st[1:, 4].argmax(), 255, 0).astype(np.uint8)
a = cv2.morphologyEx(a, cv2.MORPH_OPEN, np.ones((9,9)))
a = cv2.GaussianBlur(cv2.erode(a, np.ones((3,3))), (5,5), 0)
im = np.clip((im / 255.0) ** .85 * [1.16, 1.0, 1.10] * 255, 0, 255).astype(np.uint8)
yy = np.arange(h)[:, None]; a = (a * np.clip((790 - yy) / 90.0, 0, 1)).astype(np.uint8)
cv2.imwrite("cut.png", np.dstack([im, a]))
from PIL import Image
c = Image.open("cut.png"); bg = Image.new("RGBA", c.size, (90,100,95,255)); bg.alpha_composite(c); bg.convert("RGB").save("cutv.png")

i = c.crop((140, 110, 840, 810)); i.save("portrait.png")
s = Image.new("RGB", (1100, 700), (90, 100, 95)); s.paste(i, (0, 0), i); k = i.resize((256, 256), Image.LANCZOS); s.paste(k, (760, 100), k); k = i.resize((96, 96), Image.LANCZOS); s.paste(k, (840, 450), k); s.save("cutv.png")
