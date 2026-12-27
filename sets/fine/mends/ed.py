"""ed.py: read a rigged glb, move its points, write it back; only positions (and normals on request) change"""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")); import gear_paths  # noqa: E402
import json,struct,sys,os; sys.path.insert(0,(gear_paths.ROOT + '/sets/fine')); import numpy as np, clearance as c
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
SETS=(gear_paths.ROOT + "/sets")
class Glb:
    def __init__(g,f):
        g.b=b=bytearray(open(f,"rb").read()); g.n=n=struct.unpack_from("<I",b,12)[0]; g.J=J=json.loads(b[20:20+n]); base=28+n; g.P=[]; done=set(); first=0
        for nd in J["nodes"]:
            if "mesh" not in nd or "skin" not in nd: continue
            nm=[J["nodes"][k]["name"].split("_")[0] for k in J["skins"][nd["skin"]]["joints"]]
            for p in J["meshes"][nd["mesh"]]["primitives"]:
                at=p["attributes"]; i=at["POSITION"]
                if i in done: continue
                done.add(i)
                def acc(k,cols):
                    a=J["accessors"][k]; v=J["bufferViews"][a["bufferView"]]; o=base+v.get("byteOffset",0)+a.get("byteOffset",0); t={5121:"u1",5123:"<u2",5125:"<u4",5126:"<f4"}[a["componentType"]]; assert v.get("byteStride",np.dtype(t).itemsize*cols)==np.dtype(t).itemsize*cols; return np.frombuffer(b,t,a["count"]*cols,o).reshape(-1,cols).copy(),o,a
                X,o,A=acc(i,3); N,no,_=acc(at["NORMAL"],3); W=acc(at["WEIGHTS_0"],4)[0].astype(float); W/=W.sum(1,keepdims=True); Jn=acc(at["JOINTS_0"],4)[0]; T=acc(p["indices"],1)[0].ravel().astype(np.int64).reshape(-1,3); X=X.astype(float)
                _,s=np.unique(X.round(5),axis=0,return_inverse=True); s=s.ravel(); Q=s[T]; k=s.max()+1; lab=connected_components(coo_matrix((np.ones(2*len(Q)),(np.r_[Q[:,0],Q[:,1]],np.r_[Q[:,1],Q[:,2]])),(k,k)),False)[1][s]
                h=(W*np.array([x=="j017" for x in nm])[Jn]).sum(1); g.P.append(dict(X=X,X0=X.copy(),N=N.astype(float),o=o,no=no,A=A,T=T,lab=lab+first,h=h)); first+=lab.max()+1
    def all(g,k): return np.concatenate([p[k] for p in g.P])
    def save(g,f,normals=True):
        for p in g.P:
            m=np.abs(p["X"]-p["X0"]).max(1)>1e-6; Q=np.where(m[:,None],p["X"],p["X0"]).astype(np.float32)
            if normals and m.any():      # the shape's own shading turns with the faces that turned
                def fn(X):
                    E=X[p["T"]]; w=np.cross(E[:,1]-E[:,0],E[:,2]-E[:,0]); _,s=np.unique(p["X0"].round(5),axis=0,return_inverse=True); s=s.ravel(); key=s; o=np.zeros((len(X),3)); [np.add.at(o,p["T"][:,j],w) for j in range(3)]; return o/np.maximum(np.linalg.norm(o,axis=1,keepdims=True),1e-15)
                a,z=fn(p["X0"]),fn(p["X"]); N=p["N"]+(z-a); l=np.linalg.norm(N,axis=1,keepdims=True); ok=m&(l[:,0]>.3); p["N"][ok]=(N/np.maximum(l,1e-9))[ok]; N=p["N"].astype(np.float32); g.b[p["no"]:p["no"]+N.nbytes]=N.tobytes()
            g.b[p["o"]:p["o"]+Q.nbytes]=Q.tobytes(); p["A"]["min"],p["A"]["max"]=Q.min(0).tolist(),Q.max(0).tolist()
        t=json.dumps(g.J,separators=(",",":")).encode(); t+=b" "*(-len(t)%4); rest=bytes(g.b[20+g.n:]); os.makedirs(os.path.dirname(f),exist_ok=True); open(f,"wb").write(struct.pack("<4sIIII",b"glTF",2,20+len(t)+len(rest),len(t),0x4E4F534A)+t+rest)
