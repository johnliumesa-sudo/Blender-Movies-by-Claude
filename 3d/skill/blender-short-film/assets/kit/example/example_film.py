"""A 24-second example film: two kids, a park, a kite stuck in a tree. Copy this file to start a new film.
    python film.py example/example_film.py out/example.blend"""
import sets as gs
def park(origin):
    R = gs.root("Park", origin); grass = gs.mat((0.38, 0.68, 0.3), 0.95); path = gs.mat((0.78, 0.72, 0.6), 0.9); wood = gs.mat((0.55, 0.38, 0.22), 0.8)
    gs.box(R, (-30, -30, -0.2), (30, 30, 0.0), grass, 0, "Ground"); gs.box(R, (-30, -1.2, 0.0), (30, 1.2, 0.02), path, 0, "Path")
    gs.box(R, (1.6, -0.3, 0.0), (3.2, 0.3, 0.45), wood, 0.03, "Bench"); gs.box(R, (1.6, 0.2, 0.45), (3.2, 0.3, 0.9), wood, 0.03, "BenchBack")
    gs.cyl(R, (6.5, 2.6, 0), 0.28, 2.6, wood, name="Trunk"); gs.ball(R, (6.5, 2.6, 3.6), 1.9, gs.mat((0.25, 0.55, 0.25), 0.9), (1, 1, 0.8), "Leaves")
    kite = gs.box(R, (6.0, 2.0, 3.3), (6.5, 2.05, 3.9), gs.mat((0.95, 0.3, 0.25), 0.6), 0, "Kite")
    for x in (-6, 10): gs.cyl(R, (x, 1.8, 0), 0.06, 3.0, gs.mat((0.3, 0.3, 0.33), 0.5), name="LampPost"); gs.ball(R, (x, 1.8, 3.1), 0.2, gs.glow((1.0, 0.95, 0.8), 2.0), name="Lamp")
    return R, dict(kite=kite)
SET_LIST = [("PARK", park, (0, 0, 0))]
import model as HM
HUMANS = {"Ana": dict(HM.JACK), "Ben": dict(HM.WILLIAM)}
VOICES = {"ANA": "Ana", "BEN": "Ben"}
TOTAL = 24
RENDER = dict(samples=32)
# ==== SHOTS
# 1. hand-keyed camera: Ana runs in along the path; the bench is in her way, so the collision pass bends her route round it.
A = {"Ana": Act(-8, 0, E).go(0.5, 5.5, 5.0, 0.0, "run").face(6.0, N).pose(6.2, "point"), "Ben": Act(5.2, 1.4, N, "think")}
shot("arrive", 8, "PARK", [(0, (-2, -9, 2.2), (-3, 0, 1.0), 30), (8, (3, -8, 2.0), (4.5, 0.8, 1.1), 35)], A, "day",
     lines=[(6.2, "ANA", "Ben! Is that my kite up there?")])
# 2. automatic coverage: a wide on the pair, then a cut to each speaker when their line really starts.
A = stand({"Ana": (5.0, 0.0, N), "Ben": (5.2, 1.4, So, "shrug")})
A["Ben"].pose(4.0, "point").pose(7.0, "stand"); A["Ana"].pose(9.5, "cheer").hop(9.6, 0.2).go(11, 14, 6.0, 1.6, "walk")
scene("plan", 16, "PARK", "day", A, lines=[(0.6, "BEN", "It flew straight into the tree."), (4.0, "BEN", "I could lift you. You grab it."), (8.0, "ANA", "Deal. On three!")])
