"""ht_cloth -- garments as separate lofted quad shells.

Tops share one topology (`build_top`): a torso tube of rings from the hem to the
armpit, two arm-holes (a 2x2 block of the grid on each side) that the sleeves
are lofted out of, a shoulder yoke and a 10-point neck opening. Trousers
(`build_trousers`) are a hip tube that splits into two leg tubes over a crotch
strip. Openings get a turned-in lip so the cloth has visible thickness, bands
(ribbed cuffs, hems) get their own creased loops, and folds are sculpted
after subdivision where cloth bunches (elbow, armpit, waist, knee, ankle).
"""
import math
import numpy as np
from ht_core import (Cage, ss, lerp, vlerp, vadd, vsub, vscale, vnorm, vcross, interp, sinterp, superellipse,
                     grid_perimeter, displace, value_noise)

D = math.radians
NSE = 2.7                       # squareness of a clothed torso section
TOP_PHI = (0, 18, 36, 52, 66, 90, 114, 128, 144, 162, 180)   # half columns 0..10
MT = 20


class TorsoSurf:
    """A garment's torso as a stack of superellipse sections: prof = [(z, half width, front, back)]."""

    def __init__(self, B, prof, cx=None):
        self.B = B
        self.prof = sorted(prof)
        self.cx = B.bones["Hips"][0][0] + 0.004 if cx is None else cx

    def sec(self, z):
        zs = [p[0] for p in self.prof]
        return tuple(sinterp(z, zs, [p[i] for p in self.prof]) for i in (1, 2, 3))

    def pt(self, phi_deg, z, off=0.0):
        w, df, db = self.sec(z)
        s = 1.0 if phi_deg >= 0 else -1.0
        x, y = superellipse(D(abs(phi_deg)), df + off, db + off, w + off, NSE, NSE)
        return (self.cx + x, y * s, z)

    def x_front(self, y, z, off=0.0):
        w, df, db = self.sec(z)
        u = min(abs(y) / (w + off), 0.999)
        return self.cx + (df + off) * (1.0 - u ** NSE) ** (1.0 / NSE)

    def x_back(self, y, z, off=0.0):
        w, df, db = self.sec(z)
        u = min(abs(y) / (w + off), 0.999)
        return self.cx - (db + off) * (1.0 - u ** NSE) ** (1.0 / NSE)


def patch(c, fn, nu, nv, w=None, mat=0, lip=0.012, crease=0.8):
    """Raised panel (pocket, toe cap...): fn(u, v, raised) -> point for u, v in 0..1.
    The outer loop of the grid sits on the base surface, the next loop is the
    raised edge, so the panel reads as a separate piece of cloth with thickness."""
    us = [0.0, lip] + [lip + (1 - 2 * lip) * i / (nu - 2) for i in range(1, nu - 2)] + [1.0 - lip, 1.0]
    vs = [0.0, lip] + [lip + (1 - 2 * lip) * i / (nv - 2) for i in range(1, nv - 2)] + [1.0 - lip, 1.0]
    us = sorted(set(round(u, 6) for u in us))
    vs = sorted(set(round(v, 6) for v in vs))
    g = []
    for j, v in enumerate(vs):
        row = []
        for i, u in enumerate(us):
            edge = i in (0, len(us) - 1) or j in (0, len(vs) - 1)
            uu = min(max(u, lip * 0.5), 1 - lip * 0.5) if edge else u
            vv = min(max(v, lip * 0.5), 1 - lip * 0.5) if edge else v
            p = fn(uu, vv, 0.0 if edge else 1.0)
            row.append(c.v(p, w(p) if callable(w) else w))
        g.append(row)
    for j in range(len(vs) - 1):
        for i in range(len(us) - 1):
            c.quad(g[j][i], g[j][i + 1], g[j + 1][i + 1], g[j + 1][i], mat)
    ring = g[1][1:-1] + [g[j][-2] for j in range(2, len(vs) - 1)] + g[-2][-3:0:-1] + [g[j][1] for j in range(len(vs) - 3, 1, -1)]
    c.crease(ring, crease)
    return g


def tube(c, path, r, n=4, w=None, mat=0, cap=True, up=(0, 0, 1), flat=1.0):
    """Thin cord / strap along a path (list of points). r may be a number or a per-point list."""
    rings = []
    m = len(path)
    for i, p in enumerate(path):
        a, b = path[max(i - 1, 0)], path[min(i + 1, m - 1)]
        T = vnorm(vsub(b, a))
        U = vnorm(vcross(T, up)) if abs(vcross(T, up)[0]) + abs(vcross(T, up)[1]) + abs(vcross(T, up)[2]) > 1e-6 else (1, 0, 0)
        V = vnorm(vcross(U, T))
        rr = r[i] if isinstance(r, (list, tuple)) else r
        pts = []
        for q in range(n):
            ang = 2 * math.pi * (q + 0.5) / n
            pts.append(vadd(p, vadd(vscale(U, rr * math.cos(ang)), vscale(V, rr * flat * math.sin(ang)))))
        rings.append(c.ring(pts, [w(x) for x in pts] if callable(w) else w))
    c.loft(rings, mat)
    if cap:
        if n == 4:
            c.quad(*rings[0], mat)
            c.quad(*rings[-1], mat)
        else:
            c.tip(rings[0], path[0], mat)
            c.tip(rings[-1], path[-1], mat)
    return rings


# ------------------------------------------------------------------- tops --

def build_top(B, o):
    """Generic top. o (garment options):
      hem_z        bottom edge height (default: just below the hips)
      ease         looseness added to the bare torso (m)
      sleeve       'long' | 'short' | 'none'
      sleeve_r     (shoulder, elbow, wrist) sleeve radii
      cuff, hem    'rib' | 'plain'
      neck         'zip' (open V with zip, for hoodies / jackets) | 'crew' | 'v'
      v_depth      how far the V drops below the shoulders
    Returns (cage, surf, info). Material slots: 0 body, 1 trim (bands), 2 inside."""
    k = B.k
    c = Cage(o.get("name", "Top"))
    ease = o.get("ease", 0.030) * k
    hem_z = o.get("hem_z", B.crotch_z + o.get("hem_z_off", 0.085) * k)
    rA = o.get("armhole_r", 0.056) * k
    ya = B.sh_y + o.get("drop", 0.002) * k
    zs = B.sh_z
    z_arm = zs - rA
    band = 0.045 * k if o.get("hem", "rib") == "rib" else 0.0
    # torso section table of the garment
    prof = []
    for z in (hem_z, hem_z + band + 0.03 * k, B.waist_z + 0.03 * k, B.chest_z + 0.03 * k, z_arm, zs + 0.06 * k):
        w, df, db = B.torso(z)
        prof.append((z, w + ease, df + ease * 0.75, db + ease * 0.7))
    # cloth hangs from the chest: never narrower below than straight down from above
    hang = o.get("hang", 0.92)
    wmax = max(p[1] for p in prof[2:5])
    fmax = max(p[2] for p in prof[2:5])
    bmax = max(p[3] for p in prof[2:5])
    prof = [(z, max(w, wmax * hang) if z < z_arm else w, max(f, fmax * hang) if z < z_arm else f,
             max(b, bmax * hang) if z < z_arm else b) for (z, w, f, b) in prof]
    if band:
        z0, w0, f0, b0 = prof[0]
        cinch = o.get("cinch", 0.012) * k
        prof[0] = (z0, w0 - cinch, f0 - cinch, b0 - cinch)
        prof.insert(1, (z0 + band, w0 - cinch * 0.8, f0 - cinch * 0.8, b0 - cinch * 0.8))
        prof[2] = (z0 + band + 0.035 * k, w0 + 0.004 * k, f0 + 0.005 * k, b0 + 0.004 * k)
    S = TorsoSurf(B, prof)
    cx = S.cx
    wf = B.w_upper

    # ---- lower rings: hem .. armpit
    if band:
        zl = [hem_z, hem_z + band * 0.5, hem_z + band, hem_z + band + 0.012 * k, hem_z + band + 0.04 * k]
    else:
        zl = [hem_z, hem_z + 0.03 * k]
    z_top = z_arm - 0.012 * k
    nmid = max(3, int(round((z_top - zl[-1]) / (0.052 * k))))
    for i in range(1, nmid):
        zl.append(lerp(zl[-1] if i == 1 else zl[len(zl) - i], z_top, 0) if False else 0)
    zl = zl[:len(zl) - (nmid - 1)]
    zb = zl[-1]
    for i in range(1, nmid):
        zl.append(lerp(zb, z_top, i / nmid))
    cols = [TOP_PHI[j] if j <= 10 else -TOP_PHI[MT - j] for j in range(MT)]
    G = []
    for z in zl:
        G.append(c.ring([S.pt(a, z) for a in cols]))
    iA = len(G)          # armpit row index
    # ---- upper rows: A (armpit), S1 (shoulder line), S2 (yoke edge)
    w1, df1, db1 = S.sec(zs)
    neck = o.get("neck", "crew")
    nb = B.neck_base
    nr = B.neck_r
    vdep = o.get("v_depth", 0.085) * k

    def chest_x(y, z, front=True):
        return S.x_front(y, min(z, zs + 0.04 * k)) if front else S.x_back(y, min(z, zs + 0.04 * k))

    def upper(row, kk):
        """Half-column kk (0..10) of upper row 0=A, 1=S1, 2=S2 -> point (left side)."""
        if kk == 5:
            if row == 0:
                return (cx, S.sec(z_arm)[0] + 0.001, z_arm)
            if row == 2:
                return (cx - 0.002, ya - 0.012 * k, zs + rA)
            return None
        if kk in (4, 6):
            sx = 1.0 if kk == 4 else -1.0
            if row == 0:
                return (cx + sx * 0.72 * rA, ya + 0.004 * k, zs - 0.70 * rA)
            if row == 1:
                return (cx + sx * 1.0 * rA, ya - 0.004 * k, zs)
            return (cx + sx * 0.70 * rA, ya - 0.010 * k, zs + 0.72 * rA)
        front = kk < 5
        q = kk if front else 10 - kk            # 0 centre .. 3 next to the armhole
        yq = (0.0, 0.30, 0.58, 0.83)[q] * ya
        if row == 0:
            z = lerp(z_top - 0.020 * k, z_top + 0.004 * k, (q / 3.0) ** 1.5)
            return (chest_x(yq, z, front), yq, z)
        if row == 1:
            z = zs - 0.006 * k
            if front:
                if neck in ("zip", "v"):
                    zv = nb + 0.01 * k - vdep
                    z = (zv, zv + 0.016 * k, zs - 0.012 * k, zs - 0.004 * k)[q]
                    yq = (0.0, 0.016 * k, 0.56 * ya, 0.83 * ya)[q]
                else:
                    z = (nb - 0.022 * k, nb - 0.012 * k, zs - 0.004 * k, zs - 0.004 * k)[q]
                    yq = (0.0, 0.034 * k, 0.56 * ya, 0.83 * ya)[q]
                if neck not in ("zip", "v") and q <= 1:
                    return (cx + nr + 0.020 * k - 0.006 * k * q, yq, z)
            return (chest_x(yq, z, front), yq, z)
        # row 2: yoke edge / neckline
        if front:
            if q == 0:
                return (cx + 0.05, 0.0, nb)                       # unused (inside the neck opening)
            if q == 1:
                if neck in ("zip", "v"):
                    return (chest_x(0.045 * k, zs + 0.02 * k) - 0.012 * k, 0.045 * k, nb - 0.018 * k)
                return (cx + nr * 0.72 + 0.012 * k, 0.050 * k, nb + 0.004 * k)
            yq = (0.0, 0.0, 0.60, 0.84)[q] * ya
            z = zs + (0.0, 0.0, 0.050, 0.050)[q] * k
            return (cx + (0.0, 0.0, 0.050, 0.046)[q] * k, yq, z)
        if q == 0:
            return (cx - nr - 0.022 * k, 0.0, nb + 0.016 * k)
        if q == 1:
            return (cx - nr - 0.016 * k, 0.046 * k, nb + 0.018 * k)
        yq = (0.0, 0.0, 0.60, 0.84)[q] * ya
        return (cx - (0.0, 0.0, 0.058, 0.050)[q] * k, yq, zs + (0.0, 0.0, 0.054, 0.052)[q] * k)

    U = []
    for row in range(3):
        ids = []
        for j in range(MT):
            kk = j if j <= 10 else MT - j
            s = 1 if j <= 10 else -1
            p = upper(row, kk)
            ids.append(None if p is None else c.v((p[0], p[1] * s, p[2])))
        U.append(ids)
        G.append(ids)
    iS1, iS2 = iA + 1, iA + 2
    # faces of the grid
    holes = set()
    for i in (iA, iS1):
        for j in (4, 5, MT - 6, MT - 5):
            holes.add((i, j))
    holes.add((iS1, 0))
    holes.add((iS1, MT - 1))
    body_mat = 0
    for i in range(len(G) - 1):
        for j in range(MT):
            if (i, j) in holes:
                continue
            m = 1 if (band and i < 2) else body_mat
            c.quad(G[i][j], G[i][(j + 1) % MT], G[i + 1][(j + 1) % MT], G[i + 1][j], m)
    if band:
        c.crease(G[2], 0.9)
        c.crease(G[0], 0.6)
    # ---- shoulder yoke (cap of the S2 ring) with the neck opening
    S2 = G[iS2]
    front = [S2[(4 - g) % MT] for g in range(9)]
    back = [S2[6 + g] for g in range(9)]
    mid = [None] * 9
    mid[0], mid[8] = S2[5], S2[MT - 5]
    for g in (1, 2, 3, 5, 6, 7):
        s = 1 if g < 4 else -1
        q = g if g < 4 else 8 - g
        y = (0, 0.80 * ya, 0.60 * ya, 0.058 * k + 0.10 * (ya - 0.148 * k))[q]
        z = (0, zs + rA + 0.006 * k, zs + rA + 0.014 * k, nb + 0.024 * k)[q]
        x = cx - (0, 0.003, 0.005, 0.008)[q] * k
        mid[g] = c.v((x, y * s, z))
    for g in range(8):
        if g in (3, 4):
            continue
        c.quad(front[g], front[g + 1], mid[g + 1], mid[g], body_mat)
        c.quad(mid[g], mid[g + 1], back[g + 1], back[g], body_mat)
    S1 = G[iS1]
    neck_ring = [S1[0], S1[1], S2[1], mid[3], back[3], back[4], back[5], mid[5], S2[MT - 1], S1[MT - 1]]
    # ---- sleeves
    info = {"surf": S, "neck_ring": neck_ring, "rA": rA, "ya": ya}
    sleeve = o.get("sleeve", "long")
    r_sh, r_el, r_wr = [v * k for v in o.get("sleeve_r", (0.060, 0.052, 0.049))]
    cuff = o.get("cuff", "rib")
    for s in (1, -1):
        j0 = 4 if s > 0 else MT - 6
        ids, roles = grid_perimeter(G, iA, iS2, j0, j0 + 2, MT)
        # angle of each perimeter vertex round the arm axis (0 = front, 90 = up)
        angs = [-45 - 45 * n for n in range(8)] if s > 0 else [-135 + 45 * n for n in range(8)]
        if sleeve == "none":
            lip = c.ring([vlerp(c.co[i], (cx, s * ya, zs), 0.12) for i in ids])
            lip = [c.v((p[0], p[1] - s * 0.012 * k, p[2])) for p in [c.co[i] for i in lip]]
            c.bridge(ids, lip, 2)
            continue

        def sl_ring(y, r, squash=1.0, dz=0.0, rot=0.0):
            return c.ring([(cx + r * math.cos(D(a + rot)), s * y, zs + dz + r * squash * math.sin(D(a + rot)))
                           for a in angs])
        if sleeve == "long":
            wr, el = B.wr_y, B.el_y
            c_len = 0.042 * k if cuff == "rib" else 0.0
            stations = [(ya + 0.030 * k, lerp(rA, r_sh, 0.6)), (ya + 0.075 * k, r_sh * 0.97),
                        (lerp(ya, el, 0.62), lerp(r_sh, r_el, 0.6)), (el - 0.028 * k, r_el * 1.01), (el, r_el),
                        (el + 0.028 * k, r_el * 0.99), (lerp(el, wr, 0.42), lerp(r_el, r_wr, 0.5)),
                        (wr - c_len - 0.050 * k, r_wr * 1.01), (wr - c_len - 0.016 * k, r_wr * 1.02)]
            rings = [ids] + [sl_ring(y, r) for y, r in stations]
            c.loft(rings, body_mat)
            last = rings[-1]
            if cuff == "rib":
                rc = o.get("cuff_r", 0.039) * k
                a_ = sl_ring(wr - c_len - 0.004 * k, rc + 0.004 * k)
                b_ = sl_ring(wr - c_len, rc)
                d_ = sl_ring(wr - c_len * 0.5, rc * 0.985)
                e_ = sl_ring(wr + 0.004 * k, rc * 0.97)
                f_ = sl_ring(wr + 0.002 * k, rc * 0.80)
                g_ = sl_ring(wr - 0.020 * k, rc * 0.74)
                c.bridge(last, a_, body_mat)
                c.bridge(a_, b_, 1)
                c.bridge(b_, d_, 1)
                c.bridge(d_, e_, 1)
                c.bridge(e_, f_, 1)
                c.bridge(f_, g_, 2)
                c.crease(a_, 0.9)
                c.crease(e_, 0.7)
            else:
                e_ = sl_ring(wr + 0.006 * k, r_wr)
                f_ = sl_ring(wr + 0.004 * k, r_wr * 0.86)
                g_ = sl_ring(wr - 0.02 * k, r_wr * 0.80)
                c.loft([last, e_, f_], body_mat)
                c.bridge(f_, g_, 2)
                c.crease(e_, 0.8)
        else:   # short sleeve
            ln = o.get("sleeve_len", 0.115) * k
            r_end = o.get("sleeve_end_r", 0.054) * k
            rings = [ids, sl_ring(ya + ln * 0.33, lerp(rA, r_end, 0.5)), sl_ring(ya + ln * 0.70, r_end * 1.0, dz=-0.004 * k),
                     sl_ring(ya + ln, r_end * 1.01, dz=-0.008 * k)]
            c.loft(rings, body_mat)
            f_ = sl_ring(ya + ln - 0.002 * k, r_end * 0.88, dz=-0.008 * k)
            g_ = sl_ring(ya + ln - 0.03 * k, r_end * 0.80, dz=-0.006 * k)
            c.bridge(rings[-1], f_, 1)
            c.bridge(f_, g_, 2)
            c.crease(rings[-1], 0.8)
            if o.get("sleeve_band"):
                c.crease(rings[-2], 0.6)
    # ---- hem lip (turned under)
    w0, f0, b0 = S.sec(hem_z)
    lip1 = c.ring([S.pt(a, hem_z + 0.002 * k, -0.010 * k) for a in cols])
    lip2 = c.ring([S.pt(a, hem_z + 0.030 * k, -0.016 * k) for a in cols])
    c.bridge(G[0], lip1, 1 if band else body_mat)
    c.bridge(lip1, lip2, 2)
    # ---- neck lip
    ctr = (cx - 0.004 * k, 0.0, nb + 0.01 * k)
    nl = []
    for i in neck_ring:
        p = c.co[i]
        q = vlerp(p, ctr, 0.16)
        nl.append((q[0], q[1], p[2] - 0.014 * k))
    nl = c.ring(nl)
    c.bridge(neck_ring, nl, 2 if neck == "zip" else 1)
    if neck != "zip":
        c.crease(neck_ring, 0.5)
    c.weights_from(wf)
    info["cols"] = cols
    info["hem_z"] = hem_z
    info["band"] = band
    info["z_arm"] = z_arm
    return c, S, info


def sculpt_top(ob, B, info, o):
    """Folds where a top bunches: inner elbow, armpit, above a ribbed hem, before the cuff."""
    k = B.k
    S = info["surf"]
    amp = o.get("folds", 1.0)
    hem_z, band, z_arm, ya = info["hem_z"], info["band"], info["z_arm"], info["ya"]
    el, wr, zs, cx = B.el_y, B.wr_y, B.sh_z, S.cx
    long_sleeve = o.get("sleeve", "long") == "long"

    def fn(co, nr):
        x, y, z = co[:, 0], np.abs(co[:, 1]), co[:, 2]
        d = np.zeros(len(co), dtype=np.float32)
        arm = np.clip((y - ya) / (0.03 * k), 0, 1)
        th = np.arctan2(z - zs, x - cx)                     # angle round the arm (0 = front)
        if long_sleeve:
            # elbow: compression rings, strongest on the inside (front) of the bend
            u = (y - el) / (0.050 * k)
            env = np.exp(-u * u) * arm
            d += 0.0050 * k * env * np.cos((y - el) / (0.060 * k) * 2 * np.pi + 2.6 * np.sin(th * 2.0 + 0.6)) \
                * (0.55 + 0.45 * np.cos(th - 0.3))
            # bunching in front of the cuff
            u = (y - (wr - 0.085 * k)) / (0.035 * k)
            env = np.exp(-u * u) * arm
            d += 0.0045 * k * env * np.cos((y - wr) / (0.055 * k) * 2 * np.pi + 2.8 * np.sin(th * 2.0))
            # long diagonal drag lines along the upper arm
            u = (y - lerp(ya, el, 0.5)) / (0.07 * k)
            d += 0.0045 * k * np.exp(-u * u) * arm * np.cos(th * 2.0 + (y - ya) / (0.05 * k))
        # armpit: folds fanning from the armpit across chest and back
        ay, az = ya - 0.005 * k, z_arm
        dy, dz = y - ay, z - az
        dist = np.sqrt(dy * dy + dz * dz + 1e-9)
        ang = np.arctan2(dz, dy)
        env = np.exp(-(dist / (0.085 * k)) ** 2) * np.clip(dist / (0.02 * k), 0, 1)
        d += 0.0045 * k * env * np.cos(ang * 5.0 + 0.8)
        # blousing above the hem band
        if band:
            zb = hem_z + band
            u = (z - (zb + 0.035 * k)) / (0.040 * k)
            env = np.exp(-u * u) * (1 - arm)
            ph = np.arctan2(co[:, 1], x - cx)
            d += 0.0042 * k * env * np.cos((z - zb) / (0.045 * k) * 2 * np.pi + 2.2 * np.sin(ph * 3.0 + 0.5) + 1.0)
        # belly / chest: broad soft drape
        ph = np.arctan2(co[:, 1], x - cx)
        d += 0.0060 * k * (1 - arm) * np.sin(ph * 2.5 + z / (0.11 * k)) * np.clip((z_arm - z) / (0.1 * k), 0, 1) \
            * np.clip((z - hem_z - band) / (0.04 * k), 0, 1)
        d *= amp
        d += o.get("crumple", 0.0036) * k * value_noise(co, 15.0 / k, 3.1)
        return nr * d[:, None]
    displace(ob, fn)


# ------------------------------------------------------------- hood, zip ---

def build_hood(B, S, o):
    """A hood lying on the shoulders: a swept bag round the back of the neck."""
    k = B.k
    c = Cage("Hood")
    nb = B.neck_base
    ax = S.cx - 0.012 * k
    vol = o.get("hood", 1.0)
    # section keys: angle from the back (deg) -> [(rho, z)] x 8, counter-clockwise from the collar seam
    back = [(0.066, nb + 0.000), (0.068, nb + 0.040), (0.086, nb + 0.062), (0.114, nb + 0.050),
            (0.134, nb + 0.004), (0.130, nb - 0.070), (0.106, nb - 0.115), (0.084, nb - 0.060)]
    side = [(0.066, nb + 0.000), (0.070, nb + 0.040), (0.088, nb + 0.064), (0.108, nb + 0.044),
            (0.124, nb + 0.014), (0.124, nb - 0.008), (0.106, nb - 0.020), (0.084, nb - 0.012)]
    frnt = [(0.058, nb - 0.014), (0.060, nb + 0.010), (0.070, nb + 0.024), (0.084, nb + 0.016),
            (0.092, nb + 0.000), (0.090, nb - 0.016), (0.080, nb - 0.026), (0.066, nb - 0.024)]
    tipk = [(0.040, nb - 0.060), (0.040, nb - 0.050), (0.045, nb - 0.046), (0.052, nb - 0.048),
            (0.056, nb - 0.054), (0.056, nb - 0.062), (0.052, nb - 0.068), (0.045, nb - 0.066)]
    keys = [(0, back), (38, back), (80, side), (112, side), (140, frnt), (162, tipk)]
    stations = [-162, -150, -132, -112, -92, -72, -52, -30, -10, 10, 30, 52, 72, 92, 112, 132, 150, 162]
    rings = []
    zc = nb
    for a in stations:
        aa = abs(a)
        sec = None
        for (a0, s0), (a1, s1) in zip(keys[:-1], keys[1:]):
            if a0 <= aa <= a1:
                t = ss(a0, a1, aa)
                sec = [(lerp(p[0], q[0], t), lerp(p[1], q[1], t)) for p, q in zip(s0, s1)]
        pts = []
        wob = 1.0 + 0.05 * math.sin(a * 0.11 + 1.0)
        for n_, (rho, z) in enumerate(sec):
            rr = (0.066 + (rho - 0.066) * vol * wob) * k
            zz = zc + (z - nb) * k * (vol if z > nb else 1.0)
            # the bag hangs straight down the back rather than fanning out
            x = ax - rr * math.cos(D(a)) * (1.0 if aa > 60 else lerp(1.0, 0.93, 1 - aa / 60))
            y = rr * math.sin(D(a)) * (1.0 if aa > 60 else 1.12)
            pts.append((x, y, zz))
        wts = []
        for n_, p in enumerate(pts):
            wts.append({"Chest": 0.72, "Neck": 0.28} if n_ in (1, 2) else {"Chest": 1.0})
        rings.append(c.ring(pts, wts))
    c.loft(rings, 0)
    for r in (rings[0], rings[-1]):
        ctr = tuple(sum(c.co[i][q] for i in r) / 8.0 for q in range(3))
        c.cap(r, 2, 2, 0, m=0, w={"Chest": 1.0})
    # the hood's opening edge (rim) runs along the top of the roll: crease it
    c.crease([r[2] for r in rings], 0.8, closed=False)
    c.crease([r[5] for r in rings], 0.35, closed=False)
    return c


def build_zip(B, S, info, o, teeth=True):
    """Zip: tape + raised teeth down the centre front, slider and puller, and tape up both edges of the V."""
    k = B.k
    c = Cage("Zip")
    wf = B.w_upper
    hem_z = info["hem_z"]
    zv = B.neck_base + 0.01 * k - o.get("v_depth", 0.085) * k
    n = 14
    rows = []
    for i in range(n + 1):
        z = lerp(hem_z + 0.001, zv - 0.004 * k, i / n)
        x = S.x_front(0, z)
        rows.append([(x + 0.0015 * k, -0.011 * k, z), (x + 0.0040 * k, -0.0042 * k, z), (x + 0.0068 * k, -0.0036 * k, z),
                     (x + 0.0068 * k, 0.0036 * k, z), (x + 0.0040 * k, 0.0042 * k, z), (x + 0.0015 * k, 0.011 * k, z)])
    rs = [c.ring(r) for r in rows]
    for a, b in zip(rs[:-1], rs[1:]):
        for q in range(5):
            c.quad(a[q], a[q + 1], b[q + 1], b[q], 1 if q == 2 else (1 if q in (1, 3) else 0))
    for q in (1, 2, 3, 4):
        c.crease([r[q] for r in rs], 0.8, closed=False)
    # teeth: small bars across the ridge
    nt = 30 if teeth else 0
    for i in range(nt):
        z = lerp(hem_z + 0.012 * k, zv - 0.012 * k, i / (nt - 1))
        x = S.x_front(0, z) + 0.0068 * k
        h = 0.0042 * k
        b0 = c.ring([(x, -0.0034 * k, z - h / 2), (x, 0.0034 * k, z - h / 2), (x, 0.0034 * k, z + h / 2), (x, -0.0034 * k, z + h / 2)])
        b1 = c.ring([(x + 0.0016 * k, -0.0028 * k, z - h / 2 * 0.7), (x + 0.0016 * k, 0.0028 * k, z - h / 2 * 0.7),
                     (x + 0.0016 * k, 0.0028 * k, z + h / 2 * 0.7), (x + 0.0016 * k, -0.0028 * k, z + h / 2 * 0.7)])
        c.bridge(b0, b1, 1)
        c.quad(*b1, 1)
    # slider and puller
    zs_ = zv - 0.010 * k
    x = S.x_front(0, zs_) + 0.0068 * k
    def box(x0, x1, y0, y1, z0, z1, m):
        a = c.ring([(x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1)])
        b = c.ring([(x1, y0 * 0.85, lerp(z0, z1, 0.08)), (x1, y1 * 0.85, lerp(z0, z1, 0.08)),
                    (x1, y1 * 0.85, lerp(z1, z0, 0.08)), (x1, y0 * 0.85, lerp(z1, z0, 0.08))])
        c.bridge(a, b, m)
        c.quad(*b, m)
        c.crease(b, 0.7)
    box(x, x + 0.0045 * k, -0.0065 * k, 0.0065 * k, zs_ - 0.009 * k, zs_ + 0.009 * k, 1)
    box(x + 0.003 * k, x + 0.0062 * k, -0.0038 * k, 0.0038 * k, zs_ - 0.034 * k, zs_ - 0.004 * k, 1)
    # tapes up the V
    ring = info["neck_pts"]
    for s in (1, -1):
        path = [p for p in ring[s]]
        prev = None
        for i, p in enumerate(path):
            a, b = path[max(i - 1, 0)], path[min(i + 1, len(path) - 1)]
            T = vnorm(vsub(b, a))
            side = vnorm(vcross(T, (1, 0, 0)))
            side = vscale(side, (0.010 if i < len(path) - 1 else 0.006) * k * (1 if side[1] * s > 0 else -1))
            r = c.ring([vadd(p, (0.0010 * k, 0, 0)), vadd(vadd(p, (0.0042 * k, 0, 0)), vscale(side, 0.15)),
                        vadd(vadd(p, (0.0042 * k, 0, 0)), side), vadd(vadd(p, (0.0005 * k, 0, 0)), vscale(side, 1.15))])
            if prev:
                c.bridge(prev, r, lambda q: 1 if q == 0 else 0, closed=False)
            prev = r
    c.weights_from(wf)
    return c


def build_drawstrings(B, S, o):
    k = B.k
    c = Cage("Strings")
    wf = B.w_upper
    nb = B.neck_base
    for s in (1, -1):
        y0 = 0.040 * k
        path = []
        ln = o.get("string_len", 0.150) * k * (1.0 if s > 0 else 0.90)
        n = 6
        for i in range(n + 1):
            t = i / n
            z = nb - 0.018 * k - ln * t
            y = (y0 - 0.012 * k * t + 0.003 * k * math.sin(t * 5 + s)) * s
            x = S.x_front(y, z) + 0.0045 * k + (0.012 * k * (1 - t) ** 3)
            path.append((x, y, z))
        tube(c, path, 0.0034 * k, 4, mat=0)
        # aglet / knot
        e = path[-1]
        tube(c, [(e[0], e[1], e[2] + 0.004 * k), (e[0] + 0.001, e[1], e[2] - 0.016 * k)], 0.0048 * k, 4, mat=1)
    c.weights_from(wf)
    return c


def build_pocket(B, S, info, o):
    """Kangaroo pocket: a raised panel across the lower front."""
    k = B.k
    c = Cage("Pocket")
    zb = info["hem_z"] + info["band"] + 0.004 * k
    zt = zb + o.get("pocket_h", 0.118) * k
    wb, wt = o.get("pocket_w", 0.112) * k, o.get("pocket_wt", 0.066) * k

    def fn(u, v, raised):
        z = lerp(zb, zt, v)
        hw = wb if v < 0.34 else lerp(wb, wt, ((v - 0.34) / 0.66) ** 0.9)
        y = (u * 2 - 1) * hw
        x = S.x_front(y, z) + (0.0015 + 0.0062 * raised) * k
        return (x, y, z)
    patch(c, fn, 12, 7, mat=0, lip=0.03, crease=0.75)
    c.weights_from(B.w_upper)
    return c


def build_inner_collar(B, S, o):
    """The visible part of a T-shirt worn under an open top: rib collar + chest panel
    that stays inside the outer garment."""
    k = B.k
    c = Cage("Tee")
    nb, nr = B.neck_base, B.neck_r
    ax = S.cx - 0.012 * k
    vdep = o.get("v_depth", 0.085) * k
    n = 12
    rings = []
    for q, (dr, dz) in enumerate(((0.003, 0.017), (0.011, 0.014), (0.018, 0.002), (0.027, -0.008), (0.036, -0.022))):
        pts = []
        for i in range(n):
            a = 2 * math.pi * i / n
            fr = max(math.cos(a), 0.0)
            r = nr + dr * k * (1.0 + 0.2 * fr)
            z = nb + dz * k - 0.015 * k * fr
            if q == 4:
                r += 0.024 * k * fr
                z -= (vdep + 0.02 * k) * fr ** 1.5
            x = ax + 0.008 * k + r * math.cos(a)
            y = r * math.sin(a)
            if q >= 3:
                x = min(x, S.x_front(y, z) - 0.011 * k)
                x = max(x, S.x_back(y, z) + 0.011 * k)
            pts.append((x, y, z))
        rings.append(c.ring(pts))
    c.bridge(rings[0], rings[1], 1)
    c.bridge(rings[1], rings[2], 1)
    c.bridge(rings[2], rings[3], 0)
    c.bridge(rings[3], rings[4], 0)
    c.crease(rings[2], 0.7)
    c.crease(rings[1], 0.3)
    c.weights_from(B.w_upper)
    return c


def build_under_torso(B, S, info, o):
    """A plain torso (the T-shirt body) inside an outer top, so nothing is hollow when
    the hem lifts or the camera looks down the neck."""
    k = B.k
    c = Cage("UnderTorso")
    cols = [18 * j if j <= 10 else -18 * (20 - j) for j in range(20)]
    hem_z, z_arm, zs = info["hem_z"], info["z_arm"], B.sh_z
    zs_ = [hem_z + 0.004 * k, hem_z + 0.03 * k]
    n = 5
    for i in range(1, n + 1):
        zs_.append(lerp(hem_z + 0.03 * k, z_arm, i / n))
    rings = [c.ring([S.pt(a, z, -0.045 * k if q == 0 else -0.018 * k) for a in cols]) for q, z in enumerate(zs_)]
    top = []
    for a in cols:
        p = S.pt(a, zs + 0.012 * k, -0.034 * k)
        top.append((p[0], p[1] * 0.80, p[2]))
    rings.append(c.ring(top))
    nb, nr = B.neck_base, B.neck_r
    ax = S.cx - 0.012 * k
    rings.append(c.ring([(ax + 0.006 * k + (nr + 0.030 * k) * math.cos(D(a)), (nr + 0.034 * k) * math.sin(D(a)),
                          nb - 0.022 * k - 0.012 * k * max(math.cos(D(a)), 0)) for a in cols]))
    c.loft(rings, 0)
    c.weights_from(B.w_upper)
    return c


# --------------------------------------------------------------- trousers --

LEG_PSI = [-54 + 36 * i for i in range(9)] + [270]


def build_trousers(B, o):
    """Jeans / trousers. o: ease, leg_r (thigh, knee, ankle), waist_z, cuff ('turnup' | 'plain'), cuff_h, length.
    Material slots: 0 cloth, 1 cuff (turn-up, shows the lighter inside of the denim), 2 inside, 3 stitching."""
    k = B.k
    c = Cage(o.get("name", "Trousers"))
    wf = B.w_lower
    ease = o.get("ease", 0.018) * k
    r_th, r_kn, r_an = [v * k for v in o.get("leg_r", (0.064, 0.060, 0.057))]
    waist_z = o.get("waist_z", B.waist_z + 0.005 * k)
    bot = o.get("bottom_z", 0.100 * k)
    cuff = o.get("cuff", "turnup")
    cuff_h = o.get("cuff_h", 0.046) * k
    zc = B.crotch_z
    prof = []
    for z in (zc - 0.01 * k, B.hip_z, lerp(B.hip_z, waist_z, 0.6), waist_z + 0.02 * k):
        w, df, db = B.torso(z)
        prof.append((z, w + ease, df + ease * 0.6, db + ease * 0.8))
    S = TorsoSurf(B, prof)
    cx = S.cx
    M = 16
    cols = [22.5 * j if j <= 8 else -22.5 * (M - j) for j in range(M)]
    zrow = [waist_z, waist_z - 0.030 * k, lerp(waist_z, zc, 0.45), lerp(waist_z, zc, 0.72), zc + 0.024 * k]
    lip = c.ring([S.pt(a, waist_z - 0.004 * k, -0.012 * k) for a in cols])
    G = [c.ring([S.pt(a, z) for a in cols]) for z in zrow]
    c.bridge(lip, G[0], 2)
    c.loft(G, 0)
    c.crease(G[0], 0.8)
    c.crease(G[1], 0.7)
    C_ = c.v((cx + 0.004 * k, 0.0, zc - 0.004 * k))
    ly = B.leg_y
    info = {"surf": S, "legs": {}}

    def leg_c(z):
        """Leg axis (x, y) at height z: under the hip at the top, over the ankle at the bottom."""
        t = ss(zc, B.ankle_z, z)
        x = lerp(cx - 0.002 * k, B.bones["Shin_L"][1][0] + 0.004 * k, t)
        return x, ly + 0.001 * k * (1 - t)

    def leg_r(z):
        return interp(z, (bot, B.knee_z, zc - 0.03 * k), (r_an, r_kn, r_th))

    info["leg_c"], info["leg_r"] = leg_c, leg_r
    zleg = [zc - 0.040 * k, zc - 0.095 * k, lerp(zc, B.knee_z, 0.62), B.knee_z + 0.045 * k, B.knee_z + 0.012 * k,
            B.knee_z - 0.022 * k, B.knee_z - 0.065 * k, lerp(B.knee_z, bot, 0.45), lerp(B.knee_z, bot, 0.72)]
    top_end = bot + (cuff_h if cuff == "turnup" else 0.0)
    zleg += [top_end + 0.030 * k, top_end + 0.004 * k]
    for s in (1, -1):
        first = [G[-1][j] for j in range(9)] if s > 0 else [G[-1][(M - j) % M] for j in range(9)]
        first = first + [C_]

        def ring(z, dr=0.0, dz=0.0):
            x0, y0 = leg_c(z)
            r = leg_r(z) + dr
            sq = 1.0
            return c.ring([(x0 + r * math.cos(D(a)) * 1.04, s * (y0 + r * math.sin(D(a)) * sq), z + dz) for a in LEG_PSI])
        rings = [first] + [ring(z) for z in zleg]
        c.loft(rings, 0)
        last = rings[-1]
        if cuff == "turnup":
            a_ = ring(top_end + 0.002 * k, 0.0075 * k)
            b_ = ring(bot + 0.004 * k, 0.0085 * k)
            d_ = ring(bot, 0.0040 * k)
            e_ = ring(bot + 0.004 * k, -0.004 * k)
            f_ = ring(bot + 0.035 * k, -0.007 * k)
            c.bridge(last, a_, 1)
            c.bridge(a_, b_, 1)
            c.bridge(b_, d_, 1)
            c.bridge(d_, e_, 1)
            c.bridge(e_, f_, 2)
            c.crease(a_, 0.9)
            c.crease(last, 0.5)
            c.crease(b_, 0.5)
        else:
            d_ = ring(bot, 0.0)
            e_ = ring(bot + 0.002 * k, -0.005 * k)
            f_ = ring(bot + 0.03 * k, -0.008 * k)
            c.loft([last, d_, e_], 0)
            c.bridge(e_, f_, 2)
            c.crease(d_, 0.8)
    c.weights_from(wf)
    info["zc"] = zc
    info["bot"] = bot
    info["top_end"] = top_end
    info["waist_z"] = waist_z
    return c, S, info


def build_trouser_details(B, S, info, o):
    """Stitched seams, fly, front pocket openings, back pockets, belt loops."""
    k = B.k
    c = Cage("TrouserDetails")
    zc, wz = info["zc"], info["waist_z"]
    leg_c, leg_r = info["leg_c"], info["leg_r"]

    def seam(path, nrm, wd=0.0045, ht=0.0014, mat=3):
        """Raised double-stitched seam ribbon along path; nrm(i) = outward normal at point i."""
        prev = None
        n = len(path)
        for i, p in enumerate(path):
            a, b = path[max(i - 1, 0)], path[min(i + 1, n - 1)]
            T = vnorm(vsub(b, a))
            N = nrm(i)
            Sd = vnorm(vcross(T, N))
            r = c.ring([vadd(p, vscale(Sd, -wd * k)), vadd(vadd(p, vscale(Sd, -wd * 0.45 * k)), vscale(N, ht * k)),
                        vadd(vadd(p, vscale(Sd, wd * 0.45 * k)), vscale(N, ht * k)), vadd(p, vscale(Sd, wd * k))])
            if prev:
                c.bridge(prev, r, mat, closed=False)
            prev = r

    for s in (1, -1):
        # outer side seam, cuff to waist
        path, nrm = [], []
        for i in range(13):
            z = lerp(info["top_end"] + 0.006 * k, zc - 0.03 * k, i / 12)
            x0, y0 = leg_c(z)
            path.append((x0 - 0.004 * k, s * (y0 + leg_r(z) + 0.0006), z))
            nrm.append((0, s, 0))
        for i in range(1, 5):
            z = lerp(zc - 0.03 * k, wz - 0.034 * k, i / 4)
            p = S.pt(s * 92, z, 0.0008)
            path.append(p)
            nrm.append((0, s, 0))
        # front pocket opening: a curved seam from the waistband to the side seam
        path = []
        for i in range(7):
            t = i / 6
            a = lerp(40, 84, t ** 0.8)
            z = lerp(wz - 0.034 * k, wz - 0.034 * k - 0.070 * k, t ** 1.6)
            path.append(S.pt(s * a, z, 0.0012))
        seam(path, lambda i: vnorm((math.cos(D(40 + 7 * i)), s * math.sin(D(40 + 7 * i)), 0)), 0.0042, 0.0026)
        # back pocket: raised pentagon panel
        zt = wz - 0.060 * k
        def fn(u, v, raised):
            hw = 0.046 * k
            y = (0.036 * k + u * 2 * hw)
            z = zt - v * (0.085 * k) - (0.014 * k * (1 - abs(u * 2 - 1))) * v
            x = S.x_back(y, z) - (0.0012 + 0.0045 * raised) * k
            return (x, s * y, z)
        patch(c, fn, 6, 6, mat=0, lip=0.05, crease=0.8)
        # belt loops
        for a in (28, 100, 158):
            p0 = S.pt(s * a, wz - 0.002 * k, 0.004 * k)
            p1 = S.pt(s * a, wz - 0.032 * k, 0.004 * k)
            tube(c, [p0, p1], 0.0045 * k, 4, mat=0, flat=0.45, up=(math.cos(D(a)), s * math.sin(D(a)), 0))
    # fly: centre seam and the J-stitch
    path = [S.pt(0, lerp(wz - 0.034 * k, zc + 0.012 * k, i / 5), 0.0012) for i in range(6)]
    seam(path, lambda i: (1, 0, 0), 0.0036)
    path = []
    for i in range(7):
        t = i / 6
        z = lerp(wz - 0.034 * k, zc + 0.03 * k, t)
        y = 0.022 * k * (1 - t ** 3)
        path.append((S.x_front(y, z) + 0.0012, y, z))
    seam(path, lambda i: (1, 0, 0), 0.0030, 0.0016)
    # button
    p = S.pt(0, wz - 0.016 * k, 0.001)
    b0 = c.ring([(p[0], 0.007 * k * math.cos(a_), p[2] + 0.007 * k * math.sin(a_)) for a_ in [i * math.pi / 3 for i in range(6)]])
    b1 = c.ring([(p[0] + 0.003 * k, 0.006 * k * math.cos(a_), p[2] + 0.006 * k * math.sin(a_)) for a_ in [i * math.pi / 3 for i in range(6)]])
    c.bridge(b0, b1, 4)
    c.tip(b1, (p[0] + 0.0035 * k, 0, p[2]), 4)
    c.weights_from(B.w_lower)
    return c


def sculpt_trousers(ob, B, info, o):
    """Folds: whiskers at the hip crease, behind/over the knee, stacking above the hem."""
    k = B.k
    S = info["surf"]
    amp = o.get("folds", 1.0)
    zc, bot, top_end = info["zc"], info["bot"], info["top_end"]
    kn = B.knee_z
    ly = B.leg_y
    cx = S.cx

    def fn(co, nr):
        x, y, z = co[:, 0], np.abs(co[:, 1]), co[:, 2]
        d = np.zeros(len(co), dtype=np.float32)
        leg = np.clip((zc - z) / (0.04 * k), 0, 1)
        psi = np.arctan2(y - ly, x - cx)          # round the leg: 0 front, +90 outer
        # knee: creases at the back, soft break at the front
        u = (z - kn) / (0.055 * k)
        env = np.exp(-u * u) * leg
        d += 0.0050 * k * env * np.cos((z - kn) / (0.060 * k) * 2 * np.pi + 2.6 * np.sin(psi * 2.0 + 0.4)) \
            * (0.6 - 0.4 * np.cos(psi))
        # stacking above the hem
        u = (z - (top_end + 0.055 * k)) / (0.045 * k)
        env = np.exp(-u * u) * leg
        d += 0.0050 * k * env * np.cos((z - top_end) / (0.060 * k) * 2 * np.pi + 2.8 * np.sin(psi * 2.0 + 1.0))
        # hip whiskers: fan out from the crotch across the upper thigh
        dy, dz = y - 0.01 * k, z - (zc + 0.01 * k)
        dist = np.sqrt(dy * dy + dz * dz + 1e-9)
        ang = np.arctan2(dz, dy)
        env = np.exp(-(dist / (0.10 * k)) ** 2) * np.clip(dist / (0.025 * k), 0, 1) * (x > cx - 0.02)
        d += 0.0038 * k * env * np.cos(ang * 6.0 + 0.4)
        # pressed crease down the front of each leg
        d += 0.0065 * k * leg * np.exp(-(psi / 0.30) ** 2) * np.clip((z - top_end) / (0.03 * k), 0, 1)
        # long vertical drape lines down the leg
        d += 0.0020 * k * leg * np.cos(psi * 3.0 + z / (0.16 * k)) * np.clip((z - top_end) / (0.05 * k), 0, 1)
        d *= amp
        d += o.get("crumple", 0.0024) * k * value_noise(co, 14.0 / k, 8.3)
        return nr * d[:, None]
    displace(ob, fn)
