"""Close-up of every character. usage: python charshots.py outdir part parts [names,...]"""
import bpy, sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, "/home/user")
from mathutils import Vector
out, part, parts = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); only = sys.argv[4].split(",") if len(sys.argv) > 4 else None
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene
S.render.engine = "CYCLES"; S.cycles.samples = 32; S.cycles.use_denoising = True; S.render.resolution_x = 560; S.render.resolution_y = 560; S.render.threads_mode = "FIXED"; S.render.threads = 2
S.view_settings.view_transform = "Standard"; S.render.image_settings.file_format = "JPEG"
S.world = bpy.data.worlds.new("W"); S.world.use_nodes = True; bg = S.world.node_tree.nodes["Background"]; bg.inputs["Color"].default_value = (0.75, 0.8, 0.9, 1); bg.inputs["Strength"].default_value = 0.7
sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN")); S.collection.objects.link(sun); sun.data.energy = 2.6; sun.data.angle = 0.3; sun.rotation_euler = (math.radians(50), 0, math.radians(-60))
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); S.collection.objects.link(cam); S.camera = cam; cam.data.lens = 60
import gk_assets as gk, gk_cast as gc, gk_sets as gs, gk_anim as ga
gs.init_mats(); gs.box(None, (-50, -50, -0.2), (1500, 50, 0), gc.mat((0.82, 0.82, 0.86), 0.8), 0)
ALL = [("h", n) for n in gc.HUMANS] + [("g", s) for s in [gc.JACK_GIM, gc.WILL_GIM, gc.EMMA_GIM] + gc.NAMED + gc.NAMED2 + gc.EXTRAS + gc.EXTRAS2] + [("p", k) for k in ("dagon", "axolotl", "finx")] + [("b", "SlimeKing"), ("b", "Golem")]
jobs = []
for i, (kind, spec) in enumerate(ALL):
    name = spec if isinstance(spec, str) else spec[0]
    if only and name not in only: continue
    if not only and i % parts != part: continue
    x = i * 12.0
    if kind == "h":
        sp, sc = gc.HUMANS[name]; c = gk.make_human(name, sp, x, 0, sc); P = ga.pose("stand", 0)
        for b in ga.BONES: gk.tm.set_pose(c["root"], b, 1, *P[b])
        h = 1.66 * sc
    elif kind == "g":
        n, col, acc, *kw = spec; c = gc.gim(n, col, x, 0, acc, **(kw[0] if kw else {})); h = 0.95 * (kw[0].get("sc", 1.0) if kw else 1.0)
    elif kind == "p": c = gk.make_pet(name, x, 0, name); h = 0.62
    elif name == "SlimeKing": c = gk.make_slime_king(x, 0); h = 2.4
    else: c = gk.make_golem(x, 0); h = 3.2
    jobs.append((i, name, x, h))
S.frame_set(1)
for i, name, x, h in jobs:
    for v, (ax, ay) in enumerate(((0.82, -0.57), (-0.1, -1.0))[:int(os.environ.get("VIEWS", "2"))]):
        d = h * (3.3 if h <= 1.0 else 2.5); loc = Vector((x + ax * d, ay * d, h * 0.66)); tgt = Vector((x, 0, h * 0.56))
        cam.location = loc; cam.rotation_euler = (tgt - loc).to_track_quat("-Z", "Y").to_euler()
        S.render.filepath = os.path.join(out, "%02d_%s_%d.jpg" % (i, name, v)); bpy.ops.render.render(write_still=True); print("SHOT", name, v, flush=True)
