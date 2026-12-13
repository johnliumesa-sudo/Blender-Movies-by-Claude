"""ht_hair -- hair as a faceted scalp cap plus layered, tapered clumps.

A clump is a short loft (4-point ridge section, pointed tip) that runs over the
scalp in head-surface coordinates (row parameter v, section angle phi), so a
style is just a list of (where it starts, where it ends, how wide, how far it
lifts off the head). Styles are registered in HAIR_STYLES.
"""
import math
import random
from ht_core import Cage, ss, lerp, vlerp, vadd, vsub, vscale, vnorm, vcross, interp
from ht_head import NR, CROWN_Z

D = math.radians
HEADW = {"Head": 1.0}


class Scalp:
    """Head-surface coordinates extended over the crown."""

    def __init__(self, hs):
        self.hs = hs
        self.centre = (-0.012, 0.0, 0.165)

    def pt(self, v, phi_deg, off=0.0):
        """Head-local point at row v (0..17), signed angle phi (deg, + = left), pushed out by off."""
        hs = self.hs
        side = 1.0 if phi_deg >= 0 else -1.0
        phi = D(min(abs(phi_deg), 180.0))
        if v <= NR - 1:
            p = hs.surf(v, phi)
        else:
            t = min(v - (NR - 1), 1.0)
            p0 = hs.surf(NR - 1, phi)
            c0 = (-0.012, 0.0, CROWN_Z)
            k = math.sin(t * math.pi / 2)
            p = (lerp(p0[0], c0[0], k), lerp(p0[1], c0[1], k), lerp(p0[2], c0[2], 1 - (1 - t) ** 2))
        p = (p[0], p[1] * side, p[2])
        if off:
            n = self.normal(p)
            p = vadd(p, vscale(n, off))
        return p

    def normal(self, p):
        c = self.centre
        return vnorm((p[0] - c[0], (p[1] - c[1]) * 1.05, (p[2] - c[2]) * 0.9))


def clump(c, sc, path, width, thick, mat=0, twist=0.0, tipw=0.0, steps=None, root_w=0.55, w=HEADW, belly=0.25):
    """Loft one tapered clump along `path` (list of head-local points). Returns nothing."""
    n = len(path)
    rings = []
    for i, p in enumerate(path[:-1]):
        t = i / (n - 1.0)
        a, b = path[max(i - 1, 0)], path[min(i + 1, n - 1)]
        T = vnorm(vsub(b, a))
        N = sc.normal(p)
        Bn = vnorm(vcross(T, N))
        N = vnorm(vcross(Bn, T))
        if twist:
            ang = twist * t
            Bn, N = (vadd(vscale(Bn, math.cos(ang)), vscale(N, math.sin(ang))),
                     vadd(vscale(N, math.cos(ang)), vscale(Bn, -math.sin(ang))))
        wt = (root_w + (1 - root_w) * min(1.0, t / max(belly, 1e-3))) * (1.0 - t ** 2.6) + tipw * t
        hw = width * 0.5 * wt
        th = thick * (0.7 + 0.3 * min(1.0, t * 4)) * (1.0 - 0.75 * t ** 1.5)
        rings.append(c.ring([vadd(p, vadd(vscale(Bn, -hw), vscale(N, 0.10 * th))),
                             vadd(p, vscale(N, th)),
                             vadd(p, vadd(vscale(Bn, hw), vscale(N, 0.10 * th))),
                             vadd(p, vscale(N, -0.45 * th))], w))
    c.loft(rings, mat)
    c.quad(*rings[0], mat)
    c.tip(rings[-1], path[-1], mat, w)


def scalp_path(sc, phi0, v0, phi1, v1, lift=0.02, base=0.008, n=6, sweep=0.0, flick=0.0, lift_pow=1.8, droop=0.0):
    """Clump spine from (phi0, v0) to (phi1, v1) over the scalp; lifts away towards the tip.
    sweep bows the path sideways (deg at mid), flick kicks the last point outwards, droop pulls the tip down."""
    pts = []
    for i in range(n + 1):
        t = i / n
        phi = lerp(phi0, phi1, t) + sweep * math.sin(t * math.pi)
        v = lerp(v0, v1, t)
        off = base + lift * (t ** lift_pow)
        p = sc.pt(v, phi, off)
        if droop:
            p = (p[0], p[1], p[2] - droop * t * t)
        pts.append(p)
    if flick:
        a, b = pts[-2], pts[-1]
        nrm = sc.normal(b)
        pts[-1] = vadd(b, vscale(nrm, flick))
    return pts


def scalp_cap(c, sc, hairline, off0=0.004, off1=0.011, ncol=14, nrow=5, mat=0):
    """Faceted under-layer covering the skull above `hairline(phi_deg) -> v`."""
    angs = [180.0 * i / ncol for i in range(ncol + 1)]
    cols = [a for a in angs] + [-a for a in angs[-2:0:-1]]
    rings = []
    for r in range(nrow + 1):
        t = r / nrow
        pts = []
        for a in cols:
            v0 = hairline(abs(a))
            v = lerp(v0, NR - 1.0, t ** 0.9)
            pts.append(sc.pt(v, a, lerp(off0, off1, min(1.0, t * 2.5))))
        rings.append(c.ring(pts, HEADW))
    # turned-under lip so the hairline has thickness
    lip = c.ring([sc.pt(hairline(abs(a)) + 0.25, a, -0.002) for a in cols], HEADW)
    c.bridge(lip, rings[0], mat)
    c.loft(rings, mat)
    top = rings[-1]
    n = len(top)
    a_ = 6
    b_ = n // 2 - a_
    start = (-(a_ // 2)) % n
    c.cap(top, a_, b_, start, bulge=(0, 0, 0.022), m=mat, w=HEADW)
    return rings


# ------------------------------------------------------------------ styles --

def hair_spiky(hs, opt, rng):
    """Jack: chunky layered spikes, side-swept fringe, tufts in front of the ears."""
    c = Cage("Hair")
    sc = Scalp(hs)
    vol = opt.get("volume", 1.0)
    length = opt.get("length", 1.0)

    def hairline(a):
        return interp(a, (0, 40, 62, 78, 88, 96, 114, 124, 140, 180),
                      (13.9, 13.7, 13.0, 11.6, 10.6, 10.9, 10.7, 8.0, 5.2, 4.3))
    scalp_cap(c, sc, hairline, off0=0.008, off1=0.026 * vol, ncol=14, nrow=5)

    def add(phi0, v0, phi1, v1, width, lift, thick=0.022, sweep=0.0, flick=0.0, n=6, base=0.014, droop=0.0,
            twist=0.0, lift_pow=1.8, root_w=0.6, mat=None):
        path = scalp_path(sc, phi0, v0, phi1, v1, lift * vol, base * vol, n, sweep, flick * vol, lift_pow, droop)
        clump(c, sc, path, width, thick * vol, rng.choice((0, 0, 1)) if mat is None else mat, twist, root_w=root_w, belly=0.4)

    j = lambda a: rng.uniform(-a, a)
    # --- under layer: back and sides, ending just past the hairline with out-flicked tips
    for a in range(-165, 166, 30):
        if abs(a) < 70:
            continue
        hl = hairline(abs(a))
        add(a + j(4), 15.0 + j(0.3), a + j(8), hl - (0.5 + j(0.3)) * length, 0.110 + j(0.010), 0.020 + j(0.006),
            flick=0.016 + j(0.006), sweep=j(6), thick=0.028, base=0.016)
    # --- middle layer
    for a in range(-150, 151, 37):
        if abs(a) < 50:
            continue
        hl = hairline(abs(a))
        add(a + j(5), 16.3 + j(0.2), a + 10 + j(10), hl + 2.0 + j(0.5), 0.105 + j(0.010), 0.034 + j(0.008),
            flick=0.024 + j(0.006), sweep=8 + j(8), thick=0.032, base=0.020)
    # --- tufts in front of the ears
    for s in (1, -1):
        add(s * 82, 13.4, s * 86, 9.4, 0.040, 0.004, thick=0.014, base=0.008, flick=0.004)
        add(s * 66, 14.6, s * 77, 10.6, 0.062, 0.012, thick=0.020, base=0.012, flick=0.010)
    # --- fringe: parting left of centre, a big sweep to the character's right, shorter pieces to the left
    part = 16.0
    fr = [  # phi0, v0, phi1, v1, width, lift
        (part - 2, 16.0, -30, 12.25, 0.092, 0.014),
        (part - 22, 15.8, -56, 11.75, 0.086, 0.014),
        (part - 40, 15.4, -72, 11.2, 0.070, 0.014),
        (part + 6, 16.0, 6, 12.75, 0.070, 0.016),
        (part + 14, 15.9, 36, 12.35, 0.086, 0.016),
        (part + 30, 15.5, 60, 11.6, 0.076, 0.014),
        (part + 2, 16.5, -14, 13.5, 0.086, 0.040),
        (part + 24, 16.3, 34, 13.6, 0.080, 0.040),
        (part - 26, 16.2, -46, 13.2, 0.086, 0.036),
    ]
    for (p0, v0, p1, v1, wd, lf) in fr:
        add(p0 + j(2), v0, p1 + j(3), v1 - (length - 1.0) * 0.6, wd, lf, thick=0.024, sweep=j(5), base=0.016,
            flick=0.004, lift_pow=2.4)
    # --- crown: spikes swirling out of the whorl
    for n_, a in enumerate(range(-150, 180, 60)):
        add(a + j(10), 16.8 + j(0.1), a + 30 + j(10), 14.9 + j(0.3), 0.100 + j(0.008), 0.026 + j(0.008),
            flick=0.014 + j(0.006), thick=0.034, sweep=14 + j(6), lift_pow=1.3, base=0.022)
    # --- cowlick spikes on top
    for (a0, a1, v1, lf) in ((40, 66, 16.0, 0.040), (-6, 30, 16.3, 0.044)):
        add(a0, 16.9, a1, v1, 0.046, lf, thick=0.020, flick=0.012, lift_pow=1.1, base=0.018)
    c.transform(hs.to_body)
    return c


def hair_short(hs, opt, rng):
    """Neat short cut (William, Tyler): tight cap, short layered fringe."""
    c = Cage("Hair")
    sc = Scalp(hs)
    vol = opt.get("volume", 1.0)

    def hairline(a):
        return interp(a, (0, 40, 62, 78, 88, 96, 114, 124, 140, 180),
                      (13.6, 13.5, 13.0, 12.0, 11.2, 11.0, 10.8, 9.0, 7.0, 6.2))
    scalp_cap(c, sc, hairline, off1=0.014 * vol)
    j = lambda a: rng.uniform(-a, a)

    def add(phi0, v0, phi1, v1, width, lift, thick=0.012, **kw):
        path = scalp_path(sc, phi0, v0, phi1, v1, lift * vol, 0.011 * vol, 5, kw.get("sweep", 0.0), kw.get("flick", 0.0))
        clump(c, sc, path, width, thick * vol, rng.choice((0, 0, 1)))
    for a in range(-170, 171, 20):
        if abs(a) < 55:
            continue
        add(a + j(4), 16.0, a + j(6), hairline(abs(a)) - 0.3, 0.062, 0.008, flick=0.004)
    part = opt.get("part", -20.0)
    for a in range(-60, 61, 15):
        add(part + (a - part) * 0.3, 16.2, a + j(3), 13.25 + j(0.25) + 0.5 * (abs(a) < 20), 0.050, 0.016, sweep=j(4))
    for a in range(-150, 180, 36):
        add(a, 16.9, a + 20, 15.3, 0.060, 0.016, thick=0.014)
    c.transform(hs.to_body)
    return c


def hair_ponytail(hs, opt, rng):
    """Pulled-back hair tied high at the back (Emma, Lily, Mom); opt tail = tail length (m), 0.06 gives a bun-like knot."""
    c = Cage("Hair")
    sc = Scalp(hs)
    vol = opt.get("volume", 1.0)
    tail = opt.get("tail", 0.26)

    def hairline(a):
        return interp(a, (0, 40, 62, 78, 88, 96, 114, 124, 140, 180),
                      (13.7, 13.6, 13.1, 12.1, 11.3, 11.0, 10.6, 9.2, 7.6, 6.8))
    scalp_cap(c, sc, hairline, off1=0.016 * vol)
    j = lambda a: rng.uniform(-a, a)
    tie_v, tie_off = 13.2, 0.030 * vol
    tie = sc.pt(tie_v, 180.0, tie_off)

    def add(path, width, thick):
        clump(c, sc, path, width, thick * vol, rng.choice((0, 0, 1)), root_w=0.7, belly=0.3)
    # strands swept from the hairline back to the tie
    for a in range(-160, 161, 20):
        hl = hairline(abs(a))
        pts = []
        for i in range(8):
            t = i / 7.0
            phi = a + (180.0 * (1 if a >= 0 else -1) - a) * t
            v = hl + (tie_v - hl) * t + 1.6 * math.sin(t * math.pi)
            pts.append(sc.pt(v, phi, 0.012 * vol + 0.010 * math.sin(t * math.pi)))
        add(pts, 0.078 + j(0.008), 0.014)
    # side-parted fringe wisps
    for a in (-34, -12, 14, 38):
        add(scalp_path(sc, a * 0.4, 16.4, a + j(4), 13.1, 0.010 * vol, 0.012 * vol, 5, j(4), 0.003), 0.058, 0.012)
    # hair tie and the tail
    hc = c
    for k in range(9):
        ang = k / 9.0 * 2 * math.pi
        off = (0.0, 0.034 * math.cos(ang), 0.034 * math.sin(ang))
        pts = []
        for i in range(7):
            t = i / 6.0
            sway = 0.018 * math.sin(t * 2.4 + k)
            pts.append((tie[0] - 0.03 - 0.05 * t - 0.02 * t * t, tie[1] + off[1] * (1.0 - 0.5 * t) + sway * (k % 2 * 2 - 1),
                        tie[2] + off[2] * (1.0 - 0.6 * t) - tail * (t ** 1.25)))
        add(pts, 0.050 + j(0.006), 0.022)
    tc = opt.get("tie_color_mat", 1)
    for k in range(8):
        a0, a1 = k / 8.0 * 2 * math.pi, (k + 1) / 8.0 * 2 * math.pi
    c.transform(hs.to_body)
    return hc


def hair_bun(hs, opt, rng):
    o = dict(opt); o.setdefault("tail", 0.07)
    return hair_ponytail(hs, o, rng)


HAIR_STYLES = {"spiky": hair_spiky, "short": hair_short, "ponytail": hair_ponytail, "bun": hair_bun}


def build_hair(hs, style, opt=None, seed=7):
    rng = random.Random(seed)
    return HAIR_STYLES[style](hs, opt or {}, rng)
