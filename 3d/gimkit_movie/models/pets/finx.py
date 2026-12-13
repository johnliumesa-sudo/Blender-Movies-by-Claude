"""finx.py -- Finx, the fox-like companion (reference: refs/zip/pets/finx.jpg).

Model units are final film units: skull top 0.54, ear tips 0.66, nose-to-rump 0.58."""
import math
import numpy as np
from petkit import Sculpt, JawWarp, unit, smoothstep, srgb, euler_mat
import petbase

ORANGE = srgb('#E2A04C'); ORANGE_D = srgb('#D38F3C'); WHITE = srgb('#F2EFE9'); CREAM = srgb('#F3E3D0')
BROWN = srgb('#4C3B31'); NOSE = srgb('#3A2B26'); MOUTH = srgb('#5E262C'); TONGUE = srgb('#D8707A')
TOOTH = srgb('#F4EEDC'); OLIVE = srgb('#7E7C55'); OLIVE_D = srgb('#6C6A47'); SLATE = srgb('#4E5D77')
BRASS = srgb('#B9A066'); SOCKET = srgb('#1B1512'); CLAW = srgb('#3B302B')

# ---- landmarks (left side, +Y) -----------------------------------------------------------
SH = (0.108, 0.052, 0.305); EL = (0.084, 0.055, 0.228); WR = (0.098, 0.055, 0.078); FTOE = (0.166, 0.055, 0.012)
HP = (-0.128, 0.052, 0.318); KN = (-0.070, 0.058, 0.224); HK = (-0.172, 0.055, 0.122); FT = (-0.152, 0.055, 0.040)
BTOE = (-0.092, 0.055, 0.012)
TAIL = [(-0.183, 0, 0.345), (-0.240, 0, 0.326), (-0.310, 0, 0.306), (-0.385, 0, 0.312), (-0.445, 0, 0.350), (-0.482, 0, 0.400)]
TAIL_R = [0.030, 0.050, 0.068, 0.070, 0.052, 0.016]
TOES = (-0.0225, -0.0076, 0.0076, 0.0225)
# ---- the head is designed at 1:1 around HPIV and then scaled / placed (hd)
HPIV = np.array((0.196, 0.0, 0.440)); HSC = 1.28; HOFF = np.array((-0.050, 0.0, -0.016))
EAR_A = (0.203, 0.052, 0.520); EAR_B = (0.186, 0.096, 0.622)
EAR_F = unit((0.80, 0.52, -0.12))             # the way the ear opening faces
HINGE = (0.262, 0.439)
EYE = dict(at=(0.287, 0.040, 0.479), n=(0.80, 0.56, 0.14), R=0.0175 * HSC, lens=(0.0175 * HSC, 0.0098 * HSC, 16.0), depth=0.95,
           iris=72, pupil=34, iris_col=srgb('#1E130C'), sclera_col=srgb('#D9D2C6'), lid_col=ORANGE_D,
           lid_up=36, lid_lo=34, close_to=4, glints=[(16, -14, 0.11)], upper_neutral=0.10)


def hd(p):
    """Head design space -> model space."""
    return HPIV + HSC * (np.asarray(p, float) - HPIV) + HOFF


def unhd(P):
    return (np.asarray(P, float) - HOFF - HPIV) / HSC + HPIV


def sculpt():
    sc = Sculpt()
    # --- torso: ribcage, loin with tuck-up, pelvis, withers, fore-chest
    sc.ell((0.060, 0, 0.300), (0.106, 0.070, 0.092), k=0.03)
    sc.ell((-0.060, 0, 0.316), (0.096, 0.056, 0.070), k=0.035)
    sc.ell((-0.135, 0, 0.322), (0.070, 0.060, 0.070), k=0.03)
    sc.ell((0.086, 0, 0.364), (0.052, 0.038, 0.028), k=0.03)
    sc.ell((0.150, 0, 0.296), (0.036, 0.052, 0.066), k=0.03)
    sc.cone((0.108, 0, 0.340), hd(HPIV), 0.070, 0.060, k=0.03)
    sc.ell((0.148, 0, 0.360), (0.032, 0.052, 0.050), rot=(0, -30, 0), k=0.025)      # throat ruff
    # --- shoulder blade + upper arm, thigh
    sc.ell((0.102, 0.052, 0.305), (0.044, 0.028, 0.074), rot=(0, -14, 0), k=0.022, group='legF')
    sc.ell((-0.114, 0.052, 0.278), (0.060, 0.034, 0.090), rot=(0, -28, 0), k=0.022, group='legB')
    # --- fore leg
    sc.cone(SH, EL, 0.040, 0.031, k=0.02, group='legF')
    sc.ell((0.071, 0.055, 0.232), (0.017, 0.015, 0.020), k=0.012, group='legF')      # elbow point
    sc.cone(EL, WR, 0.029, 0.021, k=0.012, group='legF')
    sc.cone(WR, (0.107, 0.055, 0.038), 0.0215, 0.023, k=0.008, group='pawF')
    sc.ell((0.124, 0.055, 0.023), (0.036, 0.030, 0.023), k=0.01, group='pawF')
    for i, dy in enumerate(TOES):
        fx = 0.004 if i in (1, 2) else 0.0
        sc.ell((0.150 + fx, 0.055 + dy, 0.0165), (0.017, 0.0092, 0.0155), k=0.005, group='pawF')
    # --- hind leg: thigh, gaskin, hock, metatarsus, paw
    sc.cone(HP, KN, 0.052, 0.036, k=0.02, group='legB')
    sc.cone(KN, HK, 0.033, 0.020, k=0.014, group='legB')
    sc.ell((-0.183, 0.055, 0.127), (0.014, 0.013, 0.020), k=0.01, group='legB')       # hock point
    sc.cone(HK, FT, 0.019, 0.022, k=0.008, group='footB')
    sc.ell((-0.134, 0.055, 0.023), (0.036, 0.030, 0.023), k=0.01, group='pawB')
    for i, dy in enumerate(TOES):
        fx = 0.004 if i in (1, 2) else 0.0
        sc.ell((-0.108 + fx, 0.055 + dy, 0.0165), (0.017, 0.0092, 0.0155), k=0.005, group='pawB')
    # --- tail: slim root, bushy middle, pointed tip with fur points
    sc.chain(TAIL, TAIL_R, k=0.03, group='tail')
    sc.cone(TAIL[5], (-0.494, 0, 0.430), 0.016, 0.003, k=0.012, group='tail')
    sc.cone((-0.458, 0, 0.352), (-0.514, 0, 0.372), 0.024, 0.003, k=0.012, group='tail')
    sc.cone((-0.400, 0, 0.296), (-0.452, 0, 0.282), 0.026, 0.004, k=0.012, group='tail')
    # --- head (design space): cranium, brow block, cheeks, muzzle, lower jaw
    sc.xform(HPIV, HSC, HOFF)
    sc.ell((0.222, 0, 0.482), (0.078, 0.080, 0.060), k=0.03, group='head')
    sc.ell((0.262, 0, 0.486), (0.044, 0.060, 0.035), k=0.02, group='head')
    sc.ell((0.238, 0.049, 0.453), (0.050, 0.042, 0.038), k=0.02, group='head')
    sc.cone((0.270, 0, 0.453), (0.332, 0, 0.438), 0.038, 0.0215, k=0.018, group='head')
    sc.cone((0.262, 0, 0.430), (0.320, 0, 0.423), 0.027, 0.0145, k=0.012, group='head')
    sc.ell((0.300, 0, 0.462), (0.036, 0.019, 0.012), rot=(0, 13, 0), k=0.012, group='head')   # nose bridge
    sc.ell((0.272, 0.036, 0.4985), (0.026, 0.026, 0.011), rot=(0, 10, 25), k=0.012, group='head')   # brow ridge
    # cheek ruff: three fur points per side
    sc.cone((0.226, 0.066, 0.450), (0.212, 0.100, 0.438), 0.022, 0.005, k=0.014, group='head')
    sc.cone((0.230, 0.062, 0.434), (0.216, 0.090, 0.412), 0.021, 0.005, k=0.014, group='head')
    # ears: flattened blades with a scooped front
    sc.cone(EAR_A, EAR_B, 0.047, 0.004, k=0.012, group='ear', flat=(EAR_F, 3.0))
    eax = unit(np.array(EAR_B) - np.array(EAR_A))
    a2 = np.array(EAR_A) + EAR_F * 0.016 + eax * 0.014
    b2 = np.array(EAR_B) + EAR_F * 0.010 - eax * 0.016
    sc.cone(a2, b2, 0.034, 0.003, k=0.004, group='earcut', mode='sub', flat=(EAR_F, 1.5))
    # mouth cavity
    sc.ell((0.297, 0, 0.433), (0.034, 0.016, 0.0105), rot=(0, 7, 0), k=0.003, group='mouth', mode='sub')
    sc.xform()
    sc.custom(lambda P: 0.0012 - P[:, 2], (-1, -1, -1), (1, 1, 0.03), k=0.004, mode='int', group='floor')
    return sc


def paint(c, n, sc):
    y, z, x = np.abs(c[:, 1]), c[:, 2], c[:, 0]
    ny = n[:, 1] * np.sign(c[:, 1] + 1e-9)
    col = np.tile(np.array(ORANGE, np.float32), (len(c), 1))
    D = {g: sc.group_dist(c, g) for g in ('body', 'head', 'ear', 'legF', 'pawF', 'legB', 'footB', 'pawB', 'tail')}
    near = lambda g: D[g] < 0.012
    zig = lambda u, f: np.abs(((u * f) % 1.0) - 0.5) * 2.0          # 0..1 triangle wave
    white = np.zeros(len(c), bool)
    # ---- head rules in head design space
    h = unhd(c); hx, hy, hz = h[:, 0], np.abs(h[:, 1]), h[:, 2]
    zl = 0.4655 - 0.33 * np.clip(hx - 0.262, 0, 1) + 0.004 * zig(hy, 60)
    bridge = (hy < 0.011 + 0.10 * np.clip(0.30 - hx, 0, 0.1)) & (n[:, 2] > 0.2)
    white |= near('head') & (hz < zl) & (hx > 0.215 - 0.5 * (0.47 - hz)) & ~bridge
    white |= near('head') & (hy > 0.076) & (hz < 0.462)                                   # cheek ruff
    # ---- bib: throat and chest front, jagged edge
    bw = (0.060 + 0.008 * zig(z, 22)) * np.clip((z - 0.185) / 0.07, 0, 1)
    white |= near('body') & (D['legF'] > 0.003) & (x > 0.080 - 0.55 * (z - 0.30)) & (z < 0.43) & (y < bw) & (n[:, 0] > -0.2)
    # belly and inner thighs
    white |= near('body') & (z < 0.262 + 0.01 * zig(x, 14)) & (n[:, 2] < -0.25) & (x < 0.14)
    white |= (near('legB')) & (ny < -0.45) & (z > 0.13) & (x > -0.125) & (n[:, 0] > -0.25)
    # socks
    white |= (near('pawF') | near('pawB')) & (z < 0.052 + 0.008 * zig(np.arctan2(c[:, 1], x), 2.5))
    # tail tip
    s = (x + 0.385) * -0.77 + (z - 0.312) * 0.64
    white |= near('tail') & (s > 0.030 + 0.022 * zig(np.arctan2(y, z - 0.35), 1.3)) & (x < -0.36)
    col[white] = WHITE
    # ears: cream inside, dark tips
    ear = (D['ear'] < 0.006) & (hz > 0.515)
    nf = n * np.sign(c[:, 1:2] + 1e-9) * (0, 1, 0) + n * (1, 0, 1)
    col[ear & (nf @ EAR_F > 0.35) & (hz < 0.604)] = CREAM
    col[ear & (hz > 0.596 + 0.005 * zig(hx, 40))] = BROWN
    # interior surfaces: mouth and eye sockets
    inside = sc.dist(c, solid_only=True) < -0.0035
    col[inside & near('head') & (hz < 0.455)] = MOUTH
    cm = c * (1, 0, 1) + np.abs(c) * (0, 1, 0)
    col[inside & (np.linalg.norm(cm - np.array(EYE['c']), axis=1) < EYE['R'] * 1.3)] = SOCKET
    return col


def bones():
    B = [('Root', (0, 0, 0), (0.12, 0, 0), None, False),
         ('Hips', (-0.075, 0, 0.325), (-0.178, 0, 0.340), 'Root', True),
         ('Spine', (-0.075, 0, 0.325), (0.010, 0, 0.332), 'Hips', True),
         ('Chest', (0.010, 0, 0.332), (0.108, 0, 0.345), 'Spine', True),
         ('Neck', (0.108, 0, 0.345), hd(HPIV), 'Chest', True),
         ('Head', hd(HPIV), hd((0.300, 0, 0.468)), 'Neck', True),
         ('Jaw', hd((HINGE[0], 0, HINGE[1])), hd((0.330, 0, 0.424)), 'Head', True)]
    for i in range(5):
        B.append(('Tail%d' % (i + 1), TAIL[i], TAIL[i + 1], 'Hips' if i == 0 else 'Tail%d' % i, True))
    for s, sg in (('L', 1), ('R', -1)):
        m = lambda p: (p[0], p[1] * sg, p[2])
        B += [('Ear_' + s, m(hd(EAR_A)), m(hd(EAR_B)), 'Head', True),
              ('F%s_Upper' % s, m(SH), m(EL), 'Chest', True), ('F%s_Lower' % s, m(EL), m(WR), 'F%s_Upper' % s, True),
              ('F%s_Paw' % s, m(WR), m(FTOE), 'F%s_Lower' % s, True),
              ('B%s_Upper' % s, m(HP), m(KN), 'Hips', True), ('B%s_Lower' % s, m(KN), m(HK), 'B%s_Upper' % s, True),
              ('B%s_Foot' % s, m(HK), m(FT), 'B%s_Lower' % s, True), ('B%s_Paw' % s, m(FT), m(BTOE), 'B%s_Foot' % s, True)]
        c = np.array(EYE['c']) * (1, sg, 1); n = unit(EYE['n']) * (1, sg, 1)
        for nm in ('Eye_', 'LidT_', 'LidB_'):
            B.append((nm + s, c, c + n * 0.03, 'Head', True))
    return B


def parts(P, sc):
    hm = P.mark()                                   # ---- head details in head design space
    P.loft([(0.3395, 0, 0.4480), (0.350, 0, 0.4475), (0.3570, 0, 0.4455), (0.3590, 0, 0.4440)],
           [(0.0095, 0.0130), (0.0095, 0.0128), (0.0070, 0.0095), (0.003, 0.005)], n=6, color=NOSE, bone='Head', mat=0,
           up=(0, 0, 1), phase=math.pi / 6)
    mk = P.mark()
    A, Bt = np.array(EAR_A), np.array(EAR_B)
    L = float(np.linalg.norm(Bt - A))
    ax = unit(Bt - A); side = unit(np.cross(ax, EAR_F))
    for t, s, ln in ((0.10, -0.62, 0.30), (0.13, 0.0, 0.42), (0.10, 0.62, 0.28)):
        base = A + ax * L * t + side * s * 0.026 + EAR_F * 0.0045
        tip = base + ax * ln * L + EAR_F * 0.007 + side * s * 0.004
        P.spike(base, tip, (0.0105, 0.0042), n=4, color=WHITE, bone='Ear_L', up=side)
    for s, ln in ((-0.5, 0.017), (0.15, 0.024), (0.75, 0.014)):
        base = Bt - ax * 0.010 + side * s * 0.005
        P.spike(base, base + ax * ln + side * s * 0.006 - EAR_F * 0.002, 0.0038, n=4, color=BROWN, bone='Ear_L', up=side)
    for (tx, ty, ln, r) in ((0.326, 0.0085, 0.0085, 0.0026), (0.317, 0.0105, 0.0055, 0.0020), (0.309, 0.0115, 0.0050, 0.0020),
                            (0.332, 0.0035, 0.0045, 0.0017)):
        P.spike((tx, ty, 0.4395), (tx + 0.001, ty, 0.4395 - ln), r, n=4, color=TOOTH, bone='Head')
    for (tx, ty, ln, r) in ((0.319, 0.0080, 0.0075, 0.0024), (0.311, 0.0100, 0.0045, 0.0019), (0.326, 0.0035, 0.0040, 0.0016)):
        P.spike((tx, ty, 0.4265), (tx + 0.001, ty, 0.4265 + ln), r, n=4, color=TOOTH, bone='Jaw')
    P.mirror(mk)
    P.loft([(0.270, 0, 0.4265), (0.292, 0, 0.4285), (0.312, 0, 0.4285), (0.324, 0, 0.4275)],
           [(0.0035, 0.011), (0.0040, 0.0115), (0.0035, 0.0095), (0.002, 0.005)], n=6, color=TONGUE, bone='Jaw', up=(0, 0, 1))
    P.xform(hm, HPIV, HSC, HOFF)
    # ---- claws: four per paw
    mk = P.mark()
    for cx, bone in ((0.166, 'FL_Paw'), (-0.092, 'BL_Paw')):
        for i, dy in enumerate(TOES):
            fx = 0.004 if i in (1, 2) else 0.0
            b = (cx - 0.004 + fx, 0.055 + dy, 0.0140)
            P.spike(b, (cx + 0.0145 + fx, 0.055 + dy * 1.12, 0.0015), (0.0046, 0.0054), n=4, color=CLAW, bone=bone,
                    bend=(0.001, 0, 0.0038), up=(0, 0, 1), phase=math.pi / 4)
    P.mirror(mk)
    collar(P, sc)


def collar(P, sc):
    """Olive strap fitted to the neck, slate keepers, brass buckle, pouch tag with hex stud."""
    ctr = np.array((0.128, 0.0, 0.378)); ax = unit((0.52, 0, 0.85))
    e1 = unit(np.cross((0, 1, 0), ax)); e2 = np.cross(ax, e1)            # e1: front-down, e2: left
    W, T = 0.0125, 0.0042

    def ring_pt(ang, lift=0.0):
        d = math.cos(ang) * e1 + math.sin(ang) * e2
        lo, hi = 0.01, 0.2
        for _ in range(28):
            mid = 0.5 * (lo + hi)
            if sc.dist((ctr + d * mid)[None, :], solid_only=True)[0] < 0:
                lo = mid
            else:
                hi = mid
        return ctr + d * (hi + T + 0.0035 + lift), d
    n = 28
    pts = [ring_pt(2 * math.pi * i / n)[0] for i in range(n)]
    P.loft(pts, [(W * 1.414, T * 1.414)] * n, n=4, color=OLIVE, bone='Neck', up=ax, phase=math.pi / 4, closed=True)
    # keepers (slate loops) either side of the pouch, buckle frame on the left side
    for a0 in (-0.62, 0.62):
        seg = [ring_pt(a0 + da, 0.0015)[0] for da in (-0.085, 0.0, 0.085)]
        P.loft(seg, [(W * 1.414 * 1.16, (T + 0.0022) * 1.414)] * 3, n=4, color=SLATE, bone='Neck', up=ax, phase=math.pi / 4)
    for sgn in (1,):
        a0 = sgn * 1.45
        p, d = ring_pt(a0, 0.004)
        tang = unit(np.cross(ax, d))
        fr = 0.0026
        hw, hh = 0.016, W + 0.006
        cn = [p + tang * sx * hw + ax * sy * hh for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        P.loft(cn, [fr] * 4, n=4, color=BRASS, bone='Neck', up=d, closed=True, phase=math.pi / 4)
        P.loft([p - tang * hw * 0.2 + d * 0.002, p + tang * hw + d * 0.002], [0.0018, 0.0014], n=4, color=BRASS, bone='Neck', up=d)
    # pouch tag at the front
    p, d = ring_pt(0.0, 0.0)
    down = unit(e1 * 0.25 - ax * 1.0); down = unit(down - (down @ d) * d * 0.0)
    lat = np.array((0.0, 1.0, 0.0))
    out = unit(np.cross(lat, down))
    c0 = p + down * 0.020 + out * 0.011
    R = np.stack([out, lat, -down], axis=1)                                   # columns: thickness, width, up
    P.box(c0, np.array((0.0105, 0.030, 0.021)), R, color=SLATE, bone='Neck')
    # olive flap (pentagon) over the top two thirds
    fz = c0 + out * 0.0118
    flap = [fz + lat * -0.032 - down * 0.022, fz + lat * 0.032 - down * 0.022, fz + lat * 0.032 + down * 0.002,
            fz + down * 0.013, fz + lat * -0.032 + down * 0.002]
    P.sheet(flap, [tuple(range(5))], 0.005, OLIVE_D, 'Neck')
    hexc = fz + down * 0.001 + out * 0.004
    ring = [hexc + 0.0075 * (math.cos(t) * lat + math.sin(t) * down) for t in np.linspace(0, 2 * math.pi, 7)[:-1]]
    P.sheet(ring, [tuple(range(6))], 0.004, SLATE, 'Neck')


def shapes():
    cl = hd((HINGE[0] + 0.006, 0.030, HINGE[1]))

    def corner(rest, d):
        q = np.array(rest); q[:, 1] = np.abs(q[:, 1])
        w = np.exp(-np.sum((q - cl) ** 2, axis=1) / (2 * (0.017 * HSC) ** 2))
        out = np.zeros_like(rest)
        out[:, 0] = d[0] * w; out[:, 1] = d[1] * w * np.sign(rest[:, 1]); out[:, 2] = d[2] * w
        return out * HSC
    return {'Smile': lambda r: corner(r, (-0.006, 0.004, 0.011)), 'Frown': lambda r: corner(r, (0.002, 0.0, -0.009))}


EXPRESSIONS = {
    'neutral': dict(),
    'blink': dict(blink=1.0),
    'happy': dict(upper=0.12, lower=0.62, smile=1.0, mouth=0.45, ears={'Ear_L': (-6, -6, 0), 'Ear_R': (6, -6, 0)}),
    'sad': dict(upper=0.42, tilt=-24, smile=-1.0, look=(0, -12), ears={'Ear_L': (-38, 30, 0), 'Ear_R': (38, 30, 0)}),
    'angry': dict(upper=0.48, lower=0.25, tilt=26, smile=-0.6, mouth=0.25, ears={'Ear_L': (-12, 34, 0), 'Ear_R': (12, 34, 0)}),
    'scared': dict(upper=0.0, lower=0.0, tilt=-10, smile=-0.8, mouth=0.3, look=(0, 6),
                   ears={'Ear_L': (-30, 58, 0), 'Ear_R': (30, 58, 0)}),
}

POSES = {
    'stand': dict(rot={'Tail1': (0, 6, 0)}),
    'sit': dict(move={'Hips': (0.02, 0, -0.15)},
                rot={'Hips': (0, -58, 0), 'Spine': (0, 4, 0), 'Chest': (0, 8, 0), 'Neck': (0, 26, 0), 'Head': (0, 20, 0),
                     'Tail1': (0, 64, 28), 'Tail2': (0, 8, 26), 'Tail3': (0, 0, 30), 'Tail4': (0, -4, 24)},
                ik={'FL': (-0.03, 0, 0), 'FR': (-0.03, 0, 0), 'BL': (0.075, 0.022, -0.082), 'BR': (0.075, -0.022, -0.082)},
                foot={'BL': -76, 'BR': -76}),
    'run': dict(move={'Root': (0, 0, 0.10)}, ground=False,
                rot={'Hips': (0, 6, 0), 'Spine': (0, -8, 0), 'Chest': (0, -6, 0), 'Neck': (0, 26, 0), 'Head': (0, -12, 0),
                     'FL_Upper': (0, -62, 0), 'FL_Lower': (0, -18, 0), 'FL_Paw': (0, -30, 0),
                     'FR_Upper': (0, -40, 0), 'FR_Lower': (0, -50, 0), 'FR_Paw': (0, 20, 0),
                     'BL_Upper': (0, 62, 0), 'BL_Lower': (0, -22, 0), 'BL_Foot': (0, 26, 0), 'BL_Paw': (0, 40, 0),
                     'BR_Upper': (0, 46, 0), 'BR_Lower': (0, -6, 0), 'BR_Foot': (0, 30, 0), 'BR_Paw': (0, 40, 0),
                     'Tail1': (0, -8, 0), 'Tail2': (0, -10, 0), 'Tail3': (0, 6, 0), 'Tail4': (0, 10, 0),
                     'Ear_L': (0, 22, 0), 'Ear_R': (0, 22, 0)},
                face=dict(mouth=0.35, smile=0.6)),
    'jump': dict(move={'Root': (0, 0, 0.26)}, ground=False,
                 rot={'Root': (0, -24, 0), 'Spine': (0, 6, 0), 'Chest': (0, 8, 0), 'Neck': (0, 12, 0), 'Head': (0, 12, 0),
                      'FL_Upper': (0, -66, 0), 'FL_Lower': (0, -24, 0), 'FL_Paw': (0, 40, 0),
                      'FR_Upper': (0, -50, 0), 'FR_Lower': (0, -36, 0), 'FR_Paw': (0, 44, 0),
                      'BL_Upper': (0, 50, 0), 'BL_Lower': (0, -10, 0), 'BL_Foot': (0, 22, 0), 'BL_Paw': (0, 45, 0),
                      'BR_Upper': (0, 38, 0), 'BR_Lower': (0, -4, 0), 'BR_Foot': (0, 26, 0), 'BR_Paw': (0, 45, 0),
                      'Tail1': (0, 22, 0), 'Tail2': (0, 12, 0), 'Tail3': (0, 6, 0)},
                 face=dict(mouth=0.5, smile=1.0, lower=0.3)),
    'scared': dict(move={'Hips': (-0.02, 0, -0.09)},
                   rot={'Hips': (0, 6, 0), 'Spine': (0, 8, 0), 'Chest': (0, 4, 0), 'Neck': (0, 30, 0), 'Head': (0, -16, 12),
                        'Tail1': (0, -34, 0), 'Tail2': (0, -14, 0), 'Tail3': (0, 4, 0), 'Tail4': (0, 12, 0), 'Tail5': (0, 14, 0)},
                   ik={'FL': (0.045, 0.025, 0), 'FR': (0.055, -0.025, 0), 'BL': (0.02, 0.03, 0), 'BR': (0.03, -0.03, 0)},
                   face=EXPRESSIONS['scared']),
    'happy': dict(move={'Hips': (0, 0, -0.012)},
                  rot={'Hips': (0, -10, 0), 'Chest': (0, 16, 0), 'Neck': (0, -22, 0), 'Head': (-14, -8, 10),
                       'Tail1': (0, 34, 30), 'Tail2': (0, 22, 20), 'Tail3': (0, 16, 0), 'Tail4': (0, 10, -20),
                       'FL_Upper': (0, -42, 0), 'FL_Lower': (0, -70, 0), 'FL_Paw': (0, 50, 0)},
                  ik={'FR': (0, 0, 0), 'BL': (0, 0, 0), 'BR': (0, 0, 0)},
                  face=EXPRESSIONS['happy']),
}


def spec():
    sc = sculpt()
    eye = dict(EYE); eye['at'] = hd(EYE['at'])
    eye = petbase.place_eye(sc, eye)
    EYE['c'] = eye['c']
    petbase.carve_socket(sc, eye)
    hg = hd((HINGE[0], 0, HINGE[1]))
    warp = JawWarp((hg[0], hg[2]), beta=-9.0, theta=24.0, phi1=105.0, r1=0.105 * HSC, r2=0.14 * HSC, yc=0.036 * HSC,
                   ysoft=0.012 * HSC, gap=0.0016)
    return dict(sculpt=sc, warp=warp, h=0.004, tris=2800, paint=paint, bones=bones(), head_radius=0.20, head_center=hd((0.245, 0, 0.49)),
                heat_bones=['Hips', 'Spine', 'Chest', 'Neck', 'Head', 'Ear_L', 'Ear_R'] + ['Tail%d' % i for i in range(1, 6)] +
                [p + s + '_' + b for p in 'FB' for s in 'LR' for b in ('Upper', 'Lower', 'Paw')] + ['BL_Foot', 'BR_Foot'],
                rigid=[(('head',), 'Head', ('Ear_L',), 0.03), (('pawF',), ('FL_Paw', 'FR_Paw'), (), 0.012),
                       (('pawB',), ('BL_Paw', 'BR_Paw'), (), 0.012)],
                parts=parts, eyes=[eye], shapes=shapes(), expressions=EXPRESSIONS, poses=POSES, mouth_max=34.0,
                legs={'FL': dict(upper='FL_Upper', lower='FL_Lower', hold=['FL_Paw'], pole=(-1, 0, 0.2)),
                      'FR': dict(upper='FR_Upper', lower='FR_Lower', hold=['FR_Paw'], pole=(-1, 0, 0.2)),
                      'BL': dict(upper='BL_Upper', lower='BL_Lower', hold=['BL_Foot', 'BL_Paw'], pole=(1, 0, 0.2)),
                      'BR': dict(upper='BR_Upper', lower='BR_Lower', hold=['BR_Foot', 'BR_Paw'], pole=(1, 0, 0.2))})
