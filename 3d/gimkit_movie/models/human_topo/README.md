# human_topo — topology-first parametric humans (Technique A)

`model.build_human(spec)` builds a complete, rigged, skinned, facially animatable
stylised human from a spec dict, entirely in Python (bmesh / numpy inside Blender
4.5). No files are loaded. Jack (`model.JACK`) is the first spec; `model.WILLIAM`
is a second one that already builds (tee, plain trousers, short hair, glasses) to
show that a new character is data, not a rewrite.

    python render_sheet.py            # all sheets -> sheets/   (1000 px, 64 spp, denoised)
    python render_sheet.py --quick    # 512 px / 24 spp test pass -> sheets_quick/
    python render_sheet.py face wire  # only the named sheets

## Technique

**Quad cages.** Every part is authored as a `Cage` (`ht_core.py`): an all-quad
control mesh made of edge loops that are lofted, bridged, capped with Coons-patch
grids and ring-extruded in code. Each cage vertex is created together with its skin
weights (we know which loop belongs to which bone), edges can carry subdivision
creases and faces a material slot. `bake()` runs Catmull-Clark on the cage; weights,
creases and shape keys ride through the subdivision, so the render mesh is skinned
the moment it exists — no automatic weights, no heat maps, no projection.

**Head** (`ht_head.py`). One welded cage: a 22 x 17 grid of superellipse sections
from the neck base to the crown, with holes cut in the grid for the eyes, mouth and
ears. Each hole is filled with concentric loops: orbit -> lid fold -> lash line ->
inner lid for the eyes (separate eyeballs with sclera / iris / limbus / pupil rings
sit behind them), skin -> lip -> inner lip -> mouth bag for the mouth (teeth and a
tongue inside), and rim -> helix -> concha for the ears. Nose, brow ridge, cheeks
and chin are moved grid vertices. Brows and upper lashes are small lofted solids.
The cage is a pure function of an expression dict, so every shape key is the same
cage rebuilt with one control at 1.0 (identical topology by construction).

**Garments** (`ht_cloth.py`) are separate shells with thickness: a top is a torso
tube with two arm-holes that the sleeves are lofted out of, a shoulder yoke and a
neck opening, with turned-in lips at hem, cuffs and neck; trousers are a hip tube
that splits into two legs over a crotch vertex, with waistband, turn-ups, fly,
pocket seams, back pockets, belt loops and a button. The hoodie adds a hood bag
lying on the shoulders, zip tape + teeth + slider, drawstrings with aglets, a
kangaroo pocket, the T-shirt collar and an inner torso so nothing is hollow.
After subdivision, folds are sculpted analytically where cloth bunches (inner
elbow, armpit fan, above the ribbed hem, before the cuff, knee, stacking above the
turn-up, hip whiskers, a pressed crease down each leg). The shell is then
collapse-decimated to a triangle budget and flat-shaded, which gives the
reference's irregular low-poly facets that follow the form; weights survive
decimation.

**Hair** (`ht_hair.py`) is a faceted scalp cap plus layered tapered clumps (a
4-point ridge section lofted to a tip) laid out in head-surface coordinates, so a
style is a list of "from here to there, this wide, lifting this much".

**Hands, shoes, accessories** (`ht_parts.py`). Hands have a 10-vertex ring down
the wrist and palm, four 4-sided finger tubes extruded from the knuckle ring and a
thumb extruded from a side quad, each with three bones. Sneakers are lofted from
the footprint outline to the ankle collar (toe cap, foxing, side panel, heel
counter and tongue are material regions with creased borders), plus a rubber sole
slab, laces, bow, padded collar and a sock. Headphones: two cups + neck band.

**Rig** (`ht_body.py`). `Body` derives all landmarks from the spec, lays out the
skeleton and provides analytic weight fields (`w_upper`, `w_lower`, `w_foot`) that
garments use; body parts get explicit per-ring weights.

## Python API

    import model
    jack = model.build_human(model.JACK, name="Jack", location=(0, 0, 0))
    jack["armature"]   # rig object        jack["meshes"]  # list of skinned meshes
    jack["face"]       # facial controls   jack["body"]    # landmarks (ht_body.Body)
    jack["parts"]      # {"Top", "Bottom", "Shoes", "Skin", "Head", "Eyes", "Hair", "Accessories"}
    jack["tris"], jack["seconds"]

    model.pose(jack, {"UpperArm_L": (pitch, yaw, roll), ...}, lift=0.0, fingers=0.3)
    model.set_pose(arm, "Head", pitch, yaw, roll, frame=None)    # one bone, optional keyframe
    model.curl_fingers(arm, 0.6, side="L")

Pose angles are radians about the character's own axes, applied on top of the rest
pose: **pitch** = tip forward / up (thigh forward, head looking up), **yaw** = turn
to the character's left, **roll** = lean to the character's right (so
`UpperArm_L` roll -1.3 / `UpperArm_R` roll +1.3 lowers the arms; `ForeArm_L` yaw
-1.9 / `ForeArm_R` yaw +1.9 bends the elbows forward; `Thigh` pitch +1.5 with
`Shin` pitch -1.5 sits). See `poses.py` for walk / sit / reach.

### Spec fields (`model.SPEC_DOC`)

| field | meaning |
|---|---|
| `height` | standing height incl. hair allowance (Jack 1.50 m) |
| `head_h` | chin-to-crown height; by default shrinks slower than the body, so small children get proportionally bigger heads |
| `build`, `shoulders`, `hips`, `legs`, `arms`, `hands`, `feet`, `neck`, `bust` | proportion multipliers (1.0) / extra chest depth |
| `skin`, `lip`, `brow`, `eyes.iris` | colours (`"#rrggbb"`) |
| `face` | `width, jaw, chin, eye_size, eye_gap, nose, ear, brow_thick, lip, mouth, eye_tilt` |
| `hair` | `style` (`spiky`, `short`), `color`, `color2`, `volume`, `length`, `seed`, `part` |
| `top` | `type` (`hoodie`, `tee`, `sweater`), `color`, `trim`, `ease`, `folds`, `hood`, `pocket`, `zip`, `strings`, `sleeve`, `sleeve_r`, `cuff_r`, `armhole_r`, `hem_z_off`, `v_depth` |
| `under` | `color` of the T-shirt seen in an open neck |
| `bottom` | `type` (`jeans`, `trousers`), `color`, `cuff` (`turnup`/`plain`), `cuff_color`, `stitch`, `leg_r`, `ease`, `details` |
| `shoes` | `type` (`sneakers`), `color`, `sole`, `cap`, `accent`, `heel`, `lace`, `sock`, `width`, `sole_h` |
| `accessories` | list of `{"type": "headphones" / "glasses", "color", "size", ...}` |
| `detail` | `"hero"` or `"extra"` (background character: ~27k triangles instead of ~80k) |
| `facets`, `cloth_density`, `head_levels`, `skin_levels`, `cloth_levels`, `head_facets`, `skin_facets` | look / budget knobs |

### Face controls (`jack["face"]`, class `ht_head.Face`)

    face.set(name, 0..1)       any shape key in face.keys
    face.blink(1.0, side=None)                 both lids, or "L" / "R"
    face.look(yaw, pitch)                      eye bones; +yaw = character's left, +pitch = up
    face.brows(up=, down=, angry=, sad=, side=None)
    face.mouth(open=, smile=, frown=, wide=, O=, press=)
    face.jaw(angle)                            Jaw bone (lower lip, chin, lower teeth follow)
    face.viseme("closed" | "M" | "A" | "E" | "O" | "U" | "F")
    face.expression("neutral" | "happy" | "sad" | "angry" | "scared" | "surprised" | "talk" | "blink", amount=1)
    face.reset();  face.keyframe(frame)

Shape keys (20): `blink_L/R, wide_L/R, squint_L/R, brow_up_L/R, brow_down_L/R,
brow_angry_L/R, brow_sad_L/R, mouth_open, smile, frown, mouth_wide, mouth_O,
mouth_press`.

### Bones (55, 54 deforming)

Required: `Hips, Spine, Chest, Neck, Head, Jaw, UpperArm_L/R, ForeArm_L/R,
Hand_L/R, Thigh_L/R, Shin_L/R, Foot_L/R`. Extra: `Root` (non-deforming; move it to
lift / translate the character), `Clavicle_L/R`, `Toe_L/R`, `Eye_L/R`, and per
hand `Thumb1-3, Index1-3, Middle1-3, Ring1-3, Pinky1-3` (`_L` / `_R`). Stands on
z = 0, faces +X, T-pose along +/-Y, +Y is the character's left.

## Numbers (Jack, hero)

- **Triangles: 79,588** — Top 11.1k, Bottom 4.1k, Shoes 25.0k, Hands 12.8k, Head
  21.1k, Eyes 0.9k, Hair 2.0k, Headphones 2.5k. `detail: "extra"` gives 27.0k.
- **Build time: about 0.6-0.9 s** per character (single thread, measured in
  `build_human`), so a 12-character scene builds in well under 15 s.
- All vertices have normalised weights (checked); deformation was tested at 110
  degree elbow and knee bends, arm overhead, seated (see `sheets/pose_*.jpg`).

## Adding a character

1. Copy `JACK`, change proportions, colours, `hair.style`, garments, accessories.
2. If a new kind of garment or hair is needed, write one function and register it:
   - hair: a function in `ht_hair.py` that calls `scalp_cap` + `clump` with its own
     list of clumps, added to `HAIR_STYLES` (long hair / ponytail = longer clumps
     that leave the scalp, optionally weighted to a new hair bone);
   - tops: `ht_cloth.build_top` already covers crew / V / zip necks, long / short /
     no sleeves, ribbed or plain hems — wrap it like `model.top_tee` and add to
     `TOPS`; a skirt or dress is a `TorsoSurf` loft like the top's lower half;
   - bottoms / shoes / accessories: add to `BOTTOMS`, `SHOES`, `ACCESSORIES`.
   Bare arms are built automatically for short sleeves (`ctx["bare_arms"]`); bare
   legs via `ht_parts.build_bare_legs` when a garment sets `ctx["bare_legs"]`.
3. Adults: `height` 1.65-1.80, `legs` ~1.06, `shoulders` / `hips` / `bust`, `face`
   (`jaw`, `chin`, `eye_size` < 1). Lily (8): `height` ~1.25 — the head scales
   slower than the body automatically.

## Known weaknesses (honest list)

- **Faceting is not as bold as the reference.** The reference has large, crisp,
  hand-placed planes on the face and clothes. Here cloth facets come from
  decimating a sculpted shell (smaller, noisier planes) and the face is a smooth
  subdivided cage with only softened facet shading, so the head reads smoother and
  more "doll" than the reference's chiselled planes.
- **Face likeness**: eyes are rounder with more visible sclera than the
  reference's flat-topped almond eyes, the default brows read slightly worried,
  and the nose is softer. No nostrils, no eyelash detail beyond the upper lash bar.
- **Hair** is separate intersecting clumps over a cap, not one welded mass; spikes
  are thinner and more numerous than the reference's chunky clumps. Only two
  styles exist (`spiky`, `short`); no long hair / ponytail yet, and hair has no
  bones (it rides the Head rigidly).
- **Headphones** sit a little small and high-centre compared with the reference
  and the band is mostly hidden inside the hood; they are rigid to Chest/Neck and
  can intersect the hood or jaw at extreme neck poses.
- **Cloth is skinned, not simulated**: folds are baked in the rest pose and do not
  change with the pose; at extreme shoulder poses (arm straight overhead) the
  sleeve-shoulder area stretches, and the raised arm can clip the hair. The hood
  does not react to head movement. The dark inside of the hoodie hem can show at
  the hips in wide strides.
- **Decimated shells are not symmetric and not quad** (the quad topology exists
  in the cages and in head / hands / shoes; garments end up as triangles). The
  decimation is deterministic for a given Blender version only.
- The trouser legs nearly touch at the inner thigh (no real gap as in the
  reference) and can intersect each other slightly when the legs cross.
- Garment-to-garment layering is by offset only: no collision; the hoodie hem over
  the jeans waist and the trouser cuff over the shoe rely on clearances.
- Sneakers carry too large a share of the triangles (25k) for what they show; the
  toe cap is plainer than the reference's panelled shoe.
- Only Jack was art-directed against a reference. `WILLIAM` builds and poses but
  is untuned; Emma, Tyler, Lily, Mrs Benson and Ms Ortiz still need their specs,
  plus new functions for long hair, skirt / dress, cardigan / blazer.
- `render_sheet.py` wire sheet shows the final render meshes (decimated cloth),
  not the quad cages.
- Materials are plain matte principled shaders (slight SSS on skin, sheen on
  cloth); no textures, no denim weave, no stitching detail beyond raised seams.
