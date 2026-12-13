"""poses -- a few test poses used by render_sheet.py (angles in radians, character space:
(pitch, yaw, roll) per bone, see model.pose)."""
import math
import model

R = math.radians
ARMS_DOWN = {"UpperArm_L": (0, 0, R(-74)), "UpperArm_R": (0, 0, R(74))}

POSES = {
    "t": dict(bones={}),
    "relaxed": dict(bones={**ARMS_DOWN, "ForeArm_L": (0, R(-12), 0), "ForeArm_R": (0, R(12), 0)}, fingers=0.3),
    "walk": dict(bones={
        "Hips": (R(-2), R(-6), 0), "Spine": (R(-2), R(5), 0), "Chest": (R(-2), R(8), 0), "Head": (R(3), R(-5), 0),
        "Thigh_L": (R(32), 0, 0), "Shin_L": (R(-12), 0, 0), "Foot_L": (R(12), 0, 0),
        "Thigh_R": (R(-22), 0, 0), "Shin_R": (R(-40), 0, 0), "Foot_R": (R(-18), 0, 0), "Toe_R": (R(30), 0, 0),
        "UpperArm_L": (R(-26), 0, R(-78)), "ForeArm_L": (0, R(-18), 0),
        "UpperArm_R": (R(30), 0, R(78)), "ForeArm_R": (0, R(48), 0),
    }, fingers=0.45, lift=-0.03),
    "sit": dict(bones={
        "Thigh_L": (R(88), R(4), 0), "Thigh_R": (R(88), R(-4), 0), "Shin_L": (R(-88), 0, 0), "Shin_R": (R(-88), 0, 0),
        "Spine": (R(-4), 0, 0), "Head": (R(4), 0, 0),
        "UpperArm_L": (R(22), 0, R(-68)), "ForeArm_L": (0, R(-62), 0),
        "UpperArm_R": (R(22), 0, R(68)), "ForeArm_R": (0, R(62), 0),
    }, fingers=0.25, sit=True),
    "reach": dict(bones={
        "Spine": (0, R(14), R(4)), "Chest": (R(6), R(16), R(5)), "Neck": (R(8), 0, 0), "Head": (R(16), R(12), 0),
        "Clavicle_L": (0, 0, R(20)), "UpperArm_L": (R(14), 0, R(52)), "ForeArm_L": (0, R(-14), R(6)),
        "UpperArm_R": (R(-6), 0, R(44)), "ForeArm_R": (0, R(34), R(98)), "Hand_R": (0, R(-10), 0),
        "Thigh_L": (R(4), 0, R(3)), "Thigh_R": (R(-6), 0, R(-4)),
    }, fingers={"L": 0.1, "R": 0.5}),
    "bend": dict(bones={
        "ForeArm_L": (0, R(-110), 0), "ForeArm_R": (0, R(110), 0),
        "Thigh_L": (R(70), 0, 0), "Shin_L": (R(-110), 0, 0),
    }),
}


def apply(char, name):
    p = POSES[name]
    B = char["body"]
    lift = p.get("lift", 0.0)
    if p.get("sit"):
        lift = -(B.knee_z - 0.0) + 0.0   # hips drop by the thigh length... seat height = shin length
        lift = (B.knee_z + 0.055 * B.k) - B.hip_z
    model.pose(char, p["bones"], lift=lift, forward=p.get("forward", 0.0), fingers=p.get("fingers"))
    return lift
