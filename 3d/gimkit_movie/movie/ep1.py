"""Gimkit: The Movie - Episode 1 (ch.1 "School Day", ch.2 "The Lab"). One .blend, one 9-minute timeline.
usage: python ep1.py out.blend [--only shot1,shot2]   (bpy 4.5)"""
import bpy, sys, os, math, random, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, "/home/user")
from mathutils import Vector
OUT = sys.argv[1]; ONLY = set(sys.argv[3].split(",")) if len(sys.argv) > 3 and sys.argv[2] == "--only" else None
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene; S.render.fps = 24; S.render.resolution_x = 1920; S.render.resolution_y = 804      # 2.39:1 (Nightshade, 24 Dec); sensor fit horizontal below
S.render.engine = "CYCLES"; S.cycles.samples = 48; S.cycles.use_denoising = True; S.view_settings.view_transform = "Standard"
S.world = bpy.data.worlds.new("World"); S.world.use_nodes = True
sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN")); S.collection.objects.link(sun); sun.data.angle = 0.05
cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera")); S.collection.objects.link(cam); S.camera = cam; cam.data.clip_end = 600; cam.rotation_mode = "XYZ"; cam.data.sensor_fit = "HORIZONTAL"
import gk_assets as gk, gk_cast as gc, gk_sets as gs, gk_anim as ga
from gk_anim import Act
gs.init_mats(); pi = math.pi; N, E, W_, So = pi / 2, 0.0, pi, -pi / 2

# ------------------------------------------------------------------ world: every set lives in the same file, far apart
ORG = dict(EXT=(0, 0, 0), HALL=(0, 200, 0), CLASS=(0, 400, 0), LAB=(0, 600, 0), ARENA=(0, 800, 0), TUNNEL=(0, 1000, 0), BACK=(0, 1200, 0))
SETS = {}
for k, fn in (("EXT", gs.school_ext), ("HALL", gs.hallway), ("CLASS", gs.classroom), ("LAB", gs.lab), ("ARENA", gs.arena), ("TUNNEL", gs.tunnel), ("BACK", gs.backstage)):
    SETS[k] = fn(ORG[k]); print("set", k, flush=True)
X, HL, CL, LB, AR, TU, BK = (SETS[k][1] for k in ("EXT", "HALL", "CLASS", "LAB", "ARENA", "TUNNEL", "BACK"))
for i, s_ in enumerate(("THURSDAY  -  REVIEW GAME", "", "Join code:  4 8 2 9", "Winner picks the snack!", "")): CL["proj_text"][i].data.body = s_

KIDS = ["Jack", "William", "Emma"]; STUD = ["Student%d" % i for i in range(1, 9)]
HUM = gc.build_humans(KIDS + ["Tyler", "MsOrtiz"] + STUD); print("humans", flush=True)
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
VMAP = dict(JACK="Jack", WILLIAM="William", EMMA="Emma", TYLER="Tyler", ORTIZ="MsOrtiz")
def dur(text): return max(1.0, 0.36 * len(text.split()) + 0.3)
SHOTS = []
SCHED = {}
_sp = os.path.join(HERE, "..", "ep1", "audio", "ep1_sched.json")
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
def credit(lines, t0, t1, size=0.06, y=None):
    if y is None: y = 0.048 * (len(lines) - 1) - 0.05      # block centred a little low, inside the 2.39 frame at every credit lens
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
import gk_life as life
TEACH = (5.3, 6.9); BOARD = (5.2, 7.9)
def klass(pose=SIT, typing=False):
    a = {n: seat(i, "type" if typing else pose) for n, i in SEATING.items()}
    a["MsOrtiz"] = Act(5.3, 6.9, So, "stand"); return a

import gk_direct; gk_direct.KEEP |= {("class_start", 1), ("arrival", 1), ("hall_meet", 1), ("class_play", 0), ("class_play", 3), ("lab_door", 0), ("lab_door", 2)}
# =================================================================== CHAPTER 1: SCHOOL DAY
# 1. crane down on the school at dawn; the bus pulls up
def a():
    hold(X["bus"], "location", (-14, -16.2, 0)); at(X["bus"], "location", 0, (-58, -16.2, 0)); at(X["bus"], "location", 7, (-50, -16.2, 0)); at(X["bus"], "location", 16, (-14, -16.2, 0))
    credit([("NIGHTSHADE ENTERTAINMENT", 1.0), ("presents", 0.7)], 2.5, 7.5)
    credit([("GIMKIT: THE MOVIE", 2.0), ("", 1), ("a fan film  -  not affiliated with Gimkit", 0.55)], 10, 17)
shot("crane_school", 18, "EXT", [(0, (34, -62, 40), (0, 4, 5), 32), (10, (12, -34, 13), (0, 3, 5.5), 32), (18, (3, -18, 2.6), (0, 1, 5.2), 32)], {}, "dawn", after=a)
# 2-4. the empty school under the opening credits
def a():
    lights(HL["lights"], 110); credit([("story and screenplay", 0.8), ("NIGHTSHADE ENTERTAINMENT", 1.0)], 2, 7); credit([("characters, sets and animation", 0.8), ("built in Blender", 1.0)], 8, 13)
shot("credits_hall", 14, "HALL", [(0, (1.5, 1.9, 1.5), (12, 1.8, 1.3), 30), (14, (17, 1.7, 1.4), (24, 3.5, 1.6), 30)], {}, "dawn_in", after=a)
def a():
    lights(CL["lights"], 60); screens(0.03); glowk(CL["projector"], 0, 0.05); glowk(CL["projector"], 14, 0.05)
    credit([("music and sound", 0.8), ("synthesised for this film", 1.0)], 2, 7); credit([("voices", 0.8), ("computer generated", 1.0)], 8, 13)
shot("credits_class", 14, "CLASS", [(0, (0.9, 6.6, 1.6), (6, 4, 0.9), 28), (14, (5.2, 0.9, 1.3), (5, 8, 1.6), 28)], {}, "dawn_in", after=a)
def a():
    lights(LB["lights"], 30); credit([("directed by", 0.8), ("AARON LIU", 1.3)], 6, 13)
shot("credits_lab", 14, "LAB", [(0, (2.0, 0.6, 1.6), (4.5, 5, 1.4), 22), (14, (2.4, 1.0, 1.55), (4.7, 5.2, 1.45), 22)], {}, "dawn_in", after=a)

# 5. arrival: Jack plays on the walk in
A = {"Jack": Act(-15, -12.5, E, "hold").go(0, 5.0, -9.28, -12.2).pose(5.0, "startle").pose(6.0, "stand").face(6.2, So + 0.5).look(11, 15.5, -1.0),
     "William": Act(-19, -12.8, E).go(0.5, 2.0, -17, -12.8).pose(2.0, "point").go(5.2, 8.0, -10.4, -12.9, "run").pose(8.0, "stand").face(8.2, N * 0.6).pose(9, "shrug").pose(11, "stand"),
     "Emma": Act(-22, -13.0, E).go(9.5, 16, -8.2, -13.2).look(12.5, 14.5, 1.2).pose(13, "wave").pose(14.5, "stand"),
     "Student1": Act(-3, -12.6, E).go(0, 6, 0, -12.4).go(6, 13, 0, -1.5), "Student2": Act(6, -12.7, W_).go(1, 6, 0.8, -12.4).go(6, 14, 0.7, -1.2),
     "Student3": Act(0.4, -8, N).go(0, 7, -0.4, -1.6), "Student4": Act(12, -12.9, W_).go(2, 12, 1.5, -12.5).go(12, 16, 0.9, -8)}
shot("arrival", 16, "EXT", cut([(0, (-13.5, -14.6, 1.3), (-12.5, -12, 0.9), 30), (5, (-9.5, -14.8, 1.3), (-9.4, -11.6, 0.9), 30), None, (5.03, (-5.8, -12.4, 1.2), (-9.3, -12.6, 0.95), 45), (16, (-6.0, -12.4, 1.2), (-9.3, -12.6, 0.95), 45)]), A, "day",
     [(2, "WILLIAM", "Jack! Pole!"), (6, "JACK", "Ow. I had a twelve answer streak going."), (9, "WILLIAM", "You play Gimkit on the walk to school?"), (12, "JACK", "The leaderboard doesn't climb itself, William.")],
     after=lambda: hold(X["bus"], "location", (-14, -16.2, 0)))

# 6. lockers: Emma, and Tyler
A = {"Jack": Act(13.0, 0.75, So, "reach").pose(6.6, "stand").face(6.8, N).pose(9.0, "wave").pose(10.5, "stand").look(12, 13.5, -0.9).pose(14.6, "startle").pose(15.6, "stand").face(15.0, N * 0.6),
     "William": Act(14.3, 0.9, W_ * 0.85, "stand").face(6.8, N * 1.1).pose(12, "cross").pose(14.6, "stand").look(14, 17, -0.8),
     "Emma": Act(4, 1.9, E).go(1.5, 7.0, 12.4, 1.9).face(7.1, So * 0.9).pose(7.2, "wave").pose(8.4, "stand").go(17.6, 20, 18, 2.4),
     "Tyler": Act(25, 2.2, W_).go(10.5, 14.4, 13.9, 1.5).go(14.4, 20, 2, 1.9).look(14.5, 16, 0.9),
     "Student5": Act(30, 2.9, W_).go(0, 14, 9, 2.9), "Student6": Act(1, 1.2, E).go(3, 20, 22, 1.1), "Student7": Act(27.5, 0.8, So, "reach"), "Student8": Act(8.2, 0.8, So, "reach").pose(9, "stand").go(10, 20, 0.5, 1.5)}
shot("hall_meet", 20, "HALL", cut([(0, (10.4, 3.0, 1.25), (13.6, 0.9, 0.9), 30), (6.5, (10.8, 3.1, 1.2), (13.5, 1.0, 0.9), 30), None, (6.53, (16.4, 2.6, 1.2), (12.9, 1.3, 0.95), 35), (13.5, (16.2, 2.6, 1.2), (12.9, 1.3, 0.95), 35), None,
                                  (13.53, (10.6, 3.05, 1.2), (14, 1.2, 0.9), 30), (20, (10.2, 3.1, 1.2), (14.5, 1.6, 0.9), 30)]), A, "indoor",
     [(1, "WILLIAM", "Did you study for the science quiz?"), (3, "JACK", "It's a Gimkit quiz. I was born studying."), (7, "EMMA", "Hi Jack. Hi William."), (9, "JACK", "H-hi, Emma! Cool, um, backpack."), (12, "WILLIAM", "Smooth."),
      (14, "TYLER", "Move it, nerds."), (17, "EMMA", "Ignore him. See you in class.")], after=lambda: lights(HL["lights"], 150))

# 7. class starts
import ep1_class as ec; ec.install2()
gk_direct.KEEP |= {(n_, i_) for n_ in ("class_start", "class_play") for i_ in range(8)}      # cameras below are authored per hold; the auto director leaves them alone
A = klass()
# Ortiz: weight on one hip, a step toward the class on the snack line, back to the board for the code, points, then 'go'
A["MsOrtiz"].pose(0.9, "point").pose(3.6, "stand").go(6.3, 7.6, 5.0, 6.5).face(7.7, So + 0.25).pose(7.2, "shrug").pose(8.9, "stand").go(11.6, 12.9, 5.5, 6.95).face(13.0, So - 0.2).pose(14.4, "point").pose(16.6, "stand").pose(17.9, "cheer").pose(19.6, "stand")
A["MsOrtiz"].look(9.8, 11.4, 0.35).look(11.8, 13.0, 0.15)
# every student has a written part on their own beat (ep1_class.class_start); nobody moves in unison
ec.class_start(A, TEACH, BOARD)
A["Jack"].pose(4.75, "sit_fist").pose(6.1, SIT).pose(9.9, "sit_double").pose(11.0, SIT).look(11.9, 13.2, -0.9).pose(15.1, "sit_lean").pose(18.05, "type")
A["William"].look(4.9, 6.2, -0.8).look(9.9, 11.6, -0.7).pose(12.0, "sit_point_board").pose(13.3, SIT).pose(15.6, "sit_lean").pose(18.7, "type")
A["Tyler"].pose(0, "sit_slump").look(5.2, 7.0, 0.5, 0.1).pose(8.6, "sit_arms_folded").pose(18.2, "sit_back").look(19.0, 21.0, -0.5)
def a():
    lights(CL["lights"], 40); screens(1.6); glowk(CL["projector"], 0, 0.7); glowk(CL["projector"], 22, 0.7)
    ec.rig(S, ORG["CLASS"], ST.f0, ST.f1, key=300, fill=45, rim=170); ec.expo(S, ST.f0, ST.f1, -0.7)
    f = lambda t: ST.f0 + int(round(t * 24))
    ec.dof(cam, ST.f0, ST.f1, [(f(0), f(9.5) - 1, 0, None), (f(9.5), f(13.5) - 1, 2.3, 4.0), (f(13.5), f(18.4) - 1, 2.5, 1.4), (f(18.4), ST.f1, 0, None)])
# cameras: wide from the front corner (faces of the whole class, Ortiz foreground left) easing in; centred aisle shot for the snack
# reaction; centred two-shot Jack/William (DOF); reverse on Ortiz from the students' eye line (DOF); wide from the other corner for the start
shot("class_start", 22, "CLASS", cut([(0, (9.6, 7.5, 2.0), (4.8, 4.0, 0.8), 24), (4.07, (9.4, 7.25, 1.9), (4.8, 3.9, 0.8), 25), None,
                                    (4.1, (9.6, 5.3, 1.5), (5.6, 5.3, 0.85), 28), (9.47, (9.4, 5.15, 1.45), (5.5, 5.3, 0.85), 29), None,
                                    (9.5, (7.0, 4.45, 1.1), (5.3, 3.1, 0.75), 28), (13.47, (6.88, 4.36, 1.08), (5.3, 3.1, 0.75), 28), None,
                                    (13.5, (3.4, 5.6, 1.1), (5.5, 6.95, 1.22), 55), (18.37, (3.5, 5.7, 1.1), (5.5, 6.95, 1.22), 55), None,
                                    (18.4, (0.9, 7.2, 1.95), (4.9, 2.6, 0.6), 24), (22, (1.2, 6.9, 1.8), (4.9, 2.6, 0.62), 25)]), A, "indoor",
     [(1, "ORTIZ", "Laptops open, everyone. Today's review is a Gimkit game."), (7, "ORTIZ", "Winner picks the Friday snack."), (10, "JACK", "It's snack time."), (12, "WILLIAM", "You say that every week."),
      (14, "ORTIZ", "The join code is on the board. Three, two, one, go!")], after=a)

# 8. inside the game: question one
PADX = [-3.6, -1.2, 1.2, 3.6]
PLAYERS = ["Rocketeer", "Kitten", "Robo", "Pumpkin", "Scoops", "Panda", "Frosty", "Sunny", "Viking", "Disco", "Taco", "Finn"]
def gamers(tq, pad, winner=1, slow=()):
    A = {}
    for i, n in enumerate(PLAYERS):
        a0 = i * 0.52; x0, y0 = 5.5 * math.cos(a0), -1.0 + 3.0 * math.sin(a0); late = 0.25 * ((i * 7) % 5) + (1.5 if n in slow else 0) - (0.4 if i == winner else 0)
        px = PADX[pad] + 0.5 * math.cos(i * 2.4) * (i != winner); py = 2.6 + 0.45 * math.sin(i * 2.4) * (i != winner)
        A[n] = Act(x0, y0, N).go(0.3, tq - 0.5, x0 * 0.8 + 0.6 * math.sin(i), y0 + 0.9, "walk").go(tq + late, tq + late + 2.0, px, py, "run").face(tq + late + 2.1, N).hop(tq + 4.6 + 0.07 * i, 0.28).hop(tq + 5.3 + 0.07 * i, 0.2)
    A["QuizmasterQ"] = Act(0, 4.6, So).hop(1.0, 0.25).hop(tq + 4.4, 0.35)
    return A
A = gamers(4.0, 1); A["Rocketeer"].go(10.2, 12.6, 5.6, -1.6, "run").hop(13.2, 0.3).hop(14.0, 0.3).go(15, 17.5, 2, 0.5, "run")
def a():
    lights(AR["lights"], 5000)
    for t0, t1, q, sub in ((1, 9.5, "What gas do plants breathe in?", "A  Oxygen      B  Carbon dioxide      C  Helium      D  Steam"), (9.5, 18, "CORRECT!   +100 energy", "1  Finx Queen      2  JackAttack      3  Will_Power")):
        flag_text(SETS["ARENA"][0], q, (0, 5.55, 3.85), 0.4, (1, 1, 1), (N, 0, 0), t0, t1); flag_text(SETS["ARENA"][0], sub, (0, 5.55, 3.0), 0.25, (1.0, 0.9, 0.4), (N, 0, 0), t0, t1)
    for i, p in enumerate(AR["pads"]):
        glowk(p, 0, 0.6); glowk(p, 8.4, 0.6); glowk(p, 8.6, 6.0 if i == 1 else 0.1); glowk(p, 12, 6.0 if i == 1 else 0.1); glowk(p, 13, 0.6)
    for i, b in enumerate(AR["bolts"]):
        for f in range(ST.f0, ST.f1 + 1, 6): keyv(b, "rotation_euler", f, (0, 0, (f - ST.f0) * 0.12 + i))
shot("game_cut1", 18, "ARENA", cut([(0, (0, -11, 5.5), (0, 3, 2.2), 28), (10.5, (3, -8, 3.2), (-0.5, 3, 1.6), 28), None,
                                  (10.53, (2.4, -5.6, 1.3), (5.9, -2.0, 0.7), 30), (18, (2.0, -6.0, 1.4), (5.8, -2.0, 0.7), 30)]), A, "game",
     [(1, "QUIZ", "Question one! What gas do plants breathe in?"), (6, "QUIZ", "Correct! Plus one hundred energy!"), (11, "JACK", "Speed upgrade. Buy. Buy. Buy."), (15, "QUIZ", "Finx Queen takes the lead!")], who=dict(QUIZ="QuizmasterQ", JACK="Rocketeer"), after=a)

# 9. the class plays
A = klass(typing=True); A["MsOrtiz"] = Act(5.3, 6.9, So).go(2, 6, 6.9, 6.1).face(6.2, So).go(12.4, 13.6, 9.1, 5.4).go(13.6, 15.6, 9.1, 2.15).face(15.7, -2.57).pose(15.9, "point").pose(16.6, "stand").pose(17.2, "think").pose(18.3, "cross").look(15.8, 17.8, 0.0, -0.25).look(18.0, 20.5, -0.4)
A["Jack"].look(0.8, 4, -0.5).pose(19, "sit_cheer").pose(21.5, "type"); A["William"].look(5, 7.5, 0.9).look(23, 26, 0.9); A["Emma"].look(8, 10.5, 0.0, 0.15)
A["Tyler"] = seat(3, "sit_slump"); A["Tyler"].look(14.5, 17, 0.6)
A["Jack"].pose(4.3, "sit_back").pose(6.6, "type"); A["William"].pose(5.0, "sit_chin").pose(8.0, "type"); A["Emma"].pose(7.7, "sit_lid").pose(10.8, "type"); A["Tyler"].pose(10.5, "sit_chin").pose(16.2, "sit_slump")
A["William"].pose(22.8, "sit_back").pose(23.6, "sit_point_board").pose(24.9, "sit_arms_folded").pose(26.6, "type"); A["Emma"].pose(19.8, "sit_lean").pose(21.5, "type")
ec.class_play(A, BOARD)      # each student plays their own game: Gus falls asleep, Noor fights for the lead, the chatty one keeps turning round
def a():
    lights(CL["lights"], 40); screens(1.6)
    ec.rig(S, ORG["CLASS"], ST.f0, ST.f1, key=300, fill=45, rim=170); ec.expo(S, ST.f0, ST.f1, -0.7)
    f = lambda t: ST.f0 + int(round(t * 24))
    ec.dof(cam, ST.f0, ST.f1, [(f(0), f(7.6) - 1, 2.3, 4.0), (f(7.6), f(10.8) - 1, 1.56, 2.8), (f(10.8), f(14.0) - 1, 1.4, 2.8), (f(14.0), f(18.6) - 1, 2.3, 4.0), (f(18.6), f(22.8) - 1, 1.33, 2.8), (f(22.8), ST.f1, 2.3, 4.0)])
# cameras: centred two-shot Jack/William; close on Emma with Jack soft behind her; Tyler close 3/4; over Tyler's shoulder to Ortiz; two-shot easing in
shot("class_play", 28, "CLASS", cut([(0, (7.0, 4.5, 1.1), (5.3, 3.1, 0.75), 28), (7.57, (6.85, 4.38, 1.08), (5.3, 3.1, 0.75), 28), None,
                                   (7.6, (5.1, 6.0, 0.92), (4.0, 4.9, 0.74), 40), (10.77, (5.0, 5.9, 0.91), (4.0, 4.9, 0.74), 42), None,
                                   (10.8, (6.95, 2.4, 1.02), (8.0, 1.42, 0.8), 42), (13.97, (7.15, 2.25, 1.0), (8.0, 1.42, 0.8), 48), None,
                                   (14.0, (7.2, 0.55, 1.25), (8.9, 3.6, 1.0), 30), (15.8, (7.2, 0.55, 1.25), (8.75, 2.2, 0.95), 32), (18.57, (7.3, 0.65, 1.22), (8.7, 2.1, 0.95), 34), None,
                                   (18.6, (4.95, 4.05, 1.05), (4.0, 3.15, 0.78), 45), (22.77, (4.9, 4.0, 1.04), (4.0, 3.15, 0.78), 45), None,
                                   (22.8, (6.95, 4.45, 1.1), (5.3, 3.1, 0.75), 28), (28, (6.8, 4.33, 1.07), (5.3, 3.1, 0.75), 28)]), A, "indoor",
     [(1, "JACK", "Who is Finx Queen? They are destroying me."), (5, "WILLIAM", "Statistically, someone in this room."), (8, "EMMA", "Come on, come on."), (11, "TYLER", "This game is for babies."),
      (14, "ORTIZ", "Tyler, you are in last place."), (19, "JACK", "Okay. Double energy. All in."), (23, "WILLIAM", "That is a terrible investment.")], after=a)

# 10. final question; something purple flickers
A = gamers(3.0, 2, winner=1, slow=("Rocketeer",)); A["Kitten"].hop(9.6, 0.5).hop(10.5, 0.5).hop(11.4, 0.4)
PIX = [gc.prim("cube", (0.06 + 0.04 * (i % 3),) * 3, (2.6 + 0.25 * (i % 3), 5.5, 4.4 - 0.22 * (i // 3)), gs.glow((0.6, 0.15, 0.9), 6), SETS["ARENA"][0], bevel=0) for i in range(7)]
for p in PIX: p.scale = (0, 0, 0); p.keyframe_insert("scale", frame=1)
def pix(t0, t1):
    for i, p in enumerate(PIX):
        f = ST.fr(t0)
        while f < ST.fr(t1): keyv(p, "scale", f, (1, 1, 1) if (f // 3 + i) % 3 else (0, 0, 0)); f += 3
        keyv(p, "scale", ST.fr(t0) - 1, (0, 0, 0)); keyv(p, "scale", ST.fr(t1), (0, 0, 0))
def a():
    lights(AR["lights"], 5000)
    for t0, t1, q, sub in ((0.5, 8.5, "FINAL QUESTION:  7 x 8 = ?", "A  54      B  58      C  56      D  64"), (8.5, 16, "FINX QUEEN WINS!", "1  Finx Queen      2  JackAttack      3  Will_Power")):
        flag_text(SETS["ARENA"][0], q, (0, 5.55, 3.85), 0.4, (1, 1, 1), (N, 0, 0), t0, t1); flag_text(SETS["ARENA"][0], sub, (0, 5.55, 3.0), 0.25, (1.0, 0.9, 0.4), (N, 0, 0), t0, t1)
    for i, p in enumerate(AR["pads"]): glowk(p, 0, 0.6); glowk(p, 7.4, 0.6); glowk(p, 7.6, 6.0 if i == 2 else 0.1); glowk(p, 16, 6.0 if i == 2 else 0.1)
    pix(12.5, 15.5)
shot("game_cut2", 16, "ARENA", cut([(0, (-6, -8, 3.5), (0.5, 3, 2.0), 28), (12, (-2, -6, 2.0), (1.2, 2.8, 1.0), 28), None,
                                  (12.03, (0.5, -1, 2.4), (2.4, 5.6, 4.0), 40), (16, (1.2, 0.5, 2.6), (2.7, 5.6, 4.2), 40)]), A, "game",
     [(1, "QUIZ", "Final question! Winner takes all!"), (9, "QUIZ", "Finx Queen wins!")], who=dict(QUIZ="QuizmasterQ"), after=a)

# 11. the winner is... / the warning
A = klass(); A["MsOrtiz"].pose(1, "point").pose(4, "stand").pose(16.5, "cross")
A["Emma"].pose(3.5, "sit_fist").pose(5.4, SIT).face(7.6, So * 0.6).face(12.5, N); A["Jack"].pose(4.4, "sit_startle").pose(5.3, SIT).look(4.3, 7.5, 0.9).look(11, 13, 0, -0.3); A["William"].look(4.6, 6.0, 0.8).pose(6.2, "sit_chin").pose(9.0, SIT).look(13, 16, 0.9)
life.crowd(A, STUD, 3.4, "win", rest=SIT, toward=gs.SEATS[9], weights=[(3, "clap"), (2, "cheer"), (4, "look_front"), (2, "slump"), (2, "lean_back"), (2, "whisper"), (1, "think"), (1, "late_cheer")])   # heads turn to Emma
life.crowd(A, STUD, 17.2, "shock", rest=SIT, toward=TEACH, weights=[(4, "look_front"), (2, "look_neighbour"), (2, "whisper"), (2, "lean_in"), (1, "lean_back"), (1, "think")])
A["Tyler"] = seat(3, "sit_slump"); A["Tyler"].look(3.9, 5.5, 0.8).pose(17.0, "sit_back").look(17.3, 20, 0.3)
def a(): lights(CL["lights"], 140); screens(1.6)
shot("class_end", 20, "CLASS", cut([(0, (3.2, 2.2, 1.2), (5.2, 7.0, 1.2), 30), (4.5, (3.4, 2.6, 1.2), (5.2, 7.0, 1.2), 30), None, (4.53, (5.6, 5.6, 0.9), (4.2, 3.6, 0.72), 45), (15.6, (5.9, 5.5, 0.9), (4.3, 3.6, 0.72), 45), None,
                                  (15.63, (5.0, 3.6, 1.0), (5.3, 6.9, 1.25), 45), (20, (5.0, 4.4, 1.05), (5.3, 6.9, 1.3), 45)]), A, "indoor",
     [(1, "ORTIZ", "And the winner is, Finx Queen! Emma Parker!"), (5, "JACK", "Emma is Finx Queen?"), (8, "EMMA", "Good game, Jack. You almost had me."), (11, "JACK", "I, yeah. Almost."), (13, "WILLIAM", "He will think about that for a week."),
      (16, "ORTIZ", "One more thing. Lab twelve is off limits. Do not go in there.")], after=a)

# 12. lunch: the dare at the lab door
A = {"Jack": Act(23.3, 2.1, N, "think").pose(4, "stand").face(12.6, E * 0.3).pose(15, "cross").pose(24, "point").pose(26, "stand"),
     "William": Act(24.4, 2.3, N * 1.1, "stand").pose(4.2, "point").pose(7, "stand").face(12.8, E * 0.2).pose(26, "shrug"),
     "Emma": Act(22.3, 2.4, N * 0.8, "stand").face(8.2, E * 0.4).face(12.8, E * 0.1).face(22.6, N * 0.2).pose(22.8, "reach").pose(24.5, "stand"),
     "Tyler": Act(31, 1.6, W_).go(8.5, 12.2, 26.0, 1.9).pose(12.3, "cross").pose(17, "point").pose(22, "cross").go(26.5, 30, 31, 1.4),
     "Student2": Act(3, 2.6, E).go(0, 30, 20, 2.9), "Student6": Act(8, 1.0, E).go(4, 28, 19, 0.9)}
shot("lunch_dare", 30, "HALL", cut([(0, (23.6, 0.5, 1.15), (23.8, 3.6, 1.35), 28), (8, (23.4, 0.4, 1.1), (23.8, 3.6, 1.2), 28), None, (8.03, (24.9, 1.0, 1.1), (28.5, 1.75, 1.1), 40), (12.6, (24.7, 1.0, 1.1), (27.0, 1.85, 1.1), 40), None, (12.63, (25.7, 3.25, 1.25), (23.3, 2.1, 1.05), 28), (21.5, (25.5, 3.25, 1.22), (23.3, 2.15, 1.05), 28), None,
                                  (21.53, (24.6, 3.2, 0.95), (23.0, 2.1, 0.85), 50), (30, (24.5, 3.25, 0.95), (23.2, 2.1, 0.85), 50)]), A, "indoor",
     [(1, "TYLER", "Benson. A word. Alone."), (4, "TYLER", "I filmed you this morning. Practising how to say hi to Emma. To a locker."), (8, "JACK", "Delete that."), (12, "TYLER", "Lab twelve. Ortiz is building something in there. Get me a photo. Tonight."),
      (15, "JACK", "The sign says keep out."), (17, "TYLER", "A photo by tomorrow. Or the whole school watches the locker video. Starting with Emma."), (23, "JACK", "...Fine. Tonight."), (24, "EMMA", "Jack? You look sick. What did Tyler want?"), (26, "WILLIAM", "Lab twelve. I can tell by his face. And I am coming too, apparently.")],
     after=lambda: lights(HL["lights"], 150))

# 13. end of the day: Ms. Ortiz on the phone; three kids who did not go home
A = {"MsOrtiz": Act(7.4, 5.7, So * 0.5, "phone").go(8.5, 12.6, 0.5, 6.4).look(2, 6, 0.4),
     "Jack": Act(3.0, 0.55, N, "sneak"), "William": Act(7.0, 0.55, N, "sneak"), "Emma": Act(5.0, 0.5, N, "sneak")}
def a():
    for t, e in ((0, 140), (12.4, 140), (12.6, 25), (14, 25)):
        for o in CL["lights"]: o.data.energy = e; o.data.keyframe_insert("energy", frame=ST.fr(t))
    screens(0.03); at(CL["door"], "rotation_euler", 10.6, (0, 0, 0)); at(CL["door"], "rotation_euler", 11.4, (0, 0, -1.4)); at(CL["door"], "rotation_euler", 13.2, (0, 0, 0)); hold(CL["door"], "rotation_euler", (0, 0, 0))
shot("afternoon", 14, "CLASS", cut([(0, (4.6, 3.6, 1.3), (7.4, 5.8, 1.25), 35), (9, (4.2, 3.4, 1.3), (5, 6.2, 1.2), 35), None, (9.03, (5.0, 4.4, 0.6), (5.0, 0.6, 0.6), 30), (14, (5.0, 4.0, 0.6), (5.0, 0.6, 0.6), 30)]), A, "dusk",
     [(1, "ORTIZ", "Yes, the link is stable. No, I have not tested it with a person. I'm not crazy."), (12, "JACK", "She's gone.")], after=a)

# =================================================================== CHAPTER 2: THE LAB
# 14. dusk: the bus leaves without them
def a():
    hold(X["bus"], "location", (70, -16.2, 0)); at(X["bus"], "location", 0, (-14, -16.2, 0)); at(X["bus"], "location", 1.5, (-12, -16.2, 0)); at(X["bus"], "location", 9, (60, -16.2, 0))
    for o in X["win_glow"]: glowk(o, 0, 8); glowk(o, 12, 8)
shot("dusk_ext", 12, "EXT", [(0, (3.9, -13.3, 1.4), (3.6, -4, 3.6), 22), (12, (3.5, -13.6, 1.35), (3.3, -4, 3.7), 22)],
     {"Tyler": Act(8.6, -12.9, N * 1.3, "cross").pose(3, "stand").pose(7.5, "shrug").go(9, 12, 16, -12.8)}, "dusk", [(3, "TYLER", "No way they actually do it.")], after=a)

# 15. sneaking down the dark hall
A = {"Jack": Act(7, 1.9, E, "sneak").go(0, 11.6, 17.2, 1.8, "sneak").pose(12.2, "scared").pose(17, "sneak").go(18.5, 30, 22.5, 2.1, "sneak").look(9, 10.5, 2.6),
     "Emma": Act(5.8, 2.2, E, "sneak").go(0, 11.8, 16.0, 2.2, "sneak").pose(12.2, "scared").pose(17.4, "sneak").go(19, 30, 21.3, 2.5, "sneak"),
     "William": Act(4.6, 1.6, E, "sneak").go(0, 12.0, 18.6, 0.95, "sneak").pose(12.1, "startle").pose(13, "scared").pose(17.8, "sneak").go(19.5, 30, 20.2, 1.8, "sneak")}
def a():
    lights(HL["lights"], 14); hold(HL["bucket"], "location", (19.0, 0.6, 0.2)); at(HL["bucket"], "location", 12.0, (19.0, 0.6, 0.2)); at(HL["bucket"], "location", 12.5, (20.4, 0.9, 0.2)); at(HL["bucket"], "location", 13.4, (21.2, 1.3, 0.2))
    at(HL["bucket"], "rotation_euler", 12.0, (0, 0, 0)); at(HL["bucket"], "rotation_euler", 12.5, (1.57, 0, 1)); at(HL["bucket"], "rotation_euler", 13.4, (1.57, 0, 5)); keyv(HL["bucket"], "rotation_euler", ST.f0, (0, 0, 0))
    at(HL["mop"], "rotation_euler", 12.0, (0.25, 0, 0)); at(HL["mop"], "rotation_euler", 12.6, (1.5, 0, 0.6)); keyv(HL["mop"], "rotation_euler", ST.f0, (0.25, 0, 0))
shot("sneak_hall", 30, "HALL", cut([(0, (9.5, 3.2, 0.7), (6.5, 1.9, 0.75), 30), (11.5, (20.5, 3.2, 0.7), (17.2, 1.7, 0.75), 30), None, (11.53, (20.6, 2.6, 0.4), (18.8, 0.8, 0.5), 35), (17, (20.8, 2.7, 0.45), (17.6, 1.6, 0.7), 35), None,
                                   (17.03, (24.5, 1.2, 1.0), (19, 2.0, 0.75), 35), (30, (25.2, 1.0, 1.1), (21, 2.2, 0.75), 35)]), A, "night",
     [(2, "WILLIAM", "This is breaking at least four rules."), (6, "EMMA", "Five. I counted."), (9, "JACK", "Shh!"), (17, "JACK", "Nobody heard. Keep going."), (22, "EMMA", "Why did I come?"), (24, "WILLIAM", "Because you are curious. Same as us.")], after=a)

# 16. the keypad
A = {"Jack": Act(23.6, 2.6, N, "think").pose(13.6, "startle").pose(14.8, "stand").face(15, W_ * 0.2 + N * 0.3),
     "William": Act(24.9, 2.4, N * 1.1, "stand").pose(3.2, "think").pose(8, "point").pose(10, "stand"),
     "Emma": Act(22.6, 2.3, N * 0.7, "cross").go(10.2, 11.6, 24.75, 3.05).pose(11.7, "reach").pose(13.6, "stand").face(15.5, W_ * 0.7).pose(17.2, "shrug")}
def a():
    lights(HL["lights"], 14); m = own(HL["keypad_led"]); b = m.node_tree.nodes["Principled BSDF"]
    for t, c in ((0, (1, 0.05, 0.05, 1)), (13.2, (1, 0.05, 0.05, 1)), (13.3, (0.05, 1, 0.1, 1)), (20, (0.05, 1, 0.1, 1))):
        for k in ("Emission Color", "Base Color"): b.inputs[k].default_value = c; b.inputs[k].keyframe_insert("default_value", frame=ST.fr(t))
    hold(HL["lab_door"], "rotation_euler", (0, 0, 0)); at(HL["lab_door"], "rotation_euler", 13.6, (0, 0, 0)); at(HL["lab_door"], "rotation_euler", 15.2, (0, 0, 1.35)); keyv(HL["lab_door"], "rotation_euler", ST.f1, (0, 0, 1.35))
shot("lab_door", 20, "HALL", cut([(0, (24.0, 0.6, 1.15), (24.1, 3.6, 1.1), 28), (10, (24.0, 0.9, 1.15), (24.1, 3.6, 1.1), 28), None, (10.03, (25.9, 3.25, 1.25), (24.75, 3.2, 1.15), 45), (14.6, (25.8, 3.25, 1.25), (24.75, 3.2, 1.15), 45), None,
                                 (14.63, (24.0, 5.4, 1.15), (24.1, 2.6, 1.0), 28), (20, (24.0, 5.0, 1.15), (24.1, 2.6, 1.0), 28)]), A, "night",
     [(1, "JACK", "Locked. It has a keypad."), (3, "WILLIAM", "Four digits. Ten thousand combinations. At two seconds each, that is five and a half hours."), (10, "EMMA", "Or it is her join code from class. Four, eight, two, nine."),
      (15, "JACK", "You remembered that?"), (17, "EMMA", "Finx Queen remembers everything.")], after=a)

# 17. the lab
def lab_night(mon=1.2, mon1=None, room=22.0, moon=4500):
    lights(LB["lights"], room); lights([LB["moon"]], moon)
    for m_ in LB["monitors"]: glowk(m_, 0, mon); ekey(own(m_), ST.f1, mon if mon1 is None else mon1)
    for f in (ST.f0, ST.f1): keyv(LB["door"], "rotation_euler", f, (0, 0, 1.35))
SHEET = LB["sheet"]; keyv(LB["door"], "rotation_euler", 1, (0, 0, 0))
A = {"Jack": Act(2.0, -0.6, N, "sneak").go(0, 3.0, 3.4, 2.6, "walk").pose(3.2, "startle").pose(4.6, "stand").go(11.5, 14.0, 3.9, 4.5).pose(14.1, "pull").pose(17.0, "cheer").pose(19.0, "stand").face(27.2, So * 0.4).pose(27.2, "shrug").pose(29, "stand"),
     "William": Act(2.0, -1.6, N, "sneak").go(1.0, 2.8, 2.0, 0.5, "walk").go(2.8, 5.0, 4.6, 1.9, "walk").pose(5.2, "think").face(5.3, N).pose(10, "stand").go(14.5, 19.5, 5.6, 3.0).pose(20, "cross").pose(23, "stand").face(29, W_).pose(29.2, "point"),
     "Emma": Act(2.0, -2.6, N, "sneak").go(2.0, 4.0, 2.0, 0.5, "walk").go(4.0, 6.5, 2.8, 1.5, "walk").face(6.6, N * 0.8).pose(10, "think").pose(13, "stand").go(19, 23, 4.9, 2.9).pose(23.2, "point").pose(26.5, "stand").face(27, W_ * 0.9)}
def a():
    lab_night(); keyv(LB["door"], "rotation_euler", ST.f0 - 1, (0, 0, 0))
    for f, v in ((1, (1, 1, 1)), (ST.fr(14.6), (1, 1, 1)), (ST.fr(16.6), (1.25, 1.2, 0.04)), (ST.fr(16.7), (0, 0, 0))): keyv(SHEET, "scale", f, v)
    for f, v in ((1, (5.0, 5.6, 0)), (ST.fr(14.6), (5.0, 5.6, 0)), (ST.fr(16.6), (3.4, 4.6, 0))): keyv(SHEET, "location", f, v)
    glowk(LB["ring_glow"], 0, 0.3); glowk(LB["ring_glow"], 16.6, 0.3); glowk(LB["ring_glow"], 18, 1.2); glowk(LB["ring_glow"], 32, 1.2)
shot("lab_reveal", 32, "LAB", cut([(0, (6.5, 3.6, 1.5), (2.4, 0.6, 0.9), 26), (9.5, (7.2, 2.6, 1.4), (3.6, 2.4, 0.9), 26), None, (9.53, (2.2, 1.0, 1.2), (4.6, 5.2, 1.3), 26), (22, (1.8, 0.9, 1.3), (5.0, 5.6, 1.4), 26), None,
                                 (22.03, (6.4, 4.6, 1.5), (4.9, 2.9, 0.9), 35), (32, (6.6, 4.5, 1.5), (4.7, 2.9, 0.9), 35)]), A, "night",
     [(2, "JACK", "Whoa."), (5, "WILLIAM", "Project Gimtopia. Full immersion server link."), (10, "EMMA", "She is connecting something to the game server."), (18, "JACK", "It is a portal."), (20, "WILLIAM", "It is a ring with lights on it."),
      (23, "EMMA", "There is a note. Do not press link."), (27, "JACK", "I was not going to press it."), (29, "WILLIAM", "You were absolutely going to press it.")], after=a)

# 18. mom calls
A = {"Jack": Act(3.9, 4.5, -2.2, "startle").pose(1.6, "phone").pose(11.5, "stand").face(12, So * 0.5), "William": Act(5.6, 3.0, W_ * 0.8, "stand"), "Emma": Act(4.9, 2.9, W_ * 0.6, "cross")}
shot("phone", 14, "LAB", cut([(0, (2.8, 3.0, 1.05), (3.9, 4.5, 0.85), 45), (11.5, (2.7, 3.0, 1.05), (3.9, 4.5, 0.85), 45), None, (11.53, (3.6, 4.6, 1.0), (4.9, 2.9, 0.85), 45), (14, (3.6, 4.6, 1.0), (4.9, 2.9, 0.85), 45)]), A, "night",
     [(2, "JACK", "It's my mom."), (4, "MOM", "Jack Benson, where are you? Home by nine."), (9, "JACK", "Science club ran late! Love you, bye!"), (12, "EMMA", "You are a terrible liar.")], after=lambda: (lab_night(), glowk(LB["ring_glow"], 0, 1.2), glowk(LB["ring_glow"], 14, 1.2)))

# 19. the console wakes up
A = {"William": Act(5.6, 3.0, N, "stand").go(0.3, 2.2, 5.0, 3.15).pose(2.4, "lean").pose(12.5, "stand").face(13.2, W_).pose(22, "shrug"),
     "Emma": Act(4.9, 2.9, N, "stand").go(0.5, 2.0, 4.1, 3.0).face(2.2, E).pose(7, "reach").pose(9, "stand").face(13.4, W_).go(14, 16.5, 1.6, 4.2).pose(16.6, "point").pose(20, "stand"),
     "Jack": Act(3.9, 4.5, So * 0.4, "stand").go(11, 13.4, 1.5, 3.3).pose(13.5, "point").pose(15.5, "lean")}
def a():
    lab_night(1.2, 4.0)
    for m_ in LB["monitors"]: glowk(m_, 4.8, 1.2); glowk(m_, 5.2, 4.0)
    glowk(LB["console_screen"], 0, 1.0); glowk(LB["console_screen"], 2.5, 4.0); glowk(LB["ring_glow"], 0, 1.2); glowk(LB["ring_glow"], 9, 1.2); glowk(LB["ring_glow"], 12, 4.0); glowk(LB["ring_glow"], 26, 4.0)
    at(LB["spin"], "rotation_euler", 9, (0, 0, 0)); at(LB["spin"], "rotation_euler", 26, (0, 6.0, 0))
shot("power_on", 26, "LAB", cut([(0, (5.9, 4.9, 1.65), (4.7, 3.1, 0.95), 35), (10.5, (6.1, 4.8, 1.65), (4.7, 3.1, 0.95), 35), None, (10.53, (3.4, 2.2, 1.0), (0.4, 4.3, 1.2), 30), (26, (2.6, 2.4, 1.0), (0.4, 4.3, 1.25), 30)]), A, "night",
     [(1, "WILLIAM", "The console is already on. It is just asleep."), (7, "EMMA", "William, do not touch."), (9, "WILLIAM", "I am only looking."), (13, "JACK", "Look at the screens."),
      (16, "EMMA", "Those are gims. They are walking around. With nobody playing."), (22, "WILLIAM", "That is not possible. Nobody is logged in.")], after=a)

# 20. on the screen: the arena after hours
A = {"ChefByte": Act(-2.5, 0.5, E).go(0, 9, 4.5, 3.8).go(9.5, 16, 7.2, 4.8), "Coinz": Act(-1.4, -0.4, E).go(0.4, 9.2, 4.6, 2.9).go(10, 16, 7.0, 4.6),
     "Dot": Act(-4, 2, E).go(0, 4, -0.5, 1.2, "run").hop(4.3, 0.3).hop(5.1, 0.3).go(6, 9.6, 1.2, -1.4).face(10, So).look(10.2, 15, 0, -0.1),
     "Mama": Act(-5.5, 2.4, E).go(0.5, 7, -1.5, 1.6).face(7.2, So * 0.3).go(11, 16, 3, 3),
     "Panda": Act(3, -3, N).go(0, 8, 6.5, 3.5).go(8, 12, 7.4, 4.9), "Disco": Act(-6, -2, E).go(1, 10, 3, 2.5).go(10, 16, 7, 4.4), "Sunny": Act(5, 0, N).go(0, 5, 7.2, 4.6)}
def a():
    lights(AR["lights"], 1400); glowk(AR["exit_glow"], 0, 5); glowk(AR["exit_glow"], 16, 5); pix(12.8, 16)
    flag_text(SETS["ARENA"][0], "GAME OVER", (0, 5.55, 3.85), 0.4, (1, 1, 1), (N, 0, 0), 0, 16, 1.0); flag_text(SETS["ARENA"][0], "thanks for playing  -  staff: clock out", (0, 5.55, 3.0), 0.2, (0.6, 1.0, 0.7), (N, 0, 0), 0, 16, 1.0)
shot("screen_peek", 16, "ARENA", cut([(0, (-3, -9, 3.6), (1.5, 2.5, 1.2), 28), (9.8, (-1, -8, 3.0), (2.5, 2.5, 1.0), 28), None, (9.83, (1.2, -3.6, 0.55), (1.2, -1.4, 0.42), 45), (16, (1.2, -3.0, 0.5), (1.2, -1.4, 0.42), 45)]), A, "game",
     [(2, "CHEF", "Long shift."), (4, "COINZ", "Tell me about it. Three hundred questions about photosynthesis."), (10, "DOT", "Mama? Is somebody watching us?")], who=dict(CHEF="ChefByte", COINZ="Coinz", DOT="Dot"), after=a)

# 21. the button
A = {"Jack": Act(1.5, 3.3, W_, "lean").pose(0.5, "stand").face(1, E).go(7.5, 10.5, 4.55, 3.3).face(10.6, So).go(12.3, 12.9, 4.9, 3.56, "walk").face(12.4, E * 0.2).pose(12.3, "startle").tilt(12.45, -0.1).look(12.5, 13.0, -0.5, -0.2).pose(13.05, "reach").tilt(13.1, 0.05).pose(13.7, "startle").tilt(13.8, -0.08).pose(15, "scared").tilt(15.2, 0.0),
     "Emma": Act(1.6, 4.2, W_, "stand").face(3.5, So * 0.6).pose(4, "point").go(7, 11.5, 2.6, 1.5).face(12.3, E * 0.3).pose(12.4, "startle").pose(14, "scared"),
     "William": Act(5.0, 3.15, W_, "stand").go(7.8, 11.8, 3.4, 1.6).face(12.3, E * 0.3).pose(12.4, "startle").pose(14, "scared").pose(20, "point"),
     "Tyler": Act(11.4, 3.8, W_, "sneak", z=0.45).go(10.5, 11.8, 10.6, 3.8, "sneak").pose(12.0, "cheer").pose(15.5, "startle").pose(17, "scared")}
def a():
    lab_night(4.0); glowk(LB["ring_glow"], 0, 4.0); glowk(LB["ring_glow"], 13.4, 4.0); glowk(LB["ring_glow"], 16, 12.0); glowk(LB["ring_glow"], 24, 12.0)
    ec.reach_ik(HUM["Jack"]["root"], "ForeArm_R", LB["button"], ST.fr(12.95), ST.fr(13.25), ST.fr(13.6), ST.fr(13.95))      # his hand lands on the button
    glowk(LB["button"], 0, 2.5); glowk(LB["button"], 13.2, 2.5); glowk(LB["button"], 13.4, 25); glowk(LB["button"], 24, 25)
    at(LB["spin"], "rotation_euler", 0, (0, 6.0, 0)); at(LB["spin"], "rotation_euler", 13.4, (0, 10.5, 0)); at(LB["spin"], "rotation_euler", 24, (0, 60, 0))
    P = LB["portal"]; keyv(P, "scale", 1, (0, 0, 0)); at(P, "scale", 16, (0, 0, 0)); at(P, "scale", 22, (1, 1, 1)); glowk(P, 16, 0.5); glowk(P, 24, 3.0)
    ec.portal_swirl(P, ST.f0, ST.f1); L = LB["portal_light"]; L.data.color = (0.35, 0.75, 1.0); L.data.energy = 0; L.data.keyframe_insert("energy", frame=1); L.data.keyframe_insert("energy", frame=ST.fr(16)); L.data.energy = 500; L.data.keyframe_insert("energy", frame=ST.fr(22))
shot("button", 24, "LAB", cut([(0, (3.6, 2.4, 1.0), (1.6, 3.8, 0.85), 35), (7, (3.8, 2.3, 1.0), (1.6, 3.8, 0.85), 35), None, (7.03, (6.6, 1.2, 1.3), (4.4, 3.2, 0.85), 30), (11.6, (6.8, 1.0, 1.3), (4.4, 3.2, 0.85), 30), None,
                              (11.63, (7.4, 3.5, 1.1), (10.3, 3.8, 1.35), 35), (12.7, (7.6, 3.5, 1.1), (10.3, 3.8, 1.35), 35), None, (12.73, (5.9, 2.9, 1.25), (5.1, 3.7, 0.92), 45), (15.5, (5.8, 2.8, 1.25), (5.1, 3.7, 0.92), 45), None,
                              (15.53, (4.4, 0.8, 1.2), (5.0, 5.4, 1.4), 26), (24, (4.2, 0.6, 1.1), (5.0, 5.6, 1.5), 26)]), A, "night",
     [(1, "JACK", "They are alive in there."), (4, "EMMA", "We should go. Right now."), (7, "JACK", "Yeah. Okay. Going."), (12, "TYLER", "Boo!"), (15, "JACK", "I did not mean to!"), (17, "SYSTEM", "Link engaged."), (20, "WILLIAM", "Jack!")], after=a)

# 22. the glitch
RC = (5.0, 5.6)
A = {"Jack": Act(4.9, 3.56, N, "scared").go(8, 9.5, 4.0, 3.2, "walk").face(9.6, N * 0.7).pose(9.6, "scared").face(13.6, So).fly(14, 26, 3.9, 4.4, 0).tilt(15, 0.3).tilt(22, 0.5).pose(15, "sneak"),
     "Emma": Act(2.6, 1.5, N * 0.8, "scared").go(2, 4.5, 3.4, 2.6, "run").pose(4.6, "point").pose(7, "scared").face(13.8, So).fly(14, 26, 3.2, 3.6, 0).tilt(16, 0.3).tilt(22, 0.45).pose(15.5, "sneak"),
     "William": Act(3.4, 1.6, N, "scared").go(5, 7, 5.3, 3.2, "run").face(7.1, N).pose(7.2, "lean").pose(12.5, "scared").face(13.7, So).go(13.2, 14.6, 6.2, 3.3, "walk").fly(15, 26, 6.2, 4.5, 0).tilt(16, 0.3).tilt(22, 0.55).pose(15.5, "sneak"),
     "Tyler": Act(10.6, 3.8, W_, "scared", z=0.45).go(2.4, 5, 10.9, -3, "run")}
def a():
    lab_night(4.0); glowk(LB["ring_glow"], 0, 12); glowk(LB["ring_glow"], 26, 20); glowk(LB["portal"], 0, 3); glowk(LB["portal"], 26, 4); hold(LB["portal"], "scale", (1, 1, 1)); ec.portal_swirl(LB["portal"], ST.f0, ST.f1); lights([LB["portal_light"]], 500)
    at(LB["spin"], "rotation_euler", 0, (0, 60, 0)); at(LB["spin"], "rotation_euler", 26, (0, 260, 0))
    for i, p in enumerate(LB["papers"]):
        r0 = tuple(p.location); t0 = 3 + i * 0.9
        keyv(p, "location", 1, r0); at(p, "location", t0, r0); at(p, "location", t0 + 1.6, (5.0 + 0.3 * math.sin(i), 5.5, 1.3 + 0.08 * i)); at(p, "rotation_euler", t0, (0, 0, i * 0.4)); at(p, "rotation_euler", t0 + 1.6, (4 + i, 3, i))
        keyv(p, "scale", 1, (1, 1, 1)); at(p, "scale", t0 + 1.5, (1, 1, 1)); at(p, "scale", t0 + 1.6, (0, 0, 0))
    for i, g in enumerate(LB["glitch"]):
        keyv(g, "scale", 1, (0, 0, 0)); f = ST.fr(10.5 + 0.3 * i); keyv(g, "scale", f - 1, (0, 0, 0))
        while f <= ST.f1: keyv(g, "scale", f, (1, 1, 1) if (f // 3 + i) % 3 else (0, 0, 0)); f += 3
shot("glitch", 26, "LAB", cut([(0, (2.0, 0.8, 1.3), (5.0, 5.0, 1.3), 24), (10, (2.3, 0.9, 1.2), (5.0, 5.2, 1.4), 24), None, (10.03, (5.0, 2.6, 1.3), (5.0, 5.6, 1.6), 35), (13.8, (5.0, 2.2, 1.3), (5.0, 5.6, 1.6), 35), None,
                              (13.83, (7.6, 1.4, 1.0), (4.8, 3.8, 0.8), 28), (26, (7.9, 1.6, 0.9), (4.9, 4.2, 0.8), 28)]), A, "night",
     [(2, "TYLER", "I'm out!"), (5, "EMMA", "Turn it off!"), (7, "WILLIAM", "I am trying! It will not cancel!"), (12, "SYSTEM", "Warning. Unknown data in the link."), (16, "JACK", "It is pulling us in!"),
      (20, "EMMA", "Hold on to something!"), (23, "WILLIAM", "Something is not holding on to me!")], after=a)

# 23. pulled through
GONE = (0, -900, 0)
A = {"William": Act(6.2, 4.5, So, "sneak").tilt(-9, 0.55).pose(0.6, "hang").fly(0.5, 2.6, 5.6, 5.0, 0.9).tilt(0.8, 1.35).fly(2.6, 3.4, 5.0, 5.5, 0.95).fly(3.4, 3.44, *GONE),
     "Emma": Act(3.2, 3.6, So, "sneak").tilt(-9, 0.45).pose(3.6, "hang").fly(3.5, 6.2, 4.4, 4.9, 0.9).tilt(3.8, 1.35).fly(6.2, 7.0, 5.0, 5.5, 0.95).fly(7.0, 7.04, *GONE).look(0.5, 3, 0.8),
     "Jack": Act(3.9, 4.4, So, "sneak").tilt(-9, 0.5).pose(1.0, "hang").fly(0.8, 2.4, 5.0, 5.3, 0.98).tilt(1.2, 1.4).fly(12.6, 13.4, 5.0, 5.5, 1.0).fly(13.4, 13.44, *GONE)}
def a():
    lab_night(4.0); glowk(LB["ring_glow"], 0, 20); glowk(LB["ring_glow"], 14.3, 20); glowk(LB["ring_glow"], 15.5, 0.3); glowk(LB["ring_glow"], 18, 0.3)
    P = LB["portal"]; ec.portal_swirl(P, ST.f0, ST.f1); at(P, "scale", 0, (1, 1, 1)); at(P, "scale", 14.3, (1, 1, 1)); at(P, "scale", 15.2, (0, 0, 0)); glowk(P, 0, 4); glowk(P, 13.4, 4); glowk(P, 13.6, 30); glowk(P, 15.2, 0)
    L = LB["portal_light"]
    for t, e in ((0, 500), (13.4, 500), (13.6, 5000), (15.3, 0), (18, 0)): L.data.energy = e; L.data.keyframe_insert("energy", frame=ST.fr(t))
    at(LB["spin"], "rotation_euler", 0, (0, 260, 0)); at(LB["spin"], "rotation_euler", 14.3, (0, 420, 0)); at(LB["spin"], "rotation_euler", 18, (0, 424, 0))
    for m_ in LB["monitors"]: glowk(m_, 14.3, 4.0); glowk(m_, 15.4, 0.3)
    for g in LB["glitch"]: keyv(g, "scale", ST.fr(15.2), (0, 0, 0))
    glowk(LB["button"], 0, 25); glowk(LB["button"], 15.2, 25); glowk(LB["button"], 15.4, 1)
shot("sucked", 18, "LAB", cut([(0, (7.8, 2.2, 1.0), (4.9, 4.6, 1.0), 26), (7.2, (7.6, 2.0, 1.0), (4.9, 4.8, 1.0), 26), None, (7.23, (2.6, 1.5, 1.0), (4.9, 3.9, 0.6), 30), (12.5, (2.9, 1.7, 0.9), (5.0, 4.2, 0.7), 30), None,
                              (12.53, (2.2, 1.0, 1.4), (5.0, 5.4, 1.4), 24), (18, (2.0, 0.8, 1.4), (5.0, 5.4, 1.4), 24)]), A, "night",
     [(1, "WILLIAM", "Aaaah!"), (5, "EMMA", "Jack!"), (8, "JACK", "Emma! William!"), (11, "JACK", "My mom is going to be so mad!")], after=a)

# 24. the data tunnel: three kids fall in, three gims fall out
ZH = lambda t: 390 - 9.0 * t                                    # where the kids are along the fall
A = {}
for i, (h, g) in enumerate((("Jack", "JackGim"), ("William", "WilliamGim"), ("Emma", "EmmaGim"))):
    ox, oy = ((0, 0.3), (1.3, -0.5), (-1.3, -0.4))[i]
    a_ = Act(ox, oy, So, "fall", z=ZH(0)).tumble(0.5 + 0.2 * i); a_.fly(0, 17.5, ox, oy, ZH(17.5)).fly(17.5, 17.54, *GONE); A[h] = a_
    b_ = Act(GONE[0], GONE[1], So, "fall", z=0); b_.fly(17.5, 17.54, ox, oy, ZH(17.54) + 0.4).fly(17.54, 40, ox * 0.8, oy, ZH(40) + 0.4).tilt(17.5, 0.5, 0.3 * (i - 1)).tilt(26, -0.2).tilt(34, 0.9); A[g] = b_
FL = gs.point(SETS["TUNNEL"][0], (0, -1.5, 0), 0, (0.6, 0.95, 1.0), 1.0, "Flash")
KEYL = gs.point(SETS["TUNNEL"][0], (0, -4, 0), 0, (1, 1, 1), 2.0, "FallKey")
def a():
    for t in range(0, 41): keyv(FL, "location", ST.fr(t), (0, -1.5, ZH(t) + 0.5)); keyv(KEYL, "location", ST.fr(t), (0.5, -5, ZH(t) + 2))
    for t, e in ((0, 0), (16.5, 0), (17.5, 60000), (18.6, 0), (40, 0)): FL.data.energy = e; FL.data.keyframe_insert("energy", frame=ST.fr(t))
    lights([KEYL], 600); ec.expo(S, ST.f0, ST.f1, -0.8)      # the tunnel was far too bright
ST.cam_linear = True
def tcam(t, dx, dy, dz, lens=28): return (t, (dx, dy, ZH(t) + dz), (0, 0, ZH(t) + 0.5), lens)
shot("tunnel", 40, "TUNNEL", cut([tcam(0, 0.5, -6, 3.5), tcam(11.5, -1, -5.5, 1.5), None, tcam(11.53, 0.6, -4.6, 0.9, 32), tcam(17.3, 0.9, -4.4, 0.9, 32), None, tcam(17.33, 0, -5, 0.8), tcam(28.5, 0.6, -4.2, 0.5, 32), None,
                                 tcam(28.53, -0.6, -3.8, 0.7, 35), tcam(34.5, -0.4, -3.6, 0.7, 35), None, tcam(34.53, 0, -4.5, 5.0, 24), tcam(40, 0, -3.0, 6.0, 24)]), A, "void",
     [(1, "JACK", "Aaaaah!"), (4, "WILLIAM", "We are accelerating at nine point eight meters per second squared!"), (9, "EMMA", "Not helping!"), (12, "JACK", "Why is my hand turning into pixels?"),
      (19, "WILLIAM", "Jack. You are round."), (21, "JACK", "You are round!"), (24, "EMMA", "We do not have arms. Why do we not have arms?"), (29, "JACK", "Okay. This is kind of awesome."), (33, "EMMA", "Jack!"), (35, "WILLIAM", "Ground! Ground, ground, ground!")],
     who_after=(17.5, dict(JACK="JackGim", WILLIAM="WilliamGim", EMMA="EmmaGim")), after=a)
# the voices move to the gim bodies after the swap

ST.cam_linear = False
# 25. landing backstage; closing time in Gimtopia; hand-off to episode 2
LOWC = [gc.prim("cube", (0.3, 0.26, 0.19), (-1.5 + i * 0.62, 7.0, 0.19), gs.MAT["wood"], SETS["BACK"][0], bevel=0.02, rot=(0, 0, 0.07 * math.sin(i * 2))) for i in range(6)]
A = {"JackGim": Act(0.1, 1.3, N, "fall", z=16).fly(0, 1.6, 0.1, 1.3, 2.4).fly(1.6, 2.6, 0.2, 3.6, 0).hop(2.6, 0.35).go(22.8, 25.2, -0.3, 6.4, "run").pose(2.7, "stand").pose(25.3, "peek").tilt(1.6, 0.8).tilt(2.7, 0).look(11, 13.5, 0.8),
     "WilliamGim": Act(0.95, 1.4, N, "fall", z=18).fly(0, 2.0, 0.95, 1.4, 1.2).fly(2.0, 2.9, 1.5, 3.9, 0).hop(2.9, 0.3).pose(3.0, "stand").go(23.2, 25.6, 0.5, 6.4, "run").pose(25.7, "peek").tilt(2.0, -0.7).tilt(3.0, 0).face(8, W_ * 0.9).face(13.6, N),
     "EmmaGim": Act(-0.95, 1.5, N, "fall", z=20).fly(0, 2.4, -0.95, 1.5, 1.2).fly(2.4, 3.3, -1.0, 3.8, 0).hop(3.3, 0.3).pose(3.4, "stand").go(23.0, 25.4, -1.1, 6.4, "run").pose(25.5, "peek").tilt(2.4, 0.6, 0.5).tilt(3.4, 0).face(11, E * 0.2).face(13.6, N)}
random.seed(5)
for i, n in enumerate(EXN + NMN):                               # everybody heads home past the loading dock
    t0 = 12.0 + (i * 0.37) % 9.0 + 0.2 * (i % 3); y = 10.5 + (i % 5) * 0.8; sp = 1.2 + 0.12 * (i % 4)
    A[n] = Act(-15 - (i % 7), y, E).go(t0, t0 + 46 / sp, 31, y + 0.4 * math.sin(i), "walk")
    if i % 6 == 0: A[n].hop(t0 + 9, 0.25).hop(t0 + 10, 0.25)
def a():
    lights(BK["lights"][:4], 9000); lights(BK["lights"][4:], 6000)
shot("landing", 38, "BACK", cut([(0, (4.5, 9.5, 1.2), (0.2, 3.0, 2.0), 26), (3.6, (4.0, 9.0, 0.9), (0.2, 3.4, 0.6), 26), None, (3.63, (0.3, 6.3, 0.5), (0.2, 3.7, 0.42), 35), (13.8, (0.5, 6.4, 0.5), (0.2, 3.7, 0.42), 35), None,
                                (13.83, (0.2, 1.0, 3.4), (0, 12, 1.5), 24), (22.5, (0.2, 0.2, 3.6), (0, 12, 1.2), 24), None, (22.53, (-6, 17.5, 2.2), (-0.3, 6.6, 0.5), 30), (28, (-4, 16, 1.6), (-0.3, 6.6, 0.45), 30), None,
                                (28.03, (-0.3, 9.4, 0.42), (-0.3, 6.4, 0.4), 45), (38, (-0.3, 8.7, 0.42), (-0.3, 6.4, 0.4), 45)]), A, "backstage",
     [(4, "JACK", "Ow. Everything hurts. Do I still have an everything?"), (8, "WILLIAM", "We appear to be gims."), (11, "EMMA", "Where are we?"), (14, "PA", "Last game closed. All gims, clock out. Have a good night, Gimtopia."),
      (23, "JACK", "Hide!"), (29, "EMMA", "They are real. They are all real."), (32, "WILLIAM", "And they are going home."), (35, "JACK", "Where is home?")], who=dict(JACK="JackGim", WILLIAM="WilliamGim", EMMA="EmmaGim"), after=a)

assert sum(s[1] for s in SHOTS) == 540, sum(s[1] for s in SHOTS)
ST.finish()
json.dump(dict(shots=SHOTS, vo=VO), open(os.path.join(os.path.dirname(os.path.abspath(OUT)), "ep1_cues.json"), "w"), indent=1)
MIX = os.path.join(HERE, "..", "ep1", "audio", "ep1_mix.wav")
if os.path.isfile(MIX):
    se = S.sequence_editor_create(); st_ = (se.strips if hasattr(se, "strips") else se.sequences).new_sound("Soundtrack+Voices", os.path.abspath(MIX), 1, 1); st_.sound.pack()
S.render.image_settings.file_format = "FFMPEG"; S.render.ffmpeg.format = "MPEG4"; S.render.ffmpeg.codec = "H264"; S.render.ffmpeg.audio_codec = "AAC"; S.render.filepath = "//gimkit_movie_ep1_"
S.frame_set(1)
S.sync_mode = "AUDIO_SYNC"
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(OUT), compress=True); print("SAVED", OUT, "frames", S.frame_end, "objects", len(bpy.data.objects))
