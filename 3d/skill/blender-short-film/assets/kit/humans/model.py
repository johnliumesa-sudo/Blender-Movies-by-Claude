"""model -- parametric, rigged, stylised human characters for scripted Blender films.

    import model
    jack = model.build_human(model.JACK, name="Jack", location=(0, 0, 0))
    jack["face"].expression("happy")
    model.pose(jack, {"UpperArm_L": (0, 0, 1.2)})

Technique: topology-first loft modelling (see README.md). Everything is built by
deterministic Python; nothing is loaded from disk.
"""
import os
import sys
import time
import random

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

import bpy
import ht_core as C
import ht_body as BD
import ht_head as HD
import ht_hair as HR
import ht_cloth as CL
import ht_parts as PT

SPEC_DOC = """
SPEC FIELDS (all optional except where noted; lengths in metres, colours '#rrggbb' or sRGB 0..1 tuples)

  height        total standing height incl. hair allowance (Jack 1.50)
  head_h        chin-to-crown height; default shrinks slower than the body, so
                small children get proportionally bigger heads automatically
  build         girth multiplier of torso and limbs (1.0)
  shoulders, hips, legs, arms, hands, feet, neck    proportion multipliers (1.0)
  bust          extra chest depth for adult women (m, 0.0)
  skin          skin colour
  lip           lip colour (default: derived from skin)
  face          dict of head-shape multipliers: width, jaw, chin, eye_size,
                eye_gap, nose, ear, brow_thick, lip, mouth, eye_tilt (radians)
  eyes          {"iris": colour}
  brow          brow colour (default: hair colour darkened)
  hair          {"style": "spiky" | "short" | ... (ht_hair.HAIR_STYLES), "color",
                 "color2" (darker under-clumps), "volume", "length", "seed", "part"}
  top           {"type": "hoodie" | "tee" | "sweater" (model.TOPS), "color", "trim",
                 "ease", "folds", "hood", "pocket", "zip", "strings", "sleeve",
                 "sleeve_r", "hem_z", ... (see ht_cloth.build_top)}
  under         {"color"}: T-shirt collar visible in an open neck (hoodie)
  bottom        {"type": "jeans" | "trousers" | "shorts" (model.BOTTOMS), "color",
                 "cuff": "turnup" | "plain", "cuff_color", "stitch", "leg_r", "ease"}
  shoes         {"type": "sneakers", "color", "sole", "accent", "cap", "lace", "sock"}
  accessories   list of {"type": "headphones" | "glasses", "color", ...}
  detail        "hero" (default) | "extra" (one subdivision level less, no zip
                teeth / stitching / laces: roughly a fifth of the triangles)
  facets        0..1 how hard the low-poly faceting is shaded on cloth (1.0 = flat)
  cloth_density multiplier on the triangle budget of the decimated cloth shells (1.0)
  head_levels, skin_levels, cloth_levels   subdivision levels (2, 2, 2 for a hero)
  head_facets, skin_facets                 facet hardness of head / hands (0.5, 0.8)
"""

JACK = {
    "height": 1.50,
    "build": 1.06,
    "hands": 1.24,
    "head_h": 0.322,
    "feet": 1.14,
    "skin": "#dfb294",
    "face": {"eye_size": 1.0, "nose": 1.0},
    "eyes": {"iris": "#4a3528"},
    "brow": "#6e4a37",
    "hair": {"style": "spiky", "color": "#7d5642", "color2": "#6a4535", "volume": 1.0},
    "top": {"type": "hoodie", "color": "#52789c", "trim": "#4b7093", "zip_color": "#98a3ae", "string": "#466a8c",
            "sleeve_r": (0.074, 0.066, 0.057), "cuff_r": 0.047, "armhole_r": 0.062, "hood": 1.12,
            "hem_z_off": 0.055},
    "under": {"color": "#808384"},
    "bottom": {"type": "jeans", "color": "#4c6c86", "cuff_color": "#7b91a3", "stitch": "#5b7b95",
               "leg_r": (0.081, 0.075, 0.069)},
    "shoes": {"type": "sneakers", "color": "#92959a", "sole": "#ecece9", "accent": "#7d9ac0", "cap": "#e2e2df",
              "lace": "#f0f0ee", "heel": "#8d9196", "sock": "#e8e8e8", "width": 1.22},
    "accessories": [{"type": "headphones", "color": "#3b3d40", "pad": "#2c2d30", "metal": "#55585c", "size": 1.42}],
}

# further specs: new characters are data, plus a garment / hair function when a new kind is needed
WILLIAM = {
    "height": 1.47, "build": 0.95, "skin": "#edc39b", "eyes": {"iris": "#3a281c"},
    "face": {"width": 0.98, "eye_tilt": 0.10, "nose": 0.9},
    "hair": {"style": "short", "color": "#22201f", "color2": "#191817"},
    "top": {"type": "tee", "color": "#c8473d", "trim": "#b53f36"},
    "bottom": {"type": "trousers", "color": "#56606e", "cuff": "plain"},
    "shoes": {"type": "sneakers", "color": "#2f3238", "sole": "#f0f0ee", "accent": "#c8473d", "cap": "#3a3d44",
              "lace": "#f0f0f0", "heel": "#25272b", "sock": "#eeeeee"},
    "accessories": [{"type": "glasses", "color": "#1c1c1f"}],
}


def _col(spec, key, default):
    v = spec.get(key, default)
    return v


def _shade(c, f):
    r = C.srgb(c)
    lin = [min(1.0, x * f) for x in r[:3]]
    return tuple((12.92 * x) if x <= 0.0031308 else (1.055 * x ** (1 / 2.4) - 0.055) for x in lin)


def _lip(c):
    r = [x ** (1 / 2.2) for x in C.srgb(c)[:3]]
    return (r[0] * 0.90, r[1] * 0.74, r[2] * 0.72)


# ----------------------------------------------------------------- garments --

def _finish_cloth(ob, ctx, target=None):
    """Cloth look: decimate the sculpted shell into irregular facets (to about `target`
    triangles for a hero, or by ctx['cloth_ratio']), flat-ish shading."""
    r = ctx["cloth_ratio"]
    if target:
        r = min(1.0, target * (1.0 if ctx["hero"] else 0.5) * ctx["cloth_density"] / max(C.tri_count(ob), 1))
    if r < 1.0:
        C.facet_decimate(ob, r, symmetry=False)
    else:
        C.triangulate(ob)
    C.soft_facets(ob, ctx["facets"])


def top_hoodie(B, o, spec, ctx):
    """Zip hoodie: body shell with ribbed hem and cuffs, hood lying on the shoulders,
    zip, drawstrings, kangaroo pocket; grey T-shirt collar in the open neck."""
    hero = ctx["hero"]
    lv = ctx["cloth_levels"]
    o = dict(o)
    o.setdefault("neck", "zip")
    o.setdefault("ease", 0.032)
    cage, S, info = CL.build_top(B, o)
    c = cage.co
    nr = info["neck_ring"]
    info["neck_pts"] = {1: [c[nr[0]], c[nr[1]], c[nr[2]], c[nr[3]]], -1: [c[nr[0]], c[nr[9]], c[nr[8]], c[nr[7]]]}
    body = C.material("Hoodie", o["color"], 0.9, "cloth")
    trim = C.material("HoodieTrim", o.get("trim", _shade(o["color"], 0.9)), 0.92, "cloth")
    inside = C.material("HoodieIn", _shade(o["color"], 0.6), 0.95, "cloth")
    metal = C.material("Zip", o.get("zip_color", "#b9c0c8"), 0.45, "metal")
    string = C.material("String", o.get("string", _shade(o["color"], 0.8)), 0.9, "cloth")
    ob = C.bake(cage, [body, trim, inside], levels=lv, name="Top")
    CL.sculpt_top(ob, B, info, o)
    parts = [ob]
    if o.get("hood", 1.0):
        h = C.bake(CL.build_hood(B, S, o), [body, inside], levels=lv, name="Hood")
        C.crumple(h, 0.005 * B.k, 14.0, 1.7)
        parts.append(h)
    if o.get("pocket", True):
        p = C.bake(CL.build_pocket(B, S, info, o), [body], levels=lv, name="Pocket")
        parts.append(p)
    for p, tg in zip(parts, (4600, 900, 260)):
        _finish_cloth(p, ctx, tg)
    if o.get("zip", True):
        z = C.bake(CL.build_zip(B, S, info, o, teeth=hero), [trim, metal], levels=1 if hero else 0, name="Zip")
        C.soft_facets(z, 0.6)
        parts.append(z)
    if o.get("strings", True):
        st = C.bake(CL.build_drawstrings(B, S, o), [string, metal], levels=1, name="Strings")
        C.soft_facets(st, 0.3)
        parts.append(st)
    u = spec.get("under", {"color": "#8f9499"})
    if u:
        tee = C.material("Tee", u["color"], 0.9, "cloth")
        tee2 = C.material("TeeRib", _shade(u["color"], 0.88), 0.9, "cloth")
        t = C.bake(CL.build_inner_collar(B, S, o), [tee, tee2], levels=lv, name="Tee")
        C.soft_facets(t, 0.5)
        parts.append(t)
        ut = C.bake(CL.build_under_torso(B, S, info, o), [tee], levels=1, name="UnderTorso")
        C.soft_facets(ut, 0.5)
        parts.append(ut)
    ctx["top_surf"] = S
    return C.join(parts, "Top")


def top_tee(B, o, spec, ctx):
    """Crew-neck T-shirt (short sleeves) or long-sleeve tee / sweater (sleeve='long')."""
    o = dict(o)
    o.setdefault("neck", "crew")
    o.setdefault("sleeve", "short")
    o.setdefault("hem", "plain")
    o.setdefault("cuff", "plain")
    o.setdefault("ease", 0.022)
    cage, S, info = CL.build_top(B, o)
    body = C.material("Shirt", o["color"], 0.9, "cloth")
    trim = C.material("ShirtTrim", o.get("trim", _shade(o["color"], 0.88)), 0.9, "cloth")
    inside = C.material("ShirtIn", _shade(o["color"], 0.6), 0.95, "cloth")
    ob = C.bake(cage, [body, trim, inside], levels=ctx["cloth_levels"], name="Top")
    CL.sculpt_top(ob, B, info, o)
    _finish_cloth(ob, ctx, 4200 if o["sleeve"] == "long" else 3200)
    ctx["top_surf"] = S
    ctx["bare_arms"] = o["sleeve"] != "long"
    skin = C.material("Skin", spec.get("skin", "#f1c7a6"), 0.62, "skin")
    ut = C.bake(CL.build_under_torso(B, S, info, o), [skin], levels=1, name="UnderTorso")
    C.soft_facets(ut, 0.5)
    return C.join([ob, ut], "Top")


def top_sweater(B, o, spec, ctx):
    o = dict(o)
    o.setdefault("sleeve", "long")
    o.setdefault("hem", "rib")
    o.setdefault("cuff", "rib")
    o.setdefault("ease", 0.028)
    return top_tee(B, o, spec, ctx)


def bottom_jeans(B, o, spec, ctx):
    """Jeans: hip tube + two legs, waistband, turn-ups, stitched seams, fly, pockets, belt loops."""
    o = dict(o)
    o.setdefault("cuff", "turnup")
    cage, S, info = CL.build_trousers(B, o)
    cloth = C.material("Denim", o["color"], 0.92, "denim")
    cuff = C.material("DenimCuff", o.get("cuff_color", _shade(o["color"], 1.5)), 0.92, "denim")
    inside = C.material("DenimIn", _shade(o["color"], 0.6), 0.95, "cloth")
    stitch = C.material("Stitch", o.get("stitch", _shade(o["color"], 1.35)), 0.9, "cloth")
    button = C.material("Button", "#b0a58f", 0.5, "metal")
    ob = C.bake(cage, [cloth, cuff, inside], levels=ctx["cloth_levels"], name="Bottom")
    CL.sculpt_trousers(ob, B, info, o)
    _finish_cloth(ob, ctx, 2600)
    parts = [ob]
    if ctx["hero"] and o.get("details", True):
        d = C.bake(CL.build_trouser_details(B, S, info, o), [cloth, cuff, inside, stitch, button], levels=1, name="BottomDetails")
        C.soft_facets(d, 0.6)
        parts.append(d)
    return C.join(parts, "Bottom")


def bottom_trousers(B, o, spec, ctx):
    o = dict(o)
    o.setdefault("cuff", "plain")
    o.setdefault("details", True)
    return bottom_jeans(B, o, spec, ctx)


def shoes_sneakers(B, o, spec, ctx):
    cage, laces = PT.build_sneakers(B, o)
    mats = [C.material("ShoeUpper", o.get("color", "#c9ccd1"), 0.85, "cloth"),
            C.material("ShoeSole", o.get("sole", "#f2f2f0"), 0.7, "rubber"),
            C.material("ShoeCap", o.get("cap", "#e9eaec"), 0.7, "rubber"),
            C.material("ShoeAccent", o.get("accent", "#6b93c9"), 0.85, "cloth"),
            C.material("ShoeTongue", o.get("tongue", _shade(o.get("color", "#c9ccd1"), 1.1)), 0.9, "cloth"),
            C.material("ShoeLace", o.get("lace", "#f4f4f4"), 0.9, "cloth"),
            C.material("ShoeHeel", o.get("heel", "#9aa0a8"), 0.85, "cloth"),
            C.material("Sock", o.get("sock", "#e8e8e8"), 0.95, "cloth")]
    ob = C.bake(cage, mats, levels=ctx["skin_levels"], name="Shoes")
    C.soft_facets(ob, 0.6)
    if not ctx["hero"]:
        return ob
    lo = C.bake(laces, mats, levels=1, name="Laces")
    C.soft_facets(lo, 0.3)
    return C.join([ob, lo], "Shoes")


def acc_headphones(B, o, spec, ctx):
    cage = PT.build_headphones(B, ctx["top_surf"], o)
    mats = [C.material("HP", o.get("color", "#3b3e44"), 0.6, "plastic"),
            C.material("HPPad", o.get("pad", "#2a2c30"), 0.85, "rubber"),
            C.material("HPMetal", o.get("metal", "#6d7178"), 0.5, "plastic")]
    ob = C.bake(cage, mats, levels=1, name="Headphones")
    C.soft_facets(ob, 0.35)
    return ob


def acc_glasses(B, o, spec, ctx):
    cage = PT.build_glasses(ctx["head_shape"], o)
    ob = C.bake(cage, [C.material("Glasses", o.get("color", "#1c1c1f"), 0.5, "plastic")], levels=1, name="Glasses")
    C.soft_facets(ob, 0.3)
    return ob


TOPS = {"hoodie": top_hoodie, "tee": top_tee, "sweater": top_sweater}
BOTTOMS = {"jeans": bottom_jeans, "trousers": bottom_trousers}
SHOES = {"sneakers": shoes_sneakers}
ACCESSORIES = {"headphones": acc_headphones, "glasses": acc_glasses}


# --------------------------------------------------------------- entry point --

def build_human(spec, name="Jack", location=(0, 0, 0)):
    """Build one character. Returns a dict:
        armature  the rig object (pose bones: see README)
        meshes    list of skinned mesh objects
        face      ht_head.Face -- facial controls
        body      ht_body.Body -- landmarks / proportions
        tris      total render triangles,  seconds  build time
        parts     {part name: object}
    """
    t0 = time.time()
    hero = spec.get("detail", "hero") != "extra"
    ctx = {"hero": hero, "head_levels": spec.get("head_levels", 2 if hero else 1), "cloth_levels": spec.get("cloth_levels", 2), "cloth_ratio": spec.get("cloth_ratio", 0.08 if hero else 0.04), "cloth_density": spec.get("cloth_density", 1.0), "skin_levels": spec.get("skin_levels", 2 if hero else 1), "skin_facets": spec.get("skin_facets", 0.8),
           "facets": spec.get("facets", 1.0), "bare_arms": False}
    B = BD.Body(spec)
    hs = HD.HeadShape((B.head_x, 0.0, B.chin), B.head_s, spec.get("face"))
    ctx["head_shape"] = hs
    head_cage = HD.build_head_cage(hs)
    B.eye_centres = head_cage.tags["eye_centres"]
    B.skeleton()

    skin = C.material("Skin", spec.get("skin", "#f1c7a6"), 0.62, "skin")
    hair_o = spec.get("hair", {"style": "short", "color": "#3a2a20"})
    hair_c = hair_o.get("color", "#7a4e33")
    parts = {}

    # ---- clothes first (they decide whether bare arms / legs are needed)
    top_o = spec.get("top")
    if top_o:
        parts["Top"] = TOPS[top_o.get("type", "tee")](B, top_o, spec, ctx)
    bot_o = spec.get("bottom")
    if bot_o:
        parts["Bottom"] = BOTTOMS[bot_o.get("type", "jeans")](B, bot_o, spec, ctx)
    shoe_o = spec.get("shoes")
    if shoe_o:
        parts["Shoes"] = SHOES[shoe_o.get("type", "sneakers")](B, shoe_o, spec, ctx)

    # ---- hands (+ arms), adds the finger bones
    hands = PT.build_hands(B, spec.get("hands_opt"), arm="full" if (ctx["bare_arms"] or not top_o) else "stub")
    ho = C.bake(hands, [skin], levels=ctx["skin_levels"], name="Hands")
    C.soft_facets(ho, ctx["skin_facets"])
    skin_parts = [ho]
    if ctx.get("bare_legs") or not bot_o:
        lo = C.bake(PT.build_bare_legs(B), [skin], levels=ctx["skin_levels"], name="Legs")
        C.soft_facets(lo, 0.35)
        skin_parts.append(lo)
    parts["Skin"] = C.join(skin_parts, "Skin")

    # ---- head with its shape keys
    lip = C.material("Lip", spec.get("lip", _lip(spec.get("skin", "#f1c7a6"))), 0.6, "skin")
    brow_c = spec.get("brow", _shade(hair_c, 0.72))
    head_mats = [skin, lip, C.material("MouthIn", "#4a1c1c", 0.8), C.material("Lash", "#2a1d17", 0.7),
                 C.material("Brow", brow_c, 0.8, "hair"), C.material("Teeth", "#f3f1ea", 0.45),
                 C.material("Tongue", "#c96a6a", 0.6)]
    keys = {}
    for kn, e in HD.FACE_KEYS.items():
        keys[kn] = HD.build_head_cage(hs, e).co
    head = C.bake(head_cage, head_mats, levels=ctx["head_levels"], keys=keys, name="Head")
    C.soft_facets(head, spec.get("head_facets", 0.5))
    parts["Head"] = head
    eo = spec.get("eyes", {})
    eyes = C.bake(HD.build_eyes_cage(hs, head_cage.tags["eye_centres"], seg=20 if hero else 12),
                  [C.material("Sclera", "#f4f2ee", 0.35, "eye"), C.material("Iris", eo.get("iris", "#5a3b28"), 0.3, "eye"),
                   C.material("Pupil", "#0a0908", 0.25, "eye"), C.material("Limbus", _shade(eo.get("iris", "#5a3b28"), 0.45), 0.3, "eye")],
                  levels=0, flat=False, name="Eyes")
    parts["Eyes"] = eyes

    # ---- hair
    hc = HR.build_hair(hs, hair_o.get("style", "short"), hair_o, seed=hair_o.get("seed", 7))
    hair = C.bake(hc, [C.material("Hair", hair_c, 0.8, "hair"),
                       C.material("Hair2", hair_o.get("color2", _shade(hair_c, 0.82)), 0.8, "hair")], levels=0, name="Hair")
    C.soft_facets(hair, 0.85)
    parts["Hair"] = hair

    # ---- accessories
    acc = []
    for a in spec.get("accessories", ()):
        acc.append(ACCESSORIES[a["type"]](B, a, spec, ctx))
    if acc:
        parts["Accessories"] = C.join(acc, "Accessories")

    # ---- rig
    arm = BD.make_armature(name, B.bones)
    meshes = []
    tris = 0
    for pn, ob in parts.items():
        ob.name = "%s_%s" % (name, pn)
        ob.data.name = ob.name
        BD.skin(ob, arm)
        tris += C.tri_count(ob)
        meshes.append(ob)
    arm.location = location
    face = HD.Face(arm, head)
    return {"armature": arm, "meshes": meshes, "face": face, "body": B, "parts": parts, "tris": tris,
            "seconds": time.time() - t0, "name": name}


# ------------------------------------------------------------ posing helpers --

def pose(char, bones=None, lift=0.0, forward=0.0, fingers=None):
    """Pose by character-space Euler angles (radians): {bone: (pitch, yaw, roll)}.
    pitch = tip forward/up about the left-right axis, yaw = turn to the character's
    left, roll = lean to the character's right. Unlisted bones return to rest.
    lift / forward move the Root. fingers = curl amount 0..1 (or {"L": a, "R": b})."""
    arm = char["armature"]
    BD.apply_pose(arm, bones or {}, lift, forward)
    if fingers is not None:
        if isinstance(fingers, dict):
            for side, a in fingers.items():
                BD.curl_fingers(arm, a, side=side)
        else:
            BD.curl_fingers(arm, fingers)
    bpy.context.view_layer.update()


set_pose = BD.set_pose
curl_fingers = BD.curl_fingers
REQUIRED_BONES = BD.REQUIRED_BONES
