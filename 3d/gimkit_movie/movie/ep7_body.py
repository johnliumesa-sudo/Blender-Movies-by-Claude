# Episode 7 "The Slime King": ch.13 The Swamp Map, ch.14 The King's Bridge. Starts on hand-off 6->7, ends on 7->8.
import gk_sets3 as g3
SET_LIST = [("ARENA", gs.arena, (0, 0, 0)), ("SWAMP", g3.swamp, (300, 0, 0)), ("BRIDGE", g3.bridge, (600, 0, 0)), ("BACK", gs.backstage, (900, 0, 0))]
GIMS = [gc.JACK_GIM, gc.WILL_GIM, gc.EMMA_GIM] + [g for g in gc.NAMED if g[0] in ("Sprocket",)] + [g for g in gc.NAMED2 if g[0] == "Glitch"]
PETS = ["dagon", "axolotl", "finx"]; BOSSES = ["SlimeKing"]
# ==== SHOTS
AR = SETS["ARENA"][1]; SW = SETS["SWAMP"][1]; BR = SETS["BRIDGE"][1]
KG = ["JackGim", "WilliamGim", "EmmaGim"]; ST_ = SW["stones"]
PL = sorted(BR["planks"], key=lambda o: o.location.y); SAG = min(o.location.z for o in PL)
def zb(y):
    """Walking height on the bridge at set-local y (planks sag in the middle)."""
    p = min(PL, key=lambda o: abs(o.location.y - y)); return p.location.z + 0.03 if 5 <= y <= 17 else 0.0
def burst(setk, pos, t, col=(1.0, 0.5, 0.15), n=9, reach=1.4, dirn=(0, 1, 0), size=0.07, life=0.9, seed=1):
    R = SETS[setk][0]; r = random.Random(seed)
    for i in range(n):
        o = g3.prim("sphere", (size,) * 3, pos, g3.glow(col, 9), R, segs=8)
        d = Vector(dirn).normalized() * reach + Vector((r.uniform(-0.5, 0.5), r.uniform(-0.5, 0.5), r.uniform(-0.1, 0.6))) * reach * 0.6
        at(o, "location", t, pos); at(o, "location", t + life, tuple(Vector(pos) + d)); appear(o, t, t + life)
def ring(setk, pos, t, col=(0.4, 0.9, 0.3), n=16, reach=3.0, life=1.0, seed=2):
    """A slime shockwave: blobs racing outward along the ground."""
    for i in range(n):
        a_ = i * 2 * pi / n; burst(setk, pos, t, col, 1, reach, (math.cos(a_), math.sin(a_), 0), 0.12, life, seed + i)
def halo(setk, pos, t0, t1, col=(0.5, 1.0, 0.8), r=0.55):
    o = g3.prim("sphere", (r,) * 3, pos, g3.glow(col, 2.5), SETS[setk][0], segs=24); appear(o, t0, t1); return o
def fogpix(setk, centre, t0, t1, n=12, spread=0.8, leave_at=None, seed=4):
    R = SETS[setk][0]; r = random.Random(seed)
    for i in range(n):
        p = (centre[0] + r.uniform(-spread, spread), centre[1] + r.uniform(-spread, spread), centre[2] + r.uniform(-0.2, spread))
        o = g3.prim("cube", (0.06,) * 3, p, g3.glow((0.6, 0.15, 0.9), 6), R); appear(o, t0, t1)
        if leave_at is not None: at(o, "location", leave_at, p); at(o, "location", t1, (p[0] * 3, p[1] + r.uniform(2, 5), p[2] + 3))
def swamp(): lights(SW["lights"], 260)
def bridge(): lights(BR["lights"], 300)
CROWN = next(o for o in GIM["SlimeKing"]["body"].children if o.type == "MESH" and o.children and abs(o.location.z - 0.84) < 0.01)
SK_GREEN = (0.4, 0.85, 0.25)
def pets_follow(A, t0, t1, x, y):
    A["Finx"] = A.get("Finx") or Act(x - 1.0, y - 1.0, N); A["Finx"].go(t0, t1, x - 1.0, y, "walk")
    A["Axolotl"] = A.get("Axolotl") or Act(x + 1.0, y - 1.0, N); A["Axolotl"].go(t0 + 0.3, t1, x + 1.0, y - 0.4, "walk")
    A["Dagon"] = A.get("Dagon") or Act(x, y - 1.6, N, "fly", z=1.2); A["Dagon"].go(t0, t1, x, y - 0.6, "fly")

# =================================================================== CHAPTER 13: THE SWAMP MAP
# 1. out of the arena (hand-off 6->7 held)
A = stand({"JackGim": (0, -0.5, N), "WilliamGim": (1.2, -0.5, N), "EmmaGim": (-1.2, -0.5, N)})
A.update({"Finx": Act(-2.3, -0.3, N, "sit"), "Dagon": Act(0.6, 0.7, N, "sit"), "Axolotl": Act(2.3, -0.3, N, "sit")})
for n, x in zip(KG, (0, 0.8, -0.8)): A[n].go(3 + abs(x), 12, 7.0, 4.8 + x, "walk")
A["Finx"].go(2.5, 11, 7.2, 3.8, "walk"); A["Axolotl"].go(3, 12, 6.8, 5.8, "walk"); A["Dagon"].pose(2, "fly").go(2.4, 12, 7.0, 4.6, "fly", z=1.0)
def a(): lights(AR["lights"], 600); glowk(AR["exit_glow"], 0, 4.0)
scene("arena_exit", 14, "ARENA", "game", A, [(3.0, "WILLIAM", "Clock out door. Very funny, server.")],
      keys=cut([(0, (0, -6, 1.6), (0, 5.6, 3.4), 30), (4, (0, -6, 1.6), (0, 5.6, 3.4), 30), None, (4.03, (2.6, -1.4, 1.3), (7.6, 4.8, 1.0), 32), (14, (3.4, 0.2, 1.3), (7.8, 4.8, 1.0), 32)]), after=a)
# 2. the swamp edge
A = trio(0, -1.0, N, dx=1.1); pets_follow(A, 0.5, 6, 0, 0.2)
for n in KG: A[n].look(4, 20, 0, 0.2)
A["WilliamGim"].pose(9, "scared").pose(12, "stand")
scene("swamp_edge", 20, "SWAMP", "dusk", A, [(1.0, "EMMA", "It smells purple."), (3.8, "JACK", "Purple is not a smell."), (6.0, "EMMA", "Then why can I smell it?"),
      (9.6, "WILLIAM", "Something just bubbled. Big bubble. Big."), (14.4, "JACK", "There is a path. Stones. Easy.")], view=-pi / 2 + 0.35, dist=9, high=1.4, after=swamp)
# 3. Finx scouts
A = trio(0, 0.2, N, dx=1.1); A["Dagon"] = Act(0.4, -0.4, N, "sit"); A["Axolotl"] = Act(1.4, -0.4, N, "sit")
A["Finx"] = Act(-1.0, 0.6, N)
for k in range(1, 9): A["Finx"].go(0.8 + 0.45 * (k - 1), 0.8 + 0.45 * k, ST_[k][0], ST_[k][1], "run")
for k in range(7, -1, -1): A["Finx"].go(9 + 0.45 * (7 - k), 9 + 0.45 * (8 - k), ST_[k][0], ST_[k][1], "run")
A["Finx"].go(12.7, 13.4, -1.0, 0.8, "run").face(13.6, N).pose(14, "happy")
scene("scout", 20, "SWAMP", "dusk", A, [(1.0, "EMMA", "Finx, check the stones for us."), (6.4, "WILLIAM", "She is fast."), (9.6, "JACK", "Show off."),
      (14.4, "EMMA", "All stones safe. Good girl.")], view=-pi / 2 - 0.4, dist=10, high=1.0, after=swamp)
# 4. William works out the jumps
A = trio(0, 0.2, N, dx=1.1); A["Dagon"] = Act(0.4, -0.4, N, "fly", z=1.0); A["Axolotl"] = Act(1.4, -0.4, N); A["Finx"] = Act(-1.0, 0.8, N)
A["WilliamGim"].go(0.5, 1.5, ST_[0][0], ST_[0][1] - 0.2, "walk")
for i, n in enumerate(("WilliamGim", "EmmaGim", "JackGim")):
    for k in range(1, 5):
        t = 7 + i * 1.6 + k * 1.2; A[n].go(t, t + 0.55, ST_[k][0], ST_[k][1] - 0.15 * i, "walk").hop(t, 0.35)
A["Finx"].go(7, 15, ST_[5][0], ST_[5][1], "run"); A["Axolotl"].go(8, 18, ST_[3][0] + 0.4, ST_[3][1], "walk"); A["Dagon"].go(8, 18, ST_[4][0], ST_[4][1], "fly")
scene("stones", 24, "SWAMP", "dusk", A, [(1.0, "WILLIAM", "Gap one, one point one five. Gap two, the same."), (5.0, "WILLIAM", "Short hops. Land in the middle. Do not run."),
      (14.0, "EMMA", "Nice and slow."), (17.6, "WILLIAM", "This is just a number line with water.")], view=-pi / 2 + 0.6, dist=8, after=swamp)
# 5. Jack shows off
A = {"WilliamGim": Act(ST_[4][0], ST_[4][1], N), "EmmaGim": Act(ST_[4][0] - 0.5, ST_[4][1] - 0.3, N), "JackGim": Act(ST_[4][0] + 0.2, ST_[4][1] - 0.6, N),
     "Finx": Act(ST_[5][0], ST_[5][1], N, "sit"), "Axolotl": Act(ST_[3][0] + 0.4, ST_[3][1], N, "sit"), "Dagon": Act(ST_[4][0], ST_[4][1] + 0.4, N, "fly", z=1.0)}
A["JackGim"].go(4, 4.6, ST_[6][0], ST_[6][1], "run").hop(4, 0.5).go(5.2, 6, ST_[8][0] + 0.9, ST_[8][1] - 0.4, "run").hop(5.2, 0.7)
A["JackGim"].go(6.2, 8, ST_[8][0] + 0.9, ST_[8][1] - 0.4, "walk", z=-0.42).pose(6.2, "scared")
A["WilliamGim"].pose(6.4, "scared"); A["EmmaGim"].go(7, 9, ST_[6][0], ST_[6][1], "run")
def a(): swamp(); burst("SWAMP", (ST_[8][0] + 0.9, ST_[8][1] - 0.4, 0.0), 6.2, (0.55, 0.3, 0.65), 10, 0.7, (0, 0, 1), 0.06, 0.8, 7)
scene("show_off", 22, "SWAMP", "dusk", A, [(1.0, "JACK", "Watch this. Double skip."), (3.0, "WILLIAM", "Jack, the numbers say short—"), (6.4, "JACK", "Whoa! Whoa! It is sucking me in!"),
      (10.2, "EMMA", "Stop wriggling! You sink faster!"), (14.4, "JACK", "I am not wriggling, I am swimming!"), (18.0, "WILLIAM", "That is the same thing in a swamp.")], view=-pi / 2 + 0.2, after=a)
# 6. the rescue
P8 = (ST_[8][0] + 0.9, ST_[8][1] - 0.4); P6 = ST_[6]
A = {"JackGim": Act(P8[0], P8[1], N, "scared", z=-0.42), "EmmaGim": Act(P6[0], P6[1], E + 0.6), "WilliamGim": Act(ST_[5][0], ST_[5][1], E + 0.5),
     "Dagon": Act(P8[0], P8[1] + 0.8, So, "fly", z=1.2), "Finx": Act(ST_[7][0], ST_[7][1], E, "sit"), "Axolotl": Act(ST_[5][0] + 0.5, ST_[5][1], N)}
A["Dagon"].go(2, 4, P8[0], P8[1] + 0.3, "fly", z=0.7).go(4.5, 8, P6[0] + 0.4, P6[1] + 0.3, "fly", z=1.0)
A["JackGim"].go(4.5, 8, P6[0] + 0.5, P6[1] + 0.1, "walk", z=0.0).pose(8.2, "stand").tilt(8.4, 0.7).tilt((8.4) + 0.6, 0.0)
A["Axolotl"].go(9, 12, P6[0] + 0.9, P6[1] - 0.2, "walk").face(12.2, W_)
def a(): swamp(); halo("SWAMP", (P6[0] + 0.5, P6[1] + 0.1, 0.35), 13, 16.5)
scene("rescue", 20, "SWAMP", "dusk", A, [(1.0, "EMMA", "Dagon! Grab him! Grab his antenna!"), (6.0, "JACK", "Ow ow ow. Okay. Thank you. Ow."), (10.4, "WILLIAM", "Axolotl, he is all yours."),
      (16.0, "JACK", "I had it under control."), (17.8, "EMMA", "You really did not.")], view=-pi / 2 - 0.5, after=a)
# 7. resting on the crates
C = SW["crates"][0].location; CX, CY = C.x, C.y
A = stand({"JackGim": (CX - 0.4, CY - 0.6, N, "sit"), "WilliamGim": (CX + 0.5, CY - 0.6, W_ + 0.4, "sit"), "EmmaGim": (CX - 1.1, CY - 0.2, E - 0.4, "sit")})
A.update({"Finx": Act(CX - 1.6, CY - 1.0, N, "sit"), "Dagon": Act(CX + 0.2, CY - 1.3, N, "sit"), "Axolotl": Act(CX + 1.2, CY - 1.1, N, "sit")})
scene("crates", 18, "SWAMP", "night", A, [(1.0, "WILLIAM", "Halfway. I think. The map is not finished here either."), (5.6, "EMMA", "Do you think Sprocket found his brother?"),
      (10.0, "JACK", "If anybody can find somebody, it is a guy who knows every crate."), (14.4, "EMMA", "That was almost nice, Jack.")], view=-pi / 2 + 0.6, dist=5, after=swamp)
# 8. Glitch watches from the fog
A = {"Glitch": Act(6, 16, W_ + 0.5).look(2, 18, 0, -0.2), "JackGim": Act(CX - 0.4, CY - 0.6, N, "sit")}
def a(): swamp(); fogpix("SWAMP", (6, 16, 0.6), 0, 999, 16, 1.0)
scene("glitch_watch", 18, "SWAMP", "night", A, [(5.0, "VIRUS", "There he is. The one who opened the door."), (11.0, "GLITCH", "The button boy.")],
      keys=cut([(0, (9, 11, 1.2), (6, 16, 0.6), 40), (9, (9.4, 11.6, 1.2), (6, 16, 0.6), 45), None, (9.03, (6.8, 14.6, 0.6), (6, 16, 0.6), 50), (18, (6.9, 14.8, 0.6), (6, 16, 0.6), 50)]), after=a)
# 9. Glitch speaks to Jack alone
A = {"JackGim": Act(CX - 0.4, CY - 0.6, N, "sit").pose(1, "stand").go(2, 6, CX + 1.6, CY + 1.6, "walk").face(6.2, N + 0.5), "Glitch": Act(4.0, 15, W_ + 0.5).go(4, 7, 3.4, 13.6, "sneak").face(7.2, So + 0.9)}
A["JackGim"].pose(9, "scared").pose(16, "stand")
def a(): swamp(); fogpix("SWAMP", (3.4, 13.6, 0.6), 0, 999, 14, 0.9)
scene("glitch_talk", 22, "SWAMP", "night", A, [(1.0, "JACK", "Hello? Sprocket?"), (7.6, "GLITCH", "You pressed it. Twice."), (10.4, "JACK", "How do you know that?"),
      (13.0, "VIRUS", "I was on the other side of the door, waiting. Thank you."), (17.6, "JACK", "No. I did not mean... It was a dare!")], view=pi / 2 - 0.4, dist=4.5, after=a)
# 10. Jack rejoins
A = stand({"WilliamGim": (CX + 0.5, CY - 0.6, W_ + 0.4, "sit"), "EmmaGim": (CX - 1.1, CY - 0.2, E - 0.4)})
A["JackGim"] = Act(CX + 1.6, CY + 1.6, So).go(0.5, 4, CX - 0.4, CY - 0.4, "walk").face(4.2, N)
A["EmmaGim"].face(3.4, N - 0.6)
scene("rejoin", 18, "SWAMP", "night", A, [(1.0, "EMMA", "Where did you go?"), (3.0, "JACK", "Nowhere. Bathroom. Swamp bathroom."), (7.0, "EMMA", "You look like you saw a ghost."),
      (10.4, "JACK", "Just a fogged gim. Far away. It is fine."), (14.2, "WILLIAM", "Then we should go. Before it is not far away.")], view=-pi / 2 + 0.4, dist=5, after=swamp)
# 11. the fog patch
A = trio(0, 15, N, dx=1.0); pets_follow(A, 0.5, 18, 0, 21)
group_go(A, KG, 2, 18, 0, 21.5, "sneak", 1.0)
def a(): swamp(); fogpix("SWAMP", (0, 18.5, 0.4), 0, 999, 40, 2.4, seed=9)
scene("fog_patch", 22, "SWAMP", "night", A, [(1.0, "WILLIAM", "Fog across the path. No way round."), (5.0, "EMMA", "Finx knows the way. Follow her tail."), (10.0, "JACK", "Do not breathe it. Do not touch it."),
      (15.6, "WILLIAM", "I can feel it trying to make me bored.")], view=-pi / 2 - 0.3, dist=8, after=a)
# 12. the far side
A = trio(0, 21.5, N, dx=1.0); pets_follow(A, 0.5, 5, 0.4, 22.8)
for n in KG: A[n].pose(8, "scared").pose(12, "stand")
scene("far_side", 20, "SWAMP", "night", A, [(1.0, "EMMA", "We made it. Everybody here? Everybody coloured?"), (5.0, "WILLIAM", "Still blue. Still me."), (8.2, "JACK", "What was that noise?"),
      (11.6, "WILLIAM", "Something very big. Very wet. And very... royal?")], view=pi / 2 + 0.5, after=swamp)
# 13. the bridge
A = trio(0, 1.6, N, dx=1.1); pets_follow(A, 0.5, 6, 0, 2.8)
for n in KG: A[n].go(1, 5, A[n].path[0][1].x, 3.4, "walk").look(6, 18, 0, 0.1)
scene("bridge_view", 18, "BRIDGE", "night", A, [(2.0, "JACK", "A bridge. Over... nothing. Fog all the way down."), (8.0, "WILLIAM", "The core is past this. Q said so."), (12.4, "EMMA", "Then we cross. Carefully.")],
      keys=cut([(0, (2.2, -2.4, 3.6), (0, 10, 0.2), 28), (18, (1.4, -1.6, 3.2), (0, 11, 0.4), 28)]), after=bridge)
# 14. the Slime King rises
A = trio(0, 3.4, N, dx=1.1); A.update({"Finx": Act(-1.0, 2.8, N), "Dagon": Act(0, 2.4, N, "fly", z=1.0), "Axolotl": Act(1.0, 2.8, N)})
A["SlimeKing"] = Act(0, 15.0, So, z=-3.0).go(2, 7, 0, 15.0, "walk", z=zb(15.0)).hop(8.5, 0.6)
for n in KG: A[n].pose(7.5, "scared")
def a(): bridge(); fogpix("BRIDGE", (0, 15, 2.0), 0, 999, 18, 1.2)
scene("king_rises", 14, "BRIDGE", "night", A, [(9.6, "SLIME", "WHO CROSSES THE KING'S BRIDGE?")],
      keys=cut([(0, (0, 4, 1.0), (0, 15, 0.5), 30), (9, (0, 4.4, 0.9), (0, 15, 2.0), 30), None, (9.03, (-1.6, 12.4, 1.0), (0, 15, 1.4), 32), (14, (-1.7, 12.2, 1.0), (0, 15, 1.4), 32)]), after=a)

# =================================================================== CHAPTER 14: THE KING'S BRIDGE
def king_base(t_clean=None):
    bridge()
    if t_clean is None: fogpix("BRIDGE", (0, 15, 2.0), 0, 999, 18, 1.2)
    else: fogpix("BRIDGE", (0, 15, 2.0), 0, t_clean + 3, 18, 1.2, leave_at=t_clean)
def face_off(king_y=15.0):
    A = trio(0, 3.6, N, dx=1.2); A.update({"Finx": Act(-1.9, 3.0, N), "Dagon": Act(0.6, 2.8, N, "fly", z=1.0), "Axolotl": Act(1.9, 3.0, N)})
    A["SlimeKing"] = Act(0, king_y, So, z=zb(king_y)); return A
# 15. the King
A = face_off(); A["SlimeKing"].pose(3, "cheer").pose(8, "stand")
scene("king", 22, "BRIDGE", "night", A, [(0.6, "SLIME", "I am the Slime King! This bridge is mine! This swamp is mine!"), (6.6, "SLIME", "And the quiet. The quiet is mine too."),
      (11.0, "WILLIAM", "His eyes are purple. Like Q's were."), (14.6, "EMMA", "He is fogged. He is not bad, he is fogged."), (18.6, "JACK", "Can a fogged king step aside?")], after=king_base)
# 16. Emma pleads
A = face_off(13.0); A["EmmaGim"].go(1, 4, -0.4, 4.8, "walk")
A["SlimeKing"].go(12, 14, 0, 11.0, "walk", z=zb(11.0))
scene("plead", 20, "BRIDGE", "night", A, [(1.0, "EMMA", "Your Majesty! We just need to get to the core!"), (6.0, "SLIME", "The core wants quiet. You are loud."),
      (10.4, "EMMA", "We will be really quiet! Super quiet!"), (14.6, "SLIME", "Not quiet enough.")], after=king_base)
# 17. round one: the slam
A = face_off(11.0); A["SlimeKing"].go(0.5, 3, 0, 6.4, "walk", z=zb(6.4)).hop(4, 1.0)
for i, n in enumerate(KG): A[n].hop(5.1 + 0.08 * i, 0.9).pose(7, "scared").pose(10, "stand")
A["EmmaGim"].go(1, 3, -1.8, 3.2, "run"); A["Finx"].hop(5.1, 0.6); A["Axolotl"].hop(5.2, 0.5)
def a(): king_base(); ring("BRIDGE", (0, 6.4, 0.15), 5.0, reach=4.0)
scene("slam", 22, "BRIDGE", "night", A, [(1.0, "WILLIAM", "He is coming! Boots! Jump on my count!"), (4.0, "WILLIAM", "Now!"), (8.0, "JACK", "Speed boots! Best purchase ever!"),
      (12.0, "SLIME", "Hop, hop, little frogs. Hop away.")], view=-pi / 2 + 0.6, dist=8, after=a)
# 18. the slime wave
A = face_off(6.4); A["SlimeKing"].pose(2, "cheer").pose(5, "stand")
A["WilliamGim"].go(2, 3.5, 0, 4.2, "run"); A["JackGim"].go(2, 3.5, -0.8, 3.5, "run"); A["EmmaGim"].go(2, 3.5, 0.8, 3.5, "run")
def a():
    king_base(); halo("BRIDGE", (0, 4.4, 0.6), 4.0, 12, (0.6, 0.5, 1.0), 1.3)
    for k in range(6): burst("BRIDGE", (0, 6.0, 0.6), 4.5 + 0.12 * k, SK_GREEN, 6, 2.0, (0, -1, 0.1), 0.14, 0.7, 30 + k)
scene("wave", 22, "BRIDGE", "night", A, [(1.0, "SLIME", "Slime wave!"), (3.0, "WILLIAM", "Shield! Everybody behind me!"), (8.4, "EMMA", "It is holding!"),
      (12.4, "WILLIAM", "Two hundred energy well spent."), (16.4, "SLIME", "Clever little shield. Clever little gims.")], view=pi / 2 + 0.3, after=a)
# 19. Jack charges
A = face_off(6.4); A["JackGim"].go(1, 2.4, 0, 5.8, "run").tilt(2.6, 0.7).tilt((2.6) + 0.6, 0.0).go(2.6, 3.6, 0, 3.0, "run", z=0).pose(4, "stand")
A["SlimeKing"].hop(2.2, 0.3); A["EmmaGim"].go(4, 5.2, -0.5, 3.2, "run")
scene("charge", 22, "BRIDGE", "night", A, [(0.6, "JACK", "Enough! Hyaaa!"), (4.4, "EMMA", "Jack! What was that?"), (6.6, "JACK", "I thought if I just—"),
      (8.6, "EMMA", "You never think! You just press things!"), (12.6, "JACK", "What is that supposed to mean?"), (16.0, "WILLIAM", "Guys. Giant slime. Focus.")], view=-pi / 2 - 0.6, after=king_base)
# 20. William's plan
A = stand({"JackGim": (-0.6, 2.6, E), "WilliamGim": (0, 3.0, So), "EmmaGim": (0.6, 2.6, W_)}); A.update({"Finx": Act(-1.4, 2.2, N + 0.4), "Dagon": Act(0, 2.0, N, "sit"), "Axolotl": Act(1.4, 2.2, N - 0.4)})
A["SlimeKing"] = Act(0, 6.4, So, z=zb(6.4))
scene("plan", 20, "BRIDGE", "night", A, [(0.6, "WILLIAM", "Look at his crown. There is a crack. Purple."), (4.6, "WILLIAM", "The fog got in there. Like a splinter."), (8.4, "EMMA", "So we fix the crack."),
      (11.2, "JACK", "Dagon dries him out, Finx gets the crown, Axolotl heals it."), (15.6, "EMMA", "That is... actually a good plan."), (17.8, "JACK", "I have them sometimes.")], view=pi / 2, dist=4, after=king_base)
# 21. Dagon's fire
A = face_off(6.4); A["Dagon"].go(1, 3, 0, 5.0, "fly", z=1.6)
A["SlimeKing"].pose(4, "scared")
def a():
    king_base()
    for k in range(5): burst("BRIDGE", (0, 5.1, 1.55), 3.5 + 0.6 * k, seed=40 + k, dirn=(0, 1, -0.2), n=10, reach=1.6)
    burst("BRIDGE", (0, 6.4, 1.4), 7.0, (0.9, 0.9, 0.95), 18, 1.6, (0, 0, 1), 0.12, 2.0, 60)
    sk = GIM["SlimeKing"]["root"]; at(sk, "scale", 0, (1, 1, 1)); at(sk, "scale", 6, (1, 1, 1)); at(sk, "scale", 10, (0.75, 0.75, 0.75))
scene("dagon_fire", 20, "BRIDGE", "night", A, [(1.0, "JACK", "Dagon! Big fire! The biggest!"), (8.0, "SLIME", "Hot! Too hot! I am drying out!"), (12.4, "WILLIAM", "He is shrinking! Steam! It is working!")],
      view=-pi / 2 + 0.7, dist=7, after=a)
# 22. Finx takes the crown
A = face_off(6.4); A["Finx"].go(1, 2.4, -0.8, 6.0, "run").hop(2.4, 0.9).go(3.6, 5, -1.6, 3.2, "run").pose(5.4, "happy")
A["SlimeKing"].pose(3, "scared").pose(8, "stand")
def a():
    king_base(); sk = GIM["SlimeKing"]["root"]; at(sk, "scale", 0, (0.75, 0.75, 0.75)); at(sk, "scale", 20, (0.75, 0.75, 0.75))
    c = CROWN; p0 = tuple(c.location); at(c, "location", 0, p0); at(c, "location", 2.6, p0); at(c, "location", 3.2, (0.4, 0.9, 1.4)); at(c, "location", 3.8, (0.6, 3.0, -0.6))
    at(c, "rotation_euler", 2.6, (0, 0, 0)); at(c, "rotation_euler", 3.8, (1.2, 0.3, 0))
scene("crown", 22, "BRIDGE", "night", A, [(1.0, "EMMA", "Finx! The crown! Go!"), (4.4, "SLIME", "My crown! Give it back, you little thief!"), (9.0, "EMMA", "Good girl! Good, good girl!"),
      (13.0, "WILLIAM", "Look. The crack. The fog is leaking out of it.")], view=-pi / 2 - 0.5, after=a)
# 23. Axolotl heals the crack
A = face_off(6.4); A["Axolotl"].go(1, 5, 0.5, 5.6, "walk").face(5.2, N).pose(6, "happy")
A["SlimeKing"].pose(0, "scared").pose(12, "stand")
def a():
    king_base(9.0); sk = GIM["SlimeKing"]["root"]; at(sk, "scale", 0, (0.75, 0.75, 0.75)); at(sk, "scale", 14, (0.75, 0.75, 0.75)); at(sk, "scale", 18, (1, 1, 1))
    at(CROWN, "location", 0, (0.6, 3.0, -0.6)); at(CROWN, "rotation_euler", 0, (1.2, 0.3, 0)); halo("BRIDGE", (0, 6.4, 1.2), 6, 11, (0.5, 1.0, 0.8), 1.2)
scene("heal", 20, "BRIDGE", "night", A, [(1.0, "WILLIAM", "Go on, little doctor."), (7.6, "EMMA", "It is working. His eyes!"), (12.0, "SLIME", "Oh. Oh my. Oh, my head."),
      (15.6, "JACK", "He is green again!")], view=pi / 2 + 0.6, after=a)
# 24. the apology
A = face_off(6.4); A["SlimeKing"].hop(16, 0.2); A["Finx"] = Act(-1.0, 5.4, N).go(14, 16, -0.6, 5.9, "walk")
def a():
    bridge(); at(CROWN, "location", 0, (0.6, 3.0, -0.6)); at(CROWN, "location", 15.4, (0.6, 3.0, -0.6)); at(CROWN, "location", 16.4, (0, 0, 0.84))
    at(CROWN, "rotation_euler", 0, (1.2, 0.3, 0)); at(CROWN, "rotation_euler", 15.4, (1.2, 0.3, 0)); at(CROWN, "rotation_euler", 16.4, (0, 0, 0))
scene("apology", 26, "BRIDGE", "night", A, [(1.0, "SLIME", "Children. Pets. I am mortified. Truly. Royally."), (6.0, "SLIME", "A voice told me the swamp would be so peaceful if it were silent."),
      (11.0, "SLIME", "Silent! A swamp! Swamps are supposed to burble!"), (15.6, "EMMA", "Finx, give it back."), (18.6, "SLIME", "Thank you. Cross my bridge with my blessing."),
      (22.6, "SLIME", "And hurry. The bridge is old, and so am I.")], after=a)
# 25. crossing
Y1 = 18.6
A = trio(0, 3.6, N, dx=1.0); A["SlimeKing"] = Act(0, 6.4, So, z=zb(6.4)).go(0.5, 4, 1.6, 3.0, "walk", z=0).face(4.2, N)
for i, n in enumerate(KG):
    dx = (i - 1) * 0.6; t0 = 3 + 0.4 * i
    A[n].go(t0, t0 + 3, dx, 7, "walk", z=zb(7)).go(t0 + 3, t0 + 6, dx, 11, "walk", z=zb(11)).go(t0 + 6, t0 + 9, dx, 15, "walk", z=zb(15)).go(t0 + 9, t0 + 11, dx, Y1, "walk", z=0)
A["Finx"] = Act(-0.8, 3.0, N).go(3, 13, -0.4, Y1 + 0.6, "walk"); A["Axolotl"] = Act(0.8, 3.0, N).go(3.6, 14, 0.5, Y1 + 0.5, "walk"); A["Dagon"] = Act(0, 2.8, N, "fly", z=1.2).go(3, 13, 0, Y1 + 0.8, "fly")
A["SlimeKing"].pose(15, "cheer")
scene("crossing", 20, "BRIDGE", "night", A, [(1.0, "SLIME", "Go, go! Mind the third plank. And the ninth. And most of them."), (8.6, "WILLIAM", "Do not look down."),
      (10.6, "JACK", "I looked down."), (15.4, "SLIME", "Farewell, loud ones! Stay loud!")], view=-pi / 2 + 0.5, dist=11, high=1.4, after=bridge)
# 26. the collapse and the trapdoor
A = trio(0, Y1, So, dx=0.6); A.update({"Finx": Act(-0.4, Y1 + 0.6, So), "Axolotl": Act(0.5, Y1 + 0.5, So), "Dagon": Act(0, Y1 + 0.8, So, "fly", z=1.2)})
for n in KG: A[n].pose(3.5, "scared").go(9, 10.2, A[n].path[0][1].x, Y1 + 0.2, "walk", z=-6)
for n in ("Finx", "Axolotl"): A[n].go(9.2, 10.4, A[n].path[0][1].x, Y1 + 0.6, "walk", z=-6)
A["Dagon"].go(9.6, 11, 0, Y1 + 0.8, "fly", z=-6)
def a():
    bridge()
    for i, p in enumerate(PL):
        t = 2.0 + 0.12 * (len(PL) - i); z0 = p.location.z; at(p, "location", t, tuple(p.location)); at(p, "location", t + 1.6, (p.location.x, p.location.y, z0 - 8)); at(p, "rotation_euler", t + 1.6, (0.6, 0.3, 0.2))
scene("collapse", 18, "BRIDGE", "night", A, [(1.0, "EMMA", "We made it!"), (3.6, "WILLIAM", "The bridge! It is going!"), (7.6, "JACK", "Back from the edge! Back!"),
      (9.4, "EMMA", "The ground is opening!"), (11.0, "JACK", "Not again!")],
      keys=cut([(0, (2.8, 23.6, 2.0), (0, Y1, 0.5), 30), (8.6, (3.0, 23.8, 2.2), (0, Y1, 0.4), 30), None, (8.63, (0, Y1 + 3.2, 1.6), (0, Y1, -1.0), 32), (18, (0, Y1 + 3.0, 1.2), (0, Y1, -3.0), 32)]), after=a)
# 27. backstage landing (hand-off 7->8)
A = {n: Act(x, 14, So, "stand", z=6).go(0.4, 1.4, x, 14, "walk", z=0).pose(1.4, "scared").pose(4, "stand") for n, x in zip(KG, (0, 1.2, -1.2))}
A["JackGim"].tilt(1.4, 0.7).tilt((1.4) + 0.6, 0.0)
A.update({"Finx": Act(-2.2, 14.2, So, z=6).go(0.6, 1.6, -2.2, 14.2, "walk", z=0).pose(4, "sit"), "Axolotl": Act(2.0, 14.3, So, z=6).go(0.7, 1.7, 2.0, 14.3, "walk", z=0).pose(4, "sit"),
          "Dagon": Act(0.6, 14.8, So, "fly", z=4).go(0.5, 2.5, 0.6, 14.8, "fly", z=0).pose(2.6, "sit")})
A["Sprocket"] = Act(6, 12, W_).go(6, 10, 3, 13.6, "run").face(10.2, W_ + 0.5)
def a(): lights(SETS["BACK"][1]["lights"], 600) if "lights" in SETS["BACK"][1] else None
scene("landing", 16, "BACK", "backstage", A, [(2.0, "WILLIAM", "Ow. Where are we?"), (4.6, "EMMA", "Backstage. The crates. We fell through the floor of the map."),
      (8.2, "SPROCKET", "There you are! I came the short way. Q told me where Cog is."), (13.0, "JACK", "Where?")],
      keys=cut([(0, (4, 10, 1.6), (0, 14, 1.4), 32), (2, (4, 10, 1.3), (0, 14, 0.6), 34), (16, (4, 10, 1.2), (0, 14, 0.5), 35)]), after=a)
