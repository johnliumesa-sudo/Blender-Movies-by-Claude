"""
SECRET AGENT TURKEY - the whole 9-minute film, shot by shot, for Blender 4.5+.

REQUIRES turkey_model.py, chase_scene.py and film_scenes.py in the same folder.

The film is a list of 39 shots (see SHOTS near the bottom) that add up to
exactly 9 minutes. Each shot cuts between several camera angles and is built
as its own Blender scene:

  Inside Blender:  set SHOT below to a number (1-39) or a name, Run Script,
                   then Numpad 0 for the camera view and Space to play.
  One shot:        blender --python film.py -- --shot corner
  Every shot:      blender --background --python film.py -- --all shots/
                   (saves shots/01_title.blend ... shots/39_credits.blend)
  List the shots:  blender --background --python film.py -- --list

Story: Dog (a turkey; "Dog" is his cover name) studies a map while the barn
sleeps, wakes his friend Cat, sneaks out, gets spotted, and is chased by three
farmers through the mega-farm - round the silos, along the packing line,
through the crate yard and over the fence - into a cornfield, down a trapdoor,
and onto the briefing table of a secret base, where everyone stares at him.
"""

import importlib.util
import math
import os
import random
import sys

import bpy
from mathutils import Matrix, Vector

# ---------------------------------------------------------------- settings --
SHOT = 1                            # which shot to build when run from Blender
DIRECTOR = "Aaron Liu"
FILM_TITLE = "SECRET AGENT TURKEY"
OUTLINES = True                     # cartoon ink lines around the characters
CAPTIONS = "characters"             # "characters": only name tags (for a voiced film)
                                    # "all": every scribbled caption and sound effect
SCRIBBLE_FONT = ""                  # path to a .ttf handwriting font ("" = auto)

FPS = 24
TURKEY_SCALE = 0.75
CHASE_SPEED = 3.8                   # units per second
RENDER_FOLDER = "//../renders_final/frames/"   # where each shot's frames are written

PAPER = (1.0, 0.97, 0.88, 1.0)      # scribble colours
YELLOW = (1.0, 0.85, 0.15, 1.0)
RED = (1.0, 0.22, 0.15, 1.0)
CYAN = (0.45, 0.9, 1.0, 1.0)
INK = (0.02, 0.02, 0.03, 1.0)
SMOKE = (0.80, 0.80, 0.83, 1.0)
STEAM = (0.95, 0.96, 1.0, 1.0)
DUST = (0.62, 0.55, 0.42, 1.0)

YARD = (0.17, 0.17, 0.18, 1.0)
STRAW_FLOOR = (0.55, 0.42, 0.20, 1.0)
PLANK = (0.45, 0.30, 0.16, 1.0)
METAL = (0.50, 0.53, 0.56, 1.0)
METAL_DARK = (0.22, 0.24, 0.27, 1.0)
RUST = (0.50, 0.22, 0.10, 1.0)
CRATE = (0.60, 0.42, 0.20, 1.0)
BELT = (0.05, 0.05, 0.06, 1.0)
CARTON = (0.80, 0.74, 0.62, 1.0)
TILE = (0.10, 0.12, 0.16, 1.0)
WALL = (0.16, 0.19, 0.24, 1.0)
SHIRTS = [(0.62, 0.07, 0.06, 1.0), (0.85, 0.62, 0.08, 1.0), (0.10, 0.42, 0.16, 1.0)]


# ------------------------------------------------------- the other scripts --
def _load(name):
    folders = []
    if "__file__" in globals():
        folders.append(os.path.dirname(os.path.abspath(__file__)))
    for text in bpy.data.texts:
        if text.filepath:
            folders.append(os.path.dirname(bpy.path.abspath(text.filepath)))
    if bpy.data.filepath:
        folders.append(os.path.dirname(bpy.data.filepath))
    folders.append(os.getcwd())
    for folder in folders:
        path = os.path.join(folder, name + ".py")
        if os.path.isfile(path):
            spec = importlib.util.spec_from_file_location(name, path)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module
    raise SystemExit(f"film.py needs {name}.py in the same folder.")


fs = _load("film_scenes")           # sets, cameras, baking, agents
cs, tm = fs.cs, fs.tm               # the farmer, the turkey
ramp, blend, add_turn, link = fs.ramp, fs.blend, fs.add_turn, fs.link
SIDES = cs.SIDES
V = Vector


def frame_of(t):
    return round(t * FPS) + 1


def pulse(t, start, end, fade=0.3):
    """1 between start and end, easing in and out."""
    return ramp(t, start, start + fade) * (1 - ramp(t, end - fade, end))


def wrap_angle(a):
    return (a + math.pi) % (2 * math.pi) - math.pi


# ------------------------------------------------------------------- paths --
class Path:
    """Where a character is over time: a list of (time, x, y[, z]) waypoints.

    Corners are rounded, and the path also knows the heading, the distance
    covered (which drives the footsteps) and the speed at any moment.
    """

    def __init__(self, points, facing=None):
        self.points = [(p[0], V((p[1], p[2], p[3] if len(p) > 3 else 0.0)))
                       for p in points]
        self.facing = facing
        count = int((self.points[-1][0] + 2.0) * FPS) + 2
        self.pos = [self._smooth(i / FPS) for i in range(count)]
        heading = facing
        if heading is None:
            heading = 0.0
            for (_, a), (_, b) in zip(self.points, self.points[1:]):
                if (b - a).xy.length > 0.05:
                    heading = math.atan2(b.y - a.y, b.x - a.x)
                    break
        self.head, self.dist = [], [0.0]
        for i in range(count):
            step = self.pos[min(i + 2, count - 1)] - self.pos[max(i - 2, 0)]
            if step.xy.length > 0.02:
                turn = wrap_angle(math.atan2(step.y, step.x) - heading)
                heading += max(-0.3, min(0.3, turn))
            self.head.append(heading)
            if i:
                self.dist.append(self.dist[-1] + (self.pos[i] - self.pos[i - 1]).xy.length)

    def _raw(self, t):
        pts = self.points
        if t <= pts[0][0]:
            return pts[0][1]
        for (t0, a), (t1, b) in zip(pts, pts[1:]):
            if t <= t1:
                return a.lerp(b, (t - t0) / max(t1 - t0, 1e-6))
        return pts[-1][1]

    def _smooth(self, t):
        return (self._raw(t - 0.12) + self._raw(t) + self._raw(t + 0.12)) / 3

    def _read(self, table, t):
        x = min(max(t * FPS, 0.0), len(table) - 1.001)
        i = int(x)
        return table[i] + (table[i + 1] - table[i]) * (x - i)

    def at(self, t):
        return V(self._read(self.pos, t))

    def heading(self, t):
        return self._read(self.head, t)

    def distance(self, t):
        return self._read(self.dist, t)

    def speed(self, t):
        return (self.distance(t + 0.1) - self.distance(t - 0.1)) / 0.2

    def after(self, delay, dx=0.0, dy=0.0):
        """The same route, later and slightly to one side (for followers)."""
        return Path([(t + delay, p.x + dx, p.y + dy, p.z) for t, p in self.points],
                    self.facing)


def loop_path(centre, radius_x, radius_y, start_time, laps, lap_seconds,
              start_angle=math.pi, lead_in=None, lead_out=None):
    """Clockwise laps round a point, with optional entry and exit waypoints."""
    points = list(lead_in or [])
    steps = int(laps * 24)
    for i in range(steps + 1):
        a = start_angle - 2 * math.pi * i / 24
        points.append((start_time + lap_seconds * i / 24,
                       centre[0] + radius_x * math.cos(a),
                       centre[1] + radius_y * math.sin(a)))
    return Path(points + list(lead_out or []))


# -------------------------------------------------------------- the turkey --
TILT = 0.30                         # how upright a turkey stands
FOLD = (1.15, 1.3)                  # a folded wing: pitch, yaw
FACE_KEYS = ("fold", "tail_fold", "lids", "jaw", "worry", "glance", "tuck")
LOOKS = {                           # feather colours for different turkeys
    "bronze": {},
    "grey": dict(BODY=(0.60, 0.60, 0.58, 1), BREAST=(0.86, 0.86, 0.84, 1),
                 FEATHER_BROWN=(0.74, 0.74, 0.71, 1), COVERT=(0.52, 0.52, 0.5, 1),
                 FEATHER_TIP=(0.98, 0.98, 0.95, 1)),
    "dark": dict(BODY=(0.06, 0.045, 0.035, 1), BREAST=(0.11, 0.07, 0.045, 1),
                 FEATHER_BROWN=(0.15, 0.09, 0.05, 1), COVERT=(0.19, 0.11, 0.055, 1)),
    "red": dict(BODY=(0.42, 0.15, 0.07, 1), BREAST=(0.56, 0.22, 0.09, 1),
                FEATHER_BROWN=(0.50, 0.20, 0.08, 1), COVERT=(0.62, 0.28, 0.10, 1),
                FEATHER_TIP=(0.95, 0.90, 0.80, 1)),
}


def turkey_stand(t=0.0, seed=0.0):
    """Standing on the ground, wings folded small against the body, breathing."""
    breath = math.sin(1.7 * t + seed)
    pose = {"lift": -0.46 + 0.006 * breath, "Body": (TILT, 0, 0),
            "Head": (-TILT, 0, 0), "Tail": (0.04 * breath, 0, 0), "fold": 1.0}
    for side, s in SIDES:
        pose[f"Thigh_{s}"] = (0.548 - TILT, 0, 0)
        pose[f"Shank_{s}"] = (0.867, 0, 0)
        pose[f"Foot_{s}"] = (1.727, 0, 0)
        pose[f"Wing1_{s}"] = (FOLD[0], FOLD[1] * side, 0)
    return pose


def turkey_sleep(t=0.0, seed=0.0):
    """Roosting: body on the floor, head tucked onto the chest, eyes shut."""
    breath = math.sin(1.1 * t + seed)
    pose = {"lift": -0.68 + 0.014 * breath, "Neck1": (0.1, 0, 0),
            "Neck2": (-0.35 + 0.03 * breath, 0, 0), "Head": (-0.55, 0, 0.08),
            "Tail": (-0.5, 0, 0), "fold": 1.0, "tail_fold": 1.0, "lids": 1.0,
            "tuck": 1.0}                                 # legs folded away underneath
    for side, s in SIDES:
        pose[f"Wing1_{s}"] = (FOLD[0], FOLD[1] * side, 0)
    return pose


def turkey_gait(pose, phase, amount=1.0, run=0.0, t=0.0):
    """Add footsteps. `phase` counts strides; `run` (0-1) opens the wings."""
    for side, s in SIDES:
        p = 2 * math.pi * (phase + (0.0 if s == "L" else 0.5))
        swing, up = math.sin(p), max(0.0, math.cos(p))
        add_turn(pose, f"Thigh_{s}", pitch=0.7 * swing * amount)
        add_turn(pose, f"Shank_{s}", pitch=-0.7 * up * amount)
        add_turn(pose, f"Foot_{s}", pitch=(0.4 * up - 0.7 * swing) * amount)
        if run > 0:
            flutter = 0.35 * math.sin(22 * t + side)
            pose[f"Wing1_{s}"] = (FOLD[0] * (1 - 0.6 * run), FOLD[1] * side * (1 - 0.5 * run),
                                  side * run * (0.25 + flutter))
    if run > 0:
        pose["fold"] = pose.get("fold", 0.0) * (1 - run)
    bob = math.sin(4 * math.pi * phase)
    pose["lift"] = pose.get("lift", 0.0) + 0.035 * amount * abs(math.sin(2 * math.pi * phase))
    add_turn(pose, "Neck1", pitch=0.2 * amount * bob)
    add_turn(pose, "Head", pitch=-0.2 * amount * bob)
    add_turn(pose, "Tail", yaw=0.3 * amount * math.sin(2 * math.pi * phase))
    add_turn(pose, "Body", pitch=-0.12 * run, roll=0.07 * amount * math.sin(2 * math.pi * phase))


def turkey_look(pose, yaw=0.0, pitch=0.0):
    add_turn(pose, "Neck2", yaw=0.4 * yaw)
    add_turn(pose, "Head", yaw=0.6 * yaw, pitch=pitch)


def turkey_face(pose, worry=0.0, glance=0.0, lids=0.0, jaw=0.0):
    """worry: +1 anxious brows, -1 determined.  glance: +1 eyes forward, -1 back.
    lids: 1 shut, 0 open, -0.6 wide with shock.  jaw: 1 beak wide open."""
    pose.update(worry=worry, glance=glance, lids=lids, jaw=jaw)


def turkey_present(pose, amount):
    """Bring both wings round to the front, as if holding something."""
    for side, s in SIDES:
        folded = pose[f"Wing1_{s}"]
        held = (1.0, -1.0 * side, 0.0)
        pose[f"Wing1_{s}"] = tuple(a + (b - a) * amount for a, b in zip(folded, held))
    pose["fold"] = pose.get("fold", 0.0) * (1 - amount)


def finish_pose(pose):
    """Turn the expression values in a turkey pose into bone movements."""
    if not any(key in pose for key in FACE_KEYS):
        return pose
    fold, tail_fold, lids, jaw, worry, glance, tuck = (pose.pop(key, 0.0) for key in FACE_KEYS)
    pose["scale"] = {"Wing1_L": 1 - 0.42 * fold, "Wing1_R": 1 - 0.42 * fold,
                     "Tail": 1 - 0.35 * tail_fold,
                     "Thigh_L": 1 - 0.97 * tuck, "Thigh_R": 1 - 0.97 * tuck}
    for side, s in SIDES:
        pose[f"Lid_{s}"] = (0, 0, -1.57 * lids * side)
        pose[f"Brow_{s}"] = (0.55 * worry, 0, 0)
    pose["Jaw"] = (-0.6 * jaw, 0, 0)
    pose["Pupils"] = (-0.055 * glance, 0, 0)
    return pose


def startled(pose, t, when, hold=1.2):
    """A full-body fright: hop, wings out, eyes wide, beak open, a shiver."""
    k = pulse(t, when, when + hold, 0.1)
    if k <= 0:
        return pose
    hop = math.sin(math.pi * min(max((t - when) / 0.45, 0.0), 1.0))
    pose["lift"] = pose.get("lift", 0.0) + 0.4 * hop
    pose["fold"] = pose.get("fold", 0.0) * (1 - k)
    for side, s in SIDES:
        folded = pose.get(f"Wing1_{s}", (0, 0, 0))
        flung = (0.2, 0.0, 0.55 * side)
        pose[f"Wing1_{s}"] = tuple(a + (b - a) * k for a, b in zip(folded, flung))
    pose["lids"] = -0.6 * k
    pose["jaw"] = max(pose.get("jaw", 0.0), 0.9 * k)
    pose["worry"] = max(pose.get("worry", 0.0), k)
    add_turn(pose, "Tail", pitch=0.35 * k)
    add_turn(pose, "Body", roll=0.05 * math.sin(42 * t) * k)
    add_turn(pose, "Neck1", pitch=0.25 * k)
    return pose


def gait_phase(path, t, tiptoe=False, dt=1.0 / 96):
    """Steps taken by time t: the integral of speed / stride. (distance / stride(speed) jumps whenever the
    speed, and so the stride, changes - legs snapped to a new phase. Integrating keeps every step whole.)"""
    cache = path.__dict__.setdefault("_gait", {})
    table = cache.setdefault(tiptoe, [0.0])
    n = int(max(0.0, t) / dt)
    while len(table) <= n + 1:
        k = len(table) - 1
        v = path.speed((k + 0.5) * dt)
        stride = 0.32 if tiptoe else 0.5 + 0.12 * min(v, 4.0)
        table.append(table[-1] + v / stride * dt)
    a = max(0.0, t) / dt - n
    return table[n] * (1 - a) + table[n + 1] * a


def turkey_actor(path=None, at=(0, 0, 0), heading=0.0, look=None, worry=None,
                 glance=None, tiptoe=False, asleep=None, extra=None, seed=0.0,
                 lids=None, talk=(), startle=None, crouch=None):
    """A turkey on the ground. look/worry/glance/lids/asleep/crouch are functions of t.
    talk: [(start, end), ...] when the beak flaps.  startle: time of a fright."""
    def pose_at(t):
        pose = turkey_stand(t, seed)
        if path:
            speed = path.speed(t)
            amount = min(1.0, speed / 0.5) * (1.35 if tiptoe else 1.0)
            turkey_gait(pose, gait_phase(path, t, tiptoe), amount,
                        run=ramp(speed, 2.2, 3.4), t=t)
        if look:
            result = look(t)
            turkey_look(pose, *(result if isinstance(result, tuple) else (result,)))
        blink = 1.0 if ((t * 0.31 + seed * 0.37 + 0.2) % 1.0) < 0.04 else 0.0
        jaw = max([0.35 + 0.35 * math.sin(21 * t) for a, b in talk if a <= t <= b] or [0.0])
        turkey_face(pose, worry(t) if worry else 0.2, glance(t) if glance else 0.0,
                    max(lids(t) if lids else 0.0, blink), jaw)
        if crouch:
            low = {k: v for k, v in pose.items() if k[:5] in ("Thigh", "Shank", "Foot_")}
            pose = blend(pose, dict(turkey_sleep(t, seed), lids=0.0, tuck=0.0, lift=-0.58,
                                    Head=(-0.3, 0, 0), **low), crouch(t))
        if asleep:
            pose = blend(pose, turkey_sleep(t, seed), asleep(t))
        if startle is not None:
            pose = startled(pose, t, startle)
        if extra:
            pose = extra(pose, t) or pose
        pose.setdefault("at", path.at(t) if path else V(at))
        pose.setdefault("heading", path.heading(t) if path else heading)
        return pose
    return pose_at


def turkey_flyer(at, heading=0.0, extra=None):
    """A turkey in the air; `at` and `heading` are functions of t."""
    def pose_at(t):
        pose = fs.flying(t)
        turkey_face(pose, 0.8, 0.5, -0.4, 0.6)
        if extra:
            pose = extra(pose, t) or pose
        pose["at"] = at(t)
        pose["heading"] = heading(t) if callable(heading) else heading
        return pose
    return pose_at


# ----------------------------------------------------------------- farmers --
F_STAND = fs.STAND
F_FALLEN = dict(lift=-0.74, Hips=(-1.45, 0, 0), Head=(0.5, 0, 0),
                UpperArm_L=(0.3, 0, -0.25), UpperArm_R=(0.3, 0, 0.25),
                Thigh_L=(0.15, 0, 0), Thigh_R=(-0.1, 0, 0), Net=(0, 0, -0.4))


def farmer_actor(path=None, at=(0, 0, 0), heading=0.0, look=None, extra=None,
                 gait=None):
    """A farmer who stands when still and sprints (swatting) when moving."""
    def pose_at(t):
        pose = dict(F_STAND)
        if path:
            speed = path.speed(t) if gait is None else CHASE_SPEED
            travelled = gait(t) if gait else path.distance(t)
            pose = blend(pose, fs.running(travelled / fs.RUN_SPEED),
                         ramp(speed, 0.2, 3.0))
        if look:
            yaw = look(t)
            add_turn(pose, "Neck", yaw=0.4 * yaw)
            add_turn(pose, "Head", yaw=0.6 * yaw)
        if extra:
            pose = extra(pose, t) or pose
        pose.setdefault("at", path.at(t) if path else V(at))
        pose.setdefault("heading", path.heading(t) if path else heading)
        return pose
    return pose_at


def tumble(when, slide=0.35):
    """An `extra` that sends a farmer sprawling at time `when`."""
    def extra(pose, t):
        return blend(pose, F_FALLEN, ramp(t, when, when + slide))
    return extra


def agent_actor(pos, facing, kind, notice, target, seed=0, extra=None):
    """An agent busy with something until `notice`, then staring at `target`."""
    swing = wrap_angle(math.atan2(target[1] - pos[1], target[0] - pos[0]) - facing)

    def pose_at(t):
        pose = fs.agent_idle(kind, min(t, notice), seed)
        k = ramp(t, notice, notice + 0.28)
        pose["Head"] = tuple(v * (1 - k) for v in pose.get("Head", (0, 0, 0)))
        for bone, share in (("Spine", 0.1), ("Chest", 0.1), ("Neck", 0.1), ("Head", 0.2)):
            add_turn(pose, bone, yaw=share * swing * k)
        if extra:
            pose = extra(pose, t) or pose
        pose["heading"] = facing + 0.5 * swing * k
        pose["at"] = V((pos[0], pos[1], 0))
        return pose
    return pose_at


# ------------------------------------------------------------------- props --
def glow_set(build, name, rgba, strength):
    """Build a Set through `build(sets)` and make it glow."""
    sets = fs.Set()
    build(sets)
    obj = sets.build(name)
    obj.data.materials.clear()
    obj.data.materials.append(fs.glow_material(name + "_Glow", rgba, strength))
    return obj


def add_lamp(location, energy, colour=(1.0, 0.82, 0.6), kind="POINT", aim=None):
    data = bpy.data.lights.new("Lamp", kind)
    data.energy = energy
    data.color = colour
    if kind == "SPOT":
        data.spot_size = 0.85
        data.spot_blend = 0.4
    lamp = link(bpy.data.objects.new("Lamp", data))
    lamp.location = location
    if aim is not None:
        lamp.rotation_euler = V(aim).to_track_quat("-Z", "Y").to_euler()
    return lamp


def give_flashlight(farmer):
    lamp = add_lamp((0.35, -0.25, 1.2), 2500, (1.0, 0.95, 0.8), "SPOT", (1, 0, -0.33))
    lamp.data.spot_size = 0.6
    lamp.parent = farmer
    return lamp


def give_hat(turkey):
    """A tiny black fedora: every secret agent needs one."""
    parts = tm.Parts()
    head = {"Head": 1.0}
    parts.blob((0.685, 0, 1.40), (0.12, 0.115, 0.012), INK, head)
    parts.blob((0.68, 0, 1.435), (0.07, 0.066, 0.05), INK, head)
    parts.blob((0.68, 0, 1.415), (0.073, 0.069, 0.012), RED, head)
    return parts.to_object("AgentHat", turkey, fs.paint_material())


def give_map(shot, turkey, appear, vanish=None):
    """A folded farm map that pops into the turkey's wings at time `appear`."""
    sheet = fs.Set()
    sheet.weights_for_all = {"Body": 1.0}
    centre, turn = V((0.66, -0.05, 1.05)), -0.75
    spin = Matrix.Rotation(turn, 4, "Z")

    def piece(y, z, w, h, colour, depth=0.0):
        sheet.box(centre + spin @ V((-0.014 - depth, y, z)), (0.012, w, h), colour, turn)

    sheet.box(centre, (0.016, 0.62, 0.44), PAPER, turn)
    piece(-0.18, 0.08, 0.16, 0.12, fs.BARN_RED)
    piece(0.20, 0.02, 0.16, 0.30, fs.GRASS)
    piece(0.0, -0.12, 0.10, 0.07, METAL)
    for i in range(6):
        piece(-0.14 + 0.055 * i, -0.02 - 0.012 * (i % 2), 0.03, 0.014, RED, 0.004)
    piece(0.20, 0.02, 0.07, 0.02, RED, 0.006)
    piece(0.20, 0.02, 0.02, 0.07, RED, 0.006)
    obj = sheet.to_object("FarmMap", turkey, fs.paint_material())
    keys = [(1, 0.0), (shot.frame(appear) - 3, 0.0), (shot.frame(appear), 1.0)]
    if vanish:
        keys += [(shot.frame(vanish), 1.0), (shot.frame(vanish) + 3, 0.0)]
    for frame, size in keys:
        obj.scale = (size, size, size)
        obj.keyframe_insert("scale", frame=max(frame, 1))
    return obj


# ---------------------------------------------------------------- scribbles --
_cache = {}


def scribble_font():
    """A handwriting font if the computer has one, else Blender's default."""
    if "font" not in _cache:
        candidates = [SCRIBBLE_FONT,
                      "C:/Windows/Fonts/Inkfree.ttf", "C:/Windows/Fonts/segoepr.ttf",
                      "C:/Windows/Fonts/comic.ttf",
                      "/System/Library/Fonts/Supplemental/Chalkduster.ttf",
                      "/System/Library/Fonts/Supplemental/Comic Sans MS.ttf",
                      "/usr/share/fonts/truetype/comic-neue/ComicNeue-Bold.ttf"]
        _cache["font"] = None
        for path in candidates:
            if path and os.path.isfile(path):
                try:
                    _cache["font"] = bpy.data.fonts.load(path)
                    break
                except RuntimeError:
                    pass
    font = _cache["font"]
    return font if font and font.name in bpy.data.fonts else None


def ink(colour):
    key = ("ink", tuple(colour))
    mat = _cache.get(key)
    if mat is None or mat.name not in bpy.data.materials:
        mat = _cache[key] = fs.glow_material("Ink", colour, 1.0)
    return mat


class Shot:
    """One shot of the film: bakes actors, cuts between camera angles, draws scribbles.

    Builders work in "story time". A shot can show just a window of its story
    (window=(start, end)) and can play it faster than written: the film length
    `seconds` and the window together set the pace.
    """

    def __init__(self, name, seconds, window=None):
        self.name, self.seconds = name, seconds
        self.t0, self.t1 = window or (0.0, float(seconds))
        self.pace = (self.t1 - self.t0) / seconds
        self.rng = random.Random(name)
        self.outlined = bpy.data.collections.new("Outlined")
        bpy.context.scene.collection.children.link(self.outlined)
        self.master, self.cutaways, self.lens = None, [], 35
        self.target = link(bpy.data.objects.new("CameraTarget", None))
        data = bpy.data.cameras.new("FilmCamera")
        data.clip_end = 1000
        self.cam = link(bpy.data.objects.new("FilmCamera", data))
        track = self.cam.constraints.new("TRACK_TO")
        track.target = self.target
        track.track_axis, track.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"
        bpy.context.scene.camera = self.cam

    # -- time --
    def story(self, film_time):
        return self.t0 + film_time * self.pace

    def frame(self, t):
        """The film frame at story time t."""
        return max(1, round((t - self.t0) / self.pace * FPS) + 1)

    def frames(self):
        """(frame, story time) for every keyframe of the shot."""
        for frame, film_time in fs.frames(self.seconds):
            yield frame, self.story(film_time)

    def _on_screen(self, start, end):
        return end > self.t0 and start < self.t1

    # -- actors and camera --
    def _outline(self, arm):
        for obj in (arm, *arm.children):
            if obj.name not in self.outlined.objects:
                self.outlined.objects.link(obj)

    def actor(self, arm, pose_at):
        fs.bake(arm, "Shot", self.seconds,
                lambda film_time: finish_pose(pose_at(self.story(film_time))))
        self._outline(arm)
        return arm

    def extra(self, arm, pose):
        """A background character holding one pose for the whole shot."""
        fs.bake(arm, "Shot", 1.0 / FPS, lambda t: finish_pose(dict(pose)))
        self._outline(arm)
        return arm

    @staticmethod
    def _fn(value):
        return value if callable(value) else (lambda t: V(value))

    def camera(self, position, target, lens=35):
        """The main angle for the shot."""
        self.master = (self._fn(position), self._fn(target), lens)
        self.lens = lens
        return self.cam

    def cut(self, start, end, position, target, lens=35):
        """Cut to another angle between two story times, then back."""
        self.cutaways.append((start, end, self._fn(position), self._fn(target), lens))

    def finish(self):
        """Key the camera on every frame, so cuts are clean."""
        for frame in range(1, round(self.seconds * FPS) + 2):
            t = self.story((frame - 1) / FPS)
            position, target, lens = self.master
            for start, end, cut_position, cut_target, cut_lens in self.cutaways:
                if start <= t < end:
                    position, target, lens = cut_position, cut_target, cut_lens
            self.cam.location = position(t)
            self.target.location = target(t)
            self.cam.data.lens = lens
            self.cam.keyframe_insert("location", frame=frame)
            self.target.keyframe_insert("location", frame=frame)
            self.cam.data.keyframe_insert("lens", frame=frame)

    # -- scribbles --
    def _holder(self, start, end, grow=0.0):
        holder = link(bpy.data.objects.new("Scribble", None))
        wiggle = link(bpy.data.objects.new("Wiggle", None))
        wiggle.parent = holder
        first, last = self.frame(start), self.frame(min(end, self.t1))
        for frame, size in ((1, 0.0), (first - 1, 0.0), (first, 1.0),
                            (last, 1.0 + grow), (last + 1, 0.0)):
            holder.scale = (size, size, size)
            holder.keyframe_insert("scale", frame=max(frame, 1))
        for frame in range(first, last + 1, 3):                 # hand-drawn wobble
            wiggle.rotation_euler = (0, 0, self.rng.uniform(-0.045, 0.045))
            size = 1 + self.rng.uniform(-0.04, 0.04)
            wiggle.scale = (size, size, size)
            wiggle.keyframe_insert("rotation_euler", frame=frame)
            wiggle.keyframe_insert("scale", frame=frame)
        return holder, wiggle

    def _text(self, body, size, colour, parent):
        for shade, offset in ((INK, V((size * 0.07, -size * 0.07, -0.004))),
                              (colour, V())):
            curve = bpy.data.curves.new("ScribbleText", "FONT")
            curve.body = body
            curve.size = size
            curve.align_x = curve.align_y = "CENTER"
            font = scribble_font()
            if font:
                curve.font = font
            curve.materials.append(ink(shade))
            obj = link(bpy.data.objects.new("ScribbleText", curve))
            obj.parent = parent
            obj.location = offset

    def _arrow(self, length, size, colour, parent, angle=0.0):
        """A wobbly hand-drawn arrow pointing down (angle turns it)."""
        curve = bpy.data.curves.new("ScribbleArrow", "CURVE")
        curve.dimensions = "3D"
        curve.bevel_depth = size * 0.045
        curve.materials.append(ink(colour))

        def stroke(points):
            spline = curve.splines.new("POLY")
            spline.points.add(len(points) - 1)
            for point, (x, y) in zip(spline.points, points):
                point.co = (x, y, 0, 1)

        top, tip = -size * 0.75, -size * 0.75 - length
        steps = 7
        stroke([(size * 0.12 * math.sin(i * 1.7) * (i not in (0, steps)),
                 top + (tip - top) * i / steps) for i in range(steps + 1)])
        stroke([(-size * 0.28, tip + size * 0.34), (0, tip), (size * 0.30, tip + size * 0.30)])
        obj = link(bpy.data.objects.new("ScribbleArrow", curve))
        obj.parent = parent
        obj.rotation_euler = (0, 0, angle)

    def caption(self, text, start, end, y=-0.42, x=0.0, size=0.07, colour=PAPER,
                keep=False):
        """Scribbled text stuck to the screen (y: -0.5 bottom ... 0.5 top).
        Only drawn when CAPTIONS is "all", unless keep=True (titles, credits)."""
        if (CAPTIONS != "all" and not keep) or not self._on_screen(start, end):
            return
        holder, wiggle = self._holder(start, end)
        holder.parent = self.cam
        holder.location = (x, y, -2.0 * self.lens / 35.0)
        self._text(text, size, colour, wiggle)

    def whisper(self, text, start, end, x=0.0, y=0.3):
        """A small caption for whispered lines; always drawn."""
        self.caption(text, start, end, y=y, x=x, size=0.05, colour=CYAN, keep=True)

    def _billboard(self, where, start, end, grow=0.0):
        holder, wiggle = self._holder(start, end, grow)
        face = holder.constraints.new("COPY_ROTATION")
        face.target = self.cam
        if callable(where):
            for frame, t in self.frames():
                if start - 0.2 <= t <= end + 0.2:
                    holder.location = where(t)
                    holder.keyframe_insert("location", frame=frame)
        else:
            holder.location = where
        return wiggle

    def label(self, text, where, start, end, size=0.3, arrow=0.5, colour=YELLOW,
              rise=1.6, character=False):
        """A name tag floating above a point in the scene, with an arrow.
        character=True marks a character introduction, which is always drawn."""
        if (CAPTIONS != "all" and not character) or not self._on_screen(start, end):
            return
        spot = (lambda t: where(t) + V((0, 0, rise))) if callable(where) \
            else V(where) + V((0, 0, rise))
        wiggle = self._billboard(spot, start, end)
        self._text(text, size, colour, wiggle)
        if arrow:
            self._arrow(arrow, size, colour, wiggle)

    def burst(self, text, where, start, hold=1.0, size=0.4, colour=RED, rise=1.3):
        """A sound effect or reaction that pops up in the scene and swells."""
        if CAPTIONS != "all" or not self._on_screen(start, start + hold):
            return
        spot = (lambda t: where(t) + V((0, 0, rise))) if callable(where) \
            else V(where) + V((0, 0, rise))
        wiggle = self._billboard(spot, start, start + hold, grow=0.35)
        self._text(text, size, colour, wiggle)

    # -- smoke and dust --
    def _puff_mesh(self, colour):
        key = ("puff", tuple(colour))
        if key not in _cache:
            cloud = fs.Set()
            for x, y, z, r in ((0, 0, 0, 0.5), (0.32, 0.1, 0.12, 0.36), (-0.3, -0.05, 0.1, 0.38),
                               (0.05, 0.2, 0.3, 0.34), (0, -0.25, 0.22, 0.3)):
                cloud.ball((x, y, z), (r, r, r * 0.85), colour)
            shape = cloud.build("PuffShape")
            _cache[key] = shape.data
            bpy.data.objects.remove(shape)
        return _cache[key]

    def _puff(self, colour):
        puff = link(bpy.data.objects.new("Puff", self._puff_mesh(colour)))
        self.outlined.objects.link(puff)
        puff.rotation_euler = (0, 0, self.rng.uniform(0, 6.28))
        return puff

    def smoke(self, source, start=0.0, end=None, puffs=7, life=2.6, rise=2.4,
              size=0.55, drift=(0.5, 0.1, 0), colour=SMOKE, gate=None):
        """A stream of cartoon puffs rising from a point (or a moving point).
        `gate(t)` can switch it on and off, e.g. dust only while running."""
        end = self.t1 if end is None else end
        at = source if callable(source) else (lambda t: V(source))
        drift = V(drift)
        for i in range(puffs):
            puff = self._puff(colour)
            sway, spin = self.rng.uniform(-1, 1), self.rng.uniform(0, 6.28)
            for frame, t in self.frames():
                age = ((t - start) / life + i / puffs) % 1.0
                born = t - age * life
                alive = start <= born <= end and (gate is None or gate(born))
                swell = math.sin(math.pi * age) ** 0.6 if alive else 0.0
                puff.location = (at(born) + drift * (age * life)
                                 + V((0.15 * sway * math.sin(3 * age + spin),
                                      0.15 * sway * math.cos(2 * age + spin), rise * age)))
                scale = size * (0.4 + 0.8 * age) * swell
                puff.scale = (scale, scale, scale)
                puff.keyframe_insert("location", frame=frame)
                puff.keyframe_insert("scale", frame=frame)

    def dust(self, path, colour=DUST):
        """Puffs kicked up behind a runner."""
        self.smoke(path.at, puffs=5, life=0.8, rise=0.4, size=0.32, drift=(0, 0, 0),
                   colour=colour, gate=lambda t: path.speed(t) > 2.2)

    def poof(self, point, when, count=9, size=0.6, reach=1.6, colour=DUST, life=1.1):
        """A burst of puffs flying outward: a crash, a landing, a net coming down."""
        point = V(point)
        for i in range(count):
            puff = self._puff(colour)
            angle = 2 * math.pi * i / count + self.rng.uniform(-0.2, 0.2)
            for frame, t in self.frames():
                age = (t - when) / life
                inside = 0.0 <= age <= 1.0
                out = reach * (1 - (1 - age) ** 2) if inside else 0.0
                puff.location = point + V((out * math.cos(angle), out * math.sin(angle),
                                           0.35 * out))
                scale = size * (0.6 + 0.6 * age) * math.sin(math.pi * age) ** 0.5 if inside else 0.0
                puff.scale = (scale, scale, scale)
                puff.keyframe_insert("location", frame=frame)
                puff.keyframe_insert("scale", frame=frame)

    def snores(self, where, until=None, seed=0.0, size=0.28, since=-1.0):
        """Z's drifting up from a sleeper."""
        until = self.t1 if until is None else until
        for i in range(2):
            curve = bpy.data.curves.new("Snore", "FONT")
            curve.body = "Z" if i else "z"
            curve.size = size
            curve.align_x = curve.align_y = "CENTER"
            font = scribble_font()
            if font:
                curve.font = font
            curve.materials.append(ink(CYAN))
            z = link(bpy.data.objects.new("Snore", curve))
            face = z.constraints.new("COPY_ROTATION")
            face.target = self.cam
            for frame, t in self.frames():
                phase = (t / 2.4 + i / 2 + seed) % 1.0
                size_now = (0.4 + 0.9 * phase) * (1.0 if since <= t < until else 0.0)
                z.location = V(where) + V((0.25 + 0.5 * phase, 0, 0.75 + 0.9 * phase))
                z.scale = (size_now,) * 3
                z.keyframe_insert("location", frame=frame)
                z.keyframe_insert("scale", frame=frame)


def off(at, x=0.0, y=0.0, z=0.0):
    """A point that follows `at` (a Path, a function of t, or a fixed point) at an offset."""
    at = at.at if isinstance(at, Path) else at
    if callable(at):
        return lambda t: at(t) + V((x, y, z))
    fixed = V(at) + V((x, y, z))
    return lambda t: fixed


# ---------------------------------------------------------------- lighting --
def night(moon=1.6):
    return fs.add_lighting(sky=(0.012, 0.018, 0.055, 1), sky_strength=1.0,
                           sun_direction=(0.3, 0.5, -0.8), sun_energy=moon,
                           sun_colour=(0.6, 0.72, 1.0))


def daylight():
    return fs.add_lighting(sky=fs.SKY_DAY, sky_strength=1.0,
                           sun_direction=(0.35, 0.45, -0.8), sun_energy=4.0)


def alarm(shot, positions, start):
    """Red beacons that start flashing at `start`."""
    def build(sets):
        for x, y, z in positions:
            sets.ball((x, y, z), (0.22, 0.22, 0.22), RED)
    glow_set(build, "Beacons", (1.0, 0.08, 0.05, 1), 4.0)
    for i, (x, y, z) in enumerate(positions):
        lamp = add_lamp((x, y, z + 0.3), 0.0, (1.0, 0.1, 0.05))
        for frame, t in shot.frames():
            on = 0.5 + 0.5 * math.sin(2 * math.pi * 1.6 * (t - start) + i * 1.3)
            lamp.data.energy = 6000.0 * on if t >= start else 0.0
            lamp.data.keyframe_insert("energy", frame=frame)


# -------------------------------------------------------------------- sets --
BARN_CORNER = V((20, 7, 0))          # south-east corner of the turkey barn
FENCE_X = 80.0
SILOS = [(31, 14), (36, 14), (41, 14)]
CHIMNEYS = [(52, 9.5, 9.6), (12.5, -13, 5.6), (66, 14, 9.6)]
BEACONS = [(22, -8, 7.3), (40, -8, 7.3), (20, 7, 5.6), (46, 4, 6.6), (60, -8, 7.3)]
YARD_CRATES = [(25, -3, 2), (26.3, -3.4, 1), (27.4, -2.2, 3), (33, 1.5, 2),
               (34.2, 1.0, 1), (30, -6.5, 2), (38, -3, 3), (39.2, -3.6, 1)]


def add_crate_stack(sets, x, y, high, size=1.1, rng=None):
    for i in range(high):
        turn = (rng.uniform(-0.25, 0.25) if rng else 0.1 * i)
        sets.box((x, y, size / 2 + i * size), (size, size, size), CRATE, turn)
        sets.box((x, y, size / 2 + i * size), (size * 1.03, size * 0.12, size * 1.03),
                 PLANK, turn)


def add_shed(sets, centre, size, colour=METAL, roof=METAL_DARK):
    x, y = centre
    sx, sy, sz = size
    sets.box((x, y, sz / 2), (sx, sy, sz), colour)
    sets.box((x, y, sz + sz * 0.16), (sx + 0.6, sy + 0.6, sz * 0.32), roof,
             taper=(1.0, 0.03))
    ribs = int(sx / 2)
    for i in range(ribs + 1):
        rx = x - sx / 2 + sx * i / ribs
        sets.box((rx, y - sy / 2 - 0.03, sz / 2), (0.12, 0.06, sz), roof)


def add_corn(sets, xs, ys, keep=lambda x, y: True, spacing=0.6, seed=7):
    rng = random.Random(seed)
    x = xs[0]
    while x <= xs[1]:
        y = ys[0]
        while y <= ys[1]:
            if keep(x, y):
                px, py = x + rng.uniform(-0.12, 0.12), y + rng.uniform(-0.12, 0.12)
                h = rng.uniform(2.1, 2.7)
                sets.stick((px, py, 0), (px, py, h), 0.03, 0.014, fs.CORN, 5)
                sets.stick((px, py, h), (px, py, h + 0.28), 0.03, 0.004, fs.STRAW, 4)
                for k in range(4):
                    a = rng.uniform(0, 2 * math.pi)
                    z = h * (0.28 + 0.16 * k)
                    sets.stick((px, py, z), (px + 0.5 * math.cos(a), py + 0.5 * math.sin(a),
                                             z + rng.uniform(-0.1, 0.25)),
                               0.045, 0.003, fs.CORN_LEAF, 3)
            y += spacing
        x += spacing


def farm_set(corn=False, lamps=True):
    """The mega-farm from outside: barn, silos, sheds, crates, perimeter fence."""
    sets = fs.Set()
    fs.add_ground(sets)
    sets.box((28, 0, 0.01), (106, 64, 0.02), YARD)                # concrete yard

    add_shed(sets, (0, 12), (40, 10, 5), fs.BARN_RED, fs.ROOF)    # turkey barn A
    sets.box((20.04, 12, 1.5), (0.1, 3.0, 3.0), (0.2, 0.05, 0.04, 1))
    add_shed(sets, (58, 12), (24, 12, 6))                         # packing shed
    sets.box((45.96, 12, 1.6), (0.1, 3.4, 3.2), METAL_DARK)
    add_shed(sets, (10, -13), (9, 6, 3.4), (0.75, 0.72, 0.62, 1), RUST)   # staff hut
    sets.box((10, -9.96, 1.1), (1.3, 0.1, 2.2), PLANK)

    for x, y in SILOS:
        sets.stick((x, y, 0), (x, y, 9), 2.3, 2.3, METAL, 20)
        sets.stick((x, y, 9), (x, y, 10.8), 2.35, 0.3, METAL_DARK, 20)
        for z in (2.5, 5, 7.5):
            sets.stick((x, y, z), (x, y, z + 0.12), 2.34, 2.34, METAL_DARK, 20)
    sets.stick((31, 14, 9.6), (41, 14, 9.6), 0.25, 0.25, RUST, 8)   # feed pipes
    sets.stick((41, 14, 9.6), (46, 13, 6.2), 0.25, 0.25, RUST, 8)

    for x, y, high in YARD_CRATES:
        add_crate_stack(sets, x, y, high)
    for x in (48, 51, 54):                                        # oil drums
        sets.stick((x, -6, 0), (x, -6, 1.2), 0.45, 0.45, RUST, 12)

    for x, y, z in BEACONS:                                       # light poles
        if z > 7:
            sets.stick((x, y, 0), (x, y, z), 0.12, 0.08, METAL_DARK, 8)
            sets.box((x, y, z - 0.2), (0.9, 0.3, 0.2), METAL_DARK)

    y = -30.0                                                     # perimeter fence
    while y <= 40.0:
        gate = -8.5 < y < -4.5
        sets.stick((FENCE_X, y, 0), (FENCE_X, y, 2.4), 0.07, 0.07, METAL, 6)
        if not gate and y < 40:
            for z in (0.3, 1.3, 2.3):
                sets.stick((FENCE_X, y, z), (FENCE_X, y + 2, z), 0.025, 0.025, METAL, 4)
            for k in range(1, 6):
                sets.stick((FENCE_X, y + k / 3, 0.3), (FENCE_X, y + k / 3, 2.3),
                           0.01, 0.01, METAL, 3)
        y += 2.0
    for x, y, z in CHIMNEYS:                                      # chimneys
        sets.stick((x, y, z - 3.0), (x, y, z), 0.32, 0.25, RUST, 10)
        sets.stick((x, y, z - 0.15), (x, y, z), 0.34, 0.34, METAL_DARK, 10)

    for dx, dy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):           # water tower
        sets.stick((-9 + 1.9 * dx, -15 + 1.9 * dy, 0), (-9 + 1.4 * dx, -15 + 1.4 * dy, 7),
                   0.12, 0.1, METAL_DARK, 6)
    sets.stick((-9, -15, 7), (-9, -15, 10.2), 2.4, 2.4, METAL, 18)
    sets.stick((-9, -15, 10.2), (-9, -15, 11.4), 2.5, 0.2, RUST, 18)

    green = (0.10, 0.42, 0.14, 1)                                 # tractor
    tx, ty = 19.0, -12.0
    sets.box((tx, ty, 1.0), (2.4, 1.1, 0.9), green)
    sets.box((tx - 0.6, ty, 1.95), (1.1, 1.0, 1.0), green, taper=(0.8, 0.9))
    sets.stick((tx + 0.7, ty, 1.4), (tx + 0.7, ty, 2.4), 0.07, 0.07, METAL_DARK, 6)
    for dx, r in ((-0.7, 0.75), (0.9, 0.45)):
        for dy in (-0.7, 0.7):
            sets.stick((tx + dx, ty + dy - 0.12, r), (tx + dx, ty + dy + 0.12, r), r, r, INK, 14)

    sets.box((60, -8, 1.8), (5.0, 2.2, 2.6), fs.WHITE)            # delivery truck
    sets.box((63.5, -8, 1.3), (1.8, 2.1, 1.8), (0.7, 0.1, 0.08, 1), taper=(0.75, 1.0))
    for dx in (-1.6, 1.4, 3.6):
        for dy in (-1.1, 1.1):
            sets.stick((60 + dx, -8 + dy - 0.15, 0.5), (60 + dx, -8 + dy + 0.15, 0.5),
                       0.5, 0.5, INK, 12)

    for i, (x, y) in enumerate(((16.5, 5.2), (17.9, 5.4), (17.2, 5.3))):     # hay
        sets.box((x, y, 0.35 + 0.7 * (i == 2)), (1.2, 0.7, 0.7), fs.STRAW, 0.1 * i)
    for x, y in ((43, -9), (44.6, -9.4), (30, -11)):              # pallets
        for k in range(3):
            sets.box((x, y, 0.08 + 0.16 * k), (1.2, 1.0, 0.1), PLANK, 0.05 * k)
    for x in range(-20, 81, 20):                                  # power line
        sets.stick((x, -24, 0), (x, -24, 7.5), 0.12, 0.09, PLANK, 6)
        sets.box((x, -24, 7.2), (0.12, 1.8, 0.12), PLANK)
    for dy in (-0.8, 0.8):
        sets.stick((-20, -24 + dy, 7.3), (80, -24 + dy, 7.3), 0.015, 0.015, INK, 3)
    trees = random.Random(5)                                      # trees on the horizon
    for _ in range(30):
        fs.add_tree(sets, trees.uniform(-40, 78), trees.uniform(32, 48), trees.uniform(4, 7))
    for _ in range(14):
        fs.add_tree(sets, trees.uniform(-46, -30), trees.uniform(-28, 28), trees.uniform(4, 7))

    sets.box((FENCE_X - 0.1, 2.0, 1.6), (0.06, 2.2, 0.8), fs.WHITE)
    if corn:
        add_corn(sets, (84, 100), (-12, 14), spacing=0.7)
    add_skyline(sets, seed=2, centre=(30, 0), inner=100, outer=240, count=110,
                keep=lambda x, y: x < 78 and y > -60)
    sets.build("FarmSet")

    paint = fs.flat_material("Sign_Ink", INK)
    fs.add_text("PROPERTY\nLINE", (FENCE_X - 0.14, 2.0, 1.6), 0.26, paint,
                rotation=(math.pi / 2, 0, -math.pi / 2))
    fs.add_text("TURKEY BARN A", (0, 6.9, 3.9), 0.9, fs.flat_material("Sign_White", fs.WHITE))
    fs.add_text("STAFF", (10, -9.9, 2.75), 0.4, paint, rotation=(math.pi / 2, 0, math.pi))
    def windows(s):
        for i in range(7):
            s.box((49 + 3 * i, 5.96, 3.8), (1.5, 0.06, 1.1), PAPER)       # packing shed
        for i in range(8):
            s.box((-17.5 + 5 * i, 6.96, 3.1), (1.2, 0.06, 0.7), PAPER)    # turkey barn
        s.box((13.2, -9.96, 2.3), (0.9, 0.06, 0.7), PAPER)                # staff hut
    glow_set(windows, "Windows", (1.0, 0.75, 0.35, 1), 1.4)
    if lamps:
        for x, y, z in BEACONS:
            if z > 7:
                add_lamp((x, y, z - 0.5), 9000, (1.0, 0.9, 0.7))


def farm_smoke(shot):
    """Chimney smoke drifting over the farm."""
    for x, y, z in CHIMNEYS:
        shot.smoke((x, y, z), puffs=8, life=5.0, rise=5.5, size=1.1, drift=(0.7, 0.2, 0))


def barn_set():
    """Inside turkey barn A, with the front wall cut away for the camera."""
    sets = fs.Set()
    sets.box((0, 0, -0.05), (120, 80, 0.1), (0.05, 0.05, 0.06, 1))
    sets.box((0, 0.5, 0.01), (30, 9, 0.02), STRAW_FLOOR)
    sets.box((0, 5.15, 2.2), (30.6, 0.3, 4.4), PLANK)
    for x in (-15.15, 15.15):
        sets.box((x, 0.5, 2.2), (0.3, 9, 4.4), PLANK)
    for i in range(7):                                             # wall posts
        sets.box((-15 + 5 * i, 4.95, 2.2), (0.25, 0.2, 4.4), (0.30, 0.19, 0.10, 1))
    sets.box((14.97, -1.5, 1.25), (0.08, 1.9, 2.5), (0.03, 0.05, 0.12, 1))   # door
    sets.stick((-14, 4.2, 0.45), (14, 4.2, 0.45), 0.06, 0.06, METAL, 8)      # feeder
    for i in range(10):
        x = -13 + 2.9 * i
        sets.stick((x, 4.2, 0.12), (x, 4.2, 0.22), 0.35, 0.3, RED, 12)
        sets.stick((x, 4.2, 0.2), (x, 4.2, 0.45), 0.03, 0.03, METAL, 5)
    for x, y, turn in ((-13.5, 3.3, 0.2), (-12.6, 3.4, -0.1), (-13.1, 3.3, 0.5), (12.5, 3.5, 0.3)):
        sets.box((x, y, 0.3 if turn < 0.4 else 0.9), (1.3, 0.8, 0.6), fs.STRAW, turn)
    for x in (-8, 0, 8):                                           # lamp cords
        sets.stick((x, 2, 3.3), (x, 2, 6), 0.012, 0.012, INK, 4)
    beam = (0.30, 0.19, 0.10, 1)
    for i in range(7):                                             # rafters
        x = -15 + 5 * i
        sets.stick((x, -3.5, 4.3), (x, 5, 4.3), 0.09, 0.09, beam, 6)
        sets.stick((x, 5, 2.6), (x, 3.2, 4.3), 0.07, 0.07, beam, 6)
    sets.box((-11, 4.0, 2.3), (7, 2.0, 0.15), PLANK)               # hay loft
    for k in range(5):
        sets.box((-13.6 + 1.25 * k, 4.1, 2.75), (1.15, 0.8, 0.7), fs.STRAW, 0.08 * (k % 3 - 1))
    for x in (-13.9, -8.1):
        sets.stick((x, 3.1, 0), (x, 3.1, 2.3), 0.08, 0.08, PLANK, 6)
    for x in (-7.4, -6.8):                                         # ladder
        sets.stick((x, 2.2, 0), (x, 2.95, 2.4), 0.035, 0.035, PLANK, 5)
    for k in range(7):
        y = 2.2 + 0.75 * (0.3 * k + 0.25) / 2.4
        sets.stick((-7.4, y, 0.3 * k + 0.25), (-6.8, y, 0.3 * k + 0.25), 0.03, 0.03, PLANK, 5)
    for x, y in ((11.5, 3.9), (12.4, 4.1), (11.9, 3.7)):           # feed sacks
        sets.ball((x, y, 0.3), (0.45, 0.3, 0.3), CARTON, rotation=(0, 0, 30))
    sets.box((4, 4.55, 0.25), (3.0, 0.5, 0.5), METAL_DARK)         # water trough
    sets.box((4, 4.55, 0.47), (2.8, 0.38, 0.05), (0.15, 0.35, 0.6, 1))
    sets.stick((13.6, 3.6, 0), (14.3, 4.7, 2.0), 0.03, 0.03, PLANK, 5)       # pitchfork
    for d in (-0.1, 0, 0.1):
        sets.stick((14.3 + d, 4.7 - d, 2.0), (14.45 + d, 4.95 - d, 2.4), 0.012, 0.012, METAL, 4)
    for x in (-8, 0, 8):                                           # lamp shades
        sets.stick((x, 2, 3.28), (x, 2, 3.55), 0.34, 0.05, METAL_DARK, 12)
    sets.build("BarnSet")

    def bulbs(s):
        for x in (-8, 0, 8):
            s.ball((x, 2, 3.2), (0.13, 0.13, 0.16), PAPER)
        s.box((6, 5.0, 2.8), (1.6, 0.05, 1.2), PAPER)              # moonlit window
    glow_set(bulbs, "BarnLights", (1.0, 0.75, 0.4, 1), 3.0)
    for x in (-8, 0, 8):
        add_lamp((x, 2, 3.0), 160, (1.0, 0.72, 0.4))
    add_lamp((2, -6, 4), 500, (0.55, 0.65, 1.0))                   # cool fill


SLEEPERS = [(-9, 2.6), (-5.5, 2.8), (-2, 2.5), (1.5, 2.9), (5, 2.6), (8.5, 2.8),
            (-9.5, -1.3), (-6.2, -1.7), (-3.1, -1.4), (5.4, -1.6), (8.3, -1.3)]
DOG_BED = V((0, -1.5, 0))
CAT_BED = V((2.3, -1.5, 0))


def barn_cast(shot, snore_until=None, skip=(), wake=None):
    """Dog, Cat and the flock. Returns (dog, cat). With `wake`, the flock
    wakes up at about that time and stares at the door."""
    dog, cat = make_dog(), make_cat()
    kinds = [make_turkey("bronze"), make_turkey("dark"), make_turkey("red")]
    flock = [kinds[i] if i < 3 else fs.clone(kinds[i % 3]) for i in range(len(SLEEPERS))]
    rng = random.Random(3)
    for bird in flock:
        bird.scale = (rng.uniform(0.6, 0.8),) * 3
    for i, (bird, (x, y)) in enumerate(zip(flock, SLEEPERS)):
        pose = turkey_sleep(0.0, i)
        pose["at"] = V((x, y, 0))
        pose["heading"] = rng.uniform(-0.6, 0.6) + (math.pi if i % 3 == 0 else 0)
        if wake is not None:
            up = wake + 0.25 * (i % 5)
            turn = wrap_angle(math.atan2(-1.5 - y, 14 - x) - pose["heading"])
            shot.actor(bird, turkey_actor(
                at=(x, y, 0), heading=pose["heading"], seed=i,
                asleep=lambda t, up=up: 1 - ramp(t, up, up + 0.35),
                look=lambda t, up=up, turn=turn: max(-2.4, min(2.4, turn)) * ramp(t, up + 0.3, up + 0.8),
                worry=lambda t: 0.9))
            shot.snores((x, y, 0), up - 0.3, seed=i * 0.37)
            continue
        shot.extra(bird, pose)
        if i not in skip:
            shot.snores((x, y, 0), snore_until, seed=i * 0.37)
    return dog, cat


def shed_set():
    """The egg-packing line: two conveyor belts and a lot of cartons."""
    sets = fs.Set()
    sets.box((0, 0, -0.05), (120, 80, 0.1), (0.05, 0.05, 0.06, 1))
    sets.box((0, 0.5, 0.01), (48, 10, 0.02), (0.30, 0.31, 0.33, 1))
    sets.box((0, 5.65, 3), (48.6, 0.3, 6), METAL)
    for x in (-24.3, 24.3):                                        # side walls
        sets.box((x, 0.5, 3), (0.3, 10.6, 6), METAL)
    for i in range(13):
        sets.box((-24 + 4 * i, 5.45, 3), (0.2, 0.15, 6), METAL_DARK)
    for y in (1.5, 3.6):
        sets.box((0, y, 0.92), (40, 1.2, 0.12), BELT)
        sets.box((0, y, 0.8), (40, 1.35, 0.12), METAL_DARK)
        for i in range(11):
            x = -20 + 4 * i
            for dy in (-0.55, 0.55):
                sets.stick((x, y + dy, 0), (x, y + dy, 0.8), 0.05, 0.05, METAL, 6)
    for x in (-19, 19):                                            # chutes
        sets.box((x, 3.6, 2.2), (2.4, 1.8, 2.4), METAL_DARK)
    sets.box((23.9, -1, 1.4), (0.1, 2.2, 2.8), (0.03, 0.05, 0.12, 1))        # exit
    for x in (-22, -20.7, -21.4):
        add_crate_stack(sets, x, -4.4 + (x % 1) * 0.5, 2)
    for y, z in ((4.6, 5.2), (-2.5, 5.6)):                         # overhead pipes
        sets.stick((-24, y, z), (24, y, z), 0.14, 0.14, RUST, 8)
    for x in (-14, 0, 14):                                         # lamp shades
        sets.stick((x, 0, 6.6), (x, 0, 7.0), 0.6, 0.08, METAL_DARK, 12)
    for x in (-10, 6):                                             # control panels
        sets.box((x, 5.3, 1.3), (1.6, 0.4, 1.4), METAL_DARK)
    for x, y in ((-6, -4.3), (-4.8, -4.5), (9, -4.2), (16, -4.4)):
        for k in range(3):
            sets.box((x, y, 0.22 + 0.44 * k), (0.9, 0.8, 0.44), CARTON, 0.12 * k)
    sets.build("ShedSet")
    glow_set(lambda s: s.box((23.8, -1, 3.1), (0.1, 1.4, 0.4), PAPER), "ExitSign",
             (0.2, 1.0, 0.3, 1), 3.0)
    glow_set(lambda s: [s.ball((x + 0.35 * i - 0.5, 5.08, 1.5 + 0.3 * (i % 2)), (0.07, 0.04, 0.07), RED)
                        for x in (-10, 6) for i in range(4)], "PanelLights",
             (1.0, 0.5, 0.1, 1), 4.0)
    for x in (-14, 0, 14):
        add_lamp((x, 0, 6.5), 1500, (0.9, 0.95, 1.0))
    fs.add_text("EXIT", (23.72, -1, 3.1), 0.3, fs.flat_material("Sign_Ink", INK),
                rotation=(math.pi / 2, 0, -math.pi / 2))


def chute_wall(sets, depth):
    for i in range(int(depth / 2) + 1):
        z = -2.0 * i
        colour = METAL if i % 2 else METAL_DARK
        for k in range(12):
            a0, a1 = 2 * math.pi * k / 12, 2 * math.pi * (k + 1) / 12
            sets.stick((2.6 * math.cos(a0), 2.6 * math.sin(a0), z),
                       (2.6 * math.cos(a1), 2.6 * math.sin(a1), z), 0.09, 0.09, colour, 5)
    for k in range(0, 12, 3):
        a = 2 * math.pi * k / 12 + 0.26
        sets.stick((2.6 * math.cos(a), 2.6 * math.sin(a), 2),
                   (2.6 * math.cos(a), 2.6 * math.sin(a), -depth), 0.05, 0.05, RUST, 5)


def base_set():
    """The underground base: big screen, desks, and a round briefing table."""
    sets = fs.Set()
    sets.box((0, 0, -0.05), (22, 16, 0.1), TILE)
    sets.box((0, 8.1, 3.5), (22.4, 0.3, 7), WALL)
    for x in (-11.1, 11.1):
        sets.box((x, 0, 3.5), (0.3, 16, 7), WALL)
    for i in range(-5, 6):                                         # floor grid
        sets.box((i * 2, 0, 0.005), (0.04, 16, 0.01), (0.2, 0.25, 0.33, 1))
    sets.box((0, 7.9, 3.6), (9.6, 0.12, 4.0), INK)                 # screen frame
    sets.stick((0, 0, 0), (0, 0, 0.82), 0.5, 0.35, METAL_DARK, 12)  # briefing table
    sets.stick((0, 0, 0.82), (0, 0, 0.9), 1.7, 1.7, METAL, 28)
    sets.stick((0, 0, 5.2), (0, 0, 9.5), 1.15, 1.15, METAL_DARK, 16)   # the chute
    sets.stick((0, 0, 5.15), (0, 0, 5.2), 1.3, 1.3, RUST, 16)
    for side in (-1, 1):                                           # desks
        for row, y in enumerate((-1.2, 2.6)):
            x = side * 6.2
            sets.box((x, y, 0.8), (3.2, 0.9, 0.06), METAL)
            for dx in (-1.5, 1.5):
                sets.stick((x + dx, y, 0), (x + dx, y, 0.78), 0.04, 0.04, METAL_DARK, 6)
            for dx in (-0.8, 0.8):
                sets.box((x + dx, y - 0.3, 1.1), (0.7, 0.05, 0.46), INK)
                sets.box((x + dx, y - 0.3, 0.86), (0.2, 0.2, 0.06), INK)
    for x, y in ((-9.5, 6.5), (-8.2, 6.8), (9.3, 6.6)):
        sets.box((x, y, 0.45), (1.0, 0.9, 0.9), fs.OLIVE, 0.2)
    for side in (-1, 1):                                           # server racks
        for k in range(5):
            sets.box((side * 10.6, -6 + 2.4 * k, 1.5), (0.7, 1.7, 3.0), INK)
    sets.stick((-11, 7.8, 6.4), (11, 7.8, 6.4), 0.14, 0.14, RUST, 8)          # pipes
    sets.stick((-11, 7.8, 6.0), (11, 7.8, 6.0), 0.08, 0.08, METAL, 6)
    for x in (-9.2, 9.2):
        sets.stick((x, 7.8, 0), (x, 7.8, 6.4), 0.12, 0.12, RUST, 8)
    for x in (5.8, 7.2, 8.6):                                      # wall clocks
        sets.stick((x, 7.93, 5.0), (x, 7.86, 5.0), 0.5, 0.5, fs.WHITE, 20)
        sets.box((x, 7.84, 5.15), (0.04, 0.02, 0.34), INK)
        sets.box((x + 0.1, 7.84, 5.0), (0.26, 0.02, 0.04), INK)
    sets.stick((0, 0, 0.004), (0, 0, 0.012), 3.3, 3.3, (0.2, 0.25, 0.33, 1), 40)   # floor ring
    sets.stick((0, 0, 0.012), (0, 0, 0.016), 3.0, 3.0, TILE, 40)
    sets.box((0.95, 0.5, 0.91), (0.5, 0.35, 0.02), PAPER, 0.4)     # briefing papers
    sets.box((-0.85, -0.7, 0.91), (0.5, 0.35, 0.02), PAPER, -0.7)
    sets.box((-0.3, 1.05, 0.96), (0.3, 0.2, 0.1), RED)             # the red phone
    sets.box((9.4, -6.6, 0.6), (0.8, 0.7, 1.2), METAL)             # coffee machine
    sets.box((9.4, -6.97, 1.0), (0.5, 0.05, 0.3), INK)
    sets.build("BaseSet")

    def screens(s):
        s.box((0, 7.82, 3.6), (9.2, 0.05, 3.6), PAPER)
        for side in (-1, 1):
            for y in (-1.2, 2.6):
                for dx in (-0.8, 0.8):
                    s.box((side * 6.2 + dx, y - 0.33, 1.1), (0.62, 0.02, 0.38), PAPER)
    glow_set(screens, "Screens", (0.08, 0.3, 0.7, 1), 1.0)

    def continents(s):
        for x, z, w, h in ((-3.0, 4.2, 1.6, 1.2), (-2.4, 2.9, 0.8, 1.2), (0.2, 4.3, 1.2, 0.9),
                           (0.5, 3.1, 1.1, 1.3), (2.6, 4.2, 2.2, 1.1), (3.4, 2.7, 0.9, 0.6)):
            s.box((x, 7.78, z), (w, 0.03, h), PAPER)
    glow_set(continents, "ScreenMap", (0.2, 0.9, 0.45, 1), 1.0)
    glow_set(lambda s: s.ball((-2.6, 7.74, 4.2), (0.13, 0.05, 0.13), RED), "ScreenDot",
             (1.0, 0.1, 0.1, 1), 6.0)
    glow_set(lambda s: [s.box((side * 10.23, -6 + 2.4 * k + 0.25 * (i % 5 - 2), 0.6 + 0.45 * (i // 5)),
                              (0.03, 0.1, 0.06), PAPER)
                        for side in (-1, 1) for k in range(5) for i in range(25)],
             "RackLights", (0.2, 1.0, 0.4, 1), 3.0)
    white = fs.flat_material("Sign_White", fs.WHITE)
    for x, city in ((5.8, "LONDON"), (7.2, "TOKYO"), (8.6, "CORN")):
        fs.add_text(city, (x, 7.9, 4.3), 0.2, white)
    fs.add_text("DEFINITELY NOT\nA CIA BASE", (-5.6, 7.9, 4.5), 0.46, white)
    fs.add_text("(cornfield branch)", (-5.6, 7.9, 3.65), 0.24, white)
    for x, y in ((-6, -2), (6, -2), (0, 4), (0, -5)):
        add_lamp((x, y, 6.5), 2500, (0.75, 0.85, 1.0))


def cartoon_look():
    """Saturated colour and, optionally, ink outlines round the characters."""
    scene = bpy.context.scene
    try:
        scene.view_settings.view_transform = "Standard"
    except TypeError:
        pass
    scene.render.use_freestyle = OUTLINES
    scene.render.line_thickness = 1.3
    outlined = bpy.data.collections.get("Outlined")
    if OUTLINES and outlined:
        settings = bpy.context.view_layer.freestyle_settings
        lines = settings.linesets[0] if settings.linesets else settings.linesets.new("Ink")
        lines.select_silhouette = True
        lines.select_border = lines.select_crease = False
        lines.select_by_collection = True
        lines.collection = outlined


def make_farmers(count=3):
    farmers = []
    for i in range(count):
        cs.SHIRT = SHIRTS[i % len(SHIRTS)]
        farmer = cs.build_farmer()
        farmer.name = f"Farmer{i + 1}"
        farmer.scale = ((1.0, 1.08, 0.93)[i % 3],) * 3
        farmers.append(farmer)
    cs.SHIRT = SHIRTS[0]
    return farmers


def make_guards(count=1):
    """Security guards: navy uniform, cap, badge, belt and a flashlight. No net."""
    saved = (cs.SHIRT, cs.DENIM, cs.STRAW, cs.BOOTS)
    cs.SHIRT, cs.DENIM = (0.05, 0.08, 0.22, 1), (0.03, 0.04, 0.10, 1)
    cs.STRAW, cs.BOOTS = (0.04, 0.06, 0.16, 1), (0.02, 0.02, 0.02, 1)
    first = cs.build_farmer(net=False)
    cs.SHIRT, cs.DENIM, cs.STRAW, cs.BOOTS = saved
    kit = tm.Parts()
    kit.blob((0.175, 0.09, 1.30), (0.02, 0.035, 0.045), YELLOW, {"Chest": 1.0})      # badge
    kit.blob((0, 0, 0.99), (0.185, 0.215, 0.035), INK, {"Hips": 1.0})                # belt
    kit.blob((0.19, 0, 0.99), (0.02, 0.04, 0.04), YELLOW, {"Hips": 1.0})             # buckle
    kit.limb((-0.1, -0.77, 1.36), (0.24, -0.77, 1.36), 0.035, 0.05, INK, {"Hand_R": 1.0})
    kit.blob((0.25, -0.77, 1.36), (0.02, 0.045, 0.045), PAPER, {"Hand_R": 1.0})      # torch lens
    kit.to_object("GuardKit", first, fs.paint_material())
    guards = [first] + [fs.clone(first) for _ in range(count - 1)]
    for i, guard in enumerate(guards):
        guard.name = f"Guard{i + 1}"
        guard.scale = ((1.02, 0.96, 1.07, 0.99, 1.04, 0.94)[i % 6],) * 3
    return guards


def make_turkey(look="bronze", scale=TURKEY_SCALE):
    """A turkey in one of the LOOKS colourings."""
    colours = LOOKS[look]
    saved = {name: getattr(tm, name) for name in colours}
    for name, value in colours.items():
        setattr(tm, name, value)
    turkey = fs.make_turkey()
    for name, value in saved.items():
        setattr(tm, name, value)
    turkey.scale = (scale,) * 3
    return turkey


def make_dog():
    dog = make_turkey("bronze")
    give_hat(dog)
    dog.name = "Dog"
    return dog


def make_cat():
    """Cat: a smaller grey turkey with a red scarf."""
    cat = make_turkey("grey", 0.66)
    scarf = tm.Parts()
    scarf.blob((0.37, 0, 1.11), (0.13, 0.14, 0.05), RED, {"Neck1": 1.0}, rotation=(0, -35, 0))
    scarf.limb((0.30, 0.1, 1.08), (0.2, 0.2, 0.9), 0.04, 0.025, RED, {"Neck1": 1.0})
    scarf.to_object("CatScarf", cat, fs.paint_material())
    cat.name = "Cat"
    return cat


def near_times(paths, point, radius=1.6):
    """[(from, to), ...]: when any of the paths is within `radius` of a point."""
    point, spans = V(point), []
    last = max(p.points[-1][0] for p in paths)
    steps = int(last / 0.1) + 1
    inside = [any((p.at(i * 0.1) - point).xy.length < radius for p in paths) for i in range(steps)]
    start = None
    for i, flag in enumerate(inside + [False]):
        if flag and start is None:
            start = i * 0.1
        elif not flag and start is not None:
            spans.append((start, i * 0.1))
            start = None
    return spans


def add_door(shot, hinge, width, height, closed, swing, opens, colour=PLANK, burst=None):
    """A door that really opens. `closed` is the direction (radians) the door
    lies in when shut, `swing` how far it turns, `opens` a list of (from, to)
    times it stands open (to=None: stays open). `burst` = time it is knocked
    clean off its hinges instead."""
    slab = fs.Set()
    slab.box((width / 2, 0, height / 2), (width, 0.08, height), colour)
    for z in (0.25, 0.75):
        slab.box((width / 2, -0.05, height * z), (width * 0.9, 0.03, 0.1), METAL_DARK)
    slab.ball((width * 0.86, -0.08, height * 0.48), (0.05, 0.05, 0.05), METAL)
    door = slab.build("Door")
    shot.outlined.objects.link(door)
    hinge = V(hinge)
    for frame, t in shot.frames():
        amount = max([ramp(t, a - 0.25, a) * (1 - (ramp(t, b, b + 0.4) if b is not None else 0))
                      for a, b in opens] or [0.0])
        door.location, door.rotation_euler = hinge, (0, 0, closed + swing * amount)
        if burst is not None and t >= burst:
            u = t - burst
            fly = V((math.cos(closed + swing * 0.7), math.sin(closed + swing * 0.7), 0))
            door.location = hinge + fly * (6.0 * min(u, 0.9)) + V((0, 0, max(0.0, 2.2 * u - 3.4 * u * u)))
            door.rotation_euler = (2.6 * min(u, 0.9) * (1 if swing > 0 else -1), 1.1 * min(u, 0.9),
                                   closed + swing * 0.7 + 3.0 * min(u, 0.9))
            if u > 0.9:
                door.rotation_euler = (math.pi / 2, 0, closed + 0.6)
                door.location = hinge + fly * 5.4 + V((0, 0, 0.06))
        door.keyframe_insert("location", frame=frame)
        door.keyframe_insert("rotation_euler", frame=frame)
    return door


def add_skyline(sets, seed=1, centre=(0, 0), inner=42.0, outer=170.0, count=120,
                keep=lambda x, y: y > 13):
    """The rest of the mega-farm, as far as the eye can see: sheds, silos,
    smokestacks, tanks and conveyor bridges. Returns the smokestack tops."""
    rng = random.Random(seed)
    stacks, spots = [], []
    for _ in range(count):
        a, r = rng.uniform(0, 2 * math.pi), rng.uniform(inner, outer)
        x, y = centre[0] + r * math.cos(a), centre[1] + r * math.sin(a)
        if not keep(x, y):
            continue
        spots.append((x, y))
        kind = rng.random()
        if kind < 0.45:
            size = (rng.uniform(14, 36), rng.uniform(8, 14), rng.uniform(4, 8))
            add_shed(sets, (x, y), size, rng.choice([METAL, fs.BARN_RED, (0.75, 0.72, 0.62, 1), METAL_DARK]))
        elif kind < 0.75:
            for k in range(rng.randint(2, 5)):
                h = rng.uniform(8, 14)
                sets.stick((x + 5 * k, y, 0), (x + 5 * k, y, h), 2.3, 2.3, METAL, 14)
                sets.stick((x + 5 * k, y, h), (x + 5 * k, y, h + 1.8), 2.35, 0.3, METAL_DARK, 14)
        elif kind < 0.9:
            h = rng.uniform(16, 28)
            sets.stick((x, y, 0), (x, y, h), 1.2, 0.8, rng.choice([RUST, fs.CONCRETE]), 10)
            sets.stick((x, y, h - 1.2), (x, y, h - 0.6), 0.9, 0.88, RED, 10)
            stacks.append((x, y, h))
        else:
            for dx, dy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
                sets.stick((x + 2 * dx, y + 2 * dy, 0), (x + 1.5 * dx, y + 1.5 * dy, 8), 0.14, 0.12, METAL_DARK, 5)
            sets.stick((x, y, 8), (x, y, 11.5), 2.8, 2.8, METAL, 14)
            sets.stick((x, y, 11.5), (x, y, 12.8), 2.9, 0.2, RUST, 14)
    for _ in range(14):                                            # conveyor bridges
        (x0, y0), (x1, y1) = rng.sample(spots, 2)
        if math.hypot(x1 - x0, y1 - y0) < 60:
            sets.stick((x0, y0, rng.uniform(5, 8)), (x1, y1, rng.uniform(6, 10)), 0.5, 0.5, RUST, 6)
    return stacks


def head_of(path_or_point, height=0.8):
    """A function giving the spot just above a character, for scribbles."""
    if isinstance(path_or_point, Path):
        return lambda t: path_or_point.at(t) + V((0, 0, height))
    return lambda t: V(path_or_point) + V((0, 0, height))


# =================================================================== SHOTS ==
def shot_title(shot):
    fs.add_lighting((0, 0, 0, 1), 0.0, (0, 0, -1), 0.0)
    shot.camera((0, -10, 1), (0, 0, 1))
    shot.caption("SECRET", 0.5, 8, y=0.22, x=-0.42, size=0.2, colour=YELLOW, keep=True)
    shot.caption("AGENT", 1.2, 8, y=0.22, x=0.42, size=0.2, colour=YELLOW, keep=True)
    shot.caption("TURKEY", 1.9, 8, y=-0.05, size=0.3, colour=RED, keep=True)
    shot.caption(f"a film by {DIRECTOR}", 3.6, 8, y=-0.32, size=0.07, keep=True)
    shot.caption("(mostly true)", 5.4, 8, y=-0.43, x=0.45, size=0.045, colour=CYAN)


def shot_farm_night(shot):
    farm_set()
    night()
    shot.camera(lambda t: V((-14 + 20 * ramp(t, 0, 20), -46 + 12 * ramp(t, 0, 20),
                             22 - 9 * ramp(t, 0, 20))),
                lambda t: V((26, 6, 3)), lens=30)
    farm_smoke(shot)
    shot.caption("MEGA-FARM No. 7", 1.0, 6.5, y=0.36, size=0.12, colour=YELLOW)
    shot.caption("Population: 4,000 turkeys. 3 farmers.", 6.5, 12.5)
    shot.caption("Nobody has ever escaped.", 12.5, 19.5)
    shot.caption("(yet)", 15.5, 19.5, y=-0.3, x=0.62, size=0.06, colour=RED)
    shot.cut(6.0, 9.0, (9, -2.5, 1.4), (0, 7, 3.6), lens=30)
    shot.cut(12.0, 15.0, (29, 3.5, 1.2), (36, 14, 7.5), lens=28)
    shot.cut(16.5, 20.1, (75.5, -3.5, 1.5), (80, 2, 1.7), lens=40)


def shot_montage(shot):
    """Flashback, in daylight: Dog's three previous attempts, all at the fence."""
    farm_set(lamps=False)
    daylight()
    guard_at = V((FENCE_X - 2.2, -1.0, 0))
    base_y = -3.2

    # Attempt 1: stroll up to the gate. Attempt 2: the same, inside a bush.
    # Attempt 3: a run-up and a flying leap straight into the fence.
    dog_path = Path([(0, 62, base_y), (2.0, 62, base_y), (6.0, 74.5, base_y),
                     (7.6, 74.5, base_y), (10.5, 62, base_y),
                     (11.0, 62, base_y), (12.5, 66, base_y), (14.0, 66, base_y),
                     (15.2, 70, base_y), (16.4, 70, base_y), (17.4, 73.5, base_y),
                     (19.4, 73.5, base_y), (20.2, 60, base_y),
                     (21.5, 60, base_y), (24.0, 74, base_y), (24.5, 76.5, base_y, 1.5),
                     (25.0, 79.2, base_y, 1.9), (25.9, 79.2, base_y, 1.9),
                     (26.5, 79.0, base_y, 0.0), (30, 79.0, base_y, 0.0)])

    def dog_extra(pose, t):
        if 23.7 < t < 26.3:                       # airborne, briefly
            pose = blend(pose, fs.flying(t * 1.8), pulse(t, 23.8, 26.2, 0.2))
        if t > 26.2:                              # flat on his back
            pose = blend(pose, dict(turkey_sleep(t), Body=(1.2, 0, 0)), ramp(t, 26.2, 26.6))
        return pose

    dog = shot.actor(make_dog(), turkey_actor(
        dog_path, worry=lambda t: 0.9 * pulse(t, 6.0, 8.5) + 0.9 * ramp(t, 25, 26),
        look=lambda t: 0.5 * pulse(t, 6.2, 7.6), extra=dog_extra))

    leaves = fs.Set()
    for x, y, z, r in ((0, 0, 0.55, 0.75), (0.35, 0.2, 0.8, 0.5), (-0.4, -0.1, 0.75, 0.55),
                       (0.1, -0.3, 0.95, 0.45), (-0.1, 0.3, 0.45, 0.6)):
        leaves.ball((x, y, z), (r, r, r * 0.9), fs.LEAVES)
    bush = leaves.build("Bush")
    for frame, t in shot.frames():
        hidden = 10.8 < t < 20.0
        bush.location = dog_path.at(t) if hidden else V((60, 30, -5))
        bush.keyframe_insert("location", frame=frame)

    def guard_extra(pose, t):                     # the net comes down on the bush
        swat = pulse(t, 18.0, 19.4, 0.25)
        return blend(pose, dict(pose, UpperArm_R=(0, 1.3, -0.1), Spine=(-0.35, 0, 0),
                                Net=(0, 0, -0.2)), swat)

    guard = cs.build_farmer()
    shot.actor(guard, farmer_actor(
        at=guard_at, heading=math.pi,
        look=lambda t: (0.25 * pulse(t, 5.5, 9.5) - 1.3 * pulse(t, 12.4, 13.8)
                        - 1.3 * pulse(t, 15.0, 16.2)),
        extra=guard_extra))

    guard_head = guard_at + V((0, 0, 1.6))
    shot.camera(off(dog_path, 1.5, -6.0, 1.3), off(dog_path, 1.6, 1.0, 0.7), lens=35)
    shot.cut(5.6, 7.6, guard_at + V((-2.6, -2.4, 0.5)), guard_head, lens=45)        # looming farmer
    shot.cut(7.6, 10.6, off(dog_path, -2.6, -1.2, 0.5), off(dog_path, 0, 0, 0.6), lens=40)
    shot.cut(12.4, 13.8, guard_at + V((-2.4, -1.6, 1.5)), guard_head, lens=60)      # suspicious
    shot.cut(15.0, 16.2, guard_at + V((-2.4, -1.6, 1.5)), guard_head, lens=60)
    shot.cut(17.5, 20.0, (75.0, -8.5, 1.3), (75.6, -2.4, 0.9), lens=35)             # the net
    shot.cut(21.3, 23.9, off(dog_path, 3.5, -2.2, 0.45), off(dog_path, 0, 0, 0.6), lens=35)
    shot.cut(23.9, 26.2, (78.6, -9.5, 1.7), (78.4, -3.2, 1.5), lens=40)             # the fence
    shot.cut(26.2, 30.1, (79.0, -4.1, 3.6), (79.0, -3.2, 0.2), lens=35)             # flat out
    farm_smoke(shot)
    shot.dust(dog_path)
    shot.poof(dog_path.at(18.4) + V((0, 0, 0.4)), 18.3, size=0.5)
    shot.poof((FENCE_X - 0.9, base_y, 1.7), 25.0, size=0.45, reach=1.1)
    shot.caption("PREVIOUS ESCAPE ATTEMPTS", 0.3, 2.6, y=0.34, size=0.1, colour=YELLOW)
    shot.caption("Attempt #1: just walk out.", 2.2, 7.4)
    shot.burst("?", head_of(guard_at, 1.5), 5.8, 1.6, size=0.5, colour=YELLOW)
    shot.caption("Result: no.", 7.6, 10.6, colour=RED)
    shot.caption("Attempt #2: be a bush.", 11.0, 17.6)
    shot.label("totally a bush", lambda t: dog_path.at(t), 12.6, 17.2, size=0.3,
               arrow=0.3, colour=CYAN, rise=2.3)
    shot.burst("FWUMP", head_of(dog_path, 0.6), 18.4, 1.2, size=0.45)
    shot.caption("Result: also no.", 18.6, 21.2, colour=RED)
    shot.caption("Attempt #3: fly.", 21.6, 25.4)
    shot.burst("BONK", V((FENCE_X - 0.6, base_y, 1.9)), 25.0, 1.2, size=0.5)
    shot.caption("Result: ow.", 26.4, 29.8, colour=RED)


def shot_barn_sleep(shot):
    barn_set()
    night(0.6)
    dog, cat = barn_cast(shot)
    wake = 17.0
    shot.actor(dog, turkey_actor(
        at=DOG_BED, asleep=lambda t: 1 - ramp(t, wake, wake + 1.4),
        look=lambda t: -0.9 * pulse(t, 19.0, 20.6) + 0.8 * pulse(t, 21.2, 23.0),
        glance=lambda t: math.sin(3 * t) * ramp(t, wake + 1, wake + 2),
        worry=lambda t: 0.5))
    shot.actor(cat, turkey_actor(at=CAT_BED, asleep=lambda t: 1.0, seed=2.0))
    shot.snores(CAT_BED, seed=0.6)
    shot.snores(DOG_BED, until=wake - 0.5, seed=0.2)
    shot.camera(lambda t: V((-9 + 9.5 * ramp(t, 0, 16), -9.2 + 1.8 * ramp(t, 15, 22), 2.3)),
                lambda t: V((-7 + 7.3 * ramp(t, 0, 16), 0.3, 0.7)))
    shot.caption("11:58 PM. Everybody is asleep.", 2.0, 8.5)
    shot.caption("...almost everybody.", 12.0, 17.5)
    shot.burst("!", head_of(DOG_BED, 0.3), wake + 0.9, 1.0, size=0.45, colour=YELLOW)
    x7, y7 = SLEEPERS[7]
    shot.cut(3.0, 6.0, (x7 + 1.8, y7 - 2.2, 0.6), (x7 + 0.3, y7, 0.35), lens=45)
    shot.cut(8.5, 11.5, (6.5, -4.5, 3.4), (5.2, 0.6, 0.3), lens=35)
    shot.cut(17.0, 19.6, DOG_BED + V((1.7, -1.5, 0.6)), DOG_BED + V((0.35, 0, 0.6)), lens=60)
    shot.cut(21.0, 23.4, DOG_BED + V((-0.4, -0.3, 1.0)),
             lambda t: V((7, 2.5 * math.sin(2.2 * t), 0.4)), lens=24)


def shot_meet_dog(shot):
    barn_set()
    night(0.6)
    dog, cat = barn_cast(shot, skip=(7, 8))
    shot.actor(dog, turkey_actor(
        at=DOG_BED,
        look=lambda t: 0.9 * math.sin(1.3 * t) * (1 - pulse(t, 2.5, 9.0)) - 1.2 * pulse(t, 3.0, 8.5),
        glance=lambda t: math.sin(2.6 * t), worry=lambda t: 0.3 + 0.3 * math.sin(0.9 * t)))
    shot.actor(cat, turkey_actor(at=CAT_BED, asleep=lambda t: 1.0, seed=2.0))
    shot.snores(CAT_BED, seed=0.6)
    shot.camera(lambda t: V((1.6, -6.2 + 0.7 * ramp(t, 0, 20), 1.15)),
                lambda t: V((0.25, -1.5, 0.62)), lens=50)
    shot.label("DOG", DOG_BED + V((0.3, 0, 0)), 2.0, 19.5, size=0.24, arrow=0.14, rise=1.3, character=True)
    shot.caption("(that's his cover name)", 5.0, 10.5)
    shot.label("actually a turkey", DOG_BED + V((-0.75, 0, 0)), 10.5, 16.5, size=0.15,
               arrow=0.2, colour=CYAN, rise=1.15)
    shot.caption("Secret agent. Self-appointed.", 13.5, 19.5)
    shot.cut(7.0, 10.0, (2.3, -2.0, 0.3), (0.35, -1.5, 0.72), lens=28)
    shot.cut(13.0, 16.0, (0.5, -4.0, 0.74), (0.45, -1.5, 0.72), lens=75)


def shot_the_map(shot):
    barn_set()
    night(0.6)
    dog, cat = barn_cast(shot, skip=(7, 8))
    out = 4.0

    def extra(pose, t):
        turkey_present(pose, ramp(t, out - 0.4, out))
        return pose

    shot.actor(dog, turkey_actor(
        at=DOG_BED, extra=extra,
        look=lambda t: (0.9 * math.sin(2.2 * t) * (1 - ramp(t, 3.0, 3.6)),
                        -0.35 * ramp(t, out, out + 0.6)),
        glance=lambda t: math.sin(4 * t) * ramp(t, 5, 6), worry=lambda t: -0.4 * ramp(t, 4, 5)))
    give_map(shot, dog, out)
    shot.actor(cat, turkey_actor(at=CAT_BED, asleep=lambda t: 1.0, seed=2.0))
    shot.snores(CAT_BED, seed=0.6)
    shot.camera(lambda t: V((2.4 - 1.0 * ramp(t, 4, 9), -5.4, 1.2)),
                lambda t: V((0.35, -1.5, 0.6)), lens=45)
    shot.burst("fwip!", head_of(DOG_BED + V((0.5, 0, 0)), 0.2), out, 0.9, size=0.3,
               colour=YELLOW)
    shot.caption("He has a plan.", 6.0, 10.5)
    shot.caption("(he drew it himself)", 10.5, 14.5, size=0.055, colour=CYAN)
    shot.cut(4.3, 7.0, (-0.7, -2.7, 1.2), (0.6, -1.5, 0.78), lens=45)
    shot.cut(10.0, 13.0, (1.7, -2.4, 0.8), (0.45, -1.5, 0.72), lens=65)


def shot_map_plan(shot):
    """Insert: the map itself, with the route appearing step by step."""
    paper = fs.Set()
    paper.box((0, 0, -0.06), (40, 30, 0.1), (0.25, 0.18, 0.09, 1))
    paper.box((0, 0, 0), (9.6, 6.4, 0.03), PAPER)
    paper.build("MapPaper")

    def piece(name, build, when):
        sets = fs.Set()
        build(sets)
        obj = sets.build(name)
        for frame, size in ((1, 0.0), (shot.frame(when) - 1, 0.0), (shot.frame(when), 1.0)):
            obj.scale = (1, 1, size)
            obj.keyframe_insert("scale", frame=max(frame, 1))
        return obj

    piece("MapBarn", lambda s: s.box((-3.2, 1.2, 0.05), (2.2, 1.2, 0.06), fs.BARN_RED), 0.6)
    piece("MapYard", lambda s: [s.stick((x, 1.6, 0.02), (x, 1.6, 0.08), 0.32, 0.32, METAL, 14)
                                for x in (-0.8, 0.0, 0.8)], 5.0)
    piece("MapShed", lambda s: s.box((1.2, -1.2, 0.05), (1.8, 1.0, 0.06), METAL), 5.0)
    piece("MapFence", lambda s: [s.box((2.7, -2.7 + 0.5 * i, 0.05), (0.06, 0.3, 0.06), INK)
                                 for i in range(12)], 10.0)
    piece("MapCorn", lambda s: [s.box((3.3 + 0.3 * (i % 4), -2.2 + 0.45 * (i // 4), 0.05),
                                      (0.1, 0.25, 0.06), fs.CORN) for i in range(40)], 12.5)
    route = [(-2.4, 0.5), (-1.9, 0.0), (-1.3, -0.3), (-0.7, -0.2), (-0.1, 0.1), (0.5, 0.2),
             (1.1, 0.0), (1.6, -0.3), (2.1, -0.2), (2.6, 0.1), (3.1, 0.3), (3.6, 0.3)]
    for i, (x, y) in enumerate(route):
        piece(f"Route{i}", lambda s, x=x, y=y: s.box((x, y, 0.07), (0.3, 0.09, 0.05), RED,
                                                     0.4 * math.sin(i)), 3.0 + 0.85 * i)
    piece("MapX", lambda s: [s.box((4.1, 0.35, 0.08), (0.7, 0.12, 0.05), RED, a)
                             for a in (0.8, -0.8)], 14.5)
    fs.add_lighting(fs.SKY_DAY, 0.6, (0.2, 0.3, -0.9), 1.6)
    shot.camera(lambda t: V((0, -4.0, 11.0 - 0.9 * ramp(t, 0, 20))),
                lambda t: V((0, -0.1, 0)), lens=40)
    black = fs.flat_material("Sign_Ink", INK)
    flat = (0, 0, 0)
    for text, at, size, when in (("YOU ARE HERE", (-3.2, 2.2, 0.06), 0.3, 0.9),
                                 ("silos", (0, 2.3, 0.06), 0.25, 5.2),
                                 ("FARMERS x3\n(avoid)", (-1.3, -1.9, 0.06), 0.25, 7.0),
                                 ("fence", (2.0, 2.85, 0.06), 0.25, 10.2),
                                 ("CORN", (3.9, 2.6, 0.06), 0.3, 12.8),
                                 ("FREEDOM!!", (3.6, 1.2, 0.06), 0.34, 14.9)):
        obj = fs.add_text(text, at, size, black, rotation=flat)
        for frame, scale in ((1, 0.0), (shot.frame(when) - 1, 0.0), (shot.frame(when), 1.0)):
            obj.scale = (scale,) * 3
            obj.keyframe_insert("scale", frame=max(frame, 1))
    shot.caption("THE PLAN", 0.3, 4.0, y=0.4, size=0.11, colour=YELLOW)
    shot.caption("Step 1: sneak.  Step 2: run.  Step 3: corn.", 7.5, 14.0)
    shot.caption("Simple.", 16.0, 19.6, size=0.1, colour=RED)
    tip = Path([(0, -3.2, 1.3), (1.0, -3.2, 1.3), (3.0, -2.4, 0.5), (6.5, -0.4, 0.0), (7.5, 0.9, -1.0),
                (10.5, 1.2, -1.2), (11.5, 2.7, 0.2), (13.5, 3.2, 0.3), (15.0, 4.1, 0.35), (20, 4.1, 0.35)])
    feather = fs.Set()                                             # Dog's wingtip, pointing
    feather.stick((0, 0, 0.09), (0.9, -1.1, 0.8), 0.02, 0.09, tm.FEATHER_BROWN, 6)
    feather.stick((0.3, -0.37, 0.33), (1.0, -1.25, 0.9), 0.1, 0.16, tm.FEATHER_DARK, 5)
    pointer = feather.build("Pointer")
    for frame, t in shot.frames():
        pointer.location = tip.at(t) + V((0, 0, 0.04 * abs(math.sin(7 * t))))
        pointer.keyframe_insert("location", frame=frame)
    shot.cut(1.0, 6.5, (-3.3, -3.2, 5.5), (-2.8, 0.9, 0), lens=40)       # you are here
    shot.cut(6.5, 10.5, (0.5, -5.0, 5.0), (0.2, -1.2, 0), lens=40)       # the farmers
    shot.cut(10.5, 14.0, (2.9, -3.9, 5.5), (2.8, 0.2, 0), lens=40)       # the fence
    shot.cut(14.0, 17.0, (3.9, -2.7, 4.2), (3.9, 0.5, 0), lens=40)       # freedom


def shot_wake_buddy(shot):
    barn_set()
    night(0.6)
    dog, cat = barn_cast(shot, skip=(7, 8))
    dog_path = Path([(0, 0, -1.5), (1.0, 0, -1.5), (3.5, 1.35, -1.5), (25, 1.35, -1.5)],
                    facing=0.0)
    wake = 8.0

    def dog_extra(pose, t):
        peck = max(0.0, math.sin(2 * math.pi * 1.6 * (t - 4.6))) * pulse(t, 4.6, 7.6, 0.1)
        add_turn(pose, "Neck1", pitch=-0.5 * peck)
        turkey_present(pose, pulse(t, 15.5, 20.5, 0.4))
        pose["heading"] = dog_path.heading(t) * (1 - ramp(t, 21, 22))
        return pose

    shot.actor(dog, turkey_actor(dog_path, extra=dog_extra, worry=lambda t: 0.1,
                                 talk=[(4.5, 7.4), (16.5, 18.2), (21.5, 23.5)],
                                 look=lambda t: -0.5 * pulse(t, 21.5, 24.5)))
    give_map(shot, dog, 15.6, 20.3)

    def cat_extra(pose, t):
        pose["lift"] = pose.get("lift", 0) + 0.25 * math.sin(math.pi * ramp(t, wake, wake + 0.5))
        nod = math.sin(2 * math.pi * 1.5 * t) * pulse(t, 18.5, 20.5, 0.2)
        add_turn(pose, "Head", pitch=0.3 * nod)
        return pose

    shot.actor(cat, turkey_actor(
        at=CAT_BED, seed=2.0, extra=cat_extra, startle=wake,
        talk=[(wake + 0.2, 9.6), (19.0, 20.8)],
        asleep=lambda t: 1 - ramp(t, wake, wake + 0.5),
        look=lambda t: 2.4 * pulse(t, wake + 0.6, 21.0, 0.5),
        worry=lambda t: 1.0 * pulse(t, wake, wake + 3) + 0.3))
    shot.snores(CAT_BED, until=wake - 0.3, seed=0.6)
    shot.camera(lambda t: V((1.6, -6.6, 1.3)), lambda t: V((1.7, -1.5, 0.6)), lens=42)
    for i in range(3):
        shot.burst("poke", head_of(CAT_BED + V((-0.3, 0, 0)), 0.1), 4.7 + 0.62 * i, 0.5,
                   size=0.2, colour=YELLOW)
    shot.burst("?!", head_of(CAT_BED, 0.5), wake + 0.1, 1.2, size=0.45, colour=YELLOW)
    shot.label("CAT", CAT_BED + V((0.3, 0, 0)), 10.0, 15.2, size=0.24, arrow=0.14, rise=1.3, character=True)
    shot.caption("(also a turkey)", 11.5, 15.2)
    shot.caption("\"Tonight.\"", 16.5, 18.5, y=0.3, x=-0.35, size=0.085, colour=YELLOW)
    shot.caption("\"...okay.\"", 19.0, 21.0, y=0.3, x=0.4, size=0.07, colour=CYAN)
    shot.caption("Phase one: sneak.", 21.5, 24.8)
    shot.cut(4.4, 7.7, (1.9, -3.7, 0.55), (2.0, -1.5, 0.42), lens=50)
    shot.cut(8.0, 10.0, (3.7, -2.9, 0.7), (2.55, -1.5, 0.66), lens=65)
    shot.cut(15.6, 18.4, (0.4, -3.4, 1.1), (1.9, -1.5, 0.7), lens=45)
    shot.cut(18.5, 20.6, (3.6, -2.7, 0.75), (2.55, -1.5, 0.68), lens=65)
    shot.whisper("psst.", 4.5, 5.2, x=-0.35)
    shot.whisper("Cat.", 5.3, 6.0, x=-0.3)
    shot.whisper("CAT.", 6.1, 7.4, x=-0.25)
    shot.whisper("wha-?!", 8.2, 9.6, x=0.35)
    shot.whisper("tonight.", 16.5, 18.2, x=-0.3)
    shot.whisper("...okay.", 19.0, 20.8, x=0.35)


def shot_sneak(shot):
    barn_set()
    night(0.6)
    dog, cat = barn_cast(shot, skip=(7, 8, 9, 10))
    snort = 10.0
    dog_path = Path([(0, 1.35, -1.5), (0.5, 1.35, -1.5), (2.2, 2.4, -3.3), (snort, 7.0, -3.3),
                     (snort + 4.0, 7.0, -3.3), (21.2, 13.3, -3.0), (22.8, 14.6, -1.6),
                     (25, 18.5, -1.5)])
    add_door(shot, (14.85, -2.45, 0), 1.9, 2.5, math.pi / 2, 1.35, [(21.6, None)])
    cat_path = dog_path.after(0.9, dx=-0.2, dy=0.25)
    freeze = lambda t: pulse(t, snort, snort + 3.6, 0.15)
    for bird, path, seed in ((dog, dog_path, 0.0), (cat, cat_path, 2.0)):
        shot.actor(bird, turkey_actor(
            path, tiptoe=True, seed=seed, worry=lambda t: 0.3 + 0.7 * freeze(t),
            look=lambda t: 2.3 * freeze(t), glance=lambda t: -freeze(t)))
    shot.camera(lambda t: V((dog_path.at(t).x - 0.5, -8.6, 1.9)),
                lambda t: V((dog_path.at(t).x - 0.4, 0.2, 0.7)))
    shot.caption("tip", 1.0, 2.0, y=0.1, x=-0.3, size=0.06, colour=CYAN)
    shot.caption("toe", 2.0, 3.0, y=0.16, x=-0.1, size=0.06, colour=CYAN)
    shot.caption("tip", 3.0, 4.0, y=0.1, x=0.1, size=0.06, colour=CYAN)
    shot.caption("toe", 4.0, 5.0, y=0.16, x=0.3, size=0.06, colour=CYAN)
    shot.burst("SNRRRK!", V((5.4, -1.6, 0.6)), snort, 1.6, size=0.5)
    shot.caption("(nobody move)", snort + 1.0, snort + 3.6, size=0.06)
    shot.caption("...", snort + 2.2, snort + 3.6, y=0.3, size=0.12, colour=YELLOW)
    shot.caption("Phase one: complete.", 19.5, 24.6)
    shot.cut(2.0, 4.6, off(dog_path, 0.7, -1.7, 0.12), off(dog_path, 0, 0, 0.16), lens=50)
    shot.cut(snort, snort + 1.2, (4.2, -3.9, 0.5), (5.4, -1.6, 0.35), lens=45)
    shot.cut(snort + 1.2, snort + 3.7, off(dog_path, 1.5, -1.8, 0.75), off(dog_path, -0.1, 0.1, 0.66), lens=55)
    shot.cut(20.0, 22.6, (9.0, -2.2, 0.9), (14.9, -1.5, 1.0), lens=35)
    shot.whisper("shhh.", 4.0, 6.0, x=-0.3)
    shot.whisper("nobody. move.", snort + 0.8, snort + 3.4)


def shot_corner(shot):
    farm_set()
    night()
    dog, guard = make_dog(), make_guards(1)[0]
    cat = make_cat()
    wall_x = BARN_CORNER.x + 0.9
    dog_path = Path([(0, wall_x, 12.5), (4.0, wall_x, 7.9), (6.0, wall_x, 7.9),
                     (7.0, wall_x, 6.7), (13.6, wall_x, 6.7), (14.0, wall_x, 8.2),
                     (19.0, wall_x, 8.2), (20.0, wall_x, 6.7), (25.5, wall_x, 6.7),
                     (27.5, wall_x + 1.5, 3.0), (30, wall_x + 6, -3.5)], facing=-math.pi / 2)
    cat_path = Path([(0, wall_x, 14.0), (4.4, wall_x, 9.3), (25.8, wall_x, 9.3),
                     (26.8, wall_x, 7.0), (28.5, wall_x + 1.5, 3.2), (31, wall_x + 6, -3.2)],
                    facing=-math.pi / 2)
    peek = lambda t: pulse(t, 7.0, 13.6, 0.3) + pulse(t, 20.0, 25.3, 0.3)
    scare = lambda t: pulse(t, 13.4, 19.0, 0.2)
    shot.actor(dog, turkey_actor(
        dog_path, tiptoe=True, look=lambda t: -1.3 * peek(t) + 2.6 * pulse(t, 15.5, 18.5),
        worry=lambda t: 0.5 + 0.5 * scare(t), glance=lambda t: peek(t) - scare(t)))
    shot.actor(cat, turkey_actor(
        cat_path, tiptoe=True, seed=2.0, worry=lambda t: 0.8,
        look=lambda t: 0.5 * math.sin(1.9 * t), glance=lambda t: math.sin(3.1 * t)))
    guard_path = Path([(0, -8, 2.5), (3, -8, 2.5), (12.5, 8.5, 3.0), (14.5, 8.5, 3.0),
                       (30, -12, 1.0)], facing=0.0)                # turns back well short of them
    shot.actor(guard, farmer_actor(guard_path, look=lambda t: 0.9 * math.sin(1.1 * t)))
    give_flashlight(guard)
    shot.camera(lambda t: V((27.5 - 1.2 * ramp(t, 0, 30), 0.9, 1.9)),
                lambda t: V((19.2, 6.2, 0.9)), lens=35)
    farm_smoke(shot)
    shot.caption("Phase two: the yard.", 0.5, 5.5)
    shot.label("SECURITY\n(night shift)", guard_path.at, 8.0, 12.8, size=0.4, arrow=0.4,
               colour=RED, rise=3.1, character=True)
    shot.burst("!", head_of(dog_path, 0.6), 13.5, 1.0, size=0.5, colour=YELLOW)
    shot.caption("(holding breath)", 14.8, 18.6, size=0.06, colour=CYAN)
    shot.caption("...", 16.2, 18.6, y=0.3, size=0.12, colour=YELLOW)
    shot.caption("\"Clear.\"", 22.5, 25.0, y=0.3, size=0.085, colour=YELLOW)
    shot.caption("\"GO GO GO\"", 25.4, 29.6, y=0.3, size=0.1, colour=RED)
    shot.cut(7.0, 9.5, (20.1, 5.1, 0.74), off(dog_path, 0, 0, 0.72), lens=60)
    shot.cut(9.5, 13.4, (21.3, 6.5, 0.85), off(guard_path, 0, 0, 1.2), lens=50)
    shot.cut(13.6, 15.6, (22.7, 7.4, 0.7), off(dog_path, 0, 0, 0.7), lens=60)
    shot.cut(16.0, 18.7, (22.4, 9.8, 0.7), off(cat_path, 0, 0, 0.7), lens=60)
    shot.cut(25.4, 30.1, off(dog_path, 2.8, -2.6, 0.4), off(dog_path, 0, 0, 0.5), lens=35)


def shot_dash(shot):
    farm_set()
    night()
    dog = make_dog()
    cat = make_cat()
    dog_path = Path([(0, 22, 4.5), (0.6, 22, 4.5), (3.0, 26.5, -1.6), (7.5, 26.5, -1.6),
                     (10.0, 33.6, 3.0), (15.0, 33.6, 3.0), (17.8, 39.0, -1.4),
                     (21.5, 39.0, -1.4), (25, 44, 0.5)])
    cat_path = dog_path.after(0.7, dx=-0.9, dy=0.5)
    hiding = lambda t: pulse(t, 3.4, 7.3) + pulse(t, 10.4, 14.8) + pulse(t, 18.2, 21.3)
    for bird, path, seed in ((dog, dog_path, 0.0), (cat, cat_path, 2.0)):
        shot.actor(bird, turkey_actor(
            path, seed=seed, look=lambda t: 1.4 * math.sin(2.4 * t) * hiding(t),
            worry=lambda t: 0.6, glance=lambda t: math.sin(5 * t) * hiding(t)))
    sweep = add_lamp((31, -18, 12), 60000, (1.0, 0.95, 0.8), "SPOT")   # searchlight
    sweep.data.spot_size = 0.28
    for frame, t in shot.frames():
        aim = V((22 + 22 * (0.5 + 0.5 * math.sin(0.5 * t + 2.5)), 13 + 3 * math.sin(0.9 * t), 0))
        sweep.rotation_euler = (aim - sweep.location).to_track_quat("-Z", "Y").to_euler()
        sweep.keyframe_insert("rotation_euler", frame=frame)
    shot.camera(lambda t: V((24 + 12 * ramp(t, 0, 25), -13.5, 7.5)),
                lambda t: V((25 + 13 * ramp(t, 0, 25), 0.5, 0.5)), lens=32)
    farm_smoke(shot)
    shot.dust(dog_path)
    shot.dust(cat_path)
    shot.caption("Phase two: run.", 0.3, 4.5)
    shot.caption("(quietly)", 2.2, 4.5, y=-0.31, x=0.5, size=0.055, colour=CYAN)
    shot.caption("hide.", 4.6, 7.2, y=0.32, size=0.09, colour=YELLOW)
    shot.caption("run.", 7.6, 10.0, y=0.32, size=0.09, colour=YELLOW)
    shot.caption("hide.", 10.6, 14.6, y=0.32, size=0.09, colour=YELLOW)
    shot.caption("run.", 15.2, 17.6, y=0.32, size=0.09, colour=YELLOW)
    shot.caption("This is going really well.", 19.0, 24.6)
    shot.cut(0.6, 3.2, off(dog_path, 1.0, -3.2, 0.5), off(dog_path, 0.3, 0, 0.45), lens=35)
    shot.cut(3.5, 7.3, (28.4, -3.8, 0.6), (26.3, -1.3, 0.5), lens=50)
    shot.cut(10.4, 14.8, (35.6, 1.0, 0.6), (33.3, 3.2, 0.5), lens=50)
    shot.cut(15.1, 17.9, off(dog_path, 1.2, -3.0, 0.5), off(dog_path, 0.3, 0, 0.45), lens=35)


def shot_discovered(shot):
    """Caught in the torch beam: a big fright, Cat bolts, the whistle, the alarm, the chase is on."""
    farm_set()
    night()
    dog, cat, guard = make_dog(), make_cat(), make_guards(1)[0]
    caught, bolt, whistle, alarm_at, run = 4.0, 5.6, 6.2, 7.4, 7.8
    dog_path = Path([(0, 39, -1.4), (0.4, 39, -1.4), (caught, 45.5, 1.0), (run, 45.5, 1.0),
                     (run + 1.6, 54, 2.4), (14, 79, 2.4)], facing=0.3)
    cat_path = Path([(0, 38, -0.8), (0.9, 38, -0.8), (caught + 0.2, 44.2, 1.9), (bolt, 44.2, 1.9),
                     (bolt + 0.3, 43.6, 2.0), (bolt + 3.6, 22, 5.5), (14, 22, 5.5)], facing=0.3)
    guard_path = Path([(0, 58, 5), (1.5, 58, 5), (caught - 0.3, 50.3, 2.2), (run + 0.5, 50.3, 2.2),
                       (run + 2.0, 55, 2.6), (14, 76.5, 2.6)], facing=math.pi)
    frozen = lambda t: pulse(t, caught, run, 0.1)

    def shiver(pose, t):
        add_turn(pose, "Body", roll=0.06 * math.sin(38 * t) * frozen(t))
        return pose

    shot.actor(dog, turkey_actor(dog_path, tiptoe=True, startle=caught, extra=shiver,
                                 worry=lambda t: 0.3 + 0.7 * ramp(t, caught, caught + 0.2),
                                 glance=frozen, lids=lambda t: -0.5 * frozen(t)))
    shot.actor(cat, turkey_actor(cat_path, seed=2.0, startle=caught + 0.15, extra=shiver,
                                 worry=lambda t: 1.0, lids=lambda t: -0.5 * frozen(t),
                                 talk=[(bolt - 0.6, bolt)]))

    def guard_extra(pose, t):                      # he jumps too, then finds his whistle
        jump = pulse(t, caught, caught + 0.8, 0.12)
        pose = blend(pose, dict(pose, Spine=(0.3, 0, 0), UpperArm_L=(0, 0, -0.3),
                                UpperArm_R=(0, 0, 0.3)), jump)
        blow = pulse(t, whistle, alarm_at + 0.2, 0.15)
        return blend(pose, dict(pose, UpperArm_L=(1.3, 0, -1.2), ForeArm_L=(0, -2.2, 0),
                                Head=(0.2, 0, 0)), blow)

    shot.actor(guard, farmer_actor(guard_path, extra=guard_extra))
    give_flashlight(guard)
    alarm(shot, BEACONS, alarm_at)
    farm_smoke(shot)
    for path in (dog_path, cat_path, guard_path):
        shot.dust(path)
    shot.camera((44, -10.5, 2.4), (47.5, 1.5, 1.0), lens=35)
    shot.cut(caught, caught + 0.9, (47.6, -0.6, 0.8), (45.5, 1.0, 0.9), lens=50)
    shot.cut(caught + 0.9, bolt - 0.3, (49.0, 0.7, 1.2), (50.3, 2.2, 1.62), lens=60)
    shot.cut(bolt - 0.3, whistle, off(cat_path, -3.0, -1.8, 0.5), off(cat_path, 0, 0, 0.5), lens=35)
    shot.cut(whistle, alarm_at, (48.9, 0.6, 1.3), (50.3, 2.2, 1.6), lens=55)
    shot.cut(alarm_at, run, (43.5, -5.5, 4.5), (40, -8, 7.3), lens=50)
    shot.cut(run, 14.1, off(dog_path, 4.8, -3.4, 0.8), off(dog_path, -1.2, 0, 0.8), lens=30)


def shot_assemble(shot):
    """The door comes off its hinges and security pours out - followed by the farmers."""
    def build(sets):
        add_shed(sets, (0, 10), (28, 10, 6.2), (0.20, 0.24, 0.32, 1))
        sets.box((0, 4.97, 1.65), (4.3, 0.1, 3.3), (0.02, 0.03, 0.05, 1))        # doorway
        for dx in (-2.3, 2.3):
            sets.box((dx, 4.92, 1.7), (0.3, 0.14, 3.5), fs.WHITE)
        sets.box((0, 4.92, 3.5), (4.9, 0.14, 0.3), fs.WHITE)
        for x in (-10, -6.5, 6.5, 10):
            sets.box((x, 4.96, 2.6), (2.0, 0.06, 1.2), (0.05, 0.07, 0.12, 1))    # windows
        for x in (-12.5, 12.5):                                                  # patrol cars
            sets.box((x, 0.5, 0.7), (4.0, 1.8, 0.8), fs.WHITE, 0.3 if x < 0 else -0.3)
            sets.box((x, 0.5, 1.3), (2.2, 1.6, 0.6), INK, 0.3 if x < 0 else -0.3, taper=(0.8, 0.9))

    chase_set(build, lamps=((-11, -8), (11, -8)))
    fs.add_text("SECURITY", (0, 4.88, 4.6), 1.0, fs.flat_material("Sign_White", fs.WHITE))
    burst = 1.0
    add_door(shot, (-2.15, 4.9, 0), 2.15, 3.3, 0.0, -1.4, [], burst=burst)
    add_door(shot, (2.15, 4.9, 0), 2.15, 3.3, math.pi, 1.4, [], burst=burst)
    shot.poof((0, 4.6, 1.2), burst, count=14, size=0.9, reach=3.2)

    go = 9.0
    guards = make_guards(10)
    for i, guard in enumerate(guards):
        out = burst + 0.2 + 0.28 * i
        spot = (-6 + 3 * (i % 5), -0.4 - 2.3 * (i // 5))
        side = -0.7 if i % 2 else 0.7
        path = Path([(0, side, 8.0), (out, side, 8.0), (out + 0.5, side, 4.0), (out + 1.8, *spot),
                     (go + 0.12 * i, *spot), (go + 1.6 + 0.12 * i, spot[0] + 8, spot[1] - 1), (13, spot[0] + 36, spot[1] - 2)],
                    facing=-math.pi / 2)
        shot.actor(guard, farmer_actor(path, look=lambda t, i=i: 0.8 * math.sin(2.3 * t + i) * pulse(t, 5.0, go)))
        shot.dust(path)
    farmers = make_farmers()
    marks = [(-2.5, -6.0), (0, -6.8), (2.5, -6.0)]
    paths = []
    for i, farmer in enumerate(farmers):
        out = 3.4 + 0.6 * i
        paths.append(Path([(0, 0, 8.5), (out, 0, 8.5), (out + 0.6, 0, 3.6), (out + 2.0, *marks[i]),
                           (go - 0.3, *marks[i]), (go + 1.4, marks[i][0] + 8, marks[i][1]), (13, marks[i][0] + 36, marks[i][1])],
                          facing=-math.pi / 2))
        shot.actor(farmer, farmer_actor(paths[i]))
        shot.dust(paths[i])
    alarm(shot, [(-14, 5, 6.6), (14, 5, 6.6), (-11, -8, 7.3), (11, -8, 7.3)], 0.0)
    shot.label("SECURITY\n(all of them)", V((0, -1.5, 0)), 3.2, 6.0, size=0.6, arrow=0.5, rise=3.6,
               character=True)
    names = ["FARMER #1", "FARMER #2", "FARMER #3\n(first day)"]
    for i in range(3):
        shot.label(names[i], V((marks[i][0], marks[i][1], 0)), 6.2, go - 0.4, size=0.3, arrow=0.3,
                   rise=2.7 + 0.5 * (i == 1), character=True)
    shot.camera((0, -18, 4.4), (0, -1.5, 1.6), lens=28)
    shot.cut(0.5, 2.3, (4.5, -1.5, 0.9), (0, 4.9, 1.7), lens=28)                 # the door
    shot.cut(6.2, go - 0.4, (0, -14.5, 2.0), (0, -6.3, 1.9), lens=30)            # the farmers
    shot.cut(go, 13.1, (19, -9.5, 1.0), (10, -3.5, 1.3), lens=30)


def shot_chase_yard(shot):
    """The silo field: a slalom through rows of silos that go on for ever."""
    def build(sets):
        for row, y in enumerate((4, 14, 24, 34, 44, 54)):
            for x in range(-60, 61, 10):
                h = 10 + 2 * ((x // 10 + row) % 3)
                sets.stick((x, y, 0), (x, y, h), 2.4, 2.4, METAL, 16)
                sets.stick((x, y, h), (x, y, h + 1.8), 2.45, 0.3, METAL_DARK, 16)
                for z in (3, 6, 9):
                    sets.stick((x, y, z), (x, y, z + 0.12), 2.44, 2.44, METAL_DARK, 16)
                sets.stick((x + 2.45, y, 0), (x + 2.45, y, h), 0.05, 0.05, RUST, 4)   # ladder rail
            sets.stick((-60, y, 9.2), (60, y, 9.2), 0.25, 0.25, RUST, 8)          # feed pipe
        for x in (-25, -5, 15, 35):
            sets.box((x, -1.5, 0.15), (1.2, 1.2, 0.3), METAL_DARK)                # steam vents

    chase_set(build, lamps=((-20, -7), (0, -7), (20, -7)), skyline=False)
    up, down = 9.0, -1.5
    dog_path = Path([(0, -42, down), (2.0, -27.5, down), (2.8, -22.5, up), (5.2, -7.5, up),
                     (6.0, -2.5, down), (8.4, 12.5, down), (9.2, 17.5, up), (11.4, 32.5, up),
                     (12.2, 37.5, down), (16, 60, down)])
    dog, farmers = chase_cast()
    shot.actor(dog, turkey_actor(dog_path, worry=lambda t: 0.9, glance=lambda t: -1.0))
    shot.dust(dog_path)
    bonk = 4.1
    for i, farmer in enumerate(farmers):
        path = dog_path.after(0.9 + 0.65 * i, dy=0.6 * (i - 1))
        if i == 1:                                   # farmer #2 does not make the first gap
            path = Path([(0, -46, down), (3.4, -27.5, down), (bonk, -22.3, 3.4), (16, -22.4, 3.3)])
        shot.actor(farmer, farmer_actor(path, extra=tumble(bonk) if i == 1 else None))
        shot.dust(path)
    shot.poof((-22.3, 2.6, 1.0), bonk, count=10, size=0.7, reach=1.8)
    for i, guard in enumerate(make_guards(4)):       # the search party, two rows back
        path = Path([(0, 50 + 5 * i, 19), (16, -48 + 5 * i, 19)])
        shot.actor(guard, farmer_actor(path))
        give_flashlight(guard)
    for x in (-25, -5, 15, 35):
        shot.smoke((x, -1.5, 0.3), puffs=5, life=1.6, rise=3.2, size=0.7, drift=(0, 0, 0), colour=STEAM)
    alarm(shot, [(-20, -7, 7.3), (0, -7, 7.3), (20, -7, 7.3)], 0.0)
    shot.camera((0, -24, 13), (0, 12, 3.5), lens=24)
    shot.cut(1.2, 2.4, (-34.5, -4.2, 1.0), off(dog_path, 0, 0, 0.6), lens=30)
    shot.cut(bonk - 0.1, bonk + 1.5, (-17.5, -2.5, 1.2), (-22.3, 3.0, 1.2), lens=30)
    shot.cut(6.3, 8.4, (5, -3, 36), (5, 4, 0), lens=30)
    shot.cut(9.2, 11.4, (36.5, 9.3, 0.9), off(dog_path, 0, 0, 0.6), lens=30)      # down the lane
    shot.cut(12.6, 16.1, (52, -6, 2.0), off(dog_path, 0, 0, 0.6), lens=35)


def shot_chase_shed(shot):
    """Along the packing line - the wrong way down a conveyor belt."""
    shed_set()
    night(0.3)
    dog = make_dog()
    farmers = make_farmers()
    belt_speed, gap, top = 2.5, 2.6, 0.98
    dog_x = lambda t: -17 + 1.12 * t

    cartons = fs.Set()
    for i in range(-2, 46):
        for x, y, turn in ((gap * i, 1.5, 0.1 * (i % 3 - 1)), (gap * i + 1.3, 3.6, 0.0)):
            cartons.box((x, y, top + 0.22), (0.7, 0.8, 0.44), CARTON, turn)
            cartons.box((x, y, top + 0.445), (0.72, 0.12, 0.012), PLANK, turn)           # tape
            cartons.box((x, y - 0.405, top + 0.26), (0.34, 0.012, 0.2), PAPER, turn)     # label
            cartons.box((x, y - 0.412, top + 0.26), (0.18, 0.012, 0.1), RED, turn)       # "FRAGILE"
    boxes = cartons.build("Cartons")
    for frame, t in shot.frames():
        boxes.location = (-22 - belt_speed * t + 20, 0, 0)
        boxes.keyframe_insert("location", frame=frame)

    def dog_at(t):
        beat = (dog_x(t) + 2 + belt_speed * t) / gap          # hop each carton
        hop = max(0.0, math.cos(2 * math.pi * beat)) ** 0.7
        on_belt = 1 - ramp(t, 27.0, 27.6)
        return V((min(dog_x(t), 13.5) + 9 * ramp(t, 27.0, 30), 1.5 - 2.5 * ramp(t, 27.0, 28.5),
                  on_belt * (top + 0.75 * hop * pulse(t, 0.5, 27, 0.4))))

    def dog_extra(pose, t):
        turkey_gait(pose, 3.4 * t, 1.0, run=1.0, t=t)
        pose["at"], pose["heading"] = dog_at(t), -0.5 * pulse(t, 27.0, 28.6)
        return pose

    shot.actor(dog, turkey_actor(extra=dog_extra, worry=lambda t: 1.0,
                                 glance=lambda t: math.sin(2 * t)))
    lead = Path([(0, -24, -1.2), (1.5, -24, -1.2), (27.5, 10, -1.2), (30, 24, -1.0)])
    shot.actor(farmers[0], farmer_actor(lead, gait=lambda t: CHASE_SPEED * t))
    shot.actor(farmers[2], farmer_actor(lead.after(1.3, dy=-1.0),
                                        gait=lambda t: CHASE_SPEED * t))
    # Farmer #2 climbs on the belt and is carried off backwards.
    ride = Path([(0, -25, -0.4), (2.5, -25, -0.4), (9.5, -9, -0.4), (10.5, -8, 1.5, top),
                 (13.0, -6.5, 1.5, top), (26, -30, 1.5, top)])
    shot.actor(farmers[1], farmer_actor(
        ride, gait=lambda t: CHASE_SPEED * t,
        extra=lambda pose, t: pose.update(heading=ride.heading(min(t, 12.5))) or pose))
    shot.camera(lambda t: V((0.55 * dog_at(t).x, -14.5, 3.6)),
                lambda t: V((0.75 * dog_at(t).x, 1.0, 1.3)), lens=32)
    for x in (-19, 19):                                            # steam from the machines
        shot.smoke((x, 3.6, 3.4), puffs=6, life=3.0, rise=2.6, size=0.7, drift=(0, -0.2, 0),
                   colour=STEAM)
    shot.dust(lead)
    shot.dust(lead.after(1.3, dy=-1.0))
    shot.caption("EGG PACKING DEPT.", 0.3, 4.0, y=0.37, size=0.1, colour=YELLOW)
    shot.caption("hop", 4.5, 5.2, y=0.12, x=-0.2, size=0.07, colour=CYAN)
    shot.caption("hop", 5.3, 6.0, y=0.17, x=0.0, size=0.07, colour=CYAN)
    shot.caption("hop", 6.1, 6.8, y=0.12, x=0.2, size=0.07, colour=CYAN)
    shot.label("wrong way!", ride.at, 14.0, 20.0, size=0.3, arrow=0.3, colour=RED, rise=3.4)
    shot.caption("Farmers remaining: 2", 20.5, 25.5, size=0.065)
    shot.burst("EXIT", V((21, -1, 2.4)), 27.6, 1.6, size=0.4, colour=YELLOW)
    shot.cut(4.0, 8.0, off(dog_at, 1.8, -3.2, 1.7), off(dog_at, 0, 0, 0.5), lens=35)
    shot.cut(10.0, 13.5, off(ride, 1.5, -3.6, 1.9), off(ride, 0, 0, 1.2), lens=35)
    shot.cut(15.5, 19.5, off(ride, -3.0, -3.0, 1.8), off(ride, 0, 0, 1.2), lens=35)
    shot.cut(21.5, 26.0, off(dog_at, 4.5, -0.3, 0.9), off(dog_at, 0, 0, 0.5), lens=30)
    add_door(shot, (23.85, -2.1, 0), 2.2, 2.8, math.pi / 2, 1.3, [(27.2, None)], colour=METAL_DARK)


MAZE_WALLS = [  # (x, y, length along y) rows of crates forming a zig-zag
    (4, 2.5, 9), (8, -2.5, 9), (12, 2.5, 9), (16, -2.5, 9), (20, 2.5, 9)]


def shot_chase_crates(shot):
    """The crate yard: one farmer takes a shortcut, two meet head-on."""
    sets = fs.Set()
    fs.add_ground(sets)
    sets.box((12, 0, 0.01), (44, 24, 0.02), YARD)
    rng = random.Random(11)
    for x, y, length in MAZE_WALLS:
        for k in range(int(length / 1.15)):
            add_crate_stack(sets, x, y - length / 2 + 0.6 + 1.15 * k, 2 + (k % 3 == 0), rng=rng)
    for x in range(-2, 28, 2):
        for y in (-8.2, 8.2):
            add_crate_stack(sets, x + 0.3 * (x % 3), y, 3, rng=rng)
    sets.build("CrateYard")
    night()
    for x in (2, 12, 22):
        add_lamp((x, -3, 9), 4500, (1.0, 0.9, 0.7))
    alarm(shot, [(0, -8.2, 3.8), (12, 8.2, 3.8), (24, -8.2, 3.8)], 0.0)

    dog = make_dog()
    farmers = make_farmers()
    zig = [(-4, 0), (2, -4.5), (6, -4.8), (6, 5), (10, 5.2), (10, -5), (14, -5.2),
           (14, 5), (18, 5.2), (18, -5), (22, -5.2), (22, 3), (30, 3)]
    step = 1.75
    dog_path = Path([(0.0 if i == 0 else 1.0 + step * (i - 1) + step, x, y)
                     for i, (x, y) in enumerate(zig)])
    shot.actor(dog, turkey_actor(dog_path, worry=lambda t: 0.8, glance=lambda t: -0.8))

    crash, bonk = 9.0, 19.5
    # Farmer #3 cuts straight across and meets a wall of crates.
    short = Path([(0, -8, 1), (2.6, -6, 0.5), (crash, 7.4, 0.6), (30, 7.5, 0.6)])
    shot.actor(farmers[2], farmer_actor(short, extra=tumble(crash)))
    # Farmers #1 and #2 split up to cut him off... and find each other.
    one = dog_path.after(1.3)
    one = Path([(t, p.x, p.y) for t, p in one.points if t < bonk - 2.0]
               + [(bonk, 17.4, 0.3), (30, 17.5, 0.3)])
    two = Path([(0, -9, -1), (3.0, -7, -1), (9.0, 2, -7.0), (15.0, 18, -7.0),
                (bonk, 18.6, 0.0), (30, 18.5, 0.0)])
    shot.actor(farmers[0], farmer_actor(one, extra=tumble(bonk)))
    shot.actor(farmers[1], farmer_actor(two, extra=tumble(bonk + 0.1)))

    loose = []                                    # crates knocked flying
    for i in range(5):
        box = fs.Set()
        add_crate_stack(box, 0, 0, 1, size=0.9)
        loose.append(box.build(f"LooseCrate{i}"))
    for i, obj in enumerate(loose):
        angle = -0.9 + 0.45 * i
        for frame, t in shot.frames():
            k = min(max((t - crash) / 0.9, 0.0), 1.0)
            reach = 2.2 + 0.5 * i
            obj.location = (8.3 + reach * k * math.cos(angle), 0.4 * i - 1 + reach * k * math.sin(angle),
                            1.2 + i % 2 + 2.2 * math.sin(math.pi * k) - (1.2 + i % 2) * k
                            - (0 if t >= crash else 30))
            obj.rotation_euler = (3 * k * (i - 2), 2 * k, k * i)
            obj.keyframe_insert("location", frame=frame)
            obj.keyframe_insert("rotation_euler", frame=frame)

    shot.camera(lambda t: V((12 + 0.25 * (dog_path.at(t).x - 12), -15.5, 17)),
                lambda t: V((12 + 0.4 * (dog_path.at(t).x - 12), 0.5, 0.5)), lens=32)
    shot.dust(dog_path)
    shot.dust(one)
    shot.dust(two)
    shot.poof((8.3, 0.5, 0.8), crash, count=12, size=0.9, reach=2.6)
    shot.poof((18.0, 0.2, 0.8), bonk, count=10, size=0.7, reach=1.8)
    shot.caption("THE CRATE YARD", 0.3, 3.6, y=0.37, size=0.1, colour=YELLOW)
    shot.label("shortcut!", short.at, 5.2, crash - 0.2, size=0.5, arrow=0.5, colour=CYAN,
               rise=3.2)
    shot.burst("CRASH!", V((8.3, 0.5, 2.0)), crash, 1.6, size=1.1)
    shot.caption("It was not a shortcut.", crash + 1.4, crash + 5.2, size=0.065)
    shot.burst("BONK", V((18, 0.2, 2.0)), bonk, 1.6, size=1.1)
    shot.caption("Farmers remaining: 0", bonk + 1.6, 25.5, size=0.07, colour=YELLOW)
    shot.caption("(temporarily)", bonk + 3.2, 25.5, y=-0.31, x=0.55, size=0.05, colour=CYAN)
    shot.caption("FREEDOM  -->", 26.0, 29.7, y=0.3, x=0.4, size=0.09, colour=RED)
    shot.cut(2.0, 5.5, off(dog_path, 0, -4.5, 6.0), off(dog_path, 0, 0, 0.3), lens=35)
    shot.cut(crash - 1.4, crash + 1.8, (11.8, -3.6, 2.3), (8.3, 0.5, 1.0), lens=32)
    shot.cut(bonk - 1.6, bonk + 1.8, (21.0, -4.2, 2.6), (18, 0.2, 1.0), lens=32)
    shot.cut(24.0, 28.5, off(dog_path, 0, -4.0, 5.0), off(dog_path, 0, 0, 0.3), lens=35)


def shot_chase_fence(shot):
    """Over the fence and into the corn."""
    farm_set(corn=True)
    night()
    dog = make_dog()
    farmers = make_farmers()
    takeoff = 5.4
    run_in = Path([(0, 54, 0), (takeoff, 74.5, 0), (takeoff + 0.1, 75, 0)])

    def dog_at(t):
        if t < takeoff:
            return run_in.at(t)
        u = t - takeoff
        x = 74.5 + 3.4 * u
        arc = 3.4 * math.sin(math.pi * min(u / 3.4, 1.0))
        return V((min(x, 104), 0.2 * u, max(arc, 0.0)))

    def dog_extra(pose, t):
        air = pulse(t, takeoff, takeoff + 3.4, 0.25)
        pose = blend(pose, fs.flying(t * 1.5), air)
        if t > takeoff + 3.3:
            turkey_gait(pose, 3.2 * t, 1.0, run=1.0, t=t)
        pose["at"], pose["heading"] = dog_at(t), 0.0
        return pose

    shot.actor(dog, turkey_actor(run_in, extra=dog_extra, worry=lambda t: 0.9 - 1.6 * ramp(t, 8, 10)))
    stop_x = FENCE_X - 1.6
    for i, farmer in enumerate(farmers):
        arrive = 7.2 + 0.7 * i
        dy = 0.25 * (i - 1)
        path = Path([(0, 54 - CHASE_SPEED * (1.2 + 0.7 * i), dy),
                     (arrive, stop_x - 0.9 * i, dy), (17.0 + i, stop_x - 0.9 * i, dy),
                     (19.5 + i, FENCE_X - 3, -6.5), (21.5 + i, FENCE_X + 3, -6.5),
                     (30, FENCE_X + 26, -5 + 3 * i)])

        def extra(pose, t, i=i, arrive=arrive):
            if i == 0:                             # shakes the net at the sky
                shake = math.sin(9 * t) * pulse(t, 10.5, 15.5)
                add_turn(pose, "UpperArm_R", roll=-0.25 * shake)
                return pose
            down = pulse(t, arrive + 0.05, 14.0 + i, 0.35)   # ...the other two pile up
            return blend(pose, F_FALLEN, down)

        shot.actor(farmer, farmer_actor(path, extra=extra))
    alarm(shot, BEACONS, 0.0)
    shot.camera(lambda t: V((70 + 9 * ramp(t, 4, 12), -15, 3.0 + 1.5 * ramp(t, 4, 9))),
                lambda t: V((70 + 12 * ramp(t, 3, 11), 0, 1.4)), lens=30)
    farm_smoke(shot)
    shot.dust(run_in)
    shot.poof((stop_x - 0.9, 0.2, 0.5), 7.95, size=0.6)
    shot.poof((stop_x - 1.8, 0.5, 0.5), 8.65, size=0.6)
    shot.caption("Remember attempt #3?", 0.4, 4.6, size=0.07)
    shot.burst("FLAP FLAP FLAP", lambda t: dog_at(t), takeoff + 0.1, 2.6, size=0.5,
               colour=YELLOW, rise=2.2)
    shot.burst("OOF", V((stop_x - 0.8, 0.2, 1.2)), 7.95, 1.2, size=0.6)
    shot.burst("OOF", V((stop_x - 1.8, 0.5, 1.2)), 8.65, 1.2, size=0.6)
    shot.caption("He practised.", 9.6, 13.8, colour=YELLOW)
    shot.caption("\"...the gate. Use the GATE.\"", 15.6, 19.4, size=0.065)
    shot.caption("Into the corn!", 21.0, 29.6)
    shot.cut(0.0, 3.6, off(run_in, 4.2, -1.9, 0.5), off(run_in, 0, 0, 0.55), lens=30)
    shot.cut(takeoff, 8.6, off(dog_at, -1.0, -7.0, 1.4), off(dog_at, 0, 0, 0.5), lens=35)
    shot.cut(8.6, 11.0, (76.3, -3.8, 0.8), (stop_x - 1.2, 0.3, 0.6), lens=35)
    shot.cut(11.0, 14.0, (stop_x - 4.5, -1.8, 1.4), (stop_x, 0, 1.5), lens=45)
    shot.cut(15.2, 19.4, (stop_x - 4.6, -2.8, 0.9), (stop_x - 1.2, 0.2, 0.7), lens=40)     # "use the gate"
    shot.cut(19.4, 23.5, (FENCE_X + 7, -11.5, 1.7), (FENCE_X, -6.5, 1.3), lens=35)         # through the gate
    shot.cut(23.5, 30.1, (93.0, 3.0, 0.7), (FENCE_X + 2, -6.0, 1.4), lens=30)              # into the corn


def add_scarecrow(sets, x, y):
    sets.stick((x, y, 0), (x, y, 2.5), 0.05, 0.05, PLANK, 6)
    sets.stick((x - 0.9, y, 1.9), (x + 0.9, y, 1.9), 0.04, 0.04, PLANK, 6)
    sets.box((x, y, 1.6), (0.7, 0.3, 0.9), SHIRTS[0], taper=(1.3, 1.0))
    sets.ball((x, y, 2.4), (0.24, 0.24, 0.26), fs.STRAW)
    sets.stick((x, y, 2.55), (x, y, 2.62), 0.5, 0.5, PLANK, 14)
    sets.stick((x, y, 2.6), (x, y, 3.0), 0.24, 0.08, PLANK, 12)
    for side in (-1, 1):
        sets.stick((x + 0.9 * side, y, 1.9), (x + 1.05 * side, y, 1.6), 0.07, 0.02, fs.STRAW, 5)


def corn_night_set(lane=None, clearing=None, trapdoor=False):
    sets = fs.Set()
    fs.add_ground(sets, (0.10, 0.16, 0.06, 1))

    def keep(x, y):
        if lane and any(abs(y - ly) < 0.95 for ly in lane):
            return False
        if clearing and ((x * x + y * y) < clearing ** 2 or (abs(x - 0.5) < 2.6 and y < 0)):
            return False                         # the clearing, and a gap for the camera
        return True

    add_corn(sets, (-15, 15), (-5.5, 11.5), keep)
    if trapdoor:
        sets.box((0, 0, 0.02), (2.5, 2.5, 0.04), INK)              # the hole
        sets.stick((2.2, 1.6, 0), (2.2, 1.6, 0.9), 0.03, 0.03, PLANK, 5)
        sets.box((2.2, 1.57, 0.95), (1.5, 0.05, 0.5), PAPER)
        add_scarecrow(sets, -2.7, 2.6)
    else:
        add_scarecrow(sets, 7.5, 4.2)
    sets.build("CornSet")


def shot_corn_hide(shot):
    corn_night_set(lane=(1.5, 6.9))
    night(2.6)
    dog = make_dog()
    farmers = make_farmers()
    dog_path = Path([(0, -13, 1.5), (0.5, -13, 1.5), (8.5, -3, 1.5), (14.0, -3, 1.5),
                     (21.0, 4.5, 1.5), (25, 4.5, 1.5)])
    still = lambda t: pulse(t, 8.6, 13.8, 0.2)
    shot.actor(dog, turkey_actor(
        dog_path, tiptoe=True, worry=lambda t: 0.4 + 0.6 * still(t) - 1.0 * ramp(t, 21, 22),
        look=lambda t: 1.4 * still(t) * math.sin(1.4 * t), glance=lambda t: still(t)))
    for i, farmer in enumerate(farmers):
        start = -22 - 4 * i
        path = Path([(0, start, 6.9), (6.0 + 1.5 * i, -4 + 4 * i, 6.9), (12.5 + i, -4 + 4 * i, 6.9),
                     (25, 30 + 4 * i, 6.9)])
        shot.actor(farmer, farmer_actor(path, gait=lambda t, p=path: p.distance(t) * 2.2,
                                        look=lambda t, i=i: -1.2 * math.sin(1.3 * t + 2 * i)))
        give_flashlight(farmer)
    shot.camera(lambda t: V((dog_path.at(t).x * 0.7, -8.0, 7.5)),
                lambda t: V((dog_path.at(t).x * 0.8, 3.0, 0.5)), lens=32)
    shot.caption("The cornfield.", 0.4, 4.4)
    shot.caption("tip", 4.6, 5.5, y=0.14, x=-0.15, size=0.06, colour=CYAN)
    shot.caption("toe", 5.6, 6.5, y=0.2, x=0.05, size=0.06, colour=CYAN)
    shot.caption("(be the corn)", 9.4, 13.6, size=0.065)
    shot.caption("\"He went THAT way.\"   \"No, THAT way.\"", 14.4, 19.4, y=0.36, size=0.055)
    shot.burst("phew", head_of(dog_path, 0.6), 21.6, 2.4, size=0.35, colour=CYAN)
    lane0 = Path([(0, -22, 6.9), (6.0, -4, 6.9), (12.5, -4, 6.9), (25, 30, 6.9)])
    shot.cut(3.5, 8.0, off(dog_path, 2.6, 0, 0.45), off(dog_path, 0, 0, 0.5), lens=40)
    shot.cut(8.6, 12.0, (7.0, 6.9, 2.7), off(lane0, 0, 0, 1.2), lens=40)
    shot.cut(12.0, 14.0, off(dog_path, 1.6, 0.1, 0.7), off(dog_path, 0, 0, 0.68), lens=60)
    shot.cut(20.5, 25.1, off(dog_path, 2.0, -0.2, 0.6), off(dog_path, 0, 0, 0.62), lens=50)


def shot_trapdoor(shot):
    corn_night_set(clearing=4.2, trapdoor=True)
    night(2.2)
    add_lamp((0, -3, 5), 2500, (0.6, 0.72, 1.0))
    dog = make_dog()
    creak, drop = 12.0, 15.4
    dog_path = Path([(0, -9, 0.2), (1.0, -9, 0.2), (7.0, 0, 0), (30, 0, 0)])

    def extra(pose, t):
        fall = max(0.0, t - drop)
        if t > drop - 0.9:                         # hangs in the air, then goes
            pose = blend(pose, fs.flying(t * 2.0), ramp(t, drop - 0.9, drop - 0.6))
        pose["at"] = dog_path.at(t) + V((0, 0, -14.0 * fall * fall))
        return pose

    shot.actor(dog, turkey_actor(
        dog_path, extra=extra,
        worry=lambda t: -0.8 * pulse(t, 2, creak) + 1.0 * ramp(t, creak, creak + 0.5),
        look=lambda t: (0.6 * math.sin(0.8 * t) * pulse(t, 7.5, creak),
                        -0.5 * pulse(t, creak + 0.8, drop - 0.9)),
        glance=lambda t: math.sin(1.7 * t)))

    for side in (-1, 1):                           # the two door leaves
        leaf = fs.Set()
        leaf.box((side * 0.62, 0, -0.03), (1.24, 2.5, 0.06), PLANK)
        for y in (-0.8, 0, 0.8):
            leaf.box((side * 0.62, y, 0.0), (1.2, 0.08, 0.07), RUST)
        door = leaf.build("TrapdoorLeaf")
        door.location = (side * 1.25, 0, 0.06)
        for v in door.data.vertices:               # hinge on the outer edge
            v.co.x -= side * 1.25
        for when, angle in ((0, 0.0), (drop - 1.0, 0.0), (drop - 0.75, 1.45),
                            (19.0, 1.45), (19.6, 0.0)):
            door.rotation_euler = (0, side * angle, 0)
            door.keyframe_insert("rotation_euler", frame=shot.frame(when))

    shot.camera(lambda t: V((1.0, -8.6 + 1.2 * ramp(t, 6, 12), 2.6)),
                lambda t: V((0, 0, 0.6)), lens=36)
    fs.add_text("NOT A\nTRAPDOOR", (2.2, 1.53, 0.95), 0.15, fs.flat_material("Sign_Ink", INK))
    shot.poof((0, 0, 0.2), drop - 0.85, count=12, size=0.55, reach=2.2)
    shot.caption("Free at last.", 7.6, 11.6, colour=YELLOW)
    shot.burst("creeeak", V((0.9, -0.4, 0)), creak, 1.6, size=0.3, colour=CYAN, rise=0.4)
    shot.burst("?", head_of(dog_path, 0.6), creak + 0.9, 1.2, size=0.45, colour=YELLOW)
    shot.caption("uh oh", drop - 0.8, drop + 0.1, y=0.3, size=0.1, colour=RED)
    shot.burst("AAAAAAAAAA", V((0, 0, 0)), drop + 0.4, 3.0, size=0.5, rise=1.6)
    shot.caption("...", 20.0, 24.6, y=0.3, size=0.14, colour=YELLOW)
    shot.caption("huh.", 22.0, 24.6, size=0.08)
    shot.cut(1.5, 6.0, off(dog_path, 2.6, -2.0, 0.4), off(dog_path, 0, 0, 0.5), lens=35)
    shot.cut(8.6, 11.6, (1.5, -1.7, 0.8), (0, 0, 0.7), lens=55)
    shot.cut(creak, creak + 1.3, (1.7, -1.9, 0.22), (0, 0, 0.1), lens=45)
    shot.cut(creak + 1.3, drop - 1.0, (2.2, -0.9, 0.95), (2.2, 1.5, 0.95), lens=50)
    shot.cut(drop - 1.0, drop, (1.4, -1.6, 0.9), (0, 0, 0.8), lens=60)
    shot.cut(drop, 19.0, (0.3, -1.3, 5.5), (0, 0, 0), lens=30)


def shot_chute(shot):
    depth, speed = 92.0, 7.4
    sets = fs.Set()
    chute_wall(sets, depth)
    sets.build("Chute")
    fs.add_lighting((0.01, 0.012, 0.02, 1), 1.0, (0.2, 0.3, -1), 0.5, (0.6, 0.7, 1.0))
    dog = make_dog()
    z_at = lambda t: -speed * t
    shot.actor(dog, turkey_flyer(
        lambda t: V((0.5 * math.sin(1.9 * t), 0.4 * math.cos(1.3 * t), z_at(t) - 0.7)),
        heading=lambda t: 2.4 * t,
        extra=lambda pose, t: blend(pose, fs.flying(t * 2.3), 1.0)))
    light = add_lamp((0, 0, 0), 2500, (1.0, 0.85, 0.6))
    for frame, t in shot.frames():
        light.location = (1.2, -1.2, z_at(t) + 1.5)
        light.keyframe_insert("location", frame=frame)
    shot.camera(lambda t: V((2.0 * math.cos(0.5 * t), -2.0 + 0.3 * math.sin(0.7 * t), z_at(t) + 2.9)),
                lambda t: V((0, 0, z_at(t) - 0.5)), lens=24)
    white = fs.flat_material("Sign_White", fs.WHITE)
    for z, text in ((-12, "LEVEL -1"), (-28, "LEVEL -2"), (-42, "AUTHORISED\nPERSONNEL ONLY"),
                    (-58, "SERIOUSLY"), (-72, "LAST CHANCE"), (-84, "OK FINE")):
        fs.add_text(text, (0, 2.45, z), 0.5, white)
    shot.caption("AAAAAAAAAAAAAAAAAAAA", 0.2, 11.8, y=0.36, size=0.09, colour=RED)
    shot.caption("(still falling)", 5.0, 8.5, size=0.06)
    shot.caption("(how deep is this)", 8.6, 11.8, size=0.06)
    shot.cut(5.0, 8.0, lambda t: V((0.2, -2.35, z_at(t) - 0.4)),
             lambda t: V((0, 0, z_at(t) - 0.7)), lens=22)


BASE_AGENTS = [  # position, facing, activity
    ((-5.4, -2.1), math.pi / 2, "type"), ((-7.0, -2.1), math.pi / 2, "type"),
    ((5.4, -2.1), math.pi / 2, "type"), ((7.0, 1.7), math.pi / 2, "type"),
    ((-2.6, 5.6), math.pi / 2, "watch"), ((2.2, 5.2), 2.6, "talk"), ((0.9, 5.7), -0.5, "listen")]


def shot_base(shot):
    base_set()
    fs.add_lighting((0.01, 0.012, 0.02, 1), 1.0, (0.1, 0.25, -1), 1.2, (0.7, 0.8, 1.0))
    dog = make_dog()
    land = 3.2
    table = V((0, 0, 0.9))

    def extra(pose, t):
        if t < land + 0.1:
            pose = blend(pose, fs.flying(t * 2.3), 1.0)
        splat = dict(turkey_sleep(t), Head=(0.3, 0, 0), Neck1=(0.2, 0, 0))
        pose = blend(pose, splat, pulse(t, land, 7.5, 0.25) if t >= land else 0.0)
        fall = max(0.0, land - t)
        pose["at"] = table + V((0, 0, 9.0 * fall))
        pose["heading"] = -0.9 + 3.0 * fall
        return pose

    shot.actor(dog, turkey_actor(
        extra=extra, worry=lambda t: 1.0,
        look=lambda t: (-1.5 * pulse(t, 9.5, 12.5, 0.5) + 1.5 * pulse(t, 13.5, 16.5, 0.5)
                        + 0.5 * pulse(t, 19, 21, 0.3)),
        glance=lambda t: math.sin(2.3 * t) * ramp(t, 8, 9)))

    first = fs.make_agent()
    for i, (pos, facing, kind) in enumerate(BASE_AGENTS):
        agent = first if i == 0 else fs.clone(first)
        agent.name = f"Agent{i + 1}"
        agent.scale = ((1.0, 0.94, 1.05, 0.98, 1.03, 0.96, 1.01)[i],) * 3
        phone = (lambda pose, t: blend(pose, dict(pose, UpperArm_R=(0.2, 0, 0.95),
                                                  ForeArm_R=(0.9, 2.3, 0)),
                                       ramp(t, 22.0, 23.0))) if i == 5 else None
        shot.actor(agent, agent_actor(pos, facing, kind, land + 0.5 + 0.13 * i,
                                      (0, 0), seed=i, extra=phone))
    shot.camera(lambda t: V((0.6, -12.5 + 2.4 * ramp(t, 4, 16), 3.4)),
                lambda t: V((0, 1.5, 2.3)), lens=26)
    shot.poof(table, land, count=14, size=0.9, reach=3.0, colour=SMOKE, life=1.5)
    for x in (-9.2, 9.2):                                          # leaky steam pipes
        shot.smoke((x, 7.5, 4.2), puffs=5, life=3.0, rise=1.6, size=0.5, drift=(0, -0.35, 0),
                   colour=STEAM)
    shot.burst("BOOM", table, land, 1.8, size=1.1, rise=1.0)
    shot.label("THE C.I.A.", V((0, 5.4, 0)), 5.0, 9.5, size=0.5, arrow=0.5, rise=3.4,
               character=True)
    shot.caption("...", 6.0, 9.5, y=0.3, size=0.16, colour=YELLOW)
    shot.caption("(seven agents. zero blinks.)", 10.0, 15.5, size=0.06)
    shot.label("hi.", table, 17.0, 20.5, size=0.3, arrow=0.25, colour=CYAN, rise=1.9)
    shot.caption("\"Sir? There's a turkey on the table.\"", 23.4, 28.0, size=0.065)
    shot.caption("And that is how Dog joined the CIA.", 28.5, 34.6, colour=YELLOW)
    shot.caption("(accidentally)", 31.0, 34.6, y=-0.31, x=0.6, size=0.055, colour=CYAN)
    shot.cut(0.0, 2.7, (-4.0, -4.0, 1.5), (-6.2, -2.1, 1.3), lens=40)
    shot.cut(4.6, 6.4, (4.3, -3.6, 1.6), (6.2, -1.4, 1.55), lens=55)
    shot.cut(6.4, 8.4, (0.2, 2.6, 1.6), (0.9, 5.5, 1.55), lens=40)
    shot.cut(8.5, 12.0, (1.9, -1.7, 1.25), (0, 0, 1.5), lens=50)
    shot.cut(13.5, 16.5, (-5.0, 0.4, 1.7), (0, 0, 1.4), lens=40)
    shot.cut(17.0, 20.5, (1.6, -1.4, 1.5), (0, 0, 1.55), lens=65)
    shot.cut(22.0, 26.0, (1.0, 3.2, 1.6), (2.2, 5.2, 1.6), lens=60)


def shot_credits(shot):
    fs.add_lighting((0, 0, 0, 1), 0.0, (0, 0, -1), 0.0)
    cam = shot.camera((0, -10, 1), (0, 0, 1))
    lines = [  # (text, size, gap above, colour)
        (FILM_TITLE, 0.13, 0.0, YELLOW),
        ("Directed by", 0.05, 0.36, PAPER), (DIRECTOR.upper(), 0.1, 0.13, RED),
        ("Starring", 0.05, 0.36, PAPER),
        ("DOG  .....  a turkey", 0.06, 0.12, PAPER),
        ("CAT  .....  also a turkey", 0.06, 0.1, PAPER),
        ("FARMER #1  .....  night shift", 0.06, 0.1, PAPER),
        ("FARMER #2  .....  wrong way", 0.06, 0.1, PAPER),
        ("FARMER #3  .....  first day", 0.06, 0.1, PAPER),
        ("SECURITY  .....  all of them", 0.06, 0.1, PAPER),
        ("THE PIGS  .....  unimpressed", 0.06, 0.1, PAPER),
        ("SEVEN AGENTS  .....  did not blink", 0.06, 0.1, PAPER),
        ("3,998 OTHER TURKEYS  .....  asleep", 0.06, 0.1, PAPER),
        ("No turkeys were caught\nin the making of this film.", 0.045, 0.36, CYAN),
        ("Made with Claude", 0.08, 0.42, YELLOW),
        ("THE END", 0.16, 0.5, RED),
    ]
    roll = link(bpy.data.objects.new("CreditsRoll", None))
    roll.parent = cam
    y = 0.0
    for text, size, gap, colour in lines:
        y -= gap
        holder = link(bpy.data.objects.new("CreditLine", None))
        holder.parent = roll
        holder.location = (0, y, 0)
        shot._text(text, size, colour, holder)
    bottom, top, hold = -0.75, -y, 3.5
    for frame, t in shot.frames():
        k = min(max(t / (shot.seconds - hold), 0.0), 1.0)
        roll.location = (0, bottom + (top - bottom) * k, -2.0)
        roll.keyframe_insert("location", frame=frame)
    shot.caption("(probably)", shot.seconds - 2.6, shot.seconds, y=-0.16, x=0.5, size=0.05,
                 colour=CYAN, keep=True)


# ----------------------------------------------- extra scenes and chase gags --
def shot_barn_wakes(shot):
    """The alarm wakes the whole barn; Cat bursts in, dives into bed and plays innocent."""
    barn_set()
    night(0.6)
    dog, cat = barn_cast(shot, wake=1.0)
    shot.extra(dog, dict(turkey_sleep(), at=V((0, 0, -30))))        # Dog is long gone
    back = Path([(0, 18.5, -1.5), (0.9, 18.5, -1.5), (1.7, 14.4, -1.5), (2.5, 11.5, -3.3),
                 (4.0, 3.6, -3.3), (4.8, CAT_BED.x - 0.2, CAT_BED.y), (5.0, CAT_BED.x, CAT_BED.y),
                 (10, CAT_BED.x, CAT_BED.y)], facing=math.pi)
    shot.actor(cat, turkey_actor(
        back, seed=2.0, worry=lambda t: 1.0 - 1.4 * ramp(t, 5.6, 6.2),
        asleep=lambda t: ramp(t, 5.2, 5.6),
        extra=lambda pose, t: pose.update(heading=back.heading(min(t, 4.7)) * (1 - ramp(t, 4.7, 5.2))) or pose))
    shot.snores(CAT_BED, seed=0.6, since=6.6)                       # very fake snoring
    shot.dust(back)
    add_door(shot, (14.85, -2.45, 0), 1.9, 2.5, math.pi / 2, 1.35, [(1.35, None)])
    alarm(shot, [(14.2, -1.5, 2.9), (6, 4.6, 3.6)], 0.0)
    shot.camera((0, -9.4, 2.7), (1.5, 0.2, 0.7), lens=30)
    x9, y9 = SLEEPERS[9]
    shot.cut(0.9, 2.2, (x9 + 2.0, y9 - 2.2, 0.6), (x9 + 0.2, y9, 0.6), lens=45)
    shot.cut(1.2, 2.2, (10.0, -3.2, 1.0), (14.9, -1.5, 1.1), lens=35)           # the door flies open
    shot.cut(2.2, 5.0, off(back, -3.2, -2.4, 0.6), off(back, 0, 0, 0.5), lens=35)
    shot.cut(6.0, 10.1, CAT_BED + V((1.7, -1.6, 0.5)), CAT_BED + V((0.3, 0, 0.4)), lens=60)


def shot_epilogue(shot):
    """Back in the barn: everyone asleep again, and a note where Dog used to be."""
    barn_set()
    night(0.6)
    dog, cat = barn_cast(shot)
    shot.extra(dog, dict(turkey_sleep(), at=V((0, 0, -30))))
    shot.actor(cat, turkey_actor(at=CAT_BED, asleep=lambda t: 1.0, seed=2.0))
    shot.snores(CAT_BED, seed=0.6)
    note = fs.Set()
    note.box(DOG_BED + V((0, 0, 0.03)), (0.9, 0.6, 0.02), PAPER, 0.25)
    note.build("Note")
    fs.add_text("gone spying.\n- Dog", DOG_BED + V((0, 0, 0.045)), 0.12,
                fs.flat_material("Sign_Ink", INK), rotation=(0, 0, 0.25))
    shot.camera(lambda t: V((1.2, -6.5 + 3.8 * ramp(t, 0, 6), 2.6 - 0.9 * ramp(t, 0, 6))),
                lambda t: V((0.4 * (1 - ramp(t, 0, 6)), -1.5, 0.1)), lens=40)


def chase_set(build=None, ground=YARD, lamps=((-8, -6), (8, -6)), skyline=True):
    """A patch of the farm for one chase gag: ground, light poles, and `build(sets)`."""
    sets = fs.Set()
    fs.add_ground(sets)
    sets.box((0, 0, 0.01), (90, 44, 0.02), ground)
    for x, y in lamps:
        sets.stick((x, y, 0), (x, y, 7.3), 0.12, 0.08, METAL_DARK, 8)
        sets.box((x, y, 7.1), (0.9, 0.3, 0.2), METAL_DARK)
    if build:
        build(sets)
    if skyline:
        add_skyline(sets, seed=sum(map(ord, getattr(build, "__qualname__", "x"))))
    sets.build("ChaseSet")
    night()
    for x, y in lamps:
        add_lamp((x, y, 6.8), 9000, (1.0, 0.9, 0.7))


def chase_cast():
    return make_dog(), make_farmers()


def add_bale(sets, x, y, turn=0.0, z=0.0, size=(1.3, 0.9, 0.9)):
    sets.box((x, y, z + size[2] / 2), size, fs.STRAW, turn)
    for k in (-0.3, 0.3):
        spin = Matrix.Rotation(turn, 4, "Z") @ V((k * size[0], 0, 0))
        sets.box((x + spin.x, y + spin.y, z + size[2] / 2), (0.05, size[1] * 1.02, size[2] * 1.02),
                 PLANK, turn)


def add_tractor(sets, colour=(0.10, 0.42, 0.14, 1)):
    """A tractor at the origin, facing +X."""
    sets.box((0, 0, 1.0), (2.4, 1.1, 0.9), colour)
    sets.box((0.75, 0, 1.5), (0.9, 0.9, 0.5), colour, taper=(0.8, 0.9))
    sets.box((-0.75, 0, 0.75), (1.0, 1.0, 0.25), METAL_DARK)                 # seat platform
    sets.box((-1.2, 0, 1.3), (0.15, 0.9, 0.9), METAL_DARK)                   # seat back
    sets.stick((0.9, 0.3, 1.6), (0.9, 0.3, 2.6), 0.07, 0.07, METAL_DARK, 6)  # exhaust
    sets.stick((-0.1, 0, 1.4), (-0.35, 0, 1.75), 0.03, 0.03, INK, 5)         # steering column
    sets.stick((-0.37, -0.25, 1.77), (-0.37, 0.25, 1.77), 0.03, 0.03, INK, 5)
    for dx, r in ((-0.75, 0.8), (0.9, 0.45)):
        for dy in (-0.75, 0.75):
            sets.stick((dx, dy - 0.14, r), (dx, dy + 0.14, r), r, r, INK, 16)
            sets.stick((dx, dy - 0.16, r), (dx, dy + 0.16, r), r * 0.45, r * 0.45, YELLOW, 10)


def add_pig(sets, x, y, turn=0.0):
    pink, dark = (0.95, 0.6, 0.65, 1), (0.8, 0.42, 0.5, 1)
    spin = Matrix.Rotation(turn, 4, "Z")
    at = lambda dx, dy, dz: V((x, y, 0)) + spin @ V((dx, dy, dz))
    deg = math.degrees(turn)
    sets.ball(at(0, 0, 0.42), (0.5, 0.32, 0.3), pink, rotation=(0, 0, deg))
    sets.ball(at(0.5, 0, 0.5), (0.24, 0.22, 0.22), pink)
    sets.stick(at(0.66, 0, 0.48), at(0.8, 0, 0.47), 0.09, 0.08, dark, 8)
    for dy in (-0.14, 0.14):
        sets.ball(at(0.46, dy, 0.72), (0.06, 0.04, 0.09), dark)
        sets.ball(at(0.66, dy * 0.6, 0.57), (0.02, 0.02, 0.025), INK)
        for dx in (-0.28, 0.28):
            sets.stick(at(dx, dy, 0.3), at(dx, dy, 0), 0.06, 0.05, pink, 6)
    sets.stick(at(-0.5, 0, 0.5), at(-0.62, 0.05, 0.62), 0.025, 0.015, dark, 5)


def shot_chase_doors(shot):
    """In one door, out another. Everyone takes a different route - and three of
    them come out of the same door at once."""
    doors = (-10, -5, 0, 5, 10)

    def build(sets):
        add_shed(sets, (0, 9), (30, 8, 5.2))
        for x in doors:
            sets.box((x, 4.97, 1.35), (1.7, 0.1, 2.7), (0.02, 0.03, 0.05, 1))
            for dx in (-0.92, 0.92):
                sets.box((x + dx, 4.94, 1.35), (0.14, 0.1, 2.8), fs.WHITE)
            sets.box((x, 4.94, 2.78), (1.98, 0.1, 0.14), fs.WHITE)
        for x in (-13.5, 13.2):
            add_crate_stack(sets, x, 3.2, 2)
        for x in (-7.5, 2.5, 7.4):
            sets.stick((x, 4.4, 0), (x, 4.4, 1.1), 0.4, 0.4, RUST, 12)

    chase_set(build, lamps=((-12, -5), (12, -5)))
    white = fs.flat_material("Sign_White", fs.WHITE)
    for i, x in enumerate(doors):
        fs.add_text(str(i + 1), (x, 4.9, 3.4), 0.6, white)
        add_lamp((x, 4.2, 4.0), 250, (1.0, 0.8, 0.5))
    glow_set(lambda s: [s.ball((x, 4.8, 4.2), (0.16, 0.12, 0.16), PAPER) for x in doors],
             "DoorLamps", (1.0, 0.8, 0.4, 1), 4.0)
    d, inside, front, pile = doors, 6.6, 2.2, 12.4
    dog_path = Path([(0, -17, 0.5), (1.5, d[0], front), (2.0, d[0], inside), (3.4, d[3], inside),
                     (3.9, d[3], front), (5.0, d[2], 1.0), (5.6, d[2], inside), (7.2, d[1], inside),
                     (7.7, d[1], front), (9.0, d[4], 1.2), (9.6, d[4], inside), (12.9, d[4], inside),
                     (13.5, d[4], front), (16, d[4] + 6, 0.5)])
    routes = [
        [(0, -21, 0.5), (2.5, d[0], front), (3.0, d[0], inside), (4.4, d[3], inside), (4.9, d[3], front),
         (6.0, d[2], 1.0), (6.6, d[2], inside), (pile - 0.8, d[2] - 0.6, inside)],
        [(0, -24, -0.5), (3.2, d[1], front), (3.7, d[1], inside), (5.4, d[4], inside), (5.9, d[4], front),
         (7.0, d[3], 1.5), (7.6, d[3], inside), (pile - 0.8, d[2], inside)],
        [(0, -27, 0.8), (4.0, d[2], front), (4.5, d[2], inside), (6.2, d[0], inside), (6.7, d[0], front),
         (8.0, d[1], 1.4), (8.6, d[1], inside), (pile - 0.8, d[2] + 0.6, inside)],
    ]
    dog, farmers = chase_cast()
    shot.actor(dog, turkey_actor(dog_path, worry=lambda t: 0.9 - 1.2 * ramp(t, 12.5, 13.5),
                                 glance=lambda t: -1.0, look=lambda t: -1.2 * pulse(t, 13.6, 15.5)))
    shot.dust(dog_path)
    paths = [dog_path]
    for i, (farmer, route) in enumerate(zip(farmers, routes)):
        x = route[-1][1]
        path = Path(route + [(pile - 0.3, x, front - 0.4), (pile + 0.3, x * 2.2, 0.3 - 0.4 * i), (16, x * 2.2, 0.3 - 0.4 * i)])
        paths.append(path)
        shot.actor(farmer, farmer_actor(path, extra=tumble(pile + 0.05 * i)))
        shot.dust(path)
    for x in doors:                                  # every door opens for whoever comes through
        add_door(shot, (x - 0.85, 4.9, 0), 1.7, 2.7, 0.0, -1.4, near_times(paths, (x, 4.6, 0), 1.45))
    shot.poof((d[2], 1.6, 0.8), pile, count=12, size=0.8, reach=2.4)
    alarm(shot, [(-12, -5, 7.3), (12, -5, 7.3)], 0.0)
    shot.camera((0, -13.5, 3.2), (0, 4, 1.6), lens=28)
    shot.cut(0.0, 1.7, off(dog_path, 3.0, -2.0, 0.5), off(dog_path, 0, 0, 0.5), lens=30)
    shot.cut(4.7, 6.0, (2.8, -1.4, 0.9), (d[2], 4.5, 1.1), lens=35)
    shot.cut(8.7, 10.0, (7.2, -2.0, 0.9), (d[4], 4.5, 1.2), lens=35)
    shot.cut(pile - 0.6, pile + 1.4, (4.2, -4.2, 1.1), (d[2], 2.0, 0.9), lens=32)
    shot.cut(pile + 1.4, 16.1, off(dog_path, 3.2, -2.6, 0.5), off(dog_path, 0, 0, 0.55), lens=35)


def shot_chase_tractor(shot):
    """Dog hops onto a parked tractor and takes it. One farmer gets a ride he did not want."""
    start, crash = 2.4, 13.4

    def build(sets):
        sets.box((30, 0, 0.02), (140, 5, 0.03), fs.DIRT)
        fs.add_fence(sets, (-40, 3.4, 0), (95, 3.4, 0))
        fs.add_fence(sets, (-40, -3.4, 0), (95, -3.4, 0))
        rng = random.Random(8)
        for i in range(24):
            fs.add_tree(sets, -38 + 5.5 * i + rng.uniform(-1, 1), 7 + rng.uniform(0, 5), rng.uniform(3.5, 6))
        for dx, dy, dz in ((0, 0, 0), (1.2, 0.5, 0), (0.6, -0.6, 0), (0.6, 0.1, 0.9), (-1.0, 0.3, 0)):
            add_bale(sets, 53.5 + dx, dy, 0.3 * dx, dz)

    chase_set(build, ground=fs.GRASS, lamps=((-20, -8), (15, -8), (45, -8)))
    body = fs.Set()
    add_tractor(body)
    tractor = body.build("Tractor")
    shot.outlined.objects.link(tractor)

    def tractor_at(t):
        going = min(max(t - start, 0.0), crash - start)
        return V((-22 + 6.6 * going, 0, 0.06 * abs(math.sin(9 * t)) * (start < t < crash)))

    for frame, t in shot.frames():
        tractor.location = tractor_at(t)
        tractor.rotation_euler = (0.03 * math.sin(11 * t) * (start < t < crash), 0.05 * ramp(t, crash, crash + 0.2), 0)
        tractor.keyframe_insert("location", frame=frame)
        tractor.keyframe_insert("rotation_euler", frame=frame)

    dog, farmers = chase_cast()
    seat = V((-22.75, 0, 0.88))
    run_up = Path([(0, -36, 0.3), (1.6, -24.6, 0.2), (1.7, -24.4, 0.2)])
    landing = Path([(crash + 0.9, 57.5, 0), (18, 80, 0.5)])

    def dog_extra(pose, t):
        if t < 1.6:                                      # sprinting up to it
            return pose
        if t < start:                                    # a flapping hop into the seat
            u = (t - 1.6) / (start - 1.6)
            pose = blend(pose, fs.flying(t * 2), 0.8)
            pose["at"] = run_up.at(1.6).lerp(seat, u) + V((0, 0, 1.5 * math.sin(math.pi * u)))
        elif t < crash:                                  # at the wheel
            turkey_present(pose, 1.0)
            add_turn(pose, "Neck1", pitch=0.15 * math.sin(9 * t))
            pose["at"] = tractor_at(t) + V((-0.75, 0, 0.88))
        elif t < crash + 0.9:                            # thrown over the hay
            u = (t - crash) / 0.9
            pose = blend(pose, fs.flying(t * 2), 1.0)
            x = tractor_at(t).x - 0.75
            pose["at"] = V((x + (57.5 - x) * u, 0, 0.9 + 2.4 * math.sin(math.pi * u) - 0.9 * u))
        else:
            turkey_gait(pose, 3.4 * t, 1.0, run=1.0, t=t)
            pose["at"] = landing.at(t)
        pose["heading"] = 0.0
        return pose

    shot.actor(dog, turkey_actor(run_up, extra=dog_extra, glance=lambda t: 1.0,
                                 worry=lambda t: -0.6 * pulse(t, start, crash - 1.5) + 1.0 * ramp(t, crash - 1.5, crash - 0.5),
                                 lids=lambda t: -0.5 * pulse(t, crash - 1.2, crash + 0.9)))
    grab_at = start + 2.6

    def dragged(pose, t):                                # farmer #2 catches the back of it
        hold = pulse(t, grab_at, crash, 0.3)
        pose = blend(pose, dict(F_FALLEN, UpperArm_L=(2.9, 0, -1.3), UpperArm_R=(2.9, 0, 1.3)), hold)
        if t > grab_at:
            pose["at"] = tractor_at(min(t, crash)) + V((-2.9, 0, 0))
            pose["heading"] = 0.0
        return pose

    grab = Path([(0, -44, 0), (grab_at, tractor_at(grab_at).x - 2.9, 0), (18, tractor_at(crash).x - 2.9, 0)])
    shot.actor(farmers[1], farmer_actor(grab, extra=dragged))
    for i, farmer in zip((0, 2), (farmers[0], farmers[2])):
        path = Path([(0, -46 - 2 * i, 1.2 - 1.2 * i), (crash + 2.5 + 0.5 * i, 44 - 3 * i, 1.0 - i), (18, 56, 1 - i)])
        shot.actor(farmer, farmer_actor(path))
        shot.dust(path)
    shot.dust(run_up)
    shot.poof(V((-21.1, 0.3, 2.7)), start, count=7, size=0.45, reach=1.0, colour=INK)       # engine fires
    shot.smoke(lambda t: tractor_at(t) + V((0.9, 0.3, 2.6)), start=start, end=crash, puffs=8, life=1.3,
               rise=1.4, size=0.45, drift=(-2.5, 0, 0), colour=INK)                         # exhaust
    for dy in (-0.75, 0.75):                                                                # wheel dust
        shot.smoke(lambda t, dy=dy: tractor_at(t) + V((-0.75, dy, 0.1)), start=start, end=crash, puffs=4,
                   life=0.6, rise=0.35, size=0.3, drift=(-1.2, dy, 0), colour=DUST)
    shot.poof((53.5, 0, 0.8), crash, count=14, size=0.8, reach=3.0, colour=fs.STRAW)
    alarm(shot, [(-20, -8, 7.3), (15, -8, 7.3), (45, -8, 7.3)], 0.0)
    shot.camera(off(tractor_at, 2.5, -9.5, 2.3), off(tractor_at, 0.5, 0, 1.3), lens=32)
    shot.cut(0.0, 1.5, (-19.0, -4.5, 1.2), off(run_up, 0, 0, 0.6), lens=30)
    shot.cut(1.5, start + 0.8, (-19.6, -3.0, 1.7), (-22.6, 0, 1.6), lens=35)                # the hop
    shot.cut(start + 2.8, start + 5.2, off(tractor_at, 4.2, -1.4, 2.1), off(tractor_at, -0.7, 0, 1.6), lens=35)
    shot.cut(start + 5.6, start + 8.0, off(tractor_at, -3.4, -3.2, 0.6), off(tractor_at, -2.9, 0, 0.4), lens=35)
    shot.cut(crash - 0.8, crash + 2.2, (58, -8.5, 2.4), (54, 0, 1.2), lens=32)
    shot.cut(crash + 2.2, 18.1, off(landing, 3.5, -2.5, 0.5), off(landing, 0, 0, 0.5), lens=30)


def shot_chase_hay(shot):
    """Dog hides under a hay bale. A farmer sits down on exactly the wrong one."""
    def build(sets):
        rng = random.Random(21)
        for i in range(16):
            x, y = rng.uniform(-13, 13), rng.uniform(1.8, 7.5)
            add_bale(sets, x, y, rng.uniform(-0.5, 0.5))
            if i % 4 == 0:
                add_bale(sets, x + 0.2, y + 0.1, rng.uniform(-0.5, 0.5), 0.9)
        add_shed(sets, (0, 14), (34, 8, 5), fs.BARN_RED, fs.ROOF)
        fs.add_fence(sets, (-18, -6.5, 0), (18, -6.5, 0))
        sets.stick((11, 0.5, 0), (11.8, 1.5, 1.9), 0.03, 0.03, PLANK, 5)        # pitchfork

    chase_set(build, ground=fs.DIRT)
    bolt = 11.0
    dog_path = Path([(0, -4, -1), (3.0, -4, -1), (3.8, -2.8, -1), (5.6, -2.8, -1), (6.5, -1.2, -1),
                     (8.0, -1.2, -1), (bolt, -1.2, -1), (bolt + 4.0, 22, -2.5), (18, 40, -2.5)], facing=0.0)
    cover = fs.Set()
    add_bale(cover, 0, 0, z=0.14, size=(1.9, 1.5, 1.45))
    bale = cover.build("WalkingBale")
    shot.outlined.objects.link(bale)
    for frame, t in shot.frames():
        bale.location = dog_path.at(t) + V((0, 0, 0.03 * abs(math.sin(9 * dog_path.distance(t)))))
        bale.rotation_euler = (0, 0, dog_path.heading(t))
        bale.keyframe_insert("location", frame=frame)
        bale.keyframe_insert("rotation_euler", frame=frame)

    dog, farmers = chase_cast()
    shot.actor(dog, turkey_actor(dog_path, tiptoe=True, crouch=lambda t: 0.85))
    # The farmers arrive, look everywhere but at the bale, and #2 takes a seat.
    looking = lambda i: (lambda t: 1.4 * math.sin(1.7 * t + 2.1 * i) * pulse(t, 2.6, bolt - 0.2))
    spots = [(-7.5, -2.6), (0.6, -3.4), (5.5, -3.6)]
    sit_at = 9.2
    for i, farmer in enumerate(farmers):
        x, y = spots[i]
        if i == 1:
            path = Path([(0, -22, -2), (2.4, x, y), (8.0, x, y), (sit_at, -1.2, -1.75), (18, -1.2, -1.75)],
                        facing=0.0)

            def rider(pose, t):
                seated = ramp(t, sit_at, sit_at + 0.5)
                pose = blend(pose, dict(fs.SIT, lift=0.78, UpperArm_L=(0, 0, -0.4 + 0.5 * math.sin(14 * t)),
                                        UpperArm_R=(0, 0, 0.4 - 0.5 * math.sin(14 * t + 1))), seated)
                if t > sit_at + 0.3:
                    pose["at"] = dog_path.at(t) + V((0, -0.05, 0))
                    pose["heading"] = -math.pi / 2 + (dog_path.heading(t)) * ramp(t, bolt, bolt + 0.4)
                return pose

            shot.actor(farmer, farmer_actor(path, look=looking(i), extra=rider))
        else:
            path = Path([(0, -22 - 2 * i, -3 + i), (2.2 + 0.4 * i, x, y), (bolt + 0.6, x, y),
                         (bolt + 5.0 + 0.4 * i, 20, -2.5 - 0.5 * i), (18, 34, -2.5)], facing=0.0)
            shot.actor(farmer, farmer_actor(path, look=looking(i)))
            shot.dust(path)
    shot.dust(dog_path)
    alarm(shot, [(-8, -6, 7.3), (8, -6, 7.3)], 0.0)
    shot.camera((0, -11, 3.0), (0.5, 0, 0.9), lens=30)
    shot.cut(3.0, 4.6, off(dog_path, 2.6, -4.4, 0.5), off(dog_path, 0, 0, 0.55), lens=40)
    shot.cut(5.8, 8.0, (-1.5, -6.0, 1.5), (0.6, -3.4, 1.55), lens=45)
    shot.cut(sit_at, bolt, (1.6, -4.2, 1.2), (-1.2, -1.2, 1.2), lens=45)
    shot.cut(bolt, 18.1, off(dog_path, 4.0, -3.0, 1.0), off(dog_path, 0, 0, 1.2), lens=30)


def shot_chase_mud(shot):
    """The pig pen. Dog takes the stepping stones. The farmers do not."""
    stones = [(-4.5, 0.4), (-2.6, -0.4), (-0.6, 0.4), (1.4, -0.4), (3.4, 0.4)]
    mud = (0.20, 0.12, 0.06, 1)

    def build(sets):
        sets.stick((0, 0, 0.02), (0, 0, 0.05), 6.5, 6.5, mud, 40)
        for x, y in stones:
            sets.stick((x, y, 0.03), (x, y, 0.2), 0.45, 0.38, CONCRETE_GREY, 10)
        for i in range(24):                                        # pen fence
            a0, a1 = 2 * math.pi * i / 24, 2 * math.pi * (i + 1) / 24
            if abs(math.sin(a0)) < 0.35:
                continue                                           # gates left and right
            p0 = V((7.2 * math.cos(a0), 7.2 * math.sin(a0), 0))
            p1 = V((7.2 * math.cos(a1), 7.2 * math.sin(a1), 0))
            sets.stick(p0, p0 + V((0, 0, 1.0)), 0.06, 0.05, PLANK, 6)
            for z in (0.4, 0.8):
                sets.stick(p0 + V((0, 0, z)), p1 + V((0, 0, z)), 0.03, 0.03, PLANK, 5)
        add_pig(sets, 1.8, 3.2, -1.9)
        add_pig(sets, -2.4, 3.8, -0.9)
        add_pig(sets, -0.5, -4.2, 1.2)
        add_pig(sets, 3.9, -3.2, 2.4)
        sets.box((-4.2, 5.2, 0.25), (2.4, 0.6, 0.5), PLANK, 0.5)                # trough
        add_shed(sets, (0, 13), (10, 6, 3.2), PLANK, RUST)                      # sty

    chase_set(build, ground=fs.GRASS, lamps=((-9, -7), (9, -7)))
    hop = 0.55
    points = [(0, -14, 0.4), (1.6, -6.6, 0.4)]
    for i, (x, y) in enumerate(stones):
        points.append((1.6 + hop * (i + 1), x, y, 0.2))
    points += [(1.6 + hop * 6.4, 6.8, 0.2), (8.0, 9.0, -1.0), (9.0, 9.0, -1.0), (14, 9.0, -1.0)]
    dog_path = Path(points)

    def hops(pose, t):
        k = (t - 1.6) / hop
        if 0 < k < 6.4:
            pose = blend(pose, fs.flying(t * 2.2), 0.6)
            pose["at"] = dog_path.at(t) + V((0, 0, 0.75 * abs(math.sin(math.pi * k))))
        pose["heading"] = dog_path.heading(t) + math.pi * ramp(t, 8.2, 8.9)   # turns to watch
        return pose

    dog, farmers = chase_cast()
    shot.actor(dog, turkey_actor(dog_path, extra=hops, worry=lambda t: 0.8 - 1.5 * ramp(t, 8.5, 9.5)))
    for i, farmer in enumerate(farmers):
        slip = 3.6 + 0.9 * i
        stop = (-1.6 + 2.2 * i, 0.5 * (i - 1))
        path = Path([(0, -17 - 3 * i, 0.3 * i), (slip, -5.6, 0.3 * (i - 1)), (slip + 1.4, *stop), (14, *stop)])
        shot.actor(farmer, farmer_actor(path, extra=tumble(slip, 0.25)))
        shot.dust(path)
        shot.poof((-5.2, 0.3 * (i - 1), 0.3), slip, count=8, size=0.5, reach=1.5, colour=mud)
        shot.poof((stop[0], stop[1], 0.3), slip + 1.3, count=10, size=0.6, reach=1.8, colour=mud)
    alarm(shot, [(-9, -7, 7.3), (9, -7, 7.3)], 0.0)
    shot.camera((0.5, -10.5, 3.2), (0.3, 0, 0.5), lens=30)
    shot.cut(1.2, 3.4, off(dog_path, 2.4, -2.6, 0.4), off(dog_path, 0, 0, 0.6), lens=32)
    shot.cut(4.4, 6.6, (2.5, -3.6, 0.5), (-1.5, 0, 0.4), lens=32)
    shot.cut(8.3, 10.3, (0.4, 0.4, 0.45), (1.8, 3.2, 0.42), lens=50)               # unimpressed pig
    shot.cut(10.3, 14.1, (6.6, -3.2, 0.7), (9.0, -1.0, 0.65), lens=50)


CONCRETE_GREY = (0.45, 0.45, 0.45, 1.0)


def shot_chase_barrels(shot):
    """Dog sets the barrels rolling, and the chase briefly goes the other way."""
    release = 4.0

    def build(sets):
        add_shed(sets, (4, 10), (34, 8, 5.5))
        for x in (-10, -2, 6, 14):
            sets.box((x, 5.97, 1.6), (3.0, 0.1, 3.2), METAL_DARK)                 # dock doors
        sets.box((4, 4.2, 0.4), (34, 3.6, 0.8), CONCRETE_GREY)                    # loading dock
        for x in (-11, -9.6, 15.5):
            add_crate_stack(sets, x, 3.6, 2 + (x > 0))
        for x, y in ((13.5, -1.6), (14.4, 1.4), (15.2, -0.2)):
            for k in range(3):
                sets.box((x, y, 0.08 + 0.16 * k), (1.2, 1.0, 0.1), PLANK, 0.05 * k)
        sets.stick((12.2, -1.2, 0), (12.2, -1.2, 1.4), 0.05, 0.05, PLANK, 6)      # chocks post
        sets.stick((12.2, 1.2, 0), (12.2, 1.2, 1.4), 0.05, 0.05, PLANK, 6)

    chase_set(build, lamps=((-10, -7), (10, -7)))
    barrels = []
    for i in range(7):
        drum = fs.Set()
        drum.stick((0, -0.6, 0), (0, 0.6, 0), 0.5, 0.5, RUST if i % 2 else METAL, 16)
        for y in (-0.35, 0.35):
            drum.stick((0, y - 0.03, 0), (0, y + 0.03, 0), 0.53, 0.53, METAL_DARK, 16)
        drum.stick((0.25, -0.61, 0.2), (0.25, 0.61, 0.2), 0.06, 0.06, INK, 6)     # so the roll shows
        barrels.append(drum.build(f"Barrel{i}"))
        shot.outlined.objects.link(barrels[-1])
    home = [(9.6 + 1.02 * (i % 3) + 0.5 * (i // 3), -1.0 + 1.3 * ((i * 2) % 3) - 0.3 * (i // 3),
             0.5 + 0.87 * (i // 3)) for i in range(7)]
    speed = 5.2

    def barrel_x(i, t):
        return home[i][0] - speed * max(0.0, t - release - 0.18 * i)

    for i, drum in enumerate(barrels):
        for frame, t in shot.frames():
            gone = max(0.0, t - release - 0.18 * i)
            drop = min(1.0, gone / 0.5)
            drum.location = (barrel_x(i, t), home[i][1], 0.5 + (home[i][2] - 0.5) * (1 - drop)
                             + 0.12 * abs(math.sin(5 * gone)) * (gone > 0))
            drum.rotation_euler = (0, -speed * gone / 0.5, 0)
            drum.keyframe_insert("location", frame=frame)
            drum.keyframe_insert("rotation_euler", frame=frame)

    dog_path = Path([(0, -4, -3.5), (2.6, 13.0, -0.2), (release + 6.0, 13.0, -0.2),
                     (release + 9.0, 10.5, -3.0), (16, 22, -4.5)])

    def peck(pose, t):
        add_turn(pose, "Neck1", pitch=-0.6 * pulse(t, release - 0.5, release + 0.1, 0.15))
        pose["heading"] = dog_path.heading(t) + (math.pi - dog_path.heading(t)) * pulse(t, 2.8, release + 6.0, 0.4)
        return pose

    dog, farmers = chase_cast()
    shot.actor(dog, turkey_actor(dog_path, extra=peck, worry=lambda t: 0.8 - 1.6 * ramp(t, release, release + 1),
                                 glance=lambda t: 1.0))
    for i, farmer in enumerate(farmers):
        y = -1.2 + 1.2 * i
        turn = release + 0.5 + 0.2 * i
        path = Path([(0, -14 - 3 * i, y), (turn, 3.0 - 2.5 * i, y), (turn + 0.25, 3.0 - 2.5 * i, y),
                     (16, 3.0 - 2.5 * i - 5.6 * (16 - turn), y)])
        fall = tumble(turn + 2.2) if i == 2 else None                              # the slowest is bowled over
        shot.actor(farmer, farmer_actor(path, extra=fall))
        shot.dust(path)
    shot.poof((10.5, 0, 0.6), release, count=10, size=0.6, reach=1.8)
    shot.smoke(lambda t: V((barrel_x(0, t), 0, 0.1)), start=release, puffs=6, life=0.8, rise=0.5,
               size=0.45, drift=(1.0, 0, 0), colour=DUST)
    alarm(shot, [(-10, -7, 7.3), (10, -7, 7.3)], 0.0)
    shot.camera((2, -12, 3.2), (3, 0.5, 1.0), lens=28)
    shot.cut(2.4, release + 0.3, (15.2, -3.0, 0.8), (12.6, -0.2, 0.75), lens=45)
    shot.cut(release + 0.3, release + 2.2, (-3.5, -0.6, 1.5), (3.0, 0, 1.5), lens=40)
    shot.cut(release + 2.2, release + 6.0, lambda t: V((barrel_x(0, t) - 7.0, -1.8, 0.7)),
             lambda t: V((barrel_x(0, t) - 1.5, 0, 0.9)), lens=28)
    shot.cut(release + 6.0, 16.1, off(dog_path, 2.4, -2.6, 0.5), off(dog_path, 0, 0, 0.6), lens=45)


def shot_chase_roof(shot):
    """Along the roof ridge, and off the end into a hay cart."""
    ridge_y, ridge_z, end_x = 6.0, 6.64, 17.5
    cart = V((21.8, 6.0, 0))

    def build(sets):
        add_shed(sets, (0, ridge_y), (36, 8, 5.0))
        for x in range(-15, 16, 5):
            sets.box((x, 1.97, 3.0), (1.6, 0.06, 1.2), (0.05, 0.07, 0.12, 1))     # windows
        for x in (-19.2, -18.6):                                                   # ladder
            sets.stick((x, 1.0, 0), (x, 2.0, 5.2), 0.05, 0.05, PLANK, 5)
        for k in range(10):
            y = 1.0 + (0.5 * k + 0.4) / 5.2
            sets.stick((-19.2, y, 0.5 * k + 0.4), (-18.6, y, 0.5 * k + 0.4), 0.035, 0.035, PLANK, 5)
        sets.box(cart + V((0, 0, 0.75)), (3.4, 2.0, 0.2), PLANK)                  # hay cart
        for dx in (-1.2, 1.2):
            for dy in (-1.05, 1.05):
                sets.stick(cart + V((dx, dy - 0.08, 0.55)), cart + V((dx, dy + 0.08, 0.55)), 0.55, 0.55, PLANK, 14)
        for dx, dy, dz in ((-0.8, 0, 0), (0.6, 0.2, 0), (-0.1, -0.2, 0.85), (0.9, -0.3, 0.8)):
            add_bale(sets, cart.x + dx, cart.y + dy, 0.2 * dx, 0.85 + dz)
        sets.stick((2, ridge_y - 1.6, 5.6), (2, ridge_y - 1.6, 7.6), 0.3, 0.25, RUST, 10)   # chimney
        sets.stick((-9, ridge_y + 1.2, 5.9), (-9, ridge_y + 1.2, 7.0), 0.5, 0.5, METAL_DARK, 10)

    chase_set(build, lamps=((-12, -6), (12, -6)))
    jump = 8.4
    dog_path = Path([(0, -17.5, ridge_y, ridge_z), (jump, end_x, ridge_y, ridge_z),
                     (jump + 1.0, cart.x, cart.y, 2.6), (jump + 1.6, cart.x + 3.2, cart.y - 1.0, 0),
                     (16, 40, 0, 0)])

    def leap(pose, t):
        u = (t - jump)
        if 0 < u < 1.0:
            pose = blend(pose, fs.flying(t * 2), 1.0)
            pose["at"] = dog_path.at(t) + V((0, 0, 1.6 * math.sin(math.pi * u)))
        return pose

    dog, farmers = chase_cast()
    shot.actor(dog, turkey_actor(dog_path, extra=leap, worry=lambda t: 0.9))
    # Farmer #1 follows him up there, runs out of roof, and wobbles.
    edge = jump + 1.2
    top = Path([(0, -21, ridge_y, ridge_z), (edge, end_x - 0.4, ridge_y, ridge_z), (16, end_x - 0.4, ridge_y, ridge_z)])

    def wobble(pose, t):
        w = math.sin(11 * t) * pulse(t, edge, edge + 3.2, 0.2)
        pose = blend(pose, dict(pose, UpperArm_L=(0, 0, -0.2 + 0.7 * w), UpperArm_R=(0, 0, 0.2 + 0.7 * w),
                                Hips=(-0.25 - 0.2 * w, 0, 0), Net=(0, 0, -0.3)), pulse(t, edge, edge + 3.2, 0.2))
        fall = max(0.0, t - (edge + 3.2))
        pose = blend(pose, F_FALLEN, ramp(t, edge + 3.2, edge + 3.6))
        pose["at"] = top.at(t) + V((1.6 * min(fall, 1.0), 0, -min(13 * fall * fall, ridge_z - 0.2)))
        return pose

    shot.actor(farmers[0], farmer_actor(top, extra=wobble))
    for i, farmer in zip((1, 2), farmers[1:]):                                    # ...onto the other two
        path = Path([(0, -24 - 2 * i, 0.6 - 1.2 * (i - 1)), (edge + 2.4, end_x + 0.6 + 0.9 * (i - 1), ridge_y - 0.5 + 0.9 * (i - 1)),
                     (16, end_x + 0.6 + 0.9 * (i - 1), ridge_y - 0.5 + 0.9 * (i - 1))])
        shot.actor(farmer, farmer_actor(path, look=lambda t: 0.6, extra=tumble(edge + 3.75)))
        shot.dust(path)
    shot.poof(cart + V((0, 0, 2.0)), jump + 1.0, count=12, size=0.7, reach=2.2, colour=fs.STRAW)
    shot.poof((end_x + 1.2, ridge_y, 0.5), edge + 3.75, count=12, size=0.8, reach=2.4)
    shot.smoke((2, ridge_y - 1.6, 7.6), puffs=7, life=3.5, rise=4.0, size=0.8)
    alarm(shot, [(-12, -6, 7.3), (12, -6, 7.3)], 0.0)
    shot.camera((2, -14, 7.5), (2, ridge_y, 5.8), lens=30)
    add_lamp((end_x + 2, 0.5, 10.5), 1500, (1.0, 0.9, 0.7))
    add_lamp((end_x + 4, 1.5, 3.5), 350, (1.0, 0.9, 0.7))
    shot.cut(1.5, 4.5, off(dog_path, 4.0, -5.5, 0.8), off(dog_path, 0, 0, 0.5), lens=35)
    shot.cut(6.6, jump, off(dog_path, 5.5, -1.0, 0.6), off(dog_path, 0, 0, 0.5), lens=30)
    shot.cut(jump, jump + 1.8, (25.5, -3.5, 3.0), (20, ridge_y, 3.6), lens=30)
    shot.cut(edge + 0.4, edge + 3.2, (19.5, 2.8, 4.6), (end_x - 0.4, ridge_y, ridge_z + 1.3), lens=45)
    shot.cut(edge + 3.2, 16.1, (24, -1.0, 1.8), (end_x + 1.0, ridge_y, 1.5), lens=32)




def shot_security_hq(shot):
    """The security office: a wall of screens, three guards, and nobody watching."""
    sets = fs.Set()
    sets.box((0, 0, -0.05), (60, 40, 0.1), (0.05, 0.05, 0.06, 1))
    sets.box((0, 0.5, 0.01), (18, 9, 0.02), TILE)
    sets.box((0, 5.15, 2.2), (18.6, 0.3, 4.4), WALL)
    for x in (-9.15, 9.15):
        sets.box((x, 0.5, 2.2), (0.3, 9, 4.4), WALL)
    sets.box((9.0, -1.5, 1.25), (0.08, 1.9, 2.5), (0.02, 0.03, 0.05, 1))            # doorway
    sets.box((0, 2.7, 0.8), (9.5, 1.0, 0.06), METAL)                               # long desk
    for x in (-4.5, 0, 4.5):
        sets.stick((x, 2.7, 0), (x, 2.7, 0.78), 0.05, 0.05, METAL_DARK, 6)
    for x in (-3, 0, 3):                                                           # chairs, keyboards, mugs
        sets.box((x, 1.2, 0.45), (0.7, 0.7, 0.1), INK)
        sets.box((x, 0.85, 0.9), (0.7, 0.08, 0.8), INK)
        sets.box((x, 2.5, 0.85), (0.8, 0.3, 0.03), METAL_DARK)
        sets.stick((x + 0.7, 2.6, 0.83), (x + 0.7, 2.6, 1.0), 0.07, 0.07, fs.WHITE, 8)
    sets.box((1.5, 2.9, 0.88), (0.7, 0.5, 0.08), (0.95, 0.6, 0.7, 1))              # doughnut box
    for k in range(4):                                                             # lockers
        sets.box((-8.6, 3.6 - 1.0 * k, 1.1), (0.7, 0.95, 2.2), METAL_DARK if k % 2 else METAL)
    sets.box((6.5, 4.7, 0.6), (1.2, 0.6, 1.2), METAL)                              # water cooler
    sets.stick((6.5, 4.7, 1.2), (6.5, 4.7, 1.9), 0.3, 0.3, SCREEN_BLUE, 12)
    sets.build("HQSet")
    grid = [(-3.6 + 2.4 * i, 1.75 + 1.0 * j) for i in range(4) for j in range(3)]
    glow_set(lambda s: [s.box((x, 4.95, z), (2.1, 0.05, 0.85), PAPER) for x, z in grid if (x, z) != grid[7]],
             "Monitors", (0.1, 0.35, 0.8, 1), 1.2)
    alert = 1.4
    red = glow_set(lambda s: s.box((grid[7][0], 4.94, grid[7][1]), (2.1, 0.05, 0.85), PAPER),
                   "AlertMonitor", (1.0, 0.1, 0.05, 1), 4.0)
    fs.add_text("TURKEY", (grid[7][0], 4.9, grid[7][1] + 0.12), 0.34, fs.flat_material("Sign_White", fs.WHITE))
    fs.add_text("OUT", (grid[7][0], 4.9, grid[7][1] - 0.22), 0.34, fs.flat_material("Sign_White", fs.WHITE))
    fs.add_text("SECURITY", (0, 4.95, 4.1), 0.45, fs.flat_material("Sign_White", fs.WHITE))
    add_lamp((0, 0, 3.9), 900, (0.7, 0.8, 1.0))
    alarm(shot, [(8.6, 4.6, 3.9), (-8.6, 4.6, 3.9)], alert)
    paths = []
    for i, guard in enumerate(make_guards(3)):
        x, leave = -3 + 3 * i, alert + 1.1 + 0.55 * i
        path = Path([(0, x, 1.9), (leave, x, 1.9), (leave + 0.5, x + 0.8, 0.2), (leave + 1.6 + 0.2 * i, 8.2, -1.5),
                     (10, 16, -1.5)], facing=math.pi / 2)
        paths.append(path)

        def act(pose, t, i=i, leave=leave):
            doze = dict(pose, Head=(0.5, 0, 0.2) if i == 1 else (-0.55, 0, 0.15), Spine=(-0.12, 0, 0))
            pose = blend(pose, doze, 1 - ramp(t, alert, alert + 0.12))
            jolt = pulse(t, alert, leave, 0.12)
            pose = blend(pose, dict(pose, Spine=(0.25, 0, 0), UpperArm_L=(0, 0, -0.4), UpperArm_R=(0, 0, 0.4)), jolt)
            if i == 2:                                  # the last one out trips over his chair
                pose = blend(pose, F_FALLEN, pulse(t, leave + 0.45, leave + 2.2, 0.25))
            return pose

        shot.actor(guard, farmer_actor(path, extra=act))
        shot.snores((x, 1.9, 0.9), until=alert, seed=0.3 * i)
    add_door(shot, (8.95, -2.45, 0), 1.9, 2.5, math.pi / 2, 1.3, near_times(paths, (8.6, -1.5, 0), 2.0),
             colour=METAL_DARK)
    shot.camera((-1.0, -8.0, 2.7), (0.5, 1.6, 1.3), lens=26)
    shot.cut(0.0, alert, (-1.4, 4.3, 1.5), (-3.0, 1.9, 1.6), lens=40)
    shot.cut(alert, alert + 1.0, (0, -0.5, 2.2), (grid[7][0], 5, grid[7][1]), lens=40)
    shot.cut(alert + 2.4, 8.1, (2.6, -3.0, 1.5), (8.4, -1.4, 1.1), lens=28)


SCREEN_BLUE = (0.25, 0.55, 0.95, 1.0)
AERIAL = [(0, -100, -40), (5, -55, -40), (7, -55, -15), (11, -15, -15), (12.5, -15, 12), (18, 40, 12)]


def shot_aerial(shot):
    """From high above: the chase crossing a mega-farm that goes on to the horizon."""
    route = Path(AERIAL)
    legs = [(V((a[1], a[2], 0)), V((b[1], b[2], 0))) for a, b in zip(AERIAL, AERIAL[1:])]

    def on_road(x, y):
        point = V((x, y, 0))
        for a, b in legs:
            k = min(max((point - a).dot(b - a) / (b - a).length_squared, 0.0), 1.0)
            if (point - (a + (b - a) * k)).length < 13:
                return True
        return False

    sets = fs.Set()
    fs.add_ground(sets)
    sets.box((0, 0, 0.01), (480, 480, 0.02), YARD)
    for a, b in legs:                                              # service roads
        d = b - a
        sets.box((a + b) / 2 + V((0, 0, 0.03)), (d.length + 9, 9, 0.03), (0.27, 0.27, 0.29, 1),
                 math.atan2(d.y, d.x))
        for k in range(int(d.length / 6)):
            sets.box(a + d * ((k + 0.5) * 6 / d.length) + V((0, 0, 0.05)), (2.4, 0.25, 0.02), PAPER,
                     math.atan2(d.y, d.x))
    stacks = add_skyline(sets, seed=3, inner=6, outer=210, count=280, keep=lambda x, y: not on_road(x, y))
    sets.build("MegaFarm")
    night(2.4)
    dog = make_dog()
    shot.actor(dog, turkey_actor(route, worry=lambda t: 1.0))
    for i, chaser in enumerate(make_farmers() + make_guards(7)):
        path = route.after(0.55 + 0.2 * i, dx=0.4 * ((i * 7) % 5 - 2), dy=1.3 * (i % 3 - 1))
        shot.actor(chaser, farmer_actor(path))
        if i >= 3:
            give_flashlight(chaser)
    shot.smoke(route.at, puffs=10, life=1.5, rise=0.9, size=1.5, drift=(0, 0, 0), colour=DUST)
    for x, y, h in stacks[:7]:
        shot.smoke((x, y, h), puffs=6, life=6.0, rise=11.0, size=3.4, drift=(1.6, 0.5, 0))
    alarm(shot, [(x, y, h + 0.8) for x, y, h in stacks[:12]], 0.0)
    for k in range(3):                                             # searchlights hunting for him
        beam = add_lamp((0, 0, 0), 600000, (1.0, 0.95, 0.8), "SPOT")
        beam.data.spot_size = 0.2
        for frame, t in shot.frames():
            beam.location = route.at(t) + V((30 * math.cos(2.1 * k), 30 * math.sin(2.1 * k) + 10, 55))
            aim = route.at(t) + V((14 * math.sin(0.9 * t + 2.1 * k), 14 * math.cos(0.7 * t + 2.1 * k) + 4, 0))
            beam.rotation_euler = (aim - beam.location).to_track_quat("-Z", "Y").to_euler()
            beam.keyframe_insert("location", frame=frame)
            beam.keyframe_insert("rotation_euler", frame=frame)
    shot.camera(off(route, -8, -36, 44), off(route, 6, 3, 0), lens=30)


SHOTS = [  # (name, film seconds, builder, story window or None)
    # Scene 1: opening
    ("title", 6, shot_title, (0, 8)),
    ("farm_night", 16, shot_farm_night, (0, 20)),
    # Scene 2: the barn, and the plan (intercut with the flashback montage)
    ("barn_sleep", 20, shot_barn_sleep, (0, 25)),
    ("meet_dog", 15, shot_meet_dog, (1, 20)),
    ("the_map", 9, shot_the_map, (1.5, 14.5)),
    ("plan_1", 5, shot_map_plan, (0, 6.5)),
    ("flashback_walk", 8, shot_montage, (2.5, 10.6)),
    ("plan_2", 3, shot_map_plan, (6.5, 10.5)),
    ("flashback_bush", 9, shot_montage, (11.2, 20.0)),
    ("plan_3", 3, shot_map_plan, (10.5, 14.0)),
    ("flashback_fly", 8, shot_montage, (21.3, 29.6)),
    ("plan_4", 5, shot_map_plan, (14.0, 20.0)),
    ("wake_buddy", 20, shot_wake_buddy, (0, 25)),
    ("sneak", 18, shot_sneak, (0, 25)),
    # Scene 3: the yard
    ("corner", 16, shot_corner, (3.5, 30)),
    ("dash", 14, shot_dash, (0, 25)),
    ("discovered", 14, shot_discovered, None),
    ("security_hq", 8, shot_security_hq, None),
    ("barn_wakes", 10, shot_barn_wakes, None),
    ("assemble", 13, shot_assemble, None),
    # Scene 4: the chase montage - ten settings, seen from above in between
    ("aerial_1", 6, shot_aerial, (0, 6)),
    ("chase_silos", 16, shot_chase_yard, None),
    ("chase_doors", 16, shot_chase_doors, None),
    ("chase_conveyor", 22, shot_chase_shed, (0, 30)),
    ("chase_tractor", 18, shot_chase_tractor, None),
    ("aerial_2", 6, shot_aerial, (6, 12)),
    ("chase_crates", 22, shot_chase_crates, (0, 30)),
    ("chase_hay", 18, shot_chase_hay, None),
    ("chase_mud", 16, shot_chase_mud, (0, 14)),
    ("chase_barrels", 16, shot_chase_barrels, None),
    ("chase_roof", 16, shot_chase_roof, None),
    ("aerial_3", 6, shot_aerial, (12, 18)),
    ("chase_fence", 22, shot_chase_fence, (0, 30)),
    # Scene 5: the cornfield
    ("corn_hide", 18, shot_corn_hide, (0, 25)),
    ("trapdoor", 20, shot_trapdoor, (0, 25)),
    ("chute", 8, shot_chute, (0, 12)),
    # Scene 6: the base, and after
    ("base", 34, shot_base, (0, 35)),
    ("epilogue", 8, shot_epilogue, None),
    ("credits", 32, shot_credits, None),
]
assert sum(s[1] for s in SHOTS) == 540, "the film must add up to 9 minutes"


def shot_start(index):
    """Seconds into the film at which a shot begins."""
    return sum(shot[1] for shot in SHOTS[:index])


# ------------------------------------------------------------------- build --
def find_shot(which):
    for index, (name, *_) in enumerate(SHOTS):
        if str(which) == name or str(which) == str(index + 1):
            return index
    raise SystemExit(f'No shot "{which}". Use 1-{len(SHOTS)} or one of: '
                     + ", ".join(s[0] for s in SHOTS))


def clear_everything():
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj)
    for collection in list(bpy.data.collections):
        bpy.data.collections.remove(collection)
    for _ in range(3):
        bpy.data.orphans_purge()
    _cache.clear()
    fs._paint.clear()


def build_shot(which):
    index = find_shot(which)
    name, seconds, builder, window = SHOTS[index]
    clear_everything()
    scene = bpy.context.scene
    scene.name = f"{index + 1:02d}_{name}"
    scene.render.fps = FPS
    scene.render.resolution_x, scene.render.resolution_y = 1920, 1080
    for engine in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
        try:
            scene.render.engine = engine
            break
        except TypeError:
            pass
    shot = Shot(name, seconds, window)
    builder(shot)
    shot.finish()
    cartoon_look()
    scene.frame_start, scene.frame_end = 1, round(seconds * FPS)
    scene.frame_set(1)
    return index, name


def save_shot(folder, index, name):
    os.makedirs(folder, exist_ok=True)
    path = os.path.abspath(os.path.join(folder, f"{index + 1:02d}_{name}.blend"))
    scene = bpy.context.scene
    scene.render.filepath = RENDER_FOLDER + f"{index + 1:02d}_{name}/"
    scene.render.image_settings.file_format = "PNG"
    scene.sync_mode = "AUDIO_SYNC"             # drop frames rather than play in slow motion
    track = os.path.join(os.path.dirname(os.path.abspath(folder)), "audio", "soundtrack.wav")
    if os.path.isfile(track):
        editor = scene.sequence_editor_create()
        strips = getattr(editor, "strips", None) or editor.sequences
        strip = strips.new_sound("Soundtrack", track, 1, 1 - round(shot_start(index) * FPS))
        strip.sound.filepath = "//../audio/soundtrack.wav"
    for screen in bpy.data.screens:            # open looking through the camera, lit properly
        for area in screen.areas:
            if area.type == "VIEW_3D":
                space = area.spaces[0]
                space.shading.type = "MATERIAL"
                space.shading.use_scene_lights = True
                space.shading.use_scene_world = True
                space.region_3d.view_perspective = "CAMERA"
    bpy.ops.wm.save_as_mainfile(filepath=path, compress=True)
    print(f"Saved {path}")


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if "--list" in args:
        clock = 0
        for i, (name, seconds, *_) in enumerate(SHOTS):
            print(f"{i + 1:2d}  {clock // 60}:{clock % 60:02d}  {seconds:3d}s  {name}")
            clock += seconds
    elif "--all" in args:
        folder = args[args.index("--all") + 1]
        for i in range(len(SHOTS)):
            save_shot(folder, *build_shot(i + 1))
    else:
        which = args[args.index("--shot") + 1] if "--shot" in args else SHOT
        index, name = build_shot(which)
        if "--save" in args:
            save_shot(args[args.index("--save") + 1], index, name)
