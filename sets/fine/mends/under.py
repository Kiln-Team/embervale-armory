"""under.py: space between the chest's outside and the back side of the resting cloak, per set (mm; chest points under the cloak, seen straight from behind)"""
import ed,json,numpy as np,sys
from scipy.interpolate import LinearNDInterpolator
F=ed.c.files(); B=[(1.30,1.55),(1.10,1.30),(.95,1.10),(.80,.95),(.6,.8)]
def cloak(f): return np.array([[-p["x"],p["y"],p["z"]] for p in json.load(open(f))["meshes"][0]["renderPositions"]])
def space(cf,cl,extra=None):
    R=cloak(cl); f=LinearNDInterpolator(R[:,:2],R[:,2]); P=ed.c.load(cf,.004)[0]
    if extra: P=np.vstack([P,ed.c.load(extra,.004)[0]])
    P=P[P[:,2]<0]; return P,P[:,2]-f(P[:,:2])
if __name__=="__main__":
    print("%-13s"%"set"+"".join("  %.2f-%.2f: least 1%% 5%% n<10"%b for b in B))
    for s in F:
        if not F[s][2]: print(s,"no cloak"); continue
        P,d=space(F[s][1],F[s][2]); ok=~np.isnan(d); P,d=P[ok],d[ok]*1000; l="%-13s"%s
        for a,b in B:
            m=(P[:,1]>=a)&(P[:,1]<b); l+="   "+("%4d %4d %4d %5d"%(d[m].min(),np.percentile(d[m],1),np.percentile(d[m],5),(d[m]<10).sum()) if m.sum()>20 else " "*20)
        print(l,flush=True)
