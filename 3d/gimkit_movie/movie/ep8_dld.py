"""Episode 8 only: summit 1 of Don't Look Down ("Emberwall Ascent", medieval), staged side-on like the real mode.
The real Don't Look Down is a 2D side-on platformer climb; energy pays for moves and jumps; a jump, then a second
jump in mid-air, is a double jump; there is an on-screen height meter. This set replaces the invented "Lava Climb".
The ember pit under the climb is the Virus's addition (the film's invention, not a real feature).

Layout (set-local): the play plane is y = 0; x runs left to right along the climb, z is height.
The castle wall stands behind at y = 3.2; the camera works from -y looking +y (side-on), so there is no axis jump.
PF: platform top centres (x, z). PF[6] is the slip ledge, PF[9] the summit landing."""
import bpy, math, random
from gk_cast import prim, mat
from gk_sets import root, noise_mat, glow, text, area, point, box

PF = [(0.0, 0.0), (2.3, 0.8), (4.5, 1.7), (6.8, 2.5), (9.0, 3.4), (11.2, 4.3), (13.6, 5.4), (15.8, 6.3), (18.0, 7.2), (20.8, 8.2)]
WALL_Y = 3.2; PIT_Z = -2.6


def emberwall(O):
    R = root("DLD", O); H = dict(lights=[], pit=None, platforms=[], embers=[], fog=[], meter=None)
    rng = random.Random(81)
    stone = noise_mat((0.42, 0.38, 0.36), (0.3, 0.27, 0.27), 3.0, 0.92, 0.35)
    stone_dk = noise_mat((0.26, 0.23, 0.24), (0.18, 0.16, 0.18), 4.0, 0.95, 0.3)
    wood = noise_mat((0.45, 0.28, 0.15), (0.34, 0.2, 0.1), 7.0, 0.85, 0.2)
    iron = mat((0.12, 0.12, 0.13), 0.55)
    # back wall in courses of blocks (staggered so the mortar lines read), with dark arrow slits and warm windows
    for row in range(19):
        z0 = -3.0 + row * 0.9; off = 0.6 if row % 2 else 0.0; x = -14.0 + off
        while x < 42:
            w = rng.uniform(1.0, 1.6); sh = rng.uniform(-0.04, 0.04)
            box(R, (x + 0.03, WALL_Y + sh, z0 + 0.03), (x + w - 0.03, WALL_Y + 1.0, z0 + 0.87), stone if rng.random() > 0.25 else stone_dk, 0.04)
            x += w
    for k, (x, z) in enumerate(((1.5, 3.5), (8.0, 6.5), (14.5, 2.2), (19.5, 11.0), (-3.5, 7.5), (25.0, 5.5))):
        box(R, (x - 0.3, WALL_Y - 0.06, z), (x + 0.3, WALL_Y + 0.02, z + 1.3), glow((1.0, 0.55, 0.2), 1.2 if k % 2 else 0.6), 0.02)
        prim("cyl", (0.3, 0.3, 0.05), (x, WALL_Y - 0.05, z + 1.3), stone_dk, R, rot=(math.pi / 2, 0, 0), segs=16)
    # crenellated top of the wall, far above
    for k in range(28): box(R, (-14 + k * 1.9, WALL_Y - 0.2, 14.1), (-7 + k * 1.9, WALL_Y + 1.0, 15.0), stone, 0.04)
    # banners between the windows (cloth sways in the shots)
    for x, z, col in ((5.0, 9.0, (0.6, 0.08, 0.1)), (12.0, 11.0, (0.12, 0.2, 0.55)), (22.5, 13.0, (0.6, 0.08, 0.1)), (-1.5, 10.5, (0.12, 0.2, 0.55))):
        prim("cube", (0.5, 0.02, 1.4), (x, WALL_Y - 0.08, z - 1.4), mat(col, 0.9), R)
        prim("cube", (0.15, 0.025, 0.15), (x, WALL_Y - 0.11, z - 1.6), mat((0.95, 0.75, 0.25), 0.4), R, rot=(0, math.pi / 4, 0))
        prim("cyl", (0.03, 0.03, 0.6), (x, WALL_Y - 0.1, z), iron, R, rot=(0, math.pi / 2, 0))
    # platforms: stone slab, plank top, iron brackets into the wall (they do not float), the last one is the summit landing
    for i, (x, z) in enumerate(PF):
        w = 1.35 if i < 9 else 2.6
        box(R, (x - w / 2, -0.7, z - 0.32), (x + w / 2, 0.7, z - 0.1), stone, 0.05)
        for j in range(int(w / 0.34)):
            px = x - w / 2 + 0.17 + j * 0.34
            box(R, (px - 0.16, -0.72, z - 0.1), (px + 0.15, 0.72, z - 0.0), wood, 0.015)
        prim("cube", (0.07, (WALL_Y - 0.7) / 2 + 0.05, 0.07), (x, 0.7 + (WALL_Y - 0.7) / 2, z - 0.24), iron, R)
        prim("cube", (0.05, 0.05, 0.6), (x, WALL_Y - 0.1, z - 0.8), iron, R, rot=(0.6, 0, 0))
        H["platforms"].append((x, z))
        if i in (1, 4, 7, 9):                                   # torches on the wall above every few ledges (practicals)
            tx = x + (0.5 if i < 9 else -0.9); tz = z + 1.6
            prim("cyl", (0.05, 0.05, 0.28), (tx, WALL_Y - 0.25, tz), wood, R, rot=(0.35, 0, 0))
            fl = prim("sphere", (0.09, 0.09, 0.15), (tx, WALL_Y - 0.36, tz + 0.32), glow((1.0, 0.6, 0.15), 12), R, segs=10)
            H["lights"].append(point(R, (tx, WALL_Y - 0.7, tz + 0.4), 55, (1.0, 0.55, 0.2), 0.12))
    # summit landing: crenels and a checkpoint arch, so the top reads as an arrival
    x9, z9 = PF[9]
    for sx in (-1.15, 1.15): box(R, (x9 + sx - 0.13, 0.5, z9), (x9 + sx + 0.13, 0.76, z9 + 2.2), stone, 0.03)   # checkpoint arch, behind the player
    box(R, (x9 - 1.35, 0.48, z9 + 2.2), (x9 + 1.35, 0.78, z9 + 2.48), stone, 0.03)
    H["gate"] = prim("cube", (1.0, 0.02, 0.05), (x9, 0.62, z9 + 2.08), glow((0.4, 1.0, 0.6), 0.2), R)
    text("SUMMIT 1", (x9, 0.46, z9 + 2.34), 0.16, R, glow((1.0, 0.85, 0.5), 2.0))
    # hanging chains on the frame edges (foreground layer)
    for x, y in ((-2.6, -3.2), (7.8, -2.8), (24.0, -3.4)):
        for k in range(14): prim("torus", (0.09, 0.09, 0.09), (x, y, 12.0 - k * 0.17), iron, R, rot=(0, (k % 2) * math.pi / 2, 0), minor=0.25, segs=5)
    # the ember pit (the Virus's addition): a glowing floor far below, with a few dark rocks crossing it
    H["pit"] = box(R, (-40, -40, PIT_Z - 0.2), (60, 8, PIT_Z), mat((0.9, 0.26, 0.05), 0.6, emit=1.3), 0)
    for k in range(14):
        x = rng.uniform(-8, 28); y = rng.uniform(-4, 2.5); s = rng.uniform(0.4, 1.2)
        prim("sphere", (s, s, s * 0.4), (x, y, PIT_Z + 0.05), stone_dk, R, segs=7)
    H["lights"].append(point(R, (9, -1.0, PIT_Z + 1.2), 2600, (1.0, 0.4, 0.1), 3.0))       # warm under-light from the pit
    H["lights"].append(area(R, (2, -9, 14), 10, 650, (0.85, 0.85, 1.0), rot=(math.radians(55), 0, math.radians(-15))))  # soft key, cool, high front-left
    for x, z in PF:                                                                                                        # a cool rim light behind every ledge, raking forward over the player
        H["lights"].append(area(R, (x, 1.7, z + 2.0), 2.2, 900, (0.6, 0.75, 1.0), rot=(math.radians(-50), 0, 0)))
    H["lights"].append(point(R, (PF[8][0] + 0.3, -0.9, PF[8][1] + 1.1), 60, (1.0, 0.7, 0.4), 0.2))                         # a warm pool on the ledge where Dagon rests
    H["lights"].append(point(R, (PF[9][0] - 1.6, -1.0, PF[9][1] - 1.1), 140, (1.0, 0.45, 0.15), 0.3))                     # warm lava bounce up onto the summit edge
    # ember sparks (positions animated per shot) and purple fog voxels rising from the pit
    for k in range(18): H["embers"].append(prim("sphere", (0.035,) * 3, (rng.uniform(-3, 24), rng.uniform(-1.5, 1.5), PIT_Z), glow((1.0, 0.55, 0.15), 14), R, segs=6))
    for k in range(26): H["fog"].append(prim("cube", (0.09,) * 3, (rng.uniform(-6, 26), rng.uniform(0.9, 2.8), PIT_Z + rng.uniform(0.2, 1.6)), glow((0.55, 0.15, 0.9), 5), R))
    # in-world height meter on the left: a rail with a marker that rides up with the climber (the real mode shows a height meter)
    box(R, (-4.6, -0.2, 0.0), (-4.45, -0.05, 9.0), mat((0.15, 0.13, 0.2), 0.4), 0.01)
    for k in range(10): box(R, (-4.75, -0.22, k), (-4.45, -0.2, k + 0.04), glow((0.9, 0.85, 1.0), 1.0), 0)
    H["meter"] = prim("cube", (0.22, 0.05, 0.08), (-4.52, -0.25, 0.0), glow((0.3, 1.0, 0.6), 4), R)
    return R, H
