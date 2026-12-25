"""Animator's check strip for one trailer shot: builds the shot alone, renders every Nth frame small and tiles them into one
image, frame number stamped on each tile. Check renders only (quarter size or less, a few samples).
    python strip.py SHOT out.jpg [--step 4] [--width 512] [--cols 6] [--t0 S] [--t1 S] [--spp 8]
                    [--witness x,y,z,tx,ty,tz,lens]   a temporary camera in set-local coords instead of the shot camera
                    [--crop x0,x1,y0,y1]              render only this part of the frame (fractions, origin bottom-left)
                    [--save file.blend]               also save the shot's .blend (for poking at it in bpy)
The shot camera itself is never changed."""
import sys, os, subprocess, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import shots
def opt(a, name, default=None):
    return a[a.index(name) + 1] if name in a else default
def main(a):
    import bpy
    from mathutils import Vector
    shot, out = a[0], os.path.abspath(a[1]); step = int(opt(a, "--step", 4)); width = int(opt(a, "--width", 512)); cols = int(opt(a, "--cols", 6)); spp = int(opt(a, "--spp", 8))
    d = next(x for x in shots.TRAILER if x["name"] == shot); f0, f1 = shots.frames(d)
    c = shots.build_timeline([shot]); S = c.S; r = S.render
    a0 = f0 + int(round(float(opt(a, "--t0", 0)) * shots.FPS)); a1 = min(f1, f0 + int(round(float(opt(a, "--t1", 99)) * shots.FPS)))
    if opt(a, "--save"): bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(opt(a, "--save")), compress=True)
    if opt(a, "--witness"):
        x, y, z, tx, ty, tz, lens = [float(v) for v in opt(a, "--witness").split(",")]; O = Vector((1000.0 * (list(shots.SETUPS).index(d["setup"]) + 1), 0, 0))
        cd = bpy.data.cameras.new("witness"); cd.lens = lens; cd.clip_start = 0.03; cd.clip_end = 450; cam = bpy.data.objects.new("witness", cd); S.collection.objects.link(cam)
        cam.location = O + Vector((x, y, z)); cam.rotation_euler = ((O + Vector((tx, ty, tz))) - cam.location).to_track_quat("-Z", "Y").to_euler()
        for m in S.timeline_markers: m.camera = None
        S.camera = cam
    h = int(round(width * 858 / 2048 / 2)) * 2; r.resolution_percentage = 100; r.use_motion_blur = False; S.cycles.samples = spp; r.image_settings.file_format = "JPEG"
    if opt(a, "--crop"):
        x0, x1, y0, y1 = [float(v) for v in opt(a, "--crop").split(",")]; r.use_border = True; r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x0, x1, y0, y1
        r.resolution_x = int(width / (x1 - x0)); r.resolution_y = int(r.resolution_x * 858 / 2048)
    else: r.resolution_x, r.resolution_y = width, h
    r.use_stamp = True
    for k in ("date", "time", "render_time", "camera", "lens", "scene", "filename", "marker", "sequencer_strip", "memory", "hostname", "frame_range", "note"):
        if hasattr(r, "use_stamp_" + k): setattr(r, "use_stamp_" + k, False)
    r.use_stamp_frame = True; r.stamp_font_size = 14; r.stamp_background = (0, 0, 0, 0.6)
    tmp = tempfile.mkdtemp(dir=os.path.dirname(out)); n = 0
    for f in range(a0, a1 + 1, step):
        S.frame_set(f); r.filepath = os.path.join(tmp, "%03d.jpg" % n); bpy.ops.render.render(write_still=True); n += 1
    rows = (n + cols - 1) // cols
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(tmp, "%03d.jpg"), "-vf", "tile=%dx%d:padding=3:color=white" % (cols, rows), "-frames:v", "1", "-q:v", "3", out])
    for fn in os.listdir(tmp): os.remove(os.path.join(tmp, fn))
    os.rmdir(tmp)
    print("STRIP %s %s frames %d-%d step %d: %d tiles, %d x %d grid, reading left to right then down; shot starts at frame %d" % (shot, out, a0, a1, step, n, cols, rows, f0), flush=True)
if __name__ == "__main__": main(sys.argv[1:])
