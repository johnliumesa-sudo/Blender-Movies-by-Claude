# Episode 3 "Hometown": ch.5 Home Side, ch.6 Day Off. Starts on hand-off 2->3, ends on 3->4.
SET_LIST = [("TOWN", g2.town, (0, 0, 0)), ("HOME", g2.home, (300, 0, 0)), ("DINER", g2.diner, (600, 0, 0))]
EXN = [e[0] for e in gc.EXTRAS]; NMN = [e[0] for e in gc.NAMED]
GIMS = [gc.JACK_GIM, gc.WILL_GIM, gc.EMMA_GIM] + gc.NAMED + [g for g in gc.NAMED2 if g[0] in ("DJLoop", "BakerCrumb", "PostgimZip")] + gc.EXTRAS[:30]
# ==== SHOTS
TW = SETS["TOWN"][1]; HM = SETS["HOME"][1]; DN = SETS["DINER"][1]
KG = ["JackGim", "WilliamGim", "EmmaGim"]; FOLK = EXN[:30]
def town_base(lamp_e=6.0, night=False):
    for g in TW["lamps"]: glowk(g, 0, lamp_e); ekey(own(g), ST.f1, lamp_e)
    lights(TW["lights"], 220 if night else 70)
    for f in range(ST.f0, ST.f1 + 1, 12): keyv(TW["bolt"], "rotation_euler", f, (0, 0, f * 0.03)); keyv(TW["bolt"], "location", f, (0, 0, 1.75 + 0.08 * math.sin(f * 0.05)))
def stroll(A, names, seed, t_end, lanes=(-1.7, -1.0, 1.0, 1.7), x_range=(-30, 30)):
    r = random.Random(seed)
    for i, n in enumerate(names):
        d = 1 if r.random() < 0.5 else -1; y = lanes[i % len(lanes)] + r.uniform(-0.2, 0.2); x0 = r.uniform(*x_range); sp = r.uniform(0.7, 1.1)
        A[n] = Act(x0, y, E if d > 0 else W_).go(0, t_end, x0 + d * sp * t_end, y, "walk")
def pix_on():
    for i, p in enumerate(TW["pix"]):
        keyv(p, "scale", 1, (0, 0, 0)); keyv(p, "scale", ST.f0, (1, 1, 1)); keyv(p, "scale", ST.f1, (1, 1, 1)); keyv(p, "scale", ST.f1 + 1, (0, 0, 0))
def dark_edge():
    glowk(TW["edge_lamp"], 0, 0.0); glowk(TW["edge_lamp"], 99, 0.0)
FW = []
def burst(t, x, y, z, col, n=10):
    """A firework: a glowing core and a ring of sparks that fly out and vanish (inside after=)."""
    r = random.Random(int(t * 100 + x)); R0 = SETS["TOWN"][0]
    for k in range(n):
        a = 2 * pi * k / n; s = gc.prim("sphere", (0.08,) * 3, (x, y, z), gs.glow(col, 8), R0)
        f0 = ST.fr(t); f1 = ST.fr(t + 1.2)
        for f, v in ((1, (0, 0, 0)), (f0 - 1, (0, 0, 0)), (f0, (1, 1, 1)), (f1, (0.4, 0.4, 0.4)), (f1 + 1, (0, 0, 0))): keyv(s, "scale", f, v)
        keyv(s, "location", f0, (x, y, z)); keyv(s, "location", f1, (x + 2.2 * math.cos(a), y + 0.6 * r.uniform(-1, 1), z + 2.2 * math.sin(a) - 0.5))

# =================================================================== CHAPTER 5: HOME SIDE
# 1. hand-off 2->3: the dead lamp at the edge of the map, nobody in frame
def a(): town_base(6.0, night=True); dark_edge(); pix_on()
shot("dark_lamp", 5, "TOWN", [(0, (36.4, -1.2, 0.9), (38.5, 0, 1.5), 40), (5, (36.3, -1.25, 0.9), (38.5, 0, 1.5), 40)], {}, "night", after=a)
# 2. morning at the Dottersons': Dot wakes the kids
A = stand({"JackGim": (5.1, 4.9, So, "sit_slump", 0.15), "WilliamGim": (6.2, 4.9, So, "sit_slump", 0.15), "EmmaGim": (7.3, 4.9, So, "sit_slump", 0.15),
           "Dot": (1.0, 0.6, N)})
A["Dot"].go(1.0, 4.0, 4.6, 4.0, "run").hop(4.3, 0.35).hop(5.2, 0.35).face(4.2, N)
A["JackGim"].pose(6.5, "startle").pose(7.4, "stand").hop(6.4, 0.3)
A["WilliamGim"].pose(9.5, "stand"); A["EmmaGim"].pose(8.5, "stand")
scene("morning", 16, "HOME", "dawn_in", A, [(5.0, "DOT", "Wake up! Wake up! The new hires are awake!"), (8.6, "JACK", "We are now."),
      (11.0, "DOT", "Mama made energy porridge. It glows!"), (13.8, "WILLIAM", "Porridge should not glow.")], view=-pi / 2 - 0.3)
# 3. energy porridge
A = stand({"Mama": (1.6, 3.4, E), "Pops": (2.4, 4.3, So), "Dot": (3.2, 3.6, W_ + 0.3), "JackGim": (2.0, 2.5, N), "WilliamGim": (2.8, 2.5, N), "EmmaGim": (3.3, 2.9, W_ + 0.6)})
A["Mama"].go(0.5, 2.0, 2.0, 3.2, "walk").face(2.2, So).hop(3.0, 0.12).go(3.5, 4.5, 1.6, 3.4, "walk").face(4.6, E)
A["JackGim"].hop(9.5, 0.3).pose(10, "cheer").pose(13, "stand"); A["WilliamGim"].look(15, 18, 0.0, -0.4)
scene("porridge", 24, "HOME", "dawn_in", A, [(1.0, "MAMA", "Eat up. Nobody leaves my table empty."), (4.5, "EMMA", "Thank you, Mrs. Dotterson."),
      (7.0, "MAMA", "Mama. Everyone calls me Mama."), (9.6, "JACK", "This tastes like a level up."), (12.5, "POPS", "That is the energy. Do not spill it."),
      (15.2, "WILLIAM", "It is counting down in the bowl."), (18.0, "POPS", "Everything here counts down. That is why we work."), (21.6, "DOT", "Jack has zero! I checked!")])
# 4. the energy rule
A = stand({"Pops": (2.4, 4.3, So), "Mama": (1.6, 3.4, E), "Dot": (3.2, 3.6, W_ + 0.3), "JackGim": (2.0, 2.5, N), "WilliamGim": (2.8, 2.5, N), "EmmaGim": (3.3, 2.9, W_ + 0.6)})
A["Pops"].go(4, 6, 2.4, 3.9, "walk"); A["JackGim"].pose(10.5, "scared").pose(13, "stand"); A["EmmaGim"].look(14, 19, -0.5)
scene("energy_rule", 20, "HOME", "dawn_in", A, [(0.6, "POPS", "Energy is money. Energy is food."), (3.4, "POPS", "Run out, and you fade. Grey. Quiet."),
      (6.6, "WILLIAM", "So it is a currency and a health bar."), (9.4, "JACK", "And we have none of either."), (12.4, "MAMA", "Then you earn some. Chef Byte needs hands."),
      (15.6, "EMMA", "We do not have hands."), (17.6, "MAMA", "Neither does Chef. Go on.")])
# 5. walk to the diner, Dot leading
A = {}; stroll(A, FOLK[:16], 31, 14)
A.update({"Dot": Act(14, -0.6, W_).go(0, 14, 1, -0.6, "walk").hop(5, 0.25).hop(10, 0.25), "JackGim": Act(15.2, -0.2, W_).go(0.3, 14, 2.2, -0.2, "walk"),
          "WilliamGim": Act(15.6, -1.1, W_).go(0.5, 14, 2.6, -1.1, "walk"), "EmmaGim": Act(16.2, -0.6, W_).go(0.4, 14, 3.2, -0.6, "walk")})
scene("walk_diner", 14, "TOWN", "day", A, [(2.0, "DOT", "That is the bakery. That is the hat shop. That is my friend."), (6.2, "JACK", "Which one is your friend?"),
      (8.0, "DOT", "All of them!"), (10.4, "EMMA", "Everyone is so slow and happy."), (12.6, "WILLIAM", "Statistically, suspicious.")], view=-pi / 2 + 0.5, after=lambda: town_base(1.5))
# 6. Chef Byte hires them
A = stand({"ChefByte": (5.2, 4.9, So), "JackGim": (4.4, 2.6, N), "WilliamGim": (5.2, 2.6, N), "EmmaGim": (6.0, 2.6, N), "Dot": (3.4, 2.2, N + 0.4)})
A["ChefByte"].go(2, 4, 5.2, 3.6, "walk").hop(9, 0.15); A["JackGim"].pose(16, "cheer").pose(18, "stand")
scene("diner_hire", 22, "DINER", "indoor", A, [(0.8, "DOT", "Chef! I brought you workers!"), (3.4, "CHEF", "Workers. Hm. You ever flipped a burger?"),
      (6.6, "JACK", "In a game, a thousand times."), (8.8, "CHEF", "This is a game. Different rules."), (11.6, "WILLIAM", "What does it pay?"),
      (13.4, "CHEF", "Ten energy a plate. Drop one, I keep it."), (16.6, "JACK", "We are going to be rich."), (19.2, "EMMA", "We are going to be fine. Probably.")])
# 7. the lunch rush goes wrong
A = stand({"ChefByte": (5.2, 5.4, So), "JackGim": (3.2, 3.2, E), "WilliamGim": (6.0, 3.2, W_), "EmmaGim": (2.6, 1.8, E), "Coinz": (2.6, 1.05, E, "sit", 0.22),
           "Towngim1": (5.2, 1.05, W_, "sit", 0.22) if "Towngim1" in GIM else (5.2, 1.05, W_), "Astro": (7.8, 1.05, W_, "sit", 0.22), "Pumpkin": (3.1, 3.8, N, "sit", 0.42), "Boo": (4.1, 3.8, N, "sit", 0.42)})
A.pop("Towngim1", None)
A["JackGim"].go(1, 2.5, 4.4, 2.0, "run").go(3, 4.5, 3.0, 1.4, "run").tumble(0).hop(5.0, 0.45).pose(5.4, "scared").go(6, 8, 6.0, 2.4, "run").hop(12, 0.3).pose(12.4, "fall").pose(14, "stand")
A["EmmaGim"].go(2, 4, 5.0, 1.6, "walk").go(6, 8, 7.4, 1.6, "walk").go(15, 17, 3.0, 1.8, "walk")
A["WilliamGim"].look(4, 10, 0.6).pose(18, "think")
A["ChefByte"].hop(13, 0.2).pose(13.2, "startle").pose(15, "stand")
scene("rush", 30, "DINER", "indoor", A, [(0.8, "CHEF", "Order up! Three shakes, two burgers, one quiz fries!"), (4.6, "JACK", "Got it, got it, got it!"),
      (7.0, "COINZ", "Waiter! I ordered the burger, not the floor."), (10.2, "EMMA", "Jack, left foot. Your other left."), (13.4, "CHEF", "That is two plates. I keep them."),
      (16.8, "JACK", "We are going to be poor."), (19.2, "WILLIAM", "Stop. Everyone stop running."), (22.0, "WILLIAM", "We are doing this wrong. It is a routing problem."),
      (26.0, "EMMA", "Explain it in words a person uses.")])
# 8. William's system
A = stand({"ChefByte": (5.2, 4.9, So), "JackGim": (3.2, 3.2, E), "WilliamGim": (5.2, 3.0, So), "EmmaGim": (7.0, 3.2, W_), "Coinz": (2.6, 1.05, E, "sit", 0.22), "Astro": (7.8, 1.05, W_, "sit", 0.22)})
A["JackGim"].go(6, 8, 2.8, 1.5, "walk").go(8.5, 10.5, 3.2, 3.2, "walk").go(14, 16, 2.8, 1.5, "walk").go(16.5, 18.5, 3.2, 3.2, "walk")
A["EmmaGim"].go(7, 9, 7.4, 1.6, "walk").go(9.5, 11.5, 7.0, 3.2, "walk").go(15, 17, 7.4, 1.6, "walk")
A["WilliamGim"].pose(1, "point"); A["ChefByte"].pose(19, "cheer").pose(21, "stand")
scene("system", 22, "DINER", "indoor", A, [(0.6, "WILLIAM", "Jack takes the left booths. Emma, the right."), (3.6, "WILLIAM", "I stand here and call the orders."),
      (6.4, "JACK", "So you stand still and we run."), (8.6, "WILLIAM", "Yes. That is the elegant part."), (12.0, "CHEF", "Huh. Nobody has dropped anything in a minute."),
      (15.4, "EMMA", "One minute is our record."), (18.6, "CHEF", "Kid. You have a head for kitchens.")])
# 9. pay day
A = stand({"Coinz": (4.2, 2.2, N), "JackGim": (3.6, 3.2, So), "WilliamGim": (4.4, 3.4, So), "EmmaGim": (5.2, 3.2, So), "ChefByte": (6.0, 4.6, So)})
A["Coinz"].hop(1.5, 0.2); A["JackGim"].hop(7.5, 0.35).pose(7.8, "cheer").pose(10, "stand"); A["EmmaGim"].hop(8.0, 0.25)
def a():
    for k, (x, y) in enumerate(((3.6, 3.2), (4.4, 3.4), (5.2, 3.2))):
        b = gc.prim("cube", (0.06, 0.02, 0.11), (x, y, 1.25), gs.glow((1.0, 0.85, 0.2), 6), SETS["DINER"][0], rot=(0, 0.5, 0)); appear(b, 4.5 + 0.4 * k, 9.5)
scene("pay", 16, "DINER", "indoor", A, [(0.4, "COINZ", "Best service I ever had after the worst service I ever had."), (4.6, "COINZ", "Thirty energy each. Do not spend it on hats."),
      (8.4, "JACK", "We are going to spend it on hats."), (10.8, "WILLIAM", "Thirty is enough for three porridges and change."), (13.8, "EMMA", "Thank you. Really.")], after=a)
# 10. Sprocket late again, carrying festival crates
A = {}; stroll(A, FOLK[:12], 32, 18)
A.update({"Sprocket": Act(-12, 0.6, E).go(0, 5, -2, 0.6, "run").hop(5.2, 0.4).pose(5.5, "scared").pose(7, "stand").go(14, 18, 14, 0.8, "run"),
          "JackGim": Act(1.5, -0.4, W_), "WilliamGim": Act(2.3, -0.9, W_), "EmmaGim": Act(1.6, -1.4, W_)})
A["JackGim"].look(0, 5, 0.6)
scene("sprocket_late", 18, "TOWN", "day", A, [(1.0, "SPROCKET", "Coming through! Bunting! Very urgent bunting!"), (6.0, "JACK", "Sprocket! What is the rush?"),
      (8.0, "SPROCKET", "Tomorrow is Bolt Day. No games. No players. Day off!"), (11.6, "EMMA", "A whole day off?"), (13.4, "SPROCKET", "The best day! I am late for it already!")],
      view=-pi / 2 - 0.4, after=lambda: town_base(1.5))
# 11. Pops at the corner shop: what a day off is
A = stand({"Pops": (21, 3.6, So), "JackGim": (20.2, 1.4, N), "WilliamGim": (21.0, 1.2, N), "EmmaGim": (21.8, 1.4, N), "Dot": (22.6, 2.4, W_)})
A["Dot"].hop(12, 0.3).hop(13, 0.3)
scene("dayoff", 20, "TOWN", "dusk", A, [(0.6, "POPS", "Once a week the server sleeps. No players log in."), (4.2, "POPS", "No game faces. No eyebrows. We just live."),
      (8.0, "WILLIAM", "So it is a weekend. For a video game."), (11.0, "DOT", "There are fireworks! And a race! And hats!"), (14.6, "JACK", "Best. Job. Ever."),
      (17.0, "EMMA", "We should be looking for a way home.")], view=-pi / 2 + 0.2, after=lambda: town_base(3.5))
# 12. setting up the festival at dusk
A = {}; r_ = random.Random(4)
for i, n in enumerate(FOLK[:18]):
    x = -16 + i * 1.8; A[n] = Act(x, r_.choice((-3.2, 3.2)), N if i % 2 else So).go(1 + r_.uniform(0, 3), 6 + r_.uniform(0, 4), x + r_.uniform(-1, 1), r_.uniform(-1.5, 1.5), "walk").hop(12 + r_.uniform(0, 4), 0.25)
A["Sprocket"] = Act(-6, 0, E).go(0, 6, 2, 0, "run").go(8, 13, -4, 1, "run").go(14, 19, 6, -1, "run")
A["MayorPip"] = Act(0, -1.2, So, "stand", 0.4)
scene("setup", 19, "TOWN", "dusk", A, [(2.0, "MAYOR", "Lanterns left! Bunting right! Confetti, wait for it!"), (7.0, "SPROCKET", "Which right? Your right or my right?"),
      (10.4, "MAYOR", "The festival right, Sprocket!"), (14.0, "SPROCKET", "Got it. No idea. Got it.")], view=-pi / 2, dist=11, after=lambda: town_base(4.5))
# 13. Dot and Jack at bedtime
A = stand({"JackGim": (5.1, 4.9, So, "sit", 0.15), "Dot": (4.4, 4.2, E), "WilliamGim": (6.2, 4.9, So, "sit", 0.15), "EmmaGim": (7.3, 4.6, N)})
A["Dot"].hop(3, 0.2).hop(15, 0.25); A["EmmaGim"].look(0, 24, 0.0, 0.3)
scene("bedtime", 24, "HOME", "night", A, [(0.6, "DOT", "Jack. Jack. What are players like?"), (3.4, "JACK", "Players? Loud. Fast. They never read the rules."),
      (6.8, "DOT", "Are you a player?"), (8.4, "JACK", "I am the best player in my whole school."), (11.4, "WILLIAM", "Third best. I keep the spreadsheet."),
      (14.4, "DOT", "When I grow up I want to be a player."), (17.6, "JACK", "Kid, when you grow up, you will be better than me."), (21.4, "DOT", "Nobody is better than you.")])
# 14. Emma at the window
A = stand({"EmmaGim": (7.3, 5.3, N), "WilliamGim": (6.6, 4.6, N)})
A["WilliamGim"].go(1, 3, 6.7, 5.2, "walk")
scene("window", 20, "HOME", "night", A, [(0.8, "WILLIAM", "You are counting something."), (2.6, "EMMA", "Hours. My mom gets home from her shift at midnight."),
      (6.4, "WILLIAM", "Time here runs slower. I timed the moon."), (9.4, "EMMA", "How much slower?"), (11.0, "WILLIAM", "One day here is about nine minutes there."),
      (14.6, "EMMA", "Then we still have time."), (16.4, "WILLIAM", "We do. Jack is just spending it on hats.")], view=pi / 2 + 0.6)

# =================================================================== CHAPTER 6: DAY OFF
# 15. Bolt Day opens
A = {}; crowd(A, FOLK[:26], 15, (-6, 6, -4.6, -2.0), face=N, cheer_at=(4, 15))
A.update(trio(-2.4, -1.6, N + 0.3)); A["Dot"] = Act(-3.4, -1.4, N); A["MayorPip"] = Act(0, -1.05, So, "stand", 0.4); A["Sprocket"] = Act(3.0, -1.4, N)
A["MayorPip"].pose(3, "cheer").pose(6, "stand")
def a(): town_base(2.0); burst(4, -4, 3, 6, (1.0, 0.8, 0.3)); burst(4.6, 4, 3, 6.5, (0.4, 0.9, 1.0))
scene("bolt_day", 26, "TOWN", "day", A, [(1.0, "MAYOR", "Citizens of Gimtopia! Happy Bolt Day!"), (5.6, "SPROCKET", "Confetti! Now! Was that now?"),
      (9.0, "JACK", "There is a whole festival. For a day off."), (12.2, "DOT", "Every week! Every single week!"), (16.0, "WILLIAM", "This is a very well-run server."),
      (19.4, "EMMA", "Look at them. Nobody is wearing a game face."), (23.0, "JACK", "No eyebrows. Just vibes.")], view=-pi / 2 - 0.2, dist=8, after=a)
# 16. the Mayor's speech
A = {}; crowd(A, FOLK[:26], 16, (-6, 6, -4.6, -2.0), face=N)
A.update(trio(-2.4, -1.6, N + 0.3)); A["MayorPip"] = Act(0, -1.05, So, "stand", 0.4); A["NanaGloop"] = Act(4.4, -2.6, N)
A["MayorPip"].pose(6, "point").pose(9, "stand").hop(17, 0.2).pose(17.2, "cheer").pose(20, "stand")
scene("speech", 22, "TOWN", "day", A, [(0.6, "MAYOR", "One year ago, the server crashed for an hour."), (4.0, "MAYOR", "And we survived! Mostly! Ahem."),
      (7.2, "MAYOR", "Today, we celebrate not crashing!"), (10.0, "NANA", "He gives this speech every week."), (12.6, "EMMA", "Does it ever change?"),
      (14.2, "NANA", "The number of years."), (16.4, "MAYOR", "Let the games, that are not games, begin!")], view=-pi / 2 + 0.25, after=lambda: town_base(2.0))
# 17. DJ Loop
A = {}; crowd(A, FOLK[:24], 17, (-5, 5, -1.5, 1.5), face=None, cheer_at=(1, 5, 9, 13, 17)); A["DJLoop"] = Act(0, 3.4, So, "cheer")
A.update(trio(5.6, -0.6, W_ + 0.4, "cheer")); A["JackGim"].hop(3, 0.3).hop(7, 0.3); A["WilliamGim"].pose(0, "stand").pose(12, "cheer")
scene("dj", 18, "TOWN", "day", A, [(0.6, "LOOP", "Bolt Day! Hands up! Okay, nobody has hands. Eyes up!"), (5.0, "JACK", "This guy is amazing."),
      (7.4, "WILLIAM", "I do not dance. I oscillate."), (10.6, "EMMA", "That is dancing, William."), (13.0, "LOOP", "New kids! Show me your bounce!")], view=-pi / 2 - 0.5, dist=7, after=lambda: town_base(2.0))
# 18. the hat stall
A = stand({"Coinz": (-6, 3.4, So), "JackGim": (-6.8, 1.6, N), "WilliamGim": (-6.0, 1.4, N), "EmmaGim": (-5.2, 1.6, N), "Dot": (-4.4, 1.9, W_ + 0.6)})
A["JackGim"].hop(4, 0.2).look(5, 9, 0.5).hop(14, 0.25).pose(20, "cheer").pose(22, "stand")
scene("hats", 28, "TOWN", "day", A, [(0.6, "COINZ", "Hats! Skins! Everything thirty energy!"), (3.4, "JACK", "Everything? Like, everything?"),
      (5.6, "WILLIAM", "Everything we own is thirty energy, Jack."), (8.6, "JACK", "Then everything is a fair price."), (11.0, "EMMA", "We need that for food."),
      (13.4, "DOT", "Get the crown one! Get the crown one!"), (16.4, "COINZ", "Crown is ninety. Crowns are always ninety."), (19.4, "JACK", "Fine. Just looking. Looking is free?"),
      (22.4, "COINZ", "Looking is two."), (24.4, "WILLIAM", "He is not joking. Check your counter.")], view=-pi / 2 + 0.3, after=lambda: town_base(2.0))
# 19. the race is announced
A = {}; crowd(A, FOLK[:20], 19, (-14, -6, -3.6, -2.6), face=E)
A.update(stand({"MayorPip": (-10, 0.6, So), "JackGim": (-11.0, -1.0, N), "WilliamGim": (-10.2, -1.2, N), "EmmaGim": (-9.2, -1.6, N), "CaptainFlag": (-8.4, -0.6, W_)}))
A["JackGim"].hop(9, 0.3).go(11, 13, -12, 0.0, "walk").face(13.5, E); A["WilliamGim"].go(13, 15, -12, -0.9, "walk").face(15.5, E)
scene("race_call", 18, "TOWN", "day", A, [(0.6, "MAYOR", "The Bolt Dash! From the bakery to the fountain!"), (4.4, "FLAG", "Winner gets fifty energy. Losers get exercise."),
      (8.0, "JACK", "Fifty! I am in."), (10.0, "EMMA", "Jack, you have run once. This morning. Into a wall."), (13.4, "WILLIAM", "I am in too."), (15.0, "JACK", "You? You walk like a calculator.")],
      view=-pi / 2 - 0.3, after=lambda: town_base(2.0))
# 20. the race
A = {}; crowd(A, FOLK[:20], 20, (-14, 6, -3.8, -3.0), face=N, cheer_at=(3, 14, 26))
racers = ["JackGim", "Astro", "Orbit", "Glorb", "Rocketeer"]
for i, n in enumerate(racers):
    A[n] = Act(-25, -1.6 + i * 0.6, E).go(2.0, 26 + i * 0.6, -1.6, -1.6 + i * 0.6, "run")
A["JackGim"] = Act(-25, -1.0, E).go(2.0, 8, -15, -1.0, "run").go(8, 13, -12, -1.6, "run").hop(13.2, 0.4).go(14, 27, -1.6, -1.0, "run")
A["WilliamGim"] = Act(-25, 0.6, E).go(2.0, 6, -23, 0.6, "walk").face(6.2, E - 0.25).go(7, 26, -1.4, 1.4, "run").pose(26.6, "stand")
A["EmmaGim"] = Act(-1.0, 2.4, So, "cheer")
A["Pumpkin"].pose(0, "stand")
scene("race", 32, "TOWN", "day", A, [(0.6, "FLAG", "Ready! Set! Dash!"), (5.0, "JACK", "See you at the finish, slowpoke!"), (9.0, "WILLIAM", "The street curves. I do not."),
      (13.4, "JACK", "Who put a bench there?"), (17.4, "EMMA", "William is cutting across the plaza!"), (21.0, "JACK", "That is cheating!"),
      (23.4, "WILLIAM", "That is a hypotenuse!"), (27.6, "FLAG", "Winner! The one with the glasses!")], view=-pi / 2 - 0.15, dist=9, after=lambda: town_base(2.0))
# 21. after the race
A = stand({"WilliamGim": (-1.4, 1.4, So), "JackGim": (-1.6, -1.0, N, "scared"), "EmmaGim": (-0.6, 2.0, So), "CaptainFlag": (-2.6, 1.6, E)})
A["JackGim"].pose(3, "stand")
def a():
    town_base(2.0); b = gc.prim("cube", (0.07, 0.02, 0.13), (-1.4, 1.4, 1.3), gs.glow((1.0, 0.85, 0.2), 7), SETS["TOWN"][0], rot=(0, 0.5, 0)); appear(b, 3.0, 18)
scene("race_after", 18, "TOWN", "day", A, [(0.6, "JACK", "Rematch. Straight line. No geometry."), (3.6, "WILLIAM", "Everything is geometry, Jack."), (6.4, "FLAG", "Fifty energy, son. Spend it wisely."),
      (9.6, "WILLIAM", "I will. Porridge for three days."), (12.6, "EMMA", "Or one crown."), (14.4, "WILLIAM", "I am not buying Jack a crown.")], after=a)
# 22. the best thing that ever happened
A = stand({"JackGim": (10.2, 2.7, So, "sit", 0.25), "WilliamGim": (10.8, 2.7, So, "sit", 0.25), "EmmaGim": (11.6, 1.8, W_)})
A["JackGim"].hop(10, 0.15).pose(10.2, "cheer").pose(12, "sit"); A["EmmaGim"].look(14, 24, 0.4)
scene("best_thing", 24, "TOWN", "dusk", A, [(0.8, "JACK", "No homework. No bus. Porridge that glows."), (4.6, "JACK", "Getting stuck here is the best thing that ever happened to me."),
      (9.4, "WILLIAM", "You lost a race to a calculator today."), (12.0, "JACK", "Best day ever. Ask me tomorrow."), (15.6, "EMMA", "Jack. My mom thinks we are at the library."),
      (19.4, "JACK", "We will go home. Just not yet.")], view=-pi / 2 + 0.2, after=lambda: town_base(5.0))
# 23. Emma's quiet
A = stand({"JackGim": (10.2, 2.7, So, "sit", 0.25), "WilliamGim": (10.8, 2.7, So, "sit", 0.25), "EmmaGim": (12.4, 0.9, E)})
A["JackGim"].pose(6, "stand").go(6.5, 9.5, 11.6, 1.2, "walk").face(9.8, E)
scene("emma_quiet", 28, "TOWN", "dusk", A, [(1.0, "EMMA", "You keep saying not yet."), (3.4, "JACK", "Because it is cool here. Admit it."), (6.8, "EMMA", "It is cool. It is also not home."),
      (10.4, "JACK", "Home is a test on Friday and Tyler at my locker."), (14.4, "EMMA", "Home is my mom checking my room when she gets back."),
      (18.4, "EMMA", "If I am not there, she will be scared."), (21.4, "JACK", "Okay. Okay. We find the way home. I promise."), (25.6, "EMMA", "Good.")], view=-pi / 2 - 0.4, after=lambda: town_base(5.0))
# 24. fireworks
A = {}; crowd(A, FOLK[:26], 24, (-6, 6, -4.4, -2.2), face=N, cheer_at=(2, 8, 14, 22))
A.update(trio(-1.2, -1.6, N + 0.2)); A["Dot"] = Act(-2.2, -1.6, N); A["NanaGloop"] = Act(3.4, -3.0, N)
def a():
    town_base(6.0, night=True)
    for t, x, z, c in ((1, -5, 7, (1.0, 0.4, 0.4)), (3, 3, 8, (0.4, 0.9, 1.0)), (5.5, -1, 9, (1.0, 0.85, 0.3)), (8, 6, 7.5, (0.7, 0.5, 1.0)), (11, -6, 8, (0.4, 1.0, 0.5)),
                       (14, 0, 10, (1.0, 0.6, 0.2)), (17, 4, 8, (1.0, 0.4, 0.8)), (20, -3, 9, (0.4, 0.9, 1.0)), (24, 1, 11, (1.0, 0.9, 0.5)), (26, -5, 8, (1.0, 0.5, 0.4))):
        burst(t, x, 6, z, c, 12)
scene("fireworks", 30, "TOWN", "night", A, [(3.0, "DOT", "Ooooh."), (6.4, "WILLIAM", "Pretty. And inefficient."), (9.6, "EMMA", "Shh. Just watch them."),
      (16.0, "JACK", "Emma. Thanks for keeping us honest."), (19.6, "EMMA", "Somebody has to."), (23.6, "DOT", "The big one! The big one!")],
      keys=cut([(0, (0, -9, 1.0), (0, 4, 6.0), 24), (12, (0.6, -9.2, 1.0), (0, 4, 6.5), 24), None, (12.03, (-0.4, -3.6, 0.8), (-0.6, -1.6, 0.6), 40), (21, (-0.2, -3.8, 0.8), (-0.6, -1.6, 0.6), 40),
                None, (21.03, (0, -9, 1.0), (0, 4, 7.0), 24), (30, (0, -9.4, 1.1), (0, 4, 8.0), 24)]), after=a)
# 25. Nana gathers them at the fountain (hand-off 3->4)
A = stand({"NanaGloop": (3.4, -3.0, N), "JackGim": (-0.6, -2.2, N), "WilliamGim": (0.6, -2.2, N), "EmmaGim": (-1.6, -2.4, N), "Dot": (-2.4, -2.0, N)})
A["NanaGloop"].go(2, 6, 0, -2.0, "walk").face(6.2, So)
A["JackGim"].go(8, 11, 0, -3.6, "walk").face(11.2, N); A["WilliamGim"].go(8.4, 11.4, 1.2, -3.4, "walk").face(11.6, N)
A["EmmaGim"].go(8.2, 11.2, -1.2, -3.4, "walk").face(11.4, N); A["Dot"].go(9, 12, 2.0, -3.0, "walk").face(12.2, N * 0.9)
def a(): town_base(6.0, night=True)
scene("gather", 26, "TOWN", "night", A, [(1.0, "NANA", "Children. Come and sit by the fountain."), (6.6, "NANA", "You have seen our happy day. Now you should hear how this place began."),
      (12.6, "DOT", "The old story! Nana never tells the old story!"), (16.4, "NANA", "Because it is not a happy one, little Dot."), (20.6, "JACK", "We are listening.")],
      keys=cut([(0, (6, -8, 2.0), (1.5, -2.5, 0.6), 30), (12, (5, -7, 1.6), (0.5, -2.6, 0.6), 34), None, (12.03, (2.5, -5.2, 0.8), (0, -2.0, 0.5), 45), (26, (2.5, -5.2, 0.8), (0, -2.0, 0.5), 45)]), after=a)
