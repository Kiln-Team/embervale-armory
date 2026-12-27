"""mend4.py <set ...>: the mends that are no collar press. After tuck4.py (starts from its chest where it made one)"""
import sys,os,shutil,ed,numpy as np; from scipy.ndimage import gaussian_filter, minimum_filter, maximum_filter; from scipy.interpolate import NearestNDInterpolator
c=ed.c; F=c.files(); sm=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); H=ed.SETS
def comps(p): return [(l,p["lab"]==l) for l in np.unique(p["lab"])]
def out(s,name): return H+"/%s_h4_f/glb/%s"%(s,name)
def chest(s,own=False):
    f=out(s,"chest_rigged.glb"); return ed.Glb(f if os.path.exists(f) and not own else F[s][1])
def done(g,s,name,note):
    g.save(out(s,name)); 
    if name.startswith("chest"): os.makedirs(H+"/%s_h4_f/work"%s,exist_ok=True); shutil.copy(out(s,name),H+"/%s_h4_f/work/chest_deep.glb"%s)
    print("MEND",s,name,note)
for s in sys.argv[1:]:
    hf,cf,_=F[s]
    if s=="emberforged":      # the two short stacks behind the neck go down under the helm's pipe elbows
        g=chest(s); n=0
        for p in g.P:
            X=p["X"]
            for l,m in comps(p):
                q=X[m]; r=np.hypot(np.abs(q[:,0])-.161,q[:,2]+.138)
                if r.max()<.062 and q[:,1].max()>1.50: X[m,1]-=.034*sm(q[:,1],1.44,1.57); n+=1
        done(g,s,"chest_rigged.glb","%d stack parts lowered by up to 34 mm"%n)
    if s=="viper":      # the shoulder snake leans away from the hood's fan
        g=chest(s); n=0
        for p in g.P:
            X=p["X"]
            for l,m in comps(p):
                q=X[m]
                if q[:,0].min()>.0 and q[:,0].max()>.30 and q[:,1].max()>1.60 and (q[:,0].min()>.25 or q[:,1].max()<1.72): k=sm(q[:,1],1.50,1.68)*sm(q[:,0],.22,.30); X[m,0]+=.034*k; X[m,2]+=.012*k; n+=1; print("  part",q.min(0).round(3),q.max(0).round(3))
        done(g,s,"chest_rigged.glb","%d snake parts"%n)
    if s=="fenstalker":      # the low feathers of the crest are cut to stay in front of the collar's fan
        g=ed.Glb(hf); K,_,_,_=c.load(cf,.002); piv=c.load(hf,.02)[3]; K=K[(K[:,2]<-.08)&(np.abs(K[:,0])<.09)&(K[:,1]>1.45)]; R=np.round(K[:,:2]/.006).astype(int); u,i=np.unique(R,axis=0,return_inverse=True); z=np.full(len(u),-9.); np.maximum.at(z,i.ravel(),K[:,2]); fan=NearestNDInterpolator(u*.006,z)
        for p in g.P:
            C=[(l,m,p["X"][m]) for l,m in comps(p)]; C=[(q.mean(0)[1],m) for l,m,q in C if abs(q.mean(0)[0])<.03 and q[:,2].max()<-.12 and q[:,2].min()<-.22 and 1.60<q.mean(0)[1]<1.90 and np.ptp(q[:,0])<.14]; C.sort(key=lambda t:t[0]); G_=[]
            for y,m in C:      # a feather's two faces are parts of their own: they move as one
                if G_ and y-G_[-1][0]<.006: G_[-1][1]|=m
                else: G_.append([y,m.copy()])
            for y,m in G_:
                q=p["X"][m].copy(); root=q[q[:,2]>q[:,2].max()-.008].mean(0); best=None; bend=lambda t,k:(lambda d:root+np.c_[d[:,0],d[:,1]*np.cos(t)-d[:,2]*np.sin(t),d[:,2]*np.cos(t)+d[:,1]*np.sin(t)])((q-root)*k)
                for t in np.radians((0,10,20,30,40)):
                    for k in np.arange(1,.35,-.05):
                        e=bend(t,k); G=c.turn(e,p["h"][m],piv,0,-25); ok=(G[:,1]<1.786)&(np.linalg.norm(e-root,axis=1)>.02)
                        if (G[ok,2]>fan(G[ok,:2])+.006).all():
                            v=(1-k)+t*.6
                            if best is None or v<best[0]: best=(v,k,np.degrees(t))
                            break
                best=best or (0,.45,40); print("  feather y %.3f length %.2f, up %.0f"%(y,*best[1:])); p["X"][m]=bend(np.radians(best[2]),best[1])
        done(g,s,os.path.basename(hf),"")
    if s=="glacierheart":      # the front of the collar and its fur go down under the visor when it nods
        g=chest(s); P,h,_,piv=c.load(hf,.002); P,h=P[h>.5],h[h>.5]; S=.005; N=80; low=np.full((N,N),9.); ix=lambda X:(np.clip(((X[:,0]+.2)/S).astype(int),0,N-1),np.clip(((X[:,2]+.2)/S).astype(int),0,N-1))
        for a in (0,8,16,25):
            for y in (0,-30,30) if a==0 else (0,): G=c.turn(P,h,piv,y,a); np.minimum.at(low,ix(G),G[:,1])
        low=minimum_filter(low,3); X=g.all("X"); r=np.hypot(X[:,0],X[:,2]-piv[2]); m=(r>.075)&(r<.19)&(X[:,2]>0); top=np.zeros((N,N)); np.maximum.at(top,ix(X[m]),X[m,1]); top=maximum_filter(top,3); sh=np.where((low<9)&(top>0),np.clip(top-low+.006,0,.05),0); sh=gaussian_filter(maximum_filter(sh,5),2.); n=0
        for p in g.P:
            X=p["X"]; r=np.hypot(X[:,0],X[:,2]-piv[2]); i=ix(X); k=sh[i]*sm(r,.055,.080)*(1-sm(r,.17,.195))*sm(X[:,2],-.02,.03)*sm(X[:,1],low[i].clip(1.4,1.62)-.10,low[i].clip(1.4,1.62)-.005); X[:,1]-=k; n+=int((k>1e-4).sum())
        done(g,s,"chest_rigged.glb","%d points, down by up to %.0f mm"%(n,1000*sh.max()))
