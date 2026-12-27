import ras,mend5 as m,os,sys,numpy as np; from PIL import Image
def new(s):
    o={}
    for k,n in ((0,"head"),(1,"chest")):
        for e in ("h5","k"):
            f=m.dest(s,k,e)
            if os.path.exists(f): o[n]=f
    return o
def pair(s,d,at,h,px=500):
    a=[ras.see(ras.whole(s,o),d,at,h,px) for o in ({},new(s))]; return np.vstack([x[0] for x in a]),[round(100*x[1].mean(),2) for x in a]
if __name__=="__main__":
    V=[("stonecoil",(0,.15,-1),(0,1.62,0),.6),("stonecoil",(1,.1,-.5),(0,1.62,0),.6),("dunesting",(0,.15,-1),(0,1.65,0),.6),("dunesting",(1,.1,-.5),(0,1.65,0),.6),("nightglass",(.35,.1,1),(0,1.75,0),.75),("wolfskin",(0,.15,-1),(0,1.4,0),.8),("wolfskin",(1,.1,-.4),(0,1.4,0),.8)]
    o=[]
    for v in V: i,b=pair(*v); print(v[0],b); o.append(i)
    Image.fromarray(np.hstack(o)).save("necks/ba.png")
