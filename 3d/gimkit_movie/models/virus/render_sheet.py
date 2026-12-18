"""Renders sheets/virus.jpg: wide (with a gim and a kid for scale), close-up, reveal 0 / 0.5 / 1,
a Fogged gim and Glitch.

    python render_sheet.py [--samples 24] [--only wide,close,r0,r5,r1,fog,glitch] [--frame 37] [--scale 1.0]
"""
import importlib.util
import math
import os
import sys
import time

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import model as VM                                             # noqa: E402

MODELS = os.path.dirname(HERE)


def _load(name, path):
    d = os.path.dirname(path)
    if d not in sys.path:
        sys.path.append(d)
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


S = _load("gim_studio", os.path.join(MODELS, "gims", "gim_studio.py"))
GM = _load("gims_model", os.path.join(MODELS, "gims", "model.py"))


def tree(o):
    return [o] + list(o.children_recursive)


def light(name, loc, target, size, energy, col=(1, 1, 1)):
    L = bpy.data.lights.new(name, "AREA")
    L.shape, L.size, L.energy, L.color = "DISK", size, energy, col
    o = bpy.data.objects.new(name, L)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o


def main():
    argv = sys.argv[1:]
    opt = {"--samples": "24", "--only": "", "--frame": "37", "--scale": "1.0"}
    for i, a in enumerate(argv):
        if a in opt:
            opt[a] = argv[i + 1]
    samples, frame, sc_ = int(opt["--samples"]), int(opt["--frame"]), float(opt["--scale"])
    only = set(opt["--only"].split(",")) if opt["--only"] else None
    t0 = time.time()
    sc = S.reset_scene()
    sc.render.threads = int(os.environ.get("GIM_THREADS", "3"))
    S.studio(grey=0.80)
    cam = S.camera(85.0)
    # the Virus is tall and dark: its own key, and a violet rim from behind
    light("v_key", (5.0, -3.0, 5.0), (0, 0, 1.8), 4.0, 420.0, (1.0, 0.97, 0.95))
    light("v_fill", (5.0, 4.0, 2.0), (0, 0, 1.6), 5.0, 160.0, (0.9, 0.93, 1.0))
    light("v_rim", (-3.5, 2.5, 4.0), (0, 0, 2.0), 2.5, 500.0, (0.75, 0.55, 1.0))

    v = VM.build_virus("Virus")
    print("virus tris", v.tris, "built in %.2fs" % (time.time() - t0))
    groups = {"virus": tree(v.root)}

    plain = GM.build_gim({"name": "Towns", "body": "#3fb8a6", "at": (0.9, -1.55), "heading": 0.5})
    plain.eyes_set("wide")
    groups["scale"] = tree(plain.root)
    try:
        HM = _load("human_model", os.path.join(MODELS, "human_topo", "model.py"))
        jack = HM.build_human(HM.JACK, name="Jack", location=(0.9, 1.6, 0))
        HM.pose(jack, {"UpperArm_L": (0, 0, -1.25), "UpperArm_R": (0, 0, 1.25), "Head": (0.25, 0.3, 0)})
        groups["scale"] += [jack["armature"]] + list(jack["armature"].children_recursive) + list(jack["meshes"])
    except Exception as ex:                                      # the sheet must not depend on another asset
        print("kid not available:", repr(ex))
    fog = GM.build_gim({"name": "Fogged", "body": "#e8a23c"})
    VM.fog_gim(fog)
    groups["fog"] = tree(fog.root)
    gl = GM.build_gim({"name": "Glitch", "body": "#d34b4b", "brows": {"angle": 0.4}})
    VM.glitch_gim(gl)
    groups["glitch"] = tree(gl.root)
    for f in (frame, frame + 4, frame + 9):                      # drivers: swirl turns, glitch groups flicker
        sc.frame_set(f)
        bpy.context.view_layer.update()
        print("frame", f, "funnel rot %.2f" % v.layers[1].matrix_world.to_euler().z,
              "glitch groups on:", [round(o.matrix_world.to_scale().x, 1) for o in groups["glitch"] if "_glitch" in o.name])
    sc.frame_set(frame)

    def show(*names):
        for k, objs in groups.items():
            for o in set(objs):
                o.hide_render = k not in names

    W = lambda x: int(round(x * sc_))
    hood = (0.0, 0.0, 1.88)
    panels = [
        ("wide", (W(700), W(520)), ("virus", "scale"), dict(target=(0, 0.05, 1.42), az=-8, el=4, dist=11.2), 0.0),
        ("close", (W(700), W(520)), ("virus",), dict(target=(0, 0, 1.92), az=-22, el=2, dist=5.3), 0.0),
        ("r0", (W(280), W(340)), ("virus",), dict(target=hood, az=0, el=0, dist=4.9), 0.0),
        ("r5", (W(280), W(340)), ("virus",), dict(target=hood, az=0, el=0, dist=4.9), 0.5),
        ("r1", (W(280), W(340)), ("virus",), dict(target=hood, az=0, el=0, dist=4.9), 1.0),
        ("fog", (W(280), W(340)), ("fog",), dict(target=(0, 0, 0.62), az=-24, el=8, dist=5.0), 0.0),
        ("glitch", (W(280), W(340)), ("glitch",), dict(target=(0, 0, 0.50), az=-28, el=8, dist=4.4), 0.0),
        # second sheet: turnaround, mask detail, Glitch on two other frames (flicker)
        ("t0", (W(350), W(430)), ("virus",), dict(target=(0, 0, 1.45), az=0, el=4, dist=10.2), 0.0),
        ("t45", (W(350), W(430)), ("virus",), dict(target=(0, 0, 1.45), az=0, el=4, dist=10.2, turn=50), 0.0),
        ("t90", (W(350), W(430)), ("virus",), dict(target=(0, 0, 1.45), az=0, el=4, dist=10.2, turn=90), 0.0),
        ("t180", (W(350), W(430)), ("virus",), dict(target=(0, 0, 1.45), az=0, el=4, dist=10.2, turn=180), 0.0),
        ("mask", (W(466), W(400)), ("virus",), dict(target=(0.3, 0, 1.86), az=-32, el=3, dist=3.3), 1.0),
        ("gl_a", (W(467), W(400)), ("glitch",), dict(target=(0, 0, 0.50), az=35, el=10, dist=3.9), 0.0, frame + 4),
        ("gl_b", (W(467), W(400)), ("glitch",), dict(target=(0, 0, 0.50), az=150, el=10, dist=3.9), 0.0, frame + 9),
    ]
    tmp = os.path.join(HERE, "sheets", "_tmp")
    os.makedirs(tmp, exist_ok=True)
    paths = {}
    for name, res, grp, cam_kw, rev, *fr in panels:
        p = os.path.join(tmp, name + ".jpg")
        paths[name] = p
        if only and name not in only:
            continue
        show(*grp)
        cam_kw = dict(cam_kw)
        v.root.rotation_euler = (0, 0, math.radians(cam_kw.pop("turn", 0.0)))
        sc.frame_set(fr[0] if fr else frame)
        VM.set_reveal(rev, v)
        S.aim(cam, **cam_kw)
        t1 = time.time()
        S.render(p, res, samples)
        print("panel %s %.1fs" % (name, time.time() - t1))
    first = ("wide", "close", "r0", "r5", "r1", "fog", "glitch")
    if all(os.path.exists(paths[k]) for k in ("t0", "t45", "t90", "t180", "mask", "gl_a", "gl_b")):
        top, bot = os.path.join(tmp, "top2.jpg"), os.path.join(tmp, "bot2.jpg")
        S.hstack([paths[k] for k in ("t0", "t45", "t90", "t180")], top)
        S.hstack([paths[k] for k in ("mask", "gl_a", "gl_b")], bot)
        out = os.path.join(HERE, "sheets", "virus_turn.jpg")
        S.ffmpeg(["-i", top, "-i", bot, "-filter_complex", "[0][1]vstack=inputs=2", "-q:v", "2", out])
        print("sheet", out)
    if all(os.path.exists(paths[k]) for k in first):
        top, bot = os.path.join(tmp, "top.jpg"), os.path.join(tmp, "bot.jpg")
        S.hstack([paths["wide"], paths["close"]], top)
        S.hstack([paths[k] for k in ("r0", "r5", "r1", "fog", "glitch")], bot)
        out = os.path.join(HERE, "sheets", "virus.jpg")
        S.ffmpeg(["-i", top, "-i", bot, "-filter_complex", "[0][1]vstack=inputs=2", "-q:v", "2", out])
        print("sheet", out)
    print("total %.1fs" % (time.time() - t0))


if __name__ == "__main__":
    main()
