"""audio.py - soundtrack (music + effects, no voices) and the numbered voice script for a film built with film.py.
    python audio.py out.cues.json audio_tables.py        -> <out>_audio/soundtrack.wav, <out>_audio/voice_script.md
audio_tables.py defines
    BEDS = [(first shot, last shot, style, volume), ...]   music under those shots; style: town, arcade, sneaky, mystery, tension, chase, wonder
    CUES = [(shot, seconds into the shot, effect, volume), ...]   effect: any function name in synth.py, or a key of FX
optional: FX = {name: function returning a sound}, VOICE_NOTES = {"ANA": "12, eager, a bit too confident"}, SEED = 0
Every bed is composed separately (its own key, tempo and melody), so the music changes with the story."""
import sys, os, json, wave, inspect
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import synth, music
from synth import RATE, fade, put
def main():
    cj, tables = sys.argv[1:3]; cues = json.load(open(cj)); out = cj[:-len(".cues.json")] + "_audio"; os.makedirs(out, exist_ok=True)
    T = {"FX": {}, "VOICE_NOTES": {}, "SEED": 0, "synth": synth, "music": music, "np": np}; exec(compile(open(tables).read(), tables, "exec"), T)
    FX = {n: f for n, f in inspect.getmembers(synth, inspect.isfunction)}
    FX.update(steps=lambda: synth.steps(4.0, 3.0, "walk"), run=lambda: synth.steps(2.0, 6.0), rumble=lambda: synth.rumble(6.0), wind=lambda: fade(synth.wind(12.0), 1.0, 2.0),
              fall=lambda: synth.fall(3.0), hum=lambda: synth.hum(6.0), crickets=lambda: synth.crickets(8.0), cheer=lambda: synth.cheer(2.0), crowd=lambda: synth.crowd(8.0),
              sparkle=lambda: synth.sparkle(2.0), chime=lambda: synth.chime(1.6), beeps=lambda: synth.beeps(4))
    FX.update(T["FX"])
    starts, lengths, at = {}, {}, 0.0
    for name, secs in cues["shots"]: starts[name], lengths[name] = at, secs; at += secs
    track = np.zeros(int(at * RATE) + RATE)
    for shot, t, fx, vol in T.get("CUES", []):
        put(track, fade(FX[fx](), 0.002, 0.08), starts[shot] + t, vol)
    for i, (first, last, style, vol) in enumerate(T.get("BEDS", [])):
        put(track, music.compose(starts[last] + lengths[last] - starts[first], style, T["SEED"] * 100 + i), starts[first], vol * 0.55)
    track = track[:int(at * RATE)]; track = np.tanh(track / max(np.max(np.abs(track)), 1e-6) * 2.0) * 0.85
    with wave.open(os.path.join(out, "soundtrack.wav"), "wb") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(RATE); f.writeframes((track * 32767).astype(np.int16).tobytes())
    mm = lambda s: "%d:%02d" % (int(s) // 60, int(s) % 60)
    L = ["# Voice script", "", "Times are film time. Every line is numbered; record or generate each one and lay it at its time.", "", "| Voice | Who |", "|---|---|"]
    L += [f"| {k} | {v} |" for k, v in T["VOICE_NOTES"].items() if any(c[1] == k for c in cues["vo"])]
    n = 0; cur = None
    for t, ch, tx, shot in sorted(cues["vo"], key=lambda c: c[0]):
        if shot != cur:
            cur = shot; L += ["", f"### {shot}  {mm(starts[shot])} - {mm(starts[shot] + lengths[shot])}", "", "| # | Time | Voice | Line |", "|---|---|---|---|"]
        n += 1; L.append(f"| {n:03d} | {mm(t)} | {ch} | {tx} |")
    open(os.path.join(out, "voice_script.md"), "w").write("\n".join(L) + "\n"); print("audio", round(at), "s; lines", n)
if __name__ == "__main__": main()
