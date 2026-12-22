"""sets.py - small helpers for building sets out of code. A set is a function builder(origin) -> (root, handles):
make an Empty at the origin, parent everything to it, return whatever shots need to animate (doors, lamps, screens).
Keep every solid prop a separate object: the collision pass treats each object up to 4 m wide as an obstacle."""
import bpy, math
MATS = {}
def lin(c): return tuple(x ** 2.2 for x in c)
def mat(rgb, rough=0.6, emit=0.0):
    k = (tuple(rgb), rough, emit)
    if k in MATS: return MATS[k]
    m = bpy.data.materials.new("m%d" % len(MATS)); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; c = (*lin(rgb), 1)
    b.inputs["Base Color"].default_value = c; b.inputs["Roughness"].default_value = rough
    if emit: b.inputs["Emission Color"].default_value = c; b.inputs["Emission Strength"].default_value = emit
    MATS[k] = m; return m
def glow(c, e=3.0): return mat(c, 0.4, emit=e)
def root(name, origin):
    o = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(o); o.location = origin; return o
def _obj(name, me, R, m):
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.parent = R; me.materials.append(m); return o
def box(R, lo, hi, m, bevel=0.02, name="Box"):
    """Axis-aligned box from corner lo to corner hi (set-local), lightly bevelled so edges catch light."""
    import bmesh
    me = bpy.data.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co = [(v.co[i] + 0.5) * (hi[i] - lo[i]) + lo[i] for i in range(3)]
    if bevel: bmesh.ops.bevel(bm, geom=list(bm.edges), offset=min(bevel, min(hi[i] - lo[i] for i in range(3)) * 0.3), segments=2, affect="EDGES")
    bm.to_mesh(me); bm.free(); return _obj(name, me, R, m)
def cyl(R, base, radius, height, m, segments=24, top=None, name="Cyl"):
    """Upright cylinder or cone (top = top radius) standing on base (x, y, z)."""
    import bmesh
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segments, radius1=radius, radius2=radius if top is None else top, depth=height)
    for v in bm.verts: v.co.x += base[0]; v.co.y += base[1]; v.co.z += base[2] + height / 2
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = len(p.vertices) == 4
    return _obj(name, me, R, m)
def ball(R, centre, radius, m, squash=(1, 1, 1), name="Ball"):
    import bmesh
    me = bpy.data.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=14, radius=radius)
    for v in bm.verts: v.co = [v.co[i] * squash[i] + centre[i] for i in range(3)]
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    return _obj(name, me, R, m)
def text(s, loc, size, parent, m, rot=(math.pi / 2, 0, 0), align="CENTER", extrude=0.01):
    cu = bpy.data.curves.new("txt", "FONT"); cu.body = s; cu.size = size; cu.align_x = align; cu.align_y = "CENTER"; cu.extrude = extrude
    o = bpy.data.objects.new("Text", cu); bpy.context.scene.collection.objects.link(o); o.parent = parent; o.location = loc; o.rotation_euler = rot; cu.materials.append(m); return o
def area(parent, loc, size, energy, col=(1, 1, 1), rot=(0, 0, 0), name="Area"):
    L = bpy.data.lights.new(name, "AREA"); L.energy = energy; L.size = size; L.color = col
    o = bpy.data.objects.new(name, L); bpy.context.scene.collection.objects.link(o); o.parent = parent; o.location = loc; o.rotation_euler = rot; return o
def point(parent, loc, energy, col=(1, 1, 1), r=0.1, name="Point"):
    L = bpy.data.lights.new(name, "POINT"); L.energy = energy; L.color = col; L.shadow_soft_size = r
    o = bpy.data.objects.new(name, L); bpy.context.scene.collection.objects.link(o); o.parent = parent; o.location = loc; return o
