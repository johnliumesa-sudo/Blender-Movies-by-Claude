"""Sculpt-first procedural humans for "Gimkit: The Movie" (Blender 4.5, pure Python, no assets).

    import model
    out = model.build_human(model.JACK, name="Jack", location=(0, 0, 0))
    out["armature"], out["meshes"], out["face"]

Every part is sculpted as a signed-distance volume (hs_sdf.py), meshed with Surface Nets,
reduced with collapse decimation to a gently faceted surface, and skinned with an analytic
weight field that is shared by every layer (skin, shirt, hoodie ...), so layers move together.
See README.md and SPEC_DOC.
"""
import bpy, bmesh, math, os, sys, time
import numpy as np
from mathutils import Vector, Matrix, Quaternion

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)
import hs_sdf as S

F = np.float32
ss = S.smoothstep


# =============================================================================================== spec
SPEC_DOC = """
SPEC FIELDS  (lengths in metres, colours are sRGB 0..1 triples; every field except height/head is optional)

height        float   floor to the top of the skull (hair adds a little)
head          dict    height (chin to top of skull), width (ear to ear, without ears)
                      Everything below the chin is sculpted at Jack's scale and the finished character is scaled
                      uniformly by (height - head.height) / 1.140, so the head size is independent of the body size:
                      kids = big head on a small body, adults = the same head on a body scaled 1.3x.
body          dict    proportions, as fractions of the chin height: neck_base .925, shoulder_z .912, chest .80,
                      spine .68, hips .585, hip_joint .535, knee .300, ankle .068; and widths/lengths in Jack-scale
                      metres: shoulder_y .135, hip_y .089, upper_arm .200, fore_arm .200, hand .160, foot .135
skin          colour
face          dict    feature parameters in head units (see head_params): eye_y eye_z eye_r eye_w eye_up eye_lo
                      eye_tilt iris pupil brow_z brow_len brow_thick brow_tilt nose_z nose_len nose_w mouth_z
                      mouth_w lip jaw_slope chin_w cheek ear_z ear_h ear_out neck_r
eyes          dict    iris (colour), lash (colour)
brow_color    colour  default: hair colour darkened
hair          dict    style (key of HAIR_STYLES, None = bald), color, volume (1.0), length (1.0), seed, tris
hand          dict    roll (deg, 35 = relaxed palm-down), thick (1.0)
fingers       bool    False = mitten weights (no finger bones) for background extras
detail        float   triangle budget multiplier: 1.0 hero (~22k tris), 0.4 background extra (~9k)
head_tris, hand_tris  int   explicit budgets
garments      list of dicts, drawn inside-out. Common keys: type, color, tris
    type "hoodie" / "jacket" / "top"   (garment_top)
         hood (True), open (True: V opening + zip), zip (True), pocket (True: kangaroo pocket),
         cords (= hood), sleeve "long" | "short" | "none" (bare forearms / arms are sculpted to match),
         sleeve_len, rib (hem band height, 0 = none), rib_color, zip_color, zip_tape_color, cord_color,
         width, depth_front, depth_back, sleeve_r, sleeve_r_cuff, hem (z of the hem), v_width, crumple
    type "tee_collar"                  the visible collar / chest of a T-shirt under an open top: color
    type "jeans" / "trousers"          (garment_jeans)  cuffs (True: turned-up cuffs), cuff_color, seams (True),
         seam_color, waist, cuff_z, cuff_h, hip_w, thigh_r, knee_r, ankle_r, crumple
    type "sneakers"                    (garment_sneakers) color, accent, rubber, lace_color, laces (True),
         length, width, top, sole_h
accessories   list of dicts: type "headphones" (color, cushion_color, cup_r)

New garment / hair / accessory kinds are plain functions registered in GARMENTS, HAIR_STYLES, ACCESSORIES.
"""

JACK = dict(
    height=1.452,                 # floor to top of the skull (hair adds to this)
    head=dict(height=0.312, width=0.262),
    skin=(0.93, 0.74, 0.60),
    hair=dict(style="spiky", color=(0.43, 0.28, 0.19)),
    eyes=dict(iris=(0.26, 0.19, 0.15)),
    garments=[
        dict(type="tee_collar", color=(0.62, 0.63, 0.64)),
        dict(type="hoodie", color=(0.25, 0.41, 0.62)),
        dict(type="jeans", color=(0.27, 0.40, 0.56), cuff_color=(0.37, 0.50, 0.64)),
        dict(type="sneakers", color=(0.60, 0.61, 0.63), accent=(0.36, 0.55, 0.80)),
    ],
    accessories=[dict(type="headphones")],
)


def lin(c):
    """sRGB triple -> linear RGBA."""
    return tuple(((x / 12.92) if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in c[:3]) + (1.0,)


# =============================================================================================== mesh utilities
def _link(obj, coll=None):
    (coll or bpy.context.scene.collection).objects.link(obj)
    return obj


def mesh_from(name, verts, faces):
    """numpy verts (N,3) + faces (M,3|4) -> bpy mesh."""
    me = bpy.data.meshes.new(name)
    verts = np.asarray(verts, F); faces = np.asarray(faces, np.int32)
    n = faces.shape[1]
    me.vertices.add(len(verts)); me.vertices.foreach_set("co", verts.ravel())
    me.loops.add(faces.size); me.polygons.add(len(faces))
    me.loops.foreach_set("vertex_index", faces.ravel())
    me.polygons.foreach_set("loop_start", np.arange(0, faces.size, n, dtype=np.int32))
    me.polygons.foreach_set("loop_total", np.full(len(faces), n, np.int32))
    me.update(calc_edges=True)
    return me


def mesh_from_polys(name, verts, polys):
    """Mixed polygon list -> mesh (used by the hand-built low poly parts)."""
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(map(float, v)) for v in verts], [], [tuple(int(i) for i in p) for p in polys])
    me.update()
    return me


def get_co(me):
    co = np.empty(len(me.vertices) * 3, F); me.vertices.foreach_get("co", co)
    return co.reshape(-1, 3)


def set_co(me, co):
    me.vertices.foreach_set("co", np.asarray(co, F).ravel()); me.update()


def face_centers(me):
    c = np.empty(len(me.polygons) * 3, F); me.polygons.foreach_get("center", c)
    return c.reshape(-1, 3)


def _apply_modifier_stack(obj):
    dg = bpy.context.evaluated_depsgraph_get()
    ev = obj.evaluated_get(dg)
    new = bpy.data.meshes.new_from_object(ev, preserve_all_data_layers=True, depsgraph=dg)
    old = obj.data
    obj.modifiers.clear()
    obj.data = new
    new.name = old.name
    bpy.data.meshes.remove(old)
    return obj


def decimate(obj, tris, protect=None, protect_gain=3.0, sym=False):
    """Collapse-decimate obj to about `tris` triangles.

    protect: optional fn(co Nx3) -> weights 0..1; where 1 the mesh keeps `protect_gain` times the
    triangle density of the rest (used around joints and facial features so they deform cleanly).
    """
    me = obj.data
    nt = sum(p.loop_total - 2 for p in me.polygons)
    if protect is None:
        m = obj.modifiers.new("dec", "DECIMATE"); m.ratio = min(1.0, tris / max(nt, 1)); m.use_collapse_triangulate = True
        m.use_symmetry = sym; m.symmetry_axis = "Y"
        return _apply_modifier_stack(obj)
    co = get_co(me)
    w = np.clip(protect(co), 0, 1)
    frac = float(w.mean())                                      # share of the surface that is protected
    # pass 1: everything down to the protected density
    dens_lo = tris / (frac * protect_gain + (1 - frac))          # triangles if everything were "unprotected"
    t1 = dens_lo * protect_gain
    m = obj.modifiers.new("dec", "DECIMATE"); m.ratio = min(1.0, t1 / max(nt, 1)); m.use_collapse_triangulate = True
    m.use_symmetry = sym; m.symmetry_axis = "Y"
    _apply_modifier_stack(obj)
    me = obj.data
    co = get_co(me); w = np.clip(protect(co), 0, 1)
    vg = obj.vertex_groups.new(name="_coarse")
    idx = np.nonzero(w < 0.5)[0]
    if len(idx):
        vg.add([int(i) for i in idx], 1.0, "REPLACE")
        nt = len(me.polygons)
        m = obj.modifiers.new("dec", "DECIMATE"); m.ratio = min(1.0, tris / max(nt, 1)); m.use_collapse_triangulate = True
        m.vertex_group = "_coarse"; m.use_symmetry = sym; m.symmetry_axis = "Y"
        _apply_modifier_stack(obj)
    obj.vertex_groups.remove(obj.vertex_groups["_coarse"])
    return obj


def field_object(name, fld, tris, mat=None, protect=None, protect_gain=3.0, keep=None, sym=False):
    """Mesh a Field, optionally drop faces (keep(face_centres) -> bool mask), decimate, flat shade."""
    v, q = fld.mesh()
    if keep is not None:
        fc = v[q].mean(1)
        q = q[keep(fc)]
        used = np.zeros(len(v), bool); used[q.ravel()] = True
        remap = np.cumsum(used) - 1
        v = v[used]; q = remap[q]
    me = mesh_from(name, v, q)
    obj = _link(bpy.data.objects.new(name, me))
    decimate(obj, tris, protect, protect_gain, sym)
    obj.data.shade_flat()
    if mat is not None:
        obj.data.materials.append(mat)
    return obj


def crumple(obj, amp, scale=0.05, seed=0.0, mask=None):
    """Push vertices along their normals by a smooth pseudo-random amount: turns a smooth decimated surface into
    the gently faceted, hand-made low-poly look. mask(co) -> 0..1 limits where."""
    me = obj.data; co = get_co(me).astype(np.float64)
    nr = np.empty(len(me.vertices) * 3, F); me.vertices.foreach_get("normal", nr); nr = nr.reshape(-1, 3)
    p = co / scale + seed
    n = (np.sin(p[:, 0] * 1.7 + p[:, 1] * 2.9 + 1.3) * np.sin(p[:, 1] * 2.3 - p[:, 2] * 1.9 + 0.7) +
         np.sin(p[:, 2] * 3.1 + p[:, 0] * 2.1 + 2.1) * 0.8 + np.sin(p[:, 0] * 5.3 - p[:, 1] * 4.7 + p[:, 2] * 6.1) * 0.6) / 2.4
    if mask is not None:
        n = n * mask(co)
    set_co(me, co + nr * (n * amp)[:, None])


def tri_count(obj):
    return sum(p.loop_total - 2 for p in obj.data.polygons)


# =============================================================================================== materials
_MATS = {}


def material(name, color, rough=0.8, sss=0.0, sss_radius=(0.012, 0.005, 0.003), sheen=0.0, spec=0.25, emit=0.0):
    """Matte principled material (cached by name)."""
    if name in _MATS and _MATS[name].name in bpy.data.materials:
        return _MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = lin(color)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = spec
    b.inputs["Coat Weight"].default_value = 0.0
    if sss > 0:
        b.inputs["Subsurface Weight"].default_value = sss
        b.inputs["Subsurface Radius"].default_value = sss_radius
        b.inputs["Subsurface Scale"].default_value = 1.0
    if sheen > 0:
        b.inputs["Sheen Weight"].default_value = sheen
        b.inputs["Sheen Roughness"].default_value = 0.6
    if emit > 0:
        b.inputs["Emission Color"].default_value = lin(color); b.inputs["Emission Strength"].default_value = emit
    m.diffuse_color = lin(color)
    _MATS[name] = m
    return m


# =============================================================================================== proportions
def skeleton(spec):
    """Joint positions (world, metres) for a spec. Facing +X, +Y is the character's left, Z up."""
    H = spec["height"]; hd = spec["head"]; hh = hd["height"]
    b = dict(neck_base=0.925, shoulder_z=0.912, chest=0.80, spine=0.68, hips=0.585, hip_joint=0.535, knee=0.300,
             ankle=0.068, shoulder_y=0.135, hip_y=0.089, upper_arm=0.200, fore_arm=0.200, hand=0.160, foot=0.135)
    b.update(spec.get("body", {}))
    cz = H - hh                                                 # chin height
    J = {}
    J["chin_z"] = cz; J["hh"] = hh; J["top_z"] = H
    J["Hips"] = np.array([0.0, 0, b["hips"] * cz]); J["Spine"] = np.array([0.0, 0, b["spine"] * cz])
    J["Chest"] = np.array([0.0, 0, b["chest"] * cz]); J["Neck"] = np.array([-0.012, 0, b["neck_base"] * cz])
    J["Head"] = np.array([-0.016, 0, cz + 0.07 * hh]); J["HeadTop"] = np.array([-0.016, 0, H])
    sz = b["shoulder_z"] * cz
    for s, sg in (("L", 1.0), ("R", -1.0)):
        sy = b["shoulder_y"]
        J["Clav_" + s] = np.array([-0.005, 0.025 * sg, sz + 0.012])
        J["UpperArm_" + s] = np.array([-0.005, sy * sg, sz])
        J["ForeArm_" + s] = np.array([-0.005, (sy + b["upper_arm"]) * sg, sz])
        J["Hand_" + s] = np.array([-0.005, (sy + b["upper_arm"] + b["fore_arm"]) * sg, sz])
        J["HandEnd_" + s] = np.array([-0.005, (sy + b["upper_arm"] + b["fore_arm"] + b["hand"]) * sg, sz])
        hy = b["hip_y"]
        J["Thigh_" + s] = np.array([0.0, hy * sg, b["hip_joint"] * cz])
        J["Shin_" + s] = np.array([0.004, hy * sg * 0.985, b["knee"] * cz])
        J["Foot_" + s] = np.array([-0.004, hy * sg * 0.965, b["ankle"] * cz])
        J["Toe_" + s] = np.array([b["foot"] * 0.62, hy * sg * 0.965, 0.022])
        J["ToeEnd_" + s] = np.array([b["foot"], hy * sg * 0.965, 0.022])
    J["b"] = b
    return J


# =============================================================================================== head sculpt
class HeadFrame:
    """Normalised head space: x forward, y left, z up; chin at z=0, top of skull at z=1 (unit = head height)."""
    def __init__(self, J, spec):
        hd = spec["head"]
        self.hh = hd["height"]; self.cz = J["chin_z"]; self.hx = 0.012
        self.wy = hd.get("width", 0.79 * self.hh) / (0.79 * self.hh)

    def P(self, x, y, z):
        return np.array([self.hx + self.hh * x, self.hh * self.wy * y, self.cz + self.hh * z])

    def r(self, v):
        return np.asarray(v, float) * self.hh

    def N(self, p):
        """world -> normalised"""
        p = np.asarray(p, float)
        return np.stack([(p[..., 0] - self.hx) / self.hh, p[..., 1] / (self.hh * self.wy), (p[..., 2] - self.cz) / self.hh], -1)


def head_params(spec):
    """Facial feature parameters in normalised head units (overridable through spec['face'])."""
    f = dict(
        eye_y=0.180, eye_z=0.425, eye_x=0.236, eye_r=0.118,     # eyeball centre and radius
        eye_w=0.090, eye_up=0.052, eye_lo=0.036, eye_tilt=3.0,   # almond opening: half width, sagittas, tilt (deg)
        iris=0.044, pupil=0.021,                                 # iris / pupil radius
        brow_z=0.535, brow_len=0.100, brow_thick=0.036, brow_tilt=2.0,
        nose_z=0.285, nose_len=0.055, nose_w=0.040,
        mouth_z=0.172, mouth_w=0.082, lip=0.9,
        jaw_slope=1.0, chin_w=0.15, cheek=0.8,
        ear_z=0.335, ear_h=0.105, ear_out=1.0,
        neck_r=0.168,
    )
    f.update(spec.get("face", {}))
    return f


def almond2d(dy, dz, w, up, lo, tilt, k):
    """2D distance-like field of an almond (vesica) eye opening in the y-z plane, outer corner raised by tilt."""
    t = math.radians(tilt)
    y = dy * math.cos(t) + dz * math.sin(t); z = -dy * math.sin(t) + dz * math.cos(t)
    Ru = (w * w + up * up) / (2 * up); Rl = (w * w + lo * lo) / (2 * lo)
    du = np.sqrt(y * y + (z - (up - Ru)) ** 2) - Ru          # inside the upper-lid circle
    dl = np.sqrt(y * y + (z - (Rl - lo)) ** 2) - Rl          # inside the lower-lid circle
    return S.smax(du, dl, k)


def sculpt_head(J, spec, h=0.0015):
    """Head + neck + top of the chest as one skin volume. Returns (Field, info)."""
    hf = HeadFrame(J, spec); fp = head_params(spec); P, r = hf.P, hf.r
    lo = P(-0.52, 0, 0); hi = P(0.56, 0.52, 1.04)
    lo[2] = J["Neck"][2] - 0.085; hi[1] = max(hi[1], 0.125)
    f = S.Field(lo, hi, h, sym=True)

    # --- big masses
    f.add(S.Ellipsoid(P(-0.045, 0, 0.605), r((0.425, 0.39, 0.395))))                         # cranium
    f.add(S.Ellipsoid(P(0.050, 0, 0.300), r((0.325, 0.372, 0.365))), k=r(0.12))             # face mass
    # jaw: two slanted planes carve the cheeks down to a small chin, one plane flattens under the jaw
    cw, slope = fp["chin_w"], fp["jaw_slope"]
    n = np.array([0.10, 1.0, -slope])
    f.isect(S.Plane(P(0.1, cw, 0.0), n), k=r(0.11))
    f.isect(S.Plane(P(0.25, 0, 0.004), (0.12, 0, -1.0)), k=r(0.07))
    f.isect(S.Plane(P(0.392, 0, 0.30), (1.0, 0, -0.10)), k=r(0.10))                          # flat-ish face plane
    f.add(S.Ellipsoid(P(0.300, 0, 0.060), r((0.060, 0.100, 0.050))), k=r(0.08))             # chin
    ck = fp["cheek"]
    f.add(S.Ellipsoid(P(0.215, 0.205, 0.27), r((0.10 * ck, 0.10 * ck, 0.12))), k=r(0.16))     # cheeks
    f.add(S.Capsule(P(0.315, 0.0, 0.575), P(0.275, 0.265, 0.560), r(0.040)), k=r(0.11))      # brow ridge
    f.sub(S.Ellipsoid(P(0.475, 0.185, 0.43), r((0.07, 0.14, 0.085))), k=r(0.09))             # eye socket plane
    # --- neck and the top of the torso (hidden under the collar)
    nr = fp["neck_r"]
    nb = J["Neck"]
    f.add(S.Capsule(P(-0.075, 0, 0.16), (nb[0] - 0.004, 0, nb[2] - 0.02), r(nr), r(nr * 1.06)), k=r(0.05))
    f.add(S.Ellipsoid((nb[0] + 0.004, 0, nb[2] - 0.058), (0.070, 0.115, 0.055)), k=0.035)       # chest top (hidden)
    f.add(S.Capsule(P(-0.02, 0.10, 0.02), (nb[0] + 0.05, 0.022, nb[2] - 0.005), r(0.035), r(0.03)), k=r(0.05))  # sterno-mastoid

    # --- nose
    nz, nl, nw = fp["nose_z"], fp["nose_len"], fp["nose_w"]
    f.add(S.Capsule(P(0.345, 0, nz + 0.10), P(0.385 + nl * 0.35, 0, nz + 0.03), r(0.017), r(0.026)), k=r(0.06))   # bridge
    f.add(S.Ellipsoid(P(0.385 + nl * 0.42, 0, nz + 0.008), r((0.032, 0.034, 0.028))), k=r(0.03))            # tip
    f.add(S.Sphere(P(0.380 + nl * 0.10, nw, nz - 0.002), r(0.021)), k=r(0.03))                               # wing
    # flat underside of the nose (a crisp plane, as in the reference)
    f.sub(S.Box(P(0.50, 0, nz - 0.072), r((0.10, 0.085, 0.047)), r=r(0.01), rot=(0, -12, 0)), k=r(0.010))

    # --- lips and mouth (sculpted ajar; closed later by rotating the jaw-weighted vertices)
    mz, mw, lp = fp["mouth_z"], fp["mouth_w"], fp["lip"]
    f.add(S.Ellipsoid(P(0.340, 0, mz + 0.004), r((0.020 * lp, mw * 1.25, 0.050))), k=r(0.08))    # muzzle: one soft plane for both lips
    f.add(S.Ellipsoid(P(0.352, 0, mz - 0.024), r((0.014 * lp, mw * 0.62, 0.016))), k=r(0.03))    # lower lip
    f.sub(S.Capsule(P(0.415, 0, mz + 0.045), P(0.43, 0, mz + 0.085), r(0.008)), k=r(0.02))       # philtrum
    def lip_groove(X, Y, Z):                                                                      # the closed lip line
        zn = (Z - F(hf.cz)) / F(hf.hh) - F(mz); yn = Y / F(hf.hh * hf.wy)
        m = np.exp(-(zn / F(0.007)) ** 2) * ss(mw * 1.05, mw * 0.80, np.abs(yn)) * (X > F(P(0.2, 0, 0)[0]))
        return (-m * F(r(0.006))).astype(F)
    f.displace(lip_groove, P(0.2, -mw * 1.2, mz - 0.03), P(0.5, mw * 1.2, mz + 0.03))
    info = dict(hf=hf, fp=fp)

    # --- eyes: lid bulge, eyeball pocket, almond opening
    ex, ey, ez, er = fp["eye_x"], fp["eye_y"], fp["eye_z"], fp["eye_r"]
    ec = P(ex, ey, ez)
    f.add(S.Sphere(ec, r(er + 0.021)), k=r(0.035))
    pocket = r(er + 0.008)
    w, up, lw = r(fp["eye_w"]) * hf.wy, r(fp["eye_up"]), r(fp["eye_lo"])

    def eye_cut(X, Y, Z):
        dx, dy, dz = X - F(ec[0]), Y - F(ec[1]), Z - F(ec[2])
        ball = np.sqrt(dx * dx + dy * dy + dz * dz) - F(pocket)
        ball = np.maximum(ball, F(r(er * 0.45)) - dx)                                # only the front of the pocket
        alm = almond2d(dy, dz, w, up, lw, fp["eye_tilt"], r(0.012))
        alm = np.maximum(alm, F(r(er * 0.5)) - dx)
        return np.minimum(ball, alm)
    f.sub(S.Fn(eye_cut, ec - r(0.16), ec + r(0.30)), k=r(0.006))
    info["eye_c"] = ec; info["eye_r"] = r(er)

    # --- ears
    ezn, eh, eo = fp["ear_z"], fp["ear_h"], fp["ear_out"]
    R = S.rot_xyz(4, -8, 20)
    f.add(S.Ellipsoid(P(-0.035, 0.375 + 0.035 * eo, ezn), r((0.070, 0.026, eh)), rot=R), k=r(0.035))
    f.sub(S.Ellipsoid(P(-0.015, 0.405 + 0.040 * eo, ezn + 0.005), r((0.040, 0.020, eh * 0.66)), rot=R), k=r(0.012))
    return f, info


# =============================================================================================== eyes, lids, brows
def _almond_edges(fp, hf, ys):
    """Upper and lower lid margin heights (metres, eye-local) for lateral offsets ys (metres, +y = outward)."""
    r = hf.r
    w, up, lo = r(fp["eye_w"]) * hf.wy, r(fp["eye_up"]), r(fp["eye_lo"])
    zs = np.linspace(-r(0.12), r(0.12), 961)
    A = almond2d(ys[:, None], zs[None, :], w, up, lo, fp["eye_tilt"], r(0.012)) < 0
    any_ = A.any(1)
    zu = np.where(any_, zs[np.argmax(A[:, ::-1], 1) * -1 - 1], np.nan)
    zl = np.where(any_, zs[np.argmax(A, 1)], np.nan)
    # outside the corners: collapse both edges onto the corner height
    idx = np.nonzero(any_)[0]
    i0, i1 = idx[0], idx[-1]
    zc0 = 0.5 * (zu[i0] + zl[i0]); zc1 = 0.5 * (zu[i1] + zl[i1])
    zu[:i0] = zl[:i0] = zc0; zu[i1 + 1:] = zl[i1 + 1:] = zc1
    return zu, zl


def build_eye(name, hf, fp, ec, side, mats):
    """Eyeball (sclera / iris / pupil rings) with its pole along +X. Returns object (verts in world space)."""
    R = hf.r(fp["eye_r"]); ri, rp = hf.r(fp["iris"]), hf.r(fp["pupil"])
    ti, tp = math.asin(ri / R), math.asin(rp / R)
    rings = [tp * 0.5, tp, tp + 0.004 / R * 0 + (ti - tp) * 0.5, ti, ti + 0.04] + list(np.linspace(ti + 0.14, 1.75, 9))
    seg = 20
    V = [(R, 0, 0)]; Fc = []; mat = []
    for t in rings:
        for j in range(seg):
            a = 2 * math.pi * j / seg
            V.append((R * math.cos(t), R * math.sin(t) * math.cos(a), R * math.sin(t) * math.sin(a)))
    for j in range(seg):
        Fc.append((0, 1 + j, 1 + (j + 1) % seg)); mat.append(2)
    for i in range(len(rings) - 1):
        m = 2 if i < 1 else (1 if i < 3 else 0)
        for j in range(seg):
            a = 1 + i * seg + j; b = 1 + i * seg + (j + 1) % seg
            Fc.append((a, a + seg, b + seg, b)); mat.append(m)
    V = np.array(V) + np.array([ec[0], ec[1] * side, ec[2]])
    me = mesh_from_polys(name, V, Fc)
    for m in mats:
        me.materials.append(m)
    me.polygons.foreach_set("material_index", mat)
    me.shade_smooth()
    return _link(bpy.data.objects.new(name, me))


def build_lids(name, hf, fp, ec, side, mats, cols=17):
    """Upper + lower eyelid shells with a lash bar on the upper one. Shape keys: Basis (open), 'close' (shut),
    'bulge' (keeps the linear blend on the sphere half way), 'wide' (opened further)."""
    r = hf.r
    R = r(fp["eye_r"] + 0.004); Rout = r(fp["eye_r"] + 0.026)
    w = r(fp["eye_w"]) * hf.wy
    ys = np.linspace(-w * 1.04, w * 1.10, cols)
    zu, zl = _almond_edges(fp, hf, ys)
    beta = np.arcsin(np.clip(ys / R, -0.98, 0.98))
    au = np.arcsin(np.clip(zu / (R * np.cos(beta)), -0.98, 0.98))
    al = np.arcsin(np.clip(zl / (R * np.cos(beta)), -0.98, 0.98))
    lash = 0.11                                               # angular height of the lash bar (rad)

    def pt(rad, b, a):
        return np.stack([rad * np.cos(b) * np.cos(a), rad * np.sin(b), rad * np.cos(b) * np.sin(a)], -1)
    V = {"open": [], "close": [], "wide": [], "squint": []}; Fc = []; mat = []
    gapa = au - al
    rows_u = 7
    span_o, top = 0.36, au + 0.42

    def add_grid(rows, fn_states, m, flip):
        base = len(V["open"])
        for st in V:
            for i in range(rows):
                V[st].extend(fn_states(st, i / (rows - 1)))
        for i in range(rows - 1):
            for j in range(cols - 1):
                a = base + i * cols + j
                q = (a, a + 1, a + cols + 1, a + cols)
                Fc.append(q[::-1] if flip else q); mat.append(m)
    # upper lid skin: row 0 = lid edge (top of the lash bar), last row hidden above
    def upper(st, u):
        e = {"open": au - 0.01, "close": al + lash * 0.55, "wide": au + 0.10, "squint": au - 0.01 - 0.17 * gapa}[st]
        a = e + u * (top - e)
        return pt(R, beta, a)
    add_grid(rows_u, upper, 0, False)
    # lash bar: a dark strip hanging from the lid edge, standing proud to the skin surface
    def bar(st, u):
        e = {"open": au - 0.01, "close": al + lash * 0.55, "wide": au + 0.10, "squint": au - 0.01 - 0.17 * gapa}[st]
        th = lash * np.clip(1.0 - np.clip(-ys / w, 0, 1) ** 2 * 0.75 - np.clip(ys / w - 0.8, 0, 1) * 1.5, 0.2, 1.0) * (0.55 if st == "close" else 1.0)
        lo_a = e - th
        seq = [(R, e), (Rout, e), (Rout, lo_a), (R, lo_a)]
        k = min(int(u * 3 + 1e-6), 3)
        return pt(seq[k][0], beta, seq[k][1])
    add_grid(4, bar, 1, True)
    # lower lid skin
    def lower(st, u):
        e = {"open": al + 0.0, "close": al + lash * 0.02, "wide": al - 0.03, "squint": al + 0.30 * gapa}[st]
        a = e - u * 0.40
        return pt(R, beta, a)
    add_grid(5, lower, 0, True)
    c = np.array([ec[0], ec[1] * side, ec[2]])
    P = {k: np.array(v) for k, v in V.items()}
    if side < 0:
        for k in P:
            P[k][:, 1] *= -1
        Fc = [q[::-1] for q in Fc]
    me = mesh_from_polys(name, P["open"] + c, Fc)
    for m in mats:
        me.materials.append(m)
    me.polygons.foreach_set("material_index", mat)
    me.shade_smooth()
    ob = _link(bpy.data.objects.new(name, me))
    ob.shape_key_add(name="Basis")
    for kname in ("close", "wide", "squint"):
        k = ob.shape_key_add(name=kname); k.data.foreach_set("co", (P[kname] + c).astype(F).ravel())
    # half-way correction so a linear blend stays on the eyeball instead of cutting through it
    mid = 0.5 * (P["open"] + P["close"]); rad = np.linalg.norm(P["open"], axis=1, keepdims=True)
    midn = mid / np.linalg.norm(mid, axis=1, keepdims=True) * rad
    k = ob.shape_key_add(name="bulge"); k.data.foreach_set("co", (P["open"] + (midn - mid) + c).astype(F).ravel())
    return ob


def build_brow(name, hf, fp, head_field, side, mat):
    """Thick tapered eyebrow lying on the brow ridge. Shape keys: up, down, angry, sad."""
    r = hf.r
    n = 7
    L = fp["brow_len"]; th = fp["brow_thick"]; tilt = math.radians(fp["brow_tilt"])
    ey, ez = fp["eye_y"], fp["brow_z"]

    def make(dz_in=0.0, dz_out=0.0, rot=0.0, dz=0.0):
        t = np.linspace(-1, 1, n)                                    # inner -> outer
        arch = 0.012 * (1 - t * t)
        y = ey + 0.005 + t * L
        z = ez + arch - np.tan(tilt + rot) * (t * L) + dz + dz_in * (1 - t) * 0.5 + dz_out * (1 + t) * 0.5
        half = th * (0.55 - 0.10 * t) * (1 - 0.6 * np.clip(t - 0.5, 0, 1) / 0.5)   # thick inner end, tapered tail
        rows = []
        for off, lift in ((half, 0.004), (half * 0.35, 0.011), (-half * 0.35, 0.011), (-half, 0.004)):
            pts = np.stack([np.full(n, 0.40), y, z + off], 1)
            wp = np.stack([hf.hx + hf.hh * pts[:, 0], hf.hh * hf.wy * pts[:, 1], hf.cz + hf.hh * pts[:, 2]], 1)
            # march in from the front until the skin is hit, then stand `lift` proud
            for _ in range(40):
                d = head_field.sample(wp)
                wp[:, 0] -= np.clip(d, -0.004, 0.004)
            wp[:, 0] += r(lift)
            rows.append(wp)
        P = np.concatenate(rows, 0)
        P[:, 1] *= side
        return P
    base = make()
    Fc = []
    for i in range(3):
        for j in range(n - 1):
            a = i * n + j
            q = (a, a + 1, a + n + 1, a + n)
            Fc.append(q if side > 0 else q[::-1])
    Fc.append(tuple(i * n for i in range(4)) if side < 0 else tuple(i * n for i in range(4))[::-1])
    Fc.append(tuple(i * n + n - 1 for i in range(4))[::-1] if side < 0 else tuple(i * n + n - 1 for i in range(4)))
    me = mesh_from_polys(name, base, Fc)
    me.materials.append(mat); me.shade_flat()
    ob = _link(bpy.data.objects.new(name, me))
    ob.shape_key_add(name="Basis")
    for kname, kw in (("up", dict(dz=0.030)), ("down", dict(dz=-0.022)),
                      ("angry", dict(dz_in=-0.034, dz_out=0.012)), ("sad", dict(dz_in=0.030, dz_out=-0.016))):
        k = ob.shape_key_add(name=kname); k.data.foreach_set("co", make(**kw).astype(F).ravel())
    return ob


# =============================================================================================== cloth helpers
def limb_pt(a, b, t, ang, r, up=(0, 0, 1)):
    """Point on a limb surface: t along a->b (0..1), ang degrees around the axis measured from `up`, radius r."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    u = (b - a) / np.linalg.norm(b - a)
    ref = np.asarray(up, float); ref = ref - u * np.dot(ref, u); ref /= np.linalg.norm(ref)
    bn = np.cross(u, ref); an = math.radians(ang)
    return a + (b - a) * t + (ref * math.cos(an) + bn * math.sin(an)) * r


def creases(f, lines):
    """Cloth folds as individual ridges / valleys. lines: (p0, p1, width, amp); amp > 0 raises a ridge."""
    for p0, p1, wd, amp in lines:
        cap = S.Capsule(p0, p1, wd * 2.2)

        def fn(X, Y, Z, cap=cap, wd=wd, amp=amp):
            d = cap.dist(X, Y, Z) + F(wd * 2.2)
            return (F(amp) * np.exp(-(d / F(wd)) ** 2)).astype(F)
        f.displace(fn, cap.lo, cap.hi)


# =============================================================================================== garments: tops
def top_dims(J, g):
    """Shared dimensions of an upper-body garment."""
    sh = J["UpperArm_L"]; el = J["ForeArm_L"]; wr = J["Hand_L"]
    d = dict(sh=sh, el=el, wr=wr)
    d["hem"] = g.get("hem", J["Hips"][2] - 0.012)
    d["W"] = g.get("width", sh[1] + 0.023)                  # half width of the torso
    d["Df"] = g.get("depth_front", 0.104); d["Db"] = g.get("depth_back", 0.104)
    d["rs"] = g.get("sleeve_r", 0.057)                      # sleeve radius at the shoulder
    d["rc"] = g.get("sleeve_r_cuff", 0.047)
    d["rib"] = g.get("rib", 0.034)                          # hem band height (0 = none)
    return d


def sculpt_hoodie(J, g, h=0.0025):
    """Zip hoodie: torso + sleeves (one cloth volume), hood lying on the shoulders, V opening, kangaroo pocket.
    Returns dict of Fields: body, rib (hem band + cuffs)."""
    d = top_dims(J, g); sh, el, wr = d["sh"], d["el"], d["wr"]
    W, Df, Db, hem, rib = d["W"], d["Df"], d["Db"], d["hem"], d["rib"]
    nb = J["Neck"]; sz = sh[2]
    lo = (-0.20, 0, hem - 0.012); hi = (0.165, wr[1] + 0.012, nb[2] + 0.135)
    f = S.Field(lo, hi, h, sym=True)
    z0 = hem + rib - 0.006
    st = [(z0, 0.004, 0, Df * 0.955, Db * 0.955, W * 0.955, 2.7),
          (z0 + 0.030, 0.004, 0, Df * 1.035, Db * 1.02, W * 1.012, 2.7),
          (z0 + 0.075, 0.004, 0, Df * 1.03, Db * 1.01, W * 1.01, 2.6),
          (0.5 * (z0 + sz), 0.003, 0, Df * 1.0, Db * 1.0, W * 1.0, 2.5),
          (sz - 0.105, 0.002, 0, Df * 0.99, Db * 1.02, W * 1.01, 2.4),
          (sz - 0.03, 0.0, 0, Df * 0.94, Db * 1.0, W * 0.99, 2.3),
          (sz + 0.028, -0.005, 0, Df * 0.80, Db * 0.90, W * 0.87, 2.2),
          (sz + 0.062, -0.01, 0, 0.062, 0.075, 0.092, 2.0)]
    f.add(S.Loft("z", st, cap=0.012))
    # sleeves
    rs, rc = d["rs"], d["rc"]
    a = (sh[0], sh[1] - 0.025, sz - 0.004); b = (el[0], el[1], sz - 0.002); c = (wr[0], wr[1] - 0.045, sz)
    long_ = g.get("sleeve", "long") == "long"
    f.add(S.Capsule(a, b, rs * 1.06, rs * 0.92), k=0.05)
    if long_:
        f.add(S.Capsule(b, c, rs * 0.92, rc * 1.02), k=0.02)
        f.add(S.Ellipsoid((wr[0], wr[1] - 0.052, sz - 0.002), (rc * 1.07, 0.028, rc * 1.09)), k=0.012)   # cloth gathers before the cuff
        f.isect(S.Plane((0, wr[1] - 0.028, 0), (0, 1, 0)), k=0.006)
    else:
        y_end = sh[1] + g.get("sleeve_len", 0.105)
        f.isect(S.Plane((0, y_end, 0), (0, 1, 0)), k=0.004)
        f.sub(S.Capsule((sh[0], y_end - 0.012, sz - 0.004), (sh[0], y_end + 0.05, sz - 0.004), rs * 0.80), k=0.003)   # open sleeve end
    # folds: inside of the elbow, armpit, above the cuff
    A, C_ = np.array(a), np.array(c)
    lp = lambda t, ang, k=1.0: limb_pt(A, C_, t, ang, rs * 0.92 * k)
    creases(f, [(lp(0.44, 150), lp(0.52, 230), 0.016, 0.006), (lp(0.50, 120), lp(0.58, 200), 0.013, -0.005),      # elbow, underside
                (lp(0.54, 300), lp(0.62, 20), 0.015, 0.005), (lp(0.40, 330), lp(0.46, 60), 0.014, -0.004),       # elbow, top
                (lp(0.10, 170), lp(0.22, 215), 0.018, 0.006), (lp(0.16, 150), lp(0.30, 190), 0.014, -0.005),     # armpit pull
                (lp(0.70, 60), lp(0.80, 130), 0.014, 0.004), (lp(0.76, 200), lp(0.86, 280), 0.014, 0.0045),      # forearm
                (lp(0.26, 20), lp(0.34, 330), 0.016, 0.004)])
    # torso drape: soft vertical channels and bunching above the hem band
    zt = lambda q: z0 + (sz - z0) * q
    creases(f, [((Df, 0.035, zt(0.10)), (Df * 0.8, W * 0.75, zt(0.16)), 0.020, 0.005),          # bunching over the hem band
                ((Df * 0.9, 0.06, zt(0.20)), (Df * 0.6, W * 0.9, zt(0.24)), 0.016, -0.004),
                ((Df * 0.6, W * 0.85, zt(0.40)), (Df * 0.9, W * 0.45, zt(0.62)), 0.022, 0.0045),     # drag line from the armpit
                ((Df * 0.5, W * 0.95, zt(0.66)), (Df * 0.95, W * 0.5, zt(0.80)), 0.018, -0.0045),
                ((Df, 0.03, zt(0.52)), (Df, 0.06, zt(0.74)), 0.020, 0.003),
                ((-Db, 0.02, zt(0.30)), (-Db * 0.8, W * 0.8, zt(0.20)), 0.024, 0.005),                # back
                ((-Db, 0.05, zt(0.55)), (-Db * 0.6, W * 0.9, zt(0.70)), 0.022, -0.004),
                ((-Db * 0.9, 0.03, zt(0.12)), (-Db * 0.7, W * 0.7, zt(0.10)), 0.018, 0.005)])
    # kangaroo pocket: a raised panel with slanted hand openings
    pz0, pz1 = z0 + 0.004, z0 + 0.138; pzm = pz0 + 0.058; pw0, pw1 = W * 0.70, W * 0.36

    def pocket(X, Y, Z):
        ay = np.abs(Y)
        hw = np.where(Z < F(pzm), F(pw0), F(pw0) + (Z - F(pzm)) / F(pz1 - pzm) * F(pw1 - pw0))
        dd = np.maximum(np.maximum(F(pz0) - Z, Z - F(pz1)), ay - hw)
        m = ss(0.004, -0.004, dd)
        lip = np.exp(-((ay - hw) / F(0.006)) ** 2) * (Z > F(pzm)) * (Z < F(pz1))        # rolled edge of the opening
        return ((m * F(0.0065) + lip * m * F(0.003)) * (X > F(0.03))).astype(F)
    if g.get("pocket", True):
        f.displace(pocket, (0.0, -W, pz0 - 0.01), (0.2, W, pz1 + 0.01))
    # hood lying on the shoulders: a thick collar ring that rises behind the neck + the bag hanging down the back
    hc = np.array([nb[0] - 0.006, 0, nb[2] + 0.046])
    hood = S.Field(lo, hi, h, sym=True)
    hood.add(S.Torus(hc, 0.084, 0.037, rot=(0, 20, 0), squash=1.16))
    hood.add(S.Ellipsoid((nb[0] - 0.098, 0, nb[2] + 0.022), (0.046, 0.118, 0.098), rot=(0, -10, 0)), k=0.03)
    hood.add(S.Ellipsoid((nb[0] - 0.110, 0, nb[2] - 0.062), (0.032, 0.080, 0.062), rot=(0, -6, 0)), k=0.035)
    def hood_folds(X, Y, Z):
        th = np.arctan2(Y, X - F(hc[0]))
        return ((np.cos(th * 5 + Z * 55) * 0.6 + np.cos(th * 2.0 - Z * 35 + 1.0) * 0.4) * F(0.0045)).astype(F)
    hood.displace(hood_folds, (hc[0] - 0.2, -0.2, hc[2] - 0.2), (hc[0] + 0.2, 0.2, hc[2] + 0.2))
    if g.get("hood", True):
        f.union_field(hood, k=0.012)
    else:                                                       # plain stand-up rib collar
        f.add(S.Torus((nb[0] + 0.004, 0, nb[2] + 0.012), 0.066, 0.014, rot=(0, 18, 0), squash=1.08), k=0.008)
    # neck hole and the V opening above the zip
    f.sub(S.Capsule((nb[0] + 0.004, 0, nb[2] - 0.03), (nb[0] - 0.02, 0, nb[2] + 0.30), 0.064, 0.066), k=0.012)
    vb, vt, vw = sz - 0.045, nb[2] + 0.075, g.get("v_width", 0.047)

    def vcut(X, Y, Z):
        hw = (Z - F(vb)) / F(vt - vb) * F(vw)
        return np.maximum(np.maximum(np.abs(Y) - hw, F(vb) - Z), F(0.012) - X)
    if g.get("open", True):
        f.sub(S.Fn(vcut, (0.0, -vw - 0.02, vb - 0.01), (0.2, vw + 0.02, vt + 0.08)), k=0.008)
    # ribbed hem band and cuffs (own mesh, darker)
    rb = S.Field(lo, hi, h, sym=True)
    if rib > 0:
        rb.add(S.Loft("z", [(hem, 0.004, 0, Df * 0.955, Db * 0.955, W * 0.948, 2.7), (hem + rib + 0.004, 0.004, 0, Df * 0.955, Db * 0.955, W * 0.948, 2.7)], cap=0.007))
    if long_:
        rb.add(S.Cyl((wr[0], wr[1] - 0.040, sz), (wr[0], wr[1] + 0.006, sz), 0.0375, 0.0365, r=0.007))
    info = dict(d=d, z0=z0, v_bot=vb, v_top=vt, pocket=(pz0, pz1, pzm, pw0, pw1), hood_c=hc)
    return dict(body=f, rib=rb), info


def sculpt_tee_collar(J, g, h=0.0025):
    """The visible part of a T-shirt worn under an open top: upper chest + crew collar."""
    nb = J["Neck"]; sz = J["UpperArm_L"][2]
    lo = (-0.11, 0, sz - 0.12); hi = (0.13, 0.15, nb[2] + 0.06)
    f = S.Field(lo, hi, h, sym=True)
    f.add(S.Ellipsoid((nb[0] + 0.006, 0, nb[2] - 0.085), (0.094, 0.17, 0.100)))
    f.add(S.Torus((nb[0] + 0.014, 0, nb[2] + 0.010), 0.058, 0.0095, rot=(0, 20, 0), squash=1.08), k=0.006)
    f.sub(S.Capsule((nb[0] + 0.012, 0, nb[2] - 0.02), (nb[0] - 0.02, 0, nb[2] + 0.2), 0.050, 0.054), k=0.004)
    return f


# =============================================================================================== garments: trousers
def sculpt_jeans(J, g, h=0.0025):
    """Straight jeans with turned-up cuffs. Returns dict(body, cuff) of Fields + info."""
    hip, kn, an = J["Thigh_L"], J["Shin_L"], J["Foot_L"]
    waist = g.get("waist", J["Hips"][2] + 0.062)
    cuff_z0 = g.get("cuff_z", an[2] + 0.022); cuff_h = g.get("cuff_h", 0.050)
    hw = g.get("hip_w", hip[1] + 0.059)
    rt, rk, ra = g.get("thigh_r", 0.071), g.get("knee_r", 0.0625), g.get("ankle_r", 0.058)
    lo = (-0.15, 0, cuff_z0 - 0.012); hi = (0.15, hw + 0.03, waist + 0.012)
    f = S.Field(lo, hi, h, sym=True)
    cz = hip[2] - 0.050                                            # crotch
    f.add(S.Loft("z", [(cz, 0.0, 0, 0.066, 0.074, hw * 0.66, 2.3), (hip[2], 0.002, 0, 0.090, 0.097, hw * 0.985, 2.5),
                       (hip[2] + 0.06, 0.004, 0, 0.094, 0.098, hw, 2.5), (waist, 0.004, 0, 0.090, 0.090, hw * 0.955, 2.4)], cap=0.008))
    a = (hip[0] + 0.002, hip[1] + 0.002, hip[2] - 0.02); b = (kn[0], kn[1], kn[2]); c = (an[0] + 0.002, an[1], cuff_z0 + 0.012)
    f.add(S.Capsule(a, b, rt, rk), k=0.03)
    f.add(S.Capsule(b, c, rk, ra), k=0.01)
    f.isect(S.Plane((0, 0, cuff_z0 + 0.012), (0, 0, -1)), k=0.004)
    A, C_ = np.array(a), np.array(c)
    lp = lambda t, ang, k=1.0: limb_pt(A, C_, t, ang, rk * k, up=(1, 0, 0))
    creases(f, [(lp(0.47, 140), lp(0.50, 230), 0.014, -0.005), (lp(0.52, 120), lp(0.56, 220), 0.014, 0.004),     # back of the knee
                (lp(0.44, 320), lp(0.50, 40), 0.020, 0.0045), (lp(0.56, 300), lp(0.60, 30), 0.014, -0.003),       # knee cap
                (lp(0.80, 300), lp(0.84, 70), 0.013, 0.005), (lp(0.87, 20), lp(0.90, 150), 0.012, -0.004),         # stacking over the cuff
                (lp(0.90, 200), lp(0.93, 330), 0.012, 0.0045), (lp(0.72, 150), lp(0.78, 250), 0.014, 0.0035),
                (lp(0.06, 300, 1.1), lp(0.14, 20, 1.1), 0.014, 0.004), (lp(0.12, 290, 1.1), lp(0.22, 350, 1.1), 0.013, -0.0035),   # hip whiskers
                (lp(0.25, 60), lp(0.36, 20), 0.018, 0.003)])
    # seat / fly shaping
    f.add(S.Ellipsoid((-0.062, 0.052, hip[2] + 0.012), (0.05, 0.062, 0.075)), k=0.04)             # seat
    def fly(X, Y, Z):
        m = np.exp(-(Y / F(0.012)) ** 2) * ss(cz + 0.01, cz + 0.04, Z) * (X > 0)
        return (-m * F(0.0025)).astype(F)
    f.displace(fly, (0, -0.05, cz), (0.2, 0.05, waist + 0.01))
    cf = S.Field(lo, hi, h, sym=True)
    cf.add(S.Cyl((an[0] + 0.002, an[1], cuff_z0), (an[0] + 0.002, an[1], cuff_z0 + cuff_h), ra + 0.0065, ra + 0.0075, r=0.006))
    def cuff_wave(X, Y, Z):
        th = np.arctan2(Y - F(an[1]), X - F(an[0]))
        return (np.cos(th * 3 + 0.7) * F(0.0022)).astype(F)
    cf.displace(cuff_wave, lo, hi)
    info = dict(crotch=cz, waist=waist, hw=hw, cuff=(cuff_z0, cuff_h), a=a, b=b, c=c, r=(rt, rk, ra))
    return dict(body=f, cuff=cf), info


# =============================================================================================== sneakers
def _footprint(X, Y, L, W):
    """2D outline of a shoe sole (heel at x=-0.30L, toe at 0.70L); returns distance-like field."""
    def cap2(ax, ay, bx, by, ra, rb):
        bax, bay = bx - ax, by - ay; l2 = bax * bax + bay * bay
        t = np.clip(((X - F(ax)) * F(bax) + (Y - F(ay)) * F(bay)) / F(l2), 0, 1)
        dx, dy = X - F(ax) - t * F(bax), Y - F(ay) - t * F(bay)
        return np.sqrt(dx * dx + dy * dy) - (F(ra) + t * F(rb - ra))
    d1 = cap2(-0.30 * L + 0.40 * W, 0.0, 0.40 * L, 0.035 * W, 0.40 * W, 0.50 * W)
    d2 = cap2(0.40 * L, 0.035 * W, 0.70 * L - 0.44 * W, -0.02 * W, 0.50 * W, 0.44 * W)
    return S.smin(d1, d2, 0.01)


def sculpt_sneaker(J, g, h=0.002):
    """Left sneaker as separate overlapping volumes (sole, upper, toe cap, tongue, heel counter, collar, side flash)."""
    an = J["Foot_L"]; L = g.get("length", 0.232); W = g.get("width", 0.118)
    top = g.get("top", an[2] + 0.030)
    ox, oy = an[0], an[1]
    lo = (ox - 0.31 * L - 0.012, oy - W * 0.5 - 0.016, -0.004); hi = (ox + 0.70 * L + 0.012, oy + W * 0.5 + 0.016, top + 0.012)
    sole_h = g.get("sole_h", 0.026)

    def lift(X):                                                    # toe spring
        return F(0.011) * ss(ox + 0.42 * L, ox + 0.72 * L, X) ** 2

    def new():
        return S.Field(lo, hi, h)
    # ---- sole
    sole = new()
    def sole_fn(X, Y, Z):
        fp = _footprint(X - F(ox), Y - F(oy), L, W)
        zz = Z - lift(X)
        r = F(0.006)
        dz = np.abs(zz - F(sole_h * 0.5)) - F(sole_h * 0.5) + r; dp = fp + r
        return np.sqrt(np.maximum(dp, 0) ** 2 + np.maximum(dz, 0) ** 2) + np.minimum(np.maximum(dp, dz), 0) - r
    sole.add(S.Fn(sole_fn, lo, hi))
    def tread(X, Y, Z):                                             # a groove round the side of the sole
        zz = Z - lift(X)
        return (-np.exp(-((zz - F(sole_h * 0.46)) / F(0.0022)) ** 2) * F(0.0016)).astype(F)
    sole.displace(tread, lo, hi)
    # ---- upper (base shape shared by the overlays)
    up = new()
    up.add(S.Ellipsoid((ox + 0.40 * L, oy + 0.002, sole_h + 0.024), (0.30 * L, W * 0.47, 0.040)))                 # toe box
    up.add(S.Capsule((ox + 0.36 * L, oy, sole_h + 0.026), (ox + 0.02 * L, oy, top - 0.045), W * 0.42, W * 0.43), k=0.03)   # instep
    up.add(S.Capsule((ox - 0.085 * L, oy, sole_h + 0.02), (ox - 0.06 * L, oy, top - 0.040), W * 0.41, W * 0.40), k=0.03)    # heel / ankle
    def clipfn(X, Y, Z):
        return np.maximum(_footprint(X - F(ox), Y - F(oy), L, W) + F(0.0035), (F(sole_h * 0.6) + lift(X)) - Z)
    up.isect(S.Fn(clipfn), k=0.006)
    up.isect(S.Plane((0, 0, top), (-0.10, 0, 1)), k=0.008)
    parts = {"sole": sole}

    def overlay(mask_fn, grow, k=0.004):
        o = up.copy(); o.d -= F(grow)
        X, Y, Z = o.grid()
        o.d = S.smax(o.d, np.broadcast_to(mask_fn(X, Y, Z), o.d.shape).astype(F), k)
        return o
    # toe cap: rubber bumper over the front
    parts["toecap"] = overlay(lambda X, Y, Z: (F(ox + 0.50 * L) - X) + (Z - F(sole_h + 0.02)) * F(0.55) + np.abs(Y - F(oy)) * F(0.25), 0.0035)
    # foxing: rubber band round the bottom of the upper
    parts["foxing"] = overlay(lambda X, Y, Z: Z - lift(X) - F(sole_h + 0.0085), 0.003)
    # tongue (shows between the laces)
    tg = new()
    tg.add(S.Capsule((ox + 0.40 * L, oy, sole_h + 0.034), (ox + 0.00 * L, oy, top - 0.006), 0.021, 0.024))
    def tclip(X, Y, Z):
        return np.maximum(np.abs(Y - F(oy)) - F(0.021), F(0.0))
    tg.d = S.smax(tg.d, up.d - F(0.0045), 0.003)
    parts["tongue"] = tg
    # eyestays: the two lace panels each side of the tongue
    def eyestay(X, Y, Z):
        ay = np.abs(Y - F(oy))
        band = np.maximum(F(0.014) - ay, ay - F(0.036))
        return np.maximum(np.maximum(band, F(ox - 0.02 * L) - X), X - F(ox + 0.47 * L))
    parts["eyestay"] = overlay(eyestay, 0.0028)
    # heel counter
    parts["heel"] = overlay(lambda X, Y, Z: np.maximum((X - F(ox - 0.135 * L)) + (Z - F(sole_h)) * F(0.35), Z - F(top - 0.018)), 0.0028)
    # side flash (diamond) on both sides
    def flash(X, Y, Z):
        cx, czz = ox + 0.17 * L, sole_h + 0.034
        return (np.abs(X - F(cx)) * F(0.9) + np.abs(Z - F(czz)) * F(1.25)) - F(0.021)
    parts["flash"] = overlay(flash, 0.0030)
    # padded collar round the ankle opening
    col = new()
    col.add(S.Torus((ox - 0.045 * L, oy, top - 0.010), 0.037, 0.0085, rot=(0, 6, 0), squash=1.0))
    parts["collar"] = col
    parts["upper"] = up
    info = dict(L=L, W=W, sole_h=sole_h, top=top, ox=ox, oy=oy, lift=lift)
    return parts, info


# =============================================================================================== hands
FINGERS = ("Thumb", "Index", "Middle", "Ring", "Pinky")


def hand_layout(J, spec):
    """Left-hand finger joints in world space: dict finger -> 4 points (3 bones), plus frame helpers."""
    hs = spec.get("hand", {})
    W = J["Hand_L"]; sc = (J["HandEnd_L"][1] - W[1]) / 0.160
    roll = math.radians(hs.get("roll", 35.0)); thick = hs.get("thick", 1.0)
    eu = np.array([0.0, 1.0, 0.0]); ev = np.array([math.cos(roll), 0.0, -math.sin(roll)]); en = np.array([math.sin(roll), 0.0, math.cos(roll)])

    def lp(u, v, n):
        return W + sc * (u * eu + v * ev + n * en)
    lay = {}
    spec_f = dict(Index=(0.0275, 5.0, (0.031, 0.021, 0.017), 0.0100), Middle=(0.0090, 1.0, (0.034, 0.023, 0.018), 0.0102),
                  Ring=(-0.0100, -4.0, (0.031, 0.021, 0.017), 0.0098), Pinky=(-0.0280, -10.0, (0.024, 0.016, 0.014), 0.0088))
    for name, (v0, splay, lens, rad) in spec_f.items():
        p = np.array([0.077 - abs(v0) * 0.12, v0, 0.001]); pts = [p]
        yaw = math.radians(splay); pitch = 0.0
        for L, curl in zip(lens, (9.0, 12.0, 10.0)):
            pitch += math.radians(curl)
            d = np.array([math.cos(yaw) * math.cos(pitch), math.sin(yaw) * math.cos(pitch), -math.sin(pitch)])
            p = p + d * L; pts.append(p)
        lay[name] = dict(pts=[lp(*q) for q in pts], r=rad * sc * thick)
    p = np.array([0.020, 0.030, -0.006]); pts = [p]
    yaw = math.radians(50.0); pitch = math.radians(16.0)
    for L, dyaw, dp in zip((0.030, 0.027, 0.023), (0.0, -10.0, -8.0), (0.0, 6.0, 8.0)):
        yaw += math.radians(dyaw); pitch += math.radians(dp)
        d = np.array([math.cos(yaw) * math.cos(pitch), math.sin(yaw) * math.cos(pitch), -math.sin(pitch)])
        p = p + d * L; pts.append(p)
    lay["Thumb"] = dict(pts=[lp(*q) for q in pts], r=0.0118 * sc * thick)
    return lay, lp, sc


def sculpt_hand(J, spec, h=0.00125, arm_from=None):
    """Left hand (+ wrist stub, or the whole bare arm when arm_from = 'elbow' / 'shoulder')."""
    lay, lp, sc = hand_layout(J, spec)
    W = J["Hand_L"]; th = spec.get("hand", {}).get("thick", 1.0)
    pts = np.array([q for v in lay.values() for q in v["pts"]] + [lp(-0.06, 0.04, 0.03), lp(-0.06, -0.04, -0.03)])
    lo = pts.min(0) - 0.016; hi = pts.max(0) + 0.016
    y_start = W[1] - 0.055 * sc
    if arm_from == "elbow":
        y_start = J["ForeArm_L"][1] - 0.06
    elif arm_from == "shoulder":
        y_start = J["UpperArm_L"][1] - 0.03
    lo[1] = y_start
    if arm_from:
        lo[0] = min(lo[0], W[0] - 0.06); hi[0] = max(hi[0], W[0] + 0.06); lo[2] = min(lo[2], W[2] - 0.06); hi[2] = max(hi[2], W[2] + 0.06)
        h = max(h, 0.0015)
    f = S.Field(lo, hi, h)
    R = np.stack([lp(1, 0, 0) - lp(0, 0, 0), lp(0, 1, 0) - lp(0, 0, 0), lp(0, 0, 1) - lp(0, 0, 0)], 1) / sc     # columns = eu, ev, en
    f.add(S.Box(lp(0.040, 0.001, 0.0), np.array([0.039, 0.0385, 0.0125 * th]) * sc, r=0.0115 * sc, rot=R))          # palm
    f.add(S.Ellipsoid(lp(0.030, 0.027, -0.007), np.array([0.032, 0.019, 0.014 * th]) * sc, rot=R), k=0.008 * sc)     # thenar
    f.add(S.Ellipsoid(lp(0.032, -0.029, -0.005), np.array([0.032, 0.012, 0.012 * th]) * sc, rot=R), k=0.008 * sc)    # heel of the hand
    f.add(S.Ellipsoid(lp(0.072, 0.0, 0.006), np.array([0.010, 0.036, 0.008]) * sc, rot=R), k=0.008 * sc)             # knuckles
    f.add(S.Capsule(lp(-0.07, 0, 0), lp(0.004, 0, 0), 0.0245 * sc, 0.0265 * sc), k=0.012 * sc)                        # wrist
    if arm_from:
        sh, el = J["UpperArm_L"], J["ForeArm_L"]
        f.add(S.Capsule(el, lp(-0.02, 0, 0), 0.034, 0.0255 * sc), k=0.01)
        f.add(S.Ellipsoid(el + np.array([0, 0.05, -0.004]), (0.034, 0.07, 0.036)), k=0.02)
        if arm_from == "shoulder":
            f.add(S.Capsule(sh, el, 0.043, 0.035), k=0.015)
            f.add(S.Ellipsoid(sh + np.array([0, 0.02, 0.004]), (0.048, 0.06, 0.05)), k=0.02)
    fg = S.Field(lo, hi, h)
    for name in FINGERS:
        pts_, rad = lay[name]["pts"], lay[name]["r"]
        one = S.Field(lo, hi, h)
        n = len(pts_) - 1
        for i in range(n):
            r0 = rad * (1.0 - 0.07 * i); r1 = rad * (1.0 - 0.07 * (i + 1))
            if name == "Thumb" and i == 0:
                r0, r1 = rad * 1.15, rad
            one.add(S.Capsule(pts_[i], pts_[i + 1], r0, r1), k=0.002 * sc)
        fg.union_field(one)
    f.union_field(fg, k=0.0075 * sc)
    return f, lay


# =============================================================================================== hair
def _clump(root, direction, normal, length, width, thick, bend=0.0, side_bend=0.0, segs=3, taper=1.5):
    """One hair clump: a curved, tapered, ridge-backed spike. Returns (verts, faces)."""
    d = np.asarray(direction, float); d /= np.linalg.norm(d)
    n = np.asarray(normal, float); n = n - d * np.dot(n, d); n /= np.linalg.norm(n)
    sd = np.cross(d, n)
    V = []; Fc = []
    for i in range(segs + 1):
        s = i / segs
        c = np.asarray(root, float) + d * length * s + n * bend * length * s * s + sd * side_bend * length * s * s
        w = width * (1.0 - s ** taper) * (0.75 + 0.25 * min(1.0, s * 4 + 0.3))
        t = thick * (1.0 - s ** taper)
        if i == segs:
            V.append(c)
        else:
            V += [c - sd * w * 0.5, c + n * t, c + sd * w * 0.5, c - n * t * 0.45]
    for i in range(segs - 1):
        for j in range(4):
            a = i * 4 + j; b = i * 4 + (j + 1) % 4
            Fc.append((a, b, b + 4, a + 4))
    tip = segs * 4; base = (segs - 1) * 4
    for j in range(4):
        Fc.append((base + j, base + (j + 1) % 4, tip))
    Fc.append((3, 2, 1, 0))
    return V, Fc


def hair_spiky(hf, fp, hs, rng):
    """Jack's hair: tousled, spiky clumps with a side-swept fringe. Returns (mass prims fn, clump list)."""
    P = hf.P
    cc = np.array([-0.045, 0.0, 0.605]); cr = np.array([0.425, 0.39, 0.395])
    vol = hs.get("volume", 1.0); ln = hs.get("length", 1.0)

    def scalp(th, ph, lift=0.0):
        """point on the hair shell: th = polar angle from the top (deg), ph = azimuth (deg, 0 = front, 90 = left)"""
        t, p_ = math.radians(th), math.radians(ph)
        rr = cr + np.array([0.060, 0.050, 0.085]) * vol + lift
        return cc + rr * np.array([math.sin(t) * math.cos(p_), math.sin(t) * math.sin(p_), math.cos(t)])

    clumps = []

    def add(th, ph, d_ph, pitch, L, w, t, bend=-0.10, side=0.0, lift=0.0, segs=3):
        """clump rooted on the shell; flows along azimuth offset d_ph, pitched `pitch` deg away from the scalp tangent."""
        root = scalp(th, ph, lift)
        nrm = (root - cc) / cr ** 2; nrm /= np.linalg.norm(nrm)
        down = np.array([0, 0, -1.0]); tan = down - nrm * np.dot(down, nrm)
        if np.linalg.norm(tan) < 0.05:
            tan = np.array([1.0, 0, 0])
        tan /= np.linalg.norm(tan)
        sdv = np.cross(nrm, tan)
        a = math.radians(d_ph)
        flow = tan * math.cos(a) + sdv * math.sin(a)
        pt = math.radians(pitch)
        d = flow * math.cos(pt) + nrm * math.sin(pt)
        clumps.append((root - d * 0.03, d, nrm, L * ln, w, t, bend, side, segs))
    j = lambda a: (rng.random() - 0.5) * 2 * a
    # fringe: big locks swept toward the character's right, parting on the left
    for ph, dph, L, w in ((-62, -6, 0.30, 0.24), (-38, -20, 0.37, 0.27), (-12, -26, 0.40, 0.29), (12, -30, 0.36, 0.27), (34, -22, 0.29, 0.24),
                          (56, 24, 0.31, 0.24)):
        add(50 + j(2), ph, dph + j(5), 5 + j(3), L + j(0.015), w, 0.070, bend=-0.10, side=j(0.06))
    # second fringe layer (shorter, on top)
    for ph, dph, L in ((-44, -24, 0.30), (-16, -34, 0.31), (12, -36, 0.30), (40, 26, 0.27)):
        add(33 + j(2), ph, dph + j(6), 9 + j(4), L, 0.25, 0.070, bend=-0.14, side=j(0.06), lift=0.025)
    # temple locks in front of the ears
    for sg in (1, -1):
        add(80, 66 * sg, -8 * sg, -2, 0.36, 0.17, 0.050, bend=-0.02)
        add(74, 86 * sg, 10 * sg, 4, 0.34, 0.22, 0.060, bend=0.06)
    # sides and back, three overlapping rows of chunky locks
    for th, L, w, n, pitch in ((60, 0.36, 0.31, 7, 10), (82, 0.34, 0.29, 7, 9), (102, 0.27, 0.25, 6, 12)):
        for i in range(n):
            ph = 104 + (i + 0.5 * (th == 82)) * 152 / (n - 1) + j(4)
            add(th + j(3), ph, j(16), pitch + j(5), L + j(0.03), w, 0.075, bend=0.10 + j(0.04), side=j(0.08))
    # crown: a few tousled spikes standing up
    for th, ph, pitch, L in ((20, -64, 46, 0.27), (12, 44, 58, 0.24), (27, 142, 36, 0.27), (30, -138, 34, 0.28), (33, 18, 30, 0.26),
                             (36, 96, 26, 0.28), (38, -98, 26, 0.29)):
        add(th, ph + j(6), j(24), pitch + j(5), L, 0.19, 0.065, bend=0.04, side=j(0.10), lift=-0.01)
    return dict(cc=cc, cr=cr, vol=vol), clumps


HAIR_STYLES = {"spiky": hair_spiky}


def build_hair(J, spec, head_field, mat, seed=7):
    """Hair = a sculpted mass hugging the skull + explicit low-poly clumps. Returns list of objects."""
    hs = spec.get("hair", {}); hf = HeadFrame(J, spec); fp = head_params(spec)
    rng = np.random.default_rng(hs.get("seed", seed))
    info, clumps = HAIR_STYLES[hs.get("style", "spiky")](hf, fp, hs, rng)
    P, r = hf.P, hf.r
    cc, cr, vol = info["cc"], info["cr"], info["vol"]
    lo = P(-0.74, -0.74, 0.02); hi = P(0.68, 0.74, 1.34)
    f = S.Field(lo, hi, 0.0025)
    f.add(S.Ellipsoid(P(*cc), r(cr + np.array([0.060, 0.050, 0.085]) * vol) * np.array([1, hf.wy, 1])))
    f.isect(S.Plane(P(0.355, 0, 0.705), (0.80, 0, -0.60)), k=r(0.05))               # forehead stays clear
    f.isect(S.Plane(P(0.0, 0, 0.43), (0.42, 0, -0.9)), k=r(0.05))                   # hairline: ears -> nape

    def lumps(X, Y, Z):
        n = hf.N(np.stack(np.broadcast_arrays(X, Y, Z), -1).astype(np.float64))
        th = np.arctan2(n[..., 1], n[..., 0]); zz = n[..., 2]
        return (r(0.018) * (np.cos(th * 5 + zz * 9) * 0.6 + np.cos(th * 3 - zz * 14 + 1.3) * 0.4)).astype(F)
    f.displace(lumps, lo, hi)
    for (root, d, nrm, L, w, t, bend, side, segs) in clumps:
        f.add(_lock_prim(P(*root), d * np.array([1, hf.wy, 1]), nrm * np.array([1, hf.wy, 1]), r(L), r(w), t / w, bend, side), k=r(0.007))
    o = field_object("hair", f, hs.get("tris", 2400), mat, keep=lambda fc: head_field.sample(fc) > -0.004)
    return [o]


def _lock_prim(root, direction, normal, length, width, flat, bend, side):
    """A hair lock as an implicit solid: a curved, flattened round-cone tapering to a point."""
    d = np.asarray(direction, float); d /= np.linalg.norm(d)
    n = np.asarray(normal, float); n = n - d * np.dot(n, d); n /= np.linalg.norm(n)
    sd = np.cross(d, n)
    R = np.stack([d, sd, n], 1)                                  # columns: along, across, normal
    fl = max(0.25, min(1.0, flat * 2.0))
    pts = [np.zeros(3), np.array([0.55 * length, side * length * 0.30, bend * length * 0.30 / fl]),
           np.array([length, side * length, bend * length / fl])]
    rad = [width * 0.5, width * 0.34, 0.0035]
    caps = [S.Capsule(pts[0], pts[1], rad[0], rad[1]), S.Capsule(pts[1], pts[2], rad[1], rad[2])]
    root = np.asarray(root, float)

    def fn(X, Y, Z):
        dx, dy, dz = X - F(root[0]), Y - F(root[1]), Z - F(root[2])
        Rf = R.astype(F)
        u = dx * Rf[0, 0] + dy * Rf[1, 0] + dz * Rf[2, 0]
        v = dx * Rf[0, 1] + dy * Rf[1, 1] + dz * Rf[2, 1]
        w_ = (dx * Rf[0, 2] + dy * Rf[1, 2] + dz * Rf[2, 2]) / F(fl)
        return np.minimum(caps[0].dist(u, v, w_), caps[1].dist(u, v, w_)) * F(fl)
    ext = length + width
    return S.Fn(fn, root - ext, root + ext)


# =============================================================================================== accessories
def _lathe(profile, axis_o, axis_d, segs=12, x_hint=(0, 0, 1)):
    """Revolve a (radius, height) profile about an axis. Returns verts, quads."""
    R = S.frame_from(axis_d, x_hint)
    V = []; Fc = []
    for (rad, hgt) in profile:
        for j in range(segs):
            a = 2 * math.pi * j / segs
            V.append(np.asarray(axis_o, float) + R @ np.array([rad * math.cos(a), rad * math.sin(a), hgt]))
    for i in range(len(profile) - 1):
        for j in range(segs):
            a = i * segs + j; b = i * segs + (j + 1) % segs
            Fc.append((a, b, b + segs, a + segs))
    return V, Fc


def build_headphones(J, spec, acc, mats):
    """Headphones resting round the neck: two cups on the chest and the band behind the neck."""
    nb = J["Neck"]
    V = []; Fc = []; mi = []

    def push(v, fc, m):
        off = len(V); V.extend(v); Fc.extend([tuple(i + off for i in q) for q in fc]); mi.extend([m] * len(fc))
    cup_r = acc.get("cup_r", 0.046)
    for sg in (1, -1):
        c = np.array([nb[0] + 0.082, 0.070 * sg, nb[2] + 0.012])
        ax = np.array([0.86, 0.42 * sg, -0.12]); ax /= np.linalg.norm(ax)
        shell = [(0.0, 0.031), (cup_r * 0.55, 0.031), (cup_r * 0.92, 0.026), (cup_r, 0.016), (cup_r, 0.004), (cup_r * 0.9, 0.0)]
        cush = [(cup_r * 0.9, 0.001), (cup_r * 1.04, -0.004), (cup_r * 1.04, -0.013), (cup_r * 0.88, -0.019), (cup_r * 0.55, -0.017), (cup_r * 0.45, -0.006), (0.0, -0.006)]
        v, fc = _lathe(shell[::-1], c, ax); push(v, [q[::-1] for q in fc], 0)
        v, fc = _lathe(cush, c, ax); push(v, fc, 1)
    # band: swept rounded rectangle from cup to cup behind the neck
    n = 22; path = []; cx = nb[0] - 0.012
    for i in range(n + 1):
        ph = math.radians(-128 + 256 * i / n)                    # 0 = back of the neck
        rx, ry = 0.090, 0.096
        z = nb[2] + 0.052 + 0.030 * math.cos(ph) - 0.012
        path.append(np.array([cx - rx * math.cos(ph), ry * math.sin(ph), z]))
    path = np.array(path)
    ring = []
    for i in range(n + 1):
        t = path[min(i + 1, n)] - path[max(i - 1, 0)]; t /= np.linalg.norm(t)
        out = path[i] - np.array([cx, 0, path[i][2]]); out /= np.linalg.norm(out)
        upv = np.cross(t, out); upv /= np.linalg.norm(upv)
        wd, th = 0.013, 0.0045
        ring.append([path[i] + upv * wd + out * th, path[i] + upv * wd - out * th, path[i] - upv * wd - out * th, path[i] - upv * wd + out * th])
    v = [q for rg in ring for q in rg]; fc = []
    for i in range(n):
        for k in range(4):
            a = i * 4 + k; b = i * 4 + (k + 1) % 4
            fc.append((a, a + 4, b + 4, b))
    fc.append((0, 1, 2, 3)); fc.append((n * 4 + 3, n * 4 + 2, n * 4 + 1, n * 4))
    push(v, fc, 0)
    me = mesh_from_polys("headphones", V, Fc)
    for m in mats:
        me.materials.append(m)
    me.polygons.foreach_set("material_index", mi); me.shade_flat()
    return _link(bpy.data.objects.new("headphones", me))


# =============================================================================================== decals (zip, cords, stitches, laces)
def bvh_of(objs):
    from mathutils.bvhtree import BVHTree
    V = []; Fc = []
    for o in objs:
        me = o.data; off = len(V)
        V += [v.co.copy() for v in me.vertices]
        Fc += [tuple(i + off for i in p.vertices) for p in me.polygons]
    return BVHTree.FromPolygons(V, Fc)


def drape(bvh, origins, direction):
    """Ray-cast points onto a surface. Returns (hits Nx3, normals Nx3, ok mask)."""
    d = Vector(direction).normalized()
    H = []; Nn = []; ok = []
    for o in origins:
        loc, nrm, idx, dist = bvh.ray_cast(Vector(o), d)
        if loc is None:
            H.append(tuple(o)); Nn.append(tuple(-d)); ok.append(False)
        else:
            if nrm.dot(d) > 0:
                nrm = -nrm
            H.append(tuple(loc)); Nn.append(tuple(nrm)); ok.append(True)
    return np.array(H), np.array(Nn), np.array(ok)


def strip(pts, nrm, width, thick, sink=0.002, side_hint=None):
    """A flat band (rectangular section) following pts, standing `thick` proud of the surface. Returns verts, faces."""
    pts = np.asarray(pts, float); nrm = np.asarray(nrm, float)
    n = len(pts); V = []; Fc = []
    for i in range(n):
        t = pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]; t /= max(np.linalg.norm(t), 1e-9)
        nn = nrm[i] - t * np.dot(nrm[i], t); nn /= max(np.linalg.norm(nn), 1e-9)
        sd = np.cross(t, nn)
        w = width[i] if np.ndim(width) else width
        V += [pts[i] - sd * w * 0.5 - nn * sink, pts[i] - sd * w * 0.5 + nn * thick, pts[i] + sd * w * 0.5 + nn * thick, pts[i] + sd * w * 0.5 - nn * sink]
    for i in range(n - 1):
        for k in range(3):
            a = i * 4 + k; b = a + 1
            Fc.append((a, a + 4, b + 4, b))
    Fc.append((0, 1, 2, 3)); Fc.append(((n - 1) * 4 + 3, (n - 1) * 4 + 2, (n - 1) * 4 + 1, (n - 1) * 4))
    return V, Fc


def tube(pts, radius, sides=6, closed_ends=True):
    """Polygonal tube along pts (radius scalar or per point). Returns verts, faces."""
    pts = np.asarray(pts, float); n = len(pts); V = []; Fc = []
    prev = None
    for i in range(n):
        t = pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]; t /= max(np.linalg.norm(t), 1e-9)
        if prev is None:
            a = np.cross(t, (0, 0, 1.0))
            if np.linalg.norm(a) < 1e-3:
                a = np.cross(t, (1.0, 0, 0))
        else:
            a = prev - t * np.dot(prev, t)
        a /= np.linalg.norm(a); prev = a
        b = np.cross(t, a)
        r = radius[i] if np.ndim(radius) else radius
        for k in range(sides):
            an = 2 * math.pi * k / sides
            V.append(pts[i] + (a * math.cos(an) + b * math.sin(an)) * r)
    for i in range(n - 1):
        for k in range(sides):
            a_ = i * sides + k; b_ = i * sides + (k + 1) % sides
            Fc.append((a_, b_, b_ + sides, a_ + sides))
    if closed_ends:
        Fc.append(tuple(range(sides))[::-1]); Fc.append(tuple((n - 1) * sides + k for k in range(sides)))
    return V, Fc


class MeshBag:
    """Collects hand-built geometry with material slots, then makes one object."""
    def __init__(self):
        self.V = []; self.F = []; self.mi = []; self.mats = []

    def add(self, verts, faces, mat):
        if mat not in self.mats:
            self.mats.append(mat)
        off = len(self.V); self.V.extend(verts)
        self.F.extend([tuple(int(i) + off for i in q) for q in faces]); self.mi.extend([self.mats.index(mat)] * len(faces))

    def mirrored(self, verts, faces, mat):
        self.add(verts, faces, mat)
        self.add([np.asarray(v) * (1, -1, 1) for v in verts], [q[::-1] for q in faces], mat)

    def object(self, name, smooth=False):
        if not self.V:
            return None
        me = mesh_from_polys(name, self.V, self.F)
        for m in self.mats:
            me.materials.append(m)
        me.polygons.foreach_set("material_index", self.mi)
        me.shade_smooth() if smooth else me.shade_flat()
        return _link(bpy.data.objects.new(name, me))


def mirror_object(obj, name):
    """New object = obj mirrored across y (normals kept outward)."""
    me = obj.data
    co = get_co(me) * np.array([1, -1, 1], F)
    polys = [tuple(p.vertices)[::-1] for p in me.polygons]
    m2 = mesh_from_polys(name, co, polys)
    for m in me.materials:
        m2.materials.append(m)
    mi = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get("material_index", mi)
    m2.polygons.foreach_set("material_index", mi)
    m2.shade_flat()
    return _link(bpy.data.objects.new(name, m2))


def join(name, objs):
    """Join mesh objects into one (materials preserved)."""
    objs = [o for o in objs if o is not None]
    if len(objs) == 1:
        objs[0].name = name; return objs[0]
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    with bpy.context.temp_override(active_object=objs[0], selected_editable_objects=objs, selected_objects=objs, object=objs[0]):
        bpy.ops.object.join()
    objs[0].name = name; objs[0].data.name = name
    return objs[0]


# =============================================================================================== skeleton + skinning
def bone_layout(J, spec, lay):
    """name -> (head, tail, parent, deform). `lay` = left-hand finger layout (or None)."""
    hf = HeadFrame(J, spec); fp = head_params(spec)
    B = {}
    B["Root"] = ((0, 0, 0), (0, 0.25, 0), None, False)
    B["Hips"] = (J["Hips"], J["Spine"], "Root", True)
    B["Spine"] = (J["Spine"], J["Chest"], "Hips", True)
    B["Chest"] = (J["Chest"], J["Neck"], "Spine", True)
    B["Neck"] = (J["Neck"], J["Head"], "Chest", True)
    B["Head"] = (J["Head"], J["HeadTop"], "Neck", True)
    B["Jaw"] = (hf.P(-0.06, 0, 0.30), hf.P(0.30, 0, 0.03), "Head", True)
    ec = hf.P(fp["eye_x"], fp["eye_y"], fp["eye_z"])
    for s_, sg in (("L", 1.0), ("R", -1.0)):
        m = np.array([1, sg, 1])
        B["Eye_" + s_] = (ec * m, ec * m + np.array([0.06, 0, 0]), "Head", True)
        B["Clav_" + s_] = (J["Clav_" + s_], J["UpperArm_" + s_], "Chest", True)
        B["UpperArm_" + s_] = (J["UpperArm_" + s_], J["ForeArm_" + s_], "Clav_" + s_, True)
        B["ForeArm_" + s_] = (J["ForeArm_" + s_], J["Hand_" + s_], "UpperArm_" + s_, True)
        hand_tail = J["Hand_" + s_] + (J["HandEnd_" + s_] - J["Hand_" + s_]) * 0.45
        B["Hand_" + s_] = (J["Hand_" + s_], hand_tail, "ForeArm_" + s_, True)
        if lay:
            for fn in FINGERS:
                pts = lay[fn]["pts"]
                for i in range(3):
                    B["%s%d_%s" % (fn, i + 1, s_)] = (pts[i] * m, pts[i + 1] * m, ("%s%d_%s" % (fn, i, s_)) if i else "Hand_" + s_, True)
        B["Thigh_" + s_] = (J["Thigh_" + s_], J["Shin_" + s_], "Hips", True)
        B["Shin_" + s_] = (J["Shin_" + s_], J["Foot_" + s_], "Thigh_" + s_, True)
        B["Foot_" + s_] = (J["Foot_" + s_], J["Toe_" + s_], "Shin_" + s_, True)
        B["Toe_" + s_] = (J["Toe_" + s_], J["ToeEnd_" + s_], "Foot_" + s_, True)
    return B


def build_armature(name, B):
    data = bpy.data.armatures.new(name + "Rig")
    arm = _link(bpy.data.objects.new(name, data))
    data.display_type = "STICK"
    bpy.context.view_layer.update()
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    arm.select_set(True); bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    for bname, (head, tail, parent, deform) in B.items():
        b = data.edit_bones.new(bname)
        b.head = tuple(map(float, head)); b.tail = tuple(map(float, tail)); b.use_deform = deform
        if parent:
            b.parent = data.edit_bones[parent]
    bpy.ops.object.mode_set(mode="OBJECT")
    for pb in arm.pose.bones:
        pb.rotation_mode = "QUATERNION"
    return arm


def jaw_weight(n, fp):
    """Jaw influence for points given in normalised head space (sculpt pose, mouth ajar)."""
    x, y, z = n[:, 0], n[:, 1], n[:, 2]
    mz, yc = fp["mouth_z"], fp["mouth_w"]
    below = mz - z
    band = 0.0001 + 0.55 * np.maximum(np.abs(y) - yc * 0.72, 0.0) + 0.5 * np.maximum(0.26 - x, 0.0)
    w = ss(-band, band, below)
    w = w * ss(-0.16, 0.10, x) * ss(-0.055, -0.012, z)
    w = w * ss(0.50, 0.36, np.abs(y))
    return w


def skin_weights(co, J, mode="body", lay=None, hand_scale=1.0):
    """Analytic skin weights shared by every layer. co: Nx3 world rest positions.
    mode: 'body' (skin), 'top' (upper garment: never follows the neck/head), 'bottom' (trousers: never follow the
    foot), 'shoe', 'sock'. Returns {bone: weights}."""
    co = np.asarray(co, np.float64)
    x, y, z = co[:, 0], co[:, 1], co[:, 2]
    ay = np.abs(y); Lm = (y >= 0).astype(float); Rm = 1.0 - Lm
    cz, hh = J["chin_z"], J["hh"]
    zS, zC, zN = J["Spine"][2], J["Chest"][2], J["Neck"][2]
    b1 = ss(zS - 0.05, zS + 0.05, z); b2 = ss(zC - 0.05, zC + 0.05, z)
    b3 = ss(zN - 0.012, zN + 0.036, z)
    q = z + 0.5 * (x - 0.012); q0 = cz + 0.09 * hh
    b4 = ss(q0 - 0.02, q0 + 0.02, q)
    if mode == "top":
        b3 = b3 * 0.0; b4 = b4 * 0.0
    W = {"Hips": 1 - b1, "Spine": b1 * (1 - b2), "Chest": b2 * (1 - b3), "Neck": b3 * (1 - b4), "Head": b4}
    # ---- arms
    sh, el, wr = J["UpperArm_L"], J["ForeArm_L"], J["Hand_L"]
    a = ay - sh[1]
    under = np.clip((sh[2] - 0.035) - z, 0.0, 1.0)
    arm = ss(-0.05, 0.045, a - 0.75 * under) * (z > zC - 0.10)
    if mode == "head":                                          # head + neck stub: never follows the arms
        arm = arm * 0.0
    e = ss(el[1] - 0.045, el[1] + 0.045, ay)
    hnd = ss(wr[1] - 0.024, wr[1] + 0.016, ay)
    clav = ss(0.035, 0.10, ay) * ss(sh[2] - 0.075, sh[2] - 0.01, z) * (1 - arm) * 0.55 * (W["Chest"] + W["Neck"])
    # ---- legs
    hj, kn, an = J["Thigh_L"], J["Shin_L"], J["Foot_L"]
    z_eff = z - 0.30 * (ay - hj[1])
    leg = 1 - ss(hj[2] - 0.065, hj[2] + 0.045, z_eff)
    if mode in ("top", "head"):
        leg = leg * 0.0
    shin = 1 - ss(kn[2] - 0.05, kn[2] + 0.05, z)
    sideL = ss(-0.02, 0.02, y)
    for k in list(W):
        W[k] = W[k] * (1 - arm) * (1 - leg)
    W["Chest"] = W["Chest"] - np.minimum(clav, W["Chest"])
    for s_, m, ms in (("L", Lm, sideL), ("R", Rm, 1 - sideL)):
        W["Clav_" + s_] = clav * m
        W["UpperArm_" + s_] = arm * (1 - e) * m
        W["ForeArm_" + s_] = arm * e * (1 - hnd) * m
        W["Hand_" + s_] = arm * hnd * m
        if mode == "shoe":
            tx = J["Toe_L"][0]
            toe = ss(tx - 0.02, tx + 0.025, x) * ss(0.075, 0.045, z)
            W["Foot_" + s_] = leg * ms * (1 - toe); W["Toe_" + s_] = leg * ms * toe
        elif mode == "sock":
            ft = 1 - ss(an[2] - 0.012, an[2] + 0.03, z)
            W["Shin_" + s_] = leg * ms * (1 - ft); W["Foot_" + s_] = leg * ms * ft
        else:
            W["Thigh_" + s_] = leg * (1 - shin) * ms
            W["Shin_" + s_] = leg * shin * ms
    # ---- fingers
    if lay is not None:
        idx = np.nonzero(ay > wr[1] - 0.005)[0]
        if len(idx):
            pl = np.stack([x[idx], ay[idx], z[idx]], 1)
            best = np.full(len(idx), 1e9); bf = np.zeros(len(idx), int); arc = np.zeros(len(idx)); along0 = np.zeros(len(idx)); dist = np.zeros(len(idx))
            for fi, fn in enumerate(FINGERS):
                pts = np.array(lay[fn]["pts"]); r = lay[fn]["r"]
                acc = 0.0; dmin = np.full(len(idx), 1e9); arc_f = np.zeros(len(idx))
                for i in range(3):
                    ba = pts[i + 1] - pts[i]; Ls = np.linalg.norm(ba)
                    t = np.clip(((pl - pts[i]) @ ba) / (Ls * Ls), 0, 1)
                    d = np.linalg.norm(pl - pts[i] - t[:, None] * ba, axis=1)
                    upd = d < dmin; dmin = np.where(upd, d, dmin); arc_f = np.where(upd, acc + t * Ls, arc_f)
                    acc += Ls
                d0 = (pts[1] - pts[0]) / np.linalg.norm(pts[1] - pts[0])
                al0 = (pl - pts[0]) @ d0
                sc_ = dmin / r
                upd = sc_ < best
                best = np.where(upd, sc_, best); bf = np.where(upd, fi, bf); arc = np.where(upd, arc_f, arc)
                along0 = np.where(upd, al0, along0); dist = np.where(upd, dmin, dist)
            hw = W["Hand_L"][idx] + W["Hand_R"][idx]
            for fi, fn in enumerate(FINGERS):
                pts = np.array(lay[fn]["pts"]); r = lay[fn]["r"]
                L1 = np.linalg.norm(pts[1] - pts[0]); L2 = np.linalg.norm(pts[2] - pts[1])
                sel = bf == fi
                if fn == "Thumb":
                    g0 = ss(-0.012, 0.014, along0) * ss(2.4 * r, 1.5 * r, dist)
                else:
                    g0 = ss(-0.010, 0.008, along0) * ss(2.1 * r, 1.4 * r, dist)
                g0 = g0 * sel
                g1 = ss(L1 - 0.006, L1 + 0.006, arc); g2 = ss(L1 + L2 - 0.005, L1 + L2 + 0.005, arc)
                parts = (g0 * (1 - g1), g0 * g1 * (1 - g2), g0 * g1 * g2)
                for s_, m in (("L", Lm[idx]), ("R", Rm[idx])):
                    for i in range(3):
                        nm = "%s%d_%s" % (fn, i + 1, s_)
                        full = W.setdefault(nm, np.zeros(len(co)))
                        full[idx] += parts[i] * hw * m
                    W["Hand_" + s_][idx] -= g0 * hw * m
    tot = sum(W.values())
    tot = np.where(tot < 1e-6, 1.0, tot)
    return {k: np.clip(v, 0, None) / tot for k, v in W.items()}


def assign_weights(obj, W, arm, eps=0.004):
    for name, w in W.items():
        idx = np.nonzero(w > eps)[0]
        if not len(idx) or name not in arm.data.bones:
            continue
        vg = obj.vertex_groups.get(name) or obj.vertex_groups.new(name=name)
        for i in idx:
            vg.add((int(i),), float(w[i]), "REPLACE")
    obj.parent = arm
    m = obj.modifiers.new("Armature", "ARMATURE"); m.object = arm
    return obj


def bind(obj, arm, J, mode="body", lay=None, rigid=None, extra=None):
    """Skin obj to arm. rigid='Bone' pins every vertex to one bone; extra = fn(co, W) -> W for special cases."""
    co = get_co(obj.data)
    if rigid:
        W = {rigid: np.ones(len(co))}
    else:
        W = skin_weights(co, J, mode, lay)
    if extra:
        W = extra(co, W)
    return assign_weights(obj, W, arm)


# =============================================================================================== pose helpers
def set_pose(arm, bone, frame=None, pitch=0.0, yaw=0.0, roll=0.0):
    """Rotate a bone about the CHARACTER's axes whatever the bone's own direction (same convention as the film's
    pose library): pitch = nose up, yaw = turn to the character's left, roll = lean to the character's right."""
    pb = arm.pose.bones[bone]
    rest = pb.bone.matrix_local.to_3x3()
    turn = (Quaternion((0, 0, 1), yaw) @ Quaternion((0, 1, 0), -pitch) @ Quaternion((1, 0, 0), roll)).to_matrix()
    pb.rotation_mode = "QUATERNION"
    pb.rotation_quaternion = (rest.inverted() @ turn @ rest).to_quaternion()
    if frame is not None:
        pb.keyframe_insert("rotation_quaternion", frame=frame)


def set_lift(arm, height, frame=None):
    root = arm.pose.bones["Root"]
    rest = root.bone.matrix_local.to_3x3()
    root.location = rest.inverted() @ Vector((0, 0, height))
    if frame is not None:
        root.keyframe_insert("location", frame=frame)


def apply_pose(arm, pose, frame=None):
    """pose: {bone: (pitch, yaw, roll), 'lift': metres}. Bones not listed are reset."""
    for pb in arm.pose.bones:
        if pb.name in pose:
            set_pose(arm, pb.name, frame, *pose[pb.name])
        elif pb.name != "Root":
            pb.rotation_quaternion = (1, 0, 0, 0)
            if frame is not None:
                pb.keyframe_insert("rotation_quaternion", frame=frame)
    set_lift(arm, pose.get("lift", 0.0), frame)


# =============================================================================================== face
class Face:
    """Facial controls of one character.

        face.set("blink", 1.0)            any control, 0..1 (look_x / look_y are -1..1); frame=N also keys it
        face.look(x, y)                   eye direction: x +1 = character's left, y +1 = up
        face.blink(v)                     both lids (blink_L / blink_R exist too)
        face.brows(up=, down=, angry=, sad=)
        face.jaw(v)                       mouth open 0..1 (rotates the Jaw bone, same bone the pose library uses)
        face.viseme("closed"|"open"|"wide"|"O"|"small")      lip-sync mouth shapes
        face.expression("neutral"|"happy"|"scared"|"angry"|"sad"|"talk"|"blink"|"surprised")
        face.reset()

    Controls: blink_L blink_R wide_L wide_R squint_L squint_R look_x look_y brow_up_L brow_up_R brow_down_L
    brow_down_R brow_angry_L brow_angry_R brow_sad_L brow_sad_R smile frown wide o lips_part jaw
    """
    JAW_OPEN = 0.42                                    # radians at jaw = 1 (the film's talk amplitude)
    LOOK_YAW, LOOK_PITCH = 0.50, 0.32
    SIDED = ("blink", "wide_eye", "squint", "brow_up", "brow_down", "brow_angry", "brow_sad")
    MOUTH = ("smile", "frown", "wide", "o", "lips_part")
    EXPR = {
        "neutral": {},
        "happy": dict(smile=1.0, squint=0.45, brow_up=0.25, jaw=0.10),
        "scared": dict(wide_eye=1.0, brow_sad=0.9, brow_up=0.7, jaw=0.55, frown=0.35, wide=0.3),
        "surprised": dict(wide_eye=1.0, brow_up=1.0, jaw=0.5, o=0.7),
        "angry": dict(brow_angry=1.0, brow_down=0.5, squint=0.3, frown=0.8, jaw=0.06),
        "sad": dict(brow_sad=1.0, frown=0.9, blink=0.25),
        "talk": dict(jaw=0.62, lips_part=0.6, brow_up=0.15),
        "blink": dict(blink=1.0),
    }
    VISEME = {"closed": dict(jaw=0.0), "small": dict(jaw=0.18, lips_part=0.5), "open": dict(jaw=0.65, lips_part=0.4),
              "wide": dict(jaw=0.22, wide=1.0, lips_part=0.6), "O": dict(jaw=0.42, o=1.0)}

    def __init__(self, arm, head, lids, brows):
        self.arm, self.head, self.lids, self.brows = arm, head, lids, brows       # lids / brows: {"L": obj, "R": obj}
        self.values = {}

    @classmethod
    def from_armature(cls, arm):
        ch = {o.get("hs_part", ""): o for o in arm.children}
        return cls(arm, ch.get("head"), {"L": ch.get("lid_L"), "R": ch.get("lid_R")}, {"L": ch.get("brow_L"), "R": ch.get("brow_R")})

    # -- low level
    def _key(self, obj, key, v, frame):
        if obj is None or obj.data.shape_keys is None:
            return
        kb = obj.data.shape_keys.key_blocks.get(key)
        if kb is None:
            return
        kb.value = v
        if frame is not None:
            kb.keyframe_insert("value", frame=frame)

    def set(self, name, value, frame=None):
        v = float(value)
        if name in self.SIDED:
            self.set(name + "_L", v, frame); self.set(name + "_R", v, frame); return
        self.values[name] = v
        base, _, side = name.rpartition("_")
        if side in ("L", "R") and base in self.SIDED:
            if base == "blink":
                self._key(self.lids[side], "close", v, frame); self._key(self.lids[side], "bulge", 4 * v * (1 - v), frame)
            elif base == "wide_eye":
                self._key(self.lids[side], "wide", v, frame)
            elif base == "squint":
                self._key(self.lids[side], "squint", v, frame)
            else:
                self._key(self.brows[side], base[5:], v, frame)
        elif name in self.MOUTH:
            self._key(self.head, name, v, frame)
        elif name == "jaw":
            set_pose(self.arm, "Jaw", frame, pitch=-self.JAW_OPEN * v)
        elif name in ("look_x", "look_y"):
            lx, ly = self.values.get("look_x", 0.0), self.values.get("look_y", 0.0)
            for s_ in "LR":
                set_pose(self.arm, "Eye_" + s_, frame, pitch=self.LOOK_PITCH * ly, yaw=self.LOOK_YAW * lx)
        else:
            raise KeyError("unknown face control %r" % name)

    def get(self, name):
        return self.values.get(name, 0.0)

    # -- friendly wrappers
    def look(self, x=0.0, y=0.0, frame=None):
        self.values["look_x"] = float(x); self.set("look_y", y, frame)

    def blink(self, v=1.0, frame=None):
        self.set("blink", v, frame)

    def brows(self, up=0.0, down=0.0, angry=0.0, sad=0.0, frame=None):
        for k, v in (("brow_up", up), ("brow_down", down), ("brow_angry", angry), ("brow_sad", sad)):
            self.set(k, v, frame)

    def jaw(self, v, frame=None):
        self.set("jaw", v, frame)

    def _apply(self, table, frame, strength, reset):
        if reset:
            for k in self.SIDED + self.MOUTH + ("jaw",):
                if k not in table:
                    self.set(k, 0.0, frame)
        for k, v in table.items():
            self.set(k, v * strength, frame)

    def viseme(self, name, frame=None, strength=1.0):
        t = dict(self.VISEME[name])
        for k in self.MOUTH + ("jaw",):
            t.setdefault(k, 0.0)
        self._apply(t, frame, strength, False)

    def expression(self, name, frame=None, strength=1.0):
        self._apply(self.EXPR[name], frame, strength, True)

    def reset(self, frame=None):
        self.expression("neutral", frame); self.look(0, 0, frame)


def finish_head(head, info, J, mats):
    """Cut the lip line into the decimated head (so the mouth can open), add the mouth shape keys.
    Returns per-vertex jaw weights."""
    me = head.data; hf, fp = info["hf"], info["fp"]
    mz, yc = fp["mouth_z"], fp["mouth_w"]
    zc = hf.cz + hf.hh * mz; yw = hf.hh * hf.wy * yc
    bm = bmesh.new(); bm.from_mesh(me)

    def nrm_pt(v):
        return hf.N(np.array(v))
    faces = []
    for f_ in bm.faces:
        n = nrm_pt(f_.calc_center_median())
        if n[0] > 0.18 and abs(n[1]) < yc + 0.05 and abs(n[2] - mz) < 0.06:
            faces.append(f_)
    geom = list({v for f_ in faces for v in f_.verts}) + list({e for f_ in faces for e in f_.edges}) + faces
    res = bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-5, plane_co=(0, 0, zc), plane_no=(0, 0, 1))
    x_min = hf.hx + 0.18 * hf.hh
    cut = [e for e in bm.edges
           if all(abs(v.co.z - zc) < 2e-5 and abs(v.co.y) < yw * 1.001 + 1e-6 and v.co.x > x_min for v in e.verts)]
    bmesh.ops.split_edges(bm, edges=cut)
    bmesh.ops.triangulate(bm, faces=[f_ for f_ in bm.faces if len(f_.verts) > 3])
    bm.verts.index_update(); bm.verts.ensure_lookup_table()
    lipflag = np.zeros(len(bm.verts), np.int8)                    # +1 upper lip edge, -1 lower lip edge
    for v in bm.verts:
        if abs(v.co.z - zc) < 2e-5 and abs(v.co.y) < yw * 1.001 + 1e-6 and v.co.x > hf.hx + 0.18 * hf.hh and v.is_boundary:
            zavg = sum(f_.calc_center_median().z for f_ in v.link_faces) / max(len(v.link_faces), 1)
            lipflag[v.index] = 1 if zavg > zc else -1
    bm.to_mesh(me); bm.free(); me.update()
    me.shade_flat()
    co0 = get_co(me).astype(np.float64)
    n = hf.N(co0)
    x, y, z = n[:, 0], n[:, 1], n[:, 2]
    upper = np.where(lipflag != 0, lipflag > 0, z > mz)
    wj = jaw_weight(n, fp)
    wj = np.where(lipflag > 0, 0.0, np.where(lipflag < 0, np.maximum(wj, ss(yc, yc * 0.7, np.abs(y))), wj))
    info["hinge"] = hf.P(-0.06, 0, 0.30)
    # rest pose: lips a hair apart so the mouth reads as a dark line
    taper = np.sqrt(np.clip(1 - (y / yc) ** 2, 0, 1))
    co = co0.copy()
    co[:, 2] += lipflag * 0.0034 * hf.hh * taper
    set_co(me, co)
    head.shape_key_add(name="Basis")
    front = ss(0.10, 0.24, x)
    sg = np.sign(y)
    dcor = np.sqrt((np.abs(y) - yc) ** 2 + (z - mz) ** 2)
    gc = np.exp(-(dcor / 0.080) ** 2) * front
    gck = np.exp(-(((np.abs(y) - 0.20) ** 2 + (z - 0.30) ** 2) / 0.10 ** 2)) * front
    g2 = np.exp(-(y / 0.050) ** 2 - ((z - mz) / 0.040) ** 2) * front
    g2w = np.exp(-(y / 0.075) ** 2 - ((z - mz) / 0.045) ** 2) * front
    gl = np.exp(-(y / 0.115) ** 2 - ((z - mz) / 0.065) ** 2) * front
    gmid = np.exp(-(y / 0.06) ** 2 - ((z - mz) / 0.05) ** 2) * front
    Z0 = np.zeros_like(x)
    keys = {
        "smile": (gc * -0.016 + gck * 0.006, sg * gc * 0.026, gc * 0.044 + gck * 0.016 - gmid * 0.004),
        "frown": (gc * -0.004, -sg * gc * 0.008, gc * -0.036 + gmid * np.where(upper, 0.0, 0.007)),
        "wide": (gc * -0.012, sg * gc * 0.032, gc * 0.004),
        "o": (gl * 0.024, -y * 0.46 * gl, np.where(upper, 0.016, -0.022) * g2),
        "lips_part": (Z0, Z0, np.where(upper, 0.006, -0.012) * g2w),
        "lips_closed": (Z0, Z0, -lipflag * 0.0034 * taper),
    }
    hh, wy = hf.hh, hf.wy
    for name, (dx, dy, dz) in keys.items():
        d = np.stack([dx * hh, dy * hh * wy, dz * hh], 1)
        kb = head.shape_key_add(name=name)
        kb.data.foreach_set("co", (co + d).astype(F).ravel())
    return wj


def build_mouth_parts(info, mats, head_field):
    """Mouth bag (dark pocket behind the lips), teeth and tongue. Returns (bag, upper teeth, lower teeth+tongue)."""
    hf, fp = info["hf"], info["fp"]; P, r = hf.P, hf.r
    mz, mw = fp["mouth_z"], fp["mouth_w"]
    # --- bag: half an ellipsoid opening forward, every point kept safely inside the skin
    seg = 14; rings = [(0.0, 1.0), (0.25, 0.97), (0.55, 0.84), (0.80, 0.60), (0.95, 0.32)]
    V = []; Fc = []
    for (t, sc) in rings:
        for j in range(seg):
            a = 2 * math.pi * j / seg
            V.append(P(0.335 - 0.20 * t, mw * 1.12 * sc * math.cos(a), mz - 0.008 + 0.048 * sc * math.sin(a)))
    V.append(P(0.335 - 0.205, 0, mz - 0.008))
    V = np.array(V)
    for _ in range(30):
        d = head_field.sample(V)
        V[:, 0] -= np.where(d > -0.0035, 0.0015, 0.0)
    for i in range(len(rings) - 1):
        for j in range(seg):
            a = i * seg + j; b = i * seg + (j + 1) % seg
            Fc.append((a, b, b + seg, a + seg))
    last = (len(rings) - 1) * seg
    for j in range(seg):
        Fc.append((last + j, last + (j + 1) % seg, len(V) - 1))
    me = mesh_from_polys("mouth_bag", V, Fc); me.materials.append(mats["mouth"]); me.shade_smooth()
    bag = _link(bpy.data.objects.new("mouth_bag", me))
    up = MeshBag(); lo = MeshBag()

    def arc(z0, z1, rad, th, n=9, span=62):
        V = []; Fc = []
        for i in range(n):
            a = math.radians(-span + 2 * span * i / (n - 1))
            for rr in (rad, rad - th):
                for zz in (z0, z1):
                    V.append(P(0.318 - rad + rr * math.cos(a), rr * math.sin(a) * 1.05, zz))
        for i in range(n - 1):
            a = i * 4; b = a + 4
            Fc += [(a, b, b + 1, a + 1), (a + 2, a + 3, b + 3, b + 2), (a, a + 2, b + 2, b), (a + 1, b + 1, b + 3, a + 3)]
        Fc += [(0, 1, 3, 2), ((n - 1) * 4, (n - 1) * 4 + 2, (n - 1) * 4 + 3, (n - 1) * 4 + 1)]
        return V, Fc
    up.add(*arc(mz + 0.006, mz + 0.040, 0.100, 0.016), mats["teeth"])
    lo.add(*arc(mz - 0.044, mz - 0.010, 0.093, 0.016), mats["teeth"])
    V = []; Fc = []
    for i, (xx, w, zt) in enumerate(((0.10, 0.045, -0.035), (0.17, 0.060, -0.028), (0.23, 0.056, -0.026), (0.280, 0.034, -0.032))):
        V += [P(xx, -w, mz + zt - 0.008), P(xx, -w * 0.5, mz + zt + 0.004), P(xx, w * 0.5, mz + zt + 0.004), P(xx, w, mz + zt - 0.008), P(xx, 0, mz + zt - 0.022)]
    for i in range(3):
        for k in range(5):
            a = i * 5 + k; b = i * 5 + (k + 1) % 5
            Fc.append((a, a + 5, b + 5, b))
    Fc.append((15, 16, 17, 18, 19))
    lo.add(V, Fc, mats["tongue"])
    return bag, up.object("teeth_upper"), lo.object("teeth_lower")


# =============================================================================================== assembly
class Ctx:
    """Build context handed to garment / accessory functions."""
    def __init__(self, spec, name, J, lay, arm):
        self.spec, self.name, self.J, self.lay, self.arm = spec, name, J, lay, arm
        self.q = float(spec.get("detail", 1.0))
        self.meshes = []; self.parts = {}; self.info = {}
        self.sleeve = "none"                         # set by the top garment: long / short / none
        self.timing = []

    def tris(self, n):
        return max(min(n, 220), int(n * self.q))

    def mat(self, key, color, **kw):
        return material("%s_%s" % (self.name, key), color, **kw)

    def add(self, obj, part, mode="body", rigid=None, extra=None, lay=None):
        """Register a finished mesh: name it, skin it, remember it."""
        if obj is None:
            return None
        obj.name = "%s_%s" % (self.name, part); obj.data.name = obj.name
        obj["hs_part"] = part
        bind(obj, self.arm, self.J, mode, lay, rigid, extra)
        self.meshes.append(obj); self.parts[part] = obj
        return obj


def darker(c, k=0.8):
    return tuple(max(0.0, min(1.0, x * k)) for x in c)


def _joint_protect(J, kind):
    """Density masks so joints keep enough triangles to bend."""
    sh, el, kn, hj = J["UpperArm_L"], J["ForeArm_L"], J["Shin_L"], J["Thigh_L"]
    if kind == "top":
        return lambda co: np.maximum(ss(0.075, 0.045, np.abs(np.abs(co[:, 1]) - el[1])),
                                     ss(0.07, 0.04, np.abs(np.abs(co[:, 1]) - sh[1])) * (co[:, 2] > sh[2] - 0.09))
    return lambda co: np.maximum(ss(0.08, 0.05, np.abs(co[:, 2] - kn[2])), ss(0.07, 0.04, np.abs(co[:, 2] - hj[2] + 0.01)))


# ----------------------------------------------------------------------------------------------- garments
def garment_top(ctx, g):
    """Hoodie / jacket / tee family (see SPEC_DOC)."""
    J = ctx.J
    col = g.get("color", (0.27, 0.45, 0.68)); ribc = g.get("rib_color", darker(col, 0.93))
    m_body = ctx.mat(g["type"], col, rough=0.92, sheen=0.25); m_rib = ctx.mat(g["type"] + "_rib", ribc, rough=0.95, sheen=0.25)
    fl, info = sculpt_hoodie(J, g)
    ctx.info["top"] = info; ctx.sleeve = g.get("sleeve", "long")
    body = field_object("top", fl["body"], ctx.tris(g.get("tris", 1000)), m_body, protect=_joint_protect(J, "top"), protect_gain=2.2)
    crumple(body, g.get("crumple", 0.0035), 0.045)
    objs = [body]
    if (fl["rib"].d < 0).any():
        objs.append(field_object("rib", fl["rib"], ctx.tris(700), m_rib))
    bvh = bvh_of(objs)
    bag = MeshBag(); d = info["d"]; hem = d["hem"]
    if g.get("zip", True) and g.get("open", True):
        m_tape = ctx.mat("zip_tape", g.get("zip_tape_color", darker(col, 0.80)), rough=0.9)
        m_zip = ctx.mat("zip", g.get("zip_color", (0.62, 0.64, 0.67)), rough=0.45, spec=0.5)
        zs = np.linspace(info["v_bot"] + 0.004, hem + 0.004, 26)
        o = np.stack([np.full_like(zs, 0.4), np.zeros_like(zs), zs], 1)
        hp, hn, ok = drape(bvh, o, (-1, 0, 0))
        hn[:] = (1, 0, 0)
        bag.add(*strip(hp, hn, 0.015, 0.0014, sink=0.004), m_tape)
        bag.add(*strip(hp, hn, 0.0052, 0.0030, sink=0.004), m_zip)
        # slider + pull tab at the top of the zip
        c = hp[0] + np.array([0.0045, 0, -0.004])
        bag.add(*_box(c, (0.004, 0.0075, 0.010)), m_zip)
        bag.add(*_box(c + np.array([0.0035, 0, -0.019]), (0.0022, 0.0048, 0.013)), m_zip)
        # tape continues up both edges of the V opening
        vb, vt, vw = info["v_bot"], info["v_top"], g.get("v_width", 0.047)
        zs = np.linspace(vb + 0.004, vt - 0.018, 9)
        for sg in (1, -1):
            o = np.stack([np.full_like(zs, 0.4), sg * ((zs - vb) / (vt - vb) * vw + 0.0075), zs], 1)
            hp2, hn2, ok = drape(bvh, o, (-1, 0, 0))
            if ok.all():
                bag.add(*strip(hp2, hn2, 0.0075, 0.0022, sink=0.003), m_zip)
    if g.get("cords", g.get("hood", True)):
        m_cord = ctx.mat("cord", g.get("cord_color", darker(col, 0.72)), rough=0.9)
        m_tip = ctx.mat("cord_tip", g.get("cord_tip_color", (0.70, 0.72, 0.75)), rough=0.5)
        vb, vt, vw = info["v_bot"], info["v_top"], g.get("v_width", 0.047)
        for sg, ln in ((1, 0.150), (-1, 0.135)):
            zs = np.linspace(vt - 0.030, vt - 0.030 - ln, 14)
            ys = np.maximum(0.036, (zs - vb) / (vt - vb) * vw + 0.016) * sg
            o = np.stack([np.full_like(zs, 0.4), ys, zs], 1)
            hp, hn, ok = drape(bvh, o, (-1, 0, 0))
            hp = hp + hn * 0.0032
            hp[:, 0] = np.maximum(hp[:, 0], np.minimum.accumulate(hp[:, 0][::-1])[::-1] * 0 + hp[:, 0])
            bag.add(*tube(hp, 0.0034, 6), m_cord)
            tip = np.array([hp[-1], hp[-1] + (hp[-1] - hp[-2]) / np.linalg.norm(hp[-1] - hp[-2]) * 0.016])
            bag.add(*tube(tip, 0.0042, 6), m_tip)
            # eyelet where the cord leaves the hood
            bag.add(*_box(hp[0] + hn[0] * 0.001, (0.003, 0.0065, 0.0065)), m_tip)
    objs.append(bag.object("top_trim"))
    return ctx.add(join("top", objs), g["type"], mode="top")


def _box(c, half):
    c = np.asarray(c, float); hx, hy, hz = half
    v = [c + np.array([sx * hx, sy * hy, sz * hz]) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    return v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]


def garment_tee_collar(ctx, g):
    m = ctx.mat("tee", g.get("color", (0.62, 0.63, 0.64)), rough=0.92)
    o = field_object("tee", sculpt_tee_collar(ctx.J, g), ctx.tris(420), m)
    return ctx.add(o, "tee", mode="top")


def garment_jeans(ctx, g):
    J = ctx.J
    col = g.get("color", (0.29, 0.44, 0.62)); cuffc = g.get("cuff_color", tuple(min(1, x * 1.22 + 0.03) for x in col))
    m = ctx.mat("trousers", col, rough=0.88); mc = ctx.mat("trousers_cuff", cuffc, rough=0.88)
    ms = ctx.mat("trousers_seam", g.get("seam_color", darker(col, 0.78)), rough=0.9)
    fl, info = sculpt_jeans(J, g); ctx.info["trousers"] = info
    body = field_object("trousers", fl["body"], ctx.tris(g.get("tris", 800)), m, protect=_joint_protect(J, "bottom"), protect_gain=2.2)
    crumple(body, g.get("crumple", 0.0028), 0.045, seed=3.0)
    objs = [body]
    if g.get("cuffs", True):
        cf = field_object("cuffs", fl["cuff"], ctx.tris(260), mc)
        objs += [cf, mirror_object(cf, "cuffR")]
    bvh = bvh_of([body]); bag = MeshBag()
    hip, kn, an = J["Thigh_L"], J["Shin_L"], J["Foot_L"]; waist, cz, hw = info["waist"], info["crotch"], info["hw"]
    cz0, ch = info["cuff"]

    def seam(orig, direction, width=0.0042, thick=0.0012):
        hp, hn, ok = drape(bvh, orig, direction)
        if ok.all():
            bag.mirrored(*strip(hp, hn, width, thick, sink=0.002), ms)
    if g.get("seams", True):
        zs = np.linspace(waist - 0.02, cz0 + ch + 0.004, 30)
        seam(np.stack([np.full_like(zs, -0.004), np.full_like(zs, 0.4), zs], 1), (0, -1, 0))                # outer side seam
        zs = np.linspace(cz - 0.02, cz0 + ch + 0.004, 24)
        seam(np.stack([np.full_like(zs, 0.0), np.full_like(zs, 0.004), zs], 1), (0, 1, 0), width=0.0036)     # inseam
        # front pocket openings (the classic curved scoop)
        t = np.linspace(0, 1, 9)
        py = hw * (0.40 + 0.52 * t); pz = waist - 0.012 - 0.070 * t ** 1.8
        seam(np.stack([np.full_like(t, 0.4), py, pz], 1), (-1, 0, 0), width=0.0046, thick=0.0016)
        # fly
        t = np.linspace(0, 1, 8)
        fy = 0.021 - 0.019 * t ** 3; fz = waist - 0.012 - (waist - cz - 0.035) * t
        hp, hn, ok = drape(bvh, np.stack([np.full_like(t, 0.4), fy, fz], 1), (-1, 0, 0))
        if ok.all():
            bag.add(*strip(hp, hn, 0.0042, 0.0012), ms)
        # back pockets
        pc = np.array([0.0, hw * 0.50, hip[2] + 0.018])
        w2, h2 = 0.036, 0.046
        outline = [(-w2, h2), (-w2, -h2 * 0.55), (0, -h2), (w2, -h2 * 0.55), (w2, h2), (-w2, h2)]
        pts = []
        for (a, b) in zip(outline[:-1], outline[1:]):
            for u in np.linspace(0, 1, 5)[:-1]:
                pts.append((a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u))
        pts.append(outline[-1]); pts = np.array(pts)
        seam(np.stack([np.full(len(pts), -0.4), pc[1] + pts[:, 0], pc[2] + pts[:, 1]], 1), (1, 0, 0), width=0.004, thick=0.0016)
        # yoke line across the seat
        t = np.linspace(0, 1, 9)
        seam(np.stack([np.full_like(t, -0.4), 0.004 + hw * 0.93 * t, waist - 0.042 + 0.014 * t], 1), (1, 0, 0), width=0.0036)
    objs.append(bag.object("trouser_trim"))
    return ctx.add(join("trousers", objs), g["type"], mode="bottom")


def garment_sneakers(ctx, g):
    J = ctx.J
    parts, si = sculpt_sneaker(J, g); ctx.info["shoe"] = si
    base = g.get("color", (0.60, 0.61, 0.63)); acc = g.get("accent", (0.36, 0.55, 0.80)); rub = g.get("rubber", (0.90, 0.90, 0.88))
    cols = dict(sole=rub, upper=base, toecap=tuple(min(1, x * 1.03) for x in rub), foxing=darker(rub, 0.96), tongue=acc,
                eyestay=darker(base, 0.90), heel=darker(base, 0.82), flash=acc, collar=darker(base, 0.72))
    tr = dict(sole=420, upper=620, toecap=260, foxing=300, tongue=110, eyestay=200, heel=160, flash=80, collar=120)
    objs = []
    for k, fd in parts.items():
        rough = 0.6 if k in ("sole", "toecap", "foxing") else 0.9
        objs.append(field_object("shoe_" + k, fd, ctx.tris(tr[k]), ctx.mat("shoe_" + k, cols[k], rough=rough)))
    bag = MeshBag(); L, W, ox, oy, top, sole_h = si["L"], si["W"], si["ox"], si["oy"], si["top"], si["sole_h"]
    if g.get("laces", True):
        ml = ctx.mat("shoe_lace", g.get("lace_color", (0.93, 0.93, 0.91)), rough=0.9)
        bvh = bvh_of(objs)
        xs = ox + L * np.array([0.455, 0.395, 0.335, 0.275, 0.215])
        prev = None
        for i, xx in enumerate(xs):
            ys = np.linspace(-0.030, 0.030, 7)
            o = np.stack([np.full_like(ys, xx), oy + ys, np.full_like(ys, 0.5)], 1)
            hp, hn, ok = drape(bvh, o, (0, 0, -1))
            hn[:] = hn.mean(0) / np.linalg.norm(hn.mean(0))
            bag.add(*strip(hp, hn, 0.0078, 0.0034, sink=0.003), ml)
        # bow: two loops and two ends at the top eyelets
        o = np.array([[xs[-1] - 0.004, oy, 0.5]]); hp, hn, ok = drape(bvh, o, (0, 0, -1)); c = hp[0] + np.array([0, 0, 0.004])
        for sg in (1, -1):
            loop = [c, c + np.array([0.004, 0.016 * sg, 0.006]), c + np.array([0.012, 0.030 * sg, 0.001]), c + np.array([0.020, 0.018 * sg, -0.002]), c + np.array([0.008, 0.002 * sg, 0.002])]
            bag.add(*tube(loop, 0.0026, 5), ml)
            end = [c, c + np.array([0.018, 0.012 * sg, -0.004]), c + np.array([0.034, 0.024 * sg, -0.016])]
            bag.add(*tube(end, 0.0024, 5), ml)
        bag.add(*_box(c, (0.005, 0.005, 0.004)), ml)
    objs.append(bag.object("shoe_trim"))
    left = join("shoe_L", objs)
    right = mirror_object(left, "shoe_R")
    ctx.add(left, "shoe_L", mode="shoe"); ctx.add(right, "shoe_R", mode="shoe")
    return left


GARMENTS = {"hoodie": garment_top, "jacket": garment_top, "top": garment_top, "tee_collar": garment_tee_collar,
            "jeans": garment_jeans, "trousers": garment_jeans, "sneakers": garment_sneakers}


def accessory_headphones(ctx, a):
    mats = [ctx.mat("hp_shell", a.get("color", (0.23, 0.24, 0.26)), rough=0.55), ctx.mat("hp_cushion", a.get("cushion_color", (0.11, 0.11, 0.12)), rough=0.85)]
    return ctx.add(build_headphones(ctx.J, ctx.spec, a, mats), "headphones", rigid="Chest")


ACCESSORIES = {"headphones": accessory_headphones}


# ----------------------------------------------------------------------------------------------- the entry point
def build_human(spec, name="Jack", location=(0, 0, 0)):
    """Build one human from a spec (see SPEC_DOC). Returns dict(armature, meshes, face, tris, seconds, parts, joints)."""
    t0 = time.time()
    user_spec = spec
    scale = (spec["height"] - spec["head"]["height"]) / 1.140        # body is sculpted at Jack's scale, then scaled
    spec = dict(spec)
    spec["head"] = {k: (v / scale if k in ("height", "width") else v) for k, v in spec["head"].items()}
    spec["height"] = 1.140 + spec["head"]["height"]
    J = skeleton(spec)
    lay, _, _ = hand_layout(J, spec)
    fingers = spec.get("fingers", True)
    arm = build_armature(name, bone_layout(J, spec, lay if fingers else None))
    ctx = Ctx(spec, name, J, lay, arm)
    skin_c = spec.get("skin", (0.93, 0.74, 0.60))
    m_skin = ctx.mat("skin", skin_c, rough=0.72, sss=0.12, spec=0.3)

    # ---- garments first: they decide how much skin is needed
    for g in spec.get("garments", []):
        GARMENTS[g["type"]](ctx, g)

    # ---- head
    hfld, info = sculpt_head(J, spec)
    hf, fp, ec = info["hf"], info["fp"], info["eye_c"]

    def face_protect(co):
        n = hf.N(co.astype(np.float64))
        front = ss(0.12, 0.22, n[:, 0]) * ss(0.10, 0.14, n[:, 2]) * ss(0.66, 0.60, n[:, 2])
        ear = ss(0.33, 0.37, np.abs(n[:, 1])) * ss(0.18, 0.22, n[:, 2]) * ss(0.50, 0.46, n[:, 2])
        return np.maximum(front, ear)
    head = field_object("head", hfld, ctx.tris(spec.get("head_tris", 3000)), m_skin, protect=face_protect, protect_gain=5.0, sym=True)
    mm = dict(mouth=ctx.mat("mouth", (0.30, 0.11, 0.10), rough=0.8), teeth=ctx.mat("teeth", (0.92, 0.91, 0.88), rough=0.5),
              tongue=ctx.mat("tongue", (0.75, 0.38, 0.38), rough=0.7))
    wj = finish_head(head, info, J, mm)

    def jaw_extra(co, W):
        hw = W.get("Head", np.zeros(len(co)))
        W["Jaw"] = hw * wj; W["Head"] = hw * (1 - wj)
        return W
    ctx.add(head, "head", mode="head", extra=jaw_extra)
    bag, tu, tl = build_mouth_parts(info, mm, hfld)
    zc = hf.cz + hf.hh * fp["mouth_z"]
    ctx.add(bag, "mouth", rigid="Head", extra=lambda co, W: (lambda w: {"Head": 1 - w, "Jaw": w})(ss(zc + 0.004, zc - 0.004, co[:, 2])))
    ctx.add(tu, "teeth_upper", rigid="Head"); ctx.add(tl, "teeth_lower", rigid="Jaw")

    # ---- eyes, lids, brows
    eyes = spec.get("eyes", {}); hair = spec.get("hair", {})
    hair_c = hair.get("color", (0.42, 0.27, 0.18))
    em = [ctx.mat("sclera", (0.92, 0.92, 0.91), rough=0.45), ctx.mat("iris", eyes.get("iris", (0.26, 0.19, 0.15)), rough=0.45),
          ctx.mat("pupil", (0.03, 0.025, 0.025), rough=0.4)]
    lm = [m_skin, ctx.mat("lash", eyes.get("lash", (0.17, 0.11, 0.09)), rough=0.8)]
    m_brow = ctx.mat("brow", spec.get("brow_color", darker(hair_c, 0.80)), rough=0.85)
    lids = {}; brows = {}
    for s_, sg in (("L", 1), ("R", -1)):
        ctx.add(build_eye("eye", hf, fp, ec, sg, em), "eye_" + s_, rigid="Eye_" + s_)
        lids[s_] = ctx.add(build_lids("lid", hf, fp, ec, sg, lm), "lid_" + s_, rigid="Head")
        brows[s_] = ctx.add(build_brow("brow", hf, fp, hfld, sg, m_brow), "brow_" + s_, rigid="Head")

    # ---- hair
    if hair.get("style", "spiky"):
        m_hair = ctx.mat("hair", hair_c, rough=0.85)
        ctx.add(join("hair", build_hair(J, spec, hfld, m_hair)), "hair", rigid="Head")

    # ---- hands (and bare arms when the top has short or no sleeves)
    arm_from = {"long": None, "short": "shoulder", "none": "shoulder"}[ctx.sleeve]
    hand_f, _ = sculpt_hand(J, spec, arm_from=arm_from)
    wr = J["Hand_L"]
    hl = field_object("hand", hand_f, ctx.tris(spec.get("hand_tris", 1500 if not arm_from else 2000)), m_skin,
                      protect=lambda co: (co[:, 1] > wr[1] + 0.02).astype(float), protect_gain=2.0)
    hr = mirror_object(hl, "handR")
    ctx.add(hl, "hand_L", mode="body", lay=lay if fingers else None)
    ctx.add(hr, "hand_R", mode="body", lay=lay if fingers else None)

    # ---- accessories
    for a in spec.get("accessories", []):
        ACCESSORIES[a["type"]](ctx, a)

    face = Face(arm, head, lids, brows)
    arm.location = location; arm.scale = (scale, scale, scale)
    arm["hs_human"] = True
    tris = sum(tri_count(o) for o in ctx.meshes)
    return dict(armature=arm, meshes=ctx.meshes, face=face, tris=tris, seconds=time.time() - t0, parts=ctx.parts, joints=J,
                info=ctx.info, scale=scale, spec=user_spec)


def extra(spec, detail=0.4):
    """Cheaper copy of a spec for background characters: fewer triangles, mitten hands, no stitched seams."""
    out = dict(spec); out["detail"] = detail; out["fingers"] = False
    out["garments"] = [dict(g, seams=False) for g in spec.get("garments", [])]
    return out


# A second spec, only to show that an adult in different clothes is "a new spec" (not one of the film's cast).
DEMO_ADULT = dict(
    height=1.66, head=dict(height=0.235, width=0.185),
    body=dict(shoulder_y=0.128, hip_y=0.092, hip_joint=0.555, knee=0.305),
    skin=(0.90, 0.72, 0.60), face=dict(neck_r=0.20, eye_r=0.105, eye_w=0.078, iris=0.036, pupil=0.017, cheek=0.6, brow_thick=0.026),
    hair=dict(style="spiky", color=(0.36, 0.23, 0.16), volume=0.8, length=0.8),
    garments=[
        dict(type="tee_collar", color=(0.92, 0.92, 0.92)),
        dict(type="top", color=(0.60, 0.78, 0.86), hood=False, zip=False, pocket=False, cords=False, sleeve="short", rib=0.0,
             v_width=0.040),
        dict(type="trousers", color=(0.60, 0.78, 0.86), cuffs=False, seams=False),
        dict(type="sneakers", color=(0.93, 0.93, 0.93), accent=(0.93, 0.93, 0.93), laces=False),
    ],
)
