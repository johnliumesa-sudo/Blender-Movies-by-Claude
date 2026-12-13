"""
Build an animated scene in Blender: a farmer chasing the flying turkey with a net.

REQUIRES turkey_model.py in the same folder - the turkey is built by that
script, and this one reuses its sculpting, skinning and posing helpers.

Run inside Blender:   Scripting tab > Open > chase_scene.py > Run Script, then
                      press Numpad 0 for the camera view and Space to play.
Or from a terminal:   blender --python chase_scene.py
Headless + export:    blender --background --python chase_scene.py -- --export chase.glb

What it makes
  * "Farmer"  - armature + seamless "FarmerBody" skin, with a straw hat,
                moustache and a long-handled net ("FarmerProps").
  * "Turkey"  - the rigged turkey from turkey_model.py.
  * "Chase"   - a 48-frame looping animation on both characters. The farmer
                sprints and swats the net down once per loop; the turkey
                surges ahead just out of reach.
  * A field, a fence, grass tufts, a sun and a camera that follows the chase.

Both characters really travel along +X. The scenery repeats every LOOP_DISTANCE
units, so the 48-frame loop plays seamlessly from the camera's point of view.
"""

import importlib.util
import math
import os
import sys

import bmesh
import bpy
from mathutils import Vector

# ---------------------------------------------------------------- settings --
DENIM = (0.07, 0.15, 0.38, 1.0)
SHIRT = (0.62, 0.07, 0.06, 1.0)
SKIN = (0.80, 0.50, 0.36, 1.0)
BOOTS = (0.09, 0.05, 0.03, 1.0)
STRAW = (0.85, 0.66, 0.28, 1.0)
HAIR = (0.78, 0.78, 0.74, 1.0)
EYE = (0.02, 0.02, 0.02, 1.0)
WOOD = (0.42, 0.26, 0.12, 1.0)
METAL = (0.45, 0.45, 0.48, 1.0)
NETTING = (0.92, 0.92, 0.86, 1.0)
GRASS = (0.20, 0.42, 0.10, 1.0)
TUFT = (0.12, 0.30, 0.06, 1.0)
SKY = (0.45, 0.65, 0.95, 1.0)

FPS = 24
LOOP_FRAMES = 48                    # one swat of the net
RUN_STRIDES = 3                     # farmer run cycles per loop
FLAPS = 4                           # turkey wingbeats per loop
SPEED = 3.6                         # units per second
LOOP_DISTANCE = SPEED * LOOP_FRAMES / FPS   # scenery repeats over this distance
TURKEY_LEAD = Vector((2.45, -0.6, 0.38))    # where the turkey flies, from the farmer
TURKEY_SCALE = 0.75                 # turkey size next to the farmer
CLEAR_SCENE = True                  # delete existing objects first

SIDES = ((1, "L"), (-1, "R"))       # +Y is the farmer's left
SHOULDER_Z = 1.36
NET_CENTRE = Vector((0, -2.0, SHOULDER_Z))  # hoop centre in the rest pose
NET_RADIUS = 0.27


# ------------------------------------------------------- turkey_model.py --
def load_turkey_module():
    """Import turkey_model.py from the folder this script lives in."""
    folders = []
    if "__file__" in globals():
        folders.append(os.path.dirname(os.path.abspath(__file__)))
    for text in bpy.data.texts:                  # scripts opened in Blender
        if text.filepath:
            folders.append(os.path.dirname(bpy.path.abspath(text.filepath)))
    if bpy.data.filepath:
        folders.append(os.path.dirname(bpy.data.filepath))
    folders.append(os.getcwd())

    for folder in folders:
        path = os.path.join(folder, "turkey_model.py")
        if os.path.isfile(path):
            spec = importlib.util.spec_from_file_location("turkey_model", path)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module
    raise SystemExit("chase_scene.py needs turkey_model.py in the same folder.")


tm = load_turkey_module()
smoothstep, mix = tm.smoothstep, tm.mix


# ------------------------------------------------------------------ farmer --
def sculpt_farmer():
    """Overlapping shapes in a T-pose, fused into one skin afterwards."""
    bm = bmesh.new()
    blob, limb = tm.add_blob, tm.add_limb

    blob(bm, (0, 0, 0.93), (0.17, 0.20, 0.15))                 # hips
    blob(bm, (0.04, 0, 1.06), (0.20, 0.21, 0.19))              # belly
    blob(bm, (0, 0, 1.17), (0.17, 0.21, 0.24))                 # torso
    blob(bm, (0, 0, 1.29), (0.16, 0.23, 0.14))                 # chest, shoulders
    limb(bm, (0, 0, 1.38), (0, 0, 1.49), 0.065, 0.06)          # neck
    blob(bm, (0.01, 0, 1.58), (0.12, 0.115, 0.13))             # head
    blob(bm, (0.125, 0, 1.565), (0.036, 0.03, 0.03))           # nose

    for side, _ in SIDES:
        blob(bm, (0, 0.118 * side, 1.58), (0.022, 0.016, 0.036))        # ear
        y = 0.22 * side                                                 # arm
        limb(bm, (0, y, SHOULDER_Z), (0, 0.48 * side, SHOULDER_Z), 0.068, 0.056)
        limb(bm, (0, 0.48 * side, SHOULDER_Z), (0, 0.72 * side, SHOULDER_Z),
             0.056, 0.046)
        blob(bm, (0, 0.77 * side, SHOULDER_Z), (0.055, 0.06, 0.05))     # hand
        y = 0.10 * side                                                 # leg
        limb(bm, (0, y, 0.88), (0, y, 0.50), 0.095, 0.075)
        limb(bm, (0, y, 0.50), (0, y, 0.12), 0.075, 0.065)
        blob(bm, (0.06, y, 0.065), (0.15, 0.075, 0.065))                # boot

    mesh = bpy.data.meshes.new("FarmerSculpt")
    bm.to_mesh(mesh)
    bm.free()
    return mesh


def paint_farmer(mesh):
    """Overalls, shirt, skin and boots as soft-edged vertex colours."""
    colours = []
    for v in mesh.vertices:
        x, y, z = v.co
        ay = abs(y)
        arm = smoothstep(0.215, 0.235, ay) * smoothstep(1.15, 1.2, z)
        shirt = max(smoothstep(1.25, 1.27, z), arm)
        bib = (smoothstep(0.0, 0.03, x) * (1 - smoothstep(0.115, 0.13, ay))
               * (1 - smoothstep(1.35, 1.37, z)))
        strap = ((smoothstep(0.075, 0.085, ay) - smoothstep(0.12, 0.13, ay))
                 * (1 - smoothstep(1.395, 1.41, z)))
        skin = max(smoothstep(1.40, 1.42, z) * (1 - arm),     # head and neck
                   smoothstep(0.50, 0.52, ay))                # rolled-up sleeves
        boots = 1 - smoothstep(0.20, 0.22, z)

        rgba = mix(DENIM, SHIRT, shirt * (1 - max(bib, strap)))
        rgba = mix(mix(rgba, SKIN, skin), BOOTS, boots)
        colours.extend(rgba)

    attr = mesh.color_attributes.new("Paint", "FLOAT_COLOR", "POINT")
    attr.data.foreach_set("color", colours)
    mesh.color_attributes.active_color = attr
    mesh.color_attributes.render_color_index = 0


def farmer_bones():
    """name -> (head, tail, parent, connected, deforms)"""
    z = SHOULDER_Z
    bones = {
        "Root":  ((0, 0, 0), (0, 0.25, 0), None, False, False),
        "Hips":  ((0, 0, 0.90), (0, 0, 1.05), "Root", False, True),
        "Spine": ((0, 0, 1.05), (0, 0, 1.22), "Hips", True, True),
        "Chest": ((0, 0, 1.22), (0, 0, 1.38), "Spine", True, True),
        "Neck":  ((0, 0, 1.38), (0, 0, 1.48), "Chest", True, True),
        "Head":  ((0, 0, 1.48), (0, 0, 1.72), "Neck", True, True),
        # The net follows the right hand. It starts as non-deforming so the
        # automatic skinning does not bind any of the body to it.
        "Net":   ((0, -0.77, z), (0, -1.75, z), "Hand_R", False, False),
    }
    for side, s in SIDES:
        bones[f"UpperArm_{s}"] = ((0, 0.22 * side, z), (0, 0.48 * side, z),
                                  "Chest", False, True)
        bones[f"ForeArm_{s}"] = ((0, 0.48 * side, z), (0, 0.72 * side, z),
                                 f"UpperArm_{s}", True, True)
        bones[f"Hand_{s}"] = ((0, 0.72 * side, z), (0, 0.83 * side, z),
                              f"ForeArm_{s}", True, True)
        y = 0.10 * side
        bones[f"Thigh_{s}"] = ((0, y, 0.88), (0, y, 0.50), "Hips", False, True)
        bones[f"Shin_{s}"] = ((0, y, 0.50), (0, y, 0.11), f"Thigh_{s}", True, True)
        bones[f"Foot_{s}"] = ((0, y, 0.11), (0.17, y, 0.03), f"Shin_{s}", True, True)
    # Parents must exist before their children.
    order = sorted(bones, key=lambda n: n == "Net")
    return {name: bones[name] for name in order}


def build_rig(name, body, layout):
    data = bpy.data.armatures.new(name + "Rig")
    arm = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(arm)
    data.display_type = "STICK"

    tm.set_active(arm)
    bpy.ops.object.mode_set(mode="EDIT")
    for bone_name, (head, tail, parent, connected, deforms) in layout.items():
        bone = data.edit_bones.new(bone_name)
        bone.head, bone.tail = head, tail
        bone.use_deform = deforms
        if parent:
            bone.parent = data.edit_bones[parent]
            bone.use_connect = connected
    bpy.ops.object.mode_set(mode="OBJECT")

    tm.set_active(arm, body)
    bpy.ops.object.parent_set(type="ARMATURE_AUTO")
    if not any(v.groups for v in body.data.vertices):
        bpy.ops.object.parent_set(type="ARMATURE_ENVELOPE")
    return arm


def build_props(arm, paint, net=True):
    """Hat, face details and the net: rigid pieces that ride on single bones."""
    parts = tm.Parts()
    head = {"Head": 1.0}

    parts.blob((0, 0, 1.675), (0.29, 0.29, 0.02), STRAW, head)       # hat brim
    parts.blob((0, 0, 1.70), (0.135, 0.13, 0.10), STRAW, head)       # hat crown
    parts.blob((0, 0, 1.69), (0.139, 0.134, 0.025), SHIRT, head)     # hat band
    for side, _ in SIDES:
        parts.blob((0.118, 0.045 * side, 1.605), (0.014, 0.014, 0.018), EYE, head)
        parts.blob((0.115, 0.048 * side, 1.638), (0.016, 0.03, 0.008), HAIR, head,
                   rotation=(-14 * side, 0, 0))                      # eyebrow
        parts.blob((0.122, 0.038 * side, 1.532), (0.024, 0.045, 0.018), HAIR, head,
                   rotation=(-22 * side, 0, 0))                      # moustache

    if net:
        # Net: a long pole continuing past the right hand, a hoop, and a mesh bag.
        net = {"Net": 1.0}
        z = SHOULDER_Z
        parts.limb((0, -0.66, z), (0, NET_CENTRE.y + NET_RADIUS, z), 0.018, 0.016,
                   WOOD, net)

        def bag_point(i, level, around=12, levels=3):
            angle = 2 * math.pi * i / around
            curve = (level / levels) * math.pi / 2
            radius = NET_RADIUS * math.cos(curve)
            return NET_CENTRE + Vector((radius * math.cos(angle),
                                        radius * math.sin(angle),
                                        -0.42 * math.sin(curve)))

        for i in range(12):
            parts.limb(bag_point(i, 0), bag_point(i + 1, 0), 0.013, 0.013, METAL, net)
            for level in (1, 2):                                         # mesh rings
                parts.limb(bag_point(i, level), bag_point(i + 1, level),
                           0.005, 0.005, NETTING, net)
            for level in range(3):                                       # mesh strands
                parts.limb(bag_point(i, level), bag_point(i, level + 1),
                           0.005, 0.005, NETTING, net)

    arm.data.bones["Net"].use_deform = True
    return parts.to_object("FarmerProps", arm, paint)


def build_farmer(net=True):
    paint = tm.paint_material()
    paint.name = "Farmer_Paint"

    skin = tm.fuse_skin(sculpt_farmer())
    skin.name = "FarmerBody"
    paint_farmer(skin)
    skin.materials.append(paint)
    body = bpy.data.objects.new("FarmerBody", skin)
    bpy.context.collection.objects.link(body)

    arm = build_rig("Farmer", body, farmer_bones())
    build_props(arm, paint, net)
    return arm


# -------------------------------------------------------------- animation --
def swat(t):
    """1 while the net is raised, dropping to 0 at the bottom of the swing."""
    raised = 0.5 + 0.5 * math.cos(2 * math.pi * t)
    return raised ** 1.6


def farmer_pose(t):
    """Poses use (pitch, yaw, roll) - see set_pose in turkey_model.py."""
    w = 2 * math.pi * t * RUN_STRIDES
    raised = swat(t)
    lunge = 1 - raised
    pose = {
        "offset": Vector((0.18 * lunge, 0, 0)),
        "lift": -0.075 + 0.04 * math.cos(2 * w + 0.6),
        "Hips": (-0.20, -0.08 * math.sin(w), 0),            # leaning into the run
        "Spine": (-0.06 - 0.14 * lunge, 0.06 * math.sin(w), 0),
        "Chest": (-0.04 - 0.10 * lunge, 0.08 * math.sin(w), 0),
        "Neck": (0.12, 0, 0),
        "Head": (0.16 + 0.16 * lunge, -0.10, 0),            # eyes on the turkey
    }

    for side, s in SIDES:                                   # sprinting legs
        phase = w if s == "L" else w + math.pi
        bend = 0.25 + 0.62 * (1 + math.cos(phase + 0.4))    # heel kicks up behind
        pose[f"Thigh_{s}"] = (0.22 + 0.72 * math.sin(phase), 0, 0)
        pose[f"Shin_{s}"] = (-bend, 0, 0)
        pose[f"Foot_{s}"] = (0.25 * math.sin(phase) - 0.12, 0, 0)

    # Left arm pumps opposite the left leg.
    pose["UpperArm_L"] = (-0.75 * math.sin(w), 0, -1.22)
    pose["ForeArm_L"] = (0, -1.35 + 0.25 * math.sin(w), 0)

    # Right arm holds the net out ahead: raised high, then chopped down.
    height = 0.32 + 0.80 * raised
    pose["UpperArm_R"] = (0, 1.30, -height)
    pose["ForeArm_R"] = (0, 0.12, -0.25 * raised)
    pose["Net"] = (0, 0, -0.30 * raised)
    return pose


def turkey_pose(t):
    escape = 1 - swat(t)                                    # 1 as the net lands
    pose = tm.fly_pose((t * FLAPS) % 1.0)
    pose["offset"] = Vector((0.40 * escape, 0, 0.22 * escape))
    head = pose.get("Head", (0, 0, 0))
    pose["Head"] = (head[0], 0.35 * math.sin(2 * math.pi * t + 0.8), 0)  # glance back
    pose["Body"] = (pose["Body"][0] + 0.10 * escape, 0, 0)
    return pose


def bake_chase(arm, start, pose_at):
    """Bake one loop of posing plus steady travel along +X into a "Chase" action."""
    if not arm.animation_data:
        arm.animation_data_create()
    action = bpy.data.actions.new(f"Chase_{arm.name}")
    arm.animation_data.action = action

    for frame in range(1, LOOP_FRAMES + 2):
        pose = pose_at(((frame - 1) / LOOP_FRAMES) % 1.0)
        travel = Vector((SPEED * (frame - 1) / FPS, 0, 0))
        arm.location = Vector(start) + travel + pose.pop("offset", Vector())
        arm.keyframe_insert("location", frame=frame)
        tm.set_lift(arm, frame, pose.pop("lift", 0.0))
        for pbone in arm.pose.bones:
            if pbone.name != "Root":
                tm.set_pose(arm, pbone.name, frame, *pose.get(pbone.name, (0, 0, 0)))

    action.use_frame_range = True
    action.frame_start, action.frame_end = 1, LOOP_FRAMES + 1
    action.use_cyclic = True
    # Same track name on both characters, so exporters merge them into one clip.
    track = arm.animation_data.nla_tracks.new()
    track.name = "Chase"
    track.strips.new("Chase", 1, action)
    track.mute = True
    return action


# ---------------------------------------------------------------- scenery --
def flat_material(name, rgba, roughness=0.8):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = rgba
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = rgba
    bsdf.inputs["Roughness"].default_value = roughness
    return mat


def static_object(name, bm, mat):
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    for poly in mesh.polygons:
        poly.use_smooth = True
    mesh.materials.append(mat)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    return obj


def add_stick(bm, start, end, r_start, r_end, segments=8):
    """A lightweight tapered cylinder for scenery."""
    mat, length = tm.limb_matrix(start, end)
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segments, radius1=r_start,
                          radius2=r_end, depth=length, matrix=mat)


def build_scenery():
    """Everything repeats along X with a period that divides LOOP_DISTANCE."""
    x0, x1 = -3 * LOOP_DISTANCE, 4 * LOOP_DISTANCE

    bpy.ops.mesh.primitive_plane_add(size=1, location=((x0 + x1) / 2, 0, 0))
    ground = bpy.context.object
    ground.name = "Field"
    ground.scale = (x1 - x0 + 40, 120, 1)
    ground.data.materials.append(flat_material("Field_Grass", GRASS, 0.95))

    spacing = LOOP_DISTANCE / 6
    fence = bmesh.new()
    x = x0
    while x <= x1:
        add_stick(fence, (x, 2.4, 0), (x, 2.4, 0.95), 0.055, 0.05, 12)
        x += spacing
    for z in (0.40, 0.78):
        add_stick(fence, (x0, 2.4, z), (x1, 2.4, z), 0.03, 0.03)
    static_object("Fence", fence, flat_material("Fence_Wood", WOOD))

    # Grass tufts: a fixed scatter pattern repeated every half loop.
    pattern = [(0.3, -1.6), (1.1, 1.5), (1.9, -2.6), (2.4, 0.9), (3.0, -0.9),
               (0.8, 3.4), (2.7, 4.2), (1.5, -3.6), (3.3, 1.9)]
    period = LOOP_DISTANCE / 2
    tufts = bmesh.new()
    x = x0
    while x < x1:
        for dx, y in pattern:
            for lean_x, lean_y in ((0, 0), (0.05, 0.03), (-0.04, 0.04), (0.01, -0.05)):
                base = Vector((x + dx + lean_x * 0.6, y + lean_y * 0.6, 0))
                tip = base + Vector((lean_x, lean_y, 0.16 + abs(lean_x)))
                add_stick(tufts, base, tip, 0.016, 0.002, 5)
        x += period
    static_object("GrassTufts", tufts, flat_material("Grass_Tuft", TUFT))


def build_camera_and_light():
    scene = bpy.context.scene

    bpy.ops.object.light_add(type="SUN", location=(0, -4, 8))
    sun = bpy.context.object
    sun.name = "Sun"
    sun.data.energy = 4.0
    sun.rotation_euler = (math.radians(50), math.radians(8), math.radians(-25))

    world = scene.world or bpy.data.worlds.new("Sky")
    scene.world = world
    if not world.node_tree:
        world.use_nodes = True
    background = world.node_tree.nodes.get("Background")
    if background:
        background.inputs["Color"].default_value = SKY

    # The camera tracks alongside, keeping both characters in frame.
    bpy.ops.object.camera_add()
    cam = bpy.context.object
    cam.name = "ChaseCamera"
    cam.data.lens = 35
    aim = Vector((1.4, 0, 1.2))
    offset = Vector((2.4, -6.2, 1.6))
    cam.rotation_euler = (aim - offset).to_track_quat("-Z", "Y").to_euler()
    for frame in range(1, LOOP_FRAMES + 2):
        cam.location = offset + Vector((SPEED * (frame - 1) / FPS, 0, 0))
        cam.keyframe_insert("location", frame=frame)
    scene.camera = cam


# ------------------------------------------------------------------- build --
def build_scene():
    if CLEAR_SCENE:
        bpy.ops.object.select_all(action="SELECT")
        bpy.ops.object.delete()

    tm.CLEAR_SCENE = False
    turkey = tm.build_turkey()
    turkey.scale = (TURKEY_SCALE,) * 3
    farmer = build_farmer()

    bake_chase(farmer, (0, 0, 0), farmer_pose)
    bake_chase(turkey, TURKEY_LEAD, turkey_pose)

    build_scenery()
    build_camera_and_light()

    scene = bpy.context.scene
    scene.render.fps = FPS
    scene.frame_start, scene.frame_end = 1, LOOP_FRAMES
    scene.frame_set(1)
    tm.set_active(farmer)
    return farmer, turkey


if __name__ == "__main__":
    build_scene()
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if "--export" in args:
        path = args[args.index("--export") + 1]
        tm.export(path)
