"""sweep27.py: for every set: least cover of the neck behind (mm, bare places counted), share of the cloak through which something comes when it lies on the body shapes at 45 mm and 38 mm, rest distance under 10 mm, and share of hidden back faces seen (see-through places) near the head and on the whole"""
import ras,lay,poke,ba,under,mend5 as m,numpy as np,json
from PIL import Image
import sys; OUT={}
def one(s,o):
    f=ed_=ras.ed.c.files()[s]; C=[]
    for k,n in ((1,"chest"),(0,"head")): P=ras.ed.c.load(o.get(n,f[k]),.0025)[0]; r,a=m.pol(P); q=(np.abs(np.degrees(a))<35)&(r<.3); G=np.zeros((9,12)); i=((P[q,1]-1.53)/.015).astype(int); j=((np.degrees(a[q])+35)/70*12).astype(int).clip(0,11); w=(i>=0)&(i<9)&(P[q,1]>=1.53); np.maximum.at(G,(i[w],j[w]),r[q][w]); C.append(G)
    G=np.maximum(*C)*1000; e=dict(neck=int(G.min()),low=int((G<112).sum())); W=ras.whole(s,o,cloak=False)
    for c in (45,38):
        k=lay.laid(s,c); V=((0,.1,-1),(0,1.1,0),1.0,500); only,_=ras.see([k],*V,bg=(255,0,255)); cl=(only!=(255,0,255)).any(2); I,_=ras.see(W+[k],*V,bg=(255,0,255)); top=k[0][:,1].max(); y=1.1-(np.arange(500)-250)/500; cl&=(y<top-.06)[:,None]; e["thru%d"%c]=round(100*((I!=only).any(2)&cl).sum()/cl.sum(),1)
    P,d=under.space(o.get("chest",f[1]),f[2]); q=P[:,1]<1.50; e["near"]=int((d[q]<.010).sum())
    H=[ras.see(ras.whole(s,o),v,at,h,360)[1].mean()*100 for v,at,h in (((.35,.1,1),(0,1.75,0),.7),((-.35,.1,1),(0,1.75,0),.7),((0,.1,-1),(0,1.75,0),.7),((1,.1,-.3),(0,1.75,0),.7))]; B=[ras.see(ras.whole(s,o),v,(0,1.0,0),2.1,500)[1].mean()*100 for v in ((.4,.1,1),(-.5,.1,-1),(1,.1,0))]; e["head_open"]=round(max(H),2); e["body_open"]=round(max(B),2); return e
print("%-14s neck_mm bare_cells through45%% through38%% rest<10mm head_open%% body_open%%"%"set")
for s in ras.L_:
    for t,o in ((s,{}),(s+" new",ba.new(s))):
        if t!=s and not o: continue
        e=one(s,o); OUT[t]=e; print("%-18s %4d %4d %7.1f %7.1f %6d %7.2f %7.2f"%(t,*e.values()),flush=True)
json.dump(OUT,open("sweep27.json","w"),indent=1)
