"""Episode 1 floor check (adapted from trailer/floorcheck.py): lowest evaluated mesh vertex of every human in class_start / class_play, every 3 s.
usage: python ep1_floorcheck.py built.blend   (negative = under the floor)"""
import bpy, sys
bpy.ops.wm.open_mainfile(filepath=sys.argv[1]); S = bpy.context.scene
names = ["Jack", "William", "Emma", "Tyler", "MsOrtiz"] + ["Student%d" % i for i in range(1, 9)]
arms = {n: bpy.data.objects[n] for n in names if n in bpy.data.objects}
def root(o):
    while o.parent: o = o.parent
    return o
kids = {}
for o in bpy.data.objects:
    if o.type == "MESH":
        r = root(o)
        if r.name in arms: kids.setdefault(r.name, []).append(o)
res = {}
for shot in ("class_start", "class_play"):
    m = S.timeline_markers[shot]
    for t in range(0, 22, 3):
        S.frame_set(m.frame + t * 24); dg = bpy.context.evaluated_depsgraph_get()
        for n, obs in kids.items():
            if abs(arms[n].matrix_world.translation.y - 404) > 6: continue
            lo = 9
            for o in obs:
                oe = o.evaluated_get(dg); me = oe.to_mesh(); mw = oe.matrix_world
                for v in me.vertices: lo = min(lo, (mw @ v.co).z)
                oe.to_mesh_clear()
            r = res.setdefault(n, [9, ""]); 
            if lo < r[0]: r[:] = [lo, "%s %ds" % (shot, t)]
for n, (lo, w) in sorted(res.items(), key=lambda x: x[1][0]): print("FLOOR %-9s lowest %.3f m at %s" % (n, lo, w))
