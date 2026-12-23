"""Gimkit: The Movie - trailer shots and concept stills, each built by name from the existing sets and models.
    python shots.py --list
    python shots.py NAME out.blend                       build one shot, save the .blend (all frames keyed, 24 fps, 2048x858)
    python shots.py NAME out_%04d.jpg --render A B       build and render frames A..B (1-based, shot-local)
    python shots.py NAME out.jpg --still [F]             build and render one frame (default: the shot's `still` frame)
  options: --width N (default 2048)  --spp N (default: per shot)
Run bash 3d/setup.sh first (bpy 4.5 venv, kit files). WIP: performances here are stand-in poses; the Animation team replaces
the Act(...) lines in each act_* function. Camera, light and set code is separate, so they can be edited without touching it."""
import sys, os, math, random, time
HERE = os.path.dirname(os.path.abspath(__file__)); MOVIE = os.path.join(HERE, "..", "movie"); sys.path[:0] = [os.path.abspath(MOVIE), "/home/user"]
pi = math.pi; N, E, W, So = pi / 2, 0.0, pi, -pi / 2
FPS = 24


class Ctx: pass


def start():
    import bpy
    global gk, gc, gs, g2, g3, ga, Act, Vector
    bpy.ops.wm.read_factory_settings(use_empty=True)
    c = Ctx(); S = c.S = bpy.context.scene; S.render.engine = "CYCLES"; S.cycles.use_denoising = True; S.cycles.max_bounces = 4; S.cycles.use_adaptive_sampling = True; S.cycles.adaptive_threshold = 0.05; S.cycles.adaptive_min_samples = 12; S.render.use_persistent_data = True
    S.view_settings.view_transform = "AgX"; S.view_settings.look = "AgX - Medium High Contrast"
    S.world = bpy.data.worlds.new("World"); S.world.use_nodes = True
    sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN")); S.collection.objects.link(sun); sun.data.angle = 0.05
    cam = c.cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera")); S.collection.objects.link(cam); S.camera = cam; cam.rotation_mode = "XYZ"; cam.data.clip_start = 0.03
    import gk_assets as gk, gk_cast as gc, gk_sets as gs, gk_sets2 as g2, gk_sets3 as g3, gk_anim as ga
    from gk_anim import Act
    from mathutils import Vector
    gs.init_mats(); gs.cinema(S); ga.LOOKS.update(LOOKS); ga.SKYX.update(SKYX); return c


LOOKS = {  # trailer looks (same tuple as gk_anim.LOOKS)
    "t_dusk": (1, (0.20, 0.36, 0.78), 0.30, 0.45, (1.0, 0.55, 0.32), (80, 0, 62)),
    "t_night": (0, (0.07, 0.10, 0.22), 0.35, 0.35, (0.5, 0.62, 1.0), (52, 0, -95)),
    "t_lab": (0, (0.03, 0.05, 0.10), 0.12, 0.0, (1, 1, 1), (50, 0, 0)),
    "t_bridge": (0, (0.16, 0.12, 0.30), 0.30, 0.0, (1, 1, 1), (50, 0, 0)),
    "t_dawn": (1, (0.62, 0.70, 0.98), 0.55, 3.2, (1.0, 0.74, 0.5), (74, 0, -62)),
}
SKYX = {"t_dusk": (0.12, 0.45, (0.80, 0.52, 0.50)), "t_night": (0.15, 1.0, (0.16, 0.17, 0.42)), "t_lab": (0, 0, (0.03, 0.04, 0.08)), "t_bridge": (0.0, 0.5, (0.32, 0.18, 0.5)),
        "t_dawn": (0.5, 0.0, (1.0, 0.76, 0.56))}


# ------------------------------------------------------------------ light and atmosphere helpers
def light(c, kind, loc, tgt, energy, col, size=0.5, spot=60, blend=0.6, name="Tr"):
    import bpy
    d = bpy.data.lights.new(name, kind); d.energy = energy; d.color = col
    if kind == "AREA": d.size = size
    else: d.shadow_soft_size = size
    if kind == "SPOT": d.spot_size = math.radians(spot); d.spot_blend = blend
    o = bpy.data.objects.new(name, d); c.S.collection.objects.link(o); o.location = loc
    if tgt is not None: o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    o.visible_camera = False; return o
def haze(c, lo, hi, density, col, name="Haze"):
    """Even depth haze (absorption + emission, no scattering): noise-free and cheap, unlike a scattering volume."""
    import bpy
    o = gc.prim("cube", tuple((hi[i] - lo[i]) / 2 for i in range(3)), tuple((hi[i] + lo[i]) / 2 for i in range(3)), None, None, bevel=0); o.name = name
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); out = nt.nodes.new("ShaderNodeOutputMaterial")
    a = nt.nodes.new("ShaderNodeVolumeAbsorption"); a.inputs["Color"].default_value = (0, 0, 0, 1); a.inputs["Density"].default_value = density
    e = nt.nodes.new("ShaderNodeEmission"); e.inputs["Color"].default_value = (*gc.lin(col), 1); e.inputs["Strength"].default_value = density
    ad = nt.nodes.new("ShaderNodeAddShader"); nt.links.new(a.outputs[0], ad.inputs[0]); nt.links.new(e.outputs[0], ad.inputs[1]); nt.links.new(ad.outputs[0], out.inputs["Volume"])
    o.data = o.data.copy(); o.data.materials.clear(); o.data.materials.append(m); o.visible_shadow = False; o.visible_diffuse = False; return o
def emis(o, e):
    o.data.materials[0] = o.data.materials[0].copy(); o.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = e
def energy(H, k, e):
    for o in (H.get(k) or []) if isinstance(H.get(k), list) else ([H[k]] if k in H else []): o.data.energy = e
def mat_e(m, e): m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = e
def puff_mat(col, edge, emit=0.0, soft=(0.05, 0.62), name="Puff"):
    """Smoke puff: matte, faint violet core glow, feathered to nothing at the rim so overlapping puffs melt together."""
    import bpy
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; L = nt.links; b = nt.nodes["Principled BSDF"]; o = [n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"][0]
    g = nt.nodes.new("ShaderNodeNewGeometry"); n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 1.1; n.inputs["Detail"].default_value = 3; L.new(g.outputs["Position"], n.inputs["Vector"])
    r = nt.nodes.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].position = 0.35; r.color_ramp.elements[1].position = 0.68; r.color_ramp.elements[0].color = (*gc.lin(col), 1); r.color_ramp.elements[1].color = (*gc.lin(edge), 1)
    L.new(n.outputs["Fac"], r.inputs[0]); L.new(r.outputs[0], b.inputs["Base Color"]); L.new(r.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit; b.inputs["Roughness"].default_value = 1.0; b.inputs["Specular IOR Level"].default_value = 0.0
    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.5; rp = nt.nodes.new("ShaderNodeMapRange"); rp.interpolation_type = "SMOOTHSTEP"; rp.inputs[1].default_value = soft[0]; rp.inputs[2].default_value = soft[1]
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader"); L.new(lw.outputs["Facing"], rp.inputs[0]); L.new(rp.outputs[0], mx.inputs[0]); L.new(b.outputs[0], mx.inputs[1]); L.new(tr.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o.inputs["Surface"]); return m
def smoke_bank(c, spots, mats, seed=3, voxels=0, box_=None):
    """Fog made of soft instanced puffs. spots = [(x, y, z, radius)]. Optional drifting Virus voxels inside box_ (x0, x1, y0, y1, z0, z1)."""
    import bpy, bmesh
    from mathutils import noise
    r = random.Random(seed); c.S.cycles.transparent_max_bounces = 40; var = []; out = []
    for v in range(6):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1.0)
        for vt in bm.verts: q = vt.co + Vector((v * 7.3, 0, 0)); vt.co *= 1.0 + 0.32 * noise.noise(q * 1.2) + 0.13 * noise.noise(q * 2.9)
        for mt in mats:
            me = bpy.data.meshes.new("Puff"); bm.to_mesh(me); me.materials.append(mt); me.shade_smooth(); var.append(me)
        bm.free()
    for x, y, z, rr in spots:
        o = bpy.data.objects.new("Smoke", var[r.randrange(len(var))]); c.S.collection.objects.link(o); o.location = (x, y, z); o.scale = (rr * r.uniform(0.9, 1.4), rr * r.uniform(0.9, 1.5), rr * r.uniform(0.6, 0.95)); o.rotation_euler = (r.uniform(-0.4, 0.4), r.uniform(-0.4, 0.4), r.uniform(0, 6)); o.visible_shadow = False; out.append(o)
    vm = [gc.mat((0.05, 0.04, 0.07), 0.6), gc.mat((0.3, 0.17, 0.5), 0.6), gc.mat((0.5, 0.2, 0.93), 0.6, emit=1.6)]
    for i in range(voxels):
        b = box_; q = r.uniform(0.012, 0.05); o = gc.prim("cube", (q,) * 3, tuple(r.uniform(b[k], b[k + 1]) for k in (0, 2, 4)), vm[i % 3], None, rot=(r.uniform(0, 3), r.uniform(0, 3), r.uniform(0, 3)), bevel=0.006); o.name = "Voxel"; out.append(o)
    return out
def virus_smoke(c, spots, **k): return smoke_bank(c, spots, [puff_mat((0.07, 0.04, 0.13), (0.24, 0.14, 0.42), 0.05), puff_mat((0.12, 0.07, 0.22), (0.36, 0.22, 0.60), 0.10)], **k)
def hide_near(c, x0, x1, y0, y1, keep=()):
    """Hide set dressing (trees, bushes, planters) whose origin falls in this box."""
    import bpy
    bpy.context.view_layer.update()
    for o in c.S.objects:
        p = o.matrix_world.translation
        if o.type == "MESH" and x0 < p.x < x1 and y0 < p.y < y1 and max(o.dimensions) < 9 and o not in keep: o.hide_render = True


# ------------------------------------------------------------------ casts
def humans(c, names): c.HUM.update(gc.build_humans(names))
def gims(c, names):
    al = {g[0]: g for g in [gc.JACK_GIM, gc.WILL_GIM, gc.EMMA_GIM] + gc.NAMED + gc.NAMED2 + gc.EXTRAS + gc.EXTRAS2}; c.GIM.update(gc.build_gims([al[n] for n in names]))


# ------------------------------------------------------------------ 1. clock-out: the plaza at dusk
def set_town(c, lamp=7.0, li=1.0):
    R, H = g2.town((0, 0, 0)); c.H = H
    for g in H["lamps"]: emis(g, lamp)
    for w in H["win"] if "win" in H else H["wins"]: pass
    for o in H["lights"]: o.data.energy = 170 * li
    for o in H["day_lamps"]: o.data.energy = 260 * li
    H["bolt"].location.z = 1.75; g2.set_day(H, "THURSDAY", True)
def clock_out(c):
    set_town(c)
    light(c, "AREA", (-4.5, -3.0, 5.0), (0, 1.5, 0.5), 120, (0.45, 0.6, 1.0), 6)
    for x, y in ((-2, -2.9), (6, -2.9), (2, 2.9), (-6, 2.9), (10, 2.9)): light(c, "POINT", (x, y - 0.32 * (1 if y > 0 else -1), 1.95), None, 260, (1.0, 0.56, 0.22), 0.12)
    haze(c, (-60, -40, -3), (60, 60, 9), 0.009, (0.34, 0.38, 0.62))
    gims(c, ["ChefByte", "Dot", "Mama", "MayorPip", "Pops", "Sprocket", "Coinz", "Astro", "Pumpkin", "Towngim1", "Towngim5", "Towngim9"])
def act_clock_out(T):
    w = lambda x, y, dx, yaw=E, dy=0.0: Act(x, y, yaw).go(0, T, x + dx, y + dy, "walk")
    return {"ChefByte": w(2.9, -1.75, -1.9, W, 0.1), "Dot": w(4.0, -1.0, -1.7, W), "Sprocket": w(-1.1, 2.3, -0.9, W), "Mama": w(5.4, -1.9, 3.0), "Pops": w(6.3, -1.0, 3.0), "MayorPip": Act(1.9, 3.5, So - 0.5).look(1, T, 0.4),
            "Coinz": w(6.6, 1.3, -3.6, W), "Astro": w(8.6, -0.3, 3.8), "Pumpkin": w(9.8, 0.7, 3.6), "Towngim1": w(12.8, -0.8, 3.4), "Towngim5": w(14.0, 1.5, -3.0, W), "Towngim9": w(17.0, 0.3, 3.0)}


# ------------------------------------------------------------------ 2. the button: Jack, lit by the LINK screen
def lab_base(c, sheet=False):
    R, H = gs.lab((0, 0, 0)); c.H = H; H["sheet"].hide_render = not sheet; mat_e(H["panel_mat"], 0.0); energy(H, "lights", 0.0)
    for m in H["monitors"]: emis(m, 0.8)
    energy(H, "mon_lights", 2.5); energy(H, "moon_in", 380); energy(H, "desk_lamp", 14); energy(H, "rack_lights", 3); energy(H, "moon", 0); emis(H["console_screen"], 1.0); emis(H["button"], 0.55); return H
def lab_clock(c, x, z, r=0.24):
    """The lab's wall clock, stopped at 8:41 (door wall, y = 0, read from inside the room)."""
    dk = gc.mat((0.08, 0.08, 0.1), 0.6); fc = gc.mat((0.93, 0.9, 0.8), 0.7, emit=0.35); P = lambda *a, **k: gc.prim(*a, **k); y = 0.06
    P("cyl", (r, r, 0.03), (x, y, z), fc, None, rot=(pi / 2, 0, 0)); P("torus", (r, r, r), (x, y + 0.02, z), dk, None, rot=(pi / 2, 0, 0), minor=0.09)
    def hand(a, L, w):                                           # a = clockwise angle; seen from +y, clockwise runs toward -x
        P("cube", (w, 0.006, L / 2), (x - math.sin(a) * L / 2, y + 0.042, z + math.cos(a) * L / 2), dk, None, rot=(0, -a, 0), bevel=0)
    for k in range(12): a = k * pi / 6; P("cube", (0.008, 0.005, 0.024), (x - math.sin(a) * r * 0.83, y + 0.034, z + math.cos(a) * r * 0.83), dk, None, rot=(0, -a, 0), bevel=0)
    hand((8 + 41 / 60) * pi / 6, r * 0.52, 0.013); hand(41 * pi / 30, r * 0.76, 0.009); light(c, "SPOT", (x + 0.2, 1.0, z + 0.9), (x, 0, z), 9, (1.0, 0.8, 0.55), 0.05, 45)
def button(c):
    lab_base(c); lab_clock(c, 2.79, 1.14, 0.2)
    light(c, "AREA", (4.88, 3.95, 0.98), (4.93, 3.28, 1.16), 13, (0.05, 0.62, 1.0), 0.34, name="LinkKey")
    light(c, "AREA", (3.7, 2.3, 1.9), (4.9, 3.2, 1.15), 16, (0.45, 0.55, 1.0), 0.5, name="Rim"); light(c, "AREA", (6.4, 2.4, 1.7), (4.9, 3.2, 1.2), 5, (1.0, 0.62, 0.35), 0.5, name="WarmKick")
    humans(c, ["Jack"])
def act_button(T): return {"Jack": Act(4.93, 3.2, N, "stand").look(0, T, 0.0, -0.12)}


# ------------------------------------------------------------------ 3. the Slime King over the bridge
def king_model(c, loc, facing, height, **pose):
    import gk_new
    K = gk_new._load("gkm_slime", os.path.abspath(os.path.join(HERE, "..", "models", "slime_king", "model.py"))); k = K.build_slime_king("SlimeKing", location=loc, facing=facing, height=height); K.pose(k, **pose); return k
def zb(y): return -0.6 * math.sin(pi * max(0.0, min(12.0, y - 5)) / 12) + 0.05
def slime_king(c):
    R, H = g3.bridge((0, 0, 0)); c.H = H; energy(H, "lights", 90)
    for o in R.children:                                         # far cliff and the flat fog discs: replaced by soft fog
        if o.type == "MESH" and (o.location.y > 18.5 or o.location.z < -2.0 and abs(o.location.z + 3) > 0.01): o.hide_render = True
    r = random.Random(4); sp = [(r.uniform(-11, 11), r.uniform(10.5, 22), r.uniform(-2.6, -0.6), r.uniform(0.9, 2.0)) for _ in range(110)] + [(r.choice((-1, 1)) * r.uniform(2.0, 7), r.uniform(9, 12), r.uniform(-2.3, -1.2), r.uniform(0.6, 1.2)) for _ in range(40)]
    sp = [q for q in sp if (Vector(q[:3]) - Vector((-2.4, 11.0, 0.5))).length > 2.6]        # none right on the under-light
    smoke_bank(c, sp, [puff_mat((0.34, 0.26, 0.50), (0.62, 0.50, 0.82), 0.06), puff_mat((0.44, 0.36, 0.62), (0.72, 0.62, 0.90), 0.08)], seed=5)
    c.king = king_model(c, (0.5, 15.8, -1.0), So, 6.7, lean_fwd=0.3, jaw=0.55, look=(0.0, -0.45), brow=(0.0, 1.0), arm_l=(0.9, 0.5, 0.3), arm_r=(0.75, 0.6, 0.35))
    haze(c, (-40, -3, -8), (40, 60, 22), 0.010, (0.36, 0.24, 0.60)); haze(c, (-40, 5.2, -8), (40, 60, -0.75), 0.35, (0.42, 0.28, 0.66)); haze(c, (-40, 16.5, -8), (40, 60, 1.6), 0.10, (0.52, 0.38, 0.78), "HazeFar")
    light(c, "AREA", (-7.5, 19.0, 6.5), (0.5, 14.6, 3.0), 9000, (0.62, 0.45, 1.0), 4, name="RimL"); light(c, "AREA", (8.0, 18.5, 5.0), (0.5, 14.6, 3.0), 8000, (0.35, 0.95, 0.75), 3, name="RimR")
    light(c, "AREA", (-2.4, 11.0, 0.5), (0.5, 14.5, 4.0), 300, (0.62, 1.0, 0.4), 2.0, name="UnderKey"); light(c, "SPOT", (1.7, 6.6, 3.0), (0, 10.4, 0.0), 1700, (1.0, 0.72, 0.45), 0.4, 40, name="KidWarm")
    gims(c, ["JackGim", "WilliamGim", "EmmaGim"])
def act_slime_king(T):
    return {"JackGim": Act(0.0, 11.1, N, "scared", z=zb(11.1)).look(0, T, 0, 0.5), "WilliamGim": Act(-0.74, 10.0, N, "scared", z=zb(10.0)).look(0, T, 0, 0.5), "EmmaGim": Act(0.66, 10.2, N, "stand", z=zb(10.2)).look(0, T, 0, 0.5)}


# ------------------------------------------------------------------ 4. the fog arrives at the east edge
def fog_arrives(c):
    set_town(c, 6.0, 0.8); H = c.H; emis(H["edge_lamp"], 2.2)
    r = random.Random(8); sp = []
    for i in range(150):                                         # the wall: hundreds of soft puffs, denser and bigger further back
        k = r.random(); x = 39.7 + 3.6 * k + r.uniform(-0.3, 0.3); sp.append((x, r.uniform(-7, 9), r.uniform(-0.2, 1.4 + 5.5 * k), r.uniform(0.55, 0.9) + 0.7 * k))
    for i in range(46):                                          # the front: low fingers creeping along the ground and up the lamp post
        a = r.random(); sp.append((39.6 - 2.6 * a, r.uniform(-2.6, 3.4) * (1 - 0.35 * a), 0.04 + r.uniform(0, 1.6) * (1 - a) ** 2, r.uniform(0.22, 0.5) * (1.1 - 0.5 * a)))
    for i in range(16): sp.append((38.75 + r.uniform(-0.25, 0.5), r.uniform(0.0, 0.8), 0.3 + i * 0.17, r.uniform(0.25, 0.42)))
    hide_near(c, 33.2, 41, 1.6, 14); hide_near(c, 33.2, 41, -14, -2.6)
    virus_smoke(c, sp, voxels=70, box_=(36.6, 40.5, -4.5, 4.5, 0.1, 4.0)); haze(c, (36.5, -30, -4), (90, 30, 14), 0.10, (0.24, 0.13, 0.42))
    light(c, "POINT", (38.42, -0.12, 2.2), None, 120, (1.0, 0.7, 0.4), 0.2, name="DyingLamp"); light(c, "AREA", (40.0, 3.5, 3.6), (35.4, 0.3, 0.5), 420, (0.45, 0.35, 1.0), 2.5, name="ColdRim")
    light(c, "SPOT", (30.6, -3.6, 3.4), (35.4, 0.2, 0.4), 1100, (1.0, 0.50, 0.18), 0.25, 46, name="WarmKey"); light(c, "AREA", (33.0, 3.5, 2.6), (35.4, 0.3, 0.4), 60, (1.0, 0.7, 0.45), 1.5, name="WarmFill")
    gims(c, ["Dot"])
def act_fog_arrives(T): return {"Dot": Act(35.0, -0.1, So - 0.62).look(0, T, 0.6, 0.1)}


# ================================================================== the trailer (see layout.md). Nothing past episode 4.
def key(o, path, f, v): setattr(o, path, v); o.keyframe_insert(path, frame=f)
def ramp(o, path, keys):                                         # keys = [(seconds, value)]
    for t, v in keys: key(o, path, 1 + int(round(t * FPS)), v)
def ramp_mat(o, keys):
    o.data.materials[0] = o.data.materials[0].copy(); i = o.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    for t, v in keys: i.default_value = v; i.keyframe_insert("default_value", frame=1 + int(round(t * FPS)))
# T1 school at dawn
def school(c):
    R, H = gs.school_ext((0, 0, 0)); c.H = H; H["bus"].location = (-17.5, -16.2, 0); haze(c, (-90, -60, -2), (90, 90, 14), 0.006, (0.95, 0.72, 0.60))
    mat_e(H["win_lit"], 0.8); energy(H, "sconces", 120); hide_near(c, -40, 40, -40, -21)
    humans(c, ["Jack", "William", "Emma"])
def act_school(T): return {"Jack": Act(-1.0, -9.6, N).go(0, T, -0.8, -4.4, "walk"), "William": Act(0.2, -10.4, N).go(0, T, 0.3, -5.0, "walk"), "Emma": Act(1.3, -9.4, N).go(0, T, 1.0, -4.0, "walk")}
# T2 the locked door: a slow push on LAB 12 at night
def lab_door(c):
    R, H = gs.hallway((0, 0, 0)); c.H = H; mat_e(H["panel_mat"], 0.02); energy(H, "lights", 0.4); energy(H, "emerg", 90); energy(H, "moon_in", 520); emis(H["keypad_led"], 9); energy(H, "keypad_light", 1.1)
    light(c, "AREA", (20.0, 1.0, 2.6), (23.4, 2.6, 1.0), 26, (0.42, 0.58, 1.0), 1.0, name="MoonFill"); light(c, "SPOT", (26.6, 1.4, 2.7), (23.8, 2.9, 1.0), 60, (1.0, 0.78, 0.5), 0.15, 44, name="WarmPool")
    humans(c, ["Jack", "William", "Emma"])
def act_lab_door(T): return {"Jack": Act(24.55, 2.85, N, "point"), "Emma": Act(23.55, 2.35, N - 0.75, "stand").look(0, T, -0.4), "William": Act(25.45, 2.45, W - 0.45, "stand").look(1.0, T, 0.3)}
# T3 the button (same set-up as the still, with a push-in)
# T4 the ring wakes: three silhouettes against the light
def ring(c):
    H = lab_base(c); c.S.objects["Sun"].data.energy = 0; light(c, "AREA", (5.0, 5.35, 1.55), (5.0, 2.0, 0.9), 1, (0.25, 0.85, 1.0), 1.9, name="PortalKey"); light(c, "AREA", (1.0, 1.0, 2.8), (5, 4, 0.8), 14, (0.4, 0.5, 1.0), 1.2, name="Fill")
    haze(c, (0, 0, 0), (10, 8, 3.2), 0.035, (0.05, 0.16, 0.24)); humans(c, ["Jack", "William", "Emma"])
def ring_fx(c, T):
    H = c.H; ramp_mat(H["ring_glow"], [(0, 0.2), (1.2, 0.4), (2.2, 5.0), (T, 9.0)]); k = c.S.objects["PortalKey"].data; ramp(k, "energy", [(0, 2), (1.2, 4), (2.2, 90), (T, 170)])
    for t, sc in ((0, 0.001), (1.6, 0.001), (2.6, 1.0), (T, 1.0)): key(H["portal"], "scale", 1 + int(t * FPS), (sc, sc, 1 if sc > 0.5 else 0.001))
    H["portal"].data.materials[0] = gs.glow((0.10, 0.62, 1.0), 0.0)
    ramp_mat(H["portal"], [(0, 0), (1.6, 0.4), (2.6, 1.6), (T, 2.2)]); r_ = H["spin"]
    for t, a in ((0, 0.0), (1.2, 0.1), (T, 7.0)): key(r_, "rotation_euler", 1 + int(t * FPS), (0, a, 0))
def act_ring(T): return {"Jack": Act(5.0, 3.12, N, "stand").pose(1.9, "startle").pose(2.7, "scared"), "William": Act(4.0, 2.95, N - 0.2, "stand").pose(2.05, "startle").pose(3.0, "scared"), "Emma": Act(6.0, 2.9, N + 0.2, "stand").pose(2.15, "startle").pose(2.9, "stand")}
# T5 backstage: small heroes, big place
def backstage(c):
    R, H = gs.backstage((0, 0, 0)); c.H = H
    for i, o in enumerate(H["lights"]): o.data.energy = (3600, 5200, 2600, 5200, 900)[i % 5]
    haze(c, (-60, -40, -1), (60, 60, 26), 0.012, (0.30, 0.34, 0.52)); light(c, "SPOT", (3.5, 12.5, 9.5), (0, 8.2, 0), 5200, (1.0, 0.82, 0.55), 0.5, 26, name="Pool"); light(c, "AREA", (-4, 3.0, 4.0), (0, 8, 0.4), 260, (0.5, 0.65, 1.0), 3, name="CoolBack")
    gims(c, ["JackGim", "WilliamGim", "EmmaGim"])
def act_backstage(T): return {"JackGim": Act(0.0, 8.2, N).go(0.6, 3.4, 0.0, 9.6, "sneak").look(0.4, T, 0.0, 0.5), "WilliamGim": Act(-1.3, 8.0, N - 0.2).look(0.8, T, 0.5, 0.5), "EmmaGim": Act(1.3, 8.1, N + 0.2).look(1.2, T, -0.5, 0.5)}
# T6 clock-out, moving (the still's set-up)
# T7 the diner on the Day Off
def diner(c):
    R, H = g2.diner((0, 0, 0)); c.H = H; energy(H, "lights", 95); light(c, "AREA", (5.2, 2.5, 2.3), (5.2, 1.0, 0.5), 60, (1.0, 0.78, 0.52), 1.4, name="BoothKey"); light(c, "AREA", (1.0, 3.6, 1.8), (5.2, 1.2, 0.6), 38, (0.55, 0.7, 1.0), 1.2, name="Cool")
    gims(c, ["JackGim", "WilliamGim", "EmmaGim", "Dot", "Mama", "Pops"])
def act_diner(T):
    return {"JackGim": Act(4.3, 1.05, 0.25, "sit_cheer", z=0.22).hop(1.4, 0.18), "WilliamGim": Act(6.12, 1.05, W - 0.25, "sit", z=0.22), "EmmaGim": Act(7.0, 1.95, W + 0.35, "stand").hop(3.0, 0.15), "Dot": Act(5.22, 0.42, N, "happy", z=0.22).hop(2.2, 0.2),
            "Mama": Act(3.5, 1.05, W, "sit", z=0.22), "Pops": Act(8.7, 1.05, W, "sit", z=0.22)}
# T9 title card
def title(c):
    R, H = gs.title_stage((0, 0, 0)); c.H = H
def title_fx(c, T):
    for o in c.H["lights"]: ramp(o.data, "energy", [(0, 0.0), (0.5, 0.0), (1.8, o["e"] * 0.55), (T, o["e"] * 0.55)])
    i = c.H["bulb_mat"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    for t, v in ((0, 0.0), (0.3, 0.0), (1.2, 4.0), (T, 4.0)): i.default_value = v; i.keyframe_insert("default_value", frame=1 + int(t * FPS))


# name: set/light builder, acts, look, seconds, camera keys (t, position, target, lens), focus (point or None), f-stop, still frame, samples
SHOTS = {
    "t1_school": dict(set=school, act=act_school, look="t_dawn", secs=6, cam=[(0, (-6.2, -19.5, 1.0), (0.4, -2.0, 3.4), 24), (6, (-3.4, -16.6, 1.5), (0.2, -2.0, 3.0), 24)], focus=None, f=8, still=80, spp=48),
    "t2_lab_door": dict(set=lab_door, act=act_lab_door, look="t_lab", secs=5, cam=[(0, (21.4, 0.55, 1.35), (24.3, 3.1, 1.12), 28), (5, (22.1, 0.95, 1.22), (24.4, 3.2, 1.15), 28)], focus=(24.4, 2.8, 1.1), f=4, still=70, spp=64),
    "t3_button": dict(set=button, act=act_button, look="t_lab", secs=5, cam=[(0, (5.80, 5.28, 1.27), (4.80, 3.25, 1.12), 75), (5, (5.72, 5.12, 1.25), (4.87, 3.25, 1.12), 85)], focus=(4.99, 3.36, 1.12), f=4, still=70, spp=64),
    "t4_ring": dict(set=ring, act=act_ring, look="t_lab", secs=5, cam=[(0, (5.0, 0.45, 0.85), (5.0, 5.6, 1.35), 24), (5, (5.0, 0.95, 0.75), (5.0, 5.6, 1.45), 24)], focus=(5.0, 2.7, 1.0), f=5.6, still=84, spp=64, extra=ring_fx),
    "t5_backstage": dict(set=backstage, act=act_backstage, look="backstage", secs=5, cam=[(0, (-0.9, 4.4, 0.45), (0.1, 16, 2.0), 21), (5, (-0.3, 3.6, 1.3), (0.1, 16, 1.9), 21)], focus=None, f=8, still=80, spp=48),
    "t6_clock_out": dict(set=clock_out, act=act_clock_out, look="t_dusk", secs=8, cam=[(0, (-6.0, -3.1, 0.55), (0.9, 3.4, 1.5), 24), (8, (-4.6, -2.8, 1.35), (2.0, 2.8, 1.8), 24)], focus=(0.3, 5.0, 2.2), f=8, still=96, spp=48),
    "t7_diner": dict(set=diner, act=act_diner, look="indoor", secs=5, cam=[(0, (4.4, 3.45, 1.0), (5.2, 1.0, 0.72), 28), (5, (5.3, 3.35, 0.9), (5.4, 1.0, 0.72), 28)], focus=(5.2, 1.2, 0.7), f=4, still=60, spp=48),
    "t8_fog_arrives": dict(set=fog_arrives, act=act_fog_arrives, look="t_night", secs=6, cam=[(0, (30.4, -2.7, 0.8), (37.0, 0.30, 1.15), 35), (6, (31.6, -2.3, 0.68), (37.0, 0.40, 1.05), 35)], focus=(34.8, -0.2, 0.5), f=2.8, still=90, spp=48),
    "t9_title": dict(set=title, act=None, look="void", secs=5, cam=[(0, (0, -14.6, 1.0), (0, 3, 2.2), 32), (5, (0, -13.2, 1.3), (0, 3, 2.2), 32)], focus=None, f=8, still=96, spp=48),
    "still_clock_out": dict(set=clock_out, act=act_clock_out, look="t_dusk", secs=4, cam=[(0, (-5.4, -3.0, 0.8), (1.6, 3.0, 1.75), 24)], focus=(0.3, 5.0, 2.2), f=8.0, still=48, spp=48),
    "still_button": dict(set=button, act=act_button, look="t_lab", secs=2, cam=[(0, (5.72, 5.12, 1.25), (4.87, 3.25, 1.12), 85)], focus=(4.99, 3.36, 1.12), f=4.0, still=24, spp=64),
    "still_slime_king": dict(set=slime_king, act=act_slime_king, look="t_bridge", secs=2, cam=[(0, (-0.40, 5.2, 0.24), (0.15, 12.0, 1.55), 21)], focus=(0, 10.5, 0.3), f=5.6, still=24, spp=48),
    "still_fog_arrives": dict(set=fog_arrives, act=act_fog_arrives, look="t_night", secs=2, cam=[(0, (31.0, -2.5, 0.72), (37.0, 0.35, 1.10), 35)], focus=(34.8, -0.2, 0.5), f=2.8, still=24, spp=48),
}


def build(name):
    """Build shot `name` in a fresh scene; returns the context (c.S scene, c.ST stage). Frames 1..secs*24."""
    import bpy
    d = SHOTS[name]; c = start(); c.HUM = {}; c.GIM = {}; os.environ["GK_DIRECT"] = "0"; d["set"](c); c.S.name = name
    ST = c.ST = ga.Stage(c.S, c.HUM, c.GIM); ST.resolve = lambda *a: None; ST.O = Vector((0, 0, 0)); acts = d["act"](d["secs"]) if d["act"] else {}
    ST.shot(name, d["secs"], d["cam"], acts, d["look"]); cd = c.cam.data; cd.clip_end = 900
    if d.get("extra"): d["extra"](c, d["secs"])
    if d["focus"]:
        cd.dof.use_dof = True; cd.dof.aperture_fstop = d["f"]; e = bpy.data.objects.new("Focus", None); c.S.collection.objects.link(e); e.location = d["focus"]; cd.dof.focus_object = e
    ST.finish(); c.S.frame_start = 1; c.S.frame_end = d["secs"] * FPS; c.S.cycles.samples = d["spp"]; c.d = d; return c


def render(c, path, f, width=2048, spp=None):
    import bpy
    S = c.S; S.render.resolution_x = width; S.render.resolution_y = int(round(width * 858 / 2048 / 2)) * 2; S.cycles.samples = spp or c.d["spp"]
    S.render.image_settings.file_format = "PNG" if path.endswith("png") else "JPEG"; S.render.image_settings.quality = 93; S.frame_set(f); S.render.filepath = os.path.abspath(path); t = time.time(); bpy.ops.render.render(write_still=True)
    print("RENDERED", path, "frame", f, "%.1f s" % (time.time() - t), flush=True)


if __name__ == "__main__":
    a = sys.argv[1:]
    def opt(k, n=1):
        if k not in a: return None
        i = a.index(k); v = []
        while len(v) < n and i + 1 < len(a) and a[i + 1].lstrip("-").isdigit(): v.append(int(a.pop(i + 1)))
        a.pop(i); return v
    if not a or a[0] == "--list":
        for k, d in SHOTS.items(): print("%-18s %3d frames  %s mm" % (k, d["secs"] * FPS, "-".join(str(l) for l in dict.fromkeys(x[3] for x in d["cam"]))))
        sys.exit()
    w = (opt("--width") or [2048])[0]; spp = (opt("--spp") or [None])[0]; st = opt("--still"); rg = opt("--render", 2); t0 = time.time(); c = build(a[0]); print("BUILT", a[0], "%.1f s" % (time.time() - t0), flush=True)
    if st is not None: render(c, a[1], st[0] if st else c.d["still"], w, spp)
    elif rg:
        for f in range(rg[0], rg[-1] + 1): render(c, a[1] % f, f, w, spp)
    else:
        import bpy
        bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a[1]), compress=True); print("SAVED", a[1])
