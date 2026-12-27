"""ring.py film <folder> [--zones 1,2] [--size 1920x1080] [--takes 2]     every set's own piece of its zone's one camera line, whole takes only; a take that is there is kept
ring.py join <folder> <out.mp4> [--zones 1] [--at 11]                 joined: the armour changes on the beat, names, zone titles, the music from second <at> of the cut
ring.py gif <folder> [--zones 1,2] [--wide 405]                         one GIF a zone: the camera stands still, the armour changes
ring.py light <folder> <Set> <place> <hour,hour,..>                  one quick half circle for each hour, as a sheet"""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); import gear_paths  # noqa: E402
import argparse, os, subprocess, sys, time
from PIL import Image, ImageDraw
import montage as M
BETA = (gear_paths.WORK + "/beta"); EACH, LEAD, WIPE = 4.0, .25, 8 / 60
# zone: place, hour, weather, turn, dist, height, the sets in their order
PITCH = {2: (-5, 24), 3: (11, 25), 5: (10, 10), 6: (-3, 12), 7: (5, 5)}      # degrees at the front and at the back: above the high grass of the steppe, above the snow, into the clear water but under a leaf; the others from a little below
Z = {1: ("woodgard", 9.5, "none", (150, -150), (5.2, 4.9), (1.04, 1.04), "Flameguard Harvest Greenwood NoonLion Sporecap Wolfskin"),
     2: ("glennwood", 17, "none", (140, -140), (5.2, 4.9), (1.04, 1.04), "CopperWarden Fenstalker MothOracle Amberback Tuskreaver"),
     3: ("vukah_outpost", 10, "none", (140, -140), (5, 5), (1.02, 1.08), "SteppeWarden Dunewalker Bonepicker Stonecoil Sunlily"),
     4: ("far_away_fray", 18.5, "none", (140, -140), (5.3, 4.7), (1.04, 1.04), "OasisWarden Dunesting Emberforged Stargazer Sunscale"),
     5: ("hermit_ledge", 10, "none", (140, -140), (4.8, 5.3), (1.06, 1.06), "Snowdrift Silverhart Glacierheart Cantor Nightglass"),
     6: ("orville", 15, "none", (140, -140), (5.2, 4.8), (1.04, 1.04), "Lilypad Glasswing Tidesinger Lanternjaw Regent"),
     7: ("howling_peak", 18, "none", (120, -120), (5.1, 4.7), (1.04, 1.1), "Springjaw Kintsugi Eclipse Stormcrown")}


def length(f): return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout or 0)


def hold(weapon):
    import studio
    if weapon == "-": studio.say("hold none 3", True)
    else: studio.bridge("console", text="/hold Weapon_%s 3 4" % (("Flameguard_" if weapon == "MorningStar" else "Set_") + weapon))


def where(place):
    """a real place of the game (tools/studio/scenes) by its name as [x, y, z], x_y_z itself, or a built set's name as it is"""
    import studio
    s = studio.scenes(); return s[place]["at"] if place in s else [float(v) for v in place.split("_")] if place[0].isdigit() else place


def half(i):
    """the camera's turn for the i-th set of a place: half a circle each, back to front, then front to back, so the orbit never stops and every set shows its face"""
    a = 0 if i % 2 else 180; k = 180 * LEAD / EACH
    return a + k, a - 180 - k


def film(a):
    import films, showcase
    rows = {s: (wear, w) for _, s, wear, w in films.sets()}; os.makedirs(a.folder, exist_ok=True)
    for z in map(int, a.zones.split(",")):
        place, hour, weather, turn, dist, height, names = Z[z]; names = names.split(); T = EACH * len(names)
        d = {"outside": True, "size": a.size, "fps": a.fps, "places": {place: where(place)}, "shots": []}
        for i, s in enumerate(names):
            line = lambda v: [round(v[0] + (v[1] - v[0]) * t / T, 4) for t in (EACH * i - LEAD, EACH * (i + 1) + LEAD)]
            f, b = PITCH.get(z, (-5, -5))
            q = {"name": "z%d_%d_%s" % (z, i, s), "place": place, "hour": hour, "subject": "player", "wear": rows[s][0], "seconds": EACH + 2 * LEAD, "settle": 2,
                 "camera": {"turn": [round(v, 4) for v in half(i)], "pitch": [round(f + (b - f) * abs(v) / 180, 4) for v in half(i)], "dist": line(dist), "height": line(height), "fov": 26}}
            if weather != "none": q["weather"] = weather
            if length(os.path.join(a.folder, q["name"] + ".mp4")) > EACH + 2 * LEAD - .05 if os.path.exists(os.path.join(a.folder, q["name"] + ".mp4")) else False: continue
            hold(rows[s][1]); t = time.time(); print(q["name"], "%.0f %% repeated, %.0f s" % (100 * showcase.best(lambda: showcase.shoot(d, q, a.folder), a.takes), time.time() - t), flush=True)


def light(a):
    import films, showcase
    rows = {s: (wear, w) for _, s, wear, w in films.sets()}; os.makedirs(a.folder, exist_ok=True); hold(rows[a.set][1]); sheets = []
    for h in a.hours.split(","):
        q = {"name": "light_%s_%s" % (a.place, h.replace(".", "-")), "place": a.place, "hour": float(h), "subject": "player", "wear": rows[a.set][0], "seconds": 2, "settle": 1, "camera": {"turn": [a.turn, -a.turn], "pitch": [a.pitch, a.pitch], "dist": [5, 5], "height": [.98, .98], "fov": 26}}
        showcase.shoot({"size": "1280x720", "fps": 30, "places": {a.place: where(a.place)}, "shots": []}, q, a.folder); f = os.path.join(a.folder, q["name"]); M.ff("-i", f + ".mp4", "-vf", "fps=2.5,scale=512:-1,tile=5x1", "-frames:v", 1, f + "_sheet.png"); sheets.append(f + "_sheet.png")
    im = [Image.open(s).convert("RGB") for s in sheets]; o = Image.new("RGB", (im[0].width, sum(i.height for i in im))); y = 0
    for i, h in zip(im, a.hours.split(",")): o.paste(i, (0, y)); ImageDraw.Draw(o).text((8, y + 4), "%s, hour %s" % (a.place, h), fill="white"); y += i.height
    o.save(os.path.join(a.folder, "light_%s.jpg" % a.place), quality=88); print(o.size)


def gif(a):
    """a still camera, the armour changes: one GIF for each zone, 1.2 s a set, the set's name under it; film once, then only the GIFs are made again"""
    import films, showcase
    rows = {s: (wear, w) for _, s, wear, w in films.sets()}; os.makedirs(a.folder, exist_ok=True); S = 1.2
    for z in map(int, a.zones.split(",")):
        place, hour, weather, _, _, height, names = Z[z]; names = names.split(); fs = []
        d = {"outside": True, "size": a.size, "fps": a.fps, "places": {place: where(place)}, "shots": []}
        for i, s in enumerate(names):
            q = {"name": "g%d_%d_%s" % (z, i, s), "place": place, "hour": hour, "subject": "player", "wear": rows[s][0], "seconds": S + .2, "settle": 2,
                 "camera": {"turn": [25, 25], "pitch": [PITCH.get(z, (-5, -5))[0]] * 2, "dist": [5, 5], "height": [height[0]] * 2, "fov": 26}}
            if weather != "none": q["weather"] = weather
            f = os.path.join(a.folder, q["name"] + ".mp4"); fs.append(f)
            if not os.path.exists(f): hold(rows[s][1]); showcase.shoot(d, q, a.folder)
            im = Image.new("RGBA", (810, 1080), (0, 0, 0, 0)); g = ImageDraw.Draw(im); n = M.NAMES[s].split("|")[0]; w = g.textlength(n, font=M.font(64)); M.text(g, ((810 - w) / 2, 992), n, M.font(64), M.GOLD); im.save(f[:-4] + ".png")
        n = len(fs); c = "".join("[%d:v]trim=0.1:%g,setpts=PTS-STARTPTS,crop=ih*3/4:ih,scale=810:1080,fps=15[c%d];[c%d][%d:v]overlay=0:0[o%d];" % (i, S + .1, i, i, n + i, i) for i in range(n))
        c += "".join("[o%d]" % i for i in range(n)) + "concat=n=%d:v=1,scale=%d:-2:flags=lanczos,split[p][q];[p]palettegen=max_colors=160:stats_mode=diff[r];[q][r]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle" % (n, a.wide)
        out = os.path.join(a.folder, "zone%d.gif" % z); M.ff(*[x for f in fs for x in ("-i", f)], *[x for f in fs for x in ("-i", f[:-4] + ".png")], "-filter_complex", c, "-loop", 0, out); print(out, "%.1f MB" % (os.path.getsize(out) / 1e6))


def join(a):
    weapons = M.weapon_names(); held = {r.split()[1]: r.split()[4] for r in open(os.path.join(M.D, "..", "dresser", "portraits.txt"), encoding="utf-8") if r.strip()}; tmp = os.path.splitext(a.out)[0] + "_text"; os.makedirs(tmp, exist_ok=True)
    takes, texts, k = [], [], 0
    for z in map(int, a.zones.split(",")):
        im = Image.new("RGBA", (M.W, M.H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); M.text(d, (110, 128), M.ZONES[z][0], M.font(46), M.WHITE); M.text(d, (112, 174), M.ZONES[z][1], M.font(28, 400), M.WHITE)
        f = "%s/zone%d.png" % (tmp, z); im.save(f); texts.append((f, k * EACH + .1, k * EACH + 3.2))
        for i, s in enumerate(Z[z][6].split()):
            takes.append(os.path.join(a.folder, "z%d_%d_%s.mp4" % (z, i, s))); name, role = M.NAMES[s].split("|"); w = weapons.get(held[s], ""); im = Image.new("RGBA", (M.W, M.H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
            M.text(d, (110, M.H - 134), name, M.font(60), M.GOLD); M.text(d, (114, M.H - 90), role + ("   \u2022   " + w if w else ""), M.font(32, 400), M.WHITE); f = "%s/%s.png" % (tmp, s); im.save(f); texts.append((f, k * EACH + .1, (k + 1) * EACH)); k += 1
    n = len(takes); T = n * EACH; h = WIPE / 2; f = ""
    for i in range(n): f += "[%d:v]trim=%g:%g,setpts=PTS-STARTPTS,scale=%d:%d,fps=60,settb=1/15360[v%d];" % (i, LEAD - (h if i else 0), LEAD + EACH + (h if i < n - 1 else 0), M.W, M.H, i)
    last = "v0"
    for i in range(1, n): f += "[%s][v%d]xfade=transition=%s:duration=%g:offset=%g[x%d];" % (last, i, a.change, WIPE, i * EACH - h, i); last = "x%d" % i
    lift = "+".join("0.05*exp(-pow((t-%g)/0.05,2))" % (i * EACH) for i in range(1, n)) or "0"
    f += "[%s]eq=contrast=1.04:gamma=1.14:saturation=1.08:brightness='%s':eval=frame,vignette=PI/9[g];" % (last, lift); last = "g"
    m = n + len(texts); f += "[%d:v]split=%d%s;" % (m, max(n - 1, 1), "".join("[e%d]" % i for i in range(max(n - 1, 1))))      # embers over every change, their thickest on the beat
    for i in range(1, n): f += "[e%d]setpts=PTS-STARTPTS+%g/TB,format=gbrp[f%d];[%s]format=gbrp[h%d];[h%d][f%d]blend=all_mode=screen:eof_action=pass:repeatlast=0:enable='between(t,%g,%g)'[b%d];" % (i - 1, i * EACH - .1, i, last, i, i, i, i * EACH - .1, i * EACH + .68, i); last = "b%d" % i
    for j, (p, t0, t1) in enumerate(texts): f += "[%d:v]format=rgba,fade=in:st=%g:d=0.15:alpha=1,fade=out:st=%g:d=0.15:alpha=1[t%d];[%s][t%d]overlay=enable='between(t,%g,%g)'[o%d];" % (n + j, t0, t1 - .15, j, last, j, t0, t1, j); last = "o%d" % j
    M.ff(*sum((["-i", t] for t in takes), []), *sum((["-loop", 1, "-framerate", 60, "-t", T, "-i", p] for p, _, _ in texts), []), "-i", BETA + "/embers.mp4", "-ss", a.at, "-t", T, "-i", BETA + "/music/intothewilds_cut_2m05.mp3", "-filter_complex", f.rstrip(";"), "-map", "[%s]" % last,
         "-map", "%d:a" % (n + len(texts) + 1), "-af", "afade=in:st=0:d=0.2,afade=out:st=%g:d=1" % (T - 1), "-t", T, *M.ENC, "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", a.out); print(a.out, "%.2f s" % length(a.out))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); q = p.add_subparsers(dest="do", required=True)
    c = q.add_parser("film"); c.add_argument("folder"); c.add_argument("--zones", default="1"); c.add_argument("--size", default="1920x1080"); c.add_argument("--takes", type=int, default=2); c.add_argument("--fps", type=int, default=60)      # the game has to run at --window 1920x1080 --fps 60 (the viewer's outside.py)
    c = q.add_parser("join"); c.add_argument("folder"); c.add_argument("out"); c.add_argument("--zones", default="1"); c.add_argument("--at", type=float, default=11); c.add_argument("--change", default="wipeup")
    c = q.add_parser("light"); c.add_argument("folder"); c.add_argument("set"); c.add_argument("place"); c.add_argument("hours"); c.add_argument("--pitch", type=float, default=-5); c.add_argument("--turn", type=float, default=100)
    c = q.add_parser("gif"); c.add_argument("folder"); c.add_argument("--zones", default="1"); c.add_argument("--size", default="1920x1080"); c.add_argument("--fps", type=int, default=60); c.add_argument("--wide", type=int, default=405)
    a = p.parse_args(); {"gif": gif, "film": film, "join": join, "light": light}[a.do](a)
