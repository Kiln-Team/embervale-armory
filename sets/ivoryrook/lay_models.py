"""python lay_models.py <compact with models> <finished pack it goes into> <folder for replace.txt, models.txt>: the list for release/lay_lists.py: all pictures of the set that differ from that pack, and the changed models"""
import os,re,sys
C,B,O=sys.argv[1:4]; W=re.compile(r"(icon_)?(ivoryrook_\w+?|set_checkplease|set_lightinthewindow)(_(albedo|normal|material|emissive))?\.lua$")
rd=lambda p:open(p,encoding="utf-8").read(); bins=lambda p:set(re.findall(r"bin/([\w.-]+\.bin)",rd(p))); came,went=[],set(); old=lambda f:B+"/src/"+f
for f in sorted(os.listdir(C+"/src")):
    m=W.match(f)
    if not m or not (f.startswith("icon_") or m.group(3)): continue
    if not os.path.exists(old(f)) or rd(C+"/src/"+f)!=rd(old(f)): came+=["src/"+f]+["bin/"+b for b in sorted(bins(C+"/src/"+f))]; went|=(bins(old(f)) if os.path.exists(old(f)) else set())-bins(C+"/src/"+f)
keep={b for f in os.listdir(B+"/src") if "src/"+f not in came for b in bins(B+"/src/"+f)}
open(O+"/replace.txt","w",encoding="utf-8",newline="\n").write("new or changed, out of %s\n"%C+"\n".join(came)+"\n\nno longer used, to take out\n"+"\n".join("bin/"+b for b in sorted(went-keep))+"\n")
open(O+"/models.txt","w",encoding="utf-8",newline="\n").write("ivoryrook_helm ivoryrook_helm_data.lua\nivoryrook_chest ivoryrook_chest_data.lua\nivoryrook_chestfem ivoryrook_chestfem_data.lua\n"); print(len(came),"came",len(went-keep),"went")
