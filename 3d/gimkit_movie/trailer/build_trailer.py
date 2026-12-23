"""Build the one trailer file:  python build_trailer.py out/gimkit_trailer.blend      (bpy 4.5, after bash 3d/setup.sh)
Scenes in it: Trailer (1248 frames, 24 fps, 2048x858, a camera per shot bound to timeline markers, 1038-1248 black for the
title card), Still_ClockOut, Still_Button, Still_SlimeKing, Still_Fog, and Portraits (a camera and marker per character).
Each part is built in its own process (two at a time) and the scenes are then appended, so a failure names the part it came from."""
import sys, os, subprocess, tempfile, time
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import shots
def part(j):
    name, cmd, tmp = j; t = time.time(); p = subprocess.run([sys.executable] + cmd, capture_output=True, text=True); ok = p.returncode == 0 and os.path.isfile(tmp)
    print("part %-16s %s %.0f s" % (name, "ok" if ok else "FAILED", time.time() - t), flush=True)
    if not ok: print((p.stdout + p.stderr)[-1500:], flush=True)
    return name, tmp, ok
def main(out):
    import bpy
    out = os.path.abspath(out); os.makedirs(os.path.dirname(out), exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        P = lambda n: os.path.join(td, n + ".blend"); jobs = [("Trailer", [os.path.join(HERE, "shots.py"), ",".join(d["name"] for d in shots.TRAILER), P("Trailer")], P("Trailer")), ("Portraits", [os.path.join(HERE, "portraits.py"), P("Portraits")], P("Portraits"))]
        jobs += [(n, [os.path.join(HERE, "shots.py"), n, P(n)], P(n)) for n in shots.STILLS]
        with ThreadPoolExecutor(2) as ex: res = list(ex.map(part, jobs))
        if not all(r[2] for r in res): sys.exit("a part failed; nothing saved")
        bpy.ops.wm.open_mainfile(filepath=res[0][1])
        for n, f, _ in res[1:]:
            with bpy.data.libraries.load(f, link=False) as (src, dst): dst.scenes = [n]
    S = bpy.data.scenes["Trailer"]
    if bpy.context.window: bpy.context.window.scene = S
    bpy.ops.wm.save_as_mainfile(filepath=out, compress=True, copy=False); bpy.ops.wm.open_mainfile(filepath=out); check(out)
def check(out):
    """Read the saved file back and report what is really in it."""
    import bpy
    S = bpy.data.scenes["Trailer"]; r = S.render; ms = sorted(S.timeline_markers, key=lambda m: m.frame); want = {d["name"]: shots.frames(d)[0] for d in shots.TRAILER}; bad = [m.name for m in ms if m.camera is None or want.get(m.name, 1038) != m.frame]
    print("TRAILER %dx%d %d fps frames %d-%d, %d markers, wrong or cameraless: %s" % (r.resolution_x, r.resolution_y, r.fps, S.frame_start, S.frame_end, len(ms), bad or "none"))
    for s in bpy.data.scenes: print("SCENE %-16s cameras %d objects %d frames %d-%d" % (s.name, sum(o.type == "CAMERA" for o in s.objects), len(s.objects), s.frame_start, s.frame_end))
    n = sum(m.camera is None for sc in bpy.data.scenes for m in sc.timeline_markers); ok = not bad and not n and (S.frame_start, S.frame_end, len(ms)) == (1, shots.END, len(want) + 1) and (r.resolution_x, r.resolution_y, r.fps) == (2048, 858, 24)
    print("CHECK", "ok" if ok else "FAILED: frame range, size, markers or a missing camera")
    print("SAVED", out, "%.0f MB" % (os.path.getsize(out) / 1e6))
if __name__ == "__main__": main(sys.argv[1] if len(sys.argv) > 1 else "out/gimkit_trailer.blend")
