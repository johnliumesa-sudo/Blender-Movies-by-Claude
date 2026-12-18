"""The Virus, Proctor's mask, and the two treatments it leaves on gims (Fogged, Glitch).

    v = build_virus(name="Virus", location=(0, 0, 0), heading=0.0, scale=1.0, reveal=0.0)
    set_reveal(0.6, v)          # 0 = vortex with two red eyes, 1 = Proctor's mask fully out
    v.key_reveal(frame)         # keyframe the reveal controls
    fog_gim(gim)                # dress an existing gim as a Fogged (grey, purple eyes, drifting voxel bits)
    glitch_gim(gim)             # dress an existing gim as Glitch (black, cyan eyes, flickering pixel cracks/shards)

Everything faces +X and stands on z = 0, like the gims.  The Virus is about 2.85 tall (a gim is 0.95,
a kid 1.45).  The swirl and the flicker are drivers on the scene frame (plain `frame` expressions, no
Python autoexec needed), so nothing has to be keyed: scrub or render any frame.

Design
  * no body: a funnel of chunky stylised smoke arms (tapered, lobed spiral tubes) in four layers that
    turn at different speeds, a trunk, a curling crown, and three layers of bevelled voxel cubes that
    orbit the funnel (black, purple, glowing violet), with a puddle of cubes where the tail touches down;
  * a lobed hood of smoke with a hollow in front; two slanted red eyes (backing, glowing iris, hot
    core, pixel trail) hang in the hollow;
  * inside the hollow, behind two curtains of smoke: Proctor's mask - a pale faceted shield with a brow
    panel (drooping, kind), half-lidded round eyes that glow soft teal, nose ridge, a little speaker
    grille that curves like a smile, cheek panels, rivets, side housings with an antenna, indicator
    lights; its top corner is eaten by purple voxels and a stepped crack runs down from it.
  * set_reveal parts the curtains, pushes the mask forward and lights its eyes; the red eyes shrink and
    climb onto the brow of the hood, peering over the mask they wear.
"""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
GIMS = os.path.join(os.path.dirname(HERE), "gims")
if GIMS not in sys.path:
    sys.path.append(GIMS)
import gimlib_geo as G          # noqa: E402  (geometry kernel, read only)
import gimlib_mats as MT        # noqa: E402  (node-graph helper + eye materials, read only)

TAU = math.tau
HEIGHT = 2.85
HOOD_C = np.array([0.0, 0.0, 1.85])
_LAST = None


# ----------------------------------------------------------------------------- small helpers
def _obj(name, data, parent=None, loc=(0, 0, 0)):
    o = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(o)
    o.parent = parent
    o.location = loc
    return o


def _drv(o, path, idx, expr):
    fc = o.driver_add(path, idx)
    fc.driver.type = "SCRIPTED"
    fc.driver.expression = expr
    return fc


def _ccw(pts):
    P = np.asarray(pts, dtype=np.float64)
    a = np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1])
    return P if a > 0 else P[::-1].copy()


def _ngon(n, r, c=(0, 0), start=0.0, ry=None):
    a = np.linspace(0, TAU, n, endpoint=False) + start
    return np.stack([c[0] + r * np.cos(a), c[1] + (ry or r) * np.sin(a)], 1)


def _rrect(w, h, r, c=(0, 0), k=3):
    """Rounded rectangle outline (CCW)."""
    out = []
    for (sx, sy, a0) in ((1, 1, 0), (-1, 1, 1), (-1, -1, 2), (1, -1, 3)):
        for i in range(k + 1):
            a = (a0 + i / k) * math.pi / 2
            out.append((c[0] + sx * (w / 2 - r) + r * math.cos(a), c[1] + sy * (h / 2 - r) + r * math.sin(a)))
    return np.array(out)


def _rand_R(rs, amt=3.2):
    return G.euler_xyz(rs.uniform(-amt, amt), rs.uniform(-amt, amt), rs.uniform(-amt, amt))


# ----------------------------------------------------------------------------- materials
_M = {}


def _mat(key, fn):
    m = _M.get(key)
    try:
        ok = m is not None and m.name in bpy.data.materials
    except ReferenceError:
        ok = False
    if not ok:
        m = fn()
        _M[key] = m
    return m


def m_smoke(dark="#0e0a16", mid="#3c2266", edge="#8a55d8", glow=0.30, key="a"):
    def mk():
        g = MT.NG("virus_smoke_" + key)
        oc = g.objcoord()
        n = g.noise(3.2, 3.0, 0.55, oc)
        n2 = g.noise(14.0, 2.0, 0.5, oc)
        lw = g.node("LayerWeight", Blend=0.42)
        fac = g.math("ADD", g.math("MULTIPLY", g.math("POWER", lw.outputs["Facing"], 1.4), 0.95),
                     g.math("MULTIPLY", g.math("SUBTRACT", n.outputs[0], 0.5), 0.5), clamp=True)
        col = g.mix(fac, MT.srgb(dark), MT.srgb(mid))
        h = g.math("ADD", n.outputs[0], g.math("MULTIPLY", n2.outputs[0], 0.25))
        g.principled(Base_Color=col, Roughness=0.86, Specular_IOR_Level=0.15, Emission_Color=MT.srgb(edge),
                     Emission_Strength=g.math("MULTIPLY", g.math("POWER", lw.outputs["Facing"], 1.6), glow),
                     Normal=g.bump(h, 0.35, 0.04))
        return g.m
    return _mat(("smoke", dark, mid, edge, glow), mk)


def m_flat(col, rough=0.6, metallic=0.0, wear=0.0, key=""):
    """Matte surface with a little procedural value variation (wear) so big panels are not dead flat."""
    def mk():
        g = MT.NG("virus_flat_" + key)
        c = MT.srgb(col)
        if wear > 0:
            n = g.noise(9.0, 4.0, 0.6, g.objcoord())
            dark = tuple(x * (1.0 - wear) for x in c[:3]) + (1.0,)
            base = g.mix(g.math("MULTIPLY", g.math("SUBTRACT", n.outputs[0], 0.3), 1.6, clamp=True), dark, c)
            r = g.node("MapRange", To_Min=rough * 0.9, To_Max=min(1.0, rough * 1.2), Value=n.outputs[0]).outputs[0]
            g.principled(Base_Color=base, Roughness=r, Metallic=metallic, Specular_IOR_Level=0.3)
        else:
            g.principled(Base_Color=c, Roughness=rough, Metallic=metallic, Specular_IOR_Level=0.3)
        return g.m
    return _mat(("flat", col, rough, metallic, wear), mk)


def m_glow(col, strength, base=None, key="", unique=None):
    def mk():
        g = MT.NG("virus_glow_" + key)
        c = MT.srgb(col)
        g.principled(Base_Color=MT.srgb(base) if base else c, Roughness=0.5, Emission_Color=c,
                     Emission_Strength=strength)
        return g.m
    return mk() if unique else _mat(("glow", col, strength, base), mk)


def m_gim_fog(zmin, zmax):
    """Drained gim skin: flat grey, a cold purple stain creeping up from the feet, matte."""
    def mk():
        g = MT.NG("fogged_skin")
        oc = g.objcoord()
        sep = g.node("SeparateXYZ", Vector=oc)
        n = g.noise(4.0, 3.0, 0.6, oc)
        zz = g.node("MapRange", From_Min=zmin, From_Max=zmax, To_Min=1.0, To_Max=0.0, Value=sep.outputs[2]).outputs[0]
        st = g.math("MULTIPLY", g.math("ADD", g.math("MULTIPLY", zz, 0.9),
                                       g.math("MULTIPLY", g.math("SUBTRACT", n.outputs[0], 0.5), 1.1)), 1.0, clamp=True)
        st = g.node("MapRange", {"interpolation_type": "SMOOTHSTEP"}, From_Min=0.42, From_Max=0.78, Value=st).outputs[0]
        col = g.mix(st, MT.srgb("#84878d"), MT.srgb("#55407f"))
        g.principled(Base_Color=col, Roughness=0.72, Specular_IOR_Level=0.2,
                     Normal=g.bump(n.outputs[0], 0.12, 0.01))
        return g.m
    return _mat(("gimfog", round(zmin, 3), round(zmax, 3)), mk)


def m_gim_black():
    """Glitch skin: matte black with a cold violet-blue edge so the form still reads."""
    def mk():
        g = MT.NG("glitch_skin")
        lw = g.node("LayerWeight", Blend=0.35)
        col = g.mix(g.math("POWER", lw.outputs["Facing"], 1.5), MT.srgb("#0b0b0e"), MT.srgb("#2a2c4a"))
        g.principled(Base_Color=col, Roughness=0.62, Specular_IOR_Level=0.25)
        return g.m
    return _mat(("gimblack",), mk)


def m_ghost(col, alpha=0.6, emit=0.4):
    def mk():
        g = MT.NG("virus_ghost")
        c = MT.srgb(col)
        g.principled(Base_Color=c, Roughness=0.6, Alpha=alpha, Emission_Color=c, Emission_Strength=emit)
        return g.m
    return _mat(("ghost", col, alpha, emit), mk)


# ----------------------------------------------------------------------------- smoke geometry
def funnel_r(z):
    t = np.clip(np.asarray(z, dtype=np.float64) / 1.6, 0.0, 1.0)
    return 0.09 + 0.80 * t ** 1.6


def _arm(md, P, rad, rs, mat=0, nseg=12, shape="mid", crust=0, crust_mat=3):
    """One smoke arm: lobed tube along path P that tapers to a wisp at the trailing end."""
    n = len(P)
    s = np.linspace(0, 1, n)
    if shape == "mid":
        prof = np.sin(math.pi * np.clip(s, 0, 1)) ** 0.55 * (0.55 + 0.45 * s)
    elif shape == "root":                       # thick at the start (buried), curling to a point
        prof = (1.0 - s) ** 0.75 * (0.7 + 0.3 * np.sin(math.pi * s))
    else:                                        # "tip0": point at the start, thick at the end
        prof = s ** 0.75
    nl = rs.randint(3, 6)
    lob = 1.0 + 0.26 * np.sin(s * TAU * nl + rs.uniform(0, TAU)) + 0.10 * np.sin(s * TAU * nl * 2.3 + rs.uniform(0, TAU))
    rr = rad * prof * lob + 0.006
    G.tube(md, P, rr, nseg=nseg, mat=mat, cap=True)
    for k in range(crust):                       # voxel crust: cubes half sunk in the smoke
        i = rs.randint(int(n * 0.12), int(n * 0.9))
        d = rs.normal(size=3)
        d /= np.linalg.norm(d)
        s = float(np.clip(rr[i] * rs.uniform(0.35, 0.7), 0.025, 0.11))
        G.box(md, P[i] + d * rr[i] * 0.88, (s, s, s), R=_rand_R(rs, 0.7), mat=crust_mat + int(rs.choice([0, 0, 1, 1, 2])),
              bevel=s * 0.1)


def _helix(z0, z1, a0, turns, rfun, kr=1.0, n=44, wob=0.0, ph=0.0):
    s = np.linspace(0, 1, n)
    z = z0 + (z1 - z0) * s
    a = a0 + turns * TAU * s
    R = rfun(z) * kr * (1.0 + wob * np.sin(s * TAU * 2 + ph))
    return np.stack([R * np.cos(a), R * np.sin(a), z], 1)


def _voxels(md, rs, n, zr, rr, sr, mats=(0, 0, 0, 1, 1, 2), rfun=None, skip=None):
    for k in range(n):
        z = rs.uniform(*zr)
        if skip and skip[0] < z < skip[1]:                 # keep the face band clear
            z = skip[1] + (z - skip[0]) * 0.8
        a = rs.uniform(0, TAU)
        base = float(rfun(z)) if rfun is not None else 1.0
        r = base * rs.uniform(*rr)
        s = sr[0] + (sr[1] - sr[0]) * rs.rand() ** 2.2
        m = int(mats[rs.randint(len(mats))])
        if m == 2:
            s *= 0.6
        G.box(md, (r * math.cos(a), r * math.sin(a), z), (s, s, s * rs.uniform(0.7, 1.0)), R=_rand_R(rs, 0.9),
              mat=m, bevel=s * 0.11)


def _hood_deform(D):
    x, y, z = D[..., 0], D[..., 1], D[..., 2]
    az = np.arctan2(y, x)
    el = np.arcsin(np.clip(z, -1, 1))
    lob = 1.0 + 0.075 * np.sin(5 * az + 6 * el) + 0.05 * np.sin(3 * az - 4 * el + 1.3) + 0.03 * np.sin(9 * az + 2 * el)
    f = G.smoothstep(0.50, 0.88, x)
    rim = 0.10 * np.exp(-((x - 0.47) / 0.13) ** 2)
    lob = lob * (1.0 - f) + f                    # smooth floor in the hollow
    r = (lob + rim) * (1.0 - 0.70 * f)
    return D * r[..., None]


# ----------------------------------------------------------------------------- Proctor's mask
def _mask_frame(h0):
    def fr(xy, h):
        y, z = xy[:, 0], xy[:, 1]
        return np.column_stack([h0 + h - 0.55 * y * y - 0.10 * z * z, y, z])
    return fr


def build_mask_mesh(name="Proctor_mask", infected=True, seed=3):
    """Proctor's face, origin at the middle of the face plate, facing +X.  0.64 wide, 0.82 tall.
    Returns (mesh, eye_glow_material)."""
    rs = G.rng(seed)
    md = G.MeshData()
    IV, IV2, CHK, GUN, DARK, EYE, AMB, OFF, VOX, VGL, PUP = range(11)
    eye_mat = m_glow("#aef2e4", 1.0, base="#5d8f88", key="proctor_eye", unique=True)
    mats = [m_flat("#e9e3d3", 0.62, wear=0.10, key="ivory"), m_flat("#d9cfb8", 0.66, wear=0.14, key="ivory2"),
            m_flat("#b9c6c9", 0.6, wear=0.12, key="cheek"), m_flat("#4a4d55", 0.5, metallic=0.7, wear=0.2, key="gun"),
            m_flat("#14151a", 0.7, key="dark"), eye_mat, m_glow("#ffb648", 2.5, key="amber"),
            m_flat("#5a4f3c", 0.6, key="lamp_off"), m_flat("#1a1024", 0.55, key="vox"),
            m_glow("#7f35ee", 1.05, base="#5a2ab0", key="violet"), m_flat("#f4fbf6", 0.5, key="pupil")]
    face = [(0, -0.41), (0.17, -0.37), (0.285, -0.21), (0.32, 0.05), (0.295, 0.27), (0.20, 0.385), (0, 0.41),
            (-0.20, 0.385), (-0.295, 0.27), (-0.32, 0.05), (-0.285, -0.21), (-0.17, -0.37)]
    G.plate(md, _ccw([(y * 0.9, z * 0.9) for y, z in face]), 0.05, bevel=0.01, mat=GUN, frame=_mask_frame(-0.045))
    G.plate(md, _ccw(face), 0.05, bevel=0.014, mat=IV, frame=_mask_frame(0.0))
    # brow panel: the lower edge droops at the outer ends (kind, a little tired)
    brow = [(-0.285, 0.135), (-0.12, 0.205), (0, 0.195), (0.12, 0.205), (0.285, 0.135), (0.275, 0.26), (0.19, 0.36),
            (0, 0.385), (-0.19, 0.36), (-0.275, 0.26)]
    G.plate(md, _ccw(brow), 0.022, bevel=0.007, mat=IV2, frame=_mask_frame(0.05))
    for sg in (1, -1):
        chk = [(sg * 0.115, -0.335), (sg * 0.255, -0.20), (sg * 0.285, -0.03), (sg * 0.20, -0.075), (sg * 0.095, -0.20)]
        G.plate(md, _ccw(chk), 0.016, bevel=0.005, mat=CHK, frame=_mask_frame(0.05))
        # eye: socket, glow, bezel, half lid
        ec = (sg * 0.138, 0.045)
        G.plate(md, _ngon(20, 0.078, ec), 0.010, bevel=0.003, mat=DARK, frame=_mask_frame(0.05))
        G.plate(md, _ngon(20, 0.052, ec), 0.010, bevel=0.004, mat=EYE, frame=_mask_frame(0.058))
        G.plate(md, _ngon(12, 0.02, (ec[0] - sg * 0.004, ec[1] - 0.012)), 0.006, bevel=0.002, mat=PUP, frame=_mask_frame(0.067))
        ring = _ngon(28, 0.082, ec)
        G.tube(md, _mask_frame(0.062)(ring, np.zeros(len(ring))), 0.011, nseg=8, closed=True, mat=GUN)
        tilt = -sg * 0.22
        a = np.linspace(math.radians(8), math.radians(172), 12) + tilt
        lid = np.stack([ec[0] + 0.088 * np.cos(a), ec[1] + 0.088 * np.sin(a)], 1)
        G.plate(md, _ccw(lid), 0.016, bevel=0.005, mat=IV2, frame=_mask_frame(0.066))
        # side housing + rivets
        G.box(md, (-0.075, sg * 0.325, 0.03), (0.07, 0.05, 0.20), mat=GUN, bevel=0.012,
              R=G.euler_xyz(0, 0, sg * 0.25))
        G.box(md, (-0.06, sg * 0.352, 0.03), (0.05, 0.02, 0.11), mat=IV2, bevel=0.006, R=G.euler_xyz(0, 0, sg * 0.25))
        for (y, z) in ((0.25, 0.30), (0.265, -0.17), (0.075, -0.34), (0.05, 0.345)):
            p = _mask_frame(0.052)(np.array([[sg * y, z]]), np.zeros(1))[0]
            G.ellipsoid(md, p, (0.007, 0.011, 0.011), nu=10, nv=5, mat=GUN)
    # antenna on the right housing: tapered stalk with a bead
    st = np.array([[-0.075, -0.335, 0.12], [-0.08, -0.345, 0.25], [-0.09, -0.36, 0.40], [-0.095, -0.365, 0.47]])
    G.tube(md, st, np.array([0.012, 0.009, 0.006, 0.005]), nseg=8, mat=GUN)
    G.ellipsoid(md, st[-1] + np.array([0, 0, 0.015]), (0.016, 0.016, 0.02), nu=10, nv=6, mat=AMB)
    # nose ridge
    G.plate(md, _ccw([(-0.02, -0.105), (0.02, -0.105), (0.012, 0.13), (-0.012, 0.13)]), 0.026, bevel=0.009, mat=IV,
            frame=_mask_frame(0.048))
    # mouth: a speaker grille whose slots sit on a smile curve, in a shallow dark tray
    tray = [(y, -0.235 + 1.5 * y * y - 0.045) for y in np.linspace(-0.125, 0.125, 9)] + \
           [(y, -0.235 + 1.5 * y * y + 0.045) for y in np.linspace(0.125, -0.125, 9)]
    G.plate(md, _ccw(tray), 0.008, bevel=0.003, mat=IV2, frame=_mask_frame(0.05))
    for y in np.linspace(-0.098, 0.098, 6):
        G.plate(md, _rrect(0.02, 0.052, 0.008, (y, -0.235 + 1.5 * y * y)), 0.006, bevel=0.002, mat=DARK,
                frame=_mask_frame(0.058))
    # indicator lights on the forehead (one still lit)
    for k, y in enumerate((-0.045, 0.0, 0.045)):
        p = _mask_frame(0.072)(np.array([[y, 0.30]]), np.zeros(1))[0]
        G.box(md, p + np.array([0.004, 0, 0]), (0.012, 0.026, 0.02), mat=AMB if k == 1 else OFF, bevel=0.004)
    # seams
    for sg in (1, -1):
        seam = np.array([(sg * 0.03, -0.14), (sg * 0.10, -0.12), (sg * 0.21, -0.055), (sg * 0.30, -0.02)])
        G.tube(md, _mask_frame(0.051)(seam, np.zeros(len(seam))), 0.004, nseg=6, mat=DARK)
    if infected:                                           # the Virus eating the top corner
        for k in range(13):
            y = 0.19 + rs.uniform(-0.07, 0.11)
            z = 0.30 + rs.uniform(-0.09, 0.11)
            s = rs.uniform(0.03, 0.075)
            p = _mask_frame(0.06 + rs.uniform(-0.01, 0.03))(np.array([[y, z]]), np.zeros(1))[0]
            G.box(md, p, (s, s, s), mat=VGL if k % 5 == 0 else VOX, bevel=s * 0.1, R=_rand_R(rs, 0.25))
        y, z, px = 0.215, 0.21, 0.02
        for k in range(9):                                 # stepped crack toward the eye and cheek
            p = _mask_frame(0.052)(np.array([[y, z]]), np.zeros(1))[0]
            G.box(md, p, (0.012, px, px), mat=VGL if k % 3 == 0 else VOX, bevel=0.002)
            if k % 3 == 1:
                y += px
            else:
                z -= px
    me = md.to_mesh(name, mats, sharp_angle=35.0)
    return me, eye_mat


def _eye_mesh(name, sgn, seed):
    """One red eye: black backing, glowing slanted iris, hot core, a pixel trail off the outer tip."""
    rs = G.rng(seed)
    md = G.MeshData()
    shp = np.array([(-0.125, -0.06), (0.03, -0.052), (0.135, 0.04), (0.05, 0.075), (-0.055, 0.022)])

    def out(k, dz=0.0):
        return _ccw([(sgn * s * k, z * k + dz) for s, z in shp])
    fr = lambda h0: (lambda xy, h: np.column_stack([h0 + h, xy[:, 0], xy[:, 1]]))
    G.plate(md, out(1.28, 0.004), 0.03, bevel=0.01, mat=0, frame=fr(-0.03))
    G.plate(md, out(1.0), 0.022, bevel=0.007, mat=1, frame=fr(0.0))
    G.plate(md, out(0.48, -0.004), 0.012, bevel=0.004, mat=2, frame=fr(0.02))
    for k in range(4):
        s = 0.034 - 0.006 * k
        G.box(md, (rs.uniform(-0.01, 0.02), sgn * (0.175 + 0.05 * k), 0.065 + 0.03 * k + rs.uniform(-0.008, 0.008)),
              (s, s, s), mat=1 if k < 3 else 0, bevel=s * 0.12, R=G.euler_xyz(0, 0, rs.uniform(-0.3, 0.3)))
    mats = [m_flat("#07050a", 0.7, key="eyeback"), m_glow("#ff2a1c", 6.0, base="#7a0d08", key="red"),
            m_glow("#ffb070", 9.0, key="hot")]
    return md.to_mesh(name, mats, sharp_angle=35.0)


# ----------------------------------------------------------------------------- the Virus
class Virus:
    """Handle returned by build_virus().
    root (Empty: place / turn / scale), layers (rotating smoke + voxel layers), hood, trunk, mask, mask_eye_mat,
    veils [left, right], eyes [left, right], reveal (current value)."""

    def __init__(self, name):
        self.name = name
        self.root = None
        self.layers = []
        self.hood = None
        self.trunk = None
        self.head = None
        self.mask = None
        self.mask_eye_mat = None
        self.veils = []
        self.eyes = []
        self.reveal = 0.0
        self.tris = 0

    MASK_X = (0.185, 0.50)
    EYE_REST = (0.585, 0.20, 0.085)        # x, |y|, z relative to the hood centre
    EYE_OUT = (0.50, 0.17, 0.485)

    def set_reveal(self, r):
        """0 = the Virus (mask a glimpse behind the smoke), 1 = Proctor's mask pushed out and lit."""
        r = float(min(1.0, max(0.0, r)))
        e = r * r * (3 - 2 * r)
        self.reveal = r
        self.root["reveal"] = r
        self.mask.location = (self.MASK_X[0] + (self.MASK_X[1] - self.MASK_X[0]) * e, 0.0, -0.02)
        self.mask.rotation_euler = (0.0, 0.10 * (1 - e), 0.0)
        s = 0.86 + 0.14 * e
        self.mask.scale = (s, s, s)
        for sg, v in zip((1.0, -1.0), self.veils):
            v.rotation_euler = (0.0, 0.0, sg * 1.30 * e)
            k = 1.0 - 0.45 * e
            v.scale = (k, k, k)
        a, b = self.EYE_REST, self.EYE_OUT
        for sg, o in zip((1.0, -1.0), self.eyes):
            o.location = (a[0] + (b[0] - a[0]) * e, sg * (a[1] + (b[1] - a[1]) * e), a[2] + (b[2] - a[2]) * e)
            k = 1.0 - 0.36 * e
            o.scale = (k, k, k)
            o.rotation_euler = (sg * 0.12 * e, -0.30 * e, 0.0)
        bs = self.mask_eye_mat.node_tree.nodes["Principled BSDF"]
        bs.inputs["Emission Strength"].default_value = 0.8 + 4.2 * e
        return self

    def key_reveal(self, frame):
        for o in [self.mask] + self.veils + self.eyes:
            for p in ("location", "rotation_euler", "scale"):
                o.keyframe_insert(p, frame=frame)
        self.mask_eye_mat.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].keyframe_insert(
            "default_value", frame=frame)


def build_virus(name="Virus", location=(0, 0, 0), heading=0.0, scale=1.0, reveal=0.0, seed=7, animate=True,
                speed=1.0):
    """Build the Virus and return its handle.  animate=True adds frame drivers (swirl, bob); speed scales them."""
    global _LAST
    rs = G.rng(seed)
    v = Virus(name)
    v.root = _obj(name, None, None, location)
    v.root.rotation_euler = (0, 0, heading)
    v.root.scale = (scale,) * 3
    v.root.empty_display_size = 0.4
    smk = [m_smoke("#07050b", "#2c1854", "#8a55d8", 0.28, key="a"), m_smoke("#0c0816", "#40247a", "#a070f0", 0.36, key="b"),
           m_smoke("#050408", "#1b102e", "#6a40b0", 0.20, key="c")]
    vox = [m_flat("#0d0a12", 0.55, key="vblack"), m_flat("#4a2a80", 0.55, wear=0.2, key="vpurple"),
           m_glow("#7f35ee", 1.05, base="#5a2ab0", key="violet")]
    smk_vox = smk + vox

    def layer(tag, md, mats, rate, phase=0.0, z=0.0):
        me = md.to_mesh(name + "_" + tag, mats, sharp_angle=40.0)
        o = _obj(name + "_" + tag, me, v.root, (0, 0, z))
        o.rotation_euler = (0, 0, phase)
        if animate:
            _drv(o, "rotation_euler", 2, "%.4f+frame*%.4f" % (phase, rate * speed))
        v.layers.append(o)
        v.tris += md.tri_count()
        return o

    # tail: thin fast arms that touch the ground
    md = G.MeshData()
    for k in range(4):
        P = _helix(0.03, rs.uniform(0.7, 0.9), k * TAU / 4 + rs.uniform(-0.3, 0.3), 1.0, funnel_r, 0.95, wob=0.1)
        _arm(md, P, 0.075, rs, mat=k % 2, shape="tip0", crust=3)
    layer("tail", md, smk_vox, 0.17)
    # body of the funnel
    md = G.MeshData()
    for k in range(6):
        P = _helix(rs.uniform(0.35, 0.7), rs.uniform(1.3, 1.5), k * TAU / 6 + rs.uniform(-0.25, 0.25), 0.85, funnel_r,
                   0.86, wob=0.08, ph=rs.uniform(0, TAU))
        _arm(md, P, 0.15, rs, mat=(k % 3), nseg=14, crust=5)
    layer("funnel", md, smk_vox, 0.105)
    # collar: fat arms under the hood, like a ruff
    md = G.MeshData()
    for k in range(7):
        P = _helix(1.02 + 0.07 * (k % 3), 1.52 + 0.04 * (k % 2), k * TAU / 7, 0.62,
                   lambda z: 0.66 + 0.30 * (z - 1.0), 1.0, wob=0.07, ph=k)
        _arm(md, P, 0.135 + 0.02 * (k % 2), rs, mat=(k + 1) % 3, nseg=14, crust=4)
    layer("collar", md, smk_vox, 0.065)
    # crown: arms that wind up into a curl above the hood
    md = G.MeshData()
    for k in range(3):
        P = _helix(2.47, 2.86 + 0.06 * k, k * TAU / 3, 1.15,
                   lambda z: 0.035 + 0.44 * np.clip(1.0 - (z - 2.47) / 0.42, 0, 1) ** 0.8, 1.0)
        _arm(md, P, 0.16, rs, mat=k % 3, nseg=14, shape="root", crust=3)
    layer("crown", md, smk_vox, 0.085)
    # voxel streams
    md = G.MeshData()
    _voxels(md, rs, 46, (0.08, 1.45), (1.05, 1.45), (0.035, 0.13), rfun=funnel_r)
    layer("vox_in", md, vox, 0.075)
    md = G.MeshData()
    _voxels(md, rs, 34, (0.5, 2.9), (1.02, 1.35), (0.03, 0.10), rfun=lambda z: 0.95 - 0.35 * max(0.0, z - 2.2),
            skip=(1.5, 2.3))
    layer("vox_mid", md, vox, 0.045, 1.0)
    md = G.MeshData()
    _voxels(md, rs, 22, (0.9, 3.0), (1.35, 1.9), (0.03, 0.085), rfun=lambda z: 0.9 - 0.3 * max(0.0, z - 2.2))
    layer("vox_out", md, vox, -0.022, 2.0)
    # ground puddle of cubes (static)
    md = G.MeshData()
    for k in range(20):
        a, r = rs.uniform(0, TAU), 0.10 + 0.50 * rs.rand() ** 1.3
        s = rs.uniform(0.05, 0.13) * (1.0 - 0.5 * r)
        G.box(md, (r * math.cos(a), r * math.sin(a), s * 0.25), (s, s, s * 0.5), mat=int(rs.choice([0, 0, 1, 2])),
              bevel=s * 0.08, R=G.euler_xyz(0, 0, rs.uniform(0, 1.5)))
    _obj(name + "_puddle", md.to_mesh(name + "_puddle", vox, sharp_angle=40.0), v.root)
    v.tris += md.tri_count()

    # trunk (static) so the funnel is never hollow
    md = G.MeshData()
    z = np.linspace(0.02, 1.42, 30)
    P = np.stack([0.05 * np.sin(z * 3.1), 0.05 * np.cos(z * 2.3), z], 1)
    rad = (0.03 + 0.50 * (z / 1.42) ** 1.5) * (1.0 + 0.10 * np.sin(z * 13.0))
    G.tube(md, P, rad, nseg=20, mat=2)
    v.trunk = _obj(name + "_trunk", md.to_mesh(name + "_trunk", smk, sharp_angle=None), v.root)

    # head group: hood, mask, veils, eyes (bobs gently)
    v.head = _obj(name + "_head", None, v.root, tuple(HOOD_C))
    v.head.empty_display_size = 0.2
    if animate:
        _drv(v.head, "location", 2, "%.3f+0.035*sin(frame*%.4f)" % (HOOD_C[2], 0.09 * speed))
    md = G.MeshData()
    G.ellipsoid(md, (0, 0, 0), (0.64, 0.70, 0.74), nu=64, nv=36, mat=0, deform=_hood_deform)
    G.ellipsoid(md, (0.14, 0, 0), (0.06, 0.50, 0.55), nu=24, nv=10, mat=3)      # the void in the hollow
    for k in range(7):                                      # wisps licking back off the hood
        a0 = rs.uniform(1.6, TAU - 1.6)
        el = rs.uniform(-0.5, 0.9)
        d = np.array([math.cos(el) * math.cos(a0), math.cos(el) * math.sin(a0), math.sin(el)])
        t = np.linspace(0, 1, 14)
        sw = np.cross(d, [0, 0, 1.0])
        P = d * (0.5 + 0.40 * np.sin(t * 2.2))[:, None] * np.array([0.64, 0.70, 0.74]) / 0.7 \
            + sw * (0.50 * t ** 1.8)[:, None] + np.array([0, 0, 1.0]) * (0.22 * t ** 2)[:, None]
        _arm(md, P, 0.15, rs, mat=1 + k % 2, shape="root", nseg=12)
    hr = np.array([0.64, 0.70, 0.74])
    for k in range(6):                                      # bands of smoke wound round the hood
        a = np.linspace(0, 1, 26)
        az = 1.15 + (k % 2) * 0.25 + a * (TAU - 2.3 - (k % 2) * 0.5)
        el = -0.75 + 0.30 * k + 0.35 * a
        D = np.stack([np.cos(el) * np.cos(az), np.cos(el) * np.sin(az), np.sin(el)], 1)
        _arm(md, _hood_deform(D) * hr * 1.03, 0.085, rs, mat=1 if k % 2 else 0, shape="mid", nseg=10)
    v.hood = _obj(name + "_hood", md.to_mesh(name + "_hood", smk + [m_flat("#030205", 0.9, key="void")],
                                              sharp_angle=None), v.head)
    v.tris += md.tri_count()

    me, v.mask_eye_mat = build_mask_mesh(name + "_mask", seed=seed)
    v.mask = _obj(name + "_mask", me, v.head)

    for sg in (1.0, -1.0):                                  # curtains of smoke in front of the mask
        md = G.MeshData()
        zs = (-0.33, -0.13, 0.10, 0.31) if sg > 0 else (-0.24, -0.02, 0.21, 0.40)
        for k, dz in enumerate(zs):
            a = np.linspace(sg * 1.35, -sg * rs.uniform(0.25, 0.5), 22)
            rr = 0.47 + 0.03 * np.sin(np.linspace(0, 3, 22) + k)
            P = np.stack([rr * np.cos(a), rr * np.sin(a) * 1.05, dz + 0.05 * np.sin(np.linspace(0, 2.5, 22) + k * 1.7)], 1)
            _arm(md, P, 0.074, rs, mat=(k + (sg > 0)) % 3, nseg=10, shape="root")
        for k in range(7):
            a = sg * rs.uniform(0.05, 0.75)
            s = rs.uniform(0.025, 0.06)
            G.box(md, (0.53 * math.cos(a), 0.53 * math.sin(a), rs.uniform(-0.38, 0.34)), (s, s, s),
                  mat=3 + int(rs.rand() < 0.3), bevel=s * 0.1, R=_rand_R(rs, 0.6))
        o = _obj(name + "_veil" + ("L" if sg > 0 else "R"), md.to_mesh(name + "_veil", smk + [vox[0], vox[2]],
                                                                      sharp_angle=40.0), v.head)
        v.veils.append(o)
        v.tris += md.tri_count()
        e = _obj(name + "_eye" + ("L" if sg > 0 else "R"), _eye_mesh(name + "_eye", sg, seed + int(sg)), v.head)
        v.eyes.append(e)
    v.set_reveal(reveal)
    _LAST = v
    return v


def set_reveal(r, virus=None):
    """Reveal Proctor's mask: 0 hidden (a glimpse), 1 fully out.  virus defaults to the last one built."""
    return (virus or _LAST).set_reveal(r)


# ----------------------------------------------------------------------------- gim treatments
def _resolve(g):
    """Accept a gims.model.Gim handle, a dict ({'root','body','feet','eyes'}) or a root object."""
    def kids(o):
        return list(o.children_recursive) if o is not None else []
    if isinstance(g, dict):
        root = g.get("root") or g.get("body")
        body, feet, eyes = g.get("body_obj") or g.get("body"), list(g.get("feet") or []), g.get("eyes")
    elif isinstance(g, bpy.types.Object):
        root, body, feet, eyes = g, None, [], None
    else:
        root, body, feet, eyes = g.root, getattr(g, "body_obj", None), list(getattr(g, "feet", [])), getattr(g, "eyes", None)
    if body is None or body.type != "MESH":
        cand = [o for o in kids(body if body is not None else root) if o.type == "MESH" and o.name.endswith("_body")]
        cand = cand or [o for o in kids(root) if o.type == "MESH" and "body" in o.name.lower()]
        body = cand[0]
    if not feet:
        feet = [o for o in kids(root) if o.type == "MESH" and "foot" in o.name.lower()]
    if eyes is None:
        ey = [o for o in kids(root) if o.type == "MESH" and "eye" in o.name.lower()]
        eyes = ey[0] if ey else None
    return root, body, feet, ([eyes] if isinstance(eyes, bpy.types.Object) else list(eyes or []))


def _own_mat(o, mat, slots=None):
    """Object-level material, so gims that share the mesh datablock are not touched."""
    if len(o.material_slots) == 0:
        o.data.materials.append(None)
    for i, sl in enumerate(o.material_slots):
        if slots is None or i in slots:
            sl.link = "OBJECT"
            sl.material = mat


class _Body:
    """Ray-projects onto a gim body (object-local space)."""

    def __init__(self, body):
        me = body.data
        V = np.empty(len(me.vertices) * 3, dtype=np.float32)
        me.vertices.foreach_get("co", V)
        V = V.reshape(-1, 3)
        self.lo, self.hi = V.min(0).astype(float), V.max(0).astype(float)
        self.c = (self.lo + self.hi) * 0.5
        self.half = (self.hi - self.lo) * 0.5
        self.bvh = BVHTree.FromPolygons([tuple(v) for v in V.tolist()], [tuple(p.vertices) for p in me.polygons])

    def hit_dir(self, d):
        d = Vector(d).normalized()
        o = Vector(self.c) + d * 5.0
        loc, nrm, _, _ = self.bvh.ray_cast(o, -d)
        if loc is None:
            return self.c + np.array(d) * self.half.max(), np.array(d)
        return np.array(loc), np.array(nrm)

    def at(self, az, el):
        return self.hit_dir((math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)))

    def near(self, p):
        return self.hit_dir(np.asarray(p) - self.c)

    @staticmethod
    def frame(n):
        t = np.cross([0, 0, 1.0], n)
        t = t / max(np.linalg.norm(t), 1e-6)
        return t, np.cross(n, t)


_FLICK = "(fmod(abs(sin(floor(frame/%d)*12.9898+%.2f)*43758.5453),1.0)>%.2f)*1.0"


def fog_gim(g, seed=3, bits=30, animate=True, eye_color="#8a3cf2", eye_strength=1.25, speed=1.0):
    """Dress an existing gim as one of the Fogged: grey drained skin with a purple stain creeping up from
    the feet, dull purple eyes, purple voxel bits drifting round it and a thin stream of them being drawn
    up off the top of its head.  Returns the list of objects it added (children of the body)."""
    root, body, feet, eyes = _resolve(g)
    rs = G.rng(seed)
    B = _Body(body)
    _own_mat(body, m_gim_fog(B.lo[2] - 0.15, B.hi[2]), slots=(0,))
    for f in feet:
        _own_mat(f, m_flat("#5e5674", 0.72, wear=0.15, key="fogfoot"), slots=(0,))
    for e in eyes:
        _own_mat(e, MT.glow_eye(eye_color, eye_strength, 0.35))
    mats = [m_glow("#7f35ee", 1.0, base="#5a2ab0", key="fogbit"), m_flat("#3d2c66", 0.6, wear=0.2, key="fogbit2"),
            m_ghost("#8c86a6", 0.55, 0.15)]
    out = []
    hw = float(max(B.half[0], B.half[1]))
    for li, (n, rate) in enumerate(((bits // 2, 0.035), (bits - bits // 2, -0.022))):
        md = G.MeshData()
        for k in range(n):
            a = rs.uniform(0, TAU)
            el = rs.uniform(-0.5, 1.15)
            if abs(math.atan2(math.sin(a), math.cos(a))) < 0.7 and abs(el) < 0.5:
                el += 0.75                                   # keep the face readable
            S, N = B.at(a, el)
            s = 0.022 + 0.05 * rs.rand() ** 1.6
            G.box(md, S + N * (0.05 + 0.20 * rs.rand() + s), (s, s, s), R=_rand_R(rs, 0.5),
                  mat=int(rs.choice([0, 0, 1, 2])), bevel=s * 0.1)
        o = _obj(root.name + "_fogbits%d" % li, md.to_mesh("fogbits", mats, sharp_angle=40.0), body)
        if animate:
            _drv(o, "rotation_euler", 2, "frame*%.4f" % (rate * speed))
            _drv(o, "location", 2, "%.3f*sin(frame*%.3f+%d)" % (0.02, 0.08 * speed, li * 2))
        out.append(o)
    # the stream drawn off the top of the head: a loose rising spiral, cubes shrinking as they go
    md = G.MeshData()
    top = B.hi[2]
    for k in range(11):
        t = k / 10.0
        a = 2.4 * t * TAU * 0.5 + 0.6
        r = 0.05 + 0.10 * math.sin(t * math.pi)
        s = 0.06 * (1.0 - 0.72 * t)
        G.box(md, (B.c[0] + r * math.cos(a), B.c[1] + r * math.sin(a), top + 0.05 + 0.50 * t ** 1.2), (s, s, s),
              R=_rand_R(rs, 0.5), mat=0 if k % 3 else 1, bevel=s * 0.1)
    o = _obj(root.name + "_fogdrain", md.to_mesh("fogdrain", mats, sharp_angle=40.0), body)
    if animate:
        _drv(o, "rotation_euler", 2, "frame*%.4f" % (0.06 * speed))
        _drv(o, "location", 2, "0.025*sin(frame*%.3f)" % (0.11 * speed))
    out.append(o)
    return out


def glitch_gim(g, seed=5, animate=True, cyan="#35e6f2", magenta="#f04ad8", strength=2.2, eye_strength=4.0):
    """Dress an existing gim as Glitch: matte black skin, cyan glowing eyes, stepped pixel cracks that sit
    on the body and splinters that stick out of them and float off it, cyan and magenta.  The cracks and
    shards are split into groups that flicker on the scene frame (drivers).  Returns the added objects."""
    root, body, feet, eyes = _resolve(g)
    rs = G.rng(seed)
    B = _Body(body)
    _own_mat(body, m_gim_black(), slots=(0,))
    for f in feet:
        _own_mat(f, m_gim_black(), slots=(0,))
    for e in eyes:
        _own_mat(e, MT.glow_eye(cyan, eye_strength))
    mats = [m_glow(cyan, strength, key="gcy"), m_glow(magenta, strength, key="gmg"), m_gim_black(),
            m_glow("#eaffff", strength * 1.4, key="gwhite")]
    NG_ = 4
    mds = [G.MeshData() for _ in range(NG_)]
    px = 0.030
    zones = [(-1.05, 0.55, 30), (1.0, 0.50, 22), (-1.25, -0.30, 26), (1.3, -0.35, 16), (2.6, 0.25, 20),
             (-2.5, -0.05, 18), (0.15, 0.95, 14), (3.1, 0.8, 12), (0.75, -0.55, 8), (-0.6, -0.6, 7)]
    for zi, (az, el, n) in enumerate(zones):
        S0, N0 = B.at(az + rs.normal(0, 0.08), el + rs.normal(0, 0.05))
        T0, B0 = B.frame(N0)
        cells = {}
        for arm in range(3 + n // 10):                       # stepped cracks walking out of the zone
            i = j = 0
            di, dj = ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, 1))[rs.randint(6)]
            col = (zi + arm) % 2
            for k in range(3 + rs.randint(n // 3 + 2)):
                cells.setdefault((i, j), (col, 1 + (arm % (NG_ - 1)) if arm else 0))
                if rs.rand() < 0.35:
                    i, j = (i + (dj or 1), j) if rs.rand() < 0.5 else (i, j + (di or 1))
                    cells.setdefault((i, j), (col, 0))
                i, j = i + di, j + dj
        for (i, j), (col, grp) in cells.items():
            S, N = B.near(S0 + T0 * (i * px) + B0 * (j * px))
            if S[0] > B.c[0] and abs(S[1] - B.c[1]) < B.half[1] * 0.62 and abs(S[2] - B.c[2]) < B.half[2] * 0.42:
                continue                                     # leave the face (eyes) clean
            T, Bn = B.frame(N)
            G.box(mds[grp], S + N * 0.004, (px * 0.94, px * 0.94, 0.014), R=np.stack([T, Bn, N], 1),
                  mat=3 if (i, j) == (0, 0) else col, bevel=0.003)
        for k in range(2 + n // 7):                          # splinters: thin angular plates
            S, N = B.near(S0 + T0 * rs.normal(0, 2.5 * px) + B0 * rs.normal(0, 2.5 * px))
            if S[0] > B.c[0] and abs(S[1] - B.c[1]) < B.half[1] * 0.62 and abs(S[2] - B.c[2]) < B.half[2] * 0.42:
                continue
            T, Bn = B.frame(N)
            L, W = rs.uniform(0.07, 0.17), rs.uniform(0.025, 0.06)
            tri = _ccw([(0, -W / 2), (L, rs.uniform(-W, W) * 0.4), (L * rs.uniform(0.2, 0.5), W / 2), (0, W / 2 * 0.6)])
            fl = k % 3 == 2                                  # every third one has broken free
            lift = rs.uniform(0.09, 0.26) if fl else -0.01
            ax = N * math.cos(0.55) + (T * rs.normal() + Bn * rs.normal()) * 0.5
            ax = ax / np.linalg.norm(ax)
            sd = np.cross(ax, T + 0.3 * Bn)
            sd = sd / np.linalg.norm(sd)
            up = np.cross(ax, sd)
            org = S + N * lift
            G.plate(mds[1 + rs.randint(NG_ - 1)], tri, 0.012, bevel=0.003, mat=2 if k % 4 == 3 else (zi + k) % 2,
                    frame=lambda xy, h, o=org, a=ax, s=sd, u=up: o + xy[:, :1] * a + xy[:, 1:2] * s + (h - 0.006)[:, None] * u)
    out = []
    for gi, md in enumerate(mds):
        o = _obj(root.name + "_glitch%d" % gi, md.to_mesh("glitch%d" % gi, mats, sharp_angle=35.0), body)
        if animate and gi:
            for ax in range(3):
                _drv(o, "scale", ax, _FLICK % (2 + gi, 1.7 * gi + seed, 0.18 + 0.12 * gi))
            if gi == NG_ - 1:                                # one group also tears sideways for a frame
                _drv(o, "location", 1, "(fmod(abs(sin(floor(frame/3)*7.31+%d)*9173.13),1.0)>0.8)*0.035" % seed)
        out.append(o)
    return out
