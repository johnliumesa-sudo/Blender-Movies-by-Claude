"""Geometry kernel for the gim character system (numpy only + bpy mesh output).

Everything an accessory needs to be *modelled* rather than assembled from primitives:

  MeshData      accumulates grids / polygons with per-corner UVs and material indices and
                writes one bpy mesh with foreach_set (fast: ~10 ms for 10k faces).
  Surf          the director's gim body as a radial height field R(direction) sampled from
                the subdivided limit surface.  Vectorised: project / normal / wrap / raycast /
                plane rings.  Every accessory is conformed to the body through this object,
                so nothing floats and nothing intersects.
  sheet()       turns a surface grid into a closed shell with real thickness.
  tube(), revolve(), plate(), cube helpers.

All coordinates are "body space": origin at the body centre, +X forward, +Y left, +Z up.
"""
import math
import numpy as np

TAU = 2.0 * math.pi


# ----------------------------------------------------------------------------- small maths
def unit(v, axis=-1):
    n = np.linalg.norm(v, axis=axis, keepdims=True)
    return v / np.maximum(n, 1e-12)


def smoothstep(a, b, x):
    t = np.clip((np.asarray(x, dtype=float) - a) / (b - a), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def lerp(a, b, t):
    return a + (b - a) * t


def bump(x, c, w):
    """Smooth bell centred on c with half-width w (exactly 0 outside)."""
    t = np.clip(1.0 - np.abs((np.asarray(x, dtype=float) - c) / w), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def angdiff(a, b):
    """Signed smallest difference a-b of two angles (radians)."""
    return (np.asarray(a) - b + math.pi) % TAU - math.pi


def rot_axis(axis, ang):
    """3x3 rotation matrix about a unit axis."""
    x, y, z = unit(np.asarray(axis, dtype=float))
    c, s = math.cos(ang), math.sin(ang)
    C = 1.0 - c
    return np.array([[c + x * x * C, x * y * C - z * s, x * z * C + y * s],
                     [y * x * C + z * s, c + y * y * C, y * z * C - x * s],
                     [z * x * C - y * s, z * y * C + x * s, c + z * z * C]])


def euler_xyz(rx, ry, rz):
    return rot_axis((0, 0, 1), rz) @ rot_axis((0, 1, 0), ry) @ rot_axis((1, 0, 0), rx)


def catmull(pts, n, closed=False):
    """Catmull-Rom spline through pts (k,d) resampled to n points, uniform in parameter."""
    P = np.asarray(pts, dtype=float)
    k = len(P)
    if closed:
        t = np.linspace(0, k, n, endpoint=False)
    else:
        t = np.linspace(0, k - 1, n)
    i = np.floor(t).astype(int)
    f = (t - i)[:, None]
    if closed:
        p0, p1, p2, p3 = P[(i - 1) % k], P[i % k], P[(i + 1) % k], P[(i + 2) % k]
    else:
        i = np.clip(i, 0, k - 2)
        f = (t - i)[:, None]
        p0, p1, p2, p3 = P[np.clip(i - 1, 0, k - 1)], P[i], P[i + 1], P[np.clip(i + 2, 0, k - 1)]
    return 0.5 * ((2 * p1) + (-p0 + p2) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f * f
                  + (-p0 + 3 * p1 - 3 * p2 + p3) * f ** 3)


def resample(path, n, closed=False):
    """Resample a polyline to n points equally spaced in arc length."""
    P = np.asarray(path, dtype=float)
    if closed:
        P = np.vstack([P, P[:1]])
    d = np.linalg.norm(np.diff(P, axis=0), axis=1)
    s = np.concatenate([[0], np.cumsum(d)])
    t = np.linspace(0, s[-1], n, endpoint=not closed)
    return np.stack([np.interp(t, s, P[:, k]) for k in range(P.shape[1])], 1)


def hash01(*k):
    """Deterministic pseudo-random float in [0,1) from integers/floats."""
    x = 0.0
    for i, v in enumerate(k):
        x += (float(v) + 1.2345) * (12.9898 + 78.233 * i)
    return (math.sin(x) * 43758.5453123) % 1.0


def rng(seed):
    return np.random.RandomState(int(seed) & 0x7FFFFFFF)


# ----------------------------------------------------------------------------- mesh container
class MeshData:
    """Accumulates geometry; write with to_mesh().  Materials are referenced by slot index."""

    def __init__(self):
        self.V = []
        self.nv = 0
        self.loops = []       # flat vertex indices
        self.sizes = []       # loop_total per face
        self.mats = []
        self.smooth = []
        self.uvs = []         # per loop

    # -- generic
    def add(self, V, F, mat=0, uv=None, smooth=True):
        """V (n,3); F (m,k) int array or list of index tuples; uv per-vertex (n,2) or per-corner (m,k,2)."""
        V = np.asarray(V, dtype=np.float64).reshape(-1, 3)
        off = self.nv
        self.V.append(V)
        self.nv += len(V)
        if isinstance(F, np.ndarray):
            m, k = F.shape
            self.loops.append((F + off).ravel())
            self.sizes.append(np.full(m, k, dtype=np.int32))
            if uv is None:
                cu = np.zeros((m * k, 2))
            else:
                uv = np.asarray(uv, dtype=np.float64)
                cu = uv[F].reshape(-1, 2) if uv.ndim == 2 else uv.reshape(-1, 2)
        else:
            m = len(F)
            flat = np.fromiter((i for f in F for i in f), dtype=np.int64)
            self.loops.append(flat + off)
            self.sizes.append(np.array([len(f) for f in F], dtype=np.int32))
            if uv is None:
                cu = np.zeros((len(flat), 2))
            else:
                cu = np.asarray(uv, dtype=np.float64)[flat]
        self.uvs.append(cu)
        self.mats.append(np.broadcast_to(np.asarray(mat, dtype=np.int32), (m,)).copy())
        self.smooth.append(np.full(m, bool(smooth)))
        return off

    # -- structured grid
    def add_grid(self, P, closed_u=False, closed_v=False, mat=0, flip=False, uv=None, uv_scale=1.0,
                 smooth=True, keep=None):
        """P[nu,nv,3].  Face normal = dP/du x dP/dv (use flip to reverse).
        uv: None -> arc-length UVs (world units * uv_scale); or (UU, VV) arrays of shape
        (nu + closed_u, nv + closed_v) (the extra row/column closes the seam).
        mat: int or array [nu_cells, nv_cells]."""
        P = np.asarray(P, dtype=np.float64)
        nu, nv = P.shape[:2]
        cu, cv = (nu if closed_u else nu - 1), (nv if closed_v else nv - 1)
        I, J = np.meshgrid(np.arange(cu), np.arange(cv), indexing="ij")
        I2, J2 = (I + 1) % nu, (J + 1) % nv
        F = np.stack([I * nv + J, I2 * nv + J, I2 * nv + J2, I * nv + J2], -1).reshape(-1, 4)
        if uv is None:
            UU, VV = arc_uv(P, closed_u, closed_v)
            UU, VV = UU * uv_scale, VV * uv_scale
        else:
            UU, VV = uv
            UU = np.broadcast_to(UU, (nu + closed_u, nv + closed_v))
            VV = np.broadcast_to(VV, (nu + closed_u, nv + closed_v))
        A = np.stack([UU, VV], -1)
        C = np.stack([A[I, J], A[I + 1, J], A[I + 1, J + 1], A[I, J + 1]], 2).reshape(-1, 4, 2)
        if flip:
            F = F[:, ::-1]
            C = C[:, ::-1]
        m = np.asarray(mat)
        if m.ndim == 2:
            m = m.reshape(-1)
        if keep is not None:                       # cell mask [cu, cv]: drop the False cells (holes)
            k = np.asarray(keep, dtype=bool).reshape(-1)
            F, C = F[k], C[k]
            if m.ndim == 1:
                m = m[k]
        return self.add(P.reshape(-1, 3), F, mat=m, uv=C, smooth=smooth)

    def add_fan(self, ring, centre=None, mat=0, flip=False, uv=None, smooth=True):
        """Cap a closed ring (n,3) with a triangle fan around its centre."""
        ring = np.asarray(ring, dtype=np.float64)
        n = len(ring)
        c = ring.mean(0) if centre is None else np.asarray(centre, dtype=np.float64)
        V = np.vstack([ring, c[None]])
        i = np.arange(n)
        F = np.stack([i, (i + 1) % n, np.full(n, n)], 1)
        if flip:
            F = F[:, ::-1]
        if uv is None:
            uv = np.zeros((n + 1, 2))
        return self.add(V, F, mat=mat, uv=uv, smooth=smooth)

    def merge(self, other, mat_offset=0):
        off = self.nv
        for V in other.V:
            self.V.append(V)
        self.nv += other.nv
        for L in other.loops:
            self.loops.append(L + off)
        self.sizes += other.sizes
        self.mats += [m + mat_offset for m in other.mats]
        self.smooth += other.smooth
        self.uvs += other.uvs

    def transform(self, R=None, t=None):
        """Apply rotation matrix R (3x3) then translation t to everything added so far."""
        for k, V in enumerate(self.V):
            W = V if R is None else V @ np.asarray(R).T
            if t is not None:
                W = W + np.asarray(t, dtype=np.float64)
            self.V[k] = W
        return self

    def tri_count(self):
        return int(sum(int((s - 2).sum()) for s in self.sizes))

    def all_verts(self):
        return np.vstack(self.V) if self.V else np.zeros((0, 3))

    # -- output
    def to_mesh(self, name, materials=(), sharp_angle=40.0, origin=None):
        import bpy
        me = bpy.data.meshes.new(name)
        if not self.V:
            return me
        V = np.vstack(self.V)
        if origin is not None:
            V = V - np.asarray(origin, dtype=np.float64)
        loops = np.concatenate(self.loops).astype(np.int32)
        sizes = np.concatenate(self.sizes).astype(np.int32)
        starts = np.concatenate([[0], np.cumsum(sizes)[:-1]]).astype(np.int32)
        me.vertices.add(len(V))
        me.vertices.foreach_set("co", V.astype(np.float32).ravel())
        me.loops.add(len(loops))
        me.loops.foreach_set("vertex_index", loops)
        me.polygons.add(len(sizes))
        me.polygons.foreach_set("loop_start", starts)
        me.polygons.foreach_set("loop_total", sizes)
        me.polygons.foreach_set("material_index", np.concatenate(self.mats).astype(np.int32))
        me.polygons.foreach_set("use_smooth", np.concatenate(self.smooth))
        uvl = me.uv_layers.new(name="UVMap")
        uvl.data.foreach_set("uv", np.concatenate(self.uvs).astype(np.float32).ravel())
        me.update(calc_edges=True)
        if sharp_angle is not None:
            me.set_sharp_from_angle(angle=math.radians(sharp_angle))
        for m in materials:
            me.materials.append(m)
        return me


def arc_uv(P, closed_u=False, closed_v=False):
    """Arc-length UV arrays (nu+closed_u, nv+closed_v) for a grid, averaged so they stay rectangular."""
    Pu = np.concatenate([P, P[:1]], 0) if closed_u else P
    Pv = np.concatenate([P, P[:, :1]], 1) if closed_v else P
    du = np.linalg.norm(np.diff(Pu, axis=0), axis=-1).mean(1)
    dv = np.linalg.norm(np.diff(Pv, axis=1), axis=-1).mean(0)
    U = np.concatenate([[0], np.cumsum(du)])
    V = np.concatenate([[0], np.cumsum(dv)])
    return np.meshgrid(U, V, indexing="ij")


def grid_normals(P, closed_u=False, closed_v=False):
    """Smooth vertex normals of a grid (dP/du x dP/dv)."""
    def d(A, axis, closed):
        if closed:
            return np.roll(A, -1, axis) - np.roll(A, 1, axis)
        g = np.gradient(A, axis=axis)
        return g
    Du = d(P, 0, closed_u)
    Dv = d(P, 1, closed_v)
    return unit(np.cross(Du, Dv))


def sheet(md, P, thick, closed_u=False, mat=0, mat_in=None, N=None, uv=None, uv_scale=1.0, flip=False,
          cap_ends=True, edge_taper=0.0):
    """Add a surface grid P[nu,nv] as a shell with thickness: outer skin, inner skin (offset
    -N*thick) and the edge walls.  thick may be a scalar or an array [nu,nv].
    Outer normal = dP/du x dP/dv unless flip.  Returns vertex offset."""
    P = np.asarray(P, dtype=np.float64)
    nu, nv = P.shape[:2]
    if N is None:
        N = grid_normals(P, closed_u)
        if flip:
            N = -N
    th = np.broadcast_to(np.asarray(thick, dtype=np.float64), (nu, nv)).copy()
    if edge_taper > 0:
        v = np.linspace(0, 1, nv)
        th = th * (1 - edge_taper * (1 - smoothstep(0, 0.18, np.minimum(v, 1 - v))))[None, :]
    Q = P - N * th[..., None]
    loop = np.concatenate([P, Q[:, ::-1]], 1)          # [nu, 2nv]
    if uv is None:
        UU, VV = arc_uv(P, closed_u, False)
        UU, VV = UU * uv_scale, VV * uv_scale
    else:
        UU, VV = uv
        UU = np.broadcast_to(UU, (nu + closed_u, nv))
        VV = np.broadcast_to(VV, (nu + closed_u, nv))
    U2 = np.concatenate([UU, UU[:, ::-1], UU[:, :1]], 1)
    V2 = np.concatenate([VV, VV[:, ::-1], VV[:, :1]], 1)
    cu = nu if closed_u else nu - 1
    m = np.zeros((cu, 2 * nv), dtype=np.int32) + mat
    if mat_in is not None:
        m[:, nv:2 * nv - 1] = mat_in
    off = md.add_grid(loop, closed_u=closed_u, closed_v=True, mat=m, uv=(U2, V2), flip=flip)
    if cap_ends and not closed_u:
        for i, fl in ((0, True), (nu - 1, False)):
            ring = loop[i]
            idx = list(range(len(ring)))
            F = [idx[::-1] if (fl != flip) else idx]
            md.add(ring, F, mat=mat, uv=np.stack([U2[i, :-1], V2[i, :-1]], 1))
    return off


def tube(md, path, radius, nseg=10, closed=False, mat=0, up=(0, 0, 1), cap=True, uv_scale=1.0, squash=1.0,
         twist=0.0):
    """Sweep a circle (optionally squashed along the frame's second axis) along path (n,3).
    radius: scalar or array (n,)."""
    P = np.asarray(path, dtype=np.float64)
    n = len(P)
    if closed:
        T = unit(np.roll(P, -1, 0) - np.roll(P, 1, 0))
    else:
        T = unit(np.gradient(P, axis=0))
    upv = np.broadcast_to(np.asarray(up, dtype=np.float64), P.shape)
    A = np.cross(upv, T)
    bad = np.linalg.norm(A, axis=1) < 1e-4
    if bad.any():
        A[bad] = np.cross(np.array([1.0, 0, 0]), T[bad])
    A = unit(A)
    B = np.cross(T, A)
    r = np.broadcast_to(np.asarray(radius, dtype=np.float64), (n,))
    th = np.linspace(0, TAU, nseg, endpoint=False) + twist
    ring = (A[:, None, :] * np.cos(th)[None, :, None] + B[:, None, :] * (np.sin(th) * squash)[None, :, None])
    G = P[:, None, :] + ring * r[:, None, None]
    off = md.add_grid(G, closed_u=closed, closed_v=True, mat=mat, uv_scale=uv_scale, flip=True)
    if cap and not closed:
        md.add_fan(G[0], P[0], mat=mat, flip=True)
        md.add_fan(G[-1], P[-1], mat=mat, flip=False)
    return off


def revolve(md, prof, nseg=48, mat=0, axis_mod=None, uv_scale=1.0, cap_top=False, cap_bottom=False, flip=False):
    """Lathe a profile [(r, z), ...] about +Z.  axis_mod(theta[nseg], r, z) -> (r', z') lets the caller
    break the symmetry (ovals, saddles, pleats).  Returns the grid [nprof, nseg, 3]."""
    prof = np.asarray(prof, dtype=np.float64)
    th = np.linspace(0, TAU, nseg, endpoint=False)
    R = np.repeat(prof[:, 0:1], nseg, 1)
    Z = np.repeat(prof[:, 1:2], nseg, 1)
    T = np.repeat(th[None, :], len(prof), 0)
    if axis_mod is not None:
        R, Z = axis_mod(T, R, Z)
    G = np.stack([R * np.cos(T), R * np.sin(T), Z], -1)
    md.add_grid(G, closed_v=True, mat=mat, uv_scale=uv_scale, flip=not flip)
    if cap_top:
        md.add_fan(G[-1], mat=mat, flip=flip)
    if cap_bottom:
        md.add_fan(G[0], mat=mat, flip=not flip)
    return G


def ellipsoid(md, c, r, nu=24, nv=14, mat=0, R=None, uv_scale=1.0, deform=None):
    """UV ellipsoid, poles on local Z.  deform(P_local_unit) -> P_local (applied before scaling)."""
    th = np.linspace(0, TAU, nu, endpoint=False)
    ph = np.linspace(-math.pi / 2, math.pi / 2, nv + 2)[1:-1]
    D = np.stack([np.cos(ph)[:, None] * np.cos(th)[None], np.cos(ph)[:, None] * np.sin(th)[None],
                  np.repeat(np.sin(ph)[:, None], nu, 1)], -1)
    poles = np.array([[0, 0, -1.0], [0, 0, 1.0]])
    if deform is not None:
        D = deform(D)
        poles = deform(poles)
    r = np.asarray(r, dtype=np.float64)
    G = D * r
    pl = poles * r
    if R is not None:
        G = G @ np.asarray(R).T
        pl = pl @ np.asarray(R).T
    c = np.asarray(c, dtype=np.float64)
    G = G + c
    pl = pl + c
    md.add_grid(G, closed_v=True, mat=mat, flip=True, uv_scale=uv_scale)
    md.add_fan(G[0], pl[0], mat=mat, flip=True)
    md.add_fan(G[-1], pl[1], mat=mat, flip=False)
    return G


def box(md, c, size, R=None, mat=0, bevel=0.0, smooth=False):
    """Axis box (optionally rotated by R).  With bevel>0 the edges are chamfered (26 faces)."""
    c = np.asarray(c, dtype=np.float64)
    h = np.broadcast_to(np.asarray(size, dtype=np.float64), (3,)) * 0.5
    if bevel <= 0:
        V = np.array([[x, y, z] for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)], dtype=np.float64) * h
        F = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
        uv = np.array([[0, 0]] * 8, dtype=np.float64)
    else:
        b = min(bevel, float(h.min()) * 0.9)
        V = []
        idx = {}
        for sx in (-1, 1):
            for sy in (-1, 1):
                for sz in (-1, 1):
                    for k in range(3):           # corner vertex belonging to face normal k
                        p = [sx * (h[0] - b), sy * (h[1] - b), sz * (h[2] - b)]
                        p[k] = (sx, sy, sz)[k] * h[k]
                        idx[(sx, sy, sz, k)] = len(V)
                        V.append(p)
        V = np.array(V)
        F = []
        ax = [(1, 2), (2, 0), (0, 1)]
        for k in range(3):
            a, b2 = ax[k]
            for s in (-1, 1):                    # main faces
                q = []
                for (sa, sb) in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    key = [0, 0, 0]
                    key[k] = s
                    key[a] = sa
                    key[b2] = sb
                    q.append(idx[(key[0], key[1], key[2], k)])
                F.append(q if s > 0 else q[::-1])
        for k in range(3):                       # edge chamfers (edges parallel to axis k)
            a, b2 = ax[k]
            for sa in (-1, 1):
                for sb in (-1, 1):
                    q = []
                    for (sk, fk) in ((-1, a), (1, a), (1, b2), (-1, b2)):
                        key = [0, 0, 0]
                        key[k] = sk
                        key[a] = sa
                        key[b2] = sb
                        q.append(idx[(key[0], key[1], key[2], fk)])
                    F.append(q[::-1] if sa * sb > 0 else q)
        for sx in (-1, 1):                       # corner triangles
            for sy in (-1, 1):
                for sz in (-1, 1):
                    q = [idx[(sx, sy, sz, 0)], idx[(sx, sy, sz, 1)], idx[(sx, sy, sz, 2)]]
                    F.append(q if sx * sy * sz > 0 else q[::-1])
        uv = np.zeros((len(V), 2))
    if R is not None:
        V = V @ np.asarray(R).T
    return md.add(V + c, F, mat=mat, uv=uv, smooth=smooth)


def offset_outline(pts, d):
    """Inset (d>0) a closed 2D outline (counter-clockwise) by distance d using vertex normals."""
    P = np.asarray(pts, dtype=np.float64)
    e1 = unit(P - np.roll(P, 1, 0))
    e2 = unit(np.roll(P, -1, 0) - P)
    n1 = np.stack([-e1[:, 1], e1[:, 0]], 1)
    n2 = np.stack([-e2[:, 1], e2[:, 0]], 1)
    n = n1 + n2
    ln = np.linalg.norm(n, axis=1, keepdims=True)
    n = n / np.maximum(ln, 1e-9)
    k = 1.0 / np.maximum((n * n1).sum(1, keepdims=True), 0.35)
    return P + n * d * k


def triangulate(outline):
    """Triangulate a simple 2D polygon (returns list of index triples)."""
    from mathutils.geometry import tessellate_polygon
    from mathutils import Vector
    return [tuple(t) for t in tessellate_polygon([[Vector((float(x), float(y), 0.0)) for x, y in outline]])]


def plate(md, outline, thick, bevel=0.0, mat=0, mat_side=None, frame=None, lift=None, uv_scale=1.0):
    """Extrude a closed CCW 2D outline (n,2) into a plate of given thickness with chamfered rims.
    frame(xy[n,2], h[n]) -> xyz maps plate coordinates (h = height above the base) to space; default
    is the XY plane with Z up.  The top face is triangulated (ear clipping), so concave outlines work."""
    O = np.asarray(outline, dtype=np.float64)
    n = len(O)
    if frame is None:
        frame = lambda xy, h: np.column_stack([xy, h])
    b = min(bevel, thick * 0.49)
    rings = []
    if b > 0:
        In = offset_outline(O, b)
        rings = [(In, 0.0), (O, b), (O, thick - b), (In, thick)]
    else:
        rings = [(O, 0.0), (O, thick)]
    G = np.stack([frame(xy, np.full(n, h)) for xy, h in rings], 0)       # [k, n, 3]
    ms = mat if mat_side is None else mat_side
    md.add_grid(G, closed_v=True, mat=ms, flip=True, uv_scale=uv_scale)
    tris = triangulate(rings[-1][0])
    top = G[-1]
    uv = rings[-1][0] * uv_scale
    md.add(top, [t for t in tris], mat=mat, uv=uv)
    bot = G[0]
    md.add(bot, [t[::-1] for t in tris], mat=ms, uv=rings[0][0] * uv_scale)
    return G


def superellipse(n, a, b, p=2.5, start=0.0):
    th = np.linspace(0, TAU, n, endpoint=False) + start
    c, s = np.cos(th), np.sin(th)
    return np.stack([a * np.sign(c) * np.abs(c) ** (2.0 / p), b * np.sign(s) * np.abs(s) ** (2.0 / p)], 1)


# ----------------------------------------------------------------------------- the body surface
class Surf:
    """The gim body as a radial function R(direction) around the body centre.

    table[el, az] holds the limit-surface radius; lookups are bilinear and fully vectorised.
    The body is star-shaped about its centre (it is a gently sculpted ellipsoid), so the radial
    representation is exact up to the table resolution (< 0.2 mm at film scale)."""

    def __init__(self, table):
        self.t = np.asarray(table, dtype=np.float64)        # [NE, NA]
        self.ne, self.na = self.t.shape
        self.rmax = float(self.t.max())

    # -- radius lookup
    def radius(self, D):
        D = np.asarray(D, dtype=np.float64)
        az = np.arctan2(D[..., 1], D[..., 0])
        el = np.arcsin(np.clip(D[..., 2], -1.0, 1.0))
        fa = (az + math.pi) / TAU * self.na
        fe = (el + math.pi / 2) / math.pi * (self.ne - 1)
        ia = np.floor(fa).astype(int)
        ie = np.clip(np.floor(fe).astype(int), 0, self.ne - 2)
        ta = fa - ia
        te = fe - ie
        ia0 = ia % self.na
        ia1 = (ia + 1) % self.na
        t = self.t
        return ((t[ie, ia0] * (1 - ta) + t[ie, ia1] * ta) * (1 - te)
                + (t[ie + 1, ia0] * (1 - ta) + t[ie + 1, ia1] * ta) * te)

    def F(self, P):
        """Signed 'radial distance' to the surface: <0 inside, >0 outside."""
        r = np.linalg.norm(P, axis=-1)
        return r - self.radius(P / np.maximum(r, 1e-9)[..., None])

    def proj(self, P):
        """Radial projection of points onto the surface."""
        D = unit(np.asarray(P, dtype=np.float64))
        return D * self.radius(D)[..., None]

    def normal(self, P, eps=2e-3):
        """Outward surface normal at (the radial projection of) P."""
        S = self.proj(P)
        g = np.empty_like(S)
        for k in range(3):
            d = np.zeros(3)
            d[k] = eps
            g[..., k] = self.F(S + d) - self.F(S - d)
        return unit(g)

    def wrap(self, P, h=0.0):
        """Project P onto the body and lift it h along the surface normal.  h scalar or array."""
        S = self.proj(P)
        h = np.asarray(h, dtype=np.float64)
        if h.ndim == 0 and float(h) == 0.0:
            return S
        return S + self.normal(S) * (h[..., None] if h.ndim else h)

    def at(self, az, el):
        """Surface point for azimuth (0 = front, +pi/2 = left) and elevation angles (radians)."""
        az = np.asarray(az, dtype=np.float64)
        el = np.asarray(el, dtype=np.float64)
        D = np.stack([np.cos(el) * np.cos(az), np.cos(el) * np.sin(az), np.sin(el) + 0 * az], -1)
        return D * self.radius(D)[..., None]

    def raycast(self, O, D, tmax=2.0, steps=48):
        """First hit of rays O + t*D (O outside the body).  Vectorised march + bisection.
        Returns (hit points, hit mask)."""
        O = np.asarray(O, dtype=np.float64)
        D = np.broadcast_to(np.asarray(D, dtype=np.float64), O.shape)
        ts = np.linspace(0, tmax, steps)
        lo = np.zeros(O.shape[:-1])
        hi = np.full(O.shape[:-1], tmax)
        found = np.zeros(O.shape[:-1], dtype=bool)
        prev = self.F(O)
        for k in range(1, steps):
            f = self.F(O + D * ts[k])
            hit = (~found) & (f <= 0) & (prev > 0)
            lo = np.where(hit, ts[k - 1], lo)
            hi = np.where(hit, ts[k], hi)
            found |= hit
            prev = f
        for _ in range(18):
            mid = 0.5 * (lo + hi)
            f = self.F(O + D * mid[..., None])
            ins = f <= 0
            hi = np.where(ins, mid, hi)
            lo = np.where(ins, lo, mid)
        return O + D * (0.5 * (lo + hi))[..., None], found

    def front(self, y, z):
        """Surface point hit by a ray travelling along -X at (y, z): how the director's eyes are projected."""
        y = np.asarray(y, dtype=np.float64)
        z = np.asarray(z, dtype=np.float64)
        O = np.stack([np.full(y.shape, 1.5), y, z], -1)
        return self.raycast(O, np.array([-1.0, 0, 0]), tmax=1.5)[0]

    def drop(self, x, y, zdir=1.0):
        """Top (zdir=+1) or bottom (-1) surface point above/below (x, y)."""
        x = np.asarray(x, dtype=np.float64)
        y = np.asarray(y, dtype=np.float64)
        O = np.stack([x, y, np.full(x.shape, 1.5 * zdir)], -1)
        return self.raycast(O, np.array([0, 0, -zdir]), tmax=1.5)[0]

    def plane_ring(self, n, z0=0.0, pitch=0.0, roll=0.0, az0=0.0, az1=None):
        """Intersection of the body with a plane through (0,0,z0).
        pitch > 0 lowers the front (+X) side, roll > 0 lowers the left (+Y) side (radians).
        Returns points [n,3] ordered by azimuth (closed ring unless az1 is given)."""
        if az1 is None:
            az = az0 + np.linspace(0, TAU, n, endpoint=False)
        else:
            az = np.linspace(az0, az1, n)
        nrm = np.array([math.sin(pitch) * math.cos(roll), math.sin(roll), math.cos(pitch) * math.cos(roll)])
        # in-plane basis
        ex = unit(np.cross(np.array([0, 1.0, 0]), nrm))        # roughly +X
        ey = np.cross(nrm, ex)                                   # roughly +Y
        Dd = np.cos(az)[:, None] * ex + np.sin(az)[:, None] * ey
        O = np.array([0, 0, z0]) + Dd * 2.0
        P, _ = self.raycast(O, -Dd, tmax=2.0, steps=64)
        return P

    def frames(self, C, closed=True):
        """Tangent / surface normal / binormal (T x N... pointing 'up the surface') along a curve on the body."""
        C = np.asarray(C, dtype=np.float64)
        if closed:
            T = unit(np.roll(C, -1, 0) - np.roll(C, 1, 0))
        else:
            T = unit(np.gradient(C, axis=0))
        N = self.normal(C)
        B = unit(np.cross(N, T))
        return T, N, B

    def band(self, C, w, h, closed=True):
        """Surface-hugging strip around the centreline C[n,3].
        w: across offsets [nv] or [n,nv] (world units, + is 'up the surface' = N x T),
        h: heights above the body [nv] or [n,nv].  Returns grid [n, nv, 3]."""
        T, N, B = self.frames(C, closed)
        n = len(C)
        w = np.broadcast_to(np.asarray(w, dtype=np.float64), (n, np.shape(w)[-1]))
        h = np.broadcast_to(np.asarray(h, dtype=np.float64), w.shape)
        P = C[:, None, :] + B[:, None, :] * w[..., None]
        return self.wrap(P, h)


def surf_from_bvh(bvh, na=256, ne=129):
    """Sample the body BVH (body space, centre at the origin) into a radial table."""
    from mathutils import Vector
    tab = np.zeros((ne, na))
    o = Vector((0, 0, 0))
    for ie in range(ne):
        el = -math.pi / 2 + math.pi * ie / (ne - 1)
        ce, se = math.cos(el), math.sin(el)
        if ie in (0, ne - 1):
            hit = bvh.ray_cast(o, Vector((0, 0, se)))
            tab[ie, :] = hit[3]
            continue
        for ia in range(na):
            az = -math.pi + TAU * ia / na
            hit = bvh.ray_cast(o, Vector((ce * math.cos(az), ce * math.sin(az), se)))
            tab[ie, ia] = hit[3]
    return Surf(tab)
