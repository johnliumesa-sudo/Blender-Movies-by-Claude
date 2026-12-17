"""Story changes of 2026-12-15, applied to the voice scripts only (film not rebuilt).
Reads epN/audio/voice_script_epN.md, writes script_v2/voice_script_epN.md."""
import re
M = "/home/user/gimkit_movie"
CH = {
1: {36: ("TYLER", "Benson. A word. Alone."),
    37: ("TYLER", "I filmed you this morning. Practising how to say hi to Emma. To a locker."),
    38: ("JACK", "Delete that."),
    39: ("TYLER", "Lab twelve. Ortiz is building something in there. Get me a photo. Tonight."),
    40: ("JACK", "The sign says keep out."),
    41: ("TYLER", "A photo by tomorrow. Or the whole school watches the locker video. Starting with Emma."),
    42: ("JACK", "...Fine. Tonight."),
    43: ("EMMA", "Jack? You look sick. What did Tyler want?"),
    44: ("WILLIAM", "Lab twelve. I can tell by his face. And I am coming too, apparently.")},
2: {40: ("JACK", "I have... three."),
    41: ("COINZ", "Three energy. And four hundred gimcoins! Coins buy pets and hats. Boots are energy."),
    42: ("WILLIAM", "Only Jack has an account. Emma and I joined as guests. No coins."),
    43: ("EMMA", "Three energy. What happens when it hits zero?"),
    47: ("SPROCKET", "His energy is at two! When did you last eat?"),
    78: ("WILLIAM", "We have four energy. Between the three of us.")},
3: {12: ("DOT", "Jack only has six! I checked!"),
    59: ("POPS", "See the day counter in the plaza? When it says Friday, the server sleeps."),
    113: ("MAYOR", "The Bolt Dash! Up the old Don't Look Down map! First to the summit!"),
    114: ("FLAG", "Winner gets fifty energy. Every jump costs energy. So do not look down."),
    116: ("EMMA", "Jack, you have jumped once. This morning. Into a wall."),
    118: ("JACK", "You? You climb like a calculator."),
    119: ("FLAG", "Ready! Set! Climb!"),
    120: ("JACK", "See you at the summit, slowpoke!"),
    121: ("WILLIAM", "You are jumping at everything. I am counting platforms."),
    122: ("JACK", "Who put a gap there?"),
    123: ("EMMA", "Jack is out of energy halfway up! William saved his!"),
    125: ("WILLIAM", "That is budgeting!"),
    126: ("FLAG", "Summit! The one with the glasses!"),
    127: ("JACK", "Rematch. No energy cost. Just jumping."),
    128: ("WILLIAM", "Everything costs energy, Jack.")},
5: {54: ("JACK", "I have gimcoins. Four hundred."),
    55: ("COINZ", "Coins are for pets and hats, kid. Gear is energy. How much you got?"),
    56: ("WILLIAM", "Nine. Between the three of us."),
    62: ("WILLIAM", "Total energy: nine."),
    85: ("EMMA", "Gallery pets. A hundred of them, past the gate. Sprocket said."),
    123: ("SPROCKET", "Beyond here the maps are half loaded. The Pet Gallery first. Then fog.")},
7: {36: ("JACK", "No. I did not mean... He made me go in!")},
6: {2: ("SPROCKET", "The Pet Gallery. Every pet in the game. One hundred of them."),
    3: ("EMMA", "One hundred. On shelves. Up to the ceiling."),
    4: ("WILLIAM", "Ten rows of ten. I counted. Twice."),
    5: ("SPROCKET", "Nobody goes past the gate without a pet. Pick one each."),
    6: ("WILLIAM", "There is a price on every shelf. In gimcoins."),
    7: ("JACK", "Gimcoins? I have gimcoins! Four hundred!"),
    8: ("EMMA", "Jack is the only one with an account. So Jack is buying."),
    9: ("SPROCKET", "Row three. The Finx. Fastest scout in the gallery."),
    10: ("JACK", "It is sniffing everybody through the glass."),
    12: ("EMMA", "Hi. Hi there. I pick this one. If that is okay, Jack."),
    13: ("SPROCKET", "One hundred coins. And look. It picked her right back."),
    14: ("JACK", "Dragon! Tiny dragon! Top shelf! Is it a dragon?"),
    15: ("SPROCKET", "Dagon. One hundred and fifty. Do not make it nervous."),
    18: ("JACK", "It sneezed fire on me! Sold!"),
    20: ("WILLIAM", "I am comparing all one hundred by stats per coin—"),
    21: ("WILLIAM", "Ow. Shelf corner. Mathematically unlucky."),
    23: ("SPROCKET", "An axolotl. They heal. One hundred and fifty."),
    24: ("WILLIAM", "It does not hurt anymore. This one. Thank you, small pink doctor."),
    25: ("JACK", "That is four hundred. Every coin I ever saved. Worth it.")},
}
SCENES = {(1, "lunch_dare"): "lunch_threat", (6, "halfmap"): "gallery", (6, "rustle"): "prices", (2, "nana"): "quill"}
n_changed = 0
for n in range(1, 10):
    out = []
    for ln in open(f"{M}/ep{n}/audio/voice_script_ep{n}.md").read().split("\n"):
        m = re.match(r"\| (\d+) \| ([\d:]+) \| (.+?) \| (.*) \|\s*$", ln)
        if m and int(m.group(1)) in CH.get(n, {}):
            v, t = CH[n][int(m.group(1))]; ln = f"| {m.group(1)} | {m.group(2)} | {v} | {t} |"; n_changed += 1
        m = re.match(r"### (\S+)(\s+.*)", ln)
        if m and (n, m.group(1)) in SCENES: ln = f"### {SCENES[(n, m.group(1))]}{m.group(2)}"
        ln = ln.replace("Nana Gloop", "Grandma Quill").replace("| NANA |", "| QUILL |")
        ln = re.sub(r"\bNana\b", "Grandma", ln)
        out.append(ln)
    txt = "\n".join(out).replace("voice script", "voice script (v2, story changes of 15 Dec 2026)", 1)
    open(f"{M}/script_v2/voice_script_ep{n}.md", "w").write(txt)
print("changed lines", n_changed)
