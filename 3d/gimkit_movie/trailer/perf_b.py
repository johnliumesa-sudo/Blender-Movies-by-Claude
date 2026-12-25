"""Trailer performances, worker B: T07_backstage, T08_clock_out, T09_chase.
One act_<shot>(T) per shot returns {actor: Act}; T is the shot length in seconds and positions are set-local.
fx_<shot>(c, T) runs after the shot is keyed: practical lights for the glowing meshes (EEVEE does not light the scene from
emissive surfaces), motion blur from the frame start, and the T09 framing fix (the near lamp post is taken out for that shot).
The Act API (go / pose / look / eyes / expr / blink / calm / do / after) is documented on gk_anim.Act."""
import math
from gk_anim import Act
pi = math.pi; N, E, W, So = pi / 2, 0.0, pi, -pi / 2


# ------------------------------------------------------------------ small acting helpers (gim control dict D, see Stage._gim2)
def damp(t, t0, amp, freq=7.0, k=3.2):
    """A damped wobble that starts at t0 (0 before it)."""
    if t < t0: return 0.0
    v = t - t0; return amp * math.exp(-k * v) * math.sin(freq * v)


def bump(t, t0, t1, rise=0.25, fall=0.3):
    """0 -> 1 -> 0 envelope over t0..t1 with eased edges."""
    if t <= t0 or t >= t1: return 0.0
    a = min(1.0, (t - t0) / rise, (t1 - t) / fall); return a * a * (3 - 2 * a)


def wobble(events):
    """Unsteady new legs: each (t0, side_amp, fwd_amp) adds a damped side/forward sway and a little squash on the catch."""
    def fn(D, t, k):
        for t0, sa, fa in events:
            D["side"] += damp(t, t0, sa, 6.5, 2.6); D["fwd"] += damp(t, t0 + 0.05, fa, 5.5, 3.0)
            D["sq"] += 0.06 * bump(t, t0 + 0.12, t0 + 0.45, 0.08, 0.25) * (abs(sa) + abs(fa)) / 0.2
            D["acc_p"] += damp(t, t0 + 0.08, 0.5 * (abs(sa) + abs(fa)), 8.0, 2.8)
    return fn


def run_weight(lean=0.12, sq=0.05):
    """A run that reads heavy: extra forward lean while moving, a harder squash on each contact, accessories dragging."""
    def fn(D, t, k):
        if k["gait"] != "run": return
        g = k["gw"]; ph = k["ph"] % 0.5 * 2                      # 0 at each contact, twice per cycle
        D["fwd"] += lean * g; D["sq"] += sq * g * math.exp(-ph * 6.0) - 0.06 * g * math.sin(pi * ph)   # squash on contact, stretch in the air
        D["dz"] += 0.07 * g * math.sin(pi * ph) ** 1.5                                                 # a real push-off bounce
        D["twist"] += 0.06 * g * math.sin(2 * pi * k["ph"]); D["acc_p"] -= 0.15 * g
    return fn


def sprint(duty=0.35, lean=0.2, hop=0.075, phase=0.0):
    """A local sprint gait with a real flight phase (replaces the feet and body bob of the shared run for this actor).
    Each foot is down for `duty` of the cycle (0.35), so twice a cycle both feet are off the ground. A stance foot slides back
    exactly as fast as the body moves (F = stride * duty / 2 / scale), so contacts stay planted. Body: squash on each contact,
    a dip through mid-stance, stretch on the push-off, then up into the flight arc; lean into the run, accessories drag."""
    def fn(D, t, k):
        if k["gait"] != "run" or k["gw"] <= 0: return
        g = k["gw"]; ph = k["ph"] + phase; sc = k["char"]["sc"]; F = k["stride"] * duty / (2 * sc)
        for i_ in (0, 1):
            u = (ph + 0.5 * i_) % 1.0
            if u < duty:                                     # stance: lands heel-first, rolls, pushes off the toe
                q = u / duty; fwd = F * (1 - 2 * q); lift = 0.0; pit = -0.3 * max(0.0, 1 - q / 0.2) + 0.5 * max(0.0, (q - 0.7) / 0.3)
            else:                                            # swing: toe-off, knee-up recovery, reach forward for the next contact
                q = (u - duty) / (1 - duty); e = q * q * (3 - 2 * q); fwd = F * (-1 + 2 * e) + 0.06 * math.sin(pi * q)
                lift = 0.17 * math.sin(pi * q) ** 0.7; pit = 0.55 * (1 - q) - 0.3 * q
            D["feet"][i_].update(fwd=fwd * g, out=0.04 * g, lift=lift * g, pitch=pit * g, roll=0.0, yaw=0.18 * g)
        h = (ph * 2) % 1.0; sd = duty * 2                    # half cycle: one stance (0..sd) then flight (sd..1)
        if h < sd:
            s_ = h / sd; dz = -0.03 * math.sin(pi * s_); sq = 0.14 * math.exp(-s_ * 7.0) - 0.09 * max(0.0, (s_ - 0.6) / 0.4)
            air = 0.0
        else:
            s_ = (h - sd) / (1 - sd); dz = 0.0; sq = -0.09 * (1 - s_) + 0.02 * s_; air = hop * math.sin(pi * s_)
        D["dz"] = dz * g - 0.01; D["sq"] = sq * g; D["root"]["dz"] += air * g
        D["fwd"] = lean * g; D["side"] *= 0.4; D["twist"] = 0.07 * g * math.sin(2 * pi * ph)
        D["acc_p"] = -0.35 * g - 0.12 * g * math.cos(2 * pi * h); D["acc_r"] *= 0.5
    return fn


def chain(*fns):
    def fn(D, t, k):
        for f in fns: f(D, t, k)
    return fn


# ------------------------------------------------------------------ T07_backstage: first moments in gim bodies, tiny in the prop store
# The camera starts low behind them (the LOADING DOCK sign in the top left) and swings round to their left front as they turn
# to gape up at the towering stacks on the left, so the look-up reads on their faces. Jack centre, William left, Emma right.
def lift(t0, amt, dur=0.3):
    """Root lift that grows with a backward look-up tilt: pitching the body back rolls the heel edge under the floor
    (measured 2.5 cm by floorcheck), so the root rises by the same amount as the tilt comes in."""
    def fn(D, t, k):
        q = max(0.0, min(1.0, (t - t0) / dur)); D["root"]["dz"] += amt * q * q * (3 - 2 * q)
    return fn


def act_T07_backstage(T):
    # Jack: a tentative step, the legs nearly go (a big sway he catches), stops, turns and looks all the way up.
    jack = (Act(0.05, 8.15, N + 0.08, "stand").go(0.12, 0.95, 0.1, 8.7, "sneak").calm(0.4)
            .face(1.0, W + 0.45).look(0.95, T, 0.1, 1.0).tilt(1.05, -0.38).tilt(1.95, -0.3, 0.06)
            .do(chain(wobble([(0.35, 0.30, 0.10), (0.75, -0.18, 0.0), (0.98, -0.16, -0.2)]), lift(1.0, 0.032))))
    # William: startles at his own new feet (a squash dip, no float), looks down, shuffles in toward Jack, then turns to us,
    # nervous.
    will = (Act(-1.25, 7.95, N - 0.25, "stand").look(0.0, 0.8, 0.0, -0.6)
            .do(lambda D, t, k: D.__setitem__("sq", D["sq"] + 0.2 * bump(t, 0.12, 0.5, 0.06, 0.25)))
            .go(0.6, 1.35, -0.52, 9.55, "sneak").face(1.4, So - 0.55).look(1.4, T, 0.2, 0.3).tilt(1.6, -0.12).calm(0.5)
            .do(wobble([(0.45, -0.24, 0.14), (1.35, 0.16, -0.1)])))
    # Emma: the steadiest. She looks up first, walks in beside the boys, turns, and keeps looking up, a beat after Jack.
    emma = (Act(1.3, 8.05, N + 0.15, "stand").look(0.1, 1.0, -0.6, 0.55)
            .go(0.5, 1.2, 1.0, 7.95, "sneak").face(1.25, W + 0.65).look(1.2, T, 0.25, 0.9).tilt(1.3, -0.32).calm(0.6)
            .do(chain(wobble([(0.3, 0.12, 0.0), (1.2, -0.14, -0.1)]), lift(1.25, 0.03))))
    return {"JackGim": jack, "WilliamGim": will, "EmmaGim": emma}


# ------------------------------------------------------------------ T08_clock_out: the town at dusk, everyone going home
# Camera (-5.4,-3) looking NE over the fountain; the day board is at (0.3,5.1). Depth layers: right foreground leaving,
# a mid band in front of / beside the fountain, a back band along the far side of the street. Each gim has its own pace,
# start time and business; nobody shares a step.
def antic(t0, dip=0.1, lean=0.12):
    """Anticipation before the first step at t0: sink (squash) and rock back, then tip forward over the lead foot."""
    def fn(D, t, k):
        D["sq"] += dip * bump(t, t0 - 0.32, t0 + 0.06, 0.2, 0.12)
        D["fwd"] += -lean * bump(t, t0 - 0.32, t0 + 0.02, 0.2, 0.1) + 1.3 * lean * bump(t, t0 - 0.02, t0 + 0.45, 0.1, 0.3)
        D["acc_p"] += damp(t, t0 - 0.05, 0.25, 8.0, 3.0)
    return fn


def settle(t1, amt=0.13, sq=0.08):
    """Arrival: the body keeps going over the planted feet (overshoot), squashes onto them and settles back."""
    def fn(D, t, k):
        D["fwd"] += damp(t, t1 - 0.06, amt, 7.0, 3.6); D["sq"] += sq * bump(t, t1 - 0.04, t1 + 0.34, 0.06, 0.26)
        D["acc_p"] += damp(t, t1, 0.35, 8.0, 3.0)
    return fn


def eio(u):                                                   # ease in and out: starts and stops from rest, so no pop
    return u * u * (3 - 2 * u)


def ein(u):                                                   # ease in only: starts from rest, leaves frame at speed
    return u * u * (2 - u) if u < 1 else 1.0


def act_T08_clock_out(T):
    a = {}
    # Clock-out: everyone leaves on their own beat, nobody on the same foot. Each start has an anticipation (sink and rock back),
    # each stop an overshoot and settle. Gaits: Chef's heavy stroll, Dot's skip, Pops' old shuffle (sneak), Coinz late and running,
    # Towngim5's brisk walk, Mama's steady amble already under way.
    # hero pair, left third: Chef Byte heaves off (big sink, slow, heavy), Dot skips beside him, looking up at him.
    a["ChefByte"] = (Act(-2.75, 1.5, -0.85, "stand").go(0.35, T, -1.9, 0.55, "walk", warp=ein).calm(0.6).look(1.2, 2.0, 0.5, 0.0)
                     .do(antic(0.35, 0.14, 0.1)))
    a["Dot"] = (Act(-3.52, 2.24, -0.85, "stand").go(0.2, T, -2.6, 1.27, "walk", warp=ein).hop(0.62, 0.12, 0.28).hop(1.12, 0.1, 0.26)
                .hop(1.6, 0.11, 0.27).look(0.2, 1.3, -0.6, 0.25).do(antic(0.2, 0.08, 0.08)))
    # Mayor Pip stays: seeing people off, two little bows (squash dips) and a turn toward Sprocket.
    a["MayorPip"] = (Act(2.0, 4.05, So - 0.6, "happy").look(0.3, 1.4, -0.4, 0.0).face(1.3, So - 1.0).look(1.5, T, 0.3, 0.0)
                     .do(lambda D, t, k: D.__setitem__("sq", D["sq"] + 0.07 * bump(t, 0.5, 1.0, 0.12, 0.3) + 0.06 * bump(t, 1.75, 2.25, 0.12, 0.3))))
    # Sprocket clocks off late: a stretch (tall), a sink, then sets off past the board.
    a["Sprocket"] = (Act(-0.45, 2.75, E + 0.1, "stand").go(0.9, T, 0.75, 2.95, "walk", warp=ein)
                     .do(chain(lambda D, t, k: D.__setitem__("sq", D["sq"] - 0.14 * bump(t, 0.0, 0.62, 0.2, 0.25)), antic(0.9, 0.1, 0.1))))
    # back band, along the far side of the street, both directions, different speeds.
    a["Mama"] = Act(4.2, -0.2, E + 0.1).go(0.0, T, 6.4, 0.1, "walk")
    a["Pops"] = (Act(0.55, 3.0, E - 0.1, "stand").go(0.45, T, 2.1, 2.85, "sneak", warp=ein).look(0.6, 1.6, -0.5, 0.0)
                 .do(antic(0.45, 0.06, 0.05)))
    a["Coinz"] = (Act(3.6, 3.05, E, "stand").go(0.55, T, 6.9, 2.95, "run", warp=ein).do(antic(0.55, 0.12, 0.14)))
    a["Astro"] = (Act(-3.05, 5.4, E).go(0.0, 1.7, -2.25, 5.5, "walk", warp=lambda u: 1 - (1 - u) ** 2).face(1.75, So + 0.6)
                  .look(1.8, T, -0.7, 0.1).do(settle(1.7)))
    a["Pumpkin"] = (Act(8.5, 2.2, W + 0.1).go(0.0, 1.8, 6.9, 1.9, "walk", warp=lambda u: 1 - (1 - u) ** 2).look(1.85, T, 0.6, 0.0)
                    .do(settle(1.8, 0.11, 0.07)))
    a["Towngim1"] = (Act(-0.6, 4.22, E - 0.2, "stand").look(0.0, 0.8, 0.6, 0.1).go(0.75, T, 0.9, 4.0, "walk", warp=ein)
                     .do(antic(0.75, 0.09, 0.1)))
    a["Towngim5"] = Act(2.6, 1.55, E - 0.1).go(0.1, T, 5.0, 1.3, "walk", warp=lambda u: u + 0.04 * math.sin(2 * pi * u))
    a["Towngim9"] = Act(9.5, 0.6, E).go(0.0, T, 11.3, 0.9, "walk")
    # near the lens, right: one more on the way home crosses close and leaves frame right (foreground layer)
    a["Towngim2"] = Act(-2.15, -1.85, -0.85).go(0.0, 1.3, -1.2, -2.95, "walk").calm(0.3)
    return a


# ------------------------------------------------------------------ T09_chase: the three sprint at the lens, the camera flying back
# Camera runs back along -x from x -3.45 to -7.15 (in-shot), lens 28, low. The three start abreast; Jack leads in the centre,
# Emma on the right, William drops a stride back and crosses behind Jack to the clear left side; he stumbles once and recovers. Bystanders react late.
def bend(a, T, fn, dt=1.0 / 48):
    """Replace a straight go() with a curved route: fn(t) -> Vector (set-local). The gait, facing and planted feet follow it
    (Act._dense is the path the stage samples; the gait entry from go() still sets the run cycle and its timing)."""
    a._dt = dt; a._dense = [fn(k * dt) for k in range(int(T / dt) + 2)]; return a


def act_T09_chase(T):
    from mathutils import Vector
    jack = (Act(1.0, -1.85, W).go(0, T, -5.0, -2.3, "run", warp=lambda u: u + 0.03 * math.sin(pi * u))
            .do(sprint(0.35, 0.4, 0.08, 0.0)))
    def eroute(t):                                           # right lane, wide of William, eases in once clear of the house fronts
        u = max(0.0, min(1.0, t / T)); x = 1.35 - 5.85 * (u - 0.03 * math.sin(pi * u))
        q = max(0.0, min(1.0, (-2.0 - x) / 1.3)); return Vector((x, -4.2 + 1.0 * q * q * (3 - 2 * q), 0.0))
    emma = bend(Act(1.35, -4.2, W).go(0, T, -4.5, -3.2, "run").look(0.9, 1.5, -0.9, 0.0).do(sprint(0.33, 0.36, 0.07, 0.31)), T, eroute)
    # William: starts abreast, between Jack and Emma; slower, he drops back, trips, and once past the fountain cuts left behind
    # Jack (more than a metre behind him, so they never touch) and finishes on the left, in the clear. He trips at ~1.05 s (a pitch
    # forward, a short hop), recovers and pushes to catch up.
    def trip(D, t, k):
        D["fwd"] += 0.28 * bump(t, 0.95, 1.5, 0.08, 0.35); D["sq"] += 0.1 * bump(t, 1.25, 1.55, 0.06, 0.2)
        D["acc_p"] += damp(t, 1.0, 0.5, 9.0, 3.0)
    def wroute(t):
        u = max(0.0, min(1.0, t / T)); x = 0.55 - 4.25 * (u - 0.06 * math.sin(pi * u))
        q = max(0.0, min(1.0, (-1.45 - x) / 1.5)); return Vector((x, -2.95 + 2.15 * q * q * (3 - 2 * q), 0.0))
    will = bend(Act(0.55, -2.95, W).go(0, T, -3.7, -0.8, "run").hop(1.05, 0.1, 0.22).do(chain(sprint(0.37, 0.42, 0.065, 0.62), trip)), T, wroute)
    # bystanders: Chef Byte, down the street, jumps back as they burst past; Pops spins his head after them; Mama, far back, looks.
    chef = (Act(2.65, -4.25, N - 0.3, "stand").hop(0.12, 0.2, 0.32).pose(0.05, "startle").face(0.5, W - 0.5)
            .look(0.55, T, 0.4, 0.0))
    pops = Act(1.8, 2.3, So - 0.2, "stand").look(0.15, 0.9, 0.6, 0.0).look(0.9, T, -0.8, 0.0).face(1.0, So - 0.9)
    mama = Act(5.6, 1.1, W + 0.3, "stand").look(0.35, T, -0.4, 0.0)
    return {"JackGim": jack, "EmmaGim": emma, "WilliamGim": will, "ChefByte": chef, "Pops": pops, "Mama": mama}


# ------------------------------------------------------------------ fx: practical lights, motion blur, framing
def _root(c, key):
    import bpy
    return bpy.data.objects["ROOT_" + key]


def _shot_light(c, key, T, kind, loc, energy, col, size=0.2, tgt=None, name="PracB"):
    """A light in the set's own coordinates, parented to the set root (so it lives in the set's collection) and switched on
    only for this shot (energy keyed, constant)."""
    import bpy
    from mathutils import Vector
    d = bpy.data.lights.new(name, kind); d.color = col
    if kind == "AREA": d.size = size
    else: d.shadow_soft_size = size
    o = bpy.data.objects.new(name, d); c.S.collection.objects.link(o); o.parent = _root(c, key); o.location = loc
    if tgt is not None: o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    o.visible_camera = False
    f0, f1 = c.ST.fr(0), c.ST.fr(T)
    for f, e in ((f0 - 1, 0.0), (f0, energy), (f1, energy), (f1 + 1, 0.0)):
        d.energy = e; d.keyframe_insert("energy", frame=f)
    if d.animation_data and d.animation_data.action:
        for fc in _fcurves(d.animation_data.action):
            for kp in fc.keyframe_points: kp.interpolation = "CONSTANT"
    return o


def _fcurves(act):
    if hasattr(act, "fcurves") and len(act.fcurves): return list(act.fcurves)
    out = []
    for L in getattr(act, "layers", []):
        for s in L.strips:
            for cb in s.channelbags: out += list(cb.fcurves)
    return out


def _blur(c):
    r = c.S.render
    if hasattr(r, "motion_blur_position"): r.motion_blur_position = "START"


def _town_practicals(c, key, T, lamps):
    """Lamp globes, the fountain pool and the energy bolt: each glowing mesh in view gets a real light of its colour."""
    for x, y in lamps:                                       # globes sit at z 2.38; the set already has a few lamp lights at 2.3
        _shot_light(c, key, T, "POINT", (x, y, 2.38), 40, (1.0, 0.78, 0.48), 0.2, name="PracB_Lamp")
    _shot_light(c, key, T, "AREA", (0, 0, 0.55), 35, (0.35, 0.75, 1.0), 2.0, tgt=(0, 0, 3), name="PracB_Pool")
    _shot_light(c, key, T, "POINT", (0, 0, 1.9), 25, (1.0, 0.82, 0.3), 0.15, name="PracB_Bolt")


def _only_this_shot(c, T, o):
    """Key an object's scale so it exists for this shot only (it sits in a set collection shared with other shots)."""
    f0, f1 = c.ST.fr(0), c.ST.fr(T); s0 = o.scale.copy()
    for f, s in ((f0 - 1, (0.0, 0.0, 0.0)), (f0, s0), (f1, s0), (f1 + 1, (0.0, 0.0, 0.0))): o.scale = s; o.keyframe_insert("scale", frame=f)
    for fc in _fcurves(o.animation_data.action):
        for kp in fc.keyframe_points: kp.interpolation = "CONSTANT"


def _dim_emission(c, T, objs, val):
    """Per-shot emission override on these objects' materials (keyed back to the old value outside the shot)."""
    f0, f1 = c.ST.fr(0), c.ST.fr(T); done = set()
    for o in objs:
        for m in getattr(o.data, "materials", []) or []:
            if m is None or m.name in done or not m.node_tree or "Principled BSDF" not in m.node_tree.nodes: continue
            done.add(m.name); inp = m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]; e0 = inp.default_value
            for f, e in ((f0 - 1, e0), (f0, val), (f1, val), (f1 + 1, e0)): inp.default_value = e; inp.keyframe_insert("default_value", frame=f)
            ad = m.node_tree.animation_data
            if ad and ad.action:
                for fc in _fcurves(ad.action):
                    for kp in fc.keyframe_points: kp.interpolation = "CONSTANT"


def fx_T07_backstage(c, T):
    _blur(c)
    import bpy, gk_sets as gs
    # foreground layer: a near-lens crate at the lower left, this shot only
    bpy.ops.mesh.primitive_cube_add(size=1.0); cr = bpy.context.active_object; cr.name = "PracB_FGCrate"
    for u in list(cr.users_collection): u.objects.unlink(cr)
    c.S.collection.objects.link(cr); cr.parent = _root(c, "BACK"); cr.location = (-3.35, 6.65, 0.36); cr.dimensions = (0.72, 0.72, 0.72); cr.rotation_euler = (0, 0, 0.35)
    bv = cr.modifiers.new("bev", "BEVEL"); bv.width = 0.03; bv.segments = 2
    if gs.MAT.get("wood"): cr.data.materials.append(gs.MAT["wood"])
    _only_this_shot(c, T, cr)
    # the half-built floating map (dark disc, its tree and hanging poles) sat dead centre and pulled focus: gone for this shot
    f0, f1 = c.ST.fr(0), c.ST.fr(T)
    for o in c.new:
        p = o.location
        if o.type == "MESH" and abs(p.x) < 4.5 and 21.0 < p.y < 31.0 and p.z > 1.0 and o.parent is not None and o.parent.name.startswith(("BACKSTAGE", "ROOT_")):
            s0 = o.scale.copy()
            for f, sv in ((f0 - 1, s0), (f0, (0.0, 0.0, 0.0)), (f1, (0.0, 0.0, 0.0)), (f1 + 1, s0)): o.scale = sv; o.keyframe_insert("scale", frame=f)
            for fc in _fcurves(o.animation_data.action):
                for kp in fc.keyframe_points: kp.interpolation = "CONSTANT"
            print("T07: hid", o.name, flush=True)
    # the "LOADING DOCK" sign and the shelf work lights read as glowing panels; give the cool sign a real spill and lift the
    # three kids with a soft warm pool so their silhouettes separate from the floor.
    _shot_light(c, "BACK", T, "AREA", (0.1, 9.6, 1.6), 18, (1.0, 0.86, 0.66), 2.5, tgt=(0.0, 8.2, 0.3), name="PracB_KidPool")
    _shot_light(c, "BACK", T, "AREA", (0.0, 5.0, 0.9), 6, (0.55, 0.65, 1.0), 2.0, tgt=(0.0, 8.3, 0.4), name="PracB_Front")
    _shot_light(c, "BACK", T, "SPOT", (-0.9, 10.6, 1.4), 220, (0.75, 0.85, 1.0), 0.3, tgt=(-0.9, 8.2, 0.35), name="PracB_RimWill")
    _shot_light(c, "BACK", T, "SPOT", (0.6, 10.8, 1.5), 160, (1.0, 0.85, 0.7), 0.3, tgt=(0.4, 8.5, 0.35), name="PracB_RimPair")
    _shot_light(c, "BACK", T, "SPOT", (-2.6, 6.6, 2.8), 420, (1.0, 0.8, 0.55), 0.4, tgt=(0.0, 8.4, 0.35), name="PracB_WarmKey")


_HIDDEN = {}                                                  # object name -> (rest scale, rest energy, [hidden frame ranges])


def _hide_for_shot(c, T, pred, tag):
    """Scale set parts (and zero lights) to nothing for this shot only, keyed CONSTANT. Back-to-back shots share a frame at the
    cut (T08 ends on the frame T09 starts), so each object's hidden ranges are merged and its keys rebuilt from scratch: one
    shot's restore key can never land inside the next shot's hide."""
    f0, f1 = c.ST.fr(0), c.ST.fr(T)
    for o in c.new:                                          # set parts sit under roots at the set origin: location is set-local
        if not pred(o): continue
        e = o.data.energy if o.type == "LIGHT" else None
        s0, e0, rs = _HIDDEN.setdefault(o.name, (tuple(o.scale), e, []))
        rs.append((f0, f1)); rs.sort(); m = []
        for r in rs:
            if m and r[0] <= m[-1][1] + 1: m[-1] = (m[-1][0], max(m[-1][1], r[1]))
            else: m.append(r)
        keys = []
        for a0, a1 in m: keys += [(a0 - 1, 1.0), (a0, 0.0), (a1, 0.0), (a1 + 1, 1.0)]
        for idb, path, rest in ((o, "scale", s0), (o.data if o.type == "LIGHT" else None, "energy", e0)):
            if idb is None: continue
            if idb.animation_data and idb.animation_data.action:
                for fc in list(_fcurves(idb.animation_data.action)):
                    if fc.data_path == path:
                        while fc.keyframe_points: fc.keyframe_points.remove(fc.keyframe_points[0])
            for f, w in keys:
                setattr(idb, path, tuple(v * w for v in rest) if path == "scale" else rest * w)
                idb.keyframe_insert(path, frame=f)
            setattr(idb, path, rest)
            for fc in _fcurves(idb.animation_data.action):
                for kp in fc.keyframe_points: kp.interpolation = "CONSTANT"
        print(tag, o.name, "off for the shot", flush=True)


def _kerb_slab(o, x0, x1):
    """The low kerb slabs (0.84 x 0.2 x 0.12 m) along the plaza ring at |y| ~ 2.3: runners' and walkers' feet went through them."""
    d, p = o.dimensions, o.location
    return o.type == "MESH" and d.z < 0.16 and 0.6 < max(d.x, d.y) < 1.0 and min(d.x, d.y) < 0.3 and 2.1 < abs(p.y) < 2.5 and x0 < p.x < x1


def fx_T08_clock_out(c, T):
    # floor test: Pops and Coinz walk the far pavement through two kerb bushes, and the walkers cross ring slabs. Off for the shot.
    _hide_for_shot(c, T, lambda o: (o.name.startswith("Bush") and 0.0 < o.location.x < 7.0 and 2.5 < o.location.y < 4.0)
                   or _kerb_slab(o, -4.5, 9.5), "T08 floor:")
    _dim_emission(c, T, c.H["bolt"].children, 1.2)          # the energy bolt over the fountain read as a blown white blade
    _blur(c); _town_practicals(c, "PLAZA", T, [(-2, -2.9), (2, 2.9), (6, -2.9), (10, 2.9), (-6, 2.9), (-10, -2.9)])
    _shot_light(c, "PLAZA", T, "AREA", (0.3, 4.4, 1.6), 20, (1.0, 0.92, 0.8), 1.6, tgt=(0.3, 5.1, 1.6), name="PracB_Board")


def fx_T09_chase(c, T):
    # faces: a warm lamp-coloured key from frame right (as if from the street lamps on the near kerb) and a cool sky rim behind
    _shot_light(c, "PLAZA", T, "SPOT", (-6.2, -4.6, 1.9), 900, (1.0, 0.72, 0.42), 0.5, tgt=(-2.2, -2.5, 0.45), name="PracB_FaceKey")
    _shot_light(c, "PLAZA", T, "AREA", (4.5, -2.4, 2.2), 260, (0.55, 0.7, 1.0), 2.5, tgt=(-1.0, -2.4, 0.5), name="PracB_SkyRim")
    _dim_emission(c, T, c.H["bolt"].children, 1.5)
    _blur(c); _town_practicals(c, "PLAZA", T, [(6, -2.9), (2, 2.9), (-6, 2.9), (-10, -2.9), (10, 2.9)])
    # framing fix: the lamp post at (-2, -2.9) crossed the frame as the camera flew back past it, and kerb bushes sat in Emma's
    # lane and over the lens. They go for this shot only:
    # every part of it (pole, foot, globe, cap, its light) is scaled to nothing at the first frame and back after the last.
    # floor test: the kerb slabs on the runners' line (Jack crosses one at x=-1.7) and under Pops are off too.
    def gone(o):
        p = o.location
        lamp = abs(p.x + 2.0) < 0.3 and abs(p.y + 2.75) < 0.35 and o.type in ("MESH", "LIGHT")
        shrub = o.name.startswith("Bush") and -7.0 < p.x < 3.5 and p.y < -2.5      # kerb bushes in the runners' lane / over the lens
        return lamp or shrub or _kerb_slab(o, -7.0, 4.0)
    _hide_for_shot(c, T, gone, "T09 framing/floor:")


# ------------------------------------------------------------------ T07 camera: one eased arc, keyed on every frame
# shots.camera() keys two eased ends 12 frames outside the cut. For T07 the swing round to the kids' faces must run as one even
# arc across the whole shot, so after the stock camera is made its keys are replaced by per-frame keys on a circle around the
# group (radius, height, target and angle eased together, smoothstep over the same handles). Only T07's camera is touched.
T07_ARC = dict(centre=(0.0, 8.3), a0=-1.80, a1=-2.24, r0=4.0, r1=4.05, z0=0.48, z1=0.52, t0=(-1.8, 16.0, 2.0), t1=(-0.4, 10.5, 1.45))
def _arc_camera(orig):
    def camera(c, name, O, keys, f0, f1, focus, fstop):
        o = orig(c, name, O, keys, f0, f1, focus, fstop)
        if name != "T07_backstage": return o
        from mathutils import Vector
        A = T07_ARC; o.animation_data_clear(); O = Vector(O); prev = None
        for f in range(f0 - 12, f1 + 13):
            u = (f - (f0 - 12)) / float((f1 + 12) - (f0 - 12)); e = u * u * (3 - 2 * u)
            a = A["a0"] + (A["a1"] - A["a0"]) * e; r = A["r0"] + (A["r1"] - A["r0"]) * e; z = A["z0"] + (A["z1"] - A["z0"]) * e
            p = O + Vector((A["centre"][0] + r * math.cos(a), A["centre"][1] + r * math.sin(a), z))
            q = O + Vector(A["t0"]).lerp(Vector(A["t1"]), e)
            o.location = p; rq = (q - p).to_track_quat("-Z", "Y"); o.rotation_euler = rq.to_euler("XYZ", prev) if prev else rq.to_euler("XYZ"); prev = o.rotation_euler.copy()
            o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)
        return o
    camera._perf_b = True; return camera
import sys as _sys
for _m in ("shots", "__main__"):
    _mod = _sys.modules.get(_m)
    if _mod is not None and hasattr(_mod, "camera") and hasattr(_mod, "build_timeline") and not getattr(_mod.camera, "_perf_b", False):
        _mod.camera = _arc_camera(_mod.camera)
