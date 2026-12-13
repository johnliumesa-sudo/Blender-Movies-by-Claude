"""Gimkit: The Movie - the gim character system.

A gim is the director's own model (body, two feet, two eyes) loaded from his .blend, framed the way
the film expects (feet on z = 0, facing +X, +Y is its left, about 0.93 units tall), then dressed
from a modelled accessory library that is conformed to the body surface (see gimlib_acc.py).

Public API
----------
    import model
    gim = model.build_gim(model.SHOWCASE["ChefByte"])      # or any spec dict, see build_gim()
    gim.root.location = (2, 0, 0)                           # place it
    gim.squash(0.25); gim.lean(fwd=0.2); gim.foot("L", lift=0.08, fwd=0.1)
    gim.eyes_set("happy"); gim.look(0.5, 0.2); gim.blink(1.0)
    gim.key(frame)                                          # keyframe every control

    model.SHOWCASE          dict name -> spec of the showcase cast
    model.build_showcase(name)
    model.ACCESSORIES       registry kind -> builder (gimlib_acc, gimlib_acc2)
    model.instance_gim(gim, name, at, body, feet)   cheap recoloured copy sharing all meshes
    model.EXPRESSIONS       names accepted by gim.eyes_set()

Rig (all plain objects, no armature - a gim has no limbs to skin):
    gim.root      Empty.  location / rotation / scale place the whole character.
    gim.body      Empty "pivot" at the base of the body (hip height).  Its scale squashes and
                  stretches, its rotation leans, its location bobs; the body mesh, eyes, brows and
                  every accessory are children, so they follow exactly.
    gim.feet      [left, right] objects parented to the root; origin = hip joint (inside the
                  body), so rotation swings the foot and location lifts / steps it.
    gim.eyes      one mesh with shape keys: blinkL blinkR wide happy sad angry lookL lookR lookU
                  lookD hl_off (drive with eyes_set / look / blink / highlights or directly).
    gim.brows     [left, right] objects or [] (spec "brows").
    gim.parts     dict name -> object for every accessory part.
    gim.jiggle    list of dicts {name, obj, rest_loc, rest_rot, length, amount} for the parts that
                  should lag / wobble (hat tips, scarf tails, ponytail, cape...).  Their object
                  origin is the natural pivot; rotate them a few degrees against the motion, or
                  call gim.sway(...) / gim.bake_jiggle(...).
"""
import math
import os
import sys
import time

import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import gimlib_geo as G          # noqa: E402
import gimlib_mats as MT        # noqa: E402
import gimlib_acc as ACC        # noqa: E402
import gimlib_acc2               # noqa: E402,F401  (registers the kids' wardrobe)
import gimlib_fx as FX          # noqa: E402

GIM_BLEND = "/root/.claude/uploads/7f6576db-c966-5bad-80e2-8bb7840de492/00b11873-gim_model_.blend"
S_GIM = 0.341            # the old loader's scale: the director's body becomes ~1.04 wide, gim ~0.93 tall
PIVOT_Z = 0.21           # height of the squash / lean pivot above the ground (root space)
ACCESSORIES = ACC.REGISTRY


# ============================================================================ template
class _Tpl:
    pass


_T = None


def _alive(t):
    try:
        return all(m.name in bpy.data.meshes for m in t.body.values())
    except Exception:
        return False


def gim_template():
    """Load the director's gim once and cache everything derived from it.

    Returns an object with:
      body[level]   body mesh at subdivision level 1..3, vertices on the limit surface, pivot space
      feet          [(meshes {0,1,2}, hip Vector), ...] ordered [left (+Y), right]; hip = object origin
      eye_outline   (32, 2) outline of one eye in (y, z) around its centre - the director's shape
      eye_dy, eye_z half the eye spacing and eye height relative to the body centre
      surf          gimlib_geo.Surf of the body in body space (origin = body centre)
      cz            body centre height in root space;  bz = cz - PIVOT_Z (centre in pivot space)
    """
    global _T
    if _T is not None and _alive(_T):
        return _T
    names = ["Sphere", "Sphere.001", "Sphere.002", "Sphere.003"]
    with bpy.data.libraries.load(GIM_BLEND, link=False) as (src, dst):
        dst.objects = names
    objs = list(dst.objects)
    col = bpy.data.collections.new("_gimtpl")
    bpy.context.scene.collection.children.link(col)
    for o in objs:
        col.objects.link(o)
        o.animation_data_clear()
    # same framing as the old loader: scale, turn to face +X, feet on the ground
    Mx = Matrix.Scale(S_GIM, 4) @ Matrix.Rotation(math.pi, 4, "Z") @ Matrix.Translation((0, 0.019, 1.017))

    def evaluated(o, level):
        for m in o.modifiers:
            if m.type == "SUBSURF":
                m.levels = level
                m.use_limit_surface = True
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
        me.transform(Mx @ o.matrix_world)
        me.materials.clear()
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        return me

    def co(me):
        a = np.empty(len(me.vertices) * 3, dtype=np.float32)
        me.vertices.foreach_get("co", a)
        return a.reshape(-1, 3).astype(np.float64)

    t = _Tpl()
    body, feetA, feetB, eyes = objs
    b3 = evaluated(body, 3)
    P3 = co(b3)
    c = (P3.max(0) + P3.min(0)) * 0.5
    t.cz = float(c[2])
    t.bz = t.cz - PIVOT_Z
    t.semi = (P3.max(0) - P3.min(0)) * 0.5
    centre = Vector((0.0, float(c[1]), t.cz))
    # --- radial surface table from the limit surface
    bm = b3.copy()
    bm.transform(Matrix.Translation(-centre))
    Pb = co(bm)
    polys = [tuple(p.vertices) for p in bm.polygons]
    bvh = BVHTree.FromPolygons([Vector(p) for p in Pb], polys)
    t.surf = G.surf_from_bvh(bvh)
    bpy.data.meshes.remove(bm)
    # --- body meshes in pivot space
    t.body = {}
    for lv in (1, 2):
        me = evaluated(body, lv)
        me.transform(Matrix.Translation((0, -centre.y, -PIVOT_Z)))
        me.name = "gim_body_L%d" % lv
        t.body[lv] = me
    b3.transform(Matrix.Translation((0, -centre.y, -PIVOT_Z)))
    b3.name = "gim_body_L3"
    t.body[3] = b3
    # --- feet: keep each sculpted foot, ground it, origin at the hip joint
    t.feet = []
    for fo in (feetA, feetB):
        ms = {lv: evaluated(fo, lv) for lv in (1, 2)}
        ms[0] = _cage_on_limit(fo, ms[1], Mx)
        P = co(ms[2])
        zmin, zmax = float(P[:, 2].min()), float(P[:, 2].max())
        cen = (P.max(0) + P.min(0)) * 0.5
        hip = Vector((float(cen[0]), float(cen[1]) - centre.y, zmax - zmin - 0.07))
        for lv, me in ms.items():
            me.transform(Matrix.Translation((-float(cen[0]), -float(cen[1]), -zmin - hip.z)))
            me.name = "gim_foot_L%d" % lv
        t.feet.append((ms, hip))
        # elliptical profile of the foot in body space (for draping low bands over the feet)
        Pf = co(ms[2]) + np.array([hip.x, hip.y, hip.z - t.cz])
        zs = np.linspace(Pf[:, 2].min(), Pf[:, 2].max(), 24)
        cx, cy, rx, ry = [], [], [], []
        for z in zs:
            sel = np.abs(Pf[:, 2] - z) < (zs[1] - zs[0]) * 0.75
            Q = Pf[sel]
            cx.append((Q[:, 0].max() + Q[:, 0].min()) * 0.5)
            cy.append((Q[:, 1].max() + Q[:, 1].min()) * 0.5)
            rx.append(max((Q[:, 0].max() - Q[:, 0].min()) * 0.5, 0.01))
            ry.append(max((Q[:, 1].max() - Q[:, 1].min()) * 0.5, 0.01))
        t.foot_prof = getattr(t, "foot_prof", []) + [(zs, np.array(cx), np.array(cy), np.array(rx), np.array(ry))]
    t.feet.sort(key=lambda f: -f[1].y)
    # --- eyes: the director's projected ovals -> outline + placement
    ev = evaluated(eyes, 0)
    Pe = co(ev)
    cs, outl = [], []
    for p in ev.polygons:
        Q = Pe[list(p.vertices)]
        cy, cz_ = (Q[:, 1].max() + Q[:, 1].min()) * 0.5, (Q[:, 2].max() + Q[:, 2].min()) * 0.5
        cs.append((cy, cz_))
        o2 = np.stack([Q[:, 1] - cy, Q[:, 2] - cz_], 1)
        ang = np.arctan2(o2[:, 1], o2[:, 0])
        outl.append(o2[np.argsort(ang)])
    cs = np.array(cs)
    t.eye_outline = outl[0]
    t.eye_dy = float(abs(cs[0, 0] - cs[1, 0]) * 0.5)
    t.eye_z = float(cs[:, 1].mean() - t.cz)
    t.eye_look_default = float(cs[:, 0].mean() - centre.y)     # the director's eyes look slightly sideways
    bpy.data.meshes.remove(ev)
    for o in objs:
        bpy.data.objects.remove(o)
    bpy.data.collections.remove(col)
    _T = t
    return t


def _cage_on_limit(obj, me1, Mx):
    """Cage topology with the vertices moved to their limit-surface positions (cheap crowd level)."""
    cage = obj.data.copy()
    cage.transform(Mx @ obj.matrix_world)
    n = len(cage.vertices)
    a = np.empty(len(me1.vertices) * 3, dtype=np.float32)
    me1.vertices.foreach_get("co", a)
    a = a.reshape(-1, 3)
    c = np.empty(n * 3, dtype=np.float32)
    cage.vertices.foreach_get("co", c)
    c = c.reshape(-1, 3)
    if len(a) >= n and float(np.abs(a[:n] - c).max()) < 0.03:      # subdivision keeps original vertices first
        cage.vertices.foreach_set("co", a[:n].ravel())
    cage.materials.clear()
    cage.polygons.foreach_set("use_smooth", [True] * len(cage.polygons))
    cage.update()
    return cage


# ============================================================================ eyes
EYE_KEYS = ["blinkL", "blinkR", "wide", "happy", "sad", "angry", "lookL", "lookR", "lookU", "lookD", "hl_off"]
EXPRESSIONS = {
    "neutral": {},
    "blink": {"blinkL": 1, "blinkR": 1},
    "wink": {"blinkL": 1},
    "sleepy": {"blinkL": 0.55, "blinkR": 0.55},
    "wide": {"wide": 1},
    "happy": {"happy": 1},
    "sad": {"sad": 1},
    "angry": {"angry": 1},
    "look_left": {"lookL": 1},
    "look_right": {"lookR": 1},
    "look_up": {"lookU": 1},
    "look_down": {"lookD": 1},
    "worried": {"sad": 0.7, "wide": 0.5},
    "furious": {"angry": 1, "wide": 0.4},
}
_EYE_RINGS = np.array([1.0, 0.965, 0.90, 0.78, 0.60, 0.40, 0.20])
LOOK_Y, LOOK_Z = 0.075, 0.055          # eye travel for look = 1


def _eye_points(t, es, w, hl=True):
    """Vertex positions (body space) of both eyes for expression weights w (dict)."""
    surf = t.surf
    sc = es.get("scale", 1.0)
    out = t.eye_outline * sc
    a, b = float(np.abs(out[:, 0]).max()), float(np.abs(out[:, 1]).max())
    H = es.get("bulge", 0.012) * (0.5 + 0.5 * sc)
    dy = es.get("spacing", 1.0) * t.eye_dy
    ez = t.eye_z + es.get("z", 0.0)
    ly = LOOK_Y * (w.get("lookL", 0) - w.get("lookR", 0)) + es.get("look_y", 0.0)
    lz = LOOK_Z * (w.get("lookU", 0) - w.get("lookD", 0))
    wide, happy, sad, angry = (w.get(k, 0.0) for k in ("wide", "happy", "sad", "angry"))
    pts = []
    for sgn, bk in ((1.0, "blinkL"), (-1.0, "blinkR")):
        blink = w.get(bk, 0.0)
        ys, zs, hs = [], [], []
        for s in _EYE_RINGS:
            ys.append(out[:, 0] * s)
            zs.append(out[:, 1] * s)
            hs.append(np.full(len(out), H * math.sqrt(max(0.0, 1.0 - s ** 4)) - (0.0015 if s == 1.0 else 0.0)))
        ys.append(np.zeros(1))
        zs.append(np.zeros(1))
        hs.append(np.full(1, H))
        nh = 12
        if hl:      # highlight: small soft oval, upper side toward the key light
            th = np.linspace(0, G.TAU, nh, endpoint=False)
            hy0, hz0 = 0.30 * a, 0.42 * b
            for s2 in (1.0, 0.0):
                k = nh if s2 else 1
                ys.append(hy0 + 0.26 * a * s2 * np.cos(th[:k]))
                zs.append(hz0 + 0.17 * b * s2 * np.sin(th[:k]))
                rr = math.hypot(hy0 / a, hz0 / b)
                hs.append(np.full(k, H * math.sqrt(max(0.0, 1.0 - rr ** 4)) + 0.0022
                                  - (0.0045 if w.get("hl_off", 0) else 0.0) - (0.0010 if s2 else 0.0)))
        y = np.concatenate(ys)
        z = np.concatenate(zs)
        h = np.concatenate(hs)
        nb = len(out) * len(_EYE_RINGS) + 1          # eye-dome vertices (the rest is highlight)
        # ---- expression deformation in the flat eye plane
        if wide:
            y, z = y * (1 + 0.20 * wide), z * (1 + 0.22 * wide)
        if happy:
            y = y * (1 + 0.55 * happy)
            aw = a * (1 + 0.55 * happy)
            arch = 0.62 * b * (1 - (y / aw) ** 2) - 0.25 * b
            z = z * (1 - 0.74 * happy) + happy * arch
            h = h * (1 - 0.35 * happy)
        if sad:
            ph = math.radians(20.0) * sad * sgn
            y, z = y * math.cos(ph) - z * math.sin(ph), y * math.sin(ph) + z * math.cos(ph)
            outer = np.clip(0.5 + sgn * y / (2.2 * a), 0, 1)
            z = z - sad * 0.55 * np.maximum(z + 0.15 * b, 0) * outer - sad * 0.10 * b
        if angry:
            ph = -math.radians(13.0) * angry * sgn
            y, z = y * math.cos(ph) - z * math.sin(ph), y * math.sin(ph) + z * math.cos(ph)
            inner = np.clip(0.5 - sgn * y / (2.2 * a), 0, 1)
            z = z - angry * 0.62 * np.maximum(z + 0.25 * b, 0) * inner
        if blink:
            y = y * (1 + 0.30 * blink)
            aw = a * (1 + 0.30 * blink)
            z = z * (1 - 0.90 * blink) - blink * 0.16 * b * (1 - (y / aw) ** 2) + blink * 0.02 * b
            h = h * (1 - 0.45 * blink)
            if hl:
                h[nb:] -= 0.006 * blink
        if happy and hl:
            h[nb:] -= 0.006 * happy
        S = surf.front(sgn * dy + ly + y, ez + lz + z)
        Nn = surf.normal(S)
        pts.append(S + Nn * (h - es.get("sink", 0.0))[:, None])
    return np.vstack(pts)


def _eye_mesh(t, es, name):
    """Domed eyes built from the director's outline (vertex order = _eye_points order, so the
    expression shape keys are simply re-evaluations of _eye_points)."""
    hl = es.get("highlight", True)
    n = len(t.eye_outline)
    nr = len(_EYE_RINGS)
    P = _eye_points(t, es, {}, hl)
    per = len(P) // 2
    F, mats = [], []
    for e in range(2):
        o = e * per
        for r in range(nr - 1):
            for j in range(n):
                j2 = (j + 1) % n
                F.append((o + r * n + j, o + r * n + j2, o + (r + 1) * n + j2, o + (r + 1) * n + j))
                mats.append(0)
        c = o + n * nr
        for j in range(n):
            F.append((o + (nr - 1) * n + j, o + (nr - 1) * n + (j + 1) % n, c))
            mats.append(0)
        if hl:
            b = c + 1
            for j in range(12):
                F.append((b + j, b + (j + 1) % 12, b + 12))
                mats.append(1)
    # UV: u = radial coordinate (0 centre .. 1 rim) so eye materials can shade a core / halo
    uu = np.concatenate([np.repeat(_EYE_RINGS, n), [0.0]] + ([np.zeros(13)] if hl else []))
    uv = np.stack([np.concatenate([uu, uu]), np.zeros(2 * len(uu))], 1)
    md = G.MeshData()
    md.add(P, F, mat=np.array(mats), uv=uv)
    style = es.get("style", "gloss")
    if style == "glow":
        m0 = MT.glow_eye(es.get("color", "#59f2ff"), es.get("strength", 5.0), es.get("rim", 0.55))
    elif style == "fog":
        m0 = MT.fog_eye(es.get("color", "#8b63e6"), es.get("strength", 3.0))
    else:
        m0 = MT.eye_gloss()
    me = md.to_mesh(name, [m0, MT.eye_highlight()], sharp_angle=None)
    me.transform(Matrix.Translation((0, 0, t.bz)))
    return me


# ============================================================================ the rig
class Gim:
    """Handle returned by build_gim().  See the module docstring for the rig layout."""

    def __init__(self, name):
        self.name = name
        self.root = None
        self.body = None            # squash / lean pivot
        self.body_obj = None
        self.feet = []
        self.foot_rest = []
        self.eyes = None
        self.brows = []
        self.brow_rest = []
        self.parts = {}
        self.jiggle = []
        self.spec = {}
        self.tris = 0
        self.build_seconds = 0.0
        self.pz = PIVOT_Z
        self.hl_default = False

    # ---------------------------------------------------------------- eyes
    def eyes_set(self, expr="neutral", **weights):
        """Set an expression by name (see EXPRESSIONS) and/or raw shape-key weights.
        eyes_set("happy"), eyes_set("angry", wide=0.3), eyes_set(blinkL=1).  Look keys are kept."""
        if self.eyes is None or self.eyes.data.shape_keys is None:
            return self
        kb = self.eyes.data.shape_keys.key_blocks
        w = dict(EXPRESSIONS.get(expr, {})) if expr else {}
        w.update(weights)
        keep = ("lookL", "lookR", "lookU", "lookD", "hl_off")
        for k in EYE_KEYS:
            if k in kb and (k not in keep or k in w):
                kb[k].value = float(w.get(k, 0.0))
        return self

    def look(self, x=0.0, y=0.0):
        """Slide the eyes over the body: x = +1 fully to the gim's left, -1 right; y = +1 up, -1 down."""
        if self.eyes is None or self.eyes.data.shape_keys is None:
            return self
        kb = self.eyes.data.shape_keys.key_blocks
        kb["lookL"].value, kb["lookR"].value = max(x, 0.0), max(-x, 0.0)
        kb["lookU"].value, kb["lookD"].value = max(y, 0.0), max(-y, 0.0)
        return self

    def blink(self, v=1.0, side=None):
        """Close the eyes (0 open .. 1 shut).  side "L"/"R" for a wink."""
        if self.eyes is None or self.eyes.data.shape_keys is None:
            return self
        kb = self.eyes.data.shape_keys.key_blocks
        if side in (None, "L"):
            kb["blinkL"].value = v
        if side in (None, "R"):
            kb["blinkR"].value = v
        return self

    def highlights(self, on=True):
        """Show / hide the painted eye highlights."""
        if self.eyes is not None and self.eyes.data.shape_keys and "hl_off" in self.eyes.data.shape_keys.key_blocks:
            self.eyes.data.shape_keys.key_blocks["hl_off"].value = 0.0 if on else 1.0
        return self

    # ---------------------------------------------------------------- body
    def squash(self, amount=0.0, keep_volume=True):
        """amount > 0 squashes (0.3 = 30 % shorter and wider), amount < 0 stretches.  The pivot is
        at the base of the body, so the body stays on its feet and every accessory follows."""
        sz = 1.0 - amount
        sxy = 1.0 / math.sqrt(sz) if keep_volume else 1.0
        self.body.scale = (sxy, sxy, sz)
        return self

    def lean(self, fwd=0.0, side=0.0, twist=0.0):
        """Lean the body (radians): fwd > 0 tips the face down / forward, side > 0 tips to its left."""
        self.body.rotation_euler = (-side, fwd, twist)
        return self

    def bob(self, dz=0.0, dx=0.0, dy=0.0):
        """Offset the body from its rest position (root space units)."""
        self.body.location = (dx, dy, self.pz + dz)
        return self

    def foot(self, side, fwd=0.0, out=0.0, lift=0.0, pitch=0.0, roll=0.0, yaw=0.0):
        """Pose one foot.  side "L"/"R" or 0/1.  fwd/out/lift are offsets from rest (root units;
        out > 0 moves away from the centre line); pitch > 0 points the toe down, roll > 0 splays."""
        i = {"L": 0, "R": 1}.get(side, side)
        f = self.feet[i]
        sgn = 1.0 if i == 0 else -1.0
        r = self.foot_rest[i]
        f.location = (r.x + fwd, r.y + sgn * out, r.z + lift)
        f.rotation_euler = (-sgn * roll, pitch, sgn * yaw)
        return self

    def brows_set(self, angle=None, lift=0.0):
        """Angle of the brows (radians; > 0 = angry, inner ends down; < 0 = worried) and lift along the surface."""
        for i, b in enumerate(self.brows):
            rest, a0 = self.brow_rest[i]
            a = a0 if angle is None else angle
            sgn = 1.0 if i == 0 else -1.0
            b.matrix_basis = rest @ Matrix.Translation((0, 0, lift)) @ Matrix.Rotation(sgn * a, 4, "X")
        return self

    def sway(self, pitch=0.0, roll=0.0, only=None):
        """Rotate every jiggle part (or those whose name contains `only`) by pitch (about +Y:
        > 0 tips forward) and roll (about +X) scaled by the part's own `amount` - a quick,
        art-directable overlap pose.  For simulated follow-through use bake_jiggle()."""
        for j in self.jiggle:
            if only and only not in j["name"]:
                continue
            e = j["rest_rot"]
            j["obj"].rotation_euler = (e[0] + roll * j["amount"], e[1] + pitch * j["amount"], e[2])
        return self

    def reset(self):
        """Back to the neutral pose."""
        self.body.scale = (1, 1, 1)
        self.body.rotation_euler = (0, 0, 0)
        self.body.location = (0, 0, self.pz)
        for i in (0, 1):
            self.foot(i)
        self.eyes_set("neutral")
        self.highlights(self.hl_default)
        self.look(0, 0)
        self.brows_set()
        self.sway(0, 0)
        return self

    def walk_pose(self, phase, stride=0.16, lift=0.10, bounce=0.035, lean=0.10):
        """Pose a waddling walk at `phase` (0..1 = one full cycle, left foot leads at 0).
        Mirrors the reference walk: feet swing like flippers under a body that leans into the
        step, squashes on contact and stretches at the top of the bounce; jiggle parts lag."""
        a = phase * G.TAU
        for i, ph in ((0, 0.0), (1, math.pi)):
            s = math.sin(a + ph)
            c = math.cos(a + ph)
            up = max(0.0, c)                    # the foot is in the air while it travels forward
            self.foot(i, fwd=stride * s, lift=lift * up, pitch=-0.55 * up * (1 if s < 0.3 else 0.6) + 0.25 * max(0, -c) * s,
                      roll=0.05 * up)
        b2 = math.cos(2 * a)                     # two bounces per cycle
        self.bob(dz=bounce * (0.5 - 0.5 * b2) - bounce * 0.4)
        self.squash(0.07 * b2)
        self.lean(fwd=lean + 0.03 * b2, side=0.07 * math.sin(a), twist=0.10 * math.sin(a))
        self.sway(pitch=-0.35 * math.sin(2 * a + 0.9), roll=0.25 * math.sin(a + 0.9))
        return self

    def objects(self):
        """Every object of this gim (root first)."""
        out = [self.root, self.body, self.body_obj] + self.feet + ([self.eyes] if self.eyes else []) + self.brows
        return out + [o for o in self.parts.values() if o not in out]

    def key(self, frame):
        """Insert keyframes for every animatable control at `frame`."""
        for o in [self.root, self.body] + self.feet + self.brows + [j["obj"] for j in self.jiggle]:
            o.keyframe_insert("location", frame=frame)
            o.keyframe_insert("rotation_euler", frame=frame)
            o.keyframe_insert("scale", frame=frame)
        if self.eyes is not None and self.eyes.data.shape_keys:
            for kb in self.eyes.data.shape_keys.key_blocks[1:]:
                kb.keyframe_insert("value", frame=frame)
        return self

    def bake_jiggle(self, f0, f1, stiffness=0.22, damping=0.72, gain=1.0):
        """Simulated follow-through: after the body / root are animated, run a damped spring per
        jiggle part over frames f0..f1 and keyframe its rotation.  Each part's tip lags behind the
        motion of its pivot.  Deterministic."""
        sc = bpy.context.scene
        state = {}
        for f in range(f0, f1 + 1):
            sc.frame_set(f)
            for j in self.jiggle:
                o = j["obj"]
                par = o.parent.matrix_world if o.parent else Matrix.Identity(4)
                piv = par @ Vector(j["rest_loc"])
                rot = par.to_3x3().normalized()
                tip_rest = piv + rot @ (Vector(j.get("dir", (0, 0, 1))) * j["length"])
                st = state.get(j["name"])
                if st is None:
                    st = state[j["name"]] = {"p": tip_rest.copy(), "v": Vector((0, 0, 0))}
                st["v"] = st["v"] * damping + (tip_rest - st["p"]) * stiffness
                st["p"] = st["p"] + st["v"]
                d = rot.inverted() @ (st["p"] - tip_rest)
                k = gain * j["amount"] / max(j["length"], 1e-3)
                ax = Vector(j.get("dir", (0, 0, 1)))
                rv = ax.cross(d) * k                      # small-angle rotation vector
                e = j["rest_rot"]
                lim = 0.9
                o.rotation_euler = (e[0] + max(-lim, min(lim, rv.x)), e[1] + max(-lim, min(lim, rv.y)),
                                    e[2] + max(-lim, min(lim, rv.z)))
                o.keyframe_insert("rotation_euler", frame=f)
        return self


# ============================================================================ build
def _new_obj(name, data, parent, loc=(0, 0, 0)):
    o = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(o)
    o.parent = parent
    o.location = loc
    return o


def _set_mat(obj, mat, slot=0):
    """Object-level material so the mesh datablock can be shared by every gim."""
    while len(obj.material_slots) <= slot:
        obj.data.materials.append(None)
    obj.material_slots[slot].link = "OBJECT"
    obj.material_slots[slot].material = mat


def _tris(me):
    n = np.empty(len(me.polygons), dtype=np.int32)
    me.polygons.foreach_get("loop_total", n)
    return int((n - 2).sum())


def build_gim(spec=None, **kw):
    """Build one gim and return its Gim handle.

    spec keys (all optional):
      name         object name prefix                       ("Gim")
      body         body colour, '#rrggbb' or sRGB tuple     ('#3fb8a6')
      feet         foot colour                              (= body)
      scale        uniform size (root scale)                (1.0)  - Dot the child uses 0.72
      detail       1 film (default; also fine for crowds), 2 hero close-up (one more subdivision
                   level of body and feet), 0 = same meshes as 1
      at           (x, y) root location, heading = radians about Z
      skin         dict passed to gimlib_mats.skin (rough, mottled, mottled_amount)
      eyes         dict: style 'gloss' (default) | 'glow' (self-lit, Glitch) | 'fog' (dull glowing
                   core, used with fx 'fogged') | 'none'; color, strength (glow / fog), scale, spacing,
                   z (height offset), bulge, sink (set the eye below the surface, for sockets),
                   look_y (rest offset; the director's own file has look_y =
                   template.eye_look_default), highlights (bool, default False: painted highlights
                   exist on every gim but start hidden - toggle with gim.highlights())
      brows        dict: color, angle (rad, > 0 angry), length, thick, gap  -> gim.brows
      accessories  list of dicts {"kind": <name in ACCESSORIES>, ...parameters}
      fx           'fogged' | 'glitch' | None: body treatments that cut into the director's mesh
                   (gimlib_fx); their options go in spec["fogged"] / spec["glitch"]
    Extra keyword arguments override spec entries."""
    t0 = time.time()
    spec = dict(spec or {})
    spec.update(kw)
    t = gim_template()
    name = spec.get("name", "Gim")
    g = Gim(name)
    g.spec = spec
    detail = int(spec.get("detail", 1))
    bcol = spec.get("body", "#3fb8a6")
    fcol = spec.get("feet", bcol)
    sc = float(spec.get("scale", 1.0))
    at = spec.get("at", (0.0, 0.0))

    g.root = _new_obj(name, None, None, (at[0], at[1], 0.0))
    g.root.scale = (sc, sc, sc)
    g.root.rotation_euler = (0, 0, spec.get("heading", 0.0))
    g.root.empty_display_size = 0.2
    g.body = _new_obj(name + "_pivot", None, g.root, (0, 0, PIVOT_Z))
    g.body.empty_display_size = 0.1

    ctx = ACC.Ctx(t.surf, t, spec)
    skin_kw = dict(spec.get("skin", {}))
    body_mat = MT.skin(bcol, **skin_kw)
    fx = spec.get("fx")
    fx_parts = []
    body_me = t.body[{0: 1, 1: 1, 2: 2}[detail]]
    if fx == "glitch":
        body_me, fx_parts = FX.glitch_body(ctx, t.body[2], spec.get("glitch", {}))
    elif fx == "fogged":
        body_me, fx_parts = FX.fogged_body(ctx, t.body[2], spec.get("fogged", {}))
    g.body_obj = _new_obj(name + "_body", body_me, g.body)
    _set_mat(g.body_obj, body_mat)
    g.tris += _tris(body_me)

    foot_mat = MT.skin(fcol, **skin_kw)
    for i, (ms, hip) in enumerate(t.feet):
        me = ms[{0: 0, 1: 0, 2: 1}[detail]]
        if fx == "glitch":
            me = FX.glitch_foot(ctx, ms[1], hip, 1.0 if i == 0 else -1.0, spec.get("glitch", {}))
        f = _new_obj(name + ("_footL", "_footR")[i], me, g.root, hip)
        _set_mat(f, foot_mat)
        g.feet.append(f)
        g.foot_rest.append(hip.copy())
        g.tris += _tris(me)

    # ---- eyes
    es = dict(spec.get("eyes", {}))
    if es.get("style", "gloss") != "none":
        es.setdefault("highlight", True)            # the highlight geometry always exists ...
        me = _eye_mesh(t, es, name + "_eyes")
        g.eyes = _new_obj(name + "_eyes", me, g.body)
        g.eyes.shape_key_add(name="Basis")
        off = np.array([0, 0, t.bz])
        for k in EYE_KEYS:
            P = _eye_points(t, es, {k: 1.0}, es.get("highlight", True)) + off
            kb = g.eyes.shape_key_add(name=k)
            kb.data.foreach_set("co", P.astype(np.float32).ravel())
            kb.slider_min, kb.slider_max = -0.5, 1.5
        g.hl_default = bool(es.get("highlights", False))      # ... but is tucked away unless asked for
        g.highlights(g.hl_default)
        g.tris += _tris(me)
    # ---- brows
    bs = spec.get("brows")
    if bs:
        for i, sgn in enumerate((1.0, -1.0)):
            md, mats, mat4 = ACC.brow(ctx, sgn, **{k: v for k, v in bs.items() if k != "angle"})
            me = md.to_mesh(name + "_brow" + "LR"[i], mats)
            o = _new_obj(name + "_brow" + "LR"[i], me, g.body)
            rest = Matrix.Translation((0, 0, t.bz)) @ mat4
            g.brows.append(o)
            g.brow_rest.append((rest, float(bs.get("angle", 0.35))))
            g.tris += md.tri_count()
        g.brows_set()

    # ---- accessories
    parts = list(fx_parts)
    for a in spec.get("accessories", []):
        a = dict(a)
        kind = a.pop("kind")
        parts += ACCESSORIES[kind](ctx, **a)
    off = Vector((0, 0, t.bz))
    for p in parts:
        piv = Vector(p.get("pivot") or (0, 0, 0))
        me = p["md"].to_mesh(name + "_" + p["name"], p["mats"], origin=tuple(piv),
                             sharp_angle=p.get("sharp", 40.0))
        par = g.parts.get(p.get("parent")) if p.get("parent") else None
        if par is not None:
            ppiv = Vector(par["_pivot"])
            o = _new_obj(name + "_" + p["name"], me, par, piv - ppiv)
        else:
            o = _new_obj(name + "_" + p["name"], me, g.body, piv + off)
        o["_pivot"] = tuple(piv)
        if p.get("shape_keys"):
            o.shape_key_add(name="Basis")
            for kname, P in p["shape_keys"].items():
                kb = o.shape_key_add(name=kname)
                kb.data.foreach_set("co", (np.asarray(P) - np.array(piv)).astype(np.float32).ravel())
        g.parts[p["name"]] = o
        g.tris += p["md"].tri_count()
        if p.get("jiggle"):
            j = dict(p["jiggle"])
            g.jiggle.append({"name": p["name"], "obj": o, "rest_loc": tuple(o.location),
                             "rest_rot": tuple(o.rotation_euler), "length": j.get("length", 0.15),
                             "amount": j.get("amount", 1.0), "dir": j.get("dir", (0, 0, 1))})
    g.build_seconds = time.time() - t0
    return g


def instance_gim(src, name, at=(0.0, 0.0), body=None, feet=None):
    """Cheap copy of a built gim for crowds: every mesh datablock is shared (Cycles instances
    them), only the tiny eye mesh is duplicated so each copy can blink on its own.
    body / feet recolour the copy (object-level materials)."""
    g = Gim(name)
    g.spec = dict(src.spec)
    mapping = {}
    for o in src.objects():
        c = o.copy()
        if o is src.eyes and o.data is not None:
            c.data = o.data.copy()
        c.name = o.name.replace(src.name, name, 1)
        bpy.context.scene.collection.objects.link(c)
        mapping[o] = c
    for o, c in mapping.items():
        if o.parent in mapping:
            c.parent = mapping[o.parent]
    g.root = mapping[src.root]
    g.body = mapping[src.body]
    g.body_obj = mapping[src.body_obj]
    g.feet = [mapping[f] for f in src.feet]
    g.foot_rest = [v.copy() for v in src.foot_rest]
    g.eyes = mapping.get(src.eyes)
    g.brows = [mapping[b] for b in src.brows]
    g.brow_rest = list(src.brow_rest)
    g.parts = {k: mapping[o] for k, o in src.parts.items()}
    g.jiggle = [dict(j, obj=mapping[j["obj"]]) for j in src.jiggle]
    g.tris = src.tris
    g.root.location = (at[0], at[1], 0.0)
    sk = dict(src.spec.get("skin", {}))
    if body is not None:
        _set_mat(g.body_obj, MT.skin(body, **sk))
        g.spec["body"] = body
    if feet is not None or body is not None:
        fm = MT.skin(feet if feet is not None else body, **sk)
        for f in g.feet:
            _set_mat(f, fm)
    return g


# ============================================================================ showcase cast
from gim_cast import SHOWCASE          # noqa: E402  (specs only - kept in their own file for readability)


def build_showcase(which, **kw):
    """Build one of the showcase gims by name (see SHOWCASE.keys()); keyword arguments override
    spec entries, e.g. build_showcase("ChefByte", name="Chef2", at=(2, 0))."""
    spec = dict(SHOWCASE[which])
    spec.setdefault("name", which)
    return build_gim(spec, **kw)
