"""full.py part <takes> <out folder> <zone> [change]: one zone's piece of the ring of all sets, with its neighbours' changes in it, so that the pieces fit without a seam (no sound)
full.py ring <out folder> <out.mp4>: the pieces one after the other, still without sound"""
import json, os, subprocess, sys
from PIL import Image, ImageDraw
import montage as M
from ring import Z, EACH, LEAD, WIPE, BETA
ALL = [(z, i, s) for z in sorted(Z) for i, s in enumerate(Z[z][6].split())]


def part(folder, out, zone, change="fade"):
    os.makedirs(out + "/text", exist_ok=True); mine = [k for k, x in enumerate(ALL) if x[0] == zone]; a, b = max(0, mine[0] - 1), min(len(ALL), mine[-1] + 2); seg = ALL[a:b]; n = len(seg); h = WIPE / 2; T0 = (mine[0] - a) * EACH; T = len(mine) * EACH
    weapons = M.weapon_names(); held = {r.split()[1]: r.split()[4] for r in open(os.path.join(M.D, "..", "dresser", "portraits.txt"), encoding="utf-8") if r.strip()}; texts = []
    for k, (z, i, s) in enumerate(seg):
        im = Image.new("RGBA", (M.W, M.H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); name, role = M.NAMES[s].split("|"); w = weapons.get(held[s], "")
        M.text(d, (110, M.H - 134), name, M.font(60), M.GOLD); M.text(d, (114, M.H - 90), role + ("   \u2022   " + w if w else ""), M.font(32, 400), M.WHITE); f = "%s/text/%d_%s.png" % (out, zone, s); im.save(f); texts.append((f, k * EACH + .1, (k + 1) * EACH))
        if i == 0:
            im = Image.new("RGBA", (M.W, M.H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); M.text(d, (110, 128), M.ZONES[z][0], M.font(46), M.WHITE); M.text(d, (112, 174), M.ZONES[z][1], M.font(28, 400), M.WHITE); f = "%s/text/%d_zone%d.png" % (out, zone, z); im.save(f); texts.append((f, k * EACH + .1, k * EACH + 3.2))
    f = "".join("[%d:v]trim=%g:%g,setpts=PTS-STARTPTS,scale=%d:%d,fps=60,settb=1/15360[v%d];" % (i, LEAD - (h if i else 0), LEAD + EACH + (h if i < n - 1 else 0), M.W, M.H, i) for i in range(n)); last = "v0"
    for i in range(1, n): f += "[%s][v%d]xfade=transition=%s:duration=%g:offset=%g[x%d];" % (last, i, change, WIPE, i * EACH - h, i); last = "x%d" % i
    lift = "+".join("0.05*exp(-pow((t-%g)/0.05,2))" % (i * EACH) for i in range(1, n))
    f += "[%s]eq=contrast=1.04:gamma=1.14:saturation=1.08:brightness='%s':eval=frame,vignette=PI/9,format=gbrp[g];" % (last, lift); last = "g"; m = n + len(texts)
    f += "[%d:v]split=%d%s;" % (m, n - 1, "".join("[e%d]" % i for i in range(n - 1)))
    for i in range(1, n): f += "[e%d]setpts=PTS-STARTPTS+%g/TB,format=gbrp[f%d];[%s][f%d]blend=all_mode=screen:eof_action=pass:repeatlast=0:enable='between(t,%g,%g)'[b%d];" % (i - 1, i * EACH - .1, i, last, i, i * EACH - .1, i * EACH + .68, i); last = "b%d" % i
    f += "[%s]format=yuv420p[y];" % last; last = "y"
    for j, (_, t0, t1) in enumerate(texts): f += "[%d:v]format=rgba,fade=in:st=0:d=0.15:alpha=1,fade=out:st=%g:d=0.15:alpha=1,setpts=PTS+%g/TB[t%d];[%s][t%d]overlay=eof_action=pass:enable='between(t,%g,%g)'[o%d];" % (n + j, t1 - t0 - .15, t0, j, last, j, t0, t1, j); last = "o%d" % j
    f += "[%s]trim=%g:%g,setpts=PTS-STARTPTS[out]" % (last, T0, T0 + T); enc = list(M.ENC); enc[enc.index("-crf") + 1] = "14"
    M.ff(*sum((["-i", "%s/z%d_%d_%s.mp4" % (folder, *x)] for x in seg), []), *sum((["-loop", 1, "-framerate", 60, "-t", "%g" % (t1 - t0), "-i", p] for p, t0, t1 in texts), []), "-i", BETA + "/embers.mp4", "-filter_complex", f, "-map", "[out]", "-an", *enc, "%s/part%d.mp4" % (out, zone)); print("part", zone, frames("%s/part%d.mp4" % (out, zone)), "of", round(T * 60), flush=True)


def frames(p): return int(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=nb_frames", "-of", "csv=p=0", p], capture_output=True, text=True).stdout.strip().strip(","))


def ring(out, film):
    lst = out + "/list.txt"; open(lst, "w").write("".join("file 'part%d.mp4'\n" % z for z in sorted(Z))); M.ff("-f", "concat", "-safe", 0, "-i", lst, "-c", "copy", film); print(film, frames(film), "of", round(len(ALL) * EACH * 60))


if __name__ == "__main__":
    if sys.argv[1] == "part": part(sys.argv[2], sys.argv[3], int(sys.argv[4]), *sys.argv[5:])
    else: ring(sys.argv[2], sys.argv[3])
