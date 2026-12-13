"""
SECRET AGENT TURKEY 6: ENTER THE DRAGON KITE - every shot, the new cast, the sets, VOICE and SOUND.
Built by film6.py; REQUIRES ice_kit.py and the files it needs.

Dog is sent to China. On the Great Wall he meets Master Hong (an old red-crowned crane, kung-fu master)
and Mei (a red panda gadget genius). At Grandma Bao's dumpling shop, the agency's secret front, they learn
Madame Jin (a golden pheasant tycoon) has built a giant mirror on her mountain temple to steal the moon's
light on the night of the Lantern Festival. Night market, bamboo chase, dragon boats, the temple, the moon
goes dark, a sky battle on Jin's mechanical dragon kite, the moon comes back, sky lanterns, medals.
"""

import math, random
import bpy
from mathutils import Matrix, Vector
import ice_kit as K
V = Vector

fs, f1, f2, tm, cs = K.fs, K.f1, K.f2, K.tm, K.cs
ramp, pulse, add_turn = K.ramp, K.pulse, K.add_turn
Path, FPS, SIDES = K.Path, K.FPS, K.SIDES
smoothstep, mix, ring, build_person = K.smoothstep, K.mix, K.ring, K.build_person
INK, PAPER, RED, YELLOW = f1.INK, f1.PAPER, f1.RED, f1.YELLOW
HALF, PI = math.pi / 2, math.pi
SZ = cs.SHOULDER_Z
GOLD, STEEL, STEEL_DARK = K.GOLD, K.STEEL, K.STEEL_DARK

BLACK = (0.02, 0.02, 0.025, 1)
WHITE = (0.96, 0.96, 0.94, 1)
CREAM = (0.97, 0.93, 0.84, 1)
RUST = (0.78, 0.28, 0.08, 1)
PANDA_DARK = (0.13, 0.06, 0.04, 1)
TEAL = (0.05, 0.55, 0.55, 1)
TEAL_DARK = (0.03, 0.30, 0.32, 1)
FRAME_RED = (0.75, 0.08, 0.10, 1)
LEG_GREY = (0.22, 0.22, 0.24, 1)
CROWN_RED = (0.90, 0.06, 0.06, 1)
BEAK_OLIVE = (0.62, 0.60, 0.38, 1)
BAMBOO = (0.62, 0.55, 0.30, 1)
QIPAO = (0.70, 0.03, 0.08, 1)
AMBER = (1.0, 0.55, 0.08, 1)
FACE_GOLD = (1.0, 0.80, 0.22, 1)
JADE = (0.15, 0.70, 0.45, 1)
PEARL = (0.95, 0.93, 0.88, 1)
TAIL_BROWN = (0.55, 0.36, 0.16, 1)
NINJA = (0.07, 0.07, 0.10, 1)
WEASEL_FUR = (0.62, 0.40, 0.20, 1)
APRON_RED = (0.78, 0.10, 0.10, 1)
STONE = (0.62, 0.58, 0.50, 1)
STONE_LIGHT = (0.74, 0.70, 0.62, 1)
HILL = (0.30, 0.52, 0.22, 1)
WOOD = (0.42, 0.25, 0.12, 1)
WOOD_DARK = (0.25, 0.14, 0.07, 1)
RED_WALL = (0.62, 0.08, 0.06, 1)
TILE_GREEN = (0.10, 0.36, 0.26, 1)
LANTERN = (1.0, 0.22, 0.06, 1)
BAMBOO_GREEN = (0.35, 0.62, 0.22, 1)
BAMBOO_NODE = (0.22, 0.42, 0.14, 1)
LEAF = (0.22, 0.50, 0.16, 1)
WATER = (0.06, 0.16, 0.30, 1)
ROCK = (0.36, 0.33, 0.32, 1)
EYE_Y = (1.0, 0.85, 0.15, 1)
MIRROR = (0.80, 0.88, 0.96, 1)

MEI_SHOULDER = 1.0


def band(a, b, v, soft=0.012):
    return smoothstep(a - soft, a + soft, v) * (1 - smoothstep(b - soft, b + soft, v))


def eyes(kit, x, y, z, size, iris, w):
    for side, _ in SIDES:
        kit.blob((x, y * side, z), (size * 0.6, size, size), PAPER, w)
        kit.blob((x + size * 0.45, y * side, z), (size * 0.3, size * 0.55, size * 0.6), iris, w)
        kit.blob((x + size * 0.6, y * side, z), (size * 0.15, size * 0.3, size * 0.32), INK, w)


def hoop(kit, c, r, thick, colour, w, n=14):
    """A circle standing upright, facing +X (spectacle rims)."""
    for i in range(n):
        a0, a1 = 2 * PI * i / n, 2 * PI * (i + 1) / n
        kit.limb((c[0], c[1] + r * math.cos(a0), c[2] + r * math.sin(a0)),
                 (c[0], c[1] + r * math.cos(a1), c[2] + r * math.sin(a1)), thick, thick, colour, w)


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
# -- Mei, red panda, gadget genius --
def _mei_sculpt(blob, limb):
    S = MEI_SHOULDER
    blob((-0.02, 0, 0.80), (0.25, 0.24, 0.25))
    blob((0.03, 0, 0.98), (0.21, 0.22, 0.19))
    limb((0.02, 0, 1.10), (0.04, 0, 1.26), 0.10, 0.10)
    blob((0.05, 0, 1.38), (0.18, 0.21, 0.17))                  # wide round head
    blob((0.19, 0, 1.34), (0.085, 0.09, 0.065))                # muzzle
    for side, _ in SIDES:
        blob((-0.01, 0.15 * side, 1.54), (0.05, 0.075, 0.075))  # round ears
        limb((0, 0.18 * side, S), (0, 0.36 * side, S), 0.065, 0.058)
        limb((0, 0.36 * side, S), (0, 0.52 * side, S), 0.058, 0.05)
        blob((0.01, 0.57 * side, S), (0.05, 0.055, 0.045))
        y = 0.10 * side
        limb((0, y, 0.64), (0, y, 0.12), 0.075, 0.065)
        blob((0.07, y, 0.05), (0.12, 0.075, 0.05))


def _mei_paint(x, y, z):
    ay = abs(y)
    limbs = smoothstep(0.29, 0.33, ay) * band(0.88, 1.12, z)
    rgba = RUST
    rgba = mix(rgba, PANDA_DARK, 1 - smoothstep(0.58, 0.62, z))                          # dark legs
    rgba = mix(rgba, PANDA_DARK, limbs)                                                  # dark arms
    rgba = mix(rgba, PANDA_DARK, smoothstep(0.12, 0.2, x) * band(0.62, 1.06, z) * (1 - limbs))   # dark belly
    face = smoothstep(1.26, 1.28, z)
    rgba = mix(rgba, CREAM, face * smoothstep(0.17, 0.21, x) * (1 - smoothstep(1.39, 1.41, z)))   # white muzzle
    rgba = mix(rgba, CREAM, face * smoothstep(0.06, 0.10, x) * smoothstep(0.12, 0.15, ay) * band(1.29, 1.40, z))  # cheeks
    rgba = mix(rgba, CREAM, smoothstep(0.16, 0.19, x) * band(0.045, 0.10, ay) * band(1.46, 1.505, z))   # brow spots
    return rgba


def _mei_props(kit):
    head, jaw, chest, hips = {"Head": 1.0}, {"Jaw": 1.0}, {"Chest": 1.0}, {"Hips": 1.0}
    eyes(kit, 0.20, 0.075, 1.43, 0.03, (0.25, 0.12, 0.05, 1), head)
    kit.blob((0.275, 0, 1.36), (0.03, 0.042, 0.028), INK, head)                # nose
    kit.blob((0.22, 0, 1.30), (0.06, 0.06, 0.022), CREAM, jaw)
    for side, _ in SIDES:
        hoop(kit, (0.24, 0.075 * side, 1.43), 0.048, 0.009, FRAME_RED, head)   # big round glasses
        kit.limb((0.24, 0.123 * side, 1.43), (0.06, 0.18 * side, 1.46), 0.007, 0.007, FRAME_RED, head)
        kit.blob((0.02, 0.15 * side, 1.55), (0.015, 0.05, 0.05), CREAM, head)  # ear insides
    kit.limb((0.24, -0.027, 1.435), (0.24, 0.027, 1.435), 0.008, 0.008, FRAME_RED, head)
    kit.blob((-0.24, 0, 0.98), (0.10, 0.17, 0.16), TEAL, chest)                # gadget backpack
    kit.blob((-0.33, 0, 0.92), (0.03, 0.12, 0.07), TEAL_DARK, chest)
    kit.limb((-0.26, 0.10, 1.12), (-0.30, 0.12, 1.46), 0.009, 0.006, STEEL, chest)   # antenna
    kit.blob((-0.30, 0.12, 1.48), (0.025, 0.025, 0.025), RED, chest)
    kit.blob((-0.30, -0.14, 1.05), (0.04, 0.04, 0.04), YELLOW, chest)          # a dial
    kit.limb((-0.27, -0.12, 0.98), (-0.27, -0.12, 1.20), 0.015, 0.03, STEEL_DARK, chest)   # wrench in the pocket
    for i in range(10):                                                         # the ringed tail
        u = i / 9
        r = 0.105 - 0.025 * u
        kit.blob((-0.24 - 0.40 * u, 0, 0.64 + 0.05 * u + 0.34 * u * u), (r * 0.85, r, r),
                 (RUST if i % 2 == 0 else CREAM) if i < 9 else PANDA_DARK, hips)


def make_mei():
    mei = build_person("Mei", _mei_sculpt, _mei_paint, _mei_props, jaw=(0.20, 0, 1.31), shoulder=MEI_SHOULDER)
    mei.scale = (0.72,) * 3
    return mei


def mei_rotor(mei):
    """The backpack turns into a little helicopter."""
    kit = tm.Parts()
    chest = {"Chest": 1.0}
    kit.limb((-0.26, 0, 1.12), (-0.26, 0, 1.30), 0.02, 0.02, STEEL, chest)
    for a in (0.3, 0.3 + HALF):
        kit.blob((-0.26, 0, 1.31), (0.5 * abs(math.cos(a)) + 0.03, 0.5 * abs(math.sin(a)) + 0.03, 0.01), STEEL_DARK, chest)
    kit.blob((-0.26, 0, 1.33), (0.04, 0.04, 0.03), RED, chest)
    return kit.to_object("MeiRotor", mei, fs.paint_material())


def mei_tablet(mei):
    kit = tm.Parts()
    kit.blob((0.06, -0.57, MEI_SHOULDER + 0.02), (0.07, 0.012, 0.05), BLACK, {"Hand_R": 1.0})
    kit.blob((0.06, -0.582, MEI_SHOULDER + 0.02), (0.06, 0.004, 0.042), (0.2, 0.9, 1.0, 1), {"Hand_R": 1.0})
    return kit.to_object("Tablet", mei, fs.paint_material())


# -- Master Hong, red-crowned crane, kung-fu master --
def _hong_sculpt(blob, limb):
    blob((0, 0, 0.82), (0.22, 0.24, 0.20))
    limb((0, 0, 0.86), (0, 0, 0.56), 0.22, 0.27)               # robe skirt
    blob((0.02, 0, 1.08), (0.20, 0.22, 0.22))
    blob((0.04, 0, 1.26), (0.17, 0.25, 0.13))
    limb((0.04, 0, 1.30), (0.11, 0, 1.58), 0.065, 0.05)       # the long neck
    limb((0.11, 0, 1.58), (0.09, 0, 1.72), 0.05, 0.05)
    blob((0.10, 0, 1.79), (0.115, 0.09, 0.09))
    for side, _ in SIDES:
        limb((0, 0.20 * side, SZ), (0, 0.46 * side, SZ), 0.08, 0.10)       # bell sleeves
        limb((0, 0.46 * side, SZ), (0, 0.66 * side, SZ), 0.10, 0.13)
        blob((0, 0.74 * side, SZ), (0.05, 0.10, 0.02))                    # wing-tip feathers
        for dx in (-0.05, 0.0, 0.05):
            limb((dx * 0.5, 0.76 * side, SZ), (dx, 0.93 * side, SZ - 0.01), 0.028, 0.01)
        y = 0.09 * side
        limb((0, y, 0.62), (0, y, 0.40), 0.035, 0.03)                     # long thin legs
        limb((0, y, 0.40), (0, y, 0.08), 0.03, 0.025)
        for dy in (-0.05, 0.0, 0.05):
            limb((0, y, 0.05), (0.17, y + 1.5 * dy, 0.03), 0.02, 0.01)
        limb((0, y, 0.05), (-0.08, y, 0.03), 0.018, 0.01)


def _hong_paint(x, y, z):
    ay = abs(y)
    arm = smoothstep(0.24, 0.27, ay) * smoothstep(1.22, 1.26, z)
    rgba = WHITE
    rgba = mix(rgba, BLACK, band(0.90, 0.98, z) * (1 - arm))                   # black sash
    rgba = mix(rgba, GOLD, band(0.56, 0.60, z))                                # gold hem
    rgba = mix(rgba, BLACK, arm * smoothstep(0.62, 0.66, ay))                  # black wing tips out of the sleeves
    rgba = mix(rgba, GOLD, arm * band(0.58, 0.62, ay))
    lapel = smoothstep(0.10, 0.14, x) * band(1.0, 1.34, z) * (1 - arm) * band(0.03 + 0.25 * (1.34 - z), 0.07 + 0.25 * (1.34 - z), ay)
    rgba = mix(rgba, GOLD, lapel)
    rgba = mix(rgba, BLACK, smoothstep(1.33, 1.36, z) * (1 - arm))             # black neck and face
    rgba = mix(rgba, WHITE, smoothstep(1.70, 1.73, z) * (1 - smoothstep(0.05, 0.08, x)))   # white nape
    rgba = mix(rgba, CROWN_RED, smoothstep(1.85, 1.87, z))                     # the red crown
    return mix(rgba, LEG_GREY, 1 - smoothstep(0.53, 0.55, z))


def _hong_props(kit):
    head, jaw, hand = {"Head": 1.0}, {"Jaw": 1.0}, {"Hand_R": 1.0}
    kit.limb((0.19, 0, 1.80), (0.42, 0, 1.75), 0.032, 0.008, BEAK_OLIVE, head)
    kit.limb((0.18, 0, 1.77), (0.36, 0, 1.74), 0.02, 0.006, BEAK_OLIVE, jaw)
    eyes(kit, 0.17, 0.06, 1.82, 0.026, (0.9, 0.55, 0.1, 1), head)
    for side, _ in SIDES:
        kit.blob((0.18, 0.065 * side, 1.855), (0.03, 0.055, 0.016), WHITE, head, rotation=(-20 * side, 0, 0))   # bushy brows
        kit.limb((0.17, 0.11 * side, 1.86), (0.10, 0.17 * side, 1.78), 0.012, 0.004, WHITE, head)
        kit.limb((0.18, 0.035 * side, 1.765), (0.25, 0.12 * side, 1.60), 0.008, 0.003, WHITE, head)          # moustache wisps
    for dy in (-0.025, 0.0, 0.025):
        kit.limb((0.15, dy, 1.735), (0.18, dy * 1.6, 1.52 + abs(dy) * 2), 0.013, 0.003, WHITE, head)        # wispy beard
    kit.limb((0.06, -0.72, SZ - 1.05), (0.06, -0.72, SZ + 0.55), 0.022, 0.022, BAMBOO, hand)               # walking staff
    for dz in (-0.7, -0.3, 0.1, 0.45):
        kit.limb((0.06, -0.72, SZ + dz), (0.06, -0.72, SZ + dz + 0.03), 0.028, 0.028, (0.45, 0.38, 0.18, 1), hand)
    kit.blob((0.10, -0.72, SZ + 0.42), (0.05, 0.05, 0.07), (0.85, 0.55, 0.15, 1), hand)                   # a gourd
    kit.limb((0.06, -0.72, SZ + 0.50), (0.10, -0.72, SZ + 0.46), 0.006, 0.006, RED, hand)


def make_hong():
    hong = build_person("Hong", _hong_sculpt, _hong_paint, _hong_props, jaw=(0.16, 0, 1.77))
    hong.scale = (1.1,) * 3
    return hong


# -- Grandma Bao, giant panda, dumpling chef and secret agency handler --
def _bao_sculpt(blob, limb):
    blob((0, 0, 0.90), (0.32, 0.34, 0.30))
    blob((0.05, 0, 1.12), (0.32, 0.34, 0.28))
    blob((0.02, 0, 1.30), (0.24, 0.36, 0.15))
    blob((0.06, 0, 1.58), (0.22, 0.24, 0.20))
    blob((0.24, 0, 1.52), (0.09, 0.10, 0.07))
    human_arms_legs(blob, limb, arm_r=0.11, leg_r=0.13,
                    hand=lambda side: blob((0, 0.76 * side, SZ), (0.09, 0.09, 0.08)))


def _bao_paint(x, y, z):
    ay = abs(y)
    arm = smoothstep(0.27, 0.30, ay) * smoothstep(1.20, 1.24, z)
    rgba = WHITE
    rgba = mix(rgba, BLACK, arm)
    rgba = mix(rgba, BLACK, band(1.22, 1.40, z) * (1 - smoothstep(0.05, 0.15, x)))      # panda shoulder band
    rgba = mix(rgba, BLACK, 1 - smoothstep(0.68, 0.72, z))
    apron = smoothstep(0.14, 0.2, x) * band(0.55, 1.26, z) * (1 - arm) * (1 - smoothstep(0.26, 0.29, ay))
    rgba = mix(rgba, APRON_RED, apron)
    rgba = mix(rgba, GOLD, apron * band(0.57, 0.61, z))
    return rgba


def _bao_props(kit):
    head, jaw = {"Head": 1.0}, {"Jaw": 1.0}
    for side, _ in SIDES:
        kit.blob((0.22, 0.085 * side, 1.62), (0.035, 0.065, 0.05), BLACK, head, rotation=(25 * side, 0, 0))   # eye patches
        kit.blob((0.01, 0.18 * side, 1.76), (0.05, 0.07, 0.07), BLACK, head)                                 # ears
        hoop(kit, (0.275, 0.07 * side, 1.60), 0.035, 0.006, GOLD, head, 10)                                  # little spectacles
    eyes(kit, 0.25, 0.08, 1.625, 0.022, (0.15, 0.08, 0.03, 1), head)
    kit.blob((0.33, 0, 1.53), (0.03, 0.045, 0.03), INK, head)
    kit.blob((0.27, 0, 1.46), (0.06, 0.07, 0.025), WHITE, jaw)
    kit.blob((0.0, 0, 1.80), (0.09, 0.09, 0.07), (0.85, 0.85, 0.82, 1), head)                                # bun
    kit.limb((0.0, -0.14, 1.83), (0.0, 0.14, 1.79), 0.012, 0.012, JADE, head)                               # jade hairpin
    kit.blob((0.0, 0.15, 1.79), (0.02, 0.02, 0.02), JADE, head)


def make_bao():
    bao = build_person("Bao", _bao_sculpt, _bao_paint, _bao_props, jaw=(0.25, 0, 1.49))
    bao.scale = (1.0,) * 3
    return bao


# -- Madame Jin, golden pheasant tycoon --
def _jin_sculpt(blob, limb):
    blob((0, 0, 0.95), (0.19, 0.22, 0.18))
    blob((0.04, 0, 1.14), (0.21, 0.23, 0.20))
    limb((0, 0, 0.92), (0, 0, 0.30), 0.20, 0.22)               # long qipao
    blob((-0.02, 0, 1.34), (0.18, 0.29, 0.10))                 # the barred cape
    limb((0.02, 0, 1.34), (0.05, 0, 1.48), 0.075, 0.065)
    blob((0.07, 0, 1.57), (0.12, 0.10, 0.11))
    for side, _ in SIDES:
        limb((0, 0.20 * side, SZ), (0, 0.46 * side, SZ), 0.065, 0.06)
        limb((0, 0.46 * side, SZ), (0, 0.66 * side, SZ), 0.06, 0.05)
        blob((0.0, 0.71 * side, SZ), (0.05, 0.05, 0.04))
        y = 0.09 * side
        limb((0, y, 0.40), (0, y, 0.12), 0.04, 0.035)
        blob((0.08, y, 0.05), (0.12, 0.06, 0.04))


def _jin_paint(x, y, z):
    ay = abs(y)
    arm = smoothstep(0.27, 0.30, ay) * smoothstep(1.25, 1.28, z)
    rgba = QIPAO
    flowers = smoothstep(0.80, 0.92, math.sin(28 * y) * math.sin(28 * z)) * smoothstep(0.05, 0.10, x)
    rgba = mix(rgba, GOLD, flowers * band(0.4, 1.2, z) * (1 - arm))            # gold flowers on the silk
    rgba = mix(rgba, GOLD, band(0.30, 0.35, z))                                # hem
    rgba = mix(rgba, GOLD, arm * band(0.60, 0.64, ay))                         # cuffs
    rgba = mix(rgba, FACE_GOLD, arm * smoothstep(0.65, 0.67, ay))
    cape = band(1.26, 1.43, z) * (1 - arm) * (1 - smoothstep(0.10, 0.16, x) * (1 - smoothstep(0.10, 0.13, ay)))
    bars = smoothstep(0.3, 0.7, math.sin(70 * z))
    rgba = mix(rgba, mix(AMBER, BLACK, 0.85 * bars), cape)                     # amber and black barred cape
    rgba = mix(rgba, FACE_GOLD, smoothstep(1.43, 1.46, z))
    return mix(rgba, (0.80, 0.68, 0.45, 1), 1 - smoothstep(0.29, 0.31, z))


def _jin_props(kit):
    head, jaw, hips = {"Head": 1.0}, {"Jaw": 1.0}, {"Hips": 1.0}
    kit.limb((0.08, 0, 1.66), (-0.08, 0, 1.71), 0.075, 0.06, GOLD, head)           # golden crest, swept back
    kit.limb((-0.08, 0, 1.71), (-0.30, 0, 1.58), 0.06, 0.015, GOLD, head)
    kit.limb((0.18, 0, 1.575), (0.27, 0, 1.55), 0.03, 0.01, (0.95, 0.85, 0.55, 1), head)
    kit.limb((0.17, 0, 1.545), (0.24, 0, 1.535), 0.02, 0.008, (0.95, 0.85, 0.55, 1), jaw)
    eyes(kit, 0.15, 0.055, 1.60, 0.026, EYE_Y, head)
    for side, _ in SIDES:
        kit.limb((0.17, 0.05 * side, 1.625), (0.14, 0.09 * side, 1.66), 0.007, 0.003, BLACK, head)        # lashes
        kit.blob((0.06, 0.11 * side, 1.52), (0.015, 0.015, 0.03), JADE, head)                             # jade earrings
    ring(kit, (0.03, 0, 1.43), 0.10, 0.09, 0.013, PEARL, {"Neck": 1.0})
    for i in range(8):                                                                                     # very long barred tail
        u0, u1 = i / 8, (i + 1) / 8
        p = lambda u: (-0.18 - 0.95 * u, 0.0, 0.95 - 0.78 * u + 0.12 * math.sin(PI * u))
        for dy in (-0.045, 0.045):
            a, b = p(u0), p(u1)
            kit.limb((a[0], dy, a[2]), (b[0], dy * (1 + u1), b[2]), 0.05 - 0.03 * u0, 0.05 - 0.03 * u1,
                     TAIL_BROWN if i % 2 == 0 else (0.15, 0.10, 0.05, 1), hips)


def make_jin():
    jin = build_person("Jin", _jin_sculpt, _jin_paint, _jin_props, jaw=(0.17, 0, 1.55))
    return jin


def fan_parts(kit, c, w, open_=1.0):
    """A jade fan, opening upwards from c, in the XZ plane."""
    for i in range(9):
        a = 0.25 + (PI - 0.5) * i / 8 * open_ + (1 - open_) * 1.2
        kit.limb(c, (c[0] + 0.30 * math.cos(a), c[1], c[2] + 0.30 * math.sin(a)), 0.012, 0.03, JADE, w)
    kit.blob((c[0], c[1], c[2] + 0.17), (0.20 * open_ + 0.04, 0.008, 0.13), (0.55, 0.90, 0.70, 1), w)
    kit.blob(c, (0.025, 0.025, 0.025), GOLD, w)


def jin_fan(jin):
    kit = tm.Parts()
    fan_parts(kit, (0.06, -0.72, SZ), {"Hand_R": 1.0})
    return kit.to_object("JadeFan", jin, fs.paint_material())


def loose_fan():
    s = fs.Set()
    for i in range(9):
        a = 0.25 + (PI - 0.5) * i / 8
        s.stick((0, 0, 0), (0.30 * math.cos(a), 0, 0.30 * math.sin(a)), 0.012, 0.03, JADE)
    s.ball((0, 0, 0.17), (0.24, 0.01, 0.13), (0.55, 0.90, 0.70, 1))
    return s.build("FanLoose")


# -- the Shadow Weasels, Jin's ninja henchmen --
def _weasel_sculpt(blob, limb):
    limb((0, 0, 0.78), (0.03, 0, 1.28), 0.19, 0.17)
    blob((0.01, 0, 0.86), (0.20, 0.21, 0.18))
    limb((0.03, 0, 1.28), (0.05, 0, 1.40), 0.09, 0.085)
    blob((0.07, 0, 1.50), (0.14, 0.12, 0.12))
    blob((0.20, 0, 1.47), (0.09, 0.065, 0.06))                 # pointy snout
    for side, _ in SIDES:
        blob((0.03, 0.09 * side, 1.61), (0.03, 0.04, 0.035))
    human_arms_legs(blob, limb, arm_r=0.06, leg_r=0.07, hip_y=0.09,
                    hand=lambda side: blob((0, 0.73 * side, SZ), (0.05, 0.05, 0.045)))


def _weasel_paint(sash):
    def paint(x, y, z):
        ay = abs(y)
        rgba = NINJA
        rgba = mix(rgba, WEASEL_FUR, band(1.47, 1.575, z) * smoothstep(0.03, 0.07, x))   # the eye slit
        rgba = mix(rgba, WEASEL_FUR, smoothstep(0.68, 0.70, ay) * smoothstep(1.2, 1.24, z))
        rgba = mix(rgba, sash, band(0.84, 0.91, z))
        return rgba
    return paint


def _weasel_props(sash):
    def props(kit):
        head, hips = {"Head": 1.0}, {"Hips": 1.0}
        eyes(kit, 0.16, 0.048, 1.52, 0.022, INK, head)
        kit.blob((0.29, 0, 1.47), (0.02, 0.025, 0.02), INK, head)
        for side, _ in SIDES:
            kit.limb((-0.06, 0.02 * side, 1.56), (-0.24, 0.07 * side, 1.42), 0.022, 0.012, sash, head)   # headband tails
            kit.blob((0.04, 0.09 * side, 1.62), (0.01, 0.025, 0.02), (0.9, 0.6, 0.6, 1), head)
        ring(kit, (0.06, 0, 1.56), 0.13, 0.11, 0.012, sash, head)
        kit.limb((-0.14, 0, 0.82), (-0.45, 0, 0.62), 0.05, 0.045, WEASEL_FUR, hips)                # long tail
        kit.limb((-0.45, 0, 0.62), (-0.70, 0, 0.70), 0.045, 0.035, WEASEL_FUR, hips)
        kit.limb((-0.70, 0, 0.70), (-0.82, 0, 0.80), 0.035, 0.02, BLACK, hips)
        kit.blob((0.16, -0.12, 0.87), (0.012, 0.04, 0.04), STEEL, hips, rotation=(45, 0, 0))     # shuriken
    return props


def make_weasels(count):
    looks = [(0.80, 0.08, 0.08, 1), (0.55, 0.10, 0.65, 1)]
    built = [build_person("Weasel", _weasel_sculpt, _weasel_paint(s), _weasel_props(s), jaw=(0.20, 0, 1.45)) for s in looks[:min(count, 2)]]
    out = built + [fs.clone(built[i % len(built)]) for i in range(count - len(built))]
    for i, w in enumerate(out):
        w.name = f"Weasel{i + 1}"
        w.scale = ((0.72, 0.68, 0.75, 0.70)[i % 4],) * 3
    return out


# -- festival-goers: rabbits in bright jackets --
def _rabbit_sculpt(blob, limb):
    blob((0, 0, 0.86), (0.22, 0.22, 0.22))
    blob((0.03, 0, 1.08), (0.19, 0.21, 0.19))
    limb((0.02, 0, 1.22), (0.04, 0, 1.32), 0.09, 0.09)
    blob((0.06, 0, 1.42), (0.15, 0.14, 0.15))
    blob((0.18, 0, 1.38), (0.07, 0.08, 0.06))
    for side, _ in SIDES:
        limb((-0.01, 0.06 * side, 1.52), (-0.04, 0.09 * side, 1.92), 0.045, 0.035)
    human_arms_legs(blob, limb, arm_r=0.06, leg_r=0.08, hip_y=0.10,
                    hand=lambda side: blob((0, 0.73 * side, SZ), (0.05, 0.05, 0.05)))


def _rabbit_paint(jacket, fur):
    def paint(x, y, z):
        ay = abs(y)
        arm = smoothstep(0.24, 0.27, ay) * smoothstep(1.22, 1.26, z)
        rgba = mix((0.15, 0.15, 0.2, 1), jacket, smoothstep(0.60, 0.63, z))
        rgba = mix(rgba, GOLD, band(0.86, 0.90, z) * (1 - arm))
        rgba = mix(rgba, fur, smoothstep(1.27, 1.30, z) * (1 - arm))
        rgba = mix(rgba, fur, arm * smoothstep(0.64, 0.67, ay))
        return mix(rgba, fur, 1 - smoothstep(0.13, 0.15, z))
    return paint


def _rabbit_props(fur):
    def props(kit):
        head = {"Head": 1.0}
        eyes(kit, 0.15, 0.06, 1.46, 0.025, (0.3, 0.15, 0.05, 1), head)
        kit.blob((0.245, 0, 1.40), (0.02, 0.03, 0.02), (0.95, 0.5, 0.6, 1), head)
        for side, _ in SIDES:
            kit.limb((0.02, 0.07 * side, 1.56), (0.0, 0.09 * side, 1.86), 0.02, 0.015, (0.95, 0.65, 0.7, 1), head)
    return props


def make_rabbits(count):
    looks = [((0.85, 0.10, 0.10, 1), (0.92, 0.90, 0.86, 1)), ((0.10, 0.45, 0.70, 1), (0.60, 0.45, 0.32, 1)),
             ((0.95, 0.65, 0.10, 1), (0.45, 0.42, 0.40, 1))]
    built = [build_person("Rabbit", _rabbit_sculpt, _rabbit_paint(j, f), _rabbit_props(f), jaw=(0.18, 0, 1.36))
             for j, f in looks[:min(count, 3)]]
    out = built + [fs.clone(built[i % len(built)]) for i in range(count - len(built))]
    for i, r in enumerate(out):
        r.name = f"Rabbit{i + 1}"
        r.scale = ((0.70, 0.66, 0.74, 0.68, 0.72)[i % 5],) * 3
    return out


def make_dog():
    return f2.make_dog()


def medal(who, at, w):
    kit = tm.Parts()
    kit.blob(at, (0.02, 0.06, 0.06), JADE, w)
    kit.blob((at[0] + 0.01, at[1], at[2]), (0.015, 0.03, 0.03), GOLD, w)
    for side in (-1, 1):
        kit.limb((at[0], 0.04 * side, at[2] + 0.05), (at[0] - 0.02, 0.0, at[2] + 0.18), 0.01, 0.01, RED, w)
    return kit.to_object("Medal", who, fs.paint_material())


# ================================================================ acting ==
def arm(pose, side, fwd=0.0, out=0.0, bend=0.0):
    down = 1.25 if side == "R" else -1.3
    pose["UpperArm_" + side] = (fwd, 0, down * (1 - out))
    pose["ForeArm_" + side] = (0, -bend if side == "L" else bend, 0)     # elbows bend forward (L: -yaw, R: +yaw)


def talk(shot_name, who, scale=1.0):
    out = []
    for t, v, line in VOICE.get(shot_name, ("", []))[1]:
        if v == who:
            words = len(line.replace("*", "").split())
            out.append((t, t + 0.35 + 0.33 * words * scale))
    return out


def flying(at, heading, flap=2.4, extra=None, spread=1.0):
    """A person-rig bird (Hong) in flight: wings beat, legs trail."""
    def act(pose, t):
        beat = math.sin(2 * math.pi * flap * t)
        for side in ("L", "R"):
            s = 1 if side == "L" else -1
            pose["UpperArm_" + side] = (0, 0, s * 0.55 * beat)
            pose["ForeArm_" + side] = (0, 0, s * 0.25 * beat)
            pose["Thigh_" + side] = (1.2, 0, 0)
            pose["Shin_" + side] = (-0.4, 0, 0)
        add_turn(pose, "Spine", pitch=0.5)
        pose["at"] = V(at(t))
        pose["heading"] = heading(t) if callable(heading) else heading
        return (extra(pose, t) or pose) if extra else pose
    return act


def crane_stance(pose, t, k=1.0, side="L"):
    """Kung-fu crane: one knee up, wings spread."""
    pose["Thigh_" + side] = (1.3 * k, 0, 0)          # knee raised in front
    pose["Shin_" + side] = (-1.7 * k, 0, 0)          # foot tucked back under it (knees bend one way)
    arm(pose, "L", out=1.0 * k, fwd=0.2 * k)
    arm(pose, "R", out=1.0 * k, fwd=0.2 * k)
    add_turn(pose, "Head", pitch=-0.1 * k)
    return pose


def aim(a, b):
    return math.atan2(b[1] - a[1], b[0] - a[0])


def text(body, at, size, colour=INK, rot=(HALF, 0, 0), glow=False):
    mat = fs.glow_material("T_" + body[:8], colour, 2.0) if glow else fs.flat_material("T_" + body[:8], colour)
    return fs.add_text(body, at, size, mat, rotation=rot)


def day_light(strength=1.0):
    return fs.add_lighting((0.50, 0.68, 0.95, 1), strength, (0.35, 0.45, -0.8), 4.0, (1.0, 0.96, 0.88))


def dusk_light():
    return fs.add_lighting((0.30, 0.25, 0.50, 1), 1.0, (0.7, 0.4, -0.3), 2.6, (1.0, 0.62, 0.42))


def night_light():
    return fs.add_lighting((0.06, 0.08, 0.22, 1), 1.5, (0.35, 0.6, -0.6), 2.2, (0.72, 0.80, 1.0))


def add_moon(at, r, dark_from=None, light_from=None):
    """A glowing full moon. Between dark_from and light_from it is swapped for a dark one."""
    bright = f1.glow_set(lambda g: g.ball(at, (r, r, r), PAPER), "Moon", (1.0, 0.94, 0.75, 1), 4.0)
    if dark_from is None:
        return bright, None
    s = fs.Set()
    s.ball(at, (r, r, r), (0.10, 0.10, 0.14, 1))
    dark = s.build("MoonDark")
    return bright, dark


def lanterns(points, name="Lanterns", r=0.32, lit=True):
    """Round red paper lanterns with gold caps and tassels."""
    caps = fs.Set()
    for p in points:
        caps.stick((p[0], p[1], p[2] + r * 1.05), (p[0], p[1], p[2] + r * 1.3), r * 0.45, r * 0.45, GOLD)
        caps.stick((p[0], p[1], p[2] - r * 1.05), (p[0], p[1], p[2] - r * 1.25), r * 0.4, r * 0.4, GOLD)
        caps.stick((p[0], p[1], p[2] - r * 1.25), (p[0], p[1], p[2] - r * 2.0), r * 0.12, r * 0.05, RED)
    caps.build(name + "Caps")
    if lit:
        return f1.glow_set(lambda g: [g.ball(p, (r, r, r * 1.15), LANTERN) for p in points], name, (1.0, 0.18, 0.04, 1), 1.6)
    s = fs.Set()
    for p in points:
        s.ball(p, (r, r, r * 1.15), (0.25, 0.04, 0.03, 1))
    return s.build(name + "Dark")


# ================================================================== sets ==
def great_wall_set(light=None):
    """The Great Wall: a walkway at z=3 along X, crenellated parapets, a watchtower, green hills."""
    s = fs.Set()
    fs.add_ground(s, HILL)
    s.box((0, 0, 1.5), (90, 4.4, 3.0), STONE)
    s.box((0, 0, 3.01), (90, 3.8, 0.02), STONE_LIGHT)
    for side in (-1, 1):
        s.box((0, 2.05 * side, 3.25), (90, 0.35, 0.5), STONE)
        for i in range(70):
            x = -45 + 1.3 * i
            if not 12 < x < 20:
                s.box((x, 2.05 * side, 3.75), (0.65, 0.36, 0.5), STONE)
    s.box((16, 0, 4.8), (7, 6.5, 9.6), STONE)                         # watchtower
    s.box((12.48, 0, 4.2), (0.06, 1.4, 2.4), (0.12, 0.08, 0.05, 1))
    for i in range(6):
        for side in (-1, 1):
            s.box((13.2 + 1.2 * i, 3.1 * side, 9.9), (0.6, 0.4, 0.6), STONE)
    s.box((16, 0, 10.8), (5, 4.6, 1.6), RED_WALL)                     # little pavilion on the tower
    s.box((16, 0, 11.9), (6.5, 6.0, 0.6), TILE_GREEN, taper=(1.0, 0.55))
    rng = random.Random(6)
    for _ in range(40):                                               # rolling hills
        x, y = rng.uniform(-150, 150), rng.choice((-1, 1)) * rng.uniform(25, 120)
        r = rng.uniform(12, 30)
        s.ball((x, y, -r * 0.3), (r, r, r * 0.7), (0.24 + rng.uniform(0, 0.08), 0.48 + rng.uniform(0, 0.08), 0.20, 1))
    for i in range(30):                                               # the wall snakes away over the far hills
        x = 40 + 5 * i
        y = 70 + 18 * math.sin(i / 4)
        z = 14 + 6 * math.sin(i / 3)
        s.box((x, y, z / 2), (5.4, 3.0, z), STONE)
    for _ in range(60):
        x, y = rng.uniform(-60, 60), rng.choice((-1, 1)) * rng.uniform(8, 30)
        s.stick((x, y, 0), (x, y, 2.0), 0.15, 0.12, WOOD)
        s.ball((x, y, 2.8), (1.4, 1.4, 1.2), (0.16, 0.40, 0.14, 1))
    s.build("GreatWall")
    (light or day_light)()


def dumpling_set():
    """Grandma Bao's dumpling shop: red walls, a round table, a counter of steamer towers, hanging lanterns."""
    s = fs.Set()
    s.box((0, 3, -0.05), (14, 12, 0.1), WOOD_DARK)
    s.box((0, 8.1, 2.0), (12, 0.2, 4.0), RED_WALL)
    s.box((-6.1, 3, 2.0), (0.2, 10, 4.0), RED_WALL)
    s.box((6.1, 3, 2.0), (0.2, 10, 4.0), RED_WALL)
    s.box((0, 3, 4.05), (12.4, 12, 0.1), WOOD_DARK)
    for x in (-4, 0, 4):
        s.box((x, 3, 3.95), (0.25, 10, 0.2), WOOD)
    s.stick((0, 3, 0), (0, 3, 0.70), 0.14, 0.12, WOOD)                 # round table
    s.stick((0, 3, 0.70), (0, 3, 0.78), 1.1, 1.1, WOOD)
    for a in (0.4, 2.0, 3.6, 5.2):
        x, y = 1.6 * math.cos(a), 3 + 1.6 * math.sin(a)
        s.stick((x, y, 0), (x, y, 0.42), 0.22, 0.2, WOOD)               # stools
    for x, y in ((-0.5, 2.6), (0.55, 2.7)):                             # steamers on the table
        s.stick((x, y, 0.78), (x, y, 0.95), 0.24, 0.24, BAMBOO)
        s.stick((x, y, 0.95), (x, y, 1.0), 0.24, 0.06, BAMBOO)
    s.stick((0.0, 3.5, 0.78), (0.0, 3.5, 0.92), 0.26, 0.26, BAMBOO)     # an open one, full of dumplings
    for k in range(5):
        a = 2 * PI * k / 5
        s.ball((0.13 * math.cos(a), 3.5 + 0.13 * math.sin(a), 0.95), (0.07, 0.07, 0.05), CREAM)
    s.box((-3.0, 6.6, 0.55), (4.2, 1.0, 1.1), WOOD)                     # counter
    s.box((-3.0, 6.6, 1.12), (4.4, 1.1, 0.06), WOOD_DARK)
    for x in (-4.4, -3.6, -2.4):
        for k in range(4):
            s.stick((x, 6.6, 1.15 + 0.18 * k), (x, 6.6, 1.31 + 0.18 * k), 0.3, 0.3, BAMBOO)
    s.box((3.0, 7.7, 1.6), (3.6, 0.5, 0.08), WOOD)                      # shelves of jars
    s.box((3.0, 7.7, 2.4), (3.6, 0.5, 0.08), WOOD)
    for i in range(6):
        s.ball((1.6 + 0.55 * i, 7.7, 1.82), (0.18, 0.18, 0.2), (0.15, 0.35, 0.55, 1) if i % 2 else (0.85, 0.80, 0.70, 1))
        s.ball((1.6 + 0.55 * i, 7.7, 2.62), (0.18, 0.18, 0.2), JADE if i % 2 else (0.85, 0.80, 0.70, 1))
    s.box((-5.98, 2.5, 2.2), (0.05, 2.4, 1.6), (0.98, 0.92, 0.75, 1))   # paper window
    for z in (1.6, 2.2, 2.8):
        s.box((-5.96, 2.5, z), (0.05, 2.4, 0.05), WOOD)
    s.build("DumplingShop")
    lanterns([(-4, 5, 3.2), (0, 5.6, 3.3), (4, 5, 3.2), (-2.4, 0.6, 3.3), (2.4, 0.6, 3.3)], r=0.35)
    text("BAO'S DUMPLINGS", (0, 7.98, 3.15), 0.42, GOLD)
    fs.add_lighting((0.45, 0.32, 0.25, 1), 0.5, (0.3, 0.6, -0.7), 0.8)
    f1.add_lamp((0, 2.5, 3.6), 260, (1.0, 0.85, 0.65))
    f1.add_lamp((-3, 5.5, 3.6), 140, (1.0, 0.8, 0.6))
    f1.add_lamp((3, 0.5, 3.6), 140, (1.0, 0.8, 0.6))


def market_set(dark_at=None):
    """The night market: a stone street along X, stalls both sides, red-walled houses, strings of lanterns."""
    s = fs.Set()
    fs.add_ground(s, (0.30, 0.28, 0.26, 1))
    s.box((0, 0, 0.01), (100, 8, 0.02), STONE)
    points = []
    rng = random.Random(8)
    for side in (-1, 1):
        for i, x in enumerate(range(-36, 37, 6)):
            s.box((x, 5.4 * side, 0.5), (4.2, 1.2, 1.0), WOOD)
            colour = (RED, YELLOW, (0.15, 0.55, 0.35, 1))[(i + (side > 0)) % 3]
            s.box((x, 5.0 * side, 2.7), (4.6, 2.2, 0.12), colour)
            for dx in (-2.0, 2.0):
                s.stick((x + dx, 4.2 * side, 0), (x + dx, 4.2 * side, 2.7), 0.05, 0.05, WOOD_DARK)
            for k in range(6):
                s.ball((x - 1.6 + 0.65 * k, 5.2 * side, 1.12), (0.18, 0.18, 0.16),
                       (RED, (1, 0.6, 0.1, 1), GOLD, (0.4, 0.7, 0.2, 1))[rng.randrange(4)])
            points.append((x - 1.2, 4.3 * side, 2.3))
            points.append((x + 1.2, 4.3 * side, 2.3))
            s.box((x, 10.5 * side, 3.5), (5.8, 6, 7.0), RED_WALL)                       # houses
            s.box((x, 10.5 * side, 7.4), (7.0, 7.2, 1.0), TILE_GREEN, taper=(1.0, 0.6))
            s.box((x, 7.48 * side, 4.6), (1.6, 0.06, 1.2), (0.98, 0.85, 0.5, 1))       # lit windows
    for x in range(-36, 37, 4):
        s.stick((x, -4.3, 4.6), (x, 4.3, 4.6), 0.015, 0.015, BLACK)
        points += [(x, -2.2, 4.2), (x, 0.0, 4.0), (x, 2.2, 4.2)]
    s.build("Market")
    lit = lanterns(points, "MarketLanterns", r=0.28)
    unlit = lanterns(points, "MarketLanterns", r=0.28, lit=False) if dark_at is not None else None
    dusk_light() if dark_at is None else night_light()
    for x in range(-32, 33, 8):
        f1.add_lamp((x, 0, 3.6), 260, (1.0, 0.65, 0.4))
    return lit, unlit


def bamboo_set():
    """A bamboo forest with a dirt path along X."""
    s = fs.Set()
    fs.add_ground(s, (0.30, 0.34, 0.18, 1))
    s.box((0, 0, 0.01), (200, 4.2, 0.02), (0.45, 0.36, 0.22, 1))
    rng = random.Random(12)
    for _ in range(300):
        x, y = rng.uniform(-40, 70), rng.uniform(-24, 24)
        if abs(y) < 2.8:
            continue
        h = rng.uniform(6, 11)
        lean = rng.uniform(-0.4, 0.4)
        s.stick((x, y, 0), (x + lean, y, h), 0.08, 0.06, BAMBOO_GREEN)
        for z in range(1, int(h), 1):
            s.stick((x + lean * z / h, y, z), (x + lean * z / h, y, z + 0.06), 0.09, 0.09, BAMBOO_NODE)
        s.ball((x + lean, y, h), (1.1, 1.1, 0.6), LEAF)
    s.build("Bamboo")
    fs.add_lighting((0.42, 0.42, 0.62, 1), 0.9, (0.7, 0.4, -0.35), 2.8, (1.0, 0.7, 0.48))


def make_dragon_boat(colour, trim, name):
    """A dragon boat along +X: dragon head at the bow, tail at the stern, a drum up front."""
    s = fs.Set()
    s.box((0, 0, 0.30), (8.0, 1.3, 0.5), colour, taper=(0.8, 1.0))
    s.box((0, 0, 0.56), (8.1, 1.36, 0.06), trim)
    for x in (-2.6, -1.2, 0.2, 1.6):
        s.box((x, 0, 0.50), (0.25, 1.2, 0.05), WOOD)
    s.stick((4.0, 0, 0.5), (4.5, 0, 1.6), 0.28, 0.22, colour)         # dragon neck
    s.box((4.85, 0, 1.75), (0.8, 0.5, 0.45), colour)                    # head
    s.box((5.25, 0, 1.58), (0.5, 0.42, 0.12), RED)                      # open jaw
    for side in (-1, 1):
        s.ball((4.95, 0.22 * side, 1.92), (0.1, 0.07, 0.1), PAPER)
        s.ball((5.0, 0.26 * side, 1.92), (0.05, 0.04, 0.06), INK)
        s.stick((4.6, 0.15 * side, 1.95), (4.3, 0.25 * side, 2.4), 0.05, 0.02, trim)     # horns
        s.stick((5.2, 0.2 * side, 1.7), (5.3, 0.7 * side, 1.4), 0.015, 0.008, trim)      # whiskers
    s.stick((-4.0, 0, 0.5), (-4.6, 0, 1.4), 0.2, 0.08, colour)           # tail
    s.box((-4.7, 0, 1.5), (0.5, 0.05, 0.6), trim)
    s.stick((2.9, 0, 0.55), (2.9, 0, 0.9), 0.32, 0.32, RED)             # drum
    s.stick((2.9, 0, 0.9), (2.9, 0, 0.93), 0.33, 0.33, CREAM)
    return s.build(name)


BOAT_SEATS = {"drum": (3.55, 0, 0.55), "front": (1.6, 0, 0.55), "back": (-1.2, 0, 0.55),
              "w1": (1.6, 0.35, 0.55), "w2": (0.2, -0.35, 0.55), "w3": (-1.2, 0.35, 0.55), "crate": (-2.8, 0, 0.6)}


def river_set():
    """A night river along X: willows, lantern posts, a stone bridge at x=60, the mountain ahead."""
    s = fs.Set()
    s.box((0, 0, -0.05), (400, 16, 0.1), WATER)
    for side in (-1, 1):
        s.box((0, (8 + 30) * side, 0.3), (400, 60, 0.6), (0.18, 0.30, 0.14, 1))
        s.box((0, 8.1 * side, 0.35), (400, 0.4, 0.7), STONE)
        for x in range(-100, 260, 14):
            xx = x + 5 * side
            s.stick((xx, 11 * side, 0.6), (xx, 11 * side, 3.6), 0.2, 0.15, WOOD_DARK)
            s.ball((xx, 11 * side, 4.0), (2.2, 2.2, 2.6), (0.14, 0.32, 0.12, 1))
    s.box((60, 0, 4.8), (3.4, 22, 0.5), STONE)                          # bridge
    for side in (-1, 1):
        s.box((60, 6.6 * side, 2.3), (3.0, 1.2, 4.6), STONE)
        s.box((60, 0.0 + 5 * side, 5.3), (3.4, 12, 0.5), STONE)
        for k in range(8):
            s.stick((58.4, 1.4 * k - 5, 5.05), (58.4, 1.4 * k - 5, 5.8), 0.07, 0.07, RED_WALL)
    s.ball((230, 40, -20), (60, 50, 70), ROCK)                          # the mountain, temple lit on top
    s.box((215, 30, 50), (6, 6, 4), RED_WALL)
    s.box((215, 30, 52.6), (8, 8, 1.2), TILE_GREEN, taper=(1.0, 0.5))
    s.build("River")
    pts = [(x, 8.6 * side, 2.2) for x in range(-90, 250, 8) for side in (-1, 1)]
    posts = fs.Set()
    for p in pts:
        posts.stick((p[0], p[1], 0.6), (p[0], p[1], 1.85), 0.05, 0.05, WOOD_DARK)
    posts.build("Posts")
    lanterns(pts, "RiverLanterns", r=0.3)
    night_light()
    add_moon((180, 140, 70), 9)
    for x in range(-40, 200, 20):
        f1.add_lamp((x, 0, 4.0), 300, (1.0, 0.6, 0.35))


def ascent_set():
    """Stone stairs up the mountain along +Y: step i is at y=0.6i, top z=0.3(i+1). Lanterns, cliffs, the moon."""
    s = fs.Set()
    fs.add_ground(s, ROCK)
    for i in range(70):
        s.box((0, 0.6 * i, 0.15 * (i + 1)), (3.0, 0.62, 0.3 * (i + 1)), STONE)
    for side in (-1, 1):
        for i in range(0, 70, 2):
            s.box((2.2 * side, 0.6 * i + 0.6, 0.15 * (i + 3)), (1.4, 1.3, 0.3 * (i + 3)), ROCK)
        for k in range(12):
            s.ball((14 * side, 4 * k, 2 * k), (8, 6, 10 + 2 * k), (0.30 + 0.02 * (k % 3), 0.28, 0.27, 1))
            s.stick((5 * side, 4 * k + 2, 0.3 * (k * 6.7 + 1) + 0.6), (5 * side, 4 * k + 2, 0.3 * (k * 6.7 + 1) + 3.4), 0.2, 0.12, WOOD_DARK)
            s.ball((5 * side, 4 * k + 2, 0.3 * (k * 6.7 + 1) + 4.2), (1.8, 1.8, 1.0), (0.12, 0.30, 0.16, 1))
    s.box((0, 46, 22.5), (8, 6, 4), RED_WALL)
    s.box((0, 46, 25.0), (10, 8, 1.2), TILE_GREEN, taper=(1.0, 0.5))
    s.build("Stairs")
    pts = [(1.7 * side, 0.6 * i, 0.3 * (i + 1) + 1.5) for i in range(4, 70, 8) for side in (-1, 1)]
    posts = fs.Set()
    for p in pts:
        posts.stick((p[0], p[1], p[2] - 1.5), (p[0], p[1], p[2] - 0.35), 0.05, 0.05, WOOD_DARK)
    posts.build("StairPosts")
    lanterns(pts, "StairLanterns", r=0.26)
    night_light()
    add_moon((-30, 150, 60), 10)
    for i in range(6, 70, 14):
        f1.add_lamp((0, 0.6 * i, 0.3 * (i + 1) + 3.0), 260, (1.0, 0.65, 0.4))


MIRROR_AT = V((-9.0, 7.0, 7.0))
MOON_AT = V((-40.0, 170.0, 40.0))
PANEL = V((6.5, 4.5, 0))


def temple_set():
    """Madame Jin's mountain-top temple: a pagoda, a courtyard, two stone lions, the control panel,
    and the scaffold that holds the giant mirror (the mirror itself is make_mirror())."""
    s = fs.Set()
    fs.add_ground(s, ROCK)
    s.box((0, 4, 0.02), (28, 24, 0.04), STONE_LIGHT)
    s.box((0, 16, 0.4), (13, 8, 0.8), STONE)                            # pagoda
    s.box((0, 16, 2.6), (9, 6, 3.6), RED_WALL)
    s.box((0, 16, 4.8), (11.5, 8.2, 0.8), TILE_GREEN, taper=(1.0, 0.55))
    s.box((0, 16, 6.0), (6, 4, 1.8), RED_WALL)
    s.box((0, 16, 7.3), (8, 5.6, 0.7), TILE_GREEN, taper=(1.0, 0.5))
    s.box((0, 16, 8.3), (3.4, 2.4, 1.3), RED_WALL)
    s.box((0, 16, 9.3), (4.6, 3.4, 0.6), TILE_GREEN, taper=(1.0, 0.3))
    s.stick((0, 16, 9.5), (0, 16, 11.0), 0.12, 0.03, GOLD)
    s.box((0, 12.95, 1.9), (2.2, 0.1, 2.8), (0.25, 0.12, 0.05, 1))
    for x in (-4.0, -2.0, 2.0, 4.0):
        s.stick((x, 12.6, 0.8), (x, 12.6, 4.4), 0.18, 0.18, RED)
    for x in (-2.6, 2.6):                                               # stone lions
        s.box((x, -1.0, 0.45), (1.3, 1.3, 0.9), STONE)
        s.ball((x, -1.0, 1.4), (0.55, 0.6, 0.6), STONE_LIGHT)
        s.ball((x, -1.25, 1.9), (0.42, 0.42, 0.42), STONE_LIGHT)
        for k in range(6):
            a = 2 * PI * k / 6
            s.ball((x + 0.42 * math.cos(a), -1.1, 1.95 + 0.42 * math.sin(a)), (0.16, 0.16, 0.16), STONE)
    s.stick((MIRROR_AT.x, MIRROR_AT.y, 0), (MIRROR_AT.x, MIRROR_AT.y, MIRROR_AT.z - 0.5), 0.5, 0.35, STEEL_DARK)   # mirror post
    for a in range(3):
        ang = 2 * PI * a / 3
        s.stick((MIRROR_AT.x + 3 * math.cos(ang), MIRROR_AT.y + 3 * math.sin(ang), 0),
                (MIRROR_AT.x, MIRROR_AT.y, MIRROR_AT.z - 1.5), 0.12, 0.12, STEEL)
    s.box(PANEL + V((0, 0, 0.6)), (1.2, 0.7, 1.2), STEEL_DARK)          # control panel
    s.box(PANEL + V((0, -0.1, 1.25)), (1.2, 0.6, 0.1), STEEL)
    s.stick(PANEL + V((0.4, -0.2, 1.3)), PANEL + V((0.4, -0.2, 1.75)), 0.03, 0.03, STEEL)
    s.ball(PANEL + V((0.4, -0.2, 1.78)), (0.07, 0.07, 0.07), RED)
    for k in range(8):                                                  # crates of mirror tiles
        s.box((9 + 1.2 * (k % 3), -2 + 1.3 * (k // 3), 0.5), (1.0, 1.0, 1.0), WOOD)
    rng = random.Random(4)
    for k in range(40):                                                 # the mountain falls away all round
        a = 2 * PI * k / 40
        R = rng.uniform(26, 34)
        s.ball((R * math.cos(a), 4 + R * math.sin(a), -12), (9, 9, 12), (0.28, 0.26, 0.26, 1))
    for k in range(25):
        x, y = rng.uniform(-200, 200), rng.uniform(80, 240)
        s.ball((x, y, -40), (40, 30, rng.uniform(40, 80)), (0.10, 0.12, 0.20, 1))   # distant peaks
    for k in range(10):
        s.ball((-13 + 1.2 * (k % 2), -6 + 2.5 * k, 0.4), (0.7, 0.7, 0.4), ROCK)
    s.build("Temple")
    f1.glow_set(lambda g: [g.ball(PANEL + V((-0.35 + 0.25 * k, -0.35, 1.32)), (0.06, 0.03, 0.04), (0.2, 1, 0.3, 1)) for k in range(3)],
                "PanelLights", (0.2, 1.0, 0.3, 1), 4.0)
    text("JIN", (0, 12.85, 3.8), 0.7, GOLD)
    pts = [(x, 12.4, 3.6) for x in (-3.0, 3.0)] + [(x, -6.0, 2.4) for x in (-6, -2, 2, 6)] + [(-12, y, 2.4) for y in (0, 6, 12)] + [(12, y, 2.4) for y in (6, 12)]
    posts = fs.Set()
    for p in pts:
        if p[2] < 3:
            posts.stick((p[0], p[1], 0), (p[0], p[1], p[2] - 0.32), 0.06, 0.06, WOOD_DARK)
    posts.build("TemplePosts")
    lanterns(pts, "TempleLanterns", r=0.35)
    night_light()
    f1.add_lamp((0, 2, 5.0), 600, (1.0, 0.7, 0.45))
    f1.add_lamp((0, 10, 4.0), 400, (1.0, 0.6, 0.4))
    f1.add_lamp((-6, 4, 4.0), 300, (0.8, 0.85, 1.0))


def make_mirror():
    """The giant mirror dish. Faces +X before turning; origin at its centre."""
    s = fs.Set()
    s.ball((0, 0, 0), (0.35, 4.6, 4.6), STEEL_DARK)
    s.ball((-0.25, 0, 0), (0.25, 2.0, 2.0), STEEL)
    for k in range(24):
        a0, a1 = 2 * PI * k / 24, 2 * PI * (k + 1) / 24
        s.stick((0.12, 4.5 * math.cos(a0), 4.5 * math.sin(a0)), (0.12, 4.5 * math.cos(a1), 4.5 * math.sin(a1)), 0.14, 0.14, GOLD)
    back = s.build("MirrorBack")
    face = f1.glow_set(lambda g: g.ball((0.22, 0, 0), (0.18, 4.4, 4.4), MIRROR), "MirrorFace", (0.75, 0.85, 1.0, 1), 0.9)
    back.parent = face
    return face


def make_dragon_kite():
    """Madame Jin's mechanical dragon kite: a long red body, paper wings, gears; a gold deck at the origin."""
    s = fs.Set()
    s.box((0, 0, -0.1), (2.4, 1.8, 0.2), GOLD)
    prev = None
    for i in range(16):
        x = 2.4 - 0.75 * i
        z = -0.45 + 0.35 * math.sin(0.8 * i)
        r = 0.55 - 0.025 * i
        p = (x, 0, z)
        if prev:
            s.stick(prev, p, r + 0.02, r, RED)
        s.ball((x, 0, z + r * 0.8), (0.12, 0.10, 0.18), GOLD)           # spines
        prev = p
    s.box((3.3, 0, -0.1), (1.4, 0.95, 0.85), RED)                       # head
    s.box((3.9, 0, -0.45), (1.0, 0.85, 0.22), (0.5, 0.02, 0.04, 1))     # jaw
    for side in (-1, 1):
        s.ball((3.55, 0.36 * side, 0.18), (0.16, 0.12, 0.16), EYE_Y)
        s.ball((3.65, 0.40 * side, 0.18), (0.07, 0.06, 0.08), INK)
        s.stick((3.0, 0.3 * side, 0.3), (2.4, 0.6 * side, 1.2), 0.08, 0.03, GOLD)       # horns
        s.stick((4.0, 0.4 * side, -0.2), (4.6, 1.6 * side, -0.6), 0.03, 0.01, GOLD)     # whiskers
        s.box((0.0, 2.4 * side, 0.2), (2.6, 3.4, 0.05), (0.95, 0.85, 0.55, 1), 0.25 * side, taper=(0.4, 1.0))   # paper wings
        for k in range(4):
            s.stick((0.0, 0.8 * side, 0.22), (-1.2 + 0.8 * k, 4.0 * side, 0.22), 0.04, 0.03, RED)
        s.stick((-0.6, 1.0 * side, -0.4), (-0.6, 1.0 * side, -0.1), 0.22, 0.22, STEEL)  # gears
    s.box((-9.6, 0, -0.6), (0.8, 0.08, 1.2), GOLD)                      # tail fin
    return s.build("DragonKite")


KITE_DECK = (0.0, 0.0, 0.0)


def sky_city():
    """Far below the kite: the city at night as a carpet of lantern lights, clouds, the moon."""
    s = fs.Set()
    s.box((0, 0, -0.05), (4000, 4000, 0.1), (0.03, 0.04, 0.08, 1))
    rng = random.Random(9)
    for _ in range(26):
        s.ball((rng.uniform(-140, 140), rng.uniform(-60, 160), rng.uniform(30, 55)), (rng.uniform(6, 12), rng.uniform(5, 9), rng.uniform(2, 3.5)), (0.55, 0.58, 0.72, 1))
    s.build("Clouds")
    f1.glow_set(lambda g: [g.ball((rng.uniform(-260, 260), rng.uniform(-120, 420), 0.3), (0.6, 0.6, 0.6), LANTERN) for _ in range(900)],
                "CityLights", (1.0, 0.45, 0.12, 1), 6.0)
    night_light()


# ================================================================ shots ==
def shot_cold_open(shot):
    """Night. Madame Jin's mountain temple. She unveils the giant mirror to her weasels and points her fan at the moon."""
    temple_set()
    add_moon(MOON_AT, 12)
    mirror = make_mirror()
    to_moon = aim(MIRROR_AT, MOON_AT)
    up = math.atan2(MOON_AT.z - MIRROR_AT.z, (MOON_AT.xy - MIRROR_AT.xy).length)
    K.mover(shot, mirror, MIRROR_AT, lambda t: to_moon - 0.9 * (1 - ramp(t, 12, 18)), pitch=lambda t: -up * ramp(t, 12, 18))
    jin = make_jin()
    jin_fan(jin)

    def j_act(pose, t):
        point = pulse(t, 13.0, 19.0, 0.4)
        arm(pose, "R", fwd=1.2 + 0.4 * point, out=0.3, bend=0.4 * (1 - point))
        fanning = 1 - point
        pose["ForeArm_R"] = (0, 0.6 * fanning + 0.25 * fanning * math.sin(5 * t), 0)
        add_turn(pose, "Head", pitch=-0.35 * point)
        laugh = pulse(t, 20.0, 23.5, 0.3)
        add_turn(pose, "Chest", pitch=-0.25 * laugh * (0.5 + 0.5 * math.sin(14 * t)))
        if t > 12:
            pose["heading"] = HALF + 0.7 * ramp(t, 12, 13)
        return pose

    shot.actor(jin, K.person(at=(0, 3.0, 0), heading=-HALF, extra=j_act, talk=talk("cold_open", "JIN")))
    weasels = make_weasels(5)
    for i, w in enumerate(weasels):
        spot = V((-4.8 + 2.4 * i, 0.2 - 0.5 * (i % 2), 0))
        shot.actor(w, K.person(at=spot, heading=HALF, talk=talk("cold_open", "WEASEL") if i == 1 else (),
                               extra=lambda pose, t, i=i: arm(pose, "R", fwd=0.3, out=1.9 * pulse(t, 20.2 + 0.1 * i, 24, 0.3), bend=0.3) or
                               pose.update(lift=0.25 * abs(math.sin(6 * t + i)) * pulse(t, 20.2, 24, 0.3)) or pose))
    shot.camera(lambda t: V((14 - 8 * ramp(t, 0, 10), -16 + 6 * ramp(t, 0, 10), 8 - 4 * ramp(t, 0, 10))), (0, 6, 3.0), lens=26)
    shot.cut(4.5, 9.0, (0.6, -2.2, 1.7), (0, 3.0, 1.55), lens=40)
    shot.cut(12.0, 19.0, (2.0, -14.0, 1.6), lambda t: MIRROR_AT.lerp(MOON_AT, 0.12 * ramp(t, 12, 18)) + V((0, 0, 1.5)), lens=22)
    shot.cut(19.5, 24.0, (0.8, -3.4, 1.3), (0.0, 2.5, 1.5), lens=30)
    shot.label("MADAME JIN", (0, 3.0, 2.2), 5.0, 9.0, character=True)


def shot_title(shot):
    great_wall_set()
    shot.camera(lambda t: V((-30 + 3 * t, -16, 9.0)), lambda t: V((10 + 3 * t, 10, 7.0)), lens=28)
    shot.caption("SECRET AGENT TURKEY 6", 0.4, 6, y=0.30, size=0.105, colour=YELLOW, keep=True)
    shot.caption("ENTER THE", 1.0, 6, y=0.10, size=0.13, colour=PAPER, keep=True)
    shot.caption("DRAGON KITE", 1.6, 6, y=-0.11, size=0.21, colour=RED, keep=True)
    shot.caption(f"a film by {f1.DIRECTOR}", 2.6, 6, y=-0.4, x=-0.45, size=0.055, colour=PAPER, keep=True)


WALL_Z = 3.0


def shot_great_wall(shot):
    """Dog walks the Great Wall. Master Hong in a crane stance, then a staff spin. Mei pops up from the battlements."""
    great_wall_set()
    dog = make_dog()
    d_path = Path([(0, -16, -0.4, WALL_Z), (7.0, -3.2, -0.4, WALL_Z), (40, -3.2, -0.4, WALL_Z)])
    shot.actor(dog, K.turkey_actor(d_path, talk=talk("great_wall", "DOG"), seed=0.3,
                                   extra=lambda pose, t: pose.update(heading=d_path.heading(t) if t < 7 else 0.15 - 0.9 * pulse(t, 17, 26, 0.5)) or pose,
                                   startle=17.0))
    hong = make_hong()
    H = V((0.2, 0.3, WALL_Z))

    def h_act(pose, t):
        stance = 1 - ramp(t, 7.5, 8.2)
        crane_stance(pose, t, stance)
        pose["at"] = H
        pose["heading"] = -HALF + 0.4 + (-PI + HALF - 0.4) * ramp(t, 7.5, 8.2) + 2 * PI * ramp(t, 13.0, 14.2)
        spin = pulse(t, 13.0, 14.4, 0.2)
        arm(pose, "R", fwd=1.4 * spin, out=0.3 * spin)
        bow = pulse(t, 9.0, 10.6, 0.3)
        add_turn(pose, "Spine", pitch=0.5 * bow)
        return pose

    shot.actor(hong, K.person(at=H, extra=h_act, talk=talk("great_wall", "HONG")))
    mei = make_mei()
    mei_tablet(mei)

    def m_act(pose, t):
        pose["at"] = V((2.2, -1.35, WALL_Z - 1.4 + 1.4 * ramp(t, 16.5, 17.0) + 0.5 * pulse(t, 17.0, 17.6, 0.2)))
        pose["heading"] = PI - 0.5
        wave = pulse(t, 17.2, 20.0, 0.3)
        arm(pose, "L", fwd=0.3 * wave, out=1.1 * wave + 0.2 * math.sin(10 * t) * wave)
        arm(pose, "R", fwd=0.9, bend=1.4)
        return pose

    shot.actor(mei, K.person(at=(2.2, -1.35, WALL_Z), extra=m_act, talk=talk("great_wall", "MEI")))
    shot.camera(lambda t: d_path.at(min(t, 7.0)) + V((4.5, -6.5, 3.0)), lambda t: d_path.at(min(t, 7.0)) + V((3.0, 0, 1.0)), lens=30)
    shot.cut(7.0, 11.0, (-1.4, -3.2, 4.7), H + V((0, 0, 1.7)), lens=38)
    shot.cut(11.0, 15.0, (-1.0, -6.5, 6.2), H + V((-1.2, 0, 1.0)), lens=30)
    shot.cut(16.5, 21.0, (4.0, -4.6, 4.2), V((2.2, -1.35, WALL_Z + 0.9)), lens=40)
    shot.cut(23.0, 26.0, (0.5, -6.8, 5.8), (-0.6, -0.4, WALL_Z + 0.9), lens=32)
    shot.label("MASTER HONG", H + V((0, 0, 2.5)), 7.5, 11.0, character=True)
    shot.label("MEI", V((2.2, -1.35, WALL_Z + 1.5)), 17.2, 21.0, character=True)


def shot_dumpling(shot):
    """Bao's dumpling shop, the agency's secret front. A hologram of the mirror over the dumplings."""
    dumpling_set()
    dog, hong, mei, bao = make_dog(), make_hong(), make_mei(), make_bao()
    shot.actor(dog, K.turkey_actor(at=(1.55, 2.4, 0), heading=PI - 0.3, talk=talk("dumpling", "DOG"), seed=0.4,
                                   look=lambda t: (0.3 * pulse(t, 6, 12, 0.5), 0.3 * pulse(t, 6, 12, 0.5))))
    shot.actor(hong, K.person(at=(-1.6, 2.6, 0), heading=-0.2, talk=talk("dumpling", "HONG"),
                              extra=lambda pose, t: arm(pose, "R", fwd=0.5, bend=0.4) or arm(pose, "L", fwd=0.9 * pulse(t, 12, 15, 0.4), bend=1.2) or pose))
    mei_tablet(mei)
    shot.actor(mei, K.person(at=(0.35, 4.6, 0), heading=-HALF - 0.1, talk=talk("dumpling", "MEI"),
                             extra=lambda pose, t: arm(pose, "R", fwd=1.0, bend=1.3) or arm(pose, "L", fwd=0.8 * pulse(t, 6, 10, 0.3), out=0.5 * pulse(t, 6, 10, 0.3)) or pose))
    b_path = Path([(0, -3.0, 6.0, 0), (2.0, -3.0, 6.0, 0), (4.5, -1.1, 4.4, 0), (40, -1.1, 4.4, 0)])
    shot.actor(bao, K.person(b_path, talk=talk("dumpling", "BAO"),
                             extra=lambda pose, t: (pose.update(heading=-HALF + 0.3) if t > 4.5 else None) or
                             arm(pose, "R", fwd=0.8 * pulse(t, 16, 20, 0.4), out=0.2, bend=0.6 * pulse(t, 16, 20, 0.4)) or pose))
    holo = fs.Set()
    holo.ball((0, 0, 0), (0.45, 0.45, 0.02), (0.3, 0.9, 1.0, 1))
    disc = holo.build("HoloBase")
    hm = f1.glow_set(lambda g: (g.box((0, 0, 0.18), (0.4, 0.4, 0.26), (0.3, 0.9, 1.0, 1), taper=(1.0, 0.1)),
                                 g.ball((-0.08, 0, 0.40), (0.015, 0.13, 0.13), (0.3, 0.9, 1.0, 1)),
                                 g.ball((0.18, 0.15, 0.62), (0.05, 0.05, 0.05), (0.3, 0.9, 1.0, 1))), "Holo", (0.3, 0.9, 1.0, 1), 1.0)
    for o in (disc, hm):
        K.mover(shot, o, V((0.0, 3.0, 0.80)), lambda t: 0.4 * t)
        K.show(shot, o, 6.0)
    shot.camera(lambda t: V((0.3 * math.sin(0.2 * t), -3.2 + 0.6 * ramp(t, 0, 22), 2.4)), (0, 3.2, 1.0), lens=28)
    shot.cut(1.0, 6.0, (-0.6, 1.4, 1.9), lambda t: b_path.at(t) + V((0, 0, 1.6)), lens=34)
    shot.cut(6.0, 10.0, (0.8, 0.6, 1.5), (0.0, 3.3, 1.3), lens=35)
    shot.cut(12.0, 15.0, (0.0, 1.0, 1.9), (-1.6, 2.6, 1.9), lens=40)
    shot.cut(17.5, 22.0, (-0.2, 1.6, 1.6), (-1.1, 4.4, 1.6), lens=38)
    shot.label("GRANDMA BAO", lambda t: b_path.at(t) + V((0, 0, 2.2)), 1.5, 5.5, character=True)


def shot_night_market(shot):
    """Lantern Festival eve. The trio stroll the market among rabbit shoppers. Weasels sneak past with a crate."""
    market_set()
    dog, hong, mei = make_dog(), make_hong(), make_mei()
    d_path = Path([(0, -14, -0.6, 0), (14, -2, -0.6, 0), (18.5, -2, -0.6, 0), (22.0, 6, -0.6, 0), (30, 22, -0.6, 0)])
    m_path = Path([(0, -15.5, 0.6, 0), (9, -8.3, 0.6, 0), (12.5, -8.3, 2.8, 0), (14.5, -5.4, 0.8, 0), (18.5, -3.3, 0.8, 0), (22.0, 4.5, 0.8, 0), (30, 20, 0.8, 0)])
    h_path = Path([(0, -16.5, -0.2, 0), (14, -3.5, -0.2, 0), (18.5, -3.5, -0.2, 0), (22.0, 5.0, -0.2, 0), (30, 21, -0.2, 0)])
    shot.actor(dog, K.turkey_actor(d_path, talk=talk("night_market", "DOG"), seed=0.3,
                                   look=lambda t: (-0.6 * pulse(t, 15, 19, 0.4), 0.2), startle=20.0))
    shot.actor(mei, K.person(m_path, talk=talk("night_market", "MEI"),
                             extra=lambda pose, t: (pose.update(heading=HALF) if 9 < t < 12.5 else None) or pose))
    shot.actor(hong, K.person(h_path, talk=talk("night_market", "HONG"),
                              extra=lambda pose, t: arm(pose, "R", fwd=1.3 * pulse(t, 20.6, 22.5, 0.3)) or pose))
    rabbits = make_rabbits(7)
    rng = random.Random(2)
    for i, r in enumerate(rabbits):
        if i < 4:
            x0 = -24 + 13 * i
            side = (-1, 1)[i % 2]
            p = Path([(0, x0, 2.8 * side, 0), (30, x0 + (12 if side > 0 else -10), 2.8 * side, 0)])
            shot.actor(r, K.person(p, look=lambda t, i=i: 0.5 * math.sin(0.4 * t + i)))
        else:
            spot = V((-6 + 8 * (i - 4), 4.2 * (-1) ** i, 0))
            shot.actor(r, K.person(at=spot, heading=HALF * (1 if spot.y < 0 else -1) + PI * 0 + (PI if spot.y > 0 else 0) * 0,
                                   extra=lambda pose, t, i=i: arm(pose, "R", fwd=0.7 + 0.2 * math.sin(2 * t + i), bend=0.6) or pose))
    weasels = make_weasels(2)
    crate = fs.Set()
    crate.box((0, 0, 0), (2.4, 0.9, 0.7), WOOD)
    crate.box((0, -0.46, 0), (2.4, 0.02, 0.15), RED)
    c_obj = crate.build("Crate")
    text("MIRROR - FRAGILE", (0, -0.47, 0.18), 0.16, INK).parent = c_obj
    w_path = Path([(0, 34, -2.6, 0), (14.0, 26, -2.6, 0), (18.5, 2, -2.6, 0), (22.0, -14, -2.6, 0), (30, -40, -2.6, 0)])
    for i, w in enumerate(weasels):
        p = w_path.after(0.0, dx=1.3 * (1 if i else -1))
        shot.actor(w, K.person(p, talk=talk("night_market", "WEASEL") if i == 0 else (),
                               extra=lambda pose, t: arm(pose, "R", fwd=0.2, out=0.0, bend=2.6) or arm(pose, "L", fwd=0.2, bend=2.6) or pose))
    K.mover(shot, c_obj, lambda t: w_path.at(t) + V((0, 0, 1.25)), lambda t: w_path.heading(t))
    shot.camera(lambda t: d_path.at(min(t, 14)) + V((6.5, -2.4, 1.7)), lambda t: d_path.at(min(t, 14)) + V((0.0, 0.6, 1.0)), lens=30)
    shot.cut(9.0, 13.0, (-7.5, -3.6, 1.9), (-6.4, 1.2, 1.1), lens=28)
    shot.cut(15.5, 19.0, (-1.5, -3.2, 1.3), lambda t: w_path.at(t) + V((0, 0, 1.0)), lens=30)
    shot.cut(19.0, 23.0, (-6.5, 1.5, 1.6), lambda t: d_path.at(t) + V((0, 0, 0.9)), lens=28)
    shot.cut(23.0, 30.0, (-12, -2.6, 2.6), lambda t: d_path.at(t) + V((0, 0, 0.9)), lens=30)


def shot_bamboo(shot):
    """Chase through the bamboo. Weasels and crate ahead; Hong vaults, Mei runs, Dog puffs."""
    bamboo_set()
    weasels = make_weasels(2)
    crate = fs.Set()
    crate.box((0, 0, 0), (2.4, 0.9, 0.7), WOOD)
    c_obj = crate.build("Crate")
    w_path = Path([(0, -2, 0.0, 0), (24, 70, 0.0, 0)])
    for i, w in enumerate(weasels):
        shot.actor(w, K.person(w_path.after(0, dx=1.3 * (1 if i else -1)),
                               extra=lambda pose, t: arm(pose, "R", fwd=0.2, bend=2.6) or arm(pose, "L", fwd=0.2, bend=2.6) or pose))
    K.mover(shot, c_obj, lambda t: w_path.at(t) + V((0, 0, 1.25)), 0.0)
    dog, hong, mei = make_dog(), make_hong(), make_mei()
    mei_tablet(mei)
    d_path = Path([(0, -14, -0.7, 0), (24, 52, -0.7, 0)])
    m_path = Path([(0, -12.5, 0.8, 0), (24, 58, 0.8, 0)])
    h_base = Path([(0, -11, 0.0, 0), (24, 62, 0.0, 0)])

    def h_act(pose, t):
        hop = pulse(t, 8.0, 11.0, 0.5)
        pose["at"] = h_base.at(t) + V((0, 0, 3.2 * math.sin(PI * ramp(t, 8.0, 11.0))))
        crane_stance(pose, t, hop)
        return pose

    shot.actor(dog, K.turkey_actor(d_path, talk=talk("bamboo", "DOG"), seed=0.2))
    shot.actor(mei, K.person(m_path, talk=talk("bamboo", "MEI"),
                             extra=lambda pose, t: arm(pose, "R", fwd=1.0 * pulse(t, 13, 18, 0.3), bend=1.3 * pulse(t, 13, 18, 0.3)) or pose))
    shot.actor(hong, K.person(h_base, extra=h_act, talk=talk("bamboo", "HONG")))
    shot.camera(lambda t: d_path.at(t) + V((-5.5, -3.0, 1.8)), lambda t: d_path.at(t) + V((4, 0.5, 1.0)), lens=28)
    shot.cut(4.0, 8.0, lambda t: w_path.at(t) + V((6.0, -1.8, 1.4)), lambda t: w_path.at(t) + V((0, 0, 1.0)), lens=30)
    shot.cut(8.0, 12.0, lambda t: h_base.at(t) + V((3.0, -6.5, 1.5)), lambda t: h_base.at(t) + V((0, 0, 1.6 + 2.0 * math.sin(PI * ramp(t, 8, 11)))), lens=28)
    shot.cut(13.0, 18.0, lambda t: m_path.at(t) + V((2.6, -1.6, 1.0)), lambda t: m_path.at(t) + V((0, 0, 0.9)), lens=35)
    shot.cut(20.0, 24.0, lambda t: d_path.at(t) + V((3.0, -2.0, 0.9)), lambda t: d_path.at(t) + V((0, 0, 0.8)), lens=32)


def shot_river(shot):
    """Dragon boats on the night river. Hong drums, Mei and Dog paddle; the weasels' black boat ahead."""
    river_set()
    trio_at = lambda t: V((-30 + 5.2 * t, -2.5, 0))
    bad_at = lambda t: V((-14 + 5.0 * t, 3.0, 0))
    ours = make_dragon_boat(RED, GOLD, "OurBoat")
    theirs = make_dragon_boat(NINJA, STEEL, "TheirBoat")
    bob = lambda f, k: (lambda t: f(t) + V((0, 0, 0.06 * math.sin(2.2 * t + k))))
    K.mover(shot, ours, bob(trio_at, 0), 0.0, roll=lambda t: 0.03 * math.sin(1.6 * t))
    K.mover(shot, theirs, bob(bad_at, 1), 0.0)
    hong, mei, dog = make_hong(), make_mei(), make_dog()
    where, hd = K.riding(bob(trio_at, 0), 0.0, BOAT_SEATS["drum"])

    def drum(pose, t):
        pose["at"] = where(t) - V((0, 0, 0.05))
        pose["heading"] = PI
        for side in ("L", "R"):
            k = math.sin(2 * PI * 1.6 * t + (0 if side == "L" else PI))
            arm(pose, side, fwd=0.9 + 0.5 * k, bend=0.6)
        return pose

    shot.actor(hong, K.person(at=(0, 0, 0), extra=f2.seated(drum), talk=talk("river", "HONG")))
    for who, seat, name in ((mei, "front", "MEI"), (dog, "back", "DOG")):
        w, h = K.riding(bob(trio_at, 0), 0.0, BOAT_SEATS[seat])
        if who is dog:
            shot.actor(dog, K.turkey_actor(at=(0, 0, 0), talk=talk("river", "DOG"), seed=0.6,
                                           extra=lambda pose, t, w=w: pose.update(at=w(t) + V((0, 0, -0.05)), heading=0.0) or pose))
        else:
            def paddle(pose, t, w=w):
                pose["at"] = w(t) - V((0, 0, 0.05))
                pose["heading"] = 0.0
                k = math.sin(2 * PI * 1.0 * t)
                arm(pose, "R", fwd=0.6 + 0.6 * k, out=0.2, bend=0.5)
                arm(pose, "L", fwd=0.6 + 0.6 * k, out=0.2, bend=0.5)
                add_turn(pose, "Spine", pitch=0.2 + 0.15 * k)
                return pose
            shot.actor(mei, K.person(at=(0, 0, 0), extra=f2.seated(paddle), talk=talk("river", "MEI")))
    crate = fs.Set()
    crate.box((0, 0, 0), (2.0, 0.9, 0.7), WOOD)
    c_obj = crate.build("Crate")
    K.mover(shot, c_obj, lambda t: bob(bad_at, 1)(t) + V((-2.8, 0, 0.9)), 0.0)
    weasels = make_weasels(3)
    for i, (wz, seat) in enumerate(zip(weasels, ("w1", "w2", "w3"))):
        w, h = K.riding(bob(bad_at, 1), 0.0, BOAT_SEATS[seat])

        def row(pose, t, w=w, i=i):
            pose["at"] = w(t) - V((0, 0, 0.05))
            pose["heading"] = 0.0
            k = math.sin(2 * PI * 1.3 * t + i)
            arm(pose, "R", fwd=0.6 + 0.6 * k, bend=0.5)
            arm(pose, "L", fwd=0.6 + 0.6 * k, bend=0.5)
            return pose
        shot.actor(wz, K.person(at=(0, 0, 0), extra=f2.seated(row), talk=talk("river", "WEASEL") if i == 0 else ()))
    shot.camera(lambda t: trio_at(t) + V((6.0, -5.0, 3.0)), lambda t: trio_at(t) + V((2.5, 2.0, 1.0)), lens=28)
    shot.cut(5.0, 9.0, lambda t: trio_at(t) + V((7.0, -3.4, 2.0)), lambda t: trio_at(t) + V((2.0, 0, 1.2)), lens=30)
    shot.cut(9.0, 13.0, lambda t: trio_at(t) + V((-0.4, -2.6, 1.2)), lambda t: trio_at(t) + V((0.8, 0, 0.9)), lens=32)
    shot.cut(14.0, 19.0, lambda t: bad_at(t) + V((9.0, 1.8, 1.4)), lambda t: bad_at(t) + V((0, 0, 0.9)), lens=30)
    shot.cut(20.0, 26.0, lambda t: V((70, -6, 6.5)), lambda t: trio_at(t) + V((0, 0, 0.8)), lens=26)


def shot_ascent(shot):
    """Nine hundred and ninety-nine steps to the temple, under the moon."""
    ascent_set()
    step = lambda y: 0.3 * (y / 0.6 + 1.0)
    paths = {}
    for name, x, y0, y1 in (("hong", -0.5, 7.0, 25.0), ("mei", 0.6, 5.0, 21.5), ("dog", -0.1, 2.0, 17.0)):
        pts = [(16 * k / 8, x, y0 + (y1 - y0) * k / 8, step(y0 + (y1 - y0) * k / 8)) for k in range(9)]
        paths[name] = Path(pts + [(40, x, y1, step(y1))])
    hong, mei, dog = make_hong(), make_mei(), make_dog()
    shot.actor(hong, K.person(paths["hong"], talk=talk("ascent", "HONG")))
    shot.actor(mei, K.person(paths["mei"], talk=talk("ascent", "MEI")))
    shot.actor(dog, K.turkey_actor(paths["dog"], talk=talk("ascent", "DOG"), seed=0.5,
                                   extra=lambda pose, t: pose.update(lift=0.0) or add_turn(pose, "Body", pitch=0.12 * (0.5 + 0.5 * math.sin(6 * t))) or pose))
    shot.camera(lambda t: V((3.2, paths["dog"].at(t).y - 4.5, paths["dog"].at(t).z + 1.6)), lambda t: paths["mei"].at(t) + V((-0.3, 0, 1.0)), lens=28)
    shot.cut(8.0, 16.0, lambda t: paths["hong"].at(t) + V((0.4, 6.0, 6.0)), lambda t: paths["mei"].at(t) + V((0, 0, 0.6)), lens=45)


def lair_cast(shot, mirror_turn=(99, 100)):
    temple_set()
    mirror = make_mirror()
    to_moon = aim(MIRROR_AT, MOON_AT)
    up = math.atan2(MOON_AT.z - MIRROR_AT.z, (MOON_AT.xy - MIRROR_AT.xy).length)
    a, b = mirror_turn
    K.mover(shot, mirror, MIRROR_AT, lambda t: to_moon - 0.9 * (1 - ramp(t, a, b)), pitch=lambda t: -up * ramp(t, a, b) - 0.3 * (1 - ramp(t, a, b)))
    return mirror, to_moon, up


def shot_temple(shot):
    """The lair. Jin gloats; weasels bolt the last panel in. The trio peek from behind the stone lions."""
    lair_cast(shot)
    add_moon(MOON_AT, 12)
    jin = make_jin()
    jin_fan(jin)
    j_path = Path([(0, -3.0, 5.0, 0), (6, 1.5, 6.0, 0), (12, -3.0, 5.0, 0), (18, 1.5, 6.0, 0), (24, -1.5, 5.5, 0), (40, -1.5, 5.5, 0)])

    def j_act(pose, t):
        gloat = pulse(t, 6.0, 11.0, 0.4) + pulse(t, 18.0, 23.0, 0.4)
        arm(pose, "L", fwd=0.8 * gloat, out=0.9 * gloat)
        arm(pose, "R", fwd=1.2, bend=0.6 - 0.3 * math.sin(5 * t))
        if t > 24:
            pose["heading"] = -HALF
        return pose

    shot.actor(jin, K.person(j_path, extra=j_act, talk=talk("temple", "JIN")))
    weasels = make_weasels(4)
    for i, w in enumerate(weasels):
        spot = V((-7.5 + 1.2 * i, 4.4 - 0.3 * i, 0)) if i < 2 else V((8.5 + 1.5 * (i - 2), 1.0, 0))
        shot.actor(w, K.person(at=spot, heading=HALF if i < 2 else PI, talk=talk("temple", "WEASEL") if i == 2 else (),
                               extra=lambda pose, t, i=i: arm(pose, "R", fwd=1.4 + 0.3 * math.sin(7 * t + i), bend=0.4) or pose))
    hong, mei, dog = make_hong(), make_mei(), make_dog()
    mei_tablet(mei)
    peek = lambda base, start: (lambda pose, t: pose.update(at=base + V((0, 0, -0.5 + 0.45 * pulse(t, start, start + 5, 0.5) + 0.45 * pulse(t, start + 13, start + 20, 0.5)))) or pose)
    shot.actor(hong, K.person(at=(-2.6, -2.4, 0), heading=HALF, talk=talk("temple", "HONG"), extra=peek(V((-2.6, -2.4, -0.25)), 2.0)))
    shot.actor(mei, K.person(at=(2.3, -2.3, 0), heading=HALF, talk=talk("temple", "MEI"),
                             extra=lambda pose, t: pose.update(at=V((2.3, -2.3, 0.45 * pulse(t, 3, 30, 0.6)))) or arm(pose, "R", fwd=1.0, bend=1.3) or pose))
    shot.actor(dog, K.turkey_actor(at=(3.2, -2.3, 0), heading=HALF + 0.3, talk=talk("temple", "DOG"), seed=0.4,
                                   extra=lambda pose, t: pose.update(at=V((3.2, -2.3, 0.3 * pulse(t, 4, 30, 0.5)))) or pose))
    shot.camera(lambda t: V((1.5 - 1.0 * ramp(t, 0, 32), -11.0, 3.4)), (0, 4, 1.6), lens=28)
    shot.cut(6.0, 12.0, (2.5, 1.0, 1.8), lambda t: j_path.at(t) + V((0, 0, 1.5)), lens=32)
    shot.cut(12.0, 16.0, (3.5, -8.5, 4.4), (-5.0, 4.0, 3.8), lens=24)
    shot.cut(18.0, 23.0, (0.8, 0.8, 1.6), lambda t: j_path.at(t) + V((0, 0, 1.5)), lens=32)
    shot.cut(25.0, 32.0, (0.3, -7.0, 1.6), (0.5, -1.5, 1.0), lens=26)
    shot.label("THE MIRROR", MIRROR_AT + V((0, 0, -3.6)), 12.5, 16.0, character=True)


def shot_showdown(shot):
    """Hong fights the weasels with his staff, Dog bowls into the rest, Mei runs for the control panel.
    Jin flicks her fan: the mirror swings to the moon. She leaps on the dragon kite and is gone."""
    lair_cast(shot, mirror_turn=(20.0, 24.0))
    add_moon(MOON_AT, 12)
    jin = make_jin()
    fan = jin_fan(jin)
    kite = make_dragon_kite()
    k_at = lambda t: V((-2.0, 12.0, 9.5)) + V((0, 0, 0.3 * math.sin(1.5 * t))) + V((24, 6, 10)) * ramp(t, 27.5, 32) ** 1.5
    K.mover(shot, kite, lambda t: k_at(t) if t > 22.5 else V((0, 0, -60)), 0.25, roll=lambda t: 0.08 * math.sin(1.2 * t))
    j_path = Path([(0, -1.5, 5.5, 0), (20.0, -1.5, 5.5, 0), (21.5, 0.5, 8.0, 0), (40, 0.5, 8.0, 0)])

    def j_act(pose, t):
        flick = pulse(t, 19.0, 20.5, 0.2)
        arm(pose, "R", fwd=1.2 + 0.4 * flick, out=0.3 * flick, bend=0.6 * (1 - flick))
        if t < 21.5:
            pose["heading"] = -HALF if t < 19 else (j_path.heading(t) if t > 20.5 else -HALF)
        else:
            k = ramp(t, 23.0, 25.0)
            hop = math.sin(PI * k)
            pose["at"] = V((0.5, 8.0, 0)).lerp(k_at(t), k) + V((0, 0, 3.0 * hop))
            pose["heading"] = -HALF + (HALF + 0.25) * ramp(t, 23.0, 25.0)
            arm(pose, "L", fwd=0.5, out=1.0 * ramp(t, 25, 26))
        return pose

    shot.actor(jin, K.person(j_path, extra=j_act, talk=talk("showdown", "JIN")))
    weasels = make_weasels(5)
    rng = random.Random(3)
    for i, w in enumerate(weasels):
        spot = V((-4.5 + 2.0 * i, 2.0 + 0.6 * (i % 2), 0))
        hit = (5.0, 6.2, 7.4, 10.5, 11.2)[i]
        fly = V((rng.uniform(-6, 6), rng.uniform(8, 14), 0))

        def w_act(pose, t, spot=spot, hit=hit, fly=fly, i=i):
            k = ramp(t, hit, hit + 0.8)
            pose["at"] = spot.lerp(spot + fly, k) + V((0, 0, 3.0 * math.sin(PI * k)))
            pose["heading"] = -HALF + 6 * k
            arm(pose, "R", fwd=1.2 * (1 - k), out=0.6, bend=0.6)
            arm(pose, "L", fwd=1.0 * (1 - k), out=0.4 + k, bend=0.6)
            if t > hit + 0.8:
                pose["lift"] = -0.6
                add_turn(pose, "Hips", pitch=-1.4)
            return pose
        shot.actor(w, K.person(at=spot, extra=w_act))
    hong, mei, dog = make_hong(), make_mei(), make_dog()
    h_path = Path([(0, -2.6, -2.4, 0), (2.5, -2.6, -2.4, 0), (4.5, -3.2, 0.6, 0), (8.0, -0.5, 0.6, 0), (40, -0.5, 0.6, 0)])

    def h_act(pose, t):
        strike = sum(pulse(t, h - 0.3, h + 0.4, 0.15) for h in (5.0, 6.2, 7.4))
        arm(pose, "R", fwd=1.5 * strike, out=0.8 * strike)
        arm(pose, "L", out=0.8 * strike)
        if 4.5 < t < 9:
            pose["heading"] = HALF + 0.8 * math.sin(3 * t)
        crane_stance(pose, t, pulse(t, 9.0, 12.0, 0.4))
        return pose

    shot.actor(hong, K.person(h_path, extra=h_act, talk=talk("showdown", "HONG")))
    d_path = Path([(0, 3.2, -2.3, 0), (8.0, 3.2, -2.3, 0), (10.5, 3.6, 2.6, 0), (12, 3.0, 4.0, 0), (40, 3.0, 4.0, 0)])
    shot.actor(dog, K.turkey_actor(d_path, talk=talk("showdown", "DOG"), seed=0.4))
    m_path = Path([(0, 2.3, -2.3, 0), (12.0, 2.3, -2.3, 0), (15.0, PANEL.x - 0.4, PANEL.y - 1.0, 0), (40, PANEL.x - 0.4, PANEL.y - 1.0, 0)])
    mei_tablet(mei)
    shot.actor(mei, K.person(m_path, talk=talk("showdown", "MEI"),
                             extra=lambda pose, t: (pose.update(heading=HALF) if t > 15 else None) or
                             arm(pose, "R", fwd=1.1 * ramp(t, 15, 15.5), bend=0.5) or arm(pose, "L", fwd=1.1 * ramp(t, 15, 15.5), bend=0.5 + 0.4 * math.sin(14 * t)) or pose))
    for i in range(5):
        shot.poof(V((-4.5 + 2.0 * i, 2.3, 1.2)), (5.0, 6.2, 7.4, 10.5, 11.2)[i], count=10, size=0.5, reach=1.8, colour=YELLOW)
    shot.camera(lambda t: V((5.5, -8.0, 3.0)), (0, 3.5, 1.4), lens=26)
    shot.cut(4.4, 8.0, (-6.5, -3.5, 1.8), (-1.5, 2.0, 1.2), lens=30)
    shot.cut(9.5, 12.0, (5.5, -1.5, 1.0), (3.4, 2.6, 0.6), lens=32)
    shot.cut(14.0, 18.0, (PANEL.x + 1.8, PANEL.y - 3.2, 1.7), PANEL + V((-0.4, 0, 1.2)), lens=35)
    shot.cut(18.5, 21.5, (1.2, 2.5, 1.6), (-1.5, 5.5, 1.6), lens=35)
    shot.cut(21.5, 26.5, (6.0, -6.0, 3.0), lambda t: MIRROR_AT.lerp(k_at(t), 0.5) + V((0, 0, 1)), lens=24)
    shot.cut(26.5, 32.0, (2.0, -4.0, 2.0), lambda t: k_at(t), lens=26)
    shot.label("THE DRAGON KITE", lambda t: k_at(t) + V((0, 0, 2.5)), 24.0, 27.0, character=True)


def shot_eclipse(shot):
    """The festival below. The mirror's beam reaches the moon and the moon goes out. Every lantern dies."""
    lit, unlit = market_set(dark_at=6.5)
    moon_at = V((150, 12, 34))
    bright, dark = add_moon(moon_at, 8, dark_from=6.5)
    K.show(shot, bright, None, 6.5)
    K.show(shot, dark, 6.5)
    K.show(shot, lit, None, 7.5)
    K.show(shot, unlit, 7.5)
    peak = V((140, -40, 30))
    s = fs.Set()
    s.ball((150, -55, -20), (35, 30, 50), (0.10, 0.11, 0.18, 1))
    s.build("JinMountain")
    beam = f1.glow_set(lambda g: g.stick(peak, moon_at, 0.6, 1.4, (0.8, 0.9, 1.0, 1)), "Beam", (0.8, 0.9, 1.0, 1), 5.0)
    K.show(shot, beam, 3.0, 7.0)
    rabbits = make_rabbits(8)
    for i, r in enumerate(rabbits):
        spot = V((-2 + 1.6 * (i % 4) + 0.6 * (i // 4), -1.8 + 1.1 * (i // 4) + 0.5 * (i % 2), 0))
        shot.actor(r, K.person(at=spot, heading=0.1 * math.sin(i), talk=talk("eclipse", "RABBIT") if i == 5 else (),
                               extra=lambda pose, t, i=i: add_turn(pose, "Head", pitch=-0.4 * ramp(t, 2, 3)) or
                               arm(pose, "R", fwd=1.6 * pulse(t, 8.5 + 0.1 * i, 16, 0.4), out=0.2) or pose))
    shot.camera(lambda t: V((-10 - 1.5 * ramp(t, 0, 16), -1.0, 2.0)), lambda t: V((40, 0, 9 + 2 * ramp(t, 0, 6))), lens=26)
    shot.cut(3.0, 7.0, (-4, 1.0, 1.4), lambda t: peak.lerp(moon_at, 0.8), lens=30)
    shot.cut(9.5, 14.0, (6.5, 0.8, 1.3), (0.5, -0.8, 1.2), lens=30)


def shot_kite(shot):
    """Sky battle. Jin on the dragon kite; Hong flies in with Dog dangling; Mei on her rotor pack.
    Mei's tail snatches the fan, the mirror turns back, fireworks catch the kite, Jin spins down."""
    sky_city()
    add_moon((40, 260, 120), 18)
    kite = make_dragon_kite()
    H = 60.0
    k_at = lambda t: V((-20 + 2.2 * t, 20, H + 1.2 * math.sin(0.7 * t))) + V((6, 0, -40)) * ramp(t, 22.0, 29.0) ** 1.6
    k_roll = lambda t: 0.1 * math.sin(0.9 * t) + 5.0 * ramp(t, 22.0, 29.0) ** 1.3
    K.mover(shot, kite, k_at, 0.0, roll=k_roll)
    jin = make_jin()
    fan = jin_fan(jin)
    K.show(shot, fan, None, 15.0)
    where, hd = K.riding(k_at, 0.0, KITE_DECK)

    def j_act(pose, t):
        h = 0.0 if t < 8 else PI
        pose["at"] = V(k_at(t)) + Matrix.Rotation(k_roll(t), 3, "X") @ V(KITE_DECK)    # rides the rolling deck
        pose["heading"] = h
        pose["roll"] = k_roll(t) if h == 0.0 else -k_roll(t)                            # whole body rolls with the kite
        arm(pose, "R", fwd=1.2 + 0.4 * pulse(t, 9, 12, 0.3), bend=0.4)
        grab = pulse(t, 15.2, 18.0, 0.3)
        arm(pose, "L", fwd=1.2 * grab, out=0.8 * ramp(t, 22, 23))
        if t > 22:
            arm(pose, "R", out=1.0)
        return pose

    shot.actor(jin, K.person(at=(0, 0, 0), extra=j_act, talk=talk("kite", "JIN")))
    hong, dog, mei = make_hong(), make_dog(), make_mei()
    h_at = lambda t: k_at(t) + V((-14, -6, 4)).lerp(V((-3.0, -1.0, 3.5)), ramp(t, 3.0, 10.0)) + V((0, 0, 0.4 * math.sin(2 * t)))
    shot.actor(hong, K.person(at=(0, 0, 0), extra=flying(h_at, 0.0), talk=talk("kite", "HONG")))
    drop = 11.0

    def dog_at(t):
        if t < drop:
            return h_at(t) + V((0.3, 0, -1.6))
        if t < 22:
            return where(t) + V((1.2, 0.0, 0)).lerp(V((1.2, 0, 0)), 1) + V((0, 0, 1.4 * max(0.0, 1 - (t - drop) * 2)))
        return h_at(t) + V((0.3, 0, -1.6))

    shot.actor(dog, K.turkey_actor(at=(0, 0, 0), talk=talk("kite", "DOG"), seed=0.4,
                                   extra=lambda pose, t: pose.update(at=dog_at(t), heading=PI if drop <= t < 22 else 0.0) or pose))
    m_at = lambda t: k_at(t) + V((10, 8, 5)).lerp(V((1.0, 1.6, 1.6)), ramp(t, 6.0, 14.0)) + V((0, 0, 0.25 * math.sin(3 * t))) + V((0, 4, 3)) * ramp(t, 18, 20)
    mei_rotor(mei)

    def m_act(pose, t):
        pose["at"] = m_at(t)
        pose["heading"] = -HALF - 0.6
        arm(pose, "L", out=0.9)
        arm(pose, "R", out=0.9 * (1 - pulse(t, 14.5, 17, 0.3)), fwd=1.2 * pulse(t, 14.5, 17, 0.3))
        pose["Thigh_L"] = (0.3, 0, 0)
        pose["Thigh_R"] = (-0.2, 0, 0)
        return pose

    shot.actor(mei, K.person(at=(0, 0, 0), extra=m_act, talk=talk("kite", "MEI")))
    free = loose_fan()
    K.mover(shot, free, lambda t: where(t).lerp(m_at(t), ramp(t, 15.0, 16.5)) + V((0, 0, 1.6 + 0.8 * math.sin(PI * ramp(t, 15, 16.5)))), 0.0)
    K.show(shot, free, 15.0)
    beam = f1.glow_set(lambda g: g.stick((-150, 150, 0), (40, 260, 120), 0.6, 2.5, (0.8, 0.9, 1.0, 1)), "Beam", (0.8, 0.9, 1.0, 1), 4.0)
    K.show(shot, beam, 19.0, 22.0)
    for i in range(12):
        c = (RED, YELLOW, (0.3, 0.9, 1.0, 1), (1, 0.4, 0.9, 1), (0.4, 1, 0.3, 1))[i % 5]
        shot.poof(k_at(20.0 + 0.6 * i) + V((6 * math.cos(i * 1.7), 6 + 4 * math.sin(i * 2.3), 3 + 2 * (i % 3))), 19.5 + 0.6 * i,
                  count=14, size=0.9, reach=6.0, colour=c)
    shot.poof(k_at(22.0) + V((0, 0, 0.5)), 22.0, count=18, size=1.0, reach=3.0, colour=YELLOW)
    shot.camera(lambda t: k_at(t) + V((6.0, -10.0, 3.0)), lambda t: k_at(t) + V((-1.0, 0, 1.2)), lens=26)
    shot.cut(3.0, 8.0, lambda t: h_at(t) + V((4.0, -5.5, 1.0)), lambda t: h_at(t) + V((0, 0, -0.4)), lens=30)
    shot.cut(10.0, 14.0, lambda t: k_at(t) + V((4.5, -4.0, 2.2)), lambda t: k_at(t) + V((0.5, 0, 1.0)), lens=30)
    shot.cut(14.5, 18.0, lambda t: k_at(t) + V((-3.5, -4.5, 2.6)), lambda t: k_at(t) + V((0.5, 1.0, 1.8)), lens=30)
    shot.cut(18.0, 22.0, lambda t: k_at(t) + V((-12, -18, -2)), lambda t: k_at(t) + V((10, 30, 12)), lens=22)
    shot.cut(22.0, 30.0, lambda t: k_at(22.0) + V((8, -16, 6)), lambda t: k_at(t), lens=26)


def shot_moon(shot):
    """The moon is back. Sky lanterns rise from the city; the trio watch from the top of the temple stairs."""
    temple_set()
    moon_at = V((30, -170, 38))
    add_moon(moon_at, 12)
    mirror = make_mirror()
    K.mover(shot, mirror, MIRROR_AT, aim(MIRROR_AT, MOON_AT) - 0.9, pitch=0.4)
    rng = random.Random(5)
    pts = [(rng.uniform(-70, 70), rng.uniform(-170, -25), rng.uniform(-40, 5)) for _ in range(170)]
    sky = f1.glow_set(lambda g: [g.box(p, (1.1, 1.1, 1.5), (1.0, 0.5, 0.12, 1), taper=(0.75, 1.0)) for p in pts], "SkyLanterns", (1.0, 0.45, 0.1, 1), 2.5)
    K.mover(shot, sky, lambda t: V((0, 0, -6 + 2.6 * t)), 0.0)
    hong, mei, dog = make_hong(), make_mei(), make_dog()
    for who, x in ((hong, -1.3), (mei, 0.0), (dog, 1.1)):
        if who is dog:
            shot.actor(dog, K.turkey_actor(at=(x, -6.8, 0), heading=-HALF, talk=talk("moon", "DOG"), seed=0.3))
        else:
            name = "HONG" if who is hong else "MEI"
            shot.actor(who, K.person(at=(x, -6.8, 0), heading=-HALF, talk=talk("moon", name),
                                     extra=lambda pose, t, w=who: add_turn(pose, "Head", pitch=-0.25) or pose))
    shot.camera(lambda t: V((0.3, -2.0 + 1.0 * ramp(t, 0, 11), 1.9)), lambda t: V((10, -60, 8 + 4 * ramp(t, 0, 11))), lens=24)
    shot.cut(11.0, 16.0, (0.4, -10.8, 1.3), (0, -6.8, 1.3), lens=30)


def shot_medals(shot):
    """Back at the market, lanterns lit. Grandma Bao pins jade medals. Jin and the weasels, tied up, sulk."""
    market_set()
    rabbits = make_rabbits(8)
    for i, r in enumerate(rabbits):
        spot = V((-9 + 2.4 * i + (4.0 if i >= 4 else 0), 4.6 + 0.5 * (i % 2), 0))
        shot.actor(r, K.person(at=spot, heading=HALF, extra=lambda pose, t, i=i: arm(pose, "R", fwd=0.3, out=1.8 + 0.2 * math.sin(8 * t + i), bend=0.3) or pose))
    bao = make_bao()
    b_path = Path([(0, -5.6, 1.2, 0), (4, -5.6, 1.2, 0), (5.5, -4.2, 1.9, 0), (9.5, -4.2, 1.9, 0), (11, -1.2, 1.9, 0), (15.5, -1.2, 1.9, 0),
                   (17, 1.8, 1.9, 0), (19.5, 1.8, 1.9, 0), (22.5, -4.6, 1.0, 0), (40, -4.6, 1.0, 0)])

    def b_act(pose, t):
        pin = pulse(t, 6.0, 7.5, 0.3) + pulse(t, 11.5, 13.0, 0.3) + pulse(t, 17.0, 18.5, 0.3)
        arm(pose, "R", fwd=1.2 * pin, bend=0.6 * pin)
        if 5.5 < t < 19.5:
            pose["heading"] = 0.35
        elif t >= 22.5:
            pose["heading"] = -HALF + 0.6
            wag = pulse(t, 24.4, 27.0, 0.3)
            arm(pose, "R", fwd=1.3 * wag, out=0.3, bend=0.5 + 0.4 * math.sin(9 * t) * wag)
        return pose

    shot.actor(bao, K.person(b_path, extra=b_act, talk=talk("medals", "BAO")))
    hong, mei, dog = make_hong(), make_mei(), make_dog()
    for who, x, w, at, when in ((hong, -3.0, {"Chest": 1.0}, (0.20, 0, 1.24), 6.8), (mei, 0.0, {"Spine": 1.0}, (0.21, 0, 1.0), 12.3),
                                (dog, 3.0, {"Body": 1.0}, (0.48, 0, 0.98), 17.8)):
        K.show(shot, medal(who, at, w), when)
        spot = V((x, 2.4, 0))
        if who is dog:
            shot.actor(dog, K.turkey_actor(at=spot, heading=-HALF, talk=talk("medals", "DOG"), seed=0.4,
                                           extra=lambda pose, t: f1.turkey_present(pose, 0.6 * pulse(t, 18.5, 21, 0.3)) or pose))
        else:
            name = "HONG" if who is hong else "MEI"
            shot.actor(who, K.person(at=spot, heading=-HALF, talk=talk("medals", name),
                                     extra=lambda pose, t, w=who: (arm(pose, "L", fwd=0.3, out=1.0 * pulse(t, 13, 16, 0.3)) if w is mei else
                                                                   add_turn(pose, "Spine", pitch=0.45 * pulse(t, 7.5, 9.0, 0.3))) or pose))
    jin = make_jin()
    shot.actor(jin, K.person(at=(6.5, 1.5, 0), heading=PI + 0.3, talk=talk("medals", "JIN"),
                             extra=lambda pose, t: arm(pose, "R", fwd=0.5, bend=1.0) or arm(pose, "L", fwd=0.5, bend=1.0) or pose))
    weasels = make_weasels(3)
    for i, w in enumerate(weasels):
        shot.actor(w, K.person(at=(7.6 + 0.9 * i, 2.3, 0), heading=PI + 0.3,
                               extra=lambda pose, t: arm(pose, "R", fwd=0.5, bend=1.0) or arm(pose, "L", fwd=0.5, bend=1.0) or pose))
    ropes = fs.Set()
    for z in (0.9, 1.1):
        for k in range(24):
            a0, a1 = 2 * PI * k / 24, 2 * PI * (k + 1) / 24
            ropes.stick((8.0 + 2.0 * math.cos(a0), 2.0 + 0.8 * math.sin(a0), z), (8.0 + 2.0 * math.cos(a1), 2.0 + 0.8 * math.sin(a1), z), 0.03, 0.03, (0.75, 0.62, 0.4, 1))
    ropes.build("Ropes")
    shot.camera(lambda t: V((0.6 * math.sin(0.1 * t), -4.6 + 0.6 * ramp(t, 0, 24), 2.0)), (0.5, 2.0, 1.3), lens=26)
    shot.cut(6.0, 9.0, (-2.6, -1.2, 1.9), (-3.4, 2.2, 1.7), lens=34)
    shot.cut(11.5, 14.5, (0.4, -1.2, 1.3), (-0.4, 2.2, 1.1), lens=34)
    shot.cut(17.0, 20.5, (3.4, -1.2, 1.3), (2.6, 2.2, 1.0), lens=34)
    shot.cut(20.5, 24.4, (4.5, -3.0, 1.8), (7.5, 2.0, 1.1), lens=32)
    shot.cut(24.4, 28.0, (-2.0, -3.2, 1.8), (-3.6, 1.4, 1.4), lens=32)
    shot.poof(V((0, 3, 4)), 20.0, count=16, size=0.5, reach=4.0, colour=YELLOW)


def shot_stinger(shot):
    """The dumpling shop after hours. Jin and the weasels, in aprons, fold dumplings under Bao's eye."""
    dumpling_set()
    bao, jin = make_bao(), make_jin()
    shot.actor(bao, K.person(at=(-3.0, 1.9, 0), heading=0.35, talk=talk("stinger", "BAO"),
                             extra=lambda pose, t: arm(pose, "L", fwd=0.5, out=0.3, bend=1.6) or arm(pose, "R", fwd=0.5, out=0.3, bend=1.6) or pose))
    shot.actor(jin, K.person(at=(0.0, 4.3, 0), heading=-HALF, talk=talk("stinger", "JIN"),
                             extra=lambda pose, t: arm(pose, "R", fwd=1.1, bend=0.8 + 0.3 * math.sin(6 * t)) or arm(pose, "L", fwd=1.1, bend=0.8 + 0.3 * math.sin(6 * t + 1)) or pose))
    weasels = make_weasels(2)
    for i, w in enumerate(weasels):
        shot.actor(w, K.person(at=(-1.5 + 3.0 * i, 2.75, 0), heading=-HALF + (0.7 if i == 0 else -0.7), talk=talk("stinger", "WEASEL") if i == 1 else (),
                               extra=lambda pose, t, i=i: arm(pose, "R", fwd=1.1, bend=0.9 + 0.3 * math.sin(7 * t + i)) or
                               arm(pose, "L", fwd=0.9, bend=0.9 + 0.3 * math.sin(7 * t + i + 1)) or pose))
    aprons = tm.Parts()
    for who in [jin] + weasels:
        kit = tm.Parts()
        kit.blob((0.20, 0, 1.0), (0.04, 0.17, 0.25), PAPER, {"Spine": 1.0})
        kit.to_object("Apron", who, fs.paint_material())
    shot.camera(lambda t: V((0.2, -2.2 + 0.5 * ramp(t, 0, 18), 1.7)), (0, 3.4, 1.0), lens=28)
    shot.cut(6.0, 10.0, (0.2, 2.0, 1.6), (0.0, 4.3, 1.5), lens=38)
    shot.cut(10.6, 13.0, (1.0, 0.9, 1.0), (1.5, 2.75, 0.85), lens=36)


def shot_credits(shot):
    market_set()
    hong, mei, dog, bao = make_hong(), make_mei(), make_dog(), make_bao()
    for who, x in ((hong, -2.2), (mei, -0.8), (bao, 2.2)):
        shot.actor(who, K.person(at=(x, 1.5, 0), heading=-HALF,
                                 extra=lambda pose, t, x=x: arm(pose, "R", fwd=0.4, out=1.3 + 0.25 * math.sin(4 * t + x)) or pose))
    shot.actor(dog, K.turkey_actor(at=(0.6, 1.5, 0), heading=-HALF, extra=lambda pose, t: pose.update(lift=0.2 * abs(math.sin(3 * t))) or pose))
    shot.camera(lambda t: V((0, -3.4, 1.7 + 0.04 * t)), (0, 1.5, 1.5), lens=30)
    for i in range(10):
        shot.poof(V((-6 + 12 * (i % 2), 6 + i, 8 + (i % 3))), 2.0 + 2.7 * i, count=14, size=0.8, reach=5.0,
                  colour=(RED, YELLOW, (0.3, 0.9, 1.0, 1), (1, 0.4, 0.9, 1))[i % 4])
    lines = [("SECRET AGENT TURKEY 6", "ENTER THE DRAGON KITE"), ("Directed by", f1.DIRECTOR), ("Dog", "as himself"),
             ("Master Hong", "a red-crowned crane"), ("Mei", "a red panda, and her gadgets"), ("Grandma Bao", "dumplings and secrets"),
             ("Madame Jin", "a golden pheasant"), ("The Shadow Weasels", "now washing up"), ("The giant steamer", "itself"), ("The moon", "as itself.  THE END")]
    for i, (a, b) in enumerate(lines):
        shot.caption(a, 1 + 2.85 * i, 3.6 + 2.85 * i, y=0.32, size=0.08, colour=YELLOW, keep=True)
        shot.caption(b, 1.3 + 2.85 * i, 3.6 + 2.85 * i, y=0.2, size=0.06, colour=PAPER, keep=True)


# ============================================================ new sets ==
def workshop_set():
    """Mei's gadget workshop behind the dumpling shop: a workbench, a pegboard of tools, shelves of gadgets,
    a chalkboard of plans, a big brass gear, a stool for Mei and a side door Bao comes in by."""
    s = fs.Set()
    s.box((0, 3, -0.05), (11, 9, 0.1), WOOD_DARK)
    s.box((0, 7.1, 1.8), (10, 0.2, 3.6), (0.55, 0.42, 0.30, 1))
    s.box((-5.1, 3, 1.8), (0.2, 9, 3.6), (0.55, 0.42, 0.30, 1))
    s.box((5.1, 3, 1.8), (0.2, 9, 3.6), (0.55, 0.42, 0.30, 1))
    s.box((0, 3, 3.65), (10.4, 9, 0.1), WOOD_DARK)
    for x in (-3, 0, 3):
        s.box((x, 3, 3.55), (0.22, 9, 0.18), WOOD)
    s.box((4.99, 3.4, 1.1), (0.05, 1.3, 2.2), (0.12, 0.08, 0.05, 1))      # side door
    s.box((0, 3.0, 0.40), (3.6, 1.2, 0.8), WOOD)                         # workbench
    s.box((0, 3.0, 0.83), (3.9, 1.35, 0.06), WOOD_DARK)
    s.stick((0, 3.95, 0), (0, 3.95, 0.45), 0.26, 0.24, WOOD)            # Mei's stool
    s.stick((1.15, 2.85, 0.86), (1.45, 2.85, 1.25), 0.09, 0.09, RED)     # the firecracker launcher
    s.stick((1.15, 2.85, 0.86), (1.0, 2.85, 0.86), 0.05, 0.05, STEEL)
    s.stick((-1.2, 3.0, 0.86), (-1.2, 3.0, 1.30), 0.03, 0.03, STEEL)     # a spare rotor pack on a stand
    s.box((-1.2, 3.0, 1.10), (0.36, 0.26, 0.40), RED, taper=(0.85, 1.0))
    for a in (0.3, 0.3 + HALF):
        s.box((-1.2, 3.0, 1.33), (0.95 * abs(math.cos(a)) + 0.06, 0.95 * abs(math.sin(a)) + 0.06, 0.02), STEEL_DARK)
    s.box((-0.35, 2.65, 0.98), (0.45, 0.3, 0.24), BAMBOO)                # the lunchbox
    s.box((-0.35, 2.65, 1.11), (0.47, 0.32, 0.03), RED)
    for k in range(4):                                                   # wires and coils
        s.stick((0.2 + 0.15 * k, 3.3, 0.86), (0.25 + 0.15 * k, 3.5, 0.95), 0.02, 0.02, (0.2, 0.5, 0.9, 1) if k % 2 else RED)
    s.box((0, 7.0, 2.0), (4.6, 0.05, 1.6), (0.80, 0.66, 0.45, 1))       # pegboard
    for k in range(7):
        x = -1.9 + 0.62 * k
        s.stick((x, 6.95, 2.5), (x, 6.95, 1.7 + 0.1 * (k % 3)), 0.04, 0.04, STEEL)
        s.ball((x, 6.93, 2.5), (0.09, 0.03, 0.09), STEEL_DARK)
    for z in (1.0, 1.8, 2.6):                                            # shelves of gadgets
        s.box((3.9, 6.6, z), (1.8, 0.7, 0.06), WOOD)
        for k in range(3):
            colour = (JADE, RED, GOLD, (0.2, 0.5, 0.9, 1))[(k + int(z * 2)) % 4]
            s.ball((3.3 + 0.6 * k, 6.6, z + 0.18), (0.16, 0.16, 0.16), colour)
    s.box((-5.0, 3.2, 2.0), (0.05, 3.0, 1.5), (0.10, 0.22, 0.16, 1))    # chalkboard
    s.box((-4.98, 3.2, 2.0), (0.05, 3.1, 1.6), WOOD)
    for k in range(5):
        s.stick((-4.96, 2.1 + 0.5 * k, 1.6 + 0.12 * (k % 2)), (-4.96, 2.3 + 0.5 * k, 2.3 - 0.1 * k), 0.012, 0.012, PAPER)
    s.ball((-4.96, 3.9, 2.4), (0.02, 0.35, 0.35), PAPER)
    s.stick((2.4, 7.0, 2.6), (2.4, 6.9, 2.6), 0.6, 0.6, GOLD)            # big brass gear
    for k in range(10):
        a = 2 * PI * k / 10
        s.box((2.4 + 0.66 * math.cos(a), 6.95, 2.6 + 0.66 * math.sin(a)), (0.16, 0.08, 0.16), GOLD)
    s.build("Workshop")
    lanterns([(-2.5, 4.5, 3.0), (2.5, 4.5, 3.0), (0, 1.0, 3.0)], "ShopLanterns", r=0.3)
    f1.glow_set(lambda g: [g.ball((x, 3.0, 3.25), (0.12, 0.12, 0.12), (1.0, 0.9, 0.6, 1)) for x in (-1.2, 1.2)], "Bulbs", (1.0, 0.85, 0.5, 1), 4.0)
    fs.add_lighting((0.45, 0.35, 0.28, 1), 0.5, (0.3, 0.6, -0.7), 0.8)
    f1.add_lamp((0, 2.5, 3.3), 260, (1.0, 0.85, 0.65))
    f1.add_lamp((-3, 5.0, 3.3), 120, (1.0, 0.8, 0.6))
    f1.add_lamp((3, 1.0, 3.3), 120, (1.0, 0.8, 0.6))


ROOF = 6.0
ROOF_END = 64.0


def roof_z(x):
    """Height of a runner on the rooftops at x: flat roofs, a hop over each alley, a leap off the last roof."""
    if x > ROOF_END:
        u = x - ROOF_END
        return max(0.0, ROOF + 1.5 * u - 0.6 * u * u)
    c = 10 * math.floor(x / 10) + 5
    d = abs(x - c)
    return ROOF + (1.1 * (1 - (d / 1.5) ** 2) if d < 1.5 else 0.0)


def rooftop_set():
    """The city's rooftops at night along X: flat roof terraces 8 m long with 2 m alleys between, tiled eaves,
    lanterns strung over the alleys, more roofs behind, the market glowing below and the moon."""
    s = fs.Set()
    fs.add_ground(s, (0.22, 0.20, 0.20, 1))
    walls = (RED_WALL, (0.80, 0.72, 0.58, 1), (0.55, 0.12, 0.08, 1))
    for k in range(-3, 7):
        x = 10 * k
        s.box((x, 0, ROOF / 2), (8, 6, ROOF), walls[k % 3])
        s.box((x, 0, ROOF + 0.01), (8, 4.0, 0.02), (0.36, 0.32, 0.30, 1))
        for side in (-1, 1):
            s.box((x, 2.55 * side, ROOF + 0.35), (8.4, 1.3, 0.7), TILE_GREEN, taper=(1.0, 0.35))
            for e in (-4.2, 4.2):
                s.stick((x + e, 2.55 * side, ROOF + 0.6), (x + e * 1.08, 2.55 * side, ROOF + 1.1), 0.08, 0.03, GOLD)
            for wx in (-2.5, 0, 2.5):
                s.box((x + wx, 3.02 * side, ROOF - 2.0), (1.0, 0.06, 1.0), (0.98, 0.82, 0.45, 1))
        for p in (-3.0, 3.0):
            s.box((x + p, 0.0, ROOF + 0.3), (0.5, 0.5, 0.6), (0.30, 0.27, 0.26, 1))   # chimney pots
        s.box((x + 1.0, -1.2, ROOF + 0.35), (0.8, 0.6, 0.7), WOOD)                     # water barrel
    for k in range(-3, 6):                                                              # lines over the alleys
        x = 10 * k + 5
        s.stick((x - 1.0, -1.8, ROOF - 0.9), (x + 1.0, -1.8, ROOF - 0.9), 0.012, 0.012, BLACK)
        s.stick((x - 1.0, 1.8, ROOF - 0.9), (x + 1.0, 1.8, ROOF - 0.9), 0.012, 0.012, BLACK)
    rng = random.Random(14)
    for side in (-1, 1):                                                                # roofs behind
        for k in range(-8, 14):
            x = 7 * k + rng.uniform(-1, 1)
            h = rng.uniform(4, 9)
            y = (12 + rng.uniform(0, 8)) * side
            s.box((x, y, h / 2), (6, 6, h), walls[(k + side) % 3])
            s.box((x, y, h + 0.5), (7.0, 7.0, 1.0), TILE_GREEN, taper=(1.0, 0.4))
            s.box((x, y - 3.02 * side, h * 0.6), (1.2, 0.06, 1.0), (0.98, 0.82, 0.45, 1))
    for _ in range(40):                                                                 # bamboo past the last roof
        x, y = rng.uniform(68, 100), rng.uniform(-14, 14)
        hh = rng.uniform(6, 10)
        s.stick((x, y, 0), (x, y, hh), 0.08, 0.06, BAMBOO_GREEN)
        s.ball((x, y, hh), (1.2, 1.2, 0.7), LEAF)
    s.ball((260, 160, -30), (90, 60, 110), ROCK)                                       # Jin's mountain
    s.box((240, 140, 76), (6, 6, 4), RED_WALL)
    s.build("Rooftops")
    pts = [(10 * k + 5 + dx, y, ROOF - 1.1) for k in range(-3, 6) for dx in (-0.5, 0.5) for y in (-1.8, 1.8)]
    lanterns(pts, "AlleyLanterns", r=0.24)
    f1.glow_set(lambda g: [g.ball((rng.uniform(-60, 90), rng.choice((-1, 1)) * rng.uniform(26, 60), rng.uniform(0.5, 3)),
                                  (0.4, 0.4, 0.4), LANTERN) for _ in range(160)], "CityGlow", (1.0, 0.45, 0.12, 1), 5.0)
    night_light()
    add_moon((-40, 160, 70), 11)
    for x in range(-25, 70, 12):
        f1.add_lamp((x, -4, ROOF + 4), 400, (1.0, 0.65, 0.42))


GATE_Y = 3.0


def gate_set():
    """The top of the 999 steps: a stone landing, a red paifang gate with a green tile roof and a gold JIN plaque,
    red walls running off to the cliffs, stone lanterns, pines, the pagoda beyond, the moon."""
    s = fs.Set()
    fs.add_ground(s, ROCK)
    s.box((0, 6, 0.0), (16, 12, 0.04), STONE_LIGHT)
    for i in range(1, 16):                                               # stairs falling away toward -Y
        s.box((0, -0.6 * i + 0.3, -0.3 * i - 2.0), (3.2, 0.62, 4.0), STONE)
        for side in (-1, 1):
            s.box((2.0 * side, -0.6 * i + 0.3, -0.3 * i - 1.6), (0.8, 0.62, 4.0), ROCK)
    for x in (-2.3, 2.3):                                                # the gate
        s.stick((x, GATE_Y, 0), (x, GATE_Y, 4.4), 0.24, 0.24, RED)
        s.box((x, GATE_Y, 0.35), (0.9, 0.9, 0.7), STONE)
    s.box((0, GATE_Y, 3.4), (5.2, 0.32, 0.3), RED)
    s.box((0, GATE_Y, 4.2), (6.0, 0.5, 0.5), RED_WALL)
    s.box((0, GATE_Y, 4.85), (7.4, 1.8, 0.7), TILE_GREEN, taper=(1.0, 0.45))
    s.box((0, GATE_Y - 0.28, 3.8), (1.5, 0.06, 0.6), GOLD)
    for x in (-3.6, 3.6):
        s.stick((x, GATE_Y, 5.1), (x * 1.08, GATE_Y, 5.6), 0.1, 0.03, GOLD)
    for side in (-1, 1):                                                 # walls
        s.box((6.7 * side, GATE_Y, 1.5), (8.6, 0.6, 3.0), RED_WALL)
        s.box((6.7 * side, GATE_Y, 3.2), (9.2, 1.1, 0.4), TILE_GREEN, taper=(1.0, 0.4))
        for y in (0.6, -0.4):                                            # stone lanterns
            x = 3.6 * side
            s.box((x, y, 0.5), (0.5, 0.5, 1.0), STONE)
            s.box((x, y, 1.25), (0.7, 0.7, 0.5), STONE_LIGHT)
            s.box((x, y, 1.6), (0.9, 0.9, 0.25), STONE, taper=(1.0, 0.3))
        for k in range(8):                                               # pines on the cliff edge
            x, y = (8 + 2.2 * k) * side, -2.0 + 1.3 * (k % 3)
            s.stick((x, y, 0), (x, y, 2.4), 0.16, 0.12, WOOD_DARK)
            s.ball((x, y, 2.6), (1.4, 1.4, 0.6), (0.10, 0.28, 0.14, 1))
            s.ball((x, y, 3.3), (1.0, 1.0, 0.5), (0.12, 0.32, 0.16, 1))
    s.box((0, 16, 0.4), (13, 8, 0.8), STONE)                             # the pagoda beyond
    s.box((0, 16, 2.6), (9, 6, 3.6), RED_WALL)
    s.box((0, 16, 4.8), (11.5, 8.2, 0.8), TILE_GREEN, taper=(1.0, 0.55))
    s.box((0, 16, 6.0), (6, 4, 1.8), RED_WALL)
    s.box((0, 16, 7.3), (8, 5.6, 0.7), TILE_GREEN, taper=(1.0, 0.5))
    rng = random.Random(21)
    for k in range(25):
        x, y = rng.uniform(-200, 200), rng.uniform(80, 240)
        s.ball((x, y, -40), (40, 30, rng.uniform(40, 80)), (0.10, 0.12, 0.20, 1))
    for k in range(16):
        a = PI + PI * k / 15
        s.ball((24 * math.cos(a), 2 + 18 * math.sin(a), -14), (8, 8, 11), (0.26, 0.25, 0.25, 1))
    s.build("Gate")
    text("JIN", (0, GATE_Y - 0.32, 3.62), 0.42, INK)
    pts = [(x, GATE_Y - 0.4, 3.0) for x in (-1.5, 1.5)] + [(3.6 * side, y, 1.28) for side in (-1, 1) for y in (0.6, -0.4)]
    lanterns(pts, "GateLanterns", r=0.22)
    night_light()
    add_moon((-30, 150, 60), 10)
    f1.add_lamp((0, 0, 5.0), 500, (1.0, 0.68, 0.42))
    f1.add_lamp((0, -5, 3.0), 300, (0.8, 0.85, 1.0))
    f1.add_lamp((0, 8, 4.0), 300, (1.0, 0.6, 0.4))


def straw_dummy():
    """A straw training dummy on a post (body) and its head as a separate object."""
    s = fs.Set()
    s.stick((0, 0, WALL_Z), (0, 0, WALL_Z + 1.0), 0.06, 0.06, WOOD)
    s.stick((0, -0.45, WALL_Z + 0.85), (0, 0.45, WALL_Z + 0.85), 0.05, 0.05, WOOD)
    s.ball((0, 0, WALL_Z + 0.75), (0.22, 0.26, 0.34), (0.85, 0.72, 0.38, 1))
    s.box((0, 0, WALL_Z + 0.62), (0.46, 0.54, 0.06), RED)
    s.box((0, 0, WALL_Z + 0.05), (0.6, 0.6, 0.1), STONE)
    body = s.build("Dummy")
    h = fs.Set()
    h.ball((0, 0, 0), (0.18, 0.18, 0.2), (0.85, 0.72, 0.38, 1))
    h.ball((-0.16, 0.06, 0.04), (0.03, 0.03, 0.03), INK)
    h.ball((-0.16, -0.06, 0.04), (0.03, 0.03, 0.03), INK)
    h.box((0, 0, 0.17), (0.3, 0.3, 0.05), RED)
    return body, h.build("DummyHead")


def giant_steamer():
    """Grandma Bao's biggest bamboo steamer: a 4.4 m drum with a lid, origin at its base."""
    s = fs.Set()
    s.stick((0, 0, 0), (0, 0, 1.7), 2.2, 2.2, BAMBOO)
    for z in (0.15, 0.85, 1.55):
        s.stick((0, 0, z), (0, 0, z + 0.12), 2.24, 2.24, (0.48, 0.40, 0.20, 1))
    s.stick((0, 0, 1.7), (0, 0, 2.05), 2.28, 1.9, BAMBOO)
    s.stick((0, 0, 2.05), (0, 0, 2.3), 0.3, 0.25, (0.48, 0.40, 0.20, 1))
    return s.build("GiantSteamer")


def rocket_prop(name="Rocket"):
    s = fs.Set()
    s.stick((-0.15, 0, 0), (0.15, 0, 0), 0.05, 0.05, RED)
    s.stick((0.15, 0, 0), (0.25, 0, 0), 0.05, 0.005, GOLD)
    return s.build(name)


# ============================================================ new shots ==
def shot_training(shot):
    """Sunset on the Wall. Hong teaches the crane stance; Dog falls over. Mei test-flies her rotor pack and
    blows Hong's feathers about. Dog kicks the straw dummy's head clean off the Wall. Bao calls."""
    great_wall_set(light=dusk_light)
    dog, hong, mei = make_dog(), make_hong(), make_mei()
    H = V((1.9, 0.8, WALL_Z))
    D = V((-0.9, -0.5, WALL_Z))
    body, head = straw_dummy()
    DUMMY = V((0.15, -0.75, 0))
    body.location = DUMMY
    head_rest = DUMMY + V((0, 0, WALL_Z + 1.12))

    def head_at(t):
        u = max(0.0, t - 24.4)
        return head_rest + V((1.2 * u, -4.5 * u, 4.2 * u - 4.9 * u * u))
    K.mover(shot, head, head_at, 0.0, roll=lambda t: 9 * max(0.0, t - 24.4))
    K.show(shot, head, None, 26.5)

    def h_act(pose, t):
        pose["heading"] = aim(H, D) + 0.3 * pulse(t, 14.5, 21, 0.4) * math.sin(5 * t)
        crane_stance(pose, t, pulse(t, 4.0, 13.5, 0.5))
        flail = pulse(t, 18.0, 21.0, 0.3)
        arm(pose, "L", out=1.0 + 0.6 * flail * math.sin(15 * t), fwd=0.5 * flail)
        arm(pose, "R", out=1.0 * flail + 0.3 * flail * math.sin(17 * t), fwd=0.8 * flail)
        point = pulse(t, 21.6, 24.0, 0.3)
        if point:
            arm(pose, "R", fwd=1.4 * point, out=0.2)
        nod = pulse(t, 27.4, 29.0, 0.2)
        add_turn(pose, "Head", pitch=0.35 * nod * math.sin(8 * t))
        return pose

    shot.actor(hong, K.person(at=H, heading=aim(H, D), extra=h_act, talk=talk("training", "HONG")))

    def d_act(pose, t):
        pose["heading"] = aim(D, H) if t < 21 else aim(D, DUMMY)
        leg = pulse(t, 8.6, 11.2, 0.4)
        add_turn(pose, "Thigh_R", pitch=-1.0 * leg)
        add_turn(pose, "Shank_R", pitch=1.3 * leg)
        add_turn(pose, "Body", roll=0.18 * leg * math.sin(7 * t))
        fall = pulse(t, 11.2, 14.2, 0.45)
        add_turn(pose, "Body", roll=1.25 * fall)
        pose["lift"] = pose.get("lift", 0.0) - 0.32 * fall
        kick = pulse(t, 23.4, 25.0, 0.35)
        add_turn(pose, "Thigh_R", pitch=-1.5 * kick)
        add_turn(pose, "Shank_R", pitch=-0.4 * kick)
        add_turn(pose, "Body", pitch=-0.2 * kick)
        for side, s in SIDES:
            if kick > 0:
                pose[f"Wing1_{s}"] = (0.2, 0.0, 0.6 * side * kick)
        return pose

    shot.actor(dog, K.turkey_actor(at=D, heading=aim(D, H), talk=talk("training", "DOG"), seed=0.5, extra=d_act,
                                   worry=lambda t: -0.8 * pulse(t, 21.5, 25, 0.3) + 0.6 * pulse(t, 11.2, 14, 0.3)))
    mei_rotor(mei)
    mei_tablet(mei)
    M0, M1 = V((5.5, -1.2, WALL_Z)), V((3.2, -1.3, WALL_Z))

    def m_act(pose, t):
        fly = pulse(t, 14.2, 21.2, 0.8)
        drift = M0.lerp(M1, ramp(t, 14.2, 20.0))
        pose["at"] = drift + V((0, 0, 1.6 * fly + 0.18 * fly * math.sin(4 * t)))
        pose["heading"] = PI - 0.4 if t < 21.2 else aim(M1, D) + 0.6
        arm(pose, "L", out=0.9 * fly)
        if fly < 0.05:
            arm(pose, "R", fwd=1.0, bend=1.3 * pulse(t, 28.5, 32, 0.3))
        else:
            arm(pose, "R", out=0.9 * fly)
        return pose

    shot.actor(mei, K.person(at=M0, extra=m_act, talk=talk("training", "MEI")))
    for i in range(4):
        shot.poof(V((2.4 + 0.3 * i, 0.3, WALL_Z + 0.4)), 17.4 + 0.7 * i, count=8, size=0.18, reach=1.0, colour=(0.95, 0.95, 0.95, 1))
    shot.poof(head_rest, 24.4, count=10, size=0.25, reach=1.0, colour=(0.85, 0.72, 0.38, 1))
    shot.camera(lambda t: V((7.5 - 2 * ramp(t, 0, 4), -10.0, 6.8)), (0.5, 0, 4.0), lens=28)
    shot.cut(4.0, 8.4, (-1.2, -2.6, 4.3), H + V((0, 0, 1.5)), lens=34)
    shot.cut(8.4, 14.2, (1.4, -4.2, 4.2), D + V((0, 0, 0.6)), lens=32)
    shot.cut(14.2, 21.4, (0.8, -6.8, 5.0), lambda t: H.lerp(M1, 0.5) + V((0, 0, 1.6)), lens=28)
    shot.cut(21.4, 23.4, (-1.4, -3.2, 4.9), H + V((0, 0, 1.3)), lens=34)
    shot.cut(23.4, 27.2, (-3.2, -3.8, 4.9), lambda t: V((DUMMY.x * 0.5 + D.x * 0.5, DUMMY.y * 0.5 + D.y * 0.5, WALL_Z + 0.7 + 0.25 * ramp(t, 24.4, 26))), lens=30)
    shot.cut(27.2, 29.4, (-1.0, -2.8, 4.9), H + V((0, 0, 1.3)), lens=36)
    shot.cut(29.4, 32.0, (5.6, -4.8, 5.4), M1 + V((0, 0, 0.9)), lens=30)


def shot_workshop(shot):
    """Mei's gadget workshop. The firecracker launcher goes off into the ceiling; the rotor pack; Dog gets
    a lunchbox. Bao comes in with dumplings. Hong: the market, tonight."""
    workshop_set()
    dog, hong, mei, bao = make_dog(), make_hong(), make_mei(), make_bao()
    mei_tablet(mei)
    M = V((0.0, 3.95, 0.45))
    shot.actor(mei, K.person(at=M, heading=-HALF, talk=talk("workshop", "MEI"),
                             extra=lambda pose, t: pose.update(at=M) or
                             arm(pose, "L", fwd=0.9 * pulse(t, 5.6, 9.6, 0.3) + 0.9 * pulse(t, 15.0, 20.0, 0.3),
                                 out=0.6 * pulse(t, 1.0, 4.8, 0.3) + 0.3 * pulse(t, 15.0, 20.0, 0.3), bend=0.3) or
                             arm(pose, "R", fwd=1.0, bend=1.3) or
                             add_turn(pose, "Head", yaw=0.5 * pulse(t, 5.6, 9.6, 0.3) - 0.5 * pulse(t, 15, 19, 0.3)) or pose))
    D = V((-1.1, 1.3, 0))
    shot.actor(dog, K.turkey_actor(at=D, heading=HALF - 0.25, talk=talk("workshop", "DOG"), seed=0.7,
                                   startle=10.3, look=lambda t: (0.6 * pulse(t, 15.5, 20, 0.4), 0.0),
                                   worry=lambda t: 0.8 * pulse(t, 19.5, 22.5, 0.3)))
    Hn = V((1.4, 1.4, 0))

    def h_act(pose, t):
        duck = pulse(t, 10.2, 11.8, 0.25)
        add_turn(pose, "Spine", pitch=0.9 * duck)
        arm(pose, "L", out=1.2 * duck, fwd=0.5 * duck)
        arm(pose, "R", out=1.2 * duck, fwd=0.5 * duck)
        dust = pulse(t, 11.8, 14.6, 0.3)
        arm(pose, "R", fwd=0.8 * dust, bend=1.4 * dust * (0.6 + 0.4 * math.sin(9 * t)))
        if t > 26.8:
            pose["heading"] = HALF + 0.3 - 0.9 * ramp(t, 26.8, 27.6)
        return pose

    shot.actor(hong, K.person(at=Hn, heading=HALF + 0.3, extra=h_act, talk=talk("workshop", "HONG")))
    b_path = Path([(0, 6.6, 3.4, 0), (21.0, 6.6, 3.4, 0), (23.2, 2.9, 1.0, 0), (40, 2.9, 1.0, 0)])

    def b_act(pose, t):
        if t > 23.2:
            pose["heading"] = PI - 0.2
        arm(pose, "L", fwd=1.1, bend=0.9)
        arm(pose, "R", fwd=1.1, bend=0.9)
        return pose

    shot.actor(bao, K.person(b_path, extra=b_act, talk=talk("workshop", "BAO")))
    tray = fs.Set()
    tray.stick((0, 0, 0), (0, 0, 0.16), 0.3, 0.3, BAMBOO)
    for k in range(5):
        a = 2 * PI * k / 5
        tray.ball((0.15 * math.cos(a), 0.15 * math.sin(a), 0.19), (0.07, 0.07, 0.05), CREAM)
    tr = tray.build("Tray")
    K.mover(shot, tr, lambda t: b_path.at(t) + V((-0.5 if t > 23.2 else 0.0, 0.0 if t > 23.2 else -0.5, 1.05)), 0.0)
    rk = rocket_prop()
    p0, p1 = V((1.45, 2.85, 1.25)), V((2.4, 2.4, 3.4))
    K.mover(shot, rk, lambda t: p0.lerp(p1, ramp(t, 9.8, 10.4)), aim(p0, p1),
            pitch=lambda t: math.atan2(p1.z - p0.z, (p1.xy - p0.xy).length))
    K.show(shot, rk, 9.8, 10.4)
    shot.poof(p0, 9.8, count=8, size=0.25, reach=0.8, colour=(0.6, 0.6, 0.6, 1))
    for i, c in enumerate((YELLOW, RED, (0.3, 0.9, 1.0, 1))):
        shot.poof(p1 + V((0.3 * i - 0.3, 0, -0.2)), 10.4 + 0.15 * i, count=14, size=0.35, reach=1.6, colour=c)
    shot.camera(lambda t: V((0.3 * math.sin(0.2 * t), -2.4, 2.0)), (0, 3.0, 1.1), lens=26)
    shot.cut(1.0, 5.0, (0.6, 1.5, 1.3), M + V((0, 0, 0.75)), lens=38)
    shot.cut(5.0, 9.4, (-0.8, -1.4, 1.6), (0.9, 2.4, 1.0), lens=30)
    shot.cut(11.4, 15.0, (3.4, -1.0, 1.8), Hn + V((0, 0, 1.3)), lens=32)
    shot.cut(15.0, 21.0, (-2.4, 0.8, 1.4), (-0.8, 2.9, 1.0), lens=34)
    shot.cut(21.0, 26.8, (3.4, -2.2, 1.8), lambda t: b_path.at(t) + V((0, 0, 1.3)), lens=28)
    shot.cut(26.8, 30.0, (-0.6, -1.2, 1.7), Hn + V((0.3, 0, 1.3)), lens=32)
    shot.label("THE WORKSHOP", (0, 3.0, 2.6), 0.5, 3.5, character=True)


def shot_rooftops(shot):
    """Over the rooftops after the weasels and their crate. Dog stops dead at an alley; Hong flies him across.
    The weasels throw firecrackers, then leap off the last roof into the bamboo."""
    rooftop_set()
    weasels = make_weasels(3)
    offs = (1.2, -0.6, -4.0)
    w_paths = [Path([(0, -7 + o, (0.6, -0.6, 0.2)[i], 0), (32, 70 + o, (0.6, -0.6, 0.2)[i], 0)]) for i, o in enumerate(offs)]
    for i, (w, p) in enumerate(zip(weasels, w_paths)):
        def w_act(pose, t, p=p, i=i):
            x = p.at(t).x
            pose["at"] = V((x, p.at(t).y, roof_z(x)))
            if i < 2:
                arm(pose, "R", fwd=0.2, bend=2.6)
                arm(pose, "L", fwd=0.2, bend=2.6)
            else:
                throw = pulse(t, 19.8, 20.6, 0.15) + pulse(t, 21.0, 21.8, 0.15)
                arm(pose, "R", fwd=2.6 * throw, out=0.3)
                if throw:
                    pose["heading"] = PI
            if x > ROOF_END:
                arm(pose, "L", out=1.6)
                arm(pose, "R", out=1.6)
            return pose
        shot.actor(w, K.person(p, extra=w_act, talk=talk("rooftops", "WEASEL") if i == 2 else ()))
    crate = fs.Set()
    crate.box((0, 0, 0), (2.4, 0.9, 0.7), WOOD)
    crate.box((0, -0.46, 0), (2.4, 0.02, 0.15), RED)
    c_obj = crate.build("Crate")
    cx = lambda t: (w_paths[0].at(t).x + w_paths[1].at(t).x) / 2
    K.mover(shot, c_obj, lambda t: V((cx(t), 0.0, roof_z(cx(t)) + 1.25)), 0.0, roll=lambda t: 0.6 * ramp(cx(t), ROOF_END, ROOF_END + 4))
    dog, hong, mei = make_dog(), make_hong(), make_mei()
    mei_tablet(mei)
    FLY0, FLY1 = 15.2, 17.6
    d_path = Path([(0, -22, -0.6, 0), (12, 3.4, -0.6, 0), (FLY0, 3.4, -0.6, 0), (FLY1, 8.9, -0.6, 0), (32, 38, -0.6, 0)])
    flight = lambda t: 1.5 * math.sin(PI * ramp(t, FLY0, FLY1))

    def d_z(t):
        x = d_path.at(t).x
        return ROOF + flight(t) if FLY0 <= t <= FLY1 else roof_z(x)

    shot.actor(dog, K.turkey_actor(d_path, talk=talk("rooftops", "DOG"), seed=0.3,
                                   extra=lambda pose, t: pose.update(at=V((d_path.at(t).x, -0.6, d_z(t)))) or pose,
                                   worry=lambda t: 0.9 * pulse(t, 12, 15.5, 0.3), startle=20.8))
    h_path = Path([(0, -21, 0.4, 0), (12, 2.6, 0.4, 0), (14.4, 2.6, 0.4, 0), (FLY0, 3.4, -0.6, 0), (FLY1, 8.6, -0.6, 0),
                   (18.2, 8.6, 0.4, 0), (32, 40, 0.4, 0)])
    lifted = lambda t: ramp(t, 14.4, FLY0) * (1 - ramp(t, FLY1, 18.2))

    def h_act(pose, t):
        x = h_path.at(t).x
        k = lifted(t)
        pose["at"] = V((x, h_path.at(t).y, roof_z(x) * (1 - k) + (ROOF + 1.6 + flight(t)) * k))
        if k > 0:
            beat = math.sin(2 * PI * 2.6 * t)
            for side in ("L", "R"):
                s = 1 if side == "L" else -1
                pose["UpperArm_" + side] = (0, 0, s * (0.55 * beat) * k + pose.get("UpperArm_" + side, (0, 0, 0))[2] * (1 - k))
                pose["Thigh_" + side] = (1.0 * k, 0, 0)
            pose["heading"] = 0.0
        return pose

    shot.actor(hong, K.person(h_path, extra=h_act, talk=talk("rooftops", "HONG")))
    m_path = Path([(0, -19.5, 0.9, 0), (32, 45, 0.9, 0)])

    def m_act(pose, t):
        x = m_path.at(t).x
        z = roof_z(x)
        pose["at"] = V((x, 0.9, z))
        air = ramp(z - ROOF, 0.0, 0.6)
        arm(pose, "L", out=1.3 * air)
        return pose

    shot.actor(mei, K.person(m_path, extra=m_act, talk=talk("rooftops", "MEI")))
    for i, when in enumerate((20.6, 21.0, 21.8, 22.2)):
        where = (d_path.at(when) if i % 2 == 0 else m_path.at(when)) + V((1.6, 0.4 * (i - 1.5), 0))
        shot.poof(V((where.x, where.y, ROOF + 0.3)), when, count=12, size=0.4, reach=1.4, colour=(RED, YELLOW)[i % 2])
    wc = lambda t: w_paths[0].at(t)
    shot.camera(lambda t: wc(t) + V((-3.0, -9.5, 3.0 + ROOF)), lambda t: V((wc(t).x + 2.5, 0, ROOF + 1.0)), lens=28)
    shot.cut(6.0, 12.0, lambda t: d_path.at(t) + V((-2.5, -7.5, ROOF + 2.4)), lambda t: d_path.at(t) + V((3.0, 0.6, ROOF + 0.9)), lens=28)
    shot.cut(12.0, 15.0, (8.5, -5.5, ROOF + 2.6), (3.2, -0.2, ROOF + 0.8), lens=32)
    shot.cut(15.0, 18.4, (6.0, -11.5, ROOF + 2.8), (6.0, 0, ROOF + 1.8), lens=28)
    shot.cut(18.4, 24.0, lambda t: m_path.at(t) + V((-2.0, -6.0, ROOF + 3.2)), lambda t: m_path.at(t) + V((2.5, 0, ROOF + 0.6)), lens=28)
    shot.cut(24.0, 29.0, (56.0, -11.0, ROOF + 2.6), lambda t: V((wc(t).x, 0, roof_z(wc(t).x) + 1.0)), lens=30)
    shot.cut(29.0, 32.0, (44.0, -22.0, ROOF + 9.0), (62.0, 0, ROOF - 2.0), lens=30)


AMBUSH_SPOTS = {"hong": V((-1.2, 0.8, 0)), "mei": V((0.2, 0.3, 0)), "dog": V((1.3, 0.6, 0))}


def shot_ambush(shot):
    """The temple gate at the top of the stairs. Four Shadow Weasels drop from the gate roof. Hong takes two,
    Mei's firecracker launcher takes one, and Dog does the crane kick for real."""
    gate_set()
    stair_z = lambda y: 0.0                 # the ground plane covers the stairs, so the climb happens at landing level
    paths = {}
    for name, x0, y0 in (("hong", -1.2, -7.0), ("mei", 0.2, -8.0), ("dog", 1.3, -9.0)):
        end = AMBUSH_SPOTS[name]
        pts = [(6.0 * k / 6, x0 + (end.x - x0) * k / 6, y0 + (end.y - y0) * k / 6, 0) for k in range(7)]
        paths[name] = Path(pts + [(40, end.x, end.y, 0)])
    up = lambda p: (lambda t: p.at(t) + V((0, 0, stair_z(p.at(t).y))))
    weasels = make_weasels(4)
    spots = [V((-3.0, 2.0, 0)), V((-1.8, 3.6, 0)), V((2.1, 3.2, 0)), V((4.0, 1.8, 0))]
    hits = (10.6, 11.8, 15.8, 20.6)
    rng = random.Random(7)
    for i, (w, spot) in enumerate(zip(weasels, spots)):
        roof = V((spot.x * 0.6, GATE_Y, 5.2))
        fly = V((rng.uniform(-5, -2) if spot.x < 0 else rng.uniform(2, 5), rng.uniform(7, 10), 0))

        def w_act(pose, t, spot=spot, roof=roof, fly=fly, i=i):
            drop = ramp(t, 6.4 + 0.3 * i, 7.2 + 0.3 * i)
            here = roof.lerp(spot, drop) + V((0, 0, 1.0 * math.sin(PI * drop)))
            if i == 3:
                here = here.lerp(V((2.1, 1.0, 0)), ramp(t, 18.8, 20.6))
            k = ramp(t, hits[i], hits[i] + 0.9)
            pose["at"] = here.lerp(here + fly, k) + V((0, 0, 3.2 * math.sin(PI * k)))
            pose["heading"] = aim(spot, V((0.2, 0.4, 0))) + 6 * k
            arm(pose, "R", fwd=1.2 * (1 - k), out=0.6, bend=0.6)
            arm(pose, "L", fwd=0.9 * (1 - k), out=0.4 + k, bend=0.6)
            if drop < 1:
                add_turn(pose, "Spine", pitch=0.5 * (1 - drop))
            if t > hits[i] + 0.9:
                pose["lift"] = -0.6
                add_turn(pose, "Hips", pitch=-1.4)
            return pose
        shot.actor(w, K.person(at=roof, extra=w_act, talk=talk("ambush", "WEASEL") if i in (0, 3) else ()))
    hong, mei, dog = make_hong(), make_mei(), make_dog()
    hp = paths["hong"]
    fight = Path([(0, -1.2, 0.8, 0), (9.8, -1.2, 0.8, 0), (10.4, -2.2, 1.4, 0), (11.4, -1.5, 2.6, 0), (14.0, -1.5, 2.6, 0),
                  (16.0, -1.2, 0.8, 0), (40, -1.2, 0.8, 0)])

    def h_act(pose, t):
        pose["at"] = up(hp)(t) if t < 6 else fight.at(t)
        strike = pulse(t, 10.3, 11.0, 0.15) + pulse(t, 11.5, 12.2, 0.15)
        arm(pose, "R", fwd=1.5 * strike, out=0.8 * strike)
        arm(pose, "L", out=0.8 * strike)
        if 9.8 < t < 14:
            pose["heading"] = HALF + 0.8 * math.sin(3 * t)
        crane_stance(pose, t, pulse(t, 7.0, 9.6, 0.4))
        if t > 16:
            pose["heading"] = HALF - 0.2
        return pose

    shot.actor(hong, K.person(hp, extra=h_act, talk=talk("ambush", "HONG")))
    mei_tablet(mei)
    mp = paths["mei"]
    tube = tm.Parts()
    tube.limb((0.05, 0.25, MEI_SHOULDER + 0.05), (0.05, -0.25, MEI_SHOULDER + 0.12), 0.07, 0.07, RED, {"Hand_L": 1.0})
    launcher = tube.to_object("Launcher", mei, fs.paint_material())
    K.show(shot, launcher, 13.8)
    shot.actor(mei, K.person(mp, talk=talk("ambush", "MEI"),
                             extra=lambda pose, t: pose.update(at=up(mp)(t)) or
                             (pose.update(heading=aim(AMBUSH_SPOTS["mei"], spots[2])) if 13.8 < t < 17 else None) or
                             arm(pose, "L", fwd=1.4 * pulse(t, 14.0, 16.4, 0.3), out=0.2) or arm(pose, "R", fwd=1.0, bend=1.3) or pose))
    rk = rocket_prop()
    r0, r1 = V((0.5, 0.6, 0.95)), spots[2] + V((0, 0, 0.9))
    K.mover(shot, rk, lambda t: r0.lerp(r1, ramp(t, 15.0, 15.8)), aim(r0, r1))
    K.show(shot, rk, 15.0, 15.8)
    dp = paths["dog"]
    dhome = AMBUSH_SPOTS["dog"]

    def d_act(pose, t):
        pose["at"] = up(dp)(t)
        if t > 6:
            pose["heading"] = aim(dhome, spots[3])
        stance = pulse(t, 18.6, 20.4, 0.4)
        add_turn(pose, "Thigh_L", pitch=-1.0 * stance)
        add_turn(pose, "Shank_L", pitch=1.3 * stance)
        kick = pulse(t, 20.3, 21.6, 0.3)
        add_turn(pose, "Thigh_R", pitch=-1.5 * kick)
        add_turn(pose, "Shank_R", pitch=-0.4 * kick)
        for side, s in SIDES:
            w = max(stance, kick)
            if w > 0:
                pose[f"Wing1_{s}"] = (0.2, 0.0, 0.6 * side * w)
        hop = pulse(t, 25.8, 28.0, 0.2)
        pose["lift"] = pose.get("lift", 0.0) + 0.3 * hop * abs(math.sin(9 * t))
        return pose

    shot.actor(dog, K.turkey_actor(dp, talk=talk("ambush", "DOG"), seed=0.6, extra=d_act, startle=6.8,
                                   worry=lambda t: -0.9 * pulse(t, 18.0, 22.0, 0.3)))
    for i, h in enumerate(hits):
        shot.poof(spots[i] + V((0, 0, 1.0)) if i < 3 else V((2.1, 1.0, 1.0)), h, count=12, size=0.45, reach=1.8,
                  colour=(YELLOW, YELLOW, RED, YELLOW)[i])
    shot.camera(lambda t: up(dp)(t) + V((2.4, -5.2, 2.2)), lambda t: up(hp)(t) + V((0.6, 2.0, 0.8)), lens=28)
    shot.cut(6.0, 10.0, (0.0, -7.5, 3.2), (0, 2.2, 2.0), lens=24)
    shot.cut(10.0, 13.8, (-1.5, -5.0, 2.6), (-2.0, 1.8, 1.1), lens=30)
    shot.cut(13.8, 17.6, (2.6, -2.4, 1.3), (1.0, 1.8, 0.9), lens=30)
    shot.cut(17.6, 22.6, (2.6, -3.0, 0.9), (2.4, 1.0, 0.6), lens=30)
    shot.cut(22.6, 25.6, (0.4, -5.2, 2.1), (-0.9, 0.8, 1.4), lens=32)
    shot.cut(25.6, 32.0, (0.2, -5.6, 2.0), (0.2, 2.5, 1.6), lens=28)
    shot.label("THE TEMPLE GATE", (0, GATE_Y, 6.2), 1.0, 5.5, character=True)


def shot_capture(shot):
    """Below the mountain the river is quiet. Jin and her weasels surface, soaked, and climb out, straight into
    Grandma Bao, who drops her biggest steamer over the lot of them. The trio arrive."""
    river_set()
    jin = make_jin()
    J0, J1 = V((1.0, -5.0, 0)), V((1.0, -9.2, 0.6))

    def wade(start, end, rise, out_a, out_b):
        def at(t):
            sink = -1.55 + 1.15 * ramp(t, rise, rise + 1.2)
            if t < out_a:
                return V((start.x, start.y, sink))
            k = ramp(t, out_a, out_b)
            p = start.lerp(end, k)
            z = sink * (1 - k) + 0.6 * k + 0.35 * math.sin(PI * ramp(t, out_b - 1.0, out_b))
            return V((p.x, p.y, z))
        return at

    j_at = wade(J0, J1, 0.6, 5.0, 11.0)

    def j_act(pose, t):
        pose["at"] = j_at(t)
        pose["heading"] = -HALF
        shiver = 0.05 * math.sin(30 * t)
        add_turn(pose, "Chest", roll=shiver)
        point = pulse(t, 10.6, 12.6, 0.3)
        arm(pose, "R", fwd=1.6 * point, out=0.3)
        shock = pulse(t, 13.2, 17.2, 0.3)
        arm(pose, "L", fwd=0.6 * shock, out=1.4 * shock)
        add_turn(pose, "Spine", pitch=-0.3 * shock)
        return pose

    shot.actor(jin, K.person(at=J0, extra=j_act, talk=talk("capture", "JIN")))
    weasels = make_weasels(3)
    ws = [(V((-1.0, -4.6, 0)), V((-0.6, -9.6, 0.6))), (V((2.8, -4.4, 0)), V((2.4, -9.8, 0.6))), (V((0.0, -3.6, 0)), V((0.4, -10.2, 0.6)))]
    for i, (w, (a, b)) in enumerate(zip(weasels, ws)):
        at = wade(a, b, 2.4 + 0.5 * i, 5.4 + 0.3 * i, 11.4 + 0.3 * i)
        shot.actor(w, K.person(at=a, talk=talk("capture", "WEASEL") if i == 0 else (),
                               extra=lambda pose, t, at=at, i=i: pose.update(at=at(t), heading=-HALF + 0.2 * (i - 1)) or
                               arm(pose, "R", fwd=0.5, out=1.5 * pulse(t, 13.2, 17.2, 0.3), bend=0.4) or
                               add_turn(pose, "Head", yaw=0.2 * math.sin(4 * t + i)) or pose))
    K.show(shot, [jin] + weasels, None, 17.3)
    bao = make_bao()
    B = V((3.9, -12.2, 0.6))
    b_path = Path([(0, 10.0, -11.6, 0.6), (11.0, 10.0, -11.6, 0.6), (13.0, B.x, B.y, 0.6), (40, B.x, B.y, 0.6)])

    def b_act(pose, t):
        pose["at"] = b_path.at(t)
        if t > 13:
            pose["heading"] = aim(B, J1)
        lift = 1 - ramp(t, 16.4, 17.0)
        arm(pose, "L", fwd=2.7 * lift + 0.4, out=0.2)
        arm(pose, "R", fwd=2.7 * lift + 0.4, out=0.2)
        brush = pulse(t, 22.0, 26.0, 0.3)
        arm(pose, "R", fwd=0.9 * brush + 0.4 * (1 - brush), bend=1.2 * brush * (0.6 + 0.4 * math.sin(8 * t)))
        return pose

    shot.actor(bao, K.person(b_path, extra=b_act, talk=talk("capture", "BAO")))
    steamer = giant_steamer()
    C = V((0.9, -9.7, 0.6))

    def st_at(t):
        held = b_path.at(t) + V((0.6, 0.6, 3.6))
        k = ramp(t, 16.4, 17.2)
        p = held.lerp(C, k)
        return p + V((0, 0, 2.0 * math.sin(PI * k)))
    K.mover(shot, steamer, st_at, 0.0, roll=lambda t: 0.04 * math.sin(23 * t) * pulse(t, 19.5, 30, 0.2) * (0.5 + 0.5 * math.sin(3 * t)))
    shot.poof(C + V((0, 0, 0.3)), 17.2, count=18, size=0.6, reach=3.0, colour=(0.85, 0.85, 0.8, 1))
    hong, mei, dog = make_hong(), make_mei(), make_dog()
    for who, (y, stop) in ((hong, (-11.4, -3.2)), (mei, (-10.6, -4.4)), (dog, (-12.0, -5.2))):
        p = Path([(0, -30, y, 0.6), (18.0, -30, y, 0.6), (22.0, stop, y, 0.6), (40, stop, y, 0.6)])
        lift = lambda pose, t, p=p: pose.update(at=p.at(t)) or pose
        if who is dog:
            shot.actor(dog, K.turkey_actor(p, talk=talk("capture", "DOG"), seed=0.3, extra=lift))
        else:
            name = "HONG" if who is hong else "MEI"
            shot.actor(who, K.person(p, talk=talk("capture", name),
                                     extra=lambda pose, t, lift=lift, w=who: lift(pose, t) or
                                     (pose.update(heading=0.2) if t > 22 else None) or
                                     (arm(pose, "R", fwd=1.0, bend=1.3) if w is mei and t > 22 else None) or pose))
    mei_tablet(mei)
    shot.camera(lambda t: V((6.5 - 1.5 * ramp(t, 0, 5), 2.6, 1.4)), (1.0, -6.5, 0.2), lens=28)
    shot.cut(3.4, 7.0, (3.6, -1.2, 1.5), (1.0, -5.4, 0.9), lens=32)
    shot.cut(7.0, 10.0, (-1.4, -1.8, 0.8), lambda t: j_at(t).lerp(V((-0.6, -6.0, 0.4)), 0.5), lens=30)
    shot.cut(10.0, 12.6, (1.2, -3.2, 1.8), (1.6, -10.6, 1.4), lens=26)
    shot.cut(12.6, 15.4, (-1.6, -13.8, 2.2), B + V((0, 0, 2.7)), lens=24)
    shot.cut(15.4, 18.6, (1.0, -1.0, 3.2), (1.6, -10.0, 1.6), lens=24)
    shot.cut(18.6, 26.0, (2.5, 0.5, 3.4), (-0.5, -10.0, 1.5), lens=24)
    shot.cut(26.0, 30.0, (-1.2, -7.6, 1.5), lambda t: V((-2.6, -11.0, 1.9)).lerp(C + V((0, 0, 1.4)), ramp(t, 28.0, 29.0)), lens=32)
    shot.label("GRANDMA BAO", B + V((0, 0, 2.8)), 12.8, 15.4, character=True)


# ================================================================= voices ==
VOICE = {
    "cold_open": ("Madame Jin's temple, night", [
        (0.5, "SFX", "Wind on the mountain. A gong."),
        (1.2, "NARRATOR", "A mountain above the city. The night before the Lantern Festival."),
        (5.4, "JIN", "Tomorrow, the whole city looks up at the moon."),
        (9.6, "JIN", "So tomorrow, I take it."),
        (12.4, "SFX", "Gears grinding. The giant mirror swings up."),
        (15.0, "JIN", "Every beam of moonlight, caught in my mirror. And sold back, by the hour."),
        (20.4, "WEASEL", "*(cheering)* Moon money! Moon money!"),
    ]),
    "title": ("Title", [(0.3, "SFX", "A gong into the spy theme.")]),
    "great_wall": ("The Great Wall", [
        (0.5, "SFX", "Wind. Birdsong. Footsteps on stone."),
        (2.0, "NARRATOR", "China. Agent Dog has been sent to meet his new partners."),
        (7.6, "DOG", "Master Hong? They said to look for a crane."),
        (10.6, "HONG", "You are late. Lesson one: patience."),
        (13.0, "SFX", "A staff whirls through the air."),
        (16.8, "MEI", "Hi! I'm Mei! I hacked the Great Wall. It has wi-fi!"),
        (21.4, "HONG", "*(sigh)* Lesson two. More patience."),
        (25.0, "DOG", "I like her already."),
    ]),
    "training": ("Training on the Wall", [
        (0.4, "SFX", "Evening wind. A distant gong. Swallows."),
        (1.0, "NARRATOR", "That evening, on the Wall, training began."),
        (4.2, "HONG", "The crane stands on one leg. Like this."),
        (8.2, "DOG", "One leg. Easy."),
        (11.3, "SFX", "Wobble. Thud."),
        (12.6, "DOG", "*(from the floor)* Not easy."),
        (14.8, "MEI", "Rotor pack test! Look, no legs!"),
        (18.4, "HONG", "Mei! My feathers!"),
        (21.6, "HONG", "Turkey. Kick the dummy. With your heart."),
        (24.4, "SFX", "Thwack! A straw head sails over the Wall."),
        (25.4, "DOG", "Did that... count?"),
        (27.4, "HONG", "*(nodding slowly)* It counts."),
        (29.6, "MEI", "Grandma Bao's calling. Dinner, and a mission!"),
    ]),
    "dumpling": ("Bao's dumpling shop", [
        (0.3, "SFX", "A bell over the door. Steam hissing."),
        (1.0, "BAO", "Sit. Eat. The briefing is in the dumplings."),
        (6.3, "MEI", "Madame Jin. She built a mirror the size of a stadium."),
        (9.9, "DOG", "What does she want with a mirror?"),
        (11.7, "HONG", "To catch the moon. And keep it."),
        (15.6, "DOG", "Can you even steal a moon?"),
        (17.3, "BAO", "Not if you stop her first. Now, eat."),
    ]),
    "workshop": ("Mei's workshop", [
        (0.3, "SFX", "Machines humming. Something sparking."),
        (1.0, "MEI", "Welcome to my workshop! Don't touch anything. Especially that."),
        (5.4, "DOG", "What's that?"),
        (6.4, "MEI", "Firecracker launcher. For emergencies. And birthdays."),
        (9.8, "SFX", "Fwoosh! Bang! Sparks off the ceiling."),
        (11.8, "HONG", "*(dusting himself off)* Lesson three. Never stand near Mei."),
        (15.2, "MEI", "This is the rotor pack. Mine flies."),
        (18.0, "MEI", "Yours is a lunchbox."),
        (20.0, "DOG", "A lunchbox?"),
        (22.4, "BAO", "Full of dumplings. A good agent never fights hungry."),
        (27.0, "HONG", "The market. Tonight. Jin's weasels will be there."),
    ]),
    "night_market": ("The night market", [
        (0.3, "SFX", "Market chatter. Sizzling woks. Firecrackers far away."),
        (2.0, "NARRATOR", "The night market, on the eve of the festival."),
        (7.0, "MEI", "Ooh, sugar dragons!"),
        (11.0, "HONG", "Focus, Mei."),
        (14.6, "WEASEL", "*(whispering)* Quiet! Fragile mirror coming through."),
        (17.6, "DOG", "Ninjas. Carrying a very large mirror."),
        (20.8, "HONG", "After them!"),
        (23.0, "MEI", "Sorry! Sorry! Excuse us! Agents coming through!"),
    ]),
    "rooftops": ("The rooftops", [
        (0.3, "SFX", "Running feet on tiles. Wind. Lanterns swinging."),
        (1.0, "WEASEL", "Faster! The turkey's still behind us!"),
        (5.0, "NARRATOR", "Over the rooftops of the old city."),
        (8.4, "MEI", "Jump the alleys! It's fun!"),
        (12.4, "DOG", "*(skidding to a stop)* I don't do gaps."),
        (14.6, "HONG", "Hold still, turkey."),
        (15.6, "SFX", "Big wing flaps. Dog yelps."),
        (16.4, "DOG", "*(dangling)* I said I don't do gaps!"),
        (19.8, "WEASEL", "Firecrackers! Throw them!"),
        (20.6, "SFX", "Firecrackers bang across the roof."),
        (23.4, "MEI", "Missed me! Missed me!"),
        (26.0, "WEASEL", "To the forest! Jump!"),
        (29.2, "DOG", "*(far off)* Of course. The forest."),
    ]),
    "bamboo": ("The bamboo forest", [
        (0.3, "SFX", "Running feet. Bamboo knocking."),
        (2.0, "DOG", "*(panting)* Why. Is it. Always running."),
        (8.2, "HONG", "Hyaaah!"),
        (12.0, "DOG", "Show-off."),
        (13.6, "MEI", "Drone's up. They're heading for the river!"),
        (19.0, "HONG", "Then we take a boat."),
    ]),
    "river": ("The river", [
        (0.3, "SFX", "Water. A big drum. Boom, boom."),
        (2.0, "HONG", "Stroke! Stroke! Stroke!"),
        (7.2, "MEI", "Faster! They're getting away!"),
        (9.4, "DOG", "I'm a turkey, not a duck!"),
        (14.6, "WEASEL", "Paddle! She'll turn us into lanterns!"),
        (20.4, "NARRATOR", "The weasels made it to the mountain first."),
    ]),
    "ascent": ("The stairs", [
        (0.4, "SFX", "Footsteps on stone. Crickets."),
        (2.0, "DOG", "*(gasping)* How many steps?"),
        (5.0, "HONG", "Nine hundred and ninety-nine."),
        (9.0, "MEI", "Only nine hundred and ninety-eight to go!"),
        (13.0, "DOG", "*(flatly)* I hate this mountain."),
    ]),
    "ambush": ("The temple gate", [
        (0.4, "SFX", "Wind. Crickets. Feet on stone."),
        (1.0, "NARRATOR", "At the top of the stairs, the temple gate."),
        (3.4, "DOG", "*(puffing)* Finally. Nobody up here."),
        (6.4, "SFX", "Four whooshes. Four ninjas land."),
        (7.6, "WEASEL", "Halt! Madame Jin is not receiving visitors!"),
        (10.4, "SFX", "Staff strikes. Thwack, thwack!"),
        (12.6, "HONG", "We will leave a card."),
        (14.2, "MEI", "Firecracker launcher. Emergency!"),
        (15.8, "SFX", "Bang!"),
        (17.6, "WEASEL", "*(charging)* I'll get the turkey!"),
        (20.6, "SFX", "Whoosh. Thwack!"),
        (21.0, "DOG", "Crane kick!"),
        (23.0, "HONG", "Lesson one. Learned."),
        (25.8, "DOG", "Did everyone see that? Crane kick!"),
        (28.8, "MEI", "*(whisper)* We saw. The whole mountain saw."),
    ]),
    "temple": ("The temple", [
        (0.4, "SFX", "Wind. Hammering. Lanterns creaking."),
        (2.4, "NARRATOR", "The Temple of Madame Jin. Population: rude."),
        (6.4, "JIN", "When the moon rises over the festival, my mirror drinks every drop of its light."),
        (12.4, "JIN", "And the city goes dark."),
        (14.6, "WEASEL", "Last panel's in, Madame!"),
        (18.4, "JIN", "Then let the moon shine for me alone."),
        (25.4, "MEI", "*(whisper)* The control panel. If I reach it, I can turn the mirror back."),
        (29.4, "HONG", "*(whisper)* Then we make a distraction."),
    ]),
    "showdown": ("Showdown", [
        (0.3, "DOG", "Distraction time!"),
        (2.6, "HONG", "Weasels. Bow to the crane!"),
        (5.0, "SFX", "Kung-fu! Whoosh, thwack, thwack!"),
        (9.0, "DOG", "*(bowling into two weasels)* Strike!"),
        (12.2, "MEI", "I'm in! Hacking, hacking..."),
        (16.6, "JIN", "Enough!"),
        (19.0, "SFX", "A fan snaps open. Gears roar."),
        (21.0, "JIN", "The moon is mine! Catch me if you can, little birds!"),
        (26.0, "MEI", "She's got the remote! It's the fan!"),
        (28.4, "HONG", "Then we fly."),
    ]),
    "eclipse": ("The festival", [
        (0.4, "SFX", "Festival music, cheerful crowd."),
        (3.0, "SFX", "A deep hum. A beam of light."),
        (6.6, "RABBIT", "*(gasp)* The moon! It's gone out!"),
        (8.6, "SFX", "Lanterns going dark, one by one. Gasps."),
        (11.4, "NARRATOR", "For the first time in a thousand years, the Lantern Festival went dark."),
        (16.4, "RABBIT", "Who turned off the moon?"),
    ]),
    "kite": ("The dragon kite", [
        (0.3, "SFX", "Wind. Paper wings flapping. Gears."),
        (1.4, "JIN", "*(laughing)* Ha! Who can catch a dragon?"),
        (4.6, "HONG", "A crane can."),
        (8.6, "DOG", "*(dangling)* A turkey would rather not!"),
        (11.2, "SFX", "Thump. Dog lands on the deck."),
        (12.2, "DOG", "Evening, Madame."),
        (14.4, "MEI", "Tail grab!"),
        (16.4, "JIN", "My fan!"),
        (17.8, "MEI", "Mirror, turn around!"),
        (19.4, "SFX", "A beam of light shoots back to the moon. Fireworks erupt."),
        (22.6, "JIN", "No, no, nooo!"),
        (25.4, "HONG", "Got you, turkey."),
    ]),
    "moon": ("The moon returns", [
        (0.4, "SFX", "A soft chime. Distant cheering."),
        (1.6, "NARRATOR", "And the moon came back. A little brighter than before."),
        (7.0, "HONG", "You see? Patience."),
        (10.0, "MEI", "And gadgets."),
        (12.6, "DOG", "And dumplings. Lots of dumplings."),
        (16.2, "NARRATOR", "And far below, a pheasant was having a very wet night."),
    ]),
    "capture": ("The riverbank", [
        (0.4, "SFX", "Water lapping. Bubbles. Crickets."),
        (1.0, "NARRATOR", "Meanwhile, at the bottom of the river..."),
        (3.6, "JIN", "*(spluttering)* Nobody saw that. Nobody."),
        (7.0, "WEASEL", "Madame, I think a fish is in my trousers."),
        (10.6, "JIN", "Regroup! Tomorrow we steal a new moon..."),
        (13.0, "BAO", "Hungry?"),
        (14.4, "JIN", "*(small voice)* Grandma Bao."),
        (16.4, "SFX", "Whoosh. A giant steamer comes down. Boom."),
        (19.6, "DOG", "Grandma Bao! You got them!"),
        (22.0, "BAO", "Forty years of dumplings. Nothing escapes my steamer."),
        (26.2, "HONG", "Lesson four. Never upset the cook."),
        (28.4, "SFX", "Muffled banging from inside the steamer."),
    ]),
    "medals": ("The market, medals", [
        (0.4, "SFX", "Crowd cheering. Firecrackers."),
        (2.0, "BAO", "For saving the moon, the Order of the Jade Dumpling."),
        (7.4, "HONG", "An honour."),
        (12.8, "MEI", "Can I hack it? Kidding. Mostly."),
        (18.4, "DOG", "Just doing my job, ma'am."),
        (21.2, "JIN", "*(muttering)* I'd have got away with it, without that panda."),
        (24.6, "BAO", "You three? You get dishes."),
    ]),
    "stinger": ("Stinger", [
        (0.5, "BAO", "Fold, pinch, twist. Again."),
        (4.0, "JIN", "I am a criminal mastermind."),
        (7.4, "BAO", "Now you are a dumpling mastermind. Fold!"),
        (11.0, "WEASEL", "How many more, Grandma?"),
        (13.2, "BAO", "Ten thousand. The festival is hungry."),
    ]),
    "credits": ("Credits", [(0.3, "SFX", "The spy theme, full blast, with fireworks.")]),
}

SOUND = [   # (shot, seconds into shot, effect, volume 0-1, length in seconds or None)
    ("cold_open", 0.0, "wind", 0.3, 24), ("cold_open", 0.5, "gong", 0.6, None), ("cold_open", 12.4, "drill", 0.35, 5.5),
    ("cold_open", 18.0, "thud", 0.6, None), ("cold_open", 20.4, "cheer", 0.5, 3.0),
    ("title", 0.0, "gong", 0.7, None), ("title", 0.2, "sting", 0.6, None),
    ("great_wall", 0.0, "wind", 0.25, 26), ("great_wall", 0.0, "birds", 0.25, 26), ("great_wall", 0.4, "steps", 0.35, 6.5),
    ("great_wall", 13.0, "whoosh", 0.6, None), ("great_wall", 13.5, "whoosh", 0.6, None), ("great_wall", 14.0, "whoosh", 0.5, None),
    ("great_wall", 16.6, "boing", 0.4, None), ("great_wall", 17.2, "beeps", 0.35, None),
    ("dumpling", 0.3, "chime", 0.5, None), ("dumpling", 0.0, "sizzle", 0.2, 22), ("dumpling", 6.0, "sparkle", 0.4, 2.0),
    ("dumpling", 6.2, "beeps", 0.3, None), ("dumpling", 0.0, "hum", 0.08, 22),
    ("night_market", 0.0, "crowd", 0.3, 30), ("night_market", 0.0, "sizzle", 0.15, 30), ("night_market", 1.0, "firecrackers", 0.25, 3),
    ("night_market", 15.0, "steps", 0.4, 4), ("night_market", 19.6, "whoosh", 0.5, None), ("night_market", 21.0, "crash", 0.4, None),
    ("night_market", 20.0, "steps", 0.5, 10),
    ("bamboo", 0.0, "steps", 0.5, 24), ("bamboo", 0.0, "clack", 0.3, 24), ("bamboo", 8.0, "whoosh", 0.6, None),
    ("bamboo", 10.8, "thud", 0.5, None), ("bamboo", 13.6, "propeller", 0.25, 4), ("bamboo", 13.8, "beeps", 0.3, None),
    ("river", 0.0, "splash", 0.35, 26), ("river", 0.0, "drum", 0.6, 26), ("river", 0.0, "crickets", 0.2, 26),
    ("ascent", 0.0, "steps", 0.4, 16), ("ascent", 0.0, "crickets", 0.3, 16), ("ascent", 0.0, "wind", 0.15, 16),
    ("temple", 0.0, "wind", 0.25, 32), ("temple", 0.4, "clank", 0.4, 12), ("temple", 14.4, "clank", 0.5, 1.5),
    ("temple", 18.0, "gong", 0.35, None),
    ("showdown", 0.2, "gong", 0.5, None), ("showdown", 4.6, "whoosh", 0.6, None), ("showdown", 5.0, "hit", 0.7, None),
    ("showdown", 6.2, "hit", 0.7, None), ("showdown", 7.4, "hit", 0.7, None), ("showdown", 8.6, "whoosh", 0.5, None),
    ("showdown", 10.5, "hit", 0.7, None), ("showdown", 11.2, "hit", 0.7, None), ("showdown", 12.2, "beeps", 0.4, None),
    ("showdown", 14.0, "beeps", 0.4, None), ("showdown", 19.0, "snap", 0.6, None), ("showdown", 20.0, "drill", 0.5, 4),
    ("showdown", 23.0, "whoosh", 0.6, None), ("showdown", 24.0, "flap", 0.4, 8), ("showdown", 0.0, "wind", 0.2, 32),
    ("eclipse", 0.0, "crowd", 0.35, 8), ("eclipse", 3.0, "hum", 0.4, 4), ("eclipse", 6.6, "fall", 0.4, None),
    ("eclipse", 7.5, "crowd_panic", 0.35, 8.5),
    ("kite", 0.0, "wind", 0.45, 30), ("kite", 0.0, "flap", 0.3, 30), ("kite", 6.0, "propeller", 0.25, 12),
    ("kite", 11.2, "thud", 0.6, None), ("kite", 14.6, "whoosh", 0.5, None), ("kite", 16.4, "snap", 0.5, None),
    ("kite", 19.4, "hum", 0.4, 3), ("kite", 19.5, "fireworks", 0.8, 8), ("kite", 22.0, "boom", 0.6, None),
    ("kite", 22.6, "fall", 0.5, None), ("kite", 28.5, "splash", 0.5, 1.5),
    ("moon", 0.4, "chime", 0.5, None), ("moon", 0.0, "crowd", 0.15, 16), ("moon", 2.0, "sparkle", 0.3, 4), ("moon", 4.0, "cheer", 0.3, 4),
    ("medals", 0.0, "crowd", 0.3, 24), ("medals", 0.4, "cheer", 0.5, 3), ("medals", 0.8, "firecrackers", 0.4, 3),
    ("medals", 6.8, "chime", 0.5, None), ("medals", 12.3, "chime", 0.5, None), ("medals", 17.8, "chime", 0.5, None),
    ("medals", 20.0, "cheer", 0.7, 3),
    ("stinger", 0.0, "sizzle", 0.2, 18), ("stinger", 16.6, "gong", 0.4, None),
    ("credits", 0.0, "fireworks", 0.4, 30),
    ("training", 0.0, "wind", 0.25, 32), ("training", 0.0, "birds", 0.15, 32), ("training", 0.4, "gong", 0.25, None),
    ("training", 11.3, "thud", 0.6, None), ("training", 14.4, "propeller", 0.3, 7), ("training", 17.4, "whoosh", 0.4, 3),
    ("training", 24.4, "hit", 0.7, None), ("training", 24.5, "whoosh", 0.5, None), ("training", 29.4, "beeps", 0.35, None),
    ("workshop", 0.0, "hum", 0.12, 30), ("workshop", 0.3, "sparkle", 0.25, 2), ("workshop", 9.8, "rocket", 0.5, 0.6),
    ("workshop", 10.4, "firecrackers", 0.6, 1.5), ("workshop", 15.4, "propeller", 0.25, 2.5), ("workshop", 21.0, "door", 0.5, None),
    ("workshop", 21.2, "sizzle", 0.15, 8),
    ("rooftops", 0.0, "steps", 0.5, 32), ("rooftops", 0.0, "wind", 0.2, 32), ("rooftops", 12.2, "skid", 0.5, None),
    ("rooftops", 15.4, "flap", 0.5, 2.4), ("rooftops", 20.6, "firecrackers", 0.6, 2.2), ("rooftops", 26.8, "whoosh", 0.5, None),
    ("rooftops", 29.6, "crash", 0.4, None),
    ("ambush", 0.0, "wind", 0.2, 32), ("ambush", 0.0, "crickets", 0.2, 32), ("ambush", 0.0, "steps", 0.4, 6),
    ("ambush", 6.4, "whoosh", 0.5, None), ("ambush", 6.7, "whoosh", 0.5, None), ("ambush", 7.0, "whoosh", 0.5, None), ("ambush", 7.3, "whoosh", 0.5, None),
    ("ambush", 10.6, "hit", 0.7, None), ("ambush", 11.8, "hit", 0.7, None), ("ambush", 15.0, "rocket", 0.5, 0.8),
    ("ambush", 15.8, "boom", 0.5, None), ("ambush", 20.2, "whoosh", 0.6, None), ("ambush", 20.6, "hit", 0.8, None),
    ("capture", 0.0, "splash", 0.3, 12), ("capture", 0.0, "crickets", 0.25, 30), ("capture", 0.6, "splash", 0.5, 1.5),
    ("capture", 16.4, "whoosh", 0.6, None), ("capture", 17.2, "boom", 0.7, None), ("capture", 19.6, "steps", 0.4, 3),
    ("capture", 28.4, "bonk", 0.5, None), ("capture", 29.0, "bonk", 0.5, None),
    ("eclipse", 16.0, "crowd_panic", 0.25, 4), ("moon", 16.0, "splash", 0.3, 2), ("medals", 24.4, "crowd", 0.2, 3.6),
]
