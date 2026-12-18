"""Animation strip for the critic loop: every Nth frame of a time window of one shot, tiled into one image.
usage: python strip.py file.blend out.jpg SHOT t0 t1 [step=4] [width=480] [cols=6] [witness=x,y,z,tx,ty,tz,lens,ANCHOR,ax,ay]
witness: a temporary camera in set-local coords; the set origin is found from the object ANCHOR, known to stand at
set-local (ax, ay) at the first frame of the window (e.g. a seated actor). Without it the shot camera is used."""
import bpy, sys, os, subprocess, tempfile
from mathutils import Vector
a = sys.argv; blend, out, shot, t0, t1 = a[1], a[2], a[3], float(a[4]), float(a[5])
step = int(a[6]) if len(a) > 6 else 4; width = int(a[7]) if len(a) > 7 else 480; cols = int(a[8]) if len(a) > 8 else 6
bpy.ops.wm.open_mainfile(filepath=blend); S = bpy.context.scene
m = S.timeline_markers[shot]; f0 = m.frame + int(t0 * 24); f1 = m.frame + int(t1 * 24)
r = S.render; asp = r.resolution_y / r.resolution_x; r.resolution_x = width; r.resolution_y = int(width * asp) // 2 * 2; r.resolution_percentage = 100
S.cycles.samples = 8; S.cycles.use_denoising = True; S.cycles.max_bounces = 2; r.image_settings.file_format = "JPEG"; r.use_motion_blur = False
if len(a) > 9:
    w = a[9].split(","); x, y, z, tx, ty, tz, lens = [float(v) for v in w[:7]]; S.frame_set(f0)
    O = bpy.data.objects[w[7]].matrix_world.translation - Vector((float(w[8]), float(w[9]), 0)); O.z = 0
    cd = bpy.data.cameras.new("witness"); cd.lens = lens; cam = bpy.data.objects.new("witness", cd); S.collection.objects.link(cam)
    cam.location = O + Vector((x, y, z)); d = (O + Vector((tx, ty, tz))) - cam.location; cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    S.camera = cam
    for mk in S.timeline_markers: mk.camera = None
    try: cd.dof.use_dof = False
    except Exception: pass
tmp = tempfile.mkdtemp(dir=os.path.dirname(os.path.abspath(out))); n = 0
for f in range(f0, f1 + 1, step):
    S.frame_set(f); r.filepath = os.path.join(tmp, "%03d.jpg" % n); bpy.ops.render.render(write_still=True); n += 1
rows = (n + cols - 1) // cols
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(tmp, "%03d.jpg"), "-vf", "tile=%dx%d:padding=4:color=white" % (cols, rows), "-frames:v", "1", "-q:v", "3", out])
print("STRIP", out, "frames", f0, f1, "step", step, "tiles", n, "grid %dx%d" % (cols, rows), flush=True)
