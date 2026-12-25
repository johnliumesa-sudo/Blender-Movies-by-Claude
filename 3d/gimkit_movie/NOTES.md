# Gimkit: The Movie — notes (Nightshade Entertainment, Dec 2026 outline)

## STANDING DIRECTION FROM THE DIRECTOR (2026-12-23) — read before any work
- **Verdict: the animation so far is extremely sloppy.** That is the top problem to fix.
- **The movie must be cinematic-style animation**, in every shot: staging, camera, lens, lighting, depth, and
  character acting with weight, anticipation, follow-through and clean contacts.
- **Delegate.** The division manager hands production work to the task teams (references/teams.md) and reviews
  it; it does not do all the work itself.

### Cinematic checks (the critic scores each 0-2; a shot cannot pass 8/10 unless every check scores 2)
1. Staging: one clear subject, readable silhouette, nothing important cut by the frame edge or hidden.
2. Composition: 2.39:1, rule of thirds or deliberate centre, foreground/mid/background depth layers.
3. Lens and camera: focal length chosen for the shot (wide 18-28 mm establishing, 50-85 mm close-ups), depth of
   field on close-ups, motivated camera moves with ease-in and ease-out, no axis jumps.
4. Lighting: a key, fill and rim or practicals that shape the subject; mood fits the beat; no flat or blown frames.
5. Acting: weight shifts, anticipation before actions, follow-through and overlap after them, no frozen holds.
6. Contacts: feet planted (no sliding), hands touch what they hold, no interpenetration with props, desks or others.
7. Variety: nobody in a crowd moves in unison; each has their own timing and action.

## STANDING RULES FROM THE CLIENT (24 Dec 2026, word for word)
"All gims are allways too low, feet go through floor, hand anims are twisted, all anims are unrealistic, the science gimkit game isnt based on a real game like the rebuirements"

### Required checks before any critic pass
1. Floor test (measured, not by eye): for every character on sampled frames (every 6 frames, plus landings and squash), the lowest foot point must not be under the floor surface directly below it (tolerance 1 cm), and planted feet must touch it. Report the failure count before and after. Script: trailer/floorcheck.py.
2. Hand test: look at every human hand and wrist close up (not in small strips). No twisted wrist or forearm roll, no wrong bone axes, no mirrored left/right values.
3. Real games only: every game on screen must be a real Gimkit mode confirmed in allnighter/GAMES.md. No invented modes.

## Structure
9 episodes x 2 chapters (~4.5 min each, ~81 min total). Gimtopia = half backstage (props, maps),
half hometown (after players leave: clock-out, shopping, diners, pets). Some weekdays = day off.
Ep1 Ordinary Kids (School Day / The Lab) · Ep2 Backstage (Landing / Clock-Out) · Ep3 Hometown
(After Hours / Day Off) · Ep4 The Old Story (Legends / First Fog) · Ep5 The Way Home (Council /
Gearing Up) · Ep6 Pets & Brains (Companions / Trivia Gate) · Ep7 Slime King (Swamp Map / King's
Bridge) · Ep8 Gauntlet (Modes pt1 / pt2) · Ep9 The Core (Golem / Reboot).
Rights: non-commercial hobby fan film (user, Dec 2026). Build from the user's own reference designs; no official logos/art copied. Open: start with Ep1?

## References (refs/)
- refs/zip/<group>/*.jpg — 33 user-supplied images (kids, human_world, pets, gims_home, gims_work,
  villains_and_bosses, sets_and_ui)
- refs/gif/gim_walk.gif — gim walk cycle (source: gifdb.com green gimkit walking), 666x500,
  46 frames @30fps, 1.53 s loop; refs/gif/gim_walk_still.png

## Analysis
TWO STYLES — keep them distinct on purpose:
- Low-poly faceted, flat-shaded (visible triangles, soft studio light): all humans, pets, Slime King,
  Golem, Virus. Build: smooth base -> Decimate (collapse ~0.15-0.3) -> flat shading; muted colours.
- Smooth glossy vinyl-toy (clay/soft plastic, subtle SSS look): all gims incl. Glitch/fogged.

GIMS (from the gims_home / gims_work / walk gif):
- Body: wide flattened ellipsoid (~1.3 w : 1 h : 1 d), no arms, no mouth (except accessory mustache).
- Eyes: two tall glossy black ovals, spaced ~1/3 of width, slightly above centre. Worker gims add angled
  "game face" brows (= work mode; drop the brows when clocking out — a story beat).
- Legs: two short stubby legs; in the 2D gif they're paddle/leaf-shaped feet tucked under the body.
- Walk (gif): body bobs and rocks side to side, feet splay outward and alternate in quick shuffles,
  slight squash on each contact; no arm swing. Cartoon outline in 2D only — 3D version has no outline.
- Identity = colour + one accessory: Chef Byte mint/toque+gingham scarf; Dot mint/backwards cap+star;
  Mama coral/striped headband+medal; Mayor Pip cream/top hat+bow tie; Nana Gloop lilac/bun+round
  glasses+knit scarf; Pops orange/flat cap+mustache+striped apron; Sprocket teal/orange cap+tool belt;
  Captain Flag sky-blue/headband+flag cape; Quizmaster Q white/star glasses+headset+purple collar+bow;
  Coinz yellow/green visor+dark apron with coin; townsgims plain cyan/pink/yellow; workers blue/green/
  orange with striped sweatbands + angry brows.
- Villain gims: Fogged = flat grey, purple eyes, floating purple voxel bits. Glitch = black, cyan eyes,
  cyan/magenta pixel-crack shards (animate flicker/offset).

HUMANS (T-pose, chibi-ish ~5.5 heads, big heads/eyes, low-poly):
Jack blue zip hoodie, jeans, brown messy hair · William black hair, round glasses, navy polo, khakis,
watch · Emma brown ponytail, red varsity jacket, dark jeans, red sneakers · Lily pigtails, yellow tee,
denim overalls · Mrs Benson light-blue scrubs, stethoscope · Ms Ortiz bun, glasses, lab coat, teal top ·
Tyler spiky hair, navy #11 jersey, cargo shorts. T-pose = ready for rigging (kit human rig fits).

PETS (low-poly): Dagon orange-red baby dragon, cream belly, small wings, flame tail tip · Axolotl pink,
cyan-tipped gills, chunky · Finx orange lynx/fox, white chest, ear tufts, collar with tag.

BOSSES: Slime King purple faceted slime, green ooze skirt, gold crown, green eyes, smile ·
Golem dark grey stone blocks, glowing cyan core + eyes, humanoid · Virus purple-black smoke/voxel
vortex, red eyes, no body (particles/volumetric + cubes).

SETS/UI:
- Gimtopia town: floating grass island, pastel shopfronts, plaza+fountain, bunting, round trees, clouds.
- Game-mode arena: floating rock islands + castle bridges over purple fog/lightning chasm, crystal
  pickups, coloured pads — use as the "work side"/fog-infected template.
- Lab: classroom lab with periodic table, chalkboard, stools, old monitors; glowing cyan ring portal.
- Energy: yellow lightning bolt + dark pill counter "1,250" (HUD overlay and in-world signs).
- Trivia arena screen: stadium, timer 0:14, ROUND 3/5, 4 coloured answer buttons (red/blue/yellow/green),
  "+150 energy" correct stamp -> render as giant hologram panels in-world.
- Upgrade shop: purple panel, 4 cards (Speed Boots 500, Energy Shield 750, Power Multiplier 1,200,
  Health Potion 300) with BUY buttons -> shop counter + floating item cards.

## Build notes
- Fits the existing kit: humans on chase_scene/ice_kit person rig; gims new simple rig (body + 2 feet,
  like the user's gim .blend at final/gim_sky_climb.blend); pets on bird/quadruped variants.
- Match gim walk timing to the gif before building shots (render side-by-side).

## Continuity plan (episodes stitch into one film)
- One master spec for every episode: 1920x1080, 24 fps, same colour management/look, AAC 48 kHz stereo.
- One shared asset library (gimkit_kit.py): every character, pet, set and material built from one
  module, so a gim looks identical in Ep1 and Ep9. Episodes import it; never copy-and-tweak.
- One master SHOTS table for the whole film (film-seconds), split by episode. Each episode file
  renders its slice; the soundtrack and voice script are built for the whole film, then cut per episode.
- Story-continuous boundaries: each episode ends on a "hand-off" shot whose last pose/camera is
  the next episode's first pose/camera (the state is stored in the table: who is where, holding what,
  time of day, fog level). Chapter breaks are cuts within the same scene time.
- Episode wrappers are separate removable shots: recap (EpN cold open "previously"), title card,
  end credits. Episode build = wrapper + core; movie build = all cores back to back + one title
  and one end credits. No title or credits baked into story shots.
- Music: cues are written across boundaries; each episode's mix fades in/out over 1 s only inside
  the wrapper, so the movie mix is seamless.
- Day/night and fog level are global functions of film time, so lighting never jumps at a seam.
- Final stitch: concat the core segments (same codec settings) -> one movie file; check every seam.

## Render time (measured on this kit: Cycles CPU, 8 samples, 4 cores)
- 720p, 6 fps rendered + smoothed to 24 (current method): ~6 frames/min -> ~9 h per 9-min episode.
- 1080p is 2.25x the pixels: ~20 h per episode on one session; ~5-6 h split over 4 cloud sessions.
- 1080p at true 24 fps (no smoothing, best motion): ~80 h per episode; ~20 h over 4 sessions.
- Whole movie (9 episodes) at 1080p smoothed: ~180 machine-hours (~45 h on 4 sessions).
- Simple low-poly sets/flat materials may render faster; measure on Ep1 and update.

## Episode 1 (built Dec 9 2026) - movie/ep1.py -> out/gimkit_movie_ep1.blend
- One .blend, 12,960 frames (9:00 @ 24 fps, 1080p), 25 shots as timeline markers, audio (music+fx+115 voice lines) packed in the sequencer.
- Build: `python movie/ep1.py out/gimkit_movie_ep1.blend` (~8 min). Audio: gk_audio.py -> gk_voice.py -> gk_mix.py (writes ep1_sched.json; ep1.py lip-syncs to it).
- Modules: gk_assets (models), gk_cast (gims/humans, 39 extras), gk_sets (7 sets), gk_anim (Act/Stage), gk_audio/gk_voice/gk_mix.
- No episode title cards/end credits (movie: end credits only in ep 9). Opening credits only in ep 1.
- HAND-OFF FRAME (ep1 last frame = ep2 first frame): BACK set, JackGim (-0.3,6.4) WilliamGim (0.5,6.4) EmmaGim (-1.1,6.4) facing +y in "peek" behind low crates at y=7.0;
  camera (-0.3, 8.7, 0.42) -> target (-0.3, 6.4, 0.4), lens 45; look "backstage"; crowd of all gims walking +x along y 10.5-13.7.

## Episode 2 plan: ch.3 "Backstage", ch.4 "Gimtopia After Hours" (540 s, no credits)
- Starts on the hand-off frame. Sprocket (late clocking out) finds them; thinks they are new hires; "where's your game face?"
- Clock-out gate -> tram/walk into Gimtopia town at dusk (floating-island town, shops, diner, homes). Energy = money/food.
- Chef Byte's diner; Coinz's shop closing; Dot recognises "the watcher"; the Dottersons (Pops, Mama, Dot) take them in.
- Kids learn: half backstage (work), half hometown; some weekdays are days off. Tomorrow is a day off.
- Ends: bedtime at the Dottersons; far away at the map edge a purple pixel eats a lamp post. Hand-off: Jack at the window, town lights.
- New sets needed: clock-out gate/time-clock wall, town street (reuse bench town), diner interior, Dotterson home interior, map edge.

## Episode 2 (built Dec 9 2026) - movie/ep2.py (= ep1 header + ep2_body.py) -> out/gimkit_movie_ep2.blend
- 15 shots, 540 s, sets BACK/GATE/TOWN/DINER/HOME (gk_sets2.py), 125 voice lines (ep2/audio). No credits.
- HAND-OFF FRAME to ep 3: TOWN set, night, camera (36.4,-1.2,0.9) -> (38.5,0,1.5) lens 40; edge lamp at (38.5,0) dark, purple pixels all on. Kids asleep at the Dottersons' (HOME beds); Jack+Emma at the window.
- Ep 3 plan: ch.5 "Home Side" (morning at the Dottersons, working for breakfast at Chef Byte's), ch.6 "Day Off" (Bolt Festival; Jack loves it).

## Direction changes (Dec 11 2026, user)
- Voices: Coqui XTTS v2, local (movie/gk_voice_xtts.py, env /home/user/xtts_env, pin transformers<5, needs `six` and coqui-tts[codec]). Old Edge voices kept in epN/audio/voicesN_edge.
- Less reflective: no clear coat anywhere, gims rough >= 0.62 (they were glossy "vinyl toy" by my choice).
- More cast: gk_cast.NAMED2 (Glitch, council, town jobs, Fogged1-4), EXTRAS2 (16 towngims), humans Mom/Principal/Janitor/Student9-12.
- Sets: second-pass dressing in movie/gk_dress.py (auto-wrapped onto every set builder).
- Humans: fingers, laces, belt, cuffs, hair strands; kids head 0.29 (chibi).
- Meshy: logged in (691 credits) but API returns 402 "task creation on the free plan is no longer supported" -> nothing generated. User then said: make own assets as complex/high quality as possible.
- Deliverable: the FULL movie as ONE .blend (episode scenes chained on a master timeline), after critique loop. Order: critique -> episodes 3-9 -> one blend.

## Rebuild after director's note (Dec 11 2026, evening): "models suck, anims suck... highest quality, no AI slop"
Priority order from the director: MODELS -> ANIMATION -> STORY -> MATERIALS, then the full movie as ONE .blend.
- New models go in /home/user/gimkit_movie/models/<key>/ (model.py, render_sheet.py, sheets/, README.md):
  human_topo, human_sculpt, human_hybrid (three techniques for Jack; judges pick one), gims, golem, slime_virus, pets.
  Each is built, then critiqued against the reference image by an adversarial art director, then fixed (up to 3 rounds).
- New story goes in /home/user/gimkit_movie/story/ (BIBLE.md, ep1.md ... ep9.md; strict shot-table + dialogue-table format).
- Old movie/gk_assets.py models and ep1/ep2 scripts/voices are superseded once the above land. ep2 XTTS re-voice stopped (66 of 125).
- Next: cast build-out with the winning human technique; new animation system on the new rigs; materials/lighting pass;
  re-stage ep1-9 from story/epN.md; XTTS voices from the new scripts; merge to one .blend (movie/merge_movie.py, untested).

## User review of the merged movie (2026-12-14) — TO FIX LATER, nothing done yet
User watched gimkit_the_movie_FULL.blend and rejected it. Their notes, as given:
1. Animations are sloppy.
2. Sets are sloppy.
3. None of the games match the actual Gimkit games. No references were used for them.
   -> Before rebuilding: ask the user for reference images/videos of each real game mode, and study them.
4. Title sequence is bad, and another set is visible in it.
5. Put the other sets on another layer (separate collection/view layer per set, hidden unless that shot uses it),
   so no set ever shows in another set's shots.
6. Voices are bad.
7. Audio is bad (music/effects/mix).
8. "Countless other issues" and "more" — the list above is not complete; ask the user for specifics
   or do a full critical pass before claiming anything is fixed.
Instruction at the time: do nothing except note this. Do not start fixes until the user asks.
Known issues I had already found (still open): ep7 Slime King stays purple after healing; ep8 shield and
mode portal read as plain balls; ep9 faces hidden by laptop lids 8:12-8:17 and small end credits; ep4 night
streets lit like day; weak framing in every episode (backs of heads, too-tight close-ups, crowded tables).

## Story changes requested by the director (2026-12-15) — written into script_v2/, film NOT rebuilt
Source of truth for the next rebuild: /home/user/gimkit_movie/script_v2/voice_script_epN.md
(made by script_v2/apply_changes.py from the old scripts; 56 lines changed, same line numbers and times).
1. Nana Gloop renamed. Placeholder: "Grandma Quill" (voice label QUILL). Director did not give a name; confirm.
2. Jack goes into Lab 12 because Tyler blackmails him (video of Jack practising saying hi to Emma to a locker;
   Tyler wants a photo from inside the lab), not on a dare. Ep1 lunch scene; ep7 line 036.
3. Nobody is at zero energy (zero = fade). Jack arrives with 3; totals: 4 (ep2), 6 for Jack (ep3), 9 (ep5).
4. Gimcoins: only Jack has an account, so only Jack has gimcoins (400). They buy pets and hats, not gear.
5. Pet Gallery (ep6, replaces the wild pet park scenes 0:14-2:22): 100 possible pets on display (10 x 10),
   priced in gimcoins; kids choose Finx 100, Dagon 150, Axolotl 150; Jack pays all 400. Needs a new GALLERY set
   with 100 distinct pets. Ask the director which pets / for references.
6. Bolt Dash (ep3) is now a climb up the Don't Look Down map, every jump costs energy; William wins by
   budgeting. MUST be built from references of the real map (director to supply) with parts of the actual map.
7. Day-of-the-week counter: in-world display in the plaza plus on screen. Proposed: Thu eps 1-2, Fri (day off)
   eps 3-4, Sat ep 5, Sun eps 6-7, Mon eps 8-9. Pops refers to it in ep3 line 059.
To do at rebuild: update epN_body.py / ep1.py / ep2.py lines, VMAP voice label, re-voice changed lines,
new sets (GALLERY, Don't Look Down climb), day counter prop, gimcoin counter for Jack.

## Plan
The rebuild plan is in /home/user/gimkit_movie/PLAN.md (2026-12-15). Do not start it until the director says "start".

## Animation run, Thu 2026-12-17 9:30-11 PM (pushed to gimkit-movie, 8fde713 + follow-up)
Merged worker A's lifelike layer (gk_life.py: per-actor personas, staggered crowd reactions, idle, desync).
Critic loop on ep1 classroom (frame strips, every 4th frame): class_start 2 -> 3 -> 2 -> 5 -> 5/10, class_play 3 -> 3 -> 4/10. Still FAIL.
Fixed: unison, dead arm holds (now pump and fade), teacher twinned arms, 180 flip, glum wrong-emotion student,
reaction cutaway length. Open: seated reactions too SMALL to read in a medium/wide (front orange-shirt and
navy-shirt boys stay static - check whether they are in the crowd list at all); the green-shirt boy faces away
and is cut by the frame edge; typing students have no hand motion; hoodie boy's cheer has no overshoot/hair lag
and forearm crosses the desk; brows don't follow expressions; chin hand intersects jaw. Root fix needed: bigger
seated reaction poses in gk_anim pose() (arms above head, lean back, twist), not multipliers.
Only 2 of 9 episodes' shots were touched (class_start, class_play); the full film is unchanged.

## Task teams (2026-12-22)
Generic teams for this and future films: /home/user/blender-short-film/references/teams.md
(Story, Reference, Modeling, Sets, Animation, Camera, Sound, Assembly, Critic; max two at a time).
Old chats map as: runs A -> Animation, B -> Sets+Camera, C -> Sound; w1-w3 -> Assembly-style episode builders.

## Standing rule (the client, 2026-12-22)
Ask the Director chat ALL future questions,
via send_message, instead of asking the client in chat. The client's own direct instructions still take priority.

## Science scene: rebuild as Gimkit Classic (client approved "yes, rebuild it as gimkit classic", 24 Dec 2026)
Not started tonight. Brief for the next work session:
- Use only facts marked confirmed in allnighter/GAMES.md "Gimkit Classic": a question screen plus a shop (not a 2D world); cash for right answers, money lost for wrong ones; most money when the timer ends wins; upgrades bought in the shop. Classic cash is match-only, not GimBucks.
- Check the four-coloured answer-button layout against a public reference before relying on it. Show nothing listed as unconfirmed. No official logos or copied art; reference images are never published.
- Match ep1's Classic screens so both look like the same game.
Scenes using the invented answer-pad arena as if it were a real game:
- Trailer T12 (gs.arena, "WHICH PLANET HAS RINGS?"). A start is on branch classic-t12 (ep6 temp chat), unmerged.
- ep1 game_cut1 and game_cut2 (gims running to answer pads, a Quizmaster host). v3 wants laptop-screen close-ups of the Classic question card and shop.
- ep6 quiz rounds now show a Gimkit-style question screen (temp-ep6), but v3 calls for the Pet Gallery and Humans vs Zombies there; check the story before changing.
