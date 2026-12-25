# Episode 5: temp run, Thu 24 Dec (8-11 PM MST). WIP, does not pass (extended to 10:40 by Nightshade)

Branch `temp-ep5`, based on `gimkit-movie` at c330c40. The only code file changed is `movie/ep5_body.py`. It belongs to episode 5 and the runner already reads it, so `gk_ep.py` needs **no hook line**.
Check images are in `reports/ep5_temp1224/`. The `before_stills_*` files are the 5-second stills of the old build (parts ac, ad, af). The `*_after` files are the strips the re-check critic scored. The `*_final` files are the strips scored in the final pass (round 2, below).

## How the 3-4 weakest shots were picked
I built the whole episode, rendered 108 stills (one every 5 s) and read all of them. These shots were the weakest:
- **shop / buy** (SHOP set):
  - The camera stayed behind the kids' backs.
  - Coinz was a small yellow blob on a yellow wall, hidden by the counter.
  - The items for sale never appeared. A scale key at frame 1 in `buy` hid them for the whole film up to that point.
  - Jack walked through a pedestal.
  - In `buy` the three kids stood in a lined-up block for 9 s.
- **coinz_offer** (COUNCIL): the cameras were high and pointed at the floor, and Coinz was cut off.
- **gate_out** opening (GATE):
  - The camera whip-panned 180 degrees across an empty floor.
  - The kids walked through the row of low crates.
  - A broom prop sat in their path.

## What changed (all in `ep5_body.py`, marked `temp-ep5 1224`)
- **2.39:1 for the whole episode:** a render border inside the 1920x1080 master, giving black bars that work with any lens.
  - This is a note for Nightshade, not a request. If every episode should be 2.39, the same 3 lines belong in `gk_ep.py`, the shared file that I did not edit.
- **SHOP dressing (episode-5 code only):**
  - Walls are purple, matching the director's upgrade-shop reference, a "purple panel". Yellow Coinz now reads.
  - Coinz stands on a wooden step. He used to float at z 0.69.
  - Price tags turned to face the counter-side cameras. They read mirrored before.
- **shop:**
  - The kids walk in down the aisles between the pedestals, with staggered starts, toward a high camera behind the counter.
  - Each kid gets their own beat: Jack leans in and bounces, William switches to a thinking pose, Emma recoils with a hop at "999".
  - Coinz gets front three-quarter singles in front of the purple wall.
  - The items now float with their own phase offsets.
- **buy:**
  - Each kid stands beside the pedestal of their own item: Jack and the boots, William and the shield, Emma and the map.
  - Each hand-off gets its own medium shot from the counter side.
  - The item arcs off its pedestal, grows, and pops into "inventory" just above the kid's head.
  - Each kid reacts differently: Jack hops big and goes happy, William recoils and thinks, Emma tilts and hops.
  - Eye-lines follow each item, a few frames apart from kid to kid.
  - Items go back on their pedestals after the shot.
- **coinz_offer:**
  - Eye-level coverage from one side of the line, clear of the table.
  - Coinz enters, and the kids' heads turn to him one after another.
  - Coinz's pitch gets lean, point and hop beats.
  - At "zero" each kid reacts differently.
- **gate_out:**
  - The opening is a crane follow toward the gate.
  - The kids start past the crates, and the broom is moved to the wall.
  - Reactions are staggered as the doors open: William is scared, Jack hops, Sprocket hops.
  - The final turn to camera is staggered, with different angles.
  - The door glow is toned down.
  - The final hold is unchanged, because it is the hand-off frame into episode 6.

## Critic (one subagent, given only the strips and the standard). Pass is 8/10 with all 7 checks at 2
| shot | first pass | re-check |
|---|---|---|
| coinz_offer | 3 | **4** |
| shop | 3 | **4** |
| buy | 2 | **3** |
| gate_out | 4 | **6** |

After the re-check I made a few unscored fixes for faults the critic named and that were clearly broken:
- Coinz was hidden behind the till in `buy`. The camera has moved.
- The item sank into a kid's head. It now pops above the head.
- The gate was blown out. The glow is lower.
- The council table was in the foreground of the coinz_offer opening. The camera has moved.

**No shot passes. This is WIP.**

## Faults still open (from the re-check, honest list)
- **Frozen holds** of 2-4 s on the singles in all four shots. The rig's acting vocabulary (hop, tilt, pose) is thin for "lean in to read" and "recoil". Real fixes:
  - richer gim poses in `gk_anim`, a shared file (note for Nightshade);
  - or shorter holds, with cuts at the line breaks.
- **Edge cuts:**
  - coinz_offer opening: the kids sit on the left edge and Coinz enters cut by the right edge;
  - shop: the red kid is cut at the bottom in the reverse;
  - gate_out: Sprocket is cut by the right edge in the final line-up, which is the hand-off frame, so it was left alone.
- **Lighting:** there is no rim light anywhere and the walls are lit flat. The open gate is still very bright.
- **gate_out:**
  - a hard cut of about 90 degrees at 8 s;
  - the blue kid touches the dark-blue kid at about 13-14 s;
  - the final line-up is evenly spaced and settles almost together.
- **Repetition:** each of the three hand-offs in buy uses the same framing and timing.
- **Bigger than tonight: `ep5_body.py` is still built from the v2 script, not v3** (`script_v3/voice_script_ep5.md`):
  - v3 cuts `petstore`. That shot is a pet store in town, which spoils the episode 6 Pet Gallery, and it is not a real game mode.
  - v3 replaces it with `fish_shift`, a Fishtopia shift.
  - v3 also re-cuts the scene list (`bell`, `records`, no `blessing`, `haggle` or `trip`, and so on).
  - v3 changes the energy counter to 9 -> 69 -> 189 -> 385 -> 5. The current build shows 0 -> 45 -> 135 -> 215 -> 385.
  - These need a rebuild of the episode body plus new voices. None of it was attempted tonight.

## Round 2 (Nightshade extended the run to 10:40 PM): what was added
All of this is in `ep5_body.py` again; `gk_anim` and the other shared files are untouched.
- **`alive(A, secs, seed)`**: a local acting layer.
  - Every standing gim gets its own weight shifts: roll and pitch leans that ease in and settle.
  - Each also gets its own glances, at random times seeded per actor.
  - Both stay clear of the tilts, hops, looks and walks already written.
  - Applied to coinz_offer, shop, buy, gate_out, drill and dinner.
- **`shotlight()`**: area lights keyed on for one shot only.
  - Warm rims sit behind the groups, opposite the main cameras.
  - A cool rim sits behind Coinz.
  - Soft keys come from the camera side.
  - The council table glow and the dinner bowls are turned down.
- **gate_out:**
  - The group walks 1.4 m apart, so the kids no longer touch.
  - Hold 2 stays on the opening's side of the line, and the doors are seen opening.
  - **Hand-off frame changed slightly:** lens 35 -> 32 and the camera 0.3 m to the right, so Sprocket is no longer cut. The kids stand at x -1.65 / -0.25 / 1.15 and Sprocket at 2.5. Episode 6's first frame needs to match.
- **Next two weakest shots:**
  - **drill:** each kid runs the drill their own way (fast and overshooting, late and careful, steady). The run hold is shot down the street axis, so the lamp pole no longer blocks it. Jack's lane is clear of the fountain. The captain gets point, lean and hop beats.
  - **dinner:**
    - The six now sit evenly on a 1.15 m ring round the table. Emma used to sit inside Mama.
    - A high establishing shot opens the scene.
    - Each speaker gets an over-the-shoulder single across the table, slightly high.
    - Each speaker gets a lean.

## Final critic pass (one subagent; strips only; pass = 8 with all checks at 2)
| shot | pass 1 | re-check | **final** |
|---|---|---|---|
| coinz_offer | 3 | 4 | **4** |
| shop | 3 | 4 | **3** |
| buy | 2 | 3 | **3** |
| gate_out | 4 | 6 | **6** |
| drill | (not scored before) | | **3** |
| dinner | (not scored before) | | **4** |

**No shot passes.** shop and buy did not improve in the final pass. The critic now singles out staging: the flying items still don't read, and price tags are cut at the frame edge.

## Faults still open after the final pass (honest list)
- **The local layer is too small to fix acting.** The shopkeeper's pitch, the captain's lines, the line-up and the dinner listeners still read as frozen at 1 frame per second. The leans are 3-5 degrees.
  - The real fix is bigger gim acting poses in `gk_anim`: lean-in, deflate, squash on stops. That is shared code, so it is a note for Nightshade.
- **buy:** the item flights and the "inventory" pops are not visible in the strips. Fix: a wider two-shot that holds pedestal and kid together, plus bigger items or a trail.
- **Edge cuts:**
  - price labels in the shop singles;
  - the blue kid in buy;
  - the captain and the kids in the drill wide shots.
- **drill:**
  - the moves are framed too small;
  - the camera jumps around the fountain;
  - the blue kid clips the fountain rim.
- **dinner:**
  - coverage circles the table with no single line of action;
  - the wall and the lamp are hot;
  - two kids touch at the rug edge in the establishing shot.
- **gate_out:**
  - crates hide feet in the opening;
  - the critic still reads the cut into the final reverse as crossing the line;
  - the line-up holds for 6 s.
- **Lighting:** the shotlights help, but the critic still calls every interior flat. Rims need to be stronger, with more contrast.
- **v2 vs v3 script:** see above. Logged by Nightshade for a later rebuild.

## Format change (Nightshade, after round 2): true 1920x804, horizontal sensor fit
- `ep5_body.py` pre-section:
  - The 1080 render border is gone.
  - It now sets `resolution 1920x804` and `use_border False`.
  - The scene camera is set to `sensor_fit HORIZONTAL` with a 36 mm sensor width.
  - The runner has a single camera (made in `gk_ep.py`), so one setting covers every shot.
- **Framing re-check:** all 6 worked shots were rebuilt and re-stripped.
  - The horizontal field of view is the same as before, so each frame is exactly the old centre band: the same composition, with no new cuts at the top or bottom.
  - The edge cuts already listed are unchanged.
  - Checks: `ep5_temp1224/gate_out_804.jpg` and `drill_804.jpg`.

## Round 3 (Nightshade: gate_out and dinner only, to 10:40 PM)
All changes are in `ep5_body.py` and marked `temp-ep5 1224 r3`.

### What changed
**gate_out**
- **Crates:** the kids start at y -0.8 to -1.15, past the low crate row. The opening camera starts at (-4.4,-2.6,1.6) with a 26 mm lens, so the crates are behind it and the feet are clear.
- **Kids' walks:** the old `group_go` call strung the kids out along y (Jack 3 m from the final camera). It is replaced by a separate walk for each kid on its own timing, to a loose diagonal group spread across the hold-2 eye-line.
- **Hold 2:** lens 21 -> 26, aimed at (0.9,8.0,1.0).
- **Line cross:** the final camera now stays on the x<0 side, the same side as the opening and hold 2. It pushes from (-2.1,1.5,1.05) to (-1.5,2.4,1.0), aimed at (0.15,7.4,0.55), lens 30->32.
  - **Hand-off frame for ep6 changed again.** The kids' end positions are the same as round 2 (x -1.65 / -0.25 / 1.15) and so is Sprocket's (2.5,7.75), but the camera is new. Each kid turns to face the camera, one after another, at 19.6, 20.3 and 21.2 s.
- **Line-up hold:** the kids step up to the line late (17.3-20.1 s instead of 15-18.6 s). Staggered hops follow, then a staggered lean toward the light at 22.6-23.2 s, so the static line-up is about 1 s instead of about 6 s.
- **Contacts:** the minimum centre distance between any two characters over the shot is 0.99 m (Jack and Emma at 6.5 s, mid-walk).

**dinner**
- **One line of action:** kids on the south half, family on the north half. Every camera stays east of that axis (x > 2.4), so the family reads screen-right and the kids screen-left.
  - The opening and closing are wides from the east.
  - Mama and Dot get singles from the south-east, over the kids' shoulders.
  - Jack and Emma get singles from the north-east, over Pops' shoulder.
  - Pops' line plays on a slow push back on the wide.
- **Touching kids:** the seating ring goes from 1.15 m to 1.3 m, so neighbours are 1.3 m apart and no longer touch (minimum centre distance over the shot: 1.30 m).
- **Hot wall and lamp:**
  - the corner lamp's point light 150 -> 25, the room light 150 -> 80, and the lamp glow 5 -> 0.7;
  - the old shotlight 0.2 m from the back wall is replaced by a key from the camera side (110 W) and a low warm rim from the west (70 W).

Check strips: `ep5_temp1224/gate_out_r3.jpg` and `dinner_r3.jpg`. These are the exact versions the critic scored (commit 7ce32b1).

### Fresh critic pass (one blind subagent per shot; strips and standard only)
I wrote the six 0-2 checks fresh for this pass, and this critic was much harsher than the earlier ones. So **the scores are not comparable to the round-2 numbers** (gate_out 6, dinner 4).

| shot | score | motion | contacts | no unison | camera continuity | composition | lighting |
|---|---|---|---|---|---|---|---|
| gate_out | **3** | 0 | 0 | 1 | 1 | 0 | 0 |
| dinner | **3** | 0 | 1 | 1 | 0 | 0 | 1 |

**Neither shot passes.** What the critic still sees:
- **gate_out:**
  - The open doorway is blown to flat white.
  - Characters overlap in depth from the side angles: they read as touching even though the centres are at least 0.99 m apart.
  - Frozen holds remain at 1 frame per second, and the final four still read as a static row.
  - The cut into hold 2 reads as a jump in scale.
  - The CLOCK OUT sign and the wall-board text are cut by the frame edge.
  - The lighting is flat and frontal.
- **dinner:**
  - The critic reads the over-the-shoulder reverse (from the north-east) as crossing the line, because Emma moves from screen-left to screen-right. By my layout every camera is on one side of the kids-family axis, but Emma sits close to that axis, so she flips.
  - Singles cut faces at the frame edges, and the foreground heads are large and cropped.
  - Holds still read as frozen.
  - The lamp is still a white blob.
  - Warm-on-warm colours give weak separation from the background.

### Open (honest)
- **Frozen holds:** still the biggest fault in every shot. The fix is bigger acting poses in `gk_anim`, which is shared code (note to Nightshade).
- **Hot practicals:** the gate door glow (2.2 at its peak) and the dinner lamp emission need to drop further. The door also needs a falloff card or a cooler fill.
- **Dinner layout:** for a clean 180 degrees, seat the kids and the family as two facing rows (or move Emma and Mama off the axis), then cut the singles tighter so no faces sit on the edge.
- **gate_out:**
  - one more clean angle that holds all four with real gaps between them;
  - a matching cut into hold 2 instead of the scale jump;
  - lens or framing changes to keep the signage inside the frame.
- **No re-check:** this was the one pass allowed, so the faults above are unscored and unfixed.

## Round 4 (Nightshade: floor fix, feet-under-floor count, dinner in two facing rows; until 11 PM)
### Floor fix taken
- `gk_sets2.py` and `trailer/floorcheck.py` come from `origin/trailer-joined`, exactly as Nightshade named them (commit 038efef). The town ground surfaces now sit under z=0, and a day-of-the-week board stands behind the fountain.
- `trailer/floorcheck.py` only reads the "Trailer" scene. I ran an episode-5 copy instead: `ep5_temp1224/floorcheck_ep5.py`, which takes the scene of the given .blend and a list of shots, and adds a breakdown by hit object. The shared file is not edited.

### Feet under the floor: my six shots (one sample every 6 frames, visible feet only, more than 1 cm under the ground found by a downward ray)
| shot | samples | before (floor fix only) | after r4 fixes | what was left / what it was |
|---|---|---|---|---|
| coinz_offer | 356 | 30 (worst -0.020) | **1** | shallow: idle-lean roll |
| shop | 806 | 211 (worst -0.203) | **0** | Coinz's feet were 0.19 m inside his step box |
| buy | 180 | 27 (worst -1.50) | **10** | 7 are false hits (the ray hits a flying item above a kid); 3 shallow |
| drill | 690 | 65 (worst -1.27) | **9** | deep hits: kids clip a curb stone and the fountain rim, plus 2 hits on Cube.927. **Still open** |
| dinner | 746 | 182 (worst -0.555) | **11** | shallow: Mama's and Emma's acting tilts dip a foot about 1 cm |
| gate_out | 768 | 59 (worst -0.019) | **9** | shallow: Emma's lean and hop |
| **total** | about 3550 | **574** | **about 40**, of which about 7 are false hits | |

The dinner "after" number comes from a dinner-only build (2860 samples, because it runs to the end of the timeline). The 11 are all inside the dinner shot.

Fixes (all in `ep5_body.py`):
- **Coinz's step box:** top 0.69 -> 0.5, to match the z=0.5 he stands at.
- **`alive()` side lean:** roll 0.045-0.085 -> 0.02-0.035 rad. A 0.085 rad roll on a 0.25 m half-stance drops one foot about 2 cm under the floor, which is where most of the shallow hits came from.
- **Dinner rug:** Jack and William, who sit on the 3 cm rug, are lifted by 3 cm.

### Dinner: two facing rows
- Family on the north side facing south: Mama (1.25,4.7), Dot (2.4,4.7), Pops (3.55,4.7).
- Kids on the south side facing north: Emma (1.25,2.1), Jack (2.4,2.1), William (3.55,2.1). Neighbours are 1.15 m apart.
- Every camera stays east of the table:
  - the master runs straight down the middle from the east;
  - the family singles are shot from the south-east, the kid singles from the north-east;
  - the scene ends with a slow push back on the master.
- In every setup the family is screen-right looking left and the kids are screen-left looking right. Nobody sits on the axis any more, so nobody changes screen sides.
- Mama's single moved so Pops is no longer half cut at the right edge; a thin edge of him may remain.
- Check strip: `ep5_temp1224/dinner_r4_rows.jpg`. No critic pass this round; Nightshade did not ask for one.

### Still open after round 4
- **drill:** kids clip the curb stones and the fountain rim (the deep hits above).
- **Floor-check limit:** the check has no exclusion for flying props, which causes the buy false hits.
- **Acting tilts:** the explicit tilts written into the shots still dip a foot about 1 cm. A proper fix needs a ground-locked tilt pivot in `gk_anim`, which is shared code (note to Nightshade).
- **Faults from round 3:** frozen holds, the hot gate door, flat lighting.
