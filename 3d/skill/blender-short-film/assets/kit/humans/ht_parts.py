"""ht_parts -- hands (separated, jointed fingers), bare limbs, sneakers, socks
and accessories (headphones, glasses). Each builder returns a quad Cage whose
vertices already carry their skin weights.
"""
import math
from ht_core import (Cage, ss, lerp, vlerp, vadd, vsub, vscale, vnorm, vcross, vdot, interp, wnorm)
from ht_body import SIDES
from ht_cloth import tube

D = math.radians
FINGERS = ("Index", "Middle", "Ring", "Pinky")


# ------------------------------------------------------------------ hands --

def build_hands(B, o=None, arm="stub"):
    """Both hands with a forearm stub (arm='stub', hidden in a sleeve) or the whole
    bare arm up into the shoulder (arm='full', for short sleeves).
    Adds the finger bones to B.bones. Topology: 10-vertex rings down the arm and
    palm; every finger is a 4-sided tube extruded from the knuckle ring (webs are
    shared edges); the thumb is extruded from a side quad of the palm."""
    o = o or {}
    c = Cage("Hands")
    k = B.k
    hk = B.hand_len / 0.165
    hx = B.bones["UpperArm_L"][0][0]
    zs = B.sh_z
    A = (40, 65, 90, 115, 140)
    for s, n in SIDES:
        HW = {"Hand_" + n: 1.0}

        def P(x, dy, z):
            return (hx + x, s * (B.wr_y + dy), zs + z)

        def sec(dy, hw, hh, f, dys=(0, 0, 0, 0, 0), drop=0.0, w=None):
            T, Bm = [], []
            for i in range(5):
                xr, zr = hw * math.cos(D(A[i])), hh * math.sin(D(A[i]))
                xf, zf = hw * (1 - i / 2.0), hh * (0.74, 1.0, 1.06, 1.0, 0.70)[i]
                x, z = lerp(xr, xf, f), lerp(zr, zf, f)
                T.append(P(x, dy + dys[i], z + drop))
                Bm.append(P(x, dy + dys[i], -z * lerp(1.0, 0.86, f) + drop))
            pts = T + Bm[::-1]
            if w is None:
                w = [B.w_upper(p) for p in pts]
            return c.ring(pts, w)

        rings = []
        if arm == "full":
            ys = [B.sh_y - 0.035 * k, B.sh_y + 0.02 * k, B.sh_y + 0.07 * k, lerp(B.sh_y, B.el_y, 0.7),
                  B.el_y - 0.022 * k, B.el_y, B.el_y + 0.022 * k, lerp(B.el_y, B.wr_y, 0.4), lerp(B.el_y, B.wr_y, 0.75)]
        else:
            ys = [B.wr_y - 0.105 * k, B.wr_y - 0.06 * k]
        for y in ys:
            r = B.arm_r(y)
            rings.append(sec(y - B.wr_y, r, r, 0.0))
        rw = B.arm_r(B.wr_y)
        rings.append(sec(-0.014 * hk, rw * 1.08, rw * 0.86, 0.25))
        wmix_ = [{"Hand_" + n: 0.6, "ForeArm_" + n: 0.4}] * 10
        rings.append(sec(0.006 * hk, 0.0275 * hk, 0.0125 * hk, 0.6, w=wmix_))
        p1 = sec(0.026 * hk, 0.0345 * hk, 0.0135 * hk, 0.9, w=HW)
        p2 = sec(0.050 * hk, 0.0385 * hk, 0.0135 * hk, 1.0, w=HW, dys=(0.002 * hk, 0, 0, 0, -0.002 * hk))
        p3 = sec(0.068 * hk, 0.0385 * hk, 0.0125 * hk, 1.0, w=HW, dys=(0.002 * hk, 0.003 * hk, 0.002 * hk, -0.002 * hk, -0.008 * hk),
                 drop=-0.001 * hk)
        kn = sec(0.082 * hk, 0.0375 * hk, 0.0105 * hk, 1.0, w=HW, dys=(0.001 * hk, 0.005 * hk, 0.004 * hk, -0.002 * hk, -0.012 * hk),
                 drop=-0.002 * hk)
        c.loft(rings + [p1], 0)
        for i in range(10):                      # p1 -> p2 with the thumb hole on the front side
            if i == 9:
                continue
            c.quad(p1[i], p1[(i + 1) % 10], p2[(i + 1) % 10], p2[i], 0)
        c.loft([p2, p3, kn], 0)
        if arm == "stub":                        # close the stub end
            c.cap(rings[0], 3, 2, 0, m=0)

        def finger(base_ids, name, L, hw, hh, yaw, pitch, curl, parent):
            pts = [c.co[i] for i in base_ids]
            j = tuple(sum(p[q] for p in pts) / 4.0 for q in range(3))
            lens = (L * 0.46, L * 0.29, L * 0.25)
            prev = base_ids
            c.w[base_ids[0]] = c.w[base_ids[0]]
            joints = [j]
            for ph in range(3):
                pt = D(pitch + curl * ph)
                d = (math.sin(D(yaw)) * math.cos(pt), s * math.cos(D(yaw)) * math.cos(pt), -math.sin(pt))
                f = (math.cos(D(yaw)), -s * math.sin(D(yaw)), 0.0)
                u = vnorm(vcross(f, d)) if s > 0 else vnorm(vcross(d, f))
                if u[2] < 0:
                    u = vscale(u, -1)
                bn = "%s%d_%s" % (name, ph + 1, n)
                nxt = "%s%d_%s" % (name, ph + 2, n)
                e = vadd(j, vscale(d, lens[ph]))
                B.bones[bn] = (j, e, parent, True)
                parent = bn
                taper = 1.0 - 0.10 * ph

                def ring_at(t, kw=1.0, kh=1.0, w=None):
                    cc = vadd(j, vscale(d, lens[ph] * t))
                    a, b = hw * taper * kw, hh * taper * kh
                    return c.ring([vadd(cc, vadd(vscale(f, a), vscale(u, b))), vadd(cc, vadd(vscale(f, -a), vscale(u, b))),
                                   vadd(cc, vadd(vscale(f, -a), vscale(u, -b * 1.05))), vadd(cc, vadd(vscale(f, a), vscale(u, -b * 1.05)))],
                                  w)
                if ph < 2:
                    r1 = ring_at(0.5, w={bn: 1.0})
                    r2 = ring_at(1.0, 0.97, 0.97, w={bn: 0.5, nxt: 0.5})
                    c.loft([prev, r1, r2], 0)
                    prev = r2
                else:
                    r1 = ring_at(0.50, 0.96, 0.95, w={bn: 1.0})
                    r2 = ring_at(0.90, 0.72, 0.66, w={bn: 1.0})
                    c.loft([prev, r1, r2], 0)
                    c.quad(*r2, 0)
                j = e
                joints.append(j)
            return joints

        # knuckle ring: T_i = kn[i], B_i = kn[9 - i]
        spec = (("Index", 0.066, 0.0086, 5.0, 3.0), ("Middle", 0.074, 0.0088, 1.0, 4.0),
                ("Ring", 0.068, 0.0084, -3.5, 5.0), ("Pinky", 0.053, 0.0074, -9.0, 7.0))
        for i, (name, L, hw, yaw, pitch) in enumerate(spec):
            ids = (kn[i], kn[i + 1], kn[9 - (i + 1)], kn[9 - i])
            for q in ids:
                c.w[q] = {"Hand_" + n: 1.0}
            finger(ids, name, L * hk, hw * hk, 0.0078 * hk, yaw, pitch, 6.0, "Hand_" + n)
        # thumb out of the front side quad between p1 and p2
        hole = (p1[0], p2[0], p2[9], p1[9])
        pts = [c.co[i] for i in hole]
        j = tuple(sum(p[q] for p in pts) / 4.0 for q in range(3))
        j = vadd(j, (-0.004 * hk, 0, 0))
        prev = hole
        parent = "Hand_" + n
        dirs = ((0.74, 0.62, -0.26), (0.66, 0.72, -0.22), (0.56, 0.80, -0.20))
        lens = (0.027 * hk, 0.023 * hk, 0.020 * hk)
        for ph in range(3):
            d = vnorm((dirs[ph][0], s * dirs[ph][1], dirs[ph][2]))
            u = vnorm(vsub((0.25, 0, 1), vscale(d, vdot((0.25, 0, 1), d))))
            a_ = vscale(vnorm(vcross(u, d)), s)
            bn = "Thumb%d_%s" % (ph + 1, n)
            nxt = "Thumb%d_%s" % (ph + 2, n)
            e = vadd(j, vscale(d, lens[ph]))
            B.bones[bn] = (j, e, parent, True)
            parent = bn
            tp = (1.0, 0.92, 0.84)[ph]

            def tring(t, kw=1.0, w=None):
                cc = vadd(j, vscale(d, lens[ph] * t))
                a, b = 0.0098 * hk * tp * kw, 0.0090 * hk * tp * kw
                return c.ring([vadd(cc, vadd(vscale(u, b), vscale(a_, -a))), vadd(cc, vadd(vscale(u, b), vscale(a_, a))),
                               vadd(cc, vadd(vscale(u, -b), vscale(a_, a))), vadd(cc, vadd(vscale(u, -b), vscale(a_, -a)))], w)
            if ph == 0:
                r1 = tring(0.62, 1.12, w={bn: 0.8, "Hand_" + n: 0.2})
                r2 = tring(1.0, 1.0, w={bn: 0.5, nxt: 0.5})
            elif ph == 1:
                r1 = tring(0.5, 1.0, w={bn: 1.0})
                r2 = tring(1.0, 0.98, w={bn: 0.5, nxt: 0.5})
            else:
                r1 = tring(0.5, 0.98, w={bn: 1.0})
                r2 = tring(0.92, 0.70, w={bn: 1.0})
            c.loft([prev, r1, r2], 0)
            prev = r2
            if ph == 2:
                c.quad(*r2, 0)
            j = e
    return c


def build_bare_legs(B, o=None):
    """Bare legs from inside the shoe up into the hips (for shorts, skirts, dresses)."""
    c = Cage("Legs")
    k = B.k
    hx = B.bones["Thigh_L"][0][0]
    for s, n in SIDES:
        rings = []
        zs = [B.ankle_z - 0.02 * k, B.ankle_z + 0.03 * k, B.ankle_z + 0.11 * k, lerp(B.ankle_z, B.knee_z, 0.72),
              B.knee_z - 0.03 * k, B.knee_z, B.knee_z + 0.035 * k, lerp(B.knee_z, B.crotch_z, 0.5), B.crotch_z - 0.01 * k,
              B.crotch_z + 0.04 * k, B.hip_z + 0.02 * k]
        for z in zs:
            r = B.leg_r(min(z, B.crotch_z))
            t = ss(B.crotch_z, B.ankle_z, z)
            x0 = lerp(hx, B.bones["Shin_L"][1][0] + 0.004 * k, t)
            calf = 0.006 * k * math.exp(-((z - lerp(B.ankle_z, B.knee_z, 0.68)) / (0.07 * k)) ** 2)
            pts = []
            for i in range(10):
                a = 2 * math.pi * i / 10
                rr = r + (calf if math.cos(a) < 0 else 0.0) * abs(math.cos(a))
                pts.append((x0 + rr * math.cos(a), s * (B.leg_y + r * math.sin(a)), z))
            rings.append(c.ring(pts))
        c.loft(rings, 0)
    c.weights_from(B.w_lower)
    return c


# --------------------------------------------------------------- sneakers --

SHOE_N = 20
# material slots of a sneaker
SH_UPPER, SH_SOLE, SH_CAP, SH_ACCENT, SH_TONGUE, SH_LACE, SH_HEEL, SH_INSIDE = range(8)


def build_sneakers(B, o=None):
    """Low-top sneakers: upper lofted from the footprint to the ankle collar, rubber
    sole slab, toe cap, foxing strip, side panel, heel counter, tongue, laces."""
    o = o or {}
    c = Cage("Shoes")
    cl = Cage("Laces")
    k = B.k
    fk = B.foot_len / 0.215
    N = SHOE_N
    L = 0.250 * fk
    W = 0.098 * fk * o.get("width", 1.0)
    sole_h = o.get("sole_h", 0.026) * fk
    for s, n in SIDES:
        an = B.bones["Foot_" + n][0]
        heel_x = an[0] - 0.068 * fk
        yc = an[1]

        def outline(j, grow=0.0, z=0.0):
            a = 2 * math.pi * j / N                     # 0 = toe tip, pi = heel, + = lateral (outer) side
            u = (1 + math.cos(a)) / 2.0
            sn = math.sin(a)
            wp = interp(u, (0.0, 0.25, 0.55, 0.78, 1.0), (0.74, 0.80, 0.92, 1.0, 0.90)) * W / 2
            wp *= 1.07 if sn > 0 else 0.95
            x = heel_x + L * (0.5 + 0.5 * math.copysign(abs(math.cos(a)) ** (0.62 if math.cos(a) > 0 else 0.8), math.cos(a)))
            y = math.copysign(abs(sn) ** 0.78, sn) * wp - 0.010 * fk * u * u
            g = 1.0 + grow
            xm = heel_x + L / 2
            return (xm + (x - xm) * g, s * (y * g) + yc, z)

        cz_back, cz_side, cz_front = (0.118 * fk, 0.094 * fk, 0.112 * fk)

        def collar(j, shrink=1.0, dz=0.0):
            a = 2 * math.pi * j / N
            cs, sn = math.cos(a), math.sin(a)
            rx = (0.056 if cs > 0 else 0.040) * fk * shrink
            ry = 0.036 * fk * shrink
            z = cz_side + (cz_front - cz_side) * max(cs, 0) ** 2 + (cz_back - cz_side) * max(-cs, 0) ** 2
            return (an[0] + 0.004 * fk + rx * cs, yc + s * ry * sn, z + dz)

        ts = (0.0, 0.10, 0.24, 0.42, 0.60, 0.78, 0.92, 1.0)

        def upper_pt(j, t, off=0.0):
            a = 2 * math.pi * j / N
            F = ((1 + math.cos(a)) / 2.0) ** 2.2
            p0 = outline(j, -0.045, sole_h - 0.002 * fk)
            p1 = collar(j)
            g = lerp(t ** 1.9, t, F)
            h_toe = interp(t, (0.0, 0.10, 0.24, 0.42, 1.0), (0.0, 0.30, 0.42, 0.52, 1.0))
            h_side = t ** 0.80
            h = lerp(h_side, h_toe, F)
            x, y = lerp(p0[0], p1[0], g), lerp(p0[1], p1[1], g)
            z = lerp(p0[2], p1[2], h)
            # belly: the upper bulges out a little over the sole before turning in
            bl = 0.006 * fk * math.sin(min(t, 0.6) / 0.6 * math.pi) * (1 - F)
            dx, dy = x - (an[0] + 0.02 * fk), y - yc
            l = math.hypot(dx, dy) or 1.0
            return (x + dx / l * (bl + off), y + dy / l * (bl + off), z + off * 0.6 * F)

        G = [c.ring([upper_pt(j, t) for j in range(N)]) for t in ts]

        def mat(i, j):
            a = (j + 0.5) / N * 360.0
            a = a if a <= 180 else a - 360          # -180..180, 0 toe
            aa = abs(a)
            if i == 0:
                return SH_CAP if aa < 60 else SH_SOLE          # foxing strip
            if aa < 42 and i <= 1:
                return SH_CAP
            if aa < 27 and i >= 3:
                return SH_TONGUE
            if aa > 150 and i <= 4:
                return SH_HEEL
            if 62 < aa < 135 and 1 <= i <= 3:
                return SH_ACCENT
            return SH_UPPER
        for i in range(len(G) - 1):
            for j in range(N):
                c.quad(G[i][j], G[i][(j + 1) % N], G[i + 1][(j + 1) % N], G[i + 1][j], mat(i, j))
        c.crease(G[1], 0.55)
        c.crease(G[-1], 0.6)
        # panel edges read as seams
        for i in range(1, len(G) - 1):
            for j in range(N):
                for (i2, j2) in ((i, j - 1),):
                    if mat(i, j) != mat(i2, j2 % N):
                        a_, b_ = G[i][j], G[i + 1][j]
                        c.cr[(min(a_, b_), max(a_, b_))] = 0.7
                if mat(i, j) != mat(i - 1, j):
                    a_, b_ = G[i][j], G[i][(j + 1) % N]
                    c.cr[(min(a_, b_), max(a_, b_))] = 0.7
        # padded collar rolled inwards, then the lining going down
        r1 = c.ring([collar(j, 0.84, 0.004 * fk) for j in range(N)])
        r2 = c.ring([collar(j, 0.72, -0.012 * fk) for j in range(N)])
        r3 = c.ring([collar(j, 0.70, -0.050 * fk) for j in range(N)])
        c.bridge(G[-1], r1, SH_UPPER)
        c.bridge(r1, r2, SH_INSIDE)
        c.bridge(r2, r3, SH_INSIDE)
        # sole slab
        s0 = c.ring([outline(j, -0.03, 0.0) for j in range(N)])
        s1 = c.ring([outline(j, 0.012, 0.004 * fk) for j in range(N)])
        s2 = c.ring([outline(j, 0.016, sole_h - 0.003 * fk) for j in range(N)])
        s3 = c.ring([outline(j, -0.02, sole_h + 0.001 * fk) for j in range(N)])
        s4 = c.ring([outline(j, -0.10, sole_h + 0.001 * fk) for j in range(N)])
        c.loft([s0, s1, s2, s3, s4], SH_SOLE)
        c.crease(s1, 0.7)
        c.crease(s2, 0.8)
        c.cap(s0, 6, 4, N - 3, m=SH_SOLE)
        c.cap(s4, 6, 4, N - 3, m=SH_SOLE)
        # toe bumper: thicker rubber band round the front of the sole
        # laces: bars across the tongue + the two eyestay strips
        for q, t in enumerate((0.47, 0.57, 0.67, 0.77, 0.87)):
            path = []
            for jj in (-2.2, -1.4, -0.5, 0.5, 1.4, 2.2):
                jf = jj % N
                j0 = int(math.floor(jf))
                p = vlerp(upper_pt(j0, t, 0.0045 * fk), upper_pt((j0 + 1) % N, t, 0.0045 * fk), jf - j0)
                sk = 0.006 * fk * (jj / 2.2) * (1 if q % 2 else -1)
                path.append((p[0] + sk, p[1], p[2] + (0.003 * fk if abs(jj) < 1 else 0.0)))
            tube(cl, path, 0.0036 * fk, 4, mat=SH_LACE)
        # bow
        pb = upper_pt(0, 0.93, 0.008 * fk)
        for sg in (1, -1):
            tube(cl, [pb, (pb[0] + 0.004 * fk, pb[1] + sg * 0.016 * fk, pb[2] + 0.006 * fk),
                     (pb[0] + 0.016 * fk, pb[1] + sg * 0.024 * fk, pb[2] - 0.008 * fk)], 0.0032 * fk, 4, mat=SH_LACE)
        # sock / ankle filling the collar, up the shin under the trouser leg
        sk_r = []
        for z, r in ((cz_side - 0.045 * fk, 0.026), (cz_side + 0.01 * fk, 0.0285), (0.15 * k, 0.031), (0.24 * k, 0.036)):
            sk_r.append(c.ring([(an[0] + 0.002 * fk + r * fk * math.cos(2 * math.pi * q / 10) * 1.1,
                                 yc + s * r * fk * math.sin(2 * math.pi * q / 10), z) for q in range(10)]))
        c.loft(sk_r, SH_INSIDE)
    c.weights_from(B.w_foot)
    cl.weights_from(B.w_foot)
    return c, cl


# ------------------------------------------------------------- accessories --

def build_headphones(B, S, o=None):
    """Headphones worn round the neck: band behind the neck, cups resting on the collar bones."""
    o = o or {}
    c = Cage("Headphones")
    k = B.k * o.get("scale", 1.0)
    ks = o.get("size", 1.2)
    nb = B.neck_base
    ax = S.cx - 0.012 * B.k
    W = {"Chest": 0.85, "Neck": 0.15}
    seg = 12
    cups = {}
    for s in (1, -1):
        cc = (ax + 0.090 * k, s * 0.074 * k, nb - 0.050 * k)
        axis = vnorm((0.62, s * 0.74, 0.26))
        u = vnorm(vcross(axis, (0, 0, 1)))
        v = vnorm(vcross(u, axis))
        cups[s] = (cc, axis, v)

        def ring(d, r, kz=1.18):
            p0 = vadd(cc, vscale(axis, d * k * ks))
            r = r * ks
            return c.ring([vadd(p0, vadd(vscale(u, r * k * math.cos(2 * math.pi * q / seg)),
                                         vscale(v, r * k * kz * math.sin(2 * math.pi * q / seg)))) for q in range(seg)], W)
        prof = [(-0.020, 0.018, 2), (-0.022, 0.027, 2), (-0.016, 0.033, 2), (-0.006, 0.034, 2), (-0.004, 0.031, 0),
                (0.000, 0.0305, 0), (0.008, 0.031, 0), (0.014, 0.027, 0), (0.016, 0.020, 1), (0.0135, 0.014, 1)]
        rs = [ring(d, r) for d, r, m in prof]
        for i in range(len(rs) - 1):
            c.bridge(rs[i], rs[i + 1], prof[i + 1][2])
        c.cap(rs[0], 3, 3, 0, m=2)
        c.cap(rs[-1], 3, 3, 0, m=1)
        c.crease(rs[4], 0.8)
        c.crease(rs[7], 0.5)
        c.crease(rs[8], 0.7)
    # band round the back of the neck
    path = []
    n = 14
    for i in range(n + 1):
        a = lerp(-132, 132, i / n)             # angle from the back
        rr = 0.064 * k
        z = nb + 0.014 * k + 0.016 * k * math.cos(D(a) * 0.68) ** 2
        path.append((ax - 0.004 * k - rr * math.cos(D(a)), rr * math.sin(D(a)) * 1.0, z))
    for s, i0 in ((-1, 0), (1, n)):
        cc, axis, v = cups[s]
        end = vadd(cc, vadd(vscale(v, 0.034 * k * ks), vscale(axis, -0.004 * k)))
        path[i0] = vlerp(path[i0], end, 0.55)
        if s < 0:
            path.insert(0, end)
        else:
            path.append(end)
    prev = None
    m_ = len(path)
    for i, p in enumerate(path):
        a_, b_ = path[max(i - 1, 0)], path[min(i + 1, m_ - 1)]
        T = vnorm(vsub(b_, a_))
        out = vnorm((p[0] - ax, p[1], 0.0))
        up = vnorm(vcross(T, out))
        if up[2] < 0:
            up = vscale(up, -1)
        hw, th = 0.0150 * k, 0.0060 * k
        r = c.ring([vadd(p, vadd(vscale(up, -hw), vscale(out, -th))), vadd(p, vadd(vscale(up, -hw), vscale(out, th))),
                    vadd(p, vadd(vscale(up, hw), vscale(out, th))), vadd(p, vadd(vscale(up, hw), vscale(out, -th)))], W)
        if prev:
            c.bridge(prev, r, 0)
        else:
            c.quad(*r, 0)
        prev = r
    c.quad(*prev, 0)
    return c


def build_glasses(hs, o=None):
    """Simple rectangular glasses frames riding the Head bone."""
    o = o or {}
    c = Cage("Glasses")
    W = {"Head": 1.0}
    ey, ez = hs.eye_y, 0.131
    xf = hs.surf_x(ey, ez) + 0.012
    hw, hh = 0.034 * o.get("size", 1.0), 0.024 * o.get("size", 1.0)
    for s in (1, -1):
        loop = []
        for q in range(12):
            a = 2 * math.pi * q / 12
            cs, sn = math.cos(a), math.sin(a)
            n_ = o.get("round", 3.5)
            x_, z_ = math.copysign(abs(cs) ** (2 / n_), cs) * hw, math.copysign(abs(sn) ** (2 / n_), sn) * hh
            loop.append((xf - 0.012 * (abs(ey + x_) / 0.1) ** 2, s * (ey + x_), ez + z_))
        loop.append(loop[0])
        tube(c, loop, 0.0028, 4, w=W, mat=0, cap=False, up=(1, 0, 0))
        tube(c, [(xf - 0.006, s * (ey + hw), ez + 0.004), (xf - 0.06, s * (ey + hw + 0.012), ez + 0.006),
                 (xf - 0.125, s * (ey + hw + 0.008), ez - 0.004)], 0.0024, 4, w=W, mat=0)
    tube(c, [(xf, -(ey - hw), ez + 0.006), (xf + 0.003, 0, ez + 0.009), (xf, ey - hw, ez + 0.006)], 0.0026, 4, w=W, mat=0)
    c.transform(hs.to_body)
    return c
