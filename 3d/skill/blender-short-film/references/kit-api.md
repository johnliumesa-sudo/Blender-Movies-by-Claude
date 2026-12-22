# Kit API

Everything here is in `assets/kit/`. Run with a Python that has `bpy` 4.5 (`pip install "bpy==4.5.*"`)
or with `blender -b -P film.py -- ...`. Units are metres and seconds; angles are radians.

## The body file

`python film.py my_film.py out/film.blend [--only shotA,shotB]`

Everything above the line `# ==== SHOTS` runs first and defines the film; everything below is the shots.

```python
import sets as gs, model as HM
def park(origin):                       # a set builder: returns (root object, dict of handles)
    R = gs.root("Park", origin)
    gs.box(R, (-30, -30, -0.2), (30, 30, 0), gs.mat((0.38, 0.68, 0.3), 0.95), 0, "Ground")
    return R, dict()
SET_LIST = [("PARK", park, (0, 0, 0)), ("ROOM", room, (300, 0, 0))]   # origins 200+ apart
HUMANS   = {"Ana": dict(HM.JACK, height=1.45), "Ben": dict(HM.WILLIAM)}  # specs for build_human
VOICES   = {"ANA": "Ana", "BEN": "Ben"}      # name used in dialogue -> actor
TOTAL    = 540                               # optional: the shots must add up to this
RENDER   = dict(samples=48, size=(1920, 1080))
def EXTRAS(scene): return {"Rex": dict(root=obj, radius=0.4, height=0.7, animate=rex_anim)}   # optional
# ==== SHOTS
shot(...); scene(...)
```

Names available below the line: `shot, scene, stand, crowd, group_go, cut, credit, flag_text, appear, at,
hold, glowk, lights, wv, Act, ST, SETS, ORG, HUM, GIM, N, E, W_, So, pi, gs`. `SETS["PARK"]` is what the
builder returned. Compass: `E` = +x (0), `N` = +y, `W_`, `So`.

## Act: one character's performance in one shot

Positions are local to the shot's set. Every method returns the Act, so they chain.

| Call | Meaning |
|---|---|
| `Act(x, y, yaw=0, pose="stand", z=0)` | start position, facing and pose |
| `.go(t0, t1, x, y, gait="walk", z=None)` | move there between t0 and t1; gait `walk`, `run`, `sneak` |
| `.fly(t0, t1, x, y, z)` | move with no step cycle (falling, pulled, carried) |
| `.pose(t, name)` | change pose at t (blended) |
| `.face(t, yaw)` | turn the body |
| `.look(t0, t1, yaw, pitch=0)` | turn head and eyes; listeners look at the speaker automatically |
| `.say(t0, t1)` | mouth moves (set for you from `lines`) |
| `.tilt(t, pitch, roll=0)`, `.hop(t, h=0.25, d=0.4)`, `.tumble(rate)` | lean, jump, spin |

Poses: `stand, sit, type, sit_cheer, sit_slump, cheer, point, think, cross, scared, hold, reach, wave,
pull, phone, fall, hang, startle, lean, shrug`. Add one in `stage.pose()`: a dict of bone ->
(pitch, yaw, roll) plus `lift`. Pitch tips forward/up, yaw turns to the character's left, roll leans right.

Helpers: `stand({"Ana": (x, y, yaw[, pose[, z]])})` -> dict of Acts; `crowd(A, names, seed,
(x0, x1, y0, y1), face=None, pose="stand", cheer_at=())`; `group_go(A, names, t0, t1, x, y, gait)`.

## shot() and scene()

```python
shot(name, secs, set_key, cam_keys, acts, look, lines=(), who=None, after=None)
scene(name, secs, set_key, look, acts, lines=(), view=None, dist=None, lens=35, wide_every=3,
      close=1.0, keys=None, high=0.0, after=None)
```

- `cam_keys`: `[(t, camera position, target position, lens mm), ...]`, set-local, interpolated. For a hard
  cut put two keys 0.03 s apart; `cut([...])` drops `None` placeholders.
- `lines`: `[(t, "ANA", "text"), ...]`. They drive mouths, the voice script and the automatic camera.
- `look`: `dawn, dawn_in, day, indoor, dusk, night, game, void, backstage`. Each sets sun, sky colour,
  clouds and stars; add your own to `stage.LOOKS` and `stage.SKYX`.
- `after`: a function run inside the shot for extra keys: `at(obj, "location", t, v)`, `hold(obj, path, v)`,
  `appear(obj, t0, t1)`, `glowk(obj, t, strength)`, `lights([lamps], energy)`, `credit([(text, size)], t0, t1)`,
  `flag_text(parent, text, loc, size, colour, rot, t0, t1)`.
- `scene()` places cameras itself: an establishing wide, then a three-quarter close shot of each new
  speaker (cut when the voice really starts, once `sched.json` exists), back to the wide every few lines.
  `view` is the compass side the wide camera sits on, `dist` its distance, `high` raises it. It casts rays
  from each camera to its subject and moves the camera if a prop or a character is in the way, never swings
  behind the subject, and raises the camera as a last resort. Still check the stills: it is a helper,
  not a director.

Both run the collision pass first (`resolve.py`): standing characters are pushed apart, walks are sampled
at 10 Hz and bent round props up to 4 m wide and round other characters, then smoothed. A character whose
route is truly blocked stops short; give them a clear route.

## Non-human characters

`EXTRAS(scene)` returns `{name: dict(root=object, radius=, height=, animate=fn)}`. Without `animate` the
character slides, turns and hops. With it you key the rig yourself each sampled frame:

```python
def rex_anim(stage, char, act, frame, t, state, world):
    # world: position; state["yaw"]: smoothed facing; state["dist"]: metres walked so far
    ph = state["dist"] / 0.6 * 2 * math.pi          # one step cycle every 0.6 m: feet never slide
    stage.key(char["legs"][0], "rotation_euler", t, math.sin(ph) * 0.5, 0)
```

Drive every step cycle from distance travelled, not from time.

## Sets

`gs.mat(rgb, rough, emit=0)`, `gs.glow(rgb, strength)`, `gs.root(name, origin)`, `gs.box(R, lo, hi, mat,
bevel, name)`, `gs.cyl(R, base, radius, height, mat, segments, top, name)`, `gs.ball(R, centre, radius,
mat, squash, name)`, `gs.text(string, loc, size, parent, mat, rot, align)`, `gs.area(parent, loc, size,
energy, col, rot)`, `gs.point(parent, loc, energy, col)`. Colours are sRGB 0..1. Name props: the names show
up when the collision pass or a camera reports what it avoided.

## Sound

`audio_tables.py` (see `example/example_audio.py`):

```python
BEDS = [("arrive", "plan", "town", 0.5), ("chase", "escape", "chase", 0.55)]   # first shot, last shot, style, volume
CUES = [("arrive", 0.5, "steps", 0.5), ("plan", 9.6, "cheer", 0.5)]            # shot, seconds in, effect, volume
VOICE_NOTES = {"ANA": "11, eager, quick"}
FX = {"zap": lambda: synth.fade(synth.sweep(1800, 200, 0.3), 0.005, 0.1)}      # optional extra effects
```

Music styles: `town, arcade, sneaky, mystery, tension, chase, wonder`. Each bed is composed separately
from its own seed (key, tempo, melody), so no two beds repeat. Effects are the functions in `synth.py`:
`bonk, thud, boom, crash, whoosh, creak, whistle, alarm, beeps, step, steps, snore, rumble, hum, wind,
crickets, fall, door, click, bell_hit, chime, cheer, ring, sparkle, crowd, fireworks, kick, hat, drum_hit`.

Order: `audio.py out.cues.json audio_tables.py` -> `voice_xtts.py out_audio/voice_script.md cast.json`
-> `mix.py out.cues.json` -> `film.py` again. `cast.json` maps a voice name to `[XTTS speaker, pitch]`.
`mix.py` prints how many lines it had to move and by how much; if a shot's lines are sped up, the shot is
too short for its dialogue: lengthen the shot or cut words.

## Episodes

Build each episode as its own `.blend`, then `python merge_movie.py movie.blend ep1.blend ep2.blend ...`.
Each episode becomes a scene; the `MOVIE` scene plays them back to back with their sound.
