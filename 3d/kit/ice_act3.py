"""
ACT 3 of SECRET AGENT TURKEY 3: UNDERCOVER ON ICE - inside the bears' glacier base.

snowman, ice_slide, bear_base, eavesdrop, chase_base, mine_cart, borer_launch.
Sets: glacier_night() (the entrance at night), ice_tube() (the slide), cavern_set() (the Borer hall,
shared by bear_base, eavesdrop and borer_launch), corridor_set() and mine_set().
"""

import math
import random

import bpy
from mathutils import Vector

import ice_kit as K

V = Vector
fs, f1 = K.fs, K.f1
ramp, pulse, blend, add_turn, Path, off = K.ramp, K.pulse, K.blend, K.add_turn, K.Path, K.off
FPS = 24
HALF_PI = math.pi / 2
WHITE_GLOW = (0.85, 0.95, 1.0, 1)
WARM_GLOW = (1.0, 0.75, 0.35, 1)
FLOOR_ICE = (0.50, 0.70, 0.88, 1)
NAVY = (0.04, 0.07, 0.15, 1)


# ---------------------------------------------------------------- helpers --
def place(shot, obj, fn):
    """Keyframe a prop on every frame. fn(t) -> (location, (roll, pitch_down, heading)): the turns are applied
    roll first, then pitch about the prop's own sideways axis, then heading, so a banked or climbing prop
    can also face any way (K.mover only gets that right while heading is 0)."""
    obj.rotation_mode = "XYZ"
    for frame in range(1, round(shot.seconds * FPS) + 2):
        where, turn = fn(shot.story((frame - 1) / FPS))
        obj.location, obj.rotation_euler = V(where), turn
        obj.keyframe_insert("location", frame=frame)
        obj.keyframe_insert("rotation_euler", frame=frame)
    return obj


def turned(point, heading):
    """A point given in a character's own frame (x forward), turned to face `heading`."""
    c, s = math.cos(heading), math.sin(heading)
    return V((point[0] * c - point[1] * s, point[0] * s + point[1] * c, point[2]))


def lerp(a, b, k):
    return a + (b - a) * k


def steps(t, table):
    """Piecewise-linear value from [(time, value), ...]."""
    if t <= table[0][0]:
        return table[0][1]
    for (t0, a), (t1, b) in zip(table, table[1:]):
        if t <= t1:
            return a + (b - a) * (t - t0) / max(t1 - t0, 1e-6)
    return table[-1][1]


def glow_text(body, location, size, rotation=(HALF_PI, 0, 0), colour=(1.0, 0.85, 0.3, 1), strength=1.6):
    return fs.add_text(body, location, size, fs.glow_material("Sign_" + body[:8], colour, strength), rotation=rotation)


def shards(s, x0, y0, x1, y1, inward, height, rng, step=3.2, depth=(1.2, 2.6), caps=False, low=0.35):
    """Jagged ice buttresses along a wall line. inward: unit normal (nx, ny) pointing into the room."""
    count = max(1, int(math.hypot(x1 - x0, y1 - y0) / step))
    for i in range(count + 1):
        k = i / count
        d, h, w = rng.uniform(*depth), height * rng.uniform(low, 1.0), step * rng.uniform(1.0, 1.5)
        x, y = lerp(x0, x1, k) + inward[0] * d / 2, lerp(y0, y1, k) + inward[1] * d / 2
        size = (w, d, h) if abs(inward[1]) > 0.5 else (d, w, h)
        taper = (rng.uniform(0.35, 0.8), rng.uniform(0.35, 0.8))
        s.box((x, y, h / 2), size, K.mix(K.ICE, K.ICE_DEEP, rng.uniform(0.1, 1.0)), taper=taper)
        if caps:
            s.box((x, y, h + 0.12), (size[0] * taper[0] * 1.05, size[1] * taper[1] * 1.05, 0.3), K.SNOW)


def icicles(s, spots, top, rng, length=(0.8, 2.6)):
    for x, y in spots:
        n = rng.uniform(*length)
        s.stick((x, y, top), (x, y, top - n), 0.11 * n + 0.08, 0.01, K.mix(K.ICE, WHITE_GLOW, rng.uniform(0, 0.6)), 6)


def crate(s, x, y, z=0.0, size=1.0, turn=0.0, colour=f1.CRATE):
    s.box((x, y, z + size / 2), (size, size, size), colour, turn)
    for dz in (0.12, 0.88):
        s.box((x, y, z + size * dz), (size * 1.04, size * 1.04, size * 0.1), K.LEATHER, turn)
    s.box((x, y, z + size / 2), (size * 1.03, size * 0.12, size * 0.9), K.LEATHER, turn)
    s.box((x, y, z + size / 2), (size * 0.12, size * 1.03, size * 0.9), K.LEATHER, turn)


def drum(s, x, y, colour=K.CANDY, z=0.0):
    s.stick((x, y, z), (x, y, z + 1.1), 0.36, 0.36, colour, 12)
    for dz in (0.3, 0.8):
        s.stick((x, y, z + dz), (x, y, z + dz + 0.06), 0.38, 0.38, K.STEEL_DARK, 12)
    s.stick((x, y, z + 1.1), (x, y, z + 1.13), 0.33, 0.33, K.STEEL, 12)


def hazard(s, start, end, width=0.25, count=None, flat=True):
    """A yellow-and-black striped line of blocks between two points (floor edge, door frame)."""
    a, b = V(start), V(end)
    count = count or max(2, round((b - a).length / 0.6))
    for i in range(count):
        p = a.lerp(b, (i + 0.5) / count)
        d = (b - a) / count
        size = (max(abs(d.x), width), max(abs(d.y), width), max(abs(d.z), 0.05 if flat else width))
        s.box(p, size, K.YELLOW if i % 2 else K.GEAR)


def floodlight(s, glows, x, y, height, aim, energy, colour=(0.8, 0.9, 1.0)):
    """A mast with a lamp head. glows collects (centre, size) of the lit faces. Adds a spot lamp."""
    s.stick((x, y, 0), (x, y, height), 0.1, 0.07, K.STEEL_DARK, 8)
    s.box((x, y, 0.1), (0.7, 0.7, 0.2), K.STEEL_DARK)
    for side in (-1, 1):
        s.stick((x + 0.3 * side, y + 0.3, 0.1), (x, y, height * 0.35), 0.035, 0.035, K.STEEL_DARK, 6)
    a = V(aim).normalized()
    head = V((x, y, height + 0.15))
    s.box(head, (0.7, 0.7, 0.45), K.GEAR)
    glows.append((head + a * 0.33, (0.5, 0.5, 0.3)))
    if energy:
        lamp = K.add_lamp(head + a * 0.6, energy, colour, "SPOT", a)
        lamp.data.spot_size = 1.5
        lamp.data.spot_blend = 0.6


def prone(pose, k=1.0):
    """Tuxedo on his belly, flippers back, chin up: the penguin way to travel."""
    flat = dict(pose, Hips=(-1.45, 0, 0), lift=-0.6, Head=(1.0, 0, 0), Neck=(0.35, 0, 0), Spine=(0, 0, 0),
                Thigh_L=(0, 0, 0), Thigh_R=(0, 0, 0), Shin_L=(0, 0, 0), Shin_R=(0, 0, 0),
                UpperArm_L=(0, 0, -1.15), UpperArm_R=(0, 0, 1.15), ForeArm_L=(0, 0, 0), ForeArm_R=(0, 0, 0))
    return blend(pose, flat, k)


def arms_up(pose, k, t=0.0, wave=0.0):
    """Both arms in the air (a cheer, a fright)."""
    w = wave * math.sin(11 * t)
    return blend(pose, dict(pose, UpperArm_L=(0, 0, 0.95 + w), UpperArm_R=(0, 0, -0.95 + w),
                            ForeArm_L=(0, 0, 0), ForeArm_R=(0, 0, 0)), k)


def point_arm(pose, k, side="R", lift=0.0):
    sign = 1 if side == "R" else -1
    return blend(pose, {**pose, f"UpperArm_{side}": (1.25, 0, sign * (1.2 - lift)), f"ForeArm_{side}": (0, 0, 0)}, k)


def fallen(pose, k):
    return blend(pose, dict(pose, lift=-0.55, Hips=(-1.45, 0, 0), Head=(0.6, 0, 0), UpperArm_L=(0.3, 0, 0.6),
                            UpperArm_R=(0.3, 0, -0.6), Thigh_L=(0.15, 0, 0), Thigh_R=(-0.1, 0, 0),
                            Shin_L=(0, 0, 0), Shin_R=(0, 0, 0), ForeArm_L=(0, 0, 0), ForeArm_R=(0, 0, 0)), k)


def tucked(pose_at, until=None):
    """Dog inside the snowman: tail fan shrunk away and wings held shut so nothing pokes out of the snow."""
    def act(t):
        pose = pose_at(t)
        hidden = until is None or t < until
        if hidden:
            for side, s in K.SIDES:
                pose[f"Wing1_{s}"] = (f1.FOLD[0], f1.FOLD[1] * side, 0)
            pose["fold"] = 1.0
        pose = f1.finish_pose(pose)
        if hidden:
            pose.setdefault("scale", {})["Tail"] = 0.05
        return pose
    return act


# ----------------------------------------------------- the snowman disguise --
SNOW_HEAD = (-0.02, 0.0, 1.16)          # centre of the top snowball, in Dog's own frame
SNOW_HEAD_R = 0.23


def make_snowman():
    """Dog's disguise, as two rigid props facing +X with their origin at Dog's feet: (body, head).
    Two big snowballs with twig arms and coal buttons hide his body (his face looks out of the front of the
    middle one); the third, with the carrot, the coal eyes and a spare fedora, sits on top and can roll away."""
    b = fs.Set()
    b.ball((-0.10, 0, 0.37), (0.52, 0.48, 0.41), K.SNOW)
    b.ball((-0.07, 0, 0.72), (0.30, 0.33, 0.27), K.SNOW)
    for z, x in ((0.50, 0.385), (0.36, 0.42), (0.22, 0.395)):
        b.ball((x, 0, z), (0.035, 0.035, 0.035), K.INK)                          # coal buttons
    for side in (-1, 1):
        b.stick((0.05, 0.27 * side, 0.78), (0.10, 0.62 * side, 0.98), 0.022, 0.014, K.LEATHER, 6)   # twig arms
        b.stick((0.09, 0.50 * side, 0.91), (0.17, 0.60 * side, 1.06), 0.012, 0.008, K.LEATHER, 5)
        b.stick((0.09, 0.50 * side, 0.91), (0.02, 0.63 * side, 0.90), 0.012, 0.008, K.LEATHER, 5)
    body = b.build("SnowmanBody")
    h = fs.Set()
    r = SNOW_HEAD_R
    h.ball((0, 0, 0), (r, r, r), K.SNOW)
    h.stick((r * 0.9, 0, -0.01), (r + 0.24, 0, -0.03), 0.04, 0.008, (1.0, 0.45, 0.05, 1), 8)   # carrot
    for side in (-1, 1):
        h.ball((r * 0.86, 0.085 * side, 0.09), (0.03, 0.03, 0.03), K.INK)        # coal eyes
    for i in range(5):                                                           # a coal smile
        a = -0.5 + 0.25 * i
        h.ball((r * 0.9 * math.cos(a), r * 0.9 * math.sin(a), -0.10 - 0.02 * math.cos(2.4 * a)), (0.018,) * 3, K.INK)
    h.ball((0, 0, r * 0.88), (0.21, 0.20, 0.016), K.INK)                         # the spare fedora
    h.ball((0, 0, r * 0.88 + 0.06), (0.12, 0.115, 0.08), K.INK)
    h.ball((0, 0, r * 0.88 + 0.03), (0.125, 0.12, 0.02), K.RED)
    head = h.build("SnowmanHead")
    return body, head


def static_snowman(s, x, y, turn=0.0):
    """One the bears made earlier (they are proud of the hats)."""
    c, n = math.cos(turn), math.sin(turn)
    s.ball((x, y, 0.40), (0.50, 0.50, 0.44), K.SNOW)
    s.ball((x, y, 0.98), (0.36, 0.36, 0.32), K.SNOW)
    s.ball((x, y, 1.45), (0.25, 0.25, 0.25), K.SNOW)
    s.stick((x + 0.22 * c, y + 0.22 * n, 1.44), (x + 0.5 * c, y + 0.5 * n, 1.42), 0.04, 0.008, (1.0, 0.45, 0.05, 1), 8)
    for side in (-1, 1):
        s.ball((x + 0.21 * c - 0.09 * side * n, y + 0.21 * n + 0.09 * side * c, 1.53), (0.03,) * 3, K.INK)
        s.stick((x - 0.3 * side * n, y + 0.3 * side * c, 1.05), (x - 0.75 * side * n, y + 0.75 * side * c, 1.3),
                0.025, 0.015, K.LEATHER, 6)
    for z in (0.85, 1.0, 1.15):
        s.ball((x + 0.34 * c, y + 0.34 * n, z), (0.035,) * 3, K.INK)
    s.ball((x, y, 1.68), (0.27, 0.27, 0.05), K.GEAR_GREY)                        # a bear-issue helmet
    s.ball((x, y, 1.72), (0.2, 0.2, 0.13), K.GEAR_GREY)
    s.ball((x + 0.19 * c, y + 0.19 * n, 1.71), (0.05, 0.08, 0.04), K.LENS)


# ------------------------------------------------- the glacier, at night --
GLACIER_SOLIDS = [(-62, -6.0, 9.2, 52), (-6.0, -3.2, 11.0, 52), (3.2, 6.0, 11.0, 52), (6.0, 62, 9.2, 52),
                  (-10.0, -8.8, 4.0, 5.2), (-8.3, -7.1, 5.3, 6.5),        # the two real snowmen
                  (-11.3, -8.7, 7.7, 9.2), (9.4, 11.6, 5.9, 8.1),        # crates, sentry hut
                  (4.2, 5.0, 6.5, 7.3), (-7.9, -7.1, 7.4, 8.2), (7.1, 7.9, 7.4, 8.2),   # brazier, masts
                  (-15.2, -11.8, 1.1, 2.6), (-17.0, -14.2, -2.2, -0.4)]  # the drift, the parked snowmobile


def glacier_night():
    """Night outside the bears' glacier. The drilled entrance is a 6.4 m gap at x=0 in an ice face along
    y=12, and the tunnel runs north from it. (A stand-in built for this act: act 2 designs the same place
    for its twilight shots as glacier_set(mood); swap this for glacier_set("night") if the two should match.)"""
    rng = random.Random(31)
    s = fs.Set()
    K.snow_ground(s, 60, (-55, 55, -40, 9), keep=lambda x, y: not (-18 < x < 12 and -5 < y < 12.5), seed=8)
    s.ball((-13.5, 1.9, 0.0), (1.8, 0.8, 0.95), K.SNOW)                          # the drift they hide behind
    for x0, x1 in ((-61, -3.5), (3.5, 61)):
        s.box(((x0 + x1) / 2, 32, 9), (x1 - x0, 40, 18), K.ICE_DEEP)
    s.box((0, 32, 12.5), (7.2, 40, 11), K.ICE_DEEP)                              # above the entrance
    s.box((0, 31, 0.02), (7.0, 38, 0.04), FLOOR_ICE)                             # tunnel floor
    s.box((0, 30.5, 3.5), (7.0, 0.6, 7.0), K.ICE_DARK)
    for side in (-1, 1):
        shards(s, 7.5 * side, 12.2, 60 * side, 12.2, (0, -1), 17.0, rng, caps=True)
        s.box((4.6 * side, 11.5, 4.5), (2.2, 1.2, 9.0), K.ICE, taper=(0.5, 0.6))
        s.box((6.3 * side, 11.3, 6.5), (2.4, 1.4, 13.0), K.mix(K.ICE, K.ICE_DEEP, 0.5), taper=(0.5, 0.6))
        hazard(s, (3.3 * side, 11.85, 0.0), (3.3 * side, 11.85, 7.0), width=0.4, count=9, flat=False)
        for y in (15, 19, 23, 27):                                               # ribs inside the tunnel
            s.box((3.35 * side, y, 3.5), (0.3, 0.35, 7.0), K.STEEL_DARK)
        s.stick((3.2 * side, 12.5, 5.6), (3.2 * side, 30, 5.6), 0.12, 0.12, K.STEEL, 6)    # pipes
    hazard(s, (-3.5, 11.85, 7.2), (3.5, 11.85, 7.2), width=0.4, count=9, flat=False)
    for i in range(26):                                                          # snow along the top
        x = -60 + 4.8 * i + rng.uniform(-1, 1)
        s.ball((x, 13.5, 18.0), (rng.uniform(3, 5), 2.6, rng.uniform(0.5, 1.2)), K.SNOW)
    for _ in range(16):                                                          # higher ice behind
        x, h = rng.uniform(-70, 70), rng.uniform(22, 36)
        s.box((x, rng.uniform(54, 80), h / 2), (rng.uniform(10, 20), 12, h), K.mix(K.ICE_DEEP, K.SNOW_SHADE, rng.uniform(0, 0.5)),
              rng.uniform(0, 1), taper=(0.3, 0.4))
    for i in range(56):                                                          # a horizon of ice ridges
        a = 2 * math.pi * i / 56
        r = rng.uniform(78, 125)
        x, y = r * math.cos(a), r * math.sin(a)
        if not (y > 0 and abs(x) < 66):
            h = rng.uniform(7, 22)
            s.box((x, y, h / 2), (rng.uniform(12, 24), rng.uniform(8, 14), h), K.mix(K.SNOW_SHADE, K.ICE_DEEP, rng.uniform(0, 0.6)),
                  a, taper=(rng.uniform(0.15, 0.5), 0.4))
    s.box((0, 11.8, 8.45), (5.6, 0.16, 1.5), K.STEEL_DARK)                       # the sign over the door
    s.box((0, 11.74, 8.45), (5.3, 0.06, 1.25), NAVY)
    static_snowman(s, -9.4, 4.6, -1.2)
    static_snowman(s, -7.7, 5.9, -1.0)
    for i, (x, y) in enumerate(((-10.6, 8.5), (-9.4, 8.4), (-10.0, 8.45))):      # supplies
        crate(s, x, y, 1.0 if i == 2 else 0.0, 1.0, 0.1 * i, K.GEAR_GREY if i == 1 else f1.CRATE)
    for x in (-12.4, -13.2):
        drum(s, x, 8.9)
    s.box((10.5, 7.0, 1.3), (2.0, 2.0, 2.6), K.CANDY)                            # sentry hut
    for z in (0.6, 1.3, 2.0):
        s.box((10.5, 7.0, z), (2.04, 2.04, 0.22), K.TRIM)
    s.box((10.5, 7.0, 2.85), (2.5, 2.5, 0.5), K.SNOW, taper=(0.5, 0.5))
    s.stick((4.6, 6.9, 0), (4.6, 6.9, 0.75), 0.33, 0.38, K.STEEL_DARK, 10)       # brazier
    for i in range(16):                                                          # bear footprints to the door
        k = i / 15
        s.ball((lerp(-9.5, 0.4, k) + 0.25 * (i % 2), lerp(-12.0, 11.0, k), 0.012), (0.2, 0.28, 0.012), (0.55, 0.64, 0.84, 1))
    glows = []
    floodlight(s, glows, -7.5, 7.8, 6.5, (0.45, -0.6, -1), 2600)
    floodlight(s, glows, 7.5, 7.8, 6.5, (-0.45, -0.6, -1), 2600)
    s.build("Glacier")
    f1.glow_set(lambda g: [g.box(c, size, K.TRIM) for c, size in glows] +
                [g.box((0, y, 6.9), (0.5, 1.6, 0.08), K.TRIM) for y in (14, 18, 22, 26)], "Floodlights", WHITE_GLOW, 5.0)
    f1.glow_set(lambda g: [g.ball((4.6, 6.9, 0.78), (0.3, 0.3, 0.1), K.YELLOW), g.box((10.5, 5.98, 1.7), (0.7, 0.04, 0.5), K.YELLOW)],
                "Embers", (1.0, 0.5, 0.12, 1), 5.0)
    glow_text("GLACIER BASE 7", (0, 11.68, 8.68), 0.5)
    glow_text("no visitors (sorry)", (0, 11.68, 8.1), 0.3, colour=(0.6, 0.9, 1.0, 1))
    snowmobile = K.make_snowmobile()
    snowmobile.location, snowmobile.rotation_euler = (-15.6, -1.3, 0), (0, 0, 0.5)
    K.polar_light("night")
    K.aurora(y=150, height=62)
    K.add_lamp((0, 17, 5.5), 500, (0.5, 0.85, 1.0))
    K.add_lamp((0, 25, 5.5), 500, (0.5, 0.85, 1.0))
    K.add_lamp((4.6, 6.9, 1.5), 160, (1.0, 0.55, 0.2))
    return GLACIER_SOLIDS


def shot_snowman(shot):
    """Dog walks in the front door as a snowman. Tuxedo uses the penguin method."""
    solids = glacier_night()
    freeze, go = 2.8, 8.6
    dog_path = Path([(0, -11.0, 0.5), (0.3, -11.0, 0.5), (1.5, -8.0, 2.6), (freeze, -5.6, 6.3), (go, -5.6, 6.3), (9.8, -1.2, 5.6),
                     (10.9, 0.9, 9.5), (12.4, 0.9, 16.8), (17, 0.9, 16.8)])
    face_out = lambda t: pulse(t, freeze, go, 0.35)
    dog_heading = lambda t: lerp(dog_path.heading(t), -0.95, face_out(t)) if t < go + 0.4 else dog_path.heading(t)
    wobble = lambda t: 0.07 * math.sin(13 * t) * min(1.0, dog_path.speed(t))
    dog = K.make_dog()

    def dog_act(pose, t):
        pose["heading"] = dog_heading(t)
        shiver = pulse(t, 4.6, 8.0, 0.3)
        add_turn(pose, "Head", roll=0.05 * math.sin(40 * t) * shiver)
        return pose

    eyes = lambda t: -1.0 * pulse(t, 4.8, 7.4, 0.2) + 0.9 * pulse(t, 9.0, 10.5, 0.3)      # a sideways look at the bear
    shot.actor(dog, tucked(K.turkey_actor(dog_path, extra=dog_act, worry=lambda t: 0.5 + 0.5 * face_out(t), glance=eyes,
                                          lids=lambda t: -0.5 * pulse(t, 3.1, 8.3, 0.2), talk=[(10.4, 12.2)], seed=0.3,
                                          look=lambda t: 0.5 * pulse(t, 0.4, 2.0, 0.3))))
    body, head = make_snowman()
    place(shot, body, lambda t: (dog_path.at(t), (wobble(t), 0, dog_heading(t))))
    place(shot, head, lambda t: (dog_path.at(t) + turned(SNOW_HEAD, dog_heading(t)), (wobble(t), 0, dog_heading(t))))
    for obj in (body, head):
        shot.outlined.objects.link(obj)

    # the sentries: Gary walks over to count the snowmen, Kevin warms his paws
    post, look_spot = (-2.9, 8.6), (-4.2, 7.6)
    gary_path = Path([(0, *post), (3.6, *post), (4.8, *look_spot), (7.6, *look_spot), (8.7, *post), (17, *post)])
    gary_heading = lambda t: steps(t, [(0, 0.15), (3.0, 0.15), (3.6, -2.3), (4.8, -2.4), (7.5, -2.4), (7.9, 0.9), (8.7, 0.9), (9.3, 0.1)])
    gary, kevin = K.make_bears(2)

    def gary_act(pose, t):
        pose["heading"] = gary_heading(t)
        count = max(pulse(t, 5.0, 5.4, 0.12), pulse(t, 5.5, 5.9, 0.12), pulse(t, 6.0, 6.5, 0.12))
        pose = point_arm(pose, count)
        scratch = pulse(t, 6.6, 7.6, 0.25)                                        # scratches his head
        pose = blend(pose, dict(pose, UpperArm_L=(0.3, 0, 0.9), ForeArm_L=(0, -1.9, 0)), scratch)
        add_turn(pose, "Head", pitch=-0.35 * pulse(t, 4.6, 7.5, 0.3) + 0.1 * math.sin(2.2 * t))
        add_turn(pose, "Spine", pitch=0.25 * pulse(t, 4.8, 6.6, 0.3))
        return blend(pose, dict(pose, UpperArm_R=(0.5, 0, 0.9), ForeArm_R=(0, 1.5, 0)), pulse(t, 13.4, 14.6, 0.25))

    shot.actor(gary, K.person(gary_path, extra=gary_act, talk=[(3.2, 3.6), (5.0, 6.4), (6.6, 7.8), (13.4, 14.5)],
                              look=lambda t: -0.7 * pulse(t, 6.7, 7.6, 0.25) + 1.0 * pulse(t, 12.8, 13.4, 0.2)))

    def kevin_act(pose, t):
        warm = 1 - pulse(t, 14.8, 15.8, 0.3)
        pose = blend(pose, dict(pose, UpperArm_L=(1.0, 0, -1.2), UpperArm_R=(1.0, 0, 1.15), ForeArm_L=(0, -0.4, 0), ForeArm_R=(0, 0.4, 0)), warm)
        pose = blend(pose, dict(pose, UpperArm_L=(0, 0, -0.4), UpperArm_R=(0, 0, 0.4)), pulse(t, 8.0, 9.2, 0.25))   # a shrug
        add_turn(pose, "Spine", pitch=0.12 + 0.03 * math.sin(1.9 * t))
        return pose

    shot.actor(kevin, K.person(at=(4.6, 8.4, 0), heading=-HALF_PI, extra=kevin_act, talk=[(8.0, 9.2), (14.6, 15.9)],
                               look=lambda t: -1.1 * pulse(t, 6.6, 10.5, 0.4) - 1.1 * pulse(t, 13.2, 16.5, 0.3)))

    # Tuxedo waits behind the drift, then goes past everybody on his belly
    dive = 11.2
    tux_path = Path([(0, -12.6, 0.4), (dive, -12.6, 0.4), (13.0, -1.6, 5.0), (13.8, -0.3, 9.5), (14.8, -0.5, 15.4), (17, -0.5, 15.4)], facing=0.4)
    tux = K.make_tuxedo()

    def tux_act(pose, t):
        pose = blend(pose, dict(pose, UpperArm_R=(1.2, 0, 0.5)), pulse(t, 0.2, 1.4, 0.2))      # "go on"
        add_turn(pose, "Spine", pitch=0.3 * pulse(t, 2.0, dive, 0.5))                         # peering round the drift
        return prone(pose, ramp(t, dive, dive + 0.3) - ramp(t, 14.9, 15.3))

    shot.actor(tux, K.person(tux_path, extra=tux_act, waddle=0.2, talk=[(0.2, 1.2)], look=lambda t: 0.4 * pulse(t, 2.0, dive, 0.5)))
    shot.smoke(tux_path.at, dive, 14.8, puffs=6, life=0.6, rise=0.3, size=0.3, drift=(0, 0, 0), colour=K.SNOW,
               gate=lambda t: tux_path.speed(t) > 2.0)
    shot.smoke((4.6, 6.9, 0.9), puffs=4, life=2.4, rise=1.6, size=0.3, colour=K.SMOKE)

    people = [(-6.1, -5.1, 5.8, 6.8), (-3.5, -2.3, 8.0, 9.2), (4.0, 5.2, 7.8, 9.0)]
    K.check_clear("snowman dog", dog_path, solids + people[1:], 0, 16, radius=0.45)
    K.check_clear("snowman tuxedo", tux_path, solids[:-2] + people[1:], 0, 16, radius=0.4)
    K.check_clear("snowman gary", gary_path, solids + people[2:], 0, 16, radius=0.5)

    master = lambda t: V((-9.5 + 0.45 * t, -3.6, 1.5))
    shot.camera(master, lambda t: (dog_path.at(t) + V((0, 0, 0.8))).lerp(V((-1, 9, 2.2)), 0.45), lens=32)
    shot.cut(0.0, 2.4, lambda t: V((-15 + 0.5 * t, -22, 6.0)), (-1, 9, 8.0), lens=24)          # the whole front door
    shot.cut(4.7, 7.6, lambda t: V((-3.9, 3.4 + 0.08 * (t - 4.7), 1.0)), (-5.1, 6.5, 1.1), lens=36)   # held breath
    shot.cut(11.3, 13.3, (-3.0, 1.0, 0.45), lambda t: tux_path.at(t) + V((0, 0, 0.3)), lens=26)
    shot.cut(13.3, 16.1, lambda t: V((0.8, 1.4 - 0.25 * (t - 13.3), 1.6)), (0.8, 9.5, 2.2), lens=24)
    for name, cam in (("master", master), ("wide", lambda t: V((-15 + 0.5 * t, -20, 6.5))), ("close", lambda t: V((-3.9, 3.5, 1.0))),
                      ("slide", lambda t: V((-3.0, 1.0, 0.45))), ("door", lambda t: V((0.7, 2.6, 1.6)))):
        K.check_clear("snowman camera " + name, cam, solids + people, 0, 16, radius=0.3)
    K.add_snow(shot, (-22, 16, -22, 12), 620, top=9.0)


# ------------------------------------------------------------ the ice slide --
TUBE_LENGTH, TUBE_FLOOR = 124.0, 1.98     # the floor is this far below the centre line


def tube_point(s):
    return V((s, 5.0 * math.sin(s / 11.0), -0.18 * s + 1.2 * math.sin(s / 8.0)))


def tube_frame(s):
    """(centre, forward, left, up) of the slide at distance s along it."""
    forward = (tube_point(s + 0.5) - tube_point(s - 0.5)).normalized()
    left = V((0, 0, 1)).cross(forward).normalized()
    return tube_point(s), forward, left, forward.cross(left)


def tube_spot(s, bank=0.0, lift=0.0):
    """A point on the tube floor at distance s, ridden `bank` radians up the left wall, `lift` off the ice."""
    c, forward, left, up = tube_frame(s)
    return c + (TUBE_FLOOR - lift) * (math.sin(bank) * left - math.cos(bank) * up)


def tube_clear(name, where, start, end, limit=1.35):
    """check_clear for the slide: a camera must stay within `limit` of the centre line."""
    bad, t = [], start
    while t <= end:
        p = V(where(t))
        if min((p - tube_point(0.5 * i)).length for i in range(-8, int(TUBE_LENGTH * 2))) > limit:
            bad.append(t)
        t += 0.1
    if bad:
        print(f"CLIP {name}: outside the ice tube from t={bad[0]:.1f} to t={bad[-1]:.1f} ({len(bad)} samples)", flush=True)


def ice_tube():
    """A blue ice chute bored by the bears: 124 m of ribbed tunnel that snakes and drops, steel hoops,
    strip lights, icicles and daylight-bright cavern glow at the far end."""
    rng = random.Random(5)
    s, count, step = fs.Set(), 20, 2.0
    rings = []
    for i in range(int(TUBE_LENGTH / step) + 4):
        c, forward, left, up = tube_frame(-4 + i * step)
        rings.append([c + 2.6 * (math.cos(2 * math.pi * j / count) * left + math.sin(2 * math.pi * j / count) * up) for j in range(count)])
    for i in range(len(rings) - 1):
        for j in range(count):
            floor = abs(j - 15) <= 1
            colour = K.mix(FLOOR_ICE, WHITE_GLOW, 0.25) if floor else K.mix(K.ICE_DEEP, K.ICE, rng.uniform(0.0, 0.6))
            s.stick(rings[i][j], rings[i + 1][j], 0.64, 0.64, colour, 8)
    lights = []
    for i in range(int(TUBE_LENGTH / step) + 2):
        d = -2 + i * step
        c, forward, left, up = tube_frame(d)
        ring = [c + 2.03 * (math.cos(2 * math.pi * j / count) * left + math.sin(2 * math.pi * j / count) * up) for j in range(count + 1)]
        if i % 6 == 0:                                                           # a steel hoop (open at the floor)
            for j in range(count):
                if not 13 <= j <= 16:
                    s.stick(ring[j], ring[j + 1], 0.09, 0.09, K.STEEL_DARK, 6)
            for j in (4, 6):
                s.box(c + 1.9 * (math.cos(2 * math.pi * j / count) * left + math.sin(2 * math.pi * j / count) * up), (0.3, 0.3, 0.3), K.YELLOW)
        if i % 4 == 2:
            lights.append((c + 1.86 * up, d))
        if i % 2 and not 50 < d < 74:                                            # icicles (none where Dog loops)
            a = rng.uniform(1.15, 2.0)
            root = c + 1.98 * (math.cos(a) * left + math.sin(a) * up)
            n = rng.uniform(0.35, 0.8)
            s.stick(root, root - V((0, 0, n)), 0.12, 0.01, K.mix(K.ICE, WHITE_GLOW, 0.5), 6)
    s.build("IceTube")
    f1.glow_set(lambda g: [g.ball(p, (0.5, 0.22, 0.09), K.TRIM) for p, d in lights], "TubeLights", (0.6, 0.95, 1.0, 1), 5.0)
    f1.glow_set(lambda g: g.ball(tube_point(TUBE_LENGTH + 3.5), (0.6, 2.6, 2.6), K.TRIM), "TubeEnd", (0.75, 0.95, 1.0, 1), 4.0)
    fs.add_lighting((0.01, 0.03, 0.07, 1), 1.0, (0.2, 0.3, -0.9), 0.0, (0.6, 0.8, 1.0))
    for p, d in lights:
        if round(d / step) % 8 == 2:
            K.add_lamp(p - V((0, 0, 0.5)), 420, (0.6, 0.9, 1.0))
    K.add_lamp(tube_point(TUBE_LENGTH + 1), 2500, (0.8, 0.95, 1.0))


def shot_ice_slide(shot):
    """Down the bears' ice chute. Tuxedo was born for this. Dog was not."""
    ice_tube()
    s_tux = lambda t: 7.5 + 7.6 * t
    s_dog = lambda t: s_tux(t) - 4.4 - 0.7 * math.sin(1.3 * t)
    hump = lambda s: 0.9 * math.sin(math.pi * min(max((s - 84) / 9.0, 0.0), 1.0)) ** 2
    bank_tux = lambda t: 0.75 * math.sin(s_tux(t) / 11.0)
    loop = lambda s: 2 * math.pi * ramp(s, 52, 71)                                  # Dog goes right round the tunnel
    bank_dog = lambda t: 1.25 * math.sin(s_dog(t) / 11.0 - 0.25) + loop(s_dog(t))
    heading = lambda s: math.atan2(tube_frame(s)[1].y, tube_frame(s)[1].x)
    dog_at = lambda t: tube_spot(s_dog(t), bank_dog(t), hump(s_dog(t)))
    tux_at = lambda t: tube_spot(s_tux(t), bank_tux(t), hump(s_tux(t)) + 0.06)

    dog = K.make_dog()

    def dog_ride(pose, t):
        pose["at"], pose["heading"], pose["roll"] = dog_at(t), heading(s_dog(t)), bank_dog(t)
        add_turn(pose, "Head", roll=0.25 * math.sin(17 * t), pitch=-0.2)
        return pose

    shot.actor(dog, tucked(K.turkey_actor(extra=dog_ride, worry=lambda t: 1.0, lids=lambda t: -0.6, glance=lambda t: math.sin(3 * t),
                                          talk=[(0.4, 3.2), (6.6, 9.2), (9.8, 11.6)], seed=0.7)))
    body, head = make_snowman()

    def prop(offset):
        def fn(t):
            roll, h = bank_dog(t), heading(s_dog(t))
            x, y, z = offset
            return dog_at(t) + turned((x, y * math.cos(roll) - z * math.sin(roll), y * math.sin(roll) + z * math.cos(roll)), h), (roll, 0, h)
        return fn
    place(shot, body, prop((0, 0, 0)))
    place(shot, head, prop(SNOW_HEAD))

    tux = K.make_tuxedo()

    def tux_ride(pose, t):
        pose = prone(pose)
        pose["at"], pose["heading"], pose["roll"] = tux_at(t), heading(s_tux(t)), bank_tux(t)
        look_back = pulse(t, 6.8, 8.6, 0.3) + pulse(t, 11.6, 12.4, 0.2)
        add_turn(pose, "Head", yaw=1.3 * look_back)
        air = hump(s_tux(t)) / 0.9
        pose["UpperArm_L"], pose["UpperArm_R"] = (0, 0, -1.15 + 1.0 * air), (0, 0, 1.15 - 1.0 * air)   # flippers out when airborne
        return pose

    shot.actor(tux, K.person(extra=tux_ride, talk=[(3.4, 4.6), (11.7, 12.3)]))
    shot.smoke(lambda t: dog_at(t), puffs=8, life=0.7, rise=0.2, size=0.35, drift=(0, 0, 0), colour=K.SNOW)
    lantern = K.add_lamp((0, 0, 0), 160, (0.7, 0.9, 1.0))
    place(shot, lantern, lambda t: (tube_point(s_tux(t) - 1.5) + V((0, 0, 0.6)), (0, 0, 0)))

    def riders(t, lead=0.0):
        return (dog_at(t) + tux_at(t)) / 2 + tube_frame(s_dog(t))[3] * 0.5

    def along(s, up=0.0, left=0.0):
        c, forward, side, top = tube_frame(s)
        return c + up * top + left * side

    lead = lambda t: along(s_tux(t) + 6.0, -0.5)
    chase = lambda t: along(s_dog(t) - 5.5, -0.3)
    close = lambda t: along(s_tux(t) + 2.8, -0.75, 0.3)
    watch, last = along(46, 0.7, 1.0), along(95.5, 0.8, 0.3)
    shot.camera(lead, riders, lens=24)
    shot.cut(3.6, 6.2, watch, riders, lens=22)                                     # they come round the bend and past
    shot.cut(6.2, 9.6, chase, lambda t: dog_at(t).lerp(along(s_dog(t) + 2, -0.6), 0.5), lens=24)   # the loop, from behind
    shot.cut(9.6, 12.3, close, lambda t: tux_at(t).lerp(dog_at(t), 0.35) + tube_frame(s_tux(t))[3] * 0.35, lens=30)
    shot.cut(12.3, 14.1, last, riders, lens=24)                                    # out into the light
    for name, cam, a, b in (("lead", lead, 0, 3.6), ("watch", lambda t: watch, 3.6, 6.2), ("chase", chase, 6.2, 9.6),
                            ("close", close, 9.6, 12.3), ("last", lambda t: last, 12.3, 14)):
        tube_clear("ice_slide camera " + name, cam, a, b)


# ------------------------------------------------- the Borer hall (cavern) --
CAVE_X, CAVE_Y, CAVE_TOP = 30.0, 20.0, 17.0          # half-width east-west, half-depth north-south, ceiling
BORER_HOME = -4.0                                     # where the Borer is parked on its rails (y = 0, facing +X)
GANTRY_Z = 3.0                                        # General Frost's gantry, against the south wall
FROST_SPOT = V((0.0, -16.5, GANTRY_Z))
LEDGE_Z, LEDGE_EDGE, LEDGE_X = 10.0, -16.6, (-13.0, 9.0)   # the high ledge above the gantry and the map
LEDGE_DOOR = (5.5, 6.9)                               # door in the south wall at ledge level (x range)
DOG_LEDGE, TUX_LEDGE = V((0.4, -17.65, LEDGE_Z)), V((1.9, -17.7, LEDGE_Z))
BRIDGE_Z, BRIDGE_X = 8.2, (10.0, 12.4)                # the catwalk across the hall, over the rails
BRIDGE_DOOR = (10.3, 12.1)
PORTAL_HALF, PORTAL_TOP, FACE_X = 5.0, 9.5, 38.0      # the bore in the east wall, and the ice face inside it
RANKS = [(x, y) for y in (-12.0, -10.0, -8.0) for x in (-6, -4, -2, 0, 2, 4, 6)]
STEPS_TOP = V((-10.75, 0, 1.2))                       # top of the boarding steps at the Borer's rear hatch
CAVERN_SOLIDS = [
    (BORER_HOME - 6.3, BORER_HOME + 9.9, -3.65, 3.65, 0, 6.2),      # the Borer at rest
    (-7.2, 7.2, -19.6, -15.3, 0, GANTRY_Z), (7.0, 12.3, -19.1, -17.1, 0, GANTRY_Z),   # gantry, its stairs
    (-14.1, -10.2, -1.1, 1.1, 0, 1.25),                             # boarding steps
    (-26.5, -13.8, 9.0, 18.0, 0, 5), (17.0, 27.0, 14.4, 17.6, 0, 3.5), (-17.0, -15.0, 5.3, 6.7, 0, 1.6),   # crates, tank, console
    (-22.4, -21.6, 13.6, 14.4, 0, 9), (21.6, 22.4, 13.6, 14.4, 0, 9), (-16.4, -15.6, -14.4, -13.6, 0, 9), (15.6, 16.4, -14.4, -13.6, 0, 9),
    (-60, -27.3, -40, 40), (-60, 60, 17.3, 40), (27.3, 60, 5.0, 40), (27.3, 60, -40, -5.0),
    (-60, -14.0, -40, -17.3), (13.4, 60, -40, -17.3), (-60, 60, -40, -20.0),
    (-13.0, 9.0, -20.0, -16.6, 9.3, 10.0), (10.0, 12.4, -20, 20, 7.8, 8.2),           # ledge slab, catwalk deck
    (FACE_X, 60, -8, 8),
]
LEDGE_SOLIDS = [(-60, 60, -40, -20.0), (-60, LEDGE_X[0], -40, 40), (LEDGE_X[1], 60, -40, 40), (-60, 60, LEDGE_EDGE - 0.1, 40)]


def cavern_set(power=1.0):
    """The bears' great hall inside the glacier: 60 m by 40 m of blue ice, 17 m high. The Borer's rails run
    east along y=0 into a bored portal; General Frost's gantry and the OPERATION COOKIE JAR wall map are on the
    south wall under a high ledge; a catwalk crosses the hall at x=10..12.4. Returns the solids for check_clear."""
    rng = random.Random(77)
    s = fs.Set()
    X, Y, T = CAVE_X, CAVE_Y, CAVE_TOP
    s.box((6, 0, -0.1), (2 * X + 34, 2 * Y + 14, 0.2), FLOOR_ICE)
    s.box((6, 0, T + 0.5), (2 * X + 34, 2 * Y + 14, 1.0), K.ICE_DARK)
    s.box((0, Y + 3, T / 2), (2 * X + 12, 6, T), K.ICE_DEEP)                      # north wall
    s.box((-X - 3, 0, T / 2), (6, 2 * Y + 12, T), K.ICE_DEEP)                     # west wall
    for side in (-1, 1):                                                         # east wall, either side of the portal
        s.box((X + 0.75, side * (PORTAL_HALF + (Y + 6 - PORTAL_HALF) / 2), T / 2), (1.5, Y + 6 - PORTAL_HALF, T), K.ICE_DEEP)
        s.box(((X + FACE_X) / 2 + 0.75, side * (PORTAL_HALF + 0.75), PORTAL_TOP / 2), (FACE_X - X, 1.5, PORTAL_TOP), K.mix(K.ICE_DEEP, K.ICE_DARK, 0.5))
        hazard(s, (X - 0.12, side * (PORTAL_HALF + 0.3), 0), (X - 0.12, side * (PORTAL_HALF + 0.3), PORTAL_TOP), width=0.6, count=12, flat=False)
    s.box((X + 0.75, 0, (PORTAL_TOP + T) / 2), (1.5, 2 * PORTAL_HALF, T - PORTAL_TOP), K.ICE_DEEP)
    s.box(((X + FACE_X) / 2 + 0.75, 0, PORTAL_TOP + 0.5), (FACE_X - X + 1.5, 2 * PORTAL_HALF + 3, 1.0), K.ICE_DARK)
    s.box((FACE_X + 1.0, 0, PORTAL_TOP / 2), (2.0, 2 * PORTAL_HALF + 3, PORTAL_TOP), K.ICE)          # the ice face
    hazard(s, (X - 0.12, -PORTAL_HALF - 0.6, PORTAL_TOP + 0.3), (X - 0.12, PORTAL_HALF + 0.6, PORTAL_TOP + 0.3), width=0.6, count=14, flat=False)
    for radius in (0.8, 1.6, 2.4):                                               # where the drill has been tried
        for i in range(18):
            a, b = 2 * math.pi * i / 18, 2 * math.pi * (i + 1) / 18
            s.stick((FACE_X - 0.02, radius * math.cos(a), 2.5 + radius * math.sin(a)), (FACE_X - 0.02, radius * math.cos(b), 2.5 + radius * math.sin(b)),
                    0.05, 0.05, K.ICE_DEEP, 5)
    s.box((X - 0.2, 0, 11.7), (0.2, 11.0, 1.7), K.STEEL_DARK)                     # the sign over the portal
    s.box((X - 0.33, 0, 11.7), (0.06, 10.6, 1.4), NAVY)

    # the south wall, with the slide's mouth and the two high doors cut in it
    cuts = [(-X - 6, -10.8, None), (-10.8, -8.2, (LEDGE_Z, LEDGE_Z + 2.6)), (-8.2, LEDGE_DOOR[0], None), (*LEDGE_DOOR, (LEDGE_Z, LEDGE_Z + 2.2)),
            (LEDGE_DOOR[1], BRIDGE_DOOR[0], None), (*BRIDGE_DOOR, (BRIDGE_Z, BRIDGE_Z + 2.2)), (BRIDGE_DOOR[1], X + 6, None)]
    for x0, x1, hole in cuts:
        for z0, z1 in ([(0, T)] if hole is None else [(0, hole[0]), (hole[1], T)]):
            s.box(((x0 + x1) / 2, -Y - 0.5, (z0 + z1) / 2), (x1 - x0, 1.0, z1 - z0), K.ICE_DEEP)
        if hole:
            s.box(((x0 + x1) / 2, -Y - 3.5, hole[0] - 0.25), (x1 - x0 + 3, 5.0, 0.5), K.STEEL_DARK)      # floor of the passage behind
            for x in (x0, x1):
                s.box((x, -Y + 0.03, (hole[0] + hole[1]) / 2), (0.16, 0.14, hole[1] - hole[0]), K.STEEL_DARK)
            s.box(((x0 + x1) / 2, -Y + 0.03, hole[1] + 0.08), (x1 - x0 + 0.3, 0.14, 0.16), K.STEEL_DARK)
    s.box((0, -Y - 6.5, T / 2), (2 * X + 12, 1.0, T), K.ICE_DARK)                 # behind the passages

    shards(s, -X + 1, Y, X - 1, Y, (0, -1), 15.0, rng)
    shards(s, -X, -Y + 1, -X, Y - 1, (1, 0), 15.0, rng)
    shards(s, X, PORTAL_HALF + 2.5, X, Y - 1, (-1, 0), 15.0, rng)
    shards(s, X, -Y + 1, X, -PORTAL_HALF - 2.5, (-1, 0), 15.0, rng)
    shards(s, -X + 1, -Y, -15.5, -Y, (0, 1), 13.0, rng)
    shards(s, 14.8, -Y, X - 1, -Y, (0, 1), 7.0, rng, low=0.6)
    icicles(s, [(rng.uniform(-X, X), rng.uniform(-Y, Y)) for _ in range(90)], T, rng, (1.0, 3.6))

    # the ledge
    lx0, lx1 = LEDGE_X
    s.box(((lx0 + lx1) / 2, (LEDGE_EDGE - Y) / 2, LEDGE_Z - 0.3), (lx1 - lx0, LEDGE_EDGE + Y, 0.6), K.ICE)
    s.box(((lx0 + lx1) / 2, LEDGE_EDGE + 0.02, LEDGE_Z - 0.3), (lx1 - lx0, 0.06, 0.62), K.mix(K.ICE, WHITE_GLOW, 0.5))
    for x in (lx0 + 0.6, lx1 - 0.6):
        s.box((x, -18.6, 4.7), (1.8, 2.8, 9.4), K.mix(K.ICE, K.ICE_DEEP, 0.6), taper=(0.7, 1.0))
    x = lx0 + 0.4
    while x < lx1 - 0.3:                                                         # a broken parapet of ice blocks
        w = rng.uniform(0.5, 0.9)
        if not -0.45 < x + w / 2 < 1.15:
            s.box((x + w / 2, LEDGE_EDGE + 0.2, LEDGE_Z + 0.16), (w, 0.36, rng.uniform(0.24, 0.42)), K.mix(K.ICE, WHITE_GLOW, rng.uniform(0, 0.5)),
                  rng.uniform(-0.1, 0.1), taper=(0.8, 0.7))
        x += w + rng.uniform(0.02, 0.2)
    icicles(s, [(lx0 + 0.5 + 0.55 * i + rng.uniform(-0.2, 0.2), LEDGE_EDGE + 0.2) for i in range(39)], LEDGE_Z - 0.6, rng, (0.3, 1.1))
    for bx, by in ((-3.4, -18.9), (-2.7, -19.2), (-6.4, -19.0)):                   # ice blocks to hide behind
        s.box((bx, by, LEDGE_Z + 0.5), (1.1, 0.9, 1.0), K.mix(K.ICE, K.ICE_DEEP, 0.4), 0.3 * bx, taper=(0.7, 0.8))
    hazard(s, (-10.9, -Y + 0.06, LEDGE_Z + 2.75), (-8.1, -Y + 0.06, LEDGE_Z + 2.75), width=0.2, count=6, flat=False)

    # the wall map
    s.box((0, -Y + 0.1, 6.6), (13.4, 0.2, 5.4), K.STEEL_DARK)
    s.box((0, -Y + 0.22, 6.6), (13.0, 0.06, 5.0), NAVY)
    my = -Y + 0.27
    s.box((4.6, my, 5.5), (1.9, 0.05, 1.5), K.ICE, taper=(0.12, 1))               # us: the glacier
    s.box((4.6, my, 4.82), (2.6, 0.05, 0.12), K.SNOW)
    for i in range(14):                                                          # the tunnel, dotted
        k = i / 13
        s.box((lerp(3.3, -1.3, k), my, 5.0 - 0.45 * math.sin(math.pi * k)), (0.2, 0.05, 0.1), K.YELLOW)
    s.box((-2.5, my, 5.35), (1.7, 0.05, 0.9), K.SANTA_RED)                        # them: Klaus Industries
    s.box((-2.5, my, 4.82), (2.6, 0.05, 0.12), K.SNOW)
    for dx in (-0.5, 0.0, 0.5):
        s.box((-2.5 + dx, my, 6.1), (0.22, 0.05, 0.7), K.STEEL)
    s.box((-2.5, my, 5.9), (1.9, 0.05, 0.14), K.TRIM)
    for i in range(5):                                                           # the arrow to the jar
        s.box((-3.45 - 0.14 * i, my, 5.25 + 0.2 * i), (0.14, 0.05, 0.14), K.RED)
    s.box((-4.85, my, 6.15), (1.25, 0.05, 1.5), (0.62, 0.85, 0.92, 1), taper=(0.85, 1))    # the cookie jar
    s.box((-4.85, my, 6.98), (1.0, 0.06, 0.18), K.GOLD)
    s.ball((-4.85, my, 7.15), (0.14, 0.05, 0.12), K.GOLD)
    for cx, cz in ((-5.1, 5.75), (-4.6, 5.8), (-4.9, 6.2), (-5.2, 6.45), (-4.55, 6.5)):
        s.ball((cx, my + 0.03, cz), (0.21, 0.03, 0.21), K.COOKIE)
        for a in (0.4, 2.3, 4.4):
            s.ball((cx + 0.1 * math.cos(a), my + 0.06, cz + 0.1 * math.sin(a)), (0.035, 0.02, 0.035), K.SANTA_DARK)
    for i in range(22):                                                          # ringed in red
        a = 2 * math.pi * i / 22
        s.ball((-4.85 + 1.25 * math.cos(a), my, 6.3 + 1.25 * math.sin(a)), (0.07, 0.03, 0.07), K.RED)
    for bx in (-7.7, 7.7):                                                       # banners
        s.box((bx, -Y + 0.12, 6.4), (1.3, 0.08, 5.0), K.CANDY)
        s.box((bx, -Y + 0.12, 3.8), (1.3, 0.09, 0.25), K.GOLD)
        s.ball((bx, -Y + 0.2, 6.6), (0.34, 0.04, 0.3), K.TRIM)                    # paw print
        for a in (-0.7, 0.0, 0.7):
            s.ball((bx + 0.42 * math.sin(a), -Y + 0.2, 6.6 + 0.48 * math.cos(a)), (0.11, 0.04, 0.13), K.TRIM)

    # General Frost's gantry
    s.box((0, -17.4, GANTRY_Z - 0.1), (14.0, 4.0, 0.2), K.STEEL_DARK)
    hazard(s, (-7, -15.38, GANTRY_Z - 0.1), (7, -15.38, GANTRY_Z - 0.1), width=0.22, count=24, flat=False)
    for gx in (-6.8, -2.3, 2.3, 6.8):
        for gy in (-15.6, -19.2):
            s.stick((gx, gy, 0), (gx, gy, GANTRY_Z - 0.2), 0.12, 0.12, K.STEEL, 8)
    for a, b in ((-6.8, -2.3), (-2.3, 2.3), (2.3, 6.8)):
        s.stick((a, -15.6, 0.2), (b, -15.6, GANTRY_Z - 0.4), 0.05, 0.05, K.STEEL, 6)
        s.stick((b, -15.6, 0.2), (a, -15.6, GANTRY_Z - 0.4), 0.05, 0.05, K.STEEL, 6)
    for i in range(9):
        px = -7 + 1.75 * i
        s.stick((px, -15.5, GANTRY_Z), (px, -15.5, GANTRY_Z + 1.1), 0.04, 0.04, K.YELLOW, 6)
    for z in (0.55, 1.1):
        s.stick((-7, -15.5, GANTRY_Z + z), (7, -15.5, GANTRY_Z + z), 0.035, 0.035, K.YELLOW, 6)
        s.stick((-7, -19.4, GANTRY_Z + z), (-7, -15.5, GANTRY_Z + z), 0.035, 0.035, K.YELLOW, 6)
        s.stick((7, -17.0, GANTRY_Z + z), (7, -15.5, GANTRY_Z + z), 0.035, 0.035, K.YELLOW, 6)
    s.stick((7, -17.0, GANTRY_Z), (7, -17.0, GANTRY_Z + 1.1), 0.04, 0.04, K.YELLOW, 6)
    for i in range(10):                                                          # stairs down to the east
        top = GANTRY_Z - 0.3 * (i + 1)
        s.box((7.25 + 0.5 * i, -18.1, top / 2), (0.5, 1.8, max(top, 0.05)), K.STEEL_DARK)
        s.box((7.25 + 0.5 * i, -18.1, top + 0.02), (0.5, 1.8, 0.04), K.YELLOW if i % 2 else K.STEEL)
    s.box((0, -15.85, GANTRY_Z + 0.6), (0.7, 0.45, 1.2), K.STEEL)                 # podium
    s.box((0, -15.9, GANTRY_Z + 1.24), (0.8, 0.55, 0.08), K.STEEL_DARK)
    s.ball((0, -15.6, GANTRY_Z + 0.75), (0.2, 0.03, 0.2), K.GOLD)
    s.stick((0.22, -15.8, GANTRY_Z + 1.25), (0.2, -16.0, GANTRY_Z + 1.7), 0.015, 0.015, K.GEAR, 5)   # microphone
    s.ball((0.2, -16.02, GANTRY_Z + 1.72), (0.05, 0.05, 0.05), K.GEAR)
    for px in (-6.6, 6.6):                                                       # loudspeakers
        s.stick((px, -15.7, GANTRY_Z), (px, -15.7, GANTRY_Z + 3.2), 0.05, 0.05, K.STEEL_DARK, 6)
        s.stick((px, -15.7, GANTRY_Z + 3.2), (px, -15.0, GANTRY_Z + 3.3), 0.1, 0.36, K.GEAR_GREY, 10)

    # rails, boarding steps, floor markings
    for ry in (-2.55, 2.55):
        s.box((10, ry, 0.09), (72, 0.16, 0.18), K.STEEL)
        hazard(s, (-25, ry * 1.7, 0.02), (X, ry * 1.7, 0.02), width=0.25, count=64)
    for i in range(49):
        s.box((-26 + 1.5 * i, 0, 0.04), (0.35, 6.4, 0.08), K.STEEL_DARK)
    s.box((-26.3, 0, 0.7), (0.5, 6.0, 1.4), K.CANDY)                              # buffer stop
    s.box((-26.3, 0, 1.0), (0.54, 6.04, 0.3), K.TRIM)
    for i in range(4):
        s.box((-13.5 + i, 0, 0.15 * (i + 1)), (1.0 if i < 3 else 0.85, 2.0, 0.3 * (i + 1)), K.STEEL_DARK)
        s.box((-13.5 + i, 0, 0.3 * (i + 1) + 0.02), (1.0 if i < 3 else 0.85, 2.0, 0.04), K.YELLOW if i % 2 else K.STEEL)
    for side in (-1, 1):
        s.stick((-14.0, side * 1.0, 1.0), (-10.3, side * 1.0, 2.2), 0.035, 0.035, K.YELLOW, 6)
        for px, pz in ((-14.0, 0.0), (-12.0, 0.6), (-10.3, 1.2)):
            s.stick((px, side * 1.0, pz), (px, side * 1.0, pz + 1.0), 0.035, 0.035, K.YELLOW, 6)

    # the catwalk
    bx0, bx1 = BRIDGE_X
    bm = (bx0 + bx1) / 2
    s.box((bm, 0, BRIDGE_Z - 0.1), (bx1 - bx0, 2 * Y, 0.2), K.STEEL_DARK)
    for bx in (bx0 + 0.15, bx1 - 0.15):
        s.box((bx, 0, BRIDGE_Z - 0.4), (0.22, 2 * Y, 0.4), K.STEEL)
    for bx, gap in ((bx0, None), (bx1, 1.7)):
        spans = [(-Y, Y)] if gap is None else [(-Y, -gap), (gap, Y)]
        for y0, y1 in spans:
            for z in (0.55, 1.1):
                s.stick((bx, y0, BRIDGE_Z + z), (bx, y1, BRIDGE_Z + z), 0.035, 0.035, K.YELLOW, 6)
            n = int((y1 - y0) / 2.3)
            for i in range(n + 1):
                py = lerp(y0, y1, i / n)
                s.stick((bx, py, BRIDGE_Z), (bx, py, BRIDGE_Z + 1.1), 0.04, 0.04, K.YELLOW, 6)
        for hy in (-15, -7.5, 7.5, 15):
            s.stick((bx, hy, BRIDGE_Z + 1.1), (bx, hy, T), 0.05, 0.05, K.STEEL, 6)
    hazard(s, (bx1 - 0.1, -1.7, BRIDGE_Z + 0.01), (bx1 - 0.1, 1.7, BRIDGE_Z + 0.01), width=0.2, count=8)
    s.box((bm, Y - 0.05, BRIDGE_Z + 1.1), (1.5, 0.12, 2.2), K.STEEL)              # far door, shut
    s.box((bm, Y - 0.12, BRIDGE_Z + 1.1), (1.2, 0.05, 1.8), K.STEEL_DARK)

    # stores, tank, console, the west hangar door, lamps
    labels = []
    for i, (cx, cy, high, text) in enumerate(((-24.5, 11.0, 2, "DRILL BITS"), (-21.5, 10.6, 3, "COCOA"), (-18.4, 11.2, 1, "EMPTY\n(for cookies)"),
                                              (-15.6, 10.8, 2, "MITTENS\nXXXL"), (-23.0, 14.5, 3, ""), (-19.5, 14.8, 2, ""), (-16.5, 14.4, 3, ""))):
        for level in range(high):
            crate(s, cx + 0.1 * level * (-1) ** i, cy, 1.7 * level, 1.7, 0.06 * (level - 1), (f1.CRATE, K.GEAR_GREY, K.PINE)[(i + level) % 3])
        if text:
            s.box((cx, cy - 0.9, 0.95), (1.25, 0.04, 0.7), K.TRIM)
            labels.append((text, (cx, cy - 0.94, 0.95)))
    for dx, dy in ((-25.5, 5.2), (-24.6, 5.5), (-25.2, 6.2), (-23.8, 5.1)):
        drum(s, dx, dy, (K.CANDY, K.YELLOW, K.CANDY, K.STEEL)[int(abs(dx * 10)) % 4])
    s.stick((18.0, 16.0, 1.9), (26.0, 16.0, 1.9), 1.4, 1.4, K.STEEL, 16)          # antifreeze tank
    for tx in (18.0, 26.0):
        s.ball((tx, 16.0, 1.9), (0.5, 1.38, 1.38), K.STEEL)
    for tx in (19.5, 22.0, 24.5):
        s.stick((tx, 16.0, 1.9), (tx + 0.3, 16.0, 1.9), 1.44, 1.44, K.YELLOW if tx == 22.0 else K.STEEL_DARK, 16)
        s.box((tx, 16.0, 0.3), (0.5, 2.4, 0.6), K.STEEL_DARK)
    s.stick((22.0, 16.0, 3.3), (22.0, 16.0, 6.0), 0.12, 0.12, K.STEEL, 6)
    s.stick((22.0, 16.0, 6.0), (22.0, 19.5, 6.0), 0.12, 0.12, K.STEEL, 6)
    s.box((-16.0, 6.0, 0.6), (1.6, 1.0, 1.2), K.STEEL_DARK)                       # drill console
    s.box((-16.0, 6.25, 1.35), (1.6, 0.5, 0.5), K.STEEL, taper=(1, 0.4))
    s.box((-X + 0.25, 0, 4.2), (0.5, 11.0, 8.4), K.STEEL)                         # hangar door in the west wall
    for hy in (-4.4, -2.2, 0, 2.2, 4.4):
        s.box((-X + 0.52, hy, 4.2), (0.06, 0.12, 8.4), K.STEEL_DARK)
    hazard(s, (-X + 0.55, -5.5, 0.4), (-X + 0.55, 5.5, 0.4), width=0.5, count=14, flat=False)
    s.stick((-X + 0.4, -Y + 1, 12.5), (-X + 0.4, Y - 1, 12.5), 0.18, 0.18, K.STEEL, 8)       # pipes round the walls
    s.stick((-X + 1, Y - 0.4, 11.5), (X - 1, Y - 0.4, 11.5), 0.18, 0.18, K.STEEL, 8)
    s.stick((-X + 1, Y - 0.4, 12.2), (X - 1, Y - 0.4, 12.2), 0.1, 0.1, K.CANDY, 8)
    glows = []
    hang = [(hx, hy) for hx in (-18, 0, 18) for hy in (-7, 8)]
    for hx, hy in hang:
        s.stick((hx, hy, T), (hx, hy, 13.6), 0.03, 0.03, K.GEAR, 5)
        s.stick((hx, hy, 13.7), (hx, hy, 13.2), 0.2, 0.75, K.GEAR, 12)
    floodlight(s, glows, -22, 14, 9, (0.8, -0.6, -0.5), 1200 * power)
    floodlight(s, glows, 22, 14, 9, (-0.8, -0.6, -0.5), 1200 * power)
    floodlight(s, glows, -16, -14, 9, (0.7, 0.6, -0.5), 0)
    floodlight(s, glows, 16, -14, 9, (-0.7, 0.6, -0.5), 0)
    s.build("Cavern")
    f1.glow_set(lambda g: [g.box(c, size, K.TRIM) for c, size in glows] + [g.ball((hx, hy, 13.2), (0.6, 0.6, 0.12), K.TRIM) for hx, hy in hang] +
                [g.box((0, -Y + 0.5, 9.25), (12.6, 0.14, 0.1), K.TRIM)] +
                [g.box((px, side * (PORTAL_HALF - 0.05), 8.8), (0.9, 0.08, 0.2), K.TRIM) for px in (32, 34.5, 37) for side in (-1, 1)],
                "CavernLights", WHITE_GLOW, 3.0)
    f1.glow_set(lambda g: [g.box((-16.0, 5.98, 1.38), (1.3, 0.05, 0.3), K.TRIM), g.box((6.2, -Y + 0.05, LEDGE_Z + 2.4), (0.5, 0.06, 0.14), K.TRIM),
                           g.box((11.2, -Y + 0.05, BRIDGE_Z + 2.4), (0.5, 0.06, 0.14), K.TRIM)], "CavernGreen", (0.2, 1.0, 0.4, 1), 3.0)
    glow_text("OPERATION COOKIE JAR", (0, my - 0.02, 8.35), 0.82, rotation=(HALF_PI, 0, math.pi))
    white = fs.flat_material("Sign_White", (0.92, 0.94, 0.96, 1))
    ink = fs.flat_material("Sign_Ink", K.INK)
    for text, tx, tz, size in (("US", 4.6, 4.45, 0.3), ("THEM", -2.5, 4.45, 0.3), ("COOKIES !!", -4.85, 4.7, 0.3), ("MIDNIGHT", 1.0, 5.75, 0.26)):
        fs.add_text(text, (tx, my - 0.02, tz), size, white, rotation=(HALF_PI, 0, math.pi))
    for text, where in labels:
        fs.add_text(text, where, 0.2, ink)
    glow_text("THIS WAY TO THE COOKIES", (X - 0.38, 0, 11.7), 0.62, rotation=(HALF_PI, 0, -HALF_PI))
    fs.add_text("HANGAR 2", (-X + 0.56, 0, 6.2), 1.1, white, rotation=(HALF_PI, 0, HALF_PI))
    K.polar_light("cave")
    for hx, hy in hang:
        K.add_lamp((hx, hy, 12.6), 1500 * power, (0.75, 0.9, 1.0))
    for mx in (-4, 0, 4):
        K.add_lamp((mx, -18.4, 8.7), 70 * power, (1.0, 0.95, 0.85))
    K.add_lamp((0, -12.5, 7.5), 350 * power, (1.0, 0.9, 0.75), "SPOT", (0, -0.9, -0.45))    # on the General
    K.add_lamp((1, -17.6, 13.2), 70 * power, (0.6, 0.85, 1.0))                              # the ledge
    K.add_lamp((34, 0, 8.5), 300 * power, (0.6, 0.9, 1.0))                                  # inside the portal
    return CAVERN_SOLIDS


def park_borer(shot, x_at=None, spin=None):
    """The Borer on its rails. x_at(t): where its middle is (default: parked); spin(t): drill angle in radians."""
    borer, drill = K.make_borer()
    K.mover(shot, borer, (lambda t: (x_at(t), 0, 0)) if x_at else (BORER_HOME, 0, 0))
    K.mover(shot, drill, (K.BORER_LENGTH / 2, 0, K.BORER_RADIUS + 0.2), spin=spin or (lambda t: 0.0))
    for obj in (borer, drill):
        shot.outlined.objects.link(obj)
    return borer, drill


def spun(rate, until=40.0):
    """Turn a spin rate (radians a second, a function of t) into the angle turned so far."""
    table, angle = [0.0], 0.0
    for i in range(int(until * 48)):
        angle += rate(i / 48) / 48
        table.append(angle)
    return lambda t: table[min(max(int(t * 48), 0), len(table) - 1)]


def make_frost():
    """General Frost, with a swagger stick for pointing at maps."""
    frost = K.make_general()
    kit = K.tm.Parts()
    hand = {"Hand_R": 1.0}
    kit.limb((0, -0.82, 1.36), (0, -1.5, 1.36), 0.016, 0.011, K.LEATHER, hand)
    kit.blob((0, -1.51, 1.36), (0.028, 0.028, 0.028), K.GOLD, hand)
    kit.blob((0, -0.86, 1.36), (0.03, 0.03, 0.03), K.GOLD, hand)
    kit.to_object("FrostStick", frost, fs.paint_material())
    return frost


def red_alert(shot, start):
    """The alarm: red beacons round the hall, flashing from `start`."""
    spots = [(-28.5, -12, 13.5), (-28.5, 12, 13.5), (28.5, -12, 13.5), (28.5, 12, 13.5), (-14, 19, 13.5), (14, 19, 13.5), (-15, -19.2, 14.5), (14, -19.2, 14.5)]
    f1.glow_set(lambda g: [g.ball(p, (0.35, 0.35, 0.35), K.RED) for p in spots], "Beacons", (1.0, 0.08, 0.05, 1), 5.0)
    for i, (x, y) in enumerate(((-14, -4), (14, -4), (-14, 9), (14, 9), (0, 3))):
        lamp = K.add_lamp((x, y, 12.5), 0.0, (1.0, 0.08, 0.04))
        for frame, t in shot.frames():
            lamp.data.energy = (2500.0 * (0.5 + 0.5 * math.sin(2 * math.pi * 1.5 * (t - start) + 1.4 * i))) if t >= start else 0.0
            lamp.data.keyframe_insert("energy", frame=frame)


def ledge_heroes(shot, dog_extra=None, tux_extra=None, dog_kw=None, tux_kw=None, until=None):
    """Dog (still a snowman) and Tuxedo on the ledge, looking down into the hall. Returns (dog, tux, body, head)."""
    dog, tux = K.make_dog(), K.make_tuxedo()
    kw = dict(at=DOG_LEDGE, heading=HALF_PI, worry=lambda t: 0.7, seed=0.4, look=lambda t: (0.25 * math.sin(0.7 * t), 0.35))
    kw.update(dog_kw or {})

    def shiver(pose, t):
        add_turn(pose, "Head", roll=0.04 * math.sin(38 * t))
        return (dog_extra(pose, t) or pose) if dog_extra else pose
    shot.actor(dog, tucked(K.turkey_actor(extra=shiver, **kw), until))

    def peer(pose, t):
        add_turn(pose, "Spine", pitch=0.3)
        add_turn(pose, "Head", pitch=-0.25)
        return (tux_extra(pose, t) or pose) if tux_extra else pose
    kw = dict(at=TUX_LEDGE, heading=HALF_PI)
    kw.update(tux_kw or {})
    shot.actor(tux, K.person(extra=peer, **kw))
    body, head = make_snowman()
    for obj in (body, head):
        shot.outlined.objects.link(obj)
    return dog, tux, body, head


def shot_bear_base(shot):
    """The hall of the polar bear commandos: the Borer, the ranks, the General and his map."""
    cavern_set()
    park_borer(shot, spin=spun(lambda t: 24.0 * pulse(t, 13.0, 16.5, 0.9)))        # somebody tests the drill

    frost = make_frost()
    f_talk = [(5.0, 6.6), (7.0, 9.0), (17.0, 18.9), (19.0, 20.3)]

    def frost_act(pose, t):
        show = pulse(t, 7.0, 9.3, 0.4)                                            # half-turns and points at the map
        pose["heading"] = HALF_PI + 1.1 * show
        pose = blend(pose, dict(pose, UpperArm_R=(-0.9, 0, 0.25), ForeArm_R=(0, 0, 0)), show)
        thump = pulse(t, 5.2, 6.4, 0.2) + pulse(t, 17.2, 18.6, 0.25)              # fist on the podium
        pose = blend(pose, dict(pose, UpperArm_L=(1.0, 0, -0.9 + 0.25 * math.sin(9 * t)), ForeArm_L=(0, -0.8, 0)), min(1.0, thump))
        crack = pulse(t, 7.9, 8.6, 0.12) + pulse(t, 19.5, 20.1, 0.12)             # the word he cannot say
        add_turn(pose, "Head", pitch=0.3 * crack, roll=0.06 * math.sin(30 * t) * crack)
        pose = blend(pose, dict(pose, UpperArm_L=(0.6, 0, -0.5), ForeArm_L=(0, -2.0, 0)), pulse(t, 19.5, 20.3, 0.15))     # paw to his throat
        add_turn(pose, "Spine", pitch=0.1 + 0.03 * math.sin(1.7 * t))
        return arms_up(pose, pulse(t, 20.4, 22.5, 0.25), t, 0.1)

    shot.actor(frost, K.person(at=FROST_SPOT, heading=HALF_PI, extra=frost_act, talk=f_talk,
                               look=lambda t: 0.5 * math.sin(0.9 * t) * (1 - pulse(t, 7.0, 9.3, 0.4))))
    shot.label("GENERAL FROST", FROST_SPOT + V((0, 0, 2.7)), 5.2, 8.8, rise=0.7, character=True)

    bears = K.make_bears(len(RANKS) + 2)
    for i, ((x, y), bear) in enumerate(zip(RANKS, bears)):
        col, row = i % 7, i // 7
        asker, polite = (row == 0 and col == 2), (row == 0 and col == 3)

        def act(pose, t, i=i, col=col, row=row, asker=asker, polite=polite):
            add_turn(pose, "Head", pitch=0.22 - 0.07 * row)
            add_turn(pose, "Spine", roll=0.02 * math.sin(1.3 * t + i))
            wave = 9.6 + 0.16 * col + 0.1 * row
            pose = blend(pose, dict(pose, UpperArm_R=(0.2, 0, -0.95), ForeArm_R=(0, 0, 0)), pulse(t, wave, wave + 1.0, 0.2))     # "ooooh"
            if asker:
                pose = blend(pose, dict(pose, UpperArm_L=(0.2, 0, 0.9 + 0.1 * math.sin(8 * t))), pulse(t, 10.9, 12.8, 0.2))
            jump = pulse(t, 13.25, 13.9, 0.1)                                     # the drill goes off behind them
            pose = arms_up(pose, 0.6 * jump)
            pose["lift"] = pose.get("lift", 0.0) + 0.12 * jump + 0.22 * pulse(t, 20.4, 22.5, 0.2) * abs(math.sin(7 * t + i))
            return arms_up(pose, pulse(t, 20.4 + 0.03 * i, 22.5, 0.2), t + i, 0.15)

        def look(t, i=i, asker=asker, polite=polite):
            behind = 2.4 * pulse(t, 13.5 + 0.03 * i, 15.8, 0.3) * (1 if i % 2 else -1)
            if polite:
                return behind + 0.9 * pulse(t, 11.0, 13.0, 0.25)
            if asker:
                return behind - 0.9 * pulse(t, 11.9, 13.0, 0.25)
            return behind

        talk = [(11.0, 11.8)] if asker else [(11.9, 13.0)] if polite else []
        shot.actor(bear, K.person(at=(x, y, 0), heading=-HALF_PI, extra=act, look=look, talk=talk + [(9.5, 10.6), (20.5, 22.0)]))

    presser, checker = bears[-2:]

    def press(pose, t):
        pose = point_arm(pose, pulse(t, 12.6, 13.4, 0.2), "R", 0.3)
        sorry = pulse(t, 14.6, 16.6, 0.25)
        return arms_up(pose, 0.7 * sorry, t, 0.1)

    shot.actor(presser, K.person(at=(-16.0, 4.5, 0), heading=HALF_PI, extra=press, talk=[(15.2, 16.4)],
                                 look=lambda t: -1.6 * pulse(t, 13.3, 16.6, 0.25)))
    back_off = Path([(0, 8.6, -5.6), (13.3, 8.6, -5.6), (14.1, 10.4, -7.2), (23, 10.4, -7.2)])

    def check(pose, t):
        pose["heading"] = 2.2
        pose = blend(pose, dict(pose, UpperArm_L=(0.9, 0, -1.0), ForeArm_L=(0, -1.2, 0), UpperArm_R=(0.9, 0, 1.0), ForeArm_R=(0, 1.2, 0)),
                     1 - ramp(t, 13.1, 13.4))                                     # reading a clipboard that is not there: paws together
        return arms_up(pose, pulse(t, 13.2, 15.6, 0.15), t, 0.2)

    shot.actor(checker, K.person(back_off, extra=check, talk=[(13.3, 14.0)]))

    def dog_extra(pose, t):
        gulp = pulse(t, 20.6, 21.6, 0.15)
        add_turn(pose, "Neck1", pitch=0.25 * gulp)
        return pose

    dog, tux, body, head = ledge_heroes(shot, dog_extra, dog_kw=dict(talk=[(20.6, 21.1)], worry=lambda t: 0.6 + 0.4 * ramp(t, 17, 20),
                                                                 lids=lambda t: -0.5 * ramp(t, 19.5, 20.5)),
                                        tux_kw=dict(talk=[(21.2, 21.8)], look=lambda t: 0.9 * pulse(t, 20.9, 22.5, 0.3)))
    place(shot, body, lambda t: (DOG_LEDGE, (0, 0, HALF_PI)))
    place(shot, head, lambda t: (DOG_LEDGE + turned(SNOW_HEAD, HALF_PI), (0, 0, HALF_PI)))

    def master(t):
        if t < 10:
            return V((1.3, -19.65 + 1.1 * t, 11.8 - 0.06 * t))                  # over their shoulders and out over the edge
        return V((8.0 - 0.5 * (t - 19.9), -4.6, 7.6))                            # high behind the ranks for the cheer

    def master_aim(t):
        return V((0, -3 + 0.4 * t, 2.5)) if t < 10 else V((0, -14, 2.8))

    shot.camera(master, master_aim, lens=24)
    shot.cut(4.6, 9.3, lambda t: V((2.6 - 0.12 * (t - 4.6), -9.4, 5.6)), FROST_SPOT + V((0, 0, 2.5)), lens=40)       # the General and his map
    shot.cut(9.3, 13.0, lambda t: V((-8.6 + 0.25 * (t - 9.3), -14.1, 1.9)), (1.5, -10.4, 1.9), lens=30)               # along the front rank
    shot.cut(13.0, 16.8, lambda t: V((13.6, 5.6 - 0.3 * (t - 13.0), 2.0)), (4.5, -1.2, 2.6), lens=26)                  # the drill
    shot.cut(16.8, 19.9, lambda t: V((0.7, -12.6 - 0.2 * (t - 16.8), 4.9)), FROST_SPOT + V((0, 0, 2.3)), lens=58)
    shot.cut(20.9, 22.1, lambda t: V((1.3, -14.4 - 0.15 * (t - 20.9), 10.95)), (1.1, -17.6, 10.7), lens=45)           # on the ledge: gulp
    K.check_clear("bear_base checker", back_off, CAVERN_SOLIDS, 0, 22, radius=0.6)
    for name, cam, a, b in (("ledge", master, 0, 4.6), ("cheer", master, 19.9, 20.9), ("frost", lambda t: V((2.6, -9.4, 5.6)), 0, 1),
                            ("rank", lambda t: V((-8.6 + 0.25 * (t - 9.3), -14.1, 1.9)), 9.3, 13), ("drill", lambda t: V((13.6, 5.6 - 0.3 * (t - 13.0), 2.0)), 13, 16.8),
                            ("close", lambda t: V((0.7, -12.6, 4.9)), 0, 1)):
        K.check_clear("bear_base camera " + name, cam, CAVERN_SOLIDS + [(x - 0.6, x + 0.6, y - 0.5, y + 0.5, 0, 2.5) for x, y in RANKS], a, b, radius=0.3)


def shot_eavesdrop(shot):
    """On the ledge above the General's beret. Then Dog sneezes."""
    cavern_set()
    park_borer(shot)
    sneeze, bonk, alarm, burst = 7.9, 9.95, 15.2, 17.2
    red_alert(shot, alarm)
    Z, r = LEDGE_Z, SNOW_HEAD_R

    # the snowman's head: off Dog, over the edge, onto the General, into the ranks
    worn = DOG_LEDGE + turned(SNOW_HEAD, HALF_PI)
    # (time, where, then: arc height and kind of move to the next key)
    keys = [(sneeze, worn, 0.4, "hop"), (sneeze + 0.55, V((0.3, -17.0, Z + r)), 0.0, "roll"), (sneeze + 1.1, V((0.2, -16.48, Z + r)), 0.0, "fall"),
            (bonk, V((0.05, -16.4, GANTRY_Z + 2.6 + r)), 1.0, "hop"), (bonk + 1.0, V((1.0, -13.5, r)), 0.35, "hop"),
            (bonk + 1.4, V((1.0, -12.5, r)), 0.0, "slow"), (bonk + 2.8, V((1.0, -9.0, r)), 0.0, "stop")]

    def head_at(t):
        if t <= keys[0][0]:
            return worn.copy()
        for (t0, a, arc, kind), (t1, b, _, _) in zip(keys, keys[1:]):
            if t <= t1:
                k = (t - t0) / (t1 - t0)
                if kind == "fall":
                    return V((lerp(a.x, b.x, k), lerp(a.y, b.y, k), lerp(a.z, b.z, k * k)))
                if kind == "slow":
                    k = 1 - (1 - k) ** 2
                return a.lerp(b, k) + V((0, 0, 4 * arc * k * (1 - k)))
        return keys[-1][1].copy()

    travelled = [0.0]
    for i in range(1, 20 * 48):
        travelled.append(travelled[-1] + (head_at(i / 48) - head_at((i - 1) / 48)).length)
    body_prop_spot = V(DOG_LEDGE)

    dog_path = Path([(0, 0.4, -17.65, Z), (burst, 0.4, -17.65, Z), (18.9, 5.3, -18.3, Z), (19.5, 6.2, -19.7, Z), (20.4, 6.2, -23.2, Z), (22, 6.2, -23.2, Z)])
    tux_path = Path([(0, 1.9, -17.7, Z), (16.9, 1.9, -17.7, Z), (18.2, 6.2, -18.5, Z), (18.8, 6.2, -20.2, Z), (19.7, 6.2, -24.0, Z), (22, 6.2, -24.0, Z)])

    def dog_extra(pose, t):
        pose["heading"] = lerp(HALF_PI, dog_path.heading(t), ramp(t, burst, burst + 0.35))
        build = ramp(t, 7.0, sneeze) * (1 - ramp(t, sneeze, sneeze + 0.12))        # ah... ah...
        add_turn(pose, "Neck1", pitch=-0.35 * build + 0.5 * pulse(t, sneeze, sneeze + 0.5, 0.1))
        add_turn(pose, "Head", pitch=-0.4 * build + 0.5 * pulse(t, sneeze, sneeze + 0.5, 0.1))
        if build > 0.05 or sneeze <= t < sneeze + 0.4:
            pose["jaw"] = max(pose.get("jaw", 0), 0.5 * build + (1.0 if t >= sneeze else 0.0))
        k = pulse(t, burst, burst + 0.5, 0.1)                                     # out of the snowman in one hop
        pose["lift"] = pose.get("lift", 0.0) + 0.5 * math.sin(math.pi * min(max((t - burst) / 0.5, 0.0), 1.0))
        return pose

    def tux_extra(pose, t):
        run = ramp(t, 16.9, 17.2)
        pose["heading"] = lerp(HALF_PI, tux_path.heading(t), run)
        add_turn(pose, "Spine", pitch=-0.3 * run)
        add_turn(pose, "Head", pitch=0.25 * run)
        palm = pulse(t, 13.8, 15.1, 0.2)                                          # flipper over his eyes
        pose = blend(pose, dict(pose, UpperArm_R=(1.3, 0, 0.45), ForeArm_R=(0, 2.1, 0)), palm)
        add_turn(pose, "Head", pitch=-0.3 * palm)
        pose = blend(pose, dict(pose, UpperArm_L=(1.25, 0, -0.9)), pulse(t, 0.8, 2.8, 0.25))      # points down at the map
        return blend(pose, dict(pose, UpperArm_L=(1.2, 0, -0.5)), pulse(t, 16.3, 17.0, 0.15))     # "that way"

    dog, tux, body, head = ledge_heroes(
        shot, dog_extra, tux_extra, until=burst,
        dog_kw=dict(path=dog_path, talk=[(3.2, 4.6), (7.2, 7.8), (14.6, 15.1)], startle=alarm,
                    worry=lambda t: 0.6 + 0.4 * ramp(t, 8.0, 8.4), lids=lambda t: -0.6 * pulse(t, 8.0, 17.0, 0.2),
                    look=lambda t: (0.3 * math.sin(0.8 * t) * (1 - ramp(t, 7, 8)) - 1.0 * pulse(t, 13.6, 15.0, 0.3), 0.35 * (1 - ramp(t, burst, burst + 0.3)))),
        tux_kw=dict(path=tux_path, waddle=0.2, talk=[(0.6, 3.0), (4.6, 5.1), (16.4, 17.0)],
                    look=lambda t: 0.9 * pulse(t, 0.6, 3.2, 0.3) + 0.9 * pulse(t, 8.2, 9.2, 0.2)))
    place(shot, body, lambda t: (body_prop_spot, (0, 0, HALF_PI)))
    K.show(shot, body, end=burst + 0.12)
    place(shot, head, lambda t: (head_at(t), (0, travelled[min(int(t * 48), len(travelled) - 1)] / r, HALF_PI)))
    for i in range(2):
        shot.poof(body_prop_spot + V((0, 0, 0.3 + 0.4 * i)), burst + 0.05 * i, count=7, size=0.28, reach=0.9, colour=K.SNOW, life=0.7)
    shot.poof(keys[3][1], bonk, count=6, size=0.25, reach=0.7, colour=K.SNOW)
    shot.poof(keys[4][1], bonk + 1.0, count=5, size=0.2, reach=0.5, colour=K.SNOW)
    K.add_door(shot, (LEDGE_DOOR[0] + 0.06, -CAVE_Y - 0.05, Z), 1.3, 2.15, 0.0, -HALF_PI, K.near_times([dog_path, tux_path], (6.2, -20.0, Z), 1.7), colour=K.STEEL)

    frost = make_frost()

    def frost_act(pose, t):
        hit = pulse(t, bonk, bonk + 0.9, 0.08)
        add_turn(pose, "Spine", pitch=0.1 + 0.45 * hit - 0.25 * ramp(t, 13.5, 14.0))
        pose = arms_up(pose, 0.8 * hit)
        pose["lift"] = pose.get("lift", 0.0) - 0.08 * hit
        down = pulse(t, bonk + 0.9, 13.4, 0.3)
        up = ramp(t, 13.5, 14.0)
        add_turn(pose, "Head", pitch=-0.45 * down + 0.75 * up)
        thump = pulse(t, 5.3, 7.0, 0.2)
        pose = blend(pose, dict(pose, UpperArm_L=(1.0, 0, -0.9 + 0.25 * math.sin(9 * t)), ForeArm_L=(0, -0.8, 0)), thump)
        return blend(pose, dict(pose, UpperArm_R=(-0.3, 0, -1.0), ForeArm_R=(0, 0, 0)), ramp(t, 14.9, 15.3))      # stick straight up at the ledge

    shot.actor(frost, K.person(at=FROST_SPOT, heading=HALF_PI, extra=frost_act, talk=[(5.2, 7.2), (bonk, bonk + 0.4), (12.8, 14.2), (15.0, 17.2)],
                               look=lambda t: 0.5 * math.sin(0.9 * t) * (1 - ramp(t, 9, 10))))

    bears = K.make_bears(len(RANKS))
    lanes = []
    for i, ((x, y), bear) in enumerate(zip(RANKS, bears)):
        col, row = i % 7, i // 7
        east = x >= 0
        leave = alarm + 0.35 + 0.16 * (6 - col if east else col) + 0.05 * row
        far = (21.0 + 0.9 * (6 - col)) if east else (-22.5 + 0.9 * col)
        path = Path([(0, x, y), (leave, x, y), (leave + abs(far - x) / 4.4, far, y), (30, far, y)])
        lanes.append(path)
        near = max(0.0, 1 - math.hypot(x - 1.0, y + 10.0) / 4.5)

        def act(pose, t, i=i, path=path, leave=leave, near=near):
            pose["heading"] = lerp(-HALF_PI, path.heading(t), ramp(t, leave - 0.25, leave + 0.15))
            watch = pulse(t, bonk + 0.9, 13.3, 0.3)
            add_turn(pose, "Head", pitch=0.22 * (1 - watch) - 0.5 * watch * near + 0.4 * pulse(t, 13.7 + 0.02 * i, leave, 0.3))
            add_turn(pose, "Spine", roll=0.02 * math.sin(1.3 * t + i))
            pose = blend(pose, dict(pose, UpperArm_R=(0.2, 0, -0.95)), pulse(t, 7.3 + 0.08 * i, 8.4 + 0.08 * i, 0.2) * (i % 3 == 0))
            return arms_up(pose, pulse(t, alarm, leave + 0.3, 0.15), t + i, 0.15)

        def look(t, x=x, y=y, near=near):
            return near * 1.2 * (1 if x > 1.0 else -1) * (1 if y > -9.5 else 0.4) * pulse(t, bonk + 1.2, 13.3, 0.3)

        shot.actor(bear, K.person(path, extra=act, look=look, talk=[(7.4, 8.3)] if i % 2 else [(alarm + 0.2, alarm + 1.2)]))
    for i in (0, 6, 7, 13):
        shot.dust(lanes[i], colour=K.SNOW)

    master = lambda t: V((1.25, -14.1 - 0.03 * t, 10.95))
    pov = (-1.5, -16.8, 11.6)
    floor_cam = lambda t: V((9.3 - 0.15 * (t - 9.0), -12.4, 4.9))
    side_cam = lambda t: V((-4.7 + 0.25 * (t - 16.7), -17.3, 10.95))
    shot.camera(master, (1.15, -17.65, 10.62), lens=42)
    shot.cut(4.9, 7.3, pov, lambda t: V((0.3, -14.6 + 0.2 * (t - 4.9), 2.0)), lens=20)            # the view from up here
    shot.cut(9.0, 12.4, floor_cam, lambda t: head_at(t).lerp(V((0.3, -14.5, 3.4)), 0.5), lens=26)   # the head comes down
    shot.cut(12.4, 14.3, lambda t: V((0.8, -12.7 - 0.2 * (t - 12.4), 4.7)), FROST_SPOT + V((0, 0, 2.3)), lens=55)
    shot.cut(15.4, 16.7, pov, (0.3, -11.5, 1.5), lens=20)                                         # the ranks break
    shot.cut(16.7, 20.1, side_cam, (3.6, -18.5, 10.6), lens=28)                                   # run
    ledge_things = LEDGE_SOLIDS + [(-3.95, -2.15, -19.65, -18.45), (-6.95, -5.85, -19.45, -18.55)]
    K.check_clear("eavesdrop dog", dog_path, ledge_things[1:] + [(-60, LEDGE_DOOR[0], -40, -20.0), (LEDGE_DOOR[1], 60, -40, -20.0)], 0, 20, radius=0.3)
    K.check_clear("eavesdrop tuxedo", tux_path, ledge_things[1:] + [(-60, LEDGE_DOOR[0], -40, -20.0), (LEDGE_DOOR[1], 60, -40, -20.0)], 0, 20, radius=0.25)
    K.check_clear("eavesdrop camera side", side_cam, ledge_things + [(0.0, 0.8, -18.1, -17.2)], 16.7, 20, radius=0.3)
    K.check_clear("eavesdrop camera pov", lambda t: V(pov), ledge_things[:3] + [(-0.1, 0.9, -18.1, -17.2), (1.6, 2.2, -18.0, -17.4)], 0, 1, radius=0.3)
    K.check_clear("eavesdrop camera floor", floor_cam, CAVERN_SOLIDS + [(x - 0.6, x + 0.6, y - 0.5, y + 0.5) for x, y in RANKS], 9.0, 12.4, radius=0.3)
    for i, path in enumerate(lanes):
        K.check_clear(f"eavesdrop bear {i}", path, CAVERN_SOLIDS[1:], 0, 20, radius=0.6)


def shot_borer_launch(shot):
    """The Borer goes. Two secret agents arrive exactly late enough."""
    cavern_set()
    red_alert(shot, -1.0)
    go, Z = 3.5, BRIDGE_Z
    cruise = BORER_HOME + 0.338 * 10.7 ** 1.89
    stop = FACE_X - 9.7 + 0.9                                                     # the drill ends 0.9 m into the ice

    def borer_x(t):
        d = max(t - go, 0.0)
        if d <= 10.7:
            return BORER_HOME + 0.338 * d ** 1.89
        return cruise + (stop - cruise) * (1 - (1 - min((d - 10.7) / 1.8, 1.0)) ** 2.2)

    borer, drill = park_borer(shot, borer_x, spun(lambda t: 5.0 + 26.0 * ramp(t, 0.0, 4.0)))
    hatch = fs.Set()
    hatch.stick((0.8, 0, 5.95), (0.8, 0, 6.14), 0.68, 0.68, K.STEEL, 14)
    hatch.stick((0.8, 0, 6.12), (0.8, 0, 6.16), 0.72, 0.72, K.YELLOW, 14)
    hatch.ball((0.02, 0, 6.6), (0.07, 0.62, 0.62), K.STEEL_DARK)                  # the lid, standing open behind him
    hatch.box((0.08, 0, 6.05), (0.12, 0.5, 0.2), K.GEAR)
    K.child_of(hatch.build("CabHatch"), borer)

    frost = make_frost()

    def frost_act(pose, t):
        pose["at"] = V((borer_x(t) + 0.8, 0, 4.75))
        pose["heading"] = math.pi * (1 - ramp(t, 2.9, 3.5))                       # counts them in, then faces front
        pose = blend(pose, dict(pose, UpperArm_L=(0, 0, -0.55), UpperArm_R=(0, 0, 0.55)), 1.0)
        pose = blend(pose, dict(pose, UpperArm_L=(0.9, 0, 0.2 + 0.3 * math.sin(7 * t)), ForeArm_L=(0, -0.9, 0)), pulse(t, 0.4, 2.8, 0.25))   # "come on"
        pose = blend(pose, dict(pose, UpperArm_R=(1.5, 0, 1.2), ForeArm_R=(0, 0, 0)), pulse(t, 3.6, 16.5, 0.3))                             # stick: forward!
        crack = pulse(t, 4.5, 5.2, 0.12)
        add_turn(pose, "Head", pitch=0.3 * crack, roll=0.06 * math.sin(30 * t) * crack)
        add_turn(pose, "Spine", pitch=0.15 * ramp(t, 5.5, 8.0) + 0.02 * math.sin(23 * t) * ramp(t, 14.6, 15.0))
        return pose

    shot.actor(frost, K.person(extra=frost_act, talk=[(0.6, 2.4), (3.6, 5.4)]))

    # the last bears file up the steps and in at the rear hatch; one is late
    stations = [(-14.5, 0.0), (-13.5, 0.3), (-12.5, 0.6), (-11.5, 0.9), (STEPS_TOP.x, 1.2)]
    bears = K.make_bears(4)
    for i, bear in enumerate(bears[:3]):
        x0 = -13.5 - 2.6 * i
        points = [(0, x0, 0, 0.3 if i == 0 else 0.0)] + [((x - x0) / 2.3, x, 0, z) for x, z in stations if x > x0 + 0.01]
        path = Path(points)
        inside = points[-1][0]

        def act(pose, t, i=i):
            add_turn(pose, "Spine", pitch=0.2)
            return blend(pose, dict(pose, UpperArm_R=(1.1, 0, 0.6)), pulse(t, 1.6, 2.6, 0.2) * (i == 2))     # "after you"
        shot.actor(bear, K.person(path, extra=act, talk=[(2.6, 3.0)] if i == 2 else [(2.2, 2.6)] if i == 1 else []))
        K.show(shot, bear, end=inside)
    late = Path([(0, -25.5, -7.5, 0), (1.6, -25.5, -7.5, 0), (4.4, -15.6, -0.3, 0)] + [(4.4 + (x + 15.6) / 3.2, x, 0, z) for x, z in stations[1:-1]] +
                [(5.9, -11.2, 0, 1.2), (20, -11.2, 0, 1.2)])

    def late_act(pose, t):
        wave = pulse(t, 5.8, 9.5, 0.3)
        pose = blend(pose, dict(pose, UpperArm_R=(0.3, 0, -0.9 + 0.3 * math.sin(8 * t)), ForeArm_R=(0, 0, 0)), wave)
        droop = ramp(t, 9.6, 10.6)
        add_turn(pose, "Spine", pitch=0.35 * droop)
        add_turn(pose, "Head", pitch=-0.4 * droop)
        return pose

    shot.actor(bears[3], K.person(late, extra=late_act, talk=[(5.6, 7.4)]))

    # Dog and Tuxedo: in at the catwalk door, along the catwalk, and down onto the deck as it passes underneath
    dog_path = Path([(0, 11.0, -23.6, Z), (4.9, 11.0, -23.6, Z), (5.9, 11.0, -19.4, Z), (9.7, 11.0, -1.7, Z), (10.3, 11.5, -0.6, Z), (13, 11.5, -0.6, Z)])
    tux_path = Path([(0, 11.75, -22.0, Z), (4.2, 11.75, -22.0, Z), (4.9, 11.75, -19.4, Z), (8.9, 11.75, -0.3, Z), (9.4, 11.9, 0.6, Z), (13, 11.9, 0.6, Z)])
    K.add_door(shot, (BRIDGE_DOOR[0] + 0.06, -CAVE_Y - 0.05, Z), 1.7, 2.15, 0.0, -HALF_PI, K.near_times([dog_path, tux_path], (11.2, -20.0, Z), 1.8), colour=K.STEEL)
    jump_tux, jump_dog, air = 11.25, 11.45, 0.8
    spot_tux, spot_dog = (-1.5, 0.45), (-2.9, -0.45)
    deck = lambda t, spot: V((borer_x(t) + spot[0], spot[1], K.BORER_DECK[2]))

    def leap(pose, t, path, when, spot):
        if t >= when:
            k = min((t - when) / air, 1.0)
            pose["at"] = path.at(when).lerp(deck(t, spot), k) + V((0, 0, 1.1 * math.sin(math.pi * k) * (1 - 0.4 * k)))
            pose["heading"] = lerp(path.heading(when), 0.0, ramp(t, when, when + air))
        return pose

    dog, tux = K.make_dog(), K.make_tuxedo()

    def dog_act(pose, t):
        pose = leap(pose, t, dog_path, jump_dog, spot_dog)
        cling = ramp(t, jump_dog + air + 0.9, jump_dog + air + 1.4)
        add_turn(pose, "Head", roll=0.06 * math.sin(31 * t) * cling)
        return pose

    shot.actor(dog, K.turkey_actor(dog_path, extra=dog_act, startle=jump_dog - 0.05, talk=[(8.6, 9.6), (11.0, 11.5), (13.2, 14.2)],
                                   worry=lambda t: 0.6 + 0.4 * ramp(t, 8, 9), crouch=lambda t: pulse(t, jump_dog + air, jump_dog + air + 1.2, 0.12),
                                   lids=lambda t: -0.5 * pulse(t, 8.4, 13, 0.3), look=lambda t: 1.3 * pulse(t, 9.9, jump_dog, 0.3), seed=0.9))

    def tux_act(pose, t):
        pose = leap(pose, t, tux_path, jump_tux, spot_tux)
        pose = blend(pose, dict(pose, UpperArm_L=(0.9, 0, -0.2)), pulse(t, 9.8, 10.9, 0.2))                     # points down at the deck
        dive = pulse(t, jump_tux, jump_tux + air, 0.15)
        pose = blend(pose, dict(pose, UpperArm_L=(0, 0, -0.1), UpperArm_R=(0, 0, 0.1)), dive)
        land = pulse(t, jump_tux + air, jump_tux + air + 0.5, 0.1)
        pose["lift"] = pose.get("lift", 0.0) - 0.12 * land
        return pose

    shot.actor(tux, K.person(tux_path, extra=tux_act, waddle=0.2, talk=[(9.8, 10.8), (14.2, 14.7)],
                             look=lambda t: 1.3 * pulse(t, 9.5, jump_tux, 0.3) + 1.0 * pulse(t, 13.4, 14.9, 0.3)))
    shot.poof(deck(jump_tux + air, spot_tux), jump_tux + air, count=5, size=0.25, reach=0.6, colour=K.SNOW)
    shot.poof(deck(jump_dog + air, spot_dog), jump_dog + air, count=6, size=0.3, reach=0.7, colour=K.SNOW)
    bite = go + 10.7 + 0.5
    for i in range(6):                                                            # the drill meets the ice
        a = 1.05 * i
        shot.poof((FACE_X - 0.4, 1.6 * math.cos(a), 2.5 + 1.6 * math.sin(a)), bite + 0.25 * i, count=7, size=0.6, reach=2.4, colour=WHITE_GLOW, life=0.9)
    shot.smoke((FACE_X - 0.8, 0, 2.2), bite, puffs=8, life=1.0, rise=2.0, size=0.9, drift=(-2.5, 0, 0), colour=K.SNOW)

    master = lambda t: V((borer_x(t) - 14.0 + 0.9 * t, -11.0, 2.4 + 0.08 * t))
    ride = lambda t: V((borer_x(t) - 2.0, 3.95, 6.3))
    shake = lambda t: 0.06 * ramp(t, bite, bite + 0.3) * V((math.sin(47 * t), math.sin(53 * t + 1), math.sin(61 * t + 2)))
    shot.camera(master, lambda t: V((borer_x(t) - 3.0, 0, 3.4)), lens=22)
    shot.cut(0.0, 2.1, lambda t: V((10.2 - 0.3 * t, -5.0, 1.5)), (6.6, 0, 2.6), lens=30)                         # the drill winds up
    shot.cut(2.1, 3.6, lambda t: V((-17.5, -5.2 + 0.3 * (t - 2.1), 1.9)), (-11.4, 0, 2.3), lens=32)              # all aboard
    shot.cut(3.6, 5.4, lambda t: V((borer_x(t) + 5.2, -3.6, 7.7)), lambda t: V((borer_x(t) + 0.8, 0, 6.9)), lens=42)   # forward!
    shot.cut(8.2, 11.3, lambda t: V((11.3, 5.6 - 0.25 * (t - 8.2), 9.4)), lambda t: V((11.4, min(dog_path.at(t).y + 1.0, 0.0), 8.8)), lens=32)
    shot.cut(11.3, 12.9, lambda t: V((19.5, -6.8, 9.6)), lambda t: (deck(t, (-2.2, 0)) + V((0, 0, 1.4))).lerp(V((12.0, 0, 8.0)), 0.5 * (1 - ramp(t, 11.5, 12.4))), lens=32)
    shot.cut(12.9, 14.6, ride, lambda t: deck(t, (-2.2, 0.0)) + V((0, 0, 0.55)), lens=38)                          # on the deck
    shot.cut(14.6, 16.1, lambda t: V((36.4, -4.15, 1.6)) + shake(t), lambda t: V((min(borer_x(t) + 9.0, FACE_X - 0.5), 0, 2.6)), lens=20)
    walkers = [(9.7, 10.15, -20, 20), (12.25, 12.7, -20, -1.7), (12.25, 12.7, 1.7, 20), (-60, BRIDGE_DOOR[0], -40, -20.0), (BRIDGE_DOOR[1], 60, -40, -20.0)]
    K.check_clear("borer_launch dog", dog_path, walkers, 0, jump_dog, radius=0.3)
    K.check_clear("borer_launch tuxedo", tux_path, walkers, 0, jump_tux, radius=0.25)
    K.check_clear("borer_launch late bear", late, CAVERN_SOLIDS[1:3] + CAVERN_SOLIDS[4:], 0, 16, radius=0.6)
    K.check_clear("borer_launch camera master", master, CAVERN_SOLIDS[1:], 5.4, 8.2, radius=0.3)
    K.check_clear("borer_launch camera ride", ride, [(27.3, 60, 5.0, 40), (27.3, 60, -40, -5.0), (FACE_X, 60, -8, 8)], 12.9, 14.6, radius=0.3)
    for name, spot in (("drill", (10.2, -5.0, 1.5)), ("aboard", (-17.5, -5.2, 1.9)), ("jump", (19.5, -6.8, 9.6)), ("face", (36.4, -4.15, 1.6))):
        K.check_clear("borer_launch camera " + name, lambda t, spot=spot: V(spot), CAVERN_SOLIDS[1:], 0, 0.2, radius=0.3)


# ------------------------------------------------------------ mine carts --
def make_cart(length=2.4, width=1.3, wall=0.45, colour=K.STEEL_DARK, stripe=K.YELLOW):
    """An ice-mine cart facing +X, origin on the rail top under its middle; its floor is 0.42 up.
    Returns (cart, lantern): the lantern glow is a child, on a pole at the front."""
    s, floor = fs.Set(), 0.42
    s.box((0, 0, floor - 0.05), (length, width, 0.1), colour)
    for side in (-1, 1):
        s.box((0, side * (width / 2 - 0.04), floor + wall / 2), (length, 0.08, wall), colour)
        s.box((side * (length / 2 - 0.04), 0, floor + wall / 2), (0.08, width, wall), colour)
        s.stick((-length / 2, side * (width / 2 - 0.04), floor + wall), (length / 2, side * (width / 2 - 0.04), floor + wall), 0.045, 0.045, K.STEEL, 6)
        s.stick((side * (length / 2 - 0.04), -width / 2, floor + wall), (side * (length / 2 - 0.04), width / 2, floor + wall), 0.045, 0.045, K.STEEL, 6)
        s.box((0, side * (width / 2 + 0.005), floor + wall * 0.45), (length * 0.96, 0.02, wall * 0.3), stripe)
        for x in (-length * 0.3, length * 0.3):
            s.stick((x, side * 0.44, 0.2), (x, side * 0.6, 0.2), 0.2, 0.2, K.GEAR, 12)
            s.stick((x, side * 0.6, 0.2), (x, side * 0.63, 0.2), 0.08, 0.08, K.STEEL, 8)
            s.box((x, side * (width / 2 + 0.01), floor + wall / 2), (0.08, 0.03, wall), K.STEEL)
    for x in (-length * 0.3, length * 0.3):
        s.stick((x, -0.5, 0.2), (x, 0.5, 0.2), 0.05, 0.05, K.STEEL, 6)
    for end in (-1, 1):
        s.box((end * (length / 2 + 0.1), 0, 0.36), (0.2, 0.5, 0.16), K.STEEL)        # buffers
    pole = V((length / 2 - 0.1, width / 2 - 0.1, floor + wall))
    s.stick(pole, pole + V((0, 0, 0.75)), 0.025, 0.025, K.STEEL, 5)
    s.stick(pole + V((0, 0, 0.75)), pole + V((0.25, 0, 0.75)), 0.02, 0.02, K.STEEL, 5)
    cart = s.build("MineCart")
    lantern = f1.glow_set(lambda g: g.ball(pole + V((0.25, 0, 0.6)), (0.08, 0.08, 0.12), K.YELLOW), "CartLantern", WARM_GLOW, 2.5)
    lantern.parent = cart
    return cart, lantern


# ------------------------------------------------------------ ice corridors --
CORRIDOR_WALLS = [(-28.5, 4.0, -4.0, -2.5), (-28.5, -2.5, 2.5, 4.0), (2.5, 4.0, -2.5, 31.5), (-4.0, -2.5, 4.0, 11.0), (-4.0, -2.5, 13.4, 31.5),
                  (-28.5, -27.0, -2.5, 2.5), (-2.5, 2.5, 30.0, 31.5), (-10.5, -4.0, 8.0, 9.0), (-10.5, -4.0, 15.4, 16.4), (-11.5, -10.5, 8.0, 16.4)]
DOOR_1, DOOR_2, DOOR_3, SIDE_DOOR = -12.0, 8.0, 22.0, (11.0, 13.4)
CORRIDOR_SOLIDS = CORRIDOR_WALLS + [
    (DOOR_1 - 0.15, DOOR_1 + 0.15, -2.5, -1.6), (DOOR_1 - 0.15, DOOR_1 + 0.15, 1.6, 2.5),
    (-2.5, -1.6, DOOR_2 - 0.15, DOOR_2 + 0.15), (1.6, 2.5, DOOR_2 - 0.15, DOOR_2 + 0.15),
    (-2.5, -1.6, DOOR_3 - 0.15, DOOR_3 + 0.15), (1.6, 2.5, DOOR_3 - 0.15, DOOR_3 + 0.15),
    (-22.6, -13.4, 1.95, 2.5), (-8.5, -3.5, -2.5, -1.65), (-0.7, 0.7, 26.0, 28.6), (-9.0, -7.0, 14.0, 15.4), (1.5, 2.5, 28.0, 30.0)]


def corridor_set():
    """Service corridors inside the glacier: a 5 m wide hall running east (y=0), a corner, a hall running north
    (x=0) with a side room, three sets of double doors, and the mine entrance beyond the last. Returns solids."""
    rng = random.Random(12)
    s = fs.Set()
    top = 5.0
    s.box((-12, 14, -0.1), (36, 38, 0.2), FLOOR_ICE)
    s.box((-12, 14, top + 0.25), (36, 38, 0.5), K.ICE_DARK)
    s.box((0, 26.2, 0.01), (5.0, 7.6, 0.02), (0.30, 0.44, 0.62, 1))               # the mine's rougher floor
    for x0, x1, y0, y1 in CORRIDOR_WALLS:
        s.box(((x0 + x1) / 2, (y0 + y1) / 2, top / 2), (x1 - x0, y1 - y0, top), K.ICE_DEEP)
    for x in (DOOR_1,):                                                          # bulkheads round the double doors
        for side in (-1, 1):
            s.box((x, side * 2.05, top / 2), (0.3, 0.9, top), K.STEEL_DARK)
            hazard(s, (x + 0.16, side * 1.68, 0), (x + 0.16, side * 1.68, 3.3), width=0.14, count=7, flat=False)
        s.box((x, 0, 4.15), (0.3, 3.2, 1.7), K.STEEL_DARK)
    for y in (DOOR_2, DOOR_3):
        for side in (-1, 1):
            s.box((side * 2.05, y, top / 2), (0.9, 0.3, top), K.STEEL_DARK)
            hazard(s, (side * 1.68, y - 0.16, 0), (side * 1.68, y - 0.16, 3.3), width=0.14, count=7, flat=False)
        s.box((0, y, 4.15), (3.2, 0.3, 1.7), K.STEEL_DARK)
    s.box((-3.25, 12.2, 4.15), (1.5, 2.4, 1.7), K.ICE_DEEP)                       # over the side door
    for y in SIDE_DOOR:
        s.box((-2.46, y, 1.65), (0.12, 0.14, 3.3), K.STEEL_DARK)
    lights = []
    for x in (-24, -20, -16, -8, -4):                                            # the east-west hall
        for side in (-1, 1):
            s.box((x + 2, side * 2.42, top / 2), (0.3, 0.16, top), K.STEEL_DARK)
        lights.append((x, 0.0, 1.6, 0.5))
    for y in (2.0, 5.0, 11.0, 15.0, 19.0):                                       # the north-south hall
        s.box((2.42, y + 1.5, top / 2), (0.16, 0.3, top), K.STEEL_DARK)
        if not 9 < y + 1.5 < 14:
            s.box((-2.42, y + 1.5, top / 2), (0.16, 0.3, top), K.STEEL_DARK)
        lights.append((0.0, y, 0.5, 1.6))
    for side in (-1, 1):
        s.stick((-27, side * 2.1, 4.55), (2.1 * (1 if side < 0 else -1), side * 2.1, 4.55), 0.1, 0.1, K.STEEL, 6)       # pipes
        s.stick((-side * 2.1, side * 2.1, 4.55), (-side * 2.1, 30, 4.55), 0.1, 0.1, K.STEEL, 6)
        s.stick((-27, side * 1.8, 4.7), (-2.5, side * 1.8, 4.7), 0.05, 0.05, K.CANDY, 5)
    s.box((-12.7, -2.47, 1.15), (28.6, 0.06, 0.16), K.YELLOW)                     # a stripe at paw height
    s.box((-14.5, 2.47, 1.15), (24.0, 0.06, 0.16), K.YELLOW)
    s.box((2.47, 13.5, 1.15), (0.06, 32.0, 0.16), K.YELLOW)
    s.box((-2.47, 7.4, 1.15), (0.06, 7.0, 0.16), K.YELLOW)
    s.box((-2.47, 17.6, 1.15), (0.06, 8.4, 0.16), K.YELLOW)
    for i in range(9):                                                           # lockers
        x = -22 + i
        s.box((x, 2.2, 1.05), (0.92, 0.5, 2.1), (K.CANDY, K.GEAR_GREY, K.PINE)[i % 3])
        s.box((x, 1.94, 1.6), (0.6, 0.02, 0.18), K.GEAR)
        s.box((x + 0.3, 1.94, 1.0), (0.06, 0.03, 0.2), K.STEEL)
    for x, size in ((-7.9, 0.8), (-6.9, 0.8), (-7.4, 0.8), (-4.2, 0.8)):
        crate(s, x, -2.07, 0.8 if x == -7.4 else 0.0, size, 0.0, f1.CRATE if x != -6.9 else K.GEAR_GREY)
    s.box((0.2, -2.45, 2.3), (2.6, 0.08, 1.3), K.LEATHER)                         # notice board at the corner
    for i in range(6):
        s.box((-0.8 + 0.4 * i, -2.4, 2.1 + 0.25 * (i % 2)), (0.3, 0.02, 0.36), (K.TRIM, K.YELLOW, K.TRIM, K.CYAN)[i % 4], 0.0)
    s.stick((2.3, -2.2, 0.9), (2.3, -2.2, 1.5), 0.11, 0.11, K.CANDY, 10)          # fire extinguisher
    for i in range(6):                                                           # coat hooks and scarves
        y = 14.6 + 0.6 * i
        s.box((-2.44, y, 2.0), (0.1, 0.08, 0.08), K.STEEL)
        s.box((-2.42, y, 1.55), (0.06, 0.16, 0.9), (K.CANDY, K.ELF_GREEN, K.GOLD)[i % 3])
    s.box((-8.0, 14.7, 0.45), (1.8, 1.2, 0.9), K.PLANK)                           # the mess room
    for dx in (-0.5, 0.0, 0.5):
        s.stick((-8.0 + dx, 14.6, 0.9), (-8.0 + dx, 14.6, 1.1), 0.08, 0.09, K.CANDY, 8)
    s.box((-10.44, 12.2, 2.2), (0.1, 3.0, 1.6), K.SANTA_DARK)
    # the mine entrance
    for side in (-1, 1):
        s.box((side * 2.25, 22.8, 1.9), (0.3, 0.3, 3.8), K.PLANK)
        s.box((side * GAUGE_HALF, 27.4, 0.07), (0.1, 5.4, 0.14), K.STEEL)
        s.box((side * 1.55, 29.9, 1.7), (0.3, 0.3, 3.4), K.PLANK)
    s.box((0, 22.8, 3.95), (4.9, 0.36, 0.3), K.PLANK)
    s.box((0, 29.9, 3.5), (3.5, 0.3, 0.3), K.PLANK)
    s.box((0, 29.96, 1.7), (2.8, 0.1, 3.4), K.INK)                                # the dark way on
    for i in range(8):
        s.box((0, 24.9 + 0.7 * i, 0.03), (1.6, 0.2, 0.06), K.PLANK)
    for i in range(7):
        s.box((1.8 + rng.uniform(-0.3, 0.3), 28.4 + rng.uniform(-0.4, 1.2), 0.25 + 0.2 * (i % 3)), (rng.uniform(0.4, 0.8),) * 3,
              K.mix(K.ICE, WHITE_GLOW, rng.uniform(0, 0.6)), rng.uniform(0, 1), taper=(0.6, 0.7))
    s.stick((2.3, 24.0, 0.0), (2.42, 24.15, 1.5), 0.03, 0.03, K.PLANK, 5)          # pickaxes
    s.stick((2.25, 24.0, 1.42), (2.45, 24.45, 1.5), 0.03, 0.01, K.STEEL, 5)
    s.stick((2.3, 24.6, 0.0), (2.42, 24.7, 1.5), 0.03, 0.03, K.PLANK, 5)
    drum(s, -2.0, 29.2, K.YELLOW)
    s.stick((1.9, 26.0, top), (1.9, 26.0, 3.5), 0.02, 0.02, K.GEAR, 4)
    s.build("Corridors")
    f1.glow_set(lambda g: [g.box((x, y, top - 0.03), (w, d, 0.06), K.TRIM) for x, y, w, d in lights], "CorridorLights", WHITE_GLOW, 4.0)
    f1.glow_set(lambda g: [g.ball((1.9, 26.0, 3.4), (0.12, 0.12, 0.16), K.YELLOW), g.box((-10.3, 12.2, 2.2), (0.05, 2.4, 1.1), K.YELLOW)], "MineLantern", WARM_GLOW, 3.5)
    white = fs.flat_material("Sign_White", (0.92, 0.94, 0.96, 1))
    fs.add_text("NO RUNNING\n(please)", (DOOR_1 + 0.17, 0, 4.15), 0.42, white, rotation=(HALF_PI, 0, HALF_PI))
    fs.add_text("MESS HALL  <      >  MINE", (0.2, -2.38, 3.3), 0.3, white, rotation=(HALF_PI, 0, math.pi))
    fs.add_text("SECTOR B", (0, DOOR_2 - 0.17, 4.15), 0.55, white)
    fs.add_text("MINE\nknock first", (0, DOOR_3 - 0.17, 4.15), 0.42, white)
    fs.add_text("WAY OUT", (0, DOOR_3 + 0.17, 4.15), 0.5, white, rotation=(HALF_PI, 0, math.pi))
    K.polar_light("cave")
    for x in (-22, -15, -8, -2):
        K.add_lamp((x, 0, 4.2), 170, (0.75, 0.9, 1.0))
    for y in (4, 10.5, 16, 20):
        K.add_lamp((0, y, 4.2), 170, (0.75, 0.9, 1.0))
    K.add_lamp((1.7, 26.0, 3.2), 320, (1.0, 0.8, 0.5))
    K.add_lamp((-7.5, 12.2, 3.6), 110, (1.0, 0.8, 0.5))
    cart, lantern = make_cart()
    cart.location, cart.rotation_euler = (0, 27.3, 0.14), (0, 0, HALF_PI)
    return CORRIDOR_SOLIDS


def double_door(shot, where, along_x, opens):
    """Two steel leaves across a 3.2 m opening, swinging away from where the runners come from."""
    x, y = where
    if along_x:                                                                  # hall runs along X: leaves lie along Y
        f1.add_door(shot, (x, y + 1.6, 0), 1.58, 3.25, -HALF_PI, HALF_PI, opens, colour=K.STEEL)
        f1.add_door(shot, (x, y - 1.6, 0), 1.58, 3.25, HALF_PI, -HALF_PI, opens, colour=K.STEEL)
    else:
        f1.add_door(shot, (x - 1.6, y, 0), 1.58, 3.25, 0.0, HALF_PI, opens, colour=K.STEEL)
        f1.add_door(shot, (x + 1.6, y, 0), 1.58, 3.25, math.pi, -HALF_PI, opens, colour=K.STEEL)


def shot_chase_base(shot):
    """Through the corridors with the whole base after them. Ice is not a running surface."""
    solids = corridor_set()
    dog_path = Path([(0, -17, 0.6), (1.1, -12, 0.5), (3.4, -1.3, 0.5), (4.1, 0.5, 2.6), (5.4, 0.5, 8), (6.3, 0.5, 12.2), (8.8, 0.5, 22),
                     (9.6, 0.7, 24.4), (10.0, 0.9, 24.8), (16.4, 0.9, 24.8), (17.2, 1.25, 25.5), (19, 1.25, 25.5)])
    tux_path = Path([(0, -15.0, -0.6), (0.65, -12, -0.5), (2.95, -1.6, -0.6), (3.65, -0.6, 2.2), (4.95, -0.6, 8), (5.85, -0.6, 12.2),
                     (8.35, -0.6, 22), (9.1, -0.8, 24.2), (9.5, -0.9, 24.6), (16.2, -0.9, 24.6), (17.0, -1.25, 25.5), (19, -1.25, 25.5)])
    stops = (4.85, 5.1, 5.6)
    chasers = [Path([(0, -25.4, 0.8), (2.82, -12, 0.8), (4.25, -3, 0.8), (stops[0], 1.55, 0.7), (20, 1.55, 0.7)]),
               Path([(0, -24.2, -0.8), (0.35, -24.2, -0.8), (2.92, -12, -0.8), (4.45, -3, -0.9), (stops[1], 0.0, -0.9), (20, 0.0, -0.9)]),
               Path([(0, -26.2, 0.0), (0.6, -26.2, 0.0), (3.6, -12, 0.0), (5.0, -4.2, 0.7), (stops[2], -2.5, 0.9), (20, -2.5, 0.9)])]
    late = [Path([(0, -7.0, 12.2), (6.9, -7.0, 12.2), (7.6, -0.2, 12.2), (8.7, -0.2, 12.2), (10.9, -0.2, 20.4), (20, -0.2, 20.4)]),
            Path([(0, -9.2, 12.5), (7.2, -9.2, 12.5), (8.0, -4.5, 12.2), (8.9, -4.5, 12.2), (9.5, -1.2, 12.3), (11.5, -1.2, 17.6), (11.9, -1.2, 18.1), (20, -1.2, 18.1)])]
    double_door(shot, (DOOR_1, 0), True, K.near_times([dog_path, tux_path] + chasers, (DOOR_1, 0, 0), 2.4))
    double_door(shot, (0, DOOR_2), False, K.near_times([dog_path, tux_path], (0, DOOR_2, 0), 2.4))
    shut = K.near_times([dog_path, tux_path], (0, DOOR_3, 0), 2.4)
    double_door(shot, (0, DOOR_3), False, shut[:1])
    slam = shut[0][1] + 0.4
    f1.add_door(shot, (-2.5, SIDE_DOOR[0], 0), 2.36, 3.25, HALF_PI, HALF_PI, K.near_times(late, (-3.2, 12.2, 0), 2.8), colour=K.STEEL)

    dog, tux = K.make_dog(), K.make_tuxedo()
    knocks = (11.2, 11.6, 12.0, 14.9, 15.3)

    def dog_act(pose, t):
        pose["heading"] = lerp(dog_path.heading(t), -HALF_PI, pulse(t, 10.1, 15.4, 0.35))       # backs away from the door, watching it
        pose["roll"] = 0.35 * pulse(t, 3.5, 4.3, 0.25)                                         # leaning out round the corner
        jolt = max(pulse(t, k, k + 0.25, 0.08) for k in knocks)
        pose["lift"] = pose.get("lift", 0.0) + 0.08 * jolt
        return pose

    shot.actor(dog, K.turkey_actor(dog_path, extra=dog_act, worry=lambda t: 0.9 - 0.3 * ramp(t, 15.5, 16.5), glance=lambda t: -1.0 * (1 - ramp(t, 9.5, 10)),
                                   lids=lambda t: -0.4, talk=[(3.6, 4.6), (13.8, 14.8), (16.0, 16.8)], seed=0.2,
                                   crouch=lambda t: 0.5 * pulse(t, 10.3, 13.6, 0.3), look=lambda t: -1.2 * pulse(t, 15.4, 17.0, 0.3)))
    shot.dust(dog_path, colour=K.SNOW)

    def tux_act(pose, t):
        pose["heading"] = lerp(tux_path.heading(t), -HALF_PI, pulse(t, 9.7, 14.9, 0.35))
        pose = blend(pose, dict(pose, UpperArm_L=(1.25, 0, -0.5)), pulse(t, 15.2, 16.2, 0.2))    # "mine cart."
        return prone(pose, pulse(t, 0.25, 2.7, 0.25) + pulse(t, 4.9, 8.0, 0.25))

    shot.actor(tux, K.person(tux_path, extra=tux_act, waddle=0.2, talk=[(15.4, 16.0), (16.8, 17.8)],
                             look=lambda t: 1.2 * pulse(t, 15.3, 16.4, 0.3)))

    bears = K.make_bears(5)
    for i, (bear, path) in enumerate(zip(bears[:3], chasers)):
        stop = stops[i]

        def act(pose, t, i=i, stop=stop, path=path):
            skid = pulse(t, stop - 0.75, stop + 0.05, 0.15)
            add_turn(pose, "Spine", pitch=0.15 - 0.5 * skid)
            pose = arms_up(pose, 0.8 * skid, 3 * t + i, 0.5)
            if i == 0:                                                           # flat against the end wall
                pose["heading"] = lerp(path.heading(t), 0.0, ramp(t, stop - 0.4, stop))
                splat = ramp(t, stop - 0.05, stop + 0.1) * (1 - ramp(t, 7.4, 8.0))
                pose = blend(pose, dict(pose, UpperArm_L=(0, 0, 0.35), UpperArm_R=(0, 0, -0.35), ForeArm_L=(0, 0, 0), ForeArm_R=(0, 0, 0), Head=(0.4, 0, 0)), splat)
                return pose
            pose["heading"] = lerp(path.heading(t), 0.15 * (i - 1.5), ramp(t, stop - 0.4, stop))
            pose = fallen(pose, ramp(t, stop - 0.15, stop + 0.15))
            sorry = pulse(t, 6.0 + 0.5 * (i - 1), 7.4 + 0.5 * (i - 1), 0.2)
            return blend(pose, dict(pose, UpperArm_R=(0.3, 0, -1.0), Head=(0.9, 0, 0)), sorry)

        shot.actor(bear, K.person(path, extra=act, lean=0.0, talk=[(5.2, 5.9)] if i == 0 else [(6.0 + 0.5 * (i - 1), 6.6 + 0.5 * (i - 1) + 0.6 * (i - 1))]))
        shot.poof(path.at(stop) + V((0.8, 0, 0.5)), stop, count=7, size=0.5, reach=1.3, colour=K.SNOW)

    def first(pose, t):
        knock = pulse(t, 11.0, 12.4, 0.15) + pulse(t, 14.7, 15.7, 0.15)
        pose = blend(pose, dict(pose, UpperArm_R=(1.3, 0, 0.9), ForeArm_R=(0, 0.9 + 0.7 * math.sin(16 * t), 0)), min(1.0, knock))
        return blend(pose, dict(pose, UpperArm_L=(0.4, 0, -0.5), ForeArm_L=(0, -1.6, 0)), pulse(t, 12.6, 14.5, 0.25))    # paw to his ear, listening

    shot.actor(bears[3], K.person(late[0], extra=first, talk=[(7.7, 8.2), (8.9, 10.2), (11.2, 12.2), (14.6, 15.4)],
                                  look=lambda t: -1.4 * pulse(t, 7.7, 8.2, 0.15) + 1.4 * pulse(t, 8.25, 8.8, 0.15)))

    def second(pose, t):
        slip = ramp(t, 11.5, 11.9)
        pose = arms_up(pose, pulse(t, 11.3, 11.9, 0.1), 3 * t, 0.5)
        pose = fallen(pose, slip)
        return blend(pose, dict(pose, UpperArm_R=(0.3, 0, -1.0), Head=(0.9, 0, 0)), pulse(t, 12.6, 13.6, 0.2))

    shot.actor(bears[4], K.person(late[1], extra=second, talk=[(12.4, 13.4)]))
    shot.poof(late[1].at(11.9) + V((0, 1.0, 0.4)), 11.85, count=6, size=0.45, reach=1.1, colour=K.SNOW)

    cams = {
        "doors": (lambda t: V((-7.5 + 0.2 * t, -1.25, 1.3)), 0.0, 2.2),
        "corner": (lambda t: V((1.6, 6.6 - 0.12 * (t - 2.2), 1.6)), 2.2, 6.9),
        "side": (lambda t: V((1.75, 17.0 + 0.1 * (t - 6.9), 1.7)), 6.9, 10.3),
        "knock": (lambda t: V((1.6 - 0.15 * (t - 10.3), 15.4, 1.5)), 10.3, 13.6),
        "mine": (lambda t: V((1.9, 26.9 + 0.1 * (t - 13.6), 1.3)), 13.6, 18.1),
    }
    shot.camera(cams["mine"][0], lambda t: V((-0.1, 24.4, 0.9)), lens=30)
    shot.cut(0.0, 2.2, cams["doors"][0], lambda t: (dog_path.at(t) + tux_path.at(t)) / 2 + V((0, 0, 0.7)), lens=28)
    shot.cut(2.2, 6.9, cams["corner"][0], lambda t: V((-0.4, 0.6, 1.3)).lerp(dog_path.at(t) + V((0, 0, 0.8)), 0.5 * (1 - ramp(t, 4.6, 5.2))), lens=24)
    shot.cut(6.9, 10.3, cams["side"][0], lambda t: V((-0.8, 12.6, 1.5)), lens=24)
    shot.cut(10.3, 13.6, cams["knock"][0], lambda t: V((-0.5, 20.6, 1.7)), lens=28)
    everyone = [dog_path, tux_path] + chasers + late
    for i, path in enumerate(everyone):
        K.check_clear(f"chase_base runner {i}", path, solids, 0, 18, radius=(0.3, 0.25, 0.55, 0.55, 0.55, 0.55, 0.55)[i])
    for name, (cam, a, b) in cams.items():
        K.check_clear("chase_base camera " + name, cam, solids, a, b, radius=0.3)
        for i, path in enumerate(everyone):                                      # nobody runs through the camera
            near = [t / 10 for t in range(int(a * 10), int(b * 10)) if (path.at(t / 10) - cam(t / 10)).xy.length < (0.55 if i < 2 else 0.85)]
            if near:
                print(f"CLIP chase_base camera {name}: runner {i} passes through it at t={near[0]:.1f}", flush=True)


# ------------------------------------------------------------- the ice mine --
MINE_FLOOR, MINE_TOP, MINE_WALL, MINE_END = -9.0, 13.0, 24.0, 172.0
SWITCH_U, BUFFER_U, BEAM_U, LEVER_U = 104.0, 132.0, 70.0, 100.0
GAUGE_HALF = 0.52


def mine_main(u):
    return V((u, 7.0 * math.sin(u / 14.0), 2.2 * math.cos(u / 10.0) - 0.02 * u))


def mine_branch(u):
    k = min(max((u - SWITCH_U) / (BUFFER_U - SWITCH_U), 0.0), 1.4)
    return mine_main(u) + V((0, 10.0 * k * k, 0.6 * k * k))


def rail_frame(track, u):
    """(point on the rail top, forward, left) at distance u along a track."""
    forward = (track(u + 0.4) - track(u - 0.4)).normalized()
    return track(u), forward, V((0, 0, 1)).cross(forward).normalized()


def on_rails(track, u, seat=(0, 0, 0)):
    p, forward, left = rail_frame(track, u)
    return p + forward * seat[0] + left * seat[1] + V((0, 0, seat[2]))


def rail_turn(track, u):
    p, forward, left = rail_frame(track, u)
    return (0.0, -math.asin(forward.z), math.atan2(forward.y, forward.x))


def mine_set():
    """The ice mine: a long cavern (x from -14 to 176) with a cart track on a timber trestle that snakes and
    dips down it, a low beam at u=70, points at u=104 where a branch swings off to a buffer and a snow pile,
    and the way out at the far end."""
    rng = random.Random(21)
    s = fs.Set()
    span = (MINE_END + 18) / 2 - 8
    s.box((span, 0, MINE_FLOOR - 0.5), (MINE_END + 34, 2 * MINE_WALL + 12, 1.0), (0.16, 0.30, 0.50, 1))
    s.box((span, 0, MINE_TOP + 0.5), (MINE_END + 34, 2 * MINE_WALL + 12, 1.0), K.ICE_DARK)
    height = MINE_TOP - MINE_FLOOR
    mid = (MINE_TOP + MINE_FLOOR) / 2
    for side in (-1, 1):
        s.box((span, side * (MINE_WALL + 3), mid), (MINE_END + 34, 6, height), K.ICE_DEEP)
        x = -14.0
        while x < MINE_END + 2:
            w, d, h = rng.uniform(3.5, 6.5), rng.uniform(1.5, 4.5), height * rng.uniform(0.35, 1.0)
            s.box((x, side * (MINE_WALL - d / 2), MINE_FLOOR + h / 2), (w, d, h), K.mix(K.ICE, K.ICE_DEEP, rng.uniform(0.2, 1.0)),
                  taper=(rng.uniform(0.3, 0.8), rng.uniform(0.3, 0.8)))
            x += w * 0.8
    s.box((-16, 0, mid), (4, 2 * MINE_WALL + 12, height), K.ICE_DEEP)
    end = mine_main(MINE_END)
    for y0, y1, z0, z1 in ((-MINE_WALL - 6, end.y - 3.2, MINE_FLOOR, MINE_TOP), (end.y + 3.2, MINE_WALL + 6, MINE_FLOOR, MINE_TOP),
                           (end.y - 3.2, end.y + 3.2, MINE_FLOOR, end.z - 0.5), (end.y - 3.2, end.y + 3.2, end.z + 4.6, MINE_TOP)):
        s.box((MINE_END + 2, (y0 + y1) / 2, (z0 + z1) / 2), (4, y1 - y0, z1 - z0), K.ICE_DEEP)
    hazard(s, (MINE_END - 0.1, end.y - 3.4, end.z + 4.8), (MINE_END - 0.1, end.y + 3.4, end.z + 4.8), width=0.5, count=10, flat=False)
    for side in (-1, 1):
        hazard(s, (MINE_END - 0.1, end.y + 3.4 * side, end.z - 0.5), (MINE_END - 0.1, end.y + 3.4 * side, end.z + 4.6), width=0.5, count=8, flat=False)

    def lay(track, a, b, legs=True):
        u = a
        while u < b:
            p, forward, left = rail_frame(track, u)
            q, _, left2 = rail_frame(track, u + 1.0)
            for side in (-1, 1):
                s.stick(p + left * side * GAUGE_HALF + V((0, 0, -0.05)), q + left2 * side * GAUGE_HALF + V((0, 0, -0.05)), 0.05, 0.05, K.STEEL, 5)
            s.box(p + V((0, 0, -0.15)), (0.22, 1.7, 0.1), K.PLANK, math.atan2(forward.y, forward.x))
            if legs and round(u - a) % 4 == 0:
                s.stick(p + left * 1.0 + V((0, 0, -0.28)), p - left * 1.0 + V((0, 0, -0.28)), 0.1, 0.1, K.PLANK, 6)
                for side in (-1, 1):
                    foot = p + left * side * 2.1
                    foot.z = MINE_FLOOR
                    s.stick(p + left * side * 0.8 + V((0, 0, -0.3)), foot, 0.11, 0.13, K.PLANK, 6)
                low = (p.z - 0.3 + MINE_FLOOR) / 2
                k = 0.5
                s.stick(p + left * (0.8 + 1.3 * k) + V((0, 0, low - p.z)), p - left * (0.8 + 1.3 * k) + V((0, 0, low - p.z)), 0.07, 0.07, K.LEATHER, 5)
            u += 1.0

    lay(mine_main, -13.0, MINE_END + 3)
    lay(mine_branch, SWITCH_U, BUFFER_U + 0.5, legs=False)
    for u in range(int(SWITCH_U) + 4, int(BUFFER_U) - 9, 4):                      # trestle under the branch, up to the shelf
        p, forward, left = rail_frame(mine_branch, u)
        for side in (-1, 1):
            foot = p + left * side * 2.1
            foot.z = MINE_FLOOR
            s.stick(p + left * side * 0.8 + V((0, 0, -0.3)), foot, 0.11, 0.13, K.PLANK, 6)
        s.stick(p + left * 1.0 + V((0, 0, -0.28)), p - left * 1.0 + V((0, 0, -0.28)), 0.1, 0.1, K.PLANK, 6)

    # the shelf at the end of the branch: buffer stop and a great heap of snow
    stop, forward, left = rail_frame(mine_branch, BUFFER_U)
    shelf = stop.z - 0.3
    turn = math.atan2(forward.y, forward.x)
    centre = stop + forward * 3.0
    s.box((centre.x, centre.y + 1.0, (shelf + MINE_FLOOR) / 2), (26, 12.5, shelf - MINE_FLOOR), K.mix(K.ICE_DEEP, K.ICE, 0.3), turn, taper=(0.9, 0.85))
    s.box(stop + forward * 0.7 + V((0, 0, 0.55)), (0.5, 2.2, 1.1), K.CANDY, turn)
    s.box(stop + forward * 0.7 + V((0, 0, 0.75)), (0.54, 2.24, 0.3), K.TRIM, turn)
    pile = stop + forward * 6.2
    for dx, dy, size in ((0, 0, 1.0), (1.8, 0.9, 0.75), (-1.4, -1.0, 0.7), (1.2, -1.3, 0.65), (-0.6, 1.5, 0.6), (3.0, -0.2, 0.55)):
        c = pile + forward * dx + left * dy
        s.ball((c.x, c.y, shelf), (3.2 * size, 2.8 * size, 2.3 * size), K.SNOW)

    # the low beam
    p, forward, left = rail_frame(mine_main, BEAM_U)
    turn = math.atan2(forward.y, forward.x)
    s.box(p + V((0, 0, 2.4)), (0.4, 7.2, 0.4), K.PLANK, turn)
    for side in (-1, 1):
        post = p + left * side * 3.3
        s.stick((post.x, post.y, MINE_FLOOR), (post.x, post.y, p.z + 2.6), 0.16, 0.14, K.PLANK, 8)
        s.stick(p + left * side * 3.3 + V((0, 0, 1.2)), p + left * side * 2.2 + V((0, 0, 2.3)), 0.07, 0.07, K.PLANK, 5)
    s.box(p - forward * 0.22 + V((0, 0, 2.42)), (0.04, 2.6, 0.34), K.YELLOW, turn)
    # lamps on the trestle, the points lever
    lanterns = []
    for u in range(8, int(MINE_END), 18):
        if abs(u - BEAM_U) < 6 or abs(u - LEVER_U) < 6:
            u += 7
        p, forward, left = rail_frame(mine_main, u)
        base = p - left * 2.3 + V((0, 0, -0.28))
        s.stick(p - left * 0.9 + V((0, 0, -0.28)), base, 0.07, 0.07, K.PLANK, 5)
        s.stick(base, base + V((0, 0, 3.6)), 0.06, 0.05, K.PLANK, 6)
        s.stick(base + V((0, 0, 3.5)), base + left * 0.5 + V((0, 0, 3.5)), 0.035, 0.035, K.STEEL, 5)
        lanterns.append(base + left * 0.5 + V((0, 0, 3.3)))
    p, forward, left = rail_frame(mine_main, LEVER_U)
    lever = p - left * 1.5 + V((0, 0, -0.28))
    s.stick(p - left * 0.9 + V((0, 0, -0.28)), lever, 0.07, 0.07, K.PLANK, 5)
    s.box(lever + V((0, 0, 0.3)), (0.4, 0.3, 0.6), K.STEEL_DARK, math.atan2(forward.y, forward.x))
    # a higher line crossing the cavern, with parked carts
    s.box((40, 0, 9.0), (1.8, 2 * MINE_WALL, 0.4), K.PLANK)
    for side in (-1, 1):
        s.box((40 + side * GAUGE_HALF, 0, 9.27), (0.1, 2 * MINE_WALL, 0.14), K.STEEL)
        for y in (-18, -9, 9, 18):
            s.stick((40 + side * 0.7, y, 8.8), (40 + side * 2.2, y, MINE_FLOOR), 0.13, 0.15, K.PLANK, 6)
    # stalagmites, stalactites, boulders
    for _ in range(90):
        x, y, h = rng.uniform(-12, MINE_END), rng.uniform(-MINE_WALL + 2, MINE_WALL - 2), rng.uniform(1.5, 7.5)
        if abs(y - mine_main(x).y) < 3.6 or (x > SWITCH_U and abs(y - mine_branch(x).y) < 8):
            continue
        s.stick((x, y, MINE_FLOOR), (x, y, MINE_FLOOR + h), 0.25 + 0.14 * h, 0.03, K.mix(K.ICE, K.ICE_DEEP, rng.uniform(0, 0.8)), 7)
    icicles(s, [(rng.uniform(-12, MINE_END), rng.uniform(-MINE_WALL, MINE_WALL)) for _ in range(130)], MINE_TOP, rng, (1.0, 4.0))
    s.build("Mine")
    crystals = []
    for _ in range(46):
        x, y = rng.uniform(-10, MINE_END - 2), rng.uniform(-MINE_WALL + 3, MINE_WALL - 3)
        if abs(y - mine_main(x).y) > 3.5 and not (x > SWITCH_U - 4 and abs(y - mine_branch(x).y) < 8):
            crystals.append((x, y, rng.uniform(0.7, 2.2), rng.random()))

    def grow(g, kind):
        for x, y, h, pick in crystals:
            if (pick < 0.6) == kind:
                for a in (0.0, 2.1, 4.2):
                    g.stick((x, y, MINE_FLOOR), (x + 0.6 * h * math.cos(a + pick), y + 0.6 * h * math.sin(a + pick), MINE_FLOOR + h * (1.0 if a == 0 else 0.7)),
                            0.2 * h, 0.03, K.CYAN, 6)
    f1.glow_set(lambda g: grow(g, True), "CrystalsCyan", (0.2, 0.9, 1.0, 1), 2.4)
    f1.glow_set(lambda g: grow(g, False), "CrystalsViolet", (0.7, 0.35, 1.0, 1), 2.4)
    f1.glow_set(lambda g: [g.ball(p, (0.14, 0.14, 0.2), K.YELLOW) for p in lanterns], "MineLanterns", WARM_GLOW, 2.5)
    f1.glow_set(lambda g: g.box((MINE_END + 3.8, end.y, end.z + 2.0), (0.2, 6.4, 5.2), K.TRIM), "MineExit", (0.75, 0.95, 1.0, 1), 3.5)
    ink = fs.flat_material("Sign_Ink", K.INK)
    beam, beam_forward, _ = rail_frame(mine_main, BEAM_U)
    fs.add_text("MIND YOUR HEAD", beam - beam_forward * 0.25 + V((0, 0, 2.42)), 0.22, ink,
                rotation=(HALF_PI, 0, -HALF_PI + math.atan2(beam_forward.y, beam_forward.x)))
    for x, y in ((40, -6.0), (40, 7.5)):
        cart, lantern = make_cart()
        cart.location, cart.rotation_euler = (x, y, 9.34), (0, 0, HALF_PI)
    K.polar_light("cave")
    for p in lanterns:
        K.add_lamp(p - V((0, 0, 0.3)), 420, (1.0, 0.78, 0.45))
    for x in (20, 75, 130):
        K.add_lamp((x, 0, MINE_TOP - 2.5), 2600, (0.55, 0.8, 1.0))
    K.add_lamp((MINE_END - 2, end.y, end.z + 2.5), 700, (0.75, 0.95, 1.0))
    return lever + V((0, 0, 0.6)), (stop, forward, left, shelf, pile)


def shot_mine_cart(shot):
    """A borrowed mine cart, a cart of very large pursuers, one low beam and one set of points."""
    lever_top, (stop, stop_forward, stop_left, shelf, pile) = mine_set()
    u_hero = lambda t: 6.0 + 8.6 * t
    gap = lambda t: steps(t, [(0, 17.0), (8.0, 9.3), (12.0, 7.0), (14.0, 6.5), (30, 6.5)])
    halt = BUFFER_U - 2.1                                                         # the bears' cart meets the buffer
    u_bear = lambda t: min(u_hero(t) - gap(t), halt)
    crash = next(t / 100 for t in range(0, 1800) if u_hero(t / 100) - gap(t / 100) >= halt)
    throw = (LEVER_U - 0.6 - 6.0) / 8.6                                           # Tuxedo's fish reaches the lever as they pass
    hero_cart, hero_lantern = make_cart()
    bear_cart, bear_lantern = make_cart(3.8, 1.9, 0.8, K.SANTA_DARK, K.TRIM)
    jolt = lambda t: 0.22 * pulse(t, crash, crash + 0.5, 0.08)
    place(shot, hero_cart, lambda t: (on_rails(mine_main, u_hero(t)), rail_turn(mine_main, u_hero(t))))
    place(shot, bear_cart, lambda t: (on_rails(mine_branch, u_bear(t)), tuple(a + b for a, b in zip(rail_turn(mine_branch, u_bear(t)), (0, jolt(t), 0)))))
    for obj in (hero_cart, bear_cart):
        shot.outlined.objects.link(obj)
    heading = lambda track, u: rail_turn(track, u)[2]
    for cart_u, track, seat, power in ((u_hero, mine_main, (1.3, 0.5, 1.5), 70), (u_bear, mine_branch, (2.0, 0.8, 1.9), 110)):
        lamp = K.add_lamp((0, 0, 0), power, (1.0, 0.8, 0.5))
        place(shot, lamp, lambda t, cart_u=cart_u, track=track, seat=seat: (on_rails(track, cart_u(t), seat), (0, 0, 0)))

    dog, tux = K.make_dog(), K.make_tuxedo()
    floor = 0.42

    def dog_ride(pose, t):
        pose["at"], pose["heading"] = on_rails(mine_main, u_hero(t), (-0.5, 0, floor)), heading(mine_main, u_hero(t))
        add_turn(pose, "Body", roll=0.12 * math.sin(u_hero(t) / 14.0 + 1.5))
        wave = pulse(t, 12.9, 14.2, 0.2)
        pose["Wing1_R"] = tuple(a + (b - a) * wave for a, b in zip(pose["Wing1_R"], (0.3, 0.2, -0.9 + 0.3 * math.sin(9 * t))))
        pose["fold"] = pose.get("fold", 0.0) * (1 - wave)
        return pose

    back = lambda t: 2.6 * (pulse(t, 1.6, 3.4, 0.3) + pulse(t, 8.4, 10.2, 0.3) + pulse(t, 12.6, 14.4, 0.3))
    shot.actor(dog, K.turkey_actor(extra=dog_ride, look=back, worry=lambda t: 1.0 - 0.8 * pulse(t, 12.8, 14.4, 0.3), lids=lambda t: -0.5,
                                   talk=[(4.6, 5.8), (13.0, 13.7)], crouch=lambda t: 0.7 * pulse(t, 6.9, 7.8, 0.2), seed=0.5))

    def tux_ride(pose, t):
        pose["at"], pose["heading"] = on_rails(mine_main, u_hero(t), (0.6, 0, floor)), heading(mine_main, u_hero(t))
        add_turn(pose, "Spine", pitch=0.2, roll=0.15 * math.sin(u_hero(t) / 14.0 + 1.5))
        pose = blend(pose, dict(pose, UpperArm_L=(1.2, 0, -0.9), ForeArm_L=(0, -0.6, 0)), pulse(t, 3.6, 4.8, 0.2))       # lets the brake off
        pose = blend(pose, dict(pose, UpperArm_R=(1.5, 0, -0.2)), pulse(t, throw - 0.7, throw - 0.25, 0.12))              # winds up...
        return blend(pose, dict(pose, UpperArm_R=(0.6, 0, 0.3)), pulse(t, throw - 0.3, throw + 0.4, 0.1))                 # ...and throws

    shot.actor(tux, K.person(extra=tux_ride, talk=[(3.8, 4.5), (10.2, 10.7)], look=lambda t: -1.0 * pulse(t, throw - 0.8, throw + 0.3, 0.2)))

    # the fish (standard rations) that throws the points
    f = fs.Set()
    f.ball((0, 0, 0), (0.2, 0.05, 0.08), (0.55, 0.65, 0.75, 1))
    f.box((-0.22, 0, 0), (0.12, 0.02, 0.16), (0.45, 0.55, 0.68, 1), taper=(1, 0.3))
    f.ball((0.12, 0.04, 0.02), (0.015,) * 3, K.INK)
    fish = f.build("Fish")

    def fish_at(t):
        k = min(max((t - (throw - 0.3)) / 0.3, 0.0), 1.0)
        start = on_rails(mine_main, u_hero(t), (0.7, -0.35, floor + 0.75))
        if t > throw:
            return lever_top + V((0.5 * (t - throw), 0, 1.2 * (t - throw) - 4.9 * (t - throw) ** 2)), (0, 9 * t, 0)
        return start.lerp(lever_top, k) + V((0, 0, 0.5 * math.sin(math.pi * k))), (0, 9 * t, heading(mine_main, u_hero(t)))
    place(shot, fish, fish_at)
    K.show(shot, fish, throw - 0.3, throw + 1.2)
    p = fs.Set()
    p.stick((0, 0, 0), (0, 0, 0.8), 0.03, 0.03, K.STEEL, 6)
    p.ball((0, 0, 0.9), (0.05, 0.2, 0.2), K.CANDY)
    paddle = p.build("PointsLever")
    lever_turn = heading(mine_main, LEVER_U)
    place(shot, paddle, lambda t: (lever_top, (0, lerp(-0.55, 0.55, ramp(t, throw, throw + 0.12)), lever_turn)))

    # the bears: three in the cart until the beam takes one
    bears = K.make_bears(3)
    seats = (1.15, 0.0, -1.15)
    beam_p, beam_forward, beam_left = rail_frame(mine_main, BEAM_U)
    landings = [pile - stop_forward * 1.6 + stop_left * 0.9, pile + stop_forward * 0.4 - stop_left * 0.8]
    for i, (bear, seat) in enumerate(zip(bears, seats)):
        at_beam = next(t / 100 for t in range(0, 1800) if u_bear(t / 100) + seat >= BEAM_U - 0.45)
        size = bear.scale[0]

        def ride(pose, t, i=i, seat=seat, at_beam=at_beam, size=size):
            u = u_bear(t)
            pose["at"], pose["heading"] = on_rails(mine_branch, u, (seat, 0.25 * (i - 1), 0.47)), heading(mine_branch, u)
            add_turn(pose, "Spine", pitch=0.15, roll=0.12 * math.sin(u / 14.0 + 1.5))
            pose = blend(pose, dict(pose, UpperArm_L=(0.7, 0, -1.2), UpperArm_R=(0.7, 0, 1.15), ForeArm_L=(0, -0.5, 0), ForeArm_R=(0, 0.5, 0)), 1.0)   # paws on the rim
            if i == 0:
                pose = point_arm(pose, pulse(t, 2.0, 4.0, 0.3) + pulse(t, 10.6, 12.2, 0.3))                         # "follow that cart, please"
            if i < 2:
                duck = pulse(t, at_beam - 0.85, at_beam + 0.3, 0.2)
                add_turn(pose, "Spine", pitch=1.15 * duck)
                add_turn(pose, "Head", pitch=0.5 * duck)
                pose["lift"] = pose.get("lift", 0.0) - 0.36 * duck
                if t > crash:                                                     # out of the cart and into the snow
                    k = min((t - crash) / 0.9, 1.0)
                    land = landings[i] + V((0, 0, shelf + 1.75 - pile.z * 0 - 1.05 * size - landings[i].z))
                    pose["at"] = on_rails(mine_branch, halt, (seat, 0.25 * (i - 1), 0.47)).lerp(land, k) + V((0, 0, 2.2 * math.sin(math.pi * k)))
                    pose["roll"] = 0.0
                    add_turn(pose, "Spine", pitch=-0.2 * math.sin(math.pi * k))
                    pose = arms_up(pose, ramp(t, crash, crash + 0.2), 2 * t + i, 0.35 * (1 - ramp(t, crash + 1.6, crash + 2.2)))
                    add_turn(pose, "Head", roll=0.25 * math.sin(5 * t + i) * ramp(t, crash + 0.9, crash + 1.2))     # seeing stars
            else:
                add_turn(pose, "Head", yaw=0.0)
                if t > at_beam:                                                   # folded over the beam like washing
                    k = ramp(t, at_beam, at_beam + 0.25)
                    hung = beam_p - beam_forward * 0.3 + V((0, 0, 2.62 - 1.06 * size))
                    pose["at"] = on_rails(mine_branch, u_bear(at_beam), (seat, 0, 0.47)).lerp(hung, k)
                    pose["heading"] = heading(mine_main, BEAM_U)
                    pose = blend(pose, dict(pose, Spine=(1.0, 0, 0), Chest=(0.5, 0, 0), Head=(0.7, 0, 0), UpperArm_L=(0.6, 0, -1.0), UpperArm_R=(0.6, 0, 1.0),
                                            Thigh_L=(0.25 + 0.3 * math.sin(9 * t), 0, 0), Thigh_R=(0.25 - 0.3 * math.sin(9 * t), 0, 0)), k)
            return pose

        look = (lambda t: 0.0) if i < 2 else (lambda t, at_beam=at_beam: 2.6 * pulse(t, at_beam - 2.4, at_beam, 0.3))   # waving to someone behind
        talks = ([(7.6, 8.3), (12.4, 13.2), (16.2, 16.8)], [(8.2, 8.8), (16.8, 17.8)], [(8.7, 9.0), (9.4, 10.4)])[i]
        shot.actor(bear, K.person(extra=ride, look=look, talk=talks))
    shot.poof(stop + V((0, 0, 0.8)), crash, count=8, size=0.6, reach=1.6, colour=K.SNOW)
    for i, land in enumerate(landings):
        shot.poof(V((land.x, land.y, shelf + 1.6)), crash + 0.85, count=9, size=0.7, reach=1.9, colour=K.SNOW)
    shot.poof(beam_p + V((0, 0, 2.3)), next(t / 100 for t in range(0, 1800) if u_bear(t / 100) - 1.15 >= BEAM_U - 0.45), count=6, size=0.3, reach=0.8, colour=f1.DUST)

    def beside(track, u, ahead=0.0, left=0.0, up=0.0):
        p, forward, side = rail_frame(track, u + ahead)
        return p + side * left + V((0, 0, up))

    lead = lambda t: beside(mine_main, u_hero(t), 7.5, 1.3, 1.7)
    faces = lambda t: beside(mine_main, u_hero(t), 3.2, 1.15, 1.3)
    bear_cam = lambda t: beside(mine_main, u_bear(t), 5.2, 2.45, 1.85)
    points_cam = beside(mine_main, 110.5, 0, 3.4, 1.7)
    crash_cam = stop - stop_forward * 6.5 + stop_left * 5.5 + V((0, 0, 2.6))
    tail = lambda t: beside(mine_main, u_hero(t), -6.5, -0.4, 2.3)
    shot.camera(lead, lambda t: beside(mine_main, u_hero(t), -2.5, 0, 1.0), lens=28)
    shot.cut(0.0, 2.2, lambda t: V((33 - 0.8 * t, -15.5, 3.5)), lambda t: beside(mine_main, u_hero(t), -6, 0, 0.5), lens=24)       # the whole trestle
    shot.cut(3.6, 6.0, faces, lambda t: beside(mine_main, u_hero(t), 0.1, 0, 1.0), lens=38)                                       # brake's off
    shot.cut(7.5, 10.2, bear_cam, lambda t: beside(mine_main, u_bear(t), -0.8, 0, 1.9), lens=28)                                  # the beam
    shot.cut(10.2, 12.5, points_cam, lambda t: lever_top.lerp(beside(mine_main, min(u_hero(t), 108), 0, 0, 0.9), 0.5), lens=26)   # the points
    shot.cut(14.3, 17.1, crash_cam, lambda t: (stop + stop_forward * 2.5 + V((0, 0, 1.2))), lens=24)                              # end of the line
    shot.cut(17.1, 18.1, tail, lambda t: beside(mine_main, u_hero(t), 9, 0, 1.2), lens=28)                                        # the way out
    posts = [(beam_p.x - 0.4, beam_p.x + 0.4, beam_p.y - 3.7, beam_p.y - 3.0), (beam_p.x - 0.4, beam_p.x + 0.4, beam_p.y + 3.0, beam_p.y + 3.7),
             (39, 41, -MINE_WALL, MINE_WALL, 8.6, 10.6), (MINE_END, 200, -40, mine_main(MINE_END).y - 3.2), (MINE_END, 200, mine_main(MINE_END).y + 3.2, 40),
             (beam_p.x - 0.3, beam_p.x + 0.3, beam_p.y - 3.6, beam_p.y + 3.6, beam_p.z + 2.2, beam_p.z + 2.6)]
    for name, cam, a, b in (("lead", lead, 2.2, 14.3), ("faces", faces, 3.6, 6.0), ("bears", bear_cam, 7.5, 10.2), ("points", lambda t: points_cam, 10.2, 12.5),
                            ("crash", lambda t: crash_cam, 14.3, 17.1), ("tail", tail, 17.1, 18)):
        K.check_clear("mine_cart camera " + name, cam, posts, a, b, radius=0.3)
        low = [t / 10 for t in range(int(a * 10), int(b * 10)) if not (MINE_FLOOR + 0.5 < cam(t / 10).z < MINE_TOP - 4.2 and abs(cam(t / 10).y) < MINE_WALL - 5)]
        if low:
            print(f"CLIP mine_cart camera {name}: outside the cavern at t={low[0]:.1f}", flush=True)


# ------------------------------------------------------------------ voices --
VOICE = {
    "snowman": ("The front door", [
        (0.3, "SFX", "Night wind. A generator hums. Snow creaks."),
        (0.8, "NARRATOR", "Night. The bears' front door. Security is tight... but polite."),
        (3.2, "BEAR", "*(Gary, turning)* Hm?"),
        (5.0, "BEAR", "One... two... three snowmen."),
        (6.6, "BEAR", "Kevin? Did we build three?"),
        (8.0, "BEAR 2", "*(Kevin, by the fire)* I only did the hats."),
        (9.4, "NARRATOR", "A master of disguise."),
        (10.4, "DOG", "*(muffled, teeth chattering)* I am a warm-weather bird."),
        (11.4, "SFX", "A long belly-slide whoosh, left to right."),
        (13.4, "BEAR", "Did a penguin just go past?"),
        (14.6, "BEAR 2", "At the North Pole, Gary? After you with the cocoa."),
    ]),
    "ice_slide": ("The ice slide", [
        (0.2, "SFX", "Echoing rush of ice. Wind in a tunnel."),
        (0.4, "DOG", "*(one long scream, bouncing off the walls)* Aaaaaaah!"),
        (3.4, "TUXEDO", "*(calm, on his belly)* Lean into the corners."),
        (5.0, "SFX", "Whoosh past the camera."),
        (6.6, "DOG", "*(going right round the ceiling)* Which way is dooooown?"),
        (9.8, "DOG", "I am a WARM... WEATHER... BIRD!"),
        (11.7, "TUXEDO", "Noted."),
        (12.6, "NARRATOR", "And so, by the scenic route, into the base."),
    ]),
    "bear_base": ("The Borer hall", [
        (0.4, "SFX", "A huge cold room: machine hum, dripping, distant hammering."),
        (1.0, "NARRATOR", "Deep in the glacier: the hall of the polar bear commandos."),
        (3.2, "NARRATOR", "And their pride and joy. The Borer."),
        (5.0, "FROST", "Bears! Tonight is the night."),
        (7.0, "FROST", "Operation... *(voice cracks, high)* Coo-kie... Jar."),
        (9.5, "BEAR", "*(all the bears, impressed)* Ooooooh."),
        (11.0, "BEAR", "Sir, a question, sir -"),
        (11.9, "BEAR 2", "No, no. After you, Corporal."),
        (13.1, "SFX", "The drill suddenly spins up, deafening, then winds down."),
        (13.3, "BEAR", "*(yelp)*"),
        (15.2, "BEAR 2", "*(from the console)* Sorry! Wrong button!"),
        (17.0, "FROST", "At midnight we tunnel under Klaus Industries..."),
        (19.0, "FROST", "...and take every last *(crack)* coo-kie."),
        (20.4, "SFX", "The bears cheer. Boots stamp."),
        (20.6, "DOG", "*(tiny)* Gobble."),
        (21.2, "TUXEDO", "Noted."),
    ]),
    "eavesdrop": ("On the ledge", [
        (0.3, "SFX", "The hall below, muffled. Frost's voice echoing."),
        (0.6, "TUXEDO", "*(whisper)* Operation Cookie Jar. They are after the Cookie Vault."),
        (3.2, "DOG", "*(whisper, shivering)* I can't feel my wattle."),
        (4.6, "TUXEDO", "*(whisper)* Noted."),
        (5.2, "FROST", "*(below)* Every cookie ever left out for Klaus!"),
        (7.2, "DOG", "Ah... ah..."),
        (7.9, "DOG", "CHOO!"),
        (8.5, "SFX", "A snowball rolls... and drops off the ledge."),
        (9.95, "SFX", "Bonk. On a beret."),
        (10.0, "FROST", "Oof!"),
        (11.0, "SFX", "It bounces, and rolls between the boots."),
        (12.8, "FROST", "Is that... a snowman's head?"),
        (14.6, "DOG", "*(very small)* Gobble."),
        (15.0, "FROST", "INTRUDERS! Sound the - *(crack)* - the alarm! Please!"),
        (15.3, "SFX", "Jingle-bell alarm. Twenty-one bears start running."),
        (16.4, "TUXEDO", "Door."),
        (17.2, "SFX", "Dog bursts out of the snowman. Scrabbling feet."),
    ]),
    "chase_base": ("Corridors", [
        (0.2, "SFX", "Alarm bells. Claws and boots skittering on ice."),
        (0.8, "NARRATOR", "Rule one of running on ice: don't."),
        (3.6, "DOG", "Whoa - whoa - whoa!"),
        (4.9, "SFX", "Three very large skids. Three very large thuds."),
        (5.2, "BEAR", "Brakes! Brakes!"),
        (6.0, "BEAR 2", "Sorry!"),
        (6.5, "BEAR 3", "No, no. My fault entirely."),
        (7.7, "BEAR 4", "*(stepping out of the mess room)* Hello?"),
        (8.9, "BEAR 4", "Oh! Excuse me! Stop, please!"),
        (9.3, "SFX", "A steel door slams."),
        (11.2, "BEAR 4", "*(knocking politely)* Knock, knock. It's the bears."),
        (12.4, "BEAR 5", "*(slipping over)* Whoops -"),
        (13.8, "DOG", "*(panting)* Are they still there?"),
        (14.6, "BEAR 4", "*(through the door)* Yes. Hello."),
        (15.4, "TUXEDO", "Mine cart."),
        (16.0, "DOG", "It's theirs, actually."),
        (16.8, "TUXEDO", "Noted. Get in."),
    ]),
    "mine_cart": ("The ice mine", [
        (0.2, "SFX", "Iron wheels on rails, echoing in a cavern."),
        (0.8, "NARRATOR", "The ice mine. Forty kilometres of track, and no seat belts."),
        (3.8, "TUXEDO", "Brake's off."),
        (4.6, "DOG", "There was a BRAKE?"),
        (7.6, "BEAR", "Low beam, gentlemen. After you."),
        (8.2, "BEAR 2", "Thank you, Gary."),
        (8.7, "BEAR 3", "Oof."),
        (9.4, "BEAR 3", "*(left behind, cheerful)* I'm fine! Carry on!"),
        (10.2, "TUXEDO", "Points."),
        (10.7, "SFX", "A fish hits a lever. Clunk."),
        (12.4, "BEAR", "Oh dear. Wrong line."),
        (13.0, "DOG", "*(waving)* Sorry!"),
        (15.2, "SFX", "Buffers. A crash, then two soft thumps in deep snow."),
        (16.2, "BEAR", "After you."),
        (16.8, "BEAR 2", "*(muffled)* I think we've arrived."),
        (17.2, "NARRATOR", "Next stop: the Borer."),
    ]),
    "borer_launch": ("The Borer goes", [
        (0.1, "SFX", "Alarm bells. The great drill winds up to a howl."),
        (0.6, "FROST", "All aboard! Mind the step."),
        (2.2, "BEAR", "After you."),
        (2.6, "BEAR 2", "No, after you."),
        (3.6, "FROST", "Forward! To the *(crack)* coo-kies!"),
        (5.6, "BEAR 3", "*(running up, too late)* Excuse me! Wait for me, please!"),
        (6.6, "NARRATOR", "Launch time. And our heroes are... late."),
        (8.6, "DOG", "We missed it!"),
        (9.8, "TUXEDO", "Not yet. Jump."),
        (11.0, "DOG", "I'm a turkey! We don't -"),
        (11.5, "SFX", "Flapping. Falling."),
        (12.1, "SFX", "Two thuds on a steel deck."),
        (13.2, "DOG", "*(clinging on)* I am a warm-weather bird!"),
        (14.2, "TUXEDO", "Noted."),
        (14.7, "SFX", "The drill bites the ice: grinding, cracking, roaring."),
        (15.3, "NARRATOR", "Next stop: the North Pole."),
    ]),
}

SOUND = [   # (shot, seconds into shot, effect, volume 0-1, length in seconds or None)
    ("snowman", 0.0, "wind", 0.45, 16), ("snowman", 0.0, "hum", 0.15, 16), ("snowman", 0.4, "steps_snow", 0.5, 2.4),
    ("snowman", 3.1, "sting", 0.5, None), ("snowman", 3.7, "steps_boot", 0.5, 1.2), ("snowman", 7.6, "steps_boot", 0.5, 1.1),
    ("snowman", 8.7, "steps_snow", 0.6, 3.6), ("snowman", 11.3, "slide", 0.8, 3.4), ("snowman", 11.3, "whoosh", 0.6, None),
    ("snowman", 14.0, "sleigh_bells", 0.25, 2.0),
    ("ice_slide", 0.0, "slide", 0.9, 14), ("ice_slide", 0.0, "wind", 0.5, 14), ("ice_slide", 4.9, "whoosh", 0.9, None),
    ("ice_slide", 6.5, "whoosh", 0.6, None), ("ice_slide", 8.0, "squeak", 0.5, None), ("ice_slide", 10.2, "whoosh", 0.7, None),
    ("ice_slide", 11.1, "thud", 0.6, None), ("ice_slide", 11.4, "thud", 0.5, None), ("ice_slide", 13.0, "chime", 0.5, None),
    ("bear_base", 0.0, "hum", 0.4, 22), ("bear_base", 0.0, "rumble", 0.2, 22), ("bear_base", 4.6, "sting", 0.7, None),
    ("bear_base", 5.4, "thud", 0.5, None), ("bear_base", 7.9, "squeak", 0.7, None), ("bear_base", 9.6, "steps_boot", 0.5, 1.5),
    ("bear_base", 13.0, "drill", 1.0, 3.6), ("bear_base", 13.0, "click", 0.6, None), ("bear_base", 17.4, "thud", 0.5, None),
    ("bear_base", 19.5, "squeak", 0.7, None), ("bear_base", 20.4, "cheer", 0.9, 1.7), ("bear_base", 20.4, "steps_boot", 0.6, 1.6),
    ("bear_base", 20.6, "gobble", 0.5, None),
    ("eavesdrop", 0.0, "hum", 0.3, 15), ("eavesdrop", 7.9, "snowball", 0.8, None), ("eavesdrop", 8.5, "slide", 0.4, 0.5),
    ("eavesdrop", 9.0, "fall", 0.7, 0.95), ("eavesdrop", 9.95, "bonk", 1.0, None), ("eavesdrop", 10.95, "thud", 0.5, None),
    ("eavesdrop", 11.35, "thud", 0.35, None), ("eavesdrop", 11.4, "slide", 0.4, 1.3), ("eavesdrop", 13.6, "sting", 0.8, None),
    ("eavesdrop", 14.6, "gobble", 0.6, None), ("eavesdrop", 15.2, "alarm_bells", 0.9, 4.8), ("eavesdrop", 15.5, "steps_boot", 0.8, 3.0),
    ("eavesdrop", 17.2, "snowball", 0.9, None), ("eavesdrop", 17.3, "steps", 0.7, 2.6), ("eavesdrop", 18.1, "door", 0.7, None),
    ("chase_base", 0.0, "alarm_bells", 0.6, 9.4), ("chase_base", 0.0, "steps", 0.7, 9.8), ("chase_base", 0.3, "slide", 0.6, 2.4),
    ("chase_base", 0.6, "door", 0.8, None), ("chase_base", 2.4, "steps_boot", 0.8, 2.4), ("chase_base", 3.6, "squeak", 0.7, None),
    ("chase_base", 4.3, "slide", 0.9, 1.3), ("chase_base", 4.85, "crash", 0.9, None), ("chase_base", 5.1, "thud", 0.9, None),
    ("chase_base", 5.6, "thud", 0.8, None), ("chase_base", 4.8, "door", 0.6, None), ("chase_base", 5.0, "slide", 0.6, 3.0),
    ("chase_base", 7.0, "creak", 0.6, None), ("chase_base", 8.8, "steps_boot", 0.8, 2.4), ("chase_base", 9.3, "door", 1.0, None),
    ("chase_base", 9.4, "boom", 0.5, None), ("chase_base", 11.2, "thud", 0.5, None), ("chase_base", 11.6, "thud", 0.5, None),
    ("chase_base", 12.0, "thud", 0.5, None), ("chase_base", 11.6, "slide", 0.6, 0.4), ("chase_base", 11.9, "thud", 0.9, None),
    ("chase_base", 14.9, "thud", 0.4, None), ("chase_base", 15.3, "thud", 0.4, None), ("chase_base", 16.4, "steps", 0.5, 0.9),
    ("mine_cart", 0.0, "cart", 0.9, 18), ("mine_cart", 0.0, "rumble", 0.3, 18), ("mine_cart", 3.8, "click", 0.7, None),
    ("mine_cart", 4.0, "whoosh", 0.6, None), ("mine_cart", 6.5, "whoosh", 0.7, None), ("mine_cart", 7.4, "whoosh", 0.5, None),
    ("mine_cart", 8.65, "bonk", 1.0, None), ("mine_cart", 8.7, "creak", 0.6, None), ("mine_cart", 10.6, "whoosh", 0.5, None),
    ("mine_cart", 10.85, "splat", 0.7, None), ("mine_cart", 10.9, "click", 0.9, None), ("mine_cart", 12.2, "squeak", 0.6, None),
    ("mine_cart", 15.25, "crash", 1.0, None), ("mine_cart", 16.1, "snowball", 0.8, None), ("mine_cart", 16.15, "snowball", 0.7, None),
    ("mine_cart", 17.1, "chime", 0.4, None),
    ("borer_launch", 0.0, "alarm_bells", 0.6, 16), ("borer_launch", 0.0, "drill", 0.6, 16), ("borer_launch", 0.0, "steps_boot", 0.6, 3.4),
    ("borer_launch", 3.5, "engine", 0.8, 11), ("borer_launch", 3.5, "rumble", 0.6, 12.5), ("borer_launch", 4.5, "squeak", 0.6, None),
    ("borer_launch", 4.4, "steps_boot", 0.6, 1.5), ("borer_launch", 5.0, "door", 0.6, None), ("borer_launch", 5.6, "steps", 0.7, 4.6),
    ("borer_launch", 11.3, "whoosh", 0.7, None), ("borer_launch", 11.5, "flap", 0.8, 0.7), ("borer_launch", 12.05, "thud", 0.8, None),
    ("borer_launch", 12.25, "splat", 0.8, None), ("borer_launch", 12.3, "gobble", 0.5, None), ("borer_launch", 14.7, "ice_crack", 1.0, None),
    ("borer_launch", 14.7, "drill", 1.0, 1.3), ("borer_launch", 15.2, "ice_crack", 0.8, None), ("borer_launch", 15.6, "roar", 0.5, None),
    ("borer_launch", 15.0, "sleigh_bells", 0.3, 1.0),
]
