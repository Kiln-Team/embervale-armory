"""blender -b --factory-startup --python lapis_g/scan.py -- <folder ...>: what the hands piece of each folder is made of"""
import bpy, sys, os, numpy as np
for d in sys.argv[sys.argv.index("--")+1:]:
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=os.path.abspath(d+"/glb/hands_rigged.glb"))
    for o in bpy.data.objects:
        if o.type!="MESH" or o.name.startswith("Ico"): continue
        me=o.data; me.calc_loop_triangles(); n=len(me.vertices); P=np.array([o.matrix_world @ v.co for v in me.vertices]); up=np.arange(n)
        def f(x):
            while up[x]!=x: up[x]=up[up[x]]; x=up[x]
            return x
        seen={}
        for i,p in enumerate(P): up[f(i)]=f(seen.setdefault(tuple(p.round(5)),i))
        for e in me.edges: up[f(e.vertices[0])]=f(e.vertices[1])
        R=np.array([f(i) for i in range(n)]); tr=np.array([t.vertices[:] for t in me.loop_triangles]); uv=np.array([l.uv for l in me.uv_layers[0].data]); tl=np.array([t.loops[:] for t in me.loop_triangles]); c=R[tr[:,0]]; names=[g.name.split("_")[0] for g in o.vertex_groups]
        print("SCAN",d,o.name,"tris",len(tr),"mats",[m.name for m in me.materials],"comps",len(np.unique(c)))
        big=[(int((c==r).sum()),r) for r in np.unique(c)]; big.sort(reverse=True)
        for k,r in big[:14]:
            m=R==r; q=P[m]
            if q[:,0].mean()>0: continue
            u=uv[tl[c==r].ravel()]; w={}
            for i in np.flatnonzero(m): 
                for g in me.vertices[i].groups: w[names[g.group]]=w.get(names[g.group],0)+g.weight
            print("  ",k,q.min(0).round(3),q.max(0).round(3),"uv",u.min(0).round(2),u.max(0).round(2),{a:round(b/m.sum(),2) for a,b in sorted(w.items(),key=lambda x:-x[1])[:4]})
