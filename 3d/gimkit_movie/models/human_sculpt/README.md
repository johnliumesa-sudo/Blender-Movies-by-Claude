# human_sculpt - sculpt-first procedural humans (Technique B)

`model.py` builds a complete, rigged, face-rigged human from a spec dict, entirely in Python inside
Blender 4.5 (bpy + numpy only; no assets, no downloads). `hs_sdf.py` is the sculpting kit it uses.
`render_sheet.py` renders the Jack model sheet into `sheets/`.

    import model
    out = model.build_human(model.JACK, name="Jack", location=(0, 0, 0))
    arm, meshes, face = out["armature"], out["meshes"], out["face"]
    face.expression("happy"); face.look(0.4, 0.1); face.viseme("O")
    model.apply_pose(arm, {"UpperArm_L": (0, 0, -1.3), "ForeArm_L": (0, -1.9, 0)})   # (pitch, yaw, roll) rad

## Technique

1. **Sculpt as implicit surfaces.** Every part is a signed-distance volume on a regular grid
   (`hs_sdf.Field`): ellipsoids, round cones, lofted super-ellipse sections, tori, planes and free
   functions, combined with smooth union / subtraction / intersection, displaced with fold and crease
   fields. The head is ~35 primitives at 1.5 mm (cranium, face mass, jaw planes, chin, cheeks, brow
   ridge, eye sockets and almond lid openings, nose bridge / tip / wings with a flat underside, lip
   groove, ears with a concha, neck, sterno-mastoids). The hoodie is its own volume (lofted torso,
   sleeves, hood ring + bag behind the neck, V opening, neck hole, kangaroo pocket, hem bunching,
   elbow / armpit / forearm folds) with ribbed hem band and cuffs as a second volume; jeans (seat,
   fly, knee and stacking folds) with separate turned-up cuffs; the sneaker is nine overlapping
   volumes (sole with groove and toe spring, upper, toe cap, foxing band, tongue, eyestays, heel
   counter, side flash, padded collar); the hand has a palm, thenar pad, knuckle row and five
   three-segment fingers; the hair is a skull-hugging mass plus ~45 curved, flattened lock cones.
   Each primitive is evaluated only inside its own bounding box, and symmetric parts sculpt one half.
2. **Remesh.** Vectorised numpy Surface Nets turn each volume into a closed quad mesh.
3. **Reduce to the faceted look.** Blender's collapse decimation takes each part to its budget, with
   a protection mask that keeps 2-5x the density on the face, ears and around elbows, shoulders,
   knees and hips (the head is decimated symmetrically). Cloth then gets a small smooth pseudo-random
   push along the normals (`crumple`) so flat shading shows gentle hand-made facets, as in the
   reference, instead of a smooth blob.
4. **Separate hard parts.** Eyeballs (sclera / iris / pupil rings), eyelid shells with a lash bar,
   eyebrows, teeth, tongue, mouth bag, headphones, zip (tape, teeth strip, slider, pull), drawstrings
   with eyelets and aglets, shoelaces with a bow and denim seams (side seam, inseam, scoop pockets,
   fly, back pockets, yoke) are small explicit meshes; seams, zip, cords and laces are ray-cast
   ("draped") onto the finished garment so they always sit on the surface. Colour borders are crisp
   because every colour is its own volume / mesh with its own material slot.
5. **Skin with an analytic weight field.** `skin_weights(co, J, mode)` computes smooth bone weights
   from rest positions (spine chain by height, shoulder / elbow / wrist by distance along the arm with
   an armpit correction, hip / knee / ankle, clavicles, per-finger chains, toe). Every layer (skin,
   T-shirt, hoodie, trousers, cuffs, trims) samples the same field, so layers move together and
   nothing pokes through; garments use modes that stop them following the neck or the foot.
6. **Face.** After decimation the lip line is cut into the head mesh and split, so the mouth really
   opens: the lower lip and chin follow the `Jaw` bone, a dark mouth bag with teeth and tongue sits
   behind. Smile / frown / wide / O / lips-part are shape keys built by displacing the final mesh
   with analytic falloffs; lids and brows are shape keys on their own meshes; the eyes are bones.

## API

`build_human(spec, name="Jack", location=(0,0,0)) -> dict`

| key | value |
|---|---|
| `armature` | the rig object (all meshes are its children; `scale` is set for non-Jack heights) |
| `meshes` | list of mesh objects |
| `face` | a `model.Face` (below); rebuild later with `Face.from_armature(arm)` |
| `parts` | name -> mesh (`head`, `hoodie`, `jeans`, `shoe_L`, `hand_L`, `hair`, `eye_L`, `lid_L`, `brow_L`, ...) |
| `tris`, `seconds`, `joints`, `scale`, `info` | statistics and build data |

`model.JACK` is Jack's spec. `model.SPEC_DOC` documents every spec field (height, head, body
proportions, skin, face parameters, eyes, hair, hands, detail, garments and accessories).
`model.extra(spec, detail=0.4)` returns a background-extra version of any spec (fewer triangles,
no finger bones, no stitched seams). `model.DEMO_ADULT` is a second spec (an adult in short-sleeved
scrubs) that shows the same entry point handling another body, head ratio and wardrobe.

Pose helpers (same convention as the film's pose library): `set_pose(arm, bone, frame=None, pitch,
yaw, roll)` rotates about the character's axes (pitch = nose up, yaw = turn to the character's left,
roll = lean to the right), `apply_pose(arm, {bone: (pitch, yaw, roll), "lift": m}, frame=None)`,
`set_lift(arm, height)`.

### Bones

Required deform bones, exact names: `Hips Spine Chest Neck Head Jaw UpperArm_L/R ForeArm_L/R
Hand_L/R Thigh_L/R Shin_L/R Foot_L/R`. Rest pose: stands on z=0, faces +X, T-pose along +-Y, `_L` is +Y.

Extra bones: `Root` (non-deforming, move / lift the whole character), `Clav_L/R`, `Toe_L/R`,
`Eye_L/R`, and 30 finger bones `Thumb1..3_L/R`, `Index1..3_`, `Middle1..3_`, `Ring1..3_`, `Pinky1..3_`.

### Face controls (`out["face"]`)

    face.set(name, value, frame=None)     # any control below; frame=N also inserts keyframes
    face.blink(v)                          # both lids, 0..1   (blink_L / blink_R separately)
    face.look(x, y)                        # -1..1: x = character's left, y = up (Eye_L / Eye_R bones)
    face.brows(up=, down=, angry=, sad=)   # brow_up_L ... brow_sad_R separately
    face.jaw(v)                            # mouth open 0..1 (rotates the Jaw bone)
    face.viseme("closed"|"small"|"open"|"wide"|"O")
    face.expression("neutral"|"happy"|"scared"|"surprised"|"angry"|"sad"|"talk"|"blink", strength=1)
    face.reset()

Controls: `blink wide_eye squint brow_up brow_down brow_angry brow_sad` (each also as `_L` / `_R`),
`smile frown wide o lips_part jaw look_x look_y`. Under the hood: lid shape keys `close`, `bulge`
(keeps a half blink on the eyeball), `wide`, `squint`; brow shape keys `up down angry sad`; head
shape keys `smile frown wide o lips_part lips_closed`; bones `Jaw`, `Eye_L`, `Eye_R`.

## Numbers (Jack, hero level)

* 22,140 triangles in 19 meshes: head 3.0k, hair 2.4k, hoodie 2.2k, jeans 2.0k, each shoe 2.4k,
  each hand 1.5k, eyes / lids / brows / mouth 2.3k, headphones 0.7k, T-shirt collar 0.4k.
  `detail` scales the budgets (2.0 gives ~40k; the reference look is deliberately low-poly).
  The background-extra version (`model.extra(JACK)`) is ~14k.
* Build time 17-25 s for Jack on 4 shared CPU cores (11 s for the simpler demo adult); the sculpt +
  Surface Nets is about half of it, decimation the rest.

## Known weaknesses

* Bare legs / skirts / dresses are not implemented: only the head, neck, hands and (for short sleeves)
  arms are sculpted as skin; trousers and long or short tops are the only body garments so far.
  Lily's dress, shorts or a skirt need a leg sculpt and new garment functions.
* Only one hair style (`spiky`); ponytails, bobs and buns are new `HAIR_STYLES` functions. Hair is
  rigid on the head (no secondary motion bones).
* Garments are closed solid volumes, not thin shells: you cannot look up a sleeve or take the hoodie
  off, and the hood cannot be raised. The T-shirt is only a collar piece.
* Weights are analytic, not painted: shoulders raised overhead and deep hip bends are acceptable but
  lose volume a little (no corrective shapes, no twist bones), and the hoodie hem band shears when the
  thighs come up in a sit. The headphones are rigid on the chest and can touch the jaw when the
  head looks far down.
* Decimation is not perfectly symmetric on cloth, and facets are irregular triangles, not hand-placed
  planes; the reference's facets are larger and more deliberate, especially on the face.
* The mouth interior is simple (flat teeth arcs, a pad tongue); lip shapes are falloff displacements,
  so extreme visemes look soft. No cheek puff, no tongue control, no asymmetric mouth controls.
* Non-Jack heights are produced by a uniform object scale on the armature (not applied to the data).
* Materials are plain matte Principled colours (skin has slight subsurface); no textures, no denim weave.
* The face is close to, but not the same as, the reference: the nose is rounder and the head slightly
  narrower at the jaw; proportions were matched by measuring the reference front view only.

## Adding a character

1. Copy `JACK`, change `height`, `head`, `skin`, `hair`, `eyes`, `face` overrides and the colours /
   options of the garments (see `SPEC_DOC`); call `build_human(spec, name=...)`.
2. For a new garment write `garment_x(ctx, g)`: sculpt a `Field` (reuse `sculpt_hoodie` /
   `sculpt_jeans` options where possible), turn it into a mesh with `field_object(...)`, add trims
   with `MeshBag` + `drape` / `strip` / `tube`, and finish with `ctx.add(obj, part, mode="top" |
   "bottom" | "shoe" | "body")`; register it in `GARMENTS`. Set `ctx.sleeve` if it bares the arms.
3. For a new hair style write `hair_x(hf, fp, hs, rng)` returning the mass description and a list of
   locks, and register it in `HAIR_STYLES`. Accessories go in `ACCESSORIES` and usually bind rigidly
   (`ctx.add(obj, name, rigid="Head")`).
