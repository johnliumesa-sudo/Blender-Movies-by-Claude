# Pets — Finx, Dagon, Axolotl

Three rigged companion pets for "Gimkit: The Movie", built entirely by Python in Blender 4.5
(no downloads, no external assets, deterministic). Each is matched to its reference in
`refs/zip/pets/` — see `sheets/compare_<name>.jpg` for reference | model side by side.

```
model.py         public API (build_pet, pose, set_expression, set_face, apply_pose ...)
finx.py          the fox: sculpt, paint rules, bones, details (collar, claws, teeth), poses
dagon.py         the dragon: + horns, cheek frills, wings (5 bones each), back spikes, flame
axolotl.py       the axolotl: + six gill stalks with fringes, fin crest
petbase.py       shared assembly: skin, eyes + lids, weights, face controls, pose application
petkit.py        engine: SDF sculpt, jaw warp, surface nets, reduction, parts, rig + IK helpers
render_sheet.py  studio + all sheets          sheets/   the rendered JPEGs
```

## API

```python
import sys; sys.path.insert(0, '/home/user/gimkit_movie/models/pets')
import model

pet = model.build_pet('finx', location=(0, 0, 0), scale=1.0)   # 'finx' | 'dagon' | 'axolotl'
model.pose(pet, 'sit')                 # stand, sit, run, jump, scared, happy  (+ fly, fold for Dagon)
model.set_expression(pet, 'happy')     # neutral, blink, happy, sad, angry, scared
model.set_face(pet, blink=0.5, look=(20, 0), mouth=0.6, smile=1.0, tilt=10, lower=0.3)
model.apply_pose(pet, {...})           # custom pose dict, same format as <pet>.POSES
model.bone_rot(pet['armature'], 'Tail2', 0, 10, 25)   # FK in armature axes, degrees
```

`build_pet` returns a dict: `armature` (place / rotate / scale this object), `meshes`
(`[skin, details]`, also as `skin`, `details`), `controls` (`eyes`, `expressions`, `poses`,
`legs`, `shapes`), `triangles`, `build_seconds`. The pet stands on z = 0 at `location`, faces +X,
+Y is its left. The first build of a pet sculpts it; further builds of the same pet are cheap
linked copies (shared mesh data, own armature, own shape-key values).

Everything is ordinary bone transforms plus two shape keys (`Smile`, `Frown` on the skin), so
it key-frames normally: `pet['armature'].pose.bones['Tail1'].keyframe_insert('rotation_quaternion')`.

**Pose dict format** (`<pet>.POSES`, `model.apply_pose`): `rot {bone: (rx, ry, rz)}` FK in degrees
about the armature's X (forward) / Y (left) / Z (up) axes, relative to the parent (+ry = nose
down / leg back / tail up, +rz = yaw left); `axrot {bone: (axis, deg)}` (wing folding);
`move {bone: (dx, dy, dz)}`; `ik {leg: (dx, dy, dz)}` plants a wrist / hock at its rest position
plus an offset with an analytic two-bone IK and keeps the paw flat; `face {...}` = `set_face`
keywords; `ground` (default True) drops the pet so its lowest point touches z = 0.

**Face controls** (`set_face`): `blink` 0..1, `upper` / `lower` lid closure 0..1, `tilt` degrees
(+ angry slant, − sad), `look=(yaw, pitch)` eye direction in degrees, `mouth` 0..1 jaw opening,
`smile` −1..+1 (mouth-corner shape keys), `ears={bone: (rx, ry, rz)}` for ears / frills / gills.

### Bones (all deform unless noted)

Common: `Root` (non-deform, parent of everything), `Hips`, `Spine`, `Chest`, `Neck`, `Head`,
`Jaw`, `Tail1..N`, per leg `FL_/FR_/BL_/BR_` + `Upper`, `Lower`, `Paw`, and the face bones
`Eye_L/R`, `LidT_L/R` (upper lid), `LidB_L/R` (lower lid).

| pet | extra bones |
|---|---|
| Finx | `Ear_L`, `Ear_R`, `Tail1..5`, `BL_Foot`, `BR_Foot` (metatarsus between hock and paw) |
| Dagon | `Ear_L`, `Ear_R` (cheek frills), `Tail1..5`, `Flame`, `Wing_L1` humerus → `Wing_L2` forearm → `Wing_L3`, `Wing_L4`, `Wing_L5` (three fingers); same for `_R` |
| Axolotl | `Gill_L1..3`, `Gill_R1..3` (top, middle, bottom stalk), `Tail1..4` |

Dagon's wings: the rest pose is the half-raised reference pose; `dagon.FOLD` folds them
(rotations about the wing-plane normal `dagon.WN`), `Wing_L1/R1` roll (rx ∓) spreads them flat
for flight — see the `fly` and `fold` poses.

## Scale

Model units are film units at `scale=1.0` (a gim is 0.95 tall):

| pet | skull top | highest point | length | triangles (skin + details) | first build |
|---|---|---|---|---|---|
| Finx | 0.55 | @FT@ (ear tips) | @FL@ | @FTRI@ | @FB@ s |
| Dagon | 0.50 | @DT@ (horn tips) | @DL@ | @DTRI@ | @DB@ s |
| Axolotl | 0.35 | @AT@ (gill tips) | @AL@ | @ATRI@ | @AB@ s |

The axolotl is deliberately lower than the 0.45–0.6 band: it is a squat animal and is already
nearly as long as a gim is tall; pass `scale=1.3` if a shot needs it bigger. Build times were
measured headless with other renders sharing the four CPU cores; a second instance of the same
pet takes a few milliseconds.

## Technique

1. **Sculpt** — each animal is described anatomically as signed-distance clay (`petkit.Sculpt`):
   ribcage, loin, pelvis, shoulder blade, upper / lower limb segments, elbow and hock points,
   paws with separate toes, skull, brow ridge, cheeks, muzzle, lower jaw, ears with a scooped
   front. Primitives are smooth-blended, evaluated on a 4 mm grid (mirror symmetric).
2. **Mouth** — the head is sculpted with the mouth *open* (`JawWarp`, a fan-shaped space warp
   about the jaw hinge, with a curled mouth line for the smile), so there is a real mouth cavity,
   and the mesh is then closed with the exact inverse of the skinning the `Jaw` bone applies.
   Opening the jaw therefore reproduces the sculpted open mouth (teeth and tongue inside).
3. **Skin** — surface nets, a light relax, then symmetric collapse decimation to 2 300–3 000
   flat-shaded triangles: the gently faceted look of the references, with more facets kept
   around the axolotl's mouth and eyes. Colours are per-face rules (bib, socks, belly plate,
   tail tip, ear lining, crest) painted into a colour attribute; one matte material.
4. **Eyes** — eyeballs sit in carved sockets; upper and lower lids are separate spherical shells
   that rotate over the ball (blink, squint, angry / sad slant); the highlight is a small glowing
   facet that the lid covers when it closes.
5. **Details** (`petkit.Parts`) — explicit meshes with thickness, skinned to bones: Finx's
   collar (strap fitted to the neck, keepers, brass buckle frame + prong, pouch with flap and hex
   stud), claws, teeth, tongue, ear tufts, nose; Dagon's horns, cheek frills, wing arm, finger
   bones, thumb claw and membrane, nostrils, back spikes, flame; the axolotl's gill stalks and
   fringes.
6. **Rig** — bone-heat weights, smoothed, then corrected analytically: the head and paws are
   blended to rigid from the sculpt's own primitive groups, jaw weights come from the jaw warp.
   Poses are FK + analytic two-bone leg IK + automatic grounding.

Materials: `PetMatte` (roughness 0.82), `PetGloss` (eyeballs only), `PetGlow` (eye highlights
and Dagon's flame, mild emission).

## Sheets (`python render_sheet.py [name ...] [--draft] [--only=poses,compare,...]`)

Cycles CPU, 64 samples, denoised, shadow-catching floor composited over a light-grey studio
backdrop. Per pet: `<name>_turnaround.jpg` (front, 3/4, side, back), `<name>_head.jpg`,
`<name>_poses.jpg`, `<name>_expressions.jpg`, `<name>_wire.jpg`, `compare_<name>.jpg`.

## Known weaknesses (honest)

* The skin is a decimated sculpt, so the facets are irregular triangles, not the hand-placed
  planar facets of the references; the references also use larger, bolder facets. There are no
  edge loops around joints, eyes or mouth — fine for this faceted style, not for smooth shading.
* Colour boundaries follow facet edges and are a little ragged (Finx's bib and cheek ruff,
  Dagon's belly plate edge) compared with the clean painted borders in the references.
* Likeness gaps: Finx's head is somewhat small and its legs thin next to the reference, its
  cheek ruff is larger, and the eyes are glossy beads rather than flat slanted almonds. Dagon's
  feet have separate cream claws (the reference has plain pointed toes) and a row of back spikes
  the reference does not show (the brief asked for them). The axolotl's head is rounder (more
  ball-like) than the wide loaf-shaped head of the reference, its smile line is slightly uneven,
  and the small saw-tooth gill fringes are an addition (the reference has plain stalks).
* Extreme poses stretch the low-poly skin at the hips and shoulders (run, jump); there are no
  corrective shapes. Wing membranes are a single fan of triangles: when fully folded they overlap
  each other rather than pleating.
* IK is evaluated when a pose is applied (it is not a live constraint): animate by applying
  pose dicts / calling the helpers per key-frame and inserting keys, or by FK.
* Facial range is lids + jaw + two mouth-corner shapes; there are no separate brow meshes, the
  "brow" expression is carried by lid slant, ears / frills / gills and the head pose.
* `sit` for the axolotl is only a lowered rump (its legs are too short for more).

## Adding another pet of this family

Copy `axolotl.py` (the simplest) to `<name>.py` and edit, top to bottom: the landmark
coordinates (joints, tail points, jaw hinge, eye), `sculpt()` (ellipsoids / round cones per
anatomical mass, each tagged with a `group`: body, head, legF, pawF, legB, pawB, tail),
`paint()` (per-face colour rules), `bones()` (keep the standard names), `parts()` (explicit
details through `Parts.loft / spike / sheet / box / sphere`, each skinned to a bone),
`EXPRESSIONS`, `POSES` and `spec()`. Add the name to `model.PET_NAMES` / `SIZES` and a camera
entry to `render_sheet.COMPARE`, then iterate with `python render_sheet.py <name> --draft`.
