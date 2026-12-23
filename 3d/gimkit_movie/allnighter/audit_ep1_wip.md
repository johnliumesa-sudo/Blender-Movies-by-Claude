# Audio audit - episode 1 (new mix)

WIP. This measures the new episode 1 mix, which is NOT in the repo; the `ep1_mix.flac` and `ep1_sched.json` in ep1/audio are still the old cut. The `*_wip.json` files in ep1/audio belong to the new mix.

Mix: `ep1_mix.flac`, 540.0 s, 44100 Hz. Lines: 115. Voice stem: yes. Beds measured from: clean bed files. Speech-to-text: small.en (local).

| Check | Measured | Limit | Result |
|---|---|---|---|
| a. lines with word error > 10 % | 2 of 115 (mean WER 0.4 %) | 0 | **FAIL** |
| b. lines starting > 2 frames from cue | 0 (worst +0.0 frames) | 0 | PASS |
| b. lines overlapping the next line | 0 (worst 0.00 s) | 0 | PASS |
| c. integrated loudness | -16.1 LUFS | -16 +-1 | PASS |
| c. lines more than 3 dB from the median line (-14.6 LUFS) | 0 (range -16.1 .. -13.8); 0 too short to measure | 0 | PASS |
| d. true peak | -1.31 dBTP | <= -1 | PASS |
| d. clipped samples | 0 at full scale, 0 flat-topped | 0 | PASS |
| e. silences longer than 6 s (below -50 dBFS) | 0  | 0 | PASS |
| f. bed pairs that match (similarity >= 0.60) | 0 of 78 pairs (highest 0.33) | 0 | PASS |
| f. beds built by the same cue function | none | none | PASS |
| f. beds that loop (half or more of their 8 s windows recur exactly) | 0 | 0 | PASS |
| seconds of film with no music bed | 0 of 540 | - | info |

## Music beds

| # | Cue | Shots | Start | Length | Looping windows | Best self-match | Brightness (Hz) | Onset activity |
|---|---|---|---|---|---|---|---|---|
| 0 | main | crane_school .. credits_lab | 0:00 | 60 s | 0 % | 0.89 | 1068 | 8.0 |
| 1 | jack | arrival .. class_start | 1:00 | 58 s | 0 % | 0.86 | 777 | 6.9 |
| 2 | arcade | game_cut1 .. game_cut1 | 1:58 | 18 s | 0 % | 0.00 | 834 | 7.6 |
| 3 | william | class_play .. class_play | 2:16 | 28 s | 0 % | 0.67 | 840 | 4.0 |
| 4 | arcade2 | game_cut2 .. game_cut2 | 2:44 | 16 s | 0 % | 0.00 | 828 | 8.0 |
| 5 | emma | class_end .. class_end | 3:00 | 20 s | 0 % | 0.53 | 1167 | 3.6 |
| 6 | tyler | lunch_dare .. lunch_dare | 3:20 | 30 s | 0 % | 0.53 | 533 | 4.2 |
| 7 | wonder | afternoon .. afternoon | 3:50 | 14 s | 0 % | 0.00 | 1888 | 4.2 |
| 8 | sneaky | dusk_ext .. lab_door | 4:04 | 62 s | 0 % | 0.88 | 856 | 5.6 |
| 9 | mystery | lab_reveal .. screen_peek | 5:06 | 88 s | 0 % | 0.87 | 903 | 3.4 |
| 10 | virus | button .. sucked | 6:34 | 68 s | 0 % | 0.63 | 717 | 3.3 |
| 11 | chase | tunnel .. tunnel | 7:42 | 40 s | 0 % | 0.70 | 1062 | 9.3 |
| 12 | town | landing .. landing | 8:22 | 38 s | 0 % | 0.34 | 819 | 4.2 |

Bed pairs, most alike first (1.00 = the same recording; any time offset and any key tried):

| Beds | Similarity | Flag |
|---|---|---|
| 9 mystery / 10 virus | 0.33 |  |
| 0 main / 1 jack | 0.33 |  |
| 1 jack / 9 mystery | 0.32 |  |
| 0 main / 7 wonder | 0.32 |  |
| 5 emma / 9 mystery | 0.32 |  |
| 5 emma / 10 virus | 0.31 |  |
| 0 main / 9 mystery | 0.30 |  |
| 0 main / 6 tyler | 0.30 |  |
| 3 william / 9 mystery | 0.29 |  |
| 0 main / 8 sneaky | 0.28 |  |
| 1 jack / 7 wonder | 0.28 |  |
| 0 main / 12 town | 0.28 |  |

## Lines

Start = where the mix put the line; frames = start minus cue at 24 fps; onset = first sound measured in the voice stem. Faults in bold.

| # | Voice | Cue | Frames off | Onset off | Length | Overlap | LUFS | WER | Script | Heard |
|---|---|---|---|---|---|---|---|---|---|---|
| 001 | WILLIAM | 1:02.00 | +0.0 | +0.0 | 0.99 |  | -15.7 | 0 % | Jack! Pole! | Jack, Poll, |
| 002 | JACK | 1:06.00 | +0.0 | +0.2 | 2.44 |  | -15.3 | 0 % | Ow. I had a twelve answer streak going. | Ow, I had a 12 answer streak going. |
| 003 | WILLIAM | 1:09.00 | +0.0 | +0.0 | 2.03 |  | -14.1 | 0 % | You play Gimkit on the walk to school? | You play Gimkit on the walk to school. |
| 004 | JACK | 1:12.00 | +0.0 | +0.0 | 2.15 |  | -15.6 | 0 % | The leaderboard doesn't climb itself, William. | The leaderboard doesn't climb itself, William. |
| 005 | WILLIAM | 1:17.00 | +0.0 | +0.0 | 1.76 |  | -14.2 | 0 % | Did you study for the science quiz? | Did You Study For The Science Quiz? |
| 006 | JACK | 1:19.00 | +0.0 | +0.2 | 2.52 |  | -15.0 | 0 % | It's a Gimkit quiz. I was born studying. | It's a Gimkit quiz. I was born studying. |
| 007 | EMMA | 1:23.00 | +0.0 | +0.0 | 1.06 |  | -15.1 | 0 % | Hi Jack. Hi William. | Hi, Jack, Hi, William. |
| 008 | JACK | 1:25.00 | +0.0 | +0.0 | 2.34 |  | -15.4 | 0 % | H-hi, Emma! Cool, um, backpack. | Hi, Emma, Cool, Umm, Backpack. |
| 009 | WILLIAM | 1:28.00 | +0.0 | +0.0 | 0.60 |  | -13.8 | 0 % | Smooth. | Smooth. |
| 010 | TYLER | 1:30.00 | +0.0 | +0.2 | 1.84 |  | -15.0 | 0 % | Move it, nerds. | Move it, nerds. |
| 011 | EMMA | 1:33.00 | +0.0 | +0.2 | 2.03 |  | -14.6 | 0 % | Ignore him. See you in class. | Ignore him. See you in class. |
| 012 | ORTIZ | 1:37.00 | +0.0 | +0.0 | 5.12 |  | -15.2 | 0 % | Laptops open, everyone. Today's review is a Gimkit game. | Laptops open. Everyone. Today's review is a gimkit game. |
| 013 | ORTIZ | 1:43.00 | +0.0 | +0.0 | 1.74 |  | -15.0 | **20 %** | Winner picks the Friday snack. | Winner picks the Friday Snap. |
| 014 | JACK | 1:46.00 | +0.0 | +0.2 | 0.88 |  | -15.5 | 0 % | It's snack time. | It's snack time. |
| 015 | WILLIAM | 1:48.00 | +0.0 | +0.0 | 1.20 |  | -14.0 | 0 % | You say that every week. | You say that every week. |
| 016 | ORTIZ | 1:50.00 | +0.0 | +0.2 | 3.70 |  | -15.2 | 0 % | The join code is on the board. Three, two, one, go! | The join code is on the board. Three, Two, One, Go! |
| 017 | QUIZ | 1:59.00 | +0.0 | +0.2 | 2.48 |  | -14.1 | 0 % | Question one! What gas do plants breathe in? | Question 1. What gas do plants breathe in? |
| 018 | QUIZ | 2:04.00 | +0.0 | +0.0 | 2.77 |  | -14.2 | 0 % | Correct! Plus one hundred energy! | Correct, Plus, One Hundred Energy, |
| 019 | JACK | 2:09.00 | +0.0 | +0.0 | 2.69 |  | -14.9 | 0 % | Speed upgrade. Buy. Buy. Buy. | Speed upgrade, Bye, Bye, Bye. |
| 020 | QUIZ | 2:13.00 | +0.0 | +0.0 | 1.34 |  | -14.0 | 0 % | Finx Queen takes the lead! | Finx Queen takes the lead. |
| 021 | JACK | 2:17.00 | +0.0 | +0.2 | 2.50 |  | -14.4 | 0 % | Who is Finx Queen? They are destroying me. | Who is Finx, Queen? They are destroying me. |
| 022 | WILLIAM | 2:21.00 | +0.0 | +0.0 | 1.97 |  | -14.9 | 0 % | Statistically, someone in this room. | Statistically, someone in this room. |
| 023 | EMMA | 2:24.00 | +0.0 | +0.0 | 1.55 |  | -13.9 | 0 % | Come on, come on. | Come On, Come On, |
| 024 | TYLER | 2:27.00 | +0.0 | +0.0 | 1.74 |  | -14.4 | 0 % | This game is for babies. | This game is for babies. |
| 025 | ORTIZ | 2:30.00 | +0.0 | +0.2 | 2.04 |  | -14.4 | 0 % | Tyler, you are in last place. | Tyler, You Are In Last Place. |
| 026 | JACK | 2:35.00 | +0.0 | +0.2 | 2.10 |  | -14.9 | 0 % | Okay. Double energy. All in. | Okay, Double Energy, All In. |
| 027 | WILLIAM | 2:39.00 | +0.0 | +0.2 | 1.56 |  | -15.4 | 0 % | That is a terrible investment. | That is a terrible investment. |
| 028 | QUIZ | 2:45.00 | +0.0 | +0.2 | 1.99 |  | -14.0 | 0 % | Final question! Winner takes all! | Final Question, Winner Takes All. |
| 029 | QUIZ | 2:53.00 | +0.0 | +0.0 | 1.44 |  | -13.9 | 0 % | Finx Queen wins! | Finx Queen Wins, |
| 030 | ORTIZ | 3:01.00 | +0.0 | +0.2 | 2.65 |  | -15.0 | 0 % | And the winner is, Finx Queen! Emma Parker! | And the winner is, Finx Queen, Emma Parker. |
| 031 | JACK | 3:05.00 | +0.0 | +0.2 | 1.14 |  | -14.3 | 0 % | Emma is Finx Queen? | Emma is Finx, Queen. |
| 032 | EMMA | 3:08.00 | +0.0 | +0.2 | 2.36 |  | -14.6 | 0 % | Good game, Jack. You almost had me. | Good Game, Jack, You Almost Had Me. |
| 033 | JACK | 3:11.00 | +0.0 | +0.2 | 1.73 |  | -15.8 | 0 % | I, yeah. Almost. | I, Yeah, Almost, |
| 034 | WILLIAM | 3:13.00 | +0.0 | +0.0 | 1.58 |  | -14.6 | **12 %** | He will think about that for a week. | You will think about that for a week. |
| 035 | ORTIZ | 3:16.00 | +0.0 | +0.0 | 4.30 |  | -14.8 | 0 % | One more thing. Lab twelve is off limits. Do not go in there. | One More Thing, Lab 12 Is Off Limits, Do Not Go In There, |
| 036 | JACK | 3:21.00 | +0.0 | +0.0 | 2.30 |  | -15.8 | 0 % | Lab twelve. Why is it off limits? | Lab 12. Why is it off limits? |
| 037 | WILLIAM | 3:24.00 | +0.0 | +0.0 | 1.72 |  | -15.1 | 0 % | Because of the sign that says keep out. | Because of the sign that says, Keep Out. |
| 038 | EMMA | 3:28.00 | +0.0 | +0.2 | 3.40 |  | -14.7 | 0 % | I heard Ms. Ortiz is building something in there. For the game. | I heard Ms. Ortiz is building something in there, for the game. |
| 039 | TYLER | 3:32.00 | +0.0 | +0.0 | 2.90 |  | -14.9 | 0 % | Bet you are too chicken to look. | Bet, You Are, Two, Chicken, To, Look, |
| 040 | JACK | 3:35.00 | +0.0 | +0.2 | 0.69 |  | -14.5 | 0 % | Am not. | Am Not, |
| 041 | TYLER | 3:37.00 | +0.0 | +0.0 | 5.86 |  | -15.2 | 0 % | Then go in. Tonight, after science club. Or you are a chicken forever. | Then, Go In, Tonight After Science Club, Or, You Are A Chicken Forever. |
| 042 | EMMA | 3:43.00 | +0.0 | +0.0 | 0.90 |  | -15.8 | 0 % | Jack, don't. | Jack, Don't. |
| 043 | JACK | 3:44.00 | +0.0 | +0.0 | 0.66 |  | -13.8 | 0 % | Deal. | Deal, |
| 044 | WILLIAM | 3:46.00 | +0.0 | +0.0 | 1.85 |  | -14.4 | 0 % | Why do I already know I am coming too. | Why do I already know I am coming, too? |
| 045 | ORTIZ | 3:51.00 | +0.0 | +0.0 | 6.13 |  | -15.0 | 0 % | Yes, the link is stable. No, I have not tested it with a person. I'm not crazy. | Yes, the link is stable. No, I have not tested it with a person. I'm not crazy. |
| 046 | JACK | 4:02.00 | +0.0 | +0.0 | 0.77 |  | -15.0 | 0 % | She's gone. | She's Gone. |
| 047 | TYLER | 4:07.00 | +0.0 | +0.0 | 1.89 |  | -14.3 | 0 % | No way they actually do it. | No way they actually do it. |
| 048 | WILLIAM | 4:18.00 | +0.0 | +0.0 | 1.90 |  | -14.5 | 0 % | This is breaking at least four rules. | This is breaking at least four rules. |
| 049 | EMMA | 4:22.00 | +0.0 | +0.2 | 1.55 |  | -15.3 | 0 % | Five. I counted. | Five, I Counted, |
| 050 | JACK | 4:25.00 | +0.0 | +0.0 | 0.44 |  | -13.8 | 0 % | Shh! | Shh. |
| 051 | JACK | 4:33.00 | +0.0 | +0.0 | 1.78 |  | -14.2 | 0 % | Nobody heard. Keep going. | Nobody Heard, Keep Going. |
| 052 | EMMA | 4:38.00 | +0.0 | +0.2 | 0.92 |  | -14.6 | 0 % | Why did I come? | Why did I come? |
| 053 | WILLIAM | 4:40.00 | +0.0 | +0.2 | 2.25 |  | -14.5 | 0 % | Because you are curious. Same as us. | Because you are curious, same as us. |
| 054 | JACK | 4:47.00 | +0.0 | +0.0 | 1.80 |  | -15.2 | 0 % | Locked. It has a keypad. | Locked, It Has A Keypad, |
| 055 | WILLIAM | 4:49.00 | +0.0 | +0.2 | 5.43 |  | -15.2 | 6 % | Four digits. Ten thousand combinations. At two seconds each, that is five and a half hours. | Four digits, ten thousand combinations, At two seconds each, that is five and a half hour. |
| 056 | EMMA | 4:56.00 | +0.0 | +0.2 | 4.88 |  | -15.1 | 0 % | Or it is her join code from class. Four, eight, two, nine. | Or, it is her join code from Class 4-8-2-9. |
| 057 | JACK | 5:01.00 | +0.0 | -0.0 | 1.11 |  | -13.8 | 0 % | You remembered that? | You remembered that? |
| 058 | EMMA | 5:03.00 | +0.0 | +0.2 | 1.56 |  | -14.3 | 0 % | Finx Queen remembers everything. | Finx Queen Remembers Everything. |
| 059 | JACK | 5:08.00 | +0.0 | +0.0 | 0.54 |  | -14.3 | 0 % | Whoa. | Woah! |
| 060 | WILLIAM | 5:11.00 | +0.0 | +0.0 | 3.23 |  | -14.3 | 0 % | Project Gimtopia. Full immersion server link. | Project Gintopia, Full Immersion Server Link. |
| 061 | EMMA | 5:16.00 | +0.0 | +0.0 | 3.30 |  | -14.5 | 0 % | She is connecting something to the game server. | She is, Connecting Something To The Game Server. |
| 062 | JACK | 5:24.00 | +0.0 | +0.2 | 0.86 |  | -14.5 | 0 % | It is a portal. | It is a portal. |
| 063 | WILLIAM | 5:26.00 | +0.0 | +0.2 | 1.57 |  | -13.9 | 0 % | It is a ring with lights on it. | It is a ring with lights on it. |
| 064 | EMMA | 5:29.00 | +0.0 | +0.2 | 2.47 |  | -14.7 | 0 % | There is a note. Do not press link. | There is a note. Do not press link. |
| 065 | JACK | 5:33.00 | +0.0 | +0.2 | 1.36 |  | -14.4 | 0 % | I was not going to press it. | I Was Not Going To Press It. |
| 066 | WILLIAM | 5:35.00 | +0.0 | +0.2 | 2.02 |  | -14.8 | 0 % | You were absolutely going to press it. | You were absolutely going to press it. |
| 067 | JACK | 5:40.00 | +0.0 | +0.0 | 0.84 |  | -14.1 | 0 % | It's my mom. | It's My Mom. |
| 068 | MOM | 5:42.00 | +0.0 | +0.0 | 3.40 |  | -15.1 | 0 % | Jack Benson, where are you? Home by nine. | Jack Benson, Where Are You? Home by 9. |
| 069 | JACK | 5:47.00 | +0.0 | +0.0 | 2.11 |  | -14.8 | 0 % | Science club ran late! Love you, bye! | Science Club Ran Late, Love You, Bye. |
| 070 | EMMA | 5:50.00 | +0.0 | +0.2 | 2.09 |  | -14.2 | 0 % | You are a terrible liar. | You Are A Terrible Liar! |
| 071 | WILLIAM | 5:53.00 | +0.0 | +0.2 | 2.61 |  | -14.5 | 0 % | The console is already on. It is just asleep. | The console is already on. It is just asleep. |
| 072 | EMMA | 5:59.00 | +0.0 | +0.2 | 1.42 |  | -14.7 | 0 % | William, do not touch. | William, Do Not Touch. |
| 073 | WILLIAM | 6:01.00 | +0.0 | +0.2 | 1.07 |  | -14.4 | 0 % | I am only looking. | I'm Only Looking. |
| 074 | JACK | 6:05.00 | +0.0 | +0.2 | 0.96 |  | -14.1 | 0 % | Look at the screens. | Look at the screens. |
| 075 | EMMA | 6:08.00 | +0.0 | +0.0 | 3.23 |  | -14.8 | 0 % | Those are gims. They are walking around. With nobody playing. | Those are gims. They are walking around, with nobody playing. |
| 076 | WILLIAM | 6:14.00 | +0.0 | +0.2 | 2.74 |  | -15.0 | 0 % | That is not possible. Nobody is logged in. | That is not possible. Nobody is logged in. |
| 077 | CHEF | 6:20.00 | +0.0 | +0.0 | 0.90 |  | -14.7 | 0 % | Long shift. | Long Shift. |
| 078 | COINZ | 6:22.00 | +0.0 | +0.0 | 3.42 |  | -15.2 | 0 % | Tell me about it. Three hundred questions about photosynthesis. | Tell me about it. 300 questions about photosynthesis. |
| 079 | DOT | 6:28.00 | +0.0 | +0.0 | 1.97 |  | -14.7 | 0 % | Mama? Is somebody watching us? | Mama, is somebody watching us? |
| 080 | JACK | 6:35.00 | +0.0 | +0.0 | 1.28 |  | -15.2 | 0 % | They are alive in there. | They are alive in there. |
| 081 | EMMA | 6:38.00 | +0.0 | +0.2 | 1.70 |  | -15.0 | 0 % | We should go. Right now. | We Should Go. Right Now. |
| 082 | JACK | 6:41.00 | +0.0 | +0.2 | 1.55 |  | -15.7 | 0 % | Yeah. Okay. Going. | Yeah, okay, going. |
| 083 | TYLER | 6:46.00 | +0.0 | +0.0 | 0.97 |  | -16.0 | 0 % | Boo! | Boo, |
| 084 | JACK | 6:49.00 | +0.0 | +0.2 | 1.59 |  | -14.5 | 0 % | I did not mean to! | I Did Not Mean To. |
| 085 | SYSTEM | 6:51.00 | +0.0 | +0.2 | 1.22 |  | -14.2 | 0 % | Link engaged. | Link Engaged. |
| 086 | WILLIAM | 6:54.00 | +0.0 | +0.0 | 0.67 |  | -14.1 | 0 % | Jack! | Jack, |
| 087 | TYLER | 7:00.00 | +0.0 | +0.2 | 0.82 |  | -15.2 | 0 % | I'm out! | I'm out. |
| 088 | EMMA | 7:03.00 | +0.0 | +0.2 | 0.79 |  | -13.9 | 0 % | Turn it off! | Turn it off. |
| 089 | WILLIAM | 7:05.00 | +0.0 | +0.2 | 2.22 |  | -14.4 | 0 % | I am trying! It will not cancel! | I Am Trying, It Will Not Cancel. |
| 090 | SYSTEM | 7:10.00 | +0.0 | +0.0 | 2.30 |  | -14.2 | 0 % | Warning. Unknown data in the link. | Warning. Unknown data in the link. |
| 091 | JACK | 7:14.00 | +0.0 | +0.2 | 1.04 |  | -14.5 | 0 % | It is pulling us in! | It is pulling us in. |
| 092 | EMMA | 7:18.00 | +0.0 | +0.0 | 0.96 |  | -14.7 | 0 % | Hold on to something! | Hold on to something. |
| 093 | WILLIAM | 7:21.00 | +0.0 | +0.0 | 1.59 |  | -14.3 | 0 % | Something is not holding on to me! | Something is not holding on to me. |
| 094 | WILLIAM | 7:25.00 | +0.0 | +0.2 | 0.52 |  | -13.8 | 0 % | Aaaah! | Ah. |
| 095 | EMMA | 7:29.00 | +0.0 | +0.0 | 0.55 |  | -13.9 | 0 % | Jack! | Jack, |
| 096 | JACK | 7:32.00 | +0.0 | +0.2 | 1.34 |  | -14.5 | 0 % | Emma! William! | Emma, William, |
| 097 | JACK | 7:35.00 | +0.0 | +0.0 | 1.97 |  | -14.3 | 0 % | My mom is going to be so mad! | My mom is going to be so mad. |
| 098 | JACK | 7:43.00 | +0.0 | +0.5 | 0.77 |  | -14.8 | 0 % | Aaaaah! | Aaaah, |
| 099 | WILLIAM | 7:46.00 | +0.0 | +0.0 | 3.08 |  | -14.5 | 9 % | We are accelerating at nine point eight meters per second squared! | We are accelerating at 9.8 meters per second squared. |
| 100 | EMMA | 7:51.00 | +0.0 | +0.2 | 0.83 |  | -14.7 | 0 % | Not helping! | Not Helping. |
| 101 | JACK | 7:54.00 | +0.0 | +0.0 | 1.77 |  | -15.1 | 0 % | Why is my hand turning into pixels? | Why is my hand turning into pixels? |
| 102 | WILLIAM | 8:01.00 | +0.0 | +0.0 | 1.63 |  | -14.4 | 0 % | Jack. You are round. | Jack, You Are Round. |
| 103 | JACK | 8:03.00 | +0.0 | -0.0 | 0.89 |  | -14.4 | 0 % | You are round! | You Are Round. |
| 104 | EMMA | 8:06.00 | +0.0 | +0.0 | 2.99 |  | -14.5 | 0 % | We do not have arms. Why do we not have arms? | We do not have arms. Why do we not have arms? |
| 105 | JACK | 8:11.00 | +0.0 | +0.2 | 2.14 |  | -14.4 | 0 % | Okay. This is kind of awesome. | Okay, this is kind of awesome. |
| 106 | EMMA | 8:15.00 | +0.0 | +0.2 | 0.67 |  | -14.0 | 0 % | Jack! | Jack, |
| 107 | WILLIAM | 8:17.00 | +0.0 | +0.0 | 2.42 |  | -15.2 | 0 % | Ground! Ground, ground, ground! | Ground, ground, ground, ground. |
| 108 | JACK | 8:26.00 | +0.0 | +0.2 | 3.10 |  | -15.2 | 0 % | Ow. Everything hurts. Do I still have an everything? | Ow, Everything Hurts, Do I Still Have An Everything? |
| 109 | WILLIAM | 8:30.00 | +0.0 | +0.0 | 1.34 |  | -14.7 | 0 % | We appear to be gims. | We appear to be gims. |
| 110 | EMMA | 8:33.00 | +0.0 | +0.2 | 0.93 |  | -14.4 | 0 % | Where are we? | Where are we? |
| 111 | PA | 8:36.00 | +0.0 | +0.0 | 4.11 |  | -15.1 | 0 % | Last game closed. All gims, clock out. Have a good night, Gimtopia. | Last game closed. All gims clock out. Have a good night, Gimtopia. |
| 112 | JACK | 8:45.00 | +0.0 | +0.0 | 0.61 |  | -16.1 | 0 % | Hide! | Hide, |
| 113 | EMMA | 8:51.00 | +0.0 | +0.2 | 2.27 |  | -14.9 | 0 % | They are real. They are all real. | They are real. They are all real. |
| 114 | WILLIAM | 8:54.00 | +0.0 | +0.2 | 1.09 |  | -14.4 | 0 % | And they are going home. | And They Are Going Home. |
| 115 | JACK | 8:57.00 | +0.0 | +0.2 | 0.71 |  | -14.0 | 0 % | Where is home? | Where is Home? |
