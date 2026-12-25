# Episode 9, temporary worker run, Thu 24 Dec (8-11 PM MST) — WIP

Branch `temp-ep9`, base `gimkit-movie` c330c40. Only file changed: `movie/ep9_body.py` (episode 9's own shots; no shared
code touched, so no hook line is needed). Check images: `reports/ep9_temp1224/`.

**Status: WIP. Critic score 5/10 (fail; pass is 8/10 with all seven checks at 2).** The four shots below are clearly
better than the base, but none passes, and episode 9 as a whole was not rebuilt or re-reviewed.

## What I could and could not review
- A full episode build did not finish in the session's time (about 2-4 min per shot plus a ~10 min bake; one part hung in
  `goodbyes` for 30 min in the walk-round resolver with ~40 actors and was stopped). So stills every 5 s were made only for
  shots 13-18 and 23-25 (`need_noise` ... `cog_back`, `lab`, `stinger`, `end_credits`), in three partial builds.
- **Not looked at at all: shots 1-12 (`toward` ... `quiet_wins`) and 19-22 (`ring_opens`, `goodbyes`, `pets_bye`, `through`).**
- All checks were small 480x200 (2.39:1), 6-sample frames from `--only` builds. No full render.

## The four shots fixed (weakest of those reviewed)
1. **`town_arrives` (4:30)** — the kids never turned to face the town (their `face(0, So)` tied with the `face(0, N)` set by
   `team()` and lost), so Emma's close-up was the back of her head; the Slime King's hold was blocked by a pillar; the town ran
   in over black void south of the floor edge. Now: the kids turn one by one, hops staggered; a floor apron with lanes south
   of y 0 (built in ep9_body, like `stairs()`); the Slime King, Emma, Dot, Nana and Q holds re-framed for 2.39:1.
2. **`cog_back` (6:02)** — coverage was backs of heads, one extreme close-up and a tiny two-shot. Now: matched over-the-shoulder
   singles on one side of the brothers' axis, a two-shot for the run-in with both opened to the lens, a reaction shot of the
   kids; Sprocket leans back before he runs and settles after; the kids react on separate beats. Cog's healing now reads:
   the glowing cracks in his skin take his colour (`heal_cracks`) and the floating pixel bits shrink away (`bits_off`, also
   called in every later shot he is in, because the rig re-keys their scale per shot).
3. **`stinger` (8:08)** — the three kids were placed 0.45 m behind their chairs, so chair backs and laptop lids hid every face
   (the fault already listed in NOTES.md at 8:12-8:17). Now: seated on the chairs, neighbours half-turned to Jack, three-quarter
   singles that clear the lids, the Dot screen insert re-framed, a last wide with all three in frame, a small take from Jack.
4. **`end_credits` (8:28)** — the cast stood 14 m from the lens behind the heart, tiny along the bottom edge, and the titles
   were small and (in 2.39:1) cut by the top of frame. Now: cast restaged close to a three-quarter camera with the heart and
   ring (dimmed) behind, a slow eased push-in instead of a linear drift, waves and hops on separate beats, titles 25% larger
   and set in the right third.
- Episode 9 now renders at **1920x804 (2.39:1)**: one line at the end of ep9_body. Cameras fit horizontally, so every other
  shot of the episode is the old frame cropped top and bottom and **has not been re-composed for it** (only the four above).

## Critic pass (one pass, strips only, before the last camera tweaks)
Checks: staging / composition / lens+camera / lighting / acting / contacts / variety.
| shot | checks | score |
|---|---|---|
| town_arrives | 1/1/1/1/1/1/1 | 5 |
| cog_back | 1/1/1/1/1/1/1 | 5 |
| stinger | 1/1/1/1/0/1/1 | 4 |
| end_credits | 1/1/1/1/1/1/1 | 5 |
| **sample** | | **5/10** |

Fixed after the pass and checked on stills (not re-scored; no time for the re-check): Slime King's crown cropped at 10.7-12.0 (wider lens, camera
back); Emma's hold too tight; Dot cropped in the screen insert; stinger wide cutting a kid at the frame edge; titles over the
Golem and the blown heart (titles moved right, Golem moved back-left, heart and ring dimmed); Dagon cut by the left edge.

**Unverified last edit:** in the final check the main title, moved to the right third, was cut by the right frame edge
("GIMKIT: THE MOV"). I reduced its size (2.0 -> 1.7) and shift (0.3 -> 0.2, other lines 0.22) by arithmetic from the measured
width; there was no time to rebuild and look. Check `end_credits` 0:01-0:07 on the next build.

## Faults still open (honest list)
- `town_arrives`: an east pillar now fills the right fifth of the Slime King's hold (8.6-12.4 s).
- **Frozen holds everywhere**: singles and two-shots are near-identical tile to tile (no breathing, weight shifts or eye
  darts). This is the idle layer in shared code (gk_anim / gk_life), not episode data. Note for Nightshade, not edited.
- `town_arrives`: the background row runs in as an evenly spaced line in one gait; the Slime King's face is frozen; the 12.4 s
  top-down and the 21.6 s wide have no clear subject.
- `cog_back`: the brothers stop with a gap and never touch (`separate()` keeps every pair apart, so a hug or nuzzle needs a
  rule in shared code to let a named pair make contact); Cog's hop has no anticipation squash; Sprocket's run-in reads as a
  skid; no depth of field on the singles (the runner has no DoF control per hold).
- `stinger`: almost no performance from the humans (the "happy" pose makes a seated human stand, so I could only use head
  turns and leans); hands never touch desk or laptop; the classroom is empty and lit flat; the screen insert is a flat cyan
  field; the camera never moves.
- `end_credits`: one 32 s hold; the cast's goodbye is hops and pose changes only.
- CORE set: the pillars and part of the floor clip to white in every shot (set material and light levels, shared).
- **Game modes vs the real Gimkit modes: not addressed.** The "final question: two plus two" beat in `answers` is not a real
  mode screen, and no reference was available to me.
- **Script of record not matched**: ep9_body.py still stages the v2 story (the Golem opens the ring, the pets fight, credits
  over Gimtopia). script_v3/voice_script_ep9.md + ep9_notes.md differ throughout (v3 ends on the closed laptop with credits
  over it). Bringing the episode to v3 is a rebuild, not a fix pass.
- The end credits still carry a person's name in ep9_body.py (it was already in the base commit; I did not add or remove it).
  The repo is public: Nightshade/the director should decide whether it stays.
- `--only` builds show Cog black in later shots (his recolour is keyed in `cog_back`); a full build is needed to confirm
  he stays orange and clean through `ring_opens` ... `end_credits`.

## Notes for shared code (not edited)
- `Act.face(0, yaw)` after `team()` silently loses (ties at t=0 keep the first); a later key should win.
- The walk-round resolver is very slow with ~40 actors (`goodbyes`), which is what makes a full episode 9 build take over an hour.
- `movie/stills.py`-style "every N seconds" checks need the per-shot frame range when a build used `--only` (markers of
  skipped shots are missing).

## Late addition (10:42-10:50 PM): feet-under-floor check, on Nightshade's instruction
The floor fix from `trailer-joined` (`gk_sets2.py`) does not apply here: episode 9 uses no set from gk_sets2 (BACK, CORE, LAB and
CLASS come from gk_sets / gk_sets3), so I did not copy it onto this branch. `trailer/floorcheck.py` is tied to the Trailer
scene, so I adapted it as `movie/ep9_floorcheck.py` (`python ep9_floorcheck.py file.blend SHOT,SHOT [step]`). It also fixes a
false reading: a foot resting exactly on the floor top made the ray start inside the slab and report "10 cm above".

Measured on the final check builds, every 12th frame, feet visible in frame:
| shot | samples | under floor | worst | above 5 cm (hops, flyers) |
|---|---|---|---|---|
| town_arrives | 2678 | 25 | 1.4 cm | 140 |
| cog_back | 1970 | 4 | 1.0 cm | 3 |
| stinger (Dot only; the humans' feet are not matched by name) | 40 | 0 | 0 | 0 |
| end_credits | 896 | 0 | 0 | 46 |

So feet are not a fault in these four shots (worst 1.4 cm, run squash). The next open faults in priority order are hands (the
stinger humans never touch desk or laptop) and movement (frozen holds; Sprocket's run-in). Neither could be fixed and
verified in the minutes left (one build plus bake is about 18 min), so they stay open as listed above. Not measured: the 21
shots of the episode I did not rebuild.
