"""Ep8 check: in lava_slip, the gap between the bottom of Jack and the top of Dagon under him (evaluated meshes, every 2nd frame, 3.7-6.4 s); <0 = penetration."""
import bpy
from mathutils import Vector
S=bpy.context.scene; m=S.timeline_markers["lava_slip"]
J=bpy.data.objects["JackGim"]; D=bpy.data.objects["Dagon"]
def meshes(root):
    out=[]; st=[root]
    while st:
        o=st.pop(); st.extend(o.children)
        if o.type=="MESH" and o.visible_get(): out.append(o)
    return out
rows=[]
for f in range(m.frame+int(3.7*24), m.frame+int(6.4*24), 2):
    S.frame_set(f); dg=bpy.context.evaluated_depsgraph_get(); t=(f-m.frame)/24
    jp=[]; 
    for o in meshes(J):
        e=o.evaluated_get(dg); me=e.to_mesh(); M=e.matrix_world; jp += [M@v.co for v in me.vertices]; e.to_mesh_clear()
    dp=[]
    for o in meshes(D):
        e=o.evaluated_get(dg); me=e.to_mesh(); M=e.matrix_world; dp += [M@v.co for v in me.vertices]; e.to_mesh_clear()
    jr=J.matrix_world.translation
    under=[p for p in dp if (p.x-jr.x)**2+(p.y-jr.y)**2 < 0.3**2]
    jlow=[p for p in jp if (p.x-jr.x)**2+(p.y-jr.y)**2 < 0.3**2]
    dtop=max((p.z for p in under), default=None); jbot=min((p.z for p in jlow), default=None)
    rows.append((round(t,2), None if dtop is None else round(jbot-dtop,3)))
print("GAP (jack bottom - dagon top under him; <0 = penetration):", rows)
