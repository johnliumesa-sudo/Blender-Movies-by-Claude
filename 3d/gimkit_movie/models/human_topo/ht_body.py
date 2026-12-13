"""ht_body -- proportions, skeleton, analytic skin-weight fields, armature and posing.

Everything is laid out in the rest pose: standing on z=0, facing +X, arms out
along +/-Y (T-pose), +Y = the character's left (suffix _L).
"""
import math
import bpy
from mathutils import Vector, Quaternion
from ht_core import ss, lerp, wnorm, sinterp, interp

SIDES = ((1, "L"), (-1, "R"))

REQUIRED_BONES = ["Hips", "Spine", "Chest", "Neck", "Head", "Jaw", "UpperArm_L", "UpperArm_R", "ForeArm_L",
                  "ForeArm_R", "Hand_L", "Hand_R", "Thigh_L", "Thigh_R", "Shin_L", "Shin_R", "Foot_L", "Foot_R"]


class Body:
    """Landmarks and bare-body sections derived from a spec. All metres."""

    def __init__(self, spec):
        g = spec.get
        H = g("height", 1.50)
        self.H = H
        self.k = k = H / 1.50                      # overall scale against the 1.50 m reference kid
        self.head_h = g("head_h", 0.309 * (0.55 + 0.45 * k))   # chin -> crown; heads shrink slower than bodies
        self.head_s = self.head_h / 0.309
        hair_allow = g("hair_allow", 0.045) * self.head_s
        self.crown = H - hair_allow
        self.chin = self.crown - self.head_h
        c = self.chin
        legs = g("legs", 1.0)                       # leg-length factor (adults ~1.06)
        build = g("build", 1.0)                     # girth factor
        self.build = build
        self.neck_base = c - 0.062 * self.head_s
        self.hip_z = 0.557 * c * legs
        self.crotch_z = self.hip_z - 0.070 * k
        self.knee_z = self.hip_z * 0.566
        self.ankle_z = 0.085 * k
        t0 = self.hip_z
        t1 = self.neck_base
        self.spine_z = lerp(t0, t1, 0.26)
        self.chest_z = lerp(t0, t1, 0.53)
        self.sh_z = lerp(t0, t1, 0.895)
        self.waist_z = lerp(t0, t1, 0.27)
        self.sh_y = 0.148 * k * g("shoulders", 1.0)
        self.hip_y = 0.085 * k * g("hips", 1.0)
        self.leg_y = self.hip_y * 1.01
        arm = g("arms", 1.0) * k
        self.el_y = self.sh_y + 0.197 * arm
        self.wr_y = self.el_y + 0.195 * arm
        self.hand_len = 0.165 * k * g("hands", 1.0)
        self.foot_len = 0.215 * k * g("feet", 1.0)
        self.neck_r = 0.043 * self.head_s * g("neck", 1.0)
        self.head_x = 0.004 * k                     # head-local origin (chin axis) in body x
        self.spec = spec
        self.bones = {}                             # name -> (head, tail, parent, deform)
        self.eye_centres = {}
        # bare torso half-widths / depths (z, half width, front, back)
        w = k * build
        hipw = 0.128 * w * g("hips", 1.0)
        shw = g("shoulders", 1.0)
        self._torso = [
            (self.crotch_z - 0.02, hipw * 0.92, 0.078 * w, 0.085 * w),
            (self.hip_z, hipw, 0.082 * w, 0.090 * w),
            (self.waist_z, 0.108 * w * (0.5 + 0.5 * g("hips", 1.0)), 0.078 * w, 0.074 * w),
            (self.chest_z + 0.03 * k, 0.126 * w * shw, 0.084 * w + g("bust", 0.0), 0.078 * w),
            (self.sh_z - 0.03 * k, 0.132 * w * shw, 0.080 * w, 0.080 * w),
            (self.sh_z + 0.035 * k, 0.110 * w * shw, 0.062 * w, 0.072 * w),
        ]

    # ---- bare-body sections
    def torso(self, z):
        """(half width, front depth, back depth) of the bare torso at height z."""
        zs = [r[0] for r in self._torso]
        return tuple(sinterp(z, zs, [r[i] for r in self._torso]) for i in (1, 2, 3))

    def arm_r(self, y):
        """Bare arm radius at lateral distance y."""
        b = self.k * (0.85 + 0.15 * self.build)
        return interp(abs(y), (self.sh_y, self.sh_y + 0.08 * self.k, self.el_y, self.el_y + 0.06 * self.k, self.wr_y),
                      (0.040 * b, 0.037 * b, 0.031 * b, 0.032 * b, 0.0235 * b))

    def leg_r(self, z):
        b = self.k * (0.8 + 0.2 * self.build)
        return interp(z, (self.ankle_z, self.ankle_z + 0.10 * self.k, self.knee_z, self.knee_z + 0.12 * self.k,
                          self.crotch_z), (0.031 * b, 0.040 * b, 0.046 * b, 0.056 * b, 0.066 * b))

    # ---- skeleton
    def skeleton(self):
        k = self.k
        B = self.bones
        hx = -0.006 * k
        B["Root"] = ((0, 0, 0), (0, 0.25 * k, 0), None, False)
        B["Hips"] = ((hx, 0, self.hip_z + 0.02 * k), (hx, 0, self.spine_z), "Root", True)
        B["Spine"] = ((hx, 0, self.spine_z), (hx, 0, self.chest_z), "Hips", True)
        B["Chest"] = ((hx, 0, self.chest_z), (hx - 0.004, 0, self.neck_base), "Spine", True)
        B["Neck"] = ((hx - 0.006, 0, self.neck_base), (hx - 0.004, 0, self.chin + 0.012 * self.head_s), "Chest", True)
        hs = self.head_s
        B["Head"] = (B["Neck"][1], (hx, 0, self.chin + 0.20 * hs), "Neck", True)
        jp = (self.head_x - 0.025 * hs, 0, self.chin + 0.095 * hs)
        B["Jaw"] = (jp, (self.head_x + 0.085 * hs, 0, self.chin + 0.012 * hs), "Head", True)
        for s, n in SIDES:
            if s in self.eye_centres:
                ec = self.eye_centres[s]
                B["Eye_" + n] = (ec, (ec[0] + 0.05 * hs, ec[1], ec[2]), "Head", True)
            sh = (hx, s * self.sh_y, self.sh_z)
            B["Clavicle_" + n] = ((hx + 0.01, s * 0.025 * k, self.sh_z + 0.02 * k), sh, "Chest", True)
            B["UpperArm_" + n] = (sh, (hx, s * self.el_y, self.sh_z), "Clavicle_" + n, True)
            B["ForeArm_" + n] = ((hx, s * self.el_y, self.sh_z), (hx, s * self.wr_y, self.sh_z), "UpperArm_" + n, True)
            B["Hand_" + n] = ((hx, s * self.wr_y, self.sh_z), (hx, s * (self.wr_y + 0.45 * self.hand_len), self.sh_z),
                              "ForeArm_" + n, True)
            hp = (hx, s * self.hip_y, self.hip_z)
            kn = (hx + 0.004 * k, s * self.leg_y, self.knee_z)
            an = (hx - 0.004 * k, s * self.leg_y, self.ankle_z)
            ball = (hx + 0.105 * self.foot_len / 0.215, s * self.leg_y * 1.03, 0.022 * k)
            toe = (hx + 0.170 * self.foot_len / 0.215, s * self.leg_y * 1.04, 0.022 * k)
            B["Thigh_" + n] = (hp, kn, "Hips", True)
            B["Shin_" + n] = (kn, an, "Thigh_" + n, True)
            B["Foot_" + n] = (an, ball, "Shin_" + n, True)
            B["Toe_" + n] = (ball, toe, "Foot_" + n, True)
        return B

    # ---- analytic skin-weight fields (position -> {bone: weight})
    def w_spine(self, p):
        z = p[2]
        t1 = ss(self.spine_z - 0.055 * self.k, self.spine_z + 0.055 * self.k, z)
        t2 = ss(self.chest_z - 0.055 * self.k, self.chest_z + 0.055 * self.k, z)
        t3 = ss(self.neck_base - 0.005, self.neck_base + 0.045 * self.head_s, z) * ss(0.11 * self.k, 0.06 * self.k, abs(p[1]))
        return {"Hips": 1 - t1, "Spine": t1 * (1 - t2), "Chest": t2 * (1 - t3), "Neck": t3}

    def w_arm_chain(self, p, n):
        y = abs(p[1])
        k = self.k
        te = ss(self.el_y - 0.040 * k, self.el_y + 0.040 * k, y)
        tw = ss(self.wr_y - 0.022 * k, self.wr_y + 0.020 * k, y)
        return {"UpperArm_" + n: 1 - te, "ForeArm_" + n: te * (1 - tw), "Hand_" + n: tw}

    def arm_factor(self, p):
        k = self.k
        u = abs(p[1]) - self.sh_y + 0.50 * (p[2] - self.sh_z)
        return ss(-0.060 * k, 0.035 * k, u)

    def w_upper(self, p):
        """Torso + arms (shirts, hoodies, jackets, bare arms)."""
        n = "L" if p[1] >= 0 else "R"
        a = self.arm_factor(p)
        w = {}
        for b, v in self.w_spine(p).items():
            w[b] = v * (1 - a)
        # a little clavicle between chest and arm
        cl = 4.0 * a * (1 - a) * 0.35
        for b, v in self.w_arm_chain(p, n).items():
            w[b] = w.get(b, 0.0) + v * a * (1 - cl)
        w["Clavicle_" + n] = a * cl
        return wnorm(w)

    def leg_factor(self, p):
        k = self.k
        y = abs(p[1])
        zc = self.crotch_z + (self.hip_z + 0.045 * k - self.crotch_z) * min(1.0, y / (self.hip_y * 1.75))
        return ss(zc + 0.035 * k, zc - 0.045 * k, p[2])

    def w_leg_chain(self, p, n):
        k = self.k
        z = p[2]
        tk = ss(self.knee_z + 0.045 * k, self.knee_z - 0.045 * k, z)
        ta = ss(self.ankle_z + 0.035 * k, self.ankle_z - 0.02 * k, z)
        return {"Thigh_" + n: 1 - tk, "Shin_" + n: tk * (1 - ta), "Foot_" + n: ta}

    def w_lower(self, p):
        """Hips + legs (trousers, skirts, bare legs)."""
        n = "L" if p[1] >= 0 else "R"
        l = self.leg_factor(p)
        w = {}
        for b, v in self.w_spine(p).items():
            w[b] = v * (1 - l)
        for b, v in self.w_leg_chain(p, n).items():
            w[b] = w.get(b, 0.0) + v * l
        return wnorm(w)

    def w_foot(self, p):
        n = "L" if p[1] >= 0 else "R"
        ball = self.bones["Toe_" + n][0][0]
        t = ss(ball - 0.012 * self.k, ball + 0.02 * self.k, p[0]) * ss(0.075 * self.k, 0.04 * self.k, p[2])
        ts = ss(self.ankle_z + 0.03 * self.k, self.ankle_z + 0.09 * self.k, p[2])
        return wnorm({"Foot_" + n: (1 - t) * (1 - ts), "Toe_" + n: t * (1 - ts), "Shin_" + n: ts})


# ---------------------------------------------------------------- armature --

def make_armature(name, bones, location=(0, 0, 0)):
    data = bpy.data.armatures.new(name + "Rig")
    arm = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(arm)
    data.display_type = 'STICK'
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    arm.select_set(True)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode='EDIT')
    for bname, (head, tail, parent, deform) in bones.items():
        b = data.edit_bones.new(bname)
        b.head, b.tail = head, tail
        b.use_deform = deform
        if parent:
            b.parent = data.edit_bones[parent]
            b.use_connect = False
    bpy.ops.object.mode_set(mode='OBJECT')
    for pb in arm.pose.bones:
        pb.rotation_mode = 'QUATERNION'
    arm.location = location
    return arm


def skin(obj, arm):
    obj.parent = arm
    mod = obj.modifiers.new("Armature", 'ARMATURE')
    mod.object = arm
    return mod


def set_pose(arm, name, pitch=0.0, yaw=0.0, roll=0.0, frame=None):
    """Rotate a bone about the character's own axes (same convention as the
    film's pose library): pitch = tip forward/up about the left-right axis,
    yaw = turn to the character's left, roll = lean to the character's right."""
    pb = arm.pose.bones[name]
    rest = pb.bone.matrix_local.to_3x3()
    turn = (Quaternion((0, 0, 1), yaw) @ Quaternion((0, 1, 0), -pitch) @ Quaternion((1, 0, 0), roll)).to_matrix()
    pb.rotation_mode = 'QUATERNION'
    pb.rotation_quaternion = (rest.inverted() @ turn @ rest).to_quaternion()
    if frame is not None:
        pb.keyframe_insert("rotation_quaternion", frame=frame)


def set_lift(arm, height, forward=0.0, frame=None):
    root = arm.pose.bones["Root"]
    rest = root.bone.matrix_local.to_3x3()
    root.location = rest.inverted() @ Vector((forward, 0, height))
    if frame is not None:
        root.keyframe_insert("location", frame=frame)


def apply_pose(arm, pose, lift=0.0, forward=0.0):
    """pose: {bone: (pitch, yaw, roll)}; unspecified bones return to rest."""
    for pb in arm.pose.bones:
        if pb.name == "Root":
            continue
        if pb.name.startswith("Eye_"):
            continue
        set_pose(arm, pb.name, *pose.get(pb.name, (0, 0, 0)))
    set_lift(arm, lift, forward)


def curl_fingers(arm, amount=0.5, spread=0.0, thumb=None, side=None):
    """Curl all fingers (0 = straight rest, 1 = fist). Uses the finger bones' own hinge axes."""
    for s, n in SIDES:
        if side and n != side:
            continue
        for f in ("Index", "Middle", "Ring", "Pinky"):
            for j in (1, 2, 3):
                bn = "%s%d_%s" % (f, j, n)
                if bn in arm.pose.bones:
                    set_pose(arm, bn, 0, 0, -s * amount * (1.25 if j < 3 else 0.9))
        for j in (1, 2, 3):
            bn = "Thumb%d_%s" % (j, n)
            if bn in arm.pose.bones:
                t = amount if thumb is None else thumb
                set_pose(arm, bn, 0, -s * t * 0.5 * (0.6 if j == 1 else 1.0), -s * t * 0.35)
