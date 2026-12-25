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
