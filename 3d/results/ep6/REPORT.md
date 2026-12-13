# Episode 6 – review report

Rounds done: 3 full builds, each followed by 108 stills (every 5 s). Between rounds, four small test batches
(`--only`, with and without the camera director) were used to check fixes. The sheets here are round 3, rendered
from the published `gimkit_movie_ep6.blend`. Build log: SAVED, no `UNFIXED`, no errors; 25 holds re-aimed by the
director (all in holds I chose to leave to it), the rest kept as written via `gk_direct.KEEP`.

What I checked: every still on all three sheets in each round. What I could not check: motion between stills
(no video was rendered), sound sync beyond lining cuts up to the voice schedule, and lip/pose timing.

## Round 1 (the episode as it was) – defects found
- `through`: door glow blown out to white; one hold reported UNFIXED by the director; kids bunched in the doorway.
- Park shots (`halfmap` … `after_fight`): backs of heads on speaking lines in most holds; pets hidden behind kids
  or cut by the frame edge; Dagon out of frame when flying (he renders about 0.5 m above his set height).
- `axolotl`, `tricks`, `pets_fight`: heal and shield spheres were big opaque balls that swallowed the characters.
- `names`: Sprocket and the pets stood inside one another.
- `fog_attack` / `pets_fight`: a fogged gim walked through trees; the fogged hard to find in frame.
- `onward`: dusk shot far too dark and filmed through tree trunks.
- Arena shots: the director had lifted and turned many cameras, so several frames were roof/sky or a wall wedge
  (camera near the scoreboard at x≈-7 and the exit at x≈6.6); lightning-bolt props filled the lens in `win`;
  the question panel text was small, and text and fog cubes from one shot stayed visible in later shots.
- `huddle`: a closed circle, so every angle was somebody's back.
- `regroup`: the last frame (hand-off to episode 7) was re-aimed by the director and no longer matched episode 7.

## Fixes (all in ep6_body.py)
- Every shot now has hand-written camera holds with hard cuts timed to the real voice start times
  (helper `K()`); the director is told to keep them, except a short list (`LET`) where its re-aim looked better.
- Door glow lowered; walkers go through the gate single file; Sprocket follows last.
- Park staging re-laid so speakers face the camera; pets placed in clear ground in front of the kids; Dagon's
  hover height lowered; William routed round Sprocket to the pond; the fogged routed round the trees.
- Heal/shield effects shrunk to small glowing orbs.
- `onward`: walk moved into the open, park light raised.
- Arena: cameras moved clear of the board, exit and bolts; panel text enlarged, split over two lines and
  limited to its own shot; fog cubes limited to their shot; huddle opened into an arc facing south;
  Q and kid positions fixed so close-ups are clean; Dagon's landing in `regroup` uses a move that does not spin him.
- Hand-off 6→7: the last hold of `regroup` and the first hold of episode 7 now use the same framing (`HAND`),
  and the director may not touch either.

## Round 2 → round 3
Round 2 looked far better (faces visible, panel readable, each pet clear). Fixed for round 3: Sprocket's walk
through the gate, a low `through` camera, the Axolotl close-up (was cut by the frame), a smaller heal orb,
the fog-flee camera, and the first `q_reveal` wide.

## Still present in round 3 (minor)
- `through` 0:12: the door frame with only a tiny Sprocket in it for a moment; 0:07 door post in foreground.
- `halfmap`/`rustle` 0:17–0:42: five stills of the same four-in-a-row framing; it reads as a long static stretch.
- `finx` 1:02 and 1:12, `tricks` 2:32, `pets_fight` 3:27, `after_fight` 3:47: a neighbour is cut by the frame edge
  in a close-up.
- `dagon` 1:17: Dagon enters at the very top-right edge. `axolotl` 1:37: sparse frame, Sprocket's back;
  1:42: Axolotl cut at the bottom edge.
- `names` 2:12: Finx stands in front of Emma's lower body; 2:17: William's edge and Axolotl cut by the frame.
- `fog_attack` 3:02 and `pets_fight` 3:17: the fogged are small among trees / busy frame.
- `onward` 4:02–4:12: the group walks as a tight cluster; Sprocket is mostly hidden behind Jack.
- `q_warning` 8:12: over-the-shoulder with three backs and Q small between them.
- `regroup` 8:57 (hand-off frame): wide on the panel, kids small at the bottom edge. Kept because episode 7
  opens on the same frame.

## Honest notes
- The camera director file `gk_direct.py` in this branch was replaced by the versions from the `gimkit-movie`
  branch (faster search, `KEEP` set), as the coordinator asked. I did not write or change it.
- No other shared file was edited.

## Shared-code changes I recommend
- `Act.go()` with zero length resets the actor's heading to east; a guard would remove a class of bugs
  (I used `.fly()` instead).
- `appear(obj, t0, 999)` style calls leak into later shots on the same set; clamp to the shot length.
- `group_go(along="x")` scrambles the formation when the group travels north.
- The director's score dislikes valid over-the-shoulder and panel-reading shots and re-aims them worse;
  it should leave holds that have explicit keys unless they score very low.
- Automatic coverage (`safe()` ray casts) is very slow with 10+ actors; explicit keys cut the build to about an hour.
- Arena lightning bolts sit at eye level round the pads and get into many lenses; raise or shrink them.
- The pets' "fly" pose renders about 0.5 m above the height given; the halo material is opaque.
