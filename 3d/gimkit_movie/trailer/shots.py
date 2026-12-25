"""Gimkit: The Movie - sets, light, cameras and stand-in poses for the trailer timeline and the four concept stills.
    python shots.py --list
    python shots.py NAME out.blend [--test [F]]      build one trailer shot or still alone (fast); --test also renders a 512 px check frame
The finished file with everything in it is made by build_trailer.py. Run bash 3d/setup.sh first (bpy 4.5 venv, kit files).
WIP: performances are stand-in poses. Animation replaces the Act(...) lines in the act_* functions; sets, light and cameras
are separate, so both can be edited without touching each other."""
import sys, os, math, random, time
HERE = os.path.dirname(os.path.abspath(__file__)); MOVIE = os.path.join(HERE, "..", "movie"); sys.path[:0] = [os.path.abspath(MOVIE), "/home/user"]
pi = math.pi; N, E, W, So = pi / 2, 0.0, pi, -pi / 2
FPS = 24


class Ctx: pass


def start():
    import bpy
    global gk, gc, gs, g2, g3, ga, Act, Vector
    bpy.ops.wm.read_factory_settings(use_empty=True)
    c = Ctx(); S = c.S = bpy.context.scene; S.render.engine = "CYCLES"; S.cycles.use_denoising = True; S.cycles.max_bounces = 4; S.cycles.samples = 48; S.cycles.use_adaptive_sampling = True; S.cycles.adaptive_threshold = 0.05; S.cycles.adaptive_min_samples = 12; S.render.use_persistent_data = True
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
    "t_game": (1, (0.34, 0.30, 0.80), 0.45, 1.6, (1.0, 0.86, 0.80), (52, 0, -40)),
    "black": (0, (0, 0, 0), 0.0, 0.0, (1, 1, 1), (50, 0, 0)),
    "t_dawn": (1, (0.62, 0.70, 0.98), 0.55, 3.2, (1.0, 0.74, 0.5), (74, 0, -62)),
}
SKYX = {"t_game": (0.25, 0.2, (0.78, 0.45, 0.85)), "black": (0, 0, (0, 0, 0)), "t_dusk": (0.12, 0.45, (0.80, 0.52, 0.50)), "t_night": (0.15, 1.0, (0.16, 0.17, 0.42)), "t_lab": (0, 0, (0.03, 0.04, 0.08)), "t_bridge": (0.0, 0.5, (0.32, 0.18, 0.5)),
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
def act_fog_arrives(T): return {"Dot": Act(35.0, -0.1, So - 0.62).look(0, T, 0.6, 0.1)}


# ================================================================== the trailer timeline (see layout.md). Nothing past episode 4.
def fr(c, t): return c.f0 + int(round(t * FPS))                 # shot seconds -> timeline frame
def key(o, path, f, v): setattr(o, path, v); o.keyframe_insert(path, frame=f)
def ramp(c, o, path, keys):                                      # keys = [(shot seconds, value)]
    for t, v in keys: key(o, path, fr(c, t), v)
def ramp_mat(c, o, keys):
    i = o.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    for t, v in keys: i.default_value = v; i.keyframe_insert("default_value", frame=fr(c, t))
def named(c, n): return next(o for o in c.new if o.name.split(".")[0] == n)     # an object this set-up made, by base name

# ---- set-ups: each is built once at the origin, then moved to its own place on the map and put in its own collection
def school(c):
    R, H = gs.school_ext((0, 0, 0)); c.H = H; H["bus"].location = (-17.5, -16.2, 0); haze(c, (-90, -60, -2), (90, 90, 14), 0.006, (0.95, 0.72, 0.60))
    mat_e(H["win_lit"], 0.8); energy(H, "sconces", 120); hide_near(c, -40, 40, -40, -21)
def hall(c):
    R, H = gs.hallway((0, 0, 0)); c.H = H; mat_e(H["panel_mat"], 0.02); energy(H, "lights", 0.4); energy(H, "emerg", 90); energy(H, "moon_in", 520); emis(H["keypad_led"], 9); energy(H, "keypad_light", 1.1)
    light(c, "AREA", (20.0, 1.0, 2.6), (23.4, 2.6, 1.0), 26, (0.42, 0.58, 1.0), 1.0, name="MoonFill"); light(c, "SPOT", (26.6, 1.4, 2.7), (23.8, 2.9, 1.0), 60, (1.0, 0.78, 0.5), 0.15, 44, name="WarmPool")
def lab_ring(c):
    H = lab_base(c); light(c, "AREA", (5.0, 5.35, 1.55), (5.0, 2.0, 0.9), 1, (0.25, 0.85, 1.0), 1.9, name="PortalKey"); light(c, "AREA", (1.0, 1.0, 2.8), (5, 4, 0.8), 14, (0.4, 0.5, 1.0), 1.2, name="Fill")
    haze(c, (0, 0, 0), (10, 8, 3.2), 0.035, (0.05, 0.16, 0.24)); H["portal"].data.materials[0] = gs.glow((0.10, 0.62, 1.0), 0.0); emis(H["ring_glow"], 0.2)
def backstage(c):
    R, H = gs.backstage((0, 0, 0)); c.H = H
    for i, o in enumerate(H["lights"]): o.data.energy = (3600, 5200, 2600, 5200, 900)[i % 5]
    haze(c, (-60, -40, -1), (60, 60, 26), 0.012, (0.30, 0.34, 0.52)); light(c, "SPOT", (3.5, 12.5, 9.5), (0, 8.2, 0), 5200, (1.0, 0.82, 0.55), 0.5, 26, name="Pool"); light(c, "AREA", (-4, 3.0, 4.0), (0, 8, 0.4), 260, (0.5, 0.65, 1.0), 3, name="CoolBack")
def diner(c):
    R, H = g2.diner((0, 0, 0)); c.H = H; energy(H, "lights", 95); light(c, "AREA", (5.2, 2.5, 2.3), (5.2, 1.0, 0.5), 60, (1.0, 0.78, 0.52), 1.4, name="BoothKey"); light(c, "AREA", (1.0, 3.6, 1.8), (5.2, 1.2, 0.6), 38, (0.55, 0.7, 1.0), 1.2, name="Cool")
def arena(c):
    R, H = gs.arena((0, 0, 0)); c.H = H; energy(H, "lights", 900); H["q_text"].data.body = "WHICH PLANET HAS RINGS?"; H["q_text"].data.size = 0.36; H["q_sub"].data.body = "A Mars   B Saturn   C Venus   D Earth"; H["q_sub"].data.size = 0.24
    light(c, "AREA", (0, 5.0, 3.4), (0, 1.0, 0.4), 320, (0.45, 0.6, 1.0), 4, name="PanelGlow"); light(c, "AREA", (-7, -4, 5), (0, 1.5, 0.5), 700, (1.0, 0.8, 0.55), 2.5, name="Key"); haze(c, (-60, -40, -14), (60, 60, 20), 0.004, (0.34, 0.26, 0.66))
def town_night(c):
    """Main street and the east edge at night: warm lamps on the west, the Virus fog on the east. The empty FogFront carries
    every loose puff, voxel and cold light: slide it along -x to make the fog advance."""
    import bpy
    fog_arrives(c); light(c, "AREA", (38.5, 0.0, 2.6), (31.0, 0.0, 0.5), 520, (0.5, 0.32, 1.0), 3.0, name="FogGlow")
    for x, y in ((22, -2.9), (30, -2.9), (26, 2.9), (34, 2.9), (14, -2.9), (18, 2.9)): light(c, "POINT", (x, y - 0.32 * (1 if y > 0 else -1), 1.95), None, 170, (1.0, 0.56, 0.22), 0.12, name="LampWarm")
    e = bpy.data.objects.new("FogFront", None); c.S.collection.objects.link(e)
    for o in list(c.S.objects):
        if o.name.split(".")[0] in ("Smoke", "Voxel", "FogGlow", "ColdRim"): o.parent = e

SETUPS = dict(SCHOOL=school, HALL=hall, LAB=button, RING=lab_ring, BACK=backstage, PLAZA=clock_out, DINER=diner, ARENA=arena, NIGHT=town_night)

# ---- stand-in performances (Animation: replace these). T = shot length in seconds; positions are set-local.
KG = ("JackGim", "WilliamGim", "EmmaGim")
def act_school(T): return {"Jack": Act(-1.0, -9.6, N).go(0, T, -0.8, -5.4, "walk"), "William": Act(0.3, -10.6, N).go(0, T, 0.35, -5.9, "walk"), "Emma": Act(1.35, -8.6, N).go(0, T, 1.1, -4.6, "walk")}
def act_lab_door(T): return {"Jack": Act(24.55, 2.85, N, "point"), "Emma": Act(23.55, 2.35, N - 0.75, "stand").look(0, T, -0.4), "William": Act(25.45, 2.45, W - 0.45, "stand").look(1.0, T, 0.3)}
def act_press(T): return {"Jack": Act(5.05, 3.12, N, "stand").pose(0.5, "reach")}
def act_ring(T): return {"Jack": Act(5.0, 3.12, N, "stand").pose(0.9, "startle").pose(1.6, "scared"), "William": Act(4.0, 2.95, N - 0.2, "stand").pose(1.05, "startle").pose(1.8, "scared"), "Emma": Act(6.0, 2.9, N + 0.2, "stand").pose(1.15, "startle").pose(1.9, "stand")}
def act_faces(T): return {"Jack": Act(5.0, 2.75, N, "stand").pose(1.5, "startle"), "William": Act(4.15, 2.35, N - 0.15, "stand").pose(1.7, "startle"), "Emma": Act(5.85, 2.3, N + 0.15, "lean").pose(1.6, "startle")}
def act_backstage(T): return {"JackGim": Act(0.0, 8.2, N).go(0.5, 2.2, 0.0, 9.2, "sneak").look(0.4, T, 0.0, 0.5), "WilliamGim": Act(-1.3, 8.0, N - 0.2).look(0.6, T, 0.5, 0.5), "EmmaGim": Act(1.3, 8.1, N + 0.2).look(0.9, T, -0.5, 0.5)}
def act_chase(T):
    return {"JackGim": Act(2.3, -1.55, W).go(0, T, -3.0, -1.75, "run"), "EmmaGim": Act(3.3, -2.35, W).go(0, T, -1.8, -2.45, "run"), "WilliamGim": Act(4.3, -1.75, W).go(0, T, -1.0, -1.6, "run").hop(1.2, 0.3), "ChefByte": Act(-0.9, 2.2, So - 0.5, "startle").hop(0.6, 0.25),
            "Pops": Act(2.6, 1.9, So - 0.3, "stand").look(0.3, T, -0.6), "Mama": Act(6.5, 0.6, W, "stand")}
def act_booth(T): return {"JackGim": Act(4.3, 1.05, 0.25, "sit_cheer", z=0.22).hop(0.3, 0.18), "WilliamGim": Act(6.12, 1.05, W - 0.25, "sit", z=0.22), "Dot": Act(5.22, 0.42, N, "happy", z=0.22).hop(0.55, 0.2)}
def act_shakes(T): return {"Dot": Act(5.22, 0.42, N, "cheer", z=0.22).hop(0.25, 0.15), "EmmaGim": Act(6.06, 0.72, N + 0.25, "happy", z=0.22).hop(0.5, 0.15)}
def act_arena(T):
    return {"JackGim": Act(-3.4, -1.6, N - 0.4).go(0, 1.3, -1.35, 1.75, "run").hop(1.3, 0.5, 0.45).go(1.3, 1.75, -1.2, 2.5, "run", z=0.24), "EmmaGim": Act(1.6, -2.6, N).go(0.2, 1.7, -0.4, 1.4, "run"), "WilliamGim": Act(-0.6, -2.9, N + 0.2).go(0.35, 2.0, -1.9, 1.2, "run"),
            "QuizmasterQ": Act(0.3, 4.6, So, "happy", z=0.1).hop(0.8, 0.3), "Astro": Act(3.6, 2.4, N, "stand", z=0.24).hop(1.0, 0.2), "Pumpkin": Act(-3.6, 2.5, N, "stand", z=0.24), "Rocketeer": Act(3.9, -1.2, N + 0.6).go(0, 2.2, 1.3, 1.6, "run")}
def act_dot_look(T): return {"Dot": Act(35.0, -0.1, So - 0.62, "scared").look(0, T, 0.6, 0.35)}
def act_dot_run(T): return {"Dot": Act(35.6, 0.1, W).go(0, T, 30.6, -0.35, "run")}
def act_kids_run(T): return {"JackGim": Act(31.4, 0.3, W).go(0, T, 28.4, 0.1, "run"), "EmmaGim": Act(32.2, 1.25, W).go(0, T, 29.3, 1.05, "run"), "WilliamGim": Act(32.6, -0.8, W).go(0, T, 29.8, -0.95, "run")}
def act_fogged(T): return {"Fogged1": Act(35.6, 0.1, W + 0.12, "stand").go(0, T, 35.1, 0.05, "sneak")}
def act_stand(T): return {"JackGim": Act(29.8, 0.1, 0.0, "stand").look(0, T, 0, 0.45), "WilliamGim": Act(29.1, 1.15, -0.25, "scared").look(0, T, -0.2, 0.45), "EmmaGim": Act(29.2, -0.98, 0.25, "angry").look(0, T, 0.2, 0.45)}
def act_quiet(T): return {"Dot": Act(0.95, 3.55, N + 0.2, "sad").look(0, T, 0.1, 0.45)}

# ---- effects that belong to the set (t in shot seconds)
def ring_fx(c, T):
    H = c.H; ramp_mat(c, H["ring_glow"], [(0, 0.3), (0.5, 0.6), (0.9, 5.0), (T, 9.0)]); ramp(c, named(c, "PortalKey").data, "energy", [(0, 2), (0.5, 4), (0.9, 110), (T, 170)]); ramp_mat(c, H["portal"], [(0, 0), (0.7, 0.4), (1.0, 1.6), (T, 2.2)])
    for t, k in ((0, 0.001), (0.7, 0.001), (1.1, 1.0), (T, 1.0)): key(H["portal"], "scale", fr(c, t), (k, k, 1 if k > 0.5 else 0.001))
    for t, a in ((0, 0.0), (0.5, 0.1), (T, 4.0)): key(H["spin"], "rotation_euler", fr(c, t), (0, a, 0))
def ring_on(c, T):
    H = c.H; ramp_mat(c, H["ring_glow"], [(0, 9), (T, 14)]); ramp(c, named(c, "PortalKey").data, "energy", [(0, 48), (T, 150)]); ramp_mat(c, H["portal"], [(0, 2.2), (T, 5)]); key(H["portal"], "scale", fr(c, 0), (1, 1, 1))
    for t, a in ((0, 4.0), (T, 11.0)): key(H["spin"], "rotation_euler", fr(c, t), (0, a, 0))
def fog(x0, x1, lamp=((0, 120),)):
    def f(c, T):
        F = named(c, "FogFront"); ramp(c, F, "location", [(0, (x0, 0, 0)), (T, (x1, 0, 0))]); ramp(c, named(c, "DyingLamp").data, "energy", [(t, e) for t, e in lamp] + [(T, lamp[-1][1])]); ramp_mat(c, c.H["edge_lamp"], [(t, e / 55) for t, e in lamp] + [(T, lamp[-1][1] / 55)])
    return f
FLICKER = ((0, 120), (0.2, 120), (0.25, 15), (0.33, 90), (0.42, 5), (0.55, 60), (0.62, 0), (0.75, 22), (0.82, 0))

def S_(name, t0, t1, setup, act, look, cam, focus, f=8.0, fx=None, note=""): return dict(name=name, t0=t0, t1=t1, setup=setup, act=act, look=look, cam=cam, focus=focus, f=f, fx=fx, note=note)
# name, start, end (seconds on the score: 100 bpm), set-up, performance, look, camera [(pos, target, lens) start, end], focus point or None, f-stop
TRAILER = [
    S_("T01_school", 0.0, 4.8, "SCHOOL", act_school, "t_dawn", [((-6.2, -19.5, 1.0), (0.4, -2.0, 3.4), 24), ((-3.6, -16.9, 1.45), (0.2, -2.0, 3.05), 24)], None, note="slow push past the notice board; three kids walk to school"),
    S_("T02_lab_door", 4.8, 9.6, "HALL", act_lab_door, "t_lab", [((21.4, 0.55, 1.35), (24.3, 3.1, 1.12), 28), ((22.1, 0.95, 1.22), (24.4, 3.2, 1.15), 28)], (24.4, 2.8, 1.1), 4.0, note="creep along the lockers to the KEEP OUT door"),
    S_("T03_button_face", 9.6, 12.0, "LAB", act_button, "t_lab", [((5.80, 5.28, 1.27), (4.80, 3.25, 1.12), 75), ((5.72, 5.12, 1.25), (4.87, 3.25, 1.12), 85)], (4.99, 3.36, 1.12), 4.0, note="push in on Jack, cyan LINK light, clock at 8:41"),
    S_("T04_press", 12.0, 14.4, "LAB", act_press, "t_lab", [((6.25, 3.05, 1.40), (5.22, 3.75, 0.98), 50), ((5.98, 3.12, 1.24), (5.28, 3.76, 1.0), 55)], (5.30, 3.75, 1.02), 3.2, note="insert: the hand goes to the button"),
    S_("T05_ring_wakes", 14.4, 16.8, "RING", act_ring, "t_lab", [((5.0, 0.45, 0.85), (5.0, 5.6, 1.35), 24), ((5.0, 0.95, 0.75), (5.0, 5.6, 1.45), 24)], (5.0, 2.9, 1.0), 5.6, ring_fx, "the ring ignites at 0.9 s; three silhouettes"),
    S_("T06_faces", 16.8, 19.2, "RING", act_faces, "t_lab", [((5.15, 5.05, 1.35), (5.0, 2.4, 1.02), 32), ((5.05, 4.65, 1.30), (5.0, 2.4, 1.05), 28)], (5.0, 2.6, 1.05), 4.0, ring_on, "reverse: the light on their faces, then the pull"),
    S_("T07_backstage", 19.2, 21.6, "BACK", act_backstage, "backstage", [((-0.9, 4.4, 0.45), (0.1, 16, 2.0), 21), ((-0.4, 4.0, 1.0), (0.1, 16, 1.9), 21)], None, note="they are gims now, tiny in an enormous prop store"),
    S_("T08_clock_out", 21.6, 24.0, "PLAZA", act_clock_out, "t_dusk", [((-5.7, -3.05, 0.7), (1.3, 3.1, 1.65), 24), ((-5.0, -2.9, 1.1), (1.7, 2.9, 1.75), 24)], (0.3, 5.0, 2.2), 8.0, note="the town at dusk, gims heading home, counter readable"),
    S_("T09_chase", 24.0, 26.4, "PLAZA", act_chase, "t_dusk", [((-3.2, -2.3, 0.42), (2.5, -1.7, 0.75), 28), ((-7.4, -2.5, 0.42), (-1.5, -1.8, 0.7), 28)], None, note="camera flies backwards; the three sprint at the lens"),
    S_("T10_booth", 26.4, 27.6, "DINER", act_booth, "indoor", [((4.8, 3.4, 0.95), (5.2, 1.0, 0.72), 28), ((5.3, 3.35, 0.9), (5.3, 1.0, 0.72), 28)], (5.2, 1.0, 0.7), 4.0, note="diner booth, everyone jumps"),
    S_("T11_shakes", 27.6, 28.8, "DINER", act_shakes, "indoor", [((5.45, 3.4, 0.98), (5.62, 0.5, 0.78), 45), ((5.5, 3.25, 0.95), (5.62, 0.5, 0.78), 47)], (5.4, 0.7, 0.75), 2.8, note="tight on Dot and Emma laughing over the shakes"),
    S_("T12_arena", 28.8, 31.2, "ARENA", act_arena, "t_game", [((-4.6, -5.2, 0.9), (-0.8, 3.0, 1.45), 24), ((-3.4, -3.2, 0.75), (-0.9, 3.4, 1.5), 24)], None, note="live game: a sprint and a leap on to answer pad B"),
    S_("T13_lamp_dies", 31.2, 32.4, "NIGHT", None, "t_night", [((35.5, -2.25, 1.4), (38.75, 0.75, 2.38), 40), ((36.05, -1.8, 1.5), (38.72, 0.62, 2.38), 44)], (38.4, 0.0, 2.2), 2.8, fog(0.3, 0.0, FLICKER), "the last lamp flickers and fails"),
    S_("T14_dot_sees", 32.4, 33.6, "NIGHT", act_dot_look, "t_night", [((33.0, -2.5, 0.42), (35.12, -0.1, 0.55), 60), ((33.15, -2.35, 0.42), (35.12, -0.1, 0.56), 62)], (34.8, -0.4, 0.5), 2.8, fog(0.0, -0.3, ((0, 0),)), "close on Dot looking up"),
    S_("T15_dot_runs", 33.6, 36.0, "NIGHT", act_dot_run, "t_night", [((30.4, -1.0, 0.45), (35.5, 0.1, 0.62), 36), ((27.7, -0.95, 0.42), (32.5, 0.0, 0.45), 36)], None, 8.0, fog(-0.3, -4.2, ((0, 0),)), "Dot runs at the lens, the fog surging behind"),
    S_("T16_kids_run", 36.0, 37.2, "NIGHT", act_kids_run, "t_night", [((26.6, -0.6, 0.35), (32.0, 0.25, 1.0), 24), ((24.9, -0.6, 0.35), (30.0, 0.2, 0.9), 24)], None, 8.0, fog(-4.4, -6.2, ((0, 0),)), "three abreast, flat out"),
    S_("T17_fogged", 37.2, 38.4, "NIGHT", act_fogged, "t_night", [((33.2, -0.75, 0.42), (35.4, 0.08, 0.58), 50), ((33.35, -0.68, 0.42), (35.3, 0.08, 0.58), 55)], (35.0, 0.0, 0.5), 2.8, fog(-1.9, -2.2, ((0, 0),)), "purple eyes come out of the smoke"),
    S_("T18_stand", 38.4, 40.8, "NIGHT", act_stand, "t_night", [((33.0, -1.15, 0.5), (29.3, 0.15, 0.6), 32), ((32.85, -1.1, 0.47), (29.3, 0.12, 0.6), 32)], (29.6, 0.0, 0.5), 4.0, fog(1.5, 0.5, ((0, 0),)), "the three turn and hold their ground, warm town behind"),
    S_("T19_quiet", 40.8, 43.2, "NIGHT", act_quiet, "t_night", [((-2.96, -0.18, 0.3), (0.18, 4.93, 1.52), 22)], (-1.86, 2.72, 0.35), 5.6, fog(0, 0, ((0, 0),)), "still, silent: Dot alone under the day counter"),
]
STILLS = {
    "Still_ClockOut": dict(set=clock_out, act=act_clock_out, look="t_dusk", secs=4, cam=[(0, (-5.4, -3.0, 0.8), (1.6, 3.0, 1.75), 24)], focus=(0.3, 5.0, 2.2), f=8.0, frame=48),
    "Still_Button": dict(set=button, act=act_button, look="t_lab", secs=2, cam=[(0, (5.72, 5.12, 1.25), (4.87, 3.25, 1.12), 85)], focus=(4.99, 3.36, 1.12), f=4.0, frame=24),
    "Still_SlimeKing": dict(set=slime_king, act=act_slime_king, look="t_bridge", secs=2, cam=[(0, (-0.40, 5.2, 0.24), (0.15, 12.0, 1.55), 21)], focus=(0, 10.5, 0.3), f=5.6, frame=24),
    "Still_Fog": dict(set=fog_arrives, act=act_fog_arrives, look="t_night", secs=2, cam=[(0, (31.0, -2.5, 0.72), (37.0, 0.35, 1.10), 35)], focus=(34.8, -0.2, 0.5), f=2.8, frame=24),
}
END = 1248                                                       # 52 s; frames after the last shot stay black for the title card
# ---- performances (Animation): each trailer shot takes its actors from act_<shot>(T) in a perf_*.py file beside this one, and
# an optional fx_<shot>(c, T) there runs after the shot is keyed. The stand-ins above stay for the concept stills.
PERF = {"T01_school": "perf_school_hall", "T02_lab_door": "perf_school_hall", "T03_button_face": "perf_button", "T04_press": "perf_button", "T05_ring_wakes": "perf_ring", "T06_faces": "perf_ring", "T07_backstage": "perf_back_plaza", "T08_clock_out": "perf_back_plaza", "T09_chase": "perf_runs", "T15_dot_runs": "perf_d", "T16_kids_run": "perf_d", "T10_booth": "perf_diner", "T11_shakes": "perf_diner", "T12_arena": "perf_arena", "T13_lamp_dies": "perf_d", "T14_dot_sees": "perf_d", "T17_fogged": "perf_d", "T18_stand": "perf_d", "T19_quiet": "perf_d"}
def _perf(shot):
    def act(T): import importlib; return getattr(importlib.import_module(PERF[shot]), "act_" + shot)(T)
    return act
for _d in TRAILER:
    if _d["name"] in PERF: _d["act"] = _perf(_d["name"])
def perf_fx(c, d, T):
    import importlib; f = getattr(importlib.import_module(PERF[d["name"]]), "fx_" + d["name"], None) if d["name"] in PERF else None
    if f: f(c, T)
def frames(d): return 1 + int(round(d["t0"] * FPS)), int(round(d["t1"] * FPS))
def cast_of(acts):
    hum = [n for n in ("Jack", "William", "Emma") if n in acts]; return hum, [n for n in acts if n not in hum]
def aim(o, pos, tgt, prev=None): o.location = pos; q = (Vector(tgt) - Vector(pos)).to_track_quat("-Z", "Y"); o.rotation_euler = q.to_euler("XYZ", prev) if prev else q.to_euler("XYZ")
def stage(c):
    ST = c.ST = ga.Stage(c.S, c.HUM, c.GIM); ST.resolve = lambda *a: None; ST._camera = lambda *a: None; os.environ["GK_DIRECT"] = "0"
    ST.step = 1; ST.c = c; return ST                              # characters are keyed on every frame; hooks reach the set through stage.c.H
def camera(c, name, O, keys, f0, f1, focus, fstop):
    """One camera per shot. The move is two eased keys, 12 frames outside the cut on each side, so there is half a second of handle."""
    import bpy
    cd = bpy.data.cameras.new("Cam_" + name); o = bpy.data.objects.new("Cam_" + name, cd); c.cams.objects.link(o); o.rotation_mode = "XYZ"; cd.sensor_fit = "HORIZONTAL"; cd.sensor_width = 36.0; cd.clip_start = 0.03; cd.clip_end = 450; prev = None; O = Vector(O)
    for (p, q, ln), f in zip(keys, (f0 - 12, f1 + 12)):
        aim(o, O + Vector(p), O + Vector(q), prev); prev = o.rotation_euler.copy(); cd.lens = ln
        if len(keys) > 1: o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f); cd.keyframe_insert("lens", frame=f)
    if focus: e = bpy.data.objects.new("Focus_" + name, None); e.empty_display_size = 0.1; c.cams.objects.link(e); e.location = O + Vector(focus); cd.dof.use_dof = True; cd.dof.focus_object = e; cd.dof.aperture_fstop = fstop
    return o
def gather(c, key, O, before):
    """Everything a set-up just made: move it to O and into collection SET_<key>."""
    import bpy
    new = [o for o in bpy.data.objects if o not in before]; e = bpy.data.objects.new("ROOT_" + key, None); c.S.collection.objects.link(e)
    for o in new:
        if o.parent is None: o.parent = e
    e.location = O; gs.collect(key, e); return new

def build(name):
    """Concept still: its own small scene."""
    import bpy
    d = STILLS[name]; c = start(); c.HUM, c.GIM = {}, {}; c.S.name = name; c.cams = bpy.data.collections.new("CAM_" + name); c.S.collection.children.link(c.cams); d["set"](c); acts = d["act"](d["secs"]); hum, gm = cast_of(acts)
    if hum: humans(c, hum)
    if gm: gims(c, gm)
    ST = stage(c); ST.O = Vector((0, 0, 0)); ST.shot(name, d["secs"], [], acts, d["look"]); ST.finish(); t, p, q, ln = d["cam"][0]
    cam = camera(c, name, (0, 0, 0), [(p, q, ln)], 1, 1, d["focus"], d["f"]); dome(c, cam); c.S.timeline_markers[name].camera = cam; c.S.camera = cam; bpy.data.objects.remove(c.cam)
    c.S.frame_start = c.S.frame_end = d["frame"]; c.S.frame_set(d["frame"]); return c
def dome(c, cam):
    d = c.S.objects["SkyDome"]
    for k in list(d.constraints): d.constraints.remove(k)
    d.location = cam.location
def build_timeline(only=None):
    """The 52 s timeline (or just the shots named in `only`, at their real frames)."""
    import bpy
    c = start(); S = c.S; S.name = "Trailer"; c.HUM, c.GIM = {}, {}; c.cams = bpy.data.collections.new("CAMERAS"); S.collection.children.link(c.cams); rows = [d for d in TRAILER if not only or d["name"] in only]; only = None if len(rows) == len(TRAILER) else only; org, hand, made = {}, {}, {}
    for i, k in enumerate(SETUPS):
        if not any(d["setup"] == k for d in rows): continue
        t = time.time(); before = set(bpy.data.objects); SETUPS[k](c); org[k] = (1000.0 * (i + 1), 0.0, 0.0); made[k] = gather(c, k, org[k], before); hand[k] = c.H; print("set", k, len(made[k]), "%.1f s" % (time.time() - t), flush=True)
    acts = {d["name"]: (d["act"](d["t1"] - d["t0"]) if d["act"] else {}) for d in rows}; hum, gm = [], []
    for a in acts.values():
        h, g = cast_of(a); hum += [n for n in h if n not in hum]; gm += [n for n in g if n not in gm]
    before = set(bpy.data.objects)
    if hum: humans(c, hum)
    if gm: gims(c, gm)
    cc = bpy.data.collections.new("CHARACTERS"); S.collection.children.link(cc)
    for o in [o for o in bpy.data.objects if o not in before]:
        for u in list(o.users_collection): u.objects.unlink(o)
        cc.objects.link(o)
    print("cast", hum, gm, flush=True); ST = stage(c); sky = S.objects["SkyDome"]
    for k in list(sky.constraints): sky.constraints.remove(k)
    for d in rows:
        f0, f1 = frames(d); O = org[d["setup"]]; c.H = hand[d["setup"]]; c.new = made[d["setup"]]; ST.f = c.f0 = f0; ST.O = Vector(O); gs.show_set(d["setup"], f0); ST.shot(d["name"], (f1 - f0 + 1) / FPS, [], acts[d["name"]], d["look"])
        for f in (f0, f1): key(sky, "location", f, tuple(Vector(O) + Vector(d["cam"][0][0]))); key(sky, "hide_render", f, False)
        if d["fx"]: d["fx"](c, (f1 - f0) / FPS)
        perf_fx(c, d, d["t1"] - d["t0"])
    last = frames(rows[-1])[1]
    if last < END:                                               # title card space: nothing on screen
        ST.f = last + 1; ST.O = Vector((0, 0, 0)); ST.shot("TITLE_CARD", (END - last) / FPS, [], {}, "black"); gs.show_set(None, last + 1); key(sky, "hide_render", last + 1, True)
    ST.finish(); gs.finish_sets(); m = S.timeline_markers
    import gk_life; gk_life.hold_cuts(ST)                        # nothing on a character interpolates across a cut
    for d in rows: f0, f1 = frames(d); m[d["name"]].camera = camera(c, d["name"], org[d["setup"]], d["cam"], f0, f1, d["focus"], d["f"])
    if last < END: m["TITLE_CARD"].camera = camera(c, "TITLE_CARD", (0, 0, 0), [((0, -5, 1), (0, 0, 1), 35)], last + 1, END, None, 8.0)
    bpy.data.objects.remove(c.cam); S.frame_start = 1 if not only else frames(rows[0])[0]; S.frame_end = END if not only else frames(rows[-1])[1]; S.frame_set(S.frame_start); S.camera = m[rows[0]["name"]].camera
    r = S.render; r.image_settings.file_format = "FFMPEG"; r.ffmpeg.format = "MPEG4"; r.ffmpeg.codec = "H264"; r.ffmpeg.constant_rate_factor = "HIGH"; r.ffmpeg.audio_codec = "NONE"; r.filepath = "//gimkit_trailer_"; r.use_motion_blur = True; r.motion_blur_shutter = 0.5; return c
def test(c, path, f, width=512, spp=8):
    import bpy
    S = c.S; r = S.render; old = (r.resolution_x, r.resolution_y, S.cycles.samples, r.filepath, r.image_settings.file_format, r.use_motion_blur); r.resolution_x = width; r.resolution_y = int(round(width * 858 / 2048 / 2)) * 2; S.cycles.samples = spp; r.use_motion_blur = False
    r.image_settings.file_format = "JPEG"; r.filepath = os.path.abspath(path); S.frame_set(f); t = time.time(); bpy.ops.render.render(write_still=True); print("TEST", os.path.basename(path), "frame", f, "%.1f s" % (time.time() - t), flush=True)
    r.resolution_x, r.resolution_y, S.cycles.samples, r.filepath, r.image_settings.file_format, r.use_motion_blur = old
if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] == "--list":
        for d in TRAILER: f0, f1 = frames(d); print("%-16s %5d-%-5d %4.1f-%4.1f s  %-7s %s mm  %s" % (d["name"], f0, f1, d["t0"], d["t1"], d["setup"], "-".join(str(x) for x in dict.fromkeys(k[2] for k in d["cam"])), d["note"]))
        print("TITLE_CARD        1038-1248  43.2-52.0 s  (black)"); print(*STILLS); sys.exit()
    import bpy
    names = a[0].split(","); one = names[0] in STILLS; c = build(names[0]) if one else build_timeline(names)
    if "--test" in a:
        i = a.index("--test"); fs = [int(x) for x in a[i + 1:] if x.isdigit()]
        for n in names:
            for f in (fs or [c.S.frame_start if one else sum(frames(next(d for d in TRAILER if d["name"] == n))) // 2]): test(c, a[1].replace(".blend", "") + "_%s_%04d.jpg" % (n, f), f)
    else: bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a[1]), compress=True); print("SAVED", a[1])
