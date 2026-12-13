SET_LIST = [("ARENA", gs.arena, (0, 1000, 0))]
GIMS = [gc.JACK_GIM, gc.WILL_GIM, gc.EMMA_GIM] + gc.NAMED2[:1] + gc.EXTRAS2[:4]
HUMANS = ["Jack", "Emma", "MsOrtiz"]; PETS = ["dagon", "axolotl", "finx"]; BOSSES = ["SlimeKing", "Golem"]
# ==== SHOTS
AR = SETS["ARENA"][1]
A = trio(0, -0.5, N); A["Finx"] = Act(-1.8, -0.3, N, "sit"); A["Dagon"] = Act(0.5, 0.6, N, "fly", z=0.6); A["Axolotl"] = Act(1.8, -0.3, N).go(2, 6, 3.5, 1.5, "walk")
A["SlimeKing"] = Act(-4, 3, So).go(1, 5, -3, 1, "walk").hop(6, 0.8, 0.7).pose(8, "cheer"); A["Golem"] = Act(4.5, 3.2, So * 0.8 + W_ * 0.2, "stand").pose(5, "cheer")
A["Glitch"] = Act(3, -2, W_); A["Jack"] = Act(-3, -2.5, E).go(1, 7, 0, -2.5, "walk"); A["Emma"] = Act(-3.5, -1.6, E, "wave"); A["MsOrtiz"] = Act(5, -1.5, W_, "point"); crowd(A, ["Towngim1", "Towngim2", "Towngim3", "Towngim4"], 3, (-4, -2, -3, -1.5), face=E, cheer_at=(4,))
shot("test_a", 12, "ARENA", cut([(0, (0, -7, 2.2), (0, 1, 1.0), 28), (12, (1, -6.5, 2.0), (0, 1, 1.0), 28)]), A, "game", [(1, "JACK", "Testing the new runner."), (4, "SLIME", "I am the king of this bridge.")])
shot("test_b", 528, "ARENA", [(0, (0, -7, 2.2), (0, 1, 1.0), 28), (528, (0, -7, 2.2), (0, 1, 1.0), 28)], trio(0, -0.5, N), "game")
