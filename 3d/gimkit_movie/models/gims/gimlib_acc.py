"""Accessory library for gims.

Every builder is `fn(ctx, **params) -> [part, ...]` and is registered in REGISTRY under the
name used in a spec:  {"kind": "toque", "yaw": 0.3}.

A part is a dict:
    name     unique part name (object becomes <Gim>_<name>)
    md       gimlib_geo.MeshData in body space (origin = body centre, +X forward, +Z up)
    mats     list of materials (slot order = material indices used in md)
    pivot    body-space point that becomes the object origin (the natural hinge), or None
    parent   name of another part to parent to (e.g. the puff of the toque rides on its band)
    jiggle   None, or {"length": tip distance from the pivot, "amount": 0..1, "dir": rest
             direction of the tip from the pivot} -> listed in gim.jiggle for overlap animation

Modelling rules followed throughout: every strip of cloth is generated on the body surface
(Surf.band / Surf.wrap) so it hugs it exactly; every shell has real thickness with turned
edges; hats have a rim that follows the head; nothing is a bare primitive.
"""
import math
import numpy as np

import gimlib_geo as G
import gimlib_mats as MT
from gimlib_geo import TAU, unit, smoothstep, lerp, bump, angdiff

REGISTRY = {}


def register(fn):
    REGISTRY[fn.__name__] = fn
    return fn


def part(name, md, mats, pivot=None, parent=None, jiggle=None, sharp=40.0, shape_keys=None):
    return {"name": name, "md": md, "mats": list(mats), "pivot": None if pivot is None else tuple(float(x) for x in pivot),
            "parent": parent, "jiggle": jiggle, "sharp": sharp, "shape_keys": shape_keys}


class Ctx:
    """What a builder knows about the gim it is dressing."""

    def __init__(self, surf, tpl, spec):
        self.surf = surf
        self.t = tpl
        self.spec = spec
        es = spec.get("eyes", {})
        sc = es.get("scale", 1.0)
        self.eye_dy = tpl.eye_dy * es.get("spacing", 1.0)
        self.eye_z = tpl.eye_z + es.get("z", 0.0)
        self.eye_a = float(np.abs(tpl.eye_outline[:, 0]).max()) * sc      # half width
        self.eye_b = float(np.abs(tpl.eye_outline[:, 1]).max()) * sc      # half height
        self.body_col = spec.get("body", "#3fb8a6")

    def eye_centre(self, sgn):
        return self.surf.front(np.array([sgn * self.eye_dy]), np.array([self.eye_z]))[0]

    def top(self, fwd=0.0, side=0.0):
        return self.surf.drop(np.array([fwd]), np.array([side]))[0]

    def feet_clear(self, P, margin=0.004):
        """Push body-space points out of the (rest pose) feet so low bands drape over them."""
        P = np.array(P, dtype=float)
        sh = P.shape
        Q = P.reshape(-1, 3).copy()
        for (zs, cx, cy, rx, ry) in self.t.foot_prof:
            z = Q[:, 2]
            inside_z = (z > zs[0] - margin) & (z < zs[-1] + margin)
            fx = np.interp(z, zs, cx)
            fy = np.interp(z, zs, cy)
            ax = np.interp(z, zs, rx) + margin
            ay = np.interp(z, zs, ry) + margin
            q = np.sqrt(((Q[:, 0] - fx) / ax) ** 2 + ((Q[:, 1] - fy) / ay) ** 2)
            hit = inside_z & (q < 1.0)
            k = 1.0 / np.maximum(q, 0.05)
            Q[:, 0] = np.where(hit, fx + (Q[:, 0] - fx) * k, Q[:, 0])
            Q[:, 1] = np.where(hit, fy + (Q[:, 1] - fy) * k, Q[:, 1])
        return Q.reshape(sh)


# ----------------------------------------------------------------------------- shared helpers
def hat_frame(ctx, fwd=0.0, side=0.0, pitch=0.0, roll=0.0, yaw=0.0, sink=0.0):
    """Origin on the head top above (fwd, side) and the hat's local axes (columns of R).
    pitch > 0 tips the hat forward, roll > 0 tips it to the gim's left, yaw turns it."""
    O = ctx.top(fwd, side)
    R = G.euler_xyz(-roll, pitch, yaw)
    return O - R[:, 2] * sink, R


def rim_height(ctx, O, R, x, y):
    """Local z at which the hat-space column (x, y) meets the head (so rims follow the head)."""
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    top = 0.6
    P = O + x[..., None] * R[:, 0] + y[..., None] * R[:, 1] + top * R[:, 2]
    hit, ok = ctx.surf.raycast(P, -R[:, 2], tmax=1.4, steps=56)
    d = np.linalg.norm(hit - P, axis=-1)
    return np.where(ok, top - d, -0.8)


def to_body(O, R, P):
    return O + np.asarray(P) @ np.asarray(R).T


def tangent_frame(ctx, P):
    """Surface frame at body point P: N outward, T horizontal (to the gim's left), B up the surface."""
    N = ctx.surf.normal(P[None])[0]
    T = unit(np.cross(np.array([0, 0, 1.0]), N))
    B = np.cross(N, T)
    return N, T, B


def mat4(O, X, Y, Z):
    from mathutils import Matrix
    m = Matrix.Identity(4)
    for r in range(3):
        m[r][0], m[r][1], m[r][2], m[r][3] = X[r], Y[r], Z[r], O[r]
    return m


# ----------------------------------------------------------------------------- brows
def brow(ctx, sgn, color="#151515", length=0.115, thick=0.034, gap=0.012, inset=0.0, depth=0.009):
    """One eyebrow: a rounded bar lying on the body above the eye.  Returns (md, mats, matrix):
    the mesh is expressed in the brow's own frame (X = surface normal, Y = gim's left, Z = up the
    surface) so the rig can rotate it about X to change the expression."""
    surf = ctx.surf
    yc = sgn * (ctx.eye_dy - inset)
    zc = ctx.eye_z + ctx.eye_b + gap + thick * 0.5
    S = surf.front(np.array([yc]), np.array([zc]))[0]
    N, T, B = tangent_frame(ctx, S)
    out = G.superellipse(28, length * 0.5, thick * 0.5, 4.0)

    def frame(xy, h):
        P = S + xy[:, :1] * T + xy[:, 1:2] * B
        W = surf.wrap(P, h + 0.0006)
        L = W - S
        return np.stack([L @ N, L @ T, L @ B], 1)

    md = G.MeshData()
    G.plate(md, out, depth, bevel=depth * 0.45, frame=frame)
    return md, [MT.matte(color, rough=0.55)], mat4(S, N, T, B)


# ----------------------------------------------------------------------------- chef toque
@register
def toque(ctx, r=0.228, band_h=0.138, puff_r=0.350, puff_h=0.255, lobes=10, color="#f6f4f0",
          fwd=-0.015, side=0.0, pitch=-0.03, roll=0.0, yaw=0.35, seg=72, rows=24, seed=5):
    """Chef's toque: a starched band whose lower rim follows the head and a billowing, pleated
    crown gathered into it."""
    O, R = hat_frame(ctx, fwd, side, pitch, roll, yaw)
    th = np.linspace(0, TAU, seg, endpoint=False)
    c, s = np.cos(th), np.sin(th)
    mat = MT.cloth(color, rough=0.9, sheen=0.4, wrinkle=0.05)
    # ---- band
    rim = rim_height(ctx, O, R, r * c, r * s) + 0.0015
    prof = [(-0.012, 0.02, 0), (-0.004, 0.0, 0), (0.0, 0.0, 1), (0.003, 0.012, 1), (0.0032, 0.03, 1),
            (0.0005, 0.036, 1), (0.001, 0.2, 1), (0.003, 0.5, 1), (0.006, 0.8, 1), (0.008, 1.0, 1), (-0.02, 1.0, 1)]
    rowsB = []
    for dr, f, _ in prof:
        z = rim + f * (band_h - rim) if f > 0.04 or True else rim
        if f <= 0.04:
            z = rim + f                             # hem: absolute heights near the rim
        rr = r + dr
        rowsB.append(np.stack([rr * c, rr * s, z], 1))
    Bd = np.stack(rowsB, 0)
    md = G.MeshData()
    md.add_grid(to_body(O, R, Bd), closed_v=True, mat=0, flip=True)
    # ---- puff
    rb = r + 0.008
    Rp, H, z0 = puff_r, puff_h, band_h
    ctrl = np.array([[rb * 0.95, z0 - 0.016], [rb * 0.99, z0 - 0.003], [Rp * 0.80, z0 - 0.016],
                     [Rp * 0.955, z0 + 0.07 * H], [Rp * 1.0, z0 + 0.30 * H], [Rp * 0.96, z0 + 0.58 * H],
                     [Rp * 0.80, z0 + 0.83 * H], [Rp * 0.52, z0 + 0.965 * H], [Rp * 0.22, z0 + 1.0 * H],
                     [Rp * 0.035, z0 + 0.985 * H]])
    pr = G.resample(G.catmull(ctrl, 200), rows)
    sv = np.linspace(0, 1, rows)[:, None]
    rg = G.rng(seed)
    ph = th + 0.22 * np.sin(2 * th + rg.uniform(0, 6)) + 0.10 * np.sin(3 * th + rg.uniform(0, 6))
    cd = np.abs(np.sin(lobes * ph / 2.0))[None, :]                 # 0 on a pleat line, 1 mid-lobe
    # pleats: tight V grooves where the cloth is gathered into the band, opening into soft
    # valleys over the shoulder and fading to dimples on the crown
    gw = 0.24 + 0.40 * smoothstep(0.10, 0.9, sv)                    # groove half-width (in cd units)
    groove = np.exp(-(cd ** 2 + 0.02) / gw ** 2 * 1.0) * (1 - 0.85 * smoothstep(0.55, 0.9, sv))
    depth = (0.11 * bump(sv, 0.13, 0.22) + 0.045 * bump(sv, 0.40, 0.45) + 0.006) \
        * smoothstep(0.0, 0.05, sv) * (1 - 0.75 * smoothstep(0.82, 1.0, sv))
    lob = (1 - groove)
    rr = pr[:, :1] * (1 - depth * groove + 0.035 * lob * bump(sv, 0.3, 0.35)) \
        * (1 + 0.03 * np.sin(2 * th + rg.uniform(0, 6))[None, :] * np.sin(math.pi * sv))
    zz = pr[:, 1:2] - 0.034 * lob * bump(sv, 0.14, 0.17) + 0.020 * groove * bump(sv, 0.12, 0.14) \
        + smoothstep(0.35, 0.9, sv) * (0.014 * np.sin(3 * th + rg.uniform(0, 6)) + 0.010 * np.sin(5 * th + rg.uniform(0, 6)))[None, :] \
        - 0.010 * groove * smoothstep(0.5, 0.85, sv) * (1 - smoothstep(0.95, 1.0, sv))
    Pp = np.stack([rr * c[None, :], rr * s[None, :], zz], -1)
    mp = G.MeshData()
    mp.add_grid(to_body(O, R, Pp), closed_v=True, mat=0, flip=True)
    apex = to_body(O, R, np.array([0, 0, float(zz[-1].mean()) - 0.004]))
    mp.add_fan(to_body(O, R, Pp[-1]), apex, mat=0)
    pv = to_body(O, R, np.array([0, 0, band_h]))
    return [part("toque", md, [mat], pivot=O, jiggle={"length": 0.12, "amount": 0.12, "dir": tuple(R[:, 2])}),
            part("toque_puff", mp, [mat], pivot=pv, parent="toque", sharp=None,
                 jiggle={"length": 0.24, "amount": 0.45, "dir": tuple(R[:, 2])})]


# ----------------------------------------------------------------------------- neckerchief
def _knot(md, K, N, T, B, size=(0.042, 0.058, 0.052), mat=0, uv_scale=1.0):
    """A tied knot: a wrapped lump with the wrap standing proud and pinched sides."""
    def deform(D):
        z = D[..., 2]                                   # along the band (pole axis)
        ang = np.arctan2(D[..., 1], D[..., 0])
        r = 1.0 + 0.10 * bump(z + 0.10 * np.sin(ang * 1.0 + 0.6), 0.0, 0.42) - 0.11 * bump(np.abs(z), 0.56, 0.16)
        r = r * (1 + 0.03 * np.sin(3 * ang + 5 * z))
        return D * r[..., None]
    Rm = np.stack([B, N, T], 1)        # local x -> B (up), y -> N (out), z -> T (along the band)
    G.ellipsoid(md, K, (size[2], size[0], size[1]), nu=28, nv=16, mat=mat, R=Rm, deform=deform, uv_scale=uv_scale)


def _tail(ctx, K, N, T, B, ang, length, wmax, thick=0.006, ns=20, nv=9, curl=0.02, lift=0.006, w0=0.022):
    """A hanging cloth tail from point K: marches down the body, peeling off where the body
    curves away.  Returns (P grid [ns, nv, 3], UU, VV)."""
    surf = ctx.surf
    d = unit(-B * math.cos(ang) + T * math.sin(ang))
    p = K.copy()
    ds = length / (ns - 1)
    path = [p.copy()]
    for k in range(1, ns):
        s = k / (ns - 1)
        g = unit(d + np.array([0, 0, -1.0]) * 0.9 * s + N * 0.25 * s)
        p = p + g * ds
        f = surf.F(p[None])[0]
        if f < lift:
            S = surf.proj(p[None])[0]
            p = S + surf.normal(S[None])[0] * lift
        path.append(p.copy())
    path = np.array(path)
    Tt = unit(np.gradient(path, axis=0))
    side = unit(np.cross(Tt, np.broadcast_to(N, Tt.shape)))
    nrm = unit(np.cross(side, Tt))
    s = np.linspace(0, 1, ns)
    w = (w0 + (wmax - w0) * smoothstep(0.0, 0.6, s)) * (1 - smoothstep(0.66, 1.0, s) ** 1.6) + 0.003
    v = np.linspace(-1, 1, nv)
    cup = (curl * (v ** 2 - 0.4))[None, :] * np.sin(math.pi * s * 0.9)[:, None] \
        + 0.006 * np.sin(v * 3.0 + 1.0)[None, :] * smoothstep(0.1, 0.6, s)[:, None]
    P = path[:, None, :] + side[:, None, :] * (v[None, :] * w[:, None] * 0.5)[..., None] + nrm[:, None, :] * cup[..., None]
    UU = (v[None, :] * w[:, None] * 0.5)
    VV = np.repeat((s * length)[:, None], nv, 1)
    return P, UU, VV


@register
def neckerchief(ctx, z0=-0.055, pitch=0.38, width=0.185, color="#d93a38", white="#f6efe6", check=0.030,
                n=120, nv=11, thick=0.011, tails=True, tail_len=(0.29, 0.25), tail_ang=(0.62, -0.50),
                material=None, name="kerchief"):
    """Folded gingham neckerchief tied in front: a strip generated on the body surface in a
    tilted plane (low in front, high at the back), gathered into a knot with two hanging tails."""
    surf = ctx.surf
    C = surf.plane_ring(n, z0=z0, pitch=pitch)
    az = np.linspace(0, TAU, n, endpoint=False)
    d = angdiff(az, 0.0)
    gather = np.exp(-(d / 0.40) ** 2)
    W = width * (1 - 0.62 * gather)
    v = np.linspace(0, 1, nv)
    w = (v[None, :] - 0.5) * W[:, None]
    edge = (1 - np.abs(2 * v - 1) ** 3.0) ** 0.5
    fold = 0.0045 * smoothstep(0.60, 0.66, v)                      # the overlapping folded layer
    h = (thick * (0.25 + 0.75 * edge) + fold)[None, :] * (1 + 0.10 * np.sin(az * 7 + 1.0)[:, None] * np.sin(v * 5.0 + 0.5)[None, :])
    h = h + 0.005 * gather[:, None] * (0.5 + 0.5 * np.sin(v * 15.0 + 1.0))[None, :] + 0.004 * gather[:, None]
    P = surf.band(C, w, h + 0.0008)
    seg = np.linalg.norm(np.roll(C, -1, 0) - C, axis=1)
    L = float(seg.sum())
    k = max(1.0, round(L / (2 * check))) * (2 * check) / L
    U = np.concatenate([[0], np.cumsum(seg)]) * k
    UU = np.repeat(U[:, None], nv, 1)
    VV = np.concatenate([w, w[:1]], 0)
    md = G.MeshData()
    G.sheet(md, P, thick=h, closed_u=True, mat=0, uv=(UU, VV))
    mat = material or MT.gingham(color, white, check)
    parts = [part(name, md, [mat])]
    # knot + tails
    S0 = C[0]
    N, T, B = tangent_frame(ctx, S0)
    K = S0 + N * 0.026 - B * 0.004
    _knot(md, K, N, T, B, mat=0)
    if tails:
        for i, (tl, ta) in enumerate(zip(tail_len, tail_ang)):
            Kt = K - B * 0.012 + T * (0.012 if ta > 0 else -0.012) + N * 0.004
            P, UU, VV = _tail(ctx, Kt, N, T, B, ta, tl, 0.115 if i == 0 else 0.105)
            mt = G.MeshData()
            G.sheet(mt, P, thick=0.006, mat=0, uv=(UU, VV), flip=True)
            parts.append(part("%s_tail%s" % (name, "LR"[i]), mt, [mat], pivot=Kt,
                              jiggle={"length": tl * 0.8, "amount": 1.0, "dir": (0.15, 0.0, -1.0)}))
    return parts


# ----------------------------------------------------------------------------- spectacles
@register
def glasses(ctx, r=0.128, wire=0.0062, color="#c9a14a", metallic=True, lenses=True, spread=0.030, z=0.004,
            toward=0.55, arm_az=1.52, lens_gloss=0.10, name="glasses"):
    """Round wire spectacles: two rims standing just proud of the body in front of the eyes,
    an arched bridge, hinge blocks and temple arms that run back along the body and hook down."""
    surf = ctx.surf
    md = G.MeshData()
    frame_mat = MT.metal(color, 0.26) if metallic else MT.matte(color, rough=0.42)
    mats = [frame_mat, MT.lens(gloss=lens_gloss)]
    seg = 56
    th = np.linspace(0, TAU, seg, endpoint=False)
    rims = []
    for sgn in (1.0, -1.0):
        E = surf.front(np.array([sgn * (ctx.eye_dy + spread)]), np.array([ctx.eye_z + z]))[0]
        Ne = surf.normal(E[None])[0]
        n = unit(lerp(np.array([1.0, 0, 0]), Ne, toward))
        t1 = unit(np.cross(np.array([0, 0, 1.0]), n))        # to the gim's left
        t2 = np.cross(n, t1)                                  # up
        ring = lambda d: E + n * d + r * (np.cos(th)[:, None] * t1 + np.sin(th)[:, None] * t2)
        d = 0.0
        for _ in range(60):                                   # stand off until the rim clears the body
            if surf.F(ring(d)).min() >= wire + 0.0035:
                break
            d += 0.003
        Cn = E + n * d
        G.tube(md, ring(d), wire, nseg=8, closed=True, mat=0, up=n)
        if lenses:
            rr = np.array([0.985, 0.7, 0.35])[:, None, None]
            dome = np.array([0.0, 0.004, 0.0065])[:, None, None]
            Lg = Cn + rr * r * (np.cos(th)[None, :, None] * t1 + np.sin(th)[None, :, None] * t2) + dome * n
            md.add_grid(Lg, closed_v=True, mat=1, flip=True)
            md.add_fan(Lg[-1], Cn + n * 0.0075, mat=1)
        rims.append((Cn, n, t1, t2))
    (CL, nL, t1L, t2L), (CR, nR, t1R, t2R) = rims
    # bridge: from the inner-upper edge of one rim, arching forward and up, to the other
    a = math.radians(24)
    pL = CL + r * (-math.cos(a) * t1L + math.sin(a) * t2L)
    pR = CR + r * (math.cos(a) * t1R + math.sin(a) * t2R)
    mid = (pL + pR) * 0.5 + np.array([0.012, 0, 0.014])
    br = G.catmull(np.array([pL, lerp(pL, mid, 0.55) + np.array([0, 0, 0.004]), mid,
                             lerp(pR, mid, 0.55) + np.array([0, 0, 0.004]), pR]), 14)
    G.tube(md, br, wire * 0.95, nseg=8, mat=0, up=(1, 0, 0))
    # hinges + temple arms
    for sgn, (Cn, n, t1, t2) in zip((1.0, -1.0), rims):
        b = math.radians(12)
        ph = Cn + r * (sgn * math.cos(b) * t1 + math.sin(b) * t2)
        Rm = np.stack([n, t1, t2], 1)
        G.box(md, ph + sgn * t1 * 0.004 - n * 0.002, (0.012, 0.012, 0.011), R=Rm, mat=0, bevel=0.002, smooth=True)
        az0 = math.atan2(ph[1], ph[0])
        el0 = math.asin(np.clip(ph[2] / np.linalg.norm(ph), -1, 1))
        k = 26
        tt = np.linspace(0, 1, k)
        az = az0 + (sgn * arm_az - az0) * tt
        el = el0 + 0.03 * np.sin(tt * math.pi) - 0.42 * smoothstep(0.80, 1.0, tt) ** 1.5
        on = surf.at(az, el)
        on = on + surf.normal(on) * (wire + 0.0035)
        w = smoothstep(0.0, 0.22, tt)[:, None]
        path = (ph + sgn * t1 * 0.006) * (1 - w) + on * w
        rad = wire * (1.0 - 0.25 * tt + 0.35 * smoothstep(0.86, 1.0, tt))
        G.tube(md, path, rad, nseg=8, mat=0, up=(0, 0, 1))
    piv = (pL + pR) * 0.5
    return [part(name, md, mats, pivot=piv, jiggle={"length": 0.1, "amount": 0.12, "dir": (1, 0, 0)})]


# ----------------------------------------------------------------------------- knitted scarf
def _strip(ctx, C, w, h, thick, closed=True, clear_feet=False, zlim=None):
    """Outer surface of a body-hugging strip (see Surf.band), optionally draped over the feet.
    zlim: below this height the strip stops following the body (which tucks in under itself) and
    hangs straight down like cloth."""
    if zlim is not None:
        T, N, B = ctx.surf.frames(C, closed)
        wl = ((zlim - C[:, 2]) / np.maximum(B[:, 2], 0.2))[:, None]
        ex = np.clip(wl - w, 0, None)
        P = ctx.surf.band(C, np.maximum(w, wl), h, closed=closed)
        P[..., 2] -= ex * 0.92
        r = np.linalg.norm(P[..., :2], axis=-1, keepdims=True)
        P[..., :2] *= 1 + (0.10 * ex[..., None]) / np.maximum(r, 1e-6)
    else:
        P = ctx.surf.band(C, w, h, closed=closed)
    if clear_feet:
        P = ctx.feet_clear(P, 0.004 + float(np.max(thick)) * 0.5)
    return P


@register
def knit_scarf(ctx, z0=-0.255, roll=0.16, width=0.215, thick=0.060, color="#e596a3", stripe="#efe2cc",
               stripe_w=0.22, n=100, nv=10, name="scarf"):
    """Chunky knitted scarf wound twice round the body: two loops tilted opposite ways that cross
    in front (and behind), the upper one riding over the lower one where they overlap."""
    surf = ctx.surf
    az = np.linspace(0, TAU, n, endpoint=False)
    v = np.linspace(0, 1, nv)
    prof = (1 - np.abs(2 * v - 1) ** 2.6) ** 0.5
    mat_s = MT.knit(color, stripes=((0.5 - stripe_w / 2, 0.5 + stripe_w / 2, stripe),), cols_per_unit=70.0, rows=13.0)
    mat_p = MT.knit(color, cols_per_unit=70.0, rows=13.0)
    parts = []
    for li, sg in enumerate((1.0, -1.0)):
        C = surf.plane_ring(n, z0=z0, roll=-sg * roll)
        sep = np.abs(np.sin(az))                               # 0 where the loops cross, 1 at the sides
        over = 1 - smoothstep(0.30, 0.75, sep)
        lift = thick * 0.85 * over if li == 0 else 0.0 * az    # loop 0 rides over loop 1
        wob = 1 + 0.06 * np.sin(az * 5 + li * 2.0)
        w = (v[None, :] - 0.5) * (width * wob)[:, None]
        t = thick * (0.30 + 0.70 * prof)[None, :] * (1 + 0.08 * np.sin(az * 9 + li)[:, None] * np.sin(v * 4)[None, :])
        base = 0.0015 + (lift[:, None] if li == 0 else 0.0)
        P = _strip(ctx, C, w, base + t, thick, clear_feet=True, zlim=-0.255)
        seg = np.linalg.norm(np.roll(C, -1, 0) - C, axis=1)
        L = float(seg.sum())
        U = np.concatenate([[0], np.cumsum(seg)])
        U = U * (round(L * 70.0) / 70.0 / L)
        UU = np.repeat(U[:, None], nv, 1)
        VV = np.repeat(v[None, :], n + 1, 0)
        md = G.MeshData()
        G.sheet(md, P, thick=t + (0.6 * lift[:, None] if li == 0 else 0.0), closed_u=True, mat=0, uv=(UU, VV))
        parts.append(part("%s_%s" % (name, "ab"[li]), md, [mat_p if li == 0 else mat_s]))
    return parts


# ----------------------------------------------------------------------------- hair
def _hair_cap(ctx, md, centre=(-0.02, 0.0), rx=0.27, ry=0.31, edge=None, thick=0.036, edge_thick=0.012,
              locks=9, lock_depth=0.007, twist=0.35, seg=108, rows=11, mat=0, flow_scale=1.0, seed=1,
              part_az=None, crown=0.0, scallop=0.07):
    """Hair lying on the top of the head: a polar patch around `centre` (x, y) whose outline is
    edge(theta) -> radius multiplier, modelled as locks (grooved clumps) flowing from the crown
    to scalloped tips.  Returns the outer grid [rows, seg, 3]."""
    surf = ctx.surf
    th = np.linspace(0, TAU, seg, endpoint=False)
    rg = G.rng(seed)
    em = np.ones(seg) if edge is None else edge(th)
    ph = th + 0.10 * np.sin(3 * th + rg.uniform(0, 6))
    lockc = np.abs(np.sin(locks * ph / 2.0 + rg.uniform(0, 3)))       # 0 in a groove, 1 on a lock
    tips = 1.0 + scallop * (lockc ** 0.8 - 0.5)                            # scalloped hairline
    tt = np.linspace(0.0, 1.0, rows)
    t2 = tt ** 0.85
    X = centre[0] + (rx * em * tips)[None, :] * np.cos(th)[None, :] * t2[:, None]
    Y = centre[1] + (ry * em * tips)[None, :] * np.sin(th)[None, :] * t2[:, None]
    # swirl: locks bend sideways on their way down
    sw = twist * (tt[:, None] ** 1.5) * 0.12
    X, Y = X - sw * np.sin(th)[None, :] * (ry * em)[None, :], Y + sw * np.cos(th)[None, :] * (rx * em)[None, :]
    S = surf.drop(X, Y)
    Nn = surf.normal(S)
    body = (thick - edge_thick) * (1 - tt ** 2.2)[:, None] + edge_thick * ((1 - tt ** 4.0) ** 0.45)[:, None]
    groove = np.exp(-(lockc / 0.33) ** 2)[None, :] * smoothstep(0.10, 0.45, tt)[:, None]
    h = body + crown * (1 - smoothstep(0.0, 0.5, tt))[:, None] - lock_depth * groove \
        + 0.004 * np.sin(th * 3 + 1.0)[None, :] * np.sin(tt * math.pi)[:, None]
    if part_az is not None:                                              # a parting line
        dpa = np.abs(angdiff(th, part_az))
        h = h - 0.012 * np.exp(-(dpa / 0.07) ** 2)[None, :] * (1 - smoothstep(0.75, 1.0, tt))[:, None]
    P = S + Nn * np.maximum(h, 0.002)[..., None]
    # tuck the tips back to the scalp
    tip = S[-1] + Nn[-1] * 0.0003 - (S[-1] - S[-2]) * 0.04
    P = np.concatenate([P, tip[None]], 0)
    # UV: u along the flow (crown -> tip), v around
    UU = np.repeat((np.concatenate([tt, [1.04]]) * 0.3 * flow_scale)[:, None], seg + 1, 1)
    VV = np.repeat((np.linspace(0, TAU, seg + 1) * 0.28)[None, :], rows + 1, 0)
    md.add_grid(P[1:], closed_v=True, mat=mat, uv=(UU[1:], VV[1:]))
    md.add_fan(P[1], P[0, 0], mat=mat, uv=np.zeros((seg + 1, 2)))
    return P


def _lock(md, path, w, h, mat=0, nseg=10, grooves=2, depth=0.18, flat_base=0.0, up=(0, 0, 1), twist=0.0):
    """A tapered clump of hair swept along path [k,3]; w, h = width / thickness arrays [k]."""
    P = np.asarray(path, dtype=float)
    k = len(P)
    T = unit(np.gradient(P, axis=0))
    A = np.cross(np.broadcast_to(np.asarray(up, dtype=float), P.shape), T)
    bad = np.linalg.norm(A, axis=1) < 1e-4
    if bad.any():
        A[bad] = np.cross(np.array([1.0, 0, 0]), T[bad])
    A = unit(A)
    B = np.cross(T, A)
    a = np.linspace(0, TAU, nseg, endpoint=False) + twist
    ridge = 1.0 - depth * (0.5 + 0.5 * np.cos(a * (grooves * 2))) * (np.sin(a) > -0.3)
    ca = np.cos(a) * ridge
    sa = np.sin(a) * ridge
    sa = np.where(sa < 0, sa * (1 - flat_base), sa)
    w = np.broadcast_to(np.asarray(w, dtype=float), (k,))
    h = np.broadcast_to(np.asarray(h, dtype=float), (k,))
    Gd = P[:, None, :] + A[:, None, :] * (ca[None, :] * w[:, None] * 0.5)[..., None] \
        + B[:, None, :] * (sa[None, :] * h[:, None] * 0.5)[..., None]
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    UU = np.repeat(s[:, None], nseg + 1, 1)
    VV = np.repeat((np.linspace(0, 1, nseg + 1) * float(w.max()) * 1.6)[None, :], k, 0)
    md.add_grid(Gd, closed_v=True, mat=mat, uv=(UU, VV), flip=True)
    md.add_fan(Gd[0], P[0], mat=mat, flip=True)
    md.add_fan(Gd[-1], P[-1] + T[-1] * float(w[-1]) * 0.5, mat=mat)
    return Gd


def _bezier(p0, p1, p2, p3, n):
    t = np.linspace(0, 1, n)[:, None]
    p0, p1, p2, p3 = (np.asarray(p, dtype=float) for p in (p0, p1, p2, p3))
    return (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t ** 2 * p2 + t ** 3 * p3


@register
def hair_bun(ctx, color="#f2f1ee", rx=0.265, ry=0.335, bun=(0.160, 0.188, 0.122), name="hair"):
    """Nana's hair: silver hair combed from a centre peak up to a soft bun on the crown."""
    md = G.MeshData()
    mat = MT.hair(color, strands=230.0, depth=0.5, rough=0.55, var=0.10)

    def edge(th):
        d = angdiff(th, 0.0)
        return 1.0 + 0.20 * np.exp(-(d / 0.20) ** 2) - 0.07 * np.exp(-((np.abs(d) - 0.60) / 0.34) ** 2) \
            - 0.05 * np.exp(-(angdiff(th, math.pi) / 0.9) ** 2)
    _hair_cap(ctx, md, centre=(-0.035, 0.0), rx=rx, ry=ry, edge=edge, thick=0.060, edge_thick=0.022, locks=11, lock_depth=0.012,
              twist=0.0, part_az=0.0, crown=0.01, seed=4, scallop=0.012)
    parts = [part(name, md, [mat])]
    # the bun: strands sweep up and over with a twist, pinched where it is tied at the base
    O = ctx.top(-0.045, 0.0)
    mb = G.MeshData()
    bx, by, bz = bun
    nu, nv = 72, 20
    th = np.linspace(0, TAU, nu, endpoint=False)
    phi = np.linspace(-0.42 * math.pi, 0.5 * math.pi, nv + 1)[:-1]
    cph, sph = np.cos(phi)[:, None], np.sin(phi)[:, None]
    lat = (phi[:, None] + 0.42 * math.pi) / (0.92 * math.pi)                # 0 base .. 1 top
    tw = th[None, :] + 1.5 * lat
    strands = np.abs(np.sin(7 * tw / 2.0 + 0.4 * np.sin(2 * tw)))
    rmod = 1.0 - 0.085 * np.exp(-(strands / 0.30) ** 2) * (1 - smoothstep(0.9, 1.0, lat)) \
        - 0.10 * (1 - smoothstep(0.0, 0.16, lat)) + 0.03 * np.sin(2 * th + 0.8)[None, :] * lat
    X = bx * cph * np.cos(th)[None, :] * rmod
    Y = by * cph * np.sin(th)[None, :] * rmod
    Z = bz * (sph + 0.80) * (1 + 0.04 * np.sin(3 * th + 2.0)[None, :] * lat)
    c0 = O + np.array([0.0, 0.0, 0.018])
    Pb = np.stack([c0[0] + X, c0[1] + Y, c0[2] + Z], -1)
    UU = np.repeat((lat[:, 0] * 0.28)[:, None], nu + 1, 1)
    VV = np.repeat((np.linspace(0, TAU, nu + 1) * 0.16)[None, :], nv, 0)
    mb.add_grid(Pb, closed_v=True, mat=0, uv=(UU, VV), flip=True)
    mb.add_fan(Pb[-1], c0 + np.array([0, 0, bz * 1.79]), mat=0)
    parts.append(part(name + "_bun", mb, [mat], pivot=c0, jiggle={"length": 0.16, "amount": 0.6, "dir": (0, 0, 1)}))
    return parts


# ----------------------------------------------------------------------------- baseball cap
@register
def cap(ctx, color="#e9862e", r=0.205, h=0.150, squash_y=1.10, fwd=0.0, side=0.0, pitch=-0.10, roll=0.0,
        yaw=0.0, sink=0.0, panels=6, alt_color=None, brim=True, brim_len=0.165, brim_half=1.05,
        brim_color=None, under_color=None, brim_curve=0.035, brim_drop=0.018, button=True, eyelets=True,
        strap=False, band_color=None, band_s=0.40, front_boost=0.10, seams=True, stitch="#f6e3c4",
        seg=96, rows=15, name="cap", jiggle=0.2):
    """Baseball cap: panelled crown (seam creases, puffed panels, button, eyelets) whose rim follows
    the head, a curved stitched bill with real thickness, optional snap-back opening and strap,
    optional contrast band (the workers' racing cap).  The bill points to the hat's local +X; use
    yaw to turn it (yaw = pi wears it backwards)."""
    O, R = hat_frame(ctx, fwd, side, pitch, roll, yaw, sink)
    rx, ry = r, r * squash_y
    th = np.linspace(0, TAU, seg, endpoint=False)
    rim = rim_height(ctx, O, R, rx * np.cos(th), ry * np.sin(th)) + 0.002

    def rim_at(t):
        return np.interp(np.mod(t, TAU), np.concatenate([th, [TAU]]), np.concatenate([rim, rim[:1]]))

    def crown(t, s, lift=0.0):
        t = np.asarray(t, dtype=float)
        s = np.asarray(s, dtype=float)
        frac = np.mod(t * panels / TAU, 1.0)
        rho = np.cos(s * math.pi / 2) ** 0.80
        zf = np.sin(s * math.pi / 2) ** 0.95
        hh = h * (1 + front_boost * np.maximum(np.cos(t), 0) ** 2)
        bulge = 1.0
        if seams:
            dseam = np.minimum(frac, 1 - frac)
            bulge = 1 + 0.020 * np.sin(math.pi * frac) ** 0.6 * np.sin(math.pi * np.clip(s, 0, 1)) ** 0.7 \
                - 0.010 * np.exp(-(dseam / 0.03) ** 2) * np.sin(math.pi * np.clip(s, 0, 1)) ** 0.4
        if band_color is not None:
            bulge = bulge + 0.018 * (1 - smoothstep(band_s - 0.012, band_s + 0.012, s))
        rr = rho * bulge + lift / max(rx, 1e-6)
        rz = rim_at(t)
        return np.stack([rx * rr * np.cos(t), ry * rr * np.sin(t), rz + (hh - rz) * zf + lift * zf], -1)

    sdef = np.linspace(0, 1, rows) ** 1.15
    S = np.repeat(sdef[:, None], seg, 1)
    keep = None
    if strap:                                   # snap-back opening: re-parametrise the rows into an arch
        m = 5
        wt, s_arch, s_e = 0.40, 0.40, 0.035
        d = np.abs(angdiff(th, math.pi))
        inside = d <= wt + 1e-6
        arch = np.where(inside, s_e + (s_arch - s_e) * np.sqrt(np.clip(1 - (d / wt) ** 2.4, 0, 1)), 0)
        outside = s_e + (sdef[m] - s_e) * smoothstep(wt, wt + 0.45, d)
        stop = np.where(inside, arch, outside)
        i = np.arange(rows)[:, None]
        S = np.where(i <= m, (i / m) * stop[None, :], stop[None, :] + (i - m) / (rows - 1 - m) * (1 - stop[None, :]))
        keep = np.ones((rows - 1, seg), dtype=bool)
        jn = (np.arange(seg) + 1) % seg
        keep[:m, :] = ~(inside & inside[jn])[None, :]
    T = np.repeat(th[None, :], rows, 0)
    Pc = crown(T, S)
    md = G.MeshData()
    mats = [MT.cloth(color, rough=0.88, sheen=0.3)]
    slot = {"main": 0}

    def use(key, mat):
        if key not in slot:
            slot[key] = len(mats)
            mats.append(mat)
        return slot[key]

    cm = np.zeros((rows - 1, seg), dtype=np.int32)
    if alt_color is not None:
        a = use("alt", MT.cloth(alt_color, rough=0.88, sheen=0.3))
        pid = (np.floor((th + 1e-6) * panels / TAU).astype(int)) % 2
        cm[:, pid == 1] = a
    if band_color is not None:
        bsl = use("band", MT.cloth(band_color, rough=0.9, sheen=0.3))
        cm[(S[:-1] + S[1:]).mean(1) * 0.5 < band_s, :] = bsl
    UU, VV = np.meshgrid(sdef * 0.25, np.linspace(0, TAU, seg + 1) * r, indexing="ij")
    md.add_grid(to_body(O, R, Pc[:-1]), closed_v=True, mat=cm[:-1], flip=True, keep=None if keep is None else keep[:-1],
                uv=(UU[:-1], VV[:-1]))
    top = crown(np.array([0.0]), np.array([1.0]))[0]
    md.add_fan(to_body(O, R, Pc[-2]), to_body(O, R, top), mat=cm[-1, 0])
    # turned-in hem at the rim
    hem = np.stack([Pc[0] * np.array([0.955, 0.955, 1.0]) + np.array([0, 0, 0.012]), Pc[0] * np.array([0.985, 0.985, 1.0]), Pc[0]], 0)
    md.add_grid(to_body(O, R, hem), closed_v=True, mat=np.repeat(cm[:1], 2, 0), flip=True,
                keep=None if keep is None else np.repeat(keep[:1], 2, 0))
    if button:
        G.ellipsoid(md, to_body(O, R, top + np.array([0, 0, 0.004])), (0.021, 0.021, 0.010), nu=16, nv=6, mat=0, R=R)
    if eyelets:
        dk = use("dark", MT.matte("#141210", rough=0.8))
        for k in range(panels):
            tc = (k + 0.5) * TAU / panels
            if strap and abs(angdiff(tc, math.pi)) < 0.6:
                continue
            c0 = crown(np.array([tc]), np.array([0.58]))[0]
            e1 = unit(crown(np.array([tc + 0.02]), np.array([0.58]))[0] - c0)
            e2 = unit(crown(np.array([tc]), np.array([0.60]))[0] - c0)
            nn = unit(np.cross(e1, e2))
            a = np.linspace(0, TAU, 12, endpoint=False)
            ring = c0 + nn * 0.0015 + 0.0062 * (np.cos(a)[:, None] * e1 + np.sin(a)[:, None] * e2)
            G.tube(md, to_body(O, R, ring), 0.0020, nseg=6, closed=True, mat=cm[4, int(tc / TAU * seg) % seg], up=tuple(R @ nn))
            md.add_fan(to_body(O, R, ring * 1.0 - nn * 0.0005), to_body(O, R, c0 + nn * 0.0008), mat=dk)
    if strap:
        tr = use("trim", MT.cloth(alt_color or color, rough=0.85))
        # bias binding round the opening
        jl = [j for j in range(seg) if inside[j]]
        jl = sorted(jl, key=lambda j: angdiff(th[j], math.pi))
        path = [Pc[i, jl[0]] for i in range(0, m + 1)] + [Pc[m, j] for j in jl[1:-1]] + [Pc[i, jl[-1]] for i in range(m, -1, -1)]
        path = G.resample(np.array(path), 40)
        cen = np.array([0, 0, h * 0.4])
        path = path + unit(path - cen) * 0.002
        G.tube(md, to_body(O, R, path), 0.0048, nseg=6, mat=tr, up=tuple(-R[:, 0]))
        # adjustable strap across the opening
        ts = np.linspace(math.pi - wt - 0.05, math.pi + wt + 0.05, 16)
        ss = np.linspace(0.035, 0.150, 4)
        TT, SS = np.meshgrid(ts, ss, indexing="ij")
        Ps = crown(TT, SS, lift=0.004)
        G.sheet(md, to_body(O, R, Ps), thick=0.006, mat=tr, flip=True)
        cb = crown(np.array([math.pi]), np.array([0.09]), lift=0.009)[0]
        G.box(md, to_body(O, R, cb), (0.010, 0.026, 0.030), R=R, mat=tr, bevel=0.003, smooth=True)
    if brim:
        nb, nr = 37, 7
        a = np.linspace(-1, 1, nb)[:, None]
        b = (np.linspace(0, 1, nr) ** 0.9)[None, :]
        t = a * brim_half
        out = brim_len * (1 - np.abs(a) ** 2.6) ** 0.75
        x = rx * 0.985 * np.cos(t) + b * out
        y = ry * 0.985 * np.sin(t) * (1 + 0.20 * b * (1 - np.abs(a) ** 3))
        z = rim_at(t) + 0.010 - brim_drop * b - brim_curve * (y / ry) ** 2 * (0.25 + 0.75 * b) + 0.006 * np.sin(b * math.pi)
        Pb = np.stack([x + 0 * b, y, z + 0 * a], -1)
        bm = use("brim", MT.stitched(brim_color or color, thread=stitch, rows=(0.30, 0.55, 0.80, 0.94)))
        um = use("under", MT.cloth(under_color or brim_color or color, rough=0.9))
        UU = np.repeat(a * brim_half * r * 1.3, nr, 1)
        VV = np.repeat(b, nb, 0)
        G.sheet(md, to_body(O, R, Pb), thick=0.011, mat=bm, mat_in=um, uv=(UU, VV), flip=True)
    return [part(name, md, mats, pivot=O, jiggle={"length": 0.14, "amount": jiggle, "dir": tuple(R[:, 2])})]


# ----------------------------------------------------------------------------- top hat
@register
def top_hat(ctx, color="#232326", band="#141416", rc=0.105, rb=0.170, h=0.180, fwd=0.0, side=0.0, pitch=0.0,
            roll=0.0, yaw=0.0, sink=0.012, seg=64, name="top_hat"):
    """Felt top hat: waisted crown flaring to a crisp flat top, satin band, and a rolled brim that
    dips front and back and curls up at the sides (which is also how the head curves under it)."""
    O, R = hat_frame(ctx, fwd, side, pitch, roll, yaw, sink)
    t = 0.010
    prof = [(rc - 0.004, 0.004), (rc + 0.01, 0.000), (rb - 0.012, -0.001), (rb - 0.003, 0.002), (rb + 0.003, 0.008),
            (rb + 0.002, 0.015), (rb - 0.004, 0.0165), (rb - 0.014, 0.013), (rc + 0.022, 0.0125), (rc + 0.008, 0.0145),
            (rc + 0.0045, 0.019)]
    nbrim = len(prof)
    bz = 0.019
    prof += [(rc + 0.0045, bz + 0.004), (rc + 0.0048, bz + 0.036), (rc + 0.002, bz + 0.040)]      # band
    nband = len(prof)
    for s in np.linspace(0.0, 1.0, 9):
        z = bz + 0.042 + s * (h - bz - 0.048)
        prof.append((rc * (0.985 + 0.115 * s ** 1.8), z))
    rt = rc * 1.10
    prof += [(rt + 0.0005, h - 0.003), (rt - 0.004, h), (rt - 0.03, h + 0.0015), (rt * 0.5, h + 0.001), (0.012, h)]
    prof = np.array(prof)

    def mod(T, Rr, Z):
        wgt = np.clip((Rr - rc) / (rb - rc), 0, 1) ** 1.3
        Z = Z + wgt * (0.020 * np.sin(T) ** 2 - 0.016 * np.cos(T) ** 2)
        return Rr * (1 + 0.07 * np.cos(T) ** 2), Z

    md = G.MeshData()
    th = np.linspace(0, TAU, seg, endpoint=False)
    Rr = np.repeat(prof[:, 0:1], seg, 1)
    Z = np.repeat(prof[:, 1:2], seg, 1)
    T = np.repeat(th[None, :], len(prof), 0)
    Rr, Z = mod(T, Rr, Z)
    Pg = np.stack([Rr * np.cos(T), Rr * np.sin(T), Z], -1)
    cm = np.zeros((len(prof) - 1, seg), dtype=np.int32)
    cm[nbrim:nband - 1, :] = 1
    md.add_grid(to_body(O, R, Pg), closed_v=True, mat=cm, flip=True)
    md.add_fan(to_body(O, R, Pg[-1]), to_body(O, R, np.array([0, 0, h - 0.0005])), mat=0)
    mats = [MT.cloth(color, rough=0.92, sheen=0.55, fine=520.0, strength=0.10), MT.matte(band, rough=0.38, spec=0.5)]
    return [part(name, md, mats, pivot=O, jiggle={"length": 0.18, "amount": 0.25, "dir": tuple(R[:, 2])})]


# ----------------------------------------------------------------------------- bow tie
@register
def bow_tie(ctx, color="#d63a34", z=-0.205, half=0.150, height=0.068, name="bow_tie"):
    """Bow tie on the chest: two puffed, pleated wings pinched into a rounded knot, built on the
    body surface so the back of the bow lies flat against it."""
    surf = ctx.surf
    S = surf.front(np.array([0.0]), np.array([z]))[0]
    N, T, B = tangent_frame(ctx, S)
    md = G.MeshData()
    na, nb = 22, 17
    a = np.linspace(0, 1, na)[:, None]
    b = np.linspace(-1, 1, nb)[None, :]
    for sgn in (1.0, -1.0):
        hh = (0.020 + (height - 0.020) * smoothstep(0.0, 0.72, a) ** 0.85) * (1 - 0.10 * smoothstep(0.80, 1.0, a))
        x = 0.012 + a * (half - 0.012)
        corner = 1 - 0.22 * smoothstep(0.86, 1.0, a) * np.abs(b) ** 3            # rounded outer corners
        puff = 0.007 + 0.024 * np.sin(math.pi * np.clip(a, 0, 1) ** 0.62) ** 0.9 * (1 - np.abs(b) ** 2.2) ** 0.55
        pleat = 0.013 * (np.exp(-((b - 0.40) / 0.16) ** 2) + np.exp(-((b + 0.40) / 0.16) ** 2)) * (1 - a) ** 1.1 \
            + 0.006 * np.exp(-(b / 0.14) ** 2) * (1 - a) ** 1.8
        tk = np.maximum(puff - pleat, 0.004) * (1 - 0.55 * smoothstep(0.90, 1.0, a))
        y = b * hh * corner * (1 + 0.05 * np.sin(a * 3.0))
        P0 = S + sgn * x[..., None] * T + y[..., None] * B
        P = surf.wrap(P0, 0.0012 + tk)
        G.sheet(md, P, thick=tk, mat=0, flip=(sgn > 0))
    K = S + N * 0.021
    Rm = np.stack([T, B, N], 1)

    def deform(D):
        return np.sign(D) * np.abs(D) ** 0.72 * (1 + 0.05 * np.sin(D[..., 1:2] * 6.0))
    G.ellipsoid(md, K, (0.0235, 0.033, 0.021), nu=24, nv=12, mat=0, R=Rm, deform=deform)
    return [part(name, md, [MT.matte(color, rough=0.46, spec=0.45, sheen=0.1)], pivot=K,
                 jiggle={"length": 0.08, "amount": 0.08, "dir": (1, 0, 0)})]


# ----------------------------------------------------------------------------- sticker
def star_outline(r_out=1.0, r_in=0.52, points=5, n=60, round_=2):
    k = np.arange(points * 2)
    ang = math.pi / 2 + k * math.pi / points
    rad = np.where(k % 2 == 0, r_out, r_in)
    poly = np.stack([rad * np.cos(ang), rad * np.sin(ang)], 1)
    P = G.resample(poly, n, closed=True)
    for _ in range(round_):                      # soften the tips
        P = 0.5 * P + 0.25 * (np.roll(P, 1, 0) + np.roll(P, -1, 0))
    return P


@register
def sticker(ctx, az=-0.62, el=-0.30, size=0.047, color="#f3dc6a", rim="#f8eebd", rot=0.25, name="sticker"):
    """A star sticker on the cheek: thin vinyl with a pale border, following the body curvature."""
    surf = ctx.surf
    S = surf.at(np.array(az), np.array(el))
    N, T, B = tangent_frame(ctx, S)
    c, s = math.cos(rot), math.sin(rot)
    md = G.MeshData()
    for k, (sc, hh) in enumerate(((1.20, 0.0016), (1.0, 0.0030))):
        o = star_outline() * size * sc
        o = np.stack([o[:, 0] * c - o[:, 1] * s, o[:, 0] * s + o[:, 1] * c], 1)
        P0 = S + o[:, :1] * T + o[:, 1:2] * B
        mid = S + (o[:, :1] * T + o[:, 1:2] * B) * 0.5
        topr = surf.wrap(P0, hh)
        midr = surf.wrap(mid, hh)
        base = surf.wrap(P0 + (P0 - S) * 0.02, 0.0)
        grid = np.stack([base, topr, midr], 0)
        md.add_grid(grid, closed_v=True, mat=k, flip=True)
        md.add_fan(midr, surf.wrap(S[None], hh)[0], mat=k)
    return [part(name, md, [MT.matte(rim, rough=0.5), MT.matte(color, rough=0.5)])]


# ----------------------------------------------------------------------------- bands (sweatband, hems, belts)
def _band_part(ctx, z0, pitch, roll, width, thick, n, nv, round_=3.0, clear_feet=False, az0=0.0, az1=None,
               lift=0.0, wobble=0.0):
    """Generic body-hugging band.  Returns (P outer grid, thickness array, UU, VV, C)."""
    surf = ctx.surf
    closed = az1 is None
    C = surf.plane_ring(n, z0=z0, pitch=pitch, roll=roll, az0=az0, az1=az1)
    v = np.linspace(0, 1, nv)
    prof = (1 - np.abs(2 * v - 1) ** round_) ** (1.0 / round_ * 1.2)
    w = (v[None, :] - 0.5) * width * np.ones((n, 1))
    t = thick * (0.22 + 0.78 * prof)[None, :] * np.ones((n, 1))
    if wobble:
        t = t * (1 + wobble * np.sin(np.linspace(0, TAU * 6, n))[:, None])
    if not closed:                                   # rounded ends
        e = np.linspace(0, 1, n)
        endf = np.sqrt(np.clip(1 - (1 - np.minimum(e, 1 - e) / 0.035).clip(0, 1) ** 2, 0, 1))
        w = w * (0.35 + 0.65 * endf)[:, None]
        t = t * (0.3 + 0.7 * endf)[:, None]
    P = surf.band(C, w, lift + 0.0012 + t, closed=closed)
    if clear_feet:
        P = ctx.feet_clear(P, 0.003 + thick * 0.5)
    if closed:
        seg = np.linalg.norm(np.roll(C, -1, 0) - C, axis=1)
        U = np.concatenate([[0], np.cumsum(seg)])
    else:
        U = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))])
    UU = np.repeat(U[:, None], nv, 1)
    VV = np.repeat(v[None, :], len(U), 0)
    return P, t, UU, VV, C


@register
def headband(ctx, z0=0.185, pitch=0.05, roll=0.0, width=0.135, thick=0.018, color="#cf3a3c",
             stripes=((0.30, 0.70, "#2b3f86"),), terry=False, ribs=95.0, n=132, nv=9, clear_feet=False,
             az0=0.0, az1=None, name="headband", accent=None):
    """Elastic rib-knit band round the body (sweatband on the brow, varsity hem lower down...).
    stripes = ((v0, v1, colour), ...) across the width.  accent = (az, colours): three small
    slanted team stripes sewn on (the workers' bands)."""
    P, t, UU, VV, C = _band_part(ctx, z0, pitch, roll, width, thick, n, nv, clear_feet=clear_feet, az0=az0, az1=az1)
    md = G.MeshData()
    mats = [MT.rib(color, stripes=tuple(stripes), ribs_per_unit=ribs, terry=terry, depth=0.35 if terry else 0.55)]
    G.sheet(md, P, thick=t, closed_u=az1 is None, mat=0, uv=(UU, VV))
    if accent:
        az_c, cols = accent
        surf = ctx.surf
        i0 = int(round((az_c % TAU) / TAU * n)) % n
        T, N, B = surf.frames(C)
        for k, col in enumerate(cols):
            mats.append(MT.cloth(col, rough=0.85))
            du = (k - (len(cols) - 1) / 2) * 0.024
            vv = np.linspace(-0.40, 0.40, 6)
            for_edge = []
            for e in (-0.0065, 0.0065):
                p = C[i0] + T[i0] * (du + e + vv * 0.030)[:, None] + B[i0] * (vv * width)[:, None]
                for_edge.append(surf.wrap(p, thick + 0.0030))
            G.sheet(md, np.stack(for_edge, 0), thick=0.0022, mat=len(mats) - 1, flip=True)
    return [part(name, md, mats)]


# ----------------------------------------------------------------------------- cape
@register
def cape(ctx, color="#c9302f", stripe="#27397a", top_z=0.150, half=1.02, length=0.62, flare=0.26, wind=-0.20,
         emblem=True, na=41, nb=30, name="cape"):
    """Short hero cape: hangs from the back of the brow band, follows the body to its widest point
    then falls free in soft flutes, kicked out to one side.  UV u across, v top -> hem."""
    surf = ctx.surf
    az = np.linspace(math.pi - half, math.pi + half, na)
    top = surf.plane_ring(na, z0=top_z, az0=math.pi - half, az1=math.pi + half)
    a = np.linspace(-1, 1, na)
    b = np.linspace(0, 1, nb)
    ground = -ctx.t.cz
    hem_z = max(top_z - length, ground + 0.05)
    P = np.zeros((na, nb, 3))
    for i in range(na):
        A = top[i]
        d = unit(np.array([A[0], A[1], 0.0]))
        rmax = float(np.linalg.norm(surf.at(np.array(az[i]), np.array(0.0))[:2]))
        eq = d * (rmax + 0.012) + np.array([0, 0, top_z * 0.25])
        spread = 1.0 + 0.30 * flare * 2
        Hm = np.array([d[0] * (rmax + 0.03 + flare * (1 - 0.25 * a[i] ** 2)) - wind * 0.3,
                       d[1] * (rmax * spread + 0.02) - wind * (0.6 + 0.4 * a[i]), hem_z + 0.03 * a[i] ** 2 - 0.03 * a[i]])
        P[i] = _bezier(A, eq + np.array([0, 0, 0.02]), lerp(eq, Hm, 0.55) + d * 0.02, Hm, nb)
    # flutes
    Nn = G.grid_normals(P)
    fl = (0.034 * np.sin(a * 2.6 * math.pi + 0.7) + 0.014 * np.sin(a * 5.3 * math.pi + 2.0))[:, None] * (b[None, :] ** 1.4)
    P = P + Nn * fl[..., None]
    f = surf.F(P)
    push = np.clip(0.006 - f, 0, None)
    P = P + surf.normal(P) * push[..., None] * (f < 0.006)[..., None]
    P[:, 0] = surf.wrap(P[:, 0], 0.003)
    UU = np.repeat(((a + 1) * 0.5)[:, None], nb, 1)
    VV = np.repeat(b[None, :], na, 0)
    md = G.MeshData()
    G.sheet(md, P, thick=0.0055, mat=0, uv=(UU, VV), flip=True)
    piv = top[na // 2]
    return [part(name, md, [MT.cape_cloth(color, stripe, emblem)], pivot=piv,
                 jiggle={"length": 0.45, "amount": 0.8, "dir": (-0.5, 0, -1.0)})]


# ----------------------------------------------------------------------------- tool belt
def soft_box(md, c, size, R=None, mat=0, p=4.5, nu=28, nv=14, uv_scale=1.0, taper=0.0):
    """Rounded box (superellipsoid): the soft-cornered block used for pouches and loops.
    size = full extents along local x, y, z.  taper narrows the bottom (-y) end."""
    def superq(D):
        q = (np.abs(D) ** p).sum(-1, keepdims=True) ** (1.0 / p)
        E = D / np.maximum(q, 1e-9)
        if taper:
            E = E * np.concatenate([1 - taper * 0.5 * (1 - E[..., 1:2]), np.ones_like(E[..., :1]), 1 - taper * 0.5 * (1 - E[..., 1:2])], -1)
        return E
    return G.ellipsoid(md, c, np.asarray(size, dtype=float) * 0.5, nu=nu, nv=nv, mat=mat, R=R, deform=superq, uv_scale=uv_scale)


def _upright(ctx, S):
    """Vertical frame at body point S: (N_h horizontal outward, T horizontal to the gim's left, Z up)."""
    N = ctx.surf.normal(S[None])[0]
    Nh = unit(np.array([N[0], N[1], 0.0]))
    Z = np.array([0, 0, 1.0])
    T = np.cross(Z, Nh)
    return Nh, T, Z


def _stand_off(ctx, pts_fn, start=0.0, clear=0.003, step=0.003):
    """Smallest offset d >= start for which every point of pts_fn(d) stays `clear` outside the body."""
    d = start
    for _ in range(80):
        if ctx.surf.F(pts_fn(d)).min() >= clear:
            break
        d += step
    return d


def wrench_outline(L=0.150, rh=0.021, ws=0.0075, jaw=0.017, depth=0.022, tilt=0.30, n_arc=18):
    """Double open-ended spanner outline (CCW), long axis on +y."""
    beta = math.asin(ws / rh)
    pts = []

    def head(cy, a0, a1, phi):
        g = math.asin(jaw * 0.5 / rh)
        d = np.array([math.cos(phi), math.sin(phi)])
        c = np.array([0.0, cy])
        for a in np.linspace(a0, phi - g, n_arc // 2 + 2):
            pts.append(c + rh * np.array([math.cos(a), math.sin(a)]))
        p1 = c + rh * np.array([math.cos(phi - g), math.sin(phi - g)])
        p4 = c + rh * np.array([math.cos(phi + g), math.sin(phi + g)])
        pts.append(p1 - d * depth)
        pts.append(p4 - d * depth)
        for a in np.linspace(phi + g, a1, n_arc // 2 + 2):
            pts.append(c + rh * np.array([math.cos(a), math.sin(a)]))

    h = L * 0.5
    head(h, -math.pi / 2 + beta, 1.5 * math.pi - beta, math.pi / 2 - tilt)
    head(-h, math.pi / 2 + beta, 2.5 * math.pi - beta, 1.5 * math.pi - tilt)
    return np.array(pts)


@register
def tool_belt(ctx, z0=-0.258, pitch=-0.02, width=0.050, thick=0.011, color="#8b5a36", dark="#6e4428",
              metal="#c9ccd2", handle="#e0a92e", n=120, name="belt",
              buckle_az=-0.06, pouches=(-0.74, 1.22), driver_az=-1.30, wrench_az=0.74):
    """Leather tool belt: stitched strap that hugs the body, a framed buckle with prong, the strap
    tip passing through a keeper, two flapped pouches with rivets, a screwdriver in a loop and a
    spanner hanging from a ring.  Tools hang vertically and are stood off the body automatically."""
    surf = ctx.surf
    P, t, UU, VV, C = _band_part(ctx, z0, pitch, 0.0, width, thick, n, 7, round_=7.0)
    md = G.MeshData()
    mats = [MT.leather(color), MT.leather(dark, stitch=False), MT.metal(metal, 0.3), MT.matte(handle, rough=0.45),
            MT.matte("#1a1512", rough=0.8), MT.leather(color, stitch=False)]
    G.sheet(md, P, thick=t, closed_u=True, mat=0, uv=(UU, VV))
    Tt, Nn, Bb = surf.frames(C)

    def at(az):
        i = int(round((az % TAU) / TAU * n)) % n
        return C[i], Tt[i], Nn[i], Bb[i]

    # ---- buckle
    S, T, N, B = at(buckle_az)
    O = S + N * (thick + 0.0045)
    fr = G.superellipse(28, 0.040, 0.040, 5.0)
    G.tube(md, O + fr[:, :1] * T + fr[:, 1:2] * B, 0.0060, nseg=8, closed=True, mat=2, up=tuple(N))
    G.tube(md, np.array([O - T * 0.038 + N * 0.003, O + N * 0.0065, O + T * 0.041 + N * 0.004]), 0.0036, nseg=6, mat=2,
           up=tuple(B))
    # ---- strap tip lying over the belt, keeper loop, punched holes
    a0, a1 = buckle_az + 0.02, buckle_az + 0.50
    P2, t2, U2, V2, C2 = _band_part(ctx, z0, pitch, 0.0, width * 0.96, thick * 0.8, 26, 7, round_=7.0, az0=a0, az1=a1,
                                    lift=thick * 0.95)
    G.sheet(md, P2, thick=t2, mat=0, uv=(U2, V2))
    S, T, N, B = at(buckle_az + 0.20)
    th = np.linspace(0, TAU, 20, endpoint=False)
    ring = S + N[None] * (thick * 1.0 + (thick * 0.95 + 0.004) * np.clip(np.sin(th) * 3.0, -1, 1) * 0.5 + 0.004)[:, None] \
        + B[None] * ((width * 0.5 + 0.004) * np.clip(np.cos(th) * 1.6, -1, 1))[:, None]
    G.tube(md, ring, 0.0045, nseg=6, closed=True, mat=1, up=tuple(T), squash=0.6)
    for k in range(3):
        S, T, N, B = at(buckle_az + 0.29 + 0.065 * k)
        G.ellipsoid(md, S + N * (thick * 1.75 + 0.0015), (0.0038, 0.0038, 0.0012), nu=10, nv=4, mat=4,
                    R=np.stack([T, B, N], 1))
    # ---- pouches
    for k, az in enumerate(pouches):
        S, T, N, B = at(az)
        Nh, Th, Z = _upright(ctx, S)
        w, h, d = (0.135, 0.135, 0.058) if k == 0 else (0.100, 0.115, 0.052)
        R = np.stack([Th, Z, Nh], 1)
        cz = np.array([0, 0, 0.016 - h * 0.5])
        fn = lambda off: S + cz + Nh * (off + d * 0.5) + np.array([[sx * w * 0.5, sy * h * 0.5, -d * 0.5] for sx in (-1, 0, 1) for sy in (-1, 0, 1)]) @ R.T
        off = _stand_off(ctx, fn, thick * 0.6)
        c = S + cz + Nh * (off + d * 0.5)
        soft_box(md, c, (w, h, d), R=R, mat=5, taper=0.10, nu=24, nv=12)
        soft_box(md, c + Z * (h * 0.27) + Nh * 0.003, (w * 1.07, h * 0.50, d * 1.10), R=R, mat=1, p=5.0, nu=24, nv=12)
        G.ellipsoid(md, c + Z * (h * 0.10) + Nh * (d * 0.55 + 0.004), (0.0085, 0.0085, 0.0045), nu=12, nv=5, mat=2, R=R)
        soft_box(md, S + Nh * (thick + 0.004) + Z * 0.004, (w * 0.5, width * 1.25, 0.012), R=R, mat=1, p=5.0, nu=16, nv=8)
    # ---- screwdriver in a loop
    S, T, N, B = at(driver_az)
    Nh, Th, Z = _upright(ctx, S)
    R = np.stack([Th, Nh, Z], 1)
    prof = np.array([(0.0005, 0.050), (0.006, 0.0495), (0.0098, 0.046), (0.0112, 0.040), (0.0108, 0.030), (0.0092, 0.020),
                     (0.0100, 0.010), (0.0112, 0.002), (0.0105, -0.006), (0.0070, -0.010), (0.0060, -0.0105),
                     (0.0060, -0.018), (0.0036, -0.019), (0.0036, -0.085), (0.0005, -0.094)])
    fn = lambda off: S + Nh * off + np.array([[0, 0, zz] for zz in (0.09, 0.06, 0.03, 0.0, -0.03)])
    off = _stand_off(ctx, fn, thick + 0.012, clear=0.020)
    tmp = G.MeshData()

    def flute(Tm, Rr, Zz):
        grip = (Zz > 0.0) & (Zz < 0.045)
        return Rr * (1 - 0.07 * grip * (0.5 + 0.5 * np.cos(6 * Tm))), Zz
    G.revolve(tmp, prof[:9], nseg=24, mat=3, axis_mod=flute)
    G.revolve(tmp, prof[8:12], nseg=24, mat=4)
    def blade(Tm, Rr, Zz):
        k = smoothstep(-0.066, -0.090, Zz)
        return Rr * (1 + 0.8 * k * np.abs(np.cos(Tm)) - 0.75 * k * np.abs(np.sin(Tm))), Zz
    G.revolve(tmp, prof[11:], nseg=16, mat=2, axis_mod=blade)
    for k_, V_ in enumerate(tmp.V):
        tmp.V[k_] = V_ * 1.55
    tmp.transform(R, S + Nh * off + Z * 0.012)
    md.merge(tmp)
    soft_box(md, S + Nh * (off * 0.55 + 0.004) - Z * 0.004, (0.046, 0.034, off + 0.022), R=np.stack([Th, Z, Nh], 1), mat=1,
             p=5.0, nu=16, nv=8)
    # ---- spanner hanging from a ring
    S, T, N, B = at(wrench_az)
    Nh, Th, Z = _upright(ctx, S)
    out = wrench_outline(L=0.185, rh=0.027, ws=0.0095, jaw=0.022, depth=0.028)
    ca, sa = math.cos(0.12), math.sin(0.12)
    out = np.stack([out[:, 0] * ca - out[:, 1] * sa, out[:, 0] * sa + out[:, 1] * ca], 1)
    Ow = S - Z * 0.050
    fn = lambda off: Ow + Nh * off + out[:, :1] * Th + out[:, 1:2] * Z
    off = _stand_off(ctx, fn, thick + 0.006, clear=0.004)
    G.plate(md, out, 0.0095, bevel=0.0022, mat=2,
            frame=lambda xy, hh: Ow + Nh * off + xy[:, :1] * Th + xy[:, 1:2] * Z + hh[:, None] * Nh)
    soft_box(md, S + Nh * (off * 0.5 + 0.006) + Z * 0.002, (0.022, width * 1.2, off + 0.016), R=np.stack([Th, Z, Nh], 1),
             mat=1, p=5.0, nu=16, nv=8)
    return [part(name, md, mats, sharp=35.0)]


# ----------------------------------------------------------------------------- sun visor
@register
def visor(ctx, color="#2f6fe0", band="#f4f2ec", z0=0.292, pitch=0.03, width=0.058, thick=0.016, half=1.05,
          length=0.200, droop=0.012, curve=0.065, stitch="#ffffff", under=None, n=120, name="visor"):
    """Sports visor: a towelling band round the head with a stiff, curved, stitched peak in front.
    The head shows through the open top (the workers' "game face" headgear)."""
    surf = ctx.surf
    P, t, UU, VV, C = _band_part(ctx, z0, pitch, 0.0, width, thick, n, 7, round_=4.0)
    md = G.MeshData()
    mats = [MT.rib(band, ribs_per_unit=95.0, terry=True, depth=0.35),
            MT.stitched(color, thread=stitch, rows=(0.93,), rough=0.75, row_w=0.02),
            MT.cloth(under or color, rough=0.9)]
    G.sheet(md, P, thick=t, closed_u=True, mat=0, uv=(UU, VV))
    # peak: starts under the band's lower edge and sweeps forward
    nb, nr = 41, 8
    a = np.linspace(-1, 1, nb)
    b = np.linspace(0, 1, nr) ** 0.9
    Cb = surf.plane_ring(nb, z0=z0, pitch=pitch, az0=-half, az1=half)
    T, N, B = surf.frames(Cb, closed=False)
    base = surf.wrap(Cb - B * (width * 0.30), thick * 0.55)
    out = length * (1 - np.abs(a) ** 2.4) ** 0.70
    fwd = unit(np.stack([N[:, 0] * 0.55 + 0.45, N[:, 1] * 0.55, np.zeros(nb)], 1))
    Pp = base[:, None, :] + fwd[:, None, :] * (out[:, None] * b[None, :])[..., None]
    Pp[..., 2] += (-droop * b[None, :] ** 1.3 - curve * (a[:, None] ** 2) * b[None, :] + 0.010 * np.sin(b[None, :] * math.pi))
    Pp[:, 0] = base - fwd * 0.01
    UU2 = np.repeat((a * half * 0.35)[:, None], nr, 1)
    VV2 = np.repeat(b[None, :], nb, 0)
    mp = G.MeshData()
    G.sheet(mp, Pp, thick=0.020 * (1 - 0.45 * b[None, :] ** 2) * np.ones((nb, 1)), mat=1, mat_in=2, uv=(UU2, VV2), flip=True)
    piv = base[nb // 2]
    return [part(name, md, mats), part(name + "_peak", mp, mats, pivot=piv, parent=name,
                                       jiggle={"length": length, "amount": 0.15, "dir": (1, 0, 0)})]
