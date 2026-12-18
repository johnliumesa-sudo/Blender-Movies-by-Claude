# Hero prop kit (`models/props`)

Nine hero props built entirely in Python for Blender 4.5 (numpy + `from_pydata`, no `bpy.ops` in
loops, whole kit builds in about 1 s).  All shapes, colours and emblems are original, generic
designs made for this fan film; nothing is copied from game art and there are no logos.

Files: `model.py` (one `build_*` per prop), `propkit.py` (mesh / material toolkit, `Prop` base class),
`render_sheet.py` (studio sheets), `sheets/props.jpg` (every prop, front + 3/4, with the grey
0.95 scale figure), `sheets/props_states.jpg` (set_* states, rear views, kit around the figure).

## Conventions

- Props face **+X**, Z up, same as the characters; sizes are in scene units (figure 0.95, kid 1.45).
- Every `build_*` returns a `Prop`: `.root` (empty: place, parent and keyframe this), `.parts`
  (dict of objects), `.place(loc, rot_z=deg, scale=1)`, `.hide(bool)`, plus the `set_*` controls.
- Origins: floating / held props (bolt, counter, coin, map) at their centre; shield at the grip;
  cap at the centre of its rim plane; boots, coin stack, portal, day sign on the ground.
- Shared paint / rubber / metal materials are cached by name; glow materials are per instance
  (named `<prop name>_...`) so two portals can show different modes.
- `set_*` calls just write datablock values (emission strength, material slots, text body,
  vertex positions, `hide_render`), so call them per frame from a shot script or keyframe the
  values they touch.  The current state is mirrored in custom properties on `.root`.

## Public API

| build function | size | controls |
|---|---|---|
| `build_bolt(name, halo=True)` | 0.32 tall token, orbit ring 0.37 | `set_glow(strength)` 0 off, 1 normal, 3 charged |
| `build_counter(name, value=100)` | 0.58 x 0.20 pill sign | `set_value(int or short str)`, `set_lit(strength)` |
| `build_coin(name, upright=True)` | 0.14 across, 0.018 thick | none (spin `.root`) |
| `build_coin_stack(name, n=6, seed=3, leaning=True)` | about 0.3 wide | none |
| `build_boots(name, color, spread=0.135)` | each 0.31 long, 0.24 tall | `set_boost(strength)`; parts `boot_L`, `boot_R` move separately |
| `build_shield(name, color, radius=0.34)` | 0.75 across, 0.16 deep dome | `set_power(p)` 0 hides the dome, 1 normal, 2 flare; `set_color(hex)` |
| `build_map(name, open=1.0)` | 0.56 x 0.38 sheet, 4 x 2 panels | `set_open(t)` 0 folded packet, 0.4 accordion strip, 1 open |
| `build_portal(name, mode='violet')` | 2.7 tall, base 2.9 x 2.0 with ramps, opening 1.7 x 1.84 | `set_mode(key or (deep, light))` keys in `MODE_COLORS`; `set_active(on, strength)`; `set_swirl(deg)` |
| `build_day_sign(name, day='mon')` | 2.15 tall, 1.56 wide | `set_day(name or 0..6)` lights and pops one flip panel |
| `build_cap(name, radius=0.165, colors, star_color)` | 0.33 wide, brim to the back | none (tilt `.root`) |
| `build_scale_dummy(name, kid_post=True)` | 0.95 figure, 1.45 post | sheet helper only |

`build(kind, name, **kw)` builds by key from `BUILDERS`.  The crown is not part of this kit.

## Shot snippet

```python
import sys; sys.path.insert(0, '/home/user/gimkit_movie/models/props')
import model as props
gate = props.build_portal('PlazaGate', mode='cyan').place((6.0, 0.0, 0.0), rot_z=180)
sign = props.build_day_sign('PlazaSign'); sign.place((3.0, 2.5, 0.0), rot_z=-30); sign.set_day('fri')
bolt = props.build_bolt('Bolt01').place((1.2, 0.0, 0.55)); bolt.set_glow(1.0)
bolt.root.rotation_euler.z = 0.3 * frame_number          # spin the pickup; keyframe .root as usual
```

Held props: parent `.root` to the hand bone / object (`shield.root.parent = hand`); the shield
origin is the grip and the dome points along the root's +X.  Cap: put `.root` at the top of the
head (rim plane about 0.07 below the crown of a 0.95 figure) and tilt it a few degrees.

## Sheets

```
python render_sheet.py                 # sheets/props.jpg and sheets/props_states.jpg (about 3 min, CPU)
python render_sheet.py --draft         # small fast versions in the scratch dir
python render_sheet.py --only=portal   # single cells (scratch dir); keys are in CELLS / STATE_CELLS
```

## Known weak points

- Glow is plain emission; the film comp should add bloom to the bolt, shield, portal and lamps.
- The portal membrane is a spiral-banded mesh with flat emission: it only turns when a shot
  calls `set_swirl(deg)` (or keyframes `parts['membrane'].rotation_euler.y`), and it has no
  depth or refraction.
- The map folds by formula, not cloth: the half fold passes through itself slightly between
  `open` 0.05 and 0.3, so cut around that range or keep it short.
- Boots are rigid shells (no ankle flex, no rig); the wings and nozzles do not animate.
- Cap is sized by `radius` only; it is not shrink-wrapped to a particular head.
- Text (digits, day names, TODAY) uses Blender's built-in font.
