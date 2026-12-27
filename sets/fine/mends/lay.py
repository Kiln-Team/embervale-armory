"""lay.py: the cloak laid onto the game's body shapes (every point moved forward until it is c mm from them), with what comes through it"""
import ras,poke,mend5 as m,ba,numpy as np,sys; from PIL import Image
def laid(s,c):
    r=ras.L_[s]; P,N,U,T,t=ras.cloakitem(ras.ed.c.files()[s][2],"%s/%s/tex_src/cloak"%(ras.ed.SETS,r["cloak_tex"])); Q=P.copy(); on=P[:,1]<P[:,1].max()-.03
    for _ in range(60): o=poke.out(Q)*1000; Q[:,2]+=np.where(on&(o>c),np.minimum(.004,(o-c)/1000),0)
    return (Q,N,U,T,t)
if __name__=="__main__":
    c=float(sys.argv[1]); o=[]
    for s in sys.argv[2:]:
        k=laid(s,c)
        for d in ((0,.1,-1),):
            a=[ras.see(ras.whole(s,v,cloak=False)+e,d,(0,1.15,0),1.0,560)[0] for v,e in (({},[k]),(ba.new(s),[k]),({},[]),(ba.new(s),[]))]; o.append(np.vstack([np.hstack(a[:2]),np.hstack(a[2:])]))
    Image.fromarray(np.hstack(o)).save("necks/lay.png")
