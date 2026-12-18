"""model.py -- the Pet Gallery of "Gimkit: The Movie": 100 display pets (ten body plans x ten
designed variants), built with the petkit clay-sculpt approach of models/pets.

    pet = build_gallery_pet(37, location=(x, y, z), rotation_z=0.4)   # index 0..99
    set_idle(pet, head_tilt=0.5, tail=-0.3, blink=1.0)                # small idle controls
    idle(pet, t_seconds)                                              # or a ready-made idle

index = row * 10 + column; row = body plan (PLANS), column = variant.  Indices HERO (0, 11, 22)
are the three story pets and return the real hero rigs of models/pets (Finx, Dagon, Axolotl).
Every pet sits on z = 0, faces +X, +Y is its left.  One mesh object per pet, four shared
materials, about 1 500 triangles each.  See README.md.
"""
import os
import sys
import math
import importlib.util
import numpy as np
import bpy

_HERE = os.path.dirname(os.path.abspath(__file__))
_PETS = os.path.join(os.path.dirname(_HERE), 'pets')
if _PETS not in sys.path:
    sys.path.append(_PETS)
import petkit as K                                   # noqa: E402
from petkit import Sculpt, srgb, smoothstep, unit    # noqa: E402

PLANS = ('fox', 'dragon', 'axolotl', 'cat', 'bird', 'turtle', 'bunny', 'fish', 'bat', 'frog')
HERO = {0: 'finx', 11: 'dagon', 22: 'axolotl'}
_CACHE = {}
_HEROMOD = [None]
H_GRID = 0.0045
TRIS = 1500


# ----------------------------------------------------------------------------- variants
# (name, base, belly, accent, mark, patterns, eye style, eye colour, height, features)
def _V(*rows):
    return [dict(name=r[0], base=r[1], belly=r[2], acc=r[3], mark=r[4], pat=r[5].split(), eyes=r[6],
                 eyecol=r[7], size=r[8], f=r[9] if len(r) > 9 else {}) for r in rows]


VARIANTS = {
    'fox': _V(
        ('Finx', '#e8742c', '#fff1dc', '#e8742c', '#3a2a26', 'socks tip', 'round', '#3f8f5a', 0.50),
        ('Ember', '#d9582a', '#fbead2', '#d9582a', '#3b2520', 'socks tip', 'round', '#c98a1c', 0.46, dict(ear=0.12)),
        ('Frost', '#eef3f7', '#ffffff', '#cfe0ee', '#a9c3d9', 'tip grad', 'sparkle', '#4aa3d8', 0.40, dict(ear=0.07, fluff=1.25)),
        ('Fennec', '#e9c58d', '#fff6e2', '#e9c58d', '#b98a52', 'tip', 'bead', '#2b1d16', 0.36, dict(ear=0.20, earw=1.35, fluff=0.8)),
        ('Silver', '#5c6470', '#d9dde3', '#5c6470', '#23262c', 'socks tip saddle', 'slit', '#e0b63a', 0.48, dict(ear=0.13)),
        ('Kitsune', '#f3dfae', '#fffaf0', '#f3dfae', '#c8402f', 'mask tip', 'happy', '#c8402f', 0.47, dict(ear=0.14, tails=3)),
        ('Maple', '#e08a2e', '#fdeccf', '#e08a2e', '#a8401f', 'stripes tip', 'round', '#6a4a1f', 0.44, dict(ear=0.11, fluff=1.15)),
        ('Dusk', '#5b4a8c', '#d9cff2', '#5b4a8c', '#f2d36b', 'spots tip', 'sparkle', '#f2d36b', 0.45, dict(ear=0.15)),
        ('Mint', '#62c2a8', '#eafff6', '#62c2a8', '#2f7f74', 'socks tip', 'sleepy', '#2f5f7f', 0.42, dict(ear=0.10, fluff=1.3)),
        ('Cocoa', '#8a5a3c', '#ecd6b8', '#8a5a3c', '#3d2418', 'mask socks', 'round', '#3d2418', 0.52, dict(ear=0.09, earw=1.2, fluff=0.9))),
    'dragon': _V(
        ('Cinder', '#c8452f', '#f4c56a', '#8f2a22', '#6e1f1a', 'plate', 'slit', '#f2c230', 0.50, dict(horn='two', wing=1.0, tip='spade')),
        ('Dagon', '#4fae5a', '#f2e6a8', '#2f7f45', '#2f7f45', 'plate', 'round', '#f2c230', 0.50),
        ('Glacier', '#7fc4e6', '#f1fbff', '#3f86b8', '#ffffff', 'plate spots', 'sparkle', '#2a5fa8', 0.44, dict(horn='crown', wing=0.8, tip='club')),
        ('Plum', '#8a55b8', '#f0c9e8', '#5a2f8a', '#5a2f8a', 'plate', 'sleepy', '#f0a0c8', 0.42, dict(horn='curl', wing=0.7, tip='spade')),
        ('Brass', '#c99a3a', '#fbeeb8', '#8a6420', '#6a4a16', 'plate stripes', 'slit', '#3f9a7a', 0.54, dict(horn='two', wing=1.25, tip='club', spikes=5)),
        ('Rhino', '#7c8a94', '#dfe5e8', '#4c5860', '#3c464e', 'plate saddle', 'bead', '#1c1c20', 0.48, dict(horn='one', wing=0.55, tip='club', spikes=0)),
        ('Coral', '#f08a72', '#fff0d8', '#d85a6a', '#d85a6a', 'plate spots', 'happy', '#7a2f3a', 0.38, dict(horn='none', wing=0.9, tip='spade', frill=1.5)),
        ('Night', '#2f3558', '#8f9ad8', '#5a4fd0', '#7fe0f0', 'plate spots', 'sparkle', '#7fe0f0', 0.50, dict(horn='curl', wing=1.3, tip='flame')),
        ('Moss', '#7a9a4a', '#e4e8b0', '#4a6a2a', '#4a6a2a', 'plate stripes', 'round', '#c8641c', 0.46, dict(horn='crown', wing=0.6, tip='spade', spikes=6)),
        ('Sunny', '#f2c53a', '#fff7d0', '#e8852a', '#e8852a', 'plate grad', 'round', '#3a7fc8', 0.40, dict(horn='two', wing=1.1, tip='flame', spikes=3))),
    'axolotl': _V(
        ('Bubblegum', '#f4a6c0', '#ffe3ec', '#e0507a', '#e0507a', 'none', 'bead', '#1c1418', 0.26, dict(gill=1.0)),
        ('Goldie', '#f0cf6a', '#fff6cf', '#e89a2a', '#c87a1a', 'spots', 'bead', '#1c1418', 0.24, dict(gill=0.8)),
        ('Axolotl', '#f6b5c8', '#ffe8ef', '#e45a86', '#e45a86', 'none', 'bead', '#1c1418', 0.27),
        ('Lagoon', '#6ac0d8', '#e6fbff', '#2a7fb0', '#2a7fb0', 'grad', 'sparkle', '#18406a', 0.25, dict(gill=1.3)),
        ('Pebble', '#6a6258', '#b8ae9c', '#c8503a', '#3a342c', 'spots', 'bead', '#0c0c0c', 0.28, dict(gill=0.9, crest=1.4)),
        ('Lilac', '#b9a0e6', '#f1e8ff', '#7a50c8', '#7a50c8', 'stripes', 'happy', '#3a2060', 0.23, dict(gill=1.15)),
        ('Minty', '#9fe0c0', '#f0fff6', '#f07f9a', '#3aa080', 'spots', 'sparkle', '#2a6a5a', 0.24, dict(gill=1.4)),
        ('Snow', '#f6f3ee', '#ffffff', '#f08aa0', '#e8d8d0', 'none', 'round', '#d83a5a', 0.27, dict(gill=1.1, crest=0.7)),
        ('Peach', '#f7b98a', '#fff0dc', '#e8683a', '#e8683a', 'spots grad', 'sleepy', '#5a2a1a', 0.30, dict(gill=0.7)),
        ('Abyss', '#2a2a3c', '#5a5a80', '#50e0c8', '#50e0c8', 'spots', 'sparkle', '#50e0c8', 0.26, dict(gill=1.25, crest=1.5))),
    'cat': _V(
        ('Marmalade', '#e8943a', '#fff1d6', '#e8943a', '#b85e1c', 'stripes', 'slit', '#4f9a3a', 0.46, dict()),
        ('Tux', '#2c2c34', '#f6f4f0', '#2c2c34', '#f6f4f0', 'tux socksw', 'round', '#e0b83a', 0.47, dict(tail='long')),
        ('Siam', '#efe2c8', '#f8f0e0', '#efe2c8', '#5a4034', 'points', 'slit', '#4a9ad8', 0.48, dict(tail='long', ear=1.2)),
        ('Smoke', '#8a93a0', '#c8ced6', '#8a93a0', '#5a6270', 'none', 'sleepy', '#e09a2a', 0.50, dict(tail='fluffy', fat=1.15)),
        ('Calico', '#f4efe6', '#ffffff', '#f4efe6', '#e08a30', 'calico', 'round', '#5a9a4a', 0.44, dict()),
        ('Fold', '#c9b294', '#f2e8d6', '#c9b294', '#8a6f52', 'stripes', 'sparkle', '#c8862a', 0.42, dict(ears='fold', fat=1.1)),
        ('Midnight', '#22222a', '#34343e', '#22222a', '#f2d36b', 'none', 'slit', '#f2d36b', 0.45, dict(tail='long', ear=1.15)),
        ('Lynxie', '#c8a070', '#f6ead4', '#c8a070', '#4a3424', 'spots eartip', 'round', '#b8862a', 0.52, dict(ears='tuft', tail='bob')),
        ('Berry', '#e88aa8', '#ffe6ee', '#e88aa8', '#c04a78', 'stripes socksw', 'happy', '#7a2a4a', 0.40, dict(tail='fluffy')),
        ('Patch', '#f2f0ea', '#ffffff', '#f2f0ea', '#3a3a44', 'patch tip', 'round', '#3f8fc8', 0.44, dict(tail='long'))),
    'bird': _V(
        ('Chick', '#f6d24a', '#fff3b0', '#f0b030', '#e09a20', 'none', 'bead', '#1c1410', 0.34, dict(crest='tuft', beak='short')),
        ('Hoot', '#9a7450', '#ecd9b8', '#6a4a30', '#5a3c26', 'spots', 'round', '#f0b030', 0.46, dict(crest='horns', beak='hook')),
        ('Robin', '#7a6a5a', '#e8502a', '#5a4a3e', '#5a4a3e', 'none', 'bead', '#1c1410', 0.36, dict(beak='short')),
        ('Tookie', '#26262e', '#fff6d8', '#26262e', '#f0a020', 'none', 'round', '#3a9ad8', 0.48, dict(beak='long', horn='#f08a1c')),
        ('Jay', '#3f86d8', '#f2f6fa', '#2a5aa8', '#1c2c5a', 'stripes', 'round', '#1c1410', 0.42, dict(crest='tuft', beak='short')),
        ('Puddle', '#f4f2ea', '#ffffff', '#e6e2d6', '#d8d2c0', 'none', 'happy', '#1c1410', 0.40, dict(beak='flat', horn='#f0902a')),
        ('Pingu', '#2c3444', '#f8f6ee', '#2c3444', '#f0b030', 'none', 'bead', '#1c1410', 0.44, dict(beak='short', tall=1.15)),
        ('Flamie', '#f48aa0', '#ffd6de', '#e85a80', '#e85a80', 'grad', 'sleepy', '#3a1c24', 0.50, dict(beak='hook', crest='tuft', horn='#3a2a2a')),
        ('Kiwi', '#8a9a3a', '#e8eeb0', '#5a6a20', '#c83a2a', 'spots', 'sparkle', '#c83a2a', 0.38, dict(crest='horns', beak='hook')),
        ('Snowl', '#f2f4f6', '#ffffff', '#c8d0d8', '#5a6470', 'spots', 'slit', '#f0c020', 0.47, dict(crest='horns', beak='hook', horn='#4a4a52'))),
    'turtle': _V(
        ('Shelly', '#7ab85a', '#f0e8a8', '#4a8a3a', '#356a2a', 'scutes', 'round', '#3a2a1a', 0.26, dict()),
        ('Sandy', '#d8b878', '#f8ecc8', '#b8864a', '#8a6030', 'scutes', 'happy', '#3a2a1a', 0.24, dict(sh=0.8)),
        ('Spike', '#5a9a7a', '#e6f0c8', '#8a5a3a', '#5a3a24', 'scutes', 'slit', '#e0a020', 0.30, dict(shell='spikes')),
        ('Blossom', '#8ac8a0', '#f6f6d8', '#e88aa8', '#c85a80', 'scutes', 'sparkle', '#5a2a4a', 0.25, dict(shell='flower', sh=1.1)),
        ('Mossback', '#6a7a4a', '#d8d8a8', '#5a4a32', '#3a3020', 'scutes', 'sleepy', '#2a2014', 0.32, dict(shell='moss', sh=1.15)),
        ('Azure', '#5ab0d8', '#eefaff', '#2a6ab0', '#1c4a8a', 'scutes', 'round', '#1c2c4a', 0.26, dict(shell='ridge')),
        ('Ruby', '#e8785a', '#ffeccc', '#b03a3a', '#7a2424', 'scutes', 'bead', '#1c1010', 0.23, dict(sh=1.25)),
        ('Domino', '#3a3a44', '#d8d8d8', '#f2f0ea', '#2a2a32', 'scutes', 'round', '#e0b020', 0.27, dict(shell='ridge', sh=0.9)),
        ('Honey', '#e8c04a', '#fff6c8', '#c8782a', '#8a4a1a', 'scutes', 'sparkle', '#5a3414', 0.25, dict(shell='spikes', sh=0.9)),
        ('Violet', '#a88ad8', '#f2eaff', '#6a4ab0', '#f0d86a', 'scutes spots', 'happy', '#3a2a5a', 0.28, dict(shell='flower'))),
    'bunny': _V(
        ('Clover', '#f4f0e8', '#ffffff', '#f4f0e8', '#f0a8b8', 'none', 'round', '#5a3a2a', 0.50, dict(ears='up')),
        ('Biscuit', '#d8a870', '#f8ecd8', '#d8a870', '#a87844', 'tux', 'bead', '#2a1c14', 0.38, dict(ears='lop', fat=1.12)),
        ('Dutch', '#3c3c46', '#f6f4f0', '#3c3c46', '#f6f4f0', 'tux socksw', 'round', '#3a2a1a', 0.48, dict(ears='up')),
        ('Flop', '#b8bcc6', '#eef0f4', '#b8bcc6', '#8a90a0', 'patch', 'sleepy', '#3a4a6a', 0.40, dict(ears='bent')),
        ('Hazel', '#a8744a', '#ecd8be', '#a8744a', '#5a3a22', 'eartip tip', 'sparkle', '#5a3a22', 0.52, dict(ears='up', ear=1.2)),
        ('Petal', '#f6c0d0', '#fff0f4', '#f6c0d0', '#e87a9a', 'spots', 'happy', '#8a2a4a', 0.36, dict(ears='lop')),
        ('Pika', '#e8d08a', '#fff6d8', '#e8d08a', '#b89a4a', 'none', 'bead', '#2a2014', 0.30, dict(ears='short', fat=1.2)),
        ('Storm', '#5a6a8a', '#d8e0f0', '#5a6a8a', '#2a344a', 'saddle eartip', 'slit', '#e0c040', 0.50, dict(ears='bent', ear=1.15)),
        ('Sprout', '#a8d88a', '#f2ffe0', '#a8d88a', '#5aa04a', 'eartip socks', 'sparkle', '#2a5a2a', 0.42, dict(ears='up', ear=0.8)),
        ('Domino', '#f6f4f0', '#ffffff', '#f6f4f0', '#2c2c34', 'spots eartip', 'round', '#2c2c34', 0.46, dict(ears='lop', ear=1.2))),
    'fish': _V(
        ('Goldfin', '#f08a2a', '#ffe0a8', '#f8b84a', '#e85a1c', 'grad', 'round', '#1c1410', 0.34, dict(tail='fan')),
        ('Clown', '#f0702a', '#ffffff', '#f0702a', '#ffffff', 'bands', 'round', '#1c1410', 0.30, dict(tail='round')),
        ('Puff', '#e8d88a', '#fffbe0', '#c8a84a', '#8a6a2a', 'spots', 'sparkle', '#2a5a8a', 0.36, dict(body='puffer', tail='round')),
        ('Betta', '#4a4ad0', '#a8a8f8', '#c83aa8', '#2a2a8a', 'grad', 'slit', '#f0c020', 0.40, dict(tail='veil', dorsal='sail')),
        ('Angler', '#3a4a5a', '#7a8a9a', '#2a3644', '#f8e070', 'spots', 'bead', '#f8e070', 0.36, dict(body='puffer', lure=1, tail='round')),
        ('Koi', '#f6f2ea', '#ffffff', '#f6f2ea', '#e8502a', 'calico', 'round', '#1c1410', 0.34, dict(tail='fork', long=1.2)),
        ('Tang', '#2a6ad8', '#f8d840', '#f8d840', '#1c1c3a', 'saddle', 'round', '#1c1410', 0.36, dict(tail='fork', dorsal='sail')),
        ('Guppy', '#8ad8c8', '#f0fff8', '#f07ac0', '#f07ac0', 'spots', 'sparkle', '#2a4a6a', 0.26, dict(tail='veil')),
        ('Sharky', '#7a8a9a', '#f0f2f4', '#5a6a7a', '#4a5866', 'none', 'bead', '#101014', 0.38, dict(tail='fork', dorsal='shark', long=1.25)),
        ('Rainbow', '#e85a6a', '#f8d86a', '#5ab0e8', '#8a5ad8', 'bands grad', 'happy', '#2a1c3a', 0.32, dict(tail='fan', dorsal='sail'))),
    'bat': _V(
        ('Velvet', '#5a4a6a', '#b8a8c8', '#3a2c48', '#e89ab0', 'none', 'round', '#2a1c14', 0.42, dict()),
        ('Cocoa', '#7a5238', '#e8cfa8', '#4a2e1e', '#f0b0a0', 'none', 'bead', '#1c1410', 0.38, dict(ear=0.8)),
        ('Flying Fox', '#e08a3a', '#f8e0b8', '#3a2a26', '#3a2a26', 'mask', 'round', '#5a3a1a', 0.48, dict(ear=0.7, snout=1.5)),
        ('Ghost', '#f0f0f4', '#ffffff', '#c8c8d8', '#f0a8c0', 'none', 'sparkle', '#d83a5a', 0.40, dict(ear=1.2)),
        ('Midnight', '#2a2c44', '#6a6ea8', '#4a3a8a', '#f2d36b', 'spots', 'slit', '#f2d36b', 0.44, dict(ear=1.1, wing=1.2)),
        ('Peachy', '#f4b89a', '#fff0e0', '#e8806a', '#e8806a', 'none', 'happy', '#5a2a1a', 0.34, dict(ear=1.3, wing=0.8)),
        ('Moth', '#c8c0a0', '#f4f0dc', '#8a7a5a', '#5a4a34', 'stripes', 'bead', '#1c1410', 0.40, dict(ear=0.9, fluff=1.3)),
        ('Berry', '#b84a7a', '#f8c8dc', '#7a2a5a', '#7a2a5a', 'none', 'sleepy', '#3a1430', 0.38, dict(ear=1.0, wing=1.1)),
        ('Honey', '#e8c060', '#fff4c8', '#a87a2a', '#5a3a14', 'stripes', 'round', '#3a2410', 0.36, dict(ear=0.75, fluff=1.3)),
        ('Teal', '#3a9a9a', '#c8f0e8', '#1c5a6a', '#1c5a6a', 'spots', 'sparkle', '#f0e080', 0.44, dict(ear=1.25, wing=1.15))),
    'frog': _V(
        ('Lily', '#6ac04a', '#f0f4b8', '#4a9a34', '#3a7a2a', 'none', 'round', '#e0a020', 0.26, dict()),
        ('Dart', '#2a7ad8', '#8ac0f8', '#1c1c2a', '#1c1c2a', 'spots', 'bead', '#101014', 0.22, dict()),
        ('Prince', '#8ac85a', '#f6f6c0', '#5a9a3a', '#5a9a3a', 'none', 'sparkle', '#c8641c', 0.28, dict(crown=1)),
        ('Tomato', '#e8502a', '#f8d0a8', '#b83a1c', '#8a2a14', 'none', 'round', '#f0c020', 0.27, dict(fat=1.2)),
        ('Tree', '#9ad84a', '#fff8d0', '#e8642a', '#e8642a', 'stripes pads', 'slit', '#e8402a', 0.25, dict(crest=1)),
        ('Mud', '#8a7a52', '#e0d8b0', '#5a4e30', '#4a3e24', 'spots', 'sleepy', '#3a2a14', 0.30, dict(fat=1.25, horn=1)),
        ('Glass', '#b8e8a8', '#f4fff0', '#8ad0a0', '#f0f0f0', 'grad', 'sparkle', '#f0f0f0', 0.22, dict()),
        ('Bumble', '#f0c82a', '#fff6c0', '#2a2a2a', '#2a2a2a', 'stripes', 'round', '#1c1c1c', 0.24, dict()),
        ('Plum', '#8a5ab8', '#e8d0f8', '#5a2a8a', '#f0a0c8', 'spots pads', 'happy', '#3a1c5a', 0.26, dict(crest=1)),
        ('Snowdrop', '#e8f4f8', '#ffffff', '#a8d0e8', '#7ab0d8', 'spots', 'round', '#3a6aa8', 0.25, dict(tad=1))),
}


def pet_info(index):
    """(plan, variant name) of a gallery index 0..99."""
    plan = PLANS[index // 10]
    return plan, VARIANTS[plan][index % 10]['name']


# ----------------------------------------------------------------------------- body plans
def _legs(sc, fx=0.075, fy=0.055, top=0.15, r=0.03, toes=True, hind=True, fat=1.0):
    sc.cone((fx - 0.005, fy, top), (fx + 0.025, fy + 0.005, 0.03), r * 1.07, r * 0.93, group='leg')
    sc.ell((fx + 0.04, fy + 0.005, 0.02), (0.04, 0.031, 0.02), group='paw', k=0.012)
    if toes:
        for dy in (-0.017, 0.0, 0.017):
            sc.ell((fx + 0.072, fy + 0.005 + dy, 0.014), (0.014, 0.0105, 0.013), group='paw', k=0.004)
    if hind:
        sc.ell((-0.03, 0.085 * fat, 0.075), (0.075, 0.05, 0.07), group='body')
        sc.ell((0.05, 0.105 * fat, 0.018), (0.055, 0.028, 0.018), group='paw', k=0.012)
        for dy in (-0.015, 0.0, 0.015):
            sc.ell((0.098, 0.105 * fat + dy, 0.013), (0.013, 0.0095, 0.012), group='paw', k=0.004)


def plan_fox(sc, f):
    eh, ew, tf = f.get('ear', 0.13), f.get('earw', 1.0), f.get('fluff', 1.0)
    sc.ell((-0.02, 0, 0.12), (0.12, 0.10, 0.12)); sc.ell((0.04, 0, 0.17), (0.085, 0.085, 0.10))
    sc.ell((0.07, 0, 0.33), (0.105, 0.115, 0.095), group='head')
    sc.cone((0.06, 0.08, 0.31), (0.02, 0.155, 0.275), 0.04, 0.008, group='head')
    sc.cone((0.06, 0.07, 0.29), (0.035, 0.13, 0.245), 0.035, 0.008, group='head')
    sc.cone((0.13, 0, 0.315), (0.205, 0, 0.30), 0.05, 0.022, group='muzzle')
    sc.cone((0.05, 0.065, 0.40), (0.035, 0.065 + 0.035 * ew, 0.40 + eh), 0.048 * ew, 0.008, group='ear', flat=((1, 0, 0), 2.0))
    _legs(sc)
    tp = [(-0.12, 0, 0.06), (-0.21, 0, 0.09), (-0.255, 0, 0.19), (-0.21, 0, 0.29)]
    sc.chain(tp, [0.035, 0.055 * tf, 0.062 * tf, 0.02], group='tail', k=0.03)
    if f.get('tails', 1) == 3:
        sc.chain([(-0.11, 0.03, 0.06), (-0.19, 0.10, 0.10), (-0.22, 0.17, 0.20), (-0.18, 0.20, 0.29)],
                 [0.03, 0.045, 0.05, 0.018], group='tail', k=0.02)
    return dict(eye=((0.15, 0.057, 0.35), (0.85, 0.45, 0.2), 0.03), nose=((0.224, 0, 0.306), 0.014),
                mouth=(0.272, 0.03, 0.01), neck=(0.03, 0, 0.25), tailp=tp[0], earp=(0.05, 0.07, 0.40),
                belly=((0.09, 0, 0.15), (0.07, 0.07, 0.12)), tip=tp[-1], tipr=0.085,
                whisk=[((0.17, 0.035, 0.30), (0.15, 0.13, 0.305)), ((0.17, 0.035, 0.293), (0.15, 0.125, 0.275))])


def plan_dragon(sc, f):
    horn, wg, tip, ns = f.get('horn', 'two'), f.get('wing', 1.0), f.get('tip', 'spade'), f.get('spikes', 4)
    fr = f.get('frill', 1.0)
    sc.ell((-0.02, 0, 0.13), (0.12, 0.105, 0.125)); sc.ell((0.04, 0, 0.17), (0.085, 0.085, 0.10))
    sc.ell((0.07, 0, 0.33), (0.10, 0.105, 0.09), group='head')
    sc.ell((0.15, 0, 0.31), (0.07, 0.066, 0.05), group='head')
    sc.ell((0.205, 0.026, 0.338), (0.014, 0.014, 0.012), group='head', k=0.006)
    sc.ell((0.12, 0.062, 0.388), (0.036, 0.026, 0.018), group='head', k=0.01)
    if horn == 'two':
        sc.cone((0.02, 0.06, 0.39), (-0.06, 0.09, 0.475), 0.025, 0.006, group='horn', k=0.008)
    elif horn == 'curl':
        sc.chain([(0.02, 0.065, 0.39), (-0.05, 0.10, 0.44), (-0.07, 0.115, 0.40), (-0.04, 0.12, 0.37)],
                 [0.026, 0.02, 0.014, 0.007], group='horn', k=0.008)
    elif horn == 'one':
        sc.cone((0.185, 0, 0.345), (0.215, 0, 0.425), 0.024, 0.006, group='horn', k=0.008)
        sc.cone((0.02, 0.06, 0.40), (-0.01, 0.07, 0.435), 0.02, 0.008, group='horn', k=0.008)
    elif horn == 'crown':
        for i, (dx, dy, dz) in enumerate(((0.03, 0.045, 0.065), (-0.02, 0.075, 0.07), (-0.06, 0.09, 0.045))):
            sc.cone((0.03 - 0.03 * i, 0.04 + 0.02 * i, 0.395), (0.03 + dx - 0.03, dy + 0.01, 0.395 + dz), 0.018, 0.005, group='horn', k=0.006)
    sc.cone((0.03, 0.085, 0.31), (-0.035 * fr, 0.085 + 0.065 * fr, 0.335), 0.036, 0.01, group='fin', flat=((1, 0.6, 0), 2.2))
    sc.cone((0.03, 0.085, 0.29), (-0.02 * fr, 0.085 + 0.05 * fr, 0.27), 0.028, 0.008, group='fin', flat=((1, 0.6, 0), 2.2))
    root = np.array((-0.05, 0.065, 0.235))
    for tx in ((-0.07, 0.17, 0.20), (-0.13, 0.15, 0.09), (-0.12, 0.09, 0.0)):
        sc.cone(root, root + wg * np.array(tx), 0.032, 0.014, group='wing', k=0.035, flat=((1, 0.35, 0), 2.6))
    for i in range(ns):
        t = i / max(ns - 1, 1)
        b = np.array((0.0 - 0.105 * t, 0, 0.385 - 0.17 * t - 0.02 * math.sin(t * 3.14)))
        if i == 0:
            b = np.array((0.03, 0, 0.415))
        sc.cone(b, b + (-0.012, 0, 0.042), 0.018, 0.004, group='spike', k=0.006)
    _legs(sc, r=0.032)
    tp = [(-0.12, 0, 0.06), (-0.22, 0, 0.05), (-0.29, 0, 0.09), (-0.31, 0, 0.17)]
    sc.chain(tp, [0.05, 0.036, 0.024, 0.015], group='tail', k=0.03)
    if tip == 'spade':
        sc.cone((-0.31, 0, 0.17), (-0.30, 0, 0.245), 0.036, 0.006, group='spike', k=0.008, flat=((0, 1, 0), 2.6))
    elif tip == 'club':
        sc.ell((-0.31, 0, 0.185), (0.032, 0.034, 0.034), group='spike', k=0.008)
        sc.cone((-0.31, 0.02, 0.19), (-0.32, 0.055, 0.21), 0.012, 0.004, group='horn', k=0.004)
    else:
        sc.cone((-0.31, 0, 0.18), (-0.30, 0, 0.27), 0.032, 0.006, group='flame', k=0.006)
        sc.cone((-0.31, 0, 0.18), (-0.335, 0, 0.235), 0.02, 0.004, group='flame', k=0.006)
    return dict(eye=((0.14, 0.072, 0.35), (0.72, 0.62, 0.2), 0.028), nose=None, mouth=(0.288, 0.05, 0.014),
                neck=(0.03, 0, 0.25), tailp=tp[0], earp=(0.03, 0.085, 0.31), wingp=tuple(root),
                belly=((0.10, 0, 0.14), (0.07, 0.075, 0.13)), tip=tp[-1], tipr=0.0)


def plan_axolotl(sc, f):
    gl, cr = f.get('gill', 1.0), f.get('crest', 1.0)
    sc.cone((0.04, 0, 0.085), (-0.14, 0, 0.08), 0.082, 0.066)
    sc.ell((0.13, 0, 0.115), (0.10, 0.125, 0.085), group='head')
    for i, (dx, dy, dz) in enumerate(((-0.02, 0.07, 0.10), (-0.045, 0.10, 0.045), (-0.05, 0.10, -0.02))):
        a = np.array((0.085, 0.10, 0.145 - 0.022 * i))
        sc.cone(a, a + gl * np.array((dx, dy, dz)), 0.021, 0.011, group='gill', k=0.008)
        m = a + 0.6 * gl * np.array((dx, dy, dz))
        sc.cone(m, m + (-0.025, 0.0, 0.012), 0.012, 0.005, group='gill', k=0.004)
    sc.cone((0.04, 0.065, 0.06), (0.075, 0.115, 0.016), 0.024, 0.02, group='leg')
    sc.cone((-0.12, 0.055, 0.06), (-0.10, 0.105, 0.016), 0.024, 0.02, group='leg')
    for (px, py) in ((0.075, 0.115), (-0.10, 0.105)):
        for a in (-0.5, 0.2, 0.9):
            sc.cone((px, py, 0.012), (px + 0.03 * math.cos(a), py + 0.03 * math.sin(a), 0.01), 0.011, 0.008, group='paw', k=0.004)
    tp = [(-0.14, 0, 0.08), (-0.26, 0, 0.085), (-0.37, 0, 0.105)]
    sc.chain(tp, [0.062, 0.042, 0.016], group='tail', k=0.03, flat=((0, 1, 0), 1.7))
    sc.cone((-0.03, 0, 0.14), (-0.35, 0, 0.135), 0.03 * cr, 0.024 * cr, group='fin', k=0.02, flat=((0, 1, 0), 3.2))
    return dict(eye=((0.20, 0.082, 0.145), (0.62, 0.72, 0.3), 0.02), nose=None, mouth=(0.092, 0.085, 0.022),
                neck=(0.05, 0, 0.09), tailp=tp[0], earp=(0.085, 0.10, 0.13), belly=((0.02, 0, 0.03), (0.2, 0.07, 0.05)),
                tip=tp[-1], tipr=0.0)


def plan_cat(sc, f):
    ears, tail, fat, es = f.get('ears', 'up'), f.get('tail', 'mid'), f.get('fat', 1.0), f.get('ear', 1.0)
    sc.ell((-0.02, 0, 0.12), (0.115, 0.098 * fat, 0.12)); sc.ell((0.035, 0, 0.17), (0.08, 0.08 * fat, 0.10))
    sc.ell((0.06, 0, 0.33), (0.108, 0.12, 0.098), group='head')
    sc.ell((0.07, 0.075, 0.30), (0.05, 0.055, 0.045), group='head')
    sc.ell((0.15, 0.022, 0.298), (0.03, 0.03, 0.024), group='muzzle', k=0.012)
    sc.ell((0.145, 0, 0.282), (0.022, 0.022, 0.018), group='muzzle', k=0.01)
    a = (0.045, 0.072, 0.405)
    if ears == 'fold':
        sc.cone(a, (0.095, 0.10, 0.425), 0.042, 0.012, group='ear', flat=((0.3, 0, 1), 2.0))
    else:
        sc.cone(a, (0.035, 0.072 + 0.028 * es, 0.405 + 0.068 * es), 0.044, 0.009, group='ear', flat=((1, 0, 0), 2.0))
        if ears == 'tuft':
            sc.cone((0.035, 0.10, 0.47), (0.03, 0.115, 0.52), 0.01, 0.004, group='eartip', k=0.004)
    _legs(sc, fat=fat)
    if tail == 'bob':
        tp = [(-0.12, 0, 0.06), (-0.17, 0, 0.09)]; rr = [0.03, 0.028]
    elif tail == 'fluffy':
        tp = [(-0.12, 0, 0.06), (-0.21, 0, 0.09), (-0.24, 0, 0.21), (-0.20, 0, 0.31)]; rr = [0.035, 0.05, 0.055, 0.03]
    elif tail == 'long':
        tp = [(-0.12, 0, 0.05), (-0.21, 0, 0.07), (-0.235, 0, 0.21), (-0.19, 0, 0.32), (-0.215, 0, 0.385)]; rr = [0.026, 0.025, 0.024, 0.023, 0.021]
    else:
        tp = [(-0.12, 0, 0.05), (-0.20, 0, 0.07), (-0.225, 0, 0.19), (-0.19, 0, 0.27)]; rr = [0.028, 0.027, 0.026, 0.024]
    sc.chain(tp, rr, group='tail', k=0.02)
    return dict(eye=((0.145, 0.06, 0.348), (0.85, 0.42, 0.15), 0.031), nose=((0.181, 0, 0.312), 0.0095),
                mouth=None, neck=(0.03, 0, 0.25), tailp=tp[0], earp=a, belly=((0.09, 0, 0.15), (0.06, 0.06, 0.11)),
                tip=tp[-1], tipr=0.07,
                whisk=[((0.165, 0.04, 0.30), (0.14, 0.15, 0.315)), ((0.165, 0.04, 0.292), (0.14, 0.145, 0.275))])


def plan_bird(sc, f):
    crest, beak, tall = f.get('crest', 'none'), f.get('beak', 'short'), f.get('tall', 1.0)
    sc.ell((0, 0, 0.15 * tall), (0.115, 0.115, 0.14 * tall))
    hz = 0.30 * tall
    sc.ell((0.02, 0, hz), (0.112, 0.118, 0.10), group='head', k=0.03)
    if beak == 'long':
        sc.chain([(0.11, 0, hz - 0.005), (0.20, 0, hz - 0.012), (0.265, 0, hz - 0.05)], [0.042, 0.04, 0.014], group='beak', k=0.008)
    elif beak == 'hook':
        sc.chain([(0.115, 0, hz - 0.005), (0.158, 0, hz - 0.02), (0.158, 0, hz - 0.05)], [0.03, 0.022, 0.008], group='beak', k=0.008)
    elif beak == 'flat':
        sc.cone((0.11, 0, hz - 0.02), (0.20, 0, hz - 0.03), 0.045, 0.036, group='beak', k=0.008, flat=((0, 0, 1), 2.4))
    else:
        sc.cone((0.115, 0, hz - 0.012), (0.178, 0, hz - 0.028), 0.03, 0.008, group='beak', k=0.008)
    sc.ell((-0.015, 0.112, 0.165 * tall), (0.085, 0.03, 0.095 * tall), rot=(0, -25, 8), group='wing', k=0.012)
    sc.cone((-0.04, 0.12, 0.12 * tall), (-0.12, 0.10, 0.07), 0.04, 0.012, group='wing', k=0.012, flat=((0, 1, 0), 2.2))
    for (ty, tz) in ((0, 0.075), (0.045, 0.085)):
        sc.cone((-0.08, ty * 0.5, 0.10), (-0.22, ty, tz), 0.04, 0.022, group='wing', k=0.01, flat=((0, 0, 1), 2.6))
    if crest == 'tuft':
        for (dx, dz, r) in ((0.02, 0.06, 0.02), (-0.035, 0.075, 0.022), (-0.08, 0.055, 0.018)):
            sc.cone((0.01, 0, hz + 0.085), (0.01 + dx, 0, hz + 0.085 + dz), r, 0.006, group='crest', k=0.008, flat=((0, 1, 0), 1.6))
    elif crest == 'horns':
        sc.cone((0.03, 0.075, hz + 0.075), (0.0, 0.125, hz + 0.145), 0.03, 0.006, group='crest', k=0.01, flat=((1, 0, 0), 1.8))
    for dy in (-0.028, 0.0, 0.028):
        sc.cone((0.05, 0.055, 0.014), (0.115, 0.055 + dy, 0.01), 0.013, 0.009, group='beak', k=0.006)
    sc.cone((0.05, 0.055, 0.014), (0.02, 0.055, 0.012), 0.012, 0.008, group='beak', k=0.006)
    return dict(eye=((0.115, 0.06, hz + 0.03), (0.85, 0.48, 0.1), 0.034), nose=None, mouth=None,
                neck=(0.0, 0, hz - 0.08), tailp=(-0.08, 0, 0.10), earp=(0.02, 0.07, hz + 0.08), wingp=(-0.01, 0.10, 0.22 * tall),
                belly=((0.085, 0, 0.14 * tall), (0.07, 0.085, 0.12 * tall)), tip=(-0.22, 0, 0.08), tipr=0.0)


def plan_turtle(sc, f):
    sh, shell = f.get('sh', 1.0), f.get('shell', 'plain')
    sc.ell((-0.02, 0, 0.125), (0.16, 0.14, 0.105 * sh), group='shell')
    sc.ell((-0.02, 0, 0.088), (0.178, 0.158, 0.03), group='rim', k=0.008)
    sc.ell((-0.02, 0, 0.07), (0.14, 0.12, 0.05), group='body', k=0.008)
    sc.cone((0.10, 0, 0.11), (0.165, 0, 0.18), 0.046, 0.046, group='head', k=0.012)
    sc.ell((0.18, 0, 0.205), (0.078, 0.078, 0.07), group='head')
    sc.cone((0.08, 0.115, 0.07), (0.135, 0.17, 0.022), 0.04, 0.034, group='leg', k=0.012)
    sc.cone((-0.11, 0.105, 0.07), (-0.155, 0.155, 0.022), 0.04, 0.034, group='leg', k=0.012)
    for (px, py, an) in ((0.135, 0.17, 0.6), (-0.155, 0.155, 2.4)):
        for da in (-0.5, 0.0, 0.5):
            sc.ell((px + 0.033 * math.cos(an + da), py + 0.033 * math.sin(an + da), 0.011), (0.011, 0.011, 0.01), group='claw', k=0.003)
    sc.cone((-0.17, 0, 0.065), (-0.235, 0, 0.04), 0.024, 0.006, group='tail', k=0.01)
    top = 0.125 + 0.105 * sh
    if shell == 'spikes':
        for (x, y) in ((-0.02, 0), (0.06, 0.05), (-0.10, 0.05), (-0.02, 0.085)):
            z = 0.125 + 0.105 * sh * math.sqrt(max(0.05, 1 - ((x + 0.02) / 0.16) ** 2 - (y / 0.14) ** 2))
            sc.cone((x, y, z - 0.012), (x + (x + 0.02) * 0.25, y * 1.3, z + 0.042), 0.024, 0.005, group='horn', k=0.006)
    elif shell == 'ridge':
        sc.chain([(0.09, 0, top - 0.04), (-0.02, 0, top + 0.004), (-0.13, 0, top - 0.04)], [0.02, 0.026, 0.02], group='rim', k=0.008)
    elif shell == 'moss':
        for (x, y, r) in ((-0.01, 0.03, 0.04), (-0.07, 0.0, 0.035), (0.04, 0.0, 0.03), (-0.04, 0.07, 0.028)):
            sc.ell((x, y, top - 0.012 - 0.6 * y), (r, r, r * 0.7), group='moss', k=0.008)
    elif shell == 'flower':
        sc.cone((-0.02, 0, top - 0.01), (-0.02, 0, top + 0.05), 0.008, 0.007, group='moss', k=0.004)
        sc.ell((-0.02, 0.022, top + 0.03), (0.012, 0.024, 0.006), rot=(25, 0, 0), group='moss', k=0.003)
        sc.ell((-0.02, 0, top + 0.062), (0.016, 0.016, 0.012), group='gold', k=0.003)
        for a in range(3):
            sc.ell((-0.02 + 0.024 * math.cos(a * 2.09 + 0.5), abs(0.024 * math.sin(a * 2.09 + 0.5)), top + 0.058), (0.016, 0.016, 0.008), group='petal', k=0.003)
    return dict(eye=((0.24, 0.05, 0.222), (0.78, 0.58, 0.18), 0.023), nose=None, mouth=(0.182, 0.05, 0.014),
                neck=(0.10, 0, 0.11), tailp=(-0.17, 0, 0.065), earp=(0.18, 0, 0.26), belly=((0.0, 0, 0.0), (0.01, 0.01, 0.01)),
                tip=(-0.235, 0, 0.04), tipr=0.0)


def plan_bunny(sc, f):
    ears, es, fat = f.get('ears', 'up'), f.get('ear', 1.0), f.get('fat', 1.0)
    sc.ell((-0.02, 0, 0.12), (0.115, 0.105 * fat, 0.12)); sc.ell((0.03, 0, 0.17), (0.08, 0.085 * fat, 0.095))
    sc.ell((0.05, 0, 0.31), (0.105, 0.115, 0.10), group='head')
    sc.ell((0.10, 0.06, 0.285), (0.05, 0.052, 0.042), group='head')
    sc.ell((0.148, 0, 0.297), (0.034, 0.04, 0.028), group='muzzle', k=0.012)
    a = np.array((0.02, 0.05, 0.385))
    fl = ((1, 0, 0), 1.9)
    if ears == 'up':
        sc.chain([a, a + (-0.02, 0.02, 0.11 * es), a + (-0.03, 0.03, 0.215 * es)], [0.03, 0.04, 0.018], group='ear', k=0.012, flat=fl)
    elif ears == 'bent':
        sc.chain([a, a + (-0.02, 0.02, 0.11 * es), a + (0.03, 0.03, 0.17 * es), a + (0.085, 0.035, 0.14 * es)], [0.03, 0.038, 0.034, 0.016], group='ear', k=0.012, flat=fl)
    elif ears == 'lop':
        sc.chain([a + (0, 0.02, 0), a + (-0.01, 0.10, -0.01), a + (0.0, 0.125, -0.07 - 0.07 * es)], [0.03, 0.036, 0.022], group='ear', k=0.012, flat=((0, 1, 0), 1.9))
    else:
        sc.cone(a, a + (-0.01, 0.025, 0.075), 0.034, 0.02, group='ear', k=0.012, flat=fl)
    sc.cone((0.07, 0.048, 0.15), (0.10, 0.05, 0.035), 0.028, 0.024, group='leg')
    sc.ell((0.115, 0.05, 0.02), (0.035, 0.027, 0.02), group='paw', k=0.012)
    sc.ell((-0.03, 0.085 * fat, 0.075), (0.075, 0.05, 0.07), group='body')
    sc.ell((0.065, 0.105 * fat, 0.02), (0.078, 0.032, 0.02), group='paw', k=0.012)
    for dy in (-0.016, 0.0, 0.016):
        sc.ell((0.135, 0.105 * fat + dy, 0.014), (0.014, 0.01, 0.012), group='paw', k=0.004)
    sc.ell((-0.135, 0, 0.075), (0.048, 0.05, 0.046), group='tail', k=0.012)
    return dict(eye=((0.135, 0.066, 0.335), (0.75, 0.6, 0.12), 0.03), nose=((0.185, 0, 0.306), 0.009),
                mouth=(0.28, 0.022, 0.006), neck=(0.02, 0, 0.23), tailp=(-0.10, 0, 0.07), earp=tuple(a),
                belly=((0.085, 0, 0.14), (0.06, 0.065, 0.10)), tip=(-0.15, 0, 0.08), tipr=0.06,
                whisk=[((0.165, 0.035, 0.298), (0.15, 0.135, 0.31)), ((0.165, 0.035, 0.29), (0.15, 0.13, 0.27))])


def plan_fish(sc, f):
    body, tail, dorsal, ln = f.get('body', 'std'), f.get('tail', 'fork'), f.get('dorsal', 'std'), f.get('long', 1.0)
    zc = 0.215
    # the fish rests on a pebble-and-shell cushion (it is a display pet)
    sc.ell((0, 0, 0.03), (0.105, 0.10, 0.04), group='stand'); sc.ell((0.06, 0.06, 0.025), (0.05, 0.045, 0.03), group='stand', k=0.006)
    sc.ell((-0.06, 0.05, 0.03), (0.055, 0.05, 0.036), group='stand', k=0.006)
    sc.cone((0, 0, 0.05), (0, 0, 0.11), 0.03, 0.022, group='stand2', k=0.01)
    if body == 'puffer':
        sc.ell((0, 0, zc), (0.125, 0.115, 0.115), group='head', k=0.006); bx, by = 0.125, 0.115
        for a in range(7):
            for bq in (0.0, 0.9):
                d = np.array((math.cos(a * 0.9 - 0.3) * math.cos(bq * 0.9), abs(math.sin(bq * 0.9)) * 0.95 + 0.0, math.sin(a * 0.9 - 0.3) * math.cos(bq * 0.9)))
                if d[0] > 0.6 or f.get('lure'):
                    continue
                p = np.array((0, 0, zc)) + d * (0.118, 0.11, 0.11)
                sc.cone(p, p + d * 0.03, 0.012, 0.004, group='spike', k=0.004)
    else:
        bx, by = 0.15 * ln, 0.078
        sc.ell((0, 0, zc), (bx, by, 0.115), group='head', k=0.006)
        sc.ell((bx - 0.005, 0, zc - 0.02), (0.02, 0.036, 0.022), group='muzzle', k=0.008)
    t0 = np.array((-bx + 0.02, 0, zc)); fy = ((0, 1, 0), 3.2)
    if tail == 'fork':
        for dz in (0.11, -0.10):
            sc.cone(t0, t0 + (-0.14, 0, dz), 0.036, 0.016, group='fin', k=0.012, flat=fy)
    elif tail == 'fan':
        for dz in (0.12, 0.0, -0.11):
            sc.cone(t0, t0 + (-0.14 + 0.03 * abs(dz) / 0.12, 0, dz), 0.04, 0.03, group='fin', k=0.03, flat=fy)
    elif tail == 'veil':
        for (dx, dz) in ((-0.10, 0.14), (-0.17, 0.05), (-0.17, -0.06), (-0.10, -0.15)):
            sc.cone(t0, t0 + (dx, 0, dz), 0.04, 0.026, group='fin', k=0.035, flat=fy)
    else:
        sc.cone(t0, t0 + (-0.09, 0, 0), 0.03, 0.06, group='fin', k=0.012, flat=fy)
    top = zc + 0.105
    if dorsal == 'sail':
        for (x0, x1, dz) in ((0.06, 0.03, 0.10), (0.0, -0.05, 0.11), (-0.06, -0.11, 0.07)):
            sc.cone((x0 * ln, 0, top - 0.02), (x1 * ln, 0, top + dz), 0.035, 0.014, group='fin', k=0.03, flat=fy)
    elif dorsal == 'shark':
        sc.cone((0.02, 0, top - 0.02), (-0.06, 0, top + 0.10), 0.045, 0.008, group='fin', k=0.012, flat=fy)
    elif body != 'puffer':
        sc.cone((0.04, 0, top - 0.02), (-0.07, 0, top + 0.045), 0.04, 0.016, group='fin', k=0.012, flat=fy)
    sc.cone((0.035, by - 0.008, zc - 0.035), (-0.05, by + 0.065, zc - 0.07), 0.03, 0.012, group='fin', k=0.008, flat=((0.2, 1, 0.6), 2.6))
    if f.get('lure'):
        sc.chain([(0.03, 0, top), (0.08, 0, top + 0.07), (0.15, 0, top + 0.05)], [0.012, 0.009, 0.008], group='head', k=0.004)
        sc.ell((0.165, 0, top + 0.04), (0.024, 0.024, 0.024), group='flame', k=0.003)
    ey = ((bx * 0.62, by * 0.8, zc + 0.03), (0.5, 0.85, 0.12), 0.034)
    return dict(eye=ey, nose=None, mouth=(zc - 0.045, by * 0.55, 0.012) if body == 'puffer' else None,
                neck=(0.0, 0, zc), tailp=tuple(t0), earp=(0.0, 0, top), wingp=(0.03, by, zc - 0.03), belly=((0.02, 0, zc - 0.09), (bx * 0.8, by, 0.06)),
                tip=tuple(t0 + (-0.14, 0, 0)), tipr=0.0, headmask=lambda P: smoothstep(-0.04, 0.10, P[:, 0]) * smoothstep(0.10, 0.13, P[:, 2]),
                fishbody=(bx, zc))


def plan_bat(sc, f):
    es, wg, fl, sn = f.get('ear', 1.0), f.get('wing', 1.0), f.get('fluff', 1.0), f.get('snout', 1.0)
    sc.ell((0, 0, 0.125), (0.085, 0.088, 0.115))
    sc.ell((0.03, 0, 0.175), (0.07 * fl, 0.08 * fl, 0.065 * fl), group='ruff')
    sc.ell((0.03, 0, 0.30), (0.10, 0.108, 0.092), group='head')
    sc.ell((0.115, 0, 0.282), (0.03 * sn, 0.036, 0.026), group='muzzle', k=0.012)
    a = np.array((0.02, 0.068, 0.365))
    sc.cone(a, a + (-0.02, 0.055 * es, 0.135 * es), 0.05, 0.01, group='ear', flat=((1, 0, 0), 2.2))
    # wings: arm, fingers and membrane with scalloped lower edge
    sh = np.array((-0.01, 0.07, 0.20)); wr = sh + wg * np.array((-0.02, 0.10, 0.11)); tipw = sh + wg * np.array((-0.03, 0.25, 0.03))
    f2 = sh + wg * np.array((-0.03, 0.20, -0.12)); f3 = sh + wg * np.array((-0.03, 0.09, -0.15))
    fx = ((1, 0, 0), 3.0)
    for b in (tipw, f2, f3):
        sc.cone(wr, b, 0.03, 0.024, group='wing', k=0.05, flat=fx)
    sc.cone(sh, f3, 0.03, 0.024, group='wing', k=0.05, flat=fx)
    sc.cone(sh, wr, 0.02, 0.016, group='arm', k=0.008)
    for b in (tipw, f2, f3):
        sc.cone(wr, b, 0.014, 0.008, group='arm', k=0.006)
    sc.cone(wr, wr + (0.0, 0.0, 0.04), 0.01, 0.004, group='claw', k=0.004)
    for (p, r) in ((0.5 * (tipw + f2) + (0, 0.035 * wg, -0.01), 0.055 * wg), (0.5 * (f2 + f3) + (0, 0.0, -0.045 * wg), 0.05 * wg)):
        sc.ell(p, (0.08, r, r), mode='sub', k=0.006, group='cut')
    sc.ell((0.045, 0.04, 0.014), (0.036, 0.022, 0.014), group='paw', k=0.008)
    for dy in (-0.012, 0.003, 0.018):
        sc.ell((0.078, 0.04 + dy, 0.01), (0.011, 0.008, 0.009), group='paw', k=0.003)
    return dict(eye=((0.115, 0.056, 0.318), (0.85, 0.45, 0.15), 0.028), nose=((0.146 + 0.03 * (sn - 1), 0, 0.29), 0.009),
                mouth=(0.262, 0.03, 0.01), neck=(0.02, 0, 0.22), tailp=tuple(sh), earp=tuple(a), wingp=tuple(sh),
                belly=((0, 0, 0), (0.01, 0.01, 0.01)), tip=(0, 0, 0), tipr=0.0, fangs=True)


def plan_frog(sc, f):
    fat = f.get('fat', 1.0)
    sc.ell((0, 0, 0.10), (0.13, 0.13 * fat, 0.10))
    sc.ell((0.07, 0, 0.15), (0.11, 0.125 * fat, 0.085), group='head')
    sc.ell((0.09, 0.075, 0.225), (0.046, 0.046, 0.046), group='head', k=0.015)
    sc.cone((0.07, 0.09 * fat, 0.10), (0.125, 0.12 * fat, 0.022), 0.03, 0.024, group='leg')
    for da in (-0.55, 0.05, 0.65):
        e = (0.125 + 0.05 * math.cos(da), 0.12 * fat + 0.05 * math.sin(da), 0.012)
        sc.cone((0.125, 0.12 * fat, 0.014), e, 0.012, 0.009, group='leg', k=0.005)
        sc.ell(e, (0.013, 0.013, 0.011), group='pad', k=0.003)
    sc.ell((-0.05, 0.13 * fat, 0.07), (0.088, 0.046, 0.062), rot=(0, -20, 12), group='leg')
    sc.ell((0.02, 0.17 * fat, 0.016), (0.07, 0.028, 0.016), rot=(0, 0, 14), group='leg', k=0.012)
    for dy in (-0.018, 0.0, 0.018):
        sc.ell((0.092, 0.188 * fat + dy, 0.012), (0.014, 0.012, 0.011), group='pad', k=0.003)
    if f.get('crest'):
        for i in range(4):
            sc.cone((0.06 - 0.05 * i, 0, 0.215 - 0.012 * i * i), (0.045 - 0.05 * i, 0, 0.26 - 0.012 * i * i), 0.02, 0.005, group='fin', k=0.006, flat=((0, 1, 0), 1.8))
    if f.get('horn'):
        sc.cone((0.10, 0.08, 0.262), (0.09, 0.10, 0.305), 0.018, 0.005, group='horn', k=0.006)
    if f.get('tad'):
        sc.chain([(-0.11, 0, 0.06), (-0.20, 0, 0.05), (-0.27, 0, 0.07)], [0.04, 0.03, 0.012], group='tail', k=0.02, flat=((0, 1, 0), 1.8))
    if f.get('crown'):
        sc.cone((0.05, 0, 0.225), (0.05, 0, 0.25), 0.036, 0.034, group='gold', k=0.004)
        for a in range(5):
            an = a * 1.2566 + 0.3
            p = np.array((0.05 + 0.03 * math.cos(an), abs(0.03 * math.sin(an)), 0.25))
            sc.cone(p, p + (0.006 * math.cos(an), 0.006 * abs(math.sin(an)), 0.035), 0.011, 0.004, group='gold', k=0.003)
    return dict(eye=((0.125, 0.085, 0.243), (0.7, 0.5, 0.5), 0.034), nose=None, mouth=(0.128, 0.105 * fat, 0.024),
                neck=(0.0, 0, 0.10), tailp=(-0.11, 0, 0.06), earp=(0.09, 0.075, 0.2), belly=((0.09, 0, 0.07), (0.08, 0.10 * fat, 0.07)),
                tip=(-0.27, 0, 0.07), tipr=0.0, eyeup=0.0)


_PLANFN = dict(fox=plan_fox, dragon=plan_dragon, axolotl=plan_axolotl, cat=plan_cat, bird=plan_bird,
               turtle=plan_turtle, bunny=plan_bunny, fish=plan_fish, bat=plan_bat, frog=plan_frog)
_HEADG = ('head', 'muzzle', 'ear', 'eartip', 'horn', 'beak', 'crest', 'gill', 'gold', 'fin_head')
_GMAP = dict(muzzle='belly', ruff='belly', fin='acc', wing='acc', gill='acc', crest='acc', shell='acc', rim='mark',
             spike='acc', eartip='mark', pad='acc', petal='mark', arm='base')
_FIXED = dict(horn='#efe3c6', beak='#f0a030', claw='#efe3c6', stand='#b9ab95', stand2='#8fb7b0', moss='#5f9a48',
              gold='#e9b93a', flame='#ffb347')


# ----------------------------------------------------------------------------- materials
def materials():
    """Four shared materials reading the 'Col' attribute: matte skin, horn / shell (a little
    tighter), eyes (satin, roughness 0.45) and glow (glints, lures, flames)."""
    out = []
    for name, rough, spec, emit in (('GalleryMatte', 0.82, 0.25, 0.0), ('GalleryHorn', 0.55, 0.4, 0.0),
                                    ('GalleryEye', 0.45, 0.5, 0.0), ('GalleryGlow', 0.6, 0.2, 1.6)):
        m = bpy.data.materials.get(name)
        if m is None:
            m = bpy.data.materials.new(name); m.use_nodes = True
            nt = m.node_tree; b = nt.nodes['Principled BSDF']
            a = nt.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Col'
            nt.links.new(a.outputs['Color'], b.inputs['Base Color'])
            b.inputs['Roughness'].default_value = rough
            if 'Specular IOR Level' in b.inputs:
                b.inputs['Specular IOR Level'].default_value = spec
            if emit:
                nt.links.new(a.outputs['Color'], b.inputs['Emission Color'])
                b.inputs['Emission Strength'].default_value = emit
        out.append(m)
    return out


# ----------------------------------------------------------------------------- helpers
def _project(sc, O, d, steps=48):
    O = np.asarray(O, float).reshape(-1, 3); d = unit(d)
    t = np.zeros(len(O))
    for _ in range(steps):
        t += 0.85 * sc.dist(O + d[None, :] * t[:, None], solid_only=True)
    return O + d[None, :] * t[:, None]


class _Bits:
    """Explicit detail meshes (eyes, nose, mouth line, whiskers, fangs)."""

    def __init__(self):
        self.V, self.F, self.C, self.M, self.S, self.T = [], [], [], [], [], []

    def add(self, verts, faces, cols, mat=0, smooth=True, tag='head'):
        n0 = len(self.V)
        self.V += [tuple(v) for v in verts]
        self.T += [tag] * len(verts)
        for i, fc in enumerate(faces):
            self.F.append(tuple(n0 + j for j in fc))
            self.C.append(cols[i] if isinstance(cols, list) else cols)
            self.M.append(mat); self.S.append(smooth)

    def dome(self, c, R, n, up, colfn, squash=0.6, rings=6, segs=12, mat=2, tag='eye'):
        n = unit(n); a = unit(np.cross(up, n)); v = np.cross(n, a)
        verts = [c + n * R * squash]; loc = [(0.0, 0.0)]
        for i in range(1, rings + 1):
            th = (math.pi * 0.62) * i / rings
            for j in range(segs):
                ph = 2 * math.pi * j / segs
                u, w = math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph)
                verts.append(c + R * (math.cos(th) * squash * n + u * a + w * v)); loc.append((u, w))
        faces, cols = [], []
        for j in range(segs):
            fc = (0, 1 + j, 1 + (j + 1) % segs); faces.append(fc)
        for i in range(rings - 1):
            for j in range(segs):
                p = 1 + i * segs + j; q = 1 + i * segs + (j + 1) % segs
                faces.append((p, p + segs, q + segs, q))
        for fc in faces:
            u = sum(loc[k][0] for k in fc) / len(fc); w = sum(loc[k][1] for k in fc) / len(fc)
            cols.append(colfn(u, w))
        self.add(verts, faces, cols, mat, True, tag)
        return n, a, v

    def tube(self, pts, r, col, mat=0, tag='head', taper=1.0, n=5):
        pts = [np.asarray(p, float) for p in pts]
        verts, faces = [], []
        for i, p in enumerate(pts):
            d = unit(pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)])
            a = unit(np.cross(d, (0.3, 0.2, 1.0))); b = np.cross(d, a)
            rr = r * (1.0 + (taper - 1.0) * i / (len(pts) - 1))
            verts += [p + rr * (math.cos(t) * a + math.sin(t) * b) for t in np.linspace(0, 2 * math.pi, n + 1)[:-1]]
        for i in range(len(pts) - 1):
            for j in range(n):
                faces.append((i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j))
        faces.append(tuple(reversed(range(n)))); faces.append(tuple(range((len(pts) - 1) * n, len(pts) * n)))
        self.add(verts, faces, col, mat, True, tag)

    def blob(self, c, r, col, mat=0, tag='head'):
        r = np.asarray(r, float) * np.ones(3)
        verts = [(0, 0, 1), (0, 0, -1)] + [(math.cos(t) * s, math.sin(t) * s, z) for z, s in ((0.5, 0.87), (-0.5, 0.87)) for t in np.linspace(0, 6.2832, 9)[:-1]]
        faces = [(0, 2 + j, 2 + (j + 1) % 8) for j in range(8)] + [(1, 10 + (j + 1) % 8, 10 + j) for j in range(8)]
        faces += [(2 + j, 10 + j, 10 + (j + 1) % 8, 2 + (j + 1) % 8) for j in range(8)]
        self.add([np.asarray(c) + np.array(v) * r for v in verts], faces, col, mat, True, tag)


def _eyes(B, sc, L, v, lid_col, scale_r=1.0):
    at, n, R = L['eye']; R *= scale_r
    n = unit(n); style = v['eyes']
    hit = _project(sc, [np.asarray(at) + n * 0.12], -n)[0]
    ic = srgb(v['eyecol']); dark = (0.006, 0.006, 0.008); rim = (0.02, 0.018, 0.02)
    for sg in (1, -1):
        m = np.array((1, sg, 1.0)); c = hit * m - n * m * R * 0.3; tag = 'eyeL' if sg > 0 else 'eyeR'
        if style == 'happy':
            nn, a, up = n * m, unit(np.cross((0, 0, 1), n * m)), None
            up = np.cross(nn, a)
            pts = [c + nn * R * 0.42 + R * 0.9 * (math.cos(t) * a + (math.sin(t) * 0.8 - 0.35) * up) + nn * R * 0.1 * math.sin(t) for t in np.linspace(0.15, math.pi - 0.15, 7)]
            pts = _project(sc, [p + nn * 0.08 for p in pts], -nn) + nn * 0.002
            B.tube(list(pts), R * 0.17, dark, 2, tag)
            continue

        def colfn(u, w, sg=sg):
            rho = math.hypot(u, w)
            if style == 'sleepy' and w > 0.18:
                return lid_col
            if style == 'bead':
                return dark
            if style == 'slit':
                return dark if (abs(u) < 0.17 and abs(w) < 0.62) else (ic if rho < 0.86 else rim)
            pr = 0.56 if style == 'round' else 0.66
            return dark if rho < pr else (ic if rho < 0.86 else rim)
        nn, a, up = B.dome(c, R, n * m, (0, 0, 1), colfn, tag=tag)
        gl = [(0.34, 0.36, 0.2)] + ([(-0.3, -0.25, 0.11)] if style in ('sparkle', 'bead') else [])
        if style == 'sparkle':
            gl[0] = (0.3, 0.34, 0.27)
        for (gu, gw, gr) in gl:
            gu = gu * (1 if sg > 0 else -1) * -1.0
            if style == 'sleepy':
                gw = min(gw, 0.02)
            gz = math.sqrt(max(0.0, 1 - gu * gu - gw * gw))
            ctr = c + R * (gz * 0.6 * nn + gu * a + gw * up) + nn * R * 0.035
            gn = unit(gz * nn / 0.6 + gu * a + gw * up); ga = unit(np.cross(gn, up)); gb = np.cross(gn, ga)
            ring = [ctr + gr * R * (math.cos(t) * ga + math.sin(t) * gb) for t in np.linspace(0, 6.2832, 7)[:-1]]
            B.add(ring, [tuple(range(6))], (1.0, 1.0, 1.0), 3, False, tag + 'g')
    return hit, R


# ----------------------------------------------------------------------------- build
def _paint(cen, nrm, grp, v, L, D):
    base, belly, acc, mark = (np.array(srgb(v[k])) for k in ('base', 'belly', 'acc', 'mark'))
    pat = v['pat']
    n = len(cen)
    col = np.tile(base, (n, 1)); mat = np.zeros(n, np.int32)
    x, y, z = cen[:, 0], cen[:, 1], cen[:, 2]
    skin = np.isin(grp, ('body', 'head', 'leg', 'tail', 'paw', 'ear'))
    ph = (sum(ord(ch) for ch in v['name']) % 97) * 0.13
    if 'grad' in pat:
        t = smoothstep(0.02, 0.30, z)[:, None]
        col[skin] = (acc * (1 - t) + base * t)[skin]
    if 'spots' in pat:
        s = np.sin(x * 46 + ph) * np.sin(y * 43 + 1.3 + ph * 2) * np.sin(z * 49 + 2.1 + ph * 3)
        col[skin & (s > 0.33) & (nrm[:, 2] > -0.3) & (grp != 'paw')] = mark
    if 'stripes' in pat:
        s = np.sin(x * 60 + 8 * np.abs(y) + ph)
        col[skin & (s > 0.35) & (nrm[:, 2] > 0.05) & (np.abs(y) < 0.09) & (grp != 'paw')] = mark
        if L.get('tailp') is not None:
            dt = np.linalg.norm(cen - np.asarray(L['tailp']), axis=1)
            col[(grp == 'tail') & (np.sin(dt * 75) > 0.2)] = mark
    if 'bands' in pat:
        col[skin & (np.sin(x * 38 + 0.9) > 0.55)] = mark
    if 'saddle' in pat:
        col[skin & (nrm[:, 2] > 0.25) & (z > 0.12) & (grp != 'ear')] = mark
    if 'calico' in pat:
        s1 = np.sin(x * 23 + ph) * np.sin(y * 21 + 2.0) * np.sin(z * 25 + 1.0)
        col[skin & (s1 > 0.18)] = mark
        col[skin & (s1 < -0.25)] = np.array(srgb('#3a3038'))
    bc, br = L['belly']
    inb = (np.sum(((cen - np.asarray(bc)) / (np.asarray(br) * (1.25 if 'tux' in pat else 1.0))) ** 2, axis=1) < 1) & np.isin(grp, ('body', 'leg', 'head'))
    col[inb] = belly
    if 'plate' in pat:
        col[inb & (np.sin(z * 150) > 0.55)] = belly * 0.82
    for g, key in _GMAP.items():
        col[grp == g] = dict(base=base, belly=belly, acc=acc, mark=mark)[key]
    if 'scutes' in pat:
        sh = grp == 'shell'
        cell = (np.sin(x * 52 + 0.6) * np.sin((np.abs(y) + 0.03) * 52) > 0)
        col[sh & cell] = acc * 0.72 + mark * 0.28
        col[sh & (nrm[:, 2] < 0.25)] = mark * 0.6 + acc * 0.4
    if 'socks' in pat:
        col[(grp == 'paw') | ((grp == 'leg') & (z < 0.075))] = mark
    if 'socksw' in pat or 'tux' in pat:
        col[grp == 'paw'] = belly
    if 'points' in pat:
        col[np.isin(grp, ('ear', 'paw', 'tail', 'muzzle')) | ((grp == 'leg') & (z < 0.08))] = mark
    if 'pads' in pat:
        col[grp == 'pad'] = mark
    ey = np.asarray(L['eye'][0])
    de = np.linalg.norm(np.column_stack([x, np.abs(y), z]) - ey, axis=1)
    if 'mask' in pat:
        col[(de < 0.062) & (grp == 'head')] = mark
    if 'patch' in pat:
        col[(np.linalg.norm(cen - ey, axis=1) < 0.075) & np.isin(grp, ('head', 'ear'))] = mark
    if 'tip' in pat and L.get('tipr', 0) > 0:
        col[(grp == 'tail') & (np.linalg.norm(cen - np.asarray(L['tip']), axis=1) < L['tipr'])] = belly if 'patch' not in pat else mark
    earin = (grp == 'ear') & (nrm[:, 0] > 0.45)
    col[earin] = col[earin] * 0.35 + np.array(srgb('#f2b6b0')) * 0.65
    if 'eartip' in pat:
        col[(grp == 'ear') & (np.linalg.norm(np.column_stack([x, np.abs(y), z]) - np.asarray(L['earp']), axis=1) > 0.085)] = mark
    for g, hx in _FIXED.items():
        m = grp == g
        if m.any():
            col[m] = srgb(v['f'].get('horn', hx) if g in ('beak', 'horn') and isinstance(v['f'].get('horn'), str) and v['f'].get('horn', '').startswith('#') else hx)
            mat[m] = 3 if g == 'flame' else (1 if g in ('horn', 'beak', 'claw', 'gold') else 0)
    mat[np.isin(grp, ('shell', 'rim'))] = 1
    if v['name'] in ('Abyss', 'Night', 'Angler') and 'spots' in pat:       # glowing freckles
        mat[skin & (np.linalg.norm(col - mark, axis=1) < 1e-4)] = 3
    return col, mat


def _rot_disp(P, w, pivot, R):
    piv = np.asarray(pivot, float)
    return w[:, None] * ((P - piv) @ np.asarray(R).T + piv - P)


def _build_mesh(index):
    plan = PLANS[index // 10]; v = VARIANTS[plan][index % 10]
    sc = Sculpt()
    L = _PLANFN[plan](sc, v['f'])
    F, origin = sc.grid(H_GRID)
    V, Q = K.surface_nets(F, origin, H_GRID)
    V, T = K.reduce_mesh(V, Q, TRIS, smooth=3)
    cen = V[T].mean(axis=1)
    nrm = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    nrm /= np.maximum(np.linalg.norm(nrm, axis=1), 1e-12)[:, None]
    gnames = sorted({o['group'] for o in sc.ops if o['mode'] == 'add'})
    Df = np.stack([sc.group_dist(cen, g) for g in gnames], axis=1)
    grp = np.array(gnames)[np.argmin(Df, axis=1)]
    col, mat = _paint(cen, nrm, grp, v, L, Df)
    # details
    B = _Bits()
    lid = tuple(np.array(srgb(v['base'])) * 0.62)
    _eyes(B, sc, L, v, lid)
    dark = (0.02, 0.014, 0.014)
    if L.get('nose'):
        p, r = L['nose']
        nc = srgb('#e88a98') if plan in ('cat', 'bunny') and v['name'] not in ('Midnight', 'Tux') else dark
        B.blob(p, (r * 0.8, r * 1.15, r * 0.8), nc, 1)
    if L.get('mouth'):
        zc, w, lift = L['mouth']
        ts = np.linspace(-1, 1, 9)
        O = np.array([(0.6, w * t, zc + lift * t * t) for t in ts])
        pts = _project(sc, O, (-1, 0, 0)) + (0.0015, 0, 0)
        B.tube(list(pts), 0.0038, dark, 0)
    for a, b in L.get('whisk', []):
        for sg in (1, -1):
            m = np.array((1, sg, 1.0))
            B.tube([np.asarray(a) * m, (np.asarray(a) * 0.5 + np.asarray(b) * 0.5) * m + (0, 0, 0.004), np.asarray(b) * m], 0.0022, (0.9, 0.9, 0.88), 0, taper=0.4, n=4)
    if L.get('fangs'):
        for sg in (1, -1):
            p = _project(sc, [(0.6, 0.014 * sg, L['mouth'][0] + 0.001)], (-1, 0, 0))[0]
            B.tube([p + (-0.004, 0, 0.004), p + (0.002, 0, -0.006), p + (0.003, 0, -0.016)], 0.0055, (0.95, 0.94, 0.9), 1, taper=0.15, n=5)
    nV = len(V)
    BV = np.array(B.V).reshape(-1, 3)
    allV = np.vstack([V, BV])
    faces = [tuple(int(i) for i in t) for t in T] + [tuple(nV + i for i in fc) for fc in B.F]
    cols = np.vstack([col, np.array(B.C)])
    mats = np.concatenate([mat, np.array(B.M, np.int32)])
    smooth = np.concatenate([np.zeros(len(T), bool), np.array(B.S, bool)])
    s = v['size'] / max(float(allV[:, 2].max()), 1e-6)
    zmin = float(allV[:, 2].min())
    allV = (allV - (0, 0, zmin)) * s

    me = bpy.data.meshes.new('GalleryPet_%02d_%s' % (index, v['name'].replace(' ', '')))
    me.from_pydata([tuple(p) for p in allV], [], faces)
    attr = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER')
    counts = np.array([len(fc) for fc in faces])
    attr.data.foreach_set('color', np.repeat(np.column_stack([cols, np.ones(len(cols))]).astype(np.float32), counts, axis=0).ravel())
    for m in materials():
        me.materials.append(m)
    me.polygons.foreach_set('material_index', mats)
    me.polygons.foreach_set('use_smooth', smooth)
    me.update()

    # ---- idle shape keys (rotations about landmarks, weighted by sculpt groups)
    P0 = np.vstack([V, BV])                                   # unscaled, for the masks
    tags = np.array([''] * nV + B.T)
    isbit = np.arange(len(P0)) >= nV

    def gmask(groups, soft=0.035):
        gs = [g for g in gnames if g in groups]
        if not gs:
            return np.zeros(len(P0))
        ot = [g for g in gnames if g not in groups]
        d1 = sc.group_dist(P0, gs)
        d2 = sc.group_dist(P0, ot) if ot else np.full(len(P0), 1.0)
        return smoothstep(-soft, soft, d2 - d1)
    wh = L['headmask'](P0) if 'headmask' in L else gmask(_HEADG)
    wh = np.where(isbit, 1.0 if 'headmask' not in L else wh, wh)
    wt = gmask(('tail',) if plan != 'fish' else ('fin',)) * (~isbit)
    if plan == 'fish':
        wt = wt * (P0[:, 0] < L['tailp'][0] + 0.02)
    we = gmask(('ear', 'eartip', 'gill', 'crest'), 0.02) * (~isbit)
    ww = gmask(('wing', 'arm', 'claw') if plan == 'bat' else ('wing',), 0.02) * (~isbit)
    if plan == 'bird':
        ww = ww * (np.abs(P0[:, 1]) > 0.07)
    sy = np.sign(P0[:, 1])[:, None]
    A = K.axis_mat
    keys = {
        'HeadTilt': _rot_disp(P0, wh, L['neck'], A((1, 0, 0), 14)),
        'HeadTurn': _rot_disp(P0, wh, L['neck'], A((0, 0, 1), 18)),
        'HeadNod': _rot_disp(P0, wh, L['neck'], A((0, 1, 0), 10)),
        'Tail': _rot_disp(P0, wt, L['tailp'], A((0, 0, 1), 20)),
        'Ears': np.where(sy > 0, _rot_disp(P0, we, L['earp'], A((1, 0, 0), -16)),
                         _rot_disp(P0, we, np.asarray(L['earp']) * (1, -1, 1), A((1, 0, 0), 16))),
    }
    if 'wingp' in L:
        keys['Flap'] = np.where(sy > 0, _rot_disp(P0, ww, L['wingp'], A((1, 0, 0), -22)),
                                _rot_disp(P0, ww, np.asarray(L['wingp']) * (1, -1, 1), A((1, 0, 0), 22)))
    wb = (1.0 - wh) * smoothstep(0.02, 0.10, P0[:, 2]) * (1 - np.maximum(wt, ww))
    cb = np.array((0.0, 0.0, 0.14))
    keys['Breathe'] = wb[:, None] * (P0 - cb) * (0.05, 0.05, 0.02)
    bl = np.zeros_like(P0)
    n = unit(L['eye'][1])
    for sg, tg in ((1, 'eyeL'), (-1, 'eyeR')):
        nn = n * (1, sg, 1); a = unit(np.cross((0, 0, 1), nn)); up = np.cross(nn, a)
        for t2, f2 in ((tg, 0.88), (tg + 'g', 1.0)):
            m = tags == t2
            if m.any() and v['eyes'] != 'happy':
                cc = P0[tags == tg].mean(axis=0)
                q = P0[m] - cc
                bl[m] = -f2 * np.outer(q @ up, up) - 0.35 * np.outer(q @ nn, nn) + (0 if f2 < 1 else 1) * -np.outer(q @ a, a)
    keys['Blink'] = bl
    ob_tmp = bpy.data.objects.new('_tmp', me)
    ob_tmp.shape_key_add(name='Basis')
    for kn, disp in keys.items():
        kb = ob_tmp.shape_key_add(name=kn)
        kb.slider_min = -1.0
        kb.data.foreach_set('co', ((P0 + disp - (0, 0, zmin)) * s).astype(np.float32).ravel())
    bpy.data.objects.remove(ob_tmp)
    me['gallery_index'] = index
    return me, dict(plan=plan, name=v['name'], height=float(allV[:, 2].max()),
                    width=float(np.ptp(allV[:, 1])), length=float(np.ptp(allV[:, 0])), triangles=int(len(T) + sum(len(fc) - 2 for fc in B.F)))


CONTROLS = ('HeadTilt', 'HeadTurn', 'HeadNod', 'Tail', 'Ears', 'Flap', 'Breathe', 'Blink')


def _hero_module():
    if _HEROMOD[0] is None:
        spec = importlib.util.spec_from_file_location('pets_model', os.path.join(_PETS, 'model.py'))
        mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
        _HEROMOD[0] = mod
    return _HEROMOD[0]


def build_gallery_pet(index, location=(0.0, 0.0, 0.0), rotation_z=0.0, scale=1.0, hero=True, unique=False,
                      collection=None):
    """Build display pet `index` (0..99) sitting on z = 0 at `location`, facing +X turned by
    rotation_z (radians).

    hero    True: indices 0 / 11 / 22 return the real Finx / Dagon / Axolotl rigs from models/pets
            (sitting); False: the light gallery stand-ins with the same palette.
    unique  True: give this object its own mesh copy (own idle values) - by default a second
            build of the same index shares the mesh AND its shape-key values.

    Returns dict(object, index, plan, name, kind ('gallery' | 'hero'), height, width, length,
    triangles, controls, rig (hero only: the models/pets pet dict)).  Move / rotate / scale
    `object`."""
    index = int(index)
    if not 0 <= index < 100:
        raise ValueError('gallery index must be 0..99')
    plan, name = pet_info(index)
    coll = collection or bpy.context.collection
    if hero and index in HERO:
        hm = _hero_module()
        rig = hm.build_pet(HERO[index], location=location, scale=scale)
        hm.pose(rig, 'sit' if 'sit' in rig['controls']['poses'] else 'stand')
        arm = rig['armature']
        arm.rotation_euler = (0, 0, rotation_z)
        sz = hm.SIZES[HERO[index]]
        return dict(object=arm, index=index, plan=plan, name=name, kind='hero', height=sz['top'] * scale,
                    width=0.35 * scale, length=sz['length'] * scale, triangles=rig['triangles'],
                    controls=('HeadTilt', 'HeadTurn', 'HeadNod', 'Blink'), rig=rig)
    ent = _CACHE.get(index)
    try:
        ok = ent is not None and ent[0].name in bpy.data.meshes
    except ReferenceError:
        ok = False
    if not ok:
        ent = _build_mesh(index)
        _CACHE[index] = ent
    me, info = ent
    if unique:
        me = me.copy()
    ob = bpy.data.objects.new('GalleryPet_%02d_%s' % (index, name.replace(' ', '')), me)
    coll.objects.link(ob)
    ob.location = location; ob.rotation_euler = (0, 0, rotation_z); ob.scale = (scale,) * 3
    out = dict(object=ob, index=index, kind='gallery', rig=None,
               controls=tuple(k.name for k in me.shape_keys.key_blocks[1:]))
    out.update(info)
    out['height'] *= scale; out['width'] *= scale; out['length'] *= scale
    return out


def set_idle(pet, frame=None, **values):
    """Small idle controls, each -1..1 (Blink / Breathe 0..1): head_tilt, head_turn, head_nod, tail,
    ears, flap, breathe, blink.  They are shape keys on gallery pets (bones on the hero rigs), so
    they key-frame: pass frame=N to insert key-frames."""
    names = {k.lower().replace('_', ''): k for k in CONTROLS}
    if pet['kind'] == 'hero':
        rig = pet['rig']; arm = rig['armature']
        hm = _hero_module()
        if any(k in values for k in ('head_tilt', 'head_turn', 'head_nod')):
            hm.bone_rot(arm, 'Head', 14 * values.get('head_tilt', 0), 10 * values.get('head_nod', 0), 18 * values.get('head_turn', 0))
            if frame is not None:
                arm.pose.bones['Head'].keyframe_insert('rotation_quaternion', frame=frame)
        if 'blink' in values:
            hm.set_face(rig, blink=values['blink'])
            if frame is not None:
                for b in arm.pose.bones:
                    if b.name.startswith('Lid'):
                        b.keyframe_insert('rotation_quaternion', frame=frame)
        return
    kbs = pet['object'].data.shape_keys.key_blocks
    for k, val in values.items():
        kn = names.get(k.lower().replace('_', ''))
        if kn and kn in kbs:
            kbs[kn].value = float(val)
            if frame is not None:
                kbs[kn].keyframe_insert('value', frame=frame)


def idle(pet, t, frame=None):
    """A ready-made gentle idle at time t (seconds): breathing, slow head sway, tail / ear / wing
    flicks and a blink every few seconds, de-phased per pet index."""
    p = pet['index'] * 1.618
    bt = (t + p) % (3.2 + (pet['index'] % 5) * 0.4)
    set_idle(pet, frame=frame,
             breathe=0.5 + 0.5 * math.sin(t * 2.2 + p), head_tilt=0.5 * math.sin(t * 0.7 + p),
             head_turn=0.4 * math.sin(t * 0.43 + 2 * p), head_nod=0.25 * math.sin(t * 0.9 + 3 * p),
             tail=math.sin(t * 1.7 + p), ears=max(0.0, math.sin(t * 1.1 + p) * 2 - 1.2),
             flap=0.5 * math.sin(t * 1.3 + p), blink=1.0 if bt < 0.12 else 0.0)


def display_pose(pet):
    """The default gallery pose: a small characterful head tilt / turn / tail swish per index."""
    i = pet['index']
    set_idle(pet, head_tilt=0.6 * math.sin(i * 2.4), head_turn=0.5 * math.sin(i * 1.3 + 1),
             tail=math.sin(i * 0.9), head_nod=0.2 * math.sin(i * 3.1), ears=0.3 * max(0, math.sin(i * 1.9)))
