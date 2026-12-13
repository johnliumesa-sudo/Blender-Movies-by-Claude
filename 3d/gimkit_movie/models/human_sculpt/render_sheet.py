"""Render the Jack model sheet into sheets/ (Cycles, CPU).

    python render_sheet.py                      # everything, final quality
    python render_sheet.py --quick              # 512 px / 32 samples previews
    python render_sheet.py --only face,pose_sit # a subset
    python render_sheet.py --out /some/dir      # write somewhere else
    python render_sheet.py --skip-existing      # only render the sheets that are missing

One Blender process, one build of the character; poses are applied to the same rig.
"""
import bpy, math, os, sys, time
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import model as M

REF = "/home/user/gimkit_movie/refs/zip/kids/jack_benson_tpose.jpg"
D = math.radians


# ------------------------------------------------------------------------------------------------ studio
def studio(samples=96):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = samples; sc.cycles.use_denoising = True
    sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.04
    sc.cycles.max_bounces = 4; sc.render.threads_mode = "FIXED"; sc.render.threads = 4
    sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"
    sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 92
    w = bpy.data.worlds.new("Studio"); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (0.86, 0.87, 0.90, 1); bg.inputs[1].default_value = 0.22
    rig = bpy.data.objects.new("light_rig", None); sc.collection.objects.link(rig)

    def area(name, loc, size, power, col=(1, 1, 1)):
        L = bpy.data.lights.new(name, "AREA"); L.size = size; L.energy = power; L.color = col
        o = bpy.data.objects.new(name, L); sc.collection.objects.link(o); o.location = loc
        o.rotation_euler = (Vector((0, 0, 0.9)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        o.parent = rig
        return o
    area("key", (3.4, -2.6, 3.6), 1.6, 185, (1.0, 0.98, 0.95))
    area("fill", (3.0, 3.2, 1.4), 4.0, 30, (0.93, 0.96, 1.0))
    area("rim", (-3.0, 1.2, 3.2), 1.5, 110)
    # seamless cyclorama, parented to the rig so the "turntable" turns the studio, not the character
    n = 24
    prof = [(7.0, 0.0), (-3.0, 0.0)] + [(-3 - 1.5 * math.sin(i * math.pi / 2 / n), 1.5 - 1.5 * math.cos(i * math.pi / 2 / n)) for i in range(1, n + 1)] + [(-4.5, 9.0)]
    V = [(x, y, z) for y in (-10, 10) for (x, z) in prof]; k = len(prof)
    Fc = [(i, i + 1, k + i + 1, k + i) for i in range(k - 1)]
    me = bpy.data.meshes.new("cyc"); me.from_pydata(V, [], Fc); me.shade_smooth()
    cyc = bpy.data.objects.new("cyc", me); sc.collection.objects.link(cyc); cyc.parent = rig
    m = bpy.data.materials.new("cyc"); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (0.74, 0.74, 0.75, 1); b.inputs["Roughness"].default_value = 0.95
    b.inputs["Specular IOR Level"].default_value = 0.1
    me.materials.append(m)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
    cam.parent = rig
    return rig


def shot(path, rig, center, height, turn=0.0, elev=0.0, res=(1000, 1000), persp=None):
    """Render. turn = degrees the camera orbits to the character's right (0 = front, 90 = side, 180 = back).
    The whole studio (lights + backdrop + camera) turns with it, so every view is lit the same way."""
    sc = bpy.context.scene; cam = sc.camera
    rig.rotation_euler = (0, 0, -D(turn))
    e = D(elev)
    v = Vector((math.cos(e), 0, math.sin(e))); c = Vector(center)
    # camera is a child of the rig: express the target in rig space
    inv = rig.rotation_euler.to_matrix().inverted()
    c_l = inv @ c
    if persp:
        cam.data.type = "PERSP"; cam.data.lens = persp; cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 24
        dist = height * persp / 24.0
    else:
        cam.data.type = "ORTHO"; cam.data.ortho_scale = height * max(1.0, res[0] / res[1]); dist = 5.0
    cam.location = c_l + v * dist; cam.rotation_euler = (-v).to_track_quat("-Z", "Y").to_euler()
    sc.render.resolution_x, sc.render.resolution_y = res; sc.render.filepath = path
    bpy.ops.render.render(write_still=True)


# ------------------------------------------------------------------------------------------------ images
def load(path):
    im = bpy.data.images.load(path); w, h = im.size
    a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a)
    a = a.reshape(h, w, 4)[::-1].copy(); bpy.data.images.remove(im)
    return a


def save(a, path):
    h, w = a.shape[:2]; im = bpy.data.images.new("out", w, h, alpha=False)
    im.pixels.foreach_set(np.ascontiguousarray(a[::-1], dtype=np.float32).ravel())
    sc = bpy.context.scene
    im.save_render(path, scene=sc); bpy.data.images.remove(im)


def resize(a, h2):
    h, w = a.shape[:2]; w2 = int(round(w * h2 / h))
    ys = (np.arange(h2) + 0.5) * h / h2 - 0.5; xs = (np.arange(w2) + 0.5) * w / w2 - 0.5
    y0 = np.clip(np.floor(ys).astype(int), 0, h - 2); x0 = np.clip(np.floor(xs).astype(int), 0, w - 2)
    fy = np.clip(ys - y0, 0, 1)[:, None, None]; fx = np.clip(xs - x0, 0, 1)[None, :, None]
    A = a[y0][:, x0]; B = a[y0][:, x0 + 1]; C = a[y0 + 1][:, x0]; E = a[y0 + 1][:, x0 + 1]
    return (A * (1 - fx) + B * fx) * (1 - fy) + (C * (1 - fx) + E * fx) * fy


def montage(paths, out, gap=6):
    ims = [load(p) for p in paths]; h = min(i.shape[0] for i in ims)
    parts = []
    for i, im in enumerate(ims):
        if i:
            parts.append(np.ones((h, gap, 4), np.float32))
        parts.append(im[:h])
    save(np.concatenate(parts, 1), out)


# ------------------------------------------------------------------------------------------------ poses
def pose_walk(J):
    return {"Hips": (D(-3), D(-7), 0), "Spine": (D(2), D(5), 0), "Chest": (D(2), D(9), 0), "Neck": (D(-2), D(-4), 0), "Head": (D(-2), D(-3), 0),
            "Thigh_L": (D(30), 0, D(-2)), "Shin_L": (D(-14), 0, 0), "Foot_L": (D(-10), 0, 0),
            "Thigh_R": (D(-24), 0, D(2)), "Shin_R": (D(-36), 0, 0), "Foot_R": (D(18), 0, 0), "Toe_R": (D(24), 0, 0),
            "UpperArm_L": (D(-26), 0, D(-76)), "ForeArm_L": (0, D(-22), 0), "Hand_L": (0, 0, 0),
            "UpperArm_R": (D(30), 0, D(76)), "ForeArm_R": (0, D(46), 0),
            "lift": -0.022}


def pose_sit(J):
    seat = J["Shin_L"][2] + 0.035
    return {"Hips": (D(-6), 0, 0), "Spine": (D(3), 0, 0), "Chest": (D(3), 0, 0), "Head": (D(4), D(12), 0),
            "Thigh_L": (D(90 - 6 + 6), 0, D(-6)), "Shin_L": (D(-90), 0, 0), "Foot_L": (D(0), 0, 0),
            "Thigh_R": (D(90 - 6 + 6), 0, D(6)), "Shin_R": (D(-90), 0, 0),
            "UpperArm_L": (D(18), 0, D(-70)), "ForeArm_L": (0, D(-62), 0),
            "UpperArm_R": (D(18), 0, D(70)), "ForeArm_R": (0, D(62), 0),
            "lift": seat - J["Thigh_L"][2] + 0.060}


def pose_reach(J):
    return {"Hips": (0, D(-6), D(-3)), "Spine": (D(3), D(12), D(-4)), "Chest": (D(5), D(16), D(-5)), "Neck": (D(8), D(4), 0), "Head": (D(16), D(12), 0),
            "Clav_L": (0, 0, D(24)), "UpperArm_L": (D(0), D(-12), D(72)), "ForeArm_L": (0, D(-10), D(4)), "Hand_L": (0, 0, D(8)),
            "Clav_R": (0, 0, D(4)), "UpperArm_R": (0, D(-18), D(50)), "ForeArm_R": (0, D(38), D(74)), "Hand_R": (0, D(10), D(-25)),
            "Thigh_L": (D(4), 0, D(-5)), "Thigh_R": (D(-4), 0, D(7)), "Shin_R": (D(-6), 0, 0)}


def pose_bend(J):
    """Stress test: 110 degree elbow and knee."""
    return {"UpperArm_L": (0, 0, D(-30)), "ForeArm_L": (0, D(-110), 0), "UpperArm_R": (0, D(40), D(10)), "ForeArm_R": (0, D(110), 0),
            "Thigh_L": (D(70), 0, 0), "Shin_L": (D(-110), 0, 0), "Head": (0, D(50), 0), "Neck": (0, D(20), 0)}


def add_box(z_top, size=(0.34, 0.50), x=-0.07):
    me = bpy.data.meshes.new("seat")
    hx, hy = size[0] / 2, size[1] / 2
    V = [(x + sx * hx, sy * hy, z) for z in (0, z_top) for sx in (-1, 1) for sy in (-1, 1)]
    me.from_pydata(V, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    o = bpy.data.objects.new("seat", me); bpy.context.scene.collection.objects.link(o)
    m = bpy.data.materials.new("seat"); m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.55, 0.50, 0.44, 1)
    m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.9
    me.materials.append(m)
    return o


def wire_override():
    m = bpy.data.materials.new("wire"); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.9; b.inputs["Specular IOR Level"].default_value = 0.1
    w = nt.nodes.new("ShaderNodeWireframe"); w.use_pixel_size = True; w.inputs[0].default_value = 0.9
    mix = nt.nodes.new("ShaderNodeMixRGB"); mix.inputs[1].default_value = (0.80, 0.82, 0.86, 1); mix.inputs[2].default_value = (0.03, 0.05, 0.10, 1)
    nt.links.new(w.outputs[0], mix.inputs[0]); nt.links.new(mix.outputs[0], b.inputs["Base Color"])
    return m


# ------------------------------------------------------------------------------------------------ main
def main(argv):
    quick = "--quick" in argv
    out = os.path.join(HERE, "sheets")
    only = None
    if "--out" in argv:
        out = argv[argv.index("--out") + 1]
    if "--only" in argv:
        only = set(argv[argv.index("--only") + 1].split(","))
    os.makedirs(out, exist_ok=True)
    skip = "--skip-existing" in argv
    want = lambda n: (only is None or n in only) and not (skip and os.path.exists(os.path.join(out, n + ".jpg")))
    P = lambda n: os.path.join(out, n + ".jpg")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    t0 = time.time()
    jack = M.build_human(M.JACK, name="Jack")
    arm, face, J = jack["armature"], jack["face"], jack["joints"]
    print("BUILD %.1f s, %d triangles, %d meshes" % (jack["seconds"], jack["tris"], len(jack["meshes"])))
    rig = studio(32 if quick else 64)
    S = 0.512 if quick else 1.0
    R = lambda w, h: (int(w * S), int(h * S))
    body_c, body_h = (0, 0, 0.767), 1.773                 # same framing as the reference image

    for name, turn in (("turn_front", 0), ("turn_34", 40), ("turn_side", 90), ("turn_back", 180)):
        if want(name):
            shot(P(name), rig, body_c, body_h, turn, 5, R(1000, 1000), persp=110)
    hz = J["chin_z"] + 0.42 * J["hh"]
    if want("face"):
        shot(P("face"), rig, (0, 0, hz - 0.035), 0.56, 33, 4, R(1000, 1000), persp=85)
    if want("hands_feet"):
        hy = J["Hand_L"][1] + 0.07
        shot(P("_hand"), rig, (0.0, hy, J["Hand_L"][2] - 0.005), 0.26, -28, 38, R(600, 600), persp=85)
        shot(P("_feet"), rig, (0.035, 0, 0.085), 0.30, 32, 22, R(780, 600), persp=85)
        montage([P("_hand"), P("_feet")], P("hands_feet"))
    if want("wire"):
        vl = bpy.context.view_layer; vl.material_override = wire_override()
        bpy.data.objects["cyc"].hide_render = True
        shot(P("_wire_a"), rig, body_c, body_h, 30, 5, R(640, 800), persp=110)
        shot(P("_wire_b"), rig, (0, 0, hz - 0.06), 0.62, 30, 4, R(640, 800), persp=85)
        vl.material_override = None; bpy.data.objects["cyc"].hide_render = False
        montage([P("_wire_a"), P("_wire_b")], P("wire"))
    if want("expressions"):
        tiles = []
        for i, ex in enumerate(("neutral", "happy", "scared", "angry", "talk", "blink")):
            face.expression(ex)
            if ex == "scared":
                face.look(0.0, 0.15)
            shot(P("_ex%d" % i), rig, (0, 0, hz - 0.02), 0.44, 14, 2, R(400, 480), persp=85)
            tiles.append(P("_ex%d" % i)); face.reset()
        montage(tiles, P("expressions"))
    if want("pose_walk"):
        M.apply_pose(arm, pose_walk(J)); face.expression("happy", strength=0.5); face.look(0.3, 0)
        shot(P("pose_walk"), rig, (0.05, 0, 0.76), 1.72, 62, 4, R(800, 800))
    if want("pose_reach"):
        M.apply_pose(arm, pose_reach(J)); face.expression("happy"); face.look(0.4, 0.5)
        shot(P("pose_reach"), rig, (0, 0.03, 0.90), 2.0, 12, 4, R(800, 800))
    if want("pose_bend"):
        M.apply_pose(arm, pose_bend(J)); face.reset()
        shot(P("pose_bend"), rig, (0, 0, 0.78), 1.75, 50, 6, R(800, 800))
    if want("pose_sit"):
        p = pose_sit(J); M.apply_pose(arm, p); face.expression("talk", strength=0.6); face.look(0.5, 0.1)
        seat = add_box(J["Thigh_L"][2] + p["lift"] - 0.078)
        shot(P("pose_sit"), rig, (0.08, 0, 0.56), 1.36, 55, 8, R(800, 800))
        bpy.data.objects.remove(seat)
    M.apply_pose(arm, {}); face.reset()
    if want("compare") and os.path.exists(P("turn_front")):
        a = load(P("turn_front")); r = resize(load(REF), a.shape[0])
        save(np.concatenate([r, np.ones((a.shape[0], 8, 4), np.float32), a], 1), P("compare"))
    for f in os.listdir(out):
        if f.startswith("_") and f.endswith(".jpg"):
            os.remove(os.path.join(out, f))
    print("SHEET done in %.0f s -> %s" % (time.time() - t0, out))


if __name__ == "__main__":
    main(sys.argv[1:])
