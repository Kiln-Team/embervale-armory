"""weapon_sheets.py list | sheets <out> | new <list.json> <out.jpg> <title>: every weapon of the mod on three full HD sheets, by kind, with name and level. list writes the render list for fine/weapon_spin.py (stills in $GEAR_WORK/beta/stills)"""
import json, os, re, sys
from PIL import Image, ImageDraw
import montage as M
S = os.path.join(M.D, "..", "sets"); J = json.load(open(S + "/fine/icons.json")); C = open(S + "/sets_v1/sets_v1_content.lua", encoding="utf-8").read(); ST = M.BETA + "/stills"
FL = {"Falchion": "falchion", "Sickle": "sickle", "MorningStar": "morning_star", "Scythe": "scythe", "WarPick": "war_pick", "Bow": "bow", "Flail": "flail"}
KIND = [("Blades", "falchion sickle claw sword khopesh kukri knife fang cleaver stinger sawfish gaff glaive scythe hatchet_"), ("Axes, hammers and shields", "axe greataxe hatchet pick war_pick mace morning_star hammer flail shield"), ("Bows, staffs and wands", "bow staff wand")]


def weapons():
    """(key, folder, piece, name, level): the plain weapons once each, pairs and Kindled ones left out"""
    out, seen = [("fl_shield", "flameguard_w2", "shield", "Warden's Roundshield", 8)], set()
    for m in re.finditer(r'debug = "Weapon_(Set|Flameguard)_(\w+)", name = "([^"]+)"([^\n]*)', C):
        kind, k, name, rest = m.groups()
        if name in seen: continue
        ic = re.search(r'icon = "set_(\w+)"', rest); lv = re.search(r"level = (\d+)", rest)
        if kind == "Flameguard": out.append(("fl_" + FL[k], "flameguard_w2", FL[k], name, 8))
        elif ic and ic.group(1) in J:
            i = ic.group(1); d, p, _ = J[i]
            if d is None: _, d, _, p = p.split("/")
            out.append((i, d, p, name, int(lv.group(1)) if lv else 8))
        else: continue
        seen.add(name)
    return out


def sheets(out):
    os.makedirs(out, exist_ok=True); left = weapons(); rows = [[], [], []]
    for w in left: rows[2 if w[2] in ("bow", "staff", "wand") else 1 if w[2] in ("axe", "greataxe", "hatchet", "pick", "war_pick", "mace", "morning_star", "hammer", "flail", "shield") else 0].append(w)
    back = Image.open(M.BETA + "/film/back.png").convert("RGBA").resize((1920, 1080)).point(lambda v: int(v * .8)); back.putalpha(255)
    for n, (ws, (title, _)) in enumerate(zip(rows, KIND)):
        ws.sort(key=lambda w: (w[2] == "shield", w[4])); im = back.copy(); d = ImageDraw.Draw(im); M.text(d, (960, 66), title, M.font(48), M.GOLD, "ms"); r = 3 if len(ws) > 20 else 2; c = -(-len(ws) // r); cw, ch = 1900 // c, 990 // r; size = next(s for s in range(23, 8, -1) if max(d.textlength(w[3], font=M.font(s)) for w in ws) <= cw - 12)
        for i, (k, _, piece, name, lv) in enumerate(ws):
            in_row = min(c, len(ws) - i // c * c); x = 960 + int((i % c - (in_row - 1) / 2) * cw); y = 82 + i // c * ch; p = Image.open("%s/%s/0001.png" % (ST, k)).convert("RGBA"); p = p.crop(p.getbbox()); q = min((cw - 24) / p.width, (ch - 62) / p.height); p = p.resize((int(p.width * q), int(p.height * q)), Image.LANCZOS)
            im.alpha_composite(p, (x - p.width // 2, y + (ch - 62 - p.height) // 2 + 4))
            M.text(d, (x, y + ch - 32), name, M.font(size), M.WHITE, "ms"); M.text(d, (x, y + ch - 11), "Level %d" % lv, M.font(16, 400), M.GOLD, "ms")
        f = "%s/weapons_%d.jpg" % (out, n + 1); im.convert("RGB").save(f, quality=93); print(f, len(ws), "weapons, %d KB" % (os.path.getsize(f) // 1024))


def new(lst, f, title):
    """one sheet of the weapons in a render list, two rows; long ones turned a little so they fill their place"""
    ws = json.load(open(lst)); im = Image.open(M.BETA + "/film/back.png").convert("RGBA").resize((1920, 1080)).point(lambda v: int(v * .8)); im.putalpha(255); d = ImageDraw.Draw(im); M.text(d, (960, 74), title, M.font(52), M.GOLD, "ms")
    c = -(-len(ws) // 2); cw, ch = 1880 // c, 485
    for i, (k, _, piece, name, lv) in enumerate(ws):
        p = Image.open("%s/%s/0001.png" % (ST, k)).convert("RGBA"); p = p.crop(p.getbbox())
        if p.height > 2.2 * p.width: p = p.rotate(-24, Image.BICUBIC, expand=True); p = p.crop(p.getbbox())
        q = min((cw - 40) / p.width, (ch - 84) / p.height); p = p.resize((int(p.width * q), int(p.height * q)), Image.LANCZOS); x, y = 20 + cw // 2 + i % c * cw, 98 + i // c * ch
        im.alpha_composite(p, (x - p.width // 2, y + (ch - 74 - p.height) // 2)); M.text(d, (x, y + ch - 36), name, M.font(28), M.WHITE, "ms"); M.text(d, (x, y + ch - 10), "Level %d" % lv, M.font(18, 400), M.GOLD, "ms")
    im.convert("RGB").save(f, quality=93); print(f, len(ws))


if __name__ == "__main__":
    if sys.argv[1] == "new": new(*sys.argv[2:5])
    elif sys.argv[1] == "list": W = weapons(); json.dump(W, open(ST + ".json", "w")); print(len(W), "weapons"); [print(*w) for w in W]
    else: sheets(sys.argv[2])
