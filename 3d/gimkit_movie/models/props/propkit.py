"""propkit.py -- small mesh / material toolkit for the hero prop kit (Blender 4.5, no bpy.ops).

Everything is built with numpy arrays and written with from_pydata.  Props are modelled in a
"design frame" (X = screen right, -Y = towards the viewer, Z = up) and hung under a frame empty
that turns the design frame so the finished prop faces +X like the characters do."""
import math
import numpy as np
import bpy
import bmesh
from mathutils import Matrix, Vector
from mathutils.geometry import tessellate_polygon

TAU = 2.0 * math.pi


# ----------------------------------------------------------------------------- transforms
def T(x=0.0, y=0.0, z=0.0):
    M = np.eye(4)
    M[:3, 3] = (x, y, z)
    return M


def S(x=1.0, y=None, z=None):
    y = x if y is None else y
    z = x if z is None else z
    return np.diag([x, y, z, 1.0])


def _rot(axis, deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    M = np.eye(4)
    i, j = [(1, 2), (2, 0), (0, 1)][axis]
    M[i, i] = c
    M[i, j] = -s
    M[j, i] = s
    M[j, j] = c
    return M


def RX(d):
    return _rot(0, d)


def RY(d):
    return _rot(1, d)


def RZ(d):
    return _rot(2, d)


def frame(p, x, y, z):
    """4x4 from an origin and three axis vectors (normalised here)."""
    M = np.eye(4)
    for k, v in enumerate((x, y, z)):
        v = np.asarray(v, dtype=float)
        M[:3, k] = v / (np.linalg.norm(v) + 1e-12)
    M[:3, 3] = p
    return M


FACE = RX(90)      # local XY shape -> design XZ plane, local +Z -> towards the viewer (-Y)
G4 = RZ(90)        # design frame -> world (front = +X)


def srgb(c, a=1.0):
    if isinstance(c, str):
        c = c.lstrip('#')
        c = tuple(int(c[i:i + 2], 16) / 255.0 for i in (0, 2, 4))

    def f(x):
        return x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4
    return (f(c[0]), f(c[1]), f(c[2]), a)


# ----------------------------------------------------------------------------- materials
_MATS = {}


def mat(name, col, rough=0.6, metal=0.0, emit=None, es=0.0, alpha=1.0, spec=0.5, unique=False, vary=0.0,
        vary_scale=9.0, bump=0.0, bump_scale=500.0):
    """Principled material.  Shared by name unless unique=True (per-instance state materials).
    vary: +/- roughness and a slight value mottle from object-space noise; bump: fine surface grain."""
    if not unique:
        m = _MATS.get(name)
        try:
            if m is not None and m.name:
                return m
        except ReferenceError:
            pass
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = srgb(col)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    b.inputs['Specular IOR Level'].default_value = spec
    b.inputs['Alpha'].default_value = alpha
    b.inputs['Emission Color'].default_value = srgb(emit if emit is not None else col)
    b.inputs['Emission Strength'].default_value = es
    m.diffuse_color = srgb(col)
    if vary or bump:
        nt = m.node_tree
        tc = nt.nodes.new('ShaderNodeTexCoord')
        if vary:
            n = nt.nodes.new('ShaderNodeTexNoise')
            n.inputs['Scale'].default_value = vary_scale
            n.inputs['Detail'].default_value = 3.0
            nt.links.new(tc.outputs['Object'], n.inputs['Vector'])
            mr = nt.nodes.new('ShaderNodeMapRange')
            mr.inputs['From Min'].default_value = 0.25
            mr.inputs['From Max'].default_value = 0.75
            mr.inputs['To Min'].default_value = max(rough - vary, 0.05)
            mr.inputs['To Max'].default_value = min(rough + vary, 1.0)
            nt.links.new(n.outputs[0], mr.inputs['Value'])
            nt.links.new(mr.outputs[0], b.inputs['Roughness'])
            mv = nt.nodes.new('ShaderNodeMapRange')
            mv.inputs['From Min'].default_value = 0.25
            mv.inputs['From Max'].default_value = 0.75
            mv.inputs['To Min'].default_value = 0.90
            mv.inputs['To Max'].default_value = 1.06
            nt.links.new(n.outputs[0], mv.inputs['Value'])
            hsv = nt.nodes.new('ShaderNodeHueSaturation')
            hsv.inputs['Color'].default_value = srgb(col)
            nt.links.new(mv.outputs[0], hsv.inputs['Value'])
            nt.links.new(hsv.outputs[0], b.inputs['Base Color'])
        if bump:
            n2 = nt.nodes.new('ShaderNodeTexNoise')
            n2.inputs['Scale'].default_value = bump_scale
            n2.inputs['Detail'].default_value = 2.0
            nt.links.new(tc.outputs['Object'], n2.inputs['Vector'])
            bn = nt.nodes.new('ShaderNodeBump')
            bn.inputs['Strength'].default_value = bump
            bn.inputs['Distance'].default_value = 0.002
            nt.links.new(n2.outputs[0], bn.inputs['Height'])
            nt.links.new(bn.outputs[0], b.inputs['Normal'])
    if not unique:
        _MATS[name] = m
    return m


def bsdf(m):
    return m.node_tree.nodes['Principled BSDF']


def set_emit(m, strength=None, col=None):
    b = bsdf(m)
    if strength is not None:
        b.inputs['Emission Strength'].default_value = strength
    if col is not None:
        b.inputs['Emission Color'].default_value = srgb(col)


def set_col(m, col):
    bsdf(m).inputs['Base Color'].default_value = srgb(col)


# ----------------------------------------------------------------------------- 2D outlines
def area2(P):
    x, y = P[:, 0], P[:, 1]
    return 0.5 * float(np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y))


def ccw(P):
    P = np.asarray(P, dtype=float)
    return P if area2(P) > 0 else P[::-1].copy()


def fillet(pts, r, segs=3, closed=True):
    """Round the corners of a polyline / polygon with radius-ish r (scalar or per-vertex)."""
    P = np.asarray(pts, dtype=float)
    n = len(P)
    out = []
    for i in range(n):
        p = P[i]
        if not closed and i in (0, n - 1):
            out.append(p)
            continue
        a, b = P[i - 1], P[(i + 1) % n]
        la, lb = np.linalg.norm(a - p), np.linalg.norm(b - p)
        ri = r[i] if hasattr(r, '__len__') else r
        d = min(ri, 0.45 * la, 0.45 * lb)
        if d < 1e-6:
            out.append(p)
            continue
        p1, p2 = p + (a - p) / la * d, p + (b - p) / lb * d
        for k in range(segs + 1):
            t = k / segs
            out.append((1 - t) ** 2 * p1 + 2 * t * (1 - t) * p + t * t * p2)
    return np.array(out)


def offset(pts, d, limit=0.45):
    """Inset (d > 0) a closed CCW outline (miter joins, miter length clamped by `limit`)."""
    if abs(d) < 1e-9:
        return np.asarray(pts, dtype=float)
    P = np.asarray(pts, dtype=float)
    e1 = P - np.roll(P, 1, 0)
    e2 = np.roll(P, -1, 0) - P
    e1 /= np.linalg.norm(e1, axis=1, keepdims=True) + 1e-12
    e2 /= np.linalg.norm(e2, axis=1, keepdims=True) + 1e-12
    n1 = np.stack([-e1[:, 1], e1[:, 0]], 1)
    n2 = np.stack([-e2[:, 1], e2[:, 0]], 1)
    n = n1 + n2
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    k = 1.0 / np.maximum((n * n1).sum(1, keepdims=True), limit)
    return P + n * d * k


def rect(w, h, r=0.0, segs=3):
    P = np.array([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)])
    return fillet(P, r, segs) if r > 0 else P


def circle(r, n=16, rz=None):
    th = np.linspace(0, TAU, n, endpoint=False)
    return np.stack([r * np.cos(th), (r if rz is None else rz) * np.sin(th)], 1)


def stadium(w, h, n=10):
    r = h / 2
    a = np.linspace(-math.pi / 2, math.pi / 2, n)
    right = np.stack([w / 2 - r + r * np.cos(a), r * np.sin(a)], 1)
    left = np.stack([-(w / 2 - r) - r * np.cos(a), -r * np.sin(a)], 1)
    return np.vstack([right, left])


def star(n, ro, ri, rot=90.0):
    th = np.radians(rot) + np.arange(2 * n) * math.pi / n
    r = np.where(np.arange(2 * n) % 2 == 0, ro, ri)
    return np.stack([r * np.cos(th), r * np.sin(th)], 1)


def tess(outline):
    return [tuple(t) for t in tessellate_polygon([[Vector((float(x), float(y), 0.0)) for x, y in outline]])]


def smooth_keys(t, keys_t, keys_v, passes=2):
    v = np.interp(t, keys_t, keys_v)
    for _ in range(passes):
        p = np.concatenate([v[:1], v, v[-1:]])
        v = 0.25 * p[:-2] + 0.5 * p[1:-1] + 0.25 * p[2:]
    return v


# ----------------------------------------------------------------------------- mesh builder
class MB:
    """Accumulates vertices / faces / material slots / per-vertex UVs."""

    def __init__(self):
        self.V, self.UV, self.F, self.M = [], [], [], []
        self.n = 0

    def add(self, V, F, mat=0, xf=None, uv=None):
        V = np.asarray(V, dtype=float).reshape(-1, 3)
        if xf is not None:
            V = xf(V) if callable(xf) else V @ xf[:3, :3].T + xf[:3, 3]
        off = self.n
        self.V.append(V)
        self.UV.append(np.zeros((len(V), 2)) if uv is None else np.asarray(uv, dtype=float).reshape(-1, 2))
        self.n += len(V)
        F = [tuple(int(i) + off for i in f) for f in F]
        self.F += F
        if np.ndim(mat) == 0:
            self.M += [int(mat)] * len(F)
        else:
            self.M += [int(m) for m in mat]
        return off

    def grid(self, P, cu=False, cv=False, mat=0, xf=None, uv=None, keep=None):
        """P[nu, nv, 3]; mat scalar or per-cell array; keep = per-cell mask (holes)."""
        P = np.asarray(P, dtype=float)
        nu, nv = P.shape[:2]
        a, b = (nu if cu else nu - 1), (nv if cv else nv - 1)
        I, J = np.meshgrid(np.arange(a), np.arange(b), indexing='ij')
        I2, J2 = (I + 1) % nu, (J + 1) % nv
        F = np.stack([I * nv + J, I2 * nv + J, I2 * nv + J2, I * nv + J2], -1).reshape(-1, 4)
        m = np.broadcast_to(np.asarray(mat).reshape(-1) if np.ndim(mat) else np.asarray([mat]), (len(F),))
        if keep is not None:
            k = np.asarray(keep, dtype=bool).reshape(-1)
            F, m = F[k], m[k]
        return self.add(P.reshape(-1, 3), F.tolist(), m, xf, uv)

    def ngon(self, ring, mat=0, xf=None):
        return self.add(ring, [tuple(range(len(ring)))], mat, xf)

    def fan(self, ring, centre, mat=0, xf=None):
        ring = np.asarray(ring, dtype=float)
        n = len(ring)
        V = np.vstack([ring, np.asarray(centre, dtype=float)[None]])
        return self.add(V, [(i, (i + 1) % n, n) for i in range(n)], mat, xf)

    def mesh(self, name, mats=(), sharp=38.0, recalc=True):
        me = bpy.data.meshes.new(name)
        V = np.vstack(self.V)
        me.from_pydata(V.tolist(), [], self.F)
        me.polygons.foreach_set('material_index', np.asarray(self.M, dtype=np.int32))
        me.polygons.foreach_set('use_smooth', np.ones(len(self.F), dtype=bool))
        idx = np.zeros(len(me.loops), dtype=np.int32)
        me.loops.foreach_get('vertex_index', idx)
        uvl = me.uv_layers.new(name='UVMap')
        uvl.data.foreach_set('uv', np.vstack(self.UV)[idx].astype(np.float32).ravel())
        me.update()
        if recalc:
            bm = bmesh.new()
            bm.from_mesh(me)
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            bm.to_mesh(me)
            bm.free()
        if sharp is not None:
            me.set_sharp_from_angle(angle=math.radians(sharp))
        for m in mats:
            me.materials.append(m)
        return me


# ----------------------------------------------------------------------------- primitives
def prism(mb, outline, z0, z1, bevel=0.0, bsegs=2, mat=0, mat_cap=None, xf=None, corner=None):
    """Extrude a closed 2D outline along local Z with rounded rims.  mat_cap = material of the z1 face.
    corner=(r, segs): `outline` is a sharp polygon; every bevel ring is inset first and filleted
    after, which keeps spiky / concave shapes (bolts, stars) clean under a big bevel."""
    O = ccw(outline)
    b = min(bevel, (z1 - z0) * 0.49)
    if corner is None:
        ins = lambda d: offset(O, d)
    else:
        ins = lambda d: fillet(offset(O, d, 0.12), corner[0], corner[1])
    rings = []
    if b > 1e-6:
        for i in range(bsegs + 1):
            a = i / bsegs * math.pi / 2
            rings.append((ins(b * (1 - math.sin(a))), z0 + b * (1 - math.cos(a))))
        for i in range(bsegs, -1, -1):
            a = i / bsegs * math.pi / 2
            rings.append((ins(b * (1 - math.sin(a))), z1 - b * (1 - math.cos(a))))
    else:
        rings = [(ins(0.0), z0), (ins(0.0), z1)]
    n = len(rings[0][0])
    G = np.stack([np.column_stack([xy, np.full(n, z)]) for xy, z in rings], 0)
    mb.grid(G, cv=True, mat=mat, xf=xf)
    mb.add(G[-1], tess(rings[-1][0]), mat if mat_cap is None else mat_cap, xf)
    mb.add(G[0], [t[::-1] for t in tess(rings[0][0])], mat, xf)
    return G


def rbox(mb, sx, sy, sz, r=0.0, bevel=0.0, mat=0, mat_cap=None, xf=None, bsegs=2):
    """Rounded box centred on the local origin: rounded-rect outline in XY extruded along Z."""
    return prism(mb, rect(sx, sy, r), -sz / 2, sz / 2, bevel, bsegs, mat, mat_cap, xf)


def lathe(mb, prof, nseg=32, mat=0, xf=None, closed=False, mod=None, cap=True):
    """Revolve a profile [(r, z), ...] about local Z.  r = 0 at an end makes a pole fan.
    mat: int, per-segment list, or callable(r_mid, z_mid) -> int.  mod(R, TH, Z) -> (R, Z)."""
    P = np.asarray(prof, dtype=float)
    nseg_p = len(P) if closed else len(P) - 1
    if callable(mat):
        Q = np.vstack([P, P[:1]]) if closed else P
        sm = [int(mat(0.5 * (Q[i, 0] + Q[i + 1, 0]), 0.5 * (Q[i, 1] + Q[i + 1, 1]))) for i in range(nseg_p)]
    elif np.ndim(mat) == 0:
        sm = [int(mat)] * nseg_p
    else:
        sm = [int(m) for m in mat]
    lo = (not closed) and P[0, 0] < 1e-7
    hi = (not closed) and P[-1, 0] < 1e-7
    body = P[(1 if lo else 0):(len(P) - 1 if hi else len(P))]
    bm_ = sm[(1 if lo else 0):(len(sm) - 1 if hi else len(sm))]
    th = np.linspace(0, TAU, nseg, endpoint=False)
    R = np.repeat(body[:, 0:1], nseg, 1)
    Z = np.repeat(body[:, 1:2], nseg, 1)
    TH = np.repeat(th[None], len(body), 0)
    if mod is not None:
        R, Z = mod(R, TH, Z)
    G = np.stack([R * np.cos(TH), R * np.sin(TH), Z], -1)
    if len(body) > 1:
        cm = np.repeat(np.asarray(bm_, dtype=int)[:, None], nseg, 1)
        mb.grid(G, cu=closed, cv=True, mat=cm, xf=xf)
    if lo:
        mb.fan(G[0], (0, 0, P[0, 1]), sm[0], xf)
    elif cap and not closed:
        mb.ngon(G[0], sm[0], xf)
    if hi:
        mb.fan(G[-1], (0, 0, P[-1, 1]), sm[-1], xf)
    elif cap and not closed:
        mb.ngon(G[-1], sm[-1], xf)
    return G


def tube(mb, path, r, nseg=8, mat=0, closed=False, xf=None, caps=True):
    P = np.asarray(path, dtype=float)
    n = len(P)
    Tn = (np.roll(P, -1, 0) - np.roll(P, 1, 0)) if closed else np.gradient(P, axis=0)
    Tn = Tn / (np.linalg.norm(Tn, axis=1, keepdims=True) + 1e-12)
    a = np.cross(Tn[0], [0.0, 0.0, 1.0])
    if np.linalg.norm(a) < 1e-3:
        a = np.cross(Tn[0], [1.0, 0.0, 0.0])
    a /= np.linalg.norm(a)
    A = [a]
    for i in range(1, n):
        a = A[-1] - Tn[i] * np.dot(A[-1], Tn[i])
        a /= np.linalg.norm(a) + 1e-12
        A.append(a)
    A = np.array(A)
    B = np.cross(Tn, A)
    rr = np.broadcast_to(np.asarray(r, dtype=float), (n,))
    th = np.linspace(0, TAU, nseg, endpoint=False)
    G = P[:, None, :] + (A[:, None, :] * np.cos(th)[None, :, None] + B[:, None, :] * np.sin(th)[None, :, None]) * rr[:, None, None]
    mb.grid(G, cu=closed, cv=True, mat=mat, xf=xf)
    if caps and not closed:
        mb.ngon(G[0], mat, xf)
        mb.ngon(G[-1], mat, xf)
    return G


def band(mb, pts, nrm, up, w, th, mat=0, closed=False, xf=None):
    """Flat strap: rounded-rect section (w along `up`, th along `nrm`) swept through pts."""
    P = np.asarray(pts, dtype=float)
    N = np.broadcast_to(np.asarray(nrm, dtype=float), P.shape)
    U = np.broadcast_to(np.asarray(up, dtype=float), P.shape)
    c = min(w, th) * 0.3
    sec = [(-w / 2 + c, 0), (w / 2 - c, 0), (w / 2, c), (w / 2, th - c), (w / 2 - c, th), (-w / 2 + c, th),
           (-w / 2, th - c), (-w / 2, c)]
    G = np.stack([P + U * a + N * b for a, b in sec], 1)
    mb.grid(G, cu=closed, cv=True, mat=mat, xf=xf)
    if not closed:
        mb.ngon(G[0], mat, xf)
        mb.ngon(G[-1], mat, xf)
    return G


def bez(p0, p1, p2, n=12):
    t = np.linspace(0, 1, n)[:, None]
    p0, p1, p2 = (np.asarray(p, dtype=float) for p in (p0, p1, p2))
    return (1 - t) ** 2 * p0 + 2 * t * (1 - t) * p1 + t * t * p2


# ----------------------------------------------------------------------------- prop base class
class Prop:
    """A prop instance: .root (empty to place / animate), .parts {name: object}, set_* controls."""

    kind = 'prop'

    def __init__(self, name, collection=None):
        self.name = name
        self.coll = collection or bpy.context.scene.collection
        self.root = bpy.data.objects.new(name, None)
        self.root.empty_display_size = 0.1
        self.coll.objects.link(self.root)
        self.root['prop_kind'] = self.kind
        self.frame = bpy.data.objects.new(name + '_frame', None)
        self.frame.empty_display_size = 0.02
        self.coll.objects.link(self.frame)
        self.frame.parent = self.root
        self.frame.matrix_local = Matrix(G4.tolist())
        self.parts = {}

    def _link(self, key, ob, M=None, parent=None):
        self.coll.objects.link(ob)
        ob.parent = parent or self.frame
        if M is not None:
            ob.matrix_local = Matrix(np.asarray(M).tolist())
        self.parts[key] = ob
        return ob

    def part(self, key, mb, mats, M=None, parent=None, sharp=38.0, recalc=True):
        me = mb.mesh(self.name + '_' + key, mats, sharp, recalc)
        return self._link(key, bpy.data.objects.new(self.name + '_' + key, me), M, parent)

    def instance(self, key, me, M=None, parent=None):
        return self._link(key, bpy.data.objects.new(self.name + '_' + key, me), M, parent)

    def text(self, key, body, size, depth, material, M, parent=None, align='CENTER', bevel=0.0, bold=0.0):
        cu = bpy.data.curves.new(self.name + '_' + key, 'FONT')
        cu.body = body
        cu.size = size
        cu.extrude = depth
        cu.bevel_depth = bevel
        cu.bevel_resolution = 1
        cu.offset = bold
        cu.align_x = align
        cu.align_y = 'CENTER'
        cu.resolution_u = 6
        cu.materials.append(material)
        return self._link(key, bpy.data.objects.new(self.name + '_' + key, cu), M, parent)

    def place(self, loc=(0, 0, 0), rot_z=0.0, scale=1.0):
        self.root.location = loc
        self.root.rotation_euler = (0, 0, math.radians(rot_z))
        self.root.scale = (scale, scale, scale)
        return self

    def objects(self):
        return [self.root, self.frame] + list(self.parts.values())

    def hide(self, hidden=True):
        for o in self.objects():
            o.hide_render = hidden
            o.hide_viewport = hidden
