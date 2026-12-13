"""Gimkit movie cast: materials, primitives, gim accessories, the named gims, 39 themed extras, humans."""
import bpy, bmesh, math, random, sys, os
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gk_assets as gk
gk.gim_template()

def lin(c): return tuple(x ** 2.2 for x in c)
MATS = {}
def mat(rgb, rough=0.6, emit=0.0, coat=0.0):
    k = (rgb, rough, emit, coat)
    if k in MATS: return MATS[k]
    m = bpy.data.materials.new("m%d" % len(MATS)); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]; c = (*lin(rgb), 1)
    b.inputs["Base Color"].default_value = c; b.inputs["Roughness"].default_value = rough
    rough = max(rough, 0.45) if not emit else rough
    b.inputs["Roughness"].default_value = rough
    if False: b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = 0.12
    if emit: b.inputs["Emission Color"].default_value = c; b.inputs["Emission Strength"].default_value = emit
    MATS[k] = m; return m
BLACK = mat((0.03, 0.03, 0.04), 0.5)

_TPL = {}
def _torus(minor, M, m=12):
    vs = []; fs = []
    for i in range(M):
        a = 2 * math.pi * i / M
        for j in range(m):
            b = 2 * math.pi * j / m; r = 1 + minor * math.cos(b); vs.append((r * math.cos(a), r * math.sin(a), minor * math.sin(b)))
    for i in range(M):
        for j in range(m): fs.append((i * m + j, ((i + 1) % M) * m + j, ((i + 1) % M) * m + (j + 1) % m, i * m + (j + 1) % m))
    me = bpy.data.meshes.new("torus"); me.from_pydata(vs, [], fs); me.update(); return me
def prim(kind, sc, loc=(0, 0, 0), m=None, parent=None, rot=(0, 0, 0), smooth=False, segs=None,
         piv=None, minor=0.25, subsurf=0, bevel=None):
    roof = kind == "cone" and segs == 4
    key = (kind if kind != "ico" else "sphere", roof, 5 if segs == 5 else 0)
    if kind == "torus": me = _torus(minor, 5 if segs == 5 else 48)
    else:
        if key not in _TPL:
            bm = bmesh.new()
            if key[0] == "sphere": bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=1)
            elif kind == "cube": bmesh.ops.create_cube(bm, size=2)
            elif kind == "cyl": bmesh.ops.create_cone(bm, cap_ends=True, segments=32, radius1=1, radius2=1, depth=2)
            else: bmesh.ops.create_cone(bm, cap_ends=True, segments=4 if roof else 32, radius1=1, radius2=0, depth=2)
            t = bpy.data.meshes.new("tpl_" + kind); bm.to_mesh(t); bm.free(); _TPL[key] = t
        me = _TPL[key].copy()
    o = bpy.data.objects.new(kind.capitalize(), me); bpy.context.scene.collection.objects.link(o)
    o.data.transform(Matrix.Diagonal((*sc, 1)))
    if piv: o.data.transform(Matrix.Translation(piv))
    o.parent = parent; o.location = loc; o.rotation_euler = rot
    if m: o.data.materials.append(m)
    if kind == "cube" or roof:
        w = bevel if bevel is not None else min(0.04, min(sc) * 0.3)
        if w > 0:
            bv = o.modifiers.new("bev", "BEVEL"); bv.width = w; bv.segments = 2
    elif kind in ("cyl", "cone"):
        o.data.shade_smooth()
        ed = o.modifiers.new("es", "EDGE_SPLIT"); ed.split_angle = math.radians(50)
    else:
        o.data.shade_smooth()
    return o
def empty(name, loc):
    e = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(e); e.location = loc; return e

# ---------------------------------------------------------------- gims (smooth vinyl toy)
def gim(name, col, x0, y, acc=(), eye=None, brows=False, sc=1.0, foot=None):
    c = gk.make_gim(name, col, x0, y, eye=eye, foot=foot, sc=sc)
    global EYES; EYES = c["eyes"]; body = c["body"]
    if brows:
        for e in EYES: prim("cube", (0.02, 0.075, 0.018), (e.x + 0.02, e.y, e.z + 0.13), BLACK, body, rot=(math.copysign(0.45, e.y), 0, 0))
    c["hl"] = [prim("sphere", (0.008, 0.016, 0.022), (e.x + 0.012, e.y - 0.018, e.z + 0.045), mat((1, 1, 1), 0.2, emit=2), body) for e in EYES]
    c["eyeobj"] = [o for o in body.children if o.name.endswith("_eyes")][0]
    for a in acc: a(body)
    return c
EYES = []

def A(fn, *a): return lambda b: fn(b, *a)
def cap(b, c, back=False):
    prim("sphere", (0.325, 0.385, 0.2), (0, 0, 0.225), mat(c, 0.7), b, smooth=True)
    prim("sphere", (0.03, 0.03, 0.02), (0, 0, 0.425), mat(c, 0.7), b, smooth=True)
    prim("sphere", (0.17, 0.2, 0.022), (-0.36 if back else 0.36, 0, 0.27), mat(c, 0.7), b, smooth=True, rot=(0, -0.25 if back else 0.25, 0))
def toque(b):
    w = mat((0.97, 0.97, 0.95), 0.7); prim("cyl", (0.22, 0.22, 0.1), (0, 0, 0.42), w, b, segs=24, smooth=True)
    prim("sphere", (0.3, 0.3, 0.17), (0, 0, 0.58), w, b, smooth=True)
def tophat(b):
    k = mat((0.08, 0.08, 0.09), 0.4); prim("cyl", (0.12, 0.12, 0.12), (0, 0, 0.5), k, b, segs=24, smooth=True)
    prim("cyl", (0.2, 0.2, 0.012), (0, 0, 0.39), k, b, segs=24)
def band(b, c, z=0.2, minor=0.1):
    f = math.sqrt(max(0.05, 1 - (z / 0.38) ** 2))
    prim("torus", (0.44 * f + 0.01, 0.526 * f + 0.01, 1), (0, 0, z), mat(c, 0.75), b, minor=0.62 * minor / (0.47 * f), smooth=True)
def glasses(b, c=(0.75, 0.6, 0.25), star=False):
    for e in EYES:
        prim("torus", (0.1, 0.1, 0.1), (e.x + 0.03, e.y, e.z), mat(c, 0.3), b, rot=(0, math.pi / 2, 0),
             minor=0.16, segs=5 if star else 20, smooth=True)
    prim("cyl", (0.008, 0.008, abs(EYES[0].y) - 0.08), (EYES[0].x + 0.03, 0, EYES[0].z + 0.02), mat(c, 0.3), b, rot=(math.pi / 2, 0, 0))
def bowtie(b, c):
    for s in (-1, 1): prim("cone", (0.06, 0.05, 0.07), (0.35, s * 0.06, -0.24), mat(c, 0.5), b, rot=(-s * math.pi / 2, 0, 0))
def mustache(b):
    for s in (-1, 1): prim("sphere", (0.03, 0.08, 0.03), (0.44, s * 0.07, -0.2), mat((0.3, 0.17, 0.08), 0.6), b, rot=(s * 0.3, 0, 0), smooth=True)
def apron(b, c):
    band(b, c, -0.27, 0.07)
    prim("cube", (0.015, 0.11, 0.05), (0.4, 0, -0.27), mat(tuple(v * 1.25 for v in c), 0.8), b, bevel=0.01) if False else prim("sphere", (0.03, 0.11, 0.05), (0.385, 0, -0.27), mat(tuple(min(1, v * 1.3) for v in c), 0.8), b, smooth=True)
def medal(b):
    prim("cyl", (0.06, 0.06, 0.01), (0.38, 0, -0.22), mat((1, 0.78, 0.2), 0.25), b, rot=(0, math.pi / 2, 0), segs=16)
def bun(b):
    prim("sphere", (0.14, 0.14, 0.11), (-0.05, 0, 0.42), mat((0.95, 0.95, 0.95), 0.8), b, smooth=True)
def cape(b, c):
    prim("cube", (0.02, 0.34, 0.26), (-0.4, 0, -0.05), mat(c, 0.6), b, rot=(0, -0.25, 0))
def headset(b):
    k = mat((0.12, 0.12, 0.14), 0.4); prim("torus", (0.36, 0.545, 0.5), (0, 0, 0.06), k, b, rot=(0, math.pi / 2, 0), minor=0.05, smooth=True)
    prim("sphere", (0.07, 0.035, 0.08), (0, 0.55, 0.0), k, b, smooth=True)
    prim("cyl", (0.008, 0.008, 0.13), (0.14, 0.53, -0.1), k, b, rot=(0, math.pi / 2.6, 0)); prim("sphere", (0.025,) * 3, (0.27, 0.53, -0.16), k, b)
def headphones(b, c):
    k = mat(c, 0.4); prim("torus", (0.36, 0.545, 0.5), (0, 0, 0.06), k, b, rot=(0, math.pi / 2, 0), minor=0.06, smooth=True)
    for s in (-1, 1): prim("sphere", (0.1, 0.05, 0.12), (0, s * 0.55, 0.0), k, b, smooth=True)
def hood(b, c):
    prim("sphere", (0.2, 0.42, 0.26), (-0.3, 0, -0.02), mat(c, 0.8), b, smooth=True)
def hair_tufts(b, c):
    for i, (y, t) in enumerate(((-0.1, 0.4), (0.05, -0.2), (0.15, 0.3))):
        prim("cone", (0.07, 0.07, 0.11), (0.05, y, 0.42), mat(c, 0.7), b, rot=(t, 0.4, 0), smooth=True)
def hair_cap(b, c):
    prim("sphere", (0.38, 0.46, 0.14), (-0.02, 0, 0.29), mat(c, 0.6), b, smooth=True)
    prim("cube", (0.06, 0.18, 0.03), (0.28, -0.12, 0.32), mat(c, 0.6), b, rot=(0.3, 0.3, 0))   # side-swept fringe
def ponytail(b, c):
    h = mat(c, 0.6); prim("sphere", (0.36, 0.44, 0.12), (-0.03, 0, 0.3), h, b, smooth=True)
    prim("sphere", (0.07, 0.07, 0.07), (-0.36, 0, 0.32), h, b, smooth=True)
    prim("cone", (0.09, 0.09, 0.2), (-0.47, 0, 0.18), h, b, rot=(0, -0.6, 0), smooth=True)
def toolbelt(b):
    band(b, (0.45, 0.28, 0.13), z=-0.12, minor=0.04)
    prim("cube", (0.04, 0.06, 0.05), (0.35, 0.2, -0.16), mat((0.45, 0.28, 0.13), 0.7), b)
def visor(b, c):
    band(b, c, z=0.22, minor=0.05); prim("cyl", (0.2, 0.22, 0.012), (0.32, 0, 0.24), mat(c, 0.5), b, segs=16)
def cubes_around(b, c, n=7, emit=2.0):
    for i in range(n):
        a = i * 2.4; prim("cube", (0.04,) * 3, (0.35 * math.cos(a), 0.55 * math.sin(a), 0.1 + 0.25 * math.sin(i)),
                          mat(c, 0.4, emit=emit), b, rot=(i, i * 0.5, 0))


# ---------------------------------------------------------------- more accessories (for the extras)
TOP = 0.38
def antenna(b, c=(0.9, 0.2, 0.2), y=0.0, h=0.22):
    prim("cyl", (0.012, 0.012, h / 2), (0, y, TOP + h / 2 - 0.03), mat((0.25, 0.25, 0.28), 0.4), b)
    prim("sphere", (0.045,) * 3, (0, y, TOP + h), mat(c, 0.3, emit=1.5), b)
def bug_antennae(b, c=(0.1, 0.1, 0.1)):
    for s in (-1, 1):
        prim("cyl", (0.01, 0.01, 0.13), (0.12, s * 0.12, TOP + 0.08), mat(c, 0.4), b, rot=(-s * 0.35, 0.4, 0))
        prim("sphere", (0.035,) * 3, (0.17, s * 0.165, TOP + 0.2), mat(c, 0.4), b)
def ears(b, c, kind="cat", inner=(1.0, 0.7, 0.75)):
    for s in (-1, 1):
        if kind == "cat":
            e = prim("cone", (0.11, 0.1, 0.13), (0, s * 0.26, TOP - 0.02), mat(c, 0.35, coat=0.5), b, rot=(-s * 0.3, 0, 0))
            prim("cone", (0.06, 0.055, 0.08), (0.045, 0, -0.01), mat(inner, 0.5), e)
        elif kind == "bunny":
            e = prim("sphere", (0.06, 0.08, 0.24), (-0.02, s * 0.17, TOP + 0.16), mat(c, 0.35, coat=0.5), b, rot=(-s * 0.15, 0, 0))
            prim("sphere", (0.02, 0.05, 0.18), (0.05, 0, 0), mat(inner, 0.5), e)
        elif kind == "dog":
            prim("sphere", (0.09, 0.05, 0.19), (0.02, s * 0.5, 0.12), mat(c, 0.5), b, rot=(s * 0.25, 0, 0))
        elif kind == "bear":
            e = prim("sphere", (0.09, 0.1, 0.09), (0, s * 0.3, TOP - 0.03), mat(c, 0.35, coat=0.5), b)
            prim("sphere", (0.05, 0.06, 0.05), (0.05, 0, 0), mat(inner, 0.5), e)
def horns(b, c=(0.95, 0.93, 0.85), big=False):
    for s in (-1, 1):
        prim("cone", (0.05, 0.05, 0.16 if big else 0.09), (0, s * (0.3 if big else 0.2), TOP + (0.02 if big else 0.02)), mat(c, 0.4), b, rot=(-s * (0.9 if big else 0.4), 0, 0))
def halo(b):
    prim("torus", (0.2, 0.2, 0.2), (0, 0, TOP + 0.16), mat((1.0, 0.85, 0.3), 0.3, emit=3), b, minor=0.12)
def crown(b, c=(1.0, 0.78, 0.2)):
    g = mat(c, 0.22); prim("cyl", (0.17, 0.17, 0.05), (0, 0, TOP + 0.02), g, b)
    for i in range(6):
        a = i * math.pi / 3; prim("cone", (0.045, 0.045, 0.07), (0.15 * math.cos(a), 0.15 * math.sin(a), TOP + 0.12), g, b)
def brim_hat(b, c, crown_h=0.14, brim=0.36, crown_r=0.2, band=None, tip=False):
    m = mat(c, 0.6); prim("cyl", (brim, brim, 0.012), (0, 0, TOP - 0.04), m, b)
    if tip: prim("cone", (crown_r, crown_r, crown_h), (0, 0, TOP - 0.04 + crown_h), m, b)
    else: prim("cyl", (crown_r, crown_r, crown_h / 2), (0, 0, TOP - 0.04 + crown_h / 2), m, b)
    if band: prim("cyl", (crown_r + 0.006, crown_r + 0.006, 0.02), (0, 0, TOP), mat(band, 0.5), b)
def party_hat(b, c, pom=(1, 1, 1)):
    prim("cone", (0.13, 0.13, 0.16), (0, 0, TOP + 0.12), mat(c, 0.5), b)
    prim("sphere", (0.04,) * 3, (0, 0, TOP + 0.29), mat(pom, 0.7), b)
def santa(b, c=(0.85, 0.12, 0.12)):
    prim("cyl", (0.24, 0.26, 0.04), (0, 0, TOP - 0.06), mat((0.97, 0.97, 0.97), 0.9), b)
    prim("cone", (0.22, 0.22, 0.16), (-0.03, 0, TOP + 0.08), mat(c, 0.6), b, rot=(0, -0.35, 0))
    prim("sphere", (0.05,) * 3, (-0.1, 0, TOP + 0.24), mat((0.97, 0.97, 0.97), 0.9), b)
def beanie(b, c, pom=None):
    prim("sphere", (0.33, 0.38, 0.16), (0, 0, TOP - 0.1), mat(c, 0.8), b)
    prim("torus", (0.32, 0.37, 0.5), (0, 0, TOP - 0.14), mat(tuple(v * 0.8 for v in c), 0.8), b, minor=0.1)
    if pom: prim("sphere", (0.06,) * 3, (0, 0, TOP + 0.08), mat(pom, 0.9), b)
def grad_cap(b, c=(0.08, 0.08, 0.1)):
    m = mat(c, 0.6); prim("cyl", (0.18, 0.2, 0.05), (0, 0, TOP - 0.02), m, b)
    prim("cube", (0.24, 0.24, 0.012), (0, 0, TOP + 0.04), m, b, rot=(0, 0, 0.6))
    prim("cyl", (0.008, 0.008, 0.07), (0.15, 0.17, TOP - 0.02), mat((1.0, 0.8, 0.2), 0.5), b)
def helmet(b, c, visor=None, plume=None):
    prim("sphere", (0.4, 0.47, 0.22), (-0.02, 0, TOP - 0.14), mat(c, 0.3, coat=0.6), b)
    if visor: prim("torus", (0.43, 0.5, 0.3), (0.0, 0, 0.06), mat(visor, 0.2, coat=1.0), b, minor=0.07)
    if plume: prim("sphere", (0.2, 0.03, 0.1), (-0.05, 0, TOP + 0.1), mat(plume, 0.6), b)
def ufo(b, c=(0.7, 0.72, 0.78)):
    prim("torus", (0.6, 0.66, 0.35), (0, 0, -0.02), mat(c, 0.25, coat=0.8), b, minor=0.1)
    for i in range(8):
        a = i * math.pi / 4; prim("sphere", (0.03,) * 3, (0.62 * math.cos(a), 0.68 * math.sin(a), -0.02), mat((0.4, 1.0, 0.6), 0.3, emit=3), b)
def petals(b, c, n=7, centre=(1.0, 0.8, 0.2)):
    for i in range(n):
        a = i * 2 * math.pi / n; prim("sphere", (0.09, 0.06, 0.02), (0.1 * math.cos(a), 0.1 * math.sin(a), TOP + 0.03), mat(c, 0.5), b, rot=(0, -0.3, a))
    prim("sphere", (0.06, 0.06, 0.04), (0, 0, TOP + 0.04), mat(centre, 0.6), b)
def sprout(b, c=(0.3, 0.7, 0.25)):
    prim("cyl", (0.012, 0.012, 0.06), (0, 0, TOP + 0.04), mat(c, 0.6), b)
    for s in (-1, 1): prim("sphere", (0.03, 0.09, 0.05), (0, s * 0.08, TOP + 0.12), mat(c, 0.5), b, rot=(s * 0.5, 0, 0))
def stem(b):
    prim("cyl", (0.04, 0.04, 0.06), (0, 0, TOP + 0.03), mat((0.3, 0.5, 0.2), 0.7), b, rot=(0, 0.25, 0))
def scoop(b, c=(1.0, 0.75, 0.8), cone_c=(0.85, 0.65, 0.4)):
    prim("sphere", (0.2, 0.2, 0.16), (0, 0, TOP + 0.06), mat(c, 0.5), b)
    prim("sphere", (0.05,) * 3, (0, 0, TOP + 0.23), mat((0.85, 0.1, 0.15), 0.3, coat=1), b)
    random.seed(5)
    for i in range(10):
        a = i * 0.63; prim("sphere", (0.02, 0.008, 0.008), (0.15 * math.cos(a), 0.15 * math.sin(a), TOP + 0.12 + 0.04 * (i % 2)), mat(random.choice([(1, 0.9, 0.2), (0.3, 0.7, 1), (0.5, 1, 0.5), (1, 0.4, 0.4)]), 0.5), b, rot=(0, 0, a * 3))
def mohawk(b, c):
    for i in range(6): prim("cone", (0.05, 0.03, 0.1), (0.22 - 0.09 * i, 0, TOP + 0.03 - 0.012 * i * i * 0.5), mat(c, 0.6), b, rot=(0, -0.2 - 0.1 * i, 0))
def afro(b, c):
    prim("sphere", (0.34, 0.42, 0.3), (-0.08, 0, TOP - 0.02), mat(c, 0.95), b)
def eyepatch(b):
    e = EYES[0]; prim("sphere", (0.02, 0.08, 0.1), (e.x + 0.01, e.y, e.z), BLACK, b)
    band(b, (0.05, 0.05, 0.05), z=e.z + 0.07, minor=0.015)
def monocle(b):
    e = EYES[1]; prim("torus", (0.1, 0.1, 0.1), (e.x + 0.03, e.y, e.z), mat((0.85, 0.7, 0.3), 0.3), b, rot=(0, math.pi / 2, 0), minor=0.13)
def goggles(b, c=(0.3, 0.3, 0.32), lens=(0.5, 0.8, 0.95)):
    for e in EYES:
        prim("torus", (0.11, 0.11, 0.11), (e.x + 0.03, e.y, e.z), mat(c, 0.4), b, rot=(0, math.pi / 2, 0), minor=0.22)
    band(b, c, z=EYES[0].z, minor=0.02)
def bolts(b):
    for s in (-1, 1): prim("cyl", (0.05, 0.05, 0.04), (0, s * 0.54, 0), mat((0.6, 0.62, 0.66), 0.3), b, rot=(math.pi / 2, 0, 0))
def backpack(b, c):
    prim("cube", (0.09, 0.2, 0.17), (-0.43, 0, 0.0), mat(c, 0.6), b)
def fin(b, c):
    prim("cone", (0.16, 0.025, 0.14), (-0.05, 0, TOP + 0.08), mat(c, 0.4), b, rot=(0, -0.5, 0))
def stripes(b, c, zs=(-0.12, 0.08)):
    for z in zs: band(b, c, z=z, minor=0.05)
def spikes(b, c):
    for i in range(9):
        a = i * 2.4; r = 0.3 + 0.1 * (i % 3)
        prim("cone", (0.02, 0.02, 0.05), (r * 0.6 * math.cos(a), r * math.sin(a) * 0.9, TOP - 0.02 - r * r * 0.5), mat(c, 0.5), b, rot=(-math.sin(a) * r * 2, math.cos(a) * r * 1.2, 0))
def scarf(b, c): band(b, c, -0.2, 0.07)
def star(b, c=(1.0, 0.85, 0.3)):
    prim("torus", (0.07, 0.07, 0.07), (0.36, 0.2, -0.12), mat(c, 0.3, emit=1), b, rot=(0, math.pi / 2 - 0.5, 0), minor=0.5, segs=5)

# ---------------------------------------------------------------- the cast lists
JACK_GIM = ("JackGim", (0.3, 0.55, 0.95), [A(hood, (0.18, 0.33, 0.62)), A(headphones, (0.15, 0.15, 0.17)), A(hair_tufts, (0.45, 0.28, 0.15))], {})
WILL_GIM = ("WilliamGim", (0.28, 0.3, 0.62), [A(hair_cap, (0.08, 0.08, 0.1)), A(glasses, (0.1, 0.1, 0.12))], {})
EMMA_GIM = ("EmmaGim", (0.92, 0.25, 0.25), [A(ponytail, (0.45, 0.27, 0.14)), A(band, (0.97, 0.97, 0.97), -0.24, 0.035)], {})
NAMED = [("ChefByte", (0.72, 0.9, 0.85), [toque, A(band, (0.85, 0.2, 0.2), -0.2, 0.06)], {}),
         ("Dot", (0.6, 0.88, 0.78), [A(cap, (0.25, 0.3, 0.55), True)], dict(sc=0.75)),
         ("Mama", (0.92, 0.4, 0.38), [A(band, (0.97, 0.97, 0.97), 0.2, 0.06), medal], {}),
         ("MayorPip", (0.92, 0.87, 0.75), [tophat, A(bowtie, (0.8, 0.15, 0.15))], {}),
         ("NanaGloop", (0.75, 0.65, 0.88), [bun, A(glasses, (0.8, 0.65, 0.3)), A(band, (0.88, 0.6, 0.65), -0.2, 0.08)], dict(sc=0.92)),
         ("Pops", (0.85, 0.55, 0.3), [A(cap, (0.35, 0.25, 0.18)), mustache, A(apron, (0.2, 0.25, 0.4))], {}),
         ("Sprocket", (0.12, 0.55, 0.62), [A(cap, (0.95, 0.5, 0.15)), toolbelt], {}),
         ("CaptainFlag", (0.55, 0.75, 0.95), [A(band, (0.8, 0.2, 0.2), 0.2, 0.05), A(cape, (0.2, 0.3, 0.7))], {}),
         ("QuizmasterQ", (0.95, 0.95, 0.97), [A(glasses, (1.0, 0.85, 0.15), True), headset, A(bowtie, (0.6, 0.3, 0.8))], {}),
         ("Coinz", (0.97, 0.78, 0.2), [A(visor, (0.2, 0.6, 0.3)), A(apron, (0.12, 0.2, 0.15))], {})]
# 39 extras: themed like the kinds of gim skins players collect (space, spooky, food, animals, seasons, jobs)
W_, K_ = (0.97, 0.97, 0.97), (0.08, 0.08, 0.1)
EXTRAS = [
    ("Astro", (0.93, 0.93, 0.96), [A(helmet, W_, (0.2, 0.5, 0.9)), A(antenna, (0.9, 0.2, 0.2)), A(backpack, (0.8, 0.8, 0.85))]),
    ("Orbit", (0.35, 0.3, 0.75), [A(ufo,), A(antenna, (0.4, 1.0, 0.6))]),
    ("Glorb", (0.5, 0.9, 0.4), [A(bug_antennae, (0.3, 0.7, 0.25)), A(star,)]),
    ("Rocketeer", (0.9, 0.3, 0.2), [A(fin, (0.95, 0.95, 0.95)), A(goggles,), A(backpack, (0.6, 0.6, 0.65))]),
    ("Pumpkin", (0.95, 0.5, 0.1), [stem, A(stripes, (0.8, 0.38, 0.05), (-0.22, 0.26))]),
    ("Boo", (0.96, 0.96, 1.0), [halo]),
    ("Bones", (0.93, 0.92, 0.86), [A(stripes, (0.2, 0.2, 0.22), (-0.2,)), eyepatch]),
    ("Batsy", (0.3, 0.2, 0.4), [A(ears, (0.3, 0.2, 0.4), "cat", (0.6, 0.4, 0.7)), A(cape, (0.15, 0.1, 0.2))]),
    ("Witchy", (0.45, 0.75, 0.4), [A(brim_hat, (0.2, 0.1, 0.3), 0.26, 0.36, 0.2, (0.9, 0.6, 0.1), True)]),
    ("Scoops", (1.0, 0.8, 0.85), [scoop]),
    ("Sprinkle", (0.55, 0.35, 0.22), [A(scoop, (0.6, 0.9, 0.8))]),
    ("Berry", (0.85, 0.2, 0.3), [sprout, A(spikes, (1.0, 0.9, 0.5))]),
    ("Taco", (0.95, 0.8, 0.4), [A(stripes, (0.4, 0.75, 0.3), (0.2,)), A(stripes, (0.9, 0.25, 0.2), (0.28,))]),
    ("Kitten", (0.95, 0.7, 0.4), [A(ears, (0.95, 0.7, 0.4), "cat"), A(bowtie, (0.3, 0.6, 0.9))]),
    ("Goldie", (0.95, 0.75, 0.3), [A(ears, (0.8, 0.55, 0.2), "dog"), A(band, (0.8, 0.15, 0.15), -0.22, 0.03), medal]),
    ("Bun", (0.98, 0.95, 0.95), [A(ears, (0.98, 0.95, 0.95), "bunny")]),
    ("Bruin", (0.55, 0.36, 0.22), [A(ears, (0.55, 0.36, 0.22), "bear", (0.85, 0.7, 0.55)), A(scarf, (0.8, 0.2, 0.2))]),
    ("Panda", (0.97, 0.97, 0.97), [A(ears, K_, "bear", (0.2, 0.2, 0.2)), A(goggles, K_)]),
    ("Buzz", (1.0, 0.82, 0.15), [A(stripes, K_), A(bug_antennae,)]),
    ("Lady", (0.85, 0.12, 0.12), [A(bug_antennae,), A(spikes, K_)]),
    ("Finn", (0.2, 0.6, 0.8), [A(fin, (0.15, 0.45, 0.65)), A(stripes, (0.6, 0.85, 0.95), (-0.2,))]),
    ("Coral", (1.0, 0.5, 0.45), [A(crown, (0.4, 0.9, 0.85)), A(star, (1.0, 0.6, 0.7))]),
    ("Frosty", (0.8, 0.92, 1.0), [A(beanie, (0.2, 0.4, 0.8), W_), A(scarf, (0.2, 0.4, 0.8))]),
    ("Jolly", (0.9, 0.3, 0.3), [santa]),
    ("Elfie", (0.4, 0.75, 0.4), [A(party_hat, (0.2, 0.55, 0.25), (0.9, 0.2, 0.2)), A(ears, (0.4, 0.75, 0.4), "cat", (0.6, 0.9, 0.6))]),
    ("Sunny", (1.0, 0.85, 0.25), [A(petals, (1.0, 0.6, 0.1), 9, (0.5, 0.3, 0.1))]),
    ("Blossom", (1.0, 0.7, 0.8), [A(petals, (1.0, 0.45, 0.65))]),
    ("Cactus", (0.35, 0.65, 0.35), [A(spikes, (0.95, 0.95, 0.8)), A(petals, (1.0, 0.4, 0.6), 5)]),
    ("Captain", (0.25, 0.35, 0.6), [A(brim_hat, K_, 0.1, 0.3, 0.22, (0.9, 0.75, 0.2)), eyepatch]),
    ("Merlin", (0.4, 0.35, 0.8), [A(brim_hat, (0.25, 0.2, 0.6), 0.3, 0.34, 0.2, (1.0, 0.85, 0.3), True), A(star,)]),
    ("Sheriff", (0.8, 0.6, 0.4), [A(brim_hat, (0.5, 0.33, 0.18), 0.13, 0.42, 0.2, (0.2, 0.12, 0.08)), A(star,), mustache]),
    ("Viking", (0.85, 0.7, 0.55), [A(helmet, (0.6, 0.62, 0.66)), A(horns, (0.95, 0.93, 0.85), True)]),
    ("Knight", (0.7, 0.72, 0.78), [A(helmet, (0.55, 0.57, 0.62), (0.2, 0.2, 0.25), (0.85, 0.15, 0.15))]),
    ("Ninja", (0.15, 0.15, 0.2), [A(band, (0.8, 0.15, 0.15), 0.2, 0.04), A(cape, (0.8, 0.15, 0.15))]),
    ("Grad", (0.3, 0.7, 0.65), [grad_cap, A(glasses, K_)]),
    ("Rocker", (0.6, 0.3, 0.7), [A(mohawk, (0.2, 0.9, 0.5)), A(headphones, (0.9, 0.2, 0.4))]),
    ("Disco", (0.95, 0.55, 0.75), [A(afro, (0.25, 0.15, 0.1)), A(glasses, (1.0, 0.85, 0.15), True)]),
    ("Robo", (0.6, 0.65, 0.7), [bolts, A(antenna, (1.0, 0.3, 0.2)), A(goggles, (0.2, 0.2, 0.22))]),
    ("Royal", (0.55, 0.25, 0.6), [crown, A(cape, (0.8, 0.15, 0.2)), monocle]),
]
assert len(EXTRAS) == 39
SKIN, SKIN2, SKIN3, SKIN4 = (0.98, 0.8, 0.66), (0.85, 0.65, 0.48), (0.7, 0.5, 0.36), (0.5, 0.34, 0.24)
BROWN = (0.45, 0.28, 0.15)
HUMANS = {
 "Jack": (dict(belt_on=False, skin=SKIN, hair=BROWN, top=(0.25, 0.42, 0.68), bottom=(0.3, 0.42, 0.62), shoes=(0.92, 0.92, 0.92), props=[gk.p_tufts, gk.p_zip_hoodie((0.25, 0.42, 0.68))]), 0.72),
 "William": (dict(skin=SKIN2, hair=(0.06, 0.06, 0.08), top=(0.12, 0.17, 0.35), sleeve="short", bottom=(0.76, 0.68, 0.5), shoes=(0.2, 0.25, 0.4), props=[gk.p_glasses, gk.p_polo]), 0.69),
 "Emma": (dict(lashes=True, skin=SKIN, hair=(0.45, 0.27, 0.14), top=(0.85, 0.2, 0.2), sleeve_col=(0.12, 0.18, 0.42), bottom=(0.1, 0.13, 0.25), shoes=(0.9, 0.2, 0.2),
               extra=lambda x, y, z, ay, arm, c: (0.97, 0.97, 0.97) if (arm and 0.6 < ay < 0.66) or (not arm and 1.38 < z < 1.43) else c, props=[gk.p_ponytail, gk.p_varsity]), 0.72),
 "Tyler": (dict(freckles=True, skin=SKIN, hair=(0.5, 0.33, 0.18), top=(0.12, 0.17, 0.35), sleeve="none", bottom=(0.35, 0.4, 0.25), legs="shorts", shoes=(0.55, 0.55, 0.55), props=[gk.p_spikes, gk.p_eleven]), 0.78),
 "MsOrtiz": (dict(lashes=True, belt_on=False, skin=SKIN3, hair=(0.3, 0.2, 0.12), top=(0.95, 0.95, 0.95), bottom=(0.18, 0.18, 0.2), shoes=(0.1, 0.1, 0.1), sole=(0.1, 0.1, 0.1), adult=True, head=0.235, build=1.08,
                  extra=lambda x, y, z, ay, arm, c: (0.2, 0.6, 0.55) if (not arm and x > 0.08 and ay < 0.06 and 0.97 < z < 1.42) else ((0.95, 0.95, 0.95) if (not arm and 0.58 < z < 0.97) else c),
                  props=[gk.p_bun, gk.p_glasses, gk.p_labcoat]), 0.88),
 "Lily": (dict(lashes=True, freckles=True, belt_on=False, skin=SKIN, hair=BROWN, top=(1.0, 0.82, 0.25), sleeve="short", bottom=(0.3, 0.45, 0.7), shoes=(0.9, 0.3, 0.3), head=0.31,
               extra=lambda x, y, z, ay, arm, c: (0.3, 0.45, 0.7) if (not arm and x > 0.04 and ay < 0.12 and z < 1.3) else c, props=[gk.p_pigtails, gk.p_overalls]), 0.56),
}
_ST = [(SKIN4, K_, (0.3, 0.7, 0.4), (0.2, 0.2, 0.3), gk.p_tufts), (SKIN, (0.85, 0.7, 0.3), (0.95, 0.6, 0.75), (0.5, 0.5, 0.6), gk.p_ponytail),
       (SKIN2, (0.2, 0.12, 0.08), (0.95, 0.55, 0.15), (0.25, 0.3, 0.45), gk.p_spikes), (SKIN3, K_, (0.6, 0.4, 0.8), (0.15, 0.15, 0.2), gk.p_pigtails),
       (SKIN, (0.75, 0.3, 0.15), (0.3, 0.75, 0.75), (0.6, 0.55, 0.45), gk.p_tufts), (SKIN4, (0.1, 0.08, 0.08), (0.95, 0.85, 0.3), (0.3, 0.35, 0.5), gk.p_bun),
       (SKIN2, (0.35, 0.22, 0.12), (0.5, 0.75, 0.35), (0.2, 0.25, 0.3), gk.p_ponytail), (SKIN, K_, (0.9, 0.9, 0.92), (0.45, 0.25, 0.25), gk.p_spikes)]
for i, (sk, hr, tp, bt, hp) in enumerate(_ST):
    HUMANS["Student%d" % (i + 1)] = (dict(skin=sk, hair=hr, top=tp, sleeve=("long", "short")[i % 2], bottom=bt, shoes=((0.9, 0.9, 0.9), (0.2, 0.2, 0.25))[i % 2], props=[hp]), 0.66 + 0.03 * (i % 4))

# ---- more cast (added later; kept in separate lists so earlier episodes keep their line-ups)
def cross(b):
    w = mat((0.9, 0.15, 0.15), 0.6)
    prim("cube", (0.012, 0.07, 0.022), (0.42, 0, -0.25), w, b); prim("cube", (0.012, 0.022, 0.07), (0.42, 0, -0.25), w, b)
def beard(b, c=(0.9, 0.9, 0.9)):
    prim("sphere", (0.1, 0.2, 0.12), (0.36, 0, -0.3), mat(c, 0.95), b, smooth=True)
def satchel(b, c):
    prim("cube", (0.1, 0.03, 0.09), (0.05, -0.56, -0.12), mat(c, 0.8), b, bevel=0.02)
def fog_specks(b):
    cubes_around(b, (0.6, 0.2, 0.9), 9, 3.0)
NAMED2 = [("Glitch", (0.05, 0.05, 0.07), [A(cubes_around, (0.2, 0.95, 1.0), 6, 4.0), A(cubes_around, (1.0, 0.2, 0.8), 5, 4.0)], dict(eye=(0.2, 0.95, 1.0))),
          ("ElderKilo", (0.62, 0.62, 0.68), [beard, A(brim_hat, (0.3, 0.2, 0.45), 0.1, 0.3, 0.2, (0.9, 0.75, 0.2))], dict(sc=0.95)),
          ("JudgeRam", (0.5, 0.3, 0.6), [A(afro, (0.93, 0.93, 0.93)), A(glasses, (0.1, 0.1, 0.12))], {}),
          ("CouncilorMeg", (0.25, 0.65, 0.6), [A(crown, (0.85, 0.85, 0.9)), A(scarf, (0.95, 0.85, 0.3))], {}),
          ("DocPatch", (0.96, 0.96, 0.98), [A(cap, (0.96, 0.96, 0.98)), cross, A(glasses, (0.3, 0.6, 0.8))], {}),
          ("OfficerPing", (0.25, 0.4, 0.75), [A(brim_hat, (0.1, 0.15, 0.35), 0.1, 0.27, 0.22, (0.9, 0.8, 0.2)), A(star,)], {}),
          ("PostgimZip", (0.98, 0.85, 0.3), [A(cap, (0.2, 0.35, 0.7)), A(satchel, (0.5, 0.33, 0.18))], {}),
          ("MissPixel", (0.98, 0.6, 0.75), [bun, A(glasses, (0.6, 0.2, 0.4)), A(scarf, (0.6, 0.85, 0.95))], dict(sc=0.95)),
          ("BakerCrumb", (0.9, 0.75, 0.55), [toque, mustache, A(apron, (0.95, 0.95, 0.95))], {}),
          ("DJLoop", (0.45, 0.25, 0.75), [A(headphones, (0.2, 0.9, 0.6)), A(glasses, (1.0, 0.4, 0.7), True)], {}),
          ("Fogged1", (0.42, 0.42, 0.46), [fog_specks], dict(eye=(0.7, 0.3, 1.0), brows=True)),
          ("Fogged2", (0.36, 0.36, 0.4), [fog_specks, A(cap, (0.25, 0.25, 0.28))], dict(eye=(0.7, 0.3, 1.0), brows=True)),
          ("Fogged3", (0.48, 0.47, 0.52), [fog_specks, A(scarf, (0.3, 0.3, 0.34))], dict(eye=(0.7, 0.3, 1.0), brows=True, sc=0.9)),
          ("Fogged4", (0.4, 0.4, 0.45), [fog_specks, A(brim_hat, (0.22, 0.22, 0.26), 0.12, 0.34, 0.2)], dict(eye=(0.7, 0.3, 1.0), brows=True))]
_C2 = [(0.95, 0.45, 0.2), (0.3, 0.75, 0.55), (0.55, 0.5, 0.9), (0.95, 0.8, 0.55), (0.35, 0.55, 0.9), (0.9, 0.4, 0.6), (0.6, 0.8, 0.3), (0.8, 0.8, 0.85),
       (0.2, 0.7, 0.75), (0.75, 0.35, 0.3), (0.98, 0.9, 0.5), (0.5, 0.35, 0.3), (0.65, 0.9, 0.95), (0.85, 0.55, 0.9), (0.4, 0.6, 0.4), (0.95, 0.65, 0.5)]
_A2 = [[A(cap, (0.85, 0.2, 0.2))], [A(beanie, (0.9, 0.5, 0.2), W_)], [A(scarf, (0.95, 0.8, 0.2)), A(glasses, K_)], [A(brim_hat, (0.85, 0.75, 0.5), 0.1, 0.38, 0.2, (0.3, 0.5, 0.3))],
       [A(backpack, (0.9, 0.3, 0.3)), A(cap, (0.95, 0.95, 0.95), True)], [A(petals, (1.0, 1.0, 1.0), 6)], [A(headphones, (0.95, 0.95, 0.95))], [A(bowtie, (0.2, 0.2, 0.25)), tophat],
       [A(party_hat, (0.95, 0.3, 0.5))], [A(visor, (0.95, 0.95, 0.95))], [A(beanie, (0.3, 0.6, 0.4))], [mustache, A(cap, (0.3, 0.3, 0.35))],
       [A(ears, (0.65, 0.9, 0.95), "bunny")], [A(scarf, (0.5, 0.2, 0.6)), bun], [A(toolbelt,), A(helmet, (0.95, 0.8, 0.2))], [A(antenna, (0.3, 0.8, 1.0)), A(scarf, (0.3, 0.5, 0.8))]]
EXTRAS2 = [("Towngim%d" % (i + 1), _C2[i], _A2[i]) for i in range(16)]
HUMANS["Mom"] = (dict(lashes=True, belt_on=False, skin=SKIN, hair=BROWN, top=(0.3, 0.7, 0.7), sleeve="short", bottom=(0.3, 0.7, 0.7), shoes=(0.95, 0.95, 0.95), adult=True, head=0.235, props=[gk.p_ponytail]), 0.9)
HUMANS["Principal"] = (dict(skin=SKIN4, hair=(0.25, 0.25, 0.27), top=(0.2, 0.22, 0.3), bottom=(0.2, 0.22, 0.3), shoes=(0.1, 0.08, 0.08), sole=(0.1, 0.1, 0.1), adult=True, head=0.235, build=1.15,
                            extra=lambda x, y, z, ay, arm, c: (0.95, 0.95, 0.95) if (not arm and x > 0.1 and ay < 0.045 and 1.0 < z < 1.42) else c, props=[gk.p_glasses]), 0.93)
HUMANS["Janitor"] = (dict(belt_on=False, skin=SKIN2, hair=(0.6, 0.6, 0.62), top=(0.35, 0.45, 0.4), bottom=(0.35, 0.45, 0.4), shoes=(0.25, 0.2, 0.15), adult=True, head=0.235, props=[gk.p_tufts]), 0.9)
for i, (sk, hr, tp, bt, hp) in enumerate([(SKIN3, (0.15, 0.1, 0.08), (0.95, 0.4, 0.4), (0.25, 0.3, 0.5), gk.p_pigtails), (SKIN, (0.9, 0.8, 0.45), (0.3, 0.5, 0.9), (0.6, 0.55, 0.45), gk.p_spikes),
                                          (SKIN4, K_, (0.98, 0.98, 0.98), (0.75, 0.2, 0.25), gk.p_bun), (SKIN2, (0.4, 0.2, 0.1), (0.55, 0.3, 0.7), (0.2, 0.2, 0.25), gk.p_tufts)]):
    HUMANS["Student%d" % (i + 9)] = (dict(skin=sk, hair=hr, top=tp, sleeve=("short", "long")[i % 2], bottom=bt, legs=("long", "shorts")[i % 2], shoes=(0.9, 0.9, 0.9), props=[hp]), 0.64 + 0.03 * i)

def build_gims(specs, park=(0, -400, 0)):
    out = {}
    for n, c, acc, *kw in specs:
        out[n] = gim(n, c, park[0], park[1], acc, **(kw[0] if kw else {}))
    return out
def build_humans(names, park=(0, -400, 0)):
    out = {}
    for n in names:
        sp, sc = HUMANS[n]; out[n] = gk.make_human(n, sp, park[0], park[1], sc)
    return out

import gk_new as _gn; _gn.install()
