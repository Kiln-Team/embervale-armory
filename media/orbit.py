"""orbit.py <out.mp4> <Set,Set,...> [--place village] [--hour 17.5] [--size 1600x900] [--seconds 2] [--degrees 60] [--from 20] [--dist 3.4] [--height 0.95] [--pitch 3] [--fov 38]
One unbroken circle round the wearer while the armour changes: every set is filmed on its own slice of the same circle, at the same speed, and the slices are joined; a short flash of
light covers each change. Parts already filmed are kept in <out>_parts (delete one to film it again)."""
import argparse, os, subprocess, time
import films, showcase, studio  # films puts Studio on the path


def main():
    p = argparse.ArgumentParser(description=__doc__); p.add_argument("out"); p.add_argument("sets"); p.add_argument("--place", default="village"); p.add_argument("--size", default="1920x1080"); p.add_argument("--fps", type=int, default=60); p.add_argument("--takes", type=int, default=2)
    for k, v in (("hour", 18.6), ("runup", .5), ("seconds", 2), ("degrees", 60), ("from", 20), ("dist", 3.4), ("height", .95), ("pitch", 3), ("fov", 38)): p.add_argument("--" + k, type=float, default=v)
    a = p.parse_args(); a.start = getattr(a, "from"); parts = os.path.splitext(os.path.abspath(a.out))[0] + "_parts"; os.makedirs(parts, exist_ok=True)
    all_sets = {s: (wear, w) for _, s, wear, w in films.sets()}; names = a.sets.split(","); got = []
    d = {"size": a.size, "fps": a.fps, "places": {a.place: a.place}, "shots": []}
    lead = a.runup * a.degrees / a.seconds                # the camera is already on its way when a slice begins
    for i, s in enumerate(names):
        wear, weapon = all_sets[s]; q = {"name": "%02d_%s" % (i, s), "place": a.place, "hour": a.hour, "subject": "player", "wear": wear, "seconds": a.seconds + a.runup + .1, "settle": 2,
             "camera": {"turn": [a.start + i * a.degrees - lead, a.start + (i + 1) * a.degrees + .1 * a.degrees / a.seconds], "pitch": [a.pitch] * 2, "dist": [a.dist] * 2, "height": [a.height] * 2, "fov": a.fov}}
        f = os.path.join(parts, q["name"] + ".mp4"); got.append(f)
        if os.path.exists(f): continue
        if weapon == "-": studio.say("hold none 3", True)
        else: studio.bridge("console", text="/hold Weapon_%s 3 4" % (("Flameguard_" if weapon == "MorningStar" else "Set_") + weapon))
        t = time.time(); print(q["name"], "%.0f %% repeated, %.0f s" % (100 * showcase.best(lambda: showcase.shoot(d, q, parts), a.takes), time.time() - t), flush=True)
    for g in got:
        have = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", g], capture_output=True, text=True).stdout)
        if have < a.runup + a.seconds - .05: raise SystemExit("%s is only %.2f s long" % (g, have))
    n = len(got); f = "".join("[%d:v]trim=%g:%g,setpts=PTS-STARTPTS[p%d];" % (i, a.runup, a.runup + a.seconds, i) for i in range(n)) + "".join("[p%d]" % i for i in range(n)) + "concat=n=%d:v=1[v];" % n
    glow = "+".join("0.4*exp(-pow((t-%g)/0.06,2))" % (i * a.seconds) for i in range(1, n)) or "0"
    f += "[v]eq=brightness='%s':eval=frame[o]" % glow
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *sum((["-i", g] for g in got), []), "-filter_complex", f, "-map", "[o]", "-c:v", "libx264", "-crf", "17", "-threads", "6", "-pix_fmt", "yuv420p", "-movflags", "+faststart", a.out], check=True); print(a.out)


if __name__ == "__main__": main()
