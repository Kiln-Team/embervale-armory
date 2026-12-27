"""test.py <set ...>: posed copies before and after, and how much pieces stretch"""
from diag import *; import os
for s in sys.argv[1:]:
    f=int(np.load(S+s+"_n_f/work/chest_fur.npz")["first"]); out=[]
    for tag,F in (("a","before/%s_chest.glb"%s),("b","out/%s/glb/chest_rigged.glb"%s)):
        for pn,(up,el,side) in {"axe":(35,105,25),"up":(100,95,35)}.items():
            for p,G in (("chest",F),("hands",S+s+"_n_f/glb/hands_rigged.glb")):
                g=Glb(G); rot=posed(g,up,el,side); A,B=skin(g,rot); W0,nm=world(g); W1,_=world(g,rot); jn=g.J["skins"][g.node["skin"]]["joints"]; R=np.array([W1[k][:3,:3]@np.linalg.inv(W0[k][:3,:3]) for k in jn]); N=sum((R[g.a["JOINTS_0"][:,k].astype(int)]@g.a["NORMAL"][...,None].astype(float))[...,0]*g.a["WEIGHTS_0"][:,k:k+1] for k in range(4)); N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9
                if p=="chest":
                    n,lab=comps(g,f); sz=np.bincount(lab); T=g.T[(g.T>=f).all(1)]-f; E=np.r_[T[:,:2],T[:,1:]]; a=np.linalg.norm(A[f:][E[:,0]]-A[f:][E[:,1]],axis=1); r=np.linalg.norm(B[f:][E[:,0]]-B[f:][E[:,1]],axis=1)/np.maximum(a,1e-5); m=np.ones(n); L=a>.008; np.maximum.at(m,lab[E[L,0]],r[L]); q=sz<35; out.append("%s %s >1.25 %d >1.5 %d >2 %d worst %.1f"%(tag,pn,((m>1.25)&q).sum(),((m>1.5)&q).sum(),((m>2)&q).sum(),m[q].max()))
                g.a["POSITION"]=B.astype(np.float32); g.a["NORMAL"]=N.astype(np.float32); d="posed/%s_%s_%s/glb"%(s,tag,pn); os.makedirs(d,exist_ok=True); g.write(d+"/%s_rigged.glb"%p)
    print(s,"|".join(out))
