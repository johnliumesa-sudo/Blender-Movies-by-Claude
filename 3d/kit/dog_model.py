"""
Build a stylized, rigged, and animated 3D dog in Blender.

Run inside Blender:   Scripting tab > Open > dog_model.py > Run Script, then
                      press Space to play the walk cycle.
Or from a terminal:   blender --python dog_model.py
Headless + export:    blender --background --python dog_model.py -- --export dog.glb

What it makes
  * "DogBody"  - one seamless skin. The body is sculpted from overlapping
                 shapes that are fused and smoothed, so there are no seams.
  * "Dog"      - an armature (skeleton) that deforms the skin.
  * Animations - looping actions "Walk", "Run", and "Idle". Walk is active;
                 switch in the Dope Sheet > Action Editor. All three are also
                 stored as NLA tracks so .glb / .fbx exports include them.

The dog faces +X and stands on the ground plane (Z = 0), about 1 unit tall.
Move, rotate, or scale the "Dog" armature to place the whole model.
"""

import math
import sys

import bmesh
import bpy
from mathutils import Matrix, Quaternion, Vector

# ---------------------------------------------------------------- settings --
COAT = (0.72, 0.45, 0.20, 1.0)      # main fur colour (RGBA)
BELLY = (0.93, 0.84, 0.68, 1.0)     # muzzle, chest, paws, tail tip
EARS = (0.42, 0.24, 0.10, 1.0)      # ears are a shade darker
DARK = (0.03, 0.025, 0.02, 1.0)     # nose, eyes
TONGUE = (0.9, 0.35, 0.4, 1.0)
COLLAR = (0.75, 0.08, 0.08, 1.0)
TAG = (0.95, 0.75, 0.20, 1.0)

VOXEL_SIZE = 0.011                  # skin resolution (smaller = finer, slower)
BLEND = 14                          # how strongly shapes melt into each other
FPS = 24
CLEAR_SCENE = True                  # delete existing objects first

SIDES = ((1, "L"), (-1, "R"))       # +Y is the dog's left


# ------------------------------------------------------------ body sculpt --
def add_blob(bm, location, scale, rotation=(0, 0, 0)):
    """Add an ellipsoid to the sculpt."""
    rot = Matrix.Identity(4)
    for axis, angle in zip("XYZ", rotation):
        rot = Matrix.Rotation(math.radians(angle), 4, axis) @ rot
    mat = Matrix.Translation(location) @ rot @ Matrix.Diagonal((*scale, 1.0))
    bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=12, radius=1.0,
                              matrix=mat)


def add_limb(bm, start, end, r_start, r_end):
    """Add a tapered capsule running from `start` to `end`."""
    start, end = Vector(start), Vector(end)
    axis = end - start
    mat = (Matrix.Translation((start + end) / 2)
           @ axis.to_track_quat("Z", "Y").to_matrix().to_4x4())
    bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=r_start,
                          radius2=r_end, depth=axis.length, matrix=mat)
    add_blob(bm, start, (r_start,) * 3)
    add_blob(bm, end, (r_end,) * 3)


def sculpt_body():
    """Overlapping shapes that get fused into a single skin afterwards."""
    bm = bmesh.new()

    # Torso: barrel chest at the front, slimmer hips at the back.
    add_blob(bm, (0.22, 0, 0.57), (0.30, 0.21, 0.23))
    add_blob(bm, (-0.05, 0, 0.56), (0.40, 0.195, 0.205))
    add_blob(bm, (-0.32, 0, 0.57), (0.24, 0.195, 0.215))

    # Neck and head.
    add_limb(bm, (0.32, 0, 0.64), (0.57, 0, 0.88), 0.17, 0.13)
    add_blob(bm, (0.62, 0, 0.93), (0.19, 0.17, 0.17))
    add_blob(bm, (0.79, 0, 0.875), (0.15, 0.105, 0.095))      # muzzle
    add_blob(bm, (0.76, 0, 0.825), (0.11, 0.08, 0.05))        # jaw

    for side, _ in SIDES:
        add_blob(bm, (0.74, 0.08 * side, 1.015), (0.05, 0.045, 0.035))  # brow
        add_blob(bm, (0.58, 0.175 * side, 0.92), (0.085, 0.04, 0.16),
                 rotation=(-16 * side, 10, 0))                           # ear

        y = 0.13 * side                                       # front leg
        add_blob(bm, (0.26, y, 0.50), (0.12, 0.09, 0.16))
        add_limb(bm, (0.27, y, 0.48), (0.25, y, 0.25), 0.075, 0.058)
        add_limb(bm, (0.25, y, 0.25), (0.27, y, 0.07), 0.058, 0.052)
        add_blob(bm, (0.31, y, 0.045), (0.085, 0.065, 0.045))

        y = 0.12 * side                                       # hind leg
        add_blob(bm, (-0.33, y, 0.47), (0.15, 0.09, 0.19), rotation=(0, -15, 0))
        add_limb(bm, (-0.30, y, 0.42), (-0.40, y, 0.23), 0.085, 0.055)
        add_limb(bm, (-0.40, y, 0.23), (-0.36, y, 0.07), 0.055, 0.05)
        add_blob(bm, (-0.32, y, 0.045), (0.085, 0.065, 0.045))

    # Tail curving upward.
    tail = [(-0.50, 0, 0.63), (-0.66, 0, 0.74), (-0.74, 0, 0.88), (-0.75, 0, 1.00)]
    radii = [0.065, 0.052, 0.042, 0.032]
    for i in range(3):
        add_limb(bm, tail[i], tail[i + 1], radii[i], radii[i + 1])

    mesh = bpy.data.meshes.new("DogSculpt")
    bm.to_mesh(mesh)
    bm.free()
    return mesh


def fuse_skin(sculpt_mesh):
    """Fuse the sculpt into one watertight surface and melt the creases."""
    temp = bpy.data.objects.new("DogSculpt", sculpt_mesh)
    bpy.context.collection.objects.link(temp)

    remesh = temp.modifiers.new("Fuse", "REMESH")
    remesh.mode = "VOXEL"
    remesh.voxel_size = VOXEL_SIZE
    remesh.adaptivity = 0.0
    smooth = temp.modifiers.new("Blend", "SMOOTH")
    smooth.factor = 0.5
    smooth.iterations = BLEND

    depsgraph = bpy.context.evaluated_depsgraph_get()
    skin = bpy.data.meshes.new_from_object(temp.evaluated_get(depsgraph))
    skin.name = "DogBody"
    bpy.data.objects.remove(temp)
    bpy.data.meshes.remove(sculpt_mesh)

    # Smoothing shrinks the surface a little; rest the paws back on Z = 0.
    lowest = min(v.co.z for v in skin.vertices)
    skin.transform(Matrix.Translation((0, 0, -lowest)))
    for poly in skin.polygons:
        poly.use_smooth = True
    return skin


def smoothstep(edge0, edge1, x):
    t = min(max((x - edge0) / (edge1 - edge0), 0.0), 1.0)
    return t * t * (3 - 2 * t)


def paint_coat(mesh):
    """Soft colour markings stored as a vertex colour attribute."""
    def patch(co, centre, radii):
        d = math.sqrt(sum(((co[i] - centre[i]) / radii[i]) ** 2 for i in range(3)))
        return 1.0 - smoothstep(0.85, 1.15, d)

    colours = []
    for v in mesh.vertices:
        co = v.co
        light = max(
            patch(co, (0.84, 0, 0.85), (0.15, 0.13, 0.10)),      # muzzle
            patch(co, (0.42, 0, 0.47), (0.15, 0.15, 0.20)),      # chest
            patch(co, (-0.75, 0, 1.00), (0.10, 0.10, 0.11)),     # tail tip
            1.0 - smoothstep(0.07, 0.13, co.z),                  # socks
        )
        ear = max(patch(co, (0.58, 0.185 * s, 0.90), (0.11, 0.07, 0.19))
                  for s, _ in SIDES)
        rgba = Vector(COAT).lerp(Vector(EARS), ear).lerp(Vector(BELLY), light)
        colours.extend(rgba)

    attr = mesh.color_attributes.new("Coat", "FLOAT_COLOR", "POINT")
    attr.data.foreach_set("color", colours)
    mesh.color_attributes.active_color = attr
    mesh.color_attributes.render_color_index = 0


# --------------------------------------------------------------- materials --
def material(name, rgba, roughness=0.6, metallic=0.0, vertex_colours=None):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = rgba
    mat.use_nodes = True
    tree = mat.node_tree
    bsdf = tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = rgba
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if vertex_colours:
        node = tree.nodes.new("ShaderNodeVertexColor")
        node.layer_name = vertex_colours
        node.location = (-300, 300)
        tree.links.new(node.outputs["Color"], bsdf.inputs["Base Color"])
    return mat


# -------------------------------------------------------------------- rig --
def bone_layout():
    """name -> (head, tail, parent, connected, deforms)"""
    bones = {
        "Root":  ((0, 0, 0), (0, 0.25, 0), None, False, False),
        "Hips":  ((-0.44, 0, 0.60), (-0.20, 0, 0.60), "Root", False, True),
        "Spine": ((-0.20, 0, 0.60), (0.08, 0, 0.60), "Hips", True, True),
        "Chest": ((0.08, 0, 0.60), (0.32, 0, 0.64), "Spine", True, True),
        "Neck":  ((0.32, 0, 0.64), (0.56, 0, 0.88), "Chest", True, True),
        "Head":  ((0.56, 0, 0.88), (0.88, 0, 0.88), "Neck", True, True),
        "Tail1": ((-0.50, 0, 0.63), (-0.66, 0, 0.74), "Hips", False, True),
        "Tail2": ((-0.66, 0, 0.74), (-0.74, 0, 0.88), "Tail1", True, True),
        "Tail3": ((-0.74, 0, 0.88), (-0.75, 0, 1.02), "Tail2", True, True),
    }
    for side, s in SIDES:
        bones[f"Ear_{s}"] = ((0.58, 0.15 * side, 1.03),
                             (0.58, 0.20 * side, 0.78), "Head", False, True)
        y = 0.13 * side
        bones[f"FrontUpper_{s}"] = ((0.27, y, 0.52), (0.25, y, 0.25),
                                    "Chest", False, True)
        bones[f"FrontLower_{s}"] = ((0.25, y, 0.25), (0.27, y, 0.07),
                                    f"FrontUpper_{s}", True, True)
        bones[f"FrontPaw_{s}"] = ((0.27, y, 0.07), (0.38, y, 0.02),
                                  f"FrontLower_{s}", True, True)
        y = 0.12 * side
        bones[f"HindUpper_{s}"] = ((-0.30, y, 0.50), (-0.40, y, 0.23),
                                   "Hips", False, True)
        bones[f"HindLower_{s}"] = ((-0.40, y, 0.23), (-0.36, y, 0.07),
                                   f"HindUpper_{s}", True, True)
        bones[f"HindPaw_{s}"] = ((-0.36, y, 0.07), (-0.25, y, 0.02),
                                 f"HindLower_{s}", True, True)
    return bones


def set_active(obj, *also_selected):
    bpy.context.view_layer.update()
    for o in bpy.context.view_layer.objects:
        if o:
            o.select_set(False)
    for o in (*also_selected, obj):
        o.select_set(True)
    bpy.context.view_layer.objects.active = obj


def build_rig(body):
    data = bpy.data.armatures.new("DogRig")
    arm = bpy.data.objects.new("Dog", data)
    bpy.context.collection.objects.link(arm)
    data.display_type = "STICK"

    set_active(arm)
    bpy.ops.object.mode_set(mode="EDIT")
    for name, (head, tail, parent, connected, deforms) in bone_layout().items():
        bone = data.edit_bones.new(name)
        bone.head, bone.tail = head, tail
        bone.use_deform = deforms
        if parent:
            bone.parent = data.edit_bones[parent]
            bone.use_connect = connected
    bpy.ops.object.mode_set(mode="OBJECT")

    # Skin the body to the skeleton with automatic weights.
    set_active(arm, body)
    bpy.ops.object.parent_set(type="ARMATURE_AUTO")
    if not any(v.groups for v in body.data.vertices):
        bpy.ops.object.parent_set(type="ARMATURE_ENVELOPE")
    return arm


def attach(obj, arm, bone_name):
    """Rigidly attach an object (eye, nose, collar...) to a bone."""
    world = obj.matrix_world.copy()
    bone = arm.data.bones[bone_name]
    obj.parent = arm
    obj.parent_type = "BONE"
    obj.parent_bone = bone_name
    # A bone-parented object hangs off the bone's tail.
    bone_tail = (arm.matrix_world @ bone.matrix_local
                 @ Matrix.Translation((0, bone.length, 0)))
    obj.matrix_parent_inverse = bone_tail.inverted()
    obj.matrix_world = world


def add_detail(name, mat, arm, bone, location, scale=(1, 1, 1),
               rotation=(0, 0, 0), kind="sphere", **kwargs):
    rot = [math.radians(a) for a in rotation]
    if kind == "sphere":
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16,
                                             location=location, rotation=rot)
    elif kind == "torus":
        bpy.ops.mesh.primitive_torus_add(location=location, rotation=rot,
                                         major_segments=64, minor_segments=16,
                                         **kwargs)
    elif kind == "disc":
        bpy.ops.mesh.primitive_cylinder_add(location=location, rotation=rot,
                                            vertices=32, **kwargs)
    obj = bpy.context.object
    obj.name = obj.data.name = name
    obj.scale = scale
    obj.data.materials.append(mat)
    if kind != "disc":
        for poly in obj.data.polygons:
            poly.use_smooth = True
    bpy.context.view_layer.update()
    attach(obj, arm, bone)
    return obj


# -------------------------------------------------------------- animation --
def set_pose(arm, name, frame, pitch=0.0, yaw=0.0, roll=0.0):
    """Rotate a bone using the dog's own axes, whatever the bone's direction.

    pitch: nose/toes up or leg swinging forward.  yaw: turn toward the dog's
    left.  roll: lean toward the dog's right.  Angles are in radians.
    """
    pbone = arm.pose.bones[name]
    rest = pbone.bone.matrix_local.to_3x3()
    turn = (Quaternion((0, 0, 1), yaw) @ Quaternion((0, 1, 0), -pitch)
            @ Quaternion((1, 0, 0), roll)).to_matrix()
    pbone.rotation_quaternion = (rest.inverted() @ turn @ rest).to_quaternion()
    pbone.keyframe_insert("rotation_quaternion", frame=frame)


def set_lift(arm, frame, height):
    root = arm.pose.bones["Root"]
    rest = root.bone.matrix_local.to_3x3()
    root.location = rest.inverted() @ Vector((0, 0, height))
    root.keyframe_insert("location", frame=frame)


def make_action(arm, name, frames, pose_at):
    """Bake `pose_at(t)` (t runs 0..1 over one loop) into a looping action.

    pose_at returns {bone_name: (pitch, yaw, roll), "lift": height}.
    """
    action = bpy.data.actions.new(name)
    arm.animation_data.action = action
    for frame in range(1, frames + 2):          # last key repeats the first
        pose = pose_at((frame - 1) / frames)
        set_lift(arm, frame, pose.pop("lift", 0.0))
        for pbone in arm.pose.bones:
            if pbone.name != "Root":
                set_pose(arm, pbone.name, frame, *pose.get(pbone.name, (0, 0, 0)))
    action.use_frame_range = True
    action.frame_start, action.frame_end = 1, frames + 1
    action.use_cyclic = True
    return action


def leg_cycle(pose, t, offsets, stride, duty, lift_amount):
    """Fill in the four legs. `duty` is the share of the loop a paw is down."""
    for leg, offset in offsets.items():
        p = (t + offset) % 1.0
        if p < duty:                             # paw on the ground, pushing back
            swing, lift = stride * (1 - 2 * p / duty), 0.0
        else:                                    # paw in the air, reaching forward
            u = (p - duty) / (1 - duty)
            swing = stride * (-1 + 2 * (1 - math.cos(math.pi * u)) / 2)
            lift = math.sin(math.pi * u) * lift_amount
        if leg.startswith("Front"):
            upper = swing * 0.9 + lift * 0.35
            lower = -lift * 1.1                  # wrist folds back
        else:
            upper = swing * 0.8 - lift * 0.15
            lower = lift * 0.9                   # hock folds forward
        side = leg[-1]
        part = leg[:-2]
        pose[f"{part}Upper_{side}"] = (upper, 0, 0)
        pose[f"{part}Lower_{side}"] = (lower, 0, 0)
        pose[f"{part}Paw_{side}"] = (-(upper + lower) - lift * 0.6, 0, 0)


def walk_pose(t):
    w = 2 * math.pi * t
    pose = {"lift": -0.006 - 0.006 * math.cos(2 * w)}
    leg_cycle(pose, t, {"Hind_L": 0.0, "Front_L": 0.25,
                        "Hind_R": 0.5, "Front_R": 0.75},
              stride=0.34, duty=0.62, lift_amount=0.75)
    pose["Hips"] = (0, 0.05 * math.sin(w), 0.03 * math.sin(w))
    pose["Spine"] = (0, -0.05 * math.sin(w), -0.02 * math.sin(w))
    pose["Chest"] = (0, -0.03 * math.sin(w + 1.5), 0)
    pose["Neck"] = (0.05 * math.sin(2 * w), 0.03 * math.sin(w + 1.5), 0)
    pose["Head"] = (-0.05 * math.sin(2 * w - 0.6), 0, 0.03 * math.sin(w))
    for i in range(3):                           # wag travels down the tail
        pose[f"Tail{i + 1}"] = (0, 0.22 * math.sin(2 * w - 0.7 * i), 0)
    flop = 0.07 + 0.07 * math.sin(2 * w - 1.2)
    pose["Ear_L"], pose["Ear_R"] = (0, 0, flop), (0, 0, -flop)
    return pose


def run_pose(t):
    w = 2 * math.pi * t
    pose = {"lift": 0.03 * math.sin(w + 0.4)}
    leg_cycle(pose, t, {"Front_L": 0.0, "Front_R": 0.12,
                        "Hind_L": 0.50, "Hind_R": 0.62},
              stride=0.62, duty=0.38, lift_amount=1.0)
    pose["Hips"] = (-0.10 * math.sin(w), 0, 0)   # spine bunches and stretches
    pose["Spine"] = (0.09 * math.sin(w), 0, 0)
    pose["Chest"] = (0.07 * math.sin(w), 0, 0)
    pose["Neck"] = (-0.10 * math.sin(w) - 0.08, 0, 0)
    pose["Head"] = (-0.06 * math.sin(w - 0.5), 0, 0)
    for i in range(3):
        pose[f"Tail{i + 1}"] = (-0.25 + 0.15 * math.sin(w - 0.8 * i), 0, 0)
    flop = 0.22 + 0.2 * math.sin(w - 1.5)
    pose["Ear_L"], pose["Ear_R"] = (0, 0, flop), (0, 0, -flop)
    return pose


def idle_pose(t):
    w = 2 * math.pi * t
    pose = {"lift": 0.004 * math.sin(2 * w)}     # breathing
    pose["Chest"] = (0.015 * math.sin(2 * w), 0, 0)
    pose["Neck"] = (0.03 * math.sin(w), 0.12 * math.sin(w), 0)
    pose["Head"] = (0.02 * math.sin(8 * w), 0.10 * math.sin(w - 0.4),
                    0.14 * math.sin(w - 0.8))    # panting + curious head tilt
    pose["Hips"] = (0, 0.03 * math.sin(6 * w), 0)
    for i in range(3):                           # happy tail wag
        pose[f"Tail{i + 1}"] = (0, 0.42 * math.sin(6 * w - 0.8 * i), 0)
    twitch = 0.05 * math.sin(w - 1.2)
    pose["Ear_L"], pose["Ear_R"] = (0, 0, 0.04 + twitch), (0, 0, -0.04 + twitch)
    return pose


def animate(arm):
    arm.animation_data_create()
    actions = [
        make_action(arm, "Idle", 72, idle_pose),
        make_action(arm, "Run", 12, run_pose),
        make_action(arm, "Walk", 24, walk_pose),
    ]
    # Keep every action as a muted NLA track so exporters pick them all up.
    for action in actions:
        track = arm.animation_data.nla_tracks.new()
        track.name = action.name
        track.strips.new(action.name, 1, action)
        track.mute = True

    walk = actions[-1]
    arm.animation_data.action = walk             # Walk plays by default
    scene = bpy.context.scene
    scene.render.fps = FPS
    scene.frame_start, scene.frame_end = 1, int(walk.frame_end) - 1
    scene.frame_set(1)


# ------------------------------------------------------------------- build --
def build_dog():
    if CLEAR_SCENE:
        bpy.ops.object.select_all(action="SELECT")
        bpy.ops.object.delete()

    # One seamless skin.
    skin = fuse_skin(sculpt_body())
    paint_coat(skin)
    skin.materials.append(material("Dog_Coat", COAT, 0.8, vertex_colours="Coat"))
    body = bpy.data.objects.new("DogBody", skin)
    bpy.context.collection.objects.link(body)

    arm = build_rig(body)

    # Rigid details that ride along with the head and neck.
    dark = material("Dog_Dark", DARK, roughness=0.2)
    add_detail("Nose", dark, arm, "Head", (0.925, 0, 0.895),
               (0.036, 0.046, 0.034))
    add_detail("Tongue", material("Dog_Tongue", TONGUE, 0.4), arm, "Head",
               (0.845, 0, 0.775), (0.06, 0.035, 0.012), rotation=(0, 25, 0))
    for side, s in SIDES:
        add_detail(f"Eye_{s}", dark, arm, "Head", (0.762, 0.082 * side, 0.965),
                   (0.031, 0.027, 0.034))
    add_detail("Collar", material("Dog_Collar", COLLAR, 0.5), arm, "Neck",
               (0.45, 0, 0.765), rotation=(0, 43, 0), kind="torus",
               major_radius=0.148, minor_radius=0.022)
    add_detail("Tag", material("Dog_Tag", TAG, 0.3, metallic=1.0), arm, "Neck",
               (0.572, 0, 0.635), rotation=(0, 60, 0), kind="disc",
               radius=0.035, depth=0.01)

    animate(arm)
    set_active(arm)
    return arm


def export(path):
    """Export by extension. .glb/.gltf/.fbx/.blend keep the rig and animations;
    .obj/.stl are static meshes only."""
    ext = path.lower().rsplit(".", 1)[-1]
    if ext in ("glb", "gltf"):
        bpy.ops.export_scene.gltf(filepath=path, export_apply=False,
                                  export_animations=True,
                                  export_animation_mode="NLA_TRACKS")
    elif ext == "fbx":
        bpy.ops.export_scene.fbx(filepath=path, add_leaf_bones=False,
                                 bake_anim_use_nla_strips=True)
    elif ext == "obj":
        bpy.ops.wm.obj_export(filepath=path, apply_modifiers=True)
    elif ext == "stl":
        bpy.ops.wm.stl_export(filepath=path, apply_modifiers=True)
    elif ext == "blend":
        bpy.ops.wm.save_as_mainfile(filepath=path)
    else:
        raise SystemExit(f"Unsupported export format: .{ext}")
    print(f"Exported dog to {path}")


if __name__ == "__main__":
    build_dog()
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if "--export" in args:
        export(args[args.index("--export") + 1])
