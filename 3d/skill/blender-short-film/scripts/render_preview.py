"""render_preview.py - a watchable preview video of a built film on a machine with no graphics card (Cycles on CPU).
    <bpy python> render_preview.py film.blend out.mp4 [--size 960x540] [--step 4] [--samples 8] [--from 0 --to 9999] [--jobs i/n]
Renders every --step-th frame, then ffmpeg rebuilds 24 fps by motion interpolation and lays <film>_audio/mix.wav under it.
Frames go to <out>_frames/ and are skipped if already there, so a stopped render resumes and a fixed shot is re-rendered
by deleting its frames. --jobs 1/3, 2/3, 3/3 in three terminals splits the frames between processes; the last to finish encodes.
Full quality (1080p, every frame) is for a machine with a GPU: open the .blend and Render > Render Animation."""
import bpy, sys, os, subprocess
a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
blend, out = os.path.abspath(a[0]), os.path.abspath(a[1])
def opt(k, d): return type(d)(a[a.index(k) + 1]) if k in a else d
W, H = [int(x) for x in opt("--size", "960x540").split("x")]; step, spp, t0, t1 = opt("--step", 4), opt("--samples", 8), opt("--from", 0.0), opt("--to", 1e9)
ji, jn = [int(x) for x in opt("--jobs", "1/1").split("/")]
bpy.ops.wm.open_mainfile(filepath=blend); S = bpy.context.scene; fps = S.render.fps
S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = W, H, 100; S.cycles.samples = spp; S.cycles.use_denoising = True
S.render.image_settings.file_format = "JPEG"; S.render.image_settings.quality = 92; S.render.use_motion_blur = False
D = out[:-4] + "_frames"; os.makedirs(D, exist_ok=True)
f0 = max(S.frame_start, 1 + int(t0 * fps)); f1 = min(S.frame_end, 1 + int(t1 * fps)); frames = list(range(f0, f1 + 1, step))
for k, f in enumerate(frames):
    p = os.path.join(D, "f%06d.jpg" % k)
    if k % jn != ji - 1 or os.path.isfile(p): continue
    S.frame_set(f); S.render.filepath = p; bpy.ops.render.render(write_still=True)
    if k % 25 == 0: print("FRAME", k, "of", len(frames), flush=True)
if all(os.path.isfile(os.path.join(D, "f%06d.jpg" % k)) for k in range(len(frames))):
    mix = os.path.join(blend[:-6] + "_audio", "mix.wav"); vf = "minterpolate=fps=%d:mi_mode=mci" % fps if step > 1 else "null"
    cmd = ["ffmpeg", "-v", "error", "-y", "-framerate", "%g" % (fps / step), "-i", os.path.join(D, "f%06d.jpg")]
    if os.path.isfile(mix): cmd += ["-ss", "%g" % ((f0 - 1) / fps), "-i", mix]
    cmd += ["-vf", vf, "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p"] + (["-c:a", "aac", "-b:a", "128k", "-shortest"] if os.path.isfile(mix) else []) + ["-movflags", "+faststart", out]
    subprocess.run(cmd, check=True); print("VIDEO", out)
else: print("PARTDONE", ji, jn)
