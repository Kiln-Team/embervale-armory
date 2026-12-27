"""bend.py: the cloak as the game's cloth on a bent body. The pieces are skinned to a pose (lean about the across axis, spread over the spine), the cloak is simulated (its own fabric's lengths, tethers, pins, gravity)
against the body's shared shapes and the cloak's own (cloak/shapes.json), each moved with its joint; then seen from behind: how much of the cloak is covered by what should lie under it. Frame: as the glb (x mirrored to the game)."""
import os, sys; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mends")]
import ras,ed,ba,json,os,sys,numpy as np,numba as nb,mend5 as m
from PIL import Image
GEAR=os.path.dirname(ed.SETS); H=json.load(open(GEAR+"/export_2026-12-22/models/armor_w_ear_tank_01_chest.hierarchy.json")); NM,PA=H["jointNames"],H["jointParentIndices"]
def piv(i): t=H["skinToJointMatrices"][i]; R=np.array([[t["rot"][a][b] for b in "xyz"] for a in "xyz"]); p=np.array([t["pos"][b] for b in "xyz"]); a,b=-R@p,-R.T@p; return a if a[1]>b[1] else b
PV=np.array([piv(i) for i in range(102)]); SP=[1,10,11,12,13,14,15]
POSES={"stand":{},"run":{1:14,10:0,11:5,12:5,13:5,14:5,15:4},"crouch":{1:8,10:0,11:4,12:4,13:4,14:4,15:4},"deep":{1:20,10:0,11:7,12:7,13:7,14:7,15:6}}
def rx(a): c,s=np.cos(np.radians(a)),np.sin(np.radians(a)); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def frames(pose):
    A=np.zeros((102,3,4))
    for i in range(102):
        R=rx(pose.get(i,0)); p=PV[i]*[-1,1,1]; L=np.c_[R,p-R@p]
        if i in (2,6): L=np.c_[rx(-pose.get(1,0)),p-rx(-pose.get(1,0))@p]          # the legs stay upright
        q=PA[i]; A[i]=L if q>=102 else np.c_[A[q][:,:3]@L[:,:3],A[q][:,:3]@L[:,3]+A[q][:,3]]
    return A
def skin(P,J,W,A,N=None):
    M=np.einsum("ij,ijkl->ikl",W,A[J]); Q=np.einsum("ikl,il->ik",M[:,:,:3],P)+M[:,:,3]; return Q if N is None else (Q,np.einsum("ikl,il->ik",M[:,:,:3],N))
def joints(f):
    """the skeleton's numbers and shares of a glb's points, primitive by primitive"""
    b=open(f,"rb").read(); n=int.from_bytes(b[12:16],"little"); J=json.loads(b[20:20+n]); B=b[28+n:]; o=[]
    def acc(i): a=J["accessors"][i]; v=J["bufferViews"][a["bufferView"]]; t={5121:"u1",5123:"<u2",5126:"<f4"}[a["componentType"]]; return np.frombuffer(B,t,a["count"]*4,v.get("byteOffset",0)+a.get("byteOffset",0)).reshape(-1,4)
    for nd in J["nodes"]:
        if "mesh" in nd and "skin" in nd:
            k=np.array([int(J["nodes"][x]["name"].split("_")[0][1:]) for x in J["skins"][nd["skin"]]["joints"]])
            for p in J["meshes"][nd["mesh"]]["primitives"]: a=p["attributes"]; w=acc(a["WEIGHTS_0"]).astype(float); o.append((k[acc(a["JOINTS_0"]).astype(int)],w/np.maximum(w.sum(1,keepdims=True),1e-9)))
    return o
def body(who):
    """the game's shared shapes with the joint each hangs on (by place)"""
    c=ed.json.load(open(ed.SETS+"/cloak_trial/work/body_colliders.json"))[who]; o=[]
    for a,ra,b,rb in [(s[0],s[1],s[0],s[1]) for s in c["spheres"]]+c["capsules"]:
        a,b=np.array(a)*[-1,1,1],np.array(b)*[-1,1,1]; mid=(a+b)/2; side=abs(mid[0])
        if mid[1]>1.6: j=17
        elif mid[1]<.85: j=(2 if (PV[2][0]*-1)*mid[0]>0 else 6) if side>.03 else 1
        elif side>.15: j=40 if (PV[40][0]*-1)*mid[0]>0 else 70
        else: j=min(SP,key=lambda k:abs(PV[k][1]-mid[1]+.03))
        o.append((j,a,ra,b,rb))
    return o
def own(s,f=None):
    return [(x["joint"],np.array(x["a"])*[-1,1,1],x["ra"],np.array(x["b"])*[-1,1,1],x["rb"]) for x in json.load(open(f or os.path.dirname(ed.c.files()[s][2])+"/shapes.json"))]
@nb.njit(cache=True)
def sim(P,V,fix,E,L,an,tl,C0,R0,C1,R1,steps,it,fr):
    dt=1/240.
    for st in range(steps):
        O=P.copy()
        for i in range(len(P)):
            if fix[i]: continue
            for k in range(3): V[i,k]*=.9975
            V[i,1]-=9.81*dt
            for k in range(3): P[i,k]+=V[i,k]*dt
        for q in range(it):
            for e in range(len(E)):
                a,b=E[e]; d=P[b]-P[a]; l=np.sqrt((d*d).sum()); wa=0. if fix[a] else 1.; wb=0. if fix[b] else 1.
                if l<1e-9 or wa+wb==0: continue
                g=.7*(l-L[e])/l/(wa+wb)
                for k in range(3): P[a,k]+=wa*g*d[k]; P[b,k]-=wb*g*d[k]
            for i in range(len(P)):
                if fix[i]: continue
                d=P[i]-P[an[i]]; l=np.sqrt((d*d).sum())
                if l>tl[i] and l>1e-9:
                    for k in range(3): P[i,k]-=d[k]*(l-tl[i])/l
                for c in range(len(C0)):
                    ab=C1[c]-C0[c]; n=(ab*ab).sum(); t=0. if n<1e-9 else min(1.,max(0.,((P[i]-C0[c])*ab).sum()/n)); w=P[i]-(C0[c]+ab*t); l=np.sqrt((w*w).sum()); r=R0[c]+(R1[c]-R0[c])*t
                    if l<r and l>1e-9:
                        for k in range(3): P[i,k]+=w[k]/l*(r-l); P[i,k]-=fr*.25*(P[i,k]-O[i,k])
        for i in range(len(P)):
            for k in range(3): V[i,k]=(P[i,k]-O[i,k])/dt
    return P
def cloak(s,pose,who,shapes,steps=720,slim=0.):
    """leans over in one second (30 small steps), then settles; slim: all shapes this much thinner (m), to be stricter"""
    f=ed.c.files()[s][2]; g=json.load(open(f))["meshes"][0]; v=lambda L: np.array([[p["x"],p["y"],p["z"]] for p in L]); X=v(g["simulationPositions"])*[-1,1,1]; J=np.array([p["jointIndices"] for p in g["simulationSkinningData"]]); W=np.array([p["jointWeights"] for p in g["simulationSkinningData"]],float); W/=W.sum(1,keepdims=True)
    fb=g["fabric"]; E=np.array(fb["indices"]).reshape(-1,2); L=np.array(fb["restValues"]); an=np.array(fb["anchors"]); tl=np.array(fb["tetherLengths"]); fix=np.array(g["simulationInvMasses"])==0; B=body(who)+shapes; t=lambda j,p,A: A[j][:,:3]@p+A[j][:,3]
    n=len(X); V=np.zeros((n,3)); P=None; r0,r1=np.array([float(x[2])-slim for x in B]),np.array([float(x[4])-slim for x in B])
    for k in range(31):
        A=frames({q:a*k/30 for q,a in pose.items()}); S=skin(X,J,W,A); P=S.copy() if P is None else np.where(fix[:,None],S,P); P=sim(P,V,fix,E,L,an[:n],tl[:n],np.array([t(b[0],b[1],A) for b in B]),r0,np.array([t(b[0],b[3],A) for b in B]),r1,8 if k<30 else steps-240,4,.3)
    r=ras.L_[s]; i=np.array(g["renderSimulationVertexIndices"]); K=ras.cloakitem(f,"%s/%s/tex_src/cloak"%(ed.SETS,r["cloak_tex"])); T=K[3][:len(K[3])//2]; Q=P[i]; N=np.zeros_like(Q); c=np.cross(Q[T[:,1]]-Q[T[:,0]],Q[T[:,2]]-Q[T[:,0]]); [np.add.at(N,T[:,k],c) for k in range(3)]; N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9); N*=np.where(N[:,2:]>0,-1,1); return (Q,N,K[2],K[3],K[4])
def pieces(s,A,over={}):
    r=ras.L_[s]; o=[]
    for k,(d,t) in r["pieces"].items():
        f=over.get("head" if k==r["head"] else k,"%s/%s/glb/%s_rigged.glb"%(ed.SETS,d,k))
        for (P,N,U,T),(J,W) in zip(ras.geo(f),joints(f)): Q,M=skin(P,J,W,A,N); o.append((Q,M,U,T,ras.tex("%s/%s/tex_src/%s"%(ed.SETS,t,k))))
    return o
def cover(c,I,d=(0,.15,-1),px=600,h=1.3):
    """share of the cloak, seen from behind, that something else covers; arms left out: only within its middle"""
    d=np.array(d,float); d/=np.linalg.norm(d); r=np.cross([0,1,0],d); r/=np.linalg.norm(r); up=np.cross(d,r); at=c[0].mean(0); a=[]
    for it in ([c],[c]+I):
        zb=np.full((px,px),-1e9); idb=np.full((px,px),-1); base=0
        for P,N,U,T,tx in it: q=P-at; m.rast(np.c_[(q@r)/h*px+px/2,-(q@up)/h*px+px/2,q@d],T,zb,idb,base); base+=len(T)
        a.append(idb)
    k=np.zeros((px,px),bool); w=int(.20/h*px); k[:,px//2-w:px//2+w]=True; u=(a[0]>=0)&k; o=u&(a[1]//2>=len(c[3])); y=np.where(o)[0]; return round(100*o.sum()/max(1,u.sum()),1)
def run(s,shapes=None,over=None,poses=("stand","crouch","run"),who=("male","female"),pic=None,px=420,slim=0.):
    shapes=own(s) if shapes is None else shapes; over=ba.new(s) if over is None else over; o={}; im=[]
    for p in poses:
        A=frames(POSES[p]); I=pieces(s,A,over)
        for w in who:
            c=cloak(s,POSES[p],w,shapes,slim=slim); o[p,w]=cover(c,I)
            if pic and w==who[0]: at=c[0].mean(0)+[0,.05,.1]; im.append(np.vstack([ras.see(I+[c],d,at,1.35,px)[0] for d in pic]))
    return o,(np.hstack(im) if im else None)
if __name__=="__main__":
    slim=float(os.environ.get("SLIM","0"))/1000; P=[]; print("slim mm",slim*1000,"\n%-13s"%"set"+"".join("%16s"%p for p in ("stand m/f","crouch","run")))
    for s in sys.argv[1:]:
        o,i=run(s,pic=((0,.15,-1),(1,.1,-.25)),px=300,slim=slim); P.append(i); print("%-13s"%s+"".join("%16s"%("%.1f / %.1f"%(o[p,"male"],o[p,"female"])) for p in ("stand","crouch","run")),flush=True)
    Image.fromarray(np.vstack(P)).save("necks/bend.jpg",quality=90)
