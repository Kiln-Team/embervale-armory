"""one_set.py <full pack> <Set> [<Set> ...] -o <new folder> [--also Weapon_Set_X ...] [--fresh <key> ...]     a small pack with only the named sets, for work on them.
  <Set>     as in dresser/portraits.txt (Regent, NoonLion, Flameguard) or as in the Armourer's menu ("Drowned Regent")
  --also    single pieces of other sets by their debug name (a shield for the picture); a name the pack does not have is left to the game
  --fresh   sets/<key> is still in work: its rows from its pack.py and its models from its finished pieces, built anew (first_build below); the full pack gives all the rest. No Blender: levels and pictures of the pieces must be there
The full pack is only read. Same mod id, GUIDs, models and pictures; mod.json's name starts with "trial: ", make_zip.py refuses that."""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); import gear_paths  # noqa: E402
import argparse, glob, json, os, re, shutil, subprocess, sys, time, uuid
import luacut
HERE = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); GEAR = os.path.dirname(HERE); E = (gear_paths.WORK + "/")
LIB = GEAR + "/content/lib/emf_content.lua"; GAME = gear_paths.GAME + "/enshrouded.kfc"; SCRIPT = "content_sets_v1_content.lua"
GUID = re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}"); read = lambda f: open(f, encoding="utf-8", newline="").read(); quoted = re.compile(r'"((?:\\.|[^"\\])*)"')
def write(f, s): open(f, "w", encoding="utf-8", newline="").write(s)
def bare(s): return re.sub(r'"(?:\\.|[^"\\\n])*"|--[^\n]*', '""', s)                          # without strings and comments: only names are left


def reduce(text, sets, models, also=()):
    """the content script with nothing but these sets -> (text, debug names of their pieces, names of the sets). Rows and statements are taken out whole (luacut.py); what is left stays as it was. models: the GUIDs of the pack's own models"""
    tree = luacut.parse(text); T = lambda n: text[n.a:n.b]; nodes = list(tree.walk()); dropped, dead = set(), set(); top = tree.kids[0].kids
    gone = lambda n: n is not None and (n in dropped or gone(n.up)); kid = lambda n, k: next((x for x in n.kids if x.kind == "field" and x.key == k), None); val = lambda n: n and quoted.search(T(n)) and quoted.search(T(n))[1]
    fields = lambda n: [x for x in n.kids if x.kind == "field"]; guids = lambda n: set(GUID.findall(T(n)))
    # what belongs to a set: the menu's table says it
    menu, = [n for n in nodes if n.kind == "stat" and T(n).startswith("local MENU = {")]; zones = fields(menu); rows = [r for z in zones for r in fields(kid(z, "sets"))]; members = {r: [f for f in fields(r) if not f.key] for r in rows}
    squash = lambda s: re.sub(r"\W", "", s).lower(); keep, titles, wanted = set(), [], []
    for s in sets:
        hit = [r for r in rows if squash(val(kid(r, "name"))) == squash(s)] or [r for r in rows if any(val(m).startswith(("Armor_Set_" + s, "Armor_" + s + "_")) for m in members[r])]
        assert len(hit) == 1, "%s: %d sets of that name. The pack has: %s" % (s, len(hit), ", ".join(val(kid(r, "name")) for r in rows)); r = hit[0]; keep |= {val(m) for m in members[r]}; titles.append(val(kid(r, "name"))); wanted.append(r)
    every = {val(m) for r in rows for m in members[r]}; also = set(also) & every; keep |= also
    # the Armourer's menu
    for z in zones:
        for r in fields(kid(z, "sets")):
            out = [m for m in members[r] if val(m) not in keep]; dropped |= {r} if len(out) == len(members[r]) else set(out)
        if all(r in dropped for r in fields(kid(z, "sets"))): dropped.add(z)
    left = [z for z in zones if z not in dropped]; swap = {}
    for z in dropped & set(zones):                                                             # a group that is gone: who asks for it gets the first one that is there
        for k in ("guid", "forge", "label"): swap[val(kid(z, k))] = val(kid(left[0], k))
    faces = [(f.a, f.b, T(f).replace(val(f), next(n for r in fields(kid(z, "sets")) if r not in dropped for n in map(val, members[r]) if n in keep))) for z in left for f in [kid(z, "face")] if val(f) not in keep]
    # rows with a debug name: weapons, pairs, armour, Kindled versions. Their own ids are in g (or in the table g points to), or in the row itself
    TABLES = {m[1]: n for n in nodes if n.kind == "stat" for m in [re.match(r"local (G|P) = \{", T(n))] if m}; keys = {("G",) + ((f.key,) if not up else (up.key, f.key)): f for up in [None] + [f for f in fields(TABLES["G"]) if f.key == "armour"] for f in fields(up or TABLES["G"])}
    keys.update({("P", f.key): f for f in fields(TABLES["P"])} if "P" in TABLES else {}); alive = set()
    for n in nodes:
        d = kid(n, "debug") if n.kind == "field" else None
        if d is None or not re.match(r"\w+$", val(d) or ""): continue
        own = [x for x in fields(n) if x.key == "g"]; ids = set()
        for x in own: m = re.search(r"= *(P)\.(\w+)", T(x)); ids |= guids(keys["P", m[2]]) if m else guids(x)
        if not own and kid(n, "of"): ids = {val(kid(n, k)) for k in ("item", "name_guid", "recipe", "desc")}
        elif not own: k = val(kid(n, "key")); ids = guids(keys.get(("G", k)) or keys["G", "armour", k])
        if val(d) in keep: alive |= ids
        else: dropped.add(n); dead |= ids
    # thrown items are written out, not in rows: the call goes, and with it all that only served it
    for n in [n for n in nodes if n.kind == "stat" and T(n).startswith("add_throwable(")]:
        name = quoted.findall(T(n))[1]; var = re.match(r"add_throwable\((\w+)", T(n))[1]; block = n.up.kids
        origin = next(x for x in reversed(block[:block.index(n)]) if re.match(r"local %s = " % var, T(x))); key = re.search(r"= P\.(\w+)", T(origin))[1]
        if name in keep: alive |= guids(keys["P", key]); continue
        dead |= guids(keys["P", key]); out = {var}
        for x in block[block.index(origin):]:
            t = bare(T(x))
            if gone(x) or x.word == "for" or re.match(r"local function", t) or not any(re.search(r"\b%s\b" % v, t) for v in out): continue
            if x is not origin and re.match(r"local (\w+) = P\.", t) and re.match(r"local (\w+) = P\.", t)[1] in out: break      # the name starts a new life
            dropped.add(x); m = re.match(r"local ([\w, ]+?) *=", t); out |= set(re.findall(r"\w+", m[1])) if m else set()
        for x in block[:block.index(n)]:                                                       # a model nobody takes any more, only asked for
            m = re.match(r"local (\w+) = P\.(\w+)", T(x))
            if m and not gone(x):
                use = [y for y in block if y is not x and not gone(y) and re.search(r"\b%s\b" % m[1], bare(T(y)))]
                if use and all(T(y).startswith("need_model(") for y in use): dropped |= {x, *use}; dead |= guids(keys["P", m[2]])
    # a glider's block says in the comment above it whose it is
    for n in top:
        m = n.word == "do" and re.search(r'debug_name = "(Tool_Glider_\w+)"', T(n))
        if m:
            who = re.findall(r"-- ---- .*?: the (.+?)'s glider, made by", text[:n.a]); assert who, m[1] + ": whose glider?"
            if who[-1] not in titles and m[1] not in also: dropped.add(n); own, = [x for x in n.kids[0].kids if T(x).startswith("local F = {")]; dead |= guids(own)
            else: keep.add(m[1]); alive |= guids(n)                                              # the heading Gliders has the first glider's ids
    for n in nodes:                                                                            # a second body's chest has its model in a block of its own: if g.item == "..." then ... end
        m = n.word == "if" and re.match(r'if g\.item == "([^"]+)" then', T(n))
        if m and m[1] in dead - alive: dead |= guids(n) & models
    dead -= alive
    for k, f in keys.items():                                                                  # the ids of what is gone
        if guids(f) and guids(f) <= dead: dropped.add(f)
    for n in nodes:                                                                            # lists of such keys: { "pair_axe", ... }
        if n.kind == "field" and not n.key and re.fullmatch(r'"(\w+)",?', T(n).strip()) and keys.get(("P", val(n))) in dropped and not gone(n): dropped.add(n)
    if not any("_Flameguard_" in k and k.startswith(("Weapon", "Shield")) for k in keep): dropped |= {n for n in top if T(n).startswith("drops(") and "timeworn" in T(n)}      # no Timeworn pieces: that drop would be empty
    # every other place that names something gone: its row in a table by id, or the statement
    for m in GUID.finditer(text):
        if m[0] not in dead: continue
        n = tree
        while True:
            deeper = next((k for k in n.kids if k.a <= m.start() < k.b), None)
            if deeper is None: break
            n = deeper
        if gone(n): continue
        mates = fields(n.up) if n.kind == "field" else []; row = n
        while row is not None and not (row.kind == "field" and row.key == m[0]) and not (row.kind == "stat" and re.match(r'model\("%s"\)|if g\.item == "%s" then' % (m[0], m[0]), T(row))): row = row.up
        if row is not None: dropped.add(row)                                         # ["id"] = ..., model("id")..., if g.item == "id" then ... end
        elif n.kind == "field" and not n.key and all(not x.key and GUID.fullmatch(T(x).strip(' ,"')) for x in mates): dropped.add(n)      # one of a plain list of ids
        elif n.kind == "field" and n.up.kind == "field" and n.up.key == "wear": dropped.add(n)                                          # the Armourer's clothes: without ours she wears those of the game's person she is copied from
        else: raise AssertionError("line %d names %s, which is left out, in a way one_set.py has no rule for: %s" % (text.count("\n", 0, m.start()) + 1, m[0], T(n)[:160]))
    cuts = [n for n in dropped if not gone(n.up)]; new = text
    marks = {t[0]: t for t in faces}
    for a, b, t in sorted(marks.values(), reverse=True): assert not any(c.a < b and a < c.b for c in cuts); new = new[:a] + t.ljust(b - a)[:max(b - a, len(t))] + new[b:]; shift = max(b - a, len(t)) - (b - a); [setattr(c, k, getattr(c, k) + shift) for c in cuts for k in ("a", "b") if getattr(c, k) >= b]
    new = luacut.cut(new, cuts)
    for a, b in swap.items(): new = new.replace(a, b)
    assert not (set(GUID.findall(new)) & dead); luacut.parse(new); return new, sorted(keep), titles


def first_build(keys, W):
    """sets still in work -> the pack's rows with them (gen_pack.py on copies: sets_v1 is only read) and their models, built as the full pack's are: make_mod.py, compact.lua, lods.py. -> (script, props.lua's text, folder)"""
    T = W + "/gear"; SV = T + "/sets/sets_v1"; env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONPATH=(gear_paths.WORK + "/py"), EMF_TEXTURE_CACHE=W + "/texcache", LOCKS="1")
    links = []
    def link(a, b):
        if not os.path.exists(b): links.append(b); os.makedirs(os.path.dirname(b), exist_ok=True); subprocess.run(["cmd", "/c", "mklink", "/J", b.replace("/", "\\"), a.replace("/", "\\")], check=True, stdout=subprocess.DEVNULL)
    for d in os.listdir(GEAR):
        if os.path.isdir(GEAR + "/" + d) and d not in ("sets", "effects"): link(GEAR + "/" + d, T + "/" + d)
    for d in os.listdir(GEAR + "/sets"):
        if os.path.isdir(GEAR + "/sets/" + d) and d != "sets_v1": link(GEAR + "/sets/" + d, T + "/sets/" + d)
    for d in os.listdir(GEAR + "/sets/sets_v1"):
        if os.path.isdir(GEAR + "/sets/sets_v1/" + d) and d not in ("__pycache__", "work", "readback", "mod"): link(GEAR + "/sets/sets_v1/" + d, SV + "/" + d)
    for a, b in (("sets/sets_v1", SV), ("effects/content", T + "/effects/content"), ("effects/data", T + "/effects/data")):
        os.makedirs(b, exist_ok=True)
        for f in glob.glob(GEAR + "/" + a + "/*.*"):
            if f.endswith((".py", ".json", ".lua")): shutil.copyfile(f, b + "/" + os.path.basename(f))
    for l in read(HERE + "/sw.env").splitlines():
        m = re.match(r"export (\w+)=(.*)", l)
        if m: env[m[1]] = m[2]
    need = max(tuple(map(int, re.search(r"^ON = .*>= \((\d+), (\d+), (\d+)\)", read(GEAR + "/sets/%s/pack.py" % k), re.M).groups())) for k in keys); env["GEAR_VERSION"] = "%d.%d.%d" % max(need, (0, 26, 0))
    def run(*c, cwd=SV):
        r = subprocess.run(c, cwd=cwd, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace"); assert r.returncode == 0, " ".join(map(str, c)) + "\n" + (r.stdout + r.stderr)[-1500:]; return r.stdout
    fixed = {f: read(SV + "/" + f) for f in ("kindled.json", "menu_guids.json")}
    for k in keys: run(sys.executable, GEAR + "/sets/%s/into_pack.py" % k, "."); print("rows of", k, "version", env["GEAR_VERSION"])
    run(sys.executable, "gen_pack.py"); run(sys.executable, "gen_pack.py")
    J = json.load(open(SV + "/sets_v1.json", encoding="utf-8")); script = read(SV + "/sets_v1_content.lua"); mine = lambda s: any(("../%s_f/" % k) in s or ("../%s/" % k) in s for k in keys)
    J.update(id="emf_first_build", title="first build", version="0.1.0", out=W + "/mod", description="", notes="", creatures=[], content_scripts=[], props=[p for p in J["props"] if mine(json.dumps(p))], icons={k: v for k, v in J["icons"].items() if mine(v + "/")}); assert J["props"], "no model comes from " + ", ".join(keys)
    lost = [p["glb"] for p in J["props"] if "glb" in p and not os.path.exists(os.path.join(SV, p["glb"]))]; assert not lost, "not finished yet: " + ", ".join(lost); json.dump(J, open(SV + "/first_build.json", "w", encoding="utf-8"), indent=1)
    for d in ("mod", "compact", "one"): shutil.rmtree(W + "/" + d, ignore_errors=True)
    print("models:", *(p["name"] for p in J["props"])); run(sys.executable, gear_paths.EMF + "/make_mod.py", "first_build.json"); write(W + "/mod/files.txt", "\n".join(sorted(os.listdir(W + "/mod/src"))) + "\n")
    os.makedirs(W + "/compact/src"); os.makedirs(W + "/compact/bin"); run("luajit", "compact.lua", W + "/mod", W + "/compact", cwd=HERE); shutil.copytree(W + "/compact", W + "/one")
    run(sys.executable, "lods.py", W + "/one", W + "/compact", *(p["name"] for p in J["props"]), cwd=HERE)
    for l in links: os.rmdir(l)                                                                # only the links: nobody deletes the real folders with this one
    return script, read(W + "/compact/src/props.lua"), W + "/compact"


def props_of(text): return {re.match(r'\s*\{name = "(\w+)"', p)[1]: p.strip().rstrip(",") for p in re.split(r"\n(?=  \{name = )", text[:text.rindex("}")])[1:]}
PARTS = "albedo|normal|material|emissive|blob|data|cloth|chain|anim|rig"


def build(full, sets, out, also=(), fresh=()):
    t0 = time.time(); out = os.path.abspath(out).replace("\\", "/"); full = os.path.abspath(full).replace("\\", "/"); assert not os.path.exists(out), out + " is there already"; J = json.load(open(full + "/mod.json", encoding="utf-8")); assert not J["name"].startswith("trial: "), full + " is a small pack itself"
    script, more, W = first_build(fresh, out + ".work") if fresh else (read(full + "/src/" + SCRIPT), "", None); whole = full + "/src/" + SCRIPT
    if fresh: whole = out + ".work/whole.lua"; write(whole, script)
    P, mine = props_of(read(full + "/src/props.lua")), props_of(more) if more else {}; P = {**P, **mine}; ids = lambda l: re.search(r'(?<!_)model_guid = "([^"]+)"', l)[1]; new, pieces, titles = reduce(script, sets, {ids(l) for l in P.values()}, also); used = set(GUID.findall(new)); mats = lambda l: set(re.findall(r'(?<!source_)material_guid = "([^"]+)"', l))
    P = {k: l for k, l in P.items() if ids(l) in used or mats(l) & used}                       # or: the Greenwood's chest wears a material that is made with the Tuskreaver's, so that model comes along
    os.makedirs(out + "/src"); os.makedirs(out + "/bin"); src = {W: set(os.listdir(W + "/src")) if W else set(), full: set(os.listdir(full + "/src"))}
    def take(d, f):
        s = read(d + "/src/" + f); write(out + "/src/" + f, s)
        for b in set(re.findall(r"bin/([\w.-]+\.bin)", s)): shutil.copyfile(d + "/bin/" + b, out + "/bin/" + b)
    for n in P:
        d = W if n in mine else full; fs = [f for f in src[d] if re.fullmatch(re.escape(n) + r"_(%s)[a-z0-9]*\.lua" % PARTS, f)]; assert {n + "_data.lua", n + "_blob.lua"} <= set(fs), (n, "has no model in", d); [take(d, f) for f in fs]
    for f in ("mod.lua", "creatures.lua"): take(full, f)
    write(out + "/src/" + SCRIPT, new); shutil.copyfile(LIB, out + "/src/emf_content.lua"); head = read(full + "/src/props.lua"); write(out + "/src/props.lua", head[:head.index("{") + 1] + "\n  " + ",\n  ".join(P.values()) + "\n}\n")
    if os.path.exists(full + "/settings.txt"): shutil.copyfile(full + "/settings.txt", out + "/settings.txt")
    J.update(name="trial: " + ", ".join(titles), description="For work on %s only, cut out of %s by one_set.py. Not for release." % (", ".join(titles), os.path.basename(full))); json.dump(J, open(out + "/mod.json", "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    # the pictures the script asks for while it is played
    asked = {l[5:] for l in play(out, whole) if l.startswith("ICON ")}
    for i in sorted(asked): take(W if i + ".lua" in src[W] else full, i + ".lua")
    check(out, full, script, pieces); size = lambda d: sum(os.path.getsize(os.path.join(p, f)) for p, _, fs in os.walk(d) for f in fs) / 1e6; count = lambda d: sum(len(fs) for _, _, fs in os.walk(d))
    print("%s: %s, %.0f MB (full %.0f), %d files (%d), %d models (%d), %.0f s" % (out, ", ".join(titles), size(out), size(full), count(out), count(full), len(P), len(props_of(head)), time.time() - t0)); return out


def play(small, whole):
    """one_set.lua: both scripts played on forge/play.lua's stand-in, as a game and as a server; what the small one makes must be in the full one's, value for value"""
    r = subprocess.run(["lua", HERE + "/one_set.lua", small + "/src/" + SCRIPT] + ([whole] if whole else []), capture_output=True, text=True, encoding="utf-8", errors="replace"); assert r.returncode == 0, (r.stdout + r.stderr)[-2500:]; L = r.stdout.splitlines()
    print(*(l for l in L if not l.startswith(("ICON ", "MADE ", "TEXT "))), sep="\n"); return L


def in_game(guids, first=False):
    """which of these the unchanged game knows: as records (its index), else inside its records (menu groups, buffs, sockets)"""
    here = set()
    for f in (GAME,) if first else (GAME, GAME + "_resources"):
        data = open(f + ".bak" if os.path.exists(f + ".bak") else f, "rb").read(); here |= {g for g in guids - here if uuid.UUID(g).bytes in data or uuid.UUID(g).bytes_le in data}
    return here


def check(small, full, script=None, pieces=()):
    """every GUID in the small pack is one of its own or the game's; none belongs to something the full pack has and this one has not. And textures_check.py"""
    S = small + "/src/"; script = script or read(full + "/src/" + SCRIPT); new, props = read(S + SCRIPT), read(S + "props.lua"); L = play(small, None); made = {l[5:] for l in L if l[:5] in ("MADE ", "TEXT ")}
    models = {g for l in props_of(props).values() for g in re.findall(r'(?<!source_)(?:model|material)_guid = "([^"]+)"', l)}; theirs = {g for l in props_of(read(full + "/src/props.lua")).values() for g in re.findall(r'(?<!source_)(?:model|material)_guid = "([^"]+)"', l)}
    used = {g for f in os.listdir(S) if re.search(r"props|content_|creatures", f) for g in GUID.findall(read(S + f))}; inside = in_game(used - made - models) | in_game(used, first=True)
    none = used - inside - made - models
    wrong = (used & theirs) - models; assert not wrong, "models that were left out: %s" % sorted(wrong); whole = play_ids(script); full_made = {l[5:] for l in whole if l[:5] == "MADE "}; lost = (used & full_made) - made - inside; none -= {l[5:] for l in whole if l[:5] == "TEXT "}; assert not lost, "left out, but still named: %s" % sorted(lost)
    print("CHECK GUIDs: %d named, %d the game's, %d made here, %d models and materials" % (len(used), len(inside - made - models), len(used & made), len(used & models)))
    if none: print("CHECK also named, as in the full pack, which makes no record of them in the stand-in either:", *("%s (%s)" % (g[:8], "/".join(sorted(set(re.findall(r'(\w+) *= "%s"' % g, new)))) or "in a list") for g in sorted(none)))
    FX = GEAR + "/effects/dist/gear-effects/"; files = lambda *d: "".join(read(f) for x in d for f in glob.glob(FX + x + "/*.json"))
    fx = files("content", "blocks");                                                          # its records; data/ is only compared with what a player wears (ServerSide.cs, KeyOf)
    bad = set(GUID.findall(fx)) & (full_made | theirs) - made; assert not bad, "the effects mod names what is not here: %s" % sorted(bad); names = {m for m in re.findall(r'"((?:Armor|Weapon|Shield)_\w+)"', files("data"))}
    print("CHECK effects mod: its buffs and effects need nothing that was left out; it looks worn items up (%d of its %d names are here)" % (len([n for n in names if '"%s"' % n in new]), len(names))); r = subprocess.run([sys.executable, HERE + "/textures_check.py", small], capture_output=True, text=True); print("CHECK", (r.stdout + r.stderr).strip()); assert r.returncode == 0


def play_ids(script):
    f = os.path.join(os.environ["TEMP"], "one_set_%d.lua" % os.getpid()); write(f, script)
    try: r = subprocess.run(["lua", HERE + "/one_set.lua", f], capture_output=True, text=True, encoding="utf-8", errors="replace"); assert r.returncode == 0, r.stderr[-1500:]; return [l for l in r.stdout.splitlines() if l[:5] in ("MADE ", "TEXT ")]
    finally: os.remove(f)


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument("full"); a.add_argument("sets", nargs="+"); a.add_argument("-o", dest="out", required=True); a.add_argument("--also", nargs="*", default=[]); a.add_argument("--fresh", nargs="*", default=[]); a = a.parse_args(); build(a.full, a.sets, a.out, a.also, a.fresh)
