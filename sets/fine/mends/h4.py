"""h4.py <json out> <set ...>: clearance of the head and the chest, each from <set>_h4_f where it is there, else as the set wears it"""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")); import gear_paths  # noqa: E402
import sys,os,json; sys.path.insert(0,(gear_paths.ROOT + '/sets/fine')); import clearance as c
from multiprocessing import Pool
if __name__=="__main__":
    F=c.files(); J={}
    for s in sys.argv[2:]:
        L=list(F[s])
        for i in (0,1):
            g=os.path.normpath(os.path.join(c.H,s+"_h4_f","glb",os.path.basename(L[i])));
            if os.path.exists(g): L[i]=g
        J[s]=L
    with Pool(2) as p: res=dict(p.imap_unordered(c.one,list(J.items())))
    c.show(res); json.dump({s:{"files":J[s],"poses":r} for s,r in res.items()},open(sys.argv[1],"w"),indent=1)
