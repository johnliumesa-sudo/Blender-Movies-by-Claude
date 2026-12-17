"""Episode 1 set rebuild pass (critic loop, allnighter run): layered detail, practical lights, wear and signage added on top of
the base builders in gk_sets.py. Each up_<set>(R, H) runs after the base builder and its gk_dress pass; new handles go in H."""
import bpy, math, random
from mathutils import Vector
from gk_cast import prim, mat, lin
def _g():
    import gk_sets as gs; return gs

def brick_mat(c1=(0.66, 0.3, 0.24), c2=(0.52, 0.22, 0.18), mortar=(0.78, 0.74, 0.68), scale=3.2):
    """Real brick courses (world-space, works on walls facing x or y), mortar recessed, per-brick colour drift."""
    m = bpy.data.materials.new("brick"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    g = nt.nodes.new("ShaderNodeNewGeometry"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(g.outputs["Position"], sp.inputs[0])
    ad = nt.nodes.new("ShaderNodeMath"); ad.operation = "ADD"; nt.links.new(sp.outputs["X"], ad.inputs[0]); nt.links.new(sp.outputs["Y"], ad.inputs[1])
    cb = nt.nodes.new("ShaderNodeCombineXYZ"); nt.links.new(ad.outputs[0], cb.inputs["X"]); nt.links.new(sp.outputs["Z"], cb.inputs["Y"])
    t = nt.nodes.new("ShaderNodeTexBrick"); nt.links.new(cb.outputs[0], t.inputs["Vector"])
    t.inputs["Color1"].default_value = (*lin(c1), 1); t.inputs["Color2"].default_value = (*lin(c2), 1); t.inputs["Mortar"].default_value = (*lin(mortar), 1)
    t.inputs["Scale"].default_value = scale; t.inputs["Mortar Size"].default_value = 0.018; t.inputs["Brick Width"].default_value = 0.72; t.inputs["Row Height"].default_value = 0.24; t.inputs["Bias"].default_value = -0.2
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 0.9; n.inputs["Detail"].default_value = 5; nt.links.new(g.outputs["Position"], n.inputs["Vector"])
    mx = nt.nodes.new("ShaderNodeMixRGB"); mx.blend_type = "MULTIPLY"; mx.inputs["Fac"].default_value = 0.55; nt.links.new(t.outputs["Color"], mx.inputs["Color1"])
    r = nt.nodes.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].color = (0.55, 0.52, 0.5, 1); r.color_ramp.elements[1].color = (1, 1, 1, 1); r.color_ramp.elements[0].position = 0.3; r.color_ramp.elements[1].position = 0.7
    nt.links.new(n.outputs["Fac"], r.inputs["Fac"]); nt.links.new(r.outputs["Color"], mx.inputs["Color2"]); nt.links.new(mx.outputs["Color"], b.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.6; bp.inputs["Distance"].default_value = 0.02; bp.invert = True
    nt.links.new(t.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"]); b.inputs["Roughness"].default_value = 0.88
    return m
def lawn_mat():
    """Mown lawn: broad light/dark mowing bands, patchy wear, fine blade noise in the bump."""
    m = bpy.data.materials.new("lawn"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    g = nt.nodes.new("ShaderNodeNewGeometry")
    w = nt.nodes.new("ShaderNodeTexWave"); w.inputs["Scale"].default_value = 0.42; w.inputs["Distortion"].default_value = 0.6; w.inputs["Detail"].default_value = 1.0; nt.links.new(g.outputs["Position"], w.inputs["Vector"])
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 0.22; n.inputs["Detail"].default_value = 7; nt.links.new(g.outputs["Position"], n.inputs["Vector"])
    f = nt.nodes.new("ShaderNodeTexNoise"); f.inputs["Scale"].default_value = 55; f.inputs["Detail"].default_value = 3; nt.links.new(g.outputs["Position"], f.inputs["Vector"])
    r = nt.nodes.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].color = (*lin((0.2, 0.42, 0.17)), 1); r.color_ramp.elements[1].color = (*lin((0.38, 0.6, 0.24)), 1); r.color_ramp.elements[0].position = 0.3; r.color_ramp.elements[1].position = 0.72
    e = r.color_ramp.elements.new(0.5); e.color = (*lin((0.29, 0.52, 0.2)), 1)
    mx = nt.nodes.new("ShaderNodeMixRGB"); mx.inputs["Fac"].default_value = 0.3; nt.links.new(n.outputs["Fac"], mx.inputs["Color1"]); nt.links.new(w.outputs["Fac"], mx.inputs["Color2"])
    nt.links.new(mx.outputs["Color"], r.inputs["Fac"]); nt.links.new(r.outputs["Color"], b.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.5; bp.inputs["Distance"].default_value = 0.03; nt.links.new(f.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Roughness"].default_value = 0.95; return m
def pane_mat(lit=False):
    """Window seen from outside: dark room behind reflective glass; the lit variant carries a warm emission keyed by shots."""
    m = mat((0.1, 0.14, 0.2) if not lit else (0.2, 0.17, 0.12), 0.18, coat=0.6); b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Emission Color"].default_value = (1.0, 0.72, 0.38, 1); b.inputs["Emission Strength"].default_value = 0.0; return m
def lantern(R, x, y, z, e=0.0, s=1.0, name="Lantern"):
    """Small four-sided lantern with a real point light inside. Returns (glow object, light object)."""
    gs = _g(); ir = gs.MAT["iron"]
    prim("cube", (0.1 * s, 0.1 * s, 0.015 * s), (x, y, z - 0.15 * s), ir, R, bevel=0.005); prim("cone", (0.14 * s, 0.14 * s, 0.07 * s), (x, y, z + 0.2 * s), ir, R, segs=4, rot=(0, 0, math.pi / 4))
    for a in range(4): prim("cube", (0.008 * s, 0.008 * s, 0.14 * s), (x + 0.09 * s * math.cos(a * 1.571 + 0.785), y + 0.09 * s * math.sin(a * 1.571 + 0.785), z), ir, R, bevel=0)
    gl = prim("cube", (0.075 * s, 0.075 * s, 0.13 * s), (x, y, z), gs.glow((1.0, 0.82, 0.5), 0.3), R, bevel=0.01); gl.data.materials[0] = gl.data.materials[0].copy()
    return gl, gs.point(R, (x, y, z), e, (1.0, 0.8, 0.5), 0.12, name)

# ------------------------------------------------------------------ school exterior
def up_school_ext(R, H):
    gs = _g(); box = gs.box; M = gs.MAT; rnd = random.Random(21); st = M["stone"]
    dark, lit = pane_mat(), pane_mat(True); H["win_lit"] = lit; blind = mat((0.9, 0.87, 0.78), 0.8); k = 0
    for fl in (0, 1):                                            # every window: sill, lintel, dark room behind the glass, blinds at different heights
        for i in range(-7, 8):
            if abs(i) <= 1: continue
            x = i * 2.15; z0 = 1.2 + fl * 3.5; z1 = 2.9 + fl * 3.5; k += 1
            box(R, (x - 0.86, 1.74, z0 - 0.17), (x + 0.86, 2.0, z0 - 0.06), st, 0.02); box(R, (x - 0.84, 1.9, z1 + 0.06), (x + 0.84, 2.0, z1 + 0.24), st, 0.015)
            box(R, (x - 0.7, 1.935, z0), (x + 0.7, 1.95, z1), lit if (k * 7) % 5 < 2 else dark, 0.0)
            h = rnd.choice((0.25, 0.25, 0.5, 0.8, 1.1)); box(R, (x - 0.68, 1.925, z1 - h), (x + 0.68, 1.936, z1), blind, 0.0)
            for j in range(int(h / 0.09)): box(R, (x - 0.68, 1.92, z1 - 0.09 * j - 0.012), (x + 0.68, 1.926, z1 - 0.09 * j), M["white"], 0.0)
    for cx, y0, zt in ((-17, 2.0, 7.2), (17, 2.0, 7.2), (-4, 0.6, 8.6), (4, 0.6, 8.6)):                # stone quoins on every corner
        for j in range(int(zt / 0.5)):
            w = 0.34 if j % 2 else 0.22; box(R, (cx - w, y0 - 0.035, 0.5 + j * 0.5), (cx + w, y0 + 0.02, 0.5 + j * 0.5 + 0.42), st, 0.02)
    for sx in (-1, 1):                                           # gutters, downpipes with brackets, a rain stain under each outlet
        box(R, (sx * 4.3, 1.62, 7.06), (sx * 17.3, 1.8, 7.2), M["iron"], 0.02)
        for px in (16.3, 5.0):
            prim("cyl", (0.055, 0.055, 3.5), (sx * px, 1.88, 3.55), M["iron"], R)
            for z in (0.8, 2.6, 4.4, 6.2): box(R, (sx * px - 0.09, 1.86, z), (sx * px + 0.09, 2.0, z + 0.05), M["dark"], 0.005)
            prim("cube", (0.25, 0.004, 0.5), (sx * px, 1.995, 0.9), mat((0.3, 0.2, 0.17), 0.95), R, bevel=0)
    H["sconces"] = []; H["sconce_glow"] = []
    for sx in (-1, 1):                                           # lanterns either side of the doors: practical light for dusk and night
        box(R, (sx * 1.75 - 0.03, 0.42, 2.5), (sx * 1.75 + 0.03, 0.6, 2.56), M["iron"], 0.005); gl, L = lantern(R, sx * 1.75, 0.36, 2.42); H["sconce_glow"].append(gl); H["sconces"].append(L)
    H["lamp_lights"] = []
    for x in (-9, 9, -24, 24):                                   # street lamps: cast base, collar, hood; a real light under each globe
        prim("cyl", (0.16, 0.16, 0.25), (x, -11, 0.25), M["iron"], R); prim("cyl", (0.1, 0.1, 0.06), (x, -11, 0.56), M["iron"], R); prim("cyl", (0.1, 0.1, 0.03), (x, -11, 3.5), M["iron"], R)
        prim("cone", (0.3, 0.3, 0.12), (x, -11, 4.08), M["iron"], R); H["lamp_lights"].append(gs.point(R, (x, -11, 3.7), 0.0, (1.0, 0.85, 0.55), 0.22, "StreetLamp"))
    lawn = lawn_mat()
    for o in R.children:                                         # the one flat lawn plane gets the mown-grass material
        if o.type == "MESH" and o.dimensions.x > 100 and o.dimensions.y > 60: o.data.materials[0] = lawn
    soil = gs.noise_mat((0.3, 0.2, 0.14), (0.2, 0.13, 0.09), 30, 0.95, 0.4)
    for sx in (-1, 1):
        box(R, (min(sx * 4.4, sx * 17.2), 0.55, 0), (max(sx * 4.4, sx * 17.2), 1.9, 0.07), soil, 0.02)                    # planting bed under the hedges, stone edging
        box(R, (min(sx * 4.4, sx * 17.2), 0.45, 0), (max(sx * 4.4, sx * 17.2), 0.56, 0.13), st, 0.02)
        box(R, (sx * 2.2 - 0.08, -11.6, 0), (sx * 2.2 + 0.08, -0.9, 0.12), st, 0.02)                                       # kerb along the front path
    box(R, (-60, -14.02, 0), (60, -13.6, 0.15), gs.noise_mat((0.78, 0.77, 0.75), (0.64, 0.63, 0.62), 25, 0.85, 0.3), 0.02)  # road kerb
    jm = mat((0.36, 0.36, 0.38), 0.9)
    for i in range(-30, 31): box(R, (i * 2.0 - 0.012, -13.6, 0.078), (i * 2.0 + 0.012, -11.6, 0.083), jm, 0)             # pavement joints
    for i in range(8): box(R, (-2.4 + i * 0.62, -21.6, 0.021), (-2.4 + i * 0.62 + 0.36, -14.2, 0.026), mat((0.9, 0.9, 0.86), 0.8), 0)   # crosswalk to the front path
    for i in range(14):                                          # tar patches, drain covers and stains: the road has been used
        x = rnd.uniform(-50, 50); prim("cube", (rnd.uniform(0.4, 1.6), rnd.uniform(0.2, 0.7), 0.002), (x, rnd.uniform(-21, -15), 0.022), mat((0.15, 0.15, 0.17), 0.8), R, rot=(0, 0, rnd.uniform(-0.3, 0.3)), bevel=0)
    for x in (-20, 6, 31): box(R, (x - 0.3, -14.45, 0.02), (x + 0.3, -14.05, 0.035), M["iron"], 0.01)
    # bus stop sign, bike rack, bin, notice board: things with a purpose on the forecourt
    prim("cyl", (0.03, 0.03, 1.3), (-8.2, -13.3, 1.3), M["iron"], R); box(R, (-8.5, -13.33, 2.1), (-7.9, -13.29, 2.62), mat((0.2, 0.4, 0.75), 0.6), 0.02)
    gs.text("BUS", (-8.2, -13.34, 2.45), 0.16, R, M["white"]); gs.text("ZONE", (-8.2, -13.34, 2.25), 0.13, R, M["white"])
    for i in range(5):
        prim("torus", (0.38, 0.38, 0.38), (10.5 + i * 0.6, -9.2, 0.38), M["iron"], R, rot=(0, math.pi / 2, 0), minor=0.05)
    box(R, (10.2, -9.5, 0), (13.2, -8.9, 0.04), st, 0.01)
    bk = mat((0.8, 0.25, 0.2), 0.6)                               # one bike left in the rack
    for wx in (-0.5, 0.5): prim("torus", (0.3, 0.3, 0.3), (11.4, -9.2 + wx, 0.32), M["dark"], R, rot=(0, math.pi / 2, 0), minor=0.07)
    prim("cyl", (0.02, 0.02, 0.5), (11.4, -9.2, 0.62), bk, R, rot=(math.pi / 2, 0, 0)); prim("cyl", (0.02, 0.02, 0.22), (11.4, -9.5, 0.78), bk, R); prim("cube", (0.05, 0.11, 0.025), (11.4, -9.52, 1.0), M["dark"], R, bevel=0.01)
    prim("cyl", (0.015, 0.015, 0.2), (11.4, -8.75, 0.95), M["iron"], R, rot=(0, math.pi / 2, 0))
    prim("cyl", (0.26, 0.22, 0.42), (2.9, -10.9, 0.42), mat((0.2, 0.36, 0.28), 0.7), R); prim("cyl", (0.28, 0.28, 0.03), (2.9, -10.9, 0.86), M["iron"], R); prim("sphere", (0.2, 0.2, 0.1), (2.9, -10.9, 0.9), M["iron"], R, smooth=True)
    for px in (-5.6, -3.6): box(R, (px - 0.06, -10.2, 0), (px + 0.06, -10.08, 2.0), M["wood"], 0.02)                      # notice board by the path
    box(R, (-5.7, -10.24, 0.9), (-3.5, -10.1, 1.95), M["wood"], 0.03); box(R, (-5.6, -10.26, 0.98), (-3.6, -10.22, 1.87), mat((0.2, 0.3, 0.25), 0.9), 0.0); box(R, (-5.8, -10.35, 1.95), (-3.4, -10.0, 2.03), M["wood"], 0.02)
    gs.text("SCIENCE FAIR FRIDAY", (-4.6, -10.27, 1.72), 0.12, R, M["white"]); gs.text("Bus leaves 3:15 sharp", (-4.6, -10.27, 1.5), 0.085, R, M["white"])
    for j in range(5): prim("cube", (0.13, 0.003, 0.17), (-5.3 + j * 0.36, -10.265, 1.2), mat(((0.95, 0.9, 0.6), (0.9, 0.95, 0.95), (0.95, 0.75, 0.7))[j % 3], 0.85), R, rot=(0, rnd.uniform(-0.12, 0.12), 0), bevel=0)
    for i, x in enumerate((-12.5, -6, 6.5, 12)):                 # roof plant: vents and a hatch, read from the crane
        prim("cyl", (0.22, 0.22, 0.35), (x, 7.5, 7.95), M["iron"], R); prim("cone", (0.34, 0.34, 0.12), (x, 7.5, 8.4), M["iron"], R)
    hm = [mat(c, 0.9) for c in ((0.33, 0.5, 0.3), (0.28, 0.45, 0.3), (0.38, 0.52, 0.34))]
    for i in range(9):                                           # background: low hills and a far street of houses behind the school
        prim("sphere", (rnd.uniform(18, 30), rnd.uniform(10, 16), rnd.uniform(5, 9)), (-80 + i * 20 + rnd.uniform(-5, 5), rnd.uniform(52, 70), -1.5), hm[i % 3], R, smooth=True)
    hc = ((0.9, 0.82, 0.7), (0.75, 0.82, 0.88), (0.88, 0.75, 0.72), (0.8, 0.86, 0.74)); rc = ((0.45, 0.3, 0.28), (0.3, 0.33, 0.4), (0.4, 0.36, 0.3))
    for i in range(12):
        x = -55 + i * 10 + rnd.uniform(-2, 2); y = 34 + rnd.uniform(0, 6); w = rnd.uniform(2.6, 3.6); h = rnd.uniform(2.6, 3.4)
        if abs(x) < 6: continue
        box(R, (x - w, y - 2.5, 0), (x + w, y + 2.5, h), mat(hc[i % 4], 0.9), 0.05); prim("cone", (w * 1.5, 4.0, 1.1), (x, y, h + 1.1), mat(rc[i % 3], 0.85), R, segs=4, rot=(0, 0, math.pi / 4))
        for wx in (-0.5, 0.5): box(R, (x + wx * w - 0.4, y - 2.53, 1.1), (x + wx * w + 0.4, y - 2.5, 2.1), dark, 0.0)
        box(R, (x - 0.35, y - 2.54, 0), (x + 0.35, y - 2.5, 1.9), mat(rc[(i + 1) % 3], 0.7), 0.01); prim("cube", (0.25, 0.25, 0.5), (x + w * 0.5, y, h + 1.3), M["brick"], R, bevel=0.03)
    return R, H

# ------------------------------------------------------------------ hallway (x 0..32, y 0..3.6)
def up_hallway(R, H):
    gs = _g(); box = gs.box; M = gs.MAT; rnd = random.Random(33); W = 3.6; L = 32; doors_at = {0: [6.0, 16.0, 26.0], W: [10.0, 24.0]}
    plate = mat((0.9, 0.88, 0.8), 0.6); brass = M["gold"]; stick = [mat(c, 0.7) for c in ((0.95, 0.85, 0.3), (0.9, 0.45, 0.55), (0.4, 0.75, 0.9), (0.5, 0.85, 0.5), (0.95, 0.6, 0.25))]
    for y in (0, W):
        s = 1 if y == 0 else -1; fy = y + s * 0.226
        for d in doors_at[y]:                                    # close the gaps beside every door (sky showed through), add a rubber mat and an emergency light
            for a, b in ((d - 1.3, d - 0.88), (d + 0.88, d + 1.3)): box(R, (a, min(y, y + s * 0.1), 0), (b, max(y, y + s * 0.1), 2.06), M["wall"], 0)
            box(R, (d - 0.55, y + s * 0.25 - 0.3, 0), (d + 0.55, y + s * 0.25 + 0.3, 0.012), mat((0.13, 0.13, 0.15), 0.95), 0.005)
            box(R, (d - 0.2, min(y + s * 0.02, y + s * 0.1), 2.62), (d + 0.2, max(y + s * 0.02, y + s * 0.1), 2.78), plate, 0.02)
            for hx in (-0.11, 0.11): prim("sphere", (0.06, 0.06, 0.06), (d + hx, y + s * 0.13, 2.6), mat((0.95, 0.95, 0.9), 0.5, emit=0.6), R, smooth=True)
            Ld = bpy.data.lights.new("Emerg", "SPOT"); Ld.energy = 0.0; Ld.color = (1.0, 0.9, 0.75); Ld.spot_size = 1.25; Ld.spot_blend = 0.7; Ld.shadow_soft_size = 0.06
            o = bpy.data.objects.new("Emerg", Ld); bpy.context.scene.collection.objects.link(o); o.parent = R; o.location = (d, y + s * 0.2, 2.55); o.rotation_euler = (s * 0.55, 0, 0); H.setdefault("emerg", []).append(o)
        x = 0.3; i = 0
        while x < L - 0.4:                                       # every locker: number plate, recessed handle plate; some padlocks, stickers, a dent of wear
            if any(abs(x + 0.2 - d) < 1.0 for d in doors_at[y]): x += 0.42; continue
            box(R, (x + 0.14, fy - 0.004, 1.52), (x + 0.26, fy + 0.004, 1.58), plate, 0.0); box(R, (x + 0.29, fy - 0.004, 1.05), (x + 0.37, fy + 0.004, 1.25), M["metal"], 0.0)
            box(R, (x + 0.012, fy - 0.003, 0.14), (x + 0.02, fy + 0.003, 2.03), M["dark"], 0.0)
            if i % 3 == 1:
                prim("cube", (0.022, 0.012, 0.022), (x + 0.33, y + s * 0.26, 1.08), brass if i % 2 else M["dark"], R, bevel=0.005); prim("torus", (0.02, 0.02, 0.02), (x + 0.33, y + s * 0.26, 1.115), M["metal"], R, rot=(0, math.pi / 2, math.pi / 2), minor=0.2)
            if rnd.random() < 0.3:
                for j in range(rnd.randint(1, 3)): prim("cube", (rnd.uniform(0.03, 0.06), 0.003, rnd.uniform(0.03, 0.06)), (x + rnd.uniform(0.08, 0.32), fy + s * 0.004, rnd.uniform(0.5, 1.45)), stick[rnd.randrange(5)], R, rot=(0, rnd.uniform(-0.4, 0.4), 0), bevel=0)
            if rnd.random() < 0.12:                              # things left on top of the lockers
                k = rnd.randrange(3); tx = x + 0.2; ty = y + s * 0.11
                if k == 0: box(R, (tx - 0.16, ty - 0.08, 2.05), (tx + 0.16, ty + 0.08, 2.05 + rnd.uniform(0.1, 0.22)), mat((0.7, 0.55, 0.38), 0.9), 0.01)
                elif k == 1: prim("sphere", (0.11, 0.11, 0.11), (tx, ty, 2.16), mat((0.85, 0.45, 0.2), 0.8), R, smooth=True)
                else: prim("cyl", (0.03, 0.03, 0.3), (tx, ty, 2.09), mat((0.92, 0.9, 0.82), 0.8), R, rot=(0, math.pi / 2, 0.2))
            x += 0.42; i += 1
    # west end: double exit doors with push bars, lit EXIT sign, school banner above
    dm = mat((0.28, 0.42, 0.34), 0.55)
    for sy in (-1, 1):
        box(R, (0.0, 1.8 + sy * 0.02 if sy > 0 else 1.8 - 0.92, 0), (0.06, 1.8 + 0.92 if sy > 0 else 1.8 - 0.02, 2.15), dm, 0.012)
        box(R, (0.055, 1.8 + sy * 0.47 - 0.2, 1.25), (0.07, 1.8 + sy * 0.47 + 0.2, 1.85), M["glass"], 0.004); box(R, (0.06, 1.8 + sy * 0.47 - 0.36, 0.98), (0.12, 1.8 + sy * 0.47 + 0.36, 1.03), M["metal"], 0.012)
    for a, b in (((0, 0.8, 0), (0.09, 0.88, 2.24)), ((0, 2.72, 0), (0.09, 2.8, 2.24)), ((0, 0.8, 2.15), (0.09, 2.8, 2.24))): box(R, a, b, M["trim"], 0.01)
    box(R, (0.02, 1.5, 2.34), (0.1, 2.1, 2.56), mat((0.15, 0.15, 0.17), 0.6), 0.01); H["exit_sign"] = gs.text("EXIT", (0.105, 1.8, 2.45), 0.15, R, gs.glow((0.3, 1.0, 0.45), 2.5), rot=(math.pi / 2, 0, math.pi / 2))
    box(R, (0.01, 0.5, 2.66), (0.03, 3.1, 3.08), mat((0.25, 0.4, 0.62), 0.8), 0.005); gs.text("MAPLEWOOD OWLS", (0.035, 1.8, 2.87), 0.22, R, M["gold"], rot=(math.pi / 2, 0, math.pi / 2))
    Lm = bpy.data.lights.new("HallMoon", "SPOT"); Lm.energy = 0.0; Lm.color = (0.55, 0.68, 1.0); Lm.spot_size = 0.7; Lm.spot_blend = 0.5; Lm.shadow_soft_size = 0.08      # moon through the end window (night)
    o = bpy.data.objects.new("HallMoon", Lm); bpy.context.scene.collection.objects.link(o); o.parent = R; o.location = (31.7, 1.8, 2.3)
    o.rotation_euler = (Vector((21.0, 1.8, 0.0)) - Vector(o.location)).to_track_quat("-Z", "Y").to_euler(); H["moon_in"] = o
    H["exit_light"] = gs.point(R, (0.35, 1.8, 2.42), 6.0, (0.3, 1.0, 0.45), 0.1, "ExitGlow"); H["keypad_light"] = gs.point(R, (24.85, W - 0.2, 1.36), 0.6, (1.0, 0.2, 0.2), 0.03, "KeypadGlow")   # signs that light what is near them
    # wall clocks get faces, bucket gets a rim / handle / wringer, wet-floor sign, bins, bench, extinguisher
    for x in (8.0, 24.0):
        prim("torus", (0.3, 0.3, 0.3), (x, 0.04, 2.65), M["dark"], R, rot=(math.pi / 2, 0, 0), minor=0.07)
        for a in range(12): prim("cube", (0.008, 0.003, 0.025), (x + 0.25 * math.sin(a * 0.5236), 0.045, 2.65 + 0.25 * math.cos(a * 0.5236)), M["dark"], R, rot=(0, a * 0.5236, 0), bevel=0)
        prim("cube", (0.012, 0.004, 0.08), (x + 0.05, 0.05, 2.71), M["dark"], R, rot=(0, 0.7, 0), bevel=0); prim("cube", (0.008, 0.004, 0.11), (x - 0.06, 0.05, 2.74), M["dark"], R, rot=(0, -0.5, 0), bevel=0)
    bk = H["bucket"]; prim("torus", (0.205, 0.205, 0.205), (0, 0, 0.2), M["metal"], bk, minor=0.07); prim("torus", (0.2, 0.2, 0.2), (0, 0, 0.2), M["metal"], bk, rot=(math.pi / 2 - 0.5, 0, 0), minor=0.04)
    prim("cube", (0.09, 0.15, 0.05), (0.1, 0, 0.24), mat((0.25, 0.3, 0.4), 0.6), bk, bevel=0.015); prim("cyl", (0.185, 0.185, 0.008), (0, 0, 0.12), mat((0.4, 0.5, 0.55), 0.5), bk)
    for z in (-0.08, 0.06): prim("torus", (0.202, 0.202, 0.202), (0, 0, z), mat((0.8, 0.66, 0.1), 0.6), bk, minor=0.03)
    for sx in (-1, 1): prim("cube", (0.22, 0.012, 0.33), (17.75, 0.42 + sx * 0.1, 0.32), mat((0.98, 0.82, 0.1), 0.6), R, rot=(sx * 0.3, 0, 0), bevel=0.01)
    gs.text("WET", (17.75, 0.27, 0.42), 0.09, R, M["dark"], rot=(math.pi / 2 - 0.3, 0, 0)); gs.text("FLOOR", (17.75, 0.3, 0.3), 0.07, R, M["dark"], rot=(math.pi / 2 - 0.3, 0, 0))
    for k, (x, c) in enumerate(((30.35, (0.3, 0.32, 0.36)), (30.95, (0.2, 0.45, 0.7)))):
        prim("cyl", (0.2, 0.17, 0.36), (x, 0.5, 0.36), mat(c, 0.7), R); prim("torus", (0.2, 0.2, 0.2), (x, 0.5, 0.72), M["dark"], R, minor=0.1)
    box(R, (29.15, 0.2, 0.9), (29.85, 0.3, 1.25), M["metal"], 0.02); prim("cyl", (0.012, 0.012, 0.06), (29.5, 0.42, 1.0), M["metal"], R, rot=(0.6, 0, 0))                      # fountain splash-back + spout
    box(R, (16.72, 0.0, 0.95), (16.9, 0.1, 1.5), mat((0.75, 0.75, 0.72), 0.6), 0.01); prim("cyl", (0.06, 0.06, 0.2), (16.81, 0.16, 1.18), mat((0.8, 0.12, 0.1), 0.5), R); prim("cyl", (0.02, 0.02, 0.05), (16.81, 0.16, 1.42), M["dark"], R)
    box(R, (16.7, 0.0, 1.6), (16.92, 0.02, 1.8), mat((0.8, 0.12, 0.1), 0.7), 0.0)
    wd = M["wood"]
    box(R, (30.0, 3.0, 0.4), (31.6, 3.36, 0.45), wd, 0.015)                                                                                                            # bench under the end window, a forgotten backpack
    for bx in (30.1, 31.5): box(R, (bx - 0.03, 3.02, 0), (bx + 0.03, 3.34, 0.4), M["iron"], 0.01)
    prim("cube", (0.17, 0.11, 0.2), (30.5, 3.18, 0.66), mat((0.55, 0.3, 0.6), 0.85), R, bevel=0.07); prim("cube", (0.12, 0.03, 0.08), (30.5, 3.06, 0.6), mat((0.45, 0.22, 0.5), 0.85), R, bevel=0.03)
    sc = mat((0.5, 0.52, 0.55), 0.6)
    for i in range(46):                                          # scuffs and heel marks down the walked line
        prim("cube", (rnd.uniform(0.05, 0.22), 0.006, 0.0006), (rnd.uniform(0.5, 31.5), rnd.uniform(0.5, 3.1), 0.0012), sc, R, rot=(0, 0, rnd.uniform(-0.6, 0.6)), bevel=0)
    return R, H

# ------------------------------------------------------------------ classroom (x 0..10, y 0..8), board on y=8, windows on x=10
def up_classroom(R, H):
    gs = _g(); box = gs.box; M = gs.MAT; rnd = random.Random(44); PAL = [(0.85, 0.35, 0.3), (0.3, 0.5, 0.75), (0.95, 0.75, 0.3), (0.35, 0.65, 0.45), (0.6, 0.4, 0.7), (0.9, 0.55, 0.25), (0.25, 0.6, 0.65)]
    wd = M["wood"]
    # back wall: cubbies with backpacks, coat rail above (the low wall was bare)
    box(R, (1.0, 0.02, 0), (9.0, 0.34, 0.04), wd, 0.01); box(R, (1.0, 0.02, 0.5), (9.0, 0.34, 0.54), wd, 0.01); box(R, (1.0, 0.02, 0.98), (9.0, 0.36, 1.03), wd, 0.012)
    for i in range(17): box(R, (1.0 + i * 0.5 - 0.015, 0.02, 0), (1.0 + i * 0.5 + 0.015, 0.34, 1.0), wd, 0.006)
    for i in range(16):
        x = 1.25 + i * 0.5; c = PAL[(i * 3) % 7]
        if rnd.random() < 0.8:
            z = 0.04 if rnd.random() < 0.5 else 0.54; prim("cube", (0.15, 0.11, 0.19), (x, 0.19, z + 0.19), mat(c, 0.85), R, bevel=0.07, rot=(0, 0, rnd.uniform(-0.2, 0.2))); prim("cube", (0.1, 0.03, 0.08), (x, 0.31, z + 0.13), mat(tuple(v * 0.75 for v in c), 0.85), R, bevel=0.03)
        elif rnd.random() < 0.6:                                 # a basketball, seams and all
            prim("sphere", (0.12, 0.12, 0.12), (x, 0.2, 0.16), mat((0.8, 0.45, 0.2), 0.85), R, smooth=True)
            for rr in ((0, 0, 0), (math.pi / 2, 0, 0), (0, math.pi / 2, 0.6)): prim("torus", (0.121, 0.121, 0.121), (x, 0.2, 0.16), M["dark"], R, rot=rr, minor=0.03)
        if i % 2 == 0: box(R, (x - 0.1, 0.03, 1.05), (x + 0.1, 0.22, 1.05 + rnd.uniform(0.05, 0.14)), mat(PAL[(i + 2) % 7], 0.8), 0.01)                      # lunch boxes / folders on top
    box(R, (1.0, 0.02, 1.5), (9.0, 0.05, 1.58), wd, 0.01)
    for i in range(16):
        x = 1.25 + i * 0.5; prim("cyl", (0.012, 0.012, 0.05), (x, 0.09, 1.54), M["metal"], R, rot=(math.pi / 2, 0, 0))
        if rnd.random() < 0.45:                                  # jackets on hooks: body, sleeves, hood
            jc = tuple(v * 0.8 for v in PAL[(i * 5) % 7]); jm_ = mat(jc, 0.95); t_ = rnd.uniform(-0.08, 0.08)
            prim("cube", (0.14, 0.05, 0.22), (x, 0.11, 1.24), jm_, R, bevel=0.05, rot=(0, t_, 0)); prim("sphere", (0.09, 0.05, 0.08), (x, 0.11, 1.48), jm_, R, smooth=True)
            for sx in (-1, 1): prim("cyl", (0.04, 0.035, 0.19), (x + sx * 0.16, 0.12, 1.22), jm_, R, rot=(0, sx * 0.18 + t_, 0), smooth=True)
            prim("cube", (0.006, 0.052, 0.2), (x, 0.115, 1.24), mat(tuple(v * 0.6 for v in jc), 0.8), R, rot=(0, t_, 0), bevel=0)
    # window wall: sills, roller blinds at different heights, plants, a radiator under each window
    for k, (y0, y1) in enumerate(((0.6, 2.5), (3.1, 5.0), (5.6, 7.5))):
        box(R, (9.78, y0 - 0.05, 0.84), (10.02, y1 + 0.05, 0.9), M["white"], 0.012); h = (0.35, 0.75, 0.5)[k]
        box(R, (9.93, y0, 2.7 - h), (9.95, y1, 2.7), mat((0.93, 0.9, 0.78), 0.85), 0.0); prim("cyl", (0.025, 0.025, (y1 - y0) / 2), (9.93, (y0 + y1) / 2, 2.7 - h), M["white"], R, rot=(math.pi / 2, 0, 0)); prim("cyl", (0.03, 0.03, (y1 - y0) / 2 + 0.03), (9.93, (y0 + y1) / 2, 2.72), M["metal"], R, rot=(math.pi / 2, 0, 0))
        box(R, (9.82, y0 + 0.15, 0.12), (9.96, y1 - 0.15, 0.7), mat((0.88, 0.88, 0.86), 0.6), 0.02)
        for j in range(int((y1 - y0 - 0.3) / 0.1)): box(R, (9.8, y0 + 0.17 + j * 0.1, 0.16), (9.83, y0 + 0.21 + j * 0.1, 0.66), mat((0.8, 0.8, 0.78), 0.6), 0.004)
        for j in range(2 + k % 2):
            py = y0 + 0.4 + j * 0.6; prim("cyl", (0.07, 0.055, 0.07), (9.88, py, 0.97), mat((0.75, 0.42, 0.3), 0.85), R)
            for a in range(5): prim("sphere", (0.035, 0.06, 0.1), (9.88 + 0.04 * math.cos(a * 1.26), py + 0.05 * math.sin(a * 1.26), 1.12 + 0.02 * (a % 2)), mat((0.28, 0.55 + 0.05 * (a % 2), 0.3), 0.85), R, rot=(0.3 * math.sin(a * 1.26), 0.3 * math.cos(a * 1.26), 0), smooth=True)
    # west-wall posters get content; the two blank ones become a lab-safety list and a solar system chart
    ink = M["dark"]; rz = (math.pi / 2, 0, math.pi / 2)
    gs.text("LAB SAFETY", (0.04, 1.55, 2.25), 0.11, R, M["white"], rot=rz)
    for j, t_ in enumerate(("1  Goggles on", "2  Tie hair back", "3  Never taste it", "4  Ask first")): gs.text(t_, (0.04, 1.55, 2.02 - j * 0.17), 0.075, R, M["white"], rot=rz)
    gs.text("OUR SOLAR SYSTEM", (0.04, 4.55, 2.25), 0.085, R, M["white"], rot=rz)
    prim("sphere", (0.02, 0.13, 0.13), (0.04, 4.15, 1.8), mat((1.0, 0.8, 0.3), 0.8), R, smooth=True)
    for j in range(6): prim("sphere", (0.015, 0.03 + 0.012 * (j % 3), 0.03 + 0.012 * (j % 3)), (0.04, 4.38 + j * 0.13, 1.8 + 0.08 * math.sin(j * 1.7)), mat(PAL[j], 0.8), R, smooth=True)
    gs.text("SCIENCE FAIR", (0.04, 6.05, 2.2), 0.1, R, ink, rot=rz); gs.text("FRIDAY  -  GYM", (0.04, 6.05, 2.0), 0.075, R, ink, rot=rz); gs.text("Bring your project!", (0.04, 6.05, 1.65), 0.065, R, ink, rot=rz)
    # teacher's desk: drawer fronts and pulls, name plate, mug of pencils, paper stack, desk lamp (practical), the apple gets a stem
    dw = gs.noise_mat((0.44, 0.29, 0.16), (0.36, 0.23, 0.12), 10, 0.65, 0.2)
    for j in range(3): box(R, (6.78, 6.235, 0.08 + j * 0.21), (7.4, 6.25, 0.26 + j * 0.21), dw, 0.01); prim("cyl", (0.012, 0.012, 0.07), (7.09, 6.225, 0.17 + j * 0.21), M["gold"], R, rot=(0, math.pi / 2, 0))
    box(R, (7.6, 6.235, 0.08), (8.42, 6.25, 0.68), dw, 0.01)
    box(R, (7.55, 6.26, 0.75), (8.05, 6.3, 0.83), M["dark"], 0.005); gs.text("MS. ORTIZ", (7.8, 6.255, 0.79), 0.055, R, M["gold"])
    prim("cyl", (0.045, 0.04, 0.055), (6.85, 6.75, 0.805), mat((0.3, 0.5, 0.45), 0.6), R)
    for a in range(5): prim("cyl", (0.006, 0.006, 0.09), (6.85 + 0.02 * math.cos(a * 1.3), 6.75 + 0.02 * math.sin(a * 1.3), 0.89), mat(PAL[a], 0.7), R, rot=(0.15 * math.cos(a), 0.15 * math.sin(a), 0), segs=6)
    for j in range(6): box(R, (7.7 + 0.004 * j, 6.5 - 0.003 * j, 0.75 + j * 0.006), (7.92 + 0.004 * j, 6.8 - 0.003 * j, 0.756 + j * 0.006), mat((0.96, 0.95, 0.9), 0.85), 0.0)
    prim("cyl", (0.003, 0.003, 0.03), (8.3, 6.6, 0.97), mat((0.35, 0.22, 0.12), 0.8), R, rot=(0.2, 0, 0), segs=6); prim("sphere", (0.03, 0.015, 0.006), (8.33, 6.6, 0.985), mat((0.3, 0.6, 0.25), 0.7), R, smooth=True)
    prim("cyl", (0.08, 0.08, 0.012), (8.45, 6.85, 0.762), M["dark"], R); prim("cyl", (0.012, 0.012, 0.17), (8.45, 6.85, 0.93), M["dark"], R, rot=(0, -0.25, 0)); prim("cone", (0.09, 0.09, 0.06), (8.38, 6.85, 1.13), mat((0.25, 0.45, 0.4), 0.6), R, rot=(0, -0.4, 0))
    H["desk_lamp"] = gs.point(R, (8.36, 6.85, 1.07), 0.0, (1.0, 0.8, 0.55), 0.04, "DeskLamp")
    wm = mat((0.72, 0.8, 0.84), 0.75)                             # wainscot under the board and along the door wall: the lower walls were bare
    box(R, (0.02, 7.955, 0.12), (10, 7.98, 0.88), wm, 0.0); box(R, (0.02, 7.94, 0.88), (10, 7.98, 0.93), M["white"], 0.008)
    for i in range(1, 20): box(R, (i * 0.5 - 0.006, 7.95, 0.12), (i * 0.5 + 0.006, 7.956, 0.88), mat((0.6, 0.7, 0.75), 0.75), 0)
    box(R, (0.02, 2.65, 0.12), (0.045, 6.3, 0.88), wm, 0.0); box(R, (0.02, 2.65, 0.88), (0.06, 6.3, 0.93), M["white"], 0.008)
    box(R, (0.3, 7.6, 0), (0.6, 7.9, 0.34), mat((0.3, 0.45, 0.6), 0.7), 0.03); box(R, (0.33, 7.63, 0.3), (0.57, 7.87, 0.36), mat((0.95, 0.95, 0.92), 0.9), 0.02)   # paper recycling bin by the door
    # floor: vinyl tile joints, a reading rug by the bookshelf, chair scuffs
    jm = mat((0.62, 0.5, 0.36), 0.8)
    for i in range(1, 17): box(R, (i * 0.6 - 0.004, 0.36, 0.0), (i * 0.6 + 0.004, 7.98, 0.0015), jm, 0)
    for i in range(1, 14): box(R, (0.02, i * 0.6 - 0.004, 0.0), (9.98, i * 0.6 + 0.004, 0.0015), jm, 0)
    prim("cyl", (0.75, 0.6, 0.008), (0.95, 3.6, 0.008), mat((0.6, 0.3, 0.3), 0.95), R); prim("cyl", (0.6, 0.47, 0.009), (0.95, 3.6, 0.009), mat((0.85, 0.75, 0.55), 0.95), R); prim("cyl", (0.38, 0.3, 0.01), (0.95, 3.6, 0.01), mat((0.3, 0.45, 0.6), 0.95), R)
    for (x, y) in gs.SEATS:
        if rnd.random() < 0.6: prim("cube", (rnd.uniform(0.08, 0.2), 0.008, 0.0008), (x + rnd.uniform(-0.3, 0.3), y - 0.3 + rnd.uniform(-0.15, 0.15), 0.002), mat((0.5, 0.4, 0.3), 0.8), R, rot=(0, 0, rnd.uniform(-1, 1)), bevel=0)
    # board: chalk tray with chalk and an eraser, faint old writing left on the green
    box(R, (2.3, 7.86, 0.955), (2.42, 7.9, 0.985), mat((0.3, 0.3, 0.32), 0.9), 0.008)
    for j in range(4): prim("cyl", (0.008, 0.008, 0.04), (7.2 + j * 0.12, 7.88, 1.008), mat(((0.97, 0.97, 0.95), (0.95, 0.85, 0.5), (0.7, 0.85, 0.95))[j % 3], 0.9), R, rot=(0, math.pi / 2, 0.3 * j), segs=8)
    ch = mat((0.72, 0.8, 0.74), 0.9)
    for j, t_ in enumerate(("HW: read ch. 4", "Quiz Thursday")): gs.text(t_, (2.75, 7.925, 2.05 - j * 0.2), 0.085, R, ch)
    gs.text("F = m a", (7.35, 7.925, 1.8), 0.11, R, ch)
    return R, H

# ------------------------------------------------------------------ Lab 12 (x 0..10, y 0..8); door on y=0 at x=2; window on x=10
def up_lab(R, H):
    gs = _g(); box = gs.box; M = gs.MAT; rnd = random.Random(55); cx, cy = 5.0, 5.6; steel = mat((0.42, 0.45, 0.5), 0.55); dk = mat((0.13, 0.14, 0.17), 0.6)
    # monitors: lines of "code" on every screen and a real light in front of each (the room is lit by its screens at night)
    H["mon_lights"] = []
    for sc in H["monitors"]:
        m_ = sc.parent
        for j in range(7): prim("cube", (rnd.uniform(0.06, 0.2), 0.002, 0.008), (-0.26 + rnd.uniform(0.07, 0.2), -0.212, 0.52 - j * 0.045), mat((0.03, 0.2, 0.16), 0.6), m_, bevel=0)
        for kx in range(9): prim("cube", (0.022, 0.018, 0.004), (-0.24 + kx * 0.06, -0.42, 0.028), dk, m_, bevel=0.003)
        H["mon_lights"].append(gs.point(m_, (0, -0.45, 0.4), 0.0, (0.3, 0.95, 0.8), 0.15, "MonLight"))
    # door wall: steel shelving with crates, cable drums and a toolbox; lab coats on hooks; breaker panel; warning sign
    for px in (3.2, 4.4, 5.6):
        for py in (0.06, 0.5): box(R, (px - 0.02, py - 0.02, 0), (px + 0.02, py + 0.02, 2.1), steel, 0.004)
    for z in (0.12, 0.72, 1.32, 1.95): box(R, (3.18, 0.04, z), (5.62, 0.52, z + 0.03), steel, 0.006)
    crate = [gs.noise_mat((0.62, 0.48, 0.3), (0.5, 0.38, 0.22), 14, 0.9, 0.3), mat((0.25, 0.35, 0.5), 0.8), mat((0.75, 0.6, 0.2), 0.8), mat((0.3, 0.32, 0.36), 0.7)]
    for zi, z in enumerate((0.15, 0.75, 1.35)):
        x = 3.28
        while x < 5.3:
            w = rnd.uniform(0.25, 0.5); h = rnd.uniform(0.2, 0.45); k = rnd.randrange(5)
            if k < 3:                                            # crate: lid lip, strap, paper label on the room side
                box(R, (x, 0.1, z), (x + w, 0.46, z + h), crate[rnd.randrange(4)], 0.015); box(R, (x - 0.008, 0.092, z + h - 0.05), (x + w + 0.008, 0.468, z + h + 0.006), dk, 0.008)
                box(R, (x + w * 0.46, 0.094, z), (x + w * 0.54, 0.466, z + h + 0.008), mat((0.75, 0.72, 0.6), 0.8), 0.003); box(R, (x + w * 0.1, 0.46, z + h * 0.3), (x + w * 0.42, 0.464, z + h * 0.62), mat((0.93, 0.92, 0.86), 0.85), 0.0)
                for q in range(2): box(R, (x + w * 0.14, 0.464, z + h * (0.38 + 0.1 * q)), (x + w * 0.36, 0.466, z + h * (0.41 + 0.1 * q)), dk, 0.0)
            elif k == 3: prim("torus", (0.17, 0.17, 0.17), (x + 0.18, 0.28, z + 0.09), mat(((0.1, 0.1, 0.12), (0.85, 0.5, 0.15), (0.2, 0.4, 0.8))[zi], 0.8), R, minor=0.35); w = 0.38
            else: prim("cyl", (0.1, 0.1, h / 2), (x + 0.12, 0.28, z + h / 2), mat((0.55, 0.6, 0.62), 0.5), R); w = 0.26
            x += w + rnd.uniform(0.04, 0.12)
    box(R, (3.5, 0.12, 1.98), (4.1, 0.44, 2.2), mat((0.75, 0.15, 0.12), 0.6), 0.03); box(R, (3.7, 0.24, 2.2), (3.9, 0.32, 2.26), dk, 0.01)                         # toolbox on top
    box(R, (6.1, 0.0, 1.72), (7.3, 0.03, 1.8), M["wood"], 0.008)
    for i in range(3):
        x = 6.3 + i * 0.4; prim("cyl", (0.012, 0.012, 0.05), (x, 0.07, 1.76), M["metal"], R, rot=(math.pi / 2, 0, 0))
        if i != 1: prim("cube", (0.17, 0.045, 0.42), (x, 0.1, 1.33), mat((0.93, 0.93, 0.9), 0.9), R, bevel=0.04, rot=(0, 0.04 * (i - 1), 0)); prim("cube", (0.05, 0.05, 0.03), (x - 0.06, 0.13, 1.1), mat((0.85, 0.85, 0.82), 0.9), R, bevel=0.01)
    box(R, (8.0, 0.0, 1.3), (8.6, 0.09, 2.1), mat((0.5, 0.52, 0.5), 0.6), 0.012); box(R, (8.04, 0.09, 1.34), (8.56, 0.1, 2.06), mat((0.44, 0.46, 0.44), 0.6), 0.004)   # breaker panel + conduit
    prim("cyl", (0.02, 0.02, 0.5), (8.3, 0.04, 2.6), steel, R); gs.text("DANGER  240V", (8.3, 0.105, 1.95), 0.05, R, mat((0.8, 0.12, 0.1), 0.7), rot=(math.pi / 2, 0, math.pi))
    box(R, (1.35, 0.0, 2.3), (2.65, 0.02, 2.62), mat((0.95, 0.8, 0.1), 0.7), 0.004); gs.text("AUTHORISED STAFF ONLY", (2.0, 0.025, 2.46), 0.085, R, dk, rot=(math.pi / 2, 0, math.pi))
    H["door_lamp"] = prim("sphere", (0.07, 0.07, 0.05), (2.0, 0.06, 2.78), gs.glow((1.0, 0.25, 0.15), 1.5), R, smooth=True); prim("cyl", (0.08, 0.08, 0.02), (2.0, 0.03, 2.74), dk, R, rot=(math.pi / 2, 0, 0))
    rz = (math.pi / 2, 0, math.pi / 2)                            # west wall by the door: cork board with safety notices, a pipe run with a valve
    box(R, (0.0, 0.35, 1.15), (0.03, 1.75, 2.1), gs.noise_mat((0.66, 0.5, 0.33), (0.55, 0.4, 0.26), 40, 0.95, 0.3), 0.0)
    for a_, b_ in (((0, 0.31, 1.11), (0.045, 1.79, 1.15)), ((0, 0.31, 2.1), (0.045, 1.79, 2.14)), ((0, 0.31, 1.11), (0.045, 0.35, 2.14)), ((0, 1.75, 1.11), (0.045, 1.79, 2.14))): box(R, a_, b_, M["wood"], 0.006)
    box(R, (0.03, 0.45, 1.6), (0.036, 0.95, 2.02), mat((0.95, 0.8, 0.1), 0.8), 0.0); gs.text("CAUTION", (0.04, 0.7, 1.92), 0.075, R, dk, rot=rz); gs.text("live test rig", (0.04, 0.7, 1.78), 0.05, R, dk, rot=rz)
    for j in range(4): prim("cube", (0.003, rnd.uniform(0.1, 0.16), rnd.uniform(0.1, 0.16)), (0.035, 1.15 + (j % 2) * 0.36, 1.85 - (j // 2) * 0.42), mat(((0.95, 0.94, 0.88), (0.8, 0.9, 0.95), (0.95, 0.85, 0.8))[j % 3], 0.9), R, rot=(rnd.uniform(-0.1, 0.1), 0, 0), bevel=0)
    for z_ in (0.45, 0.6): prim("cyl", (0.03, 0.03, 0.95), (0.07, 1.0, z_), mat((0.7, 0.45, 0.2), 0.6), R, rot=(math.pi / 2, 0, 0))
    prim("cyl", (0.07, 0.07, 0.012), (0.13, 1.2, 0.6), mat((0.75, 0.15, 0.12), 0.6), R, rot=(0, math.pi / 2, 0)); prim("cyl", (0.012, 0.012, 0.03), (0.1, 1.2, 0.6), steel, R, rot=(0, math.pi / 2, 0))
    # server racks on the window wall: rows of status lights, a practical glow
    H["rack_lights"] = []
    for k, y in enumerate((5.35, 6.1)):
        box(R, (9.3, y, 0), (9.95, y + 0.68, 2.05), dk, 0.02); box(R, (9.28, y + 0.04, 0.1), (9.3, y + 0.64, 2.0), mat((0.2, 0.21, 0.25), 0.5), 0.004)
        for j in range(11):
            box(R, (9.27, y + 0.06, 0.16 + j * 0.165), (9.285, y + 0.62, 0.29 + j * 0.165), mat((0.27, 0.28, 0.33), 0.55), 0.003)
            for q in range(4): prim("sphere", (0.01, 0.012, 0.012), (9.268, y + 0.1 + q * 0.05, 0.225 + j * 0.165), gs.glow(((0.3, 1.0, 0.5), (1.0, 0.7, 0.2), (0.3, 0.8, 1.0))[(j + q * 2 + k) % 3], 4.0), R)
        H["rack_lights"].append(gs.point(R, (9.05, y + 0.34, 1.2), 0.0, (0.4, 1.0, 0.7), 0.3, "RackLight"))
    # window: closed slat blinds; the moon comes through as a cold shaft (real spot inside the glass line)
    for j in range(15): box(R, (9.93, 2.62, 1.03 + j * 0.105), (9.97, 4.98, 1.03 + j * 0.105 + 0.085), mat((0.78, 0.8, 0.84), 0.7), 0.004)
    Ld = bpy.data.lights.new("MoonShaft", "SPOT"); Ld.energy = 0.0; Ld.color = (0.55, 0.68, 1.0); Ld.spot_size = 1.1; Ld.spot_blend = 0.35; Ld.shadow_soft_size = 0.05
    o = bpy.data.objects.new("MoonShaft", Ld); bpy.context.scene.collection.objects.link(o); o.parent = R; o.location = (9.85, 3.8, 2.45)
    o.rotation_euler = (Vector((5.6, 3.0, 0.0)) - Vector(o.location)).to_track_quat("-Z", "Y").to_euler(); H["moon_in"] = o
    # the desk by the door: drawers, a lit desk lamp, mug, notebook, stool: a warm pool of light in a dark room
    dw = gs.noise_mat((0.44, 0.29, 0.16), (0.36, 0.23, 0.12), 10, 0.7, 0.2)
    for j in range(3): box(R, (7.7, 1.29, 0.06 + j * 0.22), (8.4, 1.31, 0.25 + j * 0.22), dw, 0.01); prim("cyl", (0.012, 0.012, 0.08), (8.05, 1.32, 0.155 + j * 0.22), M["metal"], R, rot=(0, math.pi / 2, 0))
    box(R, (8.6, 1.29, 0.06), (9.5, 1.31, 0.69), dw, 0.01); box(R, (7.55, 0.25, 0.75), (9.65, 1.35, 0.79), dw, 0.015)
    prim("cyl", (0.09, 0.09, 0.012), (9.3, 0.6, 0.8), dk, R); prim("cyl", (0.012, 0.012, 0.2), (9.3, 0.6, 1.0), dk, R, rot=(0.3, 0, 0)); prim("cone", (0.1, 0.1, 0.07), (9.3, 0.7, 1.22), mat((0.2, 0.45, 0.4), 0.6), R, rot=(0.5, 0, 0))
    prim("sphere", (0.035, 0.035, 0.035), (9.3, 0.72, 1.18), gs.glow((1.0, 0.82, 0.5), 3.0), R, smooth=True); H["desk_lamp"] = gs.point(R, (9.3, 0.74, 1.14), 0.0, (1.0, 0.78, 0.5), 0.05, "LabDeskLamp")
    prim("cyl", (0.045, 0.04, 0.055), (8.2, 0.9, 0.845), mat((0.8, 0.8, 0.75), 0.6), R); prim("torus", (0.03, 0.03, 0.03), (8.26, 0.9, 0.85), mat((0.8, 0.8, 0.75), 0.6), R, rot=(math.pi / 2, 0, 0), minor=0.25)
    box(R, (8.5, 0.6, 0.79), (8.85, 1.05, 0.815), mat((0.2, 0.3, 0.5), 0.8), 0.006); box(R, (8.9, 0.55, 0.79), (9.1, 0.85, 0.796), mat((0.95, 0.94, 0.88), 0.85), 0.0)
    prim("cyl", (0.17, 0.17, 0.025), (8.4, 1.75, 0.5), dk, R); prim("cyl", (0.02, 0.02, 0.24), (8.4, 1.75, 0.25), steel, R)
    for a in range(4): prim("cyl", (0.012, 0.012, 0.17), (8.4 + 0.12 * math.cos(a * 1.571), 1.75 + 0.12 * math.sin(a * 1.571), 0.03), steel, R, rot=(math.pi / 2, 0, a * 1.571 + 1.571))
    # the rig floor: hazard ring round the dais, floor text, a ceiling cable drop to each pylon
    hz = [mat((0.95, 0.8, 0.1), 0.75), mat((0.1, 0.1, 0.1), 0.75)]
    for a in range(40):
        t = a * math.pi / 20; prim("cube", (0.155, 0.05, 0.0015), (cx + 1.95 * math.cos(t), cy + 1.95 * math.sin(t), 0.002), hz[a % 2], R, rot=(0, 0, t + math.pi / 2), bevel=0)
    gs.text("KEEP CLEAR", (cx, 3.2, 0.003), 0.2, R, hz[0], rot=(0, 0, 0))
    for sx in (-1, 1):
        prim("cyl", (0.03, 0.03, 0.6), (cx + sx * 1.5, cy, 2.6), dk, R); prim("cyl", (0.07, 0.07, 0.05), (cx + sx * 1.5, cy, 2.02), steel, R)
        prim("cyl", (0.03, 0.03, 0.75), (cx + sx * 0.75, cy, 3.15), dk, R, rot=(0, math.pi / 2, 0))
    for (x, y) in ((1.4, 2.4), (6.3, 1.6), (3.6, 6.4), (8.2, 3.6)): prim("cube", (rnd.uniform(0.2, 0.45), rnd.uniform(0.1, 0.3), 0.0008), (x, y, 0.0015), mat((0.36, 0.38, 0.41), 0.7), R, rot=(0, 0, rnd.uniform(0, 3)), bevel=0)   # floor stains
    return R, H

def panel_mat(R, H, e=3.0):
    """Give this set its own ceiling light-panel material (every emissive mesh near the ceiling), so shots can switch the
    panels off at night without touching the other sets. Handle: H['panel_mat']."""
    gs = _g(); pm = gs.glow((1.0, 0.97, 0.9), e); n = 0
    for o in R.children_recursive:
        if o.type != "MESH" or o.location.z < 2.9 or o.parent is not R or not o.data.materials: continue
        m = o.data.materials[0]
        if not m or not m.use_nodes or "Principled BSDF" not in m.node_tree.nodes: continue
        if m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value > 0.5: o.data.materials[0] = pm; n += 1
    H["panel_mat"] = pm; return n

UP = {}
def wrap(name, fn):
    def f(O, *a, **k):
        R, H = fn(O, *a, **k); UP[name](R, H)
        if name in ("hallway", "classroom", "lab"): panel_mat(R, H)
        return R, H
    return f
UP["school_ext"] = up_school_ext
UP["hallway"] = up_hallway; UP["classroom"] = up_classroom; UP["lab"] = up_lab
