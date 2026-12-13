# Episode 9 – review report

## Rounds done

Three full rounds (build + 108 stills each, one every 5 s), plus one six-shot test build between rounds 2 and 3.
The sheets here (`sheet0-2.jpg`) are the round-3 stills of the published `gimkit_movie_ep9.blend`.

Final build: ends with `SAVED`, 12960 frames, 6164 objects, no `Traceback`, no `UNFIXED`.
Shot names, shot lengths, dialogue lines and their times are unchanged: the `ep9_cues.json` written by the final
build is identical to the one from the original body (compared as JSON). Only `ep9_body.py` was edited.

## What was changed

Round 1 (original version): cameras were frequently inside the Golem or pillars, behind speakers, or held on
near-identical frames. Every shot was re-covered with explicit camera holds (fixed positions, chosen lens and aim
height) instead of the automatic camera director.

Round 2 → 3 defects and fixes:

| Shot / time | Defect | Fix |
|---|---|---|
| whole core (0:17–7:45) | characters facing south were dark silhouettes (all set lights are in the north) | core lights 1600→3500 and two fill lights added from the south |
| core_enter 0:22–0:32 | kids walked in single file, overlapping, William in front of Jack | explicit side-by-side walk-in |
| heart 0:37 | Golem filled the lens | wider camera, lens 30 |
| shield_breaks 2:07–2:17 | huge opaque shield; William seen from behind | shield halo r 0.5; William turned to face front after stepping back |
| jack_owns 2:32–2:42 | silhouettes | fill lights; listening shot moved |
| pets_turn 3:07, virus 3:17, colour_back 5:47–5:52 | Golem cropped / filling lens | cameras pulled back, lens 22–26 |
| cog 3:32–3:52 | Glitch behind pillar; fog cubes right at the lens hiding Sprocket | cameras moved; fog cloud re-centred |
| need_noise / town_arrives 4:27–4:52 | room fog cubes in front of faces | fog raised above head height |
| answers 4:57–5:02 | Q seen from above/behind, pillar in foreground | split into wide + Q single, new shout wide |
| purge 5:27 | blown-out white ball | smaller halo, new camera |
| goodbyes 7:02 | Slime King filling lens | lens 28 |
| through 7:37 | white portal, heads cut at bottom | camera re-aimed, portal glow lowered |
| lab 7:52–8:07 | three near-identical Jack close-ups with head at frame bottom | re-cut: Jack, three-shot, Emma single, Jack; aim heights fixed |
| stinger 8:12–8:27 | laptop lids hiding faces; blown out | side-high cameras, class lights 200→80 |
| end_credits | text over characters and dais, small lines hard to read | credits moved to the black area at the top; fan-film line enlarged |

Checked in the round-3 sheets: the Golem reads clearly in every shot it features in (0:37–1:27, 1:57, 3:07–3:17,
5:47–5:52, 6:32); the Virus fog reads as violet particles around the core (0:17, 0:37–1:27, 3:07–3:17, 3:57, 4:52–5:27)
and is gone after the purge; all five credit cards are legible on black.

## Defects still present (round-3 stills)

- answers 4:57 – Q's single is still from too high: head at the bottom of the frame, mostly floor above it.
- stinger 8:12 and 8:17 – William's and Jack's faces are still partly hidden by their laptop lids / head tilted down
  (Emma is not in a sampled still). 8:22 (Dot on screen) and 8:27 (wide) are fine.
- cog 3:32 – Glitch is small and right beside a pillar, with a large pillar in the left foreground; 3:37 and 3:47 have a
  dark Golem limb at the left edge.
- need_noise 4:22 – dark Golem parts in the bottom-left corner and at the right edge.
- jack_owns 2:32 – high angle: Jack's head is cut by the bottom edge and the Golem is only legs at the top;
  2:42 has Golem legs directly behind Emma.
- answers 5:02 and colour_back 5:57 – tilted high wides; 5:57 has a pillar in the left foreground.
- ring_opens 6:27 – the Golem looks washed out next to the ring.
- goodbyes 6:47 – Dot overlaps the character behind; 6:57 a head is cut by the left edge.
- pets_bye 7:27 – a white pet out of focus in the lower-right foreground.
- end_credits 8:42–8:52 – "Directed by" and the fan-film line are small (legible at full size).
- Several singles of Jack use a very similar close framing (0:32, 0:47, 2:27, 3:27, 4:12, 4:17); never 20 s in a row.

## What was not checked

- Only one frame every 5 s was looked at; motion between samples (walks, the slam, the portal exit) was not viewed.
- Stills are viewport-style review renders, not the final render; final lighting/bloom may differ.
- Sound and lip-sync were not checked (cue file equality only).
- The fill lights and the final stinger/jack_owns cameras were verified only in the round-3 sheets, not in a
  further round.

## Shared-code changes recommended (not made)

- Build time: episode 9 takes about 3.5 h, most of it pet posing (`petbase.apply_pose` via `Stage._pet2`) and the
  crowd; caching poses per pet would cut this a lot.
- CORE set: all set lights sit in the north (y 14–18), so anything facing south is unlit. Add fill lights to the set.
- `Act.go()` leaves the actor facing the travel direction; a "keep facing" option would avoid backs to camera after
  stepping back.
- `group_go(..., along=)`: the name reads as the line-up axis but is the travel axis; easy to get a single file by mistake.
- Classroom set: open laptop lids hide seated faces from the front; lower the lids or the desks' laptop position.
- Room fog and shield/halo defaults are large and opaque near the lens; smaller defaults or a minimum camera distance.
- Credit text default position sits over the middle of a busy frame; a top/black-band default would read better.
