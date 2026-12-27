"""mend5.py <set ...>: the flaws seen in the game. Reads what the set wears, writes <dir>_h5_f (head pieces, collars) or <dir>_k_f (what lies under a cloak, a pelt over it). Cloaks are not touched.
stonecoil, dunesting: helm and collar go outwards behind until they hold the game's neck (the least cover of the sets that show no skin); dunesting: one more plate behind; nightglass: the hood gets an inner side;
lilypad, steppewarden, oasis: straw and belts are pressed onto the coat where the cloak lies; wolfskin: the pelt lies over the cloak's upper edge."""
import ed,json,os,sys,numpy as np,under,poke,ras
from scipy.ndimage import gaussian_filter,map_coordinates,maximum_filter
from scipy.interpolate import LinearNDInterpolator
F=ed.c.files(); L=ras.L_; Zp=-.011
sm=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))      # a may be the greater
pol=lambda X:(np.hypot(X[:,0],X[:,2]-Zp),np.arctan2(X[:,0],-(X[:,2]-Zp)))          # angle 0 = straight back
def dest(s,k,e): f=F[s][k]; return "%s/%s_%s_f/glb/%s"%(ed.SETS,L[s]["dir"],e,os.path.basename(f))
def grow(f,tris,fun,out):
    """copies of triangles added to the first primitive; fun(P,N,U)->P,N,U; tris: k x 3 numbers, turn = flipped"""
    b=open(f,"rb").read(); n=int.from_bytes(b[12:16],"little"); J=json.loads(b[20:20+n]); B=bytearray(b[28+n:]); p=next(p for nd in J["nodes"] if "mesh" in nd and "skin" in nd for p in J["meshes"][nd["mesh"]]["primitives"])
    ct={5121:"u1",5123:"<u2",5125:"<u4",5126:"<f4"}; w={"SCALAR":1,"VEC2":2,"VEC3":3,"VEC4":4}
    def get(i): a=J["accessors"][i]; v=J["bufferViews"][a["bufferView"]]; return np.frombuffer(bytes(B),ct[a["componentType"]],a["count"]*w[a["type"]],v.get("byteOffset",0)+a.get("byteOffset",0)).reshape(-1,w[a["type"]])
    def put(i,x):
        a=J["accessors"][i]; B.extend(b"\0"*(-len(B)%4)); d=x.astype(ct[a["componentType"]]).tobytes(); v={k:q for k,q in J["bufferViews"][a["bufferView"]].items() if k=="target"}; v.update(buffer=0,byteOffset=len(B),byteLength=len(d)); B.extend(d); J["bufferViews"].append(v); a["bufferView"]=len(J["bufferViews"])-1; a.pop("byteOffset",None); a["count"]=len(x)
        if "min" in a: a["min"],a["max"]=x.min(0).tolist(),x.max(0).tolist()
    at=p["attributes"]; O={k:get(i) for k,i in at.items()}; T=get(p["indices"]).reshape(-1,3).astype(np.int64)
    for tr,fn,flip in zip(tris,fun,out[1]):
        u,inv=np.unique(tr,return_inverse=True); new={k:O[k][u].copy() for k in at}; new["POSITION"],new["NORMAL"],new["TEXCOORD_0"]=fn(*(new[k].astype(float) for k in ("POSITION","NORMAL","TEXCOORD_0"))); q=inv.reshape(-1,3)+len(O["POSITION"]); T=np.vstack([T,q[:,::-1] if flip else q]); O={k:np.concatenate([O[k],new[k].astype(O[k].dtype)]) for k in at}
    assert len(O["POSITION"])<65535
    for k,i in at.items(): put(i,O[k])
    put(p["indices"],T.reshape(-1,1)); B.extend(b"\0"*(-len(B)%4)); J["buffers"][0]["byteLength"]=len(B); t=json.dumps(J,separators=(",",":")).encode(); t+=b" "*(-len(t)%4); os.makedirs(os.path.dirname(out[0]),exist_ok=True); open(out[0],"wb").write(b"glTF"+(2).to_bytes(4,"little")+(28+len(t)+len(B)).to_bytes(4,"little")+len(t).to_bytes(4,"little")+b"JSON"+t+len(B).to_bytes(4,"little")+b"BIN\0"+bytes(B))
def widen(s,HOLD=.119):
    y0,dy,NY,NA=1.47,.01,33,72; C=np.zeros((NY,NA))
    for k in (0,1): P=ed.c.load(F[s][k],.0022)[0]; r,a=pol(P); i=((P[:,1]-y0)/dy).astype(int); j=((a+np.pi)/(2*np.pi)*NA).astype(int)%NA; q=(P[:,1]>=y0)&(i<NY)&(r<.17); np.maximum.at(C,(i[q],j[q]),r[q])
    y=y0+dy*(np.arange(NY)+.5); an=(np.arange(NA)+.5)/NA*360-180; hold=np.interp(y,[1.66,1.72,1.78],[HOLD,.110,.100]); D=np.where(C>0,np.maximum(0,hold[:,None]-C),0); D=D*(1-sm(np.abs(an),78,112))[None]*sm(y,1.485,1.54)[:,None]
    D=maximum_filter(D,(3,5),mode=("nearest","wrap")); D=gaussian_filter(D,(1.3,2.5),mode=("nearest","wrap")); R=np.concatenate([D,D[:,:3]],1); print(s,"most outwards mm",round(1000*D.max(),1))
    for k in (0,1):
        g=ed.Glb(F[s][k])
        for p in g.P:
            X=p["X"]; r,a=pol(X); d=map_coordinates(R,[np.clip((X[:,1]-y0)/dy-.5,0,NY-1),((a+np.pi)/(2*np.pi)*NA-.5)%NA],order=1,mode="nearest")*(1-sm(r,.155,.21)); u=np.c_[X[:,0],np.zeros(len(X)),X[:,2]-Zp]/np.maximum(r,.02)[:,None]; p["X"]=X+u*d[:,None]
        g.save(dest(s,k,"h5"))
def plate(f):
    g=ed.Glb(f); X,N,T=g.P[0]["X"],g.P[0]["N"],g.P[0]["T"]; c=X[T].mean(1); r,a=pol(c); nr=np.einsum("ij,ij->i",N[T].mean(1),np.c_[np.sin(a),0*a,-np.cos(a)]); m=(np.abs(np.degrees(a))<62)&(c[:,1]>1.580)&(c[:,1]<1.652)&(nr>.55)&(r>.10); top=(np.abs(np.degrees(a))<50)&(c[:,1]>1.63)&(c[:,1]<1.652)&(nr>.55)&(r>.10); R=np.median(r[top]); print("plate",m.sum(),"triangles, guard's top radius",R)
    def fn(P,N,U):
        q,b=pol(P); y=1.632+(P[:,1]-1.580)*1.30; R2=np.interp(P[:,1],[1.58,1.652],[R-.005,R-.009]); wob=np.clip(q-np.interp(P[:,1],[1.58,1.652],[np.median(q[P[:,1]<1.60]),R]),-.003,.002); return np.c_[np.sin(b)*(R2+wob),y,-np.cos(b)*(R2+wob)+Zp],N,U
    p=g.P[0]; n=np.bincount(p["lab"]); q=(n[p["lab"]]<1000)&(X[:,2]<0); r,a=pol(X); k=np.minimum(1,.100/np.maximum(r,.01)); k=1-(1-k)*sm(X[:,1],1.76,1.73); p["X"][q]=np.c_[X[:,0]*k,X[:,1],(X[:,2]-Zp)*k+Zp][q]; g.save(f)      # the dark lining stays behind the new plate
    grow(f,[T[m]],[fn],(f,[False]))
def ribbons(s):
    """where the two sides of a thin ribbon have changed places, the side seen gets a face of its own, shaded as it lies"""
    f=F[s][0]; P,N,U,T=ras.geo(f)[0]; seen=np.zeros(len(T),bool); it=ras.whole(s,cloak=False); g=ed.Glb(f).P[0]; n=np.bincount(g["lab"][T[:,0]]); big=n[g["lab"][T[:,0]]]>1500
    for yaw in range(-180,180,20):
        for pit in (-20,0,20): d=np.array([np.sin(np.radians(yaw))*np.cos(np.radians(pit)),np.sin(np.radians(pit)),np.cos(np.radians(yaw))*np.cos(np.radians(pit))]); seen|=ids(it,d,(0,1.72,0),.55,900)[:len(T)]
    fn_=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]); fn_/=np.maximum(np.linalg.norm(fn_,axis=1,keepdims=True),1e-12); c=P[T].mean(1); inw=np.einsum("ij,ij->i",fn_,np.c_[c[:,0],0*c[:,0],c[:,2]-Zp])<0; seen&=inw&(c[:,1]<1.80); print(s,"ribbon faces",seen.sum(),"from big parts",(seen&big).sum())
    def fn(P_,N_,U_): o=np.c_[P_[:,0],0*P_[:,0],P_[:,2]-Zp]; o/=np.linalg.norm(o,axis=1,keepdims=True); m=np.where(np.einsum("ij,ij->i",N_,o)<0,-1,1)[:,None]; return P_+o*.0003,N_*m,U_
    grow(f,[T[seen]],[fn],(dest(s,0,"h5"),[True]))
def inner(s,part=None):
    f=F[s][0]; P,N,U,T=ras.geo(f)[0]; seen=np.zeros(len(T),bool); it=ras.whole(s,cloak=False); lab=ed.Glb(f).P[0]["lab"][T[:,0]]; n=np.bincount(lab); cloth=lab==n.argmax()
    for yaw in range(-70,71,14):
        for pit in (-30,-12,5): d=np.array([np.sin(np.radians(yaw))*np.cos(np.radians(pit)),np.sin(np.radians(pit)),np.cos(np.radians(yaw))*np.cos(np.radians(pit))]); seen|=ids(it,d,(0,1.78,0),.75,700)[:len(T)]
    _,v=np.unique(P.round(5),axis=0,return_inverse=True); v=v.ravel()
    seen&=cloth
    for _ in range(1): t=np.zeros(v.max()+1,bool); t[v[T[seen]]]=True; seen=t[v[T]].all(1)&cloth      # holes in the seen part are filled, its edge stays
    r=L[s]; tx=ras.tex("%s/%s/tex_src/%s"%(ed.SETS,r["pieces"][r["head"]][1],r["head"]))[...,:3].astype(float).sum(2); k=64; B=tx[:2048//k*k,:2048//k*k].reshape(2048//k,k,2048//k,k); me,sd=B.mean((1,3)),B.std((1,3)); face=np.zeros_like(me,bool); uu=(U%1*2048/k).astype(int); face[uu[:,1]%face.shape[0],uu[:,0]%face.shape[1]]=True; sc=np.abs(me-75)+3*sd+1e4*~face; j,i=np.unravel_index(sc.argmin(),sc.shape); print(s,"inner side",seen.sum(),"of",len(T),"triangles; dark cloth from",i,j,"brightness",me[j,i]/3,"spread",sd[j,i]/3)
    def fn(P_,N_,U_): return P_-N_*.0015,-N_,np.c_[(i+.5)*k/2048+(U_[:,0]%1-.5)*k/2048*.7,(j+.5)*k/2048+(U_[:,1]%1-.5)*k/2048*.7]
    grow(f,[T[seen]],[fn],(dest(s,0,"h5"),[True]))
def cap(s,box):
    """closes the open end of a loose part (the bone on the shoulder): a slightly rounded lid, coloured like its rim"""
    f=F[s][1]; P,N,U,T=ras.geo(f)[0]; lab=ed.Glb(f).P[0]["lab"]; c=P.copy(); _,v=np.unique(P.round(5),axis=0,return_inverse=True); v=v.ravel(); tr,fs,fl=[],[],[]
    for l in np.unique(lab):
        q=lab==l
        if q.sum()<100 or not (np.abs(P[q].mean(0)-box)<.04).all(): continue
        t=T[lab[T[:,0]]==l]; E=np.vstack([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]); k=np.sort(v[E],1); _,i,n=np.unique(k,axis=0,return_index=True,return_counts=True); E=E[i[n==1]]; pt=P[E].mean(1); far=pt[pt[:,1].argmax()]; near=np.linalg.norm(pt-far,axis=1)<.06; E=E[near]; ce=P[E].mean((0,1)); ax=ce-P[np.unique(t)].mean(0); ax/=np.linalg.norm(ax); rad=np.linalg.norm(P[E].mean(1)-ce,axis=1).mean(); um=U[E[0,0]]; x=t[np.linalg.norm(P[t[:,0]]-ce,axis=1).argmax(),0]; px=P[x].copy(); print(s,"lid: part",l,"edges",len(E),"middle",ce.round(3),"radius mm",round(1000*rad,1))
        def fn(P_,N_,U_,px=px,ce=ce,ax=ax,rad=rad,um=um): z=(np.abs(P_-px)<1e-6).all(1); P_=P_.copy(); P_[z]=ce+ax*rad*.45; e=P_-ce; N2=ax*.8+e/np.maximum(np.linalg.norm(e,axis=1,keepdims=True),1e-6)*.6; N2[z]=ax; N2/=np.linalg.norm(N2,axis=1,keepdims=True); return P_,N2,um+(U_-um)*np.where(z,0,.5)[:,None]
        tr.append(np.c_[E[:,1],E[:,0],np.full(len(E),x)]); fs.append(fn); fl.append(False)
    grow(f,tr,fs,(dest(s,1,"h5"),fl))
def ids(items,d,at,h,px):
    """triangles of the first item whose hidden back face is the first thing met"""
    d=d/np.linalg.norm(d); r=np.cross([0,1,0],d); r/=np.linalg.norm(r); up=np.cross(d,r); zb=np.full((px,px),-1e9); idb=np.full((px,px),-1); base=0; tot=sum(len(x[3]) for x in items)
    for P,N,U,T,tx in items: q=P-np.array(at); X=np.c_[(q@r)/h*px+px/2,-(q@up)/h*px+px/2,q@d]; rast(X,T,zb,idb,base); base+=len(T)
    o=np.zeros(tot,bool); u=idb[idb>=0]; b=u[u%2==1]//2; n=np.bincount(b,minlength=tot); return n>=2
import numba as nb
@nb.njit(cache=True)
def rast(X,T,zb,idb,base):
    H,W=zb.shape
    for t in range(len(T)):
        a,b,c=T[t]; ax,ay,az=X[a]; bx,by,bz=X[b]; cx,cy,cz=X[c]; d=(bx-ax)*(cy-ay)-(cx-ax)*(by-ay)
        if abs(d)<1e-12: continue
        for y in range(max(0,int(np.ceil(min(ay,by,cy)))),min(H-1,int(np.floor(max(ay,by,cy))))+1):
            for x in range(max(0,int(np.ceil(min(ax,bx,cx)))),min(W-1,int(np.floor(max(ax,bx,cx))))+1):
                w1=((x-ax)*(cy-ay)-(cx-ax)*(y-ay))/d; w2=((bx-ax)*(y-ay)-(x-ax)*(by-ay))/d; w0=1-w1-w2
                if w0<0 or w1<0 or w2<0: continue
                z=w0*az+w1*bz+w2*cz
                if z>zb[y,x]: zb[y,x]=z; idb[y,x]=(base+t)*2+(1 if d>0 else 0)
def press(s,keep,soft=.06):
    R=under.cloak(F[s][2]); top=R[:,1].max(); ys=np.linspace(R[:,1].min(),top,24); half=np.array([np.abs(R[np.abs(R[:,1]-y)<.05][:,0]).max() for y in ys]); g=ed.Glb(F[s][1]); most=0
    for p in g.P:
        X=p["X"]; o=poke.out(X); w=sm(-X[:,2],-.025,.012)*sm(top-X[:,1],.0,.035)*(1-sm(np.abs(X[:,0])-np.interp(X[:,1],ys,half),.03,.09))*sm(X[:,1],ys[0]-.09,ys[0]-.02); want=np.where(o>keep,keep+(o-keep)*soft,o); Y=X.copy()
        for _ in range(6):      # inwards along the trunk's own steepest way
            t=poke.out(Y,False); e=.001; G=np.stack([(poke.out(Y+np.eye(3)[i]*e,False)-t)/e for i in (0,1,2)],1); G[:,1]=0; G/=np.maximum(np.linalg.norm(G,axis=1,keepdims=True),.3); Y=Y-G*(np.maximum(o-want,0)/6)[:,None]
        p["X"]=X+(Y-X)*w[:,None]; most=max(most,np.linalg.norm(p["X"]-X,axis=1).max())
    print(s,"pressed in, most mm",round(1000*most,1)); g.save(dest(s,1,"k"))
def pelt(s,room=.022):
    R=under.cloak(F[s][2]); f=LinearNDInterpolator(R[:,:2],R[:,2]); g=ed.Glb(F[s][0]); top=R[:,1].max()
    for p in g.P:
        X=p["X"]; z=f(np.c_[np.clip(X[:,0],-.16,.16),np.minimum(X[:,1],top-.004)]); d=np.where(np.isnan(z),0,X[:,2]-(np.nan_to_num(z)-room)); w=(X[:,2]<-.05)*(1-sm(np.abs(X[:,0]),.15,.24))*(1-sm(X[:,1],top+.01,top+.10)); p["d"]=d; p["w"]=w
    a=np.concatenate([p["d"][p["w"]>.9] for p in g.P])*1000; print(s,"pelt inside cloak+room: share",round((a>0).mean(),2),"mm 50/95/most",np.percentile(a,[50,95,100]).round())
    # as a whole for each place, so that the layers of fur keep their order: the outermost fur decides
    P=ed.c.load(F[s][0],.003)[0]; m=(P[:,2]<-.05); P=P[m]; z=f(np.c_[np.clip(P[:,0],-.16,.16),np.minimum(P[:,1],top-.004)]); c=.015; nx,ny=40,40; i=((P[:,0]+.30)/c).astype(int); j=((P[:,1]-1.20)/c).astype(int); q=(i>=0)&(i<nx)&(j>=0)&(j<ny)&~np.isnan(z); O=np.full((nx,ny),9.); np.minimum.at(O,(i[q],j[q]),(P[:,2]-(z-room))[q]); D=np.where(O<9,np.maximum(O,0),0); D=gaussian_filter(maximum_filter(np.where(D<.045,D,0),5),1.6); most=0
    for p in g.P: X=p["X"]; d=map_coordinates(D,[(X[:,0]+.30)/c-.5,(X[:,1]-1.20)/c-.5],order=1,mode="nearest")*p["w"]; p["X"]=X-np.c_[0*d,0*d,d]; most=max(most,d.max())
    print("   pelt outwards, most mm",round(1000*most,1)); g.save(dest(s,0,"k"))
if __name__=="__main__":
    for s in sys.argv[1:]:
        if s in ("stonecoil","dunesting"): widen(s)
        if s=="dunesting": plate(dest(s,0,"h5"))
        if s=="nightglass": inner(s)
        if s=="moonjelly": ribbons(s)
        if s=="tuskreaver": cap(s,(.402,1.466,-.10))
        if s in ("steppewarden","oasis","copperwarden","snowdrift"): press(s,.024)
        if s=="lilypad": press(s,.024)
        if s=="wolfskin": pelt(s)
