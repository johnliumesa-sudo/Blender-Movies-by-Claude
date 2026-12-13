"""Sets for episodes 5-9: council chamber, upgrade shop, legend diorama, pet park, swamp, bridge, game-mode maps, server core.
Gim scale (a gim is ~0.9 tall). Each builder takes the world origin O and returns (root, handles)."""
import bpy, math, random
from gk_cast import prim, mat
from gk_sets import root, noise_mat, checker_mat, glow, text, area, point, box, MAT
from gk_sets2 import lamp, house
N = math.pi / 2


def _floor(R, x0, y0, x1, y1, m): return box(R, (x0, y0, -0.1), (x1, y1, 0), m, 0)
def _tree(R, x, y, s=1.0, col=(0.3, 0.7, 0.35), trunk=(0.45, 0.3, 0.2), dead=False, rng=None):
    prim("cyl", (0.12 * s, 0.12 * s, 0.8 * s), (x, y, 0.8 * s), mat(trunk, 0.8), R, segs=7)
    if dead:
        for k in range(3):
            a = k * 2.1 + (rng.uniform(0, 1) if rng else 0)
            prim("cyl", (0.05 * s, 0.05 * s, 0.45 * s), (x + 0.25 * s * math.cos(a), y + 0.25 * s * math.sin(a), 1.6 * s), mat(trunk, 0.8), R, rot=(0.7 * math.sin(a), 0.7 * math.cos(a), 0), segs=6)
        return
    for k, (dz, r) in enumerate(((1.7, 0.75), (2.25, 0.55), (2.7, 0.32))):
        prim("sphere", (r * s, r * s, r * s * 0.85), (x, y, dz * s), noise_mat(col, tuple(c * 0.8 for c in col), 4, 0.8, 0.2), R, segs=12)
def _rock(R, x, y, s, col=(0.55, 0.55, 0.6), rng=None):
    prim("sphere", (s * 1.2, s, s * 0.7), (x, y, s * 0.3), noise_mat(col, tuple(c * 0.8 for c in col), 5, 0.9, 0.3), R, segs=6, rot=(0, 0, rng.uniform(0, 3) if rng else 0))
def _holo(R, loc, w, h, col, label, rot=(N, 0, 0), e=1.6):
    p = prim("cube", (w / 2, 0.02, h / 2), loc, mat(col, 0.3, emit=e), R, rot=rot, bevel=0.02)
    t = text(label, (loc[0], loc[1] - 0.05, loc[2]), min(0.32, h / 4), R, glow((1, 1, 1), 3), rot=rot) if label else None
    return p, t


def council(O):
    """Town-hall chamber (x -7..7, y 0..12): a curved bench for the council at y 9, a round hologram table at the centre."""
    R = root("COUNCIL", O); H = dict(lights=[], seats={})
    _floor(R, -7, 0, 7, 12, checker_mat((0.85, 0.8, 0.7), (0.7, 0.62, 0.5), 1.2, 0.4))
    wm = noise_mat((0.55, 0.45, 0.65), (0.5, 0.4, 0.6), 4, 0.8, 0.05)
    box(R, (-7.1, 0, 0), (-7, 12, 4.5), wm, 0); box(R, (7, 0, 0), (7.1, 12, 4.5), wm, 0); box(R, (-7, 12, 0), (7, 12.1, 4.5), wm, 0)
    for x in (-5.5, -2.8, 2.8, 5.5):
        prim("cyl", (0.28, 0.28, 2.2), (x, 11.4, 2.2), MAT["white"], R, segs=16); prim("cube", (0.4, 0.4, 0.1), (x, 11.4, 4.4), MAT["white"], R, bevel=0.03)
    for i in range(5):                                                  # the curved bench
        a = math.radians(-50 + i * 25); x = 4.6 * math.sin(a); y = 4.8 + 4.6 * math.cos(a)
        prim("cube", (0.6, 0.35, 0.45), (x, y, 0.45), mat((0.45, 0.28, 0.18), 0.5), R, rot=(0, 0, -a), bevel=0.06)
        prim("cube", (0.62, 0.08, 0.3), (x + 0.4 * math.sin(a), y + 0.4 * math.cos(a), 1.15), mat((0.6, 0.2, 0.25), 0.6), R, rot=(0, 0, -a), bevel=0.04)
        H["seats"][i] = (x, y - 0.05, 0.9)
    prim("cyl", (1.4, 1.4, 0.35), (0, 4.0, 0.35), mat((0.3, 0.3, 0.38), 0.4), R, segs=32, bevel=0.05)
    H["table_glow"] = prim("cyl", (1.25, 1.25, 0.02), (0, 4.0, 0.72), glow((0.3, 0.8, 1.0), 1.5), R, segs=32)
    H["map"] = prim("sphere", (0.9, 0.9, 0.25), (0, 4.0, 1.4), mat((0.4, 0.9, 1.0), 0.3, emit=1.2), R, segs=24)
    H["fogmap"] = prim("sphere", (0.35, 0.5, 0.2), (0.6, 4.0, 1.45), mat((0.6, 0.2, 0.9), 0.3, emit=2.0), R, segs=16)
    H["banner"] = text("GIMTOPIA COUNCIL", (0, 12.0, 3.7), 0.45, R, glow((1.0, 0.85, 0.4), 2.5))
    for x in (-4, 0, 4):
        prim("sphere", (0.25,) * 3, (x, 6, 4.2), glow((1.0, 0.9, 0.7), 5), R); H["lights"].append(point(R, (x, 6, 4.0), 500, (1.0, 0.88, 0.7), 0.3))
    for x in (-6.2, 6.2): H["lights"].append(area(R, (x, 3, 3), 2.5, 300, (0.9, 0.8, 1.0), rot=(0, -math.copysign(1.2, x), 0)))
    return R, H


def shop(O):
    """Coinz's upgrade shop (x -6..6, y 0..9): counter at y 6, item pedestals with floating holograms, price tags."""
    R = root("SHOP", O); H = dict(lights=[], items={}, prices={})
    _floor(R, -6, 0, 6, 9, checker_mat((0.2, 0.22, 0.3), (0.26, 0.28, 0.38), 0.9, 0.3))
    wm = noise_mat((0.95, 0.8, 0.3), (0.9, 0.72, 0.25), 5, 0.7, 0.05)
    box(R, (-6.1, 0, 0), (-6, 9, 3.4), wm, 0); box(R, (6, 0, 0), (6.1, 9, 3.4), wm, 0); box(R, (-6, 9, 0), (6, 9.1, 3.4), wm, 0)
    box(R, (-3, 6, 0), (3, 6.7, 0.75), mat((0.2, 0.55, 0.3), 0.4), 0.05); box(R, (-3.1, 5.9, 0.75), (3.1, 6.8, 0.82), MAT["gold"], 0.02)
    prim("cube", (0.5, 0.3, 0.3), (2.0, 6.35, 1.1), mat((0.15, 0.15, 0.18), 0.4), R, bevel=0.05)              # the till
    H["till"] = prim("cube", (0.3, 0.02, 0.12), (2.0, 6.04, 1.2), glow((0.4, 1.0, 0.5), 3), R)
    items = [("SPEED BOOTS", (0.3, 0.8, 1.0), 120), ("SHIELD", (0.6, 0.5, 1.0), 200), ("MAP", (1.0, 0.85, 0.3), 60), ("MEGA BOLT", (1.0, 0.4, 0.3), 999)]
    for i, (nm, col, pr) in enumerate(items):
        x = -4.5 + i * 3.0; y = 3.0 if i % 3 else 2.4
        prim("cyl", (0.45, 0.45, 0.35), (x, y, 0.35), mat((0.85, 0.85, 0.9), 0.3), R, segs=24, bevel=0.04)
        H["items"][nm] = prim("ico" if nm != "SHIELD" else "cyl", (0.28, 0.28, 0.28 if nm != "SHIELD" else 0.06), (x, y, 1.15), mat(col, 0.3, emit=1.8), R,
                              rot=((N, 0, 0) if nm == "SHIELD" else (0, 0, 0)))
        H["prices"][nm] = text("%s  %d" % (nm, pr), (x, y - 0.5, 0.55), 0.16, R, glow((1, 1, 1), 2.5), rot=(1.2, 0, 0))
    for k in range(10):
        prim("cyl", (0.12, 0.12, 0.02), (-5 + k * 1.1, 8.9, 2.0 + 0.3 * math.sin(k)), MAT["gold"], R, rot=(N, 0, 0))
    H["sign"] = text("COINZ  UPGRADES", (0, 9.0, 2.8), 0.42, R, glow((0.4, 1.0, 0.5), 3))
    H["counter"] = text("0", (0, 6.0, 2.2), 0.4, R, glow((1.0, 0.95, 0.3), 3))
    for x in (-3.5, 0, 3.5): H["lights"].append(point(R, (x, 4, 3.0), 380, (1.0, 0.9, 0.7), 0.3))
    return R, H


def legend(O):
    """A storybook paper diorama (x -8..8, y 0..10): cardboard cut-out islands, a cut-out storm, a lock on the core."""
    R = root("LEGEND", O); H = dict(lights=[], storm=[])
    paper = noise_mat((0.93, 0.86, 0.7), (0.85, 0.76, 0.6), 8, 0.95, 0.15)
    _floor(R, -8, -2, 8, 10, paper); box(R, (-8, 10, 0), (8, 10.1, 6), noise_mat((0.25, 0.3, 0.5), (0.2, 0.24, 0.42), 6, 0.95, 0.1), 0)
    for k in range(18):
        a = k * 0.9; prim("sphere", (0.05,) * 3, (-7.5 + k * 0.88, 9.95, 3.5 + 2 * abs(math.sin(a))), glow((1.0, 0.95, 0.7), 4), R)
    H["island"] = prim("cyl", (1.6, 1.6, 0.25), (0, 5, 0.6), noise_mat((0.45, 0.75, 0.4), (0.38, 0.65, 0.35), 5, 0.9, 0.2), R, segs=9)
    prim("cone", (1.6, 1.6, 0.9), (0, 5, -0.05), paper, R, segs=9, rot=(math.pi, 0, 0))
    H["core"] = prim("ico", (0.4, 0.4, 0.4), (0, 5, 1.3), glow((0.3, 0.9, 1.0), 3), R)
    H["founders"] = []
    for i in range(5):                                                  # cut-out gims: flat discs on sticks
        x = -1.0 + i * 0.5; col = ((0.9, 0.4, 0.3), (0.3, 0.7, 0.9), (0.95, 0.85, 0.3), (0.5, 0.8, 0.4), (0.8, 0.5, 0.9))[i]
        f = prim("cyl", (0.2, 0.2, 0.015), (x, 4.0, 1.05), mat(col, 0.9), R, rot=(N, 0, 0), segs=20)
        for ex in (-0.06, 0.06): prim("cyl", (0.025, 0.025, 0.01), (x + ex, 3.98, 1.1), mat((0.05, 0.05, 0.05), 0.5), R, rot=(N, 0, 0))
        prim("cyl", (0.01, 0.01, 0.3), (x, 4.01, 0.7), paper, R); H["founders"].append(f)
    rng = random.Random(3)
    for k in range(26):                                                 # the paper storm (start hidden; shots scale it in)
        o = prim("cube", (0.25, 0.01, 0.18), (rng.uniform(-3, 3), rng.uniform(6.5, 9), rng.uniform(1.5, 4.5)), mat((0.35, 0.33, 0.4), 0.9), R,
                 rot=(N + rng.uniform(-0.4, 0.4), rng.uniform(-0.5, 0.5), rng.uniform(-0.5, 0.5)))
        H["storm"].append(o)
    H["storm_eyes"] = [prim("sphere", (0.12, 0.05, 0.08), (x, 8.0, 3.4), glow((1.0, 0.15, 0.1), 6), R) for x in (-0.35, 0.35)]
    H["lock"] = prim("torus", (0.35, 0.35, 0.35), (0, 5, 1.3), MAT["gold"], R, minor=0.15)
    H["lights"].append(area(R, (0, 2, 5), 6, 900, (1.0, 0.92, 0.8), rot=(0.4, 0, 0)))
    return R, H


def petpark(O):
    """An overgrown, half-loaded map (x -10..10, y 0..16): grass, giant flowers, wireframe patches where it never loaded."""
    R = root("PETPARK", O); H = dict(lights=[], nests={})
    rng = random.Random(5)
    _floor(R, -10, 0, 10, 16, noise_mat((0.35, 0.68, 0.35), (0.28, 0.55, 0.3), 3, 0.95, 0.2))
    for k in range(14): _tree(R, rng.uniform(-9.5, 9.5), rng.uniform(9, 15.5), rng.uniform(0.8, 1.3), rng=rng)
    for k in range(10):
        x, y = rng.uniform(-9, 9), rng.uniform(1, 14)
        if abs(x) < 3.5 and y < 9: continue
        prim("cyl", (0.04, 0.04, 0.6), (x, y, 0.6), mat((0.3, 0.6, 0.3), 0.8), R)
        prim("cyl", (0.4, 0.4, 0.05), (x, y, 1.2), mat(((1.0, 0.5, 0.7), (1.0, 0.85, 0.3), (0.6, 0.5, 1.0))[k % 3], 0.7), R, segs=7, rot=(0.3, 0, 0))
    wire = mat((0.3, 1.0, 0.8), 0.3, emit=2.5)
    for gx, gy in ((-7, 4), (7.5, 6), (-3, 14)):                        # unloaded tiles: glowing grid
        box(R, (gx - 1.5, gy - 1.5, 0.0), (gx + 1.5, gy + 1.5, 0.01), mat((0.05, 0.05, 0.1), 0.5), 0)
        for i in range(7):
            prim("cube", (1.5, 0.015, 0.015), (gx, gy - 1.5 + i * 0.5, 0.02), wire, R); prim("cube", (0.015, 1.5, 0.015), (gx - 1.5 + i * 0.5, gy, 0.02), wire, R)
    for nm, (x, y) in (("dagon", (-4.5, 7.5)), ("axolotl", (4.5, 7.0)), ("finx", (0.0, 10.5))):
        if nm == "axolotl":
            prim("cyl", (1.1, 0.8, 0.06), (x, y, 0.01), mat((0.3, 0.6, 0.85), 0.05), R, segs=24)
        else:
            for k in range(8): _rock(R, x + 0.9 * math.cos(k * 0.8), y + 0.9 * math.sin(k * 0.8), 0.25, rng=rng)
        H["nests"][nm] = (x, y)
    H["lights"].append(area(R, (0, 4, 8), 10, 1500, (1.0, 0.95, 0.85), rot=(0.3, 0, 0)))
    return R, H


def swamp(O):
    """The purple swamp map (x -10..10, y 0..24): bog water, stepping stones on a path at x~0, dead trees, floating crates."""
    R = root("SWAMP", O); H = dict(lights=[], stones=[], crates=[])
    rng = random.Random(7)
    box(R, (-10, 0, -0.3), (10, 24, -0.05), mat((0.22, 0.1, 0.28), 0.08), 0)
    for k in range(9):
        x = rng.uniform(-9, 9); y = rng.uniform(0, 24)
        prim("sphere", (2.0, 1.6, 0.2), (x, y, -0.06), noise_mat((0.25, 0.3, 0.18), (0.2, 0.24, 0.14), 4, 0.95, 0.2), R, segs=10)
    path = [(0.4 * math.sin(i * 0.9) * (1 + i * 0.05), 1.0 + i * 1.15) for i in range(20)]
    for i, (x, y) in enumerate(path):
        s = prim("cyl", (0.42, 0.42, 0.12), (x, y, 0.0), noise_mat((0.5, 0.48, 0.55), (0.4, 0.38, 0.45), 6, 0.9, 0.2), R, segs=8)
        H["stones"].append((x, y))
    for k in range(16): _tree(R, rng.uniform(-9.5, 9.5) + (3 if k % 2 else -3), rng.uniform(1, 23), rng.uniform(0.9, 1.4), trunk=(0.25, 0.2, 0.25), dead=True, rng=rng)
    for k in range(8):
        c = prim("cube", (0.3, 0.3, 0.3), (rng.uniform(-6, 6), rng.uniform(2, 22), rng.uniform(0.6, 2.2)), MAT["wood"], R, bevel=0.03, rot=(rng.uniform(0, 1), rng.uniform(0, 1), 0))
        H["crates"].append(c)
    for k in range(22):
        prim("sphere", (0.06,) * 3, (rng.uniform(-9, 9), rng.uniform(0, 24), rng.uniform(0.3, 2.5)), glow((0.6, 1.0, 0.4), 4), R)
    H["lights"].append(area(R, (0, 10, 9), 14, 900, (0.8, 0.7, 1.0), rot=(0.25, 0, 0)))
    return R, H


def bridge(O):
    """A rope-and-plank bridge over a fog chasm (x -3..3, y 0..22). Near cliff y 0..5, bridge y 5..17, far cliff y 17..22."""
    R = root("BRIDGE", O); H = dict(lights=[], planks=[])
    cliff = noise_mat((0.5, 0.45, 0.42), (0.4, 0.36, 0.34), 3, 0.9, 0.4)
    for y0, y1 in ((0, 5), (17, 22)):
        box(R, (-8, y0, -6), (8, y1, 0), cliff, 0.2); box(R, (-8, y0, -0.02), (8, y1, 0.02), noise_mat((0.4, 0.6, 0.3), (0.32, 0.5, 0.25), 3, 0.95, 0.1), 0.05)
    for i in range(24):
        y = 5.25 + i * 0.5; sag = -0.6 * math.sin(math.pi * (y - 5) / 12)
        H["planks"].append(prim("cube", (1.1, 0.2, 0.05), (0, y, sag), MAT["wood"], R, bevel=0.02, rot=(0, 0, 0.03 * math.sin(i * 3))))
    for sx in (-1.15, 1.15):
        for i in range(13):
            y = 5 + i; sag = -0.6 * math.sin(math.pi * (y - 5) / 12)
            prim("cyl", (0.025, 0.025, 0.45), (sx, y, sag + 0.45), MAT["wood"], R)
        for k in range(48):
            y = 5 + k * 0.25; sag = -0.6 * math.sin(math.pi * (y - 5) / 12)
            prim("cyl", (0.018, 0.018, 0.13), (sx, y, sag + 0.85), mat((0.7, 0.6, 0.4), 0.9), R, rot=(N, 0, 0))
    rng = random.Random(9)
    fog = mat((0.55, 0.45, 0.7), 0.9, emit=0.4)
    for k in range(40):
        prim("sphere", (rng.uniform(1, 2.5),) * 2 + (0.6,), (rng.uniform(-9, 9), rng.uniform(4, 18), rng.uniform(-5, -2.5)), fog, R, segs=10)
    H["lights"].append(area(R, (0, 11, 10), 16, 1100, (0.95, 0.85, 1.0), rot=(0.2, 0, 0)))
    return R, H


def modes(O):
    """Four game-mode maps side by side, 30 apart in x: TAG (x 0), FLAG (x 30), LAVA (x 60), SNOW (x 90). Each spans x +-7, y 0..14."""
    R = root("MODES", O); H = dict(lights=[], lava=None, flags={}, platforms=[], snowballs=[])
    rng = random.Random(11)
    # TAG ZONE: a bright maze of low walls
    _floor(R, -7, 0, 7, 14, checker_mat((0.95, 0.5, 0.6), (0.9, 0.42, 0.52), 1.0, 0.4))
    for k in range(12):
        x, y = rng.uniform(-6, 6), rng.uniform(2, 13); horiz = k % 2
        box(R, (x - (1.2 if horiz else 0.15), y - (0.15 if horiz else 1.2), 0), (x + (1.2 if horiz else 0.15), y + (0.15 if horiz else 1.2), 0.7), mat((0.98, 0.95, 0.9), 0.4), 0.05)
    text("TAG ZONE", (0, 14, 2.2), 0.6, R, glow((1.0, 0.5, 0.7), 3))
    # FLAG FIELD: two bases with flags
    _floor(R, 23, 0, 37, 14, noise_mat((0.35, 0.75, 0.35), (0.3, 0.65, 0.3), 2, 0.95, 0.1))
    for nm, y, col in (("home", 1.5, (0.3, 0.5, 1.0)), ("enemy", 12.5, (1.0, 0.35, 0.3))):
        prim("cyl", (1.2, 1.2, 0.06), (30, y, 0.06), mat(col, 0.5), R, segs=24)
        prim("cyl", (0.04, 0.04, 0.9), (30, y, 0.9), MAT["white"], R)
        H["flags"][nm] = prim("cube", (0.3, 0.02, 0.2), (30.3, y, 1.55), mat(col, 0.6), R)
    text("FLAG FIELD", (30, 14, 2.2), 0.6, R, glow((0.5, 1.0, 0.5), 3))
    # LAVA CLIMB: platforms rising over a lava pit
    H["lava"] = box(R, (53, 0, -0.2), (67, 14, 0.0), mat((1.0, 0.35, 0.05), 0.5, emit=3.0), 0)
    for i in range(10):
        x = 60 + 3.5 * math.sin(i * 1.3); y = 1.5 + i * 1.3; z = 0.3 + i * 0.45
        H["platforms"].append(prim("cube", (0.9, 0.6, 0.12), (x, y, z), noise_mat((0.4, 0.38, 0.42), (0.32, 0.3, 0.35), 4, 0.9, 0.2), R, bevel=0.04))
    text("LAVA CLIMB", (60, 14, 6.2), 0.6, R, glow((1.0, 0.6, 0.2), 3))
    H["lights"].append(point(R, (60, 7, 1.0), 1500, (1.0, 0.45, 0.15), 2.0))
    # SNOW SCRAP: snow field with forts
    _floor(R, 83, 0, 97, 14, noise_mat((0.95, 0.97, 1.0), (0.88, 0.9, 0.96), 3, 0.8, 0.1))
    for x, y in ((87, 4), (93, 4), (90, 10)):
        for k in range(6): prim("sphere", (0.4, 0.4, 0.35), (x - 1.0 + k * 0.4, y, 0.25), MAT["white"], R, segs=10)
    for k in range(14): H["snowballs"].append(prim("sphere", (0.09,) * 3, (rng.uniform(84, 96), rng.uniform(1, 13), 0.09), MAT["white"], R, segs=10))
    text("SNOW SCRAP", (90, 14, 2.2), 0.6, R, glow((0.6, 0.85, 1.0), 3))
    for x in (0, 30, 60, 90): H["lights"].append(area(R, (x, 5, 9), 14, 1200, (1.0, 0.97, 0.92), rot=(0.3, 0, 0)))
    return R, H


def core(O):
    """The server core (x -12..12, y 0..30): dark floor with light lanes, data pillars, the exit-portal ring at y 26."""
    R = root("CORE", O); H = dict(lights=[], pillars=[], ring=None, heart=None)
    _floor(R, -14, 0, 14, 32, mat((0.05, 0.06, 0.1), 0.3))
    lane = glow((0.2, 0.9, 1.0), 2.0)
    for x in (-6, -2, 2, 6): prim("cube", (0.04, 16, 0.005), (x, 16, 0.005), lane, R)
    for i in range(12):
        sx = -1 if i % 2 else 1; y = 3 + (i // 2) * 4.2
        p = prim("cube", (0.5, 0.5, 4.5), (sx * 9, y, 4.5), mat((0.1, 0.12, 0.2), 0.3), R, bevel=0.05); H["pillars"].append(p)
        for k in range(5): prim("cube", (0.52, 0.52, 0.04), (sx * 9, y, 1.0 + k * 1.6), glow((0.2, 0.9, 1.0), 3.0), R)
    H["ring"] = prim("torus", (2.6, 2.6, 2.6), (0, 26, 3.0), glow((0.3, 0.95, 1.0), 4.0), R, rot=(N, 0, 0), minor=0.06)
    H["portal"] = prim("cyl", (2.4, 2.4, 0.02), (0, 26, 3.0), mat((0.6, 0.95, 1.0), 0.2, emit=1.0), R, rot=(N, 0, 0), segs=40)
    H["heart"] = prim("ico", (1.0, 1.0, 1.0), (0, 18, 2.2), mat((0.3, 0.9, 1.0), 0.2, emit=4.0), R)
    prim("cyl", (1.8, 1.8, 0.4), (0, 18, 0.4), mat((0.15, 0.16, 0.25), 0.4), R, segs=32, bevel=0.05)
    for x in (-8, 0, 8): H["lights"].append(point(R, (x, 14, 6), 700, (0.5, 0.85, 1.0), 0.5))
    H["lights"].append(point(R, (0, 18, 3.5), 900, (0.3, 0.9, 1.0), 0.3))
    return R, H
