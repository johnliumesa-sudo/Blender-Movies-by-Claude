---
name: blender-short-film
description: Make a complete animated film in Blender from Python scripts - story, shot list, modelled and rigged characters, sets, animation, cameras, music and sound effects, generated voices, review stills and a finished .blend. Use this whenever the user wants an animated film, short, cartoon, episode, series, scene, sequel, trailer or "movie" made in Blender or "in 3D", asks for Blender Python that builds or rigs a character (a person, an animal, a mascot) or animates a scene, sends notes on footage or on a .blend, or wants shots, a soundtrack or voices for an animated story - even if they only say "make a movie about X" and never mention Blender or scripts.
---

# Blender short film

A whole animated film is written as Python: a body file holding the sets, the cast and one call
per shot. Running it in Blender (4.5 or newer) builds one `.blend` with every shot on one
timeline, cameras cutting on markers and the sound packed in. Nothing is modelled or keyed by
hand, so a director's note ("she walks through the bench", "the music never changes") is a code
edit and a rebuild.

A tested kit is bundled in `assets/kit/`. Copy it into the working folder and build on it instead
of writing a rig, a walk cycle, a collision pass and a mixer again.

| File | What it gives you |
|---|---|
| `film.py` | The runner. `shot()` (hand-keyed camera), `scene()` (automatic coverage: wide, then a cut to each speaker), helpers for props, lights, crowds, credits. |
| `stage.py` | `Act` (a performance: go, pose, face, look, hop...), the pose library, walk/run/sneak cycles, mouths, eye lines, lighting looks, a sky dome with clouds and stars. |
| `resolve.py` | Collision pass: every path is bent round furniture and round other characters, so nobody walks through anything. |
| `humans/` | Topology-first human builder: `build_human(spec)` returns a rigged, skinned human with fingers, clothes, hair and a face that blinks, looks and speaks. |
| `sets.py` | Set primitives: `mat, glow, root, box, cyl, ball, text, area, point`. |
| `synth.py`, `music.py`, `audio.py` | Sound effects and a composer (seven styles, a new tune per music bed), laid on the timeline from a cue table; writes the numbered voice script. |
| `voice_xtts.py`, `mix.py` | Local text-to-speech for every line (three takes, best length kept) and a mixer that fits lines into their shots and writes the schedule mouths and cameras follow. |
| `merge_movie.py` | Joins episode `.blend` files into one file with a MOVIE scene. |
| `example/` | A 24-second film, its sound tables and voice cast. Start by copying it. |
| `scripts/review_stills.py` | One still every 5 seconds, tiled into labelled sheets, for the review. |
| `scripts/render_preview.py` | A low-resolution preview video on a machine with no graphics card. |

Read `references/kit-api.md` before writing shots, `references/modeling.md` before building any
character or prop, and `references/lessons.md` before planning and again before delivering.

## How a film gets made

Work in this order when quality matters: **models, then animation, then story polish, then
materials**. A weak model cannot be saved by anything that comes after it.

### 1. Agree the film in a few lines, then go

Settle the premise and ending, the cast, the running time, the title and credit line, and whether
it is one film or episodes. Ask only what you cannot reasonably choose; a user who says "do it
yourself" wants the film, not a questionnaire.

Ask once, in one line, for **reference images or videos** of characters, sets, props, style and
motion, and for any model files they already have. Skip the question if they have sent some or
told you to decide everything. Never wait on the answer. When references arrive, look at every
image and at stills taken every 0.5-1 s from videos, and match proportions, colours, silhouettes
and the timing of each move. A model file the user made becomes the character itself.

If the film is based on an existing game, show or brand, find out whether it is a private hobby
project. Build from the user's own designs, do not copy official logos or art, and do not
recreate an existing film.

**Never invent what already exists.** When the film shows a real thing (a game's modes and maps,
a sport, a city, a machine), research it before writing or building, write a short fact sheet
with every fact marked confirmed or unconfirmed, and build only from confirmed facts or the
user's references. "None of the games match the actual games" is a rejection you can prevent in
ten minutes. Ask for references for motion and voices as well as looks.

Say up front what this machine can and cannot do. A cloud or headless machine has no graphics
card: it builds the `.blend` and renders check stills, but full-quality video is rendered on the
user's computer. Give an honest time estimate and revise it when it changes.

### 2. Write the story before any shot

Beats first: every shot needs something happening, and a gag or a turn every 3-5 seconds. For a
series, write a short bible (world rules, each character's want and flaw, the ending), then a
script per episode, then read the whole thing for continuity. Every episode ends on a hand-off
frame that matches the next one's first frame (poses, camera, time of day), and titles, recaps
and credits are separate pieces so the episodes can later be joined into one film.

### 3. Build the cast and props, and critique them

Follow `references/modeling.md`. In short: humans come from `humans/model.build_human(spec)`;
a character the user modelled is appended from their file and instanced with new colours and
accessories; animals and creatures are built with the same quad-cage tools and their own rig.

Render a sheet of every character (front, side, three-quarter, face close-up, a pose) next to
its reference and act as a harsh critic: proportions, silhouette, face, hands, where clothes
meet skin, accessories that cut through the body. Fix and re-render until you run out of
complaints. Give each named character one clear visual difference. Do this before any shot
exists; every later step multiplies a bad model.

### 4. Write the body file

Copy `example/example_film.py`. Above the `# ==== SHOTS` line: set builders, `SET_LIST`,
`HUMANS`, `VOICES`, optional `EXTRAS` (non-human characters) and `TOTAL`. Below it: the shots.

```python
A = {"Ana": Act(-8, 0, E).go(0.5, 5.5, 5.0, 0.0, "run").pose(6.2, "point"), "Ben": Act(5.2, 1.4, N, "think")}
shot("arrive", 8, "PARK", [(0, (-2, -9, 2.2), (-3, 0, 1.0), 30), (8, (3, -8, 2.0), (4.5, 0.8, 1.1), 35)], A, "day",
     lines=[(6.2, "ANA", "Ben! Is that my kite up there?")])
```

Keep shots short (8-24 s). Use `scene()` for dialogue and let it place the cameras; use `shot()`
with your own camera keys for openings, action and anything composed. Sets get real detail:
ground, walls, furniture, signs, background buildings, lamps, and something moving.

### 5. Build, then check stills

```bash
python assets/kit/film.py my_film.py out/film.blend --only arrive,plan     # seconds to minutes
python assets/kit/film.py my_film.py out/film.blend                        # the whole film
python scripts/review_stills.py out/film.blend out/review --every 5
```

Read every sheet. You are checking what a viewer would notice: the subject in frame and not
behind a post or wall, nobody inside another character or a prop, no cut-off heads, no black or
blown-out frames, a sky outdoors, characters facing who they talk to, feet on the ground, a
visible reaction when something happens. Write the defects down per shot, fix the cause (often
in a helper, so it is fixed everywhere), rebuild and review again until the sheets are clean.

### 6. Sound, voices and the mix

```bash
python assets/kit/audio.py out/film.cues.json my_audio.py      # soundtrack.wav + voice_script.md
xtts_env/bin/python assets/kit/voice_xtts.py out/film_audio/voice_script.md cast.json   # one wav per line (Coqui XTTS v2, local)
python assets/kit/mix.py out/film.cues.json                    # mix.wav + sched.json
python assets/kit/film.py my_film.py out/film.blend            # rebuild: mix packed in, mouths and cuts on the real voice times
```

Every action the viewer sees gets a sound. Give each run of shots its own music bed and style so
the music changes with the story. Voices are generated locally; if the user would rather record
or use a service, hand them `voice_script.md` (numbered lines, timecodes, acting notes).
Credits are never spoken. The file plays in sync because the scene is set to sync to audio.

### 7. Deliver

The deliverable is normally the `.blend` (sound packed, 1080p, 24 fps). For a series, join the
episodes with `merge_movie.py`. Files over the upload limit go in a multi-part zip (`zip -0`;
the contents are already compressed). Tell the user how to watch it (scene menu, Numpad 0,
Material Preview, Space, Playback > Sync to Audio) and how to render it (Render > Render
Animation), with a render-time estimate for their machine.

Report honestly what you checked (builds, stills of which shots) and what you could not (motion,
how it sounds). The user will watch it and send notes; that is the normal next step.

### 8. The critic loop

Quality comes from a loop, not from a first pass: **build -> evidence -> critic -> fix**, repeated
until the critic cannot name a fault or the time box ends (then log the open faults; never hide
them). Read `references/critic-loop.md` before any quality pass. The short version:

- The critic is a separate agent that sees only the evidence and the standard, never the
  builder's reasoning, and must name concrete faults with a fix ("left arm passes through the desk
  at frame 212"). "Looks fine" is not a result.
- Evidence fits the thing judged: a turnaround sheet for an asset (next to a character for
  scale), a strip of every 4th frame for animation (a still every 5 s cannot show motion), four
  angles per lighting look for a set, first/middle/last frame for a shot, measurements and
  spectrograms for sound.
- One bar for everything. Whatever asset the user liked most is the standard for all the rest;
  nothing ships that reads as a bare ball, box or cylinder.
- Prove the approach on one episode and get the user to watch a short rendered clip with sound
  before rolling it across the others.

- Running several chats? Use the generic task teams in `references/teams.md` (Story, Reference, Modeling,
  Sets, Animation, Camera, Sound, Assembly, Critic), at most two at a time, each judged by the Critic.

### 9. Lifelike, cinematic motion

- **Never synchronise a crowd.** Every character gets its own seed (from its name) that drives
  action choice, start offset (0.2-1.5 s), speed (about 15 % either way), amplitude, handedness
  and an always-on idle layer: blink, breathe, shift weight, glance, fidget. A class asked a
  question does not raise 20 hands on one frame: some raise early, some late, one half-raises,
  one whispers, one keeps typing, one slumps.
- Eyes lead, then the head, then the body. Anticipate before a move, overlap and settle after it.
  Reactions land 4-10 frames after their cause and are staggered between characters.
- Feet stay planted; arcs, not straight lines; slow in and slow out; secondary motion on hair,
  hats, tails and capes. Stage each shot so it reads in silhouette, one idea per shot.
- **No dead holds.** A reaction pose that is keyed and then held (arm straight up for two
  seconds) reads as a mannequin even when everyone's timing differs. Every held reaction keeps
  moving on its own rhythm: a fist pumps, raised hands shake, the torso rocks, the head bobs; then
  it comes down within about 1-2 s. Standing characters (a teacher at the board) shift weight,
  sway and move their hands between lines.
- **A look is a body turn.** Turning only the head reads as frozen in a wide shot. Lean, twist
  the chest or shift in the seat with it.
- **Size the action to the shot.** In a wide, a 40-pixel figure needs a big, clear silhouette
  change or it reads as nothing; small reactions belong in medium shots. If a reaction beat
  matters, cut closer for it.
- Judge motion from **frame strips** (every 4th frame over the beat), never from one still per
  scene; a fresh critic agent per round, given only the strips and this standard, scoring each
  shot and saying FIXED / SAME / WORSE for every earlier fault.
- Use a real cinema frame unless told otherwise: 2.39:1 (2048x858), wides at 24-35 mm, singles at
  50-85 mm with depth of field, composed on thirds with lead room, eyelines matched across cuts,
  no speaker shown from behind, nobody cut by the frame edge unless it is a composed over-shoulder.

### 10. Take notes like a director's assistant

Notes arrive terse and blunt ("anims are bad", "no sky", "audio isnt lined up"). Each names a
symptom; find the cause and fix it everywhere, not only where it was noticed. Keep a list, work
through all of it, rebuild, and re-check stills of each fixed shot. If the user re-cut the film
in an editor, fit sound and replacement footage to their timeline instead of regenerating yours.

## Things that are easy to get wrong

- Save with the user's Blender version or older; a file from a newer Blender will not open.
  `pip install "bpy==4.5.*"` gives a matching headless Blender.
- EEVEE aborts on a machine with no display. Use Cycles on CPU for stills, small and few samples.
- Put each set in its own collection and hide it outside the shots that use it. Distance alone
  (origins 200 m apart) is not enough: a long lens or a wide title shot still finds the next set.
- Audit sound by measurement, because you cannot hear it: transcribe every voice line back and
  compare it with the script, check each line starts on its cue and does not overlap the next,
  measure loudness, peaks, clipping and silences, and compare music beds for repeats. Then get
  the user's ears on a short clip; say plainly that yours were measurements.
- Music is melody, harmony, bass and rhythm with a distinct cue per scene type. One looping
  synth bed under a whole episode is noticed at once.
- World rules must survive a ten-year-old: if zero energy means you fade, nobody stands around
  at zero. Re-read every rule against every scene before voicing.
- A timed run has a hard stop: launch nothing that cannot finish inside the window, give every
  background job a timeout, stop helpers before the deadline, and leave no scheduled tasks behind.
- Build meshes with `from_pydata` or bmesh in one pass; per-object operators in a loop take minutes.
- A long job is split into background chunks, and a running script is never edited.
- Long builds and renders compete for cores: three at once is slower than one after another.
- Captions: by default only the title and credits. Dialogue is voiced, not written on screen.
