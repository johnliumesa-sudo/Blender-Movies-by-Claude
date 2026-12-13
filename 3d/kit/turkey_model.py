"""
Build a stylized, rigged, and animated flying turkey in Blender.

Run inside Blender:   Scripting tab > Open > turkey_model.py > Run Script, then
                      press Space to play the flapping loop.
Or from a terminal:   blender --python turkey_model.py
Headless + export:    blender --background --python turkey_model.py -- --export turkey.glb

What it makes
  * "TurkeyBody"     - one seamless skin for the body, neck, head and thighs.
  * "TurkeyFeathers" - layered wing and tail-fan feathers, legs, beak, snood,
                       wattle and eyes, all skinned to the same skeleton.
  * "Turkey"         - the armature (skeleton).
  * Animations       - looping actions "Fly" (flapping) and "Glide". Fly is
                       active; switch in the Dope Sheet > Action Editor. Both
                       are also stored as NLA tracks so .glb / .fbx exports
                       include them.

The turkey faces +X and flies about 1 unit above the ground plane (Z = 0).
Move, rotate, or scale the "Turkey" armature to place the whole model.
"""

import math
import sys

import bmesh
import bpy
from mathutils import Matrix, Quaternion, Vector

# ---------------------------------------------------------------- settings --
BODY = (0.17, 0.09, 0.045, 1.0)       # dark bronze body
BREAST = (0.30, 0.15, 0.06, 1.0)      # coppery sheen on the breast
NECK = (0.72, 0.10, 0.08, 1.0)        # bare red neck, snood and wattle
HEAD = (0.42, 0.60, 0.80, 1.0)        # bare blue head
BEAK = (0.85, 0.68, 0.38, 1.0)
LEGS = (0.80, 0.42, 0.33, 1.0)
EYE = (0.02, 0.02, 0.02, 1.0)
EYE_WHITE = (0.95, 0.95, 0.95, 1.0)
FEATHER_BROWN = (0.33, 0.17, 0.065, 1.0)
FEATHER_DARK = (0.06, 0.035, 0.025, 1.0)
FEATHER_TIP = (0.88, 0.74, 0.50, 1.0)   # cream tips on the tail fan
FEATHER_BAR = (0.85, 0.82, 0.74, 1.0)   # white barring on the flight feathers
COVERT = (0.40, 0.20, 0.07, 1.0)

SNOOD = True                        # False: no snood or wattle (for other kinds of bird)
TAIL_SIZE = 1.0                     # length of the tail fan
VOXEL_SIZE = 0.011                  # skin resolution (smaller = finer, slower)
BLEND = 14                          # how strongly body shapes melt together
FPS = 24
CLEAR_SCENE = True                  # delete existing objects first

SIDES = ((1, "L"), (-1, "R"))       # +Y is the turkey's left
TAIL_PIVOT = Vector((-0.30, 0, 1.03))
TAIL_TILT = math.radians(52)        # how far the fan leans back from upright


def smoothstep(edge0, edge1, x):
    t = min(max((x - edge0) / (edge1 - edge0), 0.0), 1.0)
    return t * t * (3 - 2 * t)


def mix(a, b, t):
    return Vector(a).lerp(Vector(b), t)


# ------------------------------------------------------------ body sculpt --
def blob_matrix(location, scale, rotation=(0, 0, 0)):
    rot = Matrix.Identity(4)
    for axis, angle in zip("XYZ", rotation):
        rot = Matrix.Rotation(math.radians(angle), 4, axis) @ rot
    return Matrix.Translation(location) @ rot @ Matrix.Diagonal((*scale, 1.0))


def limb_matrix(start, end):
    start, end = Vector(start), Vector(end)
    axis = end - start
    return (Matrix.Translation((start + end) / 2)
            @ axis.to_track_quat("Z", "Y").to_matrix().to_4x4()), axis.length


def add_blob(bm, location, scale, rotation=(0, 0, 0)):
    bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=12, radius=1.0,
                              matrix=blob_matrix(location, scale, rotation))


def add_limb(bm, start, end, r_start, r_end):
    mat, length = limb_matrix(start, end)
    bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=r_start,
                          radius2=r_end, depth=length, matrix=mat)
    add_blob(bm, start, (r_start,) * 3)
    add_blob(bm, end, (r_end,) * 3)


def sculpt_body():
    """Overlapping shapes that get fused into a single skin afterwards."""
    bm = bmesh.new()
    add_blob(bm, (-0.02, 0, 1.00), (0.36, 0.26, 0.27))        # body
    add_blob(bm, (0.16, 0, 0.95), (0.26, 0.23, 0.23))         # breast
    add_blob(bm, (-0.28, 0, 1.03), (0.16, 0.16, 0.14))        # rump

    add_limb(bm, (0.26, 0, 1.05), (0.42, 0, 1.18), 0.105, 0.072)   # neck
    add_limb(bm, (0.42, 0, 1.18), (0.58, 0, 1.28), 0.072, 0.058)
    add_blob(bm, (0.68, 0, 1.31), (0.088, 0.072, 0.072))           # head

    for side, _ in SIDES:
        add_blob(bm, (0.08, 0.19 * side, 1.09), (0.13, 0.09, 0.075))  # shoulder
        y = 0.11 * side                                               # thigh
        add_limb(bm, (-0.04, y, 0.88), (-0.19, y, 0.71), 0.095, 0.05)

    mesh = bpy.data.meshes.new("TurkeySculpt")
    bm.to_mesh(mesh)
    bm.free()
    return mesh


def fuse_skin(sculpt_mesh):
    """Fuse the sculpt into one watertight surface and melt the creases."""
    temp = bpy.data.objects.new("TurkeySculpt", sculpt_mesh)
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
    skin.name = "TurkeyBody"
    bpy.data.objects.remove(temp)
    bpy.data.meshes.remove(sculpt_mesh)
    for poly in skin.polygons:
        poly.use_smooth = True
    return skin


def segment_distance(p, a, b):
    a, b = Vector(a), Vector(b)
    t = min(max((p - a).dot(b - a) / (b - a).length_squared, 0.0), 1.0)
    return (p - (a + (b - a) * t)).length


def paint_body(mesh):
    """Soft colour regions stored as a vertex colour attribute."""
    colours = []
    for v in mesh.vertices:
        co = v.co
        breast = 1.0 - smoothstep(0.7, 1.2, math.sqrt(
            ((co.x - 0.26) / 0.22) ** 2 + (co.y / 0.24) ** 2
            + ((co.z - 0.90) / 0.22) ** 2))
        neck = 1.0 - smoothstep(0.075, 0.12, segment_distance(
            co, (0.42, 0, 1.17), (0.64, 0, 1.30)))
        head = 1.0 - smoothstep(0.075, 0.12, (co - Vector((0.70, 0, 1.325))).length)
        rgba = mix(mix(mix(BODY, BREAST, breast), NECK, neck), HEAD, head)
        colours.extend(rgba)

    attr = mesh.color_attributes.new("Paint", "FLOAT_COLOR", "POINT")
    attr.data.foreach_set("color", colours)
    mesh.color_attributes.active_color = attr
    mesh.color_attributes.render_color_index = 0


# ------------------------------------------------ feathers, legs and face --
_TEMPLATES = {}


def shape_template(kind, segments, rings=0):
    """Vertices and faces of a unit sphere or unit cylinder, built only once."""
    key = (kind, segments, rings)
    if key not in _TEMPLATES:
        bm = bmesh.new()
        if kind == "sphere":
            bmesh.ops.create_uvsphere(bm, u_segments=segments, v_segments=rings,
                                      radius=1.0)
        else:
            bmesh.ops.create_cone(bm, cap_ends=True, segments=segments,
                                  radius1=1.0, radius2=1.0, depth=1.0)
        bm.verts.index_update()
        _TEMPLATES[key] = ([v.co.copy() for v in bm.verts],
                           [[v.index for v in f.verts] for f in bm.faces])
        bm.free()
    return _TEMPLATES[key]


class Parts:
    """Collects shapes that carry their own colour and bone weights.

    colour:  an RGBA tuple, or a function of u (0 at the root of the shape,
             1 at its tip) returning RGBA.
    weights: {bone: weight}, or a function of the vertex position returning one.

    Shapes are stamped from templates into plain lists and turned into a mesh
    in one go, which keeps the build fast even with hundreds of pieces.
    """

    def __init__(self):
        self.verts, self.faces, self.colours, self.weights = [], [], [], []

    def _stamp(self, template, place, colour, weights):
        """place(local) -> (world position, u along the shape)."""
        coords, faces = template
        base = len(self.verts)
        for local in coords:
            co, u = place(local)
            self.verts.append(co)
            self.colours.extend(colour(min(max(u, 0.0), 1.0))
                                if callable(colour) else colour)
            self.weights.append(weights(co) if callable(weights) else weights)
        self.faces.extend([base + i for i in face] for face in faces)

    def _sphere(self, matrix, colour, weights, segments=16, rings=10):
        self._stamp(shape_template("sphere", segments, rings),
                    lambda p: (matrix @ p, p.x * 0.5 + 0.5), colour, weights)

    def blob(self, location, scale, colour, weights, rotation=(0, 0, 0)):
        self._sphere(blob_matrix(location, scale, rotation), colour, weights)

    def limb(self, start, end, r_start, r_end, colour, weights):
        mat, length = limb_matrix(start, end)

        def place(p):
            r = r_start if p.z < 0 else r_end
            return mat @ Vector((p.x * r, p.y * r, p.z * length)), p.z + 0.5

        self._stamp(shape_template("cylinder", 16), place, colour, weights)
        self.blob(start, (r_start,) * 3, colour, weights)
        self.blob(end, (r_end,) * 3, colour, weights)

    def feather(self, root, direction, normal, length, width, colour, weights):
        """A flat, leaf-shaped feather growing from `root` along `direction`."""
        d = Vector(direction).normalized()
        n = Vector(normal).normalized()
        side = n.cross(d).normalized()
        mat = Matrix((d * (length / 2), side * (width / 2), n * 0.009)
                     ).transposed().to_4x4()
        mat.translation = Vector(root) + d * (length / 2)
        self._sphere(mat, colour, weights, segments=12, rings=8)

    def to_object(self, name, arm, mat):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(self.verts, [], self.faces)
        mesh.update()
        mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
        attr = mesh.color_attributes.new("Paint", "FLOAT_COLOR", "POINT")
        attr.data.foreach_set("color", self.colours)
        mesh.color_attributes.active_color = attr
        mesh.color_attributes.render_color_index = 0
        mesh.materials.append(mat)

        obj = bpy.data.objects.new(name, mesh)
        bpy.context.collection.objects.link(obj)
        batches = {}                             # (bone, weight) -> vertex indices
        for index, weights in enumerate(self.weights):
            for bone, weight in weights.items():
                if weight > 0.001:
                    batches.setdefault((bone, round(weight, 4)), []).append(index)
        for (bone, weight), indices in batches.items():
            group = obj.vertex_groups.get(bone) or obj.vertex_groups.new(name=bone)
            group.add(indices, weight, "REPLACE")
        obj.parent = arm
        obj.modifiers.new("Armature", "ARMATURE").object = arm
        return obj


def tail_feather_colour(u):
    bar = smoothstep(0.1, 0.6, math.sin(u * 40))
    c = mix(FEATHER_BROWN, FEATHER_DARK, bar)
    c = mix(c, FEATHER_DARK, smoothstep(0.66, 0.72, u))      # black band
    return mix(c, FEATHER_TIP, smoothstep(0.86, 0.90, u))    # pale tip


def flight_feather_colour(u):
    bar = smoothstep(0.3, 0.7, math.sin(u * 30 + 1.0)) * smoothstep(0.15, 0.3, u)
    return mix(FEATHER_DARK, FEATHER_BAR, bar)


def covert_colour(u):
    return mix(COVERT, FEATHER_DARK, smoothstep(0.8, 0.92, u))


def wing_arm_x(y):
    """Leading edge of the wing: shoulder, elbow (back), wrist (forward), tip."""
    points = [(0.18, 0.10), (0.45, 0.04), (0.70, 0.12), (0.95, 0.06)]
    for (y0, x0), (y1, x1) in zip(points, points[1:]):
        if y <= y1:
            return x0 + (x1 - x0) * (y - y0) / (y1 - y0)
    return points[-1][1]


def wing_weights(side_name):
    def weights(co):
        y = abs(co.y) if isinstance(co, Vector) else abs(co)
        a, b = smoothstep(0.38, 0.54, y), smoothstep(0.64, 0.80, y)
        return {f"Wing1_{side_name}": 1 - a, f"Wing2_{side_name}": a * (1 - b),
                f"Wing3_{side_name}": a * b}
    return weights


def build_wing(parts, side, s):
    weights = wing_weights(s)
    z = 1.10

    # Feathered arm along the leading edge.
    spans = [0.18, 0.45, 0.70, 0.95]
    radii = [0.045, 0.034, 0.026, 0.015]
    for i in range(3):
        parts.limb((wing_arm_x(spans[i]), spans[i] * side, z),
                   (wing_arm_x(spans[i + 1]), spans[i + 1] * side, z),
                   radii[i], radii[i + 1], FEATHER_DARK, weights)

    def row(count, y0, y1, len0, len1, width, fan, lift, colour, lead=-0.01):
        for i in range(count):
            t = i / (count - 1)
            y = y0 + (y1 - y0) * t
            angle = math.radians(4 + fan * t ** 1.8)     # tips fan outward
            direction = (-math.cos(angle), math.sin(angle) * side, -0.03)
            root = (wing_arm_x(y) + lead, y * side, z + lift - 0.005 * (i % 2))
            parts.feather(root, direction, (0.06, 0, 1), len0 + (len1 - len0) * t,
                          width, colour, weights(y))

    row(16, 0.22, 0.93, 0.47, 0.54, 0.10, 78, 0.0, flight_feather_colour)
    # Coverts above and below hide the arm and overlap the flight feathers.
    for lift in (0.03, -0.03):
        row(14, 0.20, 0.93, 0.30, 0.24, 0.095, 62, lift, covert_colour, lead=0.05)


def build_tail(parts):
    lean = Vector((-math.sin(TAIL_TILT), 0, math.cos(TAIL_TILT)))
    normal = Vector((math.cos(TAIL_TILT), 0, math.sin(TAIL_TILT)))
    weights = {"Tail": 1.0}

    def fan(count, spread, length, width, offset, colour):
        for i in range(count):
            angle = math.radians(-spread + 2 * spread * i / (count - 1))
            direction = lean * math.cos(angle) + Vector((0, 1, 0)) * math.sin(angle)
            root = TAIL_PIVOT + normal * (offset + 0.006 * (i % 2)) + direction * 0.02
            parts.feather(root, direction, normal, length, width, colour, weights)

    fan(15, 80, 0.56 * TAIL_SIZE, 0.10, 0.0, tail_feather_colour)
    fan(11, 68, 0.30 * TAIL_SIZE, 0.09, 0.022, covert_colour)


def build_legs(parts, side, s):
    y = 0.11 * side
    ankle = Vector((-0.42, y, 0.64))
    parts.limb((-0.19, y, 0.71), ankle, 0.03, 0.025, LEGS, {f"Shank_{s}": 1.0})
    foot = {f"Foot_{s}": 1.0}                                 # toes trail in flight
    for spread in (-0.055, 0.0, 0.055):
        parts.limb(ankle, ankle + Vector((-0.14, spread, 0)), 0.02, 0.011, LEGS, foot)
    parts.limb(ankle, ankle + Vector((0.05, 0, 0)), 0.018, 0.01, LEGS, foot)


def build_face(parts):
    head = {"Head": 1.0}
    parts.limb((0.745, 0, 1.315), (0.855, 0, 1.285), 0.034, 0.005, BEAK, head)
    if SNOOD:
        parts.limb((0.745, 0, 1.355), (0.80, 0.016, 1.325), 0.02, 0.016, NECK, head)
        parts.limb((0.80, 0.016, 1.325), (0.815, 0.024, 1.24), 0.016, 0.011, NECK, head)
        parts.blob((0.675, 0, 1.225), (0.034, 0.026, 0.055), NECK, head)   # wattle
        for x, y, z in ((0.60, 0.03, 1.22), (0.56, -0.03, 1.20), (0.54, 0.035, 1.19)):
            parts.blob((x, y, z), (0.02, 0.02, 0.022), NECK, {"Neck2": 1.0})
    parts.limb((0.745, 0, 1.296), (0.84, 0, 1.272), 0.026, 0.005, BEAK, {"Jaw": 1.0})
    parts.blob((0.775, 0, 1.293), (0.04, 0.014, 0.008), (0.85, 0.3, 0.35, 1.0), {"Jaw": 1.0})
    for side, s in SIDES:                                     # big cartoon eyes
        parts.blob((0.712, 0.058 * side, 1.342), (0.048, 0.03, 0.052), EYE_WHITE, head)
        parts.blob((0.728, 0.085 * side, 1.342), (0.022, 0.011, 0.025), EYE,
                   {"Pupils": 1.0})
        parts.blob((0.712, 0.058 * side, 1.394), (0.056, 0.037, 0.042), HEAD,
                   {f"Lid_{s}": 1.0})                         # eyelid, parked above the eye
        parts.blob((0.716, 0.07 * side, 1.418), (0.05, 0.02, 0.01), FEATHER_DARK,
                   {f"Brow_{s}": 1.0})


# --------------------------------------------------------------- materials --
def paint_material():
    mat = bpy.data.materials.new("Turkey_Paint")
    mat.diffuse_color = FEATHER_BROWN
    mat.use_nodes = True
    tree = mat.node_tree
    bsdf = tree.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = 0.65
    node = tree.nodes.new("ShaderNodeVertexColor")
    node.layer_name = "Paint"
    node.location = (-300, 300)
    tree.links.new(node.outputs["Color"], bsdf.inputs["Base Color"])
    return mat


# -------------------------------------------------------------------- rig --
def bone_layout():
    """name -> (head, tail, parent, connected, deforms)"""
    bones = {
        "Root":  ((0, 0, 0), (0, 0.25, 0), None, False, False),
        "Body":  ((-0.25, 0, 1.00), (0.20, 0, 1.00), "Root", False, True),
        "Neck1": ((0.26, 0, 1.05), (0.42, 0, 1.18), "Body", False, True),
        "Neck2": ((0.42, 0, 1.18), (0.59, 0, 1.28), "Neck1", True, True),
        "Head":  ((0.59, 0, 1.28), (0.80, 0, 1.31), "Neck2", True, True),
        "Tail":  (tuple(TAIL_PIVOT), (-0.52, 0, 1.20), "Body", False, True),
        # Pivot far below the eyes, so pitching it slides both pupils forward/back.
        "Pupils": ((0.70, 0, 1.0), (0.70, 0, 1.1), "Head", False, False),
        "Jaw": ((0.735, 0, 1.296), (0.84, 0, 1.272), "Head", False, False),
    }
    for side, s in SIDES:
        bones[f"Wing1_{s}"] = ((0.10, 0.18 * side, 1.10), (0.04, 0.45 * side, 1.10),
                               "Body", False, False)
        bones[f"Wing2_{s}"] = ((0.04, 0.45 * side, 1.10), (0.12, 0.70 * side, 1.10),
                               f"Wing1_{s}", True, False)
        bones[f"Wing3_{s}"] = ((0.12, 0.70 * side, 1.10), (0.06, 0.95 * side, 1.10),
                               f"Wing2_{s}", True, False)
        y = 0.11 * side
        bones[f"Thigh_{s}"] = ((-0.04, y, 0.88), (-0.19, y, 0.71),
                               "Body", False, True)
        bones[f"Shank_{s}"] = ((-0.19, y, 0.71), (-0.42, y, 0.64),
                               f"Thigh_{s}", True, True)
        bones[f"Foot_{s}"] = ((-0.42, y, 0.64), (-0.56, y, 0.64),
                              f"Shank_{s}", True, False)
        bones[f"Brow_{s}"] = ((0.655, 0.07 * side, 1.418), (0.76, 0.07 * side, 1.418),
                              "Head", False, False)
        # Rolling a lid about the eye's centre swings it down over the eye.
        bones[f"Lid_{s}"] = ((0.66, 0.058 * side, 1.342), (0.76, 0.058 * side, 1.342),
                             "Head", False, False)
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
    data = bpy.data.armatures.new("TurkeyRig")
    arm = bpy.data.objects.new("Turkey", data)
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
    # Wings, feet, pupils and brows were left out of the body skinning on
    # purpose; switch them on now for the feather and face pieces.
    for bone in data.bones:
        bone.use_deform = bone.name != "Root"
    return arm


# -------------------------------------------------------------- animation --
def set_pose(arm, name, frame, pitch=0.0, yaw=0.0, roll=0.0):
    """Rotate a bone using the turkey's own axes, whatever the bone's direction.

    pitch: beak up.  yaw: turn toward the turkey's left.  roll: lean toward
    the turkey's right (this also raises the left wing).  Angles in radians.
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


def wing_pose(pose, inner, mid, outer, fold=0.0, twist=0.0):
    """Raise (+) or lower (-) each wing section; the tip lags behind the root."""
    for side, s in SIDES:
        pose[f"Wing1_{s}"] = (twist, fold * 0.4 * side, inner * side)
        pose[f"Wing2_{s}"] = (0, fold * side, mid * side)
        pose[f"Wing3_{s}"] = (0, fold * 0.8 * side, outer * side)


def fly_pose(t):
    w = 2 * math.pi * t
    pose = {"lift": -0.05 * math.sin(w - 0.4)}   # body rises on the downstroke
    upstroke = 0.5 + 0.5 * math.cos(w)           # wings tuck in while rising
    wing_pose(pose,
              inner=0.12 + 0.55 * math.sin(w),
              mid=0.38 * math.sin(w - 0.8),
              outer=0.34 * math.sin(w - 1.5),
              fold=0.28 * upstroke,
              twist=0.12 * math.cos(w))
    pose["Body"] = (0.06 + 0.04 * math.sin(w - 1.0), 0, 0)
    pose["Neck1"] = (-0.04 - 0.05 * math.sin(w - 1.0), 0, 0)
    pose["Neck2"] = (0.04 * math.sin(w - 1.6), 0, 0)
    pose["Head"] = (-0.04 * math.sin(w - 2.0), 0, 0)
    pose["Tail"] = (0.10 * math.sin(w + 0.8), 0, 0)
    for side, s in SIDES:                        # legs dangle and sway
        pose[f"Thigh_{s}"] = (0.08 * math.sin(w + 2.0), 0, 0)
        pose[f"Shank_{s}"] = (0.14 * math.sin(w + 1.2), 0, 0)
    return pose


def glide_pose(t):
    w = 2 * math.pi * t
    bank = 0.10 * math.sin(w)                    # gentle side-to-side banking
    pose = {"lift": 0.03 * math.sin(2 * w)}
    wing_pose(pose,
              inner=0.16 + 0.04 * math.sin(2 * w),
              mid=0.06 + 0.03 * math.sin(2 * w - 0.6),
              outer=0.08 + 0.04 * math.sin(2 * w - 1.2))
    pose["Body"] = (0.03 * math.sin(2 * w + 1.0), 0, bank)
    pose["Neck1"] = (0, 0.05 * math.sin(w - 0.5), -bank * 0.5)
    pose["Head"] = (0.03 * math.sin(2 * w), 0.10 * math.sin(w - 0.9), -bank * 0.5)
    pose["Tail"] = (0.06 * math.sin(2 * w + 2.0), -0.08 * math.sin(w), 0)
    for side, s in SIDES:
        pose[f"Shank_{s}"] = (0.06 * math.sin(2 * w + 1.0 + side), 0, 0)
    return pose


def animate(arm):
    arm.animation_data_create()
    actions = [
        make_action(arm, "Glide", 48, glide_pose),
        make_action(arm, "Fly", 12, fly_pose),
    ]
    # Keep every action as a muted NLA track so exporters pick them all up.
    for action in actions:
        track = arm.animation_data.nla_tracks.new()
        track.name = action.name
        track.strips.new(action.name, 1, action)
        track.mute = True

    fly = actions[-1]
    arm.animation_data.action = fly              # Fly plays by default
    scene = bpy.context.scene
    scene.render.fps = FPS
    scene.frame_start, scene.frame_end = 1, int(fly.frame_end) - 1
    scene.frame_set(1)


# ------------------------------------------------------------------- build --
def build_turkey():
    if CLEAR_SCENE:
        bpy.ops.object.select_all(action="SELECT")
        bpy.ops.object.delete()

    paint = paint_material()

    skin = fuse_skin(sculpt_body())
    paint_body(skin)
    skin.materials.append(paint)
    body = bpy.data.objects.new("TurkeyBody", skin)
    bpy.context.collection.objects.link(body)

    arm = build_rig(body)

    parts = Parts()
    build_tail(parts)
    build_face(parts)
    for side, s in SIDES:
        build_wing(parts, side, s)
        build_legs(parts, side, s)
    parts.to_object("TurkeyFeathers", arm, paint)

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
    print(f"Exported turkey to {path}")


if __name__ == "__main__":
    build_turkey()
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if "--export" in args:
        export(args[args.index("--export") + 1])
