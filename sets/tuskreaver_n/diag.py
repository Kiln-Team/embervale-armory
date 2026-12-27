import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); import gear_paths  # noqa: E402
from pose import *
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
S=(gear_paths.ROOT + "/sets/")
def comps(g,first):
    T=g.T[(g.T>=first).all(1)]-first; n=len(g.a["POSITION"])-first; return connected_components(coo_matrix((np.ones(len(T)*2),(np.r_[T[:,0],T[:,1]],np.r_[T[:,1],T[:,2]])),(n,n)),directed=False)
def arm(up=70,fwd=0,elbow=100): # both arms: the elbow bends forward-up, the shoulder lifts the arm forward (axis x)
    R=[]
    for sd,sh,mid,el in ((1,"j040","j041","j042"),(-1,"j070","j071","j072")):
        d=np.array([sd*.17,-.21,-.05]); d/=np.linalg.norm(d); ax=np.cross(d,[0,0,1]); R.append((sh,rotm([-1,0,0],up))); R.append((el,None))
    return R
def posed(g,up,elbow,side=0):
    rot=[]
    for sd,sh,el in ((1,"j040","j042"),(-1,"j070","j072")):
        L=rotm([0,0,1],sd*side)@rotm([1,0,0],-up); rot.append((sh,L)); d=L @ np.array([sd*.17,-.21,.0]); d/=np.linalg.norm(d); f=L @ np.array([0,0,1.]); ax=np.cross(d,f); rot.append((el,rotm(ax,elbow)))
    return rot
if __name__=="__main__":
    for s in sys.argv[1:]:
        for p in ("chest","hands"):
            g=Glb(S+s+"_n_f/glb/%s_rigged.glb"%p); f=np.load(S+s+"_n_f/work/%s_fur.npz"%p) if __import__("os").path.exists(S+s+"_n_f/work/%s_fur.npz"%p) else None
            if f is None: print(s,p,"no fur file"); continue
            first=int(f["first"]); J,w=g.a["JOINTS_0"][first:],g.a["WEIGHTS_0"][first:]; tot=np.zeros(len(g.joints)); np.add.at(tot,J.ravel().astype(int),w.ravel()); J0,w0=g.a["JOINTS_0"][:first],g.a["WEIGHTS_0"][:first]; t0=np.zeros(len(g.joints)); np.add.at(t0,J0.ravel().astype(int),w0.ravel())
            n,lab=comps(g,first); sz=np.bincount(lab); print(s,p,"first",first,"of",len(g.a["POSITION"]),"parts",n,"sizes",np.unique(sz,return_counts=True)[0][-6:],"| fur joints",{g.joints[i]:int(tot[i]) for i in np.argsort(-tot)[:14]},"| rest",{g.joints[i]:int(t0[i]) for i in np.argsort(-t0)[:14]})
            for up,el,side in ((70,100,0),(20,100,30)):
                A,B=skin(g,posed(g,up,el,side)); A,B=A[first:],B[first:]; T=g.T[(g.T>=first).all(1)]-first; E=np.r_[T[:,:2],T[:,1:]]; r=np.linalg.norm(B[E[:,0]]-B[E[:,1]],axis=1)/np.maximum(np.linalg.norm(A[E[:,0]]-A[E[:,1]],axis=1),1e-5); long=np.linalg.norm(A[E[:,0]]-A[E[:,1]],axis=1)>.008; m=np.ones(n); np.maximum.at(m,lab[E[long,0]],r[long]); small=sz<100
                c=np.stack([np.bincount(lab,A[:,k])/sz for k in range(3)],1); bad=(m>1.5)&small; print("  pose",up,el,side,"feathers stretched >1.25: %d, >1.5: %d, >2: %d of %d"%(((m>1.25)&small).sum(),bad.sum(),((m>2)&small).sum(),small.sum()),"where",np.round(np.abs(c[bad]).mean(0),2) if bad.any() else "", "worst %.1f"%m[small].max())
