# Episode 3: temp worker report, Thu 24 Dec (WIP, not passing; updated 10 PM after Nightshade's second brief)

Branch `temp-ep3`, base `gimkit-movie` c330c40. Only `movie/ep3_body.py` was edited. No shared code was changed and no hook is needed.

## Method
- Built the full episode (`gk_ep.py 3`, 30 min) and rendered stills every 5 s (108 frames, 480x270, 6 samples).
- Picked the weakest shots from the stills. Rebuilt with `--only dark_lamp,diner_hire,system,pay,setup,race` (5.5 min each time).
- Rendered frame strips and ran one critic pass. Fixed what clearly failed, then ran one re-check.
- Before and after strips are in `reports/ep3_temp1224/`.

## What changed (all in ep3_body.py, marked `ep3 fix 12/24`)
1. **dark_lamp** (shot 1). Before, the pixel cubes filled the frame, the lamp could not be seen, and the camera dolly ended inside a tree (black frames).
   - The pixels are now about half size, and each has its own bob, drift and spin.
   - The camera does a slow pull-back along the street, so the lamp head and pixels read.
   - **This breaks the ep2 -> ep3 hand-off frame**: it now starts at (34.2, -1.9, 1.05), lens 35, not at (36.4, -1.2, 0.9), lens 40. Either ep2's last camera follows this, or ep3 goes back to the old start.
2. **Chef Byte was standing inside the diner counter** (counter y 4.2-5.0, Chef at y 4.9). Only his hat showed. This affected `system`, `pay`, and the first 2 s of `diner_hire`.
   - He is now staged in front of the counter in all three shots.
   - The gap behind the counter (0.7 m to the shelf) is narrower than a gim, so no gim can ever stand there. That is a set fault for the Sets team.
3. **system**:
   - Jack and Emma run off-beat loops on separate lanes.
   - William points on his lines and glances after each runner. Chef has a look and a hop.
   - The camera plan uses 3 setups on one side of the counter: a diagonal wide, a William single, and a Chef single.
4. **setup**:
   - The Mayor stood inside the fountain basin (z 0.4, r 1.2 < 1.3). He now stands in front of it, with point, look and hop beats.
   - Townsgim walk targets are kept clear of the fountain. Sprocket's runs go round it, not through it.
   - Hops vary in height.
   - The wides are keyed by hand from one side, with no axis reversals.
5. **race**:
   - The five runners no longer leave on the same frame. Starts are staggered by 0-0.5 s, they get a startle beat, and they have different stances.
   - They now run a fast first leg and a slower second leg. They still finish after William, as the script needs.
   - William's close-up now faces him; it showed the back of his head before.

## Critic scores (one pass and one re-check; pass is 8/10 with all 7 checks at 2)
| shot | pass 1 | re-check | status |
|---|---|---|---|
| dark_lamp | 3 | 5 | FAIL |
| system | 3 | 3 | FAIL |
| setup | 4 | 4 | FAIL |
| race | 3 | 3 | FAIL |

The stills and my own look at the strips show clear improvements: no more interpenetration with the counter and fountain, a readable lamp, no back-of-head close-up. But no shot passes. Honest status: **WIP**.

## Faults still open
- **2.39:1**: every frame is 16:9, and no shot is composed for scope. This needs a film-wide decision: a letterbox in the compositor, or a resolution change. That is shared runner work.
- **Script mismatch (big)**: `ep3_body.py` and the ep3 mix are still the **v2** script. The script of record (`script_v3/voice_script_ep3.md`) is a different episode:
  - the day starts at the edge, at dawn;
  - there is no bedtime or window scene;
  - Blastball and Snowbrawl stalls are new;
  - the **Bolt Dash is a Don't Look Down climb**, not a street race.

  So the "game modes must match the real games" fault cannot be fixed in shots alone. It needs the v3 rebuild, including new voices, a Don't Look Down set built from real references, and the director's references.
- **system**: the wide lens (24 mm) bends the room, and the back wall blows out. The runners are hidden behind booth backs at times, and Jack is cut by the left edge. The Chef single holds about 3 s with little motion.
- **setup**:
  - Townsfolk crowd and cut into the Mayor's singles; a pink gim sits in the foreground.
  - The bolt sculpture is cut by the top of the frame.
  - The Mayor "directs" with body hops and turns only, since gims have no arms. That needs a bigger squash/lean pose in shared `gk_anim`.
  - Nobody actually carries bunting; that needs props.
- **race**:
  - The start still reads as a block, because the 0-0.5 s stagger is too small to read in a wide.
  - The runners show no forward lean or anticipation crouch; that needs a run pose in `gk_anim`.
  - The camera framing makes the direction of travel unclear.
  - The noon light is flat.
- **dark_lamp**: there is no foreground layer and no rim light on the pole, so nothing says "edge of town".
- **Lighting**: the "day" look is flat across the episode, with no rim. That is the shared `LOOKS` table.
- **Shots not touched**, noted from the stills:
  - porridge and energy_rule use back-of-head framings.
  - rush has several confusing holds.
  - speech and bolt_day still put the Mayor at (0, -1.05, z 0.4), standing on the fountain water.
  - The Chef is behind/inside the counter in `rush` (y 5.4).
- **Other sets visible in shots**: none seen in the 108 stills of this episode.

## Second pass (Nightshade's brief, 9:15-10:40 PM)
Done in ep3_body.py:
- **2.39:1**: 1920x804 with sensor fit horizontal, set at the top of the shots section. The full episode was rebuilt and re-checked at 804.
- **Per-shot key and rim area lights**: `shot()` is wrapped for ep3 only, because `cover()` and `scene()` call it by global name.
  - For each shot, a key light is placed on the lens side (40 deg off, 2.6 m up) and a rim light behind the subjects.
  - Both are keyed on only for that shot. Energy per look is in `KR_E`; indoor is halved after a test showed blow-out.
- **Mayor off the fountain water** in `bolt_day` and `speech`: he now stands on the ground in front of the fountain, at (0.3, -1.95).
- **Chef out of the counter** in `rush`: he now stands in front of the counter, at (7.7, 3.0).
- **Diner wide**: now keyed from the far corner at 30-32 mm (was 24 mm), on the same side of the room as the singles.
- **setup**: the folk who start near the Mayor now enter from the north, so they do not walk between him and the lens.
- **porridge and energy_rule**: the wides now come from the far side of the table.
  - I also tested planned singles from the faces' side, but Pops and the kids still read from behind (the shared turn-to-speaker logic and the room walls win). I reverted that, so it is **not fixed**.

Final critic pass, at 2.39:1:

| shot | score |
|---|---|
| dark_lamp | 3 |
| system | 4 |
| setup | 5 |
| race | 3 |

All FAIL. Strips are in `reports/ep3_temp1224/*_239.jpg`.

New faults from the final pass:
- **dark_lamp**:
  - The lamp head still glows warm, which contradicts "dead". `dark_edge()` only zeroes the edge-lamp glow material, so the warm glow comes from something else on the lamp; check it in the set.
  - The lamp head touches the top of the 2.39 frame.
  - The pole base is never seen.
  - A small dark rectangle floats on the horizon.
- **system**: the back wall and window still blow out (indoor key plus the set's own lights). The Chef single holds 3 s frozen.
- **setup**: the lamp globe and the bolt sculpture are cut by the top of the 2.39 frame. The Mayor's singles are near-repeats with only a blink.
- **race**: the start still reads as lockstep. There is interpenetration in the (JackGim, Astro) hold.

**Hand-off break:** episode 2's last frame is camera (36.4, -1.2, 0.9) -> (38.5, 0, 1.5), lens 40. Episode 3's `dark_lamp` now starts at (34.2, -1.9, 1.05) -> (38.5, 0, 1.55), lens 35. Episode 2 was not changed, so this seam jumps until one side is changed.

Checked in the full 1920x804 rebuild (stills every 5 s):
- **rush**: the Chef stands clear of the counter.
- **bolt_day and speech**: the Mayor is off the water, but at (0.3, -1.95) he now stands at the front edge of the crowd box (y -4.0 to -2.2), so he blends into the crowd.
  - Better: a small podium or crate beside the fountain, a set prop for the Sets team; or move the crowd box south by 1 m. Not done tonight.
- **porridge and energy_rule**: still mostly backs of heads (see above).
- **bolt_day**: in one hold the floating bolt sculpture sits big in the foreground.

## Third pass (Nightshade, 10:15-10:50 PM)
- **Floor fix**: `movie/gk_sets2.py` and `trailer/floorcheck.py` were checked out from `trailer-joined`. With them, the town has a day board; ep3 sets it to FRIDAY / DAY OFF.
- **Floor check** (`floorcheck.py`, adapted to an ep3 blend and a shot list; feet in frame, sampled every 6 frames):

  | shot | before fixes | after fixes |
  |---|---|---|
  | race | 1,586 of 5,651 samples under the floor (worst -0.43 m) | 12 of 4,873 |
  | setup | 107 (worst -1.42 m) | 43 |
  | speech | 169 | not re-measured |
  | bolt_day | 418 | not re-measured |

  - The -1.42 m readings are the ray hitting awnings above people, not real faults.
  - The race culprits were real. Emma stood inside the kerb in all 1,038 samples (-0.10 m); she now stands at y 2.8. Runners finished inside the fountain rim (-0.40 m); the finish line is now at x -2.6.
  - setup's remaining 43: Sprinkle walks into a bush (34 samples), and a few feet clip kerbs. Still open.
- **race (start)**:
  - Launch beats are now 0 to 0.95 s apart.
  - Each runner does a crouch-and-spring hop before launching, glances at its neighbour, and runs at its own pace.
  - The start line is ragged.
  - Jack has his own lane; he shared Astro's lane, so they overlapped.
  - Critic: 3 -> **5/10**. Open: the pack still reads as one block in the wide, the close-up is too tight and cuts the head, and William strolls with no lean.
- **setup**:
  - The Mayor stands on a wooden podium in front of the fountain, also in bolt_day and speech, and the crowd there is 0.7 m further back. He now reads clearly in the wides.
  - Critic: **4/10** (the previous 5 was at 2.39 before the podium). Open:
    - The cuts between wide and medium are unmotivated.
    - The Mayor's acting reads as a frozen hold: hops and looks are too small, and gims have no arms.
    - The lamp globes blow out.
    - The bolt sculpture is cut by the top of the frame.
  - The podium contact (the Mayor sinking into it) was fixed after the critic, by lifting him to z 0.33.
- **The day board text cannot be keyed** (Blender text body), so it shows one day per episode build.
