"""Render the Slime King model sheet (Cycles CPU) -> sheets/turnaround.jpg

    python render_sheet.py                # full sheet, 1400 px wide, 48 spp + denoise
    python render_sheet.py --quick        # 14 spp
    python render_sheet.py --only close   # re-render only some panels (front, side, 34, close), then restitch
    python render_sheet.py --pose         # extra sheet sheets/pose.jpg (squash, lean, jaw, arms, half-healed)

Rows: corrupted (front with kid / gim height markers, side, 3/4), healed (same), close-ups of both states.
Full-body panels are orthographic at the same scale (1 px = 1 cm), so heights can be read off directly.
"""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import model  # noqa: E402

SHEETS = os.path.join(HERE, "sheets")
PANELS = os.path.join(SHEETS, "panels")
M_PER_PX = 0.01
ROW_H = 450
# name: (azimuth deg, width px)
BODY_VIEWS = {"front": (0, 550), "side": (90, 400), "34": (38, 450)}
CLOSE = (700, 470)


def _mat(name, color, rough=0.9, emit=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = 0.1
    if emit:
        b.inputs["Emission Color"].default_value = (*color, 1)
        b.inputs["Emission Strength"].default_value = emit
    return m


def studio(samples):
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
    cy.max_bounces = 5
    cy.diffuse_bounces = 2
    cy.glossy_bounces = 2
    cy.transparent_max_bounces = 6
    cy.use_adaptive_sampling = True
    cy.adaptive_threshold = 0.03
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "JPEG"
    sc.render.image_settings.quality = 94
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    sc.render.threads_mode = "FIXED"
    sc.render.threads = 4
    w = bpy.data.worlds.new("studio")
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes["Background"]
    lp = nt.nodes.new("ShaderNodeLightPath")
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.inputs[6].default_value = (0.16, 0.165, 0.18, 1)
    mx.inputs[7].default_value = (0.60, 0.60, 0.61, 1)
    nt.links.new(lp.outputs["Is Camera Ray"], mx.inputs[0])
    nt.links.new(mx.outputs[2], bg.inputs[0])
    sc.world = w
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
    me.materials.append(_mat("cyc", (0.42, 0.42, 0.43), 0.95, emit=0.55))
    cyc.visible_diffuse = False
    cyc.visible_glossy = False
    piv = bpy.data.objects.new("pivot", None)
    sc.collection.objects.link(piv)

    def light(name, loc, energy, size, color=(1, 1, 1)):
        ld = bpy.data.lights.new(name, "AREA")
        ld.energy = energy
        ld.color = color
        ld.shape = "DISK"
        ld.size = size
        ob = bpy.data.objects.new(name, ld)
        sc.collection.objects.link(ob)
        ob.location = loc
        ob.rotation_euler = (Vector((0, 0, 1.9)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        ob.parent = piv
    light("key", (7.5, 5.5, 11.0), 2300, 7.0, (1.0, 0.985, 0.96))
    light("fill", (10.0, -6.0, 3.5), 650, 9.0, (0.92, 0.96, 1.0))
    light("rimL", (-7.0, 7.5, 6.5), 700, 5.0)
    light("rimR", (-7.0, -7.5, 6.5), 600, 5.0)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam)
    cam.parent = piv
    cam.data.clip_end = 200
    sc.camera = cam
    return sc, piv, cam


def text(body, loc, size, az=0.0, color=(0.08, 0.08, 0.1)):
    cu = bpy.data.curves.new("txt", "FONT")
    cu.body = body
    cu.size = size
    cu.align_x = "CENTER"
    cu.extrude = 0.005
    ob = bpy.data.objects.new("txt", cu)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = (math.radians(90), 0, math.radians(90 + az))
    cu.materials.append(_mat("txt", color, 0.9))
    return ob


def markers():
    """Height references standing beside him in the front view: a 1.45 m kid and a 0.95 m gim (matte cut-outs)."""
    sc = bpy.context.scene
    objs = []

    def cutout(name, outline, y0, color, depth=0.16):
        n = len(outline)
        verts = [(depth / 2, y0 + y, z) for y, z in outline] + [(-depth / 2, y0 + y, z) for y, z in outline]
        faces = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
        me = bpy.data.meshes.new(name)
        me.from_pydata(verts, [], faces)
        ob = bpy.data.objects.new(name, me)
        sc.collection.objects.link(ob)
        me.materials.append(_mat(name, color, 0.85))
        bv = ob.modifiers.new("b", "BEVEL")
        bv.width = 0.02
        bv.segments = 2
        objs.append(ob)
        return ob
    # kid: legs, torso, arms, neck, round head (1.45 m)
    head = [(0.15 * math.cos(a), 1.28 + 0.17 * math.sin(a)) for a in [math.radians(d) for d in range(-60, 241, 20)]]
    kid = [(0.03, 0.0), (0.17, 0.0), (0.18, 0.62), (0.20, 0.66), (0.29, 0.62), (0.33, 0.66), (0.24, 1.06), (0.12, 1.10), (0.06, 1.12)]
    kid = kid + head + [(-y, z) for y, z in kid[::-1]] + [(-0.03, 0.0), (-0.02, 0.55), (0.02, 0.55)]
    cutout("kid", kid, 2.42, (0.25, 0.42, 0.72))
    def se(a, n=0.6):
        return math.copysign(abs(a) ** n, a)
    gim = [(0.31 * se(math.cos(a)), 0.475 + 0.475 * se(math.sin(a))) for a in [math.radians(d) for d in range(0, 360, 10)]]
    cutout("gim", gim, 3.06, (0.86, 0.55, 0.20))
    for dy in (-0.11, 0.11):
        eye = [(0.045 * math.cos(a), 0.62 + 0.075 * math.sin(a)) for a in [math.radians(d) for d in range(0, 360, 30)]]
        cutout("gim_eye", eye, 3.06 + dy, (0.05, 0.05, 0.06), depth=0.2)
    objs.append(text("KID 1.45", (0.1, 2.42, 1.52), 0.16))
    objs.append(text("GIM 0.95", (0.1, 3.08, 1.02), 0.14))
    # tick posts
    return objs


def aim_body(piv, cam, az, width_px, markers_on):
    cam.data.type = "ORTHO"
    piv.rotation_euler = (0, 0, math.radians(az))
    w_m, h_m = width_px * M_PER_PX, ROW_H * M_PER_PX
    cy = 0.70 if markers_on else (0.0 if az else 0.0)
    cx = 0.12 if az else 0.0
    tgt = Vector((0, cy, h_m / 2 - 0.22)) if az == 0 else Vector((0, -cx if az == 90 else 0.0, h_m / 2 - 0.22))
    e = math.radians(4)
    cam.location = tgt + Vector((12 * math.cos(e), 0, 12 * math.sin(e)))
    cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.ortho_scale = max(w_m, h_m)
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = width_px, ROW_H


def aim_close(piv, cam, S):
    cam.data.type = "PERSP"
    piv.rotation_euler = (0, 0, math.radians(20))
    tgt = Vector((0.25 * S, 0.0, 0.79 * S))
    e = math.radians(3)
    dist = 12.5
    cam.location = tgt + Vector((dist * math.cos(e), 0, dist * math.sin(e)))
    cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.sensor_width = 36
    frame_w = 1.16 * S
    cam.data.lens = 36.0 * dist / frame_w
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = CLOSE


def load_image(path):
    img = bpy.data.images.load(path)
    w, h = img.size
    px = np.empty(w * h * 4, dtype=np.float32)
    img.pixels.foreach_get(px)
    bpy.data.images.remove(img)
    return px.reshape(h, w, 4)[::-1, :, :3].copy()


def save_image(arr, path):
    h, w = arr.shape[:2]
    img = bpy.data.images.new("out", w, h, alpha=False)
    px = np.ones((h, w, 4), dtype=np.float32)
    px[:, :, :3] = arr[::-1]
    img.pixels.foreach_set(px.ravel())
    sc = bpy.context.scene
    sc.render.image_settings.file_format = "JPEG"
    sc.render.image_settings.quality = 93
    img.save_render(path, scene=sc)
    bpy.data.images.remove(img)


def render(path):
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


def main():
    args = sys.argv[1:]
    quick = "--quick" in args
    only = None
    if "--only" in args:
        only = set(args[args.index("--only") + 1].split(","))
    os.makedirs(PANELS, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc, piv, cam = studio(14 if quick else 48)
    rig = model.build_slime_king("SlimeKing")
    S = rig["scale"]
    mk = markers()
    labels = {st: text(st.upper() if st == "healed" else "CORRUPTED", (0.1, -1.30, 4.04), 0.19) for st in ("corrupt", "healed")}
    if "--back" in args:
        for ob in mk + list(labels.values()):
            ob.hide_render = True
        ims = []
        for st in ("corrupt", "healed"):
            model.set_state(rig, st, 1.0)
            for az in (180, 142):
                aim_body(piv, cam, az, 450, False)
                p = os.path.join(PANELS, "back_%s_%d.jpg" % (st, az))
                render(p)
                ims.append(load_image(p))
        save_image(np.hstack(ims), os.path.join(SHEETS, "back.jpg"))
        return
    if "--pose" in args:
        for ob in mk + list(labels.values()):
            ob.hide_render = True
        ims = []
        for i, (kw, heal) in enumerate((
                (dict(squash=0.28, jaw=0.2, arm_l=(0.5, 0.2, 0.3), arm_r=(0.5, 0.2, 0.3)), 0.0),
                (dict(squash=-0.2, lean_fwd=0.35, jaw=1.0, brow=(-0.5, 1.0), arm_l=(1.2, 0.5, 0.5), arm_r=(0.9, 0.6, -0.3)), 0.0),
                (dict(lean_side=0.3, twist=0.3, blink=0.6, arm_r=(1.4, 0.0, 0.4), look=(0.3, 0.1)), 0.5),
                (dict(squash=-0.08, jaw=0.7, brow=(1.0, -0.3), arm_l=(1.5, 0.3, 0.6), arm_r=(1.5, 0.3, 0.6), look=(-0.2, 0.2)), 1.0))):
            model.set_state(rig, "healed", heal)
            model.pose(rig, **kw)
            aim_body(piv, cam, 30, 350, False)
            sc.render.resolution_y = ROW_H + 60
            cam.data.ortho_scale = (ROW_H + 60) * M_PER_PX * 1.12
            cam.location.z += 0.5
            p = os.path.join(PANELS, "pose_%d.jpg" % i)
            render(p)
            ims.append(load_image(p))
        save_image(np.hstack(ims), os.path.join(SHEETS, "pose.jpg"))
        print("wrote", os.path.join(SHEETS, "pose.jpg"))
        return
    for st in ("corrupt", "healed"):
        model.set_state(rig, st, 1.0)
        for other, ob in labels.items():
            ob.hide_render = True
        for v, (az, wpx) in BODY_VIEWS.items():
            if only and v not in only:
                continue
            for ob in mk:
                ob.hide_render = (v != "front")
            labels[st].hide_render = (v != "front")
            aim_body(piv, cam, az, wpx, v == "front")
            render(os.path.join(PANELS, "%s_%s.jpg" % (st, v)))
        if not only or "close" in only:
            for ob in mk + list(labels.values()):
                ob.hide_render = True
            aim_close(piv, cam, S)
            render(os.path.join(PANELS, "%s_close.jpg" % st))
    rows = []
    for st in ("corrupt", "healed"):
        rows.append(np.hstack([load_image(os.path.join(PANELS, "%s_%s.jpg" % (st, v))) for v in BODY_VIEWS]))
    rows.append(np.hstack([load_image(os.path.join(PANELS, "%s_close.jpg" % st)) for st in ("corrupt", "healed")]))
    sheet = np.vstack(rows)
    save_image(sheet, os.path.join(SHEETS, "turnaround.jpg"))
    print("wrote", os.path.join(SHEETS, "turnaround.jpg"), sheet.shape)


if __name__ == "__main__":
    main()
