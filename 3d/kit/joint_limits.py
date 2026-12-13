"""Natural joint limits for the person rig (films 3-6).

Every bone pose in the films goes through turkey_model.set_pose(arm, bone, frame, pitch, yaw, roll).
install(tm) wraps it so that, on characters built on the farmer skeleton (bears, elves, penguins,
Klaus, guests, Ines, Mei and the rest), each pose is made anatomically possible before it is keyed:

  * elbows and knees bend one way only (about 0-150 degrees), never backwards;
  * heads, necks, spines, hips, feet and hands stay inside natural ranges, with a soft edge so a
    limit is reached smoothly instead of hitting a wall;
  * head and neck together turn at most about 85 degrees;
  * upper arms may swing freely (about +-170 degrees) but are not twisted around their own axis by
    more than about 45 degrees;
  * Euler wrap is removed (+-2pi jumps) and no joint can pop faster than about 480 degrees a second,
    so there are no one-frame flips.

Angles use set_pose's convention: pitch = nose up / limb forward, yaw = turn to the character's
left, roll = lean to the character's right. The character faces +X and its left is +Y.
"""

import math

from mathutils import Euler, Matrix, Quaternion, Vector

# (lo, hi) for pitch, yaw, roll in radians. None = leave that axis alone.
LIMITS = {
    "ForeArm_L": ((-0.8, 0.8), (-2.6, 0.0), (-0.6, 0.6)),     # elbow: L bends with negative yaw
    "ForeArm_R": ((-0.8, 0.8), (0.0, 2.6), (-0.6, 0.6)),      # elbow: R bends with positive yaw
    "Shin_L": ((-2.6, 0.0), (-0.2, 0.2), (-0.25, 0.25)),      # knee: bends with negative pitch
    "Shin_R": ((-2.6, 0.0), (-0.2, 0.2), (-0.25, 0.25)),
    "Thigh_L": ((-1.0, 2.3), (-0.7, 0.7), (-0.7, 0.7)),
    "Thigh_R": ((-1.0, 2.3), (-0.7, 0.7), (-0.7, 0.7)),
    "Foot_L": ((-1.0, 1.0), (-0.4, 0.4), (-0.4, 0.4)),
    "Foot_R": ((-1.0, 1.0), (-0.4, 0.4), (-0.4, 0.4)),
    "Head": ((-0.75, 0.75), (-1.22, 1.22), (-0.55, 0.55)),
    "Neck": ((-0.6, 0.6), (-0.8, 0.8), (-0.45, 0.45)),
    "Spine": ((-0.9, 0.9), (-0.7, 0.7), (-0.5, 0.5)),
    "Chest": ((-0.9, 0.9), (-0.7, 0.7), (-0.5, 0.5)),
    "Hand_L": ((-1.2, 1.2), (-1.2, 1.2), (-1.2, 1.2)),
    "Hand_R": ((-1.2, 1.2), (-1.2, 1.2), (-1.2, 1.2)),
    "UpperArm_L": ((-1.7, 3.1), (-1.7, 1.7), (-1.6, 1.95)),
    "UpperArm_R": ((-1.7, 3.1), (-1.7, 1.7), (-1.95, 1.6)),
    "Hips": ((-1.7, 1.7), (-1.0, 1.0), (-0.8, 0.8)),
    "Jaw": ((-0.2, 0.65), (-0.2, 0.2), (-0.2, 0.2)),             # positive pitch opens the mouth
}
HEAD_NECK_YAW = 1.45        # head + neck turn together
UPPER_ARM_TWIST = 0.70      # about 40 degrees of twist around the arm's own axis
MAX_STEP = 0.30             # radians per frame on any axis, about 410 degrees a second (no pops)
SOFT = 0.10                 # how gently a limit is approached

_STATE = {}                 # (armature, action, bone) -> (frame, (p, y, r))
_NECK = {}                  # (armature, frame) -> neck yaw
_PERSON = {}
ENABLED = True
COUNT = {"clamped": 0, "twist": 0, "rate": 0}


def _soft(v, lo, hi):
    """Clamp v into [lo, hi] with a smooth knee of width SOFT just inside each limit."""
    if v > hi - SOFT:
        e = v - (hi - SOFT)
        return hi - SOFT + SOFT * math.tanh(e / SOFT)
    if v < lo + SOFT:
        e = (lo + SOFT) - v
        return lo + SOFT - SOFT * math.tanh(e / SOFT)
    return v


def _turn(p, y, r):
    return Quaternion((0, 0, 1), y) @ Quaternion((0, 1, 0), -p) @ Quaternion((1, 0, 0), r)


def _from_turn(q, near=None):
    """(pitch, yaw, roll) of a rotation; near=(p, y, r) picks the Euler closest to it (no flips)."""
    m = q.to_matrix()
    e = m.to_euler("XYZ", Euler((near[2], -near[0], near[1]), "XYZ")) if near else m.to_euler("XYZ")
    return (-e[1], e[2], e[0])


def _untwist(p, y, r, axis, near=None):
    """Limit the twist of a limb around its rest axis, keeping where the limb points."""
    q = _turn(p, y, r)
    a = Vector(axis).normalized()
    proj = Vector((q.x, q.y, q.z)).dot(a)
    twist = Quaternion((q.w, *(a * proj)))
    if twist.magnitude < 1e-9:
        return p, y, r, False
    twist.normalize()
    angle = 2 * math.atan2(Vector((twist.x, twist.y, twist.z)).dot(a), twist.w)
    angle = (angle + math.pi) % (2 * math.pi) - math.pi
    if abs(angle) <= UPPER_ARM_TWIST:
        return p, y, r, False
    swing = q @ twist.inverted()
    keep = Quaternion(a, math.copysign(UPPER_ARM_TWIST, angle))
    return (*_from_turn(swing @ keep, near or (p, y, r)), True)


def is_person(arm):
    key = arm.name
    if key not in _PERSON:
        bones = arm.data.bones
        _PERSON[key] = all(b in bones for b in ("ForeArm_L", "ForeArm_R", "Shin_L", "Head", "Hips"))
    return _PERSON[key]


def fix(arm, name, frame, p, y, r):
    """The natural version of one bone pose (only changes person-rig bones)."""
    if not ENABLED or not is_person(arm):
        return p, y, r
    act = arm.animation_data.action.name if arm.animation_data and arm.animation_data.action else "-"
    key = (arm.name, act, name)
    last = _STATE.get(key)
    val = [p, y, r]
    if last and frame > last[0]:                               # undo +-2pi wrap against the last key
        for i in range(3):
            while val[i] - last[1][i] > math.pi:
                val[i] -= 2 * math.pi
            while val[i] - last[1][i] < -math.pi:
                val[i] += 2 * math.pi
    lim = LIMITS.get(name)
    if lim:
        for i in range(3):
            lo, hi = lim[i]
            v = _soft(val[i], lo, hi)
            if abs(v - val[i]) > 1e-4:
                COUNT["clamped"] += 1
            val[i] = v
    if name.startswith("UpperArm_"):
        b = arm.data.bones[name]
        p2, y2, r2, twisted = _untwist(*val, b.tail_local - b.head_local, last[1] if last else None)
        if twisted:
            COUNT["twist"] += 1
            val = [p2, y2, r2]
    if name == "Neck":
        _NECK[(arm.name, frame)] = val[1]
    elif name == "Head":
        n = _NECK.get((arm.name, frame), 0.0)
        val[1] = max(-HEAD_NECK_YAW - n, min(HEAD_NECK_YAW - n, val[1]))
    if last and frame > last[0]:                               # no pops between keys
        step = MAX_STEP * (frame - last[0])
        for i in range(3):
            d = val[i] - last[1][i]
            if abs(d) > step:
                val[i] = last[1][i] + math.copysign(step, d)
                COUNT["rate"] += 1
    _STATE[key] = (frame, tuple(val))
    return tuple(val)


def share_turn(pose, limit=1.3):
    """A head asked to turn further than head and neck can is helped by the chest and spine (the body
    turns with the look) instead of the neck twisting past what is possible. Works on a pose dict."""
    h = pose.get("Head", (0, 0, 0))
    if abs(h[0]) > 0.65:                                 # looking far up or down: the neck and chest help
        extra, left = h[0] - math.copysign(0.65, h[0]), 0.0
        for bone, cap in (("Neck", 0.5), ("Chest", 0.3)):
            p, y, r = pose.get(bone, (0, 0, 0))
            give = math.copysign(min(abs(extra) - left, max(0.0, cap - abs(p))), extra) if p * extra >= 0 else math.copysign(min(abs(extra) - left, cap), extra)
            pose[bone] = (p + give, y, r)
            left += abs(give)
        pose["Head"] = h = (math.copysign(0.65, h[0]), h[1], h[2])
    n = pose.get("Neck", (0, 0, 0))
    total = h[1] + n[1]
    if abs(total) <= limit:
        return pose
    excess = total - math.copysign(limit, total)
    moved = 0.0
    for bone, cap in (("Chest", 0.5), ("Spine", 0.4)):
        p, y, r = pose.get(bone, (0, 0, 0))
        room = max(0.0, cap - abs(y)) if y * excess >= 0 else cap
        give = math.copysign(min(abs(excess - moved), room), excess)
        pose[bone] = (p, y + give, r)
        moved += give
    pose["Head"] = (h[0], h[1] - excess, h[2])          # what the body could not take is dropped
    return pose


def install(tm):
    """Route every set_pose through fix(). Safe to call more than once."""
    if getattr(tm.set_pose, "_natural", False):
        return
    inner = tm.set_pose

    def set_pose(arm, name, frame, pitch=0.0, yaw=0.0, roll=0.0):
        pitch, yaw, roll = fix(arm, name, frame, pitch, yaw, roll)
        return set_pose.inner(arm, name, frame, pitch, yaw, roll)

    set_pose.inner = inner
    set_pose._natural = True
    tm.set_pose = set_pose


# ------------------------------------------------------------ despiking --
SPIKE = 0.5                 # radians per frame that counts as a pop when the neighbours are calm
SKIP = ("Lid", "Pupil", "Brow", "Jaw", "Net")


def _smooth(k):
    return k * k * (3 - 2 * k)


def despike(frames, poses):
    """Find one-frame pops in a baked shot (a bone jumps much faster than just before and after, e.g.
    a gait or state switch) and ease them over a few keys instead. Works on any rig."""
    bones = set()
    for p in poses:
        bones.update(k for k, v in p.items() if isinstance(v, tuple) and len(v) == 3 and not k.startswith(SKIP))
    fixed = 0
    for bone in bones:
        for ax in range(3):
            vals = [p[bone][ax] if bone in p else None for p in poses]
            if any(v is None for v in vals):
                continue
            for _ in range(6):
                vel = [abs(vals[i + 1] - vals[i]) / max(1, frames[i + 1] - frames[i]) for i in range(len(vals) - 1)]
                spikes = [i for i, d in enumerate(vel)
                          if d > SPIKE and d > 2.0 * max(vel[i - 1] if i else 0.0, vel[i + 1] if i + 1 < len(vel) else 0.0)]
                if not spikes:
                    break
                for i in spikes:
                    a, b = max(0, i - 3), min(len(vals) - 1, i + 4)
                    va, vb = vals[a], vals[b]
                    for j in range(a + 1, b):
                        vals[j] = va + (vb - va) * _smooth((frames[j] - frames[a]) / (frames[b] - frames[a]))
                    fixed += 1
            for p, v in zip(poses, vals):
                t = list(p[bone]); t[ax] = v; p[bone] = tuple(t)
    COUNT["despiked"] = COUNT.get("despiked", 0) + fixed
    return poses


def install_bake(fs):
    """Wrap film_scenes.bake: evaluate the whole shot first, despike it, then key it."""
    if getattr(fs.bake, "_natural", False):
        return
    inner = fs.bake

    def bake(arm, name, seconds, pose_at):
        if not ENABLED:
            return bake.inner(arm, name, seconds, pose_at)
        frames, poses = [], []
        for frame, t in fs.frames(seconds):
            frames.append(frame)
            poses.append(dict(pose_at(t)))
        despike(frames, poses)
        lookup = {round(t * 1e6): p for (_, t), p in zip(fs.frames(seconds), poses)}
        return bake.inner(arm, name, seconds, lambda t: dict(lookup[round(t * 1e6)]))

    bake.inner = inner
    bake._natural = True
    fs.bake = bake
