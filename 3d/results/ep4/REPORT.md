# Episode 4 "The Old Story" - review report

Final build: `gimkit_movie_ep4.blend` (12960 frames, ends SAVED). Sheets here are from the final build (108 stills, one every 5 s); all three were read.

## Rounds

Three full review rounds (r1, r2, r3: build, 108 stills, every frame read). Round 3 showed that most remaining faults came
from my own camera helper, so three more verification passes followed (r4, r5, r6: full rebuild and all 108 stills read
each time). That is more than the three rounds asked for; I kept going because r4 and r5 each still had a black frame.

## What was wrong in round 1 and how it was fixed

All fixes are in `ep4_body.py`. Shot names, lengths, dialogue lines and their times are unchanged.

| Shot (time) | Defect | Fix |
|---|---|---|
| fountain (0:00-0:20), warning (2:08-2:30) | every hold showed backs of heads; the opening camera sat inside a house and the director had replaced it | re-covered; opening hold is a fixed camera shared with the end of episode 3 |
| legend_after (1:52-2:07) | a paper founder filled the lens for 20 s | two higher holds with a cut |
| legend_island, legend_storm | 20 s single holds; core cut off by the bottom edge in the storm | a cut to a closer hold on the founders; storm hold reframed. Director switched off for the five legend shots (it has no subjects there and swung one hold side-on to the paper cut-outs) |
| cocoa (2:52-3:12) | backs and heads filling the lens round the table | re-covered from higher three-quarter angles |
| bunks, slip_out (3:17-3:50) | kids floated above the beds (z 0.45); too dark; Jack walked at bed height; William's back filled the frame; Jack shown from behind at the door | seated at bed height, Jack steps down, room light raised, new cameras (door-side tracking shot, front close-up when he looks back) |
| patrol (4:37-4:42) | Officer Ping at the frame corner / out of frame | re-covered |
| fog_creeps (4:52) | first camera inside a house, fog cube filling the lens | high street camera, then a checked close hold |
| grey (5:12-5:22) | fog cube / awning blocking the lens, back of head | re-covered with fog-aware checks |
| lurch (5:32) | fog cube filling the frame | re-covered on the two fogged gims |
| alarm (5:47) | camera blocked by a house wall (solid green frame); the family started inside their house; high angles on backs | family starts on the doorstep, runs to the street, new coverage |
| doc (6:32) | wide blocked by a roof | re-covered from the north side |
| cog (6:52-7:02) | fog cubes filling the frame, then a black frame (camera inside a fog cube) | re-covered; an over-the-shoulder hold toward Glitch, close holds on Sprocket |
| drag_back (7:17) | fog cube and Jack filling the lens | re-covered |
| town_wakes (7:32-7:42) | one static 15 s hold | three holds |
| mayor_panic (7:47) | wide too far and high | wide restricted to the group, Mayor runs into it |
| truth (8:07-8:27) | Emma stood directly behind Jack, both seen from behind and above | Emma walks up beside Jack; front two-shots and alternating close-ups |
| dawn_meeting (8:32-9:00) | the 24-gim crowd stood inside the houses and was invisible; last camera behind roofs | crowd in two blocks either side of the fountain; ends on a high shot (matches the start of episode 5) |

How the cameras were redone: the body carries a helper (`view` / `cover`) that builds each hold from who must be in frame
and ray-tests it against the set, the other actors and the fog cubes (invisible to the stock checks because they are
scaled to zero at build time), pulls in front of walls, and prints a `VIEW ...` line in the build log when a hold still
scores badly. Holds made this way skip the camera director. cant_sleep, walk_home, edge_night were left on the stock path.

## Defects still present

- **patrol 4:42**: a steep top-down angle on Officer Ping for about 6 s.
- **fountain 0:07, 0:17 and warning 2:17, 2:27**: Nana's close-ups look down at her with a kid's hair in the bottom corner (the kids stand 1.5 m in front of her).
- **cocoa 2:57, 3:02, 3:12**: table close-ups are crowded; glowing bowls and neighbours' heads take a third of the frame.
- **grey 5:12-5:22** and **fog_creeps 5:02**: the gim is inside the fog bank, so grey cubes pass in front of it (intended by the story, but one cube covers half the gim at 5:02).
- **cog 7:02**: Sprocket seen from behind looking toward Glitch; Glitch himself is hidden by fog cubes in the still.
- **the_line 6:12-6:27**: Officer Ping's hat or another gim's back sits in the bottom of three of four frames.
- **alarm 5:57**: Mama at the right edge, mostly grass in frame.
- **mayor_panic 7:52**: the Mayor's close-up looks down on him with only road behind.
- **legend shots**: the founders' eye dots are separate objects and stay in a row at y=4 when the discs move (shared set).
- Night exteriors are lit as bright as day at ground level (town lights at 220); I did not change the look.
- `VIEW` warnings left in `build_ep4.log`: cocoa, grey, alarm, the_line, cog, drag_back, town_wakes, mayor_panic.

## What I did not check

- Only stills (one every 5 s, 400 px, 6 samples). Motion, the moments between stills, lip movement and sound sync were not watched.
- Hand-offs were matched by camera numbers and positions, not by rendering the episodes joined.

## Shared-code changes I recommend

- `gk_ep.scene` and `gk_direct`: test the camera against fog cubes (they are zero-scale at build time, so ray casts miss them) and against being inside a building; the houses south of the street (fronts at y -4.3 / -5.1) swallowed several cameras.
- `gk_sets3.legend`: parent the founders' eyes to their discs.
- `gk_sets2.town`: lamp posts at y = +-2.9 stand in most side-on street framings; the crowd helper default boxes reach into the houses.
- Bed height: `home` beds are at z 0.22 but several shots seat gims at 0.45.
