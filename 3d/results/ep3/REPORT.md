# Episode 3 "Hometown" - review report

Final build: `gimkit_movie_ep3.blend` (12960 frames, ends SAVED). Sheets here are from the final build (108 stills, one every 5 s); all three were read.

## Rounds

Three full review rounds (r1, r2, r3: build, 108 stills, every frame read), then one final rebuild (r4) that only changed
the last camera hold of `gather` so it matches the opening of episode 4; the r4 sheets were read again.

## What was wrong in round 1 and how it was fixed

All fixes are in `ep3_body.py`. Shot names, lengths, dialogue lines and their times are unchanged.

| Shot (time) | Defect | Fix |
|---|---|---|
| morning (0:12), porridge (0:27-0:42), energy_rule (0:52-0:57) | backs of heads and whole bodies filling the lens at the breakfast table | re-covered with checked cameras; table close-ups from higher three-quarter angles |
| diner_hire (1:32-1:37), rush (1:42-2:07), system (2:12-2:32), pay (2:37-2:47) | Chef's or a customer's back filling the frame, heads in the foreground of every wide, one blown-out frame with the camera at the wall, a stool in front of the lens | re-covered; wides from the east side of the diner, close-ups alternate sides |
| dayoff (3:07-3:22) | a street-lamp globe filled the top of three frames, Pops's back filled the fourth | re-covered from the north-east |
| setup (3:32) | crowd members filling the foreground in front of the Mayor | re-covered, raised wide |
| bedtime (3:47-4:02) | three identical wides in a row | varied holds |
| window (4:12-4:27) | Emma and William stood on the beds facing the wall, shot top-down from behind for 20 s | restaged at the foot of the beds, half turned to each other, window behind them, camera in front |
| bolt_day, speech, fireworks | the crowd box reached into the houses (y -4.6) | crowd boxes moved onto the grass verge |
| speech (5:02, 5:17) | William's back covered the lower half of the Mayor's close-up | re-covered |
| dj (5:22-5:32) | a bush in front of DJ Loop, mostly blank wall | DJ moved forward, re-covered |
| hats (5:42-6:02) | four near-identical trio frames | varied holds |
| race_call (6:07-6:17) | Mayor's back, high angles | re-covered |
| race (6:22-6:52) | empty street with a roof in the foreground, lamp posts through the middle of frame, Emma's back filling the frame, a lamp head filling the centre | eight tracking holds that follow the racers |
| race_after (7:02-7:07) | backs, top-down | re-covered |
| best_thing (7:12-7:32) | Emma's back in three similar wides | re-covered |
| fireworks (8:07-8:32) | sky and clouds only: the hand-keyed camera was inside a house and the director moved it; fireworks were 8 cm sparks | camera in the gap between two houses looking over the plaza roofs, sparks doubled in size and brightness, cut-aways to the kids watching |
| gather (8:37-8:57) | backs of heads throughout; closing camera inside a house | re-covered; closing hold is a fixed camera shared with the opening of episode 4 |
| dark_lamp (0:00-0:05) | glitch cubes fill the frame | starts on episode 2's last camera (hand-off) and now pulls back 2 m over the 5 s |

The cameras were redone with a helper carried in the body (`view` / `cover`): each hold is built from who must be in
frame, ray-tested against the set and the other actors, pulled in front of walls, and reported with a `VIEW ...` line in
the build log if it still scores badly. Holds made this way skip the camera director. walk_diner, sprocket_late,
bolt_day and emma_quiet were left on the stock auto-camera because their round-1 frames were acceptable.

## Defects still present

- **dark_lamp 0:02**: still mostly magenta glitch cubes at the start of the pull-back (kept for the episode 2 hand-off).
- **porridge 0:32-0:42, energy_rule 0:47-1:02**: six gims round a small table; the cameras look down from above and someone's back is always in the bottom of the frame.
- **morning 0:17**: William's line is covered from above and behind him.
- **rush 1:47, system 2:17**: Jack seen from behind while he runs; **rush 2:02-2:07**: a customer's head in the bottom-right corner of two matching wides.
- **setup 3:42**: low hold beside the fountain with a crowd gim in the foreground, the speaker (Sprocket) half out of frame.
- **window 4:12**: Emma seen from behind for the first 2 s before she turns; William's close-ups (4:17, 4:22) cut Emma at the frame edge.
- **dj 5:32**: DJ Loop low in the frame with a bush and another gim at the edges.
- **race 6:32**: William in pure profile; **race 6:47**: William passes close under the camera during Emma's line.
- **fireworks 8:07, 8:17, 8:32**: the bursts are still small against heavy cloud; no crowd heads in the sky shots.
- **speech 4:57**: a house wall takes the left third of the wide.
- `VIEW` warnings left in `build_ep3.log`: porridge, energy_rule, diner_hire, rush, system, pay, dayoff, speech, dj, hats, race_call, race, race_after, fireworks, gather.

## What I did not check

- Only stills (one every 5 s, 400 px, 6 samples). Motion, the moments between stills, lip movement and sound sync were not watched.
- Hand-offs were matched by camera numbers (start = end of ep2.py's `edge` shot; end = start of episode 4), not by rendering the episodes joined.

## Shared-code changes I recommend

- `gk_ep.scene` / `gk_direct`: check that the camera is not inside a building; the houses south of the street (fronts at y -4.3 / -5.1) swallowed the hand-keyed fireworks and gather cameras.
- `gk_ep.crowd` callers: default boxes with y below -4.3 put the back rows inside the houses.
- `gk_sets2.home`: the round table seats six gims shoulder to shoulder, so no level camera can see a face without a back in front; a larger table or fewer seats on the camera side would help.
- `gk_sets2.town`: lamp posts at y = +-2.9 and mailboxes at +-3.3 sit in most side-on street framings.
