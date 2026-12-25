# Ep1 classroom shots (class_start, class_play): temp run, Thu 24 Dec 2026 (WIP)

Branch `temp-ep1`, based on `gimkit-movie` c330c40. Only `movie/ep1.py` and the new `movie/ep1_class.py` were edited.
Build only these shots: `python movie/ep1.py out.blend --only class_start,class_play` (about 6 min).

## What changed
- **Every student has a written part** (`ep1_class.class_start` / `class_play`), replacing the random `gk_life.crowd`
  calls in these two shots. Every key gets a stable per-student jitter of a few frames, on top of `desync`. The parts follow
  the v3 notes for each character (models are generic Student1-8):
  - Student7 = "Noor": points at the board, cracks her knuckles, double fist-pumps when she leads, startles when frozen.
  - Student6 = "Gus": a big yawn and stretch, chin on hand, falls asleep on the desk in class_play.
  - Student3: hunts for a charger under the desk, asks a neighbour, starts typing last.
  - Student1: raises a hand high, twice. Student2: twists round to chat to the row behind. Student5: slides down skeptical.
  - Student8: whispers, then reads the board and starts slowly. Emma: tilts her laptop lid so nobody can see.
  - Heads turn on Jack's lines, each on its own frame. The start of typing is a ragged wave about 17.4-20.6 s.
- **New seated poses, for episode 1 only.** `ep1_class.install()` wraps `gk_anim.pose` at runtime; no shared file is
  edited. The new poses are sit_stretch, sit_knuckles, sit_search, sit_raise_hi, sit_lid, sit_asleep, sit_turn_L/R,
  sit_double, sit_point_board and sit_arms_folded (a lap slouch). They are registered in life.FACE, ACTIVE and MIRROR.
- **Ortiz acts.** She steps toward the class on the snack line, shrugs, goes back to the board, points, then 'go'.
  In class_play she walks round the window aisle to Tyler's desk and faces him on her line. She used to face the
  window.
- **Cameras are authored per hold** and added to `gk_direct.KEEP`, so the auto director leaves them alone. Every
  hold has an eased push or drift.
  - class_start: a wide from the window corner with Ortiz on the right third; a medium from the window side for the
    reactions; a 3/4 two-shot of Jack and William; a 3/4 single on Ortiz at 55 mm with shallow focus; a wide from the
    other corner as the class starts typing.
  - class_play: a 3/4 two-shot; a medium close-up of Emma with Jack soft behind her; a close-up of Tyler; an over-the-shoulder
    from behind Tyler onto Ortiz as she approaches; a close-up of Jack; back to the two-shot.
- **Depth of field** is keyed on the close-ups and two-shots, only inside these shots (constant keys, switched off at
  the shot edges).
- **Shot light rig**: a warm key from the window, a cool fill from the board and a warm rim from the back wall. Its keys
  are only inside these shots. The ceiling panels are down from 140 to 40 here.

## Critic (one subagent, frame strips only, cropped to 2.39:1)
| pass | class_start | class_play |
|---|---|---|
| baseline (c330c40) | not scored by the critic (from my own look: tiny wide, backs of heads, blown frames) | not scored |
| critic pass 1 (v4) | 4/10 | 5/10 |
| re-check (v5) | 5/10 | 5/10 |
| v6 (fixes after the re-check) | **not scored** (no more critic passes allowed) | **not scored** |

**Neither shot passes 8/10.** Before/after strips are in `reports/ep1_temp1224/`.

## Faults still open (honest list)
1. **Crowd reactions are still too small to read in mediums and wides.** The seated pose amplitudes and the type
   cycle live in shared `gk_anim.pose` / `gk_life`. The critic still calls the 4-7 s reaction "mostly frozen" and the
   typing "the same hunch". Typing hands don't visibly strike keys.
2. **2.39:1 is not the delivery format.** ep1.py still renders 1920x1080, and my strips are a centre crop.
   Changing it for ep1 alone would crop the opening credits (text sits low in the frame) and break continuity
   with ep2-9. This is a film-wide decision.
3. **Lighting**: the cream back wall still runs hot behind the close-ups (Tyler) and the fill is flat. It needs a
   global exposure/look pass (`LOOKS["indoor"]` is shared).
4. **The board text is cut** in the Ortiz single ("riday snack!"). The v3 notes want the join code unreadable anyway:
   change the board text (set dressing, `proj_text`) rather than the camera.
5. Ortiz's point is a straight stick arm with no elbow break or overshoot (shared "point" pose). In v6 she walks the
   window aisle to Tyler; the v6 stills show her clear of the globe stand.
8. Tyler close-up (class_play 11-14 s): the open raised hand at the left edge reads as floating. The wall behind him is hot.
9. v6 self-check (`v6_*.jpg`): Ortiz is fully in frame in the snack medium and arrives at Tyler's desk in an
   over-the-shoulder shot; Emma's close-up is pulled back to a medium close-up. Not scored by the critic.
6. **The dialogue is still v2** (the v2 voice mix and schedule). The v3 lines (Noor's lines, "Thursday") need a re-voice
   before the shot can be re-timed to the v3 durations (class_play is 20 s in v3, 28 s here).
7. The tops of heads show in the close-ups when kids look down at their laptops, and laptop lids hide frontal faces at
   eye level. That is why the close-ups are 3/4.

## Notes for Nightshade (shared code, not edited)
- Promote the ep1_class seated poses into `gk_anim.pose`, and give the `type` pose real finger/hand strikes with
  per-actor rhythm.
- `gk_life.crowd` needs bigger pose amplitudes (arms above the head, twists, lean-backs) to read in a medium or wide.
- 2.39:1 needs a project-wide decision: resolution 1920x804, and credit text positions must move.
- `LOOKS["indoor"]` is too bright for the cream walls. Bring exposure down about 0.7 stop for every classroom shot.

## Pass 2 (Nightshade's brief, 9:25-10:40 PM): commit after 281f3dc. All changes are in ep1.py / ep1_class.py, with no shared-file edits.
Not critic-scored (the critic budget was spent). Checked on my own v9 stills (`v9_*.jpg`).
- **Done: 1920x804**, with the camera sensor fit horizontal. Credits are now centred a little low (the `credit()` y default), so the title,
  the "presents" card and the fan-film line all sit inside the 2.39 frame (checked on crane_school).
- **Done: board text** is now "THURSDAY - REVIEW GAME / Join code / Winner picks the snack!", shorter so it isn't cut off.
- **Done: class shots** run 0.7 stop darker (scene exposure keyed only inside class_start / class_play). The back wall no longer
  blows out.
- **Done in the runtime wrapper (`ec.install2`)**:
  - seated reactions are pushed 30 % further from the rest pose;
  - the `type` pose has alternating, uneven key strikes (forearm drop, wrist flick, small head nod);
  - `point` breaks the elbow and turns the chest into it;
  - `sit_back` is replaced by a lean back with hands in the lap.
  The shared sit_back bent the forearms straight up, which was the **floating open hand** on Tyler and Jack. It is gone in v9.
- **Done: portal swirl.** The flat white glow disc is now a spinning blue to cyan spiral with a white core (`ec.portal_swirl`:
  object-space polar twist plus noise into a colour ramp, phase keyed per shot). The portal light is tinted cyan. It is checked in glitch.
- **Done: tunnel.** The fill light is down from 2500 to 600, the transformation flash peak from 400k to 60k, and exposure is -0.8 inside the tunnel shot.
- **Partly done: Jack at the button.** He now has a head look at the button, an anticipation lean back, a reach, a recoil startle and a settle.
  But his hand lands on the console screen next to the button, not on the button itself. The reach needs aiming (IK or a hand
  target); the shared "reach" pose is a fixed arm.
- **Not found: stray thin lines.** A close witness render of Jack standing (lab) and seated (class) shows no stray strands. The
  only thin bright lines near Jack are the white shoe laces (gk_assets, radius 6 mm, pure white) and the jeans seam stitching.
  Candidates are those laces in wides, the lab floor cables (gk_dress, "floor cables hugging the walls") and the
  edge-split seams on cylinders. Not fixed. It needs the exact shot and time where the director saw it.
- **New fault found: seated Jack's lower legs sink through the classroom floor** (witness render under his chair). The seat
  height doesn't match his leg length; it needs a per-character seat lift or a chair height change in the set.
- Note for check builds: the lab dust **Sheet** is only removed by keys in lab_reveal, so a partial `--only` build without
  lab_reveal shows a big white blob over the portal. That isn't a film fault, but it looks like one in partial checks.

## Pass 3 (the client's note: "feet go through floor, hand anims are twisted, all anims are unrealistic"), 10:06-10:40 PM
No time was left for a workflow or a critic pass (each rebuild is 5-6 min). All checks below are my own. The code is in ep1_class.py only.
- **Feet / chairs: FIXED in the class shots.** Measured with `movie/ep1_floorcheck.py`, adapted from trailer/floorcheck.py:
  lowest mesh vertex per human, class_start + class_play, every 3 s.
  - Before: **every seated kid's feet were 15-18 cm under the floor** (worst Student6 -0.185 m, Jack -0.168 m). The cause
    (`seat_before_v6.jpg`): the seated hips sat far *below* the chair seat, so the kids were sitting on the floor through
    their chairs.
  - Fix: seated hips raised (`SEAT_LIFT` +0.30 on the rig lift) and shins slightly forward, in every sit*/type pose.
  - After (v11): all 12 kids sit on the seat with their feet hanging 7-10 cm clear of the floor (Jack +0.081 m, `seat_after_v11.jpg`).
    That's natural for these proportions; if the director wants the feet planted, a smaller lift (+0.21) would put the soles at
    about 0, but it is untested.
  - **Still open:** Ms Ortiz dips 6 cm under the floor at class_start 12 s, during her walk back to the board. That's the shared walk
    cycle and foot plant, not fixed. Other episode 1 shots were not measured.
- **Hands / wrists: partly done.** I removed the two things I had added that could twist a wrist or mirror one: the wrist flick on the
  typing strikes, and left/right mirroring of the new ep1 poses. The floating forearm (shared sit_back) was already replaced in pass 2.
  **Not done:** a frame-by-frame close look at every hand. The shared rig keys the forearm "bend" on the bone's y axis and
  "point" on the upper arm's y axis. If y is the bone's long axis, that is a roll, not a bend: the likely root of the "twisted
  hand anims". It needs a check of the rig's bone axes in gk_anim / the kit (shared code).
- **Game mode:** the class plays **Gimkit Classic**: question screen + shop, cash ($) for correct answers, most cash when the
  timer ends (GAMES.md section 2, "Gimkit Classic (the original, non-2D mode)", confirmed facts; ep1_notes.md). But
  game_cut1 / game_cut2 in ep1.py still show the old 2D arena with gims running to answer pads and a Quizmaster host. That is
  **not** Classic; the v3 notes want laptop-screen close-ups of the Classic question card and shop instead. Not rebuilt tonight.

## Pass 4 (late, from the client's 11 PM list; self-checked, not critic-scored)

1. **Seated Jack's feet:** the seat lift is now `SEAT_LIFT` 0.25 with toes pointed (`FOOT` +0.9), in place of 0.30.
   Measured with ep1_floorcheck.py on v13: all seated kids' lowest vertex is **+0.03 to +0.05 m** (Jack +0.041 m). Their feet no
   longer go through the floor. They also aren't quite planted: lowering the lift further pushes the hips into the chair seat,
   so the last 3-4 cm needs a longer shin reach or a lower chair. That is a kit or shared rig change. The v11 numbers above are
   superseded.
2. **Jack's reach to the button:** an IK constraint on ForeArm_R (chain 2) aims at an empty on top of the button. Its influence
   is keyed 0→1→1→0 over 12.95-13.95 s (`ec.reach_ik`). Jack's step-in mark moved to (4.9, 3.56) so the button is within arm's
   length, and the glitch shot's start matches it. Measured: **the wrist is 3.5 cm from the button at 13.5 s**
   (13.4 cm at 13.3 s, 5.2 cm at 13.7 s). See `ep1_temp1224/button_reach_v13.jpg`: the palm comes down on the glowing button.
3. Still open: Ms Ortiz -0.06 m at class_start 12 s (shared walk cycle); hand roll axes (shared); game_cut1/2 not Classic.
