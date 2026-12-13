"""
SECRET AGENT TURKEY 4: NOT SO SECRET SERVICE - every shot, the new cast, the sets, VOICE and SOUND.
Built by film4.py; REQUIRES ice_kit.py and the files it needs.

Dog teams up with Agent Baldwin (a bald eagle) and Agent Quackers (a duck) as "incognito" security for
President Bigsby. Commander Honk's geese snatch the President in mid-speech and fly him to Canada with
his launch briefcase: the target is the Duck Conservatory. Border, forest, lake lair, missile, medals.
"""

import math, random
import bpy
from mathutils import Vector
import ice_kit as K
V = Vector

fs, f1, f2, tm, cs = K.fs, K.f1, K.f2, K.tm, K.cs
ramp, pulse, add_turn = K.ramp, K.pulse, K.add_turn
Path, FPS, SIDES = K.Path, K.FPS, K.SIDES
smoothstep, mix, ring, build_person = K.smoothstep, K.mix, K.ring, K.build_person
INK, PAPER, RED, YELLOW = f1.INK, f1.PAPER, f1.RED, f1.YELLOW
HALF, PI = math.pi / 2, math.pi
SZ = cs.SHOULDER_Z

BLACK = (0.02, 0.02, 0.025, 1)
SUIT_BLACK = (0.03, 0.03, 0.04, 1)
NAVY = (0.06, 0.10, 0.26, 1)
SHIRT = (0.95, 0.95, 0.93, 1)
TIE_RED = (0.70, 0.05, 0.08, 1)
EAGLE_BROWN = (0.30, 0.17, 0.08, 1)
EAGLE_DARK = (0.17, 0.09, 0.04, 1)
BEAK_YELLOW = (1.0, 0.76, 0.10, 1)
DUCK_GREEN = (0.04, 0.42, 0.20, 1)
DUCK_GREY = (0.62, 0.62, 0.60, 1)
CHESTNUT = (0.48, 0.22, 0.10, 1)
SPECULUM = (0.15, 0.30, 0.85, 1)
ORANGE = (1.0, 0.50, 0.08, 1)
GOOSE_BODY = (0.40, 0.34, 0.27, 1)
GOOSE_PALE = (0.80, 0.76, 0.68, 1)
SERGE = (0.75, 0.06, 0.06, 1)
MOOSE = (0.30, 0.19, 0.11, 1)
MOOSE_DARK = (0.16, 0.10, 0.06, 1)
ANTLER = (0.82, 0.74, 0.58, 1)
TAN = (0.68, 0.54, 0.34, 1)
COMMAND_GREEN = (0.10, 0.24, 0.12, 1)
LAWN = (0.24, 0.52, 0.18, 1)
WHITE_STONE = (0.93, 0.92, 0.88, 1)
ROAD = (0.18, 0.18, 0.20, 1)
WOOD = (0.40, 0.26, 0.14, 1)
GLASS = (0.55, 0.80, 0.85, 1)
SKIN = (0.88, 0.66, 0.54, 1)
EYE_Y = (1.0, 0.85, 0.15, 1)

f1.LOOKS.update({
    "goose": dict(BODY=GOOSE_BODY, BREAST=GOOSE_PALE, NECK=BLACK, HEAD=BLACK, FEATHER_BROWN=(0.36, 0.30, 0.24, 1),
                  COVERT=(0.46, 0.40, 0.32, 1), FEATHER_DARK=(0.05, 0.05, 0.05, 1), FEATHER_TIP=(0.92, 0.90, 0.86, 1),
                  FEATHER_BAR=(0.62, 0.58, 0.50, 1), BEAK=BLACK, LEGS=BLACK),
    "duckling": dict(BODY=(1.0, 0.85, 0.25, 1), BREAST=(1.0, 0.92, 0.45, 1), NECK=(1.0, 0.85, 0.25, 1), HEAD=(1.0, 0.85, 0.25, 1),
                     FEATHER_BROWN=(0.98, 0.80, 0.22, 1), COVERT=(1.0, 0.86, 0.30, 1), FEATHER_DARK=(0.9, 0.7, 0.2, 1),
                     FEATHER_TIP=(1.0, 0.95, 0.6, 1), FEATHER_BAR=(1.0, 0.9, 0.5, 1), BEAK=ORANGE, LEGS=ORANGE),
})


def band(a, b, v, soft=0.012):
    return smoothstep(a - soft, a + soft, v) * (1 - smoothstep(b - soft, b + soft, v))


def eyes(kit, x, y, z, size, iris, w):
    for side, _ in SIDES:
        kit.blob((x, y * side, z), (size * 0.6, size, size), PAPER, w)
        kit.blob((x + size * 0.45, y * side, z), (size * 0.3, size * 0.55, size * 0.6), iris, w)
        kit.blob((x + size * 0.6, y * side, z), (size * 0.15, size * 0.3, size * 0.32), INK, w)


def human_arms_legs(blob, limb, arm_r=0.085, leg_r=0.10, hand=None, foot=True, hip_y=0.11):
    for side, _ in SIDES:
        limb((0, 0.22 * side, SZ), (0, 0.48 * side, SZ), arm_r, arm_r * 0.9)
        limb((0, 0.48 * side, SZ), (0, 0.70 * side, SZ), arm_r * 0.9, arm_r * 0.8)
        if hand:
            hand(side)
        y = hip_y * side
        limb((0, y, 0.88), (0, y, 0.50), leg_r, leg_r * 0.85)
        limb((0, y, 0.50), (0, y, 0.13), leg_r * 0.85, leg_r * 0.75)
        if foot:
            blob((0.07, y, 0.06), (0.16, 0.085, 0.06))


# ================================================================== cast ==
# -- Agent Baldwin, bald eagle, Secret Service --
def _eagle_sculpt(blob, limb):
    blob((0, 0, 0.95), (0.22, 0.25, 0.18))
    blob((0.05, 0, 1.14), (0.27, 0.29, 0.25))                  # barrel chest
    blob((0.02, 0, 1.31), (0.21, 0.30, 0.13))
    limb((0, 0, 1.36), (0.02, 0, 1.50), 0.09, 0.08)
    blob((0.03, 0, 1.60), (0.15, 0.14, 0.15))                  # head
    blob((-0.05, 0, 1.58), (0.13, 0.13, 0.12))                 # ruffled back of the head
    for side, _ in SIDES:
        limb((0, 0.22 * side, SZ), (0, 0.48 * side, SZ), 0.09, 0.08)
        limb((0, 0.48 * side, SZ), (0, 0.70 * side, SZ), 0.08, 0.06)
        blob((0, 0.80 * side, SZ), (0.06, 0.13, 0.025))         # wing-hand of primaries
        for dx in (-0.05, 0.0, 0.05):
            limb((dx * 0.5, 0.82 * side, SZ), (dx, 0.95 * side, SZ - 0.01), 0.03, 0.012)
        y = 0.11 * side
        limb((0, y, 0.88), (0, y, 0.50), 0.10, 0.085)              # suit trousers
        limb((0, y, 0.50), (0, y, 0.13), 0.045, 0.04)              # bare yellow shin
        for dy in (-0.045, 0.0, 0.045):
            limb((0.0, y, 0.06), (0.15, y + 1.6 * dy, 0.04), 0.04, 0.02)   # talons
        limb((0.0, y, 0.06), (-0.10, y, 0.04), 0.035, 0.02)


def _eagle_paint(x, y, z):
    ay = abs(y)
    arm = smoothstep(0.27, 0.29, ay) * smoothstep(1.2, 1.24, z)
    rgba = SUIT_BLACK
    rgba = mix(rgba, EAGLE_BROWN, arm * smoothstep(0.66, 0.70, ay))            # feathered wing-hands out of the sleeves
    rgba = mix(rgba, SHIRT, arm * band(0.62, 0.67, ay))                        # cuffs
    shirt = smoothstep(0.04, 0.07, x) * (1 - smoothstep(0.05 + 0.08 * (z - 1.05), 0.07 + 0.08 * (z - 1.05), ay)) * band(1.02, 1.42, z)
    rgba = mix(rgba, SHIRT, shirt * (1 - arm))
    rgba = mix(rgba, TIE_RED, smoothstep(0.06, 0.09, x) * (1 - smoothstep(0.018, 0.028, ay)) * band(1.06, 1.40, z) * (1 - arm))
    rgba = mix(rgba, TRIM_WHITE, smoothstep(1.44, 1.47, z) * (1 - arm))         # white head
    return mix(rgba, BEAK_YELLOW, 1 - smoothstep(0.48, 0.51, z))               # yellow legs and talons


TRIM_WHITE = (0.97, 0.97, 0.95, 1)


def _eagle_props(kit):
    head, jaw = {"Head": 1.0}, {"Jaw": 1.0}
    kit.limb((0.14, 0, 1.62), (0.27, 0, 1.58), 0.06, 0.025, BEAK_YELLOW, head)          # hooked beak
    kit.limb((0.27, 0, 1.58), (0.29, 0, 1.52), 0.025, 0.008, BEAK_YELLOW, head)
    kit.limb((0.13, 0, 1.565), (0.23, 0, 1.55), 0.035, 0.012, BEAK_YELLOW, jaw)
    eyes(kit, 0.13, 0.065, 1.65, 0.03, EYE_Y, head)
    for side, _ in SIDES:
        kit.blob((0.155, 0.065 * side, 1.69), (0.03, 0.06, 0.015), TRIM_WHITE, head, rotation=(-14 * side, 0, 0))   # stern brow
        kit.blob((0.165, 0.062 * side, 1.655), (0.012, 0.05, 0.03), BLACK, head)                # aviators
        kit.limb((0.16, 0.10 * side, 1.665), (0.0, 0.14 * side, 1.67), 0.006, 0.006, GOLD_RIM, head)
    kit.limb((0.168, -0.02, 1.665), (0.168, 0.02, 1.665), 0.006, 0.006, GOLD_RIM, head)
    kit.limb((0.0, -0.15, 1.60), (-0.05, -0.17, 1.42), 0.006, 0.006, PAPER, head)          # earpiece coil
    kit.blob((0.18, 0.12, 1.30), (0.015, 0.03, 0.035), GOLD_RIM, {"Chest": 1.0})          # badge


GOLD_RIM = K.GOLD


def make_eagle():
    eagle = build_person("Baldwin", _eagle_sculpt, _eagle_paint, _eagle_props, jaw=(0.13, 0, 1.56))
    eagle.scale = (1.08,) * 3
    return eagle


# -- Agent Quackers, mallard duck --
DUCK_SHOULDER = 1.02


def _duck_sculpt(blob, limb):
    blob((-0.03, 0, 0.82), (0.30, 0.29, 0.30))                 # pear of a body
    blob((0.04, 0, 1.02), (0.25, 0.26, 0.24))                  # breast
    limb((0.03, 0, 1.18), (0.05, 0, 1.36), 0.10, 0.09)
    blob((0.06, 0, 1.46), (0.17, 0.155, 0.16))                 # round head
    blob((-0.30, 0, 0.90), (0.12, 0.13, 0.06))                 # tail
    for side, _ in SIDES:
        blob((0, 0.36 * side, DUCK_SHOULDER), (0.09, 0.17, 0.035))     # wings
        blob((0, 0.58 * side, DUCK_SHOULDER), (0.07, 0.11, 0.03))
        y = 0.10 * side
        limb((0, y, 0.62), (0, y, 0.12), 0.05, 0.045)
        blob((0.10, y, 0.05), (0.17, 0.12, 0.03))              # webbed foot
        for dy in (-0.06, 0.0, 0.06):
            limb((0.10, y, 0.05), (0.25, y + dy * 1.3, 0.04), 0.022, 0.018)


def _duck_paint(x, y, z):
    ay = abs(y)
    wing = smoothstep(0.27, 0.29, ay) * band(0.94, 1.10, z)
    rgba = DUCK_GREY
    rgba = mix(rgba, CHESTNUT, smoothstep(0.02, 0.08, x) * band(0.80, 1.27, z) * (1 - wing))
    rgba = mix(rgba, (0.42, 0.40, 0.36, 1), wing)
    rgba = mix(rgba, SPECULUM, wing * band(0.44, 0.52, ay))                    # the blue stripe on each wing
    rgba = mix(rgba, TRIM_WHITE, band(1.27, 1.32, z) * (1 - wing))             # white collar
    rgba = mix(rgba, DUCK_GREEN, smoothstep(1.31, 1.33, z))
    rgba = mix(rgba, BLACK, (1 - smoothstep(-0.30, -0.25, x)) * band(0.82, 1.0, z))    # black tail curl
    return mix(rgba, ORANGE, 1 - smoothstep(0.60, 0.63, z))


def _duck_props(kit):
    head, jaw = {"Head": 1.0}, {"Jaw": 1.0}
    kit.blob((0.25, 0, 1.44), (0.13, 0.085, 0.03), ORANGE, head)                # wide flat bill
    kit.blob((0.36, 0, 1.445), (0.025, 0.03, 0.015), BLACK, head)               # nail
    kit.blob((0.23, 0, 1.405), (0.11, 0.075, 0.02), ORANGE, jaw)
    eyes(kit, 0.17, 0.088, 1.53, 0.058, (0.30, 0.18, 0.06, 1), head)
    for side, _ in SIDES:
        kit.blob((0.21, 0.098 * side, 1.555), (0.008, 0.012, 0.012), PAPER, head)        # eye glint
        kit.blob((0.17, 0.088 * side, 1.585), (0.03, 0.055, 0.012), (0.02, 0.25, 0.12, 1), head, rotation=(-12 * side, 0, 0))   # brow
    kit.limb((-0.33, 0, 0.94), (-0.36, 0, 1.03), 0.02, 0.015, BLACK, {"Hips": 1.0})        # drake curl
    kit.limb((-0.36, 0, 1.03), (-0.31, 0, 1.06), 0.015, 0.01, BLACK, {"Hips": 1.0})
    ring(kit, (0.04, 0, 1.12), 0.24, 0.25, 0.012, (0.15, 0.30, 0.85, 1), {"Spine": 1.0})   # lanyard
    kit.blob((0.28, 0, 1.0), (0.012, 0.045, 0.06), PAPER, {"Spine": 1.0})                  # ID card
    kit.blob((0.29, 0, 1.02), (0.012, 0.03, 0.02), SPECULUM, {"Spine": 1.0})
    kit.limb((0.0, -0.155, 1.47), (-0.03, -0.17, 1.33), 0.005, 0.005, PAPER, head)        # earpiece


def make_duck():
    duck = build_person("Quackers", _duck_sculpt, _duck_paint, _duck_props, jaw=(0.16, 0, 1.42), shoulder=DUCK_SHOULDER)
    duck.scale = (0.74,) * 3
    return duck


def duck_disguise(duck):
    """Nose-glasses and an enormous moustache: the duck's idea of incognito."""
    kit = tm.Parts()
    head = {"Head": 1.0}
    for side, _ in SIDES:
        c = (0.235, 0.092 * side, 1.535)
        pts = [(c[0], c[1] + 0.066 * math.cos(a), c[2] + 0.062 * math.sin(a)) for a in [2 * PI * k / 10 for k in range(11)]]
        for a, b in zip(pts, pts[1:]):
            kit.limb(a, b, 0.009, 0.009, BLACK, head)                                 # wire rims round each eye
        kit.limb((0.235, 0.158 * side, 1.535), (0.10, 0.165 * side, 1.55), 0.007, 0.007, BLACK, head)
        kit.blob((0.30, 0.09 * side, 1.465), (0.05, 0.11, 0.028), (0.25, 0.14, 0.06, 1), head, rotation=(18 * side, 0, 0))
    kit.limb((0.235, -0.026, 1.535), (0.235, 0.026, 1.535), 0.008, 0.008, BLACK, head)
    kit.blob((0.22, 0, 1.635), (0.02, 0.12, 0.022), BLACK, head)                  # bushy fake brow
    return kit.to_object("DuckDisguise", duck, fs.paint_material())


def dog_gear(dog):
    """Dog's Secret Service look: dark glasses and an earpiece under the fedora."""
    kit = tm.Parts()
    head = {"Head": 1.0}
    for side, _ in SIDES:
        kit.blob((0.70, 0.055 * side, 1.40), (0.02, 0.045, 0.028), BLACK, head)
    kit.limb((0.71, -0.03, 1.40), (0.71, 0.03, 1.40), 0.006, 0.006, BLACK, head)
    kit.limb((0.60, -0.09, 1.36), (0.55, -0.10, 1.24), 0.005, 0.005, PAPER, head)
    return kit.to_object("DogShades", dog, fs.paint_material())


# -- President Bigsby --
def _pres_sculpt(blob, limb):
    blob((0, 0, 0.92), (0.21, 0.25, 0.17))
    blob((0.06, 0, 1.10), (0.26, 0.28, 0.22))                  # comfortable belly
    blob((0, 0, 1.29), (0.21, 0.33, 0.14))                     # broad shoulders
    limb((0, 0, 1.38), (0, 0, 1.49), 0.075, 0.07)
    blob((0.01, 0, 1.60), (0.125, 0.115, 0.14))
    blob((0.075, 0, 1.495), (0.075, 0.095, 0.05))              # big square chin
    blob((0.13, 0, 1.585), (0.035, 0.028, 0.035))
    for side, _ in SIDES:
        blob((0, 0.118 * side, 1.59), (0.02, 0.016, 0.034))
    human_arms_legs(blob, limb, hand=lambda side: blob((0, 0.77 * side, SZ), (0.065, 0.07, 0.06)))


def _pres_paint(x, y, z):
    ay = abs(y)
    arm = smoothstep(0.26, 0.28, ay) * smoothstep(1.2, 1.24, z)
    rgba = NAVY
    shirt = smoothstep(0.04, 0.07, x) * (1 - smoothstep(0.04 + 0.1 * (z - 1.1), 0.06 + 0.1 * (z - 1.1), ay)) * band(1.12, 1.44, z)
    rgba = mix(rgba, SHIRT, shirt * (1 - arm))
    rgba = mix(rgba, TIE_RED, smoothstep(0.07, 0.10, x) * (1 - smoothstep(0.02, 0.032, ay)) * band(1.0, 1.42, z) * (1 - arm))
    rgba = mix(rgba, SHIRT, arm * band(0.62, 0.67, ay))
    rgba = mix(rgba, SKIN, arm * smoothstep(0.67, 0.69, ay))
    rgba = mix(rgba, SKIN, smoothstep(1.44, 1.46, z) * (1 - arm))
    return mix(rgba, BLACK, 1 - smoothstep(0.13, 0.15, z))


def _pres_props(kit):
    head = {"Head": 1.0}
    hair = (0.96, 0.95, 0.92, 1)
    kit.blob((0.0, 0, 1.71), (0.13, 0.125, 0.05), hair, head)                     # silver swoop
    kit.blob((0.09, 0.03, 1.72), (0.07, 0.10, 0.04), hair, head, rotation=(0, -20, 15))
    for side, _ in SIDES:
        kit.blob((-0.02, 0.11 * side, 1.64), (0.07, 0.03, 0.06), hair, head)
        kit.blob((0.115, 0.045 * side, 1.62), (0.012, 0.018, 0.02), INK, head)    # eyes
        kit.blob((0.12, 0.048 * side, 1.655), (0.012, 0.04, 0.012), hair, head)   # brows
    kit.blob((0.135, 0, 1.535), (0.01, 0.045, 0.008), (0.5, 0.15, 0.15, 1), head)   # grin
    kit.blob((0.215, 0.13, 1.33), (0.012, 0.025, 0.018), (0.1, 0.2, 0.7, 1), {"Chest": 1.0})   # flag pin
    kit.blob((0.218, 0.13, 1.33), (0.012, 0.012, 0.008), RED, {"Chest": 1.0})


def make_president():
    pres = build_person("President", _pres_sculpt, _pres_paint, _pres_props, jaw=(0.08, 0, 1.50))
    pres.scale = (1.05,) * 3
    return pres


def make_briefcase():
    """The launch briefcase: black leather, gold clasps, a big red handle-stripe."""
    s = fs.Set()
    s.box((0, 0, 0), (0.44, 0.14, 0.32), BLACK)
    s.box((0, 0, 0.165), (0.16, 0.04, 0.04), GOLD_RIM)
    for side in (-1, 1):
        s.box((0.14 * side, -0.075, 0.09), (0.05, 0.02, 0.04), GOLD_RIM)
    s.box((0, -0.075, -0.05), (0.40, 0.012, 0.04), RED)
    return s.build("Briefcase")


# -- Commander Honk, Canada goose --
def _honk_sculpt(blob, limb):
    blob((-0.02, 0, 0.92), (0.30, 0.27, 0.24))
    blob((0.05, 0, 1.12), (0.27, 0.27, 0.24))
    limb((0.04, 0, 1.25), (0.09, 0, 1.78), 0.09, 0.06)          # the long black neck
    blob((0.10, 0, 1.84), (0.12, 0.085, 0.085))
    blob((-0.30, 0, 0.98), (0.12, 0.12, 0.07))
    for side, _ in SIDES:
        limb((0, 0.22 * side, SZ - 0.18), (0, 0.48 * side, SZ - 0.18), 0.08, 0.07)
        limb((0, 0.48 * side, SZ - 0.18), (0, 0.70 * side, SZ - 0.18), 0.07, 0.05)
        blob((0, 0.80 * side, SZ - 0.18), (0.06, 0.13, 0.022))
        y = 0.11 * side
        limb((0, y, 0.75), (0, y, 0.12), 0.045, 0.04)
        blob((0.10, y, 0.05), (0.17, 0.12, 0.03))


def _honk_paint(x, y, z):
    ay = abs(y)
    rgba = mix(GOOSE_BODY, GOOSE_PALE, smoothstep(0.14, 0.22, x) * band(0.80, 1.22, z))
    rgba = mix(rgba, TRIM_WHITE, (1 - smoothstep(-0.28, -0.2, x)) * band(0.85, 1.0, z))
    rgba = mix(rgba, (0.30, 0.25, 0.20, 1), smoothstep(0.30, 0.34, ay) * band(1.05, 1.3, z))
    rgba = mix(rgba, BLACK, smoothstep(1.28, 1.32, z) * (1 - smoothstep(0.3, 0.32, ay)))
    return mix(rgba, BLACK, 1 - smoothstep(0.76, 0.79, z))


def _honk_props(kit):
    head, jaw = {"Head": 1.0}, {"Jaw": 1.0}
    kit.limb((0.18, 0, 1.85), (0.32, 0, 1.82), 0.045, 0.025, BLACK, head)
    kit.limb((0.18, 0, 1.82), (0.30, 0, 1.80), 0.03, 0.015, BLACK, jaw)
    for side, _ in SIDES:
        kit.blob((0.07, 0.07 * side, 1.81), (0.06, 0.03, 0.065), TRIM_WHITE, head)      # chinstrap
        kit.blob((0.05, 0.15 * side, SZ - 0.06), (0.10, 0.07, 0.03), GOLD_RIM, {"Chest": 1.0})   # epaulettes
    kit.blob((0.07, 0, 1.76), (0.05, 0.07, 0.03), TRIM_WHITE, head)
    kit.blob((0.16, 0.05, 1.87), (0.02, 0.025, 0.025), PAPER, head)                     # one eye...
    kit.blob((0.18, 0.05, 1.87), (0.01, 0.014, 0.015), INK, head)
    kit.blob((0.165, -0.05, 1.87), (0.015, 0.035, 0.035), BLACK, head)                 # ...and an eyepatch
    ring(kit, (0.10, 0, 1.87), 0.09, 0.07, 0.006, BLACK, head, 12, tilt=0.03)
    kit.blob((0.08, 0, 1.94), (0.13, 0.11, 0.035), COMMAND_GREEN, head)                 # peaked cap
    kit.blob((0.19, 0, 1.915), (0.08, 0.09, 0.01), BLACK, head)
    kit.blob((0.19, 0, 1.95), (0.012, 0.03, 0.025), GOLD_RIM, head)
    for side in (-1, 1):
        kit.blob((0.18, 0.03 * side, 1.30), (0.015, 0.012, 0.012), GOLD_RIM, {"Chest": 1.0})


def make_honk():
    honk = build_person("Honk", _honk_sculpt, _honk_paint, _honk_props, jaw=(0.18, 0, 1.83))
    honk.scale = (0.95,) * 3
    return honk


def honk_remote(honk):
    kit = tm.Parts()
    hand = {"Hand_R": 1.0}
    z = SZ - 0.18
    kit.blob((0.05, -0.80, z), (0.05, 0.03, 0.08), BLACK, hand)
    kit.blob((0.08, -0.80, z + 0.04), (0.02, 0.025, 0.025), RED, hand)
    return kit.to_object("Remote", honk, fs.paint_material())


# -- Officer Mapleton, moose border guard --
def _moose_sculpt(blob, limb):
    blob((0, 0, 0.92), (0.24, 0.28, 0.19))
    blob((0.05, 0, 1.12), (0.30, 0.31, 0.25))
    blob((0, 0, 1.31), (0.23, 0.36, 0.16))                     # big shoulders
    limb((0, 0, 1.36), (0.05, 0, 1.52), 0.11, 0.10)
    blob((0.04, 0, 1.62), (0.15, 0.13, 0.14))
    blob((0.20, 0, 1.58), (0.17, 0.10, 0.09))                  # long muzzle
    blob((0.33, 0, 1.55), (0.08, 0.10, 0.085))                 # droopy nose
    blob((0.12, 0, 1.43), (0.04, 0.03, 0.08))                  # dewlap
    human_arms_legs(blob, limb, arm_r=0.095, leg_r=0.11,
                    hand=lambda side: blob((0, 0.77 * side, SZ), (0.07, 0.075, 0.065)))


def _moose_paint(x, y, z):
    ay = abs(y)
    arm = smoothstep(0.27, 0.29, ay) * smoothstep(1.2, 1.24, z)
    rgba = mix(NAVY, SERGE, smoothstep(0.78, 0.80, z))
    rgba = mix(rgba, YELLOW, band(0.15, 0.78, z) * band(0.19, 0.23, ay) * (1 - arm))    # trouser stripe
    rgba = mix(rgba, MOOSE_DARK, arm * smoothstep(0.67, 0.69, ay))
    rgba = mix(rgba, MOOSE, smoothstep(1.42, 1.45, z) * (1 - arm))
    rgba = mix(rgba, MOOSE_DARK, smoothstep(0.32, 0.36, x) * smoothstep(1.45, 1.47, z))
    return mix(rgba, (0.25, 0.15, 0.08, 1), 1 - smoothstep(0.15, 0.17, z))           # brown boots


def _moose_props(kit):
    head = {"Head": 1.0}
    for side, _ in SIDES:
        kit.blob((0.22, 0.06 * side, 1.67), (0.022, 0.025, 0.025), INK, head)
        kit.blob((0.37, 0.045 * side, 1.56), (0.02, 0.018, 0.02), INK, head)              # nostrils
        kit.blob((-0.02, 0.14 * side, 1.72), (0.05, 0.03, 0.07), MOOSE, head, rotation=(40 * side, 0, 0))   # ears
        kit.limb((0.0, 0.10 * side, 1.80), (0.0, 0.24 * side, 1.84), 0.03, 0.025, ANTLER, head)
        kit.blob((0.0, 0.32 * side, 1.87), (0.10, 0.13, 0.025), ANTLER, head, rotation=(25 * side, 0, 0))   # palm
        for i in range(4):
            kit.limb((-0.06 + 0.04 * i, 0.36 * side, 1.89), (-0.08 + 0.055 * i, 0.42 * side, 1.99), 0.02, 0.008, ANTLER, head)
        kit.blob((0.215, 0.10 * side, 1.27), (0.01, 0.03, 0.035), YELLOW, {"Chest": 1.0})
    kit.blob((0.02, 0, 1.80), (0.26, 0.26, 0.012), TAN, head)                            # flat-brimmed hat
    kit.blob((0.02, 0, 1.86), (0.12, 0.12, 0.07), TAN, head)
    ring(kit, (0.02, 0, 1.815), 0.125, 0.125, 0.012, (0.3, 0.2, 0.1, 1), head)
    for z in (1.0, 1.12, 1.24):
        kit.blob((0.31, 0, z), (0.015, 0.02, 0.02), GOLD_RIM, {"Spine": 1.0})
    ring(kit, (0.03, 0, 0.98), 0.25, 0.29, 0.03, (0.3, 0.18, 0.08, 1), {"Hips": 1.0})


def make_moose():
    moose = build_person("Mapleton", _moose_sculpt, _moose_paint, _moose_props, jaw=(0.25, 0, 1.53))
    moose.scale = (1.12,) * 3
    return moose


# -- the goose squadron and the ducklings: bird rigs --
def make_geese(count):
    first = f2.make_bird("goose", 0.42, tail=0.35)
    kit = tm.Parts()
    head = {"Head": 1.0}
    for side, _ in SIDES:
        kit.blob((0.60, 0.075 * side, 1.30), (0.055, 0.02, 0.06), TRIM_WHITE, head)       # chinstrap
        kit.blob((0.69, 0.06 * side, 1.40), (0.025, 0.04, 0.03), (0.9, 0.25, 0.1, 1), head)   # flight goggles
    kit.limb((0.62, -0.08, 1.42), (0.62, 0.08, 1.42), 0.012, 0.012, BLACK, head)
    kit.to_object("GooseGoggles", first, fs.paint_material())
    flock = [first] + [fs.clone(first) for _ in range(count - 1)]
    rng = random.Random(4)
    for i, bird in enumerate(flock):
        bird.name = f"Goose{i + 1}"
        bird.scale = (rng.uniform(0.38, 0.46),) * 3
    return flock


def make_ducklings(count):
    first = f2.make_bird("duckling", 0.22, tail=0.2)
    flock = [first] + [fs.clone(first) for _ in range(count - 1)]
    for i, bird in enumerate(flock):
        bird.name = f"Duckling{i + 1}"
        bird.scale = ((0.22, 0.2, 0.24, 0.21)[i % 4],) * 3
    return flock


def make_dog(gear=True):
    dog = f2.make_dog()
    if gear:
        dog_gear(dog)
    return dog


# ================================================================ acting ==
def arm(pose, side, fwd=0.0, out=0.0, bend=0.0):
    down = 1.25 if side == "R" else -1.3
    pose["UpperArm_" + side] = (fwd, 0, down * (1 - out))
    pose["ForeArm_" + side] = (0, -bend if side == "L" else bend, 0)     # elbows bend forward (L: -yaw, R: +yaw)


def talk(shot_name, who, scale=1.0):
    """Mouth windows from this shot's VOICE lines for one speaker, so mouths match the script."""
    out = []
    for t, v, line in VOICE.get(shot_name, ("", []))[1]:
        if v == who:
            words = len(line.replace("*", "").split())
            out.append((t, t + 0.35 + 0.33 * words * scale))
    return out


_LIFE = [0]


def person(path=None, alive=True, **kw):
    """K.person with life in it: breathing, a slow sway, glances, nods while talking and hand gestures on
    each line. Every actor gets its own phase and tempo so nobody moves in unison. alive=False opts out."""
    inner = kw.pop("extra", None)
    if not alive or getattr(inner, "flying", False):
        return K.person(path, extra=inner, alive=False, **kw)
    _LIFE[0] += 1
    rng = random.Random(_LIFE[0] * 7919)
    ph, rate, side0 = rng.uniform(0, 2 * PI), rng.uniform(0.8, 1.2), rng.randint(0, 1)
    lines = kw.get("talk", ())

    def act(pose, t):
        if inner:
            pose = inner(pose, t) or pose
        add_turn(pose, "Chest", pitch=0.035 * math.sin(2.2 * rate * t + ph))                     # breathing
        add_turn(pose, "Spine", roll=0.03 * math.sin(0.55 * rate * t + ph))                       # weight shift
        add_turn(pose, "Head", yaw=0.16 * math.sin(0.27 * rate * t + 2 * ph) ** 3, pitch=0.04 * math.sin(0.6 * t + ph))
        speak = max([pulse(t, a, b, 0.3) for a, b in lines] or [0.0])
        if speak:
            add_turn(pose, "Head", pitch=0.09 * speak * math.sin(4.7 * rate * t + ph))          # nods on the beat
            add_turn(pose, "Chest", yaw=0.08 * speak * math.sin(1.1 * t + ph))
            beat = int((t + ph) / 1.9) + side0
            for side in ("R", "L"):
                g = speak * (0.65 if (beat + (side == "L")) % 2 else 0.2) * (0.6 + 0.4 * math.sin(2.4 * t + ph))
                ua, fa = pose.get("UpperArm_" + side, (0, 0, 0)), pose.get("ForeArm_" + side, (0, 0, 0))
                s = 1 if side == "L" else -1
                pose["UpperArm_" + side] = (ua[0] + 0.75 * g, ua[1], ua[2] * (1 - 0.3 * g))
                pose["ForeArm_" + side] = (fa[0], fa[1] - s * 1.1 * g, fa[2])         # bend forward, never back
        return pose

    return K.person(path, extra=act, alive=False, **kw)       # this wrapper already adds the life layer


def flying(at, heading, flap=3.2, extra=None):
    """A person-rig bird (Baldwin, Honk) in flight: wings beat, legs trail."""
    def act(pose, t):
        beat = math.sin(2 * math.pi * flap * t)
        for side in ("L", "R"):
            s = 1 if side == "L" else -1
            pose["UpperArm_" + side] = (0, 0, s * 0.55 * beat)
            pose["ForeArm_" + side] = (0, 0, s * 0.25 * beat)
        for side in ("L", "R"):
            pose["Thigh_" + side] = (1.2, 0, 0)
            pose["Shin_" + side] = (-0.4, 0, 0)
        add_turn(pose, "Spine", pitch=0.5)
        pose["at"] = V(at(t))
        pose["heading"] = heading(t) if callable(heading) else heading
        return (extra(pose, t) or pose) if extra else pose
    act.flying = True
    return act


def aim(a, b):
    return math.atan2(b[1] - a[1], b[0] - a[0])


def clear(name, path, solids, start, end, radius=0.3):
    K.check_clear(name, path, solids, start, end, radius)


def day_light(strength=1.0):
    return fs.add_lighting((0.48, 0.68, 0.96, 1), strength, (0.35, 0.45, -0.8), 4.0, (1.0, 0.97, 0.9))


def text(body, at, size, colour=INK, rot=(HALF, 0, 0), glow=False):
    mat = fs.glow_material("T_" + body[:8], colour, 2.0) if glow else fs.flat_material("T_" + body[:8], colour)
    return fs.add_text(body, at, size, mat, rotation=rot)


# ================================================================== sets ==
def make_car():
    """The Secret Service convertible, facing +X, origin on the road under its middle."""
    s = fs.Set()
    s.box((0, 0, 0.62), (4.6, 1.9, 0.5), SUIT_BLACK, taper=(1.0, 0.96))
    s.box((1.55, 0, 0.92), (1.5, 1.8, 0.14), SUIT_BLACK, taper=(0.95, 0.9))    # hood
    s.box((-1.75, 0, 0.92), (1.1, 1.8, 0.14), SUIT_BLACK)                     # trunk
    s.box((0.78, 0, 1.15), (0.06, 1.7, 0.42), GLASS, taper=(1.0, 0.95))       # windscreen
    s.box((-0.15, 0, 0.78), (1.4, 1.7, 0.12), (0.45, 0.10, 0.10, 1))          # red leather seats
    s.box((-0.85, 0, 1.0), (0.14, 1.7, 0.5), (0.45, 0.10, 0.10, 1))
    s.box((2.32, 0, 0.62), (0.06, 1.6, 0.25), STEEL)                          # grille
    for side in (-1, 1):
        s.ball((2.3, 0.65 * side, 0.75), (0.05, 0.14, 0.1), PAPER)
        s.stick((2.2, 0.75 * side, 0.98), (2.2, 0.75 * side, 1.35), 0.01, 0.01, STEEL)   # little flag poles
        s.box((2.2, 0.75 * side + 0.14 * side, 1.28), (0.02, 0.26, 0.15), RED if side > 0 else NAVY)
        for x in (1.45, -1.45):
            s.stick((x, 0.85 * side, 0.36), (x, 1.02 * side, 0.36), 0.36, 0.36, BLACK)
            s.stick((x, 1.0 * side, 0.36), (x, 1.04 * side, 0.36), 0.18, 0.18, STEEL)
    return s.build("Car")


CAR_SEATS = {"driver": (0.05, 0.45, 0.42), "shotgun": (0.05, -0.45, 0.42), "back": (-1.25, 0.0, 0.5)}


def make_missile():
    """A cartoon nuke: white tube, red stripes and nose, four fins, NUKE down the side. Points along +X."""
    s = fs.Set()
    s.stick((-1.6, 0, 0), (1.3, 0, 0), 0.32, 0.32, TRIM_WHITE)
    s.stick((1.3, 0, 0), (2.2, 0, 0), 0.32, 0.02, RED)
    for x in (-1.0, 0.9):
        s.stick((x, 0, 0), (x + 0.18, 0, 0), 0.33, 0.33, RED)
    for a in range(4):
        ang = a * HALF
        s.box((-1.4, 0.45 * math.cos(ang), 0.45 * math.sin(ang)), (0.7, 0.04 if a % 2 == 0 else 0.5, 0.5 if a % 2 == 0 else 0.04), RED)
    s.stick((-1.6, 0, 0), (-1.8, 0, 0), 0.24, 0.3, STEEL_DARK)
    obj = s.build("Missile")
    word = fs.add_text("NUKE", (0.1, -0.33, 0.0), 0.32, fs.flat_material("NukeInk", INK), rotation=(HALF, 0, 0), parent=obj)
    return obj


STEEL, STEEL_DARK = K.STEEL, K.STEEL_DARK


def add_pine(s, x, y, h=6.0, snowy=False):
    K.add_tree(s, x, y, h, snowy=snowy)


SHUTTER, WINDOW_BLUE, PATH_GRAVEL, HEDGE = (0.20, 0.30, 0.26, 1), (0.20, 0.30, 0.44, 1), (0.82, 0.78, 0.68, 1), (0.12, 0.36, 0.12, 1)


def window(s, x, y, z, w=1.3, h=2.2, facing=-1):
    """A sash window on a wall facing -Y at depth y: frame, glass, glazing bars, shutters, a cap."""
    d = facing
    s.box((x, y + 0.06 * d, z), (w + 0.3, 0.12, h + 0.3), TRIM_WHITE)
    s.box((x, y + 0.13 * d, z), (w, 0.05, h), WINDOW_BLUE)
    s.box((x, y + 0.16 * d, z), (w, 0.03, 0.07), TRIM_WHITE)
    s.box((x, y + 0.16 * d, z), (0.07, 0.03, h), TRIM_WHITE)
    for e in (-1, 1):
        s.box((x + e * (w / 2 + 0.42), y + 0.1 * d, z), (0.48, 0.08, h + 0.1), SHUTTER)
    s.box((x, y + 0.2 * d, z + h / 2 + 0.3), (w + 0.7, 0.3, 0.2), TRIM_WHITE)


def balustrade(s, x0, x1, y, z, step=0.55):
    s.box(((x0 + x1) / 2, y, z + 0.85), (abs(x1 - x0), 0.35, 0.14), TRIM_WHITE)
    s.box(((x0 + x1) / 2, y, z + 0.05), (abs(x1 - x0), 0.35, 0.1), TRIM_WHITE)
    n = int(abs(x1 - x0) / step)
    for k in range(n + 1):
        x = x0 + (x1 - x0) * k / max(n, 1)
        s.stick((x, y, z + 0.1), (x, y, z + 0.78), 0.07, 0.05, TRIM_WHITE)


def mansion(s):
    """The Big White House: centre block with two wings, shuttered windows, a roof balustrade, chimneys,
    a flag, pedimented wing entrances and the round South-Portico-style CYLINDER: tall columns on a curve,
    a balcony half way up, a balustrade on top. Steps, gravel path, fountain, hedges."""
    W, T = WHITE_STONE, TRIM_WHITE
    s.box((0, 41, 6.0), (30, 14, 12), W)                                   # centre block, front face y=34
    s.box((0, 41, 12.25), (30.8, 14.8, 0.5), T)                            # cornice
    s.box((0, 41, 0.4), (31, 15, 0.8), (0.86, 0.85, 0.81, 1))               # plinth
    s.box((0, 34.0, 6.0), (30.2, 0.2, 0.25), T)                            # string course
    balustrade(s, -15, 15, 33.9, 12.5)
    for x in (-15, 15):
        s.box((x, 41, 6.0), (0.6, 14.2, 12), T)                            # corner quoins
    for side in (-1, 1):
        cx = side * 26
        s.box((cx, 42, 4.5), (22, 10, 9), W)                               # wing, front face y=37
        s.box((cx, 42, 9.25), (22.6, 10.6, 0.5), T)
        s.box((cx, 42, 0.35), (22.4, 10.4, 0.7), (0.86, 0.85, 0.81, 1))
        balustrade(s, cx - 11, cx + 11, 36.9, 9.5)
        for k in range(6):
            x = cx - 9.0 + 3.6 * k
            if abs(x - cx) > 2.5:
                for z in (2.6, 6.6):
                    window(s, x, 37.0, z)
        for dx in (-1.8, -0.6, 0.6, 1.8):                                    # wing entrance: columns + pediment
            s.stick((cx + dx, 36.2, 0.7), (cx + dx, 36.2, 6.4), 0.2, 0.17, T)
        s.box((cx, 36.2, 6.65), (4.6, 1.6, 0.5), T)
        s.box((cx, 36.2, 7.6), (4.8, 1.6, 1.4), W, taper=(1.0, 0.04))
        s.box((cx, 36.92, 2.0), (1.4, 0.1, 2.6), (0.25, 0.15, 0.08, 1))
        s.box((side * 8.5, 43, 14.0), (1.3, 2.6, 3.6), (0.82, 0.78, 0.72, 1))   # chimneys
        s.box((side * 8.5, 43, 15.9), (1.6, 2.9, 0.3), T)
    for k in range(8):                                                       # centre-block windows
        x = -13.1 + 3.75 * k
        if abs(x) > 7.2:
            for z in (3.4, 8.2):
                window(s, x, 34.0, z)
    # the cylinder: South-Portico style
    C, R = V((0, 34.0, 0)), 6.0
    s.stick(C, C + V((0, 0, 0.6)), R + 1.4, R + 1.4, (0.86, 0.85, 0.81, 1))       # round stepped base
    s.stick(C + V((0, 0, 0.6)), C + V((0, 0, 1.0)), R + 0.7, R + 0.7, T)
    s.stick(C, C + V((0, 0, 10.6)), 3.6, 3.6, W)                                 # the bowed wall behind
    for k in range(7):
        a = PI + PI * (k + 0.5) / 7
        p = C + V((3.62 * math.cos(a), 3.62 * math.sin(a), 0))
        s.box((p.x, p.y, 3.2 if k != 3 else 2.0), (1.0, 0.1, 2.0 if k != 3 else 3.2), WINDOW_BLUE if k != 3 else (0.25, 0.15, 0.08, 1), a + HALF)
        s.box((p.x, p.y, 7.8), (1.0, 0.1, 1.8), WINDOW_BLUE, a + HALF)
    for k in range(9):                                                              # tall columns on the curve
        a = PI + PI * (k + 0.5) / 9
        p = C + V((R * math.cos(a), R * math.sin(a), 0))
        s.box((p.x, p.y, 1.15), (0.85, 0.85, 0.3), T, a)
        s.stick((p.x, p.y, 1.3), (p.x, p.y, 10.2), 0.36, 0.29, T)
        s.box((p.x, p.y, 10.3), (0.8, 0.8, 0.25), T, a)
    s.stick(C + V((0, 0, 10.4)), C + V((0, 0, 11.6)), R + 0.5, R + 0.5, W)         # curved entablature / roof
    s.stick(C + V((0, 0, 11.6)), C + V((0, 0, 11.75)), R + 0.6, R + 0.6, T)
    s.stick(C + V((0, 0, 5.4)), C + V((0, 0, 5.7)), R - 0.3, R - 0.3, T)          # the balcony floor
    for ring_z, rr in ((5.7, R - 0.45), (11.75, R + 0.3)):                           # balcony + roof balustrades
        prev = None
        for k in range(37):
            a = PI + PI * k / 36
            p = C + V((rr * math.cos(a), rr * math.sin(a), ring_z))
            s.stick(p, p + V((0, 0, 0.75)), 0.06, 0.045, T)
            if prev is not None:
                s.stick(prev + V((0, 0, 0.8)), p + V((0, 0, 0.8)), 0.08, 0.08, T)
            prev = p
    for k in range(4):                                                              # curved steps down to the lawn
        s.box((0, 27.0 - 0.45 * k, 0.5 - 0.15 * k), (6.0 + 0.6 * k, 0.5, 0.15), T)
    # flag on the roof
    s.stick((0, 41, 12.5), (0, 41, 19.5), 0.07, 0.05, STEEL)
    for k in range(7):
        s.box((0, 42.25, 19.1 - 0.2 * k), (0.03, 2.5, 0.2), RED if k % 2 == 0 else PAPER)
    s.box((0, 41.55, 18.85), (0.04, 1.1, 0.8), NAVY)
    # gravel path, fountain, hedges, topiary
    s.box((0, 23.6, 0.02), (4.0, 6.0, 0.04), PATH_GRAVEL)
    s.stick((0, 18, 0.0), (0, 18, 0.04), 4.6, 4.6, PATH_GRAVEL)
    s.box((0, 13.6, 0.02), (4.0, 1.6, 0.04), PATH_GRAVEL)
    s.stick((0, 18, 0), (0, 18, 0.6), 3.0, 3.0, T)                                 # fountain basin
    s.stick((0, 18, 0.58), (0, 18, 0.62), 2.75, 2.75, (0.35, 0.62, 0.85, 1))
    s.stick((0, 18, 0.6), (0, 18, 1.9), 0.35, 0.25, T)
    s.stick((0, 18, 1.9), (0, 18, 2.15), 0.9, 1.25, T)
    s.stick((0, 18, 2.14), (0, 18, 2.17), 1.1, 1.1, (0.35, 0.62, 0.85, 1))
    s.stick((0, 18, 2.15), (0, 18, 2.9), 0.12, 0.05, (0.75, 0.88, 1.0, 1))            # the spout
    for e in (-1, 1):
        s.box((e * 3.0, 24.0, 0.45), (0.8, 5.0, 0.9), HEDGE)                            # hedges along the path
        s.box((e * 10.5, 31.6, 0.55), (7.0, 1.0, 1.1), HEDGE)                           # hedges along the house
        s.box((e * 24.0, 35.6, 0.55), (16.0, 1.0, 1.1), HEDGE)
        for x in (5.5, 15.0):
            s.ball((e * x, 30.6, 0.9), (0.7, 0.7, 0.9), HEDGE)                            # topiary balls
            s.ball((e * x, 30.6, 2.0), (0.45, 0.45, 0.5), HEDGE)
        for k in range(5):
            s.ball((e * (8 + 2.2 * k), 16.5 + (k % 2), 0.4), (0.5, 0.5, 0.35), (0.85, 0.25, 0.35, 1) if k % 2 else (0.95, 0.85, 0.3, 1))
    return [(-37.5, 37.5, 33.5, 48), (-7.5, 7.5, 26.4, 34), (-3.1, 3.1, 14.9, 21.1), (-3.5, -2.5, 21.4, 26.6), (2.5, 3.5, 21.4, 26.6)]


def lawn_set(stage=True):
    """The President's lawn: a white mansion with columns, a speech stage, flags, trees, a crowd area, a drive."""
    s = fs.Set()
    fs.add_ground(s, LAWN)
    solids = mansion(s)
    for x in range(-40, 41, 8):
        add_pine(s, x, 52 + (x % 3), 9.0)
    for x, y in ((-26, 20), (-30, 6), (26, 20), (30, 6), (-34, -12), (34, -12)):
        s.ball((x, y, 4.0), (3.2, 3.2, 3.4), (0.16, 0.42, 0.14, 1))
        s.stick((x, y, 0), (x, y, 3.0), 0.3, 0.25, WOOD)
    s.box((0, -20, 0.02), (140, 7, 0.04), ROAD)                            # the drive
    solids += [(-26.5, -25.5, 19.5, 20.5), (25.5, 26.5, 19.5, 20.5)]
    if stage:
        s.box((0, 10, 0.45), (10, 6, 0.9), NAVY)
        s.box((0, 6.9, 0.2), (3, 0.6, 0.4), NAVY)                         # step
        s.box((0, 13.1, 2.6), (10, 0.2, 3.4), (0.10, 0.16, 0.42, 1))        # backdrop
        s.box((0, 13.0, 4.0), (10, 0.1, 0.25), RED)
        s.box((0, 8.2, 1.5), (0.9, 0.6, 1.2), (0.40, 0.25, 0.12, 1), taper=(0.85, 1.0))   # podium
        s.ball((0, 7.88, 1.6), (0.24, 0.02, 0.24), K.GOLD)
        s.stick((0, 8.1, 2.1), (0, 7.85, 2.4), 0.012, 0.012, BLACK)         # microphone
        s.ball((0, 7.84, 2.43), (0.04, 0.04, 0.05), BLACK)
        for x in (-4.6, 4.6):
            s.stick((x, 12.3, 0.9), (x, 12.3, 5.4), 0.04, 0.04, K.GOLD)
            s.box((x + 0.55, 12.3, 4.9), (1.1, 0.03, 0.7), (0.12, 0.2, 0.6, 1))
            for k in range(3):
                s.box((x + 0.55, 12.28, 4.68 + 0.22 * k), (1.1, 0.02, 0.08), RED)
        solids.append((-5, 5, 7, 13))
    s.build("Lawn")
    if stage:
        text("PRESIDENT BIGSBY", (0, 12.95, 3.3), 0.6, PAPER)
    text("THE BIG WHITE HOUSE", (0, 27.3, 11.0), 0.62, INK)
    day_light()
    return solids


def office_set():
    """Secret Service field office: navy carpet, desk, big screen, flags, a door on the right wall."""
    s = fs.Set()
    s.box((0, 3, -0.05), (14, 12, 0.1), (0.12, 0.15, 0.30, 1))
    s.box((0, 8.1, 2.0), (12, 0.2, 4.0), (0.80, 0.78, 0.72, 1))
    s.box((-6.1, 3, 2.0), (0.2, 10, 4.0), (0.80, 0.78, 0.72, 1))
    s.box((6.1, 5.3, 2.0), (0.2, 5.6, 4.0), (0.80, 0.78, 0.72, 1))        # right wall, door gap y 1.0..2.5
    s.box((6.1, -1.0, 2.0), (0.2, 4.0, 4.0), (0.80, 0.78, 0.72, 1))
    s.box((6.1, 1.75, 3.3), (0.2, 1.5, 1.4), (0.80, 0.78, 0.72, 1))
    s.box((0, 3, 4.05), (12.4, 12, 0.1), (0.9, 0.9, 0.88, 1))
    s.box((0, 4.5, 0.4), (2.6, 1.1, 0.8), WOOD)                           # desk
    s.box((0, 4.5, 0.82), (2.7, 1.2, 0.05), (0.30, 0.18, 0.09, 1))
    s.box((-0.8, 4.6, 0.95), (0.4, 0.3, 0.2), BLACK)                      # phone
    s.box((0.6, 4.4, 0.9), (0.5, 0.35, 0.1), K.GOLD)                     # nameplate
    for x in (-4.2, 4.2):
        s.stick((x, 7.6, 0), (x, 7.6, 2.8), 0.03, 0.03, K.GOLD)
        s.box((x + 0.5, 7.6, 2.3), (1.0, 0.03, 0.7), NAVY)
        for k in range(3):
            s.box((x + 0.5, 7.58, 2.08 + 0.22 * k), (1.0, 0.02, 0.08), RED)
    s.box((-5.6, 6.0, 1.0), (0.8, 1.2, 2.0), STEEL)                       # filing cabinet
    s.box((-5.9, 2.0, 2.2), (0.05, 2.4, 1.4), (0.6, 0.8, 0.95, 1))        # window
    for z in (1.5, 2.9):
        s.box((-5.96, 2.0, z), (0.06, 2.6, 0.08), TRIM_WHITE)
    s.box((-5.96, 2.0, 2.2), (0.06, 0.08, 1.5), TRIM_WHITE)
    s.box((-7.5, 2.0, 1.5), (0.05, 6, 4), (0.5, 0.72, 0.95, 1))            # sky outside
    s.box((-7.4, 2.6, 1.2), (0.05, 1.6, 0.9), WHITE_STONE)                 # the White House, far off
    s.box((-7.38, 2.6, 1.75), (0.05, 0.9, 0.3), WHITE_STONE, taper=(1.0, 0.1))
    s.box((-7.45, 2.0, 0.4), (0.05, 6, 0.8), LAWN)
    rng = random.Random(21)
    for sx in (-5.75,):                                                       # bookshelves on the left wall
        for k, y0 in enumerate((-1.4, 0.0)):
            s.box((sx, y0, 1.3), (0.5, 1.3, 2.6), WOOD)
            for shelf in range(5):
                z = 0.25 + 0.5 * shelf
                s.box((sx + 0.02, y0, z), (0.46, 1.24, 0.04), (0.3, 0.18, 0.08, 1))
                y = y0 - 0.56
                while y < y0 + 0.55:
                    w = rng.uniform(0.05, 0.1)
                    s.box((sx + 0.05, y + w / 2, z + 0.2), (0.3, w, rng.uniform(0.28, 0.4)),
                          rng.choice([RED, NAVY, (0.2, 0.45, 0.25, 1), (0.6, 0.5, 0.3, 1), (0.85, 0.8, 0.7, 1)]))
                    y += w + 0.01
    s.ball((0, 3.4, 0.01), (3.4, 2.4, 0.02), (0.55, 0.12, 0.12, 1))           # oval rug
    s.ball((0, 3.4, 0.015), (2.8, 1.9, 0.02), (0.75, 0.62, 0.32, 1))
    s.ball((0, 3.4, 0.02), (2.5, 1.6, 0.02), (0.55, 0.12, 0.12, 1))
    s.box((-0.4, 6.25, 0.3), (0.7, 0.6, 0.6), (0.15, 0.1, 0.08, 1))           # desk chair, pushed back
    s.box((-0.4, 6.6, 1.0), (0.7, 0.12, 1.0), (0.15, 0.1, 0.08, 1))
    s.stick((-0.9, 4.75, 0.85), (-0.9, 4.75, 1.3), 0.02, 0.02, K.GOLD)        # desk lamp
    s.stick((-0.9, 4.75, 1.3), (-0.75, 4.6, 1.42), 0.12, 0.05, (0.15, 0.4, 0.2, 1))
    s.box((-0.2, 4.4, 0.86), (0.4, 0.3, 0.03), PAPER, 0.2)                    # papers
    s.box((-0.15, 4.45, 0.88), (0.4, 0.3, 0.03), PAPER, -0.15)
    s.stick((0.95, 4.7, 0.85), (0.95, 4.7, 0.98), 0.05, 0.05, RED)            # mug
    s.box((1.05, 4.2, 0.9), (0.4, 0.3, 0.1), STEEL)                           # in-tray
    s.stick((-1.15, 4.3, 0.85), (-1.15, 4.3, 1.15), 0.008, 0.008, K.GOLD)     # desk flag
    s.box((-1.05, 4.3, 1.1), (0.2, 0.01, 0.12), NAVY)
    s.stick((5.4, 6.8, 0), (5.4, 6.8, 0.5), 0.25, 0.3, (0.6, 0.3, 0.15, 1))  # potted plant
    for k in range(7):
        a = 2 * PI * k / 7
        s.box((5.4 + 0.25 * math.cos(a), 6.8 + 0.25 * math.sin(a), 0.95), (0.6, 0.18, 0.04), (0.15, 0.5, 0.18, 1), a, taper=(0.3, 1.0))
    s.stick((3.0, 8.0, 3.3), (3.0, 7.95, 3.3), 0.32, 0.32, PAPER)             # wall clock
    s.stick((3.0, 7.94, 3.3), (3.15, 7.94, 3.42), 0.015, 0.015, INK)
    for x, z in ((-4.6, 1.2), (4.6, 1.2), (-2.9, 3.4)):                       # framed pictures
        s.box((x, 8.0, z), (0.9, 0.06, 0.7), K.GOLD)
        s.box((x, 7.96, z), (0.75, 0.04, 0.55), (0.35, 0.55, 0.75, 1))
    for x in (-3, 0, 3):                                                       # ceiling lights
        s.box((x, 3.0, 3.96), (1.4, 0.4, 0.06), PAPER)
    s.build("Office")
    f1.glow_set(lambda g: g.box((0, 7.95, 2.4), (4.6, 0.08, 2.3), (0.05, 0.12, 0.35, 1)), "Screen", (0.08, 0.2, 0.55, 1), 1.2)
    text("DUCK CONSERVATORY", (0, 7.88, 3.1), 0.32, PAPER, glow=True)
    text("THREAT LEVEL: HONK", (0, 7.88, 2.5), 0.38, (1.0, 0.25, 0.2, 1), glow=True)
    text("TARGET: TUESDAY", (0, 7.88, 1.85), 0.26, YELLOW, glow=True)
    fs.add_lighting((0.5, 0.55, 0.7, 1), 0.5, (0.3, 0.6, -0.7), 1.0)
    f1.add_lamp((0, 2.5, 3.8), 220, (1.0, 0.92, 0.8))
    f1.add_lamp((-3, 5.5, 3.8), 120, (1.0, 0.92, 0.8))
    f1.add_lamp((3, 0, 3.8), 120, (1.0, 0.92, 0.8))
    return [(-1.3, 1.3, 3.9, 5.1), (-6.2, -5.2, 5.4, 6.6)]


def conservatory_set():
    """The Duck Conservatory: a glass-ribbed dome over a pond with reeds, palms and a sign."""
    s = fs.Set()
    fs.add_ground(s, LAWN)
    R = 9.0
    s.ball((0, 0, 0.02), (6.5, 5.0, 0.06), (0.2, 0.5, 0.75, 1))            # pond
    s.ball((0, 0, 0.0), (6.9, 5.4, 0.08), (0.75, 0.70, 0.6, 1))
    for i in range(14):
        a = 2 * PI * i / 14
        prev = None
        for k in range(9):
            e = HALF * k / 8
            p = (R * math.cos(e) * math.cos(a), R * math.cos(e) * math.sin(a), R * math.sin(e))
            if prev:
                s.stick(prev, p, 0.07, 0.07, TRIM_WHITE)
            prev = p
    for k in (1, 3, 5):
        e = HALF * k / 8
        prev = None
        for i in range(29):
            a = 2 * PI * i / 28
            p = (R * math.cos(e) * math.cos(a), R * math.cos(e) * math.sin(a), R * math.sin(e))
            if prev:
                s.stick(prev, p, 0.06, 0.06, TRIM_WHITE)
            prev = p
    for k in (2, 4, 6, 7):                                                     # extra glazing bars
        e = HALF * k / 8
        prev = None
        for i in range(29):
            a = 2 * PI * i / 28
            p = (R * math.cos(e) * math.cos(a), R * math.cos(e) * math.sin(a), R * math.sin(e))
            if prev:
                s.stick(prev, p, 0.035, 0.035, (0.85, 0.9, 0.9, 1))
            prev = p
    for i in range(28):
        a = 2 * PI * (i + 0.5) / 28
        prev = None
        for k in range(9):
            e = HALF * k / 8 * 0.95
            p = (R * math.cos(e) * math.cos(a), R * math.cos(e) * math.sin(a), R * math.sin(e))
            if prev:
                s.stick(prev, p, 0.03, 0.03, (0.85, 0.9, 0.9, 1))
            prev = p
    s.stick((0, 0, R - 0.05), (0, 0, R + 0.6), 0.9, 0.2, TRIM_WHITE)           # lantern on top
    rng = random.Random(8)
    for _ in range(14):                                                          # lily pads
        a, r = rng.uniform(0, 2 * PI), rng.uniform(0.4, 0.92)
        s.ball((6.0 * r * math.cos(a), 4.5 * r * math.sin(a), 0.07), (0.35, 0.35, 0.02), (0.2, 0.55, 0.2, 1))
    for k in range(34):                                                          # rocks round the pond
        a = 2 * PI * k / 34
        s.ball((7.1 * math.cos(a), 5.6 * math.sin(a), 0.1), (rng.uniform(0.25, 0.45), rng.uniform(0.25, 0.4), 0.22), (0.55, 0.55, 0.52, 1))
    s.box((0, -4.8, 0.45), (1.4, 3.2, 0.12), WOOD)                               # little bridge
    for x in (-0.65, 0.65):
        s.box((x, -4.8, 0.85), (0.06, 3.2, 0.06), WOOD)
        for y in (-6.2, -4.8, -3.4):
            s.stick((x, y, 0.45), (x, y, 0.85), 0.04, 0.04, WOOD)
    for x, y, h in ((-7.6, -3.5, 0.0), (7.4, -3.0, 0.0), (-6.0, 5.6, 0.0)):        # benches
        s.box((x, y, 0.45), (1.6, 0.5, 0.08), WOOD, 0.4 if x > 0 else -0.4)
        s.box((x, y, 0.2), (1.4, 0.4, 0.4), STEEL, 0.4 if x > 0 else -0.4)
    for k in range(22):                                                          # flower beds by the wall
        a = 2 * PI * k / 22
        s.ball((8.2 * math.cos(a), 8.2 * math.sin(a), 0.3), (0.5, 0.5, 0.35), (0.15, 0.45, 0.15, 1))
        s.ball((8.2 * math.cos(a), 8.2 * math.sin(a), 0.62), (0.18, 0.18, 0.12), (RED, YELLOW, (0.95, 0.5, 0.8, 1), PAPER)[k % 4])
    for x in (-5.0, 5.0):                                                        # lamp posts by the sign
        s.stick((x, -11.5, 0), (x, -11.5, 3.0), 0.06, 0.05, BLACK)
        s.ball((x, -11.5, 3.1), (0.18, 0.18, 0.25), (1.0, 0.95, 0.75, 1))
    s.stick((-3.6, -6.8, 0), (-3.6, -6.8, 1.2), 0.04, 0.04, WOOD)                 # little info sign
    s.box((-3.6, -6.8, 1.25), (0.8, 0.05, 0.5), (0.2, 0.45, 0.25, 1), 0.3)
    for x, y in ((-7.2, 2.5), (6.8, 3.0), (-3.5, 6.2), (4.0, -6.4)):
        s.stick((x, y, 0), (x + 0.3, y, 4.2), 0.18, 0.12, WOOD)                # palms
        for j in range(6):
            a = 2 * PI * j / 6
            s.box((x + 0.3 + 0.9 * math.cos(a), y + 0.9 * math.sin(a), 4.0), (1.9, 0.45, 0.08), (0.15, 0.5, 0.15, 1), a, taper=(0.4, 1.0))
    rng = random.Random(3)
    for _ in range(40):
        a = rng.uniform(0, 2 * PI)
        x, y = 6.7 * math.cos(a), 5.2 * math.sin(a)
        s.stick((x, y, 0), (x + rng.uniform(-0.1, 0.1), y, rng.uniform(0.6, 1.2)), 0.03, 0.02, (0.3, 0.55, 0.2, 1))
    s.box((0, -11, 1.2), (5, 0.2, 1.4), (0.2, 0.45, 0.25, 1))
    s.stick((-2.2, -11, 0), (-2.2, -11, 1.9), 0.06, 0.06, WOOD)
    s.stick((2.2, -11, 0), (2.2, -11, 1.9), 0.06, 0.06, WOOD)
    for x in range(-40, 41, 10):
        add_pine(s, x, 30 + (x % 4), 8.0)
    s.build("Conservatory")
    text("DUCK CONSERVATORY", (0, -11.12, 1.35), 0.42, PAPER)
    text("NO GEESE", (-3.6, -6.85, 1.2), 0.14, PAPER, rot=(HALF, 0, 0.3))
    day_light()
    return R


def road_set(snowy=False, border=False):
    """A two-lane road along X through pines, guard rails, signs and far mountains; border=True adds a border post at x=0."""
    s = fs.Set()
    fs.add_ground(s, K.SNOW if snowy else (0.30, 0.48, 0.22, 1))
    s.box((0, 0, 0.02), (400, 8, 0.04), ROAD)
    for x in range(-200, 200, 6):
        s.box((x, 0, 0.045), (3, 0.15, 0.01), PAPER)
    for y in (-3.85, 3.85):
        s.box((0, y, 0.046), (400, 0.12, 0.01), PAPER)                          # edge lines
        s.box((0, 1.15 * y, 0.02), (400, 0.9, 0.03), (0.42, 0.40, 0.36, 1))     # gravel shoulder
    for x in range(-200, 200, 4):
        if border and -14 < x < 26:
            continue
        for y in (-5.0, 5.0):
            s.stick((x, y, 0), (x, y, 0.75), 0.06, 0.06, STEEL_DARK)            # guard rail posts
    for y in (-5.0, 5.0):
        for x0, x1 in (((-200, -14), (26, 200)) if border else ((-200, 200),)):
            s.box(((x0 + x1) / 2, y, 0.62), (x1 - x0, 0.06, 0.22), STEEL)
    for x in range(-180, 200, 45):                                              # green signs on posts
        if border and -30 < x < 40:
            continue
        s.stick((x, -6.2, 0), (x, -6.2, 2.6), 0.06, 0.06, STEEL)
        s.box((x, -6.2, 2.9), (0.08, 1.6, 0.8), (0.1, 0.45, 0.2, 1))
        s.box((x - 0.05, -6.2, 2.9), (0.02, 1.4, 0.06), PAPER)
    mrng = random.Random(31)
    for k in range(18):                                                        # far mountains with snow caps
        x, y = -180 + 22 * k + mrng.uniform(-8, 8), mrng.choice((-1, 1)) * mrng.uniform(110, 170)
        h, r = mrng.uniform(35, 70), mrng.uniform(40, 70)
        s.stick((x, y, 0), (x, y, h), r, 0.5, (0.36, 0.40, 0.46, 1))
        s.stick((x, y, h * 0.72), (x, y, h + 0.4), r * 0.29, 0.5, PAPER)
    rng = random.Random(7 if border else 9)
    for _ in range(170):
        x = rng.uniform(-120, 160)
        y = rng.choice((-1, 1)) * rng.uniform(14, 45)
        add_pine(s, x, y, rng.uniform(5, 11), snowy)
    solids = []
    if border:
        s.box((4.5, -7.0, 1.4), (2.6, 2.4, 2.8), TRIM_WHITE)                  # booth
        s.box((4.5, -7.0, 2.95), (3.2, 3.0, 0.3), SERGE)
        s.box((4.5, -5.78, 1.7), (1.6, 0.05, 1.0), GLASS)
        s.box((2.0, -4.6, 0.5), (0.3, 0.3, 1.0), (0.9, 0.9, 0.2, 1))          # barrier post
        for y in (-6, 6):
            s.stick((-1.0, y, 0), (-1.0, y, 6.2), 0.15, 0.15, STEEL)            # sign gantry
        s.box((-1.0, 0, 6.2), (0.3, 12.4, 0.3), STEEL)
        s.box((-1.15, 0, 5.2), (0.1, 7.0, 1.6), SERGE)
        s.box((-1.15, 0, 5.2), (0.12, 2.0, 1.6), TRIM_WHITE)
        s.box((-1.17, 0, 5.2), (0.1, 0.6, 0.6), SERGE, 0.785)                  # a leaf-ish diamond
        solids += [(3.2, 5.8, -8.2, -5.8), (1.8, 2.2, -4.8, -4.4)]
        for dx in (-0.65, 0.65):
            s.box((4.5 + dx, -5.76, 1.7), (0.05, 0.06, 1.05), TRIM_WHITE)         # booth window bars
        s.box((5.82, -7.0, 1.2), (0.05, 1.0, 2.2), (0.35, 0.2, 0.1, 1))           # booth door
        s.box((4.5, -7.0, 3.35), (2.2, 0.15, 0.5), (0.1, 0.1, 0.12, 1))          # roof sign
        s.box((4.5, -7.0, 3.12), (3.4, 3.2, 0.06), TRIM_WHITE)
        s.box((8.5, 7.0, 1.4), (2.6, 2.4, 2.8), TRIM_WHITE)                       # second booth, outbound
        s.box((8.5, 7.0, 2.95), (3.2, 3.0, 0.3), SERGE)
        s.box((8.5, 5.78, 1.7), (1.6, 0.05, 1.0), GLASS)
        for x, y, col in ((7.5, -10.5, SERGE), (10.0, -10.5, NAVY), (12.5, 10.5, SERGE)):   # flag poles
            s.stick((x, y, 0), (x, y, 7.0), 0.06, 0.05, STEEL)
            s.box((x, y + 0.9, 6.4), (0.03, 1.8, 1.1), col)
            s.box((x, y + 0.9, 6.4), (0.035, 0.6, 1.1), PAPER if col == SERGE else (0.75, 0.1, 0.12, 1))
            s.box((x, y + 0.9, 6.4), (0.04, 0.3, 0.3), col, 0.785)
        for k in range(6):                                                         # cones down the centre line
            x = -9 + 2.2 * k
            s.stick((x, 0.0, 0), (x, 0.0, 0.7), 0.2, 0.03, (1.0, 0.45, 0.05, 1))
            s.stick((x, 0.0, 0.35), (x, 0.0, 0.45), 0.13, 0.11, PAPER)
            s.box((x, 0.0, 0.02), (0.45, 0.45, 0.04), (1.0, 0.45, 0.05, 1))
        s.stick((-4.0, -5.0, 0), (-4.0, -5.0, 2.2), 0.05, 0.05, STEEL)            # stop sign
        s.stick((-4.0, -5.0, 2.5), (-4.04, -5.0, 2.5), 0.38, 0.38, (0.8, 0.05, 0.05, 1))
        s.box((-3.0, -1.8, 0.05), (0.3, 3.6, 0.1), PAPER)                          # stop line
        rngc = random.Random(12)
        for k, x in enumerate((14.0, 20.5, 27.0)):                                 # cars queued leaving Canada
            col = ((0.75, 0.15, 0.1, 1), (0.2, 0.35, 0.65, 1), (0.85, 0.8, 0.3, 1))[k]
            s.box((x, 1.8, 0.55), (4.0, 1.8, 0.7), col)
            s.box((x + 0.3, 1.8, 1.15), (2.2, 1.6, 0.6), col, taper=(0.85, 1.0))
            s.box((x + 0.3, 1.8, 1.15), (2.0, 1.65, 0.45), GLASS)
            for wx in (-1.3, 1.3):
                for wy in (0.95, 2.65):
                    s.stick((x + wx, wy - 0.1, 0.33), (x + wx, wy + 0.1, 0.33), 0.33, 0.33, BLACK)
            if k == 2:
                s.box((x - 0.2, 1.8, 1.55), (1.6, 1.2, 0.3), (0.3, 0.2, 0.1, 1))       # canoe on the roof
        solids += [(7.1, 9.9, 5.7, 8.3), (11.8, 29.2, 0.8, 2.8)]
    s.build("Road")
    if border:
        text("WELCOME TO CANADA", (-1.25, 0, 6.1), 0.42, PAPER, rot=(HALF, 0, -HALF))
        text("BORDER", (5.85, -7.0, 2.2), 0.3, INK, rot=(HALF, 0, HALF))
    if snowy:
        K.polar_light("day")
    else:
        day_light()
    return solids


def make_barrier():
    s = fs.Set()
    s.box((0, 2.2, 0), (0.15, 4.4, 0.15), TRIM_WHITE)
    for k in range(4):
        s.box((0, 0.5 + 1.1 * k, 0), (0.16, 0.5, 0.16), SERGE)
    return s.build("Barrier")


def lake_set():
    """Goose Lake: a frozen lake, a dock, the geese's boathouse HQ, a launch rail with the missile, a countdown board."""
    s = fs.Set()
    fs.add_ground(s, K.SNOW)
    s.box((0, 40, 0.01), (120, 60, 0.03), K.ICE)
    s.box((0, 13, 0.25), (2.4, 10, 0.12), WOOD)                            # dock out over the ice
    for y in range(8, 19, 2):
        for x in (-1.1, 1.1):
            s.stick((x, y, 0), (x, y, 0.3), 0.08, 0.08, WOOD)
    s.box((10, 16, 2.0), (7, 5, 4.0), (0.45, 0.30, 0.18, 1))               # boathouse
    s.box((10, 16, 4.8), (7.6, 5.6, 1.6), COMMAND_GREEN, taper=(1.0, 0.1))
    s.box((10, 13.45, 1.4), (2.0, 0.1, 2.8), BLACK)
    s.box((-8, 16, 0.6), (3, 3, 1.2), STEEL_DARK)                           # launch pad
    s.stick((-8, 16, 1.2), (-6.6, 16, 5.0), 0.12, 0.12, STEEL)              # rail
    s.stick((-3.8, 9.5, 0), (-3.8, 9.5, 2.0), 0.08, 0.08, STEEL)            # board post
    s.box((-2.0, 11.0, 0.4), (0.8, 0.8, 0.8), WOOD)                          # crate for the briefcase
    rng = random.Random(5)
    for _ in range(80):
        x, y = rng.uniform(-60, 60), rng.uniform(-40, 10)
        if abs(x) > 9 or y < -18:
            add_pine(s, x, y, rng.uniform(5, 10), True)
    for x in range(-60, 61, 7):
        add_pine(s, x, 72 + (x % 5), 9, True)
    for x in (-3.6, -1.2, 1.2, 3.6):
        s.ball((x, 0.0, 0.5), (1.3, 0.8, 0.8), (0.12, 0.30, 0.14, 1))       # the hiding bushes
        s.ball((x + 0.3, 0.0, 0.5), (0.9, 0.7, 0.7), K.SNOW)
    rngl = random.Random(17)
    for x, y in ((14.5, 10.5), (15.5, 21), (-13, 21), (-14, 10)):                 # crate stacks
        for k in range(3):
            for j in range(2 - k // 2):
                s.box((x + 0.9 * j, y + 0.2 * k, 0.4 + 0.8 * (k // 2)), (0.8, 0.8, 0.8), WOOD, rngl.uniform(-0.2, 0.2))
    for k in range(6):                                                           # fuel barrels
        x, y = -12 + 0.7 * (k % 3), 14 + 0.8 * (k // 3)
        s.stick((x, y, 0), (x, y, 0.9), 0.3, 0.3, (0.15, 0.35, 0.18, 1) if k % 2 else RED)
    s.box((-12.0, 17.5, 1.0), (2.6, 1.8, 2.0), STEEL_DARK)                       # generator
    for k in range(5):
        s.box((-10.68, 17.5, 0.5 + 0.3 * k), (0.05, 1.5, 0.12), STEEL)
    s.stick((-12.5, 17.5, 2.0), (-12.5, 17.5, 3.6), 0.12, 0.12, STEEL)          # exhaust
    s.stick((-10.7, 17.5, 1.2), (-8.6, 16.6, 0.4), 0.1, 0.1, (0.6, 0.55, 0.2, 1))   # pipes to the launch pad
    s.stick((-10.7, 17.2, 0.3), (-8.0, 14.4, 0.3), 0.08, 0.08, STEEL)
    for x, y in ((-10, 7), (6, 21), (13.5, 7)):                                  # floodlights
        s.stick((x, y, 0), (x, y, 5.0), 0.08, 0.07, STEEL_DARK)
        s.box((x, y, 5.1), (0.7, 0.3, 0.5), STEEL_DARK)
    s.stick((15, 16, 4.0), (15, 16, 6.5), 0.08, 0.08, STEEL)                    # radar dish on the boathouse
    s.ball((15.1, 16, 6.9), (0.25, 1.0, 0.8), PAPER)
    s.box((5.5, 22.5, 1.6), (3.4, 0.12, 2.2), (0.85, 0.82, 0.7, 1))              # plans board
    s.box((5.5, 22.42, 1.6), (3.0, 0.05, 1.8), (0.55, 0.72, 0.55, 1))
    for k in range(6):
        s.ball((4.3 + 0.45 * k, 22.38, 1.2 + 0.25 * (k % 3)), (0.06,) * 3, RED)
    s.stick((4.0, 22.38, 1.1), (6.8, 22.38, 2.1), 0.02, 0.02, RED)
    s.build("Lake")
    f1.glow_set(lambda g: [g.box((x, y - 0.17, 5.1), (0.55, 0.05, 0.38), (1.0, 0.95, 0.8, 1)) for x, y in ((-10, 7), (6, 21), (13.5, 7))], "Floods", (1.0, 0.95, 0.8, 1), 2.0)
    text("OPERATION HONK", (5.5, 22.35, 2.4), 0.25, INK)
    f1.glow_set(lambda g: g.box((-3.8, 9.45, 2.6), (2.0, 0.1, 1.2), (0.1, 0.02, 0.02, 1)), "Board", (0.15, 0.02, 0.02, 1), 1.0)
    text("GOOSE HQ", (10, 13.38, 3.4), 0.5, YELLOW, rot=(HALF, 0, 0))
    K.polar_light("day")
    return [(6.5, 13.5, 13.5, 18.5), (-9.5, -6.5, 14.5, 17.5), (-2.4, -1.6, 10.6, 11.4), (-5, 5, -0.7, 0.7)]


def countdown(shot, start, seconds, at, size=0.5, stop=None):
    """Glowing red numbers counting down on the board."""
    mat = fs.glow_material("Countdown", (1.0, 0.15, 0.1, 1), 3.0)
    digits = []
    for n in range(seconds, -1, -1):
        d = fs.add_text(f"0:{n:02d}", at, size, mat)
        digits.append((d, n))
    for d, n in digits:
        on = start + (seconds - n)
        K.show(shot, d, on, (on + 1.0) if n > 0 and (stop is None or on + 1.0 < stop) else stop)


# -- the audience: four new guests, cloned and resized into a seated crowd --
TWEED, MUSTARD, FACE_OWL = (0.40, 0.28, 0.16, 1), (0.78, 0.60, 0.18, 1), (0.92, 0.86, 0.72, 1)
CHARCOAL, RACCOON_GREY = (0.26, 0.27, 0.31, 1), (0.56, 0.56, 0.58, 1)
PIG_PINK, LILAC = (0.96, 0.66, 0.70, 1), (0.58, 0.40, 0.74, 1)
FROG_GREEN, BLAZER_RED, CREAM = (0.30, 0.66, 0.24, 1), (0.78, 0.12, 0.16, 1), (0.95, 0.92, 0.82, 1)
STRAW = (0.90, 0.78, 0.45, 1)


def _guest_limbs(blob, limb, hand_col_blob=True):
    human_arms_legs(blob, limb, arm_r=0.08, leg_r=0.095, hand=lambda side: blob((0, 0.76 * side, SZ), (0.065, 0.07, 0.055)))


def _owl_sculpt(blob, limb):
    blob((0, 0, 0.95), (0.27, 0.29, 0.26))
    blob((0.03, 0, 1.14), (0.29, 0.31, 0.26))
    blob((0.02, 0, 1.56), (0.24, 0.26, 0.21))                  # big round head, no neck
    for side, _ in SIDES:
        blob((-0.01, 0.16 * side, 1.76), (0.04, 0.05, 0.09))   # ear tufts
    _guest_limbs(blob, limb)


def _owl_paint(x, y, z):
    ay = abs(y)
    arm = smoothstep(0.27, 0.29, ay) * smoothstep(1.2, 1.24, z)
    rgba = TWEED
    rgba = mix(rgba, MUSTARD, smoothstep(0.12, 0.16, x) * band(0.92, 1.34, z) * (1 - arm))     # waistcoat
    rgba = mix(rgba, (0.52, 0.38, 0.24, 1), smoothstep(1.36, 1.40, z) * (1 - arm))             # feathered head
    rgba = mix(rgba, FACE_OWL, smoothstep(0.10, 0.14, x) * band(1.44, 1.70, z) * (1 - arm))   # face disc
    rgba = mix(rgba, (0.25, 0.25, 0.28, 1), 1 - smoothstep(0.48, 0.52, z))                     # grey trousers
    return mix(rgba, (0.85, 0.65, 0.2, 1), 1 - smoothstep(0.11, 0.13, z))


def _owl_props(kit):
    head = {"Head": 1.0}
    eyes(kit, 0.19, 0.085, 1.61, 0.065, (1.0, 0.62, 0.05, 1), head)
    kit.limb((0.23, 0, 1.56), (0.29, 0, 1.49), 0.03, 0.008, (0.40, 0.34, 0.25, 1), head)        # little hooked beak
    for side, _ in SIDES:
        kit.blob((0.30, 0.045 * side, 1.37), (0.02, 0.05, 0.03), BLAZER_RED, {"Chest": 1.0})     # bow tie
        kit.blob((0.28, 0.0, 1.0 + 0.1 * side), (0.012, 0.012, 0.012), K.GOLD, {"Spine": 1.0})   # buttons
    kit.blob((0.31, 0, 1.37), (0.02, 0.02, 0.02), BLAZER_RED, {"Chest": 1.0})


def _raccoon_sculpt(blob, limb):
    blob((0, 0, 0.94), (0.22, 0.25, 0.20))
    blob((0.03, 0, 1.15), (0.24, 0.28, 0.24))
    limb((0, 0, 1.36), (0.01, 0, 1.48), 0.075, 0.07)
    blob((0.02, 0, 1.60), (0.16, 0.15, 0.14))
    limb((0.12, 0, 1.58), (0.27, 0, 1.55), 0.07, 0.025)        # pointed snout
    for side, _ in SIDES:
        blob((-0.03, 0.11 * side, 1.74), (0.03, 0.055, 0.06))   # round ears
    limb((-0.20, 0, 0.86), (-0.42, 0, 0.62), 0.09, 0.07)       # ringed tail
    limb((-0.42, 0, 0.62), (-0.50, 0, 0.32), 0.07, 0.045)
    _guest_limbs(blob, limb)


def _raccoon_paint(x, y, z):
    ay = abs(y)
    arm = smoothstep(0.27, 0.29, ay) * smoothstep(1.2, 1.24, z)
    rgba = CHARCOAL
    shirt = smoothstep(0.04, 0.07, x) * (1 - smoothstep(0.04 + 0.1 * (z - 1.1), 0.06 + 0.1 * (z - 1.1), ay)) * band(1.08, 1.40, z)
    rgba = mix(rgba, (0.92, 0.80, 0.30, 1), shirt * (1 - arm))                                   # yellow shirt
    rgba = mix(rgba, RACCOON_GREY, smoothstep(1.42, 1.45, z) * (1 - arm))
    rgba = mix(rgba, BLACK, smoothstep(0.06, 0.09, x) * band(1.585, 1.665, z) * (1 - arm))        # bandit mask
    rgba = mix(rgba, PAPER, smoothstep(0.16, 0.2, x) * band(1.52, 1.585, z) * (1 - arm))           # pale muzzle
    tail = smoothstep(-0.2, -0.24, x) * (1 - smoothstep(1.0, 1.05, z))
    rgba = mix(rgba, mix(RACCOON_GREY, BLACK, smoothstep(-0.2, 0.2, math.sin(z * 38))), tail)       # rings
    return mix(rgba, BLACK, (1 - smoothstep(0.11, 0.13, z)) * (1 - tail))


def _raccoon_props(kit):
    head = {"Head": 1.0}
    eyes(kit, 0.14, 0.06, 1.625, 0.032, (0.35, 0.22, 0.1, 1), head)
    kit.blob((0.275, 0, 1.553), (0.025, 0.03, 0.022), BLACK, head)                                  # nose
    kit.limb((0, 0, 1.74), (0, 0, 1.83), 0.12, 0.11, (0.32, 0.20, 0.12, 1), head)                    # fedora
    kit.blob((0, 0, 1.74), (0.22, 0.21, 0.014), (0.32, 0.20, 0.12, 1), head)
    kit.limb((0, 0, 1.76), (0, 0, 1.785), 0.123, 0.123, BLACK, head)                                 # hat band
    kit.blob((0.23, 0.0, 1.30), (0.012, 0.022, 0.06), (0.15, 0.45, 0.70, 1), {"Chest": 1.0})          # tie


def _pig_sculpt(blob, limb):
    blob((0, 0, 0.93), (0.30, 0.33, 0.30))
    blob((0.04, 0, 1.16), (0.30, 0.32, 0.25))
    limb((0, 0, 1.36), (0.01, 0, 1.46), 0.09, 0.085)
    blob((0.04, 0, 1.58), (0.19, 0.19, 0.17))
    limb((0.18, 0, 1.55), (0.27, 0, 1.55), 0.075, 0.075)       # snout
    for side, _ in SIDES:
        blob((0.02, 0.13 * side, 1.73), (0.04, 0.06, 0.07))
    _guest_limbs(blob, limb)


def _pig_paint(x, y, z):
    ay = abs(y)
    arm = smoothstep(0.27, 0.29, ay) * smoothstep(1.2, 1.24, z)
    rgba = LILAC
    rgba = mix(rgba, (0.42, 0.26, 0.58, 1), band(0.98, 1.04, z) * (1 - arm))                     # sash
    rgba = mix(rgba, PIG_PINK, smoothstep(1.37, 1.40, z) * (1 - arm))
    rgba = mix(rgba, PIG_PINK, arm * smoothstep(0.62, 0.66, ay))
    rgba = mix(rgba, (0.98, 0.55, 0.62, 1), smoothstep(0.25, 0.27, x) * band(1.48, 1.62, z))
    return mix(rgba, PIG_PINK, 1 - smoothstep(0.48, 0.52, z))


def _pig_props(kit):
    head = {"Head": 1.0}
    eyes(kit, 0.17, 0.07, 1.63, 0.03, (0.25, 0.45, 0.8, 1), head)
    for side, _ in SIDES:
        kit.blob((0.345, 0.025 * side, 1.555), (0.008, 0.012, 0.016), (0.55, 0.25, 0.30, 1), head)   # nostrils
    for k in range(14):                                                                               # pearls
        a = 2 * PI * k / 14
        kit.blob((0.02 + 0.115 * math.cos(a), 0.12 * math.sin(a), 1.40 - 0.03 * math.cos(a)), (0.018,) * 3, PAPER, {"Chest": 1.0})
    kit.limb((-0.02, 0.05, 1.74), (-0.02, 0.05, 1.82), 0.09, 0.09, (0.42, 0.26, 0.58, 1), head)      # pillbox hat
    kit.blob((0.05, 0.12, 1.8), (0.035, 0.035, 0.035), (0.95, 0.35, 0.55, 1), head)                    # flower


def _frog_sculpt(blob, limb):
    blob((0, 0, 0.92), (0.27, 0.30, 0.28))
    blob((0.04, 0, 1.13), (0.27, 0.30, 0.24))
    blob((0.06, 0, 1.47), (0.20, 0.27, 0.14))                  # wide flat head
    for side, _ in SIDES:
        blob((0.10, 0.13 * side, 1.59), (0.075, 0.075, 0.075))  # eye bulges
    _guest_limbs(blob, limb)


def _frog_paint(x, y, z):
    ay = abs(y)
    arm = smoothstep(0.27, 0.29, ay) * smoothstep(1.2, 1.24, z)
    stripes = smoothstep(-0.25, 0.25, math.sin(ay * 46))
    rgba = mix(BLAZER_RED, CREAM, stripes)                                                       # boating blazer
    shirt = smoothstep(0.06, 0.09, x) * (1 - smoothstep(0.05 + 0.1 * (z - 1.05), 0.07 + 0.1 * (z - 1.05), ay)) * band(1.0, 1.36, z)
    rgba = mix(rgba, PAPER, shirt * (1 - arm))
    rgba = mix(rgba, FROG_GREEN, smoothstep(1.34, 1.37, z) * (1 - arm))
    rgba = mix(rgba, (0.82, 0.88, 0.55, 1), smoothstep(0.17, 0.21, x) * band(1.36, 1.46, z) * (1 - arm))   # pale throat
    rgba = mix(rgba, FROG_GREEN, arm * smoothstep(0.64, 0.67, ay))
    rgba = mix(rgba, CREAM, 1 - smoothstep(0.88, 0.9, z))                                          # cream trousers
    return mix(rgba, FROG_GREEN, 1 - smoothstep(0.11, 0.13, z))


def _frog_props(kit):
    head = {"Head": 1.0}
    for side, _ in SIDES:
        kit.blob((0.16, 0.13 * side, 1.61), (0.03, 0.055, 0.055), PAPER, head)
        kit.blob((0.185, 0.13 * side, 1.61), (0.012, 0.03, 0.03), (0.8, 0.6, 0.1, 1), head)
        kit.blob((0.193, 0.13 * side, 1.61), (0.008, 0.015, 0.02), INK, head)
    kit.limb((0.24, -0.16, 1.44), (0.24, 0.16, 1.44), 0.008, 0.008, (0.2, 0.35, 0.15, 1), head)      # wide smile
    kit.blob((-0.07, 0, 1.63), (0.17, 0.17, 0.012), STRAW, head)                                       # boater, worn back
    kit.limb((-0.07, 0, 1.63), (-0.07, 0, 1.70), 0.11, 0.11, STRAW, head)
    kit.limb((-0.07, 0, 1.645), (-0.07, 0, 1.67), 0.112, 0.112, BLAZER_RED, head)
    kit.blob((0.25, 0, 1.34), (0.015, 0.06, 0.02), (0.15, 0.2, 0.55, 1), {"Chest": 1.0})               # bow tie


GUESTS = [("Owl", _owl_sculpt, _owl_paint, _owl_props, (0.2, 0, 1.53), 0.95),
          ("Raccoon", _raccoon_sculpt, _raccoon_paint, _raccoon_props, (0.12, 0, 1.55), 0.9),
          ("Pig", _pig_sculpt, _pig_paint, _pig_props, (0.18, 0, 1.52), 1.0),
          ("Frog", _frog_sculpt, _frog_paint, _frog_props, (0.15, 0, 1.43), 0.85)]


def make_audience(count):
    """An owl in tweed, a raccoon in a fedora, a pig in pearls, a frog in a boater; cloned and resized."""
    base = []
    for name, sc, pa, pr, jaw, scale in GUESTS:
        g = build_person(name, sc, pa, pr, jaw=jaw)
        g.scale = (scale,) * 3
        base.append(g)
    people = list(base)
    while len(people) < count:
        people.append(fs.clone(base[len(people) % len(base)]))
    rng = random.Random(4)
    for i, p in enumerate(people):
        p.name = f"Guest{i + 1}"
        p.scale = (GUESTS[i % len(GUESTS)][5] * rng.uniform(0.9, 1.08),) * 3
    return people[:count]


SEAT_TOP = 0.50


def add_chairs(s, spots):
    """White folding chairs facing the stage (+Y)."""
    for p in spots:
        x, y = p.x, p.y
        s.box((x, y, SEAT_TOP - 0.03), (0.52, 0.48, 0.05), TRIM_WHITE)
        s.box((x, y - 0.24, SEAT_TOP + 0.33), (0.52, 0.04, 0.32), TRIM_WHITE)
        for dx in (-0.23, 0.23):
            s.stick((x + dx, y - 0.24, 0), (x + dx, y + 0.2, SEAT_TOP - 0.04), 0.018, 0.018, STEEL)
            s.stick((x + dx, y + 0.2, 0), (x + dx, y - 0.24, SEAT_TOP + 0.5), 0.018, 0.018, STEEL)


def crowd(shot, rows=3, per=8, y0=3.0, seed=1):
    """Seated guests on folding chairs in front of the stage."""
    people = make_audience(rows * per)
    rng = random.Random(seed)
    spots = []
    for i, p in enumerate(people):
        r, c = divmod(i, per)
        x = -6.3 + 12.6 * c / (per - 1) + (0.35 if r % 2 else 0)
        spots.append((p, V((x, y0 - 1.5 * r, 0))))
    s = fs.Set()
    add_chairs(s, [sp for _, sp in spots])
    s.build("Chairs")
    return spots


def guest(i, spot, cheer=None, rise=None, flail=False):
    """A seated guest: fidgets, glances, claps; `cheer`=(start,end) arms up; `rise`=time they stand up."""
    ph = 1.7 * i

    def act(pose, t):
        up = ramp(t, rise + 0.06 * (i % 7), rise + 0.45 + 0.06 * (i % 7)) if rise is not None else 0.0
        sit = f2.seated()(dict(pose), t)
        pose = fs.blend(pose, sit, 1 - up)
        sc = pose.get("scale", 1.0)
        pose["at"] = spot + V((0, 0, (SEAT_TOP - 0.56) * (1 - up) + 0.12 * up * abs(math.sin(4 * t + ph)) * (1 if flail else 0)))
        pose["heading"] = HALF + 0.12 * math.sin(i)
        c = pulse(t, cheer[0] + 0.07 * (i % 5), cheer[1], 0.35) if cheer else 0.0
        if c:
            for side in ("R", "L"):
                arm(pose, side, fwd=0.4, out=1.9 * c + 0.15 * c * math.sin(9 * t + ph + (side == "L")), bend=0.3)
        if flail and up:
            for side in ("R", "L"):
                arm(pose, side, fwd=0.5 + 0.3 * math.sin(7 * t + ph), out=(2.1 + 0.35 * math.sin(10 * t + ph + 2 * (side == "L"))) * up, bend=0.5)
            add_turn(pose, "Head", pitch=-0.45 * up)
        return pose

    return person(at=spot, heading=HALF, extra=act)


# ================================================================ shots ==
def shot_cold_open(shot):
    """The Duck Conservatory at dawn. Ducklings paddle. Commander Honk lands on the dome and marks it."""
    R = conservatory_set()
    ducks = make_ducklings(6)
    for i, d in enumerate(ducks):
        a0 = 2 * PI * i / 6
        at = lambda t, a0=a0: V((3.2 * math.cos(a0 + 0.12 * t), 2.4 * math.sin(a0 + 0.12 * t), 0.02))
        hd = lambda t, a0=a0: a0 + 0.12 * t + HALF
        shot.actor(d, K.turkey_actor(at=at(0), extra=lambda pose, t, at=at, hd=hd: pose.update(at=at(t), heading=hd(t)) or pose,
                                     seed=0.3 * i, startle=14.0 + 0.1 * i))
    honk = make_honk()
    top = V((0, 0, R))

    def honk_at(t):
        k = ramp(t, 3.0, 9.0)
        return V((-30 + 30 * k, 18 - 18 * k, R + 10 * (1 - k) ** 2))

    fly = flying(honk_at, lambda t: aim(honk_at(t - 0.1), honk_at(t + 0.1)) if t < 9 else -HALF + 0.3)

    def honk_act(pose, t):
        if t < 9.0:
            return fly(pose, t)
        pose["at"] = top
        pose["heading"] = -HALF + 0.3 * math.sin(0.6 * t)
        point = pulse(t, 15.0, 18.0, 0.3)
        arm(pose, "R", fwd=1.3 * point)
        laugh = pulse(t, 19.0, 22.0, 0.3)
        add_turn(pose, "Neck", pitch=0.4 * laugh * math.sin(14 * t))
        return pose

    shot.actor(honk, person(at=top, extra=honk_act, talk=talk("cold_open", "HONK")))
    flag = fs.Set()
    flag.stick((0, 0, 0), (0, 0, 1.6), 0.02, 0.02, BLACK)
    flag.box((0, 0.35, 1.35), (0.02, 0.7, 0.45), RED)
    flag.ball((0.0, 0.35, 1.35), (0.03, 0.18, 0.18), PAPER)
    f_obj = flag.build("TargetFlag")
    K.mover(shot, f_obj, lambda t: top + V((0.35, -0.3, 0.0 if t > 11.0 else -50)))
    geese = make_geese(5)
    for i, g in enumerate(geese):
        at, hd = f2.circling(V((0, 0, R)), 14 + 1.5 * i, 6 + i, 0.25, i * 1.25)
        shot.actor(g, f2.flyer(at, hd, seed=0.2 * i))
    shot.camera(lambda t: V((14 - 4 * ramp(t, 0, 24), -22 + 4 * ramp(t, 0, 24), 4 + 3 * ramp(t, 0, 10))), (0, 0, 4.0), lens=30)
    shot.cut(9.0, 14.0, (4.5, -5.5, R + 1.6), top + V((0, 0, 1.4)), lens=40)
    shot.cut(18.5, 22.5, (3.0, -4.0, R + 2.2), top + V((0, 0, 1.6)), lens=50)
    shot.label("COMMANDER HONK", lambda t: honk_at(min(t, 9.0)) + V((0, 0, 2.4)), 9.5, 13.5, character=True)


def shot_title(shot):
    lawn_set(stage=False)
    shot.camera(lambda t: V((0, -30 + 4 * ramp(t, 0, 6), 3.0)), (0, 30, 6.0), lens=32)
    shot.caption("SECRET AGENT TURKEY 4", 0.4, 6, y=0.30, size=0.105, colour=YELLOW, keep=True)
    shot.caption("NOT SO SECRET", 1.0, 6, y=0.08, size=0.2, colour=RED, keep=True)
    shot.caption("SERVICE", 1.6, 6, y=-0.14, size=0.22, colour=PAPER, keep=True)
    shot.caption(f"a film by {f1.DIRECTOR}", 2.6, 6, y=-0.4, x=-0.45, size=0.055, colour=PAPER, keep=True)


def office_cast(shot, name, dog_path):
    solids = office_set()
    K.add_door(shot, V((6.1, 1.0, 0)), 1.5, 2.6, HALF, 1.6, [(0.3, 4.0)], colour=WOOD)
    eagle, duck, dog = make_eagle(), make_duck(), make_dog(gear=False)
    return solids, eagle, duck, dog


def shot_meet(shot):
    """Dog reports to the field office: Agent Baldwin behind the desk, Agent Quackers ON the desk."""
    dog_path = Path([(0, 7.6, 1.75, 0), (1.0, 7.6, 1.75, 0), (3.2, 4.6, 1.75, 0), (5.2, 1.2, 2.6, 0), (40, 1.2, 2.6, 0)])
    solids, eagle, duck, dog = office_cast(shot, "meet", dog_path)
    shot.actor(dog, K.turkey_actor(dog_path, seed=0.2, talk=talk("meet", "DOG"),
                                   extra=lambda pose, t: pose.update(heading=dog_path.heading(t) if t < 5.2 else HALF) or pose,
                                   look=lambda t: (0.35 * pulse(t, 14, 20, 0.5), 0.3 * ramp(t, 5.5, 6.2)), startle=8.4))

    def eagle_act(pose, t):
        salute = pulse(t, 6.0, 8.0, 0.3)
        arm(pose, "R", fwd=0.6 * salute, out=0.9 * salute, bend=2.2 * salute)
        gesture = pulse(t, 12.0, 20.0, 0.4)
        arm(pose, "L", fwd=1.2 * gesture, out=0.35 * gesture)
        add_turn(pose, "Head", yaw=0.9 * gesture)
        return pose

    shot.actor(eagle, person(at=(-0.4, 5.6, 0), heading=-HALF, extra=eagle_act, talk=talk("meet", "BALDWIN")))

    def duck_act(pose, t):
        hop = pulse(t, 8.2, 8.9, 0.2)
        pose["lift"] = 0.35 * hop
        wave = pulse(t, 9.0, 11.5, 0.3)
        arm(pose, "R", fwd=0.4 * wave, out=1.2 * wave + 0.15 * math.sin(10 * t) * wave)
        return pose

    shot.actor(duck, person(at=(0.75, 4.55, 0.85), heading=-HALF - 0.3, extra=duck_act, talk=talk("meet", "QUACKERS")))
    clear("meet Dog", dog_path, solids, 0, 26)
    shot.camera(lambda t: V((2.5 - 2.0 * ramp(t, 4, 9), -4.2, 2.0)), (0.5, 4.0, 1.2), lens=28)
    shot.cut(6.0, 9.0, (0.3, 1.0, 1.4), (-0.3, 5.6, 1.6), lens=40)
    shot.cut(9.0, 12.0, (1.4, 2.4, 1.3), (0.75, 4.55, 1.6), lens=45)
    shot.cut(14.0, 20.0, (-2.6, 0.5, 1.6), (0, 7.9, 2.4), lens=32)
    shot.cut(22.0, 26.0, (2.8, 0.8, 1.0), (1.2, 2.6, 0.8), lens=40)
    shot.label("AGENT BALDWIN", (-0.4, 5.6, 1.9), 6.0, 9.0, character=True)
    shot.label("AGENT QUACKERS", (0.75, 4.55, 1.9), 9.0, 12.0, character=True)


def shot_incognito(shot):
    """Suiting up. Dark glasses, earpieces. Quackers adds nose-glasses and a moustache. Nobody is fooled."""
    solids, eagle, duck, dog = office_cast(shot, "incognito", None)
    K.show(shot, dog_gear(dog), 3.0)
    K.show(shot, duck_disguise(duck), 8.0)

    def dog_act(pose, t):
        pose["heading"] = HALF - 0.6 + 0.6 * ramp(t, 10, 11)
        f1.turkey_present(pose, 0.6 * pulse(t, 3.5, 5.5, 0.3))
        return pose

    shot.actor(dog, K.turkey_actor(at=(1.4, 2.4, 0), extra=dog_act, talk=talk("incognito", "DOG"), seed=0.4))

    def duck_act(pose, t):
        fix = pulse(t, 6.5, 8.3, 0.3)
        arm(pose, "R", fwd=1.0 * fix, out=0.6 * fix, bend=2.4 * fix)
        arm(pose, "L", fwd=1.0 * fix, out=0.6 * fix, bend=2.4 * fix)
        proud = pulse(t, 8.5, 12, 0.3)
        add_turn(pose, "Chest", pitch=-0.15 * proud)
        return pose

    shot.actor(duck, person(at=(-0.4, 2.2, 0), heading=-HALF + 0.5, extra=duck_act, talk=talk("incognito", "QUACKERS")))

    def eagle_act(pose, t):
        facepalm = pulse(t, 12.5, 15.5, 0.3)
        arm(pose, "R", fwd=1.2 * facepalm, out=0.5 * facepalm, bend=2.3 * facepalm)
        add_turn(pose, "Head", pitch=0.3 * facepalm)
        return pose

    shot.actor(eagle, person(at=(-1.8, 2.8, 0), heading=-HALF + 0.3, extra=eagle_act, talk=talk("incognito", "BALDWIN")))
    shot.camera(lambda t: V((-0.2 + 0.4 * math.sin(0.2 * t), -3.8 + 0.8 * ramp(t, 0, 18), 1.4)), (-0.3, 2.4, 1.05), lens=32)
    shot.cut(3.0, 5.8, (2.4, 0.6, 0.9), (1.4, 2.4, 1.05), lens=45)
    shot.cut(8.0, 12.0, (0.2, 0.3, 1.1), (-0.4, 2.2, 1.0), lens=50)


SPEECH_PRES = V((0, 8.9, 0.9))
TRIO = {"eagle": V((-7.6, 5.4, 0)), "duck": V((-6.6, 5.2, 0)), "dog": V((-5.7, 5.4, 0))}


PARKED = V((-7.0, -3.5, 0))


def speech_cast(shot, kidnap_at=None, car=True):
    solids = lawn_set()
    people = crowd(shot)
    if car:
        K.mover(shot, make_car(), PARKED, 0.0)                     # the motorcade convertible, parked by the lawn
        solids.append((-9.4, -4.6, -4.5, -2.5))
    return solids, people


def shot_speech(shot):
    """President Bigsby's speech. Our trio, very incognito, stage left."""
    solids, people = speech_cast(shot)
    for i, (p, spot) in enumerate(people):
        shot.actor(p, guest(i, spot, cheer=(25.5, 30)))
    pres = make_president()

    def pres_act(pose, t):
        g = math.sin(1.3 * t)
        arm(pose, "R", fwd=0.7 + 0.3 * g, out=0.2, bend=0.8)
        arm(pose, "L", fwd=0.5 - 0.2 * g, out=0.1, bend=0.6)
        point = pulse(t, 18.0, 21.0, 0.3)
        arm(pose, "R", fwd=1.4 * point + (0.7 + 0.3 * g) * (1 - point), out=0.3 * point)
        return pose

    shot.actor(pres, person(at=SPEECH_PRES, heading=-HALF, extra=pres_act, talk=talk("speech", "PRESIDENT"),
                              look=lambda t: 0.5 * math.sin(0.5 * t)))
    eagle, duck, dog = make_eagle(), make_duck(), make_dog()
    duck_disguise(duck)
    shot.actor(eagle, person(at=TRIO["eagle"], heading=-HALF + 0.3, talk=talk("speech", "BALDWIN"),
                               look=lambda t: 0.8 * math.sin(0.9 * t)))
    shot.actor(duck, person(at=TRIO["duck"], heading=-HALF + 0.1, talk=talk("speech", "QUACKERS"),
                              extra=lambda pose, t: pose.update(lift=0.25 * abs(math.sin(5 * t)) * pulse(t, 9, 12, 0.2)) or pose))
    shot.actor(dog, K.turkey_actor(at=TRIO["dog"], heading=-HALF, talk=talk("speech", "DOG"), seed=0.7,
                                   look=lambda t: (0.6 * math.sin(0.7 * t), 0)))
    for i, (x, y) in enumerate(((5.8, 6.4), (-3.0, 14.5), (3.0, 14.5))):
        agent = fs.make_agent()
        shot.actor(agent, person(at=(x, y, 0 if y < 13 else 0), heading=-HALF))
    shot.camera(lambda t: V((2.0 * math.sin(0.1 * t), -16 + 3 * ramp(t, 0, 30), 4.0)), (0, 8.5, 2.0), lens=30)
    shot.cut(4.0, 9.0, (0, 3.2, 2.3), SPEECH_PRES + V((0, 0, 1.6)), lens=40)
    shot.cut(9.0, 14.0, (-10.5, 1.5, 1.5), (-6.6, 5.3, 1.0), lens=38)
    shot.cut(18.0, 22.0, (1.5, 3.5, 2.0), SPEECH_PRES + V((0, 0, 1.7)), lens=45)
    shot.label("PRESIDENT BIGSBY", SPEECH_PRES + V((0, 0, 1.4)), 4.5, 8.5, character=True)


def shot_kidnap(shot):
    """Honk's geese dive out of the sun, hook the President by his jacket and haul him off, briefcase and all."""
    solids, people = speech_cast(shot)
    for i, (p, spot) in enumerate(people):
        shot.actor(p, guest(i, spot, rise=6.6, flail=True))
    pres = make_president()
    case = make_briefcase()

    def pres_at(t):
        k = ramp(t, 8.0, 24.0)
        return SPEECH_PRES + V((40 * k ** 1.5, 30 * k ** 1.5, 0.3 * ramp(t, 7.6, 8.2) + 26 * k ** 1.3))

    def pres_act(pose, t):
        kick = math.sin(9 * t) * ramp(t, 8.0, 9.0)
        for side in ("L", "R"):
            arm(pose, side, fwd=0.3, out=1.3 * ramp(t, 7.4, 8.0) + 0.2 * kick, bend=0.4)
        pose["Thigh_L"] = (0.6 * kick, 0, 0)
        pose["Thigh_R"] = (-0.6 * kick, 0, 0)
        pose["at"] = pres_at(t)
        pose["heading"] = -HALF + 0.4 * ramp(t, 8, 12)
        return pose

    shot.actor(pres, person(at=SPEECH_PRES, heading=-HALF, extra=pres_act, talk=talk("kidnap", "PRESIDENT")))
    K.mover(shot, case, lambda t: pres_at(t) + V((0.35, 0.0, 0.55)) if t > 8.0 else V((0.0, 8.0, 2.2)))
    geese = make_geese(10)
    for i, g in enumerate(geese):
        a = 2 * PI * i / len(geese)
        off = V((0.9 * math.cos(a), 0.7 * math.sin(a), 1.6 + 0.3 * (i % 3)))

        def at(t, off=off, i=i):
            dive = V((-30 + 4 * i, -10, 30)).lerp(SPEECH_PRES + off, ramp(t, 2.0 + 0.2 * i, 7.5))
            return dive if t < 7.5 else pres_at(t) + off + V((0, 0, 0.2 * math.sin(3 * t + i)))

        shot.actor(g, f2.flyer(at, lambda t, at=at: aim(at(t - 0.1), at(t + 0.1)), seed=0.13 * i))
    eagle, duck, dog = make_eagle(), make_duck(), make_dog()
    duck_disguise(duck)
    e_path = Path([(0, *TRIO["eagle"].xy, 0), (8.5, *TRIO["eagle"].xy, 0), (10.5, -6.5, 6.0, 0), (40, -6.5, 6.0, 0)])
    shot.actor(eagle, person(e_path, talk=talk("kidnap", "BALDWIN"),
                               extra=lambda pose, t: pose.update(heading=e_path.heading(t) if 8.5 < t < 10.5 else -HALF + 0.3 + 1.2 * ramp(t, 10.5, 11.5)) or
                               (arm(pose, "R", fwd=1.4 * pulse(t, 12.0, 27, 0.4)) or pose)))
    shot.actor(duck, person(at=TRIO["duck"], heading=-HALF, talk=talk("kidnap", "QUACKERS"),
                              extra=lambda pose, t: pose.update(lift=0.4 * pulse(t, 7.2, 8.0, 0.2)) or pose))
    shot.actor(dog, K.turkey_actor(at=TRIO["dog"], heading=-HALF, startle=7.4, talk=talk("kidnap", "DOG"), seed=0.7,
                                   look=lambda t: (0.6 * ramp(t, 8, 10), 0.6 * ramp(t, 8, 12))))
    shot.camera(lambda t: V((-12, -10, 3.0)), lambda t: SPEECH_PRES.lerp(pres_at(t), 0.8) + V((0, 0, 1.5)), lens=26)
    shot.cut(0.0, 3.0, (0, 3.2, 2.3), SPEECH_PRES + V((0, 0, 1.6)), lens=40)
    shot.cut(6.6, 9.0, (2.5, 3.0, 1.6), SPEECH_PRES + V((0, 0, 1.6)), lens=32)
    shot.cut(12.0, 16.0, (-9.4, 1.2, 1.5), (-6.6, 5.3, 1.1), lens=35)
    shot.cut(22.0, 28.0, (-9.6, 1.6, 1.3), (-6.5, 6.0, 1.5), lens=32)


def car_ride(shot, car_at, car_hd, eagle_flies=False):
    car = make_car()
    K.mover(shot, car, car_at, car_hd)
    duck, dog, eagle = make_duck(), make_dog(), make_eagle()
    duck_disguise(duck)
    for who, seat in ((duck, "driver"), (dog, "shotgun")):
        where, hd = K.riding(car_at, car_hd, CAR_SEATS[seat])
        if who is dog:
            shot.actor(dog, K.turkey_actor(at=(0, 0, 0), talk=talk(shot.name, "DOG"), seed=0.5,
                                           extra=lambda pose, t, w=where, h=hd: pose.update(at=w(t) + V((0, 0, 0.05)), heading=h(t)) or pose))
        else:
            shot.actor(duck, person(at=(0, 0, 0), talk=talk(shot.name, "QUACKERS"),
                                      extra=f2.seated(lambda pose, t, w=where, h=hd: pose.update(
                                          at=w(t) - V((0, 0, 0.12)), heading=h(t)) or arm(pose, "R", fwd=1.2, bend=0.6) or arm(pose, "L", fwd=1.2, bend=0.6) or pose)))
    return car, eagle



def seat_at(car_at, seat, t, drop=0.0):
    off = CAR_SEATS[seat]
    return car_at(t) + V((off[0], off[1], off[2] - drop))


def hop(a, b, t, t0, t1, height):
    """A jump from a to b between t0 and t1: an arc, with a squash before and a settle after."""
    k = ramp(t, t0, t1)
    return a.lerp(b, k) + V((0, 0, height * math.sin(PI * k)))


def shot_getaway(shot):
    """To the car! Quackers hops into the driver's seat, Dog jumps in beside him, Baldwin vaults the trunk
    into the back, and the convertible peels out across the lawn."""
    solids, people = speech_cast(shot, car=False)
    for i, (p, spot) in enumerate(people):
        shot.actor(p, guest(i, spot, rise=-1.0, flail=True))
    car = make_car()
    go = 9.0
    car_at = lambda t: PARKED + V((4.5 * max(0.0, t - go) ** 2, 0, 0))
    K.mover(shot, car, car_at, 0.0)
    shot.smoke(lambda t: car_at(t) - V((2.6, 0, -0.15)), go, go + 3.0)
    # Quackers: run round the chairs, crouch, hop in, grab the wheel
    d_path = Path([(0, -6.6, 5.2, 0), (0.6, -7.7, 3.6, 0), (2.0, -7.7, -0.8, 0), (2.6, -6.9, -1.75, 0), (40, -6.9, -1.75, 0)])
    door = V((-6.9, -1.75, 0))

    def d_act(pose, t):
        if t < 2.6:
            return pose
        squash = pulse(t, 2.6, 3.0, 0.15) * (1 - ramp(t, 2.95, 3.0))
        add_turn(pose, "Spine", pitch=0.45 * squash)
        pose["lift"] = -0.12 * squash
        pose["heading"] = -HALF + HALF * ramp(t, 2.6, 3.3)
        seat = seat_at(car_at, "driver", t, 0.12)
        if t < 3.0:
            pose["at"] = door
        elif t < 3.6:
            pose["at"] = hop(door, seat, t, 3.0, 3.6, 0.9)
            for side in ("R", "L"):
                arm(pose, side, fwd=0.3, out=1.2, bend=0.2)
        else:
            sit = f2.seated()(dict(pose), t)
            pose = fs.blend(pose, sit, ramp(t, 3.5, 3.8))
            pose["at"] = seat
            pose["heading"] = 0.0
            grip = ramp(t, 4.0, 4.4)
            arm(pose, "R", fwd=1.2 * grip, bend=0.6 * grip)
            arm(pose, "L", fwd=1.2 * grip, bend=0.6 * grip)
            add_turn(pose, "Spine", pitch=-0.25 * ramp(t, go, go + 0.4) * (1 - ramp(t, go + 1.0, go + 2.0)))   # thrown back by the launch
        return pose

    duck = make_duck()
    duck_disguise(duck)
    shot.actor(duck, person(d_path, waddle=0.2, extra=d_act, talk=talk("getaway", "QUACKERS")))
    # Dog: through the aisle, round the bonnet, a crouch, a leap into the passenger seat
    g_path = Path([(0, -5.7, 5.4, 0), (0.5, -5.4, 3.8, 0), (2.0, -5.4, -1.2, 0), (2.8, -3.8, -3.0, 0), (3.5, -4.2, -5.5, 0),
                   (4.2, -6.9, -5.7, 0), (40, -6.9, -5.7, 0)])
    curb = V((-6.9, -5.7, 0))

    def g_act(pose, t):
        if t < 4.2:
            return pose
        seat = seat_at(car_at, "shotgun", t, -0.05)
        crouch = pulse(t, 4.2, 4.6, 0.12) * (1 - ramp(t, 4.55, 4.6))
        if t < 4.6:
            pose["at"] = curb - V((0, 0, 0.1 * crouch))
            pose["heading"] = HALF
        elif t < 5.2:
            pose["at"] = hop(curb, seat, t, 4.6, 5.2, 1.0)
            pose["heading"] = HALF - HALF * ramp(t, 4.6, 5.2)
        else:
            pose["at"] = seat - V((0, 0, 0.06 * pulse(t, 5.2, 5.5, 0.1)))       # little settle bounce
            pose["heading"] = 0.0
        return pose

    dog = make_dog()
    shot.actor(dog, K.turkey_actor(g_path, extra=g_act, talk=talk("getaway", "DOG"), seed=0.6,
                                   look=lambda t: (0.5 * pulse(t, 6.0, 8.0, 0.3), 0)))
    # Baldwin: sprints behind the car, crouches, wings out, vaults the trunk into the back seat
    e_path = Path([(0, -7.6, 5.4, 0), (0.6, -8.7, 3.6, 0), (2.6, -9.1, -1.0, 0), (4.0, -10.8, -3.5, 0), (40, -10.8, -3.5, 0)])
    behind = V((-10.8, -3.5, 0))

    def e_act(pose, t):
        if t < 4.0:
            return pose
        seat = seat_at(car_at, "back", t, 0.05)
        crouch = pulse(t, 4.0, 4.6, 0.15) * (1 - ramp(t, 4.55, 4.6))
        add_turn(pose, "Spine", pitch=0.5 * crouch)
        pose["lift"] = -0.15 * crouch
        pose["heading"] = 0.0
        if t < 4.6:
            pose["at"] = behind
            for side in ("R", "L"):
                arm(pose, side, fwd=-0.4 * crouch)                              # wings swept back: wind-up
        elif t < 5.5:
            pose["at"] = hop(behind, seat, t, 4.6, 5.5, 1.5)
            beat = math.sin(2 * PI * 3.5 * t)
            for side in ("R", "L"):
                arm(pose, side, fwd=0.1, out=1.0 + 0.5 * beat, bend=0.2)
            for side in ("L", "R"):
                pose["Thigh_" + side] = (1.0, 0, 0)
                pose["Shin_" + side] = (-1.2, 0, 0)
        else:
            sit = f2.seated()(dict(pose), t)
            pose = fs.blend(pose, sit, ramp(t, 5.4, 5.8))
            pose["at"] = seat
            point = pulse(t, 8.4, 9.4, 0.2)
            arm(pose, "R", fwd=1.5 * point, out=0.2 * point)                    # "Go!"
            add_turn(pose, "Spine", pitch=-0.3 * ramp(t, go, go + 0.4) * (1 - ramp(t, go + 1.0, go + 2.0)))
        return pose

    eagle = make_eagle()
    shot.actor(eagle, person(e_path, extra=e_act, talk=talk("getaway", "BALDWIN")))
    shot.camera((-2.0, -12.5, 2.6), (-7.5, -1.0, 1.0), lens=28)
    shot.cut(4.2, 6.4, (-13.5, -9.5, 2.2), (-9.2, -3.5, 1.9), lens=26)
    shot.cut(6.4, 9.0, (-3.2, -6.2, 2.7), (-7.3, -3.5, 1.0), lens=30)
    shot.cut(9.0, 12.0, (-1.0, -7.2, 0.6), lambda t: car_at(t) + V((0, 0, 0.8)), lens=24)


def shot_pursuit(shot):
    """Highway chase: the convertible flat out, guard-rail posts flicking past the lens, Baldwin as top cover."""
    road_set()
    car_at = lambda t: V((-190 + 20 * t + 0.25 * t * t, -2.0, 0))
    car, eagle = car_ride(shot, car_at, 0.0)
    e_at = lambda t: car_at(t) + V((-1.5 + 1.2 * math.sin(0.8 * t), 2.2, 4.2 + 0.5 * math.sin(1.3 * t)))
    shot.actor(eagle, person(at=(0, 0, 0), extra=flying(e_at, 0.0, flap=4.0), talk=talk("pursuit", "BALDWIN")))
    shot.smoke(lambda t: car_at(t) - V((2.6, 0, -0.1)), 0.0, 16.0)
    geese = make_geese(6)
    for i, g in enumerate(geese):
        at = lambda t, i=i: V((-90 + 26 * t + 2 * (i % 3) - 2 * (i // 3), 14 + 2.2 * abs(i - 2.5), 22 + 0.3 * i))
        shot.actor(g, f2.flyer(at, 0.0, seed=0.2 * i))
    x0 = car_at(4.0).x
    shot.camera(lambda t: car_at(t) + V((6.5 - 0.4 * t, -1.6, 0.6)), lambda t: car_at(t) + V((0, 0, 0.9)), lens=28)
    shot.cut(2.8, 5.2, (x0 + 4.0, -6.4, 1.0), lambda t: car_at(t) + V((0, 0, 0.9)), lens=30)      # whip pan as it blasts by
    shot.cut(5.2, 8.0, lambda t: car_at(t) + V((-2.9, 0.0, 2.1)), lambda t: car_at(t) + V((10, 0, 1.4)), lens=24)
    shot.cut(8.0, 10.5, lambda t: e_at(t) + V((-3.5, 1.0, 1.4)), lambda t: car_at(t) + V((1.0, 0, 0.8)), lens=28)
    shot.cut(10.5, 12.8, lambda t: car_at(t) + V((-6.0, -2.2, 0.5)), lambda t: car_at(t) + V((4.0, 0, 1.0)), lens=24)
    shot.cut(12.8, 16.0, (car_at(14.4).x + 16, -15.0, 3.5), lambda t: car_at(t) + V((0, 0, 1.0)), lens=26)


def shot_road_north(shot):
    """Highway north. A sign: CANADA 5 km. Far ahead, a V of geese and one dangling President."""
    road_set()
    car_at = lambda t: V((-100 + 22 * t, -2.0, 0))
    car, eagle = car_ride(shot, car_at, 0.0)
    e_at = lambda t: car_at(t) + V((1 + math.sin(0.6 * t), 1.5, 5.0))
    shot.actor(eagle, person(at=(0, 0, 0), extra=flying(e_at, 0.0), talk=talk("road_north", "BALDWIN")))
    s = fs.Set()
    s.stick((150, -6.4, 0), (150, -6.4, 3.5), 0.08, 0.08, STEEL)
    s.box((150, -6.4, 3.6), (0.1, 3.0, 1.2), (0.1, 0.45, 0.2, 1))
    s.build("Sign")
    text("CANADA 5 km", (149.93, -6.4, 3.6), 0.4, PAPER, rot=(HALF, 0, -HALF))
    shot.camera(lambda t: car_at(t) + V((10 - 1.2 * t, -9, 2.5)), lambda t: car_at(t) + V((0, 0, 1.2)), lens=30)
    shot.cut(8.5, 12.0, lambda t: car_at(t) + V((-5.5, -2.0, 1.9)), lambda t: car_at(t) + V((40, 0, 8)), lens=30)


def shot_border(shot):
    """The border post. Officer Mapleton, a moose of the rules, would like to see some passports."""
    solids = road_set(border=True)
    barrier = make_barrier()
    K.mover(shot, barrier, V((2.0, -4.4, 1.0)), 0.0, roll=lambda t: 1.4 * ramp(t, 25.5, 27.0))
    stop = V((-2.0, -1.8, 0))
    car_at = lambda t: stop + V((-30 * (1 - ramp(t, 0, 4.0)) ** 2 + 30 * max(0.0, t - 27.0) ** 1.6, 0, 0))
    car, eagle = car_ride(shot, car_at, 0.0)
    where, hd = K.riding(car_at, 0.0, CAR_SEATS["back"])
    shot.actor(eagle, person(at=(0, 0, 0), talk=talk("border", "BALDWIN"), extra=f2.seated(
        lambda pose, t: pose.update(at=where(t) - V((0, 0, 0.05)), heading=0.0) or pose)))
    moose = make_moose()
    m_path = Path([(0, 4.5, -5.0, 0), (5.0, 4.5, -5.0, 0), (6.4, 2.4, -3.75, 0), (7.6, -1.6, -4.0, 0), (40, -1.6, -4.0, 0)])

    def m_act(pose, t):
        if t > 7.5:
            pose["heading"] = HALF
        sniff = pulse(t, 15.5, 18.0, 0.3)
        add_turn(pose, "Spine", pitch=0.35 * sniff)
        add_turn(pose, "Neck", yaw=0.3 * math.sin(6 * t) * sniff)
        stamp = pulse(t, 23.0, 24.0, 0.15)
        arm(pose, "R", fwd=0.9 + 0.5 * stamp, bend=1.2 - 1.0 * stamp)
        return pose

    shot.actor(moose, person(m_path, extra=m_act, talk=talk("border", "MOOSE")))
    clear("border Moose", m_path, solids, 0, 32)
    shot.camera((-9.0, -9.5, 2.4), lambda t: V((-1.5, -2.5, 1.2)), lens=30)
    shot.cut(8.0, 12.0, (0.6, -8.5, 2.2), (-1.0, -3.5, 2.0), lens=40)
    shot.cut(12.0, 16.0, (-2.2, 2.0, 1.8), (-2.0, -3.0, 1.4), lens=40)
    shot.cut(16.0, 20.0, (-0.5, -6.8, 1.6), (-2.6, -1.5, 1.1), lens=45)
    shot.cut(20.0, 24.0, (1.5, -2.0, 1.6), (-1.6, -4.5, 2.0), lens=40)
    shot.label("OFFICER MAPLETON", lambda t: m_path.at(t) + V((0, 0, 2.6)), 6.0, 10.0, character=True)


def shot_forest(shot):
    """On foot through the snowy woods (the car is out of gas). Goose prints. A feather. A sign: GOOSE LAKE."""
    s = fs.Set()
    K.snow_ground(s, 40, (-40, 60, -30, 40), keep=lambda x, y: abs(y) > 3)
    rng = random.Random(11)
    for _ in range(140):
        x, y = rng.uniform(-40, 70), rng.uniform(-40, 40)
        if abs(y) > 3.5:
            add_pine(s, x, y, rng.uniform(5, 10), True)
    for i in range(30):
        x = -10 + 1.2 * i
        for dx in (-0.1, 0.1, 0.0):
            s.box((x + dx * 2, 0.6 + 0.12 * (i % 2), 0.01), (0.25, 0.05, 0.01), (0.55, 0.62, 0.75, 1), 0.5 * (dx * 10))
    s.stick((22, -2.6, 0), (22, -2.6, 2.4), 0.07, 0.07, WOOD)
    s.box((22, -2.6, 2.2), (0.08, 2.0, 0.5), WOOD)
    keep = lambda x, y: not (-8.8 < y < -4.2 and -6 < x < 26) and (V((x, y, 0)) - V((24.5, 2.8, 0))).length > 3
    for _ in range(40):                                                         # birches
        x, y = rng.uniform(-30, 60), rng.choice((-1, 1)) * rng.uniform(4.5, 25)
        h = rng.uniform(4, 7)
        if not keep(x, y):
            continue
        s.stick((x, y, 0), (x + rng.uniform(-0.3, 0.3), y, h), 0.12, 0.07, (0.93, 0.92, 0.88, 1))
        for k in range(5):
            z = rng.uniform(0.5, h - 0.4)
            s.box((x, y, z), (0.27, 0.27, 0.05), (0.15, 0.15, 0.15, 1))
        for k in range(4):
            s.stick((x, y, h * 0.6 + 0.35 * k), (x + rng.uniform(-1, 1), y + rng.uniform(-1, 1), h * 0.7 + 0.4 * k), 0.04, 0.01, (0.3, 0.25, 0.2, 1))
    for _ in range(45):                                                         # snowy rocks
        x, y = rng.uniform(-20, 50), rng.choice((-1, 1)) * rng.uniform(3.2, 18)
        r = rng.uniform(0.3, 1.0)
        if not keep(x, y):
            continue
        s.ball((x, y, r * 0.4), (r, r * 0.8, r * 0.6), (0.45, 0.46, 0.5, 1))
        s.ball((x, y, r * 0.75), (r * 0.8, r * 0.65, r * 0.25), K.SNOW)
    for _ in range(14):                                                         # fallen logs and stumps
        x, y = rng.uniform(-20, 50), rng.choice((-1, 1)) * rng.uniform(3.5, 14)
        a = rng.uniform(0, PI)
        if not (keep(x, y) and keep(x + 3, y + 1) and keep(x + 2.5, y)):
            continue
        s.stick((x, y, 0.25), (x + 2.5 * math.cos(a), y + 2.5 * math.sin(a) * (0.4 if abs(y) < 5 else 1), 0.25), 0.25, 0.2, WOOD)
        s.stick((x + 3, y + 1, 0), (x + 3, y + 1, 0.45), 0.3, 0.28, (0.35, 0.22, 0.12, 1))
        s.stick((x + 3, y + 1, 0.45), (x + 3, y + 1, 0.5), 0.27, 0.27, K.SNOW)
    for _ in range(30):                                                         # bushes
        x, y = rng.uniform(-20, 50), rng.choice((-1, 1)) * rng.uniform(3.4, 16)
        if not keep(x, y):
            continue
        s.ball((x, y, 0.4), (0.8, 0.7, 0.5), (0.12, 0.3, 0.16, 1))
        s.ball((x, y, 0.75), (0.6, 0.5, 0.2), K.SNOW)
    s.build("Forest")
    text("GOOSE LAKE  ->", (21.95, -2.6, 2.2), 0.26, PAPER, rot=(HALF, 0, -HALF))
    K.polar_light("day")
    K.add_snow(shot, (-14, 34, -10, 10), 600, top=8.0)
    eagle, duck, dog = make_eagle(), make_duck(), make_dog()
    duck_disguise(duck)
    paths = {"dog": Path([(0, -8, 0.2, 0), (18, 16, 0.2, 0)]), "duck": Path([(0, -10, -1.0, 0), (18, 14, -1.0, 0)]),
             "eagle": Path([(0, -12, 1.2, 0), (18, 12, 1.2, 0)])}
    shot.actor(dog, K.turkey_actor(paths["dog"], talk=talk("forest", "DOG"), seed=0.2,
                                   look=lambda t: (0, -0.5 * pulse(t, 6, 9, 0.4))))
    shot.actor(duck, person(paths["duck"], waddle=0.15, talk=talk("forest", "QUACKERS")))
    shot.actor(eagle, person(paths["eagle"], talk=talk("forest", "BALDWIN")))
    shot.camera(lambda t: paths["dog"].at(t) + V((6.5, -6.5, 1.6)), lambda t: paths["dog"].at(t) + V((0, 0, 0.8)), lens=30)
    shot.cut(11.5, 16.0, (24.5, 2.8, 1.8), lambda t: paths["dog"].at(t).lerp(V((22, -2.6, 1.6)), 0.5) + V((0, 0, 0.6)), lens=28)


LAIR_CHAIR = V((0, 16.0, 0.31))


def lair_cast(shot, missile_launch=None):
    solids = lake_set()
    missile = make_missile()
    launch = missile_launch if missile_launch is not None else 999

    def m_at(t):
        k = max(0.0, t - launch)
        return V((-7.3, 16, 3.1)) + V((0.35, 0, 1.0)) * (2.5 * k ** 2)

    K.mover(shot, missile, m_at, 0.0, pitch=math.radians(70))
    if missile_launch is not None:
        shot.smoke(lambda t: m_at(t) - V((0.4, 0, 1.2)), missile_launch, missile_launch + 6)
    pres = make_president()
    chair = fs.Set()
    chair.box((0, 0, 0.45), (0.6, 0.6, 0.08), WOOD)
    chair.box((-0.28, 0, 0.9), (0.06, 0.6, 0.9), WOOD)
    for x in (-0.27, 0.27):
        for y in (-0.27, 0.27):
            chair.stick((x, y, 0), (x, y, 0.45), 0.03, 0.03, WOOD)
    c = chair.build("Chair")
    c.location = LAIR_CHAIR
    c.rotation_euler = (0, 0, -HALF)
    ropes = tm.Parts()
    for z in (1.0, 1.15):
        ring(ropes, (0.02, 0, z), 0.27, 0.32, 0.02, (0.75, 0.62, 0.4, 1), {"Spine": 1.0})
    rope = ropes.to_object("Ropes", pres, fs.paint_material())
    honk = make_honk()
    honk_remote(honk)
    case = make_briefcase()
    return solids, pres, rope, honk, case, missile


def shot_lair(shot):
    """Goose Lake. The President tied to a chair on the dock. Honk, the briefcase, the board counting down."""
    solids, pres, rope, honk, case, missile = lair_cast(shot)
    shot.actor(pres, person(at=LAIR_CHAIR + V((0.0, 0.0, -0.05)), heading=-HALF, talk=talk("lair", "PRESIDENT"),
                              extra=f2.seated(lambda pose, t: arm(pose, "R", fwd=-0.3, bend=0.3) or arm(pose, "L", fwd=-0.3, bend=0.3) or pose)))
    K.mover(shot, case, V((-2.0, 11.0, 0.96)))
    countdown(shot, 0.0, 59, V((-3.8, 9.38, 2.6)), 0.6)
    h_path = Path([(0, -1.0, 12.5, 0), (6, 3.0, 12.5, 0), (12, -1.0, 12.5, 0), (18, 3.0, 12.5, 0), (24, -1.0, 12.5, 0), (40, -1.0, 12.5, 0)])

    def h_act(pose, t):
        gloat = pulse(t, 8.0, 12.0, 0.4) + pulse(t, 20.0, 24.0, 0.4)
        arm(pose, "R", fwd=0.8 * gloat, out=0.8 * gloat)
        arm(pose, "L", fwd=0.8 * gloat, out=0.8 * gloat)
        if t > 24:
            pose["heading"] = -HALF
        return pose

    shot.actor(honk, person(h_path, extra=h_act, talk=talk("lair", "HONK")))
    geese = make_geese(6)
    for i, g in enumerate(geese):
        spot = V((-6 + 2.4 * i, 7.0 + (i % 2), 0))
        shot.actor(g, f2.bird_actor(at=spot, heading=-HALF + 0.3 * math.sin(i), seed=0.3 * i))
    eagle, duck, dog = make_eagle(), make_duck(), make_dog()
    duck_disguise(duck)
    peek = lambda base, start: (lambda pose, t: pose.update(at=base + V((0, 0, -0.45 + 0.4 * pulse(t, start, start + 4, 0.5) + 0.4 * pulse(t, start + 12, start + 18, 0.5)))) or pose)
    shot.actor(eagle, person(at=(-2.0, -1.4, 0), heading=HALF, talk=talk("lair", "BALDWIN"), extra=peek(V((-2.0, -1.4, 0)), 2.0)))
    shot.actor(duck, person(at=(0.0, -1.2, 0), heading=HALF, talk=talk("lair", "QUACKERS"), extra=peek(V((0.0, -1.2, 0.25)), 3.0)))
    shot.actor(dog, K.turkey_actor(at=(1.6, -1.2, 0), heading=HALF, talk=talk("lair", "DOG"), seed=0.4,
                                   extra=lambda pose, t: pose.update(at=V((1.6, -1.2, 0.25 + 0.25 * pulse(t, 4, 30, 0.5)))) or pose))
    clear("lair Honk", h_path, solids, 0, 32)
    shot.camera(lambda t: V((0.5 - 1.0 * ramp(t, 0, 32), -6.0, 2.4)), (0.5, 12, 1.5), lens=30)
    shot.cut(6.0, 12.0, (2.0, 8.5, 2.0), lambda t: h_path.at(t) + V((0, 0, 1.6)), lens=35)
    shot.cut(14.0, 18.0, (1.2, 12.6, 1.5), LAIR_CHAIR + V((0, 0, 1.2)), lens=40)
    shot.cut(26.0, 32.0, (0.5, -3.8, 1.2), (0.0, -1.2, 1.2), lens=35)
    shot.label("THE BRIEFCASE", (-2.0, 11.0, 1.2), 18.0, 22.0, character=True)


def shot_showdown(shot):
    """Charge! Baldwin takes the briefcase from the air, Quackers scatters the geese, Dog frees the President.
    Honk presses the button anyway. The missile goes."""
    solids, pres, rope, honk, case, missile = lair_cast(shot, missile_launch=21.0)
    K.show(shot, rope, None, 13.0)

    def p_act(pose, t):
        if t < 13.5:
            pose = f2.seated()(pose, t)
            arm(pose, "R", fwd=-0.3, bend=0.3)
            arm(pose, "L", fwd=-0.3, bend=0.3)
        else:
            arm(pose, "R", fwd=0.4, out=1.4, bend=0.3)
            arm(pose, "L", fwd=0.4, out=1.4, bend=0.3)
            pose["at"] = LAIR_CHAIR + V((0.8, -2.5 * ramp(t, 14, 18), 0)) - V((0, 0, 0.31 - 0.25))
        return pose

    shot.actor(pres, person(at=LAIR_CHAIR + V((0, 0, -0.05)), heading=-HALF, extra=p_act, talk=talk("showdown", "PRESIDENT")))
    e_at = lambda t: V((-2.0, -1.4, 0)).lerp(V((-2.0, 11.0, 1.4)), ramp(t, 2.0, 6.0)) + V((0, 0, 4 * pulse(t, 2.0, 6.0, 2.0))) \
        if t < 8 else V((-2.0, 11.0, 1.4)).lerp(V((-2, 4, 6)), ramp(t, 8, 12))
    eagle = make_eagle()
    shot.actor(eagle, person(at=(0, 0, 0), extra=flying(e_at, lambda t: HALF if t < 8 else -HALF), talk=talk("showdown", "BALDWIN")))
    K.mover(shot, case, lambda t: V((-2.0, 11.0, 0.96)) if t < 6.0 else e_at(t) + V((0.2, 0, 0.2)))
    duck, dog = make_duck(), make_dog()
    duck_disguise(duck)
    d_path = Path([(0, 0.0, -1.2, 0), (1.0, 0.0, -1.2, 0), (2.2, 2.0, 0.9, 0), (5.0, 2.0, 7.5, 0), (8.0, -3.0, 7.5, 0), (40, -3.0, 7.5, 0)])
    shot.actor(duck, person(d_path, waddle=0.2, talk=talk("showdown", "QUACKERS"),
                              extra=lambda pose, t: arm(pose, "R", fwd=1.0, out=1.0 * pulse(t, 4, 9, 0.3), bend=0.5) or pose))
    dog_path = Path([(0, 1.6, -1.2, 0), (1.0, 1.6, -1.2, 0), (2.5, 3.0, 1.2, 0), (6.0, 1.6, 7.6, 0.31), (9.0, 0.9, 15.0, 0.31), (40, 0.9, 15.0, 0.31)])
    shot.actor(dog, K.turkey_actor(dog_path, talk=talk("showdown", "DOG"), seed=0.4,
                                   extra=lambda pose, t: (f1.turkey_present(pose, 0.7 * pulse(t, 10, 13, 0.3)) or pose.update(heading=PI) or pose) if t > 9 else pose))
    geese = make_geese(6)
    for i, g in enumerate(geese):
        spot = V((-6 + 2.4 * i, 7.0 + (i % 2), 0))
        up = lambda t, spot=spot, i=i: spot + V((3 * (i - 2.5) * ramp(t, 4.5, 8), 25 * ramp(t, 4.5, 9), 12 * ramp(t, 4.5, 9)))
        shot.actor(g, f2.then(f2.bird_actor(at=spot, heading=-HALF, seed=0.3 * i, startle=4.0),
                              f2.flyer(up, lambda t, up=up: aim(up(t - 0.1), up(t + 0.1)), seed=0.2 * i), 4.6))
    h_at = V((1.0, 11.0, 0))

    def h_act(pose, t):
        pose["heading"] = -HALF + 0.8 * ramp(t, 6, 7)
        press = pulse(t, 17.5, 21.0, 0.3)
        arm(pose, "R", fwd=1.4 * press, bend=0.3)
        slip = ramp(t, 24.0, 24.6)
        pose["at"] = h_at + V((0, 0.8 * slip, 0))
        add_turn(pose, "Hips", pitch=-1.45 * slip)
        pose["lift"] = 0.25 * slip
        return pose

    shot.actor(honk, person(at=h_at, heading=-HALF, extra=h_act, talk=talk("showdown", "HONK")))
    shot.camera(lambda t: V((6.0, -4.0, 2.6)), lambda t: V((0, 8, 1.6)), lens=26)
    shot.cut(2.0, 6.0, (-6.0, 6.0, 2.0), lambda t: e_at(t), lens=30)
    shot.cut(10.0, 14.0, (3.0, 12.6, 1.4), LAIR_CHAIR + V((0, 0, 0.9)), lens=35)
    shot.cut(17.0, 21.0, (3.2, 9.0, 1.7), h_at + V((0, 0, 1.6)), lens=40)
    shot.cut(21.0, 25.0, (2.0, 2.0, 2.0), lambda t: V((-7, 16, 4)) + V((0.35, 0, 1.0)) * (2.5 * max(0, t - 21) ** 2), lens=26)


def shot_missile(shot):
    """The missile arcs in over the Duck Conservatory. Baldwin catches it and steers it straight up. Fireworks."""
    R = conservatory_set()
    missile = make_missile()
    grab = 10.0

    def m_at(t):
        if t < grab:
            k = t / grab
            return V((-60 + 58 * k, 30 - 26 * k, 40 - 22 * k))
        k = t - grab
        return V((-2, 4, 18)) + V((0.3 * k, 0, 1.0 * k + 3.0 * k ** 2))

    def m_pitch(t):
        return math.radians(-20) if t < grab else math.radians(-20 + 110 * ramp(t, grab, grab + 1.5))

    K.mover(shot, missile, m_at, lambda t: aim(m_at(t - 0.1), m_at(t + 0.1)) if t < grab else 0.0, pitch=m_pitch)
    shot.smoke(lambda t: m_at(t) - V((1.6, 0, 0)), 0.0, 20.0)
    eagle = make_eagle()
    e_at = lambda t: (V((30, -20, 10)).lerp(m_at(grab) + V((0.5, 0, 0.8)), ramp(t, 3.0, grab)) if t < grab else m_at(t) + V((0.5, 0, 0.8)))
    shot.actor(eagle, person(at=(0, 0, 0), extra=flying(e_at, lambda t: aim(e_at(t - 0.1), e_at(t + 0.1)) if t < grab else PI),
                               talk=talk("missile", "BALDWIN")))
    for i in range(6):
        shot.poof(V((-2 + 0.3 * 7, 4, 18 + 7 + 3 * 49)) * 0 + V((-0.5 + 5 * math.cos(i), 4 + 3 * math.sin(i), 34 + 3 * (i % 3))),
                  16.5 + 0.4 * i, count=14, size=1.2, reach=8.0, colour=(RED, YELLOW, PAPER, (0.3, 0.6, 1, 1))[i % 4])
    ducks = make_ducklings(6)
    for i, d in enumerate(ducks):
        spot = V((-2.5 + i, -6.0, 0))
        shot.actor(d, K.turkey_actor(at=spot, heading=HALF, seed=0.2 * i, startle=4.0 + 0.1 * i,
                                     look=lambda t: (0, 0.9 * ramp(t, 4, 6)),
                                     extra=lambda pose, t, i=i: pose.update(lift=0.15 * abs(math.sin(7 * t + i)) * ramp(t, 17, 18)) or pose))
    shot.camera(lambda t: m_at(t) + V((7, -16, 1.0)) if t < 10.5 else V((0, -34, 5)), lambda t: m_at(t) if t < 10.5 else V((0, 0, 18)), lens=22)
    shot.cut(6.0, 10.5, lambda t: e_at(t) + V((-6, -6, 1.5)), lambda t: e_at(t), lens=35)
    shot.cut(10.5, 13.5, (6, -10, 14), lambda t: m_at(t), lens=30)


def shot_medals(shot):
    """Back on the lawn. Medals for the not-so-secret service. Honk, cuffed, in the custody of a moose."""
    solids, people = speech_cast(shot)
    for i, (p, spot) in enumerate(people):
        shot.actor(p, guest(i, spot, cheer=(0.0, 30), rise=0.0))
    pres = make_president()
    p_path = Path([(0, -1.0, 9.0, 0.9), (4, -1.0, 9.0, 0.9), (6, -2.0, 8.4, 0.9), (12, 0.0, 8.4, 0.9), (16, 2.0, 8.4, 0.9), (40, 2.0, 8.4, 0.9)])

    def p_act(pose, t):
        pin = pulse(t, 5.5, 7.0, 0.3) + pulse(t, 10.5, 12.0, 0.3) + pulse(t, 15.5, 17.0, 0.3)
        arm(pose, "R", fwd=1.2 * pin, bend=0.6 * pin)
        if t > 5.0:
            pose["heading"] = HALF
        return pose

    shot.actor(pres, person(p_path, extra=p_act, talk=talk("medals", "PRESIDENT")))
    eagle, duck, dog = make_eagle(), make_duck(), make_dog()
    medal = lambda arm_, at, w: (lambda kit: (kit.blob(at, (0.02, 0.05, 0.05), K.GOLD, w), kit.limb((at[0], -0.04, at[2] + 0.04), (at[0] - 0.02, 0, at[2] + 0.16), 0.01, 0.01, RED, w),
                                              kit.limb((at[0], 0.04, at[2] + 0.04), (at[0] - 0.02, 0, at[2] + 0.16), 0.01, 0.01, RED, w), kit.to_object("Medal", arm_, fs.paint_material()))[-1])(tm.Parts())
    for who, at, w, when in ((eagle, (0.3, 0, 1.18), {"Chest": 1.0}, 6.2), (duck, (0.30, 0, 1.0), {"Spine": 1.0}, 11.2), (dog, (0.48, 0, 0.98), {"Body": 1.0}, 16.2)):
        K.show(shot, medal(who, at, w), when)
    for who, x in ((eagle, -2.0), (duck, 0.0), (dog, 2.0)):
        spot = V((x, 7.6, 0.9))
        if who is dog:
            shot.actor(dog, K.turkey_actor(at=spot, heading=-HALF, talk=talk("medals", "DOG"), seed=0.4,
                                           extra=lambda pose, t: f1.turkey_present(pose, 0.6 * pulse(t, 17, 20, 0.3)) or pose))
        else:
            name = "BALDWIN" if who is eagle else "QUACKERS"
            shot.actor(who, person(at=spot, heading=-HALF, talk=talk("medals", name),
                                     extra=lambda pose, t, x=x: arm(pose, "R", fwd=0.6 * pulse(t, 19, 23, 0.3), out=0.9 * pulse(t, 19, 23, 0.3), bend=2.2 * pulse(t, 19, 23, 0.3)) or pose))
    moose, honk = make_moose(), make_honk()
    m_path = Path([(0, -18, 2.0, 0), (24, -8, 2.0, 0)])
    h_path = m_path.after(0.0, dy=-1.1)
    shot.actor(moose, person(m_path, talk=talk("medals", "MOOSE")))
    shot.actor(honk, person(h_path, talk=talk("medals", "HONK"),
                              extra=lambda pose, t: arm(pose, "R", fwd=0.8, out=0.2, bend=0.4) or arm(pose, "L", fwd=0.8, out=0.2, bend=0.4) or pose))
    shot.camera(lambda t: V((1.0 * math.sin(0.1 * t), -6 + 1.5 * ramp(t, 0, 24), 2.8)), (0, 8.4, 1.9), lens=32)
    shot.cut(18.0, 22.0, (-9.0, -3.0, 1.8), lambda t: m_path.at(t) + V((0, -0.5, 1.4)), lens=35)
    shot.poof(V((0, 8, 4)), 21.0, count=16, size=0.5, reach=4.0, colour=YELLOW)


def shot_stinger(shot):
    """At the conservatory, the ducklings line up behind Quackers. Every one in a tiny moustache."""
    conservatory_set()
    duck = make_duck()
    duck_disguise(duck)
    lead = Path([(0, -6, -14.5, 0), (12, 4, -14.5, 0)])
    shot.actor(duck, person(lead, waddle=0.2, talk=talk("stinger", "QUACKERS")))
    ducks = make_ducklings(5)
    for i, d in enumerate(ducks):
        kit = tm.Parts()
        for side, _ in SIDES:
            kit.blob((0.76, 0.05 * side, 1.22), (0.03, 0.07, 0.02), (0.25, 0.14, 0.06, 1), {"Head": 1.0})
        kit.to_object("Tache", d, fs.paint_material())
        shot.actor(d, K.turkey_actor(lead.after(0.7 * (i + 1)), seed=0.2 * i))
    shot.camera(lambda t: V((lead.at(t).x + 2.5, -19.5, 1.2)), lambda t: lead.at(t) + V((-1.5, 0, 0.6)), lens=32)


def shot_credits(shot):
    lawn_set()
    eagle, duck, dog, pres = make_eagle(), make_duck(), make_dog(), make_president()
    duck_disguise(duck)
    for who, x in ((eagle, -2.0), (duck, -0.7), (pres, 0.7)):
        shot.actor(who, person(at=(x, 7.6, 0.9), heading=-HALF,
                                 extra=lambda pose, t, x=x: arm(pose, "R", fwd=0.4, out=1.3 + 0.25 * math.sin(4 * t + x)) or pose))
    shot.actor(dog, K.turkey_actor(at=(2.0, 7.6, 0.9), heading=-HALF, extra=lambda pose, t: pose.update(lift=0.2 * abs(math.sin(3 * t))) or pose))
    shot.camera(lambda t: V((0, -4 - 0.5 * t, 2.2 + 0.1 * t)), (0, 8, 1.8), lens=32)
    lines = [("SECRET AGENT TURKEY 4", "NOT SO SECRET SERVICE"), ("Directed by", f1.DIRECTOR), ("Dog", "as himself"),
             ("Agent Baldwin", "a bald eagle"), ("Agent Quackers", "a mallard, in disguise"), ("President Bigsby", "kidnapped, briefly"),
             ("Commander Honk", "and his squadron"), ("Officer Mapleton", "border services"), ("No ducks were harmed", "THE END")]
    for i, (a, b) in enumerate(lines):
        shot.caption(a, 1 + 2.3 * i, 3.2 + 2.3 * i, y=0.32, size=0.08, colour=YELLOW, keep=True)
        shot.caption(b, 1.3 + 2.3 * i, 3.2 + 2.3 * i, y=0.2, size=0.06, colour=PAPER, keep=True)


# ============================================================ new shots (9-minute cut) ==
def make_binoculars(eagle):
    """Field glasses on Baldwin's face, weighted to the head so they follow every glance."""
    kit = tm.Parts()
    head = {"Head": 1.0}
    for side, _ in SIDES:
        kit.limb((0.20, 0.055 * side, 1.63), (0.33, 0.055 * side, 1.63), 0.045, 0.05, BLACK, head)
        kit.blob((0.335, 0.055 * side, 1.63), (0.01, 0.04, 0.04), GLASS, head)
    kit.limb((0.25, -0.05, 1.63), (0.25, 0.05, 1.63), 0.015, 0.015, STEEL, head)
    return kit.to_object("Binoculars", eagle, fs.paint_material())


def make_broom():
    s = fs.Set()
    s.stick((0, 0, 0.05), (0, 0, 1.1), 0.02, 0.02, WOOD)
    s.box((0, 0, 0.06), (0.08, 0.36, 0.12), (0.85, 0.7, 0.3, 1), taper=(1.0, 0.6))
    return s.build("Broom")


def make_bread():
    s = fs.Set()
    s.ball((0, 0, 0), (0.32, 0.2, 0.17), (0.80, 0.55, 0.25, 1))
    for k in (-1, 0, 1):
        s.box((0.12 * k, 0, 0.15), (0.04, 0.18, 0.03), (0.95, 0.85, 0.6, 1), 0.4)
    return s.build("BreadBomb")


def lob(a, b, t, t0, t1):
    """A dropped object: from a at t0 to b at t1, speeding up as it falls."""
    k = ramp(t, t0, t1)
    p = a.lerp(b, k)
    p.z = a.z + (b.z - a.z) * k * k
    return p


def ground_or_air(ground, air, switch, ease=0.3):
    """Ground pose, then the flying one from `switch`, with the body pose cross-faded over `ease` seconds
    (position and heading follow the flight from the switch) so legs and wings don't snap."""
    def pose_at(t):
        if t < switch:
            return ground(t)
        a = air(t)
        k = ramp(t, switch, switch + ease)
        if k >= 1.0:
            return a
        g = ground(switch)
        out = fs.blend({k2: v for k2, v in g.items() if isinstance(v, tuple)}, {k2: v for k2, v in a.items() if isinstance(v, tuple)}, k)
        return dict(a, **out)
    return pose_at


def shot_sweep(shot):
    """Six a.m. on the empty lawn. Quackers checks every chair, Dog tests the microphone from behind a podium
    taller than he is, Baldwin glasses the roof - where a 'pigeon' with a sign round its neck is taking notes."""
    lawn_set()
    s = fs.Set()
    spots = [V((-6.3 + 12.6 * c / 7 + (0.35 if r % 2 else 0), 3.0 - 1.5 * r, 0)) for r in range(3) for c in range(8)]
    add_chairs(s, spots)
    s.build("Chairs")
    K.mover(shot, make_car(), PARKED, 0.0)
    for i, (x, y) in enumerate(((5.8, 6.4), (-3.0, 14.5))):                       # the day shift, already posted
        shot.actor(fs.make_agent(), person(at=(x, y, 0), heading=-HALF + 0.4 * i))
    # Quackers: along the aisle between rows one and two, a peek under every chair
    chairs_x = [-6.3 + 12.6 * c / 7 for c in range(8)]
    d_path = Path([(0, 8.0, 2.25, 0), (2.0, 7.2, 2.25, 0)] + [(2.0 + 2.2 * (7 - c) + 1.2, x, 2.25, 0) for c, x in reversed(list(enumerate(chairs_x)))]
                  + [(22.0, -7.4, 2.25, 0), (26.0, -7.4, 0.75, 0), (34.0, 4.0, 0.75, 0)])

    def d_act(pose, t):
        peek = max([pulse(t, 2.0 + 2.2 * k + 0.2, 2.0 + 2.2 * k + 1.3, 0.25) for k in range(8)] + [pulse(t, 26.5 + 1.0 * k, 27.3 + 1.0 * k, 0.2) for k in range(7)])
        add_turn(pose, "Spine", pitch=0.75 * peek)
        add_turn(pose, "Neck", pitch=0.4 * peek)
        thumbs = pulse(t, 31.0, 33.5, 0.3)
        arm(pose, "R", fwd=0.6 * thumbs, out=1.4 * thumbs, bend=1.2 * thumbs)
        return pose

    duck = make_duck()
    duck_disguise(duck)
    shot.actor(duck, person(d_path, waddle=0.18, extra=d_act, talk=talk("sweep", "QUACKERS")))
    # Dog behind the podium: only his head shows, so he hops to be seen
    dog = make_dog()
    spot = V((0, 8.95, 0.9))

    def dog_act(pose, t):
        hopping = pulse(t, 12.0, 16.5, 0.2)
        pose["lift"] = 0.35 * abs(math.sin(5.5 * t)) * hopping
        f1.turkey_present(pose, 0.8 * pulse(t, 22.5, 25.0, 0.3))
        return pose

    shot.actor(dog, K.turkey_actor(at=spot, heading=-HALF, extra=dog_act, talk=talk("sweep", "DOG"), seed=0.6,
                                   look=lambda t: (0.4 * math.sin(0.5 * t) * (1 - pulse(t, 17, 30, 0.6)), 0.5 * pulse(t, 17, 30, 0.6))))
    # Baldwin on the stage with field glasses
    eagle = make_eagle()
    make_binoculars(eagle)
    e_at = V((3.6, 9.6, 0.9))

    def e_act(pose, t):
        up = 1 - pulse(t, 27.6, 31.0, 0.4)
        for side in ("R", "L"):
            arm(pose, side, fwd=1.45 * up, out=0.2 * up, bend=1.9 * up)
        roof = pulse(t, 16.5, 28.0, 0.6)
        add_turn(pose, "Head", yaw=(0.9 * math.sin(0.35 * t)) * (1 - roof), pitch=-0.3 * roof)
        pose["heading"] = (-HALF + 0.9) * (1 - roof) + (HALF - 0.1) * roof
        point = pulse(t, 28.0, 31.0, 0.3)
        arm(pose, "L", fwd=1.5 * point, out=0.3 * point)
        return pose

    shot.actor(eagle, person(at=e_at, heading=-HALF + 0.9, extra=e_act, talk=talk("sweep", "BALDWIN")))
    # The "pigeon": a goose behind the roof balustrade, a PIGEON sign round its neck
    spy = make_geese(1)[0]
    spy.scale = (0.6,) * 3
    roof = V((6.0, 34.5, 12.5))
    lift = lambda t: 0.75 * min(1.0, pulse(t, 3.0, 10.0, 0.5) + pulse(t, 16.0, 27.8, 0.5) + ramp(t, 27.6, 27.8))
    sit = K.turkey_actor(at=roof, heading=-HALF, seed=0.9, talk=talk("sweep", "GOOSE"),
                         look=lambda t: (0.5 * math.sin(0.8 * t), -0.3),
                         extra=lambda pose, t: pose.update(at=roof + V((0, 0, lift(t) - 0.75)), tail_fold=1.0) or pose)
    away = lambda t: roof + V((-2.0 * (t - 27.8), 9.0 * (t - 27.8), 2.4 * (t - 27.8) + 1.0))
    fly = f2.flyer(away, lambda t: aim(away(t - 0.1), away(t + 0.1)), seed=0.4)
    shot.actor(spy, ground_or_air(sit, fly, 27.8))
    sign = text("PIGEON", (0, 0, 0), 0.22, INK)
    board = fs.Set()
    board.box((0, 0.02, 0.1), (0.9, 0.03, 0.38), PAPER)
    card = board.build("PigeonCard")
    sign_at = lambda t: roof + V((0, -0.55, lift(t) - 0.75 + 0.55)) if t < 27.8 else roof + V((0, -0.55, max(0.0, 0.55 - 6 * (t - 27.8) ** 2)))
    K.mover(shot, sign, lambda t: sign_at(t) + V((-0.33, -0.03, 0.02)), 0.0, roll=lambda t: HALF - (0.0 if t < 27.8 else 1.2 * ramp(t, 27.8, 28.3)))
    K.mover(shot, card, sign_at, 0.0, roll=lambda t: 0.0 if t < 27.8 else -1.2 * ramp(t, 27.8, 28.3))
    shot.camera(lambda t: V((1.5 * math.sin(0.08 * t), -15 + 2.5 * ramp(t, 0, 6), 4.2)), (0, 14, 4.5), lens=26)
    shot.cut(5.5, 12.0, lambda t: d_path.at(t) + V((1.6, -4.2, 1.3)), lambda t: d_path.at(t) + V((0, 0, 0.5)), lens=32)
    shot.cut(12.0, 16.8, (0.4, 4.6, 1.7), (0, 8.6, 2.0), lens=38)
    shot.cut(16.8, 19.6, (2.4, 12.4, 2.4), e_at + V((0, 0, 1.6)), lens=40)
    shot.cut(19.6, 22.4, (3.8, 9.0, 2.6), roof + V((0, 0, 0.6)), lens=95)
    shot.cut(22.4, 25.6, (1.4, 5.0, 1.6), spot + V((0, 0, 1.0)), lens=35)
    shot.cut(25.6, 30.0, (4.6, 14.0, 4.0), lambda t: (roof if t < 27.8 else away(t)) + V((0, 0, 0.5)), lens=55)
    shot.cut(30.0, 34.0, lambda t: d_path.at(t) + V((2.0, -4.6, 1.5)), lambda t: d_path.at(t) + V((0, 0, 0.6)), lens=30)
    shot.label("A PIGEON", roof + V((0, 0, 1.6)), 20.0, 22.4, character=True)


def shot_in_flight(shot):
    """High over the highway: the geese haul the President north, Honk alongside. The President bargains,
    loses, and quietly kicks off a shoe - which drops into the back seat of a convertible far below."""
    road_set()
    F = lambda t: V((-60 + 9 * t, 6.0, 26.0 + 0.6 * math.sin(0.5 * t)))
    pres_at = lambda t: F(t) + V((0.2 * math.sin(1.1 * t), 0, -2.2 + 0.15 * math.sin(1.7 * t)))
    pres = make_president()
    drop = 24.0

    def pres_act(pose, t):
        kick = math.sin(4 * t) * (0.4 + 0.6 * pulse(t, 22.5, 24.5, 0.3))
        for side in ("L", "R"):
            arm(pose, side, fwd=0.3, out=1.75, bend=0.4)
        pose["Thigh_L"] = (0.35 * kick, 0, 0)
        pose["Thigh_R"] = (-0.35 * kick, 0, 0)
        pose["at"] = pres_at(t)
        plead = pulse(t, 4.5, 8.0, 0.4) + pulse(t, 13.0, 16.5, 0.4)
        pose["heading"] = 0.0 - 0.9 * min(1.0, plead)
        add_turn(pose, "Head", pitch=0.5 * pulse(t, 22.0, 26.0, 0.4))
        return pose

    shot.actor(pres, person(at=(0, 0, 0), extra=pres_act, talk=talk("in_flight", "PRESIDENT")))
    geese = make_geese(10)
    for i, g in enumerate(geese):
        a = 2 * PI * i / len(geese)
        off = V((0.9 * math.cos(a), 0.7 * math.sin(a), -0.4 + 0.3 * (i % 3)))
        shot.actor(g, f2.flyer(lambda t, off=off, i=i: pres_at(t) + off + V((0, 0, 0.15 * math.sin(3 * t + i))), 0.0, seed=0.13 * i))
    escorts = make_geese(6)
    for i, g in enumerate(escorts):
        k = i // 2 + 1
        off = V((-2.2 * k, 2.0 * k * (1 if i % 2 else -1) + 0.0, 0.6 * k))
        shot.actor(g, f2.flyer(lambda t, off=off, i=i: F(t) + off + V((0, 0, 0.3 * math.sin(1.4 * t + i))), 0.0, seed=0.31 * i))
    case = make_briefcase()
    K.mover(shot, case, lambda t: F(t) + V((-2.2, -2.0, 0.05 + 0.3 * math.sin(1.4 * t))))
    honk = make_honk()
    h_at = lambda t: F(t) + V((0.6 + 0.5 * math.sin(0.4 * t), -3.2, 0.2 + 0.3 * math.sin(0.9 * t)))

    def h_extra(pose, t):
        laugh = pulse(t, 17.5, 20.5, 0.3)
        add_turn(pose, "Neck", pitch=0.4 * laugh * math.sin(14 * t))
        add_turn(pose, "Head", yaw=0.9 * pulse(t, 5.0, 21.0, 0.6))
        return pose

    shot.actor(honk, person(at=(0, 0, 0), extra=flying(h_at, 0.0, flap=2.6, extra=h_extra), talk=talk("in_flight", "HONK")))
    # The shoe
    shoe = fs.Set()
    shoe.ball((0, 0, 0), (0.16, 0.07, 0.06), BLACK)
    shoe.box((-0.07, 0, -0.04), (0.08, 0.1, 0.04), BLACK)
    shoe_obj = shoe.build("Loafer")
    land = 26.4
    car_at = lambda t: V((F(land).x + 1.5 + 21 * (t - land), -2.0, 0))
    seat = lambda t: car_at(t) + V(CAR_SEATS["back"]) + V((0, 0.2, 0.25))
    foot = lambda t: pres_at(t) + V((0.05, 0.11, 0.08))
    shoe_at = lambda t: foot(t) if t < drop else (lob(foot(drop), seat(land), t, drop, land) if t < land else seat(t))
    K.mover(shot, shoe_obj, shoe_at, 0.0, roll=lambda t: 0.0 if t < drop else 6.0 * ramp(t, drop, land))
    car, eagle = car_ride(shot, car_at, 0.0)
    e_at = lambda t: car_at(t) + V((-1.0 + math.sin(0.7 * t), 2.0, 4.0 + 0.4 * math.sin(1.2 * t)))
    shot.actor(eagle, person(at=(0, 0, 0), extra=flying(e_at, 0.0, flap=3.6), talk=talk("in_flight", "BALDWIN")))
    shot.smoke(lambda t: car_at(t) - V((2.6, 0, -0.1)), 24.0, 36.0)
    shot.camera(lambda t: F(t) + V((6.0 - 0.3 * t, -17.0, 1.5)), lambda t: F(t) + V((0, 0, -0.8)), lens=30)
    shot.cut(4.5, 9.0, lambda t: F(t) + V((3.2, -4.6, -1.6)), lambda t: pres_at(t) + V((0, 0, 1.1)), lens=32)
    shot.cut(9.0, 13.0, lambda t: F(t) + V((4.0, -6.0, 0.9)), lambda t: h_at(t) + V((0, 0, 1.2)), lens=36)
    shot.cut(13.0, 17.5, lambda t: F(t) + V((3.2, -4.6, -1.6)), lambda t: pres_at(t) + V((0, 0, 1.1)), lens=32)
    shot.cut(17.5, 22.0, lambda t: F(t) + V((4.0, -6.0, 0.9)), lambda t: h_at(t) + V((0, 0, 1.2)), lens=36)
    shot.cut(22.0, 24.4, lambda t: pres_at(t) + V((1.8, -2.4, -1.4)), lambda t: foot(t), lens=40)
    shot.cut(24.4, 26.6, lambda t: foot(drop) + V((6.0, -9.0, -12.0)), shoe_at, lens=30)
    shot.cut(26.6, 36.0, lambda t: car_at(t) + V((4.2, -3.6, 1.8)), lambda t: car_at(t) + V((-0.8, 0, 0.9)), lens=30)


def shot_bread_bombs(shot):
    """Honk's rear guard bombs the convertible with frozen bread rolls. Quackers swerves, Baldwin dives on the
    geese and scatters them into the pines."""
    road_set()
    weave = lambda t: 1.4 * math.sin(1.3 * (t - 3.0)) * pulse(t, 3.0, 18.0, 1.0)
    car_at = lambda t: V((-170 + 21 * t, -2.0 + weave(t), 0))
    car_hd = lambda t: aim(car_at(t - 0.05), car_at(t + 0.05))
    car, eagle = car_ride(shot, car_at, car_hd)
    shot.smoke(lambda t: car_at(t) - V((2.6, 0, -0.1)), 0.0, 34.0)
    hit = [19.4, 20.2, 21.0, 21.8]
    geese = make_geese(4)
    lead = lambda t, i: car_at(t) + V((14 + 2.5 * (i % 2), 3.2 * (i - 1.5), 9.0 + 0.6 * math.sin(1.5 * t + i)))
    for i, g in enumerate(geese):
        h = hit[i]
        side = 1 if i % 2 else -1

        def at(t, i=i, h=h, side=side):
            if t < h:
                return lead(t, i)
            k = t - h
            return lead(h, i) + V((12 * k, side * 9 * k, -3.0 * k * k))

        def hd(t, i=i, h=h):
            return 0.0 if t < h else 0.0 + 7.0 * (t - h)

        shot.actor(g, f2.flyer(at, hd, seed=0.21 * i))
        shot.poof(at(h + 1.6), h + 1.6, count=10, size=0.7, reach=2.0, colour=GOOSE_PALE)
    drops = [4.0, 6.0, 8.0, 10.0, 12.0, 14.0, 16.0]
    for n, d in enumerate(drops):
        bread = make_bread()
        side = 1 if n % 2 else -1
        a = lead(d, n % 4)
        b = car_at(d + 1.5) + V((1.5, side * 2.4, 0.15))
        K.mover(shot, bread, lambda t, a=a, b=b, d=d: lob(a, b, t, d, d + 1.5) if d <= t < d + 1.5 else (V((0, 0, -60)) if t < d else b),
                spin=lambda t, d=d: 9.0 * max(0.0, t - d))
        shot.poof(b, d + 1.5, count=12, size=0.8, reach=2.4, colour=(0.9, 0.85, 0.7, 1))
    e_at = lambda t: (car_at(t) + V((-3.0, 2.5, 6.0)) if t < 15.0 else
                      (car_at(t) + V((-3.0, 2.5, 6.0))).lerp(lead(19.0, 1.5) + V((-1, 0, 2.5)), ramp(t, 15.0, 19.0)) if t < 19.0 else
                      lead(t, 1.5) + V((-1 + 2 * math.sin(2 * t), 0, 2.5 - 0.5 * ramp(t, 19, 22))) if t < 23.0 else
                      (lead(23.0, 1.5) + V((-1 + 2 * math.sin(46), 0, 2.0))).lerp(car_at(t) + V((-0.5, 2.6, 3.4)), ramp(t, 23.0, 26.0)))
    shot.actor(eagle, person(at=(0, 0, 0), extra=flying(e_at, lambda t: aim(e_at(t - 0.1), e_at(t + 0.1)) if 14 < t < 26 else 0.0, flap=4.2),
                               talk=talk("bread_bombs", "BALDWIN")))
    shot.camera(lambda t: car_at(t) + V((7.0, -1.8, 0.7)), lambda t: car_at(t) + V((0, 0, 1.0)), lens=26)
    shot.cut(3.0, 6.0, lambda t: car_at(t) + V((-2.8, 0.0, 2.0)), lambda t: lead(t, 1.5), lens=26)
    shot.cut(6.0, 10.0, lambda t: car_at(t) + V((16.0, -9.0, 4.0)), lambda t: car_at(t) + V((0, 0, 1.0)), lens=30)
    shot.cut(10.0, 14.0, lambda t: car_at(t) + V((-6.5, -2.4, 0.9)), lambda t: car_at(t) + V((6.0, 0, 1.6)), lens=26)
    shot.cut(14.0, 19.0, lambda t: e_at(t) + V((-4.0, -2.0, 1.2)), lambda t: e_at(t) + V((3.0, 0, -0.5)), lens=30)
    shot.cut(19.0, 23.5, lambda t: lead(19.0, 1.5) + V((-9.0, -12.0, 2.0)) + (car_at(t) - car_at(19.0)), lambda t: lead(t, 1.5), lens=34)
    shot.cut(23.5, 34.0, lambda t: car_at(t) + V((5.2, -3.4, 1.8)), lambda t: car_at(t) + V((-0.5, 0, 1.3)), lens=30)


def shot_sneak(shot):
    """Goose Lake. A goose sentry on patrol. Quackers slips on the ice, slides to the sentry's feet and plays
    decoy. It works. The team reaches the bushes and sees the HQ, the missile and the board."""
    lake_set()
    cover = fs.Set()
    cover.ball((-4.3, -14.2, 0.5), (1.3, 0.7, 0.75), (0.45, 0.46, 0.5, 1))                    # the rock they hide behind
    cover.ball((-4.3, -14.2, 1.0), (1.1, 0.6, 0.3), K.SNOW)
    cover.ball((-0.2, -9.6, 0.015), (1.6, 1.0, 0.02), K.ICE)                                   # the icy patch
    for k in range(6):
        cover.stick((-6 + 2.4 * k, -7.0, 0), (-6 + 2.4 * k, -7.0, 0.9), 0.05, 0.05, WOOD)      # sentry fence posts
    cover.build("Cover")
    sentry = make_geese(1)[0]
    sentry.scale = (0.55,) * 3
    s_path = Path([(0, 6.0, -8.0, 0), (6.5, -5.5, -8.0, 0), (7.5, -5.5, -8.0, 0), (14.5, 3.4, -8.0, 0),
                   (22.5, 3.4, -8.0, 0), (31.0, 15.0, -8.0, 0), (40, 15.0, -8.0, 0)])

    def s_extra(pose, t):
        pose["tail_fold"] = 1.0
        if 15.0 <= t < 22.5:
            pose["heading"] = PI * ramp(t, 15.0, 15.6) - PI * ramp(t, 22.0, 22.5)
        return pose

    shot.actor(sentry, K.turkey_actor(s_path, extra=s_extra, seed=0.8, talk=talk("sneak", "GOOSE"), startle=15.2,
                                      look=lambda t: (0.6 * math.sin(0.9 * t) * (1 - pulse(t, 15.5, 22.0, 0.4)), -0.7 * pulse(t, 16.0, 21.5, 0.4))))
    eagle, duck, dog = make_eagle(), make_duck(), make_dog()
    duck_disguise(duck)
    crouch_walk = lambda pose, t, a, b: add_turn(pose, "Spine", pitch=0.45 * pulse(t, a, b, 0.4))
    e_path = Path([(0, -5.5, -19.0, 0), (5.5, -5.3, -15.4, 0), (26.0, -5.3, -15.4, 0), (27.2, -6.2, -14.0, 0), (29.5, -2.6, -6.2, 0), (31.5, -2.0, -1.5, 0), (40, -2.0, -1.5, 0)])
    g_path = Path([(0, -3.6, -19.5, 0), (5.8, -3.4, -15.5, 0), (26.0, -3.4, -15.5, 0), (27.0, -2.6, -14.9, 0), (29.5, 2.4, -6.0, 0), (31.5, 1.6, -1.3, 0), (40, 1.6, -1.3, 0)])
    q_path = Path([(0, -4.5, -20.0, 0), (6.0, -4.4, -15.5, 0), (11.8, -4.4, -15.5, 0), (12.4, -2.8, -15.2, 0), (13.0, -1.6, -11.6, 0),
                   (13.5, -0.8, -10.0, 0), (15.0, 2.3, -8.0, 0), (26.5, 2.3, -8.0, 0), (28.5, 0.3, -3.2, 0), (29.8, 0.0, -1.3, 0), (40, 0.0, -1.3, 0)])

    def e_act(pose, t):
        crouch_walk(pose, t, 0.0, 33.0)
        signal = pulse(t, 10.0, 12.0, 0.3)
        arm(pose, "R", fwd=1.2 * signal, out=0.4 * signal, bend=0.3 * signal)
        if 5.5 < t < 26.0:
            pose["heading"] = HALF
        cover_eyes = pulse(t, 13.5, 16.5, 0.3)
        arm(pose, "L", fwd=1.2 * cover_eyes, out=0.4 * cover_eyes, bend=2.3 * cover_eyes)
        if t > 31.5:
            pose["heading"] = HALF
            pose["at"] = V((-2.0, -1.5, -0.45 + 0.4 * ramp(t, 33.0, 34.0)))
        return pose

    shot.actor(eagle, person(e_path, extra=e_act, talk=talk("sneak", "BALDWIN")))

    def q_act(pose, t):
        if 13.0 < t < 15.6:                                                        # the slide: spinning, flailing
            pose["heading"] = q_path.heading(t) + 4 * PI * ramp(t, 13.4, 15.2)
            for side in ("R", "L"):
                arm(pose, side, fwd=0.4, out=1.9 + 0.3 * math.sin(14 * t + (side == "L")), bend=0.3)
        frozen = pulse(t, 15.4, 26.2, 0.15)
        if frozen:                                                                 # a decoy duck: stiff as a board
            pose["heading"] = 0.0
            for side in ("R", "L"):
                arm(pose, side, fwd=0.0, out=0.0, bend=0.0)
            add_turn(pose, "Spine", pitch=-0.12 * frozen)
            add_turn(pose, "Head", pitch=-0.15 * frozen)
        if t < 11.8:
            crouch_walk(pose, t, 0.0, 12.0)
        if t > 29.8:
            pose["heading"] = HALF
            pose["at"] = V((0.0, -1.3, 0.25 + 0.15 * ramp(t, 33.2, 34.0)))
        return pose

    shot.actor(duck, person(q_path, waddle=0.15, extra=q_act, talk=talk("sneak", "QUACKERS")))

    def g_extra(pose, t):
        if 5.8 < t < 26.0:
            pose["heading"] = HALF
        if t > 31.5:
            pose["heading"] = HALF
            pose["at"] = V((1.6, -1.3, 0.25 + 0.25 * ramp(t, 33.4, 34.2)))
        return pose

    shot.actor(dog, K.turkey_actor(g_path, extra=g_extra, talk=talk("sneak", "DOG"), seed=0.3, tiptoe=True,
                                   crouch=lambda t: 0.7 * (1 - ramp(t, 33.0, 34.0)),
                                   look=lambda t: (0.0, 0.4 * pulse(t, 33.5, 38, 0.5))))
    shot.poof(V((2.3, -8.0, 0.2)), 15.1, count=10, size=0.5, reach=1.5, colour=K.SNOW)
    shot.camera((2.0, -11.0, 2.0), lambda t: V((-4.4, -19.5 + 0.7 * min(t, 6.0), 0.9)), lens=32)
    shot.cut(6.0, 12.4, (-4.6, -17.6, 1.0), lambda t: s_path.at(t) + V((0, 0, 0.5)), lens=32)
    shot.cut(12.4, 15.4, (5.5, -13.5, 1.6), lambda t: q_path.at(t) + V((0, 0, 0.7)), lens=28)
    shot.cut(15.4, 21.0, (5.6, -10.8, 1.0), (2.8, -8.0, 0.7), lens=34)
    shot.cut(21.0, 24.0, (2.6, -5.6, 0.8), (2.4, -8.0, 1.1), lens=40)
    shot.cut(24.0, 26.0, (-4.4, -17.8, 1.4), (-4.3, -15.4, 1.0), lens=34)
    shot.cut(26.0, 31.5, lambda t: g_path.at(t) + V((-5.0, -5.5, 2.2)), lambda t: g_path.at(t) + V((0, 0, 0.6)), lens=28)
    shot.cut(31.5, 40.0, (4.5, -7.0, 1.8), (0.0, -1.3, 0.6), lens=30)
    shot.label("GOOSE SENTRY", lambda t: s_path.at(min(t, 8.0)) + V((0, 0, 1.5)), 7.0, 10.0, character=True)


def shot_homecoming(shot):
    """The Duck Conservatory, reopened. The convertible rolls in, the President speaks from the back seat,
    the ducklings mob Quackers, and Honk's squadron sweeps the paths under the eye of Officer Mapleton."""
    R = conservatory_set()
    car = make_car()
    stop = V((-6.0, -16.0, 0))
    car_at = lambda t: stop + V((0, -26 * (1 - ramp(t, 0.0, 5.0)) ** 2, 0))
    car_hd = HALF
    K.mover(shot, car, car_at, car_hd)
    duck, dog, eagle, pres = make_duck(), make_dog(), make_eagle(), make_president()
    duck_disguise(duck)
    d_seat, _ = K.riding(car_at, car_hd, CAR_SEATS["driver"])
    g_seat, _ = K.riding(car_at, car_hd, CAR_SEATS["shotgun"])
    p_seat, _ = K.riding(car_at, car_hd, CAR_SEATS["back"])
    # Quackers: hops out over the door at 8, waddles to the pond, then leads the parade
    d_out, d_land = 8.0, V((-7.7, -15.6, 0))
    d_path = Path([(0, -7.7, -15.6, 0), (8.6, -7.7, -15.6, 0), (10.5, -7.9, -12.6, 0), (14.0, -3.0, -7.2, 0), (22.0, -3.0, -7.2, 0),
                   (27.0, 2.0, -7.0, 0), (32.0, 5.8, -4.5, 0), (38.0, 7.6, 0.5, 0)])

    def d_act(pose, t):
        if t < d_out + 0.6:
            if t < d_out:
                pose = fs.blend(pose, f2.seated()(dict(pose), t), 1.0)
                pose["at"] = d_seat(t) - V((0, 0, 0.12))
                pose["heading"] = HALF
                wave = pulse(t, 5.0, 7.5, 0.3)
                arm(pose, "R", fwd=0.4 * wave, out=1.6 * wave + 0.2 * math.sin(10 * t) * wave)
            else:
                pose["at"] = hop(d_seat(t), d_land, t, d_out, d_out + 0.6, 0.8)
                for side in ("R", "L"):
                    arm(pose, side, fwd=0.3, out=1.2, bend=0.2)
            return pose
        hug = pulse(t, 15.0, 19.0, 0.4)
        for side in ("R", "L"):
            arm(pose, side, fwd=0.9 * hug, out=1.0 * hug, bend=0.8 * hug)
        return pose

    shot.actor(duck, person(d_path, waddle=0.2, extra=d_act, talk=talk("homecoming", "QUACKERS")))
    ducks = make_ducklings(6)
    for i, d in enumerate(ducks):
        a = 2 * PI * i / 6
        home = V((3.0 * math.cos(a), 2.2 * math.sin(a), 0.02))
        ring_at = V((-3.0 + 0.9 * math.cos(a), -7.2 + 0.9 * math.sin(a), 0))
        follow = d_path.after(0.8 * (i + 1))
        pts = [(0, *home.xy, 0.02), (10.0 + 0.2 * i, *home.xy, 0.02), (14.5 + 0.2 * i, *ring_at.xy, 0), (22.0 + 0.8 * (i + 1), *ring_at.xy, 0)]
        pts += [(tt, *follow.at(tt).xy, 0) for tt in (24.0 + 0.8 * i, 28.0, 32.0, 36.0, 40.0) if tt > pts[-1][0]]
        path = Path(pts)
        shot.actor(d, K.turkey_actor(path, seed=0.2 * i, startle=10.0 + 0.1 * i,
                                     extra=lambda pose, t, i=i: pose.update(lift=0.12 * abs(math.sin(8 * t + i)) * pulse(t, 14.5, 20.0, 0.3)) or pose))
    # Dog: rides in, jumps out the far side, walks to the pond
    g_out, g_land = 9.0, V((-4.3, -16.2, 0))
    g_path = Path([(0, -4.3, -16.2, 0), (9.6, -4.3, -16.2, 0), (14.0, -4.6, -9.6, 0), (30.0, -4.6, -9.6, 0), (36.0, -1.0, -8.0, 0)])

    def g_act(pose, t):
        if t < g_out:
            pose["at"] = g_seat(t) + V((0, 0, 0.05))
            pose["heading"] = HALF
        elif t < g_out + 0.6:
            pose["at"] = hop(g_seat(t), g_land, t, g_out, g_out + 0.6, 0.9)
        return pose

    shot.actor(dog, K.turkey_actor(g_path, extra=g_act, talk=talk("homecoming", "DOG"), seed=0.5,
                                   look=lambda t: (0.6 * pulse(t, 20, 27, 0.5), 0)))
    # Baldwin: flies in over the dome and lands beside the car
    land = V((-9.2, -13.0, 0))
    e_fly = lambda t: V((18, -30, 14)).lerp(land, smoothstep(0.0, 1.0, ramp(t, 0.0, 6.5)))
    e_path = Path([(0, *land.xy, 0), (16.0, *land.xy, 0), (21.0, -6.5, -9.8, 0), (40, -6.5, -9.8, 0)])
    e_ground = person(e_path, talk=talk("homecoming", "BALDWIN"),
                      extra=lambda pose, t: (pose.update(heading=0.3) if t > 21 else None) or arm(pose, "R", fwd=0.6 * pulse(t, 24, 27, 0.3), out=0.9 * pulse(t, 24, 27, 0.3), bend=2.2 * pulse(t, 24, 27, 0.3)) or pose)
    e_air = person(at=(0, 0, 0), extra=flying(e_fly, lambda t: aim(e_fly(t - 0.1), e_fly(t + 0.1)), flap=3.4))
    shot.actor(eagle, lambda t: e_air(t) if t < 6.5 else e_ground(t))
    # The President: seated, then stands up in the back seat for his speech
    def p_act(pose, t):
        up = ramp(t, 6.0, 6.8)
        sit = f2.seated()(dict(pose), t)
        pose = fs.blend(pose, sit, 1 - up)
        pose["at"] = p_seat(t) + V((0, 0, -0.1 + 0.05 * up))
        pose["heading"] = HALF - 0.5 * up
        g = math.sin(1.4 * t)
        arm(pose, "R", fwd=(0.8 + 0.3 * g) * up, out=0.3 * up, bend=0.7 * up)
        big = pulse(t, 9.5, 12.0, 0.3)
        arm(pose, "L", fwd=0.4 * big, out=1.8 * big)
        return pose

    shot.actor(pres, person(at=(0, 0, 0), extra=p_act, talk=talk("homecoming", "PRESIDENT")))
    # Honk's squadron, sweeping the paths round the dome; Officer Mapleton supervising
    geese = make_geese(5)
    for i, g in enumerate(geese):
        a0 = -0.15 - 0.42 * i
        pts = [(tt, 12.5 * math.cos(a0 + 0.035 * tt), 12.5 * math.sin(a0 + 0.035 * tt), 0) for tt in range(0, 41, 2)]
        path = Path(pts)
        shot.actor(g, f2.bird_actor(path, seed=0.3 * i, look=lambda t, i=i: (0, -0.4 - 0.2 * math.sin(3 * t + i))))
        broom = make_broom()
        K.mover(shot, broom, lambda t, path=path: path.at(t) + V((0.55 * math.cos(path.heading(t)), 0.55 * math.sin(path.heading(t)), 0)),
                lambda t, path=path: path.heading(t), roll=lambda t, i=i: 0.35 * math.sin(5 * t + i), pitch=lambda t: -0.35)
    moose = make_moose()

    def m_act(pose, t):
        for side in ("R", "L"):
            arm(pose, side, fwd=0.9, out=0.25, bend=2.0)
        point = pulse(t, 25.0, 27.5, 0.3)
        arm(pose, "R", fwd=1.4 * point + 0.9 * (1 - point), out=0.3, bend=2.0 * (1 - point))
        return pose

    shot.actor(moose, person(at=(11.2, -11.0, 0), heading=PI * 0.75, extra=m_act, talk=talk("homecoming", "MOOSE")))
    shot.poof(V((-2.0, -6.0, 2.5)), 12.0, count=16, size=0.5, reach=3.0, colour=YELLOW)
    shot.camera(lambda t: V((0.0 - 1.0 * ramp(t, 0, 6), -31.0 + 3.0 * ramp(t, 0, 6), 3.0)), lambda t: car_at(t) + V((0, 0, 1.2)), lens=30)
    shot.cut(6.0, 12.0, (-2.6, -12.2, 2.0), lambda t: p_seat(t) + V((0, 0, 1.4)), lens=34)
    shot.cut(12.0, 20.0, (1.6, -9.8, 1.8), (-3.0, -7.4, 0.8), lens=30)
    shot.cut(20.0, 24.0, (-1.5, -13.8, 1.3), (-4.6, -9.6, 1.0), lens=36)
    shot.cut(24.0, 29.0, (4.0, -20.5, 2.0), (9.5, -10.5, 1.2), lens=32)
    shot.cut(29.0, 38.0, lambda t: V((2.0 - 2.0 * ramp(t, 29, 38), -24.0 + 4.0 * ramp(t, 29, 38), 3.0 + 13.0 * ramp(t, 29, 38))), (1.0, -2.0, 2.0), lens=28)
    shot.label("COMMUNITY SERVICE", (9.0, -8.6, 2.2), 24.5, 28.5, character=True)


# ================================================================= voices ==
VOICE = {
    "sweep": ("The lawn at dawn, the security sweep", [
        (0.4, "SFX", "Sprinklers ticking. Birdsong. A distant leaf blower."),
        (0.8, "NARRATOR", "Six a.m. Three hours before the speech."),
        (3.0, "BALDWIN", "Sweep the lawn. Every chair. Every bush."),
        (6.4, "QUACKERS", "Chair one, clear! Chair two, clear! Chair three... also a chair."),
        (12.3, "DOG", "*(hopping to see over the podium)* Testing. Testing. Is this thing on?"),
        (15.6, "SFX", "Microphone feedback squeal."),
        (17.2, "BALDWIN", "*(binoculars up)* Pigeon on the roof."),
        (20.0, "QUACKERS", "That's a big pigeon."),
        (22.6, "DOG", "*(waving)* Morning, pigeon!"),
        (25.0, "GOOSE", "*(very badly)* Coo. Coo."),
        (27.8, "SFX", "A loud honk. Wingbeats."),
        (28.6, "BALDWIN", "Pigeons don't honk."),
        (31.0, "QUACKERS", "Chair twenty-four. Clear!"),
    ]),
    "in_flight": ("Over the highway", [
        (0.3, "SFX", "Wind roaring. Steady wingbeats. Honks keeping time."),
        (1.0, "NARRATOR", "Meanwhile, at thirty thousand feet. Well, eighty."),
        (4.8, "PRESIDENT", "Commander, let's talk. What if the geese got a pond too?"),
        (9.4, "HONK", "Geese do not share ponds. Geese take ponds."),
        (13.2, "PRESIDENT", "I could make you Minister of Breadcrumbs!"),
        (17.0, "HONK", "*(tempted, then furious)* ...No! Ha! Honk! Ha-honk!"),
        (22.2, "PRESIDENT", "*(muttering, wriggling a foot)* Then I'll leave a trail."),
        (24.2, "SFX", "A shoe whistles down."),
        (26.4, "SFX", "Thump on leather."),
        (27.2, "QUACKERS", "*(swerving)* It's raining shoes!"),
        (30.0, "DOG", "*(holding it up)* A presidential loafer. Size eleven."),
        (33.4, "BALDWIN", "He's leaving us a trail. Good man."),
    ]),
    "bread_bombs": ("The bread bombs", [
        (0.3, "SFX", "Engine. Wind. Honks overhead."),
        (1.6, "DOG", "Geese at twelve o'clock. And they're dropping something."),
        (5.0, "SFX", "Whistle. Thud. A burst of crumbs."),
        (5.8, "QUACKERS", "Bread bombs! Hold on to your hats!"),
        (9.4, "DOG", "Left! No, your other left!"),
        (12.6, "QUACKERS", "*(swerving)* That's a baguette! They brought a baguette!"),
        (15.2, "BALDWIN", "I have the sky. Keep driving."),
        (19.0, "SFX", "An eagle screech. Honks scattering into the trees."),
        (23.6, "BALDWIN", "*(landing on the back seat)* Bald eagle beats Canada goose. Every time."),
        (28.2, "QUACKERS", "My whole life just flashed before my eyes. It was mostly ponds."),
        (31.6, "DOG", "Border's just ahead. Everybody act normal."),
    ]),
    "sneak": ("The goose sentry", [
        (0.3, "SFX", "Wind. Snow crunching softly. Distant honking."),
        (1.2, "BALDWIN", "*(whisper)* One sentry. On my signal, we move."),
        (7.6, "GOOSE", "*(patrolling, bored)* Honk. Hoonk. Hup, two, three, four."),
        (10.4, "BALDWIN", "*(whisper)* Now!"),
        (11.6, "QUACKERS", "*(whisper)* Going!"),
        (13.0, "SFX", "Feet skid on ice. Spinning. Whee-oop."),
        (14.0, "QUACKERS", "Whoa-whoa-whoa!"),
        (15.2, "SFX", "A soft bump."),
        (16.6, "GOOSE", "Hm? What's this?"),
        (19.2, "GOOSE", "A wooden decoy duck. With a moustache. Very lifelike."),
        (23.2, "GOOSE", "*(shrugging, wandering off)* Hup, two, three, four."),
        (26.4, "QUACKERS", "*(not moving his beak)* Is he gone? I can't feel my feet."),
        (29.6, "DOG", "*(whisper)* Bushes. Go."),
        (33.4, "NARRATOR", "Goose Headquarters. Dead ahead."),
        (35.6, "BALDWIN", "*(whisper)* And a missile. Of course there's a missile."),
    ]),
    "homecoming": ("The Conservatory reopens", [
        (0.3, "SFX", "Birdsong. Car tyres on gravel. A brass band, far off."),
        (1.0, "NARRATOR", "Two days later, the Duck Conservatory reopened."),
        (6.8, "PRESIDENT", "*(standing in the back seat)* Ducks of America! Your pond is safe!"),
        (10.4, "SFX", "Peeping. Cheering. Splashing."),
        (12.0, "PRESIDENT", "And it's protected. Forever. I signed it on the car."),
        (15.4, "QUACKERS", "*(mobbed by ducklings)* Hi, kids! Yes, it's a real moustache!"),
        (20.4, "DOG", "What happened to Honk's squadron?"),
        (23.0, "BALDWIN", "Community service. Six months of sweeping."),
        (25.4, "MOOSE", "*(pointing)* You missed a spot. Sorry."),
        (28.0, "GOOSE", "*(sweeping, grumpy)* Honk."),
        (30.6, "NARRATOR", "As for the President, he had one more surprise."),
        (34.0, "PRESIDENT", "*(off)* Agents! To the lawn! Bring your good suits!"),
    ]),
    "cold_open": ("The Duck Conservatory, dawn", [
        (0.5, "SFX", "Birdsong. Gentle splashing. Ducklings peeping."),
        (1.2, "NARRATOR", "The Duck Conservatory. Home to two hundred very happy ducks."),
        (5.5, "NARRATOR", "And one very unhappy goose."),
        (9.3, "SFX", "A heavy landing on the glass. Clank."),
        (11.0, "HONK", "Phase one. Target marked."),
        (15.2, "HONK", "Tuesday, this pond goes boom."),
        (19.2, "HONK", "*(evil laugh, which is mostly honking)* Ha! Honk! Ha-honk!"),
    ]),
    "title": ("Title", [(0.3, "SFX", "Big brass sting into the spy theme.")]),
    "meet": ("Secret Service field office", [
        (0.4, "SFX", "Door opens. Footsteps on carpet."),
        (2.0, "DOG", "Agent Dog, reporting."),
        (6.2, "BALDWIN", "Agent Baldwin. Eagle division."),
        (9.7, "QUACKERS", "And I'm Quackers! Hi! Love the hat!"),
        (14.2, "BALDWIN", "Intel says a goose squadron is after the Duck Conservatory."),
        (18.4, "BALDWIN", "And they need the President's launch codes to do it."),
        (22.4, "DOG", "So we guard the President. Quietly."),
    ]),
    "incognito": ("Suiting up", [
        (0.6, "BALDWIN", "Rule one. Blend in."),
        (3.4, "DOG", "*(sunglasses on)* Blended."),
        (8.6, "QUACKERS", "*(moustache on, proudly)* Totally incognito."),
        (12.8, "BALDWIN", "*(sigh)* We are an eagle, a turkey and a duck."),
        (16.0, "DOG", "In suits."),
    ]),
    "speech": ("The lawn, the speech", [
        (0.3, "SFX", "Crowd murmur. A microphone thumps."),
        (2.0, "NARRATOR", "Noon. The President's big speech on ducks."),
        (5.2, "PRESIDENT", "My fellow citizens! Ducks are the backbone of this great land."),
        (9.6, "QUACKERS", "*(whispering, hopping)* He said ducks!"),
        (12.4, "BALDWIN", "*(earpiece)* Eyes on the sky, people."),
        (18.2, "PRESIDENT", "Which is why today I declare the Duck Conservatory protected!"),
        (23.0, "DOG", "*(squinting up)* Is it me, or is the sky honking?"),
        (25.6, "SFX", "Crowd cheers."),
    ]),
    "kidnap": ("The kidnapping", [
        (1.0, "SFX", "A rising chorus of honks. Wingbeats."),
        (3.2, "PRESIDENT", "And furthermore -"),
        (6.2, "BALDWIN", "Geese! Twelve o'clock!"),
        (8.9, "PRESIDENT", "*(lifted into the air)* Whoa! Put me down! I'm the President!"),
        (13.0, "QUACKERS", "They took the briefcase too!"),
        (17.0, "DOG", "Which way are they going?"),
        (20.6, "BALDWIN", "North. They always go north this time of year."),
        (24.0, "SFX", "Honks fading into the distance."),
    ]),
    "getaway": ("To the car", [
        (0.3, "SFX", "Running feet on grass. Panicked guests."),
        (0.4, "BALDWIN", "To the car! Go, go, go!"),
        (4.2, "QUACKERS", "I call driving!"),
        (6.6, "DOG", "Seatbelts, everybody."),
        (8.4, "QUACKERS", "Hold on to your moustaches!"),
        (9.2, "SFX", "Engine roars. Tyres squeal."),
    ]),
    "pursuit": ("Pursuit", [
        (0.3, "SFX", "Engine screaming. Wind."),
        (1.0, "QUACKERS", "I've always wanted to drive one of these!"),
        (5.4, "DOG", "Have you ever driven anything?"),
        (8.0, "QUACKERS", "A pedal boat. Twice."),
        (11.2, "BALDWIN", "*(flying overhead)* Stay on them. I have the sky."),
    ]),
    "road_north": ("Highway north", [
        (0.5, "SFX", "Wind rushing. Engine at full speed."),
        (2.0, "NARRATOR", "Four hundred miles of highway. One bag of breadcrumbs."),
        (8.4, "DOG", "Canada. Five kilometres."),
        (12.0, "QUACKERS", "Act natural, everybody."),
    ]),
    "border": ("The border", [
        (0.3, "SFX", "Brakes. The engine ticks down."),
        (5.6, "SFX", "Heavy boots on gravel."),
        (7.4, "MOOSE", "Good afternoon. Passports, please."),
        (11.4, "DOG", "*(too casual)* Hello, officer. We are tourists."),
        (15.0, "MOOSE", "*(sniffing)* Anything to declare?"),
        (18.0, "QUACKERS", "*(sweating)* ... Bread?"),
        (20.8, "MOOSE", "That is a very nice moustache."),
        (23.4, "QUACKERS", "Thank you. It's mine."),
        (25.4, "SFX", "Stamp. The barrier creaks up."),
        (26.2, "MOOSE", "Welcome to Canada. Sorry about the wait."),
    ]),
    "forest": ("The forest", [
        (0.3, "SFX", "Crunching snow. Wind in the pines."),
        (1.8, "NARRATOR", "The car ran out of gas, so they walked."),
        (6.0, "DOG", "Goose tracks. Fresh ones."),
        (9.0, "BALDWIN", "And a feather. Honk's been here."),
        (12.4, "QUACKERS", "Goose Lake. Of course it's Goose Lake."),
    ]),
    "lair": ("Goose Lake", [
        (0.4, "SFX", "Ice creaking. Geese muttering."),
        (2.4, "NARRATOR", "Goose Headquarters. Population: rude."),
        (6.4, "HONK", "Mister President. You will give me the launch codes."),
        (11.0, "PRESIDENT", "Never! I'm not even sure I know them!"),
        (15.4, "HONK", "The ducks get a pond, a dome AND a holiday? Not anymore."),
        (20.4, "HONK", "Sixty seconds, and the Conservatory is history."),
        (26.2, "DOG", "*(whisper)* On three. One, two..."),
        (29.0, "QUACKERS", "*(whisper)* Do we go on three or after three?"),
    ]),
    "showdown": ("Showdown", [
        (0.2, "BALDWIN", "Secret Service!"),
        (2.2, "SFX", "A screech. Wings. Honking chaos."),
        (6.0, "BALDWIN", "I'll take that, thank you."),
        (8.4, "QUACKERS", "Shoo! Shoo! Go migrate!"),
        (10.6, "DOG", "Hold still, Mister President."),
        (14.2, "PRESIDENT", "Free! Good work, son!"),
        (17.6, "HONK", "Too late! I don't need codes. I have a button!"),
        (21.0, "SFX", "Click. Rocket ignition. Roar."),
        (24.2, "HONK", "*(slipping on ice)* Hooonk!"),
        (26.6, "DOG", "Baldwin! It's heading for the ducks!"),
    ]),
    "missile": ("Over the Conservatory", [
        (0.3, "SFX", "A missile whistle growing louder."),
        (3.0, "BALDWIN", "Not on my watch."),
        (6.8, "SFX", "A screeching dive."),
        (10.2, "BALDWIN", "Up you go!"),
        (13.4, "SFX", "The rocket roars straight up."),
        (16.6, "SFX", "Fireworks. Crackle. Pop."),
        (18.0, "NARRATOR", "And the ducks got a fireworks show."),
    ]),
    "medals": ("The lawn, medals", [
        (0.4, "SFX", "Crowd cheering. Brass band."),
        (2.0, "PRESIDENT", "For bravery above and beyond the call of duck..."),
        (7.0, "BALDWIN", "Thank you, sir."),
        (12.0, "QUACKERS", "*(sobbing happily)* I'm not crying, it's the moustache."),
        (17.0, "DOG", "Just doing my job, sir."),
        (19.6, "MOOSE", "One goose, returned to sender."),
        (22.0, "HONK", "*(muttering)* Honk."),
    ]),
    "stinger": ("Stinger", [
        (0.6, "NARRATOR", "The Duck Conservatory now has its own security staff."),
        (6.0, "QUACKERS", "Remember, team. Totally incognito."),
        (9.6, "SFX", "Five tiny peeps."),
    ]),
    "credits": ("Credits", [(0.3, "SFX", "The spy theme, full blast.")]),
}

SOUND = [   # (shot, seconds into shot, effect, volume 0-1, length in seconds or None)
    ("sweep", 0.0, "birds", 0.3, 34), ("sweep", 15.6, "whistle", 0.4, 1.2), ("sweep", 27.8, "honk", 0.6, None),
    ("sweep", 28.0, "flap", 0.5, 2), ("sweep", 2.0, "steps", 0.2, 16),
    ("in_flight", 0.0, "wind", 0.5, 36), ("in_flight", 0.0, "flap", 0.3, 22), ("in_flight", 10.0, "honk", 0.3, None),
    ("in_flight", 18.0, "honk", 0.5, None), ("in_flight", 18.6, "honk", 0.5, None), ("in_flight", 24.2, "whistle", 0.5, 2),
    ("in_flight", 26.4, "thud", 0.6, None), ("in_flight", 24.0, "engine", 0.5, 12), ("in_flight", 27.0, "skid", 0.4, 1.5),
    ("bread_bombs", 0.0, "engine", 0.5, 34), ("bread_bombs", 0.0, "wind", 0.3, 34), ("bread_bombs", 1.0, "honk", 0.4, None),
    ("bread_bombs", 4.0, "whistle", 0.4, 1.5), ("bread_bombs", 5.5, "thud", 0.6, None), ("bread_bombs", 6.0, "whistle", 0.4, 1.5),
    ("bread_bombs", 7.5, "splat", 0.6, None), ("bread_bombs", 8.0, "whistle", 0.4, 1.5), ("bread_bombs", 9.5, "thud", 0.6, None),
    ("bread_bombs", 9.6, "skid", 0.5, 1.2), ("bread_bombs", 10.0, "whistle", 0.4, 1.5), ("bread_bombs", 11.5, "splat", 0.6, None),
    ("bread_bombs", 12.0, "whistle", 0.4, 1.5), ("bread_bombs", 13.5, "thud", 0.6, None), ("bread_bombs", 14.0, "whistle", 0.4, 1.5),
    ("bread_bombs", 15.5, "splat", 0.6, None), ("bread_bombs", 16.0, "whistle", 0.4, 1.5), ("bread_bombs", 17.5, "thud", 0.6, None),
    ("bread_bombs", 19.0, "screech", 0.7, None), ("bread_bombs", 19.4, "honk", 0.6, None), ("bread_bombs", 20.2, "honk", 0.6, None),
    ("bread_bombs", 21.0, "honk", 0.6, None), ("bread_bombs", 21.8, "honk", 0.6, None), ("bread_bombs", 22.0, "crash", 0.4, None),
    ("sneak", 0.0, "wind", 0.3, 38), ("sneak", 0.5, "steps_snow", 0.25, 6), ("sneak", 7.0, "honk", 0.2, None),
    ("sneak", 13.0, "slide", 0.6, 2.2), ("sneak", 15.2, "bonk", 0.5, None), ("sneak", 26.5, "steps_snow", 0.3, 5),
    ("sneak", 33.0, "hum", 0.3, 5), ("sneak", 36.0, "tick", 0.3, 2),
    ("homecoming", 0.0, "birds", 0.35, 38), ("homecoming", 0.0, "engine", 0.3, 5.5), ("homecoming", 5.0, "brakes", 0.4, None),
    ("homecoming", 8.0, "boing", 0.4, None), ("homecoming", 9.0, "boing", 0.4, None), ("homecoming", 10.4, "peeps", 0.6, 6),
    ("homecoming", 10.4, "cheer", 0.5, 3), ("homecoming", 12.0, "sparkle", 0.4, None), ("homecoming", 14.5, "splash", 0.4, None),
    ("homecoming", 22.0, "honk", 0.3, None), ("homecoming", 28.0, "honk", 0.5, None), ("homecoming", 30.0, "peeps", 0.4, 6),
    ("cold_open", 0.0, "birds", 0.35, 24), ("cold_open", 0.5, "splash", 0.3, 6), ("cold_open", 3.0, "flap", 0.5, 6),
    ("cold_open", 9.2, "thud", 0.7, None), ("cold_open", 9.4, "click", 0.4, None), ("cold_open", 11.0, "thud", 0.4, None),
    ("cold_open", 13.5, "honk", 0.5, None), ("cold_open", 19.2, "honk", 0.6, None), ("cold_open", 20.4, "honk", 0.6, None),
    ("cold_open", 0.0, "flap", 0.2, 24),
    ("title", 0.0, "sting", 0.7, None),
    ("meet", 0.3, "door", 0.6, None), ("meet", 0.8, "steps", 0.35, 4.5), ("meet", 8.3, "boing", 0.5, None),
    ("meet", 14.0, "beeps", 0.3, None), ("meet", 0.0, "hum", 0.1, 26),
    ("incognito", 3.2, "click", 0.5, None), ("incognito", 7.8, "boing", 0.4, None), ("incognito", 8.4, "sparkle", 0.4, 1.5),
    ("incognito", 12.6, "slap", 0.5, None),
    ("speech", 0.0, "crowd", 0.3, 30), ("speech", 1.2, "thud", 0.3, None), ("speech", 22.0, "honk", 0.25, None),
    ("speech", 24.0, "honk", 0.35, None), ("speech", 25.6, "cheer", 0.6, 3.5),
    ("kidnap", 0.0, "crowd", 0.25, 6), ("kidnap", 1.0, "honk", 0.5, None), ("kidnap", 2.0, "flap", 0.6, 10),
    ("kidnap", 3.5, "honk", 0.6, None), ("kidnap", 5.0, "honk", 0.7, None), ("kidnap", 6.2, "honk", 0.7, None),
    ("kidnap", 7.2, "whoosh", 0.7, None), ("kidnap", 7.4, "gobble", 0.6, None), ("kidnap", 8.0, "scream", 0.5, 2.0),
    ("kidnap", 8.4, "crowd_panic", 0.5, 8), ("kidnap", 16.0, "flap", 0.3, 10), ("kidnap", 24.0, "honk", 0.2, None),
    ("getaway", 0.0, "crowd_panic", 0.35, 9), ("getaway", 0.2, "steps", 0.5, 4.5), ("getaway", 3.0, "boing", 0.45, None),
    ("getaway", 3.6, "thud", 0.5, None), ("getaway", 4.6, "boing", 0.4, None), ("getaway", 5.2, "thud", 0.45, None),
    ("getaway", 4.6, "flap", 0.55, 1.0), ("getaway", 5.5, "thud", 0.6, None), ("getaway", 7.8, "engine", 0.35, 1.2),
    ("getaway", 9.0, "rev", 0.8, 3.0), ("getaway", 9.0, "skid", 0.7, None), ("getaway", 9.4, "whoosh", 0.6, None),
    ("pursuit", 0.0, "engine", 0.7, 16), ("pursuit", 0.0, "rev", 0.6, 3.0), ("pursuit", 0.0, "wind", 0.4, 16),
    ("pursuit", 3.8, "whoosh", 0.8, None), ("pursuit", 4.1, "rev", 0.7, 2.0), ("pursuit", 6.6, "skid", 0.4, None),
    ("pursuit", 8.0, "flap", 0.4, 2.5), ("pursuit", 10.6, "rev", 0.6, 2.5), ("pursuit", 12.9, "whoosh", 0.7, None),
    ("pursuit", 13.6, "honk", 0.2, None),
    ("road_north", 0.0, "engine", 0.6, 14), ("road_north", 0.0, "wind", 0.35, 14), ("road_north", 5.0, "honk", 0.15, None),
    ("border", 0.0, "engine", 0.5, 4.2), ("border", 3.8, "brakes", 0.5, None), ("border", 5.6, "steps_boot", 0.5, 2.2),
    ("border", 15.2, "sniff", 0.6, 2.5), ("border", 23.0, "thud", 0.7, None), ("border", 25.4, "creak", 0.6, None),
    ("border", 27.0, "engine", 0.6, 5), ("border", 0.0, "wind", 0.15, 32),
    ("forest", 0.0, "wind", 0.3, 18), ("forest", 0.0, "steps_snow", 0.45, 18), ("forest", 9.4, "sparkle", 0.3, 1.2),
    ("lair", 0.0, "wind", 0.2, 32), ("lair", 0.0, "beeps", 0.25, None), ("lair", 1.0, "honk", 0.3, None),
    ("lair", 4.0, "honk", 0.25, None), ("lair", 0.0, "tick", 0.3, 32), ("lair", 22.0, "honk", 0.3, None),
    ("showdown", 0.0, "tick", 0.3, 21), ("showdown", 2.0, "screech", 0.7, None), ("showdown", 2.2, "flap", 0.6, 6),
    ("showdown", 4.6, "honk", 0.6, None), ("showdown", 5.2, "honk", 0.6, None), ("showdown", 6.0, "honk", 0.5, None),
    ("showdown", 8.4, "quack", 0.6, None), ("showdown", 9.4, "quack", 0.6, None), ("showdown", 12.6, "snap", 0.5, None),
    ("showdown", 19.8, "click", 0.7, None), ("showdown", 21.0, "rocket", 0.8, 6), ("showdown", 24.2, "slide", 0.6, 1.0),
    ("showdown", 24.8, "thud", 0.7, None), ("showdown", 25.0, "honk", 0.5, None),
    ("missile", 0.0, "whistle", 0.6, 10), ("missile", 0.0, "rocket", 0.4, 10), ("missile", 6.6, "screech", 0.7, None),
    ("missile", 10.0, "clang", 0.7, None), ("missile", 10.4, "rocket", 0.8, 6), ("missile", 16.4, "boom", 0.6, None),
    ("missile", 16.6, "fireworks", 0.8, 5), ("missile", 17.4, "peeps", 0.5, 4), ("missile", 0.0, "birds", 0.2, 22),
    ("medals", 0.0, "crowd", 0.3, 24), ("medals", 0.4, "cheer", 0.5, 3), ("medals", 6.2, "chime", 0.5, None),
    ("medals", 11.2, "chime", 0.5, None), ("medals", 16.2, "chime", 0.5, None), ("medals", 21.0, "cheer", 0.7, 3),
    ("medals", 22.0, "honk", 0.3, None), ("medals", 0.0, "steps_boot", 0.3, 20),
    ("stinger", 0.0, "birds", 0.3, 12), ("stinger", 0.5, "steps", 0.25, 11), ("stinger", 9.6, "peeps", 0.6, 2),
]
