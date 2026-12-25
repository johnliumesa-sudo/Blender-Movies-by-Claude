# Trailer layout (WIP: sets, light and cameras are done as drafts; performances are stand-in poses)

One `.blend`, built by script: `python build_trailer.py out/gimkit_trailer.blend` (after `bash 3d/setup.sh`; use the bpy 4.5 venv).

- Scene **Trailer**: 52 s, 1248 frames, 24 fps, 2048x858, silent, one camera per shot bound to a timeline marker. Cuts sit on the 100 bpm score.
- Frames 1038-1248 are black, left empty for the title card (marker `TITLE_CARD`).
- Scenes **Still_ClockOut, Still_Button, Still_SlimeKing, Still_Fog**: the four concept stills. The Slime King is episode 7, so he is a
  still only and is not in the trailer. Nothing in the trailer is later than episode 4.
- Scene **Portraits**: frame N is character N, with its own camera, lights and backdrop (1600x1600). `portraits.py --list` gives the names.

## Shots (numbers come from `python shots.py --list`)

| Shot | Frames | Seconds | Set | Lens (mm) | Camera and action |
|---|---|---|---|---|---|
| `T01_school` | 1-115 | 0.0-4.8 | SCHOOL | 24 | slow push past the notice board; three kids walk to school |
| `T02_lab_door` | 116-230 | 4.8-9.6 | HALL | 28 | creep along the lockers to the KEEP OUT door |
| `T03_button_face` | 231-288 | 9.6-12.0 | LAB | 75-85 | push in on Jack, cyan LINK light, clock at 8:41 |
| `T04_press` | 289-346 | 12.0-14.4 | LAB | 50-55 | insert: the hand goes to the button |
| `T05_ring_wakes` | 347-403 | 14.4-16.8 | RING | 24 | the ring ignites at 0.9 s; three silhouettes |
| `T06_faces` | 404-461 | 16.8-19.2 | RING | 32-28 | reverse: the light on their faces, then the pull |
| `T07_backstage` | 462-518 | 19.2-21.6 | BACK | 21 | they are gims now, tiny in an enormous prop store |
| `T08_clock_out` | 519-576 | 21.6-24.0 | PLAZA | 24 | the town at dusk, gims heading home, counter readable |
| `T09_chase` | 577-634 | 24.0-26.4 | PLAZA | 28 | camera flies backwards; the three sprint at the lens |
| `T10_booth` | 635-662 | 26.4-27.6 | DINER | 28 | diner booth, everyone jumps |
| `T11_shakes` | 663-691 | 27.6-28.8 | DINER | 45-47 | tight on Dot and Emma laughing over the shakes |
| `T12_arena` | 692-749 | 28.8-31.2 | ARENA | 24 | live game: a sprint and a leap on to answer pad B |
| `T13_lamp_dies` | 750-778 | 31.2-32.4 | NIGHT | 50-52 | the last lamp flickers and fails |
| `T14_dot_sees` | 779-806 | 32.4-33.6 | NIGHT | 60-62 | close on Dot looking up |
| `T15_dot_runs` | 807-864 | 33.6-36.0 | NIGHT | 28 | Dot runs at the lens, the fog surging behind |
| `T16_kids_run` | 865-893 | 36.0-37.2 | NIGHT | 24 | three abreast, flat out |
| `T17_fogged` | 894-922 | 37.2-38.4 | NIGHT | 50-55 | purple eyes come out of the smoke |
| `T18_stand` | 923-979 | 38.4-40.8 | NIGHT | 32 | the three turn and hold their ground, warm town behind |
| `T19_quiet` | 980-1037 | 40.8-43.2 | NIGHT | 28 | still, silent: Dot alone under the day counter |

Sections: 0-9.6 s quiet and wide; 9.6-24 s a cut every 2.4 s; 24-40.8 s action, cuts of 1.2 or 2.4 s; 40.8-43.2 s one still, silent shot.

## Working in the file
- Each set lives in its own collection `SET_<name>`, switched off in the view layer and shown by an object `SETINST_<name>` that is keyed per
  shot, so no set shows up in another set's shot. To edit a set, tick its collection back on.
- Cameras are in `CAMERAS`, characters in `CHARACTERS`. Each camera move is two eased keys placed 12 frames outside the cut at both ends, so
  cameras have half a second of handle. Characters do not: they are shared between shots, so their keys stop at the cut.
- The fog moves by sliding the empty `FogFront` along x. The lamp that fails is `DyingLamp`.

## What Animation must do (edit the `act_*` functions, or animate in the file)
1. `T01`, `T08`: walks with weight, each person with their own pace. No unison in the plaza (12 gims).
2. `T02`: Jack's hand reaches the keypad; William checks over his shoulder.
3. `T03`: the acting shot. Eyes go screen, button, screen; the brow makes the decision. Needs eye highlights.
4. `T04`: **no hand in frame yet.** Jack's finger must come in, hover, and press; the button must go down (`H["button"]`).
5. `T05`, `T06`: recoil staggered between the three, then hair and clothes pulled toward the ring, then the kids themselves.
6. `T07`: first steps in new bodies: a wobble, a look up, staying close together.
7. `T09`, `T15`, `T16`: runs need anticipation, lean and foot contact; the stand-in runs are cycles.
8. `T10`, `T11`: laughs ripple from one to the next. The shakes should jump when the table is hit.
9. `T12`: Jack leaps on to pad B and lands with a squash; the others arrive late.
10. `T14`, `T17`: small, slow, held. T14: eyes first, then the body. T17: eyes open inside the smoke.
11. `T18`: they skid in, turn, and close ranks. `T19`: one breath and one look up, nothing else.
