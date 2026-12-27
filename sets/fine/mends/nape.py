"""nape.py: how far out chest and head piece cover the neck, for each height, behind (within 35 degrees of straight back) and in front; the least over the directions = the thinnest place"""
import ed,numpy as np,pickle,os,sys
F=ed.c.files(); Z=np.arange(1.50,1.75,.015); NA=48
def cover(s):
    o={}
    for k,n in ((1,"chest"),(0,"head")):
        P,h,C,piv=ed.c.load(F[s][k],.0025); r=np.hypot(P[:,0],P[:,2]-(-.011)); a=np.arctan2(P[:,0],-(P[:,2]+.011)); m=r<.30; i=np.floor((P[m,1]-1.50)/.015).astype(int); j=((a[m]+np.pi)/(2*np.pi)*NA).astype(int)%NA; q=(i>=0)&(i<len(Z)); G=np.zeros((len(Z),NA)); np.maximum.at(G,(i[q],j[q]),r[m][q]); L=np.full((len(Z),NA),9.); np.minimum.at(L,(i[q],j[q]),r[m][q]); o[n]=(G,L)
    return o
if __name__=="__main__":
    D={s:cover(s) for s in F}; pickle.dump(D,open("nape.pkl","wb")); back=np.abs((np.arange(NA)+.5)/NA*360-180)<35
    print("outermost cover behind, least over +-35 deg, mm; height:"); print("%-13s"%""+"".join("%5d"%(1000*z+7) for z in Z))
    for s in D:
        G=np.maximum(D[s]["chest"][0],D[s]["head"][0])[:,back]; print("%-13s"%s+"".join("%5d"%(1000*x) for x in G.min(1)))
