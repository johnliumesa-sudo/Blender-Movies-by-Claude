"""render_sheet.py -- studio renders of the pets.

    python render_sheet.py                 # all pets, final quality, into sheets/
    python render_sheet.py finx --draft    # one pet, small and fast (written to the scratch dir)
    python render_sheet.py dagon --only=poses,compare

Neutral light-grey seamless studio (soft key, fill, rim), Cycles on CPU with denoising.
Per pet: <name>_turnaround.jpg, <name>_head.jpg, <name>_poses.jpg, <name>_expressions.jpg,
<name>_wire.jpg and compare_<name>.jpg (reference | matching view)."""
import math
import os
import sys
import time
import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)
import bpy                      # noqa: E402
from mathutils import Vector    # noqa: E402
import model                    # noqa: E402

REFS = '/home/user/gimkit_movie/refs/zip/pets'
TMP = os.environ.get('PETS_TMP', '/tmp/claude-0/-home-user-secret-agent-turkey/7f6576db-c966-5bad-80e2-8bb7840de492/scratchpad/models_pets')
OUT = os.path.join(_HERE, 'sheets')
BG = np.array([0.875, 0.875, 0.88])

#: compare view per pet: camera azimuth (deg from the pet's front towards its left),
#: elevation, and a small pose tweak that mimics the reference
COMPARE = {
    'finx': dict(az=57, el=9, pose={'rot': {'Neck': (0, 0, 16), 'Head': (0, 4, 30), 'Tail1': (0, -4, 14), 'Tail2': (0, 0, 12), 'Tail3': (0, 4, 0)}}),
    'dagon': dict(az=52, el=8, pose={'rot': {'Neck': (0, 0, 10), 'Head': (0, 0, 20), 'Tail1': (0, 0, 20), 'Tail2': (0, 0, 22), 'Tail3': (0, 0, 22), 'Tail4': (0, 0, 16)}}),
    'axolotl': dict(az=42, el=16, pose={'rot': {}}),
}


# ----------------------------------------------------------------------------- studio
def studio():
    """Empty the file and set up Cycles, the shadow-catching floor, lights and a camera rig."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    model._TEMPLATES.clear()
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.use_denoising = True
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.05
    sc.cycles.max_bounces = 4
    sc.render.film_transparent = True
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGBA'
    sc.view_settings.view_transform = 'Standard'
    sc.view_settings.look = 'None'
    sc.render.threads_mode = 'FIXED'; sc.render.threads = 4
    w = bpy.data.worlds.new('Studio'); sc.world = w; w.use_nodes = True
    bgn = w.node_tree.nodes['Background']
    bgn.inputs[0].default_value = (0.86, 0.87, 0.9, 1); bgn.inputs[1].default_value = 0.55
    bpy.ops.mesh.primitive_plane_add(size=40)
    floor = bpy.context.object; floor.name = 'Floor'; floor.is_shadow_catcher = True
    fm = bpy.data.materials.new('Floor'); fm.use_nodes = True
    fm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.7, 0.7, 0.7, 1)
    fm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.9
    floor.data.materials.append(fm)
    rig = bpy.data.objects.new('CamRig', None); sc.collection.objects.link(rig)
    cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam')); sc.collection.objects.link(cam)
    cam.data.lens = 85; cam.data.clip_start = 0.05; cam.parent = rig
    sc.camera = cam

    def light(name, power, size, az, el, dist, col=(1, 1, 1)):
        d = bpy.data.lights.new(name, 'AREA'); d.energy = power; d.size = size; d.color = col
        o = bpy.data.objects.new(name, d); sc.collection.objects.link(o); o.parent = rig
        a, e = math.radians(az), math.radians(el)
        o.location = (dist * math.cos(e) * math.cos(a), dist * math.cos(e) * math.sin(a), dist * math.sin(e))
        o.rotation_euler = (Vector((0, 0, 0)) - o.location).to_track_quat('-Z', 'Y').to_euler()
        return o
    light('Key', 150, 3.0, 38, 58, 4.0, (1.0, 0.98, 0.95))
    light('Fill', 24, 4.0, -60, 22, 4.5, (0.93, 0.96, 1.0))
    light('Rim', 70, 2.0, 165, 62, 4.0)
    # label text, parented to the camera
    tm = bpy.data.materials.new('Label'); tm.use_nodes = True
    nt = tm.node_tree; nt.nodes.clear()
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = (0.08, 0.08, 0.09, 1)
    out = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(em.outputs[0], out.inputs[0])
    cu = bpy.data.curves.new('Label', 'FONT'); cu.body = ''
    lab = bpy.data.objects.new('Label', cu); sc.collection.objects.link(lab); lab.parent = cam
    lab.data.materials.append(tm)
    lab.visible_shadow = False; lab.visible_diffuse = False; lab.visible_glossy = False
    return dict(scene=sc, rig=rig, cam=cam, label=lab, floor=floor)


def bounds(pets):
    """(centre, radius) of the posed pets in world space."""
    dg = bpy.context.evaluated_depsgraph_get()
    pts = []
    for pet in pets:
        for ob in pet['meshes']:
            ev = ob.evaluated_get(dg); me = ev.to_mesh()
            co = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('co', co)
            M = np.array(ev.matrix_world)
            pts.append(co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3])
            ev.to_mesh_clear()
    P = np.concatenate(pts)
    lo, hi = P.min(axis=0), P.max(axis=0)
    c = (lo + hi) / 2
    return c, float(np.linalg.norm(P - c, axis=1).max())


def aim(st, centre, radius, az, el, margin=1.08, label=''):
    """Orbit the camera rig: az degrees from the pet's front (+X) towards its left (+Y)."""
    rig, cam = st['rig'], st['cam']
    rig.location = centre; rig.rotation_euler = (0, 0, math.radians(az))
    fov = 2 * math.atan(18.0 / cam.data.lens)
    dist = radius * margin / math.sin(fov / 2)
    e = math.radians(el)
    cam.location = (dist * math.cos(e), 0, dist * math.sin(e))
    cam.rotation_euler = (Vector((0, 0, 0)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    lab = st['label']; lab.data.body = label
    half = math.tan(fov / 2)
    lab.location = (-half * 0.94, -half * 0.93, -1.0); lab.scale = (half * 0.11,) * 3
    for o in rig.children:
        if o.type == 'LIGHT':
            o.scale = (1, 1, 1)
    st['floor'].location = (0, 0, 0)


def render(st, path, res=512, samples=64, resy=None):
    sc = st['scene']
    sc.render.resolution_x = res; sc.render.resolution_y = resy or res; sc.render.resolution_percentage = 100
    sc.cycles.samples = samples
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)


def load(path):
    img = bpy.data.images.load(path)
    w, h = img.size
    a = np.empty(w * h * 4, np.float32); img.pixels.foreach_get(a)
    bpy.data.images.remove(img)
    return a.reshape(h, w, 4)[::-1]


def over_bg(rgba):
    h, w = rgba.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    r = np.hypot((xx - w / 2) / w, (yy - h * 0.45) / h)
    bg = BG[None, None, :] * (1.0 - 0.10 * np.clip(r * 1.6, 0, 1) ** 2)[..., None] + 0.03 * (1 - yy / h)[..., None]
    a = rgba[..., 3:4]
    return np.clip(rgba[..., :3] * a + bg * (1 - a), 0, 1)


def save_jpg(arr, path, quality=92):
    h, w = arr.shape[:2]
    img = bpy.data.images.new('_out', w, h, alpha=False)
    px = np.ones((h, w, 4), np.float32); px[..., :3] = arr[::-1]
    img.pixels.foreach_set(px.ravel())
    img.filepath_raw = path; img.file_format = 'JPEG'
    img.save(quality=quality)
    bpy.data.images.remove(img)


def grid(tiles, cols):
    rows = [np.concatenate(tiles[i:i + cols], axis=1) for i in range(0, len(tiles), cols)]
    wmax = max(r.shape[1] for r in rows)
    rows = [np.concatenate([r, np.ones((r.shape[0], wmax - r.shape[1], 3), np.float32) * BG], axis=1) for r in rows]
    return np.concatenate(rows, axis=0)


def tile(st, name, centre, radius, az, el, res, samples, label='', margin=1.08):
    aim(st, centre, radius, az, el, margin, label)
    p = os.path.join(TMP, name + '.png')
    render(st, p, res, samples)
    return over_bg(load(p))


def resize(img, h, w):
    """Bilinear resize of an (H, W, 3) image."""
    H, W = img.shape[:2]
    ys = (np.arange(h) + 0.5) * H / h - 0.5; xs = (np.arange(w) + 0.5) * W / w - 0.5
    y0 = np.clip(np.floor(ys).astype(int), 0, H - 2); x0 = np.clip(np.floor(xs).astype(int), 0, W - 2)
    fy = np.clip(ys - y0, 0, 1)[:, None, None]; fx = np.clip(xs - x0, 0, 1)[None, :, None]
    a = img[y0][:, x0]; b = img[y0][:, x0 + 1]; c = img[y0 + 1][:, x0]; d = img[y0 + 1][:, x0 + 1]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


def wire_override(st, on):
    """Clay + wireframe material override for the wireframe sheet."""
    vl = st['scene'].view_layers[0]
    if not on:
        vl.material_override = None
        st['floor'].hide_render = False
        return
    m = bpy.data.materials.get('Wire')
    if m is None:
        m = bpy.data.materials.new('Wire'); m.use_nodes = True
        nt = m.node_tree
        b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = 0.9
        wf = nt.nodes.new('ShaderNodeWireframe'); wf.use_pixel_size = True; wf.inputs[0].default_value = 0.9
        mix = nt.nodes.new('ShaderNodeMixRGB')
        mix.inputs[1].default_value = (0.74, 0.76, 0.80, 1); mix.inputs[2].default_value = (0.02, 0.03, 0.06, 1)
        nt.links.new(wf.outputs[0], mix.inputs[0]); nt.links.new(mix.outputs[0], b.inputs['Base Color'])
    vl.material_override = m
    st['floor'].hide_render = True


# ----------------------------------------------------------------------------- sheets
def sheets(name, draft=False, only=None):
    t0 = time.time()
    st = studio()
    pet = model.build_pet(name)
    q = dict(res=384, samples=24) if draft else dict(res=512, samples=64)
    big = 640 if draft else 1024
    want = lambda k: only is None or k in only
    out = {}
    model.pose(pet, 'stand')
    c0, r0 = bounds([pet])
    dg = bpy.context.evaluated_depsgraph_get()
    ext = np.concatenate([np.array([ob.matrix_world @ v.co for v in ob.evaluated_get(dg).data.vertices]) for ob in pet['meshes']])
    print('SIZE %s: length %.3f  width %.3f  height %.3f' % (name, np.ptp(ext[:, 0]), np.ptp(ext[:, 1]), ext[:, 2].max()))
    cmp = COMPARE[name]

    if want('compare'):
        model.apply_pose(pet, cmp['pose'])
        c, r = bounds([pet])
        mine = tile(st, name + '_cmp', c, r, cmp['az'], cmp['el'], big, q['samples'], margin=cmp.get('margin', 1.12))
        ref = load(os.path.join(REFS, name + '.jpg'))[..., :3]
        ref = resize(ref, big, big)
        out['compare'] = os.path.join(OUT, 'compare_%s.jpg' % name)
        save_jpg(np.concatenate([ref, mine], axis=1), out['compare'])
        model.pose(pet, 'stand')
    if want('turnaround'):
        tiles = [tile(st, '%s_t%d' % (name, i), c0, r0, az, 8, q['res'], q['samples'], lab)
                 for i, (az, lab) in enumerate(((0, 'FRONT'), (45, '3/4'), (90, 'SIDE'), (180, 'BACK')))]
        out['turnaround'] = os.path.join(OUT, name + '_turnaround.jpg')
        save_jpg(grid(tiles, 2), out['turnaround'])
    if want('head'):
        hc = np.array(pet['spec']['head_center']); hr = pet['spec'].get('head_radius', 0.16)
        t = tile(st, name + '_head', hc, hr, 38, 6, big, q['samples'], 'HEAD')
        out['head'] = os.path.join(OUT, name + '_head.jpg')
        save_jpg(t, out['head'])
    if want('wire'):
        wire_override(st, True)
        tiles = [tile(st, '%s_w%d' % (name, i), c0, r0, az, 10, q['res'], max(16, q['samples'] // 2), lab)
                 for i, (az, lab) in enumerate(((45, 'WIRE 3/4'), (90, 'WIRE SIDE'), (0, 'WIRE FRONT'), (135, 'WIRE BACK 3/4')))]
        wire_override(st, False)
        out['wire'] = os.path.join(OUT, name + '_wire.jpg')
        save_jpg(grid(tiles, 2), out['wire'])
    if want('poses'):
        names = list(pet['controls']['poses'])
        tiles = []
        rr = pet['spec'].get('pose_radius', r0 * 1.25)
        for pn in names:
            model.pose(pet, pn)
            c, _ = bounds([pet])
            az, el = pet['spec'].get('pose_view', {}).get(pn, (62, 8))
            tiles.append(tile(st, '%s_p_%s' % (name, pn), (c[0], c[1], max(c[2], rr * 0.62)), rr, az, el, q['res'], q['samples'], pn.upper(), margin=1.0))
        out['poses'] = os.path.join(OUT, name + '_poses.jpg')
        save_jpg(grid(tiles, 4 if len(names) > 6 else 3), out['poses'])
        model.pose(pet, 'stand')
    if want('expressions'):
        hc = np.array(pet['spec']['head_center']); hr = pet['spec'].get('head_radius', 0.16)
        tiles = []
        for en in ('neutral', 'blink', 'happy', 'sad', 'angry', 'scared'):
            model.pose(pet, 'stand')
            model.set_expression(pet, en)
            tiles.append(tile(st, '%s_e_%s' % (name, en), hc, hr, 30, 4, q['res'], q['samples'], en.upper()))
        out['expressions'] = os.path.join(OUT, name + '_expressions.jpg')
        save_jpg(grid(tiles, 3), out['expressions'])
    print('SHEETS %s: %d tris (skin %d + details %d), build %.1fs, sheets %.0fs' % (
        name, pet['triangles'], pet['tris_skin'], pet['tris_details'], pet['build_seconds'], time.time() - t0))
    return out


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    only = [a[7:].split(',') for a in sys.argv[1:] if a.startswith('--only=')]
    if '--draft' in sys.argv:
        OUT = os.path.join(TMP, 'draft')
    os.makedirs(OUT, exist_ok=True); os.makedirs(TMP, exist_ok=True)
    for nm in (args or model.PET_NAMES):
        sheets(nm, draft='--draft' in sys.argv, only=only[0] if only else None)
