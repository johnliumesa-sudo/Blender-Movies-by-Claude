"""Episode 1 classroom acting (class_start, class_play): hand-authored, per-student beats.

Why a separate module: the shared crowd helper (gk_life.crowd) picks from a small set of seated poses that are
too small to read in a medium shot, so the class still looked like one body. Here every student has a written
part (who they are, what they do, on their own beat), built on a few bigger seated poses that are added to the
pose table for this episode only (install() wraps gk_anim.pose; nothing shared is edited on disk).

ep1.py uses:
    import ep1_class as ec; ec.install()
    ec.class_start(A, ...) / ec.class_play(A, ...)   # adds beats to the Acts
    ec.dof(...), ec.rig(...)                         # per-shot depth of field and light rig, keyed only inside the shot
"""
import math, random
import bpy
import gk_anim as ga, gk_life as life

# ------------------------------------------------------------------ bigger seated poses (episode 1 only)
_base_pose = ga.pose
def _sit(t):
    return _base_pose("sit", t)
def pose(name, t, ph=0.0, ty=1.0):
    s = math.sin
    if name == "sit_stretch":                    # big yawn: both arms overhead, lean back, jaw open
        p = _sit(t); p["UpperArm_L"] = (0.25, 0, 1.05); p["UpperArm_R"] = (0.25, 0, -1.05); p["ForeArm_L"] = (0, -0.55, 0); p["ForeArm_R"] = (0, 0.55, 0)
        p["Spine"] = (0.16, 0, 0.02 * s(t * 1.3)); p["Chest"] = (0.06, 0, 0); p["Head"] = (0.28, 0, 0.05); p["Jaw"] = (-0.45, 0, 0); return p
    if name == "sit_knuckles":                   # hands clasped in front of the chest, pushed out, little cracks
        k = 0.5 + 0.5 * s(t * 7.0); p = _sit(t)
        p["UpperArm_L"] = (1.15, 0, -0.62); p["UpperArm_R"] = (1.15, 0, 0.62); p["ForeArm_L"] = (0, -1.05 - 0.25 * k, 0); p["ForeArm_R"] = (0, 1.05 + 0.25 * k, 0)
        p["Spine"] = (-0.05, 0, 0); p["Chest"] = (0.04 * k, 0, 0); p["Head"] = (0.1, 0, -0.06); return p
    if name == "sit_search":                     # leaning out of the chair, looking under the desk for a charger
        p = _sit(t); p["Spine"] = (-0.32, 0.18, 0.28 + 0.03 * s(t * 2.1)); p["Chest"] = (-0.1, 0.1, 0.1); p["Head"] = (-0.32, 0.12 * s(t * 1.7), 0.18)
        p["UpperArm_R"] = (0.85, 0, 0.55); p["ForeArm_R"] = (0, 0.35 + 0.2 * s(t * 3.3), 0); p["UpperArm_L"] = (0.55, 0, -1.2); p["ForeArm_L"] = (0, -1.4, 0); return p
    if name == "sit_raise_hi":                   # eager hand high, body pulled up and to the side
        p = _sit(t); p["UpperArm_R"] = (0.12, 0, -1.38 - 0.05 * s(t * 3.0)); p["ForeArm_R"] = (0, 0.1 + 0.12 * s(t * 6.5), 0)
        p["UpperArm_L"] = (0.6, 0, -1.15); p["ForeArm_L"] = (0, -1.5, 0); p["Spine"] = (0.04, 0, -0.14); p["Chest"] = (0, 0, -0.06); p["Head"] = (0.14, 0, 0.06); p["lift"] = -0.39; return p
    if name == "sit_lid":                        # tilting the laptop lid so nobody can see: both hands on it, hunched
        p = _sit(t); p["UpperArm_L"] = (0.95, 0, -0.95); p["UpperArm_R"] = (0.95, 0, 0.95); p["ForeArm_L"] = (0, -0.95, 0); p["ForeArm_R"] = (0, 0.95, 0)
        p["Spine"] = (-0.18, 0.08, 0); p["Chest"] = (-0.05, 0.08, 0); p["Head"] = (-0.12, -0.1, 0.04); return p
    if name == "sit_asleep":                     # head on folded arms on the desk, slow breathing
        b = s(t * 1.2); p = _sit(t); p["UpperArm_L"] = (1.05, 0, -0.85); p["UpperArm_R"] = (1.05, 0, 0.85); p["ForeArm_L"] = (0, -2.15, 0); p["ForeArm_R"] = (0, 2.15, 0)
        p["Spine"] = (-0.48 + 0.02 * b, 0, 0); p["Chest"] = (-0.12, 0, 0); p["Head"] = (-0.42, 0, 0.18); return p
    if name in ("sit_turn_L", "sit_turn_R"):     # twisted round to talk to someone behind, one arm over the chair back
        d = 1 if name.endswith("L") else -1; p = _sit(t)
        p["Spine"] = (0.04, 0.32 * d, 0); p["Chest"] = (0, 0.36 * d, 0); p["Head"] = (0.04, 0.38 * d, 0.04 * s(t * 2.0))
        sd = "L" if d > 0 else "R"; sg = -1 if d > 0 else 1
        p["UpperArm_" + sd] = (-0.45, 0, 0.95 * sg * -1); p["ForeArm_" + sd] = (0, 0.9 * sg * -1, 0); return p
    if name == "sit_double":                     # two fists pumping, alternating, bouncing in the chair
        k = s(t * 9.0); p = _sit(t); p["UpperArm_L"] = (0.6 + 0.25 * k, 0, -0.55); p["UpperArm_R"] = (0.6 - 0.25 * k, 0, 0.55)
        p["ForeArm_L"] = (0, -2.0, 0); p["ForeArm_R"] = (0, 2.0, 0); p["Spine"] = (0.08, 0.06 * k, 0); p["Head"] = (0.16, 0.04 * k, 0); p["lift"] = -0.40 + 0.015 * abs(k); return p
    if name == "sit_point_board":                # points at the board / a screen, other hand on the desk
        p = _sit(t); p["UpperArm_R"] = (1.35, 0, 0.25); p["ForeArm_R"] = (0, 0.15, 0); p["Spine"] = (-0.08, 0, 0); p["Head"] = (0.12, 0, 0); return p
    if name == "sit_arms_folded":                # skeptical: slid down and leaned back, hands dropped in the lap, chin tucked
        p = _sit(t); p["UpperArm_L"] = (0.22, 0, -1.25); p["UpperArm_R"] = (0.22, 0, 1.25); p["ForeArm_L"] = (0, -0.95, 0); p["ForeArm_R"] = (0, 0.95, 0)
        p["Spine"] = (0.16, 0, 0); p["Chest"] = (0.04, 0, 0); p["Head"] = (-0.1, 0, 0.1); p["lift"] = -0.44; return p
    return _base_pose(name, t, ph, ty)

_done = False
def install():
    global _done
    if _done: return
    _done = True; ga.pose = pose
    # (no mirroring of the new poses: mirrored values twisted the wrists of left-handers)
    life.ACTIVE.update({"sit_raise_hi": 0.45, "sit_double": 0.6})
    life.FACE.update({"sit_stretch": ("happy", 0.0), "sit_knuckles": ("angry", 0.45), "sit_search": ("sad", 0.35), "sit_raise_hi": ("happy", 0.9),
                      "sit_lid": ("happy", 0.25), "sit_double": ("happy", 1.0), "sit_point_board": ("surprised", 0.5), "sit_arms_folded": ("angry", 0.3),
                      "sit_turn_L": ("happy", 0.6), "sit_turn_R": ("happy", 0.6)})

# ------------------------------------------------------------------ beats
def J(name, salt, lo, hi):
    """small, stable per-student jitter so a retake of the script never lines two students up again"""
    return random.Random(life.seed(name + "|" + str(salt))).uniform(lo, hi)
def beat(a, n, seq):
    """seq: [(t, pose)] with a per-student jitter of a few frames on every key"""
    for i, (t, nm) in enumerate(seq): a.pose(max(0.05, t + J(n, i, -0.12, 0.12)), nm)

# Cast for the v3 beats (the models are generic students; names are only for the notes):
#   Student7 = Noor (competitive: cracks her knuckles), Student6 = Gus (yawns, later asleep),
#   Student3 = the one still hunting a charger, Student1 = eager hand-raiser, Student2 = chatty (turns round),
#   Student4 = keen fist-pumper, Student5 = skeptic (arms folded), Student8 = quiet (reads the board, slow to start).
def class_start(A, TEACH, BOARD):
    S = "sit"
    L = A
    # 0-4.1  "Laptops open, everyone. Today's review is a Gimkit game."   wide: the room settles in, everybody different
    beat(L["Student3"], "S3a", [(0.3, "sit_search"), (2.6, S), (3.2, "sit_search"), (5.6, "sit_lean"), (6.6, "sit_search"), (8.4, S), (15.2, "sit_lean"), (19.9, "type")])
    L["Student3"].look(5.4, 6.4, 0.6)                                          # asks a neighbour if they have one
    beat(L["Student6"], "S6a", [(1.1, "sit_stretch"), (3.0, S), (5.2, "sit_chin"), (9.0, "sit_back"), (14.8, S), (18.9, "sit_chin"), (20.6, "type")])
    beat(L["Student2"], "S2a", [(0.2, "sit_turn_R"), (3.4, S), (4.8, "sit_double"), (6.1, S), (7.6, "sit_turn_R"), (9.2, S), (15.0, "sit_lean"), (17.6, "type")])
    beat(L["Student1"], "S1a", [(0.6, "sit_lean"), (2.2, S), (4.55, "sit_raise_hi"), (6.3, S), (8.1, "sit_raise_hi"), (9.4, S), (14.4, "sit_lean"), (17.45, "type")])
    beat(L["Student4"], "S4a", [(1.6, "sit_lean"), (3.5, S), (4.9, "sit_fist"), (6.0, "sit_lean"), (7.4, S), (14.7, "sit_lean"), (17.8, "type")])
    beat(L["Student7"], "S7a", [(0.9, S), (4.4, "sit_point_board"), (5.4, "sit_knuckles"), (7.0, S), (7.6, "sit_lean"), (10.0, S), (14.2, "sit_knuckles"), (16.0, "sit_lean"), (17.55, "type")])
    beat(L["Student5"], "S5a", [(0.4, "sit_arms_folded"), (5.6, "sit_back"), (7.3, "sit_arms_folded"), (16.1, S), (18.3, "type")])
    L["Student5"].look(4.9, 6.0, 0.7)                                          # glances at the fuss next to him, unimpressed
    beat(L["Student8"], "S8a", [(1.9, "sit_lean"), (4.0, S), (5.9, "sit_whisper_L"), (7.0, S), (8.0, "sit_chin"), (11.0, S), (16.4, "sit_lean"), (19.2, "type")])
    beat(L["Emma"], "Ema", [(0.7, "sit_lean"), (2.4, S), (5.0, "sit_lid"), (6.9, S), (14.5, "sit_lean"), (17.7, "sit_lid"), (18.6, "type")])
    # Jack, William, Tyler keep their written parts in ep1.py; the class reacts to Jack's 'snack time' line at 10 s
    for n, dy in (("Student4", 0.7), ("Student2", -0.8), ("Student8", -0.6)):
        L[n].look(10.3 + J(n, "jk", 0.0, 0.6), 11.6 + J(n, "jk2", 0.0, 0.8), dy)

def class_play(A, BOARD):
    """Over the typing bed, each student plays the game their own way."""
    S = "type"; L = A
    beat(L["Student6"], "S6p", [(0.4, "type"), (3.0, "sit_chin"), (6.5, "sit_asleep")])                  # Gus nods off and stays asleep
    beat(L["Student7"], "S7p", [(1.2, "type"), (5.4, "sit_double"), (6.6, "type"), (12.2, "sit_startle"), (13.4, "sit_point_board"), (14.6, "sit_knuckles"), (16.2, "type"), (21.0, "sit_lean"), (23.3, "type")])
    beat(L["Student3"], "S3p", [(0.3, "sit_lean"), (4.0, "type"), (9.5, "sit_search"), (11.0, "type"), (19.3, "sit_turn_L"), (21.0, "type")])
    beat(L["Student1"], "S1p", [(0.8, "type"), (6.2, "sit_fist"), (7.2, "type"), (16.6, "sit_lean"), (18.0, "type"), (19.4, "sit_whisper_R"), (20.8, "type"), (24.5, "sit_raise_hi"), (25.8, "type")])
    beat(L["Student2"], "S2p", [(0.6, "type"), (3.6, "sit_turn_R"), (5.1, "type"), (12.8, "sit_back"), (14.4, "type"), (19.6, "sit_turn_R"), (21.6, "type")])
    beat(L["Student4"], "S4p", [(1.6, "sit_lean"), (4.4, "type"), (9.8, "sit_double"), (11.0, "type"), (19.7, "sit_whisper_L"), (21.2, "type")])
    beat(L["Student5"], "S5p", [(0.2, "type"), (7.8, "sit_arms_folded"), (10.2, "type"), (17.0, "sit_back"), (19.5, "sit_arms_folded"), (22.4, "type")])
    beat(L["Student8"], "S8p", [(2.4, "type"), (8.6, "sit_lean"), (10.4, "type"), (19.9, "sit_back"), (22.0, "type")])
    for n in ("Student1", "Student2", "Student4", "Student5", "Student8", "Student3"):
        L[n].look(19.3 + J(n, "jk", 0.0, 0.9), 20.6 + J(n, "jk2", 0.2, 1.4), J(n, "dy", -0.8, 0.8))     # Jack's outburst turns heads, each on its own frame

# ------------------------------------------------------------------ camera depth of field and a shot light rig, keyed only inside the shot
def _k(o, path, f, v): setattr(o, path, v); o.keyframe_insert(path, frame=max(1, f))
def dof(cam, f0, f1, holds):
    """holds: [(fa, fb, focus distance m, f-stop or None)]  (None = no DOF in that hold)"""
    d = cam.data.dof
    for f in (f0 - 1, f1 + 1): _k(d, "use_dof", f, False)
    for fa, fb, dist, fs in holds:
        for f in (fa, fb):
            _k(d, "use_dof", f, fs is not None)
            if fs is not None: _k(d, "focus_distance", f, dist); _k(d, "aperture_fstop", f, fs)
    fc = cam.data.animation_data.action.fcurves if cam.data.animation_data and cam.data.animation_data.action else []
    for c in fc:
        if c.data_path.startswith("dof."):
            for kp in c.keyframe_points: kp.interpolation = "CONSTANT"
_RIG = {}
def rig(S, origin, f0, f1, key=900.0, fill=120.0, rim=400.0):
    """warm window key from the east windows, a cool bounce fill from the board side, a warm rim from behind the class"""
    O = origin
    if not _RIG:
        def area(name, loc, rot, size, col):
            ld = bpy.data.lights.new(name, "AREA"); ld.shape = "RECTANGLE"; ld.size = size[0]; ld.size_y = size[1]; ld.color = col
            o = bpy.data.objects.new(name, ld); S.collection.objects.link(o); o.location = loc; o.rotation_euler = rot; ld.energy = 0.0; ld.keyframe_insert("energy", frame=1); return o
        _RIG["key"] = area("Ep1ClassKey", (O[0] + 9.6, O[1] + 3.8, O[2] + 2.3), (0, math.radians(72), 0), (1.5, 6.0), (1.0, 0.9, 0.76))
        _RIG["fill"] = area("Ep1ClassFill", (O[0] + 4.8, O[1] + 7.7, O[2] + 2.6), (math.radians(-60), 0, 0), (5.0, 1.0), (0.78, 0.86, 1.0))
        _RIG["rim"] = area("Ep1ClassRim", (O[0] + 5.0, O[1] + 0.25, O[2] + 2.8), (math.radians(55), 0, 0), (7.0, 0.6), (1.0, 0.86, 0.68))
    for k, e in (("key", key), ("fill", fill), ("rim", rim)):
        ld = _RIG[k].data
        for f, v in ((f0 - 1, 0.0), (f0, e), (f1, e), (f1 + 1, 0.0)): ld.energy = v; ld.keyframe_insert("energy", frame=max(1, f))

# ------------------------------------------------------------------ pass 2 (Nightshade, 24 Dec): bigger crowd reactions, key strikes, a looser point
AMP = 1.3                                        # seated reactions push 30 % further from the rest pose so they read in a medium / wide
_NOAMP = {"sit", "type", "sit_asleep", "sit_search"}
_LEGS = ("Thigh_L", "Thigh_R", "Shin_L", "Shin_R", "Foot_L", "Foot_R")
_pose1 = pose
def pose2(name, t, ph=0.0, ty=1.0):
    s = math.sin
    if name == "type":                           # alternating, uneven key strikes: a quick drop onto the keys and a lift
        p = _base_pose("type", t, ph, 0.0)
        sL = max(0.0, s(t * 15.0)) ** 4; sR = max(0.0, s(t * 15.0 * 1.13 + 2.2)) ** 4; k = ty
        p["ForeArm_L"] = (p["ForeArm_L"][0], p["ForeArm_L"][1] + 0.26 * (sL - 0.35) * k, 0); p["ForeArm_R"] = (p["ForeArm_R"][0], p["ForeArm_R"][1] - 0.26 * (sR - 0.35) * k, 0)
        p["UpperArm_L"] = (p["UpperArm_L"][0] + 0.06 * sL * k, 0, p["UpperArm_L"][2]); p["UpperArm_R"] = (p["UpperArm_R"][0] + 0.06 * sR * k, 0, p["UpperArm_R"][2])
        p["Head"] = (p["Head"][0] + 0.025 * (sL + sR) * k, 0, 0); return p
    if name == "point":                          # elbow broken, shoulder and chest turn into it
        p = _base_pose("stand", t); p["UpperArm_R"] = (0.25, 1.22, 0.18); p["ForeArm_R"] = (0, 0.38, 0); p["Chest"] = (0, 0.16, 0); p["Spine"] = (0, 0.05, 0); p["Head"] = (0.04, 0.08, 0)
        p["UpperArm_L"] = (0.15, 0, -1.2); p["ForeArm_L"] = (0, -0.45, 0); return p
    if name in ("sit_back", "sit_chin_free"):    # the shared sit_back bends the forearms straight up (a floating open hand): lean back, hands in the lap instead
        p = _pose1("sit_arms_folded", t, ph, ty); p["Spine"] = (0.13, 0, 0); p["Head"] = (-0.02, 0, 0.04)
    else: p = _pose1(name, t, ph, ty)
    if name.startswith("sit_") and name not in _NOAMP:
        r = _base_pose("sit", t)
        for b, v in list(p.items()):
            if b in _LEGS or b == "lift" or not isinstance(v, tuple) or b not in r: continue
            p[b] = tuple(r[b][i] + (v[i] - r[b][i]) * AMP for i in range(3))
    return p
SHIN = -1.2; FOOT = 0.6; SEAT_LIFT = 0.27    # kids sat with their hips far below the chair seat (feet 15-18 cm under the floor): raise the seated hips onto the seat, shins a little forward
_pose2a = pose2
def pose3(name, t, ph=0.0, ty=1.0):
    p = _pose2a(name, t, ph, ty)
    if name == "type" or name.startswith("sit"):
        for sd in "LR":
            sh = p["Shin_" + sd]; fo = p["Foot_" + sd]; p["Shin_" + sd] = (SHIN, sh[1], sh[2]); p["Foot_" + sd] = (fo[0] + FOOT, fo[1], fo[2])
        p["lift"] = p["lift"] + SEAT_LIFT
    return p
def install2():
    install(); ga.pose = pose3

def expo(S, f0, f1, v):
    """scene exposure keyed only inside one shot (constant keys; 0 outside)"""
    vs = S.view_settings
    for f, x in ((f0 - 1, 0.0), (f0, v), (f1, v), (f1 + 1, 0.0)): vs.exposure = x; S.keyframe_insert('view_settings.exposure', frame=max(1, f))
    for c in S.animation_data.action.fcurves:
        if c.data_path == "view_settings.exposure":
            for kp in c.keyframe_points: kp.interpolation = "CONSTANT"

def portal_swirl(o, f0, f1):
    """the portal disc: a blue / cyan spiral that turns, instead of a flat white glow (keeps the Principled node, so glowk still drives strength)"""
    m = o.data.materials[0]
    if not o.get("swirl"):
        if not o.get("own"): m = m.copy(); o.data.materials[0] = m; o["own"] = 1
        o["swirl"] = 1
        nt = m.node_tree; N = nt.nodes; L = nt.links; b = N["Principled BSDF"]
        tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sep.inputs[0])
        ang = N.new("ShaderNodeMath"); ang.operation = "ARCTAN2"; L.new(sep.outputs[1], ang.inputs[0]); L.new(sep.outputs[0], ang.inputs[1])
        ln = N.new("ShaderNodeVectorMath"); ln.operation = "LENGTH"; L.new(tc.outputs["Object"], ln.inputs[0])
        tw = N.new("ShaderNodeMath"); tw.operation = "MULTIPLY_ADD"; L.new(ln.outputs["Value"], tw.inputs[0]); tw.inputs[1].default_value = 9.0; L.new(ang.outputs[0], tw.inputs[2])
        ph = N.new("ShaderNodeMath"); ph.operation = "ADD"; ph.name = "swirl_phase"; L.new(tw.outputs[0], ph.inputs[0])
        sn = N.new("ShaderNodeMath"); sn.operation = "SINE"; L.new(ph.outputs[0], sn.inputs[0])
        nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.0; L.new(tc.outputs["Object"], nz.inputs["Vector"])
        mx = N.new("ShaderNodeMath"); mx.operation = "MULTIPLY_ADD"; L.new(sn.outputs[0], mx.inputs[0]); mx.inputs[1].default_value = 0.35; L.new(nz.outputs["Fac"], mx.inputs[2])
        rad = N.new("ShaderNodeMath"); rad.operation = "SUBTRACT"; L.new(mx.outputs[0], rad.inputs[0]); L.new(ln.outputs["Value"], rad.inputs[1])   # brighter, whiter core
        cr = N.new("ShaderNodeValToRGB"); L.new(rad.outputs[0], cr.inputs[0]); e = cr.color_ramp.elements
        e[0].position = 0.0; e[0].color = (0.02, 0.06, 0.45, 1); e[1].position = 0.75; e[1].color = (0.85, 1.0, 1.0, 1)
        mid = e.new(0.4); mid.color = (0.05, 0.75, 1.0, 1)
        L.new(cr.outputs["Color"], b.inputs["Base Color"]); L.new(cr.outputs["Color"], b.inputs["Emission Color"])
    ph = m.node_tree.nodes["swirl_phase"].inputs[1]
    for f in (f0, f1): ph.default_value = -0.35 * (f - 1); ph.keyframe_insert("default_value", frame=f)
    fc = m.node_tree.animation_data.action.fcurves
    for c in fc:
        if "swirl_phase" in c.data_path:
            for kp in c.keyframe_points: kp.interpolation = "LINEAR"


def reach_ik(arm, bone, target, f_in, f_hold, f_out, f_end, lift=0.03):
    """Aim a reach at a real object: an IK constraint (chain 2: forearm + upper arm) on `bone`, its target an empty on
    `target`'s top, influence keyed 0 -> 1 (hand arrives), held, -> 0 (recoil). The keyed pose still drives everything else."""
    import bpy
    from mathutils import Vector
    e = bpy.data.objects.new("ReachTarget_" + arm.name, None); bpy.context.scene.collection.objects.link(e)
    w = target.matrix_world; bb = [w @ Vector(c) for c in target.bound_box]
    e.location = (sum(v.x for v in bb) / 8, sum(v.y for v in bb) / 8, max(v.z for v in bb) + lift)
    pb = arm.pose.bones[bone]; c = pb.constraints.new("IK"); c.name = "ReachIK"; c.target = e; c.chain_count = 2; c.use_tail = True
    for f, v in ((1, 0.0), (f_in, 0.0), (f_hold, 1.0), (f_out, 1.0), (f_end, 0.0)): c.influence = v; c.keyframe_insert("influence", frame=f)
    return e
