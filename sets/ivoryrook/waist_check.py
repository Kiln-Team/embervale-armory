"""python ivoryrook/waist_check.py [pose ...] (STATE=<finished set>): the waist in poses whose spine bends as far as the game's sneak and deep crouch (off the pictures of shape4/game: the old chest stands 6 to 8 cm open behind here
as there; stance.py's crouch has a straight spine and shows nothing). Rays from all sides, level with the belt and from 20 degrees above and below, at the bands between breastplate and skirt: undershirt met first or nothing at all = open (not when the ray began behind another plate, where nobody can look from); only what lies between 1.045 and 1.18 m at rest counts, slanting rays only above the belt's middle, and from below only behind and at the sides (in front they come up through the skirt's own slit and between its raised plates, where the legs would be, which are not in this model);
open = the tallest such place, in millimetres up the bent waist; inner sides (the rings pushed together in front, under the breastplate) are counted apart. The spine: joints 11 to 15; the poses with 13 have all of the bend in one joint, the worst case."""
import os,sys,numpy as np
from scipy.spatial import cKDTree
ME=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[ME,ME+"/../unlithour"]
import stance as st, clothsim as cs
POSES={k:st.P_[k] for k in ("stand","idle","fight","block","run","runlow","sneak","sneak13","deep","deep13","bow","twist","lean","leanback")}
from waist import share
def ray(O,D,V,T):
    A,B,C=V[T[:,0]],V[T[:,1]],V[T[:,2]]; e1,e2=B-A,C-A; n=np.cross(e1,e2); t_=np.full(len(O),9.); k_=np.full(len(O),-1); face=np.zeros(len(O))
    for s in range(0,len(O),200):
        o,d=O[s:s+200,None],D[s:s+200,None]; h=np.cross(d,e2[None]); a=(e1[None]*h).sum(-1); a=np.where(abs(a)<1e-13,1e-13,a); q=o-A[None]; u=(q*h).sum(-1)/a; r=np.cross(q,e1[None]); v=(d*r).sum(-1)/a; t=(e2[None]*r).sum(-1)/a; t=np.where((u>=0)&(v>=0)&(u+v<=1)&(t>1e-4),t,9.); i=t.argmin(1); t_[s:s+200]=t[np.arange(len(i)),i]; k_[s:s+200]=np.where(t.min(1)<9,i,-1); face[s:s+200]=(n[i]*D[s:s+200]).sum(1)
    return t_,k_,face
def kinds(fem):
    """the kind of every point, off the rough chest's old picture places: undershirt or not"""
    import json,struct; f=ME+("/fem" if fem else "")+"/glb/chest_rigged.glb"; b=open(f,"rb").read(); n=struct.unpack("<I",b[12:16])[0]; j=json.loads(b[20:20+n]); B=b[28+n:]; P,U=[],[]
    for m in j["meshes"]:
        for p in m["primitives"]:
            if "JOINTS_0" not in p["attributes"]: continue
            for a,k,o in (("POSITION",3,P),("TEXCOORD_0",2,U)): c=j["accessors"][p["attributes"][a]]; v=j["bufferViews"][c["bufferView"]]; o.append(np.frombuffer(B,np.float32,c["count"]*k,v.get("byteOffset",0)+c.get("byteOffset",0)).reshape(-1,k))
    P,U=map(np.concatenate,(P,U)); u,v=U[:,0],1-U[:,1]; import layout; pl=layout.of("chest"); K=np.zeros(len(P),int)
    for n_,q in (("TORSO",1),("SLEEVE_L",1),("SLEEVE_R",1),("S3",2),("S1",3),("M1",4),("M2",5),("COP",6),("PEARL",6),("S2",6),("S5",6)): r=pl[n_]; K[(u>r[0]-.004)&(u<r[2]+.004)&(v>r[1]-.004)&(v<r[3]+.004)]=q
    return cKDTree(np.stack([P[:,0],-P[:,2],P[:,1]],1)),K
def main(want):
    for fem in (0,1):
        P,F,J,W=st.glb("chest_fem" if fem else "chest"); tr,K=kinds(fem); d,i=tr.query(P); kd=np.where(d<.0005,K[i],2);      # what waist.py laid under is leather
        fk=np.median(kd[F],axis=1)
        c=P[F].mean(1); arm=(W*(J>=40)).sum(1); near=np.all((P[F][...,2]>.86)&(P[F][...,2]<1.46),axis=1)&(arm[F].max(1)<.3); T,k_=F[near],fk[near]; a=np.radians(np.arange(1.3,360,9)); z=np.arange(1.055,1.171,.004); A,Zz=(q.ravel() for q in np.meshgrid(a,z)); R=.30; O=np.stack([R*np.sin(A),.02+R*np.cos(A),Zz],1); w=share(Zz); w=np.where(Zz<1.098,.25,w)      # a=0: behind
        for n in want or POSES:
            M=cs.mats(POSES[n]); q=st.bend(P,J,W,M); line="%-9s %-6s"%(n,"female" if fem else "male")
            C=np.einsum("nab,nb->na",M[1][None]*(1-w)[:,None,None]+M[13][None]*w[:,None,None],np.c_[O,np.ones(len(O))])[:,:3]; I=np.einsum("nab,nb->na",M[1][None]*(1-w)[:,None,None]+M[13][None]*w[:,None,None],np.c_[np.stack([0*A,0*A+.02,Zz],1),np.ones(len(O))])[:,:3]; up_=(M[13]@np.r_[0,0,1,0])[:3]*w[:,None]+(M[1]@np.r_[0,0,1,0])[:3]*(1-w)[:,None]; C0=C; tot=[0,0,0]; BB=np.zeros(3)
            for tilt in (0,-20,20):
                C=C0+up_*R*np.tan(np.radians(tilt)); D=I-C; I2=I+up_*.17*np.tan(np.radians(tilt)); D=I2-C; D/=np.linalg.norm(D,axis=1)[:,None]
                t,h,fa=ray(C,D,q,T); kk=np.where(h>=0,k_[h],-1); rz=np.where(h>=0,P[T[h]][...,2].mean(1),1.1); here=(rz>1.045)&(rz<1.18); here&=(tilt==0)|((Zz>1.075)&((tilt>0)|(np.cos(A)>-.17))); hole=((h<0)|(t>R/np.cos(np.radians(tilt))))&here; shirt=(~hole)&(kk<2)&here; inner=(~hole)&(~shirt)&(fa>0)&(kk!=6)&here; f_=np.flatnonzero(hole|shirt|inner); cov=np.zeros(len(O),bool); cov[f_]=ray(C[f_],-D[f_],q,T)[0]<.6 if len(f_) else False; hole&=~cov; shirt&=~cov; inner&=~cov; bad=(hole|shirt).reshape(len(z),len(a)); pts=(C+D*np.minimum(t,R)[:,None]).reshape(len(z),len(a),3)
                # the tallest opening, up the body, in one direction: length along the bent waist's skin
                skin=np.einsum("nab,nb->na",M[1][None]*(1-w)[:,None,None]+M[13][None]*w[:,None,None],np.c_[np.stack([.18*np.sin(A),.02+.165*np.cos(A),Zz],1),np.ones(len(O))])[:,:3].reshape(len(z),len(a),3); st_=np.r_[np.linalg.norm(np.diff(skin,axis=0),axis=2),np.zeros((1,len(a)))]; best=np.zeros(len(a)); cur=np.zeros(len(a))
                for r in range(len(z)): cur=np.where(bad[r],cur+st_[r],0); best=np.maximum(best,cur)
                g=np.degrees(a); g=np.where(g>180,g-360,g); B=[best[abs(g)<=45].max(),best[(abs(g)>45)&(abs(g)<135)].max(),best[abs(g)>=135].max()]
                BB=np.maximum(BB,B); tot[0]+=shirt.sum(); tot[1]+=hole.sum(); tot[2]+=inner.sum()
            print(line+" open behind %5.1f side %5.1f front %5.1f mm | rays on shirt %4d, on nothing %3d, on the inner side of a plate or ring %4d, of %d"%(*[1000*b for b in BB],*tot,3*len(O)),flush=True)
if __name__=="__main__": main(sys.argv[1:])
