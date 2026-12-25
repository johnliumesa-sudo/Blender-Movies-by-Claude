"""Episode 2 sets: the clock-out gate, Gimtopia town at dusk, Chef Byte's diner, the Dottersons' home. Gim scale (a gim is ~0.8 tall)."""
import bpy, math, random
import gk_assets as gk
from gk_cast import prim, mat
from gk_sets import root, noise_mat, checker_mat, glow, text, area, point, box, MAT
N = math.pi / 2
def lamp(R, x, y, h=2.2, e=6.0, L=None):
    prim("cyl", (0.05, 0.05, h / 2), (x, y, h / 2), MAT["iron"], R); prim("cyl", (0.12, 0.12, 0.04), (x, y, 0.04), MAT["iron"], R)
    g = prim("sphere", (0.2, 0.2, 0.24), (x, y, h + 0.18), glow((1.0, 0.85, 0.55), e), R); prim("cone", (0.24, 0.24, 0.08), (x, y, h + 0.44), MAT["iron"], R)
    if L is not None: L.append(point(R, (x, y, h + 0.1), 60, (1.0, 0.8, 0.5), 0.2))
    return g
def house(R, x, y, w, d, h, col, roofc, sign=None, face=-1, awn=None, win=(1.0, 0.85, 0.5), door=(0.45, 0.3, 0.2), L=None):
    """A rounded toy-town building whose front faces -y (face=-1) or +y. Returns dict(door=pivot, win=[glass], sign=obj)."""
    H = {}; wall = noise_mat(col, tuple(c * 0.9 for c in col), 6, 0.7, 0.1)
    prim("cube", (w / 2, d / 2, h / 2), (x, y, h / 2), wall, R, bevel=0.18); fy = y + face * d / 2
    prim("cube", (w / 2 + 0.18, d / 2 + 0.18, 0.1), (x, y, h + 0.08), mat(roofc, 0.6), R, bevel=0.08)
    prim("cone", (w / 2 + 0.1, d / 2 + 0.1, 0.55), (x, y, h + 0.7), noise_mat(roofc, tuple(c * 0.85 for c in roofc), 20, 0.7, 0.3), R, segs=4, rot=(0, 0, math.pi / 4), bevel=0.05)
    piv = bpy.data.objects.new("DoorPivot", None); bpy.context.scene.collection.objects.link(piv); piv.parent = R; piv.location = (x - 0.4, fy + face * 0.03, 0)
    prim("cube", (0.4, 0.03, 0.55), (0.4, 0, 0.55), mat(door, 0.5), piv, bevel=0.04); prim("sphere", (0.035,) * 3, (0.7, face * 0.05, 0.5), MAT["gold"], piv); H["door"] = piv
    prim("cube", (0.48, 0.05, 0.62), (x, fy, 0.6), MAT["white"], R, bevel=0.04)
    H["win"] = []
    for sx in (-1, 1):
        if w < 2.6: continue
        wx = x + sx * (w / 2 - 0.75); prim("cube", (0.42, 0.05, 0.42), (wx, fy, 1.0), MAT["white"], R, bevel=0.05)
        H["win"].append(prim("cube", (0.34, 0.06, 0.34), (wx, fy + face * 0.01, 1.0), glow(win, 2.5), R, bevel=0.04))
        prim("cube", (0.36, 0.1, 0.05), (wx, fy + face * 0.06, 0.55), mat((0.5, 0.3, 0.2), 0.6), R, bevel=0.02)
        for k in range(3): prim("sphere", (0.08,) * 3, (wx - 0.22 + k * 0.22, fy + face * 0.1, 0.66), mat(((0.95, 0.4, 0.5), (1.0, 0.8, 0.3), (0.6, 0.5, 0.95))[k], 0.5), R)
    if h > 2.6:
        for sx in (-1, 0, 1): H["win"].append(prim("cube", (0.26, 0.06, 0.26), (x + sx * (w / 3.2), fy + face * 0.01, h - 0.6), glow(win, 2.0), R, bevel=0.04))
    if awn:
        for k in range(8): prim("cube", (w / 16, 0.42, 0.03), (x - w / 2 + w / 16 + k * w / 8, fy + face * 0.4, 1.72), mat(awn if k % 2 else (0.97, 0.97, 0.95), 0.6), R, rot=(-face * 0.35, 0, 0), bevel=0.01)
    if sign:
        prim("cube", (len(sign) * 0.085 + 0.15, 0.05, 0.2), (x, fy + face * 0.05, 2.15), mat((0.2, 0.18, 0.25), 0.5), R, bevel=0.04)
        H["sign"] = text(sign, (x, fy + face * 0.11, 2.15), 0.26, R, glow((1.0, 0.9, 0.5), 3), rot=(N, 0, 0 if face < 0 else math.pi))
    if L is not None: L.append(point(R, (x, fy + face * 1.2, 1.6), 80, (1.0, 0.85, 0.6), 0.3))
    return H

# ------------------------------------------------------------------ the clock-out gate (x -8..8, y 0..14): backstage on -y, town beyond the door on +y
def gate(O):
    R = root("GATE", O); H = {}; random.seed(41)
    box(R, (-12, -8, -0.2), (12, 14, 0), noise_mat((0.35, 0.36, 0.42), (0.28, 0.29, 0.35), 8, 0.5, 0.2), 0)
    for x in (-2.5, 2.5): box(R, (x - 0.05, -8, 0.0), (x + 0.05, 9, 0.01), mat((0.95, 0.8, 0.2), 0.5), 0)
    wallm = noise_mat((0.32, 0.34, 0.42), (0.26, 0.28, 0.36), 10, 0.7, 0.2)
    box(R, (-12, 10, 0), (-1.6, 10.6, 9), wallm, 0.05); box(R, (1.6, 10, 0), (12, 10.6, 9), wallm, 0.05); box(R, (-1.6, 10, 2.6), (1.6, 10.6, 9), wallm, 0.05)
    box(R, (-12.3, -8, 0), (-12, 14, 9), wallm, 0); box(R, (12, -8, 0), (12.3, 14, 9), wallm, 0)
    for sx in (-1, 1): box(R, (sx * 1.6 - 0.15, 9.9, 0), (sx * 1.6 + 0.15, 10.7, 2.7), mat((0.95, 0.8, 0.2), 0.4), 0.04)
    box(R, (-1.75, 9.9, 2.55), (1.75, 10.7, 2.85), mat((0.95, 0.8, 0.2), 0.4), 0.04)
    H["door"] = [box(R, (-1.5, 10.2, 0), (0, 10.35, 2.55), mat((0.25, 0.45, 0.5), 0.4, coat=0.5), 0.03), box(R, (0, 10.2, 0), (1.5, 10.35, 2.55), mat((0.25, 0.45, 0.5), 0.4, coat=0.5), 0.03)]
    H["door_glow"] = box(R, (-1.5, 10.45, 0), (1.5, 10.5, 2.55), glow((1.0, 0.75, 0.45), 3.0), 0)
    text("CLOCK OUT", (0, 9.85, 3.5), 0.7, R, glow((0.4, 1.0, 0.6), 3)); text("GIMTOPIA  >>>", (0, 9.85, 4.4), 0.4, R, glow((1.0, 0.85, 0.3), 2.5))
    # the time clock: a wall of punch cards and the machine
    box(R, (3.0, 9.6, 0.3), (6.2, 10.0, 2.2), mat((0.2, 0.2, 0.25), 0.5), 0.04); H["cards"] = []
    for r_ in range(4):
        for c_ in range(9):
            col = random.choice([(0.95, 0.5, 0.5), (0.5, 0.8, 0.95), (0.95, 0.85, 0.4), (0.6, 0.9, 0.6), (0.8, 0.6, 0.95)])
            H["cards"].append(box(R, (3.15 + c_ * 0.33, 9.56, 0.45 + r_ * 0.43), (3.4 + c_ * 0.33, 9.6, 0.8 + r_ * 0.43), mat(col, 0.6), 0.01))
    box(R, (6.6, 9.3, 0), (7.5, 10.0, 1.1), mat((0.8, 0.3, 0.25), 0.4, coat=0.5), 0.06); H["clock_light"] = prim("sphere", (0.12,) * 3, (7.05, 9.5, 1.22), glow((0.3, 1.0, 0.4), 4), R)
    prim("cyl", (0.28, 0.28, 0.03), (7.05, 9.27, 0.75), MAT["white"], R, rot=(N, 0, 0)); H["clock_hand"] = prim("cube", (0.015, 0.01, 0.11), (7.05, 9.23, 0.75), MAT["dark"], R, piv=(0, 0, 0.11), bevel=0.003)
    text("PUNCH OUT HERE", (4.6, 9.55, 2.45), 0.22, R, glow((1, 1, 1), 2))
    # game faces: a rack of stick-on eyebrows
    box(R, (-6.4, 9.6, 0.4), (-3.2, 10.0, 2.0), mat((0.55, 0.4, 0.25), 0.7), 0.04); text("GAME FACES - RETURN AFTER SHIFT", (-4.8, 9.55, 2.25), 0.16, R, glow((1.0, 0.6, 0.5), 2))
    for r_ in range(3):
        for c_ in range(7):
            for s_ in (-1, 1): prim("cube", (0.07, 0.012, 0.02), (-6.1 + c_ * 0.44 + s_ * 0.08, 9.58, 0.7 + r_ * 0.45), MAT["dark"], R, rot=(0, s_ * 0.45, 0), bevel=0.004)
    for i in range(22):                                                                                      # stacks along the walls
        x = random.choice([-1, 1]) * random.uniform(8, 11); y = random.uniform(-7, 8); s = random.choice([1.2, 1.6, 2.0])
        for k in range(random.randint(1, 4)):
            c = prim("cube", (s / 2,) * 3, (x, y, k * s + s / 2), (MAT["wood"], noise_mat((0.5, 0.6, 0.7), (0.4, 0.5, 0.62), 14, 0.7, 0.3))[(i + k) % 2], R, bevel=0.03, rot=(0, 0, random.uniform(-0.1, 0.1)))
    H["low"] = [prim("cube", (0.3, 0.26, 0.19), (-1.5 + i * 0.62, -3.0, 0.19), MAT["wood"], R, bevel=0.02, rot=(0, 0, 0.07 * math.sin(i * 2))) for i in range(6)]
    H["lights"] = [area(R, (x, y, 8.5), 5, 5000, (1.0, 0.92, 0.8)) for x in (-5, 5) for y in (-3, 5)] + [point(R, (0, 8.6, 2.2), 400, (1.0, 0.75, 0.45), 0.5)]
    H["broom"] = prim("cyl", (0.02, 0.02, 0.5), (0, 0, 0), MAT["wood"], R, piv=(0, 0, 0.5)); prim("cube", (0.14, 0.04, 0.07), (0, 0, 0.05), mat((0.9, 0.75, 0.3), 0.8), H["broom"], bevel=0.02)
    return R, H

# ------------------------------------------------------------------ Gimtopia main street at dusk (street along x, -34..34; shops on +y, homes on -y)
DAYS = ("MONDAY", "TUESDAY", "WEDNESDAY", "THURSDAY", "FRIDAY", "SATURDAY", "SUNDAY")
def day_counter(R, x, y, H):
    """Town day-of-the-week board (faces -y). Handles: H['day_text'], H['day_kind'], H['day_dots'] (7 lamps), H['day_lamps'].
    Use set_day(H, 'TUESDAY', work=True) once per episode, or key the dots / text per shot."""
    wood = MAT["wood"]; dkw = noise_mat((0.32, 0.2, 0.12), (0.22, 0.13, 0.08), 18, 0.8, 0.3); cream = noise_mat((0.96, 0.92, 0.8), (0.88, 0.83, 0.7), 14, 0.7, 0.1); ink = mat((0.13, 0.12, 0.16), 0.7)
    D = root("DayCounter", (x, y, 0)); D.parent = R
    box(D, (-2.1, -0.5, 0), (2.1, 0.5, 0.18), MAT["stone"], 0.04); box(D, (-1.9, -0.38, 0.18), (1.9, 0.38, 0.3), MAT["stone"], 0.03)       # plinth with planter
    for sx in (-1.55, 1.55):
        box(D, (sx - 0.11, -0.11, 0.3), (sx + 0.11, 0.11, 3.55), dkw, 0.03); box(D, (sx - 0.16, -0.16, 0.3), (sx + 0.16, 0.16, 0.55), MAT["iron"], 0.02)
        prim("sphere", (0.15, 0.15, 0.15), (sx, 0, 3.66), MAT["gold"], D, smooth=True)
        prim("cube", (0.05, 0.3, 0.05), (sx, 0.22, 0.95), dkw, D, rot=(0.7, 0, 0), bevel=0.01)                                           # back brace
    box(D, (-1.7, -0.07, 1.25), (1.7, 0.07, 3.25), dkw, 0.03); box(D, (-1.58, -0.1, 1.37), (1.58, -0.05, 3.13), cream, 0.015)            # board in a dark frame
    box(D, (-1.95, -0.42, 3.3), (1.95, 0.42, 3.38), dkw, 0.02)                                                                           # little shingled roof
    for k in range(9): box(D, (-1.95 + k * 0.435, -0.46, 3.36), (-1.95 + k * 0.435 + 0.42, 0.46, 3.45 - 0.01 * (k % 2)), mat(((0.7, 0.32, 0.28), (0.62, 0.28, 0.25), (0.76, 0.38, 0.3))[k % 3], 0.85), 0.02)
    box(D, (-1.58, -0.11, 2.8), (1.58, -0.09, 2.83), dkw, 0.004); box(D, (-1.58, -0.11, 1.78), (1.58, -0.09, 1.81), dkw, 0.004)
    text("TODAY IS", (0, -0.11, 2.97), 0.2, D, ink)
    H["day_text"] = text("MONDAY", (0, -0.11, 2.3), 0.52, D, mat((0.75, 0.2, 0.18), 0.6), extrude=0.02)
    H["day_kind"] = text("WORK DAY", (0, -0.11, 1.92), 0.15, D, ink)
    H["day_dots"] = []
    for i, c in enumerate("MTWTFSS"):                                                                                                    # one lamp per day; today's is lit
        dx = -1.2 + i * 0.4; prim("cyl", (0.085, 0.085, 0.02), (dx, -0.1, 1.6), MAT["iron"], D, rot=(math.pi / 2, 0, 0))
        b = prim("sphere", (0.06, 0.035, 0.06), (dx, -0.13, 1.6), glow((1.0, 0.8, 0.35), 0.05), D, smooth=True); b.data.materials[0] = b.data.materials[0].copy(); H["day_dots"].append(b)
        text(c, (dx, -0.11, 1.45), 0.1, D, ink)
    H["day_lamps"] = []
    for sx in (-0.9, 0.9):                                                                                                               # gooseneck lamps wash the board at night
        prim("cyl", (0.018, 0.018, 0.28), (sx, -0.28, 3.5), MAT["iron"], D, rot=(math.pi / 2 - 0.5, 0, 0)); prim("cone", (0.13, 0.13, 0.09), (sx, -0.52, 3.4), MAT["iron"], D, rot=(-0.6, 0, 0))
        prim("sphere", (0.05, 0.05, 0.05), (sx, -0.53, 3.36), glow((1.0, 0.85, 0.55), 5.0), D, smooth=True)
        L = bpy.data.lights.new("DayLamp", "SPOT"); L.energy = 160; L.color = (1.0, 0.85, 0.6); L.spot_size = 1.5; L.spot_blend = 0.6; L.shadow_soft_size = 0.05
        o = bpy.data.objects.new("DayLamp", L); bpy.context.scene.collection.objects.link(o); o.parent = D; o.location = (sx, -0.62, 3.34); o.rotation_euler = (math.radians(28), 0, 0); H["day_lamps"].append(o); H["lights"].append(o)
    for i in range(9):                                                                                                                   # flowers in the plinth + a torn notice: wear
        prim("sphere", (0.08, 0.08, 0.07), (-1.6 + i * 0.4, -0.25, 0.36), mat(((0.95, 0.45, 0.5), (1.0, 0.8, 0.3), (0.6, 0.5, 0.9))[i % 3], 0.8), D, smooth=True); prim("sphere", (0.12, 0.1, 0.05), (-1.6 + i * 0.4, -0.25, 0.3), mat((0.3, 0.6, 0.32), 0.9), D, smooth=True)
    prim("cube", (0.11, 0.004, 0.15), (-1.55, -0.125, 1.0), cream, D, rot=(0, 0.12, 0), bevel=0); prim("cube", (0.09, 0.004, 0.11), (1.56, -0.125, 0.92), mat((0.95, 0.85, 0.45), 0.8), D, rot=(0, -0.2, 0), bevel=0)
    set_day(H, "MONDAY", True); return D
def set_day(H, day, work=True):
    """Show `day` (name or 0-6) on the town counter: text, WORK DAY / DAY OFF, and the lit lamp."""
    i = day if isinstance(day, int) else DAYS.index(day.upper()); H["day_text"].data.body = DAYS[i]; H["day_kind"].data.body = "WORK DAY" if work else "DAY OFF"
    for k, b in enumerate(H["day_dots"]):
        n = b.data.materials[0].node_tree.nodes["Principled BSDF"]; n.inputs["Emission Strength"].default_value = 7.0 if k == i else 0.0
        n.inputs["Base Color"].default_value = (1.0, 0.6, 0.12, 1) if k == i else (0.05, 0.045, 0.04, 1)
def town(O):
    R = root("TOWN", O); H = dict(lights=[], lamps=[], wins=[]); random.seed(52)
    gk.fused("TownIsland", [gk.B((0, 0, -2.35), (44, 22, 2.3)), gk.B((0, 0, -6), (30, 14, 5)), gk.B((4, -2, -12), (14, 8, 6))], lambda x_, y_, z: (0.42 + 0.05 * math.sin(z * 2), 0.35, 0.32), R, h=0.9, rough=0.9)
    prim("cyl", (42, 20, 0.1), (0, 0, -0.108), noise_mat((0.4, 0.75, 0.42), (0.5, 0.82, 0.48), 2, 0.9, 0.2), R)
    box(R, (-36, -2.2, -0.05), (36, 2.2, -0.004), noise_mat((0.86, 0.8, 0.68), (0.78, 0.72, 0.6), 9, 0.8, 0.3), 0.0)
    for i in range(-35, 36):
        for sy in (-2.3, 2.3): prim("cube", (0.42, 0.1, 0.06), (i * 1.0, sy, 0.05), MAT["stone"], R, bevel=0.03)
    prim("cyl", (4.2, 4.2, 0.04), (0, 0, -0.04), checker_mat((0.92, 0.88, 0.8), (0.8, 0.72, 0.85), 1.2, 0.5), R)                                # plaza + fountain
    prim("cyl", (1.3, 1.3, 0.2), (0, 0, 0.2), MAT["stone"], R); prim("cyl", (1.1, 1.1, 0.03), (0, 0, 0.4), glow((0.3, 0.75, 1.0), 0.8), R); prim("cyl", (0.2, 0.2, 0.5), (0, 0, 0.7), MAT["stone"], R)
    H["bolt"] = root("Bolt", (0, 0, 1.75)); H["bolt"].parent = R
    gm = glow((1.0, 0.85, 0.2), 6); prim("cube", (0.16, 0.06, 0.32), (0.06, 0, 0.2), gm, H["bolt"], rot=(0, 0.5, 0), bevel=0.02); prim("cube", (0.16, 0.06, 0.32), (-0.06, 0, -0.2), gm, H["bolt"], rot=(0, 0.5, 0), bevel=0.02)
    H["lights"].append(point(R, (0, 0, 2.6), 300, (1.0, 0.85, 0.4), 0.4))
    shops = [(-27, (0.95, 0.75, 0.55), (0.75, 0.35, 0.3), "BAKERY", (0.9, 0.5, 0.4)), (-20.5, (0.7, 0.85, 0.95), (0.3, 0.45, 0.7), "PET PARK SUPPLY", (0.3, 0.6, 0.9)), (-13, (0.72, 0.9, 0.85), (0.25, 0.55, 0.5), "CHEF BYTE'S DINER", (0.85, 0.2, 0.2)),
             (-6, (0.95, 0.85, 0.6), (0.8, 0.55, 0.2), "HATS & SKINS", (0.95, 0.7, 0.2)), (7, (0.8, 0.7, 0.95), (0.5, 0.3, 0.65), "COINZ UPGRADES", (0.6, 0.35, 0.8)), (14, (0.95, 0.7, 0.75), (0.75, 0.3, 0.4), "ENERGY BAR", (0.95, 0.4, 0.5)),
             (21, (0.75, 0.9, 0.7), (0.35, 0.6, 0.35), "DOTTERSON'S CORNER SHOP", (0.3, 0.7, 0.4)), (28.5, (0.9, 0.8, 0.7), (0.5, 0.4, 0.3), "TOWN HALL", None)]
    H["shop"] = {}
    for x, col, rf, sg, aw in shops:
        w = 5.6 if len(sg) > 12 else 4.6; hh = house(R, x, 6.2, w, 4.0, 3.2 if sg != "TOWN HALL" else 4.2, col, rf, sg, -1, aw, L=H["lights"]); H["shop"][sg] = hh; H["wins"] += hh["win"]
    for i, x in enumerate(range(-30, 31, 6)):
        col = [(0.95, 0.6, 0.55), (0.6, 0.8, 0.95), (0.98, 0.88, 0.55), (0.7, 0.9, 0.7), (0.85, 0.7, 0.95)][i % 5]
        hh = house(R, x + 1.5, -6.0 - (i % 2) * 0.8, 3.6, 3.4, 2.3 + 0.3 * (i % 3), col, [(0.6, 0.3, 0.3), (0.3, 0.4, 0.6), (0.4, 0.55, 0.35)][i % 3], None, 1, None, L=H["lights"] if i % 2 == 0 else None); H["wins"] += hh["win"]
        if x == 18: H["home"] = hh
    for x in range(-32, 33, 8):
        for sy in (-2.9, 2.9): H["lamps"].append(lamp(R, x + (2 if sy > 0 else -2), sy, L=H["lights"] if x % 16 == 0 else None))
    for i in range(34):                                                                                        # bunting across the street
        x = -33 + i * 2; prim("cone", (0.13, 0.02, 0.16), (x, 0.0 + 2.6 * math.sin(i * 1.57), 2.75 - 0.25 * abs(math.sin(i * 1.57))), mat(((0.95, 0.4, 0.4), (1.0, 0.8, 0.3), (0.4, 0.7, 0.95), (0.5, 0.85, 0.5))[i % 4], 0.6), R, rot=(math.pi, 0, 0))
    for x, y in ((-33, 9), (-24, 11), (-16.5, 10.5), (-2.5, 10.5), (3, 11), (10.5, 10.5), (17.5, 11), (25, 10.5), (33, 9), (-31, -10), (-19, -11), (-7, -11), (5, -11.5), (17, -11), (29, -10), (36, 3), (-37, -2)):
        t = gk.blob_tree(x, y, random.uniform(1.4, 2.0), int(x * 3 + y)); t.parent = R
    for i in range(26):
        x = random.uniform(-34, 34); y = random.choice([-1, 1]) * random.uniform(3.0, 3.6)
        gk.fused("Bush", [gk.B((0, 0, 0.18), (0.3, 0.26, 0.22)), gk.B((0.22, 0.05, 0.14), (0.2, 0.2, 0.16))], lambda x_, y_, z: (0.25, 0.55 + 0.4 * z, 0.3), R, (x, y, 0), h=0.05, rough=0.9)
    for x in (-9.5, 10.5, 17.5):                                                                                # benches
        box(R, (x - 0.6, 2.55, 0.25), (x + 0.6, 2.9, 0.31), MAT["wood"], 0.02); box(R, (x - 0.6, 2.9, 0.31), (x + 0.6, 2.96, 0.6), MAT["wood"], 0.02)
        for sx in (-0.5, 0.5): box(R, (x + sx - 0.04, 2.6, 0), (x + sx + 0.04, 2.9, 0.25), MAT["iron"], 0.01)
    for i in range(9):
        gk.fused("Cloud", [gk.B((k * 2.6 - 4, 0, 0.7 * math.sin(k * 2.2)), (2.8 + math.sin(k * 1.7), 1.8, 1.6 + 0.5 * math.cos(k))) for k in range(4)], lambda *a: (1.0, 0.75, 0.7), R, (-60 + i * 15, 50 + random.uniform(-8, 8), random.uniform(6, 18)), h=0.4, rough=1.0, emit=0.4)
    for i, (x, y, s) in enumerate(((-50, 30, 5), (52, 26, 4), (0, 46, 6), (-30, -34, 4), (40, -30, 5))):
        gk.fused("Islet", [gk.B((0, 0, 0), (s, s * 0.9, s * 0.5)), gk.B((0, 0, -s * 0.6), (s * 0.6, s * 0.5, s * 0.8))], lambda x_, y_, z: (0.4, 0.75, 0.45) if z > 0.2 else (0.42, 0.35, 0.32), R, (x, y, -3 - i), h=0.4, rough=0.9)
    day_counter(R, 0.3, 5.1, H)                                                                               # day-of-the-week board behind the fountain
    H["edge_lamp"] = lamp(R, 38.5, 0, e=6.0); H["pix"] = [prim("cube", (0.07 + 0.05 * (i % 3),) * 3, (38.5 + 0.3 * math.cos(i * 1.3), 0.25 * math.sin(i * 2.1), 0.5 + 0.2 * i), glow((0.6, 0.15, 0.9), 6), R, bevel=0) for i in range(12)]
    for p in H["pix"]: p.scale = (0, 0, 0)
    return R, H

# ------------------------------------------------------------------ Chef Byte's diner (x 0..9, y 0..6); door on y=0 at x=1.2; counter along y=4.6
def diner(O):
    R = root("DINER", O); H = dict(lights=[])
    box(R, (0, 0, -0.1), (9, 6, 0), checker_mat((0.95, 0.95, 0.92), (0.85, 0.25, 0.25), 1.6, 0.25), 0)
    wm = noise_mat((0.72, 0.9, 0.85), (0.66, 0.85, 0.8), 5, 0.8, 0.05)
    box(R, (-0.1, 0, 0), (0, 6, 2.6), wm, 0); box(R, (9, 0, 0), (9.1, 6, 2.6), wm, 0); box(R, (0, 6, 0), (9, 6.1, 2.6), wm, 0); box(R, (1.75, -0.1, 0), (9, 0, 0.7), wm, 0); box(R, (1.75, -0.1, 1.7), (9, 0, 2.6), wm, 0); box(R, (0, -0.1, 0), (0.65, 0, 2.6), wm, 0); box(R, (0.65, -0.1, 1.25), (1.75, 0, 2.6), wm, 0)
    H["window"] = box(R, (1.9, -0.06, 0.7), (8.8, -0.02, 1.7), mat((0.35, 0.3, 0.5), 0.05, coat=1.0, emit=0.15), 0)
    c = gk.prim if False else None
    cm = mat((0.85, 0.2, 0.2), 0.3, coat=0.8); box(R, (2.6, 4.3, 0), (8.6, 4.9, 0.62), cm, 0.05); box(R, (2.5, 4.2, 0.62), (8.7, 5.0, 0.68), MAT["white"], 0.02)
    H["stools"] = []
    for i in range(6):
        x = 3.1 + i * 1.0; prim("cyl", (0.04, 0.04, 0.17), (x, 3.8, 0.17), MAT["metal"], R); prim("cyl", (0.2, 0.2, 0.05), (x, 3.8, 0.38), cm, R); H["stools"].append((x, 3.8, 0.42))
    box(R, (2.6, 5.7, 0.9), (8.6, 6.0, 0.95), MAT["wood"], 0.01); box(R, (2.6, 5.7, 1.5), (8.6, 6.0, 1.55), MAT["wood"], 0.01)
    H["drinks"] = []
    for i in range(14):
        col = ((1.0, 0.85, 0.2), (0.3, 0.9, 1.0), (1.0, 0.4, 0.7), (0.5, 1.0, 0.5))[i % 4]; x = 2.9 + i * 0.42; z = 0.95 if i % 2 else 1.55
        prim("cyl", (0.09, 0.09, 0.14), (x, 5.85, z + 0.14), glow(col, 2.0), R); prim("cyl", (0.03, 0.03, 0.04), (x, 5.85, z + 0.32), MAT["white"], R)
    text("TODAY:  ENERGY SHAKE  5     BOLT BURGER  8     QUIZ FRIES  3", (5.6, 5.98, 2.15), 0.17, R, glow((1.0, 0.95, 0.7), 2))
    H["booths"] = []
    for i, x in enumerate((2.6, 5.2, 7.8)):                                                                 # booths along the window
        box(R, (x - 0.5, 0.75, 0.4), (x + 0.5, 1.35, 0.45), MAT["white"], 0.02); prim("cyl", (0.05, 0.05, 0.2), (x, 1.05, 0.2), MAT["metal"], R)
        for sx in (-1, 1): box(R, (x + sx * 0.95 - 0.22, 0.6, 0), (x + sx * 0.95 + 0.22, 1.5, 0.22), cm, 0.05); box(R, (x + sx * 1.14 - 0.06, 0.6, 0.22), (x + sx * 1.14 + 0.06, 1.5, 0.75), cm, 0.04)
        H["booths"].append(((x - 0.9, 1.05, 0.22), (x + 0.9, 1.05, 0.22), (x, 1.05, 0.45)))
    H["shakes"] = [prim("cyl", (0.07, 0.07, 0.12), (5.2 + dx, 1.05 + dy, 0.57), glow(c_, 2.5), R) for dx, dy, c_ in ((-0.25, 0.1, (1.0, 0.85, 0.2)), (0.25, 0.1, (0.3, 0.9, 1.0)), (0.0, -0.15, (1.0, 0.4, 0.7)))]
    jb = root("Juke", (0.5, 4.8, 0)); jb.parent = R; prim("cube", (0.35, 0.3, 0.55), (0, 0, 0.55), mat((0.6, 0.3, 0.7), 0.3, coat=0.8), jb, bevel=0.15); H["juke"] = prim("cube", (0.25, 0.02, 0.2), (0.31, 0, 0.75), glow((1.0, 0.7, 0.3), 3), jb, rot=(0, 0, N), bevel=0.05)
    H["door"] = bpy.data.objects.new("DoorPivot", None); bpy.context.scene.collection.objects.link(H["door"]); H["door"].parent = R; H["door"].location = (0.65, 0, 0)
    prim("cube", (0.55, 0.03, 0.62), (0.55, 0, 0.62), mat((0.85, 0.2, 0.2), 0.4), H["door"], bevel=0.04); prim("cube", (0.3, 0.035, 0.22), (0.55, 0, 0.85), MAT["glass"], H["door"], bevel=0.03)
    ce = prim("cube", (4.5, 3.0, 0.05), (4.5, 3.0, 2.65), MAT["white"], R, bevel=0); ce.visible_shadow = False; ce.visible_diffuse = False; ce.visible_glossy = False
    for x in (2.5, 5.5, 8.0):
        prim("cone", (0.3, 0.3, 0.15), (x, 2.6, 2.2), mat((0.85, 0.2, 0.2), 0.4), R); prim("sphere", (0.1,) * 3, (x, 2.6, 2.08), glow((1.0, 0.9, 0.7), 6), R); H["lights"].append(point(R, (x, 2.6, 1.95), 220, (1.0, 0.85, 0.65), 0.25))
    text("CHEF BYTE'S", (0.03, 2.6, 2.0), 0.3, R, glow((1.0, 0.4, 0.4), 3), rot=(N, 0, N))
    return R, H

# ------------------------------------------------------------------ the Dottersons' home (x 0..8, y 0..6); door on y=0 at x=1.2; window on y=6
def home(O):
    R = root("HOME", O); H = dict(lights=[])
    box(R, (0, 0, -0.1), (8, 6, 0), noise_mat((0.8, 0.62, 0.42), (0.72, 0.54, 0.36), 7, 0.5, 0.1), 0)
    wm = noise_mat((0.98, 0.9, 0.72), (0.94, 0.85, 0.66), 5, 0.85, 0.05)
    box(R, (-0.1, 0, 0), (0, 6, 2.4), wm, 0); box(R, (8, 0, 0), (8.1, 6, 2.4), wm, 0); box(R, (0, -0.1, 0), (0.65, 0, 2.4), wm, 0); box(R, (1.75, -0.1, 0), (8, 0, 2.4), wm, 0); box(R, (0.65, -0.1, 1.25), (1.75, 0, 2.4), wm, 0)
    box(R, (0, 6, 0), (4.6, 6.1, 2.4), wm, 0); box(R, (6.6, 6, 0), (8, 6.1, 2.4), wm, 0); box(R, (4.6, 6, 0), (6.6, 6.1, 0.6), wm, 0); box(R, (4.6, 6, 1.7), (6.6, 6.1, 2.4), wm, 0)
    H["window"] = box(R, (4.6, 6.03, 0.6), (6.6, 6.06, 1.7), mat((0.2, 0.2, 0.45), 0.05, coat=1.0, emit=0.2), 0)
    for a, b in (((4.5, 5.95, 0.52), (6.7, 6.12, 0.6)), ((4.5, 5.95, 1.7), (6.7, 6.12, 1.78)), ((5.57, 5.97, 0.6), (5.63, 6.1, 1.7))): box(R, a, b, MAT["white"], 0.01)
    for sx, c_ in ((4.35, (0.85, 0.35, 0.4)), (6.85, (0.85, 0.35, 0.4))): box(R, (sx - 0.2, 5.9, 0.5), (sx + 0.2, 5.97, 1.85), mat(c_, 0.8), 0.03)
    prim("cyl", (1.6, 1.3, 0.015), (4.0, 2.6, 0.015), noise_mat((0.6, 0.75, 0.9), (0.5, 0.65, 0.85), 12, 0.9, 0.2), R)                               # rug
    prim("cyl", (0.6, 0.6, 0.03), (2.4, 3.4, 0.42), MAT["wood"], R); prim("cyl", (0.07, 0.07, 0.2), (2.4, 3.4, 0.2), MAT["wood"], R)                 # round table + cushions
    H["seats"] = []
    for k in range(5):
        a = k * 1.256 + 0.3; x, y = 2.4 + 0.95 * math.cos(a), 3.4 + 0.95 * math.sin(a); prim("sphere", (0.26, 0.26, 0.09), (x, y, 0.09), mat(((0.9, 0.5, 0.5), (0.5, 0.7, 0.9), (0.95, 0.85, 0.5), (0.6, 0.85, 0.6), (0.8, 0.6, 0.9))[k], 0.8), R); H["seats"].append((x, y, 0.12))
    H["bowls"] = [prim("sphere", (0.11, 0.11, 0.07), (2.4 + 0.33 * math.cos(k * 1.256 + 0.3), 3.4 + 0.33 * math.sin(k * 1.256 + 0.3), 0.49), glow((1.0, 0.85, 0.3), 1.5), R) for k in range(5)]
    H["beds"] = []
    for i, x in enumerate((5.1, 6.2, 7.3)):                                                                  # three guest cushion-beds under the window
        prim("sphere", (0.46, 0.55, 0.14), (x, 4.9, 0.14), mat(((0.55, 0.7, 0.95), (0.6, 0.6, 0.9), (0.95, 0.55, 0.55))[i], 0.85), R); prim("sphere", (0.2, 0.14, 0.08), (x, 5.35, 0.26), MAT["white"], R); H["beds"].append((x, 4.85, 0.22))
    box(R, (5.0, 0.15, 0), (7.8, 0.7, 0.55), mat((0.6, 0.8, 0.75), 0.5), 0.04); box(R, (4.95, 0.1, 0.55), (7.85, 0.75, 0.6), MAT["wood"], 0.015)       # kitchen counter
    H["pot"] = prim("cyl", (0.16, 0.16, 0.1), (6.0, 0.42, 0.7), MAT["metal"], R); H["soup"] = prim("cyl", (0.14, 0.14, 0.01), (6.0, 0.42, 0.8), glow((1.0, 0.8, 0.25), 2.5), R)
    for k in range(5): box(R, (0.03, 1.6 + k * 0.75, 1.2 + 0.15 * (k % 2)), (0.05, 2.1 + k * 0.75, 1.65 + 0.15 * (k % 2)), mat(((0.95, 0.8, 0.5), (0.7, 0.85, 0.95), (0.95, 0.7, 0.75))[k % 3], 0.6), 0.02)   # family photos
    text("HOME SWEET GIM", (0.06, 3.3, 2.0), 0.16, R, mat((0.5, 0.3, 0.3), 0.7), rot=(N, 0, N))
    H["lampobj"] = prim("sphere", (0.16, 0.16, 0.2), (0.6, 5.3, 0.95), glow((1.0, 0.8, 0.5), 5), R); prim("cyl", (0.03, 0.03, 0.38), (0.6, 5.3, 0.38), MAT["wood"], R)
    H["lights"] = [point(R, (0.7, 5.2, 1.0), 180, (1.0, 0.8, 0.5), 0.2), point(R, (4.0, 2.8, 2.1), 320, (1.0, 0.88, 0.7), 0.4)]
    prim("cone", (0.35, 0.35, 0.15), (4.0, 2.8, 2.25), mat((0.9, 0.6, 0.3), 0.5), R)
    H["door"] = bpy.data.objects.new("DoorPivot", None); bpy.context.scene.collection.objects.link(H["door"]); H["door"].parent = R; H["door"].location = (0.65, 0, 0)
    prim("cube", (0.55, 0.03, 0.62), (0.55, 0, 0.62), mat((0.45, 0.3, 0.2), 0.5), H["door"], bevel=0.04)
    ce = prim("cube", (4.0, 3.0, 0.05), (4.0, 3.0, 2.45), MAT["white"], R, bevel=0); ce.visible_shadow = False; ce.visible_diffuse = False; ce.visible_glossy = False
    H["moon"] = area(R, (5.6, 7.5, 2.2), 1.5, 0, (0.6, 0.7, 1.0), rot=(math.radians(70), 0, 0), name="Moon")
    return R, H

import gk_dress as _gd                                    # second-pass set dressing
for _n in list(_gd.DRESS):
    if _n in globals(): globals()[_n] = _gd.wrap(_n, globals()[_n])
