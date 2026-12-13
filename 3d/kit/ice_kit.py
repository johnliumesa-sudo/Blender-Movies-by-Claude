"""
The kit for SECRET AGENT TURKEY 3: UNDERCOVER ON ICE.

Cast (Tuxedo, the polar bears, Klaus, the elves), the cold-weather sets and the
vehicles. film3.py and the ice_act*.py files build the shots from these.
REQUIRES film2.py, film.py, film_scenes.py, chase_scene.py, turkey_model.py.
"""

import math
import os
import random
import sys

import bpy
from mathutils import Matrix, Vector

HERE = None
for _folder in ([os.path.dirname(os.path.abspath(__file__))] if "__file__" in globals() else []) + [os.getcwd()]:
    if os.path.isfile(os.path.join(_folder, "film2.py")):
        HERE = _folder
        break
if HERE and HERE not in sys.path:
    sys.path.insert(0, HERE)

import film2 as f2                  # noqa: E402  (the second film: city, birds, helpers)

f1, fs, cs, tm = f2.f1, f2.fs, f2.cs, f2.tm
Shot, Path, V = f1.Shot, f1.Path, Vector
ramp, pulse, blend, add_turn, off, link = f1.ramp, f1.pulse, f1.blend, f1.add_turn, f1.off, f1.link
turkey_actor, farmer_actor = f1.turkey_actor, f1.farmer_actor
add_lamp, glow_set, add_door, near_times = f1.add_lamp, f1.glow_set, f1.add_door, f1.near_times
then, flyer, circling, seated, wrap_angle, yaw_to = f2.then, f2.flyer, f2.circling, f2.seated, f2.wrap_angle, f2.yaw_to
INK, PAPER, RED, YELLOW, CYAN = f1.INK, f1.PAPER, f1.RED, f1.YELLOW, f1.CYAN
METAL, METAL_DARK, PLANK = f1.METAL, f1.METAL_DARK, f1.PLANK
DUST, SMOKE, STEAM = f1.DUST, f1.SMOKE, f1.STEAM
SIDES = cs.SIDES
FPS = 24

import joint_limits as JL          # noqa: E402  natural elbows, knees, heads; no twists or pops
JL.install(tm)
for _m in {id(m): m for m in (f1.tm, fs.tm, cs.tm, f2.tm)}.values():
    JL.install(_m)
JL.install_bake(fs)
if getattr(f1, "fs", fs) is not fs:
    JL.install_bake(f1.fs)
smoothstep, mix = tm.smoothstep, tm.mix

# ---------------------------------------------------------------- colours --
SNOW = (0.90, 0.93, 0.98, 1.0)
SNOW_SHADE = (0.72, 0.80, 0.93, 1.0)
ICE = (0.55, 0.78, 0.95, 1.0)
ICE_DEEP = (0.22, 0.46, 0.72, 1.0)
ICE_DARK = (0.10, 0.22, 0.40, 1.0)
FUR = (0.84, 0.88, 0.90, 1.0)
FUR_SHADE = (0.66, 0.72, 0.76, 1.0)
GEAR = (0.10, 0.11, 0.13, 1.0)          # straps, boots, goggles
GEAR_GREY = (0.30, 0.32, 0.36, 1.0)
LENS = (0.35, 0.85, 1.0, 1.0)
SANTA_RED = (0.72, 0.06, 0.05, 1.0)
SANTA_DARK = (0.38, 0.05, 0.06, 1.0)
TRIM = (0.94, 0.94, 0.92, 1.0)
SKIN = (0.86, 0.62, 0.50, 1.0)
ELF_GREEN = (0.10, 0.42, 0.14, 1.0)
ELF_RED = (0.75, 0.10, 0.08, 1.0)
LEATHER = (0.36, 0.22, 0.12, 1.0)
GOLD = (0.95, 0.72, 0.15, 1.0)
CANDY = (0.90, 0.08, 0.10, 1.0)
STEEL = (0.36, 0.40, 0.47, 1.0)
STEEL_DARK = (0.18, 0.20, 0.25, 1.0)
PINE = (0.06, 0.28, 0.12, 1.0)
COOKIE = (0.72, 0.50, 0.24, 1.0)
PENGUIN_BLACK = (0.03, 0.03, 0.04, 1.0)


# ------------------------------------------------------------------- cast --
def build_person(name, sculpt, paint, props, jaw=(0.08, 0, 1.52), shoulder=None):
    """A two-legged character on the farmer's skeleton, so every farmer pose,
    walk and run works on it. sculpt(blob, limb) adds overlapping shapes in a
    T-pose, paint(x, y, z) returns a colour for a point on the skin, and
    props(kit) stamps rigid extras onto bones. Parts weighted {"Jaw": 1.0} drop open when the character talks."""
    import bmesh
    bm = bmesh.new()
    sculpt(lambda *a, **k: tm.add_blob(bm, *a, **k), lambda *a: tm.add_limb(bm, *a))
    mesh = bpy.data.meshes.new(name + "Sculpt")
    bm.to_mesh(mesh)
    bm.free()
    skin = tm.fuse_skin(mesh)
    skin.name = name + "Body"
    colours = []
    for v in skin.vertices:
        colours.extend(paint(*v.co))
    attr = skin.color_attributes.new("Paint", "FLOAT_COLOR", "POINT")
    attr.data.foreach_set("color", colours)
    skin.color_attributes.active_color = attr
    skin.color_attributes.render_color_index = 0
    skin.materials.append(fs.paint_material())
    body = link(bpy.data.objects.new(name + "Body", skin))
    layout = dict(cs.farmer_bones())
    if shoulder is not None:                                                     # lower arm bones (penguins)
        for k, (h, t, par, con, dfm) in list(layout.items()):
            if k.startswith(("UpperArm", "ForeArm", "Hand", "Net")):
                layout[k] = ((h[0], h[1], shoulder), (t[0], t[1], shoulder), par, con, dfm)
    layout["Jaw"] = (jaw, (jaw[0] + 0.1, 0, jaw[2]), "Head", False, False)       # for talking
    arm = cs.build_rig(name, body, layout)
    arm.data.bones["Jaw"].use_deform = True
    kit = tm.Parts()
    props(kit)
    kit.to_object(name + "Kit", arm, fs.paint_material())
    arm.name = name
    return arm


def _band(lo, hi, v, soft=0.012):
    return smoothstep(lo - soft, lo + soft, v) - smoothstep(hi - soft, hi + soft, v)


def ring(kit, centre, rx, ry, thick, colour, weights, count=16, tilt=0.0):
    """A belt or strap: a closed loop of short limbs hugging the body (no disc poking out)."""
    def p(a):
        return (centre[0] + rx * math.cos(a), centre[1] + ry * math.sin(a), centre[2] + tilt * math.cos(a))
    for i in range(count):
        kit.limb(p(2 * math.pi * i / count), p(2 * math.pi * (i + 1) / count), thick, thick, colour, weights)


# -- polar bears --
def _bear_sculpt(blob, limb):
    blob((0, 0, 0.92), (0.27, 0.31, 0.22))                     # hips
    blob((0.06, 0, 1.08), (0.32, 0.34, 0.27))                  # belly
    blob((0.02, 0, 1.30), (0.28, 0.36, 0.21))                  # chest and shoulders
    limb((0, 0, 1.40), (0.03, 0, 1.52), 0.15, 0.13)            # neck
    blob((0.05, 0, 1.63), (0.17, 0.165, 0.15))                 # head
    blob((0.20, 0, 1.59), (0.10, 0.085, 0.07))                 # muzzle
    for side, _ in SIDES:
        blob((0.0, 0.12 * side, 1.765), (0.03, 0.05, 0.05))    # ear
        limb((0, 0.30 * side, 1.36), (0, 0.48 * side, 1.36), 0.135, 0.115)
        limb((0, 0.48 * side, 1.36), (0, 0.72 * side, 1.36), 0.115, 0.10)
        blob((0, 0.79 * side, 1.36), (0.10, 0.105, 0.09))      # paw
        y = 0.14 * side
        limb((0, y, 0.86), (0, y, 0.50), 0.15, 0.13)
        limb((0, y, 0.50), (0, y, 0.16), 0.13, 0.125)
        blob((0.07, y, 0.085), (0.21, 0.13, 0.085))            # boot


def _bear_paint(x, y, z):
    belly = (1 - smoothstep(0.6, 1.1, math.sqrt(((x - 0.2) / 0.22) ** 2 + (y / 0.26) ** 2 + ((z - 1.08) / 0.3) ** 2)))
    rgba = mix(FUR, (0.92, 0.94, 0.95, 1), belly)
    rgba = mix(rgba, FUR_SHADE, smoothstep(0.05, -0.2, x) * 0.6)
    rgba = mix(rgba, GEAR_GREY, 1 - smoothstep(0.30, 0.33, z))           # boots
    rgba = mix(rgba, GEAR, 1 - smoothstep(0.035, 0.05, z))               # soles
    return mix(rgba, GEAR, smoothstep(0.275, 0.29, x) * _band(1.56, 1.66, z))   # nose


def _bear_props(general):
    def props(kit):
        head, chest, spine, hips = {"Head": 1.0}, {"Chest": 1.0}, {"Spine": 1.0}, {"Hips": 1.0}
        gz = 1.74 if general else 1.675                                    # the General wears his goggles pushed up
        ring(kit, (0.05, 0, gz), 0.165, 0.16, 0.022, GEAR, head)           # goggle strap
        for side, _ in SIDES:
            kit.blob((0.185 if not general else 0.15, 0.066 * side, gz), (0.035, 0.062, 0.046), GEAR, head)
            kit.blob((0.20 if not general else 0.165, 0.066 * side, gz), (0.026, 0.05, 0.036), LENS, head)
            kit.blob((0.0, 0.125 * side, 1.77), (0.012, 0.03, 0.03), FUR_SHADE, head)      # inner ear
            if general:
                kit.blob((0.205, 0.07 * side, 1.67), (0.012, 0.02, 0.02), INK, head)          # eye
                kit.blob((0.20, 0.07 * side, 1.705), (0.016, 0.045, 0.012), GEAR_GREY, head, rotation=(22 * side, 0, 0))
            for dx, dz in ((0.085, 0.0), (0.06, -0.05), (0.06, 0.05)):                         # claws
                kit.blob((dx, 0.86 * side, 1.36 + dz), (0.03, 0.03, 0.014), GEAR, {f"Hand_{'L' if side > 0 else 'R'}": 1.0})
            # harness: over each shoulder and down to the belt, front and back
            kit.limb((0.27, 0.15 * side, 1.12), (0.20, 0.20 * side, 1.44), 0.035, 0.035, GEAR, chest)
            kit.limb((0.20, 0.20 * side, 1.44), (0.02, 0.21 * side, 1.50), 0.035, 0.035, GEAR, chest)
            kit.limb((0.02, 0.21 * side, 1.50), (-0.19, 0.20 * side, 1.40), 0.035, 0.035, GEAR, chest)
            kit.limb((-0.19, 0.20 * side, 1.40), (-0.25, 0.15 * side, 1.12), 0.035, 0.035, GEAR, chest)
            kit.blob((0.02, 0.31 * side, 1.02), (0.08, 0.05, 0.09), GEAR_GREY, hips)           # pouch
            kit.blob((0.02, 0.335 * side, 1.06), (0.07, 0.03, 0.025), GEAR, hips)
        ring(kit, (0.055, 0, 1.12), 0.285, 0.30, 0.035, GEAR, spine, 20)                   # belt
        kit.blob((0.35, 0, 1.12), (0.02, 0.06, 0.045), STEEL, spine)                        # buckle
        kit.limb((0.27, -0.15, 1.30), (0.27, 0.15, 1.30), 0.03, 0.03, GEAR, chest)          # chest strap
        kit.blob((0.30, 0, 1.30), (0.02, 0.045, 0.035), STEEL, chest)
        kit.blob((0.225, 0, 1.54), (0.075, 0.07, 0.03), FUR, {"Jaw": 1.0})                   # lower jaw
        kit.blob((0.23, 0, 1.555), (0.065, 0.06, 0.012), GEAR, head)                        # mouth
        if general:
            kit.blob((0.03, 0, 1.80), (0.15, 0.15, 0.05), CANDY, head)                         # red beret
            kit.blob((-0.02, 0.05, 1.83), (0.11, 0.12, 0.035), CANDY, head)
            kit.blob((0.14, 0, 1.80), (0.02, 0.03, 0.03), GOLD, head)                          # badge
            kit.limb((0.26, -0.22, 1.42), (0.30, 0.18, 1.10), 0.045, 0.045, CANDY, chest)      # sash
            for i in range(3):
                kit.blob((0.30, 0.10 + 0.05 * i, 1.38), (0.012, 0.02, 0.028), GOLD, chest)     # medals
    return props


def make_bears(count=1):
    """Polar bear commandos: goggles, harness, big boots. One built, the rest copies."""
    first = build_person("Bear", _bear_sculpt, _bear_paint, _bear_props(False))
    bears = [first] + [fs.clone(first) for _ in range(count - 1)]
    for i, bear in enumerate(bears):
        bear.name = f"Bear{i + 1}"
        bear.scale = ((1.22, 1.28, 1.17, 1.25, 1.20, 1.31)[i % 6],) * 3
    return bears


def make_general():
    """General Frost: the biggest bear. Red beret, sash, medals, goggles on his forehead."""
    bear = build_person("GeneralFrost", _bear_sculpt, _bear_paint, _bear_props(True))
    bear.scale = (1.42,) * 3
    return bear


# -- Klaus --
def _klaus_sculpt(blob, limb):
    blob((0, 0, 0.90), (0.23, 0.27, 0.20))                     # coat skirt
    blob((0.07, 0, 1.08), (0.28, 0.29, 0.24))                  # belly
    blob((0, 0, 1.28), (0.21, 0.28, 0.17))                     # chest
    limb((0, 0, 1.38), (0, 0, 1.49), 0.075, 0.07)
    blob((0.01, 0, 1.58), (0.125, 0.12, 0.13))                 # head
    blob((0.13, 0, 1.565), (0.04, 0.035, 0.035))               # nose
    for side, _ in SIDES:
        blob((0, 0.122 * side, 1.58), (0.022, 0.016, 0.036))
        limb((0, 0.24 * side, 1.36), (0, 0.48 * side, 1.36), 0.095, 0.085)
        limb((0, 0.48 * side, 1.36), (0, 0.70 * side, 1.36), 0.085, 0.075)
        blob((0, 0.77 * side, 1.36), (0.07, 0.075, 0.065))     # glove
        y = 0.115 * side
        limb((0, y, 0.86), (0, y, 0.50), 0.115, 0.095)
        limb((0, y, 0.50), (0, y, 0.14), 0.095, 0.09)
        blob((0.06, y, 0.075), (0.18, 0.10, 0.075))


def _klaus_paint(x, y, z):
    ay = abs(y)
    rgba = mix(SANTA_DARK, SANTA_RED, smoothstep(0.70, 0.72, z))                 # trousers, then coat
    arm = smoothstep(0.27, 0.29, ay) * smoothstep(1.2, 1.24, z)
    rgba = mix(rgba, SANTA_RED, arm)
    front = smoothstep(0.02, 0.05, x) * (1 - smoothstep(0.04, 0.055, ay)) * _band(0.72, 1.40, z)
    rgba = mix(rgba, TRIM, max(front, _band(0.70, 0.78, z) * (1 - arm), _band(0.60, 0.67, ay) * arm))
    rgba = mix(rgba, GEAR, smoothstep(0.67, 0.69, ay))                           # gloves
    rgba = mix(rgba, SKIN, smoothstep(1.43, 1.45, z) * (1 - arm))
    rgba = mix(rgba, GEAR_GREY, 1 - smoothstep(0.30, 0.32, z))                   # boots
    return mix(rgba, SANTA_DARK, _band(0.13, 0.17, z) + _band(0.22, 0.26, z))    # boot straps


def _klaus_props(kit):
    head, chest, spine = {"Head": 1.0}, {"Chest": 1.0}, {"Spine": 1.0}
    kit.blob((0.0, 0, 1.69), (0.135, 0.13, 0.08), SANTA_RED, head)               # hat
    kit.blob((-0.03, 0, 1.76), (0.09, 0.09, 0.06), SANTA_RED, head)
    kit.blob((0.0, 0, 1.655), (0.142, 0.137, 0.03), TRIM, head)                  # hat band
    kit.blob((-0.11, 0, 1.76), (0.04, 0.04, 0.04), TRIM, head)                   # pompom
    kit.blob((0.09, 0, 1.47), (0.09, 0.115, 0.12), TRIM, head)                   # beard
    kit.blob((0.05, 0, 1.52), (0.10, 0.13, 0.07), TRIM, head)
    kit.blob((0.11, 0, 1.40), (0.05, 0.06, 0.07), TRIM, {"Jaw": 1.0})
    kit.blob((0.125, 0, 1.515), (0.02, 0.035, 0.012), SANTA_DARK, head)          # mouth, behind the moustache
    for side, s in SIDES:
        kit.blob((0.135, 0.04 * side, 1.535), (0.022, 0.045, 0.02), TRIM, head, rotation=(-18 * side, 0, 0))   # moustache
        kit.blob((0.01, 0.125 * side, 1.59), (0.035, 0.02, 0.045), GEAR, head)   # headset cup
        kit.blob((0.02, 0.28 * side, 1.44), (0.12, 0.10, 0.045), GEAR_GREY, chest)                # shoulder pad
        kit.blob((0.02, 0.28 * side, 1.465), (0.02, 0.02, 0.02), STEEL, chest)
        kit.blob((0.16, 0.21 * side, 1.0), (0.06, 0.05, 0.07), GEAR_GREY, spine)                 # pouch
    kit.blob((0.115, 0, 1.612), (0.03, 0.105, 0.028), GEAR, head)                # visor frame
    kit.blob((0.132, 0, 1.612), (0.018, 0.09, 0.018), LENS, head)                # visor
    kit.blob((0.135, 0, 1.612), (0.016, 0.05, 0.008), YELLOW, head)
    kit.limb((0.02, 0.13, 1.57), (0.12, 0.10, 1.50), 0.006, 0.006, GEAR, head)   # mic boom
    kit.blob((0.125, 0.095, 1.50), (0.014, 0.014, 0.014), GEAR, head)
    kit.limb((-0.03, 0.13, 1.64), (-0.03, 0.13, 1.84), 0.005, 0.003, GEAR, head)  # aerial
    kit.blob((0.02, 0, 1.42), (0.15, 0.20, 0.055), TRIM, chest)                  # fur collar
    ring(kit, (0.065, 0, 1.03), 0.25, 0.255, 0.03, GEAR, spine, 20)             # belt
    kit.blob((0.325, 0, 1.03), (0.02, 0.055, 0.045), STEEL, spine)
    kit.limb((0.19, 0.125, 1.27), (0.19, 0.125, 1.35), 0.008, 0.008, TRIM, chest)      # the K on his chest
    kit.limb((0.19, 0.125, 1.31), (0.19, 0.165, 1.35), 0.008, 0.008, TRIM, chest)
    kit.limb((0.19, 0.125, 1.31), (0.19, 0.165, 1.27), 0.008, 0.008, TRIM, chest)


def make_klaus():
    """Klaus, chief executive of Klaus Industries: red coat, visor, headset, shoulder pads."""
    klaus = build_person("Klaus", _klaus_sculpt, _klaus_paint, _klaus_props)
    klaus.scale = (1.12,) * 3
    return klaus


# -- elves --
def _elf_sculpt(blob, limb):
    blob((0, 0, 0.93), (0.14, 0.165, 0.13))
    blob((0, 0, 1.14), (0.14, 0.175, 0.22))
    blob((0, 0, 1.29), (0.135, 0.19, 0.12))
    limb((0, 0, 1.38), (0, 0, 1.49), 0.055, 0.05)
    blob((0.01, 0, 1.60), (0.13, 0.125, 0.14))                 # a big head
    blob((0.135, 0, 1.575), (0.04, 0.026, 0.026))              # nose
    for side, _ in SIDES:
        limb((0, 0.115 * side, 1.59), (-0.04, 0.23 * side, 1.69), 0.03, 0.008)   # pointed ear
        limb((0, 0.19 * side, 1.36), (0, 0.48 * side, 1.36), 0.055, 0.048)
        limb((0, 0.48 * side, 1.36), (0, 0.71 * side, 1.36), 0.048, 0.042)
        blob((0, 0.77 * side, 1.36), (0.05, 0.055, 0.045))
        y = 0.085 * side
        limb((0, y, 0.88), (0, y, 0.50), 0.078, 0.064)
        limb((0, y, 0.50), (0, y, 0.14), 0.064, 0.068)
        blob((0.06, y, 0.075), (0.16, 0.085, 0.075))


def _elf_paint(suit, trim):
    def paint(x, y, z):
        ay = abs(y)
        arm = smoothstep(0.20, 0.22, ay) * smoothstep(1.2, 1.24, z)
        rgba = mix(suit, trim, max(_band(1.385, 1.44, z) * (1 - arm), _band(0.60, 0.67, ay) * arm,
                                   smoothstep(0.08, 0.1, x) * (1 - smoothstep(0.008, 0.016, ay)) * _band(0.95, 1.40, z)))
        skin = max(smoothstep(1.44, 1.46, z) * (1 - arm), smoothstep(0.69, 0.71, ay))
        rgba = mix(rgba, SKIN, skin)
        return mix(rgba, LEATHER, 1 - smoothstep(0.27, 0.29, z))
    return paint


def _elf_props(suit, trim, hair):
    def props(kit):
        head, hips = {"Head": 1.0}, {"Hips": 1.0}
        kit.limb((0.0, 0, 1.70), (-0.05, 0, 1.92), 0.125, 0.045, suit, head)         # hat
        kit.limb((-0.05, 0, 1.92), (-0.13, 0, 1.99), 0.045, 0.012, suit, head)
        kit.blob((0.0, 0, 1.70), (0.14, 0.135, 0.03), trim, head)
        for i in range(8):                                                           # zig-zag brim
            a = 2 * math.pi * i / 8
            kit.blob((0.135 * math.cos(a), 0.13 * math.sin(a), 1.675), (0.03, 0.03, 0.035), trim, head)
        kit.blob((0.02, 0, 1.745), (0.125, 0.12, 0.022), LEATHER, head)              # goggles, worn on the hat
        for side, _ in SIDES:
            kit.blob((0.125, 0.055 * side, 1.75), (0.03, 0.05, 0.036), GEAR, head)
            kit.blob((0.14, 0.055 * side, 1.75), (0.02, 0.04, 0.027), (1.0, 0.62, 0.3, 1), head)
            kit.blob((0.128, 0.05 * side, 1.615), (0.014, 0.016, 0.02), INK, head)   # eye
            kit.blob((0.125, 0.052 * side, 1.65), (0.014, 0.03, 0.007), hair, head, rotation=(-10 * side, 0, 0))
            kit.blob((0.04, 0.115 * side, 1.66), (0.05, 0.03, 0.045), hair, head)    # hair
            kit.blob((0.0, 0.19 * side, 0.93), (0.05, 0.03, 0.06), LEATHER, hips)    # pouch
            kit.limb((0.135, 0.07 * side, 0.99), (0.15, 0.07 * side, 0.82), 0.012, 0.012, STEEL, hips)   # wrench
            kit.blob((0.15, 0.07 * side, 0.81), (0.016, 0.03, 0.02), STEEL, hips)
        kit.blob((0.09, 0, 1.675), (0.06, 0.07, 0.03), hair, head)                   # fringe
        kit.blob((0.122, 0, 1.535), (0.012, 0.035, 0.012), (0.4, 0.12, 0.1, 1), head)   # mouth
        kit.blob((0.105, 0, 1.515), (0.03, 0.045, 0.025), SKIN, {"Jaw": 1.0})        # chin
        ring(kit, (0, 0, 0.99), 0.14, 0.165, 0.028, LEATHER, hips)                   # tool belt
        kit.blob((0.15, 0, 0.99), (0.012, 0.035, 0.03), STEEL, hips)
    return props


def make_elves(count=1):
    """Factory elves in overalls with tool belts. Two colourings, then copies."""
    looks = [(ELF_GREEN, ELF_RED, (0.75, 0.32, 0.10, 1)), (ELF_RED, ELF_GREEN, (0.25, 0.16, 0.08, 1))]
    built = [build_person("Elf", _elf_sculpt, _elf_paint(s, t), _elf_props(s, t, h)) for s, t, h in looks[:min(count, 2)]]
    elves = built + [fs.clone(built[i % len(built)]) for i in range(count - len(built))]
    for i, elf in enumerate(elves):
        elf.name = f"Elf{i + 1}"
        elf.scale = ((0.70, 0.66, 0.74, 0.68, 0.72)[i % 5],) * 3
    return elves


# -- penguins --
PEN_SHOULDER = 1.10


def _penguin_sculpt(blob, limb):
    blob((0, 0, 0.84), (0.27, 0.29, 0.50))                     # one egg of a body, legs hidden inside
    blob((0.03, 0, 0.75), (0.26, 0.27, 0.36))                  # belly
    blob((0.02, 0, 1.44), (0.165, 0.165, 0.165))               # head, no neck to speak of
    blob((-0.24, 0, 0.45), (0.10, 0.07, 0.05))                 # tail
    for side, _ in SIDES:
        blob((0, 0.40 * side, PEN_SHOULDER), (0.085, 0.24, 0.032))     # flipper
        blob((0.0, 0.70 * side, PEN_SHOULDER), (0.07, 0.10, 0.025))
        limb((0, 0.11 * side, 0.42), (0.03, 0.11 * side, 0.10), 0.085, 0.07)   # stubby leg
        blob((0.08, 0.11 * side, 0.07), (0.17, 0.10, 0.07))    # foot


def _penguin_paint(boots):
    def paint(x, y, z):
        belly = (1 - smoothstep(0.80, 0.98, math.sqrt((y / 0.24) ** 2 + ((z - 0.80) / 0.50) ** 2))) * smoothstep(-0.02, 0.06, x)
        belly *= 1 - smoothstep(0.26, 0.30, abs(y))
        rgba = mix(PENGUIN_BLACK, (0.95, 0.95, 0.93, 1), belly)
        return mix(rgba, boots, 1 - smoothstep(0.15, 0.17, z))
    return paint


def _penguin_props(agent):
    def props(kit):
        head, hips, jaw = {"Head": 1.0}, {"Hips": 1.0}, {"Jaw": 1.0}
        beak = (0.42, 0.24, 0.16, 1) if agent else (0.95, 0.55, 0.1, 1)
        kit.limb((0.15, 0, 1.44), (0.30, 0, 1.41), 0.05, 0.012, beak, head)             # upper beak
        kit.limb((0.15, 0, 1.415), (0.27, 0, 1.395), 0.04, 0.01, beak, jaw)             # lower beak
        for side, _ in SIDES:
            kit.blob((0.155, 0.07 * side, 1.50), (0.025, 0.04, 0.04), TRIM, head)       # eye
            kit.blob((0.175, 0.072 * side, 1.50), (0.012, 0.02, 0.022), INK, head)
            if agent:
                kit.blob((0.165, 0.07 * side, 1.545), (0.02, 0.05, 0.012), PENGUIN_BLACK, head, rotation=(18 * side, 0, 0))   # stern brow
        if agent:
            grey = (0.20, 0.22, 0.26, 1)
            kit.blob((0.02, 0, 1.575), (0.25, 0.25, 0.014), grey, head)                 # fedora brim
            kit.blob((0.02, 0, 1.63), (0.14, 0.135, 0.085), grey, head)
            ring(kit, (0.02, 0, 1.60), 0.142, 0.137, 0.014, GEAR, head)
            kit.blob((0.16, 0, 1.625), (0.01, 0.025, 0.028), GOLD, head)                # badge
            ring(kit, (0.02, 0, 0.62), 0.262, 0.275, 0.03, LEATHER, hips, 20)           # utility belt
            kit.blob((0.29, 0, 0.62), (0.015, 0.045, 0.035), STEEL, hips)
            for side, _ in SIDES:
                for dx in (0.17, 0.0):
                    kit.blob((dx, (0.24 if dx else 0.28) * side, 0.62), (0.055, 0.035, 0.06), LEATHER, hips)   # pouches
                kit.limb((-0.05, 0.29 * side, 0.60), (-0.05, 0.30 * side, 0.42), 0.008, 0.008, STEEL, hips)   # grapple hook
                kit.limb((-0.05, 0.30 * side, 0.42), (0.0, 0.30 * side, 0.38), 0.008, 0.008, STEEL, hips)
                kit.limb((0.0, 0.30 * side, 0.38), (0.03, 0.30 * side, 0.43), 0.008, 0.004, STEEL, hips)
        else:
            kit.blob((0.19, 0, 1.30), (0.02, 0.05, 0.03), CANDY, {"Chest": 1.0})        # bow tie
            for side, _ in SIDES:
                kit.blob((0.185, 0.06 * side, 1.30), (0.02, 0.05, 0.04), CANDY, {"Chest": 1.0})
    return props


def make_tuxedo():
    """Tuxedo, the South Pole's best agent: grey fedora with a gold badge, utility belt, grapple hooks, boots."""
    bird = build_person("Tuxedo", _penguin_sculpt, _penguin_paint(LEATHER), _penguin_props(True), jaw=(0.14, 0, 1.42), shoulder=PEN_SHOULDER)
    bird.scale = (0.64,) * 3
    return bird


def make_penguins(count):
    """Branch-office penguins in bow ties: one built, the rest copies in three sizes."""
    first = build_person("Penguin", _penguin_sculpt, _penguin_paint((0.95, 0.55, 0.1, 1)), _penguin_props(False), jaw=(0.14, 0, 1.42), shoulder=PEN_SHOULDER)
    flock = [first] + [fs.clone(first) for _ in range(count - 1)]
    for i, bird in enumerate(flock):
        bird.name = f"Penguin{i + 1}"
        bird.scale = ((0.52, 0.58, 0.48, 0.55)[i % 4],) * 3
    return flock


def make_dog(winter=True):
    """Dog in his fedora, plus a red scarf and earmuffs for the cold."""
    dog = f2.make_dog()
    if winter:
        kit = tm.Parts()
        neck, head = {"Neck1": 1.0}, {"Head": 1.0}
        kit.blob((0.37, 0, 1.11), (0.13, 0.14, 0.05), CANDY, neck, rotation=(0, -35, 0))
        kit.limb((0.30, 0.1, 1.08), (0.2, 0.2, 0.88), 0.04, 0.025, CANDY, neck)
        kit.blob((0.2, 0.2, 0.87), (0.03, 0.03, 0.03), TRIM, neck)
        for side, _ in SIDES:
            kit.blob((0.665, 0.075 * side, 1.335), (0.035, 0.02, 0.035), ELF_GREEN, head)   # earmuffs
        kit.to_object("DogWinter", dog, fs.paint_material())
    return dog


# ----------------------------------------------------------------- acting --
JAW_OPEN = 0.5
WALK_STRIDE = 1.0          # metres per full walk cycle (two steps) for a farmer-sized character


def walk_pose(distance, speed=1.2):
    """A walk cycle whose phase follows the distance travelled, so planted feet don't slide.
    Knees and elbows bend forward only; the arms swing against the legs; the hips sway and bob."""
    w = 2 * math.pi * distance / WALK_STRIDE
    k = min(1.0, 0.6 + 0.25 * speed)                    # longer, livelier steps when faster
    pose = {"lift": -0.012 * k - 0.018 * k * math.cos(2 * w),
            "Hips": (-0.03 * k, 0.07 * k * math.sin(w), 0.03 * k * math.sin(w)),
            "Spine": (0.02, -0.05 * k * math.sin(w), -0.02 * k * math.sin(w)),
            "Chest": (0.0, -0.04 * k * math.sin(w), 0.0),
            "Head": (0.02, 0.06 * k * math.sin(w), 0.0)}
    for side, s in SIDES:
        ph = w if s == "L" else w + math.pi
        pose["Thigh_" + s] = (0.34 * k * math.sin(ph), 0, 0)
        pose["Shin_" + s] = (-(0.08 + 0.75 * k * max(0.0, math.cos(ph)) ** 2), 0, 0)   # knee lifts the swinging foot
        pose["Foot_" + s] = (0.22 * k * math.sin(ph) - 0.05, 0, 0)
        down = -1.3 if s == "L" else 1.25
        bend = -0.3 if s == "L" else 0.3
        pose["UpperArm_" + s] = (-0.38 * k * math.sin(ph), 0, down)                        # opposite the leg
        pose["ForeArm_" + s] = (0, bend * (1.2 + 0.6 * max(0.0, -math.sin(ph))), 0)
    return pose


_LIFE = [0]
_ARMS_DOWN = {"UpperArm_L": (0, 0, -1.3), "UpperArm_R": (0, 0, 1.25)}


def _idle_arms(pose):
    """True when both arms hang at rest (so a talking gesture won't knock a held prop)."""
    for bone, (p0, y0, r0) in _ARMS_DOWN.items():
        p, y, r = pose.get(bone, (p0, y0, r0))
        if abs(p - p0) > 0.15 or abs(y - y0) > 0.15 or abs(r - r0) > 0.2:
            return False
    return all(abs(pose.get("ForeArm_" + s, (0, 0, 0))[1]) < 0.5 for s in "LR")


def life(path=None, heading=0.0, talk=()):
    """An additive layer that keeps a character alive: breathing, a slow weight shift, glances, the
    head leading into turns (anticipation), and nods and easy hand beats while talking. Every
    character gets its own phase and tempo so nobody moves in unison."""
    _LIFE[0] += 1
    rng = random.Random(_LIFE[0] * 7919 + 17)
    ph, rate, side0 = rng.uniform(0, 2 * math.pi), rng.uniform(0.8, 1.2), rng.randint(0, 1)

    def layer(pose, t):
        moving = path.speed(t) if path else 0.0
        calm = 1.0 - ramp(moving, 0.3, 2.5)
        add_turn(pose, "Chest", pitch=0.035 * math.sin(2.2 * rate * t + ph))                     # breathing
        add_turn(pose, "Spine", roll=0.03 * calm * math.sin(0.55 * rate * t + ph))                # weight shift
        add_turn(pose, "Hips", roll=-0.02 * calm * math.sin(0.55 * rate * t + ph))
        add_turn(pose, "Head", yaw=0.14 * calm * math.sin(0.27 * rate * t + 2 * ph) ** 3,
                 pitch=0.035 * math.sin(0.6 * t + ph))                                            # glances
        if path:                                                                                  # look into turns
            turn = wrap_angle(path.heading(t + 0.3) - path.heading(t))
            add_turn(pose, "Head", yaw=max(-0.45, min(0.45, 1.2 * turn)))
            add_turn(pose, "Neck", yaw=max(-0.2, min(0.2, 0.5 * turn)))
        speak = max([pulse(t, a, b, 0.3) for a, b in talk] or [0.0])
        if speak:
            add_turn(pose, "Head", pitch=0.08 * speak * math.sin(4.7 * rate * t + ph))          # nods on the beat
            add_turn(pose, "Chest", yaw=0.07 * speak * math.sin(1.1 * t + ph))
            if moving < 0.2 and _idle_arms(pose):
                beat = int((t + ph) / 1.9) + side0
                for side in ("R", "L"):
                    g = speak * (0.6 if (beat + (side == "L")) % 2 else 0.18) * (0.6 + 0.4 * math.sin(2.4 * t + ph))
                    ua, fa = pose.get("UpperArm_" + side, (0, 0, 0)), pose.get("ForeArm_" + side, (0, 0, 0))
                    bend = 1.1 * g if side == "R" else -1.1 * g                                    # elbows forward
                    pose["UpperArm_" + side] = (ua[0] + 0.6 * g, ua[1], ua[2] * (1 - 0.25 * g))
                    pose["ForeArm_" + side] = (fa[0], fa[1] + bend, fa[2])
        return pose
    return layer


def person(path=None, at=(0, 0, 0), heading=0.0, look=None, extra=None, arms=None, lean=0.0, talk=(), waddle=0.0,
           alive=True):
    """A bear, elf, penguin or Klaus: farmer_actor without the net-swatting arm. When moving, the arms
    pump like a runner's. arms(pose, t) can pose them; lean tips the body forward (a heavy bear);
    talk=[(start, end), ...] flaps the jaw; waddle rocks the body side to side with each step (penguins: 0.2)."""
    def act(pose, t):
        flap = max([0.5 + 0.5 * math.sin(21 * t) for a, b in talk if a <= t <= b] or [0.0])
        pose["Jaw"] = (JAW_OPEN * flap, 0, 0)
        if waddle and path:
            add_turn(pose, "Hips", roll=waddle * math.sin(2 * math.pi * path.distance(t) / 1.5) * min(1.0, path.speed(t)))
        speed = path.speed(t) if path else 0.0
        if path and speed > 0.2:
            swing = math.sin(2 * math.pi * path.distance(t) / 1.5)
            k = ramp(speed, 0.2, 2.0)
            pose["UpperArm_R"] = (0.9 * swing * k, 0, 1.25)
            pose["UpperArm_L"] = (-0.9 * swing * k, 0, -1.3)
            pose["ForeArm_R"] = (0, 0.9 * k, 0)
            pose["ForeArm_L"] = (0, -0.9 * k, 0)
        if path and speed > 0.05:                       # a real walk, its steps locked to the ground
            wk = ramp(speed, 0.05, 0.35) * (1 - ramp(speed, 2.2, 3.4))
            if wk > 0:
                pose = blend(pose, walk_pose(path.distance(t), speed), wk)
        if lean:
            add_turn(pose, "Spine", pitch=lean)
        if arms:
            arms(pose, t)
        pose = (extra(pose, t) or pose) if extra else pose
        pose = living(pose, t) if living else pose
        return JL.share_turn(pose)
    living = life(path, heading, talk) if alive and not getattr(extra, "flying", False) else None
    return farmer_actor(path, at=at, heading=heading, look=look, extra=act)


# ------------------------------------------------------ light, snow, sky --
def polar_light(mood="day"):
    """Lighting for the poles: "day", "twilight" (low pink sun), "night" (moon; add aurora()), "cave" (dim blue)."""
    if mood == "day":
        return fs.add_lighting((0.55, 0.72, 0.95, 1), 1.0, (0.45, 0.5, -0.55), 3.4, (1.0, 0.97, 0.92))
    if mood == "twilight":
        return fs.add_lighting((0.42, 0.40, 0.66, 1), 0.9, (0.7, 0.45, -0.22), 3.0, (1.0, 0.66, 0.50))
    if mood == "night":
        return fs.add_lighting((0.035, 0.06, 0.16, 1), 1.0, (0.5, 0.35, -0.6), 1.3, (0.62, 0.74, 1.0))
    return fs.add_lighting((0.03, 0.06, 0.12, 1), 0.6, (0.2, 0.3, -0.9), 0.5, (0.6, 0.8, 1.0))


def aurora(y=140.0, x0=-160.0, x1=160.0, height=55.0, seed=5, stars=160):
    """Northern (or southern) lights: glowing green and violet curtains far behind the set, plus stars."""
    rng = random.Random(seed)

    def curtain(sets, colour, base, phase):
        x = x0
        while x < x1:
            w = rng.uniform(1.2, 2.4)
            h = rng.uniform(14, 30)
            z = height + base + 9 * math.sin(0.035 * x + phase)
            sets.box((x, y + 14 * math.sin(0.02 * x + phase), z + h / 2), (w, 0.3, h), colour, taper=(0.5, 1.0))
            x += w * 0.8

    glow_set(lambda sets: curtain(sets, (0.2, 1.0, 0.5, 1), 0, 0.0), "AuroraGreen", (0.15, 1.0, 0.45, 1), 0.55)
    glow_set(lambda sets: curtain(sets, (0.6, 0.3, 1.0, 1), 16, 1.7), "AuroraViolet", (0.55, 0.25, 1.0, 1), 0.4)

    def sky(sets):
        for _ in range(stars):
            a, e = rng.uniform(0, 2 * math.pi), rng.uniform(0.12, 1.3)
            r = 260.0
            size = rng.uniform(0.5, 1.1)
            sets.box((r * math.cos(a) * math.cos(e), r * math.sin(a) * math.cos(e), r * math.sin(e)), (size, size, size), TRIM)
    glow_set(sky, "Stars", (1, 1, 1, 1), 3.0)


def snow_ground(sets, drifts=30, area=(-60, 60, -40, 60), keep=lambda x, y: True, seed=2, colour=SNOW):
    """Snow as far as the eye can see, with soft drifts. keep(x, y) -> False where drifts must not sit
    (paths, doorways, wherever characters walk)."""
    fs.add_ground(sets, colour)
    rng = random.Random(seed)
    for _ in range(drifts):
        x, y = rng.uniform(area[0], area[1]), rng.uniform(area[2], area[3])
        if keep(x, y):
            w = rng.uniform(1.5, 5.0)
            sets.ball((x, y, 0.0), (w, w * rng.uniform(0.6, 1.0), rng.uniform(0.2, 0.55)), colour)


def add_snow(shot, area=(-22, 22, -14, 22), flakes=500, speed=1.6, top=7.0, start=None, seed=4, glow=True):
    """Falling snow over an area, looping without a seam. Call it AFTER the lighting.
    start: story time the snow begins (None = snowing throughout). glow keeps flakes visible at night."""
    rng = random.Random(seed)
    sheet = fs.Set()
    for _ in range(flakes):
        x, y, z = rng.uniform(area[0], area[1]), rng.uniform(area[2], area[3]), rng.uniform(0, top)
        size = rng.uniform(0.025, 0.05)
        for lift in (0.0, top):                          # two copies one loop apart, so the loop is exact
            sheet.box((x, y, z + lift), (size, size, size), TRIM, rng.uniform(0, 1.5))
    snow = sheet.build("Snowfall")
    if glow:
        snow.data.materials.clear()
        snow.data.materials.append(fs.glow_material("Snowflake", (1, 1, 1, 1), 1.2))
    snow.visible_shadow = False
    for frame in range(1, round(shot.seconds * FPS) + 2):
        t = shot.story((frame - 1) / FPS)
        gone = start is not None and t < start
        snow.location = (0.35 * math.sin(0.6 * t), 0.2 * math.sin(0.43 * t + 1), 80.0 if gone else -((t * speed) % top))
        snow.keyframe_insert("location", frame=frame)
    return snow


def no_shadow_text():
    """Scribbled captions and name tags must not cast shadows on the snow. Call at the end of a shot."""
    for obj in bpy.data.objects:
        if obj.type in ("FONT", "CURVE"):
            obj.visible_shadow = False


# -------------------------------------------------------- no clipping! --
def check_clear(name, where, solids, start, end, radius=0.35, step=0.1):
    """Print a CLIP line for every moment a moving thing is inside a solid.
    where: a Path or a function of t giving a point. solids: [(x0, x1, y0, y1), ...] or with (z0, z1) added.
    Use it on every walking character and every moving camera; a shot is not done while it prints anything."""
    at = where.at if hasattr(where, "at") else where
    bad, t = [], start
    while t <= end:
        p = V(at(t))
        for box in solids:
            inside = box[0] - radius < p.x < box[1] + radius and box[2] - radius < p.y < box[3] + radius
            if inside and len(box) > 4:
                inside = box[4] - 0.05 < p.z < box[5]
            if inside:
                bad.append(t)
                break
        t += step
    if bad:
        print(f"CLIP {name}: inside a solid from t={bad[0]:.1f} to t={bad[-1]:.1f} ({len(bad)} samples)", flush=True)
    return not bad


# ------------------------------------------------------------- things --
def mover(shot, obj, at, heading=None, pitch=None, roll=None, spin=None):
    """Keyframe a prop or vehicle on every frame. at/heading/pitch/roll are functions of t (or constants);
    spin(t) turns it about its own long (X) axis: a drill, a wheel."""
    fn = lambda v: v if callable(v) else (lambda t, v=v: v)
    at, heading, pitch, roll = fn(at), fn(heading or 0.0), fn(pitch or 0.0), fn(roll or 0.0)
    obj.rotation_mode = "ZYX"
    for frame in range(1, round(shot.seconds * FPS) + 2):
        t = shot.story((frame - 1) / FPS)
        obj.location = V(at(t))
        obj.rotation_euler = ((spin(t) if spin else roll(t)), -pitch(t), heading(t))
        obj.keyframe_insert("location", frame=frame)
        obj.keyframe_insert("rotation_euler", frame=frame)
    return obj


def riding(at, heading, seat=(0, 0, 0)):
    """(at, heading) for a passenger: a point fixed to a vehicle that moves with at(t) and heading(t)."""
    fn = lambda v: v if callable(v) else (lambda t, v=v: v)
    at, heading = fn(at), fn(heading)

    def where(t):
        h = heading(t)
        return V(at(t)) + V((seat[0] * math.cos(h) - seat[1] * math.sin(h), seat[0] * math.sin(h) + seat[1] * math.cos(h), seat[2]))
    return where, heading


def child_of(obj, parent):
    obj.parent = parent
    return obj


def add_gift(sets, x, y, z=0.0, size=0.6, colour=CANDY, ribbon=GOLD, turn=0.0):
    """A wrapped present: box, ribbon both ways, bow."""
    h = size * 0.8
    sets.box((x, y, z + h / 2), (size, size, h), colour, turn)
    sets.box((x, y, z + h / 2), (size * 1.02, size * 0.16, h * 1.02), ribbon, turn)
    sets.box((x, y, z + h / 2), (size * 0.16, size * 1.02, h * 1.02), ribbon, turn)
    for side in (-1, 1):
        sets.ball((x + 0.1 * size * side, y, z + h + 0.05 * size), (0.13 * size, 0.07 * size, 0.08 * size), ribbon)


def add_tree(sets, x, y, height=3.0, snowy=True):
    """A pine: tiers of tapering boxes with snow on each."""
    sets.box((x, y, height * 0.1), (height * 0.08, height * 0.08, height * 0.2), LEATHER)
    for i in range(4):
        w = height * (0.55 - 0.11 * i)
        z = height * (0.2 + 0.2 * i)
        sets.box((x, y, z + height * 0.13), (w, w, height * 0.26), PINE, 0.4 * i, taper=(0.25, 0.25))
        if snowy:
            sets.box((x, y, z + height * 0.21), (w * 0.5, w * 0.5, height * 0.06), SNOW, 0.4 * i, taper=(0.4, 0.4))


def christmas_tree(x, y, height=14.0, lit=True):
    """The giant tree in the plaza: tiers, glowing baubles, a star. lit=False leaves the lights dark (to switch
    on later, build a second lit copy and swap with show())."""
    s = fs.Set()
    s.box((x, y, height * 0.06), (height * 0.07, height * 0.07, height * 0.12), LEATHER)
    spots = []
    for i in range(6):
        w = height * (0.52 - 0.075 * i)
        z = height * (0.10 + 0.14 * i)
        s.box((x, y, z + height * 0.10), (w, w, height * 0.20), PINE, 0.5 * i, taper=(0.3, 0.3))
        s.box((x, y, z + height * 0.165), (w * 0.52, w * 0.52, height * 0.04), SNOW, 0.5 * i, taper=(0.5, 0.5))
        for j in range(8):
            a = 0.5 * i + 2 * math.pi * j / 8
            r = w * 0.40
            spots.append((x + r * math.cos(a), y + r * math.sin(a), z + height * 0.045, (i + j) % 3))
    tree = s.build("ChristmasTree")
    colours = [((1.0, 0.15, 0.1, 1), "Red"), ((1.0, 0.8, 0.2, 1), "Gold"), ((0.2, 0.6, 1.0, 1), "Blue")]
    lights = []
    for k, (rgba, name) in enumerate(colours):
        def build(sets, k=k):
            for bx, by, bz, kind in spots:
                if kind == k:
                    sets.ball((bx, by, bz), (0.22, 0.22, 0.22), rgba)
        lights.append(glow_set(build, "TreeLights" + name, rgba, 6.0 if lit else 0.15))

    def star(sets):
        for turn in (0.0, 0.63, 1.26):
            sets.box((x, y, height * 0.98), (height * 0.09, 0.2, height * 0.03), GOLD, turn)
        sets.box((x, y, height * 0.98), (0.3, 0.3, height * 0.1), GOLD, taper=(0.1, 0.1))
    lights.append(glow_set(star, "TreeStar", (1.0, 0.85, 0.3, 1), 8.0 if lit else 0.2))
    return tree, lights


def show(shot, objs, start=None, end=None):
    """Make objects appear at story time `start` and/or vanish at `end` (scale to nothing: renders in every engine)."""
    for obj in objs if isinstance(objs, (list, tuple)) else [objs]:
        size = tuple(obj.scale)
        for frame in range(1, round(shot.seconds * FPS) + 2):
            t = shot.story((frame - 1) / FPS)
            on = (start is None or t >= start) and (end is None or t < end)
            obj.scale = size if on else (0, 0, 0)
            obj.keyframe_insert("scale", frame=frame)
        if obj.animation_data and obj.animation_data.action:
            for curve in obj.animation_data.action.fcurves:
                if curve.data_path == "scale":
                    for key in curve.keyframe_points:
                        key.interpolation = "CONSTANT"


# ----------------------------------------------------------- vehicles --
SNOWMOBILE_SEATS = [(-0.15, 0, 0.62), (-0.85, 0, 0.66)]     # driver, passenger (offsets from the origin)
SLEIGH_SEATS = [(0.35, 0.0, 0.95), (-0.55, 0.45, 0.95), (-0.55, -0.45, 0.95)]
SLEIGH_CARGO = (-2.0, 0.0, 0.85)                            # centre of the cargo bed floor
BORER_LENGTH, BORER_RADIUS = 11.0, 2.3
BORER_DECK = (-1.5, 0.0, 5.0)                               # on top of the borer, behind the cab


def make_snowmobile(colour=CANDY):
    """A two-seat snowmobile facing +X, origin on the snow under its middle."""
    s = fs.Set()
    s.box((0.1, 0, 0.42), (2.1, 0.62, 0.34), colour, taper=(0.86, 0.8))
    s.box((0.85, 0, 0.62), (0.75, 0.56, 0.22), colour, taper=(0.5, 0.7))          # nose cowl
    s.box((-0.5, 0, 0.60), (1.25, 0.46, 0.12), GEAR)                                # seat
    s.box((0.55, 0, 0.86), (0.06, 0.52, 0.3), (0.5, 0.75, 0.95, 1), taper=(1, 0.8))   # windscreen
    s.stick((0.42, -0.42, 0.9), (0.42, 0.42, 0.9), 0.025, 0.025, GEAR)              # handlebars
    s.stick((0.45, 0, 0.6), (0.42, 0, 0.9), 0.03, 0.03, STEEL_DARK)
    s.box((-0.45, 0, 0.16), (1.7, 0.44, 0.3), GEAR)                                 # track
    for side in (-1, 1):
        s.box((0.95, 0.42 * side, 0.05), (1.3, 0.14, 0.06), STEEL)                  # ski
        s.box((1.62, 0.42 * side, 0.12), (0.22, 0.14, 0.06), STEEL, taper=(0.5, 1))
        s.stick((0.8, 0.3 * side, 0.4), (0.95, 0.42 * side, 0.08), 0.03, 0.03, STEEL_DARK)
    s.ball((1.18, 0, 0.56), (0.07, 0.16, 0.08), YELLOW)                             # headlight
    s.box((-1.15, 0, 0.5), (0.3, 0.5, 0.25), GEAR_GREY)                             # luggage box
    return s.build("Snowmobile")


def make_sleigh():
    """The Klaus Industries rocket sleigh, facing +X: seats in front, an open cargo bed behind, twin boosters.
    Returns (sleigh, flames): show() the flames while it flies."""
    s = fs.Set()
    s.box((-0.6, 0, 0.62), (4.6, 1.7, 0.5), SANTA_RED, taper=(1.0, 1.08))             # hull
    s.box((1.9, 0, 0.9), (0.9, 1.7, 0.9), SANTA_RED, taper=(0.3, 1.0))                # curled prow
    s.box((2.2, 0, 1.45), (0.35, 1.5, 0.3), GOLD, taper=(0.6, 0.9))
    s.box((1.1, 0, 1.05), (0.12, 1.6, 0.5), GEAR_GREY)                                # dashboard
    s.box((-0.1, 0, 0.9), (1.5, 1.5, 0.08), GEAR)                                     # seat cushions
    s.box((-0.95, 0, 1.3), (0.16, 1.6, 0.9), SANTA_DARK)                              # seat back
    for side in (-1, 1):
        s.box((-0.6, 0.88 * side, 1.0), (4.4, 0.08, 0.3), GOLD)                       # gunwale
        s.box((-0.4, 0.75 * side, 0.08), (5.2, 0.12, 0.1), GOLD)                      # runner
        s.box((2.35, 0.75 * side, 0.28), (0.5, 0.12, 0.1), GOLD, taper=(0.5, 1))
        for x in (-2.2, -0.6, 1.0):
            s.stick((x, 0.75 * side, 0.1), (x, 0.8 * side, 0.4), 0.04, 0.04, GOLD)
        s.stick((-2.2, 1.05 * side, 0.75), (-3.6, 1.05 * side, 0.75), 0.26, 0.2, STEEL)           # booster
        s.stick((-3.6, 1.05 * side, 0.75), (-3.9, 1.05 * side, 0.75), 0.2, 0.3, STEEL_DARK)
        s.box((-2.9, 1.05 * side, 0.75), (0.5, 0.56, 0.1), CANDY)
    s.box((-2.85, 0, 0.9), (0.1, 1.7, 0.4), SANTA_DARK)                               # tailgate
    sleigh = s.build("Sleigh")

    def fire(sets):
        for side in (-1, 1):
            sets.stick((-3.9, 1.05 * side, 0.75), (-5.6, 1.05 * side, 0.75), 0.24, 0.02, YELLOW)
    flames = child_of(glow_set(fire, "SleighFlames", (1.0, 0.55, 0.1, 1), 9.0), sleigh)
    return sleigh, flames


def make_borer():
    """THE BORER: the bears' tunnelling machine, facing +X, origin on the ground under its middle.
    Returns (borer, drill). The drill is a child at the nose: spin it with mover(shot, drill, (5.5, 0, 2.5), spin=...)
    AFTER moving the borer (the drill's `at` is then relative to the borer)."""
    s = fs.Set()
    r, half = BORER_RADIUS, BORER_LENGTH / 2
    s.stick((-half, 0, r + 0.2), (half, 0, r + 0.2), r, r, STEEL, 20)                 # hull
    for x in (-4.0, -1.5, 1.0, 3.5):
        s.stick((x, 0, r + 0.2), (x + 0.35, 0, r + 0.2), r + 0.12, r + 0.12, STEEL_DARK, 20)   # hoops
    s.box((0.8, 0, 2 * r + 0.75), (2.6, 2.2, 1.2), STEEL_DARK, taper=(0.75, 0.8))     # cab
    s.box((2.05, 0, 2 * r + 0.85), (0.1, 1.7, 0.6), LENS)                             # cab window
    s.box((-2.2, 0, 2 * r + 0.28), (3.6, 2.4, 0.16), STEEL_DARK)                      # deck behind the cab
    for side in (-1, 1):
        s.box((0, (r + 0.25) * side, 0.5), (BORER_LENGTH * 0.92, 0.9, 1.0), GEAR)     # tracks
        for i in range(9):
            s.box((-4.4 + 1.1 * i, (r + 0.25) * side, 0.5), (0.25, 1.0, 1.1), STEEL_DARK)
        s.stick((-2.2, 1.15 * side, 2 * r + 0.3), (-2.2, 1.15 * side, 2 * r + 1.2), 0.04, 0.04, YELLOW)   # deck rail
        s.stick((-3.9, 1.15 * side, 2 * r + 0.3), (-3.9, 1.15 * side, 2 * r + 1.2), 0.04, 0.04, YELLOW)
        s.stick((-3.9, 1.15 * side, 2 * r + 1.2), (-0.5, 1.15 * side, 2 * r + 1.2), 0.04, 0.04, YELLOW)
    s.stick((-half - 0.6, 0, r + 0.2), (-half, 0, r + 0.2), r * 0.7, r, STEEL_DARK, 20)   # tail
    s.box((-half - 0.62, 0, r + 0.2), (0.1, 1.8, 2.6), GEAR)                          # rear hatch
    for i in range(6):                                                                # hazard stripes on the nose ring
        a = 2 * math.pi * i / 6
        s.box((half - 0.3, (r + 0.05) * math.cos(a), r + 0.2 + (r + 0.05) * math.sin(a)), (0.5, 0.5, 0.5), YELLOW, taper=(0.9, 0.9))
    borer = s.build("Borer")
    d = fs.Set()
    d.stick((0, 0, 0), (4.2, 0, 0), r * 0.98, 0.12, STEEL, 20)
    for i in range(40):                                                               # the spiral blade
        k = i / 40
        a = 9.0 * k
        rad = r * (1 - 0.94 * k)
        d.box((4.2 * k, rad * math.cos(a), rad * math.sin(a)), (0.3, 0.42, 0.42), STEEL_DARK, taper=(0.6, 0.6))
    drill = d.build("BorerDrill")
    drill.parent = borer
    drill.location = (half, 0, r + 0.2)
    return borer, drill


# ----------------------------------------- Klaus Industries, North Pole --
# The campus, seen from the south gate looking north (+Y). All shots that happen here share these places.
PLAZA = V((0, 0, 0))                # open square, 44 m wide, with the giant tree in the middle
TREE = V((0, 6, 0))
HQ_DOOR = V((0, 33.6, 0))           # glass tower at the north end; its door faces the plaza (-Y)
FACTORY_DOOR = V((-21.9, 8, 0))     # west side: the toy factory, door faces +X
VAULT_DOOR = V((21.9, 10, 0))       # east side: the warehouse and cookie vault, door faces -X
GATE = V((0, -36, 0))               # south gate in the perimeter wall
RAIL_START = V((-16, -24, 0))       # the sleigh launch rail runs east along the south side and ramps into the sky
RAIL_END = V((44, -24, 16))
STACKS = [V((-40, 30, 22)), V((-34, 34, 26))]     # tops of the candy-striped chimneys: shot.smoke() from here
CAMPUS_SOLIDS = [                   # footprints nothing may pass through (x0, x1, y0, y1): use with check_clear()
    (-8, 8, 34, 46),                # HQ tower
    (-46, -22, -6, 24),             # factory
    (22, 46, -4, 26),               # warehouse
    (-1.6, 1.6, 4.4, 7.6),          # tree trunk and lowest branches
    (-40, -26, -34, -18),           # reindeer hangar
    (-50, -4, -37, -35), (4, 50, -37, -35),       # perimeter wall, either side of the gate
]


def rail_point(k):
    """A point on the sleigh rail: k=0 at the start, 1 at the lip of the ramp. Level, then a curve up."""
    k = max(0.0, min(1.0, k))
    return V((RAIL_START.x + (RAIL_END.x - RAIL_START.x) * k, RAIL_START.y, 1.0 + (RAIL_END.z - 1.0) * smoothstep(0.35, 1.0, k) ** 1.5))


def campus_set(mood="night", lights=True, tree_lit=True, seed=3):
    """The Klaus Industries North Pole Complex: a modern industrial campus under snow.
    mood: "day", "twilight" or "night" (also sets the light; at night adds the aurora).
    Returns {"tree": tree object, "tree_lights": [glow objects], "windows": glow object}."""
    rng = random.Random(seed)
    night = mood != "day"
    s = fs.Set()
    snow_ground(s, 46, (-70, 70, -70, 80), keep=lambda x, y: not (-21 < x < 21 and -34 < y < 33) and not any(
        b[0] - 3 < x < b[1] + 3 and b[2] - 3 < y < b[3] + 3 for b in CAMPUS_SOLIDS))
    s.box((0, 0, 0.01), (43, 66, 0.04), (0.60, 0.66, 0.74, 1))                       # swept plaza paving
    for i in range(-5, 6):                                                           # paving joints
        s.box((i * 4.0, 0, 0.035), (0.08, 66, 0.02), (0.48, 0.54, 0.62, 1))
    glass, frame = (0.12, 0.22, 0.34, 1), (0.80, 0.84, 0.90, 1)
    # headquarters tower
    s.box((0, 40, 17), (16, 12, 34), glass)
    for z in range(4, 34, 4):
        s.box((0, 40, z), (16.3, 12.3, 0.35), frame)
    for x in (-8, -4, 0, 4, 8):
        s.box((x, 33.95, 17), (0.3, 0.2, 34), frame)
    s.box((0, 40, 34.6), (17, 13, 1.2), SANTA_RED)                                   # red cap
    s.stick((0, 40, 35), (0, 40, 46), 0.25, 0.08, CANDY)                             # mast
    for z in range(36, 46, 2):
        s.stick((0, 40, z), (0, 40, z + 1), 0.26, 0.2, TRIM)
    s.box((0, 33.5, 2.0), (5.0, 1.2, 4.0), frame)                                    # entrance porch
    s.box((0, 33.2, 4.3), (6.0, 2.0, 0.4), SANTA_RED)
    # factory (west): long hall, saw-tooth roof, two striped chimneys
    s.box((-34, 9, 5.5), (24, 30, 11), (0.78, 0.80, 0.84, 1))
    s.box((-34, 9, 0.6), (24.2, 30.2, 1.2), SANTA_DARK)
    for i in range(6):
        s.box((-34, -3.5 + 5 * i, 12.2), (24, 5, 2.4), (0.30, 0.34, 0.42, 1), taper=(1.0, 0.05))
    for top in STACKS:
        s.stick((top.x, top.y, 0), (top.x, top.y, top.z), 2.0, 1.5, TRIM, 14)
        for z in range(2, int(top.z) - 1, 5):
            s.stick((top.x, top.y, z), (top.x, top.y, z + 2.5), 2.0 - 0.5 * z / top.z + 0.03, 2.0 - 0.5 * (z + 2.5) / top.z + 0.03, CANDY, 14)
    s.box((-21.6, 8, 2.1), (0.9, 5.4, 4.2), SANTA_DARK)                              # factory door frame
    # warehouse and cookie vault (east)
    s.box((34, 11, 5), (24, 30, 10), (0.70, 0.74, 0.80, 1))
    s.box((34, 11, 0.6), (24.2, 30.2, 1.2), PINE)
    s.box((34, 11, 10.3), (24.6, 30.6, 0.6), frame)
    s.box((21.6, 10, 2.3), (0.9, 6.0, 4.6), STEEL_DARK)                              # vault door frame
    # conveyor bridge from the factory to the warehouse, crossing behind the tree
    s.box((0, 22, 8.5), (44, 2.4, 2.2), (0.55, 0.60, 0.68, 1))
    for x in (-14, 0, 14):
        s.box((x, 22, 3.7), (0.7, 0.7, 7.4), STEEL_DARK)
    # reindeer hangar (south-west), an arched shed
    for i in range(7):
        a0, a1 = math.pi * i / 7, math.pi * (i + 1) / 7
        s.box((-33 + 7 * math.cos((a0 + a1) / 2), -26, 7 * math.sin((a0 + a1) / 2)), (3.4, 16, 0.5), (0.52, 0.30, 0.18, 1))
    s.box((-33, -33.8, 3.2), (13.5, 0.4, 6.4), (0.36, 0.20, 0.12, 1))
    # the sleigh launch rail
    for i in range(40):
        a, b = rail_point(i / 40), rail_point((i + 1) / 40)
        for side in (-1, 1):
            s.stick(a + V((0, 0.75 * side, -0.1)), b + V((0, 0.75 * side, -0.1)), 0.1, 0.1, STEEL)
        if i % 4 == 0:
            s.box((a.x, a.y, (a.z - 0.2) / 2), (0.35, 1.9, max(0.2, a.z - 0.2)), STEEL_DARK)
    # perimeter wall, gate posts, containers wrapped as presents, pines
    for x0, x1 in ((-50, -4), (4, 50)):
        s.box(((x0 + x1) / 2, -36, 1.6), (x1 - x0, 1.0, 3.2), (0.66, 0.70, 0.76, 1))
        s.box(((x0 + x1) / 2, -36, 3.3), (x1 - x0, 1.3, 0.3), SNOW)
    for side in (-1, 1):
        s.box((4.6 * side, -36, 2.6), (1.6, 1.6, 5.2), SANTA_RED)
        s.box((4.6 * side, -36, 5.4), (1.9, 1.9, 0.5), SNOW)
        for x, y in ((12, -30), (16, -14), (16, 28), (10, 30)):
            add_gift(s, x * side + (2 if side < 0 else 0), y, 0, 2.6, (CANDY, PINE, (0.15, 0.3, 0.7, 1))[int(abs(x + y)) % 3], GOLD, 0.2 * side)
        for y in (-28, -12, 28):
            add_tree(s, 19.5 * side, y, rng.uniform(3.5, 5.5))
    for _ in range(30):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(75, 130)
        add_tree(s, r * math.cos(a), r * math.sin(a), rng.uniform(5, 11))
    for i in range(18):                                                              # ice mountains on the horizon
        a = 2 * math.pi * i / 18 + 0.2
        w = rng.uniform(40, 70)
        s.box((190 * math.cos(a), 190 * math.sin(a), 0), (w, w, rng.uniform(40, 90)), SNOW_SHADE, a, taper=(0.15, 0.15))
    # lamp posts round the plaza, with candy stripes
    posts = [(x, y) for x in (-18, 18) for y in (-28, -16, -4, 20, 30)] + [(-7, -30), (7, -30)]
    for x, y in posts:
        s.stick((x, y, 0), (x, y, 4.2), 0.09, 0.07, TRIM)
        for z in (0.6, 1.8, 3.0):
            s.stick((x, y, z), (x, y, z + 0.6), 0.095, 0.09, CANDY)
    s.build("KlausCampus")
    polar_light("day" if mood == "day" else mood)
    if mood == "night":
        aurora()
    strength = 2.2 if night else 0.5

    def windows(sets):
        for z in range(2, 32, 4):
            for x in (-6, -2, 2, 6):
                if rng.random() < 0.75:
                    sets.box((x, 33.9, z + 2), (3.2, 0.12, 2.6), (1, 0.85, 0.5, 1))
        for y in range(-3, 22, 5):
            sets.box((-21.95, y + 0.5, 7.5), (0.12, 3.2, 1.8), (1, 0.85, 0.5, 1))
            sets.box((21.95, y + 2.5, 7.0), (0.12, 3.0, 1.4), (1, 0.85, 0.5, 1))
        for x in range(-18, 20, 4):
            sets.box((x, 20.75, 8.6), (2.6, 0.1, 1.0), (1, 0.85, 0.5, 1))
    result = {"windows": glow_set(windows, "CampusWindows", (1.0, 0.82, 0.45, 1), strength)}

    def sign(sets):
        sets.box((0, 33.85, 30.5), (10.5, 0.15, 2.6), (1, 1, 1, 1))
    glow_set(sign, "SignBoard", (1.0, 0.95, 0.9, 1), 0.55)
    fs.add_text("KLAUS INDUSTRIES", (0, 33.7, 30.5), 1.15, fs.flat_material("Sign_Red", SANTA_RED))
    if lights:
        def bulbs(sets):
            for x, y in posts:
                sets.ball((x, y, 4.4), (0.28, 0.28, 0.28), (1, 0.9, 0.6, 1))
            for (x0, y0), (x1, y1) in zip(posts[:4], posts[1:5]):                    # strings of fairy lights
                pass
            for x in (-18, 18):
                for i in range(60):
                    y = -28 + i * (58 / 59)
                    if -4 < y < 20:
                        continue
                    sag = 0.5 * math.sin(math.pi * ((y + 28) % 12) / 12)
                    sets.ball((x, y, 4.0 - sag), (0.09, 0.09, 0.09), (1, 0.9, 0.6, 1))
        glow_set(bulbs, "PlazaLights", (1.0, 0.85, 0.5, 1), 8.0 if night else 1.0)
        if night:
            for x, y in posts[::2]:
                add_lamp((x, y, 4.3), 900, (1.0, 0.85, 0.6))
            add_lamp((0, 20, 12), 6000, (1.0, 0.9, 0.75))
            add_lamp((0, -12, 12), 5000, (0.8, 0.9, 1.0))
    tree, tree_lights = christmas_tree(TREE.x, TREE.y, 14.0, tree_lit)
    result.update(tree=tree, tree_lights=tree_lights)
    return result
