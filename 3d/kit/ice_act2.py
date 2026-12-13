"""
SECRET AGENT TURKEY 3: UNDERCOVER ON ICE - ACT 2.

campus_wide, klaus_office, factory_floor, clue, snowmobile, glacier_approach.
Built by film3.py; REQUIRES ice_kit.py and the files it needs.

glacier_set(mood) builds the outside of the bears' glacier base ("twilight" here, "night" for act 3);
GLACIER_ENTRANCE, GLACIER_DRIFT, GLACIER_HIDE, GLACIER_SENTRIES and GLACIER_SOLIDS say where things are.
make_pip() returns Pip, the chief engineer elf (tall yellow hard hat, hi-vis bands, clipboard).
"""

import math, random
import bpy
from mathutils import Vector
import ice_kit as K
V = Vector

fs, f1 = K.fs, K.f1
ramp, pulse, add_turn, off = K.ramp, K.pulse, K.add_turn, K.off
Path, FPS = K.Path, K.FPS
HALF = math.pi / 2
WALL = (0.78, 0.80, 0.85, 1.0)
WOOD = (0.36, 0.23, 0.14, 1.0)
FLOOR = (0.30, 0.33, 0.39, 1.0)
NIGHT_BLUE = (0.13, 0.15, 0.22, 1.0)
GREEN = (0.10, 0.55, 0.20, 1.0)
ORANGE = (1.0, 0.55, 0.15, 1.0)


# ================================================================ helpers ==
def aim(a, b):
    """The heading from point a to point b."""
    return math.atan2(b[1] - a[1], b[0] - a[0])


def arm(pose, side, fwd=0.0, out=0.0, bend=0.0):
    """Pose one arm of a person: fwd swings it forward (1.4 = pointing ahead), out lifts it sideways
    (1 = level, more = overhead), bend folds the elbow."""
    down = 1.25 if side == "R" else -1.3
    pose["UpperArm_" + side] = (fwd, 0, down * (1 - out))
    pose["ForeArm_" + side] = (0, bend if side == "R" else -bend, 0)


def jump(pose, t, when, height=0.22, hold=0.9):
    """A person's fright: a hop with both arms flung out."""
    k = pulse(t, when, when + hold, 0.12)
    if k > 0.02:
        hop = math.sin(math.pi * min(max((t - when) / 0.4, 0.0), 1.0))
        pose["lift"] = pose.get("lift", 0.0) + height * hop
        arm(pose, "R", fwd=0.3 * k, out=0.7 * k, bend=1.1 * k)
        arm(pose, "L", fwd=0.3 * k, out=0.7 * k, bend=1.1 * k)
        add_turn(pose, "Head", pitch=0.15 * k)


def facing(path, turns):
    """heading(t) for someone on a path who also turns on the spot: turns = [(from, to, heading), ...]."""
    def heading(t):
        h = path.heading(t) if hasattr(path, "heading") else path
        for a, b, angle in turns:
            h += K.wrap_angle(angle - h) * ramp(t, a, b)
        return h
    return heading


def walk(points, speed, start=0.0, z=0.0, hold=40.0):
    """A Path along a polyline at a steady speed, beginning at time `start` (which may be negative)."""
    t, pts = start, []
    for i, p in enumerate(points):
        if i:
            t += math.dist(p, points[i - 1]) / speed
        pts.append((t, p[0], p[1], z))
    pts.append((t + hold, points[-1][0], points[-1][1], z))
    return Path(pts)


def shiver(pose, t, amount=1.0):
    """Dog is cold."""
    add_turn(pose, "Body", roll=0.045 * math.sin(38 * t) * amount)
    add_turn(pose, "Head", yaw=0.05 * math.sin(41 * t + 1) * amount)


def sign(text, at, size, colour, face="S"):
    """Text on a wall. face is the way the letters look: "S" is read by a camera looking north (+Y),
    "N" from the north side, "E" by a camera looking west, "W" by a camera looking east."""
    turn = {"S": 0.0, "E": HALF, "N": math.pi, "W": -HALF}[face]
    return fs.add_text(text, at, size, fs.flat_material("SignInk", colour), rotation=(HALF, 0, turn))


def blink(shot, obj, on):
    """Show an object only while on(t) is true."""
    size = tuple(obj.scale)
    for frame in range(1, round(shot.seconds * FPS) + 2):
        obj.scale = size if on(shot.story((frame - 1) / FPS)) else (0, 0, 0)
        obj.keyframe_insert("scale", frame=frame)
    for curve in obj.animation_data.action.fcurves:
        for key in curve.keyframe_points:
            key.interpolation = "CONSTANT"
    return obj


def carry(shot, obj, x_at, y, z, lo, hi):
    """Something riding a conveyor: at x_at(t), and only there at all between x=lo and x=hi."""
    for frame in range(1, round(shot.seconds * FPS) + 2):
        x = x_at(shot.story((frame - 1) / FPS))
        obj.location = (x, y, z)
        obj.scale = (1, 1, 1) if lo <= x <= hi else (0, 0, 0)
        obj.keyframe_insert("location", frame=frame)
        obj.keyframe_insert("scale", frame=frame)
    for curve in obj.animation_data.action.fcurves:
        if curve.data_path == "scale":
            for key in curve.keyframe_points:
                key.interpolation = "CONSTANT"
    return obj


def tilt(shot, who, pitch):
    """Tip a baked character nose-up by pitch(t) about its feet (a rider on a vehicle that pitches)."""
    curve = [c for c in who.animation_data.action.fcurves if c.data_path == "rotation_euler" and c.array_index == 1][0]
    for frame, film_time in fs.frames(shot.seconds):
        curve.keyframe_points.insert(frame, -pitch(shot.story(film_time)))


def drive(shot, obj, at, heading=0.0, pitch=0.0, roll=0.0):
    """Like K.mover, but pitch is nose-up about the thing's OWN side axis whatever its heading
    (K.mover pitches about the world Y axis, which is only right when heading is 0)."""
    fn = lambda v: v if callable(v) else (lambda t, v=v: v)
    at, heading, pitch, roll = fn(at), fn(heading), fn(pitch), fn(roll)
    obj.rotation_mode = "XYZ"
    for frame in range(1, round(shot.seconds * FPS) + 2):
        t = shot.story((frame - 1) / FPS)
        obj.location = V(at(t))
        obj.rotation_euler = (roll(t), -pitch(t), heading(t))
        obj.keyframe_insert("location", frame=frame)
        obj.keyframe_insert("rotation_euler", frame=frame)
    return obj


def clear(name, where, solids, start, end, radius=0.35):
    K.check_clear(name, where.at if hasattr(where, "at") else where, solids, start, end, radius)


def cam_clear(shot, solids, radius=0.2):
    """Check the master camera and every cutaway against the solids, while each is on screen."""
    spans = sorted((a, b) for a, b, *_ in shot.cutaways)
    position = shot.master[0]
    t, free = shot.t0, []
    for a, b in spans:
        if a > t:
            free.append((t, a))
        t = max(t, b)
    if t < shot.t1:
        free.append((t, shot.t1))
    for a, b in free:
        K.check_clear(f"{shot.name} master camera", position, solids, a, b - 0.05, radius)
    for i, (a, b, pos, *_) in enumerate(shot.cutaways):
        K.check_clear(f"{shot.name} cutaway {i + 1} ({a}-{b})", pos, solids, max(a, shot.t0), min(b, shot.t1) - 0.05, radius)


def make_pip(elf=None):
    """Pip, chief engineer: an elf in a tall yellow hard hat, hi-vis bands and a clipboard in the left hand."""
    pip = elf or K.make_elves(1)[0]
    kit = K.tm.Parts()
    head, chest, spine, hand = {"Head": 1.0}, {"Chest": 1.0}, {"Spine": 1.0}, {"Hand_L": 1.0}
    kit.blob((-0.04, 0, 1.80), (0.175, 0.165, 0.235), K.YELLOW, head)             # the hard hat swallows the elf hat
    K.ring(kit, (0.0, 0, 1.70), 0.19, 0.18, 0.028, K.YELLOW, head, 18)
    kit.blob((0.13, 0, 1.78), (0.02, 0.04, 0.03), K.TRIM, head)                   # lamp on the hat
    K.ring(kit, (0, 0, 1.30), 0.15, 0.205, 0.028, K.YELLOW, chest, 18)            # hi-vis bands
    K.ring(kit, (0, 0, 1.16), 0.155, 0.19, 0.028, K.YELLOW, spine, 18)
    kit.blob((0.03, 0.80, 1.30), (0.012, 0.09, 0.12), K.LEATHER, hand)            # clipboard
    kit.blob((0.045, 0.80, 1.30), (0.006, 0.075, 0.10), K.TRIM, hand)
    kit.to_object("PipKit", pip, fs.paint_material())
    pip.name = "Pip"
    pip.scale = (0.78,) * 3
    return pip


# ============================================================ campus_wide ==
RAIL_SOLID = (-17, 46, -25.0, -23.0)
CONTAINERS = [(x - 1.4, x + 1.4, y - 1.4, y + 1.4) for x, y in
              ((12, -30), (16, -14), (16, 28), (10, 30), (-10, -30), (-14, -14), (-14, 28), (-8, 30))]
PINES = [(19.5 * side - 1.5, 19.5 * side + 1.5, y - 1.5, y + 1.5) for side in (-1, 1) for y in (-28, -12, 28)]
BOOTH = (6.4, 8.8, -34.5, -32.1)


def shot_campus_wide(shot):
    """Twilight. Dog and Tuxedo walk in through the gate; the complex is enormous and everybody is busy."""
    K.campus_set("twilight", tree_lit=False)
    s = fs.Set()
    s.box((7.6, -33.3, 1.3), (2.4, 2.4, 2.6), K.TRIM)                              # gatehouse
    s.box((7.6, -33.3, 0.5), (2.5, 2.5, 1.0), K.SANTA_RED)
    s.box((7.6, -33.3, 2.75), (3.0, 3.0, 0.3), K.SANTA_RED, taper=(0.8, 0.8))
    s.box((7.6, -33.3, 2.98), (2.4, 2.4, 0.16), K.SNOW, taper=(0.7, 0.7))
    s.box((6.37, -33.3, 1.7), (0.08, 1.7, 1.0), K.STEEL_DARK)                      # window frame
    s.box((3.5, -34.6, 0.6), (0.45, 0.45, 1.2), K.STEEL_DARK)                      # barrier post
    s.box((3.5, -34.6, 1.25), (0.55, 0.55, 0.12), K.YELLOW)
    s.box((-3.5, -34.6, 0.5), (0.3, 0.3, 1.0), K.STEEL_DARK)                       # the rest the boom drops onto
    for x, text in ((-10.5, "ALL DELIVERIES\nVIA CHIMNEY"), (10.5, "DAYS TO\nCHRISTMAS: 2")):
        s.box((x, -36.56, 2.0), (5.2, 0.12, 1.9), K.SANTA_DARK)
        s.box((x, -36.6, 2.0), (4.9, 0.12, 1.6), K.TRIM)
        sign(text, (x, -36.68, 2.0), 0.5, K.SANTA_RED)
    s.build("GateHouse")
    K.glow_set(lambda g: g.box((6.34, -33.3, 1.7), (0.06, 1.4, 0.8), K.YELLOW), "BoothWindow", (1.0, 0.8, 0.45, 1), 1.6)
    K.glow_set(lambda g: g.ball((3.5, -34.6, 1.42), (0.12, 0.12, 0.12), GREEN), "GateLamp", (0.2, 1.0, 0.3, 1), 4.0)

    b = fs.Set()
    for i in range(8):
        b.box((0.45 + 0.84 * i, 0, 0), (0.84, 0.12, 0.16), K.CANDY if i % 2 else K.TRIM)
    b.box((-0.45, 0, 0), (0.6, 0.3, 0.4), K.STEEL_DARK)
    drive(shot, b.build("Boom"), (3.5, -34.6, 1.16), heading=math.pi, pitch=lambda t: 1.3 * pulse(t, 1.4, 8.6, 1.1))

    solids = K.CAMPUS_SOLIDS + CONTAINERS + PINES + [RAIL_SOLID, BOOTH]
    tux_path = Path([(0, -0.75, -42.0), (8.5, -0.75, -29.2), (30, -0.75, -29.2)])
    dog_path = Path([(0, 0.8, -43.2), (9.0, 0.8, -29.6), (30, 0.8, -29.6)])
    tower_top = V((0, 34, 30))
    dog, tux = K.make_dog(), K.make_tuxedo()

    def dog_extra(pose, t):
        shiver(pose, t, 0.5 + 0.5 * ramp(t, 13.5, 14.5))
        return pose

    shot.actor(dog, K.turkey_actor(dog_path, startle=12.6, extra=dog_extra, seed=0.3,
                                   look=lambda t: (-0.9 * pulse(t, 14.6, 17.5, 0.4), 0.55 * pulse(t, 6.0, 12.3, 0.8)),
                                   worry=lambda t: 0.3 + 0.5 * pulse(t, 12.6, 15.0),
                                   lids=lambda t: -0.35 * pulse(t, 8.6, 12.0, 0.5),
                                   talk=[(9.2, 10.4), (14.2, 15.5)]))
    shot.actor(tux, K.person(tux_path, waddle=0.2, talk=[(10.9, 11.8), (15.9, 16.8)],
                             look=lambda t: -0.8 * pulse(t, 14.4, 17.6, 0.4) + 0.5 * pulse(t, 12.4, 13.6, 0.2),
                             arms=lambda pose, t: add_turn(pose, "Head", pitch=0.3 * pulse(t, 7.0, 12.0, 0.8))))
    clear("campus_wide Tuxedo", tux_path, solids, 0, 18)
    clear("campus_wide Dog", dog_path, solids, 0, 18)

    elves = K.make_elves(9)
    guard_at = V((5.5, -32.0, 0))

    def guard_arms(pose, t):
        k = pulse(t, 1.2, 6.5, 0.4)
        arm(pose, "R", out=(1.25 + 0.2 * math.sin(7 * t)) * k, bend=0.5 * k)
        return pose

    shot.actor(elves[0], K.person(at=guard_at, heading=math.pi, arms=guard_arms, talk=[(4.6, 6.6)],
                                  look=lambda t: K.yaw_to(guard_at, math.pi, tux_path.at(t))))
    puller = walk([(-15.5, -27.0), (15.0, -27.0)], 5.2, start=10.2)

    def pull_arms(pose, t):
        arm(pose, "R", fwd=-0.7, bend=0.2)

    shot.actor(elves[1], K.person(puller, arms=pull_arms, lean=-0.2, talk=[(12.0, 13.6)]))
    clear("campus_wide sled elf", puller, solids, 0, 18)
    sl = fs.Set()
    for side in (-1, 1):
        sl.box((0, 0.42 * side, 0.06), (2.2, 0.08, 0.08), K.GOLD)
        sl.box((1.15, 0.42 * side, 0.16), (0.3, 0.08, 0.08), K.GOLD, taper=(0.5, 1))
    sl.box((0, 0, 0.2), (2.0, 0.95, 0.12), K.SANTA_RED)
    K.add_gift(sl, -0.55, 0, 0.26, 0.75, K.PINE, K.GOLD)
    K.add_gift(sl, 0.35, 0.05, 0.26, 0.6, (0.15, 0.3, 0.7, 1), K.TRIM, 0.3)
    K.add_gift(sl, -0.45, 0, 0.86, 0.45, K.CANDY, K.GOLD, 0.5)
    sl.stick((1.0, 0, 0.26), (1.85, 0, 0.72), 0.015, 0.015, K.LEATHER)                 # tow rope to his hand
    K.mover(shot, sl.build("GiftSled"), lambda t: puller.at(t) + V((-2.2, 0, 0)), 0.0)

    routes = [[(-20.5, 8.0), (-12, 1.6), (4, 1.6), (20.5, 10.0)], [(20.5, 10.8), (12, 0.2), (-4, 0.2), (-20.5, 7.2)],
              [(-1.5, 31.5), (-5, 14), (-5, -6), (-12, -21)], [(16.5, -19), (6, -10), (6, 12), (2, 31.5)]]
    for i, (route, start) in enumerate(((0, -4.0), (0, -15.0), (1, -1.0), (1, -11.5), (2, -3.0), (3, -6.0), (3, -17.0))):
        path = walk(routes[route], 1.7 + 0.08 * (i % 3), start)
        shot.actor(elves[2 + i], K.person(path, look=lambda t, i=i, path=path: 0.5 * math.sin(0.9 * t + i)
                                          + K.yaw_to(path.at(t), path.heading(t), tux_path.at(t)) * 0.4 * pulse(t, 9 + i % 3, 12 + i % 3)))
        clear(f"campus_wide commuter {i + 1}", path, solids, 0, 18, 0.3)
    for top in K.STACKS:
        shot.smoke(top, puffs=8, life=6.0, rise=12.0, size=4.5, drift=(1.6, 0.4, 0), colour=K.STEAM)
    shot.poof((0.5, -27.4, 0.2), 12.9, count=7, size=0.35, reach=1.2, colour=K.SNOW)
    K.add_snow(shot, (-34, 34, -58, 12), 2000, top=14.0)

    shot.camera(lambda t: V((2.6 - 1.0 * ramp(t, 0, 7) + 0.25 * max(0.0, t - 7), -50 + 4 * ramp(t, 0, 7), 3.0 + 10.5 * ramp(t, 0, 7))),
                lambda t: V((0, 10, 8.0 - 3.0 * ramp(t, 0, 7))), lens=28)
    shot.cut(4.4, 8.6, (1.6, -26.6, 0.9), lambda t: tux_path.at(t) + V((0.8, 0, 0.9)), lens=30)       # in through the gate
    shot.cut(8.6, 11.3, (1.3, -33.9, 1.1), lambda t: V((0, 8, 5.5 + 1.5 * ramp(t, 8.6, 11.3))), lens=20)   # it is enormous
    shot.cut(11.3, 14.1, (-5.6, -30.7, 1.0), (0.4, -28.6, 0.75), lens=35)                               # the sled
    shot.cut(14.1, 16.9, (0.15, -26.5, 0.95), (0.05, -29.4, 0.72), lens=38)                             # faces
    cam_clear(shot, solids)


# =========================================================== klaus_office ==
OFFICE = V((0, 35.8, 35.3))         # the middle of the office floor, on top of the headquarters tower


def W(x, y, z=0.0):
    """Office coordinates (x east, y north, z above the carpet) to the world."""
    return V((OFFICE.x + x, OFFICE.y + y, OFFICE.z + z))


def office_set(shot):
    """Klaus's top-floor office: glass wall over the plaza (south), charts (west), the naughty/nice
    servers (east), the door from the lift lobby (north). Returns the solids."""
    K.campus_set("twilight", tree_lit=False)
    s = fs.Set()
    s.box((0, 0.9, -0.06), (16.6, 9.8, 0.12), NIGHT_BLUE)                           # floor, lobby included
    s.box((0, 0, 4.06), (16.6, 8.0, 0.12), WALL)
    s.box((0, 0.3, 0.012), (7.4, 4.6, 0.02), K.TRIM)                                # carpet
    s.box((0, 0.3, 0.018), (7.0, 4.2, 0.02), K.SANTA_RED)
    for x0, x1 in ((-8.3, 3.4), (4.8, 8.3)):                                        # north wall, either side of the door
        s.box(((x0 + x1) / 2, 3.9, 2.0), (x1 - x0, 0.2, 4.0), WALL)
        s.box(((x0 + x1) / 2, 3.77, 0.5), (x1 - x0, 0.08, 1.0), WOOD)
        s.box(((x0 + x1) / 2, 3.76, 1.03), (x1 - x0, 0.1, 0.08), K.GOLD)
    s.box((4.1, 3.9, 3.2), (1.4, 0.2, 1.6), WALL)
    for x in (3.33, 4.87):
        s.box((x, 3.78, 1.25), (0.12, 0.1, 2.5), K.GOLD)
    s.box((4.1, 3.78, 2.47), (1.66, 0.1, 0.12), K.GOLD)
    s.box((4.1, 6.0, 2.0), (3.4, 0.2, 4.0), K.SANTA_DARK)                           # lift lobby
    for x in (2.5, 5.7):
        s.box((x, 4.95, 2.0), (0.2, 2.1, 4.0), K.SANTA_DARK)
    s.box((4.1, 4.95, 4.06), (3.4, 2.3, 0.12), WALL)
    for x in (3.62, 4.58):
        s.box((x, 5.87, 1.2), (0.92, 0.06, 2.4), K.STEEL)                           # lift doors
    s.box((4.1, 5.86, 2.5), (2.0, 0.08, 0.2), K.GOLD)
    for x in (-8.2, 8.2):
        s.box((x, 0, 2.0), (0.2, 8.0, 4.0), WALL)
    s.box((0, -3.9, 0.15), (16.6, 0.2, 0.3), K.STEEL_DARK)                          # the glass wall: sill, head, mullions
    s.box((0, -3.9, 3.85), (16.6, 0.2, 0.3), K.STEEL_DARK)
    for x in range(-8, 9, 2):
        s.box((x, -3.9, 2.0), (0.12, 0.14, 4.0), K.STEEL_DARK)
    # the desk
    s.box((0, -1.2, 0.83), (3.9, 1.5, 0.08), WOOD)
    s.box((0, -0.56, 0.42), (3.6, 0.08, 0.76), K.SANTA_RED)
    s.box((0, -0.51, 0.42), (3.6, 0.03, 0.1), K.GOLD)
    for x in (-1.75, 1.75):
        s.box((x, -1.2, 0.4), (0.12, 1.3, 0.8), NIGHT_BLUE)
    s.box((0, -0.62, 0.95), (1.0, 0.1, 0.16), K.GOLD)                               # name plate
    s.box((1.25, -1.45, 0.89), (0.3, 0.2, 0.04), K.GEAR)                            # monitor
    s.box((1.25, -1.45, 1.0), (0.06, 0.06, 0.2), K.GEAR)
    s.box((1.25, -1.45, 1.3), (0.9, 0.06, 0.55), K.GEAR)
    s.ball((-1.1, -1.0, 0.875), (0.24, 0.24, 0.015), K.TRIM)                        # cookies and milk
    for i in range(5):
        s.ball((-1.1 + 0.11 * math.cos(1.3 * i), -1.0 + 0.11 * math.sin(1.3 * i), 0.895 + 0.012 * i), (0.075, 0.075, 0.016), K.COOKIE)
    s.stick((-0.7, -1.0, 0.87), (-0.7, -1.0, 1.04), 0.045, 0.05, K.TRIM)
    s.box((0.55, -0.95, 0.91), (0.3, 0.2, 0.08), K.CANDY)                           # the red phone
    s.box((0.55, -0.95, 0.97), (0.34, 0.07, 0.05), K.CANDY)
    s.ball((-1.55, -1.5, 0.99), (0.13, 0.13, 0.13), K.LENS)                         # snow globe
    s.stick((-1.55, -1.5, 0.87), (-1.55, -1.5, 0.92), 0.12, 0.1, K.GOLD)
    s.stick((2.6, -2.75, 0), (2.6, -2.75, 0.45), 0.06, 0.06, K.STEEL)               # his chair, pushed aside
    s.box((2.6, -2.75, 0.5), (0.8, 0.8, 0.12), K.GEAR)
    s.box((2.6, -3.1, 1.2), (0.8, 0.12, 1.4), K.SANTA_DARK)
    # the naughty/nice servers along the east wall
    racks = [(-3.1, 0), (-1.75, 0), (-0.4, 0), (1.5, 1), (2.85, 1)]
    for y, kind in racks:
        s.box((7.6, y, 1.5), (0.9, 1.25, 3.0), K.GEAR)
        s.box((7.14, y, 1.5), (0.03, 1.05, 2.7), K.STEEL_DARK)
        s.box((7.6, y, 3.05), (0.95, 1.3, 0.1), K.CANDY if kind == 0 else GREEN)
    # production charts on the west wall
    s.box((-8.06, 0, 2.2), (0.08, 6.6, 3.2), K.STEEL_DARK)
    for y in (-2.7, -1.8, -0.9, 0.0, 0.9, 1.8, 2.7):
        s.box((-8.0, y, 0.95), (0.03, 0.02, 0.1), K.TRIM)
    # north wall: employee of the month (it is always him), cocoa, a little tree
    for i in range(5):
        x = -6.6 + 1.5 * i
        s.box((x, 3.76, 2.3), (1.0, 0.06, 1.2), K.GOLD)
        s.box((x, 3.73, 2.3), (0.84, 0.04, 1.04), (0.55, 0.75, 0.95, 1))
        s.ball((x, 3.71, 2.12), (0.26, 0.02, 0.22), K.SANTA_RED)
        s.ball((x, 3.70, 2.36), (0.15, 0.02, 0.17), K.TRIM)
        s.ball((x, 3.69, 2.42), (0.11, 0.02, 0.09), K.SKIN)
        s.ball((x, 3.69, 2.55), (0.13, 0.02, 0.09), K.SANTA_RED)
    s.box((-7.4, 3.2, 0.6), (0.7, 0.7, 1.2), K.TRIM)                                # cocoa dispenser
    s.stick((-7.4, 3.2, 1.2), (-7.4, 3.2, 1.9), 0.26, 0.26, (0.35, 0.2, 0.12, 1), 12)
    s.box((-7.4, 2.84, 0.9), (0.4, 0.04, 0.2), K.CANDY)
    K.add_tree(s, 1.9, 3.0, 2.4, snowy=False)
    K.add_gift(s, 1.0, 3.2, 0, 0.5, K.CANDY, K.GOLD, 0.3)
    K.add_gift(s, 1.5, 2.3, 0, 0.4, (0.15, 0.3, 0.7, 1), K.TRIM, 0.8)
    for x in (-4, 0, 4):
        s.box((x, 0, 3.97), (2.6, 0.7, 0.06), K.STEEL_DARK)
    room = s.build("KlausOffice")
    room.location = OFFICE

    def glow(name, rgba, strength, build):
        obj = K.glow_set(build, name, rgba, strength)
        obj.location = OFFICE
        return obj

    glow("OfficeCeiling", (1.0, 0.92, 0.8, 1), 2.5, lambda g: [g.box((x, 0, 3.93), (2.3, 0.5, 0.04), K.TRIM) for x in (-4, 0, 4)])
    glow("ChartScreen", (0.05, 0.12, 0.3, 1), 0.8, lambda g: g.box((-8.0, 0, 2.2), (0.06, 6.2, 2.8), K.ICE_DARK))
    glow("ChartBars", (1.0, 0.75, 0.2, 1), 1.6, lambda g: [g.box((-7.95, -2.4 + 0.62 * i, 1.15 + 0.5 * h), (0.05, 0.4, h), K.GOLD)
                                                             for i, h in enumerate((0.3, 0.45, 0.4, 0.6, 0.75, 0.7, 0.95, 1.9))])
    glow("ChartLine", (1.0, 0.2, 0.15, 1), 2.0, lambda g: [g.stick((-7.93, -2.4 + 0.62 * i, 2.0 + a), (-7.93, -1.78 + 0.62 * i, 2.0 + b), 0.03, 0.03, K.CANDY)
                                                             for i, (a, b) in enumerate(zip((0.0, 0.2, 0.1, 0.4, 0.5, 0.45, 0.8), (0.2, 0.1, 0.4, 0.5, 0.45, 0.8, 1.35)))])
    glow("Monitor", (0.3, 0.8, 1.0, 1), 1.2, lambda g: g.box((1.25, -1.49, 1.3), (0.8, 0.02, 0.45), K.LENS))
    glow("LobbyLight", (1.0, 0.85, 0.6, 1), 1.5, lambda g: g.box((4.1, 4.95, 3.96), (1.2, 0.8, 0.04), K.TRIM))
    for kind, rgba in ((0, (1.0, 0.12, 0.08, 1)), (1, (0.15, 1.0, 0.3, 1))):
        for phase in (0, 1):
            def leds(g, kind=kind, phase=phase):
                for y, k in racks:
                    if k == kind:
                        for row in range(10):
                            for col in range(5):
                                if (row * 3 + col * 7 + int(y * 10)) % 2 == phase:
                                    g.box((7.11, y - 0.4 + 0.2 * col, 0.4 + 0.25 * row), (0.03, 0.09, 0.06), K.TRIM)
            obj = glow(f"Leds{kind}{phase}", rgba, 4.0, leds)
            blink(shot, obj, lambda t, phase=phase, kind=kind: int(t * (3.1 + kind)) % 2 == phase or (kind == 0 and 9.4 < t < 11.4))
    sign("Q4 DELIVERABLES", W(-7.96, 0, 3.45), 0.3, K.TRIM, "E")
    sign("COOKIE VAULT: 98% FULL", W(-7.96, 0, 0.72), 0.2, K.YELLOW, "E")
    sign("NAUGHTY", W(7.1, -1.75, 3.45), 0.4, K.SANTA_RED, "W")
    sign("NICE", W(7.1, 2.2, 3.45), 0.4, GREEN, "W")
    sign("EMPLOYEE OF THE MONTH", W(-3.6, 3.74, 3.25), 0.24, K.SANTA_DARK, "S")
    sign("KLAUS  C.E.O.", W(0, -0.56, 0.95), 0.11, K.SANTA_DARK, "N")
    sign("COCOA", W(-7.4, 2.81, 0.9), 0.1, K.TRIM, "S")
    for x in (-4.5, 0.0, 4.5):
        K.add_lamp(W(x, 0.3, 3.4), 170, (1.0, 0.9, 0.78))
    K.add_lamp(W(4.1, 4.9, 3.2), 60, (1.0, 0.8, 0.6))
    local = [(-8.4, 8.4, 3.75, 6.2), (-8.4, 8.4, -4.2, -3.75), (-8.4, -8.0, -4, 4), (7.1, 8.4, -4, 4),
             (-1.95, 1.95, -1.95, -0.5), (2.2, 3.0, -3.2, -2.35), (-7.75, -7.05, 2.85, 3.55), (0.7, 2.6, 2.05, 3.75)]
    solids = [(a, b, c + OFFICE.y, d + OFFICE.y, OFFICE.z, OFFICE.z + 4.2) for a, b, c, d in local]
    solids[4] = solids[4][:4] + (OFFICE.z, OFFICE.z + 0.95)                                     # the desk is only desk-high
    solids[0] = (-8.4, 3.4, 3.75 + OFFICE.y, 4.05 + OFFICE.y, OFFICE.z, OFFICE.z + 4.2)        # north wall, split by the doorway
    solids.append((4.8, 8.4, 3.75 + OFFICE.y, 4.05 + OFFICE.y, OFFICE.z, OFFICE.z + 4.2))
    return solids


def shot_klaus_office(shot):
    """Klaus is on a call. He hears the warning, laughs, and points at his wall."""
    solids = office_set(shot)
    z = OFFICE.z
    oy = OFFICE.y
    klaus_path = Path([(0, -3.6, oy - 2.95, z), (2.3, -1.1, oy - 2.95, z), (4.6, -3.2, oy - 2.95, z), (5.1, -3.2, oy - 2.95, z),
                       (6.5, -0.3, oy - 2.55, z), (40, -0.3, oy - 2.55, z)])
    tux_path = Path([(0, 3.95, oy + 4.7, z), (2.7, 3.95, oy + 4.7, z), (3.7, 3.95, oy + 2.9, z), (4.6, 3.3, oy + 1.25, z), (6.2, -0.65, oy + 0.95, z), (40, -0.65, oy + 0.95, z)])
    dog_path = Path([(0, 4.45, oy + 5.4, z), (3.1, 4.45, oy + 5.4, z), (4.3, 4.3, oy + 2.9, z), (5.3, 3.7, oy + 1.45, z), (6.9, 0.75, oy + 1.05, z), (40, 0.75, oy + 1.05, z)])
    K.add_door(shot, W(3.4, 3.82, 0), 1.4, 2.4, 0.0, -1.85, [(2.5, 8.0)], colour=K.SANTA_DARK)
    klaus, dog, tux = K.make_klaus(), K.make_dog(), K.make_tuxedo()
    klaus_spot, tux_spot, dog_spot = klaus_path.at(30), tux_path.at(30), dog_path.at(30)
    k_head = facing(klaus_path, [(6.2, 6.9, HALF), (15.3, 15.9, -HALF + 0.5), (18.0, 18.7, HALF), (24.0, 24.7, -HALF - 0.3)])

    def klaus_act(pose, t):
        call = 1 - ramp(t, 4.8, 5.4) + ramp(t, 24.2, 24.8)
        if call > 0.01:                                            # one hand on the headset, the other conducting
            pose["UpperArm_L"] = (0.4 * call, 0, -1.3 + 1.0 * call)
            pose["ForeArm_L"] = (0, -2.2 * call, 0)
            arm(pose, "R", fwd=(0.8 + 0.35 * math.sin(5 * t)) * call, bend=0.7 * call)
        down = pulse(t, 7.3, 12.6, 0.5) + pulse(t, 18.6, 21.5, 0.5)                     # peering over the desk at them
        add_turn(pose, "Head", pitch=-0.42 * down)
        add_turn(pose, "Spine", pitch=-0.22 * pulse(t, 7.6, 12.4, 0.5))
        laugh = pulse(t, 13.5, 15.2, 0.25)
        if laugh > 0.01:
            pose["lift"] = 0.03 * abs(math.sin(11 * t)) * laugh
            add_turn(pose, "Head", pitch=0.3 * laugh)
            add_turn(pose, "Spine", pitch=0.12 * laugh)
            arm(pose, "R", fwd=0.5 * laugh, bend=1.5 * laugh)
            arm(pose, "L", fwd=0.5 * laugh, bend=1.5 * laugh)
        wall = pulse(t, 15.6, 18.0, 0.3)
        if wall > 0.01:
            arm(pose, "R", fwd=1.45 * wall, bend=0.0)
        wave = pulse(t, 20.0, 22.4, 0.3)
        if wave > 0.01:
            arm(pose, "R", fwd=0.7 * wave, out=0.3 * wave, bend=(0.9 + 0.5 * math.sin(9 * t)) * wave)
        door = pulse(t, 22.5, 24.0, 0.25)
        if door > 0.01:
            arm(pose, "L", fwd=0.5 * door, out=0.75 * door)
        pose["heading"] = k_head(t)
        return pose

    shot.actor(klaus, K.person(klaus_path, extra=klaus_act,
                               talk=[(0.8, 4.7), (6.0, 7.9), (13.6, 15.2), (15.6, 17.6), (20.0, 23.8)],
                               look=lambda t: -0.7 * (1 - ramp(t, 4.6, 5.2)) * math.cos(klaus_path.heading(t))
                               + 0.6 * math.sin(4.0 * t) * pulse(t, 6.0, 7.3, 0.2)))
    t_head = facing(tux_path, [(6.2, 6.8, -HALF)])

    def tux_act(pose, t):
        point = pulse(t, 8.6, 11.2, 0.3) + pulse(t, 18.0, 19.5, 0.3)
        arm(pose, "R", fwd=0.9 * point, out=0.2 * point)
        add_turn(pose, "Head", pitch=0.32 * ramp(t, 6.4, 7.2) * (1 - ramp(t, 24.4, 24.9)))
        pose["heading"] = t_head(t)
        return pose

    shot.actor(tux, K.person(tux_path, waddle=0.2, extra=tux_act, talk=[(8.6, 11.4), (18.0, 19.6), (25.0, 25.6)],
                             look=lambda t: -0.9 * pulse(t, 24.6, 26.5, 0.3)))
    d_head = facing(dog_path, [(6.9, 7.5, -HALF)])

    def dog_act(pose, t):
        shiver(pose, t, 0.6)
        f1.turkey_present(pose, 0.55 * pulse(t, 12.0, 13.3, 0.25))
        pose["heading"] = d_head(t)
        return pose

    shot.actor(dog, K.turkey_actor(dog_path, extra=dog_act, seed=0.6, talk=[(11.8, 13.2), (24.0, 24.8)],
                                   look=lambda t: (0.9 * ramp(t, 23.6, 24.2) - 0.7 * pulse(t, 16.0, 17.8, 0.3),
                                                   0.45 * ramp(t, 7.2, 8.0) * (1 - ramp(t, 23.6, 24.2))),
                                   worry=lambda t: 0.3 + 0.6 * pulse(t, 13.5, 20.0, 0.5),
                                   lids=lambda t: 0.4 * ramp(t, 23.4, 24.0)))
    aide_at = W(-6.7, 0.5)
    aide = K.make_elves(1)[0]

    def aide_act(pose, t):
        busy = 1 - pulse(t, 9.2, 13.4, 0.3)
        arm(pose, "R", fwd=1.1 * busy, out=(0.4 + 0.25 * math.sin(2.3 * t)) * busy, bend=0.5 * busy)
        arm(pose, "L", fwd=0.5, bend=1.3)
        jump(pose, t, 9.6)
        pose["heading"] = math.pi - 2.4 * pulse(t, 9.4, 13.4, 0.4)
        return pose

    shot.actor(aide, K.person(at=aide_at, heading=math.pi, extra=aide_act))
    for name, path in (("Klaus", klaus_path), ("Tuxedo", tux_path), ("Dog", dog_path)):
        clear("klaus_office " + name, path, solids, 0, 26, 0.3)
    snow = K.add_snow(shot, (-22, 22, 16, 31.5), 900, top=9.0)
    lift = bpy.data.objects.new("SnowLift", None)
    bpy.context.collection.objects.link(lift)
    lift.location = (0, 0, 29.0)
    snow.parent = lift

    shot.camera(lambda t: W(6.5, -0.3 - 0.8 * ramp(t, 0, 26), 1.7), W(-1.2, -0.7, 1.15), lens=24)
    shot.cut(0.0, 2.7, lambda t: W(1.6 - 0.5 * ramp(t, 0, 2.7), 1.2, 1.7), lambda t: klaus_path.at(t) + V((0, 0, 1.55)), lens=30)   # on a call
    shot.cut(2.7, 5.2, W(0.3, -0.15, 1.05), lambda t: W(3.6, 3.2, 0.6).lerp(tux_path.at(t) + V((0, 0, 0.55)), ramp(t, 3.4, 4.6)), lens=30)   # the door
    shot.cut(5.2, 8.5, W(0.15, 0.2, 1.15), lambda t: klaus_path.at(t) + V((0, 0, 1.6)), lens=28)                                                       # he towers
    shot.cut(8.5, 11.6, W(1.45, -1.75, 1.95), W(0.05, 1.0, 0.55), lens=40)                                                   # the warning
    shot.cut(11.6, 13.4, W(1.9, -0.15, 0.9), W(0.75, 0.8, 0.88), lens=38)                                                  # a very big drill
    shot.cut(13.4, 15.4, W(-2.7, -0.1, 1.4), W(-0.3, -2.55, 1.55), lens=32)                                                    # ho ho no
    shot.cut(16.4, 17.9, W(1.3, -3.4, 2.3), (0, -36, 2.5), lens=105)                                                          # we have a wall
    shot.cut(17.9, 19.8, W(-1.7, -0.2, 0.85), W(-0.65, 0.95, 0.82), lens=55)                                                 # under it
    shot.cut(23.9, 26.1, W(1.55, -0.75, 1.15), W(0.0, 1.0, 0.75), lens=32)                                                   # noted
    shot.label("KLAUS", lambda t: klaus_path.at(t) + V((0, 0, 1.95)), 5.5, 8.4, character=True, size=0.22, rise=0.45, arrow=0.22)
    cam_clear(shot, solids, 0.12)


# ========================================================== factory_floor ==
BELT_Y, BELT_Z, BELT_SPEED = 2.0, 0.55, 1.6
BELT_STOP = 16.6
MACHINE = (3.0, 7.0)                # the wrapping machine spans these x


def belt_travel(t):
    """How far the conveyor has moved by time t (Pip hits the emergency stop at BELT_STOP)."""
    return BELT_SPEED * (t if t < BELT_STOP else BELT_STOP + 0.25 * (1 - math.exp(-(t - BELT_STOP) / 0.25)))


def add_toy(s, kind):
    if kind == 0:                                                   # teddy
        brown = (0.55, 0.36, 0.2, 1)
        s.ball((0, 0, 0.2), (0.17, 0.17, 0.2), brown)
        s.ball((0, 0, 0.47), (0.13, 0.13, 0.12), brown)
        for side in (-1, 1):
            s.ball((0, 0.1 * side, 0.57), (0.05, 0.05, 0.05), brown)
            s.ball((0.12, 0.13 * side, 0.08), (0.09, 0.06, 0.06), brown)
        s.ball((0.11, 0, 0.45), (0.05, 0.05, 0.04), K.TRIM)
    elif kind == 1:                                                 # beach ball
        s.ball((0, 0, 0.25), (0.25, 0.25, 0.25), K.CANDY)
        s.ball((0, 0, 0.25), (0.256, 0.256, 0.09), K.TRIM)
    elif kind == 2:                                                 # robot
        s.box((0, 0, 0.24), (0.26, 0.3, 0.3), K.STEEL)
        s.box((0, 0, 0.5), (0.2, 0.22, 0.18), K.LENS)
        for side in (-1, 1):
            s.box((0, 0.19 * side, 0.26), (0.08, 0.06, 0.22), K.STEEL_DARK)
            s.box((0, 0.08 * side, 0.05), (0.1, 0.08, 0.1), K.STEEL_DARK)
        s.stick((0, 0, 0.59), (0, 0, 0.7), 0.01, 0.01, K.CANDY)
    elif kind == 3:                                                 # train
        s.box((0, 0, 0.16), (0.5, 0.24, 0.16), GREEN)
        s.box((-0.14, 0, 0.32), (0.2, 0.24, 0.2), K.CANDY)
        s.stick((0.14, 0, 0.24), (0.14, 0, 0.42), 0.05, 0.07, K.GEAR)
        for x in (-0.15, 0.15):
            for side in (-1, 1):
                s.stick((x, 0.13 * side, 0.08), (x, 0.15 * side, 0.08), 0.08, 0.08, K.GOLD, 10)
    else:                                                           # drum
        s.stick((0, 0, 0.04), (0, 0, 0.34), 0.22, 0.22, (0.15, 0.3, 0.7, 1), 12)
        s.stick((0, 0, 0.0), (0, 0, 0.05), 0.235, 0.235, K.GOLD, 12)
        s.stick((0, 0, 0.33), (0, 0, 0.38), 0.235, 0.235, K.GOLD, 12)


def factory_set(shot):
    """Toy Line One: a conveyor running east through the Wrap-O-Matic. Returns the solids."""
    s = fs.Set()
    s.box((0, 0, -0.06), (31, 17, 0.12), FLOOR)
    s.box((0, 0, 8.06), (31, 17, 0.12), (0.5, 0.53, 0.6, 1))
    for y in (-8.2, 8.2):
        s.box((0, y, 4.0), (31, 0.4, 8.0), WALL)
        s.box((0, y * 0.975, 0.7), (31, 0.1, 1.4), K.SANTA_DARK)
        s.box((0, y * 0.974, 1.45), (31, 0.12, 0.1), K.TRIM)
    for x in (-15.2, 15.2):
        s.box((x, 0, 4.0), (0.4, 17, 8.0), WALL)
        s.box((x * 0.985, 0, 0.7), (0.1, 17, 1.4), K.SANTA_DARK)
    for x in range(-12, 13, 6):                                     # pillars and roof trusses
        s.box((x, 7.8, 4.0), (0.5, 0.5, 8.0), K.STEEL)
        s.box((x, -7.8, 4.0), (0.5, 0.5, 8.0), K.STEEL)
        s.box((x, 0, 7.5), (0.3, 16, 0.4), K.STEEL_DARK)
        s.stick((x, 0, 7.5), (x, 0, 6.3), 0.03, 0.03, K.GEAR)
        s.stick((x, 0, 6.3), (x, 0, 5.9), 0.12, 0.5, K.SANTA_RED, 12)             # lamp shades
    s.box((-15.0, -0.6, 1.5), (0.14, 2.2, 3.0), K.STEEL_DARK)                      # the door they came in by
    s.box((-14.96, -0.6, 1.5), (0.14, 1.9, 2.8), K.SANTA_RED)
    for x0, x1 in ((-11.0, MACHINE[1] + 5.0),):                                    # conveyor frame, legs, yellow lines
        s.box(((x0 + x1) / 2, BELT_Y, 0.36), (x1 - x0, 1.2, 0.3), K.STEEL_DARK)
        s.box(((x0 + x1) / 2, BELT_Y, BELT_Z - 0.03), (x1 - x0, 1.0, 0.06), K.GEAR)
        for side in (-1, 1):
            s.box(((x0 + x1) / 2, BELT_Y + 0.58 * side, 0.5), (x1 - x0, 0.06, 0.12), K.YELLOW)
            s.box(((x0 + x1) / 2, BELT_Y + 1.25 * side, 0.004), (x1 - x0 + 2, 0.1, 0.01), K.YELLOW)
        x = x0 + 0.4
        while x < x1:
            for side in (-1, 1):
                s.box((x, BELT_Y + 0.5 * side, 0.12), (0.1, 0.1, 0.24), K.STEEL)
            x += 1.5
    s.box((-11.8, BELT_Y, 0.9), (1.8, 1.8, 1.8), K.STEEL)                          # the hopper toys arrive from
    s.box((-11.8, BELT_Y, 1.9), (1.4, 1.4, 0.3), K.STEEL_DARK, taper=(1.5, 1.5))
    s.stick((-11.8, BELT_Y, 2.0), (-11.8, BELT_Y + 1.0, 8.0), 0.45, 0.45, K.STEEL)
    s.box((12.9, BELT_Y, 1.0), (2.0, 2.0, 2.0), K.PINE)                            # and the chute presents leave by
    s.box((12.9, BELT_Y, 2.1), (2.1, 2.1, 0.2), K.GOLD)
    s.stick((12.9, BELT_Y, 2.2), (12.9, BELT_Y + 2.0, 8.0), 0.5, 0.5, K.STEEL)
    # the Wrap-O-Matic: a tunnel over the belt
    x0, x1 = MACHINE
    mid, length = (x0 + x1) / 2, x1 - x0
    for y in (BELT_Y - 0.95, BELT_Y + 0.95):
        s.box((mid, y, 1.3), (length, 0.5, 2.6), K.SANTA_RED)
        s.box((mid, y + (0.26 if y > BELT_Y else -0.26), 1.3), (length * 0.6, 0.03, 0.5), K.TRIM)
    s.box((mid, BELT_Y, 2.85), (length, 2.4, 1.3), K.SANTA_RED)
    s.box((mid, BELT_Y, 3.55), (length + 0.3, 2.7, 0.14), K.GOLD)
    for x in (x0 - 0.35, x1 + 0.35):                                               # hoods over the mouths
        s.box((x, BELT_Y, 2.3), (0.7, 1.9, 0.14), K.STEEL_DARK)
    for x in (x0 + 0.9, x1 - 0.9):                                                 # ribbon spools on top
        s.stick((x, BELT_Y - 0.5, 4.1), (x, BELT_Y + 0.5, 4.1), 0.45, 0.45, K.GOLD if x < mid else K.TRIM, 14)
        for side in (-1, 1):
            s.box((x, BELT_Y + 0.62 * side, 3.9), (0.12, 0.08, 0.6), K.STEEL_DARK)
    s.stick((mid, BELT_Y + 0.6, 3.6), (mid, BELT_Y + 0.6, 5.2), 0.2, 0.2, K.STEEL, 10)   # steam pipe
    s.stick((mid, BELT_Y + 0.6, 5.2), (mid, BELT_Y + 0.6, 5.4), 0.2, 0.3, K.STEEL_DARK, 10)
    s.box((mid, BELT_Y - 1.23, 1.6), (1.6, 0.06, 0.9), K.STEEL_DARK)               # control panel
    s.box((8.3, 0.95, 0.55), (0.25, 0.25, 1.1), K.YELLOW)                          # emergency stop post
    s.ball((8.3, 0.86, 1.15), (0.16, 0.12, 0.16), K.CANDY)
    for i in range(7):                                                             # hazard stripes at the intake
        s.box((x0 - 1.6 + 0.24 * i, BELT_Y - 1.6, 0.005), (0.12, 0.6, 0.01), K.YELLOW if i % 2 else K.GEAR)
    # north wall: tall windows, the shelves of finished presents; south wall: lockers
    for x in range(-13, 14, 3):
        if abs(x - 12) > 2 and abs(x + 12) > 2:
            K.add_gift(s, x, 7.2, 0.0, 0.9, (K.CANDY, K.PINE, (0.15, 0.3, 0.7, 1))[x % 3], K.GOLD, 0.2 * x)
            K.add_gift(s, x + 0.9, 7.3, 0.0, 0.6, (K.PINE, (0.15, 0.3, 0.7, 1), K.CANDY)[x % 3], K.TRIM, 0.5)
    for i in range(12):
        x = -9.5 + 1.0 * i
        s.box((x, -7.75, 1.1), (0.9, 0.5, 2.2), (K.ELF_GREEN, K.ELF_RED)[i % 2])
        s.box((x, -7.49, 1.6), (0.5, 0.03, 0.12), K.STEEL_DARK)
    s.box((-3.0, 7.95, 5.6), (4.5, 0.1, 1.6), K.TRIM)                              # the incident board
    s.box((-3.0, 7.97, 5.6), (4.8, 0.1, 1.9), K.SANTA_DARK)
    s.box((9.0, 7.95, 5.6), (4.4, 0.1, 1.2), K.SANTA_RED)
    s.box((3.0, -7.95, 4.6), (5.0, 0.1, 1.2), K.TRIM)
    s.build("ToyFactory")
    sign("DAYS WITHOUT\nINCIDENT", (-3.85, 7.86, 5.75), 0.34, K.SANTA_DARK)
    sign("TOY LINE 1", (9.0, 7.86, 5.6), 0.55, K.TRIM)
    sign("WRAP-O-MATIC 9000", (mid, BELT_Y - 1.23, 2.75), 0.3, K.GOLD)
    sign("TOUCH NOTHING", (3.0, -7.88, 4.6), 0.5, K.SANTA_RED, "N")

    def windows(g):
        for x in range(-13, 14, 3):
            g.box((x, 7.97, 3.4), (2.0, 0.08, 2.0), K.ICE)
            g.box((x, -7.97, 6.3), (2.0, 0.08, 1.2), K.ICE)
    K.glow_set(windows, "FactoryWindows", (0.5, 0.42, 0.75, 1), 1.3)
    K.glow_set(lambda g: [g.ball((x, 0, 5.85), (0.3, 0.3, 0.12), K.TRIM) for x in range(-12, 13, 6)], "FactoryBulbs", (1.0, 0.9, 0.7, 1), 6.0)
    K.glow_set(lambda g: g.box((mid, BELT_Y, 2.17), (length - 0.4, 1.2, 0.05), ORANGE), "Heater", (1.0, 0.45, 0.1, 1), 5.0)
    K.glow_set(lambda g: [g.box((mid - 0.5 + 0.25 * i, BELT_Y - 1.27, 1.45 + 0.25 * (i % 2)), (0.12, 0.03, 0.12), K.TRIM) for i in range(5)],
               "PanelButtons", (0.2, 1.0, 0.4, 1), 3.0)
    fs.add_lighting((0.05, 0.05, 0.09, 1), 1.0, (0.3, 0.4, -0.85), 0.9, (1.0, 0.92, 0.85))
    for x in range(-12, 13, 6):
        K.add_lamp((x, -0.5, 5.6), 700, (1.0, 0.9, 0.75))
    K.add_lamp((mid, BELT_Y, 1.9), 60, (1.0, 0.5, 0.15))
    K.add_lamp((x0 - 1.2, BELT_Y, 1.8), 90, (1.0, 0.5, 0.15))
    return [(-15.4, 15.4, 7.6, 8.4), (-15.4, 15.4, -8.4, -7.4), (-15.4, -15.0, -8, 8), (15.0, 15.4, -8, 8),
            (-12.7, 13.9, BELT_Y - 0.6, BELT_Y + 0.6), (x0, x1, BELT_Y - 1.2, BELT_Y + 1.2), (8.17, 8.43, 0.82, 1.08)]


def shot_factory_floor(shot):
    """Pip shows off the line. Dog finds the only warm place in the Arctic: the intake of the wrapping machine."""
    solids = factory_set(shot)
    mid = (MACHINE[0] + MACHINE[1]) / 2
    slot = 11                                                       # Dog takes the place of toy number 11
    spacing, land = 1.75, 7.8

    def slot_x(i, t):
        return 3.0 - spacing * i + belt_travel(t)

    for i in range(26):
        if i == slot:
            continue
        toy = fs.Set()
        add_toy(toy, i % 5)
        carry(shot, toy.build(f"Toy{i}"), lambda t, i=i: slot_x(i, t), BELT_Y, BELT_Z, -10.9, mid - 0.4)
        gift = fs.Set()
        K.add_gift(gift, 0, 0, 0, 0.5 + 0.05 * (i % 3), (K.CANDY, GREEN, (0.15, 0.3, 0.7, 1), K.GOLD)[i % 4], (K.GOLD, K.TRIM, K.TRIM, K.CANDY)[i % 4], 0.3 * i)
        carry(shot, gift.build(f"Gift{i}"), lambda t, i=i: slot_x(i, t), BELT_Y, BELT_Z, mid - 0.4, 12.0)
    bars = fs.Set()
    for i in range(46):
        bars.box((-10.8 + 0.5 * i, 0, 0), (0.06, 0.98, 0.012), K.GEAR_GREY)
    belt = bars.build("BeltBars")
    K.mover(shot, belt, lambda t: V((belt_travel(t) % 0.5, BELT_Y, BELT_Z + 0.004)))

    dog, tux = K.make_dog(), K.make_tuxedo()
    elves = K.make_elves(7)
    pip = make_pip(elves[0])
    dog_walk = Path([(0, -12.6, 0.1), (4.6, -4.5, 0.45), (40, -4.5, 0.45)])
    hop0, ride0 = 7.1, land
    inside = (MACHINE[0] - slot_x(slot, 0)) / BELT_SPEED                 # when Dog reaches the mouth
    wrapped = (mid - 0.4 - slot_x(slot, 0)) / BELT_SPEED                 # ... and when the box closes round him
    out = (MACHINE[1] - slot_x(slot, 0)) / BELT_SPEED

    def dog_at(t):
        if t < hop0:
            return dog_walk.at(t)
        seat = V((slot_x(slot, max(t, ride0)), BELT_Y, BELT_Z))
        if t < ride0:
            k = (t - hop0) / (ride0 - hop0)
            return dog_walk.at(hop0).lerp(seat, k) + V((0, 0, 0.55 * math.sin(math.pi * k)))
        return seat

    def dog_act(pose, t):
        pose = f1.startled(pose, t, 10.9, 0.75)                                   # "the what?" - then he ducks
        shiver(pose, t, 0.8 * (1 - ramp(t, 7.8, 9.0)))
        f1.turkey_present(pose, 0.5 * pulse(t, 8.2, 11.2, 0.4))                   # warming his wings at the glow
        if hop0 <= t < ride0:                                                    # the hop: wings out
            pose["fold"] = 0.0
            for side, sn in K.SIDES:
                pose[f"Wing1_{sn}"] = (0.2, 0.0, 0.6 * side)
        pose["at"] = dog_at(t)
        pose["heading"] = aim(dog_walk.at(0), dog_walk.at(4.6)) * (1 - ramp(t, 4.6, 5.4)) + 0.45 * ramp(t, 4.6, 5.4) * (1 - ramp(t, hop0, ride0))
        return pose

    shot.actor(dog, K.turkey_actor(dog_walk, extra=dog_act, seed=0.2,
                                   crouch=lambda t: 0.4 * pulse(t, 11.6, wrapped, 0.3),
                                   talk=[(6.8, 7.5), (8.7, 9.3), (10.4, 10.8), (19.2, 20.6)],
                                   look=lambda t: (-1.6 * pulse(t, 10.0, 11.5, 0.3) - 1.0 * pulse(t, 17.4, 21.0, 0.4), 0.0),
                                   worry=lambda t: 0.5 - 0.9 * pulse(t, 7.8, 10.0, 0.4) + 0.5 * pulse(t, 10.0, 12.5) - 0.8 * ramp(t, 18.5, 19.2),
                                   lids=lambda t: 0.6 * pulse(t, 8.4, 9.9, 0.3) + 0.5 * ramp(t, 16.8, 17.6)))
    box = fs.Set()
    box.box((-0.05, 0, 0.37), (1.25, 0.95, 0.74), GREEN)
    box.box((-0.05, 0, 0.37), (1.27, 0.16, 0.76), K.GOLD)
    box.box((-0.42, 0, 0.37), (0.16, 0.97, 0.76), K.GOLD)
    for side in (-1, 1):
        box.ball((-0.42, 0.11 * side, 0.78), (0.08, 0.12, 0.07), K.GOLD)
    box.box((0.3, -0.49, 0.5), (0.3, 0.02, 0.2), K.TRIM)                           # gift tag
    wrap = K.mover(shot, box.build("DogBox"), lambda t: V((slot_x(slot, t), BELT_Y, BELT_Z)))
    blink(shot, wrap, lambda t: t >= wrapped)

    pip_spot = V((-2.3, -0.5, 0))
    pip_run = Path([(0, *pip_spot.xy), (10.0, *pip_spot.xy), (15.9, 8.3, 0.3), (40, 8.3, 0.3)])

    def pip_act(pose, t):
        show = pulse(t, 1.0, 3.6, 0.4)
        arm(pose, "R", fwd=0.2 * show, out=0.85 * show)                          # "the line!"
        board = pulse(t, 5.6, 9.4, 0.4)                                           # nose in the clipboard
        arm(pose, "L", fwd=0.9 * board + 0.3, bend=1.3 * board + 0.3)
        add_turn(pose, "Head", pitch=-0.4 * board)
        jump(pose, t, 9.5, hold=0.7)
        press = pulse(t, 16.2, 17.0, 0.2)
        if press > 0.01:
            arm(pose, "R", fwd=1.2 * press, bend=0.3)
        sigh = ramp(t, 20.6, 21.2)
        add_turn(pose, "Head", pitch=-0.3 * sigh)
        add_turn(pose, "Spine", pitch=-0.12 * sigh)
        pose["heading"] = facing(pip_run, [(0, 0.01, math.pi * 0.92), (5.6, 6.2, 2.4), (9.5, 9.9, 0.0), (16.0, 16.4, HALF), (17.6, 18.2, 0.9)])(t)
        return pose

    shot.actor(pip, K.person(pip_run, extra=pip_act, talk=[(0.8, 3.6), (4.0, 6.4), (9.6, 10.4), (20.8, 21.9)]))
    tux_path = Path([(0, -12.2, -1.5), (4.2, -5.9, -1.4), (9.6, -5.9, -1.4), (15.3, 9.2, -1.4), (16.5, 10.2, 0.55), (40, 10.2, 0.55)])
    shot.actor(tux, K.person(tux_path, waddle=0.2, talk=[(17.6, 18.9)],
                             extra=lambda pose, t: pose.__setitem__("heading", facing(tux_path, [(16.5, 17.0, 1.1)])(t)),
                             look=lambda t: K.yaw_to(tux_path.at(t), tux_path.heading(t), dog_at(t)) * pulse(t, 7.0, 16.0, 0.4)))
    workers = [(-9.3, 3.5), (-6.9, 3.5), (-0.4, 3.5), (1.6, 3.5), (8.3, 3.6), (12.3, 4.0)]
    for i, (x, y) in enumerate(workers):
        spot = V((x, y, 0))

        def work(pose, t, i=i, x=x):
            near = pulse(t, 7.6, 20.0, 0.3) * max(0.0, 1 - abs(dog_at(t).x - x) / 5.0)
            beat = 0.5 + 0.5 * math.sin(9.0 * t + 1.7 * i)
            arm(pose, "R", fwd=(0.7 + 0.6 * beat) * (1 - near), bend=(1.1 - 0.7 * beat) * (1 - near))
            arm(pose, "L", fwd=0.8 * (1 - near), bend=0.9 * (1 - near))
            add_turn(pose, "Spine", pitch=-0.18 * (1 - near))
            if i in (2, 3):
                jump(pose, t, inside + 0.1 * i)
            if i in (4, 5):
                jump(pose, t, out + 0.3 + 0.2 * (i - 4))
            return pose

        shot.actor(elves[1 + i], K.person(at=spot, heading=-HALF, extra=work, talk=[(15.2, 17.2)] if i == 4 else (),
                                          look=lambda t, spot=spot: K.yaw_to(spot, -HALF, dog_at(t)) * pulse(t, 7.6, 20.5, 0.3)
                                          * max(0.0, 1 - abs(dog_at(t).x - spot.x) / 6.0)))
    clear("factory_floor Dog on foot", dog_walk, solids, 0, hop0)
    clear("factory_floor Pip", pip_run, solids, 0, 22, 0.3)
    clear("factory_floor Tuxedo", tux_path, solids, 0, 22, 0.3)

    def jiggle(t):
        k = pulse(t, inside, out, 0.2)
        return V((0.05 * math.sin(31 * t) * k, 0.04 * math.sin(37 * t) * k, 0.04 * abs(math.sin(23 * t)) * k))

    top = fs.Set()
    top.box((0, 0, 0.3), (1.6, 1.0, 0.6), K.STEEL)
    top.box((0, 0, 0.66), (1.2, 0.7, 0.12), K.GOLD)
    for side in (-1, 1):
        top.ball((0.25 * side, 0, 0.82), (0.26, 0.12, 0.14), K.CANDY)                  # the bow on top
    K.mover(shot, top.build("WrapHead"), lambda t: V((mid, BELT_Y - 0.6, 3.62)) + jiggle(t))
    lamp = K.glow_set(lambda g: g.ball((mid, BELT_Y - 0.6, 4.72), (0.2, 0.2, 0.2), K.CANDY), "WrapAlarm", (1.0, 0.1, 0.05, 1), 9.0)
    blink(shot, lamp, lambda t: inside < t < out + 0.4 and int(t * 6) % 2 == 0)
    shot.smoke((mid, BELT_Y + 0.6, 5.45), 0.0, None, puffs=5, life=2.0, rise=1.6, size=0.4, colour=K.STEAM)
    shot.poof((MACHINE[0], BELT_Y, 1.6), inside + 0.5, count=8, size=0.4, reach=1.3, colour=K.STEAM)
    shot.poof((MACHINE[1], BELT_Y, 1.6), out - 0.2, count=8, size=0.4, reach=1.3, colour=K.STEAM)
    blink(shot, sign("364", (-1.75, 7.86, 5.6), 0.8, K.SANTA_RED), lambda t: t < BELT_STOP + 0.6)
    blink(shot, sign("0", (-1.75, 7.86, 5.6), 0.9, K.SANTA_RED), lambda t: t >= BELT_STOP + 0.6)

    cx = lambda t: -4.6 + (min(dog_at(max(t, ride0)).x, 8.6) + 4.6) * ramp(t, ride0, ride0 + 1.6)
    shot.camera(lambda t: V((cx(t) - 0.6, -5.3, 2.0)), lambda t: V((cx(t) + 0.6, 1.6, 1.1)), lens=32)
    shot.cut(0.0, 3.0, lambda t: V((-13.6 + 0.8 * ramp(t, 0, 3), -5.4, 5.6)), (-2.0, 1.2, 0.4), lens=22)          # the line
    shot.cut(3.0, 6.4, (-5.0, -1.1, 1.05), pip_spot + V((0, 0, 1.2)), lens=28)                                     # Pip
    shot.cut(6.4, 8.6, (-3.3, 4.6, 1.35), lambda t: dog_at(t) + V((0, 0, 0.6)), lens=32)                          # ooh, warm
    shot.cut(11.2, inside + 1.1, (-1.4, 0.75, 1.75), lambda t: V((min(dog_at(t).x, 3.4), BELT_Y, 1.1)), lens=35)  # the intake
    shot.cut(out - 0.5, 16.3, (11.2, 5.3, 1.45), lambda t: V((min(dog_at(t).x, 9.4) - 0.5, BELT_Y, 1.0)), lens=32)       # gift-wrapped
    shot.cut(18.9, 20.7, (11.9, -0.5, 1.75), lambda t: dog_at(t) + V((0.1, 0, 0.5)), lens=38)                     # leave me
    shot.cut(20.7, 22.1, (-1.5, -1.5, 2.6), (-3.0, 7.9, 5.6), lens=55)                                             # the board
    shot.label("PIP", f1.head_of(pip_spot, 1.55), 3.2, 6.2, character=True, size=0.2, rise=0.3, arrow=0.18)
    cam_clear(shot, solids + [(x - 0.3, x + 0.3, y - 0.3, y + 0.3) for x, y in workers])


# =================================================================== clue ==
HOLE = V((3.2, 1.6, 0))
HOLE_R = 1.15


def warehouse_set(shot):
    """Warehouse nine, by the Cookie Vault: the round steel door (north), racks of presents, and a very
    neat round hole in the floor. Returns (solids, lamps that swing)."""
    s = fs.Set()
    gap = 1.45
    for centre, size in (((-11.2 + (HOLE.x - gap + 11.2) / 2, 0.5, -0.06), (HOLE.x - gap + 11.2, 15.6, 0.12)),
                         ((HOLE.x + gap + (11.2 - HOLE.x - gap) / 2, 0.5, -0.06), (11.2 - HOLE.x - gap, 15.6, 0.12)),
                         ((HOLE.x, (-7.3 + HOLE.y - gap) / 2, -0.06), (2 * gap, HOLE.y - gap + 7.3, 0.12)),
                         ((HOLE.x, (8.3 + HOLE.y + gap) / 2, -0.06), (2 * gap, 8.3 - HOLE.y - gap, 0.12))):
        s.box(centre, size, FLOOR)
    for i in range(24):                                             # the rim, the shaft, and the dark below
        a = 2 * math.pi * i / 24
        c, sn = math.cos(a), math.sin(a)
        s.box((HOLE.x + (HOLE_R + 0.48) * c, HOLE.y + (HOLE_R + 0.48) * sn, -0.055), (0.96, 1.0, 0.12), FLOOR, a)
        s.box((HOLE.x + (HOLE_R + 0.08) * c, HOLE.y + (HOLE_R + 0.08) * sn, -0.04), (0.16, 0.34, 0.1), K.ICE, a)
        s.box((HOLE.x + (HOLE_R + 0.2) * c, HOLE.y + (HOLE_R + 0.2) * sn, -2.6), (0.4, 0.42, 5.0), K.ICE_DARK if i % 2 else (0.06, 0.13, 0.26, 1), a)
    s.box((HOLE.x, HOLE.y, -5.0), (3.4, 3.4, 0.2), K.INK)
    s.box((0, 0.5, 7.06), (22.6, 15.8, 0.12), (0.45, 0.48, 0.55, 1))
    for y in (-7.3, 8.3):
        s.box((0, y, 3.5), (22.6, 0.4, 7.0), WALL)
        s.box((0, y - 0.21 * (1 if y > 0 else -1), 0.6), (22.6, 0.06, 1.2), K.PINE)
    for x in (-11.2, 11.2):
        s.box((x, 0.5, 3.5), (0.4, 15.6, 7.0), WALL)
        s.box((x * 0.981, 0.5, 0.6), (0.06, 15.6, 1.2), K.PINE)
    for x in (-7.5, 0, 7.5):
        s.box((x, 0.5, 6.7), (0.35, 15.6, 0.5), K.STEEL_DARK)
    # the Cookie Vault door
    vx, vz = -1.0, 2.7
    s.box((vx, 8.05, 3.0), (7.0, 0.3, 6.0), K.STEEL_DARK)
    s.stick((vx, 8.0, vz), (vx, 7.75, vz), 2.75, 2.75, K.GEAR_GREY, 28)
    s.stick((vx, 7.8, vz), (vx, 7.5, vz), 2.3, 2.3, K.STEEL, 28)
    s.stick((vx, 7.55, vz), (vx, 7.42, vz), 1.85, 1.85, (0.5, 0.55, 0.62, 1), 28)
    for i in range(12):
        a = 2 * math.pi * i / 12
        s.ball((vx + 2.08 * math.cos(a), 7.5, vz + 2.08 * math.sin(a)), (0.11, 0.08, 0.11), K.GOLD)
        s.ball((vx + 2.53 * math.cos(a + 0.26), 7.74, vz + 2.53 * math.sin(a + 0.26)), (0.09, 0.06, 0.09), K.STEEL_DARK)
    for i in range(6):                                              # the wheel
        a = math.pi * i / 6
        s.stick((vx - 0.9 * math.cos(a), 7.3, vz - 0.9 * math.sin(a)), (vx + 0.9 * math.cos(a), 7.3, vz + 0.9 * math.sin(a)), 0.045, 0.045, K.GOLD)
    for i in range(20):
        a0, a1 = 2 * math.pi * i / 20, 2 * math.pi * (i + 1) / 20
        s.stick((vx + 0.9 * math.cos(a0), 7.3, vz + 0.9 * math.sin(a0)), (vx + 0.9 * math.cos(a1), 7.3, vz + 0.9 * math.sin(a1)), 0.06, 0.06, K.GOLD)
    s.stick((vx, 7.45, vz), (vx, 7.22, vz), 0.2, 0.16, K.GOLD, 12)
    for side in (-1, 1):                                            # hinges and bolts
        s.box((vx + 2.9 * side, 7.8, vz), (0.7, 0.3, 0.5), K.STEEL_DARK)
    s.box((vx, 7.86, 6.25), (5.4, 0.12, 0.9), K.SANTA_DARK)
    s.box((2.5, 7.82, 1.4), (0.5, 0.12, 0.7), K.GEAR)               # keypad
    for i in range(10):                                             # hazard stripes on the floor
        s.box((vx - 2.7 + 0.6 * i, 6.9, 0.005), (0.3, 0.7, 0.01), K.YELLOW if i % 2 else K.GEAR)
    # racks of presents, east and west; crates and a pallet truck to the south
    colours = (K.CANDY, K.PINE, (0.15, 0.3, 0.7, 1), K.GOLD, GREEN)
    rng = random.Random(9)
    for side in (-1, 1):
        x = 10.3 * side
        for y in (-6.2, -3.0, 0.2, 3.4, 6.6):
            s.box((x - 0.65 * side, y, 3.0), (0.1, 0.1, 6.0), K.STEEL_DARK)
            s.box((x + 0.55 * side, y, 3.0), (0.1, 0.1, 6.0), K.STEEL_DARK)
        for zz in (0.25, 1.75, 3.25, 4.75):
            s.box((x, 0.2, zz), (1.4, 13.0, 0.1), K.STEEL)
            y = -5.8
            while y < 6.3:
                size = rng.uniform(0.6, 1.0)
                if rng.random() < 0.85:
                    K.add_gift(s, x, y, zz + 0.05, size, rng.choice(colours), rng.choice((K.GOLD, K.TRIM)), rng.uniform(-0.2, 0.2))
                y += size + rng.uniform(0.3, 0.7)
    for x, y, high in ((-6.5, -6.0, 3), (-5.2, -6.1, 2), (-3.9, -6.0, 1), (6.0, -6.1, 2), (7.3, -6.0, 3)):
        for k in range(high):
            s.box((x, y, 0.55 + 1.1 * k), (1.1, 1.1, 1.1), K.PLANK, 0.1 * k)
            s.box((x, y - 0.56, 0.55 + 1.1 * k), (0.8, 0.02, 0.4), K.TRIM, 0.1 * k)
    s.box((0.5, -7.05, 2.0), (4.4, 0.12, 4.0), K.STEEL)             # roller shutter
    for k in range(13):
        s.box((0.5, -6.98, 0.3 + 0.3 * k), (4.4, 0.04, 0.05), K.STEEL_DARK)
    s.box((-8.0, 4.5, 0.12), (1.3, 1.1, 0.14), K.PLANK)             # a pallet of cookie tins by the vault
    for i in range(6):
        s.stick((-8.35 + 0.35 * (i % 3), 4.3 + 0.4 * (i // 3), 0.19), (-8.35 + 0.35 * (i % 3), 4.3 + 0.4 * (i // 3), 0.5), 0.16, 0.16, K.CANDY if i % 2 else K.GOLD, 12)
    # big polite paw prints, hole to vault and back
    for i in range(9):
        k = i / 8
        px, py = HOLE.x - 1.5 - 2.6 * k, HOLE.y + 1.2 + 3.6 * k
        for lane, back in ((0.0, 0), (0.95, 1)):
            x, y = px + lane + 0.3 * (i % 2), py + 0.25 * lane + 0.2 * (i % 2)
            s.ball((x, y, 0.004), (0.2, 0.26, 0.006), K.ICE)
            for toe in (-0.14, 0.0, 0.14):
                s.ball((x + toe - (0.1 if back else -0.1) * 0.5, y + (-0.3 if back else 0.3), 0.004), (0.06, 0.07, 0.006), K.ICE)
    # the bears' apology
    bx, by = 1.1, -0.5
    for dx in (-0.36, 0.36):
        s.box((bx + dx, by, 0.15), (0.06, 0.3, 0.3), K.YELLOW)
    s.box((bx, by, 0.72), (1.2, 0.06, 0.86), K.YELLOW)
    s.box((bx, by - 0.035, 0.72), (1.08, 0.02, 0.74), K.TRIM)
    s.ball((HOLE.x + 0.45, HOLE.y - 1.32, 0.03), (0.14, 0.1, 0.05), K.FUR_SHADE)      # a little fur left behind
    s.build("Warehouse")
    sign("COOKIE VAULT", (vx, 7.78, 6.25), 0.55, K.GOLD)
    sign("AUTHORISED SANTAS ONLY", (vx, 7.39, 4.0), 0.17, K.SANTA_DARK)
    sign("SORRY ABOUT\nTHE FLOOR", (bx, by - 0.05, 0.86), 0.13, K.SANTA_DARK)
    sign("regards, THE BEARS", (bx, by - 0.05, 0.47), 0.085, K.SANTA_DARK)
    sign("COOKIE CRATES - THIS WAY UP", (0.5, -6.95, 4.4), 0.26, K.SANTA_DARK, "N")
    K.glow_set(lambda g: g.box((HOLE.x, HOLE.y, -4.8), (3.0, 3.0, 0.1), K.LENS), "HoleGlow", (0.1, 0.35, 0.8, 1), 0.5)
    K.glow_set(lambda g: [g.box((2.38 + 0.12 * (i % 3), 7.75, 1.2 + 0.14 * (i // 3)), (0.07, 0.03, 0.07), K.TRIM) for i in range(9)],
               "Keypad", (0.2, 1.0, 0.4, 1), 4.0)
    fs.add_lighting((0.04, 0.045, 0.08, 1), 1.0, (0.3, 0.4, -0.85), 0.6, (0.9, 0.92, 1.0))
    swing = []
    for x, y in ((-5.0, 1.0), (2.0, 3.6), (4.5, -3.2)):
        K.add_lamp((x, y, 4.3), 800, (1.0, 0.9, 0.72))
        h = fs.Set()
        h.stick((0, 0, 0), (0, 0, -1.6), 0.02, 0.02, K.GEAR)
        h.stick((0, 0, -1.6), (0, 0, -2.0), 0.1, 0.5, K.PINE, 12)
        shade = h.build("HangingLamp")
        bulb = K.glow_set(lambda g: g.ball((0, 0, -2.02), (0.22, 0.22, 0.1), K.TRIM), "HangingBulb", (1.0, 0.9, 0.7, 1), 7.0)
        swing.append(((x, y, 6.45), shade, bulb))
    K.add_lamp((HOLE.x, HOLE.y, -2.5), 25, (0.3, 0.7, 1.0))
    solids = [(-11.5, 11.5, 7.2, 8.6), (-11.5, 11.5, -7.6, -6.9), (-11.5, -9.5, -7, 8), (9.5, 11.5, -7, 8),
              (HOLE.x - HOLE_R, HOLE.x + HOLE_R, HOLE.y - HOLE_R, HOLE.y + HOLE_R),
              (bx - 0.6, bx + 0.6, by - 0.15, by + 0.15), (-7.1, -3.3, -6.7, -5.4), (5.4, 7.9, -6.7, -5.4), (-8.7, -7.3, 3.9, 5.1)]
    return solids, swing


def shot_clue(shot):
    """The warehouse. A hole that should not be there, a tremor, a tuft of white fur. "Bears." """
    solids, swing = warehouse_set(shot)
    quake0, quake1 = 8.9, 10.8
    rattle = lambda t: pulse(t, quake0, quake1, 0.3)
    for (x, y, z), shade, bulb in swing:
        roll = lambda t, x=x: 0.28 * math.sin(6.0 * t + x) * ramp(t, quake0, quake0 + 0.4) * math.exp(-max(0.0, t - quake1) / 2.2)
        K.mover(shot, shade, (x, y, z), roll=roll)
        K.mover(shot, bulb, (x, y, z), roll=roll)
    for i, spot in enumerate(((-4, 2, 6.6), (1, 5, 6.6), (5, -2, 6.6), (-1, -3, 6.6))):
        shot.smoke(spot, quake0 + 0.15 * i, quake1, puffs=3, life=1.6, rise=-3.0, size=0.3, drift=(0, 0, 0), colour=K.DUST)

    pip_path = Path([(0, -4.6, -2.0), (3.4, -2.7, 5.2), (7.0, -2.7, 5.2), (8.1, 0.9, 3.9), (40, 0.9, 3.9)])
    tux_path = Path([(0, -6.6, -3.9), (4.4, 1.8, -2.7), (6.2, 4.5, -0.45), (40, 4.5, -0.45)])
    dog_path = Path([(0, -7.6, -3.0), (4.4, 0.9, 0.7), (5.0, 1.45, 1.35), (13.3, 1.45, 1.35), (13.9, -0.25, 0.1), (14.6, 0.2, -1.6), (40, 0.2, -1.6)])
    dog, tux = K.make_dog(), K.make_tuxedo()
    pip = make_pip()
    pit = HOLE + V((0, 0, -1.0))

    def dog_act(pose, t):
        shiver(pose, t, 0.4)
        peer = pulse(t, 5.0, 8.6, 0.4)
        add_turn(pose, "Neck1", pitch=-0.5 * peer)
        add_turn(pose, "Head", pitch=-0.5 * peer)
        add_turn(pose, "Body", roll=0.1 * math.sin(33 * t) * rattle(t))
        pose["heading"] = facing(dog_path, [(5.0, 5.5, 0.1), (10.9, 11.5, -0.6), (14.5, 15.0, 0.75)])(t)
        return pose

    shot.actor(dog, K.turkey_actor(dog_path, extra=dog_act, seed=0.4, startle=quake0 + 0.1,
                                   talk=[(5.2, 6.8), (14.8, 16.8)],
                                   look=lambda t: (0.9 * pulse(t, 7.0, 8.6, 0.3) - 0.9 * pulse(t, 17.0, 18.5, 0.3), -0.25 * ramp(t, 15.0, 15.6) * (1 - ramp(t, 16.9, 17.3))),
                                   worry=lambda t: 0.3 + 0.6 * pulse(t, 5.0, 12.0, 0.5),
                                   lids=lambda t: -0.3 * pulse(t, 5.2, 7.0, 0.3) + 0.45 * ramp(t, 16.9, 17.4)))

    def pip_act(pose, t):
        show = pulse(t, 3.4, 6.2, 0.4)
        arm(pose, "R", fwd=0.3 * show, out=1.0 * show)                           # the vault!
        jump(pose, t, 7.1, hold=1.0)
        hat = rattle(t)                                                          # hold on to your hat
        if hat > 0.01:
            pose["UpperArm_R"] = (0.4 * hat, 0, 1.25 - 0.95 * hat)
            pose["ForeArm_R"] = (0, 2.2 * hat, 0)
            pose["lift"] = 0.02 * math.sin(40 * t) * hat
        pose["heading"] = facing(pip_path, [(3.4, 4.0, -1.0), (6.9, 7.3, -0.9), (8.1, 8.6, aim((0.9, 3.9), HOLE))])(t)
        return pose

    shot.actor(pip, K.person(pip_path, extra=pip_act, talk=[(0.6, 4.8), (7.2, 8.6)],
                             look=lambda t: 0.5 * math.sin(1.2 * t) * pulse(t, 11.0, 18.5, 0.5)))
    tuft_up = 11.7

    def tux_act(pose, t):
        stoop = pulse(t, 11.0, 12.3, 0.45)
        add_turn(pose, "Spine", pitch=-0.6 * stoop)
        hold = ramp(t, 12.1, 12.7)
        if stoop > 0.01 or hold > 0.01:
            arm(pose, "R", fwd=max(0.9 * stoop, 1.25 * hold), out=0.25 * hold, bend=0.9 * hold)
        add_turn(pose, "Head", pitch=-0.25 * stoop)
        pose["lift"] = 0.02 * math.sin(40 * t) * rattle(t)
        pose["heading"] = facing(tux_path, [(6.2, 6.8, aim((4.5, -0.45), HOLE)), (12.2, 12.8, -0.85), (16.6, 17.1, aim((4.5, -0.45), (0.2, -1.6)))])(t)
        return pose

    shot.actor(tux, K.person(tux_path, waddle=0.2, extra=tux_act, talk=[(11.9, 13.3), (13.7, 14.3), (17.0, 17.7)],
                             look=lambda t: 0.5 * pulse(t, 12.4, 14.4, 0.3)))
    fur = fs.Set()
    for dx, dy, dz, r in ((0, 0, 0, 0.09), (0.06, 0.03, 0.04, 0.06), (-0.05, 0.04, 0.03, 0.055), (0.0, -0.05, 0.05, 0.05)):
        fur.ball((dx, dy, dz), (r, r, r), K.FUR)
    tuft = fur.build("FurTuft")
    tuft.parent, tuft.parent_type, tuft.parent_bone = tux, "BONE", "Hand_R"
    blink(shot, tuft, lambda t: t >= tuft_up)
    lying = fs.Set()
    for dx, dy, dz, r in ((0, 0, 0.05, 0.07), (0.05, 0.02, 0.07, 0.045), (-0.04, 0.03, 0.06, 0.04)):
        lying.ball((HOLE.x + 0.75 + dx, HOLE.y - 1.45 + dy, dz), (r, r, r), K.FUR)
    blink(shot, lying.build("FurOnFloor"), lambda t: t < tuft_up)
    for name, path in (("Pip", pip_path), ("Tuxedo", tux_path), ("Dog", dog_path)):
        clear("clue " + name, path, solids, 0, 18, 0.3)

    shake = lambda t: V((math.sin(47 * t), math.sin(53 * t + 1), math.sin(61 * t + 2))) * 0.07 * rattle(t)
    shot.camera(lambda t: V((-4.6 + 1.6 * ramp(t, 0, 18), -5.2 + 0.8 * ramp(t, 0, 18), 2.5)) + shake(t), lambda t: V((2.0, 2.6, 1.0)) + 0.5 * shake(t), lens=24)
    shot.cut(0.0, 3.2, lambda t: V((8.6, -5.0 + 0.6 * ramp(t, 0, 3.2), 4.6)), (-1.5, 6.5, 2.2), lens=22)             # warehouse nine
    shot.cut(5.0, 7.0, (6.1, 3.9, 3.3), (2.7, 1.5, 0.0), lens=28)                                                    # that hole
    shot.cut(7.0, 8.8, (-0.9, 1.5, 1.0), lambda t: pip_path.at(t) + V((0, 0, 0.95)), lens=35)                        # not up to code
    shot.cut(11.0, 14.5, (6.5, -2.8, 0.8), lambda t: tux_path.at(t) + V((-0.1, 0.1, 0.62)), lens=38)              # bears
    shot.cut(14.5, 17.0, lambda t: V((1.9, -3.4 + 0.3 * ramp(t, 14.5, 17), 1.0)), (0.9, -0.5, 0.68), lens=40)      # the note
    cam_clear(shot, solids)


# ============================================================== the glacier ==
GLACIER_ENTRANCE = V((0, 30, 0))    # the ground in the middle of the drilled mouth; the tunnel runs north (+Y) from here
GLACIER_MOUTH = (5.0, 3.5)          # radius of the mouth, height of its centre
GLACIER_DRIFT = V((-7, -6, 0))      # the snow drift the heroes hide behind (they are on its south side)
GLACIER_HIDE = [V((-7.8, -8.0, 0)), V((-6.2, -8.1, 0))]     # where Tuxedo and Dog crouch
GLACIER_SENTRIES = [V((-7, 26.4, 0)), V((7, 24.5, 0)), V((8.0, 28.2, 0))]   # the two beats and the door guard
GLACIER_PARKING = V((-12.5, -14.5, 0))                        # the snowmobile, left behind the drift
GLACIER_SOLIDS = [                  # (x0, x1, y0, y1): for K.check_clear
    (-140, -5.0, 30, 140), (5.0, 140, 30, 140),             # the ice face either side of the mouth
    (-14.5, -4.0, 17.4, 18.6), (4.0, 14.5, 17.4, 18.6),     # ice-block barricades, with a gap in the middle
    (-13.0, -11.0, 19.5, 21.5), (11.0, 13.0, 19.5, 21.5),   # floodlight towers
    (9.0, 13.5, 23.0, 27.5),                                # crates and fuel drums
    (-10.2, -8.6, 20.3, 20.9),                              # the KEEP OUT (PLEASE) sign
    (15.4, 16.6, 23.4, 24.6),                               # radio mast
    (-10.6, -3.4, -7.3, -4.7),                              # the drift
    (-13.7, -11.3, -15.3, -13.7),                            # the parked snowmobile
]


def glacier_mass(s, ox=0.0, oy=0.0, seed=11):
    """The glacier itself, added to set s with its entrance at (ox, oy + 30): ice face, drilled mouth, tunnel."""
    rng = random.Random(seed)
    R, cz = GLACIER_MOUTH
    P = lambda x, y, z: (x + ox, y + oy, z)
    for side in (-1, 1):                                            # the face either side of the mouth, then the range
        s.box(P(side * 15.0, 46, 14), (20.0, 32, 28), K.ICE)
        s.box(P(side * 15.0, 46, 28.6), (20.6, 32.6, 1.4), K.SNOW)
        x = 25.0
        for i in range(6):
            w, h = rng.uniform(20, 30), rng.uniform(20, 42)
            front = 30 + rng.uniform(-2.5, 5)
            s.box(P(side * (x + w / 2), front + 24, h / 2), (w + 1.5, 48, h), (K.ICE, (0.62, 0.82, 0.96, 1))[i % 2], taper=(0.8, 0.9))
            s.box(P(side * (x + w / 2), front + 24, h + 0.6), (w * 0.82, 44, 1.6), K.SNOW, taper=(0.8, 0.8))
            for zz in (h * 0.3, h * 0.62):
                s.box(P(side * (x + w / 2), front + 24, zz), (w * (0.97 - 0.2 * zz / h), 48.3 * (1 - 0.1 * zz / h), 0.7), K.ICE_DEEP)
            x += w
        for zz in (9.0, 17.5, 23.0):                                # strata
            s.box(P(side * 15.0, 46, zz), (20.2, 32.3, 0.6), K.ICE_DEEP)
    s.box(P(0, 46, (cz + R + 28) / 2), (10.2, 32, 28 - cz - R), K.ICE)
    s.box(P(0, 46, 28.6), (10.2, 32.6, 1.4), K.SNOW)
    s.box(P(0, 46, 17.5), (10.4, 32.3, 0.6), K.ICE_DEEP)
    for i in range(7):                                              # higher ice behind
        x = -75 + 25 * i + rng.uniform(-6, 6)
        w, h = rng.uniform(30, 46), rng.uniform(44, 70)
        s.box(P(x, 96 + rng.uniform(-8, 10), h / 2), (w, 50, h), (0.66, 0.84, 0.97, 1), rng.uniform(-0.2, 0.2), taper=(0.45, 0.6))
        s.box(P(x, 96, h * 0.86), (w * 0.62, 34, h * 0.3), K.SNOW, taper=(0.5, 0.6))
    for i in range(30):                                             # the collar: rough ice round the mouth
        a = -0.25 + (math.pi + 0.5) * i / 29
        c, sn = math.cos(a), math.sin(a)
        s.stick(P(4.9 * c, 30.4, cz + 4.9 * sn), P(7.5 * c, 30.4, cz + 7.5 * sn), 0.85, 1.25, K.ICE_DEEP if i % 2 else K.ICE)
    for i in range(32):                                             # a steel hoop with hazard blocks
        a0, a1 = -0.3 + (math.pi + 0.6) * i / 32, -0.3 + (math.pi + 0.6) * (i + 1) / 32
        s.stick(P(R * 1.02 * math.cos(a0), 29.55, cz + R * 1.02 * math.sin(a0)), P(R * 1.02 * math.cos(a1), 29.55, cz + R * 1.02 * math.sin(a1)),
                0.2, 0.2, K.YELLOW if i % 2 else K.GEAR)
    for i in range(28):                                             # the bore: fluted by the drill
        a = 2 * math.pi * i / 28
        s.stick(P((R + 0.85) * math.cos(a), 30.2, cz + (R + 0.85) * math.sin(a)), P((R + 0.85) * math.cos(a), 64, cz + (R + 0.85) * math.sin(a)),
                1.0, 1.0, K.ICE_DEEP if i % 2 else K.ICE_DARK)
    s.box(P(0, 47, 0.03), (9.6, 34, 0.06), (0.36, 0.5, 0.66, 1))    # the tunnel floor and the Borer's rails
    for side in (-1, 1):
        s.box(P(2.55 * side, 40, 0.1), (0.25, 48, 0.12), K.STEEL)
    for k in range(24):
        s.box(P(0, 17 + 2.0 * k, 0.05), (6.0, 0.35, 0.06), K.STEEL_DARK)
    s.box(P(0, 64.2, 5), (14, 0.4, 12), K.INK)
    for side in (-1, 1):                                            # footings where the hoop meets the ground
        s.box(P(4.45 * side, 30.6, 1.1), (1.9, 2.4, 2.2), K.STEEL_DARK)
        s.box(P(4.45 * side, 29.38, 1.1), (1.5, 0.06, 0.5), K.YELLOW)


def glacier_glow(ox=0.0, oy=0.0, strength=1.0):
    """The lights inside the bore and the warm glow of the base at its far end."""
    R, cz = GLACIER_MOUTH

    def strips(g):
        for k in range(11):
            for side in (-1, 1):
                g.ball((ox + side * (R - 0.75) * 0.72, oy + 32 + 3.0 * k, cz + (R - 0.75) * 0.69), (0.22, 0.5, 0.22), K.LENS)
    K.glow_set(strips, "BoreLights", (0.35, 0.85, 1.0, 1), 2.4 * strength)
    K.glow_set(lambda g: g.stick((ox, oy + 63.9, cz), (ox, oy + 63.7, cz), 3.6, 3.6, ORANGE, 20), "BaseGlow", (1.0, 0.42, 0.1, 1), 0.9 * strength)


def glacier_set(mood="twilight", seed=6):
    """The outside of the bears' base: a glacier with a huge drilled mouth, floodlights, barricades, a sign.
    mood: "twilight" (act 2) or "night" (act 3). Sets the light too (aurora in both). Sentries are up to the shot:
    GLACIER_SENTRIES are good places for them. Returns {"floodlights": [lamp objects]}."""
    rng = random.Random(seed)
    night = mood == "night"
    s = fs.Set()

    def keep(x, y):
        return not (-20 < x < 20 and -20 < y < 32) and y < 26 and not (abs(x) < 6 and y < -18)

    K.snow_ground(s, 70, (-90, 90, -90, 28), keep=keep, seed=seed)
    glacier_mass(s)
    D = GLACIER_DRIFT
    s.ball((D.x, D.y, 0.0), (3.6, 1.45, 0.86), K.SNOW)                               # the drift
    s.ball((D.x - 2.4, D.y + 0.2, 0.0), (1.6, 1.2, 0.6), K.SNOW)
    s.ball((D.x + 2.5, D.y - 0.1, 0.0), (1.5, 1.1, 0.5), K.SNOW)
    for side in (-1, 1):
        for i in range(7):                                                           # ice-block barricades
            x = side * (4.75 + 1.5 * i)
            s.box((x, 18, 0.6), (1.4, 1.1, 1.2), (K.ICE, (0.62, 0.82, 0.96, 1))[i % 2], 0.06 * ((i * 7) % 3 - 1))
            s.box((x, 18, 1.26), (1.3, 1.0, 0.14), K.SNOW)
            if i % 2 == 0:
                s.box((x, 18, 1.75), (1.2, 0.9, 0.9), K.ICE, 0.2)
                s.box((x, 18, 2.25), (1.1, 0.8, 0.12), K.SNOW, 0.2)
        tx, ty = 12.0 * side, 20.5                                                   # floodlight towers
        for dx in (-0.8, 0.8):
            for dy in (-0.8, 0.8):
                s.stick((tx + dx, ty + dy, 0), (tx + dx * 0.4, ty + dy * 0.4, 8.0), 0.08, 0.06, K.STEEL_DARK)
        for zz in (2.0, 4.0, 6.0):
            k = 1 - 0.6 * zz / 8.0
            for a, b in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))):
                s.stick((tx + 0.8 * k * a[0], ty + 0.8 * k * a[1], zz), (tx + 0.8 * k * b[0], ty + 0.8 * k * b[1], zz), 0.04, 0.04, K.STEEL_DARK)
        s.box((tx, ty, 8.1), (1.3, 1.3, 0.2), K.STEEL_DARK)
        s.box((tx - 0.3 * side, ty + 0.2, 8.6), (1.0, 0.7, 0.8), K.GEAR)
        s.box((2.55 * side, -10, 0.012), (1.1, 56, 0.02), K.SNOW_SHADE)              # the Borer's tracks in the snow
    for k in range(40):
        for side in (-1, 1):
            s.box((2.55 * side, -37 + 1.4 * k, 0.02), (1.1, 0.3, 0.02), (0.6, 0.7, 0.86, 1))
    for i in range(34):                                                              # bear prints, heading in
        y = -40 + 1.7 * i
        x = -5.4 + 0.45 * (i % 2) + 0.02 * y
        s.ball((x, y, 0.01), (0.2, 0.27, 0.012), K.SNOW_SHADE)
        for toe in (-0.13, 0.0, 0.13):
            s.ball((x + toe, y + 0.3, 0.01), (0.06, 0.07, 0.012), K.SNOW_SHADE)
    for x, y, high in ((10.0, 24.0, 2), (11.3, 24.2, 3), (12.6, 24.0, 1), (10.5, 26.2, 1)):       # crates
        for k in range(high):
            s.box((x, y, 0.55 + 1.1 * k), (1.1, 1.1, 1.1), K.GEAR_GREY, 0.12 * k)
            s.box((x, y, 0.55 + 1.1 * k), (1.14, 0.2, 1.14), K.GEAR, 0.12 * k)
            s.box((x, y - 0.56, 0.6 + 1.1 * k), (0.5, 0.03, 0.3), K.YELLOW, 0.12 * k)
    for i in range(4):                                                               # fuel drums
        s.stick((12.2 + 0.7 * (i % 2), 26.0 + 0.75 * (i // 2), 0), (12.2 + 0.7 * (i % 2), 26.0 + 0.75 * (i // 2), 1.0), 0.32, 0.32, K.CANDY if i % 2 else K.STEEL, 12)
    for x in (-9.9, -8.9):                                                           # the sign
        s.stick((x, 20.6, 0), (x, 20.6, 2.9), 0.06, 0.06, K.PLANK)
    s.box((-9.4, 20.55, 2.2), (2.6, 0.1, 1.5), K.CANDY)
    s.box((-9.4, 20.49, 2.2), (2.4, 0.06, 1.3), K.TRIM)
    s.stick((16, 24, 0), (16, 24, 13), 0.12, 0.05, K.STEEL_DARK)                      # radio mast
    for zz in (4, 8, 12):
        s.stick((15.5, 24, zz), (16.5, 24, zz), 0.03, 0.03, K.STEEL_DARK)
    s.stick((-13.5, 27, 0), (-13.5, 27, 7.0), 0.07, 0.05, K.STEEL_DARK)               # the bears' flag
    s.box((-12.55, 27, 6.2), (1.8, 0.05, 1.2), K.CANDY)
    s.ball((-12.55, 26.96, 6.15), (0.3, 0.03, 0.34), K.TRIM)
    for toe in (-0.3, 0.0, 0.3):
        s.ball((-12.55 + toe, 26.96, 6.58), (0.11, 0.03, 0.12), K.TRIM)
    for _ in range(26):                                                              # shards, pines, mountains all round
        a = rng.uniform(math.pi * 0.95, math.pi * 2.05)
        r = rng.uniform(34, 85)
        if rng.random() < 0.6:
            w = rng.uniform(1.0, 2.6)
            s.box((r * math.cos(a), r * math.sin(a), w), (w, w * 0.8, 2.6 * w), K.ICE, rng.uniform(0, 3), taper=(0.15, 0.2))
        else:
            K.add_tree(s, r * math.cos(a), r * math.sin(a), rng.uniform(3, 7))
    for i in range(11):
        a = math.pi + math.pi * (i + 0.5) / 11
        w = rng.uniform(45, 75)
        s.box((200 * math.cos(a), 200 * math.sin(a), 0), (w, w, rng.uniform(40, 90)), K.SNOW_SHADE, a, taper=(0.15, 0.15))
    s.build("Glacier")
    sign("KEEP OUT", (-9.4, 20.44, 2.4), 0.44, K.SANTA_RED)
    sign("(please)", (-9.4, 20.44, 1.85), 0.3, K.SANTA_DARK)
    sled = K.make_snowmobile()
    sled.location, sled.rotation_euler = GLACIER_PARKING, (0, 0, 0.5)
    K.polar_light(mood)
    K.aurora(y=210.0, height=62.0, stars=160 if night else 50)
    glacier_glow(strength=1.6 if night else 1.0)

    def heads(g):
        for side in (-1, 1):
            g.box((12.0 * side - 0.3 * side - 0.52 * side, 20.7, 8.6), (0.06, 0.6, 0.6), K.TRIM)
            g.ball((16, 24, 13.1), (0.14, 0.14, 0.14), K.CANDY)
    K.glow_set(heads, "Floodlights", (1.0, 0.95, 0.8, 1), 9.0)
    lamps = []
    for side in (-1, 1):
        lamps.append(K.add_lamp((11.0 * side, 20.7, 8.4), 11000 if night else 4500, (1.0, 0.93, 0.78), "SPOT", aim=(-10.0 * side, 4.0, -8.4)))
    K.add_lamp((0, 36, 6.5), 2000 if night else 800, (0.4, 0.8, 1.0))
    return {"floodlights": lamps}


def shot_glacier_approach(shot):
    """The glacier: a drilled front door, floodlights, sentries with very good manners. Two heads behind a drift."""
    glacier_set("twilight")
    tux_spot, dog_spot = GLACIER_HIDE
    tux_path = Path([(0, -11.0, -12.6), (0.4, -11.0, -12.6), (3.3, tux_spot.x, tux_spot.y), (40, tux_spot.x, tux_spot.y)])
    dog_path = Path([(0, -10.2, -13.6), (0.7, -10.2, -13.6), (3.8, dog_spot.x, dog_spot.y), (40, dog_spot.x, dog_spot.y)])
    dog, tux = K.make_dog(), K.make_tuxedo()
    duck = lambda t: pulse(t, 12.0, 13.5, 0.25)

    def dog_act(pose, t):
        shiver(pose, t, 0.8)
        pose["heading"] = facing(dog_path, [(3.6, 4.1, HALF)])(t)
        return pose

    shot.actor(dog, K.turkey_actor(dog_path, tiptoe=True, extra=dog_act, seed=0.5, crouch=duck,
                                   talk=[(9.6, 10.5), (15.1, 16.0)],
                                   look=lambda t: (1.1 * ramp(t, 14.6, 15.1), 0.2 * pulse(t, 4.2, 11.8, 0.4)),
                                   worry=lambda t: 0.4 + 0.5 * pulse(t, 6.0, 13.6, 0.5),
                                   lids=lambda t: -0.4 * pulse(t, 6.0, 9.4, 0.4) - 0.3 * duck(t)))

    def tux_act(pose, t):
        d = duck(t)
        pose["lift"] = pose.get("lift", 0.0) - 0.22 * d
        add_turn(pose, "Hips", pitch=-0.5 * d)
        gaze = ramp(t, 14.2, 14.8)                                               # he is looking at the snow
        add_turn(pose, "Head", pitch=-0.3 * gaze)
        pose["heading"] = facing(tux_path, [(3.2, 3.7, HALF)])(t)
        return pose

    shot.actor(tux, K.person(tux_path, waddle=0.2, extra=tux_act, talk=[(10.7, 11.9), (13.7, 15.0)],
                             look=lambda t: 0.5 * ramp(t, 14.2, 14.8)))
    clear("glacier_approach Tuxedo", tux_path, GLACIER_SOLIDS, 0, 16, 0.3)
    clear("glacier_approach Dog", dog_path, GLACIER_SOLIDS, 0, 16, 0.3)

    bears = K.make_bears(3)
    a_start, b_start, c_spot = GLACIER_SENTRIES
    meet, go = 5.8, 9.2
    a_path = Path([(0, a_start.x, a_start.y), (meet, -1.5, a_start.y), (go, -1.5, a_start.y), (go + 4.6, 6.6, a_start.y), (40, 6.6, a_start.y)])
    b_path = Path([(0, b_start.x, b_start.y), (meet, 1.5, b_start.y), (go, 1.5, b_start.y), (go + 1.5, -1.6, b_start.y), (11.8, -1.6, 21.2),
                   (13.8, -1.6, 21.2), (15.6, -3.4, b_start.y), (40, -3.4, b_start.y)])

    def manners(first, peer_at=None):
        def act(pose, t):
            bow = pulse(t, meet + 0.3 + first, meet + 1.5 + first, 0.3)
            add_turn(pose, "Spine", pitch=-0.45 * bow)
            add_turn(pose, "Head", pitch=-0.2 * bow)
            wave = pulse(t, meet + 0.2 + first, meet + 1.7 + first, 0.3)
            if wave > 0.01:
                arm(pose, "R", fwd=0.5 * wave, out=0.7 * wave)                   # after you
            if peer_at is not None:
                peer = pulse(t, 11.9, 13.5, 0.3)
                if peer > 0.01:                                                  # a paw shading the eyes
                    pose["UpperArm_R"] = (0.4 * peer, 0, 1.25 - 0.95 * peer)
                    pose["ForeArm_R"] = (0, 2.2 * peer, 0)
                    add_turn(pose, "Spine", pitch=-0.15 * peer)
                pose["heading"] = facing(b_path, [(11.7, 12.0, -HALF - 0.15), (13.6, 13.9, HALF + 0.5)])(t)
            return pose
        return act

    shot.actor(bears[0], K.person(a_path, extra=manners(0.0), lean=-0.06, talk=[(6.0, 7.2)]))
    shot.actor(bears[1], K.person(b_path, extra=manners(1.4, True), lean=-0.06, talk=[(7.4, 8.9), (12.2, 12.7)]))

    def stamp(pose, t):
        pose["lift"] = 0.03 * abs(math.sin(3.0 * t))
        cold = 0.5 + 0.5 * math.sin(1.1 * t)
        arm(pose, "R", fwd=0.6, bend=1.6 + 0.2 * cold)                           # hugging himself against the cold
        arm(pose, "L", fwd=0.6, bend=1.6 + 0.2 * cold)
        return pose

    shot.actor(bears[2], K.person(at=c_spot, heading=-HALF - 0.3, extra=stamp, look=lambda t: 0.7 * math.sin(0.8 * t)))
    clear("glacier_approach bear A", a_path, GLACIER_SOLIDS, 0, 16, 0.5)
    clear("glacier_approach bear B", b_path, GLACIER_SOLIDS, 0, 16, 0.5)
    K.add_snow(shot, (-32, 32, -36, 32), 1900, top=10.0)

    shot.camera(lambda t: V((-5.2 - 0.8 * ramp(t, 0, 16), -13.8 + 1.2 * ramp(t, 0, 16), 1.3 + 1.6 * ramp(t, 0, 16))), (-1, 28, 4.5), lens=26)
    shot.cut(0.0, 3.3, lambda t: V((8 - 3 * ramp(t, 0, 3.3), -26 + 6 * ramp(t, 0, 3.3), 6.5 - 1.5 * ramp(t, 0, 3.3))), (0, 34, 9), lens=22)   # the glacier
    shot.cut(5.6, 9.5, lambda t: V((0.4, 16.2 + 0.6 * ramp(t, 5.6, 9.5), 1.7)), (0, 25.5, 2.2), lens=45)        # after you
    shot.cut(9.5, 12.0, (-6.6, -3.1, 1.5), (-7.0, -8.0, 0.9), lens=75)                                        # two heads
    shot.cut(12.0, 13.6, (-7.0, -10.6, 1.25), lambda t: b_path.at(t) + V((0, 0, 2.0)), lens=70)                 # hm?
    shot.cut(13.6, 16.1, (-6.9, -3.4, 1.45), (-7.0, -8.0, 0.9), lens=85)                                        # a disguise
    cam_clear(shot, GLACIER_SOLIDS)


# ============================================================= snowmobile ==
CRUISE, BRAKE_AT, BRAKE = 9.0, 17.4, 1.6
JUMP_S = (78.0, 82.0)               # the kicker drift, in metres along the route
POLE_S = 118.0                      # the actual North Pole
FAR_GLACIER = 235.0                 # y offset of the glacier in this shot (its mouth is at y = 265)


def ride_s(t):
    """Metres travelled along the route by time t."""
    if t < BRAKE_AT:
        return CRUISE * t
    u = min(t - BRAKE_AT, BRAKE)
    return CRUISE * (BRAKE_AT + u - u * u / (2 * BRAKE))


def trail_x(s):
    """The line of the bear tracks (and the snowmobile, give or take a swerve)."""
    return 4.0 * (1 - ramp(s, 58, 70) * (1 - ramp(s, 92, 104))) * math.sin(s / 20.0)


def ride_xy(s):
    return V((trail_x(s) + 2.4 + 3.0 * math.exp(-((s - POLE_S) / 8.0) ** 2), s - 20.0, 0))


def shot_snowmobile(shot):
    """Across the tundra at twilight after the bear tracks: a jump, the actual North Pole, and a glacier ahead."""
    rng = random.Random(21)
    s = fs.Set()

    def keep(x, y):
        return abs(x - trail_x(y + 20.0)) > 13.5 and y < 240

    K.snow_ground(s, 150, (-70, 80, -60, 240), keep=keep, seed=8)
    s.box((0, 300, -0.06), (700, 320, 0.1), K.SNOW)
    glacier_mass(s, 0.0, FAR_GLACIER)
    i = 0
    y = -70.0
    while y < 262:                                                                   # the bears' tracks
        x = trail_x(y + 20.0) + 0.5 * (i % 2)
        s.ball((x, y, 0.01), (0.2, 0.27, 0.012), K.SNOW_SHADE)
        for toe in (-0.13, 0.0, 0.13):
            s.ball((x + toe, y + 0.3, 0.01), (0.06, 0.07, 0.012), K.SNOW_SHADE)
        x2 = x - 1.5 + 0.2 * math.sin(0.7 * i)                                       # a second bear alongside
        s.ball((x2, y + 0.7, 0.01), (0.2, 0.27, 0.012), K.SNOW_SHADE)
        for toe in (-0.13, 0.0, 0.13):
            s.ball((x2 + toe, y + 1.0, 0.01), (0.06, 0.07, 0.012), K.SNOW_SHADE)
        y += 1.6
        i += 1
    shards = []
    for _ in range(70):                                                              # ice shards and pines along the way
        y = rng.uniform(-50, 235)
        side = rng.choice((-1, 1))
        x = trail_x(y + 20.0) + side * (rng.uniform(15.5, 60) if side > 0 else rng.uniform(7.0, 60))
        if rng.random() < 0.65:
            w = rng.uniform(0.8, 2.6)
            s.box((x, y, w), (w, w * 0.8, 2.6 * w), (K.ICE, (0.62, 0.82, 0.96, 1))[int(w * 10) % 2], rng.uniform(0, 3), taper=(0.15, 0.2))
            s.ball((x, y, 0), (w * 1.2, w * 1.1, 0.3), K.SNOW)
            shards.append((x - w / 2, x + w / 2, y - w / 2, y + w / 2))
        else:
            K.add_tree(s, x, y, rng.uniform(3, 7))
            shards.append((x - 1.6, x + 1.6, y - 1.6, y + 1.6))
    for k in range(16):                                                              # mountains all round
        a = 2 * math.pi * k / 16 + 0.1
        w = rng.uniform(50, 85)
        if not 0.25 * math.pi < a % (2 * math.pi) < 0.75 * math.pi:
            s.box((330 * math.cos(a), 100 + 330 * math.sin(a), 0), (w, w, rng.uniform(50, 110)), K.SNOW_SHADE, a, taper=(0.15, 0.15))
    s.box((6, -190, 17), (16, 12, 34), (0.12, 0.22, 0.34, 1))                        # Klaus Industries, far behind
    s.box((6, -190, 34.6), (17, 13, 1.2), K.SANTA_RED)
    s.stick((6, -190, 35), (6, -190, 46), 0.25, 0.08, K.CANDY)
    s.box((-28, -205, 5.5), (24, 30, 11), (0.78, 0.80, 0.84, 1))
    s.box((40, -205, 5), (24, 30, 10), (0.70, 0.74, 0.80, 1))
    for x, h in ((-36, 22), (-30, 26)):
        s.stick((x, -180, 0), (x, -180, h), 2.0, 1.5, K.TRIM, 12)
        for zz in range(2, h - 1, 5):
            s.stick((x, -180, zz), (x, -180, zz + 2.5), 2.03, 1.9, K.CANDY, 12)
    pole = ride_xy(POLE_S) + V((-3.0, 0, 0))                                         # the Pole stands on the racing line
    s.stick((pole.x, pole.y, 0), (pole.x, pole.y, 3.4), 0.16, 0.16, K.TRIM, 12)
    for k in range(6):
        s.stick((pole.x, pole.y, 0.3 + 0.55 * k), (pole.x, pole.y, 0.58 + 0.55 * k), 0.165, 0.165, K.CANDY, 12)
    s.ball((pole.x, pole.y, 3.6), (0.3, 0.3, 0.3), K.GOLD)
    s.box((pole.x, pole.y - 0.2, 2.5), (2.2, 0.08, 0.6), K.TRIM)
    s.ball((pole.x, pole.y, 0), (1.2, 1.2, 0.3), K.SNOW)
    s.build("Tundra")
    sign("NORTH POLE", (pole.x, pole.y - 0.26, 2.5), 0.3, K.SANTA_RED)
    sign("(the actual one)", (pole.x, pole.y - 0.26, 2.26), 0.1, K.SANTA_DARK)
    ramp_x = ride_xy(80.0).x                                                         # the kicker
    kick = fs.Set()
    kick.box((0, 0, -0.2), (3.4, 4.4, 0.4), K.SNOW)
    drift = kick.build("Kicker")
    drift.location = (ramp_x, 60.0, 0.6)
    drift.rotation_euler = (math.atan2(1.2, 4.0), 0, 0)
    under = fs.Set()
    under.box((ramp_x, 61.6, 0.5), (3.4, 0.9, 1.0), K.SNOW, taper=(1.0, 0.6))
    for side in (-1, 1):
        under.ball((ramp_x + 2.0 * side, 60.6, 0), (1.2, 2.6, 0.9), K.SNOW)
    under.ball((ramp_x, 63.0, 0), (2.4, 1.4, 0.5), K.SNOW)
    under.build("KickerDrift")
    K.polar_light("twilight")
    K.aurora(y=440.0, x0=-330.0, x1=330.0, height=75.0, stars=50)
    glacier_glow(0.0, FAR_GLACIER, 2.5)

    t_up, t_off = JUMP_S[0] / CRUISE, JUMP_S[1] / CRUISE
    climb = 1.2 / (t_off - t_up)
    t_land = t_off + (climb + math.sqrt(climb * climb + 4 * 4.9 * 1.2)) / 9.8

    def height(t):
        if t_up <= t < t_off:
            return 1.2 * (t - t_up) / (t_off - t_up)
        if t_off <= t < t_land:
            u = t - t_off
            return max(0.0, 1.2 + climb * u - 4.9 * u * u)
        return 0.0

    def veh(t):
        p = ride_xy(ride_s(t))
        return V((p.x, p.y, height(t)))

    def head(t):
        a, b = ride_xy(ride_s(t) - 0.6), ride_xy(ride_s(t) + 0.6)
        return math.atan2(b.y - a.y, b.x - a.x)

    def pitch(t):
        if t < t_up - 0.15 or t > t_land + 0.3:
            return 0.0
        if t < t_off:
            return 0.29 * ramp(t, t_up - 0.15, t_up + 0.1)
        if t < t_land:
            return max(-0.32, math.atan2(climb - 9.8 * (t - t_off), CRUISE))
        return -0.32 * (1 - ramp(t, t_land, t_land + 0.3))

    def bank(t):
        return max(-0.22, min(0.22, -0.55 * (head(t + 0.15) - head(t - 0.15)) / 0.3))

    def seat(off_, up=None):
        def where(t):
            h, p = head(t), pitch(t)
            fx = off_[0] * math.cos(p) - off_[2] * math.sin(p)
            fz = off_[0] * math.sin(p) + off_[2] * math.cos(p)
            return veh(t) + V((fx * math.cos(h) - off_[1] * math.sin(h), fx * math.sin(h) + off_[1] * math.cos(h), fz + (up(t) if up else 0.0)))
        return where

    sled = K.make_snowmobile()
    drive(shot, sled, veh, head, pitch, bank)
    dog, tux = K.make_dog(), K.make_tuxedo()
    tux_at = seat(K.SNOWMOBILE_SEATS[0])
    air = lambda t: 0.3 * math.sin(math.pi * min(max((t - t_off) / (t_land - t_off), 0.0), 1.0)) ** 0.8 if t_off < t < t_land else 0.0
    dog_at = seat(K.SNOWMOBILE_SEATS[1], air)

    def tux_ride(pose, t):
        pose["at"], pose["heading"], pose["roll"] = tux_at(t), head(t), bank(t)
        add_turn(pose, "Head", pitch=-0.25 * pulse(t, 10.8, 12.6, 0.3))             # reading the tracks
        return pose

    shot.actor(tux, K.person(at=tux_at(0), extra=K.seated(tux_ride), talk=[(7.2, 7.6), (11.0, 12.8), (15.6, 16.1), (19.2, 19.8)],
                             look=lambda t: 0.8 * pulse(t, 10.8, 12.6, 0.3)))

    def dog_ride(pose, t):
        f1.turkey_present(pose, 0.75)
        shiver(pose, t, 1.0)
        flap = air(t) / 0.3
        if flap > 0.05:
            for side, sn in K.SIDES:
                pose[f"Wing1_{sn}"] = (0.2, 0.0, (0.5 + 0.3 * math.sin(30 * t)) * side)
            pose["fold"] = 0.0
        pose["at"], pose["heading"], pose["roll"] = dog_at(t), head(t), bank(t)
        return pose

    shot.actor(dog, K.turkey_actor(at=dog_at(0), extra=dog_ride, seed=0.7, crouch=lambda t: 1.0,
                                   talk=[(5.0, 6.8), (8.9, 9.9), (13.0, 14.3), (18.0, 19.0)],
                                   look=lambda t: (-0.5 + 1.6 * pulse(t, 13.1, 14.5, 0.25), 0.0),
                                   worry=lambda t: 0.9, lids=lambda t: -0.5 * pulse(t, 8.6, 10.2, 0.2) - 0.3 * pulse(t, 13.0, 14.4, 0.2),
                                   glance=lambda t: 0.6 * math.sin(2.2 * t)))
    tilt(shot, tux, pitch)
    tilt(shot, dog, pitch)
    tail = seat((-1.5, 0, 0.1))
    shot.smoke(tail, 0.0, None, puffs=9, life=0.8, rise=0.7, size=0.55, drift=(0, 0, 0), colour=K.SNOW,
               gate=lambda t: height(t) < 0.05 and ride_s(t + 0.1) - ride_s(t) > 0.15)
    shot.poof(veh(t_land) + V((0, 0.5, 0.1)), t_land, count=10, size=0.6, reach=2.2, colour=K.SNOW)
    shot.poof(veh(18.6) + V((0, 1.2, 0.1)), 18.3, count=8, size=0.5, reach=1.8, colour=K.SNOW)
    solids = shards + [(pole.x - 0.3, pole.x + 0.3, pole.y - 0.3, pole.y + 0.3)]
    K.check_clear("snowmobile route", veh, solids, 0, 20, 0.8)
    K.add_snow(shot, (-45, 45, -50, 190), 5200, top=9.0)

    stop = veh(20.0)
    side_cam = lambda t: V((trail_x(ride_s(t)) + 11.5, ride_s(t) - 20.0 - 3.0, 1.5))
    shot.camera(side_cam, lambda t: veh(t) + V((0, 1.6, 0.9)), lens=32)
    shot.cut(0.0, 3.4, lambda t: veh(t) + V((6, -13, 9.0 - 2.0 * ramp(t, 0, 3.4))), lambda t: veh(t) + V((-1, 14, 0)), lens=28)      # the tracks lead north
    shot.cut(4.8, 7.8, lambda t: veh(t) + V((2.7, 4.6, 1.75)), lambda t: veh(t) + V((-0.1, -0.5, 1.0)), lens=45)                         # faces
    shot.cut(8.2, 10.6, (ramp_x + 6.5, 67.0, 0.6), lambda t: veh(t) + V((0, 0, 0.9)), lens=30)                                        # the jump
    shot.cut(12.3, 14.5, (pole.x + 6.8, pole.y - 9.0, 1.3), lambda t: V(pole).lerp(veh(t), 0.3) + V((0.6, 0, 1.7)), lens=32)           # the Pole
    shot.cut(15.1, 17.3, lambda t: veh(t) + V((-0.7, -4.4, 1.8)), lambda t: veh(t) + V((0, 30, 2.6)), lens=30)                                 # there
    shot.cut(17.3, 20.1, lambda t: stop + V((3.4 - 0.4 * ramp(t, 17.3, 20), 4.4, 1.1)), lambda t: veh(t) + V((-0.4, 0, 0.9)), lens=40)   # warm-weather bird
    cam_clear(shot, solids)


# ======================================================= voices and sound ==
VOICE = {
    "campus_wide": ("Klaus Industries, North Pole Complex", [
        (0.3, "SFX", "Wind. Factory hum. Sleigh bells far away. A barrier creaks up."),
        (1.0, "NARRATOR", "Klaus Industries. North Pole Complex. Four hundred elves. One deadline."),
        (4.6, "ELF", "*(gate guard, waving them through)* Visitors' badges! And mind the reindeer."),
        (9.2, "DOG", "*(awed, teeth chattering)* It's... enormous."),
        (10.9, "TUXEDO", "It is adequate."),
        (12.0, "ELF", "*(sprinting past with a sled)* Coming through! Christmas doesn't ship itself!"),
        (12.6, "DOG", "*(startled gobble)*"),
        (14.2, "DOG", "Is everybody here in a hurry?"),
        (15.9, "TUXEDO", "It is December."),
    ]),
    "klaus_office": ("The chief executive", [
        (0.3, "SFX", "Server hum, soft beeps. Klaus is on a headset call."),
        (0.8, "KLAUS", "*(to his headset, pacing)* No, Blitzen. I want the Q4 deliverables under every tree by the twenty-fifth. Circle back."),
        (2.6, "SFX", "A door slides open. Small footsteps."),
        (6.0, "KLAUS", "*(turning, looking around, then down)* My four-thirty? ...You're shorter than your email."),
        (8.6, "TUXEDO", "Sir. Polar bears are tunnelling under your complex."),
        (11.8, "DOG", "*(shivering)* With a very big drill."),
        (13.6, "KLAUS", "*(a full belly laugh)* Ho. Ho. No."),
        (15.6, "KLAUS", "*(pointing out of the window)* Gentlemen. We have a wall."),
        (18.0, "TUXEDO", "They are going under it."),
        (20.0, "KLAUS", "Under is not in scope. Let's take this offline. Pip will give you the tour."),
        (24.0, "DOG", "*(aside)* He isn't listening."),
        (25.0, "TUXEDO", "Noted."),
    ]),
    "factory_floor": ("Toy Line One", [
        (0.2, "SFX", "Conveyor hum, hammers, jingling. A busy factory."),
        (0.8, "PIP", "*(bright, fast)* Welcome to Toy Line One! Forty thousand units an hour."),
        (4.0, "PIP", "I'm Pip. Chief engineer. Rule one: touch nothing."),
        (6.8, "DOG", "*(spotting the orange glow)* Ooh. Warm."),
        (8.7, "DOG", "*(blissful, riding the belt)* Finally."),
        (9.6, "PIP", "*(looking up from the clipboard)* Sir! That's the intake!"),
        (10.4, "DOG", "The what?"),
        (10.9, "DOG", "*(startled gobble, then he ducks)*"),
        (12.2, "SFX", "The Wrap-O-Matic: paper, tape, ribbon, a muffled gobble."),
        (14.6, "SFX", "Ding! Dog comes out gift-wrapped, head sticking out of the box."),
        (15.2, "ELF", "Ooh, a turkey! Somebody's getting a nice one."),
        (16.5, "SFX", "Pip slaps the emergency stop. The belt grinds to a halt."),
        (17.6, "TUXEDO", "You have been wrapped."),
        (19.2, "DOG", "*(flat)* I'm warm. Leave me."),
        (20.8, "PIP", "*(sighing at the incident board)* And we were so close to a year."),
    ]),
    "clue": ("Warehouse nine", [
        (0.3, "SFX", "A big, quiet warehouse. Footsteps echo."),
        (0.6, "PIP", "Warehouse nine. The Cookie Vault. Every cookie ever left out for the boss. Two billion, give or take."),
        (5.2, "DOG", "Is that hole meant to be there?"),
        (7.2, "PIP", "*(horrified)* That is NOT up to code!"),
        (8.9, "SFX", "A deep tremor from below. Lamps swing, dust falls, presents rattle."),
        (11.2, "SFX", "Tuxedo picks something up from the rim."),
        (11.9, "TUXEDO", "White fur. Size nineteen boots."),
        (13.7, "TUXEDO", "*(grave)* Bears."),
        (14.8, "DOG", "*(reading the little sign)* 'Sorry about the floor. Regards... the bears.'"),
        (17.0, "TUXEDO", "As I said."),
    ]),
    "snowmobile": ("Across the tundra", [
        (0.2, "SFX", "A snowmobile at full throttle. Wind."),
        (1.0, "NARRATOR", "The tracks led south. At the North Pole, everything does."),
        (5.0, "DOG", "*(clinging on, teeth chattering)* C-can this thing go any slower?"),
        (7.2, "TUXEDO", "No."),
        (8.9, "DOG", "*(airborne)* Waaaaah!"),
        (10.0, "SFX", "They land. Thump. Spray of snow."),
        (11.0, "TUXEDO", "*(reading the prints)* Two bears. Heavy. One of them skips."),
        (13.0, "DOG", "Was that the actual North P--"),
        (15.6, "TUXEDO", "There."),
        (17.4, "SFX", "The snowmobile slides to a stop."),
        (18.0, "DOG", "I am a warm-weather bird."),
        (19.2, "TUXEDO", "Noted."),
    ]),
    "glacier_approach": ("The front door", [
        (0.2, "SFX", "Wind over ice. The hum of floodlights."),
        (0.8, "NARRATOR", "The glacier. Somebody had installed a front door."),
        (3.4, "SFX", "Two sets of small feet creep through the snow."),
        (6.0, "BEAR", "*(sentry, bowing)* After you, Gerald."),
        (7.4, "BEAR", "*(second sentry, bowing lower)* No, no. After you, Kevin."),
        (9.6, "DOG", "*(whisper)* They're huge."),
        (10.7, "TUXEDO", "*(whisper)* And courteous. The worst kind."),
        (12.2, "BEAR", "*(peering into the dusk)* Hm?"),
        (13.7, "TUXEDO", "We go in tonight. You need a disguise."),
        (15.1, "DOG", "...Why are you looking at the snow?"),
    ]),
}

SOUND = [   # (shot, seconds into shot, effect, volume 0-1, length in seconds or None)
    ("campus_wide", 0.0, "wind", 0.35, 18), ("campus_wide", 0.0, "hum", 0.15, 18), ("campus_wide", 0.5, "sleigh_bells", 0.3, 4),
    ("campus_wide", 1.4, "creak", 0.5, None), ("campus_wide", 0.2, "steps_snow", 0.45, 8.5), ("campus_wide", 7.6, "creak", 0.4, None),
    ("campus_wide", 8.8, "sting", 0.5, None), ("campus_wide", 11.6, "sleigh_bells", 0.7, 3.5), ("campus_wide", 12.2, "whoosh", 0.7, None),
    ("campus_wide", 12.6, "gobble", 0.7, None), ("campus_wide", 14.0, "jingle", 0.3, 4),
    ("klaus_office", 0.0, "hum", 0.25, 26), ("klaus_office", 0.4, "beeps", 0.25, 5), ("klaus_office", 0.6, "steps_boot", 0.35, 4.2),
    ("klaus_office", 2.4, "door", 0.6, None), ("klaus_office", 2.8, "steps", 0.4, 4.0), ("klaus_office", 5.3, "chime", 0.5, None),
    ("klaus_office", 9.6, "beeps", 0.5, 1.8), ("klaus_office", 13.6, "jingle", 0.4, 1.6), ("klaus_office", 15.6, "sting", 0.5, None),
    ("klaus_office", 16.4, "wind", 0.4, 1.5), ("klaus_office", 22.6, "click", 0.4, None), ("klaus_office", 24.4, "beeps", 0.25, 1.6),
    ("factory_floor", 0.0, "hum", 0.35, 16.6), ("factory_floor", 0.0, "jingle", 0.2, 22), ("factory_floor", 0.4, "click", 0.3, 16),
    ("factory_floor", 0.2, "steps", 0.4, 4.2), ("factory_floor", 3.2, "chime", 0.5, None), ("factory_floor", 7.1, "flap", 0.6, None),
    ("factory_floor", 7.8, "thud", 0.5, None), ("factory_floor", 9.5, "squeak", 0.6, None), ("factory_floor", 10.0, "steps", 0.5, 6.0),
    ("factory_floor", 10.9, "gobble", 0.7, None), ("factory_floor", 12.2, "wrap", 0.9, 2.3), ("factory_floor", 12.4, "alarm_bells", 0.35, 2.4),
    ("factory_floor", 14.6, "chime", 0.8, None), ("factory_floor", 15.0, "cheer", 0.3, 1.5), ("factory_floor", 16.5, "click", 0.8, None),
    ("factory_floor", 16.6, "creak", 0.7, None), ("factory_floor", 17.2, "bonk", 0.4, None), ("factory_floor", 20.7, "click", 0.5, None),
    ("clue", 0.0, "hum", 0.15, 18), ("clue", 0.2, "steps", 0.45, 5.0), ("clue", 3.4, "chime", 0.35, None), ("clue", 5.0, "sting", 0.4, None),
    ("clue", 7.1, "squeak", 0.6, None), ("clue", 7.2, "steps", 0.5, 1.0), ("clue", 8.9, "rumble", 0.9, 2.0), ("clue", 9.0, "gobble", 0.6, None),
    ("clue", 9.2, "creak", 0.5, None), ("clue", 9.6, "jingle", 0.4, 1.4), ("clue", 11.4, "click", 0.3, None), ("clue", 13.7, "sting", 0.8, None),
    ("clue", 13.4, "steps", 0.4, 1.1), ("clue", 17.2, "drill", 0.25, 0.8),
    ("snowmobile", 0.0, "snowmobile", 0.7, 17.4), ("snowmobile", 0.0, "wind", 0.5, 20), ("snowmobile", 8.7, "whoosh", 0.7, None),
    ("snowmobile", 8.9, "gobble", 0.6, None), ("snowmobile", 9.1, "flap", 0.5, None), ("snowmobile", 9.95, "thud", 0.8, None),
    ("snowmobile", 9.95, "snowball", 0.5, None), ("snowmobile", 13.1, "whoosh", 0.8, None), ("snowmobile", 13.2, "jingle", 0.4, 1.0),
    ("snowmobile", 15.2, "sting", 0.6, None), ("snowmobile", 17.4, "slide", 0.8, 1.6), ("snowmobile", 19.0, "engine", 0.25, 1.0),
    ("glacier_approach", 0.0, "wind", 0.5, 16), ("glacier_approach", 0.0, "hum", 0.25, 16), ("glacier_approach", 0.3, "sting", 0.5, None),
    ("glacier_approach", 0.6, "steps_snow", 0.35, 3.2), ("glacier_approach", 1.0, "steps_boot", 0.3, 4.8), ("glacier_approach", 5.6, "radio_static", 0.2, 1.0),
    ("glacier_approach", 9.2, "steps_boot", 0.4, 4.4), ("glacier_approach", 12.0, "growl", 0.5, None), ("glacier_approach", 12.0, "slide", 0.3, 0.5),
    ("glacier_approach", 14.4, "chime", 0.3, None),
]
