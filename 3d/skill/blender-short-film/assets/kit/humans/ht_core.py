"""ht_core -- quad-cage modelling kit for the topology-first human builder.

A character part is authored as a *cage*: an all-quad control mesh made of
edge loops (rings) that are lofted, bridged, capped and ring-extruded in code.
Every cage vertex carries its own skin weights (we know which loop belongs to
which bone), edges may carry subdivision creases, faces carry a material slot.
`bake()` runs Catmull-Clark subdivision on the cage (weights, creases and shape
keys ride along), and returns a ready, skinned, static render mesh.
"""
import math
import bpy
import bmesh
import numpy as np
from mathutils import Vector, noise

# ------------------------------------------------------------------ maths --

def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def ss(a, b, x):
    """Smoothstep from a to b (a may be greater than b)."""
    if a == b:
        return 0.0 if x < a else 1.0
    t = clamp((x - a) / (b - a))
    return t * t * (3.0 - 2.0 * t)


def lerp(a, b, t):
    return a + (b - a) * t


def vlerp(p, q, t):
    return tuple(p[i] + (q[i] - p[i]) * t for i in range(len(p)))


def vadd(p, q):
    return (p[0] + q[0], p[1] + q[1], p[2] + q[2])


def vsub(p, q):
    return (p[0] - q[0], p[1] - q[1], p[2] - q[2])


def vscale(p, s):
    return (p[0] * s, p[1] * s, p[2] * s)


def vlen(p):
    return math.sqrt(p[0] * p[0] + p[1] * p[1] + p[2] * p[2])


def vnorm(p):
    l = vlen(p) or 1.0
    return (p[0] / l, p[1] / l, p[2] / l)


def vcross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def vdot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def interp(x, xs, ys):
    """Piecewise-linear table lookup (clamped). ys may hold scalars or tuples."""
    if x <= xs[0]:
        return ys[0]
    if x >= xs[-1]:
        return ys[-1]
    for i in range(len(xs) - 1):
        if xs[i] <= x <= xs[i + 1]:
            t = (x - xs[i]) / ((xs[i + 1] - xs[i]) or 1.0)
            a, b = ys[i], ys[i + 1]
            if isinstance(a, (tuple, list)):
                return tuple(a[k] + (b[k] - a[k]) * t for k in range(len(a)))
            return a + (b - a) * t
    return ys[-1]


def sinterp(x, xs, ys):
    """Smooth (Catmull-Rom) table lookup for scalar tables -- used for profiles."""
    n = len(xs)
    if x <= xs[0]:
        return ys[0]
    if x >= xs[-1]:
        return ys[-1]
    for i in range(n - 1):
        if xs[i] <= x <= xs[i + 1]:
            t = (x - xs[i]) / ((xs[i + 1] - xs[i]) or 1.0)
            p1, p2 = ys[i], ys[i + 1]
            h = xs[i + 1] - xs[i]
            m1 = (ys[i + 1] - ys[i - 1]) / (xs[i + 1] - xs[i - 1]) if i > 0 else (p2 - p1) / h
            m2 = (ys[i + 2] - ys[i]) / (xs[i + 2] - xs[i]) if i < n - 2 else (p2 - p1) / h
            t2, t3 = t * t, t * t * t
            return ((2 * t3 - 3 * t2 + 1) * p1 + (t3 - 2 * t2 + t) * h * m1
                    + (-2 * t3 + 3 * t2) * p2 + (t3 - t2) * h * m2)
    return ys[-1]


def superellipse(phi, a_f, a_b, b, n_f=2.0, n_b=2.0):
    """Point on a closed section: phi=0 front (+x), pi/2 left (+y), pi back.
    Front and back halves have their own radius and squareness."""
    c, s = math.cos(phi), math.sin(phi)
    if c >= 0:
        return a_f * (abs(c) ** (2.0 / n_f)), b * math.copysign(abs(s) ** (2.0 / n_f), s)
    return -a_b * (abs(c) ** (2.0 / n_b)), b * math.copysign(abs(s) ** (2.0 / n_b), s)


def wnorm(w):
    """Normalise a weight dict, dropping dust."""
    w = {k: v for k, v in w.items() if v > 1e-4}
    t = sum(w.values()) or 1.0
    return {k: v / t for k, v in w.items()}


def wmix(a, b, t):
    out = {}
    for k, v in a.items():
        out[k] = out.get(k, 0.0) + v * (1.0 - t)
    for k, v in b.items():
        out[k] = out.get(k, 0.0) + v * t
    return wnorm(out)


# ------------------------------------------------------------------- cage --

class Cage:
    """An all-quad control mesh under construction."""

    def __init__(self, name):
        self.name = name
        self.co = []        # vertex positions
        self.w = []         # per-vertex weight dict (or None -> filled by weights_from)
        self.f = []         # faces (index tuples)
        self.fm = []        # material slot per face
        self.cr = {}        # edge crease  {(a, b): value}
        self.vcr = {}       # vertex crease {index: value}
        self.tags = {}      # free-form named vertex lists (for later edits / shape keys)

    # -- vertices
    def v(self, p, w=None):
        self.co.append((float(p[0]), float(p[1]), float(p[2])))
        self.w.append(w)
        return len(self.co) - 1

    def ring(self, pts, w=None):
        if isinstance(w, list):
            return [self.v(p, w[i]) for i, p in enumerate(pts)]
        return [self.v(p, w) for p in pts]

    def move(self, i, d):
        p = self.co[i]
        self.co[i] = (p[0] + d[0], p[1] + d[1], p[2] + d[2])

    # -- faces
    def quad(self, a, b, c, d, m=0):
        ids = []
        for i in (a, b, c, d):
            if i not in ids:
                ids.append(i)
        if len(ids) >= 3:
            self.f.append(tuple(ids))
            self.fm.append(m)

    def bridge(self, r0, r1, m=0, closed=True):
        n = len(r0)
        assert n == len(r1), "bridge: ring sizes differ (%d, %d) in %s" % (n, len(r1), self.name)
        for i in range(n if closed else n - 1):
            j = (i + 1) % n
            self.quad(r0[i], r0[j], r1[j], r1[i], m(i) if callable(m) else m)

    def loft(self, rings, m=0, closed=True):
        for a, b in zip(rings[:-1], rings[1:]):
            self.bridge(a, b, m, closed)

    def crease(self, loop, val=1.0, closed=True):
        n = len(loop)
        for i in range(n if closed else n - 1):
            a, b = loop[i], loop[(i + 1) % n]
            self.cr[(min(a, b), max(a, b))] = val

    def vcrease(self, ids, val=1.0):
        for i in ids:
            self.vcr[i] = val

    def cap(self, ring, a, b, start=0, bulge=(0, 0, 0), m=0, w=None):
        """Close a ring of 2(a+b) verts with an a x b quad grid (Coons patch).
        ring[start] is a corner; the first side has `a` edges. Returns the grid
        of vertex ids, (b+1) rows x (a+1) cols."""
        n = len(ring)
        assert n == 2 * (a + b), "cap: ring of %d cannot take %dx%d" % (n, a, b)
        r = [ring[(start + i) % n] for i in range(n)]
        bot = r[0:a + 1]
        right = r[a:a + b + 1]
        top = r[a + b:2 * a + b + 1][::-1]
        left = (r[2 * a + b:] + [r[0]])[::-1]
        P = self.co
        g = [[None] * (a + 1) for _ in range(b + 1)]
        for i in range(a + 1):
            g[0][i] = bot[i]
            g[b][i] = top[i]
        for j in range(b + 1):
            g[j][0] = left[j]
            g[j][a] = right[j]
        c00, c10, c01, c11 = P[bot[0]], P[bot[a]], P[top[0]], P[top[a]]
        for j in range(1, b):
            t = j / b
            for i in range(1, a):
                s = i / a
                pb, pt, pl, pr = P[bot[i]], P[top[i]], P[left[j]], P[right[j]]
                k = 16.0 * s * (1 - s) * t * (1 - t)
                p = tuple((1 - t) * pb[q] + t * pt[q] + (1 - s) * pl[q] + s * pr[q]
                          - ((1 - s) * (1 - t) * c00[q] + s * (1 - t) * c10[q]
                             + (1 - s) * t * c01[q] + s * t * c11[q]) + bulge[q] * k
                          for q in range(3))
                ww = w
                if ww is None:
                    ww = self.w[bot[i]]
                g[j][i] = self.v(p, ww)
        for j in range(b):
            for i in range(a):
                self.quad(g[j][i], g[j][i + 1], g[j + 1][i + 1], g[j + 1][i], m)
        return g

    def tip(self, ring, p, m=0, w=None):
        """Close a ring to a single point with a triangle fan (hair tips etc)."""
        c = self.v(p, w if w is not None else self.w[ring[0]])
        n = len(ring)
        for i in range(n):
            self.f.append((ring[i], ring[(i + 1) % n], c))
            self.fm.append(m)
        return c

    def weights_from(self, fn, only_missing=True):
        for i, p in enumerate(self.co):
            if self.w[i] is None or not only_missing:
                self.w[i] = fn(p)

    def set_weights(self, w):
        self.w = [w if x is None else x for x in self.w]

    def transform(self, fn, start=0):
        for i in range(start, len(self.co)):
            self.co[i] = tuple(fn(self.co[i]))

    def append(self, other, mat_offset=0):
        off = len(self.co)
        self.co += other.co
        self.w += other.w
        self.f += [tuple(i + off for i in f) for f in other.f]
        self.fm += [m + mat_offset for m in other.fm]
        for (a, b), v in other.cr.items():
            self.cr[(a + off, b + off)] = v
        for a, v in other.vcr.items():
            self.vcr[a + off] = v
        return off


def grid_perimeter(G, i0, i1, j0, j1, M=None):
    """Vertex ids round the block rows i0..i1, cols j0..j1 of grid G[row][col]
    (cols wrap modulo M). Order: bottom row j0->j1, up col j1, top row j1->j0,
    down col j0. Returns (ids, roles) with roles = (col offset, row offset)."""
    def g(i, j):
        return G[i][j % M] if M else G[i][j]
    ids, roles = [], []
    for j in range(j0, j1 + 1):
        ids.append(g(i0, j)); roles.append((j, i0))
    for i in range(i0 + 1, i1 + 1):
        ids.append(g(i, j1)); roles.append((j1, i))
    for j in range(j1 - 1, j0 - 1, -1):
        ids.append(g(i1, j)); roles.append((j, i1))
    for i in range(i1 - 1, i0, -1):
        ids.append(g(i, j0)); roles.append((j0, i))
    return ids, roles


# ------------------------------------------------------------------- bake --

def _link(obj):
    bpy.context.scene.collection.objects.link(obj)


def cage_to_mesh(cage, name=None):
    """Raw cage as a mesh datablock (compacted). Returns (mesh, remap array)."""
    used = sorted({i for f in cage.f for i in f})
    remap = {old: new for new, old in enumerate(used)}
    me = bpy.data.meshes.new(name or cage.name)
    me.from_pydata([cage.co[i] for i in used], [], [tuple(remap[i] for i in f) for f in cage.f])
    me.update()
    return me, used, remap


def bake(cage, mats, levels=1, keys=None, name=None, flat=True, quality=3):
    """Subdivide a cage into a render mesh object.

    mats    list of materials (slot order = face material index)
    levels  Catmull-Clark levels (0 = keep the cage)
    keys    {shape key name: full list of cage coordinates (same topology)}
    Vertex groups (skin weights) and creases are carried through subdivision.
    """
    me, used, remap = cage_to_mesh(cage, name)
    for m in mats:
        me.materials.append(m)
    me.polygons.foreach_set("material_index", cage.fm)
    # consistent normals
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    # creases
    if cage.cr:
        attr = me.attributes.new("crease_edge", 'FLOAT', 'EDGE')
        lut = {}
        for e in me.edges:
            a, b = e.vertices
            lut[(min(a, b), max(a, b))] = e.index
        vals = [0.0] * len(me.edges)
        for (a, b), v in cage.cr.items():
            if a in remap and b in remap:
                k = (min(remap[a], remap[b]), max(remap[a], remap[b]))
                if k in lut:
                    vals[lut[k]] = v
        attr.data.foreach_set("value", vals)
    if cage.vcr:
        attr = me.attributes.new("crease_vert", 'FLOAT', 'POINT')
        vals = [0.0] * len(me.vertices)
        for a, v in cage.vcr.items():
            if a in remap:
                vals[remap[a]] = v
        attr.data.foreach_set("value", vals)
    ob = bpy.data.objects.new(name or cage.name, me)
    _link(ob)
    # weights
    groups = {}
    for old in used:
        w = cage.w[old]
        if not w:
            continue
        for bone, val in w.items():
            if val <= 1e-4:
                continue
            g = groups.get(bone)
            if g is None:
                g = groups[bone] = ob.vertex_groups.new(name=bone)
            g.add([remap[old]], val, 'REPLACE')
    if levels <= 0:
        if keys:
            ob.shape_key_add(name="Basis")
            for kn, co in keys.items():
                sk = ob.shape_key_add(name=kn)
                sk.data.foreach_set("co", np.array([co[i] for i in used], dtype=np.float32).ravel())
        me.polygons.foreach_set("use_smooth", [not flat] * len(me.polygons))
        return ob
    mod = ob.modifiers.new("sub", 'SUBSURF')
    mod.levels = mod.render_levels = levels
    mod.quality = quality
    mod.boundary_smooth = 'PRESERVE_CORNERS'
    mod.uv_smooth = 'NONE'
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    fm = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    fm.name = (name or cage.name)
    key_co = {}
    if keys:
        nv = len(fm.vertices)
        for kn, co in keys.items():
            me.vertices.foreach_set("co", np.array([co[i] for i in used], dtype=np.float32).ravel())
            me.update()
            dg = bpy.context.evaluated_depsgraph_get()
            dg.update()
            em = ob.evaluated_get(dg).data
            arr = np.empty(nv * 3, dtype=np.float32)
            em.vertices.foreach_get("co", arr)
            key_co[kn] = arr
    out = bpy.data.objects.new(name or cage.name, fm)
    _link(out)
    for g in ob.vertex_groups:
        out.vertex_groups.new(name=g.name)
    bpy.data.objects.remove(ob)
    bpy.data.meshes.remove(me)
    for a in ("crease_edge", "crease_vert"):
        if a in fm.attributes:
            fm.attributes.remove(fm.attributes[a])
    if key_co:
        out.shape_key_add(name="Basis")
        for kn, arr in key_co.items():
            sk = out.shape_key_add(name=kn)
            sk.data.foreach_set("co", arr)
    fm.polygons.foreach_set("use_smooth", [not flat] * len(fm.polygons))
    return out


# --------------------------------------------------------- post-processing --

def mesh_arrays(me):
    n = len(me.vertices)
    co = np.empty(n * 3, dtype=np.float32)
    me.vertices.foreach_get("co", co)
    nr = np.empty(n * 3, dtype=np.float32)
    me.vertex_normals.foreach_get("vector", nr)
    return co.reshape(n, 3), nr.reshape(n, 3)


def displace(ob, fn):
    """Move every vertex of a baked mesh: fn(co[n,3], normal[n,3]) -> delta[n,3]."""
    me = ob.data
    co, nr = mesh_arrays(me)
    co = co + fn(co, nr).astype(np.float32)
    me.vertices.foreach_set("co", co.ravel())
    me.update()


def value_noise(co, scale, seed=0.0):
    """Cheap smooth 3-D noise in [-1, 1] for an (n, 3) array (sum of sines, deterministic)."""
    x, y, z = co[:, 0] * scale + seed, co[:, 1] * scale + seed * 1.7, co[:, 2] * scale - seed * 0.6
    v = (np.sin(x * 1.0 + 1.3 * np.sin(y * 0.9 + z * 0.4)) * np.cos(y * 1.1 + 1.7 * np.sin(z * 0.8 + 0.5))
         + 0.6 * np.sin(z * 1.9 + x * 0.7 + 2.0 * np.cos(y * 1.3))
         + 0.4 * np.cos(x * 2.3 - y * 1.9 + z * 2.1))
    return v / 2.0


def crumple(ob, amp=0.003, scale=22.0, seed=0.0, fine=0.35):
    """Low 'paper' crumple so cloth facets catch the light irregularly."""
    def fn(co, nr):
        d = value_noise(co, scale, seed) + fine * value_noise(co, scale * 2.7, seed + 5.0)
        return nr * (d * amp)[:, None]
    displace(ob, fn)


def triangulate(ob, seed=1):
    """Split quads along their shorter diagonal -> irregular low-poly cloth facets."""
    me = ob.data
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.triangulate(bm, faces=bm.faces, quad_method='SHORT_EDGE', ngon_method='BEAUTY')
    bm.to_mesh(me)
    bm.free()
    me.update()


def facet_decimate(ob, ratio=0.15, symmetry=False):
    """Collapse-decimate a (sculpted, subdivided) mesh into irregular triangles that
    follow the form -- the 'gentle low-poly' cloth look. Skin weights and material
    slots survive (the Decimate modifier interpolates vertex groups)."""
    mod = ob.modifiers.new("dec", 'DECIMATE')
    mod.decimate_type = 'COLLAPSE'
    mod.ratio = ratio
    mod.use_collapse_triangulate = True
    mod.use_symmetry = symmetry
    mod.symmetry_axis = 'Y'
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    new = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    old = ob.data
    ob.modifiers.remove(mod)
    new.name = old.name
    ob.data = new
    bpy.data.meshes.remove(old)
    return ob


def soft_facets(ob, k=0.6):
    """Blend each corner normal between its face normal (k=1, hard low-poly
    facets) and the smooth vertex normal (k=0). Gives the gentle faceting of the
    reference art without the dead-flat look. Deforms with the rig."""
    me = ob.data
    npoly, nloop, nvert = len(me.polygons), len(me.loops), len(me.vertices)
    if k >= 0.999:
        me.polygons.foreach_set("use_smooth", [False] * npoly)
        return
    me.polygons.foreach_set("use_smooth", [True] * npoly)
    me.update()
    fn = np.empty(npoly * 3, dtype=np.float32)
    me.polygon_normals.foreach_get("vector", fn)
    fn = fn.reshape(npoly, 3)
    vn = np.empty(nvert * 3, dtype=np.float32)
    me.vertex_normals.foreach_get("vector", vn)
    vn = vn.reshape(nvert, 3)
    lv = np.empty(nloop, dtype=np.int32)
    me.loops.foreach_get("vertex_index", lv)
    tot = np.empty(npoly, dtype=np.int32)
    me.polygons.foreach_get("loop_total", tot)
    lp = np.repeat(np.arange(npoly, dtype=np.int32), tot)
    ln = k * fn[lp] + (1.0 - k) * vn[lv]
    ln /= np.maximum(np.linalg.norm(ln, axis=1), 1e-9)[:, None]
    me.normals_split_custom_set(ln.tolist())


def join(objs, name):
    """Join baked objects into one (the first one keeps its shape keys)."""
    objs = [o for o in objs if o is not None]
    if len(objs) == 1:
        objs[0].name = name
        objs[0].data.name = name
        return objs[0]
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    with bpy.context.temp_override(active_object=objs[0], selected_editable_objects=objs, selected_objects=objs):
        bpy.ops.object.join()
    objs[0].name = name
    objs[0].data.name = name
    return objs[0]


def tri_count(ob):
    me = ob.data
    tot = np.empty(len(me.polygons), dtype=np.int32)
    me.polygons.foreach_get("loop_total", tot)
    return int((tot - 2).sum())


# -------------------------------------------------------------- materials --

def srgb(c):
    """sRGB 0..1 (or '#rrggbb') -> linear RGBA."""
    if isinstance(c, str):
        c = c.lstrip('#')
        c = tuple(int(c[i:i + 2], 16) / 255.0 for i in (0, 2, 4))
    return tuple(((x / 12.92) if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in c[:3]) + (1.0,)


_MATS = {}


def material(name, color, rough=0.8, kind="matte", **kw):
    """Matte principled materials. kind: matte | cloth | denim | skin | hair |
    rubber | metal | eye | plastic | emit"""
    key = (name, tuple(color), rough, kind, tuple(sorted(kw.items())))
    if key in _MATS and _MATS[key].name in bpy.data.materials:
        return _MATS[key]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    col = srgb(color)
    b.inputs["Base Color"].default_value = col
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = kw.get("spec", 0.25)
    if "Coat Weight" in b.inputs:
        b.inputs["Coat Weight"].default_value = 0.0
    if kind in ("cloth", "denim"):
        b.inputs["Sheen Weight"].default_value = kw.get("sheen", 0.25)
        b.inputs["Sheen Roughness"].default_value = 0.6
        b.inputs["Specular IOR Level"].default_value = 0.08
    elif kind == "skin":
        b.inputs["Subsurface Weight"].default_value = kw.get("sss", 0.12)
        b.inputs["Subsurface Radius"].default_value = (0.9, 0.35, 0.2)
        b.inputs["Subsurface Scale"].default_value = kw.get("sss_scale", 0.012)
        b.inputs["Specular IOR Level"].default_value = 0.22
    elif kind == "hair":
        b.inputs["Specular IOR Level"].default_value = 0.18
        b.inputs["Sheen Weight"].default_value = 0.1
    elif kind == "rubber":
        b.inputs["Specular IOR Level"].default_value = 0.2
    elif kind == "metal":
        b.inputs["Metallic"].default_value = 0.85
        b.inputs["Specular IOR Level"].default_value = 0.5
    elif kind == "eye":
        b.inputs["Specular IOR Level"].default_value = 0.6
    elif kind == "plastic":
        b.inputs["Specular IOR Level"].default_value = 0.35
    elif kind == "emit":
        b.inputs["Emission Color"].default_value = col
        b.inputs["Emission Strength"].default_value = kw.get("strength", 1.0)
    _MATS[key] = m
    return m
