"""Four-angle critic sheet of one set, no cast:  python set_sheet.py KEY look out.jpg "x,y,z,tx,ty,tz,lens;..." [light handle=energy ...]
KEY: TITLE EXT HALL CLASS LAB PLAZA.  Renders 4 scope frames (1024x429) and tiles them 2x2."""
import bpy, sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, "/home/user")
KEY, LOOK, OUT, CAMS = sys.argv[1:5]; EXTRA = sys.argv[5:]
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene
S.render.engine = "CYCLES"; S.cycles.samples = int(os.environ.get("GK_S", "24")); S.cycles.use_denoising = True; S.view_settings.view_transform = "Standard"; S.cycles.max_bounces = 4
S.world = bpy.data.worlds.new("World"); S.world.use_nodes = True
sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN")); S.collection.objects.link(sun); sun.data.angle = 0.05
cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera")); S.collection.objects.link(cam); S.camera = cam; cam.data.clip_end = 600
import gk_cast as gc, gk_sets as gs, gk_anim as ga
from mathutils import Vector
gs.init_mats(); gs.cinema(S); S.render.resolution_x = 1024; S.render.resolution_y = 429; S.render.threads_mode = "FIXED"; S.render.threads = 4
def _plaza(O):
    import gk_sets2 as g2; return g2.town(O)
R, H = {"TITLE": gs.title_stage, "EXT": gs.school_ext, "HALL": gs.hallway, "CLASS": gs.classroom, "LAB": gs.lab, "PLAZA": _plaza}[KEY]((0, 0, 0))
ST = ga.Stage(S, {}, {}); ST.f0 = ST.f1 = 1; ST._look(LOOK)
for e in EXTRA:
    k, v = e.split("=")
    if k == "screen": gs.MAT["screen"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = float(v); continue
    if isinstance(H[k], bpy.types.Material): H[k].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = float(v); continue
    for o in (H[k] if isinstance(H[k], (list, tuple)) else [H[k]]):
        if o.type == "LIGHT": o.data.energy = float(v) * (o.get("e", 1.0) if k == "lights" and KEY == "TITLE" else 1.0)
        else: o.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = float(v)
S.render.image_settings.file_format = "JPEG"; tmp = []
for i, c in enumerate(CAMS.split(";")):
    x, y, z, tx, ty, tz, ln = [float(v) for v in c.split(",")]
    cam.location = (x, y, z); cam.rotation_euler = (Vector((tx, ty, tz)) - cam.location).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = ln
    S.render.filepath = OUT + ".%d.jpg" % i; bpy.ops.render.render(write_still=True); tmp.append(S.render.filepath)
import numpy as np
ims = []
for p in tmp:
    im = bpy.data.images.load(p); a = np.array(im.pixels[:]).reshape(im.size[1], im.size[0], 4); ims.append(a)
while len(ims) < 4: ims.append(np.zeros_like(ims[0]))
sheet = np.vstack([np.hstack(ims[2:4]), np.hstack(ims[0:2])])
o = bpy.data.images.new("sheet", sheet.shape[1], sheet.shape[0]); o.pixels = sheet.ravel().tolist(); o.filepath_raw = OUT; o.file_format = "JPEG"; o.save(); print("SHEET", OUT)
