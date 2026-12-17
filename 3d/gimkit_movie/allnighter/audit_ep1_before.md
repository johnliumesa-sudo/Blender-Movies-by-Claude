# Audio audit - episode 1 (baseline, first cut)

Mix: `ep1_mix.flac`, 540.0 s, 22050 Hz. Lines: 115. Voice stem: no (lines measured inside the full mix, music included). Beds measured from: mix slices (voices and effects included). Speech-to-text: small.en (local).

| Check | Measured | Limit | Result |
|---|---|---|---|
| a. lines with word error > 10 % | 22 of 115 (mean WER 12.8 %) | 0 | **FAIL** |
| b. lines starting > 2 frames from cue | 19 (worst +52.1 frames) | 0 | **FAIL** |
| b. lines overlapping the next line | 0 (worst 0.00 s) | 0 | PASS |
| c. integrated loudness | -18.7 LUFS | -16 +-1 | **FAIL** |
| c. lines more than 3 dB from the median line (-16.9 LUFS) | 7 (range -20.4 .. -11.4); 0 too short to measure | 0 | **FAIL** |
| d. true peak | -1.48 dBTP | <= -1 | PASS |
| d. clipped samples | 0 at full scale, 0 flat-topped | 0 | PASS |
| e. silences longer than 6 s (below -50 dBFS) | 0  | 0 | PASS |
| f. bed pairs that match (similarity >= 0.60) | 0 of 55 pairs (highest 0.25) | 0 | PASS |
| f. beds built by the same cue function | game, school, wonder | none | **FAIL** |
| f. beds that loop (half or more of their 8 s windows recur exactly) | 0 | 0 | PASS |
| seconds of film with no music bed | 0 of 540 | - | info |

## Music beds

| # | Cue | Shots | Start | Length | Looping windows | Best self-match | Brightness (Hz) | Onset activity |
|---|---|---|---|---|---|---|---|---|
| 0 | school | crane_school .. credits_lab | 0:00 | 60 s | 0 % | 0.81 | 653 | 3.7 |
| 1 | school | arrival .. class_start | 1:00 | 58 s | 0 % | 0.25 | 609 | 9.5 |
| 2 | game | game_cut1 .. game_cut1 | 1:58 | 18 s | 0 % | 0.02 | 712 | 13.6 |
| 3 | school | class_play .. class_play | 2:16 | 28 s | 0 % | 0.20 | 629 | 9.3 |
| 4 | game | game_cut2 .. game_cut2 | 2:44 | 16 s | 0 % | 0.06 | 870 | 9.2 |
| 5 | wonder | class_end .. afternoon | 3:00 | 64 s | 0 % | 0.35 | 625 | 10.1 |
| 6 | sneaky | dusk_ext .. lab_door | 4:04 | 62 s | 0 % | 0.80 | 730 | 7.6 |
| 7 | mystery | lab_reveal .. screen_peek | 5:06 | 88 s | 0 % | 0.47 | 680 | 8.5 |
| 8 | tension | button .. sucked | 6:34 | 68 s | 0 % | 0.39 | 619 | 10.3 |
| 9 | tunnel | tunnel .. tunnel | 7:42 | 40 s | 0 % | 0.25 | 782 | 12.3 |
| 10 | wonder | landing .. landing | 8:22 | 38 s | 0 % | 0.26 | 572 | 11.1 |

Bed pairs, most alike first (1.00 = the same recording; any time offset and any key tried):

| Beds | Similarity | Flag |
|---|---|---|
| 0 school / 1 school | 0.25 |  |
| 0 school / 10 wonder | 0.25 |  |
| 5 wonder / 6 sneaky | 0.25 |  |
| 5 wonder / 7 mystery | 0.23 |  |
| 1 school / 10 wonder | 0.22 |  |
| 1 school / 5 wonder | 0.22 |  |
| 3 school / 5 wonder | 0.22 |  |
| 1 school / 6 sneaky | 0.21 |  |
| 5 wonder / 10 wonder | 0.21 |  |
| 6 sneaky / 10 wonder | 0.20 |  |
| 3 school / 7 mystery | 0.20 |  |
| 0 school / 7 mystery | 0.19 |  |

## Lines

Start = where the mix put the line; frames = start minus cue at 24 fps. Faults in bold.

| # | Voice | Cue | Frames off | Length | Overlap | LUFS | WER | Script | Heard |
|---|---|---|---|---|---|---|---|---|---|
| 001 | WILLIAM | 1:02.00 | +0.0 | 2.41 |  | -18.1 | **100 %** | Jack! Pole! | Jack, Hole, Son, |
| 002 | JACK | 1:06.00 | +0.0 | 3.97 |  | -19.0 | **50 %** | Ow. I had a twelve answer streak going. | Oh, you won then. I had a 12 answer streak going. |
| 003 | WILLIAM | 1:09.00 | **+27.6** | 2.21 |  | -15.3 | 0 % | You play Gimkit on the walk to school? | You play Gimkit on the walk to school? |
| 004 | JACK | 1:12.00 | **+13.0** | 2.38 |  | -16.6 | 0 % | The leaderboard doesn't climb itself, William. | The leaderboard doesn't climb itself, William. |
| 005 | WILLIAM | 1:17.00 | +0.0 | 1.54 |  | -17.7 | 0 % | Did you study for the science quiz? | Did You Study For The Science Quiz? |
| 006 | JACK | 1:19.00 | +0.0 | 3.58 |  | -18.6 | 0 % | It's a Gimkit quiz. I was born studying. | It's a gimkit quiz. I was born studying. |
| 007 | EMMA | 1:23.00 | +0.0 | 1.92 |  | -16.5 | 0 % | Hi Jack. Hi William. | Hi, Jack. Hi, William. |
| 008 | JACK | 1:25.00 | **+2.4** | 3.30 |  | **-20.2** | **67 %** | H-hi, Emma! Cool, um, backpack. | I Am A Cool, Umm, Backpack. |
| 009 | WILLIAM | 1:28.00 | **+13.9** | 0.51 |  | **-11.4** | 0 % | Smooth. | Smooth. |
| 010 | TYLER | 1:30.00 | +0.0 | 0.91 |  | -15.3 | 0 % | Move it, nerds. | Move it, nerds. |
| 011 | EMMA | 1:33.00 | +0.0 | 2.35 |  | -17.1 | 0 % | Ignore him. See you in class. | Ignore him. See you in class. |
| 012 | ORTIZ | 1:37.00 | +0.0 | 5.76 |  | -18.1 | 0 % | Laptops open, everyone. Today's review is a Gimkit game. | Laptops open. Everyone. Today's review is a gimkit game. |
| 013 | ORTIZ | 1:43.00 | +0.0 | 1.48 |  | -17.9 | 0 % | Winner picks the Friday snack. | Winner picks the Friday snack. |
| 014 | JACK | 1:46.00 | +0.0 | 0.80 |  | -17.8 | 0 % | It's snack time. | It's snack time. |
| 015 | WILLIAM | 1:48.00 | +0.0 | 1.19 |  | -16.8 | 0 % | You say that every week. | You say that every week. |
| 016 | ORTIZ | 1:50.00 | +0.0 | 3.87 |  | -16.6 | 0 % | The join code is on the board. Three, two, one, go! | The join code is on the board. 3, 2, 1, GO! |
| 017 | QUIZ | 1:59.00 | +0.0 | 3.34 |  | -16.7 | 0 % | Question one! What gas do plants breathe in? | Question 1. What gas do plants breathe in? |
| 018 | QUIZ | 2:04.00 | +0.0 | 3.27 |  | -17.4 | 0 % | Correct! Plus one hundred energy! | Correct, Plus, One, Hundred, Energy, |
| 019 | JACK | 2:09.00 | +0.0 | 5.20 |  | -19.1 | **120 %** | Speed upgrade. Buy. Buy. Buy. | Speed upgrade, Bye, Die, Bye, Daddy, Bye, Detroit, |
| 020 | QUIZ | 2:13.00 | **+33.1** | 1.90 |  | -17.6 | **20 %** | Finx Queen takes the lead! | Finx Queen Takes The Laid. |
| 021 | JACK | 2:17.00 | +0.0 | 3.42 |  | -16.7 | 0 % | Who is Finx Queen? They are destroying me. | Who is Finx Queen? They are destroying me. |
| 022 | WILLIAM | 2:21.00 | +0.0 | 2.29 |  | -17.3 | 0 % | Statistically, someone in this room. | Statistically, someone in this room. |
| 023 | EMMA | 2:24.00 | +0.0 | 1.23 |  | **-13.3** | 0 % | Come on, come on. | Come on, come on. |
| 024 | TYLER | 2:27.00 | +0.0 | 1.35 |  | -15.3 | 0 % | This game is for babies. | This game is for babies. |
| 025 | ORTIZ | 2:30.00 | +0.0 | 2.19 |  | -16.9 | 0 % | Tyler, you are in last place. | Tyler, You Are In Last Place. |
| 026 | JACK | 2:35.00 | +0.0 | 3.16 |  | -19.3 | 0 % | Okay. Double energy. All in. | Okay, Double Energy, All In, |
| 027 | WILLIAM | 2:39.00 | +0.0 | 1.76 |  | -18.5 | 0 % | That is a terrible investment. | That is a terrible investment. |
| 028 | QUIZ | 2:45.00 | +0.0 | 2.64 |  | -16.8 | 0 % | Final question! Winner takes all! | Final Question, Winner Takes All. |
| 029 | QUIZ | 2:53.00 | +0.0 | 1.18 |  | -14.7 | 0 % | Finx Queen wins! | Finx Queen Wins. |
| 030 | ORTIZ | 3:01.00 | +0.0 | 4.47 |  | -15.9 | **12 %** | And the winner is, Finx Queen! Emma Parker! | And the winner is, Finx, Queen, Emma, Parka. |
| 031 | JACK | 3:05.00 | **+15.6** | 1.15 |  | -17.6 | 0 % | Emma is Finx Queen? | Emma is Finx, Queen? |
| 032 | EMMA | 3:08.00 | +0.0 | 2.70 |  | -16.4 | 0 % | Good game, Jack. You almost had me. | Good game, Jack. You almost had me. |
| 033 | JACK | 3:11.00 | +0.0 | 2.61 |  | -19.3 | **67 %** | I, yeah. Almost. | Aye, yeah, yeah, almost. |
| 034 | WILLIAM | 3:13.00 | **+19.0** | 1.56 |  | -17.4 | **12 %** | He will think about that for a week. | You will think about that for a week. |
| 035 | ORTIZ | 3:16.00 | **-5.3** | 4.52 |  | -17.1 | 0 % | One more thing. Lab twelve is off limits. Do not go in there. | One more thing. Lab 12 is off limits. Do not go in there. |
| 036 | JACK | 3:21.00 | +0.0 | 2.85 |  | -17.7 | 0 % | Lab twelve. Why is it off limits? | Lab 12. Why is it off limits? |
| 037 | WILLIAM | 3:24.00 | +0.7 | 1.53 |  | -17.2 | 0 % | Because of the sign that says keep out. | Because of the sign that says, Keep Out. |
| 038 | EMMA | 3:28.00 | +0.0 | 3.58 |  | -15.5 | 0 % | I heard Ms. Ortiz is building something in there. For the game. | I heard Ms. Ortiz is building something in there. For the game. |
| 039 | TYLER | 3:32.00 | +0.0 | 1.62 |  | -15.6 | 0 % | Bet you are too chicken to look. | Bet, You Are Too Chicken To Look, |
| 040 | JACK | 3:35.00 | +0.0 | 0.62 |  | -19.8 | 0 % | Am not. | Am not. |
| 041 | TYLER | 3:37.00 | +0.0 | 5.53 |  | -17.9 | 0 % | Then go in. Tonight, after science club. Or you are a chicken forever. | Then Go In, Tonight, After Science Club, Or You Are A Chicken Forever. |
| 042 | EMMA | 3:43.00 | +0.0 | 1.64 |  | -17.2 | 0 % | Jack, don't. | Jack. Don't. |
| 043 | JACK | 3:44.00 | **+19.7** | 1.21 |  | -15.7 | **100 %** | Deal. | Deal, Deal. |
| 044 | WILLIAM | 3:46.00 | **+4.8** | 1.82 |  | -18.0 | 0 % | Why do I already know I am coming too. | Why do I already know I am coming, too? |
| 045 | ORTIZ | 3:51.00 | +0.0 | 6.93 |  | -17.0 | 0 % | Yes, the link is stable. No, I have not tested it with a person. I'm not crazy. | Yes, the link is stable. No, I have not tested it with a person. I'm not crazy. |
| 046 | JACK | 4:02.00 | +0.0 | 0.74 |  | -17.0 | 0 % | She's gone. | She's Gone. |
| 047 | TYLER | 4:07.00 | +0.0 | 1.71 |  | -15.4 | 0 % | No way they actually do it. | No way they actually do it. |
| 048 | WILLIAM | 4:18.00 | +0.0 | 1.72 |  | -17.3 | 0 % | This is breaking at least four rules. | This is breaking at least four rules. |
| 049 | EMMA | 4:22.00 | +0.0 | 1.76 |  | -18.4 | 0 % | Five. I counted. | Five, I Counted, |
| 050 | JACK | 4:25.00 | +0.0 | 0.76 |  | **-13.2** | **300 %** | Shh! | Shh, Shh, Shh, Shh. |
| 051 | JACK | 4:33.00 | +0.0 | 2.09 |  | -17.6 | 0 % | Nobody heard. Keep going. | Nobody Heard, Keep Going, |
| 052 | EMMA | 4:38.00 | +0.0 | 0.76 |  | -15.4 | 0 % | Why did I come? | Why did I come? |
| 053 | WILLIAM | 4:40.00 | +0.0 | 2.51 |  | -16.4 | 0 % | Because you are curious. Same as us. | Because you are curious. Same as us. |
| 054 | JACK | 4:47.00 | +0.0 | 3.04 |  | **-20.4** | **20 %** | Locked. It has a keypad. | Locked, Dot, It Has A Keypad, |
| 055 | WILLIAM | 4:49.00 | **+29.3** | 6.64 |  | -17.7 | 6 % | Four digits. Ten thousand combinations. At two seconds each, that is five and a half hours. | Four digits, ten thousand combination, At two seconds each, that is five and a half hours. |
| 056 | EMMA | 4:56.00 | **+25.0** | 5.95 |  | -16.8 | 0 % | Or it is her join code from class. Four, eight, two, nine. | Or it is her join code from class. Four, Eight, Two, Nine. |
| 057 | JACK | 5:01.00 | **+52.1** | 0.92 |  | -15.0 | 0 % | You remembered that? | You Remembered That? |
| 058 | EMMA | 5:03.00 | **+30.0** | 2.05 |  | -15.2 | 0 % | Finx Queen remembers everything. | Finx Queen remembers everything. |
| 059 | JACK | 5:08.00 | +0.0 | 1.22 |  | -17.8 | **100 %** | Whoa. | Woah. Woah. |
| 060 | WILLIAM | 5:11.00 | +0.0 | 3.91 |  | -17.0 | **33 %** | Project Gimtopia. Full immersion server link. | ProjectGymtopia.full immersion server link. |
| 061 | EMMA | 5:16.00 | +0.0 | 2.61 |  | -15.7 | 0 % | She is connecting something to the game server. | She is connecting something to the game server. |
| 062 | JACK | 5:24.00 | +0.0 | 0.88 |  | -14.9 | 0 % | It is a portal. | It is a portal. |
| 063 | WILLIAM | 5:26.00 | +0.0 | 1.57 |  | -15.8 | 0 % | It is a ring with lights on it. | It is a ring with lights on it. |
| 064 | EMMA | 5:29.00 | +0.0 | 2.31 |  | -16.3 | 0 % | There is a note. Do not press link. | There is a note. Do not press link. |
| 065 | JACK | 5:33.00 | +0.0 | 1.30 |  | -17.4 | 0 % | I was not going to press it. | I was not going to press it. |
| 066 | WILLIAM | 5:35.00 | +0.0 | 2.08 |  | -18.1 | 0 % | You were absolutely going to press it. | You were absolutely going to press it. |
| 067 | JACK | 5:40.00 | +0.0 | 0.71 |  | -14.5 | 0 % | It's my mom. | It's My Mom. |
| 068 | MOM | 5:42.00 | **-16.3** | 6.00 |  | -18.2 | **88 %** | Jack Benson, where are you? Home by nine. | Jack, Benson, Where Are You, Oh, My Name, The Unpal of Jane, |
| 069 | JACK | 5:47.00 | **+11.3** | 2.50 |  | -17.3 | 0 % | Science club ran late! Love you, bye! | Science Club Ran Late. Love you, bye. |
| 070 | EMMA | 5:50.00 | **+2.9** | 2.18 |  | -17.4 | 0 % | You are a terrible liar. | You are a terrible liar. |
| 071 | WILLIAM | 5:53.00 | +0.0 | 2.97 |  | -17.1 | 0 % | The console is already on. It is just asleep. | The console is already on. It is just asleep. |
| 072 | EMMA | 5:59.00 | +0.0 | 1.88 |  | -17.4 | 0 % | William, do not touch. | William, Do Not Touch. |
| 073 | WILLIAM | 6:01.00 | +1.4 | 1.40 |  | -16.2 | 0 % | I am only looking. | I Am Only Looking. |
| 074 | JACK | 6:05.00 | +0.0 | 1.04 |  | -17.5 | 0 % | Look at the screens. | Look at the screens. |
| 075 | EMMA | 6:08.00 | +0.0 | 4.03 |  | -17.0 | 0 % | Those are gims. They are walking around. With nobody playing. | Those are gims. They are walking around. With nobody playing. |
| 076 | WILLIAM | 6:14.00 | +0.0 | 2.81 |  | -19.1 | 0 % | That is not possible. Nobody is logged in. | That is not possible. Nobody is logged in. |
| 077 | CHEF | 6:20.00 | +0.0 | 0.76 |  | -16.7 | 0 % | Long shift. | Long Shift. |
| 078 | COINZ | 6:22.00 | +0.0 | 3.88 |  | -19.4 | 0 % | Tell me about it. Three hundred questions about photosynthesis. | Tell me about it. 300 questions about photosynthesis. |
| 079 | DOT | 6:28.00 | +0.0 | 2.48 |  | -16.2 | **20 %** | Mama? Is somebody watching us? | Nana? Is somebody watching us? |
| 080 | JACK | 6:35.00 | +0.0 | 1.01 |  | -14.3 | 0 % | They are alive in there. | They are alive in there. |
| 081 | EMMA | 6:38.00 | +0.0 | 2.01 |  | -16.8 | 0 % | We should go. Right now. | We Should Go. Right Now. |
| 082 | JACK | 6:41.00 | +0.0 | 2.61 |  | -18.8 | 0 % | Yeah. Okay. Going. | Yeah, Okay, Going, |
| 083 | TYLER | 6:46.00 | +0.0 | 0.45 |  | -14.1 | 0 % | Boo! | Boo. |
| 084 | JACK | 6:49.00 | +0.0 | 1.05 |  | -16.8 | 0 % | I did not mean to! | I Did Not Mean To. |
| 085 | SYSTEM | 6:51.00 | +0.0 | 1.48 |  | -17.0 | **50 %** | Link engaged. | Link, Engage. |
| 086 | WILLIAM | 6:54.00 | +0.0 | 0.49 |  | -15.1 | 0 % | Jack! | Jack. |
| 087 | TYLER | 7:00.00 | +0.0 | 0.52 |  | -14.0 | 0 % | I'm out! | I'm out. |
| 088 | EMMA | 7:03.00 | +0.0 | 0.89 |  | **-13.0** | 0 % | Turn it off! | Turn it off. |
| 089 | WILLIAM | 7:05.00 | +0.0 | 2.41 |  | -16.3 | 0 % | I am trying! It will not cancel! | I Am Trying, It Will Not Cancel, |
| 090 | SYSTEM | 7:10.00 | +0.0 | 3.25 |  | -17.4 | **17 %** | Warning. Unknown data in the link. | Warning. Unknown data in the link. Ah. |
| 091 | JACK | 7:14.00 | +0.0 | 1.07 |  | -16.3 | 0 % | It is pulling us in! | It is pulling us in. |
| 092 | EMMA | 7:18.00 | +0.0 | 0.93 |  | **-13.9** | 0 % | Hold on to something! | Hold on to something. |
| 093 | WILLIAM | 7:21.00 | +0.0 | 1.72 |  | -14.3 | 0 % | Something is not holding on to me! | Something is not holding on to me. |
| 094 | WILLIAM | 7:25.00 | +0.0 | 0.60 |  | -14.9 | **100 %** | Aaaah! | Ahhh. |
| 095 | EMMA | 7:29.00 | +0.0 | 0.59 |  | -14.2 | 0 % | Jack! | Jack, |
| 096 | JACK | 7:32.00 | +0.0 | 1.62 |  | -16.8 | 0 % | Emma! William! | Emma, William, |
| 097 | JACK | 7:35.00 | +0.0 | 1.70 |  | -16.8 | 0 % | My mom is going to be so mad! | My mom is going to be so mad. |
| 098 | JACK | 7:43.00 | +0.0 | 0.51 |  | -15.8 | **100 %** | Aaaaah! | Ah. |
| 099 | WILLIAM | 7:46.00 | +0.0 | 3.26 |  | -17.2 | 9 % | We are accelerating at nine point eight meters per second squared! | We are accelerating at 9.8 meters per second squared. |
| 100 | EMMA | 7:51.00 | +0.0 | 0.84 |  | -14.0 | 0 % | Not helping! | Not Helping. |
| 101 | JACK | 7:54.00 | +0.0 | 2.19 |  | -18.3 | 0 % | Why is my hand turning into pixels? | Why is my hand turning into pixels? |
| 102 | WILLIAM | 8:01.00 | +0.0 | 2.56 |  | -18.9 | **50 %** | Jack. You are round. | Jack, Dot, You Are Around. |
| 103 | JACK | 8:03.00 | **+17.8** | 0.91 |  | -16.5 | 0 % | You are round! | You Are Round. |
| 104 | EMMA | 8:06.00 | +0.0 | 2.98 |  | -17.0 | 0 % | We do not have arms. Why do we not have arms? | We do not have arms. Why do we not have arms? |
| 105 | JACK | 8:11.00 | +0.0 | 2.34 |  | -18.1 | 0 % | Okay. This is kind of awesome. | Okay, This Is Kind Of Awesome. |
| 106 | EMMA | 8:15.00 | +0.0 | 0.64 |  | -16.0 | 0 % | Jack! | Jack! |
| 107 | WILLIAM | 8:17.00 | +0.0 | 2.71 |  | -16.1 | 0 % | Ground! Ground, ground, ground! | Ground, Ground, Ground, Ground, |
| 108 | JACK | 8:26.00 | +0.0 | 4.86 |  | -19.9 | **11 %** | Ow. Everything hurts. Do I still have an everything? | Ow, Ow, Everything Hurts, Do I Still Have An Everything? |
| 109 | WILLIAM | 8:30.00 | **+25.0** | 1.23 |  | -17.1 | **20 %** | We appear to be gims. | We appear to be gins. |
| 110 | EMMA | 8:33.00 | +0.0 | 0.84 |  | -15.1 | 0 % | Where are we? | Where are we? |
| 111 | PA | 8:36.00 | +0.0 | 4.73 |  | -18.7 | 0 % | Last game closed. All gims, clock out. Have a good night, Gimtopia. | Last game closed. All gims clock out. Have a good night, Gimtopia. |
| 112 | JACK | 8:45.00 | +0.0 | 0.40 |  | -15.3 | 0 % | Hide! | Hide. |
| 113 | EMMA | 8:51.00 | +0.0 | 2.05 |  | -18.3 | 0 % | They are real. They are all real. | They are real. They are all real. |
| 114 | WILLIAM | 8:54.00 | +0.0 | 0.97 |  | -15.8 | 0 % | And they are going home. | And They Are Going Home. |
| 115 | JACK | 8:57.00 | +0.0 | 0.91 |  | -15.6 | 0 % | Where is home? | Where is Home? |
