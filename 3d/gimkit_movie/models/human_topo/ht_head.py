"""ht_head -- the head: one welded quad cage (neck, jaw, face, cranium) with the
eyes, mouth and ears modelled into the topology as concentric edge loops, plus
eyeballs, brows, lashes, teeth and tongue. The cage is a pure function of an
expression dict, so every facial shape key is simply the same cage rebuilt
with one control at 1.0.
"""
import math
from ht_core import (Cage, ss, lerp, vlerp, interp, sinterp, superellipse, grid_perimeter,
                     wnorm, clamp)

M = 22            # columns round the head (0 = front centre, 11 = back centre)
KH = M // 2
D = math.radians

#        zf      zs      zb      xf      xb      b       cx      nf   nb   t0  t1
ROWS = [
    (-0.085, -0.085, -0.085, 0.017, -0.071, 0.043, -0.027, 2.0, 2.0, 0, 90),   # 0 neck base
    (-0.045, -0.045, -0.040, 0.018, -0.070, 0.042, -0.026, 2.0, 2.0, 0, 90),   # 1 neck
    (-0.016, -0.004, 0.022, 0.024, -0.072, 0.046, -0.024, 2.0, 2.0, 0, 90),    # 2 neck top
    (-0.007, 0.018, 0.040, 0.058, -0.090, 0.066, -0.018, 2.1, 2.0, 0, 80),     # 3 under jaw
    (0.003, 0.040, 0.058, 0.090, -0.112, 0.088, -0.012, 2.05, 2.1, 8, 72),      # 4 jaw line
    (0.026, 0.060, 0.080, 0.1020, -0.125, 0.103, -0.012, 2.25, 2.1, 10, 80),    # 5 chin
    (0.054, 0.082, 0.105, 0.1040, -0.133, 0.1115, -0.012, 2.5, 2.2, 25, 95),    # 6 mouth line
    (0.078, 0.102, 0.130, 0.1045, -0.138, 0.1145, -0.012, 2.8, 2.2, 35, 100),  # 7 nose base
    (0.092, 0.118, 0.152, 0.1050, -0.141, 0.1150, -0.012, 2.8, 2.2, 40, 100),  # 8 nose
    (0.106, 0.134, 0.174, 0.1050, -0.142, 0.1155, -0.012, 2.8, 2.2, 40, 100),  # 9 lower orbit
    (0.131, 0.152, 0.196, 0.1060, -0.142, 0.1160, -0.012, 2.8, 2.2, 40, 100),  # 10 eye line
    (0.156, 0.172, 0.217, 0.1080, -0.140, 0.1170, -0.012, 2.8, 2.2, 40, 100),  # 11 upper orbit
    (0.174, 0.190, 0.235, 0.1095, -0.136, 0.1175, -0.012, 2.8, 2.2, 40, 100),  # 12 brow
    (0.200, 0.214, 0.252, 0.1085, -0.128, 0.1175, -0.012, 2.7, 2.2, 40, 100),  # 13 forehead
    (0.232, 0.242, 0.270, 0.1020, -0.116, 0.1140, -0.012, 2.5, 2.2, 40, 100),  # 14
    (0.264, 0.270, 0.287, 0.0860, -0.096, 0.1020, -0.012, 2.3, 2.1, 40, 100),  # 15
    (0.290, 0.293, 0.300, 0.0560, -0.064, 0.0700, -0.012, 2.1, 2.0, 40, 100),  # 16 crown ring
]
NR = len(ROWS)
CROWN_Z = 0.309

# front columns 1..5 as a fraction of the half-width (y / b), per row
U_FACE = {
    3: (0.14, 0.28, 0.50, 0.77, 0.95),
    4: (0.13, 0.27, 0.50, 0.77, 0.95),
    5: (0.15, 0.31, 0.54, 0.79, 0.95),
    6: (0.16, 0.32, 0.55, 0.80, 0.955),
    7: (0.115, 0.25, 0.52, 0.80, 0.955),
    8: (0.095, 0.22, 0.50, 0.80, 0.955),
    9: (0.10, 0.21, 0.50, 0.81, 0.955),
    10: (0.10, 0.21, 0.50, 0.81, 0.955),
    11: (0.10, 0.21, 0.50, 0.81, 0.955),
    12: (0.10, 0.21, 0.50, 0.81, 0.955),
    13: (0.11, 0.23, 0.50, 0.80, 0.955),
}
PHI_NECK = (14, 28, 42, 56, 68)
PHI_REAR = (80, 96, 113, 133, 156, 180)

# face landmarks (head-local metres at scale 1; x forward, z up from the chin)
EYE_Y, EYE_Z, EYE_R = 0.0575, 0.131, 0.0335
EYE_A, EYE_HU, EYE_HL = 0.0250, 0.0152, 0.0132
MOUTH_Z, MOUTH_W = 0.054, 0.029
JAW_PIVOT = (-0.025, 0.0, 0.095)

# shape keys: name -> expression dict (see build_head_cage)
FACE_KEYS = {
    "blink_L": {"blink_L": 1}, "blink_R": {"blink_R": 1},
    "wide_L": {"wide_L": 1}, "wide_R": {"wide_R": 1},
    "squint_L": {"squint_L": 1}, "squint_R": {"squint_R": 1},
    "brow_up_L": {"brow_up_L": 1}, "brow_up_R": {"brow_up_R": 1},
    "brow_down_L": {"brow_down_L": 1}, "brow_down_R": {"brow_down_R": 1},
    "brow_angry_L": {"brow_angry_L": 1}, "brow_angry_R": {"brow_angry_R": 1},
    "brow_sad_L": {"brow_sad_L": 1}, "brow_sad_R": {"brow_sad_R": 1},
    "mouth_open": {"open": 1}, "smile": {"smile": 1}, "frown": {"frown": 1},
    "mouth_wide": {"wide": 1}, "mouth_O": {"O": 1}, "mouth_press": {"press": 1},
}

# material slots of the head mesh
SKIN, LIP, MOUTH_IN, LASH, BROW, TEETH, TONGUE = range(7)


class HeadShape:
    """Parametric head surface. `opt` (spec['face']) may hold:
    width, jaw, chin, cheek (multipliers ~1.0), eye_size, eye_gap, nose, ear,
    brow_thick, lip (multipliers), eye_tilt (radians)."""

    def __init__(self, origin, scale=1.0, opt=None):
        self.o = origin
        self.s = scale
        self.opt = dict(opt or {})
        g = self.opt.get
        width, jaw, chin = g("width", 1.0), g("jaw", 1.0), g("chin", 1.0)
        rows = []
        for i, r in enumerate(ROWS):
            r = list(r)
            r[5] *= width
            if 3 <= i <= 6:
                r[5] *= jaw
            if i in (4, 5):
                r[3] = lerp(0.085, r[3], chin) if chin < 1 else r[3] + 0.006 * (chin - 1)
            rows.append(tuple(r))
        self.rows = rows
        self.eye_y = EYE_Y * g("eye_gap", 1.0)
        self.eye_k = g("eye_size", 1.0)
        self.eye_r = EYE_R * (0.5 + 0.5 * self.eye_k)

    # ---- frames
    def to_body(self, p):
        return (self.o[0] + self.s * p[0], self.o[1] + self.s * p[1], self.o[2] + self.s * p[2])

    def row(self, v):
        v = clamp(v, 0.0, NR - 1.0)
        i = min(int(v), NR - 2)
        t = v - i
        a, b = self.rows[i], self.rows[i + 1]
        return tuple(a[k] + (b[k] - a[k]) * t for k in range(11))

    def col_phi(self, i, k):
        """Section angle of column k (0..11) on row i."""
        if k == 0:
            return 0.0
        if k >= 6:
            return D(PHI_REAR[k - 6])
        if i <= 2:
            return D(PHI_NECK[k - 1])
        u = U_FACE[min(max(i, 3), 13)][k - 1]
        nf = self.rows[i][7]
        return math.asin(min(1.0, u ** (nf / 2.0)))

    def surf(self, v, phi):
        """Head-local point on the bare head at row parameter v, section angle phi (0..pi)."""
        zf, zs, zb, xf, xb, b, cx, nf, nb, t0, t1 = self.row(v)
        x, y = superellipse(phi, xf - cx, cx - xb, b, nf, nb)
        T = 1.0 - ss(D(t0), D(t1), phi)
        z = zf * T + zs * (1.0 - T)
        z = lerp(z, zb, ss(D(100), D(180), phi))
        return (x + cx, y, z)

    def v_of_z(self, z):
        """Row parameter whose front height is z."""
        zs_ = [r[0] for r in self.rows]
        for i in range(NR - 1):
            if zs_[i] <= z <= zs_[i + 1]:
                return i + (z - zs_[i]) / (zs_[i + 1] - zs_[i])
        return 0.0 if z < zs_[0] else NR - 1.0

    def surf_x(self, y, z):
        """Forward x of the face surface at lateral y, height z (front of the face only)."""
        zf, zs, zb, xf, xb, b, cx, nf, nb, t0, t1 = self.row(self.v_of_z(z))
        u = min(abs(y) / b, 0.999)
        return cx + (xf - cx) * (1.0 - u ** nf) ** (1.0 / nf)


def _e(e, name, side=None):
    if side is None:
        return e.get(name, 0.0)
    return e.get(name + ("_L" if side > 0 else "_R"), 0.0)


def build_head_cage(hs, e=None, with_ears=True):
    """Head cage in body space for expression dict `e`.

    e keys (all 0..1): blink_L/R, wide_L/R, squint_L/R, brow_up_L/R,
    brow_down_L/R, brow_angry_L/R, brow_sad_L/R, open, smile, frown, wide, O, press.
    """
    e = e or {}
    c = Cage("Head")
    HEADW, NECKW = {"Head": 1.0}, {"Neck": 1.0}
    smile, frown, mopen, wide, O, press = (e.get(k, 0.0) for k in ("smile", "frown", "open", "wide", "O", "press"))
    ek = hs.eye_k

    # ------------------------------------------------------------ base grid
    G = []
    P = {}
    for i in range(NR):
        row = []
        for j in range(M):
            k = j if j <= KH else M - j
            side = 1 if j <= KH else -1
            p = hs.surf(i, hs.col_phi(i, k))
            p = (p[0], p[1] * side, p[2])
            # skin weights: neck / head / jaw
            if i == 0:
                w = {"Neck": 0.75, "Chest": 0.25}
            elif i == 1:
                w = {"Neck": 1.0}
            elif i == 2:
                w = {"Neck": 0.6, "Head": 0.4}
            elif i == 3:
                w = {"Neck": 0.22, "Head": 0.78}
            else:
                w = {"Head": 1.0}
            jw = 0.0
            if i in (4, 5):
                jw = (1.0, 1.0, 1.0, 1.0, 0.6, 0.25)[k] if k <= 5 else 0.0
            elif i == 3:
                jw = (0.6, 0.6, 0.6, 0.45, 0.25, 0.1)[k] if k <= 5 else 0.0
            elif i == 6:
                jw = (0, 0, 0.5, 0.3, 0.12, 0.0)[k] if k <= 5 else 0.0
            if jw > 0:
                w = wnorm({**{b_: v_ * (1 - jw) for b_, v_ in w.items()}, "Jaw": jw})
            idx = c.v(p, w)
            P[(i, j)] = idx
            row.append(idx)
        G.append(row)

    def gid(i, k, side):
        return G[i][k if side > 0 else (M - k) % M]

    def mv(i, k, d, both=True):
        for side in ((1, -1) if (both and k not in (0, KH)) else (1,)):
            c.move(gid(i, k, side), (d[0], d[1] * side, d[2]))

    # ------------------------------------------------------- feature sculpt
    nose = hs.opt.get("nose", 1.0)
    mv(8, 0, (0.033 * nose, 0, -0.003))        # tip
    mv(7, 0, (0.0100 * nose, 0, 0.004))        # columella / base
    mv(9, 0, (0.0150 * nose, 0, 0.000))        # bridge
    mv(10, 0, (0.0035 * nose, 0, 0))           # nasion
    mv(11, 0, (0.0020, 0, 0))
    mv(12, 0, (0.0020, 0, 0))
    mv(8, 1, (0.0170 * nose, 0.004, -0.006))   # nostril wings
    mv(7, 1, (0.0010 * nose, 0.001, 0.002))
    mv(9, 1, (0.0030 * nose, -0.001, 0))
    mv(10, 1, (-0.0010, 0, 0))
    mv(10, 2, (-0.0050, 0, 0))                 # inner eye corner sits deep
    mv(9, 2, (-0.0015, 0, 0))
    mv(11, 2, (-0.0010, 0, 0))
    for k in (2, 3, 4):                        # brow ridge
        mv(12, k, (0.0025, 0, 0))
    mv(9, 3, (0.0020, 0, -0.001))              # cheek under the eye
    mv(8, 3, (0.0030, 0, 0))
    mv(8, 2, (0.0015, 0, 0))
    mv(5, 0, (0.0045, 0, 0.002))               # chin boss
    mv(5, 1, (0.0035, 0, 0.001))
    mv(4, 0, (0.0020, 0, 0))
    mv(6, 2, (0.0010 - 0.002 * smile, 0.003 * smile, 0.004 * smile - 0.002 * frown))
    mv(7, 2, (0.0020 * smile, 0.002 * smile, 0.003 * smile))
    mv(7, 3, (0.0035 * smile, 0.001 * smile, 0.004 * smile))   # cheeks rise with a smile
    mv(8, 3, (0.0030 * smile, 0, 0.003 * smile))
    mv(6, 3, (0.0, 0.002 * smile, 0.003 * smile))
    for side in (1, -1):                        # squint / smile pushes the lower orbit up
        sq = _e(e, "squint", side) + 0.35 * smile
        c.move(gid(9, 3, side), (0.001 * sq, 0, 0.004 * sq))

    for (ia, ka, ib, kb, val) in ((8, 0, 7, 0, 0.4), (8, 0, 8, 1, 0.5), (8, 1, 7, 1, 0.4)):
        for side in (1, -1):
            a_, b_ = gid(ia, ka, side), gid(ib, kb, side)
            c.cr[(min(a_, b_), max(a_, b_))] = val

    # ------------------------------------------------------------- face holes
    holes = set()
    for i in (9, 10):
        for j in (2, 3, M - 4, M - 3):
            holes.add((i, j))
    for i in (5, 6):
        for j in (M - 2, M - 1, 0, 1):
            holes.add((i, j))
    if with_ears:
        for i in (6, 7, 8, 9):
            holes.add((i, 7))
            holes.add((i, M - 8))
    for i in range(NR - 1):
        for j in range(M):
            if (i, j) not in holes:
                c.quad(G[i][j], G[i][(j + 1) % M], G[i + 1][(j + 1) % M], G[i + 1][j], SKIN)
    # crown cap: 4 x 7 grid (front edge = columns -2..2)
    top = [G[NR - 1][j % M] for j in range(-2, M - 2)]
    zc = CROWN_Z - (ROWS[-1][0] + ROWS[-1][2]) / 2.0
    c.cap(top, 4, 7, 0, bulge=(0, 0, zc * 1.0), m=SKIN, w=HEADW)
    c.tags["grid"] = G

    # ------------------------------------------------------------------ eyes
    eye_centres = {}
    for side in (1, -1):
        j0 = 2 if side > 0 else M - 4
        ids, roles = grid_perimeter(G, 9, 11, j0, j0 + 2, M)
        ye, ze, R = hs.eye_y, EYE_Z, hs.eye_r
        xc = hs.surf_x(ye, ze) - 0.0005 - R
        eye_centres[side] = (xc, ye * side, ze)
        blink, wd, sq = _e(e, "blink", side), _e(e, "wide", side), _e(e, "squint", side)
        sq = sq + 0.3 * smile
        a = EYE_A * ek
        hu = EYE_HU * ek * (1.0 + 0.28 * wd - 0.10 * sq)
        hl = EYE_HL * ek * (1.0 + 0.10 * wd - 0.35 * sq)
        tilt = hs.opt.get("eye_tilt", 0.05)
        FX = {(-1, 0): (-1.0, -0.12), (-1, 1): (-0.64, 0.78), (0, 1): (0.0, 1.0), (1, 1): (0.64, 0.86),
              (1, 0): (1.0, 0.10), (1, -1): (0.62, -0.84), (0, -1): (0.0, -1.0), (-1, -1): (-0.62, -0.74)}

        def sphere_x(dy, dz, rr):
            q = rr * rr - dy * dy - dz * dz
            return xc + math.sqrt(q) if q > 0 else xc

        def lid_pt(role, ring):
            fx, fz = FX[role]
            dy = fx * a
            dz_open = fz * (hu if fz > 0 else hl) + tilt * dy
            if role[1] == 0:
                dz_open = fz * EYE_HU * ek + tilt * dy
            zcl = -0.50 * EYE_HL * ek - 0.002 * (1 - fx * fx) + tilt * dy
            if role[1] > 0:
                dz = lerp(dz_open, zcl + 0.0006, blink)
            elif role[1] < 0:
                dz = lerp(dz_open, zcl - 0.0006, blink)
            else:
                dz = lerp(dz_open, zcl, blink * 0.5)
            if ring == 1:       # lid fold: between orbit and lash line
                k1 = 1.50
                dzo = dz_open * k1
                if role[1] > 0:
                    dzo = lerp(dzo, dz_open * 1.15, blink * 0.5)
                dyo = dy * 1.32
                sx = sphere_x(dy, dz, R + 0.0015)
                x = lerp(hs.surf_x(ye + dyo, ze + dzo) - 0.002, sx + 0.004, 0.55)
                return (x, (ye + dyo) * side, ze + dzo)
            x = sphere_x(dy, dz, R + 0.0012)
            if ring == 3:
                x -= 0.010
            return (x, (ye + dy) * side, ze + dz)

        rel = []
        for (j, i) in roles:
            jm = j % M
            k = jm if side > 0 else M - jm
            rel.append((k - 3, i - 10))
        r1 = c.ring([lid_pt(r, 1) for r in rel], HEADW)
        r2 = c.ring([lid_pt(r, 2) for r in rel], HEADW)
        r3 = c.ring([lid_pt(r, 3) for r in rel], HEADW)
        c.bridge(ids, r1, SKIN)
        c.bridge(r1, r2, SKIN)
        c.bridge(r2, r3, SKIN)
        c.crease(r2, 1.0)
        c.vcrease([r2[n] for n, r in enumerate(rel) if r[1] == 0], 1.0)

        # upper lash line: a dark tapered ribbon riding the upper lid margin
        order = [(-1, 0), (-1, 1), (0, 1), (1, 1), (1, 0)]
        thick = [0.0020, 0.0040, 0.0048, 0.0048, 0.0036]
        la, lb = [], []
        for n_, role in enumerate(order):
            p = lid_pt(role, 2)
            dy, dz = (p[1] * side - ye), (p[2] - ze)
            l = math.hypot(dy, dz) or 1.0
            uy, uz = dy / l * 0.35, abs(dz) / l + 0.6
            ul = math.hypot(uy, uz)
            uy, uz = uy / ul, uz / ul
            t = thick[n_] * ek
            pa = (p[0] + 0.0016, p[1] - 0.0 * side, p[2] - 0.0007)
            y2, z2 = (p[1] * side + uy * t), p[2] + uz * t
            pb = (sphere_x(y2 - ye, z2 - ze, R + 0.0012) + 0.0030, y2 * side, z2)
            la.append(pa)
            lb.append(pb)
        # outer flick
        p = lid_pt((1, 0), 2)
        la.append((p[0] - 0.0030, p[1] + 0.0040 * ek * side, p[2] + 0.0022 * ek))
        lb.append((p[0] - 0.0030, p[1] + 0.0045 * ek * side, p[2] + 0.0036 * ek))
        A = c.ring(la, HEADW)
        B = c.ring(lb, HEADW)
        # give the ribbon a little thickness (box section)
        A2 = c.ring([(q[0] - 0.003, q[1], q[2]) for q in la], HEADW)
        B2 = c.ring([(q[0] - 0.004, q[1], q[2]) for q in lb], HEADW)
        c.bridge(A, B, LASH, closed=False)
        c.bridge(B, B2, LASH, closed=False)
        c.bridge(A2, A, LASH, closed=False)
        c.crease(A, 1.0, closed=False)
        c.crease(B, 1.0, closed=False)

        # ---------------------------------------------------------- brows
        bt = hs.opt.get("brow_thick", 1.0)
        up_, dn_, ang, sad = (_e(e, "brow_" + n, side) for n in ("up", "down", "angry", "sad"))
        ts = (0.0, 0.25, 0.5, 0.75, 1.0)
        arch = (-0.0062, -0.0018, 0.0016, 0.0030, 0.0018)
        hh = (0.0115, 0.0122, 0.0112, 0.0090, 0.0050)
        stations = []
        for n_, t in enumerate(ts):
            y = 0.020 + t * 0.070
            z = 0.1690 + arch[n_]
            z += up_ * (0.009 + 0.002 * t) - dn_ * 0.006
            z += ang * lerp(-0.0095, 0.0035, t) + sad * lerp(0.0085, -0.0045, t)
            y += -0.003 * ang * (1 - t) + 0.001 * sad * (1 - t)
            h = hh[n_] * bt
            x = hs.surf_x(y, z) + 0.0030
            dx = 0.0045
            stations.append([(x - 0.006, y * side, z - h / 2), (x + dx, y * side, z - h / 2),
                             (x + dx, y * side, z + h / 2), (x - 0.006, y * side, z + h / 2)])
        rs = [c.ring(st, HEADW) for st in stations]
        c.loft(rs, BROW)
        c.quad(*rs[0], BROW)
        c.quad(*rs[-1], BROW)
        for r in rs:
            c.crease(r, 0.6)
        for q in range(4):
            c.crease([r[q] for r in rs], 0.75 if q in (1, 2) else 0.2, closed=False)

    # ----------------------------------------------------------------- mouth
    ids, roles = grid_perimeter(G, 5, 7, -2, 2, M)
    lipk = hs.opt.get("lip", 1.0)
    z0 = MOUTH_Z
    W = MOUTH_W * hs.opt.get("mouth", 1.0)
    cy = W * (1.0 + 0.24 * smile + 0.20 * wide - 0.45 * O - 0.06 * frown - 0.05 * press)
    cz = z0 + 0.0095 * smile - 0.0080 * frown + 0.0015 * wide
    cxo = -0.0045 * smile - 0.003 * wide + 0.004 * O
    o_dn = 0.022 * mopen + 0.0045 * wide + 0.013 * O + 0.0035 * smile
    o_up = 0.0030 * mopen + 0.0025 * wide + 0.0045 * O + 0.0020 * smile
    gap = 0.0007 * (1.0 - press)
    hu = 0.0036 * lipk * (1 - 0.30 * wide - 0.20 * smile + 0.35 * O - 0.5 * press)
    hl = 0.0050 * lipk * (1 + 0.30 * O - 0.20 * wide - 0.10 * smile - 0.5 * press)
    TT = {-2: -0.74, -1: -0.38, 0: 0.0, 1: 0.38, 2: 0.74}

    def prof(tab, t):
        return interp(abs(t), (0.0, 0.38, 0.74, 1.0), tab)

    def mouth_pt(cc, d, ring):
        # cc: column -2..2, d: +1 upper, 0 corner, -1 lower
        t = TT[cc] if d != 0 else (1.0 if cc > 0 else -1.0)
        at = abs(t)
        if d == 0:
            z = cz
        elif d > 0:
            z = lerp(z0 + gap + o_up + 0.0015 * smile, cz, at ** 2.0)
        else:
            z = lerp(z0 - gap - o_dn, cz, at ** 2.2)
        y = t * cy
        xs = hs.surf_x(y, z0) + cxo * at
        if ring == 1:
            y = t * (cy + 0.0035)
            if d > 0:
                z += hu * prof((0.82, 1.0, 0.62, 0.0), t)
            elif d < 0:
                z -= hl * prof((1.0, 0.92, 0.55, 0.0), t)
            x = hs.surf_x(y, z0) + cxo * at + (0.0022 + 0.004 * O) * (1 - at * at) - (0.0012 if d == 0 else 0)
        elif ring == 2:
            x = xs + (0.0040 + 0.006 * O) * (1 - at ** 2) + (0.0008 if d < 0 else 0.0)
            if d == 0:
                x -= 0.0015
        elif ring == 3:
            x = xs + (0.0040 + 0.006 * O) * (1 - at ** 2) - 0.0075
            z += 0.0022 * d
        else:
            x = xs - 0.030
            y = t * cy * 0.92
            z = z0 + (0.0125 if d > 0 else (-0.015 - 0.8 * o_dn) if d < 0 else -0.002)
        return (x, y, z)

    def mouth_w(cc, d):
        if d < 0:
            return {"Jaw": 0.9 if abs(cc) == 2 else 1.0, "Head": 0.1 if abs(cc) == 2 else 0.0}
        if d == 0:
            return {"Jaw": 0.5, "Head": 0.5}
        return HEADW

    rel = []
    for (j, i) in roles:
        rel.append((j, i - 6))
    rings = []
    for ring in (1, 2, 3, 4):
        rings.append(c.ring([mouth_pt(cc, d, ring) for cc, d in rel], [wnorm(mouth_w(cc, d)) for cc, d in rel]))
    c.bridge(ids, rings[0], SKIN)
    c.bridge(rings[0], rings[1], LIP)
    c.bridge(rings[1], rings[2], MOUTH_IN)
    c.bridge(rings[2], rings[3], MOUTH_IN)
    c.cap(rings[3], 4, 2, 0, bulge=(-0.02, 0, 0), m=MOUTH_IN, w={"Head": 0.6, "Jaw": 0.4})
    c.crease(rings[1], 1.0)
    c.vcrease([rings[1][n] for n, r in enumerate(rel) if r[1] == 0], 1.0)
    c.crease(rings[0], 0.25)
    c.tags["mouth_line"] = rings[1]

    # teeth: two curved slabs (upper rides the head, lower rides the jaw)
    def teeth(zt, zb, w, dxb, mat=TEETH):
        fr, bk = [], []
        ys = (-0.021, -0.013, 0.0, 0.013, 0.021)
        for y in ys:
            x = hs.surf_x(y, z0) - dxb - 0.004 * (abs(y) / 0.021) ** 2
            fr.append([(x, y, zb), (x, y, zt)])
            bk.append([(x - 0.004, y, zb), (x - 0.004, y, zt)])
        rs = [c.ring([f[0], f[1], b[1], b[0]], w) for f, b in zip(fr, bk)]
        c.loft(rs, mat)
        c.quad(*rs[0], mat)
        c.quad(*rs[-1], mat)
        for r in rs:
            c.crease(r, 0.5)
    teeth(z0 + 0.0110, z0 + 0.0022, HEADW, 0.0105)
    jz = -0.8 * o_dn
    teeth(z0 - 0.0030 + jz, z0 - 0.0125 + jz, {"Jaw": 1.0}, 0.0125)
    # tongue
    tr = []
    for x_, wy, hz in ((-0.040, 0.012, 0.004), (-0.028, 0.015, 0.005), (-0.016, 0.013, 0.004)):
        xb = hs.surf_x(0, z0) + x_
        zc_ = z0 - 0.0095 + jz
        tr.append(c.ring([(xb, -wy, zc_), (xb, 0, zc_ - hz), (xb, wy, zc_), (xb, 0, zc_ + hz)], {"Jaw": 1.0}))
    c.loft(tr, TONGUE)
    c.quad(*tr[0], TONGUE)
    c.quad(*tr[-1], TONGUE)

    # ------------------------------------------------------------------ ears
    if with_ears:
        ek_ = hs.opt.get("ear", 1.0)
        for side in (1, -1):
            j0 = 7 if side > 0 else M - 8
            ids, roles = grid_perimeter(G, 6, 10, j0, j0 + 1, M)
            pa = c.co[gid(8, 7, side)]
            xa = (pa[0] + c.co[gid(8, 8, side)][0]) / 2.0 + 0.006
            ya = abs(pa[1])
            zc_ = 0.117
            RIM = {  # (front/back, n): (x back, z, y out)
                (0, -2): (-0.0120, -0.0340, 0.0040), (0, -1): (-0.0050, -0.0180, 0.0040),
                (0, 0): (-0.0030, 0.0000, 0.0050), (0, 1): (-0.0040, 0.0190, 0.0080),
                (0, 2): (-0.0100, 0.0350, 0.0150),
                (1, 2): (-0.0290, 0.0385, 0.0260), (1, 1): (-0.0400, 0.0230, 0.0310),
                (1, 0): (-0.0420, 0.0020, 0.0300), (1, -1): (-0.0370, -0.0190, 0.0230),
                (1, -2): (-0.0250, -0.0360, 0.0110)}
            ecx, ecz = -0.022, 0.002
            rel = []
            for (j, i) in roles:
                jm = j % M
                k = jm if side > 0 else M - jm
                rel.append((k - 7, i - 8))

            def ear_pt(role, ring):
                ex, ez, eo = RIM[role]
                if ring == 2:
                    kx, ko = 1.0, 1.0
                elif ring == 3:
                    kx, ko = 0.74, 1.0
                    eo += 0.0015
                else:
                    kx, ko = 0.42, 0.45
                x = xa + (ecx + (ex - ecx) * kx) * ek_
                z = zc_ + (ecz + (ez - ecz) * kx) * ek_
                return (x, (ya + eo * ko * ek_) * side, z)

            r2 = c.ring([ear_pt(r, 2) for r in rel], HEADW)
            r1p = []
            for n_, r in enumerate(rel):
                pb, pr = c.co[ids[n_]], c.co[r2[n_]]
                q = vlerp(pb, pr, 0.55)
                r1p.append((q[0], (abs(pb[1]) + 0.0025) * side if r[0] == 0 else q[1], q[2]))
            r1 = c.ring(r1p, HEADW)
            r3 = c.ring([ear_pt(r, 3) for r in rel], HEADW)
            r4 = c.ring([ear_pt(r, 4) for r in rel], HEADW)
            c.bridge(ids, r1, SKIN)
            c.bridge(r1, r2, SKIN)
            c.bridge(r2, r3, SKIN)
            c.bridge(r3, r4, SKIN)
            c.cap(r4, 1, 4, 0, m=SKIN, w=HEADW)
            c.crease(r2, 0.45)
            c.crease(r3, 0.35)

    # to body space
    c.transform(hs.to_body)
    c.tags["eye_centres"] = {s_: hs.to_body(p) for s_, p in eye_centres.items()}
    return c


def build_eyes_cage(hs, eye_centres, seg=20):
    """Two eyeballs (sclera / iris / pupil rings), each fully weighted to Eye_L / Eye_R."""
    c = Cage("Eyes")
    R = hs.eye_r * hs.s
    k = hs.eye_k
    iris = math.asin(min(0.95, 0.0165 * k / hs.eye_r))
    pup = iris * 0.47
    angs = [(pup * 0.5, 2), (pup, 2), (pup + 0.012, 1), (iris * 0.72, 1), (iris - 0.012, 1), (iris, 3),
            (iris + 0.03, 0), (D(42), 0), (D(58), 0), (D(76), 0), (D(96), 0), (D(120), 0)]
    for side in (1, -1):
        w = {"Eye_L" if side > 0 else "Eye_R": 1.0}
        cx_, cy_, cz_ = eye_centres[side]
        pole = c.v((cx_ + R, cy_, cz_), w)
        prev = None
        for n_, (a, m) in enumerate(angs):
            ring = c.ring([(cx_ + R * math.cos(a), cy_ + R * math.sin(a) * math.cos(2 * math.pi * q / seg),
                            cz_ + R * math.sin(a) * math.sin(2 * math.pi * q / seg)) for q in range(seg)], w)
            if prev is None:
                for q in range(seg):
                    c.f.append((ring[q], ring[(q + 1) % seg], pole))
                    c.fm.append(2)
            else:
                c.bridge(prev, ring, m)
            prev = ring
    return c


class Face:
    """Facial controls for one character.

        face.set("smile", 0.8)            any shape key in face.keys (0..1)
        face.blink(1.0)                   both lids (or side="L"/"R")
        face.look(yaw, pitch)             radians; +yaw = character's left, +pitch = up
        face.brows(up=, down=, angry=, sad=)
        face.mouth(open=, smile=, frown=, wide=, O=, press=)
        face.jaw(angle)                   radians, opens the Jaw bone
        face.viseme("A")                  closed/M, A (open), E (wide), O, U, F
        face.expression("happy")          neutral, happy, sad, angry, scared, surprised, talk, blink
        face.reset()
        face.keyframe(frame)              keys every control at `frame`
    """
    EXPRESSIONS = {
        "neutral": {},
        "happy": {"smile": 1.0, "squint_L": 0.45, "squint_R": 0.45, "brow_up_L": 0.25, "brow_up_R": 0.25,
                  "mouth_open": 0.18},
        "sad": {"frown": 0.9, "brow_sad_L": 1.0, "brow_sad_R": 1.0, "blink_L": 0.2, "blink_R": 0.2},
        "angry": {"frown": 0.6, "brow_angry_L": 1.0, "brow_angry_R": 1.0, "squint_L": 0.5, "squint_R": 0.5,
                  "mouth_press": 0.6},
        "scared": {"wide_L": 1.0, "wide_R": 1.0, "brow_sad_L": 0.8, "brow_sad_R": 0.8, "brow_up_L": 0.7,
                   "brow_up_R": 0.7, "mouth_open": 0.55, "frown": 0.5, "mouth_wide": 0.3},
        "surprised": {"wide_L": 0.9, "wide_R": 0.9, "brow_up_L": 1.0, "brow_up_R": 1.0, "mouth_O": 0.7,
                      "mouth_open": 0.5},
        "talk": {"mouth_open": 0.8, "mouth_wide": 0.25, "brow_up_L": 0.2, "brow_up_R": 0.2},
        "blink": {"blink_L": 1.0, "blink_R": 1.0},
    }
    VISEMES = {
        "closed": {}, "M": {"mouth_press": 0.7},
        "A": {"mouth_open": 0.85}, "E": {"mouth_wide": 1.0, "mouth_open": 0.3},
        "O": {"mouth_O": 1.0, "mouth_open": 0.35}, "U": {"mouth_O": 1.0},
        "F": {"mouth_press": 0.3, "mouth_wide": 0.3, "mouth_open": 0.1},
    }
    MOUTH_KEYS = ("mouth_open", "smile", "frown", "mouth_wide", "mouth_O", "mouth_press")

    def __init__(self, armature, head_obj):
        self.armature = armature
        self.mesh = head_obj
        self.keys = [k.name for k in head_obj.data.shape_keys.key_blocks[1:]]

    def _kb(self, name):
        return self.mesh.data.shape_keys.key_blocks[name]

    def set(self, name, value):
        self._kb(name).value = max(0.0, min(1.0, float(value)))

    def get(self, name):
        return self._kb(name).value

    def reset(self):
        for k in self.keys:
            self._kb(k).value = 0.0
        self.look(0, 0)
        self.jaw(0)

    def blink(self, v=1.0, side=None):
        for s in ("L", "R") if side is None else (side,):
            self.set("blink_" + s, v)

    def brows(self, up=0.0, down=0.0, angry=0.0, sad=0.0, side=None):
        for s in ("L", "R") if side is None else (side,):
            self.set("brow_up_" + s, up)
            self.set("brow_down_" + s, down)
            self.set("brow_angry_" + s, angry)
            self.set("brow_sad_" + s, sad)

    def mouth(self, open=0.0, smile=0.0, frown=0.0, wide=0.0, O=0.0, press=0.0):
        for k, v in zip(self.MOUTH_KEYS, (open, smile, frown, wide, O, press)):
            self.set(k, v)

    def look(self, yaw=0.0, pitch=0.0):
        from mathutils import Quaternion
        for s in ("L", "R"):
            pb = self.armature.pose.bones["Eye_" + s]
            rest = pb.bone.matrix_local.to_3x3()
            turn = (Quaternion((0, 0, 1), yaw) @ Quaternion((0, 1, 0), -pitch)).to_matrix()
            pb.rotation_mode = 'QUATERNION'
            pb.rotation_quaternion = (rest.inverted() @ turn @ rest).to_quaternion()

    def jaw(self, angle=0.0):
        from mathutils import Quaternion
        pb = self.armature.pose.bones["Jaw"]
        rest = pb.bone.matrix_local.to_3x3()
        turn = Quaternion((0, 1, 0), angle).to_matrix()
        pb.rotation_mode = 'QUATERNION'
        pb.rotation_quaternion = (rest.inverted() @ turn @ rest).to_quaternion()

    def viseme(self, name):
        for k in self.MOUTH_KEYS:
            self.set(k, 0.0)
        for k, v in self.VISEMES[name].items():
            self.set(k, v)

    def expression(self, name, amount=1.0):
        for k in self.keys:
            self._kb(k).value = 0.0
        for k, v in self.EXPRESSIONS[name].items():
            self.set(k, v * amount)

    def keyframe(self, frame):
        for k in self.keys:
            self._kb(k).keyframe_insert("value", frame=frame)
        for b in ("Eye_L", "Eye_R", "Jaw"):
            self.armature.pose.bones[b].keyframe_insert("rotation_quaternion", frame=frame)
