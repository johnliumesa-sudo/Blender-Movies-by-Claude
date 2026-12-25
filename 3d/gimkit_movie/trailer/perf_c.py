"""Trailer performances, chat C: T10_booth, T11_shakes (diner), T12_arena. One act_<shot>(T) per shot returns {actor: Act};
T is the shot length in seconds and positions are set-local. fx_<shot>(c, T) runs after the shot is keyed: props the actors
move (the shakes jump when the table is hit), real lights for every glowing thing in frame (EEVEE does not light the scene from
emissive meshes), and motion blur that starts on the frame.

T10/T11: one laugh travels through the group. Each laugh has an intake (stretch up and back), a burst of squash pulses at the
actor's own rate, a throw-back then a double-over, side rocks and accessories that lag; start times are staggered so nobody
moves in unison. Bounces on the bench land on the table and make the shakes jump.
T12: Jack's sprint eases out of a standing start, plants, crouches, leaps (stretch in the air, feet tucked then reaching),
lands on pad B with a heavy squash and a forward follow-through, then settles and looks back; Emma and William arrive late
on either side of him, braking with a lean back."""
import math
from gk_anim import Act
import gk_life as life
pi = math.pi; N, E, W, So = pi / 2, 0.0, pi, -pi / 2
ease, bell, spring = life.ease, life.bell, life.spring


# ------------------------------------------------------------------ shared acting layers (Act.do hooks on the gim control dict)
def laugh(t0, dur=1.0, amp=1.0, hz=7.0, back=1.0, rock=1.0, ph=0.0, pre=0.14, fold=0.5):
    """A laugh starting at t0: intake, burst, throw-back then double-over, rocks and lag. Independent per actor via hz / ph."""
    def fn(D, t, k):
        if t >= t0 - 0.06: D["expr"] = "happy"
        if t0 - pre <= t < t0:                                   # intake: stretch up and lean back a touch
            u = ease((t - t0 + pre) / pre); D["sq"] -= 0.07 * amp * u; D["fwd"] -= 0.06 * amp * u; D["acc_p"] -= 0.12 * amp * u
        if t < t0: return
        v = t - t0; e = (1 - math.exp(-v * 16)) * math.exp(-max(0.0, v - dur * 0.5) / dur)
        pulse = abs(math.sin(pi * hz * v + ph))
        D["sq"] += 0.10 * amp * e * pulse - 0.07 * amp * math.exp(-v * 9) * (v > 0)
        D["dz"] += 0.022 * amp * e * pulse
        D["fwd"] += amp * (-0.26 * back * bell(v, -0.02, fold) + 0.30 * bell(v, fold * 0.7, fold * 0.7 + 0.8))
        D["side"] += 0.10 * amp * rock * e * math.sin(2 * pi * 1.9 * v + ph)
        D["twist"] += 0.06 * amp * e * math.sin(2 * pi * 1.3 * v + ph * 1.7)
        D["acc_p"] += amp * (0.30 * back * bell(v, 0.05, fold + 0.12) - 0.25 * bell(v, fold, fold + 0.8)) + 0.06 * e * math.sin(pi * hz * v + ph - 1.0)
        D["acc_r"] += 0.18 * amp * rock * e * math.sin(2 * pi * 1.9 * v + ph - 0.9)
    return fn


def eyes_track(shut, wide):
    """Eyes open before the laugh takes them, closed arcs through it, then wide open (the after-laugh look)."""
    def fn(D, t, k):
        if t < shut: D["expr"] = "neutral"
        elif t < wide: D["expr"] = "happy"
        else: D["expr"] = "wide"
    return fn


def bench_bounce(t0, h=0.06, d=0.22):
    """A seated jump: crouch, pop up off the bench, land with a squash that rings down (adds to the root, no Act.hop needed)."""
    def fn(D, t, k):
        a = 0.12
        if t0 - a <= t < t0: D["sq"] += 0.16 * ease((t - t0 + a) / a); D["dz"] -= 0.02 * ease((t - t0 + a) / a)
        if t0 <= t <= t0 + d:
            u = (t - t0) / d; D["root"]["dz"] += 4 * h * u * (1 - u); D["sq"] -= 0.12 * math.sin(pi * u)
            for ft in D["feet"]: ft.update(lift=0.03 * math.sin(pi * u), pitch=0.25 * math.sin(pi * u))
        if t > t0 + d: D["sq"] += spring(t, t0 + d, 0.20, 26, 7.5); D["dz"] -= 0.025 * math.exp(-(t - t0 - d) * 9)
    return fn


# ---- T10_booth: diner booth, everyone jumps. The punchline lands on Dot; the laugh ripples Dot -> Emma -> Jack -> William.
HIT10 = 0.50                                                     # Jack slams the table: wind-up, hit, recoil; the shakes jump
def slam(th, amp=1.0):
    """A body slam onto the table at th: wind-up (rise and lean back), a fast drop forward onto the edge, a squash on contact,
    then a recoil that springs back past upright and settles."""
    def fn(D, t, k):
        a = 0.28
        if th - a <= t < th:                                     # anticipation: up and back, accessories trail
            u = ease((t - th + a) / a); D["fwd"] -= 0.22 * amp * u; D["sq"] -= 0.09 * amp * u; D["root"]["dz"] += 0.03 * amp * u; D["acc_p"] -= 0.15 * amp * u
        elif th <= t < th + 0.07:                                # the hit: two frames forward, hard
            u = (t - th) / 0.07; D["fwd"] += amp * (-0.22 + 0.62 * u); D["sq"] += 0.2 * amp * u; D["acc_p"] += 0.2 * amp * u
        elif t >= th + 0.07:                                     # contact squash, then recoil back past upright and settle
            v = t - th - 0.07; D["fwd"] += amp * 0.40 * math.exp(-v * 7) * math.cos(v * 14); D["sq"] += 0.2 * amp * math.exp(-v * 11)
            D["acc_p"] += 0.2 * amp * math.exp(-v * 6) * math.cos(v * 14 - 0.8)
    return fn


def faces(*seq):
    """Expression track: (time, expr) pairs, each holding until the next. Gives each laugher a face of their own."""
    def fn(D, t, k):
        e = None
        for t0, ex in seq:
            if t >= t0: e = ex
        if e: D["expr"] = e
    return fn


def act_T10_booth(T):
    return {"Dot": Act(5.06, 0.46, N - 0.35, "stand", z=0.30).calm(0.4).do(laugh(0.62, 0.8, 1.15, 4.6, 1.0, 1.0, 0.0, fold=0.42))
                   .do(bench_bounce(HIT10 + 0.04, 0.07, 0.2)).do(faces((0.0, "neutral"), (HIT10 + 0.02, "wide"), (0.62, "happy"))),
            "EmmaGim": Act(5.80, 0.36, N + 0.35, "stand", z=0.30).calm(0.4).do(laugh(0.80, 0.6, 1.1, 5.4, 1.2, 0.8, 1.1, fold=0.5))
                   .do(faces((0.0, "happy"), (HIT10 + 0.05, "wide"), (0.78, "wink"))),
            "JackGim": Act(4.27, 1.08, 0.72, "sit", z=0.22).calm(0.3).eyes(0.0, 0.25, -0.4, 0.1).do(laugh(-0.3, 0.9, 0.8, 4.2, 0.4, 1.1, 2.3, fold=0.36))
                   .do(slam(HIT10, 1.0)).do(clamp_fwd(0.40)).do(lambda D, t, k: D.update(sq=min(D["sq"], 0.2)))
                   .do(faces((0.0, "happy"), (HIT10 - 0.28, "sleepy"), (HIT10 + 0.25, "happy"))),
            "WilliamGim": Act(6.12, 1.08, W - 0.72, "sit", z=0.22).calm(0.3).do(laugh(0.95, 0.6, 0.6, 5.8, 1.6, 0.7, 0.6, fold=0.6))
                   .do(bench_bounce(HIT10 + 0.10, 0.03, 0.2)).do(clamp_fwd(0.0, 0.03)).do(lambda D, t, k: D.update(sq=min(D["sq"], 0.17)))
                   .do(faces((0.0, "neutral"), (HIT10 + 0.03, "wide"), (0.95, "happy")))}   # startled, then the laugh catches him last, thrown back


# ---- T11_shakes: tight on Dot and Emma laughing over the shakes. Emma starts a second wave, Dot answers with a bigger one
# and a bounce that jolts the table at HIT11; Emma's laugh comes back after it, a beat late.
HIT11 = 0.62
def act_T11_shakes(T):
    return {"Dot": Act(5.06, 0.46, N - 0.35, "stand", z=0.30).calm(0.4, blinks=False).do(laugh(-0.6, 1.0, 0.7, 4.8, 0.3, 0.8, 0.4, fold=0.4)).do(laugh(0.34, 0.9, 1.2, 4.4, 1.1, 1.1, 0.9, fold=0.36)).do(bench_bounce(HIT11 - 0.2, 0.06, 0.2)).do(clamp_fwd(0.02)).do(lambda D, t, k: D.update(sq=min(D["sq"], 0.12))).do(eyes_track(0.22, HIT11 + 0.04)),
            "EmmaGim": Act(5.92, 0.34, N + 0.35, "stand", z=0.30).calm(0.4, blinks=False).look(0.5, 1.2, 0.25, 0.0).do(laugh(0.06, 0.8, 1.0, 5.2, 1.2, 0.9, 1.7, fold=0.46)).do(laugh(0.78, 0.8, 0.9, 5.6, 0.6, 0.8, 2.5, fold=0.4)).do(lambda D, t, k: D.update(sq=min(D["sq"], 0.15), side=min(D["side"], 0.04))).do(eyes_track(0.10, 1.10))}   # squash width stays clear of Dot


# ---- T12_arena: live game, a sprint and a leap on to answer pad B (pad B centre (-1.2, 2.6), top z 0.25)
PAD_B = (-1.2, 2.6); TO, LAND = 1.22, 1.68                       # take-off and touch-down (shot seconds)
def jack_leap(D, t, k):
    if TO - 0.25 <= t < TO:                                           # plant: the last stride brakes into a deep crouch, weight forward
        u = ease((t - TO + 0.25) / 0.25); D["sq"] += 0.03 * u; D["dz"] -= 0.07 * u; D["fwd"] += 0.12 * u; D["acc_p"] += 0.2 * u
    if TO <= t < LAND:                                           # air: stretch on the way up, tuck, feet reach for the pad
        u = (t - TO) / (LAND - TO); D["sq"] += -0.10 * (1 - u) + 0.04 * u; D["fwd"] += 0.22 * (1 - u) - 0.08 * u; D["acc_p"] += -0.35 * (1 - u) + 0.1 * u
        for i, ft in enumerate(D["feet"]): ft.update(fwd=(-0.05 + 0.10 * u) * (1 + 0.15 * i), out=0.05, lift=0.13 * math.sin(pi * min(1.0, u * 1.25)) + 0.01, pitch=0.5 * (1 - u) - 0.25 * u, yaw=0.2)
    if t >= LAND:                                                # landing: heavy squash, body tips forward over the feet, rings down
        v = t - LAND; D["sq"] += 0.06 * math.exp(-v * 3.5) * math.cos(v * 7) - 0.24 * (v < 0.6) * 0
        D["dz"] -= 0.06 * math.exp(-v * 3.2); D["fwd"] += 0.22 * math.exp(-v * 3.0) * math.cos(v * 5.0); D["acc_p"] += 0.45 * spring(t, LAND + 0.04, 1.0, 10, 4.5)
        D["side"] += 0.05 * spring(t, LAND + 0.1, 1.0, 7, 4)
        for i, ft in enumerate(D["feet"]): ft.update(out=0.06 + 0.03 * math.exp(-v * 5), yaw=0.35)
    if TO - 0.3 <= t < LAND + 0.7: D["sq"] = max(-0.10, min(0.15 if t < LAND else 0.24, D["sq"]))   # the stock hop squash stacks with the crouch: keep the volume readable
    if t >= 2.0: D["expr"] = "happy"


def clamp_fwd(m, side=None):
    """Limit how far the body tips forward (keeps a visor or face off the table); side also limits the sideways rock,
    which reads as a tip toward the table on an actor seen in profile."""
    def fn(D, t, k):
        D["fwd"] = min(D["fwd"], m)
        if side is not None: D["side"] = max(-side, min(side, D["side"])); D["acc_p"] = max(-0.12, min(0.06, D["acc_p"]))   # hair/glasses sway too
    return fn


def arrive_brake(t1, amt=1.0):
    """Braking out of a run at t1: lean back as the feet dig in, then a forward rock and a settle."""
    def fn(D, t, k):
        if t1 - 0.22 <= t < t1: u = ease((t - t1 + 0.22) / 0.22); D["fwd"] -= 0.28 * amt * u; D["sq"] += 0.06 * amt * u
        if t >= t1: D["fwd"] += amt * (-0.28 * math.exp(-(t - t1) * 7) + 0.12 * spring(t, t1, 1.0, 9, 5, -pi / 2)); D["acc_p"] += 0.3 * amt * spring(t, t1, 1.0, 10, 4.5)
    return fn


def act_T12_arena(T):
    def jack_dash(u): return u ** 1.35                           # slow first steps, then flat out into the plant
    J = (Act(-3.4, -1.6, N - 0.35, "stand").calm(0.2).eyes(0.0, 0.2, 0.2, 0.15)
         .go(0.05, 1.02, -2.06, 1.04, "run", warp=jack_dash)
         .fly(1.02, TO, -1.98, 1.16, 0.0)
         .fly(TO, LAND, PAD_B[0] + 0.02, PAD_B[1] - 0.12, 0.25).hop(TO, 0.55, LAND - TO)
         .look(2.08, T, -0.9, 0.05).do(jack_leap))
    Em = (Act(2.9, 0.2, W - 0.4, "stand").calm(0.3)
          .go(0.95, 1.95, 0.15, 1.95, "run").face(2.2, N + 0.45).look(2.05, T, 0.5, 0.1).do(arrive_brake(1.95, 0.7)).do(laugh(2.2, 0.5, 0.4, 7.0, 0.3, 0.5, 1.3)))
    Wi = (Act(-5.8, 1.0, N - 0.9, "stand").calm(0.3)
          .go(0.45, 2.26, -2.2, 3.9, "run").face(2.3, N - 0.75).do(arrive_brake(2.26, 0.4)).do(lambda D, t, k: D.update(fwd=max(D["fwd"], -0.1))))
    return {"JackGim": J, "EmmaGim": Em, "WilliamGim": Wi,
            "QuizmasterQ": Act(2.3, 4.6, So, "stand", z=0.1).calm(0.6).look(1.35, T, 0.35, -0.1).hop(1.78, 0.22, 0.32),
            "Astro": Act(6.0, 1.2, W - 0.5, "stand").calm(0.7).go(1.45, 2.3, 0.75, 3.5, "run", z=0.24).face(2.35, N + 0.3).do(arrive_brake(2.3, 0.5)),
            "Pumpkin": Act(-6.6, 3.4, E, "stand").calm(0.7).go(1.35, 2.25, -2.85, 2.1, "run", z=0.24).face(2.3, N - 0.4).do(arrive_brake(2.25, 0.5)).look(2.3, T, -0.65, 0.0),
            "Rocketeer": Act(3.9, -1.2, N + 0.6).go(0.0, 2.0, 1.4, 1.55, "run").do(arrive_brake(2.0, 0.8))}


# ------------------------------------------------------------------ fx: props, practical lights, motion blur
def _light(c, name, kind, loc, energy, col, size=0.1, shadow=True, f0=None, f1=None, rot=None, parent=None):
    import bpy
    d = bpy.data.lights.new(name, kind); d.energy = energy; d.color = col; d.use_shadow = shadow
    if kind == "AREA": d.size = size
    else: d.shadow_soft_size = size
    o = bpy.data.objects.new(name, d); c.S.collection.objects.link(o)
    if parent is not None: o.parent = parent
    o.location = loc
    if rot: o.rotation_euler = rot
    o.visible_camera = False
    for f, h in ((f0 - 1, True), (f0, False), (f1, False), (f1 + 1, True)):  # only inside this shot
        o.hide_render = h; o.keyframe_insert("hide_render", frame=f); o.hide_viewport = h; o.keyframe_insert("hide_viewport", frame=f)
    return o


def _aimed(c, name, kind, loc, tgt, energy, col, size=0.5, spot=50):
    """A shot-only light at set-local loc aimed at set-local tgt (key / rim / back lights for this shot alone)."""
    from mathutils import Vector
    O = c.ST.O; L, T_ = O + Vector(loc), O + Vector(tgt)
    o = _light(c, name, kind, L, energy, col, size, True, c.ST.f0, c.ST.f1, rot=(T_ - L).to_track_quat("-Z", "Y").to_euler())
    if kind == "SPOT": o.data.spot_size = math.radians(spot); o.data.spot_blend = 0.7
    return o


def _emis_col(o, default=(1, 1, 1)):
    try:
        b = o.data.materials[0].node_tree.nodes["Principled BSDF"]; return tuple(b.inputs["Emission Color"].default_value[:3])
    except Exception: return default


def _blur(c): c.S.render.motion_blur_position = "START"


def _shakes_jump(c, hit, kicks, shift=None):
    """The shakes hop on the table when it is hit: each its own height and delay, a small tilt, a bounce and a settle."""
    ST = c.ST
    for i, o in enumerate(c.H["shakes"]):
        if "_home" not in o: o["_home"] = tuple(o.location); o["_rot"] = tuple(o.rotation_euler)
        hx, hy, hz = o["_home"]; h, dl, tl = kicks[i]; sh = (shift or {}).get(i, 0.0); sh = sh if isinstance(sh, tuple) else (sh, 0.0); hx += sh[0]; hy += sh[1]
        for f in range(ST.f0, ST.f1 + 1):
            t = (f - ST.f0) / 24.0; v = t - hit - dl; z = 0.0; rx = ry = 0.0
            if 0 <= v < 0.26: z = 4 * h * (v / 0.26) * (1 - v / 0.26)
            elif 0.26 <= v < 0.38: u = (v - 0.26) / 0.12; z = 4 * h * 0.2 * u * (1 - u)
            if v >= 0: rx = tl * math.exp(-v * 7) * math.sin(v * 30); ry = -0.6 * tl * math.exp(-v * 7) * math.sin(v * 30 + 1.0)
            o.location = (hx, hy, hz + z); o.rotation_euler = (o["_rot"][0] + rx, o["_rot"][1] + ry, o["_rot"][2])
            o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)


def _diner_lights(c, tag):
    import bpy
    ST = c.ST; O = ST.O; f0, f1 = ST.f0, ST.f1
    for i, o in enumerate(c.H["shakes"]):                       # each shake glows: a small light that rides with it
        _light(c, "%s_ShakeGlow%d" % (tag, i), "POINT", (0, 0, 0.16), 1.6, _emis_col(o), 0.05, False, f0, f1, parent=o)
    _light(c, tag + "_WindowGlow", "AREA", O + __import__("mathutils").Vector((5.3, 0.12, 1.2)), 45, (0.55, 0.48, 0.85), 2.4, True, f0, f1, rot=(pi / 2, 0, 0))
    j = c.H.get("juke")
    if j is not None:
        bpy.context.view_layer.update(); p = j.matrix_world.translation
        _light(c, tag + "_JukeGlow", "POINT", (p.x + 0.15, p.y, p.z), 12, _emis_col(j, (1.0, 0.7, 0.3)), 0.2, True, f0, f1)
    _aimed(c, tag + "_Key", "AREA", (4.1, 2.7, 2.1), (5.4, 0.7, 0.65), 130, (1.0, 0.82, 0.62), 1.0)
    _aimed(c, tag + "_RimL", "SPOT", (6.5, 0.15, 1.7), (5.6, 0.6, 0.75), 290, (0.75, 0.85, 1.0), 0.25, 55)
    _aimed(c, tag + "_RimR", "SPOT", (4.2, 0.15, 1.7), (5.0, 0.6, 0.75), 240, (0.75, 0.85, 1.0), 0.25, 55)


def _back_bench(c, tag, top=0.292):
    """A booth bench on the far side of the table for Dot and Emma to stand on (they were perched in the air), in the
    booth's own material, shown only in this shot."""
    import bpy
    O = c.ST.O; x0, x1, y0, y1 = 4.62, 6.32, 0.12, 0.62
    v = [(x, y, z) for z in (0.0, top) for y in (y0, y1) for x in (x0, x1)]
    fcs = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    me = bpy.data.meshes.new(tag + "_BackBench"); me.from_pydata([(O.x + a, O.y + b, O.z + z) for a, b, z in v], [], fcs); me.update()
    ob = bpy.data.objects.new(tag + "_BackBench", me); c.S.collection.objects.link(ob)
    src = bpy.data.objects.get("Cube.019")
    if src and src.active_material: me.materials.append(src.active_material)
    for f, h in ((c.ST.f0 - 1, True), (c.ST.f0, False), (c.ST.f1 + 1, True)):
        ob.hide_render = h; ob.hide_viewport = h; ob.keyframe_insert("hide_render", frame=f); ob.keyframe_insert("hide_viewport", frame=f)


def fx_T10_booth(c, T):
    _blur(c); _shakes_jump(c, HIT10, [(0.14, 0.00, 0.22), (0.12, 0.03, -0.18), (0.15, 0.015, 0.24)], {0: (-0.12, 0.2), 1: (0.12, 0.24), 2: (0.0, 0.3)}); _diner_lights(c, "T10")
    _back_bench(c, "T10")
    for o in [o for o in c.S.objects if o.name.startswith("JackGim_hood_string")]:   # the hoodie strings poke out under his body when seated: hidden for this shot only
        for f, h in ((c.ST.f0 - 1, False), (c.ST.f0, True), (c.ST.f1 + 1, False)): o.hide_render = h; o.hide_viewport = h; o.keyframe_insert("hide_render", frame=f); o.keyframe_insert("hide_viewport", frame=f)
    _aimed(c, "T10_TablePool", "SPOT", (5.3, 0.75, 2.4), (5.3, 0.75, 0.75), 220, (1.0, 0.86, 0.62), 0.15, 38)   # warm pool on the tabletop: lifts it off the white tiles


def fx_T11_shakes(c, T):
    _back_bench(c, "T11")
    _aimed(c, "T11_EmmaKicker", "SPOT", (6.7, 0.05, 1.05), (5.92, 0.34, 0.5), 140, (1.0, 0.9, 0.78), 0.2, 40)   # separates Emma from the red booth
    _blur(c); _shakes_jump(c, HIT11, [(0.10, 0.04, -0.18), (0.08, 0.00, 0.15), (0.12, 0.02, 0.20)], {2: 0.19})  # pink slid off Dot's face for this angle; _diner_lights(c, "T11")


def _follow_cam(c, cam, f0, f1):
    """T12 camera: a trailing dolly keyed on every frame from Jack's real path (sampled from his keyed root), smoothed,
    easing to a stop before the leap so he jumps up and across a still frame; the aim filters toward him (a motivated tilt
    up on the leap). Low lens height and look-ahead keep the board's question in frame."""
    import bpy
    from mathutils import Vector
    S = c.S; root = c.GIM["JackGim"]["root"]; P = {}
    for f in range(f0, f1 + 1): S.frame_set(f); P[f] = root.matrix_world.translation.copy()
    d = (P[f1] - P[f0]).xy.normalized(); D = Vector((d.x, d.y, 0)); R = Vector((d.y, -d.x, 0)); fl = 0.7 * 24; fh = 1.3 * 24
    def tau(f):                                                  # camera clock: Jack's time until 0.7 s, eased to a stop at 1.0 s
        t = (f - f0) / 24.0                                     # the dolly runs at 0.6x Jack's pace, so he pulls away from the lens
        if t <= 0.55: return 0.6 * t
        u = min(1.0, (t - 0.55) / 0.9); return 0.33 + 0.54 * (u - u * u / 2)      # a long ease-out into the stop
    def at(t): f = f0 + t * 24.0; a = int(f); b = min(f1, a + 1); return P[max(f0, min(f1, a))].lerp(P[b], f - a) if a < f1 else P[f1].copy()
    cd = cam.data; cam.animation_data_clear(); cd.animation_data_clear(); cd.lens = 30; prev = None; aim = None
    for f in range(f0 - 12, f1 + 13):
        ff = max(f0, min(f1, f)); j = at(tau(ff)); j.z = 0.0
        t = (ff - f0) / 24.0; back = 3.2 - 0.8 * life.ease((t - 0.55) / 0.9)
        loc = j - D * back + R * 0.5 + Vector((0, 0, 0.68))
        hold = P[f1] + Vector((-0.3, 0, 1.12)); w_ = life.ease((t - 0.55) / 0.9); want = (P[ff] + D * 1.2).lerp(hold, w_); want.z = P[f1].z + 0.72 + 0.38 * w_   # tilt rises once with the stop, to take in the board
        aim = want if aim is None else aim.lerp(want, 0.35)
        cam.location = loc; q = (aim - loc).to_track_quat("-Z", "Y"); e = q.to_euler("XYZ", prev) if prev else q.to_euler("XYZ"); prev = e; cam.rotation_euler = e
        cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f)
    cd.dof.use_dof = True; cd.dof.focus_object = root; cd.dof.aperture_fstop = 5.6


def _push_cam(cam, O, keys, f0, f1, jolt=None):
    """Forward-only push keyed on every frame: still on the cut, eases in, eases out on the last frame, held on the handles
    (the stock two keys sit 12 frames outside the cut, so on screen they played as a drift that seemed to back out)."""
    from mathutils import Vector
    (p0, q0, l0), (p1, q1, l1) = keys[0], keys[-1]; O = Vector(O); cam.animation_data_clear(); cam.data.animation_data_clear(); prev = None
    for f in range(f0 - 12, f1 + 13):
        u = life.ease((min(f1, max(f0, f)) - f0) / max(1, f1 - f0)); p = O + Vector(p0).lerp(Vector(p1), u); q = O + Vector(q0).lerp(Vector(q1), u)
        if jolt is not None and f >= jolt: v = (f - jolt) / 24.0; p = p + Vector((0, 0, -0.025 * math.exp(-v * 14) * math.cos(v * 55)))   # the hit shakes the frame
        cam.location = p; e = (q - p).to_track_quat("-Z", "Y").to_euler("XYZ", prev) if prev else (q - p).to_track_quat("-Z", "Y").to_euler("XYZ"); prev = e; cam.rotation_euler = e
        cam.data.lens = l0 + (l1 - l0) * u
        cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f); cam.data.keyframe_insert("lens", frame=f)


def _patch_camera(c):
    """The shot cameras are made after the fx hooks run, so wrap the builder once: for T12 only, re-key its camera."""
    import sys
    for m in list(sys.modules.values()):
        f = getattr(m, "camera", None)
        if not (callable(f) and hasattr(m, "TRAILER") and hasattr(m, "build_timeline")) or getattr(f, "_c_wrapped", False): continue
        def wrapped(cc, name, O, keys, f0, f1, focus, fstop, _f=f):
            o = _f(cc, name, O, keys, f0, f1, focus, fstop)
            if name == "T12_arena": _follow_cam(cc, o, f0, f1)
            elif name in ("T10_booth", "T11_shakes"): _push_cam(o, O, keys, f0, f1, f0 + round(HIT10 * 24) if name == "T10_booth" else None)
            return o
        wrapped._c_wrapped = True; m.camera = wrapped


def _ground_follow(c, names, f0, f1, probe=0.4):
    """Raise each gim's root wherever its lowest foot point sits under the surface beneath it (the answer pads stand
    14 cm proud of the floor). The ray starts just above the foot, so a table overhead is never taken for the ground."""
    import bpy
    from mathutils import Vector
    S = c.S; skip = set(names) | set(c.GIM.keys())
    feet = {n: [o for o in S.objects if o.name in (n + "_footL", n + "_footR")] for n in names}
    need = {n: {} for n in names}
    for f in range(f0, f1 + 1):
        S.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
        for n in names:
            lift = 0.0
            for o in feet[n]:
                oe = o.evaluated_get(dg); me = oe.to_mesh()
                if me.vertices:
                    mw = oe.matrix_world; low = min((mw @ v.co for v in me.vertices), key=lambda v: v.z); org = low + Vector((0, 0, probe))
                    for _ in range(8):
                        hit, loc, nn, idx, ob, mx = S.ray_cast(dg, org, Vector((0, 0, -1)), distance=probe + 0.5)
                        if not hit: break
                        if ob.name.split("_")[0] in skip or "foot" in ob.name or "_body" in ob.name: org = loc - Vector((0, 0, 0.002)); continue
                        lift = max(lift, loc.z + 0.004 - low.z); break
                oe.to_mesh_clear()
            need[n][f] = lift
    for n in names:                                               # hold the lift a few frames either side, eased, so the step up reads as a step
        r = c.GIM[n]["root"]; L = need[n]
        sm = {f: max(L.get(g, 0.0) * (1.0 - abs(g - f) / 4.0) for g in range(f - 3, f + 4)) for f in range(f0, f1 + 1)}
        if max(sm.values()) <= 0.0: continue
        for f in range(f0, f1 + 1):
            if sm[f] <= 0.0: continue
            S.frame_set(f); r.location.z += sm[f]; r.keyframe_insert("location", index=2, frame=f)


def fx_T12_arena(c, T):
    import bpy
    from mathutils import Vector
    _patch_camera(c); _blur(c); ST = c.ST; f0, f1 = ST.f0, ST.f1; bpy.context.view_layer.update()
    for i, p in enumerate(c.H["pads"]):                          # answer pads glow up on whoever stands on them
        w = p.matrix_world.translation; _light(c, "T12_PadGlow%d" % i, "POINT", (w.x, w.y, w.z + 0.22), 45, _emis_col(p), 0.6, False, f0, f1)
    for i, b in enumerate(c.H.get("bolts", [])[:6]):
        w = b.matrix_world.translation; _light(c, "T12_BoltGlow%d" % i, "POINT", tuple(w), 6, (1.0, 0.85, 0.3), 0.15, False, f0, f1)
    _light(c, "T12_PadBKey", "SPOT", (PAD_B[0] - 1.2 + ST.O.x, PAD_B[1] - 2.0 + ST.O.y, 3.2 + ST.O.z), 260, (1.0, 0.92, 0.82), 0.3, True, f0, f1, rot=(0.62, 0, -0.54))  # warm key on the hero's landing
    _aimed(c, "T12_HeroRim", "SPOT", (-0.6, 4.4, 1.6), (-1.2, 2.45, 0.5), 900, (1.0, 0.68, 0.38), 0.3, 35)
    if "exit_glow" in c.H:
        w = c.H["exit_glow"].matrix_world.translation; _light(c, "T12_ExitGlow", "AREA", (w.x - 0.1, w.y, w.z), 25, (0.4, 1.0, 0.6), 1.2, True, f0, f1, rot=(0, pi / 2, 0))
    _ground_follow(c, [n for n in ("JackGim", "EmmaGim", "WilliamGim", "QuizmasterQ", "Astro", "Pumpkin", "Rocketeer") if n in c.GIM], f0, f1)   # feet on the pad tops, not through them
