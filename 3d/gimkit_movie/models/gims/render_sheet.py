"""Render the gim model sheets (Cycles, CPU) into ./sheets.

    python render_sheet.py                      # everything (about an hour on 3 CPU cores)
    python render_sheet.py ChefByte Glitch      # only these gims
    python render_sheet.py --only compare,turn  # only these sheet kinds
    python render_sheet.py --scale 0.5 --samples 24   # quick preview

Sheet kinds (per gim):
    turn      <Name>_turnaround.jpg    front, 3/4, side, back
    close     <Name>_closeup.jpg       head / face close-up
    wire      <Name>_wire.jpg          clay + wireframe of the render mesh
    compare   compare_<Name>.jpg       the director's reference next to the matching view
    poses     <Name>_poses.jpg         squash, stretch, lean-walk (one foot lifted), overlap pose
    expr      <Name>_expressions.jpg   the eye-expression row
plus  lineup  cast_lineup.jpg          the whole showcase cast together.
"""
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import bpy                                   # noqa: E402
from mathutils import Vector                 # noqa: E402
import gim_studio as S                       # noqa: E402

REFS = "/home/user/gimkit_movie/refs/zip"
OUT = os.path.join(HERE, "sheets")
TMP = os.path.join(OUT, "_tmp")

CAST = ["ChefByte", "NanaGloop", "Sprocket", "MayorPip", "Dot", "CaptainFlag", "WorkerBlue", "Fogged", "Glitch",
        "JackGim", "WilliamGim", "EmmaGim"]
POSED = ["ChefByte", "CaptainFlag", "JackGim", "EmmaGim"]
# reference image, camera azimuth / elevation, (top, bottom) of the character in the reference as
# fractions of the image height - the matching view is framed to the same fractions
COMPARE = {
    "ChefByte": ("gims_home/chef_byte.jpg", 2, 6, (0.090, 0.868)),
    "NanaGloop": ("gims_home/nana_gloop.jpg", 0, 5, (0.145, 0.852)),
    "Sprocket": ("gims_home/sprocket.jpg", 8, 8, (0.120, 0.765)),
    "MayorPip": ("gims_home/mayor_pip.jpg", 0, 6, (0.185, 0.812)),
    "Dot": ("gims_home/dot_dotterson.jpg", 22, 8, (0.150, 0.845)),
    "CaptainFlag": ("gims_work/captain_flag.jpg", -27, 8, (0.250, 0.795)),
    "WorkerBlue": ("gims_work/worker_gims.jpg", 0, 9, (0.340, 0.690)),
    "Fogged": ("villains_and_bosses/fogged_gims.jpg", 8, 6, (0.235, 0.760)),
    "Glitch": ("villains_and_bosses/glitch.jpg", 8, 6, (0.230, 0.770)),
    "JackGim": ("kids/jack_benson_tpose.jpg", 18, 8, (0.16, 0.86)),
    "WilliamGim": ("kids/william_zhou_tpose.jpg", 18, 8, (0.16, 0.86)),
    "EmmaGim": ("kids/emma_parker_tpose.jpg", -32, 8, (0.16, 0.86)),
}
EXPR = ["neutral", "blink", "wink", "wide", "happy", "sad", "angry", "look_left", "look_right", "look_up",
        "look_down", "highlights"]
FLOATERS = ("fog_specks", "glitch_bits")


def bounds(gim):
    """World-space (min, max) of the gim's solid parts (floating bits excluded)."""
    bpy.context.view_layer.update()
    lo, hi = Vector((1e9, 1e9, 1e9)), Vector((-1e9, -1e9, -1e9))
    skip = [gim.parts[k] for k in FLOATERS if k in gim.parts]
    for o in gim.objects():
        if o.type != "MESH" or o in skip:
            continue
        for c in o.bound_box:
            p = o.matrix_world @ Vector(c)
            lo = Vector((min(lo.x, p.x), min(lo.y, p.y), min(lo.z, p.z)))
            hi = Vector((max(hi.x, p.x), max(hi.y, p.y), max(hi.z, p.z)))
    return lo, hi


def frame(cam, gim, az, el, top=0.14, bottom=0.88, lens=85.0, zc=None, hf=None, y=0.0):
    """Aim so the gim's height spans image fractions top..bottom."""
    lo, hi = bounds(gim)
    H = hi.z
    if hf is None:
        hf = H / (bottom - top)
        w = max(hi.y - lo.y, hi.x - lo.x)
        hf = max(hf, w * 1.12)
    if zc is None:
        zc = H - (0.5 - top) * hf if hf == H / (bottom - top) else H * 0.5 + 0.02
    cam.data.lens = lens
    S.aim(cam, (gim.root.location.x, gim.root.location.y + y, zc), az=az, el=el, dist=hf * lens / 36.0)


def show(gims, which):
    for g in gims.values():
        for o in g.objects():
            o.hide_render = g is not which


def main():
    argv = sys.argv[1:]
    only, scale, samples, names = None, 1.0, 44, []
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--only":
            only = set(argv[i + 1].split(","))
            i += 1
        elif a == "--scale":
            scale = float(argv[i + 1])
            i += 1
        elif a == "--samples":
            samples = int(argv[i + 1])
            i += 1
        elif not a.startswith("-"):
            names.append(a)
        i += 1
    names = names or CAST
    kinds = only or {"turn", "close", "wire", "compare", "poses", "expr", "lineup"}
    os.makedirs(TMP, exist_ok=True)
    S.reset_scene()
    import model
    cove, _lights = S.studio()
    cam = S.camera()

    def R(px):
        return max(64, int(px * scale) // 2 * 2)

    def rend(name, res, smp=None):
        p = os.path.join(TMP, name + ".jpg")
        S.render(p, res, smp or samples)
        return p

    gims = {}
    stats = []
    for nm in names:
        g = model.build_showcase(nm)
        gims[nm] = g
        stats.append((nm, g.tris, g.build_seconds))
        print("built %-12s %6d tris  %.2f s" % (nm, g.tris, g.build_seconds), flush=True)

    for nm in names:
        g = gims[nm]
        show(gims, g)
        g.reset()
        t0 = time.time()
        if "turn" in kinds:
            ps = []
            for k, az in enumerate((0, 40, 90, 180)):
                frame(cam, g, az, 7, top=0.10, bottom=0.90)
                ps.append(rend("%s_t%d" % (nm, k), (R(480), R(480))))
            S.grid(ps, os.path.join(OUT, nm + "_turnaround.jpg"), 2)
        if "close" in kinds:
            lo, hi = bounds(g)
            sc = g.root.scale[0]
            cam.data.lens = 85.0
            S.aim(cam, (0, 0, 0.56 * sc + 0.30 * (hi.z - 0.93 * sc)), az=22, el=9, dist=2.5 * sc + 1.0 * (hi.z - 0.93 * sc))
            p = rend(nm + "_close", (R(760), R(760)))
            S.hstack([p], os.path.join(OUT, nm + "_closeup.jpg"))
        if "wire" in kinds:
            S.wire_override(True)
            cove.hide_render = True
            ps = []
            for k, az in enumerate((30, 150)):
                frame(cam, g, az, 12, top=0.10, bottom=0.90)
                ps.append(rend("%s_w%d" % (nm, k), (R(500), R(500)), 16))
            S.wire_override(False)
            cove.hide_render = False
            S.grid(ps, os.path.join(OUT, nm + "_wire.jpg"), 2)
        if "compare" in kinds and nm in COMPARE:
            ref, az, el, (top, bottom) = COMPARE[nm]
            extra = []
            if nm == "WorkerBlue":                       # the reference shows three workers side by side
                for k, (n2, y) in enumerate((("WorkerGreen", 1.12), ("WorkerOrange", 2.24))):
                    e = model.build_showcase(n2, at=(0.0, y))
                    extra.append(e)
                frame(cam, g, az, el, top=top, bottom=bottom, y=1.12, hf=bounds(g)[1].z / (bottom - top) * 1.18)
            elif nm.endswith("Gim"):
                frame(cam, g, az, el, top=0.14, bottom=0.86)
            else:
                frame(cam, g, az, el, top=top, bottom=bottom, hf=bounds(g)[1].z / (bottom - top))
            p = rend(nm + "_cmp", (R(720), R(720)))
            S.hstack([os.path.join(REFS, ref), p], os.path.join(OUT, "compare_%s.jpg" % nm), height=R(720))
            for e in extra:
                for o in e.objects():
                    bpy.data.objects.remove(o)
        if "poses" in kinds and nm in POSED:
            ps = []
            lo, hi = bounds(g)
            hf = max(hi.z * 1.45, (hi.y - lo.y) * 1.35)
            for k, pose in enumerate(("squash", "stretch", "walk", "overlap")):
                g.reset()
                if pose == "squash":
                    g.squash(0.30).eyes_set("blink").sway(pitch=0.20)
                elif pose == "stretch":
                    g.squash(-0.28).bob(dz=0.10).eyes_set("wide").sway(pitch=-0.2)
                    g.foot("L", lift=0.03, pitch=0.5).foot("R", lift=0.03, pitch=0.5)
                elif pose == "walk":
                    g.walk_pose(0.04).eyes_set("happy")
                else:
                    g.lean(fwd=-0.22, side=0.12).look(-0.6, 0.5).sway(pitch=0.45, roll=-0.35)
                    g.foot("R", fwd=0.10, lift=0.02, pitch=-0.35)
                cam.data.lens = 85.0
                S.aim(cam, (0, 0, hi.z * 0.52), az=(35, 35, 62, -30)[k], el=8, dist=hf * 85.0 / 36.0)
                ps.append(rend("%s_p%d" % (nm, k), (R(480), R(480))))
            g.reset()
            S.grid(ps, os.path.join(OUT, nm + "_poses.jpg"), 2)
        if "expr" in kinds and nm in POSED:
            ps = []
            sc = g.root.scale[0]
            for k, ex in enumerate(EXPR):
                g.reset()
                if ex == "highlights":
                    g.highlights(True)
                else:
                    g.eyes_set(ex)
                cam.data.lens = 85.0
                S.aim(cam, (0, 0, 0.53 * sc), az=0, el=4, dist=2.55 * sc)
                ps.append(rend("%s_e%d" % (nm, k), (R(334), R(250))))
            g.reset()
            S.grid(ps, os.path.join(OUT, nm + "_expressions.jpg"), 6)
        print("sheets %-12s %.0f s" % (nm, time.time() - t0), flush=True)

    if "lineup" in kinds and len(names) > 1:
        n = len(names)
        per = (n + 1) // 2
        for k, nm in enumerate(names):
            g = gims[nm]
            g.reset()
            row, colm = divmod(k, per)
            cnt = per if row == 0 else n - per
            y = (colm - (cnt - 1) / 2.0) * 1.28
            g.root.location = (1.35 if row == 1 else -0.15, y + (0.0 if row == 0 else 0.0), 0.0)
            g.root.rotation_euler = (0, 0, -0.06 * y)
            for o in g.objects():
                o.hide_render = False
        cam.data.lens = 70.0
        S.aim(cam, (0.4, 0, 0.55), az=0, el=14, dist=15.0 * max(per, 4) / 6.0)
        p = rend("lineup", (R(1600), R(800)))
        S.hstack([p], os.path.join(OUT, "cast_lineup.jpg"))
    for f in os.listdir(TMP):
        os.remove(os.path.join(TMP, f))
    os.rmdir(TMP)
    with open(os.path.join(OUT, "stats.txt"), "a") as fh:
        for nm, tr, bs in stats:
            fh.write("%-12s %6d tris  build %.2f s\n" % (nm, tr, bs))


if __name__ == "__main__":
    main()
