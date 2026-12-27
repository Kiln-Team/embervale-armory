# putin.py <new folder> <finished folder> <piece> [soft]: saves the finished piece under work/n_before, copies the new one over it; a soft piece keeps the finished one's internal GUIDs, in order
import sys,os,re,shutil,glob
new,old,piece=sys.argv[1:4]; keep=os.path.join(old,"work","n_before")
saved=os.path.exists(os.path.join(keep,"tex",piece))          # a second version: the first copy stays the saved one
pairs=[(os.path.join(d,piece),True) for d in ("tex","tex_src")]+[(os.path.join("glb",piece+e),False) for e in ("_rigged.glb",".glb") if os.path.exists(os.path.join(old,"glb",piece+e))]
pairs+=[(os.path.join("soft",os.path.basename(f)),False) for f in glob.glob(os.path.join(new,"soft",piece+".*"))+(glob.glob(os.path.join(new,"soft","cloth.json")) if piece=="chest" else [])]
pat=r'"guid": *"([0-9a-f-]{36})"'; soft=os.path.join(old,"soft",piece+".json"); G=re.findall(pat,open(soft).read()) if os.path.exists(soft) and os.path.exists(os.path.join(new,"soft",piece+".json")) else []
for p,isdir in pairs:
    a,b,k=[os.path.join(x,p) for x in (new,old,keep)]
    if not os.path.exists(a): print("no",a); continue
    os.makedirs(os.path.dirname(k),exist_ok=True)
    if os.path.exists(b) and not saved: (shutil.copytree if isdir else shutil.copy2)(b,k)
    (shutil.copytree(a,b,dirs_exist_ok=True) if isdir else shutil.copy2(a,b))
if G:
    N=re.findall(pat,open(soft).read()); assert len(N)==len(G)==len(set(N)); M=dict(zip(N,G))
    for f in glob.glob(os.path.join(old,"soft",piece+".json"))+glob.glob(os.path.join(old,"soft","cloth.json"))*(piece=="chest"):
        t=open(f).read(); n=sum(t.count(x) for x in M)
        for x,y in M.items(): t=t.replace(x,y)
        open(f,"w",newline="").write(t); print(f,n,"guids kept")
w=[f for f in ("chest_kinds.json","chest_chains.json","chest_deep.glb","chest_soft.npz") if piece=="chest" and os.path.exists(os.path.join(new,"work",f))]
for f in w:
    if os.path.exists(os.path.join(old,"work",f)) and not saved: shutil.copy2(os.path.join(old,"work",f),os.path.join(keep,f))
    shutil.copy2(os.path.join(new,"work",f),os.path.join(old,"work",f))
print("in:",piece,"->",old,w)
