"""Trailer performances, group A: T01_school .. T06_faces (school, hall, lab, ring).
One act_<shot>(T) per shot returns {actor: Act}; T is the shot length in seconds and positions are set-local.
fx_<shot>(c, T) runs after the shot is keyed (c.H = the set's handles, c.HUM = the cast, c.ST = the stage).

EEVEE note: glowing meshes do not light the scene in EEVEE, so every fx hook adds real lights where the glowing things are
(screens, button, ring, portal), parented to the set so they only exist in that set's shots. Motion blur starts on the frame.
T04: an IK constraint on Jack's right arm follows a fingertip path that is solved per frame, so the index finger really
touches the LINK button and pushes it down."""
import math
import bpy
from mathutils import Vector, Quaternion, Matrix
from gk_anim import Act
import gk_life as life

pi = math.pi; N, E, W, So = pi / 2, 0.0, pi, -pi / 2
FPS = 24
DEBUG = 0
env, bell, ease, spring = life.env, life.bell, life.ease, life.spring


def add(P, b, dp=0.0, dy=0.0, dr=0.0):
    v = P[b]; P[b] = (v[0] + dp, v[1] + dy, v[2] + dr)


def smooth(q): q = max(0.0, min(1.0, q)); return q * q * q * (q * (6 * q - 15) + 10)


# ------------------------------------------------------------------ shared fx helpers
def set_root(c):
    o = c.H["button"] if "button" in c.H else next(iter(v for v in c.H.values() if hasattr(v, "parent")))
    while o.parent: o = o.parent
    return o


def rig_light(c, kind, loc, tgt, energy, col, size=0.3, spot=70, name="PerfA", shadow=True):
    """A light in set-local coords, parented to the set root so it is only in this set's shots."""
    d = bpy.data.lights.new(name, kind); d.energy = energy; d.color = col
    if kind == "AREA": d.size = size
    else: d.shadow_soft_size = size
    if kind == "SPOT": d.spot_size = math.radians(spot); d.spot_blend = 0.8
    d.use_shadow = shadow
    o = bpy.data.objects.new(name, d); c.S.collection.objects.link(o); R = set_root(c); o.parent = R
    o.location = Vector(loc)
    if tgt is not None: o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    o.visible_camera = False; o.visible_diffuse = True
    return o


def keyv(o, path, f, v): setattr(o, path, v); o.keyframe_insert(path, frame=f)


def blur(c): c.S.render.motion_blur_position = "START"


def emis_input(o):
    return o.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]


# ================================================================== T01_school: three kids walk to school, each at their own pace
def act_T01_school(T):
    J = Act(-0.45, -9.6, N).go(0, T, -0.25, -5.5, "walk").look(1.2, 2.6, -0.45, 0.05).look(3.0, T, 0.25, 0.1)
    Wl = Act(0.65, -10.8, N).go(0, T, 0.75, -6.6, "walk").look(0.6, 2.2, 0.35, -0.05)
    Em = Act(1.75, -8.5, N).go(0, T, 2.25, -4.6, "walk").look(2.0, 3.6, 0.5, 0.0)
    def bag(P, t, k):                                             # William hitches his backpack strap; Jack swings a bit loose
        e = bell(t, 1.4, 2.3); add(P, "UpperArm_R", 0.6 * e, 0, -0.4 * e); add(P, "ForeArm_R", 0, 1.3 * e, 0); add(P, "Chest", 0, 0, 0.04 * e)
    Wl.do(bag)
    return {"Jack": J, "William": Wl, "Emma": Em}


# ================================================================== T02_lab_door: Jack's hand to the keypad; William checks behind
def act_T02_lab_door(T):
    J = Act(25.0, 3.2, N - 0.1, "stand").calm(0.4)
    def keypad(P, t, k):                                          # weight onto the front foot as he reaches; a flinch when it beeps
        r = env(t, 0.35, T + 1, 0.55, 0.3, shaped=True); add(P, "Chest", 0, 0.1 * r, 0); add(P, "Spine", -0.05 * r, 0, -0.04 * r)
        fl = spring(t, 3.25, 1.0, 10, 5); add(P, "Spine", 0.03 * fl, 0, 0); add(P, "Head", 0.06 * fl, 0, 0)
    def wait(P, t, k):                                            # after the code: he waits, glances back down the hall, nearly re-taps
        g = env(t, 2.35, 2.85, 0.15, 0.2, shaped=True); add(P, "Chest", 0, -0.25 * g, 0); add(P, "Spine", 0, -0.1 * g, 0)
        sh = bell(t, 2.9, 3.4); P["lift"] -= 0.01 * sh; add(P, "Thigh_L", 0.06 * sh, 0, 0)            # a shift of weight from foot to foot
    J.do(keypad).do(wait).look(0.2, 2.3, 0.3, 0.25).look(2.35, 2.85, -1.1, 0.05).look(2.9, 3.2, 0.3, 0.25).look(3.2, T, -0.9, 0.1)
    Em = Act(23.1, 2.62, 0.35, "stand").look(0.0, 1.5, 0.3).look(1.55, 2.4, -1.0, 0.05).look(2.45, 2.75, 0.5, 0.15).look(2.8, 3.1, -1.0, 0.05).look(3.3, T, 0.35, 0.1).calm(1.0)
    Wl = Act(25.75, 2.4, W - 0.25, "stand").look(0.2, 0.9, 0.2).look(1.4, 2.9, 1.3, 0.05).look(3.1, T, 0.15).calm(0.7)
    def check(P, t, k):                                           # a quick shoulder check: the chest twists with the head, weight shifts
        e = env(t, 1.35, 3.0, 0.4, 0.5, shaped=True); d = bell(t, 1.15, 1.55); add(P, "Chest", 0.05 * e, 0.7 * e, 0); add(P, "Spine", 0.06 * d, 0.35 * e, 0); P["lift"] -= 0.035 * d
        h = env(t, 1.2, 3.0, 0.3, 0.55, shaped=True); add(P, "Hips", 0, 0.25 * h, 0); add(P, "Foot_L", 0, 0.2 * h, 0)   # the hips and the feet lead
        k["root"]["dx"] += 0.06 * e; k["root"]["yaw"] += 0.45 * e                     # a real look back: he turns from the hips, half a step
        add(P, "Thigh_R", 0.25 * bell(t, 1.3, 1.75), 0, 0); add(P, "Shin_R", -0.4 * bell(t, 1.3, 1.75), 0, 0)
        add(P, "UpperArm_L", 0.25 * e, 0, 0.2 * e)                 # arm tense
    def stance(P, t, k):                                          # weight on the right leg, arms in to the body, hands half in his pockets
        add(P, "UpperArm_L", 0.12, 0, -0.18); add(P, "UpperArm_R", 0.12, 0, 0.18); add(P, "ForeArm_L", 0, -0.45, 0); add(P, "ForeArm_R", 0, 0.45, 0)
        sw = 0.05 + 0.015 * math.sin(t * 1.3); add(P, "Hips", 0, 0, sw); add(P, "Spine", 0, 0, -sw * 0.8); add(P, "Thigh_L", 0.06, 0, 0); add(P, "Shin_L", -0.12, 0, 0)
    Wl.do(check).do(stance)
    return {"Jack": J, "Emma": Em, "William": Wl}


KP = lambda i: Vector((24.8 + (i % 3) * 0.05, 3.545 - 0.004, 1.3 - (i // 3) * 0.05))   # keypad keys, set-local (face of the pad)


def kp_path(t):
    """Hand rises from his side to the pad, three taps (5, 1, 9), then hangs near it while he waits for the beep."""
    rest = Vector((24.84, 3.22, 0.76)); seq = [(1.25, KP(4)), (1.6, KP(0)), (1.95, KP(8))]; out = Vector((0, -0.035, 0.01))
    if t < 0.35: return rest
    if t < 1.1: u = smooth((t - 0.35) / 0.75); p = rest.lerp(KP(4) + out * 1.6, u); p.y -= 0.05 * math.sin(pi * u); return p
    prev = KP(4) + out * 1.6
    for i, (tt, key) in enumerate(seq):
        a = tt - 0.15; hov = key + out
        if t < a: return prev.lerp(hov, smooth((t - (a - 0.2)) / 0.2)) if t > a - 0.2 else prev
        if t < tt: return hov.lerp(key, smooth((t - a) / 0.15))
        if t < tt + 0.1: return key.lerp(hov, smooth((t - tt) / 0.1))
        prev = hov
    u = smooth((t - 2.15) / 0.7); p = prev.lerp(rest, u); p.y -= 0.06 * math.sin(pi * u)
    hz = bell(t, 2.95, 3.45); p = p.lerp(KP(4) + out * 3.0, 0.5 * hz); return p        # half a reach back to the pad: did it take?


def fx_T02_lab_door(c, T):
    blur(c)
    rig_light(c, "POINT", (24.85, 3.45, 1.36), None, 6, (1.0, 0.2, 0.15), 0.05, name="A_KeypadGlow")              # the keypad LED lights his face
    rig_light(c, "AREA", (22.6, 1.2, 2.4), (24.6, 3.0, 1.1), 18, (0.45, 0.6, 1.0), 1.2, name="A_MoonKey")         # cool key on the three faces
    rig_light(c, "SPOT", (27.6, 3.3, 2.3), (25.75, 2.4, 1.15), 45, (0.5, 0.65, 1.0), 0.1, 40, name="A_WillRim")     # rim that pulls William off the dark lockers
    finger_ik(c, T, kp_path, Vector((-0.12, 0.35, 0.1)), "T02", "L", ((24.55, 3.15, 0.2), 0.0), t_ref=1.25)


# ================================================================== T03_button_face: fear, temptation, decision
# Jack faces +y. Console screen is to his left and down (yaw +0.25, pitch -0.32); the LINK button to his right (yaw -0.55).
FEAR = {"wide_L": 0.55, "wide_R": 0.55, "brow_sad_L": 0.6, "brow_sad_R": 0.6, "brow_up_L": 0.45, "brow_up_R": 0.5, "frown": 0.3, "mouth_open": 0.12}
TEMPT = {"wide_L": 0.3, "wide_R": 0.35, "brow_up_L": 0.6, "brow_up_R": 0.12, "brow_sad_L": 0.15, "brow_sad_R": 0.05, "smile": 0.3, "mouth_press": 0.5, "squint_R": 0.15}
DECIDE = {"brow_angry_L": 0.75, "brow_angry_R": 0.65, "brow_down_L": 0.3, "brow_down_R": 0.3, "squint_L": 0.35, "squint_R": 0.3, "mouth_press": 0.75, "frown": 0.15}


def act_T03_button_face(T):
    J = Act(4.93, 3.2, N, "stand").calm(0.15, blinks=False)
    J.look(-0.8, 1.25, 0.25, -0.32)                                # reading the screen
    J.eyes(0.62, 0.86, -0.85, -0.02)                              # dart to the button and back
    J.eyes(1.0, 1.1, 0.12, 0.03)                                  # flick back up to the screen text
    J.look(1.12, T + 0.5, -0.5, -0.3)                             # the head follows the eyes to the button: temptation
    J.blink(0.12).blink(0.93).blink(1.76)
    J.expr(0.0, FEAR, 1.0, 0.05).expr(1.15, TEMPT, 1.0, 0.45).expr(1.8, DECIDE, 1.0, 0.28).expr(2.1, dict(DECIDE, squint_L=0.55, squint_R=0.5), 1.0, 0.3)
    BL = (0.12, 0.93, 1.76)
    def lids(d): return 0.6 if -1.5 <= d < -0.5 else 1.0 if -0.5 <= d <= 1.5 else 0.6 if 1.5 < d <= 2.5 else 0.2 if 2.5 < d <= 3.5 else 0.0
    def breathe(P, t, k):                                          # held breath, a swallow, then the in-breath of the decision
        b = max(lids((t - tb) * FPS) for tb in BL)
        if b > 0:                                                 # full, two-sided blinks: the wide-eyed shape gives way to the lids
            k["blink"] = b; w = (0.55 if t < 1.15 else 0.35) * (1 - b); k["face"].update(wide_L=w, wide_R=w)
        tm = env(t, 1.0, 1.95, 0.6, 0.35, shaped=True); add(P, "Neck", -0.035 * tm, 0, 0); add(P, "Head", -0.045 * tm, 0, 0)   # the tempted lean: chin dips toward the button and holds
        sw = bell(t, 0.35, 0.6); add(P, "Head", -0.04 * sw, 0, 0); add(P, "Neck", 0.03 * sw, 0, 0)
        ib = env(t, 1.85, T + 1, 0.35, 0.2, shaped=True); add(P, "Chest", 0.05 * ib, 0, 0); add(P, "Head", -0.07 * ib, 0, 0); P["lift"] += 0.008 * ib
        tr = 0.006 * math.sin(t * 31) * env(t, 0, 1.8, 0.2, 0.3); add(P, "Head", tr, 0, 0.6 * tr)  # a small tremor while scared
        li = env(t, 0.9, T + 1, 1.0, 0.2, shaped=True); add(P, "Spine", -0.07 * li, 0, 0); add(P, "Head", 0, 0, -0.06 * bell(t, 1.1, 2.1))  # leaning in, a tilt of the head
        tl = bell(t, 0.0, 1.1); add(P, "Head", 0, 0.03 * tl, 0.05 * tl)                                    # fear: head tucks and tilts away
        br = math.sin(t * 2.6) * env(t, 2.0, T + 1, 0.2, 0.1); add(P, "Chest", 0.02 * br, 0, 0); P["lift"] += 0.004 * br
    J.do(breathe)
    return {"Jack": J}


def lab_lights(c, T):
    """EEVEE: real lights for the console screen, the LINK button and the old monitors."""
    H = c.H; f0 = c.f0
    rig_light(c, "AREA", (4.80, 3.68, 1.02), (4.93, 3.25, 1.18), 3.2, (0.25, 0.95, 0.85), 0.3, name="A_ScreenFill", shadow=True)
    rig_light(c, "AREA", (5.05, 3.75, 0.82), (4.95, 3.22, 1.15), 0.4, (0.15, 0.75, 1.0), 0.6, name="A_ScreenBounce", shadow=False)
    b = rig_light(c, "POINT", (5.32, 3.62, 1.08), None, 1.2, (1.0, 0.22, 0.15), 0.06, name="A_ButtonGlow")
    for m in H.get("monitors", []):
        p = m.parent.location; rz = m.parent.rotation_euler.z; fwd = Vector((math.sin(rz), -math.cos(rz), 0))
        rig_light(c, "AREA", tuple(Vector(p) + Vector((0, 0, 0.37)) + fwd * 0.3), tuple(Vector(p) + Vector((0, 0, 0.2)) + fwd * 1.5), 2.5, (0.2, 0.9, 0.75), 0.5, name="A_Monitor", shadow=False)
    return b


def fx_T03_button_face(c, T):
    blur(c); lab_lights(c, T); f0 = c.f0; f1 = f0 + int(round(T * FPS)) - 1
    # the wall clock pulled down about 1.5 stops for this shot only: its spot and its self-glow
    def dim(owner, path, k):
        v = getattr(owner, path); v = tuple(v) if hasattr(v, "__len__") else v
        vk = tuple(x * k for x in v[:3]) + v[3:] if isinstance(v, tuple) else v * k
        for f, x in ((f0 - 1, v), (f0, vk), (f1, vk), (f1 + 1, v)): setattr(owner, path, x); owner.keyframe_insert(path, frame=f)
        for fc in owner.id_data.animation_data.action.fcurves:
            for kp in fc.keyframe_points: kp.interpolation = "CONSTANT"
    for o in bpy.data.objects:
        if o.type == "LIGHT" and o.data.type == "SPOT" and abs(o.data.energy - 9) < 0.01 and tuple(round(x, 2) for x in o.data.color) == (1.0, 0.8, 0.55): dim(o.data, "energy", 0.3)
    R = set_root(c); done = set(); cl = Vector((2.79, 0.06, 1.14))
    for o in bpy.data.objects:                                    # the clock face: the emissive disc at the clock's spot on the door wall
        if o.type != "MESH" or min((o.matrix_world.translation - cl).length, (o.matrix_world.translation - R.location - cl).length) > 0.03: continue
        for m in o.data.materials:
            bs = m.node_tree.nodes.get("Principled BSDF") if m and m.node_tree else None
            if bs and m.name not in done and bs.inputs["Emission Strength"].default_value > 0:
                done.add(m.name); dim(bs.inputs["Emission Strength"], "default_value", 0.2); dim(bs.inputs["Base Color"], "default_value", 0.45)
    print("T03 clock dimmed:", sorted(done), flush=True)


# ================================================================== T04_press: the finger comes in, hovers, presses; the button goes down
JX, JY = 4.98, 3.37                                               # Jack stands closer to the console for the reach
BTN = Vector((5.32, 3.75, 0.93))                                  # console plate centre; the button sits at local (0.32, 0, 0.085)
CA, SA = math.cos(0.35), math.sin(0.35)
NRM = Vector((0, -SA, CA))                                        # console plate normal


def btn_top(depth=0.0):
    z = 0.12 - depth; return Vector((5.32, 3.75 - z * SA, 0.93 + z * CA))


def tip_path(t):
    """Where the index fingertip is (set-local) at shot time t: in from below the frame, a hesitant hover, a small lift, the press."""
    top = btn_top(); hover = top + NRM * 0.10 + Vector((-0.012, -0.02, 0)); start = Vector((5.36, 3.36, 0.80))
    if t < 0.04: return start
    if t < 0.95:
        u = smooth((t - 0.04) / 0.91); p = start.lerp(hover, u); p.z += 0.05 * math.sin(pi * u); return p
    if t < 1.45:                                                  # hover: a doubtful pull back and a tremor
        back = bell(t, 1.0, 1.42); tr = 0.009 * math.sin(t * 37) + 0.006 * math.sin(t * 23 + 1)
        br = 0.012 * math.sin((t - 0.95) * 4.4)                                             # his breath moves the whole hand
        side = Vector((0.007 * math.sin(t * 29 + 2), 0, 0))                                 # a visible, uneven tremble
        return hover + NRM * (0.04 * back + tr + br) + side + Vector((0, -0.015 * back, 0)) + NRM * 0.006 * spring(t, 0.95, 1, 10, 6)
    if t < 1.58:                                                  # anticipation: a little lift
        u = smooth((t - 1.45) / 0.13); return hover + NRM * 0.018 * u
    if t < 1.68:                                                  # the press: fast
        u = ((t - 1.58) / 0.1) ** 1.6; a = hover + NRM * 0.018; b = btn_top(0.043); return a.lerp(b, u)
    return btn_top(0.043) + NRM * (0.004 * max(0.0, spring(t, 1.68, 1, 18, 7)))   # bottoms out, a small rebound, stays down   # held down, a tiny bounce of the push


def act_T04_press(T):
    J = Act(JX, JY, N, "stand").calm(0.2)
    def lean(P, t, k):                                             # the body leans in behind the arm, the free hand rests on the console edge
        r = env(t, 0.1, T + 1, 0.8, 0.2, shaped=True); add(P, "Spine", -0.3 * r, 0, 0); add(P, "Chest", -0.08 * r, 0.12 * r, 0); add(P, "Head", -0.04 * r, 0.3 * r, 0.12 * r); k["root"]["dx"] -= 0.04 * r
        add(P, "UpperArm_R", -0.35 * r, 1.0 * r, 0); add(P, "UpperArm_L", 0.45 * r, 0, 0.1 * r); add(P, "ForeArm_L", 0, -0.7 * r, 0)
        add(P, "Hand_R", -0.35, 0, 0)                              # wrist bent so the finger points down at the button
        pr = bell(t, 1.55, 2.0); add(P, "Spine", -0.05 * pr, 0, 0)  # the weight goes into the push
    J.do(lean)
    return {"Jack": J}


def finger_ik(c, T, path, AIM, tag, side="R", pole=None, t_ref=None):
    """Jack's right index fingertip follows path(t) (set-local) for the whole shot: an IK chain on the arm takes the wrist to a
    target solved per frame, a damped track points the hand along AIM, the other fingers curl into the palm."""
    S = c.S; R = set_root(c); jack = c.HUM["Jack"]["root"]; f0 = c.f0; f1 = f0 + int(round(T * FPS)) - 1; tip_path = path
    # fingers: index straight, the others curled into the palm
    pb = jack.pose.bones
    def fingers(f, k):
        for n in ("Middle", "Ring", "Pinky"):
            for i, a in ((1, -1.3), (2, -1.4), (3, -0.9)):            # negative X curls toward the palm on this rig
                b = pb["%s%d_%s" % (n, i, side)]; b.rotation_quaternion = Quaternion((1, 0, 0), a * k); b.keyframe_insert("rotation_quaternion", frame=f)
        for i, a in ((1, 0.05), (2, 0.05), (3, 0.0)):
            b = pb["Index%d_%s" % (i, side)]; b.rotation_quaternion = Quaternion((1, 0, 0), a * k); b.keyframe_insert("rotation_quaternion", frame=f)
        for i, a in ((1, -0.3), (2, -0.6), (3, -0.5)):
            b = pb["Thumb%d_%s" % (i, side)]; b.rotation_quaternion = Quaternion((1, 0, 0), a * k); b.keyframe_insert("rotation_quaternion", frame=f)
    fingers(f0, 1.0); fingers(f1, 1.0); fingers(f1 + 1, 0.0)
    for fc in jack.animation_data.action.fcurves:
        if "_%s\"]" % side in fc.data_path and any(n in fc.data_path for n in ("Index", "Middle", "Ring", "Pinky", "Thumb")):
            for kp in fc.keyframe_points:
                if int(round(kp.co[0])) == f1: kp.interpolation = "CONSTANT"
    # IK: the wrist target is solved per frame so that the index fingertip lands on tip_path(t)
    tg = bpy.data.objects.new("A_PressTarget_" + tag, None); S.collection.objects.link(tg); tg.empty_display_size = 0.03
    ik = pb["ForeArm_" + side].constraints.new("IK"); ik.target = tg; ik.chain_count = 2; ik.use_tail = True; ik.use_stretch = False
    if pole is not None:                                          # keeps the elbow down and out
        pe = bpy.data.objects.new("A_Pole_" + tag, None); S.collection.objects.link(pe); pe.parent = R; pe.location = Vector(pole[0]); ik.pole_target = pe; ik.pole_angle = pole[1]
    aim = bpy.data.objects.new("A_PressAim_" + tag, None); S.collection.objects.link(aim); aim.empty_display_size = 0.03
    dt = pb["Hand_" + side].constraints.new("DAMPED_TRACK"); dt.target = aim; dt.track_axis = "TRACK_Y"       # the hand points the finger at the button
    for cn in (ik, dt): keyv(cn, "influence", f0 - 1, 0.0); keyv(cn, "influence", f0, 1.0); keyv(cn, "influence", f1, 1.0); keyv(cn, "influence", f1 + 1, 0.0)
    for fc in jack.animation_data.action.fcurves:
        if "constraints" in fc.data_path:
            for kp in fc.keyframe_points: kp.interpolation = "CONSTANT"
    O = R.location.copy()
    def solve():
        off = None; worst = 0.0
        for f in range(f0, f1 + 1):
            t = (f - f0) / FPS; want = O + tip_path(t)
            aim.location = want + AIM; aim.keyframe_insert("location", frame=f)
            if off is None: off = -AIM.normalized() * 0.16
            for it in range(6):
                tg.location = want + off; tg.keyframe_insert("location", frame=f); S.frame_set(f)
                tip = jack.matrix_world @ pb["Index3_" + side].tail; err = tip - want
                if err.length < 0.002: break
                off -= err
                if off.length > 0.25: off = off.normalized() * 0.25
            worst = max(worst, err.length) if t > 0.2 else worst
            tg.keyframe_insert("location", frame=f)
        return worst
    worst = solve()
    if t_ref is not None:                                         # lock the hand (roll included) to its pose at t_ref: a steady pointing hand
        S.frame_set(f0 + int(round(t_ref * FPS))); q = (jack.matrix_world @ pb["Hand_" + side].matrix).to_quaternion()
        ori = bpy.data.objects.new("A_HandOri_" + tag, None); S.collection.objects.link(ori); ori.rotation_mode = "QUATERNION"; ori.rotation_quaternion = q
        cr = pb["Hand_" + side].constraints.new("COPY_ROTATION"); cr.target = ori; cr.owner_space = cr.target_space = "WORLD"; dt.mute = True
        keyv(cr, "influence", f0 - 1, 0.0); keyv(cr, "influence", f0, 1.0); keyv(cr, "influence", f1, 1.0); keyv(cr, "influence", f1 + 1, 0.0)
        for fc in jack.animation_data.action.fcurves:
            if "constraints" in fc.data_path:
                for kp in fc.keyframe_points: kp.interpolation = "CONSTANT"
        worst = solve()
    for fc in list(tg.animation_data.action.fcurves) + list(aim.animation_data.action.fcurves):
        for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
    print(tag + " fingertip worst error %.1f mm" % (worst * 1000), flush=True)
    if DEBUG:
        for f in range(f0, f1 + 1, 6):
            S.frame_set(f); t = (f - f0) / FPS; sh = jack.matrix_world @ pb["UpperArm_" + side].head; wr = jack.matrix_world @ pb["ForeArm_" + side].tail; tip = jack.matrix_world @ pb["Index3_" + side].tail
            print("DBG", f, "want", tuple(round(x, 3) for x in O + tip_path(t) - O), "sh", tuple(round(x, 3) for x in sh - O), "wr", tuple(round(x, 3) for x in wr - O), "tip", tuple(round(x, 3) for x in tip - O), "tg", tuple(round(x, 3) for x in tg.location - O), flush=True)




def fx_T04_press(c, T):
    blur(c); lab_lights(c, T)
    sc = emis_input(c.H["console_screen"]); sc.default_value = 1.0; sc.keyframe_insert("default_value", frame=c.f0 - 1)
    sc.default_value = 0.4; sc.keyframe_insert("default_value", frame=c.f0)                      # the screen down ~1.5 stops for the insert
    S = c.S; H = c.H; R = set_root(c); jack = c.HUM["Jack"]["root"]; f0 = c.f0; f1 = f0 + int(round(T * FPS)) - 1
    finger_ik(c, T, tip_path, Vector((0.0, 0.3, -0.16)), "T04", t_ref=1.2)
    # the button cap is driven from the solved finger skin: it goes down only as far as the fingertip pushes it (never through)
    btn = H["button"]; ei = emis_input(btn); z0 = btn.location.z; S.frame_set(f0)
    dg = bpy.context.evaluated_depsgraph_get(); be = btn.evaluated_get(dg); bm = be.matrix_world.copy()
    nrm = (bm.to_3x3() @ Vector((0, 0, 1))).normalized()
    top = max((bm @ v.co).dot(nrm) for v in be.data.vertices); cen = sum((bm @ v.co for v in be.data.vertices), Vector()) / len(be.data.vertices)
    pm = btn.parent.matrix_world @ btn.matrix_parent_inverse if btn.parent else Matrix(); L = (pm.to_3x3() @ Vector((0, 0, 1))).length
    skin = [o for o in bpy.data.objects if o.type == "MESH" and o.find_armature() == jack and o.name.endswith(("_Skin", "_Top"))]
    pressed = None; worst = 0.0; dmax = 0.0
    for f in range(f0, f1 + 1):
        t = (f - f0) / FPS; d = 0.0
        if t > 1.3:
            S.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); low = 9.0
            for m in skin:
                me = m.evaluated_get(dg).to_mesh(); mw = m.matrix_world
                for v in me.vertices:
                    q = mw @ v.co - cen; h = q.dot(nrm)
                    if (q - h * nrm).length < 0.035: low = min(low, h + cen.dot(nrm))
                m.evaluated_get(dg).to_mesh_clear()
            d = max(0.0, top - low + 0.0005)
            if d > 0.045: worst = max(worst, d - 0.045); d = 0.045
            if d > 0.004 and pressed is None: pressed = t
            dmax = max(dmax, d)
        btn.location.z = z0 - d / L; btn.keyframe_insert("location", index=2, frame=f)
        tp = pressed if pressed is not None else 99
        fl = 3.5 * math.exp(-(t - tp - 0.08) / 0.12) if t > tp + 0.08 else 0.0              # a bright flash as it bottoms out
        ei.default_value = (0.55 + 0.6 * smooth((t - tp) / 0.2) if t > tp else 0.55) + fl; ei.keyframe_insert("default_value", frame=f)
    gl = bpy.data.objects.get("A_ButtonGlow")
    if gl:
        tp = pressed if pressed is not None else 99
        for f in range(f0, f1 + 1):
            t = (f - f0) / FPS; fl = 14.0 * math.exp(-(t - tp - 0.08) / 0.12) if t > tp + 0.08 else 0.0
            gl.data.energy = 1.2 + 2.5 * smooth((t - tp) / 0.2) + fl; gl.data.keyframe_insert("energy", frame=f)
    print("T04 cap: press at t=%s, finger past full travel %.1f mm, max travel %.1f mm" % (pressed, worst * 1000, dmax * 1000), flush=True)


# ================================================================== T05_ring_wakes / T06_faces: recoil, then the pull
# Each kid gets their own timing, size and kind of reaction. Ring ignites at 0.9 s in T05.
def recoil(t0, amt, shield, side_lean, look_away=0.0):
    def fn(P, t, k):
        a = env(t, t0, t0 + 9, 0.18, 0.3, shaped=True)                       # snap back
        s = spring(t, t0 + 0.15, 1.0, 8, 4.5)                                   # and the shake after it
        add(P, "Spine", 0.34 * amt * a + 0.05 * s * amt, 0, side_lean * a); add(P, "Chest", 0.12 * amt * a, 0, 0); add(P, "Head", 0.16 * amt * a - 0.06 * s, look_away * a, 0)
        for sd in "LR": add(P, "Thigh_" + sd, 0.22 * a, 0, 0); add(P, "Shin_" + sd, -0.4 * a, 0, 0); add(P, "Foot_" + sd, 0.18 * a, 0, 0)
        P["lift"] -= 0.035 * a
        sh = env(t, t0 + 0.06, t0 + 9, 0.25, 0.3, shaped=True) * shield       # one forearm comes up against the light
        add(P, "UpperArm_R", 1.3 * sh, 0, -0.5 * sh); add(P, "ForeArm_R", 0, 1.5 * sh, 0)
        add(P, "UpperArm_L", (0.9 * sh + 0.25) * a, 0, 0.15 * sh * a); add(P, "ForeArm_L", 0, -(1.5 * sh + 0.4) * a, 0)
    return fn


def act_T05_ring_wakes(T):
    J = Act(5.42, 3.3, N + 0.08, "stand").calm(0.8).do(recoil(0.97, 1.0, 1.0, 0.03))
    Wl = Act(4.05, 3.15, N - 0.2, "stand").calm(0.9).do(recoil(1.03, 1.25, 0.0, -0.08, 0.35))
    Em = Act(6.2, 3.05, N + 0.2, "stand").calm(0.8).do(recoil(1.24, 0.8, 1.0, 0.12, -0.3))
    def will_step(P, t, k):                                         # William takes half a step back; the foot lifts, the root moves with it
        u = smooth((t - 1.17) / 0.3); k["root"]["dy"] -= 0.12 * u; add(P, "Thigh_L", 0.45 * bell(t, 1.17, 1.47), 0, 0); add(P, "Shin_L", -0.6 * bell(t, 1.17, 1.47), 0, 0)
        li = bell(t, 0.0, 1.05); add(P, "Spine", -0.08 * li, 0, 0); add(P, "Head", 0.06 * li, 0, 0)        # leaning in to look, before it fires
    Wl.do(will_step)
    def jlean(P, t, k): li = bell(t, 0.1, 1.0); add(P, "Spine", -0.06 * li, 0, 0); add(P, "Head", 0.05 * li, 0, 0); add(P, "Spine", 0, 0, 0.03 * math.sin(t * 1.7) * env(t, 1.6, T + 1, 0.4, 0.1))
    J.do(jlean)
    def drift(P, t, k):                                             # late in the shot the first tug: Emma, being nearest the edge of the glow
        e = env(t, 1.85, T + 1, 0.5, 0.2); add(P, "Spine", -0.1 * e, 0, 0); add(P, "Head", -0.05 * e, 0, 0)
    Em.do(drift)
    return {"Jack": J, "William": Wl, "Emma": Em}


def pulled(t0, strength, lift, flail_ph):
    """Resist first (lean back, knees bent), then the feet go and the body is drawn toward the ring (+y), arms trailing."""
    def fn(P, t, k):
        res = env(t, t0 - 0.5, t0 + 0.35, 0.3, 0.25, shaped=True)
        add(P, "Spine", 0.25 * res, 0, 0); add(P, "Head", 0.1 * res, 0, 0)
        for sd in "LR": add(P, "Thigh_" + sd, 0.35 * res, 0, 0); add(P, "Shin_" + sd, -0.6 * res, 0, 0)
        P["lift"] -= 0.05 * res
        g = smooth((t - t0) / 0.9) * strength
        add(P, "Spine", -0.5 * g, 0, 0); add(P, "Chest", -0.2 * g, 0, 0); add(P, "Head", 0.05 * g, 0, 0)   # chest first, head lifted, looking at the light
        fl = math.sin(t * 9 + flail_ph) * g
        add(P, "UpperArm_L", -0.9 * g + 0.25 * fl, 0, 0.3 * g); add(P, "UpperArm_R", -0.9 * g - 0.25 * fl, 0, -0.3 * g)    # arms dragged behind
        add(P, "ForeArm_L", 0, -0.3 * g, 0); add(P, "ForeArm_R", 0, 0.3 * g, 0)
        for sd, o in (("L", 0), ("R", 1.7)): add(P, "Thigh_" + sd, -0.25 * g + 0.2 * math.sin(t * 8 + o + flail_ph) * g, 0, 0); add(P, "Shin_" + sd, -0.5 * g, 0, 0)
        u = smooth((t - t0 - 0.2) / 1.4); k["root"]["dy"] += 0.28 * strength * u * u; k["root"]["dz"] += lift * u * u
        k["root"]["pitch"] += 0.18 * g                                # the whole body tips toward the portal: dragged, not standing up
        add(P, "UpperArm_L", 0, 0, 0.15 * g); add(P, "UpperArm_R", 0, 0, -0.15 * g)   # hands out wide, clear of the console
    return fn


PULL_T0 = {"Jack": 1.55, "William": 1.85, "Emma": 1.3}


def hair_pull(c, T, who):
    """Hair and accessories stream toward the portal (+y) behind the head, lagging the body pull, with a flutter: a Warp modifier on the
    skinned meshes whose target leads the head by a growing offset. Strength is 0 outside this shot."""
    S = c.S; f0 = c.f0; f1 = f0 + int(round(T * FPS)) - 1; out = []
    for n in who:
        arm = c.HUM[n]["root"]; hb = arm.pose.bones["Head"]; t0 = PULL_T0[n]; ph = (len(n) * 1.7) % 6.28
        a = bpy.data.objects.new("A_HairFrom_" + n, None); b = bpy.data.objects.new("A_HairTo_" + n, None)
        for e in (a, b): S.collection.objects.link(e); e.empty_display_size = 0.05
        mods = []
        for ch in arm.children:
            if ch.type == "MESH" and ch.name.split(".")[0].endswith(("_Hair", "_Accessories")):
                m = ch.modifiers.new("A_HairPull", "WARP"); m.object_from = a; m.object_to = b; m.falloff_type = "SMOOTH"; m.falloff_radius = 0.36; m.use_volume_preserve = False; mods.append(m)
        out.append((n, arm, hb, t0, ph, a, b, mods))
    for f in range(f0, f1 + 1):
        S.frame_set(f); t = (f - f0) / FPS
        for n, arm, hb, t0, ph, a, b, mods in out:
            top = arm.matrix_world @ hb.tail; g = smooth((t - t0 + 0.25) / 1.0)                   # the hair goes a beat before the body
            fl = 0.012 * math.sin(t * 23 + ph) * g + 0.008 * math.sin(t * 37 + 2 * ph) * g + 0.01 * bell(t, 0.9, 1.3)   # first stir as the light grows
            a.location = top; b.location = top + Vector((0.0, 0.24 * g + 3 * fl, 0.05 * g + 1.5 * fl))
            a.keyframe_insert("location", frame=f); b.keyframe_insert("location", frame=f)
    for n, arm, hb, t0, ph, a, b, mods in out:
        for m in mods:
            for f, v in ((f0 - 1, 0.0), (f0, 1.0), (f1, 1.0), (f1 + 1, 0.0)): m.strength = v; m.keyframe_insert("strength", frame=f)
            ad = m.id_data.animation_data
            for fc in ad.action.fcurves:
                if "A_HairPull" in fc.data_path:
                    for kp in fc.keyframe_points: kp.interpolation = "CONSTANT"


AWE = {"wide_L": 0.8, "wide_R": 0.8, "brow_up_L": 0.8, "brow_up_R": 0.8, "mouth_open": 0.35, "mouth_O": 0.3}
TERROR = {"wide_L": 1.0, "wide_R": 1.0, "brow_sad_L": 0.9, "brow_sad_R": 0.9, "brow_up_L": 0.6, "brow_up_R": 0.6, "mouth_open": 0.7, "mouth_wide": 0.4}


def act_T06_faces(T):
    J = Act(5.15, 2.9, N, "stand").calm(0.25).look(0.0, T, 0.0, 0.3).expr(0, dict(TERROR, mouth_open=0.4), 0.85, 0.05).expr(1.25, TERROR, 1.0, 0.25).blink(0.4)
    J.do(recoil(-1.0, 0.6, 0.0, 0.0)).do(pulled(PULL_T0["Jack"], 0.8, 0.10, 0.0))
    Wl = Act(4.3, 2.0, N - 0.2, "stand").calm(0.25).look(0.0, 0.55, -0.1, 0.3).look(0.5, 1.15, 0.45, 0.05).look(1.1, T, 0.2, 0.25).expr(0, TERROR, 0.7, 0.05).expr(1.5, TERROR, 1.0, 0.2).blink(0.75)
    Wl.do(recoil(-1.0, 0.9, 0.0, -0.05)).do(pulled(PULL_T0["William"], 0.55, 0.04, 2.0))
    Em = Act(5.78, 2.5, N + 0.2, "stand").calm(0.25).look(0.0, 1.2, 0.25, 0.12).look(1.2, T, 0.1, 0.22).expr(0, dict(TERROR, mouth_open=0.3), 0.8, 0.05).expr(1.1, TERROR, 1.0, 0.3).blink(0.2)
    Em.do(recoil(-1.0, 0.5, 0.0, 0.04)).do(pulled(PULL_T0["Emma"], 0.65, 0.16, 4.0))
    def will_early(P, t, k):                                        # William is never still: he staggers back, the arm pulled in tight,
        u = smooth(t / 0.55); k["root"]["dy"] -= 0.07 * u                # then he turns to the others before the pull takes him
        add(P, "Thigh_R", 0.3 * bell(t, 0.0, 0.5), 0, 0); add(P, "Shin_R", -0.45 * bell(t, 0.0, 0.5), 0, 0)
        sh = env(t, 0.05, 1.7, 0.25, 0.35, shaped=True); add(P, "UpperArm_L", -0.2 * sh, 0, 0); add(P, "ForeArm_L", 0, 0.5 * sh, 0)   # the arm pulled in, fist at the chest
        add(P, "Chest", 0, 0.25 * bell(t, 0.5, 1.3), 0); add(P, "Spine", 0.04 * math.sin(t * 5.0) * env(t, 0, 1.8, 0.2, 0.3), 0, 0)
        P["lift"] += 0.03                                             # he stands tallest of the three
        tuck = 1.0 - smooth((t - PULL_T0["William"]) / 0.4)        # arms in to the body, fists at his sides, until the pull spreads them
        add(P, "UpperArm_L", 0.12 * tuck, 0, -0.22 * tuck); add(P, "UpperArm_R", 0.12 * tuck, 0, 0.22 * tuck)
    Wl.do(will_early)
    def em_duck(P, t, k):                                           # Emma ducks lowest, knees bent, shoulders up
        d = env(t, -1, T + 1, 0.2, 0.2) * (0.8 + 0.2 * math.sin(t * 3.1))
        for sd in "LR": add(P, "Thigh_" + sd, 0.5 * d, 0, 0); add(P, "Shin_" + sd, -0.95 * d, 0, 0); add(P, "Foot_" + sd, 0.42 * d, 0, 0)
        P["lift"] -= 0.12 * d; add(P, "Spine", 0.14 * d, 0, 0); add(P, "Neck", -0.12 * d, 0, 0)
    Em.do(em_duck)
    return {"Jack": J, "William": Wl, "Emma": Em}


# ---- ring lights and the portal colour (EEVEE + no near-white portal)
PORTAL_COL = (0.02, 0.45, 1.0)


def ring_lights(c, T, keys_portal, keys_ring, keys_light):
    H = c.H; f0 = c.f0
    pm = H["portal"].data.materials[0]; nt = pm.node_tree; bs = nt.nodes["Principled BSDF"]
    if "A_swirl" not in nt.nodes:
        bs.inputs["Base Color"].default_value = (0, 0, 0, 1); bs.inputs["Roughness"].default_value = 1.0
        if "Specular IOR Level" in bs.inputs: bs.inputs["Specular IOR Level"].default_value = 0.0
        tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); nz = nt.nodes.new("ShaderNodeTexNoise"); nz.name = "A_swirl"
        nz.inputs["Scale"].default_value = 3.0; nz.inputs["Detail"].default_value = 4; nz.inputs["Distortion"].default_value = 2.5
        rp = nt.nodes.new("ShaderNodeValToRGB"); el = rp.color_ramp.elements; el[0].position = 0.3; el[0].color = (0.0, 0.04, 0.42, 1); el[1].position = 0.72; el[1].color = (0.02, 0.42, 1.0, 1)
        nt.links.new(tc.outputs["Object"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"]); nt.links.new(nz.outputs["Fac"], rp.inputs["Fac"]); nt.links.new(rp.outputs["Color"], bs.inputs["Emission Color"])
        c.portal_map = mp
    mp = c.portal_map; mp.inputs["Rotation"].default_value = (0, 0, 2.5 * f0 / FPS); mp.inputs["Rotation"].keyframe_insert("default_value", frame=f0)
    mp.inputs["Rotation"].default_value = (0, 0, 2.5 * (f0 / FPS + T)); mp.inputs["Rotation"].keyframe_insert("default_value", frame=f0 + int(round(T * FPS)) - 1)
    ei = bs.inputs["Emission Strength"]
    TE = (round(T * FPS) - 1) / FPS; F = lambda t: f0 + int(round(min(t, TE) * FPS))       # the shot's real last frame
    for t, v in keys_portal: ei.default_value = v; ei.keyframe_insert("default_value", frame=F(t))
    ri = emis_input(H["ring_glow"])
    for t, v in keys_ring: ri.default_value = v; ri.keyframe_insert("default_value", frame=F(t))
    gm = H["ring_glow"].data.materials[0].node_tree.nodes["Principled BSDF"]
    for nm in ("Base Color", "Emission Color"):
        if nm in gm.inputs: gm.inputs[nm].default_value = (0.08, 0.75, 1.0, 1)
    rg = c.ring_lt if getattr(c, "ring_lt", None) else None
    if rg is None:
        rg = c.ring_lt = [rig_light(c, "SPOT", (5.0, 5.2, 1.5), (5.0, 2.5, 1.15), 0, (0.15, 0.7, 1.0), 0.6, 32, name="A_PortalFace"),
                          rig_light(c, "POINT", (5.0, 5.75, 1.55), None, 0, (0.2, 0.8, 1.0), 1.1, name="A_RingGlow"),
                          rig_light(c, "SPOT", (5.0, 6.8, 2.2), (5.0, 2.8, 0.9), 0, (0.3, 0.85, 1.0), 0.3, 50, name="A_RingRim")]
    for t, e in keys_light:
        for o, m in zip(rg, (1.0, 0.25, 0.6)): o.data.energy = e * m; o.data.keyframe_insert("energy", frame=F(t))


def fx_T05_ring_wakes(c, T):
    blur(c)
    rim = rig_light(c, "SPOT", (5.0, 4.9, 2.4), (5.0, 2.9, 1.0), 0, (0.2, 0.85, 1.0), 0.15, 70, name="A_KidRim")
    for t, e in ((0, 0), (0.88, 0), (0.95, 260), (1.15, 150), (2.3, 170)): rim.data.energy = e; rim.data.keyframe_insert("energy", frame=c.f0 + int(round(t * FPS)))
    ring_lights(c, T, [(0, 0), (0.7, 0.2), (1.0, 0.9), (T, 1.15)], [(0, 0.3), (0.5, 0.5), (0.9, 2.5), (T, 3.5)], [(0, 0.0), (0.85, 0.0), (0.95, 140), (1.1, 90), (T, 120)])


def fx_T06_faces(c, T):
    blur(c); f0 = c.f0; f1 = f0 + int(round(T * FPS)) - 1
    for o in c.new:                                               # the set's broad portal and fill lights down, so the spot shapes the faces
        b = o.name.split(".")[0]
        if b in ("PortalKey", "Fill") and o.type == "LIGHT":
            if b == "Fill": o.data.energy = 14; o.data.keyframe_insert("energy", frame=f0 - 1)      # T05 keeps the set's value
            for f, e in ((f0, 0.25), (f1, 0.25)): o.data.energy = e * (150 if b == "PortalKey" else 14); o.data.keyframe_insert("energy", frame=f)
    ring_lights(c, T, [(0, 1.15), (T, 1.4)], [(0, 3.5), (T, 4.5)], [(0, 160), (1.2, 175), (T, 260)])
    bi = emis_input(c.H["button"]); bi.default_value = 0.55; bi.keyframe_insert("default_value", frame=f0 - 1)
    bi.default_value = 0.12; bi.keyframe_insert("default_value", frame=f0)                      # the foreground button stops pulling the eye
    bc = c.H["button"].data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Base Color"]; c0 = tuple(bc.default_value)
    bc.keyframe_insert("default_value", frame=f0 - 1); bc.default_value = (0.12, 0.02, 0.02, 1); bc.keyframe_insert("default_value", frame=f0)
    hair_pull(c, T, ("Jack", "William", "Emma"))
