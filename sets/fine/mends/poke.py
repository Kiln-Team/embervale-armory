"""poke.py [set|name=chest.glb ...]: how far the chest's back stands out of the shapes the game's cloth lies on (sets/cloak_trial/work/body_colliders.json), under the cloak; mm"""
import ed,json,numpy as np,sys,under
B=json.load(open(ed.SETS+"/cloak_trial/work/body_colliders.json"))
def cap(q,a,ra,b,rb): a,b=np.array(a),np.array(b); k=np.clip(((q-a)@(b-a))/max(1e-9,(b-a)@(b-a)),0,1); return np.linalg.norm(q-(a+(b-a)*k[:,None]),axis=1)-(ra+(rb-ra)*k)
def out(P,arms=True): q=P*[-1,1,1]; return np.max([np.min([np.linalg.norm(q-np.array(s[0]),axis=1)-s[1] for s in c["spheres"]]+[cap(q,*s) for s in c["capsules"] if arms or abs(s[2][0])<.3],axis=0) for c in B.values()],axis=0)      # the slimmer body
def pts(s,cf=None):
    cf=cf or under.F[s][1]; P,d=under.space(cf,under.F[s][2]); m=~np.isnan(d); return P[m],d[m]*1000,out(P[m])*1000
if __name__=="__main__":
    J=[a.split("=") if "=" in a else [a] for a in sys.argv[1:]] or [[s] for s in under.F]; print("stands out of the body shapes (mm): 95% 99% most, by height"); print("%-13s"%""+"".join("   %.2f-%.2f      "%b for b in under.B))
    for a in J:
        P,d,o=pts(*a); print("%-13s"%a[0]+"".join("   "+("%4d %4d %4d  "%(np.percentile(o[m],95),np.percentile(o[m],99),o[m].max()) if m.sum()>20 else " "*16) for m in ((P[:,1]>=x)&(P[:,1]<y) for x,y in under.B)),flush=True)
