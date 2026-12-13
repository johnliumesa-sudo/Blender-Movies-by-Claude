"""Shared effects every episode uses the same way, so the Virus fog looks the same throughout the film."""
import math, random
from gk_cast import prim, mat
FOG_GREY, FOG_PURPLE = (0.42, 0.42, 0.47), (0.6, 0.2, 0.9)
def fog_bank(parent, box_, n=120, seed=0, size=0.35):
    """A bank of grey static with glowing purple pixels filling box_ = (x0, x1, y0, y1, z0, z1) (parent-local).
    Returns (grey_cubes, purple_pixels). Animate with gk_ep.appear(o, t0, t1) or by keying scale; flicker pixels with flicker()."""
    r = random.Random(seed); g, p = [], []
    for i in range(n):
        x = r.uniform(box_[0], box_[1]); y = r.uniform(box_[2], box_[3]); z = r.uniform(box_[4], box_[5]); s = size * r.uniform(0.5, 1.6)
        if i % 4 == 0: p.append(prim("cube", (s * 0.22,) * 3, (x, y, z), mat(FOG_PURPLE, 0.4, emit=5.0), parent, rot=(r.uniform(0, 3), r.uniform(0, 3), 0)))
        else: g.append(prim("cube", (s, s, s * r.uniform(0.5, 1.0)), (x, y, z), mat(tuple(v * r.uniform(0.85, 1.1) for v in FOG_GREY), 0.95), parent, rot=(0, 0, r.uniform(0, 1.5)), bevel=0.0))
    return g, p
def flicker(objs, f0, f1, seed=0, step=3, on=0.65):
    """Static flicker: each object pops in and out (constant interpolation) between frames f0 and f1."""
    r = random.Random(seed)
    for o in objs:
        sc = tuple(o.scale) if max(o.scale) > 0.001 else (1, 1, 1)
        for f in range(f0, f1 + 1, step):
            o.scale = sc if r.random() < on else (0, 0, 0); o.keyframe_insert("scale", frame=f)
        o.scale = sc
        for fc in o.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                if f0 <= kp.co.x <= f1: kp.interpolation = "CONSTANT"
def drain(gim_dict, f, grey=(0.45, 0.45, 0.5)):
    """Turn a gim grey from frame f on (its body and feet lose their colour) - a gim touched by the fog."""
    for o in [c for c in gim_dict["body"].children if c.name.endswith("_body")] + list(gim_dict["feet"]):
        if not o.get("own"): o.data.materials[0] = o.data.materials[0].copy(); o["own"] = 1
        b = o.data.materials[0].node_tree.nodes["Principled BSDF"]; inp = b.inputs["Base Color"]
        inp.keyframe_insert("default_value", frame=max(1, f - 12)); inp.default_value = (*[v ** 2.2 for v in grey], 1); inp.keyframe_insert("default_value", frame=f)
