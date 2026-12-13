"""axolotl.py -- the pink Axolotl companion (reference: refs/zip/pets/axolotl.jpg).

Model units are final film units: skull top 0.35, gill tips 0.42, snout-to-tail 0.92."""
import math
import numpy as np
from petkit import Sculpt, JawWarp, unit, smoothstep, srgb, euler_mat
import petbase

PINK = srgb('#F3BEC5'); PINK_D = srgb('#EAA9B3'); CYAN = srgb('#8DD5D6'); CYAN_D = srgb('#77C4C8')
MOUTH = srgb('#8E3F4C'); TONGUE = srgb('#E88C9A'); SOCKET = srgb('#2A1418'); BLACK = (0.004, 0.004, 0.005)

SH = (0.075, 0.104, 0.116); EL = (0.094, 0.140, 0.074); WR = (0.100, 0.147, 0.034); FTOE = (0.156, 0.156, 0.010)
HP = (-0.176, 0.086, 0.116); KN = (-0.158, 0.122, 0.074); HK = (-0.166, 0.129, 0.034); BTOE = (-0.110, 0.138, 0.010)
TAIL = [(-0.255, 0, 0.168), (-0.340, 0, 0.154), (-0.420, 0, 0.144), (-0.490, 0, 0.140), (-0.545, 0, 0.142)]
TAIL_R = [0.092, 0.074, 0.058, 0.044, 0.026]
FIN = [(-0.070, 0, 0.300), (-0.180, 0, 0.286), (-0.290, 0, 0.250), (-0.400, 0, 0.214), (-0.500, 0, 0.190), (-0.552, 0, 0.170)]
FIN_R = [0.012, 0.026, 0.032, 0.032, 0.028, 0.014]
HINGE = (0.262, 0.170)
EYE = dict(at=(0.338, 0.106, 0.208), n=(0.86, 0.50, 0.06), R=0.030, lens=(0.0225, 0.0225, 0.0), depth=0.80,
           iris=130, pupil=120, iris_col=BLACK, pupil_col=BLACK, sclera_col=BLACK, lid_col=PINK_D,
           lid_up=50, lid_lo=50, close_to=3, glints=[(24, -20, 0.16)], upper_neutral=0.0, k=0.003)
#: gills: (base, direction, length) -- top, middle, bottom
GILLS = [((0.132, 0.108, 0.300), unit((-0.26, 0.50, 0.82)), 0.118),
         ((0.108, 0.166, 0.240), unit((-0.34, 0.90, 0.30)), 0.116),
         ((0.108, 0.172, 0.166), unit((-0.30, 0.94, -0.08)), 0.104)]


def sculpt():
    sc = Sculpt()
    # --- trunk
    sc.ell((0.000, 0, 0.196), (0.200, 0.158, 0.136), k=0.04)
    sc.ell((-0.170, 0, 0.180), (0.130, 0.130, 0.114), k=0.04)
    # --- broad flat head with jowls and a soft brow over each eye
    sc.ell((0.200, 0, 0.202), (0.164, 0.186, 0.150), k=0.05, group='head')
    sc.ell((0.250, 0, 0.172), (0.110, 0.152, 0.104), k=0.03, group='head')
    sc.ell((0.284, 0.094, 0.250), (0.040, 0.046, 0.022), rot=(0, 20, 28), k=0.02, group='head')
    sc.ell((0.300, 0, 0.196), (0.062, 0.070, 0.050), k=0.03, group='head')          # snout pad
    sc.ell((0.310, 0, 0.1705), (0.040, 0.050, 0.009), k=0.003, group='mouth', mode='sub')
    # --- legs: short, splayed, three toes
    sc.cone(SH, EL, 0.055, 0.047, k=0.02, group='legF')
    sc.cone(EL, WR, 0.045, 0.040, k=0.012, group='legF')
    sc.ell((0.114, 0.149, 0.024), (0.046, 0.042, 0.024), rot=(0, 0, 8), k=0.012, group='pawF')
    for a in (-30, 4, 38):
        d = np.array((math.cos(math.radians(a)), math.sin(math.radians(a)), 0))
        sc.cone(np.array((0.120, 0.149, 0.016)) + d * 0.018, np.array((0.120, 0.149, 0.010)) + d * 0.054, 0.0175, 0.0085, k=0.004, group='pawF')
    sc.cone(HP, KN, 0.056, 0.047, k=0.02, group='legB')
    sc.cone(KN, HK, 0.045, 0.040, k=0.012, group='legB')
    sc.ell((-0.150, 0.131, 0.024), (0.046, 0.042, 0.024), rot=(0, 0, 10), k=0.012, group='pawB')
    for a in (-28, 6, 42):
        d = np.array((math.cos(math.radians(a)), math.sin(math.radians(a)), 0))
        sc.cone(np.array((-0.144, 0.131, 0.016)) + d * 0.018, np.array((-0.144, 0.131, 0.010)) + d * 0.054, 0.0175, 0.0085, k=0.004, group='pawB')
    # --- tail: deep, laterally flattened paddle with a dorsal fin ridge
    sc.chain(TAIL, TAIL_R, k=0.035, group='tail', flat=((0, 1, 0), 1.45))
    sc.chain(FIN, FIN_R, k=0.014, group='fin', flat=((0, 1, 0), 2.3))
    sc.custom(lambda P: 0.0012 - P[:, 2], (-1, -1, -1), (1, 1, 0.03), k=0.004, mode='int', group='floor')
    return sc


def density(V):
    """Keep more facets around the mouth and the eyes when the sculpt is reduced."""
    q = np.array(V); q[:, 1] = np.abs(q[:, 1])
    d1 = np.linalg.norm((q - (0.350, 0.0, 0.165)) * (1, 0.8, 1), axis=1)
    d2 = np.linalg.norm(q - np.array(EYE['c']), axis=1)
    return 0.25 + 0.75 * np.maximum(np.exp(-(d1 / 0.055) ** 2), np.exp(-(d2 / 0.04) ** 2))


def paint(c, n, sc):
    x, y, z = c[:, 0], np.abs(c[:, 1]), c[:, 2]
    col = np.tile(np.array(PINK, np.float32), (len(c), 1))
    D = {g: sc.group_dist(c, g) for g in ('body', 'head', 'tail', 'fin')}
    # cyan crest on the front half of the fin
    col[(D['fin'] < 0.010) & (D['fin'] < D['tail']) & (n[:, 2] > 0.30) & (x < -0.085) & (x > -0.345) & (y < 0.026)] = CYAN
    inside = sc.dist(c, solid_only=True) < -0.0035
    r, phi, m, cc = WARP._polar(np.asarray(c, float))
    col[inside & (D['head'] < 0.02) & (z < 0.20) & (np.abs(r * np.sin(phi)) < 0.013) & (m > 0.05)] = MOUTH
    cm = c * (1, 0, 1) + np.abs(c) * (0, 1, 0)
    col[inside & (np.linalg.norm(cm - np.array(EYE['c']), axis=1) < EYE['R'] * 1.3)] = SOCKET
    return col


def bones():
    B = [('Root', (0, 0, 0), (0.12, 0, 0), None, False),
         ('Hips', (-0.090, 0, 0.180), (-0.250, 0, 0.170), 'Root', True),
         ('Spine', (-0.090, 0, 0.180), (0.010, 0, 0.190), 'Hips', True),
         ('Chest', (0.010, 0, 0.190), (0.095, 0, 0.196), 'Spine', True),
         ('Neck', (0.095, 0, 0.196), (0.150, 0, 0.202), 'Chest', True),
         ('Head', (0.150, 0, 0.202), (0.300, 0, 0.212), 'Neck', True),
         ('Jaw', (HINGE[0], 0, HINGE[1]), (0.350, 0, 0.150), 'Head', True)]
    for i in range(4):
        B.append(('Tail%d' % (i + 1), TAIL[i], TAIL[i + 1], 'Hips' if i == 0 else 'Tail%d' % i, True))
    for s, sg in (('L', 1), ('R', -1)):
        m = lambda p: (p[0], p[1] * sg, p[2])
        for i, (b, d, ln) in enumerate(GILLS):
            B.append(('Gill_%s%d' % (s, i + 1), m(np.array(b)), m(np.array(b) + d * ln), 'Head', True))
        B += [('F%s_Upper' % s, m(SH), m(EL), 'Chest', True), ('F%s_Lower' % s, m(EL), m(WR), 'F%s_Upper' % s, True),
              ('F%s_Paw' % s, m(WR), m(FTOE), 'F%s_Lower' % s, True),
              ('B%s_Upper' % s, m(HP), m(KN), 'Hips', True), ('B%s_Lower' % s, m(KN), m(HK), 'B%s_Upper' % s, True),
              ('B%s_Paw' % s, m(HK), m(BTOE), 'B%s_Lower' % s, True)]
        c = np.array(EYE['c']) * (1, sg, 1); n = unit(EYE['n']) * (1, sg, 1)
        for nm in ('Eye_', 'LidT_', 'LidB_'):
            B.append((nm + s, c, c + n * 0.03, 'Head', True))
    return B


def parts(P, sc):
    mk = P.mark()
    for i, (b, d, ln) in enumerate(GILLS):
        b = np.array(b)
        bone = 'Gill_L%d' % (i + 1)
        side = unit(np.cross(d, (1, 0, 0.0)))                 # thin axis of the stalk
        wide = np.cross(side, d)                              # points backwards-ish
        if wide[0] > 0:
            wide = -wide
        r0 = (0.046, 0.036); r1 = (0.042, 0.033); r2 = (0.039, 0.030)
        ts = [-0.22, 0.30, 0.62, 0.62, 0.93, 1.0]
        rs = [r0, r0, r1, r1, r2, (r2[0] * 0.66, r2[1] * 0.66)]
        P.loft([b + d * ln * t for t in ts], rs, n=6, colors=[PINK, PINK, CYAN, CYAN, CYAN_D], color=CYAN_D, bone=bone, up=wide,
               phase=math.pi / 6)
        # fronds: a fringe of short filaments along the trailing edge of each stalk
        # fronds: a saw-toothed fringe (thin plate) along the trailing edge of each stalk
        tt = [0.30, 0.52, 0.74, 0.96]
        vs, fs, cs = [], [], []
        for j, t in enumerate(tt):
            vs.append(b + d * ln * t + wide * 0.034)
        for j in range(3):
            tm = 0.5 * (tt[j] + tt[j + 1])
            vs.append(b + d * ln * (tm + 0.04) + wide * 0.054)
            fs.append((j, 4 + j, j + 1)); cs.append(PINK_D if tm < 0.62 else CYAN_D)
        P.sheet(vs, fs, 0.008, cs, bone)
    P.mirror(mk)
    P.loft([(0.275, 0, 0.1625), (0.300, 0, 0.1640), (0.325, 0, 0.1640), (0.342, 0, 0.1630)],
           [(0.003, 0.026), (0.0035, 0.032), (0.003, 0.028), (0.002, 0.014)], n=6, color=TONGUE, bone='Jaw', up=(0, 0, 1))


def _g(a, b, c):
    """Gill rotations (rx, ry, rz) for the three stalks, mirrored."""
    out = {}
    for i, r in enumerate((a, b, c)):
        out['Gill_L%d' % (i + 1)] = r
        out['Gill_R%d' % (i + 1)] = (-r[0], r[1], -r[2])
    return out


EXPRESSIONS = {
    'neutral': dict(),
    'blink': dict(blink=1.0),
    'happy': dict(lower=0.5, smile=1.0, mouth=0.7, ears=_g((-10, 0, 8), (-12, 0, 10), (-12, 0, 8))),
    'sad': dict(upper=0.45, tilt=-22, smile=-1.0, look=(0, -12), ears=_g((34, 0, -10), (40, 0, -14), (26, 0, -10))),
    'angry': dict(upper=0.5, lower=0.2, tilt=26, smile=-0.8, mouth=0.25, ears=_g((-16, 0, 26), (-10, 0, 30), (0, 0, 28))),
    'scared': dict(tilt=-12, smile=-0.9, mouth=0.45, look=(0, 8), ears=_g((14, 0, -40), (20, 0, -46), (10, 0, -40))),
}

POSES = {
    'stand': dict(),
    'sit': dict(move={'Hips': (0.0, 0, -0.018)},
                rot={'Hips': (0, -13, 0), 'Neck': (0, 2, 0), 'Head': (0, 2, 0),
                     'Tail1': (0, 34, 24), 'Tail2': (0, 2, 30), 'Tail3': (0, 0, 34), 'Tail4': (0, 0, 30)},
                ik={'FL': (0.0, 0, 0), 'FR': (0.0, 0, 0), 'BL': (0.03, 0.02, 0), 'BR': (0.03, -0.02, 0)}),
    'run': dict(move={'Root': (0, 0, 0.05)}, ground=False,
                rot={'Hips': (0, 4, -12), 'Spine': (0, -4, 10), 'Chest': (0, -4, 12), 'Neck': (0, 0, -6), 'Head': (0, -6, -8),
                     'FL_Upper': (0, -58, 0), 'FL_Lower': (0, -10, 0), 'FL_Paw': (0, -24, 0),
                     'FR_Upper': (0, 40, 0), 'FR_Lower': (0, -30, 0), 'FR_Paw': (0, 40, 0),
                     'BL_Upper': (0, 52, 0), 'BL_Lower': (0, -12, 0), 'BL_Paw': (0, 44, 0),
                     'BR_Upper': (0, -44, 0), 'BR_Lower': (0, 10, 0), 'BR_Paw': (0, -10, 0),
                     'Tail1': (0, 6, 16), 'Tail2': (0, 4, 22), 'Tail3': (0, 0, -20), 'Tail4': (0, 0, -30)},
                face=dict(mouth=0.5, smile=0.8, ears=_g((8, 0, -22), (10, 0, -26), (6, 0, -22)))),
    'jump': dict(move={'Root': (0, 0, 0.20)}, ground=False,
                 rot={'Root': (0, -24, 0), 'Spine': (0, 6, 0), 'Neck': (0, 6, 0), 'Head': (0, 8, 0),
                      'FL_Upper': (0, -66, -10), 'FL_Lower': (0, -20, 0), 'FL_Paw': (0, 30, 0),
                      'FR_Upper': (0, -66, 10), 'FR_Lower': (0, -20, 0), 'FR_Paw': (0, 30, 0),
                      'BL_Upper': (0, 60, 10), 'BL_Lower': (0, -10, 0), 'BL_Paw': (0, 50, 0),
                      'BR_Upper': (0, 60, -10), 'BR_Lower': (0, -10, 0), 'BR_Paw': (0, 50, 0),
                      'Tail1': (0, -10, 0), 'Tail2': (0, -14, 0), 'Tail3': (0, 10, 0), 'Tail4': (0, 16, 0)},
                 face=dict(mouth=0.8, smile=1.0, lower=0.3, ears=_g((8, 0, -18), (10, 0, -20), (6, 0, -18)))),
    'scared': dict(move={'Hips': (-0.01, 0, -0.042)},
                   rot={'Neck': (0, -2, 0), 'Head': (0, -4, 10),
                        'Tail1': (0, 2, 30), 'Tail2': (0, 0, 40), 'Tail3': (0, 0, 44), 'Tail4': (0, 0, 40)},
                   ik={'FL': (0.012, 0.014, 0.0), 'FR': (0.016, -0.014, 0.0), 'BL': (-0.006, 0.014, 0.0), 'BR': (0.0, -0.014, 0.0)},
                   face=EXPRESSIONS['scared']),
    'happy': dict(move={'Hips': (0, 0, -0.014)},
                  rot={'Hips': (0, -5, 0), 'Chest': (0, -4, 0), 'Neck': (0, -6, 0), 'Head': (-10, -8, 8),
                       'FL_Upper': (0, -70, 0), 'FL_Lower': (0, -30, 0), 'FL_Paw': (0, 50, 0),
                       'Tail1': (0, 22, -20), 'Tail2': (0, 14, -26), 'Tail3': (0, 10, 24), 'Tail4': (0, 6, 30)},
                  ik={'FR': (0.01, 0, 0), 'BL': (0.01, 0.01, 0), 'BR': (0.01, -0.01, 0)},
                  face=EXPRESSIONS['happy']),
}


def spec():
    sc = sculpt()
    eye = petbase.place_eye(sc, dict(EYE))
    EYE['c'] = eye['c']
    petbase.carve_socket(sc, eye)
    global WARP
    warp = WARP = JawWarp(HINGE, beta=0.0, theta=20.0, phi1=75.0, r1=0.118, r2=0.145, yc=0.042, ysoft=0.022, curl=0.010, gap=0.0034)
    legs = {}
    for p, pole in (('F', (-0.5, 1, 0.3)), ('B', (0.5, 1, 0.3))):
        for s, sg in (('L', 1), ('R', -1)):
            legs[p + s] = dict(upper='%s%s_Upper' % (p, s), lower='%s%s_Lower' % (p, s), hold=['%s%s_Paw' % (p, s)],
                               pole=(pole[0], pole[1] * sg, pole[2]))
    return dict(sculpt=sc, warp=warp, h=0.0045, tris=2300, density=density, paint=paint, bones=bones(), head_radius=0.27, head_center=(0.22, 0, 0.23),
                heat_bones=['Hips', 'Spine', 'Chest', 'Neck', 'Head'] + ['Tail%d' % i for i in range(1, 5)] +
                [p + s + '_' + b for p in 'FB' for s in 'LR' for b in ('Upper', 'Lower', 'Paw')],
                rigid=[(('head',), 'Head', (), 0.04), (('pawF',), ('FL_Paw', 'FR_Paw'), (), 0.012),
                       (('pawB',), ('BL_Paw', 'BR_Paw'), (), 0.012)],
                parts=parts, eyes=[eye], shapes=petbase.corner_shapes((0.350, 0.048, HINGE[1] + 0.010), 0.026,
                                                                      (-0.003, 0.004, 0.012), (0.002, 0.0, -0.014)),
                expressions=EXPRESSIONS, poses=POSES, mouth_max=26.0, legs=legs)
