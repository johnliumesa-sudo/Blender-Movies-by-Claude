# Episode 7 — temp run report, Thu 24 Dec (branch temp-ep7, WIP)

Base: gimkit-movie @ c330c40. Only `3d/gimkit_movie/movie/ep7_body.py` was edited (it is episode-7 code, so no new
ep7_*.py and no runner hook is needed). No .blend or full render was pushed.

## How the shots were picked
A full ep7 build did not fit in the run (see "Shared-code notes": ~10+ min per shot with pets). So I built 4 candidate
shots with `gk_ep.py 7 out.blend --only ...` and checked them with frame strips. I picked them from the director's
known faults and from reading the body against `script_v3/ep7_notes.md`:
- `heal`: the King stayed purple after he was healed (a known fault). v3 requires the whole body to turn green, crown down, in one unbroken shot.
- `collapse`: the kids "walked" down to z = -6 through the solid cliff, off screen, and the shot then cut to the King. The fall was never seen.
- `king_rises`: the chasm read as a flat grey cliff wall with no fog; the King rose on a linear ramp; the kids flinched in unison.
- `arena_exit`: the CLOCK OUT sign was cut by the top of the frame; Dagon flew through Jack's head; the kids marched line-abreast. Other sets could also show in the distance (sets 300 apart, camera clip 600).

## What changed (all in ep7_body.py)
- **Other sets are never visible**: each shot keys `hide_render` so that only its own set renders. `shot` is wrapped to record each shot's set, and `_hide_other_sets()` runs at the end of the body. This applies to all 27 shots.
- **King skin**: the King's body gets its own material copy. A keyed "Wipe" value turns the purple areas green from the crown down, with a glowing band at the wipe front. It is purple before `heal`, wipes between 9.0 and 14.2 s of `heal`, and stays green after. The green drips and skirt stay green.
- **heal**: one unbroken push-in over the kids' heads (between Jack and William) into the King for the whole wipe. This replaces three cuts, one of which put the camera inside William's head. The axolotl is moved clear of the rope post. The kids celebrate on their own beats. The end hold is wider.
- **collapse**: the far cliff is rebuilt around a 5 x 4 grid of floor tiles. The kids and pets back away on their own beats. The tiles tremble from 9.3 s, then unload in a ripple. Everyone drops with eased gravity (a knee dip first, the "fall" pose, tilts), Dagon flares up and then dives after them, and a crane-style tilt-down follows them into the fog. The empty-pit hold is shortened, then the shot cuts to the King recoiling.
- **Chasm fog**: a principled-volume fog bank with a noise-structured density fills the chasm and the tile pit, in place of the flat cliff face.
- **king_rises**: the King surfaces early in the first hold with eased surge, overshoot and settle, then a squash before the shout and a cheer pose on the shout. The kids and pets flinch on staggered beats and give ground. The opening over-shoulder framing is off-centre and the last hold is wider.
- **arena_exit**: the kids file to the door on their own beats. Dagon flies above them. Finx runs ahead, sits and looks back. A light from the glowing door rims the kids as they near it. The walk is now an eased tracking shot. The door shot keeps the sign and the kids in frame. The first hold is the ep6 hand-off framing and is kept, with small idle looks added.

## Critic scores (one subagent, frame strips only, 7 checks)
| shot | pass 1 (after first fixes) | re-check (final) |
|---|---|---|
| arena_exit | 4/10 | 4/10 |
| king_rises | 5/10 | 5/10 |
| heal | 3/10 (camera inside a head) | 5/10 |
| collapse | 4/10 | 4/10 |

**No shot passes** (8/10 needed, with every check at 2). The episode is clearly better than the base: the King now changes colour,
the fall is on screen, no frame is black and no other set is visible. Still, it is WIP against the standard. Before and after strips are in
`reports/ep7_temp1224_strips/` (`before_*` = base c330c40; `r2_*`/`r3_*` = final).

## Faults still open (honest, WIP)
From the critic's re-check, by shot:
- **arena_exit**: at the door (final hold) the kids clump and overlap one another, and the axolotl is hidden in a kid. Lighting is still flat pastel; the door rim light is too weak to read. Dagon covers the CLOCK OUT sign, and the tree blocks part of the door. The tracking hold is too low and too close: heads are cropped and no faces show. Nobody steps through the door.
- **king_rises**: the chasm fog renders as a flat opaque lavender plane (the volume needs a lower density and a gradient so it reads as mist). The first 3 s are a dead hold. The rise has no stretch; the only squash is before the shout. The pink fog-pixel cubes hang still in the sky. The skirt may pass through the planks. The rail crosses his body in the last hold. The kids' flinches are not visible (only the back of one head is in frame).
- **heal**: the wipe front shows a hard pale band and a lavender fringe (soften the band and widen the mask falloff). The push-in still crops his mouth at the end. The kids' celebration at the end reads as a frozen line-up. The axolotl overlaps William in one tile. The low-poly axolotl does not match the smooth gims (a model issue, not this shot's).
- **collapse**: the backing-away still reads as lockstep, and the pets lie flat. The tremble does not read at strip sampling. The pit is a square box with hard walls (it needs fog or soft walls), so the falling figures read as smudges. The King's reaction hold is near-static. Dagon hangs still overhead until the drop. The cut from the low front angle to the overhead is unmotivated (a whip or a look-down motivation is needed).
- **Not checked**: the other 23 shots of ep7 (no full build fitted in the run). The per-shot set hiding is untested on them, but it is mechanical.

## Shared-code notes for Nightshade (not edited by me)
1. **Build speed**: `models/pets/petbase.apply_pose` and `petkit._aim` / `ik_two_bone` / `hold_orientation` call `bpy.context.view_layer.update()` several times per bone per frame. With 4 sets in the scene, a 20 s shot with the 3 pets takes about 10-15 min, and a full ep7 build takes hours. Batching the updates (one per pet per frame) or evaluating only the pet armature would make full-episode stills possible.
2. **ep7_body.py is still the v2 script.** v3 (`script_v3/voice_script_ep7.md`, ep7_notes.md) cuts `scout`, `crates`, `glitch_watch`, `fog_patch`, `far_side`, `plead`, `slam`, `charge`, `apology`, `collapse`/`landing` as written, adds `boot`, `lamp`, `top_up`, `hatch`, `let_go`, `give` and `floor_drops`, and says "the fight is not won by hitting" (no slam, no charge). The episode needs a v3 re-stage. My `collapse` fix already follows v3's ending (the tiles unload into fog, with no height meter), so it can become `floor_drops`.
3. The per-shot set hiding could move into `gk_ep.shot` for every episode. The same distant-set leak exists wherever sets are 300 apart with clip_end 600.

## Final pass (asked by Nightshade, 9:10-9:45 PM)
Changes: the frame is now 1920x804 with horizontal sensor fit (set in ep7_body.py; it should move to the runner). The chasm fog's density now grades with depth (none at the top, so there is no hard lid) and fills the tile pit. The wipe band and the purple-mask falloff are softer. The heal push-in is reframed for 2.39. At the door the kids are spread out, there is a key light plus a stronger door rim, Dagon is moved off the sign, and the kids glance back. In collapse the kids back away with different timings and gaits (run/walk), everyone looks down at the floor in turn, the King breathes in his reaction hold, and Dagon drifts instead of hanging still. Strips: `ep7_temp1224_strips/final_*.jpg`.

| shot | base→pass 1 | re-check | final |
|---|---|---|---|
| arena_exit | 4 | 4 | **4** |
| king_rises | 5 | 5 | **5** |
| heal | 3 | 5 | **6** |
| collapse | 4 | 4 | **5** |

**Still no shot passes.** Faults the critic still sees at the final pass:
- arena_exit: the tracking hold is a low, close view of the backs of heads; at the door the kids sit low in the frame in stiff poses; Dagon still overlaps the sign in one tile; the axolotl is cut at the right edge.
- king_rises: the King sits on the end of the bridge deck rather than visibly rising out of fog. He has green stripes while fogged (that is the model's paint; v3 wants him all purple, which needs the wipe to cover the stripes too). The fog-pixel cubes are static. The acting is mostly a held pose.
- heal: the axolotl clips into the kids in tiles 2-3; the reaction cutaway (tile 6) interrupts; the wipe reads as stripes and blotches because only the purple areas change; the last holds are near-identical.
- collapse: the opening row of kids is static, with a bridge post between them; the axolotl overlaps William; Dagon is cut by the top edge; the pit fog reads as a flat purple block. The critic also reports an orange pet left on the bridge in the King's reaction (unverified; probably a mis-read of the bridge end).

## Last round (asked by Nightshade, 9:43-10:15 PM): heal and king_rises
Changes:
- The King is **fully purple** while fogged (his green drips and skirt are repainted purple too). The heal turns him fully green with **one height-only gradient band** from the crown down, so there is no stripe mask.
- The axolotl walks round William's far side. A per-frame check of the built heal shot (every 2nd frame, root-to-root, xy) gives a minimum clearance of Jack 1.46 m, William 1.19 m and Emma 2.21 m, so no kid is within a gim-plus-pet radius (0.95 m).
- king_rises: the King now oozes up through the deck as a scaled puddle that swells, stretches, overshoots and settles, inside a fog plume that shows only while he surfaces. The chasm fog has more noise contrast.
- Fog materials now have an explicit transparent surface. Even so, the plume's keyed density and its radial falloff did not show up in renders (the plume still reads as a soft glass sphere), so it is limited by visibility keys instead. **Open bug**: find out why the volume density drives have no visible effect, or replace the plume with layered cards.

Fresh critic pass: **king_rises 4/10** (was 5), **heal 5/10** (was 6). Both FAIL. The critic's reasons:
- king_rises: the plume reads as a hard glass sphere and the rise reads as a flat disc on the planks. His mouth never opens for the shout (the King has no open-mouth shape). The rail and posts cut across him, and he is wider than the bridge. The foreground kid is an unlit blob.
- heal: the axolotl is out of frame during the transformation, so the heal contact is never shown. After the cure his face turns sad, not relieved (a brow and expression rig is needed). The kids' celebration still reads as frozen. A purple streak is left in tile 11. The tile-6 insert is unmotivated.
Strips: `ep7_temp1224_strips/final2_*.jpg`.

## Extra round (10:18-10:30 PM): heal and king_rises
Changes:
- The cured King's brows go to neutral (they were tilted sad) and his frown flips to a smile at 14.6-15.4 s of heal. That expression holds in the later shots.
- The heal push-in is reframed so the axolotl and its healing glow stay in frame for the whole change, and the glow lasts to the end of the wipe.
- king_rises: the volume plume is switched off (it rendered as a glass sphere), and the last hold frames the King between the rails.
Critic: **king_rises 4/10, heal 4/10**. Both FAIL. Strips: `final3_*.jpg`.
- king_rises: there is no open-mouth shout, so the squash leads to nothing. The foreground kid is an unreadable dark dome. The chasm fog still reads as flat planes. The cut from tile 10 to 11 is close to a jump cut, and the crown touches the top edge.
- heal: the axolotl's body is cropped below the frame, so the orb floats. Several holds crop characters (the King's eye, the red kid's face). The slime skirt spills past the deck edge and posts cut through it. The wipe starts pale/lavender with streaks. The celebration is static.

Floor fix from `trailer-joined`: I did not check it out onto this branch. This run's rule is that shared code (`gk_sets2.py`) changes only go to Nightshade as a note. Also, `trailer/floorcheck.py` reads scene "Trailer" and frames below 1038, so it cannot measure ep7 as written and I have no feet-under-floor counts for ep7.

Open bug for whoever continues: the volume materials (`ep7_chasm_fog`, `ep7_plume`) render as if their keyed density and falloff nodes had no effect. Check the volume step settings at low samples, or the node-socket keyframes.
