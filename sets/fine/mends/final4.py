"""final4.py <set ...>: the shading follows the moved faces, measured against the chest the set wears; checks that nothing but points and shading changed; the chest is copied as work/chest_deep.glb"""
import sys,os,shutil,ed,numpy as np
F=ed.c.files()
for s in sys.argv[1:]:
    for i in (0,1):
        f=ed.SETS+"/%s_h4_f/glb/%s"%(s,os.path.basename(F[s][i]))
        if not os.path.exists(f): continue
        a,b=ed.Glb(F[s][i]),ed.Glb(f)
        for p,q in zip(a.P,b.P): assert p["X"].shape==q["X"].shape and (p["T"]==q["T"]).all(); p["X"]=q["X0"]
        a.save(f); o,z=open(F[s][i],"rb").read(),open(f,"rb").read(); A,B=ed.Glb(F[s][i]),ed.Glb(f); x,y=bytearray(o[20+A.n:]),bytearray(z[20+B.n:])
        for g,d,h in ((A,x,A.n),(B,y,B.n)):
            for p in g.P:
                for k in ("o","no"): d[p[k]-20-h:p[k]-20-h+len(p["X"])*12]=bytes(len(p["X"])*12)
        D=np.linalg.norm(B.all("X")-A.all("X"),axis=1); N=B.all("N"); print(s,os.path.basename(f),"triangles",sum(len(p["T"]) for p in A.P),"->",sum(len(p["T"]) for p in B.P),"moved",int((D>1e-4).sum()),"most mm",int(1000*D.max()),"else the same",x==y,"normals ok",bool(np.isfinite(N).all()))
        if i: os.makedirs(f+"/../../work",exist_ok=True); shutil.copy(f,os.path.dirname(f)+"/../work/chest_deep.glb")
