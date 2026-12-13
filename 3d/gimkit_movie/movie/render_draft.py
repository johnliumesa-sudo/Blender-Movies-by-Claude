"""Draft render of one episode .blend: 480x270, every 4th frame, Cycles 4 samples + denoise.
    python render_draft.py ep.blend outdir [part parts]"""
import bpy, sys, os
blend, out = sys.argv[1], sys.argv[2]; part, parts = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (0, 1)
bpy.ops.wm.open_mainfile(filepath=blend); S = bpy.context.scene
S.render.engine = "CYCLES"; S.cycles.device = "CPU"; S.cycles.samples = 4; S.cycles.use_denoising = True; S.cycles.max_bounces = 2
S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = 480, 270, 100
S.render.image_settings.file_format = "JPEG"; S.render.image_settings.quality = 85; S.render.use_motion_blur = False; S.render.threads_mode = "FIXED"; S.render.threads = 2
os.makedirs(out, exist_ok=True)
for i, f in enumerate(range(S.frame_start, S.frame_end + 1, 4)):
    if i % parts != part: continue
    p = os.path.join(out, "%06d.jpg" % f)
    if os.path.exists(p): continue                       # resumable
    S.frame_set(f); S.render.filepath = p; bpy.ops.render.render(write_still=True)
    if i % 50 == 0: print("F", f, flush=True)
print("DONE", flush=True)
