"""Ep8 check: per-frame clearance in lava_slip (Jack vs the ledge slabs and vs Dagon, mesh bounding boxes, every 2nd frame).
usage: python -c "import bpy; bpy.ops.wm.open_mainfile(filepath=\"ep8.blend\"); exec(open(\"ep8_check_clear.py\").read())" (run from movie/)"""
import bpy, sys
sys.path.insert(0, "."); import ep8_dld as d
from mathutils import Vector
S=bpy.context.scene; m=S.timeline_markers["lava_slip"]; O=Vector((600,0,0)); X6,Z6=d.PF[6]; X5,Z5=d.PF[5]
J=bpy.data.objects["JackGim"] if "JackGim" in bpy.data.objects else None
D=bpy.data.objects["Dagon"]
def mesh_pts(root):
    out=[]; st=[root]
    while st:
        o=st.pop(); st.extend(o.children)
        if o.type=="MESH" and o.visible_get(): 
            out += [o.matrix_world @ Vector(c) for c in o.bound_box]
    return out
worst_slab=9; worst_pet=9; bad=[]
for f in range(m.frame, m.frame+20*24, 2):
    S.frame_set(f); t=(f-m.frame)/24
    pj=mesh_pts(J); 
    # slab boxes (local) for ledges 5 and 6, as solid boxes
    for (x,z) in ((X5,Z5),(X6,Z6)):
        x0,x1,z0,z1=O.x+x-0.675,O.x+x+0.675,z-0.32,z
        # overlap of Jack's bbox with slab box
        jx0=min(p.x for p in pj); jx1=max(p.x for p in pj); jz0=min(p.z for p in pj); jz1=max(p.z for p in pj); jy0=min(p.y for p in pj); jy1=max(p.y for p in pj)
        ox=min(jx1,x1)-max(jx0,x0); oz=min(jz1,z1)-max(jz0,z0)
        oy=min(jy1,0.7)-max(jy0,-0.7)
        if ox>0.04 and oz>0.04 and oy>0.04: bad.append(("slab",round(t,2),round(ox,2),round(oz,2)))
    pd=mesh_pts(D); 
    dx=min(max(p.x for p in pj),max(p.x for p in pd))-max(min(p.x for p in pj),min(p.x for p in pd))
    dz=min(max(p.z for p in pj),max(p.z for p in pd))-max(min(p.z for p in pj),min(p.z for p in pd))
    dy=min(max(p.y for p in pj),max(p.y for p in pd))-max(min(p.y for p in pj),min(p.y for p in pd))
    if dx>0.05 and dz>0.05 and dy>0.05: bad.append(("pet",round(t,2),round(dx,2),round(dz,2)))
print("BAD", len(bad)); print(bad[:40])
