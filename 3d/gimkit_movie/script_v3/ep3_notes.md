# Episode 3 "Hometown" - builder notes (v3)

Day: **Friday, the Day Off**, all episode, dawn to fireworks. The plaza day counter flips
**FRIDAY EVE -> FRIDAY - DAY OFF** at 0:11 (seen small, far behind the dead lamp) and reads FRIDAY - DAY OFF
in every plaza shot after that. The day is said aloud in lines 003, 005, 007, 016, 042, 052, 054, 068, 077
and 096. 18 scenes, 121 lines, 9:00. Validator: 0 problems.
Opens exactly where episode 2 ended: the existing 2->3 hand-off frame (TOWN east edge, last lamp dark,
nobody in frame), now at dawn. Ends where episode 4 begins: fireworks just over, Quill has sat the kids and
Dot down at the plaza fountain and is reaching for the old book.
The SERVER clock on the town hall tower still reads **8:41** all episode (must be readable in `best_thing`).

## Changes from v2 that affect the build
- **One day, not two.** v2 spent half the episode on the day before Bolt Day. v3 is Friday from the first
  frame. There is no "tomorrow is Bolt Day", no bunting set-up scene, no bedtime, no night window scene.
- Removed v2 scenes: `morning`, `energy_rule`, `walk_diner`, `sprocket_late`, `dayoff`, `setup`, `bedtime`,
  `window`, `bolt_day`, `speech`, `dj`, `hats`, `emma_quiet`. Removed voice: LOOP (the DJ).
- Kept v2 scene names where the scene is the same: `porridge`, `diner_hire`, `rush`, `system`, `pay`,
  `race_call`, `race`, `race_after`, `best_thing`, `fireworks`, `gather`.
- New scenes: `edge_dawn` (TOWN east edge), `wake` (HOME), `bell` (DINER), `festival_open` (plaza, replaces
  `bolt_day` + `speech`), `blastball` and `snowbrawl` (festival stalls, NEW dressing), `trail` (Coinz's
  stall, replaces `hats`).
- New voices in this episode: **PING** (the night lamplighter who goes grey in ep 4; meet Ping here so it
  costs something there) and **FLAG** (Captain Flag, runs the race; he drills the kids in ep 5).
- **No hats.** Hats are not a confirmed cosmetic. Coinz sells trails and stickers for GimBucks, as in ep 2.
- **The race prize is not energy.** The winner gets the Golden Bolt, a plain bolt, "worth nothing". This
  keeps the kids poor for ep 5 (William, ep 5 line 056: "We have nine. Between the three of us.") and is
  what the Day Off means: games for nothing.
- **Race energy is a separate meter.** The Bolt Dash runs on energy earned by answering questions on the
  mountain (the real rule). It is not the kids' own life energy. Nobody's own number drops in the race, and
  nobody fades. Jack "running dry" means his race meter is empty and he is stuck on a ledge.
- Emma's mum thinks she is at **science club** (v2 said library). The v2 "one day here is nine minutes
  there" sum is gone; William only notes the server clock still says 8:41 (ep 5 owns the sum).
- Emma hands Mama the whole morning's pay for the porridge. The kids end the day as poor as they began.
- Emma has not been told anything. Jack lies again, small, in `best_thing` (line 111).
- No fog, no fogged gims, no Virus voice in this episode. The only wrong thing is one lamp that is out and
  that nobody put out. First fog is ep 4.

## Running energy numbers (floating over each kid, same style as ep 1-2)
Not spoken except where noted; keep them low and readable.
- Wake: Jack 4, Emma 5, William 6 (down overnight from ep 2).
- Each porridge bowl shows its own number, **6**, ticking down while it sits (line 011: "Mine says six.
  Now five."). After eating: Jack 9, Emma 10, William 11.
- Diner: paid **2 a plate**, minus 2 for each drop. After the bad rush the tally board reads **-10** (029).
  Final tally 14 carried, 5 dropped = **18**, six each (047). Emma gives all 18 to Mama (049). Net zero.
- Festival: Jack pays 1 for Blastball (056) and loses 2 for "looking" (075), his number visibly dropping
  on 075. Everything ticks down slowly all day.
- End of episode about: Jack 4, Emma 6, William 6. By ep 5's shop the three total nine.
- Jack's **400 GimBucks** are untouched (shown as a separate gold number when he looks at the trail).

## Real games used
Three real modes appear. Take the look of every game object from real screenshots, not from this file.
All facts below are tagged confirmed in allnighter/GAMES.md.
- **Blastball** (stall, `blastball`). Relied on: "just like soccer" but you blast air at the ball
  [confirmed: help]; an arrow points to the enemy goal [help]; goals, a ball, a blaster [help]; a soccer
  field with flags and team benches in team colours [help]; teams Gimchester United and Kitcelona [help];
  optional commentary [help] (the Mayor may shout along, unscripted, low). The "one energy a go" fee and
  Cog's eleven goals are the film's.
- **Snowbrawl** (stall, `snowbrawl`). Relied on: answer questions to earn snowballs [confirmed: help];
  thrown with a snowball launcher [help]; small snowy map [fan-guide]; knocked-out players respawn [help]
  (William is only splatted, not knocked out). No Shield Cans or Med Packs shown.
- **Don't Look Down** (`race_call`, `race`, `race_after`). Relied on: a 2D aerial obstacle course, a
  platformer race [confirmed: help, fan-guide]; **six summits** [help]; answer questions to earn energy,
  energy is what lets you move and jump [help]; double jump [help]; a wrong jump can send you far down
  [help]; out of energy means you cannot move until you answer more questions [confirmed: forum], and
  nothing fades or dies [help]; the game ends when a player reaches the top [help]; an on-screen height
  meter [forum]; first summit is Emberwall Ascent, medieval theme [fan-guide] (name not spoken; a small
  sign is fine). In the real mode a teacher can set which summit must be reached [help]; the festival
  race stopping at the top of summit one is the town's own rule in that spirit.
  Kept vague on purpose: no energy numbers per question or per jump, no heights, nothing shown at the very
  top of the mountain (the upper five summits are lost in cloud), no checkpoint rule (Jack falls "far
  down", to the lower ledges, not stated as "the bottom"). Race questions are never heard, only answers.
- **Cosmetics** (`trail`). Relied on: GimBucks are the account currency for the Item Shop [help];
  cosmetic types are Gims, Trails, Stickers [help]; cosmetics are purely visual and give no advantage
  [help] ("It will make you look faster"). No prices are spoken. "Looking is two energy" is Coinz's joke.
- Not real and not presented as real: energy porridge, wages in energy, the Day Off law, the Golden Bolt,
  the Bolt Festival, fading. Fishtopia is not used here (ep 5 owns it).

## Per scene

### edge_dawn 0:00 - 0:23
- Set: existing TOWN east edge, the 2->3 hand-off frame, relit for dawn.
- Present: Ping (small cheerful gim, lamplighter cap, long pole with a snuffer cup). Mayor is voice only,
  from the plaza loudhailer.
- Action: Ping hops up the street snuffing lamps: ten, eleven. Reaches twelve with the snuffer raised and
  stops; it is already dark. Ping taps it, tries to light it, nothing. At 0:11 the bell rings and the far
  day counter flips. Ping pats the lamp post and hops off toward the music.
- Day: FRIDAY EVE -> **FRIDAY - DAY OFF** at 0:11.
- Game: none.
- New props: Ping, lamplighter's pole (ep 4 reuses both); numbered lamp plates 10, 11, 12.

### wake 0:23 - 0:44
- Set: existing HOME (Dottersons'), the kids' beds, morning light.
- Present: Dot, Jack; Emma and William waking in the background.
- Action: Dot bounces on Jack. Jack sits bolt upright, eyes shut, patting the blanket for a laptop with
  arms he does not have. He opens his eyes at "no arms". William pulls his blanket over his glasses.
- Day: FRIDAY - DAY OFF (counter seen through the window).
- Game: none.
- New props: none.

### porridge 0:44 - 1:17
- Set: existing HOME, kitchen table.
- Present: Mama, Pops, Dot, Jack, Emma, William.
- Action: four glowing bowls, each with a number over it that ticks down. Jack eats at speed. Emma does
  not touch hers until she has asked the price; on 015 she is already off her stool.
- Day: FRIDAY - DAY OFF.
- Game: none.
- New props: energy porridge bowls with a counting-down number (6 -> 5 on line 011).

### diner_hire 1:17 - 1:37
- Set: existing DINER, counter; the place is packed for festival breakfast, bunting in the window.
  Through the window: the plaza, and a lantern planted in the pothole from ep 2.
- Present: Chef, Dot (leads them in), Jack, Emma, William; townsgims in the booths, none in game faces.
- Action: Chef slides three plates down the counter. On 023 he flips a plate onto his own head and walks
  off with it level. The kids try it; Jack's wobbles.
- Day: FRIDAY - DAY OFF.
- Game: none.
- New props: plates carried balanced on heads; a chalk tally board behind the counter (starts at 0).

### rush 1:37 - 2:13
- Set: existing DINER.
- Present: Chef, Coinz (customer), Mama, Pops and Dot in a booth, kids, townsgims.
- Action: Jack sprints and delivers a waffle to the floor at Coinz's feet (1:44). Emma stacks four plates
  on her head and refuses Jack's help; all four go at 1:54. Tally board drops to -10. William, who has not
  moved, shouts everyone to a stop; the whole diner freezes, customers included.
- Day: FRIDAY - DAY OFF.
- Game: none.
- New props: bolt waffle (waffle with a bolt-shaped pat of butter); broken plates.

### system 2:13 - 2:37
- Set: existing DINER.
- Present: as above.
- Action: William stands on a stool at the pass and points with his whole body: left, right. Jack and Emma
  run crossing loops, one plate each. Quick cuts 2:23-2:27: plates landing, tally climbing past zero.
  Jack starts counting his own plates aloud and speeding up.
- Day: FRIDAY - DAY OFF.
- Game: none.
- New props: none.

### bell 2:37 - 3:12
- Set: existing DINER.
- Present: Chef, Pops (walks up from his booth), kids, townsgims.
- Action: the plaza bell rings ten. Chef stops dead with his spatula up; the pancake he just flipped
  stays hanging in the air, turning slowly. Every customer puts their fork down together. Jack is the only
  thing moving, a plate on his head, looking for a table to give it to. Chef lifts the plate off him. On
  045 Pops glances out toward the east street; the pancake finally lands, on Jack.
- Day: FRIDAY - DAY OFF (bell and counter visible through the window).
- Game: none.
- New props: the hanging pancake. Optional, background only: a brass plate by the diner door, "ONE DAY IN
  SEVEN", with five small maker's marks under it, one of them a feather (ep 4's five founders; no close-up).
- Backstory: this is the Day Off law seen working. Pops's "Somewhere did, once" is all that is said;
  ep 4 tells it.

### pay 3:12 - 3:40
- Set: existing DINER, counter.
- Present: Coinz (leaving), Chef, Mama, Dot, kids.
- Action: Chef chalks the tally: 14, 5, 18, and counts six glowing energy to each kid. Emma collects all
  three shares before the boys have finished looking at theirs and holds them out to Mama. Jack's mouth
  hangs open. Mama waits a long beat, then takes it.
- Day: FRIDAY - DAY OFF.
- Game: none.
- New props: energy paid as small glowing bolts.

### festival_open 3:40 - 4:02
- Set: existing TOWN plaza, festival dressing from v2 `bolt_day` (lanterns, bunting, stalls), day counter
  large in frame.
- Present: Mayor on the fountain rim, Quill, Emma beside her, whole town, kids, Dottersons.
- Action: confetti goes off early, behind the Mayor, at 3:41. He reads from a long scroll; on 053 the town
  cheers for doing nothing. On 055 the stalls throw their shutters up all at once.
- Day: **FRIDAY - DAY OFF**, full frame, first clear look of the episode.
- Game: none.
- New props: the Mayor's speech scroll.

### blastball 4:02 - 4:36
- Set: NEW festival corner: a half-size Blastball pitch roped off in the plaza, two goals, team benches
  and flags in two team colours (see Real games).
- Present: Sprocket (running it, late, out of breath), Jack, William, Emma, Dot; a few gims on the benches.
  One seat on the near bench is empty with a folded scarf on it.
- Action: Jack takes the blaster, spins the wrong way and blasts the ball into the goal behind him (4:13).
  He celebrates. William nods at the arrow over Jack's head, which points the other way. Sprocket laughs,
  then looks at the empty seat for one beat on 063 and bounces off.
- Day: FRIDAY - DAY OFF.
- Game: Blastball.
- New props: blaster, ball, two goals, direction arrow, Cog's empty seat with scarf.

### snowbrawl 4:36 - 5:09
- Set: NEW festival stall next door: a small snowy pen with a question board and a rack of launchers.
- Present: Sprocket, William, Emma, Quill (on a bench with a waffle), Dot.
- Action: Sprocket head-butts an answer on the question board, a snowball drops into a launcher, and he
  fires it with his chin. It hits William square in the glasses at 4:47. Emma has walked away from the
  game to Quill's bench. Quill offers her waffle instead of an answer; Emma is already holding one.
- Day: FRIDAY - DAY OFF.
- Game: Snowbrawl.
- New props: question board (no readable question), snowball launcher, snowballs, waffles.

### trail 5:09 - 5:30
- Set: existing Coinz stall (ep 2 `coinz`), restocked: trails and sticker sheets, no boots, no shields.
- Present: Coinz, Jack, Dot.
- Action: a lightning trail crackles on a display stand. Jack's gold 400 appears beside his energy number
  as he leans in. Dot, in her cap, looks up at him. Jack leans back; the 400 stays. His energy number drops
  by two on 075.
- Day: FRIDAY - DAY OFF.
- Game: none (cosmetics, see Real games).
- New props: lightning trail on a stand, sticker sheets (plain shapes, no invented named items).

### race_call 5:30 - 6:09
- Set: existing Don't Look Down set from v2 `race`, the foot of the course at the edge of the plaza;
  start line, a banner BOLT DASH. The course goes up out of frame into cloud.
- Present: Captain Flag, Jack, William, Emma, Mama, Dot, six or seven town runners, crowd.
- Action: Flag paces the start line. On 079 Jack's own low energy number flickers and he checks it. On 082
  Flag holds up a single ordinary bolt. William steps up to the line; he has been reading the course.
- Day: FRIDAY - DAY OFF.
- Game: Don't Look Down (rules as spoken in 078 and 080).
- New props: the Golden Bolt (an ordinary bolt, a bit shiny), BOLT DASH banner, a race energy meter bar
  beside each runner (separate from the floating life number, different colour).

### race 6:09 - 6:55
- Set: existing Don't Look Down set, side-on, first summit only, medieval stonework; height meter at the
  side of frame.
- Present: Jack, William, town runners on the course; Flag, Mama, Dot, Emma at the foot.
- Action: Jack double-jumps everything, well ahead, meter draining fast. William stops on every ledge, a
  question card pops up, he answers, his meter refills, he makes one exact jump. Mama watches Jack and
  winces. At 6:29 Jack's meter empties mid-run-up and he stops dead at a ledge about halfway. He blurts
  answers (091), gets a sliver of energy, takes a wild double jump at a wide gap and misses (6:40). He
  falls a long way, past William, who is answering a question, and lands on the lower ledges. William
  hops the last ledge at 6:50.
- Day: FRIDAY - DAY OFF.
- Game: Don't Look Down.
- New props: question cards (no readable text), height meter.

### race_after 6:55 - 7:25
- Set: existing Don't Look Down set, the foot of the course.
- Present: Flag, Jack, William, Emma, Mama, Dot, crowd.
- Action: Jack is already back on the start line. Flag hangs a CLOSED sign on the first ledge and hands
  William the bolt. William holds it up to the light with great care. Jack counts nine on an imaginary
  hand. On 102 William simply raises the bolt.
- Day: FRIDAY - DAY OFF.
- Game: Don't Look Down (closed).
- New props: CLOSED sign.

### best_thing 7:25 - 8:17
- Set: existing HOME rooftop or the plaza steps at dusk (whichever v2 `best_thing` used), with the town
  hall tower and its SERVER clock at 8:41 clearly in view. Lamps coming on along the streets.
- Present: Jack, Emma, William. William is still holding the bolt.
- Action: Jack flat on his back, happy. Emma is looking at the clock tower, not the festival. On 107
  William points at the clock with the bolt. On 110 Emma turns and looks straight at Jack; he looks
  anywhere else. First firework goes up at 8:13 and Jack grabs it.
- Day: FRIDAY - DAY OFF, dusk.
- Game: none.
- New props: none.

### fireworks 8:17 - 8:32
- Set: existing TOWN plaza, night, fireworks overhead.
- Present: whole town; Dot on Pops's head; the kids; Ping arriving at the edge of the crowd with the pole.
- Action: the big one at 8:21. William starts to count the bursts and Emma stops him. Emma actually
  watches, the first time today she has stood still. In the light of the last burst the east street shows:
  a row of lit lamps and one dark gap at the end. Four seconds with no dialogue, 8:28-8:32.
- Day: FRIDAY - DAY OFF.
- Game: none.
- New props: fireworks.

### gather 8:32 - 9:00
- Set: existing TOWN plaza fountain, night, smoke drifting, stalls shutting.
- Present: Ping, Quill, Emma, Jack, William, Dot.
- Action: Ping leans in to Quill with the news. Quill puts her waffle down and does not answer Ping for
  three seconds. She calls the children over and sits on the fountain rim. On 120 she takes a big worn
  book from under her shawl. Jack sits last, furthest from the book. Ends on the ep 3->4 frame: Quill at
  the fountain, book closed on her lap, Dot's face already too close to it.
- Day: FRIDAY - DAY OFF.
- Game: none.
- New props: the old storybook (ep 4 opens it).

## Character turns in this episode
- **Jack** (cannot stop): wakes to log in (006), turns a diner shift into a streak (037, 039), burns his
  race meter and falls (089-093), wants a rematch (095), "Stopping is how you lose" (101). He keeps the
  400 GimBucks (074). He dodges Emma with a small lie (111).
- **Emma** (does it alone): will not eat a free breakfast (015), carries four plates by herself (027),
  pays the whole debt herself (049), asks the way home alone all day (067, 069). Mama names it (050).
  She stops, once, for the fireworks (115).
- **William** (maths over people): his friends are a routing problem (031-035); budgeting wins the race
  (087, 099). He then treasures a prize worth nothing (097), the first crack.
- Theme, said lightly: Mama, "I did that once. I came last" (088).

## Plants set or paid in this episode
- Lamp twelve: out and nobody put it out (002), still out at night (116). Ep 4: "Twelve lamps. Eleven lit."
- Ping: met here, cheerful, dutiful. Ep 4: goes grey.
- Cog: "Logged out. A while back. I keep his seat" (063). Ep 4: "He never logged out."
- Day counter: flips at 0:11; said aloud all episode.
- "One more": Jack's "Just one more table" (039) echoes ep 2's "one more round"; ep 4 names it.
- The Day Off law and "Somewhere did, once" (043-045): ep 4, the legend.
- Quill will not tell the door story (068), then does (118-120): ep 4 opens on the book.
- 8:41: line 107; ep 5 and ep 9.
- Science club and midnight: line 106; ep 5 line 117, ep 9 lines 118-119.
- Locker video: "No Tyler at my locker" (103); ep 9.
- Jack's sleep-talk: Emma asks (110), Jack lies (111). Ep 8: "We know. You talk in your sleep."
- 400 GimBucks "for something important" (073): ep 6, the pets.
- Dot's cap: worn all episode; ep 5.
- William's calculator: "You climb like a calculator" (084), "lost a race to a calculator" (105).
- Zero energy only stops you on the mountain (080): ep 8 says aloud why it is different for gims now.
- Six summits (077): ep 8 climbs all of them.
- Captain Flag: "It is a day off, not a career", "Mountain is shut"; ep 5's last drill is rest.
- The Mayor's pothole (ep 2): now has a lantern in it (picture only).
