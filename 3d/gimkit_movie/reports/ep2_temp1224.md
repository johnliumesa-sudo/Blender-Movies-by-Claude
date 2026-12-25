# Ep2 temp worker, Thu 24 Dec 2026 (branch temp-ep2, base c330c40) — WIP

## Method
Built ep2 in full, then rendered stills every 5 s (108 frames, 512 px, 8 samples). Picked the weakest shots:
- **mayor** (plaza): the plaza bolt/pillar grew straight out of the mayor's hat (camera dead on the axis). The crowd hopped in near-unison (offsets of 0.1 s). A crowd reverse crossed the axis.
- **gate** (clock-out): the kids were tiny or showed their backs for the whole dialogue. Sprocket turned *away* from the kids after punching out. The two-shot camera was **inside a crate stack** (gk_direct then re-aimed it to an ugly over-the-shoulder).
- **diner** (80 s): the booth reverses (KW/KE) sat 0.9 m behind the near gims, so a blurred head filled half the frame. The Chef was cut at the eyes by the counter.
- Whole episode: rendered 16:9, with no depth of field anywhere.

## Changes (ep2.py only)
- 2.39:1 scope for the episode: 1920x804, sensor fit HORIZONTAL (keeps the horizontal field, crops top and bottom).
- New `dof(keys, end)` and `dof_from(holds_seq, end)`: per-hold focus distance and f-stop (shallow at 35 mm and up), keyed for the shot only.
- mayor: every camera now sits on the south side of the mayor-crowd line (no axis jump). The mayor is shot 3/4 from the SW, on the right third, looking into space on the left, with the pillar pushed to the frame edge. He stands slightly higher on the rim and makes two looks across the crowd. Crowd reactions are per persona: lag 0.1-1.7 s, varied hop heights, about 20% skip the first hop, plus random second hops, neighbour looks and early glances.
- gate: Sprocket turns to face the kids. Each kid turns to him on its own beat. Dialogue beats added (William's look, Emma's hop, Jack's glance). New cameras are clear of the crates: the opening crane ends on the runners, then a wide two-shot from behind the kids with a slow drift, a frontal 30 mm group single from beside Sprocket, and a 28 mm walk-off. Hold indexes 1-2 added to gk_direct.KEEP. Three area lights added (back-wall wash, rim, cool fill) in the GATE set. The walk to the door is staggered (different start times and paces).
- diner: KW/KE are now clean 42 mm singles from the aisle, with the near pair out of frame and headroom kept. The Chef is shot from above the counter at 30-35 mm. The Pops camera is raised clear of the table. Every locked-off hold is a slow eased push-in (5%) via `drift()`, so repeated setups are never frozen.

## Critic (one pass + one re-check, frame strips of the three fixed shots)
| shot | pass 1 | re-check | checks at 2 on re-check |
|---|---|---|---|
| mayor | 4/10 | 4/10 | none (all 1) |
| gate | 3/10 | 3/10 | none (staging 0) |
| diner | 4/10 | **6/10** | lens, contacts, variety |
**No shot passes (8/10 with all 7 checks at 2 needed). This is WIP.**
The fixes that clearly worked were the diner singles (no head blobs, eased drift on every hold), mayor no longer stacked on the bolt, gate camera out of the crate, Sprocket facing the kids.
Re-check faults still open (from the critic):
- mayor: pushed too hard to frame right; pillar/bolt makes a tangent; crowd wide → tighter crowd angle reads as a jump cut; crowd hop
  reactions too small to read at this distance (no anticipation/landing squash); mayor's base reads as sunk in the fountain water; flat light, no rim.
- gate: in the two-shot Sprocket (the speaker) is half hidden behind the kids' backs; coverage flips in front of / behind the kids
  (screen direction); black void above the set (no ceiling); kids overlap; walk-off still reads as one cluster; navy kid pops into a lean for one tile (gate_act tile 10).
- diner: overbright, clipped whites, no motivated key; cap kisses the frame top on Sprocket's single; static listeners/chef in close-ups.
Check strips: reports/ep2_temp1224_*.jpg (re-check versions).

## Round 2 (Nightshade follow-up, 21:07-21:30): changes and final critic
Changes in ep2.py:
- `listen()` local listener layer, enabled for mayor/gate/diner through `LISTEN`: weight-shift rolls every 1.6-3.4 s on each actor's own clock,
  eye and body turns toward whoever speaks a beat after each line starts, and small nods. It leaves an actor alone while it walks. gk_life is untouched.
- `shot_light()`: area lights that burn only during their shot. Mayor key + warm rim + crowd sunset rim; gate kid rim; diner window key + counter rim.
  Diner house lights cut from 220 to 120.
- mayor: moved onto the stone rim (MPX -1.25, z 0.43), out of the water; camera far enough south that the pillar stands clear of him;
  crowd hops 0.3-0.6 high, desynced; the last crowd close-up gets a new angle (no same-axis jump).
- gate: a ceiling and a south wall close the black void; the two-shot camera is raised so Sprocket stands clear between the kids;
  the walk to the door is spread wider and staggered; the walk-off and door-reveal holds are kept as written (gk_direct was flipping them).

Final critic (one pass): **mayor 5/10, gate 3/10, diner 4/10. None pass.** (Diner went from 6 to 4: this critic was stricter about
headroom, the jump to the chef, and overexposure; the lights cut was not enough.)
Final open faults:
- mayor: eyelines don't connect (crowd looks at the lens, mayor faces screen-left); tree behind his head; yellow bolt shaft cropped
  at the top of frame reads as a prop error; front row still too still in the reaction; the mayor's only reaction is closing his eyes.
- gate: **kids interpenetrate (red and navy)**, a contacts fail, likely the walk-in paths plus gk_sep. Sprocket is still small or distant
  in the two-shot; a foreground crate block in tile 3; the lineup close-up crops all three; the door glow blows to white; the kids barely act in 5-9 s.
- diner: headroom (chef's hat, Emma) still cut in 2.39; blue gim cut at the right edge; chef side to front cut is unmotivated;
  still overexposed (needs the look itself darker, not just the house lights); listeners only blink (the layer's rolls are too small to read in singles).
Final strips: reports/ep2_temp1224_*.jpg (replaced with the final versions).

## Round 3 (Nightshade follow-up, 21:30-21:55): changes and final critic
- gate: the kids run in on parallel lanes 1.3 m apart, clear of the low crates, then walk off on separate lanes. Sprocket takes a lane by the wall.
  **Body clearance is checked numerically on every frame** (scratch tool clr.py: root-to-root distance, bodies are 0.565 m radius, so 1.16 m are needed with 3 cm to spare):
  the minimum is now **1.32 m** (it was 0.89 m, a real 0.2 m overlap). Door-reveal camera unblocked, walk-off camera pulled back.
- listen(): weight-shift rolls doubled (0.1-0.2), nods doubled, and eye darts added every 2.5-5 s (each brings a blink).
- diner: exposure -0.7 EV keyed for the diner shot only (`exposure_for_shot`). Chef singles and the chef walk-up raised for headroom.
- mayor: crowd reverse moved to the south side, so the crowd looks screen-right and the mayor screen-left (eyelines meet). The plaza bolt is
  hidden for this shot only (`hide_for_shot`): its shaft only ever showed cropped at the top of the 2.39 frame. **Continuity note:** the bolt is visible in the neighbouring street shots.
  Last close-up moved clear of Emma.

Final critic (one pass): **mayor 6/10, gate 4/10, diner 6/10. None pass.** (Round 2 was 5 / 3 / 4.)
Final open faults:
- mayor: Emma's red head is in the foreground of every crowd shot; the crowd's front row stays still in the reaction (only the back rows hop);
  the mayor holds one pose for 7.5 s; the pillar still makes a tangent beside his head.
- gate: Jack's hair half-hides Sprocket in the over-the-shoulder; opening too wide, Sprocket tiny; flat light, the door blows out to white;
  Sprocket barely acts while talking; at the door red and navy *look* overlapped (parallax: measured clearance is 1.32 m).
- diner: the tabletop slices across Pops' face (tile 8); chef close-ups now have too much headroom; blue static while red talks;
  **the shakes float**: the cup sits at red's mouth with nothing holding it (the gims have no arms, so the staging needs a straw or the cup on the table).
  Seated booth pairs sit 0.4 m apart, which must overlap: hidden by the framing, but not fixed.

## Round 4 (22:18-22:45): floor fix merge, feet check, diner seating and shakes
- Merged `movie/gk_sets2.py` (floor fix) and `trailer/floorcheck.py` from origin/trailer-joined (no other files).
- `movie/ep2_floorcheck.py`: floorcheck adapted to ep2 (opens the blend, shot lengths from ep2_cues.json, optional shot list, optional probe height).
  **Feet under the floor, mayor+gate+diner, merged floor fix, sampled every 6th frame, only feet in frame:**
  | probe | gate | mayor | diner | total |
  |---|---|---|---|---|
  | 1.5 m (trailer default) | 169/529 (worst -0.29 m) | 1364/2964 (-0.63 m) | 198/879 (-1.50 m) | **1731/4372** |
  | 0.2 m | 167/529 (-0.055 m) | 1364/2964 (-0.149 m) | 150/874 (-0.194 m) | **1681/4367** |
  The 1.5 m probe hits overhead things (table tops, lamps, bunting), which accounts for the -0.6 and -1.5 m worst cases. With the 0.2 m probe the depth is
  shallow (a few cm), but nearly half the mayor samples are under. That is still OPEN: not diagnosed or fixed tonight (suspects: the foot
  roll/pitch keys in the gim rig putting the toe or heel below the root, the yellow line decals in the gate, curbs).
  "above5cm" counts (hops and dangling seated feet included): gate 115, mayor 56, diner 455.
  After the diner re-stage (final build): diner 131/620 under at the 0.2 m probe (worst -0.194 m), 139/620 at 1.5 m (worst -0.74 m).
- Diner, re-staged so no bodies overlap (the booth seated two 1.13 m wide gims per 0.9 m bench):
  the middle booth is widened for this shot only (benches out 0.4 m, backrests out 0.62 m; the neighbouring booths' near halves moved out of the room
  and out of gk_resolve's range). Jack and William get one bench each, Emma pulls up at the aisle end, Mama stands at the aisle, and the Chef stops clear of Emma.
  gk_resolve shoved Jack onto the table edge (cause not found), so ep2.py wraps ST.resolve for the diner to keep him on his seat after 5.1 s.
  **Measured from 6.5 s on (everyone seated or standing):** the closest pair is 1.14 m between centres (Dot and Sprocket while Sprocket walks to his stool,
  Jack and Sprocket at 1.15 m); everyone else is >= 1.16 m. **Still open:** the entrance column at 0-6.5 s overlaps (pairs down to 0.84 m as
  they funnel through the door).
- Shakes: one per kid, standing on the table top (bottom at z 0.45). When drunk they shrink down onto the table (the pivot was the cup centre, which is why they floated).
- New cameras for the seating: KW/KE singles from the window corners (the other kid out of frame), an Emma single across the table,
  and the Chef walk-up from the aisle side. No critic pass on round 4 (time); checked by strips and numbers only.

## Faults still open (honest list)
- Lighting is flat and high-key in town and the diner (no rims). That needs the shared look/lighting code (gk_anim LOOKS / set builders): note for Nightshade.
- Seated and standing listeners barely act (no breathing or weight-shift layer for gims while they hold). That is shared code (gk_anim/gk_life): note for Nightshade.
- Feet are rarely visible in diner singles; contacts are not checkable there.
- Shots not touched: peek, caught (kids' backs in its last hold), town_reveal, street_walk, coinz, empty, dot, nana, walk_home, home, window, edge.
  2.39 was applied to them but not re-checked: tops of heads may now be cropped in close-ups (e.g. window, home).
- Story/script: ep2.py still follows the old v2 script, not script_v3 (no `hide`/`the_lie`/`almost`/`sleep_talk`, no brow-peel,
  the Coinz stall still sells speed boots/shields for energy instead of trails/stickers for GimBucks, and the Virus lines are the old ones).
  That needs a re-voice and a rebuild of the episode structure, which is out of scope for tonight.
- No game modes appear in ep2, so there was nothing to match to real Gimkit modes here.

## Notes for Nightshade (shared code, not edited)
1. Master spec says 1920x1080; the standard says 2.39:1. Either all episodes go to 1920x804 or bars are added at encode. ep2 is now 1920x804.
2. gk_direct re-aims any hold that scores badly, but it cannot tell "camera inside set geometry" from "bad aim". It should flag a camera inside a mesh.
3. stills.py/strip.py: with `--only` builds, markers of skipped shots are missing, so the end-of-shot frame should come from ep2_cues.json.
4. Gims need an idle layer (breath squash, eye darts, weight shifts) in gk_life for every hold; the critic marks "frozen listeners" in every shot.
