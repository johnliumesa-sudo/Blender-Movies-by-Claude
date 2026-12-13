"""petkit.py -- sculpt / mesh / rig engine used by model.py (the three companion pets).

Pipeline (all deterministic, no external assets):

  1. Sculpt     -- an anatomical sculpt described as signed-distance primitives (ellipsoids,
                   round cones, flattened blades) that are smooth-blended like clay.  It is
                   evaluated on a regular grid (numpy, mirror-symmetric in Y).
  2. JawWarp    -- the head is sculpted with the mouth OPEN (a fan-shaped space warp about the
                   jaw hinge), meshed, and then closed again with the exact inverse of the
                   linear-blend skinning the Jaw bone will apply.  The mouth therefore has a
                   real cavity and re-opens without artefacts.
  3. surface_nets + reduce -- the field is polygonised and collapsed (symmetrically) to a
                   gently faceted, flat-shaded low-poly skin.
  4. Parts      -- every crisp detail (claws, collar, horns, wings, gills, eyes, lids, teeth)
                   is an explicit hand-built mesh with thickness, skinned rigidly to a bone.
  5. Rig helpers-- armature creation, bone-heat skin weights with analytic corrections,
                   armature-axis FK posing, two-bone analytic IK for the legs.
"""
import math
import numpy as np
import bpy
import bmesh
from mathutils import Vector, Matrix, Quaternion, kdtree

F32 = np.float32


# ----------------------------------------------------------------------------- math
def vec(*a):
    return np.array(a if len(a) > 1 else a[0], dtype=np.float64)


def unit(v):
    v = np.asarray(v, dtype=np.float64)
    n = np.linalg.norm(v)
    return v / n if n > 1e-12 else v


def euler_mat(rx, ry, rz):
    """Rotation matrix (numpy 3x3) from XYZ euler angles in DEGREES: R = Rz @ Ry @ Rx."""
    rx, ry, rz = math.radians(rx), math.radians(ry), math.radians(rz)
    cx, sx, cy, sy, cz, sz = math.cos(rx), math.sin(rx), math.cos(ry), math.sin(ry), math.cos(rz), math.sin(rz)
    Rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    Ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    Rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    return Rz @ Ry @ Rx


def axis_mat(axis, deg):
    """Rotation matrix about an arbitrary axis (degrees)."""
    return np.array(Matrix.Rotation(math.radians(deg), 3, Vector(unit(axis))))


def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def srgb(hexstr):
    """'#rrggbb' -> linear RGB tuple."""
    h = hexstr.lstrip('#')
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255.0
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return tuple(out)


# ----------------------------------------------------------------------------- SDF primitives
def sd_ellipsoid(q, r):
    r = np.asarray(r, F32)
    k0 = np.linalg.norm(q / r, axis=1)
    k1 = np.linalg.norm(q / (r * r), axis=1)
    return np.where(k1 > 1e-9, k0 * (k0 - 1.0) / np.maximum(k1, 1e-9), -float(r.min())).astype(F32)


def sd_roundcone(p, a, b, r1, r2):
    a = np.asarray(a, F32); b = np.asarray(b, F32)
    ba = b - a
    l2 = float(ba @ ba)
    rr = r1 - r2
    a2 = l2 - rr * rr
    il2 = 1.0 / l2
    pa = p - a
    y = pa @ ba
    z = y - l2
    w = pa * l2 - ba[None, :] * y[:, None]
    x2 = np.einsum('ij,ij->i', w, w)
    y2 = y * y * l2
    z2 = z * z * l2
    k = np.sign(rr) * rr * rr * x2
    d1 = np.sqrt(x2 + z2) * il2 - r2
    d2 = np.sqrt(x2 + y2) * il2 - r1
    d3 = (np.sqrt(np.maximum(x2 * a2 * il2, 0)) + y * rr) * il2 - r1
    return np.where(np.sign(z) * a2 * z2 > k, d1, np.where(np.sign(y) * a2 * y2 < k, d2, d3)).astype(F32)


def sd_box(q, half, rad=0.0):
    d = np.abs(q) - (np.asarray(half, F32) - rad)
    return (np.linalg.norm(np.maximum(d, 0), axis=1) + np.minimum(d.max(axis=1), 0) - rad).astype(F32)


def smin(a, b, k):
    if k <= 1e-6:
        return np.minimum(a, b)
    h = np.clip(k - np.abs(a - b), 0, None) / k
    return np.minimum(a, b) - h * h * k * 0.25


def smax(a, b, k):
    return -smin(-a, -b, k)


class Sculpt:
    """A clay sculpt: an ordered list of SDF primitives with smooth add / subtract.

    Only the +Y (left) half and centre-line forms are described; every evaluation folds
    y -> |y| so the sculpt is exactly mirror symmetric.  `group` tags are used later for
    colour rules and skin-weight masks."""

    def __init__(self):
        self.ops = []
        self._xf = None

    def xform(self, pivot=None, scale=1.0, offset=(0, 0, 0)):
        """Everything added until xform() is called again without arguments is scaled about
        `pivot` and then moved by `offset` (used to size a head designed at 1:1)."""
        self._xf = None if pivot is None else (np.asarray(pivot, F32), float(scale), np.asarray(offset, F32))

    def _op(self, fn, lo, hi, k, mode, group, nowarp=False):
        if self._xf is not None:
            piv, s, off = self._xf
            f0 = fn
            fn = lambda P, f0=f0, piv=piv, s=s, off=off: s * f0((P - off - piv) / s + piv)
            lo = piv + s * (np.asarray(lo, float) - piv) + off; hi = piv + s * (np.asarray(hi, float) - piv) + off
            k = k * s
        self.ops.append(dict(fn=fn, lo=np.asarray(lo, float), hi=np.asarray(hi, float), k=k, mode=mode,
                             group=group, nowarp=nowarp))

    def ell(self, c, r, rot=None, k=0.02, group='body', mode='add'):
        """Ellipsoid, centre c, radii r, optional XYZ-euler rotation in degrees."""
        c = np.asarray(c, F32); r = np.asarray(r, F32)
        if rot is None:
            fn = lambda P: sd_ellipsoid(P - c, r)
            ext = r
        else:
            R = euler_mat(*rot).astype(F32)
            fn = lambda P: sd_ellipsoid((P - c) @ R, r)
            ext = np.full(3, r.max())
        self._op(fn, c - ext, c + ext, k, mode, group)

    def cone(self, a, b, ra, rb, k=0.02, group='body', mode='add', flat=None):
        """Round cone a->b with end radii.  flat=(axis, f) squashes it to 1/f thickness along axis."""
        a = np.asarray(a, F32); b = np.asarray(b, F32)
        if float(np.linalg.norm(b - a)) < 1e-6:
            b = a + np.array([0, 0, 1e-4], F32)
        ext = max(ra, rb)
        lo = np.minimum(a, b) - ext; hi = np.maximum(a, b) + ext
        if flat is None:
            fn = lambda P: sd_roundcone(P, a, b, ra, rb)
        else:
            t = unit(flat[0]).astype(F32); f = float(flat[1])
            b2 = b + (f - 1) * float((b - a) @ t) * t

            def fn(P):
                q = P - a
                q = q + (f - 1) * (q @ t)[:, None] * t[None, :]
                return sd_roundcone(q + a, a, b2, ra, rb) / f
        self._op(fn, lo, hi, k, mode, group)

    def chain(self, pts, radii, k=0.02, group='body', flat=None):
        for i in range(len(pts) - 1):
            self.cone(pts[i], pts[i + 1], radii[i], radii[i + 1], k=k, group=group, flat=flat)

    def box(self, c, half, rot=None, rad=0.004, k=0.01, group='body', mode='add'):
        c = np.asarray(c, F32); half = np.asarray(half, F32)
        R = (euler_mat(*rot) if rot is not None else np.eye(3)).astype(F32)
        fn = lambda P: sd_box((P - c) @ R, half, rad)
        ext = np.full(3, float(np.linalg.norm(half)))
        self._op(fn, c - ext, c + ext, k, mode, group)

    def custom(self, fn, lo, hi, k=0.0, mode='sub', group='cut', nowarp=False):
        self._op(fn, lo, hi, k, mode, group, nowarp)

    # -- evaluation at arbitrary points (closed / rest space) ---------------------------
    def dist(self, P, solid_only=False, groups=None):
        """Combined field at points P (N,3).  solid_only=True ignores every subtraction
        (used to tell 'inside the mouth / socket' surfaces from outer skin)."""
        P = np.array(P, F32).reshape(-1, 3)
        P[:, 1] = np.abs(P[:, 1])
        F = np.full(len(P), 1e3, F32)
        for op in self.ops:
            if groups is not None and op['group'] not in groups:
                continue
            if op['mode'] == 'add':
                F = smin(F, op['fn'](P), op['k'])
            elif not solid_only:
                d = op['fn'](P)
                F = smax(F, -d, op['k']) if op['mode'] == 'sub' else smax(F, d, op['k'])
        return F

    def group_dist(self, P, groups):
        """Hard-union distance to the 'add' primitives of the given group(s)."""
        if isinstance(groups, str):
            groups = (groups,)
        P = np.array(P, F32).reshape(-1, 3)
        P[:, 1] = np.abs(P[:, 1])
        F = np.full(len(P), 1e3, F32)
        for op in self.ops:
            if op['mode'] == 'add' and op['group'] in groups:
                F = np.minimum(F, op['fn'](P))
        return F

    def project(self, origin, direction, tmax=1.0, solid_only=True):
        """Sphere-trace from origin along direction; returns the surface hit point."""
        o = np.asarray(origin, float); d = unit(direction)
        t = 0.0
        for _ in range(80):
            f = float(self.dist((o + d * t)[None, :], solid_only=solid_only)[0])
            if abs(f) < 2e-4 or t > tmax:
                break
            t += f * 0.8
        return o + d * t

    # -- grid evaluation ----------------------------------------------------------------
    def grid(self, h, warp=None, margin=4):
        adds = [o for o in self.ops if o['mode'] == 'add']
        lo = np.min([o['lo'] for o in adds], axis=0) - margin * h
        hi = np.max([o['hi'] for o in adds], axis=0) + margin * h
        if warp is not None:
            lo = np.minimum(lo, warp.lo - margin * h); hi = np.maximum(hi, warp.hi + margin * h)
        lo[1] = 0.0
        n = np.ceil((hi - lo) / h).astype(int) + 1
        axes = [(lo[i] + h * np.arange(n[i])).astype(F32) for i in range(3)]
        F = np.full(tuple(n), 1e3, F32)

        def block(blo, bhi, pad):
            sl = []
            for i in range(3):
                i0 = max(0, int(math.floor((blo[i] - pad - lo[i]) / h)))
                i1 = min(int(n[i]), int(math.ceil((bhi[i] + pad - lo[i]) / h)) + 1)
                if i1 <= i0:
                    return None, None
                sl.append(slice(i0, i1))
            X, Y, Z = np.meshgrid(axes[0][sl[0]], axes[1][sl[1]], axes[2][sl[2]], indexing='ij')
            return tuple(sl), np.stack([X.ravel(), Y.ravel(), Z.ravel()], axis=1)

        for op in self.ops:
            use_warp = warp is not None and not op['nowarp'] and warp.touches(op['lo'], op['hi'])
            pad = op['k'] + 2 * h + (warp.pad if use_warp else 0.0)
            sl, P = block(op['lo'], op['hi'], pad)
            if sl is None:
                continue
            if use_warp:
                P = warp.to_closed(P)[0]
            sub = F[sl]
            d = op['fn'](P).reshape(sub.shape)
            if op['mode'] == 'add':
                F[sl] = smin(sub, d, op['k'])
            elif op['mode'] == 'sub':
                F[sl] = smax(sub, -d, op['k'])
            else:
                F[sl] = smax(sub, d, op['k'])
        if warp is not None:
            sl, P = block(warp.lo, warp.hi, 2 * h)
            if sl is not None:
                g = warp.to_closed(P)[1].reshape(F[sl].shape)
                F[sl] = np.maximum(F[sl], -g)
        full = np.concatenate([F[:, :0:-1, :], F], axis=1)
        origin = np.array([lo[0], -h * (n[1] - 1), lo[2]])
        return full, origin


class JawWarp:
    """Fan-shaped opening of the mouth about a Y-axis hinge (see module docstring).

    hinge=(x,z)   jaw joint;  beta = pitch of the closed mouth line (deg, + = rising forward)
    theta         opening angle the sculpt is made at (deg)
    phi1          the fan of flesh below the mouth line that stretches (deg)
    r1,r2         radial falloff (no jaw motion beyond r2 from the hinge)
    yc,ysoft      half-width of the mouth and lateral softness (None = full width cut)
    curl          lift of the mouth corners (smile), metres at |y| = yc
    gap           thin permanent slit between the lips in the closed pose
    """

    def __init__(self, hinge, beta=0.0, theta=22.0, phi1=110.0, r1=0.12, r2=0.2, yc=None, ysoft=0.02,
                 curl=0.0, gap=0.0025):
        self.hx, self.hz = hinge
        self.beta = math.radians(beta); self.theta = math.radians(theta); self.phi1 = math.radians(phi1)
        self.r1, self.r2, self.yc, self.ysoft, self.curl, self.gap = r1, r2, yc, ysoft, curl, gap
        self.pad = r2 * self.theta + 0.01
        ymax = (yc + ysoft + 0.01) if yc is not None else 10.0
        self.lo = np.array([self.hx - r2, -ymax, self.hz - r2]); self.hi = np.array([self.hx + r2, ymax, self.hz + r2])

    def touches(self, lo, hi):
        return bool(np.all(hi > self.lo - self.pad) and np.all(lo < self.hi + self.pad))

    def _polar(self, P):
        ay = np.abs(P[:, 1])
        c = self.curl * np.minimum(ay / self.yc, 1.5) ** 2 if (self.yc is not None and self.curl) else 0.0
        dx = P[:, 0] - self.hx; dz = P[:, 2] - c - self.hz
        cb, sb = math.cos(self.beta), math.sin(self.beta)
        al = dx * cb + dz * sb; pe = -dx * sb + dz * cb
        r = np.sqrt(al * al + pe * pe)
        phi = np.arctan2(pe, al)
        m = 1.0 - smoothstep(self.r1, self.r2, r)
        if self.yc is not None:
            m = m * (1.0 - smoothstep(self.yc - self.ysoft, self.yc + self.ysoft, ay))
        return r, phi, m, c

    def _unpolar(self, P, r, phi, c):
        cb, sb = math.cos(self.beta), math.sin(self.beta)
        al = r * np.cos(phi); pe = r * np.sin(phi)
        Q = np.array(P, dtype=P.dtype)
        Q[:, 0] = self.hx + al * cb - pe * sb
        Q[:, 2] = self.hz + c + al * sb + pe * cb
        return Q

    def to_closed(self, P):
        """Open-pose points -> (closed-pose points, signed distance to the mouth gap)."""
        r, phi, m, c = self._polar(P)
        tm = self.theta * m
        lower = (phi <= -tm) & (phi >= -self.phi1)
        phic = np.where(lower, (phi + tm) / np.maximum(1.0 - tm / self.phi1, 1e-3), phi)
        ingap = (phi < 0) & (phi > -tm)
        phic = np.where(ingap, 0.0, phic)
        Q = self._unpolar(P, r, phic, c)
        up = r * np.sin(np.clip(phi, 0, math.pi / 2))
        dn = r * np.sin(np.clip(-tm - phi, 0, math.pi / 2)) - self.gap * np.minimum(m * 4, 1.0)
        g = np.where(phi >= 0, up, np.where(phi <= -tm, dn, -np.minimum(r * np.sin(np.clip(-phi, 0, 1.5)),
                                                                        r * np.sin(np.clip(phi + tm, 0, 1.5)))))
        g = np.where(m < 0.03, 1.0, g)
        return Q.astype(F32), g.astype(F32)

    def close_mesh(self, P):
        """Open-pose vertices -> (rest vertices, jaw weights, approx closed positions)."""
        P = np.asarray(P, float)
        r, phi, m, c = self._polar(P)
        tm = self.theta * m
        upper = phi > -tm * 0.5
        low = np.minimum((phi + tm) / np.maximum(1 - tm / self.phi1, 1e-3), 0.0)
        phic = np.where(upper, np.maximum(phi, 0.0), low)
        a = np.clip((phic + self.phi1) / self.phi1, 0, 1)
        w = np.where(upper | (phi < -self.phi1), 0.0, a * m)
        th = self.theta
        ct, st = math.cos(th), math.sin(th)
        dx = P[:, 0] - self.hx; dz = P[:, 2] - self.hz
        # (1-w) I + w R   with R = [[c, s], [-s, c]]  (rotation about +Y)
        a11 = (1 - w) + w * ct; a12 = w * st; a21 = -w * st; a22 = (1 - w) + w * ct
        det = a11 * a22 - a12 * a21
        rx = (a22 * dx - a12 * dz) / det; rz = (-a21 * dx + a11 * dz) / det
        rest = P.copy(); rest[:, 0] = self.hx + rx; rest[:, 2] = self.hz + rz
        return rest, w, rest.copy()


# ----------------------------------------------------------------------------- meshing
_CORNERS = np.array([(0, 0, 0), (1, 0, 0), (0, 1, 0), (1, 1, 0), (0, 0, 1), (1, 0, 1), (0, 1, 1), (1, 1, 1)])
_EDGES = [(0, 1), (2, 3), (4, 5), (6, 7), (0, 2), (1, 3), (4, 6), (5, 7), (0, 4), (1, 5), (2, 6), (3, 7)]


def surface_nets(F, origin, h):
    """All-quad surface of F < 0 (naive surface nets).  Returns verts (N,3), quads (M,4)."""
    nx, ny, nz = F.shape
    inside = F < 0
    count = np.zeros((nx - 1, ny - 1, nz - 1), np.int8)
    for dx, dy, dz in _CORNERS:
        count += inside[dx:nx - 1 + dx, dy:ny - 1 + dy, dz:nz - 1 + dz]
    active = (count > 0) & (count < 8)
    idx = np.argwhere(active)
    vid = np.full(active.shape, -1, np.int64)
    vid[active] = np.arange(len(idx))
    acc = np.zeros((len(idx), 3))
    cnt = np.zeros(len(idx))
    for a, b in _EDGES:
        ca, cb = _CORNERS[a], _CORNERS[b]
        fa = F[idx[:, 0] + ca[0], idx[:, 1] + ca[1], idx[:, 2] + ca[2]].astype(float)
        fb = F[idx[:, 0] + cb[0], idx[:, 1] + cb[1], idx[:, 2] + cb[2]].astype(float)
        m = (fa < 0) != (fb < 0)
        t = np.where(m, fa / np.where(m, fa - fb, 1.0), 0.0)
        acc[m] += idx[m] + ca + t[m, None] * (cb - ca)
        cnt[m] += 1
    verts = origin + h * acc / np.maximum(cnt, 1)[:, None]
    quads = []
    for axis in range(3):
        u, v = [d for d in range(3) if d != axis]
        e = np.zeros(3, int); e[axis] = 1
        lo = [0, 0, 0]; hi = [nx, ny, nz]
        hi[axis] -= 1
        lo[u] = lo[v] = 1
        hi[u] -= 1; hi[v] -= 1
        s0 = inside[lo[0]:hi[0], lo[1]:hi[1], lo[2]:hi[2]]
        s1 = inside[lo[0] + e[0]:hi[0] + e[0], lo[1] + e[1]:hi[1] + e[1], lo[2] + e[2]:hi[2] + e[2]]
        P = np.argwhere(s0 != s1) + lo
        flip = s0[tuple((P - lo).T)]
        cells = []
        for du, dv in ((0, 0), (-1, 0), (-1, -1), (0, -1)):
            c = P.copy(); c[:, u] += du; c[:, v] += dv
            cells.append(vid[c[:, 0], c[:, 1], c[:, 2]])
        q = np.stack(cells, axis=1)
        if axis == 1:
            flip = ~flip
        q[flip] = q[flip][:, ::-1]
        quads.append(q)
    quads = np.concatenate(quads)
    quads = quads[(quads >= 0).all(axis=1)]
    return verts, quads


def _mesh_from(name, verts, faces):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], [tuple(int(i) for i in f) for f in faces])
    me.update()
    return me


def reduce_mesh(verts, quads, target_tris, smooth=2, symmetry=True, density=None):
    """Relax then collapse-decimate a dense quad mesh down to ~target_tris flat facets.
    density: optional per-vertex array in 0..1 -- 1 keeps the most detail there."""
    me = _mesh_from('_dense', verts, quads)
    ob = bpy.data.objects.new('_dense', me)
    bpy.context.collection.objects.link(ob)
    if smooth:
        sm = ob.modifiers.new('Relax', 'SMOOTH'); sm.factor = 0.5; sm.iterations = smooth
    dec = ob.modifiers.new('Dec', 'DECIMATE')
    dec.decimate_type = 'COLLAPSE'
    dec.ratio = min(1.0, target_tris / (2.0 * len(quads)))
    dec.use_symmetry = symmetry; dec.symmetry_axis = 'Y'
    dec.use_collapse_triangulate = True
    if density is not None:
        vg = ob.vertex_groups.new(name='density')
        w = 1.0 - np.clip(density, 0, 1)        # decimate removes MORE where weight is high
        for wv in np.unique(np.round(w, 2)):
            vg.add([int(i) for i in np.nonzero(np.round(w, 2) == wv)[0]], float(wv), 'REPLACE')
        dec.vertex_group = 'density'; dec.vertex_group_factor = 4.0
    dg = bpy.context.evaluated_depsgraph_get()
    out = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    bpy.data.objects.remove(ob); bpy.data.meshes.remove(me)
    bm = bmesh.new(); bm.from_mesh(out)
    bmesh.ops.dissolve_degenerate(bm, dist=1e-5, edges=bm.edges)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    V = np.array([v.co[:] for v in bm.verts]); T = np.array([[v.index for v in f.verts] for f in bm.faces])
    bm.free(); bpy.data.meshes.remove(out)
    return V, T


# ----------------------------------------------------------------------------- materials
def get_materials():
    """Three shared materials: matte (0), gloss (1), glow (2); all read the 'Col' attribute."""
    mats = []
    for name, rough, emit in (('PetMatte', 0.82, 0.0), ('PetGloss', 0.12, 0.0), ('PetGlow', 0.6, 1.1)):
        m = bpy.data.materials.get(name)
        if m is None:
            m = bpy.data.materials.new(name); m.use_nodes = True
            nt = m.node_tree
            b = nt.nodes['Principled BSDF']
            a = nt.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Col'
            nt.links.new(a.outputs['Color'], b.inputs['Base Color'])
            b.inputs['Roughness'].default_value = rough
            if 'Specular IOR Level' in b.inputs:
                b.inputs['Specular IOR Level'].default_value = 0.25 if rough > 0.5 else 0.6
            if emit:
                nt.links.new(a.outputs['Color'], b.inputs['Emission Color'])
                b.inputs['Emission Strength'].default_value = emit
        mats.append(m)
    return mats


def make_object(name, verts, faces, face_cols, face_mats=None, smooth=None):
    me = _mesh_from(name, verts, faces)
    attr = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER')
    fc = np.asarray(face_cols, F32)
    counts = np.array([len(f) for f in faces])
    cols = np.repeat(np.concatenate([fc, np.ones((len(fc), 1), F32)], axis=1), counts, axis=0)
    attr.data.foreach_set('color', cols.ravel())
    for m in get_materials():
        me.materials.append(m)
    if face_mats is not None:
        me.polygons.foreach_set('material_index', np.asarray(face_mats, np.int32))
    sm = np.zeros(len(faces), bool) if smooth is None else np.asarray(smooth, bool)
    me.polygons.foreach_set('use_smooth', sm)
    me.update()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    return ob


# ----------------------------------------------------------------------------- explicit parts
def mirror_name(n):
    if n.startswith('FL_'):
        return 'FR_' + n[3:]
    if n.startswith('BL_'):
        return 'BR_' + n[3:]
    return n.replace('_L', '_R')


def _mirror_spec(spec):
    if isinstance(spec, str):
        return mirror_name(spec)
    if isinstance(spec, dict):
        return {mirror_name(k): v for k, v in spec.items()}
    p = spec[1]
    return (spec[0], (p[0], -p[1], p[2]))


class Parts:
    """Collector for hand-built detail meshes.  Every add() takes a colour (linear RGB), a
    bone spec and a material slot (0 matte, 1 gloss, 2 glow).

    bone spec:  'Head'                      rigid to one bone
                {'A': .4, 'B': .6}          fixed blend
                ('skin', (x, y, z))         copy the skin weights found at that point (rigid)
                [spec, spec, ...]           one spec per vertex (or per ring for loft())"""

    def __init__(self):
        self.v, self.f, self.col, self.mat, self.smooth, self.w = [], [], [], [], [], []

    def add(self, verts, faces, color, bone, mat=0, smooth=False):
        base = len(self.v)
        verts = [tuple(float(c) for c in v) for v in verts]
        self.v.extend(verts)
        percol = isinstance(color, list)
        for i, f in enumerate(faces):
            self.f.append(tuple(base + int(j) for j in f))
            self.col.append(tuple(color[i]) if percol else tuple(color))
            self.mat.append(mat); self.smooth.append(smooth)
        if isinstance(bone, list):
            assert len(bone) == len(verts)
            self.w.extend(bone)
        else:
            self.w.extend([bone] * len(verts))
        return base

    def loft(self, pts, radii, n=6, color=(1, 1, 1), bone='Head', mat=0, up=(0, 0, 1), phase=0.0, caps=True,
             colors=None, smooth=False, closed=False):
        """Faceted tube through pts.  radii: scalar or (ru, rv) per point; 0 makes an apex.
        colors: optional colour per segment.  bone may be a list with one spec per ring."""
        pts = [np.asarray(p, float) for p in pts]
        m = len(pts)
        verts, ringidx, vb = [], [], []
        u_prev = None
        for i, p in enumerate(pts):
            if closed:
                t = unit(pts[(i + 1) % m] - pts[i - 1])
            else:
                t = unit(pts[min(i + 1, m - 1)] - pts[max(i - 1, 0)])
            u = np.asarray(up, float) if u_prev is None else u_prev
            u = u - (u @ t) * t
            if np.linalg.norm(u) < 1e-6:
                u = np.cross(t, (1, 0, 0))
            u = unit(u); v = np.cross(t, u)
            u_prev = u
            r = radii[i] if isinstance(radii, (list, tuple)) else radii
            ru, rv = (r if isinstance(r, (list, tuple)) else (r, r))
            b = bone[i] if isinstance(bone, list) else bone
            if ru <= 1e-9 and rv <= 1e-9:
                ringidx.append([len(verts)]); verts.append(p); vb.append(b)
            else:
                ring = []
                for k in range(n):
                    a = phase + 2 * math.pi * k / n
                    ring.append(len(verts)); verts.append(p + ru * math.cos(a) * u + rv * math.sin(a) * v); vb.append(b)
                ringidx.append(ring)
        faces, fcol = [], []
        segs = m if closed else m - 1
        for i in range(segs):
            A, B = ringidx[i], ringidx[(i + 1) % m]
            c = colors[i] if colors is not None else color
            for k in range(n):
                k2 = (k + 1) % n
                if len(A) == 1 and len(B) == 1:
                    continue
                if len(A) == 1:
                    faces.append((A[0], B[k2], B[k]))
                elif len(B) == 1:
                    faces.append((A[k], A[k2], B[0]))
                else:
                    faces.append((A[k], A[k2], B[k2], B[k]))
                fcol.append(tuple(c))
        if caps and not closed:
            if len(ringidx[0]) > 1:
                faces.append(tuple(reversed(ringidx[0]))); fcol.append(tuple(colors[0] if colors is not None else color))
            if len(ringidx[-1]) > 1:
                faces.append(tuple(ringidx[-1])); fcol.append(tuple(colors[-1] if colors is not None else color))
        return self.add(verts, faces, fcol, vb, mat, smooth)

    def spike(self, base, tip, r, n=5, color=(1, 1, 1), bone='Head', mat=0, bend=None, up=(0, 0, 1), phase=0.0):
        """Pointed spike / claw.  bend: optional offset of the mid-point (curved claw)."""
        base = np.asarray(base, float); tip = np.asarray(tip, float)
        r2 = r if isinstance(r, (list, tuple)) else (r, r)
        if bend is None:
            return self.loft([base, tip], [r2, 0.0], n, color, bone, mat, up, phase)
        mid = (base + tip) * 0.5 + np.asarray(bend, float)
        return self.loft([base, mid, tip], [r2, (r2[0] * 0.62, r2[1] * 0.62), 0.0], n, color, bone, mat, up, phase)

    def box(self, c, half, R=None, color=(1, 1, 1), bone='Head', mat=0):
        R = np.eye(3) if R is None else np.asarray(R, float)
        c = np.asarray(c, float)
        vs = [c + R @ (np.array([sx, sy, sz]) * half) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
        fs = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
        return self.add(vs, fs, color, bone, mat)

    def sheet(self, verts, faces, thick, color, bone, mat=0, color_back=None):
        """A thin shell with real thickness from a single-layer sheet (membranes, flaps, tags)."""
        V = np.asarray(verts, float)
        N = np.zeros_like(V)
        for f in faces:
            p = V[list(f)]
            nrm = np.zeros(3)
            for i in range(1, len(f) - 1):
                nrm += np.cross(p[i] - p[0], p[i + 1] - p[0])
            for i in f:
                N[i] += nrm
        N /= np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]
        nv = len(V)
        top = V + N * thick * 0.5; bot = V - N * thick * 0.5
        fs = [tuple(f) for f in faces] + [tuple(nv + i for i in reversed(f)) for f in faces]
        percol = isinstance(color, list)
        cf = list(color) if percol else [color] * len(faces)
        cb = cf if color_back is None else (list(color_back) if isinstance(color_back, list) else [color_back] * len(faces))
        cols = cf + cb
        edges = {}
        for fi, f in enumerate(faces):
            for i in range(len(f)):
                a, b = f[i], f[(i + 1) % len(f)]
                edges.setdefault((min(a, b), max(a, b)), []).append((a, b, fi))
        for key, lst in edges.items():
            if len(lst) == 1:
                a, b, fi = lst[0]
                fs.append((b, a, nv + a, nv + b)); cols.append(cf[fi])
        bones = bone + bone if isinstance(bone, list) else bone
        return self.add(np.concatenate([top, bot]), fs, cols, bones, mat)

    def sphere(self, c, r, axis=(1, 0, 0), up=(0, 0, 1), rings=8, segs=12, colorfn=None, color=(1, 1, 1), bone='Head',
               mat=0, smooth=True, squash=(1, 1, 1)):
        """UV sphere whose pole points along `axis`.  colorfn(polar_angle_rad) -> colour."""
        n = unit(axis); u = np.asarray(up, float); u = unit(u - (u @ n) * n); v = np.cross(n, u)
        c = np.asarray(c, float)
        verts = [c + n * r * squash[2]]
        for i in range(1, rings):
            th = math.pi * i / rings
            for k in range(segs):
                a = 2 * math.pi * k / segs
                verts.append(c + r * (math.cos(th) * n * squash[2] + math.sin(th) * (math.cos(a) * u * squash[0] + math.sin(a) * v * squash[1])))
        verts.append(c - n * r * squash[2])
        faces, cols = [], []
        for i in range(rings):
            th = math.pi * (i + 0.5) / rings
            col = colorfn(th) if colorfn else color
            for k in range(segs):
                k2 = (k + 1) % segs
                if i == 0:
                    faces.append((0, 1 + k, 1 + k2))
                elif i == rings - 1:
                    b = 1 + (i - 1) * segs
                    faces.append((b + k, len(verts) - 1, b + k2))
                else:
                    a0 = 1 + (i - 1) * segs; b0 = a0 + segs
                    faces.append((a0 + k, b0 + k, b0 + k2, a0 + k2))
                cols.append(col)
        return self.add(verts, faces, cols, bone, mat, smooth)

    def mark(self):
        return (len(self.v), len(self.f))

    def xform(self, mark, pivot, scale, offset=(0, 0, 0)):
        """Scale (about pivot) then move everything added since mark()."""
        piv = np.asarray(pivot, float); off = np.asarray(offset, float)
        for i in range(mark[0], len(self.v)):
            self.v[i] = tuple(piv + scale * (np.asarray(self.v[i]) - piv) + off)

    def mirror(self, mark):
        """Mirror (y -> -y) everything added since mark(); bone names swap L <-> R."""
        v0, f0 = mark
        nv, nf = len(self.v), len(self.f)
        off = nv - v0
        for i in range(f0, nf):
            self.f.append(tuple(j + off for j in reversed(self.f[i])))
            self.col.append(self.col[i]); self.mat.append(self.mat[i]); self.smooth.append(self.smooth[i])
        for i in range(v0, nv):
            x, y, z = self.v[i]
            self.v.append((x, -y, z)); self.w.append(_mirror_spec(self.w[i]))

    def build(self, name, skin_weights=None):
        """-> (object, vertex weight dicts).  skin_weights(point) -> {bone: w} resolves 'skin' specs."""
        ob = make_object(name, self.v, self.f, self.col, self.mat, self.smooth)
        bm = bmesh.new(); bm.from_mesh(ob.data)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(ob.data); bm.free()
        cache = {}
        groups = {}
        for i, spec in enumerate(self.w):
            if isinstance(spec, str):
                d = {spec: 1.0}
            elif isinstance(spec, dict):
                d = spec
            else:
                key = tuple(round(float(c), 5) for c in spec[1])
                if key not in cache:
                    cache[key] = skin_weights(spec[1])
                d = cache[key]
            for b, w in d.items():
                groups.setdefault((b, round(w, 4)), []).append(i)
        for (b, w), idx in groups.items():
            vg = ob.vertex_groups.get(b) or ob.vertex_groups.new(name=b)
            vg.add(idx, w, 'REPLACE')
        return ob


# ----------------------------------------------------------------------------- rig
def build_armature(name, bones):
    """bones: list of (name, head, tail, parent or None, deform).  Returns the armature object."""
    arm = bpy.data.armatures.new(name)
    ob = bpy.data.objects.new(name, arm)
    bpy.context.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.mode_set(mode='EDIT')
    for bn, head, tail, parent, deform in bones:
        eb = arm.edit_bones.new(bn)
        eb.head = Vector([float(c) for c in head]); eb.tail = Vector([float(c) for c in tail])
        eb.use_deform = bool(deform)
        if parent:
            eb.parent = arm.edit_bones[parent]
            eb.use_connect = False
    bpy.ops.object.mode_set(mode='OBJECT')
    for pb in ob.pose.bones:
        pb.rotation_mode = 'QUATERNION'
    arm.display_type = 'STICK'
    return ob


def heat_weights(skin, arm, heat_bones):
    """Blender's bone-heat weights for the bones in heat_bones.  Returns (names, W[N,B])."""
    saved = {b.name: b.use_deform for b in arm.data.bones}
    for b in arm.data.bones:
        b.use_deform = b.name in heat_bones
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    skin.select_set(True); arm.select_set(True)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.parent_set(type='ARMATURE_AUTO')
    for b in arm.data.bones:
        b.use_deform = saved[b.name]
    names = [b.name for b in arm.data.bones]
    gi = {skin.vertex_groups[n].index: names.index(n) for n in names if n in skin.vertex_groups}
    W = np.zeros((len(skin.data.vertices), len(names)))
    for v in skin.data.vertices:
        for g in v.groups:
            if g.group in gi:
                W[v.index, gi[g.group]] = g.weight
    return names, W


def smooth_weights(W, tris, iters=2, lam=0.5, mask=None):
    """Laplacian smoothing of the weight matrix over the mesh graph."""
    n = len(W)
    e = np.concatenate([tris[:, [0, 1]], tris[:, [1, 2]], tris[:, [2, 0]]])
    e = np.concatenate([e, e[:, ::-1]])
    deg = np.bincount(e[:, 0], minlength=n).astype(float)
    for _ in range(iters):
        acc = np.zeros_like(W)
        np.add.at(acc, e[:, 0], W[e[:, 1]])
        avg = acc / np.maximum(deg, 1)[:, None]
        l = lam if mask is None else lam * mask[:, None]
        W = W * (1 - l) + avg * l
    return W


def set_weights(ob, names, W, max_inf=4):
    W = np.array(W)
    if W.shape[1] > max_inf:
        thr = -np.sort(-W, axis=1)[:, max_inf - 1:max_inf]
        W = np.where(W >= thr, W, 0.0)
    W[W < 0.01] = 0
    W /= np.maximum(W.sum(axis=1, keepdims=True), 1e-9)
    for vg in list(ob.vertex_groups):
        ob.vertex_groups.remove(vg)
    for j, nme in enumerate(names):
        vg = ob.vertex_groups.new(name=nme)
        col = np.round(W[:, j], 3)
        nz = np.nonzero(col > 0)[0]
        for wv in np.unique(col[nz]):
            vg.add([int(i) for i in nz[col[nz] == wv]], float(wv), 'REPLACE')
    return W


def add_armature_mod(ob, arm):
    ob.parent = arm
    for m in ob.modifiers:
        if m.type == 'ARMATURE':
            m.object = arm
            return m
    m = ob.modifiers.new('Armature', 'ARMATURE'); m.object = arm
    return m


def add_shape(ob, name, disp):
    """Add a shape key from a per-vertex displacement array (N,3)."""
    if ob.data.shape_keys is None:
        ob.shape_key_add(name='Basis')
    sk = ob.shape_key_add(name=name)
    co = np.zeros(len(ob.data.vertices) * 3)
    ob.data.vertices.foreach_get('co', co)
    sk.data.foreach_set('co', co + np.asarray(disp, float).ravel())
    sk.value = 0.0
    return sk


# ----------------------------------------------------------------------------- posing helpers
def reset_pose(arm):
    for pb in arm.pose.bones:
        pb.rotation_mode = 'QUATERNION'
        pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)


def _local_from_arm(pb, R):
    B = pb.bone.matrix_local.to_3x3()
    return (B.inverted() @ Matrix(np.asarray(R).tolist()) @ B).to_quaternion()


def bone_rot(arm, name, rx=0.0, ry=0.0, rz=0.0):
    """FK: rotate a bone by XYZ euler angles (degrees) expressed in the ARMATURE's axes
    (X forward, Y left, Z up), relative to its parent.  +ry pitches nose-down / swings a
    leg backwards / lifts a tail; +rz yaws to the left; +rx rolls right-side-down."""
    pb = arm.pose.bones[name]
    pb.rotation_quaternion = _local_from_arm(pb, euler_mat(rx, ry, rz))


def bone_rot_axis(arm, name, axis, deg, extra=None):
    """FK: rotate a bone about an arbitrary armature-space axis (optionally after `extra`)."""
    pb = arm.pose.bones[name]
    R = axis_mat(axis, deg)
    if extra is not None:
        R = np.asarray(extra) @ R
    pb.rotation_quaternion = _local_from_arm(pb, R)


def bone_move(arm, name, offset):
    """Translate a bone by an armature-space offset (unscaled model units)."""
    pb = arm.pose.bones[name]
    pb.location = pb.bone.matrix_local.to_3x3().inverted() @ Vector([float(c) for c in offset])


def _aim(arm, pb, direction):
    pb.rotation_quaternion = (1, 0, 0, 0)
    bpy.context.view_layer.update()
    M0 = pb.matrix.to_3x3().normalized()
    q = Vector(M0.col[1]).rotation_difference(Vector(direction))
    pb.rotation_quaternion = (M0.inverted() @ q.to_matrix() @ M0).to_quaternion()
    bpy.context.view_layer.update()


def ik_two_bone(arm, upper, lower, target, pole):
    """Analytic two-bone IK in armature space: puts the tail of `lower` on `target`, bending
    the middle joint towards `pole` (a direction)."""
    pu, pl = arm.pose.bones[upper], arm.pose.bones[lower]
    pu.rotation_quaternion = (1, 0, 0, 0); pl.rotation_quaternion = (1, 0, 0, 0)
    bpy.context.view_layer.update()
    H = Vector(pu.head)
    l1, l2 = pu.bone.length, pl.bone.length
    d = Vector(target) - H
    dist = min(max(d.length, abs(l1 - l2) + 1e-4), l1 + l2 - 1e-4)
    dn = d.normalized()
    cosA = (l1 * l1 + dist * dist - l2 * l2) / (2 * l1 * dist)
    A = math.acos(max(-1.0, min(1.0, cosA)))
    pv = Vector(pole); pv = pv - dn * pv.dot(dn)
    pv = pv.normalized() if pv.length > 1e-6 else dn.orthogonal().normalized()
    u = dn * math.cos(A) + pv * math.sin(A)
    _aim(arm, pu, u)
    K = H + u * l1
    _aim(arm, pl, (H + dn * dist - K).normalized())


def hold_orientation(arm, name, R=None):
    """Make a bone keep its REST orientation in armature space (optionally rotated by R),
    whatever its parents do -- used to keep paws flat on the ground."""
    pb = arm.pose.bones[name]
    pb.rotation_quaternion = (1, 0, 0, 0)
    bpy.context.view_layer.update()
    M0 = pb.matrix.to_3x3().normalized()
    B = pb.bone.matrix_local.to_3x3()
    want = (Matrix(np.asarray(R).tolist()) @ B) if R is not None else B
    pb.rotation_quaternion = (M0.inverted() @ want).to_quaternion()
    bpy.context.view_layer.update()


def posed_min_z(objs):
    """Lowest world z of the evaluated (posed) meshes."""
    dg = bpy.context.evaluated_depsgraph_get()
    zmin = 1e9
    for ob in objs:
        ev = ob.evaluated_get(dg)
        me = ev.to_mesh()
        co = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('co', co)
        co = co.reshape(-1, 3)
        M = np.array(ev.matrix_world)
        z = co @ M[2, :3] + M[2, 3]
        zmin = min(zmin, float(z.min()))
        ev.to_mesh_clear()
    return zmin
