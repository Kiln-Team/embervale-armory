"""versus_files.py <old unpacked pack> <new one>: models, pictures and scripts of two packs, by content (names of the data files do not count): new, gone, changed"""
import os,sys,hashlib,re
from concurrent.futures import ThreadPoolExecutor
def files(r):
    o={}
    for d in ("src","bin"):
        for f in os.listdir(r+"/"+d): o[d+"/"+f]=r+"/"+d+"/"+f
    for f in ("mod.json","settings.txt"):
        if os.path.exists(r+"/"+f): o[f]=r+"/"+f
    return o
h=lambda p: hashlib.sha256(open(p,"rb").read()).digest()
def content(r):   # lua text with bin names replaced by content hashes
    F=files(r); B={k[4:]:v for k,v in F.items() if k.startswith("bin/")}
    with ThreadPoolExecutor(4) as p: H=dict(zip(B,p.map(h,B.values())))
    o={}
    for k,v in F.items():
        if k.startswith("src/") or "/" not in k:
            t=open(v,"rb").read().replace(b"\r\n",b"\n"); o[k]=hashlib.sha256(re.sub(rb"bin/([\w.-]+\.bin)",lambda m:H.get(m[1].decode(),b"MISSING").hex().encode(),t)).digest()
    return o
if __name__=="__main__":
    a,b=map(content,sys.argv[1:3]); print("new",sorted(set(b)-set(a))); print("gone",sorted(set(a)-set(b))); print("changed",sorted(k for k in a if k in b and a[k]!=b[k]))
