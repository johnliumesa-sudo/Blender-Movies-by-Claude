import bpy, sys, json, os
blend, outdir, part, parts = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); fracs = [float(x) for x in sys.argv[5].split(",")]; only = sys.argv[6].split(",") if len(sys.argv) > 6 else None
bpy.ops.wm.open_mainfile(filepath=blend); S = bpy.context.scene
W_ = int(os.environ.get("GK_W", "1024")); S.render.resolution_y = int(round(W_ * S.render.resolution_y / S.render.resolution_x)); S.render.resolution_x = W_; S.render.resolution_percentage = 100; S.cycles.samples = 10; S.cycles.use_denoising = True; S.render.threads_mode = "FIXED"; S.render.threads = 4
S.render.image_settings.file_format = "JPEG"; S.cycles.max_bounces = 3
ms = sorted(S.timeline_markers, key=lambda m: m.frame); jobs = []
for i, m in enumerate(ms):
    end = ms[i + 1].frame - 1 if i + 1 < len(ms) else S.frame_end
    if only and m.name not in only: continue
    for k, fr in enumerate(fracs): jobs.append((m.name, int(m.frame + fr * (end - m.frame)), i, k))
for j, (name, f, i, k) in enumerate(jobs):
    if j % parts != part: continue
    S.frame_set(f); S.render.filepath = os.path.join(outdir, "%02d_%s_%d.jpg" % (i + 1, name, k)); bpy.ops.render.render(write_still=True); print("STILL", name, f, flush=True)
