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
        up = smooth(t, 0.30, 0.75)                               # the body follows the eyes, late and slow
        D["fwd"] += -0.10 * up + 0.025 * spring(t, 0.75, 1, 7, 5)   # weight rocks back onto the heels, a small settle
        D["sq"] += -0.05 * up + 0.03 * smooth(t, 0.0, 0.25) * (1 - up)   # held breath: a tiny gather, then she draws up tall
        D["side"] += 0.03 * up
        D["eye_w"] = {"wide": 0.25 + 0.6 * smooth(t, 0.18, 0.45)}
        b = smooth(t, 0.82, 1.05)                                # one foot eases back half a step (weight off it first)
        D["feet"][1].update(fwd=-0.035 * b, lift=0.03 * bell(t, 0.82, 1.05), pitch=-0.12 * bell(t, 0.82, 1.05))
        D["acc_p"] += -0.12 * up + 0.06 * spring(t, 0.75, 1, 9, 5)  # the cap lags the lean
    return {"Dot": Act(35.0, -0.1, So - 0.62, "stand").calm(0.15, blinks=False)
            .eyes(0.05, T + 1, 0.55, 0.45).look(0.28, T + 1, 0.5, 0.42).blink(0.62).do(dot)}


# ---------------------------------------------------------------- T15_dot_runs: Dot runs at the lens, the fog surging behind
def act_T15_dot_runs(T):
    def dot(D, t, k):
        a = bell(t, 0.0, 0.32)                                   # anticipation: drop and coil before the push-off
        D["sq"] += 0.16 * a; D["fwd"] += -0.06 * a + 0.10 * smooth(t, 0.22, 0.55)   # then pitch into the run
        D["acc_p"] += 0.25 * a
        g = env(t, 1.15, 1.75, 0.15, 0.25)                       # one glance back over the shoulder at the fog, mid-run
        D["twist"] += 0.32 * g; D["eye_x"] += 1.1 * g; D["side"] += 0.05 * g
        D["eye_w"] = {"wide": 0.7}
        D["root"]["roll"] += 0.035 * math.sin(t * 9.0) * smooth(t, 0.4, 0.7)   # a scramble, not a march
    return {"Dot": Act(35.5, 0.12, W - 0.15, "scared").calm(0.0)
            .go(0.12, T + 0.25, 30.4, -0.38, "run", warp=accel(2.0)).do(dot)}


# ---------------------------------------------------------------- T16_kids_run: three abreast, flat out, each with their own gait
def act_T16_kids_run(T):
    def jack(D, t, k):                                           # the leader: low, driving, steady
        D["fwd"] += 0.07; D["sq"] += 0.03; D["eye_w"] = {"wide": 0.3}
    def emma(D, t, k):                                           # the athlete: light, high bounce, long floating steps
        D["dz"] += 0.03 * abs(math.sin(k["ph"] * 2 * pi)); D["fwd"] += 0.03; D["acc_r"] *= 1.5; D["eye_w"] = {"angry": 0.35}
    def will(D, t, k):                                           # the straggler: upright, wobbling, looks back once
        D["fwd"] -= 0.05; D["side"] += 0.06 * math.sin(t * 13.0 + 0.7)
        g = env(t, 0.45, 0.95, 0.12, 0.2); D["twist"] -= 0.35 * g; D["eye_x"] -= 1.0 * g; D["eye_w"] = {"wide": 0.8}
    return {"JackGim": Act(31.5, 0.28, W).calm(0).go(0, T + 0.2, 28.3, 0.12, "run").do(jack),
            "EmmaGim": Act(32.0, 1.2, W - 0.05).calm(0).go(0, T + 0.2, 28.7, 0.95, "run").do(emma),
            "WilliamGim": Act(32.7, -0.82, W + 0.04).calm(0).go(0, T + 0.2, 29.85, -1.02, "run").do(will)}


# ---------------------------------------------------------------- T17_fogged: purple eyes open inside the smoke
EYE_OPEN = (0.28, 0.72)
def act_T17_fogged(T):
    def fog(D, t, k):
        o = smooth(t, *EYE_OPEN); D["blink"] = max(D["blink"], 1.0 - o)  # shut, then the lids part slowly
        D["fwd"] += 0.06 * smooth(t, 0.1, 1.0) + 0.02 * math.sin(t * 3.1)
        D["sq"] += 0.02 * math.sin(t * 2.4)                       # a slow, heavy breath
        D["dz"] += 0.012 * math.sin(t * 2.0 + 0.5)
        D["eye_w"] = {"angry": 0.4 + 0.4 * smooth(t, 0.6, 1.0)}
        D["eye_y"] -= 0.15
    def brows(stage, name, ch, f, t):
        g = ch["g"]
        if getattr(g, "brows", None): g.brows_set(angle=0.1 + 0.25 * smooth(t, 0.55, 1.0)); [b.keyframe_insert("rotation_euler", frame=f) or b.keyframe_insert("location", frame=f) for b in g.brows]
    return {"Fogged1": Act(35.75, 0.12, W + 0.12, "stand").calm(0, blinks=False)
            .go(0.05, T + 0.3, 35.2, 0.06, "sneak").look(0.6, T + 1, -0.12, 0.05).do(fog).after(brows)}


# ---------------------------------------------------------------- T18_stand: they skid in, turn, and close ranks
def act_T18_stand(T):
    def kid(lean, wide, brace, ex):
        def h(D, t, k):
            s = smooth(t, brace - 0.25, brace) * (1 - smooth(t, brace + 0.05, brace + 0.35))   # brake: sit back on the heels
            D["fwd"] += -0.18 * s; D["sq"] += 0.10 * s
            set_ = smooth(t, brace + 0.6, brace + 1.0)                                         # then plant wide and lean in
            D["fwd"] += lean * set_; D["sq"] += 0.04 * set_
            for i in (0, 1):
                if not k["gait"]: D["feet"][i]["out"] += wide * set_
            D["eye_w"] = {ex: 0.2 + 0.7 * set_}
            D["acc_p"] += 0.3 * spring(t, brace + 0.05, 1, 10, 4)
        return h
    # (start, stop) of the run-in, then the hop-turn; each kid lands and turns on their own beat
    J = Act(30.9, 0.15, W).calm(0.25).go(0, 0.42, 29.85, 0.12, "run", warp=decel(2.2)).hop(0.62, 0.07, 0.24).face(0.6, 0.0).go(1.05, 1.45, 29.95, 0.2, "walk").look(1.0, T + 1, 0.0, 0.08).do(kid(0.10, 0.03, 0.42, "angry"))
    E_ = Act(30.8, -0.62, W + 0.08).calm(0.25).go(0, 0.56, 29.35, -0.85, "run", warp=decel(2.0)).hop(0.78, 0.08, 0.24).face(0.76, 0.22).go(1.25, 1.75, 29.5, -0.72, "walk").look(1.2, T + 1, 0.1, 0.05).do(kid(0.12, 0.04, 0.56, "angry"))
    Wl = Act(31.4, 1.2, W - 0.1).calm(0.3).go(0, 0.74, 29.15, 1.45, "run", warp=decel(1.8)).hop(1.0, 0.06, 0.26).face(0.98, -0.2).go(1.45, 1.95, 29.35, 1.28, "walk").look(1.5, T + 1, -0.1, 0.1).do(kid(0.05, 0.02, 0.74, "wide"))
    return {"JackGim": J, "EmmaGim": E_, "WilliamGim": Wl}


# ---------------------------------------------------------------- T19_quiet: one breath and one look up, nothing else
def act_T19_quiet(T):
    def dot(D, t, k):
        br = math.sin(pi * min(1.0, t / 1.5)) ** 2                # one slow breath in and out
        D["sq"] += -0.035 * br; D["dz"] += 0.008 * br; D["fwd"] += 0.06 - 0.03 * br - 0.05 * smooth(t, 1.5, 2.2)
        D["acc_p"] += -0.03 * br
    return {"Dot": Act(0.95, 3.55, N + 0.2, "sad").calm(0, blinks=False)
            .eyes(0.0, 1.3, 0.0, -0.25).blink(0.9).eyes(1.35, T + 1, 0.05, 0.4).look(1.5, T + 1, 0.05, 0.38).do(dot)}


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

def fx_T13_lamp_dies(c, T):
    _blur(c); _fog_lights(c, T)
def fx_T14_dot_sees(c, T):
    _blur(c); _fog_lights(c, T)
def fx_T15_dot_runs(c, T):
    _blur(c); _fog_lights(c, T)
def fx_T16_kids_run(c, T):
    _blur(c); _fog_lights(c, T)
def fx_T17_fogged(c, T):
    _blur(c); _fog_lights(c, T)
    o0, o1 = EYE_OPEN; _eye_lights(c, T, "Fogged1", 0.0, (0.62, 0.3, 1.0), [(0, 0.0), (o0, 0.0), (o1, 1.6), (T, 2.0)])
def fx_T18_stand(c, T):
    _blur(c); _fog_lights(c, T)
def fx_T19_quiet(c, T):
    _blur(c)
