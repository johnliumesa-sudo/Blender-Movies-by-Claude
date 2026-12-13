"""Neutral light-grey seamless studio + camera / render helpers used by render_sheet.py."""
import math
import os
import subprocess

import bpy
import numpy as np
from mathutils import Vector


def reset_scene():
    """Empty scene with Cycles/CPU set up for the sheets."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        pass
    sc.cycles.max_bounces = 6
    sc.cycles.diffuse_bounces = 3
    sc.cycles.glossy_bounces = 3
    sc.cycles.transparent_max_bounces = 8
    sc.cycles.caustics_reflective = False
    sc.cycles.caustics_refractive = False
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.02
    sc.render.threads_mode = "FIXED"
    sc.render.threads = int(os.environ.get("GIM_THREADS", "3"))
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    sc.render.image_settings.file_format = "JPEG"
    sc.render.image_settings.quality = 92
    sc.render.film_transparent = False
    return sc


def _obj(name, data):
    o = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(o)
    return o


def studio(grey=0.86):
    """Seamless cove (floor + curved back wall), soft key, fill and rim lights, grey world."""
    sc = bpy.context.scene
    w = bpy.data.worlds.new("studio")
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (0.82, 0.83, 0.85, 1)
    bg.inputs[1].default_value = 0.40
    sc.world = w
    # cove: profile swept along Y.  The camera sits on +X looking toward -X.
    prof = [(14.0, 0.0), (-3.0, 0.0)]
    for k in range(1, 13):
        a = k / 12 * math.pi / 2
        prof.append((-3.0 - 3.0 * math.sin(a), 3.0 - 3.0 * math.cos(a)))
    prof.append((-6.0, 16.0))
    V, F = [], []
    for i, (x, z) in enumerate(prof):
        V += [(x, -16.0, z), (x, 16.0, z)]
        if i:
            F.append((2 * i - 2, 2 * i - 1, 2 * i + 1, 2 * i))
    me = bpy.data.meshes.new("cove")
    me.from_pydata(V, [], F)
    for p in me.polygons:
        p.use_smooth = True
    m = bpy.data.materials.new("cove")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (grey, grey, grey * 1.005, 1)
    b.inputs["Roughness"].default_value = 0.9
    b.inputs["Specular IOR Level"].default_value = 0.1
    me.materials.append(m)
    cove = _obj("cove", me)

    def area(name, loc, size, energy, col=(1, 1, 1), target=(0, 0, 0.45)):
        L = bpy.data.lights.new(name, "AREA")
        L.shape = "DISK"
        L.size = size
        L.energy = energy
        L.color = col
        o = _obj(name, L)
        o.location = loc
        d = Vector(target) - Vector(loc)
        o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        return o

    lights = [
        area("key", (3.2, -2.6, 3.6), 3.4, 115.0, (1.0, 0.985, 0.96)),
        area("fill", (3.5, 3.6, 1.6), 5.0, 34.0, (0.95, 0.97, 1.0)),
        area("top", (0.3, 0.0, 5.0), 5.0, 40.0),
        area("rim", (-3.2, 2.4, 2.6), 2.0, 60.0, (1.0, 1.0, 1.0)),
    ]
    return cove, lights


def camera(lens=85.0):
    cam = bpy.data.cameras.new("cam")
    cam.lens = lens
    cam.sensor_width = 36.0
    cam.clip_start = 0.05
    cam.clip_end = 200.0
    o = _obj("cam", cam)
    bpy.context.scene.camera = o
    return o


def aim(cam, target=(0, 0, 0.47), az=0.0, el=7.0, dist=4.4):
    """Orbit camera: az degrees (0 = front, looking down -X; +az moves toward the gim's right, -Y),
    el degrees above the horizon, dist units from the target."""
    a, e = math.radians(az), math.radians(el)
    t = Vector(target)
    p = t + Vector((math.cos(e) * math.cos(a), -math.cos(e) * math.sin(a), math.sin(e))) * dist
    cam.location = p
    cam.rotation_euler = (t - p).to_track_quat("-Z", "Y").to_euler()


def render(path, res=(512, 512), samples=32):
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    sc.cycles.samples = samples
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    return path


def wire_override(on=True, px=0.75):
    """Clay + triangle wireframe as a view-layer material override."""
    vl = bpy.context.view_layer
    if not on:
        vl.material_override = None
        return
    m = bpy.data.materials.get("_wire")
    if m is None:
        m = bpy.data.materials.new("_wire")
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        p = nt.nodes.new("ShaderNodeBsdfPrincipled")
        p.inputs["Roughness"].default_value = 0.7
        wn = nt.nodes.new("ShaderNodeWireframe")
        wn.use_pixel_size = True
        wn.inputs[0].default_value = px
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.inputs[6].default_value = (0.72, 0.74, 0.78, 1)
        mix.inputs[7].default_value = (0.02, 0.03, 0.06, 1)
        nt.links.new(wn.outputs[0], mix.inputs[0])
        nt.links.new(mix.outputs[2], p.inputs["Base Color"])
        nt.links.new(p.outputs[0], out.inputs[0])
    vl.material_override = m


def ffmpeg(args):
    subprocess.run(["ffmpeg", "-v", "error", "-y"] + args, check=True)


def hstack(paths, out, height=None):
    """Join images left to right (optionally scaling each to a common height)."""
    if len(paths) == 1:
        ffmpeg(["-i", paths[0], "-q:v", "2", out])
        return out
    ins = []
    for p in paths:
        ins += ["-i", p]
    if height:
        f = "".join("[%d]scale=-2:%d[s%d];" % (i, height, i) for i in range(len(paths)))
        f += "".join("[s%d]" % i for i in range(len(paths))) + "hstack=inputs=%d" % len(paths)
    else:
        f = "".join("[%d]" % i for i in range(len(paths))) + "hstack=inputs=%d" % len(paths)
    ffmpeg(ins + ["-filter_complex", f, "-q:v", "2", out])
    return out


def grid(paths, out, cols):
    """Tile equally sized images into rows of `cols`."""
    rows = [paths[i:i + cols] for i in range(0, len(paths), cols)]
    if len(rows) == 1:
        return hstack(paths, out)
    tmp = []
    for k, r in enumerate(rows):
        t = out + ".row%d.jpg" % k
        hstack(r, t)
        tmp.append(t)
    ins = []
    for p in tmp:
        ins += ["-i", p]
    f = "".join("[%d]" % i for i in range(len(tmp))) + "vstack=inputs=%d" % len(tmp)
    ffmpeg(ins + ["-filter_complex", f, "-q:v", "2", out])
    for p in tmp:
        os.remove(p)
    return out
