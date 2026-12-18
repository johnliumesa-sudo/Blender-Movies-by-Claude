"""render_sheet.py -- studio sheet of the hero prop kit.

    python render_sheet.py                    # full sheet -> sheets/props.jpg
    python render_sheet.py --draft            # small / fast, written to the scratch dir
    python render_sheet.py --only=portal,cap  # just these cells (scratch dir)

sheets/props.jpg: every prop gets two tiles, FRONT (camera on +X) next to the grey 0.95 scale figure
(and the 1.45 gauge post for the big props) and a 3/4 close-up.
sheets/props_states.jpg: one tile per set_* state / alternate view, plus the kit around the figure."""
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
import model as M               # noqa: E402

TMP = os.environ.get('PROPS_TMP', '/tmp/claude-0/-home-user-secret-agent-turkey/7f6576db-c966-5bad-80e2-8bb7840de492/scratchpad/props_tmp')
OUT = os.path.join(_HERE, 'sheets')
ARGS = [a for a in sys.argv[1:] if a.startswith('--')]
DRAFT = '--draft' in ARGS
ONLY = next((a.split('=', 1)[1].split(',') for a in ARGS if a.startswith('--only=')), None)
TILE = 256 if DRAFT else 350
SAMPLES = 12 if DRAFT else 40
LENS = 70.0


def studio():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = SAMPLES
    sc.cycles.use_denoising = True
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.04
    sc.cycles.max_bounces = 5
    sc.cycles.transparent_max_bounces = 8
    sc.render.threads_mode = 'FIXED'
    sc.render.threads = 3
    sc.render.resolution_x = sc.render.resolution_y = TILE
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'
    sc.view_settings.view_transform = 'Standard'
    sc.view_settings.look = 'None'
    w = bpy.data.worlds.new('Studio')
    sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes['Background']
    bg.inputs[0].default_value = (0.80, 0.82, 0.86, 1)
    bg.inputs[1].default_value = 0.42
    me = bpy.data.meshes.new('Floor')
    me.from_pydata([(-60, -60, 0), (60, -60, 0), (60, 60, 0), (-60, 60, 0)], [], [(0, 1, 2, 3)])
    fl = bpy.data.objects.new('Floor', me)
    sc.collection.objects.link(fl)
    fm = bpy.data.materials.new('Floor')
    fm.use_nodes = True
    b = fm.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (0.62, 0.63, 0.66, 1)
    b.inputs['Roughness'].default_value = 0.95
    me.materials.append(fm)
    cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam'))
    sc.collection.objects.link(cam)
    cam.data.lens = LENS
    cam.data.sensor_width = 36.0
    cam.data.clip_start = 0.02
    cam.data.clip_end = 300
    sc.camera = cam
    rig = bpy.data.objects.new('LightRig', None)
    sc.collection.objects.link(rig)
    lights = []
    for name, power, size, az, el, col in (('Key', 120, 2.4, 40, 52, (1.0, 0.97, 0.93)), ('Fill', 30, 4.0, -55, 20, (0.92, 0.95, 1.0)),
                                           ('Rim', 70, 2.0, 160, 55, (1, 1, 1))):
        d = bpy.data.lights.new(name, 'AREA')
        d.size = size
        d.color = col
        o = bpy.data.objects.new(name, d)
        sc.collection.objects.link(o)
        o.parent = rig
        a, e = math.radians(az), math.radians(el)
        o.location = (4 * math.cos(e) * math.cos(a), 4 * math.cos(e) * math.sin(a), 4 * math.sin(e))
        o.rotation_euler = (Vector((0, 0, 0)) - o.location).to_track_quat('-Z', 'Y').to_euler()
        lights.append((d, power))
    tm = bpy.data.materials.new('Label')
    tm.use_nodes = True
    nt = tm.node_tree
    nt.nodes.clear()
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs[0].default_value = (0.0, 0.0, 0.0, 1)
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(em.outputs[0], out.inputs[0])
    cu = bpy.data.curves.new('Label', 'FONT')
    cu.size = 0.12 * 0.021
    cu.align_x = 'LEFT'
    cu.materials.append(tm)
    lab = bpy.data.objects.new('Label', cu)
    sc.collection.objects.link(lab)
    lab.parent = cam
    k = 0.12 * (18.0 / LENS)
    lab.location = (-k * 0.93, -k * 0.93, -0.12)
    lab.visible_shadow = lab.visible_diffuse = lab.visible_glossy = False
    return sc, cam, rig, lights, lab


def points(props):
    bpy.context.view_layer.update()
    pts = []
    for p in props:
        for o in p.parts.values():
            if o.hide_render or o.type not in ('MESH', 'FONT'):
                continue
            pts += [o.matrix_world @ Vector(c) for c in o.bound_box]
    return pts


def shoot(cam, rig, lights, pts, az, el, path, margin=1.14):
    a, e = math.radians(az), math.radians(el)
    d = Vector((math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)))
    right = (-d).cross(Vector((0, 0, 1))).normalized()
    up = right.cross(-d)
    xs, ys, ds = [q.dot(right) for q in pts], [q.dot(up) for q in pts], [q.dot(d) for q in pts]
    half = 0.5 * max(max(xs) - min(xs), max(ys) - min(ys)) * margin
    tgt = right * (0.5 * (min(xs) + max(xs))) + up * (0.5 * (min(ys) + max(ys)) - 0.07 * half) + d * (0.5 * (min(ds) + max(ds)))
    dist = half / (18.0 / LENS) + 0.5 * (max(ds) - min(ds))
    cam.location = tgt + d * dist
    cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    rig.location = tgt
    rig.rotation_euler = (0, 0, a)
    rig.scale = (half, half, half)
    for L, pw in lights:
        L.energy = pw * half * half
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


def load(path):
    img = bpy.data.images.load(path)
    w, h = img.size
    px = np.empty(w * h * 4, dtype=np.float32)
    img.pixels.foreach_get(px)
    bpy.data.images.remove(img)
    return px.reshape(h, w, 4)


# ----------------------------------------------------------------------------- cells
# cell = (key, builder -> list of props, tall?, [(label, azimuth, elevation, with scale figure), ...])
def c_bolt():
    return [M.build_bolt('Bolt').place((0, 0, 0.50))]


def c_counter():
    return [M.build_counter('Counter', 250).place((0, 0, 0.55))]


def c_coin():
    return [M.build_coin('Coin').place((0, -0.16, 0.30), rot_z=20), M.build_coin_stack('CoinStack').place((0, 0.16, 0))]


def c_boots():
    return [M.build_boots('Boots').place((0, 0, 0))]


def c_shield():
    return [M.build_shield('Shield').place((0, 0, 0.50))]


def c_map():
    return [M.build_map('Map', 0.92).place((0, 0, 0.55))]


def c_portal():
    return [M.build_portal('Portal')]


def c_sign():
    return [M.build_day_sign('Sign', 'wed')]


def c_cap():
    return [M.build_cap('Cap').place((0, 0, 0.065))]


def c_states():
    a = M.build_map('MapFolded', 0.0).place((0, -0.62, 0.50))
    b = M.build_map('MapStrip', 0.45).place((0, -0.30, 0.50))
    s = M.build_shield('ShieldOff').place((0, 0.28, 0.50))
    s.set_power(0)
    c = M.build_counter('Counter7', 7).place((0, -0.42, 0.12))
    return [a, b, s, c]


def two(label, az34=38):
    return [(label + ' - front', 0, 6, True), (label + (' - 3/4 rear' if az34 > 90 else ' - 3/4'), az34, 18, False)]


CELLS = [('bolt', c_bolt, False, two('ENERGY BOLT')), ('counter', c_counter, False, two('ENERGY COUNTER')),
         ('coin', c_coin, False, two('COIN + STACK')), ('boots', c_boots, False, two('SPEED BOOTS')),
         ('shield', c_shield, False, two('ENERGY SHIELD', 42)), ('map', c_map, False, two('FOLDING MAP')),
         ('portal', c_portal, True, two('MODE PORTAL')), ('sign', c_sign, True, two('DAY SIGN')),
         ('cap', c_cap, False, two('BACKWARDS STAR CAP', 142)),
         ('states', c_states, False, two('STATES: MAP 0 / 0.45, SHIELD OFF', 142))]


# ----------------------------------------------------------------------------- state / use cells
def s_portal_off():
    p = M.build_portal('PortalOff')
    p.set_active(False)
    return [p]


def s_portal_cyan():
    return [M.build_portal('PortalCyan', 'cyan')]


def s_portal_back():
    return [M.build_portal('PortalOrange', 'orange')]


def s_sign():
    return [M.build_day_sign('SignSat', 'saturday')]


def s_maps():
    return [M.build_map('Map%d' % i, t).place((0, -0.75 + 0.5 * i, 0.4)) for i, t in enumerate((0.0, 0.3, 0.6, 1.0))]


def s_shield():
    s = M.build_shield('ShieldHot', '#ff7a2e').place((0, 0, 0.5))
    s.set_power(2.0)
    return [s]


def s_boots():
    b = M.build_boots('BootsBoost')
    b.set_boost(4.0)
    return [b]


def s_glow():
    a = M.build_bolt('BoltOff').place((0, -0.25, 0.62))
    a.set_glow(0.0)
    b = M.build_bolt('BoltHot').place((0, 0.25, 0.62))
    b.set_glow(3.0)
    c = M.build_counter('Ctr0', 0).place((0, -0.33, 0.22))
    d = M.build_counter('CtrBig', 98765).place((0, 0.33, 0.22))
    return [a, b, c, d]


def s_kit():
    d = M.build_scale_dummy('KitFigure', kid_post=False)
    d.parts['h95'].hide_render = True
    cap = M.build_cap('KitCap').place((-0.012, 0, 0.872))
    cap.root.rotation_euler = (math.radians(4), math.radians(8), math.radians(6))
    sh = M.build_shield('KitShield').place((0.05, 0.78, 0.44), rot_z=30)
    bo = M.build_boots('KitBoots').place((0.42, -0.42, 0), rot_z=-20)
    bl = M.build_bolt('KitBolt').place((0.52, 0.06, 0.24), rot_z=-10)
    cs = M.build_coin_stack('KitCoins').place((0.62, 0.42, 0), rot_z=30)
    mp = M.build_map('KitMap', 0.9).place((-0.05, -0.80, 0.62), rot_z=-25)
    ct = M.build_counter('KitCounter', 42).place((0.0, 0.0, 1.25))
    return [d, cap, sh, bo, bl, cs, mp, ct]


STATE_CELLS = [('s_kit', s_kit, False, [('KIT AROUND THE 0.95 FIGURE (CAP WORN)', 28, 12, False)]),
               ('s_glow', s_glow, False, [('BOLT GLOW 0 / 3, COUNTER 0 / 98765', 0, 6, False)]),
               ('s_boots', s_boots, False, [('BOOTS REAR, BOOST 4', 150, 16, False)]),
               ('s_shield', s_shield, False, [('SHIELD REAR, ORANGE, POWER 2', 140, 10, False)]),
               ('s_maps', s_maps, False, [('MAP OPEN 0 / 0.3 / 0.6 / 1', 20, 14, False)]),
               ('s_sign', s_sign, False, [('DAY SIGN set_day(saturday)', 0, 4, False)]),
               ('s_poff', s_portal_off, True, [('PORTAL set_active(False)', 38, 16, False)]),
               ('s_pcyan', s_portal_cyan, True, [('PORTAL set_mode(cyan) + 1.45 POST', 0, 6, True)]),
               ('s_pback', s_portal_back, True, [('PORTAL BACK, set_mode(orange)', 150, 14, False)])]


def run(cells, out_name, cols, env):
    sc, cam, rig, lights, lab, dummies, t0 = env
    tiles = []
    for key, fn, tall, shots in cells:
        if ONLY and key not in ONLY:
            continue
        props = fn()
        pts = points(props)
        ymin = min(q.y for q in pts)
        dm = dummies[tall]
        for i, (label, az, el, with_dummy) in enumerate(shots):
            dm.hide(not with_dummy)
            dm.place((0, ymin - (1.0 if tall else 0.48), 0))
            lab.data.body = label
            f = os.path.join(TMP, 'tile_%s_%d.png' % (key, i))
            shoot(cam, rig, lights, pts + (points([dm]) if with_dummy else []), az, el, f, 1.10 if with_dummy else 1.14)
            tiles.append(f)
        dm.hide(True)
        for p in props:
            p.hide(True)
        print('cell %-8s %.1fs' % (key, time.time() - t0), flush=True)
    if not tiles:
        return
    rows = (len(tiles) + cols - 1) // cols
    sheet = np.ones((rows * TILE, cols * TILE, 4), dtype=np.float32)
    sheet[:, :, :3] = 0.55
    for i, f in enumerate(tiles):
        r, c = divmod(i, cols)
        y0 = (rows - 1 - r) * TILE
        sheet[y0:y0 + TILE, c * TILE:(c + 1) * TILE] = load(f)
    img = bpy.data.images.new('sheet', cols * TILE, rows * TILE, alpha=False)
    img.pixels.foreach_set(sheet.ravel())
    full = (not DRAFT) and (not ONLY)
    path = os.path.join(OUT, out_name + '.jpg') if full else os.path.join(TMP, 'draft_%s.jpg' % out_name)
    img.filepath_raw = path
    img.file_format = 'JPEG'
    img.save()
    bpy.data.images.remove(img)
    print('wrote', path, '%.1fs' % (time.time() - t0), flush=True)


def main():
    t0 = time.time()
    os.makedirs(TMP, exist_ok=True)
    os.makedirs(OUT, exist_ok=True)
    sc, cam, rig, lights, lab = studio()
    dummies = {False: M.build_scale_dummy('Dummy', kid_post=False), True: M.build_scale_dummy('DummyPost', kid_post=True)}
    for d in dummies.values():
        d.hide(True)
    env = (sc, cam, rig, lights, lab, dummies, t0)
    if '--states-only' not in ARGS:
        run(CELLS, 'props', 4, env)
    if '--main-only' not in ARGS:
        run(STATE_CELLS, 'props_states', 3, env)


if __name__ == '__main__':
    main()
