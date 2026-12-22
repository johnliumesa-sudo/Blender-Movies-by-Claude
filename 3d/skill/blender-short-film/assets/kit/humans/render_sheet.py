"""render_sheet -- build Jack in a neutral light-grey studio and write the model sheets.

    python render_sheet.py                 all sheets -> sheets/*.jpg (1000 px, 64 samples, denoised)
    python render_sheet.py --quick         512 px / 24 samples test pass -> sheets_quick/
    python render_sheet.py face wire       only the named sheets
"""
import os
import sys
import math
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import bpy
import numpy as np
import ht_studio as ST
import ht_core as C
import model
import poses

REF = os.environ.get("REF_IMAGE", "")          # optional reference picture shown beside the model
args = [a for a in sys.argv[1:] if not a.startswith("--")]
QUICK = "--quick" in sys.argv
RES = 512 if QUICK else 1000
SAMPLES = 24 if QUICK else 64
OUT = os.path.join(HERE, "sheets_quick" if QUICK else "sheets")
os.makedirs(OUT, exist_ok=True)


def want(name):
    return not args or name in args


def out(name):
    return os.path.join(OUT, name + ".jpg")


ST.reset_scene()
ST.setup_render(samples=SAMPLES, res=(RES, RES))
t0 = time.time()
jack = model.build_human(model.JACK, name="Jack")
print("BUILD: %.1f s, %d triangles" % (jack["seconds"], jack["tris"]))
for m in jack["meshes"]:
    print("   %-18s %6d tris" % (m.name, C.tri_count(m)))
B = jack["body"]
arm = jack["armature"]
face = jack["face"]
H = B.H
ST.studio(H)

# the reference frames the figure from y=100 to y=955 of 1024 px: same framing here
FILL = 855.0 / 1024.0
MID = (955.0 - 512.0) / 855.0 * H
LENS = 85.0
DIST = ST.frame_dist(H, LENS, FILL)


def turn(az):
    arm.rotation_euler = (0, 0, math.radians(az))


def shot(name, target, dist, az=0.0, elev=0.0, cam_az=0.0, res=None):
    """Turn the character by `az` (so the studio and lights stay put) and render."""
    turn(az)
    ST.camera(target, cam_az, elev, dist=dist, lens=LENS)
    ST.render(out(name), res=res or (RES, RES))


def rest():
    model.pose(jack, {}, fingers=0.0)
    face.reset()
    turn(0)


# ------------------------------------------------------------------ turnaround
for name, az in (("turn_front", 0), ("turn_34", -35), ("turn_side", -90), ("turn_back", 180)):
    if want(name) or (name == "turn_front" and want("compare")):
        rest()
        shot(name, (0, 0, MID), DIST, az)

if want("compare"):
    ref = ST.load_image(REF)
    mine = ST.load_image(out("turn_front"))
    ref = ST.resize(ref, RES, RES)
    ST.save_image(ST.hstack([ref, mine], gap=8), out("compare"))

# ------------------------------------------------------------------------ face
if want("face"):
    rest()
    shot("face", (0.0, 0, B.chin + 0.105), 1.62, az=-32, elev=4)

# ----------------------------------------------------------------- hands, feet
if want("hands_feet"):
    rest()
    tiles = []
    turn(0)
    ST.camera((0.02, B.wr_y + 0.055, B.sh_z - 0.005), 38, 38, dist=0.95, lens=LENS)
    ST.render(out("_hand"))
    tiles.append(ST.load_image(out("_hand")))
    ST.camera((0.05, 0, 0.075), 38, 14, dist=1.25, lens=LENS)
    ST.render(out("_feet"))
    tiles.append(ST.load_image(out("_feet")))
    ST.save_image(ST.hstack(tiles, gap=8), out("hands_feet"))
    for n in ("_hand", "_feet"):
        os.remove(out(n))

# ----------------------------------------------------------------------- poses
def box(size, centre):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=centre)
    ob = bpy.context.active_object
    ob.scale = size
    ob.data.materials.append(C.material("Box", "#b9b4ab", 0.9))
    return ob


for name, pname, az in (("pose_walk", "walk", -40), ("pose_sit", "sit", -40), ("pose_reach", "reach", -25)):
    if not want(name):
        continue
    rest()
    lift = poses.apply(jack, pname)
    prop = None
    if pname == "sit":
        seat = B.hip_z + lift - 0.085 * B.k
        prop = box((0.42, 0.56, seat), (-0.13, 0, seat / 2))
        a = math.radians(az)
        prop.location = (-0.13 * math.cos(a), -0.13 * math.sin(a), seat / 2)
        prop.rotation_euler = (0, 0, a)
    shot(name, (0, 0, MID + (0.06 if pname == "reach" else 0.0)), DIST * (1.08 if pname == "reach" else 1.0), az, elev=6)
    if prop:
        bpy.data.objects.remove(prop)

# ----------------------------------------------------------------- expressions
if want("expressions"):
    rest()
    tiles = []
    w = RES // 2
    for e in ("neutral", "happy", "scared", "angry", "talk", "blink"):
        face.expression(e)
        turn(-14)
        ST.camera((0.0, 0, B.chin + 0.125), 0, 3, dist=1.25, lens=LENS)
        ST.render(out("_e"), res=(w, int(w * 1.12)))
        tiles.append(ST.load_image(out("_e")))
    os.remove(out("_e"))
    ST.save_image(ST.hstack(tiles, gap=4), out("expressions"))
    bpy.context.scene.render.resolution_x = bpy.context.scene.render.resolution_y = RES

# ------------------------------------------------------------------------ wire
if want("wire"):
    rest()
    clay = C.material("Clay", "#c9c6c0", 0.9)
    ink = C.material("Ink", "#16181c", 0.9)
    for ob in list(jack["meshes"]):
        cp = ob.copy()
        cp.data = ob.data.copy()
        bpy.context.scene.collection.objects.link(cp)
        if cp.data.shape_keys:
            cp.shape_key_clear()
        for i in range(len(ob.data.materials)):
            ob.data.materials[i] = clay
            cp.data.materials[i] = ink
        md = cp.modifiers.new("wire", 'WIREFRAME')
        md.thickness = 0.0006 if C.tri_count(ob) > 10000 else 0.0011
        md.use_replace = True
        md.use_even_offset = False
    tiles = []
    turn(-35)
    ST.camera((0, 0, MID), 0, 0, dist=DIST, lens=LENS)
    ST.render(out("_w1"))
    tiles.append(ST.load_image(out("_w1")))
    turn(-28)
    ST.camera((0.0, 0, B.chin + 0.02), 0, 4, dist=2.3, lens=LENS)
    ST.render(out("_w2"))
    tiles.append(ST.load_image(out("_w2")))
    ST.save_image(ST.hstack(tiles, gap=8), out("wire"))
    for n in ("_w1", "_w2"):
        os.remove(out(n))

print("SHEETS DONE in %.0f s -> %s" % (time.time() - t0, OUT))
