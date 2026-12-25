# Episode 8: temporary worker run, Thu 24 Dec (WIP)

Branch `temp-ep8`, base `gimkit-movie` @ c330c40. Built with bpy 4.5 (`gk_ep.py 8 ... --only lava_climb,lava_slip,lava_top`).
Check strips are in `reports/ep8_temp1224/`. Each tile is one frame and tiles are 0.5 s apart.

## What I picked and why
`ep8_body.py` is still the v2 cut. It runs Tag Zone, Flag Field, Lava Climb and Snow Scrap, and none of those is a real Gimkit mode,
which is the director's fault 3. The v3 script (`script_v3/voice_script_ep8.md`) replaces the whole episode with one real mode,
Don't Look Down. Rebuilding all 9 minutes to v3 was not possible tonight, so I restaged the three shots that already play as a solo
climb as the real mode:

| shot | time in ep | before | after |
|---|---|---|---|
| `lava_climb` (26 s) | 5:34 | 3D platforms floating in a sine pattern over a lava square, with the other three mode maps 30 m away in the same set (fault 5) | Side-on Don't Look Down climb, summit 1 "Emberwall Ascent" (medieval). Ledges are bracketed into a castle wall, he jumps ledge to ledge, uses one double jump, and an energy number over his head goes down one per jump (two for the double jump). A height-meter rail is on the left. |
| `lava_slip` (20 s) | 6:00 | A hop, then he sinks into a platform | A short jump: he hits the lip, clings, scrabbles, drops, and Dagon dives under him and lifts him onto the ledge. Then the talk, and he turns to Dagon for "Thanks, buddy". |
| `lava_top` (18 s) | 6:20 | Three hops and a static wide | Two jumps and a double jump onto the summit landing, where the checkpoint arch lights. Half a second of triumph, then he turns, leans over and looks back down the drop, and turns front for "to do it alone". Dagon rests on the ledge below, unseen by him. The closing wide pulls back. |

The new set is far away at (600, 0, 0), so no other set can appear in these shots. The ember pit under the climb is the Virus's
addition: v3 says every cruelty is the film's own invention, never a real feature.

## Files
- **New:** `movie/ep8_dld.py`, the Emberwall Ascent set. It contains the coursed block wall, the ledges on iron brackets with
  plank tops, torches with point lights, banners, foreground chains, the summit arch, the ember pit, a rim light per ledge, the
  height meter, ember sparks and fog voxels.
- **Changed:** `movie/ep8_body.py` (episode 8 only):
  - `SET_LIST` gains `("DLD", dld.emberwall, (600, 0, 0))`.
  - Shots 17-19 are rewritten.
  - New helpers:
    - `djump`: ballistic arc with the rig's crouch and landing squash; `dbl=True` gives a double jump.
    - `dlock`: samples the climb densely so the floor-level collision pass doesn't bend jumps around ledges.
    - `energy_tag`: the per-player energy number.
    - `dlife`: embers, fog and the pit rising.
    - `dfocus`: depth of field keyed on close shots only, and off outside the shot.
    - `dease` and `dscene`: the cameras are used exactly as written, eased within each hold.
- **No shared code was edited.** No hook line is needed, because the runner already reads `ep8_body.py`.

## Critic score (one critic subagent that saw only the strips and the standard)
| shot | pass 1 | pass 2 (re-check) |
|---|---|---|
| lava_climb | 4/10 | **7/10**: staging 1, composition 1, camera 2, lighting 1, acting 1, contacts 2, variety 1 |
| lava_slip | 4/10 | **6/10**: 1, 1, 1, 1, 1, 1, 1 |
| lava_top | 4/10 | **7/10**: 1, 2, 2, 1, 1, 2, 1 |

**No shot passes yet** (pass is 8/10 with every check at 2).

After the re-check I made these changes. They have **not been critic-checked** (`*_pass3_unchecked.jpg`):
- A cool rim light behind every ledge, and a warm lava bounce onto the summit edge.
- Dagon brought down into the 2.39:1 centre band in the climb.
- Jack faces Dagon for the thank-you.
- The look-down is acted: a lean and sway, his face now toward the camera, and a turn to the front through an in-between angle.

## Follow-up from Nightshade (21:15-21:35), done
- **Dagon flap cycle** (`dflap` in ep8_body.py): wing bones Wing_L/R1-3 rotated about the body's forward axis per frame on top of the
  rig keys, outer bones lagging (follow-through), faster downstroke; only while flying.
- **Idle layer** (`alive`): weight-shift tilts and eye-led glances every ~1 s on dialogue holds, seeded per actor (no unison).
- **Per-shot set isolation** (`isolate_sets`, called at the end of ep8_body.py): every set's objects get keyed hide_render /
  hide_viewport per shot; on the shared MODES set only the mode map the shot is on (x centre 0/30/60/90, +-15 m) renders.
  Checked on tag_run (`tag_run_isolated.jpg`): no other map in frame. Applies to every ep8 shot built with cscene/dscene.
- **Frame 1920x804, sensor fit horizontal** (set in ep8_body.py's pre-section).

## Final critic pass (fresh critic, true 2.39:1 frames)
| shot | score | checks (staging, comp, camera, light, acting, contacts, variety) |
|---|---|---|
| lava_climb | 6/10 | 1 1 2 1 1 1 2 |
| lava_slip | 5/10 | 1 1 1 2 1 0 2 |
| lava_top | 6/10 | 1 1 2 1 1 2 2 |
Lower than pass 2 (7/6/7): a new critic and the real 2.39 crop, which is harsher on headroom. **Nothing passes.** Faults it named, all open:
- climb: dragon cut by the top-left edge in the medium (4,1)-(5,7); 8 s same framing; pink fog voxels across his head line; no rim
  separation from the wall; frozen first 3.5 s; "Go away" gets little body reaction; the last jump reads weakly in the high angle.
- slip: the cut at 3.1 s crops him at the top; back of his head in the 6.6-12.4 two-shot; cuts at the drop are unmotivated (hold one
  eased side-on take through the catch); static thank-you; **contacts 0**: body passes into the plank during the cling and Dagon
  sinks into him during the lift (offset Jack 0.15 further out and put Dagon's back under his feet, not his head).
- top: the look-down doesn't read (needs an over-the-shoulder high shot down the drop); frame edge cuts his body and an arch post
  splits the medium; the "alone" line is ~5 s near-static; the dragon below is too dark to register (torch pool on its ledge).

## Faults still open (earlier list)
1. **Dagon variety.** The dragon holds one glide pose while flying, because the `pet2` rig has no flap cycle. This needs the
   rig, not ep8 code (a note for the Animation team).
2. **Frozen-ish dialogue holds**, 3-4 s each: lava_slip 6.6-12.4 and lava_climb's first 3.5 s. They have head turns and tilts now,
   but they read as still at strip rate.
3. **lava_slip contacts.** There is no hand on the lip (gims have no arms, so the cling reads as the body on the edge). The body
   brushes the ledge in one frame (around t = 3.5). The closing wide is small.
4. **Lighting.** The wall is still fairly flat. The rim lights are unverified.
5. **2.39:1.** The runner renders 16:9. The critic judged the centre band, and the shared runner has no letterbox (a note for Nightshade).
6. **Dialogue.** The recorded lines still say "Lava Climb" ("Rising lava", "Lava Climb, clear"). The audio is fixed, so the words
   don't name the real mode. The real mode is shown, not said.
7. **The rest of ep 8 is untouched.** It is still v2: Tag Zone, Flag Field and Snow Scrap are invented modes, and the four modes
   share one `MODES` set 30 m apart, so they can see each other. The full v3 Don't Look Down rebuild of the episode is still to do.
8. **No stills every 5 s across the whole episode.** The full build of all 26 shots takes about 90 minutes here (roughly 3-4
   minutes per shot) and was stopped by the 30-minute background limit at shot 14. The three shots above were built and checked
   with `--only`.

## Round 2 for Nightshade (21:40-22:10)
Asked: slip contacts, recut slip at 3.1 s with a front two-shot, an over-the-shoulder look-down in top, rim light if time.
Done:
- **Slip contacts, checked numerically per frame** (bounding boxes of Jack's meshes against the ledge slabs and Dagon's meshes, every 2nd
  frame; `movie/ep8_check_clear.py`). Jack clings at x = X6-1.34 (outside the plank), slides off toward camera
  (y -1.45) before dropping so he never passes through the ledge below, and Dagon stays 0.85-1.1 m under him through the
  catch and lift and slides out sideways before Jack steps onto the ledge. The check now reports 0 slab overlaps and 2 frames of 5-6 cm
  bounding-box contact with Dagon. Bounding boxes are looser than the meshes, so this is probably wing tips beside him.
- **Slip recut:** a side-on medium for the jump and cling (0-3.1 s), a cut to a wider eased take holding the drop, catch and lift (3.13-6.6 s),
  and a front two-shot (6.63-12.4 s) where his face is seen.
- **Top:** an over-the-shoulder high shot over his head down the ledges, with Dagon resting on the ledge below (7.33-10.4 s), then the front medium.
  The ember pit was extended so the high angle shows no void edge.
- **Rim lights** per ledge doubled (420 -> 900 W). A warm light pool was added on Dagon's ledge.
Strips: `*_round2.jpg`.

**Fresh critic, round 2: climb 6/10, slip 5/10, top 6/10. Nothing passes.** Remaining faults it names:
- climb: the gim is under 5% of frame in the side-on tracking (frame tighter); the dragon is cut by the top-left edge in the medium; the high-angle
  plank tops are blown out; no fog where the voice comes from; "Go away" needs an anticipation lean and a head snap.
- slip: the slip toward camera doesn't read (needs a visible scrabble and a tilt back); the move into the drop reads as a whip-pan
  (use one eased tilt); the two-shot is flat; about 8 s near-static (needs weight shifts, and Dagon should land or nuzzle on the thanks); the
  lift doesn't read as carrying (put him visibly on Dagon's back with a squash on contact).
- top: the OTS is half flat orange pit, with his head a sliver and Dagon a speck (reframe: shoulder bottom-right third, ledges and dragon in the
  rest); "To do it alone" plays in the extreme wide (hold or push in on the medium); the pit has no texture or haze; no reaction beat
  (recoil) on the look-down.

## Round 3 for Nightshade (22:18-22:35): the slip lift reads as carrying
- Jack now **rides on Dagon's back** from the catch to the ledge. Measured per frame on the evaluated meshes (`movie/ep8_check_ride.py`):
  the top of Dagon under him is 0.80 m above its root in the fly pose, so he rides 0.92 m above it. The gap during the ride is +2 to +4 cm, with
  a -3 cm squash on the landing contact (3.9-4.0 s) and no penetration elsewhere. The slab check (`ep8_check_clear.py`) shows no overlap.
- Beats: the fall ends on contact with a landing squash (a short hop ends exactly at the catch). Dagon **dips 0.3 m under the weight**
  (3.85-4.15 s), then **flaps up** with a faster, stronger wingbeat (5.6 Hz while carrying, against 3.8 Hz otherwise). Jack **hugs down** onto its back
  (a forward tilt that rocks with the beats). It carries him over the ledge, Jack **hops off** onto the planks with a squash, and Dagon is pushed
  down by the jump, then pops up and away.
- **Hands grip:** gims have no arms by design, so the grip is played as the hug-down tilt. There are no hands to place.
- The 3.13-6.6 s take was widened (22-24 mm) and follows the lift, so both stay in frame (`lava_slip_lift_detail.jpg`, every 0.25 s).
- **No new critic pass** was asked for this round. The scores still stand at the round-2 result: climb 6, slip 5, top 6.
