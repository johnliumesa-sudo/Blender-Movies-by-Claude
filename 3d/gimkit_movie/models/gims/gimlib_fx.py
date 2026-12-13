"""Body treatments that cut into the director's gim mesh (used by build_gim spec key "fx").

The director's body is a lat-long sphere (32 x 16 cage, Catmull-Clark subdivided), so at
subdivision level 2 its quads form a clean 128 x 64 lattice.  That lattice is used as a pixel
grid:

  glitch_body   "corrupted" gim: blocky regions of the skin are missing and show a glowing
                cyan / magenta interior, stepped cracks run out of them, some blocks stand proud
                of the surface and loose pixels float around the body.
  fogged_body   "drained" gim: real eye sockets are cut into the body (hole, rounded lip, wall,
                floor) and a cloud of translucent static cubes hangs around it.

Both return (body mesh in pivot space, [accessory parts]) - parts follow the gimlib_acc
part convention, so the floating bits are listed in gim.jiggle like any other accessory.
"""
import math
import numpy as np
import bpy

import gimlib_geo as G
import gimlib_mats as MT
from gimlib_geo import TAU, unit


def mesh_arrays(me):
    """(V [n,3], Q [m,4] quads, vertex normals [n,3]) of an all-quad mesh."""
    V = np.empty(len(me.vertices) * 3, dtype=np.float32)
    me.vertices.foreach_get("co", V)
    V = V.reshape(-1, 3).astype(np.float64)
    Nv = np.empty(len(me.vertices) * 3, dtype=np.float32)
    me.vertices.foreach_get("normal", Nv)
    Nv = Nv.reshape(-1, 3).astype(np.float64)
    Q = np.empty(len(me.polygons) * 4, dtype=np.int32)
    me.polygons.foreach_get("vertices", Q)
    return V, Q.reshape(-1, 4), Nv


def _mesh(name, V, faces, mats_idx, materials, sharp=35.0):
    md = G.MeshData()
    md.add(V, np.asarray(faces, dtype=np.int64), mat=np.asarray(mats_idx, dtype=np.int32))
    return md.to_mesh(name, materials, sharp_angle=sharp)


def recess(V, Q, Nv, cut, depth, floor_mat, raise_=None, height=0.0, wall_mat=0, base_mat=0):
    """Push the faces flagged in `cut` (bool [m]) `depth` under the surface with vertical walls,
    and lift the faces flagged in `raise_` by `height`.  Shared vertices are duplicated so the
    steps are crisp.  floor_mat: int array [m] (material of each cut face).
    Returns (V', F' [k,4], material index [k])."""
    V = np.asarray(V, dtype=np.float64)
    m = len(Q)
    Vs = [V]
    nv = len(V)
    rz = np.zeros(m, dtype=bool) if raise_ is None else raise_
    F = [Q[~cut & ~rz]]
    M = [np.full(len(F[0]), base_mat, dtype=np.int32)]
    for flag, d, mats, keep_under in ((cut, -depth, floor_mat, False), (raise_, height, None, True)):
        if flag is None or not flag.any():
            continue
        fs = Q[flag]
        used = np.unique(fs)
        remap = -np.ones(len(V), dtype=np.int64)
        remap[used] = nv + np.arange(len(used))
        dd = d if np.ndim(d) == 0 else None
        Vs.append(V[used] + Nv[used] * (dd if dd is not None else 0.0))
        nv += len(used)
        F.append(remap[fs])
        M.append(np.asarray(mats)[flag] if mats is not None else np.full(len(fs), base_mat, dtype=np.int32))
        # walls along every edge between a flagged and an unflagged face
        edge = {}
        for fi in np.nonzero(flag)[0]:
            q = Q[fi]
            for k in range(4):
                a, b = int(q[k]), int(q[(k + 1) % 4])
                key = (a, b) if a < b else (b, a)
                if key in edge:
                    del edge[key]                    # interior edge of the region
                else:
                    edge[key] = (a, b)
        W = []
        for (a, b) in edge.values():
            W.append((a, b, remap[b], remap[a]))
        if W:
            F.append(np.array(W, dtype=np.int64))
            M.append(np.full(len(W), wall_mat, dtype=np.int32))
    return np.vstack(Vs), np.vstack(F), np.concatenate(M)


# ----------------------------------------------------------------------------- pixel masks
def _grow(rs, seed_cells, n, shape, allowed=None):
    """Blocky blob: random 4-connected growth from seed cells on a grid (deterministic)."""
    S = set(seed_cells)
    frontier = list(S)
    tries = 0
    while len(S) < n and tries < n * 40:
        tries += 1
        i, j = frontier[rs.randint(len(frontier))]
        di, dj = ((1, 0), (-1, 0), (0, 1), (0, -1))[rs.randint(4)]
        c = ((i + di) % shape[0], j + dj)
        if 0 <= c[1] < shape[1] and c not in S and (allowed is None or allowed(c)):
            S.add(c)
            frontier.append(c)
    return S


def _crack(rs, start, length, shape, d0):
    """Stepped crack: a walk that keeps its heading and jogs sideways now and then."""
    i, j = start
    di, dj = d0
    out = []
    for k in range(length):
        out.append((i % shape[0], j))
        if rs.rand() < 0.30:
            sdi, sdj = (dj, di) if rs.rand() < 0.5 else (-dj, -di)
            i, j = i + sdi, j + sdj
            out.append((i % shape[0], j))
        i, j = i + di, j + dj
        if not (2 <= j < shape[1] - 2):
            break
    return out


def body_grid(V, Q, centre_z, zsemi):
    """Lattice indices (column 0..127 by azimuth, row 0..63 by latitude) of every body quad."""
    C = V[Q].mean(1)
    az = np.arctan2(C[:, 1], C[:, 0])
    lat = np.arcsin(np.clip((C[:, 2] - centre_z) / zsemi, -1, 1))
    na = int(round(math.sqrt(len(Q) * 2)))
    ne = na // 2
    col = np.floor((az + math.pi) / TAU * na).astype(int) % na
    row = np.clip(np.floor((lat + math.pi / 2) / math.pi * ne).astype(int), 0, ne - 1)
    return col, row, na, ne


def glitch_body(ctx, body_me, cfg):
    """Corrupted body.  cfg: seed, depth, zones [(az, el, cells), ...], cyan, magenta, strength."""
    t = ctx.t
    rs = G.rng(cfg.get("seed", 11))
    V, Q, Nv = mesh_arrays(body_me)
    col, row, na, ne = body_grid(V, Q, t.bz, float(t.semi[2]))
    px = 2                                              # one "pixel" = 2 x 2 quads
    shape = (na // px, ne // px)
    zones = cfg.get("zones", [(-1.0, 0.46, 42), (1.0, 0.50, 24), (-1.2, -0.38, 34), (1.2, -0.40, 18),
                              (2.6, 0.2, 20), (-2.5, -0.1, 16), (0.42, -0.62, 7), (-0.45, 0.80, 8)])
    cyan = np.zeros(shape, dtype=bool)
    mag = np.zeros(shape, dtype=bool)
    fine_crack = np.zeros((na, ne), dtype=bool)
    raised = np.zeros(shape, dtype=bool)
    ey = ctx.eye_dy / max(float(t.semi[1]), 1e-6)

    def cell(az, el):
        return (int((az + math.pi) / TAU * shape[0]) % shape[0],
                int(np.clip((el + math.pi / 2) / math.pi * shape[1], 2, shape[1] - 3)))

    def allowed(c):                                      # keep the face (eyes) clean
        a = -math.pi + (c[0] + 0.5) / shape[0] * TAU
        e = -math.pi / 2 + (c[1] + 0.5) / shape[1] * math.pi
        return not (abs(a) < 0.62 and abs(e) < 0.42) and 3 <= c[1] < shape[1] - 3

    bits = []
    for zi, (az, el, n) in enumerate(zones):
        c0 = cell(az, el)
        blob = _grow(rs, [c0], n, shape, allowed)
        # colour split: a second, smaller blob inside takes the other colour
        sub = _grow(rs, [list(blob)[rs.randint(len(blob))]], max(2, n // 3), shape, lambda c: c in blob)
        first_cyan = (zi % 2 == 0)
        for c in blob:
            (cyan if (c in sub) != first_cyan else mag)[c] = True
        # raised blocks hugging the damage
        ring = set()
        for (i, j) in blob:
            for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                c = ((i + di) % shape[0], j + dj)
                if c not in blob and allowed(c):
                    ring.add(c)
        ring = sorted(ring)
        for k in rs.choice(len(ring), size=min(len(ring), 2 + n // 9), replace=False):
            raised[ring[k]] = True
        # cracks running out of the zone (on the fine lattice: half a pixel wide)
        for k in range(2 + n // 12):
            i, j = list(blob)[rs.randint(len(blob))]
            d0 = ((1, 0), (-1, 0), (0, 1), (0, -1))[rs.randint(4)]
            for (a, b) in _crack(rs, (i * px, j * px), 5 + rs.randint(9), (na, ne), d0):
                fine_crack[a, b] = True
        bits.append((az, el, n))
    raised &= ~(cyan | mag)
    cc, rr = col // px, row // px
    f_cyan, f_mag, f_raise = cyan[cc, rr], mag[cc, rr], raised[cc, rr]
    f_crack = fine_crack[col, row] & ~f_cyan & ~f_mag
    # keep cracks off the eyes
    Cc = V[Q].mean(1)
    face = (Cc[:, 0] > 0) & (np.abs(Cc[:, 1]) < ctx.eye_dy + 0.11) & (np.abs(Cc[:, 2] - t.bz - ctx.eye_z) < 0.15)
    f_crack &= ~face
    f_raise &= ~f_crack
    cut = f_cyan | f_mag | f_crack
    fm = np.where(f_cyan, 1, 2)
    fm = np.where(f_crack, np.where((col + row) % 7 < 4, 1, 2), fm)
    V2, F2, M2 = recess(V, Q, Nv, cut, cfg.get("depth", 0.020), fm, raise_=f_raise, height=cfg.get("raise", 0.016),
                        wall_mat=3)
    st = cfg.get("strength", 3.2)
    cy, mg = cfg.get("cyan", "#35e6f2"), cfg.get("magenta", "#f04ad8")
    mats = [None, MT.glow(cy, st), MT.glow(mg, st), MT.matte("#0a0a0c", rough=0.7)]
    me = _mesh("gim_body_glitch", V2, F2, M2, mats)
    # ---- loose pixels floating round the damage (one jiggle part)
    md = G.MeshData()
    surf = ctx.surf
    for (az, el, n) in bits:
        for k in range(3 + n // 5):
            a = az + rs.normal(0, 0.24)
            e = float(np.clip(el + rs.normal(0, 0.22), -1.2, 1.2))
            S = surf.at(np.array(a), np.array(e))
            Nn = surf.normal(S[None])[0]
            Tn = unit(np.cross(np.array([0, 0, 1.0]), Nn))
            Bn = np.cross(Nn, Tn)
            out = 0.012 + abs(rs.normal(0, 0.05)) + (0.03 if k % 3 == 0 else 0.0)
            s = (0.020 + 0.032 * rs.rand()) * np.array([1.0, 1.0 + (rs.rand() < 0.3) * 1.2, 0.55 + 0.45 * rs.rand()])
            Rm = np.stack([Tn, Bn, Nn], 1)
            G.box(md, S + Nn * (out + s[2] * 0.5), s, R=Rm, mat=int(rs.choice([0, 0, 1, 1, 2, 2, 2])), bevel=0.0015)
    bm = [MT.skin(ctx.body_col, **dict(ctx.spec.get("skin", {}))), MT.glow(cy, st * 1.1), MT.glow(mg, st * 1.1)]
    part = {"name": "glitch_bits", "md": md, "mats": bm, "pivot": (0.0, 0.0, 0.0), "parent": None,
            "jiggle": {"length": 0.45, "amount": 0.35, "dir": (0, 0, 1)}, "sharp": 30.0, "shape_keys": None}
    return me, [part]


def glitch_foot(ctx, foot_me, hip, side, cfg):
    """A few missing pixels on a foot (the reference shows the corruption reaching the feet)."""
    rs = G.rng(cfg.get("seed", 11) + (7 if side > 0 else 19))
    V, Q, Nv = mesh_arrays(foot_me)
    C = V[Q].mean(1)
    az = np.arctan2(C[:, 1], C[:, 0])
    z = C[:, 2]
    na, zstep = 40, 0.034
    ci = np.floor((az + math.pi) / TAU * na).astype(int) % na
    zi = np.floor((z - z.min()) / zstep).astype(int)
    nz = int(zi.max()) + 1
    shape = (na, nz)
    cy = np.zeros(shape, dtype=bool)
    mg = np.zeros(shape, dtype=bool)
    a0 = (0.9 if side > 0 else -1.0)
    for k, (a, zc, n) in enumerate([(a0, 0.45, 7), (a0 + side * 0.9, 0.25, 4)]):
        c0 = (int((a + math.pi) / TAU * na) % na, int(nz * zc))
        blob = _grow(rs, [c0], n, shape, lambda c: 1 <= c[1] < nz - 2)
        for c in blob:
            (cy if (rs.rand() < 0.55) == (k == 0) else mg)[c] = True
    ok = (z - z.min() > 0.03) & (z < z.max() - 0.09)
    f_c, f_m = cy[ci, zi] & ok, mg[ci, zi] & ok
    V2, F2, M2 = recess(V, Q, Nv, f_c | f_m, cfg.get("depth", 0.020) * 0.8, np.where(f_c, 1, 2), wall_mat=3)
    st = cfg.get("strength", 3.2)
    mats = [None, MT.glow(cfg.get("cyan", "#35e6f2"), st), MT.glow(cfg.get("magenta", "#f04ad8"), st),
            MT.matte("#0a0a0c", rough=0.7)]
    return _mesh("gim_foot_glitch", V2, F2, M2, mats)


# ----------------------------------------------------------------------------- fogged
def _outline_radius(outline, ang):
    """Polar radius of the eye outline (centred) in direction ang."""
    a = np.arctan2(outline[:, 1], outline[:, 0])
    r = np.linalg.norm(outline, axis=1)
    o = np.argsort(a)
    a, r = a[o], r[o]
    a = np.concatenate([a - TAU, a, a + TAU])
    r = np.concatenate([r, r, r])
    return np.interp(ang, a, r)


def fogged_body(ctx, body_me, cfg):
    """Drained body: eye sockets cut into the mesh + floating static cubes.
    cfg: socket (scale of the socket relative to the eye, 1.25), depth (0.02), specks, seed."""
    t = ctx.t
    surf = ctx.surf
    V, Q, Nv = mesh_arrays(body_me)
    sc = cfg.get("socket", 1.22) * ctx.spec.get("eyes", {}).get("scale", 1.0)
    depth = cfg.get("depth", 0.020)
    out = t.eye_outline
    keep = np.ones(len(Q), dtype=bool)
    newV, newF, newM = [], [], []
    nv = len(V)
    for sgn in (1.0, -1.0):
        cy_, cz_ = sgn * ctx.eye_dy, ctx.eye_z + t.bz
        dy, dz = V[:, 1] - cy_, V[:, 2] - cz_
        rr = np.hypot(dy, dz) / np.maximum(_outline_radius(out, np.arctan2(dz, dy)) * sc * 1.16, 1e-9)
        vin = (rr < 1.0) & (V[:, 0] > 0)
        fin = vin[Q].any(1)
        keep &= ~fin
        # boundary loop of the hole
        edge = {}
        for q in Q[fin]:
            for k in range(4):
                a, b = int(q[k]), int(q[(k + 1) % 4])
                key = (a, b) if a < b else (b, a)
                if key in edge:
                    del edge[key]
                else:
                    edge[key] = (a, b)
        nxt = {a: b for (a, b) in edge.values()}
        start = next(iter(nxt))
        loop = [start]
        while nxt[loop[-1]] != start:
            loop.append(nxt[loop[-1]])
        loop = np.array(loop)
        ang = np.arctan2(V[loop, 2] - cz_, V[loop, 1] - cy_)
        R0 = _outline_radius(out, ang)
        n = len(loop)
        rings = []
        for s, h in ((sc * 1.03, 0.0), (sc * 0.97, -0.0035), (sc * 0.93, -0.010), (sc * 0.915, depth * -0.8),
                     (sc * 0.86, -depth), (sc * 0.45, -depth - 0.002)):
            y = sgn * ctx.eye_dy + np.cos(ang) * R0 * s
            z = ctx.eye_z + np.sin(ang) * R0 * s
            S = surf.front(y, z)
            P = S + surf.normal(S) * h
            P[:, 2] += t.bz
            rings.append(P)
        base = nv
        newV.append(np.vstack(rings))
        nv += n * len(rings)
        idx = [loop] + [base + k * n + np.arange(n) for k in range(len(rings))]
        for k in range(len(idx) - 1):
            a, b = idx[k], idx[k + 1]
            j2 = (np.arange(n) + 1) % n
            newF.append(np.stack([a, a[j2], b[j2], b], 1))
            newM.append(np.full(n, 0 if k < 3 else 1, dtype=np.int32))
        # floor centre
        S = surf.front(np.array([sgn * ctx.eye_dy]), np.array([ctx.eye_z]))
        c = S + surf.normal(S) * (-depth - 0.003)
        c[:, 2] += t.bz
        newV.append(c)
        last = idx[-1]
        j2 = (np.arange(n) + 1) % n
        newF.append(np.stack([last, last[j2], np.full(n, nv), np.full(n, nv)], 1))
        newM.append(np.full(n, 1, dtype=np.int32))
        nv += 1
    Vall = np.vstack([V] + newV)
    faces = [tuple(q) for q in Q[keep]]
    mats = [0] * len(faces)
    for Fb, Mb in zip(newF, newM):
        for q, m in zip(Fb, Mb):
            faces.append(tuple(q) if q[2] != q[3] else (q[0], q[1], q[2]))
            mats.append(int(m))
    md = G.MeshData()
    md.add(Vall, faces, mat=np.array(mats, dtype=np.int32))
    me = md.to_mesh("gim_body_fogged", [None, MT.matte(cfg.get("socket_color", "#17131f"), rough=0.6)], sharp_angle=None)
    # ---- static specks
    rs = G.rng(cfg.get("seed", 4))
    mdc = G.MeshData()
    for k in range(cfg.get("specks", 15)):
        a = rs.uniform(-math.pi, math.pi)
        e = rs.uniform(-0.45, 1.0)
        if abs(a) < 0.75 and abs(e) < 0.45:
            a += math.copysign(0.9, a)
        S = surf.at(np.array(a), np.array(e))
        Nn = surf.normal(S[None])[0]
        s = 0.020 + 0.040 * rs.rand() ** 1.5
        Rm = G.euler_xyz(rs.uniform(-0.25, 0.25), rs.uniform(-0.25, 0.25), rs.uniform(0, 1.5))
        G.box(mdc, S + Nn * (0.06 + 0.22 * rs.rand() + s), (s, s, s), R=Rm, mat=int(rs.rand() < 0.45), bevel=0.0012)
    col = cfg.get("speck_color", "#4f3d86")
    part = {"name": "fog_specks", "md": mdc, "mats": [MT.ghost(col, 0.92, 0.10), MT.ghost(col, 0.50, 0.25)],
            "pivot": (0.0, 0.0, 0.0), "parent": None, "jiggle": {"length": 0.5, "amount": 0.4, "dir": (0, 0, 1)},
            "sharp": 30.0, "shape_keys": None}
    return me, [part]
