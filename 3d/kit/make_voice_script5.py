"""Writes voice_script5.md from the shot table in film5.py and the VOICE tables in the film5_shots.py."""
import ast
import collections
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "film5.py")).read()
table = src[src.index("SHOTS = ["):src.index("# SHOTS-TABLE-END")]
shots = [(m.group(1), int(m.group(2)), m.group(3)) for m in re.finditer(r'\("(\w+)", (\d+), "(\w+)", None\)', table)]
total = sum(s[1] for s in shots)


def literal(path, name):
    for node in ast.parse(open(path).read()).body:
        if isinstance(node, ast.Assign) and any(getattr(t, "id", None) == name for t in node.targets):
            return ast.literal_eval(node.value)
    return {}


LINES = {}
for act in sorted({s[2] for s in shots}):
    if os.path.isfile(os.path.join(HERE, act + ".py")):
        LINES.update(literal(os.path.join(HERE, act + ".py"), "VOICE"))

SCENES = {"cold_open": "Scene 1 - The Golden Pan", "tapas": "Scene 2 - The team", "stakeout": "Scene 3 - The clue", "fiesta": "Scene 4 - The fiesta",
          "bull_run": "Scene 5 - The bulls", "road": "Scene 6 - La Mancha", "ambush": "Scene 7 - The balloon",
          "return": "Scene 8 - Home, medals, stinger and credits"}
VOICES = [
    ("NARRATOR", "Tells the story", "Calm documentary voice, completely serious."),
    ("DOG", "Our turkey, secret agent", "Whispery action hero. Confident, rarely right."),
    ("INES", "Agent Ines, Iberian lynx, flamenco dancer", "Cool, quick, Spanish accent. Never misses a beat."),
    ("TORO", "Don Toro, retired matador bull", "Deep, slow, old-world charm. A legend, and he knows it."),
    ("BUITRE", "El Buitre, vulture art thief", "Silky, theatrical villain. Rolls his Rs."),
    ("MAGPIE", "Las Urracas, magpie henchmen", "Squeaky, greedy, easily distracted by anything shiny."),
]
clock = lambda s: f"{int(round(s)) // 60}:{int(round(s)) % 60:02d}"
out, counts, number, start = [], collections.Counter(), 0, 0
missing = [n for n, _, _ in shots if n not in LINES]
for index, (name, secs, _) in enumerate(shots):
    if name in SCENES:
        out.append(f"\n---\n\n## {SCENES[name]}\n")
    title, lines = LINES.get(name, (name, []))
    out.append(f"### Shot {index + 1} · {title} · {clock(start)}-{clock(start + secs)}\n")
    out.append("| # | Time | Voice | Line |\n|---|---|---|---|")
    for t, voice, text in sorted(lines):
        if not 0 <= t < secs:
            continue
        number += 1
        counts[voice] += 1
        out.append(f"| {number:03d} | {clock(start + t)} | {voice} | {text} |")
    out.append("")
    start += secs
known = {v[0] for v in VOICES}
extra = sorted(v for v in counts if v not in known and v != "SFX")
head = f"""# SECRET AGENT TURKEY 5: THE PAELLA PROTOCOL - Voice Script

Directed by Aaron Liu · Running time {total // 60}:{total % 60:02d} · {len(shots)} shots

On-screen captions are limited to character name tags, the title and the credits,
so every line below is meant to be heard.

- **Time** is where the line starts in the finished film (minutes:seconds).
- Record each line as its own clip, named by its number (`014_narrator.wav`).
- *(Italics in brackets)* are acting notes, not words to say.
- **SFX** rows are sound effects. They are already in `audio/soundtrack5.wav`; the rows tell you what is happening so the voices can play against it.

## Voices

| Voice | Who they are | How they sound |
|---|---|---|
""" + "\n".join(f"| **{v}** | {who} | {how} |" for v, who, how in VOICES if counts[v]) + "".join(
    f"\n| **{v}** | One-off | As the line suggests. |" for v in extra) + """

If you only record one voice, record the NARRATOR; the story still works.
"""
order = sorted((v for v in counts if v != "SFX"), key=lambda v: -counts[v])
tail = ["\n---\n\n## Line counts\n", "| Voice | Lines |\n|---|---|"] + [f"| {v} | {counts[v]} |" for v in order] + [f"| SFX cues | {counts['SFX']} |", ""]
open(os.path.join(HERE, "voice_script5.md"), "w").write(head + "\n".join(out) + "\n".join(tail))
print(len(shots), "shots,", number, "cues", dict(counts), "| shots without lines:", missing)
