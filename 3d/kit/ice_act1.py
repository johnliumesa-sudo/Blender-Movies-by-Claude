"""
SECRET AGENT TURKEY 3: UNDERCOVER ON ICE - ACT 1 and the ending.

cold_open, title, drop_in, igloo_hq, gear_up, journey ... stinger, credits.
Built by film3.py; REQUIRES ice_kit.py and the files it needs.
"""

import math, random
import bpy
from mathutils import Vector
import ice_kit as K
V = Vector

fs, f1, f2, tm = K.fs, K.f1, K.f2, K.tm
ramp, pulse, blend, add_turn, off = K.ramp, K.pulse, K.blend, K.add_turn, K.off
Path, FPS = K.Path, K.FPS
INK, PAPER, RED, YELLOW, CYAN = K.INK, K.PAPER, K.RED, K.YELLOW, K.CYAN
HALF = math.pi / 2
PAVING = (0.56, 0.62, 0.70, 1.0)
SAND = (0.93, 0.80, 0.52, 1.0)
SEA = (0.10, 0.45, 0.70, 1.0)
PINK = (1.0, 0.42, 0.55, 1.0)
NAVY = (0.04, 0.07, 0.16, 1.0)
CAKE = (0.15, 0.065, 0.03, 1.0)


# ================================================================ helpers ==
def animate(shot, obj, fn):
    """Key a prop on every frame. fn(t) -> dict with any of at=(x, y, z), rot=(x, y, z), scale=number or (x, y, z)."""
    obj.rotation_mode = "XYZ"
    for frame in range(1, round(shot.seconds * FPS) + 2):
        state = fn(shot.story((frame - 1) / FPS))
        if "at" in state:
            obj.location = V(state["at"])
            obj.keyframe_insert("location", frame=frame)
        if "rot" in state:
            obj.rotation_euler = state["rot"]
            obj.keyframe_insert("rotation_euler", frame=frame)
        if "scale" in state:
            size = state["scale"]
            obj.scale = (size,) * 3 if isinstance(size, (int, float)) else size
            obj.keyframe_insert("scale", frame=frame)
    return obj


def tilt(shot, arm, pitch):
    """Tip a baked character nose-down by pitch(t) radians about its feet (bake only knows heading and roll)."""
    curve = [c for c in arm.animation_data.action.fcurves if c.data_path == "rotation_euler" and c.array_index == 1][0]
    for frame, film_time in fs.frames(shot.seconds):
        curve.keyframe_points.insert(frame, pitch(shot.story(film_time)))


def rope(shot, start, end, radius=0.012, colour=K.GEAR, name="Rope"):
    """A straight cord between two moving points (functions of t)."""
    s = fs.Set()
    s.stick((0, 0, 0), (1, 0, 0), radius, radius, colour, 6)
    cord = s.build(name)
    cord.rotation_mode = "QUATERNION"
    for frame in range(1, round(shot.seconds * FPS) + 2):
        t = shot.story((frame - 1) / FPS)
        a, b = V(start(t)), V(end(t))
        d = b - a
        cord.location = a
        cord.rotation_quaternion = d.to_track_quat("X", "Z") if d.length > 1e-4 else (1, 0, 0, 0)
        cord.scale = (max(d.length, 1e-4), 1, 1)
        for path in ("location", "rotation_quaternion", "scale"):
            cord.keyframe_insert(path, frame=frame)
    return cord


def make_periscope():
    """A bear periscope: origin at the ground when fully up, lens 1.0 m above it looking along +X.
    Returns (tube, lens): the lens is a glowing child."""
    s = fs.Set()
    s.stick((0, 0, -3.0), (0, 0, 0.98), 0.055, 0.055, K.STEEL_DARK, 10)
    for z in (0.3, 0.62):
        s.stick((0, 0, z), (0, 0, z + 0.05), 0.07, 0.07, K.STEEL, 10)
    s.box((0.03, 0, 1.02), (0.26, 0.17, 0.2), K.STEEL_DARK)
    s.stick((0.14, 0, 1.02), (0.24, 0, 1.02), 0.075, 0.09, K.STEEL, 12)
    s.box((0.0, 0, 1.135), (0.3, 0.2, 0.03), K.YELLOW)                        # hazard cap
    tube = s.build("Periscope")
    lens = K.glow_set(lambda g: g.stick((0.235, 0, 1.02), (0.25, 0, 1.02), 0.07, 0.07, K.LENS, 12),
                      "PeriscopeLens", (0.3, 0.9, 1.0, 1), 4.0)
    lens.parent = tube
    return tube, lens


def scarf_kit(dog):
    kit = tm.Parts()
    neck = {"Neck1": 1.0}
    kit.blob((0.37, 0, 1.11), (0.13, 0.14, 0.05), K.CANDY, neck, rotation=(0, -35, 0))
    kit.limb((0.30, 0.1, 1.08), (0.2, 0.2, 0.88), 0.04, 0.025, K.CANDY, neck)
    kit.blob((0.2, 0.2, 0.87), (0.03, 0.03, 0.03), K.TRIM, neck)
    return kit.to_object("DogScarf", dog, fs.paint_material())


def muff_kit(dog):
    kit = tm.Parts()
    for side, _ in K.SIDES:
        kit.blob((0.665, 0.075 * side, 1.335), (0.035, 0.02, 0.035), K.ELF_GREEN, {"Head": 1.0})
    return kit.to_object("DogMuffs", dog, fs.paint_material())


def shiver(amount=1.0):
    """An `extra` for Dog: he is always cold."""
    def extra(pose, t):
        k = amount(t) if callable(amount) else amount
        add_turn(pose, "Body", roll=0.06 * k * math.sin(41 * t))
        add_turn(pose, "Head", roll=0.05 * k * math.sin(47 * t + 1))
        return pose
    return extra


def fruitcake(sets, x, y, z, size=1.0, turn=0.0):
    """The gift nobody wants: a dark loaf studded with red and green fruit, on a plate."""
    sets.stick((x, y, z), (x, y, z + 0.02 * size), 0.26 * size, 0.26 * size, K.TRIM, 16)
    sets.box((x, y, z + 0.1 * size), (0.36 * size, 0.2 * size, 0.16 * size), CAKE, turn, taper=(0.92, 0.88))
    sets.box((x, y, z + 0.185 * size), (0.3 * size, 0.15 * size, 0.014 * size), K.TRIM, turn)      # a stripe of icing
    rng = random.Random(8)
    c, s = math.cos(turn), math.sin(turn)
    for i in range(26):
        dx, dy, dz = rng.uniform(-0.15, 0.15) * size, rng.uniform(-0.07, 0.07) * size, 0.195 * size
        if i % 2:                                                                               # and on the sides
            dx, dy, dz = rng.uniform(-0.16, 0.16) * size, rng.choice((-0.098, 0.098)) * size, rng.uniform(0.05, 0.15) * size
        sets.ball((x + dx * c - dy * s, y + dx * s + dy * c, z + dz), (0.02 * size,) * 3, (K.CANDY, K.ELF_GREEN, K.GOLD)[i % 3])


# ============================================================== cold open ==
HOLE = V((5.0, -12.0, 0.0))         # where the bears come up for a look
GIFTS = [(14.7, 17.3, -15.3, -12.7), (-15.3, -12.7, -15.3, -12.7), (10.7, 13.3, -31.3, -28.7), (-11.3, -8.7, -31.3, -28.7)]


def shot_cold_open(shot):
    """Night at Klaus Industries. Something under the plaza takes a look around."""
    K.campus_set("night", tree_lit=False)
    for top in K.STACKS:
        shot.smoke(top, puffs=5, life=4.0, rise=5.0, size=2.2, drift=(1.2, 0.3, 0), colour=K.STEAM)
    crack, crack2, up1, duck, up2, down2, bear_up, bear_down = 5.5, 6.3, 7.2, 10.5, 14.6, 16.3, 16.8, 18.6

    # the loose paving slab, the hole under it and the cracks round it
    hole = fs.Set()
    hole.box(HOLE + V((0, 0, 0.04)), (1.26, 1.26, 0.02), (0.004, 0.005, 0.01, 1), 0.2)
    hole.build("Hole")

    def cracks(seed, reach):
        s = fs.Set()
        rng = random.Random(seed)
        for i in range(5):
            a = 2 * math.pi * i / 5 + rng.uniform(-0.3, 0.3) + seed
            p = HOLE + V((0.7 * math.cos(a), 0.7 * math.sin(a), 0.045))
            for _ in range(3):
                a += rng.uniform(-0.7, 0.7)
                step = rng.uniform(0.35, 0.7) * reach
                q = p + V((step * math.cos(a), step * math.sin(a), 0))
                s.box((p + q) / 2, (step + 0.02, 0.028, 0.012), (0.05, 0.07, 0.12, 1), a)
                p = q
        return s.build("Cracks")
    K.show(shot, cracks(1, 1.0), start=crack)
    K.show(shot, cracks(2.6, 1.5), start=crack2)

    scope, lens = make_periscope()

    def scope_z(t):                       # lens 1.0 above the origin: up means the lens clears the paving
        first = ramp(t, up1, up1 + 1.3) * (1 - ramp(t, duck, duck + 0.25))
        second = ramp(t, up2, up2 + 0.5) * (1 - ramp(t, down2, down2 + 0.3))
        return -1.3 + 0.82 * max(first, second)

    guard_path = Path([(0, -11.5, -9.4), (11.4, 3.9, -9.4), (13.8, 3.9, -9.4), (20.5, 13.0, -9.4)])

    def scope_turn(t):
        if t < duck + 0.3:
            return -2.2 + 1.9 * math.sin(1.7 * (t - up1 - 1.0)) * ramp(t, up1 + 1.0, up1 + 1.6)
        g = guard_path.at(t)
        return math.atan2(g.y - HOLE.y, g.x - HOLE.x)
    K.mover(shot, scope, lambda t: HOLE + V((0, 0, scope_z(t))), scope_turn)

    bear = K.make_bears(1)[0]
    size = bear.scale[0]
    facing = math.atan2(-2.0, 0.5)

    def bear_z(t):
        return -3.2 + (3.2 - 1.88) * ramp(t, bear_up, bear_up + 0.7) * (1 - ramp(t, bear_down, bear_down + 0.4))

    def bear_act(pose, t):
        add_turn(pose, "Head", yaw=0.5 * math.sin(2.6 * (t - bear_up)) * pulse(t, bear_up + 0.6, bear_down, 0.2))
        return pose
    shot.actor(bear, K.person(at=HOLE, heading=facing, extra=lambda pose, t: dict(bear_act(pose, t), at=HOLE + V((0, 0, bear_z(t)))),
                              talk=[(17.0, 17.6), (18.3, 18.9)]))

    slab_set = fs.Set()
    slab_set.box((0, 0, 0.035), (1.3, 1.3, 0.07), PAVING)
    slab_set.box((0, 0, 0.072), (1.1, 1.1, 0.006), (0.60, 0.66, 0.74, 1))
    slab = slab_set.build("LooseSlab")

    def slab_state(t):
        jolt = 0.05 * (pulse(t, crack, crack + 0.25, 0.1) + pulse(t, crack2, crack2 + 0.25, 0.1))
        z = max(0.05 + jolt, scope_z(t) + 1.15, bear_z(t) + 1.83 * size)
        wobble = 0.05 * math.sin(9 * t) * (pulse(t, up1, up1 + 1.5, 0.3) + pulse(t, bear_up, bear_up + 1.0, 0.3))
        return dict(at=HOLE + V((0, 0, z)), rot=(wobble, 0.6 * wobble, 0.2))
    animate(shot, slab, slab_state)

    # goggles catching the light
    lens_at = HOLE + V((0.26 * math.cos(facing) - 0.08 * math.sin(facing), 0.26 * math.sin(facing) + 0.08 * math.cos(facing), 0))
    star = K.glow_set(lambda g: [g.box((0, 0, 0), (0.3, 0.012, 0.03), PAPER), g.box((0, 0, 0), (0.03, 0.012, 0.3), PAPER),
                                 g.box((0, 0, 0), (0.12, 0.012, 0.12), PAPER, taper=(1, 1))], "Glint", (0.6, 1.0, 1.0, 1), 8.0)
    animate(shot, star, lambda t: dict(at=lens_at + V((0.02, -0.1, bear_z(t) + 1.675 * size)),
                                       rot=(0, 3.0 * (t - 17.5), facing + HALF),
                                       scale=0.55 * math.sin(math.pi * ramp(t, 17.5, 18.0)) if 17.5 < t < 18.0 else 0.0))

    # the night guard and his lantern
    guard = K.make_elves(1)[0]
    lamp_kit = tm.Parts()
    hand = {"Hand_R": 1.0}
    lamp_kit.blob((0, -0.80, 1.36), (0.07, 0.07, 0.085), (1.0, 0.85, 0.35, 1), hand)
    lamp_kit.blob((0, -0.80, 1.36), (0.08, 0.08, 0.02), K.GEAR, hand)
    lamp_kit.blob((0.07, -0.80, 1.36), (0.02, 0.085, 0.09), K.GEAR, hand)
    lamp_kit.blob((-0.07, -0.80, 1.36), (0.02, 0.085, 0.09), K.GEAR, hand)
    lamp_kit.to_object("Lantern", guard, fs.paint_material())
    glow = K.add_lamp((0.55, -0.3, 1.0), 45, (1.0, 0.8, 0.45))
    glow.parent = guard

    def lantern(pose, t):
        pose["UpperArm_R"] = (0.75 + 0.06 * math.sin(5 * t), 0.1, 1.2)
        pose["ForeArm_R"] = (0, 0.5, 0)
        scratch = pulse(t, 12.2, 13.5, 0.25)                           # "thought I heard something"
        pose["UpperArm_L"] = (1.5 * scratch, 0, -1.3 + 0.4 * scratch)
        pose["ForeArm_L"] = (0, -2.0 * scratch, 0)
        add_turn(pose, "Head", pitch=0.25 * pulse(t, 11.6, 12.6, 0.3), roll=0.2 * scratch)

    shot.actor(guard, K.person(guard_path, arms=lantern, talk=[(12.4, 13.3), (13.5, 13.9)],
                               look=lambda t: 1.3 * pulse(t, 11.5, 12.3, 0.3) - 0.5 * pulse(t, 12.5, 13.6, 0.3)))
    K.check_clear("guard", guard_path, K.CAMPUS_SOLIDS + GIFTS + [(HOLE.x - 0.65, HOLE.x + 0.65, HOLE.y - 0.65, HOLE.y + 0.65)], 0, 20)

    peek = K.add_lamp(HOLE + V((0.5, -1.3, 0.25)), 0.0, (0.75, 0.9, 1.0))         # just enough to see who is down there
    for frame, t in shot.frames():
        peek.data.energy = 14.0 * pulse(t, 16.7, 19.0, 0.2)
        peek.data.keyframe_insert("energy", frame=frame)

    def shake(t):
        k = pulse(t, 4.6, 6.6, 0.3)
        return V((0.03 * k * math.sin(57 * t), 0, 0.03 * k * math.sin(71 * t)))

    master = lambda t: V((-5 + 4 * ramp(t, 0, 5), -31.5 + 2.5 * ramp(t, 0, 5), 7.0 - 2.0 * ramp(t, 0, 5)))
    shot.camera(master, (2.5, 2, 4.2), lens=26)
    K.check_clear("camera", master, K.CAMPUS_SOLIDS, 0, 20)
    shot.cut(4.6, up1, lambda t: HOLE + V((-1.9, -3.3, 0.75)) + shake(t), HOLE + V((0, 0, 0.1)), lens=42)
    shot.cut(up1, 10.9, lambda t: HOLE + V((-2.2 + 0.4 * ramp(t, up1, 10.9), -2.9, 0.9)), HOLE + V((0, 0, 0.45)), lens=45)
    shot.cut(10.9, up2, (HOLE.x + 1.2, HOLE.y - 6.2, 1.3), (4.4, -10.6, 0.7), lens=36)
    shot.cut(up2, 16.6, (HOLE.x - 2.9, HOLE.y - 1.4, 0.85), lambda t: V((7.0, -10.9, 0.65)), lens=38)
    shot.cut(16.6, 19.0, lambda t: HOLE + V((0.5, -2.0 + 0.25 * ramp(t, 16.6, 19), 0.24)), HOLE + V((0, 0, 0.3)), lens=50)
    K.add_snow(shot, (-24, 26, -34, 16), 900, top=9.0)


def shot_title(shot):
    """The title, over a snowy night."""
    s = fs.Set()
    K.snow_ground(s, 24, (-40, 40, 4, 60), seed=6, colour=K.SNOW_SHADE)
    rng = random.Random(4)
    for _ in range(26):
        x, y = rng.uniform(-45, 45), rng.uniform(16, 60)
        K.add_tree(s, x, y, rng.uniform(3, 7))
    for i in range(9):
        w = rng.uniform(30, 55)
        s.box((-140 + 35 * i, 150, 0), (w, w, rng.uniform(30, 60)), K.SNOW_SHADE, 0.3 * i, taper=(0.15, 0.15))
    s.ball((1.3, -4.6, 0.0), (1.3, 1.0, 0.25), K.SNOW)
    s.build("TitleSnow")
    K.polar_light("night")
    K.aurora(stars=120)
    scope, lens = make_periscope()
    spot = V((1.3, -4.6, 0.0))
    K.mover(shot, scope, lambda t: spot + V((0, 0, -1.35 + 1.05 * ramp(t, 3.9, 4.5))),
            lambda t: -HALF + 0.9 * math.sin(4.0 * (t - 4.5)) * ramp(t, 4.5, 4.9))
    shot.camera(lambda t: V((0, -10 + 0.6 * ramp(t, 0, 6), 1.3)), (0, 0, 2.2), lens=35)
    shot.caption("SECRET AGENT TURKEY 3", 0.4, 7, y=0.30, size=0.105, colour=YELLOW, keep=True)
    shot.caption("UNDERCOVER", 1.2, 7, y=0.08, x=-0.08, size=0.23, colour=RED, keep=True)
    shot.caption("ON ICE", 2.0, 7, y=-0.16, x=0.2, size=0.25, colour=CYAN, keep=True)
    shot.caption(f"a film by {f1.DIRECTOR}", 3.2, 7, y=-0.4, x=-0.45, size=0.055, colour=PAPER, keep=True)
    K.add_snow(shot, (-9, 9, -6, 14), 420, top=7.0)


# ============================================================= South Pole ==
DRIFT = V((0, 0, 0))                # where Dog lands
IGLOO = V((14, 12, 0))              # the branch office; its entrance tunnel faces south (-Y)
IGLOO_R = 5.5
POND = V((13, -1.2, 0))             # the frozen pond in front of it
POND_R = 4.2
POLE = V((-4.5, 4.5, 0))            # the actual South Pole
RACK = V((20.5, 2.5, 0))            # fish drying on a line
POLE_SOLIDS = [(8.5, 19.5, 6.5, 17.5), (12.7, 15.3, 4.6, 6.5), (-4.9, -4.1, 4.1, 4.9), (19.2, 21.8, 2.2, 2.8),
               (-7.4, -6.2, 0.3, 1.7), (6.8, 8.2, 7.2, 8.8)]


def south_pole_set(drift=True):
    """Antarctica in sunshine: the Pole itself, the igloo of the South Pole Branch Office, a frozen pond, ice all round."""
    s = fs.Set()
    rng = random.Random(11)

    def clear(x, y):
        return not (-9 < x < 23 and -9 < y < 19)
    K.snow_ground(s, 60, (-60, 70, -30, 70), keep=clear, seed=5)
    if drift:
        s.ball(DRIFT, (1.5, 1.3, 0.8), K.SNOW)
        s.ball(DRIFT + V((-1.0, 0.7, 0)), (1.1, 0.9, 0.45), K.SNOW)
    for x, y, w in ((-7.5, -3.5, 1.6), (5.5, 6.5, 2.2), (-2.5, 9.5, 2.6), (21.5, -5.0, 2.0), (3.0, -7.4, 1.5)):
        s.ball((x, y, 0), (w, w * 0.8, 0.3), K.SNOW)
    # the pond, with a swept rim
    s.stick(POND + V((0, 0, 0.0)), POND + V((0, 0, 0.03)), POND_R + 0.35, POND_R + 0.35, K.SNOW_SHADE, 36)
    s.stick(POND + V((0, 0, 0.03)), POND + V((0, 0, 0.045)), POND_R, POND_R, K.ICE, 36)
    for i in range(9):
        a = rng.uniform(0, 6.28)
        r = rng.uniform(0.4, POND_R - 0.9)
        s.box(POND + V((r * math.cos(a), r * math.sin(a), 0.048)), (rng.uniform(0.6, 1.4), 0.03, 0.004), (0.85, 0.93, 1.0, 1), rng.uniform(0, 3))
    # the igloo: a snow dome dressed with courses of ice blocks
    R = IGLOO_R
    s.ball(IGLOO, (R - 0.25, R - 0.25, R - 0.25), K.SNOW)
    for tier in range(8):
        e0, e1 = tier * 0.185, (tier + 1) * 0.185
        r, z0, z1 = R * math.cos((e0 + e1) / 2), R * math.sin(e0), R * math.sin(e1)
        count = max(6, int(2 * math.pi * r / 1.5))
        for i in range(count):
            a = 2 * math.pi * (i + 0.5 * (tier % 2)) / count
            shade = (K.SNOW, K.SNOW_SHADE, (0.80, 0.88, 0.97, 1))[(i + tier) % 3]
            s.box(IGLOO + V((r * math.cos(a), r * math.sin(a), (z0 + z1) / 2)), (0.7, 2 * math.pi * r / count * 0.94, (z1 - z0) * 0.94), shade, a)
    s.ball(IGLOO + V((0, 0, R - 0.25)), (1.5, 1.5, 0.45), K.SNOW)
    ex, ey = IGLOO.x, IGLOO.y - R                                                # the entrance tunnel
    for side in (-1, 1):
        s.box((ex + 1.05 * side, ey - 0.45, 0.9), (0.5, 2.3, 1.8), K.SNOW_SHADE)
        s.box((ex + 1.05 * side, ey - 1.62, 0.9), (0.56, 0.12, 1.86), K.ICE)
    s.box((ex, ey - 0.45, 2.0), (2.7, 2.4, 0.45), K.SNOW)
    s.ball((ex, ey - 0.45, 2.2), (1.3, 1.2, 0.35), K.SNOW)
    s.box((ex, ey + 0.35, 0.85), (1.6, 0.12, 1.7), K.PLANK)                       # the door, shut against the cold
    for z in (0.35, 1.3):
        s.box((ex, ey + 0.28, z), (1.5, 0.04, 0.1), K.METAL_DARK)
    s.ball((ex + 0.55, ey + 0.26, 0.85), (0.06, 0.06, 0.06), K.GOLD)
    s.box((ex, ey - 1.3, 0.02), (1.3, 0.8, 0.04), K.CANDY)                         # doormat
    s.box((ex, ey - 1.66, 2.55), (2.9, 0.1, 0.62), K.STEEL_DARK)                   # sign board
    s.stick(IGLOO + V((2.2, -1.0, R - 0.6)), IGLOO + V((2.2, -1.0, R + 1.2)), 0.06, 0.05, K.STEEL)    # dish
    s.ball(IGLOO + V((2.2, -1.25, R + 1.3)), (0.75, 0.22, 0.75), K.TRIM)
    s.stick(IGLOO + V((2.2, -1.3, R + 1.3)), IGLOO + V((2.2, -1.9, R + 1.5)), 0.03, 0.02, K.STEEL_DARK)
    s.stick(IGLOO + V((-1.8, 0.5, R - 0.5)), IGLOO + V((-1.8, 0.5, R + 3.4)), 0.05, 0.03, K.STEEL_DARK)   # aerial
    for z in (1.0, 1.8, 2.6):
        s.stick(IGLOO + V((-2.3, 0.5, R + z)), IGLOO + V((-1.3, 0.5, R + z)), 0.02, 0.02, K.STEEL_DARK)
    s.stick(IGLOO + V((-4.0, -4.6, 0)), IGLOO + V((-4.0, -4.6, 4.2)), 0.05, 0.04, K.TRIM)     # flag
    s.box(IGLOO + V((-3.3, -4.6, 3.8)), (1.3, 0.04, 0.8), (0.1, 0.25, 0.6, 1))
    s.ball(IGLOO + V((-3.3, -4.64, 3.8)), (0.22, 0.03, 0.3), PAPER)
    for dx in (-3.6, 3.4):                                                         # round windows
        s.stick((ex + dx, ey + 1.05, 1.5), (ex + dx, ey + 0.75, 1.5), 0.48, 0.48, K.ICE_DEEP, 14)
    s.box((ex - 2.4, ey - 1.9, 0.55), (0.12, 0.12, 1.1), K.PLANK)                  # mailbox
    s.box((ex - 2.4, ey - 1.9, 1.2), (0.36, 0.55, 0.3), K.CANDY)
    # the Pole itself: striped, with a mirror ball, and a signpost
    s.stick(POLE, POLE + V((0, 0, 2.3)), 0.11, 0.11, K.TRIM, 12)
    for i in range(6):
        s.stick(POLE + V((0, 0, 0.1 + 0.38 * i)), POLE + V((0, 0, 0.29 + 0.38 * i)), 0.115, 0.115, K.CANDY, 12)
    s.ball(POLE + V((0, 0, 2.52)), (0.26, 0.26, 0.26), (0.75, 0.82, 0.9, 1))
    s.box(POLE + V((1.7, 0, 1.1)), (0.1, 0.1, 2.2), K.PLANK)
    s.box(POLE + V((1.7, -0.08, 1.85)), (2.3, 0.06, 0.62), PAPER)
    s.box(POLE + V((1.9, -0.08, 1.2)), (1.9, 0.06, 0.4), PAPER, taper=(1, 1))
    for i in range(8):                                                             # the flags of nobody in particular
        a = 2 * math.pi * i / 8 + 0.3
        p = POLE + V((3.4 * math.cos(a), 3.4 * math.sin(a), 0))
        if a % (2 * math.pi) > 3.6 and a % (2 * math.pi) < 5.6:
            continue
        s.stick(p, p + V((0, 0, 1.5)), 0.025, 0.02, K.STEEL)
        s.box(p + V((0.22, 0, 1.33)), (0.42, 0.03, 0.28), (K.CANDY, (0.1, 0.3, 0.7, 1), K.GOLD, K.ELF_GREEN)[i % 4])
    # the fish rack, a sled with crates, a snowman with a bow tie
    for dx in (-1.2, 1.2):
        s.stick(RACK + V((dx, 0, 0)), RACK + V((dx, 0, 1.7)), 0.05, 0.04, K.PLANK)
    s.stick(RACK + V((-1.2, 0, 1.6)), RACK + V((1.2, 0, 1.6)), 0.015, 0.015, K.GEAR)
    for i in range(6):
        fx = -0.95 + 0.38 * i
        s.ball(RACK + V((fx, 0, 1.36)), (0.06, 0.03, 0.2), (0.55, 0.65, 0.75, 1))
        s.ball(RACK + V((fx, 0, 1.13)), (0.07, 0.02, 0.06), (0.45, 0.55, 0.65, 1))
    sled = V((7.5, 8.0, 0))
    for side in (-1, 1):
        s.box(sled + V((0, 0.5 * side, 0.06)), (1.9, 0.08, 0.08), K.PLANK)
        s.box(sled + V((1.0, 0.5 * side, 0.14)), (0.3, 0.08, 0.08), K.PLANK, taper=(0.5, 1))
    s.box(sled + V((0, 0, 0.16)), (1.6, 1.1, 0.06), K.PLANK)
    s.box(sled + V((-0.3, 0, 0.5)), (0.8, 0.8, 0.62), f1.CRATE, 0.1)
    s.box(sled + V((-0.3, 0, 0.5)), (0.82, 0.14, 0.64), K.STEEL_DARK, 0.1)
    s.box(sled + V((0.45, 0.1, 0.36)), (0.5, 0.5, 0.36), K.ELF_GREEN, -0.2)
    man = V((-6.8, 1.0, 0))
    for z, r in ((0.4, 0.5), (1.05, 0.36), (1.55, 0.25)):
        s.ball(man + V((0, 0, z)), (r, r, r), K.SNOW)
    s.stick(man + V((0, -0.22, 1.55)), man + V((0, -0.5, 1.52)), 0.04, 0.008, (0.95, 0.5, 0.1, 1))
    for dx in (-0.09, 0.09):
        s.ball(man + V((dx, -0.22, 1.63)), (0.03, 0.03, 0.03), INK)
        s.ball(man + V((dx * 0.9, -0.34, 1.3)), (0.07, 0.03, 0.05), K.CANDY)
    # seracs in the middle distance, mountains on every horizon
    for _ in range(46):
        a, r = rng.uniform(0, 2 * math.pi), rng.uniform(30, 75)
        x, y = 6 + r * math.cos(a), 4 + r * math.sin(a)
        w, h = rng.uniform(2, 7), rng.uniform(2, 10)
        s.box((x, y, h / 2 - 0.2), (w, w * rng.uniform(0.6, 1.0), h), (K.ICE, K.SNOW_SHADE, (0.75, 0.87, 0.97, 1))[rng.randrange(3)],
              rng.uniform(0, 1.5), taper=(rng.uniform(0.3, 0.7), rng.uniform(0.3, 0.7)))
    for i in range(20):
        a = 2 * math.pi * i / 20 + 0.1
        w = rng.uniform(45, 80)
        s.box((185 * math.cos(a), 185 * math.sin(a), 0), (w, w, rng.uniform(35, 80)), (K.SNOW_SHADE, (0.80, 0.86, 0.96, 1))[i % 2], a, taper=(0.15, 0.15))
    s.build("SouthPole")
    K.glow_set(lambda g: [g.stick((ex + dx, ey + 0.74, 1.5), (ex + dx, ey + 0.70, 1.5), 0.4, 0.4, PAPER, 14) for dx in (-3.6, 3.4)],
               "IglooWindows", (1.0, 0.8, 0.4, 1), 1.5)
    white = fs.flat_material("Sign_White", fs.WHITE)
    ink = fs.flat_material("Sign_Ink", INK)
    fs.add_text("S.P.B.O.", (ex, ey - 1.73, 2.62), 0.34, white)
    fs.add_text("South Pole Branch Office", (ex, ey - 1.73, 2.36), 0.15, white)
    fs.add_text("SOUTH POLE", POLE + V((1.7, -0.13, 1.85)), 0.3, ink)
    fs.add_text("<  you are here", POLE + V((1.9, -0.13, 1.2)), 0.19, ink)
    soft_day()


def calm_world():
    """Drop any animation an earlier shot left on the sky (the world outlives clear_everything)."""
    world = bpy.context.scene.world
    if world and world.node_tree:
        world.node_tree.animation_data_clear()


def soft_day():
    """Polar daylight turned down a little, so that sunlit snow keeps its shape instead of burning out."""
    sun = K.polar_light("day")
    sun.data.energy = 2.5
    bpy.context.scene.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.68
    return sun


def make_parachute():
    """Canopy and lines; the origin is the harness, the canopy 3 m above it."""
    s = fs.Set()
    for z0, z1, r0, r1, colour in ((2.9, 3.45, 1.55, 1.3, K.CANDY), (3.45, 3.8, 1.3, 0.8, K.TRIM), (3.8, 3.95, 0.8, 0.1, K.CANDY)):
        s.stick((0, 0, z0), (0, 0, z1), r0, r1, colour, 16)
    for i in range(8):
        a = 2 * math.pi * i / 8
        s.stick((0, 0, 0), (1.5 * math.cos(a), 1.5 * math.sin(a), 2.92), 0.012, 0.012, K.GEAR, 4)
    canopy = s.build("Parachute")
    h = fs.Set()                                                # the same silk, in a heap on the snow
    for x, y, w, d, z, colour in ((0, 0, 1.15, 0.9, 0.16, K.CANDY), (0.5, 0.3, 0.7, 0.55, 0.2, K.TRIM), (-0.55, -0.25, 0.65, 0.6, 0.21, K.TRIM),
                                  (0.1, -0.5, 0.6, 0.45, 0.24, K.CANDY), (-0.2, 0.55, 0.55, 0.4, 0.22, K.CANDY), (0.75, -0.3, 0.4, 0.4, 0.15, K.CANDY)):
        h.ball((x, y, 0.02), (w, d, z), colour)
    return canopy, h.build("ParachuteHeap")


def shot_drop_in(shot):
    """The South Pole. Dog arrives the hard way; Tuxedo is already there."""
    south_pole_set()
    land, out, meet, go = 5.4, 8.2, 12.4, 17.6
    spot = V((1.9, -1.0, 0))                                    # where Dog ends up standing
    tux_spot = V((0.5, -1.8, 0))
    dog = K.make_dog(winter=False)
    route = Path([(0, -4.5, 1.6, 17.5), (4.2, -0.7, 0.25, 4.6), (land, 0, 0, 1.1), (out, 0, 0, 1.1), (out + 0.3, 0.9, -0.5, 1.5),
                  (out + 0.6, spot.x, spot.y, 0), (go + 1.5, spot.x, spot.y, 0), (22.6, 5.9, 1.4, 0)], facing=-0.4)
    stand = -HALF + 0.3

    def dog_act(pose, t):
        if t < land:                                             # hanging in the harness, pedalling
            pose["heading"] = -0.4
            pose["roll"] = 0.14 * math.sin(2.1 * t)
            pose["lift"] = pose.get("lift", 0) + 0.25
        elif t < out + 0.6:
            stuck = pulse(t, land, out, 0.15)
            pose["heading"] = -0.4 + (stand + 0.4) * ramp(t, out, out + 0.6)
            pose["tail_fold"] = stuck
            for i, (side, s) in enumerate(K.SIDES):
                add_turn(pose, f"Thigh_{s}", pitch=0.75 * stuck * math.sin(13 * t + 3.1 * i))
                add_turn(pose, f"Shank_{s}", pitch=-0.5 * stuck * abs(math.sin(13 * t + 3.1 * i)))
        else:
            k = ramp(t, go + 1.4, go + 2.0)
            pose["heading"] = stand + K.wrap_angle(route.heading(t) - stand) * k
            shake = pulse(t, out + 0.7, out + 1.6, 0.15)          # shakes the snow off like a wet dog
            add_turn(pose, "Body", roll=0.3 * shake * math.sin(30 * t))
            add_turn(pose, "Head", yaw=0.5 * shake * math.sin(26 * t))
            shiver(lambda t: ramp(t, out + 1.6, out + 2.0))(pose, t)
            add_turn(pose, "Head", yaw=0.9 * pulse(t, 11.2, 11.7, 0.15) - 0.9 * pulse(t, 11.8, 12.3, 0.15))    # nobody here?
        return pose

    shot.actor(dog, K.turkey_actor(route, extra=dog_act, seed=0.3, startle=13.0,
                                   talk=[(2.4, 4.0), (6.0, 7.4), (9.4, 11.0), (15.4, 16.6), (19.6, 20.6)],
                                   worry=lambda t: 0.9 - 0.5 * ramp(t, out + 1, 11) + 0.5 * pulse(t, 13, 15) - 0.6 * ramp(t, 15.4, 16),
                                   lids=lambda t: -0.5 * (1 - ramp(t, land, land + 0.2)) + 0.5 * pulse(t, 17.0, 18.4, 0.3),
                                   glance=lambda t: math.sin(3 * t) * (t < land),
                                   look=lambda t: -1.3 * pulse(t, 12.9, 17.8, 0.2)))
    tilt(shot, dog, lambda t: 2.9 * ramp(t, 4.4, land) + (2 * math.pi - 2.9) * ramp(t, out, out + 0.5))
    shot.poof(DRIFT + V((0, 0, 0.6)), land, count=10, size=0.55, reach=1.5, colour=K.SNOW, life=0.9)
    shot.poof(DRIFT + V((0.6, -0.4, 0.6)), out, count=10, size=0.5, reach=1.4, colour=K.SNOW, life=0.9)
    K.check_clear("dog", route, POLE_SOLIDS, out + 0.6, 22)

    # the parachute: flies, flops, and is then dragged about for the rest of the scene
    chute, heap = make_parachute()
    flop = land + 1.3
    rest = V((-1.3, -3.9, 0))
    drag = lambda t: rest + (route.at(max(t - 0.5, 0)) - spot if t > go + 1.5 else V((0, 0, 0)))

    def chute_state(t):
        k = ramp(t, land - 0.2, flop)
        if t < land - 0.2:
            at = route.at(t) + V((0, 0, 0.75))
        else:
            at = (route.at(land - 0.2) + V((0, 0, 0.75))).lerp(rest + V((0, 0, -0.5)), k)
        return dict(at=at, rot=(0.12 * math.sin(2.1 * t) * (1 - k), -0.35 * math.sin(math.pi * k), 0),
                    scale=(1, 1, 1 - 0.8 * k) if t < flop else 0.0)
    animate(shot, chute, chute_state)
    animate(shot, heap, lambda t: dict(at=drag(t), rot=(0, 0, 0.4), scale=1.0 if t >= flop else 0.0))
    back = lambda t: (DRIFT + V((0.1, -0.3, 0.78)) if t < out + 0.3 else route.at(t) + V((-0.1, 0, 0.5)))
    rope(shot, lambda t: back(t) if t > flop else drag(t) + V((0, 0, 0.15)), lambda t: drag(t) + V((0.3, 0.2, 0.15)), 0.008, K.GEAR_GREY)

    # Tuxedo: not there, then there
    tux = K.make_tuxedo()
    tux_route = Path([(0, tux_spot.x, tux_spot.y), (go, tux_spot.x, tux_spot.y), (go + 0.9, 2.0, -2.3), (22.6, 8.4, 1.1)], facing=-HALF + 0.55)

    def tux_arms(pose, t):
        k = pulse(t, 13.6, 14.6, 0.2)                              # a crisp salute
        if k:
            pose["UpperArm_R"] = (0.3 * k, 0, 1.25 - 1.6 * k)
            pose["ForeArm_R"] = (0, 1.9 * k, 0)
        add_turn(pose, "Head", pitch=-0.12 * pulse(t, 16.8, 17.5, 0.15))
    shot.actor(tux, K.person(tux_route, arms=tux_arms, waddle=0.2, talk=[(13.6, 14.4), (14.7, 15.2), (16.8, 17.4), (20.8, 21.4)],
                             look=lambda t: 0.5 * pulse(t, 12.4, go, 0.2)))
    K.show(shot, [tux] + list(tux.children), start=11.3)
    K.check_clear("tuxedo", tux_route, POLE_SOLIDS + [(spot.x - 0.3, spot.x + 0.3, spot.y - 0.3, spot.y + 0.3)], go, 22, radius=0.3)
    shot.label("DOG", lambda t: route.at(t), out + 0.9, 11.0, size=0.24, arrow=0.2, rise=1.4, character=True)
    shot.label("TUXEDO", tux_spot, 12.7, go, size=0.24, arrow=0.2, rise=1.4, character=True)

    # the staff come out to watch
    staff = K.make_penguins(4)
    spots = [(12.3, 4.2, 0), (15.7, 4.0, 0), (19.8, 1.4, 0), (-3.4, 2.4, 0)]
    stroll = Path([(0, *spots[0][:2]), (6.0, *spots[0][:2]), (10.5, 5.6, 3.6), (30, 5.6, 3.6)], facing=math.atan2(-4.2, -12.3))
    for i, (bird, place) in enumerate(zip(staff, spots)):
        base = math.atan2(DRIFT.y - place[1], DRIFT.x - place[0])

        def watch(pose, t, i=i, place=place):
            d = route.at(t) - V(place)
            add_turn(pose, "Head", pitch=0.75 * math.atan2(d.z, d.xy.length) + 0.1 * math.sin(2 * t + i))
            pose["lift"] = pose.get("lift", 0) + 0.12 * math.sin(math.pi * ramp(t, land + 0.1 * i, land + 0.35 + 0.1 * i))   # the thump
            flap = pulse(t, land + 0.3, land + 2.5, 0.2) * (0.5 + 0.5 * math.sin(12 * t + i))                     # polite applause
            pose["UpperArm_L"] = (0.5 * flap, 0, -1.3 + 0.5 * flap)
            pose["UpperArm_R"] = (0.5 * flap, 0, 1.25 - 0.5 * flap)
            return pose
        if i == 0:
            shot.actor(bird, K.person(stroll, extra=watch, waddle=0.2, look=lambda t: 0.3 * math.sin(0.8 * t)))
        else:
            shot.actor(bird, K.person(at=place, heading=base, extra=watch, look=lambda t, i=i: 0.25 * math.sin(0.7 * t + i)))
    K.check_clear("staff", stroll, POLE_SOLIDS, 0, 22, radius=0.3)

    shot.camera(lambda t: V((3.0 - 0.8 * ramp(t, 0, 5.4), -10.5, 1.7)), (3.5, 3.0, 2.6), lens=28)
    shot.cut(1.7, 4.3, (3.6, -7.5, 1.0), lambda t: route.at(t) + V((0, 0, 1.9)), lens=35)
    shot.cut(land, out - 0.2, lambda t: V((2.5, -3.7 + 0.3 * ramp(t, land, out), 1.75)), (0.0, 0, 0.95), lens=45)
    shot.cut(out - 0.2, 11.0, (3.3, -5.1, 0.9), (1.4, -0.7, 0.7), lens=40)
    shot.cut(11.0, meet, (3.0, -3.6, 0.85), spot + V((0, 0, 0.88)), lens=62)
    shot.cut(meet, go, lambda t: V((1.75, -5.9 + 0.4 * ramp(t, meet, go), 0.85)), (1.2, -1.4, 0.7), lens=42)
    shot.cut(13.5, 15.3, (1.2, -4.1, 0.8), tux_spot + V((0, 0, 0.82)), lens=65)
    walk_cam = lambda t: V((4.6 + 2.2 * ramp(t, go, 22), -7.0, 1.25))
    shot.cut(go, 22.1, walk_cam, lambda t: (route.at(t) + tux_route.at(t)) / 2 + V((0.4, 0, 0.65)), lens=35)
    K.check_clear("camera", walk_cam, POLE_SOLIDS, go, 22)
    K.add_snow(shot, (-10, 16, -9, 12), 380, top=8.0, glow=False)


# ============================================================== igloo HQ ==
HQ_R, HQ_H = 8.5, 8.5               # the office: a round ice cave
SCREEN_Y = 5.9
DESKS = [(-2.9, 0.2), (-3.3, -2.4), (2.9, 0.2), (3.3, -2.4)]
RADIO = V((3.5, 4.3, 0))
HQ_SOLIDS = [(x - 0.45, x + 0.45, y - 0.85, y + 0.85) for x, y in DESKS] + [(2.7, 4.3, 3.9, 4.7), (-3.4, 3.4, 5.7, 6.3),
                                                                          (-6.9, -5.9, 3.0, 4.2), (6.0, 6.8, -3.9, -3.1)]


def keys(t, table):
    """Straight-line interpolation through [(time, value), ...]."""
    if t <= table[0][0]:
        return table[0][1]
    for (t0, a), (t1, b) in zip(table, table[1:]):
        if t <= t1:
            return a + (b - a) * (t - t0) / max(t1 - t0, 1e-6)
    return table[-1][1]


def map_point(k):
    """The route on the wall map, from the South Pole (k=0) to the North Pole (k=1)."""
    return V((-0.05 - 0.5 * math.sin(math.pi * k), SCREEN_Y - 0.1, 1.72 + 2.5 * k))


def igloo_office():
    """Inside the South Pole Branch Office: ice-block dome, wall map, desks, the listening post."""
    s = fs.Set()
    R, H = HQ_R, HQ_H
    s.ball((0, 0, 0), (R + 0.5, R + 0.5, H + 0.5), K.ICE_DEEP)                       # the shell behind the blocks
    s.stick((0, 0, -0.1), (0, 0, 0.0), R + 0.4, R + 0.4, (0.50, 0.66, 0.84, 1), 40)   # polished ice floor
    for i in range(-4, 5):
        s.box((i * 1.8, 0, 0.004), (0.04, 2 * R, 0.008), (0.36, 0.52, 0.72, 1))
        s.box((0, i * 1.8, 0.004), (2 * R, 0.04, 0.008), (0.36, 0.52, 0.72, 1))
    s.stick((0, 1.6, 0.008), (0, 1.6, 0.02), 1.5, 1.5, K.CANDY, 30)                 # the good rug
    s.stick((0, 1.6, 0.02), (0, 1.6, 0.026), 1.25, 1.25, (0.1, 0.25, 0.6, 1), 30)
    s.stick((0, 1.6, 0.026), (0, 1.6, 0.032), 0.45, 0.45, K.TRIM, 20)
    for tier in range(9):
        e0, e1 = tier * 0.165, (tier + 1) * 0.165
        r, z0, z1 = R * math.cos((e0 + e1) / 2), H * math.sin(e0), H * math.sin(e1)
        count = max(6, int(2 * math.pi * r / 1.7))
        for i in range(count):
            a = 2 * math.pi * (i + 0.5 * (tier % 2)) / count
            shade = (K.ICE, (0.70, 0.86, 0.98, 1), (0.62, 0.80, 0.95, 1), K.SNOW_SHADE)[(i * 3 + tier) % 4]
            s.box((r * math.cos(a), r * math.sin(a), (z0 + z1) / 2), (0.6, 2 * math.pi * r / count * 0.95, (z1 - z0) * 0.95), shade, a)
    rng = random.Random(21)
    for _ in range(46):                                                               # icicles
        a, r = rng.uniform(0, 2 * math.pi), rng.uniform(1.5, 7.2)
        top = H * math.sqrt(1 - (r / R) ** 2) - 0.25
        s.stick((r * math.cos(a), r * math.sin(a), top), (r * math.cos(a), r * math.sin(a), top - rng.uniform(0.4, 1.1)), 0.09, 0.005, (0.80, 0.92, 1.0, 1), 6)
    # the wall map
    s.box((0, SCREEN_Y + 0.1, 3.0), (6.7, 0.24, 3.5), K.STEEL_DARK)
    for x in (-3.0, 3.0):
        s.box((x, SCREEN_Y + 0.1, 0.62), (0.3, 0.3, 1.25), K.STEEL)
    s.box((0, SCREEN_Y - 0.08, 1.1), (6.9, 0.3, 0.12), K.STEEL)
    s.box((0, SCREEN_Y - 0.05, 4.98), (5.2, 0.12, 0.5), K.STEEL_DARK)
    # the listening post
    s.box(RADIO + V((0, 0, 0.3)), (1.6, 0.8, 0.6), K.ICE, taper=(0.94, 0.9))
    s.box(RADIO + V((0, 0, 0.62)), (1.66, 0.86, 0.05), (0.80, 0.90, 0.98, 1))
    s.box(RADIO + V((0, 0.05, 0.87)), (0.9, 0.4, 0.45), K.STEEL_DARK)
    s.box(RADIO + V((0, -0.16, 0.87)), (0.84, 0.03, 0.39), K.GEAR_GREY)
    s.stick(RADIO + V((0.27, -0.16, 0.87)), RADIO + V((0.27, -0.19, 0.87)), 0.13, 0.13, K.GEAR, 14)      # speaker
    for dx in (-0.32, -0.2, -0.08):
        s.stick(RADIO + V((dx, -0.17, 0.76)), RADIO + V((dx, -0.2, 0.76)), 0.035, 0.035, K.TRIM, 8)   # dials
    s.stick(RADIO + V((-0.36, 0.1, 1.09)), RADIO + V((-0.5, 0.1, 1.9)), 0.012, 0.006, K.STEEL)        # aerial
    s.box(RADIO + V((-0.55, -0.1, 0.72)), (0.22, 0.3, 0.14), K.GEAR)                                  # headphones
    for dx in (-0.63, -0.47):
        s.ball(RADIO + V((dx, -0.1, 0.78)), (0.07, 0.09, 0.09), K.CANDY)
    s.stick(RADIO + V((0.62, 0.0, 0.65)), RADIO + V((0.62, 0.0, 0.84)), 0.07, 0.06, K.TRIM, 10)      # mug
    # desks with laptops, mugs and paper
    for i, (x, y) in enumerate(DESKS):
        side = 1 if x > 0 else -1
        s.box((x, y, 0.22), (0.8, 1.6, 0.44), K.ICE, taper=(0.9, 0.95))
        s.box((x, y, 0.46), (0.86, 1.66, 0.04), (0.80, 0.90, 0.98, 1))
        s.box((x + 0.05 * side, y, 0.495), (0.3, 0.44, 0.02), K.GEAR_GREY)
        s.box((x - 0.12 * side, y, 0.63), (0.03, 0.44, 0.28), K.GEAR_GREY)
        s.box((x, y + 0.55, 0.49), (0.3, 0.22, 0.02 + 0.02 * i), PAPER, 0.3 * i)
        s.stick((x, y - 0.55, 0.48), (x, y - 0.55, 0.6), 0.05, 0.045, (K.CANDY, K.TRIM, K.GOLD, K.ELF_GREEN)[i], 8)
        s.ball((x - 0.14 * side, y, 0.66), (0.012, 0.07, 0.035), (0.95, 0.55, 0.1, 1))              # a fish, where the fruit would be
    # filing cabinets, the ice dispenser, a coat stand with spare fedoras, the door
    for k in range(2):
        s.box((-6.4, 3.3 + 0.62 * k, 0.75), (0.7, 0.58, 1.5), K.STEEL, 0.25)
        for z in (0.35, 0.8, 1.25):
            s.box((-6.07, 3.38 + 0.62 * k, z), (0.04, 0.3, 0.06), K.STEEL_DARK, 0.25)
    s.box((6.4, -3.5, 0.5), (0.6, 0.6, 1.0), K.TRIM)
    s.stick((6.4, -3.5, 1.0), (6.4, -3.5, 1.55), 0.24, 0.2, (0.7, 0.9, 1.0, 1), 12)
    s.stick((-5.6, -4.6, 0), (-5.6, -4.6, 1.5), 0.04, 0.03, K.PLANK)
    for a, z in ((0.3, 1.35), (2.4, 1.2), (4.5, 1.42)):
        tip = V((-5.6 + 0.3 * math.cos(a), -4.6 + 0.3 * math.sin(a), z))
        s.stick((-5.6, -4.6, z - 0.1), tip, 0.02, 0.02, K.PLANK)
        s.ball(tip + V((0, 0, 0.03)), (0.16, 0.16, 0.012), (0.20, 0.22, 0.26, 1))
        s.ball(tip + V((0, 0, 0.07)), (0.09, 0.09, 0.055), (0.20, 0.22, 0.26, 1))
    s.box((0, -8.05, 1.0), (1.9, 0.5, 2.0), K.SNOW_SHADE)
    s.box((0, -7.78, 0.9), (1.4, 0.1, 1.8), K.PLANK)
    s.box((-4.6, 5.55, 1.5), (1.7, 0.08, 1.1), K.PLANK, 0.55)                          # noticeboard
    s.box((-4.57, 5.5, 1.5), (1.5, 0.08, 0.9), PAPER, 0.55)
    for x in (-3.0, 3.0, 0.0):                                                         # lamp cords
        y = -3.5 if x == 0 else 1.5
        top = H * math.sqrt(1 - (x * x + y * y) / R ** 2)
        s.stick((x, y, 4.1), (x, y, top), 0.012, 0.012, K.GEAR)
        s.stick((x, y, 4.1), (x, y, 4.35), 0.3, 0.06, K.STEEL_DARK, 12)
    s.build("IglooOffice")
    K.polar_light("cave")
    K.glow_set(lambda g: g.box((0, SCREEN_Y - 0.03, 3.0), (6.4, 0.04, 3.2), PAPER), "MapSea", (0.03, 0.10, 0.28, 1), 1.0)

    def land(g):
        for x, z, w, h in ((-1.9, 3.75, 1.3, 0.75), (-2.3, 3.2, 0.6, 0.5), (-1.45, 2.55, 0.5, 0.95), (-1.3, 3.15, 0.3, 0.3),
                           (0.55, 3.85, 0.8, 0.45), (0.65, 2.75, 0.75, 1.0), (0.5, 3.35, 0.5, 0.3), (1.9, 3.7, 1.5, 0.8),
                           (2.3, 3.1, 0.6, 0.5), (2.45, 2.2, 0.6, 0.35)):
            g.box((x, SCREEN_Y - 0.06, z), (w, 0.03, h), PAPER)
    K.glow_set(land, "MapLand", (0.15, 0.75, 0.4, 1), 1.0)
    K.glow_set(lambda g: [g.box((0, SCREEN_Y - 0.06, 1.62), (6.0, 0.03, 0.3), PAPER), g.box((0, SCREEN_Y - 0.06, 4.35), (2.2, 0.03, 0.24), PAPER),
                          g.box((-2.2, SCREEN_Y - 0.06, 4.3), (0.8, 0.03, 0.14), PAPER)], "MapIce", (0.85, 0.95, 1.0, 1), 1.0)
    K.glow_set(lambda g: [g.box((x - 0.11 * (1 if x > 0 else -1), y, 0.63), (0.012, 0.4, 0.24), PAPER) for x, y in DESKS],
               "Laptops", (0.5, 0.8, 1.0, 1), 1.6)
    K.glow_set(lambda g: [g.ball((x, y, 4.05), (0.14, 0.14, 0.14), PAPER) for x, y in ((-3.0, 1.5), (3.0, 1.5), (0, -3.5))],
               "Bulbs", (1.0, 0.92, 0.75, 1), 6.0)
    for x, y in ((-3.0, 1.5), (3.0, 1.5), (0, -3.5)):
        K.add_lamp((x, y, 3.8), 260, (1.0, 0.92, 0.8))
    K.add_lamp((0, 3.4, 2.4), 120, (0.7, 0.85, 1.0))
    white = fs.flat_material("Sign_White", fs.WHITE)
    ink = fs.flat_material("Sign_Ink", INK)
    fs.add_text("SOUTH POLE BRANCH OFFICE", (0, SCREEN_Y - 0.13, 4.98), 0.27, white)
    fs.add_text("DAYS SINCE\nLAST THAW", V((-4.57, 5.5, 1.72)) + V((0.045 * math.sin(0.55), -0.045 * math.cos(0.55), 0)), 0.15, ink, rotation=(HALF, 0, 0.55))
    fs.add_text("9,131", V((-4.57, 5.5, 1.25)) + V((0.045 * math.sin(0.55), -0.045 * math.cos(0.55), 0)), 0.26,
                fs.flat_material("Sign_Red", K.SANTA_RED), rotation=(HALF, 0, 0.55))


def shot_igloo_hq(shot):
    """The briefing: a wall map, a line from pole to pole, and what the bears said on the radio."""
    igloo_office()
    play, to_map, draw, stare, sneeze = 7.0, 12.0, 13.6, 21.8, 26.3
    dog_at = V((-0.6, 3.2, 0))
    tux_a, tux_b = V((2.35, 4.0, 0)), V((1.5, 4.9, 0))

    # Dog
    dog = K.make_dog(winter=False)
    dog_turn = [(0, -1.17), (to_map + 0.2, -1.17), (to_map + 1.2, 1.25), (17.9, 1.25), (18.5, 0.45), (24.4, 0.45), (25.2, -0.9)]

    def dog_act(pose, t):
        pose["heading"] = keys(t, dog_turn)
        shiver(lambda t: 0.6 + 0.4 * math.sin(0.9 * t))(pose, t)
        add_turn(pose, "Head", roll=0.3 * pulse(t, 9.8, 11.8, 0.3))                      # listening, baffled
        jerk = pulse(t, sneeze, sneeze + 0.35, 0.08)                                     # the sneeze
        add_turn(pose, "Neck1", pitch=-0.5 * ramp(t, sneeze - 0.6, sneeze - 0.05) * (1 - ramp(t, sneeze, sneeze + 0.1)) + 0.5 * jerk)
        add_turn(pose, "Head", pitch=-0.6 * jerk)
        return pose
    shot.actor(dog, K.turkey_actor(at=dog_at, extra=dog_act, seed=0.3, startle=26.95,
                                   talk=[(18.2, 19.5), (19.9, 21.6)],
                                   worry=lambda t: 0.5 + 0.4 * pulse(t, 9.6, 12.0) - 0.9 * pulse(t, 18.0, 21.8, 0.4),
                                   lids=lambda t: 0.9 * pulse(t, sneeze - 0.4, sneeze + 0.2, 0.1),
                                   glance=lambda t: 0.6 * math.sin(1.3 * t),
                                   look=lambda t: 1.3 * pulse(t, 1.0, to_map, 0.5) * (0.7 + 0.3 * math.sin(0.8 * t)) + 0.3 * pulse(t, 18.5, 24.4, 0.3)
                                   - 1.2 * pulse(t, 22.2, 24.2, 0.3)))

    # Tuxedo
    tux = K.make_tuxedo()
    tux_path = Path([(0, tux_a.x, tux_a.y), (to_map, tux_a.x, tux_a.y), (to_map + 1.4, tux_b.x, tux_b.y), (40, tux_b.x, tux_b.y)], facing=3.5)
    tux_turn = [(0, 3.5), (6.1, 3.5), (6.7, 0.35), (to_map, 0.35), (to_map + 0.4, 2.33), (to_map + 1.3, 2.33), (to_map + 1.8, math.pi), (24.4, math.pi), (25.0, 3.9)]
    tip = lambda t: map_point(ramp(t, draw, 17.0))
    hand = tux_b + V((0.0, 0.47, 1.06))

    def tux_arms(pose, t):
        press = pulse(t, 6.6, 7.6, 0.25)                                                 # he switches the radio on
        point = pulse(t, to_map + 1.6, 18.0, 0.3)                                        # and works the pointer
        pose["heading"] = keys(t, tux_turn)
        if press:
            pose["UpperArm_L"] = (1.1 * press, 0, -1.3 + 0.5 * press)
        if point:
            pose["UpperArm_R"] = (0, 0, 1.25 - 1.85 * point)
        beat = max([math.sin(6 * t) for a, b in ((3.2, 6.0), (22.2, 24.0), (24.6, 26.4)) if a < t < b] or [0])
        if beat > 0 and not press:
            pose["UpperArm_L"] = (0.5 * beat, 0, -1.3 + 0.35 * beat)
        add_turn(pose, "Head", pitch=-0.15 * pulse(t, 27.2, 27.8, 0.15))
    shot.actor(tux, K.person(tux_path, arms=tux_arms, waddle=0.2,
                             talk=[(3.2, 6.0), (13.6, 15.4), (15.8, 17.8), (19.55, 19.85), (22.2, 24.0), (24.6, 26.4), (27.2, 27.8)],
                             look=lambda t: 0.68 * (pulse(t, 14.6, 15.6, 0.3) + pulse(t, 17.2, 24.4, 0.3))))
    K.check_clear("tuxedo", tux_path, HQ_SOLIDS + [(dog_at.x - 0.35, dog_at.x + 0.35, dog_at.y - 0.35, dog_at.y + 0.35)], 0, 28, radius=0.25)
    rope(shot, lambda t: hand if to_map + 1.8 < t < 18.0 else hand + V((0, 0, -3)),
         lambda t: hand.lerp(tip(t) + V((0.05, -0.02, 0)), ramp(t, to_map + 1.8, to_map + 2.2)) if to_map + 1.8 < t < 18.0 else hand + V((0, 0, -3)),
         0.016, K.PLANK, "Pointer")

    # the route on the map, drawn dot by dot, and where it ends
    for i in range(17):
        k = i / 16
        dot = K.glow_set(lambda g, k=k: g.ball(map_point(k), (0.055, 0.03, 0.055), PAPER), "RouteDot", (1.0, 0.12, 0.08, 1), 5.0)
        K.show(shot, dot, start=draw + (17.0 - draw) * k)
    ring = K.glow_set(lambda g: [g.box(map_point(1.0) + V((0.34 * math.cos(a), -0.02, 0.34 * math.sin(a))), (0.1, 0.03, 0.1), PAPER, 0) for a in
                                 [2 * math.pi * i / 10 for i in range(10)]], "TargetRing", (1.0, 0.85, 0.1, 1), 6.0)
    animate(shot, ring, lambda t: dict(scale=(1.0 if (t * 3) % 1 < 0.6 else 0.0) if t > 17.0 else 0.0))
    K.glow_set(lambda g: g.ball(map_point(0.0) + V((0, -0.02, 0)), (0.1, 0.03, 0.1), PAPER), "HomeDot", (0.3, 0.9, 1.0, 1), 5.0)

    # the radio's level meter
    said = [(7.5, 9.3), (9.7, 10.5), (10.8, 11.6)]
    for i in range(8):
        bar = K.glow_set(lambda g: g.box((0, 0, 0.5), (0.05, 0.02, 1.0), PAPER), "Meter", (0.3, 1.0, 0.4, 1), 4.0)
        base = RADIO + V((-0.36 + 0.07 * i, -0.19, 0.83))

        def level(t, i=i, base=base):
            on = max([1.0 for a, b in said if a < t < b] or [0.0])
            hiss = 0.03 + 0.02 * math.sin(31 * t + i) if play - 0.3 < t < to_map else 0.0
            return dict(at=base, scale=(1, 1, hiss + on * 0.19 * abs(math.sin(9 * t + 1.7 * i) * math.sin(3.1 * t + i))))
        animate(shot, bar, level)

    # the staff
    staff = K.make_penguins(5)
    walk = Path([(0, -6.0, -1.1), (7.5, 5.4, -1.1), (15.0, 5.4, -1.1), (stare - 0.4, -1.0, -1.1), (40, -1.0, -1.1)])
    for i, bird in enumerate(staff):
        if i < 4:
            x, y = DESKS[i]
            side = 1 if x > 0 else -1
            place, facing = (x + 0.85 * side, y, 0), (math.pi if side > 0 else 0.0)
        else:
            place, facing = None, 0.0

        def work(pose, t, i=i):
            busy = 1 - pulse(t, stare, 24.4 + 0.3 * (i % 2), 0.2)
            tap = math.sin(15 * t + 2 * i)
            if i < 4:
                pose["UpperArm_L"] = (0.7 + 0.12 * tap * busy, 0, -1.05)
                pose["UpperArm_R"] = (0.7 - 0.12 * tap * busy, 0, 1.0)
                add_turn(pose, "Head", pitch=-0.25 * busy + 0.04 * math.sin(2.2 * t + i))
            add_turn(pose, "Head", pitch=0.3 * pulse(t, 24.2, 24.8, 0.15) * -1)            # the nod
            return pose

        def stare_at(t, i=i, place=place, facing=facing):
            me = V(place) if place else walk.at(t)
            mine = facing if place else walk.heading(t)
            return K.yaw_to(me, mine, dog_at) * pulse(t, stare + 0.12 * i, 25.0, 0.2)
        if i < 4:
            shot.actor(bird, K.person(at=place, heading=facing, extra=work, look=stare_at))
        else:
            shot.actor(bird, K.person(walk, extra=work, look=stare_at, waddle=0.2))
    K.check_clear("clerk", walk, HQ_SOLIDS, 0, 28, radius=0.3)

    # the icicle that Dog sneezes loose
    ice = fs.Set()
    ice.stick((0, 0, 0.75), (0, 0, 0), 0.075, 0.004, (0.80, 0.92, 1.0, 1), 8)
    icicle = ice.build("Icicle")
    spike = dog_at + V((-0.75, -0.55, 0))
    top = HQ_H * math.sqrt(1 - spike.xy.length ** 2 / HQ_R ** 2) - 1.2
    animate(shot, icicle, lambda t: dict(at=spike + V((0, 0, top + (-0.12 - top) * ramp(t, sneeze + 0.3, sneeze + 0.62) ** 2)),
                                         rot=(0.08 * math.sin(40 * t) * pulse(t, sneeze + 0.62, sneeze + 1.2, 0.05), 0, 0)))

    master = lambda t: V((0.3, -7.0 + 1.6 * ramp(t, 0, 3), 1.7 - 0.2 * ramp(t, 0, 3)))
    shot.camera(master, (0.5, 4.0, 1.7), lens=24)
    shot.cut(3.0, play, lambda t: V((0.7 + 0.3 * ramp(t, 3, play), -0.2, 1.05)), (0.9, 3.7, 0.8), lens=35)
    shot.cut(play, 9.6, lambda t: V((2.75, 1.9 + 0.3 * ramp(t, play, 9.6), 1.05)), RADIO + V((0, 0, 0.92)), lens=50)
    shot.cut(9.6, to_map, (0.6, 1.2, 0.9), dog_at + V((0, 0, 0.82)), lens=55)
    map_cam = lambda t: V((-1.2, -1.6 + 0.9 * ramp(t, to_map, 18), 1.6))
    shot.cut(to_map, 18.0, map_cam, (0.4, 5.8, 1.9), lens=26)
    shot.cut(18.0, stare, (1.6, 0.0, 0.95), (0.4, 4.0, 0.75), lens=40)
    shot.cut(stare, 24.4, lambda t: V((1.2, 4.6 - 0.3 * ramp(t, stare, 24.4), 1.4)), (-2.6, -1.2, 0.5), lens=30)
    shot.cut(24.4, 28.1, lambda t: V((-1.9 + 0.3 * ramp(t, 24.4, 28), 0.0, 1.1)), (0.3, 3.9, 0.8), lens=35)
    for name, cam, a, b in (("camera", master, 0, 3), ("map camera", map_cam, to_map, 18)):
        K.check_clear(name, cam, HQ_SOLIDS, a, b)


# ================================================================ gear up ==
def toss(shot, obj, start, end, a, b, height=1.2, rest=None, until=None, spin=7.0):
    """Throw a prop from a to b between two times. Afterwards it vanishes, or lies at `rest` (until `until`)."""
    def state(t):
        if t < start or (t > end and rest is None) or (until is not None and t > until):
            return dict(at=V(a), scale=0.0, rot=(0, 0, 0))
        if t <= end:
            k = (t - start) / (end - start)
            return dict(at=V(a).lerp(V(b), k) + V((0, 0, height * math.sin(math.pi * k))), scale=1.0, rot=(spin * (t - start), 0.5 * spin * (t - start), 0))
        k = ramp(t, end, end + 0.45)
        return dict(at=V(b).lerp(V(rest), k) + V((0, 0, 0.25 * math.sin(math.pi * k))), scale=1.0, rot=(0, 0, 1.0))
    return animate(shot, obj, state)


def make_fish(name="Fish"):
    s = fs.Set()
    s.ball((0, 0, 0), (0.2, 0.045, 0.085), (0.50, 0.62, 0.74, 1))
    s.ball((0.02, 0, -0.02), (0.15, 0.047, 0.05), (0.85, 0.90, 0.95, 1))
    s.box((-0.23, 0, 0), (0.12, 0.02, 0.17), (0.40, 0.52, 0.66, 1), taper=(1, 1))
    for side in (-1, 1):
        s.ball((0.13, 0.04 * side, 0.02), (0.018, 0.012, 0.018), INK)
    return s.build(name)


def shot_gear_up(shot):
    """Standard issue: scarf, earmuffs, fish. The pond is not standard issue."""
    south_pole_set()
    s = fs.Set()                                                        # the quartermaster's sled on the north bank
    crate = V((14.1, 3.9, 0))
    for side in (-1, 1):
        s.box(crate + V((0, 0.42 * side, 0.05)), (2.0, 0.08, 0.1), K.PLANK)
    s.box(crate + V((0, 0, 0.13)), (1.9, 1.0, 0.06), K.PLANK)
    s.box(crate + V((-0.35, 0, 0.45)), (0.9, 0.8, 0.6), f1.CRATE)
    s.box(crate + V((-0.35, -0.41, 0.45)), (0.7, 0.02, 0.2), PAPER)
    for i, colour in enumerate((K.CANDY, K.CANDY, K.ELF_GREEN)):
        s.ball(crate + V((-0.6 + 0.25 * i, 0.05, 0.78)), (0.14, 0.2, 0.07), colour)
    s.stick(crate + V((0.55, 0, 0.16)), crate + V((0.55, 0, 0.75)), 0.3, 0.33, K.PLANK, 12)           # the fish barrel
    for z in (0.3, 0.6):
        s.stick(crate + V((0.55, 0, z)), crate + V((0.55, 0, z + 0.05)), 0.335, 0.335, K.STEEL_DARK, 12)
    for a in (0.3, 1.9, 3.4, 5.0):
        s.ball(crate + V((0.55 + 0.14 * math.cos(a), 0.14 * math.sin(a), 0.82)), (0.05, 0.05, 0.16), (0.50, 0.62, 0.74, 1))
    for i in range(3):                                                  # skis stuck in the snow
        s.box((16.0 + 0.22 * i, 4.4, 0.8), (0.1, 0.03, 1.6), (K.CANDY, K.GOLD, K.ELF_GREEN)[i], 0.1 * i)
    s.build("Quartermaster")
    fs.add_text("STORES", crate + V((-0.35, -0.43, 0.45)), 0.14, fs.flat_material("Sign_Ink", INK))

    slip1, give1, give2, slip2, give3, slip3, up, drift = 1.6, 4.6, 7.0, 7.0, 10.6, 10.6, 15.2, 16.0
    tux_at = V((12.2, 3.6, 0))
    lie = V((13.6, -1.6, 0))
    track = [(0, 8.3, -0.3), (slip1, 11.4, -0.7), (2.6, 12.8, -0.6), (slip2, 12.8, -0.6), (8.6, 13.5, -1.2), (slip3, 13.5, -1.2),
             (slip3 + 0.6, lie.x, lie.y), (drift, lie.x, lie.y), (18.2, 13.1, -2.5)]
    dog_at = lambda t: V((keys(t, [(a, x) for a, x, y in track]), keys(t, [(a, y) for a, x, y in track]), 0))
    down = lambda t: max(pulse(t, slip1 + 0.05, 3.3, 0.3), pulse(t, slip3 + 0.05, up + 0.5, 0.35))   # flat on his back
    face_tux = math.atan2(tux_at.y + 0.6, tux_at.x - 12.8)

    dog = K.make_dog(winter=False)
    K.show(shot, scarf_kit(dog), start=give1)
    K.show(shot, muff_kit(dog), start=give2)

    def dog_act(pose, t):
        d = down(t)
        spin = ramp(t, slip2, slip2 + 1.5)
        pose["at"] = dog_at(t) + V((0, 0, 0.27 * d))
        pose["heading"] = keys(t, [(0, -0.1), (slip1, -0.1), (3.6, face_tux), (slip2, face_tux), (slip2 + 1.5, face_tux + 4 * math.pi),
                                   (slip3, face_tux + 4 * math.pi), (30, face_tux + 4 * math.pi)]) - 0.3 * ramp(t, slip2, slip2 + 1.5)
        walking = (1 - ramp(t, slip1 - 0.1, slip1 + 0.1))
        scramble = pulse(t, drift, 18.5, 0.2)                              # running hard, going backwards
        if walking:
            f1.turkey_gait(pose, 2.0 * t / 0.5, walking, t=t)
        if scramble:
            f1.turkey_gait(pose, 5.0 * t, scramble, run=0.8 * scramble, t=t)
        flail = max(pulse(t, slip1, slip1 + 0.9, 0.1), pulse(t, slip2, slip2 + 1.6, 0.15), pulse(t, slip3, slip3 + 0.8, 0.1))
        if flail:
            pose["fold"] = pose.get("fold", 0.0) * (1 - flail)
            for side, sd in K.SIDES:
                pose[f"Wing1_{sd}"] = blend({"w": pose[f"Wing1_{sd}"]}, {"w": (0.2, 0, (0.55 + 0.3 * math.sin(25 * t)) * side)}, flail)["w"]
        if d:
            for i, (side, sd) in enumerate(K.SIDES):                       # feet in the air
                add_turn(pose, f"Thigh_{sd}", pitch=d * (0.5 + 0.35 * math.sin(9 * t + 3.1 * i) * pulse(t, slip3, 12.0, 0.2)))
            add_turn(pose, "Neck1", pitch=0.5 * d)
        add_turn(pose, "Body", roll=0.25 * math.sin(11 * t) * spin * (1 - spin) * 4)
        add_turn(pose, "Head", pitch=-0.5 * pulse(t, give3, give3 + 0.4, 0.08))     # fish, meet face
        shiver(lambda t: 0.8 * (1 - ramp(t, give2, give2 + 1.0) * 0.6))(pose, t)
        return pose

    shot.actor(dog, K.turkey_actor(at=(0, 0, 0), extra=dog_act, seed=0.3, talk=[(1.8, 2.4), (4.9, 5.5), (11.8, 13.0), (14.0, 14.9), (16.6, 17.6)],
                                   worry=lambda t: 0.4 + 0.6 * max(pulse(t, slip1, 3.4), pulse(t, slip2, 9.0), pulse(t, slip3, 12.0), pulse(t, drift, 19)),
                                   lids=lambda t: -0.5 * max(pulse(t, slip1, slip1 + 0.8, 0.1), pulse(t, slip2, slip2 + 1.4, 0.1)) + 0.6 * pulse(t, 13.0, 14.0, 0.2),
                                   glance=lambda t: 0.5 * math.sin(2 * t),
                                   look=lambda t: 0.4 * math.sin(1.3 * t) * pulse(t, 3.6, slip2, 0.3)))
    tilt(shot, dog, lambda t: -1.2 * down(t))

    # Tuxedo and the three items
    tux = K.make_tuxedo()
    throws = (give1 - 0.7, give2 - 0.7, give3 - 0.7)

    def tux_arms(pose, t):
        for when in throws:
            wind = pulse(t, when - 0.5, when + 0.25, 0.15)
            if wind:
                swing = ramp(t, when - 0.1, when + 0.1)
                pose["UpperArm_R"] = (-0.8 * wind + 2.2 * swing * wind, 0, 1.25 - 0.5 * wind)
        add_turn(pose, "Head", pitch=-0.15 * pulse(t, 14.9, 15.5, 0.15))
    turn_to = math.atan2(-0.6 - tux_at.y, 12.9 - tux_at.x)
    shot.actor(tux, K.person(at=tux_at, heading=turn_to, arms=tux_arms,
                             talk=[(3.0, 3.8), (5.6, 6.2), (9.2, 9.7), (13.0, 13.9), (14.9, 15.5)],
                             look=lambda t: 1.1 * max(pulse(t, when - 1.5, when - 0.7, 0.2) for when in throws) + 0.2 * ramp(t, slip3, slip3 + 0.5)))
    hand = tux_at + V((0.25, -0.3, 0.85))
    chest = lambda t: dog_at(t) + V((0, 0, 0.72))
    flying = fs.Set()
    flying.ball((0, 0, 0), (0.15, 0.12, 0.05), K.CANDY)
    flying.box((0.2, 0, 0), (0.3, 0.07, 0.03), K.CANDY)
    toss(shot, flying.build("ThrownScarf"), throws[0], give1, hand, chest(give1), 1.3)
    flying = fs.Set()
    for side in (-1, 1):
        flying.ball((0, 0.09 * side, 0), (0.06, 0.035, 0.06), K.ELF_GREEN)
    flying.stick((0, -0.09, 0.03), (0, 0.09, 0.03), 0.012, 0.012, K.GEAR)
    toss(shot, flying.build("ThrownMuffs"), throws[1], give2, hand, chest(give2) + V((0, 0, 0.2)), 1.5)
    fish_rest = V((14.5, -0.9, 0.08))
    fish = make_fish()
    carry = Path([(0, 10.9, 3.9), (14.3, 10.9, 3.9), (16.4, 14.55, -0.45), (17.0, 14.55, -0.45), (19.5, 11.4, 2.6)], facing=-HALF + 0.4)

    def fish_state(t):
        if t < throws[2]:
            return dict(at=hand, scale=0.0, rot=(0, 0, 0))
        if t <= give3:
            k = (t - throws[2]) / (give3 - throws[2])
            return dict(at=hand.lerp(chest(give3) + V((0.1, 0, 0.25)), k) + V((0, 0, 1.6 * math.sin(math.pi * k))), scale=1.0, rot=(0, 9 * (t - throws[2]), 0.5))
        if t < 16.7:
            k = ramp(t, give3 + 0.15, give3 + 0.8)
            return dict(at=(chest(give3) + V((0.1, 0, 0.25))).lerp(fish_rest, k) + V((0, 0, 0.5 * math.sin(math.pi * k))), scale=1.0, rot=(HALF * k, 0, 0.8))
        h = carry.heading(t)
        return dict(at=carry.at(t) + V((0.22 * math.cos(h), 0.22 * math.sin(h), 0.52)), scale=1.0, rot=(0, -HALF, h))     # carried off by the tail
    animate(shot, fish, fish_state)

    # the clerk with the clipboard, and two colleagues who came to watch
    staff = K.make_penguins(3)
    board = tm.Parts()
    board.blob((0.1, 0.72, 1.36), (0.1, 0.02, 0.13), PAPER, {"Hand_L": 1.0})
    board.blob((0.1, 0.735, 1.36), (0.11, 0.012, 0.14), K.PLANK, {"Hand_L": 1.0})
    board.to_object("Clipboard", staff[0], fs.paint_material())

    def clerk(pose, t):
        held = 1 - ramp(t, 14.0, 14.4)
        pose["UpperArm_L"] = (0.7 * held, 0, -1.3 + 0.2 * held)
        tick = max(pulse(t, when + 0.7, when + 1.3, 0.15) for when in throws)       # ticks each item off
        if tick and t < 14:
            pose["UpperArm_R"] = (0.9 * tick, 0, 1.25 - 0.3 * tick)
        grab = pulse(t, 16.4, 17.0, 0.2)
        add_turn(pose, "Spine", pitch=-0.7 * grab)
        add_turn(pose, "Head", pitch=-0.3 * tick - 0.2 * grab)
        return pose
    shot.actor(staff[0], K.person(carry, extra=clerk, waddle=0.2, look=lambda t: 0.5 * pulse(t, slip1, 3.0, 0.3) - 0.3 * pulse(t, slip2, 9, 0.3)))
    K.check_clear("clerk", carry, POLE_SOLIDS + [(13.1, 15.1, 3.4, 4.4), (tux_at.x - 0.3, tux_at.x + 0.3, tux_at.y - 0.3, tux_at.y + 0.3),
                                                  (lie.x - 0.45, lie.x + 0.45, lie.y - 0.45, lie.y + 0.45)], 0, 18, radius=0.3)
    for i, place in enumerate(((17.5, 0.3, 0), (17.7, -1.5, 0))):
        def fan(pose, t, i=i):
            clap = max(pulse(t, slip1 + 0.6, 3.4, 0.2), pulse(t, slip2 + 1.4, 10.0, 0.2), pulse(t, slip3 + 0.6, 12.6, 0.2)) * (0.5 + 0.5 * math.sin(13 * t + 2 * i))
            pose["UpperArm_L"] = (0.6 * clap, 0, -1.3 + 0.6 * clap)
            pose["UpperArm_R"] = (0.6 * clap, 0, 1.25 - 0.6 * clap)
            pose["lift"] = pose.get("lift", 0) + 0.08 * clap
            return pose
        shot.actor(staff[i + 1], K.person(at=place, heading=math.pi + 0.1 - 0.25 * i, extra=fan,
                                          look=lambda t, place=place: K.yaw_to(V(place), math.pi, dog_at(t)) * 0.8))

    master = lambda t: V((13.9 - 0.5 * ramp(t, 0, 18), -6.6 + 1.2 * ramp(t, 0, 18), 1.3))
    shot.camera(master, lambda t: V((13.0, 0.6, 0.8)).lerp(dog_at(t) + V((0, 1.0, 0.6)), 0.6), lens=32)
    tux_cam = (11.5, 0.9, 0.85)
    for a, b in ((2.9, 3.9), (5.5, 6.3), (9.1, 9.9), (13.0, 13.9), (14.9, 15.5)):
        shot.cut(a, b, tux_cam, tux_at + V((0.1, 0, 0.8)), lens=60)
    shot.cut(3.9, 5.5, (12.1, 1.9, 0.85), lambda t: dog_at(t) + V((0, 0, 0.6)), lens=45)
    shot.cut(10.2, 13.0, lambda t: V((lie.x + 2.7, lie.y + 0.5 - 0.3 * ramp(t, 10.2, 13), 0.55)), lambda t: dog_at(t) + V((0, -0.2, 0.5)), lens=45)
    shot.cut(13.9, 14.9, (lie.x + 2.4, lie.y + 0.2, 0.55), lie + V((0, -0.2, 0.5)), lens=50)
    K.check_clear("camera", master, POLE_SOLIDS, 0, 18)
    K.add_snow(shot, (4, 22, -9, 8), 320, top=8.0, glow=False)


# ================================================================ journey ==
GLOBE, GLOBE_R = V((0, 0, 1.5)), 0.6
SUB_STAGE, SKY_STAGE, SNOW_STAGE = V((300, 0, 0)), V((600, 0, 40)), V((900, 0, 0))
PLANE_SEATS = [(0.35, 0, 0.44), (-0.8, 0, 0.5)]
LEGS = [(0.3, 0.0), (2.6, 0.25), (5.4, 0.25), (7.0, 0.5), (9.8, 0.5), (11.2, 0.78), (14.0, 0.78), (15.0, 1.0)]     # how far the line has got


def globe_point(lon, lat, lift=0.0):
    lon, lat = math.radians(lon), math.radians(lat)
    return GLOBE + (GLOBE_R + lift) * V((math.sin(lon) * math.cos(lat), -math.cos(lon) * math.cos(lat), math.sin(lat)))


def route_point(k, lift=0.012):
    return globe_point(-14 * math.sin(math.pi * k), -76 + 152 * k, lift)


def make_plane():
    """A two-seat open biplane facing +X, origin under the cockpit floor. Returns (plane, propeller)."""
    s = fs.Set()
    red, cream = K.CANDY, (0.93, 0.88, 0.72, 1)
    s.box((-0.2, 0, 0.26), (2.5, 0.9, 0.08), red)                                   # cockpit floor
    for side in (-1, 1):
        s.box((-0.2, 0.46 * side, 0.5), (2.5, 0.07, 0.44), red)                      # cockpit sides
        s.box((-0.2, 0.46 * side, 0.74), (2.5, 0.09, 0.05), cream)
    s.box((0.35, 0, 0.36), (0.6, 0.8, 0.14), K.GEAR)                                 # seats
    s.box((-0.8, 0, 0.39), (0.7, 0.8, 0.2), K.GEAR)
    s.box((-0.2, 0, 0.45), (0.07, 0.9, 0.36), red)                                    # the bulkhead between the seats
    s.box((1.6, 0, 0.56), (1.1, 0.96, 0.7), red, taper=(0.8, 0.8))                   # nose
    s.stick((2.1, 0, 0.56), (2.35, 0, 0.56), 0.36, 0.3, K.STEEL_DARK, 14)
    s.stick((2.35, 0, 0.56), (2.5, 0, 0.56), 0.1, 0.06, K.STEEL, 10)
    s.box((1.02, 0, 1.0), (0.05, 0.8, 0.3), (0.6, 0.82, 0.95, 1))                  # windscreen
    s.box((-2.3, 0, 0.56), (1.8, 0.9, 0.68), red, taper=(0.3, 0.45))                 # tail cone
    s.box((-3.05, 0, 0.95), (0.6, 0.06, 0.75), cream, taper=(0.5, 1))                # fin
    s.box((-3.0, 0, 0.62), (0.6, 2.0, 0.06), cream)
    for z in (0.2, 1.85):                                                             # two wings and their struts
        s.box((0.75, 0, z), (1.15, 6.4, 0.09), cream)
        s.box((0.75, 0, z + 0.05), (0.35, 6.42, 0.02), red)
    for side in (-1, 1):
        for y in (0.6, 2.6):
            for x in (0.35, 1.15):
                s.stick((x, y * side, 0.22), (x, y * side, 1.83), 0.025, 0.025, K.STEEL_DARK, 6)
        s.stick((0.9, 0.55 * side, 0.2), (0.9, 0.8 * side, -0.38), 0.03, 0.03, K.STEEL_DARK, 6)   # undercarriage
        s.stick((0.9, 0.78 * side, -0.4), (0.9, 0.9 * side, -0.4), 0.26, 0.26, K.GEAR, 14)
    plane = s.build("Biplane")
    p = fs.Set()
    p.box((0, 0, 0), (0.05, 0.16, 1.9), K.PLANK)
    p.box((0, 0, 0), (0.05, 1.9, 0.16), K.PLANK)
    prop = p.build("Propeller")
    prop.parent = plane
    prop.location = (2.46, 0, 0.56)
    return plane, prop


def make_submarine():
    """A small yellow-striped submarine facing +X, origin at its middle. Returns (sub, screw)."""
    s = fs.Set()
    grey = (0.25, 0.30, 0.38, 1)
    s.stick((-2.6, 0, 0), (2.4, 0, 0), 0.8, 0.8, grey, 18)
    s.ball((2.4, 0, 0), (0.9, 0.8, 0.8), grey)
    s.stick((-2.6, 0, 0), (-3.6, 0, 0), 0.8, 0.18, grey, 18)
    for x in (-1.6, 1.4):
        s.stick((x, 0, 0), (x + 0.22, 0, 0), 0.82, 0.82, K.GOLD, 18)
    s.box((0.2, 0, 1.0), (1.3, 0.6, 0.9), grey, taper=(0.8, 0.8))                    # conning tower
    s.box((0.2, 0, 1.47), (1.1, 0.66, 0.06), K.STEEL_DARK)
    s.stick((0.35, 0, 1.4), (0.35, 0, 2.2), 0.045, 0.045, K.STEEL_DARK, 8)           # periscope
    s.box((0.42, 0, 2.2), (0.24, 0.12, 0.14), K.STEEL_DARK)
    s.stick((-0.1, 0, 1.4), (-0.1, 0, 1.9), 0.02, 0.02, K.STEEL, 6)
    for side in (-1, 1):
        s.box((1.9, 0.9 * side, 0), (0.6, 0.6, 0.06), K.STEEL_DARK, taper=(0.6, 0.6))    # dive planes
        s.box((-3.1, 0.5 * side, 0), (0.5, 0.7, 0.06), K.STEEL_DARK)
    s.box((-3.1, 0, 0.45), (0.5, 0.06, 0.7), K.STEEL_DARK)
    s.box((-3.1, 0, -0.45), (0.5, 0.06, 0.7), K.STEEL_DARK)
    sub = s.build("Submarine")
    lights = K.glow_set(lambda g: [g.stick((x, -0.78, 0.15), (x, -0.83, 0.15), 0.17, 0.17, PAPER, 12) for x in (-0.9, 0.0, 0.9)] +
                        [g.ball((3.25, 0, 0.1), (0.1, 0.16, 0.16), PAPER)], "SubLights", (1.0, 0.85, 0.4, 1), 4.0)
    lights.parent = sub
    p = fs.Set()
    for turn in range(3):
        a = 2 * math.pi * turn / 3
        p.box((0, 0.3 * math.cos(a), 0.3 * math.sin(a)), (0.05, 0.22, 0.6), K.GOLD, 0.0)
    p.stick((-0.08, 0, 0), (0.1, 0, 0), 0.1, 0.1, K.GOLD, 8)
    screw = p.build("SubScrew")
    screw.parent = sub
    screw.location = (-3.7, 0, 0)
    return sub, screw


def journey_sets():
    """Four small stages a long way apart: the map room with its globe, under the ice, above the clouds, on the snow."""
    s = fs.Set()
    rng = random.Random(9)
    sea, land = (0.10, 0.32, 0.66, 1), (0.30, 0.62, 0.30, 1)
    # -- the globe on its desk
    R = GLOBE_R
    s.ball(GLOBE, (R, R, R), sea)
    for lon, lat, r in ((-50, 38, 0.17), (-63, 52, 0.14), (-44, 22, 0.08), (-45, -8, 0.13), (-49, -28, 0.1), (-54, -44, 0.06),
                        (38, 8, 0.16), (42, -16, 0.12), (30, 30, 0.1), (34, 46, 0.12), (60, 48, 0.17), (78, 28, 0.13), (88, -22, 0.1),
                        (-88, 44, 0.14), (100, 50, 0.16)):
        s.stick(globe_point(lon, lat, -0.03), globe_point(lon, lat, 0.006), r, r * 0.92, land, 14)
    for sign in (-1, 1):
        s.ball(GLOBE + V((0, 0, sign * R * 0.93)), (R * 0.42, R * 0.42, R * 0.1), K.SNOW)
    s.stick(GLOBE + V((0, 0, -R - 0.12)), GLOBE + V((0, 0, R + 0.1)), 0.015, 0.015, K.GOLD)       # axis
    for i in range(24):                                                                           # brass meridian ring, behind
        a0, a1 = math.pi * (i / 24 - 0.5), math.pi * ((i + 1) / 24 - 0.5)
        s.stick(GLOBE + (R + 0.07) * V((0.25 * math.cos(a0), math.cos(a0), math.sin(a0))), GLOBE + (R + 0.07) * V((0.25 * math.cos(a1), math.cos(a1), math.sin(a1))), 0.018, 0.018, K.GOLD, 6)
    s.stick((0, 0, 0.62), (0, 0, 0.8), 0.06, 0.04, K.GOLD, 12)
    s.stick((0, 0, 0.6), (0, 0, 0.63), 0.3, 0.26, K.PLANK, 20)
    south = globe_point(-3, -80, 0.0)                                                              # a penguin flag, a candy pole
    s.stick(south, south + V((0, -0.12, -0.02)), 0.006, 0.006, K.STEEL)
    s.box(south + V((0.04, -0.12, -0.02)), (0.08, 0.004, 0.05), (0.1, 0.25, 0.6, 1))
    north = GLOBE + V((0, 0, R + 0.1))
    for i in range(4):
        s.stick(north + V((0, 0, 0.035 * i)), north + V((0, 0, 0.035 * (i + 1))), 0.014, 0.014, (K.CANDY, K.TRIM)[i % 2], 8)
    s.box((0, 0.6, 0.57), (4.6, 2.6, 0.06), K.PLANK)                                               # desk top
    s.box((0, 0.6, 0.28), (4.4, 2.4, 0.5), (0.30, 0.19, 0.10, 1))
    s.box((0, 0.3, -0.02), (14, 9, 0.04), (0.16, 0.19, 0.25, 1))
    s.box((0, 3.4, 2.2), (14, 0.2, 4.6), NAVY)                                                     # the wall, with a chart and red string
    s.box((0, 3.28, 2.2), (4.2, 0.06, 2.4), (0.86, 0.80, 0.64, 1))
    s.box((0, 3.26, 2.2), (4.4, 0.04, 0.08), K.PLANK)
    for x, z, w, h in ((-1.3, 2.6, 0.9, 0.6), (-1.0, 1.75, 0.4, 0.7), (0.5, 2.5, 0.8, 0.9), (1.5, 2.7, 0.6, 0.5), (1.4, 1.6, 0.4, 0.3)):
        s.box((x, 3.24, z), (w, 0.02, h), (0.62, 0.66, 0.46, 1))
    for (x0, z0), (x1, z1) in (((-1.6, 1.3), (-0.4, 2.2)), ((-0.4, 2.2), (0.9, 2.0)), ((0.9, 2.0), (1.6, 3.1))):
        s.stick((x0, 3.2, z0), (x1, 3.2, z1), 0.012, 0.012, K.CANDY, 5)
        s.ball((x1, 3.2, z1), (0.04, 0.04, 0.04), K.GOLD)
    for side in (-1, 1):
        s.box((6.9 * side, 0.3, 2.2), (0.2, 9, 4.6), NAVY)
        s.box((3.6 * side, 3.1, 1.0), (1.2, 0.5, 2.0), K.STEEL_DARK)                               # filing cabinets
        for z in (0.4, 1.0, 1.6):
            s.box((3.6 * side, 2.83, z), (0.5, 0.03, 0.07), K.STEEL)
    s.stick((-1.5, 0.3, 0.6), (-1.5, 0.3, 0.63), 0.2, 0.2, K.GOLD, 20)                             # compass
    s.stick((-1.5, 0.3, 0.63), (-1.5, 0.3, 0.64), 0.17, 0.17, PAPER, 20)
    s.box((-1.5, 0.3, 0.648), (0.26, 0.03, 0.008), K.CANDY, 0.7)
    s.ball((1.5, 0.5, 0.612), (0.2, 0.19, 0.012), INK)                                             # a hat left on the desk
    s.ball((1.5, 0.5, 0.66), (0.115, 0.11, 0.08), INK)
    s.ball((1.5, 0.5, 0.63), (0.12, 0.115, 0.02), K.CANDY)
    for i in range(3):
        s.stick((-2.0, 0.9 + 0.1 * i, 0.64 + 0.01 * i), (-0.9, 1.2 + 0.1 * i, 0.64 + 0.01 * i), 0.045, 0.045, (0.86, 0.80, 0.64, 1), 8)
    s.stick((2.0, 1.2, 0.6), (2.0, 1.2, 0.75), 0.07, 0.065, K.TRIM, 10)
    s.stick((1.0, 1.4, 0.6), (1.0, 1.4, 1.5), 0.02, 0.02, K.STEEL_DARK)                            # desk lamp
    s.stick((1.0, 1.4, 1.5), (0.6, 0.9, 1.75), 0.02, 0.02, K.STEEL_DARK)
    s.stick((0.6, 0.9, 1.78), (0.5, 0.78, 1.62), 0.06, 0.2, K.ELF_GREEN, 12)

    # -- under the ice
    U = SUB_STAGE
    s.box(U + V((0, 4, -0.05)), (70, 44, 0.1), (0.10, 0.22, 0.34, 1))
    s.box(U + V((0, 4, 9.3)), (70, 44, 0.6), K.ICE)                                                # the ice, from below
    for _ in range(40):
        x, y = rng.uniform(-26, 26), rng.uniform(-6, 18)
        w = rng.uniform(0.6, 2.2)
        s.box(U + V((x, y, 9.0 - w * 0.6)), (w, w, w * 1.6), (K.ICE, K.ICE_DEEP, (0.75, 0.9, 1, 1))[rng.randrange(3)], rng.uniform(0, 1.5), taper=(2.2, 2.2))
    for _ in range(26):
        x, y = rng.uniform(-24, 24), rng.uniform(3, 18)
        h = rng.uniform(0.5, 2.4)
        s.box(U + V((x, y, h / 2)), (rng.uniform(1, 3), rng.uniform(1, 2.5), h), (0.14, 0.26, 0.38, 1), rng.uniform(0, 1.5), taper=(0.5, 0.5))
    for _ in range(18):                                                                           # kelp
        x, y = rng.uniform(-22, 22), rng.uniform(2.5, 12)
        for j in range(3):
            s.stick(U + V((x + 0.2 * j, y, 0)), U + V((x + 0.2 * j + rng.uniform(-0.4, 0.4), y, rng.uniform(1.2, 3.0))), 0.07, 0.02, (0.10, 0.40, 0.30, 1), 5)
    s.box(U + V((-4.5, 5, 0.35)), (1.2, 0.8, 0.7), K.PLANK, 0.4)                                   # somebody's lost luggage
    s.box(U + V((-4.5, 5, 0.72)), (1.24, 0.84, 0.1), K.GOLD, 0.4)

    # -- above the clouds
    A = SKY_STAGE
    for _ in range(110):
        x, y = rng.uniform(-60, 90), rng.uniform(-14, 70)
        w = rng.uniform(4, 9)
        s.ball(A + V((x, y, -7.5 + rng.uniform(-1.5, 1.2))), (w, w * 0.8, w * 0.38), (0.97, 0.97, 1.0, 1))
    for _ in range(14):
        x, y = rng.uniform(-40, 90), rng.uniform(26, 70)
        w = rng.uniform(5, 10)
        s.ball(A + V((x, y, rng.uniform(1, 9))), (w, w * 0.7, w * 0.35), (0.97, 0.97, 1.0, 1))

    # -- on the snow, nearly there
    N = SNOW_STAGE
    s.box(N + V((20, 0, -0.05)), (700, 700, 0.1), K.SNOW)
    for _ in range(70):
        x, y = rng.uniform(-40, 90), rng.choice((rng.uniform(4, 40), rng.uniform(-30, -9)))
        w = rng.uniform(1.5, 4.5)
        s.ball(N + V((x, y, 0)), (w, w * 0.8, rng.uniform(0.25, 0.6)), K.SNOW)
    for _ in range(46):
        K.add_tree(s, N.x + rng.uniform(-40, 100), rng.uniform(7, 48), rng.uniform(3, 7))
    for i in range(16):
        w = rng.uniform(40, 70)
        s.box(N + V((-160 + 30 * i, 170, 0)), (w, w, rng.uniform(40, 85)), K.SNOW_SHADE, 0.4 * i, taper=(0.15, 0.15))
    for i in range(12):                                                                           # the way is signposted in candy canes
        x = N.x - 30 + 11 * i
        s.stick((x, 3.2, 0), (x, 3.2, 1.6), 0.07, 0.06, K.TRIM)
        for z in (0.2, 0.7, 1.2):
            s.stick((x, 3.2, z), (x, 3.2, z + 0.25), 0.075, 0.07, K.CANDY)
        s.box((x + 0.25, 3.2, 1.45), (0.5, 0.05, 0.22), K.CANDY, taper=(1, 1))
    s.build("JourneySets")
    soft_day()
    K.add_lamp((0.4, -1.6, 2.6), 260, (1.0, 0.9, 0.75))
    K.add_lamp((-2.5, 1.0, 3.2), 160, (0.7, 0.8, 1.0))
    K.glow_set(lambda g: [g.box(U + V((0, 25.5, 4.6)), (70, 0.3, 9.4), PAPER), g.box(U + V((-34.5, 4, 4.6)), (0.3, 44, 9.4), PAPER),
                          g.box(U + V((34.5, 4, 4.6)), (0.3, 44, 9.4), PAPER)], "DeepWater", (0.02, 0.16, 0.34, 1), 1.0)
    K.add_lamp(U + V((0, -5, 7.5)), 2600, (0.6, 0.85, 1.0))
    K.add_lamp(U + V((-9, 4, 7.0)), 1200, (0.5, 0.8, 1.0))
    K.add_lamp(U + V((10, 5, 7.0)), 1200, (0.5, 0.8, 1.0))


def shot_journey(shot):
    """Pole to pole: a red line up the globe, with glimpses of how they actually went."""
    journey_sets()
    cuts = {"sub": (2.6, 5.4), "plane": (7.0, 9.8), "snow": (11.2, 14.0)}
    gone = V((0, 0, -60))
    progress = lambda t: keys(t, LEGS)

    # the line
    count = 34
    for i in range(count):
        k = i / (count - 1)
        dot = K.glow_set(lambda g, k=k: g.ball(route_point(k), (0.017, 0.017, 0.017), PAPER), "RouteDot", (1.0, 0.1, 0.06, 1), 6.0)
        when = min([a + (b - a) * (k - ka) / (kb - ka) for (a, ka), (b, kb) in zip(LEGS, LEGS[1:]) if kb > ka and ka <= k <= kb] or [0.3])
        K.show(shot, dot, start=when)
    head = K.glow_set(lambda g: g.ball((0, 0, 0), (0.03, 0.03, 0.03), PAPER), "RouteHead", (1.0, 0.8, 0.2, 1), 3.0)
    animate(shot, head, lambda t: dict(at=route_point(progress(t), 0.02), scale=0.7 + 0.2 * math.sin(14 * t)))
    star = K.glow_set(lambda g: [g.box((0, 0, 0), (0.16, 0.012, 0.03), PAPER, turn) for turn in (0.0,)] + [g.box((0, 0, 0), (0.03, 0.012, 0.16), PAPER)],
                      "PoleStar", (1.0, 0.9, 0.4, 1), 9.0)
    animate(shot, star, lambda t: dict(at=GLOBE + V((0, 0, GLOBE_R + 0.3)), rot=(0, 2.5 * t, 0),
                                       scale=(1.0 + 0.25 * math.sin(9 * t)) * ramp(t, 15.0, 15.3)))

    # the travellers, who are only ever in one place at a time
    dog, tux = K.make_dog(), K.make_tuxedo()
    plane, prop = make_plane()
    plane_at = lambda t: SKY_STAGE + V((7.0 * (t - 8.4), 0, 0.25 * math.sin(2.2 * t)))
    K.mover(shot, plane, plane_at, 0.0, pitch=lambda t: 0.04 * math.sin(2.2 * t + 1))
    K.mover(shot, prop, (2.46, 0, 0.56), spin=lambda t: 31 * t)
    sled = K.make_snowmobile()
    sled_at = lambda t: SNOW_STAGE + V((9.0 * (t - 12.6), 0, 0.04 * abs(math.sin(7 * t))))
    K.mover(shot, sled, sled_at, 0.0, pitch=lambda t: 0.03 * math.sin(7 * t))

    def seat(t, which):
        if cuts["plane"][0] <= t < cuts["plane"][1]:
            return plane_at(t) + V(PLANE_SEATS[which])
        if cuts["snow"][0] <= t < cuts["snow"][1]:
            return sled_at(t) + V(K.SNOWMOBILE_SEATS[which])
        return gone

    def dog_act(pose, t):
        pose["at"] = seat(t, 1)
        pose["tail_fold"] = 1.0
        flying = cuts["plane"][0] <= t < cuts["plane"][1]
        add_turn(pose, "Body", roll=(0.12 * math.sin(3 * t) if flying else 0.05 * math.sin(14 * t)))
        add_turn(pose, "Neck1", pitch=-0.35 * flying * (0.6 + 0.4 * math.sin(2.5 * t)))            # green about the wattles
        return pose
    shot.actor(dog, K.turkey_actor(at=gone, heading=0.0, extra=dog_act, seed=0.3, talk=[(8.3, 9.2), (12.6, 13.6)],
                                   worry=lambda t: 1.0, lids=lambda t: 0.5 * (cuts["plane"][0] <= t < cuts["plane"][1]) - 0.4 * (t > 11),
                                   crouch=lambda t: 0.3 if t < 10 else 0.85, look=lambda t: -0.9 if t < 10 else 0.3 * math.sin(3 * t)))

    def tux_arms(pose, t):
        pose["at"] = seat(t, 0)
        pose["UpperArm_L"] = (1.1, 0, -1.0)
        pose["UpperArm_R"] = (1.1, 0, 0.95)
        add_turn(pose, "Head", pitch=-0.15 * pulse(t, 9.3, 9.8, 0.1))
    shot.actor(tux, K.person(at=gone, heading=0.0, arms=tux_arms, talk=[(9.3, 9.75), (13.7, 14.0)], look=lambda t: -0.5 * pulse(t, 9.2, 9.8, 0.1)))

    # under the ice: the submarine, and a colleague who does not need one
    sub, screw = make_submarine()
    sub_at = lambda t: SUB_STAGE + V((-3.5 + 1.6 * (t - 2.6), 2.0, 4.2 + 0.12 * math.sin(1.5 * t)))
    K.mover(shot, sub, sub_at, 0.0, pitch=lambda t: 0.03 * math.sin(1.5 * t))
    K.mover(shot, screw, (-3.7, 0, 0), spin=lambda t: 14 * t)
    shot.smoke(lambda t: sub_at(t) + V((-4.0, 0, 0.1)), start=2.0, end=5.6, puffs=8, life=1.6, rise=2.2, size=0.22, drift=(-0.8, 0, 0), colour=(0.8, 0.93, 1.0, 1))
    swimmer = K.make_penguins(1)[0]
    swim_at = lambda t: SUB_STAGE + V((-9.0 + 4.6 * (t - 2.6), -0.6, 3.3 + 0.25 * math.sin(3 * t)))

    def swim(pose, t):
        pose["at"] = swim_at(t) if cuts["sub"][0] - 0.2 <= t < cuts["sub"][1] + 0.2 else gone
        flap = 0.5 * math.sin(7 * t)
        pose["UpperArm_L"] = (0, 0, -0.3 + flap)
        pose["UpperArm_R"] = (0, 0, 0.3 - flap)
        add_turn(pose, "Head", pitch=0.9, yaw=0.5 * pulse(t, 3.6, 4.8, 0.3))                       # a glance at the porthole
        return pose
    shot.actor(swimmer, K.person(at=gone, heading=0.0, extra=swim))
    tilt(shot, swimmer, lambda t: HALF - 0.12 + 0.1 * math.sin(3 * t))
    shoal = fs.Set()
    rng = random.Random(2)
    for _ in range(14):
        x, y, z = rng.uniform(-2, 2), rng.uniform(-0.8, 0.8), rng.uniform(-0.7, 0.7)
        shoal.ball((x, y, z), (0.2, 0.045, 0.085), (0.95, 0.6, 0.2, 1))
        shoal.box((x + 0.23, y, z), (0.12, 0.02, 0.17), (0.95, 0.5, 0.15, 1))
    animate(shot, shoal.build("Shoal"), lambda t: dict(at=SUB_STAGE + V((9.0 - 2.8 * (t - 2.6), -1.5, 2.2 + 0.2 * math.sin(2 * t)))))

    # cameras: the globe is the master, the three glimpses are cutaways
    def globe_cam(t):
        lat = -0.22 + 0.95 * progress(t)
        return GLOBE + V((0.5 - 0.35 * progress(t), -2.6 * math.cos(lat), 2.6 * math.sin(lat)))
    shot.camera(globe_cam, lambda t: GLOBE.lerp(route_point(progress(t)), 0.45), lens=30)
    a, b = cuts["sub"]
    shot.cut(a, b, lambda t: SUB_STAGE + V((1.5 - 0.6 * (t - a), -9.5, 3.3)), lambda t: sub_at(t) + V((0.3, 0, 0.2)), lens=35)
    a, b = cuts["plane"]
    shot.cut(a, b, lambda t: plane_at(t) + V((4.2 - 0.9 * (t - a), -5.6, 1.5)), lambda t: plane_at(t) + V((-0.1, 0, 0.85)), lens=40)
    a, b = cuts["snow"]
    shot.cut(a, b, lambda t: sled_at(t) + V((4.6 - 0.6 * (t - a), -4.4, 1.15)), lambda t: sled_at(t) + V((-0.3, 0, 0.95)), lens=38)
    shot.smoke(lambda t: sled_at(t) + V((-1.5, 0, 0.1)), start=a - 0.5, end=b, puffs=8, life=0.9, rise=0.7, size=0.5, drift=(-2.0, 0, 0), colour=K.SNOW)
    K.add_snow(shot, (SNOW_STAGE.x - 30, SNOW_STAGE.x + 30, -8, 12), 420, top=8.0, glow=False)


# ================================================================ stinger ==
BEACH = V((500, 0, 0))


def make_flamingo(where, facing):
    """A flamingo from simple shapes, standing on one leg. Returns (body, neck): turn the neck to make it look about."""
    s = fs.Set()
    s.stick((0.02, 0.05, 0), (0.0, 0.05, 0.88), 0.016, 0.02, PINK, 6)                 # the standing leg
    s.ball((0.0, 0.05, 0.47), (0.03, 0.03, 0.03), PINK)
    s.box((0.07, 0.05, 0.012), (0.2, 0.14, 0.02), PINK, taper=(1, 1))
    s.stick((0.0, -0.06, 0.9), (0.16, -0.06, 0.62), 0.02, 0.016, PINK, 6)             # the other one, tucked up
    s.stick((0.16, -0.06, 0.62), (-0.06, -0.06, 0.66), 0.016, 0.014, PINK, 6)
    s.ball((0, 0, 1.0), (0.33, 0.19, 0.2), PINK)
    s.ball((-0.2, 0, 1.03), (0.26, 0.15, 0.13), (1.0, 0.5, 0.62, 1))
    for i, dy in enumerate((-0.07, 0, 0.07)):
        s.ball((-0.42, dy, 1.0 - 0.02 * abs(i - 1)), (0.16, 0.04, 0.035), (0.95, 0.3, 0.45, 1), rotation=(0, 20, 0))
    for side in (-1, 1):
        s.ball((-0.02, 0.17 * side, 1.02), (0.25, 0.04, 0.13), (1.0, 0.36, 0.5, 1))
    body = s.build("Flamingo")
    body.location, body.rotation_euler, body.scale = where, (0, 0, facing), (0.72,) * 3
    n = fs.Set()
    points = [(0, 0, 0), (0.16, 0, 0.12), (0.2, 0, 0.36), (0.08, 0, 0.6), (0.1, 0, 0.84), (0.2, 0, 0.98)]     # an S, of course
    for a, b in zip(points, points[1:]):
        n.stick(a, b, 0.045, 0.04, PINK, 8)
        n.ball(b, (0.042, 0.042, 0.042), PINK)
    n.ball((0.24, 0, 1.0), (0.085, 0.07, 0.07), PINK)
    n.stick((0.3, 0, 1.0), (0.42, 0, 0.95), 0.04, 0.035, (1.0, 0.8, 0.75, 1), 8)
    n.stick((0.42, 0, 0.95), (0.47, 0, 0.84), 0.035, 0.012, INK, 8)
    for side in (-1, 1):
        n.ball((0.27, 0.06 * side, 1.02), (0.022, 0.012, 0.022), K.YELLOW)
        n.ball((0.275, 0.068 * side, 1.02), (0.01, 0.008, 0.01), INK)
    n.ball((0.23, 0, 1.065), (0.13, 0.125, 0.01), PAPER)                              # a hat. Naturally.
    n.ball((0.23, 0, 1.095), (0.075, 0.07, 0.045), PAPER)
    n.ball((0.23, 0, 1.075), (0.078, 0.073, 0.012), PINK)
    neck = n.build("FlamingoNeck")
    neck.parent = body
    neck.location = (0.26, 0, 1.08)
    return body, neck


def add_palm(s, x, y, height, lean, seed):
    rng = random.Random(seed)
    top = V((x + lean, y, height))
    for i in range(5):
        a, b = V((x, y, 0)).lerp(top, (i / 5) ** 1.3), V((x, y, 0)).lerp(top, ((i + 1) / 5) ** 1.3)
        a.z, b.z = height * i / 5, height * (i + 1) / 5
        s.stick(a, b, 0.2 - 0.02 * i, 0.18 - 0.02 * i, (0.50, 0.36, 0.20, 1), 8)
    for i in range(9):
        a = 2 * math.pi * i / 9 + rng.uniform(-0.2, 0.2)
        mid = top + V((1.2 * math.cos(a), 1.2 * math.sin(a), 0.35))
        tip = top + V((2.5 * math.cos(a), 2.5 * math.sin(a), -0.7 + rng.uniform(-0.3, 0.2)))
        s.stick(top, mid, 0.07, 0.2, (0.12, 0.50, 0.16, 1), 5)
        s.stick(mid, tip, 0.2, 0.02, (0.16, 0.58, 0.18, 1), 5)
    for i in range(3):
        s.ball(top + V((0.2 * math.cos(2.1 * i), 0.2 * math.sin(2.1 * i), -0.2)), (0.14, 0.14, 0.15), (0.35, 0.22, 0.10, 1))


def beach_set():
    """Somewhere tropical: sand, sea, palms, a sun lounger, and a small table with a red telephone on it."""
    s = fs.Set()
    B = BEACH
    rng = random.Random(14)
    s.box(B + V((0, -30, -0.05)), (400, 90, 0.1), SAND)
    s.box(B + V((0, 215, -0.12)), (900, 400, 0.1), SEA)
    s.box(B + V((0, 16.5, -0.06)), (400, 3.0, 0.1), (0.75, 0.90, 0.95, 1))            # surf
    s.box(B + V((0, 19.5, -0.08)), (400, 3.0, 0.1), (0.25, 0.65, 0.80, 1))
    for _ in range(26):
        x, y = rng.uniform(-30, 30), rng.uniform(-12, 12)
        if abs(x) > 4 or abs(y) > 3:
            s.ball(B + V((x, y, 0)), (rng.uniform(1, 3), rng.uniform(0.8, 2), rng.uniform(0.06, 0.16)), (0.96, 0.84, 0.58, 1))
    for x, y, h, lean, seed in ((-4.6, 4.5, 5.5, 1.0, 1), (5.8, 6.0, 6.5, -1.2, 2), (-9.5, 8.0, 5.0, 0.6, 3), (10.5, 3.5, 5.8, 0.9, 4), (-14, 2.5, 6.2, -0.8, 5)):
        add_palm(s, B.x + x, y, h, lean, seed)
    table = B + V((0.9, 0, 0))                                                        # the table
    s.stick(table, table + V((0, 0, 0.68)), 0.035, 0.035, K.TRIM, 8)
    s.stick(table, table + V((0, 0, 0.03)), 0.2, 0.18, K.TRIM, 14)
    s.stick(table + V((0, 0, 0.68)), table + V((0, 0, 0.71)), 0.4, 0.4, K.TRIM, 20)
    glass = table + V((-0.22, 0.14, 0.71))
    s.stick(glass, glass + V((0, 0, 0.2)), 0.04, 0.06, (1.0, 0.6, 0.15, 1), 10)
    s.stick(glass + V((0.02, 0, 0.1)), glass + V((0.08, 0, 0.34)), 0.006, 0.006, K.PLANK, 4)
    s.stick(glass + V((0.08, 0, 0.3)), glass + V((0.08, 0, 0.36)), 0.09, 0.005, K.CANDY, 8)
    chair = B + V((2.5, 0.5, 0))                                                      # the lounger and its umbrella
    for i in range(7):
        s.box(chair + V((-0.75 + 0.25 * i, 0, 0.3)), (0.2, 0.7, 0.05), (K.TRIM, (0.1, 0.5, 0.75, 1))[i % 2])
    for i in range(4):
        s.box(chair + V((0.95 + 0.17 * i, 0, 0.38 + 0.17 * i)), (0.24, 0.7, 0.05), (K.TRIM, (0.1, 0.5, 0.75, 1))[i % 2])
    for dx in (-0.7, 0.7):
        for dy in (-0.3, 0.3):
            s.stick(chair + V((dx, dy, 0)), chair + V((dx, dy, 0.3)), 0.025, 0.025, K.PLANK, 6)
    pole = B + V((3.4, 1.6, 0))
    s.stick(pole, pole + V((0, 0, 2.5)), 0.03, 0.03, K.TRIM, 8)
    for i in range(4):
        s.stick(pole + V((0, 0, 2.2 + 0.1 * i)), pole + V((0, 0, 2.3 + 0.1 * i)), 1.6 - 0.4 * i, 1.2 - 0.4 * i + 0.02, (K.CANDY, K.TRIM)[i % 2], 16)
    ball = B + V((-2.6, -1.2, 0.3))
    s.ball(ball, (0.3, 0.3, 0.3), K.TRIM)
    for i, colour in enumerate((K.CANDY, K.GOLD, (0.1, 0.5, 0.75, 1))):
        s.ball(ball, (0.305, 0.305, 0.1), colour, rotation=(60 * i, 30, 0))
    castle = B + V((-1.9, 1.6, 0))                                                    # a sandcastle with a flag
    s.box(castle + V((0, 0, 0.2)), (0.9, 0.9, 0.4), (0.86, 0.72, 0.44, 1), 0.3, taper=(0.85, 0.85))
    for dx, dy in ((-0.35, -0.35), (0.35, -0.35), (-0.35, 0.35), (0.35, 0.35)):
        s.stick(castle + V((dx, dy, 0)), castle + V((dx, dy, 0.6)), 0.14, 0.12, (0.86, 0.72, 0.44, 1), 8)
        s.stick(castle + V((dx, dy, 0.6)), castle + V((dx, dy, 0.8)), 0.15, 0.01, (0.80, 0.66, 0.40, 1), 8)
    s.stick(castle + V((0, 0, 0.4)), castle + V((0, 0, 1.0)), 0.012, 0.012, K.PLANK, 4)
    s.box(castle + V((0.12, 0, 0.92)), (0.24, 0.02, 0.14), K.CANDY)
    board = B + V((-6.0, 2.0, 0))                                                     # a surfboard, a starfish, a boat far out
    s.ball(board + V((0, 0, 1.1)), (0.3, 0.06, 1.2), (0.1, 0.7, 0.65, 1), rotation=(0, 8, 0))
    s.ball(board + V((0, -0.05, 1.1)), (0.06, 0.03, 1.1), K.TRIM, rotation=(0, 8, 0))
    for i in range(5):
        a = 2 * math.pi * i / 5
        s.stick(B + V((0.2, -1.9, 0.02)), B + V((0.2 + 0.2 * math.cos(a), -1.9 + 0.2 * math.sin(a), 0.02)), 0.05, 0.015, (1.0, 0.5, 0.25, 1), 5)
    boat = B + V((-22, 80, 0))
    s.box(boat + V((0, 0, 0.6)), (7, 2, 1.2), K.TRIM, taper=(1.2, 1))
    s.box(boat + V((0.5, 0, 5)), (0.2, 0.2, 8), K.PLANK)
    s.box(boat + V((-1.3, 0, 4.6)), (3.4, 0.1, 6.5), K.CANDY, taper=(0.05, 1))
    island = B + V((70, 230, 0))
    s.ball(island, (40, 20, 9), (0.2, 0.5, 0.25, 1))
    s.box(island + V((5, 0, 8)), (22, 16, 16), (0.45, 0.38, 0.3, 1), taper=(0.3, 0.3))
    for _ in range(9):
        x, y = rng.uniform(-200, 200), rng.uniform(220, 380)
        w = rng.uniform(18, 40)
        s.ball(B + V((x, y, rng.uniform(40, 90))), (w, w * 0.6, w * 0.25), (0.98, 0.98, 1.0, 1))
    s.build("Beach")
    return table


def shot_stinger(shot):
    """The base gets its thank-you present. Somewhere warm, a telephone rings."""
    cut, drop, unwrap = 5.6, 1.2, 3.0
    calm_world()
    f1.base_set()
    table = beach_set()
    sun = fs.add_lighting((0.01, 0.012, 0.02, 1), 1.0, (0.25, 0.35, -1), 1.2, (0.7, 0.8, 1.0))
    for frame in range(1, round(shot.seconds * FPS) + 2):                           # the base is underground; the beach is not
        day = shot.story((frame - 1) / FPS) >= cut
        sun.data.energy, sun.data.color = (2.6, (1.0, 0.95, 0.85)) if day else (1.2, (0.7, 0.8, 1.0))
        sun.data.keyframe_insert("energy", frame=frame)
        sun.data.keyframe_insert("color", frame=frame)
    dome = K.glow_set(lambda g: g.ball(BEACH, (430, 430, 430), PAPER), "TropicalSky", (0.30, 0.60, 0.95, 1), 0.75)   # the beach has its own sky
    dome.visible_shadow = False

    # the Agent and two colleagues
    agent = fs.make_agent()
    for i, (pos, facing) in enumerate((((-5.4, -2.1), HALF), ((5.4, -2.1), HALF))):
        shot.actor(fs.clone(agent), f1.agent_actor(pos, facing, "type", unwrap + 0.3 + 0.3 * i, (0, 0), seed=i))
    post = V((0, 0.35, 0.9))                                                        # where the parcel lands on the briefing table

    def agent_act(pose, t):
        pose.pop("Net", None)
        jump = math.sin(math.pi * ramp(t, drop + 0.3, drop + 0.7))                   # the parcel arrives
        pose["lift"] = pose.get("lift", 0) + 0.12 * jump
        lean = pulse(t, 1.9, 5.3, 0.4)
        add_turn(pose, "Spine", pitch=-0.3 * lean)
        add_turn(pose, "Head", pitch=-0.35 * lean - 0.25 * pulse(t, 3.3, 5.6, 0.3), yaw=0.25 * math.sin(5 * t) * pulse(t, 3.5, 4.3, 0.2))
        poke = pulse(t, 4.4, 5.2, 0.15)                                             # he tests it with one finger
        if poke:
            pose["UpperArm_R"] = (1.05 * poke + 0.1 * poke * math.sin(18 * t), 0.2 * poke, 1.25 - 0.3 * poke)
            pose["ForeArm_R"] = (0, 0.4 * poke, 0)
        return pose
    shot.actor(agent, f1.farmer_actor(at=(0.1, 2.2, 0), heading=-HALF, extra=agent_act))

    gift = fs.Set()
    K.add_gift(gift, 0, 0, 0, 0.62, K.ELF_GREEN, K.CANDY, 0.3)
    gift.box((0.18, -0.32, 0.25), (0.22, 0.01, 0.14), PAPER, 0.3)
    fall = lambda t: 4.9 - (4.9 - 0.0) * ramp(t, drop - 0.5, drop) ** 2 + 0.18 * math.sin(math.pi * ramp(t, drop, drop + 0.3))
    animate(shot, gift.build("Parcel"), lambda t: dict(at=post + V((0, 0, fall(t))), rot=(0, 0, 0.2 * math.sin(20 * t) * pulse(t, 2.5, unwrap, 0.1)),
                                                       scale=1.0 if drop - 0.5 <= t < unwrap else 0.0))
    cake = fs.Set()
    fruitcake(cake, 0, 0, 0, 1.4, 0.3)
    K.show(shot, animate(shot, cake.build("Fruitcake"), lambda t: dict(at=post)), start=unwrap)
    shot.poof(post + V((0, 0, 0.25)), unwrap, count=8, size=0.3, reach=0.8, colour=K.CANDY, life=0.7)

    # the beach: the phone, and who hears it
    ringer = fs.Set()
    ringer.box((0, 0, 0.06), (0.36, 0.24, 0.12), RED)
    ringer.box((0, 0, 0.17), (0.42, 0.08, 0.07), RED)
    ringer.stick((-0.21, 0, 0.17), (-0.21, 0, 0.1), 0.06, 0.06, RED, 8)
    ringer.stick((0.21, 0, 0.17), (0.21, 0, 0.1), 0.06, 0.06, RED, 8)
    ringer.stick((0, -0.125, 0.06), (0, -0.13, 0.06), 0.07, 0.07, K.TRIM, 12)
    rings = [(6.0, 7.0), (7.7, 8.7), (9.4, 10.4), (11.1, 12.1)]
    ringing = lambda t: math.sin(46 * t) * max([1.0 for a, b in rings if a <= t < b] or [0.0])
    animate(shot, ringer.build("RedPhone"), lambda t: dict(at=table + V((0.08, -0.05, 0.71 + 0.012 * abs(ringing(t)))), rot=(0.07 * ringing(t), 0.05 * ringing(t), 0.25)))
    stand = BEACH + V((-0.45, 0.25, 0))
    bird, neck = make_flamingo(stand, 0.5)
    hear, turn_cam, back = 7.9, 9.3, 10.5

    def neck_state(t):
        yaw = 1.5 * (1 - ramp(t, hear, hear + 0.35)) - 0.75 * ramp(t, hear, hear + 0.35)           # out to sea, then: the phone
        yaw += -1.3 * pulse(t, turn_cam, back, 0.25)                                               # then us
        dip = 0.35 * ramp(t, hear + 0.3, hear + 0.8) * (1 - pulse(t, turn_cam, back, 0.25)) + 0.08 * math.sin(2 * t)
        jolt = 0.25 * math.sin(math.pi * ramp(t, hear, hear + 0.3))
        return dict(at=(0.26, 0, 1.08 + 0.06 * jolt), rot=(0.12 * math.sin(3.3 * t) * pulse(t, back + 0.3, 12.2, 0.3), dip, yaw))
    animate(shot, neck, neck_state)
    animate(shot, bird, lambda t: dict(at=stand + V((0, 0, 0.05 * math.sin(math.pi * ramp(t, hear, hear + 0.3)))), rot=(0, 0.03 * math.sin(1.3 * t), 0.5)))

    def master(t):
        if t < cut:
            return V((0.6, -7.8 + 0.8 * ramp(t, 0, cut), 2.7))
        return BEACH + V((1.3, -7.6 + 1.6 * ramp(t, cut, 12), 1.45))
    shot.camera(master, lambda t: V((0.2, 1.2, 1.6)) if t < cut else BEACH + V((0.6, 0.6, 1.05)), lens=32)
    shot.cut(drop + 0.5, unwrap - 0.1, (1.5, -2.3, 1.75), post + V((0, 0, 0.3)), lens=50)
    shot.cut(unwrap - 0.1, cut, lambda t: V((1.1 - 0.2 * ramp(t, unwrap, cut), -2.5, 1.45)), (0.1, 1.2, 1.45), lens=42)
    shot.cut(hear - 0.6, back + 0.6, lambda t: BEACH + V((1.2, -2.9 + 0.3 * ramp(t, hear, back), 1.05)), BEACH + V((0.3, 0.1, 1.15)), lens=42)
    shot.caption("DOG WILL RETURN", back + 0.3, 13, y=-0.36, size=0.1, colour=YELLOW, keep=True)


# ================================================================ credits ==
def shot_credits(shot):
    """The roll, beside a lit tree in the snow. One last visitor."""
    calm_world()
    s = fs.Set()
    K.snow_ground(s, 30, (-40, 40, 8, 60), seed=12, colour=K.SNOW)
    rng = random.Random(6)
    for _ in range(34):
        x, y = rng.uniform(-45, 45), rng.uniform(13, 60)
        K.add_tree(s, x, y, rng.uniform(3, 7))
    for i in range(10):
        w = rng.uniform(30, 55)
        s.box((-150 + 34 * i, 150, 0), (w, w, rng.uniform(30, 60)), K.SNOW_SHADE, 0.3 * i, taper=(0.15, 0.15))
    tree_at = V((-3.0, 5.0, 0))
    for i, (dx, dy, size, colour) in enumerate(((1.5, -1.6, 0.7, K.CANDY), (-1.6, -1.5, 0.55, (0.15, 0.3, 0.7, 1)), (2.0, -0.6, 0.5, K.ELF_GREEN),
                                                (-0.4, -2.1, 0.45, K.GOLD), (-2.3, -0.6, 0.8, K.CANDY))):
        K.add_gift(s, tree_at.x + dx, tree_at.y + dy, 0, size, colour, K.TRIM if colour == K.GOLD else K.GOLD, 0.4 * i)
    plate = V((-0.9, -2.6, 0))
    s.stick(plate, plate + V((0, 0, 0.3)), 0.3, 0.34, K.PLANK, 10)                    # a stump, with the cake on it
    s.stick(plate + V((0, 0, 0.3)), plate + V((0, 0, 0.33)), 0.36, 0.34, K.SNOW, 12)
    fruitcake(s, plate.x, plate.y, 0.33, 1.2, 0.4)
    s.ball((0.15, -2.8, 0), (0.9, 0.7, 0.2), K.SNOW)
    s.build("CreditsSnow")
    K.polar_light("night")
    K.aurora(stars=120)
    K.christmas_tree(tree_at.x, tree_at.y, 6.2, True)
    K.add_lamp(tree_at + V((1.5, -2.5, 3.0)), 500, (1.0, 0.8, 0.5))
    K.add_lamp((0, -3.5, 2.2), 160, (0.8, 0.9, 1.0))

    up, look, down = 14.6, 16.4, 18.6
    dog_at, tux_at, hole = V((-1.85, -1.7, 0)), V((-1.15, -1.0, 0)), V((0.15, -2.8, 0))
    dog = K.make_dog()

    def offer(pose, t):
        k = pulse(t, look + 0.4, down + 0.3, 0.3)                                    # "go on. Have some."
        f1.turkey_present(pose, 0.8 * k)
        shiver(0.6)(pose, t)
        return pose
    to_hole = K.yaw_to(dog_at, -0.5, hole)
    shot.actor(dog, K.turkey_actor(at=dog_at, heading=-0.5, extra=offer, seed=0.3, startle=up + 0.2, talk=[(16.8, 18.2), (19.6, 20.4)],
                                   worry=lambda t: 0.2 - 0.6 * pulse(t, look, down, 0.3) + 0.5 * pulse(t, down, 21, 0.3),
                                   look=lambda t: 0.6 * math.sin(0.5 * t) * (1 - ramp(t, up, up + 0.3)) + to_hole * pulse(t, up + 0.2, down + 0.6, 0.2)
                                   + 1.0 * pulse(t, down + 0.8, 24.5, 0.3)))
    tux = K.make_tuxedo()
    shot.actor(tux, K.person(at=tux_at, heading=-0.9, talk=[(20.8, 21.4)],
                             arms=lambda pose, t: add_turn(pose, "Head", pitch=0.35 * (1 - ramp(t, up, up + 0.4)) - 0.15 * pulse(t, 20.8, 21.4, 0.15)),
                             look=lambda t: 0.9 * (1 - ramp(t, up, up + 0.4)) + K.yaw_to(tux_at, -0.9, hole) * pulse(t, up + 0.3, down + 0.8, 0.2)))
    scope, lens = make_periscope()

    def scope_turn(t):
        to_dog = math.atan2(dog_at.y - hole.y, dog_at.x - hole.x)
        to_cake = math.atan2(plate.y - hole.y, plate.x - hole.x)
        return keys(t, [(0, -HALF), (up + 0.6, -HALF), (up + 1.2, to_dog), (look, to_dog), (look + 0.4, to_cake), (look + 1.3, to_cake), (look + 1.7, to_dog), (30, to_dog)])
    K.mover(shot, scope, lambda t: hole + V((0, 0, -1.4 + 1.1 * ramp(t, up, up + 0.6) * (1 - ramp(t, down, down + 0.18)))), scope_turn,
            pitch=lambda t: -0.3 * pulse(t, look + 0.4, look + 1.3, 0.2))
    shot.poof(hole + V((0, 0, 0.15)), down + 0.1, count=7, size=0.3, reach=0.7, colour=K.SNOW, life=0.7)

    cam = shot.camera(lambda t: V((0.3, -8.6 + 0.9 * ramp(t, 0, 24), 1.5)), (0.3, 5, 2.05), lens=35)
    lines = [  # (text, size, gap above, colour)
        ("SECRET AGENT TURKEY 3:", 0.062, 0.0, YELLOW), ("UNDERCOVER ON ICE", 0.085, 0.12, CYAN),
        ("Directed by", 0.042, 0.3, PAPER), ("AARON LIU", 0.085, 0.11, RED),
        ("Starring", 0.042, 0.3, PAPER),
        ("DOG  ...  a warm-weather bird", 0.046, 0.1, PAPER),
        ("TUXEDO  ...  noted", 0.046, 0.085, PAPER),
        ("KLAUS  ...  will circle back in Q1", 0.046, 0.085, PAPER),
        ("PIP  ...  fixed it with a wrench", 0.046, 0.085, PAPER),
        ("GENERAL FROST  ...  c-c-cookie", 0.046, 0.085, PAPER),
        ("THE BEARS  ...  after you. No, after you", 0.046, 0.085, PAPER),
        ("THE AGENT  ...  still has the fruitcake", 0.046, 0.085, PAPER),
        ("THE FRUITCAKE  ...  itself, since 1987", 0.046, 0.085, PAPER),
        ("No bears were harmed.\nSeveral were gift-wrapped.", 0.04, 0.32, CYAN),
        ("Made with Claude", 0.07, 0.36, YELLOW),
        ("THE END", 0.14, 0.42, RED),
    ]
    roll = K.link(bpy.data.objects.new("CreditsRoll", None))
    roll.parent = cam
    y = 0.0
    for text, size, gap, colour in lines:
        y -= gap
        holder = K.link(bpy.data.objects.new("CreditLine", None))
        holder.parent = roll
        holder.location = (0, y, 0)
        shot._text(text, size, colour, holder)
    bottom, top, hold = -0.72, -y + 0.12, 3.2
    for frame, t in shot.frames():
        k = min(max(t / (shot.seconds - hold), 0.0), 1.0)
        roll.location = (0.5, bottom + (top - bottom) * k, -2.0)
        roll.keyframe_insert("location", frame=frame)
    shot.caption("(Merry Christmas.)", shot.seconds - 2.4, shot.seconds + 1, y=-0.05, x=0.5, size=0.05, colour=CYAN, keep=True)
    K.add_snow(shot, (-9, 9, -6, 12), 480, top=7.0)


VOICE = {   # every line and sound a voice actor needs, times in seconds from the start of the shot
    "cold_open": ("The North Pole, two nights before Christmas", [
        (0.3, "SFX", "Wind. Sleigh bells, far away. Snow."),
        (1.4, "NARRATOR", "The North Pole. Two nights before Christmas."),
        (4.6, "SFX", "A deep rumble under the plaza. The paving cracks."),
        (5.0, "NARRATOR", "At Klaus Industries, everything is on schedule."),
        (7.3, "SFX", "A squeak: a periscope rises, wearing a paving slab as a hat."),
        (8.8, "NARRATOR", "Almost everything."),
        (10.5, "SFX", "The periscope ducks. Boots on snow."),
        (10.9, "ELF", "*(humming Jingle Bells, badly)*"),
        (12.4, "ELF", "Hm. Thought I heard a —"),
        (13.5, "ELF", "Nope."),
        (14.7, "SFX", "Squeak. The periscope watches him go."),
        (17.0, "BEAR", "*(whisper, from the hole)* All clear, sir."),
        (17.5, "SFX", "Goggles glint."),
        (18.3, "BEAR", "*(another, politely)* After you."),
        (19.0, "SFX", "The slab drops back. Click."),
    ]),
    "title": ("Title", [
        (0.4, "SFX", "Title sting, with sleigh bells."),
        (2.0, "NARRATOR", "Secret Agent Turkey Three: Undercover on Ice."),
        (4.0, "SFX", "Squeak. A periscope pops up and reads the title."),
    ]),
    "drop_in": ("Dog arrives at the South Pole", [
        (0.2, "SFX", "Polar wind. A parachute snaps open, high up."),
        (0.6, "NARRATOR", "The South Pole. Population: penguins."),
        (2.4, "DOG", "*(falling, wailing)* They said there'd be a beach!"),
        (5.4, "SFX", "WHUMP. Head-first into a snowdrift. Polite penguin applause."),
        (6.0, "DOG", "*(muffled, upside down in the snow)* Mmf! Mmmf mmf!"),
        (8.2, "SFX", "Pop! He somersaults out and shakes off the snow."),
        (9.4, "DOG", "*(teeth chattering)* I am a warm-weather bird."),
        (11.3, "NARRATOR", "His contact was already there."),
        (13.0, "DOG", "*(a startled gobble)*"),
        (13.6, "TUXEDO", "*(deadpan)* Agent Dog."),
        (14.7, "TUXEDO", "You're late."),
        (15.4, "DOG", "I fell out of a plane!"),
        (16.8, "TUXEDO", "Noted."),
        (17.8, "SFX", "Waddling steps; a parachute dragged through snow."),
        (19.6, "DOG", "Is it far?"),
        (20.8, "TUXEDO", "Yes."),
    ]),
    "igloo_hq": ("The briefing in the igloo", [
        (0.2, "SFX", "Office hum, typing flippers, a distant kettle."),
        (0.6, "NARRATOR", "The South Pole Branch Office. Staff: forty. Heating: none."),
        (3.2, "TUXEDO", "Three days ago, our listening post picked this up."),
        (6.6, "SFX", "Click. Radio static."),
        (7.5, "BEAR", "*(on the radio, crackly)* Borer is on schedule, General. Arrival: Christmas Eve."),
        (9.7, "BEAR", "*(radio)* Over. Sorry — after you."),
        (10.8, "BEAR", "*(a second bear, radio)* No, no. After you."),
        (12.0, "SFX", "Static off. Waddle to the map."),
        (13.6, "TUXEDO", "Polar bears. Tunnelling under the Arctic ice."),
        (15.8, "TUXEDO", "Target: Klaus Industries. The North Pole."),
        (17.0, "SFX", "Beeps: a target blinks at the top of the map."),
        (18.2, "DOG", "Bears. At the North Pole."),
        (19.55, "TUXEDO", "Yes."),
        (19.9, "DOG", "And you're all down here because...?"),
        (21.8, "SFX", "The typing stops. Every penguin turns to look at him."),
        (22.2, "TUXEDO", "It is a very long way from the bears."),
        (24.2, "SFX", "The staff nod as one. Typing resumes."),
        (24.6, "TUXEDO", "We leave at once. You will need equipment."),
        (26.3, "DOG", "*(an enormous sneeze)* Ah-CHOO!"),
        (26.9, "SFX", "An icicle drops and spears the floor beside him."),
        (27.2, "TUXEDO", "Noted."),
    ]),
    "gear_up": ("Standard issue", [
        (0.2, "SFX", "Wind. Claws ticking onto ice."),
        (1.6, "SFX", "Slip! Thud."),
        (1.8, "DOG", "Waugh!"),
        (3.0, "TUXEDO", "Standard issue. Scarf."),
        (4.6, "SFX", "Fwip: a scarf lands round his neck."),
        (4.9, "DOG", "Oh. Thank y—"),
        (5.6, "TUXEDO", "Earmuffs."),
        (7.0, "SFX", "Bonk. He spins twice round on the ice. Polite applause."),
        (9.2, "TUXEDO", "Fish."),
        (10.6, "SFX", "SPLAT. Fish to the face. He goes down flat."),
        (11.8, "DOG", "*(from the ice)* What is the fish for?"),
        (13.0, "TUXEDO", "Standard rations."),
        (14.0, "DOG", "I'm a turkey."),
        (14.9, "TUXEDO", "Noted."),
        (15.6, "SFX", "A clerk waddles out, perfectly steady, and takes the fish back."),
        (16.6, "DOG", "*(feet whirring, going backwards)* I'm fine! This is fine!"),
    ]),
    "journey": ("Pole to pole", [
        (0.2, "SFX", "Spy-movie travel sting. A red line starts up the globe."),
        (0.5, "NARRATOR", "South Pole to North Pole: twelve thousand miles."),
        (2.6, "SFX", "Sonar ping. Bubbles."),
        (3.0, "NARRATOR", "By submarine, under the ice..."),
        (5.6, "SFX", "The line ticks north."),
        (7.0, "NARRATOR", "...by aeroplane, over the clouds..."),
        (8.3, "DOG", "*(queasy)* I get airsick."),
        (9.3, "TUXEDO", "Noted."),
        (11.2, "NARRATOR", "...and the last bit by snowmobile."),
        (12.6, "DOG", "*(wind in his beak)* Are we there yet?"),
        (13.7, "TUXEDO", "No."),
        (14.3, "NARRATOR", "Next stop: Christmas."),
        (15.0, "SFX", "Chime. A star lights at the top of the world."),
    ]),
    "stinger": ("The fruitcake, and a telephone", [
        (0.2, "SFX", "The base: hum, typing."),
        (0.7, "SFX", "A parcel rattles down the chute and thuds onto the table."),
        (2.0, "AGENT", "*(reading the tag)* 'With thanks. K. Industries.'"),
        (3.0, "SFX", "Wrapping paper bursts off."),
        (3.4, "AGENT", "*(flat)* Fruitcake."),
        (4.6, "SFX", "He taps it. It clunks like a brick."),
        (5.6, "SFX", "CUT. Surf, warm breeze, steel drums far off."),
        (6.0, "SFX", "A red telephone rings."),
        (7.9, "SFX", "A flamingo in a small hat turns to look at it."),
        (9.4, "SFX", "It rings again. The flamingo looks at us."),
        (10.8, "NARRATOR", "Dog will return. Somewhere warmer."),
    ]),
    "credits": ("Credits", [
        (0.2, "SFX", "End theme with sleigh bells. Snow."),
        (14.6, "SFX", "Squeak. A periscope comes up out of the snow."),
        (14.9, "DOG", "*(a small startled gobble)*"),
        (16.8, "DOG", "Oh, it's you. Fruitcake?"),
        (17.6, "SFX", "The periscope inspects the fruitcake."),
        (18.6, "SFX", "It leaves. Very fast."),
        (19.6, "DOG", "More for us."),
        (20.8, "TUXEDO", "Noted."),
        (21.6, "NARRATOR", "The end. Merry Christmas."),
    ]),
}

SOUND = [   # (shot, seconds into shot, effect, volume 0-1, length in seconds or None)
    ("cold_open", 0.0, "wind", 0.35, 20), ("cold_open", 0.5, "sleigh_bells", 0.25, 4), ("cold_open", 0.0, "steps_snow", 0.15, 4.5),
    ("cold_open", 4.6, "rumble", 0.7, 2.2), ("cold_open", 5.5, "ice_crack", 0.9, None), ("cold_open", 6.3, "ice_crack", 0.8, None),
    ("cold_open", 7.2, "squeak", 0.6, 1.3), ("cold_open", 8.8, "squeak", 0.35, None), ("cold_open", 9.8, "squeak", 0.35, None),
    ("cold_open", 10.5, "thud", 0.6, None), ("cold_open", 10.6, "steps_snow", 0.5, 1.0), ("cold_open", 13.8, "steps_snow", 0.45, 5.0),
    ("cold_open", 14.6, "squeak", 0.5, None), ("cold_open", 16.3, "click", 0.5, None), ("cold_open", 16.8, "creak", 0.5, 0.7),
    ("cold_open", 17.5, "chime", 0.6, None), ("cold_open", 18.6, "whoosh", 0.3, None), ("cold_open", 19.0, "thud", 0.6, None),
    ("title", 0.0, "wind", 0.3, 6), ("title", 0.4, "sting", 0.8, None), ("title", 1.2, "jingle", 0.6, None), ("title", 2.0, "ice_crack", 0.5, None),
    ("title", 3.9, "squeak", 0.5, None), ("title", 4.6, "squeak", 0.3, None),
    ("drop_in", 0.0, "wind", 0.4, 22), ("drop_in", 0.3, "parachute", 0.7, None), ("drop_in", 1.7, "fall", 0.5, 3.0), ("drop_in", 4.4, "whoosh", 0.6, None),
    ("drop_in", 5.4, "thud", 0.9, None), ("drop_in", 5.7, "flap", 0.4, 2.2), ("drop_in", 6.6, "parachute", 0.4, None), ("drop_in", 8.2, "whoosh", 0.6, None),
    ("drop_in", 8.8, "steps_snow", 0.5, 0.4), ("drop_in", 9.0, "flap", 0.5, 0.8), ("drop_in", 13.0, "gobble", 0.7, None), ("drop_in", 13.6, "click", 0.4, None),
    ("drop_in", 17.6, "steps_snow", 0.5, 4.4), ("drop_in", 19.1, "slide", 0.4, 2.9),
    ("igloo_hq", 0.0, "hum", 0.3, 28), ("igloo_hq", 0.0, "steps", 0.3, 7.5), ("igloo_hq", 0.5, "beeps", 0.25, 2.5), ("igloo_hq", 6.6, "click", 0.7, None),
    ("igloo_hq", 6.7, "radio_static", 0.5, 5.3), ("igloo_hq", 12.0, "click", 0.6, None), ("igloo_hq", 12.1, "steps", 0.5, 1.4), ("igloo_hq", 13.6, "beeps", 0.4, 3.4),
    ("igloo_hq", 15.0, "steps", 0.25, 6.4), ("igloo_hq", 17.0, "alarm_bells", 0.35, 1.0), ("igloo_hq", 21.8, "squeak", 0.4, None), ("igloo_hq", 24.2, "click", 0.4, None),
    ("igloo_hq", 26.3, "whoosh", 0.7, None), ("igloo_hq", 26.6, "ice_crack", 0.6, None), ("igloo_hq", 26.9, "thud", 0.8, None), ("igloo_hq", 26.95, "gobble", 0.6, None),
    ("gear_up", 0.0, "wind", 0.35, 18), ("gear_up", 0.0, "steps", 0.5, 1.6), ("gear_up", 1.6, "slide", 0.7, 1.0), ("gear_up", 1.9, "thud", 0.8, None),
    ("gear_up", 2.4, "cheer", 0.25, 1.0), ("gear_up", 3.9, "whoosh", 0.5, None), ("gear_up", 4.6, "flap", 0.5, 0.3), ("gear_up", 6.3, "whoosh", 0.5, None),
    ("gear_up", 7.0, "bonk", 0.7, None), ("gear_up", 7.1, "slide", 0.7, 1.5), ("gear_up", 8.7, "cheer", 0.25, 1.2), ("gear_up", 9.9, "whoosh", 0.5, None),
    ("gear_up", 10.6, "splat", 0.9, None), ("gear_up", 10.9, "thud", 0.8, None), ("gear_up", 11.3, "cheer", 0.25, 1.2), ("gear_up", 14.4, "steps", 0.4, 2.0),
    ("gear_up", 16.4, "squeak", 0.4, None), ("gear_up", 16.0, "flap", 0.5, 2.0), ("gear_up", 16.2, "slide", 0.5, 1.8),
    ("journey", 0.2, "sting", 0.7, None), ("journey", 0.3, "beeps", 0.3, 2.3), ("journey", 2.6, "sub_ping", 0.8, None), ("journey", 2.6, "hum", 0.5, 2.8),
    ("journey", 4.2, "sub_ping", 0.6, None), ("journey", 5.4, "beeps", 0.3, 1.6), ("journey", 7.0, "engine", 0.7, 2.8), ("journey", 7.0, "wind", 0.4, 2.8),
    ("journey", 9.8, "beeps", 0.3, 1.4), ("journey", 11.2, "snowmobile", 0.8, 2.8), ("journey", 11.4, "sleigh_bells", 0.3, 2.4), ("journey", 14.0, "beeps", 0.3, 1.0),
    ("journey", 15.0, "chime", 0.8, None), ("journey", 15.1, "jingle", 0.6, None),
    ("stinger", 0.0, "hum", 0.35, 5.6), ("stinger", 0.7, "cart", 0.5, 0.5), ("stinger", 1.2, "thud", 0.8, None), ("stinger", 1.5, "squeak", 0.3, None),
    ("stinger", 3.0, "wrap", 0.7, None), ("stinger", 4.6, "bonk", 0.8, None), ("stinger", 4.9, "bonk", 0.6, None), ("stinger", 5.6, "wind", 0.2, 6.4),
    ("stinger", 6.0, "ring", 0.8, 1.0), ("stinger", 7.7, "ring", 0.8, 1.0), ("stinger", 7.9, "squeak", 0.4, None), ("stinger", 9.4, "ring", 0.8, 1.0),
    ("stinger", 10.8, "sting", 0.7, None), ("stinger", 11.1, "ring", 0.8, 0.9),
    ("credits", 0.0, "wind", 0.2, 24), ("credits", 0.5, "sleigh_bells", 0.3, 6), ("credits", 8.0, "jingle", 0.3, None), ("credits", 14.6, "squeak", 0.6, None),
    ("credits", 14.8, "gobble", 0.5, None), ("credits", 16.4, "squeak", 0.4, None), ("credits", 18.0, "squeak", 0.4, None), ("credits", 18.6, "whoosh", 0.7, None),
    ("credits", 18.7, "snowball", 0.5, None), ("credits", 21.6, "chime", 0.6, None), ("credits", 22.0, "sleigh_bells", 0.4, 2.0),
]
