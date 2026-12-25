# Episode 3: temp worker report, Thu 24 Dec (WIP, not passing)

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
