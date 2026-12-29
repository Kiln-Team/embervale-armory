"""python lay_paint.py <compact folder> <finished pack> <new pack> <list>: the pack again (hard links) with the textures and bag pictures of the compact folder in place of its own; models, props and scripts stay. The list says what came and what went."""
import os, re, sys
C, B, O, LIST = sys.argv[1:5]; WHAT = re.compile(r"(icon_)?(ivoryrook_\w+?|set_checkplease|set_lightinthewindow)(_(albedo|normal|material|emissive))?\.lua$"); assert not os.path.exists(O), O + " is there already"
rd = lambda p: open(p, encoding="utf-8").read(); bins = lambda p: set(re.findall(r"bin/([\w.-]+\.bin)", rd(p)))
new = [f for f in sorted(os.listdir(C + "/src")) if WHAT.match(f) and (f.startswith("icon_") or WHAT.match(f).group(3))]; missing = [f for f in new if not os.path.exists(B + "/src/" + f)]; assert set(missing) <= {'ivoryrook_chest_emissive.lua'}, missing                     # new: the light behind the gate
came, went = [], []
for f in new:
    if f in missing or rd(C + "/src/" + f) != rd(B + "/src/" + f): came += ["src/" + f] + ["bin/" + b for b in sorted(bins(C + "/src/" + f))]; went += ["bin/" + b for b in sorted((set() if f in missing else bins(B + "/src/" + f)) - bins(C + "/src/" + f))]
used = {b for f in os.listdir(B + "/src") if "src/" + f not in came for b in bins(B + "/src/" + f)}; went = [w for w in went if w[4:] not in used]
for d, _, F in os.walk(B):
    e = os.path.relpath(d, B).replace("\\", "/"); os.makedirs(os.path.join(O, e), exist_ok=True)
    for f in F:
        k = (e + "/" + f).removeprefix("./")
        if k not in came and k not in went: os.link(os.path.join(d, f), os.path.join(O, e, f))
for k in came: open(O + "/" + k, "wb").write(open(C + "/" + k, "rb").read())
TEX = re.compile(r'(\{name = "ivoryrook_chest", [^\n]*?)(texture = \{[^{}]*(?:\{[^{}]*\}[^{}]*)*\})'); line = TEX.search(rd(C + "/src/props.lua")).group(2); t, n = TEX.subn(lambda m: m.group(1) + line, open(B + "/src/props.lua", encoding="utf-8", newline="").read()); assert n == 1 and "emissive" in line, (n, line)
os.remove(O + "/src/props.lua"); open(O + "/src/props.lua", "w", encoding="utf-8", newline="").write(t); came.append("src/props.lua      (only the texture part of ivoryrook_chest: " + line + ")")
for f in os.listdir(O + "/src"):
    for b in bins(O + "/src/" + f): assert os.path.exists(O + "/bin/" + b), (f, b)
open(LIST, "w", encoding="utf-8", newline="\n").write("new or changed, out of %s\n" % C + "\n".join(came) + "\n\nno longer used, to take out\n" + "\n".join(went) + "\n"); print(len(came), "files came,", len(went), "went")
