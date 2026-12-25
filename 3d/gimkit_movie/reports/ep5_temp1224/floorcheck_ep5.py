import bpy, sys
bpy.ops.wm.open_mainfile(filepath=sys.argv[1])
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as w2c
S=bpy.context.scene; SHOTS=set(sys.argv[sys.argv.index("--")+1].split(",")) if "--" in sys.argv else None; bpy.context.window_manager  # noqa
ms=sorted(S.timeline_markers,key=lambda m:m.frame)
feet=[o for o in S.objects if o.name.endswith(("_footL","_footR")) or "foot_L" in o.name or "foot_R" in o.name]
res={}; B={}
CH=set(o.name.split("_")[0] for o in feet)
for i,m in enumerate(ms):
    if SHOTS and m.name not in SHOTS: continue
    end=ms[i+1].frame-1 if i+1<len(ms) else S.frame_end
    for f in range(m.frame, end+1, 6):
        S.frame_set(f); dg=bpy.context.evaluated_depsgraph_get(); cam=S.camera
        for o in feet:
            if o.hide_render or not o.visible_get(): continue
            oe=o.evaluated_get(dg); me=oe.to_mesh(); mw=oe.matrix_world
            if not me.vertices: oe.to_mesh_clear(); continue
            ws=[mw@v.co for v in me.vertices]; oe.to_mesh_clear()
            low=min(ws,key=lambda v:v.z)
            p=w2c(S,cam,low)
            if not (0<p.x<1 and 0<p.y<1 and p.z>0): continue
            pre=o.name.split("_")[0]
            org=Vector((low.x,low.y,low.z+1.5)); g=None
            for _ in range(12):
                hit,loc,n,idx,ob,mx=S.ray_cast(dg,org,Vector((0,0,-1)),distance=6)
                if not hit: break
                if ob.name.split("_")[0] in CH or "foot" in ob.name or "_body" in ob.name or "Smoke" in ob.name or "Puff" in ob.name or "Dust" in ob.name or "Haze" in ob.name or ob.name.startswith(("Fogged","Sheet")):
                    org=loc-Vector((0,0,0.002)); continue
                rt=ob
                while rt.parent: rt=rt.parent
                if ob.hide_render or ob.hide_get() or rt.type=='ARMATURE' or rt.name.split('_')[0] in CH or 'Shadow' in ob.name:
                    org=loc-Vector((0,0,0.002)); continue
                g=loc.z; break
            if g is None: continue
            d=low.z-g
            r=res.setdefault(m.name,[0,0,0.0,0]); r[0]+=1
            if d>0.05: r[3]+=1
            if d<-0.01: r[1]+=1; r[2]=min(r[2],d); B.setdefault((m.name,pre,ob.name,round(d,2) if d<-0.05 else 'shallow'),[0])[0]+=1
tot=sum(r[0] for r in res.values()); bad=sum(r[1] for r in res.values())
for k,r in res.items(): print("%-18s samples %4d  under-floor %4d  worst %.3f m  above5cm %4d"%(k,r[0],r[1],r[2],r[3]))
print("TOTAL samples %d under-floor %d above5cm %d"%(tot,bad,sum(r[3] for r in res.values())))

import collections
agg=collections.Counter()
for (sh,ch,ob,dd),c in B.items(): agg[(sh,ch,ob,'deep' if dd!='shallow' else 'shallow')]+=c[0]
for k,c in sorted(agg.items(),key=lambda x:-x[1])[:40]: print('BD',k,c)
