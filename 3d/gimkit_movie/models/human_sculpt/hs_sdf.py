"""hs_sdf - a small numpy implicit-surface sculpting kit (no Blender needed).

A Field is a signed-distance volume sampled on a regular grid (negative = inside).
You sculpt by adding / carving / intersecting primitives with smooth blends, by
displacing the surface (folds, creases) and by offsetting it (cloth over body).
Field.mesh() extracts a quad mesh with naive Surface Nets, fully vectorised.

Every primitive carries a bounding box, so it is only evaluated on the part of
the grid it can influence: a head with ~80 primitives sculpts in about a second.
"""
import numpy as np

F = np.float32
BIG = F(1.0)


def _f(v):
    return np.asarray(v, dtype=np.float64)


def smin(a, b, k):
    """Polynomial smooth minimum (k = blend width in metres)."""
    if k <= 0:
        return np.minimum(a, b)
    h = np.maximum(k - np.abs(a - b), 0.0) / k
    return np.minimum(a, b) - h * h * (k * 0.25)


def smax(a, b, k):
    if k <= 0:
        return np.maximum(a, b)
    h = np.maximum(k - np.abs(a - b), 0.0) / k
    return np.maximum(a, b) + h * h * (k * 0.25)


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def rot_xyz(rx=0.0, ry=0.0, rz=0.0):
    """Rotation matrix (degrees), applied X then Y then Z; columns are the local axes in world space."""
    rx, ry, rz = np.radians([rx, ry, rz])
    cx, sx, cy, sy, cz, sz = np.cos(rx), np.sin(rx), np.cos(ry), np.sin(ry), np.cos(rz), np.sin(rz)
    Rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    Ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    Rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    return Rz @ Ry @ Rx


def frame_from(z_axis, x_hint=(1, 0, 0)):
    """Rotation matrix whose local Z is z_axis and local X is as close to x_hint as possible."""
    z = _f(z_axis); z = z / np.linalg.norm(z)
    x = _f(x_hint); x = x - z * np.dot(x, z)
    if np.linalg.norm(x) < 1e-6:
        x = np.array([0.0, 1.0, 0.0]); x = x - z * np.dot(x, z)
    x /= np.linalg.norm(x)
    y = np.cross(z, x)
    return np.stack([x, y, z], 1)


# ----------------------------------------------------------------------------- primitives
class Prim:
    """Base primitive: dist(X, Y, Z) -> distance array, lo/hi = bounding box (None = unbounded)."""
    lo = hi = None

    def _local(self, X, Y, Z):
        c, R = self.c, self.R
        dx, dy, dz = X - F(c[0]), Y - F(c[1]), Z - F(c[2])
        if R is None:
            return dx, dy, dz
        R = R.astype(F)
        return (dx * R[0, 0] + dy * R[1, 0] + dz * R[2, 0],
                dx * R[0, 1] + dy * R[1, 1] + dz * R[2, 1],
                dx * R[0, 2] + dy * R[1, 2] + dz * R[2, 2])

    def _obb(self, half):
        c = _f(self.c); half = _f(half)
        if self.R is None:
            e = half
        else:
            e = np.abs(self.R) @ half
        self.lo, self.hi = c - e, c + e


class Sphere(Prim):
    def __init__(self, c, r):
        self.c, self.r, self.R = _f(c), float(r), None
        self._obb((r, r, r))

    def dist(self, X, Y, Z):
        dx, dy, dz = self._local(X, Y, Z)
        return np.sqrt(dx * dx + dy * dy + dz * dz) - F(self.r)


class Ellipsoid(Prim):
    """Ellipsoid with radii r (3) and optional rotation rot=(rx, ry, rz) degrees or a 3x3 matrix."""
    def __init__(self, c, r, rot=None):
        self.c, self.r = _f(c), _f(r)
        self.R = None if rot is None else (rot_xyz(*rot) if np.ndim(rot) == 1 else _f(rot))
        self._obb(self.r)

    def dist(self, X, Y, Z):
        qx, qy, qz = self._local(X, Y, Z)
        rx, ry, rz = (F(v) for v in self.r)
        ax, ay, az = qx / rx, qy / ry, qz / rz
        k0 = np.sqrt(ax * ax + ay * ay + az * az)
        bx, by, bz = ax / rx, ay / ry, az / rz
        k1 = np.sqrt(bx * bx + by * by + bz * bz)
        # exact at the surface, well behaved inside (falls back to a scaled value near the centre)
        return np.where(k1 > 1e-6, k0 * (k0 - 1.0) / np.maximum(k1, 1e-6), -F(min(self.r)))


class Capsule(Prim):
    """Round cone from a (radius ra) to b (radius rb)."""
    def __init__(self, a, b, ra, rb=None):
        self.a, self.b, self.ra, self.rb = _f(a), _f(b), float(ra), float(ra if rb is None else rb)
        m = max(self.ra, self.rb)
        self.lo = np.minimum(self.a, self.b) - m; self.hi = np.maximum(self.a, self.b) + m

    def dist(self, X, Y, Z):
        a, b = self.a, self.b
        ba = b - a; L2 = float(np.dot(ba, ba)) or 1e-12
        px, py, pz = X - F(a[0]), Y - F(a[1]), Z - F(a[2])
        t = np.clip((px * F(ba[0]) + py * F(ba[1]) + pz * F(ba[2])) / F(L2), 0.0, 1.0)
        dx, dy, dz = px - t * F(ba[0]), py - t * F(ba[1]), pz - t * F(ba[2])
        return np.sqrt(dx * dx + dy * dy + dz * dz) - (F(self.ra) + t * F(self.rb - self.ra))


class Box(Prim):
    """Rounded box: half extents, corner radius r, optional rotation."""
    def __init__(self, c, half, r=0.0, rot=None):
        self.c, self.half, self.r = _f(c), _f(half), float(r)
        self.R = None if rot is None else (rot_xyz(*rot) if np.ndim(rot) == 1 else _f(rot))
        self._obb(self.half)

    def dist(self, X, Y, Z):
        qx, qy, qz = self._local(X, Y, Z)
        r = F(self.r)
        qx = np.abs(qx) - F(self.half[0]) + r; qy = np.abs(qy) - F(self.half[1]) + r; qz = np.abs(qz) - F(self.half[2]) + r
        out = np.sqrt(np.maximum(qx, 0) ** 2 + np.maximum(qy, 0) ** 2 + np.maximum(qz, 0) ** 2)
        return out + np.minimum(np.maximum(qx, np.maximum(qy, qz)), 0.0) - r


class Torus(Prim):
    """Torus in the local XY plane: major radius R0, tube radius r; optional elliptical major (R0x, R0y)."""
    def __init__(self, c, R0, r, rot=None, squash=1.0):
        self.c, self.R0, self.r, self.squash = _f(c), float(R0), float(r), float(squash)
        self.R = None if rot is None else (rot_xyz(*rot) if np.ndim(rot) == 1 else _f(rot))
        e = self.R0 * max(1.0, self.squash) + self.r
        self._obb((e, e, self.r))

    def dist(self, X, Y, Z):
        qx, qy, qz = self._local(X, Y, Z)
        qy = qy / F(self.squash)
        q = np.sqrt(qx * qx + qy * qy) - F(self.R0)
        return np.sqrt(q * q + qz * qz) - F(self.r)


class Plane(Prim):
    """Half-space: inside where dot(p - c, n) < 0."""
    def __init__(self, c, n):
        self.c = _f(c); n = _f(n); self.n = n / np.linalg.norm(n)

    def dist(self, X, Y, Z):
        c, n = self.c, self.n
        return (X - F(c[0])) * F(n[0]) + (Y - F(c[1])) * F(n[1]) + (Z - F(c[2])) * F(n[2])


class Cyl(Prim):
    """Capped cylinder / cone frustum along a->b with radii ra, rb and edge rounding r."""
    def __init__(self, a, b, ra, rb=None, r=0.0):
        self.a, self.b, self.ra, self.rb, self.r = _f(a), _f(b), float(ra), float(ra if rb is None else rb), float(r)
        m = max(self.ra, self.rb)
        self.lo = np.minimum(self.a, self.b) - m; self.hi = np.maximum(self.a, self.b) + m

    def dist(self, X, Y, Z):
        a, b = self.a, self.b
        ba = b - a; L = float(np.linalg.norm(ba)); u = ba / L
        px, py, pz = X - F(a[0]), Y - F(a[1]), Z - F(a[2])
        h = px * F(u[0]) + py * F(u[1]) + pz * F(u[2])
        dx, dy, dz = px - h * F(u[0]), py - h * F(u[1]), pz - h * F(u[2])
        rad = np.sqrt(dx * dx + dy * dy + dz * dz)
        t = np.clip(h / F(L), 0.0, 1.0)
        r = F(self.r)
        d_r = rad - (F(self.ra) + t * F(self.rb - self.ra)) + r
        d_h = np.abs(h - F(L * 0.5)) - F(L * 0.5) + r
        return np.sqrt(np.maximum(d_r, 0) ** 2 + np.maximum(d_h, 0) ** 2) + np.minimum(np.maximum(d_r, d_h), 0.0) - r


class Loft(Prim):
    """A lofted solid: super-elliptic cross-sections stacked along a world axis.

    stations: list of dicts/tuples (t, cu, cv, ru_pos, ru_neg, rv, n)
       t        position along `axis`
       cu, cv   section centre in the two other axes (u, v)
       ru_pos   radius toward +u, ru_neg toward -u, rv radius along +-v
       n        super-ellipse exponent (2 = ellipse, 4 = rounded box)
    axis 'z': (u, v) = (x, y);  axis 'y': (u, v) = (x, z);  axis 'x': (u, v) = (y, z)
    The stations are interpolated with a smooth (monotone-ish Catmull-Rom) curve.
    cap: rounding radius of the two end caps.
    """
    AX = {"z": (2, 0, 1), "y": (1, 0, 2), "x": (0, 1, 2)}

    def __init__(self, axis, stations, cap=0.01, samples=96):
        st = np.array(stations, dtype=np.float64)
        st = st[np.argsort(st[:, 0])]
        self.axis, self.cap = axis, float(cap)
        t = np.linspace(st[0, 0], st[-1, 0], samples)
        self.t = t
        self.tab = np.stack([_cr_interp(st[:, 0], st[:, i], t) for i in range(1, 7)], 1)
        a, u, v = self.AX[axis]
        lo = np.zeros(3); hi = np.zeros(3)
        lo[a], hi[a] = st[0, 0], st[-1, 0]
        lo[u] = (self.tab[:, 0] - self.tab[:, 3]).min(); hi[u] = (self.tab[:, 0] + self.tab[:, 2]).max()
        lo[v] = (self.tab[:, 1] - self.tab[:, 4]).min(); hi[v] = (self.tab[:, 1] + self.tab[:, 4]).max()
        self.lo, self.hi = lo, hi

    def dist(self, X, Y, Z):
        P = (X, Y, Z)
        a, u, v = self.AX[self.axis]
        T, U, V = P[a], P[u], P[v]
        tt = np.clip(T, self.t[0], self.t[-1])
        fi = (tt - F(self.t[0])) / F(self.t[1] - self.t[0])
        i0 = np.clip(fi.astype(np.int32), 0, len(self.t) - 2)
        w = (fi - i0).astype(F)
        tab = self.tab.astype(F)

        def col(j):
            c = tab[:, j]
            return c[i0] * (1 - w) + c[i0 + 1] * w
        du = U - col(0); dv = V - col(1)
        ru = np.where(du > 0, col(2), col(3)); rv = col(4); n = col(5)
        au = np.abs(du) / ru; av = np.abs(dv) / rv
        g = (au ** n + av ** n) ** (1.0 / n)                      # 1 on the surface
        rho = np.sqrt(du * du + dv * dv)
        d_side = rho * (g - 1.0) / np.maximum(g, 1e-4)
        d_side = np.where(g < 1e-3, -np.minimum(ru, rv), d_side)
        r = F(self.cap)
        half = F(0.5 * (self.t[-1] - self.t[0])); mid = F(0.5 * (self.t[-1] + self.t[0]))
        d_cap = np.abs(T - mid) - half + r
        d_s = d_side + r
        return np.sqrt(np.maximum(d_s, 0) ** 2 + np.maximum(d_cap, 0) ** 2) + np.minimum(np.maximum(d_s, d_cap), 0.0) - r


def _cr_interp(xs, ys, x):
    """Catmull-Rom style C1 interpolation through (xs, ys) with clamped tangents (no overshoot blow-ups)."""
    xs = np.asarray(xs, float); ys = np.asarray(ys, float)
    if len(xs) == 1:
        return np.full_like(x, ys[0], dtype=float)
    d = np.diff(ys) / np.diff(xs)
    m = np.empty_like(ys)
    m[0], m[-1] = d[0], d[-1]
    for i in range(1, len(ys) - 1):
        m[i] = 0.0 if d[i - 1] * d[i] <= 0 else 2.0 * d[i - 1] * d[i] / (d[i - 1] + d[i])   # harmonic mean: monotone
    i = np.clip(np.searchsorted(xs, x) - 1, 0, len(xs) - 2)
    h = xs[i + 1] - xs[i]; t = np.clip((x - xs[i]) / h, 0, 1)
    h00 = 2 * t ** 3 - 3 * t ** 2 + 1; h10 = t ** 3 - 2 * t ** 2 + t; h01 = -2 * t ** 3 + 3 * t ** 2; h11 = t ** 3 - t ** 2
    return h00 * ys[i] + h10 * h * m[i] + h01 * ys[i + 1] + h11 * h * m[i + 1]


def curve(xs, ys):
    """Return a callable smooth 1D curve through the points (uses the same interpolation as Loft)."""
    xs = np.asarray(xs, float); ys = np.asarray(ys, float)
    return lambda x: _cr_interp(xs, ys, np.asarray(x, float))


class Fn(Prim):
    """Arbitrary distance function with an explicit bounding box."""
    def __init__(self, fn, lo=None, hi=None):
        self.fn = fn
        self.lo = None if lo is None else _f(lo); self.hi = None if hi is None else _f(hi)

    def dist(self, X, Y, Z):
        return self.fn(X, Y, Z)


class Mirror(Prim):
    """Evaluate a primitive on |y| (left/right symmetric copy)."""
    def __init__(self, p):
        self.p = p
        if p.lo is not None:
            m = max(abs(p.lo[1]), abs(p.hi[1]))
            self.lo = np.array([p.lo[0], -m, p.lo[2]]); self.hi = np.array([p.hi[0], m, p.hi[2]])

    def dist(self, X, Y, Z):
        return self.p.dist(X, np.abs(Y), Z)


# ----------------------------------------------------------------------------- field
class Field:
    def __init__(self, lo, hi, h, sym=False):
        """lo, hi: bounds (m); h: voxel size; sym=True samples only y >= 0 and mirrors when meshing."""
        lo = _f(lo).copy(); hi = _f(hi).copy()
        self.sym = sym
        if sym:
            lo[1] = 0.0
        self.h = float(h)
        n = np.ceil((hi - lo) / h).astype(int) + 1
        self.lo = lo
        self.ax = [(lo[i] + h * np.arange(n[i])).astype(F) for i in range(3)]
        self.d = np.full(tuple(n), BIG, F)

    def copy(self):
        o = Field.__new__(Field)
        o.sym, o.h, o.lo, o.ax = self.sym, self.h, self.lo, self.ax
        o.d = self.d.copy()
        return o

    # -- evaluation helpers
    def _slab(self, p, pad):
        if p.lo is None:
            return (slice(None),) * 3
        sl = []
        for i in range(3):
            a = int(np.floor((p.lo[i] - pad - self.lo[i]) / self.h)); b = int(np.ceil((p.hi[i] + pad - self.lo[i]) / self.h)) + 1
            a = max(a, 0); b = min(b, len(self.ax[i]))
            if b <= a:
                return None
            sl.append(slice(a, b))
        return tuple(sl)

    def _xyz(self, sl):
        return (self.ax[0][sl[0]][:, None, None], self.ax[1][sl[1]][None, :, None], self.ax[2][sl[2]][None, None, :])

    def grid(self, sl=None):
        return self._xyz(sl or (slice(None),) * 3)

    def _eval(self, p, pad):
        sl = self._slab(p, pad)
        if sl is None:
            return None, None
        d = p.dist(*self._xyz(sl))
        return sl, np.broadcast_to(d, self.d[sl].shape).astype(F, copy=False)

    def add(self, p, k=0.0, pad=0.02):
        sl, d = self._eval(p, pad + k)
        if sl is not None:
            self.d[sl] = smin(self.d[sl], d, k)
        return self

    def sub(self, p, k=0.0, pad=0.004):
        sl, d = self._eval(p, pad + k)
        if sl is not None:
            self.d[sl] = smax(self.d[sl], -d, k)
        return self

    def isect(self, p, k=0.0):
        sl, d = self._eval(p, 1e9)
        self.d[sl] = smax(self.d[sl], d, k)
        return self

    def union_field(self, other, k=0.0):
        self.d = smin(self.d, other.d, k); return self

    def displace(self, fn, lo=None, hi=None):
        """d -= fn(X, Y, Z) inside the box (positive values push the surface outward)."""
        p = Fn(None, lo, hi)
        sl = self._slab(p, 0.0)
        if sl is not None:
            self.d[sl] -= np.broadcast_to(fn(*self._xyz(sl)), self.d[sl].shape).astype(F)
        return self

    def sample(self, pts):
        """Trilinear sample of the field at Nx3 points (mirrored on y when sym)."""
        p = np.asarray(pts, dtype=np.float64).copy()
        if self.sym:
            p[:, 1] = np.abs(p[:, 1])
        idx = []; w = []
        for i in range(3):
            f = (p[:, i] - self.lo[i]) / self.h
            f = np.clip(f, 0, len(self.ax[i]) - 1.001)
            i0 = f.astype(int); idx.append(i0); w.append(f - i0)
        d = self.d; out = 0
        for dx in (0, 1):
            for dy in (0, 1):
                for dz in (0, 1):
                    ww = (w[0] if dx else 1 - w[0]) * (w[1] if dy else 1 - w[1]) * (w[2] if dz else 1 - w[2])
                    out = out + ww * d[idx[0] + dx, idx[1] + dy, idx[2] + dz]
        return out

    def gradient(self, pts, e=None):
        e = e or self.h
        p = np.asarray(pts, dtype=np.float64)
        g = np.zeros_like(p)
        for i in range(3):
            o = np.zeros(3); o[i] = e
            g[:, i] = (self.sample(p + o) - self.sample(p - o)) / (2 * e)
        n = np.linalg.norm(g, axis=1, keepdims=True)
        return g / np.maximum(n, 1e-9)

    def project(self, pts, offset=0.0, iters=4):
        """Move points onto the surface (plus an outward offset)."""
        p = np.asarray(pts, dtype=np.float64).copy()
        for _ in range(iters):
            d = self.sample(p) - offset
            p -= self.gradient(p) * d[:, None]
        return p

    # -- meshing
    def mesh(self):
        D = self.d; ax = list(self.ax)
        if self.sym:
            D = np.concatenate([D[:, :0:-1, :], D], axis=1)
            ax[1] = np.concatenate([-ax[1][:0:-1], ax[1]])
        return surface_nets(D, ax, self.h)


def surface_nets(D, ax, h):
    """Naive Surface Nets. Returns (verts Nx3 float32, quads Mx4 int32), outward-facing."""
    inside = D < 0
    c = inside.view(np.uint8)
    cnt = (c[:-1, :-1, :-1] + c[1:, :-1, :-1] + c[:-1, 1:, :-1] + c[1:, 1:, :-1] +
           c[:-1, :-1, 1:] + c[1:, :-1, 1:] + c[:-1, 1:, 1:] + c[1:, 1:, 1:])
    active = (cnt > 0) & (cnt < 8)
    ai, aj, ak = np.nonzero(active)
    N = len(ai)
    vid = np.full(active.shape, -1, np.int32)
    vid[ai, aj, ak] = np.arange(N, dtype=np.int32)
    corners = [(0, 0, 0), (1, 0, 0), (0, 1, 0), (1, 1, 0), (0, 0, 1), (1, 0, 1), (0, 1, 1), (1, 1, 1)]
    vals = [D[ai + dx, aj + dy, ak + dz] for dx, dy, dz in corners]
    edges = [(0, 1), (2, 3), (4, 5), (6, 7), (0, 2), (1, 3), (4, 6), (5, 7), (0, 4), (1, 5), (2, 6), (3, 7)]
    acc = np.zeros((N, 3), F); n = np.zeros(N, F)
    for a, b in edges:
        va, vb = vals[a], vals[b]
        cr = (va < 0) != (vb < 0)
        t = np.where(cr, va / np.where(cr, va - vb, 1.0), 0.0).astype(F)
        pa = np.array(corners[a], F); pb = np.array(corners[b], F)
        acc += cr[:, None] * (pa[None, :] + t[:, None] * (pb - pa)[None, :])
        n += cr
    loc = acc / np.maximum(n, 1)[:, None]
    verts = np.stack([ax[0][ai] + loc[:, 0] * F(h), ax[1][aj] + loc[:, 1] * F(h), ax[2][ak] + loc[:, 2] * F(h)], 1).astype(F)
    quads = []
    # x edges
    s0 = inside[:-1, 1:-1, 1:-1]; s1 = inside[1:, 1:-1, 1:-1]
    e = np.nonzero(s0 != s1); i, j, k = e
    q = np.stack([vid[i, j, k], vid[i, j + 1, k], vid[i, j + 1, k + 1], vid[i, j, k + 1]], 1)
    fl = ~s0[e]; q[fl] = q[fl][:, ::-1]; quads.append(q)
    # y edges
    s0 = inside[1:-1, :-1, 1:-1]; s1 = inside[1:-1, 1:, 1:-1]
    e = np.nonzero(s0 != s1); i, j, k = e
    q = np.stack([vid[i, j, k], vid[i + 1, j, k], vid[i + 1, j, k + 1], vid[i, j, k + 1]], 1)
    fl = s0[e]; q[fl] = q[fl][:, ::-1]; quads.append(q)
    # z edges
    s0 = inside[1:-1, 1:-1, :-1]; s1 = inside[1:-1, 1:-1, 1:]
    e = np.nonzero(s0 != s1); i, j, k = e
    q = np.stack([vid[i, j, k], vid[i + 1, j, k], vid[i + 1, j + 1, k], vid[i, j + 1, k]], 1)
    fl = ~s0[e]; q[fl] = q[fl][:, ::-1]; quads.append(q)
    quads = np.concatenate(quads, 0).astype(np.int32)
    return verts, quads
