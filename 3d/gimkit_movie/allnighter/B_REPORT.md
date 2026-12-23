# Worker B report: sets, camera, title

**WIP, untested.** Unfinished draft saved as it stands. The code described here has not been checked in real episode 1 shots, and in the
only visibility test the classroom frame came out near-blank grey (cause unknown). The last two sections are placeholders.

Branch `gimkit-b`. Files touched: `movie/gk_sets.py`, `gk_sets2.py`, `gk_direct.py`, `gk_ep.py`, `ep1.py`, `ep2.py` (frame size only),
`stills.py`, and two new files, `movie/sets_ep1.py` (episode 1 set rebuild pass) and `movie/set_sheet.py` (four-angle critic sheet tool).
No animation or audio file was edited.

## What changed

1. **Cinema frame.** `gs.cinema(S)` (in `gk_sets.py`) sets 2048x858, 24 fps, 36 mm horizontal sensor. `ep1.py` and `gk_ep.py` call it
   right after the imports; `ep2.py` has the same numbers inline. `stills.py` keeps the scene aspect (width from env `GK_W`, default 1024).
2. **Depth of field.** `gk_direct.focus(ST, cam, acts)` runs after every shot: per hold it picks the person nearest the lens axis
   (speakers preferred) and follows their distance frame by frame; lens >= 45 mm gets f/2.8, wides f/11.
3. **Scope composition.** `gk_direct` now uses the real frame aspect (it assumed 16:9), and a new pass puts a single (one speaker, lens >= 40)
   on a vertical third with lead room in front of the face and eyes on the upper third, unless that would push a listener out of frame.
4. **One collection per set.** `gs.collect(key, root)` moves each set into `SET_<key>`. `gs.show_set(key, frame)` is called at the first
   frame of every shot; `gs.finish_sets()` (after `ST.finish()`) excludes every set collection from the view layer and shows each through
   one collection-instance empty `SETINST_<key>` whose `hide_render` / `hide_viewport` are keyed per shot. (Blender will not keyframe
   collection visibility itself; that was tried first and failed.)
5. **Title sequence.** New set `gs.title_stage`: plank stage, velvet curtain with valance, black wing drapes, three-step plinth,
   free-standing letters "GIMKIT: THE MOVIE", "A Nightshade Entertainment film" standing on the first step, marquee bulbs, brass footlights,
   spot stands, spike-tape marks. Shot `crane_school` (name kept so the music cue still matches) is now this stage alone: house dark with
   "NIGHTSHADE ENTERTAINMENT presents" on screen, then the keys come up on the letters during a slow push-in. The fan-film disclaimer stays.
   `credits_hall` is now the dawn crane on the school and `credits_class` the empty hallway (names and lengths unchanged, 60 s total).
   All credits are text; none are spoken.
6. **Episode 1 sets** (`sets_ep1.py`, applied automatically on top of the base builders):
   - *School exterior:* real brick courses, stone quoins, sills and lintels, dark rooms and blinds behind every window, a keyed warm
     "lit window" material, gutters and downpipes with stains, door lanterns and street lamps with real lights, mown-lawn material,
     planting beds, kerbs, pavement joints, crosswalk, tar patches, bus-zone sign, bike rack with a bike, bin, notice board, roof vents,
     hills and a far street behind the school.
   - *Hallway:* holes beside the doors closed (sky showed through), muted locker colours, number plates, handle plates, padlocks,
     stickers, things on top of lockers, door mats, emergency lights (real spots), exit doors with a lit EXIT sign and banner at the west
     end, clock faces, bucket with rim/handle/wringer, wet-floor sign, bins, fountain back, extinguisher, bench with a backpack, scuffs,
     a moon shaft from the end window for night.
   - *Classroom:* cubbies with backpacks and a basketball, coat rail with jackets, window sills, roller blinds, plants, radiators, poster
     content (lab safety, solar system, science fair), dressed teacher's desk with name plate and lamp, wainscot, tile joints, rug, chalk
     tray, old chalk writing.
   - *Lab 12:* code on every monitor and a real light in front of each, steel shelving with crates/drums/toolbox, lab coats, breaker
     panel, warning signs and door lamp, server racks with status lights, slat blinds with a moon shaft, dressed desk with a lit lamp and
     stool, hazard ring and floor text round the rig, cork board and pipe run on the west wall.
   - Materials: nothing below roughness 0.45 except glass and the window panes (which are meant to reflect).
7. **Night reads as night.** `practicals(setk, look)` in `ep1.py` keys, for every shot, the ceiling panels (each interior now has its own
   panel material, `H["panel_mat"]`), street lamps, lanterns, lit windows, emergency lights, monitor lights, moon shafts and desk lamps
   from the look name. Night room fill was cut (hall 14 -> 0.5, lab 22 -> 0.5); day interiors were brought down from clipping
   (hall 110/150 -> 70/85, class 140 -> 90, projector 1.2 -> 0.45).
8. **Town plaza day counter.** `g2.day_counter` is built into `g2.town` behind the fountain: "TODAY IS / <DAY> / WORK DAY|DAY OFF", seven
   lamps (today's lit), two gooseneck lamps that light it at night. `g2.set_day(H, "TUESDAY", work=True)` sets it for an episode.

## How an episode file selects sets and the cinema frame

- Episodes 3-9: nothing to change. `gk_ep.py` calls `gs.cinema(S)`, collects every `SET_LIST` entry, and `shot()` / `scene()` call
  `gs.show_set(setk, ST.f)` and `gd.focus(...)`; `gs.finish_sets()` runs at the end. The set a shot names is the only one rendered.
- Episode 1 does the same in its own `shot()`. Episode 2 (`ep2.py`) has only the frame size; its sets are NOT yet in collections.
- Day counter: in an episode body, `g2.set_day(SETS["TOWN"][1], "WEDNESDAY", work=False)`.
- Critic sheet of a set without building the cast (about 75 s):
  `python movie/set_sheet.py KEY look out.jpg "x,y,z,tx,ty,tz,lens;..." [handle=value ...]` with KEY in TITLE EXT HALL CLASS LAB PLAZA.

## Critic loop: what was checked

RESULTS_PLACEHOLDER

## Not done / open faults

OPEN_PLACEHOLDER
