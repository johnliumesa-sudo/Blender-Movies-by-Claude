# Gimkit: The Movie — rebuild plan (written 2026-12-15; DO NOT START until the director says the code word "start")

Rule for the whole run: highest efficiency. Fewest tokens, most detail in the film. No status chatter,
no re-reading files already understood, batch tool calls, build only the shots being changed (--only),
review with stills sheets, one Blender job at a time per machine, use worker sessions for parallel episodes.
Sources of truth: script_v2/ (story changes of 15 Dec), NOTES.md (review notes), this plan.

## 0. Before building (cheap, do first)
- References: research the real Gimkit modes (rules, look, map layout) and write a short fact sheet per mode;
  ask the director for screenshots of Don't Look Down / DLD2 and anything the research cannot settle.
  Every game shown or named in the film must be a real Gimkit mode, used accurately. No invented modes.
- Open questions to the director: new name for Grandma Quill (placeholder); which 100 pets.
- Put each set in its own collection/view layer, visible only in its own shots (kills stray-set errors).

## 1. Assets — bring everything to the standard of the human models (critic loop)
The humans are the bar: real topology, proportions, faces, hair, clothes, hands, shoes.
Loop per asset: build -> turnaround sheet (front, side, 3/4, close-up) -> written critique against the
references -> fix -> repeat until the critic cannot name a further fault. Order:
gims (leads, named, extras) -> pets (incl. the 100 gallery pets) -> Slime King, Golem, Virus, Glitch/fogged ->
props (gear, shield, portal, energy/gimcoin/day counters) -> sets. Nothing ships that reads as a plain ball or box.

## 2. Animation — same critic loop, and lifelike, never synchronised
- Loop per shot type: build -> strip of frames every 4-6 frames (not one still per 5 s) -> critique motion -> fix.
- No two characters do the same action on the same frame. Every background actor gets its own seed:
  different action choice, start time, speed, amplitude, handedness, idle (blink, shift weight, glance, fidget).
  Example to fix: Ms Ortiz's class, where every hand goes up and waves in unison. Some raise a hand, late or
  early; some look at the screen, slump, whisper, type, yawn.
- Anticipation, overlap, follow-through, eye leads head leads body, weight on contacts, no sliding feet.
- Gim walk matched to the reference GIF. No model passes through another, in any scene.

## 3. Story additions (write into script_v2, then build)
- Virus backstory, told properly: which server it came from, that an AI built it (and why), how it then
  took over that AI, how it was locked in the core, and how Jack's door let it out. Told across Grandma
  Quill's legend (ep 4), the council (ep 5), Glitch/the Virus's own lines (eps 7-8) and the core (ep 9).
- Days: characters say which day it is; the day counter shows it. Keep the days-off rule consistent.
- Real Gimkit games only: replace every invented mode and reference (trivia arena, gauntlet modes, festival
  games, class game) with real modes, their real rules and look.
- Chases use Don't Look Down / DLD2: the Virus forces the kids into it and they must climb through to survive.
  Replace the current gauntlet/chase sequences accordingly; built from the real map references.
- Already in script_v2: blackmail, energy never zero, gimcoins (Jack only), Pet Gallery with 100 pets,
  Bolt Dash on the Don't Look Down map, day counter.

## 4. Sets, cameras
- Sets: rebuild to the asset standard; layered depth, real props, signage, lighting per time of day
  (night must read as night); game sets from the real-map references. Title sequence redone, clean.
- Cameras: hand-directed coverage per scene (establishing, singles on the speaker, reactions, inserts);
  no backs of heads on speakers, no cut-off neighbours, no over-tight close-ups, no camera through geometry;
  motivated moves only. Critic loop on stills sheets, then on a low-res playblast of each episode.

## 5. Music and audio — largest gap; must be actually audited, not assumed
- Music: real themes (main theme, town, the Virus, each kid, chase), proper arrangement and variation per
  scene, no looping one tune; better instruments than raw synth tones.
- Voices: recast/re-tune each XTTS voice; regenerate lines that are flat, wrong-paced or mispronounced.
- Audit by measurement (I cannot hear, so check with tools and say so): transcribe every voice line back
  to text and compare with the script; check each line starts at its cue and does not overlap the next;
  loudness per line and per episode, clipping, silence gaps, music ducking under speech; spectrograms of
  music beds to confirm they differ; lip-sync frames against line start times. Fix and re-measure.
- The director's ears are the final check: deliver one short rendered clip with sound early.

## 6. Skill update (blender-short-film)
Add: the asset critic loop at human-model standard; the animation critic loop; "never synchronise crowds"
with per-actor randomisation; one layer per set; real-reference rule for anything based on an existing game;
the measured audio audit; ask for references up front.

## 7. Order of work and proof
0 references -> 1 assets -> 2 animation system -> 3 script -> 4 sets and cameras -> 5 music/audio ->
build episode 1 fully, render a 30-60 s clip with sound, director approves -> episodes 2-9 in parallel
worker sessions -> 5-second stills review + playblast + audio audit per episode -> merge into one .blend.
Report honestly what was checked and what was not.

## Go order (given 2026-12-16): start Thursday 2026-12-17 at 9:30 (taken as AM, MST); stop when all done or at 12:00 PM
Additions from the director with the go order:
- "Ultimate critic loop": animation, scenes/sets and everything else to the quality of the human characters.
- Do every fix in NOTES.md and this plan.
- Story: make it way better, not just patched (stakes, character arcs, jokes, the Virus backstory, payoffs).
- Camera: real cinema frame. Use scope 2.39:1 (2048x858, DCI 2K scope) for every scene, cinema lenses
  (wide 24-35, singles 50-85), depth of field, composed for the wide frame.
- Animation must be LIFELIKE AND CINEMATIC; nothing synchronised.
- Do not stop before everything is complete or the clock reaches 12:00 PM.
Window is 2.5 hours, so work in plan order and build proof on episode 1 first; at 12:00 PM stop cleanly,
leave nothing half-written, and report what is done, what was checked, and what remains.
