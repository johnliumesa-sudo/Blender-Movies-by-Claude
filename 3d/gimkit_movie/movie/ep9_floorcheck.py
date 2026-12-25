"""Feet-under-floor check for episode 9 builds (adapted from trailer/floorcheck.py, which is tied to the Trailer scene).
usage: python ep9_floorcheck.py file.blend SHOT[,SHOT...] [step=12]
For every visible foot in frame, the lowest vertex is compared with the first set surface under it."""
import bpy, sys, collections
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as w2c
bpy.ops.wm.open_mainfile(filepath=sys.argv[1]); only = sys.argv[2].split(","); step = int(sys.argv[3]) if len(sys.argv) > 3 else 12
S = bpy.context.scene; ms = sorted(S.timeline_markers, key=lambda m: m.frame)
feet = [o for o in S.objects if o.name.endswith(("_footL", "_footR")) or "foot_L" in o.name or "foot_R" in o.name or "foot.L" in o.name or "foot.R" in o.name]
CH = set(o.name.split("_")[0] for o in feet); res = {}; who = collections.defaultdict(lambda: 0.0)
for i, m in enumerate(ms):
    if m.name not in only: continue
    end = ms[i + 1].frame - 1 if i + 1 < len(ms) else S.frame_end
    end = min(end, m.frame + 24 * 40)
    for f in range(m.frame, end + 1, step):
        S.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); cam = S.camera
        for o in feet:
            if o.hide_render or not o.visible_get(): continue
            oe = o.evaluated_get(dg); me = oe.to_mesh(); mw = oe.matrix_world
            if not me.vertices: oe.to_mesh_clear(); continue
            low = min((mw @ v.co for v in me.vertices), key=lambda v: v.z); oe.to_mesh_clear()
            p = w2c(S, cam, low)
            if not (0 < p.x < 1 and 0 < p.y < 1 and p.z > 0): continue
            org = Vector((low.x, low.y, low.z + 1.5)); g = None
            for _ in range(12):
                hit, loc, n, idx, ob, mx = S.ray_cast(dg, org, Vector((0, 0, -1)), distance=6)
                if not hit: break
                rt = ob
                while rt.parent: rt = rt.parent
                if ob.name.split("_")[0] in CH or "foot" in ob.name or "_body" in ob.name or rt.name.split("_")[0] in CH or rt.type == "ARMATURE" or ob.hide_render or ob.type != "MESH" or ob.name.startswith("Text"):
                    org = loc - Vector((0, 0, 0.002)); continue
                g = org.z + 0.002 if n.z < -0.5 else loc.z; break          # a downward-facing hit = we started inside the floor slab: the foot sits exactly on its top
            if g is None: continue
            d = low.z - g; r = res.setdefault(m.name, [0, 0, 0.0, 0]); r[0] += 1
            if d > 0.05: r[3] += 1
            if d < -0.01: r[1] += 1; r[2] = min(r[2], d); k = (m.name, o.name.split("_")[0]); who[k] = min(who[k], d)
for k, r in res.items(): print("FLOOR %-14s samples %4d  under-floor %4d  worst %.3f m  above5cm %4d" % (k, r[0], r[1], r[2], r[3]))
for (sh, n), d in sorted(who.items(), key=lambda kv: kv[1])[:10]: print("WORST %-14s %-14s %.3f m" % (sh, n, d))
