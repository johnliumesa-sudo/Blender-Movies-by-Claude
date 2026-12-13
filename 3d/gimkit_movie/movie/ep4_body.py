# Episode 4 "The Old Story": ch.7 Legends, ch.8 First Fog. Starts on hand-off 3->4, ends on 4->5.
import gk_sets3 as g3
SET_LIST = [("TOWN", g2.town, (0, 0, 0)), ("LEGEND", g3.legend, (300, 0, 0)), ("HOME", g2.home, (600, 0, 0))]
EXN = [e[0] for e in gc.EXTRAS]
GIMS = [gc.JACK_GIM, gc.WILL_GIM, gc.EMMA_GIM] + gc.NAMED + [g for g in gc.NAMED2 if g[0] in ("Glitch", "Fogged1", "Fogged2", "OfficerPing", "DocPatch", "PostgimZip")] + gc.EXTRAS[:24] + gc.EXTRAS2[:4]
# ==== SHOTS
import gk_fx as fx
TW = SETS["TOWN"][1]; LG = SETS["LEGEND"][1]; HM = SETS["HOME"][1]; TR = SETS["TOWN"][0]
KG = ["JackGim", "WilliamGim", "EmmaGim"]; FOLK = EXN[:24]
def town_base(lamp_e=6.0, night=False):
    for g in TW["lamps"]: glowk(g, 0, lamp_e); ekey(own(g), ST.f1, lamp_e)
    lights(TW["lights"], 220 if night else 70)
    for f in range(ST.f0, ST.f1 + 1, 12): keyv(TW["bolt"], "rotation_euler", f, (0, 0, f * 0.03)); keyv(TW["bolt"], "location", f, (0, 0, 1.75 + 0.08 * math.sin(f * 0.05)))
def drain2(name, t, grey=(0.45, 0.45, 0.5)):
    """A gim touched by the fog loses its colour from shot time t on (stays grey for the rest of the film)."""
    g = GIM[name]["g"]
    for o in [g.body_obj] + list(g.feet):
        if not o.get("own"):
            m = o.material_slots[0].material.copy(); o.material_slots[0].link = "OBJECT"; o.material_slots[0].material = m; o["own"] = 1
        m = o.material_slots[0].material; b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); c0 = tuple(b.inputs["Base Color"].default_value)
        f = ST.fr(t); b.inputs["Base Color"].default_value = c0; b.inputs["Base Color"].keyframe_insert("default_value", frame=max(1, f - 1))
        b.inputs["Base Color"].default_value = (*[x ** 2.2 for x in grey], 1); b.inputs["Base Color"].keyframe_insert("default_value", frame=f + 30)
FOG = fx.fog_bank(TR, (30, 40, -8, 8, 0, 4), 160, seed=4)
def fog_show(t0=0.0, flick=True):
    for o in FOG[0] + FOG[1]: appear(o, t0, 999)
    if flick: fx.flicker(FOG[1], ST.fr(t0), ST.f1, seed=ST.f0)
def storm(t0, t1=999):
    for i, o in enumerate(LG["storm"]): appear(o, t0 + 0.08 * i, t1)
    for o in LG["storm_eyes"]: appear(o, t0 + 2.0, t1)

# =================================================================== CHAPTER 7: LEGENDS
# 1. at the fountain (hand-off 3->4 held, then Nana begins)
A = stand({"NanaGloop": (0, -2.0, So), "JackGim": (0, -3.6, N), "WilliamGim": (1.2, -3.4, N), "EmmaGim": (-1.2, -3.4, N), "Dot": (2.0, -3.0, N * 0.9)})
A["Dot"].hop(9.6, 0.2); A["NanaGloop"].look(14, 20, 0.0, 0.4)
scene("fountain", 22, "TOWN", "night", A, [(1.2, "NANA", "Before the town, before the games, there was one island."), (6.0, "NANA", "One small light, floating in the dark."),
      (9.8, "DOT", "The first server!"), (11.6, "NANA", "Hush, Dot. Who is telling this?"), (14.2, "DOT", "You are, Nana."), (16.4, "NANA", "Good. Then listen.")],
      keys=cut([(0, (2.5, -5.2, 0.8), (0, -2.0, 0.5), 45), (5, (2.5, -5.2, 0.8), (0, -2.0, 0.5), 45), None, (5.03, (-1.2, -0.2, 0.9), (0, -3.4, 0.5), 32), (12, (-1.4, -0.1, 1.0), (0, -3.4, 0.5), 32),
                None, (12.03, (1.8, -4.6, 0.7), (0, -2.0, 0.55), 40), (22, (1.6, -4.4, 0.7), (0, -2.0, 0.55), 40)]), after=lambda: town_base(6.0, night=True))
# 2. the legend diorama: the first island
def a():
    lights(LG["lights"], 900); glowk(LG["core"], 0, 1.0); glowk(LG["core"], 6, 5.0)
    for o in LG["storm"] + LG["storm_eyes"] + [LG["lock"]]: appear(o, 999, 1000)
    for i, f_ in enumerate(LG["founders"]):
        keyv(f_, "location", ST.fr(8 + i * 0.6), (f_.location.x, 4.0, 0.4)); keyv(f_, "location", ST.fr(9 + i * 0.6), (f_.location.x, 4.0, 1.05))
shot("legend_island", 20, "LEGEND", [(0, (0, -3, 2.6), (0, 5, 1.0), 35), (20, (1.2, -1.4, 2.0), (0, 5, 1.1), 35)], {}, "void",
     [(1.0, "NANA", "The founders woke on that island. Five of them."), (6.0, "NANA", "They had no names. No faces. Just a little energy each."),
      (11.4, "NANA", "So they built. Houses, then roads, then games."), (16.0, "NANA", "And the players came, and the island grew.")], after=a)
# 2b. the players come and the island grows
def a():
    lights(LG["lights"], 700); glowk(LG["core"], 0, 2.0); glowk(LG["core"], 20, 6.0)
    for o in LG["storm"] + LG["storm_eyes"] + [LG["lock"]]: appear(o, 999, 1000)
    for i, f_ in enumerate(LG["founders"]):
        for k in range(4): keyv(f_, "location", ST.fr(2 + k * 5 + i * 0.4), (f_.location.x, 4.0, 1.05 + (0.25 if k % 2 == 0 else 0)))
    at(LG["island"], "scale", 0, (0.8, 0.8, 0.8)); at(LG["island"], "scale", 20, (1.15, 1.15, 1.0))
shot("legend_players", 22, "LEGEND", [(0, (-2.6, -0.6, 2.8), (0, 5, 1.0), 32), (22, (2.6, -0.2, 2.6), (0, 5, 1.1), 32)], {}, "void",
     [(1.0, "NANA", "Players came from everywhere. Every answer they gave made a little energy."), (7.4, "NANA", "And energy made streets, and streets made a town."),
      (12.6, "NANA", "The founders worked the games by day, and by night they had the island to themselves."), (18.6, "NANA", "That is where days off come from.")], after=a)
# 3. the storm arrives
def a():
    lights(LG["lights"], 600); glowk(LG["core"], 0, 5.0); glowk(LG["core"], 10, 1.2); storm(3.0); appear(LG["lock"], 999, 1000)
    for i, o in enumerate(LG["storm"]):
        p0 = o.location.copy(); keyv(o, "location", ST.fr(3), p0); keyv(o, "location", ST.fr(20), (p0.x * 0.5, p0.y - 2.0, p0.z - 0.8))
        keyv(o, "rotation_euler", ST.fr(3), tuple(o.rotation_euler)); keyv(o, "rotation_euler", ST.fr(20), (o.rotation_euler.x + 2.0, o.rotation_euler.y + 1.0, o.rotation_euler.z))
shot("legend_storm", 22, "LEGEND", cut([(0, (0, -1.5, 1.6), (0, 6, 2.2), 30), (10, (-0.8, -1.0, 1.4), (0, 7, 2.6), 30), None, (10.03, (0.4, 3.0, 1.2), (0, 8, 3.2), 28), (22, (0.2, 2.6, 1.1), (0, 8, 3.4), 28)]), {}, "void",
     [(1.4, "NANA", "Then one night, someone opened a door to the outside."), (6.8, "NANA", "And something came through it. A storm of static."),
      (12.0, "NANA", "It wanted the island quiet. No players. No noise. Nothing."), (17.2, "VIRUS", "Only quiet.")], after=a)
# 4. the founders lock it in the core
def a():
    lights(LG["lights"], 800); storm(0, 12); appear(LG["lock"], 9.0, 999); glowk(LG["core"], 0, 1.2); glowk(LG["core"], 9, 6.0)
    for i, o in enumerate(LG["storm"]):
        p0 = o.location.copy(); keyv(o, "location", ST.fr(1), p0); keyv(o, "location", ST.fr(9), (0, 5, 1.3)); keyv(o, "scale", ST.fr(9), (1, 1, 1)); keyv(o, "scale", ST.fr(10), (0.05, 0.05, 0.05))
    for i, f_ in enumerate(LG["founders"]):
        keyv(f_, "location", ST.fr(2), tuple(f_.location)); keyv(f_, "location", ST.fr(7), (1.3 * math.cos(i * 1.256), 5 + 1.3 * math.sin(i * 1.256), 1.05))
shot("legend_lock", 22, "LEGEND", [(0, (2.4, 0.4, 2.4), (0, 5, 1.2), 35), (22, (-2.2, 0.8, 2.2), (0, 5, 1.2), 35)], {}, "void",
     [(1.0, "NANA", "The founders gave every bit of energy they had."), (5.6, "NANA", "They pulled the storm into the core and locked it there."),
      (10.4, "NANA", "And they faded. Grey. Quiet. All five."), (15.0, "NANA", "Their last words were a warning.")], after=a)
# 4b. what is left: the founders, grey
def a():
    lights(LG["lights"], 500); appear(LG["lock"], 0, 999); glowk(LG["core"], 0, 6.0); glowk(LG["core"], 20, 3.0)
    for o in LG["storm"] + LG["storm_eyes"]: appear(o, 999, 1000)
    for i, f_ in enumerate(LG["founders"]): keyv(f_, "location", ST.fr(0), (1.3 * math.cos(i * 1.256), 5 + 1.3 * math.sin(i * 1.256), 1.05))
shot("legend_after", 20, "LEGEND", [(0, (0, 2.2, 1.4), (0, 5, 1.2), 40), (20, (0.6, 2.8, 1.3), (0, 5, 1.2), 45)], {}, "void",
     [(1.0, "NANA", "Five grey stones still stand around the core."), (5.6, "NANA", "Nobody has seen them since. Nobody has needed to."), (11.0, "NANA", "The lock has held for a very long time."),
      (16.0, "VIRUS", "A very long time.")], after=a)
# 5. the warning
A = stand({"NanaGloop": (0, -2.0, So), "JackGim": (0, -3.6, N), "WilliamGim": (1.2, -3.4, N), "EmmaGim": (-1.2, -3.4, N), "Dot": (2.0, -3.0, N * 0.9)})
A["JackGim"].look(9, 16, 0.6, -0.3); A["EmmaGim"].look(11, 18, -0.6)
scene("warning", 24, "TOWN", "night", A, [(0.6, "NANA", "Never open a door to the outside. The storm is listening."), (5.8, "WILLIAM", "A door to the outside. Like a portal?"),
      (9.0, "NANA", "Like a portal."), (10.6, "EMMA", "Jack. The machine in the lab."), (13.0, "JACK", "That is a story. It is just a story."),
      (16.0, "NANA", "Stories are how we remember the true things."), (20.4, "DOT", "That was scary. Can we have cocoa?")], view=-pi / 2 + 0.4, after=lambda: town_base(6.0, night=True))
# 6. walking home
A = {}; A.update({"JackGim": Act(1, -0.8, E).go(0, 20, 16, -0.8, "walk"), "EmmaGim": Act(0, -1.5, E).go(0.3, 20, 15, -1.5, "walk"), "WilliamGim": Act(-0.8, -0.6, E).go(0.6, 20, 14.2, -0.6, "walk"),
          "Dot": Act(1.8, -1.8, E).go(0, 20, 17, -1.8, "walk").hop(5, 0.25)})
scene("walk_home", 20, "TOWN", "night", A, [(1.0, "EMMA", "You touched it first. The button."), (3.6, "JACK", "Everybody touched it. Tyler dared us."),
      (6.6, "WILLIAM", "Technically I only touched the door frame."), (9.4, "JACK", "Nobody opened a storm. We fell into a game."), (13.0, "EMMA", "Then why do you keep looking east?"),
      (16.6, "JACK", "I am not. I am looking at... a tree.")], view=-pi / 2 - 0.3, after=lambda: town_base(6.0, night=True))
# 6b. cocoa at the Dottersons'
A = {"Mama": Act(1.4, 3.4, E, "sit"), "Pops": Act(3.4, 3.4, W_, "sit"), "Dot": Act(2.4, 4.3, So, "sit"), "JackGim": Act(2.0, 2.5, N, "sit"), "WilliamGim": Act(2.8, 2.5, N, "sit"), "EmmaGim": Act(1.4, 2.6, E + 0.3, "sit")}
A["Dot"].hop(3.0, 0.15); A["JackGim"].look(12, 24, -0.4, -0.3)
scene("cocoa", 24, "HOME", "night", A, [(1.0, "DOT", "Cocoa! Nana's story was the scary one."), (4.6, "POPS", "Nana tells it every Bolt Day. Every year a bit scarier."),
      (9.2, "MAMA", "It is a story about being careful. That is all."), (13.4, "WILLIAM", "Has anybody ever opened a door to the outside?"), (17.4, "POPS", "Not in my lifetime."),
      (20.6, "MAMA", "Bed. All of you.")], view=pi / 2 + 0.6, after=lambda: lights(HM["lights"], 60) if "lights" in HM else None)
# 6c. bunks
A = {"WilliamGim": Act(5.1, 4.9, So, "sit", 0.45), "JackGim": Act(6.2, 4.9, So, "sit", 0.45), "EmmaGim": Act(7.3, 4.9, So, "sit", 0.45)}
A["JackGim"].face(9, W_ + 0.4).face(14, So)
scene("bunks", 20, "HOME", "night", A, [(1.0, "WILLIAM", "If the story is true, the lock is in the core."), (5.4, "EMMA", "And the core is where the exit is, Sprocket said."),
      (9.6, "WILLIAM", "So the exit and the storm are in the same place. Great design."), (14.4, "EMMA", "Jack? You are quiet."), (17.0, "JACK", "Just tired. Night.")],
      view=-pi / 2, dist=5, after=lambda: lights(HM["lights"], 40) if "lights" in HM else None)
# 6d. Jack slips out
A = {"JackGim": Act(6.2, 4.9, So, "sit", 0.45).pose(2, "stand").go(2.5, 9, 0.8, 1.2, "sneak").face(9.4, W_), "WilliamGim": Act(5.1, 4.9, So, "sit", 0.45), "EmmaGim": Act(7.3, 4.9, So, "sit", 0.45)}
scene("slip_out", 14, "HOME", "night", A, [(10.4, "JACK", "Just a look. Just one look.")], view=-pi / 2 - 0.4, dist=6, after=lambda: lights(HM["lights"], 40) if "lights" in HM else None)
# 7. Jack can't sleep: looking out at the east edge
A = stand({"JackGim": (16, 1.0, E), "Dot": (17.4, -0.2, N)})
A["JackGim"].go(2, 7, 22, 1.0, "walk"); A["Dot"].go(9, 12, 21, 0.2, "walk").face(12.2, E + 0.5)
def a():
    town_base(5.0, night=True)
    for t, e in ((0, 6), (12, 6), (12.2, 0.6), (12.6, 6), (16, 6), (16.2, 0.2), (17, 5.5), (25, 5.5)): glowk(TW["edge_lamp"], t, e)
scene("cant_sleep", 26, "TOWN", "night", A, [(3.0, "JACK", "It is just a story."), (9.6, "DOT", "Jack? You are supposed to be asleep."), (12.6, "JACK", "Did that lamp just blink?"),
      (15.4, "DOT", "Lamps do not blink. Lamps are lamps."), (19.0, "JACK", "Yeah. Go back to bed, Dot. I am coming.")], view=-pi / 2 + 0.7, after=a)
# 8. title-less chapter turn: the moon and the dark edge
def a(): town_base(4.0, night=True); glowk(TW["edge_lamp"], 0, 0.0); fog_show(4.0)
shot("edge_night", 14, "TOWN", [(0, (24, -4, 1.4), (38, 0, 1.6), 28), (14, (26, -3.5, 1.3), (38, 0, 1.6), 30)], {}, "night", [(6.0, "VIRUS", "Someone opened the door."), (10.0, "VIRUS", "Thank you.")], after=a)

# =================================================================== CHAPTER 8: FIRST FOG
# 8b. Officer Ping's night patrol
A = {"OfficerPing": Act(14, 2.2, E).go(1, 14, 28, 2.2, "walk").face(14.3, E).look(14.5, 20, 0, 0.2)}
def a():
    town_base(5.0, night=True)
    for t, e in ((0, 6), (14, 6), (14.2, 0.4), (14.5, 6), (16.4, 0.1), (17, 4)): glowk(TW["edge_lamp"], t, e)
scene("patrol", 20, "TOWN", "night", A, [(3.0, "PING", "Lamp nine, fine. Lamp ten, fine."), (8.6, "PING", "Quietest night of the year. Love it."), (15.0, "PING", "Lamp eleven, you are blinking at me.")],
      view=-pi / 2 + 0.3, after=a)
# 9. the fog creeps in along main street
def a():
    town_base(5.0, night=True); fog_show(0.0)
    for i, o in enumerate(FOG[0]):
        p0 = o.location.copy(); keyv(o, "location", ST.fr(0), p0); keyv(o, "location", ST.fr(20), (p0.x - 6, p0.y, p0.z))
    for k, sg in enumerate(("TOWN HALL", "DOTTERSON'S CORNER SHOP")):
        s_ = TW["shop"][sg].get("sign")
        if s_:
            for t, e in ((0, 3), (6 + k, 3), (6.2 + k, 0), (6.6 + k, 3), (9 + k, 0.2), (9.5 + k, 3), (20, 0.4)): glowk(s_, t, e)
A = {"Towngim1": Act(20, -1.0, E).go(3, 12, 27, -1.0, "walk")} if "Towngim1" in GIM else {}
scene("fog_creeps", 20, "TOWN", "night", A, [(8.0, "VIRUS", "So many little lights."), (13.0, "VIRUS", "So much noise.")],
      keys=cut([(0, (18, -6, 3.0), (30, 0, 1.2), 26), (11, (20, -5.5, 2.6), (28, 0, 1.0), 26), None, (11.03, (24.5, -2.4, 0.7), (28, -1.0, 0.5), 38), (20, (24.8, -2.2, 0.7), (29, -1.0, 0.5), 38)]), after=a)
# 10. Towngim3 walks into it and loses its colour
A = {"Towngim3": Act(22, -1.2, E).go(1, 8, 29.0, -1.2, "walk").pose(8.5, "scared").pose(12, "stand").face(13, W_).go(14, 20, 25, -1.2, "sneak")}
def a(): town_base(5.0, night=True); fog_show(0.0); drain2("Towngim3", 9.0)
scene("grey", 20, "TOWN", "night", A, [], keys=cut([(0, (25, -4.2, 0.8), (26, -1.2, 0.5), 32), (9, (27, -4.0, 0.8), (29, -1.2, 0.5), 34), None, (9.03, (27.6, -2.6, 0.6), (29, -1.2, 0.5), 45), (20, (25.5, -3.2, 0.7), (25.5, -1.2, 0.5), 40)]), after=a)
# 11. Fogged gims lurch out
A = {"Fogged1": Act(34, 0.4, W_, "stand").go(2, 14, 26, 0.4, "sneak"), "Fogged2": Act(35, -1.6, W_, "stand").go(3, 14, 27, -1.6, "sneak"), "Towngim3": Act(25, -1.2, W_, "scared").go(6, 12, 18, -1.6, "run")}
def a(): town_base(5.0, night=True); fog_show(0.0)
scene("lurch", 16, "TOWN", "night", A, [(4.0, "VIRUS", "Go. Make them quiet."), (9.0, "VIRUS", "One light at a time.")], view=pi + 0.5, dist=7, after=a)
# 12. the kids wake to the alarm
A = stand({"JackGim": (18.2, -4.2, N), "WilliamGim": (17.4, -4.6, N), "EmmaGim": (19.0, -4.6, N), "Dot": (18.2, -5.2, N), "Mama": (17.0, -5.4, E), "Pops": (19.6, -5.4, W_)})
A["JackGim"].go(0, 3, 18.2, -2.4, "run").face(3.2, E); A["WilliamGim"].go(0.3, 3.3, 17.4, -2.6, "run").face(3.5, E); A["EmmaGim"].go(0.2, 3.2, 19.0, -2.6, "run").face(3.4, E)
A["Dot"].go(1, 4, 18.2, -3.4, "run").pose(4.2, "scared"); A["Mama"].go(1, 4, 17.0, -3.6, "walk").face(4.2, E); A["Pops"].go(1, 4, 19.6, -3.6, "walk").face(4.2, E)
def a():
    town_base(5.0, night=True); fog_show(0.0)
    for f in range(ST.f0, ST.f1, 12):
        for L in TW["lights"][:6]: L.data.energy = 220 if (f // 12) % 2 else 80; L.data.keyframe_insert("energy", frame=f)
scene("alarm", 22, "TOWN", "night", A, [(0.6, "POPS", "That is the alarm bell. It has not rung in my lifetime."), (5.0, "DOT", "What is that? Over by the edge?"),
      (8.0, "MAMA", "Fog. Grey fog. Children, inside. Now."), (11.0, "JACK", "No. Somebody is in there."), (13.4, "EMMA", "Jack, wait for us!"), (16.0, "WILLIAM", "This is the opposite of inside.")],
      view=-pi / 2 - 0.2, after=a)
# 13. into the street, Officer Ping holds the line
A = {"OfficerPing": Act(24, 0, W_, "point"), "JackGim": Act(18, -0.6, E).go(0, 4, 22.4, -0.6, "run").pose(4.2, "stand"), "WilliamGim": Act(17.4, 0.4, E).go(0.4, 4.4, 21.8, 0.4, "run"),
     "EmmaGim": Act(17.0, -1.4, E).go(0.2, 4.2, 21.6, -1.4, "run"), "Towngim3": Act(26, -1.2, W_, "scared").go(2, 8, 20, -2.2, "run").pose(8.2, "scared"),
     "Fogged1": Act(28, 0.4, W_).go(0, 20, 26.5, 0.4, "sneak"), "Fogged2": Act(29, -1.6, W_).go(0, 20, 27.5, -1.6, "sneak")}
def a(): town_base(5.0, night=True); fog_show(0.0)
scene("the_line", 22, "TOWN", "night", A, [(0.8, "PING", "Stay back! Nobody past the lamp!"), (4.6, "JACK", "That gim. It was blue an hour ago."),
      (7.8, "WILLIAM", "It has lost its colour. And its energy reading."), (11.2, "EMMA", "Are you okay? Can you hear me?"), (14.4, "PING", "They cannot hear you. Not anymore."),
      (18.0, "JACK", "The story. The storm. It is real.")], view=-pi / 2 + 0.2, after=a)
# 13b. Doc Patch checks the grey gim
A = {"DocPatch": Act(18, -2.6, E).go(0, 3, 19.4, -2.2, "run").face(3.2, E), "Towngim3": Act(20, -2.2, W_, "scared"), "EmmaGim": Act(21.6, -1.4, W_), "WilliamGim": Act(21.8, -0.2, W_)}
A["DocPatch"].hop(10, 0.1)
def a(): town_base(5.0, night=True); fog_show(0.0)
scene("doc", 22, "TOWN", "night", A, [(1.0, "DOC", "Let me through. Doctor. Let me through."), (5.6, "DOC", "No fever. No injury. Energy reading..."), (10.4, "DOC", "Nothing. Not low. Nothing."),
      (14.0, "WILLIAM", "Can you fix it?"), (16.4, "DOC", "I fix things that are broken. This is just... quiet.")], view=-pi / 2 - 0.3, after=a)
# 14. Sprocket sees Glitch
A = {"Sprocket": Act(21, 1.6, E).go(0, 3, 24, 1.6, "run").pose(3.2, "stand").pose(9, "scared").go(16, 19, 26.2, 1.4, "walk"), "Glitch": Act(31, 1.0, W_, "stand").face(12, W_ + 0.3).go(18, 21, 34, 1.4, "walk"),
     "JackGim": Act(22.4, -0.6, E).look(10, 21, 0.6)}
def a(): town_base(5.0, night=True); fog_show(0.0)
scene("cog", 22, "TOWN", "night", A, [(1.0, "SPROCKET", "Is everybody okay? I heard the bell!"), (6.0, "SPROCKET", "Wait. Who is that?"), (10.2, "SPROCKET", "Cog?"),
      (12.4, "SPROCKET", "Cog! It is me! It is your brother!"), (16.4, "GLITCH", "No brother. No noise."), (19.0, "SPROCKET", "Cog, come back!")], view=-pi / 2 - 0.5, dist=7, after=a)
# 15. Jack drags Sprocket back
A = {"Sprocket": Act(26.2, 1.4, E, "scared").go(4, 7, 22, 0.6, "run"), "JackGim": Act(22.4, -0.6, E).go(2, 4, 25.6, 1.0, "run").go(4.2, 7.2, 21.4, 0.2, "run").face(7.5, E),
     "EmmaGim": Act(21.6, -1.4, E), "WilliamGim": Act(21.8, 0.4, E), "Fogged1": Act(26.5, 0.4, W_).go(0, 16, 25.4, 0.4, "sneak")}
def a(): town_base(5.0, night=True); fog_show(0.0)
scene("drag_back", 16, "TOWN", "night", A, [(0.6, "JACK", "Sprocket! Get out of there!"), (5.0, "SPROCKET", "That was my brother. That was Cog."), (8.6, "EMMA", "Your brother is in the fog?"),
      (11.2, "SPROCKET", "He went missing a whole season ago. Everybody said he logged out.")], view=-pi / 2 + 0.6, after=a)
# 15b. the town wakes
A = {}; crowd(A, FOLK[:12], 9, (10, 16, -3, 2), face=E)
for n in FOLK[:12]: A[n].pose(1 + (len(n) % 5) * 0.3, "scared")
def a(): town_base(5.0, night=True); fog_show(0.0)
scene("town_wakes", 15, "TOWN", "night", A, [(2.0, "PING", "Everybody stay behind the lamp line!"), (8.0, "ZIP", "What is it? Is it a game? Is it a glitch?")], view=pi + 0.3, dist=9, after=a)
# 16. the Mayor arrives and panics
A = {"MayorPip": Act(12, -0.4, E).go(0, 4, 19.6, -0.4, "run").hop(4.2, 0.3).pose(4.5, "scared").pose(10, "stand").pose(13, "scared"), "OfficerPing": Act(21, 1.4, W_),
     "JackGim": Act(21.4, 0.2, W_), "EmmaGim": Act(21.6, -1.4, W_), "WilliamGim": Act(22.2, -0.4, W_), "Sprocket": Act(22, 1.0, W_ + 0.3)}
def a(): town_base(5.0, night=True); fog_show(0.0)
scene("mayor_panic", 22, "TOWN", "night", A, [(1.0, "MAYOR", "What is happening? Who rang my bell?"), (4.8, "PING", "Fog on the east edge, Mayor. Two gone grey."),
      (8.0, "MAYOR", "Grey? On my street? Before Bolt Day cleanup?"), (11.6, "WILLIAM", "Sir. It is moving about one lamp every hour."), (15.4, "MAYOR", "Then we need a meeting! An emergency meeting!"),
      (19.2, "SPROCKET", "At dawn. Everybody at the fountain.")], view=-pi / 2 - 0.2, after=a)
# 17. Jack alone with the truth
A = stand({"JackGim": (21.4, 0.2, E), "EmmaGim": (20.2, -1.0, E)}); A["EmmaGim"].go(6, 8, 20.8, -0.4, "walk")
A["JackGim"].look(0, 6, 0.0, -0.3)
def a(): town_base(5.0, night=True); fog_show(0.0)
scene("truth", 22, "TOWN", "night", A, [(1.0, "JACK", "A door to the outside. The storm is listening."), (5.4, "EMMA", "You are thinking about the lab."),
      (8.6, "JACK", "I pressed it twice, Emma. The big red one."), (12.0, "EMMA", "We all walked in there. Tyler dared all of us."), (15.6, "JACK", "But I pressed it."),
      (18.4, "EMMA", "Then tomorrow we tell them. Together.")], view=pi - 0.3, after=a)
# 18. dawn: the whole town at the fountain (hand-off 4->5)
A = {}; crowd(A, FOLK[:24], 5, (-6, 6, -7, -4), face=N)
A.update(stand({"MayorPip": (0, -1.05, So, "stand", 0.4), "EmmaGim": (-1.2, -3, N), "JackGim": (0, -3, N), "WilliamGim": (1.2, -3, N), "Towngim3": (3, -1, W_)}))
def a(): town_base(1.5); fog_show(0.0)
scene("dawn_meeting", 31, "TOWN", "dawn", A, [(2.0, "MAYOR", "Citizens. Please. Remain calm. I am remaining calm."), (7.4, "MAYOR", "The fog is three streets away. Maybe two."),
      (11.6, "JACK", "Mister Mayor. We have to tell you something."), (15.4, "MAYOR", "Not now, young gim. The council meets at noon."), (19.6, "EMMA", "It is about where we came from."),
      (23.4, "MAYOR", "Noon! Everybody! Town hall!")],
      keys=cut([(0, (-3.5, -9, 2.0), (0, -2, 0.8), 30), (11, (-3.2, -8.6, 2.0), (0, -2, 0.8), 30), None, (11.03, (1.6, -1.2, 0.8), (0, -3, 0.5), 40), (20, (1.4, -1.0, 0.8), (-0.6, -3, 0.5), 40),
                None, (20.03, (0, -14, 7), (0, 0, 1), 28), (31, (0, -14, 7), (0, 0, 1), 28)]), after=a)
