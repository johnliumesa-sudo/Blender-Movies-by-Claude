# Episode 9 "The Core": ch.17 The Golem, ch.18 Reboot (+ home, the stinger, end credits). Starts on hand-off 8->9; the film ends here.
import gk_sets3 as g3
SET_LIST = [("BACK", gs.backstage, (0, 0, 0)), ("CORE", g3.core, (300, 0, 0)), ("LAB", gs.lab, (600, 0, 0)), ("CLASS", gs.classroom, (900, 0, 0))]
EXN = [e[0] for e in gc.EXTRAS]
TOWNIES = ("MayorPip", "Mama", "Pops", "Dot", "NanaGloop", "ChefByte", "Coinz", "CaptainFlag", "QuizmasterQ", "Sprocket")
GIMS = [gc.JACK_GIM, gc.WILL_GIM, gc.EMMA_GIM] + [g for g in gc.NAMED if g[0] in TOWNIES] + \
       [g for g in gc.NAMED2 if g[0] in ("Glitch", "ElderKilo", "JudgeRam", "CouncilorMeg", "OfficerPing", "DocPatch")] + gc.EXTRAS[:20]
PETS = ["dagon", "axolotl", "finx"]; BOSSES = ["Golem", "SlimeKing"]; HUMANS = ["Jack", "William", "Emma"]
# ==== SHOTS
BK = SETS["BACK"][1]; CR = SETS["CORE"][1]; LB = SETS["LAB"][1]; CL = SETS["CLASS"][1]
KG = ["JackGim", "WilliamGim", "EmmaGim"]; KS = KG + ["Sprocket"]; FOLK = EXN[:20]
GY = 14.5                                               # where the Golem sleeps (set-local y), clear of the heart's dais behind him
GF = 10.5                                               # where he fights
TY = 5.6                                                # the team's line
CORE_LIGHT = (-9, 37.5, 12.5)                           # the core's glow backstage: at the top of the loading-bar stairs, beside the hoisted island
def END(): return (ST.f1 - ST.f0 + 1) / 24.0 - 0.05          # last moment of the current shot (effects must not leak into later shots)
def burst(setk, pos, t, col=(1.0, 0.5, 0.15), n=9, reach=1.4, dirn=(0, 1, 0), size=0.07, life=0.9, seed=1):
    R = SETS[setk][0]; r = random.Random(seed)
    for i in range(n):
        o = g3.prim("sphere", (size,) * 3, pos, g3.glow(col, 9), R, segs=8)
        d = Vector(dirn).normalized() * reach + Vector((r.uniform(-0.5, 0.5), r.uniform(-0.5, 0.5), r.uniform(-0.1, 0.6))) * reach * 0.6
        at(o, "location", t, pos); at(o, "location", t + life, tuple(Vector(pos) + d)); appear(o, t, t + life)
def ring(setk, pos, t, col=(0.6, 0.6, 0.65), n=16, reach=3.5, life=1.0, seed=2):
    for i in range(n): a_ = i * 2 * pi / n; burst(setk, pos, t, col, 1, reach, (math.cos(a_), math.sin(a_), 0), 0.12, life, seed + i)
def halo(setk, pos, t0, t1, col=(0.5, 1.0, 0.8), r=0.55):
    o = g3.prim("sphere", (r,) * 3, pos, g3.glow(col, 2.5), SETS[setk][0], segs=24); appear(o, t0, min(t1, END())); return o
FOGM = g3.glow((0.55, 0.12, 0.9), 5)
def fogcloud(centre, t0, t1, n=40, spread=3.0, seed=4, leave_at=None, zmin=-0.3):
    """The Virus: a swarm of small violet pixels (small, so one near the lens never fills the frame). Gone at the end of the shot."""
    R = SETS["CORE"][0]; r = random.Random(seed); t1 = min(t1, END())
    for i in range(n):
        p = (centre[0] + r.uniform(-spread, spread), centre[1] + r.uniform(-spread, spread), max(0.15, centre[2] + r.uniform(zmin, spread * 0.8)))
        o = g3.prim("cube", (0.03 + 0.02 * (i % 3),) * 3, p, FOGM, R); appear(o, t0, t1)
        if leave_at is not None: at(o, "location", leave_at, p); at(o, "location", t1, (p[0] * 2.5, p[1] + r.uniform(4, 9), p[2] + 6))
def body_mats(name):
    g = GIM[name]["g"]; out = []
    for o in [g.body_obj] + list(g.feet):
        if not o.get("own"):
            m = o.material_slots[0].material.copy(); o.material_slots[0].link = "OBJECT"; o.material_slots[0].material = m; o["own"] = 1
        out.append(next(n for n in o.material_slots[0].material.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"])
    return out
def recolour(name, t, col, d=1.0):
    for s in body_mats(name):
        s.keyframe_insert("default_value", frame=ST.fr(t)); s.default_value = (*[c ** 2.2 for c in col], 1); s.keyframe_insert("default_value", frame=ST.fr(t + d))
def shrink(name, t, d=0.6):
    """Shrink a gim into the portal from shot time t (the gim rig keys its scale every frame, so override every frame)."""
    r = GIM[name]["root"]; s0 = r.scale[0]; f0, f1 = ST.fr(t), ST.fr(t + d)
    for f in range(f0, ST.f1 + 1): k = min(1.0, (f - f0) / max(1, f1 - f0)); keyv(r, "scale", f, (max(0.001, s0 * (1 - k)),) * 3)
COG_COL = (0.95, 0.6, 0.25)                             # Cog's own colour, once the fog lets go of him
def heal_cracks(name, t, col, d=2.0):
    """The glowing pixel cracks in a fogged gim's skin take the skin colour and stop glowing (they stay healed afterwards)."""
    o = GIM[name]["g"].body_obj
    for sl in list(o.material_slots)[1:]:
        if not o.get("own_cr"): m_ = sl.material.copy(); sl.link = "OBJECT"; sl.material = m_
        b_ = next(n for n in sl.material.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        for nm, v in (("Base Color", (*[c ** 2.2 for c in col], 1)), ("Emission Strength", 0.0)):
            s_ = b_.inputs[nm]; s_.keyframe_insert("default_value", frame=ST.fr(t)); s_.default_value = v; s_.keyframe_insert("default_value", frame=ST.fr(t + d))
    o["own_cr"] = 1
def bits_off(t=None, d=2.0, name="Glitch"):
    """The floating pixel bits round a fogged gim shrink away from shot time t (or are gone for the whole shot). The rig keys their
    scale through every shot, so the keys it wrote are scaled down here; call it in every later shot the gim is in."""
    o = bpy.data.objects.get(name + "_glitch_bits")
    if not o or not o.animation_data or not o.animation_data.action: return
    fa = ST.fr(t) if t is not None else ST.f0 - d * 24
    for fc in o.animation_data.action.fcurves:
        if fc.data_path != "scale": continue
        for kp in fc.keyframe_points:
            f = kp.co[0]
            if ST.f0 <= f <= ST.f1 and f >= fa:
                k = min(1.0, (f - fa) / (d * 24.0)); kp.co[1] = max(0.001, kp.co[1] * (1 - k)); kp.handle_left[1] = kp.handle_right[1] = kp.co[1]
        fc.update()
PORTAL_ON = 1.5                                         # open-portal glow (6.0 blew out to a white disc)
def core(heart="fog", t_clean=None, portal=0.0):
    lights(CR["lights"], 3500)
    hc = {"fog": 6.0, "clean": 3.0}[heart]; glowk(CR["heart"], 0, hc)
    if t_clean is not None: glowk(CR["heart"], t_clean, 6.0); glowk(CR["heart"], t_clean + 3, 3.0)
    glowk(CR["portal"], 0, portal)
    for p in CR["pillars"]: glowk(p, 0, 1.5 if heart == "clean" else 0.6)
def heart_fog(t0=0, t1=999, n=110, leave_at=None): fogcloud((0, 18, 2.2), t0, t1, n, 3.2, leave_at=leave_at)
def room_fog(t0=0, t1=999, leave_at=None): fogcloud((0, 7, 1.6), t0, t1, 260, 6.0, seed=10, leave_at=leave_at, zmin=0.5)
def golem(y=GY, pose="stand"): return Act(0, y, So, pose)
def team(y=TY, face=N):
    A = trio(0, y, face, dx=1.3); A["Sprocket"] = Act(2.8, y - 0.4, face)
    A.update({"Finx": Act(-2.4, y - 0.8, face), "Dagon": Act(0.4, y - 1.0, face, "fly", z=1.2), "Axolotl": Act(2.0, y - 1.0, face)}); return A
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
def CU(n, side=1, d=3.4, lens=50, h=1.0, base=pi / 2): return (n, (base + 0.3 * side, d, h), lens)       # close shot from in front of someone facing north
# the town, once it has arrived: two rows of named gims behind the team, the crowd behind them, the Slime King on the east side
TA = ["Mama", "Pops", "Dot", "MayorPip", "NanaGloop", "QuizmasterQ", "Coinz"]; TB = ["CaptainFlag", "ElderKilo", "JudgeRam", "CouncilorMeg", "ChefByte", "OfficerPing", "DocPatch"]
TOWN_CAST = TA + TB
def tpos(n): return (-7.2 + 2.4 * TA.index(n), 3.1) if n in TA else (-6.6 + 2.2 * TB.index(n), 1.9)
def fpos(i): return (-9.9 + 2.2 * (i % 10) + (1.1 if i >= 10 else 0.0), 0.95 if i < 10 else 0.25)
SLIME_AT = (10.8, 1.6)
def town(A, pose="stand", folk=True):
    for n in TOWN_CAST: A[n] = Act(*tpos(n), N, pose)
    if folk:
        for i, n in enumerate(FOLK): A[n] = Act(*fpos(i), N, pose)
    A["SlimeKing"] = Act(*SLIME_AT, N + 0.4, pose)
COG_AT = (-5.0, 8.0); SPR_AT = (-3.8, 6.8)             # where Sprocket reaches his brother, west of the team
# the farewell at the ring (north of the heart): the kids with their backs to the ring, the town facing them
BYE_K = {"JackGim": (0, 23.6), "WilliamGim": (1.7, 23.4), "EmmaGim": (-1.7, 23.4)}
BYE_T = {"Mama": (-2.2, 21.4), "Pops": (-0.9, 21.0), "Dot": (0.3, 21.3), "NanaGloop": (1.7, 21.2), "MayorPip": (3.0, 21.4), "SlimeKing": (5.6, 20.8), "Sprocket": (-3.6, 21.6), "Glitch": (-4.9, 21.2)}
BYE_SIDE = {"Mama": (-3.9, 22.9), "Pops": (-5.2, 22.5), "Dot": (4.6, 22.3), "NanaGloop": (3.3, 22.6), "MayorPip": (3.6, 21.3), "SlimeKing": (5.6, 20.6), "Sprocket": (-3.6, 21.6), "Glitch": (-4.9, 21.2)}
GOLEM_RING = (6.5, 24.0)
def rest(A):                                            # everybody not placed yet stays where the town stood, so nobody pops out between shots
    for n in TOWN_CAST:
        if n not in A: A[n] = Act(*tpos(n), N)
    for i, n in enumerate(FOLK):
        if n not in A: A[n] = Act(*fpos(i), N)
    if "SlimeKing" not in A: A["SlimeKing"] = Act(*SLIME_AT, N + 0.4)
def stairs():                                           # "stairs made of loading bars", up to the core light
    R = SETS["BACK"][0]
    for k in range(14): g3.prim("cube", (0.8, 0.3, 0.05), (-9, 24.5 + 0.8 * k, 0.25 + 0.7 * k), g3.glow((0.3, 0.95, 0.6), 3), R)
stairs()
def apron():                                            # ep9: the core floor carried on south of y 0, so the town runs in over floor and lanes, not over the void
    R = SETS["CORE"][0]; g3.prim("cube", (14, 7, 0.01), (0, -7, -0.011), g3.mat((0.05, 0.06, 0.1), 0.3), R)
    for x in (-6, -2, 2, 6): g3.prim("cube", (0.04, 7, 0.005), (x, -7, 0.005), g3.glow((0.2, 0.9, 1.0), 2.0), R)
apron()
CR["lights"] += [g3.point(SETS["CORE"][0], (x, -3, 5), 700, (0.8, 0.85, 1.0), 0.5) for x in (-6, 6)]      # fill from the south: the set lights all sit north of y 14, so anyone facing south was a silhouette

# =================================================================== CHAPTER 17: THE GOLEM
# 1. toward the light (hand-off 8->9 held)
A = stand({"WilliamGim": (-1.2, 16.5, N + 0.4), "EmmaGim": (-0.2, 16.2, N + 0.4), "Sprocket": (-2.4, 16.8, N + 0.4), "JackGim": (2.5, 18.5, N + 0.4)})
A.update({"Finx": Act(-0.7, 15.2, N, "sit"), "Axolotl": Act(-1.9, 15.2, N, "sit"), "Dagon": Act(3.5, 17.9, W_, "sit")})
for n in list(A): A[n].look(0, 4, 0, 0.6)
for i, n in enumerate(("WilliamGim", "EmmaGim", "Sprocket", "JackGim")): A[n].go(5 + 0.3 * i, 15, (-8.6, -9.7, -10.7, -7.6)[i], (23.6, 23.4, 22.8, 23.3)[i], "walk")
for n, x, y in (("Finx", -9.2, 22.0), ("Axolotl", -10.3, 21.4)): A[n].pose(5, "stand").go(5.4, 15.4, x, y, "walk")
A["Dagon"].pose(5, "fly").go(5.4, 15, -6.8, 23.4, "fly", z=1.0)
def a(): lights(BK["lights"], 600) if "lights" in BK else None; halo("BACK", CORE_LIGHT, 0, 999, (0.4, 0.95, 1.0), 2.2)
cscene("toward", 16, "BACK", "backstage", A, [(6.0, "SPROCKET", "Stairs. Stairs made of loading bars."), (10.6, "WILLIAM", "Of course they are.")],
       [(0, 5, (-6, 30, 6.5), ("p", -3.5, 11.5, 0.6), 22), (5, 10.4, ["WilliamGim", "EmmaGim", "Sprocket", "JackGim"], ("p", -9.5, 18.6, 1.4), 32),
        (10.4, 12.2, "WilliamGim", (2.5, 3.6, 1.0), 45), (12.2, 16, (-9, 29, 4.5), ("p", -5.0, 17.5, 1.3), 26)], after=a)
# 2. the core
A = team(1.4); [A[n].go(1, 9, A[n].pos(0).x, TY, "walk") for n in KG]; A["Sprocket"].go(1.4, 9.2, 2.8, TY - 0.4, "walk")
for n, dx in (("Finx", -2.4), ("Axolotl", 2.0)): A[n].go(1.6, 9.4, dx, TY - 0.9, "walk")
A["Dagon"].go(1.6, 9, 0.4, TY - 1.0, "fly"); A["Golem"] = golem(GY, "sit")
for n in KG: A[n].look(11.5, 20, 0, 0.5)
def a(): core(); heart_fog()
cscene("core_enter", 20, "CORE", "void", A, [(2.0, "EMMA", "It is huge."), (5.4, "WILLIAM", "Every pillar is a server rack. Every light is a game."), (10.4, "SPROCKET", "I have never been this far. Nobody has."),
       (15.0, "JACK", "There. The ring. That is the way home.")],
       [(0, 2.0, (0, 16, 3.0), ("p", 0, -3.5, 2.6), 24), (2.0, 5.2, "EmmaGim", (pi / 2 + 0.35, 3.6, 1.0), 45), (5.2, 10.2, "WilliamGim", (pi / 2 - 0.35, 3.6, 1.0), 45),
        (10.2, 14.8, "Sprocket", (pi / 2 - 0.4, 3.4, 1.0), 50), (14.8, 17.2, "JackGim", (pi / 2 + 0.2, 3.4, 1.0), 50), (17.2, 20, (0, 24, 3.0), ("p", 0.8, 0.2, 1.7), 40)], after=a)
# 3. the heart
A = team(); A["Golem"] = golem(GY, "sit")
def a(): core(); heart_fog()
cscene("heart", 18, "CORE", "void", A, [(1.0, "WILLIAM", "And between us and the ring, the heart. Full of fog."), (6.4, "EMMA", "That is where it lives. The Virus."), (11.0, "JACK", "And that is where the founders locked it.")],
       [(0, 2.2, (0, 17, 2.0), ("p", -5.0, 6.4, 1.6), 30), (2.2, 6.2) + CU("WilliamGim", -1), (6.2, 10.8) + CU("EmmaGim", 1), (10.8, 14) + CU("JackGim", 0.5, 3.2, 55),
        (14, 18, (0, 22, 3.0), ("p", -4.0, 8.2, 2.0), 30)], after=a)
# 4. the Golem wakes
A = team(); A["Golem"] = Act(0, GY, So, "sit").pose(6, "stand").look(8, 20, 0, -0.3)
for n in KS: A[n].pose(6.5, "scared").pose(12, "stand")
def a(): core(); heart_fog()
cscene("golem_wakes", 20, "CORE", "void", A, [(3.0, "SPROCKET", "That big rock. Did it just... breathe?"), (9.0, "WILLIAM", "That is not a rock."), (13.0, "EMMA", "It is the guardian. Q warned us.")],
       [(0, 2.8, (0, GY, 1.2), ("p", 3.2, 8.2, 1.2), 35), (2.8, 6.0) + CU("Sprocket", -1.3), (6.0, 8.8, (0, GY, 2.0), ("p", -2.8, 7.6, 0.9), 28), (8.8, 12.8, KS, ("p", 3.4, 9.6, 1.3), 35),
        (12.8, 16.4) + CU("EmmaGim", 1), (16.4, 20, (0, GY, 2.2), ("p", 1.5, 2.2, 1.9), 35)], after=a)
# 5. the Golem speaks
A = team(); A["Golem"] = golem().pose(10, "point").pose(16, "stand")
def a(): core(); heart_fog()
cscene("golem_speaks", 22, "CORE", "void", A, [(1.0, "GOLEM", "None pass. The core must be quiet."), (6.6, "EMMA", "We just want to go home! Through the ring!"), (10.6, "GOLEM", "The ring is closed. The heart is quiet. All will be quiet."),
       (16.6, "WILLIAM", "He sounds like the fog. He is fogged too."), (19.6, "JACK", "Then we wake him up.")],
       [(0, 4.4, (0, GY, 2.2), ("p", -4.2, 6.6, 1.3), 32), (4.4, 6.4, KS, ("p", 3.4, 9.6, 1.3), 35), (6.4, 10.4) + CU("EmmaGim", 1), (10.4, 16.5, (0, GY, 2.2), ("p", 3.4, 7.8, 1.0), 28),
        (16.5, 19.6) + CU("WilliamGim", -1), (19.6, 22) + CU("JackGim", 0.5, 3.0, 55)], after=a)
# 6. phase one: the slam
A = team(); A["Golem"] = golem().go(1, 4, 0, GF, "walk").hop(4.6, 0.6).pose(5.4, "point").pose(9, "stand")
for i, n in enumerate(KS): A[n].hop(5.2, 1.0).go(6, 9, (-4, -1.5, 1.5, 4)[i], 4.0, "run").face(9.2, N)
for n in ("Finx", "Axolotl"): A[n].hop(5.2, 0.6)
A["Finx"].go(6, 9, 2.2, 3.0, "run"); A["Axolotl"].go(6, 9, -0.8, 2.9, "walk"); A["Dagon"].go(6, 9, -3.4, 3.0, "fly")
def a(): core(); heart_fog(); ring("CORE", (0, GF - 1.4, 0.2), 5.0, reach=5.5)
cscene("slam", 24, "CORE", "void", A, [(1.0, "WILLIAM", "Boots! Jump on the slam!"), (5.6, "JACK", "Now!"), (9.6, "EMMA", "Spread out! Don't bunch up!"), (14.0, "SPROCKET", "He is so slow. And so big."),
       (18.6, "GOLEM", "Be still.")],
       [(0, 3.4) + CU("WilliamGim", -1), (3.4, 7.0, (0, 7.8, 1.2), ("p", -8.0, 3.0, 2.4), 26), (7.0, 12.2, "EmmaGim", (pi / 2 + 0.4, 4.0, 1.2), 45), (12.2, 13.8, (0, GF, 2.0), ("p", -5.5, 4.8, 1.4), 30),
        (13.8, 18.4, "Sprocket", (pi / 2 + 0.4, 3.4, 1.0), 50), (18.4, 24, (0, GF, 1.9), ("p", 2.4, 5.0, 1.0), 26)], after=a)
# 7. the shield breaks
A = {"JackGim": Act(-4, 4.0, N), "WilliamGim": Act(-1.5, 4.0, N), "EmmaGim": Act(1.5, 4.0, N), "Sprocket": Act(4, 4.0, N), "Finx": Act(2.2, 3.0, N), "Axolotl": Act(-0.8, 2.9, N), "Dagon": Act(-3.4, 3.0, N, "fly", z=1.2)}
A["Golem"] = golem(GF).pose(3, "point").pose(5, "stand").go(6, 9, -1.2, 8.3, "walk").pose(9.3, "point").pose(11, "stand").go(13, 17, 0, GF, "walk").face(17.2, So)
A["EmmaGim"].go(2, 5, 5, 8, "run"); A["Finx"].go(2, 5, 5.6, 8.4, "run"); A["WilliamGim"].go(9.7, 10.5, -1.5, 3.0, "walk").pose(10, "scared").face(10.55, N).tilt(10, 0.7).tilt(10.6, 0.0).pose(15, "stand")
def a():
    core(); heart_fog(); halo("CORE", (-1.5, 5.3, 0.7), 4.6, 9.6, (0.6, 0.5, 1.0), 0.5)
    burst("CORE", (-1.5, 5.3, 0.8), 9.6, (0.6, 0.5, 1.0), 20, 2.0, (0, -1, 0.4), 0.08, 1.0, 50)
cscene("shield_breaks", 20, "CORE", "void", A, [(1.0, "EMMA", "Finx, with me! Draw him off!"), (5.4, "WILLIAM", "Shield up!"), (9.8, "WILLIAM", "No! It broke!"), (13.4, "SPROCKET", "William!"),
       (16.0, "WILLIAM", "I am okay. The shield is not.")],
       [(0, 3.6, "EmmaGim", ("p", 3.4, 8.8, 1.4), 40), (3.6, 9.2, (-1.4, 6.2, 1.1), ("p", 3.8, 1.4, 1.6), 30), (9.2, 12.6, "WilliamGim", ("p", 1.6, 6.0, 1.0), 45),
        (12.6, 15.4, "Sprocket", (pi / 2 + 0.5, 3.4, 1.0), 50), (15.4, 20, "WilliamGim", ("p", 0.9, 5.4, 0.9), 55)], after=a)
# 8. Jack owns it (the three of them south of the fight, Jack facing the other two)
A = {"JackGim": Act(-4, 4.0, N).go(1, 5, 0, 2.6, "walk").face(5.2, N), "WilliamGim": Act(-1.5, 3.0, E).go(6, 9, -1.3, 4.6, "walk").face(9.2, So + 0.4),
     "EmmaGim": Act(5, 8, W_).go(2, 6, 1.3, 4.6, "walk").face(6.2, So - 0.4), "Sprocket": Act(4, 4.0, N).face(3, W_), "Finx": Act(5.6, 8.4, W_).go(2, 6, 2.4, 5.6, "walk"),
     "Axolotl": Act(-0.8, 2.9, N).go(1, 3, -3.2, 3.6, "walk"), "Dagon": Act(-3.4, 3.0, N, "fly", z=1.2).go(1, 5, -1.0, 1.6, "fly")}
A["Golem"] = golem(GF)
def a(): core(); heart_fog()
cscene("jack_owns", 26, "CORE", "void", A, [(1.0, "JACK", "Stop! Everybody stop. This is my fault."), (5.6, "JACK", "I pressed the button. Twice. Because Tyler dared me and I wanted to look brave."),
       (11.4, "JACK", "And then I lied, because I was scared you would hate me."), (16.0, "JACK", "I am sorry. William. Emma. I am really sorry."), (20.4, "EMMA", "Then we fix it. Together. Like Nana said."),
       (23.4, "WILLIAM", "Together. Statistically, our best option.")],
       [(0, 5.0, "JackGim", (pi / 2 - 0.3, 3.6, 1.1), 45), (5.0, 10.3, "JackGim", ("p", 0.0, 5.9, 1.1), 50), (10.3, 12.8, ["WilliamGim", "EmmaGim"], ("p", 0.0, -0.4, 2.3), 35),
        (12.8, 18.1, "JackGim", ("p", 0.3, 5.4, 1.0), 65), (18.1, 23.5, "EmmaGim", ("p", 2.6, 1.0, 1.2), 50), (23.5, 26, "WilliamGim", ("p", -2.6, 1.0, 1.2), 50)], after=a)
# 9. phase two: the pets turn it
A = team(); A["Golem"] = golem(GF).pose(6, "scared").tilt(13, 0.12, 0.1).tilt(14.5, -0.1, -0.12).tilt(16, 0.12, 0.1).tilt(17.5, -0.08, -0.1).tilt(19, 0.1, 0.0)
A["Dagon"].go(1, 3, 0.4, 7.6, "fly", z=1.8).go(9, 10.5, 0.4, TY - 1.4, "fly", z=1.2); A["Finx"].go(4, 6, -2.6, GF + 1.8, "run").go(6, 8, 2.6, GF + 1.8, "run").go(8, 10, -2.4, TY - 0.8, "run")
A["Axolotl"].pose(11, "happy")
def a():
    core(); heart_fog()
    for k in range(4): burst("CORE", (0.4, 7.6, 1.8), 3 + 0.6 * k, seed=60 + k, dirn=(0, 1, 0.3), n=10, reach=2.4)
    for x in (-1.3, 0, 1.3, 2.8): halo("CORE", (x, TY - (0.4 if x > 2 else 0), 1.5), 11, 15, (0.5, 1.0, 0.8), 0.22)
cscene("pets_turn", 24, "CORE", "void", A, [(1.0, "JACK", "Dagon, at the crack in his chest! Fire!"), (5.4, "EMMA", "Finx, circle! Make him dizzy!"), (10.6, "WILLIAM", "Axolotl, keep us going!"),
       (15.4, "SPROCKET", "He is wobbling! It is working!"), (19.6, "GOLEM", "Too... loud.")],
       [(0, 2.4) + CU("JackGim", 0.8), (2.4, 5.3, (0.2, 9.2, 2.0), ("p", -5.4, 6.2, 1.6), 30), (5.3, 7.2) + CU("EmmaGim", 1), (7.2, 10.4, (0, GF, 1.3), ("p", 0.6, 1.6, 2.8), 30),
        (10.4, 15.2, (0.7, TY - 0.2, 0.7), ("p", 0.9, 8.4, 1.2), 30), (15.2, 19.4, "Sprocket", (pi / 2 - 0.4, 3.4, 1.0), 50), (19.4, 24, (0, GF, 1.8), ("p", -6.5, 5.0, 1.4), 26)], after=a)
# 10. the Virus speaks: the fog gathers into a swarm over the Golem
A = team(); A["Golem"] = golem(GF, "scared")
for n in KS: A[n].pose(3, "scared")
def a(): core(); heart_fog(); fogcloud((0, 13, 4.2), 1, 999, 320, 3.2, seed=8, zmin=-2.4); glowk(CR["heart"], 0, 6.0); glowk(CR["heart"], 3, 14.0)
cscene("virus", 22, "CORE", "void", A, [(1.0, "VIRUS", "Enough noise."), (4.0, "VIRUS", "I waited so long behind that lock. And a boy opened a door for me."), (10.6, "VIRUS", "Now every light goes out. Every game. Every gim."),
       (16.4, "JACK", "Not while we are here."), (19.0, "VIRUS", "Then you will be quiet too.")],
       [(0, 4.0, (0, 13.5, 3.4), ("p", 0, 1.0, 1.4), 24), (4.0, 10.4, (0, 13.5, 3.6), ("p", -6.5, 5.5, 0.9), 22), (10.4, 13.4, KS, ("p", 2.8, 9.0, 1.2), 35),
        (13.4, 16.3, (0, 13, 4.0), ("p", 3.8, 7.0, 1.0), 22), (16.3, 18.8) + CU("JackGim", 0.7, 3.2, 55), (18.8, 22, (0, 13.5, 3.6), ("p", 0.5, 1.6, 1.5), 28)], after=a)
# 11. Sprocket reaches Glitch (the two brothers west of the team)
A = team(); A["Golem"] = golem(GF, "scared")
A["Glitch"] = Act(-9.5, 11, E).go(1, 5, COG_AT[0], COG_AT[1], "sneak").face(5.2, -0.6)
A["Sprocket"].go(5, 8, SPR_AT[0], SPR_AT[1], "run").face(8.2, 2.36)
def a(): core(); heart_fog(); fogcloud((COG_AT[0], COG_AT[1], 1.7), 0, 999, 24, 1.0, seed=9, zmin=0.0)
cscene("cog", 24, "CORE", "void", A, [(1.0, "GLITCH", "Quiet, button boy."), (5.4, "SPROCKET", "Cog! Cog, stop! It is me!"), (9.6, "GLITCH", "No brother. No..."),
       (12.4, "SPROCKET", "You fixed the flicker in rack nine. You hum when you work. You hum terribly."), (18.6, "GLITCH", "...Sprocket?"), (21.0, "VIRUS", "Mine.")],
       [(0, 5.2, "Glitch", ("p", -4.2, 5.2, 1.1), 40), (5.2, 9.6, "Sprocket", ("p", -3.0, 10.0, 1.3), 40), (9.6, 13.0, "Glitch", ("p", -1.8, 7.85, 1.0), 50),
        (13.0, 17.4, "Sprocket", ("p", -7.2, 6.4, 1.0), 50), (17.4, 21.9, "Sprocket", ("p", -6.9, 7.2, 0.9), 65), (21.9, 24, "Glitch", ("p", -2.3, 7.7, 0.9), 65)], after=a)
# 12. phase three: the quiet wins
A = team(); A["Golem"] = golem(GF, "sit"); A["Glitch"] = Act(COG_AT[0], COG_AT[1], -0.6, "scared"); A["Sprocket"] = Act(SPR_AT[0], SPR_AT[1], 2.36).face(9, -0.2)
for n in KG: A[n].pose(2, "scared")
def a(): core(); heart_fog(); room_fog()
cscene("quiet_wins", 20, "CORE", "void", A, [(2.0, "EMMA", "It is everywhere."), (6.0, "WILLIAM", "I feel... bored. Tired. Grey."), (10.6, "SPROCKET", "Do not stop talking. Whatever you do."),
       (15.0, "JACK", "We are not loud enough. Three kids is not loud enough.")],
       [(0, 1.8, (0, 7, 1.5), ("p", 0, -2.5, 3.2), 26), (1.8, 5.8) + CU("EmmaGim", 1), (5.8, 10.4) + CU("WilliamGim", -1), (10.4, 14.6, "Sprocket", ("p", -0.7, 7.8, 1.0), 50),
        (14.6, 17.4) + CU("JackGim", 0.7, 3.2, 55), (17.4, 20, KG, (pi / 2 - 0.2, 4.8, 1.5), 38)], after=a)
# 13. "we need noise"
A = team(); A["Golem"] = golem(GF, "sit"); A["Glitch"] = Act(COG_AT[0], COG_AT[1], -0.6, "scared"); A["Sprocket"] = Act(SPR_AT[0], SPR_AT[1], -0.2).face(9.4, So)
A["JackGim"].look(4, 9, 0, 0.3)
for n in KG: A[n].face(9.3, So)
def a(): core(); heart_fog(); room_fog()
cscene("need_noise", 14, "CORE", "void", A, [(1.0, "JACK", "We need noise. Real noise."), (5.0, "JACK", "We need everybody."), (9.0, "MAYOR", "Did somebody say everybody?")],
       [(0, 4.4) + CU("JackGim", 0.7, 3.2, 55), (4.4, 8.6, KG, (pi / 2 - 0.15, 4.8, 1.5), 35), (8.6, 14, (0, TY, 0.6), ("p", 0.7, 1.4, 1.1), 35)], after=a)

# =================================================================== CHAPTER 18: REBOOT
# 14. the town arrives (they run in out of the dark behind the team)
A = team(); A["Golem"] = golem(GF, "sit"); A["Glitch"] = Act(COG_AT[0], COG_AT[1], -0.6, "scared"); A["Sprocket"] = Act(SPR_AT[0], SPR_AT[1], So)
for i, n in enumerate(TOWN_CAST): x, y = tpos(n); A[n] = Act(x * 1.1, -5.5 - (i // 7) * 1.4, N).go(0.5 + 0.15 * i, 8.5 + 0.15 * i, x, y, "run")
for i, n in enumerate(FOLK): x, y = fpos(i); A[n] = Act(x, -8.5 - (i // 10) * 1.2, N).go(1 + 0.12 * i, 10.5 + 0.12 * i, x, y, "run")
A["SlimeKing"] = Act(SLIME_AT[0], -6, N).go(2, 11, SLIME_AT[0], SLIME_AT[1], "walk").face(11.2, N + 0.4)
for i, n in enumerate(KG): A[n].face(0.6 + 0.35 * i, So).hop(9.6 + 0.25 * i, 0.4)                # ep9 fix: turn one by one to the noise behind them (face at 0 tied with team() and lost)
A["Sprocket"].face(1.4, So)
def a(): core(); heart_fog(); room_fog()
cscene("town_arrives", 24, "CORE", "void", A, [(1.0, "MAYOR", "Citizens of Gimtopia! Charge! Gently!"), (5.0, "DOT", "Jack! We followed the trail of burnt stuff!"), (9.0, "SLIME", "The loud ones called, and the swamp answers!"),
       (13.6, "EMMA", "Everybody came."), (16.0, "NANA", "Of course we did. Nobody goes alone."), (19.6, "QUIZ", "And I brought questions.")],
       [(0, 5.0, "MayorPip", (pi / 2 + 0.3, 4.6, 1.3), 40), (5.0, 8.6, "Dot", (pi / 2 + 0.2, 3.6, 0.8), 45, 0.38), (8.6, 12.4, "SlimeKing", ("p", 11.6, 6.4, 1.6), 28, 1.1),
        (12.4, 13.4, (0, 4.5, 0.6), ("p", 0, -2.0, 4.6), 30), (13.4, 15.8, "EmmaGim", ("p", -0.8, 3.3, 1.0), 32, 0.5), (15.8, 19.3, "NanaGloop", ("p", 4.6, 5.6, 1.0), 45, 0.42),
        (19.3, 21.6, "QuizmasterQ", ("p", 6.6, 6.0, 1.0), 45, 0.42), (21.6, 24, (0, 2.6, 0.6), ("p", 3.5, 9.6, 4.2), 24)], after=a)
# 15. everyone answers at once
A = team(TY, So); A["Golem"] = golem(GF, "sit"); A["Glitch"] = Act(COG_AT[0], COG_AT[1], -0.6, "scared"); A["Sprocket"] = Act(SPR_AT[0], SPR_AT[1], So).hop(8.1, 0.4).pose(8.4, "cheer"); town(A)
for i, n in enumerate(TOWN_CAST): A[n].hop(8 + 0.07 * i, 0.4).pose(8.4, "cheer")
for i, n in enumerate(FOLK): A[n].hop(8 + 0.05 * i, 0.4).pose(8.4, "cheer")
A["SlimeKing"].pose(8.4, "cheer"); A["QuizmasterQ"].pose(8.3, "stand").go(0.4, 2, 4.4, 4.3, "walk").face(2.2, -2.2).pose(8.5, "cheer")
for n in KG: A[n].face(5, N).hop(8.2, 0.5).pose(8.6, "cheer")
def a():
    core(); heart_fog(); room_fog(0, 14, leave_at=9)
    for k in range(14): burst("CORE", (-10 + k * 1.6, 0.5, 1.0), 8.4 + 0.1 * k, (1.0, 0.85, 0.3), 8, 6.0, (0, 1, 0.3), 0.07, 2.2, 100 + k)
cscene("answers", 26, "CORE", "void", A, [(0.6, "QUIZ", "Everybody! Final question of the season!"), (4.2, "QUIZ", "What is two plus two?"), (8.0, "SYSTEM", "FOUR!"),
       (12.0, "WILLIAM", "The energy! Look at the energy!"), (16.6, "VIRUS", "Too... much... noise..."), (21.0, "JACK", "Louder! Everybody, louder!")],
       [(0, 2.2, (0, 3.0, 0.8), ("p", 0.4, 9.0, 2.8), 28), (2.2, 4.0, "QuizmasterQ", ("p", 2.9, 1.6, 1.9), 50, 0.8), (4.0, 7.8, (0, 2.2, 0.6), ("p", 0, 8.0, 3.4), 26), (7.8, 11.8, (0, 3.5, 0.8), ("p", -5.5, 10.5, 5.0), 24),
        (11.8, 16.4) + CU("WilliamGim", -1, 3.4, 50, 1.1), (16.4, 20.8, (0, 17, 3.0), ("p", -5.0, 8.6, 1.2), 26), (20.8, 23.6) + CU("JackGim", 0.8, 3.2, 55), (23.6, 26, (0, 2.6, 0.5), ("p", 3.5, 9.6, 4.2), 24)], after=a)
# 16. the purge
A = team(); A["Golem"] = golem(GF, "sit"); A["Glitch"] = Act(COG_AT[0], COG_AT[1], -0.6, "scared"); A["Sprocket"] = Act(SPR_AT[0], SPR_AT[1], N); town(A, "cheer")
def a():
    core("fog", 6.0); heart_fog(0, 10, leave_at=4); halo("CORE", (0, 18, 2.2), 6, 10, (0.5, 0.95, 1.0), 1.5)
    burst("CORE", (0, 18, 2.2), 6.0, (0.6, 0.15, 0.9), 40, 9.0, (0, 0, 1), 0.08, 3.0, 200)
cscene("purge", 22, "CORE", "void", A, [(2.0, "VIRUS", "No. No. Not the light..."), (6.4, "VIRUS", "Quiet... was... mine..."), (11.0, "WILLIAM", "The heart. It is clean."), (14.6, "EMMA", "It is gone. It is actually gone.")],
       [(0, 6.0, (0, 18, 2.4), ("p", -4.5, 9.5, 1.4), 28), (6.0, 10.6, (0, 18, 2.6), ("p", 4.5, 8.5, 1.2), 24), (10.6, 14.4) + CU("WilliamGim", -1), (14.4, 18) + CU("EmmaGim", 1),
        (18, 22, (0, 18, 2.3), ("p", 5.5, 7.0, 1.5), 30)], after=a)
# 17. colour comes back; the Golem rises
A = team(); A["Golem"] = golem(GF, "sit").pose(6, "stand").pose(14, "cheer").pose(16, "stand"); A["Glitch"] = Act(COG_AT[0], COG_AT[1], -0.6, "scared"); A["Sprocket"] = Act(SPR_AT[0], SPR_AT[1], N); town(A)
for i, n in enumerate(TOWN_CAST): A[n].hop(1 + 0.1 * i, 0.3)
def a(): core("clean")
cscene("colour_back", 20, "CORE", "void", A, [(1.0, "DOT", "The lights! Everything has colour again!"), (6.4, "GOLEM", "I... remember. I am the guardian of the ring. Not of the quiet."),
       (13.0, "GOLEM", "Thank you, little loud ones.")],
       [(0, 4.4, "Dot", ("p", -3.6, 6.3, 1.3), 50), (4.4, 9.0, (0, GF, 1.8), ("p", -6.5, 5.0, 1.4), 28), (9.0, 12.7, (0, GF, 1.8), ("p", 6.0, 5.2, 1.2), 28), (12.7, 15.4, (0, GF, 1.8), ("p", -5.0, 4.6, 1.6), 32),
        (15.4, 20, (0, 7, 1.2), ("p", -10.0, -2.0, 5.2), 26)], after=a)
# 18. Cog
A = {"Sprocket": Act(SPR_AT[0], SPR_AT[1], 2.36), "Glitch": Act(COG_AT[0], COG_AT[1], -0.79, "scared").pose(6, "stand").tilt(6.4, -0.12).tilt(7.4, 0.0).hop(13.25, 0.3),
     "JackGim": Act(-2.0, 4.6, 2.4), "EmmaGim": Act(-0.8, 5.5, 2.4), "WilliamGim": Act(-0.5, 4.0, 2.4)}
A["Sprocket"].tilt(0.4, 0.1).tilt(1.6, 0.0).tilt(11.2, -0.18).go(11.7, 12.9, -4.25, 7.25, "run").tilt(12.9, 0.12).tilt(13.5, 0.0).hop(13.05, 0.3).pose(14, "happy").pose(18, "cheer")
A["Glitch"].pose(15.2, "happy").face(13.7, -1.25); A["Sprocket"].face(13.45, 2.9)        # side by side, both opened a little to the lens
for i, n in enumerate(("EmmaGim", "JackGim", "WilliamGim")): A[n].hop(13.4 + 0.3 * i, 0.25).pose(13.6 + 0.4 * i, "happy")
A["EmmaGim"].face(17.0, 2.9); A["JackGim"].face(17.6, 1.9)
A["Golem"] = golem(GF); town(A)
A.update({"Finx": Act(1.0, 5.0, 2.6), "Dagon": Act(1.6, 3.8, 2.6, "fly", z=1.2), "Axolotl": Act(2.2, 4.8, 2.6)})
def a(): core("clean"); recolour("Glitch", 4.0, COG_COL, 2.0); heal_cracks("Glitch", 4.0, COG_COL, 2.0); bits_off(4.0, 2.0)
cscene("cog_back", 22, "CORE", "void", A, [(1.0, "SPROCKET", "Cog? Are you in there?"), (6.4, "GLITCH", "Sprocket. You are late."), (9.0, "SPROCKET", "I am always late!"),
       (13.6, "GLITCH", "You still hum terribly."), (16.6, "SPROCKET", "That was you! You were the hummer!")],
       [(0, 3.6, "Sprocket", ("p", -6.98, 8.14, 1.1), 40), (3.6, 6.2, "Glitch", ("p", -3.66, 4.82, 1.1), 40), (6.2, 8.8, "Glitch", ("p", -3.85, 5.2, 1.0), 50),
        (8.8, 11.6, "Sprocket", ("p", -6.75, 7.95, 1.05), 50), (11.6, 15.6, (-4.5, 7.6, 0.55), ("p", -6.9, 4.9, 1.35), 32), (15.6, 20.4, (-4.6, 7.65, 0.55), ("p", -6.3, 5.6, 1.1), 42),
        (20.4, 22, KG, ("p", -2.4, 7.6, 1.15), 35)], after=a)
# 19. the Golem opens the ring
A = team(); A["Golem"] = golem(GF).go(1, 5, GOLEM_RING[0], GOLEM_RING[1], "walk").face(5.2, W_ + 0.3).pose(6, "point").pose(11, "stand")
A["Glitch"] = Act(COG_AT[0], COG_AT[1], -0.6); A["Sprocket"] = Act(-4.2, 7.3, N); town(A)
for n in KG: A[n].look(6, 18, 0, 0.3)
def a(): bits_off(); core("clean", portal=0.0); glowk(CR["portal"], 6, 0.0); glowk(CR["portal"], 9, PORTAL_ON); burst("CORE", (0, 26, 3), 7.0, (0.5, 0.95, 1.0), 24, 3.0, (0, -1, 0), 0.06, 1.6, 300)
cscene("ring_opens", 18, "CORE", "void", A, [(6.0, "GOLEM", "The ring opens for those who brought the light back."), (12.0, "WILLIAM", "That is our way home.")],
       [(0, 5.6, "Golem", ("p", -5.5, 13.0, 1.6), 30, 1.8), (5.6, 9.0, (2.5, 25, 3.0), ("p", 5.5, 14.5, 1.4), 26), (9.0, 11.8, (0.6, 26, 3.0), ("p", 0, 21.0, 1.2), 26),
        (11.8, 14) + CU("WilliamGim", -1), (14, 18, (0, 24, 3.0), ("p", -1.5, 3.6, 2.2), 35)], after=a)
# 20. goodbyes (at the ring, north of the heart)
def bye(side=False, face_k=So):
    A = {n: Act(x, y, face_k) for n, (x, y) in BYE_K.items()}
    for n, (x, y) in (BYE_SIDE if side else BYE_T).items(): A[n] = Act(x, y, N + (0.5 if x > 2.5 else -0.5 if x < -2.5 else 0.0))
    A["Golem"] = Act(GOLEM_RING[0], GOLEM_RING[1], W_ + 0.3); rest(A); return A
A = bye(); A.update({"Finx": Act(-3.3, 23.2, E, "sit"), "Dagon": Act(-4.6, 23.6, E, "sit"), "Axolotl": Act(-5.6, 22.6, E, "sit")})
A["Dot"].go(4, 5.2, -0.85, 22.2, "run").hop(5.4, 0.3).face(5.3, N); A["JackGim"].hop(13, 0.2)
def a(): core("clean", portal=PORTAL_ON); bits_off()
cscene("goodbyes", 26, "CORE", "void", A, [(1.0, "MAMA", "Look at you. Not one grey speck."), (5.4, "DOT", "Jack! Keep the sticker! You have to keep it now!"), (10.0, "JACK", "I will keep it forever, Dot."),
       (13.6, "NANA", "The founders went alone. You did not. Remember that, outside."), (18.4, "SLIME", "Farewell, loud ones! Be loud in your world too!"), (22.6, "MAYOR", "Is this a speech? Should I make a speech?")],
       [(0, 3.8, "Mama", ("p", -2.9, 24.7, 1.2), 50), (3.8, 5.2, (0, 22.6, 0.6), ("p", 2.8, 19.6, 1.9), 30), (5.2, 9.8, "Dot", ("p", -1.1, 25.0, 1.7), 45, 0.5), (9.8, 13.4, "JackGim", ("p", 0.4, 20.6, 1.5), 45),
        (13.4, 16.5, "NanaGloop", ("p", 3.3, 24.6, 1.2), 50), (16.5, 19.4, KG, ("p", 0.4, 20.4, 1.6), 32), (19.4, 23.2, "SlimeKing", ("p", 3.2, 24.4, 1.5), 28, 1.0),
        (23.2, 26, "MayorPip", ("p", 4.3, 23.9, 1.1), 50)], after=a)
# 21. the pets
A = bye(True); A.update({"Dagon": Act(0, 22.1, N, "sit"), "Axolotl": Act(1.7, 21.9, N, "sit"), "Finx": Act(-1.7, 21.9, N, "sit")})
A["Finx"].go(9, 10.4, -1.7, 22.6, "walk").pose(10.6, "happy"); A["Dagon"].hop(14, 0.25); A["Axolotl"].pose(17, "happy")
def a(): core("clean", portal=PORTAL_ON); bits_off()
cscene("pets_bye", 22, "CORE", "void", A, [(1.0, "EMMA", "They cannot come, can they."), (4.6, "WILLIAM", "Pets belong to the server. They would not exist out there."),
       (9.4, "EMMA", "Finx. Best partner ever. Look after Sprocket for me."), (14.0, "JACK", "Dagon. No sneezing on the Mayor."), (17.4, "WILLIAM", "Thank you, small pink doctor.")],
       [(0, 4.4, "EmmaGim", ("p", -0.9, 20.6, 1.0), 50), (4.4, 8.2, "WilliamGim", ("p", 0.9, 20.6, 1.0), 50), (8.2, 14.2, ["EmmaGim", "Finx"], ("p", 0.2, 20.8, 0.9), 45, 0.5),
        (14.2, 17.8, ["JackGim", "Dagon"], ("p", 1.0, 20.6, 0.9), 45, 0.45), (17.8, 20, ["WilliamGim", "Axolotl"], ("p", 0.3, 20.9, 0.9), 45, 0.45), (20, 22, (0, 23, 0.6), ("p", -3.0, 19.6, 2.2), 30)], after=a)
# 22. through the ring
A = bye(True, N); A.update({"Dagon": Act(0, 22.1, N, "sit"), "Axolotl": Act(1.7, 21.9, N, "sit"), "Finx": Act(-1.7, 22.6, N, "sit")})
for i, n in enumerate(("EmmaGim", "JackGim", "WilliamGim")): A[n].go(3 + 0.6 * i, 8 + 0.6 * i, (-0.5, 0, 0.5)[i], 25.8, "walk")
def a():
    bits_off(); core("clean", portal=PORTAL_ON); burst("CORE", (0, 26, 3), 9.0, (0.5, 0.95, 1.0), 30, 3.0, (0, -1, 0.2), 0.06, 2.0, 400)
    for i, n in enumerate(("EmmaGim", "JackGim", "WilliamGim")): shrink(n, 8 + 0.6 * i)
cscene("through", 16, "CORE", "void", A, [(1.0, "JACK", "On three. One, two..."), (4.4, "EMMA", "Three!")],
       [(0, 4.2, (0, 23.5, 0.6), ("p", 0.3, 25.7, 1.2), 22), (4.2, 11.5, (0, 25.2, 1.1), ("p", 0.0, 19.9, 2.0), 35), (11.5, 16, ["Dagon", "Finx", "Axolotl"], ("p", 0.3, 24.8, 0.7), 35, 0.4)], after=a)
# 23. the lab at midnight (the sheet is off the ring; the three stand on its dais)
A = {"Jack": Act(5.0, 4.6, So, "stand", z=0.25), "William": Act(4.0, 4.4, So + 0.4, "stand", z=0.18), "Emma": Act(6.0, 4.4, So - 0.4, "stand", z=0.18)}
for n in ("Jack", "William", "Emma"): A[n].pose(0, "scared").pose(3, "stand")
A["Jack"].pose(6.6, "phone"); A["Emma"].face(10, W_ + 0.4); A["William"].face(12, E)
def a():
    lights(LB["lights"], 150); hold(LB["sheet"], "scale", (0, 0, 0)); p = LB["portal"]; keyv(p, "scale", ST.fr(0), (1, 1, 1)); keyv(p, "scale", ST.fr(2.0), (0.001,) * 3); glowk(p, 0, 4.0); glowk(p, 2.0, 0.0)
    glowk(LB["ring_glow"], 0, 4.0); glowk(LB["ring_glow"], 4, 0.6)
cscene("lab", 22, "LAB", "night", A, [(3.0, "WILLIAM", "Hands. I have hands."), (5.6, "EMMA", "We are back. We are actually back."), (9.2, "MOM", "Jack? Jack, it is midnight. Where are you?"),
       (13.4, "JACK", "I am okay, Mom. I am with friends."), (16.6, "MOM", "Friends? At midnight? Come home. Now."), (19.6, "JACK", "Coming.")],
       [(0, 3.4, (5.0, 4.6, 1.15), ("p", 5.0, 0.9, 1.5), 28), (3.4, 6.2, "Emma", ("p", 4.6, 2.5, 1.3), 45, 0.95), (6.2, 9.0, "Jack", ("p", 5.9, 2.2, 1.3), 50, 1.0), (9.0, 12.0, (5.0, 4.5, 1.2), ("p", 5.6, 1.2, 1.5), 32),
        (12.0, 14.9, "Jack", ("p", 4.2, 2.3, 1.3), 55, 1.0), (14.9, 18.2, "Emma", ("p", 5.2, 2.4, 1.3), 50, 0.95), (18.2, 22, "Jack", ("p", 5.6, 2.4, 1.3), 42, 0.95)], after=a)
# 24. next day: the stinger
SEAT = gs.SEATS[5]
bpy.context.view_layer.update()
SCR = min(CL["screens"], key=lambda o: (o.matrix_world.translation - Vector((ORG["CLASS"][0] + SEAT[0], ORG["CLASS"][1] + SEAT[1], 0))).length) if CL["screens"] else None
SP = (SCR.matrix_world.translation - Vector(ORG["CLASS"])) if SCR else Vector((SEAT[0], SEAT[1] + 0.3, 0.8))
SX, SY = SEAT[0], SEAT[1] - 0.02                        # ep9 fix: on the chair (was 0.45 behind it, so the chair back hid every face)
A = {"Jack": Act(SX, SY, N, "sit"), "Emma": Act(SX - 2.0, SY, N - 0.35, "sit"), "William": Act(SX + 2.0, SY, N + 0.35, "sit")}      # the two neighbours half-turned toward Jack
A["Emma"].face(7.5, N - 0.75).tilt(7.5, 0.08).tilt(8.4, 0.0); A["William"].face(7.9, N + 0.75).tilt(7.9, 0.1).tilt(9.0, 0.0)         # they lean round to his screen, each on their own beat
A["Dot"] = Act(SP.x, SP.y - 0.02, So, z=SP.z - 0.07).hop(9, 0.04).hop(10, 0.04).hop(11, 0.04)
A["Jack"].look(6, 11.4, 0, -0.2).tilt(11.5, -0.14).tilt(12.5, 0.0).look(12.6, 15.6, 0, -0.2).look(15.9, 17.6, 0.6, 0.0).look(17.9, 20, -0.6, 0.0)     # a take when Dot waves, then a look to each friend
def a():
    lights(CL["lights"], 80); r = GIM["Dot"]["root"]; s0 = r.scale[0]
    for f in range(ST.f0, ST.f1 + 1): keyv(r, "scale", f, (0.14 * s0,) * 3)
cscene("stinger", 20, "CLASS", "dawn_in", A, [(1.0, "EMMA", "Did that really happen?"), (3.6, "WILLIAM", "My calculator says yes."), (7.0, "JACK", "Guys. Guys, look at my screen."),
       (11.4, "DOT", "Hi Jack! It is a day off! Come visit!"), (15.6, "JACK", "...Same time next week?")],
       [(0, 2.4, "Emma", ("p", SX - 1.1, SY + 1.65, 1.05), 45, 0.7), (2.4, 6.6, "William", ("p", SX + 1.1, SY + 1.65, 1.05), 45, 0.7), (6.6, 9.9, "Jack", ("p", SX + 0.95, SY + 1.6, 1.05), 50, 0.7),
        (9.9, 15.6, (SP.x, SP.y, SP.z), ("p", SP.x + 0.02, SP.y - 0.21, SP.z + 0.01), 16),          # the screen insert sits between Jack's face and the lid (he is on his chair now)
        (15.6, 20, (SX, SY, 0.75), ("p", SX, SY + 3.5, 1.5), 24)], after=a)                    # last wide: all three in frame across the row
# 25. end credits (the only credits in the movie besides the opening): Gimtopia waves goodbye by the open ring
# ep9 fix: restaged south of the heart, close to the lens, in a loose arc facing a three-quarter camera; the heart and the ring glow
# (dimmed, so the white titles read) behind them. Everyone waves on their own beat.
CF = -2.03                                              # facing the credits camera
CRED = {"Mama": (-2.43, 11.18), "Pops": (-1.27, 10.61), "NanaGloop": (0.07, 10.17), "MayorPip": (1.24, 9.37), "Sprocket": (2.49, 8.75), "Glitch": (3.70, 8.16), "Dot": (-0.64, 8.96)}
A = {}
for i, (n, (x, y)) in enumerate(CRED.items()):
    A[n] = Act(x, y, CF + (0.12 if i % 2 else -0.1), ("stand", "happy", "cheer")[i % 3])
    for k in range(4): A[n].hop(1.3 + 1.37 * i % 5.5 + k * (6.3 + 0.55 * (i % 3)), 0.18 + 0.05 * ((i + k) % 3))
    A[n].pose(5.5 + 1.9 * i % 7, "cheer").pose(11 + 1.3 * i % 6, "happy").pose(19 + 1.7 * i % 7, "cheer").pose(27.5 + 0.4 * i, "happy")
A["SlimeKing"] = Act(-1.6, 13.33, CF, "happy").pose(7, "cheer").pose(12, "happy").pose(22, "cheer").pose(27, "happy")
A["Golem"] = Act(-3.13, 15.2, CF - 0.1).pose(3, "cheer").pose(8, "stand").pose(18, "cheer").pose(23, "stand")
A.update({"Dagon": Act(-2.93, 10.64, CF, "fly", z=1.6), "Axolotl": Act(1.29, 7.9, CF, "happy"), "Finx": Act(-2.29, 9.67, CF, "sit")})
A["Finx"].pose(9, "happy").pose(16, "sit"); A["Dagon"].go(10, 13, -3.5, 9.9, "fly", z=1.9).go(20, 23, -2.93, 10.64, "fly", z=1.6); A["Axolotl"].hop(6.2, 0.15).hop(14.8, 0.15).hop(24.1, 0.15)
import gk_direct; gk_direct.KEEP.add(("end_credits", 0))
def credit_r(*a_, dx=0.22, **k_):                       # the same titles, set in the empty right third (clear of the Golem and the heart)
    before = set(cam.children); credit(*a_, **k_)
    for o in set(cam.children) - before: o.location.x += dx
def a():
    core("clean", portal=0.2); glowk(CR["heart"], 0, 0.3); bits_off()
    for p_ in CR["pillars"]: glowk(p_, 0, 0.6)
    credit_r([("GIMKIT: THE MOVIE", 1.7)], 1, 7, size=0.075, y=0.13, dx=0.2)       # at dx 0.3 and size 2.0 the right edge cut it
    credit_r([("A Nightshade Entertainment film", 1.0)], 8, 13, size=0.075, y=0.15)
    credit_r(size=0.075, lines=[("Directed by", 0.7), ("Aaron Liu", 1.2)], t0=14, t1=20, y=0.17)
    credit_r([("A fan film  -  not affiliated with Gimkit", 0.8)], 21, 26, size=0.075, y=0.15)
    credit_r([("The End", 1.6)], 27, 31.9, size=0.075, y=0.15)
shot("end_credits", 32, "CORE", [(0, (-3.5, 1.8, 1.25), (0.3, 9.5, 1.5), 26), (32, (-2.5, 3.3, 1.35), (0.3, 9.5, 1.5), 26)], A, "void", [], after=a)     # slow eased push-in on the cast (was 14 m away, cast tiny behind the heart)
S.render.resolution_y = 804                             # ep9: 2.39:1 (1920x804); cameras fit horizontally, so the frame is the old one cropped top and bottom
