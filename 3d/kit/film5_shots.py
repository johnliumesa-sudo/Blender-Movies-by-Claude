"""
SECRET AGENT TURKEY 5: THE PAELLA PROTOCOL - every shot, the new cast, the sets, VOICE and SOUND.
Built by film5.py; REQUIRES ice_kit.py and the files it needs.

Seville. El Buitre, a vulture art thief, plans to steal the Golden Paella Pan at the fiesta and fly off
by balloon. Dog teams up with Agent Ines (an Iberian lynx flamenco dancer) and Don Toro (a retired
matador bull turned informant). Tapas bar, fiesta, bull run, La Mancha windmills, balloon showdown.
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
GOLD = K.GOLD

BLACK = (0.02, 0.02, 0.025, 1)
FUR_LYNX = (0.80, 0.57, 0.34, 1)
LYNX_SPOT = (0.36, 0.22, 0.12, 1)
CREAM = (0.97, 0.92, 0.82, 1)
FLAMENCO = (0.82, 0.04, 0.08, 1)
BULL = (0.08, 0.05, 0.035, 1)
BULL_MUZZLE = (0.60, 0.46, 0.38, 1)
EMERALD = (0.03, 0.42, 0.32, 1)
PINK_SOCK = (0.98, 0.62, 0.72, 1)
IVORY = (0.95, 0.90, 0.76, 1)
GREY_HAIR = (0.82, 0.82, 0.80, 1)
VULTURE = (0.30, 0.21, 0.14, 1)
BALD = (0.88, 0.56, 0.54, 1)
RUFF = (0.94, 0.90, 0.80, 1)
PLUM = (0.34, 0.08, 0.32, 1)
CAPE_RED = (0.55, 0.02, 0.06, 1)
MAGPIE_SHEEN = (0.05, 0.25, 0.42, 1)
PAVING = (0.84, 0.72, 0.54, 1)
WHITEWASH = (0.96, 0.94, 0.88, 1)
ALBERO = (0.90, 0.64, 0.22, 1)
TERRACOTTA = (0.72, 0.33, 0.18, 1)
SHUTTER = (0.10, 0.38, 0.24, 1)
IRON = (0.06, 0.06, 0.07, 1)
ORANGE = (1.0, 0.52, 0.05, 1)
LEAF = (0.12, 0.40, 0.14, 1)
TILE_BLUE = (0.10, 0.25, 0.65, 1)
PLAIN = (0.84, 0.70, 0.40, 1)
SAFFRON = (1.0, 0.78, 0.15, 1)
WICKER = (0.62, 0.42, 0.20, 1)
WOOD = (0.40, 0.26, 0.14, 1)
STONE = (0.82, 0.78, 0.70, 1)
WATER = (0.25, 0.55, 0.80, 1)
GLASS = (0.70, 0.85, 0.95, 1)
MINT = (0.55, 0.85, 0.75, 1)
STEEL = K.STEEL


def band(a, b, v, soft=0.012):
    return smoothstep(a - soft, a + soft, v) * (1 - smoothstep(b - soft, b + soft, v))


def eyes(kit, x, y, z, size, iris, w):
    for side, _ in SIDES:
        kit.blob((x, y * side, z), (size * 0.6, size, size), PAPER, w)
        kit.blob((x + size * 0.45, y * side, z), (size * 0.3, size * 0.55, size * 0.6), iris, w)
        kit.blob((x + size * 0.6, y * side, z), (size * 0.15, size * 0.3, size * 0.32), INK, w)


def vring(kit, centre, r, thick, colour, w, n=12):
    """A small hoop standing in the YZ plane (facing +X): a monocle rim."""
    for i in range(n):
        a = 2 * PI * i / n
        kit.blob((centre[0], centre[1] + r * math.cos(a), centre[2] + r * math.sin(a)), (thick,) * 3, colour, w)


# ================================================================== cast ==
# -- Agent Ines, Iberian lynx, flamenco dancer --
def _ines_sculpt(blob, limb):
    blob((0, 0, 0.93), (0.16, 0.19, 0.14))
    blob((0.02, 0, 1.10), (0.15, 0.19, 0.15))
    blob((0.05, 0, 1.17), (0.11, 0.16, 0.08))
    blob((0, 0, 1.30), (0.13, 0.25, 0.09))
    limb((0, 0, 1.36), (0.02, 0, 1.47), 0.055, 0.05)
    blob((0.03, 0, 1.60), (0.14, 0.15, 0.13))                  # head
    blob((0.135, 0, 1.555), (0.07, 0.085, 0.055))              # muzzle
    for side, _ in SIDES:
        blob((0.0, 0.125 * side, 1.51), (0.06, 0.06, 0.09))     # the lynx's cheek ruff
        limb((-0.01, 0.075 * side, 1.69), (-0.03, 0.115 * side, 1.84), 0.05, 0.012)   # tall pointed ears
        limb((0, 0.20 * side, SZ), (0, 0.48 * side, SZ), 0.055, 0.05)
        limb((0, 0.48 * side, SZ), (0, 0.70 * side, SZ), 0.05, 0.042)
        blob((0, 0.76 * side, SZ), (0.05, 0.06, 0.045))
        y = 0.10 * side
        limb((0, y, 0.88), (0, y, 0.50), 0.075, 0.06)
        limb((0, y, 0.50), (0, y, 0.13), 0.06, 0.05)
        blob((0.07, y, 0.06), (0.13, 0.07, 0.05))


def _ines_paint(x, y, z):
    ay = abs(y)
    arm = smoothstep(0.23, 0.25, ay) * smoothstep(1.2, 1.24, z)
    spots = smoothstep(0.55, 0.8, abs(math.sin(37 * y + 11 * x) * math.sin(41 * z + 7 * x)))
    rgba = mix(FUR_LYNX, LYNX_SPOT, 0.85 * spots)
    rgba = mix(rgba, CREAM, smoothstep(0.10, 0.14, x) * smoothstep(1.46, 1.50, z) * (1 - smoothstep(1.62, 1.64, z)))
    rgba = mix(rgba, CREAM, band(1.42, 1.58, z) * smoothstep(0.08, 0.10, ay) * (1 - arm) * (1 - smoothstep(0.06, 0.1, x)))
    dress = band(0.78, 1.31, z) * (1 - arm)
    dots = smoothstep(0.86, 0.95, math.sin(48 * y + 1.0) * math.sin(48 * z))
    rgba = mix(rgba, FLAMENCO, dress)
    rgba = mix(rgba, PAPER, dress * dots)
    rgba = mix(rgba, INK, smoothstep(1.79, 1.82, z))                         # black ear tips
    return mix(rgba, (0.10, 0.04, 0.03, 1), 1 - smoothstep(0.11, 0.13, z))    # black heels


def _ines_props(kit):
    head, jaw, hips, chest = {"Head": 1.0}, {"Jaw": 1.0}, {"Hips": 1.0}, {"Chest": 1.0}
    kit.blob((0.205, 0, 1.57), (0.025, 0.035, 0.022), (0.30, 0.12, 0.12, 1), head)        # nose
    kit.blob((0.14, 0, 1.512), (0.055, 0.06, 0.02), CREAM, jaw)
    eyes(kit, 0.13, 0.06, 1.625, 0.032, (0.45, 0.78, 0.20, 1), head)                       # green eyes
    for side, n in SIDES:
        kit.blob((0.15, 0.065 * side, 1.665), (0.012, 0.045, 0.01), INK, head, rotation=(10 * side, 0, 0))   # arched brows
        for dz in (-0.012, 0.012):
            kit.limb((0.18, 0.05 * side, 1.55 + dz), (0.21, 0.17 * side, 1.56 + 2 * dz), 0.004, 0.002, PAPER, head)   # whiskers
        kit.limb((-0.03, 0.115 * side, 1.83), (-0.04, 0.125 * side, 1.95), 0.014, 0.003, INK, head)   # ear tufts
        kit.blob((0.0, 0.29 * side, SZ + 0.01), (0.08, 0.07, 0.08), FLAMENCO, {"UpperArm_" + n: 1.0})  # puff sleeves
        kit.blob((0.0, 0.43 * side, SZ), (0.06, 0.03, 0.07), PAPER, {"UpperArm_" + n: 1.0})
        kit.blob((0.03, 0.80 * side, SZ - 0.01), (0.045, 0.018, 0.05), (0.32, 0.14, 0.06, 1), {"Hand_" + n: 1.0})  # castanets
        kit.limb((0.0, 0.79 * side, SZ + 0.04), (-0.02, 0.79 * side, SZ + 0.12), 0.008, 0.012, FLAMENCO, {"Hand_" + n: 1.0})
        kit.blob((0.0, 0.15 * side, 1.49), (0.015, 0.015, 0.02), GOLD, head)                 # earrings
        kit.blob((0.03, 0.17 * side, 1.29), (0.08, 0.09, 0.035), FLAMENCO, chest)            # off-shoulder frill
    kit.blob((0.165, 0, 1.522), (0.008, 0.035, 0.006), (0.4, 0.08, 0.1, 1), head)           # smile
    # the skirt: a red bell with two big polka-dotted flounces
    kit.blob((0, 0, 0.88), (0.20, 0.22, 0.13), FLAMENCO, hips)
    kit.blob((0, 0, 0.62), (0.30, 0.30, 0.36), FLAMENCO, hips)
    kit.blob((0, 0, 0.45), (0.39, 0.39, 0.16), FLAMENCO, hips)
    kit.blob((0, 0, 0.25), (0.48, 0.48, 0.16), FLAMENCO, hips)
    for z, r in ((0.27, 0.48), (0.47, 0.39)):
        ring(kit, (0, 0, z - 0.02), r * 0.99, r * 0.99, 0.018, INK, hips, 24)
    for z, r, k in ((0.62, 0.31, 9), (0.80, 0.24, 7), (0.30, 0.46, 13), (0.48, 0.37, 11)):
        for i in range(k):
            a = 2 * PI * (i + 0.5 * (k % 2)) / k
            kit.blob((r * math.cos(a), r * math.sin(a), z), (0.03, 0.03, 0.03), PAPER, hips)
    kit.blob((-0.11, 0, 1.76), (0.02, 0.14, 0.10), (0.18, 0.08, 0.04, 1), head)             # peineta comb
    kit.blob((-0.03, 0.12, 1.71), (0.045, 0.045, 0.045), (0.92, 0.05, 0.12, 1), head)       # rose
    kit.blob((-0.05, 0.15, 1.69), (0.03, 0.02, 0.012), LEAF, head)


def make_ines():
    ines = build_person("Ines", _ines_sculpt, _ines_paint, _ines_props, jaw=(0.13, 0, 1.53))
    ines.scale = (0.96,) * 3
    return ines


# -- Don Toro, retired matador bull, informant --
def _toro_sculpt(blob, limb):
    blob((0, 0, 0.92), (0.25, 0.29, 0.19))
    blob((0.07, 0, 1.10), (0.31, 0.32, 0.26))                  # proud belly
    blob((0, 0, 1.29), (0.25, 0.40, 0.17))                     # huge shoulders
    blob((-0.12, 0, 1.40), (0.16, 0.24, 0.12))                 # the hump
    limb((0.02, 0, 1.36), (0.06, 0, 1.50), 0.14, 0.12)
    blob((0.08, 0, 1.60), (0.16, 0.17, 0.14))
    blob((0.24, 0, 1.54), (0.11, 0.14, 0.09))                  # broad muzzle
    for side, _ in SIDES:
        blob((0.04, 0.17 * side, 1.63), (0.04, 0.07, 0.03))     # ears out sideways
        limb((0, 0.24 * side, SZ), (0, 0.48 * side, SZ), 0.10, 0.09)
        limb((0, 0.48 * side, SZ), (0, 0.70 * side, SZ), 0.09, 0.075)
        blob((0, 0.77 * side, SZ), (0.07, 0.075, 0.065))
        y = 0.12 * side
        limb((0, y, 0.88), (0, y, 0.50), 0.11, 0.09)
        limb((0, y, 0.50), (0, y, 0.13), 0.08, 0.065)
        blob((0.06, y, 0.06), (0.14, 0.09, 0.06))


def _toro_paint(x, y, z):
    ay = abs(y)
    arm = smoothstep(0.27, 0.29, ay) * smoothstep(1.2, 1.24, z)
    rgba = BULL
    jacket = band(1.06, 1.45, z) * (1 - smoothstep(0.05 + 0.08 * (z - 1.05), 0.07 + 0.08 * (z - 1.05), ay) * smoothstep(0.08, 0.12, x)) * (1 - arm)
    jacket = max(jacket, arm * (1 - smoothstep(0.67, 0.69, ay)))
    rgba = mix(rgba, EMERALD, jacket)
    sparkle = smoothstep(0.7, 0.9, abs(math.sin(60 * y) * math.sin(60 * z + 20 * x)))
    gold = jacket * max(smoothstep(1.34, 1.38, z) * (1 - arm), band(0.62, 0.67, ay) * arm, smoothstep(SZ + 0.05, SZ + 0.07, z) * arm,
                        sparkle * 0.9 * (1 - arm) * smoothstep(0.0, 0.1, x), band(0.07, 0.11, ay) * smoothstep(0.10, 0.14, x))
    rgba = mix(rgba, GOLD, gold)
    shirt = smoothstep(0.08, 0.12, x) * (1 - smoothstep(0.05 + 0.08 * (z - 1.05), 0.07 + 0.08 * (z - 1.05), ay)) * band(1.06, 1.40, z) * (1 - arm)
    rgba = mix(rgba, PAPER, shirt)
    rgba = mix(rgba, FLAMENCO, band(0.98, 1.06, z) * (1 - arm))                    # sash
    legs = 1 - smoothstep(0.98, 1.0, z)
    rgba = mix(rgba, EMERALD, legs * smoothstep(0.45, 0.47, z))                    # breeches
    rgba = mix(rgba, GOLD, legs * smoothstep(0.45, 0.47, z) * band(0.20, 0.24, ay))
    rgba = mix(rgba, PINK_SOCK, legs * band(0.13, 0.46, z))                        # pink stockings
    rgba = mix(rgba, BULL_MUZZLE, smoothstep(0.24, 0.28, x) * smoothstep(1.46, 1.48, z))
    return mix(rgba, BLACK, 1 - smoothstep(0.12, 0.14, z))


def _toro_props(kit):
    head, jaw, chest = {"Head": 1.0}, {"Jaw": 1.0}, {"Chest": 1.0}
    eyes(kit, 0.20, 0.08, 1.645, 0.03, (0.35, 0.18, 0.08, 1), head)
    kit.blob((0.25, 0, 1.495), (0.09, 0.11, 0.03), BULL_MUZZLE, jaw)
    ring(kit, (0.35, 0, 1.49), 0.035, 0.05, 0.008, GOLD, head, 12)                       # nose ring
    for side, _ in SIDES:
        kit.blob((0.345, 0.045 * side, 1.545), (0.012, 0.02, 0.02), INK, head)            # nostrils
        kit.blob((0.22, 0.085 * side, 1.69), (0.03, 0.055, 0.02), GREY_HAIR, head, rotation=(-15 * side, 0, 0))   # bushy grey brows
        kit.limb((0.03, 0.12 * side, 1.70), (0.06, 0.40 * side, 1.73), 0.055, 0.035, IVORY, head)   # wide horns
        kit.limb((0.06, 0.40 * side, 1.73), (0.16, 0.47 * side, 1.86), 0.035, 0.008, IVORY, head)
        kit.blob((-0.03, 0.14 * side, 1.79), (0.09, 0.08, 0.07), BLACK, head)              # montera lobes
        kit.blob((-0.03, 0.20 * side, 1.78), (0.03, 0.03, 0.03), BLACK, head)
        for k in range(4):
            kit.blob((0.18, 0.13 * side, 1.12 + 0.07 * k), (0.012, 0.015, 0.015), GOLD, chest)   # sequins
    kit.blob((-0.03, 0, 1.79), (0.12, 0.11, 0.08), BLACK, head)                            # montera crown
    kit.blob((-0.03, 0, 1.75), (0.13, 0.25, 0.02), BLACK, head)
    kit.blob((0.30, 0, 1.36), (0.02, 0.06, 0.02), BLACK, chest)                           # little tie
    kit.blob((0.06, 0, 1.53), (0.03, 0.12, 0.02), GREY_HAIR, jaw)                          # grey goatee
    kit.blob((0.30, 0, 1.46), (0.04, 0.05, 0.04), GREY_HAIR, jaw)


def make_toro():
    toro = build_person("Toro", _toro_sculpt, _toro_paint, _toro_props, jaw=(0.20, 0, 1.50))
    toro.scale = (1.12,) * 3
    return toro


def toro_cape(toro):
    """The red muleta, folded over his right hand."""
    kit = tm.Parts()
    hand = {"Hand_R": 1.0}
    kit.blob((0.18, -0.80, SZ - 0.28), (0.30, 0.03, 0.34), FLAMENCO, hand)
    kit.limb((0.0, -0.78, SZ), (0.42, -0.80, SZ - 0.02), 0.015, 0.015, WOOD, hand)
    return kit.to_object("Muleta", toro, fs.paint_material())


# -- El Buitre, griffon vulture, art thief --
def _buitre_sculpt(blob, limb):
    blob((-0.02, 0, 0.92), (0.22, 0.26, 0.18))
    blob((0.02, 0, 1.12), (0.25, 0.27, 0.24))
    blob((-0.05, 0, 1.30), (0.20, 0.30, 0.13))
    limb((0.02, 0, 1.38), (0.13, 0, 1.58), 0.045, 0.035)         # long bare neck, craned forward
    blob((0.16, 0, 1.65), (0.14, 0.105, 0.12))                 # small bald head
    for side, _ in SIDES:
        limb((0, 0.22 * side, SZ), (0, 0.48 * side, SZ), 0.09, 0.08)
        limb((0, 0.48 * side, SZ), (0, 0.70 * side, SZ), 0.08, 0.06)
        blob((0, 0.80 * side, SZ), (0.06, 0.13, 0.025))
        for dx in (-0.05, 0.0, 0.05):
            limb((dx * 0.5, 0.82 * side, SZ), (dx, 0.96 * side, SZ - 0.02), 0.03, 0.012)
        y = 0.11 * side
        limb((0, y, 0.88), (0, y, 0.50), 0.07, 0.05)
        limb((0, y, 0.50), (0, y, 0.13), 0.04, 0.035)
        for dy in (-0.045, 0.0, 0.045):
            limb((0.0, y, 0.06), (0.15, y + 1.6 * dy, 0.04), 0.035, 0.015)


def _buitre_paint(x, y, z):
    ay = abs(y)
    arm = smoothstep(0.27, 0.29, ay) * smoothstep(1.2, 1.24, z)
    rgba = VULTURE
    vest = smoothstep(0.08, 0.14, x) * band(0.85, 1.30, z) * (1 - arm)
    rgba = mix(rgba, PLUM, vest)
    rgba = mix(rgba, RUFF, band(1.30, 1.44, z) * (1 - arm))
    rgba = mix(rgba, (0.12, 0.08, 0.06, 1), arm * smoothstep(0.75, 0.80, ay))      # dark flight feathers
    rgba = mix(rgba, BALD, smoothstep(1.44, 1.47, z) * (1 - arm))
    return mix(rgba, (0.55, 0.55, 0.58, 1), 1 - smoothstep(0.52, 0.55, z))       # grey legs


def _buitre_props(kit):
    head, jaw, chest = {"Head": 1.0}, {"Jaw": 1.0}, {"Chest": 1.0}
    kit.limb((0.25, 0, 1.66), (0.38, 0, 1.63), 0.05, 0.022, (0.35, 0.35, 0.38, 1), head)   # hooked grey beak
    kit.limb((0.38, 0, 1.63), (0.40, 0, 1.56), 0.022, 0.006, (0.2, 0.2, 0.22, 1), head)
    kit.blob((0.25, 0, 1.68), (0.035, 0.045, 0.03), (0.75, 0.70, 0.55, 1), head)            # cere
    kit.limb((0.24, 0, 1.61), (0.35, 0, 1.60), 0.03, 0.01, (0.3, 0.3, 0.33, 1), jaw)
    eyes(kit, 0.23, 0.06, 1.69, 0.03, (0.95, 0.55, 0.1, 1), head)
    for side, _ in SIDES:
        kit.blob((0.245, 0.06 * side, 1.725), (0.03, 0.045, 0.012), (0.30, 0.10, 0.12, 1), head, rotation=(20 * side, 0, 0))  # scowl
    vring(kit, (0.26, -0.06, 1.69), 0.036, 0.006, GOLD, head)                            # monocle
    kit.blob((0.257, -0.06, 1.69), (0.004, 0.034, 0.034), GLASS, head)
    kit.limb((0.24, -0.085, 1.665), (0.17, -0.11, 1.52), 0.004, 0.004, GOLD, head)       # monocle chain
    kit.blob((-0.10, 0, 1.44), (0.05, 0.22, 0.13), BLACK, chest)                          # high cape collar
    for z in (0.95, 1.07, 1.19):
        kit.blob((0.265, 0, z), (0.015, 0.02, 0.02), GOLD, {"Spine": 1.0})                 # waistcoat buttons
    kit.blob((-0.25, 0, 1.02), (0.05, 0.30, 0.44), BLACK, chest)                          # the cape
    kit.blob((-0.22, 0, 1.02), (0.03, 0.27, 0.40), CAPE_RED, chest)


def make_buitre():
    b = build_person("Buitre", _buitre_sculpt, _buitre_paint, _buitre_props, jaw=(0.22, 0, 1.62))
    b.scale = (1.05,) * 3
    return b


# -- Las Urracas: magpie henchmen in burglar stripes --
MAG_SHOULDER = 1.05


def _magpie_sculpt(blob, limb):
    blob((0, 0, 0.88), (0.24, 0.22, 0.24))
    blob((0.04, 0, 1.06), (0.22, 0.21, 0.20))
    limb((0.02, 0, 1.20), (0.05, 0, 1.36), 0.09, 0.08)
    blob((0.06, 0, 1.44), (0.15, 0.13, 0.14))
    limb((-0.18, 0, 0.92), (-0.72, 0, 0.55), 0.07, 0.03)        # long tail
    for side, _ in SIDES:
        blob((0, 0.30 * side, MAG_SHOULDER), (0.08, 0.16, 0.03))
        blob((0, 0.52 * side, MAG_SHOULDER), (0.06, 0.12, 0.025))
        y = 0.09 * side
        limb((0, y, 0.68), (0, y, 0.12), 0.035, 0.03)
        for dy in (-0.04, 0.0, 0.04):
            limb((0.0, y, 0.05), (0.13, y + 1.5 * dy, 0.04), 0.025, 0.012)


def _magpie_paint(x, y, z):
    ay = abs(y)
    wing = smoothstep(0.22, 0.24, ay) * band(0.98, 1.12, z)
    rgba = BLACK
    torso = band(0.70, 1.20, z) * (1 - wing) * smoothstep(-0.15, -0.1, x)
    stripes = smoothstep(-0.2, 0.2, math.sin(z * 55))
    rgba = mix(rgba, mix(PAPER, BLACK, stripes), torso)
    rgba = mix(rgba, PAPER, wing * smoothstep(0.28, 0.32, ay) * (1 - smoothstep(0.5, 0.54, ay)))    # white shoulder patch
    rgba = mix(rgba, MAGPIE_SHEEN, wing * smoothstep(0.52, 0.56, ay))
    rgba = mix(rgba, MAGPIE_SHEEN, (1 - smoothstep(-0.3, -0.24, x)) * band(0.5, 1.0, z) * 0.9)          # blue-green tail
    return rgba


def _magpie_props(kit):
    head, jaw = {"Head": 1.0}, {"Jaw": 1.0}
    kit.limb((0.18, 0, 1.45), (0.33, 0, 1.43), 0.04, 0.012, INK, head)
    kit.limb((0.17, 0, 1.41), (0.29, 0, 1.40), 0.025, 0.008, INK, jaw)
    eyes(kit, 0.155, 0.06, 1.48, 0.03, (0.3, 0.2, 0.1, 1), head)
    kit.blob((0.16, 0, 1.48), (0.035, 0.13, 0.04), (0.06, 0.06, 0.07, 1), head)          # burglar mask...
    for side, _ in SIDES:
        kit.blob((0.185, 0.06 * side, 1.48), (0.012, 0.03, 0.022), PAPER, head)          # ...with eye holes
        kit.blob((0.195, 0.06 * side, 1.48), (0.008, 0.015, 0.015), INK, head)
    kit.blob((0.03, 0, 1.55), (0.14, 0.13, 0.07), (0.70, 0.08, 0.10, 1), head)           # red beanie
    kit.blob((0.03, 0, 1.63), (0.035, 0.035, 0.035), PAPER, head)


def make_magpies(count):
    first = build_person("Magpie", _magpie_sculpt, _magpie_paint, _magpie_props, jaw=(0.17, 0, 1.42), shoulder=MAG_SHOULDER)
    flock = [first] + [fs.clone(first) for _ in range(count - 1)]
    for i, bird in enumerate(flock):
        bird.name = f"Magpie{i + 1}"
        bird.scale = ((0.62, 0.58, 0.66, 0.60)[i % 4],) * 3
    return flock


def make_dog(scarf=True):
    """Dog in his fedora; for Spain, a red fiesta neckerchief."""
    dog = f2.make_dog()
    if scarf:
        kit = tm.Parts()
        neck = {"Neck1": 1.0}
        kit.blob((0.37, 0, 1.11), (0.13, 0.14, 0.05), FLAMENCO, neck, rotation=(0, -35, 0))
        kit.blob((0.42, 0, 1.02), (0.05, 0.07, 0.07), FLAMENCO, neck)
        kit.to_object("DogPanuelo", dog, fs.paint_material())
    return dog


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


def flying(at, heading, flap=2.6, extra=None):
    """A person-rig bird (El Buitre) in flight: wings beat, legs trail."""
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


def dance(start=0.0, end=999.0, spin_at=(), base=-HALF):
    """Flamenco: arms curved overhead, castanets clicking, hips swaying, a stamp, the odd spin."""
    def act(pose, t):
        k = pulse(t, start, end, 0.4)
        if k <= 0:
            return pose
        sway = math.sin(2.2 * t)
        arm(pose, "R", fwd=0.25 * k, out=(1.0 + 0.75 + 0.15 * sway) * k, bend=0.9 * k)
        arm(pose, "L", fwd=0.25 * k, out=(1.0 + 0.55 - 0.15 * sway) * k, bend=0.9 * k)
        add_turn(pose, "Hips", roll=0.10 * sway * k)
        add_turn(pose, "Chest", yaw=0.25 * sway * k, roll=-0.08 * sway * k)
        add_turn(pose, "Head", pitch=-0.12 * k, yaw=-0.2 * sway * k)
        stamp = max(0.0, math.sin(4.4 * t)) ** 6
        pose["Thigh_R"] = (0.5 * stamp * k, 0, 0)
        pose["Shin_R"] = (-0.7 * stamp * k, 0, 0)
        if spin_at:
            pose["heading"] = base + sum(2 * PI * ramp(t, s, s + 0.9) for s in spin_at)
        return pose
    return act


def aim(a, b):
    return math.atan2(b[1] - a[1], b[0] - a[0])


def clear(name, path, solids, start, end, radius=0.3):
    K.check_clear(name, path, solids, start, end, radius)


def sun_light(strength=1.0):
    return fs.add_lighting((0.50, 0.70, 0.98, 1), 0.8 * strength, (0.4, 0.3, -0.75), 3.2, (1.0, 0.93, 0.80))


def night_light():
    return fs.add_lighting((0.04, 0.06, 0.18, 1), 0.9, (0.5, 0.35, -0.6), 1.0, (0.62, 0.72, 1.0))


def text(body, at, size, colour=INK, rot=(HALF, 0, 0), glow=False):
    mat = fs.glow_material("T_" + body[:8], colour, 2.0) if glow else fs.flat_material("T_" + body[:8], colour)
    return fs.add_text(body, at, size, mat, rotation=rot)


def held(who, hand, at, colour, size=(0.05, 0.05, 0.05)):
    kit = tm.Parts()
    kit.blob(at, size, colour, {hand: 1.0})
    return kit.to_object("Held", who, fs.paint_material())


def medal(who, at, bone):
    kit = tm.Parts()
    w = {bone: 1.0}
    kit.blob(at, (0.02, 0.05, 0.05), GOLD, w)
    for side in (-1, 1):
        kit.limb((at[0], 0.04 * side, at[2] + 0.04), (at[0] - 0.02, 0, at[2] + 0.16), 0.01, 0.01, (RED, YELLOW)[side > 0], w)
    return kit.to_object("Medal", who, fs.paint_material())


# ================================================================== props ==
def make_pan():
    """The Golden Paella Pan: a gold disc of saffron rice, prawns, mussels, peas and lemon. Origin at its base."""
    s = fs.Set()
    s.stick((0, 0, 0), (0, 0, 0.14), 0.95, 1.0, GOLD, 24)
    s.stick((0, 0, 0.13), (0, 0, 0.15), 0.9, 0.9, SAFFRON, 24)
    for side in (-1, 1):
        s.stick((0, 0.95 * side, 0.1), (0, 1.22 * side, 0.14), 0.07, 0.07, GOLD)
    rng = random.Random(8)
    for i in range(10):
        a = 2 * PI * i / 10
        s.ball((0.55 * math.cos(a), 0.55 * math.sin(a), 0.18), (0.12, 0.05, 0.05), (1.0, 0.45, 0.30, 1), (0, 0, math.degrees(a)))
    for i in range(7):
        a = 2 * PI * i / 7 + 0.3
        s.ball((0.25 * math.cos(a), 0.25 * math.sin(a), 0.17), (0.09, 0.05, 0.03), (0.08, 0.08, 0.12, 1), (0, 0, math.degrees(a)))
    for _ in range(30):
        a, r = rng.uniform(0, 2 * PI), rng.uniform(0.1, 0.85)
        s.ball((r * math.cos(a), r * math.sin(a), 0.16), (0.03, 0.03, 0.025), (0.3, 0.7, 0.2, 1))
    for a in (0.5, 2.6, 4.4):
        s.ball((0.75 * math.cos(a), 0.75 * math.sin(a), 0.18), (0.10, 0.05, 0.04), (1.0, 0.95, 0.3, 1), (0, 0, math.degrees(a)))
    return s.build("GoldenPan")


def make_bull(seed=0):
    """A fiesta bull, black with a red rosette: a rigid prop that gallops by bounding. Faces +X."""
    s = fs.Set()
    s.ball((0, 0, 1.0), (0.85, 0.42, 0.45), BULL)
    s.ball((0.45, 0, 1.15), (0.45, 0.45, 0.45), BULL)               # shoulders
    s.ball((0.95, 0, 1.10), (0.24, 0.20, 0.22), BULL)               # head
    s.ball((1.15, 0, 1.02), (0.14, 0.16, 0.12), BULL_MUZZLE)
    for side in (-1, 1):
        s.stick((0.95, 0.12 * side, 1.25), (1.0, 0.38 * side, 1.32), 0.05, 0.03, IVORY)
        s.stick((1.0, 0.38 * side, 1.32), (1.15, 0.42 * side, 1.48), 0.03, 0.008, IVORY)
        s.ball((1.13, 0.12 * side, 1.16), (0.03, 0.03, 0.03), PAPER)
        for x in (-0.55, 0.45):
            s.stick((x, 0.22 * side, 0.85), (x + 0.08, 0.22 * side, 0.08), 0.09, 0.06, BULL)
            s.ball((x + 0.1, 0.22 * side, 0.05), (0.09, 0.07, 0.05), BLACK)
    s.stick((-0.8, 0, 1.2), (-1.0, 0, 0.6), 0.03, 0.02, BULL)
    s.ball((0.45, -0.38, 1.4), (0.05, 0.08, 0.08), FLAMENCO)
    return s.build(f"Bull{seed}")


def bull_run(shot, bull, path, phase=0.0):
    """Gallop: a bound up and a rock fore-and-aft every half second, along a Path."""
    def at(t):
        p = path.at(t)
        return p + V((0, 0, 0.25 * abs(math.sin(6.0 * t + phase)) * min(1.0, path.speed(t) / 2)))
    K.mover(shot, bull, at, lambda t: path.heading(t), pitch=lambda t: 0.12 * math.sin(6.0 * t + phase) * min(1.0, path.speed(t) / 2))


def make_balloon():
    """El Buitre's balloon: red and black with a gold band, wicker basket. Origin on the basket floor."""
    env = fs.Set()
    env.ball((0, 0, 6.2), (3.0, 3.0, 3.4), CAPE_RED)
    env.ball((0, 0, 6.4), (3.03, 3.03, 0.6), BLACK)
    env.ball((0, 0, 6.4), (3.06, 3.06, 0.25), GOLD)
    env.stick((0, 0, 3.4), (0, 0, 2.2), 2.2, 0.7, CAPE_RED, 16)
    envelope = env.build("Envelope")
    s = fs.Set()
    s.box((0, 0, 0.45), (1.4, 1.4, 0.9), WICKER)
    s.box((0, 0, 0.92), (1.5, 1.5, 0.08), (0.45, 0.30, 0.14, 1))
    for x in (-0.65, 0.65):
        for y in (-0.65, 0.65):
            s.stick((x, y, 0.9), (x * 1.6, y * 1.6, 3.0), 0.02, 0.02, (0.3, 0.2, 0.1, 1))
    s.box((0, 0, 2.1), (0.4, 0.4, 0.35), STEEL)                        # burner
    basket = s.build("Basket")
    envelope.parent = basket
    return basket, envelope


def make_scooter():
    """A mint-green scooter with a sidecar. Faces +X; origin on the road under the scooter."""
    s = fs.Set()
    s.ball((-0.35, 0, 0.55), (0.45, 0.30, 0.28), MINT)
    s.box((0.1, 0, 0.25), (0.8, 0.34, 0.08), MINT)
    s.box((0.52, 0, 0.62), (0.08, 0.40, 0.75), MINT, taper=(1.0, 0.7))
    s.stick((0.55, -0.3, 1.05), (0.55, 0.3, 1.05), 0.025, 0.025, STEEL)
    s.ball((0.62, 0, 0.95), (0.06, 0.10, 0.10), PAPER)
    s.box((-0.35, 0, 0.86), (0.7, 0.26, 0.08), (0.3, 0.18, 0.1, 1))
    for x in (-0.45, 0.6):
        s.stick((x, -0.05, 0.18), (x, 0.05, 0.18), 0.18, 0.18, BLACK)
    s.ball((0.0, -0.95, 0.48), (0.65, 0.36, 0.28), MINT)
    s.box((0.0, -0.95, 0.70), (0.7, 0.45, 0.06), (0.3, 0.18, 0.1, 1))
    s.stick((0.0, -1.32, 0.18), (0.0, -1.22, 0.18), 0.17, 0.17, BLACK)
    s.stick((0.0, -0.3, 0.4), (0.0, -0.7, 0.4), 0.03, 0.03, STEEL)
    return s.build("Scooter")


SCOOTER_SEATS = {"driver": (-0.15, 0.0, 0.55), "pillion": (-0.62, 0.0, 0.62), "sidecar": (0.0, -0.95, 0.30)}


def make_sails(r=4.5):
    """Four lattice windmill sails in the YZ plane, turning about X."""
    s = fs.Set()
    s.stick((-0.3, 0, 0), (0.3, 0, 0), 0.25, 0.25, WOOD)
    for k in range(4):
        a = HALF * k + 0.4
        c, sn = math.cos(a), math.sin(a)
        s.stick((0.2, 0, 0), (0.2, r * c, r * sn), 0.07, 0.05, WOOD)
        for j in range(1, 6):
            d = r * j / 6
            px, py = d * c, d * sn
            s.box((0.22, px - 0.35 * sn, py + 0.35 * c), (0.04, 0.08, 0.08), WOOD)
            s.stick((0.22, px, py), (0.22, px - 0.75 * sn, py + 0.75 * c), 0.02, 0.02, WOOD)
        s.box((0.25, (0.55 * r) * c - 0.38 * sn, (0.55 * r) * sn + 0.38 * c), (0.02, 0.7, 0.7), (0.9, 0.88, 0.8, 1), a)
    return s.build("Sails")


def add_windmill(s, x, y, h=6.0, r=1.5):
    s.stick((x, y, 0), (x, y, h), r, r * 0.82, WHITEWASH, 16)
    s.stick((x, y, h), (x, y, h + 1.6), r * 0.92, 0.08, BLACK, 16)
    s.box((x, y - r * 0.95, 0.8), (0.7, 0.2, 1.6), (0.25, 0.30, 0.55, 1))
    for z in (2.6, 4.2):
        s.box((x + 0.3, y - r * 0.9, z), (0.4, 0.2, 0.5), (0.25, 0.30, 0.55, 1))
    s.stick((x, y, h + 0.2), (x - r - 1.2, y, 0.4), 0.06, 0.06, WOOD)          # tail pole


def windmill_sails(shot, x, y, h=6.0, r=1.5, face=-HALF, size=4.5, rate=0.5):
    sails = make_sails(size)
    hub = V((x, y, h + 0.5)) + V((math.cos(face), math.sin(face), 0)) * (r * 0.9 + 0.3)
    K.mover(shot, sails, hub, face, spin=lambda t: rate * t)
    return sails


# ================================================================== sets ==
def house(s, c, size, colour, face, floors=2, seed=0):
    """A Seville house: a coloured block, terracotta roof, shuttered windows and iron balconies on the face
    pointing along `face` (one of "+x", "-x", "+y", "-y")."""
    x, y = c
    sx, sy, h = size
    s.box((x, y, h / 2), (sx, sy, h), colour)
    s.box((x, y, h + 0.4), (sx + 0.5, sy + 0.5, 0.8), TERRACOTTA, taper=(0.85, 0.85))
    axis, sign = face[1], (1 if face[0] == "+" else -1)
    span = sy if axis == "x" else sx
    n = max(1, int(span / 3.0))
    rng = random.Random(seed)
    for f in range(floors):
        z = 1.6 + 3.0 * f
        for i in range(n):
            u = -span / 2 + span * (i + 0.5) / n
            if axis == "x":
                fx = x + sign * (sx / 2 + 0.02)
                if f == 0 and i == n // 2:
                    s.box((fx, y + u, 1.2), (0.1, 1.3, 2.4), WOOD)
                    continue
                s.box((fx, y + u, z), (0.1, 1.0, 1.5), (0.18, 0.15, 0.14, 1))
                for d in (-0.8, 0.8):
                    s.box((fx + sign * 0.02, y + u + d, z), (0.08, 0.45, 1.5), SHUTTER)
                if f:
                    s.box((fx + sign * 0.35, y + u, z - 0.8), (0.7, 1.5, 0.1), STONE)
                    s.box((fx + sign * 0.68, y + u, z - 0.45), (0.04, 1.5, 0.7), IRON)
                    if rng.random() < 0.6:
                        s.ball((fx + sign * 0.45, y + u + 0.5, z - 0.6), (0.18, 0.18, 0.18), (0.85, 0.1, 0.3, 1))
            else:
                fy = y + sign * (sy / 2 + 0.02)
                if f == 0 and i == n // 2:
                    s.box((x + u, fy, 1.2), (1.3, 0.1, 2.4), WOOD)
                    continue
                s.box((x + u, fy, z), (1.0, 0.1, 1.5), (0.18, 0.15, 0.14, 1))
                for d in (-0.8, 0.8):
                    s.box((x + u + d, fy + sign * 0.02, z), (0.45, 0.08, 1.5), SHUTTER)
                if f:
                    s.box((x + u, fy + sign * 0.35, z - 0.8), (1.5, 0.7, 0.1), STONE)
                    s.box((x + u, fy + sign * 0.68, z - 0.45), (1.5, 0.04, 0.7), IRON)
                    if rng.random() < 0.6:
                        s.ball((x + u + 0.5, fy + sign * 0.45, z - 0.6), (0.18, 0.18, 0.18), (0.85, 0.1, 0.3, 1))


def orange_tree(s, x, y, h=3.2, seed=0):
    s.stick((x, y, 0), (x, y, h * 0.55), 0.14, 0.10, WOOD)
    s.ball((x, y, h * 0.75), (h * 0.38, h * 0.38, h * 0.32), LEAF)
    rng = random.Random(seed)
    for _ in range(9):
        a, e = rng.uniform(0, 2 * PI), rng.uniform(-0.3, 0.8)
        s.ball((x + h * 0.36 * math.cos(a) * math.cos(e), y + h * 0.36 * math.sin(a) * math.cos(e), h * 0.75 + h * 0.3 * math.sin(e)),
               (0.1, 0.1, 0.1), ORANGE)


def bunting(s, y, x0=-16, x1=16, z=7.0, sag=1.3):
    n = int((x1 - x0) / 0.9)
    prev = None
    for i in range(n + 1):
        u = i / n
        x = x0 + (x1 - x0) * u
        zz = z - sag * (1 - (2 * u - 1) ** 2)
        p = (x, y, zz)
        if prev:
            s.stick(prev, p, 0.015, 0.015, INK)
        prev = p
        if 0 < i < n:
            s.ball((x, y, zz - 0.28), (0.24, 0.02, 0.26), (FLAMENCO, YELLOW, PAPER, (0.1, 0.5, 0.25, 1))[i % 4])


TOWER = V((12.0, 30.0, 0.0))
TOWER_TOP = 29.0
STAGE_Z = 1.2
PAN_AT = V((0, 12.6, STAGE_Z + 1.05))
FOUNTAIN = V((0, -8, 0))
GATE = V((-16.0, 2.0, 0))


def plaza_set(night=False, stage=True):
    """The Plaza of Seville: paving, painted houses, orange trees, a fountain, a tall bell tower,
    bunting, and the fiesta stage with the Golden Pan on its pedestal."""
    s = fs.Set()
    fs.add_ground(s, PAVING)
    colours = [WHITEWASH, ALBERO, (0.92, 0.80, 0.70, 1), (0.95, 0.88, 0.60, 1), WHITEWASH]
    for i, y in enumerate(range(-22, 23, 9)):
        if abs(y - GATE.y) < 3:
            continue
        house(s, (-19.5, y), (7, 8.6, 6.6), colours[i % 5], "+x", seed=i)
        house(s, (19.5, y), (7, 8.6, 6.6), colours[(i + 2) % 5], "-x", seed=i + 9)
    house(s, (-19.5, GATE.y), (7, 4.0, 6.6), ALBERO, "+x", floors=1, seed=40)
    for i, x in enumerate(range(-14, 6, 7)):
        house(s, (x, 27.5), (6.8, 7, 9.6), colours[(i + 1) % 5], "-y", floors=3, seed=20 + i)
    tx, ty = TOWER.x, TOWER.y
    s.box((tx, ty, TOWER_TOP / 2 - 1.5), (5, 5, TOWER_TOP - 3), ALBERO)          # the bell tower
    for z in range(4, int(TOWER_TOP) - 4, 5):
        for side in (-1, 1):
            s.box((tx + 0.6 * side, ty - 2.52, z), (0.5, 0.1, 1.6), (0.25, 0.15, 0.1, 1))
    s.box((tx, ty, TOWER_TOP - 1.5), (4.6, 4.6, 3.0), WHITEWASH)
    for k in (-1, 1):
        s.box((tx + 1.1 * k, ty - 2.32, TOWER_TOP - 1.6), (0.8, 0.1, 2.0), (0.12, 0.10, 0.1, 1))
    s.box((tx, ty, TOWER_TOP - 0.1), (5.2, 5.2, 0.2), STONE)
    for k in (-1, 1):
        s.box((tx + 2.5 * k, ty, TOWER_TOP + 0.35), (0.2, 5.2, 0.7), STONE)
        s.box((tx, ty + 2.5 * k, TOWER_TOP + 0.35), (5.2, 0.2, 0.7), STONE)
    s.stick((tx + 1.8, ty + 1.8, TOWER_TOP), (tx + 1.8, ty + 1.8, TOWER_TOP + 4.5), 0.08, 0.05, IRON)
    s.ball((tx + 1.8, ty + 1.8, TOWER_TOP + 4.6), (0.25, 0.25, 0.25), GOLD)
    s.box((-30, 45, 6), (30, 6, 12), (0.88, 0.84, 0.74, 1))                      # rooftops beyond
    s.box((30, 45, 5), (30, 6, 10), (0.94, 0.86, 0.62, 1))
    fx, fy = FOUNTAIN.x, FOUNTAIN.y
    s.stick((fx, fy, 0), (fx, fy, 0.7), 2.8, 2.8, STONE, 24)
    s.stick((fx, fy, 0.68), (fx, fy, 0.72), 2.55, 2.55, WATER, 24)
    s.stick((fx, fy, 0), (fx, fy, 1.9), 0.3, 0.22, STONE)
    s.stick((fx, fy, 1.9), (fx, fy, 2.2), 1.0, 1.1, STONE, 16)
    s.stick((fx, fy, 2.2), (fx, fy, 2.9), 0.12, 0.08, STONE)
    for i, (x, y) in enumerate(((-11, -14), (11, -14), (-11, -2), (11, -2), (-11, 10), (11, 10))):
        orange_tree(s, x, y, seed=i)
    solids = [(-23, -16, -26, 26), (16, 23, -26, 26), (-18, 18, 24, 31), (fx - 2.9, fx + 2.9, fy - 2.9, fy + 2.9)]
    if stage:
        s.box((0, 12.5, STAGE_Z / 2), (9, 5, STAGE_Z), (0.55, 0.12, 0.10, 1))
        s.box((0, 9.8, 0.3), (3, 0.6, 0.6), (0.55, 0.12, 0.10, 1))
        s.box((0, 15.1, STAGE_Z + 2.0), (9, 0.2, 4.0), FLAMENCO)
        for k in range(-4, 5):
            s.box((k, 15.0, STAGE_Z + 2.0), (0.35, 0.1, 4.0), YELLOW)
        s.stick((0, 12.6, STAGE_Z), (0, 12.6, STAGE_Z + 0.9), 0.45, 0.35, STONE)        # the pedestal
        s.stick((0, 12.6, STAGE_Z + 0.9), (0, 12.6, STAGE_Z + 1.05), 0.6, 0.6, STONE)
        solids.append((-4.5, 4.5, 10, 15))
    for y in (-4, 4, 17):
        bunting(s, y)
    s.build("Plaza")
    if stage:
        text("FIESTA DEL ORO", (0, 14.95, STAGE_Z + 3.2), 0.6, PAPER)
    if night:
        night_light()
        for x, y in ((-6, 9), (6, 9), (-12, -8), (12, -8)):
            s2 = fs.Set()
            s2.stick((x, y, 0), (x, y, 4.0), 0.08, 0.06, IRON)
            s2.build("Lamppost")
            f1.add_lamp((x, y, 4.2), 300, (1.0, 0.75, 0.45))
        f1.add_lamp((0, 9.5, 6.0), 500, (1.0, 0.9, 0.7))
    else:
        sun_light()
    return solids


def gate_leaves(shot, burst=None):
    """The bull-pen gate in the plaza's west wall: two wooden leaves that burst open at `burst`."""
    leaves = []
    for k, sign in ((0, 1), (1, -1)):
        s = fs.Set()
        s.box((0.08, -0.85 * sign, 1.4), (0.14, 1.7, 2.8), (0.45, 0.22, 0.10, 1))
        for z in (0.6, 2.2):
            s.box((0.16, -0.85 * sign, z), (0.04, 1.6, 0.14), IRON)
        leaf = s.build(f"Gate{k}")
        hinge = GATE + V((0, 1.7 * sign, 0))
        swing = (lambda t, sign=sign: sign * 1.9 * ramp(t, burst, burst + 0.4)) if burst is not None else 0.0
        K.mover(shot, leaf, hinge, swing)
        leaves.append(leaf)
    return leaves


def tapas_set():
    """Bar La Paellera: tiled walls, a long bar, hanging hams, barrel tables, a little flamenco stage."""
    s = fs.Set()
    s.box((0, 2.5, -0.05), (14, 12, 0.1), TERRACOTTA)
    for (x, y, sx, sy) in ((0, 8.1, 14, 0.2), (-7.1, 2.5, 0.2, 12)):
        s.box((x, y, 2.0), (sx, sy, 4.0), WHITEWASH)
        s.box((x + (0.05 if sx < 1 else 0), y - (0.05 if sy < 1 else 0), 0.6), (sx + 0.02, sy + 0.02, 1.2), TILE_BLUE)
    s.box((7.1, 5.3, 2.0), (0.2, 5.6, 4.0), WHITEWASH)                          # right wall with a door gap y 1.0..2.5
    s.box((7.1, -1.0, 2.0), (0.2, 4.0, 4.0), WHITEWASH)
    s.box((7.1, 1.75, 3.3), (0.2, 1.5, 1.4), WHITEWASH)
    s.box((0, 2.5, 4.05), (14.4, 12, 0.1), (0.85, 0.80, 0.70, 1))
    for x in (-5, -2, 1, 4):
        s.box((x, 2.5, 3.85), (0.25, 12, 0.3), WOOD)                          # beams
    s.box((-1.5, 5.0, 0.55), (6.0, 0.9, 1.1), WOOD)                           # the bar
    s.box((-1.5, 5.0, 1.13), (6.2, 1.05, 0.06), (0.25, 0.14, 0.07, 1))
    s.box((-1.5, 4.53, 0.55), (6.0, 0.02, 1.0), TILE_BLUE)
    s.box((-1.5, 7.8, 1.8), (6.0, 0.5, 0.06), WOOD)                           # shelves
    s.box((-1.5, 7.8, 2.5), (6.0, 0.5, 0.06), WOOD)
    for i in range(14):
        x = -4.2 + 0.4 * i
        for z in (1.83, 2.53):
            s.stick((x, 7.8, z), (x, 7.8, z + 0.35), 0.06, 0.03, ((0.1, 0.4, 0.15, 1), (0.5, 0.05, 0.1, 1), (0.8, 0.7, 0.3, 1))[(i + int(z)) % 3])
    for i in range(5):
        x = -4.0 + 1.25 * i
        s.stick((x, 5.6, 3.8), (x, 5.6, 3.2), 0.01, 0.01, INK)
        s.ball((x, 5.6, 2.9), (0.16, 0.16, 0.34), (0.55, 0.22, 0.12, 1))          # hams
    for x in (-3.4, -1.5, 0.4):
        s.stick((x, 3.9, 0), (x, 3.9, 0.7), 0.04, 0.04, IRON)                    # stools
        s.stick((x, 3.9, 0.68), (x, 3.9, 0.75), 0.25, 0.25, (0.45, 0.10, 0.08, 1))
    for x, y in ((-4.5, 0.0), (-1.0, -0.6)):
        s.stick((x, y, 0), (x, y, 1.0), 0.42, 0.42, WOOD, 16)                    # barrel tables
        for z in (0.2, 0.8):
            s.stick((x, y, z), (x, y, z + 0.06), 0.44, 0.44, IRON, 16)
    s.box((4.6, 5.8, 0.2), (3.2, 3.0, 0.4), WOOD)                             # stage
    s.box((4.6, 7.95, 2.0), (3.2, 0.1, 3.6), FLAMENCO)
    s.box((-7.0, 2.0, 2.2), (0.05, 1.4, 1.2), (0.15, 0.2, 0.45, 1))           # window
    s.build("Tapas")
    text("BAR LA PAELLERA", (-1.5, 7.95, 3.3), 0.32, FLAMENCO)
    fs.add_lighting((0.5, 0.45, 0.4, 1), 0.4, (0.3, 0.6, -0.7), 0.8)
    f1.add_lamp((-1.5, 3.0, 3.6), 220, (1.0, 0.82, 0.6))
    f1.add_lamp((4.6, 4.5, 3.6), 200, (1.0, 0.75, 0.5))
    f1.add_lamp((-4.5, 0.5, 3.6), 120, (1.0, 0.82, 0.6))
    return [(-4.6, 1.6, 4.5, 5.6), (3.0, 6.2, 4.3, 7.3), (-4.95, -4.05, -0.45, 0.45), (-1.45, -0.55, -1.05, -0.15)]


def street_set(night=False):
    """A narrow old-town street along X: houses both sides, bunting overhead, cobbles. night=True: lamplit."""
    s = fs.Set()
    fs.add_ground(s, PAVING)
    s.box((0, 0, 0.01), (220, 6.4, 0.02), (0.70, 0.62, 0.52, 1))
    colours = [WHITEWASH, ALBERO, (0.92, 0.80, 0.70, 1), (0.95, 0.88, 0.60, 1)]
    for i, x in enumerate(range(-80, 90, 8)):
        house(s, (x, 7.5), (7.8, 8, 7.0 + (i % 3)), colours[i % 4], "-y", seed=i)
        house(s, (x + 4, -7.5), (7.8, 8, 6.6 + ((i + 1) % 3)), colours[(i + 2) % 4], "+y", seed=i + 50)
    for x in range(-60, 80, 14):
        n = 9
        for k in range(n + 1):
            y = -3.4 + 6.8 * k / n
            zz = 6.0 - 0.9 * (1 - (2 * k / n - 1) ** 2)
            if 0 < k < n:
                s.ball((x, y, zz - 0.28), (0.02, 0.22, 0.26), (FLAMENCO, YELLOW)[k % 2])
        s.stick((x, -3.4, 6.0), (x, 3.4, 6.0), 0.015, 0.015, INK)
    s.build("Street")
    if night:
        night_light()
        for x in range(-40, 50, 12):
            s2 = fs.Set()
            s2.stick((x, 3.3, 3.2), (x, 2.7, 3.2), 0.05, 0.05, IRON)
            s2.ball((x, 2.7, 3.0), (0.18, 0.18, 0.25), (1.0, 0.85, 0.5, 1))
            s2.build("StreetLamp")
            f1.add_lamp((x, 2.5, 2.9), 160, (1.0, 0.72, 0.42))
    else:
        sun_light()
    return [(-90, 90, 3.5, 12), (-90, 90, -12, -3.5)]


def mancha_set(hideout=False):
    """La Mancha: a golden plain, a dirt road along X, white windmills on the ridge. With hideout=True,
    El Buitre's big windmill at (0, 22) with hay bales in front."""
    s = fs.Set()
    fs.add_ground(s, PLAIN)
    s.box((0, 0, 0.01), (400, 5, 0.02), (0.70, 0.56, 0.36, 1))
    rng = random.Random(11)
    for _ in range(90):
        x, y = rng.uniform(-150, 150), rng.choice((-1, 1)) * rng.uniform(8, 80)
        if hideout and abs(x) < 20 and -5 < y < 40:
            continue
        s.ball((x, y, 0.4), (rng.uniform(0.6, 1.4),) * 2 + (0.6,), (0.35, 0.45, 0.20, 1))      # scrub and olive bushes
    s.ball((0, 220, -40), (300, 60, 60), (0.70, 0.60, 0.40, 1))                     # far hills
    mills = [(-30, 30), (-18, 34), (18, 34), (30, 30), (42, 26)] if hideout else [(-20, 26), (-8, 30), (6, 31), (20, 28), (34, 24)]
    for x, y in mills:
        add_windmill(s, x, y)
    solids = [(x - 1.6, x + 1.6, y - 1.6, y + 1.6) for x, y in mills]
    if hideout:
        add_windmill(s, 0, 22, h=9.0, r=2.5)
        s.box((0, 22 - 2.45, 1.4), (1.6, 0.4, 2.8), (0.12, 0.08, 0.06, 1))
        for x in (-3.2, 0.0, 3.2):
            s.box((x, 9.5, 0.55), (2.2, 1.1, 1.1), (0.88, 0.74, 0.36, 1))           # hay bales
            for dx in (-0.5, 0.5):
                s.box((x + dx, 9.5, 0.55), (0.04, 1.12, 1.12), (0.6, 0.45, 0.2, 1))
        for x, y in ((-4, 17), (-2.6, 17.8), (3.2, 16.8)):
            s.box((x, y, 0.4), (0.8, 0.8, 0.8), WOOD)                                 # loot crates
        s.box((0, 17.5, 0.5), (1.4, 1.0, 1.0), WOOD)                                # El Buitre's crate
        s.stick((7.0, 18.0, 0), (7.0, 18.0, 1.2), 0.06, 0.06, WOOD)                 # tether post
        solids += [(-2.6, 2.6, 19.4, 24.6), (-4.4, 4.4, 8.9, 10.1), (-0.8, 0.8, 16.9, 18.1)]
    s.build("Mancha")
    sun_light()
    return solids


# ================================================================ shots ==
BUITRE_LAND = V((2.6, 10.6, STAGE_Z))


def shot_cold_open(shot):
    """Seville by night. The Golden Pan under a spotlight. El Buitre glides in and lands on the stage."""
    plaza_set(night=True)
    pan = make_pan()
    pan.location = PAN_AT
    b = make_buitre()

    def b_at(t):
        k = ramp(t, 3.0, 9.0)
        return V((-30, -10, 20)).lerp(BUITRE_LAND, k) + V((0, 0, 6 * math.sin(PI * k) * (1 - k)))

    fly = flying(b_at, lambda t: aim(b_at(t - 0.1), b_at(t + 0.1)))

    def b_act(pose, t):
        if t < 9.0:
            return fly(pose, t)
        pose["at"] = BUITRE_LAND
        pose["heading"] = aim(BUITRE_LAND, PAN_AT) + 0.2 * math.sin(0.5 * t)
        rub = pulse(t, 13.5, 18.0, 0.4)
        arm(pose, "R", fwd=0.9 * rub, out=0.2, bend=1.6 * rub + 0.4 * rub * math.sin(12 * t))
        arm(pose, "L", fwd=0.9 * rub, out=0.2, bend=1.6 * rub - 0.4 * rub * math.sin(12 * t))
        add_turn(pose, "Neck", pitch=0.25 * pulse(t, 10.0, 13.0, 0.4))
        snap = pulse(t, 20.8, 23.0, 0.2)
        if snap:
            pose["heading"] = aim(BUITRE_LAND, (-1.0, 9.5)) * snap + pose["heading"] * (1 - snap)
        return pose

    shot.actor(b, K.person(at=BUITRE_LAND, extra=b_act, talk=talk("cold_open", "BUITRE")))
    mags = make_magpies(3)
    for i, m in enumerate(mags):
        spot = V((-2.4 + 1.0 * i, 9.6, 0))
        shot.actor(m, K.person(at=spot, heading=HALF - 0.3 + 0.3 * i, talk=talk("cold_open", "MAGPIE") if i == 1 else (),
                               extra=lambda pose, t, spot=spot, i=i: pose.update(at=spot + V((0, 0, -1.3 + 1.3 * ramp(t, 18.0 + 0.3 * i, 18.6 + 0.3 * i)
                                                                                                - 1.3 * ramp(t, 22.0, 22.6)))) or pose))
    shot.camera(lambda t: V((-14 + 6 * ramp(t, 0, 9), -26 + 6 * ramp(t, 0, 9), 6 - 2 * ramp(t, 0, 9))),
                lambda t: V((4, 14, 8)).lerp(V((0, 11, 2.5)), ramp(t, 0, 9)), lens=28)
    shot.cut(9.0, 13.0, (5.5, 6.5, 2.6), BUITRE_LAND + V((0, 0, 1.6)), lens=40)
    shot.cut(13.0, 18.0, (-1.6, 13.9, 3.3), BUITRE_LAND + V((0, 0, 1.5)), lens=32)
    shot.cut(18.0, 24.0, (1.0, 4.5, 2.2), (0.5, 10.0, 1.6), lens=32)
    shot.label("EL BUITRE", BUITRE_LAND + V((0, 0, 2.3)), 9.5, 13.0, character=True)


def shot_title(shot):
    plaza_set()
    pan = make_pan()
    pan.location = PAN_AT
    shot.camera(lambda t: V((0, -30 + 4 * ramp(t, 0, 6), 4.0)), (0, 20, 8.0), lens=30)
    shot.caption("SECRET AGENT TURKEY 5", 0.4, 6, y=0.30, size=0.105, colour=YELLOW, keep=True)
    shot.caption("THE PAELLA", 1.0, 6, y=0.08, size=0.2, colour=RED, keep=True)
    shot.caption("PROTOCOL", 1.6, 6, y=-0.14, size=0.22, colour=PAPER, keep=True)
    shot.caption(f"a film by {f1.DIRECTOR}", 2.6, 6, y=-0.4, x=-0.45, size=0.055, colour=PAPER, keep=True)


STAGE_INES = V((4.6, 5.8, 0.4))
BAR_TORO = V((-1.5, 6.0, 0))
STOOL_DOG = V((-1.5, 3.9, 0.75))


def tapas_cast(shot, dog_path=None):
    solids = tapas_set()
    K.add_door(shot, V((7.1, 1.0, 0)), 1.5, 2.6, HALF, 1.6, [(0.3, 4.0)] if dog_path else [], colour=WOOD)
    ines, toro, dog = make_ines(), make_toro(), make_dog()
    return solids, ines, toro, dog


def toro_bar(pose, t, polish=(0, 99)):
    """Behind the bar, polishing a glass."""
    k = pulse(t, polish[0], polish[1], 0.4)
    arm(pose, "R", fwd=0.9 * k, out=0.2, bend=1.4 * k + 0.25 * k * math.sin(9 * t))
    arm(pose, "L", fwd=0.9 * k, out=0.2, bend=1.4 * k)
    return pose


def shot_tapas(shot):
    """Dog walks into the bar. Ines dances on the little stage; Don Toro polishes glasses."""
    dog_path = Path([(0, 8.0, 1.75, 0), (1.0, 8.0, 1.75, 0), (3.5, 4.0, 1.9, 0), (6.0, 0.2, 3.0, 0), (6.6, STOOL_DOG.x, STOOL_DOG.y, STOOL_DOG.z), (40, STOOL_DOG.x, STOOL_DOG.y, STOOL_DOG.z)])
    solids, ines, toro, dog = tapas_cast(shot, dog_path)
    shot.actor(dog, K.turkey_actor(dog_path, seed=0.2, talk=talk("tapas", "DOG"),
                                   extra=lambda pose, t: pose.update(heading=dog_path.heading(t) if t < 6.4 else (HALF if t < 14.5 else 0.2)) or pose,
                                   look=lambda t: (0.5 * pulse(t, 14.5, 26, 0.5), 0)))
    glass = held(toro, "Hand_R", (0.05, -0.80, SZ + 0.08), GLASS, (0.05, 0.05, 0.08))
    shot.actor(toro, K.person(at=BAR_TORO, heading=-HALF, talk=talk("tapas", "TORO"), extra=lambda pose, t: toro_bar(pose, t, (0, 20.5))))

    def ines_act(pose, t):
        pose = dance(0.0, 14.5, spin_at=(4.0, 10.0))(pose, t)
        if t > 14.5:
            pose["heading"] = -HALF - 0.7 * ramp(t, 14.5, 15.5)
            arm(pose, "R", fwd=0.3, out=0.4, bend=1.6)                # hand on hip
            arm(pose, "L", fwd=0.5 * pulse(t, 15.0, 17.0, 0.2), out=1.6 * pulse(t, 15.0, 17.0, 0.2), bend=0.9)
        return pose

    shot.actor(ines, K.person(at=STAGE_INES, heading=-HALF, extra=ines_act, talk=talk("tapas", "INES")))
    clear("tapas Dog", dog_path, solids, 0, 6.0)
    shot.camera(lambda t: V((3.0 - 1.5 * ramp(t, 2, 8), -4.5, 2.2)), (0.5, 4.5, 1.2), lens=26)
    shot.cut(6.0, 11.0, (-1.3, 1.5, 1.6), BAR_TORO + V((0, 0, 1.8)), lens=38)
    shot.cut(11.0, 15.0, (1.0, 1.8, 1.4), STOOL_DOG + V((0, 0, 0.9)), lens=42)
    shot.cut(15.0, 22.0, (2.6, 2.4, 1.5), STAGE_INES + V((0, 0, 1.5)), lens=40)
    shot.cut(22.0, 26.0, (-1.0, 1.2, 1.6), BAR_TORO + V((0, 0, 1.9)), lens=40)
    shot.label("AGENT INES", STAGE_INES + V((0, 0, 2.0)), 18.0, 21.8, character=True)
    shot.label("DON TORO", BAR_TORO + V((0, 0, 2.3)), 22.3, 25.8, character=True)


def shot_briefing(shot):
    """At the bar. Don Toro leans in and whispers: El Buitre, the Golden Pan, tomorrow at noon."""
    solids, ines, toro, dog = tapas_cast(shot)
    shot.actor(dog, K.turkey_actor(at=STOOL_DOG, heading=HALF, seed=0.2, talk=talk("briefing", "DOG"),
                                   look=lambda t: (0.6 * pulse(t, 4, 8.5, 0.4), 0)))

    def toro_act(pose, t):
        add_turn(pose, "Spine", pitch=0.35 * pulse(t, 0.0, 12.5, 0.6))
        k = pulse(t, 8.4, 12.0, 0.3)
        arm(pose, "R", fwd=0.8 * k, out=0.3 * k, bend=0.5 * k)
        return pose

    shot.actor(toro, K.person(at=BAR_TORO, heading=-HALF, talk=talk("briefing", "TORO"), extra=toro_act))
    shot.actor(ines, K.person(at=V((-0.4, 4.0, 0)), heading=HALF + 0.4, talk=talk("briefing", "INES"),
                              extra=lambda pose, t: arm(pose, "R", fwd=0.3, out=0.4, bend=1.6) or
                              arm(pose, "L", fwd=0.4 * pulse(t, 15.8, 18, 0.2), out=1.7 * pulse(t, 15.8, 18, 0.2), bend=0.9) or pose))
    shot.camera(lambda t: V((-1.0 + 0.6 * math.sin(0.15 * t), 0.4, 1.9)), (-1.0, 5.0, 1.6), lens=30)
    shot.cut(4.0, 8.4, (1.8, 4.8, 1.6), V((-0.4, 4.0, 1.4)), lens=40)
    shot.cut(8.4, 13.0, (-1.6, 3.4, 1.9), BAR_TORO + V((0, 0, 1.9)), lens=36)
    shot.cut(13.0, 16.0, (-0.2, 2.6, 1.3), STOOL_DOG + V((0, 0, 0.9)), lens=42)


def crowd(rows=3, per=8, y0=6.0, seed=1):
    people = f2.make_citizens(rows * per)
    rng = random.Random(seed)
    spots = []
    for i, p in enumerate(people):
        r, c = divmod(i, per)
        x = -7.0 + 14.0 * c / (per - 1) + rng.uniform(-0.3, 0.3) + (0.9 if r % 2 else 0)
        y = y0 - 1.6 * r + rng.uniform(-0.2, 0.2)
        spots.append((p, V((x, y, 0))))
    return spots


STAGE_DANCE = V((-2.2, 11.2, STAGE_Z))
DOG_FIESTA = V((-8.6, 3.0, 0))
TORO_GATE = V((-13.6, 5.2, 0))


def fiesta_cast(shot, burst=None):
    solids = plaza_set()
    people = crowd()
    gate_leaves(shot, burst)
    pan = make_pan()
    ines, toro, dog = make_ines(), make_toro(), make_dog()
    return solids, people, pan, ines, toro, dog


def shot_fiesta(shot):
    """Noon, the fiesta. Ines dances on stage beside the Pan, Dog in the crowd, Toro by the bull gate."""
    solids, people, pan, ines, toro, dog = fiesta_cast(shot)
    pan.location = PAN_AT
    for i, (p, spot) in enumerate(people):
        shot.actor(p, K.person(at=spot, heading=HALF + 0.1 * math.sin(i),
                               extra=lambda pose, t, i=i: arm(pose, "R", fwd=0.3, out=1.3 + 0.3 * math.sin(6 * t + i), bend=1.0) or
                               arm(pose, "L", fwd=0.3, out=1.3 + 0.3 * math.sin(6 * t + i + 0.4), bend=1.0) or pose))
    shot.actor(ines, K.person(at=STAGE_DANCE, heading=-HALF, extra=dance(0, 99, spin_at=(3.0, 12.5, 18.0)), talk=talk("fiesta", "INES")))
    shot.actor(dog, K.turkey_actor(at=DOG_FIESTA, heading=HALF - 0.3, seed=0.3, talk=talk("fiesta", "DOG"),
                                   look=lambda t: (0.7 * math.sin(0.5 * t), 0.2)))
    toro_cape(toro)
    shot.actor(toro, K.person(at=TORO_GATE, heading=-0.3, talk=talk("fiesta", "TORO"),
                              look=lambda t: 0.6 * pulse(t, 14, 19, 0.5) - 0.9 * pulse(t, 22.8, 28, 0.3),
                              extra=lambda pose, t: arm(pose, "R", fwd=0.2, out=0.15) or pose))
    shot.camera(lambda t: V((3.0 * math.sin(0.1 * t), -16 + 3 * ramp(t, 0, 6), 4.5)), (0, 10, 2.2), lens=28)
    shot.cut(5.5, 9.5, (-6.8, 0.2, 1.4), DOG_FIESTA + V((0, 0, 1.1)), lens=38)
    shot.cut(9.5, 13.5, (0.5, 6.8, 2.4), STAGE_DANCE + V((0, 0, 1.4)), lens=36)
    shot.cut(13.5, 19.0, (-10.2, 1.4, 1.8), TORO_GATE + V((0, 0, 1.6)), lens=36)
    shot.cut(22.6, 28.0, (-9.0, 6.5, 1.8), GATE + V((0, 0, 1.4)), lens=32)


def shot_heist(shot):
    """The magpies open the gate; bulls stampede across the plaza; El Buitre swoops and takes the Pan."""
    burst = 1.5
    solids, people, pan, ines, toro, dog = fiesta_cast(shot, burst)
    grab = 9.0

    def b_at(t):
        if t < grab:
            k = ramp(t, 4.0, grab)
            return V((-20, 30, 22)).lerp(PAN_AT + V((-0.3, -0.4, 0.2)), k) + V((0, 0, 3 * math.sin(PI * k)))
        k = t - grab
        return PAN_AT + V((-0.3, -0.4, 0.2)) + V((-1.8 * k, 3.6 * k, 0.9 * k + 0.25 * k * k))

    b = make_buitre()
    shot.actor(b, K.person(at=(0, 0, 0), talk=talk("heist", "BUITRE"),
                           extra=flying(b_at, lambda t: aim(b_at(t - 0.1), b_at(t + 0.1)),
                                        extra=lambda pose, t: (arm(pose, "R", fwd=1.2, out=0.6, bend=0.4) or arm(pose, "L", fwd=1.2, out=0.6, bend=0.4) or pose)
                                        if grab - 0.3 < t < grab + 2.5 else pose)))
    K.mover(shot, pan, lambda t: PAN_AT if t < grab else b_at(t) + V((0.35, 0, -0.45)))
    for i, (p, spot) in enumerate(people):
        away = V((spot.x * 0.6 + (8 if spot.x > 0 else -2), -14 - 2 * (i % 4), 0))
        path = Path([(0, spot.x, spot.y, 0), (2.4 + 0.05 * i, spot.x, spot.y, 0), (7.0 + 0.05 * i, away.x, away.y, 0), (40, away.x, away.y, 0)])
        shot.actor(p, K.person(path, heading=HALF, extra=lambda pose, t, i=i: (arm(pose, "R", fwd=0.3, out=1.9, bend=0.3) or
                                                                              arm(pose, "L", fwd=0.3, out=1.9, bend=0.3) or pose) if 2.0 < t < 8.0 else pose))
    bulls = [make_bull(i) for i in range(5)]
    for i, bull in enumerate(bulls):
        path = Path([(0, GATE.x - 4, GATE.y + 0.8 * (i - 2), 0), (burst + 0.2 * i, GATE.x - 1, GATE.y + 0.8 * (i - 2), 0),
                     (burst + 3.0 + 0.2 * i, -6 + 1.5 * i, -1 - 0.8 * i, 0), (burst + 7.0 + 0.2 * i, 10 + 1.2 * i, -10 - 1.0 * i, 0),
                     (burst + 13 + 0.2 * i, 30, -20 - 1.0 * i, 0), (60, 30, -20, 0)])
        bull_run(shot, bull, path, phase=1.3 * i)
    mags = make_magpies(3)
    for i, m in enumerate(mags):
        spot = GATE + V((1.0 + 0.8 * i, -3.2 - 0.7 * i, 0))
        shot.actor(m, K.person(Path([(0, spot.x, spot.y, 0), (1.2, spot.x, spot.y, 0), (3.0, spot.x + 1, spot.y - 6, 0), (40, spot.x + 1, spot.y - 6, 0)]),
                               talk=talk("heist", "MAGPIE") if i == 0 else ()))
    shot.actor(ines, K.person(Path([(0, *STAGE_DANCE.xyz), (10.5, *STAGE_DANCE.xyz), (12.0, 0.4, 12.0, STAGE_Z), (40, 0.4, 12.0, STAGE_Z)]),
                              talk=talk("heist", "INES"),
                              extra=lambda pose, t: (pose.update(lift=0.9 * pulse(t, 12.0, 13.0, 0.3), heading=HALF + 0.5) or
                                                     arm(pose, "R", fwd=0.4, out=2.0, bend=0.2) or pose) if t > 12.0 else dance(0, 3.0)(pose, t)))
    shot.actor(dog, K.turkey_actor(at=DOG_FIESTA, heading=HALF - 0.3, seed=0.3, startle=2.2, talk=talk("heist", "DOG"),
                                   look=lambda t: (0.8 * ramp(t, 9.5, 12) - 0.4 * pulse(t, 2.0, 5.0, 0.3), 0.6 * ramp(t, 9.5, 13))))
    toro_cape(toro)
    t_path = Path([(0, *TORO_GATE.xyz), (2.0, *TORO_GATE.xyz), (3.5, -11.0, 7.5, 0), (40, -11.0, 7.5, 0)])
    shot.actor(toro, K.person(t_path, talk=talk("heist", "TORO"),
                              extra=lambda pose, t: pose.update(heading=t_path.heading(t) if 2.0 < t < 3.5 else (-0.6 if t < 2.0 else -0.9)) or
                              arm(pose, "R", fwd=0.5, out=0.3, bend=0.3) or pose))
    shot.camera(lambda t: V((-4.0, -14.0, 3.0)), lambda t: V((-10, 2, 1.5)).lerp(V((0, 4, 2)), ramp(t, 2, 6)), lens=26)
    shot.cut(6.5, 11.5, (5.0, 6.0, 2.6), lambda t: b_at(min(t, 11.0)) + V((0, 0, 0.6)), lens=30)
    shot.cut(11.5, 16.0, (2.5, 5.0, 2.2), lambda t: V((0.4, 12.0, 2.6)).lerp(b_at(t), 0.4), lens=26)
    shot.cut(16.0, 20.5, lambda t: b_at(t) + V((8, -10, -2)), lambda t: b_at(t), lens=35)
    shot.cut(20.5, 28.0, (-8.0, -2.0, 1.4), lambda t: DOG_FIESTA + V((0, 0, 1.2)), lens=32)


def shot_bull_run(shot):
    """The old town. Dog, Ines and Toro run down the street with the bulls behind. Toro turns, raises his cape:
    the bulls skid to a halt and bow to the old champion."""
    street_set()
    ines, toro, dog = make_ines(), make_toro(), make_dog()
    toro_cape(toro)
    run = lambda y, delay=0.0: Path([(0, 40 + delay * 7, y, 0), (9.5, 0 + delay * 7, y, 0), (26, -60 + delay * 7, y, 0)])
    dog_p, ines_p = run(-1.2, 0.3), run(1.0, 0.0)
    toro_p = Path([(0, 42, 0.0, 0), (9.5, 2, 0.0, 0), (12.5, -5, 0.0, 0), (40, -5, 0.0, 0)])
    shot.actor(dog, K.turkey_actor(dog_p, seed=0.3, talk=talk("bull_run", "DOG"),
                                   extra=lambda pose, t: pose.update(heading=PI) or pose, look=lambda t: (-0.8 * pulse(t, 1.5, 4, 0.3), 0)))
    shot.actor(ines, K.person(ines_p, talk=talk("bull_run", "INES"), extra=lambda pose, t: pose.update(heading=PI) or pose))

    def toro_act(pose, t):
        if t < 12.5:
            pose["heading"] = PI
            return pose
        pose["heading"] = PI - PI * ramp(t, 12.5, 13.3)
        k = pulse(t, 13.5, 22.0, 0.4)
        arm(pose, "R", fwd=0.3 * k, out=1.0 + 0.9 * k, bend=0.2)
        add_turn(pose, "Chest", pitch=-0.15 * k)
        pat = pulse(t, 19.6, 22.0, 0.3)
        arm(pose, "L", fwd=0.9 * pat, out=0.4 * pat, bend=0.4 * pat)
        return pose

    shot.actor(toro, K.person(toro_p, talk=talk("bull_run", "TORO"), extra=toro_act))
    halt = 17.5
    for i in range(5):
        bull = make_bull(i)
        y = -1.6 + 0.8 * i
        stop_x = 2.8 + 0.9 * (i % 2) + 0.8 * abs(i - 2)
        path = Path([(0, 58 + 1.5 * i, y, 0), (halt - 0.4 * (i % 2), stop_x, y, 0), (60, stop_x - 0.01, y, 0)])

        def at(t, path=path, i=i):
            p = path.at(t)
            bounce = 0.25 * abs(math.sin(6.0 * t + 1.3 * i)) * (1 - ramp(t, halt - 0.6, halt))
            return p + V((0, 0, bounce - 0.25 * pulse(t, halt + 1.2, 25, 0.4)))

        K.mover(shot, bull, at, PI, pitch=lambda t, i=i: 0.12 * math.sin(6 * t + 1.3 * i) * (1 - ramp(t, halt - 0.6, halt)) - 0.35 * pulse(t, halt + 1.2, 25, 0.4))
    shot.camera(lambda t: V((dog_p.at(min(t, 12)).x - 9, 0.3, 1.5)), lambda t: V((dog_p.at(min(t, 12)).x + 4, 0, 1.2)), lens=26)
    shot.cut(4.0, 9.0, lambda t: ines_p.at(t) + V((-3.0, 2.0, 1.2)), lambda t: ines_p.at(t) + V((0, 0, 1.4)), lens=32)
    shot.cut(13.0, 18.5, (-6.5, 1.8, 1.4), (6.0, 0.0, 1.4), lens=28)
    shot.cut(18.5, 23.0, (7.5, -2.5, 1.3), (2.0, 0.0, 1.5), lens=32)
    shot.cut(23.0, 26.0, (-8.0, -2.5, 1.6), (-3.0, 0.0, 1.4), lens=30)


def scooter_ride(shot, s_at, s_hd):
    scooter = make_scooter()
    K.mover(shot, scooter, s_at, s_hd)
    ines, toro, dog = make_ines(), make_toro(), make_dog()
    for who, seat in ((ines, "driver"), (toro, "pillion")):
        where, hd = K.riding(s_at, s_hd, SCOOTER_SEATS[seat])
        name = "INES" if who is ines else "TORO"
        shot.actor(who, K.person(at=(0, 0, 0), talk=talk(shot.name, name),
                                 extra=f2.seated(lambda pose, t, w=where, h=hd, who=who: pose.update(at=w(t) - V((0, 0, 0.12)), heading=h(t)) or
                                                 arm(pose, "R", fwd=1.2, bend=0.4) or arm(pose, "L", fwd=1.2, bend=0.4) or
                                                 (add_turn(pose, "Spine", pitch=0.25) if who is toro else None) or pose)))
    where, hd = K.riding(s_at, s_hd, SCOOTER_SEATS["sidecar"])
    shot.actor(dog, K.turkey_actor(at=(0, 0, 0), talk=talk(shot.name, "DOG"), seed=0.5,
                                   extra=lambda pose, t: pose.update(at=where(t), heading=hd(t)) or pose))
    return scooter


def shot_road(shot):
    """La Mancha. The scooter putters along the dirt road; El Buitre flaps far ahead with the Pan."""
    mancha_set()
    for i, (x, y) in enumerate([(-20, 26), (-8, 30), (6, 31), (20, 28), (34, 24)]):
        windmill_sails(shot, x, y, rate=0.4 + 0.05 * i)
    s_at = lambda t: V((-40 + 5.0 * t, 0.8, 0.12 * abs(math.sin(9 * t)) * 0.3))
    scooter_ride(shot, s_at, 0.0)
    b = make_buitre()
    b_at = lambda t: V((-4 + 5.2 * t, 6.0, 9.0 + 0.6 * math.sin(t)))
    shot.actor(b, K.person(at=(0, 0, 0), extra=flying(b_at, 0.0)))
    pan = make_pan()
    K.mover(shot, pan, lambda t: b_at(t) + V((0.35, 0, -0.45)))
    shot.camera(lambda t: s_at(t) + V((5.5, -5.5, 1.6)), lambda t: s_at(t) + V((0, 0, 1.0)), lens=30)
    shot.cut(5.0, 10.0, lambda t: s_at(t) + V((-6, -9, 4)), lambda t: s_at(t).lerp(b_at(t), 0.5), lens=24)
    shot.cut(12.5, 16.0, lambda t: s_at(t) + V((2.2, -1.8, 1.4)), lambda t: s_at(t) + V((-0.6, 0, 1.6)), lens=35)


def shot_windmills(shot):
    """The windmills of La Mancha. Toro has history with windmills. One of them is a hideout."""
    mancha_set()
    for i, (x, y) in enumerate([(-20, 26), (-8, 30), (6, 31), (20, 28), (34, 24)]):
        windmill_sails(shot, x, y, rate=0.4 + 0.05 * i)
    scooter = make_scooter()
    scooter.location = (2.0, 0.8, 0)
    ines, toro, dog = make_ines(), make_toro(), make_dog()
    shot.actor(ines, K.person(at=(0.2, 2.6, 0), heading=HALF, talk=talk("windmills", "INES"),
                              extra=lambda pose, t: arm(pose, "R", fwd=1.3 * pulse(t, 11.5, 15, 0.3), out=0.4 * pulse(t, 11.5, 15, 0.3)) or pose))
    shot.actor(toro, K.person(at=(-1.6, 2.4, 0), heading=HALF + 0.2, talk=talk("windmills", "TORO"),
                              extra=lambda pose, t: (add_turn(pose, "Head", pitch=0.3 * pulse(t, 8.0, 11.0, 0.4)) or pose)))
    shot.actor(dog, K.turkey_actor(at=(1.6, 2.4, 0), heading=HALF - 0.2, seed=0.4, talk=talk("windmills", "DOG"),
                                   look=lambda t: (-0.5 * pulse(t, 5.5, 9.5, 0.3), 0.2)))
    b = make_balloon()[0]
    b.location = (40, 34, 0)
    shot.camera(lambda t: V((1.0 * math.sin(0.1 * t), -6.5, 1.8)), (0, 20, 4.0), lens=26)
    shot.cut(4.0, 11.0, (0.6, 7.2, 1.8), (-0.6, 2.4, 1.6), lens=32)
    shot.cut(11.0, 15.0, (-1.0, -2.0, 2.0), (40, 34, 5.0), lens=45)
    shot.label("HIDEOUT?", (40, 34, 11.0), 12.0, 15.0)


BUITRE_CRATE = V((0, 17.5, 1.0))
PAN_HIDE = V((-2.6, 17.8, 0.8))
BALLOON = V((7.0, 19.5, 0))
HIDE = {"ines": V((-3.2, 8.4, 0)), "toro": V((0.0, 8.4, 0)), "dog": V((3.0, 8.4, 0))}


def hideout_cast(shot):
    solids = mancha_set(hideout=True)
    for i, (x, y) in enumerate([(-30, 30), (-18, 34), (18, 34), (30, 30), (42, 26)]):
        windmill_sails(shot, x, y, rate=0.4 + 0.05 * i)
    windmill_sails(shot, 0, 22, h=9.0, r=2.5, size=7.0, rate=0.25)
    basket, envelope = make_balloon()
    pan = make_pan()
    b = make_buitre()
    mags = make_magpies(4)
    ines, toro, dog = make_ines(), make_toro(), make_dog()
    return solids, basket, pan, b, mags, ines, toro, dog


def peek(base, windows):
    def act(pose, t):
        up = max(pulse(t, a, b, 0.4) for a, b in windows)
        pose["at"] = base + V((0, 0, -0.55 + 0.55 * up))
        return pose
    return act


def shot_hideout(shot):
    """El Buitre gloats over the Pan on his crate; the magpies load the balloon; the team peeks over the hay."""
    solids, basket, pan, b, mags, ines, toro, dog = hideout_cast(shot)
    basket.location = BALLOON
    pan.location = PAN_HIDE
    pan.scale = (0.6,) * 3

    def b_act(pose, t):
        gloat = pulse(t, 6.0, 11.5, 0.5)
        arm(pose, "R", fwd=0.6 * gloat, out=1.6 * gloat, bend=0.4)
        arm(pose, "L", fwd=0.6 * gloat, out=1.6 * gloat, bend=0.4)
        add_turn(pose, "Neck", yaw=0.9 * pulse(t, 14.0, 15.5, 0.2))
        return pose

    shot.actor(b, K.person(at=BUITRE_CRATE, heading=-HALF, extra=b_act, talk=talk("hideout", "BUITRE")))
    for i, m in enumerate(mags):
        a = V((-5.4 + 1.2 * (i % 2), 14.6 + 0.45 * i, 0))
        bx, by = BALLOON.x - 1.0, BALLOON.y - 0.6 + 0.3 * i
        loop = Path([(0, *a.xyz), (2 + i, *a.xyz), (4 + i, 0.0, 15.0, 0), (6 + i, bx, by, 0), (8 + i, bx, by, 0), (10 + i, 0.0, 15.0, 0),
                     (12 + i, *a.xyz), (15 + i, *a.xyz), (17 + i, 0.0, 15.0, 0), (19 + i, bx, by, 0), (40, bx, by, 0)])
        held(m, "Hand_R", (0.1, -0.78 * 1.0, MAG_SHOULDER - 0.15), (0.75, 0.65, 0.45, 1), (0.13, 0.11, 0.15))
        shot.actor(m, K.person(loop, waddle=0.15, talk=talk("hideout", "MAGPIE") if i == 0 else (),
                               extra=lambda pose, t, loop=loop: (pose.update(heading=-HALF + 0.4) if loop.speed(t) < 0.1 and t > 11.5 else None) or pose))
    shot.actor(ines, K.person(at=HIDE["ines"], heading=HALF, talk=talk("hideout", "INES"), extra=peek(HIDE["ines"], [(0, 30)])))
    shot.actor(toro, K.person(at=HIDE["toro"], heading=HALF, talk=talk("hideout", "TORO"), extra=peek(HIDE["toro"], [(2, 30)])))
    shot.actor(dog, K.turkey_actor(at=HIDE["dog"], heading=HALF, seed=0.4, talk=talk("hideout", "DOG"),
                                   extra=lambda pose, t: pose.update(at=HIDE["dog"] + V((0, 0, 0.45))) or pose))
    shot.camera(lambda t: V((1.0 - 2.0 * ramp(t, 0, 30), 2.0, 2.4)), (0.5, 17, 1.8), lens=28)
    shot.cut(2.0, 12.0, (1.8, 13.0, 1.9), BUITRE_CRATE + V((0, 0, 1.4)), lens=34)
    shot.cut(12.0, 18.5, (4.0, 13.0, 1.6), (4.5, 19.0, 0.9), lens=30)
    shot.cut(19.0, 30.0, (6.5, 6.4, 1.5), (-0.6, 8.6, 1.1), lens=30)
    shot.label("THE GOLDEN PAN", PAN_HIDE + V((0, 0, 0.3)), 3.0, 6.5, character=True)


def shot_ambush(shot):
    """Ines leaps the hay, castanets rattling; the magpies clutch their ears; Toro charges and scatters them.
    El Buitre jumps into the balloon with the Pan, cuts the rope and rises. Dog grabs the trailing rope."""
    solids, basket, pan, b, mags, ines, toro, dog = hideout_cast(shot)
    rise = 15.0

    def bal_at(t):
        k = max(0.0, t - rise)
        return BALLOON + V((-0.8 * k, -0.6 * k, 0.9 * k + 0.12 * k * k))

    K.mover(shot, basket, bal_at)
    b_path = Path([(0, *BUITRE_CRATE.xyz), (9.5, *BUITRE_CRATE.xyz), (10.4, -1.8, 16.9, 0), (13.4, BALLOON.x - 1.0, BALLOON.y - 0.2, 0), (14.0, BALLOON.x, BALLOON.y, 0.1)])

    def b_at(t):
        return b_path.at(t) if t < 14.0 else bal_at(t) + V((0, 0, 0.1))

    shot.actor(b, K.person(b_path, talk=talk("ambush", "BUITRE"),
                           extra=lambda pose, t: (pose.update(at=b_at(t), heading=-HALF - 0.6) or arm(pose, "R", fwd=0.5, out=1.8 * pulse(t, 15.5, 19.0, 0.3)) or pose)
                           if t >= 14.0 else (arm(pose, "R", fwd=1.0, out=0.3, bend=0.6) or arm(pose, "L", fwd=1.0, out=0.3, bend=0.6) or pose) if t > 9.6 else pose))
    pan.scale = (0.6,) * 3
    K.mover(shot, pan, lambda t: PAN_HIDE if t < 10.4 else (b_at(t) + V((0.4, 0, 1.0)) if t < 14.0 else bal_at(t) + V((0.3, -0.4, 1.0))))
    for i, m in enumerate(mags):
        a = V((-3.0 + 1.5 * i, 15.0 + 0.4 * (i % 2), 0))
        away = V((-14 + 9 * i, 30 + 3 * (i % 2), 0))
        p = Path([(0, *a.xyz), (7.8 + 0.2 * i, *a.xyz), (11.5 + 0.2 * i, *away.xyz), (40, *away.xyz)])

        def m_act(pose, t, i=i):
            ears = pulse(t, 2.0, 7.8, 0.3)
            arm(pose, "R", fwd=0.4 * ears, out=1.9 * ears, bend=1.8 * ears)
            arm(pose, "L", fwd=0.4 * ears, out=1.9 * ears, bend=1.8 * ears)
            pose["lift"] = 0.25 * abs(math.sin(9 * t + i)) * ears
            if t < 7.8:
                pose["heading"] = -HALF + 0.6 * math.sin(3 * t + i)
            return pose

        shot.actor(m, K.person(p, extra=m_act, talk=talk("ambush", "MAGPIE") if i == 1 else ()))
    i_path = Path([(0, *HIDE["ines"].xyz), (0.8, *HIDE["ines"].xyz), (1.8, -2.6, 11.0, 0), (3.0, -2.0, 13.0, 0), (40, -2.0, 13.0, 0)])

    def i_act(pose, t):
        pose["lift"] = 1.2 * pulse(t, 0.9, 1.9, 0.4)
        if t > 2.5:
            pose = dance(2.5, 9.0, spin_at=(4.0,), base=HALF)(pose, t)
            pose["heading"] = pose.get("heading", HALF)
        if t > 20.5:
            arm(pose, "R", fwd=1.3, out=0.5)
        return pose

    shot.actor(ines, K.person(i_path, extra=i_act, talk=talk("ambush", "INES")))
    toro_cape(toro)
    t_path = Path([(0, *HIDE["toro"].xyz), (7.0, *HIDE["toro"].xyz), (8.0, 0.0, 10.6, 0), (11.0, -0.5, 15.5, 0), (40, -0.5, 15.5, 0)])
    shot.actor(toro, K.person(t_path, talk=talk("ambush", "TORO"), lean=0.0,
                              extra=lambda pose, t: (add_turn(pose, "Spine", pitch=0.6 * pulse(t, 7.5, 11.5, 0.3)) or
                                                     pose.update(lift=0.9 * pulse(t, 7.2, 8.0, 0.3)) or pose)))
    d_path = Path([(0, *HIDE["dog"].xyz), (14.0, *HIDE["dog"].xyz), (15.2, 3.8, 13.0, 0), (16.8, BALLOON.x - 0.6, BALLOON.y - 1.6, 0)])
    rope_end = lambda t: bal_at(t) + V((-0.2, -0.6, -1.4 + 0.3 * math.sin(2 * t)))

    def d_at(t):
        if t < 18.2:
            return d_path.at(min(t, 16.8)) + V((0, 0, 0.45 if t < 14 else 0.0))
        return rope_end(t) + V((0, 0, -1.25))

    shot.actor(dog, K.turkey_actor(d_path, seed=0.4, talk=talk("ambush", "DOG"),
                                   extra=lambda pose, t: (pose.update(at=d_at(t), heading=-0.4 + 0.3 * math.sin(2 * t)) or f1.turkey_present(pose, 0.8) or pose)
                                   if t > 18.2 else pose.update(at=d_at(t)) or pose))
    rope = fs.Set()
    rope.stick((0, 0, 0), (0, 0, 1.4), 0.025, 0.025, (0.6, 0.45, 0.25, 1))
    r_obj = rope.build("Rope")
    K.mover(shot, r_obj, lambda t: rope_end(t) if t > rise else BALLOON + V((-0.4, -1.2, -0.3)))
    shot.camera(lambda t: V((-1.0, 3.0, 2.0)), (0.0, 13.5, 1.4), lens=26)
    shot.cut(3.5, 7.5, (-4.5, 10.0, 1.6), (-2.0, 14.5, 1.0), lens=30)
    shot.cut(7.5, 11.5, (3.0, 9.0, 1.4), lambda t: t_path.at(t) + V((0, 0, 1.4)), lens=28)
    shot.cut(11.5, 18.0, (8.0, 9.5, 2.0), lambda t: bal_at(t) + V((0, 0, 2.0)), lens=28)
    shot.cut(18.0, 26.0, lambda t: V((2.0, 6.0, 1.0 + 0.8 * (t - 18))), lambda t: bal_at(t) + V((0, 0, 1.5)), lens=26)


TERRACE = {"ines": V((TOWER.x - 1.0, TOWER.y - 1.6, TOWER_TOP)), "toro": V((TOWER.x + 1.0, TOWER.y - 1.6, TOWER_TOP))}
BAL_STOP = V((12.0, 24.3, 22.4))


def shot_balloon(shot):
    """The balloon drifts back over Seville. Tug-of-war in the basket; Dog throws the Pan to Ines on the bell tower,
    jumps after it; Toro lowers his horns. POP. El Buitre sinks, very fast, into the fountain."""
    plaza_set()
    basket, envelope = make_balloon()
    pop = 21.5

    def bal_at(t):
        if t < pop:
            return V((-14, -2, 21)).lerp(BAL_STOP, ramp(t, 0.0, 18.0) ** 0.7) + V((0, 0, 0.3 * math.sin(0.8 * t)))
        k = ramp(t, pop, 27.0)
        start, end = BAL_STOP, FOUNTAIN + V((0, 0, 0.1))
        return start.lerp(end, k) + V((0, 0, 3.0 * math.sin(PI * k)))

    K.mover(shot, basket, bal_at, roll=lambda t: 0.5 * math.sin(5 * t) * pulse(t, pop, 26.5, 0.3))
    env_size = lambda t: 1.0 - 0.75 * ramp(t, pop, pop + 1.2)
    for frame in range(1, round(shot.seconds * FPS) + 2):
        t = shot.story((frame - 1) / FPS)
        sc = env_size(t)
        envelope.scale = (sc, sc, sc * (1.0 - 0.3 * ramp(t, pop, pop + 1.2)))
        envelope.keyframe_insert("scale", frame=frame)
    b = make_buitre()

    def b_act(pose, t):
        pose["at"] = bal_at(t) + V((0.3, 0.3, 0.1))
        pose["heading"] = -HALF + 0.4
        tug = pulse(t, 1.5, 16.5, 0.3)
        arm(pose, "R", fwd=1.2 * tug, out=0.3, bend=0.3)
        arm(pose, "L", fwd=1.2 * tug, out=0.3, bend=0.3)
        add_turn(pose, "Spine", pitch=-0.3 * tug * math.sin(3 * t))
        flail = pulse(t, pop, 27, 0.2)
        arm(pose, "R", out=1.9 * flail + 0.0, bend=0.3)
        return pose

    shot.actor(b, K.person(at=(0, 0, 0), extra=b_act, talk=talk("balloon", "BUITRE")))
    dog = make_dog()
    toss = 16.5
    d_jump = lambda t: (bal_at(t) + V((-0.3, -0.35, 0.95))).lerp(TERRACE["ines"] + V((1.0, 0.0, 0.0)), ramp(t, 17.6, 19.0)) + V((0, 0, 2.0 * pulse(t, 17.6, 19.0, 0.7)))
    shot.actor(dog, K.turkey_actor(at=(0, 0, 0), seed=0.4, talk=talk("balloon", "DOG"),
                                   extra=lambda pose, t: pose.update(at=d_jump(t), heading=HALF + 0.3 if t < 17.6 else -HALF) or
                                   (f1.turkey_present(pose, 0.8 * pulse(t, 1.5, toss, 0.3)) or pose)))
    pan = make_pan()
    pan.scale = (0.7,) * 3
    tug_pan = lambda t: bal_at(t) + V((0.0, 0.0, 1.6)) + V((0.15 * math.sin(3 * t), 0, 0))
    K.mover(shot, pan, lambda t: tug_pan(t) if t < toss else tug_pan(toss).lerp(TERRACE["ines"] + V((0.5, 0.2, 1.2)), ramp(t, toss, toss + 1.4)) +
            V((0, 0, 3.0 * pulse(t, toss, toss + 1.4, 0.7))), pitch=lambda t: 0.0 if t < toss else 0.4)
    ines, toro = make_ines(), make_toro()
    shot.actor(ines, K.person(at=TERRACE["ines"], heading=-HALF, talk=talk("balloon", "INES"),
                              extra=lambda pose, t: arm(pose, "R", fwd=0.4, out=1.9 * pulse(t, 12.5, 15.5, 0.3) + 1.0 * pulse(t, 16.5, 30, 0.3), bend=0.5) or
                              arm(pose, "L", fwd=0.4, out=1.0 * pulse(t, 16.5, 30, 0.3), bend=0.5) or pose))

    def toro_act(pose, t):
        k = pulse(t, 19.0, 22.5, 0.5)
        add_turn(pose, "Spine", pitch=0.9 * k)
        add_turn(pose, "Head", pitch=0.4 * k)
        pose["at"] = TERRACE["toro"] + V((0, -0.35 * k, 0))
        return pose

    shot.actor(toro, K.person(at=TERRACE["toro"], heading=-HALF, extra=toro_act, talk=talk("balloon", "TORO")))
    shot.poof(BAL_STOP + V((0, 2.6, 7.5)), pop, count=14, size=0.9, reach=3.0, colour=CAPE_RED)
    shot.poof(FOUNTAIN + V((0, 0, 1.0)), 27.0, count=16, size=0.8, reach=3.0, colour=(0.7, 0.85, 1.0, 1))
    shot.camera(lambda t: bal_at(t) + V((6, -10, 3.0)), lambda t: bal_at(t) + V((0, 0, 2.5)), lens=28)
    shot.cut(1.5, 12.5, lambda t: bal_at(t) + V((3.8, -3.2, 1.6)), lambda t: bal_at(t) + V((0, 0, 1.4)), lens=32)
    shot.cut(12.5, 16.0, (TOWER.x - 2.5, TOWER.y - 6.0, TOWER_TOP + 1.8), TERRACE["ines"] + V((0, 0, 1.3)), lens=32)
    shot.cut(16.0, 21.0, (TOWER.x + 7.5, TOWER.y - 2.0, TOWER_TOP + 1.5), (TOWER.x + 0.5, TOWER.y - 3.0, TOWER_TOP + 1.0), lens=28)
    shot.cut(21.0, 24.5, (TOWER.x + 4.5, TOWER.y - 8.0, TOWER_TOP + 1.5), lambda t: bal_at(t) + V((0, 0, 2.0)), lens=30)
    shot.cut(24.5, 30.0, (6.0, -26.0, 6.0), lambda t: FOUNTAIN.lerp(bal_at(t), 0.5) + V((0, 0, 3.0)), lens=26)


def shot_return(shot):
    """Back in the plaza. El Buitre sits soaked in the fountain, the magpies roped to the rim. The Pan is home."""
    solids, people, pan, ines, toro, dog = fiesta_cast(shot)
    pan.location = PAN_AT
    for i, (p, spot) in enumerate(people):
        shot.actor(p, K.person(at=spot, heading=-HALF - 0.1 * math.sin(i),
                               extra=lambda pose, t, i=i: arm(pose, "R", fwd=0.3, out=1.8 + 0.2 * math.sin(8 * t + i), bend=0.3) or pose))
    basket, envelope = make_balloon()
    basket.location = FOUNTAIN + V((1.2, 0.8, 0.2))
    basket.rotation_euler = (0.5, 0.2, 0.3)
    envelope.scale = (0.25, 0.25, 0.18)
    b = make_buitre()
    shot.actor(b, K.person(at=FOUNTAIN + V((-0.6, -1.0, -0.35)), heading=-HALF, talk=talk("return", "BUITRE"),
                           extra=f2.seated(lambda pose, t: arm(pose, "R", fwd=0.2, out=0.1, bend=0.2) or pose)))
    weed = fs.Set()
    weed.ball((0, 0, 0), (0.12, 0.08, 0.04), (0.2, 0.55, 0.2, 1))
    w_obj = weed.build("PondWeed")
    w_obj.location = FOUNTAIN + V((-0.42, -1.0, 1.55))
    mags = make_magpies(3)
    ropes = []
    for i, m in enumerate(mags):
        a = -HALF + 0.7 * (i - 1)
        spot = FOUNTAIN + V((3.1 * math.cos(a), 3.1 * math.sin(a), 0))
        shot.actor(m, K.person(at=spot, heading=a, talk=talk("return", "MAGPIE") if i == 1 else ()))
        kit = tm.Parts()
        ring(kit, (0.02, 0, 1.0), 0.26, 0.25, 0.02, (0.75, 0.62, 0.4, 1), {"Spine": 1.0})
        kit.to_object("Ropes", m, fs.paint_material())
    toro_cape(toro)
    shot.actor(toro, K.person(at=FOUNTAIN + V((2.4, -3.8, 0)), heading=HALF + 0.6, talk=talk("return", "TORO"),
                              extra=lambda pose, t: arm(pose, "L", fwd=0.3, out=0.4, bend=1.6) or pose))
    shot.actor(ines, K.person(at=FOUNTAIN + V((-2.6, -3.9, 0)), heading=HALF - 0.5, talk=talk("return", "INES")))
    shot.actor(dog, K.turkey_actor(at=FOUNTAIN + V((-1.2, -4.4, 0)), heading=HALF, seed=0.5, talk=talk("return", "DOG")))
    shot.camera(lambda t: V((1.5 * math.sin(0.1 * t), -16.0 + 2.0 * ramp(t, 0, 20), 3.0)), FOUNTAIN + V((0, 0, 1.2)), lens=30)
    shot.cut(6.5, 10.5, (1.6, -12.5, 1.6), FOUNTAIN + V((-0.6, -1.0, 1.1)), lens=38)
    shot.cut(10.5, 14.5, (4.6, -8.5, 1.9), FOUNTAIN + V((2.4, -3.8, 1.9)), lens=36)
    shot.cut(14.5, 20.0, (-1.8, -12.0, 1.4), FOUNTAIN + V((0, -2.6, 0.8)), lens=34)


def shot_medals(shot):
    """On the fiesta stage. Toro pins medals on Ines and Dog; Ines pins one on Toro. Everyone cheers."""
    solids, people, pan, ines, toro, dog = fiesta_cast(shot)
    pan.location = PAN_AT
    for i, (p, spot) in enumerate(people):
        shot.actor(p, K.person(at=spot, heading=HALF + 0.1 * math.sin(i),
                               extra=lambda pose, t, i=i: arm(pose, "R", fwd=0.3, out=1.8 + 0.2 * math.sin(8 * t + i), bend=0.3) or pose))
    t_path = Path([(0, -1.6, 12.2, STAGE_Z), (3.5, -1.6, 12.2, STAGE_Z), (5.0, -0.6, 11.5, STAGE_Z), (8.5, -0.6, 11.5, STAGE_Z),
                   (10.0, 1.2, 11.5, STAGE_Z), (40, 1.2, 11.5, STAGE_Z)])

    def t_act(pose, t):
        pin = pulse(t, 5.2, 6.6, 0.3) + pulse(t, 10.2, 11.6, 0.3)
        arm(pose, "R", fwd=1.2 * pin, bend=0.6 * pin)
        if 4.8 < t < 9.0 or t > 9.8:
            pose["heading"] = -HALF
        add_turn(pose, "Head", pitch=0.3 * pulse(t, 17, 21, 0.4))
        return pose

    shot.actor(toro, K.person(t_path, extra=t_act, talk=talk("medals", "TORO")))
    i_at = V((-0.6, 10.3, STAGE_Z))
    d_at = V((1.2, 10.2, STAGE_Z))

    def i_act(pose, t):
        pose["heading"] = HALF if t < 13.5 else (-0.2 + HALF * 0.0)
        pin = pulse(t, 14.0, 15.6, 0.3)
        arm(pose, "R", fwd=1.2 * pin, bend=0.6 * pin)
        wave = pulse(t, 19, 24, 0.3)
        arm(pose, "L", fwd=0.3 * wave, out=1.9 * wave, bend=0.3)
        return pose

    shot.actor(ines, K.person(at=i_at, extra=i_act, talk=talk("medals", "INES")))
    shot.actor(dog, K.turkey_actor(at=d_at, heading=HALF, seed=0.4, talk=talk("medals", "DOG"),
                                   extra=lambda pose, t: f1.turkey_present(pose, 0.6 * pulse(t, 20, 24, 0.3)) or pose.update(heading=HALF if t < 18 else -HALF) or pose))
    K.show(shot, medal(ines, (0.18, 0, 1.18), "Chest"), 6.2)
    K.show(shot, medal(dog, (0.48, 0, 0.98), "Body"), 11.2)
    K.show(shot, medal(toro, (0.30, 0.0, 1.25), "Chest"), 15.0)
    shot.camera(lambda t: V((1.0 * math.sin(0.1 * t), -2.0 + 1.0 * ramp(t, 0, 24), 2.8)), (0, 11.2, 2.3), lens=32)
    shot.cut(6.5, 10.0, (-2.6, 7.8, 2.4), i_at + V((0, 0, 1.4)), lens=40)
    shot.cut(15.0, 20.0, (0.8, 7.0, 2.6), V((1.2, 11.5, STAGE_Z + 1.8)), lens=38)
    shot.poof(V((0, 11, 6)), 19.0, count=16, size=0.5, reach=4.0, colour=YELLOW)


def shot_stinger(shot):
    """That night, in the bar: the team eats paella from the Golden Pan. A magpie at the window swipes Dog's medal."""
    solids = tapas_set()
    ines, toro, dog = make_ines(), make_toro(), make_dog()
    pan = make_pan()
    pan.scale = (0.55,) * 3
    pan.location = (-4.5, 0.0, 1.0)
    for who, at, hd in ((ines, V((-4.5, 1.0, 0)), -HALF), (toro, V((-3.4, 0.4, 0)), PI + 0.5)):
        name = "INES" if who is ines else "TORO"
        shot.actor(who, K.person(at=at, heading=hd, talk=talk("stinger", name),
                                 extra=lambda pose, t: arm(pose, "R", fwd=1.0 + 0.3 * math.sin(3 * t), bend=1.2) or pose))
    dmed = medal(dog, (0.48, 0, 0.98), "Body")
    K.show(shot, dmed, None, 11.0)
    shot.actor(dog, K.turkey_actor(at=(-5.6, -0.6, 0.0), heading=0.6, seed=0.3, talk=talk("stinger", "DOG"),
                                   look=lambda t: (-0.9 * ramp(t, 11.5, 12.3), 0.3 * pulse(t, 11.5, 16, 0.3))))
    m = make_magpies(1)[0]
    m_at = lambda t: V((-7.3, 2.0, 0.2)).lerp(V((-6.0, -0.8, 1.2)), pulse(t, 9.6, 11.6, 0.8)) if t < 12 else V((-7.6, 2.0, 0.2))
    shot.actor(m, K.person(at=(0, 0, 0), talk=talk("stinger", "MAGPIE"),
                           extra=lambda pose, t: pose.update(at=m_at(t), heading=-0.6) or arm(pose, "R", fwd=1.3 * pulse(t, 10.4, 11.4, 0.2)) or pose))
    stolen = medal(m, (0.12, -0.80, MAG_SHOULDER), "Hand_R")
    K.show(shot, stolen, 11.0, 12.0)
    shot.camera(lambda t: V((-2.6, -4.2, 2.0)), (-4.6, 0.3, 1.2), lens=30)
    shot.cut(8.0, 11.6, (-3.4, -2.8, 1.5), (-6.6, 1.0, 1.4), lens=34)
    shot.cut(11.6, 16.0, (-4.0, -2.8, 1.2), (-5.6, -0.6, 1.0), lens=38)


def shot_credits(shot):
    plaza_set()
    pan = make_pan()
    pan.location = PAN_AT
    ines, toro, dog = make_ines(), make_toro(), make_dog()
    toro_cape(toro)
    shot.actor(ines, K.person(at=(-1.4, 10.6, STAGE_Z), heading=-HALF, extra=dance(0, 99, spin_at=(6.0, 14.0))))
    shot.actor(toro, K.person(at=(1.6, 10.8, STAGE_Z), heading=-HALF,
                              extra=lambda pose, t: arm(pose, "R", fwd=0.3, out=1.0 + 0.6 * pulse(t, 3, 20, 0.5), bend=0.2) or pose))
    shot.actor(dog, K.turkey_actor(at=(0.2, 10.2, STAGE_Z), heading=-HALF, extra=lambda pose, t: pose.update(lift=0.2 * abs(math.sin(3 * t))) or pose))
    b = make_buitre()
    shot.actor(b, K.person(at=FOUNTAIN + V((-0.6, -1.0, -0.35)), heading=-HALF, extra=f2.seated()))
    shot.camera(lambda t: V((0, 2.0 - 0.4 * t, 2.6 + 0.15 * t)), (0, 11, 2.2), lens=32)
    lines = [("SECRET AGENT TURKEY 5", "THE PAELLA PROTOCOL"), ("Directed by", f1.DIRECTOR), ("Dog", "as himself"),
             ("Agent Ines", "an Iberian lynx"), ("Don Toro", "retired, mostly"), ("El Buitre", "a vulture of taste"),
             ("Las Urracas", "the magpies"), ("The Golden Pan", "unwashed since 1520"), ("No bulls were harmed", "THE END")]
    for i, (a, b2) in enumerate(lines):
        shot.caption(a, 1 + 2.5 * i, 3.4 + 2.5 * i, y=0.32, size=0.08, colour=YELLOW, keep=True)
        shot.caption(b2, 1.3 + 2.5 * i, 3.4 + 2.5 * i, y=0.2, size=0.06, colour=PAPER, keep=True)


# ============================================================ new shots ==
# Added for the 9-minute cut: stakeout, market, roadblock, picnic, pursuit.
def barrel(s, x, y, h=1.0, r=0.42):
    s.stick((x, y, 0), (x, y, h), r, r, WOOD, 16)
    for z in (0.18, h - 0.22):
        s.stick((x, y, z), (x, y, z + 0.06), r + 0.02, r + 0.02, IRON, 16)


def make_note():
    s = fs.Set()
    s.box((0, 0, 0), (0.32, 0.02, 0.24), PAPER)
    s.box((0, -0.012, 0.03), (0.22, 0.004, 0.02), INK)
    s.box((0, -0.012, -0.03), (0.16, 0.004, 0.02), INK)
    return s.build("Note")


def make_orange(size=0.11):
    s = fs.Set()
    s.ball((0, 0, 0), (size,) * 3, ORANGE)
    s.ball((0, 0, size * 0.95), (0.03, 0.03, 0.02), LEAF)
    return s.build("HardOrange")


def throw(a, b, start, length, height=1.5):
    """An arc from a to b between start and start+length."""
    a, b = V(a), V(b)
    def at(t):
        k = ramp(t, start, start + length)
        return a.lerp(b, k) + V((0, 0, 4 * height * k * (1 - k)))
    return at


ALLEY = {"dog": V((1.4, 3.0, 0)), "ines": V((3.0, 3.1, 0))}
KEY_GOLD = (0.95, 0.72, 0.18, 1)


def shot_stakeout(shot):
    """That night, a lamplit street. Dog and Ines hide behind barrels; two magpies tiptoe past with a giant key
    and a note. Dog sneezes. Ines purrs like a big cat; the magpies flee and drop the note: La Mancha."""
    solids = street_set(night=True)
    s = fs.Set()
    for x, y in ((1.0, 2.2), (1.9, 2.3), (3.2, 2.2), (3.9, 2.6)):
        barrel(s, x, y)
    s.box((-6.0, 2.6, 0.4), (1.2, 0.9, 0.8), WOOD)                              # crates and a cart wheel
    s.box((-5.6, 2.7, 1.1), (0.8, 0.7, 0.6), WOOD)
    s.stick((7.5, 2.9, 0.6), (7.5, 3.1, 0.6), 0.6, 0.6, WOOD, 16)
    for k in range(6):
        a = PI * k / 6
        s.stick((7.5, 3.0, 0.6 - 0.55 * math.cos(a)), (7.5, 3.0, 0.6 + 0.55 * math.cos(a)), 0.03, 0.03, IRON)
    for x in (-12, -3, 9, 18):                                                  # flower pots on the walls
        s.stick((x, 3.3, 2.4), (x, 3.3, 2.75), 0.18, 0.22, TERRACOTTA)
        s.ball((x, 3.3, 2.85), (0.25, 0.25, 0.18), (0.85, 0.1, 0.3, 1))
    s.build("Alley")
    ines, dog = make_ines(), make_dog()
    shot.actor(dog, K.turkey_actor(at=ALLEY["dog"], heading=-HALF, seed=0.2, startle=None, talk=talk("stakeout", "DOG"),
                                   extra=lambda pose, t: pose.update(at=ALLEY["dog"] + V((0, 0, -0.35 * (1 - pulse(t, 28.5, 40, 0.4)))),
                                                                     heading=-HALF) or pose,
                                   look=lambda t: (0.6 * math.sin(0.4 * t) * (1 - pulse(t, 18.0, 22.0, 0.2)) - 0.5 * pulse(t, 20.4, 21.2, 0.1), 0.0)))

    def i_act(pose, t):
        up = pulse(t, 23.0, 40, 0.6)
        pose["at"] = ALLEY["ines"] + V((0, 0, -0.6 + 0.6 * up))
        pose["heading"] = -HALF
        claw = pulse(t, 23.4, 26.5, 0.3)
        arm(pose, "R", fwd=1.0 * claw, out=0.9 * claw, bend=1.2 * claw)
        arm(pose, "L", fwd=1.0 * claw, out=0.9 * claw, bend=1.2 * claw)
        add_turn(pose, "Head", pitch=-0.2 * claw)
        return pose

    shot.actor(ines, K.person(at=ALLEY["ines"], extra=i_act, talk=talk("stakeout", "INES")))
    mags = make_magpies(2)
    flee = 25.4
    paths = []
    for i, m in enumerate(mags):
        y = -0.6 + 0.9 * i
        stop = 1.6 + 1.1 * i
        p = Path([(0, -26 - 1.2 * i, y, 0), (11.5, stop, y, 0), (flee, stop + 0.01, y, 0), (flee + 0.4, stop + 0.4, y, 0), (flee + 4.0, 30 + 2 * i, y + 0.4, 0), (60, 30 + 2 * i, y + 0.4, 0)])
        paths.append(p)

        def m_act(pose, t, p=p, i=i):
            if i == 0:
                arm(pose, "R", fwd=1.1, out=0.25, bend=0.7)                     # carries the key up front
            if t < 11.5:
                pose["heading"] = 0.0
                pose["lift"] = 0.06 * abs(math.sin(5 * t + i))               # tiptoe
            elif t < flee:
                pose["heading"] = (HALF if i == 0 else -HALF) * pulse(t, 12.0, 18.5, 0.3) + 0.9 * math.sin(3 * t) * pulse(t, 20.0, 23.5, 0.2)
                wag = pulse(t, 13.0, 18.0, 0.3)
                arm(pose, "L", fwd=0.6 * wag, out=0.8 * wag + 0.3 * wag * math.sin(8 * t + i), bend=0.6 * wag)
            else:
                pose["heading"] = 0.15
                arm(pose, "L", fwd=0.3, out=1.9, bend=0.2)
                pose["lift"] = 0.3 * pulse(t, flee, flee + 0.5, 0.2)
            return pose

        shot.actor(m, K.person(p, waddle=0.12, extra=m_act, talk=talk("stakeout", "MAGPIE")))
    held(mags[0], "Hand_R", (0.1, -0.78, MAG_SHOULDER - 0.05), KEY_GOLD, (0.05, 0.05, 0.32))
    held(mags[0], "Hand_R", (0.1, -0.78, MAG_SHOULDER + 0.3), KEY_GOLD, (0.14, 0.04, 0.14))
    note = make_note()
    drop = flee + 0.3
    m1 = paths[1]
    note_hand = lambda t: m1.at(t) + V((0.35, 0.0, 0.85))
    land = note_hand(drop) + V((0.6, 0, 0)) - V((0, 0, note_hand(drop).z - 0.02))
    pick = 31.0

    def note_at(t):
        if t < drop:
            return note_hand(t)
        if t < pick:
            k = ramp(t, drop, drop + 1.0)
            return note_hand(drop).lerp(land, k) + V((0.15 * math.sin(9 * t) * (1 - k), 0, 0.2 * math.sin(PI * k)))
        return ALLEY["dog"] + V((0.0, -0.45, 1.0))

    K.mover(shot, note, note_at, pitch=lambda t: 0.0 if t < drop else (HALF * ramp(t, drop, drop + 1.0) if t < pick else 0.0),
            heading=lambda t: 0.0 if t < pick else HALF)
    shot.camera(lambda t: V((-14 + 6 * ramp(t, 0, 11), -2.6, 1.7)), lambda t: paths[0].at(min(t, 11.5)) + V((2, 0, 0.9)), lens=28)
    shot.cut(6.0, 11.0, (3.4, 4.4, 1.4), lambda t: paths[0].at(t) + V((0, 0, 0.8)), lens=32)
    shot.cut(11.0, 18.5, (3.6, -2.6, 1.3), V((2.0, 0.0, 0.9)), lens=34)
    shot.cut(18.5, 22.8, (-1.4, 2.6, 1.1), ALLEY["dog"] + V((0, 0, 0.6)), lens=36)
    shot.cut(22.8, 27.0, (2.2, -2.4, 1.2), V((2.6, 1.8, 0.9)), lens=26)
    shot.cut(27.0, 31.0, (-1.5, -1.5, 1.2), land + V((0, 0, 0.3)), lens=34)
    shot.cut(31.0, 36.0, (-0.6, 2.7, 1.3), ALLEY["dog"] + V((0, -0.3, 0.95)), lens=40)
    shot.label("THE KEY", paths[0].at(13) + V((0.1, -0.6, 2.0)), 13.0, 16.5)


STALL = V((0.0, 2.6, 0))


def market_set():
    """Toro's cousin's stall in the morning market: striped awning, crates of oranges, fans for sale."""
    solids = street_set()
    s = fs.Set()
    for k, (x, colour) in enumerate(((-9.0, ALBERO), (0.0, FLAMENCO), (9.0, EMERALD), (-18.0, TILE_BLUE))):
        s.box((x, 2.6, 0.45), (3.2, 1.0, 0.9), WOOD)                            # stall tables
        for i in range(7):
            s.box((x - 1.5 + 0.5 * i, 2.6 - 0.2 * (i % 2), 2.55 + 0.04 * (i % 2)), (0.5, 1.6, 0.06), (colour if i % 2 else PAPER))
        for px in (-1.5, 1.5):
            s.stick((x + px, 1.9, 0), (x + px, 1.9, 2.5), 0.04, 0.04, WOOD)
            s.stick((x + px, 3.2, 0), (x + px, 3.2, 2.5), 0.04, 0.04, WOOD)
    rng = random.Random(7)
    for i in range(26):                                                         # the orange stall (Toro's cousin)
        s.ball((-1.3 + 0.2 * (i % 13) + rng.uniform(-0.03, 0.03), 2.4 + 0.25 * (i // 13), 0.98 + 0.05 * (i // 13)), (0.1,) * 3, ORANGE)
    for i in range(5):                                                          # fans
        a = -0.6 + 0.3 * i
        s.ball((0.55 + 0.18 * i, 2.35, 1.0), (0.14, 0.02, 0.12), (FLAMENCO, YELLOW, TILE_BLUE, MINT, PAPER)[i])
    for i in range(10):                                                         # the other stalls: melons, peppers, fish
        s.ball((-10.3 + 0.28 * i, 2.5, 1.0), (0.14, 0.14, 0.12), (0.4, 0.6, 0.2, 1))
        s.ball((7.7 + 0.28 * i, 2.5, 0.96), (0.1, 0.06, 0.06), (0.85, 0.1, 0.05, 1))
        s.ball((-19.3 + 0.28 * i, 2.5, 0.95), (0.13, 0.04, 0.05), (0.7, 0.75, 0.8, 1))
    s.build("Market")
    text("NARANJAS", (0.0, 1.85, 2.2), 0.25, PAPER)
    return solids + [(x - 1.6, x + 1.6, 2.0, 3.2) for x in (-18, -9, 0, 9)]


def shot_market(shot):
    """Morning, the market. Toro at his cousin's orange stall hands out gadgets: a fan that is a radio,
    and a very hard orange. Dog drops the orange on his foot."""
    market_set()
    shoppers = f2.make_citizens(6)
    for i, p in enumerate(shoppers):
        if i < 4:                                                               # browsing at the other stalls
            spot = V(((-9.6, -8.4, 8.4, 9.6)[i], 1.4, 0))
            shot.actor(p, K.person(at=spot, heading=HALF + 0.2 * math.sin(i),
                                   extra=lambda pose, t, i=i: arm(pose, "R", fwd=0.9 * pulse(t, 4 + 7 * i % 20, 8 + 7 * i % 20, 0.4), bend=0.5) or pose))
        else:                                                                   # strolling along the far end
            x0, d = (-34, 1) if i == 4 else (34, -1)
            path = Path([(0, x0, -2.4, 0), (40, x0 + d * 26, -2.4, 0)])
            shot.actor(p, K.person(path, extra=lambda pose, t, d=d: pose.update(heading=0.0 if d > 0 else PI) or pose))
    ines, toro, dog = make_ines(), make_toro(), make_dog()
    d_spot, i_spot = V((-0.6, 0.9, 0)), V((0.9, 0.9, 0))
    d_path = Path([(0, -9, 0.6, 0), (1.0, -9, 0.6, 0), (6.0, *d_spot.xyz), (60, *d_spot.xyz)])
    i_path = Path([(0, -10.2, 1.0, 0), (1.0, -10.2, 1.0, 0), (6.3, *i_spot.xyz), (60, *i_spot.xyz)])
    drop = 25.2

    def d_extra(pose, t):
        if t > 6.0:
            pose["heading"] = HALF
        hop = pulse(t, drop + 0.3, drop + 3.2, 0.2)
        pose["lift"] = 0.35 * abs(math.sin(9 * t)) * hop
        if hop:
            pose["heading"] = HALF + 0.5 * math.sin(6 * t)
        f1.turkey_present(pose, min(1.0, pulse(t, 19.5, drop, 0.3) + 0.6 * pulse(t, 11.6, 16.5, 0.3)))
        return pose

    shot.actor(dog, K.turkey_actor(d_path, seed=0.3, talk=talk("market", "DOG"), extra=d_extra,
                                   look=lambda t: (0.0, -0.5 * pulse(t, 19.5, 24.0, 0.3) + 0.4 * pulse(t, drop + 0.3, drop + 3, 0.2))))

    def i_extra(pose, t):
        if t > 6.3:
            pose["heading"] = HALF + 0.2
        fan = pulse(t, 28.5, 33.5, 0.3)
        arm(pose, "R", fwd=0.6 * fan, out=1.4 * fan + 0.2 * fan * math.sin(10 * t), bend=0.8 * fan)
        if fan:
            add_turn(pose, "Hips", roll=0.08 * math.sin(4 * t) * fan)
        return pose

    shot.actor(ines, K.person(i_path, extra=i_extra, talk=talk("market", "INES")))

    def t_act(pose, t):
        give = pulse(t, 10.6, 12.2, 0.3) + pulse(t, 18.6, 20.4, 0.3)
        arm(pose, "R", fwd=1.2 * give, out=0.2, bend=0.3 * give)
        add_turn(pose, "Spine", pitch=0.25 * give)
        shrug = pulse(t, 27.2, 28.8, 0.3)
        arm(pose, "L", fwd=0.4 * shrug, out=1.2 * shrug, bend=1.0 * shrug)
        return pose

    toro_at = V((0.0, 3.6, 0))
    shot.actor(toro, K.person(at=toro_at, heading=-HALF, talk=talk("market", "TORO"), extra=t_act))
    fan = fs.Set()
    for k in range(7):
        a = -0.9 + 0.3 * k
        fan.box((0.18 * math.sin(a), 0, 0.18 * math.cos(a)), (0.08, 0.01, 0.3), (FLAMENCO, YELLOW)[k % 2], a)
    fan_obj = fan.build("FanRadio")
    hand_t = toro_at + V((0.0, -0.9, 1.15))
    K.mover(shot, fan_obj, lambda t: (V((0.75, 2.35, 1.05)) if t < 10.0 else hand_t if t < 11.4 else
                                      hand_t.lerp(d_spot + V((0.2, 0.45, 0.85)), ramp(t, 11.4, 12.0)) if t < 16.6 else
                                      d_spot + V((0.4, 0.45, 1.05))), roll=lambda t: 0.0 if t < 12 else 0.3)
    orange = make_orange()
    K.mover(shot, orange, lambda t: (V((-0.5, 2.5, 1.05)) if t < 18.4 else hand_t if t < 19.8 else
                                     hand_t.lerp(d_spot + V((0.3, 0.4, 0.75)), ramp(t, 19.8, 20.4)) if t < drop else
                                     (d_spot + V((0.3, 0.4, 0.75))).lerp(d_spot + V((0.35, 0.25, 0.11)), ramp(t, drop, drop + 0.35) ** 2) if t < drop + 1.6 else
                                     d_spot + V((0.35, 0.25, 0.11)) + V((0.6 * ramp(t, drop + 0.35, drop + 1.6), 0, 0))))
    shot.camera(lambda t: V((-6.0 + 3.5 * ramp(t, 0, 6), -3.0, 1.9)), lambda t: V((-4.0 + 4.0 * ramp(t, 0, 6), 1.8, 1.2)), lens=24)
    shot.cut(6.0, 10.4, (-1.8, -2.6, 1.6), toro_at + V((0, 0, 1.8)), lens=34)
    shot.cut(10.4, 17.0, (1.6, -1.6, 1.4), V((0.0, 1.6, 1.3)), lens=34)
    shot.cut(17.0, 23.0, (-1.4, -1.2, 1.5), toro_at + V((-0.2, -0.6, 1.4)), lens=32)
    shot.cut(23.0, 28.0, (0.6, -2.2, 0.9), d_spot + V((0.2, 0.2, 0.6)), lens=32)
    shot.cut(28.0, 36.0, (-0.6, -2.8, 1.7), V((0.4, 1.6, 1.3)), lens=26)
    shot.label("VERY HARD ORANGE", d_spot + V((0.3, 0.4, 1.7)), 20.5, 24.0)


CART = V((10.0, 0.0, 0))
STOP_X = 2.0


def make_cart():
    """A two-wheeled hay cart, lying across the road (long side along Y). Origin on the road."""
    s = fs.Set()
    s.box((0, 0, 0.9), (1.8, 3.8, 0.12), WOOD)
    for k in (-1, 1):
        s.box((0.9 * k, 0, 1.25), (0.08, 3.8, 0.6), WOOD)
        s.stick((0.0, 1.95 * k, 0.6), (0.0, 2.05 * k, 0.6), 0.6, 0.6, WOOD, 16)
    s.box((0, 0, 1.6), (1.6, 3.6, 1.0), (0.88, 0.74, 0.36, 1))
    s.ball((0, 0, 2.1), (0.8, 1.7, 0.4), (0.92, 0.80, 0.42, 1))
    s.stick((0, -1.9, 0.9), (0, -3.6, 0.5), 0.05, 0.05, WOOD)
    return s.build("HayCart")


def shot_roadblock(shot):
    """La Mancha. A hay cart blocks the road; three magpies on top demand a toll. Toro gets off the scooter
    and charges: the cart spins off the road. The last magpie is knocked down by Dog's very hard orange."""
    mancha_set()
    for i, (x, y) in enumerate([(-20, 26), (-8, 30), (6, 31), (20, 28), (34, 24)]):
        windmill_sails(shot, x, y, rate=0.4 + 0.05 * i)
    stop = 5.0
    s_at = lambda t: V((STOP_X - 0.5 * max(stop - t, 0.0) ** 2, 0.8, 0.03 * abs(math.sin(9 * t)) * (t < stop)))
    scooter = make_scooter()
    K.mover(shot, scooter, s_at, 0.0, pitch=lambda t: -0.08 * pulse(t, stop - 0.5, stop + 0.4, 0.2))
    ines, toro, dog = make_ines(), make_toro(), make_dog()
    charge, hit = 16.8, 18.8
    cart = make_cart()
    K.mover(shot, cart, lambda t: CART if t < hit else CART + V((2.5 * ramp(t, hit, hit + 1.4), 7.0 * ramp(t, hit, hit + 1.4) ** 0.7, 0)),
            heading=lambda t: 1.6 * ramp(t, hit, hit + 1.4), roll=lambda t: -1.1 * ramp(t, hit + 0.4, hit + 1.4))

    def riders(name, seat, path, sit_until):
        where, hd = K.riding(s_at, 0.0, SCOOTER_SEATS[seat])
        sit = f2.seated(lambda pose, t: arm(pose, "R", fwd=1.2, bend=0.4) or arm(pose, "L", fwd=1.2, bend=0.4) or pose)

        def act(pose, t):
            if t < sit_until:
                pose = sit(pose, t)
                pose["at"] = where(t) - V((0, 0, 0.12))
                pose["heading"] = 0.0
            return pose
        return act

    # Ines stays at the handlebars until 22, then stands beside the scooter.
    i_path = Path([(0, STOP_X - 0.15, 0.8, 0), (22.0, STOP_X - 0.15, 0.8, 0), (23.0, STOP_X + 0.4, 2.2, 0), (60, STOP_X + 0.4, 2.2, 0)])
    i_sit = riders("INES", "driver", i_path, 22.0)
    shot.actor(ines, K.person(i_path, talk=talk("roadblock", "INES"),
                              extra=lambda pose, t: i_sit(pose, t) if t < 22.0 else (pose.update(heading=-0.2) or
                                                                                     arm(pose, "R", fwd=0.3, out=0.4, bend=1.6) or pose)))
    t_path = Path([(0, STOP_X - 0.62, 0.8, 0), (7.0, STOP_X - 0.62, 0.8, 0), (8.0, STOP_X - 0.4, 2.2, 0), (10.5, CART.x - 5.5, 1.0, 0),
                   (charge, CART.x - 5.5, 1.0, 0), (hit, CART.x - 1.3, 0.2, 0), (hit + 1.2, CART.x - 0.6, 0.0, 0), (60, CART.x - 0.6, 0.0, 0)])
    t_sit = riders("TORO", "pillion", t_path, 7.0)
    toro_cape(toro)

    def t_extra(pose, t):
        if t < 7.0:
            return t_sit(pose, t)
        pose["heading"] = 0.0 if t > 10.5 else t_path.heading(t)
        paw = pulse(t, 11.5, charge, 0.3)
        pose["Thigh_R"] = (-0.5 * paw * max(0.0, math.sin(7 * t)), 0, 0)
        add_turn(pose, "Spine", pitch=0.55 * pulse(t, 11.0, hit + 0.6, 0.3))
        add_turn(pose, "Head", pitch=0.35 * pulse(t, 11.0, hit + 0.6, 0.3))
        dust = pulse(t, hit + 2.0, 40, 0.5)
        arm(pose, "R", fwd=0.2 * dust, out=1.2 * dust, bend=0.4)
        return pose

    shot.actor(toro, K.person(t_path, talk=talk("roadblock", "TORO"), extra=t_extra))
    d_where, _ = K.riding(s_at, 0.0, SCOOTER_SEATS["sidecar"])
    throw_at = 26.0
    d_path = Path([(0, *d_where(0).xyz), (9.0, *d_where(9.0).xyz), (10.0, STOP_X + 1.4, -0.9, 0), (60, STOP_X + 1.4, -0.9, 0)])
    shot.actor(dog, K.turkey_actor(d_path, seed=0.5, talk=talk("roadblock", "DOG"),
                                   extra=lambda pose, t: (pose.update(at=d_where(t)) if t < 9.0 else None) or
                                   pose.update(heading=0.0 if t < 9.0 or t > 10.0 else d_path.heading(t)) or
                                   f1.turkey_present(pose, pulse(t, throw_at - 1.0, throw_at + 0.2, 0.2)) or pose))
    mags = make_magpies(3)
    tops = [CART + V((0, -1.2 + 1.2 * i, 2.35)) for i in range(3)]
    for i, m in enumerate(mags):
        top = tops[i]
        if i < 2:
            away = CART + V((14 + 4 * i, -12 + 22 * i, 0))
            land = CART + V((2.0, -3.0 + 6 * i, 0))

            def m_at(t, top=top, away=away, land=land):
                if t < hit:
                    return top
                if t < hit + 1.2:
                    k = ramp(t, hit, hit + 1.2)
                    return top.lerp(land, k) + V((0, 0, 2.0 * math.sin(PI * k)))
                return land.lerp(away, ramp(t, hit + 2.0, hit + 6.0))
        else:
            fall = throw_at + 1.2
            land = CART + V((1.2, 3.8, 0))

            def m_at(t, top=top, land=land, fall=fall):
                if t < hit:
                    return top
                if t < hit + 0.6:
                    return top + V((0, 0, -0.6 * ramp(t, hit, hit + 0.6)))                   # clings to the falling cart
                hang = V((CART.x + 1.6, CART.y + 4.6, 1.6))                                    # on the cart's upturned wheel
                if t < fall:
                    return top.lerp(hang, ramp(t, hit + 0.6, hit + 1.6))
                k = ramp(t, fall, fall + 0.6)
                return hang.lerp(land, k)

        def act(pose, t, i=i, m_at=m_at):
            pose["at"] = m_at(t)
            pose["heading"] = PI + 0.3 * (i - 1)
            if t < hit:
                shout = pulse(t, 5.5 + 2.5 * i, 8.0 + 2.5 * i, 0.3)
                arm(pose, "R", fwd=0.8, out=0.4 + 1.2 * shout, bend=0.6)
                arm(pose, "L", fwd=0.5, out=0.6, bend=1.2)
            elif i < 2:
                arm(pose, "R", fwd=0.3, out=1.9, bend=0.2)
                arm(pose, "L", fwd=0.3, out=1.9, bend=0.2)
                pose["heading"] = aim(pose["at"], CART + V((14 + 4 * i, -12 + 22 * i, 0)))
            else:
                k = pulse(t, hit + 0.6, throw_at + 1.2, 0.2)
                arm(pose, "R", fwd=0.2, out=2.0 * k, bend=0.3)
                arm(pose, "L", fwd=0.2, out=2.0 * k, bend=0.3)
                if t > throw_at + 1.8:
                    add_turn(pose, "Spine", pitch=-0.4)
                    pose["heading"] = PI + 1.2
            return pose

        shot.actor(m, K.person(at=top, extra=act, talk=talk("roadblock", "MAGPIE")))
    orange = make_orange()
    hang_at = V((CART.x + 1.6, CART.y + 4.6, 1.6 + 1.0))
    arc = throw(V((STOP_X + 1.6, -0.6, 1.0)), hang_at, throw_at, 1.2, height=1.6)
    K.mover(shot, orange, lambda t: V((STOP_X + 1.6, -0.6, 1.0)) if t < throw_at else arc(t) if t < throw_at + 1.2 else
            hang_at.lerp(hang_at + V((2.0, 1.0, -2.55)), ramp(t, throw_at + 1.2, throw_at + 2.0)))
    K.show(shot, orange, throw_at - 1.0)
    shot.poof(CART + V((-0.8, 0.0, 1.0)), hit, count=16, size=0.9, reach=3.0, colour=(0.92, 0.8, 0.42, 1))
    shot.poof(hang_at, throw_at + 1.2, count=8, size=0.4, reach=1.0, colour=YELLOW)
    shot.camera(lambda t: s_at(t) + V((-6.0, -6.0, 1.8)), lambda t: s_at(t) + V((3.0, 0, 1.0)), lens=28)
    shot.cut(5.0, 10.5, (STOP_X + 4.5, -3.8, 2.4), CART + V((0, 0, 2.6)), lens=32)
    shot.cut(10.5, 16.0, (CART.x - 3.0, -3.5, 1.6), lambda t: t_path.at(t) + V((0, 0, 1.6)), lens=34)
    shot.cut(16.0, 20.5, (CART.x - 5.0, -10.0, 3.0), CART + V((0, 1.5, 1.2)), lens=26)
    shot.cut(20.5, 23.0, (CART.x + 4.5, CART.y + 1.0, 2.0), hang_at, lens=34)
    shot.cut(23.0, 26.5, (STOP_X - 1.0, -4.0, 1.5), lambda t: V((STOP_X + 4.5, 1.0, 1.4)), lens=24)
    shot.cut(26.5, 31.0, (CART.x - 2.0, CART.y + 1.0, 1.4), CART + V((1.4, 3.8, 0.6)), lens=32)
    shot.cut(31.0, 36.0, (STOP_X + 3.0, -5.5, 1.6), V((STOP_X + 1.5, 0.6, 1.2)), lens=28)
    shot.label("TOLL ROAD", CART + V((0, -2.6, 3.6)), 6.0, 9.5)


PICNIC = V((0.0, -16.0, 0))


def shot_picnic(shot):
    """Lunch on a ridge, watching the big windmill. Bocadillos. Ines admits she is afraid of heights;
    Dog is afraid only of gravy. Through the binoculars: the magpies loading a balloon."""
    mancha_set(hideout=True)
    for i, (x, y) in enumerate([(-30, 30), (-18, 34), (18, 34), (30, 30), (42, 26)]):
        windmill_sails(shot, x, y, rate=0.4 + 0.05 * i)
    windmill_sails(shot, 0, 22, h=9.0, r=2.5, size=7.0, rate=0.25)
    s = fs.Set()
    px, py = PICNIC.x, PICNIC.y
    s.box((px, py, 0.02), (3.0, 2.2, 0.04), (0.85, 0.1, 0.12, 1))                # a red checked blanket
    for i in range(6):
        s.box((px - 1.25 + 0.5 * i, py, 0.045), (0.25, 2.2, 0.01), PAPER)
    s.stick((px - 3.0, py + 1.6, 0), (px - 3.0, py + 1.6, 2.2), 0.22, 0.16, (0.35, 0.25, 0.18, 1))   # olive tree
    for k, (dx, dy, dz) in enumerate(((0, 0, 2.8), (0.9, 0.3, 2.5), (-0.8, -0.2, 2.6), (0.2, 0.7, 3.2))):
        s.ball((px - 3.0 + dx, py + 1.6 + dy, dz), (1.1, 1.0, 0.7), (0.42, 0.52, 0.32, 1))
    s.box((px + 0.6, py + 0.5, 0.15), (0.6, 0.4, 0.25), WICKER)                  # basket
    s.ball((px + 0.6, py + 0.5, 0.3), (0.25, 0.15, 0.12), (0.9, 0.7, 0.4, 1))
    s.stick((px - 0.2, py + 0.7, 0.04), (px - 0.2, py + 0.7, 0.42), 0.07, 0.05, (0.2, 0.45, 0.2, 1))  # a bottle
    for x in (-0.8, 0.7):                                                          # two hay bales to sit on
        s.box((px + x, py - 0.5 - (0.0 if x > 0 else -0.2), 0.3), (0.9, 0.6, 0.6), (0.88, 0.74, 0.36, 1))
    s.build("Picnic")
    basket, envelope = make_balloon()
    basket.location = BALLOON
    mags = make_magpies(3)
    for i, m in enumerate(mags):
        a = V((-4.0 + 1.1 * i, 15.0, 0))
        bx, by = BALLOON.x - 1.0, BALLOON.y - 0.6 + 0.3 * i
        loop = Path([(0, *a.xyz), (2 + i, *a.xyz), (6 + i, bx, by, 0), (8 + i, bx, by, 0), (12 + i, *a.xyz), (16 + i, *a.xyz),
                     (20 + i, bx, by, 0), (22 + i, bx, by, 0), (26 + i, *a.xyz), (30 + i, *a.xyz), (34 + i, bx, by, 0), (60, bx, by, 0)])
        held(m, "Hand_R", (0.1, -0.78, MAG_SHOULDER - 0.15), (0.75, 0.65, 0.45, 1), (0.13, 0.11, 0.15))
        shot.actor(m, K.person(loop, waddle=0.15))
    ines, toro, dog = make_ines(), make_toro(), make_dog()
    sitting = lambda bite_at: f2.seated(lambda pose, t: arm(pose, "R", fwd=0.9 + 0.5 * max(pulse(t, b, b + 1.6, 0.3) for b in bite_at), bend=1.2 +
                                                            0.5 * max(pulse(t, b, b + 1.6, 0.3) for b in bite_at)) or pose)
    i_seat, t_seat = PICNIC + V((-0.8, -0.3, -0.42)), PICNIC + V((0.7, -0.5, -0.42))
    i_sit = sitting((3.0, 9.0, 30.0))

    def i_act(pose, t):
        pose = i_sit(pose, t)
        pose["heading"] = HALF - 0.3 - 0.5 * pulse(t, 12.0, 22.0, 0.5)
        add_turn(pose, "Head", pitch=0.3 * pulse(t, 13.0, 17.0, 0.5))
        return pose

    shot.actor(ines, K.person(at=i_seat, heading=HALF - 0.3, extra=i_act, talk=talk("picnic", "INES")))
    t_sit = sitting((1.0, 6.0, 26.0))

    def t_act(pose, t):
        pose = t_sit(pose, t)
        pose["heading"] = HALF + 0.4 - 0.4 * pulse(t, 25.0, 34.0, 0.5)
        pat = pulse(t, 19.0, 22.0, 0.4)
        arm(pose, "L", fwd=0.9 * pat, out=0.5 * pat, bend=0.4)
        return pose

    shot.actor(toro, K.person(at=t_seat, heading=HALF + 0.4, extra=t_act, talk=talk("picnic", "TORO")))
    d_at = PICNIC + V((0.2, 1.0, 0.0))
    binos = pulse
    shot.actor(dog, K.turkey_actor(at=d_at, heading=HALF, seed=0.3, talk=talk("picnic", "DOG"),
                                   extra=lambda pose, t: pose.update(heading=HALF if (t < 8.0 or t > 26.0) else -HALF + 0.4) or
                                   f1.turkey_present(pose, binos(t, 26.5, 36, 0.3)) or pose,
                                   look=lambda t: (0.0, 0.25 * binos(t, 26.5, 36, 0.3))))
    bino = fs.Set()
    for k in (-1, 1):
        bino.stick((0, 0.07 * k, 0), (0.18, 0.07 * k, 0), 0.05, 0.06, BLACK)
    b_obj = bino.build("Binoculars")
    K.mover(shot, b_obj, d_at + V((0.0, 0.42, 1.05)), HALF)
    K.show(shot, b_obj, 26.5)
    shot.camera(lambda t: PICNIC + V((1.5 * math.sin(0.1 * t), -7.0, 2.2)), (0, 18, 4.0), lens=28)
    shot.cut(6.0, 12.0, PICNIC + V((-2.4, 1.6, 1.3)), PICNIC + V((0.2, -0.4, 0.9)), lens=32)
    shot.cut(12.0, 18.0, PICNIC + V((-0.2, 1.8, 1.0)), i_seat + V((0, 0, 1.2)), lens=38)
    shot.cut(18.0, 26.0, PICNIC + V((2.2, 1.6, 1.2)), PICNIC + V((-0.2, -0.3, 0.9)), lens=32)
    shot.cut(26.0, 30.0, PICNIC + V((1.2, 3.4, 1.4)), d_at + V((0, 0.3, 1.0)), lens=36)
    shot.cut(30.0, 36.0, d_at + V((0, 1.0, 1.05)), BALLOON + V((-2, 0, 1.2)), lens=95)
    shot.label("THE BALLOON", BALLOON + V((0, 0, 10.5)), 30.5, 35.5)


def shot_pursuit(shot):
    """Over La Mancha. The balloon drifts toward Seville with Dog climbing the rope; El Buitre pecks at it.
    Below, Ines and Toro chase on the scooter. Dog hauls himself over the edge into the basket."""
    mancha_set()
    for i, (x, y) in enumerate([(-20, 26), (-8, 30), (6, 31), (20, 28), (34, 24)]):
        windmill_sails(shot, x, y, rate=0.4 + 0.05 * i)
    s = fs.Set()
    for k, (x, h) in enumerate(((150, 30), (160, 18), (140, 14), (172, 12), (128, 10))):    # Seville on the horizon
        s.box((x, 60 + 4 * k, h / 2), (5 if k == 0 else 14, 6, h), (ALBERO, WHITEWASH, (0.92, 0.80, 0.70, 1))[k % 3])
    s.build("SevilleFar")
    basket, envelope = make_balloon()
    bal_at = lambda t: V((-22 + 4.2 * t, 4.0, 13.0 + 0.08 * t + 0.4 * math.sin(0.7 * t)))
    K.mover(shot, basket, bal_at, roll=lambda t: 0.05 * math.sin(1.3 * t))
    b = make_buitre()
    into = 29.0

    def b_act(pose, t):
        pose["at"] = bal_at(t) + V((0.3, 0.3, 0.1))
        peck = pulse(t, 4.0, into, 0.4)
        pose["heading"] = -HALF + 0.4 * math.sin(0.6 * t)
        add_turn(pose, "Spine", pitch=0.8 * peck)
        add_turn(pose, "Neck", pitch=0.4 * peck * max(0.0, math.sin(6 * t)))
        arm(pose, "R", fwd=1.0 * peck, out=0.3, bend=0.4)
        arm(pose, "L", fwd=0.6, out=0.2, bend=1.4)                   # clutching the Pan
        if t > into:
            k = pulse(t, into, 40, 0.3)
            arm(pose, "R", fwd=0.4, out=1.9 * k, bend=0.2)
            add_turn(pose, "Spine", pitch=-0.3 * k)
        return pose

    shot.actor(b, K.person(at=(0, 0, 0), extra=b_act, talk=talk("pursuit", "BUITRE")))
    pan = make_pan()
    pan.scale = (0.55,) * 3
    K.mover(shot, pan, lambda t: bal_at(t) + V((0.45, 0.65, 1.15)), pitch=0.5)
    rope_top = lambda t: bal_at(t) + V((-0.2, -0.78, 0.6))
    rope_len = 3.2
    rope = fs.Set()
    rope.stick((0, 0, -rope_len), (0, 0, 0), 0.025, 0.025, (0.6, 0.45, 0.25, 1))
    r_obj = rope.build("Rope")
    K.mover(shot, r_obj, rope_top, roll=lambda t: 0.1 * math.sin(1.7 * t))
    climb = lambda t: 0.25 + 0.65 * ramp(t, 3.0, into - 1.0) - 0.2 * pulse(t, 13.0, 15.0, 0.4)

    def d_at(t):
        hang = rope_top(t) + V((0, 0, -rope_len + rope_len * climb(t) - 1.25))
        if t < into:
            return hang
        return hang.lerp(bal_at(t) + V((-0.3, -0.35, 0.95)), ramp(t, into, into + 1.2)) + V((0, 0, 0.8 * pulse(t, into, into + 1.2, 0.6)))

    dog = make_dog()
    shot.actor(dog, K.turkey_actor(at=(0, 0, 0), seed=0.4, talk=talk("pursuit", "DOG"),
                                   extra=lambda pose, t: pose.update(at=d_at(t), heading=HALF - 0.3 + 0.25 * math.sin(2 * t) if t < into else HALF + 0.3) or
                                   (f1.turkey_present(pose, 0.8 if t < into + 0.6 else 0.3) or pose),
                                   look=lambda t: (0.0, 0.5 * (1 - ramp(t, into, into + 1.0)))))
    s_at = lambda t: V((-30 + 4.25 * t, 0.8, 0.03 * abs(math.sin(9 * t))))
    scooter = make_scooter()
    K.mover(shot, scooter, s_at, 0.0)
    ines, toro = make_ines(), make_toro()
    for who, seat, name in ((ines, "driver", "INES"), (toro, "sidecar", "TORO")):
        where, hd = K.riding(s_at, 0.0, SCOOTER_SEATS[seat])
        lift = V((0, 0, 0.12 if seat == "driver" else -0.05))

        def act(pose, t, w=where, who=who, lift=lift, seat=seat):
            pose.update(at=w(t) - lift, heading=0.0)
            if seat == "driver":
                arm(pose, "R", fwd=1.2, bend=0.4)
                arm(pose, "L", fwd=1.2, bend=0.4)
            else:
                point = pulse(t, 6.0, 10.0, 0.3) + pulse(t, 22.0, 26.0, 0.3)
                arm(pose, "R", fwd=0.5 + 0.8 * point, out=0.3 + 0.9 * point, bend=0.2)
                add_turn(pose, "Head", pitch=-0.5 * point)
            return pose

        shot.actor(who, K.person(at=(0, 0, 0), talk=talk("pursuit", name), extra=f2.seated(act)))
    shot.camera(lambda t: bal_at(t) + V((-9.0, -14.0, -4.0)), lambda t: bal_at(t) + V((0, 0, -0.5)), lens=26)
    shot.cut(4.0, 9.0, lambda t: bal_at(t) + V((2.4, -3.4, -2.8)), lambda t: d_at(t) + V((0, 0, 1.2)), lens=30)
    shot.cut(9.0, 14.0, lambda t: s_at(t) + V((5.5, -4.5, 1.6)), lambda t: s_at(t) + V((0, 0, 1.1)), lens=30)
    shot.cut(14.0, 19.0, lambda t: bal_at(t) + V((1.6, -2.6, 1.6)), lambda t: bal_at(t) + V((0, -0.4, 0.4)), lens=30)
    shot.cut(19.0, 25.0, lambda t: s_at(t) + V((-7.0, -7.0, 2.5)), lambda t: s_at(t).lerp(bal_at(t), 0.4), lens=22)
    shot.cut(25.0, 31.0, lambda t: bal_at(t) + V((3.0, -4.6, -0.6)), lambda t: bal_at(t) + V((-0.2, -0.4, 0.2)), lens=28)
    shot.cut(31.0, 36.0, lambda t: bal_at(t) + V((10.0, -12.0, 1.0)), lambda t: bal_at(t) + V((30, 20, -6)), lens=24)
    shot.label("SEVILLE", (150, 60, 34), 32.0, 36.0)


# ================================================================= voices ==
VOICE = {
    "cold_open": ("Seville, night", [
        (0.4, "SFX", "Crickets. A distant guitar."),
        (1.4, "NARRATOR", "Seville. Home of the Golden Paella Pan."),
        (5.0, "NARRATOR", "Five hundred years old. Solid gold. Never once washed."),
        (10.8, "BUITRE", "Magnificent."),
        (14.0, "BUITRE", "Tomorrow, at the fiesta, it will be mine."),
        (18.6, "MAGPIE", "Ooh, shiny!"),
        (20.8, "BUITRE", "Quiet, you fools."),
    ]),
    "title": ("Title", [(0.3, "SFX", "Big brass sting into the spy theme, with castanets.")]),
    "tapas": ("Bar La Paellera", [
        (0.4, "SFX", "Door opens. Flamenco guitar, clapping."),
        (1.8, "NARRATOR", "Meanwhile, in a little tapas bar..."),
        (6.6, "TORO", "We are closed, senor. Unless you are the turkey."),
        (11.4, "DOG", "Agent Dog. I'm looking for a dancer."),
        (15.0, "INES", "*(castanets clack)* You found her."),
        (18.2, "INES", "Agent Ines. Undercover. Very under."),
        (21.8, "TORO", "Don Toro. Retired matador."),
    ]),
    "briefing": ("At the bar", [
        (0.4, "TORO", "*(whispering)* El Buitre is back in Seville."),
        (4.4, "INES", "The vulture. The greatest art thief in Spain."),
        (8.6, "TORO", "He wants the Golden Paella Pan. Tomorrow, at noon."),
        (13.2, "DOG", "Then tomorrow, we go to a fiesta."),
        (16.2, "INES", "Ole."),
    ]),
    "stakeout": ("The old town, night", [
        (0.4, "SFX", "Crickets. A distant guitar. Tiptoeing feet."),
        (1.4, "NARRATOR", "That night, in the old town, two agents waited."),
        (5.6, "INES", "*(whisper)* Here they come. Not a sound."),
        (8.6, "DOG", "*(whisper)* I am a shadow."),
        (12.0, "MAGPIE", "Psst. Have you got the key?"),
        (14.6, "MAGPIE", "I've got the key. You've got the note."),
        (17.2, "MAGPIE", "Big windmill. La Mancha. Don't lose it."),
        (20.4, "DOG", "*(sneezing)* Ah... ah... CHOO!"),
        (22.2, "MAGPIE", "Who's there?"),
        (23.4, "INES", "*(a big cat growl)* Rrrrowr."),
        (25.0, "MAGPIE", "Cat! Big cat! Run!"),
        (29.0, "DOG", "They dropped something."),
        (31.6, "DOG", "*(reading)* La Mancha. The big windmill."),
        (33.8, "INES", "So that's his nest."),
    ]),
    "market": ("The market", [
        (0.4, "SFX", "Market chatter. A guitar."),
        (1.0, "NARRATOR", "Next morning. The market."),
        (4.0, "TORO", "My friends! My cousin's stall. The best oranges in Seville."),
        (8.6, "INES", "We came for gadgets, not oranges."),
        (11.2, "TORO", "A fan. And inside, a radio."),
        (14.2, "DOG", "*(into the fan)* Testing. Dog to fan."),
        (16.8, "SFX", "Radio crackle."),
        (17.2, "INES", "Loud and clear."),
        (19.2, "TORO", "And for emergencies, this."),
        (21.4, "DOG", "It's an orange."),
        (22.8, "TORO", "It is a very hard orange."),
        (25.8, "DOG", "OW! My foot!"),
        (27.4, "TORO", "*(shrugging)* Very hard."),
        (29.0, "INES", "*(fanning herself)* I like this fan."),
        (31.6, "TORO", "Noon, at the plaza. Be ready."),
        (34.0, "DOG", "I'll bring the orange."),
    ]),
    "fiesta": ("The fiesta", [
        (0.3, "SFX", "Crowd, trumpets, castanets."),
        (1.5, "NARRATOR", "Noon. The Fiesta of the Golden Pan."),
        (6.0, "DOG", "*(earpiece)* Dog in position. Wearing a scarf."),
        (10.0, "INES", "*(dancing)* Ines on stage. Dancing. Obviously."),
        (14.0, "TORO", "Toro by the bull gate. Something smells of feathers."),
        (19.4, "DOG", "No sign of the vulture."),
        (23.0, "SFX", "A creak. The bull gate unlatches."),
    ]),
    "heist": ("The heist", [
        (0.4, "MAGPIE", "Now!"),
        (1.5, "SFX", "The gate bursts. Hooves thunder."),
        (3.0, "TORO", "The bulls! Someone opened the gate!"),
        (7.8, "BUITRE", "*(swooping)* Thank you for the lovely fiesta!"),
        (12.4, "INES", "Hey! Put that pan down!"),
        (16.4, "BUITRE", "Adios, amigos! Ha ha ha!"),
        (21.0, "DOG", "He's heading north!"),
        (24.4, "TORO", "And the bulls are heading for us. Run!"),
    ]),
    "bull_run": ("The old town", [
        (0.3, "SFX", "Hooves thunder. Screams."),
        (1.4, "DOG", "Why are we running WITH the bulls?"),
        (5.0, "INES", "Tradition!"),
        (8.4, "TORO", "Enough. Keep going. I know these boys."),
        (13.6, "TORO", "*(raising his cape)* Muchachos! Remember me?"),
        (17.6, "SFX", "Hooves skidding to a stop."),
        (19.8, "TORO", "Good boys. Now go home."),
        (23.0, "INES", "He is a legend."),
    ]),
    "road": ("La Mancha", [
        (0.3, "SFX", "A little scooter engine, straining."),
        (1.4, "NARRATOR", "The trail led north, to La Mancha."),
        (6.4, "DOG", "Can this thing go any faster?"),
        (9.6, "INES", "Only downhill. Hold on to your hat."),
        (13.0, "TORO", "*(squashed)* I am too old for scooters."),
    ]),
    "roadblock": ("The roadblock", [
        (0.3, "SFX", "Scooter. Brakes squeal."),
        (1.2, "DOG", "Look out! Hay cart!"),
        (3.4, "INES", "*(braking)* Hold on!"),
        (5.6, "MAGPIE", "Halt! This is a toll road!"),
        (8.2, "MAGPIE", "The toll is one golden pan. Oh wait, we have that."),
        (12.0, "MAGPIE", "Hee hee! Turn around!"),
        (13.4, "TORO", "Muchachos. I was a matador for thirty years."),
        (19.0, "SFX", "Crash. Hay everywhere."),
        (19.4, "MAGPIE", "Aaaah!"),
        (21.0, "TORO", "*(dusting off)* I was also the bull."),
        (23.0, "INES", "One magpie left, Dog."),
        (24.6, "DOG", "Very... hard... orange!"),
        (27.2, "SFX", "Bonk."),
        (27.6, "MAGPIE", "*(dazed)* Ooh. Shiny stars."),
        (30.0, "INES", "Nice throw."),
        (31.6, "DOG", "Told you. I brought the orange."),
        (34.0, "TORO", "To the windmills!"),
    ]),
    "windmills": ("The windmills", [
        (0.4, "SFX", "Wind. Creaking sails."),
        (1.8, "TORO", "Windmills. I fought one once."),
        (5.8, "DOG", "Who won?"),
        (8.0, "TORO", "*(sadly)* The windmill."),
        (11.4, "INES", "Look. The big one. And a balloon."),
        (15.0, "DOG", "That's no windmill. That's a hideout."),
    ]),
    "picnic": ("Lunch on the ridge", [
        (0.4, "SFX", "Wind. Birds. Sails creaking far away."),
        (1.2, "NARRATOR", "Lunch. Even spies must eat."),
        (3.8, "TORO", "Bocadillo? Ham, cheese, a little tomato."),
        (7.0, "DOG", "Magpies loading a balloon. No vulture yet."),
        (10.6, "INES", "*(quietly)* A balloon. I do not like balloons."),
        (14.0, "DOG", "Why not?"),
        (15.4, "INES", "I am afraid of heights. Do not tell anyone."),
        (19.2, "TORO", "*(patting her shoulder)* Everyone is afraid of something."),
        (22.6, "TORO", "Me, windmills."),
        (24.0, "DOG", "Me, gravy."),
        (25.4, "INES", "*(laughing)* Gravy?"),
        (27.0, "DOG", "*(binoculars up)* Long story. Wait, look!"),
        (29.8, "DOG", "There he is. The vulture."),
        (32.0, "INES", "Then we go. Now."),
        (34.0, "TORO", "*(standing)* Finish your bocadillo."),
    ]),
    "hideout": ("The hideout", [
        (0.4, "SFX", "Magpies chattering. Sails creaking."),
        (2.0, "BUITRE", "The Golden Pan. At last."),
        (6.4, "BUITRE", "Tonight I fly to my island, and cook the biggest paella in history."),
        (12.6, "MAGPIE", "Can we have some?"),
        (14.6, "BUITRE", "No."),
        (16.6, "MAGPIE", "*(sadly)* Aww."),
        (19.8, "INES", "*(whisper)* Toro, the magpies. I take the vulture."),
        (24.4, "DOG", "*(whisper)* And I take the snacks?"),
        (27.4, "INES", "*(whisper)* Dog."),
    ]),
    "ambush": ("The ambush", [
        (0.3, "INES", "Now!"),
        (1.2, "SFX", "Castanets rattle like a machine gun."),
        (3.8, "MAGPIE", "Ow! My ears!"),
        (7.6, "TORO", "*(charging)* Ole!"),
        (10.6, "SFX", "Magpies scatter, squawking."),
        (13.4, "BUITRE", "Too late! Up, up and away!"),
        (18.4, "DOG", "*(grabbing the rope)* Not without me!"),
        (21.6, "INES", "Dog! Hang on!"),
    ]),
    "pursuit": ("Over La Mancha", [
        (0.4, "SFX", "Wind. The burner roars. A scooter far below."),
        (1.0, "NARRATOR", "The balloon drifted south, back toward Seville."),
        (4.4, "BUITRE", "Get off my rope, turkey!"),
        (7.0, "DOG", "Make me, buzzard!"),
        (9.4, "TORO", "*(in the sidecar)* Faster, Ines!"),
        (11.4, "INES", "This is the fastest it goes!"),
        (13.0, "SFX", "The rope slips."),
        (14.0, "DOG", "Whoa! Whoa!"),
        (15.6, "BUITRE", "Peck, peck, peck!"),
        (17.6, "DOG", "*(climbing)* Not... the... face!"),
        (20.0, "INES", "The wind takes him to Seville. To the bell tower!"),
        (24.0, "TORO", "Ines. The bell tower is very high."),
        (26.8, "INES", "No time to be afraid."),
        (29.2, "DOG", "*(tumbling into the basket)* Room for one more?"),
        (31.4, "BUITRE", "*(groaning)* Oh, no."),
        (33.0, "NARRATOR", "Next stop: Seville."),
    ]),
    "balloon": ("Over Seville", [
        (0.4, "SFX", "Wind. The burner roars."),
        (2.0, "BUITRE", "Let go, turkey!"),
        (5.4, "DOG", "You let go, chicken!"),
        (8.8, "BUITRE", "I am a VULTURE!"),
        (12.8, "INES", "*(on the tower)* Dog! Over here!"),
        (16.2, "DOG", "Catch!"),
        (18.8, "TORO", "Allow me. Ole!"),
        (21.5, "SFX", "Pop! Air whistling out."),
        (23.6, "BUITRE", "Nooooo!"),
        (27.0, "SFX", "A big splash."),
    ]),
    "return": ("The plaza, after", [
        (0.4, "SFX", "Crowd cheering."),
        (1.8, "NARRATOR", "The Golden Pan was home in time for dinner."),
        (6.8, "BUITRE", "*(dripping)* I hate fiestas."),
        (10.6, "TORO", "You will love prison. The food is terrible."),
        (15.0, "MAGPIE", "Is there paella?"),
        (17.4, "TORO", "No."),
    ]),
    "medals": ("Medals", [
        (0.4, "SFX", "Trumpets. Cheering."),
        (1.8, "TORO", "For courage, for style, and for very good dancing."),
        (7.0, "INES", "Gracias, Don Toro."),
        (10.2, "DOG", "And one for the bull whisperer?"),
        (14.0, "INES", "*(pins a medal on Toro)* For you."),
        (17.0, "TORO", "*(sniffing)* I am not crying. It is the onions."),
        (21.2, "DOG", "Now, who's hungry?"),
    ]),
    "stinger": ("Stinger", [
        (0.6, "NARRATOR", "That night, the paella was magnificent."),
        (5.4, "DOG", "Best case ever."),
        (8.6, "MAGPIE", "*(at the window)* Ooh. Shiny!"),
        (11.0, "SFX", "A swipe and a flutter."),
        (12.4, "DOG", "Hey! My medal!"),
    ]),
    "credits": ("Credits", [(0.3, "SFX", "The spy theme, flamenco style, full blast.")]),
}

SOUND = [   # (shot, seconds into shot, effect, volume 0-1, length in seconds or None)
    ("cold_open", 0.0, "crickets", 0.3, 24), ("cold_open", 0.0, "guitar", 0.25, 9), ("cold_open", 3.0, "flap", 0.5, 6),
    ("cold_open", 9.0, "thud", 0.5, None), ("cold_open", 18.4, "squawk", 0.5, None), ("cold_open", 22.0, "whoosh", 0.4, None),
    ("title", 0.0, "sting", 0.7, None), ("title", 0.2, "castanets", 0.6, 2.0),
    ("tapas", 0.3, "door", 0.6, None), ("tapas", 0.0, "guitar", 0.4, 14.5), ("tapas", 0.0, "palmas", 0.35, 14.5),
    ("tapas", 0.8, "steps", 0.35, 5.5), ("tapas", 3.5, "castanets", 0.5, 2.0), ("tapas", 9.5, "castanets", 0.5, 2.0),
    ("tapas", 15.0, "castanets", 0.7, 1.0), ("tapas", 6.4, "squeak", 0.3, None),
    ("briefing", 0.0, "guitar", 0.15, 18), ("briefing", 16.0, "castanets", 0.5, 0.8),
    ("fiesta", 0.0, "crowd", 0.3, 28), ("fiesta", 0.3, "fanfare", 0.6, None), ("fiesta", 0.0, "castanets", 0.4, 22),
    ("fiesta", 0.0, "palmas", 0.3, 22), ("fiesta", 23.0, "creak", 0.7, None),
    ("heist", 0.0, "crowd", 0.3, 2), ("heist", 1.5, "crash", 0.7, None), ("heist", 1.6, "hooves", 0.8, 12),
    ("heist", 2.2, "crowd_panic", 0.5, 8), ("heist", 2.0, "scream", 0.4, 1.5), ("heist", 4.0, "flap", 0.6, 10),
    ("heist", 9.0, "whoosh", 0.7, None), ("heist", 12.6, "boing", 0.5, None), ("heist", 16.4, "flap", 0.3, 6),
    ("bull_run", 0.0, "hooves", 0.8, 17.6), ("bull_run", 0.0, "crowd_panic", 0.25, 12), ("bull_run", 13.4, "whoosh", 0.4, None),
    ("bull_run", 17.4, "skid", 0.6, None), ("bull_run", 18.4, "moo", 0.5, None), ("bull_run", 20.6, "moo", 0.4, None),
    ("road", 0.0, "scooter", 0.6, 16), ("road", 0.0, "wind", 0.25, 16), ("road", 3.0, "flap", 0.15, 10),
    ("windmills", 0.0, "wind", 0.4, 18), ("windmills", 0.0, "creak", 0.4, 3), ("windmills", 6.0, "creak", 0.4, 3),
    ("windmills", 12.0, "creak", 0.4, 3), ("windmills", 8.4, "slide", 0.3, 1.0),
    ("hideout", 0.0, "wind", 0.25, 30), ("hideout", 0.4, "squawk", 0.4, None), ("hideout", 3.0, "squawk", 0.3, None),
    ("hideout", 9.0, "squawk", 0.3, None), ("hideout", 0.0, "steps", 0.2, 22), ("hideout", 5.5, "sparkle", 0.4, 1.5),
    ("ambush", 0.8, "whoosh", 0.6, None), ("ambush", 1.2, "castanets", 0.9, 6.0), ("ambush", 7.4, "hooves", 0.5, 4),
    ("ambush", 8.0, "squawk", 0.6, None), ("ambush", 9.0, "squawk", 0.6, None), ("ambush", 10.6, "flap", 0.6, 3),
    ("ambush", 14.0, "snap", 0.5, None), ("ambush", 14.6, "burner", 0.7, 3), ("ambush", 18.2, "boing", 0.5, None),
    ("balloon", 0.0, "wind", 0.4, 30), ("balloon", 0.4, "burner", 0.6, 2.5), ("balloon", 8.6, "burner", 0.5, 1.5),
    ("balloon", 16.4, "whoosh", 0.6, None), ("balloon", 18.0, "boing", 0.4, None), ("balloon", 21.5, "pop", 0.9, None),
    ("balloon", 21.7, "deflate", 0.6, 3.0), ("balloon", 22.0, "fall", 0.5, 4.5), ("balloon", 27.0, "splash", 0.9, 3),
    ("return", 0.0, "crowd", 0.3, 20), ("return", 0.4, "cheer", 0.6, 3), ("return", 6.6, "drip", 0.5, 3),
    ("medals", 0.0, "crowd", 0.3, 24), ("medals", 0.4, "fanfare", 0.6, None), ("medals", 6.2, "chime", 0.5, None),
    ("medals", 11.2, "chime", 0.5, None), ("medals", 15.0, "chime", 0.5, None), ("medals", 19.0, "cheer", 0.7, 3),
    ("medals", 19.0, "fireworks", 0.4, 4),
    ("stinger", 0.0, "guitar", 0.2, 16), ("stinger", 9.8, "flap", 0.5, 1.5), ("stinger", 11.0, "whoosh", 0.6, None),
    ("credits", 0.0, "castanets", 0.3, 24),
    ("stakeout", 0.0, "crickets", 0.3, 36), ("stakeout", 0.0, "guitar", 0.1, 36), ("stakeout", 0.5, "steps", 0.15, 11),
    ("stakeout", 20.4, "sniff", 0.4, 0.6), ("stakeout", 21.0, "whoosh", 0.5, None), ("stakeout", 25.0, "squawk", 0.6, None),
    ("stakeout", 25.6, "squawk", 0.5, None), ("stakeout", 25.4, "steps", 0.35, 3), ("stakeout", 25.7, "flap", 0.3, 1.0),
    ("market", 0.0, "crowd", 0.25, 36), ("market", 0.0, "guitar", 0.15, 36), ("market", 0.0, "steps", 0.2, 6),
    ("market", 16.8, "radio_static", 0.4, 1.2), ("market", 25.4, "bonk", 0.7, None), ("market", 29.0, "castanets", 0.4, 4),
    ("roadblock", 0.0, "scooter", 0.6, 5), ("roadblock", 3.4, "brakes", 0.6, None), ("roadblock", 0.0, "wind", 0.25, 36),
    ("roadblock", 5.6, "squawk", 0.4, None), ("roadblock", 8.2, "squawk", 0.4, None), ("roadblock", 12.0, "squawk", 0.4, None),
    ("roadblock", 16.8, "hooves", 0.6, 2.0), ("roadblock", 18.8, "crash", 0.8, None), ("roadblock", 19.2, "squawk", 0.6, None),
    ("roadblock", 19.6, "squawk", 0.5, None), ("roadblock", 26.0, "whoosh", 0.5, None), ("roadblock", 27.2, "bonk", 0.7, None),
    ("roadblock", 27.4, "sparkle", 0.3, 1.5), ("roadblock", 28.0, "thud", 0.4, None),
    ("picnic", 0.0, "wind", 0.2, 36), ("picnic", 0.0, "birds", 0.2, 36), ("picnic", 4.0, "creak", 0.25, 3),
    ("picnic", 18.0, "creak", 0.25, 3), ("picnic", 30.0, "squawk", 0.2, None),
    ("pursuit", 0.0, "wind", 0.4, 36), ("pursuit", 0.4, "burner", 0.5, 2.5), ("pursuit", 0.0, "scooter", 0.3, 36),
    ("pursuit", 13.0, "whoosh", 0.5, None), ("pursuit", 20.0, "burner", 0.4, 2.0), ("pursuit", 29.6, "thud", 0.5, None),
]
