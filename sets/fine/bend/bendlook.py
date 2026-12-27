import os, sys; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mends")]
import bend as b,bendtry as t,ba,ras,numpy as np
from PIL import Image
R=[]
for s in ("snowdrift","harvest","lilypad","copperwarden"):
    ov=ba.new(s); im=[]
    for p in ("stand","run"):
        I=b.pieces(s,b.frames(b.POSES[p]),ov)
        for n in ("now","high","combat"):
            sh=t.C[n] or b.own(s); c=b.cloak(s,b.POSES[p],"female",sh,slim=.025); print(s,p,n,"slim 25:",b.cover(c,I),flush=True)
            c=b.cloak(s,b.POSES[p],"female",sh); J=[x for x in I]; im.append(ras.see(J+[c],(1,.05,-.35),c[0].mean(0)+[0,.05,.1],1.0,340)[0])
    R.append(np.hstack(im)); Image.fromarray(np.vstack(R)).save("necks/look.jpg",quality=90)
