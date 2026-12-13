"""Camera guard: after a shot's camera is keyed, nudge each camera angle (one constant move per cut)
so no set piece blocks the cast, nothing sits in the lens and no cast member fills the frame.

For every cut it tries small moves - dolly back along the line of sight, crane up, or dolly in -
and keeps the cheapest one that leaves the most frames clear. Story, timing and aim stay the same;
the lens is lengthened a little on a dolly back so the subjects stay about the same size.

    import camera_guard; camera_guard.apply(shot)      # after shot.finish()
"""
import math

import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

IGNORE = ("Scribble", "CameraTarget", "Puff", "Poof", "Spark", "Confetti")
MIN_CAST_DIST = 1.7          # metres from lens to the nearest cast member
LENS_CLEAR = 1.0             # nothing (set) closer than this to the lens
SAMPLE = 6                   # frames between checks


def _root(o):
    while o.parent is not None:
        o = o.parent
    return o


def _ignored(obj):
    return obj.name.startswith(IGNORE) or _root(obj).name.startswith(IGNORE)


def _cut_index(shot, t):
    idx = -1
    for i, (start, end, *_rest) in enumerate(shot.cutaways):
        if start <= t < end:
            idx = i
    return idx


def _fc(idblock, path):
    ad = idblock.animation_data
    if not ad or not ad.action:
        return None
    return [ad.action.fcurves.find(path, index=i) for i in range(3)] if path == "location" else ad.action.fcurves.find(path)


def _segments(shot, n_frames):
    segs, cur, start = [], None, 1
    for frame in range(1, n_frames + 2):
        t = shot.story((frame - 1) / bpy.context.scene.render.fps)
        i = _cut_index(shot, t)
        if cur is None:
            cur = i
        elif i != cur:
            segs.append((start, frame - 1)); start, cur = frame, i
    segs.append((start, n_frames + 1))
    return segs


def _cast(scene):
    col = bpy.data.collections.get("Outlined")
    if not col:
        return {}, set()
    chars = {o.name for o in col.objects if o.type == "ARMATURE"}
    meshes = {}
    for o in col.objects:
        if o.type == "MESH":
            r = _root(o).name
            if r in chars:
                meshes.setdefault(r, []).append(o)
    cast = {k: v for k, v in meshes.items() if not k.startswith(("Rabbit", "Shopper", "Monk", "Guest"))}
    return cast, chars


def _boxes(dg, meshes):
    lo = Vector((1e9, 1e9, 1e9)); hi = -lo
    for m in meshes:
        if m.hide_render:
            continue
        me = m.evaluated_get(dg)
        for c in me.bound_box:
            w = me.matrix_world @ Vector(c)
            lo = Vector(map(min, lo, w)); hi = Vector(map(max, hi, w))
    return lo, hi


def _ray(scene, dg, origin, target, chars, stop_at=None):
    """First thing hit going from origin to target: (name or None, distance, is_floor)."""
    d = target - origin
    length = d.length
    d.normalize()
    o, gone = origin.copy(), 0.0
    for _ in range(8):
        ok, loc, nrm, idx, obj, mw = scene.ray_cast(dg, o, d, distance=length - gone + 0.01)
        if not ok:
            return None, length, False
        gone += (loc - o).length
        if _ignored(obj):
            o = loc + d * 0.003; continue
        return _root(obj).name, gone, nrm.z > 0.7
    return None, length, False


def apply(shot, verbose=True):
    scene = bpy.context.scene
    n_frames = round(shot.seconds * scene.render.fps)
    cam, tgt = shot.cam, shot.target
    pf, tf, lf = _fc(cam, "location"), _fc(tgt, "location"), _fc(cam.data, "lens")
    if not pf or None in pf or not tf or None in tf:
        return
    cast, chars = _cast(scene)
    if not cast:
        return
    P = lambda f: Vector([c.evaluate(f) for c in pf])
    T = lambda f: Vector([c.evaluate(f) for c in tf])
    moves = [(0, 0, 0)]
    for b in (0.6, 1.2, 2.0, 3.0, 4.5):
        moves.append((b, 0, 0))
    for u in (0.6, 1.2, 2.0):
        for b in (0, 1.2, 2.5):
            moves.append((b, u, 0))
    for s in (1.2, -1.2, 2.2, -2.2):          # sidestep
        for b in (0, 1.5):
            moves.append((b, 0, s))
    report = []
    for (f0, f1) in _segments(shot, n_frames):
        frames = list(range(f0, f1 + 1, SAMPLE)) or [f0]
        cost = {m: 0.0 for m in moves}
        for f in frames:
            scene.frame_set(f)
            dg = bpy.context.evaluated_depsgraph_get()
            cam_e = cam.evaluated_get(dg)
            p0, t0 = P(f), T(f)
            view = (t0 - p0)
            if view.length < 1e-3:
                continue
            fwd = view.normalized()
            side = fwd.cross(Vector((0, 0, 1)))
            if side.length < 1e-3:
                side = Vector((1, 0, 0))
            side.normalize()
            # which cast members matter in this frame (original camera)
            boxes = {k: _boxes(dg, v) for k, v in cast.items()}
            important = []
            for k, (lo, hi) in boxes.items():
                if lo.x > hi.x:
                    continue
                centre = (lo + hi) / 2
                head = Vector((centre.x, centre.y, hi.z - 0.12 * (hi.z - lo.z)))
                sc = world_to_camera_view(scene, cam_e, centre)
                if sc.z > 0 and -0.1 <= sc.x <= 1.1 and -0.1 <= sc.y <= 1.1 and (centre - p0).length < 25:
                    important.append((k, head, centre, lo, hi))
            for m in moves:
                b, u, s = m
                p = p0 - fwd * b + Vector((0, 0, u)) + side * s
                bad = 0.0
                for k, head, centre, lo, hi in important:
                    # distance to the box
                    q = Vector((min(max(p.x, lo.x), hi.x), min(max(p.y, lo.y), hi.y), min(max(p.z, lo.z), hi.z)))
                    if (q - p).length < MIN_CAST_DIST:
                        bad += 2.0
                    for pt in (head, centre):
                        name, dist, floor = _ray(scene, dg, p, pt, chars)
                        if name is not None and name not in chars and dist < (pt - p).length - 0.3:
                            bad += 1.0 if pt is head else 0.5
                # nothing right in the lens: a small fan of rays around the view axis
                up = side.cross(fwd).normalized()
                for a, c in ((0, 0), (0.25, 0), (-0.25, 0), (0, 0.15), (0, -0.15), (0.25, 0.15), (-0.25, -0.15), (0.25, -0.15), (-0.25, 0.15)):
                    d = (fwd + side * a + up * c).normalized()
                    name, dist, floor = _ray(scene, dg, p, p + d * LENS_CLEAR, chars)
                    if name is not None and name not in chars:
                        bad += 0.7
                cost[m] += bad
        best = min(moves, key=lambda m: (round(cost[m], 3), m[0] + 1.5 * m[1] + abs(m[2])))
        if best != (0, 0, 0) and cost[best] < cost[(0, 0, 0)]:
            b, u, s = best
            for f in range(f0, f1 + 1):
                p0, t0 = P(f), T(f)
                view = t0 - p0
                if view.length < 1e-3:
                    continue
                fwd = view.normalized()
                side = fwd.cross(Vector((0, 0, 1)))
                side = side.normalized() if side.length > 1e-3 else Vector((1, 0, 0))
                cam.location = p0 - fwd * b + Vector((0, 0, u)) + side * s
                cam.keyframe_insert("location", frame=f)
                if lf is not None and b > 0:
                    d0 = view.length
                    cam.data.lens = lf.evaluate(f) * min(1.6, ((d0 + b) / d0) ** 0.6)
                    cam.data.keyframe_insert("lens", frame=f)
            report.append((f0, f1, best, round(cost[(0, 0, 0)], 1), round(cost[best], 1)))
        elif cost[(0, 0, 0)] > 0:
            report.append((f0, f1, "unfixed", round(cost[(0, 0, 0)], 1), None))
    for fc in list(pf) + list(tf):
        for k in fc.keyframe_points:
            k.interpolation = "CONSTANT"
    if lf is not None:
        for k in lf.keyframe_points:
            k.interpolation = "CONSTANT"
    if verbose:
        for r in report:
            print("GUARD", shot.name, r, flush=True)
    scene.frame_set(1)
    return report
