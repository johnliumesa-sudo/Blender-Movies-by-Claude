# Episode 8 "The Gauntlet": ch.15 Game Modes Part 1, ch.16 Part 2. Starts on hand-off 7->8, ends on 8->9.
import gk_sets3 as g3
SET_LIST = [("BACK", gs.backstage, (0, 0, 0)), ("MODES", g3.modes, (300, 0, 0))]
GIMS = [gc.JACK_GIM, gc.WILL_GIM, gc.EMMA_GIM] + [g for g in gc.NAMED if g[0] in ("Sprocket", "CaptainFlag")] + [g for g in gc.NAMED2 if g[0] == "Glitch" or g[0].startswith("Fogged")]
PETS = ["dagon", "axolotl", "finx"]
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
def halo(setk, pos, t0, t1, col=(0.5, 1.0, 0.8), r=0.55):
    o = g3.prim("sphere", (r,) * 3, pos, g3.glow(col, 2.5), SETS[setk][0], segs=24); appear(o, t0, t1); return o
def holo(setk, pos, steps, size=0.3, col=(0.4, 0.9, 1.0)):
    R = SETS[setk][0]
    for i, (t, s_) in enumerate(steps):
        o = g3.text(s_, pos, size, R, g3.glow(col, 3)); appear(o, t, steps[i + 1][0] - 0.01 if i + 1 < len(steps) else 999)
def fogpix(setk, centre, t0, t1, n=12, spread=0.8, seed=4):
    R = SETS[setk][0]; r = random.Random(seed)
    for i in range(n):
        o = g3.prim("cube", (0.06,) * 3, (centre[0] + r.uniform(-spread, spread), centre[1] + r.uniform(-spread, spread), centre[2] + r.uniform(-0.2, spread)), g3.glow((0.6, 0.15, 0.9), 6), R); appear(o, t0, t1)
def back(core=False, t_core=0):
    lights(BK["lights"], 600) if "lights" in BK else None
    if core: halo("BACK", (0, 26, 5), t_core, 999, (0.4, 0.95, 1.0), 1.4)
def modes(): lights(MD["lights"], 1200)
def pets_at(A, x, y, sit=True):
    A.update({"Finx": Act(x - 1.0, y - 0.4, N, "sit" if sit else "stand"), "Dagon": Act(x + 0.2, y - 0.9, N, "sit" if sit else "stand"), "Axolotl": Act(x + 1.0, y - 0.4, N, "sit" if sit else "stand")})
def pets_go(A, t0, t1, x, y, gait="walk"):
    for n, dx, dy in (("Finx", -1.0, 0.4), ("Dagon", 0.2, -0.3), ("Axolotl", 1.0, 0.4)): A[n].go(t0, t1, x + dx, y + dy, gait)

# =================================================================== CHAPTER 15: GAME MODES, PART 1
# 1. backstage: where Cog is (hand-off 7->8 held)
A = stand({"JackGim": (0, 14, So), "WilliamGim": (1.2, 14, So), "EmmaGim": (-1.2, 14, So), "Sprocket": (3, 13.6, W_ + 0.5)})
A.update({"Finx": Act(-2.2, 14.2, So, "sit"), "Axolotl": Act(2.0, 14.3, So, "sit"), "Dagon": Act(0.6, 14.8, So, "sit")})
for n in KG: A[n].face(1, E - 0.3)
scene("cog_where", 18, "BACK", "backstage", A, [(0.6, "SPROCKET", "Q says the fog took the game modes. All of them, between here and the core."), (6.6, "SPROCKET", "And a black gim with cracks runs them. That is Cog."),
      (11.6, "EMMA", "So we go through the games."), (14.0, "WILLIAM", "Games. Finally, something Jack is good at.")],
      keys=cut([(0, (4, 10, 1.2), (0, 14, 0.5), 35), (6, (4, 10, 1.2), (0.6, 14, 0.5), 35), None, (6.03, (-1.4, 11.2, 0.8), (1.6, 14, 0.5), 32), (18, (-1.6, 11.0, 0.8), (1.6, 14, 0.5), 32)]), after=back)
# 2. into the mode portal
A = trio(0, 12, N, dx=1.2); A["Sprocket"] = Act(2.4, 12, N); pets_at(A, 0, 11.4, sit=False)
group_go(A, KG, 3, 9, 0, 17.6, "walk", 1.2, along="y"); A["Sprocket"].go(3.4, 9.4, 1.0, 17.6, "walk"); pets_go(A, 3.6, 9.6, 0, 17.4)
def a(): back(); halo("BACK", (0, 18.2, 1.0), 0, 999, (0.6, 0.35, 0.95), 1.2)
scene("mode_portal", 14, "BACK", "backstage", A, [(1.0, "SPROCKET", "Mode portal. Hold your breath. It tickles.")], view=-pi / 2 - 0.4, dist=9, after=a)
# 3. Tag Zone
A = trio(0, 1.2, N, dx=1.2); A["Sprocket"] = Act(2.4, 1.0, N); pets_at(A, 0, 1.6, sit=False)
for i, n in enumerate(FG): A[n] = Act(-4.5 + 3 * i, 11.5, So).look(2, 20, 0, 0)
def a(): modes(); holo("MODES", (0, 13.9, 3.2), [(0, "DON'T GET TAGGED"), (10, "TAGGED = GREY")])
scene("tag_intro", 20, "MODES", "game", A, [(1.0, "WILLIAM", "Tag Zone. Four of them. Four of us, plus pets."), (5.6, "SPROCKET", "If they tag you, you go grey. Like Cog."),
      (10.4, "JACK", "Then we do not get tagged. I have played this a thousand times."), (15.6, "EMMA", "Not like this, you have not.")], view=-pi / 2 + 0.3, dist=10, high=1.6, after=a)
# 4. the chase
A = trio(0, 1.2, N, dx=1.2); A["Sprocket"] = Act(2.4, 1.0, N); pets_at(A, 0, 1.6, sit=False)
A["Fogged1"] = Act(-4.5, 11.5, So).go(1, 6, -1.4, 4, "run").go(6, 11, 4, 8, "run").go(11, 18, -3, 3, "run")
A["Fogged2"] = Act(-1.5, 11.5, So).go(1.4, 7, 1.4, 4.4, "run").go(7, 13, -4, 9, "run")
A["Fogged3"] = Act(1.5, 11.5, So).go(2, 9, 5, 2.5, "run").go(9, 16, 0, 9, "run"); A["Fogged4"] = Act(4.5, 11.5, So).go(2.4, 10, -5, 6, "run")
A["EmmaGim"].go(1.6, 6, -5, 6, "run").go(6, 11, -2, 11, "run").go(11, 17, 5, 10, "run"); A["Finx"].go(1.6, 6, -5.6, 7, "run").go(6, 11, -2.6, 12, "run").go(11, 17, 5.6, 11, "run")
A["JackGim"].go(2, 7, 4.5, 6, "run").go(7, 12, 1, 12, "run").go(12, 18, -5, 9, "run"); A["Dagon"].go(2, 7, 4.5, 5.2, "run").go(7, 12, 1, 11, "run")
A["WilliamGim"].go(2.4, 8, 5.5, 1.4, "run").go(8, 14, 5.5, 12.4, "run"); A["Axolotl"].go(2.4, 8, 6, 2.0, "walk")
A["Sprocket"].go(2, 12, -6, 1, "run")
scene("tag_run", 26, "MODES", "game", A, [(1.6, "EMMA", "Scatter!"), (6.4, "JACK", "Too slow! Too slow!"), (11.4, "WILLIAM", "Corners are traps! Stay in the open!"), (16.0, "SPROCKET", "Watch your left, Emma!"),
      (21.0, "EMMA", "We cannot run forever!")], view=-pi / 2 + 0.2, dist=13, high=3.0, wide_every=1, after=modes)
# 5. Captain Flag's trick
A = {"EmmaGim": Act(5, 10, W_), "JackGim": Act(-5, 9, E), "WilliamGim": Act(5.5, 12.4, So), "Sprocket": Act(-6, 1, N)}
A["Fogged1"] = Act(1, 9.4, E).go(0.5, 3, 4.2, 9.8, "run").go(3, 3.8, 4.6, 9.9, "run").tilt(3.8, 0.7).tilt((3.8) + 0.6, 0.0)
A["Fogged2"] = Act(-1, 9.4, W_).go(0.5, 3, -4.2, 9.2, "run").go(3, 3.8, -4.6, 9.1, "run").tilt(3.8, 0.7).tilt((3.8) + 0.6, 0.0)
A["EmmaGim"].go(2.6, 3.4, 5, 8.2, "run"); A["JackGim"].go(2.6, 3.4, -5, 7.6, "run")
for n in ("Fogged1", "Fogged2"): A[n].go(9, 11, A[n].path[0][1].x, 9.6, "walk").pose(11, "stand")
A["Fogged1"].go(12, 13, 1.0, 9.4, "run"); A["Fogged2"].go(12, 13, 0.6, 9.4, "run")
pets_at(A, 0, 4, sit=False)
def a(): modes(); burst("MODES", (0.8, 9.4, 0.5), 13.0, (0.7, 0.7, 0.75), 10, 0.8, (0, 0, 1), 0.06, 0.8, 5)
scene("tag_trick", 22, "MODES", "game", A, [(0.6, "JACK", "Emma! Sprint, turn! Like Flag said!"), (4.4, "EMMA", "It worked! They ran right past!"), (8.6, "WILLIAM", "And now they are facing each other..."),
      (13.6, "JACK", "Bonk!"), (16.4, "SPROCKET", "Captain Flag would be so proud.")], view=-pi / 2 - 0.3, dist=10, high=1.2, after=a)
# 6. Tag Zone cleared
A = trio(0, 5, N, dx=1.2); A["Sprocket"] = Act(2.4, 5.0, N); pets_at(A, 0, 4.4)
for i, n in enumerate(FG): A[n] = Act(-4.5 + 3 * i, 12, So, "scared")
for n in KG: A[n].hop(1.0, 0.3)
def a(): modes(); holo("MODES", (0, 13.9, 3.2), [(0, "TAG ZONE CLEAR")], 0.4, (0.5, 1.0, 0.6))
scene("tag_win", 16, "MODES", "game", A, [(1.6, "WILLIAM", "Tag Zone, clear!"), (4.4, "JACK", "Told you. A thousand times."), (8.6, "EMMA", "You almost got tagged twice."), (11.8, "JACK", "Almost does not count.")],
      view=-pi / 2, dist=9, after=a)
# 7. first snap
A = stand({"JackGim": (0, 7, W_), "WilliamGim": (-1.4, 7, E), "EmmaGim": (-0.7, 6.0, N), "Sprocket": (1.6, 6.0, W_)}); pets_at(A, -0.6, 5.0)
A["WilliamGim"].pose(9, "point"); A["JackGim"].pose(12, "point")
scene("snap1", 20, "MODES", "game", A, [(0.6, "WILLIAM", "Next time we plan first. I have a system for these."), (4.6, "JACK", "Your system is too slow. Games are about feel."),
      (9.0, "WILLIAM", "Your feel almost got Emma tagged!"), (12.4, "JACK", "My feel got us through!"), (15.6, "SPROCKET", "Flag Field next. Please be friends in Flag Field.")], view=pi / 2, dist=5, after=modes)
# 8. Flag Field
A = trio(30, 1.0, N, dx=1.2); A["Sprocket"] = Act(32.4, 1.0, N); pets_at(A, 30, 0.6)
for i, n in enumerate(FG): A[n] = Act(26.4 + 2.4 * i, 11.2, So)
def a(): modes(); holo("MODES", (30, 13.9, 3.2), [(0, "TAKE THEIR FLAG HOME"), (12, "3 MINUTES")])
scene("flag_intro", 20, "MODES", "game", A, [(1.0, "SPROCKET", "Flag Field. Their flag, our base. That is the whole game."), (6.0, "WILLIAM", "Four guards. We need a distraction and a runner."),
      (10.6, "EMMA", "Finx and I run."), (13.0, "JACK", "Dagon and I distract. We are great at distracting."), (16.6, "WILLIAM", "That I believe.")], view=-pi / 2 + 0.4, dist=10, high=1.5, after=a)
# 9. the flag run
A = trio(30, 1.0, N, dx=1.2); A["Sprocket"] = Act(32.4, 1.0, N); pets_at(A, 30, 0.6, sit=False)
for i, n in enumerate(FG): A[n] = Act(26.4 + 2.4 * i, 11.2, So)
A["JackGim"].go(2, 8, 24.4, 9.0, "run").hop(8.2, 0.4).go(9, 14, 25, 5, "run"); A["Dagon"].pose(2, "fly").go(2, 8, 25, 9.6, "fly", z=1.4).go(9, 14, 25.4, 5.4, "fly", z=1.2)
for i, n in enumerate(FG[:3]): A[n].go(8.4 + 0.3 * i, 13, 25.6 + 0.8 * i, 7.4 - 0.4 * i, "run")
A["EmmaGim"].go(9, 14, 35.4, 11.6, "run").go(14, 16, 30.4, 12.4, "run").pose(16.4, "cheer"); A["Finx"].go(9, 14, 36, 11, "run").go(14, 16, 31, 12.0, "run")
A["Fogged4"].face(16.5, E + 0.5)
def a():
    modes(); burst("MODES", (25, 9.6, 1.4), 8.0, seed=8, dirn=(0.4, 0.2, -0.3), n=8)
    f = MD["flags"]["enemy"]; at(f, "location", 0, tuple(f.location)); at(f, "location", 16.2, tuple(f.location)); at(f, "location", 17, (30.4, 12.4, 1.0))
scene("flag_run", 28, "MODES", "game", A, [(1.0, "JACK", "Hey! Hey, grey guys! Over here!"), (5.6, "WILLIAM", "Three of them took the bait!"), (9.4, "EMMA", "Finx, now!"),
      (16.6, "EMMA", "Got it! I have the flag!"), (21.0, "WILLIAM", "The fourth one has seen you! Run!")], view=-pi / 2 + 0.2, dist=14, high=3.5, wide_every=1, after=a)
# 10. carrying the flag home
A = {"EmmaGim": Act(30.4, 12.4, So).go(0.5, 9, 30.4, 2.2, "run"), "Finx": Act(31, 12.0, So).go(0.5, 9, 31.4, 2.4, "run"), "Fogged4": Act(33.6, 11.2, W_).go(1, 6, 31, 6.0, "run").pose(6.4, "scared").go(7, 10, 34, 7, "walk"),
     "WilliamGim": Act(29.4, 3.0, N).go(2, 4, 30.6, 6.2, "run"), "Axolotl": Act(29.8, 2.4, N).go(2, 4.4, 30.0, 5.8, "walk"), "JackGim": Act(25, 5, E), "Dagon": Act(25.4, 5.4, E, "fly", z=1.2), "Sprocket": Act(32.4, 1.0, N)}
def a():
    modes(); halo("MODES", (30.6, 6.2, 0.6), 4.6, 8.4, (0.6, 0.5, 1.0), 1.1)
    f = MD["flags"]["enemy"]
    for t, y in ((0.5, 12.4), (9, 2.2)): at(f, "location", t, (30.4, y, 1.0))
scene("flag_carry", 24, "MODES", "game", A, [(0.6, "EMMA", "Coming through!"), (3.0, "WILLIAM", "Shield up! Go past me!"), (7.6, "SPROCKET", "Home base! Home base!"),
      (12.0, "EMMA", "Did we... did we do it?"), (15.6, "WILLIAM", "We did it.")], view=-pi / 2 - 0.4, dist=10, high=1.4, after=a)
# 11. capture
A = trio(30, 2.4, N, dx=1.2); A["Sprocket"] = Act(32.4, 1.6, W_); pets_at(A, 30, 1.6)
for i, n in enumerate(FG): A[n] = Act(26.4 + 2.4 * i, 11.2, So, "scared")
for n in KG: A[n].hop(0.8 + 0.2 * KG.index(n), 0.35)
def a(): modes(); holo("MODES", (30, 13.9, 3.2), [(0, "FLAG FIELD CLEAR")], 0.4, (0.5, 1.0, 0.6)); at(MD["flags"]["enemy"], "location", 0, (30.4, 2.2, 1.0))
scene("flag_win", 18, "MODES", "game", A, [(0.6, "SPROCKET", "Flag Field clear!"), (4.0, "EMMA", "Finx! Best partner ever!"), (8.0, "JACK", "Thanks to my distraction."), (11.4, "WILLIAM", "And my shield. And Emma. Mostly Emma.")],
      view=-pi / 2, dist=8, after=a)
# 12. second snap
A = stand({"JackGim": (30.6, 3.4, W_), "EmmaGim": (29.4, 3.4, E), "WilliamGim": (30, 2.4, N), "Sprocket": (31.6, 2.6, W_ + 0.4)}); pets_at(A, 30, 1.6)
A["EmmaGim"].pose(6, "point").pose(10, "stand"); A["Sprocket"].go(12, 14, 30.4, 3.0, "walk")
scene("snap2", 22, "MODES", "game", A, [(0.6, "JACK", "My distraction was the whole plan, you know."), (4.4, "EMMA", "Can you not make everything about you for one minute?"),
      (8.4, "JACK", "Where did that come from?"), (11.6, "EMMA", "The swamp. The bridge. The red button you will not talk about."), (15.6, "SPROCKET", "Hey. Hey. We are winning. Let us keep winning.")],
      view=pi / 2 + 0.3, dist=5, after=modes)
# 13. Glitch appears
A = stand({"JackGim": (30.6, 3.4, N), "EmmaGim": (29.4, 3.4, N), "WilliamGim": (30, 2.4, N), "Sprocket": (31.6, 2.6, N)}); pets_at(A, 30, 1.6)
A["Glitch"] = Act(30, 14, So, z=0).go(1, 6, 30, 9.0, "sneak")
A["Sprocket"].go(7, 9, 31.2, 4.6, "run").pose(9.2, "scared")
def a(): modes(); fogpix("MODES", (30, 9, 0.6), 1, 999, 16, 1.0)
scene("glitch_appears", 22, "MODES", "game", A, [(1.0, "WILLIAM", "Someone is coming through the fog."), (6.4, "SPROCKET", "Cog! Cog, it is me!"), (10.4, "GLITCH", "Brother. Not now. I am here for the button boy."),
      (15.0, "GLITCH", "Want to see a replay?"), (18.6, "JACK", "No. No, don't—")], view=-pi / 2 + 0.2, dist=9, after=a)

# =================================================================== CHAPTER 16: GAME MODES, PART 2
# 14. the replay
A = stand({"JackGim": (30.6, 3.4, N), "EmmaGim": (29.4, 3.4, N), "WilliamGim": (30, 2.4, N), "Sprocket": (31.2, 4.6, N)}); pets_at(A, 30, 1.6)
A["Glitch"] = Act(30, 9.0, So)
def a():
    modes(); fogpix("MODES", (30, 9, 0.6), 0, 999, 16, 1.0)
    R = SETS["MODES"][0]; pnl = g3.prim("cube", (2.4, 0.04, 1.3), (30, 7.0, 2.2), g3.glow((0.4, 0.9, 1.0), 0.8), R); appear(pnl, 1, 26)
    holo("MODES", (30, 6.94, 2.9), [(1.2, "REPLAY  -  SCHOOL LAB  11:58 PM"), (26, "")], 0.2)
    holo("MODES", (30, 6.94, 1.5), [(6, "JACK BENSON  PRESSES BUTTON"), (12, "...AND PRESSES IT AGAIN"), (19, "DOOR OPENED"), (26, "")], 0.22, (1.0, 0.5, 0.5))
    btn = g3.prim("sphere", (0.3,) * 3, (30, 6.94, 2.2), g3.glow((1.0, 0.1, 0.1), 3), R, segs=16); appear(btn, 6, 26); glowk(btn, 6, 3); glowk(btn, 7, 14); glowk(btn, 8, 3); glowk(btn, 12, 3); glowk(btn, 13, 14); glowk(btn, 14, 3)
scene("replay", 26, "MODES", "game", A, [(1.6, "GLITCH", "Your school. Your lab. Midnight. Look who walks in."), (7.6, "VIRUS", "One press. The door cracked open."), (13.4, "VIRUS", "Two presses. And I came through."),
      (19.6, "GLITCH", "Thank you, Jack."), (22.4, "JACK", "Turn it off.")],
      keys=cut([(0, (30, -1.0, 1.6), (30, 7, 2.2), 32), (13, (30, -0.4, 1.6), (30, 7, 2.2), 36), None, (13.03, (31.4, 5.2, 0.7), (30.6, 3.4, 0.5), 45), (26, (31.3, 5.1, 0.7), (30.6, 3.4, 0.5), 45)]), after=a)
# 15. they heard
A = stand({"JackGim": (30.6, 3.4, N), "EmmaGim": (29.4, 3.4, E), "WilliamGim": (30, 2.4, N + 0.6), "Sprocket": (31.2, 4.6, So)}); pets_at(A, 30, 1.6)
A["Glitch"] = Act(30, 9.0, So).go(2, 6, 30, 14, "sneak"); A["JackGim"].face(6, W_ + 0.3)
def a(): modes(); fogpix("MODES", (30, 11, 0.6), 0, 6, 16, 1.0)
scene("heard", 20, "MODES", "game", A, [(2.0, "EMMA", "You pressed it. On purpose. Twice."), (5.6, "WILLIAM", "You knew. At the council. You knew the whole time."), (9.6, "JACK", "I did not know it would do this!"),
      (13.4, "EMMA", "You could have told us. You told us it was a story."), (17.4, "JACK", "I was scared, okay?")], view=pi / 2 + 0.4, dist=5, after=a)
# 16. Jack runs
A = stand({"EmmaGim": (29.4, 3.4, E), "WilliamGim": (30, 2.4, N + 0.6), "Sprocket": (31.2, 4.6, So)}); pets_at(A, 30, 1.6)
A["JackGim"] = Act(30.6, 3.4, W_ + 0.3).go(2, 12, 37, 13.4, "run"); A["Dagon"].pose(3, "fly").go(3.4, 12.4, 36.4, 13.2, "fly", z=1.2)
A["EmmaGim"].go(4, 5, 30.6, 4.2, "walk").face(5.2, N + 0.6)
scene("jack_runs", 18, "MODES", "game", A, [(1.0, "JACK", "Forget it. I will fix it myself."), (5.0, "EMMA", "Jack! Jack, wait!"), (9.4, "WILLIAM", "Let him go. He always does it alone anyway."),
      (13.6, "SPROCKET", "That way is Lava Climb.")], view=-pi / 2 - 0.5, dist=10, high=1.0, after=modes)
# 17. Lava Climb, alone
A = {"JackGim": Act(PF[0][0], PF[0][1] - 1.6, N), "Dagon": Act(PF[0][0] - 0.6, PF[0][1] - 1.8, N, "fly", z=1.4)}
t = 1.0
for i in range(6):
    A["JackGim"].go(t, t + 0.6, PF[i][0], PF[i][1], "walk", z=PF[i][2]).hop(t, 0.5); t += 2.4
A["Dagon"].go(1, t, PF[5][0] - 0.7, PF[5][1], "fly", z=PF[5][2] + 1.2)
A["Fogged1"] = Act(PF[4][0] + 1.6, PF[4][1] + 0.8, W_, z=PF[4][2]); A["Fogged2"] = Act(PF[6][0] - 1.6, PF[6][1], E, z=PF[6][2])
def a():
    modes(); L = MD["lava"]; at(L, "location", 0, tuple(L.location)); at(L, "location", 26, (L.location.x, L.location.y, L.location.z + 1.4))
    for k in range(6): burst("MODES", (58 + k, 3 + 2 * k, 0.1), 2 + 4 * k, (1.0, 0.45, 0.1), 6, 0.8, (0, 0, 1), 0.06, 1.0, 70 + k)
scene("lava_climb", 26, "MODES", "game", A, [(1.0, "JACK", "Rising lava. Sure. Why not."), (6.6, "JACK", "One platform. Two. Easy."), (12.4, "VIRUS", "Alone at last."),
      (17.0, "JACK", "Go away."), (20.6, "VIRUS", "You are the only one who is not afraid of me. You let me in.")], view=pi / 2 + 0.3, dist=8, high=1.4, after=a)
# 18. the slip
A = {"JackGim": Act(PF[5][0], PF[5][1], N, z=PF[5][2]), "Dagon": Act(PF[5][0] - 0.7, PF[5][1], E, "fly", z=PF[5][2] + 1.2)}
A["JackGim"].go(1, 1.6, PF[6][0], PF[6][1] - 0.6, "walk", z=PF[6][2] - 0.4).hop(1, 0.4).pose(1.8, "scared").go(2.2, 3.4, PF[6][0], PF[6][1] - 0.7, "walk", z=PF[6][2] - 1.0)
A["JackGim"].go(4.4, 6.6, PF[6][0], PF[6][1], "walk", z=PF[6][2]).pose(7, "stand")
A["Dagon"].go(2.4, 3.6, PF[6][0], PF[6][1] - 0.6, "fly", z=PF[6][2] - 0.4).go(4.4, 6.6, PF[6][0] - 0.4, PF[6][1] + 0.2, "fly", z=PF[6][2] + 0.6)
def a():
    modes(); L = MD["lava"]; at(L, "location", 0, (L.location.x, L.location.y, L.location.z + 1.4)); at(L, "location", 20, (L.location.x, L.location.y, L.location.z + 2.0))
scene("lava_slip", 20, "MODES", "game", A, [(1.4, "JACK", "Whoa! Whoa!"), (4.0, "JACK", "Dagon!"), (8.6, "JACK", "You came. Even after all that."), (12.6, "JACK", "Pets pick you. Not the other way round."),
      (16.4, "JACK", "Thanks, buddy.")], view=pi / 2 - 0.2, dist=5, after=a)
# 19. the top
A = {"JackGim": Act(PF[6][0], PF[6][1], N, z=PF[6][2]), "Dagon": Act(PF[6][0] - 0.4, PF[6][1] + 0.2, N, "fly", z=PF[6][2] + 0.6)}
for i in range(7, 10): A["JackGim"].go(1 + (i - 7) * 2, 1.6 + (i - 7) * 2, PF[i][0], PF[i][1], "walk", z=PF[i][2]).hop(1 + (i - 7) * 2, 0.5)
A["JackGim"].face(8, So).look(8, 18, 0, -0.3); A["Dagon"].go(1, 7, PF[9][0] - 0.6, PF[9][1], "fly", z=PF[9][2] + 0.8)
def a(): modes(); L = MD["lava"]; at(L, "location", 0, (L.location.x, L.location.y, L.location.z + 2.0))
scene("lava_top", 18, "MODES", "game", A, [(8.6, "JACK", "Lava Climb, clear. Nobody to tell."), (13.0, "JACK", "That is what I wanted, right? To do it alone.")], view=-pi / 2 + 0.5, dist=7, high=1.0, after=a)
# 20. Snow Scrap
A = trio(90, 1.4, N, dx=1.2); del A["JackGim"]; A["Sprocket"] = Act(91.6, 1.6, N); A.update({"Finx": Act(88.6, 1.2, N), "Axolotl": Act(91.0, 0.8, N)})
for i, n in enumerate(FG): A[n] = Act(85.5 + 3 * i, 12, So)
def a(): modes(); holo("MODES", (90, 13.9, 3.2), [(0, "SNOW SCRAP"), (8, "3 HITS AND YOU ARE OUT")])
scene("snow_intro", 18, "MODES", "game", A, [(1.0, "SPROCKET", "Snow Scrap. Three hits and you are out."), (5.4, "WILLIAM", "Four of them. Two of us. One Sprocket."), (9.4, "EMMA", "We could use Jack right now."),
      (12.6, "WILLIAM", "We could use the Jack who tells the truth.")], view=-pi / 2 + 0.3, dist=10, high=1.4, after=a)
# 21. the snowball fight
A = {"EmmaGim": Act(88.8, 3.0, N), "WilliamGim": Act(91.2, 2.6, N), "Sprocket": Act(93, 3.2, N), "Finx": Act(88.0, 2.4, N), "Axolotl": Act(91.0, 1.8, N)}
for i, n in enumerate(FG): A[n] = Act(85.5 + 3 * i, 10.4, So)
A["EmmaGim"].go(4, 6, 86.0, 5.0, "run").go(12, 14, 88.6, 3.4, "run"); A["Finx"].go(6, 9, 84, 9, "run").go(9, 12, 88, 3, "run"); A["WilliamGim"].hop(9.0, 0.3)
for i, n in enumerate(FG): A[n].tilt(3.0 + 4 * i + 0.6, 0.7).tilt((3.0 + 4 * i + 0.6) + 0.6, 0.0)
def a():
    modes()
    for i, n in enumerate(FG): throw("MODES", (91.2 if i % 2 else 88.8, 3.0, 1.0), (85.5 + 3 * i, 10.4, 0.6), 3.0 + 4 * i)
    for k in range(5): throw("MODES", (85.5 + 3 * (k % 4), 10.4, 1.0), (89 + k * 0.6, 3.6 + (k % 2), 0.4), 1.0 + 4.2 * k)
    halo("MODES", (91.0, 2.0, 0.5), 10, 14)
scene("snow_fight", 26, "MODES", "game", A, [(1.0, "WILLIAM", "Angle forty five degrees, a bit of lead. Throw!"), (4.4, "EMMA", "Got one!"), (8.6, "SPROCKET", "Two down!"), (11.4, "EMMA", "Axolotl, heal Sprocket!"),
      (15.4, "WILLIAM", "Three! Last one!"), (19.6, "EMMA", "Four! Four! That is all of them!")], view=-pi / 2, dist=11, high=2.4, wide_every=1, after=a)
# 22. the colour flickers back
A = {"EmmaGim": Act(88.6, 3.4, N), "WilliamGim": Act(91.2, 2.6, N), "Sprocket": Act(93, 3.2, N), "Finx": Act(88.0, 2.4, N, "sit"), "Axolotl": Act(91.0, 1.8, N, "sit")}
for i, n in enumerate(FG): A[n] = Act(85.5 + 3 * i, 10.4, So, "scared").pose(8 + i, "stand").go(12, 18, 85 + 3 * i, 13.6, "walk")
def a(): modes(); holo("MODES", (90, 13.9, 3.2), [(0, "SNOW SCRAP CLEAR")], 0.4, (0.5, 1.0, 0.6)); [burst("MODES", (85.5 + 3 * i, 10.4, 0.6), 8 + i, (1.0, 0.9, 0.4), 8, 0.6, (0, 0, 1), 0.05, 0.8, 90 + i) for i in range(4)]
scene("snow_win", 18, "MODES", "game", A, [(1.0, "EMMA", "Look. They are flickering."), (5.0, "SPROCKET", "Colour! A little colour! Noise wakes them up!"), (10.4, "WILLIAM", "Like Q. Like the Slime King."),
      (14.0, "EMMA", "Then there is hope for Cog.")], view=-pi / 2 + 0.2, dist=8, after=a)
# 23. Sprocket about Cog
A = stand({"EmmaGim": (89.4, 4.0, E), "WilliamGim": (90.6, 4.0, W_), "Sprocket": (90, 5.0, So)}); A.update({"Finx": Act(88.8, 3.2, N, "sit"), "Axolotl": Act(91.2, 3.2, N, "sit")})
A["Sprocket"].look(6, 20, 0, -0.3)
scene("sprocket_cog", 22, "MODES", "game", A, [(1.0, "SPROCKET", "Cog was the best prop-hand backstage. Better than me."), (5.6, "SPROCKET", "Last season he went to the core to fix a flicker. He never came back."),
      (12.0, "EMMA", "We will get him back. All of them."), (15.4, "WILLIAM", "All of us, too. Including Jack."), (18.8, "EMMA", "Including Jack.")], view=pi / 2, dist=4.5, after=modes)
# 24. regroup backstage, silent
A = stand({"WilliamGim": (-1.2, 16.5, N), "EmmaGim": (-0.2, 16.2, N), "Sprocket": (-2.4, 16.8, N)})
A.update({"Finx": Act(-0.8, 15.6, N, "sit"), "Axolotl": Act(-1.8, 15.6, N, "sit")})
A["JackGim"] = Act(6, 14, W_).go(1, 8, 2.5, 18.5, "walk").face(8.2, W_ + 0.3); A["Dagon"] = Act(6.4, 13.6, W_, "fly", z=1.0).go(1.2, 8.2, 3.2, 18.2, "fly", z=0).pose(8.4, "sit")
A["EmmaGim"].face(9, E - 0.2).face(13, N)
scene("regroup", 20, "BACK", "backstage", A, [(9.4, "SPROCKET", "Jack."), (11.6, "JACK", "Hey."), (14.0, "WILLIAM", "Lava Climb?"), (15.6, "JACK", "Clear.")],
      view=-pi / 2 + 0.6, dist=9, after=back)
# 25. apart
A = stand({"WilliamGim": (-1.2, 16.5, N), "EmmaGim": (-0.2, 16.2, N), "Sprocket": (-2.4, 16.8, N), "JackGim": (2.5, 18.5, W_ + 0.3)})
A.update({"Finx": Act(-0.8, 15.6, N, "sit"), "Axolotl": Act(-1.8, 15.6, N, "sit"), "Dagon": Act(3.2, 18.2, W_, "sit")})
A["EmmaGim"].face(6, E).face(10, N); A["JackGim"].look(0, 20, 0, -0.3)
scene("apart", 20, "BACK", "backstage", A, [(2.0, "JACK", "I know. You do not have to say it."), (6.4, "EMMA", "We were not going to say anything."), (10.4, "JACK", "That is worse."),
      (14.0, "WILLIAM", "The core is up there somewhere. We finish this. Then we talk.")], view=pi / 2 + 0.4, dist=6, after=back)
# 26. the core light (hand-off 8->9)
A = stand({"WilliamGim": (-1.2, 16.5, N), "EmmaGim": (-0.2, 16.2, N), "Sprocket": (-2.4, 16.8, N), "JackGim": (2.5, 18.5, W_ + 0.3)})
A.update({"Finx": Act(-0.8, 15.6, N, "sit"), "Axolotl": Act(-1.8, 15.6, N, "sit"), "Dagon": Act(3.2, 18.2, W_, "sit")})
A["JackGim"].face(4, N)
for n in list(A): A[n].look(4.4, 18, 0, 0.6)
scene("core_light", 18, "BACK", "backstage", A, [(4.6, "SPROCKET", "That light. That is the core."), (9.4, "WILLIAM", "It is right there."), (12.6, "EMMA", "Then let us go home.")],
      keys=cut([(0, (4.4, 13.0, 1.0), (0, 17, 0.8), 32), (4.2, (4.4, 13.0, 1.0), (0.4, 17, 0.9), 32), None, (4.23, (0, 15, 0.6), (0, 26, 5), 28), (18, (0, 15, 0.6), (0, 26, 5), 28)]), after=lambda: back(True, 4.0))
