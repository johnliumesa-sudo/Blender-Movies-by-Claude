# Episode 4 — temp run, Thu 24 Dec (branch temp-ep4) — WIP

Base: gimkit-movie @ c330c40. Only file edited: `3d/gimkit_movie/movie/ep4_body.py`. It belongs to episode 4 alone,
so no new hook is needed: `gk_ep.py 4 <out.blend>` picks it up as before. No shared runner or shared module was edited.

## Method
Built ep 4 in full and rendered a still every 5 s (108 stills). Picked the weakest shots, fixed them, checked with
`--only` rebuilds and frame strips, ran one critic pass, fixed what clearly failed, and did a visual re-check.

## Shots fixed (the weakest in the episode)
1. **Legend diorama (legend_island, legend_players): the set's edges showed in frame.** The paper diorama was one back wall on a floor,
   so the wall edge, the floor edge and the empty void were in shot. Added side wings, a top valance and a floor apron
   with paper stars (ep4 code, built on the LEGEND root). These were also fixed:
   - The founders rose up through the island and poked out under it. They now lie flat and swing up like a pop-up page,
     with anticipation, overshoot and settle, staggered, then keep a small paper flutter so they never freeze.
   - Their eyes were not parented, so they stayed behind when a founder moved. They are now parented.
   - The sticks under the island are hidden.
   - The players-arrive beat now shows 8 paper players sliding in from the page edges, one at a time.
   - The founders' bobs were in near-unison. Each now has its own rhythm, height and rock.
   - The wide's dolly is stronger, and the close-up is wider so the end founders are no longer cut.
2. **Night town lit like day (every TOWN night shot).** `town_base(night=True)` set the town lights to 220, three times the day value,
   so the night streets read as daylight. Night is now 45: dark streets, warm window and lamp practicals, cool moon.
3. **cant_sleep: bad auto-coverage.** One hold was inside a house (a black frame), the close-ups cropped Jack's face,
   and the auto director aimed the "did that lamp blink" POV at a shopfront. The shot now uses hand-laid holds, all on
   the south side of the action line:
   - a tracking wide;
   - a front three-quarter two-shot;
   - an over-the-shoulder shot down the street to the edge lamp;
   - a closing two-shot.
   Acting added: Jack flinches at the blink, turns to Dot, glances back east; Dot hops and looks around.
4. **patrol: the camera pointed at the road and cut Ping out of frame.** The shot is now a front three-quarter lead-dolly on Ping,
   then an over-the-shoulder on Ping toward the blinking edge lamp. Acting added: he checks each lamp as he passes,
   flinches at the blink, then points at it. His path was moved off the kerb.
5. **town_wakes: cropped, unison crowd; ZIP had a line but was not in the shot.**
   - Every townsgim now wakes in its own time and way: a hop, then shaking, backing off, looking around or turning.
   - Officer Ping (who says the "stay behind the lamp line" line) and Postgim Zip are now in the shot.
   - New cameras: a wide on the crowd with Ping in the right third, then a medium on Zip, who acts instead of turning away.
6. **Fog bank: a wall of big grey cubes hanging in the sky.** It is now a low ground fog (cubes lowered and shrunk in ep4 code; `gk_fx` is untouched).

## Critic (one pass, a subagent that saw only frame strips and the standard)
Before the post-critic fixes, on 6 shots: legend_island 3, legend_players 3, cant_sleep 3, patrol 4, town_wakes 3,
fog_creeps 2. **Overall 3/10. FAIL.** No shot reached 8 or scored 2 on every check.

Fixed after the critic:
- cant_sleep axis flip (the lamp POV was across the line);
- Ping seen only from behind;
- Ping's last over-the-shoulder hiding him in the corner;
- frozen founders in the close-up;
- the static wide at the top of legend_island;
- the dead crowd;
- Zip frozen;
- Ping clipping the kerb.

**Re-check (the one allowed, same critic standard, final build): legend_island 5, legend_players 5, cant_sleep 5, patrol 6,
town_wakes 4, fog_creeps 4. Overall 4.8/10, up from 3/10. Still FAIL: no shot reaches 8.**

Faults the re-check still names (open):
- **legend_island.** The push-in from the wide to the close-up reads as a snap. The five founders stand in an even row at one height.
- **legend_players.** The paper players are too small to read. The founders slide and bunch on the rim. The island top pops to green.
- **cant_sleep.** Dot changes screen side between the opening wide and the closing two-shot: the line is crossed in the first hold.
  The blinking lamp is not readable in the over-the-shoulder shot. The last two-shot is still a hold.
- **patrol.** The navy Ping has no rim light against the night. One frame looks airborne (the hop, with an offset shadow).
  The end shot cuts his body at the bottom edge.
- **town_wakes.** The crowd still reads as a uniform queue in the wide: the hops are too small to see at that distance.
  Ping is small in the wide. Zip's close-up is still mostly a hold.
- **fog_creeps (not one of my picks).** Cubes still intersect the gim. The camera swings without motivation. The fog is not volumetric.

## Faults still open (honest list)
- **The episode is still the v2 story.** script_v3 (storybook legend, Quill, Ping as the lamplighter going grey,
  Jack not confessing, no dawn) is NOT built. `truth` and `dawn_meeting` are still in the episode, although v3 removes them.
  Rebuilding ep4 to v3 is the real job for this episode; it is too big for this run.
- **The fog is still solid cubes, not volumetric static.** This needs a shared `gk_fx` change: note for Nightshade.
- Unidentified dark ellipses (sky props of the TOWN set) show in some night skies. This is a shared set (`gk_sets2.town`).
- The sky reads differently between angles (plain navy toward the shops, clouds toward the edge).
- The legend island shows a dark crack or pit on its top in later legend shots. Not investigated.
- Gim acting is still small at medium distance. Seated and standing reactions need bigger poses in shared `gk_anim`.
- Other shots not touched (fountain, legend_storm/lock/after, warning, cocoa, bunks, alarm, the_line, doc, cog, drag_back,
  mayor_panic, truth, dawn_meeting) still have the faults seen in the 5-s stills:
  - foreground heads blocking frames (alarm, mayor_panic, truth);
  - the dawn_meeting overhead crowd in grid rows;
  - legend_storm's paper storm reads as confetti.
- The output is still 16:9. 2.39:1 framing is a render-settings decision for the shared runner.
- One commit message on this branch (fa7c851) carries a session link from the commit-attribution template. It was not
  force-pushed away (force-push is not allowed); it can be squashed at merge if needed.

## Check images
`3d/gimkit_movie/reports/ep4_temp1224/`: small low-sample frame strips of the fixed shots, from the final build.

## Second round (Nightshade's notes, 9:25-10:40 PM)
- **Format:** ep4 now renders at **1920x804 (2.39:1), sensor fit horizontal**. This is set at the top of the shots section of
  ep4_body.py. Framing was re-checked on the fixed shots, and patrol's end over-the-shoulder was re-laid so Ping is whole in the wider frame.
- **Lamp blink:**
  - The edge lamp is brighter (9-14 instead of 6).
  - The stutter is slower and longer: off, on, off, on, then a long out and back (cant_sleep 12.0-17.6 s, patrol 14.0-17.6 s).
- **Ping rim light:** a cool point light rides above and behind Ping. It is keyed on only in patrol and town_wakes (helper `rim()` in ep4_body).
- **Legend push-in:** legend_island is now one eased move from the wide into the close (no cut, no snap), then a slow drift.
- **Dot's line cross in cant_sleep:**
  - Dot now ends east of Jack, so Dot stays screen-right in every angle.
  - All four holds sit on the south side of the action line.
  - Jack turns to Dot rather than away from him.
- **Fog:** an ep4-only soft look (`_soft_fog()`). The fog cubes get Subdivision (round puffs), smooth shading and one new material:
  grey with noise × edge-falloff alpha (max 0.55), so the puffs are see-through and fade at the edges. `gk_fx` is untouched.
- **Crowd hops:** town_wakes hops are now 0.38-0.6 high, plus a second jump for a quarter of the crowd.
- **dawn_meeting:**
  - The grid rows are broken into loose clusters, every gim facing the Mayor with jitter.
  - Each gim has 2-3 of its own looks, hops and turns.
  - The closing top-down overhead is replaced by a low crane-up from the west end of the street, over the west crowd toward the Mayor.
    (A first try sat inside a house roof; the second passed through a lamp globe. Both were fixed and checked.)
- **Not done:** the foreground-head blocks in alarm, mayor_panic and truth. They come from the automatic `cover()` views and need per-shot plans.

Second-round status: final full build checked with strips in `ep4_temp1224/`; `patrol_blink.jpg` has every 4th frame of the stutter.
The critic was not re-run: the one allowed re-check was already used. My own read:
- the push-in, Dot's screen side, the fog softness and the Ping framing are fixed;
- the dawn crowd is looser;
- the lamp stutter is visible but small in a wide frame;
- the crowd hops are still modest in the wide;
- the foreground blocks in the auto-covered shots remain.
**Still WIP, still below 8/10.**

## Third round (10:18-10:50 PM): floor check and foreground heads
**Floor check.** The floor fix from `trailer-joined` (`gk_sets2.py` + `trailer/floorcheck.py`) was used **locally only, not committed
here**, because the run rules keep shared-code edits off this branch. Merge it from `trailer-joined`.
`floorcheck.py` was adapted in scratch to the Ep4 scene. It samples every 6th frame; "under" means more than 1 cm below the surface under the foot.

| shot | samples | under | worst | what it hit |
|---|---|---|---|---|
| fountain | 2101 | 416 | -0.43 m | fountain cylinders (Cyl.002/003), kids by the fountain. Not fixed |
| walk_home | 651 | 30 | -0.43 m | started inside the fountain. **Fixed**: start positions moved out. Now only kerb hits (-0.11 m) |
| cant_sleep | 198 | 0 | - | |
| patrol | 151 | 0 | - | |
| grey | 162 | 0 | - | |
| alarm | 594 | 100 | -0.55 m | Mama and Pops in the hedge. **Fixed**: they stand on the road. Now 31 of 949, worst -0.11 (Dot on the kerb) |
| town_wakes | 1297 | 66 | -0.11 m | kerb stones. Not fixed |
| mayor_panic | 490 | 0 | - | |
| truth | 276 | 0 | - | |
| dawn_meeting | 2376 | 369 | -0.38 m | MayorPip on the fountain rim (-0.03 m, 187 samples); crowd in bushes and on kerbs. Not fixed |
| **total** (first measure) | 8296 | **981** | | |

**Foreground heads.** alarm, mayor_panic and truth now hold their cameras above head height (cover `wh=1.9`, `ch=1.45`), so the
frame looks over the foreground heads. Strips: `alarm.jpg`, `mayor_panic.jpg`, `truth.jpg`. Better, but not clean:
- mayor_panic still has the Mayor or Ping as a soft foreground shape in two holds;
- alarm shows backs of heads (everyone faces the fog).

Per-shot plans would be the real fix.
Note for Nightshade: the new `day_counter` in gk_sets2 defaults to MONDAY / WORK DAY. Ep4 needs `set_day(TW, "FRIDAY", work=False)` once the counter is merged.
