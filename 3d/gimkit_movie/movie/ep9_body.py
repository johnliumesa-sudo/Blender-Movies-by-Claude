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
KG = ["JackGim", "WilliamGim", "EmmaGim"]; FOLK = EXN[:20]
GY = 15.5                                               # where the Golem stands guard (set-local y), the heart behind him
def burst(setk, pos, t, col=(1.0, 0.5, 0.15), n=9, reach=1.4, dirn=(0, 1, 0), size=0.07, life=0.9, seed=1):
    R = SETS[setk][0]; r = random.Random(seed)
    for i in range(n):
        o = g3.prim("sphere", (size,) * 3, pos, g3.glow(col, 9), R, segs=8)
        d = Vector(dirn).normalized() * reach + Vector((r.uniform(-0.5, 0.5), r.uniform(-0.5, 0.5), r.uniform(-0.1, 0.6))) * reach * 0.6
        at(o, "location", t, pos); at(o, "location", t + life, tuple(Vector(pos) + d)); appear(o, t, t + life)
def ring(setk, pos, t, col=(0.6, 0.6, 0.65), n=16, reach=3.5, life=1.0, seed=2):
    for i in range(n): a_ = i * 2 * pi / n; burst(setk, pos, t, col, 1, reach, (math.cos(a_), math.sin(a_), 0), 0.12, life, seed + i)
def halo(setk, pos, t0, t1, col=(0.5, 1.0, 0.8), r=0.55):
    o = g3.prim("sphere", (r,) * 3, pos, g3.glow(col, 2.5), SETS[setk][0], segs=24); appear(o, t0, t1); return o
def fogcloud(centre, t0, t1, n=40, spread=3.0, seed=4, leave_at=None):
    R = SETS["CORE"][0]; r = random.Random(seed)
    for i in range(n):
        p = (centre[0] + r.uniform(-spread, spread), centre[1] + r.uniform(-spread, spread), centre[2] + r.uniform(-0.3, spread * 0.8))
        o = g3.prim("cube", (0.05 + 0.05 * (i % 3),) * 3, p, g3.glow((0.6, 0.15, 0.9), 6), R); appear(o, t0, t1)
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
def core(heart="fog", t_clean=None, portal=0.0):
    lights(CR["lights"], 700)
    hc = {"fog": 6.0, "clean": 3.0}[heart]; glowk(CR["heart"], 0, hc)
    if t_clean is not None: glowk(CR["heart"], t_clean, 6.0); glowk(CR["heart"], t_clean + 3, 3.0)
    glowk(CR["portal"], 0, portal)
    for p in CR["pillars"]: glowk(p, 0, 1.5 if heart == "clean" else 0.6)
def heart_fog(t0=0, t1=999, n=50, leave_at=None): fogcloud((0, 18, 2.2), t0, t1, n, 3.5, leave_at=leave_at)
def golem(y=GY, pose="stand"): return Act(0, y, So, pose)
def team(y=6.0, face=N):
    A = trio(0, y, face, dx=1.3); A["Sprocket"] = Act(2.8, y - 0.4, face)
    A.update({"Finx": Act(-2.4, y - 0.8, face), "Dagon": Act(0.4, y - 1.0, face, "fly", z=1.2), "Axolotl": Act(2.0, y - 1.0, face)}); return A

# =================================================================== CHAPTER 17: THE GOLEM
# 1. toward the light (hand-off 8->9 held)
A = stand({"WilliamGim": (-1.2, 16.5, N), "EmmaGim": (-0.2, 16.2, N), "Sprocket": (-2.4, 16.8, N), "JackGim": (2.5, 18.5, N)})
A.update({"Finx": Act(-0.8, 15.6, N, "sit"), "Axolotl": Act(-1.8, 15.6, N, "sit"), "Dagon": Act(3.2, 18.2, W_, "sit")})
for n in list(A): A[n].look(0, 4, 0, 0.6)
for i, n in enumerate(("WilliamGim", "EmmaGim", "Sprocket", "JackGim")): A[n].go(5 + 0.3 * i, 15, (-1.2, -0.2, -2.4, 1.2)[i], 24.0, "walk")
for n, x in (("Finx", -0.8), ("Axolotl", -1.8)): A[n].pose(5, "stand").go(5.4, 15.4, x, 23.4, "walk")
A["Dagon"].pose(5, "fly").go(5.4, 15, 1.8, 23.6, "fly", z=1.0)
def a(): lights(BK["lights"], 600) if "lights" in BK else None; halo("BACK", (0, 26, 5), 0, 999, (0.4, 0.95, 1.0), 1.4)
scene("toward", 16, "BACK", "backstage", A, [(6.0, "SPROCKET", "Stairs. Stairs made of loading bars."), (10.6, "WILLIAM", "Of course they are.")],
      keys=cut([(0, (0, 15, 0.6), (0, 26, 5), 28), (5, (0, 15, 0.6), (0, 26, 4.6), 28), None, (5.03, (-4.4, 13.6, 1.4), (0, 20, 1.0), 30), (16, (-4.0, 16.0, 1.6), (0, 25, 1.6), 30)]), after=a)
# 2. the core
A = team(1.6); group_go(A, KG, 1, 11, 0, 6.0, "walk", 1.3, along="x"); A["Sprocket"].go(1.4, 11, 2.8, 5.6, "walk")
for n, dx in (("Finx", -2.4), ("Axolotl", 2.0)): A[n].go(1.6, 11.4, dx, 5.2, "walk")
A["Dagon"].go(1.6, 11, 0.4, 5.0, "fly")
for n in KG: A[n].look(11.5, 20, 0, 0.5)
def a(): core(); heart_fog()
scene("core_enter", 20, "CORE", "void", A, [(2.0, "EMMA", "It is huge."), (5.4, "WILLIAM", "Every pillar is a server rack. Every light is a game."), (10.4, "SPROCKET", "I have never been this far. Nobody has."),
      (15.0, "JACK", "There. The ring. That is the way home.")], view=-pi / 2 + 0.4, dist=12, high=3.0, after=a)
# 3. the heart
A = team(6.0)
def a(): core(); heart_fog()
scene("heart", 18, "CORE", "void", A, [(1.0, "WILLIAM", "And between us and the ring, the heart. Full of fog."), (6.4, "EMMA", "That is where it lives. The Virus."), (11.0, "JACK", "And that is where the founders locked it.")],
      keys=cut([(0, (0, 3.0, 1.0), (0, 18, 2.4), 28), (9, (0.6, 3.6, 1.1), (0, 18, 2.6), 30), None, (9.03, (-3.0, 12.0, 1.4), (0, 26, 3.0), 30), (18, (-2.6, 12.6, 1.5), (0, 26, 3.0), 30)]), after=a)
# 4. the Golem wakes
A = team(6.0); A["Golem"] = Act(0, GY, So, "sit").pose(6, "stand").look(8, 20, 0, -0.3)
for n in KG + ["Sprocket"]: A[n].pose(6.5, "scared").pose(12, "stand")
def a(): core(); heart_fog()
scene("golem_wakes", 20, "CORE", "void", A, [(3.0, "SPROCKET", "That big rock. Did it just... breathe?"), (9.0, "WILLIAM", "That is not a rock."), (13.0, "EMMA", "It is the guardian. Q warned us.")],
      keys=cut([(0, (2.6, 9.0, 0.8), (0, GY, 1.6), 30), (6, (2.6, 9.0, 0.8), (0, GY, 2.4), 30), None, (6.03, (1.2, 11.6, 0.6), (0, GY, 2.6), 24), (20, (1.0, 11.8, 0.6), (0, GY, 2.8), 24)]), after=a)
# 5. the Golem speaks
A = team(6.0); A["Golem"] = golem().pose(10, "point").pose(16, "stand")
def a(): core(); heart_fog()
scene("golem_speaks", 22, "CORE", "void", A, [(1.0, "GOLEM", "None pass. The core must be quiet."), (6.6, "EMMA", "We just want to go home! Through the ring!"), (10.6, "GOLEM", "The ring is closed. The heart is quiet. All will be quiet."),
      (16.6, "WILLIAM", "He sounds like the fog. He is fogged too."), (19.6, "JACK", "Then we wake him up.")], after=a)
# 6. phase one: the slam
A = team(6.0); A["Golem"] = golem().go(1, 4, 0, 9.0, "walk").hop(4.6, 0.6).pose(5.4, "point")
for i, n in enumerate(KG + ["Sprocket"]): A[n].hop(5.2, 1.0).go(6, 9, (-4, -1.5, 1.5, 4)[i], 4.0, "run")
for n in ("Finx", "Axolotl"): A[n].hop(5.2, 0.6)
def a(): core(); heart_fog(); ring("CORE", (0, 9.0, 0.2), 5.0, reach=5.5)
scene("slam", 24, "CORE", "void", A, [(1.0, "WILLIAM", "Boots! Jump on the slam!"), (5.6, "JACK", "Now!"), (9.6, "EMMA", "Spread out! Don't bunch up!"), (14.0, "SPROCKET", "He is so slow. And so big."),
      (18.6, "GOLEM", "Be still.")], view=-pi / 2 + 0.5, dist=12, high=2.0, after=a)
# 7. the shield breaks
A = {"JackGim": Act(-4, 4.0, N), "WilliamGim": Act(-1.5, 4.0, N), "EmmaGim": Act(1.5, 4.0, N), "Sprocket": Act(4, 4.0, N), "Finx": Act(2.0, 3.4, N), "Axolotl": Act(-1.0, 3.2, N), "Dagon": Act(-3.6, 3.4, N, "fly", z=1.2)}
A["Golem"] = golem(9.0).pose(3, "point").pose(8, "stand")
A["EmmaGim"].go(2, 5, 5, 8, "run"); A["Finx"].go(2, 5, 5.6, 8.4, "run"); A["WilliamGim"].go(9, 10, -1.5, 3.0, "walk").pose(10, "scared").tilt(10, 0.7).tilt(10.6, 0.0)
def a():
    core(); heart_fog(); s_ = halo("CORE", (-1.5, 4.6, 0.6), 4, 9.6, (0.6, 0.5, 1.0), 1.4)
    burst("CORE", (-1.5, 4.6, 0.8), 9.6, (0.6, 0.5, 1.0), 20, 2.0, (0, -1, 0.4), 0.08, 1.0, 50)
scene("shield_breaks", 20, "CORE", "void", A, [(1.0, "EMMA", "Finx, with me! Draw him off!"), (5.4, "WILLIAM", "Shield up!"), (9.8, "WILLIAM", "No! It broke!"), (13.4, "SPROCKET", "William!"),
      (16.0, "WILLIAM", "I am okay. The shield is not.")], view=-pi / 2 - 0.5, dist=11, high=1.4, after=a)
# 8. Jack owns it
A = {"JackGim": Act(-4, 4.0, N).go(1, 5, -0.4, 6.4, "walk").face(5.2, W_ + 0.6), "WilliamGim": Act(-1.5, 3.0, E), "EmmaGim": Act(5, 8, W_).go(2, 6, 0.9, 6.0, "walk").face(6.2, W_ + 0.3),
     "Sprocket": Act(4, 4.0, N), "Finx": Act(5.6, 8.4, W_).go(2, 6, 1.6, 5.6, "walk"), "Axolotl": Act(-1.0, 3.2, N), "Dagon": Act(-3.6, 3.4, N, "fly", z=1.2).go(1, 5, -1.0, 6.0, "fly")}
A["Golem"] = golem(9.0); A["WilliamGim"].go(6, 9, -1.2, 5.8, "walk").face(9.2, E)
A["JackGim"].face(14, N)
def a(): core(); heart_fog()
scene("jack_owns", 26, "CORE", "void", A, [(1.0, "JACK", "Stop! Everybody stop. This is my fault."), (5.6, "JACK", "I pressed the button. Twice. Because Tyler dared me and I wanted to look brave."),
      (11.4, "JACK", "And then I lied, because I was scared you would hate me."), (16.0, "JACK", "I am sorry. William. Emma. I am really sorry."), (20.4, "EMMA", "Then we fix it. Together. Like Nana said."),
      (23.4, "WILLIAM", "Together. Statistically, our best option.")], view=-pi / 2 + 0.3, dist=5, after=a)
# 9. phase two: the pets turn it
A = team(6.0); A["Golem"] = golem(9.0).pose(6, "scared").pose(14, "stand")
A["Dagon"].go(1, 3, 0.4, 7.4, "fly", z=1.8); A["Finx"].go(4, 6, -2.4, 9.6, "run").go(6, 8, 2.4, 9.6, "run").go(8, 10, -2.4, 6.0, "run")
A["Axolotl"].pose(11, "happy")
def a():
    core(); heart_fog()
    for k in range(4): burst("CORE", (0.4, 7.4, 1.8), 3 + 0.6 * k, seed=60 + k, dirn=(0, 1, 0.4), n=10, reach=1.8)
    for x in (-1.3, 0, 1.3, 2.8): halo("CORE", (x, 6.0, 0.4), 11, 15, (0.5, 1.0, 0.8), 0.6)
    glowk(GIM["Golem"]["root"], 0, 0) if False else None
scene("pets_turn", 24, "CORE", "void", A, [(1.0, "JACK", "Dagon, at the crack in his chest! Fire!"), (5.4, "EMMA", "Finx, circle! Make him dizzy!"), (10.6, "WILLIAM", "Axolotl, keep us going!"),
      (15.4, "SPROCKET", "He is wobbling! It is working!"), (19.6, "GOLEM", "Too... loud.")], view=-pi / 2 + 0.6, dist=11, high=1.6, after=a)
# 10. the Virus speaks
A = team(6.0); A["Golem"] = golem(9.0, "scared")
for n in KG + ["Sprocket"]: A[n].pose(3, "scared")
def a(): core(); heart_fog(); fogcloud((0, 12, 3), 1, 999, 70, 5.0, seed=8); glowk(CR["heart"], 0, 6.0); glowk(CR["heart"], 3, 14.0)
scene("virus", 22, "CORE", "void", A, [(1.0, "VIRUS", "Enough noise."), (4.0, "VIRUS", "I waited so long behind that lock. And a boy opened a door for me."), (10.6, "VIRUS", "Now every light goes out. Every game. Every gim."),
      (16.4, "JACK", "Not while we are here."), (19.0, "VIRUS", "Then you will be quiet too.")],
      keys=cut([(0, (0, 2.0, 0.6), (0, 14, 4.0), 24), (12, (0, 2.6, 0.5), (0, 14, 5.0), 24), None, (12.03, (1.6, 3.6, 0.7), (0, 6, 0.5), 40), (22, (1.6, 3.4, 0.7), (0, 6, 0.5), 40)]), after=a)
# 11. Sprocket reaches Glitch
A = team(6.0); A["Golem"] = golem(9.0, "scared")
A["Glitch"] = Act(-6, 10, E).go(1, 5, -1.6, 7.6, "sneak").face(5.2, So)
A["Sprocket"].go(5, 8, -1.4, 6.6, "run").face(8.2, N + 0.3)
def a():
    core(); heart_fog(); fogcloud((-1.6, 7.6, 0.6), 0, 999, 14, 0.8, seed=9)
    for k in range(6): glowk(GIM["Glitch"]["g"].body_obj, 12 + k * 0.4, 0) if False else None
scene("cog", 24, "CORE", "void", A, [(1.0, "GLITCH", "Quiet, button boy."), (5.4, "SPROCKET", "Cog! Cog, stop! It is me!"), (9.6, "GLITCH", "No brother. No..."),
      (12.4, "SPROCKET", "You fixed the flicker in rack nine. You hum when you work. You hum terribly."), (18.6, "GLITCH", "...Sprocket?"), (21.0, "VIRUS", "Mine.")],
      view=pi / 2 + 0.4, dist=5, after=a)
# 12. phase three: the quiet wins
A = team(6.0); A["Golem"] = golem(9.0, "sit"); A["Glitch"] = Act(-1.6, 7.6, So, "scared")
for n in KG + ["Sprocket"]: A[n].pose(2, "scared").go(4, 12, A[n].path[0][1].x * 0.7, 5.2, "sneak")
def a(): core(); heart_fog(); fogcloud((0, 7, 1.0), 0, 999, 90, 5.0, seed=10)
scene("quiet_wins", 20, "CORE", "void", A, [(2.0, "EMMA", "It is everywhere."), (6.0, "WILLIAM", "I feel... bored. Tired. Grey."), (10.6, "SPROCKET", "Do not stop talking. Whatever you do."),
      (15.0, "JACK", "We are not loud enough. Three kids is not loud enough.")], view=-pi / 2 + 0.3, dist=8, high=1.2, after=a)
# 13. "we need noise"
A = team(5.2); A["Golem"] = golem(9.0, "sit")
A["JackGim"].look(4, 14, 0, 0.3)
def a(): core(); heart_fog(); fogcloud((0, 7, 1.0), 0, 999, 90, 5.0, seed=10)
scene("need_noise", 14, "CORE", "void", A, [(1.0, "JACK", "We need noise. Real noise."), (5.0, "JACK", "We need everybody."), (9.0, "MAYOR", "Did somebody say everybody?")], view=pi - 0.2, dist=6, after=a)

# =================================================================== CHAPTER 18: REBOOT
# 14. the town arrives
A = team(5.2); A["Golem"] = golem(9.0, "sit")
TOWN_CAST = ["MayorPip", "Mama", "Pops", "Dot", "NanaGloop", "ChefByte", "Coinz", "CaptainFlag", "QuizmasterQ", "ElderKilo", "JudgeRam", "CouncilorMeg", "OfficerPing", "DocPatch"]
for i, n in enumerate(TOWN_CAST): A[n] = Act(-10 + (i % 7) * 3.2, -2 - (i // 7) * 1.4, N).go(0.5 + 0.2 * i, 9 + 0.2 * i, -9 + (i % 7) * 3.0, 1.6 - (i // 7) * 1.2, "run")
for i, n in enumerate(FOLK): A[n] = Act(-12 + (i % 10) * 2.6, -5 - (i // 10) * 1.2, N).go(1 + 0.15 * i, 11 + 0.15 * i, -12 + (i % 10) * 2.6, -1.0 - (i // 10) * 1.2, "run")
A["SlimeKing"] = Act(9, -4, N).go(2, 12, 8.4, 1.0, "walk")
for n in KG: A[n].face(4, So).hop(10, 0.4)
def a(): core(); heart_fog(); fogcloud((0, 7, 1.0), 0, 14, 90, 5.0, seed=10)
scene("town_arrives", 24, "CORE", "void", A, [(1.0, "MAYOR", "Citizens of Gimtopia! Charge! Gently!"), (5.0, "DOT", "Jack! We followed the trail of burnt stuff!"), (9.0, "SLIME", "The loud ones called, and the swamp answers!"),
      (13.6, "EMMA", "Everybody came."), (16.0, "NANA", "Of course we did. Nobody goes alone."), (19.6, "QUIZ", "And I brought questions.")], view=-pi / 2, dist=16, high=4.0, after=a)
# 15. everyone answers at once
A = team(5.2, So); A["Golem"] = golem(9.0, "sit")
for i, n in enumerate(TOWN_CAST): A[n] = Act(-9 + (i % 7) * 3.0, 1.6 - (i // 7) * 1.2, N).hop(8 + 0.07 * i, 0.4).pose(8.4, "cheer")
for i, n in enumerate(FOLK): A[n] = Act(-12 + (i % 10) * 2.6, -1.0 - (i // 10) * 1.2, N).hop(8 + 0.05 * i, 0.4).pose(8.4, "cheer")
A["SlimeKing"] = Act(8.4, 1.0, N).pose(8.4, "cheer"); A["QuizmasterQ"].go(0.4, 3, 0, 3.2, "walk").face(3.2, So).pose(8.4, "cheer")
for n in KG: A[n].face(5, N).hop(8.2, 0.5).pose(8.6, "cheer")
def a():
    core(); heart_fog(0, 999); fogcloud((0, 7, 1.0), 0, 14, 90, 5.0, seed=10, leave_at=9)
    for k in range(14): burst("CORE", (-10 + k * 1.6, 0.5, 1.0), 8.4 + 0.1 * k, (1.0, 0.85, 0.3), 8, 6.0, (0, 1, 0.3), 0.07, 2.2, 100 + k)
scene("answers", 26, "CORE", "void", A, [(0.6, "QUIZ", "Everybody! Final question of the season!"), (4.2, "QUIZ", "What is two plus two?"), (8.0, "SYSTEM", "FOUR!"),
      (12.0, "WILLIAM", "The energy! Look at the energy!"), (16.6, "VIRUS", "Too... much... noise..."), (21.0, "JACK", "Louder! Everybody, louder!")], view=-pi / 2 + 0.2, dist=14, high=3.0, after=a)
# 16. the purge
A = team(5.2); A["Golem"] = golem(9.0, "sit")
for i, n in enumerate(TOWN_CAST): A[n] = Act(-9 + (i % 7) * 3.0, 1.6 - (i // 7) * 1.2, N, "cheer")
def a():
    core("fog", 6.0); heart_fog(0, 10, leave_at=4); halo("CORE", (0, 18, 2.2), 6, 10, (0.5, 0.95, 1.0), 3.0)
    burst("CORE", (0, 18, 2.2), 6.0, (0.6, 0.15, 0.9), 40, 9.0, (0, 0, 1), 0.08, 3.0, 200)
scene("purge", 22, "CORE", "void", A, [(2.0, "VIRUS", "No. No. Not the light..."), (6.4, "VIRUS", "Quiet... was... mine..."), (11.0, "WILLIAM", "The heart. It is clean."), (14.6, "EMMA", "It is gone. It is actually gone.")],
      keys=cut([(0, (0, 6.0, 1.0), (0, 18, 2.4), 28), (10, (0, 7.0, 1.0), (0, 18, 3.0), 28), None, (10.03, (2.0, 3.0, 0.7), (0, 5.2, 0.5), 35), (22, (2.0, 3.2, 0.7), (0, 5.2, 0.5), 35)]), after=a)
# 17. colour comes back; the Golem rises
A = team(5.2); A["Golem"] = golem(9.0, "sit").pose(6, "stand").pose(14, "cheer").pose(16, "stand")
for i, n in enumerate(TOWN_CAST): A[n] = Act(-9 + (i % 7) * 3.0, 1.6 - (i // 7) * 1.2, N).hop(1 + 0.1 * i, 0.3)
def a(): core("clean")
scene("colour_back", 20, "CORE", "void", A, [(1.0, "DOT", "The lights! Everything has colour again!"), (6.4, "GOLEM", "I... remember. I am the guardian of the ring. Not of the quiet."),
      (13.0, "GOLEM", "Thank you, little loud ones.")], view=-pi / 2 + 0.4, dist=9, high=1.0, after=a)
# 18. Cog
A = {"Sprocket": Act(-1.0, 6.4, W_), "Glitch": Act(-2.4, 7.0, E, "scared").pose(6, "stand").hop(13, 0.3), "JackGim": Act(0.6, 5.4, W_), "EmmaGim": Act(1.4, 6.2, W_), "WilliamGim": Act(1.2, 4.6, W_ + 0.3)}
A["Sprocket"].go(12, 13, -1.8, 6.8, "run").hop(13, 0.3)
def a(): core("clean"); recolour("Glitch", 4.0, (0.95, 0.6, 0.25), 2.0)
scene("cog_back", 22, "CORE", "void", A, [(1.0, "SPROCKET", "Cog? Are you in there?"), (6.4, "GLITCH", "Sprocket. You are late."), (9.0, "SPROCKET", "I am always late!"),
      (13.6, "GLITCH", "You still hum terribly."), (16.6, "SPROCKET", "That was you! You were the hummer!")], view=pi / 2, dist=5, after=a)
# 19. the Golem opens the ring
A = team(5.2); A["Golem"] = golem(9.0).go(1, 5, 3.6, 22.0, "walk").face(5.2, W_ + 0.6).pose(6, "point")
for n in KG: A[n].look(6, 18, 0, 0.3)
def a(): core("clean", portal=0.0); glowk(CR["portal"], 6, 0.0); glowk(CR["portal"], 9, 6.0); burst("CORE", (0, 26, 3), 7.0, (0.5, 0.95, 1.0), 24, 3.0, (0, -1, 0), 0.06, 1.6, 300)
scene("ring_opens", 18, "CORE", "void", A, [(6.0, "GOLEM", "The ring opens for those who brought the light back."), (12.0, "WILLIAM", "That is our way home.")],
      keys=cut([(0, (-3.0, 4.0, 1.2), (0, 20, 2.0), 28), (18, (-1.6, 9.0, 1.4), (0, 26, 3.0), 28)]), after=a)
# 20. goodbyes
A = {"JackGim": Act(0, 20, So), "WilliamGim": Act(1.3, 20, So), "EmmaGim": Act(-1.3, 20, So), "Dot": Act(0, 18.4, N).go(4, 6, 0, 19.2, "run").hop(6.2, 0.3),
     "Mama": Act(-1.6, 17.6, N), "Pops": Act(-0.6, 17.4, N), "NanaGloop": Act(1.6, 17.8, N + 0.3), "MayorPip": Act(2.8, 17.6, N + 0.4), "SlimeKing": Act(5.0, 17.4, N + 0.5), "Sprocket": Act(-3.0, 18.0, N - 0.4), "Glitch": Act(-3.8, 17.6, N - 0.4)}
A["JackGim"].hop(13, 0.2)
def a(): core("clean", portal=6.0)
scene("goodbyes", 26, "CORE", "void", A, [(1.0, "MAMA", "Look at you. Not one grey speck."), (5.4, "DOT", "Jack! Keep the sticker! You have to keep it now!"), (10.0, "JACK", "I will keep it forever, Dot."),
      (13.6, "NANA", "The founders went alone. You did not. Remember that, outside."), (18.4, "SLIME", "Farewell, loud ones! Be loud in your world too!"), (22.6, "MAYOR", "Is this a speech? Should I make a speech?")],
      view=-pi / 2, dist=7, high=0.8, after=a)
# 21. the pets
A = {"JackGim": Act(0, 21.4, So), "WilliamGim": Act(1.3, 21.4, So), "EmmaGim": Act(-1.3, 21.4, So), "Dagon": Act(0, 20.2, N, "sit"), "Axolotl": Act(1.3, 20.2, N, "sit"), "Finx": Act(-1.3, 20.2, N, "sit")}
A["Finx"].go(9, 10.4, -1.3, 20.9, "walk").pose(10.6, "happy"); A["Dagon"].hop(14, 0.25); A["Axolotl"].pose(17, "happy")
def a(): core("clean", portal=6.0)
scene("pets_bye", 22, "CORE", "void", A, [(1.0, "EMMA", "They cannot come, can they."), (4.6, "WILLIAM", "Pets belong to the server. They would not exist out there."),
      (9.4, "EMMA", "Finx. Best partner ever. Look after Sprocket for me."), (14.0, "JACK", "Dagon. No sneezing on the Mayor."), (17.4, "WILLIAM", "Thank you, small pink doctor.")], view=-pi / 2 + 0.3, dist=5, after=a)
# 22. through the ring
A = {"JackGim": Act(0, 21.4, N), "WilliamGim": Act(1.3, 21.4, N), "EmmaGim": Act(-1.3, 21.4, N)}
for i, n in enumerate(("EmmaGim", "JackGim", "WilliamGim")): A[n].go(3 + 0.6 * i, 8 + 0.6 * i, (-0.5, 0, 0.5)[i], 25.8, "walk")
def a():
    core("clean", portal=6.0); burst("CORE", (0, 26, 3), 9.0, (0.5, 0.95, 1.0), 30, 3.0, (0, -1, 0.2), 0.06, 2.0, 400)
    for i, n in enumerate(("EmmaGim", "JackGim", "WilliamGim")): shrink(n, 8 + 0.6 * i)
scene("through", 16, "CORE", "void", A, [(1.0, "JACK", "On three. One, two..."), (4.4, "EMMA", "Three!")],
      keys=cut([(0, (2.4, 18.6, 1.0), (0, 23, 1.4), 32), (16, (1.6, 19.6, 1.2), (0, 26, 2.4), 32)]), after=a)
# 23. the lab at midnight
A = {"Jack": Act(5.0, 4.6, So, "stand"), "William": Act(4.0, 4.4, So + 0.4, "stand"), "Emma": Act(6.0, 4.4, So - 0.4, "stand")}
for n in ("Jack", "William", "Emma"): A[n].pose(0, "scared").pose(3, "stand")
A["Jack"].look(8, 22, 0, -0.4); A["Emma"].face(10, W_ + 0.4); A["William"].face(12, E)
def a():
    lights(LB["lights"], 150); p = LB["portal"]; keyv(p, "scale", ST.fr(0), (1, 1, 1)); keyv(p, "scale", ST.fr(2.0), (0.001,) * 3); glowk(p, 0, 6.0); glowk(p, 2.0, 0.0)
scene("lab", 22, "LAB", "night", A, [(3.0, "WILLIAM", "Hands. I have hands."), (5.6, "EMMA", "We are back. We are actually back."), (9.2, "MOM", "Jack? Jack, it is midnight. Where are you?"),
      (13.4, "JACK", "I am okay, Mom. I am with friends."), (16.6, "MOM", "Friends? At midnight? Come home. Now."), (19.6, "JACK", "Coming.")], view=-pi / 2 + 0.3, dist=4, after=a)
# 24. next day: the stinger
SEAT = gs.SEATS[5]
bpy.context.view_layer.update()
SCR = min(CL["screens"], key=lambda o: (o.matrix_world.translation - Vector((ORG["CLASS"][0] + SEAT[0], ORG["CLASS"][1] + SEAT[1], 0))).length) if CL["screens"] else None
SP = (SCR.matrix_world.translation - Vector(ORG["CLASS"])) if SCR else Vector((SEAT[0], SEAT[1] + 0.3, 0.8))
A = {"Jack": Act(SEAT[0], SEAT[1] - 0.45, N, "sit"), "Emma": Act(SEAT[0] - 2.0, SEAT[1] - 0.45, N + 0.3, "sit"), "William": Act(SEAT[0] + 2.0, SEAT[1] - 0.45, N - 0.3, "sit")}
A["Dot"] = Act(SP.x, SP.y - 0.02, So, z=SP.z - 0.08).hop(9, 0.04).hop(10, 0.04).hop(11, 0.04)
A["Jack"].look(6, 20, 0, -0.2)
def a():
    lights(CL["lights"], 200); r = GIM["Dot"]["root"]; s0 = r.scale[0]
    for f in range(ST.f0, ST.f1 + 1): keyv(r, "scale", f, (0.14 * s0,) * 3)
scene("stinger", 20, "CLASS", "dawn_in", A, [(1.0, "EMMA", "Did that really happen?"), (3.6, "WILLIAM", "My calculator says yes."), (7.0, "JACK", "Guys. Guys, look at my screen."),
      (11.4, "DOT", "Hi Jack! It is a day off! Come visit!"), (15.6, "JACK", "...Same time next week?")],
      keys=cut([(0, (SEAT[0] + 1.6, SEAT[1] - 2.6, 1.6), (SEAT[0], SEAT[1], 0.9), 32), (7, (SEAT[0] + 1.2, SEAT[1] - 2.0, 1.4), (SEAT[0], SEAT[1], 0.9), 32), None,
                (7.03, (SP.x + 0.05, SP.y - 0.75, SP.z + 0.05), (SP.x, SP.y, SP.z), 45), (15, (SP.x + 0.05, SP.y - 0.6, SP.z + 0.05), (SP.x, SP.y, SP.z), 50), None,
                (15.03, (SEAT[0] + 1.6, SEAT[1] - 2.6, 1.6), (SEAT[0], SEAT[1], 0.9), 32), (20, (SEAT[0] + 1.8, SEAT[1] - 3.0, 1.8), (SEAT[0], SEAT[1], 0.9), 30)]), after=a)
# 25. end credits (the only credits in the movie besides the opening)
def a():
    core("clean", portal=6.0)
    credit([("GIMKIT: THE MOVIE", 2.0)], 1, 7, y=-0.13)
    credit([("A Nightshade Entertainment film", 1.0)], 8, 13)
    credit([("Directed by", 0.7), ("Aaron Liu", 1.2)], 14, 20)
    credit([("A fan film  -  not affiliated with Gimkit", 0.7)], 21, 26)
    credit([("The End", 1.6)], 27, 32, y=-0.1)
shot("end_credits", 32, "CORE", [(0, (0, 14, 2.4), (0, 26, 3.0), 30), (32, (0, 17, 2.8), (0, 26, 3.0), 34)], {}, "void", [], after=a)
