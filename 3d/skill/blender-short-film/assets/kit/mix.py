"""mix.py - lay the voice clips on the soundtrack at their real lengths and write the schedule the film follows.
    python mix.py out.cues.json        reads <out>_audio/soundtrack.wav and voices/NNN_*.wav -> mix.wav, sched.json
Lines keep their order and never overlap. A line that would run past its shot is slid earlier; only if the shot is
truly over-full are its lines sped up (at most 1.4x), and as a last resort the tail of the final line is faded out.
Run film.py again afterwards: it packs mix.wav and times mouths and camera cuts from sched.json."""
import sys, os, json, glob, wave, subprocess
import numpy as np
cues = json.load(open(sys.argv[1])); A = sys.argv[1][:-len(".cues.json")] + "_audio"; RATE = 44100
with wave.open(os.path.join(A, "soundtrack.wav")) as f: RATE = f.getframerate(); bed = np.frombuffer(f.readframes(f.getnframes()), dtype=np.int16).astype(np.float64) / 32768
def rd(p):
    with wave.open(p) as f: return np.frombuffer(f.readframes(f.getnframes()), dtype=np.int16).astype(np.float64) / 32768
starts, at = {}, 0.0
for name, secs in cues["shots"]: starts[name] = (at, at + secs); at += secs
vo = sorted(cues["vo"], key=lambda c: c[0]); sched = []; voices = np.zeros(len(bed)); duck = np.zeros(len(bed)); cursor = 0.0; report = []
by_shot = {}
for i, (t, ch, tx, shot) in enumerate(vo): by_shot.setdefault(shot, []).append(i)
for shot, idx in by_shot.items():
    clips = [rd(glob.glob(os.path.join(A, "voices", "%03d_*.wav" % (i + 1)))[0]) for i in idx]; end = starts[shot][1] + 0.3
    lo = starts[shot][0] + 0.15
    for tempo in (1.0, 1.08, 1.16, 1.24, 1.32, 1.4):
        cur = lo; plan = []
        for i, c in zip(idx, clips):
            st = max(vo[i][0], cur); L = len(c) / RATE / tempo; plan.append([st, L]); cur = st + L + 0.18
        limit = end                                             # too long? slide lines earlier (never before the shot starts, never overlapping, same order)
        for k in range(len(plan) - 1, -1, -1):
            if plan[k][0] + plan[k][1] > limit: plan[k][0] = limit - plan[k][1]
            limit = plan[k][0] - 0.15
        cur = lo
        for k in range(len(plan)):
            if plan[k][0] < cur: plan[k][0] = cur
            cur = plan[k][0] + plan[k][1] + 0.15
        cur = plan[-1][0] + plan[-1][1] + 0.2
        if cur - 0.2 <= end + 0.05: break
    report.append((shot, tempo, round(cur - 0.2 - end, 1)))
    for i, c, (st, L) in zip(idx, clips, plan):
        if tempo > 1.0:
            tmp = os.path.join(A, "_t.wav"); src = glob.glob(os.path.join(A, "voices", "%03d_*.wav" % (i + 1)))[0]
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-af", f"atempo={tempo}", tmp], check=True); c = rd(tmp)
        a = int(st * RATE); c = (c / (np.max(np.abs(c)) or 1) * 0.85)[:max(0, len(bed) - a)]
        cap = int((end + 0.6 - st) * RATE)                      # last resort: a line may not talk over the next shot
        if 0 < cap < len(c): c = c[:cap].copy(); c[-int(0.25 * RATE):] *= np.linspace(1, 0, int(0.25 * RATE))
        voices[a:a + len(c)] += c; duck[max(0, a - 2000):a + len(c) + 4000] = 1; sched.append((i, round(st - starts[shot][0], 2), round(len(c) / RATE, 2), vo[i][1], shot))
duck = np.convolve(duck, np.ones(3000) / 3000, mode="same"); mix = np.tanh((bed * (1 - 0.6 * duck) + voices) * 1.1) * 0.95
with wave.open(os.path.join(A, "mix.wav"), "wb") as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(RATE); f.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())
json.dump(sched, open(os.path.join(A, "sched.json"), "w"))
print("lines", len(sched)); print([r for r in report if r[1] > 1.0 or r[2] > 0])
late = [round(s[1] - (vo[s[0]][0] - starts[s[4]][0]), 1) for s in sched] or [0.0]; print("moved >1s:", sum(abs(x) > 1 for x in late), "max late", max(late), "max early", min(late))
