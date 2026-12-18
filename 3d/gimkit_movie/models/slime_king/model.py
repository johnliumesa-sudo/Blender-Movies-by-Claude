"""The Slime King -- a boss corrupted by fog, not evil.

    rig = build_slime_king("SlimeKing", location=(0, 0, 0))     # corrupted by default
    set_state(rig, "healed", 1.0)                               # one call: green, crown whole, soft eyes
    pose(rig, squash=0.15, lean_fwd=0.2, jaw=0.5)

Everything is built in code (from_pydata, no bpy.ops in loops).  The character
faces +X, stands on z=0 and is `height` metres tall to the crown finials
(default 2.6 kid-heights = 3.77 m).  All geometry is authored in design units
(body 1.0 tall) and multiplied by rig["scale"].

Every mesh carries a shape key "healed" (Basis = corrupted) and every material
reads one shared Value node, so set_state() is a single number 0..1.
"""
import bisect
import math
import random

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector

KID_H = 1.45
HEIGHT = 2.6 * KID_H
TOP = 1.127                      # design-unit height of the crown finials
TAU = 2 * math.pi

# ------------------------------------------------------------------ maths --


def _ss(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def _hermite(pts, x):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    n = len(xs)
    x = min(max(x, xs[0]), xs[-1])
    i = max(0, min(n - 2, bisect.bisect_right(xs, x) - 1))

    def m(k):
        if k == 0:
            return (ys[1] - ys[0]) / (xs[1] - xs[0])
        if k == n - 1:
            return (ys[-1] - ys[-2]) / (xs[-1] - xs[-2])
        return (ys[k + 1] - ys[k - 1]) / (xs[k + 1] - xs[k - 1])
    h = xs[i + 1] - xs[i]
    t = (x - xs[i]) / h
    return ((2 * t ** 3 - 3 * t ** 2 + 1) * ys[i] + (t ** 3 - 2 * t ** 2 + t) * h * m(i)
            + (-2 * t ** 3 + 3 * t ** 2) * ys[i + 1] + (t ** 3 - t ** 2) * h * m(i + 1))


# body silhouette: a heavy gumdrop with a belly and a head swell
_PROF = [(0.0, 0.395), (0.10, 0.418), (0.25, 0.408), (0.40, 0.368), (0.52, 0.332), (0.64, 0.318),
         (0.76, 0.302), (0.86, 0.262), (0.93, 0.20), (0.975, 0.12), (0.993, 0.06), (1.0, 0.0)]


def _lean(t):
    return 0.06 * _ss(0.42, 0.9, t)


def surf(th, t, dr=0.0):
    """Point on the body skin at azimuth th (0 = front, +X) and height t."""
    r = _hermite(_PROF, t)
    c, s = math.cos(th), math.sin(th)
    fx = (1 + 0.15 * max(0.0, c) * math.exp(-((t - 0.30) / 0.2) ** 2) + 0.06 * max(0.0, -c) * math.exp(-((t - 0.14) / 0.14) ** 2)
          + 0.13 * max(0.0, -c) * math.exp(-((t - 0.60) / 0.17) ** 2))                    # belly, sagging rump, hunched back
    ths = (th + math.pi) % TAU - math.pi
    dr += 0.03 * math.exp(-(ths / 0.6) ** 2) * math.exp(-((t - 0.555) / 0.085) ** 2)       # muzzle
    return Vector(((r * fx + dr) * c + _lean(t), (r * 1.05 + dr) * s, t))


def surf_n(th, t):
    e = 1e-3
    a = surf(th + e, t) - surf(th - e, t)
    b = surf(th, min(0.99, t + e)) - surf(th, t - e)
    n = a.cross(b)
    return n.normalized()


def _wbody(t):
    """Lean-chain weights by height."""
    a, b, c = _ss(0.10, 0.36, t), _ss(0.36, 0.58, t), _ss(0.56, 0.74, t)
    w = {"base": 1 - a, "belly": a - b, "chest": b - c, "head": c}
    return {k: v for k, v in w.items() if v > 1e-4}


class Part:
    """Vertex / face accumulator with weights, a healed position per vertex and a colour."""

    def __init__(self):
        self.v, self.h, self.w, self.c = [], [], [], []
        self.f, self.m, self.sm = [], [], []

    def vert(self, co, w, heal=None, col=(0, 0, 0)):
        self.v.append(tuple(co))
        self.h.append(tuple(heal) if heal is not None else tuple(co))
        self.w.append(w if isinstance(w, dict) else {w: 1.0})
        self.c.append(col)
        return len(self.v) - 1

    def tri(self, a, b, c, m=0, sm=False):
        self.f.append((a, b, c))
        self.m.append(m)
        self.sm.append(sm)

    def quad(self, a, b, c, d, m=0, flip=False, sm=False):
        if sm:
            self.f.append((a, b, c, d))
            self.m.append(m)
            self.sm.append(True)
        elif flip:
            self.tri(a, b, d, m)
            self.tri(b, c, d, m)
        else:
            self.tri(a, b, c, m)
            self.tri(a, c, d, m)

    def band(self, r0, r1, m=0, closed=True, sm=False, par=0):
        n = len(r0)
        for j in range(n if closed else n - 1):
            k = (j + 1) % n
            self.quad(r0[j], r0[k], r1[k], r1[j], m, flip=(j + par) % 2 == 1, sm=sm)

    def fan(self, ring, c, m=0, closed=True, sm=False):
        n = len(ring)
        for j in range(n if closed else n - 1):
            self.tri(ring[j], ring[(j + 1) % n], c, m, sm)


def _frame(n):
    n = n.normalized()
    u = Vector((0, 0, 1)).cross(n)
    if u.length < 1e-4:
        u = Vector((0, 1, 0))
    u.normalize()
    return u, n.cross(u), n


def blob(P, c, ax, w, m=0, nseg=7, nring=3, hc=None, hs=1.0, rng=None, jit=0.0, col=(0.5, 0, 0.5), sm=False):
    """Faceted ellipsoid: ax = three axis vectors (the third is the pole axis)."""
    hc = c if hc is None else hc
    c, hc = Vector(c), Vector(hc)
    a0, a1, a2 = [Vector(a) for a in ax]

    def pt(lat, lon):
        k = 1 + (rng.uniform(-jit, jit) if rng else 0)
        d = (a0 * math.cos(lon) + a1 * math.sin(lon)) * math.cos(lat) + a2 * math.sin(lat)
        return c + d * k, hc + d * k * hs
    rings = []
    for i in range(nring):
        lat = -math.pi / 2 + math.pi * (i + 1) / (nring + 1)
        ring = []
        for j in range(nseg):
            p, h = pt(lat, TAU * (j + 0.5 * (i % 2)) / nseg)
            ring.append(P.vert(p, w, h, col))
        rings.append(ring)
    p, h = pt(-math.pi / 2, 0)
    bot = P.vert(p, w, h, col)
    p, h = pt(math.pi / 2, 0)
    top = P.vert(p, w, h, col)
    for i in range(nring - 1):
        P.band(rings[i], rings[i + 1], m, par=i, sm=sm)
    P.fan(rings[0][::-1], bot, m, sm=sm)
    P.fan(rings[-1], top, m, sm=sm)


# ------------------------------------------------------------------- body --
N = 40
TS = [0.0, 0.05, 0.11, 0.17, 0.23, 0.29, 0.35, 0.41, 0.46, 0.51, 0.57, 0.63, 0.68, 0.73, 0.78, 0.83, 0.875, 0.915,
      0.95, 0.98]
MR = TS.index(0.57)             # mouth row
JC = 4                          # mouth corner column
THC = JC * TAU / N
CRACK_TH = math.radians(30)


def _fog(th, t, rng):
    g = 0.95 * _ss(0.765, 0.89, t)
    for th0, low, wd in ((CRACK_TH + 0.1, 0.60, 0.17), (-0.95, 0.70, 0.13), (2.3, 0.58, 0.2), (-2.5, 0.66, 0.16), (1.55, 0.7, 0.12)):
        d = (th - th0 + math.pi) % TAU - math.pi
        g = max(g, _ss(low, low + 0.22, t) * math.exp(-(d / wd) ** 2))
    return min(1.0, max(0.0, g + rng.uniform(-0.12, 0.12) * (g > 0.05)))


def _body(rng):
    P = Part()
    rows, hrows = [], []
    lo = {}
    for i, t in enumerate(TS):
        row = []
        for j in range(N):
            th = TAU * j / N
            ths = (th + math.pi) % TAU - math.pi
            a = ths / THC
            fall = {0: 1.0, 1: 0.6, 2: 0.25}.get(abs(i - MR), 0.0)
            fade = 1 - _ss(1.0, 1.8, abs(a))
            a2 = min(a * a, 1.0)
            sm_c = (0.052 * a2 - 0.018) * fade * fall
            sm_h = (0.070 * a2 - 0.020) * fade * fall
            inm = abs(j if j <= N // 2 else j - N) < JC          # strictly inside the mouth
            op = (1 - a2) ** 0.7 if abs(a) < 1 else 0.0
            below = {MR - 1: 0.5, MR - 2: 0.2}.get(i, 0.0)
            dz_c, dz_h = sm_c - 0.045 * op * below, sm_h - 0.062 * op * below
            ck = math.exp(-((abs(a) - 1.08) / 0.4) ** 2) * math.exp(-((t - 0.60) / 0.055) ** 2)
            jr = rng.uniform(-0.016, 0.016) * (0.3 if (i == MR and abs(a) <= 1.01) else 1.0)
            jz = rng.uniform(-0.007, 0.007) if 0 < i and not (i == MR and abs(a) <= 1.01) else 0.0
            if i == 0:
                dz_c = dz_h = 0.0
            if i > 0 and not (abs(i - MR) <= 1 and abs(a) <= 1.3):
                th += rng.uniform(-0.27, 0.27) * TAU / N
                jz += rng.uniform(-0.009, 0.009)
            pc = surf(th, t + dz_c + jz, jr + 0.018 * ck)
            ph = surf(th, t + dz_h + jz, jr + 0.030 * ck)
            w = _wbody(t)
            col = (t, _fog(th, t, rng), rng.random())
            if below and abs(a) < 1.5:
                wj = below * 1.2 * (1 - _ss(0.9, 1.5, abs(a)))
                w = {k: v * (1 - wj) for k, v in w.items()}
                w["jaw"] = wj
            if i == MR and inm:
                up_c = surf(th, t + sm_c + 0.004 * op, jr + 0.006)
                up_h = surf(th, t + sm_h + 0.004 * op, jr + 0.006)
                row.append(P.vert(up_c, w, up_h, col))
                wl = {"jaw": 0.85, "head": 0.15}
                lo[j] = P.vert(surf(th, t + sm_c - 0.045 * op, jr + 0.008), wl,
                               surf(th, t + sm_h - 0.062 * op, jr + 0.008), col)
            else:
                row.append(P.vert(pc, w, ph, col))
        rows.append(row)
    for i in range(len(TS) - 1):
        r0 = rows[i]
        if i == MR:
            r0 = [lo.get(j, rows[i][j]) for j in range(N)]       # faces above the slit use the upper lip
            r0 = rows[i]
        r1 = rows[i + 1]
        if i + 1 == MR:
            r1 = [lo.get(j, rows[MR][j]) for j in range(N)]      # faces below the slit use the lower lip
        P.band(r0, r1, 0, par=i)
    top = P.vert(surf(0, 1.0), "head", col=(1, 1, 0.5))
    P.fan(rows[-1], top)
    bot = P.vert((0, 0, 0), "base")
    P.fan(rows[0][::-1], bot)
    # mouth bag
    cols = [(j % N) for j in range(-JC, JC + 1)]
    loop = [rows[MR][j] for j in cols] + [lo[j] for j in cols[-2:0:-1]]
    nu = len(cols)

    def ring(depth, shrink, zs=1.0):
        out = []
        for which in (P.v, P.h):
            pts = [Vector(which[k]) for k in loop]
            cm = sum(pts, Vector()) / len(pts)
            res = []
            for p in pts:
                rad = Vector((p.x - _lean(p.z), p.y, 0)).normalized()
                q = p - rad * depth + (cm - p) * shrink
                q.z = cm.z + (q.z - cm.z) * zs
                res.append(q)
            out.append(res)
        ids = []
        for k in range(len(loop)):
            wj = {"head": 1.0} if k < nu else {"jaw": 0.85, "head": 0.15}
            ids.append(P.vert(out[0][k], wj, out[1][k], (0.5, 0, 0.5)))
        return ids
    r1 = ring(0.03, 0.06)
    r2 = ring(0.12, -0.12, 1.7)
    r3 = ring(0.19, 0.55, 1.2)
    P.band(loop, r1, 2)
    P.band(r1, r2, 2)
    P.band(r2, r3, 2)
    cm = sum((Vector(P.v[k]) for k in r3), Vector()) / len(r3)
    ch = sum((Vector(P.h[k]) for k in r3), Vector()) / len(r3)
    P.fan(r3, P.vert(cm, "head", ch), 2)
    # tongue
    lc, lh = Vector(P.v[lo[0]]), Vector(P.h[lo[0]])
    blob(P, lc + Vector((-0.075, 0, 0.012)), ((0.07, 0, 0.012), (0, 0.085, 0), (0, 0, 0.026)), "jaw", 3, 8, 3,
         hc=lh + Vector((-0.075, 0, 0.014)), rng=rng, jit=0.05)
    # two blunt little teeth on the upper lip (friendly, not fangs)
    for s in (-1, 1):
        k = rows[MR][(s * 1) % N]
        tc, th_ = Vector(P.v[k]), Vector(P.h[k])
        off = Vector((-0.022, s * 0.012, -0.016))
        blob(P, tc + off, ((0.012, 0, 0), (0, 0.022, 0), (0, 0, 0.024)), "head", 4, 6, 2, hc=th_ + off, rng=rng, jit=0.03)
    # ooze blisters
    for th, t, s in ((0.95, 0.36, 0.036), (1.12, 0.30, 0.022), (0.78, 0.29, 0.016), (-0.75, 0.43, 0.03), (-0.95, 0.38, 0.018),
                     (-0.3, 0.36, 0.02), (2.4, 0.5, 0.04), (2.75, 0.42, 0.025), (-2.2, 0.55, 0.035), (-1.9, 0.47, 0.02),
                     (0.38, 0.44, 0.015), (1.9, 0.66, 0.027), (-1.45, 0.68, 0.02), (3.1, 0.7, 0.03), (-2.9, 0.33, 0.03)):
        c = surf(th, t)
        u, v, n = _frame(surf_n(th, t))
        w = _wbody(t)
        r0 = [P.vert(c + (u * math.cos(TAU * k / 7) + v * math.sin(TAU * k / 7)) * s - n * 0.01, w,
                     c + (u * math.cos(TAU * k / 7) + v * math.sin(TAU * k / 7)) * s * 0.75 - n * 0.01, (0.8, 0, rng.random())) for k in range(7)]
        r1 = [P.vert(c + (u * math.cos(TAU * (k + .5) / 7) + v * math.sin(TAU * (k + .5) / 7)) * s * 0.62 + n * s * 0.5, w,
                     c + (u * math.cos(TAU * (k + .5) / 7) + v * math.sin(TAU * (k + .5) / 7)) * s * 0.45 + n * s * 0.36, (1, 0, rng.random())) for k in range(7)]
        P.band(r0, r1, 1)
        P.fan(r1, P.vert(c + n * s * 0.78, w, c + n * s * 0.56, (1, 0, 0.5)), 1)
    return P


# ------------------------------------------------------------------- arms --
def _spline(pts, q):
    n = len(pts)
    i = max(0, min(n - 2, int(q)))
    t = q - i
    p0, p1, p2, p3 = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, n - 1)]
    return 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3)


def arm_points(s):
    return [Vector(p) for p in ((0.03, s * 0.29, 0.50), (0.07, s * 0.445, 0.51), (0.16, s * 0.525, 0.44),
                                (0.25, s * 0.525, 0.37), (0.315, s * 0.485, 0.32))]


def _arms(rng):
    P = Part()
    for s, sfx in ((1, ".L"), (-1, ".R")):
        pts = arm_points(s)
        rad = [0.115, 0.088, 0.072, 0.058, 0.080]
        NS = 8
        rings = []
        st = [k / 4 for k in range(17)]
        prev_u = None
        for q in st:
            c = _spline(pts, min(q, 3.999))
            d = (_spline(pts, min(q + 0.05, 4.0)) - _spline(pts, max(q - 0.05, 0))).normalized()
            i = min(3, int(q))
            r = rad[i] + (rad[i + 1] - rad[i]) * _ss(0, 1, q - i)
            u = Vector((0, 0, 1)).cross(d).normalized() if prev_u is None else (prev_u - d * prev_u.dot(d)).normalized()
            prev_u = u
            v = d.cross(u)
            w = {}
            a = _ss(0.3, 1.1, q)
            b = _ss(1.6, 2.4, q)
            e = _ss(2.7, 3.3, q)
            for k, x in (("chest", 1 - a), ("arm1" + sfx, a - b), ("arm2" + sfx, b - e), ("hand" + sfx, e)):
                if x > 1e-4:
                    w[k] = x
            ring = []
            for k in range(NS):
                ang = TAU * (k + 0.5 * (len(rings) % 2)) / NS
                rr = r * (1 + rng.uniform(-0.05, 0.05))
                ring.append(P.vert(c + (u * math.cos(ang) + v * math.sin(ang)) * rr, w, col=(0.42 + 0.3 * q / 4, 0, rng.random())))
            rings.append(ring)
        c, hw = pts[4], "hand" + sfx
        for ext, r in ((0.045, 0.074), (0.08, 0.046)):
            ring = []
            for k in range(NS):
                ang = TAU * (k + 0.5 * (len(rings) % 2)) / NS
                ring.append(P.vert(c + d * ext + (u * math.cos(ang) + v * math.sin(ang)) * r, hw, col=(0.75, 0, rng.random())))
            rings.append(ring)
        for i in range(len(rings) - 1):
            P.band(rings[i], rings[i + 1], 0, par=i)
        P.fan(rings[-1], P.vert(c + d * 0.098, hw, col=(0.78, 0, 0.5)))
        P.fan(rings[0][::-1], P.vert(pts[0], "chest", col=(0.5, 0, 0.5)))
        # slime strands sagging off the forearm
        for q, s_ in ((1.55, 0.03), (2.2, 0.038), (2.65, 0.026)):
            cdr = _spline(pts, q) + Vector((0, 0, -0.058))
            blob(P, cdr, ((s_ * 0.7, 0, 0), (0, s_ * 0.7, 0), (0, 0, s_ * 1.6)), "arm2" + sfx if q > 2 else "arm1" + sfx, 0, 6, 3,
                 rng=rng, jit=0.06, col=(0.3, 0, 0.5))
        # three stubby fingers and a thumb
        side = Vector((0, -s, 0))
        side = (side - d * side.dot(d)).normalized()
        upv = d.cross(side) * s
        for fd, base, ln, fr in ((d + upv * 0.55, d * 0.045 + upv * 0.04, 0.085, 0.03), (d + upv * 0.0, d * 0.07, 0.09, 0.032),
                                 (d - upv * 0.55, d * 0.045 - upv * 0.04, 0.08, 0.029), (side * 1.0 + d * 0.45, side * 0.05 - d * 0.01, 0.075, 0.031)):
            fd = fd.normalized()
            fu, fv, _ = _frame(fd)
            b0 = c + base
            fr_ = []
            for along, k_r in ((0.0, 1.0), (0.55, 0.92), (0.88, 0.6)):
                fr_.append([P.vert(b0 + fd * ln * along + (fu * math.cos(TAU * k / 6) + fv * math.sin(TAU * k / 6)) * fr * k_r * (1 + rng.uniform(-.06, .06)),
                                   hw, col=(0.8, 0, rng.random())) for k in range(6)])
            P.band(fr_[0], fr_[1], 0)
            P.band(fr_[1], fr_[2], 0, par=1)
            P.fan(fr_[2], P.vert(b0 + fd * ln * 1.05, hw, col=(0.85, 0, 0.5)))
    return P


# ------------------------------------------------------------------ skirt --
def _skirt(rng):
    P = Part()
    NK = 72
    drips = [(rng.uniform(0, TAU), rng.uniform(0.07, 0.10), rng.uniform(0.5, 0.8)) for _ in range(3)]
    drips += [(TAU * k / 9 + rng.uniform(-0.12, 0.12), rng.uniform(0.10, 0.17), rng.uniform(0.65, 1.0)) for k in range(9)]

    def ridge(th):
        g = 0.0
        for th0, wd, amp in drips:
            d = (th - th0 + math.pi) % TAU - math.pi
            g = max(g, amp * math.exp(-(d / wd) ** 2))
        return g
    rows = []
    for j in range(NK):
        th = TAU * j / NK
        rg = ridge(th)
        tt = 0.235 + 0.03 * math.sin(3 * th + 0.5) + 0.016 * math.sin(7 * th + 1.3) + 0.095 * rg
        pr = 0.462 + 0.075 * rg + 0.02 * math.sin(5 * th + 2.0) + 0.045 * max(0, math.cos(th)) + 0.11 * max(0, -math.cos(th)) ** 3
        col = []
        prof = [(tt + 0.012, -0.012), (tt + 0.010, 0.018), (tt - 0.012, 0.030 + 0.008 * rg), (tt - 0.036, 0.018)]
        for k in range(1, 6):
            t = (tt - 0.036) * (1 - k / 5.6) + 0.045 * k / 5.6
            prof.append((t, 0.014 + 0.05 * rg * math.sin(math.pi * min(1, (k + 0.6) / 4.8)) ** 0.7 + 0.012 * (k / 5) ** 2))
        for i, (t, dr) in enumerate(prof):
            w = _wbody(t)
            jz = rng.uniform(-0.006, 0.006)
            col.append(P.vert(surf(th, t + jz, dr + rng.uniform(-0.005, 0.005)), w, col=(min(1, t / 0.36), 0, rng.random())))
        base = surf(th, 0.03)
        rb = math.hypot(base.x, base.y)
        for z, f in ((0.036, 0.5), (0.027, 0.86), (0.012, 1.0), (0.0, 0.97)):
            r = rb + (max(pr, rb + 0.03) - rb) * f + rng.uniform(-0.006, 0.006)
            col.append(P.vert((r * math.cos(th), r * math.sin(th) * 1.03, z + (0.006 * rg if z > 0.02 else 0)), "base", col=(0.05, 0, rng.random())))
        rows.append(col)
    nr = len(rows[0])
    for i in range(nr - 1):
        P.band([rows[j][i] for j in range(NK)][::-1], [rows[j][i + 1] for j in range(NK)][::-1], 0, par=i)
    # a few fat drops sliding down the body above the skirt
    for th, t, s in ((0.62, 0.40, 0.03), (-1.2, 0.37, 0.026), (2.0, 0.41, 0.032), (-2.6, 0.43, 0.026), (1.35, 0.36, 0.02)):
        c = surf(th, t, 0.004)
        u, v, n = _frame(surf_n(th, t))
        blob(P, c, (u * s * 0.8, n * s * 0.55, v * s * 1.5), _wbody(t), 0, 6, 3, rng=rng, jit=0.05, col=(0.9, 0, 0.5))
    return P


# ------------------------------------------------------------------ crown --
CROWN_Z = 0.892


def _crown(rng):
    P = Part()
    NCOL, NP = 60, 5
    zc = CROWN_Z
    rc = _hermite(_PROF, zc) * 1.05 + 0.012
    cx = _lean(zc)
    jc = round(CRACK_TH / TAU * NCOL)
    tilt = Matrix.Rotation(math.radians(8), 3, 'X') @ Matrix.Rotation(math.radians(5), 3, 'Y')
    piv = Vector((cx, 0, zc + 0.04))

    def corrupt(p):
        return piv + tilt @ (Vector(p) - piv) + Vector((0, -0.012, -0.006))
    # profile rows: (radial offset, z, frac-of-point).  Outer wall bottom -> tip -> inner wall -> bottom
    band = [(-0.014, 0.0), (0.012, 0.0), (0.021, 0.008), (0.021, 0.021), (0.009, 0.027), (0.007, 0.058), (0.017, 0.064),
            (0.017, 0.077), (0.007, 0.083)]
    NB = len(band)
    prof = [(dr, z, 0.0) for dr, z in band] + [(0.007, 0.083, f) for f in (0.34, 0.68, 1.0)] + [(-0.012, 0.083, 1.0), (-0.012, 0.083, 0.0)]
    NR = len(prof)
    snapped = 1                                  # the point at 72 deg has its tip snapped off while corrupted

    def tri_w(th):
        x = (th / (TAU / NP)) % 1.0
        return 1 - 2 * abs(x - 0.5) if True else 0

    def point(th):
        x = (th / (TAU / NP) + 0.5) % 1.0        # 0.5 at a point centre
        k = 1 - 2 * abs(x - 0.5)
        return 0.014 + 0.108 * k ** 1.25, int(((th / (TAU / NP) + 0.5) % NP)), k

    def pos(th, i, broken=False):
        dr, z, f = prof[i]
        ph, pidx, k = point(th)
        if broken and pidx == snapped and f > 0:
            f = min(f, 0.56 + 0.13 * math.sin(th * 23))
        zz = z + f * ph
        flare = 1 + 1.15 * zz + 0.9 * max(0, zz - 0.083) * k
        r = rc * flare + dr
        return Vector((cx + r * math.cos(th), r * math.sin(th), zc + zz))
    cols = []
    for j in range(NCOL + 1):                    # column jc is duplicated (the crack)
        jj = j if j <= jc else j - 1
        dup = (j == jc + 1)
        th = TAU * jj / NCOL
        col = []
        for i in range(NR):
            ph = pos(th + (math.radians(-0.2 if dup else 0.2) if jj == jc else 0.0), i)   # healed: halves overlap a hair, no gap
            zf = prof[i][1] + prof[i][2] * 0.02
            zig = math.radians(2.3) * math.sin(zf * 95 + 0.6)
            gap = math.radians(3.4 + 44 * zf)
            dth = 0.0
            if jj == jc:
                dth = zig + (gap / 2 if dup else -gap / 2)
            elif abs(jj - jc) <= 2:
                dth = (0.55 if abs(jj - jc) == 1 else 0.25) * (zig + (gap / 2 if jj > jc else -gap / 2))
            pc = pos(th + dth, i, broken=True)
            sag = math.exp(-((jj - jc - 3.5) / 3.0) ** 2) if (jj > jc or dup) else 0.0   # the far lip of the crack sags outward
            pc += Vector((math.cos(th), math.sin(th), -0.5)) * 0.012 * sag * (0.3 + prof[i][1] * 8)
            col.append(P.vert(corrupt(pc), "crown", ph, (0.5, 0, rng.random())))
        cols.append(col)
    NCc = NCOL + 1
    for j in range(NCc):
        if j == jc:
            continue                             # no faces across the crack
        k = (j + 1) % NCc
        for i in range(NR):
            i2 = (i + 1) % NR
            P.quad(cols[j][i], cols[k][i], cols[k][i2], cols[j][i2], 0, flip=(i + j) % 2 == 1)
    # caps on the two crack faces + the seam of grey fog between them
    for side in (jc, jc + 1):
        ids = cols[side]
        pr_ = []
        for i in range(1, NB + 3):              # a strip across the wall thickness (the profile is not star-shaped)
            dr, z, f = prof[i]
            a_, b_, w_ = (ids[NR - 1], ids[NR - 2], f) if i >= NB else (ids[0], ids[NR - 1], z / 0.083)
            pr_.append(P.vert(Vector(P.v[a_]).lerp(Vector(P.v[b_]), w_), "crown", Vector(P.h[a_]).lerp(Vector(P.h[b_]), w_)))
        for k in range(len(pr_) - 1):
            P.quad(ids[1 + k], ids[2 + k], pr_[k + 1], pr_[k], 0)
    seam = []
    hide = Vector(P.h[cols[jc][3]]) + Vector((-math.cos(CRACK_TH), -math.sin(CRACK_TH), 0)) * 0.012   # inside the wall
    for i in list(range(1, NB + 3)):
        a_c, b_c = Vector(P.v[cols[jc][i]]), Vector(P.v[cols[jc + 1][i]])
        inw = Vector((-math.cos(CRACK_TH), -math.sin(CRACK_TH), 0)) * 0.008
        seam.append((P.vert(a_c + (a_c - b_c) * 0.15 + inw, "crown", hide, (0, 0, 0)),
                     P.vert(b_c + (b_c - a_c) * 0.15 + inw, "crown", hide, (0, 0, 0))))
    for i in range(len(seam) - 1):
        P.quad(seam[i][0], seam[i][1], seam[i + 1][1], seam[i + 1][0], 3, sm=True)
    # fog wisps leaking from the crack (collapse into the wall when healed)
    crack_top = Vector(P.v[cols[jc][NB + 1]])
    out = Vector((math.cos(CRACK_TH), math.sin(CRACK_TH), 0))
    for off, s in (((0.004, 0.012, 0.035), 0.030), ((0.012, -0.012, 0.085), 0.030),
                   ((0.006, 0.02, 0.135), 0.022), ((0.02, -0.02, 0.175), 0.015), ((0.03, 0.04, 0.02), 0.014),
                   ((-0.002, 0.012, -0.125), 0.026), ((0.0, -0.014, -0.158), 0.019), ((0.012, 0.035, -0.11), 0.014)):
        c = crack_top + out * off[0] * 2 + Vector((0, off[1], off[2]))
        blob(P, c, ((s, 0, 0), (0, s, 0), (0, 0, s * 1.5)), "crown", 4, 6, 3, hc=hide, hs=0.0, rng=rng, jit=0.12, sm=True)
    # snapped-off tip lying askew in the crown notch?  no: finials + gems
    for p in range(NP):
        th = TAU * p / NP
        tip = pos(th, NB + 2)
        tip_c = corrupt(pos(th, NB + 2, broken=True))
        hs = 1.0
        c_c, c_h = tip_c + Vector((0, 0, 0.012)), tip + Vector((0, 0, 0.012))
        s = 0.017
        if p == snapped:                          # finial is gone while corrupted (basis) and regrows healed
            _blob_keyed(P, c_c - Vector((0, 0, 0.02)), c_h, s, 0.0, 1.0, rng)
        else:
            _blob_keyed(P, c_c, c_h, s, 1.0, 1.0, rng)
        # gem in a bezel on the band under each point
        big = (p == 0)
        g = 0.027 if big else 0.019
        mat = 5 if big else (1 if p % 2 else 2)
        ctr = pos(th, 5) * 0.5 + pos(th, 4) * 0.5
        n = Vector((math.cos(th), math.sin(th), 0.25)).normalized()
        u, v, n = _frame(n)
        ng = 4 if big else 8
        rot = 0 if big else TAU / 16

        def gring(r, lift, vs=1.0):
            ids = []
            for k in range(ng):
                a = TAU * k / ng + rot
                p_h = ctr + (u * math.cos(a) * r + v * math.sin(a) * r * vs) + n * lift
                ids.append(P.vert(corrupt(p_h), "crown", p_h, (0.5, 0, rng.random())))
            return ids
        vs = 1.5 if big else 1.15
        b0, b1 = gring(g * 1.45, -0.004, vs), gring(g * 1.3, 0.008, vs)
        b2 = gring(g * 1.05, 0.008, vs)
        g1, g2 = gring(g * 1.0, 0.007, vs), gring(g * 0.5, 0.016, vs)
        P.band(b0, b1, 0)
        P.band(b1, b2, 0)
        P.band(g1, g2, mat)
        ch = ctr + n * 0.017
        P.fan(g2, P.vert(corrupt(ch), "crown", ch), mat)
    # pearls along the lower rim between gems
    for k in range(NCOL // 3):
        th = TAU * (k + 0.5) / (NCOL // 3)
        ph = pos(th, 3) + Vector((math.cos(th), math.sin(th), 0)) * 0.004 + Vector((0, 0, -0.006))
        _blob_keyed(P, corrupt(ph), ph, 0.0085, 1.0, 1.0, rng, nseg=5, nring=2)
    return P


def _blob_keyed(P, c_c, c_h, s, k_c, k_h, rng, nseg=6, nring=3):
    """Small gold ball whose corrupt / healed centre and size differ."""
    start = len(P.v)
    blob(P, c_h, ((s, 0, 0), (0, s, 0), (0, 0, s)), "crown", 0, nseg, nring, rng=rng, jit=0.04)
    for i in range(start, len(P.v)):
        d = Vector(P.h[i]) - Vector(c_h)
        P.v[i] = tuple(Vector(c_c) + d * k_c)
        P.h[i] = tuple(Vector(c_h) + d * k_h)


# ------------------------------------------------------------------- face --
EYE_T, EYE_TH, EYE_R = 0.735, 0.385, 0.082


def eye_centre(s):
    p = surf(s * EYE_TH, EYE_T)
    n = surf_n(s * EYE_TH, EYE_T)
    return p - n * 0.046


def eye_axis(s):
    return Vector((math.cos(s * 0.12), math.sin(s * 0.12), 0.03)).normalized()


def brow_centre(s):
    return surf(s * EYE_TH, 0.835)


def _face(rng):
    P = Part()
    for s, sfx in ((1, ".L"), (-1, ".R")):
        c = eye_centre(s)
        a = eye_axis(s)
        hgv = Vector((0, 0, 1)).cross(a).normalized()          # hinge (+Y-ish)
        up = a.cross(hgv)
        R = EYE_R
        NS = 16
        eb = "eye" + sfx
        # eyeball: rings around the gaze axis (pupil, iris, sclera)
        ring_c = [(6, 15), (22, 22), (25, 25), (45, 45), (70, 70), (95, 95), (118, 118)]
        ring_h = [(21, 22), (35, 35), (38, 38), (48, 48), (70, 70), (95, 95), (118, 118)]
        rings = []
        for (hc_, vc_), (hh_, vh_) in zip(ring_c, ring_h):
            ring = []
            for k in range(NS):
                ang = TAU * k / NS

                def sp(hd, vd):
                    x, y = math.radians(hd) * math.cos(ang), math.radians(vd) * math.sin(ang)
                    phi = math.hypot(x, y)
                    d = a * math.cos(phi) + (hgv * x + up * y) / max(phi, 1e-6) * math.sin(phi)
                    return c + d * R
                ring.append(P.vert(sp(hc_, vc_), eb, sp(hh_, vh_)))
            rings.append(ring)
        P.fan(rings[0], P.vert(c + a * R, eb), 2, sm=True)
        for i, m in enumerate((1, 0, 0, 0, 0, 0)):
            P.band(rings[i], rings[i + 1], m, sm=True)
        # catch lights (stay put on the head)
        for du, dv, r_c, r_h in ((0.34, 0.42, 0.010, 0.019), (-0.30, -0.26, 0.0, 0.009)):
            d = (a + hgv * du + up * dv).normalized()
            cc = c + d * R * 1.025
            hu, hv, _ = _frame(d)
            ids = [P.vert(cc + (hu * math.cos(TAU * k / 6) + hv * math.sin(TAU * k / 6)) * r_c, "head",
                          cc + (hu * math.cos(TAU * k / 6) + hv * math.sin(TAU * k / 6)) * r_h) for k in range(6)]
            P.fan(ids, P.vert(cc + d * 0.002, "head"), 3, sm=True)
        # lids: shells hinged on the horizontal axis through the eye
        RL = R * 1.09
        NB_ = 9

        def lidpt(alpha, beta, rr):
            return c + (hgv * math.sin(beta) + (a * math.cos(alpha) + up * math.sin(alpha)) * math.cos(beta)) * rr
        for upper in (True, False):
            rows = []
            for i in range(6):
                row = []
                for k in range(NB_):
                    beta = math.radians(-84 + 168 * k / (NB_ - 1))
                    inn = -math.sin(beta) * s
                    mid = math.cos(beta)
                    if upper:
                        e_c = math.radians(34 - 17 * inn)
                        e_h = math.radians(56 + 6 * mid)
                        far = math.radians(150)
                    else:
                        e_c = math.radians(-42 + 3 * inn)
                        e_h = math.radians(-36 + 9 * mid)
                        far = math.radians(-150)
                    f = max(0, i - 1) / 4
                    rr = R * 1.005 if i == 0 else RL * (1 + 0.012 * rng.uniform(-1, 1))
                    w = ("lid" + sfx) if upper else "head"
                    tcol = (0.74 + (0.06 if upper else -0.06), 0.0, rng.random())
                    row.append(P.vert(lidpt(e_c + (far - e_c) * f, beta, rr), w, lidpt(e_h + (far - e_h) * f, beta, rr), tcol))
                rows.append(row)
            for i in range(5):
                P.band(rows[i], rows[i + 1], 4, closed=False, par=i)
        # brow: a heavy faceted ridge sitting proud of the skin
        bb = "brow" + sfx
        sec = [(-0.35, -0.5), (0.7, -0.5), (1.0, -0.12), (1.0, 0.22), (0.6, 0.5), (-0.35, 0.5)]
        NSt = 7
        rings = []
        for st in range(NSt):
            x = st / (NSt - 1)                    # 0 inner .. 1 outer
            th = s * (EYE_TH + (-0.30 + 0.60 * x))
            t_c = 0.798 + 0.062 * x - 0.018 * math.sin(math.pi * x)
            t_h = 0.850 + 0.022 * math.sin(math.pi * x) - 0.012 * x
            env = 0.45 + 0.55 * math.sin(math.pi * (0.1 + 0.8 * x)) ** 0.8
            sz_c = (0.058 * env * (1.15 - 0.3 * x), 0.060 * env * (1.2 - 0.35 * x))
            sz_h = (0.032 * env, 0.030 * env)
            ring = []
            for o, h in sec:
                def bp(t, sz):
                    n = surf_n(th, t)
                    u, v, n = _frame(n)
                    return surf(th, t) + n * (o * sz[0]) + v * (h * sz[1])
                ring.append(P.vert(bp(t_c, sz_c), bb, bp(t_h, sz_h), (0.3, 0, rng.random())))
            rings.append(ring)
        for i in range(NSt - 1):
            P.band(rings[i], rings[i + 1], 5, par=i)
        for ring in (rings[0][::-1], rings[-1]):
            cc = sum((Vector(P.v[k]) for k in ring), Vector()) / 6
            chh = sum((Vector(P.h[k]) for k in ring), Vector()) / 6
            P.fan(ring, P.vert(cc, bb, chh, (0.3, 0, 0.5)), 5)
    return P


# -------------------------------------------------------------- materials --
class _MB:
    def __init__(self, name, grp):
        self.mat = bpy.data.materials.new(name)
        self.mat.use_nodes = True
        self.nt = self.mat.node_tree
        self.b = self.nt.nodes["Principled BSDF"]
        g = self.nt.nodes.new("ShaderNodeGroup")
        g.node_tree = grp
        self.heal = g.outputs[0]

    def _set(self, sock, v):
        if hasattr(v, "is_linked"):
            self.nt.links.new(v, sock)
        elif isinstance(v, (int, float)):
            sock.default_value = v
        else:
            sock.default_value = (*v, 1) if (len(v) == 3 and len(sock.default_value) == 4) else v

    def mixc(self, a, b, fac=None):
        n = self.nt.nodes.new("ShaderNodeMix")
        n.data_type = "RGBA"
        self._set(n.inputs[0], self.heal if fac is None else fac)
        self._set(n.inputs[6], a)
        self._set(n.inputs[7], b)
        return n.outputs[2]

    def mixf(self, a, b, fac=None):
        n = self.nt.nodes.new("ShaderNodeMix")
        n.data_type = "FLOAT"
        self._set(n.inputs[0], self.heal if fac is None else fac)
        self._set(n.inputs[2], a)
        self._set(n.inputs[3], b)
        return n.outputs[0]

    def math(self, op, a, b=0.0):
        n = self.nt.nodes.new("ShaderNodeMath")
        n.operation = op
        self._set(n.inputs[0], a)
        self._set(n.inputs[1], b)
        return n.outputs[0]

    def out(self, **kw):
        for k, v in kw.items():
            self._set(self.b.inputs[k.replace("_", " ")], v)
        return self.mat


def _state_group(name):
    g = bpy.data.node_groups.new(name, "ShaderNodeTree")
    g.interface.new_socket("heal", in_out="OUTPUT", socket_type="NodeSocketFloat")
    v = g.nodes.new("ShaderNodeValue")
    v.name = "heal"
    o = g.nodes.new("NodeGroupOutput")
    g.links.new(v.outputs[0], o.inputs[0])
    return g


def _slime(name, grp, dark_c, light_c, dark_h, light_h, rough=0.3, fog=True, glow=0.5, coat=0.3, sss=0.0):
    M = _MB(name, grp)
    at = M.nt.nodes.new("ShaderNodeAttribute")
    at.attribute_name = "sk"
    sp = M.nt.nodes.new("ShaderNodeSeparateColor")
    M.nt.links.new(at.outputs["Color"], sp.inputs[0])
    fv = M.nt.nodes.new("ShaderNodeAttribute")
    fv.attribute_name = "fv"
    t = sp.outputs[0]
    # healing is a wipe that washes down from the mended crown, not a grey cross-fade:
    # local = smoothstep(edge - .15, edge + .15, height) with edge = 1.15 - 1.3 * heal
    mr = M.nt.nodes.new("ShaderNodeMapRange")
    mr.interpolation_type = "SMOOTHSTEP"
    M.nt.links.new(sp.outputs[2], mr.inputs["Value"])
    lo_ = M.math("SUBTRACT", 1.0, M.math("MULTIPLY", M.heal, 1.3))
    M._set(mr.inputs["From Min"], lo_)
    M._set(mr.inputs["From Max"], M.math("ADD", lo_, 0.3))
    M.local = mr.outputs["Result"]
    col = M.mixc(M.mixc(dark_c, light_c, t), M.mixc(dark_h, light_h, t), M.local)
    hsv = M.nt.nodes.new("ShaderNodeHueSaturation")
    M._set(hsv.inputs["Value"], M.math("ADD", M.math("MULTIPLY", fv.outputs["Fac"], 0.30), 0.84))
    M.nt.links.new(col, hsv.inputs["Color"])
    col = hsv.outputs["Color"]
    r = rough
    if fog:
        ff = M.math("MULTIPLY", sp.outputs[1], M.math("SUBTRACT", 1.0, M.local))
        col = M.mixc(col, (0.27, 0.27, 0.32), M.math("MULTIPLY", ff, 0.9))
        r = M.mixf(rough, 0.8, ff)
    lw = M.nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs[0].default_value = 0.3
    es = M.math("ADD", M.math("MULTIPLY", lw.outputs["Facing"], glow * 0.5), 0.04)
    return M.out(Base_Color=col, Roughness=r, Emission_Color=col, Emission_Strength=es, Coat_Weight=coat, Coat_Roughness=0.2,
                 Subsurface_Weight=sss, Subsurface_Scale=0.35, Subsurface_Radius=(1.0, 1.0, 1.0))


def _materials(name, grp, sss=0.0):
    def simple(nm, c0, c1, rough=0.5, metal=0.0, e0=0.0, e1=0.0, ec0=None, ec1=None):
        M = _MB(name + "_" + nm, grp)
        col = M.mixc(c0, c1)
        kw = dict(Base_Color=col, Roughness=rough, Metallic=metal)
        if e0 or e1:
            kw["Emission_Color"] = M.mixc(ec0 or c0, ec1 or c1)
            kw["Emission_Strength"] = M.mixf(e0, e1)
        return M.out(**kw)
    m = {}
    m["body"] = _slime(name + "_body", grp, (0.12, 0.03, 0.28), (0.40, 0.16, 0.70), (0.03, 0.36, 0.05), (0.24, 0.80, 0.12), rough=0.26, sss=sss)
    m["ooze"] = _slime(name + "_ooze", grp, (0.10, 0.50, 0.04), (0.40, 0.88, 0.12), (0.55, 0.70, 0.05), (0.88, 0.95, 0.30),
                       rough=0.22, fog=False, glow=0.7, sss=sss)
    m["brow"] = _slime(name + "_brow", grp, (0.10, 0.02, 0.22), (0.22, 0.07, 0.42), (0.03, 0.30, 0.08), (0.08, 0.48, 0.12),
                       rough=0.5, fog=False, glow=0.15, coat=0.0, sss=0.0)
    m["mouth"] = simple("mouth", (0.035, 0.006, 0.05), (0.012, 0.07, 0.035), 0.6)
    m["tongue"] = simple("tongue", (0.62, 0.16, 0.42), (0.95, 0.38, 0.42), 0.45)
    m["tooth"] = simple("tooth", (0.80, 0.86, 0.62), (0.97, 0.97, 0.90), 0.45)
    # crown
    M = _MB(name + "_gold", grp)
    m["gold"] = M.out(Base_Color=M.mixc((0.62, 0.42, 0.13), (1.0, 0.74, 0.22)), Metallic=1.0, Roughness=M.mixf(0.46, 0.27))
    m["gem_r"] = simple("gem_red", (0.35, 0.03, 0.07), (0.9, 0.05, 0.12), 0.12, e0=0.1, e1=0.6)
    m["gem_b"] = simple("gem_blue", (0.05, 0.10, 0.35), (0.08, 0.30, 0.95), 0.12, e0=0.1, e1=0.6)
    m["gem_heart"] = simple("gem_heart", (0.22, 0.22, 0.26), (0.15, 0.95, 0.45), 0.12, e0=0.05, e1=1.6)
    M = _MB(name + "_fogseam", grp)
    inv = M.math("SUBTRACT", 1.0, M.heal)
    m["seam"] = M.out(Base_Color=(0.2, 0.21, 0.25), Roughness=0.9, Emission_Color=(0.36, 0.38, 0.47),
                      Emission_Strength=M.math("MULTIPLY", inv, 1.0))
    M = _MB(name + "_fogwisp", grp)
    m["wisp"] = M.out(Base_Color=(0.30, 0.31, 0.36), Roughness=0.95, Emission_Color=(0.40, 0.42, 0.52), Emission_Strength=0.25,
                      Alpha=M.math("MULTIPLY", inv, 0.72))
    # eyes
    m["sclera"] = simple("sclera", (0.50, 0.95, 0.22), (0.96, 0.98, 0.93), 0.3, e0=1.7, e1=0.0, ec0=(0.45, 1.0, 0.2), ec1=(1, 1, 1))
    m["iris"] = simple("iris", (0.05, 0.36, 0.05), (0.10, 0.72, 0.20), 0.3, e0=0.1, e1=0.5)
    m["pupil"] = simple("pupil", (0.01, 0.03, 0.01), (0.012, 0.03, 0.02), 0.25)
    M = _MB(name + "_glint", grp)
    m["glint"] = M.out(Base_Color=(1, 1, 1), Roughness=0.5, Emission_Color=(1, 1, 1), Emission_Strength=M.mixf(1.5, 4.0))
    return m


# -------------------------------------------------------------- assembly --
def _to_object(name, P, mats, arm, S, coll, rng):
    me = bpy.data.meshes.new(name)
    V = np.array(P.v, dtype=np.float64) * S
    H = np.array(P.h, dtype=np.float64) * S
    me.from_pydata(V.tolist(), [], P.f)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(me)
    bm.free()
    me.polygons.foreach_set("material_index", P.m)
    me.polygons.foreach_set("use_smooth", P.sm)
    for m in mats:
        me.materials.append(m)
    ca = me.color_attributes.new("sk", "FLOAT_COLOR", "POINT")
    # sk = (shade gradient, fog stain, height 0..1 used by the healing wipe)
    ca.data.foreach_set("color", np.array([(c[0], c[1], min(1.0, max(0.0, v[2])), 1.0) for c, v in zip(P.c, P.v)], dtype=np.float32).ravel())
    fa = me.attributes.new("fv", "FLOAT", "FACE")
    fa.data.foreach_set("value", [rng.random() for _ in P.f])
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    ob.parent = arm
    acc = {}
    for i, w in enumerate(P.w):
        tot = sum(w.values()) or 1.0
        for b, x in w.items():
            acc.setdefault(b, {}).setdefault(round(x / tot, 3), []).append(i)
    for b, d in acc.items():
        vg = ob.vertex_groups.new(name=b)
        for x, idx in d.items():
            if x > 0:
                vg.add(idx, x, "REPLACE")
    ob.shape_key_add(name="Basis")
    k = ob.shape_key_add(name="healed")
    k.data.foreach_set("co", H.astype(np.float32).ravel())
    k.value = 0.0
    md = ob.modifiers.new("Armature", "ARMATURE")
    md.object = arm
    me.update()
    return ob


def skeleton():
    """{bone: (head, tail, parent)} in design units."""
    B = {
        "root": ((0, 0, 0), (0, 0, 0.10), None),
        "base": ((0, 0, 0.0), (0, 0, 0.24), "root"),          # scale this for squash / stretch
        "belly": ((0, 0, 0.24), (0.005, 0, 0.47), "base"),
        "chest": ((0.005, 0, 0.47), (0.02, 0, 0.66), "belly"),
        "head": ((0.02, 0, 0.66), (0.035, 0, 0.90), "chest"),
        "crown": ((0.035, 0, 0.90), (0.035, 0, 1.06), "head"),
        "jaw": ((0.08, 0, 0.60), (0.36, 0, 0.53), "head"),
    }
    for s, sfx in ((1, ".L"), (-1, ".R")):
        c, a = eye_centre(s), eye_axis(s)
        B["eye" + sfx] = (tuple(c), tuple(c + a * 0.11), "head")
        B["lid" + sfx] = (tuple(c), tuple(c + a * 0.13), "head")
        bc = brow_centre(s)
        B["brow" + sfx] = (tuple(bc), tuple(bc + surf_n(s * EYE_TH, 0.835) * 0.09), "head")
        p = arm_points(s)
        B["arm1" + sfx] = (tuple(p[1] - Vector((0.02, s * 0.06, 0))), tuple(p[2]), "chest")
        B["arm2" + sfx] = (tuple(p[2]), tuple(p[3]), "arm1" + sfx)
        B["hand" + sfx] = (tuple(p[3]), tuple(p[4] + (p[4] - p[3]).normalized() * 0.07), "arm2" + sfx)
    return B


def build_slime_king(name="SlimeKing", location=(0, 0, 0), height=HEIGHT, state="corrupt", collection=None, seed=7,
                     facing=0.0, subsurface=0.0):
    """Build the Slime King.  Returns a rig dict:
        root / arm   the armature object (move, rotate, scale this to place him)
        objects      {"body","arms","skirt","crown","face"} mesh objects
        scale        metres per design unit; height = metres to the crown finials
    He faces +X rotated by `facing` radians about Z.  subsurface=0.45 gives a gooier, more translucent slime for
    hero close-ups at roughly twice the render cost (off by default)."""
    coll = collection or bpy.context.scene.collection
    S = height / TOP
    rng = random.Random(seed)
    data = bpy.data.armatures.new(name + "_rig")
    arm = bpy.data.objects.new(name, data)
    coll.objects.link(arm)
    data.display_type = "STICK"
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    for bn, (h, t, par) in skeleton().items():
        eb = data.edit_bones.new(bn)
        eb.head, eb.tail = Vector(h) * S, Vector(t) * S
        if par:
            eb.parent = data.edit_bones[par]
        eb.align_roll(Vector((1, 0, 0)) if abs((eb.tail - eb.head).normalized().x) < 0.9 else Vector((0, 0, 1)))
    bpy.ops.object.mode_set(mode="OBJECT")
    for pb in arm.pose.bones:
        pb.rotation_mode = "QUATERNION"
    grp = _state_group(name + "_state")
    m = _materials(name, grp, subsurface)
    objs = {
        "body": _to_object(name + "_body", _body(rng), [m["body"], m["ooze"], m["mouth"], m["tongue"], m["tooth"]], arm, S, coll, rng),
        "arms": _to_object(name + "_arms", _arms(rng), [m["body"]], arm, S, coll, rng),
        "skirt": _to_object(name + "_skirt", _skirt(rng), [m["ooze"]], arm, S, coll, rng),
        "crown": _to_object(name + "_crown", _crown(rng), [m["gold"], m["gem_r"], m["gem_b"], m["seam"], m["wisp"], m["gem_heart"]],
                            arm, S, coll, rng),
        "face": _to_object(name + "_face", _face(rng), [m["sclera"], m["iris"], m["pupil"], m["glint"], m["body"], m["brow"]],
                           arm, S, coll, rng),
    }
    arm.location = location
    arm.rotation_euler = (0, 0, facing)
    arm["sk_state_group"] = grp.name
    arm["sk_scale"] = S
    arm["sk_heal"] = 0.0
    rig = dict(kind="slime_king", root=arm, arm=arm, objects=objs, body=objs["body"], x0=location[0], sc=1.0,
                state_group=grp, materials=m, scale=S, height=height, name=name)
    set_state(rig, state, 1.0)
    return rig


def _parts(rig):
    arm = rig["root"] if isinstance(rig, dict) else rig
    grp = bpy.data.node_groups[arm["sk_state_group"]]
    return arm, grp, [o for o in arm.children if o.type == "MESH"]


def set_state(rig, state="corrupt", blend=1.0, frame=None):
    """One call switches the whole look.  state 'corrupt' | 'healed', blend 0..1 = how far towards that state
    (set_state(rig, 'healed', 0.5) is half healed).  Pass frame= to keyframe it (colour, crown, eyes, brow, fog)."""
    if state not in ("corrupt", "healed"):
        raise ValueError("state must be 'corrupt' or 'healed'")
    blend = min(1.0, max(0.0, float(blend)))
    heal = blend if state == "healed" else 1.0 - blend
    arm, grp, meshes = _parts(rig)
    sock = grp.nodes["heal"].outputs[0]
    sock.default_value = heal
    arm["sk_heal"] = heal
    if frame is not None:
        sock.keyframe_insert("default_value", frame=frame)
    for ob in meshes:
        keys = ob.data.shape_keys
        if keys and "healed" in keys.key_blocks:
            kb = keys.key_blocks["healed"]
            kb.value = heal
            if frame is not None:
                kb.keyframe_insert("value", frame=frame)
    return heal


def _turn(pb, axis, angle):
    """Rotate a pose bone about an armature-space axis (X fwd, Y his left, Z up)."""
    m = pb.bone.matrix_local.to_3x3()
    q = Quaternion(m.inverted() @ Vector(axis), angle)
    pb.rotation_quaternion = q @ pb.rotation_quaternion


def pose(rig, squash=0.0, lean_fwd=0.0, lean_side=0.0, twist=0.0, jaw=0.0, look=(0.0, 0.0), blink=0.0,
         brow=(0.0, 0.0), arm_l=(0.0, 0.0, 0.0), arm_r=(0.0, 0.0, 0.0), crown_tilt=0.0, frame=None):
    """Set the whole pose from a few numbers (everything is absolute, 0 = rest).
    squash  +0.3 squashed / -0.3 stretched, volume preserving     lean_fwd, lean_side, twist  radians over the spine
    jaw 0..1 open     look (yaw, pitch) radians     blink 0..1     brow (raise, anger) per unit, both brows
    arm_l / arm_r  (raise, forward, curl) radians     crown_tilt radians."""
    arm = rig["root"] if isinstance(rig, dict) else rig
    pbs = arm.pose.bones
    for pb in pbs:
        pb.rotation_quaternion = Quaternion()
        pb.scale = (1, 1, 1)
        pb.location = (0, 0, 0)
    k = 1.0 - squash
    w = 1.0 / math.sqrt(max(k, 0.05))
    pbs["base"].scale = (w, k, w)
    for bn, f in (("belly", 0.3), ("chest", 0.35), ("head", 0.35)):
        _turn(pbs[bn], (0, 1, 0), lean_fwd * f)
        _turn(pbs[bn], (1, 0, 0), lean_side * f)
        _turn(pbs[bn], (0, 0, 1), twist * f)
    _turn(pbs["jaw"], (0, 1, 0), jaw * 0.42)
    _turn(pbs["crown"], (1, 0, 0), crown_tilt)
    for s, sfx, av in ((1, ".L", arm_l), (-1, ".R", arm_r)):
        _turn(pbs["eye" + sfx], (0, 0, 1), look[0])
        _turn(pbs["eye" + sfx], (0, 1, 0), -look[1])
        _turn(pbs["lid" + sfx], (0, 1, 0), blink * 0.62)
        pbs["brow" + sfx].location = (0, 0, 0)
        _turn(pbs["brow" + sfx], (1, 0, 0), -s * brow[1] * 0.35)
        bq = pbs["brow" + sfx].bone.matrix_local.to_3x3().inverted() @ Vector((0, 0, brow[0] * 0.03 * arm["sk_scale"]))
        pbs["brow" + sfx].location = bq
        _turn(pbs["arm1" + sfx], (1, 0, 0), -s * av[0])
        _turn(pbs["arm1" + sfx], (0, 0, 1), s * av[1])
        _turn(pbs["arm2" + sfx], (1, 0, 0), -s * av[2] * 0.6)
        _turn(pbs["hand" + sfx], (1, 0, 0), -s * av[2] * 0.4)
    if frame is not None:
        for pb in pbs:
            pb.keyframe_insert("rotation_quaternion", frame=frame)
            pb.keyframe_insert("scale", frame=frame)
            pb.keyframe_insert("location", frame=frame)
