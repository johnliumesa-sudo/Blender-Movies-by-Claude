"""Gimkit movie sets. Each builder makes one location under a root empty at `O` and returns a dict of
handles (things shots animate). Local axes: x across, y depth, z up."""
import bpy, math, random
from mathutils import Vector
import gk_assets as gk
from gk_cast import prim, mat, lin, BLACK
import sets_ep1 as _e1                                    # episode 1 rebuild pass (materials + set upgrades)

def root(name, O):
    e = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(e); e.location = O; return e
def noise_mat(c1, c2, scale, rough=0.9, bump=0.0, coat=0.0):
    m = bpy.data.materials.new("nz"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = 6
    r = nt.nodes.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].color = (*lin(c1), 1); r.color_ramp.elements[1].color = (*lin(c2), 1)
    r.color_ramp.elements[0].position = 0.35; r.color_ramp.elements[1].position = 0.65
    nt.links.new(n.outputs["Fac"], r.inputs["Fac"]); nt.links.new(r.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough; b.inputs["Coat Weight"].default_value = coat
    if bump:
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump
        nt.links.new(n.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m
def checker_mat(c1, c2, scale, rough=0.35):
    m = bpy.data.materials.new("chk"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexChecker"); t.inputs["Scale"].default_value = scale
    t.inputs["Color1"].default_value = (*lin(c1), 1); t.inputs["Color2"].default_value = (*lin(c2), 1)
    co = nt.nodes.new("ShaderNodeTexCoord"); nt.links.new(co.outputs["Object"], t.inputs["Vector"])
    nt.links.new(t.outputs["Color"], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = rough; return m
def glow(c, e=3.0): return mat(c, 0.4, emit=e)
def text(s, loc, size, parent, m, rot=(math.pi / 2, 0, 0), align="CENTER", extrude=0.01):
    cu = bpy.data.curves.new("txt", "FONT"); cu.body = s; cu.size = size; cu.align_x = align; cu.align_y = "CENTER"; cu.extrude = extrude
    o = bpy.data.objects.new("Text", cu); bpy.context.scene.collection.objects.link(o)
    o.parent = parent; o.location = loc; o.rotation_euler = rot; cu.materials.append(m); return o
def area(parent, loc, size, energy, col=(1, 1, 1), rot=(0, 0, 0), name="Area"):
    L = bpy.data.lights.new(name, "AREA"); L.energy = energy; L.size = size; L.color = col
    o = bpy.data.objects.new(name, L); bpy.context.scene.collection.objects.link(o); o.parent = parent; o.location = loc; o.rotation_euler = rot; return o
def point(parent, loc, energy, col=(1, 1, 1), r=0.1, name="Point"):
    L = bpy.data.lights.new(name, "POINT"); L.energy = energy; L.color = col; L.shadow_soft_size = r
    o = bpy.data.objects.new(name, L); bpy.context.scene.collection.objects.link(o); o.parent = parent; o.location = loc; return o
def ceiling(R, x0, x1, y0, y1, z, m):
    c = prim("cube", ((x1 - x0) / 2, (y1 - y0) / 2, 0.05), ((x0 + x1) / 2, (y0 + y1) / 2, z + 0.05), m, R, bevel=0)
    c.visible_shadow = False; c.visible_diffuse = False; c.visible_glossy = False; return c
def box(R, lo, hi, m, bevel=0.02):
    return prim("cube", tuple((hi[i] - lo[i]) / 2 for i in range(3)), tuple((hi[i] + lo[i]) / 2 for i in range(3)), m, R, bevel=bevel)

WALL = (0.93, 0.9, 0.82); TRIM = (0.35, 0.5, 0.65)
def desk_set(R, x, y, kid=True, laptop=True, face=1):
    """Student desk + chair; the sitter faces +y (face=1). Returns the laptop screen object."""
    wood = MAT["desk"]; metal = MAT["metal"]; h = 0.53 if kid else 0.72
    box(R, (x - 0.45, y + 0.25, h - 0.03), (x + 0.45, y + 0.8, h), wood, 0.012)
    for sx in (-0.4, 0.4):
        for sy in (0.3, 0.75): prim("cyl", (0.018, 0.018, (h - 0.03) / 2), (x + sx, y + sy, (h - 0.03) / 2), metal, R)
    box(R, (x - 0.4, y + 0.3, h - 0.14), (x + 0.4, y + 0.75, h - 0.1), metal, 0.008)
    sh = 0.335 if kid else 0.42
    box(R, (x - 0.2, y - 0.2, sh - 0.03), (x + 0.2, y + 0.2, sh), MAT["chair"], 0.015)
    box(R, (x - 0.2, y - 0.23, sh + 0.12), (x + 0.2, y - 0.19, sh + 0.42), MAT["chair"], 0.015)
    for sx in (-0.17, 0.17):
        for sy in (-0.17, 0.17): prim("cyl", (0.014, 0.014, (sh - 0.03) / 2), (x + sx, y + sy, (sh - 0.03) / 2), metal, R)
        prim("cyl", (0.014, 0.014, 0.23), (x + sx, y - 0.21, sh + 0.2), metal, R)
    scr = None
    if laptop:
        box(R, (x - 0.17, y + 0.36, h), (x + 0.17, y + 0.6, h + 0.015), MAT["laptop"], 0.006)
        box(R, (x - 0.17, y + 0.6, h), (x + 0.17, y + 0.615, h + 0.23), MAT["laptop"], 0.006)
        scr = box(R, (x - 0.155, y + 0.595, h + 0.02), (x + 0.155, y + 0.6, h + 0.215), MAT["screen"], 0.0)
    return scr
MAT = {}
def init_mats():
    MAT.update(desk=noise_mat((0.85, 0.7, 0.5), (0.75, 0.6, 0.4), 12, 0.5), metal=mat((0.55, 0.57, 0.6), 0.45), chair=mat((0.2, 0.45, 0.7), 0.5),
               laptop=mat((0.75, 0.76, 0.8), 0.45), screen=glow((0.45, 0.75, 1.0), 1.6), wall=mat(WALL, 0.9), trim=mat(TRIM, 0.6),
               floor=checker_mat((0.82, 0.8, 0.75), (0.7, 0.72, 0.74), 1.6, 0.5), glass=mat((0.55, 0.75, 0.9), 0.05, coat=1.0), white=mat((0.96, 0.96, 0.94), 0.5),
               brick=_e1.brick_mat(), dark=mat((0.12, 0.12, 0.14), 0.5), gold=mat((1.0, 0.8, 0.25), 0.45),
               wood=noise_mat((0.66, 0.45, 0.24), (0.5, 0.32, 0.16), 14, 0.8, 0.3), iron=mat((0.5, 0.52, 0.56), 0.45), board=mat((0.1, 0.3, 0.22), 0.7),
               grass=noise_mat((0.36, 0.68, 0.27), (0.47, 0.78, 0.33), 1.6, 0.95, 0.15), road=noise_mat((0.3, 0.3, 0.33), (0.24, 0.24, 0.27), 30, 0.9, 0.2),
               stone=noise_mat((0.72, 0.72, 0.74), (0.56, 0.56, 0.6), 20, 0.8, 0.3), gold_s=noise_mat((0.9, 0.68, 0.25), (0.7, 0.5, 0.16), 60, 0.5, 0.05), lightpanel=glow((1.0, 0.97, 0.9), 4.0))

def window(R, x, y0, y1, z0, z1, axis="x"):
    """A glazed window in a wall plane at x (axis='x') or y."""
    g, w = MAT["glass"], MAT["white"]; t = 0.06
    if axis == "x":
        box(R, (x - 0.02, y0, z0), (x + 0.02, y1, z1), g, 0.0)
        for a, b in (((x - t, y0 - t, z0 - t), (x + t, y1 + t, z0)), ((x - t, y0 - t, z1), (x + t, y1 + t, z1 + t)), ((x - t, y0 - t, z0), (x + t, y0, z1)),
                     ((x - t, y1, z0), (x + t, y1 + t, z1)), ((x - t * .6, (y0 + y1) / 2 - 0.02, z0), (x + t * .6, (y0 + y1) / 2 + 0.02, z1))): box(R, a, b, w, 0.01)
    else:
        box(R, (y0, x - 0.02, z0), (y1, x + 0.02, z1), g, 0.0)
        for a, b in (((y0 - t, x - t, z0 - t), (y1 + t, x + t, z0)), ((y0 - t, x - t, z1), (y1 + t, x + t, z1 + t)), ((y0 - t, x - t, z0), (y0, x + t, z1)),
                     ((y1, x - t, z0), (y1 + t, x + t, z1)), (((y0 + y1) / 2 - 0.02, x - t * .6, z0), ((y0 + y1) / 2 + 0.02, x + t * .6, z1))): box(R, a, b, w, 0.01)
def door(R, x, y, axis="y", col=(0.3, 0.45, 0.6), label=None, win=True):
    """Door 1.0 wide x 2.1 tall set in a wall running along x (axis='y': wall plane y=const) or along y."""
    m = mat(col, 0.5); piv = bpy.data.objects.new("DoorPivot", None); bpy.context.scene.collection.objects.link(piv); piv.parent = R
    if axis == "y":
        piv.location = (x - 0.5, y, 0); d = prim("cube", (0.5, 0.03, 1.05), (0.5, 0, 1.05), m, piv, bevel=0.01)
        if win: prim("cube", (0.17, 0.035, 0.25), (0.5, 0, 1.5), MAT["glass"], piv, bevel=0.005)
        prim("sphere", (0.035,) * 3, (0.9, -0.06, 1.0), MAT["gold"], piv)
        box(R, (x - 0.58, y - 0.07, 0), (x - 0.5, y + 0.07, 2.18), MAT["trim"], 0.01); box(R, (x + 0.5, y - 0.07, 0), (x + 0.58, y + 0.07, 2.18), MAT["trim"], 0.01)
        box(R, (x - 0.58, y - 0.07, 2.1), (x + 0.58, y + 0.07, 2.18), MAT["trim"], 0.01)
        if label: text(label, (x, y - 0.05, 2.35), 0.14, R, MAT["dark"])
    else:
        piv.location = (x, y - 0.5, 0); d = prim("cube", (0.03, 0.5, 1.05), (0, 0.5, 1.05), m, piv, bevel=0.01)
        if win: prim("cube", (0.035, 0.17, 0.25), (0, 0.5, 1.5), MAT["glass"], piv, bevel=0.005)
        prim("sphere", (0.035,) * 3, (0.06, 0.9, 1.0), MAT["gold"], piv)
    return piv

# ------------------------------------------------------------------ school exterior
def school_ext(O):
    R = root("EXT", O); H = {}
    box(R, (-60, -40, -0.5), (60, 30, 0), MAT["grass"], 0)
    box(R, (-60, -22, -0.02), (60, -14, 0.02), MAT["road"], 0)
    for i in range(-14, 15): box(R, (i * 4 - 0.8, -18.1, 0.02), (i * 4 + 0.8, -17.9, 0.03), MAT["white"], 0)
    box(R, (-60, -13.6, 0), (60, -11.6, 0.08), MAT["stone"], 0.02)
    box(R, (-2.2, -11.6, 0), (2.2, 0, 0.06), MAT["stone"], 0.02)                       # front path
    # building: 34 wide, 2 floors, brick with white trim
    box(R, (-17, 2, 0), (17, 12, 7.2), MAT["brick"], 0.05); box(R, (-17.3, 1.7, 7.2), (17.3, 12.3, 7.6), MAT["white"], 0.05)
    box(R, (-17.2, 1.85, 0), (17.2, 12.1, 0.5), MAT["stone"], 0.03); box(R, (-17.1, 1.9, 3.55), (17.1, 2.0, 3.75), MAT["white"], 0.02)
    box(R, (-4, 0.6, 0), (4, 2.2, 8.6), MAT["brick"], 0.05); box(R, (-4.3, 0.3, 8.6), (4.3, 2.4, 9.0), MAT["white"], 0.05)   # entrance tower
    prim("cone", (5.2, 2.2, 1.0), (0, 1.3, 10.0), noise_mat((0.3, 0.35, 0.45), (0.24, 0.28, 0.38), 30, 0.7, 0.4), R, segs=4, rot=(0, 0, math.pi / 4), bevel=0.04)
    for k in range(4): box(R, (-3.6 + 0.3 * k, 0.6 - 0.45 * (4 - k), 0), (3.6 - 0.3 * k, 0.6 - 0.45 * (3 - k), 0.14 * (k + 1)), MAT["stone"], 0.02)   # steps
    for sx in (-1, 1):
        prim("cyl", (0.22, 0.22, 1.9), (sx * 2.6, -0.2, 2.45), MAT["white"], R); box(R, (sx * 2.6 - 0.32, -0.52, 0.4), (sx * 2.6 + 0.32, 0.12, 0.6), MAT["stone"], 0.03)
    box(R, (-3.2, -0.6, 4.3), (3.2, 0.6, 4.7), MAT["white"], 0.04)
    H["doors"] = [door(R, sx * 0.52, 0.58, "y", (0.25, 0.4, 0.3)) for sx in (-1, 1)]
    text("MAPLEWOOD MIDDLE SCHOOL", (0, 0.55, 5.4), 0.52, R, MAT["gold"], extrude=0.04)
    prim("cyl", (0.75, 0.75, 0.06), (0, 0.55, 7.2), MAT["white"], R, rot=(math.pi / 2, 0, 0))            # clock
    H["clock_h"] = prim("cube", (0.035, 0.02, 0.2), (0, 0.47, 7.2), MAT["dark"], R, piv=(0, 0, 0.2), bevel=0.005)
    H["clock_m"] = prim("cube", (0.025, 0.02, 0.3), (0, 0.46, 7.2), MAT["dark"], R, piv=(0, 0, 0.3), bevel=0.005)
    H["win_glow"] = []
    for fl in (0, 1):
        for i in range(-7, 8):
            if abs(i) <= 1: continue
            x = i * 2.15; window(R, 1.98, x - 0.7, x + 0.7, 1.2 + fl * 3.5, 2.9 + fl * 3.5, "y")
    for sx in (-1, 1):                                                                    # hedges + trees + lamps
        for i in range(7): gk.fused("Hedge", [gk.B((k * 0.45, 0, 0.35 + 0.05 * math.sin(k * 2 + i)), (0.42, 0.45, 0.4)) for k in range(4)],
                                    lambda x_, y_, z: (0.2, 0.45 + 0.3 * z, 0.2), R, (sx * (5.2 + i * 1.7) - 0.7, 1.2, 0), h=0.05, rough=0.9)
    random.seed(11)
    for x, y in ((-12, -6), (12, -7), (-20, -3), (21, -4), (-26, 6), (27, 5), (-8, -9.5), (8.5, -10), (-30, -9), (30, -8), (-22, 16), (22, 17), (0, 20), (-10, 22), (11, 23)):
        t = gk.blob_tree(x, y, random.uniform(1.6, 2.3), int(x * 7 + y)); t.parent = R; t.scale = (1.5,) * 3
    prim("cyl", (0.06, 0.06, 4.5), (-6.5, -5, 4.5), MAT["metal"], R); prim("sphere", (0.12,) * 3, (-6.5, -5, 9.05), MAT["gold"], R)   # flag
    H["flag"] = prim("cube", (0.8, 0.02, 0.45), (-5.65, -5, 8.4), mat((0.2, 0.45, 0.8), 0.7), R, bevel=0.005)
    box(R, (5.2, -10.6, 0), (9.2, -10.4, 1.5), MAT["brick"], 0.03); box(R, (5.0, -10.7, 1.5), (9.4, -10.3, 1.65), MAT["white"], 0.03)   # sign wall
    text("HOME OF THE OWLS", (7.2, -10.72, 0.85), 0.3, R, MAT["gold"])
    # bus
    B = root("Bus", (0, 0, 0)); B.parent = R; B.location = (-14, -16.2, 0); ye = mat((1.0, 0.78, 0.1), 0.4, coat=0.5)
    prim("cube", (3.6, 1.15, 1.05), (0, 0, 1.75), ye, B, bevel=0.15); prim("cube", (0.7, 1.1, 0.55), (4.0, 0, 1.2), ye, B, bevel=0.12)
    for i in range(6): prim("cube", (0.42, 1.17, 0.38), (-2.9 + i * 1.08, 0, 2.15), MAT["glass"], B, bevel=0.03)
    prim("cube", (0.05, 1.0, 0.4), (3.58, 0, 2.1), MAT["glass"], B, bevel=0.02); prim("cube", (3.62, 1.17, 0.06), (0, 0, 1.35), MAT["dark"], B, bevel=0.01)
    for wx in (-2.4, 3.0):
        for sy in (-1, 1): prim("cyl", (0.48, 0.48, 0.16), (wx, sy * 1.1, 0.5), MAT["dark"], B, rot=(math.pi / 2, 0, 0)); prim("cyl", (0.22, 0.22, 0.17), (wx, sy * 1.1, 0.5), MAT["metal"], B, rot=(math.pi / 2, 0, 0))
    text("SCHOOL BUS", (0, -1.17, 2.72), 0.26, B, MAT["dark"]); H["bus"] = B
    for x in (-9, 9, -24, 24):
        prim("cyl", (0.06, 0.06, 1.8), (x, -11, 1.8), MAT["iron"], R); H["win_glow"].append(prim("sphere", (0.22, 0.22, 0.26), (x, -11, 3.75), glow((1.0, 0.9, 0.6), 0.2), R))
    for i in range(10):
        x = -45 + i * 10 + random.uniform(-2, 2); z = random.uniform(16, 24)
        gk.fused("Cloud", [gk.B((k * 2.6 - 4, 0, 0.7 * math.sin(k * 2.2)), (2.8 + math.sin(k * 1.7), 1.8, 1.6 + 0.5 * math.cos(k))) for k in range(4)], lambda *a: (1, 1, 1), R, (x, 60 + random.uniform(-8, 8), z), h=0.4, rough=1.0, emit=0.5)
    return R, H

# ------------------------------------------------------------------ hallway (x 0..32, y 0..3.6)
def hallway(O):
    R = root("HALL", O); H = {}; W = 3.6; L = 32
    box(R, (0, 0, -0.1), (L, W, 0), checker_mat((0.85, 0.83, 0.78), (0.55, 0.65, 0.75), 1.25, 0.5), 0)
    for y in (0, W):
        s = -1 if y == 0 else 1
        box(R, (0, y - 0.1 * (s < 0), 2.05), (L, y + 0.1 * (s > 0), 3.2), MAT["wall"], 0)
        box(R, (0, y - 0.1 * (s < 0), 0), (L, y + 0.1 * (s > 0), 0.12), MAT["trim"], 0)
    box(R, (-0.1, 0, 0), (0, W, 3.2), MAT["wall"], 0); box(R, (L, 0, 0), (L + 0.1, W, 3.2), MAT["wall"], 0)
    window(R, L, 1.0, 2.6, 1.0, 2.6, "x")
    ceiling(R, 0, L, 0, W, 3.2, MAT["white"])
    lockc = [(0.3, 0.46, 0.62), (0.72, 0.36, 0.3), (0.84, 0.7, 0.36), (0.36, 0.56, 0.47)]     # muted, so faces and costumes carry the colour
    doors_at = {0: [6.0, 16.0, 26.0], W: [10.0, 24.0]}
    for y in (0, W):
        s = 1 if y == 0 else -1; x = 0.3; i = 0
        while x < L - 0.4:
            if any(abs(x + 0.2 - d) < 1.0 for d in doors_at[y]):
                x += 0.42; continue
            m = mat(lockc[(i // 6) % 4], 0.5, coat=0.15)
            lk = box(R, (x, y + s * 0.02 - 0.2 * (s < 0), 0.12), (x + 0.4, y + s * 0.02 + 0.2 * (s > 0) + 0.0, 2.05), m, 0.012)
            for z in (1.75, 1.85, 1.95): box(R, (x + 0.08, y + s * 0.225 - 0.004, z), (x + 0.32, y + s * 0.225 + 0.004, z + 0.03), MAT["dark"], 0)
            prim("cyl", (0.025, 0.012, 0.025), (x + 0.33, y + s * 0.235, 1.15), MAT["metal"], R, rot=(math.pi / 2, 0, 0))
            x += 0.42; i += 1
        for d in doors_at[y]:
            box(R, (d - 0.9, y - 0.1 * (s > 0), 0), (d - 0.58, y + 0.1 * (s < 0) + 0.0, 2.05), MAT["wall"], 0); box(R, (d + 0.58, y - 0.1 * (s > 0), 0), (d + 0.9, y + 0.1 * (s < 0), 2.05), MAT["wall"], 0)
    H["door_a"] = door(R, 6.0, 0.0, "y", label="ROOM 7"); door(R, 16.0, 0.0, "y", label="ROOM 8"); door(R, 26.0, 0.0, "y", label="ROOM 9")
    door(R, 10.0, W, "y", label="LIBRARY")
    H["lab_door"] = door(R, 24.0, W, "y", (0.5, 0.5, 0.55), label="LAB 12")
    box(R, (23.55, W - 0.045, 1.72), (24.45, W - 0.035, 1.95), mat((0.95, 0.8, 0.1), 0.5), 0.005); text("KEEP OUT", (24.0, W - 0.05, 1.835), 0.13, R, MAT["dark"])
    text("- Ms. Ortiz", (24.15, W - 0.05, 1.63), 0.07, R, MAT["dark"])
    kp = box(R, (24.75, W - 0.05, 1.1), (24.95, W - 0.0, 1.4), MAT["dark"], 0.01); H["keypad_led"] = prim("sphere", (0.02,) * 3, (24.85, W - 0.06, 1.36), glow((1.0, 0.2, 0.2), 4), R)
    for i in range(9): prim("cube", (0.018, 0.004, 0.018), (24.8 + (i % 3) * 0.05, W - 0.055, 1.3 - (i // 3) * 0.05), MAT["metal"], R, bevel=0.003)
    H["lights"] = []
    for i in range(6):
        x = 3 + i * 5.2; box(R, (x - 0.7, W / 2 - 0.2, 3.14), (x + 0.7, W / 2 + 0.2, 3.19), MAT["lightpanel"], 0.01)
        H["lights"].append(area(R, (x, W / 2, 3.1), 2.2, 420, (1.0, 0.97, 0.92)))
    for x, c in ((3.0, (0.95, 0.5, 0.3)), (13.0, (0.4, 0.7, 0.5)), (20.0, (0.5, 0.5, 0.9))):          # posters, banner
        box(R, (x - 0.5, 0.21, 2.2), (x + 0.5, 0.23, 2.9), mat(c, 0.6), 0.005); text(("GO OWLS!", "SCIENCE FAIR", "MATHLETES")[int(x) % 3], (x, 0.2, 2.55), 0.13, R, MAT["white"])
    box(R, (29.2, 0.25, 0), (29.8, 0.75, 0.9), mat((0.3, 0.6, 0.85), 0.4), 0.05); prim("cyl", (0.2, 0.2, 0.08), (29.5, 0.5, 0.94), MAT["metal"], R)   # fountain
    H["bucket"] = prim("cyl", (0.2, 0.2, 0.2), (19.0, 0.6, 0.2), mat((0.95, 0.8, 0.15), 0.5), R)
    H["mop"] = prim("cyl", (0.02, 0.02, 0.75), (19.0, 0.5, 0.0), MAT["wood"], R, piv=(0, 0, 0.75), rot=(0.25, 0, 0))
    prim("cube", (0.12, 0.05, 0.06), (0, 0.0, 0.03), MAT["white"], H["mop"], bevel=0.02)
    return R, H

# ------------------------------------------------------------------ classroom (x 0..10, y 0..8), board on y=8
SEATS = [(2.0 + c * 2.0, 1.4 + r * 1.75) for r in range(3) for c in range(4)]
def classroom(O):
    R = root("CLASS", O); H = {}
    box(R, (0, 0, -0.1), (10, 8, 0), noise_mat((0.78, 0.6, 0.4), (0.7, 0.52, 0.34), 6, 0.45, 0.1, coat=0.3), 0)
    box(R, (-0.1, 0, 0), (0, 8, 3.2), MAT["wall"], 0); box(R, (0, 8, 0), (10, 8.1, 3.2), MAT["wall"], 0); box(R, (0, -0.1, 0), (10, 0, 3.2), MAT["wall"], 0)
    box(R, (10, 0, 0), (10.1, 8, 0.9), MAT["wall"], 0); box(R, (10, 0, 2.7), (10.1, 8, 3.2), MAT["wall"], 0)
    for y0 in (0.6, 3.1, 5.6): window(R, 10.05, y0, y0 + 1.9, 0.9, 2.7, "x")
    for y0, y1 in ((0, 0.6), (2.5, 3.1), (5.0, 5.6), (7.5, 8.0)): box(R, (10, y0, 0.9), (10.1, y1, 2.7), MAT["wall"], 0)
    for a, b in (((0, 7.98, 0), (10, 8.0, 0.12)), ((0, 0, 0), (0.02, 8, 0.12)), ((0, 0, 0), (10, 0.02, 0.12))): box(R, a, b, MAT["trim"], 0)
    ceiling(R, 0, 10, 0, 8, 3.2, MAT["white"])
    box(R, (2.2, 7.93, 1.0), (7.8, 7.98, 2.3), MAT["board"], 0.01); box(R, (2.1, 7.9, 0.94), (7.9, 7.99, 1.0), MAT["wood"], 0.01)        # chalkboard
    H["projector"] = box(R, (3.2, 7.9, 1.05), (6.8, 7.92, 2.25), glow((0.92, 0.95, 1.0), 1.2), 0)                                      # projector screen (over board)
    H["proj_text"] = [text("", (5.0, 7.88, 2.0 - i * 0.24), 0.17, R, MAT["dark"]) for i in range(5)]
    text("Ms. Ortiz  -  Science", (1.2, 7.97, 2.55), 0.13, R, MAT["dark"])
    for i, c in enumerate(((0.9, 0.5, 0.3), (0.4, 0.7, 0.5), (0.5, 0.5, 0.9), (0.9, 0.8, 0.3))):                                         # posters on the west wall
        box(R, (0.01, 1.0 + i * 1.5, 1.3), (0.03, 2.1 + i * 1.5, 2.4), mat(c, 0.6), 0.005)
    text("THE PERIODIC TABLE", (0.04, 3.05, 2.2), 0.09, R, MAT["white"], rot=(math.pi / 2, 0, math.pi / 2))
    for r_ in range(4):
        for c_ in range(8): box(R, (0.035, 2.62 + c_ * 0.11, 1.45 + r_ * 0.16), (0.04, 2.71 + c_ * 0.11, 1.58 + r_ * 0.16), mat(((0.9, 0.9, 0.5), (0.6, 0.85, 0.9), (0.95, 0.7, 0.7))[(r_ + c_) % 3], 0.6), 0)
    H["door"] = door(R, 0.0, 6.9, "x", label=None)
    H["screens"] = [desk_set(R, x, y) for x, y in SEATS]
    box(R, (6.6, 6.2, 0.7), (8.6, 7.0, 0.75), MAT["wood"], 0.015); box(R, (6.7, 6.25, 0), (8.5, 6.95, 0.7), noise_mat((0.5, 0.33, 0.18), (0.42, 0.27, 0.14), 10, 0.6), 0.02)   # teacher desk
    prim("sphere", (0.09, 0.09, 0.1), (8.3, 6.6, 0.86), mat((0.85, 0.15, 0.15), 0.3, coat=1), R); box(R, (7.0, 6.4, 0.75), (7.5, 6.8, 0.8), mat((0.3, 0.5, 0.8), 0.6), 0.01)
    prim("sphere", (0.22, 0.22, 0.22), (9.3, 7.3, 1.05), noise_mat((0.25, 0.5, 0.85), (0.35, 0.7, 0.35), 3, 0.5), R); prim("cyl", (0.03, 0.03, 0.4), (9.3, 7.3, 0.42), MAT["metal"], R); prim("cyl", (0.16, 0.16, 0.02), (9.3, 7.3, 0.02), MAT["metal"], R)
    box(R, (0.1, 0.3, 0), (0.5, 2.6, 1.6), MAT["wood"], 0.02)                                                                       # bookshelf
    random.seed(4)
    for sh in range(3):
        y = 0.4
        while y < 2.45:
            w = random.uniform(0.05, 0.1); box(R, (0.2, y, 0.25 + sh * 0.5), (0.52, y + w, 0.25 + sh * 0.5 + random.uniform(0.28, 0.4)), mat((random.random(), random.random() * 0.7, random.random()), 0.6), 0.005); y += w + 0.008
    prim("cyl", (0.22, 0.22, 0.03), (5.0, 7.94, 2.75), MAT["white"], R, rot=(math.pi / 2, 0, 0)); H["clock_m"] = prim("cube", (0.012, 0.01, 0.09), (5.0, 7.9, 2.75), MAT["dark"], R, piv=(0, 0, 0.09), bevel=0.003)
    H["lights"] = [area(R, (x, y, 3.1), 2.5, 380, (1.0, 0.97, 0.92)) for x in (2.8, 7.2) for y in (2.2, 5.8)]
    for x in (2.8, 7.2):
        for y in (2.2, 5.8): box(R, (x - 0.8, y - 0.25, 3.14), (x + 0.8, y + 0.25, 3.19), MAT["lightpanel"], 0.01)
    return R, H

# ------------------------------------------------------------------ the lab (x 0..10, y 0..8); door on y=0 wall at x=2
def lab(O):
    R = root("LAB", O); H = {}
    box(R, (0, 0, -0.1), (10, 8, 0), checker_mat((0.6, 0.63, 0.66), (0.5, 0.53, 0.57), 2.0, 0.5), 0)
    box(R, (-0.1, 0, 0), (0, 8, 3.2), MAT["wall"], 0); box(R, (0, 8, 0), (10, 8.1, 3.2), MAT["wall"], 0)
    box(R, (0, -0.1, 0), (1.42, 0, 3.2), MAT["wall"], 0); box(R, (2.58, -0.1, 0), (10, 0, 3.2), MAT["wall"], 0); box(R, (1.42, -0.1, 2.18), (2.58, 0, 3.2), MAT["wall"], 0)
    box(R, (10, 0, 0), (10.1, 8, 1.0), MAT["wall"], 0); box(R, (10, 0, 2.6), (10.1, 8, 3.2), MAT["wall"], 0); box(R, (10, 0, 1.0), (10.1, 2.6, 2.6), MAT["wall"], 0); box(R, (10, 5.0, 1.0), (10.1, 8, 2.6), MAT["wall"], 0)
    window(R, 10.05, 2.6, 5.0, 1.0, 2.6, "x")
    ceiling(R, 0, 10, 0, 8, 3.2, MAT["white"])
    H["door"] = door(R, 2.0, 0.0, "y", (0.5, 0.5, 0.55))
    top = mat((0.16, 0.17, 0.2), 0.3)
    for a, b in (((0.05, 2.0, 0), (0.75, 7.9, 0.9)), ((0.75, 7.2, 0), (3.2, 7.9, 0.9)), ((6.8, 7.2, 0), (9.95, 7.9, 0.9))):                 # benches
        box(R, a, b, MAT["white"], 0.02); box(R, (a[0] - 0.02, a[1] - 0.02, 0.9), (b[0] + 0.02, b[1] + 0.02, 0.95), top, 0.01)
    H["monitors"] = []
    for (x, y, rz) in ((0.35, 3.0, math.pi / 2), (0.35, 4.3, math.pi / 2), (0.35, 5.6, math.pi / 2), (1.6, 7.6, 0), (7.6, 7.6, 0), (8.9, 7.6, 0)):
        m_ = root("Mon", (x, y, 0.95)); m_.parent = R; m_.rotation_euler = (0, 0, rz)
        prim("cube", (0.36, 0.2, 0.28), (0, 0, 0.36), mat((0.82, 0.8, 0.72), 0.6), m_, bevel=0.04); prim("cube", (0.12, 0.12, 0.04), (0, 0, 0.04), mat((0.82, 0.8, 0.72), 0.6), m_, bevel=0.01)
        sc = prim("cube", (0.29, 0.01, 0.21), (0, -0.2, 0.37), glow((0.2, 0.9, 0.75), 0.3), m_, bevel=0.02); H["monitors"].append(sc)
        prim("cube", (0.3, 0.1, 0.012), (0, -0.42, 0.012), mat((0.75, 0.74, 0.7), 0.6), m_, bevel=0.005)
    random.seed(8)
    for i in range(9):                                                                                         # glassware
        x, y = (0.4, 2.3 + (i % 3) * 0.2) if i < 3 else ((2.3 + (i % 3) * 0.3, 7.55) if i < 6 else (7.0 + (i % 3) * 0.22, 7.45))
        c = random.choice([(0.3, 0.8, 0.5), (0.9, 0.4, 0.7), (0.4, 0.6, 1.0), (1.0, 0.8, 0.3)])
        prim("cone", (0.07, 0.07, 0.09), (x, y, 1.04), mat(c, 0.1, coat=1.0, emit=0.3), R); prim("cyl", (0.02, 0.02, 0.05), (x, y, 1.15), MAT["glass"], R)
    # the rig: ring gate on a dais, console with THE button
    cx, cy = 5.0, 5.6
    prim("cyl", (1.7, 1.7, 0.09), (cx, cy, 0.09), mat((0.25, 0.27, 0.32), 0.4), R); prim("cyl", (1.45, 1.45, 0.05), (cx, cy, 0.2), mat((0.35, 0.37, 0.42), 0.3), R)
    ring = root("Ring", (cx, cy, 1.55)); ring.parent = R; H["ring"] = ring
    prim("torus", (1.25, 1.25, 1.25), (0, 0, 0), mat((0.3, 0.32, 0.38), 0.3, coat=0.5), ring, rot=(math.pi / 2, 0, 0), minor=0.1)
    H["ring_glow"] = prim("torus", (1.12, 1.12, 1.12), (0, 0, 0), glow((0.3, 0.95, 1.0), 0.3), ring, rot=(math.pi / 2, 0, 0), minor=0.035)
    H["spin"] = root("RingSpin", (0, 0, 0)); H["spin"].parent = ring
    for i in range(12):
        a = i * math.pi / 6; prim("cube", (0.09, 0.14, 0.14), (1.25 * math.cos(a), 0, 1.25 * math.sin(a)), mat((0.2, 0.22, 0.26), 0.3), H["spin"], rot=(0, -a, 0), bevel=0.02)
        prim("sphere", (0.035,) * 3, (1.25 * math.cos(a), -0.15, 1.25 * math.sin(a)), glow((0.3, 0.95, 1.0), 2), H["spin"])
    H["portal"] = prim("cyl", (1.1, 1.1, 0.01), (0, 0, 0), glow((0.5, 0.95, 1.0), 0.0), ring, rot=(math.pi / 2, 0, 0)); H["portal"].scale = (0.001,) * 3
    H["portal_light"] = point(ring, (0, -0.4, 0), 0, (0.4, 0.9, 1.0), 0.8)
    for sx in (-1, 1):
        box(R, (cx + sx * 1.5 - 0.18, cy - 0.18, 0.1), (cx + sx * 1.5 + 0.18, cy + 0.18, 2.0), mat((0.25, 0.27, 0.32), 0.4), 0.04)
        for k in range(5): prim("sphere", (0.03,) * 3, (cx + sx * 1.5, cy - 0.19, 0.6 + k * 0.28), glow(((0.3, 1, 0.5), (1, 0.8, 0.2), (0.3, 0.9, 1))[k % 3], 2), R)
        gk.fused("Cable", [gk.L((0, 0, 0.05), (-sx * 0.6, -0.9, 0.05), 0.04, 0.04), gk.L((-sx * 0.6, -0.9, 0.05), (-sx * 1.3, -1.6, 0.05), 0.04, 0.04)], lambda *a: (0.1, 0.1, 0.12), R, (cx + sx * 1.5, cy - 0.2, 0), h=0.02)
    box(R, (cx - 0.55, 3.55, 0), (cx + 0.55, 4.05, 0.85), mat((0.3, 0.32, 0.38), 0.35), 0.04)                 # console
    con = prim("cube", (0.6, 0.32, 0.03), (cx, 3.75, 0.93), mat((0.18, 0.19, 0.22), 0.3), R, rot=(0.35, 0, 0), bevel=0.01)
    H["console_screen"] = prim("cube", (0.3, 0.2, 0.005), (-0.22, 0.03, 0.035), glow((0.2, 0.9, 0.75), 1.0), con, bevel=0.005)
    prim("cyl", (0.13, 0.13, 0.025), (0.32, 0.0, 0.05), MAT["iron"], con)
    H["button"] = prim("cyl", (0.1, 0.1, 0.035), (0.32, 0.0, 0.085), glow((1.0, 0.25, 0.2), 2.5), con)
    text("LINK", (0.32, -0.2, 0.04), 0.07, con, MAT["white"], rot=(0, 0, 0))
    H["sheet"] = gk.fused("Sheet", [gk.B((0, 0, 1.55), (1.75, 0.75, 1.7)), gk.B((0, -0.3, 0.5), (2.0, 1.1, 0.6)), gk.B((1.3, 0, 0.9), (0.95, 0.95, 1.05)), gk.B((-1.3, 0, 0.9), (0.95, 0.95, 1.05))],
                          lambda x_, y_, z: (0.86 + 0.05 * math.sin(x_ * 9 + z * 5), 0.84 + 0.05 * math.sin(x_ * 9 + z * 5), 0.78), R, (cx, cy, 0), h=0.07, rough=0.95)
    wb = box(R, (3.9, 7.93, 1.1), (6.1, 7.97, 2.4), MAT["white"], 0.01); text("PROJECT GIMTOPIA", (5.0, 7.9, 2.2), 0.15, R, MAT["dark"]); text("full-immersion server link", (5.0, 7.9, 1.98), 0.09, R, MAT["dark"])
    text("DO NOT PRESS LINK", (5.0, 7.9, 1.6), 0.13, R, mat((0.85, 0.1, 0.1), 0.6))
    for i in range(12): H.setdefault("papers", []).append(prim("cube", (0.1, 0.14, 0.002), (2.0 + (i % 4) * 0.35, 7.5 - (i // 4) * 0.12, 0.96 + i * 0.004), MAT["white"], R, rot=(0, 0, i * 0.4), bevel=0))
    box(R, (7.6, 0.3, 0), (9.6, 1.3, 0.75), MAT["wood"], 0.02)                                                    # a desk to cling to
    H["lights"] = [area(R, (x, y, 3.1), 2.5, 300, (1.0, 0.97, 0.92)) for x in (2.8, 7.2) for y in (2.2, 5.8)]
    H["moon"] = area(R, (11.5, 3.8, 2.6), 2.0, 0, (0.6, 0.7, 1.0), rot=(0, math.radians(-70), 0), name="Moon")
    H["glitch"] = [prim("cube", (0.05 + 0.05 * (i % 3),) * 3, (cx + 0.9 * math.cos(i * 1.3), cy - 0.2 - 0.1 * (i % 4), 1.55 + 0.9 * math.sin(i * 1.3)), glow((0.6, 0.2, 0.9), 5), R, bevel=0) for i in range(14)]
    for g in H["glitch"]: g.scale = (0.001,) * 3
    return R, H

# ------------------------------------------------------------------ in-game trivia arena (the "work side")
def arena(O):
    R = root("ARENA", O); H = {}
    rock = noise_mat((0.5, 0.42, 0.36), (0.38, 0.32, 0.3), 5, 0.9, 0.6); turf = noise_mat((0.35, 0.75, 0.45), (0.45, 0.85, 0.5), 3, 0.8, 0.2)
    gk.fused("Island", [gk.B((0, 0, -1.2), (9.5, 7.5, 1.3)), gk.B((0, 0, -3.0), (6, 5, 2.5)), gk.B((1, -1, -5.5), (3, 2.5, 2.5))], lambda x_, y_, z: (0.42 + 0.05 * math.sin(z * 4), 0.35, 0.32), R, h=0.3, rough=0.9)
    prim("cyl", (9.0, 7.0, 0.1), (0, 0, 0.0), turf, R); prim("cyl", (5.0, 3.6, 0.03), (0, -0.5, 0.11), checker_mat((0.95, 0.95, 1.0), (0.75, 0.8, 0.95), 1.0, 0.3), R)
    for i, (x, y, s) in enumerate(((-16, 9, 3.5), (15, 11, 3), (-12, -13, 2.5), (17, -8, 3.2), (0, 18, 4))):
        gk.fused("Islet", [gk.B((0, 0, 0), (s, s * 0.9, s * 0.5)), gk.B((0, 0, -s * 0.6), (s * 0.6, s * 0.5, s * 0.8))], lambda x_, y_, z: (0.4, 0.75, 0.45) if z > 0.2 else (0.42, 0.35, 0.32), R, (x, y, -1 - i), h=0.25, rough=0.9)
    H["panel"] = box(R, (-3.2, 5.6, 2.2), (3.2, 5.7, 4.6), glow((0.25, 0.3, 0.8), 1.0), 0.05); box(R, (-3.4, 5.72, 2.0), (3.4, 5.8, 4.8), mat((0.95, 0.8, 0.3), 0.3), 0.05)
    H["q_text"] = text("", (0, 5.55, 3.75), 0.42, R, glow((1, 1, 1), 2)); H["q_sub"] = text("", (0, 5.55, 2.9), 0.3, R, glow((1.0, 0.9, 0.4), 2))
    for sx in (-1, 1): prim("cyl", (0.12, 0.12, 1.1), (sx * 3.0, 5.7, 1.1), MAT["iron"], R)
    H["pads"] = []
    for i, c in enumerate(((0.9, 0.25, 0.25), (0.25, 0.5, 0.95), (0.98, 0.78, 0.2), (0.3, 0.75, 0.4))):
        x = -3.6 + i * 2.4; prim("cyl", (0.95, 0.95, 0.06), (x, 2.6, 0.16), mat(c, 0.4), R); H["pads"].append(prim("cyl", (0.8, 0.8, 0.02), (x, 2.6, 0.23), glow(c, 0.6), R))
        text("ABCD"[i], (x, 2.6, 0.27), 0.7, R, MAT["white"], rot=(0, 0, 0))
    shop = root("Shop", (6.6, -2.5, 0.1)); shop.parent = R; shop.rotation_euler = (0, 0, -0.6)                # upgrade shop booth
    prim("cube", (1.3, 0.5, 0.5), (0, 0, 0.5), mat((0.5, 0.3, 0.65), 0.5), shop, bevel=0.06); prim("cube", (1.4, 0.6, 0.04), (0, 0, 1.02), MAT["wood"], shop, bevel=0.02)
    for sx in (-1, 1): prim("cyl", (0.05, 0.05, 1.2), (sx * 1.25, 0.4, 1.2), MAT["wood"], shop)
    for k in range(7): prim("cube", (0.2, 0.6, 0.03), (-1.2 + k * 0.4, 0.1, 2.35), mat((0.6, 0.35, 0.8) if k % 2 else (0.97, 0.97, 0.95), 0.6), shop, rot=(0.35, 0, 0), bevel=0.01)
    text("UPGRADE SHOP", (0, -0.55, 0.55), 0.2, shop, MAT["gold"])
    for k, c in enumerate(((0.3, 0.8, 1.0), (0.4, 0.6, 1.0), (1.0, 0.5, 0.2), (1.0, 0.3, 0.4))): prim("ico", (0.14,) * 3, (-0.9 + k * 0.6, 0, 1.25), glow(c, 1.5), shop)
    H["bolts"] = []
    for i in range(10):                                                                                      # energy bolts to collect
        a = i * 0.63; b_ = root("Bolt", (6.5 * math.cos(a), 5.0 * math.sin(a) - 0.5, 0.9)); b_.parent = R
        gm = glow((1.0, 0.85, 0.2), 4); prim("cube", (0.08, 0.03, 0.16), (0.03, 0, 0.1), gm, b_, rot=(0, 0.5, 0), bevel=0.01); prim("cube", (0.08, 0.03, 0.16), (-0.03, 0, -0.1), gm, b_, rot=(0, 0.5, 0), bevel=0.01)
        H["bolts"].append(b_)
    H["board"] = box(R, (-8.3, 1.0, 1.2), (-8.2, 4.4, 4.0), glow((0.15, 0.16, 0.3), 0.6), 0.04)
    H["board_text"] = [text("", (-8.15, 2.7, 3.6 - i * 0.5), 0.3, R, glow((1, 1, 1), 2), rot=(math.pi / 2, 0, -math.pi / 2 + math.pi)) for i in range(5)]
    for t_ in H["board_text"]: t_.rotation_euler = (math.pi / 2, 0, -math.pi / 2)
    H["exit"] = box(R, (7.6, 4.0, 0.1), (8.0, 5.6, 2.4), mat((0.3, 0.3, 0.36), 0.4), 0.05); text("CLOCK OUT", (7.55, 4.8, 2.6), 0.22, R, glow((0.4, 1.0, 0.6), 3), rot=(math.pi / 2, 0, -math.pi / 2))
    H["exit_glow"] = box(R, (7.55, 4.25, 0.1), (7.6, 5.35, 2.1), glow((0.4, 1.0, 0.6), 0.2), 0.02)
    H["lights"] = [area(R, (0, 0, 9), 14, 5000, (1.0, 0.95, 1.0))]
    return R, H

# ------------------------------------------------------------------ data tunnel (fall along -z from 400 to 0)
def tunnel(O):
    R = root("TUNNEL", O); H = {}; random.seed(21)
    cols = [(0.3, 0.95, 1.0), (0.6, 0.4, 1.0), (1.0, 0.4, 0.8), (0.4, 1.0, 0.6), (1.0, 0.9, 0.4)]
    for i in range(150):
        a = random.uniform(0, 6.283); r = random.uniform(5.5, 9); z = random.uniform(-10, 410); L = random.uniform(4, 16)
        prim("cube", (0.16, 0.16, L / 2), (r * math.cos(a), r * math.sin(a), z), glow(cols[i % 5], 4), R, bevel=0)
    for i in range(28):
        z = i * 15; prim("torus", (10, 10, 10), (0, 0, z), glow(cols[i % 5], 2.5), R, minor=0.03)
    H["props"] = []
    for i in range(40):
        a = random.uniform(0, 6.283); r = random.uniform(2.2, 5); z = random.uniform(10, 390); k = i % 4
        if k == 0: o = prim("cube", (0.3, 0.3, 0.3), (r * math.cos(a), r * math.sin(a), z), MAT["wood"], R, bevel=0.03)
        elif k == 1: o = prim("cyl", (0.22, 0.22, 0.03), (r * math.cos(a), r * math.sin(a), z), MAT["gold"], R)
        elif k == 2: o = prim("cube", (0.5, 0.02, 0.3), (r * math.cos(a), r * math.sin(a), z), glow(cols[i % 5], 1.5), R, bevel=0.01)
        else: o = prim("ico", (0.18,) * 3, (r * math.cos(a), r * math.sin(a), z), glow((1.0, 0.85, 0.2), 3), R)
        o.rotation_euler = (random.random() * 3, random.random() * 3, random.random() * 3); H["props"].append(o)
    H["lights"] = [point(R, (0, 0, z), 30000, cols[i % 5], 2.0) for i, z in enumerate(range(20, 400, 45))]
    return R, H

# ------------------------------------------------------------------ backstage: the prop warehouse behind the game
def backstage(O):
    R = root("BACKSTAGE", O); H = {}; random.seed(31)
    box(R, (-40, -30, -0.2), (40, 40, 0), noise_mat((0.35, 0.36, 0.42), (0.28, 0.29, 0.35), 8, 0.5, 0.2), 0)
    for i in range(-8, 9): box(R, (i * 5 - 0.05, -30, 0.0), (i * 5 + 0.05, 40, 0.01), mat((0.95, 0.8, 0.2), 0.5), 0)
    cc = [MAT["wood"], noise_mat((0.5, 0.6, 0.7), (0.4, 0.5, 0.62), 14, 0.7, 0.3), noise_mat((0.75, 0.5, 0.5), (0.65, 0.4, 0.42), 14, 0.7, 0.3)]
    def crate(x, y, z, s, m):
        c = prim("cube", (s / 2, s / 2, s / 2), (x, y, z + s / 2), m, R, bevel=0.03, rot=(0, 0, random.uniform(-0.08, 0.08)))
        for sx in (-1, 1):
            for sy in (-1, 1): prim("cube", (0.05, 0.05, s / 2 + 0.01), (sx * (s / 2 - 0.04), sy * (s / 2 - 0.04), 0), MAT["iron"], c, bevel=0.01)
        return c
    H["pile"] = [crate(x, y, z, 1.2, cc[0]) for x, y, z in ((0, 0, 0), (1.25, 0.1, 0), (-1.25, -0.1, 0), (0.6, 1.2, 0), (-0.6, 1.25, 0), (0.6, 0.1, 1.2), (-0.65, 0, 1.2), (0, 1.2, 1.2))]
    for i in range(46):                                                                                      # towering stacks
        x = random.choice([-1, 1]) * random.uniform(5, 34); y = random.uniform(-8, 36); s = random.choice([1.6, 2.0, 2.4]); n = random.randint(2, 7)
        if abs(x) < 9 and 2 < y < 14: continue
        for k in range(n): crate(x + random.uniform(-0.1, 0.1), y + random.uniform(-0.1, 0.1), k * s, s, cc[(i + k) % 3])
    for sx in (-1, 1):                                                                                        # shelving with props
        for lv in range(4):
            box(R, (sx * 14 - 0.6, 16, 1.5 + lv * 2.2), (sx * 14 + 0.6, 34, 1.6 + lv * 2.2), MAT["iron"], 0.02)
            for k in range(9):
                y = 17 + k * 1.9; c = (random.random(), random.random(), random.random())
                if k % 3 == 0: prim("sphere", (0.4,) * 3, (sx * 14, y, 2.0 + lv * 2.2), mat(c, 0.4, coat=0.5), R)
                elif k % 3 == 1: prim("cone", (0.4, 0.4, 0.5), (sx * 14, y, 2.1 + lv * 2.2), mat(c, 0.5), R)
                else: prim("cube", (0.4, 0.4, 0.35), (sx * 14, y, 1.95 + lv * 2.2), mat(c, 0.5), R, bevel=0.05)
        for y in (16, 25, 34): box(R, (sx * 14 - 0.65, y - 0.1, 0), (sx * 14 - 0.5, y + 0.1, 9), MAT["iron"], 0.02); box(R, (sx * 14 + 0.5, y - 0.1, 0), (sx * 14 + 0.65, y + 0.1, 9), MAT["iron"], 0.02)
    gk.fused("HalfMap", [gk.B((0, 0, 0), (5, 4, 1.2)), gk.B((1, 0, -1.5), (3, 2.5, 1.6))], lambda x_, y_, z: (0.4, 0.75, 0.45) if z > 0.6 else (0.42, 0.35, 0.32), R, (0, 26, 5.0), h=0.25, rough=0.9)   # a half-built island on a hoist
    for sx in (-3, 3): prim("cyl", (0.04, 0.04, 4.5), (sx, 26, 10.5), MAT["iron"], R)
    t_ = gk.blob_tree(1.5, 26, 1.2, 3); t_.parent = R; t_.location = (1.5, 26, 6.1)
    text("PROPS  A - F", (0, 15.5, 7.5), 0.9, R, glow((1.0, 0.85, 0.3), 2.5)); text("MAPS: LOADING DOCK", (-9, 15.5, 5.6), 0.5, R, glow((0.4, 0.9, 1.0), 2))
    box(R, (-40, 40, 0), (40, 40.5, 22), mat((0.2, 0.21, 0.27), 0.8), 0)
    H["lights"] = [area(R, (x, y, 14), 6, 9000, (1.0, 0.92, 0.8)) for x in (-12, 12) for y in (0, 22)] + [area(R, (0, 4, 12), 5, 6000, (0.8, 0.9, 1.0))]
    for x in (-12, 12):
        for y in (0, 22): prim("cone", (0.9, 0.9, 0.4), (x, y, 14.6), MAT["iron"], R); prim("sphere", (0.35,) * 3, (x, y, 14.35), glow((1.0, 0.95, 0.8), 5), R)
    H["whistle"] = prim("cone", (0.4, 0.4, 0.5), (8, 15.2, 8.2), mat((0.8, 0.2, 0.2), 0.4), R, rot=(math.pi / 2, 0, 0))
    return R, H

import gk_dress as _gd                                    # second-pass set dressing
for _n in list(_gd.DRESS):
    if _n in globals(): globals()[_n] = _gd.wrap(_n, globals()[_n])

for _n in list(_e1.UP):                                    # third pass: episode 1 rebuild (sets_ep1.py)
    if _n in globals(): globals()[_n] = _e1.wrap(_n, globals()[_n])

# ------------------------------------------------------------------ cinema frame + one collection per set
CINEMA = (2048, 858)                                             # DCI 2K scope, 2.39:1
def cinema(S):
    S.render.resolution_x, S.render.resolution_y = CINEMA; S.render.resolution_percentage = 100; S.render.fps = 24; S.render.fps_base = 1.0
    S.render.pixel_aspect_x = S.render.pixel_aspect_y = 1.0
    for c in bpy.data.cameras: c.sensor_fit = "HORIZONTAL"; c.sensor_width = 36.0
SETCOL = {}; SETROOT = {}
def collect(key, R):
    """Move a set (root empty + every descendant) into its own collection SET_<key>."""
    c = SETCOL.get(key)
    if c is None: c = bpy.data.collections.new("SET_" + key); bpy.context.scene.collection.children.link(c); SETCOL[key] = c; SETROOT[key] = R
    for o in [R] + list(R.children_recursive):
        if c in o.users_collection and len(o.users_collection) == 1: continue
        for uc in list(o.users_collection): uc.objects.unlink(o)
        c.objects.link(o)
    return c
SHOWN = []                                                       # (first frame of shot, set key)
def show_set(key, f):
    """From frame f on, only the set `key` is in the picture. Call at the first frame of every shot."""
    SHOWN.append((max(1, f), key))
def finish_sets():
    """Call once, after the last shot. Collection visibility cannot be keyframed in Blender, so: every set collection is
    excluded from the view layer and shown through one collection-instance empty (SETINST_<key>) whose hide_render /
    hide_viewport are keyed per shot. A set can never be seen from another set's shots, and hidden sets cost nothing."""
    S = bpy.context.scene
    for k, R in SETROOT.items(): collect(k, R)                   # sweep in anything parented to a set after it was built
    for k, c in SETCOL.items():
        e = bpy.data.objects.new("SETINST_" + k, None); S.collection.objects.link(e); e.instance_type = "COLLECTION"; e.instance_collection = c; e.empty_display_size = 0.01
        for f, key in (SHOWN or [(1, None)]):
            v = key != k; e.hide_render = v; e.hide_viewport = v; e.keyframe_insert("hide_render", frame=f); e.keyframe_insert("hide_viewport", frame=f)
        v = (SHOWN[0][1] != k) if SHOWN else True; e.hide_render = v; e.hide_viewport = v
        lc = bpy.context.view_layer.layer_collection.children.get(c.name)
        if lc: lc.exclude = True

# ------------------------------------------------------------------ title stage (its own clean set; nothing else in frame)
def title_stage(O, title="GIMKIT: THE MOVIE", sub="A Nightshade Entertainment film"):
    R = root("TITLE", O); H = {}; rnd = random.Random(5)
    planks = [noise_mat((0.2 + 0.03 * i, 0.13 + 0.02 * i, 0.08 + 0.01 * i), (0.12, 0.08, 0.05), 9, 0.62, 0.25) for i in range(3)]
    for i in range(-24, 24):                                     # boards run toward the lens; broken joints
        y = -22.0
        while y < 9.0:
            L = rnd.uniform(4.0, 7.5); box(R, (i * 0.6, y, -0.08), (i * 0.6 + 0.585, min(9.0, y + L) - 0.012, rnd.uniform(-0.004, 0.0)), planks[rnd.randrange(3)], 0.008); y += L
    box(R, (-16, -22.5, -0.3), (16, 9.2, -0.09), mat((0.02, 0.02, 0.02), 1.0), 0)
    vel = [noise_mat((0.42, 0.05, 0.07), (0.25, 0.02, 0.05), 40, 0.92, 0.2), noise_mat((0.36, 0.04, 0.06), (0.2, 0.02, 0.04), 40, 0.95, 0.2)]
    for i in range(96):                                          # velvet curtain: deep irregular folds
        x = -16.0 + i * 0.335; r = 0.2 + 0.07 * math.sin(i * 1.9) + rnd.uniform(-0.02, 0.03)
        prim("cyl", (r, r * 1.25, 5.6), (x, 8.2 + 0.12 * math.sin(i * 0.7), 5.5), vel[i % 2], R, smooth=True)
    for i in range(14):                                          # swagged valance + gold fringe
        x = -15.0 + i * 2.31; prim("sphere", (1.22, 0.42, 1.05), (x, 7.75, 10.6), vel[0], R, smooth=True); prim("cyl", (1.1, 0.3, 0.05), (x, 7.72, 9.62), MAT["gold_s"], R)
    box(R, (-16.5, 7.3, 10.5), (16.5, 8.9, 11.6), vel[1], 0.08)
    brass = MAT["gold_s"]; ivory = noise_mat((0.95, 0.9, 0.78), (0.86, 0.8, 0.66), 30, 0.55, 0.05); dk = noise_mat((0.1, 0.09, 0.12), (0.06, 0.06, 0.08), 25, 0.6, 0.1)
    for k, (w, d, h) in enumerate(((9.6, 2.3, 0.32), (9.2, 1.9, 0.64), (8.8, 1.5, 0.96))):   # three-step plinth
        box(R, (-w, 3.0 - d, 0), (w, 3.0 + d, h), dk, 0.03); box(R, (-w - 0.02, 3.0 - d - 0.02, h - 0.05), (w + 0.02, 3.0 + d + 0.02, h - 0.02), brass, 0.008)
    T = text(title, (0, 3.0, 1.98), 1.5, R, ivory, extrude=0.2); T.data.bevel_depth = 0.02; T.data.bevel_resolution = 2; T.data.space_character = 1.2; H["title"] = T
    Tb = text(title, (0.0, 3.26, 1.98), 1.5, R, brass, extrude=0.03); Tb.data.offset = 0.03; Tb.data.space_character = 1.2   # brass backing rim
    for x in (-8.3, -4.2, 0.0, 4.2, 8.3): box(R, (x - 0.05, 3.3, 0.96), (x + 0.05, 3.42, 2.2), MAT["iron"], 0.01)       # letter stands
    H["sub"] = text(sub, (0, 0.92, 0.6), 0.58, R, ivory, extrude=0.05); H["sub"].data.bevel_depth = 0.006; H["sub"].data.space_character = 1.12   # stands on the first step
    H["bulbs"] = []; bm_ = glow((1.0, 0.78, 0.45), 6.0)
    for i in range(49):                                          # marquee bulbs along the top step: practical light
        x = -8.64 + i * 0.36; prim("cyl", (0.035, 0.035, 0.03), (x, 1.56, 0.99), brass, R); H["bulbs"].append(prim("sphere", (0.05, 0.05, 0.06), (x, 1.56, 1.06), bm_, R, smooth=True))
    H["bulb_mat"] = bm_
    for i in range(11):                                          # brass shell footlights across the front of the stage (foreground layer)
        x = -9.0 + i * 1.8
        box(R, (x - 0.3, -3.2, 0), (x + 0.3, -2.8, 0.05), brass, 0.015)
        prim("sphere", (0.3, 0.2, 0.3), (x, -3.08, 0.05), brass, R, smooth=True); prim("sphere", (0.24, 0.1, 0.24), (x, -2.98, 0.06), dk, R, smooth=True)
        prim("sphere", (0.09, 0.07, 0.09), (x, -2.88, 0.13), glow((1.0, 0.85, 0.6), 4.0), R, smooth=True)
    tape = [mat(c, 0.7) for c in ((0.9, 0.85, 0.2), (0.85, 0.3, 0.25), (0.3, 0.6, 0.85), (0.9, 0.9, 0.88))]
    for k, (x, y) in enumerate(((-6.5, -0.9), (-2.2, -1.6), (0, -0.6), (3.4, -1.3), (7.2, -0.8), (-4.4, -5.6), (1.6, -6.4), (5.8, -5.0), (-8.0, -8.5), (0.3, -10.0), (8.3, -9.0))):   # spike marks: wear on the boards
        for r_ in (0.6 + k, -0.9 + k): prim("cube", (0.16, 0.022, 0.002), (x, y, 0.002), tape[k % 4], R, rot=(0, 0, r_), bevel=0)
    blk = noise_mat((0.05, 0.05, 0.06), (0.03, 0.03, 0.035), 30, 0.95, 0.2)
    for sx in (-1, 1):                                           # black wing drapes close the sides of the frame
        for i in range(44): r = 0.2 + 0.06 * math.sin(i * 2.3); prim("cyl", (r, r, 5.6), (sx * (15.6 + 0.15 * math.sin(i)), 8.0 - i * 0.34, 5.5), blk, R, smooth=True)
    for sx in (-1, 1):                                           # spot stands either side (frame edges)
        for k in range(3): prim("cyl", (0.025, 0.025, 0.75), (sx * 11.6 + 0.45 * math.cos(k * 2.09), 0.6 + 0.45 * math.sin(k * 2.09), 0.6), MAT["iron"], R, rot=(0.55 * math.sin(k * 2.09), -0.55 * math.cos(k * 2.09), 0))
        prim("cyl", (0.03, 0.03, 1.3), (sx * 11.6, 0.6, 2.2), MAT["iron"], R)
        prim("cyl", (0.3, 0.3, 0.42), (sx * 11.5, 0.75, 3.65), dk, R, rot=(-1.0, 0, -sx * 0.9), smooth=True); prim("torus", (0.31, 0.31, 0.31), (sx * 11.5, 0.75, 3.65), brass, R, rot=(-1.0 + math.pi / 2, 0, -sx * 0.9), minor=0.06)
    L = []
    def spot(loc, tgt, e, col, size, blend=0.5, name="Spot"):
        d = bpy.data.lights.new(name, "SPOT"); d.energy = e; d.color = col; d.spot_size = size; d.spot_blend = blend; d.shadow_soft_size = 0.25
        o = bpy.data.objects.new(name, d); bpy.context.scene.collection.objects.link(o); o.parent = R; o.location = loc
        o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); o["e"] = e; L.append(o); return o
    spot((-11.2, 0.4, 4.0), (-3.5, 3.0, 2.0), 9000, (1.0, 0.86, 0.66), 0.95, name="KeyL"); spot((11.2, 0.4, 4.0), (3.5, 3.0, 2.0), 6500, (1.0, 0.9, 0.75), 0.95, name="KeyR")
    for i, x in enumerate((-12, -6, 0, 6, 12)): spot((x * 0.8, 5.0, 10.2), (x, 8.2, 4.0), 2600, (1.0, 0.45, 0.35), 0.75, 0.8, name="Curtain%d" % i)   # pools on the velvet
    spot((0, -1.0, 12.0), (0, 2.0, 0), 5000, (0.55, 0.65, 1.0), 1.25, 0.9, name="TopCool")
    H["lights"] = L
    for i in range(11): H.setdefault("foot", []).append(point(R, (-9.0 + i * 1.8, -2.55, 0.3), 45, (1.0, 0.8, 0.5), 0.08, "Foot"))
    return R, H
