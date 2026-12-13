import bpy, sys
blend, out, frames = sys.argv[1], sys.argv[2], [int(x) for x in sys.argv[3].split(",")]
W = int(sys.argv[4]) if len(sys.argv) > 4 else 480
bpy.ops.wm.open_mainfile(filepath=blend); S = bpy.context.scene
S.render.resolution_x = W; S.render.resolution_y = W * 9 // 16; S.render.resolution_percentage = 100; S.cycles.samples = 6; S.cycles.use_denoising = True
S.render.image_settings.file_format = "JPEG"; S.render.use_motion_blur = False
mk = sorted([(m.frame, m) for m in S.timeline_markers if m.camera], key=lambda x: x[0])
for f in frames:
    S.frame_set(f); S.render.filepath = "%s/f%06d.jpg" % (out, f); bpy.ops.render.render(write_still=True); print("STILL", f, flush=True)
