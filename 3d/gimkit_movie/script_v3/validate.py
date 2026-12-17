"""Check a v3 voice script: format, scene continuity, 9:00 total, speakable timing. usage: validate.py N"""
import re, sys
n = int(sys.argv[1]); p = f"/home/user/gimkit_movie/script_v3/voice_script_ep{n}.md"
def sec(s): m, x = s.split(":"); return int(m) * 60 + int(x)
errs = []; scenes = []; lines = []
for ln in open(p).read().split("\n"):
    m = re.match(r"### (\S+)\s+(\d+:\d\d) - (\d+:\d\d)\s*$", ln)
    if m: scenes.append((m.group(1), sec(m.group(2)), sec(m.group(3)))); continue
    m = re.match(r"\| (\d{3}) \| (\d+:\d\d) \| ([A-Z0-9_]+) \| (.+) \|\s*$", ln)
    if m:
        if not scenes: errs.append("line before first scene: " + ln[:40]); continue
        lines.append((int(m.group(1)), sec(m.group(2)), m.group(3), m.group(4), scenes[-1]))
    elif ln.startswith("| ") and re.match(r"\| \d", ln): errs.append("bad row: " + ln[:60])
if not scenes: errs.append("no scenes")
else:
    if scenes[0][1] != (60 if n == 1 else 0): errs.append(f"first scene starts {scenes[0][1]}s")
    if scenes[-1][2] != 540: errs.append(f"last scene ends {scenes[-1][2]}s, not 540")
    for a, b in zip(scenes, scenes[1:]):
        if a[2] != b[1]: errs.append(f"gap/overlap between {a[0]} and {b[0]}")
    if not 14 <= len(scenes) <= 24: errs.append(f"{len(scenes)} scenes (want 14-24)")
if not 105 <= len(lines) <= 130: errs.append(f"{len(lines)} lines (want 105-130)")
for i, (k, t, v, txt, sc) in enumerate(lines):
    if k != i + 1: errs.append(f"numbering at {k}"); break
    if not sc[1] <= t < sc[2]: errs.append(f"line {k} at {t}s outside scene {sc[0]}")
    need = len(txt.split()) / 2.6 + 0.5
    nxt = lines[i + 1][1] if i + 1 < len(lines) else 540
    if nxt - t < need - 0.6: errs.append(f"line {k} needs {need:.1f}s, has {nxt - t}s: {txt[:40]}")
    if re.search(r"\b[A-Z]{4,}\b", txt): errs.append(f"line {k} has ALL CAPS word")
    if "*" in txt or "(" in txt: errs.append(f"line {k} has stage direction/markup")
if re.search(r"\bNana\b|Gloop", open(p).read()): errs.append("old name Nana/Gloop present")
print(f"ep{n}: {len(scenes)} scenes, {len(lines)} lines, {len(errs)} problems"); [print("  -", e) for e in errs[:40]]
