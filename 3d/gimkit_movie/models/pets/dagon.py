"""dagon.py -- Dagon, the small dragon companion (reference: refs/zip/pets/dagon.jpg).

Model units are final film units: skull top 0.49, horn tips 0.59, snout-to-tail 0.74.
Rest pose = the reference pose: standing, wings half raised, tail curled up with the flame."""
import math
import numpy as np
from petkit import Sculpt, JawWarp, unit, smoothstep, srgb, euler_mat
import petbase

RED = srgb('#D8634E'); RED_D = srgb('#C4523F'); RED_L = srgb('#E27A62'); CREAM = srgb('#F0D79C'); CREAM_D = srgb('#E6C486')
HORN = srgb('#EFDDB4'); MOUTH = srgb('#7A2A30'); TONGUE = srgb('#E58A8E'); TOOTH = srgb('#F7F0DE')
SOCKET = srgb('#1A1010'); NOSTRIL = srgb('#7A2E28'); CLAW = srgb('#F0E2C0')
F_OR = srgb('#F08A34'); F_YE = srgb('#FAD648'); F_RE = srgb('#E8563E')

# ---- landmarks (left side, +Y) -----------------------------------------------------------
SH = (0.058, 0.060, 0.178); EL = (0.046, 0.066, 0.108); WR = (0.060, 0.068, 0.046); FTOE = (0.128, 0.068, 0.012)
HP = (-0.105, 0.064, 0.168); KN = (-0.060, 0.080, 0.104); HK = (-0.102, 0.078, 0.046); BTOE = (-0.034, 0.078, 0.012)
TAIL = [(-0.150, 0, 0.170), (-0.235, 0, 0.118), (-0.318, 0, 0.096), (-0.388, 0, 0.122), (-0.430, 0, 0.186), (-0.445, 0, 0.258)]
TAIL_R = [0.066, 0.049, 0.036, 0.027, 0.020, 0.013]
TOES3 = (-0.023, 0.0, 0.023)
HINGE = (0.148, 0.318)
EYE = dict(at=(0.190, 0.080, 0.384), n=(0.74, 0.66, 0.06), R=0.050, lens=(0.037, 0.030, 90.0), depth=0.95,
           iris=130, pupil=120, iris_col=(0.004, 0.004, 0.005), pupil_col=(0.004, 0.004, 0.005), sclera_col=(0.004, 0.004, 0.005),
           lid_col=RED_D, lid_up=50, lid_lo=50, close_to=3, glints=[(20, -18, 0.24)], upper_neutral=0.0, k=0.004)
# ---- wing frame: S shoulder, WA = "up the arm", WB = "towards the trailing edge" ---------
WS = np.array((-0.012, 0.040, 0.272))
WA = unit((-0.36, 0.50, 0.79))
WB = unit(np.array((-1.0, 0.22, -0.16)) - (np.array((-1.0, 0.22, -0.16)) @ WA) * WA)
WN = np.cross(WA, WB)                                   # faces inwards / up
W2 = dict(S=(0.0, 0.0), E=(0.094, -0.013), W=(0.182, 0.030), F1=(0.206, 0.262), F2=(0.090, 0.206), F3=(0.032, 0.120),
          A=(-0.012, 0.056))


def wp(k, side=1):
    u, v = W2[k] if isinstance(k, str) else k
    p = WS + WA * u + WB * v
    return np.array((p[0], p[1] * side, p[2]))


def sculpt():
    sc = Sculpt()
    # --- torso: chest, belly, pelvis, neck
    sc.ell((0.036, 0, 0.214), (0.086, 0.084, 0.092), k=0.03)
    sc.ell((-0.058, 0, 0.184), (0.108, 0.092, 0.086), k=0.035)
    sc.ell((-0.122, 0, 0.190), (0.070, 0.076, 0.076), k=0.03)
    sc.cone((0.050, 0, 0.262), (0.100, 0, 0.330), 0.072, 0.066, k=0.03)
    # --- shoulder + fore leg (stubby column, three toes)
    sc.ell((0.056, 0.058, 0.176), (0.042, 0.030, 0.056), rot=(0, -8, 0), k=0.02, group='legF')
    sc.cone(SH, EL, 0.045, 0.039, k=0.016, group='legF')
    sc.ell((0.030, 0.068, 0.110), (0.016, 0.016, 0.018), k=0.01, group='legF')          # elbow
    sc.cone(EL, WR, 0.038, 0.034, k=0.012, group='legF')
    sc.ell((0.082, 0.068, 0.024), (0.040, 0.035, 0.024), k=0.012, group='pawF')
    for dy in TOES3:
        sc.cone((0.100, 0.068 + dy, 0.017), (0.128 + (0.006 if dy == 0 else 0), 0.068 + dy * 1.25, 0.010), 0.0155, 0.0075, k=0.004, group='pawF')
    # --- thigh + hind leg
    sc.ell((-0.092, 0.066, 0.148), (0.062, 0.040, 0.072), rot=(0, -24, 0), k=0.022, group='legB')
    sc.cone(HP, KN, 0.050, 0.040, k=0.018, group='legB')
    sc.cone(KN, HK, 0.040, 0.034, k=0.012, group='legB')
    sc.ell((-0.118, 0.078, 0.052), (0.014, 0.014, 0.018), k=0.008, group='legB')        # heel
    sc.ell((-0.074, 0.078, 0.024), (0.042, 0.036, 0.024), k=0.012, group='pawB')
    for dy in TOES3:
        sc.cone((-0.056, 0.078 + dy, 0.017), (-0.028 + (0.006 if dy == 0 else 0), 0.078 + dy * 1.25, 0.010), 0.0155, 0.0075, k=0.004, group='pawB')
    # --- tail
    sc.chain(TAIL, TAIL_R, k=0.03, group='tail')
    # --- head: cranium, cheeks, brow, boxy snout, nostril bumps, lower jaw
    sc.ell((0.112, 0, 0.388), (0.118, 0.121, 0.112), k=0.03, group='head')
    sc.ell((0.108, 0.062, 0.346), (0.072, 0.060, 0.060), k=0.025, group='head')
    sc.ell((0.164, 0.062, 0.434), (0.034, 0.034, 0.014), rot=(0, 18, 28), k=0.014, group='head')    # brow
    sc.ell((0.185, 0, 0.335), (0.062, 0.075, 0.046), k=0.022, group='head')
    sc.box((0.205, 0, 0.337), (0.038, 0.055, 0.033), rad=0.014, k=0.016, group='head')
    sc.ell((0.232, 0.036, 0.366), (0.016, 0.016, 0.012), k=0.008, group='head')
    sc.ell((0.178, 0, 0.300), (0.060, 0.060, 0.026), k=0.016, group='head')
    sc.ell((0.192, 0, 0.3185), (0.040, 0.044, 0.010), rot=(0, 3, 0), k=0.003, group='mouth', mode='sub')
    sc.custom(lambda P: 0.0012 - P[:, 2], (-1, -1, -1), (1, 1, 0.03), k=0.004, mode='int', group='floor')
    return sc


def paint(c, n, sc):
    x, y, z = c[:, 0], np.abs(c[:, 1]), c[:, 2]
    col = np.tile(np.array(RED, np.float32), (len(c), 1))
    D = {g: sc.group_dist(c, g) for g in ('body', 'head', 'legF', 'pawF', 'legB', 'pawB', 'tail')}
    leg = np.minimum(np.minimum(D['legF'], D['legB']), np.minimum(D['pawF'], D['pawB']))
    free = (leg > 0.006) & (D['head'] > 0.004)
    # belly plate: the ventral sector around the body axis (throat -> chest -> belly -> tail)
    AX = np.array([(0.110, 0.318), (0.060, 0.235), (-0.050, 0.195), (-0.150, 0.170)] + [(p[0], p[2]) for p in TAIL[1:]])
    HW = [50, 54, 58, 62, 62, 60, 56, 50, 0]              # half-angle of the cream sector at each axis point (deg)
    pxz = np.stack([x, z], axis=1)
    best = np.full(len(c), 1e9); ang = np.zeros(len(c)); lim = np.zeros(len(c))
    for i in range(len(AX) - 1):
        a, b = AX[i], AX[i + 1]
        ab = b - a; L = np.linalg.norm(ab); t = np.clip(((pxz - a) @ ab) / (L * L), 0, 1)
        q = a + t[:, None] * ab
        d = pxz - q
        v = np.array((-ab[1], ab[0])) / L                 # ventral: the axis direction turned 90 deg (down / forward)
        dist = np.sqrt((d ** 2).sum(axis=1) + y * y)
        aa = np.degrees(np.arctan2(y, d @ v))
        m = dist < best
        best[m] = dist[m]; ang[m] = aa[m]; lim[m] = (HW[i] + t * (HW[i + 1] - HW[i]))[m]
    cream = free & (ang < lim) & ((z < 0.290) | ((y < 0.030) & (z < 0.325)))
    col[cream] = CREAM
    inside = sc.dist(c, solid_only=True) < -0.0035
    col[inside & (D['head'] < 0.02) & (z < 0.345)] = MOUTH
    cm = c * (1, 0, 1) + np.abs(c) * (0, 1, 0)
    col[inside & (np.linalg.norm(cm - np.array(EYE['c']), axis=1) < EYE['R'] * 1.25)] = SOCKET
    return col


def bones():
    B = [('Root', (0, 0, 0), (0.12, 0, 0), None, False),
         ('Hips', (-0.040, 0, 0.200), (-0.145, 0, 0.185), 'Root', True),
         ('Spine', (-0.040, 0, 0.200), (0.010, 0, 0.226), 'Hips', True),
         ('Chest', (0.010, 0, 0.226), (0.054, 0, 0.266), 'Spine', True),
         ('Neck', (0.054, 0, 0.266), (0.094, 0, 0.322), 'Chest', True),
         ('Head', (0.094, 0, 0.322), (0.200, 0, 0.362), 'Neck', True),
         ('Jaw', (HINGE[0], 0, HINGE[1]), (0.242, 0, 0.300), 'Head', True)]
    for i in range(5):
        B.append(('Tail%d' % (i + 1), TAIL[i], TAIL[i + 1], 'Hips' if i == 0 else 'Tail%d' % i, True))
    B.append(('Flame', TAIL[5], (TAIL[5][0], 0, TAIL[5][2] + 0.10), 'Tail5', True))
    for s, sg in (('L', 1), ('R', -1)):
        m = lambda p: (p[0], p[1] * sg, p[2])
        B += [('Ear_' + s, m(FRILL0), m(FRILL_TIPS[1]), 'Head', True),
              ('F%s_Upper' % s, m(SH), m(EL), 'Chest', True), ('F%s_Lower' % s, m(EL), m(WR), 'F%s_Upper' % s, True),
              ('F%s_Paw' % s, m(WR), m(FTOE), 'F%s_Lower' % s, True),
              ('B%s_Upper' % s, m(HP), m(KN), 'Hips', True), ('B%s_Lower' % s, m(KN), m(HK), 'B%s_Upper' % s, True),
              ('B%s_Paw' % s, m(HK), m(BTOE), 'B%s_Lower' % s, True),
              ('Wing_%s1' % s, wp('S', sg), wp('E', sg), 'Chest', True), ('Wing_%s2' % s, wp('E', sg), wp('W', sg), 'Wing_%s1' % s, True),
              ('Wing_%s3' % s, wp('W', sg), wp('F1', sg), 'Wing_%s2' % s, True),
              ('Wing_%s4' % s, wp('W', sg), wp('F2', sg), 'Wing_%s2' % s, True),
              ('Wing_%s5' % s, wp('W', sg), wp('F3', sg), 'Wing_%s2' % s, True)]
        c = np.array(EYE['c']) * (1, sg, 1); n = unit(EYE['n']) * (1, sg, 1)
        for nm in ('Eye_', 'LidT_', 'LidB_'):
            B.append((nm + s, c, c + n * 0.03, 'Head', True))
    return B


FRILL0 = (0.070, 0.104, 0.368)
FRILL_TIPS = [(0.020, 0.166, 0.420), (0.002, 0.182, 0.366), (0.020, 0.160, 0.318)]


def wing(P):
    """Left wing: arm (humerus + forearm), three finger bones, thumb claw and a membrane with
    real thickness, skinned to Wing_L1..5 so it fans shut."""
    L = ['Wing_L%d' % i for i in range(1, 6)]
    Wr = wp('W')
    P.loft([wp((-0.022, 0.004)), wp('E'), Wr, wp((0.198, 0.044))], [0.017, 0.0135, 0.0115, 0.006], n=5, color=RED, up=WN,
           bone=[L[0], {L[0]: 0.5, L[1]: 0.5}, L[1], L[1]])
    P.spike(wp((0.186, 0.016)), wp((0.220, -0.012)), 0.0065, n=4, color=CLAW, bone=L[1], up=WN)
    tips = [wp('F1'), wp('F2'), wp('F3')]
    for i, t in enumerate(tips):
        P.loft([Wr + (t - Wr) * 0.04, Wr + (t - Wr) * 0.55, t + (t - Wr) * 0.035], [0.0085, 0.0062, 0.0028], n=4, color=RED,
               up=WN, bone=L[2 + i], phase=math.pi / 4)
    A = wp('A')
    rays = tips + [A]
    rb = [L[2], L[3], L[4], 'Chest']
    verts = [Wr]; vb = [L[1]]
    mid, tip, sc_ = [], [], []
    for i, t in enumerate(rays):
        mid.append(len(verts)); verts.append(Wr + (t - Wr) * (0.55 if i < 3 else 0.5)); vb.append(rb[i] if i < 3 else {L[0]: 0.5, L[1]: 0.5})
        tip.append(len(verts)); verts.append(t); vb.append(rb[i])
    for i in range(3):
        m = (rays[i] + rays[i + 1]) * 0.5
        m = m + (Wr - m) * (0.20 if i < 2 else 0.10)
        sc_.append(len(verts)); verts.append(m)
        vb.append({rb[i]: 0.5, rb[i + 1]: 0.5} if i < 2 else {L[4]: 0.5, L[0]: 0.25, 'Chest': 0.25})
    iE = len(verts); verts.append(wp('E')); vb.append(L[0])
    iS = len(verts); verts.append(wp((-0.02, 0.004))); vb.append('Chest')
    faces = []
    for i in range(3):
        faces += [(0, mid[i], mid[i + 1]), (mid[i], tip[i], sc_[i]), (mid[i], sc_[i], mid[i + 1]), (mid[i + 1], sc_[i], tip[i + 1])]
    faces += [(0, mid[3], iE), (iE, mid[3], tip[3]), (iS, iE, tip[3])]
    P.sheet(verts, faces, 0.0045, CREAM_D, vb, color_back=CREAM)


def frill(P):
    """Cheek frill (the 'ear'): three spines and a webbing, on Ear_L."""
    b = np.array(FRILL0)
    tips = [np.array(t) for t in FRILL_TIPS]
    nrm = unit(np.cross(tips[0] - b, tips[2] - b))
    for t in tips:
        P.loft([b + (t - b) * 0.05, b + (t - b) * 0.6, t], [0.011, 0.0075, 0.0], n=4, color=RED, bone='Ear_L', up=nrm, phase=math.pi / 4)
    verts = [b - unit(tips[1] - b) * 0.02]
    for i, t in enumerate(tips):
        verts.append(b + (t - b) * 0.93)
        if i < 2:
            m = (tips[i] + tips[i + 1]) * 0.5
            verts.append(m + (b - m) * 0.30)
    faces = [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 5)]
    P.sheet(verts, faces, 0.004, RED_L, 'Ear_L')


def parts(P, sc):
    mk = P.mark()
    # horns: thick, faceted, curving up and slightly in
    P.loft([(0.090, 0.060, 0.456), (0.080, 0.088, 0.500), (0.064, 0.104, 0.534), (0.044, 0.106, 0.562)],
           [(0.040, 0.034), (0.032, 0.027), (0.019, 0.016), 0.0], n=6, color=HORN, bone='Head', up=(1, 0, 0), phase=0.3)
    frill(P)
    wing(P)
    # nostrils
    p, nn = petbase.surface(sc, (0.296, 0.038, 0.382), (-1, 0, -0.25))
    u = unit(np.cross(nn, (0, 1, 0))); v = np.cross(nn, u)
    ring = [p + nn * 0.0012 + 0.0062 * (math.cos(t) * u * 1.25 + math.sin(t) * v) for t in np.linspace(0, 2 * math.pi, 6)[:-1]]
    P.sheet(ring, [tuple(range(5))], 0.003, NOSTRIL, 'Head')
    # teeth: small pegs along the upper and lower gum
    for (tx, ty, ln, r) in ((0.227, 0.010, 0.0070, 0.0040), (0.222, 0.024, 0.0065, 0.0038), (0.210, 0.034, 0.0060, 0.0034),
                            (0.194, 0.039, 0.0050, 0.0030)):
        P.spike((tx, ty, 0.3290), (tx, ty, 0.3290 - ln), r, n=4, color=TOOTH, bone='Head')
    for (tx, ty, ln, r) in ((0.222, 0.017, 0.0060, 0.0036), (0.214, 0.029, 0.0055, 0.0032), (0.200, 0.036, 0.0045, 0.0028)):
        P.spike((tx, ty, 0.3095), (tx, ty, 0.3095 + ln), r, n=4, color=TOOTH, bone='Jaw')
    # claws: one on each toe
    for cx, cy, bone in ((0.128, 0.068, 'FL_Paw'), (-0.028, 0.078, 'BL_Paw')):
        for dy in TOES3:
            fx = 0.006 if dy == 0 else 0.0
            P.spike((cx - 0.006 + fx, cy + dy * 1.22, 0.0115), (cx + 0.014 + fx, cy + dy * 1.32, 0.0018), (0.0062, 0.0070), n=4,
                    color=CLAW, bone=bone, bend=(0.001, 0, 0.003), phase=math.pi / 4)
    P.mirror(mk)
    P.loft([(0.158, 0, 0.3090), (0.184, 0, 0.3105), (0.212, 0, 0.3105), (0.227, 0, 0.3095)],
           [(0.0035, 0.022), (0.004, 0.026), (0.0035, 0.022), (0.002, 0.010)], n=6, color=TONGUE, bone='Jaw', up=(0, 0, 1))
    # back spikes: a ridge of low plates from the nape to the tail (centre line)
    ridge = [((0.030, 0.395), 0.020), ((0.006, 0.340), 0.022), ((-0.030, 0.292), 0.024), ((-0.075, 0.272), 0.026),
             ((-0.120, 0.258), 0.024), ((-0.165, 0.228), 0.022), ((-0.215, 0.180), 0.020), ((-0.265, 0.146), 0.018),
             ((-0.312, 0.132), 0.016)]
    for (x, z), hgt in ridge:
        p, nn = petbase.surface(sc, (x, 0.0, z + 0.15), (0, 0, -1))
        nn = unit((nn[0], 0, nn[2]))
        t = unit((nn[2], 0, -nn[0]))                    # along the back, pointing forward
        base = p - nn * 0.006
        tipp = base + nn * (hgt + 0.006) - t * hgt * 0.45
        P.spike(base, tipp, (0.0075, hgt * 0.62), n=4, color=RED_D, bone=('skin', tuple(p)), up=(0, 1, 0))
    flame(P)


def flame(P):
    T = np.array(TAIL[5])
    up = np.array((-0.08, 0, 1.0))
    seg = [(-0.006, 0.012), (0.020, 0.040), (0.050, 0.048), (0.084, 0.034), (0.114, 0.016), (0.148, 0.0)]
    P.loft([T + up * s for s, _ in seg], [(r, r * 0.9) for _, r in seg], n=6, colors=[F_OR, F_YE, F_YE, F_OR, F_RE],
           bone='Flame', mat=2, up=(1, 0, 0), phase=0.2)
    for (dx, dy, s0, ln, r) in ((-0.9, 0.35, 0.040, 0.075, 0.020), (0.9, -0.3, 0.036, 0.062, 0.018), (0.2, 0.95, 0.034, 0.055, 0.016),
                                (-0.2, -0.95, 0.040, 0.066, 0.017)):
        o = unit((dx, dy, 0))
        b = T + up * s0 + o * 0.022
        mid = b + o * 0.016 + up * ln * 0.5
        tip = b + o * 0.018 + up * ln
        P.loft([b, mid, tip], [r, r * 0.66, 0.0], n=5, colors=[F_OR, F_RE], bone='Flame', mat=2, up=(0, 0, 1))


def _fold(sg):
    """Wing folding as rotations about the wing-plane normal (see module docstring)."""
    n = WN * (1, sg, 1)
    s = 'L' if sg > 0 else 'R'
    k = sg
    return {'Wing_%s1' % s: (n, k * 62), 'Wing_%s2' % s: (n, k * -118), 'Wing_%s3' % s: (n, k * 86), 'Wing_%s4' % s: (n, k * 58),
            'Wing_%s5' % s: (n, k * 30)}


FOLD = dict(_fold(1)); FOLD.update(_fold(-1))
HALF = {b: (a, d * 0.45) for b, (a, d) in FOLD.items()}

EXPRESSIONS = {
    'neutral': dict(),
    'blink': dict(blink=1.0),
    'happy': dict(upper=0.0, lower=0.55, smile=1.0, mouth=0.55, ears={'Ear_L': (-14, 0, 10), 'Ear_R': (14, 0, -10)}),
    'sad': dict(upper=0.45, tilt=-22, smile=-1.0, look=(0, -14), ears={'Ear_L': (30, 0, -24), 'Ear_R': (-30, 0, 24)}),
    'angry': dict(upper=0.5, lower=0.22, tilt=26, smile=-0.7, mouth=0.3, ears={'Ear_L': (-22, 0, 22), 'Ear_R': (22, 0, -22)}),
    'scared': dict(upper=0.0, lower=0.0, tilt=-12, smile=-0.9, mouth=0.4, look=(0, 8), ears={'Ear_L': (26, 0, -34), 'Ear_R': (-26, 0, 34)}),
}

POSES = {
    'stand': dict(),
    'sit': dict(move={'Hips': (0.02, 0, -0.055)},
                rot={'Hips': (0, -35, 0), 'Spine': (0, 4, 0), 'Chest': (0, 6, 0), 'Neck': (0, 12, 0), 'Head': (0, 14, 0),
                     'Tail1': (0, 64, 26), 'Tail2': (0, 12, 26), 'Tail3': (0, 0, 26), 'Tail4': (0, 0, 16)},
                ik={'FL': (-0.02, 0, 0), 'FR': (-0.02, 0, 0), 'BL': (0.07, 0.024, -0.004), 'BR': (0.07, -0.024, -0.004)}, axrot=HALF),
    'run': dict(move={'Root': (0, 0, 0.07)}, ground=False,
                rot={'Root': (0, 8, 0), 'Spine': (0, -6, 0), 'Neck': (0, 4, 0), 'Head': (0, -14, 0),
                     'FL_Upper': (0, -66, 0), 'FL_Lower': (0, -14, 0), 'FL_Paw': (0, -20, 0),
                     'FR_Upper': (0, -42, 0), 'FR_Lower': (0, -44, 0), 'FR_Paw': (0, 20, 0),
                     'BL_Upper': (0, 64, 0), 'BL_Lower': (0, -30, 0), 'BL_Paw': (0, 48, 0),
                     'BR_Upper': (0, 48, 0), 'BR_Lower': (0, -12, 0), 'BR_Paw': (0, 44, 0),
                     'Tail1': (0, -10, 0), 'Tail2': (0, -16, 0), 'Tail3': (0, -18, 0), 'Tail4': (0, -14, 0)},
                axrot=HALF, face=dict(mouth=0.4, smile=0.7)),
    'jump': dict(move={'Root': (0, 0, 0.22)}, ground=False,
                 rot={'Root': (0, -22, 0), 'Spine': (0, 6, 0), 'Neck': (0, 8, 0), 'Head': (0, 10, 0),
                      'FL_Upper': (0, -64, 0), 'FL_Lower': (0, -20, 0), 'FL_Paw': (0, 40, 0),
                      'FR_Upper': (0, -48, 0), 'FR_Lower': (0, -30, 0), 'FR_Paw': (0, 40, 0),
                      'BL_Upper': (0, 56, 0), 'BL_Lower': (0, -22, 0), 'BL_Paw': (0, 50, 0),
                      'BR_Upper': (0, 42, 0), 'BR_Lower': (0, -10, 0), 'BR_Paw': (0, 50, 0),
                      'Wing_L1': (-38, 0, 0), 'Wing_R1': (38, 0, 0), 'Tail1': (0, 14, 0), 'Tail2': (0, 8, 0)},
                 face=dict(mouth=0.6, smile=1.0, lower=0.3)),
    'scared': dict(move={'Hips': (-0.015, 0, -0.045)},
                   rot={'Spine': (0, 8, 0), 'Chest': (0, 6, 0), 'Neck': (0, 16, 0), 'Head': (0, -8, 12),
                        'Tail1': (0, 8, 26), 'Tail2': (0, 0, 36), 'Tail3': (0, 0, 36), 'Tail4': (0, 10, 30), 'Tail5': (0, 0, 20)},
                   ik={'FL': (0.03, 0.02, 0), 'FR': (0.04, -0.02, 0), 'BL': (0.02, 0.02, 0), 'BR': (0.025, -0.02, 0)},
                   axrot=FOLD, face=EXPRESSIONS['scared']),
    'happy': dict(move={'Hips': (0, 0, -0.03)},
                  rot={'Hips': (0, -30, 0), 'Chest': (0, 6, 0), 'Neck': (0, 8, 0), 'Head': (-12, 0, 8),
                       'FL_Upper': (0, -70, 14), 'FL_Lower': (0, -40, 0), 'FL_Paw': (0, 40, 0),
                       'FR_Upper': (0, -84, -14), 'FR_Lower': (0, -30, 0), 'FR_Paw': (0, 40, 0),
                       'Wing_L1': (-30, 0, 0), 'Wing_R1': (30, 0, 0),
                       'Tail1': (0, 46, 0), 'Tail2': (0, 10, 20), 'Tail3': (0, 4, 20)},
                  ik={'BL': (0.03, 0.012, 0), 'BR': (0.03, -0.012, 0)},
                  face=EXPRESSIONS['happy']),
    'fly': dict(move={'Root': (0, 0, 0.30)}, ground=False,
                rot={'Root': (0, -12, 0), 'Neck': (0, 12, 0), 'Head': (0, 4, 0),
                     'Wing_L1': (-30, 0, 0), 'Wing_R1': (30, 0, 0),
                     'FL_Upper': (0, -40, 0), 'FL_Lower': (0, -70, 0), 'FL_Paw': (0, 50, 0),
                     'FR_Upper': (0, -40, 0), 'FR_Lower': (0, -70, 0), 'FR_Paw': (0, 50, 0),
                     'BL_Upper': (0, 50, 0), 'BL_Lower': (0, 22, 0), 'BL_Paw': (0, 50, 0),
                     'BR_Upper': (0, 50, 0), 'BR_Lower': (0, 22, 0), 'BR_Paw': (0, 50, 0),
                     'Tail1': (0, 22, 0), 'Tail2': (0, -12, 0), 'Tail3': (0, -16, 0), 'Tail4': (0, -16, 0)},
                axrot={'Wing_L3': (WN, -10), 'Wing_R3': (WN * (1, -1, 1), 10), 'Wing_L5': (WN, 8), 'Wing_R5': (WN * (1, -1, 1), -8)},
                face=dict(mouth=0.35, smile=0.9)),
    'fold': dict(axrot=FOLD),
}


def spec():
    sc = sculpt()
    eye = petbase.place_eye(sc, dict(EYE))
    EYE['c'] = eye['c']
    petbase.carve_socket(sc, eye)
    warp = JawWarp(HINGE, beta=-3.0, theta=22.0, phi1=80.0, r1=0.116, r2=0.146, yc=0.078, ysoft=0.014, curl=0.014, gap=0.0018)
    legs = {}
    for p, pole in (('F', (-1, 0, 0.2)), ('B', (1, 0, 0.2))):
        for s in 'LR':
            legs[p + s] = dict(upper='%s%s_Upper' % (p, s), lower='%s%s_Lower' % (p, s), hold=['%s%s_Paw' % (p, s)], pole=pole)
    return dict(sculpt=sc, warp=warp, h=0.004, tris=3000, pose_view={'fly': (55, 30), 'fold': (118, 18)}, paint=paint, bones=bones(), head_radius=0.21, head_center=(0.14, 0, 0.40),
                heat_bones=['Hips', 'Spine', 'Chest', 'Neck', 'Head'] + ['Tail%d' % i for i in range(1, 6)] +
                [p + s + '_' + b for p in 'FB' for s in 'LR' for b in ('Upper', 'Lower', 'Paw')],
                rigid=[(('head',), 'Head', (), 0.03), (('pawF',), ('FL_Paw', 'FR_Paw'), (), 0.012),
                       (('pawB',), ('BL_Paw', 'BR_Paw'), (), 0.012)],
                parts=parts, eyes=[eye], shapes=petbase.corner_shapes((HINGE[0] + 0.008, 0.062, HINGE[1] + 0.008), 0.024,
                                                                      (-0.006, 0.004, 0.012), (0.003, 0.0, -0.011)),
                expressions=EXPRESSIONS, poses=POSES, mouth_max=30.0, legs=legs)
