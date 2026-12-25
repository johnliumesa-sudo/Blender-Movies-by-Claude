# Episode 5: temp run, Thu 24 Dec (8-11 PM MST). WIP, does not pass

Branch `temp-ep5`, based on `gimkit-movie` at c330c40. The only code file changed is `movie/ep5_body.py`. It belongs to episode 5 and the runner already reads it, so `gk_ep.py` needs **no hook line**.
Check images are in `reports/ep5_temp1224/`. The `before_stills_*` files are the 5-second stills of the old build (parts ac, ad, af). The `*_after` files are the strips the re-check critic scored. `buy_final_unscored.jpg` shows the last small fixes, which were not scored.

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
