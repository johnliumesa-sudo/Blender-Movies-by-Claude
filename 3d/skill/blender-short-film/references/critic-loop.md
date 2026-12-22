# The critic loop

Use this for every quality pass on assets, animation, sets, shots, story and sound.

## Shape
1. **Build** the thing, or the smallest slice that shows it (only the shots being judged).
2. **Evidence**: render or measure it into one sheet a critic can judge at a glance.
3. **Critic**: a separate agent with only the evidence, the brief and the standard. It lists
   faults worst first, each as: where, what is wrong, exact fix. It may not read the builder's
   code or notes, and it does not edit anything.
4. **Fix** every fault, rebuild the evidence, and send it back. A second critic pass checks the
   reported fixes are visible and looks for new faults.
5. Stop when the critic names nothing a viewer would notice, or when the time box ends. Log the
   open faults in the report.

## Evidence by kind
| Judging | Evidence |
|---|---|
| Character or prop | Front, side, three-quarter, close-up, every state, next to a known character for scale |
| Animation | Every 4th frame across the action tiled into a strip; a crowd shot at three moments |
| Set | Four angles in each lighting look it is used in, with a character standing in it |
| Shot | First, middle and last frame at the delivery frame size |
| Episode | One still every 5 s, labelled with time and shot name, plus the strips above for action |
| Story | The script alone, read by an editor who has the story bible but did not write the script |
| Voices | Speech-to-text of each line against the script; start time against the cue |
| Mix and music | Loudness, peaks, clipping, silences; spectrograms of each music bed |

## Standards the critic holds
- Assets: clean silhouette from every angle, bevelled edges, secondary forms, material variation,
  right scale, nothing that reads as a primitive. The bar is the best asset already in the film.
- Animation: no two characters in unison, idle life in every held pose, anticipation and settle,
  eyes then head then body, planted feet, nothing passing through anything.
- Sets: foreground, midground and background; practical lights; time of day legible; signage and
  wear; no bare floor planes; never another set in view.
- Shots: composed for the frame, the speaker's face visible, lead room, matched eyelines.
- Story: every scene turns; no line only explains; world rules hold; plants are paid off.
- Sound: every line intelligible and on its cue; even loudness; music that changes with the scene.

## Running it at scale
- One builder and one critic per item; items in parallel; builders never judge their own work.
- Split work by discipline across machines so files do not collide: animation, sets and camera,
  sound, story. One machine integrates and builds the proof episode.
- Critics get images and tables, not logs. One image per decision.
