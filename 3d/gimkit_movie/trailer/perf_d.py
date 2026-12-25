"""Trailer performances, group D (fog and finale): T13_lamp_dies .. T19_quiet. One act_<shot>(T) per shot returns {actor: Act};
T is the shot length in seconds and positions are set-local. fx_<shot>(c, T) runs after the shot is keyed: it adds the real
lights that match glowing meshes (EEVEE does not light the scene from emissive surfaces) and sets motion blur to start on
the frame. The Act API (go / pose / look / eyes / expr / blink / calm / do / after) is documented on gk_anim.Act.

Gim control dict D (in do() hooks): fwd/side/twist lean (rad), sq squash (+) / stretch (-), dz dx dy body offset, eye_x eye_y,
blink 0..1, expr, eye_w {shape key: w}, acc_p acc_r accessory drag, feet[0..1] {fwd out lift pitch roll yaw}, root {dx dy dz pitch roll yaw}."""
import math
from gk_anim import Act
import gk_life as life
pi = math.pi; N, E, W, So = pi / 2, 0.0, pi, -pi / 2
ease, env, spring, bell = life.ease, life.env, life.spring, life.bell
FPS = 24


def smooth(t, t0, t1): return ease((t - t0) / (t1 - t0)) if t1 > t0 else float(t >= t0)
def accel(p=2.2):
    """Warp for a start from rest: slow off the mark, then flat out (u' = u^p blended to linear)."""
    return lambda u: (u ** p) * (1 - u) + u * u if u < 1 else 1.0
def decel(p=2.0):
    """Warp for a run that brakes to a stop: full speed in, the last part eaten up fast then slowing."""
    return lambda u: 1 - (1 - u) ** p


# ---------------------------------------------------------------- T13_lamp_dies: the last lamp flickers and fails (no actors)
def act_T13_lamp_dies(T): return {}


# ---------------------------------------------------------------- T14_dot_sees: close on Dot looking up. Eyes first, then the body.
def act_T14_dot_sees(T):
    def dot(D, t, k):
        e = smooth(t, 0.06, 0.24); up = smooth(t, 0.30, 0.78)     # eyes snap up first; the body follows, late and slow
        D["eye_x"] = 0.85 * e; D["eye_y"] = 1.0 * e
        D["fwd"] += -0.24 * up + 0.04 * spring(t, 0.78, 1, 7, 5)   # weight rocks back onto the heels, a small settle
        D["sq"] += -0.06 * up + 0.04 * bell(t, 0.0, 0.3)          # a tiny gather (breath held), then she draws up tall
        D["side"] += 0.09 * up; D["twist"] += 0.28 * up + 0.03 * spring(t, 0.78, 1, 8, 5)
        D["eye_w"] = {"wide": 0.2 + 0.7 * smooth(t, 0.2, 0.45)}
        b = smooth(t, 0.82, 1.08)                                # one foot eases back half a step (weight off it first)
        D["feet"][1].update(fwd=-0.035 * b, lift=0.03 * bell(t, 0.82, 1.08), pitch=-0.12 * bell(t, 0.82, 1.08))
        D["acc_p"] += -0.18 * up + 0.08 * spring(t, 0.78, 1, 9, 5)  # the cap lags the lean
        D["sq"] += 0.03 * bell(t, 0.85, 1.25)                     # and the held breath lets go
    return {"Dot": Act(35.0, -0.1, So - 0.62, "stand").calm(0.1, blinks=False).blink(0.92).do(dot)}


# ---------------------------------------------------------------- T15_dot_runs: Dot runs at the lens, the fog surging behind
def act_T15_dot_runs(T):
    def dot(D, t, k):
        a = bell(t, 0.0, 0.42)                                   # anticipation: drop and coil back before the push-off
        D["sq"] += 0.22 * a; D["fwd"] += -0.14 * a + 0.22 * smooth(t, 0.3, 0.6)    # then pitch hard into the run
        D["dz"] += 0.03 * abs(math.sin(k["ph"] * 2 * pi)) * smooth(t, 0.4, 0.7)
        D["acc_p"] += 0.25 * a
        g = env(t, 1.15, 1.75, 0.15, 0.25)                       # one glance back over the shoulder at the fog, mid-run
        D["twist"] += 0.32 * g; D["eye_x"] += 1.1 * g; D["side"] += 0.05 * g
        D["eye_w"] = {"wide": 0.7}
        D["root"]["roll"] += 0.035 * math.sin(t * 9.0) * smooth(t, 0.4, 0.7)   # a scramble, not a march
    return {"Dot": Act(33.6, 0.1, W - 0.15, "scared").calm(0.0)
            .go(0.2, T + 0.25, 29.7, -0.5, "run", warp=accel(2.0)).do(dot)}


# ---------------------------------------------------------------- T16_kids_run: three abreast, flat out, each with their own gait
def act_T16_kids_run(T):
    def jack(D, t, k):                                           # the leader: low, driving, steady
        D["fwd"] += 0.22; D["sq"] += 0.03 + 0.05 * math.sin(k["ph"] * 4 * pi); D["eye_w"] = {"wide": 0.3}
    def emma(D, t, k):                                           # the athlete: light, high bounce, long floating steps
        D["dz"] += 0.05 * abs(math.sin(k["ph"] * 2 * pi)); D["fwd"] += 0.18; D["sq"] -= 0.06 * abs(math.sin(k["ph"] * 2 * pi)); D["acc_r"] *= 1.5; D["eye_w"] = {"angry": 0.35}
    def will(D, t, k):                                           # the straggler: upright, wobbling, looks back once
        D["fwd"] += 0.12; D["sq"] += 0.06 * abs(math.cos(k["ph"] * 2 * pi)); D["side"] += 0.06 * math.sin(t * 13.0 + 0.7)
        g = env(t, 0.45, 0.95, 0.12, 0.2); D["twist"] -= 0.35 * g; D["eye_x"] -= 1.0 * g; D["eye_w"] = {"wide": 0.8}
    return {"JackGim": Act(31.3, 0.25, W).calm(0).go(0, T + 0.2, 27.3, 0.12, "run").do(jack),
            "EmmaGim": Act(32.6, 1.75, W - 0.05).calm(0).go(0, T + 0.2, 28.4, 1.6, "run").do(emma),
            "WilliamGim": Act(32.6, -1.2, W + 0.04).calm(0).go(0, T + 0.2, 28.9, -1.45, "run").do(will)}


# ---------------------------------------------------------------- T17_fogged: purple eyes open inside the smoke
EYE_OPEN = (0.42, 0.52)
def act_T17_fogged(T):
    def fog(D, t, k):
        o = smooth(t, *EYE_OPEN)
        D["blink"] = max(D["blink"], (1.0 - o) * (0.9 - 0.1 * smooth(t, 0.1, 0.4)))   # slits held, then a snap open
        sn = spring(t, EYE_OPEN[1], 1, 14, 6)
        D["fwd"] += 0.06 * smooth(t, 0.1, 1.0) + 0.02 * math.sin(t * 3.1)
        D["sq"] += 0.02 * math.sin(t * 2.4)                       # a slow, heavy breath
        D["dz"] += 0.012 * math.sin(t * 2.0 + 0.5)
        D["eye_w"] = {"angry": 0.4 + 0.4 * smooth(t, 0.6, 1.0), "wide": max(0.0, 0.6 * sn)}
        D["fwd"] += 0.05 * smooth(t, 0.55, 1.2); D["sq"] -= 0.04 * max(0.0, sn)
        D["eye_y"] -= 0.15
    def brows(stage, name, ch, f, t):
        g = ch["g"]
        if getattr(g, "brows", None): g.brows_set(angle=0.1 + 0.25 * smooth(t, 0.55, 1.0)); [b.keyframe_insert("rotation_euler", frame=f) or b.keyframe_insert("location", frame=f) for b in g.brows]
    return {"Fogged1": Act(35.75, 0.12, W + 0.12, "stand").calm(0, blinks=False)
            .go(0.05, T + 0.3, 35.2, 0.06, "sneak").look(0.6, T + 1, -0.12, 0.05).do(fog).after(brows)}


# ---------------------------------------------------------------- T18_stand: they skid in, turn, and close ranks
def act_T18_stand(T):
    def kid(lean, brace, ex, inward, glance=None):
        def h(D, t, k):
            s = bell(t, brace - 0.25, brace + 0.18)               # brake: sit back hard against the momentum, feet dug in
            D["fwd"] += -0.30 * s; D["sq"] += 0.10 * s
            set_ = smooth(t, brace + 0.55, brace + 0.95)            # then plant a wide stance and lean in toward the fog
            st = bell(t, brace + 0.55, brace + 0.95)
            if not k["gait"] and not k["air"]:
                D["feet"][0].update(out=D["feet"][0]["out"] + 0.04 * set_, lift=D["feet"][0]["lift"] + 0.04 * st)
                D["feet"][1].update(out=D["feet"][1]["out"] + 0.04 * set_, lift=D["feet"][1]["lift"] + 0.04 * bell(t, brace + 0.7, brace + 1.05))
            D["fwd"] += lean * set_; D["sq"] += 0.03 * set_; D["side"] += inward * set_   # close ranks: each leans in toward the middle
            D["eye_w"] = {ex: 0.2 + 0.7 * set_}
            D["acc_p"] += 0.3 * spring(t, brace + 0.05, 1, 10, 4)
            br = math.sin(t * k["per"].breath * 2.2 + k["per"].ph[0])          # held ground is not frozen: hard breathing,
            D["sq"] += 0.045 * br * set_; D["side"] += 0.04 * math.sin(t * 2.3 + k["per"].ph[2]) * set_; D["fwd"] += 0.04 * math.sin(t * 1.7 + k["per"].ph[1]) * set_   # weight rocking
            if glance: g = env(t, glance[0], glance[1], 0.1, 0.15); D["eye_x"] += glance[2] * g      # a look to a friend for courage
        return h
    # run in away from the lens, brake, hop-turn to face the fog; each kid lands and turns on their own beat
    J = Act(29.95, 0.05, W).calm(0.25).go(0, 0.40, 29.0, 0.07, "run", warp=decel(2.2)).hop(0.58, 0.07, 0.24).face(0.56, -0.2).look(1.0, T + 1, 0.0, 0.08).do(kid(0.10, 0.40, "angry", 0.0))
    E_ = Act(29.85, -0.82, W + 0.08).calm(0.25).go(0, 0.55, 28.8, -0.98, "run", warp=decel(2.0)).hop(0.74, 0.08, 0.24).face(0.72, 0.0).look(1.2, T + 1, 0.1, 0.05).do(kid(0.12, 0.55, "angry", 0.05, (1.95, 2.5, -0.7)))
    Wl = Act(30.0, 1.35, W - 0.1).calm(0.3).go(0, 0.72, 28.7, 1.68, "run", warp=decel(1.8)).hop(0.96, 0.06, 0.26).face(0.94, -0.45).look(1.5, T + 1, -0.1, 0.1).do(kid(0.05, 0.72, "wide", -0.05, (1.75, 2.15, 0.9)))
    return {"JackGim": J, "EmmaGim": E_, "WilliamGim": Wl}


# ---------------------------------------------------------------- T19_quiet: one breath and one look up, nothing else
def act_T19_quiet(T):
    def dot(D, t, k):
        br = bell(t, 0.55, 1.45)                                   # one clear breath: rise and squash back down
        D["sq"] += -0.07 * br + 0.03 * bell(t, 1.2, 1.6); D["dz"] += 0.015 * br
        D["fwd"] += 0.08 - 0.04 * br - 0.16 * smooth(t, 1.62, 2.1) + 0.02 * spring(t, 2.1, 1, 8, 5)   # then the body follows the eyes up
        D["twist"] -= 0.18 * smooth(t, 1.6, 2.1)
        D["acc_p"] += -0.03 * br
    return {"Dot": Act(-0.35, 2.45, 2.85, "sad").calm(0, blinks=False)
            .eyes(0.0, 1.45, 0.0, -0.3).blink(0.35).eyes(1.45, T + 1, -0.9, 0.6).look(1.62, T + 1, -0.45, 0.4).do(dot)}


# ================================================================ fx: real lights for glowing things, motion blur on the frame
def _blur(c): c.S.render.motion_blur_position = "START"
def _pt(c, name, loc, energy, col, r=0.05, parent=None):
    import bpy
    d = bpy.data.lights.new(name, "POINT"); d.energy = energy; d.color = col; d.shadow_soft_size = r
    o = bpy.data.objects.new(name, d); c.S.collection.objects.link(o)
    if parent is not None: o.parent = parent
    o.location = loc; o.visible_camera = False; return o
def _vis(c, o, T):
    """Only on inside this shot (the timeline is shared by every shot)."""
    f0 = c.f0; f1 = c.f0 + int(round(T * FPS))
    for f, v in ((f0 - 1, True), (f0, False), (f1, False), (f1 + 1, True)): o.hide_render = v; o.keyframe_insert("hide_render", frame=f)
def _eye_lights(c, T, name, energy, col, keys=None):
    """A small point light in front of each eye of gim `name`, riding the eyes."""
    g = c.ST.G[name]["g"]; ey = g.eyes; out = []
    from mathutils import Vector
    bb = [Vector(v) for v in ey.bound_box]; lo = Vector([min(v[i] for v in bb) for i in range(3)]); hi = Vector([max(v[i] for v in bb) for i in range(3)])
    for sgn in (1, -1):
        p = Vector(((lo.x + hi.x) / 2 + 0.25 * (hi.x - lo.x) + 0.04, (lo.y + hi.y) / 2 + sgn * 0.25 * (hi.y - lo.y), (lo.z + hi.z) / 2))
        o = _pt(c, "EyeLight_" + name, p, energy, col, 0.02, ey); _vis(c, o, T); out.append(o)
        for t, e in keys or (): o.data.energy = e; o.data.keyframe_insert("energy", frame=c.f0 + int(round(t * FPS)))
    return out
def _fog_lights(c, T, n=4):
    """Soft violet points inside the fog bank, riding FogFront (the smoke's faint glow and the voxels)."""
    import bpy
    F = next(o for o in c.new if o.name.split(".")[0] == "FogFront"); out = []
    for i, (x, y, z, e) in enumerate(((39.2, -1.8, 0.6, 30), (39.6, 1.6, 1.1, 30), (40.4, -0.2, 2.4, 40), (38.9, 0.4, 0.25, 18))[:n]):
        o = _pt(c, "FogLight", (x, y, z), e, (0.55, 0.3, 1.0), 0.6, F); _vis(c, o, T); out.append(o)
    return out

STUTTER = ((0, 120), (0.20, 120), (0.24, 8), (0.29, 8), (0.31, 110), (0.42, 95), (0.45, 0), (0.53, 0), (0.56, 70), (0.64, 140), (0.68, 3), (0.74, 25), (0.78, 0))
def _rekey(c, owner, path, T, keys, scale=1.0, index=-1):
    """Replace the keys of owner.path inside this shot with keys [(shot s, value)] (constant steps: a dying bulb does not fade)."""
    f0, f1 = c.f0, c.f0 + int(round(T * FPS)); idb = owner.id_data; fp = owner.path_from_id(path) if owner != idb else path; ad = idb.animation_data
    if ad and ad.action:
        for fc in ad.action.fcurves:
            if fc.data_path == fp:
                for kp in [k for k in fc.keyframe_points if f0 <= k.co.x <= f1][::-1]: fc.keyframe_points.remove(kp)
    pf, pv = None, None                                          # steps, not ramps (Stage.finish makes every key linear, so hold with a twin key)
    for t, v in keys:
        f = f0 + int(round(t * FPS))
        if pv is not None and f - 1 > pf: setattr(owner, path, pv * scale); owner.keyframe_insert(path, frame=f - 1)
        setattr(owner, path, v * scale); owner.keyframe_insert(path, frame=f); pf, pv = f, v
def _area(c, name, loc, tgt, energy, col, size, T, keys=None):
    import bpy
    from mathutils import Vector
    O = c.ST.O; d = bpy.data.lights.new(name, "AREA"); d.energy = energy; d.color = col; d.size = size
    o = bpy.data.objects.new(name, d); c.S.collection.objects.link(o); o.location = O + Vector(loc); o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); o.visible_camera = False; _vis(c, o, T)
    for t, e in keys or (): d.energy = e; d.keyframe_insert("energy", frame=c.f0 + int(round(t * FPS)))
    return o

def fx_T13_lamp_dies(c, T):
    _blur(c); _fog_lights(c, T)
    L = next(o for o in c.new if o.name.split(".")[0] == "DyingLamp").data; _rekey(c, L, "energy", T, STUTTER)
    ei = c.H["edge_lamp"].data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    _rekey(c, ei, "default_value", T, STUTTER, 1 / 55)
    b = c.H["edge_lamp"].data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Base Color"]; c0 = tuple(b.default_value)
    for t, k in ((0, 1.0), (0.74, 1.0), (0.8, 0.28), (T, 0.28)):       # the dead globe goes grey, not lit-looking
        b.default_value = (c0[0] * k, c0[1] * k, c0[2] * k, 1); b.keyframe_insert("default_value", frame=c.f0 + int(round(t * FPS)))
def fx_T14_dot_sees(c, T):
    _blur(c); _fog_lights(c, T)
    _area(c, "FogRim", (36.6, 1.2, 1.4), (35.0, -0.1, 0.4), 90, (0.55, 0.32, 1.0), 1.2, T)            # cool purple rim from the fog
    _area(c, "LampLast", (37.6, -0.6, 2.4), (35.0, -0.1, 0.5), 0, (1.0, 0.62, 0.3), 0.3, T, [(0, 40), (0.12, 40), (0.16, 4), (0.22, 30), (0.3, 0)])   # the lamp's last gasp on her face
def fx_T15_dot_runs(c, T):
    _blur(c); _fog_lights(c, T)
    _area(c, "FogRimRun", (34.5, 1.2, 1.2), (30.5, -0.4, 0.4), 160, (0.55, 0.32, 1.0), 2.0, T)        # cool fog rim on her back edge
def fx_T16_kids_run(c, T):
    _blur(c); _fog_lights(c, T)
    _area(c, "TownRim", (25.0, 0.2, 1.6), (29.5, 0.2, 0.4), 120, (1.0, 0.6, 0.3), 3.0, T)             # warm town light on their fronts
    _area(c, "FogRimKids", (33.0, 0.2, 1.3), (29.0, 0.2, 0.4), 220, (0.55, 0.32, 1.0), 3.0, T)          # cool fog rim separates them from the fog
def fx_T17_fogged(c, T):
    _blur(c); _fog_lights(c, T)
    o0, o1 = EYE_OPEN; _eye_lights(c, T, "Fogged1", 0.0, (0.62, 0.3, 1.0), [(0, 0.15), (o0, 0.15), (o1, 4.0), (T, 4.5)])
    _area(c, "FogTopRim", (36.4, 0.6, 1.4), (35.3, 0.1, 0.5), 60, (0.55, 0.45, 1.0), 0.8, T)
    for n in ("WarmKey", "WarmFill"):                                     # in the smoke the eyes are the light: the warm town key drops away
        L = next(o for o in c.new if o.name.split(".")[0] == n).data; e = L.energy
        for f, v in ((c.f0 - 1, e), (c.f0, e * 0.15), (c.f0 + int(round(T * FPS)), e * 0.15), (c.f0 + int(round(T * FPS)) + 1, e)): L.energy = v; L.keyframe_insert("energy", frame=f)
        L.energy = e
def fx_T18_stand(c, T):
    _blur(c); _fog_lights(c, T)
    _area(c, "FogFace", (32.6, 0.6, 1.0), (29.0, 0.2, 0.4), 140, (0.55, 0.34, 1.0), 3.0, T)            # they face the fog: its cool glow on their fronts
def fx_T19_quiet(c, T):
    _blur(c)
    _area(c, "SignKey", (0.0, 4.4, 2.2), (-0.35, 2.45, 0.35), 45, (1.0, 0.78, 0.5), 1.2, T)            # warm spill from the lit sign
    _area(c, "NightRim", (0.8, 3.6, 1.2), (-0.35, 2.45, 0.35), 25, (0.5, 0.62, 1.0), 0.8, T)
