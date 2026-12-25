"""Lifelike layer for the Gimkit movie: every actor gets a Persona seeded from its name (start offset,
speed, amplitude, handedness, blink / glance / weight-shift / fidget schedules), pose changes ease with
anticipation and settle, looks are led by the eyes, and crowds react from a weighted list so no two
actors do the same thing on the same frame.

Episode files use:
    import gk_life as life
    life.crowd(acts, names, t, "question", toward=(x, y))      # the class is asked something at time t
    life.crowd(acts, names, t, "win");  "start";  "work";  "shock";  "lose"
Stage.shot() calls life.desync(acts) on every shot, so old loops that key the same pose at the same time on a
group are pulled apart automatically."""
import math, random, zlib, bisect
FPS = 24
HORIZON = 720.0                                                  # seconds of schedule per actor (an episode is 540 s)

def seed(name): return zlib.crc32(str(name).encode("utf8")) & 0xffffffff      # stable across runs (hash() is not)
def ease(q): q = max(0.0, min(1.0, q)); return q * q * (3 - 2 * q)
def wrap(a): return (a + math.pi) % (2 * math.pi) - math.pi
def ease_as(q, ant=0.07, over=0.06):
    """0 -> 1 with a small wind-up the other way first, an overshoot, then a settle."""
    if q <= 0: return 0.0
    if q >= 1: return 1.0
    a, b = 0.16, 0.70
    if q < a: return -ant * math.sin(math.pi * q / a) ** 2
    if q < b: return (1 + over) * ease((q - a) / (b - a))
    return 1 + over * (1 - ease((q - b) / (1 - b)))
def spring(t, t0, amp=1.0, freq=9.0, damp=4.0, phase=0.0):
    """Damped ring-down starting at t0 (0 before it): amp * exp(-damp * v) * cos(freq * v + phase). For settles and wobbles."""
    v = t - t0
    return 0.0 if v < 0 else amp * math.exp(-damp * v) * math.cos(freq * v + phase)
def bell(t, t0, t1):
    """0 -> 1 -> 0 over [t0, t1] (sin^2)."""
    return 0.0 if t <= t0 or t >= t1 else math.sin(math.pi * (t - t0) / (t1 - t0)) ** 2
def env(t, t0, t1, rise=0.3, fall=0.3, shaped=False):
    """Pulse that is 1 inside [t0 + rise, t1 - fall] and eases at both ends (shaped: anticipation + overshoot on the way in)."""
    if t <= t0 or t >= t1: return 0.0
    rise = min(rise, (t1 - t0) * 0.5); fall = min(fall, (t1 - t0) * 0.5)
    if t < t0 + rise: return ease_as((t - t0) / rise) if shaped else ease((t - t0) / rise)
    if t > t1 - fall: return ease((t1 - t) / fall)
    return 1.0

FIDGETS = ("tilt", "shrug", "twist", "tap", "back", "down", "nod", "tilt", "twist", "settle")
class Persona:
    def __init__(s, name):
        r = random.Random(seed(name)); s.name = name; s.seed = seed(name)
        s.off = r.uniform(0.2, 1.5)                              # start offset (s) for anything the actor chooses to do
        s.speed = r.uniform(0.85, 1.15)                          # tempo
        s.amp = r.uniform(0.75, 1.25)                            # how big they move
        s.hand = "L" if r.random() < 0.28 else "R"
        s.lag = r.randint(4, 10) / FPS                           # reaction delay after a cause
        s.breath = r.uniform(1.45, 2.25)                         # rad / s
        s.ph = [r.uniform(0, 2 * math.pi) for _ in range(10)]
        s.blinks = []; t = r.uniform(0.2, 3.0)
        while t < HORIZON:
            s.blinks.append(t)
            if r.random() < 0.12: s.blinks.append(t + 0.33)
            t += r.uniform(1.6, 5.6)
        s.glances = s._events(r, (2.2, 7.0), (0.5, 1.9), lambda: (r.uniform(-0.5, 0.5), r.uniform(-0.12, 0.1)))
        s.fidgets = s._events(r, (4.0, 11.0), (0.9, 2.4), lambda: (r.choice(FIDGETS), r.choice((-1, 1))))
        s.shifts = []; t = -r.uniform(0, 5)
        while t < HORIZON: s.shifts.append((t, r.uniform(-1, 1), r.uniform(-1, 1))); t += r.uniform(3.0, 8.5)
        s.bursts = []; t = -r.uniform(0, 3)                      # typing comes in bursts with pauses
        while t < HORIZON: d = r.uniform(1.1, 4.2); s.bursts.append((t, t + d)); t += d + r.uniform(0.35, 1.7)
        s._bk = [b[0] for b in s.bursts]; s._gk = [g[0] for g in s.glances]; s._fk = [g[0] for g in s.fidgets]; s._sk = [g[0] for g in s.shifts]
    @staticmethod
    def _events(r, gap, dur, make):
        out = []; t = r.uniform(0.3, gap[1])
        while t < HORIZON: d = r.uniform(*dur); out.append((t, t + d, make())); t += d + r.uniform(*gap)
        return out
    def rng(s, *salt): return random.Random(s.seed ^ seed("|".join(str(x) for x in salt)))
    def blink_at(s, T, half=1.0 / FPS):
        """1 on the sample nearest a blink, part-closed on its neighbours (rigs are keyed every 2 frames)."""
        i = bisect.bisect_left(s.blinks, T); d = min(abs(T - s.blinks[j]) for j in (i - 1, i) if 0 <= j < len(s.blinks))
        return 1.0 if d <= half else 0.3 if d <= 3 * half else 0.0
    def _cur(s, keys, lst, T):
        i = bisect.bisect_right(keys, T) - 1
        return lst[i] if i >= 0 else None
    def glance_at(s, T):
        g = s._cur(s._gk, s.glances, T)
        if not g or T >= g[1]: return 0.0, 0.0
        k = env(T, g[0], g[1], 0.12, 0.2); return g[2][0] * k, g[2][1] * k
    def fidget_at(s, T):
        g = s._cur(s._fk, s.fidgets, T)
        if not g or T >= g[1]: return None, 0.0, 0.0, 1
        u = (T - g[0]) / (g[1] - g[0]); return g[2][0], math.sin(math.pi * u) ** 2, T - g[0], g[2][1]
    def shift_at(s, T):
        i = max(1, bisect.bisect_right(s._sk, T) - 1); t0, a1, b1 = s.shifts[i]; _, a0, b0 = s.shifts[i - 1]
        w = ease((T - t0) / 1.1); return a0 + (a1 - a0) * w, b0 + (b1 - b0) * w
    def typing_at(s, T):
        b = s._cur(s._bk, s.bursts, T)
        return env(T, b[0], b[1], 0.15, 0.15) if b and T < b[1] else 0.0

_P = {}
def persona(name):
    if name not in _P: _P[name] = Persona(name)
    return _P[name]

# ------------------------------------------------------------------ humans
def add(P, b, dp=0.0, dy=0.0, dr=0.0): v = P[b]; P[b] = (v[0] + dp, v[1] + dy, v[2] + dr)
MIRROR_POSES = {"wave", "think", "phone", "sit_raise", "sit_half", "sit_chin", "sit_fist"}
def mirror(P):
    out = dict(P)
    for k, v in P.items():
        if k == "lift": continue
        o = k[:-1] + ("R" if k.endswith("_L") else "L") if k[-2:] in ("_L", "_R") else k
        out[o] = (v[0], -v[1], -v[2])
    return out
ACTIVE = {"sit_cheer": 1.0, "sit_fist": 0.9, "sit_raise": 0.55, "sit_half": 0.4, "sit_clap": 1.0, "cheer": 1.0, "sit_startle": 0.35,
          "point": 0.3, "wave": 0.9, "sit_whisper_L": 0.25, "sit_whisper_R": 0.25, "cross": 0.22, "think": 0.25, "sit_chin": 0.2, "sit_back": 0.18}
def human_idle(P, p, T, seated, moving, cur, age=0.0, calm=1.0):
    """Always-on life: breath, weight shift, fidget. Returns the idle eye glance (yaw, pitch) and head share."""
    A = p.amp; br = math.sin(T * p.breath + p.ph[0])
    add(P, "Chest", 0.016 * A * br); add(P, "Spine", -0.006 * A * br); P["lift"] += 0.003 * br
    add(P, "UpperArm_L", 0, 0, 0.012 * br); add(P, "UpperArm_R", 0, 0, -0.012 * br)
    if moving > 0.5: return (0.0, 0.0), (0.0, 0.0)
    if cur in ACTIVE:                                            # a held reaction never freezes: it pumps, shakes, rocks
        f = p.speed * (2.2 + 1.6 * ((p.seed >> 5) % 7) / 6.0); w = math.sin(T * f * 2 * math.pi + p.ph[1]); w2 = math.sin(T * f * 4.1 + p.ph[2])
        k = ACTIVE[cur] * A * (0.3 + 0.7 * math.exp(-age / 1.1))     # a big burst that fades, not a metronome
        if cur.endswith("clap"): add(P, "ForeArm_L", 0, 0, 0.22 * k * max(0, w)); add(P, "ForeArm_R", 0, 0, -0.22 * k * max(0, w))
        else:
            add(P, "UpperArm_R", 0.16 * k * w, 0, -0.06 * k * w2); add(P, "ForeArm_R", 0.22 * k * w)
            add(P, "UpperArm_L", 0.12 * k * w2, 0, 0.05 * k * w); add(P, "ForeArm_L", 0.16 * k * w2)
        add(P, "Spine", 0.03 * k * w2, 0, 0.05 * k * w); add(P, "Chest", 0, 0.07 * k * w, 0); add(P, "Head", 0.05 * k * w2, 0.06 * k * w, 0.07 * k * w)
        P["lift"] += 0.012 * k * abs(w)
    sa, sb = p.shift_at(T); sa *= calm; sb *= calm
    if seated: add(P, "Spine", 0.035 * A * sb, 0.02 * sa, 0.035 * A * sa); add(P, "Chest", 0, 0.03 * A * sb, -0.012 * sa); add(P, "Head", 0.02 * sb, 0, -0.025 * sa)
    else:
        add(P, "Spine", 0.02 * sb, 0.03 * A * sb, 0.06 * A * sa); add(P, "Chest", 0, 0.06 * A * sb, -0.03 * sa); add(P, "Head", 0.02 * sb, 0.05 * sa, -0.04 * sa)
        add(P, "UpperArm_L", 0.05 * A * sb, 0, 0.03 * sa); add(P, "UpperArm_R", -0.04 * A * sa, 0, -0.03 * sb); add(P, "ForeArm_L", 0.08 * A * abs(sb)); add(P, "ForeArm_R", 0.08 * A * abs(sa))
    kind, e, u, sg = p.fidget_at(T); e *= A * calm
    if kind == "tilt": add(P, "Head", 0, 0, 0.13 * e * sg); add(P, "Neck", 0, 0, 0.04 * e * sg)
    elif kind == "shrug": add(P, "UpperArm_L", 0, 0, 0.11 * e); add(P, "UpperArm_R", 0, 0, -0.11 * e); add(P, "Head", -0.04 * e)
    elif kind == "twist": add(P, "Chest", 0, 0.1 * e * sg); add(P, "Head", 0, 0.08 * e * sg)
    elif kind == "tap": add(P, "Foot_R" if sg > 0 else "Foot_L", 0.22 * e * abs(math.sin(u * 13)))
    elif kind == "back" and seated and cur != "type": add(P, "Spine", 0.09 * e); add(P, "Head", -0.05 * e)
    elif kind == "down": add(P, "Head", -0.14 * e); add(P, "Neck", -0.05 * e)
    elif kind == "nod": add(P, "Head", 0.06 * e * math.sin(u * 9))
    elif kind == "settle": P["lift"] += 0.012 * e; add(P, "Spine", -0.03 * e)
    return p.glance_at(T), p.glance_at(T - 0.125)

def look_parts(looks, t, p):
    """Eyes lead, then the head, then the chest. Returns eye yaw, eye pitch, head yaw, head pitch, chest yaw."""
    gy = gp = hy = hp = cy = 0.0; v = p.speed
    for t0, t1, y, pt in looks:
        if t < t0 or t > t1 + 0.5: continue
        E = env(t, t0, t1, 0.12, 0.22)
        H = env(t, t0 + 0.09, t1 + 0.1, 0.40 / v, 0.5 / v, shaped=True)
        C = env(t, t0 + 0.22, t1 + 0.2, 0.6 / v, 0.65 / v)
        gy += y * E; gp += pt * E; hy += y * 0.72 * H; hp += pt * 0.8 * H; cy += y * 0.14 * C
    return max(-0.6, min(0.6, gy - hy - cy)), max(-0.35, min(0.35, gp - hp)), hy, hp, cy
def look_blink(looks, t):
    """People blink as a big gaze shift starts."""
    return any(abs(y) > 0.4 and abs(t - (t0 + 0.06)) <= 1.0 / FPS for t0, t1, y, pt in looks)

FACE = {"sit_cheer": ("happy", 1.0), "cheer": ("happy", 1.0), "sit_fist": ("happy", 0.9), "sit_clap": ("happy", 0.8), "wave": ("happy", 0.6),
        "scared": ("scared", 1.0), "fall": ("scared", 1.0), "hang": ("scared", 0.9), "startle": ("surprised", 1.0), "sit_startle": ("surprised", 0.9),
        "sit_slump": ("sad", 0.7), "cross": ("angry", 0.35), "sit_back": ("angry", 0.2), "sit_raise": ("happy", 0.35), "sit_half": ("surprised", 0.25)}
def blink_value(p, a, t, T, step=2):
    """Lid closure 0..1 at this sample: the actor's random blinks (unless calmed off), a blink as a big gaze shift starts,
    and blinks asked for with Act.blink(t). Keyed every frame (step 1) a blink is 4 frames: shut fast, open slower."""
    v = 0.0
    if step >= 2:
        if getattr(a, "rand_blinks", True): v = p.blink_at(T)
        if look_blink(a.looks, t): v = 1.0
        for tb in getattr(a, "blinks", ()):
            d = abs(t - tb) * FPS; v = max(v, 1.0 if d <= 1.0 else 0.3 if d <= 3.0 else 0.0)
        return v
    def shape(d):                                                # d = frames after the blink moment
        return 0.55 if -1.5 <= d < -0.5 else 1.0 if -0.5 <= d <= 0.5 else 0.7 if 0.5 < d <= 1.5 else 0.25 if 1.5 < d <= 2.5 else 0.0
    if getattr(a, "rand_blinks", True):
        i = bisect.bisect_left(p.blinks, T)
        for j in (i - 1, i):
            if 0 <= j < len(p.blinks): v = max(v, shape((T - p.blinks[j]) * FPS))
    for t0, t1, y, pt in a.looks:
        if abs(y) > 0.4: v = max(v, shape((t - t0 - 0.06) * FPS))
    for tb in getattr(a, "blinks", ()): v = max(v, shape((t - tb) * FPS))
    return v
def expr_track(a, F, t):
    """Blend of the Act.expr() keys at time t -> {shape key: value}. Each key eases in over its own dur from what was there."""
    cur = {}
    for tk, what, amount, dur in sorted(a.exprs, key=lambda e: e[0]):
        if t < tk: break
        tgt = {k: v * amount for k, v in (F.EXPRESSIONS[what].items() if isinstance(what, str) else what.items())}
        w = ease((t - tk) / max(dur, 1e-3)); cur = {k: cur.get(k, 0.0) + (tgt.get(k, 0.0) - cur.get(k, 0.0)) * w for k in set(cur) | set(tgt)}
    return cur
def face(c, p, a, t, T, cur, prev, w, eye, k=None, step=2):
    """Blink, eye direction, expression and mouth shapes for a human with a Face (no-op for rigs without one).
    Order: resting face and pose expression, then the Act.expr() track (replaces the resting face once it has any key),
    then talk shapes, blink, and last the shape keys a do() hook put in k["face"]."""
    F = c.get("face")
    if F is None: return
    try:
        for kk in F.keys: F._kb(kk).value = 0.0
        w = max(0.0, min(1.0, w)); tr = expr_track(a, F, t) if getattr(a, "exprs", None) else None
        if tr is None:
            if FACE.get(cur, ("", 0))[0] not in ("sad", "angry", "scared"): F.set("smile", 0.22); F.set("brow_up_L", 0.18); F.set("brow_up_R", 0.18)   # resting face is friendly, not stern
            for nm, kw in ((prev, 1 - w), (cur, w)):
                ex = FACE.get(nm)
                if ex and kw > 0:
                    for kk, v in F.EXPRESSIONS[ex[0]].items(): F.set(kk, F.get(kk) + v * ex[1] * kw)
        else:
            for kk, v in tr.items(): F.set(kk, v)
        if a.talking(t):
            o = abs(math.sin(t * 11.0 * p.speed + p.ph[3])) * (0.55 + 0.45 * math.sin(t * 3.1 + p.ph[4]))
            F.set("mouth_open", max(F.get("mouth_open"), 0.55 * o)); F.set("mouth_wide", 0.35 * max(0.0, math.sin(t * 6.3 + p.ph[5])) * o); F.set("mouth_O", 0.4 * max(0.0, math.sin(t * 4.1 + p.ph[6])) * o)
            F.set("brow_up_L", F.get("brow_up_L") + 0.2 * o); F.set("brow_up_R", F.get("brow_up_R") + 0.2 * o)
        b = blink_value(p, a, t, T, step)
        if k and k.get("blink") is not None: b = k["blink"]
        if b: F.blink(max(b, F.get("blink_L")))
        for kk, v in (k or {}).get("face", {}).items(): F.set(kk, v)
        F.look(eye[0], eye[1])
    except Exception as e:
        if not c.get("_face_err"): c["_face_err"] = 1; print("face", p.name, e, flush=True)
def face_key(c, f):
    F = c.get("face")
    if F is None: return
    try:
        for k in F.keys: F._kb(k).keyframe_insert("value", frame=f)
        for b in ("Eye_L", "Eye_R"): F.armature.pose.bones[b].keyframe_insert("rotation_quaternion", frame=f)
    except Exception: pass

# ------------------------------------------------------------------ groups
def desync(acts, win=3.0 / FPS, verbose=True):
    """No two actors may start the same pose (or hop) within `win` seconds of each other. Later arrivals are
    pushed back by their own seeded delay. Returns the number of events moved."""
    ev = sorted((t, n, i) for n, a in acts.items() for i, (t, nm) in enumerate(a.poses) if t > 0.01)
    taken = {}; moved = 0
    for t, n, i in ev:
        a = acts[n]; nm = a.poses[i][1]; p = persona(n); L = taken.setdefault(nm, []); t2 = t; k = 0
        nxt = min([x for x, _ in a.poses if x > t + 1e-6], default=1e9)
        while any(abs(t2 - x) < win for x in L) and k < 40:
            k += 1; t2 = t + p.off * 0.45 + 0.125 * (k - 1) * (0.7 + 0.6 * (p.ph[1] / 6.2832))
        if t2 > nxt - 0.3: t2 = max(t, nxt - 0.3)
        if t2 != t: a.poses[i] = (t2, nm); moved += 1
        L.append(t2)
    H = sorted((h[0], n, i) for n, a in acts.items() for i, h in enumerate(a.hops)); L = []
    for t, n, i in H:
        t2 = t; k = 0; p = persona(n)
        while any(abs(t2 - x) < win for x in L) and k < 40: k += 1; t2 = t + 0.05 + 0.3 * (p.off - 0.2) / 1.3 + 0.09 * (k - 1)
        if t2 != t: h = acts[n].hops[i]; acts[n].hops[i] = (t2,) + tuple(h[1:]); moved += 1
        L.append(t2)
    if moved and verbose: print("desync moved", moved, flush=True)
    return moved
def unison(acts, win=2.0 / FPS):
    """Audit: list of (pose, time, [actors]) where two or more actors start the same pose inside `win`."""
    ev = sorted((nm, t, n) for n, a in acts.items() for t, nm in a.poses if t > 0.01); out = []; grp = []
    for nm, t, n in ev:
        if grp and (grp[-1][0] != nm or t - grp[-1][1] > win):
            if len(grp) > 1: out.append((grp[0][0], grp[0][1], [g[2] for g in grp]))
            grp = []
        grp.append((nm, t, n))
    if len(grp) > 1: out.append((grp[0][0], grp[0][1], [g[2] for g in grp]))
    return out

# situation -> [(weight, action)]
SITUATIONS = {
    "question": [(3, "raise_early"), (3, "raise_late"), (2, "half_raise"), (2, "look_neighbour"), (2, "keep_typing"), (1, "slump"), (2, "whisper"), (2, "look_front"), (1, "think")],
    "win":      [(3, "cheer"), (2, "fist"), (2, "clap"), (2, "look_neighbour"), (1, "slump"), (1, "lean_back"), (2, "look_front"), (2, "late_cheer"), (1, "whisper")],
    "lose":     [(3, "slump"), (2, "lean_back"), (2, "look_neighbour"), (2, "think"), (1, "keep_typing"), (2, "look_front"), (1, "whisper")],
    "start":    [(3, "lean_in"), (3, "type_now"), (2, "type_late"), (1, "lean_back"), (2, "look_neighbour"), (1, "fist"), (1, "slump"), (2, "look_front")],
    "work":     [(4, "type_now"), (2, "look_front"), (1, "think"), (2, "look_neighbour"), (1, "lean_back"), (1, "slump"), (2, "lean_in"), (1, "whisper")],
    "shock":    [(3, "startle"), (2, "look_neighbour"), (2, "lean_in"), (2, "look_front"), (2, "whisper"), (1, "lean_back"), (1, "freeze")],
    "listen":   [(4, "look_front"), (2, "think"), (2, "lean_back"), (1, "look_neighbour"), (1, "slump"), (2, "lean_in"), (1, "keep_typing")],
}
# what a gim (no arms, no chair) does for the same idea
GIM_ACT = {"raise_early": "hop", "raise_late": "hop_late", "half_raise": "bounce", "cheer": "hop2", "late_cheer": "hop_late", "fist": "hop", "clap": "bounce",
           "whisper": "look_neighbour", "keep_typing": "freeze", "type_now": "freeze", "type_late": "look_front", "lean_in": "lean_in", "lean_back": "lean_back",
           "slump": "sad", "think": "think", "startle": "startle", "look_neighbour": "look_neighbour", "look_front": "look_front", "freeze": "freeze"}
def _neighbours(acts, names, t, reach=2.3):
    pos = {n: acts[n].pos(t) for n in names}; out = {}
    for n in names:
        d = sorted(((pos[m] - pos[n]).length, m) for m in names if m != n)
        out[n] = [m for dist, m in d[:3] if dist < reach] or [m for dist, m in d[:1]]
    return out, pos
def crowd(acts, names, t, situation, rest=None, toward=None, hold=(0.8, 1.9), gim=False, weights=None, verbose=True):
    """A group reacts to one cause at time t, each actor in its own way and on its own frame.
    acts: {name: Act}; names: who reacts; situation: key of SITUATIONS (or pass weights=[(w, action), ...]).
    rest: pose each actor returns to (default: the pose it holds at t). toward: set-local (x, y) of the thing
    they look at for "look_front" (board, teacher, screen); None = straight ahead and a little up.
    gim=True uses hops / squash / looks instead of arm poses. Returns {name: (action, start time)}."""
    table = list(weights or SITUATIONS[situation]); names = [n for n in names if n in acts]
    nb, pos = _neighbours(acts, names, t); R = random.Random(seed(situation) ^ int(t * FPS) ^ seed(",".join(sorted(names))))
    order = names[:]; R.shuffle(order); chosen = {}; count = {}; cap = max(1, math.ceil(len(names) / 4.0)); times = []
    for n in order:
        p = persona(n); r = p.rng(situation, int(t * FPS)); a = acts[n]
        ban = {chosen[m][0] for m in nb[n] if m in chosen} | {k for k, c in count.items() if c >= cap}
        pool = [(w, k) for w, k in table if k not in ban] or [(w, k) for w, k in table if count.get(k, 0) < cap] or table
        x = r.uniform(0, sum(w for w, _ in pool)); act = pool[-1][1]
        for w, k in pool:
            x -= w
            if x <= 0: act = k; break
        count[act] = count.get(act, 0) + 1
        late = act in ("raise_late", "late_cheer", "type_late"); look = act in ("look_neighbour", "look_front", "startle", "freeze", "whisper")
        ts = t + (p.lag if look else p.off * (0.55 if not late else 1.0) + (r.uniform(0.9, 1.6) if late else 0.0))
        while any(abs(ts - x_) < 2.5 / FPS for x_ in times): ts += 2.0 / FPS
        times.append(ts); chosen[n] = (act, ts)
    for n, (act, ts) in chosen.items():
        p = persona(n); r = p.rng(situation, int(t * FPS), "do"); a = acts[n]; h = r.uniform(*hold) / p.speed; back = rest or a.base(t)[1]
        m = nb[n][0]; d = pos[m] - pos[n]; ny = max(-1.0, min(1.0, wrap(math.atan2(d.y, d.x) - a.yaw(t))))
        if toward is not None: e = (toward[0] - pos[n].x, toward[1] - pos[n].y); fy = max(-0.9, min(0.9, wrap(math.atan2(e[1], e[0]) - a.yaw(t)))); fp = 0.12
        else: fy, fp = r.uniform(-0.12, 0.12), 0.14
        if gim: _gim_do(a, GIM_ACT.get(act, "freeze"), ts, h, ny, fy, fp, r, back)
        else: _human_do(a, act, ts, h, ny, fy, fp, r, back, acts.get(m), persona(m), chosen.get(m, ("", 0))[0])
    if verbose: print("crowd", situation, "t=%.1f" % t, " ".join("%s:%s@%.2f" % (n, a_, ts) for n, (a_, ts) in sorted(chosen.items(), key=lambda kv: kv[1][1])), flush=True)
    return chosen
def _human_do(a, act, ts, h, ny, fy, fp, r, back, mate, mp, mate_act):
    P = a.pose; L = a.look
    if act == "raise_early": L(ts - 0.15, ts + h, fy, fp); P(ts, "sit_raise"); P(ts + h, back)
    elif act == "raise_late": L(ts - 1.0, ts - 0.25, ny); L(ts - 0.1, ts + h * 0.8, fy, fp); P(ts, "sit_raise"); P(ts + h * 0.8, back)
    elif act == "half_raise": L(ts - 0.2, ts + h * 0.5, fy, fp); P(ts, "sit_half"); L(ts + h * 0.5 + 0.1, ts + h * 0.5 + 1.0, ny); P(ts + h * 0.6, back)
    elif act == "look_neighbour": L(ts, ts + h * 0.7, ny); P(ts + 0.1, "sit_whisper_L" if ny > 0 else "sit_whisper_R"); P(ts + h * 0.7, back); L(ts + h * 0.7 + 0.3, ts + h * 0.7 + 1.4, fy, fp)
    elif act == "keep_typing": P(ts, "type"); L(ts + h * 0.6, ts + h * 0.6 + 0.7, fy, fp); P(ts + h + 1.0, back) if back != "type" else None
    elif act == "slump": P(ts + 0.3, "sit_slump"); P(ts + 0.3 + h * 1.3, back)
    elif act == "whisper":
        P(ts, "sit_whisper_L" if ny > 0 else "sit_whisper_R"); L(ts - 0.1, ts + h, ny * 0.8); P(ts + h, back)
        if mate is not None and mate_act in ("keep_typing", "look_front", "slump", "lean_back", "think", "type_now", "freeze", "lean_in"):   # the neighbour notices
            mate.look(ts + 0.25 + mp.lag, ts + h * 0.8, -ny * 0.7)
    elif act == "look_front": L(ts, ts + h, fy, fp); P(ts + 0.2, "sit_lean") if r.random() < 0.7 else None; P(ts + h, back) if a.poses[-1][1] == "sit_lean" else None
    elif act == "think": P(ts, "sit_chin"); L(ts + 0.1, ts + h, fy * 0.5, 0.2); P(ts + h, back)
    elif act == "cheer": P(ts, "sit_cheer"); P(ts + h * 0.6, back)
    elif act == "late_cheer": L(ts - 0.9, ts - 0.2, ny); P(ts, "sit_cheer"); P(ts + h * 0.45, back)
    elif act == "fist": P(ts, "sit_fist"); P(ts + h * 0.5, back)
    elif act == "clap": P(ts, "sit_clap"); P(ts + h * 0.65, back)
    elif act == "lean_back": P(ts, "sit_back"); L(ts + 0.3, ts + h, fy, fp); P(ts + h * 1.2, back)
    elif act == "lean_in": P(ts, "sit_lean"); P(ts + h * 1.1, back)
    elif act == "type_now": P(ts, "type")
    elif act == "type_late": L(ts - 1.0, ts - 0.2, fy, fp); P(ts, "type")
    elif act == "startle": P(ts, "sit_startle"); L(ts, ts + h, fy, fp); P(ts + 0.7 + 0.3 * r.random(), "sit_lean"); P(ts + h, back)
    elif act == "freeze": L(ts, ts + h, fy, fp)
def _gim_do(a, act, ts, h, ny, fy, fp, r, back):
    if act == "hop": a.look(ts - 0.2, ts + h, fy, fp); a.hop(ts, r.uniform(0.18, 0.3), r.uniform(0.36, 0.46))
    elif act == "hop2": a.hop(ts, r.uniform(0.2, 0.32), 0.4); a.hop(ts + r.uniform(0.6, 0.8), r.uniform(0.14, 0.24), 0.36); a.pose(ts, "happy"); a.pose(ts + h, back)
    elif act == "hop_late": a.look(ts - 0.9, ts - 0.2, ny); a.hop(ts, r.uniform(0.16, 0.26), 0.4)
    elif act == "bounce": a.hop(ts, 0.08, 0.26); a.hop(ts + 0.4, 0.06, 0.24); a.look(ts, ts + h, fy, fp)
    elif act == "look_neighbour": a.look(ts, ts + h * 0.7, ny); a.look(ts + h * 0.7 + 0.3, ts + h * 0.7 + 1.3, fy, fp)
    elif act == "look_front": a.look(ts, ts + h, fy, fp)
    elif act == "lean_in": a.tilt(ts, 0.14); a.look(ts, ts + h, fy, fp); a.tilt(ts + h, 0.0)
    elif act == "lean_back": a.tilt(ts, -0.12); a.tilt(ts + h, 0.0)
    elif act == "sad": a.pose(ts + 0.3, "sad"); a.pose(ts + h * 1.2, back)
    elif act == "think": a.pose(ts, "think"); a.look(ts + 0.1, ts + h, fy * 0.5, 0.3); a.pose(ts + h, back)
    elif act == "startle": a.hop(ts, 0.1, 0.22); a.pose(ts, "scared"); a.look(ts, ts + h, fy, fp); a.pose(ts + h * 0.6, back)
    elif act == "freeze": a.look(ts + 0.2, ts + h, fy, fp)

def hold_cuts(stage, objects=None):
    """Characters are shared between shots, so their last key of one shot is one frame before their first key of the next,
    somewhere else entirely. Make every key on a shot's last frame CONSTANT so nothing interpolates across a cut
    (with motion blur whose shutter starts on the frame, no streaks; a centred shutter still needs render-side care)."""
    import bpy
    last = {f1 for _, f0, f1 in stage.shots}; n = 0
    roots = [c["root"] for c in list(stage.H.values()) + list(stage.G.values())]; fam = set()
    def walk(o):
        fam.add(o)
        for ch in o.children: walk(ch)
    for r_ in roots: walk(r_)
    ids = list(fam) + [o.data.shape_keys for o in fam if getattr(o.data, "shape_keys", None)]
    for idb in ids:
        ad = getattr(idb, "animation_data", None)
        if not (ad and ad.action): continue
        for fc in ad.action.fcurves:
            for kp in fc.keyframe_points:
                if int(round(kp.co[0])) in last: kp.interpolation = "CONSTANT"; n += 1
    print("hold_cuts", n, flush=True); return n
