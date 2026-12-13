"""petbase.py -- shared assembly of a pet: skin from the sculpt, eyes and lids, weights,
details, facial shapes, and the pose / face application used by model.py."""
import math
import time
import numpy as np
import bpy
from mathutils import kdtree
import petkit as K
from petkit import Sculpt, JawWarp, Parts, unit, smoothstep, srgb, euler_mat, axis_mat


# ----------------------------------------------------------------------------- eyes
def eye_frame(eye):
    n = unit(eye['n'])
    a = unit(np.cross((0, 0, 1), n))          # towards the outer corner (left eye)
    v = np.cross(n, a)                        # up
    return n, a, v


def place_eye(sc, eye):
    """Put the eyeball centre under the skin: eye['at'] is a point near the surface."""
    n = unit(eye['n'])
    hit = sc.project(np.asarray(eye['at'], float) + n * 0.08, -n, solid_only=True)
    eye['c'] = hit - n * eye['R'] * eye.get('depth', 0.92)
    return eye


def carve_socket(sc, eye):
    """Cut the eye opening (an almond / round lens-shaped hole down to the eyeball)."""
    c = np.asarray(eye['c'], np.float32); R = eye['R']
    n, a, v = [x.astype(np.float32) for x in eye_frame(eye)]
    W, H = eye['lens'][0], eye['lens'][1]
    tau = math.radians(eye['lens'][2])
    a2 = a * math.cos(tau) + v * math.sin(tau); v2 = -a * math.sin(tau) + v * math.cos(tau)
    rho = (W * W + H * H) / (2 * H); off = rho - H

    def fn(P):
        q = P - c
        s = q @ a2; t = q @ v2
        sph = np.linalg.norm(q, axis=1) - R * eye.get('socket', 1.1)
        lens = np.maximum(np.hypot(s, t + off) - rho, np.hypot(s, t - off) - rho)
        back = -(q @ n) - 0.15 * R
        return np.maximum(np.maximum(sph, lens), back)
    ext = R * 1.3 + 0.06
    sc.custom(fn, c - ext, c + ext, k=eye.get('k', 0.003), mode='sub', group='socket')


def add_eyes(P, eye):
    """Eyeballs (bone Eye_L/R), highlight, and upper / lower lid shells (LidT_*, LidB_*)."""
    c = np.asarray(eye['c'], float); R = eye['R']
    n, a, v = eye_frame(eye)
    mk = P.mark()
    ir, pu = math.radians(eye['iris']), math.radians(eye.get('pupil', eye['iris'] * 0.55))
    ci, cp, cs = eye['iris_col'], eye.get('pupil_col', (0.004, 0.004, 0.005)), eye.get('sclera_col', (0.85, 0.83, 0.8))
    rings = 12
    P.sphere(c, R, axis=n, up=v, rings=rings, segs=16,
             colorfn=lambda th: cp if th < pu else (ci if th < ir else cs), bone='Eye_L', mat=1, smooth=True)

    def d(psi, lam):
        psi, lam = math.radians(psi), math.radians(lam)
        return math.cos(lam) * (math.cos(psi) * n + math.sin(psi) * v) + math.sin(lam) * a
    # highlight(s): small hexagons hovering on the cornea, fixed to the head
    for (hp, hl, hr) in eye.get('glints', [(22, -18, 0.2)]):
        ctr = c + d(hp, hl) * R * 1.006
        nn = d(hp, hl); uu = unit(np.cross(nn, a)); vv = np.cross(nn, uu)
        ring = [ctr + hr * R * (math.cos(t) * uu + math.sin(t) * vv) for t in np.linspace(0, 2 * math.pi, 7)[:-1]]
        P.sheet(ring, [tuple(range(6))], 0.0008, (1, 1, 1), 'Head', mat=2)
    # lids
    rl = R * eye.get('lid_r', 1.07)
    lam = np.linspace(-78, 78, 11)
    for name, p0, span, sgn in (('LidT_L', eye['lid_up'], 115, 1), ('LidB_L', -eye['lid_lo'], 100, -1)):
        psis = [p0 + sgn * span * t for t in (0, 0.1, 0.22, 0.36, 0.52, 0.68, 0.84, 1.0)]
        verts = [c + d(p0, l) * R * 0.97 for l in lam]                       # inner rim (thickness)
        for ps in psis:
            verts += [c + d(ps, l) * rl for l in lam]
        m = len(lam)
        faces = []
        for i in range(len(psis)):
            for k in range(m - 1):
                q = (i * m + k, i * m + k + 1, (i + 1) * m + k + 1, (i + 1) * m + k)
                faces.append(q if sgn > 0 else tuple(reversed(q)))
        P.add(verts, faces, eye['lid_col'], name, 0, smooth=eye.get('lid_smooth', False))
    P.mirror(mk)


# ----------------------------------------------------------------------------- assembly
def assemble(name, spec):
    """Turn a pet spec (see finx.py for the fields) into skin + details + armature."""
    t0 = time.time()
    sc, warp = spec['sculpt'], spec['warp']
    h = spec.get('h', 0.004)
    F, origin = sc.grid(h, warp)
    V, Q = K.surface_nets(F, origin, h)
    dens = spec['density'](V) if spec.get('density') else None
    V, T = K.reduce_mesh(V, Q, spec['tris'], smooth=spec.get('relax', 2), density=dens)
    rest, wj, _ = warp.close_mesh(V)
    cen = rest[T].mean(axis=1)
    nrm = np.cross(rest[T[:, 1]] - rest[T[:, 0]], rest[T[:, 2]] - rest[T[:, 0]])
    nrm /= np.maximum(np.linalg.norm(nrm, axis=1), 1e-12)[:, None]
    cols = spec['paint'](cen, nrm, sc)
    skin = K.make_object(name + '_Skin', rest, T, cols)

    arm = K.build_armature(name + '_Rig', spec['bones'])
    names, W = K.heat_weights(skin, arm, set(spec['heat_bones']))
    hb = [names.index(b) for b in spec['heat_bones']]
    # safety net: vertices bone-heat could not solve get their nearest bone
    bad = np.nonzero(W.sum(axis=1) < 0.05)[0]
    if len(bad):
        seg = [(np.array(arm.data.bones[names[j]].head_local), np.array(arm.data.bones[names[j]].tail_local)) for j in hb]
        for i in bad:
            p = rest[i]; best, bd = 0, 1e9
            for jj, (a, b) in enumerate(seg):
                ab = b - a; t = np.clip(((p - a) @ ab) / max(ab @ ab, 1e-12), 0, 1)
                dd = np.linalg.norm(p - (a + t * ab))
                if dd < bd:
                    best, bd = jj, dd
            W[i] = 0; W[i, hb[best]] = 1
    W /= np.maximum(W.sum(axis=1, keepdims=True), 1e-9)
    W = K.smooth_weights(W, T, iters=spec.get('wsmooth', 2))
    # rigid regions: (groups, bone or (boneL, boneR), keep-bones, softness)
    gnames = sorted({o['group'] for o in sc.ops if o['mode'] == 'add'})
    D = {g: sc.group_dist(rest, g) for g in gnames}
    for groups, bone, keep, soft in spec.get('rigid', []):
        dreg = np.min([D[g] for g in groups], axis=0)
        doth = np.min([D[g] for g in gnames if g not in groups], axis=0)
        mask = smoothstep(0.0, soft, doth - dreg)
        tgt = np.zeros_like(W)
        for kb in keep:
            for nm in (kb, K.mirror_name(kb)):
                if nm in names:
                    tgt[:, names.index(nm)] = W[:, names.index(nm)]
        if isinstance(bone, str):
            tgt[:, names.index(bone)] += 1.0 - tgt.sum(axis=1)
        else:
            left = rest[:, 1] >= 0
            rem = 1.0 - tgt.sum(axis=1)
            tgt[left, names.index(bone[0])] += rem[left]
            tgt[~left, names.index(bone[1])] += rem[~left]
        W = W * (1 - mask[:, None]) + tgt * mask[:, None]
    if spec.get('weight_hook'):
        W = spec['weight_hook'](names, W, rest, D)
    W /= np.maximum(W.sum(axis=1, keepdims=True), 1e-9)
    W = W * (1 - wj)[:, None]
    W[:, names.index('Jaw')] = wj
    W = K.set_weights(skin, names, W)
    K.add_armature_mod(skin, arm)

    kd = kdtree.KDTree(len(rest))
    for i, p in enumerate(rest):
        kd.insert(p, i)
    kd.balance()

    def skin_w(pt):
        _, i, _ = kd.find(pt)
        return {names[j]: float(W[i, j]) for j in np.nonzero(W[i] > 0)[0]}

    P = Parts()
    spec['parts'](P, sc)
    for eye in spec.get('eyes', []):
        add_eyes(P, eye)
    details = P.build(name + '_Details', skin_w)
    K.add_armature_mod(details, arm)

    for sname, fn in spec.get('shapes', {}).items():
        K.add_shape(skin, sname, fn(rest))

    tri = lambda ob: sum(len(p.vertices) - 2 for p in ob.data.polygons)
    arm['pet'] = name
    arm['mouth_open_deg'] = float(spec.get('mouth_max', 32.0))
    return dict(name=name, armature=arm, meshes=[skin, details], skin=skin, details=details,
                controls=dict(eyes=spec.get('eyes', []), expressions=spec.get('expressions', {}),
                              poses=spec.get('poses', {}), legs=spec['legs'], shapes=list(spec.get('shapes', {}))),
                triangles=tri(skin) + tri(details), tris_skin=tri(skin), tris_details=tri(details),
                build_seconds=time.time() - t0, spec=spec)


# ----------------------------------------------------------------------------- face
def set_face(pet, blink=0.0, upper=None, lower=0.0, tilt=0.0, look=(0.0, 0.0), mouth=0.0, smile=0.0,
             ears=None, **extra):
    """Facial controls (all driven by bones + two shape keys, so they key-frame normally).

    blink   0..1  both lids close           upper  0..1  upper-lid closure (default: neutral)
    lower   0..1  lower-lid raise (squint)  tilt   deg, + = angry slant (inner corner down), - = sad
    look    (yaw, pitch) of the eyeballs in degrees, + yaw = to the pet's left, + pitch = up
    mouth   0..1  jaw opening               smile  -1 (frown) .. +1 (smile), corner shapes
    ears    optional dict of bone -> (rx, ry, rz) armature-axis rotations (ears, gills, frills)
    """
    arm = pet['armature']
    for eye in pet['controls']['eyes']:
        n, a, v = eye_frame(eye)
        up0 = eye.get('upper_neutral', 0.08) if upper is None else upper
        lo = max(lower, blink * eye.get('blink_lower', 0.25))
        ang_l = lo * (eye['lid_lo'] - eye.get('close_to', 6.0))
        # the upper lid travels all the way down to the (slightly raised) lower lid on a blink
        ang_u = max(up0 * (eye['lid_up'] + eye.get('close_to', 6.0)), blink * (eye['lid_up'] + eye['lid_lo'] - ang_l + 2.0))
        for side, sg in (('L', 1.0), ('R', -1.0)):
            nn = n * (1, sg, 1); aa = a * (1, sg, 1); vv = v * (1, sg, 1)
            tl = axis_mat(nn, sg * tilt * (1.0 - 0.6 * blink))
            K.bone_rot_axis(arm, 'LidT_' + side, aa, sg * ang_u, extra=tl)
            K.bone_rot_axis(arm, 'LidB_' + side, aa, -sg * ang_l)
            yaw, pitch = look
            Re = axis_mat((0, 0, 1), yaw) @ axis_mat(aa, -sg * pitch)
            arm.pose.bones['Eye_' + side].rotation_quaternion = K._local_from_arm(arm.pose.bones['Eye_' + side], Re)
    K.bone_rot(arm, 'Jaw', 0, mouth * arm['mouth_open_deg'], 0)
    sk = pet['skin'].data.shape_keys
    if sk:
        if 'Smile' in sk.key_blocks:
            sk.key_blocks['Smile'].value = max(0.0, smile)
        if 'Frown' in sk.key_blocks:
            sk.key_blocks['Frown'].value = max(0.0, -smile)
    for b, r in (ears or {}).items():
        K.bone_rot(arm, b, *r)
    for b, r in extra.get('bones', {}).items():
        K.bone_rot(arm, b, *r)


def set_expression(pet, name):
    """Apply a named expression: neutral, blink, happy, sad, angry, scared."""
    ex = dict(pet['controls']['expressions'][name])
    set_face(pet, **ex)


# ----------------------------------------------------------------------------- body poses
def apply_pose(pet, pd):
    """Apply a pose definition dict:
        rot    {bone: (rx, ry, rz)}   FK, degrees, armature axes (see petkit.bone_rot)
        axrot  {bone: (axis, deg)}    FK about an arbitrary armature-space axis (wing folding)
        move   {bone: (dx, dy, dz)}   translations in model units (Root, Hips ...)
        ik     {leg: (dx, dy, dz)}    plant that leg's wrist / hock at rest position + offset
        paw    {leg: pitch_deg}       paw pitch for IK legs (0 = flat on the ground)
        face   kwargs for set_face    ground  True -> drop / lift so the lowest point is on z=0
    """
    arm = pet['armature']
    legs = pet['controls']['legs']
    K.reset_pose(arm)
    sk = pet['skin'].data.shape_keys
    if sk:
        for kb in sk.key_blocks[1:]:
            kb.value = 0.0
    for b, off in pd.get('move', {}).items():
        K.bone_move(arm, b, off)
    for b, r in pd.get('rot', {}).items():
        for nm in ([b] if b in arm.pose.bones else []):
            K.bone_rot(arm, nm, *r)
    bpy.context.view_layer.update()
    rpb = arm.pose.bones['Root']
    root = rpb.matrix @ rpb.bone.matrix_local.inverted()      # Root's pose delta in armature space
    for leg, off in pd.get('ik', {}).items():
        L = legs[leg]
        rest_t = arm.data.bones[L['lower']].tail_local
        tgt = root @ (rest_t + type(rest_t)([float(c) for c in off]))
        K.ik_two_bone(arm, L['upper'], L['lower'], tgt, L['pole'])
        pitch = pd.get('paw', {}).get(leg, 0.0)
        for hb in L['hold']:
            ang = pd.get('foot' if hb.endswith('Foot') else 'paw', {}).get(leg, 0.0)
            K.hold_orientation(arm, hb, np.array(root.to_3x3()) @ euler_mat(0, ang, 0))
    for b, (axis, deg) in pd.get('axrot', {}).items():
        K.bone_rot_axis(arm, b, axis, deg)
    set_face(pet, **pd.get('face', {}))
    bpy.context.view_layer.update()
    if pd.get('ground', True):
        s = arm.matrix_world.to_scale()[2]
        zmin = K.posed_min_z(pet['meshes'])
        dz = (arm.matrix_world.translation[2] - zmin) / s
        pb = arm.pose.bones['Root']
        cur = pb.bone.matrix_local.to_3x3() @ pb.location
        K.bone_move(arm, 'Root', (cur[0], cur[1], cur[2] + dz))
        bpy.context.view_layer.update()


def corner_shapes(corner, sigma, smile=(-0.006, 0.004, 0.011), frown=(0.002, 0.0, -0.009)):
    """Smile / Frown shape keys: a gaussian pull of the mouth corners (left corner given)."""
    cl = np.asarray(corner, float)

    def mk(d):
        def fn(rest):
            q = np.array(rest); q[:, 1] = np.abs(q[:, 1])
            w = np.exp(-np.sum((q - cl) ** 2, axis=1) / (2 * sigma ** 2))
            out = np.zeros_like(rest)
            out[:, 0] = d[0] * w; out[:, 1] = d[1] * w * np.sign(rest[:, 1]); out[:, 2] = d[2] * w
            return out
        return fn
    return {'Smile': mk(smile), 'Frown': mk(frown)}


def surface(sc, origin, direction):
    """Ray-hit on the sculpt -> (point, outward normal)."""
    p = sc.project(origin, direction, solid_only=True)
    e = 0.002
    g = np.array([float(sc.dist((p + d)[None, :], solid_only=True)[0] - sc.dist((p - d)[None, :], solid_only=True)[0])
                  for d in (np.array((e, 0, 0)), np.array((0, e, 0)), np.array((0, 0, e)))])
    return p, unit(g)
