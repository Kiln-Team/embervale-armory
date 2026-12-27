import os, sys; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mends")]
import bend as b,ba,sys,numpy as np
from PIL import Image
import ras
S=lambda u0,u1,l0,l1,r=.34,q=.33: [(15,np.array([0,1.36,u0+r]),r,np.array([0,1.15,u1+r]),r),(1,np.array([0,.98,l0+q]),q,np.array([0,.86,l1+q]),q)]
C={"now":None,"mid":S(-.250,-.245,-.245,-.245),"high":S(-.262,-.255,-.265,-.265),"combat":S(-.275,-.265,-.290,-.310)}
if __name__=="__main__":
    slim=float(sys.argv[1])/1000
    for s in sys.argv[2:]:
        ov=ba.new(s); im=[]
        for p in ("stand","crouch","run"):
            I=b.pieces(s,b.frames(b.POSES[p]),ov); l=[]
            for n,sh in C.items():
                c=[b.cloak(s,b.POSES[p],w,sh or b.own(s),slim=slim) for w in ("male","female")]; l.append("%s %.1f/%.1f"%(n,*[b.cover(x,I) for x in c])); im.append(np.vstack([ras.see(I+[c[1]],d,c[1][0].mean(0)+[0,.05,.1],1.2,260)[0] for d in ((0,.15,-1),(1,.1,-.25))]))
            print("%-13s%-7s"%(s,p),"   ".join(l),flush=True)
        Image.fromarray(np.hstack(im)).save("necks/try_%s.jpg"%s,quality=90)
