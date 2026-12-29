"""montage.py <folder with <Set>_turn.mp4, <Set>_run.mp4> <out.mp4> [--only Set,Set] [--no-music]: one video of all sets, zone by zone.
Each set: half a turn with its name, its role and the weapon it holds, then the sprint; a title card before each zone. Music with its credit in beta/music/CREDITS.txt
(the credit has to stand in the video's description)."""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); import gear_paths  # noqa: E402
import argparse, os, re, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = os.path.dirname(os.path.abspath(__file__)); W, H, FPS = 1920, 1080, 60; BETA = (gear_paths.WORK + "/beta"); GOLD, WHITE = (236, 200, 120), (244, 240, 230)
ZONES = {1: ("The Springlands", "Level 8"), 2: ("The Revelwood", "Level 13"), 3: ("Nomad Highlands", "Level 18"), 4: ("Kindlewastes", "Level 23"), 5: ("Albaneve Summits", "Level 33"),
         6: ("Veilwater Basin", "Level 43"), 7: ("The End of the Journey", "Level 47"), 9: ("Silk and Steel", "Level 47")}
NAMES = {"Duskswallow": "Dusk Swallow|Quick and light", "Unlithour": "Lady of the Unlit Hour|Caster", "Ivoryrook": "Ivory Rook|Tank", "Flameguard": "Flameguard|Tank", "NoonLion": "Noon Lion|Tank", "Greenwood": "Greenwood Stalker|Ranger", "Sporecap": "Sporecap Seer|Caster", "Wolfskin": "Wolfskin Berserker|Close combat", "Harvest": "Harvest Warden|Work clothes",
         "Amberback": "Amberback Bulwark|Tank", "Fenstalker": "Indigo Fen Stalker|Ranger", "MothOracle": "Lantern-Moth Oracle|Caster", "Tuskreaver": "Tuskreaver|Close combat", "CopperWarden": "Copper Warden|Work clothes",
         "Stonecoil": "Stonecoil Sentinel|Tank", "Dunewalker": "Dunewalker|Ranger", "Sunlily": "Sunlily Augur|Caster", "Bonepicker": "Bonepicker|Close combat", "SteppeWarden": "Steppe Warden|Work clothes",
         "Emberforged": "Emberforged Bastion|Tank", "Sunscale": "Sunscale Viper|Ranger", "Stargazer": "Lapis Stargazer|Caster", "Dunesting": "Dunesting Reaver|Close combat", "OasisWarden": "Oasis Warden|Work clothes",
         "Glacierheart": "Glacierheart Warden|Tank", "Silverhart": "Silverhart Strider|Ranger", "Cantor": "Aurora Cantor|Caster", "Nightglass": "Nightglass Headsman|Close combat", "Snowdrift": "Snowdrift Warden|Work clothes",
         "Regent": "Drowned Regent|Tank", "Glasswing": "Glasswing Skirmisher|Ranger", "Tidesinger": "Moonjelly Tidesinger|Caster", "Lanternjaw": "Lanternjaw Reaver|Close combat", "Lilypad": "Lilypad Warden|Work clothes",
         "Eclipse": "Eclipse Duelist|Sword and spell", "Kintsugi": "Kintsugi Saint|Shield and healing", "Springjaw": "Springjaw Trapper|Blades and traps", "Stormcrown": "Stormcrown Warden|Bow and staff"}


def font(size, weight=600):
    f = ImageFont.truetype(BETA + "/font/Cinzel.ttf", size); f.set_variation_by_axes([weight]); return f


def text(d, xy, t, f, fill, anchor="ls"):
    """words with a soft dark cloud behind them, so that they can be read on snow too"""
    im = d._image; m = Image.new("L", im.size, 0); ImageDraw.Draw(m).text(xy, t, font=f, fill=255, anchor=anchor, stroke_width=max(6, f.size // 5)); dark = Image.new("RGBA", im.size, (0, 0, 0, 0))
    for r, k in ((f.size * .4, .62), (5, .5)): dark.putalpha(m.filter(ImageFilter.GaussianBlur(r)).point(lambda v, k=k: int(v * k))); im.alpha_composite(dark)
    d.text((xy[0], xy[1] + 2), t, font=f, fill=(0, 0, 0, 160), anchor=anchor); d.text(xy, t, font=f, fill=fill, anchor=anchor)


def weapon_names():
    c = open(os.path.join(D, "..", "sets", "sets_v1", "sets_v1_content.lua"), encoding="utf-8").read()
    n = dict(re.findall(r'debug = "Weapon_(?:Set|Flameguard)_(\w+)", name = "([^"]+)"', c)); return {**n, **dict(re.findall(r'"debug": "Weapon_Set_(\w+)", "name": "([^"]+)"', c))}


def ff(*a): subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *map(str, a)], check=True)


ENC = ["-c:v", "libx264", "-crf", "17", "-preset", "medium", "-threads", "6", "-pix_fmt", "yuv420p", "-r", FPS, "-video_track_timescale", 15360]


def card(path, big, small, seconds):
    im = Image.new("RGB", (W, H), (14, 13, 17)); d = ImageDraw.Draw(im); text(d, (W // 2, H // 2), big, font(104), GOLD, "ms"); text(d, (W // 2, H // 2 + 84), small, font(44, 400), WHITE, "ms")
    d.line((W // 2 - 260, H // 2 + 26, W // 2 + 260, H // 2 + 26), fill=GOLD, width=2); im.save(path + ".png")
    ff("-loop", 1, "-t", seconds, "-i", path + ".png", "-vf", "fade=in:0:st=0:d=0.35,fade=out:st=%.2f:d=0.35".replace("in:0:", "in:") % (seconds - .35), *ENC, path + ".mp4"); return path + ".mp4"


def clip(path, s, weapon, src, turn, run):
    name, role = NAMES[s].split("|"); im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    text(d, (110, H - 150), name, font(78), GOLD); text(d, (114, H - 96), role + ("   \u2022   " + weapon if weapon else ""), font(38, 400), WHITE); im.save(path + ".png")
    r = os.path.join(src, s + "_run.mp4"); has = os.path.exists(r); total = turn + (run if has else 0)
    f = "[0:v]trim=0:%g,setpts=PTS-STARTPTS,scale=%d:%d[a];" % (turn, W, H) + ("[1:v]trim=0.6:%g,setpts=PTS-STARTPTS,scale=%d:%d[b];[a][b]concat=n=2:v=1[v];" % (.6 + run, W, H) if has else "[a]null[v];")
    f += "[%d:v]format=rgba,fade=in:st=0.15:d=0.4:alpha=1,fade=out:st=%g:d=0.3:alpha=1[t];[v][t]overlay=shortest=1[o]" % (2 if has else 1, total - .35)
    ff("-i", os.path.join(src, s + "_turn.mp4"), *(["-i", r] if has else []), "-loop", 1, "-t", total, "-r", FPS, "-i", path + ".png", "-filter_complex", f, "-map", "[o]", *ENC, path + ".mp4"); return path + ".mp4"


def main():
    p = argparse.ArgumentParser(description=__doc__); p.add_argument("src"); p.add_argument("out"); p.add_argument("--only"); p.add_argument("--no-music", action="store_true"); p.add_argument("--turn", type=float, default=3.4); p.add_argument("--run", type=float, default=1.6)
    a = p.parse_args(); tmp = os.path.splitext(a.out)[0] + "_parts"; os.makedirs(tmp, exist_ok=True); W_NAMES = weapon_names(); parts = [card(tmp + "/00", "Embervale Armory", "Armour and weapons for every zone", 3)]; at = 0
    rows = [l.split() for l in open(os.path.join(D, "..", "dresser", "portraits.txt"), encoding="utf-8") if l.strip()]
    rows.sort(key=lambda r: (int(r[0]), list(NAMES).index(r[1])))
    for z, s, _, _, w in rows:
        if a.only and s not in a.only.split(","): continue
        if not os.path.exists(os.path.join(a.src, s + "_turn.mp4")): print("no film of", s); continue
        if int(z) != at: at = int(z); parts.append(card("%s/z%d" % (tmp, at), *ZONES[at], 1.8))
        if w != "-" and w not in W_NAMES: print("no name for", w)
        parts.append(clip("%s/%s" % (tmp, s), s, W_NAMES.get(w, ""), a.src, a.turn, a.run))
    parts.append(card(tmp + "/99", "Embervale Armory", "Beta on Nexus Mods   \u2022   needs Kiln", 4))
    open(tmp + "/list.txt", "w").write("".join("file '%s'\n" % os.path.abspath(q).replace("\\", "/") for q in parts))
    silent = tmp + "/silent.mp4"; ff("-f", "concat", "-safe", 0, "-i", tmp + "/list.txt", "-c", "copy", silent)
    n = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", silent], capture_output=True, text=True).stdout)
    if a.no_music: os.replace(silent, a.out)
    else: ff("-i", silent, "-i", BETA + "/music/intothewilds.mp3", "-t", n, "-af", "afade=in:st=0:d=0.5,afade=out:st=%.2f:d=4" % max(0, n - 4), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", a.out)
    print(a.out, "%.0f s" % n)


if __name__ == "__main__": main()
