# Episode 6 "Pets and Brains": ch.11 Companions, ch.12 Trivia Gate. Starts on hand-off 5->6, ends on 6->7.
import gk_sets3 as g3
SET_LIST = [("GATE", g2.gate, (0, 0, 0)), ("PETPARK", g3.petpark, (300, 0, 0)), ("ARENA", gs.arena, (600, 0, 0))]
GIMS = [gc.JACK_GIM, gc.WILL_GIM, gc.EMMA_GIM] + [g for g in gc.NAMED if g[0] in ("Sprocket", "QuizmasterQ")] + [g for g in gc.NAMED2 if g[0].startswith("Fogged")]
PETS = ["dagon", "axolotl", "finx"]
S.render.resolution_y = 804                                     # 2.39:1 scope frame (1920 x 804), the film standard; the shared runner still sets 16:9
# ==== SHOTS
GT = SETS["GATE"][1]; PP = SETS["PETPARK"][1]; AR = SETS["ARENA"][1]
gs.area(SETS["ARENA"][0], (0, 6.4, 1.9), 2.0, 260, (0.75, 0.9, 1.0), rot=(-1.35, 0, 0), name="ep6_q_rim"); gs.area(SETS["ARENA"][0], (-2.2, 1.0, 2.6), 2.0, 300, (1.0, 0.92, 0.85), rot=(0.9, 0, -2.4), name="ep6_q_key")
for b_ in AR["bolts"]: b_.scale = (0, 0, 0)                     # the collect-mode energy bolts are not part of this quiz and float in front of the close shots
KG = ["JackGim", "WilliamGim", "EmmaGim"]; FG = ["Fogged1", "Fogged2", "Fogged3", "Fogged4"]
NEST = PP["nests"]
SET_OF = {}                                                      # shot name -> the one set it is filmed on
_shot_all = shot
def shot(name, secs, setk, cam, *a_, **k_):
    SET_OF[name] = setk; r_ = _shot_all(name, secs, setk, cam, *a_, **k_)
    if not (ONLY and name not in ONLY): dof(cam)                 # every shot gets depth of field keyed per camera hold
    return r_
def sets_on_layers():
    """Only the set a shot is filmed on exists during that shot: every other set root is scaled to zero (constant keys),
    so no set ever shows in another set's shots (director's note 5). Lights of hidden sets are switched off too."""
    f = 1; spans = []
    for nm, secs in SHOTS: spans.append((f, f + secs * 24 - 1, SET_OF.get(nm))); f += secs * 24
    for k in SETS:
        R = SETS[k][0]; on0 = R.scale.copy()
        lts = [o for o in R.children_recursive if o.type == "LIGHT"]
        for f0, f1, sk in spans:
            R.scale = on0 if sk == k else (0, 0, 0); R.keyframe_insert("scale", frame=f0)
            for L in lts: L.hide_render = sk != k; L.keyframe_insert("hide_render", frame=f0)
        R.scale = on0
        for o in [R] + lts:
            if o.animation_data and o.animation_data.action:
                for fc in o.animation_data.action.fcurves:
                    if fc.data_path in ("scale", "hide_render"):
                        for kp in fc.keyframe_points: kp.interpolation = "CONSTANT"
def body_mats(name):
    g = GIM[name]["g"]; out = []
    for o in [g.body_obj] + list(g.feet):
        if not o.get("own"):
            m = o.material_slots[0].material.copy(); o.material_slots[0].link = "OBJECT"; o.material_slots[0].material = m; o["own"] = 1
        out.append(next(n for n in o.material_slots[0].material.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"])
    return out
Q_COL = [tuple(s.default_value) for s in body_mats("QuizmasterQ")]
def q_colour(t_back=None):
    """Quizmaster Q is fog-purple; from shot time t_back he gets his own colour back over one second."""
    for s, c in zip(body_mats("QuizmasterQ"), Q_COL):
        s.default_value = (0.32, 0.22, 0.42, 1); s.keyframe_insert("default_value", frame=ST.f0)
        if t_back is not None:
            s.keyframe_insert("default_value", frame=ST.fr(t_back)); s.default_value = c; s.keyframe_insert("default_value", frame=ST.fr(t_back + 1.0))
def burst(setk, pos, t, col=(1.0, 0.5, 0.15), n=9, reach=1.4, dirn=(0, 1, 0), size=0.07, life=0.9, seed=1):
    """Glowing sparks thrown from pos at shot time t (fire sneeze, Finx's dash trail, hits)."""
    R = SETS[setk][0]; r = random.Random(seed)
    for i in range(n):
        o = g3.prim("sphere", (size,) * 3, pos, g3.glow(col, 9), R, segs=8)
        d = Vector(dirn).normalized() * reach + Vector((r.uniform(-0.5, 0.5), r.uniform(-0.5, 0.5), r.uniform(-0.1, 0.6))) * reach * 0.6
        at(o, "location", t, pos); at(o, "location", t + life, tuple(Vector(pos) + d)); appear(o, t, t + life)
def halo(setk, pos, t0, t1, col=(0.5, 1.0, 0.8), r=0.55):
    o = g3.prim("sphere", (r,) * 3, pos, g3.glow(col, 2.5), SETS[setk][0], segs=24); appear(o, t0, t1); return o
def SL(): return (ST.f1 - ST.f0 + 1) / 24.0                     # length of the current shot in seconds
def panel(steps, sub=()):
    """Question panel text: steps = [(t, text)], each shown until the next (never past the end of this shot)."""
    R = SETS["ARENA"][0]
    for lst, pos, big, col in ((steps, (0, 5.55, 3.72), 0.74, (1, 1, 1)), (sub, (0, 5.55, 2.62), 0.4, (1.0, 0.9, 0.4))):
        for i, (t, s_) in enumerate(lst):
            if not s_: continue
            if len(s_) > 16 and " " in s_:
                sp = min((k for k, c in enumerate(s_) if c == " "), key=lambda k: abs(k - len(s_) / 2)); s_ = s_[:sp] + "\n" + s_[sp + 1:]
            size = min(big, 5.4 / (0.6 * max(len(l) for l in s_.split("\n"))), 0.56 if "\n" in s_ else 9)
            o = g3.text(s_, pos, size, R, g3.glow(col, 2.5), rot=(N, 0, 0)); appear(o, t, min(lst[i + 1][0] - 0.01 if i + 1 < len(lst) else 999, SL() - 0.02))
TILE_COL = ((0.9, 0.22, 0.22), (0.22, 0.45, 0.95), (0.98, 0.75, 0.15), (0.25, 0.72, 0.35))     # A red, B blue, C yellow, D green: same order as the floor pads
def qscreen(rnd, q, answers, right, t_q, t_ans, score0, score1, t_end=None, secs=20, stamp="CORRECT  +150"):
    """The big screen as a real Gimkit question screen: round counter and countdown timer along the top, the
    question, four coloured answer tiles (2 x 2) with their answers; at t_ans the right tile flares, the others go dark,
    and the stamp replaces the question. Replaces the plain text panel for the quiz rounds."""
    R = SETS["ARENA"][0]; end = min(t_end or 999, SL() - 0.02); y = 5.54
    def tx(s_, x, z, size, col, t0, t1, e=2.6):
        o = g3.text(s_, (x, y - 0.01, z), size, R, g3.glow(col, e), rot=(N, 0, 0)); appear(o, t0, t1); return o
    tx("ROUND %d / 5" % rnd, -2.35, 4.38, 0.17, (0.85, 0.85, 1.0), 0, end)
    tx(score0, 0, 4.38, 0.17, (1.0, 0.9, 0.4), 0, t_ans); tx(score1, 0, 4.38, 0.17, (1.0, 0.9, 0.4), t_ans, end)
    for k in range(int(t_ans - t_q) + 1):                       # timer counts down one second at a time from secs, stops at the answer
        tx("0:%02d" % max(0, secs - k), 2.55, 4.38, 0.2, (1, 1, 1) if secs - k > 5 else (1.0, 0.4, 0.3), t_q + k if k else 0, min(t_q + k + 1 - 0.01, t_ans - 0.01) if k < int(t_ans - t_q) else end)
    s_ = q if len(q) <= 18 else q[:min((k for k, c in enumerate(q) if c == " "), key=lambda k: abs(k - len(q) / 2))] + "\n" + q[min((k for k, c in enumerate(q) if c == " "), key=lambda k: abs(k - len(q) / 2)) + 1:]
    tx(s_, 0, 3.78, 0.34 if "\n" not in s_ else 0.26, (1, 1, 1), t_q, t_ans - 0.01); tx(stamp, 0, 3.78, 0.38, (0.55, 1.0, 0.55), t_ans, end, 4.0)
    for i, (a_, c) in enumerate(zip(answers, TILE_COL)):
        x = -1.52 if i % 2 == 0 else 1.52; z = 3.12 if i < 2 else 2.52
        m = g3.glow(c, 1.6); tile = g3.prim("cube", (1.42, 0.02, 0.26), (x, y + 0.02, z), m, R, bevel=0.04); appear(tile, 0, end)
        ekey(m, ST.f0, 0.0); ekey(m, ST.fr(t_q) - 1, 0.0); ekey(m, ST.fr(t_q) + 4, 1.6); ekey(m, ST.fr(t_ans), 1.6); ekey(m, ST.fr(t_ans) + 3, 6.0 if i == right else 0.15)
        tc = (0.12, 0.1, 0.05) if i == 2 else (1, 1, 1); te = 0.0 if i == 2 else 3.0
        tx("ABCD"[i], x - 1.2, z, 0.22, tc, t_q, end, te); tx(a_, x + 0.1, z, 0.28, tc, t_q, end, te)
def q_fog(t0=0, t1=999):
    R = SETS["ARENA"][0]; r = random.Random(7)
    for i in range(10):
        o = g3.prim("cube", (0.06,) * 3, (r.uniform(-0.6, 0.6), 4.6 + r.uniform(-0.5, 0.5), r.uniform(0.4, 1.3)), g3.glow((0.6, 0.15, 0.9), 6), R)
        appear(o, t0, min(t1, SL() - 0.02))
def arena_base(pads=()):
    lights(AR["lights"], 600); glowk(AR["panel"], 0, 1.0)
    for i, (t, k) in enumerate(pads): glowk(AR["pads"][k], t - 0.01, 0.6); glowk(AR["pads"][k], t + 0.2, 6.0); glowk(AR["pads"][k], t + 2.5, 1.5)
def park():
    lights(PP["lights"], 300)
def SCORE(us, them): return "US %d   -   FOG %d" % (us, them)
def kids_at_pads(): return {"JackGim": Act(-1.8, 1.0, N), "WilliamGim": Act(-3.0, 1.0, N), "EmmaGim": Act(-0.6, 1.0, N)}
FOGX = [1.0, 2.3, 3.6, 4.9]
def fog_at_pads():
    return {n: Act(FOGX[i], 1.0, N) for i, n in enumerate(FG)}
def pets_behind():
    return {"Finx": Act(-2.4, -0.1, N, "sit"), "Dagon": Act(-1.2, -0.2, N, "sit"), "Axolotl": Act(-3.4, -0.1, N, "sit")}
def contest(extra=None):
    A = kids_at_pads(); A.update(fog_at_pads()); A.update(pets_behind()); A["QuizmasterQ"] = Act(0, 4.4, So); A["Sprocket"] = Act(-4.7, 0.2, N - 0.3)
    if extra: extra(A)
    return A
def K(end, *holds):
    """Camera holds with hard cuts between them: (t0, cam, target, lens[, cam_end, target_end]); each runs to the next one's t0 (the last to end).
    A hold with no end position drifts in very slightly so no frame is dead still."""
    ks = []
    for i, h in enumerate(holds):
        t1 = holds[i + 1][0] if i + 1 < len(holds) else end; p0, q0, ln = h[1], h[2], h[3]
        p1 = h[4] if len(h) > 4 else tuple(Vector(p0) + (Vector(q0) - Vector(p0)) * 0.06); q1 = h[5] if len(h) > 5 else q0
        if i: ks.append(None)
        ks += [(h[0] + (0.03 if i else 0.0), p0, q0, ln), (t1, p1, q1, ln)]
    return cut(ks)
import gk_direct
NAMES = "through halfmap rustle finx dagon axolotl names tricks fog_attack pets_fight after_fight onward arena_door q_reveal rules round1 round2 round3 freeze huddle final_q win q_snaps q_warning regroup".split()
LET = {("halfmap", 0), ("halfmap", 1), ("halfmap", 3), ("rustle", 3), ("finx", 4), ("dagon", 2), ("dagon", 4), ("axolotl", 5), ("names", 1), ("names", 2), ("names", 3), ("names", 4),
       ("tricks", 0), ("tricks", 1), ("tricks", 4), ("tricks", 6), ("fog_attack", 1), ("fog_attack", 2), ("fog_attack", 4), ("pets_fight", 2), ("pets_fight", 3), ("pets_fight", 5),
       ("onward", 1), ("onward", 2), ("arena_door", 1)}      # holds where the camera director's re-aim looked better than the hand framing
gk_direct.KEEP |= {(n, i) for n in NAMES for i in range(12)} - LET
HAND = ((0, -6.6, 2.2), (0, 3.0, 1.6), 30)                       # the hand-off 6->7 framing (episode 7 opens on the same)
def REV(x=0.0, y=-5.2, z=2.6, lens=28): return ((x, y - 0.9, z + 0.4), (0, 4.8, 2.3), lens, (x * 0.7, y + 0.5, z + 0.1), (0, 4.8, 2.4))   # slow push toward the screen                     # over the contestants to Q and the whole question screen (fits the 2.39 frame)
Q_C1 = ((0.25, 0.2, 0.95), (0, 4.4, 0.52), 55); Q_C2 = ((-0.3, 0.2, 0.95), (0, 4.4, 0.52), 55)      # Q from between the contestants (their eye line), with headroom
def MED(x, y=1.0, side=0.3, d=3.0, lens=35, push=0.0, two=None):
    """Contestant medium shot from in front (the screen side), eye level, 3/4 turned by side (rad), framed with
    headroom for the 2.39 frame. two: x of a second contestant to hold in a two-shot. push: metres of slow push-in."""
    cx = x if two is None else (x + two) / 2; dd = d if two is None else d + 0.25 * abs(two - x)
    cam = (cx + dd * math.sin(side), y + dd * math.cos(side), 0.85); tgt = (cx, y, 0.42)
    if math.hypot(cam[0], cam[1] - 4.4) < 1.3: cam = (cx - dd * math.sin(side), cam[1], cam[2])      # never put the lens in (or right behind) Q
    if math.hypot(cam[0], cam[1] - 4.4) < 1.3: cam = (cam[0] + (1.3 if cam[0] >= 0 else -1.3), cam[1], cam[2])
    if not push: return cam, tgt, lens
    c1 = tuple(c + (t_ - c) * push / dd for c, t_ in zip(cam, tgt)); c1 = (c1[0], c1[1], 0.7)
    return cam, tgt, lens, c1, tgt
def dof(keys_):
    """Depth of field per camera hold: shallow (f/2.8) on lenses of 45 mm and up, deep on the wides. Keys hold constant to the next cut."""
    C = S.camera.data; C.dof.use_dof = True
    for k_ in keys_:
        if k_ is None: continue
        t_, p_, q_, l_ = k_; fr_ = ST.fr(t_)
        C.dof.focus_distance = (Vector(q_) - Vector(p_)).length; C.dof.aperture_fstop = 2.8 if l_ >= 45 else 11.0
        C.dof.keyframe_insert("focus_distance", frame=fr_); C.dof.keyframe_insert("aperture_fstop", frame=fr_)

# =================================================================== CHAPTER 11: COMPANIONS
# 1. through the gate (hand-off 5->6 held)
A = stand({"EmmaGim": (-1.2, 7.4, So), "JackGim": (0, 7.4, So), "WilliamGim": (1.2, 7.4, So), "Sprocket": (2.7, 7.6, So)})
for n in KG + ["Sprocket"]: A[n].face(3, N)
A["JackGim"].go(4, 11.5, 0, 13.5, "walk"); A["EmmaGim"].go(4.8, 12.5, -0.55, 13.0, "walk"); A["WilliamGim"].go(5.4, 13, 0.55, 13.2, "walk"); A["Sprocket"].go(8.4, 13.9, 0.3, 11.8, "walk")
def a():
    for i, d in enumerate(GT["door"]): x0 = d.location.x; keyv(d, "location", 1, (x0 + (-1.45 if i == 0 else 1.45), d.location.y, d.location.z))
    glowk(GT["door_glow"], 0, 1.4); lights(GT["lights"][:4], 800); lights(GT["lights"][4:], 300)
    R_ = SETS["GATE"][0]                                         # key + rim where the walk really happens (the set's own lights sit by the turnstiles at y 0-1.4)
    gs.area(R_, (-2.6, 6.2, 3.6), 3.0, 900, (1.0, 0.95, 0.9), rot=(0.75, 0, -0.6), name="ep6_key")
    gs.area(R_, (0, 11.4, 2.6), 2.5, 500, (1.0, 0.75, 0.45), rot=(-1.2, 0, 0), name="ep6_rim")
scene("through", 14, "GATE", "backstage", A, [(2.0, "SPROCKET", "Okay. Stay close. Do not touch the unloaded bits.")],
      keys=K(14, (0, (0, 2, 1.0), (0, 7.4, 0.5), 35, (0, 2.5, 1.0), (0, 7.4, 0.5)),
             (3.2, (-3.5, 9.4, 1.2), (0.3, 7.6, 0.6), 28, (-3.5, 9.4, 1.2), (0.0, 8.8, 0.6)),
             (7.6, (-1.6, 4.6, 1.0), (0, 10.4, 0.9), 30, (-1.3, 5.6, 1.15), (0, 10.4, 1.2))), after=a)     # follow them through the door (the old dolly from y 2 sat in the gate's signage: white frames)
# 2. the half-loaded map
A = trio(0, 0.8, N, dx=1.2); A["Sprocket"] = Act(1.8, 1.4, N)
A["JackGim"].go(1, 9, 0, 4.5, "walk"); A["WilliamGim"].go(1.15, 9.15, 1.2, 4.1, "walk"); A["EmmaGim"].go(1.3, 9.3, -1.2, 4.1, "walk"); A["Sprocket"].go(1.4, 9, 2.0, 4.8, "walk").face(9.4, W_)
for n in KG: A[n].look(9, 20, 0, 0.4)
scene("halfmap", 20, "PETPARK", "day", A, [(1.0, "SPROCKET", "Pet park. Half loaded. Nobody finished it."), (6.0, "EMMA", "The ground is see-through."),
      (9.6, "WILLIAM", "It is wireframe. Somebody stopped building mid-polygon."), (14.6, "SPROCKET", "Wild pets live here. They are friendly. Mostly.")],
      keys=K(20, (0, (-1.6, 8.6, 1.5), (0.5, 1.6, 0.6), 30, (-1.6, 8.6, 1.5), (0.5, 3.6, 0.6)),
             (6.6, (-2.9, 8.0, 0.9), (-1.2, 3.3, 0.55), 50, (-2.9, 8.0, 0.9), (-1.2, 4.1, 0.55)),
             (9.2, (0.3, 8.2, 1.0), (1.2, 4.1, 0.55), 50),
             (13.0, (-3.3, 8.0, 1.4), (0.5, 4.4, 0.55), 35)), after=park)
# 3. rustle
A = stand({"JackGim": (0, 4.5, N), "WilliamGim": (1.2, 4.1, N), "EmmaGim": (-1.2, 4.1, N), "Sprocket": (2.0, 4.8, W_)})
A["Finx"] = Act(-6, 9, E).go(5, 7.3, 4.8, 6.9, "run").go(9, 11, -6, 8.4, "run")
for n in KG: A[n].pose(5.5, "scared").pose(9, "stand")
A["EmmaGim"].look(6, 12, 0.8)
def a(): park(); burst("PETPARK", (0.4, 7.5, 0.3), 6.3, (0.95, 0.7, 0.3), 6, 0.8, (1, 0, 0), 0.04, 0.6, 2)
scene("rustle", 16, "PETPARK", "day", A, [(1.0, "WILLIAM", "Did the bush just move?"), (7.0, "JACK", "Whoa! What was that?"), (11.4, "EMMA", "Something fast. Orange. With a tail.")],
      keys=K(16, (0, (-2.4, 8.3, 1.1), (0.3, 4.4, 0.55), 35),
             (4.8, (0.4, 9.9, 0.8), (0.3, 4.4, 0.55), 28),
             (9.0, (-0.8, 5.9, 0.5), (4.8, 6.9, 0.3), 35, (-1.0, 5.9, 0.5), (-6, 8.4, 0.3)),
             (11.2, (-3.0, 7.6, 0.9), (-1.2, 4.1, 0.55), 50)), after=a)
# 4. Finx picks Emma
A = stand({"JackGim": (0, 4.5, N), "WilliamGim": (1.2, 4.1, N), "EmmaGim": (-1.2, 4.1, N), "Sprocket": (2.0, 4.8, W_)})
A["Finx"] = Act(-4, 8, So).go(1, 4, -1.6, 5.8, "walk").go(5, 9, -0.2, 5.5, "walk").go(9.5, 13, -1.3, 5.3, "walk").face(13.2, So).pose(14, "sit").pose(19, "happy")
A["EmmaGim"].face(2, N + 0.5).pose(16, "cheer").pose(18, "stand")
scene("finx", 24, "PETPARK", "day", A, [(2.0, "SPROCKET", "Nobody move. It is a Finx. They never come this close."), (8.0, "JACK", "It is sniffing everybody."), (12.2, "WILLIAM", "Judging us, more like."),
      (15.2, "EMMA", "Hi. Hi there. Do you want to come with us?"), (20.0, "SPROCKET", "It picked you. Pets pick you, not the other way round.")],
      keys=K(24, (0, (-1.4, 9.4, 1.5), (-0.8, 5.0, 0.4), 30),
             (5.0, (2.6, 7.6, 0.6), (-0.6, 5.0, 0.4), 40),
             (9.9, (-0.6, 7.3, 0.9), (0.7, 4.2, 0.55), 45),
             (14.5, (-4.8, 5.4, 0.7), (-1.25, 4.7, 0.45), 50),
             (19.2, (-0.8, 7.0, 0.9), (2.0, 4.8, 0.55), 50)), after=park)
# 5. Dagon sneezes on Jack
A = stand({"JackGim": (0, 4.5, N), "WilliamGim": (1.2, 4.1, N), "EmmaGim": (-1.2, 4.1, N), "Sprocket": (2.0, 4.8, W_)})
A["Finx"] = Act(-1.3, 5.3, So, "sit")
A["Dagon"] = Act(-4.5, 7.5, E, "fly", z=1.0).go(1, 6, -0.2, 5.7, "fly").face(6.2, So).go(12, 15, 0.4, 5.5, "fly", z=0).pose(15.2, "sit")
A["JackGim"].look(6, 10, 0, 0.5).tilt(9.2, 0.7).tilt((9.2) + 0.6, 0.0).pose(10.4, "stand").hop(17, 0.2)
def a(): park(); burst("PETPARK", (-0.2, 5.4, 1.55), 9.0, seed=3, dirn=(0.1, -1, -0.5))
scene("dagon", 22, "PETPARK", "day", A, [(2.0, "JACK", "Dragon! Tiny dragon! Is it a dragon?"), (6.6, "SPROCKET", "Dagon. Do not make it nervous."), (8.0, "JACK", "Hey buddy, I am super calm—"),
      (11.6, "WILLIAM", "It sneezed fire on you."), (13.4, "JACK", "It sneezed fire on me! It likes me!"), (18.4, "EMMA", "It is sitting on your foot. It definitely likes you.")],
      keys=K(22, (0, (1.8, 8.4, 1.4), (-0.6, 5.2, 1.0), 28),
             (6.4, (-4.8, 5.6, 1.0), (-0.2, 4.8, 1.1), 32),
             (10.6, (2.6, 8.0, 1.0), (0.5, 4.4, 0.6), 40),
             (14.9, (-0.9, 7.6, 0.5), (0.15, 4.9, 0.45), 50),
             (18.2, (-2.9, 7.4, 0.9), (-1.2, 4.1, 0.55), 50)), after=a)
# 6. Axolotl heals William
A = stand({"JackGim": (0, 4.5, N), "EmmaGim": (-1.2, 4.1, N), "Sprocket": (2.0, 4.8, W_)})
A["Finx"] = Act(-1.3, 5.3, So, "sit"); A["Dagon"] = Act(0.4, 5.5, So, "sit")
A["WilliamGim"] = Act(1.2, 4.1, N).go(1, 2.1, 3.3, 4.3, "walk").go(2.1, 3.2, 3.4, 6.0, "walk").tilt(3.4, 0.7).tilt((3.4) + 0.6, 0.0).pose(5, "scared").pose(16, "stand")
A["Axolotl"] = Act(4.6, 7.2, W_).go(6, 11, 4.1, 6.8, "walk").face(11.2, W_ + 0.7).pose(14, "happy")
A["EmmaGim"].face(7.4, E + 0.45)
def a(): park(); halo("PETPARK", (3.75, 6.4, 0.2), 12.4, 16.5, r=0.11)
scene("axolotl", 24, "PETPARK", "day", A, [(1.6, "WILLIAM", "I am going to measure the polygon edge—"), (4.4, "WILLIAM", "Ow. Scraped. Mathematically unlucky."),
      (8.0, "EMMA", "William, look. Behind you."), (12.6, "SPROCKET", "An axolotl. They heal."), (17.4, "WILLIAM", "It does not hurt anymore. Thank you, small pink doctor."),
      (21.4, "JACK", "Three pets. Three of us. That is not a coincidence.")],
      keys=K(24, (0, (2.8, 8.7, 2.2), (1.8, 4.4, 0.5), 28, (2.8, 8.7, 2.2), (3.2, 5.6, 0.5)),
             (4.2, (4.9, 8.5, 0.8), (3.4, 6.0, 0.55), 40),
             (7.8, (0.6, 7.6, 1.0), (-0.9, 4.3, 0.55), 45),
             (11.0, (1.9, 8.3, 0.6), (3.7, 6.4, 0.35), 50),
             (15.9, (4.0, 9.6, 1.0), (3.7, 6.5, 0.3), 45),
             (20.0, (-0.3, 8.2, 0.9), (0, 4.6, 0.55), 45)), after=a)
# 7. names
A = stand({"JackGim": (0, 4.5, So), "WilliamGim": (1.4, 4.4, So), "EmmaGim": (-1.4, 4.4, So), "Sprocket": (3.0, 3.4, W_)})
A["Finx"] = Act(-1.4, 3.3, So, "sit"); A["Dagon"] = Act(0, 3.3, So, "sit"); A["Axolotl"] = Act(1.4, 3.3, So, "sit")
A["Dagon"].hop(10, 0.2); A["Finx"].pose(12, "happy"); A["Axolotl"].pose(15, "happy")
scene("names", 22, "PETPARK", "day", A, [(1.0, "SPROCKET", "Pets in Gimtopia give you a power. Every pet a different one."), (6.6, "JACK", "Mine sneezes fire. Best power."),
      (9.6, "EMMA", "Mine is fast. Really fast."), (12.4, "WILLIAM", "Mine heals. Which you will all need, statistically."), (17.0, "SPROCKET", "And they only follow you if you look after them.")],
      keys=K(22, (0, (-2.8, -0.8, 1.3), (0.5, 3.9, 0.5), 32, (-2.4, -0.2, 1.2), (0.5, 3.9, 0.5)),
             (8.2, (0.5, 0.5, 0.7), (0, 4.0, 0.5), 50),
             (11.2, (-2.0, 0.6, 0.7), (-1.4, 3.9, 0.5), 50),
             (14.0, (1.9, 0.6, 0.7), (1.4, 3.9, 0.5), 50),
             (17.4, (-0.5, 1.0, 0.9), (3.0, 3.4, 0.55), 50)), after=park)
# 8. bonding comedy
A = stand({"JackGim": (0, 4.5, N), "WilliamGim": (1.4, 4.4, N), "EmmaGim": (-1.4, 4.4, N), "Sprocket": (2.9, 5.0, W_)})
A["Dagon"] = Act(0, 5.5, N, "fly", z=1.0).go(1, 5, 3, 8.4, "fly").go(5, 9, -3, 8.4, "fly").go(9, 13, 0, 5.6, "fly", z=0).pose(13.2, "sit")
A["Finx"] = Act(-1.4, 5.5, N).go(3, 5, 4, 7.6, "run").go(5, 7, -4, 8.0, "run").go(7, 9, 4, 6.6, "run").go(9, 11, -1.4, 5.5, "run").pose(11.5, "sit")
A["Axolotl"] = Act(1.4, 5.5, N, "sit"); A["JackGim"].hop(9, 0.3).pose(16, "cheer").pose(19, "stand"); A["EmmaGim"].hop(11.5, 0.25)
def a(): park(); burst("PETPARK", (0, 5.7, 0.5), 16, seed=5, dirn=(0, 0.6, 1), n=6)
scene("tricks", 26, "PETPARK", "day", A, [(1.0, "JACK", "Dagon! Loop the loop! Yes!"), (6.0, "EMMA", "Finx, go! Go go go!"), (10.6, "WILLIAM", "Mine is asleep."),
      (13.6, "JACK", "Dagon, little fire. Little. Little!"), (17.4, "SPROCKET", "Eyebrows grow back. Probably."), (21.4, "WILLIAM", "Still asleep. I respect that.")],
      keys=K(26, (0, (-1.0, 8.6, 0.8), (0.3, 4.8, 0.9), 28),
             (5.6, (-2.7, 7.7, 0.9), (-1.4, 4.4, 0.6), 50),
             (8.0, (0.6, 8.9, 0.6), (0, 5.0, 0.5), 28),
             (10.3, (0.8, 8.2, 0.6), (1.4, 5.0, 0.4), 50),
             (13.3, (-1.6, 8.4, 0.8), (0, 5.0, 0.6), 40),
             (17.2, (0.5, 7.6, 0.9), (2.9, 5.0, 0.65), 50),
             (21.2, (0.4, 8.7, 1.3), (0.5, 4.9, 0.5), 32)), after=a)
# 9. fogged gims attack
A = stand({"JackGim": (0, 4.5, N), "WilliamGim": (1.4, 4.4, N), "EmmaGim": (-1.4, 4.4, N), "Sprocket": (2.9, 5.0, W_)})
A["Fogged1"] = Act(-3, 15, So).go(2, 16, -1.2, 8.6, "sneak"); A["Fogged2"] = Act(4.6, 15.5, So).go(3, 10, 3.7, 11.0, "sneak").go(10, 16, 2.7, 8.2, "sneak")
for n in KG: A[n].pose(8, "scared")
A["Finx"] = Act(-1.4, 5.5, N, "sit").pose(9, "scared"); A["Dagon"] = Act(0, 5.6, N, "sit").pose(9, "scared"); A["Axolotl"] = Act(1.4, 5.5, N, "sit").pose(10, "scared")
scene("fog_attack", 22, "PETPARK", "day", A, [(4.0, "SPROCKET", "Fogged. Two of them. Back up slowly."), (8.6, "EMMA", "They are grey. Like the one in town."), (12.4, "VIRUS", "Quiet. Make them quiet."),
      (16.6, "JACK", "No way. Not today.")],
      keys=K(22, (0, (0.7, 0.2, 2.6), (0, 8.5, 0.5), 32),
             (3.8, (4.4, 7.4, 1.0), (1.6, 4.9, 0.55), 40),
             (9.0, (-2.9, 7.4, 0.9), (-1.4, 4.4, 0.55), 50),
             (12.2, (0.7, 4.9, 1.6), (0.8, 9.3, 0.6), 26),
             (16.4, (-0.9, 7.5, 0.9), (0, 4.7, 0.45), 45)), after=park)
# 10. the pets fight back
A = stand({"JackGim": (0, 4.5, N), "WilliamGim": (1.4, 4.4, N), "EmmaGim": (-1.4, 4.4, N), "Sprocket": (2.9, 5.0, W_)})
A["Fogged1"] = Act(-1.2, 8.6, So).go(6, 7, -1.2, 9.4, "sneak").pose(7, "scared").go(14, 20, -3, 16, "run")
A["Fogged2"] = Act(2.7, 8.2, So).go(10, 11, 3.0, 9.0, "sneak").pose(11, "scared").go(14.5, 20, 4.8, 16, "run")
A["Dagon"] = Act(0, 5.6, N, "fly", z=1.2).go(1, 4, -0.6, 6.8, "fly")
A["Finx"] = Act(-1.4, 5.5, N).go(8.4, 9.4, 1.6, 7.4, "run").go(9.6, 10.6, -1.4, 6.0, "run").pose(11, "stand")
A["Axolotl"] = Act(1.4, 5.5, N).pose(12, "happy")
A["JackGim"].pose(5, "cheer").pose(8, "stand").pose(19.6, "cheer"); A["EmmaGim"].hop(10.8, 0.3)
def a():
    park(); burst("PETPARK", (-0.6, 6.8, 1.15), 4.5, seed=11, dirn=(-0.3, 1, -0.3), n=12, reach=2.0); burst("PETPARK", (1.0, 7.2, 0.3), 9.0, (0.95, 0.7, 0.3), 8, 1.0, (1, 0, 0), 0.05, 0.6, 12)
    for x, y, z in ((0, 4.5, 1.5), (1.4, 4.4, 1.5), (-1.4, 4.4, 1.5), (1.4, 5.5, 0.75)): halo("PETPARK", (x, y, z), 12, 17, (0.5, 1.0, 0.8), 0.16)
scene("pets_fight", 24, "PETPARK", "day", A, [(1.0, "JACK", "Dagon! Fire! Big fire this time!"), (7.6, "EMMA", "Finx, around them! Go!"), (11.6, "WILLIAM", "Axolotl is... shielding us?"),
      (15.4, "SPROCKET", "They are running! Fogged gims running!"), (19.4, "JACK", "That is right! Run!")],
      keys=K(24, (0, (1.3, 7.5, 0.8), (0, 4.7, 0.7), 32),
             (3.6, (-5.0, 7.3, 1.0), (-0.9, 7.7, 0.9), 40),
             (7.4, (6.4, 5.0, 2.2), (0.6, 6.8, 0.4), 30),
             (11.4, (-1.8, 7.6, 1.2), (0.3, 4.7, 0.7), 32),
             (15.2, (4.6, 2.4, 2.6), (0, 9.0, 0.5), 30),
             (19.2, (-0.8, 7.2, 0.8), (0, 4.6, 0.7), 45)), after=a)
# 11. after the fight
A = stand({"JackGim": (0, 4.5, N), "WilliamGim": (1.4, 4.4, N + 0.5), "EmmaGim": (-1.4, 4.4, N - 0.5), "Sprocket": (2.9, 5.0, W_ - 0.5)})
A["Dagon"] = Act(0.5, 6.0, So, "sit"); A["Finx"] = Act(-2.3, 5.3, So, "sit"); A["Axolotl"] = Act(1.3, 5.5, So, "sit")
A["Sprocket"].look(8, 20, 0, 0.2)
scene("after_fight", 22, "PETPARK", "day", A, [(1.0, "WILLIAM", "We have a team. An actual team."), (4.6, "EMMA", "Those gims were not angry. They were empty."),
      (9.0, "SPROCKET", "Like Cog was. He looked right through me."), (13.6, "JACK", "We will find him, Sprocket. On the way."), (17.6, "SPROCKET", "The arena is next. The trivia gate.")],
      keys=K(22, (0, (-0.3, 9.0, 1.3), (0.6, 4.8, 0.5), 28),
             (4.3, (-0.5, 7.8, 0.9), (-1.4, 4.4, 0.55), 50),
             (7.4, (0.9, 7.9, 0.9), (2.9, 5.0, 0.55), 50),
             (12.1, (-0.9, 8.0, 0.9), (0, 4.5, 0.55), 50),
             (15.0, (-3.0, 7.6, 1.2), (0.9, 4.8, 0.55), 35)), after=park)
# 12. on toward the arena (west across the park, into the low sun)
A = {"JackGim": Act(4.5, 5.2, W_).go(1, 16, -2.5, 5.2, "walk"), "WilliamGim": Act(5.1, 6.3, W_).go(1.15, 16.15, -1.9, 6.3, "walk"), "EmmaGim": Act(4.8, 4.0, W_).go(1.3, 16.3, -2.2, 4.0, "walk"),
     "Sprocket": Act(6.6, 5.7, W_).go(1.2, 16, -0.4, 5.7, "walk")}
A["Dagon"] = Act(4.3, 5.2, W_, "fly", z=1.3).go(1.4, 9.0, 0.6, 5.6, "fly").go(9.0, 16.4, -2.7, 5.0, "fly")         # pets each on their own clock: Dagon drifts,
A["Finx"] = Act(3.4, 4.5, W_).go(0.6, 4.2, -0.8, 4.3, "run").face(4.6, E).go(6.8, 8.4, 1.6, 4.4, "run").face(8.7, W_).go(9.4, 15.2, -3.6, 4.5, "walk")   # Finx scouts ahead and doubles back,
A["Axolotl"] = Act(3.4, 5.8, W_).go(2.1, 17.0, -3.2, 5.9, "walk").hop(11.0, 0.12)                                                                    # the axolotl dawdles
def a(): lights(PP["lights"], 1100)
scene("onward", 18, "PETPARK", "dusk", A, [(2.0, "WILLIAM", "Trivia. Finally something I am good at."), (6.4, "JACK", "I am good at trivia."), (9.0, "EMMA", "You are good at games, Jack. Not school."),
      (12.6, "JACK", "Trivia is a game.")],
      keys=K(18, (0, (-1.0, 4.5, 1.0), (4.7, 5.2, 0.55), 35, (-3.0, 4.3, 1.0), (2.6, 5.2, 0.55)),
             (5.6, (0.6, 1.4, 0.9), (2.4, 5.1, 0.6), 40, (-0.8, 1.4, 0.9), (1.0, 5.1, 0.6)),
             (8.6, (-2.4, 3.1, 0.9), (1.3, 4.0, 0.55), 50, (-4.1, 3.1, 0.9), (-0.4, 4.0, 0.55)),
             (12.3, (-5.3, 2.4, 1.6), (-1.2, 5.2, 0.6), 30, (-5.3, 2.4, 1.5), (-1.6, 5.2, 0.6))), after=a)
# 13. the arena door
A = trio(0, -3.4, N, dx=1.2); A["Sprocket"] = Act(3.4, -3.0, N)
for i, n in enumerate(KG): A[n].go(1 + 0.15 * i, 9 + 0.15 * i, A[n].path[0][1].x, -0.5, "walk")
A["Sprocket"].go(1, 9, 3.6, -0.4, "walk")
A["Dagon"] = Act(0.4, -4, N, "fly", z=1.0).go(1, 9, 0.6, 0.7, "fly"); A["Finx"] = Act(-2.0, -4, N).go(1, 9, -2.3, -0.3, "walk"); A["Axolotl"] = Act(2.0, -4, N).go(1, 9, 2.3, -0.3, "walk")
def a(): arena_base(); panel([(0, "TRIVIA GATE")], [(0, "ANSWER TO PASS")])
scene("arena_door", 16, "ARENA", "game", A, [(10.0, "SPROCKET", "This is where I work. Normally it is friendlier.")],
      keys=K(16, (0, (-3.5, -9.5, 4.5), (0, 1.5, 1.1), 28, (-3.0, -8.6, 4.2), (0, 1.5, 1.1)),
             (5.0, (-1.6, 2.4, 0.9), (0.2, -1.6, 0.55), 35, (-1.6, 2.4, 0.9), (0.2, -0.5, 0.55)),
             (9.8, (2.4, 2.4, 0.9), (3.6, -0.4, 0.55), 45),
             (13.6, (0.8, -5.0, 1.5), (0, 5.6, 2.5), 35)), after=a)

# =================================================================== CHAPTER 12: TRIVIA GATE
# 14. Quizmaster Q, fogged
A = trio(0, -0.5, N, dx=1.2); A["Sprocket"] = Act(3.6, -0.4, N); A.update({"Finx": Act(-2.3, -0.3, N, "sit"), "Dagon": Act(0.6, 0.7, N, "sit"), "Axolotl": Act(2.3, -0.3, N, "sit")})
A["QuizmasterQ"] = Act(0, 7.0, So).go(1, 5, 0, 4.4, "walk").hop(5.4, 0.3)
A["Sprocket"].pose(9, "scared")
def a(): arena_base(); q_colour(); q_fog(); panel([(0, "TRIVIA GATE")], [(0, "ANSWER TO PASS")])
scene("q_reveal", 20, "ARENA", "game", A, [(5.6, "QUIZ", "Welcome, contestants, to the quietest game show in Gimtopia."), (11.0, "SPROCKET", "Q? Boss? Your colour. Your eyes."),
      (14.6, "QUIZ", "The questions are the same. Only the prize is new.")],
      keys=K(20, (0, (-0.6, -6.2, 3.0), (0, 4.6, 1.3), 32),
             (5.4,) + Q_C1,
             (9.6, (2.5, 2.7, 0.9), (3.6, -0.4, 0.55), 50),
             (13.6, (-3.6, 2.7, 1.2), (0.7, -0.4, 0.55), 32),
             (16.6,) + Q_C2), after=a)
# 15. the rules
A = contest()
for i, n in enumerate(FG): A[n] = Act((0.8, 2.0, 3.2, 4.4)[i], (6.4, 6.4, 6.3, 5.7)[i], So).go(0.5 + 0.4 * i, 6 + 0.4 * i, FOGX[i], 1.0, "sneak").face(6.4 + 0.4 * i, N)
def a(): arena_base(); q_colour(); q_fog(); panel([(0, "THREE CORRECT"), (8, "LOSERS STAY")], [(0, "TO OPEN THE GATE"), (8, "...QUIET")])
scene("rules", 20, "ARENA", "game", A, [(1.0, "QUIZ", "Three right answers and the gate opens."), (5.6, "QUIZ", "Three right for my fog friends, and you stay here."), (10.0, "QUIZ", "Forever. Quietly."),
      (14.0, "WILLIAM", "Three right answers. We can do that."), (17.0, "JACK", "Easy.")],
      keys=K(20, (0,) + REV(-0.6),
             (5.4, (5.4, 4.4, 1.3), (2.6, 2.4, 0.6), 28),
             (9.6,) + Q_C2,
             (13.8, (-3.7, 4.5, 1.1), (-1.9, 1.0, 0.6), 40)), after=a)
# 16. round 1: William
A = contest(lambda A: A["WilliamGim"].hop(7.0, 0.3).pose(7.4, "cheer").pose(10, "stand"))
def a():
    arena_base([(8.0, 0)]); q_colour(); q_fog()
    qscreen(1, "12 x 12 = ?", ("144", "124", "132", "112"), 0, 2.0, 8.0, SCORE(0, 0), SCORE(1, 0))
scene("round1", 24, "ARENA", "game", A, [(2.0, "QUIZ", "Round one. Twelve times twelve."), (6.8, "WILLIAM", "One hundred forty four."), (10.0, "QUIZ", "Correct. How loud of you."),
      (14.4, "EMMA", "Go William!"), (17.6, "WILLIAM", "Times tables are my love language.")],
      keys=K(24, (0,) + REV(-1.4, -5.0, 2.4),
             (6.5,) + MED(-3.0, side=-0.3, push=0.5),
             (9.8,) + Q_C1,
             (14.2,) + MED(-0.6, side=0.35),
             (17.3,) + MED(-3.0, side=-0.25, lens=32, two=-1.8),
             (20.6, (6.5, 5.0, 3.2), (0.4, 1.2, 0.4), 28)), after=a)
# 17. round 2: the fog answers
A = contest(lambda A: A["Fogged1"].hop(6.4, 0.2))
for n in KG: A[n].pose(9, "scared").pose(13, "stand")
def a():
    arena_base([(7.0, 2)]); q_colour(); q_fog()
    qscreen(2, "CAPITAL OF FRANCE?", ("LYON", "NICE", "PARIS", "ROME"), 2, 1.6, 7.0, SCORE(1, 0), SCORE(1, 1), stamp="FOG  +150")
scene("round2", 22, "ARENA", "game", A, [(1.6, "QUIZ", "Round two. The capital of France."), (6.6, "GLITCH", "Paris."), (9.6, "EMMA", "They can answer?"),
      (12.0, "WILLIAM", "They remember everything. They just do not care anymore."), (17.0, "QUIZ", "One all.")],
      keys=K(22, (0,) + REV(1.4, -5.0, 2.4),
             (6.2,) + MED(1.0, side=0.3),
             (9.4,) + MED(-0.6, side=-0.2, lens=32, two=-1.8),
             (11.8,) + MED(-3.0, side=-0.3, push=0.4),
             (16.8,) + Q_C2,
             (19.2,) + REV(0, -5.4, 2.8, 30)), after=a)
# 18. round 3: William again
A = contest(lambda A: A["WilliamGim"].hop(5.2, 0.3))
def a():
    arena_base([(6.0, 0)]); q_colour(); q_fog()
    qscreen(3, "H2O IS BETTER KNOWN AS?", ("WATER", "SALT", "AIR", "SUGAR"), 0, 1.6, 6.0, SCORE(1, 1), SCORE(2, 1))
scene("round3", 22, "ARENA", "game", A, [(1.6, "QUIZ", "H two O is better known as?"), (5.0, "WILLIAM", "Water!"), (7.4, "QUIZ", "Correct. Two to one."),
      (11.0, "JACK", "Okay, my turn. I got the next one."), (15.4, "EMMA", "You sure?"), (17.4, "JACK", "I was born ready.")],
      keys=K(22, (0, (-5.6, 3.7, 1.6), (0, 2.5, 0.8), 26),
             (4.7,) + MED(-3.0, side=-0.3),
             (7.2,) + REV(-1.0, -5.0, 2.5),
             (10.8,) + MED(-1.8, side=0.3),
             (15.2,) + MED(-0.6, side=0.3, lens=32, two=-1.8),
             (17.2,) + MED(-1.8, side=-0.2, lens=40, push=0.5),
             (19.6, (6.5, 5.0, 3.2), (0.4, 1.2, 0.4), 28)), after=a)
# 19. Jack freezes
A = contest(lambda A: (A["JackGim"].look(3, 9, -0.9, 0).look(9, 14, 0, 0).pose(13, "scared"), A["Fogged3"].hop(16.0, 0.2), A["EmmaGim"].face(5, W_ - 0.6)))
def a():
    arena_base([(16.6, 3)]); q_colour(); q_fog()
    qscreen(4, "SIDES ON A TRIANGLE?", ("2", "4", "5", "3"), 3, 1.6, 16.6, SCORE(2, 1), SCORE(2, 2), stamp="FOG  +150")
scene("freeze", 26, "ARENA", "game", A, [(1.6, "QUIZ", "Round four. How many sides on a triangle?"), (6.4, "EMMA", "Jack. Jack, that is yours."), (9.6, "JACK", "It is... it has... um."),
      (13.6, "QUIZ", "Tick. Tock."), (16.4, "GLITCH", "Three."), (19.4, "QUIZ", "Two all. One question left."), (22.6, "JACK", "I knew that. I knew that!")],
      keys=K(26, (0,) + REV(0.8, -5.2, 2.6),
             (6.2,) + MED(-0.6, side=0.25, lens=32, two=-1.8),
             (10.0,) + MED(-1.8, side=-0.15, lens=42, d=3.4, push=0.8),
             (14.0,) + Q_C1,
             (16.3,) + MED(3.6, side=0.3),
             (19.2,) + REV(-0.8, -5.4, 2.8, 30),
             (22.4,) + MED(-1.8, side=-0.3)), after=a)
# 20. huddle (an arc open to the south, pets looking up at them)
A = stand({"JackGim": (-1.8, 0.4, So), "WilliamGim": (-3.0, -0.3, So + 0.6), "EmmaGim": (-0.6, -0.3, So - 0.6)}); A.update(fog_at_pads()); A["QuizmasterQ"] = Act(0, 4.4, So)
A.update({"Finx": Act(0.3, -1.5, N + 0.5, "sit"), "Dagon": Act(-1.8, -1.1, N, "sit"), "Axolotl": Act(-3.8, -1.5, N - 0.5, "sit")}); A["Sprocket"] = Act(-4.9, 0.6, E - 0.3)
A["Dagon"].hop(13, 0.15)
def a(): arena_base(); q_colour(); q_fog(); panel([(0, "TIME OUT")], [(0, SCORE(2, 2))])
scene("huddle", 22, "ARENA", "game", A, [(1.0, "JACK", "I froze. I never freeze. In games I never freeze."), (5.6, "WILLIAM", "This is not a game. That is the difference."),
      (9.6, "EMMA", "It is okay. You were looking at me, that is all."), (13.4, "JACK", "I was not... okay, I was."), (16.6, "EMMA", "Last one is mine. Trust me.")],
      keys=K(22, (0, (-1.3, -4.4, 1.0), (-1.8, 0.0, 0.6), 40),
             (5.6, (-1.9, -3.4, 0.8), (-3.0, -0.3, 0.6), 55),
             (9.4, (-1.6, -3.4, 0.8), (-0.6, -0.3, 0.6), 55),
             (13.2, (-1.1, -3.2, 0.8), (-1.8, 0.4, 0.6), 55),
             (16.4, (-0.2, -3.6, 0.9), (-1.2, 0.0, 0.6), 45),
             (19.4, (-1.8, -6.4, 3.0), (-0.6, 3.5, 1.5), 28)), after=a)
# 21. the final question
A = contest(lambda A: (A["EmmaGim"].hop(9.8, 0.35).pose(10.2, "cheer").pose(14, "stand"), A["Fogged1"].hop(10.4, 0.1)))
def a():
    arena_base([(10.2, 1)]); q_colour(); q_fog()
    qscreen(5, "FASTEST LAND ANIMAL?", ("LION", "CHEETAH", "HORSE", "HARE"), 1, 1.8, 10.2, SCORE(2, 2), SCORE(3, 2))
scene("final_q", 24, "ARENA", "game", A, [(1.8, "QUIZ", "Final question. The fastest land animal."), (9.6, "EMMA", "Cheetah!"), (12.0, "QUIZ", "Correct."),
      (15.0, "WILLIAM", "She buzzed before he finished reading!"), (19.4, "JACK", "Finx energy. Fast like Finx.")],
      keys=K(24, (0,) + REV(0, -5.2, 2.6),
             (5.0,) + MED(-0.6, side=0.3, push=0.8),
             (9.3, (-4.6, 4.2, 1.2), (-1.5, 1.0, 0.65), 35),
             (11.8,) + REV(-1.2, -5.2, 2.6),
             (14.8,) + MED(-3.0, side=-0.3),
             (19.2,) + MED(-1.8, side=0.2, lens=32, two=-0.6)), after=a)
# 22. the win
A = contest(lambda A: [A[n].hop(0.6 + 0.2 * i, 0.4).pose(1.2, "cheer") for i, n in enumerate(KG)] and [A[n].pose(3 + 0.3 * i, "scared") for i, n in enumerate(FG)])
A["Dagon"] = Act(-1.2, -0.2, N, "fly", z=1.2); A["Finx"].hop(1.4, 0.3)
def a():
    arena_base([(0.5, 0), (0.6, 1)]); q_colour(); q_fog(0, 8); panel([(0, "YOU WIN"), (6, "GATE OPEN")], [(0, SCORE(3, 2))])
    burst("ARENA", (-1.2, -0.2, 1.4), 1.0, (1.0, 0.85, 0.3), 14, 1.8, (0, 0, 1), 0.06, 1.2, 21)
scene("win", 18, "ARENA", "game", A, [(0.6, "JACK", "Yes! Three to two!"), (4.4, "EMMA", "We did it!"), (8.4, "QUIZ", "Three... to... two.")],
      keys=K(18, (0, (-3.3, 4.9, 1.1), (-1.8, 0.8, 0.7), 32),
             (4.2,) + MED(-0.6, side=0.3),
             (6.2,) + MED(3.6, side=0.3, lens=30, two=2.3),
             (8.2,) + Q_C1,
             (12.0, (0, -6.6, 2.9), (0, 4.8, 1.65), 28, (0, -5.8, 2.8), (0, 4.8, 1.65))), after=a)
# 23. Q snaps out of it
A = contest(lambda A: A["QuizmasterQ"].pose(2, "scared").pose(6, "stand").look(6, 12, 0, 0.3).hop(14, 0.2))
for i, n in enumerate(FG): A[n].pose(0, "scared").go(10 + 0.3 * i, 18 + 0.3 * i, 6.6 - 0.2 * i, 3.4 - 1.25 * i, "run")
def a(): arena_base(); q_colour(3.0); panel([(0, "GATE OPEN")])
scene("q_snaps", 24, "ARENA", "game", A, [(3.0, "QUIZ", "Whoa. Whoa! Who turned the lights back on?"), (7.6, "SPROCKET", "Q! You are you again!"), (11.0, "QUIZ", "I had the worst dream. Everybody was so quiet."),
      (15.4, "WILLIAM", "Winning snapped you out of it."), (18.6, "QUIZ", "Noise. Of course. Fog hates noise. Cheering, answering, playing.")],
      keys=K(24, (0, (1.2, 1.9, 0.7), (0, 4.4, 0.62), 45, (1.0, 2.4, 0.7), (0, 4.4, 0.62)),
             (7.3, (-3.7, 3.7, 0.9), (-4.7, 0.2, 0.6), 50),
             (11.7,) + Q_C2,
             (15.2, (-4.4, 3.6, 0.9), (-3.0, 1.0, 0.6), 50),
             (17.1, (-4.6, -4.6, 2.4), (0.6, 2.6, 0.8), 28),
             (20.6,) + Q_C1), after=a)
# 24. Q's warning
A = stand({"JackGim": (0, 1.4, N), "WilliamGim": (1.2, 1.6, N), "EmmaGim": (-1.2, 1.6, N), "QuizmasterQ": (0, 4.0, So), "Sprocket": (2.6, 1.8, N + 0.4)})
A.update({"Finx": Act(-2.3, 0.8, N, "sit"), "Dagon": Act(0.6, 0.3, N, "sit"), "Axolotl": Act(2.3, 0.7, N, "sit")})
def a(): arena_base(); panel([(0, "GATE OPEN")])
scene("q_warning", 22, "ARENA", "game", A, [(1.0, "QUIZ", "The gate is yours. Beyond it, the swamp map."), (5.6, "QUIZ", "The Slime King lives there. Used to be a sweetheart."),
      (10.0, "QUIZ", "If the fog got him like it got me..."), (13.4, "EMMA", "Then we win loud."), (16.4, "QUIZ", "Ha! I like her. Good luck, contestants.")],
      keys=K(22, (0, (-0.7, -2.6, 1.8), (0, 4.0, 0.8), 40),
             (5.3, (-2.5, 4.3, 1.0), (0.1, 1.5, 0.6), 35),
             (9.7, (0.7, 2.2, 0.7), (0, 4.0, 0.62), 35),
             (15.0, (-2.5, 3.9, 0.9), (-1.2, 1.6, 0.6), 38),
             (16.7, (-4.4, 3.0, 1.0), (-0.4, 2.8, 0.6), 40)), after=a)
# 25. regroup (hand-off 6->7)
A = stand({"QuizmasterQ": (0, 4.0, So), "Sprocket": (2.6, 1.8, N + 0.4)}); A["QuizmasterQ"].go(2, 8, 4.4, 5.2, "walk"); A["Sprocket"].go(4, 12, 5.4, 4.6, "walk")
A["JackGim"] = Act(0, 1.4, N).face(6.0, N + 0.7).go(12.3, 15.8, 0, -0.5, "walk").face(16.3, N); A["WilliamGim"] = Act(1.2, 1.6, N).go(12.5, 16.0, 1.2, -0.5, "walk").face(16.5, N)
A["EmmaGim"] = Act(-1.2, 1.6, N).face(6.4, N - 0.7).go(12.6, 16.1, -1.2, -0.5, "walk").face(16.6, N)
A.update({"Finx": Act(-2.3, 0.8, N).go(12.4, 16, -2.3, -0.3, "walk").face(16.5, N), "Dagon": Act(0.6, 0.3, N, "sit").pose(11.5, "fly").fly(11.6, 12.4, 0.6, 0.3, 1.4).go(16.6, 18, 0.6, 0.7, "fly", z=0).pose(18.2, "sit"),
          "Axolotl": Act(2.3, 0.7, N).go(12.4, 16, 2.3, -0.3, "walk").face(16.5, N)})
def a(): arena_base(); panel([(0, "GATE OPEN")]); glowk(AR["exit_glow"], 0, 0.2); glowk(AR["exit_glow"], 18, 4.0)
scene("regroup", 26, "ARENA", "game", A, [(1.0, "SPROCKET", "I will catch up. I want to ask Q about Cog."), (6.0, "JACK", "Emma. That last answer. That was awesome."), (10.0, "EMMA", "You would have got it."),
      (13.6, "JACK", "Maybe."), (17.4, "WILLIAM", "Swamp next. I hate swamps."), (21.0, "JACK", "Team. Let us go.")],
      keys=K(26, (0, (0.9, 3.0, 0.9), (2.6, 1.8, 0.6), 30, (0.9, 3.0, 0.9), (3.4, 2.6, 0.6)),
             (6.3, (-0.6, 4.6, 0.9), (-0.6, 1.5, 0.6), 45),
             (11.1, (-0.2, 3.9, 0.9), (-1.2, 1.6, 0.6), 50),
             (13.4, (0.9, -3.4, 1.0), (0, 0.6, 0.6), 40, (0.9, -3.4, 1.0), (0, -0.2, 0.6)),
             (16.2, (3.0, 1.9, 0.9), (0.8, -0.5, 0.6), 45),
             (20.4, (-0.9, 2.6, 0.9), (0, -0.5, 0.6), 40),
             (23.4, HAND[0], HAND[1], HAND[2], HAND[0], HAND[1])), after=a)
sets_on_layers()
