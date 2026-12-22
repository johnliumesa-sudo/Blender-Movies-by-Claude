"""review_stills.py - one still every N seconds of a built film, labelled with time and shot name, tiled into sheets.
    <bpy python> review_stills.py film.blend out_dir [--every 5] [--width 400] [--samples 6] [--from 0 --to 9999]
Needs ffmpeg. Reads <film>.cues.json (written by film.py) for shot names if it exists. Then look at every sheet:
is the subject visible and whole, is anything in front of the lens, is anyone inside a prop or another character,
is the frame black or blown out, does everyone face where they should. Fix, rebuild, and run it again into a new folder."""
import bpy, sys, os, json, subprocess, glob
a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
blend, out = os.path.abspath(a[0]), os.path.abspath(a[1])
def opt(k, d): return type(d)(a[a.index(k) + 1]) if k in a else d
every, W, spp, t0, t1 = opt("--every", 5.0), opt("--width", 400), opt("--samples", 6), opt("--from", 0.0), opt("--to", 1e9)
os.makedirs(out, exist_ok=True); bpy.ops.wm.open_mainfile(filepath=blend); S = bpy.context.scene; fps = S.render.fps
S.render.resolution_x = W; S.render.resolution_y = W * S.render.resolution_y // max(1, S.render.resolution_x) if False else W * 9 // 16; S.render.resolution_percentage = 100
S.cycles.samples = spp; S.cycles.use_denoising = True; S.render.image_settings.file_format = "JPEG"; S.render.use_motion_blur = False
shots = []; cj = blend[:-6] + ".cues.json"
if os.path.isfile(cj):
    at = 0.0
    for n, s in json.load(open(cj))["shots"]: shots.append((at, at + s, n)); at += s
t = max(t0, every / 2); labelled = []
while t < min(t1, (S.frame_end - 1) / fps):
    f = 1 + int(round(t * fps)); p = os.path.join(out, "f%06d.jpg" % f); S.frame_set(f); S.render.filepath = p; bpy.ops.render.render(write_still=True)
    nm = next((n for x, y, n in shots if x <= t < y), ""); lab = p[:-4] + "_l.png"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", p, "-vf", "drawtext=text='%d\\:%04.1f %s':x=4:y=4:fontsize=15:fontcolor=white:box=1:boxcolor=black@0.6" % (t // 60, t % 60, nm), lab])
    labelled.append(lab if os.path.isfile(lab) else p); print("STILL", round(t, 1), nm, flush=True); t += every
for i in range(0, len(labelled), 36):
    lst = os.path.join(out, "list.txt"); open(lst, "w").write("".join("file '%s'\n" % x for x in labelled[i:i + 36]))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-vf", "tile=6x6", "-frames:v", "1", os.path.join(out, "sheet%02d.jpg" % (i // 36))])
print("SHEETS", (len(labelled) + 35) // 36, "in", out)
