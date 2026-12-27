"""ras.py: textured z-buffer views of glb pieces, back faces left out as in the game; no Blender. see(items, view dir (from the figure to the eye), middle, height in m, px) -> picture, share of pixels where a hidden back face is the first thing met"""
import ed,json,os,sys,numpy as np,numba as nb
from PIL import Image
_t={}
def tex(d,px=2048):
    if d not in _t:
        f=d+"/base_color.png"; _t[d]=np.asarray(Image.open(f).convert("RGBA").resize((px,px),Image.BILINEAR)) if os.path.exists(f) else np.full((4,4,4),120,np.uint8)
    return _t[d]
def geo(f):
    b=open(f,"rb").read(); n=int.from_bytes(b[12:16],"little"); J=json.loads(b[20:20+n]); B=b[28+n:]; o=[]
    def acc(i):
        a=J["accessors"][i]; v=J["bufferViews"][a["bufferView"]]; t={5121:"u1",5123:"<u2",5125:"<u4",5126:"<f4"}[a["componentType"]]; c={"SCALAR":1,"VEC2":2,"VEC3":3,"VEC4":4}[a["type"]]; return np.frombuffer(B,t,a["count"]*c,v.get("byteOffset",0)+a.get("byteOffset",0)).reshape(-1,c)
    for nd in J["nodes"]:
        if "mesh" in nd and "skin" in nd:
            for p in J["meshes"][nd["mesh"]]["primitives"]: a=p["attributes"]; o.append((acc(a["POSITION"]).astype(float),acc(a["NORMAL"]).astype(float),acc(a["TEXCOORD_0"]).astype(float),acc(p["indices"]).ravel().astype(np.int64).reshape(-1,3)))
    return o
@nb.njit(cache=True)
def fill(X,N,U,T,tx,L,img,zb,zb2,cull,k):
    H,W=zb.shape; th,tw=tx.shape[:2]
    for t in range(len(T)):
        a,b,c=T[t]; ax,ay,az=X[a]; bx,by,bz=X[b]; cx,cy,cz=X[c]; d=(bx-ax)*(cy-ay)-(cx-ax)*(by-ay)
        if abs(d)<1e-12: continue
        back=d>0
        for y in range(max(0,int(np.ceil(min(ay,by,cy)))),min(H-1,int(np.floor(max(ay,by,cy))))+1):
            for x in range(max(0,int(np.ceil(min(ax,bx,cx)))),min(W-1,int(np.floor(max(ax,bx,cx))))+1):
                w1=((x-ax)*(cy-ay)-(cx-ax)*(y-ay))/d; w2=((bx-ax)*(y-ay)-(x-ax)*(by-ay))/d; w0=1-w1-w2
                if w0<0 or w1<0 or w2<0: continue
                z=w0*az+w1*bz+w2*cz; u=w0*U[a,0]+w1*U[b,0]+w2*U[c,0]; v=w0*U[a,1]+w1*U[b,1]+w2*U[c,1]; q=tx[int((v%1)*th)%th,int((u%1)*tw)%tw]
                if q[3]<110: continue
                if back and cull:
                    if z>zb2[y,x]: zb2[y,x]=z
                    continue
                if z<=zb[y,x]: continue
                zb[y,x]=z; n=0.
                for j in range(3): n+=(w0*N[a,j]+w1*N[b,j]+w2*N[c,j])*L[j]
                if back: n=-n
                s=.42+.75*max(0.,n)
                for j in range(3): img[y,x,j]=min(255.,q[j]*s*1.25+6)
def see(items,d,at,h,px,cull=True,bg=(150,180,215)):
    d=np.array(d,float); d/=np.linalg.norm(d); r=np.cross([0,1,0],d); r/=np.linalg.norm(r); up=np.cross(d,r); at=np.array(at,float); img=np.empty((px,px,3)); img[:]=bg; zb=np.full((px,px),-1e9); zb2=zb.copy(); L=d+.5*up-.45*r; L/=np.linalg.norm(L)
    for P,N,U,T,tx in items: q=P-at; X=np.c_[(q@r)/h*px+px/2,-(q@up)/h*px+px/2,q@d]; fill(X,N,U,T,tx,L,img,zb,zb2,cull,0)
    return img.astype(np.uint8),zb2>zb+1e-4
def cloakitem(cl,td):
    m=json.load(open(cl))["meshes"][0]; P=np.array([[-p["x"],p["y"],p["z"]] for p in m["renderPositions"]]); U=np.array([[p["x"],p["y"]] for p in m["renderUvs"]]); t=m["renderTriangles"]; T=np.array(t if not isinstance(t[0],dict) else [list(q.values()) for q in t]).reshape(-1,3); N=np.zeros_like(P); n=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]); [np.add.at(N,T[:,j],n) for j in range(3)]; N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9); s=np.where(N[:,2:]>0,-1,1); return (P,N*s,U,np.vstack([T,T[:,::-1]]),tex(td))
L_={r["key"]:r for r in json.load(open(os.path.dirname(os.path.abspath(__file__))+"/ov_list.json"))}
def whole(s,over={},cloak=True):
    r=L_[s]; o=[]
    for k,(d,t) in r["pieces"].items():
        f=over.get("head" if k==r["head"] else k,"%s/%s/glb/%s_rigged.glb"%(ed.SETS,d,k)); o+=[g+(tex("%s/%s/tex_src/%s"%(ed.SETS,t,k)),) for g in geo(f)]
    if cloak: o.append(cloakitem(ed.c.files()[s][2],"%s/%s/tex_src/cloak"%(ed.SETS,r["cloak_tex"])))
    return o
