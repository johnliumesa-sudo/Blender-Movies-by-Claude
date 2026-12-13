"""Gimkit movie assets.
- Gims: built from the user's own gim .blend (body, feet, shrink-wrapped eyes), recoloured per character.
- Humans/Golem: one continuous sculpted skin (SDF -> surface mesh) on the rigged human skeleton from
  the earlier films (ice_kit.build_person), then a Decimate for the reference's low-poly facets."""
import bpy, math, sys
from mathutils import Matrix, Vector
sys.path.insert(0, "/home/user")
import ice_kit as K                     # noqa: E402
import models_lib                       # noqa: E402
models_lib.install(K)
tm = K.tm
SZ = K.cs.SHOULDER_Z
GIM_BLEND = "/root/.claude/uploads/7f6576db-c966-5bad-80e2-8bb7840de492/00b11873-gim_model_.blend"
S_GIM = 0.341                           # body semi-axes become (0.44, 0.526, 0.38): the accessory frame

def lin(c): return tuple(x ** 2.2 for x in c)
_M = {}
def EYE_MAT():
    if "gk_eye" not in bpy.data.materials:
        m = bpy.data.materials.new("gk_eye"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (0.004, 0.004, 0.006, 1); b.inputs["Roughness"].default_value = 0.35
    return bpy.data.materials["gk_eye"]
def vinyl(rgb, rough=0.3, emit=0.0):
    rough = max(rough, 0.62)          # matte: soft plastic, no clear coat
    k = (rgb, rough, emit)
    if k not in _M:
        m = bpy.data.materials.new("gk%d" % len(_M)); m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]; c = (*lin(rgb), 1)
        b.inputs["Base Color"].default_value = c; b.inputs["Roughness"].default_value = rough
        if emit: b.inputs["Emission Color"].default_value = c; b.inputs["Emission Strength"].default_value = emit
        _M[k] = m
    return _M[k]

class _T: pass
T = None
def gim_template():
    """Load the user's gim once; bake every part into gim space (+X forward, feet on z=0)."""
    global T
    if T: return T
    names = ["Sphere", "Sphere.001", "Sphere.002", "Sphere.003"]
    with bpy.data.libraries.load(GIM_BLEND, link=False) as (src, dst):
        dst.objects = names
    objs = list(dst.objects)
    col = bpy.data.collections.new("_gimtpl"); bpy.context.scene.collection.children.link(col)
    for o in objs:
        col.objects.link(o); o.animation_data_clear()
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    M = Matrix.Scale(S_GIM, 4) @ Matrix.Rotation(math.pi, 4, "Z") @ Matrix.Translation((0, 0.019, 1.017))
    T = _T(); T.pivot = Vector((0, 0, (0.582 + 1.017) * S_GIM))
    meshes = []
    for i, o in enumerate(objs):
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)) if i == 3 else o.data.copy()
        me.transform(M @ o.matrix_world); meshes.append(me)
    T.body, fa, fb, T.eyes = meshes
    T.body.transform(Matrix.Translation(-T.pivot)); T.eyes.transform(Matrix.Translation(-T.pivot))
    T.feet = []
    for me in (fa, fb):
        c = sum((v.co for v in me.vertices), Vector()) / len(me.vertices)
        me.transform(Matrix.Translation(-c)); T.feet.append((me, c.copy()))
    T.feet.sort(key=lambda fc: -fc[1].y)                     # [left (+Y), right]
    T.eye_centres = [p.center.copy() for p in T.eyes.polygons]
    T.eyes.materials.clear(); T.body.materials.clear()
    for _, _c in T.feet: pass
    for o in objs: bpy.data.objects.remove(o)
    bpy.data.collections.remove(col)
    return T

def _obj(name, me, parent, loc=(0, 0, 0)):
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    o.parent = parent; o.location = loc; return o

def make_gim(name, col, x0, y, eye=None, foot=None, sc=1.0):
    t = gim_template()
    r = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(r)
    r.location = (x0, y, 0); r.scale = (sc,) * 3
    piv = bpy.data.objects.new(name + "_piv", None); bpy.context.scene.collection.objects.link(piv)
    piv.parent = r; piv.location = t.pivot
    body = _obj(name + "_body", t.body.copy(), piv); body.data.materials.append(vinyl(col))
    body.data.shade_smooth(); ss = body.modifiers.new("ss", "SUBSURF"); ss.levels = 1; ss.render_levels = 2
    eyes = _obj(name + "_eyes", t.eyes.copy(), piv)
    eyes.data.materials.append(vinyl(eye, 0.3, emit=5) if eye else EYE_MAT())
    eyes.location = (0.006, 0, 0)                            # just proud of the skin
    feet, rest = [], []
    for i, (me, c) in enumerate(t.feet):
        f = _obj(name + ("_footL", "_footR")[i], me.copy(), r, c)
        f.data.materials.append(vinyl(foot or tuple(v * 0.82 for v in col), 0.35)); f.data.shade_smooth()
        s2 = f.modifiers.new("ss", "SUBSURF"); s2.levels = 1; s2.render_levels = 2
        feet.append(f); rest.append(c.copy())
    return dict(kind="gim", root=r, body=piv, feet=feet, frest=rest, pz=t.pivot.z, x0=x0, sc=sc, eyes=t.eye_centres)

# ------------------------------------------------------------------ humans
INK = (0.05, 0.04, 0.04, 1)
def ss_(a, b, v):
    t = max(0.0, min(1.0, (v - a) / (b - a))); return t * t * (3 - 2 * t)
def rgba(c): return (*lin(c), 1.0)

def kid_sculpt(head=0.25, adult=False, build=1.0):
    hz = 1.64 if adult else 1.66
    def sculpt(blob, limb):
        w = build
        blob((0, 0, 0.93), (0.15 * w, 0.19 * w, 0.14))
        blob((0.01, 0, 1.12), (0.15 * w, 0.2 * w, 0.19))
        blob((0, 0, 1.29), (0.13 * w, 0.25 * w, 0.1))
        limb((0, 0, 1.33), (0, 0, 1.47), 0.06, 0.055)
        blob((0.02, 0, hz), (head * 0.95, head * 0.92, head))
        for side, _ in K.SIDES:
            limb((0, 0.22 * side, SZ), (0, 0.48 * side, SZ), 0.068 * w, 0.062 * w)
            limb((0, 0.48 * side, SZ), (0, 0.70 * side, SZ), 0.062 * w, 0.055 * w)
            blob((0, 0.76 * side, SZ), (0.055, 0.065, 0.05))
            y = 0.1 * side
            limb((0, y, 0.88), (0, y, 0.50), 0.085 * w, 0.074 * w)
            limb((0, y, 0.50), (0, y, 0.13), 0.074 * w, 0.065 * w)
            blob((0.06, y, 0.065), (0.15, 0.08, 0.065))
    return sculpt

def outfit_paint(sp):
    def paint(x, y, z):
        ay = abs(y); arm = ss_(0.2, 0.24, ay) * ss_(1.18, 1.24, z) * (1.0 if z < 1.45 else 0.0)
        c = sp["skin"]
        if z < 0.97:
            c = sp["bottom"] if (sp.get("legs", "long") == "long" or z > 0.52) else sp["skin"]
            if z < 0.15: c = sp["shoes"]
            if z < 0.032: c = sp.get("sole", (0.95, 0.95, 0.95))
        elif z < 1.43:
            c = sp["top"]
        if arm > 0.5:
            end = {"long": 0.68, "short": 0.38, "none": 0.23}[sp.get("sleeve", "long")]
            c = sp.get("sleeve_col", sp["top"]) if ay < end else sp["skin"]
        elif z >= 1.43:
            c = sp["skin"]
        extra = sp.get("extra")
        if extra: c = extra(x, y, z, ay, arm > 0.5, c)
        return rgba(c)
    return paint

def kid_props(sp, hz):
    def props(kit):
        H = {"Head": 1.0}; C = {"Chest": 1.0}; hr = rgba(sp["hair"]); hd = sp.get("head", 0.29); k = hd / 0.25
        sk = rgba(sp["skin"]); WH = (0.95, 0.95, 0.95, 1)
        kit.blob((-0.04, 0, hz + 0.08 * k), (hd * 0.98, hd * 0.98, hd * 0.75), hr, H)                  # hair cap
        kit.blob((0.13 * k, 0, hz + 0.15 * k), (0.12 * k, hd * 0.8, 0.07 * k), hr, H, rotation=(0, -25, 0))  # fringe
        for side, _ in K.SIDES:
            y = 0.09 * k * side
            kit.blob((0.02 + 0.18 * k, y, hz + 0.01), (0.05 * k, 0.048 * k, 0.062 * k), WH, H)         # eye white
            kit.blob((0.02 + 0.212 * k, y, hz + 0.008), (0.022 * k, 0.032 * k, 0.044 * k), rgba(sp.get("iris", (0.25, 0.14, 0.07))), H)
            kit.blob((0.02 + 0.226 * k, y, hz + 0.006), (0.012 * k, 0.018 * k, 0.026 * k), INK, H)     # pupil
            kit.blob((0.02 + 0.236 * k, y - 0.012 * k, hz + 0.03 * k), (0.006 * k, 0.009 * k, 0.011 * k), (1, 1, 1, 1), H)  # glint
            kit.blob((0.02 + 0.2 * k, y, hz + 0.075 * k), (0.03 * k, 0.05 * k, 0.014 * k), sk, H)      # upper lid
            kit.blob((0.02 + 0.215 * k, y + 0.004 * side, hz + 0.105 * k), (0.012 * k, 0.045 * k, 0.011 * k), hr, H, rotation=(8 * side, 0, 0))  # brow
            kit.blob((0.0, 0.235 * k * side, hz - 0.01), (0.035 * k, 0.03 * k, 0.06 * k), sk, H)       # ear
            kit.blob((0.02 + 0.2 * k, 0.14 * k * side, hz - 0.07 * k), (0.02 * k, 0.04 * k, 0.03 * k), (lin(sp["skin"])[0], lin(sp["skin"])[1] * 0.8, lin(sp["skin"])[2] * 0.8, 1), H)  # cheek
        kit.blob((0.02 + 0.238 * k, 0, hz - 0.045 * k), (0.026 * k, 0.028 * k, 0.024 * k), sk, H)      # nose
        for a in range(-2, 2):                                                                       # smile
            p = lambda q: (0.02 + 0.226 * k - 0.004 * q * q * k, 0.022 * q * k, hz - 0.125 * k + 0.008 * q * q * k)
            kit.limb(p(a), p(a + 1), 0.006 * k, 0.006 * k, (0.35, 0.08, 0.08, 1), H)
        dk = lambda c, f_=0.72: rgba(tuple(min(1.0, v * f_) for v in c)); w = sp.get("build", 1.0); long_legs = sp.get("legs", "long") == "long"
        kit.blob((-0.1 * k, 0, hz - 0.03 * k), (hd * 0.72, hd * 0.9, hd * 0.72), hr, H)                 # hair at the nape
        for q in range(7):                                                                           # hair strands sweeping over the crown
            yy = (q - 3) * 0.062 * k; kit.limb((-0.2 * k, yy * 0.8, hz + 0.16 * k), (0.12 * k, yy, hz + 0.235 * k - abs(q - 3) * 0.02 * k), 0.03 * k, 0.024 * k, dk(sp["hair"], 0.86 + 0.08 * (q % 2)), H)
        for side, _ in K.SIDES:
            sfx = "L" if side > 0 else "R"; HD = {"Hand_" + sfx: 1.0}; FT = {"Foot_" + sfx: 1.0}; FA = {"ForeArm_" + sfx: 1.0}; y = 0.1 * side
            kit.blob((0.05, 0.75 * side, SZ + 0.004), (0.024, 0.03, 0.02), sk, HD)                     # thumb
            for q in range(4): kit.blob((-0.032 + 0.021 * q, 0.817 * side, SZ - 0.004), (0.0125, 0.03, 0.017), sk, HD)   # fingers
            if sp.get("sleeve", "long") == "long": kit.blob((0, 0.682 * side, SZ), (0.064 * w, 0.012, 0.064 * w), dk(sp.get("sleeve_col", sp["top"])), FA)   # cuff
            kit.blob((0.155, y, 0.058), (0.058, 0.074, 0.048), dk(sp["shoes"], 1.18), FT)             # toe cap
            for q in range(3): kit.limb((0.045 + 0.036 * q, y - 0.034, 0.128 - 0.013 * q), (0.045 + 0.036 * q, y + 0.034, 0.128 - 0.013 * q), 0.006, 0.006, WH, FT)   # laces
            kit.blob((-0.07, y, 0.085), (0.03, 0.06, 0.06), dk(sp["shoes"], 0.8), FT)                  # heel counter
            if long_legs: kit.blob((0.0, y, 0.165), (0.084 * w, 0.084 * w, 0.013), dk(sp["bottom"], 0.85), {"Shin_" + sfx: 1.0})   # trouser hem
            if sp.get("belt_on", True): kit.blob((0.05, 0.172 * w * side, 0.86), (0.04, 0.008, 0.04), dk(sp["bottom"], 0.86), {"Hips": 1.0})   # pocket
            kit.blob((0.012, 0.252 * k * side, hz - 0.012), (0.014 * k, 0.012 * k, 0.03 * k), dk(sp["skin"], 0.8), H)   # inner ear
            kit.blob((0.03 * k, 0.212 * k * side, hz + 0.06 * k), (0.05 * k, 0.03 * k, 0.075 * k), hr, H)  # sideburn
            if sp.get("lashes"):
                for q in range(3): kit.limb((0.02 + 0.2 * k, (0.09 + 0.035 + 0.008 * q) * k * side, hz + (0.06 - 0.02 * q) * k), (0.02 + 0.2 * k, (0.09 + 0.058 + 0.01 * q) * k * side, hz + (0.085 - 0.02 * q) * k), 0.0045, 0.003, INK, H)
            if sp.get("freckles"):
                for q in range(3): kit.blob((0.02 + 0.215 * k, (0.1 + 0.03 * q) * k * side, hz - (0.045 + 0.012 * (q % 2)) * k), (0.004, 0.006, 0.006), dk(sp["skin"], 0.7), H)
        for q in range(14 if sp.get("belt_on", True) else 0):                                         # belt
            a0, a1 = 2 * math.pi * q / 14, 2 * math.pi * (q + 1) / 14; P_ = lambda a_: (0.158 * w * math.cos(a_), 0.198 * w * math.sin(a_), 0.975)
            kit.limb(P_(a0), P_(a1), 0.016, 0.016, rgba(sp.get("belt", (0.18, 0.12, 0.08))), {"Hips": 1.0})
        if sp.get("belt_on", True): kit.blob((0.165 * w, 0, 0.975), (0.012, 0.028, 0.022), (0.85, 0.75, 0.35, 1), {"Hips": 1.0})  # buckle
        for q in range(10):                                                                          # neckline
            a0, a1 = 2 * math.pi * q / 10, 2 * math.pi * (q + 1) / 10; P_ = lambda a_: (0.075 * math.cos(a_), 0.085 * math.sin(a_), 1.435)
            kit.limb(P_(a0), P_(a1), 0.014, 0.014, dk(sp["top"], 0.8), C)
        for f in sp.get("props", ()): f(kit, H, C, hr, hz)
    return props

def p_zip_hoodie(col):
    def f(kit, H, C, hr, hz):
        d = rgba(tuple(v * 0.8 for v in col)); S_ = {"Spine": 1.0}
        kit.limb((0.155, 0, 1.4), (0.165, 0, 1.0), 0.008, 0.008, (0.8, 0.8, 0.82, 1), C)               # zip
        kit.blob((0.15, 0, 1.06), (0.03, 0.14, 0.06), d, S_)                                         # pocket
        for s_ in (-1, 1): kit.limb((0.14, 0.05 * s_, 1.4), (0.16, 0.055 * s_, 1.24), 0.006, 0.006, (0.95, 0.95, 0.95, 1), C)
        kit.blob((-0.15, 0, 1.38), (0.11, 0.21, 0.08), rgba(col), C)                                 # hood
        g = (0.03, 0.03, 0.04, 1)                                                                    # headphones on the neck
        for q in range(8):
            a0, a1 = math.pi * (0.25 + q * 1.5 / 8), math.pi * (0.25 + (q + 1) * 1.5 / 8)
            pt = lambda a: (-0.11 * math.sin(a) + 0.01, 0.12 * math.cos(a) * -1, 1.44)
            kit.limb(pt(a0), pt(a1), 0.014, 0.014, g, C)
        for s_ in (-1, 1): kit.blob((0.09, 0.1 * s_, 1.42), (0.03, 0.045, 0.05), g, C)
    return f
def p_polo(kit, H, C, hr, hz):
    for s_ in (-1, 1): kit.blob((0.1, 0.05 * s_, 1.43), (0.04, 0.045, 0.014), (0.1, 0.14, 0.3, 1), C, rotation=(20 * s_, -25, 0))
    for z in (1.36, 1.3): kit.blob((0.148, 0, z), (0.008, 0.01, 0.01), (0.9, 0.9, 0.9, 1), C)
    kit.blob((0, 0.665, SZ), (0.062, 0.022, 0.062), (0.05, 0.05, 0.06, 1), {"ForeArm_L": 1.0})         # watch
    kit.blob((0, 0.665, SZ + 0.058), (0.028, 0.02, 0.01), (0.45, 0.8, 0.9, 1), {"ForeArm_L": 1.0})
def p_varsity(kit, H, C, hr, hz):
    for z in (1.34, 1.24, 1.14): kit.blob((0.158, 0, z), (0.009, 0.012, 0.012), (0.95, 0.95, 0.95, 1), C if z > 1.2 else {"Spine": 1.0})
def p_eleven(kit, H, C, hr, hz):
    for y in (-0.035, 0.035): kit.limb((0.16, y, 1.3), (0.168, y, 1.14), 0.012, 0.012, rgba((0.95, 0.65, 0.15)), C)
def p_labcoat(kit, H, C, hr, hz):
    w = (0.9, 0.9, 0.9, 1)
    for s_ in (-1, 1):
        kit.blob((0.12, 0.07 * s_, 1.36), (0.02, 0.04, 0.09), w, C, rotation=(12 * s_, 0, 0))          # lapels
        kit.blob((0.15, 0.1 * s_, 1.02), (0.015, 0.05, 0.045), (0.82, 0.82, 0.84, 1), {"Spine": 1.0})   # pockets
    kit.limb((0.15, 0.13, 1.3), (0.15, 0.13, 1.24), 0.007, 0.007, (0.1, 0.2, 0.7, 1), C)               # pen
def p_scrubs(kit, H, C, hr, hz):
    kit.blob((0.14, 0.1, 1.24), (0.012, 0.045, 0.04), rgba((0.45, 0.68, 0.8)), C)
def p_overalls(kit, H, C, hr, hz):
    for s_ in (-1, 1): kit.blob((0.125, 0.085 * s_, 1.27), (0.012, 0.014, 0.014), rgba((1.0, 0.8, 0.2)), C)
    kit.blob((0.15, 0, 1.16), (0.012, 0.05, 0.035), rgba((0.24, 0.38, 0.62)), {"Spine": 1.0})

def p_tufts(kit, H, C, hr, hz):
    for i, (y, ry) in enumerate(((-0.1, 20), (0.0, -10), (0.1, 15), (-0.04, 35), (0.06, -30))):
        kit.blob((0.02 + 0.04 * (i % 2), y, hz + 0.24), (0.07, 0.05, 0.1), hr, H, rotation=(ry, -30, 0))
def p_spikes(kit, H, C, hr, hz):
    for i in range(6):
        kit.blob((0.1 - 0.05 * i, 0.08 * ((i % 3) - 1), hz + 0.25), (0.04, 0.04, 0.1), hr, H, rotation=(0, -20 - 8 * i, 0))
def p_ponytail(kit, H, C, hr, hz):
    kit.blob((-0.25, 0, hz + 0.12), (0.07, 0.07, 0.07), hr, H)
    kit.blob((-0.3, 0, hz - 0.06), (0.065, 0.06, 0.16), hr, H, rotation=(0, 15, 0))
def p_bun(kit, H, C, hr, hz):
    kit.blob((-0.2, 0, hz + 0.18), (0.09, 0.09, 0.08), hr, H)
def p_pigtails(kit, H, C, hr, hz):
    for s in (-1, 1): kit.blob((-0.06, 0.26 * s, hz + 0.08), (0.075, 0.07, 0.09), hr, H)
def p_glasses(kit, H, C, hr, hz, col=(0.08, 0.08, 0.1, 1)):
    for s in (-1, 1):
        for k in range(8):
            a0, a1 = 2 * math.pi * k / 8, 2 * math.pi * (k + 1) / 8
            p = lambda a: (0.24, 0.085 * s + 0.055 * math.cos(a), hz + 0.01 + 0.055 * math.sin(a))
            kit.limb(p(a0), p(a1), 0.008, 0.008, col, H)
    kit.limb((0.245, -0.03, hz + 0.02), (0.245, 0.03, hz + 0.02), 0.007, 0.007, col, H)
def p_hood(col):
    return lambda kit, H, C, hr, hz: kit.blob((-0.15, 0, 1.38), (0.11, 0.21, 0.08), rgba(col), C)
def p_steth(kit, H, C, hr, hz):
    g = (0.2, 0.2, 0.25, 1)
    for s in (-1, 1): kit.limb((0.02, 0.11 * s, 1.38), (0.14, 0.06 * s, 1.18), 0.012, 0.012, g, C)
    kit.blob((0.16, 0.0, 1.15), (0.02, 0.035, 0.035), (0.75, 0.75, 0.8, 1), C)

def lowpoly(arm, ratio):
    """Kept for the old call sites: now just smooth-shades the full-resolution skin."""
    for o in arm.children:
        if o.type == "MESH":
            for p in o.data.polygons: p.use_smooth = True

def make_human(name, sp, x0, y, sc=1.0, ratio=0.22):
    adult = sp.get("adult", False); hz = 1.64 if adult else 1.66
    arm = K.build_person(name, kid_sculpt(sp.get("head", 0.29), adult, sp.get("build", 1.0)),
                         outfit_paint(sp), kid_props(sp, hz), jaw=(0.12, 0, hz - 0.12))
    lowpoly(arm, ratio)
    arm.location = (x0, y, 0); arm.scale = (sc,) * 3
    return dict(kind="rig", root=arm, x0=x0, sc=sc)

def _bone_child(arm, bone, obj, world_loc):
    obj.parent = arm; obj.parent_type = "BONE"; obj.parent_bone = bone
    bpy.context.view_layer.update()
    obj.matrix_world = Matrix.Translation(world_loc) @ Matrix.Diagonal((*obj.scale, 1))

def make_golem(x0, y, sc=1.9):
    def sculpt(blob, limb):
        blob((0, 0, 0.93), (0.22, 0.26, 0.16)); blob((0, 0, 1.15), (0.25, 0.33, 0.25))
        blob((0.04, 0, 1.52), (0.15, 0.16, 0.13))
        for side, _ in K.SIDES:
            blob((0, 0.32 * side, 1.33), (0.18, 0.17, 0.16))
            limb((0, 0.3 * side, SZ), (0, 0.5 * side, SZ), 0.12, 0.11); limb((0, 0.5 * side, SZ), (0, 0.7 * side, SZ), 0.11, 0.1)
            blob((0, 0.8 * side, SZ), (0.13, 0.13, 0.13))
            yy = 0.13 * side; limb((0, yy, 0.88), (0, yy, 0.5), 0.13, 0.12); limb((0, yy, 0.5), (0, yy, 0.13), 0.12, 0.11)
            blob((0.05, yy, 0.07), (0.18, 0.12, 0.08))
    def paint(x, y, z):
        n = 0.5 + 0.5 * math.sin(x * 23 + y * 17) * math.sin(z * 19)
        g = 0.2 + 0.07 * n
        crack = min(abs(math.sin(x * 31 + z * 13 + 2 * math.sin(y * 9))), abs(math.sin(y * 27 - z * 21 + 2 * math.sin(x * 11))))
        if crack < 0.07: g *= 0.35
        moss = max(0.0, math.sin(x * 7 + 1) * math.sin(y * 6) * math.sin(z * 5 + 2)) if z > 1.2 else 0
        return (g * (1 - 0.3 * moss), g * (1 + 0.5 * moss), g * 1.05 * (1 - 0.3 * moss), 1)
    arm = K.build_person("Golem", sculpt, paint, lambda kit: None, jaw=(0.1, 0, 1.45))
    lowpoly(arm, 1)
    arm.location = (x0, y, 0); arm.scale = (sc * 1.4, sc * 1.3, sc)
    cy = vinyl((0.3, 0.95, 1.0), 0.3, emit=10)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.1); core = bpy.context.object; core.data.materials.append(cy)
    bpy.context.view_layer.update()
    _bone_child(arm, "Chest", core, arm.matrix_world @ Vector((0.24, 0, 1.2)))
    for s in (-1, 1):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.03, segments=8, ring_count=6); e = bpy.context.object
        e.scale = (0.5, 1.2, 0.8); e.data.materials.append(cy)
        _bone_child(arm, "Head", e, arm.matrix_world @ Vector((0.18, 0.06 * s, 1.55)))
    return dict(kind="rig", root=arm, x0=x0, sc=sc, golem=True)

def rig_pose(arm, f, w, air, u, crouch, amp=1.0):
    P = lambda b, *r: tm.set_pose(arm, b, f, *r)
    if air:
        k = 1 - abs(2 * u - 1)
        P("Hips", 0.15 * k, 0, 0); P("Spine", -0.1, 0, 0); P("Chest", 0, 0, 0); P("Neck", 0.1, 0, 0); P("Head", 0.1, 0, 0)
        P("Thigh_L", 1.2, 0, 0); P("Shin_L", -1.6, 0, 0); P("Foot_L", 0.3, 0, 0)
        P("Thigh_R", 0.5, 0, 0); P("Shin_R", -1.1, 0, 0); P("Foot_R", 0.2, 0, 0)
        P("UpperArm_L", 0.4, 0, 0.9); P("UpperArm_R", 0.4, 0, -0.9)
        P("ForeArm_L", 0, -0.4, 0); P("ForeArm_R", 0, 0.4, 0); tm.set_lift(arm, f, 0.0); return
    if crouch > 0:
        k = crouch
        P("Hips", -0.35 * k, 0, 0); P("Spine", -0.1 * k, 0, 0); P("Chest", -0.05, 0, 0); P("Neck", 0.2 * k, 0, 0); P("Head", 0.15 * k, 0, 0)
        for s in "LR":
            P(f"Thigh_{s}", 1.0 * k, 0, 0); P(f"Shin_{s}", -1.7 * k, 0, 0); P(f"Foot_{s}", 0.7 * k, 0, 0)
        P("UpperArm_L", -0.9 * k, 0, -1.15); P("UpperArm_R", 0.9 * k, 0, 1.15)
        P("ForeArm_L", 0, -0.5, 0); P("ForeArm_R", 0, 0.5, 0); tm.set_lift(arm, f, -0.27 * k); return
    P("Hips", -0.18 * amp, -0.08 * math.sin(w), 0); P("Spine", -0.06, 0.06 * math.sin(w), 0)
    P("Chest", -0.04, 0.08 * math.sin(w), 0); P("Neck", 0.12, 0, 0); P("Head", 0.08, 0, 0)
    for side, s in K.SIDES:
        ph = w if s == "L" else w + math.pi
        bend = 0.25 + 0.6 * amp * (1 + math.cos(ph + 0.4))
        P(f"Thigh_{s}", 0.2 + 0.7 * amp * math.sin(ph), 0, 0); P(f"Shin_{s}", -bend, 0, 0)
        P(f"Foot_{s}", 0.25 * math.sin(ph) - 0.12, 0, 0)
    P("UpperArm_L", -0.75 * amp * math.sin(w), 0, -1.22); P("UpperArm_R", 0.75 * amp * math.sin(w), 0, 1.22)
    P("ForeArm_L", 0, -1.35 + 0.25 * math.sin(w), 0); P("ForeArm_R", 0, 1.35 + 0.25 * math.sin(w), 0)
    tm.set_lift(arm, f, -0.075 + 0.04 * math.cos(2 * w + 0.6))


# ------------------------------------------------------------------ fused (sculpted) props and creatures
_PM = {}
def paint_mat(rough=0.5, coat=0.0, emit=0.0):
    k = (rough, coat, emit)
    if k not in _PM:
        m = bpy.data.materials.new("gkpaint%d" % len(_PM)); m.use_nodes = True; nt = m.node_tree
        b = nt.nodes["Principled BSDF"]; a = nt.nodes.new("ShaderNodeAttribute"); a.attribute_name = "Paint"
        nt.links.new(a.outputs["Color"], b.inputs["Base Color"])
        b.inputs["Roughness"].default_value = rough; b.inputs["Coat Weight"].default_value = coat
        if emit:
            nt.links.new(a.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit
        _PM[k] = m
    return _PM[k]

def fused(name, prims, paint, parent=None, loc=(0, 0, 0), h=0.01, rough=0.5, coat=0.0, emit=0.0, blend=1.0):
    """One continuous smooth skin from overlapping blobs/limbs, vertex-painted by paint(x, y, z)."""
    me = models_lib.mesh_from_prims(prims, name, h=h, blend=blend)
    cols = []
    for v in me.vertices: cols.extend((*lin(paint(*v.co)), 1.0))
    at = me.color_attributes.new("Paint", "FLOAT_COLOR", "POINT"); at.data.foreach_set("color", cols)
    me.materials.append(paint_mat(rough, coat, emit))
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    o.parent = parent; o.location = loc; return o

def B(loc, sc, rot=(0, 0, 0)): return ("blob", tuple(map(float, loc)), tuple(map(float, sc)), tuple(map(float, rot)))
def L(a, b, r1, r2): return ("limb", tuple(map(float, a)), tuple(map(float, b)), float(r1), float(r2))
def ball(parent, loc, sc, m, segs=20):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segs, ring_count=segs // 2, radius=1); o = bpy.context.object
    o.data.transform(Matrix.Diagonal((*sc, 1))); o.data.shade_smooth(); o.parent = parent; o.location = loc
    o.data.materials.append(m); return o
def eye(parent, loc, r, side):
    e = ball(parent, loc, (r * 0.6, r, r * 1.15), vinyl((0.02, 0.02, 0.03), 0.1))
    ball(e, (r * 0.45, -side * r * 0.3, r * 0.45), (r * 0.2, r * 0.3, r * 0.32), vinyl((1, 1, 1), 0.2, emit=1.5), 10)
    return e

def make_pet(name, x0, y, kind):
    r = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(r); r.location = (x0, y, 0)
    wings = []
    if kind == "dagon":
        OR, CR = (0.93, 0.36, 0.2), (0.99, 0.86, 0.6); bz, LL, lr = 0.36, 0.22, 0.05
        pr = [B((0, 0, 0), (0.24, 0.16, 0.16)), B((0.12, 0, 0.03), (0.16, 0.15, 0.17)), L((0.18, 0, 0.08), (0.28, 0, 0.24), 0.09, 0.085),
              B((0.32, 0, 0.3), (0.15, 0.145, 0.135)), B((0.44, 0, 0.265), (0.09, 0.09, 0.07)), L((-0.2, 0, 0), (-0.34, 0, -0.02), 0.1, 0.065)]
        for s in (-1, 1):
            pr += [L((0.27, 0.07 * s, 0.4), (0.2, 0.1 * s, 0.53), 0.032, 0.008), B((-0.12, 0.1 * s, -0.03), (0.12, 0.08, 0.12)),
                   B((0.5, 0.035 * s, 0.3), (0.018, 0.018, 0.014))]
        for i in range(7): pr.append(B((0.24 - 0.085 * i, 0, 0.42 - 0.035 * i if i < 2 else 0.17 - 0.012 * (i - 2)), (0.03, 0.014, 0.04)))
        def paint(x, y_, z):
            if z > 0.44 and x < 0.3: return CR
            if abs(y_) < 0.02 and z > 0.14 and x < 0.3: return CR
            if z < -0.02 - 0.3 * abs(y_) and x > -0.3: return CR
            if x > 0.3 and z < 0.24 - 0.5 * abs(y_): return CR
            return OR
        body = fused(name + "_body", pr, paint, r, (0, 0, bz), h=0.008)
        for s in (-1, 1): eye(body, (0.415, 0.105 * s, 0.34), 0.04, s)
        tail = fused(name + "_tail", [L((0, 0, 0), (-0.16, 0, 0.02), 0.065, 0.045), L((-0.16, 0, 0.02), (-0.3, 0, 0.1), 0.045, 0.03),
                                      L((-0.3, 0, 0.1), (-0.36, 0, 0.22), 0.03, 0.02)], lambda *a: OR, body, (-0.34, 0, -0.02), h=0.007)
        fused(name + "_flame", [B((0, 0, 0), (0.05, 0.05, 0.06)), L((0, 0, 0.02), (0.01, 0, 0.15), 0.035, 0.004), L((0, 0.02, 0), (-0.02, 0.03, 0.09), 0.02, 0.003)],
              lambda x, y_, z: (1.0, 0.85 - 3.5 * max(0, z), 0.15), tail, (-0.36, 0, 0.27), h=0.006, emit=6)
        for s in (-1, 1):
            wp = [L((0, 0, 0), (-0.03, 0.2 * s, 0.14), 0.022, 0.014)]
            tips = [(-0.05, 0.36 * s, 0.1), (-0.2, 0.28 * s, 0.04), (-0.26, 0.14 * s, 0.0)]
            for tpt in tips: wp.append(L((-0.03, 0.2 * s, 0.14), tpt, 0.014, 0.006))
            for a_, b_ in ((tips[0], tips[1]), (tips[1], tips[2])):
                for q in (0.3, 0.6, 0.9):
                    mid = [(-0.03 * (1 - q) + (a_[i] + b_[i]) / 2 * q) if i == 0 else ((0.2 * s, 0.14)[i - 1] * (1 - q) + (a_[i] + b_[i]) / 2 * q) for i in range(3)]
                    wp.append(B(mid, (0.075, 0.075, 0.007), (0, 12, 0)))
            wings.append(fused(name + "_wing", wp, lambda x, y_, z: (0.98, 0.52, 0.3) if abs(z - 0.07) < 0.2 and x < -0.06 else OR, body, (0.04, 0.09 * s, 0.13), h=0.006))
        hips = [(0.15, 0.09), (-0.15, 0.1)]; leg_paint = lambda x, y_, z: OR
    elif kind == "axolotl":
        PK, LP, CY = (1.0, 0.68, 0.76), (1.0, 0.84, 0.88), (0.4, 0.85, 0.92); bz, LL, lr = 0.17, 0.1, 0.042
        pr = [B((-0.05, 0, 0), (0.27, 0.14, 0.115)), B((0.24, 0, 0.02), (0.155, 0.195, 0.12)), L((-0.25, 0, 0), (-0.36, 0, 0.0), 0.09, 0.06)]
        gd = [(-0.25, 0.55, 0.8), (-0.45, 0.85, 0.3), (-0.5, 0.8, -0.25)]
        for s in (-1, 1):
            for dx, dy, dz in gd:
                a_ = (0.2, 0.15 * s, 0.05); b_ = (0.2 + dx * 0.19, (0.15 + dy * 0.19) * s, 0.05 + dz * 0.19)
                pr.append(L(a_, b_, 0.032, 0.016))
                for q in (0.45, 0.75, 1.0): pr.append(B([a_[i] + (b_[i] - a_[i]) * q for i in range(3)], (0.022, 0.022, 0.03)))
        def paint(x, y_, z):
            d = math.sqrt((x - 0.2) ** 2 + (abs(y_) - 0.15) ** 2 + (z - 0.05) ** 2)
            if abs(y_) > 0.16 and x < 0.26 and d > 0.11: return CY
            if (x - 0.33) ** 2 + (abs(y_) - 0.13) ** 2 + (z + 0.02) ** 2 < 0.0016: return (1.0, 0.5, 0.62)
            return LP if z < -0.04 else PK
        body = fused(name + "_body", pr, paint, r, (0, 0, bz), h=0.007)
        for s in (-1, 1): eye(body, (0.355, 0.115 * s, 0.045), 0.022, s)
        fused(name + "_smile", [L((0.392 - 0.6 * (0.03 * q) ** 2 * 10, 0.03 * q, -0.005 + 0.012 * q * q / 4), (0.392 - 0.6 * (0.03 * (q + 1)) ** 2 * 10, 0.03 * (q + 1), -0.005 + 0.012 * (q + 1) ** 2 / 4), 0.006, 0.006) for q in range(-2, 2)],
              lambda *a: (0.25, 0.08, 0.12), body, h=0.004)
        tail = fused(name + "_tail", [L((0, 0, 0), (-0.3, 0, 0.02), 0.07, 0.02), B((-0.17, 0, 0.04), (0.17, 0.012, 0.1))],
                     lambda x, y_, z: (1.0, 0.56, 0.68) if z > 0.07 or z < -0.03 else PK, body, (-0.33, 0, 0), h=0.006)
        hips = [(0.12, 0.11), (-0.2, 0.11)]; leg_paint = lambda x, y_, z: PK
    else:
        OG, WT = (0.95, 0.6, 0.18), (0.98, 0.96, 0.92); bz, LL, lr = 0.4, 0.26, 0.042
        pr = [B((0, 0, 0), (0.27, 0.13, 0.14)), B((0.16, 0, 0.02), (0.13, 0.12, 0.16)), L((0.2, 0, 0.08), (0.27, 0, 0.24), 0.085, 0.075),
              B((0.3, 0, 0.3), (0.12, 0.125, 0.115)), L((0.36, 0, 0.27), (0.45, 0, 0.25), 0.06, 0.035), L((-0.2, 0, 0.02), (-0.28, 0, 0.04), 0.1, 0.06)]
        for s in (-1, 1):
            pr += [B((0.27, 0.11 * s, 0.24), (0.06, 0.05, 0.07)), L((0.27, 0.07 * s, 0.38), (0.25, 0.1 * s, 0.56), 0.05, 0.006),
                   B((-0.14, 0.08 * s, -0.02), (0.11, 0.07, 0.12))]
        def paint(x, y_, z):
            if z > 0.5: return (0.08, 0.06, 0.05)
            if x > 0.37 and z < 0.275: return WT
            if x > 0.2 and abs(y_) > 0.1 and z < 0.27: return WT
            if x > 0.02 and abs(y_) < 0.09 and z < 0.12 - 0.4 * abs(y_) and z < 0.2: return WT
            return OG
        body = fused(name + "_body", pr, paint, r, (0, 0, bz), h=0.007)
        for s in (-1, 1): eye(body, (0.385, 0.06 * s, 0.325), 0.026, s)
        ball(body, (0.485, 0, 0.255), (0.02, 0.022, 0.018), vinyl((0.05, 0.04, 0.04), 0.2))
        bpy.ops.mesh.primitive_torus_add(major_segments=32, minor_segments=10, major_radius=0.088, minor_radius=0.016); col_ = bpy.context.object
        col_.data.shade_smooth(); col_.parent = body; col_.location = (0.235, 0, 0.16); col_.rotation_euler = (0, math.radians(-25), 0)
        col_.data.materials.append(vinyl((0.3, 0.38, 0.48), 0.5))
        ball(body, (0.315, 0, 0.11), (0.012, 0.026, 0.026), vinyl((1.0, 0.8, 0.25), 0.25))
        tail = fused(name + "_tail", [L((0, 0, 0), (-0.18, 0, 0.08), 0.05, 0.09), L((-0.18, 0, 0.08), (-0.36, 0, 0.2), 0.09, 0.03)],
                     lambda x, y_, z: WT if x < -0.26 else OG, body, (-0.28, 0, 0.04), h=0.007)
        hips = [(0.16, 0.075), (-0.16, 0.08)]; leg_paint = lambda x, y_, z: WT if z < -0.17 else OG
    legs = []
    for fx, fy in hips:
        for s in (-1, 1):
            lp = [L((0, 0, 0), (0, 0, -LL * 0.5), lr * 1.15, lr * 0.95), L((0, 0, -LL * 0.5), (0.0, 0, -LL + lr * 0.5), lr * 0.95, lr * 0.85),
                  B((0.035, 0, -LL + lr * 0.45), (lr * 1.6, lr * 1.15, lr * 0.55))]
            for t_ in (-1, 0, 1): lp.append(B((0.035 + lr * 1.4, t_ * lr * 0.6, -LL + lr * 0.35), (lr * 0.45, lr * 0.36, lr * 0.38)))
            legs.append(fused(name + "_leg", lp, leg_paint, body, (fx, fy * s, -0.04 if kind != "axolotl" else -0.03), h=0.006))
    legs = [legs[1], legs[0], legs[3], legs[2]] if False else legs
    return dict(kind="pet", root=r, body=body, legs=legs, wings=wings, tail=tail, x0=x0, low=kind == "axolotl", sc=1.0, bz=bz)

def make_slime_king(x0, y):
    r = bpy.data.objects.new("SlimeKing", None); bpy.context.scene.collection.objects.link(r); r.location = (x0, y, 0)
    PU, PL, GR = (0.55, 0.26, 0.72), (0.74, 0.48, 0.9), (0.4, 0.85, 0.25)
    pr = [B((0, 0, 0), (0.85, 0.9, 0.7)), B((0, 0, 0.34), (0.6, 0.63, 0.5)), B((0.2, 0.3, 0.2), (0.4, 0.4, 0.4)), B((-0.3, -0.25, 0.15), (0.45, 0.45, 0.4))]
    for i in range(12):
        a = i * math.pi / 6; rr = 0.86 + 0.08 * math.sin(i * 2.3)
        pr.append(B((rr * math.cos(a), rr * 1.05 * math.sin(a), -0.6), (0.3, 0.3, 0.15 + 0.03 * math.sin(i))))
    def paint(x, y_, z):
        if z < -0.42: return GR
        rad = math.hypot(x, y_ / 1.05); ang = math.atan2(y_, x)
        if rad > 0.6 and z < 0.05 + 0.25 * math.cos(6 * ang) and math.cos(6 * ang) > 0.55: return GR
        t = max(0.0, min(1.0, (z + 0.2) / 0.9)); return tuple(PU[i] + (PL[i] - PU[i]) * t * t for i in range(3))
    body = fused("SlimeKing_body", pr, paint, r, (0, 0, 0.75), h=0.022, rough=0.45, coat=0.0, emit=0.15)
    gm = vinyl((0.45, 1.0, 0.4), 0.3, emit=7)
    for s in (-1, 1):
        e = ball(body, (0.72, 0.27 * s, 0.26), (0.1, 0.17, 0.13), gm); e.rotation_euler = (s * 0.45, 0, 0)
        ball(body, (0.8, 0.27 * s, 0.24), (0.04, 0.07, 0.08), EYE_MAT())
        br = ball(body, (0.74, 0.27 * s, 0.42), (0.05, 0.2, 0.035), vinyl((0.3, 0.1, 0.42), 0.7)); br.rotation_euler = (s * 0.5, 0, 0)
    sm = [L((0.9 - 0.25 * (0.09 * q) ** 2 * 6, 0.09 * q, -0.02 - 0.05 * q * q / 9 * 3), (0.9 - 0.25 * (0.09 * (q + 1)) ** 2 * 6, 0.09 * (q + 1), -0.02 - 0.05 * (q + 1) ** 2 / 9 * 3), 0.03, 0.03) for q in range(-3, 3)]
    fused("SlimeKing_smile", sm, lambda *a: (0.12, 0.04, 0.18), body, h=0.008)
    gold = vinyl((1.0, 0.76, 0.2), 0.22)
    bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=0.33, depth=0.16); c = bpy.context.object; c.data.shade_smooth()
    bv = c.modifiers.new("b", "BEVEL"); bv.width = 0.02; bv.segments = 3
    c.parent = body; c.location = (0, 0, 0.84); c.data.materials.append(gold)
    for i in range(6):
        a = i * math.pi / 3
        bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.085, radius2=0.012, depth=0.22); k = bpy.context.object; k.data.shade_smooth()
        k.parent = c; k.location = (0.29 * math.cos(a), 0.29 * math.sin(a), 0.16); k.data.materials.append(gold)
        ball(k, (0, 0, 0.12), (0.03, 0.03, 0.03), gold, 12)
        ball(c, (0.335 * math.cos(a + math.pi / 6), 0.335 * math.sin(a + math.pi / 6), 0.0), (0.03, 0.03, 0.04), vinyl(((0.9, 0.15, 0.2), (0.2, 0.5, 0.95))[i % 2], 0.15, emit=0.6), 12)
    return dict(kind="slime", root=r, body=body, x0=x0, sc=1.0)

def blob_tree(x, y, h=1.0, seed=0):
    import random as _r; rd = _r.Random(seed)
    tr = fused("Trunk", [L((0, 0, 0), (0, 0, 0.9 * h), 0.14, 0.09), L((0, 0, 0.6 * h), (0.18, 0.05, 1.0 * h), 0.06, 0.04), B((0, 0, 0.02), (0.2, 0.2, 0.06))],
               lambda x_, y_, z: (0.42 + 0.06 * math.sin(z * 40), 0.28, 0.16), None, (x, y, 0), h=0.03, rough=0.9)
    pr = [B((0, 0, 1.45 * h), (0.62, 0.62, 0.55))]
    for i in range(5):
        a = i * 1.26 + rd.random(); pr.append(B((0.4 * math.cos(a), 0.4 * math.sin(a), (1.2 + 0.35 * rd.random()) * h), (0.42, 0.42, 0.38)))
    g = rd.uniform(-0.05, 0.05)
    fused("Crown", pr, lambda x_, y_, z: (0.22 + g + 0.1 * (z - 1.2 * h), 0.6 + g + 0.16 * (z - 1.2 * h), 0.24), tr, h=0.045, rough=0.85)
    return tr
