import os, sys; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mends")]
import bend as b,ba,ras,ed,json,os,sys,numpy as np
from PIL import Image,ImageDraw
SH=[dict(joint=15,a=[0,1.36,.078],ra=.34,b=[0,1.15,.085],rb=.34),dict(joint=1,a=[0,.98,.065],ra=.33,b=[0,.86,.065],rb=.33)]
L="lilypad steppewarden oasis copperwarden harvest snowdrift".split(); R=[]
for s in L:
    f=ed.SETS+"/%s_k2_f/cloak/shapes.json"%s; os.makedirs(os.path.dirname(f),exist_ok=True); json.dump(SH,open(f,"w")); old=os.path.dirname(ed.c.files()[s][2])+"/shapes.json"; assert [sorted(x) for x in json.load(open(f))]==[sorted(x) for x in json.load(open(old))]
for s in L:
    ov=ba.new(s); im=[]
    for p in ("run","crouch"):
        I=b.pieces(s,b.frames(b.POSES[p]),ov)
        for n,g in (("before",None),("after",ed.SETS+"/%s_k2_f/cloak/shapes.json"%s)):
            sh=b.own(s,g); c=[b.cloak(s,b.POSES[p],w,sh) for w in ("male","female")]; k=[b.cover(x,I) for x in c]; print("%-13s%-7s%-7s %.1f / %.1f"%(s,p,n,*k),flush=True); x=c[1]
            for d in ((0,.15,-1),(1,.1,-.35)): im.append(ras.see(I+[x],d,x[0].mean(0)+[0,.05,.1],1.15,300)[0])
            i=Image.fromarray(np.hstack(im[-2:])); ImageDraw.Draw(i).text((6,6),"%s %s %s"%(s,p,n),fill=(0,0,0)); im[-2:]=[np.asarray(i)]
    R.append(np.hstack(im)); Image.fromarray(np.vstack(R)).save("bend_before_after.jpg",quality=90)
