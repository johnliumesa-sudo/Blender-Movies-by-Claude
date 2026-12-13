"""Accessory library, part 2: the wardrobe of the three kids' gim forms (hair, hood, headphones,
polo collar, varsity trim).  Same conventions as gimlib_acc (builders registered in the same
REGISTRY, parts conform to the body through ctx.surf)."""
import math
import numpy as np

import gimlib_geo as G
import gimlib_mats as MT
from gimlib_geo import TAU, unit, smoothstep, lerp, bump, angdiff
from gimlib_acc import (register, part, hat_frame, to_body, tangent_frame, _hair_cap, _lock, _bezier, _band_part,
                        soft_box)


def _on_head(ctx, x, y, h=0.0):
    S = ctx.surf.drop(np.array([x]), np.array([y]))[0]
    N = ctx.surf.normal(S[None])[0]
    return S + N * h, N


def _spike(md, ctx, root, direction, length, width, bend=(0, 0, 0), mat=0, k=9, grooves=2, flat=0.55, sink=0.012):
    """A pointed clump of hair growing out of the head at (x, y): root width `width`, curving
    toward `direction` (+ bend), tapering to a point."""
    P0, N = _on_head(ctx, root[0], root[1], -sink)
    d = unit(np.asarray(direction, dtype=float))
    P3 = P0 + d * length + np.asarray(bend, dtype=float)
    P1 = P0 + unit(N + d * 0.6) * length * 0.38
    P2 = lerp(P1, P3, 0.55) + unit(N) * length * 0.10
    path = _bezier(P0, P1, P2, P3, k)
    s = np.linspace(0, 1, k)
    w = width * (1 - s ** 1.5) * (0.75 + 0.25 * np.sin(np.clip(s * 2.2, 0, 1) * math.pi)) + 0.004
    side = np.cross(d, N)
    up = unit(np.cross(side, d)) if np.linalg.norm(side) > 1e-3 else (0, 0, 1)
    _lock(md, path, w, w * flat, mat=mat, nseg=10, grooves=grooves, depth=0.16, up=tuple(up))


# ----------------------------------------------------------------------------- Jack: messy hair
@register
def hair_messy(ctx, color="#7a4b2f", rx=0.285, ry=0.320, centre=(-0.035, 0.0), seed=7, name="hair"):
    """Jack's tousled brown hair: a clumped cap with a jagged hairline, a swept fringe and a
    cluster of spikes standing up at the crown (the tuft is its own jiggle part)."""
    mat = MT.hair(color, strands=200.0, depth=0.5, rough=0.6, var=0.16)
    md = G.MeshData()

    def edge(th):
        d = angdiff(th, 0.25)
        return 1.0 + 0.10 * np.exp(-(d / 0.5) ** 2) + 0.05 * np.exp(-(angdiff(th, math.pi) / 0.8) ** 2)
    _hair_cap(ctx, md, centre=centre, rx=rx, ry=ry, edge=edge, thick=0.095, edge_thick=0.040, locks=10, lock_depth=0.018,
              twist=0.9, seed=seed, scallop=0.20, crown=0.035)
    rg = G.rng(seed)
    # fringe sweeping across the forehead toward the gim's left, side and back spikes
    for (x, y, d, L, w) in [
        (0.16, -0.12, (0.55, 0.75, -0.25), 0.15, 0.085), (0.18, -0.01, (0.60, 0.70, -0.30), 0.14, 0.080),
        (0.17, 0.10, (0.65, 0.60, -0.30), 0.12, 0.075), (0.12, 0.20, (0.40, 0.85, -0.30), 0.11, 0.070),
        (0.02, 0.25, (0.0, 1.0, -0.15), 0.11, 0.075), (-0.10, 0.24, (-0.45, 0.85, -0.10), 0.11, 0.070),
        (0.10, -0.22, (0.45, -0.85, -0.30), 0.12, 0.075), (-0.02, -0.25, (-0.1, -1.0, -0.12), 0.11, 0.075),
        (-0.13, -0.22, (-0.55, -0.80, -0.05), 0.11, 0.070), (-0.22, -0.10, (-0.95, -0.25, -0.05), 0.12, 0.080),
        (-0.23, 0.04, (-1.0, 0.15, 0.0), 0.12, 0.080), (-0.20, 0.16, (-0.85, 0.5, -0.05), 0.11, 0.075),
    ]:
        _spike(md, ctx, (x * 1.12 + centre[0], y * 1.12), np.array(d) + np.array([0, 0, 0.55]), L * 1.45 * (0.9 + 0.2 * rg.rand()), w * 1.35, mat=0)
    parts = [part(name, md, [mat])]
    mt = G.MeshData()
    for (x, y, d, L, w) in [
        (0.02, -0.02, (0.25, -0.10, 1.0), 0.150, 0.085), (-0.05, 0.07, (-0.25, 0.30, 1.0), 0.125, 0.080),
        (0.07, 0.08, (0.55, 0.35, 0.85), 0.120, 0.075), (-0.07, -0.08, (-0.40, -0.40, 0.9), 0.115, 0.075),
        (0.09, -0.09, (0.70, -0.35, 0.7), 0.105, 0.070), (-0.12, 0.00, (-0.80, 0.0, 0.7), 0.105, 0.070),
    ]:
        _spike(mt, ctx, (x + centre[0], y), d, L * 1.35, w * 1.35, mat=0, bend=(0.04, 0.03, 0.0))
    piv, _ = _on_head(ctx, centre[0], 0.0)
    parts.append(part(name + "_tuft", mt, [mat], pivot=piv, jiggle={"length": 0.16, "amount": 0.9, "dir": (0, 0, 1)}))
    return parts


# ----------------------------------------------------------------------------- William: neat hair
@register
def hair_neat(ctx, color="#1c1c21", rx=0.30, ry=0.335, centre=(-0.035, 0.0), part_az=0.85, seed=3, name="hair"):
    """William's tidy black hair: a full combed cap with a side parting, cut short at the sides,
    and a row of short pointed fringe locks combed across the forehead."""
    mat = MT.hair(color, strands=240.0, depth=0.45, rough=0.42, var=0.25)
    md = G.MeshData()

    def edge(th):
        return 1.0 + 0.05 * np.exp(-(angdiff(th, 0.0) / 0.7) ** 2) + 0.06 * np.exp(-(angdiff(th, math.pi) / 0.9) ** 2)
    _hair_cap(ctx, md, centre=centre, rx=rx, ry=ry, edge=edge, thick=0.052, edge_thick=0.030, locks=8, lock_depth=0.007,
              twist=0.35, part_az=part_az, seed=seed, scallop=0.03, crown=0.004)
    # fringe: pointed locks lying on the forehead, combed toward the gim's right
    surf = ctx.surf
    for k, ya in enumerate(np.linspace(-0.20, 0.22, 6)):
        x0 = centre[0] + rx * 0.80 * math.sqrt(max(0.0, 1 - (ya / (ry * 0.95)) ** 2))
        P0, N = _on_head(ctx, x0, ya, 0.0)
        L = 0.105 - 0.012 * abs(k - 2.5)
        dirv = unit(np.array([0.75, -0.42, -0.5]))
        pts = [P0 + dirv * L * s for s in np.linspace(0, 1, 7)]
        pts = surf.wrap(np.array(pts), 0.014 * (1 - np.linspace(0, 1, 7) ** 2) + 0.004)
        s = np.linspace(0, 1, 7)
        _lock(md, pts, 0.085 * (1 - s ** 1.6) + 0.004, 0.030 * (1 - s ** 1.4) + 0.003, mat=0, nseg=10, grooves=2,
              depth=0.14, up=tuple(N), flat_base=0.7)
    return [part(name, md, [mat])]


# ----------------------------------------------------------------------------- Emma: ponytail
@register
def hair_ponytail(ctx, color="#7b4a33", tie="#d6403c", rx=0.295, ry=0.33, centre=(-0.04, 0.0), name="hair"):
    """Emma's hair: combed back from a side parting into a high ponytail that arcs up and falls
    behind her, gathered by a hair tie.  The tail is a jiggle part hinged at the tie."""
    mat = MT.hair(color, strands=230.0, depth=0.5, rough=0.5, var=0.16)
    md = G.MeshData()

    def edge(th):
        d = angdiff(th, 0.0)
        return 1.0 + 0.07 * np.exp(-((np.abs(d) - 0.75) / 0.35) ** 2) - 0.03 * np.exp(-(d / 0.3) ** 2)
    _hair_cap(ctx, md, centre=centre, rx=rx, ry=ry, edge=edge, thick=0.050, edge_thick=0.026, locks=12, lock_depth=0.008,
              twist=0.15, part_az=0.55, seed=9, scallop=0.02, crown=0.012)
    # two face-framing locks beside the fringe
    surf = ctx.surf
    for sg in (1.0, -1.0):
        P0, N = _on_head(ctx, centre[0] + 0.20, sg * 0.235, 0.0)
        s = np.linspace(0, 1, 8)
        pts = np.array([P0 + np.array([0.05 * t, sg * 0.05 * t, -0.12 * t]) for t in s])
        pts = surf.wrap(pts, 0.012 * (1 - s ** 2) + 0.004)
        _lock(md, pts, 0.060 * (1 - s ** 1.8) + 0.004, 0.024 * (1 - s ** 1.5) + 0.003, mat=0, nseg=10, grooves=2, depth=0.14,
              up=tuple(N), flat_base=0.7)
    parts = [part(name, md, [mat])]
    O, N = _on_head(ctx, centre[0] - 0.115, 0.0, 0.035)
    mt = G.MeshData()
    P = _bezier(O, O + np.array([-0.07, 0.0, 0.135]), O + np.array([-0.27, 0.0, 0.130]), O + np.array([-0.335, 0.0, -0.085]), 16)
    tipc = _bezier(P[-1], P[-1] + np.array([-0.02, 0, -0.05]), P[-1] + np.array([0.0, 0, -0.085]), P[-1] + np.array([0.04, 0, -0.095]), 7)
    path = np.vstack([P, tipc[1:]])
    s = np.linspace(0, 1, len(path))
    w = 0.062 + 0.058 * np.sin(np.clip(s * 1.25, 0, 1) * math.pi) ** 0.8
    w = w * (1 - smoothstep(0.72, 1.0, s) ** 1.3) + 0.004
    _lock(mt, path, w, w * 0.82, mat=0, nseg=14, grooves=3, depth=0.13, up=(0, 1, 0), twist=0.3)
    th = np.linspace(0, TAU, 20, endpoint=False)
    T0 = unit(path[2] - path[0])
    A = unit(np.cross(np.array([0, 1.0, 0]), T0))
    Bv = np.cross(T0, A)
    c0 = path[1]
    ring = c0 + 0.034 * (np.cos(th)[:, None] * A + np.sin(th)[:, None] * Bv * 0.9)
    G.tube(mt, ring, 0.0115, nseg=8, closed=True, mat=1, up=tuple(T0))
    parts.append(part(name + "_tail", mt, [mat, MT.cloth(tie, rough=0.8)], pivot=O,
                      jiggle={"length": 0.34, "amount": 1.0, "dir": (-0.8, 0.0, 0.25)}))
    return parts


# ----------------------------------------------------------------------------- headphones
@register
def headphones(ctx, color="#35383f", pad="#1f2024", accent="#8d939c", x0=-0.03, el=0.08, lift=0.085, r=0.112,
               name="headphones"):
    """Over-ear headphones worn on the head: padded cups pressed on the sides of the body (their
    axis follows the surface normal), metal yokes, and a cushioned band that arches over the hair."""
    surf = ctx.surf
    md = G.MeshData()
    mats = [MT.matte(color, rough=0.5), MT.cloth(pad, rough=0.95, sheen=0.5), MT.metal(accent, 0.35)]
    ends = []
    for sgn in (1.0, -1.0):
        az = sgn * (math.pi / 2 + 0.06) + math.atan2(0.0, 1.0) * 0
        S = surf.at(np.array(az), np.array(el))
        S = S + np.array([x0, 0, 0]) * 0.5
        S = surf.proj(S[None])[0]
        N = surf.normal(S[None])[0]
        T = unit(np.cross(np.array([0, 0, 1.0]), N))
        B = np.cross(N, T)
        R = np.stack([T, B, N], 1)
        k = r / 0.084
        cushion = np.array([(0.052, -0.010), (0.072, -0.008), (0.083, 0.002), (0.087, 0.014), (0.083, 0.026), (0.074, 0.031)])
        shell = np.array([(0.074, 0.031), (0.079, 0.035), (0.080, 0.050), (0.074, 0.062), (0.058, 0.070), (0.050, 0.072)])
        capd = np.array([(0.050, 0.072), (0.048, 0.076), (0.030, 0.079), (0.0005, 0.080)])
        tmp = G.MeshData()
        G.revolve(tmp, cushion * k, nseg=32, mat=1)
        G.revolve(tmp, shell * k, nseg=32, mat=0)
        G.revolve(tmp, capd * k, nseg=32, mat=2)
        tmp.transform(R, S)
        md.merge(tmp)
        hub = S + N * 0.070 * k + B * 0.0
        ends.append((S, N, B, hub))
    # band over the top, in the plane through both cups
    n = 44
    phi = np.linspace(0.0, math.pi, n)
    SL, SR = ends[0][0], ends[1][0]
    cx = 0.5 * (SL[0] + SR[0])
    e0 = el + 0.40
    els = e0 + (math.pi - 2 * e0) * (phi / math.pi)
    D = np.stack([np.zeros(n), np.cos(els), np.sin(els)], 1)
    O = np.array([cx, 0, 0.0]) + D * 1.2
    hit, _ = surf.raycast(O, -D, tmax=1.4, steps=64)
    up = np.sin(phi) ** 0.8
    path = hit + D * (0.020 + lift * up)[:, None]
    G.tube(md, path, 0.0085, nseg=10, mat=0, up=(1, 0, 0), squash=3.3)
    mid = slice(n // 2 - 11, n // 2 + 12)
    G.tube(md, path[mid] - D[mid] * 0.008, 0.0110, nseg=10, mat=1, up=(1, 0, 0), squash=2.8)
    for (S, N, B, hub), pe in zip(ends, (path[0], path[-1])):
        yk = G.catmull(np.array([pe + unit(pe - hub) * 0.01, lerp(pe, hub, 0.45) + N * 0.012, hub + N * 0.004]), 10)
        G.tube(md, yk, 0.0062, nseg=8, mat=2, up=(1, 0, 0))
    piv = path[n // 2]
    return [part(name, md, mats, pivot=piv, jiggle={"length": 0.3, "amount": 0.08, "dir": (0, 0, -1)})]


# ----------------------------------------------------------------------------- hoodie hood
@register
def hood(ctx, color="#356aa6", cord="#eef0f2", z0=-0.035, pitch=0.37, bag=0.085, strings=True, zipper=True, n=110,
         name="hood"):
    """A hoodie on a creature with no shoulders: a rolled neckline that dips under the face and
    rises behind, the hood lying collapsed on the back as a soft folded bag, and two drawstrings
    with aglets hanging in front (jiggle parts)."""
    surf = ctx.surf
    mat = MT.cloth(color, rough=0.9, sheen=0.4, wrinkle=0.08)
    C = surf.plane_ring(n, z0=z0, pitch=pitch)
    az = np.linspace(0, TAU, n, endpoint=False)
    back = np.exp(-(angdiff(az, math.pi) / 1.15) ** 2)
    nv = 9
    v = np.linspace(0, 1, nv)
    W = 0.058 + 0.050 * back
    w = (v[None, :] - 0.5) * W[:, None]
    prof = (1 - np.abs(2 * v - 1) ** 2.4) ** 0.6
    t = (0.020 + 0.016 * back)[:, None] * (0.25 + 0.75 * prof)[None, :]
    P = surf.band(C, w, 0.0012 + t)
    md = G.MeshData()
    G.sheet(md, P, thick=t, closed_u=True, mat=0)
    # ---- the hood itself, collapsed on the back
    na, nb = 37, 16
    a = np.linspace(-1, 1, na)
    b = np.linspace(0, 1, nb)
    half = 1.20
    Cb = surf.plane_ring(na, z0=z0, pitch=pitch, az0=math.pi - half, az1=math.pi + half)
    T, N, B = surf.frames(Cb, closed=False)
    L = 0.33 * (1 - 0.50 * np.abs(a) ** 2.2)
    P0 = Cb[:, None, :] + B[:, None, :] * (0.035 - L[:, None] * b[None, :])[..., None]
    env = (np.sin(math.pi * np.clip(b, 0, 1) ** 0.75) ** 0.6)[None, :] * ((1 - np.abs(a) ** 2.6) ** 0.5)[:, None]
    folds = 0.012 * np.sin(a[:, None] * 7.0 + b[None, :] * 2.0) * b[None, :] + 0.008 * np.sin(b[None, :] * 9.0 + a[:, None] * 3.0)
    crease = 0.016 * np.exp(-(a[:, None] / 0.07) ** 2) * (b[None, :] > 0.05)
    h = 0.002 + np.maximum(bag * env * (1 + folds / 0.06 * 0.35) - crease * env, 0.0)
    Ph = surf.wrap(P0, h)
    G.sheet(md, Ph, thick=h * 0.98, mat=0, flip=True)
    mats = [mat]
    if zipper:
        mats.append(MT.metal("#b9bcc2", 0.4))
        S0 = C[0]
        N, T, B = tangent_frame(ctx, S0)
        k = 14
        s = np.linspace(0, 1, k)
        cl = S0[None, :] - B[None, :] * (0.02 + 0.17 * s)[:, None]
        wv = np.linspace(-1, 1, 3)
        Pz = surf.wrap(cl[:, None, :] + T[None, None, :] * (wv * 0.0065)[None, :, None], 0.0035)
        G.sheet(md, Pz, thick=0.003, mat=1, flip=True)
        teeth = surf.wrap(cl, 0.0045)
        for q in teeth[::1]:
            Nq = surf.normal(q[None])[0]
            G.box(md, q, (0.0022, 0.018, 0.006), R=np.stack([Nq, T, np.cross(Nq, T)], 1), mat=1)
        pull = surf.wrap((S0 - B * 0.012)[None], 0.010)[0]
        soft_box(md, pull - B * 0.012, (0.014, 0.034, 0.006), R=np.stack([T, B, N], 1), mat=1, p=4.0, nu=12, nv=6)
    parts = [part(name, md, mats)]
    if strings:
        cm = MT.cloth(cord, rough=0.85)
        mm = MT.metal("#b9bcc2", 0.35)
        for i, sgn in enumerate((1.0, -1.0)):
            S = surf.plane_ring(3, z0=z0, pitch=pitch, az0=sgn * 0.17, az1=sgn * 0.19)[0]
            Nn = surf.normal(S[None])[0]
            S = S + Nn * 0.026
            k = 12
            s = np.linspace(0, 1, k)
            Lc = 0.150 - 0.02 * i
            pth = S[None, :] + np.stack([0.020 * np.sin(s * 2.0), sgn * 0.012 * s + 0.006 * np.sin(s * 5 + i), -Lc * s], 1)
            f = surf.F(pth)
            pth = pth + surf.normal(pth) * np.clip(0.010 - f, 0, None)[:, None]
            ms = G.MeshData()
            G.tube(ms, pth, 0.0048, nseg=7, mat=0)
            G.tube(ms, np.array([pth[-1], pth[-1] + unit(pth[-1] - pth[-2]) * 0.022]), 0.0060, nseg=8, mat=1)
            parts.append(part("%s_string%s" % (name, "LR"[i]), ms, [cm, mm], pivot=S,
                              jiggle={"length": Lc, "amount": 1.0, "dir": (0.1, 0, -1.0)}))
    return parts


# ----------------------------------------------------------------------------- polo collar
@register
def polo_collar(ctx, color="#3b548c", button="#e9e7e0", z0=-0.125, pitch=0.30, n=110, name="collar"):
    """Polo-shirt collar: a soft fold-over collar round the body under the face, its two leaves
    coming to points at the front, over a two-button placket."""
    surf = ctx.surf
    gap = 0.075
    C = surf.plane_ring(n, z0=z0, pitch=pitch, az0=gap, az1=TAU - gap)
    az = np.linspace(gap, TAU - gap, n)
    d = np.abs(angdiff(az, 0.0))
    leaf = 1 - smoothstep(0.05, 0.62, d)
    nv = 8
    v = np.linspace(0, 1, nv)
    lo = -(0.034 + 0.110 * leaf ** 1.2)
    hi = 0.020 + 0.0 * az
    w = lo[:, None] + (hi - lo)[:, None] * v[None, :]
    roll = (1 - np.abs(2 * v - 1) ** 3) ** 0.5
    t = 0.006 + 0.012 * roll[None, :] * np.ones((n, 1)) + 0.008 * (v[None, :] ** 3)
    P = surf.band(C, w, 0.001 + t, closed=False)
    md = G.MeshData()
    G.sheet(md, P, thick=t, mat=0)
    # placket + buttons
    S0 = surf.plane_ring(3, z0=z0, pitch=pitch, az0=-0.01, az1=0.01)[1]
    N, T, B = tangent_frame(ctx, S0)
    k = 10
    s = np.linspace(0, 1, k)
    cl = S0[None, :] + B[None, :] * (0.01 - 0.150 * s)[:, None]
    wv = np.linspace(-1, 1, 5)
    Pp = cl[:, None, :] + T[None, None, :] * (wv * 0.024)[None, :, None]
    tk = 0.0040 * (1 - np.abs(wv) ** 4)[None, :] * np.ones((k, 1)) + 0.0015
    Pp = surf.wrap(Pp, 0.0008 + tk)
    G.sheet(md, Pp, thick=tk, mat=0, flip=True)
    for q in (0.34, 0.74):
        c = surf.wrap((S0 + B * (0.01 - 0.150 * q))[None], 0.0065)[0]
        Nn = surf.normal(c[None])[0]
        Tn = unit(np.cross(np.array([0, 0, 1.0]), Nn))
        G.ellipsoid(md, c, (0.0105, 0.0105, 0.0036), nu=14, nv=5, mat=1, R=np.stack([Tn, np.cross(Nn, Tn), Nn], 1))
    return [part(name, md, [MT.cloth(color, rough=0.9, sheen=0.35), MT.matte(button, rough=0.4)])]


# ----------------------------------------------------------------------------- varsity letter patch
LETTERS = {
    "E": [(0, 0), (0.70, 0), (0.70, 0.20), (0.26, 0.20), (0.26, 0.40), (0.60, 0.40), (0.60, 0.60), (0.26, 0.60),
          (0.26, 0.80), (0.70, 0.80), (0.70, 1.0), (0, 1.0)],
    "J": [(0.0, 0.0), (0.55, 0.0), (0.70, 0.15), (0.70, 1.0), (0.44, 1.0), (0.44, 0.24), (0.26, 0.24), (0.26, 0.40),
          (0.0, 0.40)],
    "W": [(0.0, 1.0), (0.15, 0.0), (0.38, 0.0), (0.50, 0.50), (0.62, 0.0), (0.85, 0.0), (1.0, 1.0), (0.78, 1.0),
          (0.72, 0.42), (0.60, 0.90), (0.40, 0.90), (0.28, 0.42), (0.22, 1.0)],
}


def _dense(poly, step):
    out = []
    P = np.asarray(poly, dtype=float)
    for i in range(len(P)):
        a, b = P[i], P[(i + 1) % len(P)]
        k = max(1, int(math.ceil(np.linalg.norm(b - a) / step)))
        for j in range(k):
            out.append(a + (b - a) * j / k)
    return np.array(out)


@register
def patch(ctx, letter="E", az=0.62, el=-0.40, size=0.105, color="#f4f1ea", border="#27366b", rot=-0.08, name="patch"):
    """Chenille varsity letter sewn on the body: felt backing with a raised letter, both following
    the body's curvature."""
    surf = ctx.surf
    S = surf.at(np.array(az), np.array(el))
    N, T, B = tangent_frame(ctx, S)
    poly = np.array(LETTERS[letter], dtype=float)
    poly = (poly - (poly.max(0) + poly.min(0)) * 0.5) * size
    c, s = math.cos(rot), math.sin(rot)
    poly = np.stack([poly[:, 0] * c - poly[:, 1] * s, poly[:, 0] * s + poly[:, 1] * c], 1)
    md = G.MeshData()

    def frame_at(h0):
        def frame(xy, h):
            return surf.wrap(S + xy[:, :1] * T + xy[:, 1:2] * B, h0 + h)
        return frame
    back = _dense(G.offset_outline(poly, -0.011), 0.012)
    G.plate(md, back, 0.0035, bevel=0.0012, mat=1, frame=frame_at(0.0004))
    G.plate(md, _dense(poly, 0.012), 0.0060, bevel=0.0022, mat=0, frame=frame_at(0.0036))
    return [part(name, md, [MT.cloth(color, rough=0.95, sheen=0.6, fine=700.0, strength=0.35), MT.cloth(border, rough=0.9)])]


@register
def snaps(ctx, color="#f1efe9", zs=(-0.118, -0.180, -0.238), r=0.0165, placket="#b93632", name="snaps"):
    """Jacket front: a raised placket strip down the centre line with snap buttons."""
    surf = ctx.surf
    md = G.MeshData()
    zz = np.linspace(zs[0] + 0.05, zs[-1] - 0.05, 14)
    wv = np.linspace(-1, 1, 5)
    Pp = surf.front(np.repeat((wv * 0.026)[None, :], len(zz), 0), np.repeat(zz[:, None], 5, 1))
    tk = 0.0045 * (1 - np.abs(wv) ** 4)[None, :] * np.ones((len(zz), 1)) + 0.0012
    Pp = surf.wrap(Pp, 0.0006 + tk)
    G.sheet(md, Pp, thick=tk, mat=1)
    for z in zs:
        c = surf.front(np.array([0.0]), np.array([z]))[0]
        N, T, B = tangent_frame(ctx, c)
        R = np.stack([T, B, N], 1)
        G.ellipsoid(md, c + N * 0.006, (r, r, r * 0.42), nu=18, nv=6, mat=0, R=R)
        ring = c + N * (r * 0.42 + 0.004) + (r * 0.55) * (np.cos(np.linspace(0, TAU, 14, endpoint=False))[:, None] * T
                                                  + np.sin(np.linspace(0, TAU, 14, endpoint=False))[:, None] * B)
        G.tube(md, ring, r * 0.12, nseg=5, closed=True, mat=0, up=tuple(N))
    return [part(name, md, [MT.matte(color, rough=0.35, spec=0.5), MT.cloth(placket, rough=0.9)])]
