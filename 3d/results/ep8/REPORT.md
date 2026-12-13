# Episode 8 – review report

## Rounds
- **Round 1** – build with the original body (SAVED, 10 UNFIXED holds: tag_run x3, flag_run x2, flag_carry x2, snow_fight x2, core_light x1). All 108 stills read.
- **Round 2** – every shot re-covered with explicit camera holds and several scenes restaged. Full rebuild, all 108 stills read.
- **Round 3** – second set of fixes, full rebuild, all 108 stills read.
- **Final** – round 3 made `snap2` worse and left one bad hold in `lava_slip`; both were corrected, checked with a `--only snap2,lava_slip` test build (10 frames), then the episode was rebuilt once more. The sheets in this folder (`sheet0-2.jpg`) are from that final blend and were all read.

Shot names, shot lengths, dialogue lines and their times are unchanged: `ep8_cues.json` of the final build is identical to the one from the original body (compared programmatically). Only `ep8_body.py` was edited. The shared `gk_direct.py` on this branch is the coordinator's version taken from `gimkit-movie`; I did not edit it.

## How the body changed
The camera director re-aimed holds unpredictably and its ray casts made a build take about 2 hours. The new body gives every shot explicit holds through a small helper (`cov` / `cscene`) and sets `ST.cam_linear`, which makes `gk_anim` skip the director. A build now takes about 30 minutes and the log has no `direct` / `UNFIXED` lines – but it also means **there is no automatic safety net**; the stills are the only check.

## Defects found in round 1 and what was done
| Shot (time) | Defect | Fix |
|---|---|---|
| regroup, apart, core_light (8:00-9:00; fully pink frame at 8:27) | mode-portal sphere from shot 2 still visible and filling the lens | effects now end with their own shot (`END()`; the old code used `appear(o, t, 999)`) |
| tag_run … snow_win | holo texts of earlier shots piling up on the sign | same fix |
| jack_runs | fog pixels left from glitch_appears | same fix |
| lava_slip 6:02, lava_top 6:32/6:37 | lava above Jack: solid orange frames, Jack submerged (the rise was added to the already-risen level each shot) | lava level set from a stored rest height |
| core_light 8:42-9:00 | core light was inside the hoisted island; the hold looked at the ceiling | light moved to (-9, 37.5, 12.5), clear of the island; a flight of glowing loading-bar stairs leads up to it (episode 9 opens on them) |
| almost every dialogue shot | backs of heads, a character filling the lens, maze walls in the foreground | explicit front or three-quarter singles and group shots |
| tag_run, flag_run, snow_fight | tiny, high wides (UNFIXED holds) | closer tracking holds on the runner being talked about, one establishing wide each |
| tag_intro, tag_trick, snap1 | Fogged and kids standing inside maze walls | Fogged line moved to y 12.8; trick and argument played in the open lane |
| flag_intro … jack_runs | team standing on the home flagpole, a pet off the floor edge | team stands in front of the base disc |
| flag_carry / flag_win | flag inside Emma's head, then floating with no pole | flag carried beside Emma at z 1.5 and planted on the home pole |
| replay | panel hid Glitch | panel raised to z 2.7 |
| lava_climb | Fogged floating beside the platforms | Fogged stand on the two highest platforms |
| snow_fight | hits did not match "Two down / Three / Four" | hits retimed to the lines; Fogged moved out of the fort |
| sprocket_cog | speaker seen from behind | staged north of the forts, camera in front |
| all pet shots | pets overlapping the kids | pets placed explicitly |

## Defects found in round 2 and what was done
- mode_portal 0:22-0:27: camera looked through the portal sphere (pink ball filling the frame) → side angle.
- flag_carry 3:07: William's shield sphere filled the lens and hid him → small shield between William and the Fogged.
- replay 4:32: cyan header on a cyan panel was unreadable; flagpole in the foreground → dark header, camera moved.
- replay 4:47, heard 4:52, snap1 2:07, snow_intro 6:52: close-ups too tight → wider lens.
- tag_intro 0:37-0:47: maze wall covering the lower half of the speakers → camera raised.
- regroup/apart 8:00-8:40: too dark → backstage lights 600 → 1300. Three near-identical Jack close-ups → apart opens on a wider two-shot.
- core_light: new light position and stairs (see above).

## Defects found in round 3 and what was done
- snap2 3:47-4:07: my round-3 cameras showed backs and mostly ground (a regression) → reverted to the round-2 cameras, verified in a test build.
- lava_slip 6:12: Dagon close-up too tight (dragon cut off, Jack missing) → wider, verified in a test build.

## Still present in the final stills
- **cog_where 0:07-0:12**: two near-identical close-ups of Sprocket (one 7.5 s hold over his two lines).
- **mode_portal 0:27**: the kids enter the portal seen from behind; the portal sphere is a plain pink ball.
- **tag_intro 0:37-0:47**: a white maze wall still cuts the bottom corner of the frame; neighbours are cut by the frame edge.
- **tag_run 1:07, 1:12**: William and Sprocket are seen from behind / half hidden by a maze wall while running.
- **snap1 2:12, snap2 4:02-4:07**: the closing group shots show Jack (2:12) and the kids (4:02-4:07) partly from behind; 4:07 has Jack's and Emma's heads cut by the bottom edge with Sprocket between them.
- **flag_run 2:42, 2:57; flag_carry 3:22**: Emma (2:42) is cut by the frame corner; William is seen from above/behind in 3:22.
- **flag_carry 3:07**: the shield is an opaque white ball beside William – it reads as a ball rather than a shield.
- **replay 4:37-4:42**: the sky behind the panel renders deep blue from this low angle (different from the pink sky elsewhere); the panel's lower caption is pale on cyan – readable but low contrast.
- **heard 5:02**: over-the-shoulder with Jack's and Emma's backs filling the bottom of the frame.
- **lava_climb 5:37-5:42, lava_top 6:37**: Jack is small in the wides.
- **lava_slip 6:12-6:15**: Dagon alone against sky for ~4 s, Jack only at the frame edge.
- **snow_fight 7:07**: Emma throws with her back to the camera.
- **regroup / apart 8:02-8:40**: still on the dark side (night backstage); characters are readable. 8:12 has William's back in the foreground; 8:22-8:27 are two similar Jack frames.
- **core_light 8:52**: the three look up at the light with their backs to the camera (intended, but it is a backs-of-heads frame).
- Outdoor sky is present in every game-mode frame; the game floors are flat single-colour planes, so some close-ups have plain backgrounds.

## What I did not check
- Only one frame every 5 s was looked at (plus 10 test frames). Motion between stills, lip/voice sync and the sound mix were not checked. Cuts were placed from the voice schedule (`ep8_sched.json`), not from watching playback.
- No render other than the review stills was made.

## Shared-code changes recommended
1. **`gk_direct.py`**: `sethit` ray casts dominate build time (py-spy) – first builds were ~2 h per episode even with the faster version. Cache hits per (set, camera cell) or allow a per-shot opt-out flag that does not require `cam_linear`.
2. **Pet posing** (`petbase.apply_pose` via `Stage._pet2`): the next hot spot once the director is off; it dominates episode 9's build.
3. **Effect helpers** (`halo`, `holo`, fog): copies in the episode bodies used `appear(o, t0, 999)`, which leaks into every later shot. A shared "end of this shot" helper would prevent that in other episodes too.
4. **`gk_sets3` modes set**: tag maze walls leave little room for a group shot at camera height; base discs/flagpoles sit exactly where `trio()` puts a team; a shared lava-level helper would avoid the accumulating rise.
5. **`gk_sets` backstage**: the hoisted island occupies x -5..5, y 22..30, z 1.9..6.2 – anything "up towards the core" must be placed beside it; the set has no stairs (added per episode here) and its lights are dim for dialogue.
6. **`pets_at` / `trio` in bodies**: default pet offsets overlap the kids; worth a shared layout helper.
