# Episode 5 "The Way Home" - review report

Final build: `gimkit_movie_ep5.blend` (12960 frames, ends SAVED). Sheets here are from the final build (108 stills, one every 5 s).

## Rounds

Three full review rounds (r1, r2, r3: build, 108 stills, every frame read), then two verification passes after small fixes
(r4: full sheets read again; r5: final build, sheets 1 and 2 re-read for the two holds changed, sheet 0 not re-read because
no shot on it was edited after r4).

## What was wrong in round 1 and how it was fixed

All fixes are in `ep5_body.py`. Shot names, lengths, dialogue lines and their times are unchanged.

| Shot (time) | Defect | Fix |
|---|---|---|
| chamber, our_story, fog_math, exit, almost, blessing, coinz_offer (0:16-3:55) | COUNCIL set has no front wall and no ceiling: any camera looking south showed blank sky behind the kids; one wide (coinz_offer 3:37) sat outside the room and showed it as a box in a void | body adds a front wall with a door and a light-transparent ceiling to the COUNCIL set (`_room`); kids enter from just inside the door |
| shop, haggle, buy (4:32-5:10, 6:15-6:40) | SHOP set open in the same way; the wide was outside the room; sky behind the kids | same `_room` fix for SHOP |
| outside (3:57) | black frame (camera inside a market stall), fog cubes in the lens at 4:02 | scene moved 2 m west onto the open street, away from the stalls and the fog bank |
| haggle (5:02) | black frame | new cameras (see below) |
| shop, haggle, buy | Coinz stood inside his counter (only his feet/top visible) | Coinz stands on a step behind the counter |
| trip (7:12) | camera inside a house roof (solid blue frame); Jack landed inside the fountain basin | new coverage; Jack's run ends beside the fountain |
| drill (6:47-7:07) | 20 s of the same Captain Flag close-up while the kids' drill was off screen | cut into eight holds that follow the kids |
| tally (6:02) | hologram counter cut by the frame edge, and read mirrored from the north side | restaged on the open street facing south, camera in front; counter readable |
| drill and later town shots | energy counters from earlier shots stayed on screen for the rest of the film ("385" over the fountain) | counters now end with their shot |
| broke, haggle, buy, gift, dinner, bakery, petstore | backs of heads to camera / a head filling the lens / high angles | re-covered with ray-checked cameras |
| council scenes | eleven near-identical high wides | each scene has its own wide angle; close-ups alternate sides |
| gift | too dark | room light raised |
| gate_out (8:47-8:57) | camera director replaced the hand-keyed over-the-shoulder shots with close backs of heads | hand keys kept as written (director off for this shot); last camera unchanged for the hand-off to episode 6 |
| dawn_decide | crowd stood inside the houses (y -7..-4); opening camera behind roofs | crowd in two blocks either side of the fountain, opening is a high shot that matches the end of episode 4 |

How the cameras were redone: the body now carries a small helper (`view` / `cover`). It builds each hold from who must be
in frame, then ray-tests it against the set, the other actors and the fog cubes (which the director cannot see, because the
cubes are scaled to zero at build time), pulls in front of walls, and prints a `VIEW ...` line in the build log for any hold
that still scores badly. Holds made this way are not passed through the camera director. Where no free angle exists
(the kids at the council table, the kids at the shop counter) a hand-placed camera is used (`fixed_cam`).

## Defects still present

- **Council scenes, kids' lines** (our_story 0:57-1:02, fog_math 1:47-1:52, almost 2:27-2:47): the kids stand facing the big
  hologram table, so their close-ups are three-quarter views from the side with the table edge filling a lower corner of
  the frame; faces are partly turned away. Not blocked, but not good portraits.
- **coinz_offer 3:37 and 3:52**: a low wide with Jack large in the corner; William's line is a high angle on the top of his head.
- **blessing 3:12-3:17**: wide has a blown-out light patch on the east wall (the set's area light at 300 W) and the kids are cut by the bottom edge.
- **haggle 4:52, buy 6:32**: over-the-counter angles, the counter top fills the lower-left third.
- **shop 4:47, haggle 5:02, buy 6:37**: Coinz is only visible from the eyes up over the counter (he is shorter than it even on the step).
- **dinner 7:32-7:47** and **gift 8:02-8:12**: table shots are high and crowded (six gims round a small table); gift holds one two-shot for about 10 s.
- **drill 6:52**: a high tracking angle on the kids' backs while they sprint away.
- **parcels 5:27**: Jack's back in the foreground (this shot was left on the stock auto-camera).
- **broke 4:22**: a lamp post and a bench in the left foreground.
- **VIEW warnings** left in `build_ep5.log` (holds the helper could not fully clear): almost, coinz_offer, broke, bakery, petstore, drill, dinner.

## What I did not check

- Only stills were reviewed (one frame every 5 s, 400 px wide). Motion, cuts between stills, lip movement and sound sync were not watched.
- Stills use 6 render samples; final lighting levels were judged only roughly.
- The hand-off cameras were matched by number (end of ep4 = start of ep5; last camera of ep5 unchanged), not by rendering the joined film.

## Shared-code changes I recommend

- `gk_sets3.council` and `gk_sets3.shop`: add a front wall and ceiling in the set builders (done in this body only; other episodes using these sets still have the open side).
- `gk_sets3.council`: the hologram table (radius 1.4) leaves no room for a front camera on anyone standing at it; a smaller table or a gap in it would fix the kids' close-ups. The east/west area lights blow out the wall when in frame.
- `gk_sets3.shop`: counter is taller than a gim; add a step behind it or lower it.
- `gk_ep.scene` / `gk_direct`: neither sees fog cubes (zero scale at build time) or checks that the camera is not inside a house; both happily place the camera inside houses south of the street (fronts at y -4.3 / -5.1).
- `gk_ep.counter`-style `appear(o, t, 999)` leaves objects visible for the rest of the film; a shot-end default would be safer.
- `gk_direct`: rewrote hand-keyed over-the-shoulder holds into close backs of heads (gate_out); needs the KEEP list or a way to mark a hold as intended.
