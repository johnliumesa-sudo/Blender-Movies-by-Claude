# Episode 6 "Pets and Brains": ch.11 Companions, ch.12 Trivia Gate. Starts on hand-off 5->6, ends on 6->7.
import gk_sets3 as g3
SET_LIST = [("GATE", g2.gate, (0, 0, 0)), ("PETPARK", g3.petpark, (300, 0, 0)), ("ARENA", gs.arena, (600, 0, 0))]
GIMS = [gc.JACK_GIM, gc.WILL_GIM, gc.EMMA_GIM] + [g for g in gc.NAMED if g[0] in ("Sprocket", "QuizmasterQ")] + [g for g in gc.NAMED2 if g[0].startswith("Fogged")]
PETS = ["dagon", "axolotl", "finx"]
# ==== SHOTS
GT = SETS["GATE"][1]; PP = SETS["PETPARK"][1]; AR = SETS["ARENA"][1]
KG = ["JackGim", "WilliamGim", "EmmaGim"]; FG = ["Fogged1", "Fogged2", "Fogged3", "Fogged4"]
NEST = PP["nests"]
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
def panel(steps, sub=()):
    """Question panel text: steps = [(t, text)], each shown until the next."""
    R = SETS["ARENA"][0]
    for lst, pos, size, col in ((steps, (0, 5.55, 3.75), 0.32, (1, 1, 1)), (sub, (0, 5.55, 2.9), 0.26, (1.0, 0.9, 0.4))):
        for i, (t, s_) in enumerate(lst):
            if not s_: continue
            o = g3.text(s_, pos, size, R, g3.glow(col, 2.5), rot=(N, 0, 0)); appear(o, t, lst[i + 1][0] - 0.01 if i + 1 < len(lst) else 999)
def q_fog(t0=0, t1=999):
    R = SETS["ARENA"][0]; r = random.Random(7)
    for i in range(10):
        o = g3.prim("cube", (0.06,) * 3, (r.uniform(-0.6, 0.6), 4.6 + r.uniform(-0.5, 0.5), r.uniform(0.4, 1.3)), g3.glow((0.6, 0.15, 0.9), 6), R)
        appear(o, t0, t1)
def arena_base(pads=()):
    lights(AR["lights"], 600); glowk(AR["panel"], 0, 1.0)
    for i, (t, k) in enumerate(pads): glowk(AR["pads"][k], t - 0.01, 0.6); glowk(AR["pads"][k], t + 0.2, 6.0); glowk(AR["pads"][k], t + 2.5, 1.5)
def park():
    lights(PP["lights"], 300)
def SCORE(us, them): return "US %d   -   FOG %d" % (us, them)
def kids_at_pads(): return {"JackGim": Act(-1.8, 1.0, N), "WilliamGim": Act(-3.0, 1.0, N), "EmmaGim": Act(-0.6, 1.0, N)}
def fog_at_pads():
    return {n: Act(0.9 + i * 1.0, 1.0, N) for i, n in enumerate(FG)}
def pets_behind():
    return {"Finx": Act(-2.4, -0.1, N, "sit"), "Dagon": Act(-1.2, -0.2, N, "sit"), "Axolotl": Act(-3.4, -0.1, N, "sit")}
def contest(extra=None):
    A = kids_at_pads(); A.update(fog_at_pads()); A.update(pets_behind()); A["QuizmasterQ"] = Act(0, 4.4, So)
    if extra: extra(A)
    return A

# =================================================================== CHAPTER 11: COMPANIONS
# 1. through the gate (hand-off 5->6 held)
A = stand({"EmmaGim": (-1.2, 7.4, So), "JackGim": (0, 7.4, So), "WilliamGim": (1.2, 7.4, So), "Sprocket": (2.7, 7.6, So)})
for n in KG + ["Sprocket"]: A[n].face(3, N)
group_go(A, KG, 4, 13, 0, 13.5, "walk", 1.2, along="y"); A["Sprocket"].go(4.5, 13, 1.6, 13.5, "walk")
def a():
    for i, d in enumerate(GT["door"]): x0 = d.location.x; keyv(d, "location", 1, (x0 + (-1.45 if i == 0 else 1.45), d.location.y, d.location.z))
    glowk(GT["door_glow"], 0, 9); lights(GT["lights"][:4], 1500); lights(GT["lights"][4:], 400)
scene("through", 14, "GATE", "backstage", A, [(2.0, "SPROCKET", "Okay. Stay close. Do not touch the unloaded bits.")],
      keys=cut([(0, (0, 2, 1.0), (0, 7.4, 0.5), 35), (14, (0, 4.5, 1.2), (0, 12, 1.0), 35)]), after=a)
# 2. the half-loaded map
A = trio(0, 0.8, N, dx=1.2); A["Sprocket"] = Act(1.8, 1.4, N)
group_go(A, KG, 1, 9, 0, 4.5, "walk", 1.2, along="y"); A["Sprocket"].go(1.4, 9, 2.0, 4.8, "walk").face(9.4, W_)
for n in KG: A[n].look(9, 20, 0, 0.4)
scene("halfmap", 20, "PETPARK", "day", A, [(1.0, "SPROCKET", "Pet park. Half loaded. Nobody finished it."), (6.0, "EMMA", "The ground is see-through."),
      (9.6, "WILLIAM", "It is wireframe. Somebody stopped building mid-polygon."), (14.6, "SPROCKET", "Wild pets live here. They are friendly. Mostly.")], view=-pi / 2 + 0.3, dist=9, high=1.0, after=park)
# 3. rustle
A = stand({"JackGim": (0, 4.5, N), "WilliamGim": (1.2, 4.1, N), "EmmaGim": (-1.2, 4.1, N), "Sprocket": (2.0, 4.8, W_)})
A["Finx"] = Act(-6, 9, E).go(5, 7.5, 3, 9.4, "run").go(9, 11, -6, 8.6, "run")
for n in KG: A[n].pose(5.5, "scared").pose(9, "stand")
A["EmmaGim"].look(6, 12, 0.8)
def a(): park(); burst("PETPARK", (0, 9.2, 0.3), 7, (0.95, 0.7, 0.3), 6, 0.8, (1, 0, 0), 0.04, 0.6, 2)
scene("rustle", 16, "PETPARK", "day", A, [(1.0, "WILLIAM", "Did the bush just move?"), (7.0, "JACK", "Whoa! What was that?"), (11.4, "EMMA", "Something fast. Orange. With a tail.")],
      view=-pi / 2 - 0.3, after=a)
# 4. Finx picks Emma
A = stand({"JackGim": (0, 4.5, N), "WilliamGim": (1.2, 4.1, N), "EmmaGim": (-1.2, 4.1, N), "Sprocket": (2.0, 4.8, W_)})
A["Finx"] = Act(-4, 8, So).go(1, 4, -1.6, 5.6, "walk").go(5, 9, -0.2, 4.8, "walk").go(9.5, 13, -1.3, 5.2, "walk").face(13.2, So).pose(14, "sit").pose(19, "happy")
A["EmmaGim"].face(2, N + 0.5).pose(16, "cheer").pose(18, "stand")
scene("finx", 24, "PETPARK", "day", A, [(2.0, "SPROCKET", "Nobody move. It is a Finx. They never come this close."), (8.0, "JACK", "It is sniffing everybody."), (12.2, "WILLIAM", "Judging us, more like."),
      (15.2, "EMMA", "Hi. Hi there. Do you want to come with us?"), (20.0, "SPROCKET", "It picked you. Pets pick you, not the other way round.")], after=park)
# 5. Dagon sneezes on Jack
A = stand({"JackGim": (0, 4.5, N), "WilliamGim": (1.2, 4.1, N), "EmmaGim": (-1.2, 4.1, N), "Sprocket": (2.0, 4.8, W_)})
A["Finx"] = Act(-1.3, 5.2, So, "sit")
A["Dagon"] = Act(-4.5, 7.5, E, "fly", z=1.6).go(1, 6, -0.2, 5.6, "fly").face(6.2, So).go(12, 15, 0.4, 5.3, "fly", z=0).pose(15.2, "sit")
A["JackGim"].look(6, 10, 0, 0.5).tilt(9.2, 0.7).tilt((9.2) + 0.6, 0.0).pose(10.4, "stand").hop(17, 0.2)
def a(): park(); burst("PETPARK", (-0.2, 5.3, 1.55), 9.0, seed=3, dirn=(0.1, -1, -0.5))
scene("dagon", 22, "PETPARK", "day", A, [(2.0, "JACK", "Dragon! Tiny dragon! Is it a dragon?"), (6.6, "SPROCKET", "Dagon. Do not make it nervous."), (8.0, "JACK", "Hey buddy, I am super calm—"),
      (11.6, "WILLIAM", "It sneezed fire on you."), (13.4, "JACK", "It sneezed fire on me! It likes me!"), (18.4, "EMMA", "It is sitting on your foot. It definitely likes you.")], view=-pi / 2 + 0.4, after=a)
# 6. Axolotl heals William
A = stand({"JackGim": (0, 4.5, N), "EmmaGim": (-1.2, 4.1, N), "Sprocket": (2.0, 4.8, W_)})
A["Finx"] = Act(-1.3, 5.2, So, "sit"); A["Dagon"] = Act(0.4, 5.3, So, "sit")
A["WilliamGim"] = Act(1.2, 4.1, N).go(1, 3, 3.4, 6.2, "walk").tilt(3.4, 0.7).tilt((3.4) + 0.6, 0.0).pose(5, "scared")
A["Axolotl"] = Act(4.5, 7.0, W_).go(6, 11, 3.8, 6.6, "walk").face(11.2, W_ + 0.6).pose(14, "happy")
def a(): park(); halo("PETPARK", (3.4, 6.2, 0.35), 12.4, 16.5)
scene("axolotl", 24, "PETPARK", "day", A, [(1.6, "WILLIAM", "I am going to measure the polygon edge—"), (4.4, "WILLIAM", "Ow. Scraped. Mathematically unlucky."),
      (8.0, "EMMA", "William, look. Behind you."), (12.6, "SPROCKET", "An axolotl. They heal."), (17.4, "WILLIAM", "It does not hurt anymore. Thank you, small pink doctor."),
      (21.4, "JACK", "Three pets. Three of us. That is not a coincidence.")], view=pi / 2 + 0.4, after=a)
# 7. names
A = stand({"JackGim": (0, 4.5, So), "WilliamGim": (1.4, 4.4, So), "EmmaGim": (-1.4, 4.4, So), "Sprocket": (2.6, 5.2, W_)})
A["Finx"] = Act(-1.4, 3.7, So, "sit"); A["Dagon"] = Act(0, 3.7, So, "sit"); A["Axolotl"] = Act(1.4, 3.7, So, "sit")
A["Dagon"].hop(10, 0.2); A["Finx"].pose(15, "happy"); A["Axolotl"].pose(19, "happy")
scene("names", 22, "PETPARK", "day", A, [(1.0, "SPROCKET", "Pets in Gimtopia give you a power. Every pet a different one."), (6.6, "JACK", "Mine sneezes fire. Best power."),
      (9.6, "EMMA", "Mine is fast. Really fast."), (12.4, "WILLIAM", "Mine heals. Which you will all need, statistically."), (17.0, "SPROCKET", "And they only follow you if you look after them.")], view=pi / 2, after=park)
# 8. bonding comedy
A = stand({"JackGim": (0, 4.5, N), "WilliamGim": (1.4, 4.4, N), "EmmaGim": (-1.4, 4.4, N), "Sprocket": (2.6, 5.2, W_)})
A["Dagon"] = Act(0, 5.2, N, "fly", z=1.0).go(1, 5, 3, 9, "fly").go(5, 9, -3, 9, "fly").go(9, 13, 0, 5.4, "fly", z=0).pose(13.2, "sit")
A["Finx"] = Act(-1.4, 5.0, N).go(3, 5, 4, 10, "run").go(5, 7, -4, 11, "run").go(7, 9, 4, 12, "run").go(9, 11, -1.4, 5.0, "run").pose(11.5, "sit")
A["Axolotl"] = Act(1.4, 5.0, N, "sit"); A["JackGim"].hop(9, 0.3).pose(16, "cheer").pose(19, "stand"); A["EmmaGim"].hop(11.5, 0.25)
def a(): park(); burst("PETPARK", (0, 5.4, 1.1), 16, seed=5, dirn=(0, 1, 0.5), n=6)
scene("tricks", 26, "PETPARK", "day", A, [(1.0, "JACK", "Dagon! Loop the loop! Yes!"), (6.0, "EMMA", "Finx, go! Go go go!"), (10.6, "WILLIAM", "Mine is asleep."),
      (13.6, "JACK", "Dagon, little fire. Little. Little!"), (17.4, "SPROCKET", "Eyebrows grow back. Probably."), (21.4, "WILLIAM", "Still asleep. I respect that.")], view=-pi / 2 + 0.2, dist=10, high=1.0, after=a)
# 9. fogged gims attack
A = stand({"JackGim": (0, 4.5, N), "WilliamGim": (1.4, 4.4, N), "EmmaGim": (-1.4, 4.4, N), "Sprocket": (2.6, 5.2, W_)})
A["Fogged1"] = Act(-3, 15, So).go(2, 16, -1.2, 8.6, "sneak"); A["Fogged2"] = Act(3, 15.5, So).go(3, 16, 1.6, 8.8, "sneak")
for n in KG: A[n].pose(8, "scared")
A["Finx"] = Act(-1.4, 5.0, N, "sit").pose(9, "scared"); A["Dagon"] = Act(0, 5.2, N, "sit").pose(9, "scared"); A["Axolotl"] = Act(1.4, 5.0, N, "sit").pose(10, "scared")
scene("fog_attack", 22, "PETPARK", "day", A, [(4.0, "SPROCKET", "Fogged. Two of them. Back up slowly."), (8.6, "EMMA", "They are grey. Like the one in town."), (12.4, "VIRUS", "Quiet. Make them quiet."),
      (16.6, "JACK", "No way. Not today.")], view=pi / 2 + 0.6, dist=8, after=park)
# 10. the pets fight back
A = stand({"JackGim": (0, 4.5, N), "WilliamGim": (1.4, 4.4, N), "EmmaGim": (-1.4, 4.4, N), "Sprocket": (2.6, 5.2, W_)})
A["Fogged1"] = Act(-1.2, 8.6, So).go(6, 7, -1.2, 9.4, "sneak").pose(7, "scared").go(14, 20, -3, 16, "run")
A["Fogged2"] = Act(1.6, 8.8, So).go(10, 11, 1.8, 9.6, "sneak").pose(11, "scared").go(14.5, 20, 3, 16, "run")
A["Dagon"] = Act(0, 5.2, N, "fly", z=1.2).go(1, 4, -0.6, 6.8, "fly")
A["Finx"] = Act(-1.4, 5.0, N).go(8.4, 9.4, 1.2, 8.0, "run").go(9.6, 10.6, -1.4, 6.0, "run").pose(11, "stand")
A["Axolotl"] = Act(1.4, 5.0, N).pose(12, "happy")
A["JackGim"].pose(5, "cheer").pose(8, "stand"); A["EmmaGim"].hop(10.8, 0.3)
def a():
    park(); burst("PETPARK", (-0.6, 6.8, 1.15), 4.5, seed=11, dirn=(-0.3, 1, -0.3), n=12, reach=2.0); burst("PETPARK", (0.6, 7.6, 0.3), 9.0, (0.95, 0.7, 0.3), 8, 1.0, (1, 0, 0), 0.05, 0.6, 12)
    for x in (0, 1.4, -1.4): halo("PETPARK", (x, 4.45, 0.4), 12, 17, (0.5, 1.0, 0.8), 0.6)
scene("pets_fight", 24, "PETPARK", "day", A, [(1.0, "JACK", "Dagon! Fire! Big fire this time!"), (7.6, "EMMA", "Finx, around them! Go!"), (11.6, "WILLIAM", "Axolotl is... shielding us?"),
      (15.4, "SPROCKET", "They are running! Fogged gims running!"), (19.4, "JACK", "That is right! Run!")], view=-pi / 2 + 0.5, dist=9, after=a)
# 11. after the fight
A = stand({"JackGim": (0, 4.5, N), "WilliamGim": (1.4, 4.4, W_ + 0.4), "EmmaGim": (-1.4, 4.4, E - 0.4), "Sprocket": (2.6, 5.2, W_)})
A["Dagon"] = Act(-0.6, 6.0, So, "sit"); A["Finx"] = Act(-1.2, 5.4, So, "sit"); A["Axolotl"] = Act(1.2, 5.4, So, "sit")
A["Sprocket"].look(8, 20, 0, 0.2)
scene("after_fight", 22, "PETPARK", "day", A, [(1.0, "WILLIAM", "We have a team. An actual team."), (4.6, "EMMA", "Those gims were not angry. They were empty."),
      (9.0, "SPROCKET", "Like Cog was. He looked right through me."), (13.6, "JACK", "We will find him, Sprocket. On the way."), (17.6, "SPROCKET", "The arena is next. The trivia gate.")], view=-pi / 2, after=park)
# 12. on toward the arena
A = trio(0, 6, N, dx=1.2); A["Sprocket"] = Act(2.0, 6.4, N)
group_go(A, KG, 1, 16, 0, 14.5, "walk", 1.2, along="y"); A["Sprocket"].go(1.2, 16, 2.0, 14.6, "walk")
A["Dagon"] = Act(0, 5.2, N, "fly", z=1.2).go(1, 16, 0.3, 13.6, "fly"); A["Finx"] = Act(-1.6, 5.6, N).go(1, 16, -1.8, 13.8, "walk"); A["Axolotl"] = Act(1.4, 5.6, N).go(1, 16, 1.4, 13.4, "walk")
scene("onward", 18, "PETPARK", "dusk", A, [(2.0, "WILLIAM", "Trivia. Finally something I am good at."), (6.4, "JACK", "I am good at trivia."), (9.0, "EMMA", "You are good at games, Jack. Not school."),
      (12.6, "JACK", "Trivia is a game.")], view=-pi / 2 + 0.7, dist=10, after=park)
# 13. the arena door
A = trio(0, -3.4, N, dx=1.2); A["Sprocket"] = Act(2.2, -3.0, N)
group_go(A, KG, 1, 9, 0, -0.5, "walk", 1.2); A["Sprocket"].go(1, 9, 2.4, -0.6, "walk")
A["Dagon"] = Act(0.4, -4, N, "fly", z=1.0).go(1, 9, 0.6, 0.7, "fly"); A["Finx"] = Act(-2.0, -4, N).go(1, 9, -2.3, -0.3, "walk"); A["Axolotl"] = Act(2.0, -4, N).go(1, 9, 2.3, -0.3, "walk")
def a(): arena_base(); panel([(0, "TRIVIA GATE")], [(0, "ANSWER TO PASS")])
scene("arena_door", 16, "ARENA", "game", A, [(10.0, "SPROCKET", "This is where I work. Normally it is friendlier.")], view=-pi / 2, dist=10, high=1.0, after=a)

# =================================================================== CHAPTER 12: TRIVIA GATE
# 14. Quizmaster Q, fogged
A = trio(0, -0.5, N, dx=1.2); A["Sprocket"] = Act(2.4, -0.6, N); A.update({"Finx": Act(-2.3, -0.3, N, "sit"), "Dagon": Act(0.6, 0.7, N, "sit"), "Axolotl": Act(2.3, -0.3, N, "sit")})
A["QuizmasterQ"] = Act(0, 7.0, So).go(1, 5, 0, 4.4, "walk").hop(5.4, 0.3)
A["Sprocket"].pose(9, "scared")
def a(): arena_base(); q_colour(); q_fog(); panel([(0, "TRIVIA GATE")], [(0, "ANSWER TO PASS")])
scene("q_reveal", 20, "ARENA", "game", A, [(5.6, "QUIZ", "Welcome, contestants, to the quietest game show in Gimtopia."), (11.0, "SPROCKET", "Q? Boss? Your colour. Your eyes."),
      (14.6, "QUIZ", "The questions are the same. Only the prize is new.")], view=-pi / 2 + 0.3, after=a)
# 15. the rules
A = contest(); A["Sprocket"] = Act(5.0, 0.6, W_)
for n in FG: A[n] = Act(3.5 + FG.index(n), 8, So).go(0.5 + 0.4 * FG.index(n), 6 + 0.4 * FG.index(n), 0.9 + FG.index(n) * 1.0, 1.0, "sneak").face(6.4 + 0.4 * FG.index(n), N)
def a(): arena_base(); q_colour(); q_fog(); panel([(0, "THREE CORRECT"), (8, "LOSERS STAY")], [(0, "TO OPEN THE GATE"), (8, "...QUIET")])
scene("rules", 20, "ARENA", "game", A, [(1.0, "QUIZ", "Three right answers and the gate opens."), (5.6, "QUIZ", "Three right for my fog friends, and you stay here."), (10.0, "QUIZ", "Forever. Quietly."),
      (14.0, "WILLIAM", "Three right answers. We can do that."), (17.0, "JACK", "Easy.")], after=a)
# 16. round 1: William
A = contest(lambda A: A["WilliamGim"].hop(7.0, 0.3).pose(7.4, "cheer").pose(10, "stand"))
def a():
    arena_base([(8.0, 0)]); q_colour(); q_fog()
    panel([(0, "ROUND 1"), (2, "12 x 12 = ?"), (9, "CORRECT")], [(0, SCORE(0, 0)), (9, SCORE(1, 0))])
scene("round1", 24, "ARENA", "game", A, [(2.0, "QUIZ", "Round one. Twelve times twelve."), (6.8, "WILLIAM", "One hundred forty four."), (10.0, "QUIZ", "Correct. How loud of you."),
      (14.4, "EMMA", "Go William!"), (17.6, "WILLIAM", "Times tables are my love language.")], after=a)
# 17. round 2: the fog answers
A = contest(lambda A: A["Fogged2"].hop(6.4, 0.2))
for n in KG: A[n].pose(9, "scared").pose(13, "stand")
def a():
    arena_base([(7.0, 2)]); q_colour(); q_fog()
    panel([(0, "ROUND 2"), (1.5, "CAPITAL OF FRANCE?"), (8, "CORRECT")], [(0, SCORE(1, 0)), (8, SCORE(1, 1))])
scene("round2", 22, "ARENA", "game", A, [(1.6, "QUIZ", "Round two. The capital of France."), (6.6, "GLITCH", "Paris."), (9.6, "EMMA", "They can answer?"),
      (12.0, "WILLIAM", "They remember everything. They just do not care anymore."), (17.0, "QUIZ", "One all.")], after=a)
# 18. round 3: William again
A = contest(lambda A: A["WilliamGim"].hop(5.2, 0.3))
def a():
    arena_base([(6.0, 0)]); q_colour(); q_fog()
    panel([(0, "ROUND 3"), (1.5, "H2O IS...?"), (7, "CORRECT")], [(0, SCORE(1, 1)), (7, SCORE(2, 1))])
scene("round3", 22, "ARENA", "game", A, [(1.6, "QUIZ", "H two O is better known as?"), (5.0, "WILLIAM", "Water!"), (7.4, "QUIZ", "Correct. Two to one."),
      (11.0, "JACK", "Okay, my turn. I got the next one."), (15.4, "EMMA", "You sure?"), (17.4, "JACK", "I was born ready.")], after=a)
# 19. Jack freezes
A = contest(lambda A: (A["JackGim"].look(3, 9, 1.2, 0).look(9, 14, 0, 0).pose(13, "scared"), A["Fogged3"].hop(16.0, 0.2), A["EmmaGim"].face(5, W_ + 0.6)))
def a():
    arena_base([(16.6, 2)]); q_colour(); q_fog()
    panel([(0, "ROUND 4"), (1.5, "HOW MANY SIDES ON A TRIANGLE?"), (17, "FOG SCORES")], [(0, SCORE(2, 1)), (17, SCORE(2, 2))])
scene("freeze", 26, "ARENA", "game", A, [(1.6, "QUIZ", "Round four. How many sides on a triangle?"), (6.4, "EMMA", "Jack. Jack, that is yours."), (9.6, "JACK", "It is... it has... um."),
      (13.6, "QUIZ", "Tick. Tock."), (16.4, "GLITCH", "Three."), (19.4, "QUIZ", "Two all. One question left."), (22.6, "JACK", "I knew that. I knew that!")], after=a)
# 20. huddle
A = stand({"JackGim": (-1.8, 0.4, So), "WilliamGim": (-2.6, 0.0, E), "EmmaGim": (-1.0, 0.0, W_)}); A.update(fog_at_pads()); A.update(pets_behind()); A["QuizmasterQ"] = Act(0, 4.4, So)
A["Dagon"].hop(13, 0.15)
def a(): arena_base(); q_colour(); q_fog(); panel([(0, "TIME OUT")], [(0, SCORE(2, 2))])
scene("huddle", 22, "ARENA", "game", A, [(1.0, "JACK", "I froze. I never freeze. In games I never freeze."), (5.6, "WILLIAM", "This is not a game. That is the difference."),
      (9.6, "EMMA", "It is okay. You were looking at me, that is all."), (13.4, "JACK", "I was not... okay, I was."), (16.6, "EMMA", "Last one is mine. Trust me.")], view=pi / 2, dist=4, after=a)
# 21. the final question
A = contest(lambda A: (A["EmmaGim"].hop(9.8, 0.35).pose(10.2, "cheer"), A["Fogged1"].hop(10.4, 0.1)))
def a():
    arena_base([(10.2, 1)]); q_colour(); q_fog()
    panel([(0, "FINAL ROUND"), (1.8, "FASTEST LAND ANIMAL?"), (11, "CORRECT")], [(0, SCORE(2, 2)), (11, SCORE(3, 2))])
scene("final_q", 24, "ARENA", "game", A, [(1.8, "QUIZ", "Final question. The fastest land animal."), (9.6, "EMMA", "Cheetah!"), (12.0, "QUIZ", "Correct."),
      (15.0, "WILLIAM", "She buzzed before he finished reading!"), (19.4, "JACK", "Finx energy. Fast like Finx.")], after=a)
# 22. the win
A = contest(lambda A: [A[n].hop(0.6 + 0.2 * i, 0.4).pose(1.2, "cheer") for i, n in enumerate(KG)] and [A[n].pose(3 + 0.3 * i, "scared") for i, n in enumerate(FG)])
A["Dagon"] = Act(-1.2, -0.2, N, "fly", z=1.2); A["Finx"].hop(1.4, 0.3)
def a():
    arena_base([(0.5, 0), (0.6, 1)]); q_colour(); q_fog(0, 8); panel([(0, "YOU WIN"), (6, "GATE OPEN")], [(0, SCORE(3, 2))])
    burst("ARENA", (-1.2, -0.2, 1.4), 1.0, (1.0, 0.85, 0.3), 14, 1.8, (0, 0, 1), 0.06, 1.2, 21)
scene("win", 18, "ARENA", "game", A, [(0.6, "JACK", "Yes! Three to two!"), (4.4, "EMMA", "We did it!"), (8.4, "QUIZ", "Three... to... two.")], view=-pi / 2, dist=9, after=a)
# 23. Q snaps out of it
A = contest(lambda A: A["QuizmasterQ"].pose(2, "scared").pose(6, "stand").look(6, 12, 0, 0.3).hop(14, 0.2))
for i, n in enumerate(FG): A[n].pose(0, "scared").go(10 + 0.3 * i, 20, 5.5 + i * 0.8, 9, "run")
def a(): arena_base(); q_colour(3.0); panel([(0, "GATE OPEN")])
scene("q_snaps", 24, "ARENA", "game", A, [(3.0, "QUIZ", "Whoa. Whoa! Who turned the lights back on?"), (7.6, "SPROCKET", "Q! You are you again!"), (11.0, "QUIZ", "I had the worst dream. Everybody was so quiet."),
      (15.4, "WILLIAM", "Winning snapped you out of it."), (18.6, "QUIZ", "Noise. Of course. Fog hates noise. Cheering, answering, playing.")], after=a)
# 24. Q's warning
A = stand({"JackGim": (-1.2, 1.6, N), "WilliamGim": (0, 1.4, N), "EmmaGim": (1.2, 1.6, N), "QuizmasterQ": (0, 3.6, So), "Sprocket": (2.6, 1.8, W_ + 0.3)})
A.update({"Finx": Act(-2.3, 0.8, N, "sit"), "Dagon": Act(0.6, 0.7, N, "sit"), "Axolotl": Act(2.3, 0.8, N, "sit")})
def a(): arena_base(); panel([(0, "GATE OPEN")])
scene("q_warning", 22, "ARENA", "game", A, [(1.0, "QUIZ", "The gate is yours. Beyond it, the swamp map."), (5.6, "QUIZ", "The Slime King lives there. Used to be a sweetheart."),
      (10.0, "QUIZ", "If the fog got him like it got me..."), (13.4, "EMMA", "Then we win loud."), (16.4, "QUIZ", "Ha! I like her. Good luck, contestants.")], after=a)
# 25. regroup (hand-off 6->7)
A = stand({"QuizmasterQ": (0, 3.6, So), "Sprocket": (2.6, 1.8, W_ + 0.3)}); A["QuizmasterQ"].go(2, 8, 4, 7, "walk"); A["Sprocket"].go(4, 12, 6, 5.5, "walk")
A["JackGim"] = Act(-1.2, 1.6, N).go(10, 16, 0, -0.5, "walk").face(16.5, N); A["WilliamGim"] = Act(0, 1.4, N).go(10.2, 16.2, 1.2, -0.5, "walk").face(16.7, N)
A["EmmaGim"] = Act(1.2, 1.6, N).go(10.4, 16.4, -1.2, -0.5, "walk").face(16.9, N)
A.update({"Finx": Act(-2.3, 0.8, N).go(11, 16, -2.3, -0.3, "walk").face(16.5, N), "Dagon": Act(0.6, 0.7, N, "sit"), "Axolotl": Act(2.3, 0.8, N).go(11, 16, 2.3, -0.3, "walk").face(16.5, N)})
def a(): arena_base(); panel([(0, "GATE OPEN")]); glowk(AR["exit_glow"], 0, 0.2); glowk(AR["exit_glow"], 18, 4.0)
scene("regroup", 26, "ARENA", "game", A, [(1.0, "SPROCKET", "I will catch up. I want to ask Q about Cog."), (6.0, "JACK", "Emma. That last answer. That was awesome."), (10.0, "EMMA", "You would have got it."),
      (13.6, "JACK", "Maybe."), (17.4, "WILLIAM", "Swamp next. I hate swamps."), (21.0, "JACK", "Team. Let us go.")],
      keys=cut([(0, (-4, -2, 2.0), (0, 2, 0.8), 30), (16, (-3, -4, 1.8), (0, 1, 0.6), 30), None, (16.03, (0, -6, 1.6), (0, 5.6, 3.4), 30), (26, (0, -6, 1.6), (0, 5.6, 3.4), 30)]), after=a)
