"""armhole_sheet.py <out.jpg> <name=before.glb=after.glb=picture.png ...>: chests with the bow drawn, before and after, both arms: seen from where the hole was largest before. Red as in armhole_check.py; then the finished picture on the model.
Prints cm2 before and after (after: the worst of all views, not only of this one)"""
import sys
import numpy as np, armhole_look as al, armhole_check as ac, armour, raster as r, figure as f
from PIL import Image, ImageDraw, ImageFont
def pic(png): return np.asarray(Image.open(png).convert("RGB"))
def main(out, rows):
    M = ac.posed(); R = []; ft = ImageFont.truetype("segoeui.ttf", 20)
    for row in rows:
        name, b, a, p = row.split("="); lb, la = ac.look(b, False, True), ac.look(a, False, True); im = pic(p); cells = []; line = name
        for (sd, mb, ib, d, at), (_, ma, _, _, _) in zip(lb, la):
            for q, red in ((b, True), (a, True), (b, False), (a, False)):
                V, U, T, W = ac.worn(q); Q = f.bend(V, W, M); k = r.shot([(Q, T, "#8a8f98", 0.)], d, at, .42, 420, 420, cull=True).convert("RGB") if red else al.view(V, U, T, Q, im, al.second(q), d, at, .42, 420)
                if red: h = ac.red_at(Q, T, d, at); z = np.asarray(k).copy(); z[h] = z[h] * .3 + np.array((255, 40, 40)) * .7; k = Image.fromarray(z.astype(np.uint8))
                cells.append(k)
            line += "   %s arm %.1f -> %.1f cm2" % (sd, mb, ma)
        print(line, flush=True); R.append((line, cells))
    s = Image.new("RGB", (8 * 300, 330 * len(R)), (24, 26, 30)); d_ = ImageDraw.Draw(s)
    for i, (line, cells) in enumerate(R): d_.text((6, i * 330 + 2), line + "      each arm: before, after, before and after with the picture", font=ft, fill=(240, 236, 226)); [s.paste(c.resize((298, 298), Image.LANCZOS), (j * 300, i * 330 + 30)) for j, c in enumerate(cells)]
    s.save(out, quality=88)
if __name__ == "__main__": main(sys.argv[1], sys.argv[2:])
