# blender -b --factory-startup --python look.py -- <glb> <out.png>: front, three-quarter, side, back in clay
import bpy, sys, math, mathutils
g, out = sys.argv[sys.argv.index("--")+1:]; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; bpy.ops.import_scene.gltf(filepath=g); M=[o for o in bpy.data.objects if o.type=="MESH"]
P=[o.matrix_world @ v.co for o in M for v in o.data.vertices]; lo=[min(p[i] for p in P) for i in range(3)]; hi=[max(p[i] for p in P) for i in range(3)]; mid=mathutils.Vector([(a+b)/2 for a,b in zip(lo,hi)]); r=max(b-a for a,b in zip(lo,hi)); print("SIZE",[round(b-a,3) for a,b in zip(lo,hi)],"TRIS",sum(len(o.data.loop_triangles) or len(o.data.polygons) for o in M))
S=bpy.context.scene; S.render.engine="BLENDER_WORKBENCH"; s=S.display.shading; s.light="STUDIO"; s.show_cavity=True; s.cavity_type="BOTH"; s.color_type="TEXTURE" if any(o.data.materials and o.data.materials[0] and any(n.type=="TEX_IMAGE" for n in o.data.materials[0].node_tree.nodes) for o in M) else "SINGLE"; S.render.resolution_x=S.render.resolution_y=640; S.view_settings.view_transform="Standard"
c=bpy.data.objects.new("c",bpy.data.cameras.new("c")); c.data.type="ORTHO"; c.data.ortho_scale=r*1.08; S.collection.objects.link(c); S.camera=c
for i,a in enumerate((0,40,90,180)):
    q=math.radians(a); c.location=mid+mathutils.Vector((math.sin(q),-math.cos(q),.12))*r*3; c.rotation_euler=(mid-c.location).to_track_quat("-Z","Y").to_euler(); S.render.filepath=out+"_%d.png"%i; bpy.ops.render.render(write_still=True)
