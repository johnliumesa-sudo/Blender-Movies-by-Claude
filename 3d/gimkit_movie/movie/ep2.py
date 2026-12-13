"""Gimkit: The Movie - Episode 2 (ch.3 "Backstage", ch.4 "Gimtopia After Hours"). One .blend, one 9-minute timeline.
usage: python ep2.py out.blend [--only shot1,shot2]   (bpy 4.5)"""
import bpy, sys, os, math, random, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, "/home/user")
from mathutils import Vector
OUT = sys.argv[1]; ONLY = set(sys.argv[3].split(",")) if len(sys.argv) > 3 and sys.argv[2] == "--only" else None
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene; S.render.fps = 24; S.render.resolution_x = 1920; S.render.resolution_y = 1080
S.render.engine = "CYCLES"; S.cycles.samples = 48; S.cycles.use_denoising = True; S.view_settings.view_transform = "Standard"
S.world = bpy.data.worlds.new("World"); S.world.use_nodes = True
sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN")); S.collection.objects.link(sun); sun.data.angle = 0.05
cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera")); S.collection.objects.link(cam); S.camera = cam; cam.data.clip_end = 600; cam.rotation_mode = "XYZ"
import gk_assets as gk, gk_cast as gc, gk_sets as gs, gk_anim as ga
from gk_anim import Act
gs.init_mats(); pi = math.pi; N, E, W_, So = pi / 2, 0.0, pi, -pi / 2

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
SCR = gs.MAT["screen"]
def screens(e):
    for f in (ST.f0, ST.f1): ekey(SCR, f, e)
VO = []                                                         # (film seconds, CHAR, text)
VMAP = dict(JACK="JackGim", WILLIAM="WilliamGim", EMMA="EmmaGim", SPROCKET="Sprocket", CHEF="ChefByte", COINZ="Coinz", DOT="Dot", MAMA="Mama", POPS="Pops", MAYOR="MayorPip", NANA="NanaGloop")
def dur(text): return max(1.0, 0.36 * len(text.split()) + 0.3)
SHOTS = []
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
    import gk_sep; gk_sep.separate(name, acts, GIM, HUM)
    ST.shot(name, secs, [(t, wv(setk, p), wv(setk, q), ln) for t, p, q, ln in cam], acts, look, voice)
    if after: after()
    print("shot", name, ST.f0, ST.f1, flush=True)
def cut(keys): return [k for k in keys if k]                  # None marks a hard cut (the keys either side are 0.03 s apart)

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
for i, n in enumerate(ALLG[:22]):
    y = 10.5 + (i % 5) * 0.8; A[n] = Act(-6 + i * 1.4, y, E).go(0, 30, 40 + i * 1.4, y, "walk")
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
A = {"Sprocket": Act(1.5, -7, N).go(0, 3.2, 6.6, 8.3, "run").face(3.4, E * 0.3 + N * 0.6).hop(4.0, 0.2).face(6, So * 0.4).go(15.5, 17.5, 0.6, 8.6, "walk").face(17.6, So)}
A.update(trio(0, -8.5, N)); group_go(A, KG, 0.6, 4.6, 5.0, 6.6, "run", 0.9)
for n in KG: A[n].face(5.0, N * 0.7)
group_go(A, KG, 15.8, 17.8, 0.6, 7.4, "walk", 0.9)
for n in KG: A[n].face(18, N)
A["JackGim"].look(19, 23, 1.4).pose(19.5, "peek"); A["EmmaGim"].look(19.5, 23, 1.2).pose(19.7, "peek"); A["WilliamGim"].look(20, 23, 1.6).pose(20, "peek")
def a():
    for i, d in enumerate(GT["door"]):
        x0 = d.location.x; keyv(d, "location", 1, tuple(d.location))
        for t, dx in ((18.0, 0), (20.5, (-1.45 if i == 0 else 1.45))): keyv(d, "location", ST.fr(t), (x0 + dx, d.location.y, d.location.z))
    glowk(GT["clock_light"], 0, 0.3); glowk(GT["clock_light"], 4.0, 0.3); glowk(GT["clock_light"], 4.2, 8); glowk(GT["clock_light"], 24, 8); glowk(GT["door_glow"], 0, 3); glowk(GT["door_glow"], 18, 3); glowk(GT["door_glow"], 21, 9)
    at(GT["clock_hand"], "rotation_euler", 0, (0, 0, 0)); at(GT["clock_hand"], "rotation_euler", 24, (0, 2.5, 0)); lights(GT["lights"][:4], 1500); lights(GT["lights"][4:], 400)
shot("gate", 24, "GATE", cut([(0, (-3, 2, 2.6), (2, -6, 0.4), 28), (4.5, (-1.5, 3, 1.4), (5.5, 7.5, 0.5), 28), None, (4.53, (2.4, 4.0, 0.8), (6.0, 7.8, 0.5), 32), (17.8, (2.2, 3.8, 0.8), (5.6, 7.6, 0.5), 32), None,
                             (17.83, (2.5, 3.0, 0.9), (0, 10.2, 1.2), 28), (24, (2.0, 4.0, 0.8), (0, 10.2, 1.2), 28)]), A, "backstage",
     [(5, "SPROCKET", "Punched out. Phew."), (7, "WILLIAM", "Clocking out of what?"), (9, "SPROCKET", "Work! You think we answer trivia all day for fun?"), (12, "EMMA", "You get paid?"), (14, "SPROCKET", "In energy. Same as everybody. Come on."), (21, "JACK", "Whoa.")], after=a)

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
A = {"Sprocket": Act(-35.5, 0.3, E).go(0, 5, -31, 0.3, "walk").face(5.2, W_ * 0.9).hop(6.0, 0.3)}
A.update(trio(-37.5, 0.0, E)); group_go(A, KG, 1.0, 6.5, -32.4, 0.0, "walk", 0.8)
for n in KG: A[n].pose(8, "peek").look(10, 18, 0.5).look(20, 30, -0.5)
stroll(A, ALLG[:34], 7, 36)
shot("town_reveal", 36, "TOWN", cut([(0, (-30.5, -1.2, 0.5), (-33.5, 0.1, 0.45), 35), (7.5, (-30.2, -1.4, 0.5), (-33.0, 0.1, 0.45), 35), None, (7.53, (-36, 0, 1.2), (-10, 0, 1.5), 24), (24, (-33, 0, 9.5), (4, 1, 1.0), 24), None,
                                    (24.03, (-30.4, -1.8, 0.5), (-32.6, 0.1, 0.42), 45), (36, (-30.2, -2.0, 0.5), (-32.6, 0.1, 0.42), 45)]), A, "dusk",
     [(6, "SPROCKET", "Welcome to Gimtopia. Home side."), (12, "JACK", "There is a whole town."), (16, "EMMA", "It is beautiful."), (25, "WILLIAM", "It has zoning. And street lamps. Who pays for the street lamps?"), (31, "SPROCKET", "You three are weird. I like it.")],
     after=lambda: town_base())
# 5. the walk down main street
A = {"Sprocket": Act(-30, 0.6, E).go(0, 44, -4, 0.6, "walk").look(8, 12, -0.8).look(22, 26, -0.8).hop(36, 0.25)}
A.update({"JackGim": Act(-30.8, -0.2, E).go(0, 44, -4.8, -0.2, "walk").look(4, 7, 1.0).look(30, 33, 0.9), "WilliamGim": Act(-31.6, 0.7, E).go(0, 44, -5.6, 0.7, "walk").look(14, 17, 1.2), "EmmaGim": Act(-31.4, -0.9, E).go(0, 44, -5.4, -0.9, "walk").look(18, 21, -1.2)})
stroll(A, ALLG[:30], 11, 44, lanes=(-1.9, 1.8, 2.0, -2.0))
def scam(t, dx, dy, dz, lens=30): x = -30 + 26 / 44 * t; return (t, (x + dx, dy, dz), (x - 0.4, 0.1, 0.45), lens)
ST.cam_linear = True
shot("street_walk", 44, "TOWN", cut([scam(0, 4.5, -1.6, 0.7), scam(14, 4.2, -1.8, 0.7), None, scam(14.03, 2.4, 1.9, 0.55, 40), scam(29, 2.6, 1.8, 0.55, 40), None, scam(29.03, 6, -1.2, 1.5, 26), scam(44, 5, -0.6, 0.8, 26)]), A, "dusk",
     [(1, "SPROCKET", "Front side is the game. That is work."), (5, "SPROCKET", "Back side is the props. Also work."), (9, "SPROCKET", "This side is ours."), (13, "EMMA", "And the players never see it?"), (16, "SPROCKET", "Players log off, we clock out. Simple."),
      (21, "WILLIAM", "So every time a class ends a game."), (24, "SPROCKET", "Somebody here says, finally, and goes to get a shake."), (30, "JACK", "Do you get days off?"), (33, "SPROCKET", "Tuesdays. And whenever a teacher forgets the join code."), (39, "SPROCKET", "Tomorrow is a day off, even. Big one.")],
     after=lambda: town_base())
ST.cam_linear = False
# 6. the mayor announces the festival
A = {"MayorPip": Act(0.0, -1.05, So, "stand", z=0.4).hop(1.0, 0.3).hop(9.5, 0.35).hop(10.3, 0.35).pose(9, "cheer").pose(13, "stand"), "Sprocket": Act(-4.2, -1.0, E * 0.4), "JackGim": Act(-4.9, -1.7, E * 0.4), "WilliamGim": Act(-5.6, -1.0, E * 0.3), "EmmaGim": Act(-5.3, -2.4, E * 0.5)}
for i, n in enumerate(ALLG[:26]):
    if n == "MayorPip": continue
    a_ = math.pi + (i - 12) * 0.14; r_ = 3.0 + (i % 3) * 0.8; A[n] = Act(r_ * math.cos(a_ + N) , -1.2 - abs(r_ * math.sin(a_ + N)) * 0.0 - (i % 3) * 0.8 - 0.4, N).hop(10 + 0.1 * (i % 6), 0.3).hop(11 + 0.1 * (i % 5), 0.3).hop(17 + 0.1 * (i % 4), 0.25)
shot("mayor", 30, "TOWN", cut([(0, (0.5, -4.4, 2.6), (0, 0.8, 0.5), 26), (10, (0.2, -4.2, 2.4), (0, 0.9, 0.5), 26), None, (10.03, (1.3, -2.9, 0.95), (0, -1.05, 0.85), 40), (19, (1.2, -2.8, 0.95), (0, -1.05, 0.85), 40), None,
                              (19.03, (-2.6, 0.2, 0.55), (-5.0, -1.5, 0.42), 40), (30, (-2.4, 0.4, 0.55), (-5.0, -1.5, 0.42), 40)]), A, "dusk",
     [(1, "MAYOR", "Citizens of Gimtopia! Your attention, please!"), (5, "MAYOR", "Tomorrow is a day off! The Bolt Festival begins at dawn!"), (12, "MAYOR", "There will be games! Which is odd, I know, but these ones are fun!"), (20, "SPROCKET", "Mayor Pip. He would rather throw a festival than fix a pothole."),
      (25, "JACK", "A festival. Okay. Being stuck here is not the worst.")], after=lambda: town_base(7.0))
# 7. Coinz is closing up
A = {"Coinz": Act(7.0, 3.6, So).hop(1.0, 0.25).pose(8, "cheer").pose(10, "stand").look(14, 17, -0.6), "JackGim": Act(2, 0.5, E).go(0, 4.5, 6.6, 2.3, "run").face(4.6, N).hop(6.5, 0.25).pose(12.5, "scared").pose(16, "stand"),
     "WilliamGim": Act(1, 0.9, E).go(1, 6.5, 7.7, 2.1, "walk").face(6.6, N * 1.2), "EmmaGim": Act(0.8, -0.2, E).go(1.2, 6.8, 5.6, 1.9, "walk").face(7, N * 0.8), "Sprocket": Act(0.2, 0.6, E).go(1.5, 7.5, 8.9, 1.6, "walk").face(7.6, W_ * 0.8)}
stroll(A, ALLG[10:24], 21, 26, lanes=(-1.8, -1.2, -0.6))
shot("coinz", 26, "TOWN", cut([(0, (9.6, 0.2, 0.9), (6.6, 3.2, 0.6), 30), (7, (9.4, 0.0, 0.8), (6.8, 3.2, 0.6), 30), None, (7.03, (7.2, 0.6, 1.5), (7.0, 3.5, 0.45), 35), (12.4, (7.3, 0.7, 1.5), (7.0, 3.5, 0.45), 35), None,
                              (12.43, (9.6, 3.6, 0.6), (6.8, 2.3, 0.42), 35), (26, (9.8, 3.7, 0.6), (6.8, 2.2, 0.42), 35)]), A, "dusk",
     [(1, "COINZ", "Closing sale! Speed boots, half off! Shields, two for one!"), (6, "JACK", "Speed boots. I will take them."), (9, "COINZ", "Wonderful! That is forty energy."), (12, "JACK", "I have... zero."), (15, "COINZ", "Then you will take a nice free look."),
      (18, "WILLIAM", "You spent it all on double energy. In class. I told you."), (22, "EMMA", "Wait. What happens to a gim with zero energy?")], after=lambda: town_base(7.0))
# 8. running on empty
A = {"JackGim": Act(6.6, 2.3, N).go(0.5, 4, 4.5, 0.4, "walk").tilt(4.2, 0.0, 0.25).tilt(6, 0.0, -0.2).tilt(8, 0.25, 0.3).pose(8, "scared").tilt(14, 0, 0).go(15, 20, -4, 1.0, "walk"), "EmmaGim": Act(5.6, 1.9, N).go(0.8, 4.2, 3.6, 0.0, "walk").face(4.4, E).hop(8.2, 0.2).go(15, 20, -4.8, 0.4, "walk"),
     "WilliamGim": Act(7.7, 2.1, N).go(1, 4.6, 5.4, -0.4, "walk").face(4.8, W_ * 0.8).go(15.2, 20, -3.2, 0.2, "walk"), "Sprocket": Act(8.9, 1.6, W_).go(1.2, 5, 5.8, 0.9, "walk").face(5.2, W_).hop(9.5, 0.3).go(14.5, 20, -6, 1.2, "run")}
stroll(A, ALLG[10:22], 23, 20, lanes=(-1.9, -1.4, 1.9))
shot("empty", 20, "TOWN", cut([(0, (2.2, -1.6, 0.6), (5.0, 0.6, 0.42), 35), (8, (2.4, -1.8, 0.6), (4.8, 0.4, 0.42), 35), None, (8.03, (3.4, 1.4, 0.45), (4.5, 0.4, 0.42), 50), (14, (3.4, 1.5, 0.45), (4.5, 0.4, 0.42), 50), None, (14.03, (0, -2.2, 1.0), (2, 0.6, 0.45), 30), (20, (-3, -2.4, 0.9), (-3, 0.8, 0.45), 30)]), A, "dusk",
     [(1, "SPROCKET", "Zero? You fade. Everybody knows that."), (5, "JACK", "Why is the street tilting?"), (8, "EMMA", "Jack!"), (10, "SPROCKET", "His energy is at three! When did you last eat?"), (13, "WILLIAM", "Lunch. In another dimension."), (16, "SPROCKET", "Chef Byte's. Now. Move!")],
     after=lambda: town_base(7.0))
# 9. Dot knows them
A = {"Dot": Act(-13.0, 3.4, So).go(0.5, 2.5, -11.5, 1.8, "run").hop(2.6, 0.3).hop(3.4, 0.3).face(2.6, W_ * 0.9 + So * 0.2).look(9, 12, 0.4), "Mama": Act(-13.4, 3.8, So).go(3, 6, -11.0, 2.4, "walk").face(6.1, W_ * 0.9).look(14, 18, 0.0, 0.1),
     "Sprocket": Act(-6, 1.2, W_).go(0, 3, -9.6, 1.4, "run").face(18.5, E * 0.3).hop(19, 0.3), "JackGim": Act(-4, 1.0, W_).go(0, 4, -8.2, 1.0, "walk").tilt(0, 0.15, 0.1), "EmmaGim": Act(-4.8, 0.4, W_).go(0, 4.2, -8.6, 0.2, "walk").face(4.4, W_),
     "WilliamGim": Act(-3.2, 0.2, W_).go(0, 4.4, -7.6, 0.3, "walk")}
shot("dot", 28, "TOWN", cut([(0, (-9.8, -1.6, 0.6), (-10.6, 1.8, 0.4), 32), (8, (-9.6, -1.8, 0.6), (-10.4, 1.8, 0.4), 32), None, (8.03, (-9.6, 1.0, 0.4), (-11.4, 1.9, 0.36), 50), (13.4, (-9.6, 1.1, 0.4), (-11.3, 2.0, 0.38), 50), None,
                            (13.43, (-12.2, 3.2, 0.6), (-8.6, 0.6, 0.42), 35), (28, (-12.4, 3.4, 0.6), (-8.4, 0.6, 0.42), 35)]), A, "dusk",
     [(3, "DOT", "Mama! It is them! The ones who were watching!"), (7, "MAMA", "Dot, do not point."), (9, "DOT", "They have no game faces. Or any faces. Just the eyes."), (14, "MAMA", "You three did not come from the staff room."), (18, "EMMA", "No. We are players. We are kids. We fell in."),
      (22, "SPROCKET", "Players?!"), (24, "MAMA", "Not out here. Inside. All of you.")], after=lambda: town_base(7.5))
# 10. Chef Byte's diner
bo = DN["booths"][1]
A = {"ChefByte": Act(5.6, 5.3, So).go(6, 9, 5.2, 2.0, "walk").face(9.2, So).go(13, 16, 5.6, 5.3, "walk").face(16.2, So).look(40, 44, 0.3).hop(58, 0.2),
     "JackGim": Act(1.2, 0.6, N).go(0, 3.5, 4.3, 1.9, "walk").fly(3.5, 4.2, bo[0][0], bo[0][1] + 0.15, 0.22).face(4.3, E).tilt(0, 0.15, 0.1).tilt(12, 0, 0).hop(11.5, 0.2).hop(12.3, 0.25),
     "EmmaGim": Act(1.2, 0.0, N).go(0.5, 4.2, 4.4, 2.2, "walk").fly(4.2, 4.9, bo[0][0], bo[0][1] - 0.25, 0.22).face(5, E),
     "WilliamGim": Act(1.2, -0.6, N).go(1, 5, 6.0, 2.1, "walk").fly(5, 5.7, bo[1][0], bo[1][1] + 0.15, 0.22).face(5.8, W_),
     "Mama": Act(1.2, -1.4, N).go(1.6, 6, 6.2, 2.4, "walk").fly(6, 6.7, bo[1][0], bo[1][1] - 0.25, 0.22).face(6.8, W_),
     "Dot": Act(1.2, -2.0, N).go(2.2, 7, 5.2, 2.3, "run").face(7.2, So).hop(20, 0.3).hop(48, 0.3).go(8.8, 9.6, 4.3, 2.6, "run").face(9.8, So * 0.6),
     "Sprocket": Act(1.2, -2.6, N).go(2.8, 8, 3.1, 3.0, "walk").fly(8, 8.7, 3.1, 3.8, 0.42).face(8.8, So * 0.8 + E * 0.2),
     "Pops": Act(1.2, -9, N).go(33, 38, 2.2, 2.4, "walk").face(38.2, E * 0.4).look(46, 50, 0.4)}
def a():
    lights(DN["lights"], 220)
    for i, s_ in enumerate(DN["shakes"]):
        r0 = tuple(s_.location); keyv(s_, "scale", 1, (0, 0, 0)); at(s_, "scale", 9.0, (0, 0, 0)); at(s_, "scale", 9.3, (1, 1, 1)); at(s_, "scale", 13 + i * 2.5, (1, 1, 1)); at(s_, "scale", 18 + i * 2.5, (1, 1, 0.15))
    for t, o in ((0, 0), (0.3, 1.3), (3, 1.3), (4.5, 0), (32.5, 0), (33.2, 1.3), (36, 1.3), (37, 0)): at(DN["door"], "rotation_euler", t, (0, 0, o))
shot("diner", 80, "DINER", cut([(0, (7.6, 3.4, 1.3), (2.0, 0.8, 0.5), 26), (9.5, (8.0, 3.2, 1.2), (4.8, 1.4, 0.5), 26), None, (9.53, (5.2, 2.6, 0.75), (5.2, 1.0, 0.5), 30), (22, (5.2, 2.9, 0.8), (5.2, 1.0, 0.5), 30), None,
                               (22.03, (6.3, 0.75, 0.62), (4.3, 1.1, 0.5), 45), (33, (6.3, 0.75, 0.62), (4.3, 1.1, 0.5), 45), None, (33.03, (6.8, 3.6, 1.0), (3.2, 1.6, 0.5), 28), (46, (7.0, 3.4, 1.0), (3.6, 1.4, 0.5), 28), None,
                               (46.03, (4.1, 0.75, 0.62), (6.1, 1.1, 0.5), 45), (58, (4.1, 0.75, 0.62), (6.1, 1.1, 0.5), 45), None, (58.03, (5.2, 3.4, 0.9), (5.2, 1.0, 0.5), 28), (80, (5.2, 4.0, 1.0), (5.2, 1.0, 0.5), 28)]), A, "indoor",
     [(2, "MAMA", "Chef! Three energy shakes. Fast."), (6, "CHEF", "Kitchen is closed. I am off the clock."), (8, "DOT", "They are players, Chef!"), (10, "CHEF", "...Three shakes. On the house."), (14, "JACK", "This is the best thing I have ever tasted."),
      (17, "WILLIAM", "My energy counter went up. I have a counter."), (20, "CHEF", "Energy is money. Energy is dinner. Energy is you. Do not run out."), (25, "EMMA", "There is a machine in a lab at our school. It pulled us in."), (29, "JACK", "I may have pressed a button."),
      (31, "EMMA", "He pressed the button."), (38, "POPS", "Sprocket said players. I said, Sprocket says a lot of things."), (42, "MAMA", "Pops. Look at them."), (44, "POPS", "Huh. No game faces."), (47, "WILLIAM", "Is there a way back out?"),
      (50, "POPS", "A door from the outside. That is only one of Nana Gloop's old stories."), (55, "DOT", "The one with the fog!"), (57, "MAMA", "Not at dinner, Dot."), (60, "SPROCKET", "So where do they sleep? The prop room is locked."),
      (64, "MAMA", "They are children. They sleep at our house."), (68, "JACK", "Thank you. Really."), (71, "CHEF", "And tomorrow they eat breakfast here. Paying customers."), (75, "WILLIAM", "We have zero energy."), (77, "CHEF", "Then tomorrow you work.")], after=a)
# 11. Nana Gloop's bench, on the way home
A = {"NanaGloop": Act(10.5, 2.75, So, z=0.31), "Mama": Act(4, 0.6, E).go(0, 20, 16, 0.6, "walk"), "Pops": Act(3.2, -0.2, E).go(0, 20, 15.2, -0.2, "walk"), "Dot": Act(4.6, -0.6, E).go(0, 7, 10.2, 1.4, "run").face(7.2, N).hop(8, 0.25).go(15.5, 20, 17, 0.2, "run"),
     "JackGim": Act(2.2, 0.4, E).go(0, 8.5, 9.4, 1.0, "walk").face(8.7, N * 0.8).go(16, 20, 13, 0.3, "walk"), "EmmaGim": Act(1.6, -0.4, E).go(0, 9, 11.4, 0.9, "walk").face(9.2, N * 1.2).go(16.4, 20, 13.6, -0.4, "walk"),
     "WilliamGim": Act(1.0, 0.5, E).go(0, 9.4, 10.6, 0.4, "walk").face(9.6, N).go(16.8, 20, 12.4, 0.6, "walk")}
for i, n in enumerate(("Kitten", "Bun", "Panda")): A[n] = Act(9.6 + i * 0.8, 1.9, N).hop(11 + i * 0.3, 0.2)
shot("nana", 20, "TOWN", cut([(0, (12.5, -1.6, 0.8), (9.5, 1.6, 0.45), 30), (8.5, (12.2, -1.4, 0.7), (10.3, 2.0, 0.5), 30), None, (8.53, (12.0, 1.5, 0.7), (10.5, 2.75, 0.7), 45), (15.5, (12.1, 1.6, 0.7), (10.5, 2.75, 0.7), 45), None,
                             (15.53, (14.5, 2.6, 0.7), (11.5, 0.6, 0.45), 32), (20, (14.8, 2.8, 0.7), (12.5, 0.4, 0.45), 32)]), A, "night",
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
# 13. home
se = HM["seats"]; bd = HM["beds"]
A = {"Mama": Act(6.0, 1.0, So).go(4, 7, 3.3, 2.7, "walk").face(7.2, N * 0.5).go(44, 47, 2.2, 5.0, "walk").face(47.2, E * 0.3), "Pops": Act(*se[0][:2], W_, z=se[0][2]).look(20, 24, 0.5), "Dot": Act(*se[1][:2], So * 0.8, z=se[1][2]).hop(9, 0.2).hop(30, 0.25).fly(45, 46.5, 1.2, 4.6, 0).face(46.6, E),
     "JackGim": Act(*se[2][:2], E * 0.2, z=se[2][2]).fly(46, 48, bd[0][0], bd[0][1], bd[0][2]).face(48.2, So), "WilliamGim": Act(*se[3][:2], E * 0.9, z=se[3][2]).fly(47, 49, bd[1][0], bd[1][1], bd[1][2]).face(49.2, So),
     "EmmaGim": Act(*se[4][:2], N * 0.9, z=se[4][2]).fly(48, 50, bd[2][0], bd[2][1], bd[2][2]).face(50.2, So)}
def a():
    for o, (t0, e0, e1) in zip(HM["lights"], ((70, 180, 180), (70, 320, 0))):
        for t, e in ((0, e0), (t0, e0), (t0 + 1.5, e1), (80, e1)): o.data.energy = e; o.data.keyframe_insert("energy", frame=ST.fr(t))
    lights([HM["moon"]], 900)
    for b in HM["bowls"]: at(b, "scale", 0, (1, 1, 1)); at(b, "scale", 20, (1, 1, 1)); at(b, "scale", 40, (1, 1, 0.2))
shot("home", 80, "HOME", cut([(0, (5.6, 1.6, 1.3), (2.4, 3.6, 0.45), 26), (12, (5.2, 1.4, 1.2), (2.4, 3.5, 0.45), 26), None, (12.03, (2.5, 0.9, 1.4), (2.4, 3.4, 0.4), 30), (30, (2.3, 0.8, 1.4), (2.4, 3.4, 0.4), 30), None,
                             (30.03, (4.2, 4.4, 0.7), (2.2, 3.2, 0.42), 35), (45, (4.3, 4.6, 0.7), (2.2, 3.2, 0.42), 35), None, (45.03, (3.0, 2.2, 1.2), (6.2, 5.0, 0.4), 26), (80, (3.6, 2.6, 1.0), (6.2, 5.0, 0.4), 26)]), A, "indoor",
     [(1, "POPS", "Bolt soup. Mama's recipe. Eat."), (5, "EMMA", "Thank you for taking us in, Mrs. Dotterson."), (9, "MAMA", "Mama is fine. Everyone calls me Mama."), (13, "DOT", "Mama was arena champion! Four seasons!"), (17, "MAMA", "A long time ago, Dot."),
      (20, "WILLIAM", "What is a day off like here?"), (23, "POPS", "No players. No questions. The whole server is ours."), (27, "POPS", "Some of us fish. Some of us nap. The mayor makes a speech."), (32, "JACK", "Honestly? Being trapped here is not the worst."),
      (36, "EMMA", "Jack."), (38, "JACK", "I said not the worst!"), (41, "MAMA", "Beds. All of you. The door story can wait for morning."), (50, "DOT", "Good night, players."), (54, "JACK", "Good night, Dot."), (58, "WILLIAM", "Two hundred and six. Carry the one."),
      (62, "EMMA", "He does math in his sleep."), (65, "JACK", "He does math in everyone's sleep."), (71, "MAMA", "Lights out.")], after=a)
# 14. the window
A = {"WilliamGim": Act(bd[1][0], bd[1][1], So, z=bd[1][2]).tilt(0, 0, 0.5), "Dot": Act(1.2, 4.6, E).tilt(0, 0, 0.5), "JackGim": Act(bd[0][0], bd[0][1], So, z=bd[0][2]).fly(2, 4, 4.7, 5.5, 0.0).face(4.2, N).look(18, 21, -0.9).look(30, 33, -0.8),
     "EmmaGim": Act(bd[2][0], bd[2][1], So, z=bd[2][2]).fly(8, 10.5, 5.5, 5.5, 0.0).face(10.7, N).look(14, 17, 0.9).look(26, 29, 0.8)}
def a(): lights(HM["lights"][:1], 180); lights(HM["lights"][1:], 0); lights([HM["moon"]], 1500)
shot("window", 40, "HOME", cut([(0, (3.4, 3.0, 0.9), (5.6, 5.6, 0.5), 30), (11, (3.6, 3.2, 0.8), (5.6, 5.8, 0.5), 30), None, (11.03, (2.6, 3.4, 0.9), (5.1, 5.5, 0.45), 28), (40, (2.9, 3.6, 0.85), (5.1, 5.5, 0.45), 28)]), A, "night",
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
shot("edge", 36, "TOWN", cut([(0, (20, -2.5, 2.2), (30, 0, 1.0), 28), (14, (31, -2.0, 1.2), (38.5, 0, 1.4), 28), None, (14.03, (35.5, -1.6, 0.9), (38.5, 0, 1.5), 40), (36, (36.4, -1.2, 0.9), (38.5, 0, 1.5), 40)]), {}, "night",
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
