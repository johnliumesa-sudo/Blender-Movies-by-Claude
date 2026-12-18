"""render_sheet.py -- sheets/gallery_10x10.jpg (all 100 pets on shelves) and sheets/closeups.jpg
(12 varied close-ups).   python render_sheet.py [--only=gallery|closeups] [--draft]"""
import os
import sys
import math
import time

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)
import bpy                      # noqa: E402
import bmesh                    # noqa: E402
from mathutils import Vector    # noqa: E402
import model                    # noqa: E402

OUT = os.path.join(_HERE, 'sheets')
CLOSE = [0, 11, 22, 35, 41, 53, 64, 73, 82, 92, 17, 47]


def _mat(name, hexc, rough=0.8):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*model.srgb(hexc), 1); b.inputs['Roughness'].default_value = rough
    return m


def _box(bm, c, half, bevel=0.012):
    r = bmesh.ops.create_cube(bm, size=1.0)
    for v in r['verts']:
        v.co = Vector(c) + Vector((v.co.x * 2 * half[0], v.co.y * 2 * half[1], v.co.z * 2 * half[2]))
    edges = list({e for v in r['verts'] for e in v.link_edges})
    bmesh.ops.bevel(bm, geom=edges, offset=bevel, segments=2, affect='EDGES')


def wall(indices, cols, cw, ch, depth=0.62):
    """Shelving unit in the YZ plane (pets face +X): bevelled boards, uprights and a back panel."""
    rows = int(math.ceil(len(indices) / cols))
    W = cols * cw
    bm = bmesh.new()
    for r in range(rows + 1):
        _box(bm, (-0.05, 0, r * ch - 0.025), (depth / 2 + 0.03, W / 2 + 0.06, 0.025))
    for c in range(cols + 1):
        _box(bm, (-0.05, -W / 2 + c * cw, rows * ch / 2 - 0.025), (depth / 2, 0.018, rows * ch / 2 + 0.02))
    me = bpy.data.meshes.new('Shelves'); bm.to_mesh(me); bm.free()
    me.materials.append(_mat('ShelfWood', '#c9a57a', 0.7))
    ob = bpy.data.objects.new('Shelves', me); bpy.context.collection.objects.link(ob)
    bm = bmesh.new()
    _box(bm, (-0.05 - depth / 2 - 0.02, 0, rows * ch / 2 - 0.025), (0.02, W / 2 + 0.06, rows * ch / 2 + 0.03))
    me = bpy.data.meshes.new('Back'); bm.to_mesh(me); bm.free()
    me.materials.append(_mat('ShelfBack', '#5f7f93', 0.85))
    bpy.data.objects.new('Back', me); bpy.context.collection.objects.link(bpy.data.objects.new('Back', me))
    pets = []
    for k, idx in enumerate(indices):
        r, c = divmod(k, cols)
        y = W / 2 - (c + 0.5) * cw                      # column 0 at the camera's left
        z = (rows - 1 - r) * ch
        pet = model.build_gallery_pet(idx, location=(0.0, y, z), rotation_z=math.radians(-28 if idx % 2 else 28) * (0.6 + 0.4 * ((idx * 7) % 3) / 2))
        fit = min(1.0, (cw - 0.14) / max(pet['width'], pet['length'] * 0.75, 1e-3), (ch - 0.12) / pet['height'])
        pet['object'].scale = (fit,) * 3
        model.display_pose(pet)
        pets.append(pet)
    return pets, W, rows * ch


def setup(resx, resy, samples):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    model._CACHE.clear()
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
    sc.cycles.samples = samples; sc.cycles.use_denoising = True
    sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.05
    sc.cycles.max_bounces = 3
    sc.render.threads_mode = 'FIXED'; sc.render.threads = 4
    sc.render.resolution_x = resx; sc.render.resolution_y = resy; sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 90
    sc.view_settings.view_transform = 'Standard'
    w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes['Background']
    bg.inputs[0].default_value = (0.9, 0.92, 1.0, 1); bg.inputs[1].default_value = 0.75
    return sc


def shoot(indices, cols, cw, ch, path, resx, samples):
    t0 = time.time()
    rows = int(math.ceil(len(indices) / cols))
    resy = int(resx * (rows * ch + 0.16) / (cols * cw + 0.2))
    sc = setup(resx, resy, samples)
    pets, W, Hh = wall(indices, cols, cw, ch)
    cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam')); sc.collection.objects.link(cam); sc.camera = cam
    cam.data.type = 'ORTHO'; cam.data.ortho_scale = max(W + 0.2, (Hh + 0.16) * resx / resy)
    el = math.radians(7)
    tgt = Vector((0, 0, Hh / 2 - 0.02))
    cam.location = tgt + Vector((30 * math.cos(el), 0, 30 * math.sin(el)))
    cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
    cam.data.clip_end = 100

    def light(name, power, size, loc, col=(1, 1, 1)):
        d = bpy.data.lights.new(name, 'AREA'); d.energy = power; d.size = size; d.color = col
        o = bpy.data.objects.new(name, d); sc.collection.objects.link(o)
        o.location = loc; o.rotation_euler = (tgt - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    k = (W * Hh) / 50.0
    light('Key', 9000 * k, W * 0.8, (W * 0.9, W * 0.45, Hh * 0.95), (1.0, 0.97, 0.92))
    light('Fill', 3500 * k, W, (W * 0.9, -W * 0.6, Hh * 0.35), (0.9, 0.95, 1.0))
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    tris = sum(p['triangles'] for p in pets)
    print('sheet %s: %d pets, %d tris, %.1f s' % (os.path.basename(path), len(pets), tris, time.time() - t0), flush=True)


if __name__ == '__main__':
    args = sys.argv[1:]
    only = [a.split('=')[1] for a in args if a.startswith('--only=')]
    draft = '--draft' in args
    os.makedirs(OUT, exist_ok=True)
    if not only or 'gallery' in only:
        shoot(list(range(100)), 10, 0.74, 0.72, os.path.join(OUT, 'gallery_10x10.jpg'), 1000 if draft else 1500, 12 if draft else 28)
    if not only or 'closeups' in only:
        shoot(CLOSE, 4, 0.74, 0.72, os.path.join(OUT, 'closeups.jpg'), 900 if draft else 1400, 12 if draft else 40)
