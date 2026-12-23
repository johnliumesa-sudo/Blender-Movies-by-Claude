# Trailer layout (WIP: cameras, light and sets done as drafts; performances are stand-ins)

About 50 seconds, 9 shots, 1200 frames at 24 fps, 2048x858. No spoilers past episode 4. No added text except the title card at the end
(signs that belong to a set, such as KEEP OUT and the day counter, stay). All camera moves ease in and out.

`python shots.py --list` shows every shot. Frame numbers below are in the finished trailer; inside each shot, frames start at 1.

| # | Shot name | Trailer frames | Set | Lens | Camera move | What we see |
|---|---|---|---|---|---|---|
| 1 | `t1_school` | 1-144 (6 s) | school exterior, dawn | 24 mm | slow push in past the notice board, rising slightly | three kids walk up the path to school |
| 2 | `t2_lab_door` | 145-264 (5 s) | hallway, night | 28 mm | creep in along the lockers | the KEEP OUT door, the red keypad, three kids who should not be there |
| 3 | `t3_button` | 265-384 (5 s) | Lab 12, night | 75 to 85 mm | push in on Jack | Jack lit cyan by the LINK screen, red button in front, the clock at 8:41 behind |
| 4 | `t4_ring` | 385-504 (5 s) | Lab 12 | 24 mm | low, slow push, dead centre | the ring wakes at 1.6 s; three silhouettes against it |
| 5 | `t5_backstage` | 505-624 (5 s) | backstage | 21 mm | rises from floor height behind the three | the kids are now gims, tiny, in an enormous prop store |
| 6 | `t6_clock_out` | 625-816 (8 s) | town plaza, dusk | 24 mm | crane up and forward | gims heading home under warm lamps, day counter readable |
| 7 | `t7_diner` | 817-936 (5 s) | the diner | 28 mm | slides sideways past the booth | shakes and laughing: the warm heart of the trailer |
| 8 | `t8_fog_arrives` | 937-1080 (6 s) | town, east edge, night | 35 mm | slow push in, sinking | the fog swallows the last lamp; Dot turns |
| 9 | `t9_title` | 1081-1200 (5 s) | title stage | 32 mm | slow push in | bulbs, then keys come up on GIMKIT: THE MOVIE |

Kept out on purpose: the Slime King still. He belongs to episode 7, so he is a concept still only, not a trailer shot.

## What Animation must do
Edit only the `act_*` functions in `shots.py` (and the `*_fx` keys if an effect must follow an action).

1. `t1_school`: walks need weight and three different paces; William and Emma walk nearly in line, offset them more.
2. `t2_lab_door`: Jack's hand should reach the keypad; William checks over his shoulder; everyone breathes and shifts.
3. `t3_button`: the key acting shot. Eyes go screen, button, screen; a swallow; the brow makes the decision. Add eye highlights.
4. `t4_ring`: recoil on the flash at about 2 s, each kid at a different time, then lean back in.
5. `t5_backstage`: Jack steps forward and looks up; the other two stay close together. First steps in new bodies should wobble.
6. `t6_clock_out`: 12 gims, all with their own gait and timing. Mayor Pip waves people home. No unison.
7. `t7_diner`: Emma is outside the frame. She should hop into the booth as the camera slides right. Laughs should ripple, not sync.
8. `t8_fog_arrives`: Dot looks at the lamp, then the body turns, then one step back. The fog does not move yet: its puffs are separate
   objects named `Smoke`, ready to drift in toward the post, and the light is `DyingLamp` (it should flicker and fail).
9. `t9_title`: nothing.
