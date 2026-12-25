"""Gimkit movie staging: one timeline, many shots. Actors get an Act (where they go, what they do, when
they talk); the Stage samples every Act and keys the rigs, the gims, the camera and the lights."""
import bpy, math
from mathutils import Vector
import gk_assets as gk
import gk_life as life
import gk_gim as gim
tm = gk.tm
FPS = 24
PARK = Vector((0, -400, 0))
def ease(q): q = max(0.0, min(1.0, q)); return q * q * (3 - 2 * q)
def lerp(a, b, w): return a + (b - a) * w
def wrap(a): return (a + math.pi) % (2 * math.pi) - math.pi

# ------------------------------------------------------------------ human poses: bone -> (pitch, yaw, roll)
BONES = ["Hips", "Spine", "Chest", "Neck", "Head", "Jaw", "UpperArm_L", "UpperArm_R", "ForeArm_L", "ForeArm_R", "Hand_L", "Hand_R",
         "Thigh_L", "Thigh_R", "Shin_L", "Shin_R", "Foot_L", "Foot_R"]
def _base():
    p = {b: (0.0, 0.0, 0.0) for b in BONES}; p["lift"] = 0.0
    p["UpperArm_L"] = (0, 0, -1.27); p["UpperArm_R"] = (0, 0, 1.27); p["ForeArm_L"] = (0, -0.18, 0); p["ForeArm_R"] = (0, 0.18, 0)
    return p
def pose(name, t, ph=0.0, ty=1.0):
    p = _base(); s = math.sin; w = 2 * math.pi * ph
    if name == "stand":
        p["Chest"] = (0.02 * s(t * 1.7), 0, 0); p["Spine"] = (0, 0, 0.015 * s(t * 0.9))
    elif name in ("walk", "sneak", "run"):
        A = {"walk": 0.5, "sneak": 0.4, "run": 0.85}[name]
        for sd, sg in (("L", 0), ("R", math.pi)):
            q = w + sg; bend = (0.15 + 0.55 * A * (1 + math.cos(q + 0.5))) if name != "run" else 0.25 + 0.62 * (1 + math.cos(q + 0.4))
            p[f"Thigh_{sd}"] = (0.08 + A * s(q), 0, 0); p[f"Shin_{sd}"] = (-bend, 0, 0); p[f"Foot_{sd}"] = (0.2 * s(q) - 0.05, 0, 0)
        p["UpperArm_L"] = (-0.55 * A * s(w), 0, -1.27); p["UpperArm_R"] = (0.55 * A * s(w), 0, 1.27)
        e = 0.35 if name != "run" else 1.3
        p["ForeArm_L"] = (0, -e - 0.15 * s(w), 0); p["ForeArm_R"] = (0, e - 0.15 * s(w), 0)
        p["Hips"] = (-0.05 - 0.12 * (name == "run"), -0.07 * s(w), 0); p["Chest"] = (0, 0.09 * s(w), 0); p["lift"] = -0.03 + 0.025 * math.cos(2 * w)
        if name == "sneak":
            p["Hips"] = (-0.38, -0.05 * s(w), 0); p["Neck"] = (0.25, 0, 0); p["lift"] = -0.14 + 0.02 * math.cos(2 * w)
            for sd in "LR": th = p[f"Thigh_{sd}"]; p[f"Thigh_{sd}"] = (th[0] + 0.45, 0, 0); sh = p[f"Shin_{sd}"]; p[f"Shin_{sd}"] = (sh[0] - 0.5, 0, 0)
            p["UpperArm_L"] = (0.7, 0, -1.2); p["UpperArm_R"] = (0.7, 0, 1.2); p["ForeArm_L"] = (0, -1.5, 0); p["ForeArm_R"] = (0, 1.5, 0)
    elif name == "type" or name.startswith("sit"):
        for sd in "LR": p[f"Thigh_{sd}"] = (1.45, 0, 0); p[f"Shin_{sd}"] = (-1.45, 0, 0)
        p["lift"] = -0.42; p["Spine"] = (-0.06, 0, 0)
        k = 0.12 * s(t * 14) * ty if name == "type" else 0.0
        p["UpperArm_L"] = (0.55, 0, -1.25); p["UpperArm_R"] = (0.55, 0, 1.25); p["ForeArm_L"] = (0, -1.25 + k, 0); p["ForeArm_R"] = (0, 1.25 + 0.12 * s(t * 11.3 + 2) * ty * (name == "type"), 0)
        if name == "type": p["Head"] = (-0.18 + 0.12 * (1 - ty), 0, 0); p["Spine"] = (-0.1 + 0.05 * (1 - ty), 0, 0)
        if name == "sit_raise": p["UpperArm_R"] = (0.1, 0, -1.2 - 0.04 * s(t * 2.3)); p["ForeArm_R"] = (0, 0.12 + 0.1 * s(t * 3.1), 0); p["Spine"] = (0.03, 0, -0.05); p["Head"] = (0.12, 0, 0)
        if name == "sit_half": p["UpperArm_R"] = (1.1, 0, 1.12); p["ForeArm_R"] = (0, 2.0 + 0.08 * s(t * 2.7), 0); p["Head"] = (0.06, 0, 0.08); p["Spine"] = (-0.02, 0, 0)
        if name == "sit_chin": p["UpperArm_R"] = (0.75, 0, 1.2); p["ForeArm_R"] = (0, 2.1, 0); p["Head"] = (-0.06, 0, 0.1); p["Spine"] = (-0.14, 0, 0)
        if name == "sit_fist": p["UpperArm_R"] = (0.95 + 0.32 * s(t * 8.5), 0, 1.08); p["ForeArm_R"] = (0, 2.15 - 0.2 * s(t * 8.5), 0); p["Head"] = (0.12, 0, 0); p["Spine"] = (0.03, 0, 0); p["lift"] = -0.42 + 0.012 * abs(s(t * 8.5))
        if name == "sit_clap":
            k2 = 0.5 + 0.5 * s(t * 15); p["UpperArm_L"] = (0.85, 0, -1.12); p["UpperArm_R"] = (0.85, 0, 1.12); p["ForeArm_L"] = (0, -1.55 - 0.3 * k2, 0); p["ForeArm_R"] = (0, 1.55 + 0.3 * k2, 0); p["Head"] = (0.08, 0, 0)
        if name == "sit_lean": p["Spine"] = (-0.2, 0, 0); p["Chest"] = (-0.08, 0, 0); p["Head"] = (0.16, 0, 0)
        if name == "sit_back": p["Spine"] = (0.13, 0, 0); p["Head"] = (-0.06, 0, 0); p["UpperArm_L"] = (0.5, 0, -1.2); p["UpperArm_R"] = (0.5, 0, 1.2); p["ForeArm_L"] = (0, -1.9, 0); p["ForeArm_R"] = (0, 1.9, 0)
        if name in ("sit_whisper_L", "sit_whisper_R"):
            d = 1 if name.endswith("L") else -1; p["Spine"] = (-0.1, 0.1 * d, -0.2 * d); p["Chest"] = (0, 0.12 * d, -0.06 * d); p["Head"] = (-0.05, 0, 0.1 * d)
        if name == "sit_startle": p["Spine"] = (0.12, 0, 0); p["UpperArm_L"] = (0.5, 0, -0.9); p["UpperArm_R"] = (0.5, 0, 0.9); p["ForeArm_L"] = (0, -1.6, 0); p["ForeArm_R"] = (0, 1.6, 0); p["Jaw"] = (-0.3, 0, 0); p["lift"] = -0.40
        if name == "sit_cheer":
            p["UpperArm_L"] = (0, 0, 1.0 + 0.15 * s(t * 9)); p["UpperArm_R"] = (0, 0, -1.0 - 0.15 * s(t * 9)); p["ForeArm_L"] = (0, -0.3, 0); p["ForeArm_R"] = (0, 0.3, 0); p["Head"] = (0.15, 0, 0)
        if name == "sit_slump": p["Spine"] = (-0.3, 0, 0); p["Head"] = (-0.4, 0, 0); p["UpperArm_L"] = (0.2, 0, -1.25); p["UpperArm_R"] = (0.2, 0, 1.25)
    elif name == "cheer":
        p["UpperArm_L"] = (0, 0, 1.05 + 0.15 * s(t * 9)); p["UpperArm_R"] = (0, 0, -1.05 - 0.15 * s(t * 9)); p["ForeArm_L"] = (0, -0.3, 0); p["ForeArm_R"] = (0, 0.3, 0)
        p["lift"] = 0.05 * abs(s(t * 9)); p["Head"] = (0.15, 0, 0)
    elif name == "point":
        p["UpperArm_R"] = (0.05, 1.45, 0.1); p["ForeArm_R"] = (0, 0.05, 0); p["Chest"] = (0, 0.12, 0)
    elif name == "think":
        p["UpperArm_R"] = (0.75, 0, 1.2); p["ForeArm_R"] = (0, 2.1, 0); p["Head"] = (-0.08, 0, 0.1); p["UpperArm_L"] = (0.3, 0, -1.2); p["ForeArm_L"] = (0, -1.4, 0)
    elif name == "cross":
        p["UpperArm_L"] = (0.5, 0, -1.2); p["UpperArm_R"] = (0.5, 0, 1.2); p["ForeArm_L"] = (0, -1.9, 0); p["ForeArm_R"] = (0, 1.9, 0); p["Spine"] = (0.06, 0, 0)
    elif name == "scared":
        p["UpperArm_L"] = (1.15, 0, -1.0); p["UpperArm_R"] = (1.15, 0, 1.0); p["ForeArm_L"] = (0, -1.9, 0); p["ForeArm_R"] = (0, 1.9, 0)
        p["Spine"] = (0.16, 0, 0); p["Head"] = (0.1, 0, 0); p["lift"] = -0.03 + 0.012 * s(t * 22)
        for sd in "LR": p[f"Thigh_{sd}"] = (0.25, 0, 0); p[f"Shin_{sd}"] = (-0.45, 0, 0); p[f"Foot_{sd}"] = (0.2, 0, 0)
    elif name == "hold":
        p["UpperArm_L"] = (0.6, 0, -1.2); p["UpperArm_R"] = (0.6, 0, 1.2); p["ForeArm_L"] = (0, -1.55, 0); p["ForeArm_R"] = (0, 1.55, 0); p["Head"] = (-0.38, 0, 0); p["Neck"] = (-0.1, 0, 0)
    elif name == "reach":
        p["UpperArm_R"] = (-0.35, 1.4, 0.0); p["ForeArm_R"] = (0, 0.1, 0); p["Spine"] = (-0.22, 0, 0); p["Chest"] = (-0.1, 0.15, 0); p["Head"] = (-0.1, 0, 0)
    elif name == "wave":
        p["UpperArm_R"] = (0, 0, -0.9); p["ForeArm_R"] = (0, 0.5 + 0.45 * s(t * 10), 0)
    elif name == "pull":
        k = 0.5 + 0.5 * s(t * 3); p["UpperArm_L"] = (0, -1.3 + 0.5 * k, -0.2); p["UpperArm_R"] = (0, 1.3 - 0.5 * k, 0.2); p["ForeArm_L"] = (0, -0.9 * k, 0); p["ForeArm_R"] = (0, 0.9 * k, 0); p["Spine"] = (-0.2 + 0.3 * k, 0, 0)
    elif name == "phone":
        p["UpperArm_R"] = (0.9, 0, 1.15); p["ForeArm_R"] = (0, 2.3, 0); p["Head"] = (0, 0, 0.12)
    elif name == "fall":
        p["UpperArm_L"] = (0.3 * s(t * 8), 0, 0.8 + 0.35 * s(t * 9)); p["UpperArm_R"] = (0.3 * s(t * 7), 0, -0.8 - 0.35 * s(t * 10 + 1)); p["ForeArm_L"] = (0, -0.5, 0); p["ForeArm_R"] = (0, 0.5, 0)
        for sd, o in (("L", 0), ("R", 2)): p[f"Thigh_{sd}"] = (0.5 + 0.5 * s(t * 7 + o), 0, 0); p[f"Shin_{sd}"] = (-0.9 - 0.4 * s(t * 8 + o), 0, 0)
        p["Head"] = (0.2, 0, 0); p["Jaw"] = (-0.4, 0, 0)
    elif name == "hang":
        p["UpperArm_L"] = (0, 0, 1.42); p["UpperArm_R"] = (0, 0, -1.42); p["ForeArm_L"] = (0, -0.1, 0); p["ForeArm_R"] = (0, 0.1, 0); p["Head"] = (0.35, 0, 0); p["Jaw"] = (-0.4, 0, 0)
        for sd, o in (("L", 0), ("R", 2)): p[f"Thigh_{sd}"] = (0.15 * s(t * 9 + o), 0, 0); p[f"Shin_{sd}"] = (-0.2 - 0.15 * s(t * 9 + o), 0, 0)
    elif name == "startle":
        p["UpperArm_L"] = (0, 0, 0.4); p["UpperArm_R"] = (0, 0, -0.4); p["ForeArm_L"] = (0, -0.9, 0); p["ForeArm_R"] = (0, 0.9, 0); p["Spine"] = (0.2, 0, 0); p["lift"] = 0.06; p["Jaw"] = (-0.4, 0, 0)
    elif name == "lean":
        p["Spine"] = (-0.3, 0, 0); p["Chest"] = (-0.15, 0, 0); p["Head"] = (0.2, 0, 0); p["UpperArm_L"] = (0.5, 0, -1.2); p["UpperArm_R"] = (0.5, 0, 1.2); p["ForeArm_L"] = (0, -0.9, 0); p["ForeArm_R"] = (0, 0.9, 0)
    elif name == "shrug":
        p["UpperArm_L"] = (0.2, 0, -0.95); p["UpperArm_R"] = (0.2, 0, 0.95); p["ForeArm_L"] = (0, -1.5, -0.6); p["ForeArm_R"] = (0, 1.5, 0.6); p["Head"] = (0, 0, 0.12)
    return p
def blend(a, b, w):
    if w == 0: return a
    if w == 1: return b
    out = {"lift": lerp(a["lift"], b["lift"], w)}
    for k in BONES: out[k] = tuple(lerp(a[k][i], b[k][i], w) for i in range(3))
    return out

class Act:
    """What one actor does during a shot. Positions are set-local (x, y) with optional z. Times are shot seconds.

    Blocking:    go(t0, t1, x, y, gait, z=None, warp=None)   move with a gait ("walk", "run", "sneak"); warp(u) -> u' bends the
                 timing of that move (u, u' in 0..1; u' may dip below 0 for a step back before the push-off)
                 fly(t0, t1, x, y, z)  move with no gait;  face(t, yaw);  hop(t, height, duration);  tilt(t, pitch, roll)
    Acting:      pose(t, name)  eased with anticipation and settle;  look(t0, t1, yaw, pitch)  eyes, then head, then chest
                 eyes(t0, t1, yaw, pitch)  eyes only;  blink(t);  expr(t, name_or_dict, amount, dur)  face track (humans)
                 calm(k, blinks=True)  scale the random idle layer (fidget, weight shift, glances); breath stays
    Hand work:   do(fn)     fn(P, t, k) runs after every procedural layer and before the keys are set.
                            Humans: P = {bone: (pitch, yaw, roll), "lift": z}; k["eye"] = (yaw, pitch), k["face"] = {shape key: 0..1},
                            k["blink"] = None or 0..1, k["root"] = additive dx dy dz pitch roll yaw.
                            Gims:   P = the control dict D of Stage._gim2 (lean fwd/side/twist, sq, dz dx dy, eye_x eye_y, blink,
                            expr, eye_w, acc_p acc_r, feet[0..1], root). k also carries read-only ph, gait, gw, f, T, cur, name, per.
                 after(fn)  fn(stage, name, char, f, t) runs once the frame's keys are in (constraints, props, extra keys)."""
    def __init__(s, x, y, yaw=0.0, pose="stand", z=0.0):
        s.path = [(0.0, Vector((x, y, z)))]; s.gaits = []; s.poses = [(-9.0, pose)]; s.faces = [(0.0, yaw)]; s.says = []; s.looks = []; s.tilts = [(-9.0, 0.0, 0.0)]; s.hops = []; s.spin = None
        s.hooks = []; s.afters = []; s.exprs = []; s.eyes_ = []; s.blinks = []; s.calm_ = 1.0; s.rand_blinks = True; s.warps = {}; s._T = 1e9
    def go(s, t0, t1, x, y, gait="walk", z=None, warp=None):
        last = s.path[-1][1]; s.path.append((t0, last.copy())); tgt = Vector((x, y, last.z if z is None else z)); s.path.append((t1, tgt))
        if (tgt - last).length > 0.05: s.gaits.append((t0, t1, gait, math.atan2(tgt.y - last.y, tgt.x - last.x)))
        if warp: s.warps[(t0, t1)] = warp
        return s
    def do(s, fn): s.hooks.append(fn); return s
    def after(s, fn): s.afters.append(fn); return s
    def eyes(s, t0, t1, yaw, pitch=0.0): s.eyes_.append((t0, t1, yaw, pitch)); return s
    def blink(s, t): s.blinks.append(t); return s
    def expr(s, t, what, amount=1.0, dur=0.3): s.exprs.append((t, what, amount, dur)); return s
    def calm(s, k=0.0, blinks=True): s.calm_ = k; s.rand_blinks = blinks; return s
    def fly(s, t0, t1, x, y, z):                                # move without a walk cycle (falling, being pulled)
        last = s.path[-1][1]; s.path.append((t0, last.copy())); s.path.append((t1, Vector((x, y, z)))); return s
    def pose(s, t, name): s.poses.append((t, name)); return s
    def face(s, t, yaw): s.faces.append((t, yaw)); return s
    def say(s, t0, t1): s.says.append((t0, t1)); return s
    def look(s, t0, t1, yaw, pitch=0.0): s.looks.append((t0, t1, yaw, pitch)); return s
    def tilt(s, t, pitch, roll=0.0): s.tilts.append((t, pitch, roll)); return s
    def hop(s, t, h=0.25, d=0.4): s.hops.append((t, h, d)); return s
    def tumble(s, rate): s.spin = rate; return s
    # ---- sampling
    def pos(s, t):
        D = getattr(s, "_dense", None)
        if D is not None:
            k = t / s._dt
            if k <= 0: return D[0].copy()
            i = int(k)
            if i >= len(D) - 1: return D[-1].copy()
            return D[i].lerp(D[i + 1], k - i)
        P = s.path
        if t <= P[0][0]: return P[0][1].copy()
        for (t0, a), (t1, b) in zip(P, P[1:]):
            if t0 <= t <= t1:
                if t1 <= t0: return b.copy()
                u = (t - t0) / (t1 - t0); wf = s.warps.get((t0, t1))
                return a + (b - a) * (wf(u) if wf else u)
        return P[-1][1].copy()
    def pos_eased(s, t):
        """Like pos(), but walks ease in and out (no instant starts and stops) unless the move carries straight on."""
        P = s.path
        if t <= P[0][0]: return P[0][1].copy()
        for j, ((t0, a), (t1, b)) in enumerate(zip(P, P[1:])):
            if t0 <= t <= t1:
                if t1 <= t0: return b.copy()
                u = (t - t0) / (t1 - t0); d = b - a
                if d.length > 0.05 and any(abs(g[0] - t0) < 1e-3 and abs(g[1] - t1) < 1e-3 for g in s.gaits):
                    def cont(q0, q1):
                        e = q1[1] - q0[1]; return q1[0] > q0[0] and e.length > 0.05 and e.normalized().dot(d.normalized()) > 0.3
                    ein = not any(abs(P[i + 1][0] - t0) < 1e-3 and cont(P[i], P[i + 1]) for i in range(max(0, j - 3), j))
                    eout = not any(abs(P[i][0] - t1) < 1e-3 and cont(P[i], P[i + 1]) for i in range(j + 1, min(len(P) - 1, j + 4)))
                    f = min(0.3, 0.4 / (t1 - t0)); v = 1.0 / (1 - f * (ein + eout) / 2)
                    if ein and u < f: u = v * u * u / (2 * f)
                    elif eout and u > 1 - f: u = 1 - v * (1 - u) ** 2 / (2 * f)
                    else: u = v * (u - (f / 2 if ein else 0))
                return a.lerp(b, max(0.0, min(1.0, u)))
        return P[-1][1].copy()
    def gait(s, t):
        for t0, t1, g, h in s.gaits:
            if t0 <= t <= t1: return g, h, min(1.0, (t - t0) / 0.25 if t0 > 1e-6 else 1.0, (t1 - t) / 0.25 if t1 < s._T - 1e-6 else 1.0)   # already moving at a cut: no ramp
        return None, None, 0.0
    def yaw(s, t):
        g, h, _ = s.gait(t)
        if g:
            if getattr(s, "_dense", None) is not None:
                d = s.pos(t + 0.15) - s.pos(t - 0.15)
                if d.x * d.x + d.y * d.y > 0.0016: return math.atan2(d.y, d.x)
            return h
        ev = [(tt, y) for tt, y in s.faces if tt <= t] + [(t1, h_) for t0, t1, g_, h_ in s.gaits if t1 <= t]
        return max(ev, key=lambda e: e[0])[1]
    def base(s, t):
        cur = sorted([p for p in s.poses if p[0] <= t], key=lambda p: p[0]); (tc, nc) = cur[-1]; prev = cur[-2][1] if len(cur) > 1 else nc
        p = getattr(s, "_p", None)
        if p is None: return prev, nc, ease((t - tc) / 0.35)
        return prev, nc, life.ease_as((t - tc) / (0.62 / p.speed), 0.05 + 0.03 * p.amp, 0.04 + 0.04 * p.amp)
    def talking(s, t): return any(a <= t <= b for a, b in s.says)
    def tilt_at(s, t):
        cur = sorted([p for p in s.tilts if p[0] <= t], key=lambda p: p[0]); tc, pc, rc = cur[-1]; pp, rp = (cur[-2][1], cur[-2][2]) if len(cur) > 1 else (pc, rc)
        w = ease((t - tc) / 0.4); return lerp(pp, pc, w), lerp(rp, rc, w)
    def hop_z(s, t):
        z = 0.0
        for t0, h, d in s.hops:
            if t0 <= t <= t0 + d: u = (t - t0) / d; z += 4 * h * u * (1 - u)
        return z

class Stage:
    def __init__(s, scene, humans, gims):
        s.S = scene; s.H = humans; s.G = gims; s.f = 1; s.onstage = set(); s.state = {}; s.markers = []; s.shots = []
        for n, c in list(humans.items()) + list(gims.items()):
            c["root"].location = PARK; c["root"].keyframe_insert("location", frame=1); s.state[n] = dict(yaw=0.0, dist=0.0, prev=None)
        s._uniq = set(); s._cs = None; s._sky()
    def radius(s, n):
        c = s.G.get(n) or s.H.get(n) or {}; k = c.get("kind")
        if n in ("Golem", "SlimeKing"): return 1.25
        if k in ("pet2", "pet"): return 0.33
        if n in s.H: return 0.38
        return 0.62 * (c.get("sc") or 1.0)
    def charset(s):
        if s._cs is None:
            import gk_resolve; s._cs = gk_resolve.char_names(s.H, s.G)
        return s._cs
    def resolve(s, name, acts, seconds):
        import gk_resolve; gk_resolve.resolve(s, name, acts, seconds)
    def _sky(s):
        """A real sky: a dome that rides with the camera (gradient, drifting clouds, stars at night). The world still does the lighting."""
        import bmesh
        me = bpy.data.meshes.new("SkyDome"); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=24, radius=400.0); bm.to_mesh(me); bm.free()
        for p in me.polygons: p.use_smooth = True
        d = bpy.data.objects.new("SkyDome", me); s.S.collection.objects.link(d); s.dome = d
        d.visible_shadow = False; d.visible_diffuse = False; d.visible_glossy = False; d.visible_transmission = False; d.visible_volume_scatter = False; d.hide_select = True
        if s.S.camera:
            c = d.constraints.new("COPY_LOCATION"); c.target = s.S.camera; s.S.camera.data.clip_end = max(s.S.camera.data.clip_end, 600)
        m = bpy.data.materials.new("Sky"); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links; N.clear(); me.materials.append(m)
        def nd(t, name=None, **kw):
            n = N.new(t)
            if name: n.name = name
            for k, v in kw.items(): setattr(n, k, v)
            return n
        out = nd("ShaderNodeOutputMaterial"); em = nd("ShaderNodeEmission"); L.new(em.outputs[0], out.inputs[0])
        tc = nd("ShaderNodeTexCoord"); nrm = nd("ShaderNodeVectorMath", operation="NORMALIZE"); L.new(tc.outputs["Object"], nrm.inputs[0])
        sep = nd("ShaderNodeSeparateXYZ"); L.new(nrm.outputs[0], sep.inputs[0])
        hmap = nd("ShaderNodeMapRange"); hmap.inputs[1].default_value = -0.02; hmap.inputs[2].default_value = 0.32; L.new(sep.outputs["Z"], hmap.inputs[0])
        zen = nd("ShaderNodeRGB", "Zenith"); hor = nd("ShaderNodeRGB", "Horizon"); cl = nd("ShaderNodeValue", "Clouds"); stv = nd("ShaderNodeValue", "Stars"); stg = nd("ShaderNodeValue", "SkyStrength")
        grad = nd("ShaderNodeMixRGB"); L.new(hmap.outputs[0], grad.inputs[0]); L.new(hor.outputs[0], grad.inputs[1]); L.new(zen.outputs[0], grad.inputs[2])
        den = nd("ShaderNodeMath", operation="ADD"); den.inputs[1].default_value = 0.3; L.new(sep.outputs["Z"], den.inputs[0])
        dx = nd("ShaderNodeMath", operation="DIVIDE"); dy = nd("ShaderNodeMath", operation="DIVIDE")
        L.new(sep.outputs["X"], dx.inputs[0]); L.new(den.outputs[0], dx.inputs[1]); L.new(sep.outputs["Y"], dy.inputs[0]); L.new(den.outputs[0], dy.inputs[1])
        cv = nd("ShaderNodeCombineXYZ", "CloudVec"); L.new(dx.outputs[0], cv.inputs[0]); L.new(dy.outputs[0], cv.inputs[1])
        noi = nd("ShaderNodeTexNoise"); noi.inputs["Scale"].default_value = 2.4; noi.inputs["Detail"].default_value = 6.0; noi.inputs["Roughness"].default_value = 0.6; L.new(cv.outputs[0], noi.inputs["Vector"])
        cr = nd("ShaderNodeValToRGB"); cr.color_ramp.elements[0].position = 0.44; cr.color_ramp.elements[1].position = 0.62; L.new(noi.outputs["Fac"], cr.inputs[0])
        up = nd("ShaderNodeMapRange"); up.inputs[1].default_value = 0.02; up.inputs[2].default_value = 0.14; L.new(sep.outputs["Z"], up.inputs[0])
        cm = nd("ShaderNodeMath", operation="MULTIPLY"); L.new(cr.outputs[0], cm.inputs[0]); L.new(cl.outputs[0], cm.inputs[1])
        cm2 = nd("ShaderNodeMath", operation="MULTIPLY"); L.new(cm.outputs[0], cm2.inputs[0]); L.new(up.outputs[0], cm2.inputs[1])
        ccol = nd("ShaderNodeMixRGB"); ccol.inputs[0].default_value = 0.95; ccol.inputs[2].default_value = (1, 1, 1, 1); L.new(hor.outputs[0], ccol.inputs[1])
        wc = nd("ShaderNodeMixRGB"); L.new(cm2.outputs[0], wc.inputs[0]); L.new(grad.outputs[0], wc.inputs[1]); L.new(ccol.outputs[0], wc.inputs[2])
        vor = nd("ShaderNodeTexVoronoi"); vor.inputs["Scale"].default_value = 140.0; L.new(nrm.outputs[0], vor.inputs["Vector"])
        lt = nd("ShaderNodeMath", operation="LESS_THAN"); lt.inputs[1].default_value = 0.045; L.new(vor.outputs["Distance"], lt.inputs[0])
        sm = nd("ShaderNodeMath", operation="MULTIPLY"); L.new(lt.outputs[0], sm.inputs[0]); L.new(stv.outputs[0], sm.inputs[1])
        sm2 = nd("ShaderNodeMath", operation="MULTIPLY"); L.new(sm.outputs[0], sm2.inputs[0]); L.new(up.outputs[0], sm2.inputs[1])
        ws = nd("ShaderNodeMixRGB", blend_type="ADD"); ws.inputs[2].default_value = (1.6, 1.6, 1.9, 1); L.new(sm2.outputs[0], ws.inputs[0]); L.new(wc.outputs[0], ws.inputs[1])
        L.new(ws.outputs[0], em.inputs["Color"]); L.new(stg.outputs[0], em.inputs["Strength"]); s.skyn = dict(Z=zen, H=hor, C=cl, S=stv, G=stg)
    def fr(s, t): return s.f0 + int(round(t * FPS))
    # ---- helpers shots use
    def show(s, o, t0=None, t1=None):
        """Visible only inside [t0, t1] of this shot (default: the whole shot)."""
        f0 = s.f0 if t0 is None else s.fr(t0); f1 = s.f1 if t1 is None else s.fr(t1); sc = tuple(o.scale) if tuple(o.scale) != (0, 0, 0) and max(o.scale) > 0.01 else getattr(o, "_sc", (1, 1, 1))
        if not o.animation_data: o.scale = (0, 0, 0); o.keyframe_insert("scale", frame=1)
        for f, v in ((f0 - 1, (0, 0, 0)), (f0, sc), (f1, sc), (f1 + 1, (0, 0, 0))):
            if f >= 1: o.scale = v; o.keyframe_insert("scale", frame=f)
    def key(s, o, path, t, value, index=-1):
        f = s.fr(t) if t is not None else s.f0; setattr_path(o, path, value); o.keyframe_insert(path, frame=f, index=index)
    def emis(s, o, t, strength, color=None):
        if o.name not in s._uniq: o.data.materials[0] = o.data.materials[0].copy(); s._uniq.add(o.name)
        b = o.data.materials[0].node_tree.nodes["Principled BSDF"]; f = s.fr(t)
        b.inputs["Emission Strength"].default_value = strength; b.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
        if color:
            c = (*[x ** 2.2 for x in color], 1); b.inputs["Emission Color"].default_value = c; b.inputs["Emission Color"].keyframe_insert("default_value", frame=f)
            b.inputs["Base Color"].default_value = c; b.inputs["Base Color"].keyframe_insert("default_value", frame=f)
    def light(s, L, t, energy):
        L.data.energy = energy; L.data.keyframe_insert("energy", frame=s.fr(t) if t is not None else s.f0)
    # ---- one shot
    def shot(s, name, seconds, cam, acts, look, voice=()):
        """cam: [(t, (x,y,z), (tx,ty,tz), lens)] in world coords. acts: {actor name: Act} with set-local coords + s.O."""
        s.f0 = s.f; s.f1 = s.f + int(round(seconds * FPS)) - 1; n = s.f1 - s.f0 + 1
        s.S.timeline_markers.new(name, frame=s.f0); s.shots.append((name, s.f0, s.f1))
        s.resolve(name, acts, seconds)
        for nme, a in acts.items(): a._p = life.persona(nme); a._T = seconds
        life.desync(acts)
        for who, t0, dur in voice:
            if who in acts: acts[who].say(t0, t0 + dur)
        for who, t0, dur in voice:                               # listeners turn their eyes to whoever is speaking
            if who not in acts: continue
            sp = acts[who].pos(t0 + dur * 0.5)
            for nme, a in acts.items():
                if nme == who or a.gait(t0)[0] or any(l[0] < t0 + dur and t0 < l[1] for l in a.looks): continue
                q = a.pos(t0); d = sp - q
                if not (0.3 < math.hypot(d.x, d.y) < 9.0): continue
                dy = wrap(math.atan2(d.y, d.x) - a.yaw(t0))
                p_ = a._p; r_ = p_.rng(name, who, int(t0 * 24))
                if len(acts) > 5 and r_.random() < 0.18: continue          # not everyone looks at every speaker
                l0 = t0 + p_.lag + r_.uniform(0.0, 0.25)                     # reactions arrive 4-10 frames late, staggered
                if abs(dy) < 2.2: a.looks.append((l0, max(l0 + 0.6, t0 + dur + r_.uniform(-0.2, 0.7)), max(-0.9, min(0.9, dy)), 0.0))
        import os as _os
        if cam and _os.environ.get("GK_DIRECT", "1") == "1" and not getattr(s, "cam_linear", False):
            import gk_direct; cam = gk_direct.direct(s, name, cam, acts, seconds)
        for nme in list(s.onstage):
            if nme not in acts: s._park(nme, s.f0)
        for nme in acts:
            if nme not in s.onstage and s.f0 > 1: s._park(nme, s.f0 - 1)
            s.state[nme]["prev"] = None
        s.onstage = set(acts)
        frames = sorted(set(list(range(s.f0, s.f1 + 1, getattr(s, "step", 2))) + [s.f1]))
        for f in frames:
            t = (f - s.f0) / FPS
            for nme, a in acts.items():
                (s._human if nme in s.H else {"gim": s._gim, "pet": s._pet, "slime": s._slime, "gim2": s._gim2, "pet2": s._pet2}[s.G[nme]["kind"]])(nme, a, f, t)
                for fn in a.afters: fn(s, nme, s.H.get(nme) or s.G.get(nme), f, t)
        s._camera(cam, range(s.f0, s.f1 + 1)); s._look(look); s.f = s.f1 + 1
    def _park(s, nme, f):
        r = (s.H.get(nme) or s.G.get(nme))["root"]; r.location = PARK; r.keyframe_insert("location", frame=f)
    def _common(s, nme, a, f, t):
        st = s.state[nme]; p = a.pos(t); world = s.O + p
        if st["prev"] is None: st["yaw"] = a.yaw(t); st["prev"] = p.copy()
        st["dist"] += (Vector((p.x, p.y, 0)) - Vector((st["prev"].x, st["prev"].y, 0))).length; st["prev"] = p.copy()
        d = wrap(a.yaw(t) - st["yaw"]); st["yaw"] += max(-0.42, min(0.42, d * (0.6 if a.gait(t)[0] else 0.34)))
        return st, world
    def _human(s, nme, a, f, t):
        c = s.H[nme]; arm = c["root"]; st, world = s._common(nme, a, f, t); per = a._p; T = f / FPS; pt = T * per.speed + per.ph[7] * 3
        g, _, gw = a.gait(t); prev, cur, w = a.base(t); stride = 1.25 * c["sc"] * (1.5 if g == "run" else 0.8 if g == "sneak" else 1.0)
        ph = st["dist"] / stride; ty = per.typing_at(T)
        def mk(nm):
            q = pose(nm, pt, ph, ty); return life.mirror(q) if per.hand == "L" and nm in life.MIRROR_POSES else q
        Pa, Pb = mk(prev), mk(cur); P = blend(Pa, Pb, w)
        if prev != cur and 0 < w != 1:                           # overlap: the head goes first, the arms drag behind the body
            wh = a.base(t + 0.07)[2]; wa = a.base(t - 0.08)[2] if a.base(t - 0.08)[1] == cur else 0.0
            Ph = blend(Pa, Pb, wh); Pm = blend(Pa, Pb, wa)
            for b in ("Head", "Neck"): P[b] = Ph[b]
            for b in ("ForeArm_L", "ForeArm_R", "Hand_L", "Hand_R"): P[b] = Pm[b]
        if cur in life.ACTIVE and cur != prev or (cur in life.ACTIVE and w >= 1):   # push big reactions past the pose: read in a wide
            age = t - max([p_[0] for p_ in a.poses if p_[0] <= t] or [0.0]); S0 = mk("sit" if cur.startswith("sit") else "stand")
            k = 1.7 * life.ACTIVE[cur] * math.exp(-age / 1.8)
            for b_, v in list(P.items()):
                if isinstance(v, tuple) and b_ in S0 and b_ not in ("Thigh_L", "Thigh_R", "Shin_L", "Shin_R", "Foot_L", "Foot_R"):
                    s0 = S0[b_]; P[b_] = tuple(v[i] + (v[i] - s0[i]) * k for i in range(3))
            if "lift" in P: P["lift"] += 0.03 * k * abs(math.sin(age * 9.0))           # bounce in the chair
        if g: P = blend(P, pose(g, pt, ph), gw)
        seated = cur == "type" or cur.startswith("sit")
        eg, hg = life.human_idle(P, per, T, seated, gw if g else 0.0, cur, t - max([p_[0] for p_ in a.poses if p_[0] <= t] or [0.0]), a.calm_)
        ey, ep, hy, hp, cy = life.look_parts(a.looks, t, per)
        quiet = not any(l[0] - 0.2 <= t <= l[1] + 0.4 for l in a.looks + a.eyes_)     # idle glances only when nothing directs the eyes
        if quiet: ey += eg[0] * a.calm_; ep += eg[1] * a.calm_; hy += hg[0] * 0.35 * a.calm_; hp += hg[1] * 0.3 * a.calm_
        for t0, t1, y_, p_ in a.eyes_: e_ = life.env(t, t0, t1, 0.09, 0.12); ey += y_ * e_; ep += p_ * e_
        if a.talking(t):
            o = abs(math.sin(t * 11.0 * per.speed + per.ph[3])) * (0.55 + 0.45 * math.sin(t * 3.1 + per.ph[4])); P["Jaw"] = (-0.42 * o, 0, 0); hp += 0.05 * math.sin(t * 5.3 + per.ph[5])
            hy += 0.04 * math.sin(t * 2.1 + per.ph[6])
            if cur in ("stand", "sit") and not g:
                k = 0.5 + 0.5 * math.sin(t * 2.3 * per.speed + per.ph[2]); sd, sg = ("L", -1) if per.hand == "R" else ("R", 1)
                P["UpperArm_" + sd] = (0.45 * k, 0, 1.2 * sg); P["ForeArm_" + sd] = (0, sg * (0.5 + 0.9 * k), 0)
        P["Head"] = (P["Head"][0] + hp, P["Head"][1] + hy * 0.65, P["Head"][2]); P["Neck"] = (P["Neck"][0], P["Neck"][1] + hy * 0.35, P["Neck"][2])
        P["Chest"] = (P["Chest"][0], P["Chest"][1] + cy, P["Chest"][2])
        k = dict(eye=(ey, ep), face={}, blink=None, root=dict(dx=0.0, dy=0.0, dz=0.0, pitch=0.0, roll=0.0, yaw=0.0), ph=ph, gait=g, gw=gw if g else 0.0, f=f, T=T, cur=cur, prev=prev, w=w, name=nme, per=per, char=c, stage=s)
        for fn in a.hooks: fn(P, t, k)
        tp, tr = a.tilt_at(t); R_ = k["root"]
        arm.location = world + Vector((R_["dx"], R_["dy"], a.hop_z(t) + R_["dz"])); arm.rotation_euler = (tr + R_["roll"], tp + R_["pitch"] + (a.spin * t if a.spin else 0), st["yaw"] + R_["yaw"])
        arm.keyframe_insert("location", frame=f); arm.keyframe_insert("rotation_euler", frame=f)
        tm.set_lift(arm, f, P["lift"])
        for b in BONES: tm.set_pose(arm, b, f, *P[b])
        life.face(c, per, a, t, T, cur, prev, w, k["eye"], k, getattr(s, "step", 2)); life.face_key(c, f)
    def _gim(s, nme, a, f, t):
        c = s.G[nme]; r = c["root"]; st, world = s._common(nme, a, f, t); b = c["body"]
        g, _, gw = a.gait(t); prev, cur, w = a.base(t); travel = 0.36
        cp = st["dist"] / (2 * travel) + 0.13 * (life.seed(nme) % 7); mv = gw if g else 0.0
        bob = 0.03 * (1 - math.cos(4 * math.pi * cp)) / 2 * mv; sq = 1 - 0.035 * math.cos(4 * math.pi * cp) * mv
        rx = -0.13 * math.sin(2 * math.pi * cp) * mv; rz = 0.07 * math.cos(2 * math.pi * cp) * mv; ry = 0.08 * mv
        hz = a.hop_z(t); air = hz > 0.02
        for t0, h, d in a.hops:                                   # crouch before, wobble after
            if t0 - 0.15 <= t < t0: sq = lerp(sq, 0.78, ease((t - t0 + 0.15) / 0.15))
            if t0 + d <= t <= t0 + d + 0.45: v = (t - t0 - d) * 2.2; sq = 1 - 0.25 * math.exp(-2.2 * v) * math.cos(5.5 * v)
        if air: sq = 1.12
        if cur == "cheer" and not air: sq *= 1 + 0.06 * math.sin(t * 12)
        if cur == "scared": rx += 0.05 * math.sin(t * 30); sq *= 0.95
        if cur == "peek": ry -= 0.12
        if a.talking(t): sq *= 1 + 0.045 * abs(math.sin(t * 11)) * (0.6 + 0.4 * math.sin(t * 3.1)); ry -= 0.05 * math.sin(t * 5)
        tp, tr = a.tilt_at(t); spin = a.spin * t if a.spin else 0.0
        r.location = world + Vector((0, 0, hz)); r.rotation_euler = (tr + spin * 0.6, tp + spin, st["yaw"])
        r.keyframe_insert("location", frame=f); r.keyframe_insert("rotation_euler", frame=f)
        hy = 0.0
        for t0, t1, y_, p_ in a.looks:
            if t0 <= t <= t1: k = min(1.0, (t - t0) / 0.3, (t1 - t) / 0.3); hy += y_ * k; ry -= p_ * k
        b.location = (0, 0, c["pz"] + bob - (1 - sq) * 0.3); b.scale = (1 / math.sqrt(sq), 1 / math.sqrt(sq), sq); b.rotation_euler = (rx, ry, rz + hy)
        for pth in ("location", "scale", "rotation_euler"): b.keyframe_insert(pth, frame=f)
        for i, ft in enumerate(c["feet"]):
            R = c["frest"][i]; sd = 1 if i == 0 else -1; w_ = (cp + 0.5 * i) % 1.0
            if w_ < 0.5: dx = travel * (0.5 - 2 * w_); lift = 0.0; pitch = 0.0
            else: q = (w_ - 0.5) * 2; dx = travel * (-0.5 + ease(q)); lift = 0.12 * math.sin(math.pi * q); pitch = 0.55 * math.sin(math.pi * q) * (1 - 2 * q)
            dx *= mv; lift *= mv; pitch *= mv
            if air or cur == "fall": lift = 0.1; dx = 0.05 * sd * (cur == "fall") * math.sin(t * 9); pitch = 0.4
            ft.location = (R.x + dx, R.y + sd * 0.02, R.z + lift); ft.rotation_euler = (0, pitch, sd * 0.22)
            ft.keyframe_insert("location", frame=f); ft.keyframe_insert("rotation_euler", frame=f)
        eo = c["eyeobj"]; bl = (t + (life.seed(nme) % 23) * 0.31) % 3.1; es = 0.08 if bl < 0.1 else (1.25 if cur in ("scared", "fall", "peek") else 1.0); ez = c["eyes"][0].z
        eo.scale = (1, 1, es); eo.location = (0.006, 0, ez * (1 - es)); eo.keyframe_insert("scale", frame=f); eo.keyframe_insert("location", frame=f)
        for hl in c["hl"]: hl.scale = ((1.0 if es > 0.5 else 0.0),) * 3; hl.keyframe_insert("scale", frame=f)
    def _pet(s, nme, a, f, t):
        """Quadruped pets. Poses: stand, cheer, scared, fly (hover with fast wings), sit."""
        c = s.G[nme]; r = c["root"]; st, world = s._common(nme, a, f, t); b = c["body"]; bz = c["bz"]
        g, _, gw = a.gait(t); prev, cur, w = a.base(t); mv = gw if g else 0.0
        ph = st["dist"] / 0.11 * (1.4 if g == "run" else 1.0); hz = a.hop_z(t); fly = cur == "fly"; air = hz > 0.02 or fly
        tp, tr = a.tilt_at(t); spin = a.spin * t if a.spin else 0.0
        r.location = world + Vector((0, 0, hz + (0.06 * math.sin(t * 5) if fly else 0))); r.rotation_euler = (tr, tp + spin, st["yaw"])
        r.keyframe_insert("location", frame=f); r.keyframe_insert("rotation_euler", frame=f)
        talk = a.talking(t); sit = cur == "sit"
        b.location = (0, 0, bz + 0.04 * abs(math.sin(ph)) * mv + (0.02 * abs(math.sin(t * 11)) if talk else 0) - (0.05 if sit else 0))
        b.rotation_euler = (0.06 * math.sin(t * 30) if cur == "scared" else 0, 0.1 * math.sin(ph) * mv + (-0.25 if air else 0) + (-0.18 if cur == "cheer" or sit else 0), 0)
        sq = 1 + 0.06 * math.sin(t * 12) if cur == "cheer" else (0.92 if cur == "scared" else 1.0); b.scale = (1, 1, sq)
        for pth in ("location", "scale", "rotation_euler"): b.keyframe_insert(pth, frame=f)
        for i, lg in enumerate(c["legs"]):
            front = i < 2; p = ph + (0 if front else math.pi * 0.6) + (i % 2) * math.pi
            lg.rotation_euler = (0, ((0.8 if front else -0.8) if air else (1.1 if (sit and not front) else 0.7 * math.sin(p) * mv)), 0); lg.keyframe_insert("rotation_euler", frame=f)
        c["tail"].rotation_euler = (0, -0.35 if air else 0.12 * math.sin(t * 3), 0.35 * math.sin(t * (7 if cur == "cheer" else 2.5))); c["tail"].keyframe_insert("rotation_euler", frame=f)
        for j, wg in enumerate(c["wings"]):
            sd = -1 if j == 0 else 1; wg.rotation_euler = (sd * (0.6 + 0.6 * math.sin(t * (20 if air else 3))), 0, 0); wg.keyframe_insert("rotation_euler", frame=f)
    def _slime(s, nme, a, f, t):
        """The Slime King: squashes along as it slides; cheer = roar, scared = shiver."""
        c = s.G[nme]; r = c["root"]; st, world = s._common(nme, a, f, t); b = c["body"]
        g, _, gw = a.gait(t); prev, cur, w = a.base(t); mv = gw if g else 0.0; hz = a.hop_z(t); air = hz > 0.02
        sq = 1 - 0.1 * abs(math.sin(st["dist"] * 2.5)) * mv + 0.025 * math.sin(t * 2.2)
        for t0, h, d in a.hops:
            if t0 - 0.25 <= t < t0: sq = lerp(sq, 0.7, ease((t - t0 + 0.25) / 0.25))
            if t0 + d <= t <= t0 + d + 0.7: v = (t - t0 - d) * 2.0; sq = 1 - 0.35 * math.exp(-2.0 * v) * math.cos(5.0 * v)
        if air: sq = 1.18
        if cur == "cheer": sq *= 1 + 0.1 * math.sin(t * 14)
        if a.talking(t): sq *= 1 + 0.06 * abs(math.sin(t * 9))
        wob = 0.04 * math.sin(t * 3) + (0.03 * math.sin(t * 31) if cur == "scared" else 0)
        b.scale = (1 / math.sqrt(sq) + wob, 1 / math.sqrt(sq) - wob, sq); b.location = (0, 0, 0.75 * sq)
        tp, tr = a.tilt_at(t); r.location = world + Vector((0, 0, hz)); r.rotation_euler = (tr, tp, st["yaw"])
        for o, pths in ((b, ("scale", "location")), (r, ("location", "rotation_euler"))):
            for pth in pths: o.keyframe_insert(pth, frame=f)

    # ---------------------------------------------------------------- new models (gk_new)
    EXPR = {"scared": "worried", "fall": "wide", "peek": "wide", "cheer": "happy", "sad": "sad", "angry": "angry", "happy": "happy",
            "startle": "wide", "think": "sleepy", "sit_slump": "sad", "sit_cheer": "happy"}
    def _gim2(s, nme, a, f, t):
        """Gims built on the director's model. Walk per the reference gif (NOTES.md): the body bobs once per step and
        rocks over the standing foot, feet splay outward and alternate in quick shuffles, a slight squash on contact.
        Stance feet move back exactly as fast as the body moves forward, so they stay planted. Idle layer, eye-led
        looks, crouch-stretch-settle hops, talk pulses, and accessories that drag and settle.
        Every control is first gathered in the dict D, then the actor's do() hooks may change it, then it is applied."""
        c = s.G[nme]; g = c["g"]; r = c["root"]; st, world = s._common(nme, a, f, t); per = a._p; T = f / FPS; A_ = per.amp; calm = a.calm_
        gt, _, gw = a.gait(t); prev, cur, w = a.base(t); mv = gw if gt else 0.0
        D = dict(fwd=0.0, side=0.0, twist=0.0, sq=0.0, dz=0.0, dx=0.0, dy=0.0, eye_x=0.0, eye_y=0.0, blink=0.0, expr=s.EXPR.get(cur, "neutral"), eye_w={}, acc_p=0.0, acc_r=0.0,
                 feet=[dict(fwd=0.0, out=0.0, lift=0.0, pitch=0.0, roll=0.0, yaw=0.0) for _ in (0, 1)], root=dict(dx=0.0, dy=0.0, dz=0.0, pitch=0.0, roll=0.0, yaw=0.0))
        ph, stride = gim.gait(D, gt, mv, st["dist"], c["sc"], per, a, t)
        if mv <= 0:
            te = max([g_[1] for g_ in a.gaits if g_[1] <= t], default=None)                      # stopped: the body rocks once, accessories ring down
            if te is not None and t - te < 1.1: v = t - te; D["acc_p"] = 0.32 * math.exp(-3.6 * v) * math.cos(11.0 * v); D["sq"] = 0.05 * math.exp(-5 * v) * math.cos(9 * v)
            if cur in ("stand", "happy", "think", "sad", "angry"):                                # idle: breath, weight shift, the odd fidget
                br = math.sin(T * per.breath + per.ph[0]); sa, sb = per.shift_at(T); sa *= calm; sb *= calm
                D["sq"] += 0.016 * A_ * br; D["side"] += 0.035 * A_ * sa; D["fwd"] += 0.02 * sb; D["acc_p"] += 0.03 * br
                kind, e, u_, sg = per.fidget_at(T); e *= calm
                if kind in ("tap", "settle"): D["feet"][0 if sg > 0 else 1].update(lift=0.035 * e * abs(math.sin(u_ * 9)), pitch=-0.2 * e, yaw=0.3 * e)
                elif kind in ("tilt", "twist"): D["side"] += 0.07 * e * sg; D["acc_r"] += 0.2 * e * sg
                elif kind in ("nod", "down"): D["sq"] += 0.03 * e * math.sin(u_ * 7)
        hz = a.hop_z(t); air = hz > 0.02
        for t0, h, d in a.hops:
            if t0 - 0.18 <= t < t0: D["sq"] = 0.22 * ease((t - t0 + 0.18) / 0.18); D["acc_p"] = 0.25 * ease((t - t0 + 0.18) / 0.18)
            if t0 + d <= t <= t0 + d + 0.6: v = (t - t0 - d) * 2.2; D["sq"] = 0.24 * math.exp(-2.4 * v) * math.cos(5.5 * v); D["acc_p"] = 0.4 * math.exp(-2.0 * v) * math.cos(6.5 * v - 0.8)
        if air:
            D["sq"] = -0.14; D["acc_p"] = -0.3
            for ft in D["feet"]: ft.update(fwd=0.0, out=0.0, lift=0.06, pitch=0.45, roll=0.0, yaw=0.0)
        if cur == "cheer" and not air: D["sq"] += 0.05 * math.sin(T * 12 * per.speed + per.ph[1])
        if cur == "scared": D["sq"] += 0.06; D["fwd"] -= 0.08; D["side"] += 0.04 * math.sin(t * 30 + per.ph[1])
        if a.talking(t): D["sq"] -= 0.05 * abs(math.sin(t * 11 * per.speed + per.ph[3])) * (0.6 + 0.4 * math.sin(t * 3.1 + per.ph[4])); D["fwd"] -= 0.05 * math.sin(t * 5 + per.ph[5])
        if cur == "type" or cur.startswith("sit"): D["sq"] += 0.12; D["dz"] -= 0.05
        ey, ep, hy, hp, cy = life.look_parts(a.looks, t, per)                                     # eyes first, the body turns after
        if not any(l[0] - 0.2 <= t <= l[1] + 0.4 for l in a.looks + a.eyes_) and mv < 0.3:
            gy, gp = per.glance_at(T); ey += gy * calm; ep += gp * calm; hy += per.glance_at(T - 0.15)[0] * 0.3 * calm
        for t0, t1, y_, p_ in a.eyes_: e_ = life.env(t, t0, t1, 0.09, 0.12); ey += y_ * e_; ep += p_ * e_
        D["eye_x"] = (ey + 0.25 * hy) * 2.0; D["eye_y"] = (ep + hp) * 1.5; D["root"]["yaw"] = hy * 0.5
        D["blink"] = life.blink_value(per, a, t, T, getattr(s, "step", 2))
        k = dict(ph=ph, stride=stride, gait=gt, gw=mv, f=f, T=T, cur=cur, prev=prev, w=w, name=nme, per=per, char=c, stage=s, air=air, hz=hz)
        for fn in a.hooks: fn(D, t, k)
        g.reset()
        for i_ in (0, 1): g.foot(i_, **D["feet"][i_])
        g.bob(dz=D["dz"], dx=D["dx"], dy=D["dy"]); g.lean(fwd=D["fwd"], side=D["side"], twist=D["twist"])
        if D["sq"]: g.squash(D["sq"])
        g.eyes_set(D["expr"], **D["eye_w"]); g.look(max(-1, min(1, D["eye_x"])), max(-1, min(1, D["eye_y"])))
        if D["blink"] > 0: g.blink(min(1.0, D["blink"]))
        if D["acc_p"] or D["acc_r"]: g.sway(pitch=D["acc_p"], roll=D["acc_r"])
        tp, tr = a.tilt_at(t); spin = a.spin * t if a.spin else 0.0; R_ = D["root"]
        r.location = world + Vector((R_["dx"], R_["dy"], hz + R_["dz"])); r.rotation_euler = (tr + spin * 0.6 + R_["roll"], tp + spin + R_["pitch"], st["yaw"] + R_["yaw"])
        g.key(f)
    PET_POSE = {"stand": "stand", "sit": "sit", "scared": "scared", "cheer": "happy", "fly": "fly", "happy": "happy"}
    def _pet2(s, nme, a, f, t):
        """Rigged pets: named poses when still, a procedural gallop when moving, hops use the jump pose."""
        c = s.G[nme]; p = c["pet"]; arm = c["root"]; st, world = s._common(nme, a, f, t)
        import gkm_pets as PM
        gt, _, gw = a.gait(t); prev, cur, w = a.base(t); mv = gw if gt else 0.0; hz = a.hop_z(t)
        poses = p["controls"]["poses"]; name = s.PET_POSE.get(cur, "stand")
        if name not in poses: name = "stand"
        if hz > 0.02 and "jump" in poses: name = "jump"
        if mv > 0.3 and name in ("stand", "happy"):
            ph = st["dist"] / (1.0 if gt == "run" else 0.6) * 2 * math.pi
            pd = {"rot": {}, "move": {"Root": (0, 0, 0.03 * abs(math.sin(ph)))}}
            for leg, off, A_ in (("FL", 0.0, 38), ("FR", 0.5, 38), ("BL", 0.25, 40), ("BR", 0.75, 40)):
                q = ph + off * 2 * math.pi
                pd["rot"][leg + "_Upper"] = (0, -A_ * math.sin(q) if leg[0] == "F" else A_ * math.sin(q), 0)
                pd["rot"][leg + "_Lower"] = (0, -25 * max(0.0, math.cos(q)), 0)
            pd["rot"]["Spine"] = (0, 5 * math.sin(2 * ph), 0); pd["rot"]["Tail1"] = (0, 10, 14 * math.sin(ph))
            PM.apply_pose(p, pd)
        else:
            PM.pose(p, name)
        try:
            blink = 1.0 if a._p.blink_at(f / FPS) >= 1 else 0.0
            PM.set_face(p, blink=blink, mouth=(0.5 * abs(math.sin(t * 11)) if a.talking(t) else 0.0))
        except Exception:
            pass
        tp, tr = a.tilt_at(t); spin = a.spin * t if a.spin else 0.0
        arm.location = world + Vector((0, 0, hz)); arm.rotation_euler = (tr, tp + spin, st["yaw"])
        arm.keyframe_insert("location", frame=f); arm.keyframe_insert("rotation_euler", frame=f)
        for pb in arm.pose.bones:
            pb.keyframe_insert("location", frame=f); pb.keyframe_insert("rotation_quaternion" if pb.rotation_mode == "QUATERNION" else "rotation_euler", frame=f)
        sk = p["skin"].data.shape_keys
        if sk:
            for kb in sk.key_blocks[1:]: kb.keyframe_insert("value", frame=f)
    def _camera(s, cam, frames):
        C = s.S.camera; prev = getattr(s, "_ceul", None)
        for f in frames:
            t = (f - s.f0) / FPS; k0 = cam[0]; k1 = cam[-1]
            for a, b in zip(cam, cam[1:]):
                if a[0] <= t <= b[0]: k0, k1 = a, b; break
            else:
                if t < cam[0][0]: k1 = cam[0]
                else: k0 = cam[-1]
            w = (ease if not getattr(s, "cam_linear", False) else (lambda q: max(0.0, min(1.0, q))))((t - k0[0]) / (k1[0] - k0[0])) if k1[0] > k0[0] else 0.0
            loc = Vector(k0[1]).lerp(Vector(k1[1]), w); tgt = Vector(k0[2]).lerp(Vector(k1[2]), w)
            C.location = loc; q = (tgt - loc).to_track_quat("-Z", "Y"); e = q.to_euler("XYZ", prev) if prev else q.to_euler("XYZ"); prev = e
            C.rotation_euler = e; C.data.lens = lerp(k0[3], k1[3], w)
            C.keyframe_insert("location", frame=f); C.keyframe_insert("rotation_euler", frame=f); C.data.keyframe_insert("lens", frame=f)
        s._ceul = None
    def _look(s, look):
        sun, sky, strength, sun_e, sun_c, sun_rot = LOOKS[look]; bg = s.S.world.node_tree.nodes["Background"]; SUN = s.S.objects["Sun"]
        bg.inputs["Color"].default_value = (*[x ** 2.2 for x in sky], 1); bg.inputs["Strength"].default_value = strength
        SUN.data.energy = sun_e; SUN.data.color = sun_c; SUN.rotation_euler = tuple(math.radians(a) for a in sun_rot)
        cl_, st_, hz_ = SKYX.get(look, (0.4, 0.0, None)); zen = tuple(min(1.0, c ** 2.8 * 1.05) for c in sky); hor = hz_ or tuple(c + (1 - c) * 0.4 for c in sky)
        for key_, val in (("Z", (*[x ** 2.2 for x in zen], 1)), ("H", (*[x ** 2.2 for x in hor], 1)), ("C", min(1.0, cl_ * 1.5)), ("S", st_), ("G", 1.0 if strength >= 0.45 else 0.75)):
            o_ = s.skyn[key_].outputs[0]; o_.default_value = val
            for f in (s.f0, s.f1): o_.keyframe_insert("default_value", frame=f)
        for f in (s.f0, s.f1):
            bg.inputs["Color"].keyframe_insert("default_value", frame=f); bg.inputs["Strength"].keyframe_insert("default_value", frame=f)
            SUN.data.keyframe_insert("energy", frame=f); SUN.data.keyframe_insert("color", frame=f); SUN.keyframe_insert("rotation_euler", frame=f)
    def finish(s):
        for o in list(bpy.data.objects) + list(bpy.data.lights) + list(bpy.data.cameras) + list(bpy.data.materials) + list(bpy.data.worlds):
            ad = getattr(o, "animation_data", None) or (getattr(o, "node_tree", None) and o.node_tree.animation_data)
            if ad and ad.action and not (hasattr(o, "type") and getattr(o, "type", "") == "ARMATURE" and False):
                for fc in ad.action.fcurves:
                    if "pose.bones" in fc.data_path: continue
                    for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
        s.S.frame_start = 1; s.S.frame_end = s.f - 1

LOOKS = {  # name: (sun?, sky colour, sky strength, sun energy, sun colour, sun rotation deg)
    "dawn": (1, (0.75, 0.8, 1.0), 0.8, 2.6, (1.0, 0.85, 0.7), (62, 0, -120)),
    "dawn_in": (1, (0.75, 0.8, 1.0), 0.5, 1.1, (1.0, 0.85, 0.7), (62, 0, -120)),
    "day": (1, (0.62, 0.8, 1.0), 1.0, 3.6, (1.0, 0.97, 0.92), (48, 0, -35)),
    "indoor": (1, (0.7, 0.82, 1.0), 0.5, 0.9, (1.0, 0.96, 0.9), (55, 0, -95)),
    "dusk": (1, (0.55, 0.4, 0.55), 0.35, 1.2, (1.0, 0.55, 0.3), (78, 0, -60)),
    "night": (0, (0.05, 0.07, 0.16), 0.3, 0.45, (0.55, 0.65, 1.0), (50, 0, -95)),
    "game": (1, (0.5, 0.45, 0.95), 0.9, 2.2, (1.0, 0.95, 1.0), (40, 0, -30)),
    "void": (0, (0.02, 0.01, 0.06), 0.3, 0.0, (1, 1, 1), (40, 0, -30)),
    "backstage": (0, (0.06, 0.06, 0.1), 0.4, 0.9, (1.0, 0.9, 0.75), (35, 0, 20)),
}
SKYX = {  # look: (cloud cover, stars, horizon colour or None)
    "dawn": (0.55, 0.0, (1.0, 0.82, 0.7)), "dawn_in": (0.55, 0.0, (1.0, 0.82, 0.7)), "day": (0.6, 0.0, None), "indoor": (0.5, 0.0, None),
    "dusk": (0.5, 0.25, (1.0, 0.55, 0.3)), "night": (0.18, 1.0, (0.1, 0.13, 0.3)), "game": (0.35, 0.0, (0.85, 0.6, 1.0)), "void": (0.0, 0.7, (0.06, 0.02, 0.14)), "backstage": (0.0, 0.0, (0.08, 0.08, 0.13))}
def setattr_path(o, path, value):
    parts = path.split("."); tgt = o
    for p in parts[:-1]: tgt = getattr(tgt, p)
    setattr(tgt, parts[-1], value)
