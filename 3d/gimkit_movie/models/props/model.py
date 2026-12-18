"""model.py -- the hero prop kit.  One build_* function per prop, each returns a Prop instance
(.root to place / animate, .parts, set_* controls).  All designs are original, generic shapes.

    import model as props
    bolt = props.build_bolt('Bolt1').place((1.0, 0.0, 0.5))
    sign = props.build_day_sign('PlazaSign'); sign.set_day('wed')

Props face +X, Z up, units = metres-ish (scale figure 0.95, kid 1.45).  See README.md."""
import math
import os
import sys
import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)
import bpy                                   # noqa: E402
from mathutils import Matrix                 # noqa: E402
from propkit import (MB, Prop, T, S, RX, RY, RZ, FACE, TAU, frame, mat, set_emit, set_col, bsdf, srgb,   # noqa: E402
                     fillet, offset, rect, circle, stadium, star, ccw, smooth_keys, prism, rbox, lathe, tube,
                     band, bez)

# ----------------------------------------------------------------------------- palette
YEL, AMB, PALE = '#ffd23c', '#f08a1d', '#fff2b0'
NAVY, NAVY2, STEEL = '#1b2030', '#2a3350', '#aab4cc'
SLATE, OFFW, BLUE = '#3a4155', '#e4e6ec', '#2d5fd0'


def m_rubber(name, col):
    return mat(name, col, rough=0.8, spec=0.3, vary=0.07, vary_scale=14.0, bump=0.12, bump_scale=420.0)


def m_paint(name, col, rough=0.55):
    return mat(name, col, rough=rough, vary=0.07)


def m_cloth(name, col):
    return mat(name, col, rough=0.88, spec=0.25, vary=0.05, vary_scale=20.0, bump=0.35, bump_scale=900.0)


def m_metal(name, col, rough=0.38):
    return mat(name, col, rough=rough, metal=1.0, vary=0.06, vary_scale=45.0)


def m_glow(name, col, es=2.0, unique=True, alpha=1.0, rough=0.5):
    return mat(name, col, rough=rough, emit=col, es=es, alpha=alpha, unique=unique)


# ============================================================================= scale dummy
def build_scale_dummy(name='ScaleDummy', kid_post=True):
    """Neutral grey 0.95-tall scale figure (a plain rounded bollard, not a character) and an
    optional 1.45 height gauge post beside it."""
    p = Prop(name)
    g = m_paint('dummy_grey', '#9299a3', 0.9)
    d = m_paint('dummy_dark', '#565c66', 0.9)
    mb = MB()
    prof = fillet([(0, 0), (0.27, 0), (0.33, 0.10), (0.345, 0.45), (0.30, 0.78), (0.17, 0.93), (0, 0.95)], 0.12, 4,
                  closed=False)
    lathe(mb, prof, 40, 0)
    if kid_post:
        rbox(mb, 0.03, 0.03, 1.45, 0.006, 0.004, 1, xf=T(0.52, 0, 0.725))
        rbox(mb, 0.16, 0.03, 0.02, 0.004, 0.004, 1, xf=T(0.52, 0, 1.44))
        rbox(mb, 0.10, 0.03, 0.012, 0.004, 0.003, 1, xf=T(0.52, 0, 0.95))
        lathe(mb, fillet([(0, 0), (0.07, 0), (0.07, 0.015), (0, 0.02)], 0.006, 2, closed=False), 16, 1, xf=T(0.52, 0, 0))
    p.part('body', mb, [g, d])
    p.text('h95', '0.95', 0.09, 0.002, d, T(0, -0.35, 0.55) @ FACE)
    if kid_post:
        p.text('h145', '1.45', 0.08, 0.002, d, T(0.52, -0.02, 1.53) @ FACE)
    return p


# ============================================================================= 1. energy bolt token
BOLT = np.array([(0.065, 0.160), (-0.030, 0.160), (-0.085, -0.005), (-0.010, -0.005), (-0.050, -0.160),
                 (0.085, 0.030), (0.020, 0.030)])


def bolt_outline(scale=1.0, r=0.012):
    return fillet(ccw(BOLT) * scale, r * scale, 3)


class Bolt(Prop):
    kind = 'bolt'

    def set_glow(self, strength=1.0):
        """0 = unlit plastic token, 1 = default pickup glow, 3+ = charged."""
        set_emit(self.m_face, 0.9 * strength)
        set_emit(self.m_rim, 0.35 * strength)
        set_emit(self.m_spark, 3.0 * strength)
        self.root['glow'] = strength
        return self


def build_bolt(name='Bolt', halo=True):
    """Yellow lightning-bolt pickup token, 0.32 tall, origin at its centre.  Chunky amber body with
    raised bright faces on both sides, a corner sparkle and a tilted orbit ring with two beads."""
    p = Bolt(name)
    p.m_face = m_glow(name + '_face', YEL, 0.9)
    p.m_rim = m_glow(name + '_rim', AMB, 0.35)
    p.m_spark = m_glow(name + '_spark', '#fffbe0', 3.0)
    mb = MB()
    O = ccw(BOLT)
    prism(mb, O, -0.032, 0.032, 0.013, 3, 1, xf=FACE, corner=(0.012, 3))
    In = offset(O, 0.019, 0.12)
    prism(mb, In, 0.030, 0.041, 0.005, 2, 0, xf=FACE, corner=(0.007, 2))
    prism(mb, In, -0.041, -0.030, 0.005, 2, 0, xf=FACE, corner=(0.007, 2))
    hl = fillet([(-0.010, 0.122), (0.014, 0.122), (-0.002, 0.070), (-0.022, 0.070)], 0.004, 2)   # highlight chip
    prism(mb, hl, 0.040, 0.044, 0.0015, 1, 2, xf=FACE)
    sp = fillet(star(4, 0.03, 0.009), 0.002, 1)
    prism(mb, sp, -0.006, 0.006, 0.003, 1, 2, xf=T(-0.092, -0.03, 0.135) @ FACE)
    if halo:
        th = np.linspace(0, TAU, 64, endpoint=False)
        ring = np.stack([0.185 * np.cos(th), 0.185 * np.sin(th), np.zeros(64)], 1)
        tilt = RY(-18) @ RX(72)
        tube(mb, ring, 0.0045, 6, 1, closed=True, xf=tilt)
        for a in (0.9, 0.9 + math.pi):
            c = (0.185 * math.cos(a), 0.185 * math.sin(a), 0)
            prism(mb, fillet(star(4, 0.022, 0.008), 0.002, 1), -0.006, 0.006, 0.003, 1, 2, xf=tilt @ T(*c) @ RX(90))
    p.part('token', mb, [p.m_face, p.m_rim, p.m_spark])
    return p


# ============================================================================= 2. energy counter pill
class Counter(Prop):
    kind = 'counter'

    def set_value(self, n):
        """Show an integer (or any short string) next to the bolt; the digits shrink to fit."""
        s = str(int(n)) if not isinstance(n, str) else n
        cu = self.parts['digits'].data
        cu.body = s
        cu.size = min(0.115, 0.30 / (0.62 * max(len(s), 1)))
        self.root['value'] = s
        return self

    def set_lit(self, strength=1.0):
        set_emit(self.m_digit, 1.2 * strength)
        set_emit(self.m_bolt, 1.0 * strength)
        return self


def build_counter(name='EnergyCounter', value=100):
    """Dark pill sign 0.58 x 0.20 with a bolt icon and settable digits; origin at its centre.
    Raised bead border, inset screen, status lamp, back plate with two standoffs for mounting."""
    p = Counter(name)
    body = m_paint('ctr_body', NAVY, 0.55)
    scr = m_paint('ctr_screen', NAVY2, 0.5)
    trim = m_metal('ctr_trim', STEEL, 0.42)
    p.m_bolt = m_glow(name + '_bolt', YEL, 1.0)
    p.m_digit = m_glow(name + '_digit', '#fff3c4', 1.2)
    lamp = m_glow(name + '_lamp', '#5dff9a', 2.0)
    mb = MB()
    O = stadium(0.58, 0.20, 12)
    prism(mb, O, -0.026, 0.026, 0.012, 3, 0, xf=FACE)
    prism(mb, offset(O, 0.024), 0.024, 0.030, 0.003, 1, 1, xf=FACE)
    ring = offset(O, 0.013)
    tube(mb, np.column_stack([ring, np.full(len(ring), 0.027)]), 0.0065, 8, 2, closed=True, xf=FACE)
    prism(mb, ccw(BOLT) * 0.40, 0.029, 0.040, 0.004, 2, 3, xf=T(-0.185, 0, 0) @ FACE, corner=(0.005, 2))
    lathe(mb, [(0, 0.012), (0.006, 0.011), (0.010, 0.006), (0.011, 0)], 12, 4, xf=T(0.235, -0.029, 0) @ FACE)
    prism(mb, stadium(0.36, 0.10, 8), -0.05, -0.024, 0.004, 1, 2, xf=FACE)          # back plate
    for x in (-0.11, 0.11):
        lathe(mb, fillet([(0, -0.085), (0.02, -0.085), (0.02, -0.07), (0.012, -0.065), (0.012, -0.045)], 0.003, 1,
                         closed=False), 12, 2, xf=T(x, 0, 0) @ FACE)
    p.part('sign', mb, [body, scr, trim, p.m_bolt, lamp])
    p.text('digits', '0', 0.115, 0.006, p.m_digit, T(0.045, -0.031, 0) @ FACE, bevel=0.0015, bold=0.002)
    p.set_value(value)
    return p


# ============================================================================= 3. coin (+ stack)
def _coin_mesh():
    me = bpy.data.meshes.get('PropCoinMesh')
    if me is not None:
        return me
    gold = m_metal('coin_gold', '#f0b638', 0.34)
    field = m_metal('coin_field', '#c98a1c', 0.5)
    hi = m_metal('coin_emblem', '#ffd66a', 0.3)
    mb = MB()
    R, h, f, e = 0.070, 0.009, 0.0052, 0.0025
    prof = fillet([(0, -f), (0.053, -f), (0.057, -h), (R - e, -h), (R, -h + e), (R, h - e), (R - e, h), (0.057, h),
                   (0.053, f), (0, f)], 0.0012, 2, closed=False)

    def reed(Rr, TH, Z):
        return np.where(Rr > R - 1e-4, Rr + 0.0011 * np.cos(TH * 36), Rr), Z
    lathe(mb, prof, 144, lambda r, z: 1 if r < 0.0535 else 0, mod=reed)
    s = np.linspace(0, 1, 9)

    def leaf(L, W, ang, root):
        up = np.stack([L * s, W * np.sin(math.pi * s) ** 0.8 * (1 - 0.35 * s)], 1)
        O = np.vstack([up, (up * [1, -1])[-2:0:-1]])
        a = math.radians(ang)
        Rm = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
        return O @ Rm.T + root
    for side in (T(), RX(180)):                                   # sprout emblem on both faces
        prism(mb, leaf(0.036, 0.013, 38, (0.001, -0.004)), f - 0.001, f + 0.0034, 0.0014, 2, 2, xf=side)
        prism(mb, leaf(0.029, 0.011, 142, (-0.001, -0.004)), f - 0.001, f + 0.0034, 0.0014, 2, 2, xf=side)
        stem = np.array([(-0.0035, -0.034), (0.0035, -0.034), (0.003, -0.002), (-0.003, -0.002)])
        prism(mb, fillet(stem, 0.002, 2), f - 0.001, f + 0.003, 0.0012, 2, 2, xf=side)
        for k in range(12):
            a = TAU * (k + 0.5) / 12
            prism(mb, circle(0.0024, 8), f - 0.001, f + 0.0022, 0.001, 1, 0,
                  xf=side @ T(0.0475 * math.cos(a), 0.0475 * math.sin(a), 0))
    return mb.mesh('PropCoinMesh', [gold, field, hi], sharp=30.0)


def build_coin(name='Coin', upright=True):
    """Gold coin, 0.14 across, reeded edge, raised rim, original sprout emblem on both faces, origin
    at its centre.  upright=True stands it on edge facing the front (spin root about Z)."""
    p = Prop(name)
    p.root['prop_kind'] = 'coin'
    p.instance('coin', _coin_mesh(), FACE if upright else None)
    return p


def build_coin_stack(name='CoinStack', n=6, seed=3, leaning=True):
    """A wobbly stack of n coins on the ground (origin at ground centre) plus one coin leaning on it."""
    p = Prop(name)
    p.root['prop_kind'] = 'coin_stack'
    rs = np.random.RandomState(seed)
    me = _coin_mesh()
    for i in range(n):
        dx, dy = rs.uniform(-0.007, 0.007, 2)
        p.instance('coin%d' % i, me, T(dx, dy, 0.009 + i * 0.0182) @ RZ(rs.uniform(0, 360)) @ RX(rs.uniform(-1.5, 1.5)))
    if leaning:
        p.instance('lean', me, T(0.112, -0.02, 0.066) @ RZ(-12) @ RY(-66) @ RZ(40))
        p.instance('flat', me, T(-0.125, -0.07, 0.009) @ RZ(70))
    return p


# ============================================================================= 4. speed boots
class Boots(Prop):
    kind = 'boots'

    def set_boost(self, strength=1.0):
        """Heel thruster glow: 0 = off, 1 = idle, 4+ = sprinting."""
        set_emit(self.m_jet, 2.5 * strength)
        set_emit(self.m_stripe, 0.6 * strength)
        self.root['boost'] = strength
        return self


def _boot(mats_idx):
    """One right boot (outer side = +X, toe = -Y) on the ground, origin under the ankle."""
    RED, WHT, DRK, YLW, CRM, INS, MET, JET, SOLE = mats_idx
    mb = MB()
    nl, nt = 20, 44
    t = np.linspace(0, 1, nl)
    z = 0.042 + t * 0.175
    kt = [0, 0.12, 0.3, 0.45, 0.6, 0.8, 1]
    yf = smooth_keys(t, kt, [0.200, 0.208, 0.198, 0.150, 0.105, 0.088, 0.092])
    yb = smooth_keys(t, kt, [0.095, 0.103, 0.101, 0.092, 0.087, 0.092, 0.098])
    w = smooth_keys(t, kt, [0.106, 0.113, 0.111, 0.100, 0.090, 0.088, 0.094])
    th = np.linspace(0, TAU, nt, endpoint=False)
    c, s = np.cos(th), np.sin(th)
    y0 = 0.03

    def ring(i, k=1.0, dz=0.0, p=None):
        pw = 2.0 / (2.5 - 0.5 * t[i] if p is None else p)
        x = w[i] * k * np.sign(c) * np.abs(c) ** pw
        ext = np.where(s > 0, yb[i], yf[i]) * k
        y = y0 + ext * np.sign(s) * np.abs(s) ** pw
        return np.stack([x, y, np.full(nt, z[i] + dz)], 1)
    G = np.stack([ring(i) for i in range(nl)], 0)
    cm = np.full((nl - 1, nt), RED)
    tm = 0.5 * (t[:-1] + t[1:])[:, None]
    sm = np.sin(th + math.pi / nt)[None, :]
    cm[(tm < 0.40) & (sm < -0.55)] = WHT                 # toe cap
    cm[(tm < 0.55) & (sm > 0.62)] = DRK                  # heel counter
    mb.grid(G, cv=True, mat=cm)
    top = G[-1]
    ctr = top.mean(0)
    r2 = ctr + (top - ctr) * 0.80
    r3 = r2 - [0, 0, 0.035]
    mb.grid(np.stack([top, r2, r3], 0), cv=True, mat=INS)
    mb.ngon(r3, INS)
    tube(mb, top + (top - ctr) * 0.04 + [0, 0, 0.004], 0.021, 10, CRM, closed=True)        # padded cuff
    # sole: dark outsole, white midsole, yellow speed stripe
    base = ring(0)[:, :2]
    bc = base.mean(0)
    prism(mb, bc + (base - bc) * 1.055, 0.0, 0.018, 0.006, 2, SOLE)
    prism(mb, bc + (base - bc) * 1.085, 0.014, 0.056, 0.014, 3, WHT)
    so = bc + (base - bc) * 1.09
    tube(mb, np.column_stack([so, np.full(nt, 0.036)]), 0.0055, 6, YLW, closed=True)
    for yy in (-0.12, -0.07, 0.07):                                                          # tread lugs
        rbox(mb, 0.17, 0.028, 0.012, 0.008, 0.003, SOLE, xf=T(0, yy + y0, 0.006))
    # toe-cap seam
    cols = np.where(np.sin(th) < -0.55)[0]
    r_top = int(np.searchsorted(t, 0.40))
    path = np.vstack([G[0:r_top + 1, cols[0]], G[r_top, cols], G[r_top::-1, cols[-1]]])
    tube(mb, path + (path - [0, y0, 0]) * [0.02, 0.02, 0], 0.0035, 6, WHT, caps=True)
    # ankle strap + buckle
    i_s = int(np.searchsorted(t, 0.66))
    rs_ = ring(i_s)
    nrm = rs_ - [0, y0, z[i_s]]
    nrm /= np.linalg.norm(nrm, axis=1, keepdims=True)
    band(mb, rs_ - nrm * 0.002, nrm, (0, 0, 1), 0.034, 0.008, DRK, closed=True)
    rbox(mb, 0.036, 0.046, 0.012, 0.006, 0.003, MET, xf=frame((w[i_s] + 0.008, y0 - 0.02, z[i_s]), (0, 1, 0), (0, 0, 1), (1, 0, 0)))
    rbox(mb, 0.016, 0.026, 0.016, 0.004, 0.003, DRK, xf=frame((w[i_s] + 0.010, y0 - 0.02, z[i_s]), (0, 1, 0), (0, 0, 1), (1, 0, 0)))
    # ankle wing (two feather layers) + rivet, on the outer side
    wing = np.array([(0.0, -0.03), (0.045, -0.03), (0.082, -0.006), (0.058, 0.004), (0.112, 0.034), (0.080, 0.040),
                     (0.140, 0.086), (0.066, 0.074), (0.02, 0.055), (0.0, 0.03)])
    wf = frame((w[i_s] + 0.006, y0 + 0.0, z[i_s] - 0.03), (0, 1, 0), (0, 0, 1), (1, 0, 0)) @ RY(-48) @ RZ(14) @ S(1.45, 1.45, 1.0)
    prism(mb, fillet(wing, 0.008, 3), 0.0, 0.014, 0.005, 2, CRM, xf=wf)
    prism(mb, fillet(wing * 0.68 + [0.004, 0.0], 0.006, 3), 0.012, 0.022, 0.004, 2, WHT, xf=wf)
    lathe(mb, [(0, 0.03), (0.008, 0.029), (0.013, 0.025), (0.014, 0.018)], 12, MET, xf=wf @ T(0.012, 0.0, 0))
    # heel pull loop + thruster nozzle
    hb = y0 + yb[-1]
    tube(mb, bez((-0.022, hb, z[-1] - 0.01), (0, hb + 0.05, z[-1] + 0.045), (0.022, hb, z[-1] - 0.01), 12), 0.006, 6, YLW)
    noz = fillet([(0, 0.014), (0.017, 0.014), (0.022, 0.040), (0.028, 0.040), (0.034, 0.022), (0.026, 0.0), (0, 0.0)],
                 0.004, 2, closed=False)
    lathe(mb, noz, 20, lambda r, zz: JET if (r < 0.022 and zz > 0.01) else MET, xf=T(0, y0 + yb[4] - 0.012, 0.092) @ RX(-90))
    return mb


def build_boots(name='SpeedBoots', color='#17a398', spread=0.135):
    """Pair of stubby winged speed boots sized for the 0.95 figure (0.31 long, 0.24 tall); origin on
    the ground between them.  Parts 'boot_L' / 'boot_R' move independently."""
    p = Boots(name)
    p.m_jet = m_glow(name + '_jet', '#6ff3ff', 2.5)
    p.m_stripe = m_glow(name + '_stripe', '#ff9a2e', 0.6)
    mats = [m_rubber('boot_upper_' + color, color), m_rubber('boot_white', '#f6f0e2'), m_rubber('boot_dark', '#1f3a6e'),
            p.m_stripe, m_paint('boot_cream', '#fff6dc', 0.7), m_paint('boot_inside', '#22181a', 0.9),
            m_metal('boot_metal', '#d9c27a', 0.36), p.m_jet, m_rubber('boot_sole', '#2a2c33')]
    idx = list(range(9))
    mbr = _boot(idx)
    p.part('boot_R', mbr, mats, T(spread, 0, 0))
    mbl = _boot(idx)
    mbl.V = [V * [-1, 1, 1] for V in mbl.V]
    p.part('boot_L', mbl, mats, T(-spread, 0, 0))
    return p


# ============================================================================= 5. energy shield
class Shield(Prop):
    kind = 'shield'

    def set_power(self, power=1.0):
        """0 = projector frame only (dome hidden), 1 = normal, 2+ = flaring on impact."""
        on = power > 0.01
        for k in ('dome', 'lattice'):
            self.parts[k].hide_render = not on
            self.parts[k].hide_viewport = not on
        set_emit(self.m_pa, 0.3 * power)
        set_emit(self.m_pb, 0.8 * power)
        set_emit(self.m_lat, 1.0 * power)
        set_emit(self.m_lens, 0.3 + 3.0 * power)
        self.root['power'] = power
        return self

    def set_color(self, col):
        for m in (self.m_pa, self.m_pb, self.m_lens):
            set_col(m, col)
            set_emit(m, None, col)
        return self


def build_shield(name='Shield', color='#35c4ff', radius=0.34):
    """Hand-held energy shield: shallow hex-panel dome (0.68 across, 0.12 deep) inside a metal rim
    with six emitter nodes, three projector struts and a ribbed grip on a hub.  Origin at the grip;
    the dome faces the front."""
    p = Shield(name)
    p.m_pa = mat(name + '_panelA', color, rough=0.35, emit=color, es=0.3, alpha=0.5, unique=True)
    p.m_pb = mat(name + '_panelB', '#b4ecff', rough=0.35, emit=color, es=0.8, alpha=0.55, unique=True)
    p.m_lat = mat(name + '_lattice', '#2f8cff', rough=0.5, emit='#3a8cff', es=1.0, alpha=0.32, unique=True)
    p.m_lens = m_glow(name + '_lens', color, 3.3)
    gun = m_metal('shield_gun', '#4a5060', 0.42)
    brass = m_metal('shield_brass', '#d6a94a', 0.36)
    orange = m_paint('shield_orange', '#f08a1d', 0.55)
    grip = m_rubber('shield_grip', '#24262d')
    Rr, Rs = radius, radius * 1.32
    phim = math.asin(Rr / Rs)
    depth = Rs * (1 - math.cos(phim))
    cy = Rs - depth

    def dome(u, v, rad=Rs):
        u, v = np.asarray(u, dtype=float), np.asarray(v, dtype=float)
        rho = np.hypot(u, v)
        phi = rho / Rs
        k = np.where(rho > 1e-9, np.sin(phi) / np.maximum(rho, 1e-9), 1.0 / Rs)
        return np.stack([rad * k * u, cy - rad * np.cos(phi), rad * k * v], -1)
    rho_max = Rs * phim - 0.016
    a = radius * 0.172
    md = MB()
    ang = np.radians(np.arange(6) * 60.0)
    full = 1.5 * math.sqrt(3) * (0.9 * a) ** 2
    for i in range(-9, 10):
        for j in range(-9, 10):
            cx, cz = 1.5 * a * i, math.sqrt(3) * a * (j + 0.5 * (i % 2))
            if math.hypot(cx, cz) > rho_max + a:
                continue
            H = np.stack([cx + 0.9 * a * np.cos(ang), cz + 0.9 * a * np.sin(ang)], 1)
            rr = np.hypot(H[:, 0], H[:, 1])
            H = H * np.minimum(1.0, rho_max / np.maximum(rr, 1e-9))[:, None]
            ar = 0.5 * abs(float(np.sum(H[:, 0] * np.roll(H[:, 1], -1) - np.roll(H[:, 0], -1) * H[:, 1])))
            if ar < 0.22 * full:
                continue
            c = H.mean(0)
            In = c + (H - c) * 0.72
            V = np.vstack([dome(H[:, 0], H[:, 1], Rs), dome(In[:, 0], In[:, 1], Rs + 0.007),
                           dome(H[:, 0], H[:, 1], Rs - 0.008)])
            F = [(k, (k + 1) % 6, 6 + (k + 1) % 6, 6 + k) for k in range(6)]
            F += [(k, 12 + k, 12 + (k + 1) % 6, (k + 1) % 6) for k in range(6)]
            F += [tuple(range(6, 12)), tuple(range(17, 11, -1))]
            lite = ((i + 2 * j) % 5 == 0) or (i == 0 and j == 0)
            md.add(V, F, [0] * 12 + [1 if lite else 0, 0])
    M0 = T(0, -0.085, 0)
    p.part('dome', md, [p.m_pa, p.m_pb], M0, sharp=25.0)
    ml = MB()
    rr = np.linspace(0.02, rho_max + 0.012, 12)
    th = np.linspace(0, TAU, 48, endpoint=False)
    ml.grid(dome(rr[:, None] * np.cos(th)[None], rr[:, None] * np.sin(th)[None], Rs - 0.004), cv=True)
    p.part('lattice', ml, [p.m_lat], M0)
    # --- projector frame
    mb = MB()
    GUN, BRS, ORG, GRP, LNS = 0, 1, 2, 3, 4
    sec = fillet([(Rr - 0.020, -0.020), (Rr + 0.030, -0.020), (Rr + 0.030, 0.020), (Rr + 0.012, 0.030),
                  (Rr - 0.020, 0.022)], 0.009, 2)
    lathe(mb, sec, 72, GUN, closed=True, xf=FACE)
    lathe(mb, np.array([Rr + 0.031, 0.0]) + circle(0.008, 8), 72, ORG, closed=True, xf=FACE)
    for k in range(6):
        ad = 30 + 60 * k
        nf = RY(-(ad - 90)) @ T(0, 0, Rr + 0.014) @ FACE
        rbox(mb, 0.085, 0.07, 0.066, 0.016, 0.008, GUN, xf=nf)
        rbox(mb, 0.05, 0.02, 0.07, 0.006, 0.004, ORG, xf=nf @ T(0, 0.03, 0))
        lathe(mb, [(0.019, 0), (0.017, 0.007), (0.010, 0.012), (0, 0.013)], 14, LNS, xf=nf @ T(0, -0.004, 0.033))
    back = RX(-90)                                         # lathe axis -> +Y (towards the holder)
    hub = fillet([(0, -0.100), (0.050, -0.100), (0.064, -0.088), (0.064, -0.068), (0.040, -0.054), (0.040, -0.028),
                  (0.054, -0.018), (0.054, 0.002), (0.030, 0.012), (0, 0.012)], 0.005, 2, closed=False)
    lathe(mb, hub, 28, lambda r, z: ORG if (-0.056 < z < -0.026) else GUN, xf=back)
    lathe(mb, np.array([0.066, -0.078]) + circle(0.006, 8), 28, LNS, closed=True, xf=back)
    boss = fillet([(0, -depth - 0.026), (0.018, -depth - 0.026), (0.034, -depth - 0.014), (0.042, -depth - 0.002),
                   (0.042, -depth + 0.010), (0, -depth + 0.010)], 0.005, 2, closed=False)
    lathe(mb, boss, 28, lambda r, z: LNS if r < 0.014 else BRS, xf=back)
    gp = [(0, -0.088), (0.024, -0.088), (0.027, -0.078), (0.027, -0.066)]
    for k, zz in enumerate(np.linspace(-0.058, 0.058, 13)):
        gp.append((0.0185 if k % 2 == 0 else 0.0225, zz))
    gp += [(0.027, 0.066), (0.027, 0.078), (0.024, 0.088), (0, 0.088)]
    lathe(mb, fillet(gp, 0.003, 1, closed=False), 18, lambda r, z: BRS if abs(z) > 0.064 else GRP, xf=T(0, 0.085, 0))
    for sg in (-1, 1):
        tube(mb, bez((0, 0.085, sg * 0.078), (0, 0.05, sg * 0.085), (0, 0.004, sg * 0.036), 10), 0.011, 8, GUN)
    for ad in (90, 210, 330):
        aa = math.radians(ad)
        rho = np.linspace(0.05, Rr - 0.01, 14)
        yy = np.clip(cy - np.sqrt(Rs ** 2 - rho ** 2) + 0.034, -0.03, 0.02)
        yy = -0.03 + (yy + 0.03) * np.linspace(0.3, 1, 14)
        tube(mb, np.stack([rho * math.cos(aa), yy, rho * math.sin(aa)], 1), np.linspace(0.011, 0.007, 14), 8, GUN)
    p.part('frame', mb, [gun, brass, orange, grip, p.m_lens], M0)
    return p


# ============================================================================= 6. folding map
def _map_image():
    """Original printed map (island, dotted trail, X, compass) painted with numpy -> packed image."""
    img = bpy.data.images.get('PropMapPrint')
    if img is not None:
        return img
    w, h = 768, 520
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    u, v = xx / w, yy / h
    rs = np.random.RandomState(11)

    def hexc(c):
        c = c.lstrip('#')
        return np.array([int(c[i:i + 2], 16) / 255.0 for i in (0, 2, 4)])
    f = np.zeros((h, w))
    for cx, cy, sx, sy, a in ((0.30, 0.55, 0.17, 0.20, 1.0), (0.60, 0.46, 0.19, 0.17, 1.0), (0.47, 0.72, 0.10, 0.09, 0.7),
                              (0.80, 0.70, 0.07, 0.09, 0.8), (0.20, 0.24, 0.09, 0.07, 0.75), (0.78, 0.25, 0.06, 0.05, 0.7)):
        f += a * np.exp(-(((u - cx) / sx) ** 2 + ((v - cy) / sy) ** 2))
    f += 0.07 * np.sin(23 * u + 3 * np.sin(9 * v)) * np.sin(19 * v + 1.3) + 0.04 * np.sin(51 * u) * np.sin(47 * v)
    rgb = np.empty((h, w, 3))
    rgb[:] = hexc('#a8d8e8')
    rgb[(np.sin(60 * v + 6 * np.sin(14 * u)) > 0.93) & (f < 0.3)] = hexc('#8cc4dc')       # wave ticks
    rgb[f > 0.42] = hexc('#f2e2b4')
    rgb[f > 0.52] = hexc('#bfdc8e')
    rgb[f > 0.80] = hexc('#97c56d')
    rgb[f > 1.10] = hexc('#c9b78a')
    rgb[np.abs(f - 0.42) < 0.012] = hexc('#6b5a3a')
    px, py = xx, yy

    def disc(cx, cy, r):
        return (px - cx * w) ** 2 + (py - cy * h) ** 2 < (r * w) ** 2

    def seg(a, b, r):
        ax, ay, bx, by = a[0] * w, a[1] * h, b[0] * w, b[1] * h
        dx, dy = bx - ax, by - ay
        tt = np.clip(((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy), 0, 1)
        return (px - ax - tt * dx) ** 2 + (py - ay - tt * dy) ** 2 < (r * w) ** 2
    way = np.array([(0.20, 0.26), (0.27, 0.42), (0.36, 0.60), (0.48, 0.66), (0.57, 0.52), (0.66, 0.40), (0.80, 0.66)])
    tt = np.linspace(0, len(way) - 1, 46)
    pts = np.stack([np.interp(tt, np.arange(len(way)), way[:, k]) for k in (0, 1)], 1)
    red = hexc('#c8402e')
    for k in range(0, len(pts) - 1, 2):
        rgb[seg(pts[k], pts[k + 1], 0.0042)] = red
    ex, ey = way[-1]
    rgb[seg((ex - 0.025, ey - 0.037), (ex + 0.025, ey + 0.037), 0.007)] = red
    rgb[seg((ex - 0.025, ey + 0.037), (ex + 0.025, ey - 0.037), 0.007)] = red
    rgb[disc(way[0][0], way[0][1], 0.016) & ~disc(way[0][0], way[0][1], 0.009)] = hexc('#3a4a7a')
    for cx, cy in ((0.36, 0.60), (0.57, 0.52)):                                           # little camp markers
        rgb[disc(cx, cy + 0.035, 0.011)] = hexc('#3a4a7a')
    ink = hexc('#4a3c28')
    cx, cy = 0.88, 0.20                                                                   # compass rose
    rgb[disc(cx, cy, 0.050) & ~disc(cx, cy, 0.045)] = ink
    for dx, dy in ((0, 0.085), (0, -0.085), (0.058, 0), (-0.058, 0)):
        rgb[seg((cx, cy), (cx + dx, cy + dy), 0.0045)] = ink
    rgb[disc(cx, cy, 0.012)] = red
    m = 0.035                                                                            # border
    edge = (u < m) | (u > 1 - m) | (v < m * 1.45) | (v > 1 - m * 1.45)
    rgb[edge] = hexc('#f1e4c2')
    line = ((np.abs(u - m) < 0.003) | (np.abs(u - (1 - m)) < 0.003)) & (v > m * 1.45) & (v < 1 - m * 1.45)
    line |= ((np.abs(v - m * 1.45) < 0.0045) | (np.abs(v - (1 - m * 1.45)) < 0.0045)) & (u > m) & (u < 1 - m)
    rgb[line] = ink
    rgb *= (0.955 + 0.045 * rs.rand(h, w))[:, :, None]
    for k in (0.25, 0.5, 0.75):                                                           # worn fold lines
        rgb[np.abs(u - k) < 0.0022] *= 0.90
    rgb[np.abs(v - 0.5) < 0.003] *= 0.90
    img = bpy.data.images.new('PropMapPrint', w, h, alpha=False)
    img.pixels.foreach_set(np.dstack([rgb, np.ones((h, w))]).astype(np.float32).ravel())
    img.pack()
    return img


class FoldMap(Prop):
    kind = 'map'
    W, H, NC, SX, SZ = 0.56, 0.38, 4, 7, 7

    def _coords(self, t):
        t = float(np.clip(t, 0, 1))
        sm = lambda a, b, x: float(np.clip((x - a) / (b - a), 0, 1)) ** 2 * (3 - 2 * float(np.clip((x - a) / (b - a), 0, 1)))
        acc = sm(0.3, 1.0, t)
        al = math.radians(88 + (9 - 88) * acc)
        be = math.radians(178 * (1 - sm(0.0, 0.4, t)) + 5 * acc)
        pw = self.W / self.NC
        k, ul, z = self._k, self._ul, self._z
        sgn = np.where(k % 2 == 0, -1.0, 1.0)
        # start of each panel along the zig-zag
        sx = k * pw * math.cos(al)
        sy = np.where(k % 2 == 0, 0.0, -pw * math.sin(al))
        x = sx + ul * pw * math.cos(al)
        y = sy + sgn * ul * pw * math.sin(al)
        y = y + 0.006 * np.sin(math.pi * ul) * sgn * (0.4 + 0.6 * (1 - acc))          # paper bulge
        x = x - 0.5 * self.NC * pw * math.cos(al)
        y = y - y.mean()
        y0 = y.min() - 0.003
        top = z > 1e-6
        yr = y0 + (y - y0) * math.cos(be) - z * math.sin(be)
        zr = (y - y0) * math.sin(be) + z * math.cos(be)
        y = np.where(top, yr, y)
        z2 = np.where(top, zr, z)
        return np.stack([x, y, z2], 1)

    def set_open(self, t=1.0):
        """0 = folded packet (accordion + folded in half), 0.4 = accordion strip, 1 = open with creases."""
        me = self.parts['sheet'].data
        me.vertices.foreach_set('co', self._coords(t).astype(np.float32).ravel())
        me.update()
        self.root['open'] = t
        return self


def build_map(name='FoldMap', open=1.0):
    """Folding paper map 0.56 x 0.38 (4 x 2 panels), printed front, plain back; origin at its centre."""
    p = FoldMap(name)
    front = mat('map_print', '#f1e4c2', rough=0.85)
    nt = front.node_tree
    if 'Image Texture' not in nt.nodes:
        tex = nt.nodes.new('ShaderNodeTexImage')
        tex.image = _map_image()
        nt.links.new(tex.outputs['Color'], bsdf(front).inputs['Base Color'])
    backm = mat('map_back', '#e9dcb8', rough=0.9)
    pw = p.W / p.NC
    ks, uls, zs, uvs, F = [], [], [], [], []
    n = 0
    for k in range(p.NC):
        for hf in range(2):
            ul = np.linspace(0, 1, p.SX)
            zz = np.linspace(-p.H / 2, 0, p.SZ) if hf == 0 else np.linspace(0, p.H / 2, p.SZ)
            if hf == 1:
                zz = zz.copy()
                zz[0] = 1e-5
            U, Z = np.meshgrid(ul, zz, indexing='ij')
            ks.append(np.full(U.size, k))
            uls.append(U.ravel())
            zs.append(Z.ravel())
            uvs.append(np.stack([(k + U.ravel()) / p.NC, Z.ravel() / p.H + 0.5], 1))
            for i in range(p.SX - 1):
                for j in range(p.SZ - 1):
                    a = n + i * p.SZ + j
                    F.append((a, a + p.SZ, a + p.SZ + 1, a + 1))
            n += U.size
    p._k, p._ul, p._z = np.concatenate(ks), np.concatenate(uls), np.concatenate(zs)
    mb = MB()
    mb.add(p._coords(open), F, 0, uv=np.vstack(uvs))
    ob = p.part('sheet', mb, [front, backm], recalc=False, sharp=30.0)
    so = ob.modifiers.new('paper', 'SOLIDIFY')
    so.thickness = 0.0028
    so.offset = -1.0
    so.material_offset = 1
    so.material_offset_rim = 1
    p.root['open'] = open
    return p


# ============================================================================= 7. mode portal
MODE_COLORS = {'violet': ('#a04bff', '#e9c8ff'), 'cyan': ('#18b6e8', '#c8f6ff'), 'green': ('#2fbf5a', '#d3ffc8'),
               'orange': ('#ff8a1f', '#ffe3b0'), 'pink': ('#ff4f9a', '#ffd0e4'), 'red': ('#e8362e', '#ffc9b8')}


class Portal(Prop):
    kind = 'portal'

    def set_mode(self, mode='violet'):
        """Mode colour: a MODE_COLORS key or a (deep, light) pair of hex colours."""
        deep, light = MODE_COLORS[mode] if isinstance(mode, str) else mode
        for m, c in ((self.m_deep, deep), (self.m_light, light), (self.m_lamp, deep)):
            set_col(m, c)
            set_emit(m, None, c)
        self.root['mode'] = str(mode)
        return self

    def set_swirl(self, deg):
        """Turn the spiral membrane about the gate axis (same as parts['membrane'].rotation_euler.y)."""
        self.parts['membrane'].rotation_euler = (0.0, math.radians(deg), 0.0)
        return self

    def set_active(self, on=True, strength=1.0):
        """Off hides the membrane and dims every lamp; strength scales the glow when on."""
        k = strength if on else 0.0
        self.parts['membrane'].hide_render = not on
        self.parts['membrane'].hide_viewport = not on
        set_emit(self.m_deep, 1.2 * k)
        set_emit(self.m_light, 1.1 * k)
        set_emit(self.m_core, 1.8 * k)
        set_emit(self.m_lamp, 0.15 + 3.5 * k)
        self.root['active'] = bool(on)
        return self


def build_portal(name='ModePortal', mode='violet'):
    """Standing ring gate, 2.45 tall, 2.9 wide base: stepped plinth with ramps, oval ring frame with
    clamps, keystone and crest gem, spiral glowing membrane, and a control pylon wired to the base.
    Origin on the ground under the ring centre; walk through along the front/back axis."""
    p = Portal(name)
    deep, light = MODE_COLORS[mode] if isinstance(mode, str) else mode
    p.m_deep = mat(name + '_deep', deep, rough=0.5, emit=deep, es=1.2, alpha=0.93, unique=True)
    p.m_light = mat(name + '_light', light, rough=0.5, emit=light, es=1.1, alpha=0.93, unique=True)
    p.m_core = mat(name + '_core', '#ffffff', rough=0.5, emit='#ffffff', es=1.8, unique=True)
    p.m_lamp = m_glow(name + '_lamp', deep, 3.6)
    white = m_paint('portal_white', OFFW, 0.55)
    blue = m_paint('portal_blue', BLUE, 0.55)
    slate = m_paint('portal_slate', SLATE, 0.75)
    dark = m_paint('portal_dark', '#252a38', 0.7)
    yel = m_paint('portal_yellow', '#ffc93c', 0.55)
    met = m_metal('portal_metal', '#9aa3b5', 0.4)
    WHT, BLU, SLT, DRK, YL, MET, LMP = range(7)
    mats = [white, blue, slate, dark, yel, met, p.m_lamp]
    Ri, Ro, EZ, zc = 0.85, 1.08, 1.08, 1.26
    Rm = 0.5 * (Ri + Ro)
    mb = MB()
    # base: two slabs, threshold, ramps, kerb strips
    rbox(mb, 2.9, 1.1, 0.12, 0.12, 0.03, SLT, xf=T(0, 0, 0.06))
    rbox(mb, 2.5, 0.8, 0.10, 0.10, 0.025, DRK, xf=T(0, 0, 0.17))
    zi = zc - Ri * EZ
    rbox(mb, 1.30, 0.56, zi - 0.19, 0.05, 0.02, SLT, mat_cap=WHT, xf=T(0, 0, 0.5 * (zi + 0.21)))
    for sg in (-1, 1):
        ramp = np.array([(sg * 1.02, 0.0), (sg * 0.26, 0.0), (sg * 0.26, zi - 0.004), (sg * 0.34, zi - 0.004)])
        prism(mb, ramp, -0.56, 0.56, 0.012, 1, SLT, xf=frame((0, 0, 0), (0, 1, 0), (0, 0, 1), (1, 0, 0)))
        for sx in (-0.60, 0.60):
            tube(mb, [(sx, sg * 1.02, 0.02), (sx, sg * 0.34, zi + 0.016), (sx, sg * 0.20, zi + 0.016)], 0.022, 8, YL)
        for k in range(4):                                                    # grip bars on the ramp
            yy = sg * (0.92 - 0.16 * k)
            zz = (1.02 - abs(yy)) / 0.68 * zi
            rbox(mb, 1.0, 0.03, 0.012, 0.008, 0.004, YL, xf=T(0, yy, zz + 0.002) @ RX(-sg * math.degrees(math.atan2(zi, 0.68))))
    # ring frame (lathe of a grooved section), light strip in the groove
    ringf = T(0, 0, zc) @ S(1, 1, EZ) @ FACE
    sec = fillet([(Ri, -0.11), (Ri + 0.03, -0.16), (Ro - 0.03, -0.16), (Ro, -0.12), (Ro, 0.12), (Ro - 0.03, 0.16),
                  (Ri + 0.03, 0.16), (Ri, 0.11), (Ri, 0.035), (Ri + 0.025, 0.035), (Ri + 0.025, -0.035), (Ri, -0.035)],
                 0.012, 2)
    lathe(mb, sec, 96, WHT, closed=True, xf=ringf)
    lathe(mb, np.array([Ri + 0.018, 0.0]) + circle(0.02, 8), 96, LMP, closed=True, xf=ringf)
    for zz in (-0.165, 0.165):                                                # trim hoops on both faces
        lathe(mb, np.array([Rm, zz]) + circle(0.012, 6), 96, YL, closed=True, xf=ringf)

    def ring_frame(deg, r=Rm):
        a = math.radians(deg)
        return frame((r * math.cos(a), 0, zc + EZ * r * math.sin(a)), (math.sin(a), 0, -math.cos(a)),
                     (math.cos(a), 0, math.sin(a)), (0, -1, 0))
    for deg in (50, 130, 10, 170, -35, 215):                                  # clamps
        cf = ring_frame(deg)
        rbox(mb, 0.20, 0.30, 0.40, 0.04, 0.02, BLU, xf=cf)
        rbox(mb, 0.07, 0.34, 0.30, 0.02, 0.01, DRK, xf=cf)
        for fz in (0.2, -0.2):
            lathe(mb, [(0.035, 0), (0.032, 0.012), (0.018, 0.02), (0, 0.021)], 14, LMP, xf=cf @ T(0, 0.03, fz) @ RX(0 if fz > 0 else 180))
            for bx in (-0.07, 0.07):
                lathe(mb, [(0.016, 0), (0.016, 0.008), (0.010, 0.012), (0, 0.012)], 6, MET, xf=cf @ T(bx, -0.08, fz) @ RX(0 if fz > 0 else 180))
    kf = ring_frame(90, Rm + 0.03)                                            # keystone + crest
    rbox(mb, 0.46, 0.34, 0.46, 0.06, 0.03, BLU, xf=kf)
    rbox(mb, 0.30, 0.10, 0.50, 0.03, 0.015, YL, xf=kf @ T(0, 0.05, 0))
    gem = [(0, -0.08), (0.075, 0.0), (0.045, 0.07), (0, 0.10)]
    lathe(mb, gem, 6, LMP, xf=T(0, 0, zc + EZ * (Rm + 0.03) + 0.27))
    lathe(mb, fillet([(0, 0), (0.07, 0), (0.07, 0.03), (0.03, 0.06), (0.02, 0.10)], 0.01, 2, closed=False), 12, MET,
          xf=T(0, 0, zc + EZ * (Rm + 0.03) + 0.16))
    for sg in (-1, 1):
        horn = np.array([(0.10, 0.0), (0.30, 0.0), (0.42, 0.20), (0.30, 0.13), (0.14, 0.11)]) * [sg, 1]
        prism(mb, fillet(horn, 0.02, 2), -0.05, 0.05, 0.015, 2, WHT, xf=T(0, 0, zc + EZ * (Rm + 0.03) + 0.15) @ FACE)
        gus = np.array([(1.00, 0.22), (1.42, 0.22), (1.42, 0.32), (1.16, 0.86), (1.05, 0.86)]) * [sg, 1]
        prism(mb, fillet(gus, 0.03, 2), -0.11, 0.11, 0.02, 2, BLU, xf=FACE)        # buttress fins
        prism(mb, fillet(offset(ccw(gus), 0.07), 0.02, 2), -0.12, 0.12, 0.01, 1, DRK, xf=FACE)
    # control pylon + cable
    px, py = 1.78, -0.62
    lathe(mb, fillet([(0, 0), (0.17, 0), (0.18, 0.03), (0.18, 0.06), (0.10, 0.10), (0, 0.10)], 0.012, 2, closed=False), 24,
          SLT, xf=T(px, py, 0))
    rbox(mb, 0.13, 0.13, 0.60, 0.03, 0.012, WHT, xf=T(px, py, 0.39))
    rbox(mb, 0.17, 0.17, 0.05, 0.04, 0.012, BLU, xf=T(px, py, 0.50))
    rbox(mb, 0.17, 0.17, 0.05, 0.04, 0.012, YL, xf=T(px, py, 0.16))
    cf = T(px, py - 0.02, 0.75) @ RX(38)
    rbox(mb, 0.40, 0.27, 0.10, 0.05, 0.02, BLU, xf=cf)
    rbox(mb, 0.19, 0.11, 0.012, 0.015, 0.004, LMP, xf=cf @ T(-0.075, 0.05, 0.052))
    rbox(mb, 0.215, 0.135, 0.008, 0.02, 0.003, DRK, xf=cf @ T(-0.075, 0.05, 0.05))
    extra = [m_glow('pylon_btn_r', '#ff5a4a', 0.6, unique=False), m_glow('pylon_btn_y', '#ffd23c', 0.6, unique=False),
             m_glow('pylon_btn_g', '#4fe07a', 0.6, unique=False)]
    for k in range(3):
        lathe(mb, [(0.021, 0), (0.021, 0.012), (0.015, 0.018), (0, 0.019)], 14, 7 + k, xf=cf @ T(-0.14 + 0.065 * k, -0.07, 0.05))
    lathe(mb, [(0.034, 0), (0.030, 0.008), (0, 0.010)], 16, DRK, xf=cf @ T(0.115, 0.02, 0.05))
    tube(mb, [(0.115, 0.02, 0.05), (0.118, 0.035, 0.10), (0.125, 0.06, 0.135)], 0.008, 8, MET, xf=cf)
    lathe(mb, fillet([(0, -0.02), (0.02, -0.02), (0.024, 0.0), (0.02, 0.022), (0, 0.022)], 0.008, 2, closed=False), 12, 7,
          xf=cf @ T(0.125, 0.06, 0.14) @ RX(-30))
    cab = np.array([(px - 0.16, py + 0.02, 0.03), (px - 0.36, py + 0.16, 0.028), (px - 0.30, py + 0.34, 0.028),
                    (px - 0.42, py + 0.46, 0.03), (1.40, -0.18, 0.05), (1.40, -0.10, 0.075)])
    tt = np.linspace(0, len(cab) - 1, 40)
    cs = np.stack([smooth_keys(tt, np.arange(len(cab)), cab[:, k], 3) for k in range(3)], 1)
    tube(mb, cs, 0.02, 8, DRK)
    p.part('gate', mb, mats + extra)
    # membrane: spiral-sheared disc, funnel towards the back
    mm = MB()
    nr, ns = 30, 96
    rr = Ri * 1.012 * np.linspace(0.03, 1.0, nr) ** 0.85
    th = np.linspace(0, TAU, ns, endpoint=False)
    TH = th[None, :] + 2.4 * np.clip(1 - rr[:, None] / Ri, 0, 1) ** 1.4
    yy = 0.20 * np.exp(-(rr[:, None] / 0.34) ** 2) + 0.012 * np.sin(5 * TAU * rr[:, None] / Ri) * np.ones_like(TH)
    Gm = np.stack([rr[:, None] * np.cos(TH), yy, rr[:, None] * np.sin(TH)], -1)
    cm = np.tile(((np.arange(ns) * 6 // ns) % 2)[None, :], (nr - 1, 1))
    cm[:4, :] = 2
    mm.grid(Gm, cv=True, mat=cm)
    mm.fan(Gm[0], (0, float(yy[0, 0]) + 0.01, 0), 2)
    oval = p._link('membrane_oval', bpy.data.objects.new(name + '_membrane_oval', None), T(0, 0, zc) @ S(1, 1, EZ))
    oval.empty_display_size = 0.05
    p.part('membrane', mm, [p.m_deep, p.m_light, p.m_core], parent=oval, sharp=None)
    p.root['mode'] = str(mode)
    return p


# ============================================================================= 8. day-of-the-week sign
DAYS = ['MON', 'TUE', 'WED', 'THU', 'FRI', 'SAT', 'SUN']


class DaySign(Prop):
    kind = 'day_sign'

    def set_day(self, day):
        """Light one flip panel: index 0..6 (Mon = 0) or any name starting 'mon', 'tue', ..."""
        i = int(day) % 7 if not isinstance(day, str) else [d.lower() for d in DAYS].index(day.strip().lower()[:3])
        for k in range(7):
            pan, txt = self.parts['panel%d' % k], self.parts['label%d' % k]
            lit = k == i
            pan.material_slots[0].material = self.m_lit if lit else (self.m_wkend if k >= 5 else self.m_card)
            pan.material_slots[3].material = self.m_lamp_on if lit else self.m_lamp_off
            txt.material_slots[0].material = self.m_ink if lit else self.m_chalk
            pan.matrix_local = Matrix((self._base[k] @ T(0, -0.014 if lit else 0.0, 0)).tolist())
        self.root['day'] = DAYS[i]
        return self


def build_day_sign(name='DaySign', day='mon'):
    """Plaza sign on a post, 2.15 tall, 1.56 wide: cast base, post with collar and brackets, housing
    with an arched roof and sun finial, 'TODAY' header and seven flip panels (MON..SUN), the current
    one lit and popped forward with its lamp on.  Origin on the ground at the post."""
    p = DaySign(name)
    iron = m_paint('sign_iron', '#27585c', 0.6)
    house = m_paint('sign_house', '#2f8088', 0.55)
    recess = m_paint('sign_recess', '#182028', 0.7)
    roof = m_paint('sign_roof', '#e0603a', 0.6)
    cream = m_paint('sign_cream', '#f4ead2', 0.6)
    sun = m_paint('sign_sun', '#ffcc3c', 0.5)
    met = m_metal('sign_metal', '#b8b08a', 0.4)
    p.m_card = m_paint('sign_card', '#39445a', 0.6)
    p.m_wkend = m_paint('sign_card_weekend', '#5a3f52', 0.6)
    p.m_lit = mat(name + '_lit', '#ffd86a', rough=0.5, emit='#ffcf5a', es=1.8, unique=True)
    p.m_ink = m_paint('sign_ink', '#2a2218', 0.6)
    p.m_chalk = m_paint('sign_chalk', '#c9d1e0', 0.6)
    p.m_lamp_on = mat(name + '_lamp_on', '#7dff9c', rough=0.5, emit='#5dff8a', es=5.0, unique=True)
    p.m_lamp_off = m_paint('sign_lamp_off', '#2c3a34', 0.5)
    IRN, HSE, REC, ROF, CRM, SUN, MET = range(7)
    mb = MB()
    post = fillet([(0, 0), (0.25, 0), (0.27, 0.025), (0.27, 0.06), (0.17, 0.11), (0.085, 0.14), (0.085, 0.22),
                   (0.055, 0.25), (0.05, 1.16), (0.075, 1.19), (0.075, 1.27), (0, 1.27)], 0.012, 2, closed=False)
    lathe(mb, post, 28, IRN)
    for zz, r in ((0.70, 0.052), (0.31, 0.058)):
        lathe(mb, np.array([r, zz]) + circle(0.018, 8), 28, CRM, closed=True)
    for k in range(8):                                                      # base bolts
        a = TAU * k / 8
        lathe(mb, [(0.018, 0), (0.018, 0.012), (0.010, 0.018), (0, 0.018)], 6, MET, xf=T(0.215 * math.cos(a), 0.215 * math.sin(a), 0.055))
    zc = 1.52
    prism(mb, rect(1.56, 0.48, 0.06), -0.085, 0.085, 0.02, 2, HSE, xf=T(0, 0, zc) @ FACE)
    prism(mb, rect(1.46, 0.31, 0.03), 0.080, 0.090, 0.004, 1, REC, xf=T(0, 0, zc - 0.045) @ FACE)
    prism(mb, rect(1.46, 0.31, 0.03), -0.090, -0.080, 0.004, 1, REC, xf=T(0, 0, zc - 0.045) @ FACE)
    xs = np.linspace(0.86, -0.86, 17)
    arch = np.vstack([[(-0.86, 1.745), (0.86, 1.745)], np.stack([xs, 1.785 + 0.12 * np.cos(math.pi * xs / 1.72) ** 1.3], 1)])
    prism(mb, fillet(arch, 0.012, 1), -0.14, 0.14, 0.012, 2, ROF, xf=FACE)
    for x in (-0.6, -0.3, 0.0, 0.3, 0.6):                                    # roof battens
        za = 1.785 + 0.12 * math.cos(math.pi * x / 1.72) ** 1.3
        rbox(mb, 0.03, 0.30, 0.02, 0.008, 0.005, CRM, xf=T(x, 0, za + 0.004))
    tube(mb, [(0, 0, 1.89), (0, 0, 1.97)], 0.014, 8, MET)
    prism(mb, fillet(star(12, 0.125, 0.085), 0.006, 1), -0.014, 0.014, 0.006, 2, SUN, xf=T(0, 0, 2.03) @ FACE)
    lathe(mb, fillet([(0, -0.03), (0.06, -0.022), (0.072, 0), (0.06, 0.022), (0, 0.03)], 0.01, 2, closed=False), 20, ROF,
          xf=T(0, 0, 2.03) @ FACE)
    for sg in (-1, 1):                                                       # scroll brackets
        tube(mb, bez((sg * 0.05, 0, 0.98), (sg * 0.12, 0, 1.30), (sg * 0.56, 0, 1.275), 14), 0.017, 8, IRN)
        tube(mb, bez((sg * 0.30, 0, 1.275), (sg * 0.20, 0, 1.13), (sg * 0.085, 0, 1.17), 8), 0.011, 6, IRN)
        lathe(mb, [(0.03, 0), (0.03, 0.02), (0.018, 0.035), (0, 0.035)], 12, MET, xf=T(sg * 0.80, 0, zc) @ RY(sg * 90))
    p.part('sign', mb, [iron, house, recess, roof, cream, sun, met])
    p.text('header', 'TODAY', 0.066, 0.004, cream, T(0, -0.088, zc + 0.172) @ FACE, bold=0.0015)
    p.text('header_b', 'TODAY', 0.066, 0.004, cream, T(0, 0.088, zc + 0.172) @ RZ(180) @ FACE, bold=0.0015)
    for k in range(7):
        x = (k - 3) * 0.203
        pm = MB()
        prism(pm, rect(0.185, 0.25, 0.02), -0.012, 0.012, 0.006, 2, 0, xf=FACE)
        rbox(pm, 0.185, 0.006, 0.027, 0.0, 0.0, 1, xf=T(0, 0, 0))
        for sg in (-1, 1):
            lathe(pm, [(0.009, -0.012), (0.009, 0.012)], 8, 2, xf=T(sg * 0.094, 0, 0) @ RY(90))
        lathe(pm, [(0.016, 0), (0.014, 0.008), (0.006, 0.013), (0, 0.0135)], 12, 3, xf=T(0, -0.008, -0.150) @ FACE)
        pan = p.part('panel%d' % k, pm, [p.m_card, recess, met, p.m_lamp_off], T(x, -0.094, zc - 0.035))
        p.text('label%d' % k, DAYS[k], 0.074, 0.003, p.m_chalk, T(0, -0.0125, 0.0) @ FACE, parent=pan, bold=0.0012)
    p._base = [T((k - 3) * 0.203, -0.094, zc - 0.035) for k in range(7)]
    p.set_day(day)
    return p


# ============================================================================= 9. backwards cap with a star
def build_cap(name='StarCap', radius=0.165, colors=('#3f63c8', '#f3f1ea'), star_color='#ffd23c'):
    """Six-panel ball cap worn backwards: brim to the back, adjuster arch and snap strap to the front,
    puffy star patch on the (now rear-facing) front panels.  Origin = centre of the rim plane; sit
    it on a head and tilt the root."""
    p = Prop(name)
    p.root['prop_kind'] = 'cap'
    ca = m_cloth('cap_a_' + colors[0], colors[0])
    cb = m_cloth('cap_b_' + colors[1], colors[1])
    liner = m_paint('cap_liner', '#191b26', 0.9)
    thread = m_paint('cap_thread', '#9fb2ea', 0.8)
    starm = m_cloth('cap_star', star_color)
    starb = m_cloth('cap_star_border', '#f08a1d')
    snap = m_paint('cap_snap', '#f3f1ea', 0.5)
    A, B, LIN, THR, STA, STB, SNP = range(7)
    R, Hc = radius, radius * 0.86
    k_ = R / 0.165
    mb = MB()

    def surf(th, s, k=1.0, lift=0.0):
        """Crown surface: th = azimuth, s = 0 (rim) .. 1 (top button)."""
        th, s = np.broadcast_arrays(np.asarray(th, dtype=float), np.asarray(s, dtype=float))
        r = R * (1 - np.clip(s, 0, 1) ** 2.5) ** (1 / 2.5)
        d = (th - math.radians(30)) % math.radians(60)
        d = np.minimum(d, math.radians(60) - d)
        r = r * (1 - 0.022 * np.exp(-(d / 0.07) ** 2) * (1 - s ** 3)) * k + lift
        return np.stack([r * np.cos(th), r * np.sin(th) + 0.012 * R / 0.165 * s, Hc * s * k], -1)
    ns, nv = 96, 16
    th = np.linspace(0, TAU, ns, endpoint=False)
    sv = np.sin(np.linspace(0, 1, nv) * math.pi / 2) * 0.985
    G = surf(th[None, :], sv[:, None])
    thc = th + math.pi / ns
    pan = ((np.floor((np.degrees(thc) - 30) / 60) % 2) == 0)
    cm = np.where(pan, A, B)[None, :].repeat(nv - 1, 0)
    dth = np.degrees(np.abs(((thc - 1.5 * math.pi + math.pi) % TAU) - math.pi))
    zc_ = 0.5 * (sv[:-1] + sv[1:]) * Hc
    arch_h = 0.072 * k_
    keep = ~((dth[None, :] < 24) & (zc_[:, None] < arch_h * np.sqrt(np.clip(1 - (dth[None, :] / 24) ** 2, 0, 1))))
    mb.grid(G, cv=True, mat=cm, keep=keep)
    mb.fan(G[-1], surf(0.0, 1.0) * [0, 1, 1], A)
    Gl = surf(th[None, ::2], sv[:, None], 0.962)
    mb.grid(Gl, cv=True, mat=LIN)
    mb.fan(Gl[-1], surf(0.0, 1.0, 0.962) * [0, 1, 1], LIN)
    # arch binding, sweatband, seams, button, eyelets
    da = np.radians(np.linspace(-25.5, 25.5, 25))
    za = arch_h * 1.04 * np.sqrt(np.clip(1 - (np.degrees(da) / 25.5) ** 2, 0, 1))
    tube(mb, surf(1.5 * math.pi + da, za / Hc, lift=0.002), 0.0058 * k_, 8, A)
    rim = surf(th, 0.0)
    nr = rim / np.linalg.norm(rim, axis=1, keepdims=True)
    front = np.degrees(np.abs(((th - 1.5 * math.pi + math.pi) % TAU) - math.pi)) < 25
    idx = np.where(~front)[0]
    idx = np.roll(idx, -int(np.argmax(np.diff(np.concatenate([idx, [idx[0] + ns]])) > 1)) - 1)
    band(mb, rim[idx] + [0, 0, 0.007 * k_], nr[idx], (0, 0, 1), 0.016 * k_, 0.004 * k_, A)
    for kk in range(6):
        a = math.radians(30 + 60 * kk)
        s0 = 0.56 if kk == 4 else 0.02
        tube(mb, surf(a, np.linspace(s0, 0.985, 16), lift=0.0005), 0.0026 * k_, 6, THR)
        ae = math.radians(60 * kk)
        pe = surf(ae, 0.66)
        ne = pe - [0, 0, 0.03 * k_]
        ne /= np.linalg.norm(ne)
        tx = np.array([-math.sin(ae), math.cos(ae), 0])
        lathe(mb, np.array([0.0065, 0.0]) * k_ + circle(0.0024 * k_, 6), 10, THR, closed=True, xf=frame(pe, tx, np.cross(ne, tx), ne))
    lathe(mb, [(0, -0.004), (0.015, -0.004), (0.019, 0.001), (0.015, 0.008), (0, 0.011)], 14, B, xf=T(0, 0.012 * k_, Hc * 0.985) @ S(k_))
    # snap strap across the arch
    ds = np.radians(np.linspace(-30, 30, 21))
    ps = surf(1.5 * math.pi + ds, 0.0) + [0, 0, 0.017 * k_]
    nn = ps * [1, 1, 0]
    nn /= np.linalg.norm(nn, axis=1, keepdims=True)
    band(mb, ps, nn, (0, 0, 1), 0.021 * k_, 0.004 * k_, A)
    band(mb, ps[8:19] + nn[8:19] * 0.004 * k_, nn[8:19], (0, 0, 1), 0.021 * k_, 0.004 * k_, B)
    for i in (9, 12, 15):
        fr = frame(ps[i] + nn[i] * 0.008 * k_, np.cross((0, 0, 1), nn[i]), (0, 0, 1), nn[i])
        lathe(mb, [(0.0045, 0), (0.004, 0.0015), (0, 0.002)], 8, SNP, xf=fr @ S(k_))
    # star patch wrapped onto the rear panels
    th0, s0 = 0.5 * math.pi, 0.40

    def wrap(V):
        q = surf(th0 - V[:, 0] / (R * 0.93), s0 + V[:, 1] / (Hc * 1.25))
        n = q - [0, 0.0, 0.035 * k_]
        n /= np.linalg.norm(n, axis=1, keepdims=True)
        return q + n * V[:, 2:3]
    so = fillet(star(5, 0.046 * k_, 0.021 * k_), 0.004 * k_, 2)
    dense = lambda O: np.vstack([np.linspace(O[i], O[(i + 1) % len(O)], 4, endpoint=False) for i in range(len(O))])
    prism(mb, dense(fillet(star(5, 0.056 * k_, 0.027 * k_), 0.005 * k_, 2)), -0.001, 0.0035 * k_, 0.0015 * k_, 1, STB, xf=wrap)
    prism(mb, dense(so), 0.002, 0.0085 * k_, 0.003 * k_, 2, STA, xf=wrap)
    p.part('crown', mb, [ca, cb, liner, thread, starm, starb, snap], sharp=45.0)
    # brim (towards the back) with stitch rows and a bound edge
    bb = MB()
    nb, ntb = 41, 9
    sb = np.linspace(-1, 1, nb)
    tb = np.linspace(0, 1, ntb)
    thb = math.radians(90) + math.radians(64) * sb
    inner = np.stack([R * 0.975 * np.cos(thb), R * 0.975 * np.sin(thb)], 1)
    dirs = 0.42 * np.stack([np.cos(thb), np.sin(thb)], 1) + 0.58 * np.array([0.0, 1.0])
    dirs /= np.linalg.norm(dirs, axis=1, keepdims=True)
    L = 0.135 * k_ * (1 - np.abs(sb) ** 3.2) ** 0.62

    def brim(si, t):
        xy = inner[si] + dirs[si] * (L[si] * t)[..., None] if np.ndim(t) else inner[si] + dirs[si] * L[si, None] * t
        z = 0.006 * k_ - 0.020 * k_ * t ** 1.6 - 0.030 * k_ * sb[si] ** 2 * t - 0.012 * k_ * sb[si] ** 2
        return np.column_stack([xy, z])
    allS = np.arange(nb)
    Gb = np.stack([brim(allS, t) for t in tb], 1)
    bb.grid(Gb, mat=0)
    brim_ob = p.part('brim', bb, [ca, thread], sharp=None)
    so_ = brim_ob.modifiers.new('thick', 'SOLIDIFY')
    so_.thickness = 0.009 * k_
    so_.offset = 0.0
    eb = MB()
    tube(eb, brim(allS, 1.0), 0.0052 * k_, 8, 0)
    core = allS[3:-3]
    for t in (0.34, 0.58, 0.82):
        tube(eb, brim(core, t) + [0, 0, 0.0052 * k_], 0.0017 * k_, 5, 1)
    p.part('brim_trim', eb, [ca, thread])
    return p


BUILDERS = {'bolt': build_bolt, 'counter': build_counter, 'coin': build_coin, 'coin_stack': build_coin_stack,
            'boots': build_boots, 'shield': build_shield, 'map': build_map, 'portal': build_portal,
            'day_sign': build_day_sign, 'cap': build_cap, 'scale_dummy': build_scale_dummy}


def build(kind, name=None, **kw):
    """Build any prop by kind name (see BUILDERS)."""
    return BUILDERS[kind](name or kind, **kw) if name else BUILDERS[kind](**kw)
