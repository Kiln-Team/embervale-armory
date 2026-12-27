"""python same.py: every kept triangle samples the same pixels in the new picture as in the old one (9 places each)"""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); import gear_paths  # noqa: E402
import numpy as np, json, os, sys; from PIL import Image; from glb import Glb
S=(gear_paths.ROOT + "/sets/"); q=np.random.default_rng(1); B=q.dirichlet([1,1,1],9)
for s,h in (("silverhart","hood"),("mothoracle","hood"),("tuskreaver","helm")):
    for p in ("chest",h,"hands","feet"):
        a,b=(Glb(S+s+x+"/glb/%s_rigged.glb"%p) for x in ("_f","_n_f")); z=np.load(S+s+"_n_f/work/%s_fur.npz"%p); nt,nv=int(z["tris"]),int(z["first"]); tb=b.T[:nt]
        key=lambda g,T: [tuple(x) for x in np.round(g.a["POSITION"][T].reshape(len(T),-1),6)]
        from collections import defaultdict
        d=defaultdict(list); [d[k].append(i) for i,k in enumerate(key(a,a.T))]; it=[d[k].pop(0) for k in key(b,tb)]; ta=a.T[it]
        for f in ("base_color","normal"):
            A,C=(np.asarray(Image.open(S+s+x+"/tex_src/%s/%s.png"%(p,f)).convert("RGBA")).astype(int) for x in ("_f","_n_f")); N=A.shape[0]
            def sam(g,T,I): uv=np.einsum("kj,tjc->tkc",B,g.a["TEXCOORD_0"][T]); i=np.floor(uv*N+1e-4).astype(int)%N; return I[i[...,1],i[...,0]]
            e=np.abs(sam(a,ta,A)-sam(b,tb,C)).max(-1); bad=(e>24).sum(1)>=3; c=a.a["POSITION"][ta].mean(1)
            ar=np.linalg.norm(np.cross(*(a.a["POSITION"][ta][:,k]-a.a["POSITION"][ta][:,0] for k in (1,2))),axis=1)/2
            print(s,p,f,"kept",nt,"bad",bad.sum(),"cm2 %.1f"%(ar[bad].sum()*1e4),c[bad][ar[bad].argsort()[::-1][:4]].round(2).tolist())
