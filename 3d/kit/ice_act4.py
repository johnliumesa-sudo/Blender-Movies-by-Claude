"""
ACT 4 of SECRET AGENT TURKEY 3: UNDERCOVER ON ICE - the raid on Klaus Industries.

raid_begins, elf_defence, vault_fight, sleigh_launch, sleigh_duel, tree_lighting, truce, medals.
All eight shots happen on (or above) the campus at night. Built from ice_kit.py.
"""

import math, random
import bpy
from mathutils import Matrix, Vector
import ice_kit as K
V = Vector

ramp, pulse, blend, add_turn, Path, off = K.ramp, K.pulse, K.blend, K.add_turn, K.Path, K.off
STAND = K.f1.F_STAND
FPS = K.FPS
PAVING = (0.60, 0.66, 0.74, 1)
HOLE = (0.015, 0.02, 0.04, 1)
PAPER_GREEN, PAPER_BLUE = (0.10, 0.50, 0.22, 1), (0.15, 0.32, 0.75, 1)
CHIP = (0.20, 0.10, 0.05, 1)

# ------------------------------------------------------------------ places --
CRATER = V((-6, -14, 0))            # where the Borer comes up
BORER_REST = V((3.56, -14, 0))      # where it ends up, facing east (+X)
DRIFT = V((-12.5, -3.2, 0))         # the giant snow pile west of the tree
DOOR_HINGE = V((17.5, 8.4, 0))      # the vault door: 3.2 m wide, opening outwards
VAULT_IN = V((19.4, 10.0, 0))       # a spot inside the vault lobby
LINE_Y = -2.5                       # the elves' barricade
MACHINE = V((12.0, -6.4, 0))        # the Wrap-O-Matic, a tunnel running east-west
SLEIGH_PARK = V((14.2, 1.0, 0))
PORCH_SOLIDS = [(17.5, 22.0, 6.1, 6.6), (17.5, 22.0, 13.4, 13.9), (17.5, 18.0, 6.1, 8.4), (17.5, 18.0, 11.6, 13.9),
                (20.3, 22.0, 6.6, 13.4)]
DOOR_OPEN_SOLID = (16.6, 17.5, 5.3, 8.4)
DRIFT_SOLID = (-15.8, -9.2, -6.3, -0.1)
BORER_SOLID = (-2.6, 13.4, -17.1, -10.9)
CRATER_SOLID = (-10.2, -1.8, -18.2, -9.8, 0.0, 1.0)
MACHINE_SOLIDS = [(9.5, 14.5, -8.2, -7.7), (9.5, 14.5, -5.1, -4.6)]       # its two side walls
POSTS = [(x - 0.1, x + 0.1, y - 0.1, y + 0.1) for x in (-18, 18) for y in (-28, -16, -4, 20, 30)] + \
        [(-7.1, -6.9, -30.1, -29.9), (6.9, 7.1, -30.1, -29.9)]
GIFTS = [(x - 1.3, x + 1.3, y - 1.3, y + 1.3) for x, y in ((12, -30), (16, -14), (16, 28), (10, 30), (-10, -30), (-14, -14), (-14, 28), (-8, 30))]
PINES = [(x - 1.5, x + 1.5, y - 1.5, y + 1.5) for x in (-19.5, 19.5) for y in (-28, -12, 28)]
RAIL_SOLIDS = [(K.rail_point(i / 40).x - 0.8, K.rail_point(i / 40).x + 0.8, -24.95, -23.05, 0.0, K.rail_point(i / 40).z + 0.1)
               for i in range(41)]
BASE_SOLIDS = K.CAMPUS_SOLIDS + PORCH_SOLIDS + [DRIFT_SOLID] + POSTS + GIFTS + PINES


# ----------------------------------------------------------------- helpers --
def _fn(v):
    return v if callable(v) else (lambda t, v=v: v)


def frame_of(at, heading=0.0, pitch=0.0, roll=0.0):
    """M(t): the world matrix of a vehicle or prop. pitch is nose-up, about its OWN side axis whatever the heading
    (K.mover pitches about the world axis, which is only right for heading 0)."""
    at, heading, pitch, roll = _fn(at), _fn(heading), _fn(pitch), _fn(roll)

    def M(t):
        return (Matrix.Translation(V(at(t))) @ Matrix.Rotation(heading(t), 4, "Z") @ Matrix.Rotation(-pitch(t), 4, "Y")
                @ Matrix.Rotation(roll(t), 4, "X"))
    return M


def local(M, point, turn=0.0):
    """A matrix function for something fixed to frame M at `point`, turned by `turn` (number or function of t)."""
    turn = _fn(turn)
    return lambda t: M(t) @ Matrix.Translation(V(point)) @ Matrix.Rotation(turn(t), 4, "Z")


def spot(M, point=(0, 0, 0)):
    """The world position of a point fixed to frame M, as a function of t."""
    return lambda t: M(t) @ V(point)


def drive(shot, obj, M, start=None, end=None):
    """Key an object (or an already-baked character) to follow matrix function M(t), between two times."""
    obj.rotation_mode = "XYZ"
    last = None
    for frame in range(1, round(shot.seconds * FPS) + 2):
        t = shot.story((frame - 1) / FPS)
        if (start is not None and t < start) or (end is not None and t >= end):
            continue
        m = M(t)
        obj.location = m.translation
        last = m.to_euler("XYZ", last) if last else m.to_euler("XYZ")
        obj.rotation_euler = last
        obj.keyframe_insert("location", frame=frame)
        obj.keyframe_insert("rotation_euler", frame=frame)
    return obj


def arc(a, b, t0, t1, height=1.0):
    """A thrown thing: from a to b between t0 and t1, rising `height` on the way. a and b may move."""
    a, b = _fn(a), _fn(b)

    def at(t):
        k = min(max((t - t0) / (t1 - t0), 0.0), 1.0)
        return V(a(t)).lerp(V(b(t)), k) + V((0, 0, 4 * height * k * (1 - k)))
    return at


def toss(shot, obj, a, b, t0, t1, height=1.0, spin=6.0, before=None, after="stay", turn=0.0):
    """Throw a prop. before/after: None = hidden (far below the ground), "stay" = waits at a / rests at b."""
    at = arc(a, b, t0, t1, height)
    obj.rotation_mode = "XYZ"
    for frame in range(1, round(shot.seconds * FPS) + 2):
        t = shot.story((frame - 1) / FPS)
        gone = (t < t0 and before is None) or (t > t1 and after is None)
        k = min(max((t - t0) / (t1 - t0), 0.0), 1.0)
        obj.location = V((0, 0, -60)) if gone else at(t)
        obj.rotation_euler = (spin * k * (k < 1), 0.7 * spin * k * (k < 1), turn)
        obj.keyframe_insert("location", frame=frame)
        obj.keyframe_insert("rotation_euler", frame=frame)
    return obj


def rope(shot, a, b, start, end, colour=K.INK, radius=0.018):
    """A taut line between two moving points, from `start` to `end`."""
    s = K.fs.Set()
    s.stick((0, 0, 0), (1, 0, 0), radius, radius, colour, 6)
    line = s.build("Rope")
    a, b = _fn(a), _fn(b)
    line.rotation_mode = "QUATERNION"
    for frame in range(1, round(shot.seconds * FPS) + 2):
        t = shot.story((frame - 1) / FPS)
        p, q = V(a(t)), V(b(t))
        on = start <= t < end and (q - p).length > 0.02
        line.location = p if on else V((0, 0, -60))
        line.rotation_quaternion = (q - p).to_track_quat("X", "Z") if on else (1, 0, 0, 0)
        line.scale = ((q - p).length, 1, 1) if on else (0.01, 1, 1)
        for prop in ("location", "rotation_quaternion", "scale"):
            line.keyframe_insert(prop, frame=frame)
    return line


def stick_on(arm, bone, build, name="Prop"):
    """Rigid parts on a character: build(sets) in the character's T-pose coordinates, carried by one bone."""
    s = K.fs.Set()
    s.weights_for_all = {bone: 1.0}
    build(s)
    obj = s.to_object(name, arm, K.fs.paint_material())
    smooth = [True] * len(obj.data.polygons)
    for first, last in s.flat:
        smooth[first:last] = [False] * (last - first)
    obj.data.polygons.foreach_set("use_smooth", smooth)
    return obj


def energy(shot, lamp, fn):
    """Key a lamp's strength with a function of t."""
    for frame in range(1, round(shot.seconds * FPS) + 2):
        lamp.data.energy = fn(shot.story((frame - 1) / FPS))
        lamp.data.keyframe_insert("energy", frame=frame)


def bone_point(arm, bone, shot, t, tail=True):
    """Where a bone is in the world at story time t (call after shot.actor)."""
    scene = bpy.context.scene
    keep = scene.frame_current
    scene.frame_set(shot.frame(t))
    bpy.context.view_layer.update()
    pb = arm.pose.bones[bone]
    point = arm.matrix_world @ (pb.tail if tail else pb.head)
    scene.frame_set(keep)
    return V(point)


def lerp(a, b, k):
    return a + (b - a) * k


def facing(a, b):
    return math.atan2(b[1] - a[1], b[0] - a[0])


def shiver(pose, t, amount=1.0):
    add_turn(pose, "Body", roll=0.05 * amount * math.sin(46 * t))
    add_turn(pose, "Neck1", pitch=0.05 * amount * math.sin(39 * t + 1))
    return pose


# ------------------------------------------------------------------- poses --
SIT_FLAT = dict(STAND, lift=-0.70, Thigh_L=(1.5, 0, 0), Thigh_R=(1.5, 0, 0))                       # legs out in front
SIT_KNEES = dict(STAND, lift=-0.70, Thigh_L=(2.27, 0, 0), Thigh_R=(2.27, 0, 0), Shin_L=(-1.8, 0, 0), Shin_R=(-1.8, 0, 0),
                 Foot_L=(-0.47, 0, 0), Foot_R=(-0.47, 0, 0))
CARRY = dict(UpperArm_L=(1.15, 0, -1.05), UpperArm_R=(1.15, 0, 1.05), ForeArm_L=(0, -0.55, 0), ForeArm_R=(0, 0.55, 0))
CHEER = dict(UpperArm_L=(0, 0, 1.05), UpperArm_R=(0, 0, -1.05))
REACH = dict(UpperArm_R=(1.45, 0, 1.25))                                                          # right arm straight ahead
SALUTE = dict(UpperArm_R=(0.4, 0, -0.6), ForeArm_R=(0, 2.2, 0))
FACE_DOWN = dict(STAND, lift=-0.60, Hips=(-1.45, 0, 0), Head=(0.6, 0, 0), UpperArm_L=(0, 0, -0.3), UpperArm_R=(0, 0, 0.3))


def pose_arms(pose, other, k=1.0):
    """Blend only the bones named in `other` into a pose."""
    for bone, value in other.items():
        base = pose.get(bone, (0, 0, 0))
        pose[bone] = tuple(a + (b - a) * k for a, b in zip(base, value)) if isinstance(value, tuple) else base + (value - base) * k
    return pose


def gesture(pose, t, start, end, other):
    return pose_arms(pose, other, pulse(t, start, end, 0.25))


# ------------------------------------------------------------------- props --
def add_cookie(s, x, y, z, r=0.16, turn=0.0):
    s.stick((x, y, z), (x, y, z + 0.045), r, r * 0.92, K.COOKIE, 10)
    for i in range(4):
        a = turn + 1.6 * i
        s.ball((x + 0.5 * r * math.cos(a), y + 0.5 * r * math.sin(a), z + 0.045), (0.2 * r, 0.2 * r, 0.03), CHIP)


def make_cookie(r=0.16):
    s = K.fs.Set()
    add_cookie(s, 0, 0, -0.02, r)
    return s.build("Cookie")


def add_crate(s, x, y, z=0.0, turn=0.0, size=(0.9, 0.7, 0.55), cookies=True):
    """A cookie crate: slatted wood, a cookie stencilled on each side, cookies heaped on top."""
    w, d, h = size
    c, sn = math.cos(turn), math.sin(turn)
    at = lambda dx, dy, dz: (x + dx * c - dy * sn, y + dx * sn + dy * c, z + dz)
    s.box(at(0, 0, h / 2), (w, d, h), K.LEATHER, turn)
    for dz in (0.12, 0.5, 0.88):
        s.box(at(0, 0, h * dz), (w * 1.04, d * 1.04, h * 0.2), K.PLANK, turn)
    for sx in (-1, 1):
        for sy in (-1, 1):
            s.box(at(sx * w * 0.47, sy * d * 0.47, h / 2), (0.07, 0.07, h * 1.04), K.STEEL_DARK, turn)
    for side in (-1, 1):
        s.stick(at(0, side * d * 0.52, h * 0.5), at(0, side * d * 0.55, h * 0.5), 0.17, 0.17, K.COOKIE, 10)
        s.stick(at(side * w * 0.52, 0, h * 0.5), at(side * w * 0.55, 0, h * 0.5), 0.15, 0.15, K.COOKIE, 10)
    if cookies:
        for i, (dx, dy) in enumerate(((-0.25, -0.12), (0.05, 0.14), (0.26, -0.1), (-0.08, -0.16), (0.2, 0.16), (-0.28, 0.15))):
            px, py, pz = at(dx, dy, h + 0.02 * (i % 3))
            add_cookie(s, px, py, pz, 0.15, i)


def make_crate(name="Crate"):
    s = K.fs.Set()
    add_crate(s, 0, 0, 0)
    return s.build(name)


def carried_crate(arm, name="CarriedCrate"):
    """A crate held against the chest (use with the CARRY arms)."""
    return stick_on(arm, "Chest", lambda s: add_crate(s, 0.62, 0, 1.0, 0.0, (0.55, 0.62, 0.42)), name)


def add_cannon(s, x, y, turn=-math.pi / 2):
    """A snowball cannon on a candy-striped carriage, pointing along `turn`."""
    c, sn = math.cos(turn), math.sin(turn)
    at = lambda dx, dy, dz: (x + dx * c - dy * sn, y + dx * sn + dy * c, dz)
    s.box(at(-0.1, 0, 0.5), (1.5, 0.8, 0.3), K.ELF_GREEN, turn)
    s.box(at(-0.1, 0, 0.68), (1.3, 0.6, 0.1), K.GOLD, turn)
    for side in (-1, 1):
        s.stick(at(0, 0.45 * side, 0.45), at(0, 0.58 * side, 0.45), 0.45, 0.45, K.SANTA_DARK, 14)     # wheels
        s.stick(at(0, 0.58 * side, 0.45), at(0, 0.62 * side, 0.45), 0.12, 0.12, K.GOLD, 8)
        for i in range(4):
            a = math.pi * i / 4
            s.stick(at(0.4 * math.cos(a), 0.6 * side, 0.45 + 0.4 * math.sin(a)), at(-0.4 * math.cos(a), 0.6 * side, 0.45 - 0.4 * math.sin(a)),
                    0.03, 0.03, K.GOLD, 5)
    for i in range(6):                                                                           # striped barrel, tilted up
        k0, k1 = i / 6, (i + 1) / 6
        s.stick(at(-0.5 + 2.1 * k0, 0, 0.85 + 0.75 * k0), at(-0.5 + 2.1 * k1, 0, 0.85 + 0.75 * k1), 0.3 - 0.04 * k0, 0.3 - 0.04 * k1,
                K.CANDY if i % 2 else K.TRIM, 12)
    s.stick(at(1.6, 0, 1.6), at(1.72, 0, 1.643), 0.33, 0.33, K.GOLD, 12)                           # muzzle ring
    s.stick(at(-0.55, 0, 0.83), at(-0.75, 0, 0.76), 0.3, 0.2, K.STEEL_DARK, 12)                    # breech
    s.box(at(-0.2, 0, 1.45), (0.5, 0.5, 0.5), K.STEEL, turn, taper=(1.5, 1.5))                     # snowball hopper
    for dx, dy, dz in ((-0.3, 0.1, 1.72), (-0.1, -0.12, 1.74), (-0.2, 0.0, 1.9)):
        s.ball(at(dx, dy, dz), (0.17, 0.17, 0.17), K.SNOW)
    s.stick(at(-0.75, 0.3, 0.6), at(-1.2, 0.3, 1.1), 0.03, 0.03, K.STEEL_DARK, 5)                  # firing lever
    s.ball(at(-1.2, 0.3, 1.1), (0.07, 0.07, 0.07), K.CANDY)
    for i in range(5):                                                                           # a pyramid of ammunition
        s.ball(at(-0.9 + 0.3 * (i % 3), -0.95 - 0.26 * (i // 3), 0.16 + 0.24 * (i // 3)), (0.17, 0.17, 0.17), K.SNOW)


def cannon_muzzle(x, y, turn=-math.pi / 2):
    return V((x + 1.75 * math.cos(turn), y + 1.75 * math.sin(turn), 1.65))


def add_barricade(s, x0, x1, y, seed=0):
    """A wall of presents and snow blocks, about 0.75 m high."""
    rng = random.Random(seed)
    x = x0
    while x < x1 - 0.3:
        w = min(rng.uniform(0.7, 1.0), x1 - x)
        if rng.random() < 0.6:
            K.add_gift(s, x + w / 2, y, 0, w * 0.95, rng.choice((K.CANDY, PAPER_GREEN, PAPER_BLUE, K.GOLD)), rng.choice((K.GOLD, K.TRIM)), rng.uniform(-0.1, 0.1))
        else:
            s.box((x + w / 2, y, 0.36), (w * 0.96, 0.75, 0.72), K.SNOW_SHADE, rng.uniform(-0.06, 0.06))
            s.box((x + w / 2, y, 0.75), (w, 0.8, 0.08), K.SNOW)
        x += w + 0.04


def make_machine():
    """THE WRAP-O-MATIC 3000: a tunnel with rollers. Things go in the west end and come out the east end as presents.
    Built round the origin (tunnel along X, 5 m long, opening 2.5 m wide and 3 m high) so it can shake."""
    s = K.fs.Set()
    body, dark = (0.80, 0.16, 0.20, 1), (0.10, 0.11, 0.14, 1)
    for side in (-1, 1):
        s.box((0, 1.55 * side, 1.6), (5.0, 0.5, 3.2), body)                       # side walls
        s.box((0, 1.33 * side, 1.5), (4.9, 0.06, 3.0), dark)                      # dark lining
        s.box((0, 1.82 * side, 0.3), (5.1, 0.08, 0.6), K.STEEL_DARK)
        for x in (-2.0, -1.0, 0.0, 1.0, 2.0):
            s.box((x, 1.82 * side, 1.9), (0.5, 0.06, 1.5), K.TRIM if x % 2 else K.GOLD)       # panels
        s.box((0, 1.82 * side, 2.95), (5.1, 0.1, 0.25), K.GOLD)
        for x in (-2.5, 2.5):                                                     # striped mouth posts
            for i in range(6):
                s.box((x, 1.55 * side, 0.27 + 0.533 * i), (0.14, 0.56, 0.533), K.CANDY if i % 2 else K.TRIM)
    s.box((0, 0, 3.35), (5.0, 3.6, 0.3), body)                                    # roof
    s.box((0, 0, 3.17), (4.9, 2.6, 0.06), dark)
    s.box((0, 0, 3.55), (5.2, 3.8, 0.12), K.GOLD)
    for x in range(-11, 12):                                                      # rollers along the floor
        s.stick((x * 0.3, -1.25, 0.03), (x * 0.3, 1.25, 0.03), 0.035, 0.035, K.STEEL, 6)
    for x, y, r in ((-1.4, 0.9, 0.55), (-0.5, 0.95, 0.35), (1.3, -0.8, 0.5)):      # ribbon spools on the roof
        s.stick((x, y, 3.62), (x, y, 4.0), r, r, (K.CANDY, K.GOLD, PAPER_GREEN)[int(r * 10) % 3], 14)
        s.stick((x, y, 4.0), (x, y, 4.05), r * 1.15, r * 1.15, K.STEEL_DARK, 14)
    s.stick((0.6, 0.5, 3.6), (0.6, 0.5, 4.9), 0.28, 0.22, K.STEEL, 10)             # paper-scrap chimney
    s.stick((0.6, 0.5, 4.9), (0.6, 0.5, 5.05), 0.3, 0.3, K.CANDY, 10)
    for side in (-1, 1):                                                          # a big bow over each mouth
        for lr in (-1, 1):
            s.ball((2.56 * side, 0.42 * lr, 3.3), (0.1, 0.4, 0.26), K.GOLD)
        s.ball((2.6 * side, 0, 3.3), (0.12, 0.14, 0.14), K.GOLD)
    for x in (-1.8, -0.6, 0.6, 1.8):                                              # rivets and gauges, both sides
        for side in (-1, 1):
            s.stick((x, 1.84 * side, 0.9), (x, 1.9 * side, 0.9), 0.14, 0.14, K.STEEL, 10)
            s.stick((x, 1.9 * side, 0.9), (x, 1.92 * side, 0.9), 0.1, 0.1, K.TRIM, 10)
    return s.build("WrapOMatic")


def add_wrap_box(s, colour=K.CANDY, ribbon=K.GOLD):
    """A present built round a bear who is sitting with his legs out (in his T-pose coordinates, on the Hips bone)."""
    s.box((0.34, 0, 1.0), (1.55, 1.36, 0.62), colour)
    s.box((0.34, 0, 1.0), (1.57, 0.22, 0.64), ribbon)
    s.box((0.34, 0, 1.0), (0.22, 1.38, 0.64), ribbon)
    s.box((0.34, 0, 1.31), (1.6, 1.4, 0.05), ribbon)
    s.box((0.34, 0, 0.72), (1.6, 1.4, 0.05), ribbon)


def add_bow(s, x, y, z, size=0.3, colour=K.GOLD):
    for side in (-1, 1):
        s.ball((x, y + 0.75 * size * side, z + 0.3 * size), (0.3 * size, 0.75 * size, 0.5 * size), colour)
        s.stick((x, y + 0.15 * size * side, z), (x + 0.2 * size, y + 0.7 * size * side, z - 0.9 * size), 0.12 * size, 0.2 * size, colour, 6)
    s.ball((x, y, z + 0.2 * size), (0.3 * size, 0.3 * size, 0.3 * size), colour)


def wrap_bear(bear, colour=K.CANDY, ribbon=K.GOLD):
    """Gift-wrap a bear: a box round his middle and a bow on his head. Returns [box, bow] (hide with K.show)."""
    box = stick_on(bear, "Hips", lambda s: add_wrap_box(s, colour, ribbon), "WrapBox")
    bow = stick_on(bear, "Head", lambda s: add_bow(s, 0.0, 0, 1.83, 0.3, ribbon), "WrapBow")
    return [box, bow]


def ribbon_general(frost):
    """General Frost's wrapping: ribbons round his middle, a rosette on his chest and a giant bow behind his head.
    His arms stay free (he has a cookie to accept)."""
    def build(s):
        K.ring(s, (0.055, 0, 1.02), 0.33, 0.35, 0.05, K.GOLD, {"Hips": 1.0}, 20)
        K.ring(s, (0.055, 0, 1.22), 0.33, 0.36, 0.05, PAPER_GREEN, {"Hips": 1.0}, 20)
    kit = K.tm.Parts()
    build(kit)
    rings = kit.to_object("FrostRibbons", frost, K.fs.paint_material())
    return [rings, stick_on(frost, "Chest", lambda s: add_bow(s, 0.34, -0.02, 1.25, 0.2, K.GOLD), "FrostRosette"),
            stick_on(frost, "Head", lambda s: add_bow(s, -0.16, 0, 1.78, 0.33, PAPER_GREEN), "FrostBow")]


def hard_hat(frost):
    def build(s):
        s.ball((0.03, 0, 1.86), (0.2, 0.19, 0.11), K.YELLOW)
        s.ball((0.16, 0, 1.83), (0.14, 0.15, 0.02), K.YELLOW)
        s.box((0.03, 0, 1.95), (0.3, 0.05, 0.05), K.YELLOW)
    return stick_on(frost, "Head", build, "HardHat")


def hold_cookie(arm, r=0.13):
    """A cookie in the right hand."""
    def build(s):
        s.stick((0.02, -0.86, 1.36), (0.07, -0.86, 1.36), r, r, K.COOKIE, 10)
        for i in range(3):
            s.ball((0.07, -0.86 + 0.06 * math.cos(2 * i), 1.36 + 0.06 * math.sin(2 * i)), (0.02, 0.025, 0.025), CHIP)
    return stick_on(arm, "Hand_R", build, "HeldCookie")


def add_fruitcake(s, x, y, z):
    s.box((x, y, z + 0.02), (0.42, 0.3, 0.03), K.TRIM)                              # plate
    s.box((x, y, z + 0.12), (0.34, 0.22, 0.18), (0.30, 0.15, 0.07, 1), taper=(0.92, 0.9))
    s.box((x, y, z + 0.215), (0.31, 0.2, 0.025), K.TRIM, taper=(0.9, 0.9))          # icing
    for i, (dx, dy) in enumerate(((-0.1, 0.04), (0.0, -0.05), (0.1, 0.05), (0.05, 0.0), (-0.05, -0.04))):
        s.ball((x + dx, y + dy, z + 0.235), (0.025, 0.025, 0.02), K.CANDY if i % 2 else PAPER_GREEN)
    for side in (-1, 1):
        s.ball((x + 0.175 * side, y + 0.03, z + 0.12), (0.012, 0.03, 0.03), K.CANDY)
        s.ball((x + 0.06 * side, y - 0.112, z + 0.1), (0.03, 0.012, 0.03), PAPER_GREEN)


def megaphone(elf):
    """Pip's megaphone, held to the mouth (it rides on the head; pose the right arm up to it)."""
    def build(s):
        s.stick((0.17, -0.02, 1.535), (0.52, -0.02, 1.57), 0.035, 0.17, K.CANDY, 10)
        s.stick((0.5, -0.02, 1.568), (0.53, -0.02, 1.571), 0.185, 0.185, K.TRIM, 10)
        s.stick((0.53, -0.02, 1.571), (0.535, -0.02, 1.5715), 0.15, 0.15, K.SANTA_DARK, 10)
        s.stick((0.3, -0.02, 1.5), (0.3, -0.04, 1.4), 0.022, 0.022, K.GEAR, 6)
    return stick_on(elf, "Head", build, "Megaphone")


MEGAPHONE_ARM = dict(UpperArm_R=(1.25, 0.35, 0.45), ForeArm_R=(0, 1.9, 0))


def snow_face(bear):
    """A snowball that has landed on a bear's face (show it from the moment it hits)."""
    def build(s):
        s.ball((0.2, 0, 1.63), (0.13, 0.17, 0.15), K.SNOW)
        s.ball((0.17, 0.1, 1.7), (0.08, 0.08, 0.07), K.SNOW)
        s.ball((0.19, -0.09, 1.56), (0.07, 0.08, 0.06), K.SNOW)
    return stick_on(bear, "Head", build, "SnowFace")


def snowball(r=0.19):
    s = K.fs.Set()
    s.ball((0, 0, 0), (r, r, r), K.SNOW)
    return s.build("Snowball")


# --------------------------------------------------------------------- set --
def add_porch(s):
    """The Cookie Vault's strongroom lobby, built out from the warehouse wall: steel walls, a gold-trimmed doorway
    facing the plaza (west), shelves of cookie jars and crates inside."""
    steel, trim = (0.50, 0.54, 0.62, 1), K.GOLD
    s.box((19.75, 6.35, 2.45), (4.5, 0.5, 4.9), steel)                              # south wall
    s.box((19.75, 13.65, 2.45), (4.5, 0.5, 4.9), steel)                             # north wall
    s.box((17.75, 7.25, 2.45), (0.5, 2.3, 4.9), steel)                              # front, south of the doorway
    s.box((17.75, 12.75, 2.45), (0.5, 2.3, 4.9), steel)                             # front, north of it
    s.box((17.75, 10.0, 4.25), (0.5, 3.2, 1.3), steel)                              # lintel
    s.box((19.75, 10.0, 5.0), (4.9, 8.2, 0.3), K.STEEL_DARK)                        # roof
    s.box((19.75, 10.0, 5.25), (5.1, 8.4, 0.2), K.SNOW)
    s.box((19.6, 10.0, 0.03), (3.4, 6.8, 0.05), (0.72, 0.60, 0.36, 1))              # warm tiled floor
    for y in (8.3, 11.7):                                                           # gold door posts
        s.box((17.46, y, 1.8), (0.12, 0.22, 3.6), trim)
    s.box((17.46, 10.0, 3.68), (0.12, 3.62, 0.2), trim)
    for y in (6.35, 13.65):                                                         # corner stripes and rivets
        for i in range(8):
            s.box((17.48, y, 0.3 + 0.6 * i), (0.06, 0.52, 0.3), K.YELLOW if i % 2 else K.GEAR)
    for y in (7.0, 7.6, 12.4, 13.0):
        for z in (0.8, 1.9, 3.0, 4.2):
            s.ball((17.48, y, z), (0.05, 0.07, 0.07), K.STEEL_DARK)
    s.box((17.44, 12.2, 1.0), (0.08, 0.36, 0.5), K.GEAR)                            # keypad, at elf height
    s.box((17.38, 12.2, 1.17), (0.03, 0.26, 0.1), K.LENS)
    for i in range(9):
        s.box((17.385, 12.1 + 0.1 * (i % 3), 0.86 + 0.09 * (i // 3)), (0.03, 0.06, 0.05), K.TRIM)
    # inside: shelves of cookie jars on the back wall, crates along the sides
    for z in (0.05, 1.0, 1.95, 2.9):
        s.box((20.75, 10.0, z + 0.03), (0.7, 6.6, 0.07), K.LEATHER)
        if z > 0.5 or True:
            for i in range(11):
                y = 7.0 + 0.6 * i
                if z > 2.5 and i % 3 == 0:
                    continue
                s.stick((20.75, y, z + 0.07), (20.75, y, z + 0.55), 0.2, 0.2, (0.62, 0.78, 0.86, 1), 10)       # jar
                s.stick((20.75, y, z + 0.09), (20.75, y, z + 0.4 + 0.1 * (i % 2)), 0.17, 0.17, K.COOKIE, 10)
                s.stick((20.75, y, z + 0.55), (20.75, y, z + 0.63), 0.21, 0.21, K.CANDY if i % 2 else PAPER_GREEN, 10)
    for x in (20.4, 21.1):
        for y in (6.72, 13.28):
            s.box((x, y, 1.9), (0.1, 0.1, 3.8), K.STEEL_DARK)
    for y, turn in ((7.15, 0.0), (12.85, 0.1)):                                     # crate stacks against the side walls
        add_crate(s, 18.9, y, 0.05, turn, cookies=False)
        add_crate(s, 19.9, y, 0.05, -turn)
    for i in range(7):                                                              # a few cookies already on the floor
        add_cookie(s, 18.6 + 0.33 * i, 9.0 + 1.9 * ((i * 7) % 5) / 5, 0.06, 0.15, i)


def porch_dressing(shot):
    """The parts of the vault lobby that glow, its sign and its warm light."""
    def lit(sets):
        sets.box((17.46, 10.0, 4.3), (0.06, 3.0, 0.75), (1, 0.9, 0.6, 1))           # sign board
        sets.box((19.75, 10.0, 4.83), (1.6, 0.3, 0.05), (1, 0.9, 0.6, 1))           # ceiling strip
    K.glow_set(lit, "VaultSign", (1.0, 0.86, 0.5, 1), 1.6)
    K.fs.add_text("COOKIE VAULT", (17.41, 10.0, 4.3), 0.36, K.fs.flat_material("Sign_Red", K.SANTA_RED), rotation=(math.pi / 2, 0, -math.pi / 2))
    K.add_lamp((19.4, 10.0, 4.2), 260, (1.0, 0.78, 0.42))
    K.add_lamp((15.5, 10.0, 4.6), 500, (1.0, 0.85, 0.6))


def vault_door(shot, opens):
    """The vault door (K.add_door) with a wheel on each face. opens = [(from, to or None)]."""
    door = K.add_door(shot, DOOR_HINGE, 3.2, 3.6, math.pi / 2, 2.8, opens, colour=(0.42, 0.46, 0.54, 1))
    s = K.fs.Set()
    for side in (-1, 1):
        s.stick((1.6, 0.05 * side, 1.8), (1.6, 0.13 * side, 1.8), 0.16, 0.16, K.GOLD, 10)
        for i in range(12):
            a0, a1 = 2 * math.pi * i / 12, 2 * math.pi * (i + 1) / 12
            s.stick((1.6 + 0.55 * math.cos(a0), 0.13 * side, 1.8 + 0.55 * math.sin(a0)), (1.6 + 0.55 * math.cos(a1), 0.13 * side, 1.8 + 0.55 * math.sin(a1)),
                    0.045, 0.045, K.GOLD, 6)
        for i in range(3):
            a = math.pi * i / 3
            s.stick((1.6 + 0.55 * math.cos(a), 0.12 * side, 1.8 + 0.55 * math.sin(a)), (1.6 - 0.55 * math.cos(a), 0.12 * side, 1.8 - 0.55 * math.sin(a)),
                    0.03, 0.03, K.GOLD, 5)
        for x in (0.25, 2.95):
            for z in (0.4, 1.8, 3.2):
                s.ball((x, 0.05 * side, z), (0.07, 0.04, 0.07), K.STEEL_DARK)
        s.box((1.6, 0.045 * side, 3.25), (2.6, 0.02, 0.18), K.YELLOW)
        s.box((1.6, 0.045 * side, 0.35), (2.6, 0.02, 0.18), K.YELLOW)
    wheel = s.build("VaultWheel")
    wheel.parent = door
    return door


def add_drift(s):
    """The giant snow pile the plough left west of the tree."""
    x, y = DRIFT.x, DRIFT.y
    s.ball((x, y, 0.0), (3.3, 3.0, 2.7), K.SNOW)
    s.ball((x + 1.3, y - 1.2, 0.0), (2.0, 1.8, 1.5), K.SNOW)
    s.ball((x - 1.4, y + 1.0, 0.0), (2.1, 2.0, 1.7), K.SNOW_SHADE)
    s.ball((x + 0.6, y + 1.5, 0.0), (1.8, 1.6, 1.3), K.SNOW)
    s.stick((x - 2.6, y - 2.4, 0), (x - 2.6, y - 2.4, 1.5), 0.04, 0.04, K.LEATHER, 5)       # a snow shovel stuck in it
    s.box((x - 2.6, y - 2.4, 0.2), (0.4, 0.06, 0.4), K.STEEL)


def make_crater():
    """The hole the Borer comes out of: a dark pit ringed with snow and broken paving. Open towards the east."""
    s = K.fs.Set()
    rng = random.Random(11)
    c = CRATER
    s.stick((c.x, c.y, 0.03), (c.x, c.y, 0.07), 4.5, 4.4, HOLE, 30)
    for i in range(40):
        a = 2 * math.pi * i / 40 + 0.05
        east = abs(K.wrap_angle(a)) < 0.62
        r = rng.uniform(4.25, 4.9)
        h = rng.uniform(0.12, 0.2) if east else rng.uniform(0.4, 0.75)
        s.ball((c.x + r * math.cos(a), c.y + r * math.sin(a), 0.0), (rng.uniform(0.6, 1.0), rng.uniform(0.55, 0.9), h), K.SNOW if i % 3 else K.SNOW_SHADE)
        if not east and i % 2 == 0:                                                 # a broken paving slab lying on the heap
            r2 = r + rng.uniform(0.2, 0.7)
            s.box((c.x + r2 * math.cos(a), c.y + r2 * math.sin(a), h * 0.55), (rng.uniform(0.7, 1.2), rng.uniform(0.5, 0.9), 0.14), PAVING, rng.uniform(0, 3),
                  taper=(0.8, 0.9))
    for i in range(9):                                                              # cracks running out across the plaza
        a = 2 * math.pi * i / 9 + 0.3
        for k in range(3):
            r = 5.4 + 1.1 * k
            s.box((c.x + r * math.cos(a + 0.05 * k * (-1) ** i), c.y + r * math.sin(a + 0.05 * k * (-1) ** i), 0.045), (1.15, 0.07, 0.02), HOLE, a + 0.25 * (k - 1))
    return s.build("Crater")


def borer_rest():
    return frame_of(BORER_REST)


STACKS = [V((18.95, 7.15, 0.6)), V((18.95, 12.85, 0.6))]           # the loose crate on top of each stack in the vault
STACK_SOLIDS = [(18.4, 20.4, 6.6, 7.55), (18.4, 20.4, 12.45, 13.4)]


def campus(shot, tree_lit=False, borer=True, door=((-9.0, None),), snow=(-24, 24, -30, 22), flakes=650, crates=(0, 1)):
    """The campus as act 4 finds it: night, the vault lobby, the snow pile, and (after the raid starts) the Borer
    parked beside its crater. Returns the dict from K.campus_set plus "borer", "drill", "door"."""
    c = K.campus_set("night", tree_lit=tree_lit)
    s = K.fs.Set()
    add_porch(s)
    add_drift(s)
    s.build("Act4Dressing")
    porch_dressing(shot)
    c["door"] = vault_door(shot, list(door))
    c["crates"] = []
    for i in crates:
        crate = make_crate("VaultCrate")
        crate.location, crate.rotation_euler = STACKS[i], (0, 0, 0.15 - 0.3 * i)
        c["crates"].append(crate)
    if borer:
        make_crater()
        c["borer"], c["drill"] = K.make_borer()
        drive(shot, c["borer"], borer_rest())
    K.add_snow(shot, snow, flakes)
    return c


def lineup(n=6):
    """Where the bears sit, gift-wrapped, in an arc south of the tree (Frost in the middle at x=0)."""
    xs = (-8.4, -5.6, -2.8, 2.8, 5.6, 8.4)[:n]
    return [V((x, 1.15 - 0.1 * abs(x), 0)) for x in xs]


FROST_SEAT = V((0, 0.75, 0))


def beacons(shot, start=-1.0, power=1800.0):
    """The jingle-bell alarm: red beacons flashing on the plaza lamp posts from `start`."""
    spots = [(-18, -16, 4.75), (18, -16, 4.75), (-18, -4, 4.75), (18, -4, 4.75), (-7, -30, 4.75), (7, -30, 4.75)]

    def build(sets):
        for x, y, z in spots:
            sets.ball((x, y, z), (0.24, 0.24, 0.24), K.RED)
            sets.stick((x, y, z - 0.5), (x, y, z - 0.25), 0.2, 0.05, K.GOLD, 8)            # a brass bell under each
    K.show(shot, K.glow_set(build, "Beacons", (1.0, 0.08, 0.05, 1), 4.0), start=start)
    for i, (x, y, z) in enumerate(spots):
        lamp = K.add_lamp((x, y, z + 0.3), 0.0, (1.0, 0.1, 0.05))
        energy(shot, lamp, lambda t, i=i: power * (0.5 + 0.5 * math.sin(2 * math.pi * 1.6 * (t - start) + i * 1.3)) if t >= start else 0.0)


def place_machine(shot, shake=None):
    """Stand the Wrap-O-Matic on the plaza. shake = (start, end) rattles it while it works."""
    machine = make_machine()

    def at(t):
        k = pulse(t, shake[0], shake[1], 0.15) if shake else 0.0
        return MACHINE + V((0.05 * k * math.sin(47 * t), 0.04 * k * math.sin(61 * t), 0.03 * k * abs(math.sin(31 * t))))
    drive(shot, machine, frame_of(at, 0.0, 0.0, (lambda t: 0.025 * pulse(t, shake[0], shake[1], 0.15) * math.sin(38 * t)) if shake else 0.0))
    K.fs.add_text("WRAP-O-MATIC 3000", MACHINE + V((0, 1.93, 2.35)), 0.3, K.fs.flat_material("Sign_Dark", K.SANTA_DARK), rotation=(math.pi / 2, 0, math.pi))
    K.fs.add_text("WRAP-O-MATIC 3000", MACHINE + V((0, -1.93, 2.35)), 0.3, K.fs.flat_material("Sign_Dark", K.SANTA_DARK))
    return machine


def climb_out(angle, t0, to, arrive):
    """A bear's way out of the crater: up from the dark, over the rubble at `angle`, then at a run to `to`."""
    d = V((math.cos(angle), math.sin(angle), 0))
    a, b, c = CRATER + 1.6 * d, CRATER + 4.6 * d, CRATER + 6.3 * d
    return Path([(0, a.x, a.y, -3.2), (t0, a.x, a.y, -3.2), (t0 + 1.0, b.x, b.y, 0.72), (t0 + 1.5, c.x, c.y, 0.0), (arrive, to[0], to[1], 0.0)])


# =================================================================== SHOTS ==
def shot_raid_begins(shot):
    """Christmas Eve. The Borer erupts through the plaza, Dog and Tuxedo are thrown off its deck, the bears pour out."""
    ERUPT, UP, DOWN, LAND = 2.6, 5.2, 6.0, 7.0
    campus(shot, tree_lit=False, borer=False, door=())
    place_machine(shot)
    K.show(shot, make_crater(), start=ERUPT)
    borer, drill = K.make_borer()
    steep, pend = 0.9, V((-1.5, -14, 0))

    def pitch(t):
        if t < UP:
            return steep
        u = min((t - UP) / (DOWN - UP), 1.0)
        return steep * (1 - u * u) + (0.05 * math.exp(-4 * (t - DOWN)) * abs(math.sin(9 * (t - DOWN))) if t > DOWN else 0.0)

    def borer_at(t):
        s = -17.5 * (1 - ramp(t, ERUPT - 0.2, UP)) ** 1.4
        p = pitch(t)
        shake = 0.06 * pulse(t, ERUPT, UP, 0.2) * math.sin(50 * t)
        return pend + V((math.cos(steep), 0, math.sin(steep))) * s + V((5.06 * math.cos(p), shake, 5.06 * math.sin(p)))

    MB = frame_of(borer_at, 0.0, pitch)
    drive(shot, borer, MB)
    K.mover(shot, drill, (K.BORER_LENGTH / 2, 0, K.BORER_RADIUS + 0.2), spin=lambda t: 16 * min(t, DOWN) + 6 * (1 - math.exp(-1.2 * max(t - DOWN, 0))))
    for i in range(9):                                                               # paving slabs thrown out of the hole
        a = 0.9 + 0.55 * i
        slab = K.fs.Set()
        slab.box((0, 0, 0), (0.9, 0.6, 0.12), PAVING, taper=(0.8, 0.9))
        land = CRATER + V((5.6 * math.cos(a), 5.6 * math.sin(a), 0.5)) if abs(K.wrap_angle(a)) > 0.7 else CRATER + V((-5.5, 0.4 * i, 0.5))
        toss(shot, slab.build("Slab"), CRATER + V((2 * math.cos(a), 2 * math.sin(a), 0)), land, ERUPT + 0.05 * i, ERUPT + 1.1 + 0.07 * i, 3.5 + 0.4 * (i % 3),
             spin=5.0, after="stay", turn=a)
    shot.poof(CRATER + V((0, 0, 0.3)), ERUPT, count=16, size=1.5, reach=6.0, colour=K.SNOW, life=1.6)
    shot.poof(CRATER + V((1, 0, 1.0)), ERUPT + 0.9, count=12, size=1.2, reach=5.0, colour=K.SNOW_SHADE, life=1.5)
    shot.poof(BORER_REST + V((3, 3.2, 0.2)), DOWN, count=12, size=1.1, reach=4.0, colour=K.SNOW, life=1.4)
    shot.poof(BORER_REST + V((-2, -3.2, 0.2)), DOWN, count=12, size=1.1, reach=4.0, colour=K.SNOW, life=1.4)
    beacons(shot, DOWN + 0.4)

    # Dog and Tuxedo ride the deck up, and are thrown clear when it crashes down
    dog, tux = K.make_dog(), K.make_tuxedo()
    dog_seat, tux_seat = (-1.5, -0.55, 4.97), (-2.7, 0.7, 4.97)
    dog_land, tux_land, tux_stop = V((3.4, -8.4, 0)), V((1.0, -8.7, 0)), V((2.2, -6.9, 0))
    dog_walk = Path([(0, dog_land.x, dog_land.y), (12.6, dog_land.x, dog_land.y), (14.4, 5.2, -5.6), (18, 5.2, -5.6)], facing=math.pi / 2)
    tux_walk = Path([(0, tux_stop.x, tux_stop.y), (12.9, tux_stop.x, tux_stop.y), (14.8, 6.7, -6.3), (18, 6.7, -6.3)], facing=math.pi / 2)
    dog_fly = arc(lambda t: MB(DOWN) @ V(dog_seat), dog_land, DOWN, LAND, 1.6)
    tux_fly = arc(lambda t: MB(DOWN) @ V(tux_seat), tux_land, DOWN, LAND + 0.1, 1.2)

    def dog_extra(pose, t):
        if t < DOWN:
            pose = blend(pose, dict(K.tm.fly_pose((t * 2.6) % 1), worry=1.0, lids=-0.5, jaw=0.7), 0.75 * ramp(t, ERUPT, ERUPT + 0.3))
            pose["at"], pose["heading"] = MB(t) @ V(dog_seat), 0.0
        elif t < LAND:
            pose = blend(pose, dict(K.tm.fly_pose((t * 3.4) % 1), worry=1.0, lids=-0.6, jaw=0.9), 0.9)
            k = (t - DOWN) / (LAND - DOWN)
            pose["at"], pose["heading"], pose["roll"] = dog_fly(t), math.pi / 2 + 4.0 * k, 2 * math.pi * k
        else:
            shiver(pose, t, ramp(t, LAND + 1.0, LAND + 1.6))
            add_turn(pose, "Head", yaw=K.yaw_to(dog_walk.at(t), dog_walk.heading(t), (-7.5, -9.6)) * 0.5 * pulse(t, 10.6, 13.4, 0.3))
        return pose

    shot.actor(dog, K.turkey_actor(dog_walk, worry=lambda t: 0.9 - 0.5 * ramp(t, 9, 11), startle=LAND, extra=dog_extra, seed=0.3,
                                   crouch=lambda t: 0.9 * pulse(t, LAND, LAND + 1.0, 0.15), talk=[(6.3, 7.0), (9.0, 9.7), (15.4, 16.6)],
                                   look=lambda t: -0.7 * ramp(t, 14.6, 15.2)))
    drive(shot, dog, local(MB, dog_seat), end=DOWN)

    def tux_extra(pose, t):
        if t < DOWN:
            pose_arms(pose, dict(UpperArm_L=(0.3, 0, 0.7), UpperArm_R=(0.3, 0, -0.7)), ramp(t, ERUPT, ERUPT + 0.3))
            pose["at"], pose["heading"] = MB(t) @ V(tux_seat), 0.0
        elif t < LAND + 0.1:
            pose = blend(pose, FACE_DOWN, ramp(t, DOWN, DOWN + 0.4))
            pose["at"], pose["heading"] = tux_fly(t), 0.5 + 1.2 * (t - DOWN)
        else:
            k = ramp(t, LAND + 0.1, LAND + 1.1)
            pose = blend(FACE_DOWN, pose, ramp(t, LAND + 1.3, LAND + 1.9))
            if t < 12.9:
                pose["at"], pose["heading"] = tux_land.lerp(tux_stop, k), lerp(1.7, math.pi / 2, ramp(t, LAND + 1.2, LAND + 2.0))
            pose_arms(pose, dict(UpperArm_R=(0.2, 0, -0.9), ForeArm_R=(0, 1.6, 0)), pulse(t, LAND + 2.1, LAND + 3.2, 0.2))   # straightens his hat
        return pose

    shot.actor(tux, K.person(tux_walk, extra=tux_extra, waddle=0.2, talk=[(8.3, 9.0), (16.6, 17.3)],
                             look=lambda t: 0.6 * pulse(t, 10.6, 13.4, 0.3) + 0.5 * ramp(t, 15.0, 15.6)))
    drive(shot, tux, local(MB, tux_seat), end=DOWN)
    for name, way in (("Dog", dog_walk), ("Tuxedo", tux_walk)):
        K.check_clear(name, way, BASE_SOLIDS + MACHINE_SOLIDS + [BORER_SOLID, CRATER_SOLID], LAND + 1.2, 18, radius=0.3)
    K.check_clear("Dog thrown", dog_fly, BASE_SOLIDS + [(-2.6, 13.4, -17.1, -10.9, 0.0, 4.8)], DOWN + 0.15, LAND, radius=0.3)
    K.check_clear("Tuxedo thrown", tux_fly, BASE_SOLIDS + [(-2.6, 13.4, -17.1, -10.9, 0.0, 4.8)], DOWN + 0.15, LAND, radius=0.3)
    shot.poof(dog_land, LAND, count=8, size=0.45, reach=1.3, colour=K.SNOW)
    shot.poof(tux_land, LAND + 0.1, count=8, size=0.45, reach=1.3, colour=K.SNOW)

    # the bears pour out of the hole, General Frost last
    bears = K.make_bears(6)
    spots = [(-2.0, -6.3), (-3.9, -6.8), (-5.8, -6.2), (-7.6, -6.8), (-2.9, -4.4), (-5.0, -4.4)]
    angles = [1.35, 1.75, 2.1, 2.45, 1.5, 1.95]
    for i, bear in enumerate(bears):
        t0 = 6.9 + 0.55 * i
        way = climb_out(angles[i], t0, spots[i], t0 + 3.4)
        K.check_clear(bear.name, way, BASE_SOLIDS + [BORER_SOLID], t0 + 1.5, 18, radius=0.55)
        shot.actor(bear, K.person(way, lean=-0.1, talk=[(13.2 + 0.7 * (i % 2), 13.8 + 0.7 * (i % 2))] if i in (4, 5) else (),
                                  look=lambda t, i=i: (0.5 if i % 2 else -0.5) * pulse(t, 13.0, 14.6, 0.3),
                                  arms=lambda pose, t, i=i: gesture(pose, t, 13.1 + 0.7 * (i % 2), 14.0 + 0.7 * (i % 2), dict(UpperArm_R=(1.0, 0, 0.9))) if i in (4, 5) else pose))
    frost = K.make_general()
    f_way = climb_out(1.9, 9.3, CRATER + 4.6 * V((math.cos(1.9), math.sin(1.9), 0)) + V((0, 0, 0.72)), 30)
    f_way = Path([(0, *f_way.points[0][1]), (9.3, *f_way.points[1][1]), (10.5, *f_way.points[2][1]), (18, *f_way.points[2][1])])
    f_top = f_way.at(12)
    K.check_clear("Frost", f_way, BASE_SOLIDS + [BORER_SOLID], 10.4, 18, radius=0.6)

    def frost_arms(pose, t):
        gesture(pose, t, 10.9, 13.2, dict(UpperArm_R=(1.3, 0, 0.2)))
        return pose

    shot.actor(frost, K.person(f_way, lean=-0.06, arms=frost_arms, talk=[(10.9, 13.1)], look=lambda t: 0.4 * math.sin(1.3 * t) * ramp(t, 13.3, 14)))

    # the elf guard, then the garrison
    elves = K.make_elves(5)
    guard = Path([(0, -7.6, -7.9), (1.9, -4.4, -7.9), (ERUPT + 0.35, -4.4, -7.9), (5.2, -5.6, 0.6), (18, -5.6, 0.6)])

    def guard_act(pose, t):
        add_turn(pose, "Head", pitch=-0.45 * pulse(t, 2.0, ERUPT, 0.2))
        pose_arms(pose, CHEER, pulse(t, ERUPT, ERUPT + 0.6, 0.1) + pulse(t, 5.4, 9.0, 0.3) * (0.6 + 0.4 * math.sin(11 * t)))
        pose["lift"] = pose.get("lift", 0.0) + 0.25 * pulse(t, ERUPT, ERUPT + 0.35, 0.12)
        if t > 5.4:
            pose["heading"] = lerp(guard.heading(5.3), math.pi / 2, ramp(t, 5.4, 5.9))
        return pose

    shot.actor(elves[1], K.person(guard, extra=guard_act, talk=[(2.3, 2.6), (5.6, 7.4), (14.0, 15.2)]))
    K.check_clear("guard", guard, BASE_SOLIDS, 0, 18, radius=0.3)
    posts = [(5.5, LINE_Y + 1.1), (-2.2, LINE_Y + 1.3), (2.4, LINE_Y + 1.2), (-8.0, 2.2)]
    for i, elf in enumerate(e for j, e in enumerate(elves) if j != 1):
        x, y = posts[i]
        way = Path([(0, x * 1.2 + (7 if x > 0 else -7), 15), (9.0 + 0.5 * i, x * 1.2 + (7 if x > 0 else -7), 15), (10.6 + 0.5 * i, 6.5 if x > 0 else -6.5, 8), (11.9 + 0.5 * i, 5.6 if x > 0 else -5.6, 0.6),
                    (12.6 + 0.5 * i, x, y), (18, x, y)])
        K.check_clear(elf.name, way, BASE_SOLIDS + [(-4.4, 4.4, 1.6, 10.4)], 0, 18, radius=0.3)
        shot.actor(elf, K.person(way, extra=lambda pose, t, way=way, i=i: pose.update(heading=lerp(way.heading(t), -math.pi / 2, ramp(t, 12.7 + 0.5 * i, 13.2 + 0.5 * i))) or pose))

    cam_a, cam_b = V((6.6, -3.4, 1.7)), V((9.0, 6.0, 3.4))
    cam = lambda t: (cam_a + V((1.2, 0.6, 0.5)) * ramp(t, ERUPT, DOWN)).lerp(cam_b, ramp(t, 13.2, 15.0))
    aim = lambda t: V((-5.5 + 6.5 * ramp(t, ERUPT + 0.5, DOWN), -14, 1.2 + 5.6 * pulse(t, ERUPT + 0.3, DOWN + 0.6, 0.8))).lerp(V((-3, -6.5, 1.0)), ramp(t, 13.2, 15.0))
    K.check_clear("camera", cam, BASE_SOLIDS + MACHINE_SOLIDS + [BORER_SOLID], 0, 18, radius=0.4)
    shot.camera(cam, aim, lens=20)
    shot.cut(0.0, 2.45, (-1.6, -5.2, 1.0), off(guard, 0.4, 0, 0.95), lens=35)
    shot.cut(DOWN + 0.05, 7.9, (5.6, -4.2, 0.9), lambda t: (dog_fly(t) if t < LAND else dog_land) + V((-1.0, 0, 0.5)), lens=26)
    shot.cut(7.9, 9.8, (3.4, -4.6, 0.7), (2.7, -7.6, 0.55), lens=40)
    shot.cut(10.8, 13.2, (-10.9, -7.4, 1.3), f_top + V((0, 0, 2.0)), lens=26)
    shot.cut(15.3, 18.0, lambda t: V((6.4 + 0.3 * ramp(t, 15.3, 18), -2.7, 0.8)), (5.95, -5.9, 0.62), lens=40)


def defence_line(s):
    """The elves' barricade across the plaza, two snowball cannons and Pip's podium."""
    for i, (x0, x1) in enumerate(((-9.0, -6.8), (-4.2, -1.3), (1.3, 4.2), (6.8, 9.0))):
        add_barricade(s, x0, x1, LINE_Y, seed=i)
    add_cannon(s, -5.5, LINE_Y)
    add_cannon(s, 5.5, LINE_Y)
    s.box((0, LINE_Y, 0.35), (1.0, 1.0, 0.7), K.CANDY)
    s.box((0, LINE_Y, 0.35), (1.03, 0.2, 0.72), K.GOLD)
    s.box((0, LINE_Y, 0.35), (0.2, 1.03, 0.72), K.GOLD)


LINE_SOLIDS = [(-9.0, -6.8, LINE_Y - 0.45, LINE_Y + 0.45), (-4.2, -1.3, LINE_Y - 0.45, LINE_Y + 0.45), (1.3, 4.2, LINE_Y - 0.45, LINE_Y + 0.45),
               (6.8, 9.0, LINE_Y - 0.45, LINE_Y + 0.45), (-6.1, -4.9, LINE_Y - 1.8, LINE_Y + 1.2), (4.9, 6.1, LINE_Y - 1.8, LINE_Y + 1.2),
               (-0.5, 0.5, LINE_Y - 0.5, LINE_Y + 0.5)]


def shot_elf_defence(shot):
    """Pip commands the defence: snowball cannons, and one bear goes through the Wrap-O-Matic."""
    campus(shot, tree_lit=False, door=())
    s = K.fs.Set()
    defence_line(s)
    s.build("DefenceLine")
    beacons(shot)
    IN, OUT, STOP = 8.6, 10.3, 11.4
    place_machine(shot, shake=(IN, OUT))
    solids = BASE_SOLIDS + LINE_SOLIDS + MACHINE_SOLIDS + [BORER_SOLID, CRATER_SOLID]
    shot.smoke(MACHINE + V((0.6, 0.5, 5.1)), IN, OUT + 0.3, puffs=6, life=1.2, rise=2.0, size=0.5, colour=K.TRIM)

    # ---- elves
    elves = K.make_elves(6)
    pip = elves[0]
    megaphone(pip)

    def pip_act(pose, t):
        shout = max(pulse(t, 0.2, 2.3, 0.2), pulse(t, 16.8, 19.6, 0.2))
        pose_arms(pose, MEGAPHONE_ARM, shout)
        pose_arms(pose, dict(UpperArm_L=(1.3, 0, -0.1)), pulse(t, 2.9, 4.4, 0.2) + pulse(t, 12.4, 13.4, 0.2))       # "fire!"
        pose["lift"] = pose.get("lift", 0.0) + 0.06 * abs(math.sin(7 * t)) * shout
        return pose

    shot.actor(pip, K.person(at=(0, LINE_Y, 0.7), heading=-math.pi / 2, extra=pip_act, talk=[(0.3, 2.2), (17.0, 19.4)],
                             look=lambda t: 0.8 * pulse(t, 2.9, 3.6, 0.2) - 0.8 * pulse(t, 3.8, 4.5, 0.2) - 0.9 * pulse(t, 7.0, 12.0, 0.4)))
    fire_a, fire_b = [3.3, 12.8], [4.1, 6.2]
    for elf, x, fires, lines in ((elves[1], -5.2, fire_a, [(2.4, 3.1)]), (elves[2], 5.8, fire_b, [(3.1, 3.8)])):
        def gunner(pose, t, fires=fires):
            pull = max(pulse(t, f - 0.35, f + 0.3, 0.12) for f in fires)
            pose_arms(pose, dict(UpperArm_R=(1.2, 0, 1.2), ForeArm_R=(0, 0.3, 0)), 0.5 + 0.5 * pull)
            add_turn(pose, "Spine", pitch=-0.25 * pull)
            return pose
        shot.actor(elf, K.person(at=(x, LINE_Y + 1.75, 0), heading=-math.pi / 2, extra=gunner, talk=lines))
    for elf, x, throws in ((elves[4], -2.7, [4.9, 9.4, 13.4]), (elves[5], 2.8, [5.6, 14.6, 18.2])):
        def thrower(pose, t, throws=throws):
            for f in throws:
                pose_arms(pose, dict(UpperArm_R=(-0.6, 0, -0.9)), pulse(t, f - 0.7, f - 0.1, 0.2))        # wind up ...
                pose_arms(pose, dict(UpperArm_R=(1.4, 0, 0.6)), pulse(t, f - 0.12, f + 0.4, 0.1))         # ... and throw
            return pose
        shot.actor(elf, K.person(at=(x, LINE_Y + 0.95, 0), heading=-math.pi / 2, extra=thrower,
                                 look=lambda t, x=x: 0.5 * math.sin(0.9 * t + x)))
    bait = elves[3]
    hold_cookie(bait, 0.2)
    bait_way = Path([(0, 1.6, -3.9), (6.5, 1.6, -3.9), (7.8, 8.4, -6.4), (8.95, 15.4, -6.4), (9.7, 14.9, -3.3), (20, 14.9, -3.3)], facing=-math.pi / 2)
    K.check_clear("bait elf", bait_way, solids, 0, 20, radius=0.3)

    def bait_act(pose, t):
        wave = pulse(t, 4.6, 6.5, 0.2)
        pose_arms(pose, dict(UpperArm_R=(0.3 * math.sin(9 * t), 0, -0.9)), wave)
        pose_arms(pose, CHEER, pulse(t, 11.5, 13.5, 0.3) * (0.7 + 0.3 * math.sin(10 * t)))
        if t > 9.6:
            pose["heading"] = lerp(bait_way.heading(9.6), -1.2, ramp(t, 9.6, 10.1))
        return pose

    shot.actor(bait, K.person(bait_way, extra=bait_act, talk=[(5.0, 6.3), (12.2, 13.2)]))

    # ---- bears
    bears = K.make_bears(6)
    starts = [(-8.2, -7.6), (-5.6, -7.4), (-2.6, -8.4), (0.6, -8.6), (3.4, -8.8), (6.2, -8.6)]
    stops = [(-7.9, -6.3), (-5.1, -6.0), (-2.2, -6.4), (0.8, -6.7), (3.0, -6.5), (5.7, -6.2)]
    hits = {1: [3.55, 13.05], 5: [4.35], 4: [6.45], 2: [5.2, 9.75], 0: [13.75], }
    wrap = wrap_bear(bears[3], PAPER_GREEN, K.GOLD)
    K.show(shot, wrap, start=IN + 0.5)
    slide = lambda t: V((MACHINE.x + 4.4 * (1 - (1 - ramp(t, OUT, STOP)) ** 2), MACHINE.y, 0.07))
    for i, bear in enumerate(bears):
        way = Path([(0, *starts[i]), (0.4 + 0.3 * i, *starts[i]), (3.6 + 0.2 * i, *stops[i]), (20, *stops[i])], facing=math.pi / 2)
        if i == 3:
            way = Path([(0, *starts[i]), (1.3, *starts[i]), (4.2, *stops[i]), (6.7, *stops[i]), (8.1, 8.6, -6.4), (IN, MACHINE.x, MACHINE.y), (20, MACHINE.x, MACHINE.y)],
                       facing=math.pi / 2)
        K.check_clear(bear.name, way, solids, 0, IN if i == 3 else 20, radius=0.55)
        mine = hits.get(i, [])
        if mine and i in (1, 5):
            K.show(shot, snow_face(bear), start=mine[0])

        def act(pose, t, i=i, way=way, mine=mine):
            for h in mine:                                                           # hit by a snowball: rocked back
                k = pulse(t, h, h + 0.9, 0.1)
                add_turn(pose, "Spine", pitch=0.35 * k)
                add_turn(pose, "Head", pitch=0.3 * k)
                pose_arms(pose, dict(UpperArm_L=(0, 0, -0.3), UpperArm_R=(0, 0, 0.3)), k)
            if i == 1:                                                               # ... and sat down
                down = ramp(t, 3.7, 4.2) * (1 - ramp(t, 8.0, 8.8)) + ramp(t, 13.2, 13.7)
                pose = blend(pose, dict(SIT_FLAT, Head=(0.2, 0, 0)), min(down, 1.0))
            if i == 3:
                if t >= IN + 0.3:                                                    # inside the machine he becomes a present
                    pose = dict(SIT_FLAT, Head=(0.25 * math.sin(3 * t), 0.5 * math.sin(2.1 * t), 0.12 * math.sin(2.6 * t)), Jaw=pose.get("Jaw", (0, 0, 0)))
                    pose["at"], pose["heading"] = slide(t), lerp(0.0, math.pi / 2, ramp(t, OUT + 0.3, STOP + 0.3))
                else:
                    pose_arms(pose, dict(UpperArm_L=(1.4, 0, -1.2), UpperArm_R=(1.4, 0, 1.2)), ramp(t, 6.6, 7.0))      # grabbing for the cookie
            elif i in (2, 4):                                                        # the two who are too polite to go first
                gesture(pose, t, 18.3 + 0.5 * (i == 4), 19.4 + 0.5 * (i == 4), dict(UpperArm_R=(1.0, 0, 0.8)))
            return pose

        looks = {3: lambda t: 0.5 * pulse(t, 5.6, 6.6, 0.2), 2: lambda t: -0.8 * pulse(t, 7.0, 8.4, 0.3) - 0.7 * ramp(t, 18.0, 18.4),
                 4: lambda t: -0.9 * pulse(t, 7.2, 12.0, 0.3) + 0.7 * ramp(t, 18.0, 18.4)}
        talk = {3: [(6.4, 6.9), (11.4, 12.1)], 1: [(4.6, 5.0)], 2: [(18.4, 19.0)], 4: [(19.0, 19.7)]}.get(i, ())
        shot.actor(bear, K.person(way, lean=-0.1, extra=act, talk=talk, look=looks.get(i)))

    # ---- snowballs
    balls = [snowball() for _ in range(10)]
    targets = lambda i: V((stops[i][0], stops[i][1], 1.9))
    throws = [(cannon_muzzle(-5.5, LINE_Y), targets(1), 3.3, 3.55, 0.25), (cannon_muzzle(5.5, LINE_Y), targets(5), 4.1, 4.35, 0.25),
              (cannon_muzzle(5.5, LINE_Y), targets(4) + V((0, 0, -0.4)), 6.2, 6.45, 0.4), (cannon_muzzle(-5.5, LINE_Y), targets(1) + V((0, 0, -0.75)), 12.8, 13.05, 0.2),
              (V((-2.4, LINE_Y + 0.5, 1.4)), targets(2), 4.9, 5.2, 0.7), (V((-2.4, LINE_Y + 0.5, 1.4)), targets(2) + V((0, 0, -0.5)), 9.4, 9.75, 0.7),
              (V((-2.4, LINE_Y + 0.5, 1.4)), targets(0), 13.4, 13.75, 0.9), (V((3.1, LINE_Y + 0.5, 1.4)), targets(4) + V((0.3, 0.3, 0.9)), 5.6, 6.0, 0.8),
              (V((3.1, LINE_Y + 0.5, 1.4)), targets(5) + V((0, 0, -0.3)), 14.6, 14.95, 0.7), (V((3.1, LINE_Y + 0.5, 1.4)), targets(4), 18.2, 18.55, 0.7)]
    for ball, (a, b, t0, t1, h) in zip(balls, throws):
        toss(shot, ball, a, b + V((0, 0.5, 0)), t0, t1, h, spin=3, after=None)
        shot.poof(b + V((0, 0.5, 0)), t1, count=6, size=0.28, reach=0.7, colour=K.SNOW, life=0.6)
    for x, fires in ((-5.5, fire_a), (5.5, fire_b)):
        for f in fires:
            shot.poof(cannon_muzzle(x, LINE_Y) + V((0, -0.2, 0)), f, count=6, size=0.3, reach=0.6, colour=K.STEAM, life=0.5)

    # ---- General Frost slips away; Dog and Tuxedo notice
    frost = K.make_general()
    f_way = Path([(0, 8.9, -9.8), (11.4, 8.9, -9.8), (13.6, 16.8, -9.8), (14.6, 19.7, -7.0), (17.0, 19.7, 0.5), (19.2, 17.6, 4.6), (20, 17.2, 5.6)], facing=math.pi / 2)
    K.check_clear("Frost", f_way, solids, 0, 20, radius=0.6)
    shot.actor(frost, K.person(f_way, lean=-0.08, look=lambda t: 0.9 * math.sin(2.4 * t) * ramp(t, 11.4, 12.0) + 0.5 * math.sin(0.7 * t) * (1 - ramp(t, 11.0, 11.4)),
                               arms=lambda pose, t: pose_arms(pose, dict(UpperArm_L=(0.5, 0, -0.9), UpperArm_R=(0.5, 0, 0.9), ForeArm_L=(0, -1.2, 0), ForeArm_R=(0, 1.2, 0)),
                                                              ramp(t, 11.4, 11.9))))
    dog, tux = K.make_dog(), K.make_tuxedo()
    d_way = Path([(0, 10.0, -1.6), (16.4, 10.0, -1.6), (18.0, 14.6, 1.6), (20, 16.4, 7.0)], facing=-2.2)
    t_way = Path([(0, 11.1, -1.1), (16.8, 11.1, -1.1), (18.4, 15.4, 0.6), (20.4, 17.4, 5.6)], facing=-2.2)
    for name, way in (("Dog", d_way), ("Tuxedo", t_way)):
        K.check_clear(name, way, solids, 0, 20, radius=0.3)
    shot.actor(dog, K.turkey_actor(d_way, worry=lambda t: 0.3 + 0.5 * ramp(t, 14.8, 15.2), seed=0.4, talk=[(15.0, 16.4)], startle=14.8,
                                   crouch=lambda t: 0.8 * (pulse(t, 3.2, 3.9, 0.15) + pulse(t, 6.1, 6.7, 0.15)),
                                   look=lambda t: -0.5 * pulse(t, 7.2, 12.2, 0.4) - 1.3 * pulse(t, 14.4, 16.4, 0.25),
                                   extra=lambda pose, t: shiver(pose, t, 0.8 * pulse(t, 0.5, 3.0, 0.3))))
    shot.actor(tux, K.person(t_way, waddle=0.2, talk=[(16.5, 17.0)], look=lambda t: -0.5 * pulse(t, 7.2, 12.2, 0.4) - 1.2 * pulse(t, 14.9, 16.6, 0.25)))

    cam = lambda t: V((-10.6 + 1.6 * ramp(t, 0, 20), -8.4, 2.7))
    K.check_clear("camera", cam, solids, 0, 20, radius=0.3)
    shot.camera(cam, lambda t: V((1.0 + 2.0 * ramp(t, 6.4, 8.2), -4.6, 1.2)), lens=24)
    shot.cut(0.0, 2.35, lambda t: V((2.3 - 0.3 * ramp(t, 0, 2.3), -4.4, 1.5)), (0.05, LINE_Y, 1.68), lens=42)
    shot.cut(3.0, 4.75, (-3.3, -3.5, 1.6), (-5.3, -5.4, 1.55), lens=28)
    shot.cut(4.75, 6.6, (0.5, -5.5, 0.95), (1.6, -3.9, 0.95), lens=40)
    shot.cut(8.2, 10.6, lambda t: V((7.4 + 0.5 * ramp(t, 8.2, 10.6), 0.4, 2.5)), MACHINE + V((0.2, 0, 2.2)), lens=24)
    shot.cut(10.6, 12.4, (17.6, -3.3, 1.2), lambda t: slide(t) + V((0, 0, 1.25)), lens=32)
    shot.cut(14.3, 15.6, (12.2, -2.6, 1.4), off(f_way, 0, 0, 1.9), lens=35)
    shot.cut(15.6, 17.4, (9.7, -4.0, 0.8), (10.55, -1.35, 0.68), lens=40)


def make_broken_crate():
    s = K.fs.Set()
    s.box((0, 0, 0.04), (0.9, 0.7, 0.06), K.LEATHER, 0.3)
    s.box((0.5, 0.1, 0.2), (0.07, 0.7, 0.42), K.PLANK, 0.5)
    s.box((-0.45, -0.25, 0.14), (0.07, 0.6, 0.3), K.PLANK, 0.1)
    for i, (x, y, turn) in enumerate(((0.9, -0.5, 0.4), (-0.8, 0.5, 1.2), (0.3, 0.8, 2.0), (-0.3, -0.8, 2.6))):
        s.box((x, y, 0.03), (0.85, 0.11, 0.035), K.PLANK if i % 2 else K.LEATHER, turn)
    for i in range(7):
        add_cookie(s, 0.3 * math.cos(1.9 * i), 0.24 * math.sin(2.3 * i), 0.07 + 0.03 * (i % 3), 0.15, i)
    return s.build("BrokenCrate")


def shot_vault_fight(shot):
    """Frost opens the Cookie Vault. Dog pecks his boot, Tuxedo's grapple hook takes the crate, cookies go everywhere."""
    OPEN, GRAB, HOOK, SNAP, BURST, GRAB2 = 3.3, 7.0, 11.2, 13.0, 13.45, 17.5
    c = campus(shot, tree_lit=False, door=((OPEN, None),), snow=(-6, 24, -14, 24), flakes=500)
    beacons(shot, power=900.0)
    K.show(shot, c["crates"][0], end=GRAB)
    K.show(shot, c["crates"][1], end=GRAB2)
    solids = BASE_SOLIDS + STACK_SOLIDS + [BORER_SOLID, DOOR_OPEN_SOLID]

    # ---- General Frost
    frost = K.make_general()
    crate1, crate2 = carried_crate(frost, "Crate1"), carried_crate(frost, "Crate2")
    K.show(shot, crate1, start=GRAB, end=SNAP)
    K.show(shot, crate2, start=GRAB2)
    f_way = Path([(0, 12.0, 8.0), (1.8, 16.6, 12.4), (3.5, 16.6, 12.4), (4.3, 16.2, 10.3), (5.5, 19.2, 10.0), (5.9, 19.2, 10.0), (6.5, 19.3, 8.7), (7.5, 19.3, 8.7),
                  (8.2, 18.6, 10.0), (9.2, 16.4, 10.0), (SNAP, 16.4, 10.0), (SNAP + 0.5, 17.1, 10.0), (16.0, 17.1, 10.0), (17.0, 19.3, 11.3), (17.7, 19.3, 11.3),
                  (18.3, 18.4, 10.0), (18.9, 16.0, 9.7), (19.6, 14.9, 6.5), (20.7, 13.4, 1.0), (22.4, 11.0, -4.0)])
    K.check_clear("Frost", f_way, solids, 3.6, 22, radius=0.55)
    K.check_clear("Frost before the door opens", f_way, solids[:-1], 0, 3.6, radius=0.55)

    def frost_act(pose, t):
        poke = pulse(t, 1.9, 3.1, 0.25)
        add_turn(pose, "Spine", pitch=-0.75 * poke)
        add_turn(pose, "Head", pitch=-0.25 * poke)
        pose_arms(pose, dict(UpperArm_R=(0.75 + 0.12 * math.sin(16 * t), 0, 1.2)), poke)
        pose_arms(pose, dict(UpperArm_L=(0.2, 0, -0.7), UpperArm_R=(0.2, 0, 0.7)), pulse(t, 4.6, 6.2, 0.3))                       # awe
        bend = pulse(t, 6.6, 7.25, 0.2) + pulse(t, 17.1, 17.75, 0.2)
        add_turn(pose, "Spine", pitch=-0.7 * bend)
        pose_arms(pose, CARRY, ramp(t, 6.75, 7.05) * (1 - ramp(t, SNAP, SNAP + 0.1)) + ramp(t, GRAB2 - 0.25, GRAB2))
        hop = pulse(t, 10.45, 11.3, 0.1)                                                                                         # pecked on the boot
        pose["lift"] = pose.get("lift", 0.0) + 0.1 * hop * abs(math.sin(9 * t))
        pose_arms(pose, dict(Thigh_R=(0.9, 0, 0), Shin_R=(-1.0, 0, 0)), hop)
        add_turn(pose, "Spine", pitch=0.22 * pulse(t, HOOK + 0.3, SNAP, 0.15) + 0.3 * pulse(t, SNAP, SNAP + 0.7, 0.1))            # tug of war, then the stagger
        pose_arms(pose, dict(UpperArm_L=(0.8 * math.sin(14 * t), 0, 0.5), UpperArm_R=(0.8 * math.cos(14 * t), 0, -0.5)), pulse(t, SNAP, SNAP + 0.8, 0.1))
        pose_arms(pose, dict(UpperArm_L=(0.3, 0, 0.55), UpperArm_R=(0.3, 0, -0.55), ForeArm_L=(0, -1.9, 0), ForeArm_R=(0, 1.9, 0)), pulse(t, 14.0, 15.9, 0.25))   # paws to his head
        if 1.7 < t < 3.6:
            pose["heading"] = lerp(f_way.heading(1.7), 0.0, ramp(t, 1.7, 2.0))
        if 9.2 < t < 16.0:
            pose["heading"] = math.pi
        return pose

    shot.actor(frost, K.person(f_way, lean=-0.05, extra=frost_act, talk=[(2.3, 3.0), (4.7, 5.8), (9.3, 10.3), (10.6, 11.1), (14.1, 15.7), (18.6, 19.6)],
                               look=lambda t: 0.6 * math.sin(2.2 * t) * pulse(t, 4.4, 6.2, 0.3)))

    # ---- Dog and Tuxedo
    dog, tux = K.make_dog(), K.make_tuxedo()
    d_way = Path([(0, 4.0, 8.2), (4.2, 4.0, 8.2), (6.6, 13.9, 9.3), (9.6, 13.9, 9.3), (10.2, 15.55, 9.0), (SNAP, 15.55, 9.0), (SNAP + 0.7, 14.2, 8.1), (19.8, 14.2, 8.1),
                  (21.2, 14.2, 3.0), (22.6, 12.4, -2.0)])
    t_way = Path([(0, 4.0, 10.6), (4.5, 4.0, 10.6), (7.0, 13.6, 11.2), (20.1, 13.6, 11.2), (21.5, 15.0, 5.0), (22.6, 14.4, 1.0)])
    for name, way in (("Dog", d_way), ("Tuxedo", t_way)):
        K.check_clear(name, way, solids, 0, 22, radius=0.3)
    boot = V((15.95, 9.75, 0.2))

    def dog_act(pose, t):
        if 10.2 < t < SNAP:
            pose["heading"] = lerp(d_way.heading(10.2), facing(d_way.at(11), boot), ramp(t, 10.2, 10.35))
        K.f2.peck(pose, 2.6 * t, 0.0, pulse(t, 10.3, 11.2, 0.1))                                  # pecking the General's boot
        K.f2.peck(pose, 1.3 * t, 0.3, pulse(t, 14.7, 16.6, 0.2))                                  # ... and, later, the evidence
        if SNAP + 0.7 < t < 19.8:
            pose["heading"] = lerp(d_way.heading(SNAP + 0.7), 2.4, ramp(t, SNAP + 0.7, SNAP + 1.1))
        return pose

    shot.actor(dog, K.turkey_actor(d_way, worry=lambda t: -0.5 + 0.9 * pulse(t, SNAP, 14.4, 0.2), seed=0.2, extra=dog_act, startle=SNAP + 0.45,
                                   talk=[(7.2, 8.6), (16.7, 17.4), (20.8, 21.4)], glance=lambda t: 0.6,
                                   look=lambda t: 0.5 * pulse(t, 7.0, 9.6, 0.3) + 0.9 * pulse(t, 17.4, 19.6, 0.3)))
    tux_at = lambda t: t_way.at(t) + V((0.45, -0.12, 0)) * (ramp(t, HOOK + 0.3, SNAP) - ramp(t, SNAP, SNAP + 0.3)) + V((-0.5, 0.1, 0)) * ramp(t, SNAP, SNAP + 0.3) * (t < 20.1)
    tux_hand = lambda t: tux_at(t) + V((0.34, -0.1, 0.8))
    on_back = dict(STAND, lift=-0.60, Hips=(1.45, 0, 0), Head=(-0.5, 0, 0), UpperArm_L=(0, 0, -0.4), UpperArm_R=(0, 0, 0.4))

    def tux_act(pose, t):
        pose_arms(pose, dict(UpperArm_R=(1.3, 0, 1.2), UpperArm_L=(1.3, 0, -1.2)), ramp(t, HOOK - 0.4, HOOK) * (1 - ramp(t, SNAP, SNAP + 0.2)))
        add_turn(pose, "Spine", pitch=0.4 * pulse(t, HOOK + 0.3, SNAP, 0.15))
        pose = blend(pose, dict(on_back, Thigh_L=(0.5 * math.sin(9 * t), 0, 0), Thigh_R=(-0.5 * math.sin(9 * t), 0, 0)), ramp(t, SNAP, SNAP + 0.3) * (1 - ramp(t, 15.4, 16.0)))
        if 7.0 < t < 20.1:
            pose["at"], pose["heading"] = tux_at(t), -0.1
        return pose

    shot.actor(tux, K.person(t_way, waddle=0.2, extra=tux_act, talk=[(11.3, 11.8), (19.9, 20.9)], look=lambda t: 0.5 * pulse(t, 17.4, 19.6, 0.3)))

    # ---- the grapple line, the crate, the cookies
    crate_pt = V((15.5, 10.45, 1.72))
    rope(shot, tux_hand, lambda t: V(tux_hand(t)).lerp(crate_pt, ramp(t, HOOK, HOOK + 0.25)), HOOK, SNAP, colour=K.GEAR)
    hook = K.fs.Set()
    hook.ball((0, 0, 0), (0.07, 0.07, 0.07), K.STEEL)
    for a in (0, 2.1, 4.2):
        hook.stick((0, 0, 0), (0.12 * math.cos(a), 0.12 * math.sin(a), -0.08), 0.02, 0.01, K.STEEL, 5)
    toss(shot, hook.build("Hook"), tux_hand(HOOK), crate_pt, HOOK, HOOK + 0.25, 0.05, spin=0, before=None, after="stay")
    spill = V((14.6, 10.5, 0))
    toss(shot, make_crate("FlyingCrate"), V((15.5, 10.0, 1.4)), spill, SNAP, BURST, 0.9, spin=4.0, before=None, after=None)
    K.show(shot, [o for o in bpy.data.objects if o.name.startswith("Hook")], end=SNAP)
    broken = make_broken_crate()
    broken.location = spill
    K.show(shot, broken, start=BURST)
    shot.poof(spill + V((0, 0, 0.3)), BURST, count=10, size=0.5, reach=1.6, colour=K.COOKIE, life=0.9)
    rng = random.Random(8)
    people = [V((14.2, 8.1, 0)), V((13.3, 11.3, 0)), V((17.1, 10.0, 0)), spill, V((15.55, 9.0, 0))]
    landed = 0
    while landed < 20:
        a, r = rng.uniform(0, 2 * math.pi), rng.uniform(1.0, 4.6)
        spot_ = spill + V((r * math.cos(a), r * math.sin(a), 0.03))
        if spot_.x > 16.9 or any((spot_ - q).xy.length < 0.7 for q in people):
            continue
        if landed == 0:
            spot_ = V((14.75, 8.6, 0.03))                                              # one for Dog
        toss(shot, make_cookie(0.17), spill + V((0, 0, 0.4)), spot_, BURST, BURST + rng.uniform(0.6, 1.5), rng.uniform(1.2, 3.4), spin=rng.uniform(5, 12), before=None,
             after="stay", turn=a)
        landed += 1
    K.show(shot, [o for o in bpy.data.objects if o.name.startswith("Cookie") and (o.location - V((14.75, 8.6, 0.03))).length < 0.01], end=16.4)   # (keyed later: see below)

    cam = lambda t: V((10.4 + 0.9 * ramp(t, 0, 22), 5.6 + 0.6 * ramp(t, 0, 22), 1.5))
    K.check_clear("camera", cam, solids, 0, 22, radius=0.3)
    shot.camera(cam, lambda t: V((16.6, 10.0, 1.7)).lerp(f_way.at(t) + V((0, 0, 1.6)), ramp(t, 19.2, 20.2)), lens=26)
    shot.cut(1.9, 3.25, (15.6, 10.2, 1.25), (17.2, 12.35, 1.45), lens=30)
    shot.cut(4.5, 5.95, (20.0, 8.7, 1.5), lambda t: f_way.at(t) + V((0, 0, 2.25)), lens=20)
    shot.cut(5.95, 7.1, (16.3, 10.3, 0.9), (13.7, 10.25, 0.6), lens=30)
    shot.cut(10.25, 11.2, (15.0, 10.95, 0.4), (15.8, 9.4, 0.5), lens=30)
    shot.cut(11.2, SNAP, (14.9, 13.9, 1.3), (15.0, 10.5, 1.15), lens=24)
    shot.cut(14.6, 16.4, (12.6, 6.6, 0.55), (14.4, 8.3, 0.55), lens=28)
    shot.cut(20.3, 22.0, (11.0, 2.2, 0.8), lambda t: d_way.at(t) + V((0, 0, 0.6)), lens=30)


# ------------------------------------------------------------ the sleigh --
DECK_HINGE = V((-2.85, 0, 1.16))    # on the sleigh: the tipping cargo deck hinges at the tailgate
DECK_TOP = 0.08                     # above the hinge
LEVER_AT = V((0.78, -0.6, 0.9))
FROST_SEAT_S = (-0.1, 0, 0.94)      # where the General sits on the sleigh


def make_sleigh_rig():
    """K.make_sleigh plus a tipping cargo deck over the bed and the big CARGO lever by the dashboard.
    Returns (sleigh, flames, deck, lever): deck and lever are children of the sleigh, turned about their own Y."""
    sleigh, flames = K.make_sleigh()
    d = K.fs.Set()
    d.box((0.875, 0, 0.04), (1.75, 1.72, 0.08), K.SANTA_DARK)
    d.box((0.875, 0, 0.085), (1.6, 1.5, 0.012), K.GEAR_GREY)
    for side in (-1, 1):
        d.box((0.875, 0.83 * side, 0.06), (1.75, 0.07, 0.14), K.GOLD)
    for i in range(6):
        d.box((1.72, -0.7 + 0.28 * i, 0.06), (0.07, 0.14, 0.13), K.YELLOW if i % 2 else K.GEAR)
    d.stick((0, -0.86, 0.0), (0, 0.86, 0.0), 0.045, 0.045, K.STEEL, 8)
    for y in (-0.6, 0.6):                                                           # the ram that tips it
        d.stick((1.3, y, 0.0), (1.3, y, -0.22), 0.04, 0.04, K.STEEL, 6)
    deck = d.build("CargoDeck")
    deck.parent, deck.location = sleigh, DECK_HINGE
    v = K.fs.Set()
    v.box((0, 0, 0.05), (0.3, 0.2, 0.1), K.GEAR)
    v.stick((0, 0, 0.05), (0, 0, 0.82), 0.03, 0.03, K.STEEL, 6)
    v.ball((0, 0, 0.88), (0.09, 0.09, 0.09), K.CANDY)
    lever = v.build("CargoLever")
    lever.parent, lever.location = sleigh, LEVER_AT
    plate = K.fs.Set()
    plate.box((0.6, -0.86, 1.32), (0.62, 0.03, 0.26), K.YELLOW)                       # a sign on the gunwale behind the lever
    plate.box((0.6, -0.86, 1.32), (0.66, 0.02, 0.3), K.GEAR)
    plate_obj = plate.build("LeverPlate")
    plate_obj.parent = sleigh
    K.fs.add_text("CARGO", (0.6, -0.84, 1.32), 0.15, K.fs.flat_material("Sign_Ink", K.INK), rotation=(math.pi / 2, 0, math.pi), parent=sleigh)
    return sleigh, flames, deck, lever


def turn_child(shot, obj, angle):
    """Key a sleigh part's tilt about its own Y axis: angle(t) in radians (positive lifts its +X end)."""
    obj.rotation_mode = "XYZ"
    for frame in range(1, round(shot.seconds * FPS) + 2):
        obj.rotation_euler = (0, -angle(shot.story((frame - 1) / FPS)), 0)
        obj.keyframe_insert("rotation_euler", frame=frame)


def hold_on(pose, t, amount=1.0):
    """Arms up, hanging on to a line."""
    return pose_arms(pose, dict(UpperArm_L=(0.2, 0, 1.15), UpperArm_R=(0.2, 0, -1.15)), amount)


def shot_sleigh_launch(shot):
    """Frost loads a cookie crate into the rocket sleigh and fires it up the rail. Tuxedo's grapple catches the tail:
    he and Dog are dragged along the plaza and into the sky."""
    LOAD, HOP, SIT, FIRE, GO, SHOOT, YANK, LIP = 4.2, 5.4, 6.2, 7.3, 7.6, 8.4, 10.0, 13.5
    campus(shot, tree_lit=False, snow=(-24, 24, -30, 4), flakes=600, crates=())
    s = K.fs.Set()
    defence_line(s)
    s.build("DefenceLine")
    place_machine(shot)
    beacons(shot, power=900.0)
    sleigh, flames, deck, lever = make_sleigh_rig()
    K.show(shot, flames, start=FIRE)

    # ---- the sleigh's path: along the rail, off the lip, then a climbing left turn
    v0 = 2 * (K.RAIL_END.x - K.RAIL_START.x) / (LIP - GO)
    table, p, dt = [], K.rail_point(1.0).copy(), 1.0 / 48
    for i in range(int(9 / dt)):
        u = i * dt
        table.append(p.copy())
        a = 0.30 * u
        p += V((math.cos(a), math.sin(a), 0)) * v0 * (1 - 0.03 * u) * dt + V((0, 0, 2.6 * ramp(u, 0, 1.5) * dt))

    def s_at(t):
        if t <= LIP:
            return K.rail_point(((max(t, GO) - GO) / (LIP - GO)) ** 2)
        x = min((t - LIP) * 48, len(table) - 1.001)
        return table[int(x)].lerp(table[int(x) + 1], x - int(x))

    def s_pitch(t):
        d = s_at(t + 0.06) - s_at(t - 0.06)
        return math.atan2(d.z, max(d.xy.length, 1e-4)) if t > GO else 0.0

    MS = frame_of(s_at, lambda t: 0.30 * max(t - LIP, 0.0), s_pitch, lambda t: -0.28 * ramp(t, LIP + 0.3, LIP + 1.8))
    drive(shot, sleigh, MS)
    K.check_clear("sleigh", s_at, [b + (0.0, 40.0) for b in K.CAMPUS_SOLIDS] + [b + (0.0, 6.0) for b in POSTS + GIFTS + PINES] + [BORER_SOLID + (0.0, 6.5)], 0, 20, radius=1.4)
    shot.smoke(spot(MS, (-4.2, 0, 0.75)), FIRE, LIP + 2, puffs=10, life=1.3, rise=0.8, size=0.9, drift=(0, 0, 0), colour=K.STEAM)
    solids = BASE_SOLIDS + LINE_SOLIDS + MACHINE_SOLIDS + RAIL_SOLIDS + [BORER_SOLID, CRATER_SOLID]

    # ---- General Frost: runs in with the crate, heaves it aboard, hops into the driving seat
    frost = K.make_general()
    K.show(shot, carried_crate(frost), end=LOAD)
    f_way = Path([(0, 0.0, -21.5), (3.4, -17.6, -21.75), (4.7, -17.6, -21.75), (5.3, -16.1, -21.75), (20, -16.1, -21.75)], facing=math.pi)
    K.check_clear("Frost", f_way, solids, 0, HOP, radius=0.6)
    seat0 = MS(0) @ V(FROST_SEAT_S)
    hop = arc(V((-16.1, -21.75, 0)), seat0, HOP, SIT, 1.5)
    cargo = make_crate("Cargo")
    toss(shot, cargo, V((-17.6, -22.7, 2.3)), MS(0) @ (DECK_HINGE + V((0.55, 0, DECK_TOP))), LOAD, LOAD + 0.4, 0.45, spin=0.0, before=None, after="stay")
    drive(shot, cargo, local(MS, DECK_HINGE + V((0.55, 0, DECK_TOP))), start=LOAD + 0.4)

    def frost_act(pose, t):
        pose_arms(pose, CARRY, 1 - ramp(t, LOAD - 0.1, LOAD + 0.1))
        pose_arms(pose, dict(UpperArm_L=(1.5, 0, -0.2), UpperArm_R=(1.5, 0, 0.2)), pulse(t, LOAD - 0.5, LOAD + 0.5, 0.2))            # the heave
        if 3.3 < t < 4.75:
            pose["heading"] = lerp(f_way.heading(3.3), -math.pi / 2, ramp(t, 3.3, 3.7)) if t < 4.5 else lerp(-math.pi / 2, 0.0, ramp(t, 4.5, 4.75))
        if t >= HOP:
            k = ramp(t, HOP, SIT)
            pose = blend(pose, dict(SIT_KNEES, lift=-0.70 * ramp(t, SIT - 0.25, SIT)), k)
            pose["at"], pose["heading"] = hop(t), lerp(0.0, 0.0, k)
            pose_arms(pose, dict(UpperArm_L=(1.35, 0, -1.2), UpperArm_R=(1.35, 0, 1.2)), ramp(t, SIT + 0.5, FIRE - 0.2))              # paws on the dash
            pose_arms(pose, dict(UpperArm_R=(0.2, 0, -1.0)), pulse(t, GO + 0.2, GO + 1.8, 0.2) * (0.8 + 0.2 * math.sin(12 * t)))       # a cheery wave
            add_turn(pose, "Spine", pitch=0.2 * ramp(t, GO, GO + 0.4))
        return pose

    shot.actor(frost, K.person(f_way, lean=-0.08, extra=frost_act, talk=[(1.0, 2.6), (3.7, 4.1), (6.3, 7.1), (7.7, 9.0)],
                               look=lambda t: 0.9 * pulse(t, GO + 0.2, GO + 1.8, 0.2)))
    drive(shot, frost, local(MS, FROST_SEAT_S), start=SIT)

    # ---- Dog and Tuxedo
    dog, tux = K.make_dog(), K.make_tuxedo()
    d_way = Path([(0, 9.0, -20.6), (2.4, 9.0, -20.6), (6.6, -13.9, -21.4), (20, -13.9, -21.4)], facing=math.pi)
    t_way = Path([(0, 10.5, -20.4), (2.6, 10.5, -20.4), (6.9, -12.3, -21.4), (20, -12.3, -21.4)], facing=math.pi)
    for name, way in (("Dog", d_way), ("Tuxedo", t_way)):
        K.check_clear(name, way, solids, 0, YANK, radius=0.3)

    def tux_at(t):
        if t < YANK:
            return t_way.at(t)
        air = ramp(s_at(t).z, 2.0, 7.0)
        p = MS(t) @ V((-6.2, 2.6 + 0.5 * air * math.sin(2.6 * t), -1.0 - 1.2 * air + 0.3 * air * math.sin(3.7 * t)))
        return V((p.x, p.y, max(p.z, 0.0)))

    def dog_at(t):
        if t < YANK:
            return d_way.at(t)
        p = tux_at(t)
        air = ramp(p.z, 0.2, 1.6)
        h = MS(t).to_euler().z
        back = V((math.cos(h), math.sin(h), 0))
        return V((p.x, p.y, max(p.z - 0.97 * air, 0.0))) - back * (1.6 - 1.25 * air)

    K.check_clear("Tuxedo towed", tux_at, solids, YANK, 20, radius=0.3)
    K.check_clear("Dog towed", dog_at, solids, YANK, 20, radius=0.3)
    anchor = spot(MS, (-2.75, 0.92, 1.15))
    tux_hand = lambda t: tux_at(t) + V((0.05, 0, 1.06))
    rope(shot, tux_hand, lambda t: V(tux_hand(t)).lerp(anchor(t), ramp(t, SHOOT, SHOOT + 0.3)), SHOOT, 21, colour=K.GEAR)

    def tux_act(pose, t):
        pose_arms(pose, dict(UpperArm_R=(0.9, 0, -0.5)), pulse(t, SHOOT - 0.5, SHOOT + 0.3, 0.2))                                    # throws the hook
        hold_on(pose, t, ramp(t, SHOOT + 0.3, SHOOT + 0.7))
        if t >= YANK:
            air = ramp(tux_at(t).z, 0.2, 1.6)
            add_turn(pose, "Spine", pitch=0.3 * (1 - air))
            pose_arms(pose, dict(Thigh_L=(0.5 + 0.3 * math.sin(7 * t), 0, 0), Thigh_R=(0.5 - 0.3 * math.sin(7 * t), 0, 0)), 1.0)
            pose["at"], pose["heading"] = tux_at(t), MS(t).to_euler().z
        else:
            pose["heading"] = lerp(t_way.heading(min(t, 6.9)), 0.25, ramp(t, 6.9, 7.4))
        return pose

    shot.actor(tux, K.person(t_way, waddle=0.2, extra=tux_act, talk=[(8.4, 8.9), (9.7, 9.95), (18.4, 19.4)], look=lambda t: -0.6 * pulse(t, 9.0, 9.9, 0.2)))

    def dog_act(pose, t):
        if t >= YANK:
            air = ramp(dog_at(t).z, 0.1, 1.2)
            pose = blend(pose, dict(K.tm.fly_pose((t * 3.2) % 1), worry=1.0, lids=-0.6, jaw=0.85), 0.55 + 0.3 * air)
            pose["at"], pose["heading"] = dog_at(t), MS(t).to_euler().z
        else:
            pose["heading"] = lerp(d_way.heading(min(t, 6.6)), 0.0, ramp(t, 6.6, 7.2))
            add_turn(pose, "Neck1", pitch=-0.5 * pulse(t, 9.6, YANK, 0.15))
        return pose

    shot.actor(dog, K.turkey_actor(d_way, worry=lambda t: 0.4 + 0.5 * ramp(t, 9.0, 9.6), seed=0.5, extra=dog_act, startle=GO + 0.1,
                                   talk=[(5.0, 6.2), (9.2, 9.7), (10.0, 11.4), (16.6, 18.2)], look=lambda t: 0.7 * pulse(t, 8.6, 9.6, 0.2)))
    shot.dust(Path([(0, -12.3, -21.4), (YANK, -12.3, -21.4), (YANK + 1.8, 2.0, -21.4)]), colour=K.SNOW)

    # ---- the elves see their prototype go
    elves = K.make_elves(3)
    for i, (elf, x, y) in enumerate(zip(elves, (-1.0, -2.3, 0.4), (-5.3, -4.8, -4.7))):
        def gape(pose, t, i=i):
            k = ramp(t, LIP - 0.5 + 0.2 * i, LIP + 0.2 * i)
            add_turn(pose, "Head", pitch=0.4 * k, yaw=0.75 * k)
            add_turn(pose, "Chest", yaw=0.35 * k)
            pose_arms(pose, (dict(UpperArm_L=(0.9, 0, 0.35)), CHEER, dict(UpperArm_L=(0.3, 0, 0.55), UpperArm_R=(0.3, 0, -0.55), ForeArm_L=(0, -1.9, 0), ForeArm_R=(0, 1.9, 0)))[i], k)
            pose["lift"] = pose.get("lift", 0.0) + 0.05 * k * abs(math.sin(8 * t + i)) * (i == 1)
            return pose
        shot.actor(elf, K.person(at=(x, y, 0), heading=-math.pi / 2 + 0.2 * i, extra=gape, talk=[(14.2, 15.2)] if i == 0 else [(15.3, 16.2)] if i == 1 else ()))

    cam_a = V((-10.4, -19.5, 1.6))
    track = lambda t: V((min(max(s_at(t).x + 2.0, -10.4), 11.0), -19.5, 1.6 + 0.4 * ramp(t, GO, GO + 2)))
    K.check_clear("camera", track, [b for b in solids if b is not CRATER_SOLID] + [CRATER_SOLID], 0, 20, radius=0.3)
    shot.camera(track, lambda t: (V((-16.2, -23.6, 1.7)) if t < GO else s_at(t) + V((-3.0 * (1 - ramp(t, 11.5, 13.0)), 0.8, 0.4))), lens=22)
    shot.cut(SIT + 0.1, FIRE + 0.2, (-13.6, -21.9, 2.3), lambda t: seat0 + V((0.3, 0, 1.25)), lens=35)
    def chase(t):
        p = MS(t) @ V((-9.0, 7.0, -0.3))
        return V((p.x, p.y, max(p.z, 1.3)))
    K.check_clear("chase camera", chase, solids, 12.0, 20, radius=0.3)
    shot.cut(12.0, LIP + 0.4, chase, lambda t: tux_at(t).lerp(s_at(t), 0.45) + V((0, 0, 0.3)), lens=30)
    shot.cut(LIP + 0.4, 16.3, (-0.2, -8.6, 0.9), (-1.0, -5.0, 1.15), lens=35)
    shot.cut(16.3, 20.0, chase, lambda t: tux_at(t).lerp(s_at(t), 0.45) + V((0, 0, 0.3)), lens=34)


def shot_sleigh_duel(shot):
    """Above the campus. Frost holds Tuxedo up by the hat; Dog pulls the big lever; the cargo deck tips and the
    General and his crate drop into the giant snow pile."""
    GRAB, HELD, PULL, TIP, LET_GO, OFF, LAND, BACK = 5.4, 6.0, 10.4, 10.9, 11.3, 12.1, 14.4, 15.0
    campus(shot, tree_lit=False, snow=(-24, 0, -16, 8), flakes=450, crates=())
    s = K.fs.Set()
    defence_line(s)
    s.build("DefenceLine")
    place_machine(shot)
    sleigh, flames, deck, lever = make_sleigh_rig()

    centre, radius, height, omega = V((10, -3.2, 0)), 22.5, 30.0, 0.49
    angle = lambda t: 2.25 + omega * (t - OFF)
    s_at = lambda t: centre + V((radius * math.cos(angle(t)), radius * math.sin(angle(t)), height + 0.35 * math.sin(1.3 * t)))
    wobble = lambda t: -0.12 + 0.2 * math.sin(3.1 * t) * ramp(t, BACK + 0.6, BACK + 1.6)
    MS = frame_of(s_at, lambda t: angle(t) + math.pi / 2, lambda t: 0.04 * math.sin(1.3 * t + 1), wobble)
    drive(shot, sleigh, MS)
    tall = [(-8, 8, 34, 46, 0, 47), (-46, -22, -6, 24, 0, 15), (22, 46, -4, 26, 0, 11), (-4, 4, 2, 10, 0, 15), (-43, -31, 27, 37, 0, 27)]
    K.check_clear("sleigh", s_at, tall, 0, 18, radius=3.0)
    tilt = lambda t: 0.8 * ramp(t, TIP, TIP + 0.8) * (1 - ramp(t, BACK, BACK + 0.7))
    turn_child(shot, deck, tilt)
    turn_child(shot, lever, lambda t: 0.75 * ramp(t, PULL, PULL + 0.4))
    MD = lambda t: MS(t) @ Matrix.Translation(DECK_HINGE) @ Matrix.Rotation(-tilt(t), 4, "Y")
    snow = K.add_snow(shot, (-9, 9, -9, 9), 260, top=7.0, seed=9)                    # snow that keeps up with the sleigh
    carrier = K.link(bpy.data.objects.new("SnowCarrier", None))
    snow.parent = carrier
    for frame in range(1, round(shot.seconds * FPS) + 2):
        carrier.location = s_at(shot.story((frame - 1) / FPS)) + V((0, 0, -3.0))
        carrier.keyframe_insert("location", frame=frame)
    lamp = K.add_lamp((3.0, 3.0, 3.6), 900, (1.0, 0.9, 0.75))
    lamp.parent = sleigh
    shot.smoke(spot(MS, (-4.4, 0, 0.75)), 0, 18, puffs=8, life=1.0, rise=0.3, size=0.8, drift=(0, 0, 0), colour=K.STEAM)

    def fall(start_m, land, t0, t1, turns):
        """A matrix function: tumbling backwards from where start_m(t0) is, down to `land` (upside down if turns is x.5)."""
        m0 = start_m(t0)
        p0, h0 = m0.translation.copy(), m0.to_euler().z

        def M(t):
            k = min(max((t - t0) / (t1 - t0), 0.0), 1.0)
            p = p0.lerp(land, k)
            p.z = p0.z + (land.z - p0.z) * k * k
            return Matrix.Translation(p) @ Matrix.Rotation(h0, 4, "Z") @ Matrix.Rotation(-(tilt(t0) + (2 * math.pi * turns - tilt(t0)) * k), 4, "Y")
        return M

    # ---- General Frost, on the cargo deck with his crate
    frost = K.make_general()
    f_slide = lambda t: 1.25 - 1.6 * ramp(t, TIP + 0.6, OFF)
    f_deck = lambda t: MD(t) @ Matrix.Translation((f_slide(t), 0, DECK_TOP))
    f_land = DRIFT + V((0.1, 0.1, 3.85))
    f_fall = fall(f_deck, f_land, OFF, LAND, 1.5)
    frost_m = lambda t: f_deck(t) if t < OFF else f_fall(t)

    def frost_act(pose, t):
        pose_arms(pose, CHEER, pulse(t, 0.3, 2.2, 0.3))
        add_turn(pose, "Head", pitch=-0.45 * ramp(t, 2.3, 2.6) * (1 - ramp(t, TIP, TIP + 0.3)))
        for a, b in ((3.6, 4.4), (4.5, 5.3)):                                           # two swipes over the seat back
            k = pulse(t, a, b, 0.2)
            add_turn(pose, "Spine", pitch=-0.55 * k)
            pose_arms(pose, dict(UpperArm_R=(1.9 - 2.2 * ramp(t, a + 0.2, b - 0.2), 0, 0.9)), k)
        hold = ramp(t, GRAB - 0.2, GRAB) * (1 - ramp(t, LET_GO, LET_GO + 0.15))
        add_turn(pose, "Spine", pitch=-0.5 * pulse(t, GRAB - 0.2, HELD, 0.2))
        pose_arms(pose, dict(UpperArm_R=(1.45 - 0.9 * pulse(t, GRAB - 0.1, HELD - 0.1, 0.2), 0, 1.25)), hold)
        pose_arms(pose, dict(UpperArm_L=(0, 0, -0.75), ForeArm_L=(0, -1.3, 0)), hold)                               # other paw on his hip
        flail = ramp(t, TIP + 0.15, TIP + 0.4)
        pose_arms(pose, dict(UpperArm_L=(1.2 * math.sin(15 * t), 0, 0.6), UpperArm_R=(1.2 * math.cos(15 * t), 0, -0.6)), flail * (1 - ramp(t, LAND, LAND + 0.2)))
        pose_arms(pose, dict(Thigh_L=(0.7 * math.sin(8 * t), 0, 0), Thigh_R=(-0.7 * math.sin(8 * t), 0, 0), Shin_L=(-0.5 - 0.4 * math.sin(8 * t), 0, 0),
                             Shin_R=(-0.5 + 0.4 * math.sin(8 * t), 0, 0)), ramp(t, OFF, OFF + 0.3))                  # legs pedalling, then kicking out of the snow
        return pose

    shot.actor(frost, K.person(at=(0, 0, 0), extra=frost_act, talk=[(0.6, 2.2), (2.6, 3.5), (5.6, 6.1), (7.0, 8.0), (11.2, 11.6), (12.1, 14.2)]))
    drive(shot, frost, frost_m)
    cargo = make_crate("Cargo")
    c_slide = lambda t: 0.5 - 1.5 * ramp(t, TIP + 0.4, TIP + 0.95)
    c_deck = lambda t: MD(t) @ Matrix.Translation((c_slide(t), 0, DECK_TOP))
    c_land = DRIFT + V((1.6, -1.5, 1.35))
    c_fall = fall(c_deck, c_land, TIP + 0.95, LAND + 0.5, 2.0)
    drive(shot, cargo, lambda t: c_deck(t) if t < TIP + 0.95 else c_fall(t))
    shot.poof(DRIFT + V((0, 0, 2.6)), LAND, count=14, size=1.0, reach=3.2, colour=K.SNOW, life=1.3)
    shot.poof(c_land, LAND + 0.5, count=8, size=0.5, reach=1.4, colour=K.SNOW, life=0.8)

    # ---- Tuxedo: climbs in, is lifted by the hat, is dropped back into the seat
    tux, dog = K.make_tuxedo(), K.make_dog()
    seat_t, seat_d, lever_d = V((-0.35, 0.38, 0.94)), V((0.2, -0.32, 0.94)), V((0.3, -0.6, 0.94))
    out_t, out_d = V((-0.3, 1.26, 0.25)), V((0.3, -1.5, 0.3))
    held = lambda t: DECK_HINGE + Matrix.Rotation(-tilt(t), 3, "Y") @ V((2.27, -0.33, 0.89))
    held0 = held(0)

    def tux_local(t):
        if t < 2.0:
            return arc(out_t, seat_t, 1.0, 2.0, 0.75)(t)
        if t < GRAB:
            return seat_t
        if t < LET_GO:
            return seat_t.lerp(held(t), ramp(t, GRAB, HELD))
        return arc(held(LET_GO), seat_t, LET_GO, LET_GO + 0.4, 0.0)(t)

    tux_face = lambda t: -math.pi / 2 + (-math.pi / 2) * ramp(t, 1.6, 2.2) + math.pi * ramp(t, GRAB, HELD)       # in over the side, round to Frost, then out front
    tux_m = lambda t: MS(t) @ Matrix.Translation(tux_local(t)) @ Matrix.Rotation(tux_face(t), 4, "Z")

    def tux_act(pose, t):
        hold_on(pose, t, 1 - ramp(t, 1.0, 1.6))
        for a, b in ((3.7, 4.4), (4.6, 5.3)):                                           # ducking the swipes
            k = pulse(t, a, b, 0.15)
            pose["lift"] = pose.get("lift", 0.0) - 0.3 * k
            add_turn(pose, "Spine", pitch=-0.5 * k)
        dangle = ramp(t, GRAB, HELD) * (1 - ramp(t, LET_GO + 0.3, LET_GO + 0.5))
        pose_arms(pose, dict(Thigh_L=(0.5 * math.sin(10 * t), 0, 0), Thigh_R=(-0.5 * math.sin(10 * t), 0, 0), UpperArm_L=(0, 0, -0.5 + 0.4 * math.sin(12 * t)),
                             UpperArm_R=(0, 0, 0.5 + 0.4 * math.sin(12 * t))), dangle * (1 - 0.7 * ramp(t, 6.3, 6.8)))
        pose_arms(pose, dict(UpperArm_R=(1.3, 0, 1.2)), pulse(t, 8.3, 10.2, 0.2))       # points at the lever
        return pose

    shot.actor(tux, K.person(at=(0, 0, 0), extra=tux_act, talk=[(6.4, 6.9), (8.3, 9.3), (9.9, 10.4), (15.8, 16.4), (17.4, 17.9)],
                             look=lambda t: -0.9 * pulse(t, 8.2, 10.6, 0.2) + 0.9 * ramp(t, BACK + 0.6, BACK + 1.0)))
    drive(shot, tux, tux_m)

    # ---- Dog: climbs in the other side, finds the lever, pulls it with his beak
    def dog_local(t):
        if t < 2.2:
            return arc(out_d, seat_d, 1.2, 2.2, 0.75)(t)
        if t < PULL:
            return seat_d.lerp(lever_d, ramp(t, 9.0, 9.7)) + V((0, 0, 0.25 * abs(math.sin(7 * t)) * pulse(t, 6.0, 7.6, 0.2)))
        return lever_d + V((-0.38 * ramp(t, PULL, PULL + 0.4), 0.2 * ramp(t, BACK, BACK + 0.6), 0))

    dog_face = lambda t: math.pi / 2 + (math.pi / 2) * ramp(t, 1.9, 2.5) - math.pi * ramp(t, 8.8, 9.5) - 0.5 * ramp(t, BACK + 0.6, BACK + 1.0)
    dog_m = lambda t: MS(t) @ Matrix.Translation(dog_local(t)) @ Matrix.Rotation(dog_face(t), 4, "Z")

    def dog_act(pose, t):
        pose = blend(pose, dict(K.tm.fly_pose((t * 3) % 1), worry=1.0), 0.7 * (1 - ramp(t, 1.9, 2.3)))
        add_turn(pose, "Neck1", pitch=0.35 * pulse(t, PULL - 0.3, PULL + 0.9, 0.15))                                    # hauls back on it
        add_turn(pose, "Body", pitch=0.2 * pulse(t, PULL, PULL + 0.9, 0.15))
        shiver(pose, t, ramp(t, BACK + 1.2, BACK + 1.8))
        return pose

    shot.actor(dog, K.turkey_actor(at=(0, 0, 0), extra=dog_act, seed=0.7, worry=lambda t: 0.8 - 1.2 * pulse(t, 9.2, TIP + 1.2, 0.3) + 0.3 * ramp(t, 16.4, 16.8),
                                   startle=GRAB + 0.2, talk=[(4.2, 4.7), (9.4, 9.9), (16.5, 17.3)], glance=lambda t: 0.5,
                                   look=lambda t: (0.0, 0.5 * pulse(t, 2.6, 8.8, 0.3)) if t < 9 else 0.7 * pulse(t, TIP + 0.3, OFF + 1.0, 0.2)))
    drive(shot, dog, dog_m)

    # ---- on the ground: two elves watch him come down
    elves = K.make_elves(2)
    for i, (elf, x, y) in enumerate(zip(elves, (-8.3, -8.5), (-1.3, -3.0))):
        def watch(pose, t, i=i):
            add_turn(pose, "Head", pitch=0.55 * (1 - ramp(t, LAND - 0.5, LAND)), yaw=0.2)
            pose_arms(pose, dict(UpperArm_L=(1.0, 0, 0.3)), pulse(t, OFF, LAND - 0.3, 0.2) * (i == 0))
            pose_arms(pose, CHEER, pulse(t, LAND - 0.1, LAND + 0.7, 0.1))
            pose["lift"] = pose.get("lift", 0.0) + 0.3 * pulse(t, LAND, LAND + 0.4, 0.15)
            return pose
        shot.actor(elf, K.person(at=(x, y, 0), heading=facing((x, y), DRIFT) + 0.2, extra=watch, talk=[(15.2, 16.0)] if i == 0 else ()))

    ride_cam = lambda p: spot(MS, p)
    orbit = lambda t: MS(t) @ V((7.2 * math.cos(0.75 - 0.3 * ramp(t, 0, 18)), 7.2 * math.sin(0.75 - 0.3 * ramp(t, 0, 18)), 2.5))
    shot.camera(orbit, spot(MS, (-0.7, 0, 1.9)), lens=30)
    shot.cut(0.0, 1.3, spot(MS, (15, 13, 5)), spot(MS, (0, 0, 1.0)), lens=32)
    shot.cut(2.3, 3.6, spot(MS, (1.3, 1.1, 2.7)), spot(MS, (-1.55, 0, 3.55)), lens=32)
    shot.cut(HELD, 8.2, spot(MS, (1.7, -2.0, 2.7)), spot(MS, (-0.75, -0.25, 2.75)), lens=32)
    shot.cut(8.2, 9.3, spot(MS, (0.75, 2.1, 1.95)), spot(MS, (0.5, -0.6, 1.5)), lens=28)
    shot.cut(9.3, TIP + 0.1, spot(MS, (3.0, -1.6, 2.1)), spot(MS, (0.45, -0.55, 1.65)), lens=35)
    shot.cut(TIP + 0.1, OFF + 0.25, spot(MS, (-1.2, 7.6, 2.4)), spot(MS, (-2.2, 0, 2.3)), lens=28)
    shot.cut(OFF + 0.25, BACK, (-5.4, -6.9, 1.3), lambda t: frost_m(t).translation.lerp(DRIFT + V((0, 0, 2.6)), ramp(t, LAND - 1.0, LAND)) + V((0, 0, -0.6 * (t < LAND))), lens=24)


# ---------------------------------------------------------- the ceremony --
SWITCH = V((4.7, -3.3, 0))
PARKED_SOLIDS = [(11.2, 18.2, -1.9, 3.4), (8.0, 9.6, -4.2, -1.9), (-9.2, -7.6, -4.8, -2.4), (4.4, 5.0, -3.6, -3.0)]
WRAPS = [(K.CANDY, K.GOLD), (PAPER_GREEN, K.TRIM), (PAPER_BLUE, K.GOLD), (K.GOLD, K.CANDY), (K.CANDY, K.TRIM), (PAPER_GREEN, K.GOLD)]


def ceremony_set(shot, tree_lit, switch_on=None):
    """After the battle: the sleigh parked on the plaza, the cannons stood down, presents by the tree and the big
    switch for the tree lights. tree_lit=None builds the tree dark and returns the function that lights it."""
    c = campus(shot, tree_lit=bool(tree_lit), snow=(-20, 20, -14, 14), flakes=600, crates=())
    s = K.fs.Set()
    add_cannon(s, 8.8, -3.0, -2.1)
    add_cannon(s, -8.4, -3.6, -1.0)
    for i, (x, y, size) in enumerate(((4.9, 2.9, 0.7), (-4.6, 3.0, 0.8), (6.4, 3.7, 0.55), (-6.2, 3.9, 0.6), (5.6, 3.4, 0.45), (-5.4, 3.7, 0.4), (1.9, 2.0, 0.5), (-1.7, 2.1, 0.45))):
        K.add_gift(s, x, y, 0, size, WRAPS[i % 6][0], WRAPS[i % 6][1], 0.4 * i)
    s.box((SWITCH.x, SWITCH.y, 0.6), (0.35, 0.35, 1.2), K.STEEL_DARK)                 # the switch box on its post
    s.box((SWITCH.x, SWITCH.y, 1.3), (0.6, 0.5, 0.7), K.SANTA_RED)
    s.box((SWITCH.x - 0.31, SWITCH.y, 1.3), (0.02, 0.4, 0.55), K.GOLD)
    s.stick((SWITCH.x, SWITCH.y, 0.04), (SWITCH.x + 0.5, SWITCH.y + 6.0, 0.04), 0.035, 0.035, K.GEAR, 5)   # its cable, off to the tree
    s.build("CeremonySet")
    handle = K.fs.Set()
    handle.stick((0, 0, 0), (-0.42, 0, 0), 0.03, 0.03, K.STEEL, 6)
    handle.ball((-0.46, 0, 0), (0.08, 0.08, 0.08), K.CANDY)
    lever = handle.build("SwitchLever")
    lever.location = SWITCH + V((-0.3, 0, 1.3))
    lever.rotation_mode = "XYZ"
    for frame in range(1, round(shot.seconds * FPS) + 2):
        t = shot.story((frame - 1) / FPS)
        lever.rotation_euler = (0, -0.7 + (1.4 * ramp(t, switch_on - 0.3, switch_on) if switch_on is not None else 1.4), 0)
        lever.keyframe_insert("rotation_euler", frame=frame)
    place_machine(shot)
    sleigh, flames, deck, lever_s = make_sleigh_rig()
    drive(shot, sleigh, frame_of(SLEIGH_PARK, 2.8))
    bpy.data.objects.remove(flames, do_unlink=True)
    if switch_on is not None:                                                        # the lights come on colour by colour, then the star
        tree2, lit = K.christmas_tree(K.TREE.x, K.TREE.y, 14.0, True)
        bpy.data.objects.remove(tree2, do_unlink=True)
        for i, (dark, bright) in enumerate(zip(c["tree_lights"], lit)):
            K.show(shot, dark, end=switch_on + 0.3 * i)
            K.show(shot, bright, start=switch_on + 0.3 * i)
    glow = lambda t: 1.0 if switch_on is None else ramp(t, switch_on, switch_on + 1.2)
    if tree_lit or switch_on is not None:
        for (x, y, z), watts, colour in (((0, 1.0, 3.4), 700, (1.0, 0.8, 0.5)), ((-4.5, 3.5, 6.5), 600, (1.0, 0.45, 0.35)), ((4.5, 3.5, 6.5), 600, (0.5, 0.7, 1.0)),
                                         ((0, 0.5, 12.5), 900, (1.0, 0.85, 0.4))):
            energy(shot, K.add_lamp((x, y, z), 0.0, colour), lambda t, watts=watts: watts * glow(t))
    return c


def sitting_bears(shot, bears, look_up=None, cheer=None, talk=None, sad=None):
    """The six commandos, sitting gift-wrapped in an arc under the tree, facing the plaza."""
    spots = lineup(len(bears))
    for i, (bear, at) in enumerate(zip(bears, spots)):
        wrap_bear(bear, *WRAPS[i % 6])

        def act(pose, t, i=i):
            jaw = pose.get("Jaw", (0, 0, 0))
            up = look_up(t) if look_up else 0.0
            down = sad(t) if sad else 0.0
            hop = cheer(t) if cheer else 0.0
            pose = dict(SIT_FLAT, Jaw=jaw, Head=(0.5 * up - 0.3 * down + 0.06 * math.sin(1.1 * t + i), 0.35 * math.sin(0.5 * t + 1.7 * i) * (1 - up) * (1 - down), 0.0))
            pose["lift"] = SIT_FLAT["lift"] + 0.12 * hop * abs(math.sin(7 * t + i))
            add_turn(pose, "Hips", roll=0.12 * hop * math.sin(7 * t + i))
            return pose
        shot.actor(bear, K.person(at=at, heading=-math.pi / 2 + 0.05 * at.x, extra=act, talk=(talk or {}).get(i, ())))
    return spots


def frost_sits(pose, t, up=0.0, down=0.0):
    jaw = pose.get("Jaw", (0, 0, 0))
    return dict(SIT_FLAT, Jaw=jaw, Head=(0.45 * up - 0.3 * down, 0.0, 0.0), UpperArm_L=(0.6, 0, -1.1), UpperArm_R=(0.6, 0, 1.1), ForeArm_L=(0, -0.8, 0), ForeArm_R=(0, 0.8, 0))


def shot_tree_lighting(shot):
    """The bears sit gift-wrapped under the tree. Klaus arrives, hears the report, and has Pip throw the switch."""
    ON = 11.8
    ceremony_set(shot, None, switch_on=ON)
    solids = BASE_SOLIDS + PARKED_SOLIDS + MACHINE_SOLIDS + [BORER_SOLID, CRATER_SOLID]
    up = lambda t: ramp(t, ON + 0.2, ON + 0.9)
    bears = K.make_bears(6)
    sitting_bears(shot, bears, look_up=up, talk={1: [(12.6, 13.6)], 4: [(12.8, 13.8)]})
    frost = K.make_general()
    ribbon_general(frost)
    shot.actor(frost, K.person(at=FROST_SEAT, heading=-math.pi / 2, extra=lambda pose, t: frost_sits(pose, t, up(t), 1 - up(t))))

    klaus = K.make_klaus()
    k_way = Path([(0, 10.5, 12.5), (0.8, 10.5, 12.5), (3.2, 8.8, 2.0), (5.0, 1.8, -3.3), (16, 1.8, -3.3)])
    K.check_clear("Klaus", k_way, solids + [(-4.4, 4.4, 1.6, 10.4)], 0, 16, radius=0.45)

    def klaus_act(pose, t):
        if t > 5.0:
            pose["heading"] = lerp(k_way.heading(5.0), 2.0, ramp(t, 5.0, 5.5))
        pose_arms(pose, dict(UpperArm_L=(0, 0, -0.75), ForeArm_L=(0, -1.3, 0), UpperArm_R=(0, 0, 0.75), ForeArm_R=(0, 1.3, 0)), pulse(t, 5.3, 8.6, 0.3))     # hands on hips
        gesture(pose, t, 8.8, 10.3, dict(UpperArm_L=(1.2, 0, -0.6)))
        gesture(pose, t, 10.6, 11.5, dict(UpperArm_R=(1.0, -0.9, 0.9)))                                                    # "light it"
        add_turn(pose, "Head", pitch=0.4 * up(t))
        return pose

    shot.actor(klaus, K.person(k_way, extra=klaus_act, talk=[(5.2, 6.0), (7.4, 8.6), (8.9, 10.4), (10.6, 11.3)],
                               look=lambda t: -0.7 * pulse(t, 6.0, 7.3, 0.2) + 0.9 * pulse(t, 8.7, 10.4, 0.25) - 0.8 * pulse(t, 10.5, 11.6, 0.2)))
    elves = K.make_elves(5)
    pip = elves[0]
    pip_at = V((SWITCH.x - 0.85, SWITCH.y, 0))

    def pip_act(pose, t):
        gesture(pose, t, 5.9, 7.3, SALUTE)
        pose_arms(pose, dict(UpperArm_R=(1.3 - 0.5 * ramp(t, ON - 0.3, ON), 0, 1.15)), ramp(t, 11.1, 11.5) * (1 - ramp(t, ON + 0.3, ON + 0.8)))        # hand on the lever, and pull
        pose["heading"] = lerp(2.7, 0.0, ramp(t, 10.9, 11.3)) + 1.9 * ramp(t, ON + 0.4, ON + 1.0)
        add_turn(pose, "Head", pitch=0.45 * up(t))
        return pose

    shot.actor(pip, K.person(at=pip_at, extra=pip_act, talk=[(6.1, 7.2)]))
    for i, (elf, (x, y)) in enumerate(zip(elves[1:], ((-7.0, -1.4), (7.0, -0.9), (-5.2, -2.6), (6.7, -5.6)))):
        def stand(pose, t, i=i):
            add_turn(pose, "Head", pitch=0.45 * up(t))
            pose_arms(pose, CHEER, up(t) * (0.5 + 0.5 * math.sin(6 * t + i)) * (i % 2))
            return pose
        shot.actor(elf, K.person(at=(x, y, 0), heading=facing((x, y), (0, 0.8)), extra=stand, look=lambda t, i=i: 0.5 * math.sin(0.6 * t + 2 * i) * (1 - up(t))))
    dog, tux = K.make_dog(), K.make_tuxedo()
    dog_at, tux_at = V((-2.3, -3.6, 0)), V((-3.5, -3.3, 0))
    shot.actor(dog, K.turkey_actor(at=dog_at, heading=1.35, seed=0.6, worry=lambda t: 0.3 - 0.9 * up(t), talk=[(14.2, 15.6)],
                                   look=lambda t: (-0.9 * pulse(t, 3.4, 10.4, 0.4) * (1 - up(t)), 0.45 * up(t)),
                                   extra=lambda pose, t: shiver(pose, t, 1 - up(t))))
    shot.actor(tux, K.person(at=tux_at, heading=1.3, extra=lambda pose, t: add_turn(pose, "Head", pitch=0.45 * up(t)),
                             look=lambda t: -0.9 * pulse(t, 3.4, 10.4, 0.4)))

    cam = lambda t: V((0.8, -8.8 + 1.0 * ramp(t, 0, 16), 1.2))
    K.check_clear("camera", cam, solids, 0, 16, radius=0.3)
    shot.camera(cam, (0, 5.5, 5.3), lens=18)
    shot.cut(0.0, 2.5, lambda t: V((0.9 - 1.2 * ramp(t, 0, 2.5), -4.9, 1.1)), (0, 0.8, 1.5), lens=22)
    shot.cut(2.5, 5.2, (4.0, -7.0, 1.4), off(k_way, 0, 0, 1.55), lens=30)
    shot.cut(5.2, 8.8, (1.5, -1.25, 1.5), (2.75, -3.35, 1.4), lens=28)
    shot.cut(8.8, 10.55, (-2.0, -1.45, 0.9), (-2.9, -3.45, 0.68), lens=35)
    shot.cut(10.55, ON, (3.7, -5.6, 1.2), (4.25, -3.3, 1.05), lens=30)
    shot.cut(13.4, 14.7, lambda t: V((0.5, -2.7 + 0.3 * ramp(t, 13.4, 14.7), 0.8)), (0, 0.75, 1.45), lens=24)
    shot.cut(14.7, 16.0, (-2.55, -1.7, 0.45), (-2.9, -3.45, 0.75), lens=30)


def shot_truce(shot):
    """Frost confesses: nobody has ever left a cookie out for a bear. Klaus gives him one, and a job."""
    TOSS, CATCH, CHEERS = 12.4, 12.8, 20.3
    ceremony_set(shot, True)
    solids = BASE_SOLIDS + PARKED_SOLIDS + MACHINE_SOLIDS + [BORER_SOLID, CRATER_SOLID]
    cheer = lambda t: ramp(t, CHEERS, CHEERS + 0.3)
    sad = lambda t: pulse(t, 2.6, 10.6, 0.5)
    bears = K.make_bears(6)
    sitting_bears(shot, bears, cheer=cheer, sad=sad, talk={2: [(7.8, 8.8)], 3: [(9.0, 9.9)]})
    frost = K.make_general()
    ribbon_general(frost)

    def frost_act(pose, t):
        pose = frost_sits(pose, t, up=pulse(t, 11.2, 13.0, 0.3) + 0.5 * ramp(t, 14.3, 14.8), down=sad(t) * (1 - ramp(t, 10.8, 11.3)))
        pose_arms(pose, dict(UpperArm_L=(0.9, 0, -0.5), UpperArm_R=(0.9, 0, 0.5)), pulse(t, 5.9, 7.6, 0.3))                        # "nobody"
        pose_arms(pose, CHEER, cheer(t) * (0.7 + 0.3 * math.sin(8 * t)))
        return pose

    shot.actor(frost, K.person(at=FROST_SEAT, heading=-math.pi / 2, extra=frost_act,
                               talk=[(2.8, 5.6), (5.9, 7.6), (CATCH - 0.25, CATCH), (CATCH + 0.1, 14.2), (18.2, 19.2)]))
    klaus = K.make_klaus()
    K.show(shot, hold_cookie(klaus, 0.14), start=10.7, end=TOSS)
    k_way = Path([(0, 1.8, -3.3), (10.6, 1.8, -3.3), (11.4, 0.95, -2.0), (22, 0.95, -2.0)], facing=2.0)
    K.check_clear("Klaus", k_way, solids, 0, 22, radius=0.4)

    def klaus_act(pose, t):
        if t < 10.6:
            pose["heading"] = 2.0
        gesture(pose, t, 0.3, 2.3, dict(UpperArm_L=(0.6, 0, -1.05), UpperArm_R=(0.6, 0, 1.05), ForeArm_L=(0, -1.2, 0), ForeArm_R=(0, 1.2, 0)))   # "walk me through it"
        pose_arms(pose, dict(UpperArm_R=(0.3, 0, 1.0), ForeArm_R=(0, 1.7, 0)), pulse(t, 10.2, 10.9, 0.2))                           # into his pouch
        pose_arms(pose, dict(UpperArm_R=(1.15 + 0.4 * pulse(t, TOSS - 0.15, TOSS + 0.2, 0.1), 0, 1.15)), pulse(t, 11.2, TOSS + 0.4, 0.25))   # holds it out, flicks it
        add_turn(pose, "Spine", pitch=-0.3 * pulse(t, 11.3, 13.4, 0.3))
        gesture(pose, t, 14.4, 16.3, dict(UpperArm_L=(0.3, 0, -0.45), UpperArm_R=(0.3, 0, 0.45)))                                     # "nine hundred miles"
        gesture(pose, t, 16.6, 18.0, dict(UpperArm_R=(1.3, 0, 1.2)))                                                                # offers his hand
        pose_arms(pose, CHEER, cheer(t) * 0.6)
        return pose

    shot.actor(klaus, K.person(k_way, extra=klaus_act, talk=[(0.3, 2.4), (11.4, 12.3), (14.4, 16.4), (16.6, 18.0), (19.3, 20.2)],
                               look=lambda t: 0.25 * math.sin(0.8 * t)))
    cookie = make_cookie(0.14)
    toss(shot, cookie, bone_point(klaus, "Hand_R", shot, TOSS), bone_point(frost, "Jaw", shot, CATCH), TOSS, CATCH, 0.45, spin=7, before=None, after=None)
    elves = K.make_elves(5)
    for i, (elf, (x, y)) in enumerate(zip(elves, ((3.85, -3.3), (-7.0, -1.4), (7.0, -0.9), (-5.2, -2.6), (6.0, -4.6)))):
        def stand(pose, t, i=i):
            pose_arms(pose, CHEER, cheer(t) * (0.6 + 0.4 * math.sin(7 * t + i)))
            pose["lift"] = pose.get("lift", 0.0) + 0.15 * cheer(t) * abs(math.sin(6 * t + i))
            pose_arms(pose, dict(UpperArm_R=(0.4, 0, -0.5), ForeArm_R=(0, 2.0, 0)), pulse(t, 6.4, 10.6, 0.4) * (i in (1, 4)))      # dabbing an eye
            return pose
        shot.actor(elf, K.person(at=(x, y, 0), heading=facing((x, y), (0, 0.8)), extra=stand, look=lambda t, i=i: 0.3 * math.sin(0.5 * t + 2 * i)))
    dog, tux = K.make_dog(), K.make_tuxedo()
    dog_at, tux_at = V((-2.3, -3.6, 0)), V((-3.5, -3.3, 0))

    def dog_act(pose, t):
        wipe = pulse(t, 9.4, 11.0, 0.25)                                               # a wing to his eye
        pose["Wing1_R"] = tuple(a + (b - a) * wipe for a, b in zip(pose["Wing1_R"], (0.5, 0.3, -1.1)))
        pose["fold"] = pose.get("fold", 0.0) * (1 - wipe)
        pose["lift"] = pose.get("lift", 0.0) + 0.2 * cheer(t) * abs(math.sin(6 * t))
        return pose

    shot.actor(dog, K.turkey_actor(at=dog_at, heading=1.35, seed=0.6, worry=lambda t: 0.2 + 0.7 * sad(t) - 0.8 * cheer(t), extra=dog_act,
                                   lids=lambda t: 0.4 * pulse(t, 9.4, 11.0, 0.25), look=lambda t: -0.5 * pulse(t, 0.2, 2.6, 0.3) + 0.7 * pulse(t, 10.2, 11.0, 0.2)))
    shot.actor(tux, K.person(at=tux_at, heading=1.3, talk=[(10.3, 10.9)], look=lambda t: -0.6 * pulse(t, 9.6, 11.0, 0.2),
                             extra=lambda pose, t: pose_arms(pose, dict(UpperArm_R=(0, 0, -0.9), ForeArm_R=(0, 1.5, 0)), pulse(t, 20.6, 22.0, 0.2))))   # tips his hat

    cam = lambda t: V((-1.2 + 1.6 * ramp(t, 0, 22), -7.4 - 0.8 * cheer(t), 1.6 + 1.4 * cheer(t)))
    K.check_clear("camera", cam, solids, 0, 22, radius=0.3)
    shot.camera(cam, lambda t: V((0.2, -0.4, 1.3 + 1.6 * cheer(t))), lens=28)
    shot.cut(2.6, 7.7, lambda t: V((0.55, -2.0 + 0.4 * ramp(t, 2.6, 7.7), 1.0)), (0.0, 0.65, 1.3), lens=35)
    shot.cut(7.7, 8.9, (-1.6, -1.3, 0.9), (-2.8, 0.87, 1.2), lens=35)
    shot.cut(8.9, 10.0, (1.6, -1.3, 0.9), (2.8, 0.87, 1.2), lens=35)
    shot.cut(10.0, 11.2, (-2.0, -1.45, 0.9), (-2.9, -3.45, 0.68), lens=35)
    shot.cut(11.2, 14.3, (-3.7, -1.95, 1.2), (0.4, -0.75, 1.3), lens=30)
    shot.cut(14.3, 18.1, (-0.55, -0.25, 1.75), (0.95, -2.0, 1.8), lens=35)
    shot.cut(18.1, CHEERS, (0.5, -1.7, 1.0), (0.0, 0.65, 1.3), lens=35)


def shot_medals(shot):
    """Klaus presents the agents with his highest honour: a fruitcake each. Salutes. Merry Christmas, Agent Dog."""
    GIVE, SALUTES = 4.0, 8.3
    ceremony_set(shot, True)
    solids = BASE_SOLIDS + PARKED_SOLIDS + MACHINE_SOLIDS + [BORER_SOLID, CRATER_SOLID]
    klaus = K.make_klaus()
    for side, hand in ((1, "Hand_L"), (-1, "Hand_R")):
        K.show(shot, stick_on(klaus, hand, lambda s, side=side: add_fruitcake(s, 0.0, 0.84 * side, 1.37), "Fruitcake"), end=GIVE)
    k_way = Path([(0, 0.0, -3.6), (1.6, 0.0, -3.6), (3.0, 0.0, -5.0), (14, 0.0, -5.0)], facing=-math.pi / 2)

    def klaus_act(pose, t):
        carry = 1 - ramp(t, GIVE, GIVE + 0.4)
        pose_arms(pose, dict(UpperArm_L=(0, -1.25, 0), UpperArm_R=(0, 1.25, 0)), carry)                  # a cake on each palm
        add_turn(pose, "Spine", pitch=-0.5 * pulse(t, 3.0, GIVE + 0.5, 0.4))
        gesture(pose, t, 6.0, 7.2, dict(UpperArm_L=(0.5, 0, -1.05), UpperArm_R=(0.5, 0, 1.05), ForeArm_L=(0, -1.3, 0), ForeArm_R=(0, 1.3, 0)))   # a shrug
        gesture(pose, t, SALUTES, 10.4, SALUTE)
        gesture(pose, t, 10.5, 12.0, dict(UpperArm_L=(0.4, 0, 0.3), UpperArm_R=(0.4, 0, -0.3)))           # arms wide: Merry Christmas
        return pose

    K.check_clear("Klaus", k_way, solids, 0, 14, radius=0.4)
    shot.actor(klaus, K.person(k_way, extra=klaus_act, talk=[(0.3, 3.4), (6.0, 7.2), (10.4, 12.0)], look=lambda t: -0.35 * pulse(t, 10.4, 12.0, 0.3)))
    dog, tux = K.make_dog(), K.make_tuxedo()
    dog_at, tux_at = V((-0.8, -6.6, 0)), V((0.8, -6.6, 0))
    K.show(shot, stick_on(dog, "Body", lambda s: add_fruitcake(s, 0.6, 0, 0.66), "DogCake"), start=GIVE)
    K.show(shot, stick_on(tux, "Chest", lambda s: add_fruitcake(s, 0.5, 0, 0.98), "TuxCake"), start=GIVE)

    def dog_act(pose, t):
        K.f1.turkey_present(pose, ramp(t, GIVE - 0.5, GIVE))
        k = pulse(t, SALUTES, 10.4, 0.2)
        pose["Wing1_L"] = tuple(a + (b - a) * k for a, b in zip(pose["Wing1_L"], (0.3, -0.2, 1.0)))
        shiver(pose, t, ramp(t, 12.0, 12.4))
        return pose

    shot.actor(dog, K.turkey_actor(at=dog_at, heading=math.pi / 2, seed=0.6, extra=dog_act, talk=[(4.6, 5.8), (12.2, 13.7)],
                                   worry=lambda t: -0.3 + 0.8 * pulse(t, 4.2, 7.4, 0.3), lids=lambda t: 0.35 * pulse(t, 4.4, 7.2, 0.3),
                                   look=lambda t: (0.0, -0.5 * pulse(t, 4.1, 5.0, 0.2)) if t < 7.3 else -0.8 * pulse(t, 7.3, 8.1, 0.2)))

    def tux_act(pose, t):
        pose_arms(pose, dict(UpperArm_L=(1.0, 0, -1.0), UpperArm_R=(1.0, 0, 1.0)), ramp(t, GIVE - 0.5, GIVE))
        gesture(pose, t, SALUTES, 10.4, dict(UpperArm_R=(0.2, 0, -0.95)))
        add_turn(pose, "Head", pitch=-0.3 * pulse(t, 4.2, 5.2, 0.2))
        return pose

    shot.actor(tux, K.person(at=tux_at, heading=math.pi / 2, extra=tux_act, talk=[(7.4, 8.0)], look=lambda t: 0.7 * pulse(t, 5.2, 6.0, 0.2)))

    # ---- the party behind them: bears (unwrapped, hired) and elves sharing the cookies
    bears = K.make_bears(6)
    for i, (bear, at) in enumerate(zip(bears, lineup(6))):
        hold_cookie(bear, 0.13)
        stick_on(bear, "Head", lambda s, i=i: add_bow(s, 0.0, 0, 1.83, 0.24, WRAPS[i % 6][1]), "PartyBow")

        def munch(pose, t, i=i):
            bite = 0.5 + 0.5 * math.sin(1.7 * t + 2 * i)
            pose_arms(pose, dict(UpperArm_R=(1.0, 0, 1.0), ForeArm_R=(0, 0.9 + 1.2 * bite, 0)), 1.0)
            pose_arms(pose, CHEER, pulse(t, 10.6, 12.6, 0.3) * (i % 2))
            return pose
        shot.actor(bear, K.person(at=at + V((0, -0.5 - 0.4 * (i % 2), 0)), heading=-math.pi / 2 + 0.5 * math.sin(2.2 * i), extra=munch,
                                  talk=[(0.4 * i + 2.5 * j, 0.4 * i + 2.5 * j + 1.2) for j in range(6)], look=lambda t, i=i: 0.6 * math.sin(0.7 * t + 1.9 * i)))
    frost = K.make_general()
    hard_hat(frost)
    hold_cookie(frost, 0.15)
    shot.actor(frost, K.person(at=(-1.5, 0.2, 0), heading=-0.9, talk=[(1.0, 2.6), (5.0, 6.4), (9.0, 10.2)], look=lambda t: 0.3 * math.sin(0.9 * t),
                               arms=lambda pose, t: pose_arms(pose, dict(UpperArm_R=(1.0, 0, 1.0), ForeArm_R=(0, 1.5 + 0.5 * math.sin(1.5 * t), 0),
                                                                         UpperArm_L=(0.9, 0.5, -0.9)), 1.0)))
    elves = K.make_elves(6)
    for i, (elf, (x, y)) in enumerate(zip(elves, ((0.2, -0.2), (-6.6, -0.9), (6.9, -0.6), (-4.2, -0.9), (4.3, -1.0), (2.0, 1.2)))):
        hold_cookie(elf, 0.16)
        shot.actor(elf, K.person(at=(x, y, 0), heading=(2.6 if i == 0 else math.pi / 2 + 0.6 * math.sin(3 * i)), talk=[(1.2 * i % 3 + 3.0 * j, 1.2 * i % 3 + 3.0 * j + 1.0) for j in range(5)],
                                 arms=lambda pose, t, i=i: pose_arms(pose, dict(UpperArm_R=(0.6, 0, -0.6 + 0.2 * math.sin(3 * t + i))) if i % 2 else
                                                                     dict(UpperArm_R=(1.0, 0, 1.0), ForeArm_R=(0, 1.9, 0)), 1.0),
                                 look=lambda t, i=i: 0.4 * math.sin(0.8 * t + i)))

    cam_a, cam_b = V((-5.6, -7.5, 1.4)), V((-8.6, -8.0, 6.0))
    cam = lambda t: cam_a.lerp(cam_b, ramp(t, 11.9, 14.0))
    K.check_clear("camera", cam, [b for b in solids if len(b) == 4] + [CRATER_SOLID], 0, 14, radius=0.3)
    shot.camera(cam, lambda t: V((0, -5.6, 1.15)).lerp(V((0, -1.0, 3.6)), ramp(t, 11.9, 14.0)), lens=28)
    shot.cut(2.2, GIVE, (0.25, -8.0, 0.9), (0.0, -4.9, 1.5), lens=28)
    shot.cut(GIVE, 5.9, (-1.5, -5.3, 0.7), (-0.75, -6.55, 0.62), lens=40)
    shot.cut(5.9, 7.3, (0.0, -6.9, 0.9), (0.0, -5.0, 1.85), lens=35)
    shot.cut(7.3, SALUTES - 0.1, (1.5, -5.3, 0.7), (0.78, -6.55, 0.66), lens=40)
    shot.cut(10.4, 11.9, (0.25, -8.0, 0.9), (0.0, -4.9, 1.6), lens=28)


# ============================================================ voice, sound ==
VOICE = {
    "raid_begins": ("The Borer breaks through", [
        (0.3, "SFX", "Snow falling. Sleigh bells, far away. An elf hums a carol."),
        (0.6, "NARRATOR", "Christmas Eve at Klaus Industries. All is calm."),
        (1.8, "SFX", "A deep rumble. The paving trembles."),
        (2.3, "ELF", "*(to the ground)* ...Hello?"),
        (2.6, "SFX", "CRASH. The Borer bursts out of the plaza, drill screaming."),
        (4.2, "NARRATOR", "All is no longer calm."),
        (6.0, "SFX", "BOOM: the Borer topples flat. Jingle-bell alarms start up."),
        (6.3, "DOG", "*(flung through the air)* I am a warm-weather BIIIRD!"),
        (7.0, "SFX", "Two thuds. A penguin slides on his belly."),
        (8.3, "TUXEDO", "We have arrived."),
        (9.0, "DOG", "*(shivering)* Noted."),
        (10.9, "FROST", "Commandos! Operation C-*(voice cracks)*-Cookie Jar is GO!"),
        (13.2, "BEAR", "After you."),
        (13.9, "BEAR", "No, no. After you."),
        (14.0, "ELF", "BEARS! Battle stations!"),
        (15.4, "DOG", "They're going for the vault."),
        (16.6, "TUXEDO", "Noted."),
    ]),
    "elf_defence": ("The elves fight back", [
        (0.3, "PIP", "*(megaphone)* Battle stations! This is NOT a drill!"),
        (2.4, "ELF", "It IS a drill, Pip."),
        (3.1, "ELF", "A really big one."),
        (3.3, "SFX", "FOOMP: a snowball cannon. SPLAT."),
        (4.1, "SFX", "FOOMP. SPLAT."),
        (4.6, "BEAR", "*(muffled, face full of snow)* Ow."),
        (5.0, "ELF", "Hey! Fuzzy! Want a cookie?"),
        (6.4, "BEAR", "Cookie?"),
        (6.7, "SFX", "A bear charges. An elf runs. Both vanish into a large machine."),
        (8.6, "SFX", "The Wrap-O-Matic 3000: whirring, tearing paper, sticky tape."),
        (10.2, "SFX", "DING!"),
        (11.4, "BEAR", "*(gift-wrapped, dazed)* ...Thank you."),
        (12.2, "ELF", "Next!"),
        (12.5, "NARRATOR", "The Wrap-O-Matic 3000. Ribbon included."),
        (15.0, "DOG", "Frost! He's sneaking off to the vault!"),
        (16.5, "TUXEDO", "Noted."),
        (17.0, "PIP", "*(megaphone)* Reload! And somebody fetch more ribbon!"),
        (18.4, "BEAR", "After you, Corporal."),
        (19.0, "BEAR", "I couldn't possibly."),
    ]),
    "vault_fight": ("The Cookie Vault", [
        (0.4, "SFX", "Heavy boots on snow. Alarm bells in the distance."),
        (0.6, "NARRATOR", "The Cookie Vault. Every cookie ever left out for Klaus."),
        (2.0, "SFX", "Keypad: beep, beep, beep."),
        (2.3, "FROST", "*(typing with one claw)* C... O... O..."),
        (3.3, "SFX", "A clunk, and the vault door swings open."),
        (4.7, "FROST", "*(awed, voice cracking)* The c-c-cookies."),
        (7.2, "DOG", "Paws off the cookies, General!"),
        (9.3, "FROST", "Out of my way, small bird."),
        (10.3, "SFX", "Peck. Peck. Peck."),
        (10.6, "FROST", "Ow! My boot!"),
        (11.2, "SFX", "Whoosh: a grapple hook. Clink."),
        (11.3, "TUXEDO", "Mine."),
        (11.8, "SFX", "A rope creaks, tighter and tighter."),
        (13.0, "SFX", "SNAP. The crate flies, lands and bursts. It rains cookies."),
        (14.1, "FROST", "*(wailing)* My c-c-COOKIES!"),
        (15.0, "SFX", "Dog pecks one up. Gobble."),
        (16.7, "DOG", "*(mouth full)* Evidence."),
        (18.6, "FROST", "Plan B! The sleigh!"),
        (19.9, "TUXEDO", "He's heading for the launch rail."),
        (20.8, "DOG", "*(mouth still full)* Mmf!"),
    ]),
    "sleigh_launch": ("The rocket sleigh", [
        (0.3, "SFX", "A very large bear running with a crate."),
        (1.0, "FROST", "*(panting)* Always have a Plan B."),
        (3.7, "FROST", "Hup!"),
        (4.6, "SFX", "The crate thuds onto the cargo deck."),
        (5.0, "DOG", "*(far off)* Stop that sleigh!"),
        (6.3, "FROST", "*(settling in)* Ooh. Heated seats."),
        (7.3, "SFX", "A big red button. Twin rockets light."),
        (7.7, "FROST", "So long, small bird!"),
        (8.4, "TUXEDO", "Grapple."),
        (8.6, "SFX", "Whoosh, clink: the hook catches the tail."),
        (9.2, "DOG", "Is this a good idea?"),
        (9.7, "TUXEDO", "No."),
        (10.0, "DOG", "*(yanked off his feet)* AAAAAH!"),
        (12.0, "SFX", "Rocket roar and sleigh bells, up the ramp and into the sky."),
        (14.2, "PIP", "They've taken the Q4 prototype!"),
        (15.3, "ELF", "It isn't even insured!"),
        (16.6, "DOG", "*(dangling)* I am a warm-weather BIRD!"),
        (18.4, "TUXEDO", "Noted. Climb."),
    ]),
    "sleigh_duel": ("Duel above the campus", [
        (0.2, "SFX", "Rockets, wind, sleigh bells. The aurora overhead."),
        (0.6, "FROST", "Mine! All mine! Every last c-*(crack)*-cookie!"),
        (2.0, "SFX", "Two thumps: a turkey and a penguin drop into the seats."),
        (2.6, "FROST", "*(roar)* STOWAWAYS!"),
        (3.8, "SFX", "Whoosh: a paw the size of a dustbin lid. And again."),
        (4.2, "DOG", "Missed!"),
        (5.6, "FROST", "Got you."),
        (6.4, "TUXEDO", "*(dangling by his hat, calm)* Noted."),
        (7.0, "FROST", "Any last words, penguin?"),
        (8.3, "TUXEDO", "Agent Dog. The big lever."),
        (9.4, "DOG", "This one?"),
        (9.9, "TUXEDO", "That one."),
        (10.4, "SFX", "Clunk. A ratchet. The cargo deck begins to tip."),
        (11.2, "FROST", "Uh oh."),
        (12.1, "FROST", "*(falling, fading)* C-c-cookieeeees!"),
        (14.4, "SFX", "FWUMP: a bear lands head-first in a snow pile. Then the crate: bonk."),
        (15.2, "ELF", "Special delivery."),
        (15.8, "TUXEDO", "Well pulled."),
        (16.5, "DOG", "Thanks. How do we land?"),
        (17.4, "TUXEDO", "...Noted."),
    ]),
    "tree_lighting": ("The tree lights up", [
        (0.3, "SFX", "Quiet. Snow. Ribbon creaking as large bears shift in their wrapping."),
        (0.6, "NARRATOR", "By midnight, order was restored. And gift-wrapped."),
        (3.0, "SFX", "Brisk footsteps: the chief executive arrives."),
        (5.2, "KLAUS", "Status report."),
        (6.1, "PIP", "Bears, sir. We wrapped them."),
        (7.4, "KLAUS", "Outstanding packaging."),
        (8.9, "KLAUS", "And you two were right. Let's take that offline."),
        (10.6, "KLAUS", "Pip. Light it."),
        (11.6, "SFX", "A big switch: clunk."),
        (11.8, "SFX", "Sparkle: red, gold, blue, and the star. A soft chime."),
        (12.6, "BEAR", "Oooooh."),
        (14.2, "DOG", "*(a warm sigh)* Finally. Something warm."),
    ]),
    "truce": ("No chimneys", [
        (0.3, "KLAUS", "General. Walk me through the business case."),
        (2.8, "FROST", "Every year the whole world leaves out c-cookies. Millions of them. All for you."),
        (5.9, "FROST", "Nobody has ever left a cookie out for a bear."),
        (7.8, "BEAR", "We have no chimneys."),
        (9.0, "BEAR", "We have no houses."),
        (9.6, "SFX", "A sniff. Somebody blows a nose like a foghorn."),
        (10.3, "TUXEDO", "*(quietly)* ...Noted."),
        (11.4, "KLAUS", "General. Have a cookie."),
        (12.8, "SFX", "Chomp."),
        (13.0, "FROST", "*(mouth full, voice cracking)* C-c-cookie."),
        (14.4, "KLAUS", "You tunnelled nine hundred miles in three days. I need that in my supply chain."),
        (16.6, "KLAUS", "Welcome to the Tunnelling Division."),
        (18.2, "FROST", "Do we get c-cookies?"),
        (19.3, "KLAUS", "And dental."),
        (20.3, "SFX", "Bears and elves cheer. Jingle bells."),
    ]),
    "medals": ("The highest honour", [
        (0.3, "KLAUS", "Agents. For services to Christmas: Klaus Industries' highest honour."),
        (4.0, "SFX", "Two plates are handed over. A hopeful chime."),
        (4.6, "DOG", "...It's a fruitcake."),
        (6.0, "KLAUS", "Seasonal. Non-refundable."),
        (7.4, "TUXEDO", "Noted."),
        (8.3, "SFX", "Three crisp salutes."),
        (10.4, "KLAUS", "Merry Christmas, Agent Dog."),
        (12.2, "DOG", "*(shivering)* Merry Christmas. Can we go inside now?"),
        (13.0, "SFX", "Sleigh bells. The party carries on under the tree."),
    ]),
}

SOUND = [   # (shot, seconds into shot, effect, volume 0-1, length in seconds or None)
    ("raid_begins", 0.0, "wind", 0.3, 18), ("raid_begins", 0.2, "sleigh_bells", 0.25, 2.2), ("raid_begins", 0.3, "steps_snow", 0.5, 1.6),
    ("raid_begins", 1.8, "rumble", 0.8, 1.0), ("raid_begins", 2.6, "crash", 1.0, None), ("raid_begins", 2.6, "ice_crack", 0.9, None),
    ("raid_begins", 2.7, "drill", 0.8, 3.4), ("raid_begins", 2.8, "engine", 0.6, 3.2), ("raid_begins", 3.2, "steps_snow", 0.5, 2.0),
    ("raid_begins", 5.3, "creak", 0.7, None), ("raid_begins", 6.0, "boom", 1.0, None), ("raid_begins", 6.1, "whoosh", 0.7, None),
    ("raid_begins", 6.4, "alarm_bells", 0.6, 11.6), ("raid_begins", 6.4, "fall", 0.6, 0.6), ("raid_begins", 7.0, "thud", 0.8, None),
    ("raid_begins", 7.1, "splat", 0.6, None), ("raid_begins", 7.2, "slide", 0.7, 0.9), ("raid_begins", 7.3, "steps_boot", 0.7, 6.0),
    ("raid_begins", 9.4, "growl", 0.5, None), ("raid_begins", 10.6, "sting", 0.6, None), ("raid_begins", 13.0, "steps", 0.5, 2.0),
    ("raid_begins", 13.1, "steps_snow", 0.4, 1.8), ("raid_begins", 14.0, "jingle", 0.5, None),
    ("elf_defence", 0.0, "alarm_bells", 0.35, 20), ("elf_defence", 0.0, "wind", 0.25, 20), ("elf_defence", 0.4, "steps_boot", 0.6, 4.0),
    ("elf_defence", 3.3, "snowball", 1.0, None), ("elf_defence", 3.55, "splat", 0.9, None), ("elf_defence", 4.0, "thud", 0.6, None),
    ("elf_defence", 4.1, "snowball", 1.0, None), ("elf_defence", 4.35, "splat", 0.9, None), ("elf_defence", 4.9, "whoosh", 0.4, None),
    ("elf_defence", 5.2, "splat", 0.6, None), ("elf_defence", 5.6, "whoosh", 0.4, None), ("elf_defence", 6.2, "snowball", 0.9, None),
    ("elf_defence", 6.45, "splat", 0.8, None), ("elf_defence", 6.6, "roar", 0.8, None), ("elf_defence", 6.6, "steps", 0.6, 2.2),
    ("elf_defence", 6.7, "steps_boot", 0.8, 1.9), ("elf_defence", 8.6, "wrap", 1.0, 1.7), ("elf_defence", 8.6, "hum", 0.5, 1.7),
    ("elf_defence", 9.75, "splat", 0.5, None), ("elf_defence", 10.2, "chime", 0.9, None), ("elf_defence", 10.3, "slide", 0.7, 1.1),
    ("elf_defence", 11.4, "jingle", 0.5, None), ("elf_defence", 11.6, "cheer", 0.4, 1.6), ("elf_defence", 12.8, "snowball", 0.9, None),
    ("elf_defence", 13.05, "splat", 0.8, None), ("elf_defence", 13.5, "thud", 0.5, None), ("elf_defence", 13.75, "splat", 0.6, None),
    ("elf_defence", 11.5, "steps_boot", 0.35, 8.0), ("elf_defence", 14.8, "sting", 0.6, None), ("elf_defence", 14.95, "splat", 0.5, None),
    ("elf_defence", 16.4, "steps", 0.6, 3.4), ("elf_defence", 16.5, "flap", 0.4, 1.0), ("elf_defence", 18.55, "splat", 0.6, None),
    ("vault_fight", 0.0, "alarm_bells", 0.2, 22), ("vault_fight", 0.0, "wind", 0.25, 22), ("vault_fight", 0.2, "steps_boot", 0.7, 1.6),
    ("vault_fight", 2.0, "beeps", 0.8, 1.0), ("vault_fight", 3.1, "click", 0.8, None), ("vault_fight", 3.2, "creak", 0.9, None),
    ("vault_fight", 3.3, "door", 0.8, None), ("vault_fight", 3.5, "chime", 0.5, None), ("vault_fight", 3.6, "steps_boot", 0.6, 1.9),
    ("vault_fight", 4.4, "steps", 0.5, 2.5), ("vault_fight", 6.0, "steps_boot", 0.5, 0.5), ("vault_fight", 6.9, "thud", 0.5, None),
    ("vault_fight", 7.6, "steps_boot", 0.7, 1.6), ("vault_fight", 9.7, "steps", 0.5, 0.5), ("vault_fight", 10.3, "click", 0.7, 0.9),
    ("vault_fight", 10.5, "thud", 0.6, 0.8), ("vault_fight", 11.2, "whoosh", 0.8, None), ("vault_fight", 11.45, "click", 0.9, None),
    ("vault_fight", 11.8, "creak", 0.8, 1.2), ("vault_fight", 12.0, "slide", 0.4, 1.0), ("vault_fight", 13.0, "crash", 0.7, None),
    ("vault_fight", 13.05, "thud", 0.7, None), ("vault_fight", 13.45, "crash", 1.0, None), ("vault_fight", 13.5, "jingle", 0.6, None),
    ("vault_fight", 13.9, "splat", 0.4, 1.2), ("vault_fight", 14.4, "bonk", 0.5, None), ("vault_fight", 15.0, "gobble", 0.8, 1.2),
    ("vault_fight", 16.0, "steps_boot", 0.7, 1.0), ("vault_fight", 17.4, "thud", 0.5, None), ("vault_fight", 17.7, "steps_boot", 0.9, 4.3),
    ("vault_fight", 19.8, "steps", 0.6, 2.2), ("vault_fight", 20.2, "flap", 0.4, 1.2),
    ("sleigh_launch", 0.0, "alarm_bells", 0.2, 20), ("sleigh_launch", 0.0, "wind", 0.3, 20), ("sleigh_launch", 0.0, "steps_boot", 0.9, 3.4),
    ("sleigh_launch", 2.6, "steps", 0.5, 4.2), ("sleigh_launch", 4.2, "whoosh", 0.5, None), ("sleigh_launch", 4.6, "thud", 0.9, None),
    ("sleigh_launch", 4.7, "steps_boot", 0.6, 0.6), ("sleigh_launch", 5.4, "whoosh", 0.5, None), ("sleigh_launch", 6.2, "thud", 0.7, None),
    ("sleigh_launch", 6.2, "creak", 0.6, None), ("sleigh_launch", 7.2, "click", 0.9, None), ("sleigh_launch", 7.3, "rocket", 1.0, 9.0),
    ("sleigh_launch", 7.6, "sleigh_bells", 0.7, 6.0), ("sleigh_launch", 7.6, "cart", 0.6, 5.9), ("sleigh_launch", 8.4, "whoosh", 0.7, None),
    ("sleigh_launch", 8.7, "click", 0.8, None), ("sleigh_launch", 10.0, "slide", 0.8, 2.0), ("sleigh_launch", 10.0, "squeak", 0.6, None),
    ("sleigh_launch", 12.0, "flap", 0.5, 1.4), ("sleigh_launch", 13.5, "whoosh", 1.0, None), ("sleigh_launch", 14.0, "sting", 0.5, None),
    ("sleigh_launch", 16.3, "rocket", 0.7, 3.7), ("sleigh_launch", 16.3, "sleigh_bells", 0.5, 3.7), ("sleigh_launch", 16.4, "flap", 0.5, 3.0),
    ("sleigh_duel", 0.0, "rocket", 0.6, 18), ("sleigh_duel", 0.0, "wind", 0.6, 18), ("sleigh_duel", 0.0, "sleigh_bells", 0.5, 18),
    ("sleigh_duel", 1.9, "thud", 0.6, None), ("sleigh_duel", 2.2, "thud", 0.6, None), ("sleigh_duel", 2.4, "sting", 0.5, None),
    ("sleigh_duel", 2.6, "roar", 1.0, None), ("sleigh_duel", 3.8, "whoosh", 0.8, None), ("sleigh_duel", 4.7, "whoosh", 0.8, None),
    ("sleigh_duel", 5.4, "squeak", 0.7, None), ("sleigh_duel", 6.0, "flap", 0.4, 1.4), ("sleigh_duel", 9.0, "steps", 0.4, 0.7),
    ("sleigh_duel", 10.4, "click", 1.0, None), ("sleigh_duel", 10.5, "creak", 0.9, None), ("sleigh_duel", 10.9, "cart", 0.6, 0.9),
    ("sleigh_duel", 11.4, "slide", 0.9, 0.7), ("sleigh_duel", 11.7, "thud", 0.6, None), ("sleigh_duel", 12.1, "fall", 1.0, 2.3),
    ("sleigh_duel", 14.4, "splat", 1.0, None), ("sleigh_duel", 14.4, "thud", 0.9, None), ("sleigh_duel", 14.9, "bonk", 0.9, None),
    ("sleigh_duel", 15.0, "creak", 0.5, None), ("sleigh_duel", 15.2, "cheer", 0.4, 1.2), ("sleigh_duel", 16.2, "jingle", 0.4, None),
    ("tree_lighting", 0.0, "wind", 0.25, 16), ("tree_lighting", 0.5, "creak", 0.4, None), ("tree_lighting", 1.0, "steps_boot", 0.6, 4.0),
    ("tree_lighting", 2.2, "creak", 0.3, None), ("tree_lighting", 6.0, "click", 0.4, None), ("tree_lighting", 10.9, "steps", 0.4, 0.5),
    ("tree_lighting", 11.6, "click", 1.0, None), ("tree_lighting", 11.8, "sparkle", 1.0, 2.2), ("tree_lighting", 11.8, "hum", 0.3, 4.0),
    ("tree_lighting", 12.1, "chime", 0.7, None), ("tree_lighting", 12.4, "chime", 0.7, None), ("tree_lighting", 12.8, "chime", 0.9, None),
    ("tree_lighting", 12.9, "sleigh_bells", 0.4, 3.0), ("tree_lighting", 13.2, "cheer", 0.4, 2.0),
    ("truce", 0.0, "wind", 0.2, 22), ("truce", 0.0, "hum", 0.15, 22), ("truce", 2.6, "creak", 0.3, None), ("truce", 9.6, "squeak", 0.5, None),
    ("truce", 9.8, "growl", 0.3, None), ("truce", 10.6, "steps_boot", 0.5, 0.9), ("truce", 12.4, "whoosh", 0.4, None),
    ("truce", 12.8, "gobble", 0.8, 1.2), ("truce", 16.6, "chime", 0.6, None), ("truce", 20.3, "cheer", 0.9, 1.7),
    ("truce", 20.3, "jingle", 0.7, None), ("truce", 20.6, "sleigh_bells", 0.6, 1.4), ("truce", 20.4, "thud", 0.4, 1.4),
    ("medals", 0.0, "wind", 0.2, 14), ("medals", 0.0, "cheer", 0.15, 14), ("medals", 1.6, "steps_boot", 0.5, 1.4),
    ("medals", 3.9, "click", 0.4, None), ("medals", 4.0, "chime", 0.7, None), ("medals", 4.5, "bonk", 0.4, None),
    ("medals", 8.3, "click", 0.7, None), ("medals", 8.4, "flap", 0.5, 0.4), ("medals", 8.5, "squeak", 0.4, None),
    ("medals", 10.4, "jingle", 0.6, None), ("medals", 11.9, "sleigh_bells", 0.6, 2.1), ("medals", 12.6, "chime", 0.5, None),
]
