# Episode 8 "The Gauntlet": ch.15 Game Modes Part 1, ch.16 Part 2. Starts on hand-off 7->8, ends on 8->9.
import gk_sets3 as g3
import ep8_dld as dld
SET_LIST = [("BACK", gs.backstage, (0, 0, 0)), ("MODES", g3.modes, (300, 0, 0)), ("DLD", dld.emberwall, (600, 0, 0))]
GIMS = [gc.JACK_GIM, gc.WILL_GIM, gc.EMMA_GIM] + [g for g in gc.NAMED if g[0] in ("Sprocket", "CaptainFlag")] + [g for g in gc.NAMED2 if g[0] == "Glitch" or g[0].startswith("Fogged")]
PETS = ["dagon", "axolotl", "finx"]
S.render.resolution_x = 1920; S.render.resolution_y = 804; cam.data.sensor_fit = "HORIZONTAL"     # 2.39:1, the decision for all episodes
# ==== SHOTS
MD = SETS["MODES"][1]; BK = SETS["BACK"][1]
KG = ["JackGim", "WilliamGim", "EmmaGim"]; FG = ["Fogged1", "Fogged2", "Fogged3", "Fogged4"]
PF = [(p.location.x, p.location.y, p.location.z + 0.1) for p in MD["platforms"]]
def P0(a): return a.path[0][1]
def burst(setk, pos, t, col=(1.0, 0.5, 0.15), n=9, reach=1.4, dirn=(0, 1, 0), size=0.07, life=0.9, seed=1):
    R = SETS[setk][0]; r = random.Random(seed)
    for i in range(n):
        o = g3.prim("sphere", (size,) * 3, pos, g3.glow(col, 9), R, segs=8)
        d = Vector(dirn).normalized() * reach + Vector((r.uniform(-0.5, 0.5), r.uniform(-0.5, 0.5), r.uniform(-0.1, 0.6))) * reach * 0.6
        at(o, "location", t, pos); at(o, "location", t + life, tuple(Vector(pos) + d)); appear(o, t, t + life)
def throw(setk, a, b, t, life=0.6, col=(1, 1, 1)):
    """A snowball (or spark) flying from a to b in an arc, bursting on arrival."""
    R = SETS[setk][0]; o = g3.prim("sphere", (0.1,) * 3, a, g3.glow(col, 1.5), R, segs=10)
    mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, max(a[2], b[2]) + 0.8)
    at(o, "location", t, a); at(o, "location", t + life / 2, mid); at(o, "location", t + life, b); appear(o, t, t + life); burst(setk, b, t + life, col, 7, 0.5, (0, 0, 1), 0.05, 0.5, int(t * 10))
def END(): return (ST.f1 - ST.f0 + 1) / 24.0 - 0.05          # last moment of the current shot (effects must not leak into later shots)
def halo(setk, pos, t0, t1, col=(0.5, 1.0, 0.8), r=0.55):
    o = g3.prim("sphere", (r,) * 3, pos, g3.glow(col, 2.5), SETS[setk][0], segs=24); appear(o, t0, min(t1, END())); return o
def holo(setk, pos, steps, size=0.3, col=(0.4, 0.9, 1.0)):
    R = SETS[setk][0]
    for i, (t, s_) in enumerate(steps):
        o = g3.text(s_, pos, size, R, g3.glow(col, 3)); appear(o, t, steps[i + 1][0] - 0.01 if i + 1 < len(steps) else END())
def fogpix(setk, centre, t0, t1, n=12, spread=0.8, seed=4):
    R = SETS[setk][0]; r = random.Random(seed)
    for i in range(n):
        o = g3.prim("cube", (0.06,) * 3, (centre[0] + r.uniform(-spread, spread), centre[1] + r.uniform(-spread, spread), centre[2] + r.uniform(-0.2, spread)), g3.glow((0.6, 0.15, 0.9), 6), R); appear(o, t0, min(t1, END()))
def back(core=False, t_core=0):
    lights(BK["lights"], 1300) if "lights" in BK else None
    if core: halo("BACK", CORE_LIGHT, t_core, 999, (0.4, 0.95, 1.0), 2.2)
def modes(): lights(MD["lights"], 1200)
CORE_LIGHT = (-9, 37.5, 12.5)                                  # the core's glow: at the top of the loading-bar stairs, beside the hoisted island (not inside it)
def stairs(t0):                                                 # the stairs of loading bars episode 9 opens on; they light up with the core
    R = SETS["BACK"][0]
    for k in range(14): o = g3.prim("cube", (0.8, 0.3, 0.05), (-9, 24.5 + 0.8 * k, 0.25 + 0.7 * k), g3.glow((0.3, 0.95, 0.6), 3), R); appear(o, t0 + 0.08 * k, END())
L0 = tuple(MD["lava"].location)                                 # lava rest level
def lava(t, rise): at(MD["lava"], "location", t, (L0[0], L0[1], L0[2] + rise))
def pets(A, F, D, X, pose="sit"):
    """Pets at explicit (x, y[, z]) spots, clear of the kids."""
    for n, p in (("Finx", F), ("Dagon", D), ("Axolotl", X)): A[n] = Act(p[0], p[1], N, pose, z=p[2] if len(p) > 2 else 0.0)
def cov(A, segs):
    """Camera keys from a list of holds: (t0, t1, subject, cam, lens[, target height]).
    subject: actor name, list of names (their centre), or a fixed (x, y, z) point.
    cam: ("p", x, y, z) = fixed camera position (pans with a moving subject), or (compass angle, distance, height) = offset from the subject (travels with it)."""
    keys = []
    for i, sg in enumerate(segs):
        t0, t1, subj, cam_, lens = sg[:5]; tz = sg[5] if len(sg) > 5 else 0.6; fixed = isinstance(subj, tuple)
        def ctr(t):
            if fixed: return Vector(subj)
            ps = [A[n].pos(t) for n in ([subj] if isinstance(subj, str) else subj)]; return sum(ps, Vector()) / len(ps) + Vector((0, 0, tz))
        def cp(c):
            if cam_[0] == "p": return Vector(cam_[1:4])
            a_, d_, h_ = cam_; return Vector((c.x + math.cos(a_) * d_, c.y + math.sin(a_) * d_, c.z - (0 if fixed else tz) + h_))
        a = t0 + (0.03 if i else 0.0); c0 = ctr(a); moving = any((ctr(a + (t1 - a) * q) - c0).length > 0.3 for q in (0.25, 0.5, 0.75, 1.0))
        n_ = max(1, int((t1 - a) / 0.5)) if moving else 1
        if i: keys.append(None)
        for j in range(n_ + 1):
            t = a + (t1 - a) * j / n_; c = ctr(t); p = cp(c)
            if not moving and j == 1: p = p + (c - p) * 0.05      # a slow push-in keeps a still hold alive
            keys.append((t, tuple(p), tuple(c), lens))
    return cut(keys)
def cscene(name, secs, setk, look, A, lines, segs, after=None):
    """A scene whose every camera hold is written out (see cov). The holds are used exactly as written."""
    if ONLY and name not in ONLY: return shot(name, secs, setk, [], A, look, lines, after=after)
    separate(name, A); ST.O = Vector(ORG[setk]); ST.resolve(name, A, secs)      # frame where people really end up
    ST.cam_linear = True
    try: scene(name, secs, setk, look, A, lines, keys=cov(A, segs), after=after)
    finally: ST.cam_linear = False
    _built(name, setk, A)
KS = KG + ["Sprocket"]
SHOTSET = []                                                    # (shot, set key, f0, f1, mode-map centre x or None) for every shot built
def _built(name, setk, A):
    if not ST.shots or ST.shots[-1][0] != name: return
    zx = None
    if setk == "MODES":                                         # the four mode maps share one set, 30 m apart: keep only the one this shot is on
        xs = [a.path[0][1].x for a in A.values()]; mx = sum(xs) / len(xs); zx = min((0, 30, 60, 90), key=lambda c: abs(c - mx))
    SHOTSET.append((name, setk, ST.shots[-1][1], ST.shots[-1][2], zx))
def isolate_sets():
    """Per-shot hide_render: only the shot's own set (and, on MODES, only its own mode map) renders, so no set shows in another's shots."""
    roots = {k: SETS[k][0] for k in SETS}; desc = {}
    for k, R in roots.items():
        out = []; st = list(R.children)
        while st: o = st.pop(); out.append(o); st.extend(o.children)
        desc[k] = out
    n = 0
    for k, objs in desc.items():
        for o in objs:
            lx = (o.matrix_world.translation - roots[k].location).x if k == "MODES" else 0.0
            prev = None
            for name, sk, f0, f1, zx in SHOTSET:
                hide = sk != k or (zx is not None and abs(lx - zx) > 15.0)
                if hide != prev:
                    o.hide_render = hide; o.keyframe_insert("hide_render", frame=f0); o.hide_viewport = hide; o.keyframe_insert("hide_viewport", frame=f0); prev = hide; n += 1
    print("isolate_sets", len(SHOTSET), "shots", n, "keys", flush=True)

# =================================================================== CHAPTER 15: GAME MODES, PART 1
# 1. backstage: where Cog is (hand-off 7->8 held)
A = stand({"JackGim": (0, 14, So), "WilliamGim": (1.2, 14, So), "EmmaGim": (-1.2, 14, So), "Sprocket": (3, 13.6, W_ + 0.5)})
A.update({"Finx": Act(-2.2, 14.2, So, "sit"), "Axolotl": Act(2.1, 15.1, So, "sit"), "Dagon": Act(-0.6, 15.2, So, "sit")})
for n in KG: A[n].face(1, E - 0.3)
cscene("cog_where", 18, "BACK", "backstage", A, [(0.6, "SPROCKET", "Q says the fog took the game modes. All of them, between here and the core."), (6.6, "SPROCKET", "And a black gim with cracks runs them. That is Cog."),
       (11.6, "EMMA", "So we go through the games."), (14.0, "WILLIAM", "Games. Finally, something Jack is good at.")],
       [(0, 5.5, ["JackGim", "Sprocket"], ("p", 1.4, 9.8, 1.2), 30), (5.5, 13.0, "Sprocket", ("p", 0.9, 10.9, 0.9), 50), (13.0, 18, KG, ("p", 3.3, 10.6, 1.0), 40)], after=back)
# 2. into the mode portal
A = trio(0, 12, N, dx=1.2); A["Sprocket"] = Act(2.4, 12, N); pets(A, (-1.0, 11.0), (0.2, 10.5), (1.0, 11.0), "stand")
group_go(A, KG, 3, 9, 0, 17.6, "walk", 1.2, along="y"); A["Sprocket"].go(3.4, 9.4, 2.5, 17.3, "walk")
for n, x, y in (("Finx", -1.0, 16.3), ("Dagon", 0.2, 15.8), ("Axolotl", 1.0, 16.3)): A[n].go(3.6, 9.6, x, y, "walk")
def a(): back(); halo("BACK", (0, 18.2, 1.0), 0, 999, (0.6, 0.35, 0.95), 1.2)
cscene("mode_portal", 14, "BACK", "backstage", A, [(1.0, "SPROCKET", "Mode portal. Hold your breath. It tickles.")],
       [(0, 3.0, KS, ("p", 4.2, 16.5, 1.5), 32), (3.0, 9.5, KG, ("p", -4.6, 16.4, 1.4), 30), (9.5, 14, (0, 18.0, 0.9), ("p", 0.5, 11.0, 1.6), 35)], after=a)
# 3. Tag Zone
def tag_start():
    A = trio(0, 1.3, N, dx=1.2); A["Sprocket"] = Act(2.5, 1.1, N); pets(A, (-2.3, 0.9), (0.6, 0.35), (3.5, 0.8), "stand")
    return A
A = tag_start()
for i, n in enumerate(FG): A[n] = Act(-4.5 + 3 * i, 12.8, So).look(2, 20, 0, 0)
def a(): modes(); holo("MODES", (0, 13.9, 3.2), [(0, "DON'T GET TAGGED"), (10, "TAGGED = GREY")])
cscene("tag_intro", 20, "MODES", "game", A, [(1.0, "WILLIAM", "Tag Zone. Four of them. Four of us, plus pets."), (5.6, "SPROCKET", "If they tag you, you go grey. Like Cog."),
       (10.4, "JACK", "Then we do not get tagged. I have played this a thousand times."), (15.6, "EMMA", "Not like this, you have not.")],
       [(0, 1.0, (0, 12.8, 1.4), ("p", 0, 5.2, 2.2), 28), (1.0, 5.3, KS, (pi / 2 + 0.25, 5.6, 2.1), 32), (5.3, 10.4, "Sprocket", (pi / 2 - 0.35, 3.6, 2.4), 50),
        (10.4, 15.4, "JackGim", (pi / 2 + 0.3, 3.6, 2.4), 50), (15.4, 20, "EmmaGim", (pi / 2 + 0.45, 3.6, 2.4), 50)], after=a)
# 4. the chase
A = tag_start()
A["Fogged1"] = Act(-4.5, 12.8, So).go(1, 6, -1.4, 4, "run").go(6, 11, 4, 8, "run").go(11, 18, -3, 3, "run")
A["Fogged2"] = Act(-1.5, 12.8, So).go(1.4, 7, 1.4, 4.4, "run").go(7, 13, -4, 9, "run")
A["Fogged3"] = Act(1.5, 12.8, So).go(2, 9, 5, 2.5, "run").go(9, 16, 0, 9, "run"); A["Fogged4"] = Act(4.5, 12.8, So).go(2.4, 10, -5, 6, "run")
A["EmmaGim"].go(1.6, 6, -5, 6, "run").go(6, 11, -2, 11, "run").go(11, 17, 5.5, 5, "run"); A["Finx"].go(1.6, 6, -5.6, 7, "run").go(6, 11, -2.6, 12, "run").go(11, 17, 5.9, 2.6, "run")
A["JackGim"].go(2, 7, 4.5, 6, "run").go(7, 12, 1, 12, "run").go(12, 18, -3, 5, "run"); A["Dagon"].go(2, 7, 4.5, 5.2, "run").go(7, 12, 1, 11, "run").go(12, 18, -2.4, 2.6, "run")
A["WilliamGim"].go(2.4, 8, 5.5, 1.4, "run").go(8, 14, 5.5, 12.4, "run").go(15, 20, 2.0, 6.4, "run"); A["Axolotl"].go(2.4, 8, 6, 2.0, "walk")
A["Sprocket"].go(2, 12, -6, 1, "run").go(18.5, 24, -0.6, 3.4, "run")
def a(): modes(); holo("MODES", (0, 13.9, 3.2), [(0, "TAGGED = GREY")])
cscene("tag_run", 26, "MODES", "game", A, [(1.6, "EMMA", "Scatter!"), (6.4, "JACK", "Too slow! Too slow!"), (11.4, "WILLIAM", "Corners are traps! Stay in the open!"), (16.0, "SPROCKET", "Watch your left, Emma!"),
       (21.0, "EMMA", "We cannot run forever!")],
       [(0, 2.4, (0, 6, 0.5), ("p", 8.5, 14.5, 4.0), 26), (2.4, 6.2, "EmmaGim", (pi / 2 + 0.3, 5.5, 3.0), 35), (6.2, 11.2, "JackGim", (pi / 2 - 0.2, 5.5, 3.0), 35),
        (11.2, 15.8, "WilliamGim", (pi / 2 + 0.2, 5.5, 3.0), 35), (15.8, 20.8, "Sprocket", (pi - 0.6, 3.8, 1.5), 45), (20.8, 23.5, "EmmaGim", (-0.5, 4.0, 1.6), 45),
        (23.5, 26, (0, 6.5, 0.4), ("p", -9.5, -2.5, 5.5), 26)], after=a)
# 5. Captain Flag's trick: sprint, turn, and the chasers run past (played in the open lane of the maze)
A = {"EmmaGim": Act(5.5, 5, W_), "JackGim": Act(-3, 5, E), "WilliamGim": Act(2.0, 6.4, So), "Sprocket": Act(-0.6, 3.4, N)}
A["Fogged1"] = Act(1, 5, E).go(0.5, 3, 4.6, 5, "run").go(3, 3.8, 5.2, 5, "run").tilt(3.8, 0.7).tilt(4.4, 0.0)
A["Fogged2"] = Act(-1, 5, W_).go(0.5, 3, -2.3, 5, "run").go(3, 3.8, -2.8, 5, "run").tilt(3.8, 0.7).tilt(4.4, 0.0)
A["EmmaGim"].go(2.6, 3.4, 5.5, 3.4, "run").face(3.6, W_); A["JackGim"].go(2.6, 3.4, -3, 3.4, "run").face(3.6, E)
A["Fogged1"].go(9, 11, 3.0, 5.0, "walk").pose(11, "stand").go(12, 13, 1.3, 5.0, "run"); A["Fogged2"].go(9, 11, -1.0, 5.0, "walk").pose(11, "stand").go(12, 13, 0.7, 5.0, "run")
A["Fogged3"] = Act(-5.6, 12.9, So); A["Fogged4"] = Act(4.4, 12.8, So)
pets(A, (5.9, 2.6), (-2.4, 2.6), (0.4, 3.3), "stand")
def a(): modes(); holo("MODES", (0, 13.9, 3.2), [(0, "TAGGED = GREY")]); burst("MODES", (1.0, 5.0, 0.5), 13.0, (0.7, 0.7, 0.75), 10, 0.8, (0, 0, 1), 0.06, 0.8, 5)
cscene("tag_trick", 22, "MODES", "game", A, [(0.6, "JACK", "Emma! Sprint, turn! Like Flag said!"), (4.4, "EMMA", "It worked! They ran right past!"), (8.6, "WILLIAM", "And now they are facing each other..."),
       (13.6, "JACK", "Bonk!"), (16.4, "SPROCKET", "Captain Flag would be so proud.")],
       [(0, 2.4, "JackGim", ("p", 0.2, 6.7, 1.1), 45), (2.4, 4.5, (1.2, 4.8, 0.5), ("p", 1.2, -3.5, 4.2), 30), (4.5, 8.4, "EmmaGim", ("p", 2.4, 4.7, 1.1), 45),
        (8.4, 10.2, "WilliamGim", ("p", 3.4, 3.1, 1.0), 50), (10.2, 13.4, (1.0, 5.0, 0.4), ("p", 1.0, 9.5, 3.2), 35), (13.4, 16.2, (-1, 4.6, 0.5), ("p", -1, -3, 4.0), 30),
        (16.2, 22, "Sprocket", ("p", -2.1, 6.5, 1.1), 50)], after=a)
# 6. Tag Zone cleared
A = trio(0, 5, N, dx=1.2); A["Sprocket"] = Act(2.4, 5.0, N); pets(A, (-1.0, 4.0), (0.2, 3.5), (1.0, 4.0))
for i, n in enumerate(FG): A[n] = Act(-4.5 + 3 * i, 12.8, So, "scared")
for n in KG: A[n].hop(1.0, 0.3)
def a(): modes(); holo("MODES", (0, 13.9, 3.2), [(0, "TAG ZONE CLEAR")], 0.4, (0.5, 1.0, 0.6))
cscene("tag_win", 16, "MODES", "game", A, [(1.6, "WILLIAM", "Tag Zone, clear!"), (4.4, "JACK", "Told you. A thousand times."), (8.6, "EMMA", "You almost got tagged twice."), (11.8, "JACK", "Almost does not count.")],
       [(0, 1.4, (0, 12.8, 1.6), ("p", 0, 6.6, 1.8), 26), (1.4, 4.2, KS, ("p", 1.6, 10.2, 2.6), 32), (4.2, 8.4, "JackGim", (pi / 2 - 0.4, 3.4, 1.2), 50),
        (8.4, 11.6, "EmmaGim", (pi / 2 + 0.4, 3.4, 1.2), 50), (11.6, 16, KG, (pi / 2 + 0.1, 4.6, 1.5), 40)], after=a)
# 7. first snap (in the open lane, clear of the maze walls)
A = stand({"JackGim": (0.9, 5.6, W_), "WilliamGim": (-0.9, 5.6, E), "EmmaGim": (0, 4.4, N), "Sprocket": (2.5, 4.6, W_)}); pets(A, (-1.5, 3.6), (0.9, 3.4), (-0.3, 3.3))
A["WilliamGim"].pose(9, "point"); A["JackGim"].pose(12, "point")
cscene("snap1", 20, "MODES", "game", A, [(0.6, "WILLIAM", "Next time we plan first. I have a system for these."), (4.6, "JACK", "Your system is too slow. Games are about feel."),
       (9.0, "WILLIAM", "Your feel almost got Emma tagged!"), (12.4, "JACK", "My feel got us through!"), (15.6, "SPROCKET", "Flag Field next. Please be friends in Flag Field.")],
       [(0, 4.4, "WilliamGim", ("p", 1.7, 7.9, 1.3), 45), (4.4, 8.8, "JackGim", ("p", -1.7, 7.9, 1.3), 45), (8.8, 12.1, "WilliamGim", ("p", 1.5, 7.4, 1.1), 47),
        (12.1, 13.7, "JackGim", ("p", -1.5, 7.4, 1.1), 47), (13.7, 20, ["JackGim", "WilliamGim", "EmmaGim", "Sprocket"], ("p", 0.8, 9.6, 2.8), 35)], after=modes)
# 8. Flag Field (the team stands in front of the home base, not on its flagpole)
def flag_start(pose="sit"):
    A = trio(30, 4.2, N, dx=1.2); A["Sprocket"] = Act(32.5, 4.0, N); pets(A, (28.0, 3.5), (30.5, 3.1), (33.4, 3.3), pose)
    return A
A = flag_start()
for i, n in enumerate(FG): A[n] = Act(26.4 + 2.4 * i, 11.2, So)
def a(): modes(); holo("MODES", (30, 13.9, 3.2), [(0, "TAKE THEIR FLAG HOME"), (12, "3 MINUTES")])
cscene("flag_intro", 20, "MODES", "game", A, [(1.0, "SPROCKET", "Flag Field. Their flag, our base. That is the whole game."), (6.0, "WILLIAM", "Four guards. We need a distraction and a runner."),
       (10.6, "EMMA", "Finx and I run."), (13.0, "JACK", "Dagon and I distract. We are great at distracting."), (16.6, "WILLIAM", "That I believe.")],
       [(0, 1.0, (30, 11.8, 1.2), ("p", 30, 6.5, 1.6), 28), (1.0, 5.0, KS, ("p", 31.4, 9.6, 2.4), 32), (5.0, 8.7, "Sprocket", (pi / 2 - 0.4, 3.4, 1.1), 50),
        (8.7, 11.7, "WilliamGim", (pi / 2 - 0.3, 3.4, 1.1), 50), (11.7, 12.9, "EmmaGim", (pi / 2 + 0.4, 3.4, 1.1), 50), (12.9, 17.3, "JackGim", (pi / 2 + 0.25, 3.4, 1.1), 50),
        (17.3, 20, KS, ("p", 29.0, 9.4, 2.2), 35)], after=a)
# 9. the flag run
A = flag_start("stand")
for i, n in enumerate(FG): A[n] = Act(26.4 + 2.4 * i, 11.2, So)
A["JackGim"].go(2, 8, 24.4, 9.0, "run").hop(8.2, 0.4).go(9, 14, 25, 5, "run"); A["Dagon"].pose(2, "fly").go(2, 8, 25, 9.6, "fly", z=1.4).go(9, 14, 25.4, 5.4, "fly", z=1.2)
for i, n in enumerate(FG[:3]): A[n].go(3.0 + 0.3 * i, 8, 25.4 + 0.9 * i, 10.3, "run").go(9.2, 14.5, 25.6 + 0.8 * i, 7.4 - 0.4 * i, "run")
A["EmmaGim"].go(9, 14, 35.4, 11.6, "run").go(14, 16, 31.0, 11.6, "run").pose(16.4, "cheer"); A["Finx"].go(9, 14, 36, 11, "run").go(14, 16, 31.8, 10.8, "run")
A["Fogged4"].face(20.5, W_).go(24, 28, 32.6, 11.4, "sneak")
def a():
    modes(); burst("MODES", (25, 9.6, 1.4), 8.0, seed=8, dirn=(0.4, 0.2, -0.3), n=8)
    f = MD["flags"]["enemy"]; at(f, "location", 0, tuple(FLAG0)); at(f, "location", 16.2, tuple(FLAG0)); at(f, "location", 17, (31.45, 11.6, 1.5))
FLAG0 = tuple(MD["flags"]["enemy"].location)
cscene("flag_run", 28, "MODES", "game", A, [(1.0, "JACK", "Hey! Hey, grey guys! Over here!"), (5.6, "WILLIAM", "Three of them took the bait!"), (9.4, "EMMA", "Finx, now!"),
       (16.6, "EMMA", "Got it! I have the flag!"), (21.0, "WILLIAM", "The fourth one has seen you! Run!")],
       [(0, 2.0, KG, (pi / 2 + 0.3, 4.6, 1.4), 40), (2.0, 5.5, "JackGim", (2.4, 5.0, 2.2), 35), (5.5, 9.2, (26.5, 9.0, 0.5), ("p", 32.2, 3.0, 1.6), 35),
        (9.2, 13.0, "EmmaGim", (0.6, 5.5, 2.4), 35), (13.0, 16.4, "EmmaGim", ("p", 27.0, 12.6, 1.4), 35), (16.4, 20.8, "EmmaGim", ("p", 28.6, 9.4, 1.2), 45),
        (20.8, 23.6, "WilliamGim", (pi / 2 - 0.3, 3.4, 1.1), 50), (23.6, 28, ["EmmaGim", "Fogged4"], ("p", 32.3, 7.2, 1.5), 35)], after=a)
# 10. carrying the flag home
A = {"EmmaGim": Act(31.0, 11.6, So).go(0.5, 9, 30.6, 3.4, "run"), "Finx": Act(31.8, 10.8, So).go(0.5, 9, 31.5, 2.9, "run"),
     "Fogged4": Act(32.6, 11.4, W_).go(1, 6, 32.2, 8.8, "run").pose(6.4, "scared").go(7, 10, 34.5, 10, "walk"),
     "WilliamGim": Act(31.2, 4.2, N).go(2, 4, 32.0, 7.4, "run").face(9.5, So), "Axolotl": Act(33.4, 3.3, N), "JackGim": Act(25, 5, E), "Dagon": Act(25.4, 5.4, E, "fly", z=1.2),
     "Sprocket": Act(33.0, 4.2, N).face(7, W_)}
for i, n in enumerate(FG[:3]): A[n] = Act(25.6 + 0.8 * i, 7.4 - 0.4 * i, So)
def a():
    modes(); halo("MODES", (32.1, 8.1, 0.6), 3.4, 8.4, (0.6, 0.5, 1.0), 0.42)
    f = MD["flags"]["enemy"]
    for k in range(19):
        t = 0.5 * k; p = A["EmmaGim"].pos(t); at(f, "location", t, (p.x + 0.45, p.y, 1.5))
cscene("flag_carry", 24, "MODES", "game", A, [(0.6, "EMMA", "Coming through!"), (3.0, "WILLIAM", "Shield up! Go past me!"), (7.6, "SPROCKET", "Home base! Home base!"),
       (12.0, "EMMA", "Did we... did we do it?"), (15.6, "WILLIAM", "We did it.")],
       [(0, 2.8, "EmmaGim", ("p", 30.0, 7.5, 1.1), 40), (2.8, 7.4, (32.1, 8.0, 0.6), ("p", 36.4, 7.4, 1.5), 35), (7.4, 11.8, (31.8, 3.8, 0.55), ("p", 32.2, -0.6, 1.4), 35),
        (11.8, 15.4, "EmmaGim", ("p", 31.6, 0.2, 1.0), 50), (15.4, 19.4, "WilliamGim", ("p", 31.2, 4.9, 1.5), 40), (19.4, 24, (31, 5, 0.5), ("p", 31, -4, 3.8), 28)], after=a)
# 11. capture: the enemy flag goes up on the home pole, under the home flag
def base_pets(A): pets(A, (28.2, 2.4), (30.9, 1.9, 0.12), (32.2, 1.7))
FLAG_HOME = (30.3, 1.5, 1.1)
A = trio(30, 3.2, N, dx=1.2); A["Sprocket"] = Act(32.6, 3.0, W_); base_pets(A)
for i, n in enumerate(FG): A[n] = Act(26.4 + 2.4 * i, 11.2, So, "scared")
for n in KG: A[n].hop(0.8 + 0.2 * KG.index(n), 0.35)
def a(): modes(); holo("MODES", (30, 13.9, 3.2), [(0, "FLAG FIELD CLEAR")], 0.4, (0.5, 1.0, 0.6)); at(MD["flags"]["enemy"], "location", 0, FLAG_HOME)
cscene("flag_win", 18, "MODES", "game", A, [(0.6, "SPROCKET", "Flag Field clear!"), (4.0, "EMMA", "Finx! Best partner ever!"), (8.0, "JACK", "Thanks to my distraction."), (11.4, "WILLIAM", "And my shield. And Emma. Mostly Emma.")],
       [(0, 2.2, KS, ("p", 31.0, 8.4, 2.0), 32), (2.2, 3.8, (30, 11.5, 1.3), ("p", 30, 6.2, 1.5), 28), (3.8, 7.8, "EmmaGim", (pi / 2 + 0.4, 3.4, 1.1), 50),
        (7.8, 11.2, "JackGim", (pi / 2 - 0.15, 3.4, 1.1), 50), (11.2, 15.2, "WilliamGim", (pi / 2 - 0.4, 3.4, 1.1), 50), (15.2, 18, KG, (pi / 2 + 0.2, 5.0, 1.6), 38)], after=a)
# 12. second snap
def base_group(jack=N, emma=N, will=N, spr=(32.1, 3.2, N)):
    A = stand({"JackGim": (30.7, 4.2, jack), "EmmaGim": (29.3, 4.2, emma), "WilliamGim": (30, 2.9, will), "Sprocket": spr}); base_pets(A); return A
A = base_group(W_, E, N, (32.1, 3.2, W_ + 0.4))
A["EmmaGim"].pose(6, "point").pose(10, "stand"); A["Sprocket"].go(14.3, 16.3, 30.0, 5.5, "walk").face(16.5, So)
cscene("snap2", 22, "MODES", "game", A, [(0.6, "JACK", "My distraction was the whole plan, you know."), (4.4, "EMMA", "Can you not make everything about you for one minute?"),
       (8.4, "JACK", "Where did that come from?"), (11.6, "EMMA", "The swamp. The bridge. The red button you will not talk about."), (15.6, "SPROCKET", "Hey. Hey. We are winning. Let us keep winning.")],
       [(0, 4.2, "JackGim", ("p", 28.3, 6.5, 1.3), 45), (4.2, 8.2, "EmmaGim", ("p", 31.7, 6.5, 1.3), 45), (8.2, 10.1, "JackGim", ("p", 28.6, 6.0, 1.1), 55),
        (10.1, 14.3, "EmmaGim", ("p", 31.4, 6.0, 1.1), 55), (14.3, 18.2, (30, 4.6, 0.6), ("p", 32.8, 0.0, 2.5), 35), (18.2, 22, "Sprocket", ("p", 32.4, 0.8, 2.2), 55)], after=modes)
# 13. Glitch appears
A = base_group()
A["Glitch"] = Act(30, 14, So, z=0).go(1, 6, 30, 9.5, "sneak")
A["Sprocket"].go(7, 9, 31.4, 5.6, "run").pose(9.2, "scared")
def a(): modes(); fogpix("MODES", (30, 9.5, 0.6), 1, 999, 16, 1.0)
cscene("glitch_appears", 22, "MODES", "game", A, [(1.0, "WILLIAM", "Someone is coming through the fog."), (6.4, "SPROCKET", "Cog! Cog, it is me!"), (10.4, "GLITCH", "Brother. Not now. I am here for the button boy."),
       (15.0, "GLITCH", "Want to see a replay?"), (18.6, "JACK", "No. No, don't—")],
       [(0, 3.4, "WilliamGim", ("p", 30.0, 7.0, 2.4), 40, 0.7), (3.4, 6.2, "Glitch", (-pi / 2 + 0.5, 4.2, 1.0), 40), (6.2, 10.2, (30.8, 7.4, 0.6), ("p", 35.4, 6.6, 1.4), 35),
        (10.2, 15.4, "Glitch", (-pi / 2 - 0.45, 3.4, 0.9), 50), (15.4, 18.4, "Glitch", (-pi / 2 - 0.2, 2.4, 0.8), 60), (18.4, 22, "JackGim", ("p", 29.1, 7.2, 1.1), 50)], after=a)

# =================================================================== CHAPTER 16: GAME MODES, PART 2
# 14. the replay (the panel hangs above Glitch, who stays visible under it)
A = base_group(spr=(31.4, 5.6, N))
A["Glitch"] = Act(30, 9.5, So)
def a():
    modes(); fogpix("MODES", (30, 9.5, 0.6), 0, 999, 16, 1.0)
    R = SETS["MODES"][0]; pnl = g3.prim("cube", (2.4, 0.04, 1.3), (30, 7.0, 2.7), g3.glow((0.4, 0.9, 1.0), 0.8), R); appear(pnl, 1, 25.9)
    holo("MODES", (30, 6.94, 3.45), [(1.2, "REPLAY  -  SCHOOL LAB  11:58 PM"), (25.9, "")], 0.2, (0.01, 0.03, 0.25))
    holo("MODES", (30, 6.94, 1.95), [(6, "JACK BENSON  PRESSES BUTTON"), (12, "...AND PRESSES IT AGAIN"), (19, "DOOR OPENED"), (25.9, "")], 0.22, (1.0, 0.5, 0.5))
    btn = g3.prim("sphere", (0.3,) * 3, (30, 6.94, 2.7), g3.glow((1.0, 0.1, 0.1), 3), R, segs=16); appear(btn, 6, 25.9); glowk(btn, 6, 3); glowk(btn, 7, 14); glowk(btn, 8, 3); glowk(btn, 12, 3); glowk(btn, 13, 14); glowk(btn, 14, 3)
cscene("replay", 26, "MODES", "game", A, [(1.6, "GLITCH", "Your school. Your lab. Midnight. Look who walks in."), (7.6, "VIRUS", "One press. The door cracked open."), (13.4, "VIRUS", "Two presses. And I came through."),
       (19.6, "GLITCH", "Thank you, Jack."), (22.4, "JACK", "Turn it off.")],
       [(0, 7.4, (30, 7, 1.9), ("p", 32.3, 0.4, 2.0), 35), (7.4, 13.2, (30, 7, 2.6), ("p", 31.2, 1.0, 1.6), 35), (13.2, 19.4, "JackGim", ("p", 29.7, 6.6, 0.9), 50),
        (19.4, 22.2, "Glitch", ("p", 31.1, 7.5, 0.8), 35), (22.2, 26, "JackGim", ("p", 29.2, 6.0, 0.8), 45)], after=a)
# 15. they heard
A = base_group(N, E + 0.6, N, (31.4, 5.6, So))
A["Glitch"] = Act(30, 9.5, So).go(2, 6, 30, 14, "sneak"); A["JackGim"].face(6, W_ + 0.3)
def a(): modes(); fogpix("MODES", (30, 11, 0.6), 0, 6, 16, 1.0)
cscene("heard", 20, "MODES", "game", A, [(2.0, "EMMA", "You pressed it. On purpose. Twice."), (5.6, "WILLIAM", "You knew. At the council. You knew the whole time."), (9.6, "JACK", "I did not know it would do this!"),
       (13.4, "EMMA", "You could have told us. You told us it was a story."), (17.4, "JACK", "I was scared, okay?")],
       [(0, 1.8, "Glitch", (-pi / 2 - 0.4, 3.6, 1.0), 40), (1.8, 5.4, "EmmaGim", ("p", 30.2, 7.4, 1.3), 45), (5.4, 9.5, "WilliamGim", ("p", 30.0, 7.2, 2.4), 45, 0.7),
        (9.5, 13.2, "JackGim", ("p", 28.5, 6.9, 1.3), 50), (13.2, 17.4, "EmmaGim", ("p", 30.4, 7.0, 1.2), 55), (17.4, 20, "JackGim", ("p", 28.9, 6.2, 1.0), 45)], after=a)
# 16. Jack runs
A = base_group(N, E + 0.6, N, (31.4, 5.6, So)); del A["JackGim"]
A["JackGim"] = Act(30.7, 4.2, W_ + 0.3).go(2, 12, 37, 13.4, "run"); A["Dagon"].pose(3, "fly").go(3.4, 12.4, 36.4, 13.2, "fly", z=1.2)
A["EmmaGim"].go(4, 5, 29.9, 5.4, "walk").face(5.2, 0.9)
cscene("jack_runs", 18, "MODES", "game", A, [(1.0, "JACK", "Forget it. I will fix it myself."), (5.0, "EMMA", "Jack! Jack, wait!"), (9.4, "WILLIAM", "Let him go. He always does it alone anyway."),
       (13.6, "SPROCKET", "That way is Lava Climb.")],
       [(0, 4.8, "JackGim", ("p", 28.6, 6.6, 1.2), 45), (4.8, 9.2, "EmmaGim", ("p", 30.8, 8.7, 1.1), 50), (9.2, 13.4, "WilliamGim", ("p", 28.4, 5.9, 2.0), 50, 0.7),
        (13.4, 15.8, "Sprocket", ("p", 32.8, 2.4, 1.1), 50), (15.8, 18, (35, 10, 0.6), ("p", 29.0, -0.5, 3.2), 30)], after=modes)
# 17-19. Don't Look Down, summit 1 (Emberwall Ascent), alone. Staged side-on like the real mode (ep8_dld.py):
# energy pays for every jump (one each, two for a double jump), the climb reads left to right and up, the camera stays on the -y side.
DH = SETS["DLD"][1]; DPF = dld.PF; DPIT = tuple(DH["pit"].location)
def dpos(k, dx=0.0): return (DPF[k][0] + dx, 0.0, DPF[k][1])
def djump(a, t, x, z, h=0.55, d=0.55, dbl=False, y=0.0):
    """A real jump: crouch (the gim rig adds it 0.18 s before t), ballistic arc, landing squash; dbl = second jump in mid-air."""
    a.fly(t, t + d, x, y, z); a.hop(t, h, d)
    if dbl: a.hop(t + d * 0.42, h * 0.75, d * 0.58)
    return a
def dlock(A, secs):
    """The climb is scripted exactly (arcs, ledges): sample it densely so the floor-level collision pass leaves it alone."""
    for a in A.values(): a._dense = [a.pos_eased(k * 0.1) for k in range(int(secs / 0.1) + 4)]; a._dt = 0.1
def energy_tag(A, n, steps, t_end):
    """The energy number over a player's head (each kid has one all episode): one text per value, riding with the player."""
    R = SETS["DLD"][0]; a = A[n]
    for i, (t0, v) in enumerate(steps):
        t1 = steps[i + 1][0] - 0.01 if i + 1 < len(steps) else t_end
        o = g3.text("%d" % v, (0, 0, 0), 0.22, R, g3.glow((1.0, 0.9, 0.35) if v > 2 else (1.0, 0.35, 0.25), 3.0))
        t = t0
        while True:
            p = a.pos(t); at(o, "location", t, (p.x, p.y - 0.25, p.z + a.hop_z(t) + 1.25))
            if t >= t1: break
            t = min(t1, t + 0.125)
        appear(o, t0, t1)
    for k in range(int(t_end / 0.25) + 1):                     # the height meter marker rides with the player too
        t = k * 0.25; at(DH["meter"], "location", t, (-4.52, -0.25, max(0.0, a.pos(t).z + a.hop_z(t)) * 9.0 / 8.2))
def dlife(seed, t_end, rise0=0.0, rise1=0.0):
    """Embers spark up from the pit, purple fog voxels creep upward, the pit itself rises a little through the shot."""
    r = random.Random(seed)
    for o in DH["embers"]:
        x0, y0 = o.location.x, o.location.y; t0 = r.uniform(0, 3)
        while t0 < t_end:
            life_ = r.uniform(2.2, 4.0); z1 = dld.PIT_Z + r.uniform(4, 9)
            at(o, "location", t0, (x0, y0, dld.PIT_Z)); at(o, "location", min(t_end, t0 + life_), (x0 + r.uniform(-0.6, 0.6), y0, z1)); t0 += life_ + 0.04
    for o in DH["fog"]:
        p = o.location.copy(); at(o, "location", 0, tuple(p)); at(o, "location", t_end, (p.x + r.uniform(-0.4, 0.4), p.y, p.z + r.uniform(0.6, 1.8)))
        at(o, "rotation_euler", 0, (0, 0, 0)); at(o, "rotation_euler", t_end, (r.uniform(-2, 2), r.uniform(-2, 2), r.uniform(-2, 2)))
    at(DH["pit"], "location", 0, (DPIT[0], DPIT[1], DPIT[2] + rise0)); at(DH["pit"], "location", t_end, (DPIT[0], DPIT[1], DPIT[2] + rise1))
def dfocus(holds):
    """Depth of field on the close shots only: holds = [(t0, t1, focus distance, f-stop or None)]; switched off outside this shot."""
    c = bpy.data.objects["Camera"].data
    def k(f, on, dist=10.0, fs=2.8):
        c.dof.use_dof = on; c.dof.focus_distance = dist; c.dof.aperture_fstop = fs
        c.dof.keyframe_insert("use_dof", frame=f); c.dof.keyframe_insert("focus_distance", frame=f); c.dof.keyframe_insert("aperture_fstop", frame=f)
    k(ST.f0 - 1, False); k(ST.f1 + 1, False)
    for t0, t1, dist, fs in holds:
        k(ST.fr(t0), fs is not None, dist, fs or 2.8); k(ST.fr(t1), fs is not None, dist, fs or 2.8)
def dease(keys, n=10):
    """Each camera hold (a pair of keys between cuts) becomes a smooth ease-in / ease-out move, sampled so the exact keys are kept."""
    out = []; holds = []; cur = []
    for k in keys + [None]:
        if k is None: holds.append(cur); cur = []
        else: cur.append(k)
    for i, h in enumerate(holds):
        if i: out.append(None)
        for (t0, p0, q0, l0), (t1, p1, q1, l1) in zip(h, h[1:]):
            for j in range(n + (1 if (t1, p1) == (h[-1][0], h[-1][1]) else 0)):
                u = j / n; w = u * u * (3 - 2 * u); V = lambda a_, b_: tuple(a_[c] + (b_[c] - a_[c]) * w for c in range(3))
                out.append((t0 + (t1 - t0) * u, V(p0, p1), V(q0, q1), l0 + (l1 - l0) * w))
    return out
def dscene(name, secs, A, lines, keys, after):
    """Cameras used exactly as written (no auto-direction), eased within each hold."""
    if not (ONLY and name not in ONLY): dlock(A, secs)
    ST.cam_linear = True
    try: scene(name, secs, "DLD", "game", A, lines, keys=dease(keys), after=after)
    finally: ST.cam_linear = False
    _built(name, "DLD", A)

def dflap(windows, rate=3.4, amp=0.62, seed=3):
    """Local wing-flap cycle for Dagon (the pet rig has no flap): wing chain rotated about the body's forward axis, per frame, on top of
    the rig's keys, during the given flying windows [(t0, t1)]. The outer bones lag the inner ones (follow-through); downstroke is faster."""
    arm = bpy.data.objects["Dagon"]; ac = arm.animation_data.action; ph0 = random.Random(seed).uniform(0, 6.28)
    from mathutils import Quaternion
    for side, sg in (("L", 1.0), ("R", -1.0)):
        for j, (lag, k) in enumerate(((0.0, 1.0), (0.35, 0.7), (0.7, 0.5))):
            bn = "Wing_%s%d" % (side, j + 1); pb = arm.pose.bones[bn]; dp = 'pose.bones["%s"].rotation_quaternion' % bn
            fcs = [ac.fcurves.find(dp, index=i) for i in range(4)]
            if any(fc is None for fc in fcs): continue
            ax = (arm.data.bones[bn].matrix_local.to_3x3().inverted() @ Vector((1, 0, 0))).normalized()
            for f in range(ST.f0, ST.f1 + 1):
                t = (f - ST.f0) / 24.0; w = 0.0
                for a0, a1 in windows:
                    if a0 <= t <= a1: w = max(w, min(1.0, (t - a0) / 0.3, (a1 - t) / 0.3))
                if w <= 0: continue
                u = 2 * math.pi * rate * t + ph0 - lag * 2.0; c = math.sin(u); c = c if c > 0 else c * 1.25     # quicker, stronger downstroke
                q0 = Quaternion([fc.evaluate(f) for fc in fcs]); q = q0 @ Quaternion(ax, sg * amp * k * w * c)
                for i in range(4): fcs[i].keyframe_points.insert(f, q[i], options={"FAST"})
            for fc in fcs: fc.update()
def alive(a, t0, t1, seed, amp=1.0):
    """A local idle layer for dialogue holds: weight shifts (small pitch/roll changes) and brief eye-led glances every ~1 s, never in unison."""
    r = random.Random(seed); t = t0 + r.uniform(0.1, 0.5); busy = list(a.looks)
    while t < t1 - 0.4:
        a.tilt(t, r.uniform(-0.05, 0.09) * amp, r.uniform(-0.06, 0.06) * amp)
        g0 = t + r.uniform(0.1, 0.4); g1 = g0 + r.uniform(0.4, 0.8)
        if g1 < t1 and not any(l[0] - 0.2 < g1 and g0 < l[1] + 0.2 for l in busy): a.look(g0, g1, r.uniform(-0.35, 0.35) * amp, r.uniform(-0.12, 0.15) * amp)
        t += r.uniform(0.8, 1.3)
    a.tilt(t1, 0.0, 0.0)
# 17. the climb starts (Emberwall: the first five ledges; the Virus speaks from the fog)
A = {"JackGim": Act(DPF[0][0], 0, E, z=DPF[0][1]), "Dagon": Act(DPF[0][0] - 1.15, 0.35, E, "fly", z=DPF[0][1] + 0.45).go(1.4, 3.6, DPF[0][0] - 1.3, 0.4, "fly", z=DPF[0][1] + 0.6)}
J = A["JackGim"]
J.look(1.0, 2.6, 0, -0.45).tilt(1.1, 0.12).tilt(2.6, -0.1).look(2.8, 4.4, 0, 0.4).tilt(4.5, 0.0)   # leans over to look down at the pit, rocks back to look up the wall
djump(J, 5.0, *DPF[1]); djump(J, 6.9, *DPF[2]); djump(J, 8.6, *DPF[3]); djump(J, 10.2, *DPF[4], h=0.9, d=0.75, dbl=True)
J.pose(12.4, "startle").hop(12.42, 0.08, 0.25).tilt(12.5, -0.16).face(12.75, So + 0.5).look(13.0, 14.3, -0.5, 0.15).tilt(13.6, 0.0)
J.look(14.5, 15.9, 0.55, 0.25).face(15.6, So).tilt(16.3, 0.1, 0.05)                                   # searches the fog, then squares up to it
J.go(16.4, 16.85, DPF[4][0] + 0.18, -0.12, "walk").pose(16.6, "angry").tilt(17.6, 0.0).look(18.0, 19.0, 0.3, -0.2).pose(19.2, "stand").face(21.8, E)
djump(J, 23.4, *DPF[5])
D = A["Dagon"]                                                  # Dagon trails him up the wall with its own timing, never in his silhouette
for t, k in ((5.3, 1), (7.3, 2), (9.0, 3), (10.8, 4)): D.go(t, t + 0.9, DPF[k][0] - 1.1, 0.35, "fly", z=DPF[k][1] + 0.75 + 0.15 * (k % 2))
D.face(12.6, 0.4).go(12.0, 14.6, DPF[4][0] - 1.05, 0.5, "fly", z=DPF[4][1] + 0.55).face(15.6, -0.3).pose(16.7, "scared").go(17.0, 18.2, DPF[4][0] - 1.2, 0.45, "fly", z=DPF[4][1] + 0.6).pose(19.5, "fly")
D.go(23.8, 24.8, DPF[5][0] - 1.3, 0.35, "fly", z=DPF[5][1] + 1.2)
alive(D, 11.4, 23.0, 172, 0.8)
def a():
    dflap([(0, END())]); dlife(17, END(), 0.0, 0.35); energy_tag(A, "JackGim", [(0, 12), (5.0, 11), (6.9, 10), (8.6, 9), (10.2, 7), (23.4, 6)], END())
    fogpix("DLD", (DPF[4][0], 2.2, DPF[4][1] + 1.0), 12.2, 22.0, 14, 0.9, 7)
    dfocus([(0, 4.6, 6, None), (4.63, 11.4, 7.5, None), (11.43, 19.0, 3.6, 2.8), (19.03, 26, 6, None)])
X0, Z0 = DPF[0]; X4, Z4 = DPF[4]; X5, Z5 = DPF[5]
dscene("lava_climb", 26, A, [(1.0, "JACK", "Rising lava. Sure. Why not."), (6.6, "JACK", "One platform. Two. Easy."), (12.4, "VIRUS", "Alone at last."),
       (17.0, "JACK", "Go away."), (20.6, "VIRUS", "You are the only one who is not afraid of me. You let me in.")],
       cut([(0, (X0 + 0.3, -5.2, 0.75), (X0 + 0.3, 0, 0.75), 32), (2.6, (X0 + 0.5, -5.6, 0.55), (X0 + 0.5, 0, 0.6), 32),      # on him; follows his look up and cranes up the wall
            (4.6, (X0 + 1.6, -7.4, 1.6), (X0 + 1.8, 0, 1.6), 30), None,
            (4.63, (1.8, -7.4, 1.4), (1.8, 0, 1.25), 35), (11.4, (8.4, -7.4, 4.2), (8.4, 0, 4.05), 35), None,
            (11.43, (X4 - 1.3, -3.9, Z4 + 0.7), (X4 - 0.1, 0, Z4 + 0.5), 45), (19.0, (X4 - 1.1, -3.45, Z4 + 0.66), (X4 - 0.05, 0, Z4 + 0.5), 47), None,
            (19.03, (X4 + 0.4, -4.4, Z4 + 2.9), (X4 + 0.4, 0.4, Z4 - 0.4), 26), (26, (X5 - 0.1, -4.6, Z5 + 2.8), (X5 - 0.1, 0.4, Z5 - 0.4), 26)]), a)

# 18. the slip: a short jump, he hangs on the lip, drops, Dagon dives under him and lifts him onto the ledge
X6, Z6 = DPF[6]
A = {"JackGim": Act(X5, 0, E, z=Z5), "Dagon": Act(X5 - 1.3, 0.35, E, "fly", z=Z5 + 1.2)}
J = A["JackGim"]; D = A["Dagon"]
J.fly(0.6, 1.05, X6 - 1.34, 0, Z6 - 0.55).hop(0.6, 0.4, 0.45).pose(1.05, "scared").tilt(1.05, 0.3)      # too short: chest hits the lip, he clings
J.tilt(1.6, 0.2, 0.18).tilt(2.1, 0.3, -0.16).tilt(2.6, 0.22, 0.14).tilt(2.95, 0.3, -0.05)              # scrabbling, weight swinging
J.fly(3.15, 3.4, X6 - 1.34, -1.45, Z6 - 0.75).fly(3.4, 3.85, X6 - 1.34, -1.45, Z6 - 2.03).tilt(3.2, -0.3, 0.3).hop(3.55, 0.02, 0.3)   # loses the grip and drops; the hop ends on contact = landing squash
BACK = 0.92                                                     # measured per frame (ep8_check_ride.py): the top of Dagon under him (head and back) is 0.8 above its root in the fly pose
CARRY = [(3.85, (X6 - 1.24, -1.45, Z6 - 2.95)), (4.15, (X6 - 1.24, -1.45, Z6 - 3.25)),      # catch, then dips under the weight
         (5.1, (X6 - 1.24, -1.45, Z6 - 0.2)), (5.8, (X6 - 0.25, -0.2, Z6 - 0.15))]          # flaps up, carries him over the ledge (body stays above the planks)
D.go(1.2, 2.4, X6 - 2.4, 0.4, "fly", z=Z6 + 0.9).fly(2.6, 3.4, X6 - 2.5, -1.45, Z6 - 3.3).fly(3.4, 3.85, *CARRY[0][1])   # dives under him from the left
for (t0, p0), (t1, p1) in zip(CARRY, CARRY[1:]):
    D.fly(t0, t1, *p1); J.fly(t0, t1, p1[0] - 0.1, p1[1], p1[2] + BACK)
J.tilt(3.9, 0.28).tilt(4.2, 0.34, 0.05).tilt(5.0, 0.2, -0.04).tilt(5.7, 0.1)                         # hugs down onto its back, rocks with the wingbeats
J.fly(5.85, 6.25, X6 - 0.05, 0, Z6).hop(5.85, 0.22, 0.4).tilt(5.9, 0.0).pose(6.3, "stand")            # hops off onto the ledge, lands with a squash
D.fly(5.85, 6.1, X6 - 0.6, -0.35, Z6 - 0.45).fly(6.1, 6.5, X6 - 1.15, -0.3, Z6 + 0.45).go(6.5, 7.2, X6 - 1.3, -0.15, "fly", z=Z6 + 0.35).face(7.3, E - 0.3)   # pushed down by his jump, then, relieved of the weight, it pops up and away
J.face(6.9, W_ + 0.55).tilt(6.4, -0.12).tilt(7.2, 0.0)                                                    # settles, breath, turns to the dragon
D.go(9.6, 10.8, X6 - 1.15, -0.2, "fly", z=Z6 + 0.5).pose(12.0, "happy").go(12.6, 13.8, X6 - 1.2, -0.25, "fly", z=Z6 + 0.3).pose(14.6, "fly").go(15.0, 16.2, X6 - 1.05, -0.2, "fly", z=Z6 + 0.42)
J.look(8.4, 10.4, 0.1, 0.15).tilt(9.0, 0.08).pose(10.6, "sad").tilt(10.8, 0.16).look(11.0, 12.4, 0.4, -0.3)   # "Even after all that": head drops, shame
J.tilt(12.6, 0.05).face(12.3, W_ + 0.15).look(12.8, 15.6, 0, 0.1).pose(14.6, "happy").tilt(15.6, -0.06).hop(16.6, 0.18, 0.35)     # lifts, small grateful bounce on "Thanks, buddy"
D.look(12.5, 15.5, 0, 0.2).hop(16.9, 0.12, 0.3)
alive(J, 7.3, 10.5, 181, 0.8); alive(D, 7.3, 16.4, 182, 0.8)
def a():
    dflap([(0, 3.85), (6.3, END())], rate=3.8); dflap([(3.85, 6.3)], rate=5.6, amp=0.85, seed=5); dlife(18, END(), 0.35, 0.6); energy_tag(A, "JackGim", [(0, 6), (0.6, 5)], END())
    dfocus([(0, 6.6, 5.2, None), (6.63, 12.4, 3.7, 3.2), (12.43, 16.2, 3.0, 2.8), (16.23, 20, 7, None)])
dscene("lava_slip", 20, A, [(1.4, "JACK", "Whoa! Whoa!"), (4.0, "JACK", "Dagon!"), (8.6, "JACK", "You came. Even after all that."), (12.6, "JACK", "Pets pick you. Not the other way round."),
       (16.4, "JACK", "Thanks, buddy.")],
       cut([(0, (X6 - 2.0, -5.2, Z6 + 0.45), (X6 - 2.0, 0, Z6 + 0.4), 32), (3.1, (X6 - 1.5, -5.0, Z6 + 0.3), (X6 - 1.5, 0, Z6 + 0.25), 32), None,   # side-on: jump, cling
            (3.13, (X6 - 1.35, -6.4, Z6 - 1.5), (X6 - 1.35, 0, Z6 - 1.35), 22), (5.0, (X6 - 1.1, -6.3, Z6 + 0.1), (X6 - 1.1, 0, Z6 + 0.2), 22), (6.6, (X6 - 0.8, -6.0, Z6 + 0.5), (X6 - 0.8, 0, Z6 + 0.6), 24), None,   # wider: drop, catch, lift, all in frame
            (6.63, (X6 - 1.2, -3.9, Z6 + 0.95), (X6 - 0.6, 0.0, Z6 + 0.6), 36), (12.4, (X6 - 1.1, -3.6, Z6 + 0.92), (X6 - 0.6, 0.0, Z6 + 0.6), 37), None,
            (12.43, (X6 - 2.0, -3.2, Z6 + 0.85), (X6 - 0.65, 0, Z6 + 0.62), 36), (16.2, (X6 - 1.9, -3.0, Z6 + 0.83), (X6 - 0.65, 0, Z6 + 0.62), 37), None,
            (16.23, (X6 - 0.4, -5.2, Z6 + 0.9), (X6 - 0.4, 0, Z6 + 0.7), 34), (20, (X6 + 0.4, -8.0, Z6 + 1.8), (X6 + 0.4, 0, Z6 + 1.4), 30)]), a)

# 19. the top of summit 1: two jumps and a double jump onto the landing, the checkpoint lights, and nobody to tell (Dagon rests a ledge below, unseen by him)
X7, Z7 = DPF[7]; X8, Z8 = DPF[8]; X9, Z9 = DPF[9]
A = {"JackGim": Act(X6, 0, E, z=Z6), "Dagon": Act(X6 - 1.35, 0.3, E, "fly", z=Z6 + 0.45)}
J = A["JackGim"]; D = A["Dagon"]
J.face(0.3, E); djump(J, 1.0, X7, Z7); djump(J, 2.6, X8, Z8); djump(J, 4.3, X9 - 0.6, Z9, h=1.0, d=0.8, dbl=True)
J.go(5.6, 6.3, X9 - 0.1, -0.1, "walk").pose(6.3, "cheer").pose(6.9, "stand").tilt(6.4, -0.1).tilt(7.0, 0.0)   # a half-second of triumph ...
J.face(7.3, W_ + 0.4).look(7.6, 11.8, 0, -0.55).tilt(7.8, 0.18).tilt(8.8, 0.24, 0.06).tilt(9.9, 0.16, -0.05).tilt(10.9, 0.22, 0.03).tilt(11.7, 0.1)                                            # ... then turns and looks back down the drop
J.face(11.9, W_ + 1.0).face(12.5, So + 0.3).tilt(12.4, 0.0).pose(12.8, "sad").look(13.0, 15.2, -0.2, -0.3).tilt(14.0, 0.1, -0.04).look(15.6, 18, 0.25, -0.15).tilt(16.4, 0.05, 0.04)
for t, k in ((1.3, 7), (2.9, 8)): D.go(t, t + 0.9, DPF[k][0] - 1.25, 0.35, "fly", z=DPF[k][1] + 1.25)
D.go(4.4, 5.6, X8 + 0.1, 0.1, "fly", z=Z8 + 0.02).pose(5.7, "sit").face(5.8, So + 0.4).look(12.0, 18, 0.6, 0.5)   # perched on the ledge below, looking up at him
alive(D, 6.0, 18.0, 192, 0.6)
def a():
    dflap([(0, 5.6)]); dlife(19, END(), 0.6, 0.8); energy_tag(A, "JackGim", [(0, 5), (1.0, 4), (2.6, 3), (4.3, 1)], END())
    glowk(DH["gate"], 0, 0.2); glowk(DH["gate"], 5.0, 0.2); glowk(DH["gate"], 5.25, 6.0); glowk(DH["gate"], 6.2, 2.5)
    dfocus([(0, 5.6, 8, None), (5.63, 7.3, 4.6, None), (7.33, 10.4, 6.0, None), (10.43, 12.8, 3.9, 3.2), (12.83, 18, 12, None)])
dscene("lava_top", 18, A, [(8.6, "JACK", "Lava Climb, clear. Nobody to tell."), (13.0, "JACK", "That is what I wanted, right? To do it alone.")],
       cut([(0, (X6 + 1.0, -7.8, Z6 + 0.9), (X6 + 1.0, 0, Z6 + 0.8), 32), (5.6, (X9 - 1.2, -8.2, Z9 + 0.9), (X9 - 1.2, 0, Z9 + 0.8), 32), None,
            (5.63, (X9 - 0.5, -4.6, Z9 + 0.75), (X9 - 0.2, 0, Z9 + 0.75), 40), (7.3, (X9 - 0.6, -4.4, Z9 + 0.78), (X9 - 0.25, 0, Z9 + 0.75), 40), None,
            (7.33, (X9 + 0.95, -0.25, Z9 + 2.2), (X9 - 3.4, -0.9, Z9 - 1.7), 28), (10.4, (X9 + 0.9, -0.25, Z9 + 2.35), (X9 - 3.5, -0.9, Z9 - 1.9), 28), None,   # over his shoulder, down the drop
            (10.43, (X9 - 2.4, -3.3, Z9 + 1.0), (X9 - 0.2, 0, Z9 + 0.55), 40), (12.8, (X9 - 2.2, -3.0, Z9 + 0.95), (X9 - 0.2, 0, Z9 + 0.55), 42), None,
            (12.83, (X9 - 1.4, -9.0, Z9 + 1.2), (X9 - 1.4, 0, Z9 - 0.2), 30), (18, (X9 - 1.6, -12.5, Z9 + 1.6), (X9 - 1.6, 0, Z9 - 0.3), 30)]), a)
# 20. Snow Scrap
def snow_team(pose="stand"):
    A = stand({"WilliamGim": (91.2, 2.6, N), "EmmaGim": (89.2, 2.8, N), "Sprocket": (93, 2.8, N)}); A.update({"Finx": Act(88.0, 2.0, N, pose), "Axolotl": Act(91.9, 1.7, N, pose)}); return A
A = snow_team()
for i, n in enumerate(FG): A[n] = Act(85.5 + 3 * i, 12, So)
def a(): modes(); lava(0, 0.0); holo("MODES", (90, 13.9, 3.2), [(0, "SNOW SCRAP"), (8, "3 HITS AND YOU ARE OUT")])
cscene("snow_intro", 18, "MODES", "game", A, [(1.0, "SPROCKET", "Snow Scrap. Three hits and you are out."), (5.4, "WILLIAM", "Four of them. Two of us. One Sprocket."), (9.4, "EMMA", "We could use Jack right now."),
       (12.6, "WILLIAM", "We could use the Jack who tells the truth.")],
       [(0, 1.0, (90, 11.6, 1.4), ("p", 90, 5.6, 1.6), 28), (1.0, 4.0, ["WilliamGim", "EmmaGim", "Sprocket"], ("p", 90.8, 7.6, 2.0), 35), (4.0, 7.0, "Sprocket", (pi / 2 - 0.35, 3.4, 1.3), 50),
        (7.0, 10.4, "WilliamGim", (pi / 2 + 0.3, 3.4, 1.3), 50), (10.4, 12.4, "EmmaGim", (pi / 2 + 0.1, 3.4, 1.3), 50), (12.4, 14.6, "WilliamGim", (pi / 2 + 0.1, 3.2, 1.2), 45),
        (14.6, 18, (90, 11.4, 0.9), ("p", 90.0, 4.6, 2.4), 30)], after=a)
# 21. the snowball fight (hits land when the lines call them)
A = snow_team(); HITS = [3.0, 7.0, 14.2, 18.4]
for i, n in enumerate(FG): A[n] = Act(85.5 + 3 * i, 12, So)
A["EmmaGim"].go(4, 6, 86.0, 5.2, "run").go(12, 14, 89.2, 3.0, "run").face(14.2, N); A["Finx"].go(6, 9, 84.5, 9, "run").go(9, 12, 88.0, 2.0, "run"); A["WilliamGim"].hop(9.0, 0.3)
for i, n in enumerate(FG): A[n].tilt(HITS[i] + 0.6, 0.7).tilt(HITS[i] + 1.2, 0.0).pose(HITS[i] + 1.3, "scared")
def a():
    modes()
    for i, n in enumerate(FG): throw("MODES", (91.2 if i % 2 else 89.0, 3.0, 1.0), (85.5 + 3 * i, 12, 0.6), HITS[i])
    for k, (src, t) in enumerate(((0, 1.0), (1, 5.2), (2, 9.4), (2, 12.6), (3, 16.6))): throw("MODES", (85.5 + 3 * src, 12, 1.0), (89 + k * 0.6, 3.6 + (k % 2), 0.4), t)
    halo("MODES", (91.9, 1.9, 0.5), 11.5, 14.5)
cscene("snow_fight", 26, "MODES", "game", A, [(1.0, "WILLIAM", "Angle forty five degrees, a bit of lead. Throw!"), (4.4, "EMMA", "Got one!"), (8.6, "SPROCKET", "Two down!"), (11.4, "EMMA", "Axolotl, heal Sprocket!"),
       (15.4, "WILLIAM", "Three! Last one!"), (19.6, "EMMA", "Four! Four! That is all of them!")],
       [(0, 4.2, ["WilliamGim", "EmmaGim", "Sprocket"], ("p", 90.8, 7.6, 2.0), 35), (4.2, 8.4, (88.5, 11.8, 0.7), ("p", 90.0, 6.0, 1.5), 30), (8.4, 11.2, "Sprocket", (pi / 2 + 0.35, 3.4, 1.3), 50),
        (11.2, 15.2, "EmmaGim", ("p", 89.9, 6.8, 1.5), 40), (15.2, 19.4, "WilliamGim", (pi / 2 - 0.35, 3.4, 1.3), 50), (19.4, 22.6, "EmmaGim", (pi / 2 + 0.1, 3.2, 1.2), 50),
        (22.6, 26, (90, 8, 0.5), ("p", 90, -3.5, 4.2), 28)], after=a)
# 22. the colour flickers back
A = snow_team("sit")
for i, n in enumerate(FG): A[n] = Act(85.5 + 3 * i, 12, So, "scared").pose(8 + i, "stand").go(12, 18, 85 + 3 * i, 13.6, "walk")
def a(): modes(); holo("MODES", (90, 13.9, 3.2), [(0, "SNOW SCRAP CLEAR")], 0.4, (0.5, 1.0, 0.6)); [burst("MODES", (85.5 + 3 * i, 12, 0.6), 8 + i, (1.0, 0.9, 0.4), 8, 0.6, (0, 0, 1), 0.05, 0.8, 90 + i) for i in range(4)]
cscene("snow_win", 18, "MODES", "game", A, [(1.0, "EMMA", "Look. They are flickering."), (5.0, "SPROCKET", "Colour! A little colour! Noise wakes them up!"), (10.4, "WILLIAM", "Like Q. Like the Slime King."),
       (14.0, "EMMA", "Then there is hope for Cog.")],
       [(0, 4.8, ["EmmaGim", "WilliamGim"], ("p", 90.0, 6.8, 1.7), 40), (4.8, 7.6, "Sprocket", (pi / 2 + 0.35, 3.4, 1.3), 50), (7.6, 10.9, (90, 12, 0.7), ("p", 90, 6.4, 1.5), 28),
        (10.9, 13.8, "WilliamGim", (pi / 2 - 0.3, 3.4, 1.3), 50), (13.8, 16.2, "EmmaGim", (pi / 2 + 0.1, 3.2, 1.2), 50), (16.2, 18, (90, 9, 0.5), ("p", 90, -3.0, 3.8), 28)], after=a)
# 23. Sprocket about Cog (north of the snow forts, Sprocket seen between the two kids)
A = stand({"EmmaGim": (89.1, 6.2, 0.9), "WilliamGim": (91.3, 6.2, pi - 0.9), "Sprocket": (90.2, 7.6, So)}); A.update({"Finx": Act(88.3, 5.2, N, "sit"), "Axolotl": Act(92.1, 5.2, N, "sit")})
A["Sprocket"].look(6, 20, 0, -0.3)
cscene("sprocket_cog", 22, "MODES", "game", A, [(1.0, "SPROCKET", "Cog was the best prop-hand backstage. Better than me."), (5.6, "SPROCKET", "Last season he went to the core to fix a flicker. He never came back."),
       (12.0, "EMMA", "We will get him back. All of them."), (15.4, "WILLIAM", "All of us, too. Including Jack."), (18.8, "EMMA", "Including Jack.")],
       [(0, 5.7, "Sprocket", ("p", 90.2, 4.0, 1.5), 50), (5.7, 12.2, (90.2, 6.6, 0.6), ("p", 90.2, 1.2, 2.6), 40), (12.2, 14.9, "EmmaGim", ("p", 88.5, 9.55, 1.1), 50),
        (14.9, 18.5, "WilliamGim", ("p", 91.9, 9.55, 1.1), 50), (18.5, 22, "EmmaGim", ("p", 88.7, 9.0, 1.0), 65)], after=modes)
# 24. regroup backstage, silent
def back_group():
    A = stand({"WilliamGim": (-1.2, 16.5, N), "EmmaGim": (-0.2, 16.2, N), "Sprocket": (-2.4, 16.8, N)}); A.update({"Finx": Act(-0.7, 15.2, N, "sit"), "Axolotl": Act(-1.9, 15.2, N, "sit")}); return A
A = back_group()
A["JackGim"] = Act(6, 14, W_).go(1, 8, 2.5, 18.5, "walk").face(8.2, W_ + 0.3); A["Dagon"] = Act(6.4, 13.6, W_, "fly", z=1.0).go(1.2, 8.2, 3.5, 17.9, "fly", z=0).pose(8.4, "sit")
A["EmmaGim"].face(9, E - 0.2).face(13, N)
cscene("regroup", 20, "BACK", "backstage", A, [(9.4, "SPROCKET", "Jack."), (11.6, "JACK", "Hey."), (14.0, "WILLIAM", "Lava Climb?"), (15.6, "JACK", "Clear.")],
       [(0, 4.5, "JackGim", ("p", 1.6, 13.4, 1.2), 40), (4.5, 9.2, (0.4, 16.8, 0.6), ("p", -1.0, 20.6, 1.3), 30), (9.2, 11.4, "Sprocket", (pi / 2 + 0.1, 3.2, 1.0), 50),
        (11.4, 13.8, "JackGim", ("p", -0.6, 19.3, 1.0), 50), (13.8, 15.4, "WilliamGim", (pi / 2 - 0.3, 3.2, 1.0), 50), (15.4, 17.6, "JackGim", ("p", -0.3, 19.6, 1.0), 60),
        (17.6, 20, (0.4, 17.3, 0.6), ("p", -5.5, 12.6, 2.6), 32)], after=back)
# 25. apart
def back_all():
    A = back_group(); A["JackGim"] = Act(2.5, 18.5, W_ + 0.3); A["Dagon"] = Act(3.5, 17.9, W_, "sit"); return A
A = back_all()
A["EmmaGim"].face(6, E).face(10, N); A["JackGim"].look(0, 20, 0, -0.3)
cscene("apart", 20, "BACK", "backstage", A, [(2.0, "JACK", "I know. You do not have to say it."), (6.4, "EMMA", "We were not going to say anything."), (10.4, "JACK", "That is worse."),
       (14.0, "WILLIAM", "The core is up there somewhere. We finish this. Then we talk.")],
       [(0, 6.2, (2.9, 18.3, 0.6), ("p", -0.2, 18.9, 1.4), 32), (6.2, 10.2, "EmmaGim", ("p", 3.0, 16.9, 1.1), 50), (10.2, 13.8, (1.2, 17.3, 0.6), ("p", 2.6, 21.6, 1.6), 35),
        (13.8, 17.6, "WilliamGim", ("p", -0.1, 19.6, 1.0), 50), (17.6, 20, (0.5, 17, 0.5), ("p", -1.5, 21.3, 2.8), 28)], after=back)
# 26. the core light (hand-off 8->9)
A = back_all()
A["JackGim"].face(4, N + 0.4)
for n in list(A):
    A[n].look(4.4, 18, 0, 0.6)
    if n != "JackGim": A[n].face(4.2, N + 0.4)
cscene("core_light", 18, "BACK", "backstage", A, [(4.6, "SPROCKET", "That light. That is the core."), (9.4, "WILLIAM", "It is right there."), (12.6, "EMMA", "Then let us go home.")],
       [(0, 4.2, ["WilliamGim", "EmmaGim", "Sprocket"], ("p", 0.2, 20.3, 1.0), 35), (4.2, 9.2, (-6, 30, 6.5), ("p", -3.5, 11.5, 0.6), 22), (9.2, 12.4, "WilliamGim", (pi / 2 + 0.7, 3.0, 0.5), 50),
        (12.4, 15, "EmmaGim", (pi / 2 + 0.1, 3.0, 0.5), 50), (15, 18, (-7, 31, 7.5), ("p", -2.5, 13.0, 0.6), 26)], after=lambda: (back(True, 4.0), stairs(4.0)))
isolate_sets()
