# Episode 6: temp run, Thu 24 Dec 2026 (branch temp-ep6, WIP)

Base: gimkit-movie @ c330c40. Only `movie/ep6_body.py` was edited. No shared code was changed.

## How the shots were picked
- Built ep6 with `gk_ep.py 6` in three `--only` parts, because a full build takes about 50 min. Rendered stills every 5 s at 480 px.
- The weakest shots found:
  1. **through**: from 7.6 s the camera dollied into a prop of the gate set (a cone at y 2.7) and then sat in front of the gate's glowing sign, so the frames went pure white. The middle hold was nearly black.
  2. **The quiz rounds** (round1-3, freeze, final_q): the big screen was a plain text board ("ROUND 1 / 12 x 12 = ?"), not a Gimkit question screen. At 2.39:1 the wide shots cut off the top of the screen. The close shots cut off heads, and one camera sat inside Quizmaster Q. Energy-bolt pickups from a collect mode floated in front of the lens.
  3. **Sets visible across shots** (NOTES fault 5): the GATE, PETPARK and ARENA sets all stand in the scene at x 0, 300 and 600, and the camera can see 600 m.
  4. **onward**: the three pets walked in exact unison (same start, end and speed).

## What changed (all in ep6_body.py)
- **Gimkit-style question screen** (`qscreen`), used in round1, round2, round3, freeze and final_q:
  - ROUND n / 5 counter, the score, and a countdown timer that ticks once a second and turns red under 5.
  - The question, and four coloured answer tiles A red, B blue, C yellow, D green, in a 2 x 2 grid with the answers on them. The colours match the floor pads.
  - On the answer, the right tile flares, the others go dark, and the stamp reads CORRECT +150 or FOG +150.
- **Set layers** (`sets_on_layers`): during each shot every set except the one being filmed is scaled to zero, and its lights are hidden. The keys sit at both ends of every shot.
  - Bug found and fixed tonight: the first version keyed only shot starts and tried to set CONSTANT interpolation. Blender 4.5 layered actions hide `.fcurves`, so the sets shrank part-way through each shot. The critic strips up to v4 were made with that bug.
- **2.39:1 frame**: `S.render.resolution_y = 804` in ep6's pre-shot section.
- **Depth of field on every camera hold**: f/2.8 on lenses of 45 mm and up, f/11 on wides. Focus is set to the hold's target.
- **Quiz cameras**:
  - `MED()` gives eye-level medium shots and two-shots of the contestants from the screen side, with headroom for 2.39. It never puts the lens inside Q.
  - Q close shots are taken from between the contestants, at their eye line.
  - The wides over the contestants (`REV`) now frame the whole screen, with a slow push-in.
  - A small rim light sits behind Q.
- **through**:
  - The camera no longer passes through set geometry. The last hold now looks at the door as they go through.
  - A key light and a rim light are added where the walk happens. The set's own lights sit at y 0-1.4, away from the kids.
  - The door glow and gate lights are toned down.
- **onward**: the pets move on their own clocks. Finx scouts ahead and doubles back, Dagon drifts, and the axolotl dawdles and hops.
- The collect-mode energy bolts in the arena are hidden in ep6.

## Critic (one pass plus one re-check, frame strips only)
| Shot | pass 1 | re-check |
|---|---|---|
| through | 2/10 | 3/10 |
| onward | 3/10 | (not re-rendered) |
| round1 | 4/10 | 4/10 |
| freeze | 4/10 | 4/10 |
| final_q | 5/10 | 4/10 |

**No shot passes.**
- The re-check strips still had the set-shrink bug. A front key light I had added also washed out the arena floor.
- Both are fixed in the last commit, which has not been re-scored (the one allowed re-check was already used). Its strips are in this folder: `ep6_temp1224_through.jpg` and `ep6_temp1224_freeze.jpg`.
- By my own eye on those strips, not the critic's:
  - **through:** the backstage set is visible again, and the void is gone. The middle hold is lit, and the last hold watches them walk into the door glow.
  - **freeze:** the arena floor is no longer washed out.

## Faults still open (honest list)
- **through**:
  - The doorway in the opening hold is still bright behind the kids.
  - The last 1-2 s show an empty door after everyone has gone through.
  - The four stand in an even row with no anticipation before they step off.
  - The cut at 3.2 s flips screen direction.
- **Quiz shots**:
  - Static holds: 6-7 s on the screen, and near-identical reaction holds.
  - Contestants are cut by the frame edge in the line-up shots.
  - The fogged team "answers" with no visible action.
  - The freeze beat reads as a frozen rig (no breath or eye darts on the hero).
  - The buzz-in hop is small, with no squash before it or settle after.
- **Pet park sets are sparse** (green plane, lollipop poles, rocks). Not touched.
- **Script mismatch, the biggest open issue.** ep6_body.py and its audio follow the v2 script: a pet park, and "three right answers" trivia with GLITCH lines. The script of record, script_v3/voice_script_ep6.md and ep6_notes.md, is different:
  - The Pet Gallery with 100 pets and GimBucks prices.
  - The real Gimkit mode **Humans vs Zombies**: two health bars at 700, drain 3 every 2 s, SABOTAGE / REPAIR / STRENGTHEN buttons, no prices.
  - Q is woken by the bell, and the one_more ending.
  
  Matching v3 needs new voices and a rebuild of chapter 12. That was out of scope tonight. The new question screen is a stop-gap that fits the v2 audio.
- **Build time:** about 2-4 min per shot (gk_resolve / gk_direct), so a full ep6 build takes about 50 min.

## Notes for Nightshade (shared code, not edited)
- 2.39:1 belongs in `gk_ep.py` (`S.render.resolution_y = 804`) for every episode. Ep6 sets it alone for now, and the other episodes' cameras will need reframing.
- Set layers belong in the runner. `shot()` should record the set and hide the other set roots per shot. Ep6 wraps `shot` itself (see `sets_on_layers`), so the runner needs no hook line today.
- Keyframe interpolation: in Blender 4.5, `action.fcurves` is empty for layered actions, so any shared code that sets CONSTANT this way silently fails.
