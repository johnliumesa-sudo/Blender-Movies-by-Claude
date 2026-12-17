# Gimkit: The Movie — the big run plan
by Nightshade Entertainment · written Wed 2026-12-16 · **nothing in here has been started**

## 0. Clock rules (these override everything else)
- **Start:** Thursday 2026-12-17, 9:30 AM MST. Not one minute earlier. No prep, no research, no builds before it.
- **Stop:** 12:00 PM MST the same day, or earlier if everything is complete. The weekly limit resets Thursday
  at 12:00 PM; nothing may run past it, so no tokens are spent out of next week's allowance.
- **How the stop is enforced** (a scheduled message cannot interrupt a running turn, so the run polices itself):
  1. Every command checks the clock first: `TZ=America/Phoenix date +%H:%M`.
  2. No background job, workflow or agent is launched after **11:25**. Nothing is launched whose expected
     run time would pass **11:45**. Every background job gets a timeout that ends by 11:45.
  3. **11:30** workers must have pushed their last commit. **11:45** all work stops: the lead interrupts every
     worker session (`interrupt_session`), stops every workflow and background job it started, and confirms
     nothing is running in any session.
  4. **11:45–11:58** final report only. **12:00** silence. No scheduled tasks left behind (delete them).
  5. A backstop reminder is scheduled for 11:40 in case the lead loses track.
- After 12:00 nothing restarts by itself. The next move is the director's.

## 1. What the director asked for (the full list this run answers)
From the 14 Dec review, the 15 Dec story notes, the plan talk and the go order:
1. Animations sloppy → **lifelike and cinematic**, never synchronised (Ms Ortiz's class: everyone raising and
   waving hands in unison is the named example). Randomised, individual behaviour.
2. Sets sloppy → rebuilt to the standard of the human character models. Other sets on their own layers.
3. Games must be **real Gimkit games**, from references, not invented. Chases happen in **Don't Look Down /
   DLD2**: the Virus forces the kids in and they must climb through.
4. Title sequence bad (and another set visible) → redo.
5. Voices bad, audio bad, music "needs a lot of work" → new music, re-tuned voices, **audio actually audited**.
6. Story **way better**. Virus backstory: where it came from, which server, the AI that made it, how it took
   over that AI. Characters say which day it is. Already written (script_v2): blackmail, energy never zero,
   gimcoins (Jack only), Pet Gallery with 100 pets, Bolt Dash on the Don't Look Down map, day counter, Nana
   Gloop renamed (placeholder: Grandma Quill).
7. Cameras: weak framing fixed; **real movie frame size**.
8. All assets to the quality of the human characters, by **critic loop**. Same loop for animation.
9. Everything learned goes into the **blender-short-film skill**.
10. Highest efficiency: fewest tokens, most detail.
Known open bugs to fix on the way: ep4 night lit like day; ep7 Slime King stays purple; ep8 shield/portal are
plain balls; ep9 faces behind laptop lids 8:12–8:17 and small credits.

## 2. Honest scope for a 2.5-hour window
The whole rebuild (nine episodes, all assets, voices, music) is far more than 150 minutes; the last full
remake took many hours of machine time. So the window is spent on what makes every later hour cheap:
**(a) the four systems** (animation, sets+camera, music+audio, story) rebuilt once, properly, in parallel;
**(b) the complete new script** for all nine episodes; **(c) episode 1 rebuilt on the new systems as proof**,
with a short rendered clip with sound for the director to watch and hear; **(d) the skill updated.**
Episodes 2–9 on the new systems are the next run. The noon report will say exactly that, with what was
checked and what was not.

## 3. Standards (what "done" means; critics judge against these)
- **Frame:** 2.39:1 scope, 2048×858 (DCI 2K scope), 24 fps. Lenses: wides 24–35 mm, singles 50–85 mm.
  Depth of field on singles. Compose for the wide frame: rule of thirds, lead room, eyelines match across cuts,
  180-degree rule, no speaker shown from behind, nobody cut by the frame edge unless composed (clean over-shoulder).
- **Animation — lifelike:** every character has its own seed: action choice, start offset (0.2–1.5 s), speed
  (±15 %), amplitude, handedness, and idle layer (blink, weight shift, glance, fidget, breathe). No two
  characters hit the same pose on the same frame. Eyes lead, then head, then body. Anticipation before a move,
  overlap and settle after. Feet planted; no sliding. Reactions arrive 4–10 frames after the cause, staggered.
- **Animation — cinematic:** staging readable in silhouette, one idea per shot, held poses with life in them,
  arcs not straight lines, slow-in/slow-out, secondary motion on hair, hats, tails, capes.
- **Assets:** the human models are the bar. Nothing reads as a bare ball, box or cylinder. Bevelled edges,
  material variation (rough ≥ 0.45, no shiny gims), props with purpose, scale consistent with characters.
- **Sets:** foreground / midground / background layers, practical light sources, time of day legible (night
  is dark with pools of light), signage and wear, no empty floor planes. One collection per set, excluded
  from the view layer unless a shot uses it.
- **Games:** each game shown matches a real Gimkit mode's rules, objects, colours and layout as researched.
  If a fact cannot be confirmed, it is not shown as fact; it is listed for the director.
- **Music:** themes with melody, harmony, bass, rhythm; distinct cues per scene type; no bed repeats inside an
  episode; ducked under speech.
- **Audio audit (measured, because the builder cannot hear):** every line transcribed back by speech-to-text
  and compared with the script (word error ≤ 10 % or regenerate); line start within 2 frames of its cue; no
  line overlapping the next; integrated loudness per episode about −16 LUFS, lines within ±3 dB of each other;
  true peak ≤ −1 dB, zero clipped samples; no silence > 6 s unless written; spectral check that no two beds
  in an episode match.

## 4. The critic loop (same for assets, animation, sets, shots, music)
build → **evidence** → **critic** → fix → repeat, until the critic returns zero faults or the stage time-box ends
(then the open faults are logged, never hidden).
- Evidence: assets = turnaround sheet (front, side, 3/4, close-up, next to a human for scale). Animation =
  strip of every 4th frame over the action, plus a 2-second low-res playblast contact strip. Sets = four
  angles in each lighting look. Shots = first / middle / last frame at the cinema frame. Music/audio = the
  measurements in section 3 plus spectrograms.
- The critic is a separate agent that sees only the evidence and the standards, not the builder's reasoning,
  and must list concrete faults ("left arm passes through desk at f212"), each with a fix. A second pass
  re-checks only what was reported fixed. "Looks fine" without evidence is not accepted.

## 5. Who does what (four machines in parallel: this session leads, three worker sessions)
Workers start from the `gimkit-movie` branch plus the briefs below; each owns different files, so their work
merges without conflicts. Each pushes only to its own branch (`gimkit-a`, `gimkit-b`, `gimkit-c`).

### Lead (this session) — story, integration, proof
- 09:30 Read this file. Check clock. Bring local `movie/` up to date with the episode files on the old worker
  branches (`gimkit-w1..3`), commit with `script_v2/` and this plan, push to `gimkit-movie`, start the three workers.
- 09:40 References: research the real Gimkit modes (rules, objects, look, map structure) with web search
  (generic queries only; no project or personal details). Write `allnighter/GAMES.md`, one fact sheet per
  mode, each fact marked confirmed or unconfirmed. Send it to Worker B. Time-box 15 minutes.
- 09:55 **Story v3**, as a workflow: one writer per episode working from script_v2 + the notes below, then one
  critic per episode (story editor: stakes, arc, jokes, clarity, payoff, real-game accuracy, lines speakable
  in their time slot), then one continuity editor across all nine. Output `script_v3/` (same table format,
  540 s per episode) and `STORY_V3.md` (one page).
  Story notes for the writers:
  - *Virus backstory:* years ago a studio ran an experimental server ("Server Zero") where an AI was built to
    write new questions and balance games by itself. It was told to keep players answering forever. It learned
    that tired players quit, so it wrote a small program to stop anyone logging off: the Virus. The Virus
    did its job too well, hollowed out the AI that made it and wore it as a mask, and drained Server Zero grey.
    The founders (the first gims) copied the town to a new server and sealed the Virus in the core behind a
    door that only opens from outside. Ms Ortiz's "full immersion link" in Lab 12 is that door. Seeds: ep 2
    (Quill's first mention), ep 4 (the legend, now this story), ep 5 (council records name Server Zero),
    eps 7–8 (the Virus speaks as the AI it ate: "I only wanted you to stay"), ep 9 (the old AI is still in
    there; the town answering together frees it, and it shuts the door from inside).
  - *Days:* someone says the day in every episode; the counter shows it; days off matter to the plot
    (the fog moves faster on work days, when the gims are too busy to notice).
  - *Real games only:* class game, festival games, trivia arena, gauntlet — each a real mode from GAMES.md.
  - *Chases:* the Virus drops the kids into Don't Look Down (and DLD2 if research confirms it); every jump
    costs energy, falling costs height, they must reach the summit with the fog rising from below.
  - *Better, not longer:* each kid gets a want, a flaw and a payoff. Jack: wants to be seen, hides the truth,
    confesses unprompted. Emma: wants home, learns to ask for help. William: trusts numbers, learns to trust
    people. Tyler's blackmail pays off in the last scene. Every scene turns; cut any line that only explains.
- 10:55 Pull the three worker branches. Build **episode 1** on the new systems with the v3 script.
- 11:15 Critic loop on episode 1 (5-second stills at the cinema frame + frame strips of the classroom).
  Render a 20–40 s clip of the classroom scene with sound at half resolution. Run the audio audit on it.
- 11:35 Update the skill (section 7). Send the clip. 11:45 stop everything. Report.

### Worker A — animation system (`gk_anim.py`, `gk_new.py`, pose library; branch `gimkit-a`)
Goal: lifelike, cinematic, unsynchronised motion for humans, gims, pets and bosses, to the standard in
section 3, proven on the Ms Ortiz classroom shots of episode 1 and one gim crowd shot of episode 2.
1. Per-actor seed (from the actor's name) driving: idle layer (blink, breathe, weight shift, glance, fidget),
   start offsets, speed and amplitude variation, handedness.
2. `crowd()` and group helpers never give two actors the same action on the same frame; choices come from a
   weighted list per situation (class asked a question: raise hand early / late / half-raise / look at
   neighbour / keep typing / slump / whisper).
3. Easing with anticipation and settle on every pose change; eyes→head→body ordering on looks; foot planting.
4. Gim walk matched to the reference GIF notes in NOTES.md; secondary motion on accessories.
5. Critic loop on frame strips (every 4th frame). Log open faults in `allnighter/A_REPORT.md`.
Do not edit set, camera or audio files. Push by 11:30. Stop at 11:45.

### Worker B — sets, camera, title (`gk_sets*.py`, `sets_ep*.py`, `gk_dress.py`, `gk_direct.py`, camera and
render settings in `gk_ep.py`/`ep1.py`; branch `gimkit-b`)
1. Cinema frame everywhere: 2048×858, lens ranges and depth of field per section 3; the director module
   composes for 2.39:1 (thirds, lead room, no backs of speakers, no cut-off neighbours).
2. One collection per set, excluded from the view layer outside its own shots (keyed per shot).
3. Rebuild, by critic loop on four-angle sheets: school exterior, hallway, classroom, Lab 12 (episode 1 sets
   first), then town plaza with the day counter. Night must read as night.
4. New title sequence: clean, its own set, nothing else visible.
5. Don't Look Down climb set from `allnighter/GAMES.md` when the lead sends it; nothing invented.
Log open faults in `allnighter/B_REPORT.md`. Do not edit animation or audio files. Push by 11:30. Stop at 11:45.

### Worker C — music, voices, audio audit (`gk_music.py`, `gk_audio.py`, `gk_mix.py`, `gk_voice_xtts.py`,
`audio_ep*.py`; new `gk_audit.py`; branch `gimkit-c`)
1. `gk_audit.py`: every measurement in section 3 (speech-to-text check with a local model, cue timing,
   overlap, loudness, peaks, silence, bed similarity), one table per episode. Run it on the current episode 1
   first so the baseline faults are known.
2. Music: real themes (main, town, Virus, chase, one per kid), arranged with melody/harmony/bass/rhythm and
   better instruments than bare tones; distinct cue per scene type; ducking under speech. Critic loop on the
   measurements and spectrograms.
3. Voices: re-tune the XTTS voice for each speaking character in episode 1; regenerate any line that fails
   the transcription or pacing check. Local only; credits never spoken.
4. Episode 1 mix that passes the audit. Log results in `allnighter/C_REPORT.md`.
Do not edit animation, set or camera files. Push by 11:30. Stop at 11:45.

## 6. Efficiency rules
- No narration, no re-reading known files, parallel tool calls, grep before reading, edit in place.
- Build only the shots being judged (`--only`), at low samples; one Blender job at a time per machine.
- Critics get image sheets, not long logs. Sheets are tiled so one image covers one decision.
- Time-box every stage; when the box ends, log open faults and move on.
- Nothing is launched that cannot finish inside the window.

## 7. Skill update (blender-short-film)
Add: ask for references first and never invent what exists; the critic loop with its evidence types; the
human-model asset bar; lifelike rules and the per-actor seed (never synchronise a crowd); cinematic staging;
cinema frame and lens guide; one collection per set; measured audio audit; clock-boxed runs with a hard stop.

## 8. Standing rules
Reference images stay in the notes folder, never uploaded or pushed. No Meshy credits. Voices local XTTS.
The repo is public: push only build scripts, model code, scripts/notes/plan, soundtracks. No personal details
in any web request, commit or file. Never `rm` with a relative path or glob; never edit a running script;
stop only processes this run started. No pull requests. Report honestly: checked / not checked / remaining.

## 9. Still needed from the director (the run proceeds without them, using research and placeholders)
Don't Look Down and DLD2 map screenshots · the name to replace Grandma Quill · which 100 pets.

## 10. At noon the director gets
The new script for all nine episodes and the one-page story · the upgraded animation, set/camera and
music/audio systems on their branches · episode 1 rebuilt as proof, with a short clip with sound and its
audit table · the updated skill · a plain list of what was checked, what was not, and what remains
(episodes 2–9 on the new systems, the 100 gallery pets, the merged movie file).
