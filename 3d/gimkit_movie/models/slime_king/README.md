# slime_king — the Slime King (boss, corrupted by fog, not evil)

Built entirely in Python (Blender 4.5, `from_pydata`, no files loaded, ~0.1 s to build).
Faces **+X**, stands on z = 0, default height **3.77 m = 2.6 kid-heights** to the crown finials
(the old `gk_assets.make_slime_king` blob was about 2.4 m; pass `height=` for any size).

    python render_sheet.py            # sheets/turnaround.jpg  (1400 px, 48 spp, denoised, ~3 min on 4 shared cores)
    python render_sheet.py --quick    # 14 spp
    python render_sheet.py --pose     # sheets/pose.jpg: squash, stretch+lean+jaw, half-healed wipe, healed cheer
    python render_sheet.py --back     # sheets/back.jpg

## Public API (`model.py`)

| call | what it does |
|---|---|
| `build_slime_king(name="SlimeKing", location=(0,0,0), height=3.77, state="corrupt", collection=None, seed=7, facing=0.0, subsurface=0.0)` | builds armature + 5 skinned meshes + materials, returns the rig dict. `subsurface=0.45` = gooier translucent slime for hero close-ups at about twice the render cost |
| `set_state(rig, "corrupt" \| "healed", blend=1.0, frame=None)` | **one call switches the whole look.** `blend` 0..1 = how far towards that state. `frame=` keyframes it. `rig` may be the dict or the armature object |
| `pose(rig, squash, lean_fwd, lean_side, twist, jaw, look, blink, brow, arm_l, arm_r, crown_tilt, frame=None)` | absolute pose from a few numbers (see docstring); or animate the pose bones directly |
| `skeleton()` | `{bone: (head, tail, parent)}` in design units |

Rig dict: `root` / `arm` (the armature object: move / rotate / scale this), `objects`
(`body`, `arms`, `skirt`, `crown`, `face`), `body` (alias, like the old asset), `state_group`, `materials`,
`scale` (metres per design unit), `height`.

### How a shot creates and places him

```python
import sys; sys.path.insert(0, "/home/user/gimkit_movie/models/slime_king")
import model as slime_king
king = slime_king.build_slime_king("SlimeKing", location=(0, 15, 0), facing=-1.5708)   # corrupted, facing -Y
slime_king.pose(king, squash=0.15, jaw=0.6, arm_l=(1.0, 0.3, 0.4), frame=1)
slime_king.set_state(king, "corrupt", 1.0, frame=240); slime_king.set_state(king, "healed", 1.0, frame=300)  # the heal
```

## The two looks

`set_state` drives one number, `heal` 0..1 (stored on the armature as `["sk_heal"]`):

* a shared Value node (`<name>_state` node group) read by every material, and
* a shape key `healed` on every mesh (Basis = corrupted).

| | corrupted (heal 0) | healed (heal 1) |
|---|---|---|
| body | purple, grey fog stain creeping down from the crown | bright green, clean |
| ooze skirt / blisters | toxic green, large blisters | sunny lime, blisters shrink |
| crown | tarnished, tilted, split by a jagged crack with a grey fog seam and wisps, one point snapped off | bright gold, upright, whole, emerald heart gem lit |
| eyes | glowing sickly green, slit pupils, heavy slanted lids | white sclera, green iris, big round pupils, catch-lights |
| brows | thick, low, angled in | thin, raised, arched |
| mouth | smile | wider open smile, raised cheeks |

In between, the colour is **not** a cross-fade (purple + green = grey mud): green washes down from the mended crown
as a soft wipe by height, so the last purple to go is at his feet.

## Rig (armature bones, all QUATERNION)

`root` > `base` (scale Y = squash / stretch; `pose(squash=)` keeps volume) > `belly` > `chest` > `head` (lean chain)
> `crown`, `jaw`, `eye.L/R`, `lid.L/R` (blink), `brow.L/R`; `chest` > `arm1.L/R` > `arm2.L/R` > `hand.L/R`
(pseudopod arms with three stub fingers and a thumb). `.L` is his left (+Y).
Lids / brows / crown crack are shape-key driven for the state, so the bones stay free for acting.

## Build notes

* Body: 40 x 20 lofted grid on an analytic surface `surf(azimuth, height)` (belly, muzzle, hunched back), jittered and
  split into flat triangles for the faceted look; the mouth is a real slit in the grid with lips, a mouth bag,
  tongue and two blunt teeth; lower lip and chin are weighted to `jaw`.
* Skirt: separate ooze shell with a rolled scalloped rim, thick runs, a lobed puddle and a trailing train behind.
* Crown: 60-column lofted wall with rolled rims, five points, finials, pearls, bezel-set gems; the crack is a
  duplicated column that opens in the corrupted basis.
* Vertex colour `sk` = (shade gradient, fog stain, height for the heal wipe); face attribute `fv` = facet tint.
* Materials: slime rough 0.26-0.3 with a light coat (slime is allowed to be glossy), gold metallic, gems glassy,
  everything else >= 0.45.
