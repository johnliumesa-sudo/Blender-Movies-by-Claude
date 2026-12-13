"""Render the Golem's model sheets (Cycles, CPU) into ./sheets/.

    python render_sheet.py                 # everything, 1000 px, 96 samples
    python render_sheet.py 512 32          # quick pass
    python render_sheet.py 1000 96 roar,compare      # only some sheets

Sheets: turn_front / turn_34 / turn_side / turn_back (+ turnaround contact
sheet), head, chest, pose_roar / pose_slam / pose_stomp / pose_kneel,
corrupt, wire, compare_golem (reference | this model, same height).
"""
import math
import os
import sys
import time

import bpy
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import model  # noqa: E402

REF = "/home/user/gimkit_movie/refs/zip/villains_and_bosses/the_golem.jpg"
SHEETS = os.path.join(HERE, "sheets")


# --------------------------------------------------------------- studio ----
def _mat(name, color, rough=0.9):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = 0.0
    return m


def studio(res=1000, samples=96):
    """Neutral light-grey seamless studio: a big matte bowl (so the horizon never
    shows from any angle), a large soft key from above-front, a low fill, two
    rims.  Lights and camera hang on one pivot that turns for the turnaround."""
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    cy = sc.cycles
    cy.device = "CPU"
    cy.samples = samples
    cy.use_denoising = True
    try:
        cy.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        pass
    cy.max_bounces = 6
    cy.diffuse_bounces = 3
    cy.glossy_bounces = 2
    cy.use_adaptive_sampling = True
    cy.adaptive_threshold = 0.02
    sc.render.resolution_x = sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "JPEG"
    sc.render.image_settings.quality = 93
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    sc.render.threads_mode = "FIXED"
    sc.render.threads = 4
    # world: light grey to the camera, but only a dim ambient to the surfaces
    # (the reference has deep shadows under every boulder, yet a bright backdrop)
    w = bpy.data.worlds.new("studio")
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes["Background"]
    lp = nt.nodes.new("ShaderNodeLightPath")
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.inputs[6].default_value = (0.105, 0.11, 0.12, 1)
    mx.inputs[7].default_value = (0.60, 0.60, 0.61, 1)
    nt.links.new(lp.outputs["Is Camera Ray"], mx.inputs[0])
    nt.links.new(mx.outputs[2], bg.inputs[0])
    bg.inputs[1].default_value = 1.0
    sc.world = w
    # seamless bowl
    prof = [(0.0, 0.0), (14.0, 0.0)]
    for i in range(1, 13):
        a = math.radians(i * 7.5)
        prof.append((14.0 + 9.0 * math.sin(a), 9.0 - 9.0 * math.cos(a)))
    prof.append((23.0, 30.0))
    seg = 96
    verts, faces = [], []
    for r, z in prof:
        for k in range(seg):
            a = 2 * math.pi * k / seg
            verts.append((r * math.cos(a), r * math.sin(a), z))
    for i in range(len(prof) - 1):
        for k in range(seg):
            k2 = (k + 1) % seg
            faces.append((i * seg + k, i * seg + k2, (i + 1) * seg + k2, (i + 1) * seg + k))
    me = bpy.data.meshes.new("cyc")
    me.from_pydata(verts, [], faces)
    me.polygons.foreach_set("use_smooth", [True] * len(faces))
    cyc = bpy.data.objects.new("cyc", me)
    sc.collection.objects.link(cyc)
    cm = _mat("cyc", (0.17, 0.17, 0.172))
    cb = cm.node_tree.nodes["Principled BSDF"]
    cb.inputs["Emission Color"].default_value = (0.56, 0.56, 0.565, 1)
    cb.inputs["Emission Strength"].default_value = 1.0
    me.materials.append(cm)
    cyc.visible_diffuse = False          # the bright backdrop must not act as a giant fill light
    cyc.visible_glossy = False
    piv = bpy.data.objects.new("pivot", None)
    sc.collection.objects.link(piv)

    def light(name, kind, loc, energy, size, color=(1, 1, 1)):
        ld = bpy.data.lights.new(name, kind)
        ld.energy = energy
        ld.color = color
        if kind == "AREA":
            ld.shape = "DISK"
            ld.size = size
        ob = bpy.data.objects.new(name, ld)
        sc.collection.objects.link(ob)
        ob.location = loc
        d = Vector((0, 0, 1.9)) - Vector(loc)
        ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        ob.parent = piv
        return ob

    light("key", "AREA", (4.8, 6.4, 13.2), 2500, 7.0, (1.0, 0.985, 0.96))
    light("fill", "AREA", (9.0, -6.0, 4.0), 260, 8.0, (0.92, 0.96, 1.0))
    light("rimL", "AREA", (-7.0, 7.5, 6.5), 500, 5.0)
    light("rimR", "AREA", (-7.0, -7.5, 6.5), 420, 5.0)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam)
    cam.parent = piv
    cam.data.sensor_width = 36
    cam.data.sensor_fit = "HORIZONTAL"
    sc.camera = cam
    _bloom(sc)
    return sc


def _bloom(sc):
    """A touch of bloom on the glowing eyes / crystal, like the reference."""
    try:
        sc.use_nodes = True
        nt = sc.node_tree
        nt.nodes.clear()
        rl = nt.nodes.new("CompositorNodeRLayers")
        gl = nt.nodes.new("CompositorNodeGlare")
        co = nt.nodes.new("CompositorNodeComposite")
        if hasattr(gl, "glare_type"):
            gl.glare_type = "BLOOM" if "BLOOM" in [e.identifier for e in gl.bl_rna.properties["glare_type"].enum_items] else "FOG_GLOW"
        if "Strength" in gl.inputs:                      # Blender 4.4+
            for key, val in (("Threshold", 1.3), ("Strength", 0.35), ("Size", 0.45), ("Smoothness", 0.5)):
                gl.inputs[key].default_value = val
        else:
            gl.threshold = 1.3
            gl.mix = -0.6
            gl.size = 6
        nt.links.new(rl.outputs["Image"], gl.inputs["Image"])
        nt.links.new(gl.outputs["Image"], co.inputs["Image"])
    except Exception as e:           # bloom is cosmetic; never fail a render on it
        print("bloom disabled:", e)
        sc.use_nodes = False


# view: (azimuth deg, elevation deg, target, frame height m)
VIEWS = {
    "front": (0, 7, (0, 0, 1.732), 4.145),
    "34": (38, 7, (0, 0, 1.732), 4.145),
    "side": (90, 7, (0, 0, 1.732), 4.145),
    "back": (180, 7, (0, 0, 1.732), 4.145),
    "back34": (142, 7, (0, 0, 1.732), 4.145),
    "head": (22, 4, (0.25, 0, 2.98), 1.45),
    "headfront": (0, 4, (0.25, 0, 2.98), 1.25),
    "chest": (16, 2, (0.4, 0, 2.2), 1.9),
    "hand": (40, 5, (0.2, 1.3, 1.0), 1.6),
    "wide": (30, 9, (0.3, 0, 1.9), 5.6),
    "low": (30, -6, (0.3, 0, 2.0), 5.6),
}


def aim_camera(view, dist=15.0):
    az, el, tgt, fh = VIEWS[view] if isinstance(view, str) else view
    sc = bpy.context.scene
    piv = bpy.data.objects["pivot"]
    cam = sc.camera
    piv.rotation_euler = (0, 0, math.radians(az))
    e = math.radians(el)
    # camera lives in pivot space; the target is given in world space
    t = Vector(tgt)
    ca, sa = math.cos(math.radians(-az)), math.sin(math.radians(-az))
    tl = Vector((t.x * ca - t.y * sa, t.x * sa + t.y * ca, t.z))
    cam.location = tl + Vector((dist * math.cos(e), 0, dist * math.sin(e)))
    cam.rotation_euler = (tl - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 36.0 * dist / fh
    cam.data.clip_end = 200


def shot(g, view, path):
    aim_camera(view)
    sc = bpy.context.scene
    sc.render.filepath = path
    t = time.time()
    bpy.ops.render.render(write_still=True)
    print("rendered %s  (%.1fs)" % (path, time.time() - t))


def wire_material():
    m = bpy.data.materials.new("wire")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.9
    w = nt.nodes.new("ShaderNodeWireframe")
    w.use_pixel_size = True
    w.inputs[0].default_value = 0.9
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs[6].default_value = (0.62, 0.64, 0.66, 1)
    mix.inputs[7].default_value = (0.02, 0.03, 0.05, 1)
    nt.links.new(w.outputs[0], mix.inputs[0])
    nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    return m


# ------------------------------------------------------------ image tools --
def _load(path):
    im = bpy.data.images.load(path)
    w, h = im.size
    a = np.empty(w * h * 4, np.float32)
    im.pixels.foreach_get(a)
    bpy.data.images.remove(im)
    return a.reshape(h, w, 4)[::-1, :, :3]            # top row first


def _save(arr, path):
    h, w, _ = arr.shape
    im = bpy.data.images.new("out", w, h, alpha=False)
    rgba = np.ones((h, w, 4), np.float32)
    rgba[:, :, :3] = arr[::-1]
    im.pixels.foreach_set(rgba.ravel())
    im.filepath_raw = path
    im.file_format = "JPEG"
    im.save()
    bpy.data.images.remove(im)


def _resize(a, w, h):
    """box-filter resize (good enough for contact sheets)."""
    H, W, _ = a.shape
    ys = (np.arange(h) + 0.5) * H / h
    xs = (np.arange(w) + 0.5) * W / w
    y0 = np.clip(np.floor(ys - 0.5).astype(int), 0, H - 1)
    y1 = np.clip(y0 + 1, 0, H - 1)
    x0 = np.clip(np.floor(xs - 0.5).astype(int), 0, W - 1)
    x1 = np.clip(x0 + 1, 0, W - 1)
    fy = np.clip(ys - 0.5 - y0, 0, 1)[:, None, None]
    fx = np.clip(xs - 0.5 - x0, 0, 1)[None, :, None]
    return ((a[y0][:, x0] * (1 - fx) + a[y0][:, x1] * fx) * (1 - fy) +
            (a[y1][:, x0] * (1 - fx) + a[y1][:, x1] * fx) * fy)


def tile(paths, out, cols, cell):
    ims = [_resize(_load(p), cell, cell) for p in paths]
    rows = []
    for r in range(0, len(ims), cols):
        row = ims[r:r + cols]
        while len(row) < cols:
            row.append(np.ones_like(ims[0]))
        rows.append(np.concatenate(row, 1))
    _save(np.concatenate(rows, 0), out)


# ------------------------------------------------------------------ main ---
def main(res=1000, samples=96, only=None):
    os.makedirs(SHEETS, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = studio(res, samples)
    g = model.build_golem(verbose=True)
    P = lambda n: os.path.join(SHEETS, n + ".jpg")
    want = lambda n: only is None or n in only
    done = []

    def do(name, view, pose="stance", corrupt=0.0, wire=False):
        if not want(name):
            return
        model.apply_pose(g, pose)
        if pose != "kneel":
            model.set_eye_glow(g, 9.0)
            model.set_crystal_glow(g, 7.0)
        model.set_corrupt(g, corrupt)
        vl = bpy.context.view_layer
        vl.material_override = wire_material() if wire else None
        sc.use_nodes = not wire and sc.node_tree is not None
        shot(g, view, P(name))
        vl.material_override = None
        done.append(P(name))

    do("turn_front", "front")
    do("turn_34", "34")
    do("turn_side", "side")
    do("turn_back", "back")
    do("turn_back34", "back34")
    do("head", "head")
    do("chest", "chest")
    do("pose_roar", "wide", "roar")
    do("pose_slam", "wide", "slam")
    do("pose_stomp", "wide", "stomp")
    do("pose_kneel", "wide", "kneel")
    do("corrupt", "34", "roar", corrupt=1.0)
    do("wire", "34", wire=True)
    turn = [P(n) for n in ("turn_front", "turn_34", "turn_side", "turn_back")]
    if want("turnaround") and all(os.path.exists(p) for p in turn):
        tile(turn, P("turnaround"), 4, 500)
        done.append(P("turnaround"))
    poses = [P(n) for n in ("pose_roar", "pose_slam", "pose_stomp", "pose_kneel")]
    if want("poses") and all(os.path.exists(p) for p in poses):
        tile(poses, P("poses"), 2, 500)
        done.append(P("poses"))
    if want("compare") and os.path.exists(P("turn_front")):
        a = _resize(_load(REF), 1000, 1000)
        b = _resize(_load(P("turn_front")), 1000, 1000)
        _save(np.concatenate([a, b], 1), P("compare_golem"))
        done.append(P("compare_golem"))
    print("triangles", g["triangles"], "boulders", g["boulders"], "build %.2fs" % g["build_seconds"])
    return done


if __name__ == "__main__":
    a = sys.argv[1:]
    main(int(a[0]) if len(a) > 0 else 1000, int(a[1]) if len(a) > 1 else 96,
         set(a[2].split(",")) if len(a) > 2 else None)
