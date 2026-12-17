"""Re-voice the lines of an episode that failed their checks (word error > 10 %, unbelievable length, or too long for the slot).
    /home/user/vtts/bin/python gk_revoice.py N [N ...]
Reads epN/audio/voicesN/takes.json (written by gk_voice_xtts.py) and runs gk_voice_xtts.py again for just those lines
(new takes, new seeds). A line that still fails after that needs its text changed in gk_voice_xtts.SAY or a different voice."""
import os, sys, json, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); M = os.path.dirname(HERE)
for ep in sys.argv[1:]:
    A = os.path.join(M, "ep" + ep, "audio"); V = os.path.join(A, "voices" + ep); tj = os.path.join(V, "takes.json")
    if not os.path.isfile(tj): print("episode", ep, ": no takes.json, run gk_voice_xtts.py first"); continue
    log = json.load(open(tj)); bad = sorted(int(k) for k, r in log.items() if r["wer"] > 0.10 or not r["pace_ok"] or not r["fit_ok"])
    print("episode", ep, "failing lines:", bad)
    if bad: subprocess.run([sys.executable, os.path.join(HERE, "gk_voice_xtts.py"), os.path.join(M, "out", "ep%s_cues.json" % ep), V, "--only", ",".join(map(str, bad))], check=False)
