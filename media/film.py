"""film.py weapons | tail | music | join <opening.mp4> <out.mp4>: the parts after the ring (see full.py) and the whole film, in $GEAR_WORK/beta/film
0:00 opening 15 s, 0:15 the ring 140 s, 2:35 weapons 15 s, 2:50 the peak 6 s, 2:56 end card 11 s. The music loses 1:31-2:27, so that its sudden stop falls on the end of the weapons."""
import os, sys
from PIL import Image, ImageDraw
import montage as M
from full import frames
B = M.BETA; O = B + "/film"; OPEN, G = 15.0, 3.0
GROUPS = [("Blades", "eclipsesword=Four Minutes,glasssword=Seven Years,khopesh=Last Rites,sawfish=Long Meal"), ("Axes and hammers", "tuskaxe=Twin Tusk,glassaxe=Last Word,anvilhammer=Last Shift,icemace=First Frost"),
          ("Staffs", "lilystaff=Noonflower,jellystaff=Slow Moon,stormstaff=Highest Point,orrery=Orrery"), ("Bows", "stormbow=Count to Three,antlerbow=Twelve Tines,wingbow=Mayfly Season,viperbow=Of Two Minds"),
          ("Shields", "wingcase=Wingcase,icewall=Something Below,mendshield=Still a Plate,furnacedoor=Furnace Door")]
GRADE = "eq=contrast=1.04:gamma=1.14:saturation=1.08,vignette=PI/9"


def page(name, *lines):
    im = Image.new("RGBA", (M.W, M.H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for xy, t, size, weight, col in lines: M.text(d, xy, t, M.font(size, weight), col, "ms")
    f = "%s/%s.png" % (O, name); im.save(f); return f


def weapons():
    M.ff("-ss", 1, "-i", B + "/last/vista.mp4", "-frames:v", 1, "-vf", "scale=1920:1080,gblur=45,eq=brightness=-0.22:saturation=0.8:contrast=0.9", O + "/back.png"); parts = []
    for g, (title, row) in enumerate(GROUPS):
        row = [x.split("=") for x in row.split(",")]; p = page("w%d" % g, ((960, 120), title, 58, 600, M.GOLD), *(((240 + 480 * i, 1000), n, 38, 600, M.WHITE) for i, (_, n) in enumerate(row)))
        wide = 432 if title == "Shields" else 540; f = "[0:v]scale=2112:1188,crop=1920:1080:x='%g+16*t':y=54,vignette=PI/5,format=gbrp[b0];" % (g * 40)
        for i in range(4): f += "[%d:v]scale=%d:-1,format=gbrap[w%d];[b%d][w%d]overlay=x=%d:y=%s:format=gbrp:eof_action=repeat[b%d];" % (i + 1, wide, i, i, i, 240 + 480 * i - wide // 2, "'%d-6*sin((t+%g)*1.6)'" % (560 - wide * .8, i * .7), i + 1)
        f += "[b4][5:v]overlay=format=gbrp,fade=in:st=0:d=0.2,fade=out:st=%g:d=0.15,format=yuv420p[o]" % (G - .15); out = "%s/w%d.mp4" % (O, g); parts.append(out)
        M.ff("-loop", 1, "-framerate", 60, "-t", G, "-i", O + "/back.png", *[x for k, _ in row for x in ("-framerate", 60, "-i", "%s/spin/%s/%%04d.png" % (B, k))], "-loop", 1, "-framerate", 60, "-t", G, "-i", p, "-filter_complex", f, "-map", "[o]", "-t", G, *M.ENC, out)
    glue(parts, O + "/weapons.mp4")


def glue(parts, out):
    open(out + ".txt", "w").write("".join("file '%s'\n" % os.path.abspath(p).replace("\\", "/") for p in parts)); M.ff("-f", "concat", "-safe", 0, "-i", out + ".txt", "-c", "copy", "-an", out); print(out, frames(out))


def tail():
    a = page("vista", ((960, 930), "35 armour sets  \u2022  more than 60 weapons", 52, 600, M.WHITE))
    M.ff("-i", B + "/last/vista.mp4", "-loop", 1, "-framerate", 60, "-t", 6, "-i", a, "-filter_complex", "[0:v]trim=0.5:6.5,setpts=PTS-STARTPTS,scale=1920:1080,fps=60,%s,fade=in:st=0:d=0.3,fade=out:st=5.7:d=0.3[v];[1:v]format=rgba,fade=in:st=0.8:d=0.5:alpha=1[t];[v][t]overlay,format=yuv420p[o]" % GRADE, "-map", "[o]", "-t", 6, *M.ENC, O + "/vista.mp4")
    t = page("end1", ((960, 170), "Embervale Armory", 112, 700, M.GOLD)); u = page("end2", ((960, 240), "Public beta on Nexus Mods", 46, 600, M.WHITE), ((960, 290), "Needs Kiln", 34, 400, M.WHITE), ((960, 1020), "Music: \u201cInto The Wilds\u201d by Scott Buckley, CC BY 4.0", 28, 400, M.WHITE))
    M.ff("-i", B + "/last/end.mp4", "-loop", 1, "-framerate", 60, "-t", 11, "-i", t, "-loop", 1, "-framerate", 60, "-t", 11, "-i", u, "-filter_complex", "[0:v]trim=0:11,setpts=PTS-STARTPTS,scale=1920:1080,fps=60,tpad=stop_mode=clone:stop_duration=1,%s,fade=in:st=0:d=0.3[v];[1:v]format=rgba,fade=in:st=0.6:d=0.5:alpha=1[a];[2:v]format=rgba,fade=in:st=1.6:d=0.5:alpha=1[b];[v][a]overlay[x];[x][b]overlay,fade=out:st=9.2:d=1.8,format=yuv420p[o]" % GRADE, "-map", "[o]", "-t", 11, *M.ENC, O + "/end.mp4"); print("tail", frames(O + "/vista.mp4"), frames(O + "/end.mp4"))


def music():
    h = .04; M.ff("-i", B + "/music/intothewilds.mp3", "-filter_complex", "[0:a]asplit[a][b];[a]atrim=0:%g,asetpts=PTS-STARTPTS[a1];[b]atrim=%g,asetpts=PTS-STARTPTS[b1];[a1][b1]acrossfade=d=%g:c1=qsin:c2=qsin,atrim=0:187,afade=out:st=184:d=3,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[o]" % (91 + h, 147 - h, 2 * h), "-map", "[o]", "-c:a", "pcm_s16le", O + "/music.wav")


def join(opening, out):
    M.ff("-i", opening, "-vf", "scale=1920:1080:flags=lanczos,fps=60,tpad=stop_mode=clone:stop_duration=1,format=yuv420p", "-t", OPEN, "-an", *M.ENC, O + "/opening.mp4"); glue([O + "/opening.mp4", B + "/ring/ring.mp4", O + "/weapons.mp4", O + "/vista.mp4", O + "/end.mp4"], O + "/silent.mp4")
    M.ff("-i", O + "/silent.mp4", "-i", O + "/music.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", out); print(out, frames(out), "pictures, %.0f MB" % (os.path.getsize(out) / 1e6))


if __name__ == "__main__": os.makedirs(O, exist_ok=True); {"weapons": weapons, "tail": tail, "music": music, "join": join}[sys.argv[1]](*sys.argv[2:])
