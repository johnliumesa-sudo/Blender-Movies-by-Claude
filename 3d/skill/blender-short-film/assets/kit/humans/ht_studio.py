"""ht_studio -- neutral light-grey seamless studio, cameras and render helpers
shared by render_sheet.py and the development tests."""
import math
import os
import bpy
import numpy as np
from mathutils import Vector


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    return sc


def setup_render(samples=64, res=(1000, 1000), threads=0):
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.samples = samples
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.03
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    except Exception:
        pass
    sc.cycles.max_bounces = 4
    sc.cycles.diffuse_bounces = 2
    sc.cycles.glossy_bounces = 2
    sc.cycles.transmission_bounces = 2
    sc.cycles.caustics_reflective = False
    sc.cycles.caustics_refractive = False
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'JPEG'
    sc.render.image_settings.quality = 93
    sc.view_settings.view_transform = 'Standard'
    sc.view_settings.look = 'None'
    sc.render.film_transparent = False
    if threads:
        sc.render.threads_mode = 'FIXED'
        sc.render.threads = threads


def _area(name, loc, target, size, power, color=(1, 1, 1)):
    d = bpy.data.lights.new(name, 'AREA')
    d.shape = 'DISK'
    d.size = size
    d.energy = power
    d.color = color
    o = bpy.data.objects.new(name, d)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o


def studio(height=1.5, backdrop=True):
    """Light-grey seamless sweep with soft key, fill and rim. Character at the origin facing +X."""
    sc = bpy.context.scene
    w = bpy.data.worlds.new("Studio")
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (0.78, 0.79, 0.81, 1)
    bg.inputs["Strength"].default_value = 0.45
    sc.world = w
    objs = []
    if backdrop:
        # seamless: floor sweeping up into a back wall behind the character (-X)
        verts, faces = [], []
        prof = [(14.0, 0.0), (-3.0, 0.0)]
        for i in range(1, 9):
            a = i / 8 * math.pi / 2
            prof.append((-3.0 - 2.5 * math.sin(a), 2.5 * (1 - math.cos(a))))
        prof.append((-5.5, 12.0))
        for x, z in prof:
            verts += [(x, -14.0, z), (x, 14.0, z)]
        for i in range(len(prof) - 1):
            faces.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2))
        me = bpy.data.meshes.new("Backdrop")
        me.from_pydata(verts, [], faces)
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        ob = bpy.data.objects.new("Backdrop", me)
        sc.collection.objects.link(ob)
        m = bpy.data.materials.new("Backdrop")
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (0.66, 0.66, 0.665, 1)
        b.inputs["Roughness"].default_value = 0.95
        b.inputs["Specular IOR Level"].default_value = 0.0
        me.materials.append(m)
        objs.append(ob)
    h = height
    tgt = (0, 0, h * 0.62)
    objs.append(_area("Key", (4.0, -3.2, h + 2.6), tgt, 2.2, 235, (1.0, 0.985, 0.96)))
    objs.append(_area("Fill", (4.0, 3.8, h * 0.9), tgt, 4.5, 55, (0.94, 0.97, 1.0)))
    objs.append(_area("Rim", (-3.4, 2.4, h + 2.0), (0, 0, h * 0.8), 2.0, 130, (1.0, 1.0, 1.0)))
    objs.append(_area("Top", (0.6, 0.0, h + 3.2), (0, 0, h * 0.5), 5.0, 60))
    return objs


def camera(target, azimuth=0.0, elevation=0.0, dist=7.0, lens=85.0, name="Cam"):
    """Camera orbiting the target. azimuth 0 = front (+X side), +90 deg = character's left side."""
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.sensor_width = 36.0
    cd.clip_start, cd.clip_end = 0.05, 100
    cam = bpy.data.objects.new(name, cd)
    bpy.context.scene.collection.objects.link(cam)
    a, e = math.radians(azimuth), math.radians(elevation)
    t = Vector(target)
    cam.location = t + Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))) * dist
    cam.rotation_euler = (t - cam.location).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.scene.camera = cam
    return cam


def frame_dist(height, lens=85.0, fill=0.86, aspect=1.0):
    """Camera distance so `height` metres fills `fill` of the vertical frame."""
    sensor_h = 36.0 / max(aspect, 1.0) if aspect >= 1.0 else 36.0
    return height / fill * lens / sensor_h


def render(path, res=None, samples=None):
    sc = bpy.context.scene
    if res:
        sc.render.resolution_x, sc.render.resolution_y = res
    if samples:
        sc.cycles.samples = samples
    sc.render.filepath = path
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.ops.render.render(write_still=True)


# ------------------------------------------------------- image utilities --

def load_image(path):
    img = bpy.data.images.load(path)
    w, h = img.size
    px = np.empty(w * h * 4, dtype=np.float32)
    img.pixels.foreach_get(px)
    bpy.data.images.remove(img)
    return px.reshape(h, w, 4)[::-1, :, :3].copy()      # top row first, sRGB values


def save_image(arr, path, quality=93):
    h, w = arr.shape[:2]
    img = bpy.data.images.new("out", w, h, alpha=False)
    px = np.ones((h, w, 4), dtype=np.float32)
    px[:, :, :3] = arr[::-1]
    img.pixels.foreach_set(px.ravel())
    sc = bpy.context.scene
    vt = sc.view_settings.view_transform
    sc.view_settings.view_transform = 'Standard'
    sc.render.image_settings.file_format = 'JPEG'
    sc.render.image_settings.quality = quality
    img.save_render(path, scene=sc)
    sc.view_settings.view_transform = vt
    bpy.data.images.remove(img)


def resize(arr, w, h):
    """Bilinear resize of an (H, W, 3) array."""
    H, W = arr.shape[:2]
    ys = (np.arange(h) + 0.5) * H / h - 0.5
    xs = (np.arange(w) + 0.5) * W / w - 0.5
    y0 = np.clip(np.floor(ys).astype(int), 0, H - 1)
    x0 = np.clip(np.floor(xs).astype(int), 0, W - 1)
    y1 = np.clip(y0 + 1, 0, H - 1)
    x1 = np.clip(x0 + 1, 0, W - 1)
    fy = np.clip(ys - y0, 0, 1)[:, None, None]
    fx = np.clip(xs - x0, 0, 1)[None, :, None]
    a = arr[y0][:, x0] * (1 - fx) + arr[y0][:, x1] * fx
    b = arr[y1][:, x0] * (1 - fx) + arr[y1][:, x1] * fx
    return a * (1 - fy) + b * fy


def hstack(images, gap=0, bg=(1, 1, 1)):
    h = max(i.shape[0] for i in images)
    cols = []
    for n, im in enumerate(images):
        if im.shape[0] != h:
            pad = np.ones((h - im.shape[0], im.shape[1], 3), dtype=np.float32) * np.array(bg, dtype=np.float32)
            im = np.vstack([im, pad])
        cols.append(im)
        if gap and n < len(images) - 1:
            cols.append(np.ones((h, gap, 3), dtype=np.float32) * np.array(bg, dtype=np.float32))
    return np.hstack(cols)
