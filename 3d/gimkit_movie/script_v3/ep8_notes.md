# Episode 8 "Don't Look Down" - builder notes (v3)

Day: **Monday**, all episode, morning at the foot of the mountain to night at the top. There is no plaza
counter on the mountain (the Virus: "There are no days here. Only rounds", 020), so the day is said
aloud: William "It is Monday morning. That fog reaches the core tonight" (019) and "It is Monday night"
(109). Light the sky to match: grey morning (summits 1-2), flat noon (3-4), dusk (5), night (6 and top).
22 scenes, 128 lines, 9:00. `validate.py 8`: 0 problems.

Hand-off in: ep 7 (v3) ends with the three kids and three pets falling into fog, Jack clamping Dot's cap
on, Sprocket left on the bridge. This episode opens on that fall (001 answers ep 7's "I looked down").
Hand-off out: ep 9 (v3) opens "the second after" Emma's last line, on the bare top platform, with Jack,
Emma, William, Sprocket and the three pets present. All of them are there at 9:00. Ep 9 line 001 is
Jack's "I talk in my sleep?", so **nothing may be said after 128**: hold on the three of them to 9:00.

## Changes from v2 that affect the build
- **The whole v2 episode is replaced.** v2 was a tour of four invented modes ("Tag Zone", "Flag Field",
  "Lava Climb", "Snow Scrap") with a replay of the lab and Jack running off alone. None of those are real
  modes and the bible gives this episode to one real mode. Every v2 scene name is gone: `cog_where`,
  `mode_portal`, `tag_*`, `snap1`, `snap2`, `flag_*`, `glitch_appears`, `replay`, `heard`, `jack_runs`,
  `lava_*`, `snow_*`, `sprocket_cog`, `regroup`, `apart`, `core_light`.
- Kept from v2, moved: the friends snapping (now `growing_up` and `snap`), Emma's "you will not talk
  about it" (now 065-067), William's "nobody asked" grumble, Sprocket's question about Cog (now 126).
- **Glitch is not in this episode.** The Virus speaks from everywhere, as the quiz host.
- **Nobody exposes Jack.** In v2 the Virus played a replay and Jack was caught. Now the Virus keeps the
  secret (ep 7: "I will not tell them. Telling ends the game") and pays Jack for hiding. Jack tells it
  himself, unforced, when the lie is the marked answer. Do not show any replay of the lab.
- **Sprocket** is with them for three short beats only: `hatch` (2:38), `late` (7:08), `top` (8:31).
- Jack has **no eyebrows** (ep 6), wears **Dot's cap**, has speed boots; Emma has the shield; William has
  the map and his calculator. Each kid has an energy number over their head all episode.

## Real game used: Don't Look Down
One mode only. Facts relied on, all from GAMES.md:
- 2D platformer, an aerial obstacle course, side-on with gravity and jumping [confirmed: help,
  fan-guide]. **Stage the whole climb side-on.** Line 007 names the mode.
- Six summits (011) [confirmed: help]. Names and themes bottom to top [confirmed: fan-guide]: Emberwall
  Ascent (medieval), Coral Climb (Fishtopia), Agent Adventure (spy), Growing Up (farm), Frosty Peaks
  (snow), One Way Up (space station). Scene names use them; dialogue only says "summit two" etc.
- Answer questions to earn energy; energy lets you move and jump (011) [confirmed: help].
- Jump, then jump again in mid-air to double jump (024) [confirmed: help].
- First to the top wins; the game ends when a player reaches the top (011, 091) [confirmed: help].
- A wrong jump can send you a long way down [confirmed: help]: the cap (069-070), not a player.
- Out of energy in the real game only stops you until you answer (021) [confirmed: forum, help].
- Summit 6 has lasers; touching one makes you respawn (105, "sends you back") [confirmed: fan-guide].
- An on-screen height meter exists [confirmed: forum]; the mountain is 1000 metres [confirmed:
  fan-guide]. William reads "nine hundred and ninety metres" off the meter (109).
- **Not confirmed, so not shown as fact:** what sits at the very top (ep 9 dresses it as a bare platform
  in fog: no flag, trophy or sign), any real energy figure, summit height ranges, and all colours and
  props. **Take the look of each summit from real screenshots, not from this file.**
- There is no official sequel and nobody names one. This is the real mountain as the Virus has rebuilt
  it. Everything crueller is the Virus's doing and the film's invention, never called a real feature:
  the fog rising from below, zero meaning grey (022-023, said aloud as the bible asks), painted-on fake
  ledges (037-038), the Virus choosing who gets asked (085), personal questions, the staff hatch and
  staff stairs, and every number (start on ten, five or ten per answer, "summit six costs thirty",
  one per jump). Pets, the shield and giving energy away are also the film's own.

## The Virus backstory piece for this episode
Bible: "it forces them into Don't Look Down and asks the questions itself." Shown in action, four steps:
1. `emberwall` 012-014: it calls itself fair and says it has always asked the questions. Proctor was
   built "to write questions and keep games fair"; the helper kept the voice **and the job**.
2. `question_one` 015: its first question is word for word the storybook page from ep 4 (line 040),
   "What is two plus two. Do not take your time." William recognises it (016). No one explains further.
3. `homework` 058-063: it marks a lie correct and pays double for it. Hiding keeps a player playing.
4. `flood` 121-122: it marked the lie as the right answer, and the truth is scored correct anyway. The
   tick that appears is **warm amber, not fog purple**, the same warm colour ep 9 uses when Proctor
   breaks through (ep 9 line 048). There is no PROCTOR line here; ep 9 has the first one. William's
   "Something in there still marks fair" (122) is all that is said.
Also touched: "tired players log off" becomes "Stopping was the only flaw" (023); "No days off" becomes
"There are no days here. Only rounds" (020).

## Character turns
- **William (the bible's ep 8 turn), `maths` and `gives`.** He works the sum on his calculator with his
  nose, twice (090). The maths, the Virus and Emma all tell him to go (090-092). He says "The maths says
  go" (093), holds for two seconds, puts the calculator away, and gives fifteen each to the other two
  (094-097). He keeps one: nobody in this film is shown at zero and fine. The Virus's question 054-055
  ("If you stopped being useful, how many friends") is answered by Jack at 103.
- **Jack (the bible's ep 8 turn), `last_question` and `answer`.** Set up by `homework`: the same lie he
  told Emma in ep 1 ("Nothing. Homework") earns him ten. At the top the lie is marked correct and would
  fill all three; the truth is marked wrong and costs his last point. He picks D. Play 118-120 quietly,
  no music, no cutaways. This is one of the film's three big beats: **no joke between 111 and 128.**
- **Emma.** Her snap is the old flaw ("by myself", 080). Her turn was ep 7; here she tells William to
  leave her (092) and is refused. She does not prompt Jack's answer: "It is your question" (117).
- Jack is seen being good at something and is told so (031-032, 107-108): his want, before the turn.

## Energy ledger (numbers over heads; keep them consistent)
Start: the Virus resets all three to 10 (012). William climbs fastest on school questions. Jack gets 10
for the lie (060), then spends 14 going down for the cap and comes back on 2 (074-075). At summit five:
William 31, Emma 2, Jack 2 (089). After the gift: William 1, Emma 17, Jack 17 (097). Summit six with a
passenger eats it: all three on 1 at 990 metres (109). After D: Jack's number flickers 1, 0, 1 for two
seconds, then all three numbers run up too fast to read (flood).

## Plants paid off or carried
- "I looked down" (ep 7 line 123): 001. "Ground, ground, ground" (ep 1 line 121): 005.
- The storybook question (ep 4 lines 011, 040): 015-016.
- "Nothing. Homework" (ep 1 line 060): 058-061. Emma's mum and science club (ep 1, ep 3): 048-052; ep 9.
- "Never yours?" (ep 7 line 117): asked again 065, answered 127.
- Dot's cap and the promise to bring it back (ep 5): 069-075. Still on Jack's head at 9:00 for ep 9.
- "You can give energy away. Noted." (ep 7 line 116): 095.
- "One shield covers three gims" (ep 5 drill, ep 7 lines 083-084): 102.
- "Telling ends the game" (ep 7 line 038): 116, 123, and Jack's "Good" (124).
- Jack's lie to Sprocket about Cog (ep 7 line 061) and the lamp pole on its hook (ep 7 line 059):
  cleared at 125-127.
- "It just came on by itself" (ep 1, 2, 5, 7): it is answer C (113), and Jack unsays it at 118.
- "You talk in your sleep" (ep 2 plant): 128. The locker video is **not** mentioned; Emma only knows
  the word "locker" from his sleep-talk. That is ep 9's (lines 002, 123).
- William's calculator: used and put away in `maths`; he still has it (ep 9 line 064 needs it).
- Day said aloud: 019, 109. Theme (knowing when to stop): 023, 042, 083-084, 124.
- 8:41: not in this episode.

## Per scene

### falling 0:00 - 0:22
- Set: existing ep 7 fog fall, then NEW `dld_base`: a stone ledge at the foot of a castle wall.
- Present: Jack (cap, no brows), Emma (shield), William (map), Finx, Dagon, Axolotl.
- Action: 2 seconds of the ep 7 fall. Each kid grabs a pet (003); Dagon is far too small and Jack
  drags him down faster (004). They hit the ledge at 0:17 and bounce twice, like balls (006).
- Day: Monday morning (grey light). Game: none yet. New props: none.

### emberwall 0:22 - 0:54
- Set: `dld_base`, side-on: Emberwall Ascent, medieval wall and ledges going up out of frame. A height
  meter at the screen edge reads 0. Fog fills everything below the ledge.
- Present: the three kids, pets; the Virus as a voice only.
- Action: Jack knows the wall (007). On 012 three numbers snap to 10 over their heads and a question
  panel slides in, purple at the edges. Emma looks for the speaker and finds nobody (013).
- Day: Monday. Game: Don't Look Down (mode named, six summits, energy, first to the top).
- New props: height meter; question panel (reuse the ep 1 Classic panel frame, fogged purple).

### question_one 0:54 - 1:18
- Set: `dld_base`.
- Present: as above.
- Action: the panel shows 2 + 2 in the paper-storybook lettering from ep 4 (015). William answers
  before the others have read it; +5 over his head (018). On 019 the fog below visibly rises one
  ledge. William points down at it. The Virus's panel blanks where a day would be (020).
- Day: Monday morning, said aloud (019). Game: Don't Look Down (answer for energy).
- New props: none.

### zero_means 1:18 - 1:31
- Set: `dld_base`, looking down.
- Present: as above.
- Action: a pebble rolls off the ledge into the fog and comes back up grey (022). Jack shuffles back
  from the edge.
- Day: Monday. Game: Don't Look Down (real rule: zero only stops you; the grey is the Virus's change).
- New props: none.

### double_jump 1:31 - 2:05
- Set: Emberwall Ascent ledges, side-on.
- Present: the three kids, pets.
- Action: Jack shows the double jump, clean (024). Emma misses once, bounces off the wall, then lands
  it (027). Each jump ticks one off the jumper's number. William counts down aloud and jumps on the
  beat of his own counting (028, 030). Jack is smooth and happy; Emma notices (031).
- Day: Monday. Game: Don't Look Down (jump and double jump; energy spent to move).
- New props: none.

### coral_climb 2:05 - 2:38
- Set: NEW `dld_coral`: summit two, Coral Climb, underwater look.
- Present: the three kids, pets.
- Action: Jack fails a spelling (034) and has to sit a ledge out, bouncing on the spot. Finx darts
  ahead and passes straight through a ledge that is only painted on (037). William takes three
  questions in a row in a quick three-cut run, +5 each (039-041); his number pulls far ahead.
- Day: Monday. Game: Don't Look Down (summit two theme). Fake ledges are the Virus's own.
- New props: one painted-on ledge that pets pass through.

### hatch 2:38 - 2:55
- Set: `dld_coral`, a small metal staff hatch in the rock, marked STAFF.
- Present: the three kids, pets, Sprocket (head and a paper snack bag only).
- Action: the hatch pops open, Sprocket leans out with the Slime King's snacks (043). The hatch turns
  to grey placeholder boxes and unloads with him behind it (044). His voice comes through the rock
  (045). A STAFF STAIRS sign lights and goes dark (046-047).
- Day: Monday. Game: none. New props: staff hatch, snack bag, STAFF STAIRS sign.

### agent_adventure 2:55 - 3:31
- Set: NEW `dld_agent`: summit three, Agent Adventure, spy look.
- Present: the three kids, pets.
- Action: the panel now shows each kid's own gim face beside the question. Emma answers hers flat and
  takes the +5 without looking at the others (051-052). William is asked his (054-055), opens his
  mouth, shuts it, and his number does not move (057). He climbs the next ledge more slowly.
- Day: Monday, noon light. Game: Don't Look Down (summit three theme). New props: none.

### homework 3:31 - 3:54
- Set: `dld_agent`, upper ledges.
- Present: the three kids, pets.
- Action: Jack answers A at once (059). +10, twice anyone else's (060). William does the comparison on
  his calculator. A small leaderboard flips Jack to first; he bounces up two ledges to show it (064).
  Emma watches him go and does not follow straight away.
- Day: Monday. Game: Don't Look Down. New props: small leaderboard on the panel.

### growing_up 3:54 - 4:26
- Set: NEW `dld_farm`: summit four, Growing Up, farm look.
- Present: the three kids, pets.
- Action: Emma and Jack argue across a gap, mid-climb (065-068). Jack jumps angry, clips a ledge, and
  **Dot's cap comes off** (069). It drops the whole height of the summit and lands on a ledge one hop
  above the fog (070). Jack looks down properly for the first time, then jumps down after it (073).
- Day: Monday afternoon. Game: Don't Look Down (a bad jump sends something far down).
- New props: none (Dot's cap as a separate falling object, ep 5).

### cap_dive 4:26 - 4:45
- Set: `dld_agent` lower ledges seen from above, fog lapping at them.
- Present: Jack and Dagon below; Emma and William above, looking down.
- Action: Jack drops ledge to ledge, number ticking down. He reaches the cap as the fog covers that
  ledge; one corner of him goes grey for a moment (075) and Dagon sneezes fire at the fog, which
  flinches. He climbs back on 2. The Virus speaks close and warm (076); Jack does not answer it.
- Day: Monday. Game: Don't Look Down. New props: none.

### snap 4:45 - 5:18
- Set: `dld_farm`, one wide ledge.
- Present: the three kids, pets.
- Action: three-way row, all facing different ways (077-081). On 082 the fog below brightens and climbs
  faster while they shout. Emma sees it (083). Two seconds of silence. Jack sits down (084); the other
  two sit; the fog slows. First time in the film Jack is the one who says stop.
- Day: Monday. Game: none. New props: none.

### frosty_peaks 5:18 - 5:37
- Set: NEW `dld_frosty`: summit five, Frosty Peaks, snow look, dusk.
- Present: the three kids, pets.
- Action: William's side of the question panel goes dark (085). Emma's number reads 2 and her outline
  is greying from the edges in (087-088). The Axolotl, asleep on William's head all episode, slides
  off on to Emma and the grey stops spreading, no more than that.
- Day: Monday, dusk. Game: Don't Look Down (summit five theme). New props: none.

### maths 5:37 - 6:05
- Set: `dld_frosty`, top ledge; summit six is a dark tower above with red lines moving in it.
- Present: the three kids, pets.
- Action: William works the calculator with his nose, twice (089-090). Numbers on screen: 31, 2, 2. A
  single bright path lights up from William's feet to the top (091). Emma pushes him toward it (092).
  He takes one hop along it, stops (093), comes back, and puts the calculator away (094).
- Day: Monday, dusk. Game: Don't Look Down (first to the top wins). New props: none.

### gives 6:05 - 6:30
- Set: `dld_frosty`, same ledge.
- Present: the three kids, pets.
- Action: William bumps Emma, then Jack, gim to gim; his number pours into theirs, 31 to 1, theirs 2 to
  17 each (097). Emma's colour comes back. The lit path goes out (098). William wobbles and sits.
- Day: Monday. Game: none (giving energy is the film's own, from ep 7). New props: none.

### shield_ride 6:30 - 6:43
- Set: `dld_frosty` into the base of summit six.
- Present: the three kids, pets.
- Action: Emma lays the shield flat. William sits on it with the three pets; Emma and Jack take an edge
  each and jump in step, the shield swinging between them (102). Jack says 103 without looking round.
- Day: Monday night falling. Game: none. New props: none (shield, ep 5).

### one_way_up 6:43 - 7:08
- Set: NEW `dld_station`: summit six, One Way Up, space-station look, with moving laser lines.
- Present: the three kids, pets.
- Action: Jack counts the lasers and calls the jumps (105-106); they go through three gaps in step and
  nothing touches them. The height meter climbs to 990. On the last ledge under the top all three
  numbers read 1 (109). The top platform is one double jump above. The fog reaches their ledge.
- Day: Monday night, said aloud (109). Game: Don't Look Down (lasers on summit six; height meter).
- New props: laser lines.

### late 7:08 - 7:18
- Set: `dld_station` last ledge, and NEW `dld_top`: bare platform in fog, no flag, trophy or sign.
- Present: the three kids and pets below; Sprocket on the top platform, out of a staff door.
- Action: Sprocket falls out of a STAFF STAIRS door on the top platform, flat on his face, and looks
  over the edge at them (110). The question panel opens between him and them (111).
- Day: Monday night. Game: none. New props: staff door on the top platform.

### last_question 7:18 - 7:52
- Set: last ledge under `dld_top`. Fog over their feet.
- Present: the three kids, pets; Sprocket above, silent.
- Action: four answer tiles. A and B show Emma's and William's gim faces, C shows the lab console, D
  shows Jack's face in the cap. C glows green with a tick already on it (114); D has a red cross on it
  (115). Jack's 1 pulses. He looks at Emma, at William, at the tiles. Emma looks straight back and
  waits (117). Hold 5 seconds after 116 and 3 after 117. No music.
- Day: Monday night. Game: Don't Look Down (the last question is the Virus's own).
- New props: four answer tiles with pictures.

### answer 7:52 - 8:10
- Set: same.
- Present: same.
- Action: Jack talks to the tiles, not to his friends (118-119). He turns to face Emma and William on
  "It was me" and presses D with his whole body (120).
- Day: Monday night. Game: none. New props: none.

### flood 8:10 - 8:31
- Set: same, then `dld_top`.
- Present: same.
- Action: 8:10 to 8:13: the red cross flashes, Jack's number flickers 1, 0, 1 and grey runs up him from
  the feet to the cap. 8:13: the cross is wiped by a **warm amber tick** and the word CORRECT. All
  three numbers run upward too fast to read; colour slams back into Jack; the fog drops a full ledge.
  The Virus is flat, not angry (121). On "Good" (124) the three of them double jump together and land
  on the top platform at the same instant; the height meter reads 1000 and the panel shuts.
- Day: Monday night. Game: Don't Look Down (the game ends when a player reaches the top).
- New props: amber tick.

### top 8:31 - 9:00
- Set: `dld_top`, the bare platform; fog far below now; night sky.
- Present: Jack, Emma, William, Sprocket, Finx, Dagon, Axolotl.
- Action: Jack goes straight to Sprocket (125). Sprocket asks only about the pole (126) and nods, eyes
  wet, at the answer. Jack turns to Emma and William and waits to be shouted at. Nobody speaks from
  8:50 to 8:57. William nods once. Emma says 128 kindly, almost smiling. Hold to 9:00 on Jack's face.
- Day: Monday night. Game: none. New props: none.

## Things the neighbouring episodes should know
- Ep 7: nothing needed beyond its last frame. This episode resets energy to ten (012), so ep 7's
  closing numbers do not matter.
- Ep 9: opens on `dld_top` with everyone listed above. Jack has confessed the door and the photo for
  Tyler (119) but **not** the locker video. Sprocket now knows Cog was in the swamp and that the five
  energy was Cog's. All three kids are full of energy at the top. Jack still wears Dot's cap; William
  still has the calculator; the shield and map are intact. The warm amber tick at 8:13 is the first
  sign that Proctor is still inside; no character says the name.
