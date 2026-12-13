"""
"Secret Agent Turkey" - three more film scenes for Blender.

REQUIRES turkey_model.py and chase_scene.py in the same folder.

Pick a scene with SCENE below (or --scene on the command line):
  "escape"   Night. The turkey rises out of its pen, checks both ways, and
             slips past the sleeping farmer, who wakes and gives chase.  12 s
  "freedom"  Sunset. The turkey clears the property fence; the farmer has to
             stop, and the turkey rolls and glides off toward the sun.      14 s
  "base"     Day. The turkey bursts out of a cornfield into a secret base.
             Every agent turns and stares. Cut to black, credits roll.      26 s
(chase_scene.py is the chase that sits between "escape" and "freedom".)

Run inside Blender:   Scripting tab > Open > film_scenes.py > Run Script, then
                      Numpad 0 for the camera view and Space to play.
From a terminal:      blender --python film_scenes.py -- --scene base
Build and save:       blender --background --python film_scenes.py -- --scene base --export base.blend
"""

import importlib.util
import math
import os
import random
import sys

import bpy
from mathutils import Matrix, Vector

# ---------------------------------------------------------------- settings --
SCENE = "escape"                    # "escape", "freedom" or "base"
DIRECTOR = "Aaron Liu"
FILM_TITLE = "SECRET AGENT TURKEY"

FPS = 24
KEY_STEP = 2                        # keyframe every N frames (1 = every frame)
TURKEY_SCALE = 0.75
FLAP_RATE = 2.2                     # wingbeats per second
RUN_SPEED = 3.6                     # farmer's sprint, units per second
CLEAR_SCENE = True                  # delete existing objects first

GRASS = (0.20, 0.42, 0.10, 1.0)
DIRT = (0.36, 0.25, 0.14, 1.0)
WOOD = (0.42, 0.26, 0.12, 1.0)
STRAW = (0.85, 0.66, 0.28, 1.0)
BARN_RED = (0.45, 0.06, 0.05, 1.0)
WHITE = (0.90, 0.90, 0.88, 1.0)
ROOF = (0.12, 0.12, 0.14, 1.0)
CONCRETE = (0.45, 0.45, 0.45, 1.0)
STEEL = (0.62, 0.64, 0.68, 1.0)
BLACK = (0.015, 0.015, 0.018, 1.0)
OLIVE = (0.22, 0.26, 0.10, 1.0)
SCREEN = (0.25, 0.55, 0.95, 1.0)
CORN = (0.30, 0.44, 0.10, 1.0)
CORN_LEAF = (0.24, 0.40, 0.08, 1.0)
LEAVES = (0.10, 0.28, 0.08, 1.0)
HILL = (0.16, 0.34, 0.10, 1.0)
SUIT = (0.02, 0.02, 0.025, 1.0)
SHIRT_WHITE = (0.92, 0.92, 0.92, 1.0)
TIE = (0.03, 0.03, 0.04, 1.0)
SKIN = (0.80, 0.50, 0.36, 1.0)
HAIR = (0.08, 0.05, 0.03, 1.0)


# --------------------------------------------- the other two script files --
def load_module(name):
    """Import another script that sits in the same folder as this one."""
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
    raise SystemExit(f"film_scenes.py needs {name}.py in the same folder.")


cs = load_module("chase_scene")     # the farmer
tm = cs.tm                          # the turkey and shared helpers


def ramp(t, start, end):
    """0 before `start`, 1 after `end`, easing smoothly in between."""
    return tm.smoothstep(start, end, t)


def link(obj):
    bpy.context.collection.objects.link(obj)
    return obj


# ------------------------------------------------------------------- sets --
BOX = ([Vector(c) for c in ((-.5, -.5, -.5), (.5, -.5, -.5), (.5, .5, -.5),
                            (-.5, .5, -.5), (-.5, -.5, .5), (.5, -.5, .5),
                            (.5, .5, .5), (-.5, .5, .5))],
       [[0, 3, 2, 1], [4, 5, 6, 7], [0, 1, 5, 4],
        [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]])
_paint = {}


def paint_material():
    """One shared material that shows each object's painted vertex colours."""
    mat = _paint.get("mat")
    if mat is None:
        mat = _paint["mat"] = tm.paint_material()
        mat.name = "Set_Paint"
    return mat


def glow_material(name, rgba, strength=1.0):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = rgba
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0, 0, 0, 1)
    bsdf.inputs["Roughness"].default_value = 1.0
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.0
    bsdf.inputs["Emission Color"].default_value = rgba
    bsdf.inputs["Emission Strength"].default_value = strength
    return mat


class Set(tm.Parts):
    """Static scenery built from boxes, sticks and balls with painted colours."""

    def __init__(self):
        super().__init__()
        self.flat = []                           # face ranges with hard edges
        self.weights_for_all = {}                # set to {"Bone": 1.0} for props

    def box(self, centre, size, colour, turn=0.0, taper=(1.0, 1.0)):
        """A box; `taper` shrinks the top face (a roof is taper=(1, 0.02))."""
        mat = Matrix.Translation(centre) @ Matrix.Rotation(turn, 4, "Z")

        def place(p):
            kx, ky = taper if p.z > 0 else (1.0, 1.0)
            return mat @ Vector((p.x * size[0] * kx, p.y * size[1] * ky,
                                 p.z * size[2])), 0.0

        first = len(self.faces)
        self._stamp(BOX, place, colour, self.weights_for_all)
        self.flat.append((first, len(self.faces)))

    def stick(self, start, end, r_start, r_end, colour, segments=8):
        mat, length = tm.limb_matrix(start, end)

        def place(p):
            r = r_start if p.z < 0 else r_end
            return mat @ Vector((p.x * r, p.y * r, p.z * length)), p.z + 0.5

        self._stamp(tm.shape_template("cylinder", segments), place, colour,
                    self.weights_for_all)

    def ball(self, location, scale, colour, rotation=(0, 0, 0)):
        self.blob(location, scale, colour, self.weights_for_all, rotation)

    def build(self, name):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(self.verts, [], self.faces)
        mesh.update()
        smooth = [True] * len(mesh.polygons)
        for first, last in self.flat:
            smooth[first:last] = [False] * (last - first)
        mesh.polygons.foreach_set("use_smooth", smooth)
        attr = mesh.color_attributes.new("Paint", "FLOAT_COLOR", "POINT")
        attr.data.foreach_set("color", self.colours)
        mesh.color_attributes.active_color = attr
        mesh.color_attributes.render_color_index = 0
        mesh.materials.append(paint_material())
        return link(bpy.data.objects.new(name, mesh))


def add_ground(sets, colour=GRASS):
    sets.box((0, 0, -0.05), (400, 400, 0.1), colour)


def add_fence(sets, start, end, spacing=1.2, height=0.95):
    """A post-and-rail fence between two ground points."""
    start, end = Vector(start), Vector(end)
    count = max(1, round((end - start).length / spacing))
    for i in range(count + 1):
        p = start.lerp(end, i / count)
        sets.stick(p, p + Vector((0, 0, height)), 0.055, 0.05, WOOD, 10)
    for z in (0.40, 0.78):
        sets.stick(start + Vector((0, 0, z)), end + Vector((0, 0, z)),
                   0.03, 0.03, WOOD, 6)


def add_tree(sets, x, y, height=4.0):
    sets.stick((x, y, 0), (x, y, height * 0.45), 0.16, 0.11, WOOD, 8)
    for i in range(3):
        z = height * (0.30 + 0.2 * i)
        sets.stick((x, y, z), (x, y, z + height * 0.42),
                   height * (0.30 - 0.07 * i), 0.01, LEAVES, 10)


def add_text(body, location, size, material, rotation=(math.pi / 2, 0, 0),
             parent=None):
    """Centred text. The default rotation faces a camera looking along +Y."""
    curve = bpy.data.curves.new("Text", "FONT")
    curve.body = body
    curve.size = size
    curve.align_x = "CENTER"
    curve.align_y = "CENTER"
    curve.extrude = size * 0.03
    curve.materials.append(material)
    obj = link(bpy.data.objects.new("Text_" + body[:14], curve))
    obj.location = location
    obj.rotation_euler = rotation
    obj.parent = parent
    return obj


def flat_material(name, rgba):
    return cs.flat_material(name, rgba)


# ------------------------------------------------------ light and camera --
def add_lighting(sky, sky_strength, sun_direction, sun_energy,
                 sun_colour=(1.0, 1.0, 1.0)):
    scene = bpy.context.scene
    world = scene.world or bpy.data.worlds.new("Sky")
    scene.world = world
    if not world.node_tree:
        world.use_nodes = True
    background = world.node_tree.nodes.get("Background")
    if background:
        background.inputs["Color"].default_value = sky
        background.inputs["Strength"].default_value = sky_strength

    data = bpy.data.lights.new("Sun", "SUN")
    data.energy = sun_energy
    data.color = sun_colour
    data.angle = math.radians(3)
    sun = link(bpy.data.objects.new("Sun", data))
    sun.location = (0, 0, 20)
    sun.rotation_euler = Vector(sun_direction).to_track_quat("-Z", "Y").to_euler()
    return sun


def frames(seconds):
    """Yield (frame, time in seconds) for every keyframe of a shot."""
    last = round(seconds * FPS) + 1
    for frame in range(1, last + KEY_STEP, KEY_STEP):
        frame = min(frame, last)
        yield frame, (frame - 1) / FPS


def add_camera(seconds, position_at, target_at, lens=35):
    """A camera that always looks at a moving target point."""
    target = link(bpy.data.objects.new("CameraTarget", None))
    data = bpy.data.cameras.new("FilmCamera")
    data.lens = lens
    data.clip_end = 1000
    cam = link(bpy.data.objects.new("FilmCamera", data))
    track = cam.constraints.new("TRACK_TO")
    track.target = target
    track.track_axis = "TRACK_NEGATIVE_Z"
    track.up_axis = "UP_Y"
    for frame, t in frames(seconds):
        cam.location = position_at(t)
        cam.keyframe_insert("location", frame=frame)
        target.location = target_at(t)
        target.keyframe_insert("location", frame=frame)
    bpy.context.scene.camera = cam
    return cam


# ------------------------------------------------------------- characters --
def make_turkey():
    tm.CLEAR_SCENE = False
    turkey = tm.build_turkey()
    turkey.scale = (TURKEY_SCALE,) * 3
    return turkey


def paint_agent(mesh):
    """Black suit, white shirt, black tie."""
    colours = []
    for v in mesh.vertices:
        x, y, z = v.co
        ay = abs(y)
        arm = tm.smoothstep(0.215, 0.235, ay) * tm.smoothstep(1.15, 1.2, z)
        opening = 0.085 * (z - 1.10) / 0.30          # the V of the jacket
        front = tm.smoothstep(0.0, 0.03, x) * tm.smoothstep(1.10, 1.12, z)
        shirt = front * (1 - tm.smoothstep(opening, opening + 0.012, ay))
        tie = front * (1 - tm.smoothstep(0.016, 0.024, ay))
        skin = max(tm.smoothstep(1.40, 1.42, z) * (1 - arm),
                   tm.smoothstep(0.70, 0.72, ay))
        rgba = tm.mix(tm.mix(SUIT, SHIRT_WHITE, shirt), TIE, tie)
        colours.extend(tm.mix(rgba, SKIN, skin))
    attr = mesh.color_attributes.new("Paint", "FLOAT_COLOR", "POINT")
    attr.data.foreach_set("color", colours)
    mesh.color_attributes.active_color = attr
    mesh.color_attributes.render_color_index = 0


def make_agent():
    """A suited agent with sunglasses and an earpiece, on the farmer's skeleton."""
    skin = tm.fuse_skin(cs.sculpt_farmer())
    skin.name = "AgentBody"
    paint_agent(skin)
    skin.materials.append(paint_material())
    body = link(bpy.data.objects.new("AgentBody", skin))
    arm = cs.build_rig("Agent", body, cs.farmer_bones())

    parts = tm.Parts()
    head = {"Head": 1.0}
    parts.blob((-0.015, 0, 1.635), (0.128, 0.122, 0.095), HAIR, head)
    parts.blob((0.128, 0, 1.607), (0.012, 0.03, 0.008), BLACK, head)     # bridge
    for side, _ in cs.SIDES:
        parts.blob((0.122, 0.048 * side, 1.605), (0.018, 0.04, 0.026), BLACK, head)
        parts.limb((0.11, 0.085 * side, 1.607), (0.0, 0.118 * side, 1.61),
                   0.006, 0.006, BLACK, head)                            # arms
    parts.blob((0.0, -0.128, 1.575), (0.014, 0.01, 0.018), WHITE, head)  # earpiece
    parts.to_object("AgentProps", arm, paint_material())
    return arm


def clone(arm):
    """Copy a rigged character (armature plus everything skinned to it)."""
    twin = link(arm.copy())
    for child in arm.children:
        copy = link(child.copy())
        copy.parent = twin
        for modifier in copy.modifiers:
            if modifier.type == "ARMATURE":
                modifier.object = twin
    return twin


# -------------------------------------------------------------- animation --
def blend(a, b, k):
    """Mix two poses. Missing bones count as the rest pose."""
    if k <= 0:
        return dict(a)
    out = {}
    for key in set(a) | set(b):
        sample = a.get(key, b.get(key))
        number = isinstance(sample, (int, float))
        zero = 0.0 if number else (0.0, 0.0, 0.0)
        va, vb = a.get(key, zero), b.get(key, zero)
        if number:
            out[key] = va + (vb - va) * k
        else:
            out[key] = tuple(x + (y - x) * k for x, y in zip(va, vb))
    return out


def add_turn(pose, bone, pitch=0.0, yaw=0.0, roll=0.0):
    p, y, r = pose.get(bone, (0.0, 0.0, 0.0))
    pose[bone] = (p + pitch, y + yaw, r + roll)


def bake(arm, name, seconds, pose_at):
    """Bake a whole shot for one character.

    pose_at(t) returns a pose in the (pitch, yaw, roll) convention of
    turkey_model.set_pose, plus: "at" (world position), "heading" (turn about
    the vertical, 0 faces +X), "roll" (barrel roll) and "lift".
    """
    if not arm.animation_data:
        arm.animation_data_create()
    action = bpy.data.actions.new(f"{name}_{arm.name}")
    arm.animation_data.action = action
    arm.rotation_mode = "XYZ"

    for frame, t in frames(seconds):
        pose = pose_at(t)
        arm.location = pose.pop("at")
        arm.rotation_euler = (pose.pop("roll", 0.0), 0.0, pose.pop("heading", 0.0))
        arm.keyframe_insert("location", frame=frame)
        arm.keyframe_insert("rotation_euler", frame=frame)
        tm.set_lift(arm, frame, pose.pop("lift", 0.0))
        sizes = pose.pop("scale", None)             # optional {bone: size}
        for pbone in arm.pose.bones:
            if pbone.name != "Root":
                tm.set_pose(arm, pbone.name, frame, *pose.get(pbone.name, (0, 0, 0)))
                if sizes and pbone.name in sizes:
                    pbone.scale = (sizes[pbone.name],) * 3
                    pbone.keyframe_insert("scale", frame=frame)

    track = arm.animation_data.nla_tracks.new()     # so exporters keep the shot
    track.name = name
    track.strips.new(name, 1, action)
    track.mute = True


def flying(t):
    return tm.fly_pose((t * FLAP_RATE) % 1.0)


def hover_upright(pose, amount):
    """Tip the turkey back onto its tail, the way a bird brakes or hovers."""
    add_turn(pose, "Body", pitch=0.45 * amount)
    add_turn(pose, "Neck1", pitch=-0.30 * amount)
    add_turn(pose, "Tail", pitch=-0.25 * amount)


def running(t):
    """The farmer's sprint-and-swat cycle from chase_scene.py."""
    pose = cs.farmer_pose((t / 2.0) % 1.0)
    pose.pop("offset", None)
    return pose


# Farmer poses. The net is held upright like a staff when Net roll is -2.85.
STAND = {"UpperArm_L": (0, 0, -1.3), "UpperArm_R": (0, 0, 1.25),
         "Net": (0, 0, -2.85)}
SIT = dict(STAND, lift=-0.40,
           Thigh_L=(1.45, 0, 0), Thigh_R=(1.45, 0, 0),
           Shin_L=(-1.45, 0, 0), Shin_R=(-1.45, 0, 0),
           Spine=(-0.16, 0, 0), Neck=(-0.2, 0, 0), Head=(-0.4, 0, 0.12),
           UpperArm_L=(0.3, 0, -1.2), ForeArm_L=(0, -0.7, 0))
JOLT = dict(SIT, Spine=(0.12, 0, 0), Neck=(0.1, 0, 0), Head=(0.3, 0, 0),
            UpperArm_L=(0, 0, -0.35), ForeArm_L=(0, 0, 0),
            UpperArm_R=(0, 0, 0.55))


# =========================================================== scene: escape ==
ESCAPE_SECONDS = 12.0
PEN = Vector((-2.5, 0.2, 0))        # centre of the turkey pen
SEAT = Vector((2.6, 0, 0))          # where the farmer dozes
WAKE = 6.9                          # the turkey buzzes the farmer's hat


def escape_set():
    sets = Set()
    add_ground(sets)

    # Barn.
    sets.box((-1, 7.5, 1.7), (7, 5, 3.4), BARN_RED)
    sets.box((-1, 7.5, 4.3), (7.5, 5.6, 1.8), ROOF, taper=(1.0, 0.02))
    sets.box((-1, 4.97, 1.25), (2.2, 0.08, 2.5), (0.18, 0.04, 0.03, 1))
    for x in (-2.15, 0.15):
        sets.box((x, 4.93, 1.25), (0.12, 0.08, 2.6), WHITE)
    sets.box((-1, 4.93, 2.55), (2.42, 0.08, 0.12), WHITE)

    # Turkey pen: a board fence tall enough to hide a turkey.
    half, tall = 1.6, 1.15
    for i in range(10):
        offset = -half + 0.16 + i * 0.32
        for dx, dy, turn in ((offset, -half, 0), (offset, half, 0),
                             (-half, offset, math.pi / 2), (half, offset, math.pi / 2)):
            sets.box((PEN.x + dx, PEN.y + dy, tall / 2), (0.29, 0.04, tall), WOOD, turn)
    sets.box((PEN.x - 0.8, PEN.y + 0.9, 0.4), (1.1, 0.9, 0.8), BARN_RED)   # coop
    sets.box((PEN.x - 0.8, PEN.y + 0.9, 1.0), (1.3, 1.1, 0.45), ROOF, taper=(1.0, 0.02))

    # Hay bale seat and a few spares.
    sets.box((SEAT.x, SEAT.y + 0.28, 0.21), (1.1, 0.75, 0.42), STRAW)
    sets.box((4.6, 2.2, 0.21), (1.1, 0.6, 0.42), STRAW, 0.4)
    sets.box((4.7, 2.3, 0.63), (1.1, 0.6, 0.42), STRAW, -0.2)
    sets.stick((3.5, -0.1, 0), (3.5, -0.1, 0.06), 0.09, 0.09, BLACK)       # lantern base
    add_fence(sets, (-12, 3.4, 0), (-5, 3.4, 0))
    add_fence(sets, (3.2, 3.4, 0), (14, 3.4, 0))
    sets.build("EscapeSet")

    lantern = glow_material("Lantern_Glow", (1.0, 0.62, 0.22, 1), 12)
    lamp = Set()
    lamp.box((3.5, -0.1, 0.19), (0.13, 0.13, 0.24), WHITE)
    lamp_obj = lamp.build("Lantern")
    lamp_obj.data.materials.clear()
    lamp_obj.data.materials.append(lantern)
    light = bpy.data.lights.new("LanternLight", "POINT")
    light.energy = 90
    light.color = (1.0, 0.62, 0.3)
    light.shadow_soft_size = 0.1
    link(bpy.data.objects.new("LanternLight", light)).location = (3.5, -0.3, 0.45)

    moon = Set()
    moon.ball((-22, 80, 30), (4, 4, 4), WHITE)
    moon_obj = moon.build("Moon")
    moon_obj.data.materials.clear()
    moon_obj.data.materials.append(glow_material("Moon_Glow", (0.9, 0.93, 1.0, 1), 3))


def escape_turkey(t):
    pose = flying(t)
    # Rise until just the head clears the boards, look around, then go.
    height = -0.42 + 0.52 * ramp(t, 1.0, 2.2) + 1.0 * ramp(t, 4.6, 5.6)
    dash = max(0.0, (t - 5.6) / 1.6)
    look = (0.9 * ramp(t, 2.5, 3.2) - 1.8 * ramp(t, 3.4, 4.1)
            + 0.9 * ramp(t, 4.3, 4.7))
    add_turn(pose, "Neck2", yaw=0.4 * look)
    add_turn(pose, "Head", yaw=0.6 * look)
    hover_upright(pose, 1 - ramp(t, 5.4, 6.0))
    pose["at"] = Vector((PEN.x + 9.0 * dash * dash, PEN.y, height))
    return pose


def escape_farmer(t):
    breath = math.sin(2 * math.pi * t / 3.0)
    asleep = dict(SIT, Chest=(0.03 * breath, 0, 0),
                  Head=(-0.4 + 0.04 * breath, 0, 0.12))
    pose = blend(asleep, JOLT, ramp(t, WAKE, WAKE + 0.2))
    pose = blend(pose, STAND, ramp(t, WAKE + 0.5, WAKE + 1.2))
    start = WAKE + 1.2
    if t > start:
        pose = blend(pose, running(t - start), ramp(t, start, start + 0.4))
    # He dozes facing the camera, then spins to follow the turkey.
    pose["heading"] = -math.pi / 2 * (1 - ramp(t, WAKE + 0.5, WAKE + 1.2))
    pose["at"] = SEAT + Vector((RUN_SPEED * max(0.0, t - start - 0.2), 0, 0))
    return pose


def escape_snores(seconds):
    """Three Z's drifting up from the farmer until he wakes."""
    glow = glow_material("Snore_Glow", (0.85, 0.9, 1.0, 1), 2)
    for i in range(3):
        z = add_text("Z", (0, 0, 0), 0.32, glow)
        for frame, t in frames(seconds):
            phase = (t / 2.0 + i / 3.0) % 1.0
            awake = 1.0 if t < WAKE else 0.0
            z.location = SEAT + Vector((0.35 + 0.6 * phase, -0.3, 1.35 + 1.0 * phase))
            z.scale = (awake * (0.35 + 0.9 * phase),) * 3
            z.keyframe_insert("location", frame=frame)
            z.keyframe_insert("scale", frame=frame)


def build_escape():
    escape_set()
    bake(make_turkey(), "Escape", ESCAPE_SECONDS, escape_turkey)
    bake(cs.build_farmer(), "Escape", ESCAPE_SECONDS, escape_farmer)
    escape_snores(ESCAPE_SECONDS)
    add_lighting(sky=(0.012, 0.02, 0.06, 1), sky_strength=1.0,
                 sun_direction=(0.35, 0.55, -0.75), sun_energy=1.8,
                 sun_colour=(0.55, 0.68, 1.0))
    add_camera(ESCAPE_SECONDS,
               lambda t: Vector((0.2 + 1.6 * ramp(t, 5.5, 9.0), -9.0, 2.1)),
               lambda t: Vector((0.0 + 2.6 * ramp(t, 5.5, 9.0), 0.5, 1.25)))
    return ESCAPE_SECONDS


# ========================================================== scene: freedom ==
FREEDOM_SECONDS = 14.0
BOUNDARY_X = 8.0                    # the property line


def freedom_set():
    sets = Set()
    add_ground(sets)
    add_fence(sets, (BOUNDARY_X, -14, 0), (BOUNDARY_X, 40, 0))
    # Signboard on the fence.
    for y in (-2.6, -0.6):
        sets.stick((BOUNDARY_X - 0.15, y, 0), (BOUNDARY_X - 0.15, y, 1.9),
                   0.05, 0.05, WOOD)
    sets.box((BOUNDARY_X - 0.22, -1.6, 1.55), (0.06, 2.4, 0.7), WHITE)

    # Open country beyond the fence.
    for x, y, sx, sy, sz in ((45, 35, 22, 18, 7), (70, 5, 26, 20, 9),
                             (38, 70, 30, 22, 11), (90, 50, 30, 26, 13),
                             (60, -30, 24, 20, 6)):
        sets.ball((x, y, -1.5), (sx, sy, sz), HILL)
    rng = random.Random(4)
    for _ in range(26):
        add_tree(sets, rng.uniform(13, 60), rng.uniform(-4, 50), rng.uniform(3, 5.5))
    sets.build("FreedomSet")

    ink = flat_material("Sign_Ink", BLACK)
    add_text("PROPERTY\nLINE", (BOUNDARY_X - 0.26, -1.6, 1.55), 0.26, ink,
             rotation=(math.pi / 2, 0, -math.pi / 2))
    sun = Set()
    sun.ball((150, 62, 9), (11, 11, 11), WHITE)
    sun_obj = sun.build("SettingSun")
    sun_obj.data.materials.clear()
    sun_obj.data.materials.append(glow_material("Sun_Glow", (1.0, 0.45, 0.12, 1), 2.5))


def freedom_farmer_x(t):
    """Sprint, then skid to a halt just short of the fence."""
    s = t if t < 2.6 else 2.6 + (min(t, 3.4) - 2.6) - (min(t, 3.4) - 2.6) ** 2 / 1.6
    return -4.0 + RUN_SPEED * s


def freedom_farmer(t):
    shake = math.sin(9 * t)
    fist = dict(Head=(0.25, 0, 0), Spine=(0.05, 0, 0),
                UpperArm_R=(0, 1.3, -(1.0 + 0.2 * shake)), ForeArm_R=(0, 0.12, -0.2),
                Net=(0, 0, -0.3 + 0.15 * shake),
                UpperArm_L=(1.5, 0, -1.2), ForeArm_L=(0, -1.3 + 0.3 * shake, 0))
    slump = dict(STAND, Head=(-0.4, 0, 0), Neck=(-0.15, 0, 0), Spine=(-0.14, 0, 0))
    watch = dict(STAND, Head=(0.28, 0.2, 0), Neck=(0.1, 0.1, 0))
    pose = blend(running(t), fist, ramp(t, 2.8, 3.5))
    pose = blend(pose, slump, ramp(t, 7.0, 8.0))
    pose = blend(pose, watch, ramp(t, 10.0, 11.2))
    pose["at"] = Vector((freedom_farmer_x(t), 0, 0))
    return pose


def freedom_turkey_at(t):
    x = -1.4 + RUN_SPEED * min(t, 4.0) + 1.3 * max(0.0, t - 4.0)
    y = -0.6 + 4.0 * ramp(t, 5.0, 14.0)
    z = (0.38 + 1.2 * ramp(t, 1.4, 2.8) + 2.6 * ramp(t, 3.0, 6.0)
         + 1.6 * ramp(t, 8.0, 14.0))
    return Vector((x, y, z))


def freedom_turkey(t):
    pose = blend(flying(t), tm.glide_pose((t / 2.0) % 1.0), ramp(t, 8.0, 9.2))
    add_turn(pose, "Body", pitch=0.25 * ramp(t, 1.4, 2.4) * (1 - ramp(t, 5.0, 6.0)))
    pose["roll"] = 2 * math.pi * ramp(t, 5.8, 7.0)        # victory roll
    pose["heading"] = 0.25 * ramp(t, 5.0, 10.0)
    pose["at"] = freedom_turkey_at(t)
    return pose


def build_freedom():
    freedom_set()
    bake(make_turkey(), "Freedom", FREEDOM_SECONDS, freedom_turkey)
    bake(cs.build_farmer(), "Freedom", FREEDOM_SECONDS, freedom_farmer)
    add_lighting(sky=(0.95, 0.50, 0.30, 1), sky_strength=0.9,
                 sun_direction=(-0.80, 0.42, -0.30), sun_energy=3.5,
                 sun_colour=(1.0, 0.62, 0.35))

    def target(t):
        farmer = Vector((freedom_farmer_x(t), 0, 1.3))
        turkey = freedom_turkey_at(t) + Vector((0, 0, 0.75))
        return farmer.lerp(turkey, 0.5 + 0.12 * ramp(t, 4.0, 9.0))

    add_camera(FREEDOM_SECONDS, lambda t: Vector((1.0, -11.0, 1.7)), target, lens=28)
    return FREEDOM_SECONDS


# ============================================================= scene: base ==
STARE_SECONDS = 13.0                # the scene itself
CREDITS_SECONDS = 13.0              # black card and credit roll
HOVER = Vector((-3.0, -1.4, 0.55))  # where the turkey pulls up
NOTICE = 4.5                        # the first agent looks up

# position, facing (radians, 0 = +X), what they were doing, reaction delay, size
AGENTS = [
    ((1.35, -0.25), -math.pi / 2, "type", 0.15, 1.00),
    ((2.30, -0.25), -math.pi / 2, "type", 0.40, 0.94),
    ((2.60, 2.90), 0.75, "watch", 0.30, 1.05),
    ((-1.30, 2.20), 0.38, "talk", 0.00, 1.02),
    ((-0.25, 2.60), 0.38 + math.pi, "listen", 0.22, 0.97),
]


def in_clearing(x, y):
    return (x / 7.2) ** 2 + ((y - 1.0) / 5.6) ** 2 < 1.0


def base_set():
    sets = Set()
    add_ground(sets)
    sets.stick((0, 1.0, 0), (0, 1.0, 0.02), 7.6, 7.6, DIRT, 40)          # bare earth

    # Corn: rows all around, with the side facing the camera left open.
    rng = random.Random(7)
    spacing = 0.55
    for ix in range(-32, 33):
        for iy in range(-12, 26):
            x, y = ix * spacing, iy * spacing
            behind = y > -2.4
            wings = abs(x) > 8.2 and y > -6.0
            if in_clearing(x, y) or not (behind or wings):
                continue
            x += rng.uniform(-0.12, 0.12)
            y += rng.uniform(-0.12, 0.12)
            h = rng.uniform(2.1, 2.7)
            sets.stick((x, y, 0), (x, y, h), 0.03, 0.014, CORN, 5)
            sets.stick((x, y, h), (x + rng.uniform(-0.05, 0.05), y, h + 0.28),
                       0.03, 0.004, STRAW, 4)                              # tassel
            for k in range(4):
                a = rng.uniform(0, 2 * math.pi)
                z = h * (0.28 + 0.16 * k)
                tip = (x + 0.5 * math.cos(a), y + 0.5 * math.sin(a),
                       z + rng.uniform(-0.1, 0.25))
                sets.stick((x, y, z), tip, 0.045, 0.003, CORN_LEAF, 3)

    # Hatch down to the bunker.
    sets.stick((0, 2.9, 0), (0, 2.9, 0.32), 1.15, 1.15, CONCRETE, 24)
    sets.stick((0, 2.9, 0.32), (0, 2.9, 0.33), 0.9, 0.9, BLACK, 24)
    sets.stick((0, 3.75, 0.9), (0, 4.05, 1.75), 0.92, 0.92, STEEL, 24)   # open lid
    sets.stick((0, 3.8, 0.3), (0, 3.9, 1.3), 0.04, 0.04, STEEL, 6)

    # Satellite dish.
    sets.stick((3.4, 4.6, 0), (3.4, 4.6, 1.7), 0.09, 0.07, STEEL)
    sets.ball((3.4, 4.6, 1.95), (0.25, 1.0, 1.0), WHITE, rotation=(0, -40, -35))
    sets.stick((3.4, 4.6, 1.95), (2.85, 4.2, 2.5), 0.02, 0.02, STEEL, 6)
    sets.ball((2.85, 4.2, 2.5), (0.07, 0.07, 0.07), BLACK)

    # Radio mast.
    sets.stick((-5.2, 4.6, 0), (-5.2, 4.6, 5.4), 0.07, 0.03, STEEL)
    for z in (3.2, 4.0, 4.8):
        sets.stick((-5.7, 4.6, z), (-4.7, 4.6, z), 0.015, 0.015, STEEL, 6)
    sets.ball((-5.2, 4.6, 5.45), (0.08, 0.08, 0.08), (0.9, 0.05, 0.05, 1))

    # Black SUV.
    sets.box((6.3, 4.0, 0.80), (3.8, 1.7, 0.85), BLACK, -0.35)
    sets.box((6.44, 3.95, 1.50), (2.5, 1.6, 0.62), BLACK, -0.35, taper=(0.82, 0.9))
    for dx in (-1.25, 1.25):
        for dy in (-0.85, 0.85):
            c = Matrix.Rotation(-0.35, 4, "Z") @ Vector((dx, dy, 0))
            n = Matrix.Rotation(-0.35, 4, "Z") @ Vector((0, 0.13, 0))
            hub = Vector((6.3, 4.0, 0.38)) + c
            sets.stick(hub - n, hub + n, 0.38, 0.38, (0.05, 0.05, 0.05, 1), 16)

    # Field desk with laptops.
    sets.box((1.85, -0.95, 0.78), (2.2, 0.8, 0.05), STEEL)
    for dx in (-1.0, 1.0):
        for dy in (-0.32, 0.32):
            sets.stick((1.85 + dx, -0.95 + dy, 0), (1.85 + dx, -0.95 + dy, 0.76),
                       0.025, 0.025, STEEL, 6)
    for x in (1.35, 2.30):
        sets.box((x, -0.90, 0.815), (0.42, 0.30, 0.02), BLACK)
        sets.box((x, -1.06, 0.96), (0.42, 0.02, 0.28), BLACK)
        sets.box((x, -1.045, 0.96), (0.38, 0.012, 0.24), SCREEN)

    # Crates, and the sign.
    sets.box((5.3, -0.2, 0.4), (1.1, 0.9, 0.8), OLIVE, 0.2)
    sets.box((5.5, 0.9, 0.4), (1.1, 0.9, 0.8), OLIVE, -0.3)
    sets.box((5.35, 0.2, 1.15), (1.0, 0.8, 0.7), OLIVE, 0.05)
    for x in (-1.9, 1.9):
        sets.stick((x, 6.0, 0), (x, 6.0, 3.3), 0.06, 0.06, STEEL)
    sets.box((0, 5.95, 2.8), (4.6, 0.08, 0.95), WHITE)
    sets.build("BaseSet")

    ink = flat_material("Sign_Ink", BLACK)
    add_text("DEFINITELY NOT\nA CIA BASE", (0, 5.89, 2.8), 0.34, ink)
    stencil = flat_material("Stencil_Ink", (0.85, 0.80, 0.55, 1))
    add_text("TOP SECRET", (5.25, -0.67, 0.42), 0.15, stencil,
             rotation=(math.pi / 2, 0, 0.2))


def agent_idle(kind, t, seed):
    """What an agent was busy with before the turkey arrived."""
    pose = dict(UpperArm_L=(0, 0, -1.3), UpperArm_R=(0, 0, 1.3))
    if kind == "type":
        tap = 0.08 * math.sin(15 * t + seed)
        pose.update(Spine=(-0.08, 0, 0), Head=(-0.28, 0, 0),
                    UpperArm_L=(0.55, 0, -1.15), ForeArm_L=(0, -1.1 + tap, 0),
                    UpperArm_R=(0.55, 0, 1.15), ForeArm_R=(0, 1.1 + tap, 0))
    elif kind == "talk":
        wave = math.sin(3.2 * t)
        pose.update(Head=(0.04 * wave, 0.05 * wave, 0),
                    UpperArm_R=(0.45 + 0.2 * wave, 0, 1.0),
                    ForeArm_R=(0, 1.4 + 0.35 * math.sin(3.2 * t + 1.0), 0))
    elif kind == "listen":
        pose.update(Head=(0.08 * math.sin(2.1 * t), 0, 0),
                    UpperArm_L=(0.3, 0, -1.2), ForeArm_L=(0, -1.5, 0),
                    UpperArm_R=(0.3, 0, 1.2), ForeArm_R=(0, 1.5, 0))
    else:                                        # watching the dish
        pose.update(Head=(0.3, 0, 0), Neck=(0.1, 0, 0),
                    UpperArm_L=(0, 0, -1.0), ForeArm_L=(0, -1.6, 0))
    return pose


def base_agent(index):
    (x, y), facing, kind, delay, _ = AGENTS[index]
    notice = NOTICE + delay
    swing = math.atan2(HOVER.y - y, HOVER.x - x) - facing
    swing = (swing + math.pi) % (2 * math.pi) - math.pi      # shortest way round

    def pose_at(t):
        pose = agent_idle(kind, min(t, notice), index)       # frozen mid-task
        k = ramp(t, notice, notice + 0.28)
        pose["Head"] = tuple(v * (1 - k) for v in pose.get("Head", (0, 0, 0)))
        # Half the turn is in the feet, the rest runs up the spine to the head.
        for bone, share in (("Spine", 0.1), ("Chest", 0.1), ("Neck", 0.1), ("Head", 0.2)):
            add_turn(pose, bone, yaw=share * swing * k)
        add_turn(pose, "Head", pitch=0.10 * k)
        if index == 3:                                       # "We have a situation."
            call = ramp(t, 9.0, 9.8)
            pose = blend(pose, dict(pose, UpperArm_R=(0.2, 0, 0.95),
                                    ForeArm_R=(0.9, 2.3, 0)), call)
        pose["heading"] = facing + 0.5 * swing * k
        pose["at"] = Vector((x, y, 0))
        return pose

    return pose_at


def base_turkey(t):
    pose = flying(t)
    arrive = ramp(t, 2.0, 4.4)
    look = (-0.8 * ramp(t, 7.4, 8.2) + 1.5 * ramp(t, 8.8, 9.8)
            - 0.7 * ramp(t, 10.5, 11.1))
    add_turn(pose, "Neck2", yaw=0.4 * look)
    add_turn(pose, "Head", yaw=0.6 * look)
    hover_upright(pose, ramp(t, 3.7, 4.5))
    gulp = math.sin(math.pi * ramp(t, 11.5, 12.1))           # one nervous bob
    add_turn(pose, "Head", pitch=-0.25 * gulp)
    pose["at"] = Vector((-15.0 + (HOVER.x + 15.0) * arrive, HOVER.y,
                         1.0 + (HOVER.z - 1.0) * ramp(t, 3.3, 4.6) - 0.06 * gulp))
    return pose


def base_credits(cam, start, seconds):
    """Cut to black, then roll the credits. Everything rides on the camera."""
    card_data = bpy.data.meshes.new("CreditsCard")
    card_data.from_pydata([(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [],
                          [[0, 1, 2, 3]])
    card_data.materials.append(glow_material("Credits_Black", (0, 0, 0, 1), 0.0))
    card = link(bpy.data.objects.new("CreditsCard", card_data))
    card.parent = cam
    card.location = (0, 0, -2.0)
    cut = round(start * FPS) + 1
    for frame, size in ((1, 0.0), (cut - 1, 0.0), (cut, 4.0)):
        card.scale = (size, size, size)
        card.keyframe_insert("scale", frame=frame)

    lines = [                                    # (text, size, gap above)
        (FILM_TITLE, 0.105, 0.0),
        ("Directed by", 0.045, 0.34),
        (DIRECTOR.upper(), 0.085, 0.11),
        ("Starring", 0.045, 0.34),
        ("The Turkey  as  Himself", 0.055, 0.10),
        ("The Farmer", 0.055, 0.09),
        ("Five Very Surprised Agents", 0.055, 0.09),
        ("No turkeys were caught\nin the making of this film.", 0.04, 0.34),
        ("Made with Claude", 0.07, 0.42),
    ]
    white = glow_material("Credits_White", (1, 1, 1, 1), 1.0)
    roll = link(bpy.data.objects.new("CreditsRoll", None))
    roll.parent = cam
    y = 0.0
    for text, size, gap in lines:
        y -= gap
        add_text(text, (0, y, 0), size, white, rotation=(0, 0, 0), parent=roll)
    # Start below the frame; finish with the last line centred, and hold.
    bottom, top = -0.72, -y
    hold = 1.8
    for frame, t in frames(start + seconds):
        k = min(max((t - start) / (seconds - hold), 0.0), 1.0)
        roll.location = (0, bottom + (top - bottom) * k, -1.9)
        roll.keyframe_insert("location", frame=frame)


def build_base():
    total = STARE_SECONDS + CREDITS_SECONDS
    base_set()
    bake(make_turkey(), "Base", total, base_turkey)

    first = make_agent()
    for index in range(len(AGENTS)):
        agent = first if index == 0 else clone(first)
        agent.name = f"Agent{index + 1}"
        agent.scale = (AGENTS[index][4],) * 3
        bake(agent, "Base", total, base_agent(index))

    add_lighting(sky=SKY_DAY, sky_strength=1.0,
                 sun_direction=(0.35, 0.45, -0.80), sun_energy=4.0)
    cam = add_camera(total,
                     lambda t: Vector((0.2, -13.2 + 1.6 * ramp(t, 0.0, 12.0), 3.0)),
                     lambda t: Vector((0.2, 1.0, 1.5)))
    base_credits(cam, STARE_SECONDS, CREDITS_SECONDS)
    return total


SKY_DAY = (0.45, 0.65, 0.95, 1)
BUILDERS = {"escape": build_escape, "freedom": build_freedom, "base": build_base}


# ------------------------------------------------------------------- build --
def build_scene(name):
    if name not in BUILDERS:
        raise SystemExit(f'Unknown scene "{name}". Choose from: {", ".join(BUILDERS)}')
    if CLEAR_SCENE:
        for obj in list(bpy.data.objects):
            bpy.data.objects.remove(obj)

    seconds = BUILDERS[name]()

    scene = bpy.context.scene
    scene.render.fps = FPS
    scene.render.resolution_x, scene.render.resolution_y = 1920, 1080
    scene.frame_start, scene.frame_end = 1, round(seconds * FPS)
    scene.frame_set(1)
    return seconds


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    name = args[args.index("--scene") + 1] if "--scene" in args else SCENE
    build_scene(name)
    if "--export" in args:
        tm.export(args[args.index("--export") + 1])
