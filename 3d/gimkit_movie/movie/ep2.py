"""Gimkit: The Movie - Episode 2 (ch.3 "Backstage", ch.4 "Gimtopia After Hours"). One .blend, one 9-minute timeline.
usage: python ep2.py out.blend [--only shot1,shot2]   (bpy 4.5)"""
import bpy, sys, os, math, random, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, "/home/user")
from mathutils import Vector
OUT = sys.argv[1]; ONLY = set(sys.argv[3].split(",")) if len(sys.argv) > 3 and sys.argv[2] == "--only" else None
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene; S.render.fps = 24; S.render.resolution_x = 1920; S.render.resolution_y = 804
S.render.engine = "CYCLES"; S.cycles.samples = 48; S.cycles.use_denoising = True; S.view_settings.view_transform = "Standard"
S.world = bpy.data.worlds.new("World"); S.world.use_nodes = True
sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN")); S.collection.objects.link(sun); sun.data.angle = 0.05
cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera")); S.collection.objects.link(cam); S.camera = cam; cam.data.clip_end = 600; cam.rotation_mode = "XYZ"; cam.data.sensor_fit = "HORIZONTAL"   # 2.39:1 scope: keep the horizontal field, crop top and bottom
import gk_assets as gk, gk_cast as gc, gk_sets as gs, gk_anim as ga
from gk_anim import Act
gs.init_mats(); pi = math.pi; N, E, W_, So = pi / 2, 0.0, pi, -pi / 2
import gk_direct; gk_direct.KEEP |= {("gate", 1), ("gate", 2), ("gate", 3), ("gate", 4)} | {(n_, i_) for n_ in ("town_reveal", "mayor", "coinz", "empty", "dot", "diner", "nana", "home", "window", "edge") for i_ in range(40)}      # hand-framed: the director leaves every hold of these shots alone

# ------------------------------------------------------------------ world: every set lives in the same file, far apart
import gk_sets2 as g2
ORG = dict(BACK=(0, 1200, 0), GATE=(0, 1400, 0), TOWN=(0, 1700, 0), DINER=(0, 2000, 0), HOME=(0, 2200, 0))
SETS = {}
for k, fn in (("BACK", gs.backstage), ("GATE", g2.gate), ("TOWN", g2.town), ("DINER", g2.diner), ("HOME", g2.home)):
    SETS[k] = fn(ORG[k]); print("set", k, flush=True)
BK, GT, TW, DN, HM = (SETS[k][1] for k in ("BACK", "GATE", "TOWN", "DINER", "HOME"))
KIDS = ["Jack", "William", "Emma"]; STUD = ["Student%d" % i for i in range(1, 9)]
HUM = {}
GIM = gc.build_gims([gc.JACK_GIM, gc.WILL_GIM, gc.EMMA_GIM] + gc.NAMED + gc.EXTRAS); print("gims", len(GIM), flush=True)
EXN = [e[0] for e in gc.EXTRAS]; NMN = [e[0] for e in gc.NAMED]
ST = ga.Stage(S, HUM, GIM)

# ------------------------------------------------------------------ small helpers
def wv(setk, p): o = ORG[setk]; return (o[0] + p[0], o[1] + p[1], o[2] + p[2])
def keyv(o, path, f, v):
    setattr(o, path, v); o.keyframe_insert(path, frame=max(1, f))
def ekey(m, f, strength):
    b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Strength"].default_value = strength; b.inputs["Emission Strength"].keyframe_insert("default_value", frame=max(1, f))
def lights(objs, e):
    for o in objs:
        for f in (ST.f0, ST.f1): o.data.energy = e; o.data.keyframe_insert("energy", frame=f)
def own(o):
    if not o.get("own"): o.data.materials[0] = o.data.materials[0].copy(); o["own"] = 1
    return o.data.materials[0]
def glowk(o, t, e): ekey(own(o), ST.fr(t), e)
def hold(o, path, v):                                           # constant through the current shot
    for f in (ST.f0, ST.f1): keyv(o, path, f, v)
def at(o, path, t, v): keyv(o, path, ST.fr(t), v)
def shot_light(nm, setk, loc, tgt, e, size=2.0, col=(1, 1, 1)):  # an area light that only burns during the current shot (energy 0 elsewhere)
    ld = bpy.data.lights.new(nm, "AREA"); ld.size = size; ld.color = col; o = bpy.data.objects.new(nm, ld); S.collection.objects.link(o)
    o.location = wv(setk, loc); o.rotation_euler = (Vector(wv(setk, tgt)) - o.location).to_track_quat("-Z", "Y").to_euler()
    for f, v in ((1, 0.0), (ST.f0 - 1, 0.0), (ST.f0, e), (ST.f1, e), (ST.f1 + 1, 0.0)): ld.energy = v; ld.keyframe_insert("energy", frame=max(1, f))
    for fc in ld.animation_data.action.fcurves:
        for kp in fc.keyframe_points: kp.interpolation = "CONSTANT"
    return o
def hide_for_shot(root):                                       # hidden only during the current shot
    for o in [root] + list(root.children_recursive):
        for f, v in ((1, False), (ST.f0 - 1, False), (ST.f0, True), (ST.f1, True), (ST.f1 + 1, False)): o.hide_render = v; o.keyframe_insert("hide_render", frame=max(1, f))
def exposure_for_shot(ev):                                      # a darker (or brighter) exposure only during the current shot
    vs = S.view_settings
    for f, v in ((1, 0.0), (ST.f0 - 1, 0.0), (ST.f0, ev), (ST.f1, ev), (ST.f1 + 1, 0.0)): vs.exposure = v; vs.keyframe_insert("exposure", frame=max(1, f))
def _face_at(a, t): return [y for t0, y in sorted(a.faces) if t0 <= t][-1] if any(t0 <= t for t0, _ in a.faces) else a.faces[0][1]
def listen(A, secs, lines, who=None, seed=0, skip=()):
    """Local listener layer (ep2 only): readable weight shifts, nods and turns toward whoever is talking, each actor on its own clock.
    lines: the shot's (t, CHAR, text); who: CHAR -> actor overrides. Actors that are walking at a moment are left alone then."""
    m = dict(VMAP); m.update(who or {}); r0 = random.Random(seed)
    def moving(a, t): return any(g[0] - 0.3 <= t <= g[1] + 0.5 for g in a.gaits)
    def busy(a, t): return any(l[0] - 0.3 <= t <= l[1] + 0.3 for l in a.looks)
    for n, a in A.items():
        if n in skip or not (n in GIM or n in HUM): continue
        r = random.Random(hash((seed, n)) & 0xffff); t = r.uniform(0.2, 1.6); sd = r.choice((-1, 1))
        while t < secs - 0.6:                                    # weight shifts: a slow roll from foot to foot, sometimes with a forward settle
            if not moving(a, t): a.tilt(t, r.uniform(-0.04, 0.1), sd * r.uniform(0.1, 0.2)); sd = -sd
            t += r.uniform(1.6, 3.4)
        a.tilt(secs - 0.4, 0.0, 0.0) if not moving(a, secs - 0.4) else None
        for t_, ch, tx in lines:                                 # turn the eyes and body to the speaker a beat after the line starts; small nod mid-line
            sp = m.get(ch)
            if not sp or sp == n or sp not in A: continue
            tl = t_ + r.uniform(0.15, 0.55); te = min(secs - 0.1, t_ + dur(tx) + r.uniform(0.0, 0.6))
            if moving(a, tl) or busy(a, tl) or r.random() < 0.25: continue
            p, q = a.pos(tl), A[sp].pos(tl); rel = math.atan2(q.y - p.y, q.x - p.x) - _face_at(a, tl); rel = (rel + math.pi) % (2 * math.pi) - math.pi
            if abs(rel) < 0.12: rel = 0.0
            a.look(tl, te, max(-1.2, min(1.2, rel)), r.uniform(-0.02, 0.06))
            if r.random() < 0.5: tn = (tl + te) / 2; a.tilt(tn, 0.18, 0.0).tilt(tn + 0.35, -0.03, 0.0).tilt(tn + 0.75, 0.0, 0.0)
        t = r.uniform(1.0, 3.0)
        while t < secs - 0.6:                                    # eye darts (each look also brings a blink), only in the gaps between longer looks
            if not moving(a, t) and not busy(a, t): a.look(t, t + r.uniform(0.25, 0.5), r.choice((-1, 1)) * r.uniform(0.12, 0.3), r.uniform(-0.05, 0.08))
            t += r.uniform(2.5, 5.0)
def dof_from(seq, end):                                         # depth of field from a holds() list: focus on the target, shallow at 35 mm and longer
    ks = []
    for t0, h in seq:
        c, g, ln = (h[0][1], h[0][2], h[0][3]) if isinstance(h, list) else h
        ks.append((t0, (Vector(c) - Vector(g)).length, 2.8 if ln >= 35 else 0))
    dof(ks, end)
def dof(keys, end):                                             # (t, focus distance m, f-stop) per hold in shot seconds, held to the next hold; f-stop 0 = all sharp
    d = cam.data.dof; d.use_dof = True
    def k(f, fd, fs): d.focus_distance = fd; d.aperture_fstop = fs or 64.0; d.keyframe_insert("focus_distance", frame=f); d.keyframe_insert("aperture_fstop", frame=f)
    k(ST.f0 - 1, keys[0][1], 0)
    for i_, (t, fd, fs) in enumerate(keys):
        t1 = keys[i_ + 1][0] if i_ + 1 < len(keys) else end
        k(ST.fr(t) + (1 if i_ else 0), fd, fs); k(ST.fr(t1), fd, fs)
    k(ST.f1 + 1, keys[-1][1], 0)
SCR = gs.MAT["screen"]
def screens(e):
    for f in (ST.f0, ST.f1): ekey(SCR, f, e)
VO = []                                                         # (film seconds, CHAR, text)
VMAP = dict(JACK="JackGim", WILLIAM="WilliamGim", EMMA="EmmaGim", SPROCKET="Sprocket", CHEF="ChefByte", COINZ="Coinz", DOT="Dot", MAMA="Mama", POPS="Pops", MAYOR="MayorPip", NANA="NanaGloop")
def dur(text): return max(1.0, 0.36 * len(text.split()) + 0.3)
SHOTS = []
LISTEN = {"mayor", "gate", "diner"}                            # shots that get the local listener layer (temp-ep2)
SCHED = {}
_sp = os.path.join(HERE, "..", "ep2", "audio", "ep2_sched.json")
if os.path.isfile(_sp):
    for i_, t_, d_, ch_, sh_ in json.load(open(_sp)): SCHED.setdefault(sh_, []).append((t_, d_))
def shot(name, secs, setk, cam, acts, look, lines=(), who=None, after=None, who_after=None):
    """cam keys and act positions are set-local. lines: (t, CHAR, text). who: CHAR -> actor name overrides."""
    SHOTS.append((name, secs)); t_film = (ST.f - 1) / 24.0
    for t, ch, tx in lines: VO.append((t_film + t, ch, tx, name))
    if ONLY and name not in ONLY:
        ST.f += secs * 24; return
    ST.O = Vector(ORG[setk]); m = dict(VMAP); m.update(who or {})
    sc_ = SCHED.get(name); voice = []
    for i_, (t, ch, tx) in enumerate(sorted(lines, key=lambda l: l[0])):
        st_, d_ = sc_[i_] if sc_ and len(sc_) == len(lines) else (t, dur(tx)); mm_ = dict(m)
        if who_after and t >= who_after[0]: mm_.update(who_after[1])
        if ch in mm_: voice.append((mm_[ch], st_, d_))
    if name in LISTEN: listen(acts, secs, lines, who, seed=len(SHOTS))
    import gk_sep; gk_sep.separate(name, acts, GIM, HUM)
    ST.shot(name, secs, [(t, wv(setk, p), wv(setk, q), ln) for t, p, q, ln in cam], acts, look, voice)
    if after: after()
    print("shot", name, ST.f0, ST.f1, flush=True)
def cut(keys): return [k for k in keys if k]                  # None marks a hard cut (the keys either side are 0.03 s apart)
def holds(seq, end):
    """seq: (t0, (cam, target, lens)) or (t0, [keys...]) -> cut list; every hold lasts until the next one starts"""
    out = []
    for i, (t0, h) in enumerate(seq):
        t1 = seq[i + 1][0] if i + 1 < len(seq) else end
        if out: out.append(None)
        ta = t0 + (0.03 if i else 0)
        if isinstance(h, list): out += [(ta if j == 0 else k[0], k[1], k[2], k[3]) for j, k in enumerate(h)]
        else: out += [(ta, h[0], h[1], h[2]), (t1, h[0], h[1], h[2])]
    return cut(out)

# credits: text that rides in front of the lens
def credit(lines, t0, t1, size=0.06, y=-0.19):
    for i, (s_, k) in enumerate(lines):
        o = gs.text(s_, (0, y - i * size * 1.6, -1.2), size * k, cam, gc.mat((1, 1, 1), 0.5, emit=3.0), rot=(0, 0, 0), extrude=0.0)
        o.visible_shadow = False; sc = (1, 1, 1)
        sh = gs.text(s_, (0.0035 * k, -0.0035 * k, -0.003), size * k, o, gc.mat((0, 0, 0), 1.0), rot=(0, 0, 0), extrude=0.0); sh.location = (0.07 * size * k, -0.07 * size * k, -0.002); sh.data.size = size * k; sh.visible_shadow = False
        for f, v in ((1, (0, 0, 0)), (ST.fr(t0) - 1, (0, 0, 0)), (ST.fr(t0), sc), (ST.fr(t1), sc), (ST.fr(t1) + 1, (0, 0, 0))): keyv(o, "scale", f, v)
def flag_text(parent, s_, loc, size, col, rot, t0, t1, e=2.5):
    o = gs.text(s_, loc, size, parent, gs.glow(col, e), rot=rot)
    for f, v in ((1, (0, 0, 0)), (ST.fr(t0) - 1, (0, 0, 0)), (ST.fr(t0), (1, 1, 1)), (ST.fr(t1), (1, 1, 1)), (ST.fr(t1) + 1, (0, 0, 0))): keyv(o, "scale", f, v)
    return o
SIT = "sit"
def seat(i, pose=SIT): x, y = gs.SEATS[i]; return Act(x, y - 0.02, N, pose)
SEATING = dict(Jack=5, William=6, Emma=9, Tyler=3, Student1=0, Student2=1, Student3=2, Student4=4, Student5=7, Student6=8, Student7=10, Student8=11)
def klass(pose=SIT, typing=False):
    a = {n: seat(i, "type" if typing else pose) for n, i in SEATING.items()}
    a["MsOrtiz"] = Act(5.3, 6.9, So, "stand"); return a

# =================================================================== CHAPTER 3: BACKSTAGE
KG = ["JackGim", "WilliamGim", "EmmaGim"]; ALLG = EXN + [n for n in NMN if n not in ("Sprocket",)]
def trio(x, y, yaw, pose="stand", dx=0.8, z=0.0):
    return {"JackGim": Act(x, y, yaw, pose, z=z), "WilliamGim": Act(x + dx, y, yaw, pose, z=z), "EmmaGim": Act(x - dx, y, yaw, pose, z=z)}
def group_go(A, names, t0, t1, x, y, gait="walk", spread=0.8, along="x"):
    for i, n in enumerate(names):
        o = (i - (len(names) - 1) / 2) * spread; d = 0.15 * i
        A[n].go(t0 + d, t1 + d, x + (0 if along == "x" else o) - (0.5 * i if along == "x" else 0), y + (o if along == "x" else -0.4 * (i % 2)), gait)
def bk_lights(e0, e1=None):
    for o in BK["lights"]:
        o.data.energy = e0 * (9000 if o in BK["lights"][:4] else 6000); o.data.keyframe_insert("energy", frame=ST.f0); o.data.energy = (e0 if e1 is None else e1) * (9000 if o in BK["lights"][:4] else 6000); o.data.keyframe_insert("energy", frame=ST.f1)
LOWC = [gc.prim("cube", (0.3, 0.26, 0.19), (-1.5 + i * 0.62, 7.0, 0.19), gs.MAT["wood"], SETS["BACK"][0], bevel=0.02, rot=(0, 0, 0.07 * math.sin(i * 2))) for i in range(6)]
# 1. the hand-off frame from episode 1: three gim-kids peeking over the crates while the last of the crowd goes home
A = {"JackGim": Act(-0.3, 6.4, N, "peek"), "WilliamGim": Act(0.5, 6.4, N, "peek"), "EmmaGim": Act(-1.1, 6.4, N, "peek")}
import gk_life as life
for i, n in enumerate(ALLG[:22]):                               # the crowd going home: own pace, own lane wobble, some stop, look back, hurry, drift
    p = life.persona(n); r = p.rng("peek"); y = 10.5 + (i % 5) * 0.8 + r.uniform(-0.22, 0.22); x = -6 + i * 1.4 + r.uniform(-0.4, 0.4); v = 1.53 * p.speed * r.uniform(0.95, 1.05)
    a = A[n] = Act(x, y, E); k = r.random()
    if k < 0.22:                                                # stops, looks back for a friend, then hurries to catch up
        ts = r.uniform(2.5, 9.0); d = r.uniform(1.0, 2.0); x1 = x + v * ts; tc = ts + d + r.uniform(1.5, 2.5); x2 = x1 + v * 1.6 * (tc - ts - d)
        a.go(0, ts, x1, y, "walk").look(ts + 0.2, ts + d, r.choice((-1, 1)) * r.uniform(0.6, 1.0)).go(ts + d, tc, x2, y + r.uniform(-0.2, 0.2), "run").go(tc, 30, x2 + v * (30 - tc), y, "walk")
    elif k < 0.42:                                              # drifts across a lane while glancing at a neighbour
        ts = r.uniform(2, 8); sd = r.choice((-1, 1)); a.go(0, ts, x + v * ts, y, "walk").go(ts, ts + 3, x + v * (ts + 3), y + 0.35 * sd, "walk").go(ts + 3, 30, x + v * 30, y + 0.35 * sd, "walk").look(ts, ts + 2.2, 0.7 * sd)
    elif k < 0.52:                                              # a tired one: slower, hitches itself up with a little hop
        a.go(0, 30, x + v * 0.8 * 30, y, "walk").hop(r.uniform(3, 11), 0.08, 0.25)
    else:
        a.go(0, 30, x + v * 30, y, "walk")
        if r.random() < 0.6: t0 = r.uniform(1, 10); a.look(t0, t0 + r.uniform(1.0, 2.2), r.choice((-1, 1)) * r.uniform(0.3, 0.7), r.uniform(-0.1, 0.2))
shot("peek", 14, "BACK", cut([(0, (-0.3, 8.7, 0.42), (-0.3, 6.4, 0.4), 45), (8, (-0.3, 8.9, 0.45), (-0.3, 6.4, 0.42), 45), None, (8.03, (-2.5, 3.5, 1.6), (2, 11, 0.6), 28), (14, (-2.2, 3.3, 1.7), (3, 11, 0.6), 28)]), A, "backstage",
     [(1, "JACK", "Okay. Nobody panic."), (4, "WILLIAM", "I am panicking in an organised way."), (8, "EMMA", "They are leaving. All of them."), (11, "JACK", "Then we follow them. Quietly.")], after=lambda: bk_lights(1.0, 0.6))
# 2. caught by Sprocket, who is late
A = trio(0.0, 7.6, N * 0.9, "stand"); A["JackGim"] = Act(-0.3, 6.4, N, "peek").go(0.5, 2.5, 0.0, 8.2, "walk").face(6.6, W_).pose(6.6, "scared").pose(9, "stand").hop(11.0, 0.15)
A["WilliamGim"] = Act(0.5, 6.4, N, "peek").go(1.0, 3.0, 0.9, 7.9, "walk").face(6.7, W_).pose(6.7, "scared").pose(9, "stand")
A["EmmaGim"] = Act(-1.1, 6.4, N, "peek").go(0.8, 2.8, -0.8, 7.9, "walk").face(6.5, W_).pose(6.5, "scared").pose(9, "stand")
A["Sprocket"] = Act(-16, 8.6, E).go(2.5, 6.4, -2.6, 8.4, "run").hop(6.5, 0.3).pose(6.6, "stand").look(13, 15, 0.5).go(19.5, 22, 6, 11, "run")
group_go(A, KG, 20.0, 22.0, 4, 10.5, "run")
shot("caught", 22, "BACK", cut([(0, (2.6, 10.6, 0.7), (-0.2, 7.8, 0.45), 32), (6.4, (2.9, 10.9, 0.7), (-0.8, 8.0, 0.45), 32), None, (6.43, (-0.9, 9.6, 0.5), (-2.6, 8.4, 0.42), 45), (12.5, (-0.8, 9.7, 0.5), (-2.6, 8.4, 0.42), 45), None,
                               (12.53, (-3.2, 10.2, 0.55), (0.1, 8.0, 0.42), 40), (22, (-3.6, 10.6, 0.6), (0.6, 8.2, 0.42), 40)]), A, "backstage",
     [(3, "SPROCKET", "Late, late, late, late!"), (7, "SPROCKET", "Hey! New hires? You missed clock out!"), (10, "JACK", "Uh. Yes. New. Very hired."), (13, "SPROCKET", "Where are your game faces?"), (15, "EMMA", "Our what?"),
      (17, "SPROCKET", "Eyebrows! Never mind. Run. The gate closes in two minutes.")], after=lambda: bk_lights(0.6, 0.25))
# 3. the clock-out gate
A = {"Sprocket": Act(1.5, -7, N).go(0, 3.2, 6.6, 8.3, "run").face(3.4, E * 0.3 + N * 0.6).hop(4.0, 0.2).face(5.6, -2.3).look(7.2, 8.6, 0.35).hop(9.3, 0.18).look(12.4, 13.6, -0.3).hop(14.2, 0.12)
     .go(15.4, 15.9, 6.4, 9.35, "walk").go(15.9, 17.7, 0.6, 9.35, "walk").face(17.8, So)}           # he punches out, turns round to the kids (they are south-west of him) and talks to them, not to the wall
GK_END = {"JackGim": (6.0, 5.2), "WilliamGim": (4.7, 6.5), "EmmaGim": (3.4, 7.85)}     # >= 1.16 m between body centres (2 x 0.565 + 3 cm), checked every frame
for i, (n, x0_) in enumerate((("JackGim", 6.2), ("WilliamGim", 4.85), ("EmmaGim", 3.5))): A[n] = Act(x0_, -8.5, N).go(0.6 + 0.15 * i, 4.6 + 0.15 * i, *GK_END[n], "run")   # parallel lanes 1.3 m apart, clear of the low crates
for i, n in enumerate(KG):                                       # each turns to face Sprocket as it arrives, on its own beat
    x_, y_ = GK_END[n]; A[n].face(4.9 + 0.25 * i, math.atan2(8.3 - y_, 6.6 - x_))
A["WilliamGim"].look(6.9, 8.2, -0.25, 0.1).hop(7.0, 0.1); A["EmmaGim"].hop(11.9, 0.22).look(12.0, 13.4, 0.2, 0.08); A["JackGim"].look(9.4, 11.0, 0.5).hop(14.6, 0.12)
for n, t0_, t1_, x_, y_ in (("EmmaGim", 15.75, 17.9, -1.5, 7.9), ("WilliamGim", 16.2, 18.7, 0.0, 6.5), ("JackGim", 16.6, 18.6, 2.9, 5.9)): A[n].go(t0_, t1_, x_, y_, "walk")   # each sets off on its own beat and pace
for n in KG: A[n].face(18, N)
A["JackGim"].look(19, 23, 1.4).pose(19.5, "peek"); A["EmmaGim"].look(19.5, 23, 1.2).pose(19.7, "peek"); A["WilliamGim"].look(20, 23, 1.6).pose(20, "peek")
for sc_, lo_ in (((12.3, 11.1, 0.12), (0, 3, 9.1)), ((12.3, 0.15, 4.6), (0, -8.15, 4.5))):        # a ceiling and a south wall: no black void
    gc.prim("cube", sc_, lo_, gc.mat((0.3, 0.31, 0.37), 0.85), SETS["GATE"][0])
for nm_, loc_, rot_, e_, sz_, col_ in (("GateWash", (2.5, 7.2, 5.5), (math.radians(35), 0, 0), 900, 9, (1.0, 0.85, 0.65)), ("GateRim", (5.5, 9.2, 2.2), (math.radians(-70), 0, 0), 450, 3, (1.0, 0.9, 0.75)), ("GateFill", (5.0, 1.5, 2.5), (math.radians(65), 0, 0), 150, 4, (0.7, 0.8, 1.0))):
    ld_ = bpy.data.lights.new(nm_, "AREA"); ld_.energy = e_; ld_.size = sz_; ld_.color = col_; lo_ = bpy.data.objects.new(nm_, ld_); S.collection.objects.link(lo_); lo_.location = wv("GATE", loc_); lo_.rotation_euler = rot_
def a():
    for i, d in enumerate(GT["door"]):
        x0 = d.location.x; keyv(d, "location", 1, tuple(d.location))
        for t, dx in ((18.0, 0), (20.5, (-1.45 if i == 0 else 1.45))): keyv(d, "location", ST.fr(t), (x0 + dx, d.location.y, d.location.z))
    glowk(GT["clock_light"], 0, 0.3); glowk(GT["clock_light"], 4.0, 0.3); glowk(GT["clock_light"], 4.2, 8); glowk(GT["clock_light"], 24, 8); glowk(GT["door_glow"], 0, 3); glowk(GT["door_glow"], 18, 3); glowk(GT["door_glow"], 21, 9)
    at(GT["clock_hand"], "rotation_euler", 0, (0, 0, 0)); at(GT["clock_hand"], "rotation_euler", 24, (0, 2.5, 0)); lights(GT["lights"][:4], 1500); lights(GT["lights"][4:], 400)
shot("gate", 24, "GATE", cut([(0, (-3, 2, 2.6), (2, -6, 0.4), 28), (4.5, (-0.8, 2.4, 1.5), (4.6, 6.2, 0.5), 28), None, (4.53, (5.55, 2.6, 1.55), (5.9, 7.6, 0.5), 32), (11.6, (5.7, 2.9, 1.5), (5.95, 7.65, 0.5), 32), None,
                             (11.63, (7.4, 7.2, 0.8), (4.64, 6.03, 0.5), 24), (15.4, (7.35, 7.15, 0.79), (4.64, 6.03, 0.5), 24), None, (15.43, (6.8, 3.2, 1.2), (2.4, 7.6, 0.5), 28), (17.8, (6.3, 3.1, 1.2), (1.6, 8.0, 0.55), 28), None,
                             (17.83, (2.5, 3.0, 0.9), (0, 10.2, 1.2), 28), (24, (2.0, 4.0, 0.8), (0, 10.2, 1.2), 28)]), A, "backstage",
     [(5, "SPROCKET", "Punched out. Phew."), (7, "WILLIAM", "Clocking out of what?"), (9, "SPROCKET", "Work! You think we answer trivia all day for fun?"), (12, "EMMA", "You get paid?"), (14, "SPROCKET", "In energy. Same as everybody. Come on."), (21, "JACK", "Whoa.")], after=lambda: (a(), shot_light("GateKidRim", "GATE", (7.0, 9.2, 2.1), (4.7, 6.6, 0.5), 320, 1.5, (1.0, 0.85, 0.7)), dof([(0, 6, 0), (4.53, 5.3, 5.6), (11.63, 2.8, 0), (15.43, 3.5, 0), (17.83, 5, 0)], 24)))

# =================================================================== CHAPTER 4: GIMTOPIA AFTER HOURS
def town_base(lamp_e=6.0, win=2.5, night=False):
    for g in TW["lamps"]: glowk(g, 0, lamp_e); ekey(own(g), ST.f1, lamp_e)
    lights(TW["lights"], 220 if night else 70)
    for f in range(ST.f0, ST.f1 + 1, 12): keyv(TW["bolt"], "rotation_euler", f, (0, 0, f * 0.03)); keyv(TW["bolt"], "location", f, (0, 0, 1.75 + 0.08 * math.sin(f * 0.05)))
def stroll(A, names, seed, t_end, lanes=(-1.6, -0.9, 0.9, 1.6)):
    r = random.Random(seed)
    for i, n in enumerate(names):
        d = 1 if r.random() < 0.6 else -1; y = lanes[i % len(lanes)] + r.uniform(-0.2, 0.2); x0 = r.uniform(-34, 30); sp = r.uniform(0.9, 1.4)
        A[n] = Act(x0, y, E if d > 0 else W_).go(0, t_end, x0 + d * sp * t_end, y, "walk")
        if i % 7 == 0: A[n].hop(r.uniform(2, t_end - 2), 0.25)
# 4. the reveal
A = {"Sprocket": Act(-35.5, -1.3, E).go(0, 5, -31, -1.3, "walk").face(5.2, 2.55).hop(6.0, 0.3)}
A.update(trio(-37.5, 0.0, E)); group_go(A, KG, 1.0, 6.5, -32.4, 0.0, "walk", 0.8)
for n in KG: A[n].pose(8, "peek").look(10, 18, 0.5).look(20, 30, -0.5)
stroll(A, ALLG[:34], 7, 36)
shot("town_reveal", 36, "TOWN", cut([(0, (-29.3, 2.3, 0.75), (-33.6, 0.0, 0.45), 32), (7.5, (-29.1, 2.2, 0.75), (-32.3, 0.1, 0.45), 32), None, (7.53, (-36, 0, 1.2), (-10, 0, 1.5), 24), (24, (-33, 0, 9.5), (4, 1, 1.0), 24), None,
                                    (24.03, (-29.6, 2.1, 0.7), (-32.8, 0.0, 0.45), 40), (30.5, (-29.5, 2.0, 0.7), (-32.8, 0.0, 0.45), 40), None, (30.53, (-32.3, 1.9, 0.7), (-31.0, -1.3, 0.5), 50), (36, (-32.2, 2.0, 0.7), (-31.0, -1.3, 0.5), 50)]), A, "dusk",
     [(6, "SPROCKET", "Welcome to Gimtopia. Home side."), (12, "JACK", "There is a whole town."), (16, "EMMA", "It is beautiful."), (25, "WILLIAM", "It has zoning. And street lamps. Who pays for the street lamps?"), (31, "SPROCKET", "You three are weird. I like it.")],
     after=lambda: town_base())
# 5. the walk down main street: an echelon (William, Sprocket, Jack, Emma from north to south) so a camera ahead and to the south sees four faces
A = {"Sprocket": Act(-30, 0.5, E).go(0, 44, -4, 0.5, "walk").look(8, 12, -0.8).look(22, 26, -0.8).hop(36, 0.25)}
A.update({"JackGim": Act(-30.8, -0.6, E).go(0, 44, -4.8, -0.6, "walk").look(4, 7, 1.0).look(30, 33, 0.9), "WilliamGim": Act(-30.3, 1.7, E).go(0, 44, -4.3, 1.7, "walk").look(14, 17, 1.2), "EmmaGim": Act(-31.6, -1.6, E).go(0, 44, -5.6, -1.6, "walk").look(18, 21, -1.2)})
stroll(A, ALLG[:30], 11, 44, lanes=(-2.9, 2.85, 2.95, -2.85))
def scam(t, dx, dy, dz, lens=30, tx=-0.4, ty=0.1): x = -30 + 26 / 44 * t; return (t, (x + dx, dy, dz), (x + tx, ty, 0.45), lens)
ST.cam_linear = True
shot("street_walk", 44, "TOWN", cut([scam(0, 4.6, -1.5, 0.7, 30, -0.8, 0.0), scam(14, 4.4, -1.6, 0.7, 30, -0.8, 0.0), None, scam(14.03, 3.7, -1.6, 0.7, 32, -0.9, -0.1), scam(29, 3.9, -1.5, 0.7, 32, -0.9, -0.1), None, scam(29.03, 6, -1.2, 1.5, 26, -0.6, 0.0), scam(44, 5, -0.6, 0.8, 26, -0.6, 0.0)]), A, "dusk",
     [(1, "SPROCKET", "Front side is the game. That is work."), (5, "SPROCKET", "Back side is the props. Also work."), (9, "SPROCKET", "This side is ours."), (13, "EMMA", "And the players never see it?"), (16, "SPROCKET", "Players log off, we clock out. Simple."),
      (21, "WILLIAM", "So every time a class ends a game."), (24, "SPROCKET", "Somebody here says, finally, and goes to get a shake."), (30, "JACK", "Do you get days off?"), (33, "SPROCKET", "Tuesdays. And whenever a teacher forgets the join code."), (39, "SPROCKET", "Tomorrow is a day off, even. Big one.")],
     after=lambda: town_base())
ST.cam_linear = False
# 6. the mayor announces the festival from the west rim of the fountain; the town stands in arcs facing him, our four in the middle of the front row
MPX = -1.25                                                     # on the stone rim (r 1.1-1.3), not standing in the water
def ring(r, deg): return (MPX - r * math.cos(math.radians(deg)), r * math.sin(math.radians(deg)))
A = {"MayorPip": Act(MPX, 0.0, W_, "stand", z=0.43).look(5.6, 8.2, 0.45).look(13.2, 16.5, -0.4).hop(1.0, 0.3).hop(9.5, 0.35).hop(10.3, 0.35).pose(9, "cheer").pose(13, "stand")}
for n, dg in (("EmmaGim", -33), ("JackGim", -11), ("Sprocket", 11), ("WilliamGim", 33)):
    x_, y_ = ring(3.4, dg); A[n] = Act(x_, y_, math.atan2(-y_, MPX - x_))
SLOTS = [ring(3.4, d) for d in (-56, 56)] + [ring(4.75, d) for d in (-48, -32, -16, 0, 16, 32, 48)] + [ring(6.1, d) for d in (-36, -24, -12, 0, 12, 24, 36)] + [ring(7.45, d) for d in (-19, -9.5, 0, 9.5, 19)] + [ring(8.8, d) for d in (-21, -14, -7, 0, 7, 14, 21)] + [ring(10.15, d) for d in (-12, -6, 0, 6, 12)]
SLOTS = [p for p in SLOTS if all(math.hypot(p[0] - lx, p[1] - ly) > 0.8 for lx, ly in ((-6, 2.9), (-2, -2.9), (-10, -2.9)))]
for i, n in enumerate([n for n in ALLG[:26] if n != "MayorPip"]):
    x_, y_ = SLOTS[i]; r = life.persona(n).rng("mayor"); A[n] = a_ = Act(x_, y_, math.atan2(-y_, MPX - x_))      # each townsgim reacts on its own clock: late, early, once, twice, or turns to a neighbour first
    lag = r.uniform(0.1, 1.7)
    if r.random() < 0.8: a_.hop(9.6 + lag, r.uniform(0.3, 0.6), r.uniform(0.4, 0.62))
    if r.random() < 0.6: a_.hop(10.5 + lag + r.uniform(0.15, 0.6), r.uniform(0.2, 0.42), r.uniform(0.35, 0.5))
    if r.random() < 0.45: tl = r.uniform(12.5, 16); a_.look(tl, tl + r.uniform(1.0, 2.0), r.choice((-1, 1)) * r.uniform(0.5, 0.9), r.uniform(-0.05, 0.1))
    if r.random() < 0.5: a_.hop(16.6 + r.uniform(0, 1.4), r.uniform(0.1, 0.25), r.uniform(0.3, 0.45))
    if r.random() < 0.35: t_ = r.uniform(1.5, 8); a_.look(t_, t_ + r.uniform(0.8, 1.6), r.choice((-1, 1)) * r.uniform(0.3, 0.6))
# cameras all on the south side of the mayor-crowd line (no axis jump); the mayor is shot 3/4 from the south-west so the plaza bolt sits clear to his right, never growing out of his hat
shot("mayor", 30, "TOWN", cut([(0, (-2.75, -2.75, 0.62), (-1.45, 0.15, 0.98), 30), (4.9, (-2.65, -2.6, 0.64), (-1.45, 0.15, 1.0), 30), None, (4.93, (-2.0, -2.6, 1.3), (-5.9, 0.4, 0.45), 26), (11.4, (-2.05, -2.5, 1.25), (-5.9, 0.4, 0.45), 26), None,
                              (11.43, (-2.55, -2.45, 0.76), (-1.5, 0.1, 0.95), 34), (19.2, (-2.45, -2.3, 0.76), (-1.5, 0.1, 0.95), 34), None, (19.23, (-2.15, -1.55, 0.85), (-4.35, -0.05, 0.47), 26), (26.0, (-2.1, -1.5, 0.85), (-4.35, -0.05, 0.47), 26), None,
                              (26.03, (-2.7, -1.3, 0.58), (-4.6, -0.6, 0.52), 40), (30, (-2.65, -1.28, 0.58), (-4.6, -0.6, 0.52), 40)]), A, "dusk",
     [(1, "MAYOR", "Citizens of Gimtopia! Your attention, please!"), (5, "MAYOR", "Tomorrow is a day off! The Bolt Festival begins at dawn!"), (12, "MAYOR", "There will be games! Which is odd, I know, but these ones are fun!"), (20, "SPROCKET", "Mayor Pip. He would rather throw a festival than fix a pothole."),
      (25, "JACK", "A festival. Okay. Being stuck here is not the worst.")], after=lambda: (town_base(7.0), hide_for_shot(TW["bolt"]), shot_light("MayorKey", "TOWN", (-3.6, -3.4, 2.6), (MPX, 0, 0.9), 110, 2.0, (1.0, 0.88, 0.75)), shot_light("MayorRim", "TOWN", (1.2, 1.0, 2.0), (MPX, 0, 0.95), 140, 1.2, (1.0, 0.72, 0.45)),
                         shot_light("CrowdRim", "TOWN", (-10.5, 1.5, 3.2), (-5.0, 0, 0.5), 900, 4.0, (1.0, 0.68, 0.42)), dof([(0, 2.8, 4.0), (4.93, 5.0, 0), (11.43, 2.4, 2.8), (19.23, 2.6, 4.0), (26.03, 2.1, 2.8)], 30)))
# 7. Coinz is closing up: he stands out in front of his shop, the kids in an arc on the street facing him
A = {"Coinz": Act(7.0, 3.3, So * 0.8).hop(1.0, 0.25).pose(8, "cheer").pose(10, "stand").look(14, 17, -0.6), "JackGim": Act(2, 0.5, E).go(0, 4.5, 7.0, 1.0, "run").face(4.6, N).hop(6.5, 0.25).pose(12.5, "scared").pose(16, "stand"),
     "WilliamGim": Act(1, 0.9, E).go(2.5, 8.0, 8.3, 1.4, "walk").face(8.1, N * 1.38), "EmmaGim": Act(0.8, -0.2, E).go(2.2, 7.6, 5.7, 1.4, "walk").face(7.7, N * 0.62), "Sprocket": Act(2.6, -0.7, E).go(6.6, 9.4, 9.9, 0.9, "run").face(9.5, W_ * 0.8)}
stroll(A, ALLG[10:24], 21, 26, lanes=(-1.8, -1.2, -0.6))
shot("coinz", 26, "TOWN", cut([(0, (8.9, 0.6, 0.9), (7.0, 3.3, 0.5), 40), (6.4, (8.8, 0.6, 0.9), (7.0, 3.3, 0.5), 40), None, (6.43, (7.7, 3.95, 1.45), (7.0, 1.5, 0.4), 22), (9.1, (7.7, 3.95, 1.45), (7.0, 1.5, 0.4), 22), None,
                              (9.13, (7.65, 1.6, 1.05), (7.0, 3.3, 0.52), 28), (13.0, (7.65, 1.6, 1.05), (7.0, 3.3, 0.52), 28), None, (13.03, (7.6, 3.95, 1.4), (7.0, 1.2, 0.4), 28), (16.8, (7.6, 3.95, 1.4), (7.0, 1.2, 0.4), 28), None,
                              (16.83, (7.75, 2.9, 0.6), (7.75, 1.2, 0.45), 26), (21.0, (7.75, 2.9, 0.6), (7.75, 1.2, 0.45), 26), None, (21.03, (6.3, 2.9, 0.6), (6.35, 1.2, 0.45), 26), (26, (6.3, 2.9, 0.6), (6.35, 1.2, 0.45), 26)]), A, "dusk",
     [(1, "COINZ", "Closing sale! Speed boots, half off! Shields, two for one!"), (6, "JACK", "Speed boots. I will take them."), (9, "COINZ", "Wonderful! That is forty energy."), (12, "JACK", "I have... zero."), (15, "COINZ", "Then you will take a nice free look."),
      (18, "WILLIAM", "You spent it all on double energy. In class. I told you."), (22, "EMMA", "Wait. What happens to a gim with zero energy?")], after=lambda: town_base(7.0))
# 8. running on empty: Sprocket explains at the shop, then the four walk west abreast and stop in a row when Jack wobbles
A = {"JackGim": Act(7.0, 1.0, N).face(0.6, 0.42).go(3.5, 7.4, 4.5, 0.75, "walk").face(7.5, W_).tilt(4.2, 0.0, 0.25).tilt(6, 0.0, -0.2).tilt(8, 0.25, 0.3).pose(8, "scared").tilt(14, 0, 0).go(19.6, 20, 4.1, 0.75, "run"),
     "EmmaGim": Act(5.7, 1.4, N).face(0.8, 0.2).go(3.4, 7.2, 4.5, -0.5, "walk").face(7.3, W_ * 1.05).hop(8.2, 0.2).go(19.6, 20, 4.1, -0.5, "run"),
     "WilliamGim": Act(8.3, 1.4, N).face(0.7, 0.52).go(3.6, 7.6, 5.0, -1.75, "walk").face(7.7, W_ * 0.85).go(19.7, 20, 4.6, -1.75, "run"),
     "Sprocket": Act(9.9, 0.9, W_ * 0.8).go(0.2, 1.4, 9.7, 2.2, "walk").face(1.5, W_ * 0.9).go(3.2, 7.4, 5.0, 2.0, "walk").face(7.5, W_ * 1.15).hop(9.5, 0.3).hop(17.2, 0.3).go(19.5, 20, 4.5, 2.0, "run")}
stroll(A, ALLG[10:22], 23, 20, lanes=(-2.9, 2.9, -2.8))
shot("empty", 20, "TOWN", holds([(0, ((7.3, 2.9, 0.75), (9.7, 2.2, 0.5), 28)), (3.4, [(3.4, (2.3, 0.95, 0.6), (6.6, 0.9, 0.47), 32), (7.4, (2.3, 0.95, 0.6), (4.5, 0.75, 0.47), 32), (8.4, (2.3, 0.95, 0.6), (4.5, 0.75, 0.47), 32)]), (8.4, ((1.1, 0.15, 0.8), (4.7, 0.12, 0.45), 24)),
                                 (13.2, ((2.9, -1.9, 0.65), (4.8, -1.2, 0.47), 30)), (16.9, ((2.7, 1.6, 0.65), (4.8, 1.4, 0.47), 28))], 20), A, "dusk",
     [(1, "SPROCKET", "Zero? You fade. Everybody knows that."), (5, "JACK", "Why is the street tilting?"), (8, "EMMA", "Jack!"), (10, "SPROCKET", "His energy is at three! When did you last eat?"), (13, "WILLIAM", "Lunch. In another dimension."), (16, "SPROCKET", "Chef Byte's. Now. Move!")],
     after=lambda: town_base(7.0))
# 9. Dot knows them: Dot and Mama on the west facing east, the four in a row across the street facing them
A = {"Dot": Act(-13.0, 3.4, So).go(0.5, 2.5, -11.5, 1.6, "run").hop(2.6, 0.3).hop(3.4, 0.3).face(2.6, -0.2).look(9, 12, 0.4), "Mama": Act(-13.4, 3.8, So).go(3, 6, -12.4, 2.3, "walk").face(6.1, -0.35).look(14, 18, 0.0, 0.1),
     "Sprocket": Act(-6, 1.6, W_).go(0, 3, -8.6, 1.6, "run").face(3.1, W_).face(22.6, W_ * 1.35).hop(22.9, 0.3), "JackGim": Act(-4, 0.4, W_).go(0, 4, -8.3, 0.4, "walk").face(4.1, W_).tilt(0, 0.15, 0.1),
     "EmmaGim": Act(-4.8, -0.85, W_).go(0, 4.2, -8.6, -0.85, "walk").face(4.4, W_), "WilliamGim": Act(-3.4, -2.0, W_).go(0, 4.4, -8.2, -2.0, "walk").face(4.5, W_)}
shot("dot", 28, "TOWN", cut([(0, (-13.6, -1.6, 1.2), (-10.3, 1.0, 0.45), 22), (3.0, (-13.5, -1.6, 1.2), (-10.3, 1.0, 0.45), 22), None, (3.03, (-9.4, 2.2, 0.5), (-11.9, 2.1, 0.42), 35), (9.0, (-9.4, 2.2, 0.5), (-11.9, 2.1, 0.42), 35), None,
                            (9.03, (-11.4, -1.6, 0.7), (-8.4, -0.75, 0.45), 22), (13.9, (-11.3, -1.6, 0.7), (-8.4, -0.75, 0.45), 22), None, (13.93, (-9.5, 2.0, 0.55), (-12.0, 2.1, 0.45), 35), (17.9, (-9.5, 2.0, 0.55), (-12.0, 2.1, 0.45), 35), None,
                            (17.93, (-11.6, -0.4, 0.65), (-8.5, 0.3, 0.45), 28), (23.7, (-11.5, -0.4, 0.65), (-8.5, 0.3, 0.45), 28), None, (23.73, (-9.3, 1.9, 0.55), (-12.0, 2.2, 0.45), 40), (28, (-9.3, 1.9, 0.55), (-12.0, 2.2, 0.45), 40)]), A, "dusk",
     [(3, "DOT", "Mama! It is them! The ones who were watching!"), (7, "MAMA", "Dot, do not point."), (9, "DOT", "They have no game faces. Or any faces. Just the eyes."), (14, "MAMA", "You three did not come from the staff room."), (18, "EMMA", "No. We are players. We are kids. We fell in."),
      (22, "SPROCKET", "Players?!"), (24, "MAMA", "Not out here. Inside. All of you.")], after=lambda: town_base(7.5))
# 10. Chef Byte's diner. Camera spots: M master from the north-east, CH chef over the counter, KW/KE over a booth back at the faces on the other bench, CT from the table at whoever stands at its end, PO Pops, SP Sprocket on his stool
bo = DN["booths"][1]
# The booth was built for smaller bodies: two gims (0.565 m radius) per 0.9 m bench overlapped by 0.7 m. For this shot the middle booth is
# widened (benches out 0.4 m, backrests out 0.62 m; the neighbouring booths' near halves are hidden), one kid sits on each bench, Emma pulls up
# at the aisle end of the table and Mama stands at the aisle. Every pair of bodies keeps >= 1.16 m between centres.
def _dn_parts():
    R_ = SETS["DINER"][0]; Oo = Vector(ORG["DINER"]); out = []
    for o in R_.children_recursive:
        if o.type != "MESH": continue
        w = [o.matrix_world @ Vector(c) for c in o.bound_box]; c = sum(w, Vector()) / 8 - Oo
        out.append((o, c, max(v.z for v in w) - Oo.z))
    return out
for o, c, top in _dn_parts():
    if abs(c.y - 1.05) > 0.1 or top > 0.8: continue
    for cx, dx in ((4.25, -0.4), (4.06, -0.62), (6.15, 0.4), (6.34, 0.62)):
        if abs(c.x - cx) < 0.04: o.location.x += dx
    for cx in (3.55, 3.74, 6.85, 6.66):
        if abs(c.x - cx) < 0.04: o.location.x += 300.0            # out of the room and out of gk_resolve's 140 m obstacle range (hiding breaks its ray casts)
SEAT_W, SEAT_E, EMMA_END, MAMA_AT = (3.85, 1.05), (6.55, 1.05), (5.2, 1.95), (6.65, 2.25)
_res0 = ST.resolve
def _res_keep_seat(name, acts, secs):                           # gk_resolve shoves Jack off the widened west bench onto the table edge; keep him seated
    _res0(name, acts, secs)
    if name == "diner" and getattr(acts["JackGim"], "_dense", None) is not None:
        a_ = acts["JackGim"]; D = a_._dense; A0 = Vector((3.85, 2.0, 0.0)); A1 = Vector((SEAT_W[0], SEAT_W[1], 0.22))
        for i_ in range(len(D)):
            t_ = i_ * a_._dt
            if t_ >= 5.1: D[i_] = A1.copy()
            elif t_ >= 4.4: D[i_] = A0.lerp(A1, (t_ - 4.4) / 0.7)
ST.resolve = _res_keep_seat
A = {"ChefByte": Act(5.6, 5.3, So, z=0.4).fly(8.7, 9.5, 6.9, 3.5, 0.0).go(9.9, 10.9, 5.75, 3.25, "walk").face(11.0, So).go(13.2, 14.2, 6.6, 3.5, "walk").fly(14.2, 15.2, 5.6, 5.3, 0.4).face(15.3, So).look(40, 44, 0.3).hop(58, 0.2),
     "JackGim": Act(1.2, -3.15, N).go(1.0, 4.4, 3.85, 2.0, "walk").fly(4.4, 5.1, SEAT_W[0], SEAT_W[1], 0.22).face(5.2, E).tilt(0, 0.15, 0.1).tilt(12, 0, 0).hop(11.5, 0.2).hop(12.3, 0.25),
     "EmmaGim": Act(1.2, -0.65, N).go(2.6, 6.4, *EMMA_END, "walk").face(6.5, So),
     "WilliamGim": Act(1.2, -1.9, N).go(1.4, 5.4, 6.55, 2.05, "walk").fly(5.4, 6.1, SEAT_E[0], SEAT_E[1], 0.22).face(6.2, W_),
     "Mama": Act(1.2, 0.6, N).go(0.3, 3.9, *MAMA_AT, "walk").face(4.0, -2.45),
     "Dot": Act(1.2, -4.4, N).go(2.2, 7, 4.2, 2.7, "run").face(7.2, N * 0.7).face(10.6, So * 0.6).hop(20, 0.3).hop(48, 0.3),
     "Sprocket": Act(1.2, -5.65, N).go(2.8, 8, 3.1, 3.0, "walk").fly(8, 8.7, 3.1, 3.8, 0.42).face(8.8, So * 0.8 + E * 0.2),
     "Pops": Act(1.2, -6.9, N).go(33.3, 36.6, 2.2, 2.4, "walk").face(38.2, E * 0.4).look(46, 50, 0.4)}
def a():
    lights(DN["lights"], 120)
    for i, (s_, (sx_, sy_)) in enumerate(zip(DN["shakes"], ((4.95, 1.05), (6.1, 1.05), (5.2, 1.27)))):     # Jack's, William's, Emma's: standing on the table top (z 0.45)
        def put(t, k): at(s_, "scale", t, (k, k, k) if k == 0 else (1, 1, k)); at(s_, "location", t, (sx_ - 5.2 + 5.2, sy_, 0.45 + 0.12 * k))
        keyv(s_, "scale", 1, (0, 0, 0)); put(11.0, 0); put(11.3, 1); put(13 + i * 2.5, 1); put(18 + i * 2.5, 0.15); put(80, 0.15)
    for t, o in ((0, 0), (0.3, 1.3), (3, 1.3), (4.5, 0), (32.5, 0), (33.2, 1.3), (36, 1.3), (37, 0)): at(DN["door"], "rotation_euler", t, (0, 0, o))
CH = ((5.2, 2.45, 1.45), (5.6, 5.3, 1.15), 28); CH2 = ((5.45, 2.7, 1.42), (5.6, 5.3, 1.15), 32)
KW = ((7.0, 0.55, 1.15), (3.85, 1.1, 0.72), 42); KE = ((3.4, 0.55, 1.15), (6.55, 1.1, 0.72), 42)   # singles from the window corners, the other kid out of frame   # clean singles from the aisle: the near pair stays out of frame, no head blobs
PO = ((3.9, 3.4, 1.05), (2.2, 2.4, 0.6), 32); SP = ((3.6, 2.2, 1.0), (3.1, 3.8, 0.95), 30)
DSEQ = [(0, [(0, (7.6, 3.4, 1.3), (2.0, 0.8, 0.5), 26), (6.0, (7.9, 3.25, 1.25), (4.0, 1.2, 0.5), 26)]), (6.0, CH), (8.6, ((5.0, 4.0, 0.75), (4.2, 2.7, 0.45), 26)), (10.3, ((3.6, 2.2, 1.1), (5.6, 3.05, 0.88), 32)),
                                  (13.0, KW), (16.5, KE), (20.0, CH2), (26.0, ((5.15, 0.2, 0.82), (5.2, 1.95, 0.62), 32)),
                                  (33.0, ((7.8, 3.3, 1.25), (3.0, 1.0, 0.5), 26)), (35.0, [(35.0, (3.7, 3.3, 0.8), (1.5, 0.9, 0.5), 30), (36.8, (3.7, 3.3, 0.8), (2.2, 2.4, 0.5), 30), (43.7, (3.7, 3.3, 0.8), (2.2, 2.4, 0.5), 32)]), (43.7, KE), (46.3, PO), (49.8, KE),
                                  (51.0, ((3.9, 3.5, 0.9), (2.3, 2.4, 0.5), 30)), (55.6, ((7.0, 1.6, 1.5), (4.2, 2.7, 0.4), 40)), (57.0, KE), (59.2, SP), (66.1, KE), (69.3, KW), (71.8, CH), (76.2, KE), (77.6, CH2)]
def drift(seq, end, k=0.05):
    out = []
    for i_, (t0, h) in enumerate(seq):
        if isinstance(h, list): out.append((t0, h)); continue
        t1 = seq[i_ + 1][0] if i_ + 1 < len(seq) else end; c, g, ln = Vector(h[0]), Vector(h[1]), h[2]; c1 = c.lerp(g, k)
        out.append((t0, [(t0, tuple(c), tuple(g), ln), (t1, tuple(c1), tuple(g), ln)]))
    return out
DSEQ = drift(DSEQ, 80)
shot("diner", 80, "DINER", holds(DSEQ, 80), A, "indoor",
     [(2, "MAMA", "Chef! Three energy shakes. Fast."), (6, "CHEF", "Kitchen is closed. I am off the clock."), (8, "DOT", "They are players, Chef!"), (10, "CHEF", "...Three shakes. On the house."), (14, "JACK", "This is the best thing I have ever tasted."),
      (17, "WILLIAM", "My energy counter went up. I have a counter."), (20, "CHEF", "Energy is money. Energy is dinner. Energy is you. Do not run out."), (25, "EMMA", "There is a machine in a lab at our school. It pulled us in."), (29, "JACK", "I may have pressed a button."),
      (31, "EMMA", "He pressed the button."), (38, "POPS", "Sprocket said players. I said, Sprocket says a lot of things."), (42, "MAMA", "Pops. Look at them."), (44, "POPS", "Huh. No game faces."), (47, "WILLIAM", "Is there a way back out?"),
      (50, "POPS", "A door from the outside. That is only one of Nana Gloop's old stories."), (55, "DOT", "The one with the fog!"), (57, "MAMA", "Not at dinner, Dot."), (60, "SPROCKET", "So where do they sleep? The prop room is locked."),
      (64, "MAMA", "They are children. They sleep at our house."), (68, "JACK", "Thank you. Really."), (71, "CHEF", "And tomorrow they eat breakfast here. Paying customers."), (75, "WILLIAM", "We have zero energy."), (77, "CHEF", "Then tomorrow you work.")], after=lambda: (a(), exposure_for_shot(-0.7), shot_light("DinerKey", "DINER", (6.2, 0.35, 2.3), (5.2, 1.6, 0.6), 160, 1.6, (1.0, 0.9, 0.78)), shot_light("DinerRim", "DINER", (5.2, 4.3, 1.9), (5.2, 1.0, 0.6), 120, 1.2, (0.85, 0.9, 1.0)), dof_from(DSEQ, 80)))
# 11. Nana Gloop's bench, on the way home: Dot at her feet, three neighbours and the kids in one wide arc on the street, Mama and Pops strolling on ahead
def narc(deg): return (10.5 + 3.0 * math.cos(math.radians(deg)), 2.75 + 3.0 * math.sin(math.radians(deg)))
A = {"NanaGloop": Act(10.5, 2.75, So * 0.55, z=0.31), "Mama": Act(7, -1.3, E).go(0, 20, 21, -1.3, "walk"), "Pops": Act(6.2, -2.0, E).go(0, 20, 20.2, -2.0, "walk"),
     "Dot": Act(4.9, -0.3, E).go(0, 7, 10.6, 1.1, "run").face(7.2, N).hop(8, 0.25).hop(13.1, 0.25).go(17, 20, 11.8, 1.0, "walk"),
     "JackGim": Act(2.2, 0.4, E).go(0, 8.5, *narc(-106), "walk").face(8.7, N * 0.82).go(16, 20, 13.2, 0.5, "walk"), "EmmaGim": Act(1.6, -0.4, E).go(0, 9, *narc(-60), "walk").face(9.2, N * 1.3).go(16.4, 20, 12.8, -0.8, "walk"),
     "WilliamGim": Act(1.0, 0.5, E).go(0, 9.4, *narc(-83), "walk").face(9.6, N * 1.07).go(18.6, 20, 11.2, 0.2, "walk")}
for i, (n, dg) in enumerate((("Panda", -175), ("Kitten", -152), ("Bun", -129))): x_, y_ = narc(dg); A[n] = Act(x_, y_, math.atan2(2.75 - y_, 10.5 - x_)).hop(11 + i * 0.3, 0.2)
shot("nana", 20, "TOWN", cut([(0, (12.6, 2.0, 0.8), (10.6, 2.3, 0.55), 30), (8.5, (12.5, 2.0, 0.8), (10.6, 2.3, 0.55), 30), None, (8.53, (10.9, 3.3, 1.5), (10.75, 0.6, 0.3), 22), (15.0, (10.9, 3.3, 1.5), (10.75, 0.6, 0.3), 22), None,
                             (15.03, (16.5, 0.6, 0.8), (12.2, 0.9, 0.5), 28), (20, (16.6, 0.5, 0.8), (12.4, 0.7, 0.5), 28)]), A, "night",
     [(2, "NANA", "And the fog took the old server. Pixel, by pixel, by pixel."), (9, "NANA", "Until one small gim found the door."), (13, "DOT", "Tell the rest!"), (15, "NANA", "Tomorrow, little bolt. It is a day off."), (18, "JACK", "What fog?")], after=lambda: town_base(9.0, night=True))
# 12. walking home under the lamps
A = {"Mama": Act(12, 0.4, E).go(0, 34, 19.6, -1.2, "walk").go(34, 40, 19.5, -3.9, "walk"), "Pops": Act(11.2, -0.3, E).go(0, 33, 18.8, -1.6, "walk").go(33, 39, 19.3, -3.6, "walk"),
     "Dot": Act(13, -0.2, E).go(0, 10, 14.5, -0.6, "walk").face(10.2, W_).go(22, 34, 18.2, -1.0, "run").hop(14, 0.25).hop(20.5, 0.3),
     "JackGim": Act(10.2, 0.3, E).go(0, 10, 13.4, -0.4, "walk").go(22, 36, 18.0, -1.8, "walk"), "EmmaGim": Act(9.2, -0.5, E).go(0, 36, 16.8, -1.4, "walk"), "WilliamGim": Act(8.6, 0.5, E).go(0, 36, 16.2, -0.6, "walk").look(26, 30, 0.9)}
shot("walk_home", 40, "TOWN", cut([(0, (15.6, -1.6, 0.5), (13.6, -0.4, 0.42), 40), (21.5, (15.8, -1.8, 0.5), (13.8, -0.5, 0.42), 40), None, (21.53, (13.5, -3.2, 0.6), (11.5, -0.6, 0.42), 35), (33, (17.5, -3.4, 0.6), (15.5, -1.0, 0.42), 35), None,
                                  (33.03, (17, 1.2, 1.6), (19.5, -4.3, 0.8), 28), (40, (17.4, 0.8, 1.4), (19.5, -4.3, 0.8), 28)]), A, "night",
     [(2, "DOT", "Is it true players have fingers?"), (5, "JACK", "Ten of them."), (7, "DOT", "Gross."), (10, "DOT", "And you choose the answers? On purpose? Even the wrong ones?"), (15, "JACK", "Especially the wrong ones."), (18, "DOT", "You are my favourite player."),
      (23, "EMMA", "My parents are going to call the police."), (26, "WILLIAM", "Maybe not. The lab clock said eight forty one when we fell. The server clock says the same."), (33, "EMMA", "Time is stuck out there?"), (35, "WILLIAM", "Or very slow. I need a pencil. And arms.")],
     after=lambda: town_base(9.0, night=True))
# 13. home: a horseshoe round the table that is open to the south, so the cameras look in at faces. Jack and Emma end on the two beds under the window (for the next shot)
se = HM["seats"]; bd = HM["beds"]
A = {"Mama": Act(6.0, 1.0, So).go(4, 6, 4.6, 1.4, "walk").face(6.2, 2.37).go(44, 47, 2.6, 5.4, "walk").face(47.2, -0.5), "Pops": Act(*se[0][:2], W_, z=se[0][2]).look(20, 24, 0.5), "Dot": Act(*se[1][:2], So, z=se[1][2]).hop(9, 0.2).hop(30, 0.25).fly(45, 46.5, 1.2, 4.6, 0).face(46.6, E),
     "JackGim": Act(*se[2][:2], -0.3, z=se[2][2]).fly(44.6, 46.6, bd[0][0], bd[0][1], bd[0][2]).face(46.8, So), "WilliamGim": Act(0.85, 2.65, 0.45).fly(45.8, 47.8, bd[2][0], bd[2][1], bd[2][2]).face(48.0, So),
     "EmmaGim": Act(3.95, 2.65, 2.69).fly(45.2, 47.2, bd[1][0], bd[1][1], bd[1][2]).face(47.4, So)}
def a():
    for o, (t0, e0, e1) in zip(HM["lights"], ((70, 180, 180), (70, 320, 0))):
        for t, e in ((0, e0), (t0, e0), (t0 + 1.5, e1), (80, e1)): o.data.energy = e; o.data.keyframe_insert("energy", frame=ST.fr(t))
    lights([HM["moon"]], 900)
    for b in HM["bowls"]: at(b, "scale", 0, (1, 1, 1)); at(b, "scale", 20, (1, 1, 1)); at(b, "scale", 40, (1, 1, 0.2))
HE = ((1.3, 3.1, 1.3), (4.0, 2.9, 0.5), 24); HMA = ((2.2, 0.9, 1.0), (4.6, 1.4, 0.5), 40); HP = ((1.9, 3.45, 1.2), (3.31, 3.68, 0.6), 28)
shot("home", 80, "HOME", holds([(0, HP), (4.8, HE), (8.8, HMA), (12.5, ((2.4, 3.0, 1.1), (2.41, 4.35, 0.5), 35)), (16.5, HMA), (19.5, ((3.6, 3.1, 1.3), (1.2, 3.2, 0.5), 28)), (22.6, ((2.0, 3.4, 1.2), (3.31, 3.68, 0.6), 26)),
                                (31.5, ((2.95, 3.45, 1.2), (1.5, 3.71, 0.6), 24)), (36.0, ((2.5, 3.2, 1.0), (3.95, 2.65, 0.5), 26)), (37.5, ((2.9, 3.4, 1.2), (1.5, 3.71, 0.6), 26)), (40.5, HMA),
                                (44.5, ((7.3, 1.3, 1.5), (5.4, 4.5, 0.3), 24)), (49.8, ((2.9, 4.35, 0.7), (1.2, 4.6, 0.4), 40)), (53.0, ((4.5, 3.3, 0.7), (5.1, 4.85, 0.62), 30)), (57.0, ((6.6, 3.2, 0.7), (7.2, 4.85, 0.62), 28)),
                                (61.2, ((5.65, 3.1, 0.7), (6.2, 4.85, 0.62), 28)), (64.5, ((5.65, 2.7, 0.75), (5.65, 4.85, 0.6), 30)), (68.0, ((4.4, 4.3, 0.8), (2.6, 5.4, 0.5), 40)),
                                (73.0, [(73.0, (6.9, 1.6, 1.3), (6.2, 4.8, 0.4), 28), (80, (6.7, 2.0, 1.2), (6.2, 4.8, 0.4), 28)])], 80), A, "indoor",
     [(1, "POPS", "Bolt soup. Mama's recipe. Eat."), (5, "EMMA", "Thank you for taking us in, Mrs. Dotterson."), (9, "MAMA", "Mama is fine. Everyone calls me Mama."), (13, "DOT", "Mama was arena champion! Four seasons!"), (17, "MAMA", "A long time ago, Dot."),
      (20, "WILLIAM", "What is a day off like here?"), (23, "POPS", "No players. No questions. The whole server is ours."), (27, "POPS", "Some of us fish. Some of us nap. The mayor makes a speech."), (32, "JACK", "Honestly? Being trapped here is not the worst."),
      (36, "EMMA", "Jack."), (38, "JACK", "I said not the worst!"), (41, "MAMA", "Beds. All of you. The door story can wait for morning."), (50, "DOT", "Good night, players."), (54, "JACK", "Good night, Dot."), (58, "WILLIAM", "Two hundred and six. Carry the one."),
      (62, "EMMA", "He does math in his sleep."), (65, "JACK", "He does math in everyone's sleep."), (71, "MAMA", "Lights out.")], after=a)
# 14. the window: Jack and Emma kneel up on their beds at the two panes; the camera is mostly outside looking in, with the moon on their faces
A = {"WilliamGim": Act(bd[2][0], bd[2][1], So, z=bd[2][2]).tilt(0, 0, 0.5), "Dot": Act(1.2, 4.6, E).tilt(0, 0, 0.5),
     "JackGim": Act(bd[0][0], bd[0][1], So, z=bd[0][2]).face(2.4, N).fly(2.8, 4, 4.95, 5.2, 0.3).look(18, 21, -0.9).look(30, 33, -0.8),
     "EmmaGim": Act(bd[1][0], bd[1][1], So, z=bd[1][2]).face(8.3, N).fly(8.6, 10.2, 6.17, 5.2, 0.3).look(14, 17, 0.9).look(26, 29, 0.8)}
HM["moon"].rotation_euler = (math.radians(-56), 0, 0); HM["moon"].visible_camera = False       # aim the moon in through the window (it pointed away from the house)
def a():
    lights(HM["lights"][:1], 200); lights(HM["lights"][1:], 12); lights([HM["moon"]], 200)
    for f, v in ((1, False), (ST.f0 - 1, False), (ST.f0, True), (ST.f1, True), (ST.f1 + 1, False)): keyv(HM["window"], "hide_render", f, v)     # no pane for this shot: moonlight comes in, the camera sees in
shot("window", 40, "HOME", holds([(0, [(0, (3.4, 3.0, 0.9), (5.6, 5.3, 0.5), 30), (2.6, (3.5, 3.1, 0.87), (5.6, 5.4, 0.52), 30)]), (2.6, [(2.6, (5.6, 8.4, 1.0), (5.6, 5.2, 1.0), 42), (11.0, (5.6, 8.1, 1.0), (5.6, 5.2, 1.0), 42)]),
                                  (11.0, ((5.3, 7.8, 0.95), (6.1, 5.2, 0.9), 45)), (16.8, ((5.9, 7.8, 0.95), (5.0, 5.2, 0.9), 45)), (19.0, ((5.9, 7.5, 0.95), (6.17, 5.25, 0.9), 50)), (23.8, ((5.6, 7.9, 0.95), (5.6, 5.2, 0.92), 45)),
                                  (30.0, ((5.3, 7.5, 0.95), (4.95, 5.25, 0.9), 50)), (33.8, ((5.9, 7.7, 0.95), (6.17, 5.25, 0.9), 45)), (36.0, ((6.9, 3.2, 0.6), (7.3, 4.85, 0.55), 30))], 40), A, "night",
     [(5, "JACK", "Cannot sleep."), (11, "EMMA", "Me neither."), (14, "EMMA", "Good game today, by the way."), (17, "JACK", "You beat me."), (19, "EMMA", "I always beat you. You just never knew it was me."), (24, "JACK", "I am sorry I pressed the button."),
      (27, "EMMA", "Tyler scared you. It was not all you."), (30, "JACK", "We will find the door. The one in the story."), (34, "EMMA", "Yeah. We will."), (37, "WILLIAM", "Nine point eight.")], after=a)
# 15. the edge of the map; hand-off to episode 3
def a():
    town_base(9.0, night=True); g = TW["edge_lamp"]
    for t, e in ((0, 6), (8, 6), (8.3, 0.5), (9, 6), (12, 6), (12.2, 0.3), (12.6, 5), (16, 5), (16.3, 0.0), (36, 0.0)): glowk(g, t, e)
    for i, p in enumerate(TW["pix"]):
        keyv(p, "scale", 1, (0, 0, 0)); f = ST.fr(15 + 1.2 * i); keyv(p, "scale", f - 1, (0, 0, 0))
        while f <= ST.f1: keyv(p, "scale", f, (1, 1, 1) if (f // 4 + i) % 4 else (0, 0, 0)); f += 4
        keyv(p, "scale", ST.f1, (1, 1, 1))
shot("edge", 36, "TOWN", holds([(0, [(0, (15, 0.6, 2.0), (38.5, 0, 0.8), 28), (14, (29.0, 0.5, 1.6), (38.5, 0, 1.0), 28)]), (14.0, [(14.0, (42.6, 1.3, 1.5), (38.5, 0, 1.25), 28), (22.0, (42.9, 1.5, 1.6), (38.5, 0, 1.25), 28)]),
                                (22.0, [(22.0, (41.9, -1.5, 1.0), (38.5, 0, 1.3), 30), (29.0, (41.6, -1.4, 1.0), (38.5, 0, 1.35), 30)]), (29.0, [(29.0, (42.2, -1.0, 1.3), (38.5, 0, 1.3), 28), (36, (44.5, -1.6, 2.3), (38.5, 0, 1.2), 28)])], 36), {}, "night",
     [(22, "VIRUS", "No players."), (27, "VIRUS", "No days off."), (32, "VIRUS", "Only quiet.")], after=a)
assert sum(s[1] for s in SHOTS) == 540, sum(s[1] for s in SHOTS)
ST.finish()
json.dump(dict(shots=SHOTS, vo=VO), open(os.path.join(os.path.dirname(os.path.abspath(OUT)), "ep2_cues.json"), "w"), indent=1)
MIX = os.path.join(HERE, "..", "ep2", "audio", "ep2_mix.wav")
if os.path.isfile(MIX):
    se = S.sequence_editor_create(); st_ = (se.strips if hasattr(se, "strips") else se.sequences).new_sound("Soundtrack+Voices", os.path.abspath(MIX), 1, 1); st_.sound.pack()
S.render.image_settings.file_format = "FFMPEG"; S.render.ffmpeg.format = "MPEG4"; S.render.ffmpeg.codec = "H264"; S.render.ffmpeg.audio_codec = "AAC"; S.render.filepath = "//gimkit_movie_ep2_"
S.frame_set(1)
S.sync_mode = "AUDIO_SYNC"
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(OUT), compress=True); print("SAVED", OUT, "frames", S.frame_end, "objects", len(bpy.data.objects))
