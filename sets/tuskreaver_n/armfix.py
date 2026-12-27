"""python armfix.py <set> [shorten]: the fur or feathers of <set>_n_f's chest: how much of each piece goes with the arm and how much with the body is one number for the whole piece, that of its root; along the arm (shoulder, elbow, wrist) it
still bends with the sleeve, point by point. Points stay, only weights change (and, with a number, pieces that reach over the elbow are drawn in to that length beyond it). -> out/<set>/glb/chest_rigged.glb"""
from diag import *; import os
s=sys.argv[1]; most=float(sys.argv[2]) if len(sys.argv)>2 else 0;KEEP=float(sys.argv[3]) if len(sys.argv)>3 else .6; SLEEVE=len(sys.argv)>4; g=Glb("before/%s_chest.glb"%s); first=int(np.load(S+s+"_n_f/work/chest_fur.npz")["first"]); n,lab=comps(g,first); sz=np.bincount(lab); N=len(g.a["POSITION"])-first; nj=len(g.joints)
D=np.zeros((N,nj)); [np.add.at(D,(np.arange(N),g.a["JOINTS_0"][first:,k].astype(int)),g.a["WEIGHTS_0"][first:,k]) for k in range(4)]; ix={j:i for i,j in enumerate(g.joints)}; ARM=[[ix["j%03d"%k] for k in r if "j%03d"%k in ix] for r in ((40,41,42,43,44,68),(70,71,72,73,74,96,97))]; arm=[a for r in ARM for a in r]; body=[i for i in range(nj) if i not in arm]
order=np.argsort(lab,kind="stable"); start=np.r_[0,np.cumsum(sz)[:-1]]; P=g.a["POSITION"][first:].astype(float); new=D.copy(); W0,nm=world(g); short=0; done=0
for c in range(n):
    if not 5<=sz[c]<=34: continue
    v=np.sort(order[start[c]:start[c]+sz[c]]); r=v[:3]; root=D[r].mean(0)
    if D[v][:,arm].max()<.02: continue
    if SLEEVE and not (abs(P[r].mean(0)[0])>.27 and P[r].mean(0)[1]<1.42): continue
    x=P[v]; far=x[np.argmax(np.linalg.norm(x-x[:3].mean(0),axis=1))]-x[:3].mean(0); u=np.clip((x-x[:3].mean(0))@far/max(far@far,1e-9),0,1); sh=[root[a].sum() for a in ARM]; k=int(np.argmax(sh)); t=sh[k]; t=float(np.clip((t-.12)/.76,0,1)); t=t*t*(3-2*t); o_=P[r].mean(0); t=1. if abs(o_[0])>.27 and 1.1<o_[1]<1.42 else t
    A=np.zeros((len(v),nj)); A[:,ARM[k]]=D[v][:,ARM[k]]; q=A.sum(1); ra=np.zeros(nj); ra[ARM[k]]=root[ARM[k]]; ra=ra/ra.sum() if ra.sum()>1e-6 else ra; A=np.where((q>.25)[:,None],A/np.maximum(q,1e-9)[:,None],ra)
    if A.sum()>0: A[A.sum(1)<.01]=A.sum(0)/A.sum(); k_=np.stack([np.ones(len(v)),u],1); co=np.linalg.lstsq(k_,A,rcond=None)[0]; mean=A.mean(0); A=np.clip(mean+KEEP*(k_@co-mean),0,None); A+=1e-9*mean; A/=A.sum(1,keepdims=True)
    B=np.zeros((len(v),nj)); B[:,body]=D[v][:,body]; q=B.sum(1); rb=np.zeros(nj); rb[body]=root[body]; rb=rb/rb.sum() if rb.sum()>1e-6 else rb; B=np.where((q>.25)[:,None],B/np.maximum(q,1e-9)[:,None],rb)
    if rb.sum()==0: t=1.
    if ra.sum()==0: t=0.
    new[v]=t*A+(1-t)*B; done+=1
    if most and t>.5:
        e=W0[nm["j042" if k==0 else "j072"]][:3,3]; h=W0[nm["j040" if k==0 else "j070"]][:3,3]; ax=(e-h)/np.linalg.norm(e-h); a=(P[v]-e)@ax; ra_=a[:3].mean(); tip=a.max()
        if ra_<0 and tip>most: f=(most-ra_)/(tip-ra_); f=max(f,.45); o=P[r].mean(0); P[v]=o+(P[v]-o)*f; short+=1
assert np.isfinite(new).all() and np.isfinite(P).all()
top=np.argsort(-new,1)[:,:4]; w=np.take_along_axis(new,top,1); w[w<.01]=0; w/=w.sum(1,keepdims=True); top[w==0]=0
g.a["JOINTS_0"][first:]=top; g.a["WEIGHTS_0"][first:]=w; g.a["POSITION"][first:]=P; os.makedirs("out/%s/glb"%s,exist_ok=True)
# whole parts on the sleeve that hang on the body (leaves, thorns): the sleeve's own weights under them, one set a part
from scipy.spatial import cKDTree
PA=g.a["POSITION"]; bd=np.isin(g.a["JOINTS_0"],body); bw=np.where(bd,g.a["WEIGHTS_0"],0).sum(1); zone=(np.abs(PA[:,0])>.29)&(PA[:,1]>1.02)&(PA[:,1]<1.38); n2,l2=comps(g,0); s2=np.bincount(l2); hit=np.bincount(l2[zone&(bw>.3)],minlength=n2); ok=np.flatnonzero(zone&(bw<.02)); tr=cKDTree(PA[ok]); lost=0
for c in np.flatnonzero((hit==s2)&(hit>0)):
    v=np.flatnonzero(l2==c); near=ok[np.unique(tr.query(PA[v],k=4)[1])]; m=np.zeros(nj); np.add.at(m,g.a["JOINTS_0"][near].ravel().astype(int),g.a["WEIGHTS_0"][near].ravel()); top=np.argsort(-m)[:4]; w=m[top]/m[top].sum(); w[w<.02]=0; w/=w.sum(); g.a["JOINTS_0"][v]=np.where(w>0,top,0); g.a["WEIGHTS_0"][v]=w; lost+=1; print("  lost part of",len(v),"points at",PA[v].mean(0).round(2),{g.joints[i]:round(float(x),2) for i,x in zip(top,w)})
g.write("out/%s/glb/chest_rigged.glb"%s); print(s,"pieces",done,"of",n,"shortened",short)
