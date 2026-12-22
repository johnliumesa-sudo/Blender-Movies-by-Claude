"""voice_xtts.py - speak a voice script with Coqui XTTS v2. Runs on this machine; nothing is sent anywhere.
    python voice_xtts.py out_audio/voice_script.md cast.json [--redo]
cast.json: {"ANA": ["Ana Florence", 1.06], ...}   voice name -> [XTTS speaker, pitch]; pitch > 1 is higher (children ~1.2)
Writes voices/NNN_name.wav beside the script (22050 Hz mono, silence trimmed). XTTS sometimes babbles on after a short
line, so each line gets up to 3 takes and the one closest to its expected length is kept. --redo re-takes only the
clips that are still far too long. Setup: python3 -m venv xtts_env; xtts_env/bin/pip install "coqui-tts[codec]" torch."""
import os, re, subprocess, sys, wave, json
os.environ["COQUI_TOS_AGREED"] = "1"
import torch; torch.set_num_threads(int(os.environ.get("XTTS_THREADS", "4")))
from TTS.api import TTS
script, castf = sys.argv[1:3]; REDO = "--redo" in sys.argv; CAST = json.load(open(castf)); DEFAULT = ("Aaron Dreschner", 1.0)
out = os.path.join(os.path.dirname(os.path.abspath(script)), "voices"); os.makedirs(out, exist_ok=True)
FLT = "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse"
def length(p):
    with wave.open(p) as f: return f.getnframes() / f.getframerate()
tts = TTS("tts_models/multilingual/multi-dataset/xtts_v2"); done = 0
for line in open(script):
    m = re.match(r"\|\s*(\d+)\s*\|\s*(\d+):(\d+)\s*\|\s*([^|]+?)\s*\|\s*(.*?)\s*\|\s*$", line)
    if not m or m.group(4).strip("* ") == "SFX": continue
    said = re.sub(r"\*\([^)]*\)\*", " ", m.group(5)); said = re.sub(r"[*_`\\]", "", said).replace("—", ", ").strip()   # acting notes *(...)* are not spoken
    if not re.search(r"[A-Za-z]", said): continue
    n = int(m.group(1)); v = m.group(4).strip("* "); wav = os.path.join(out, "%03d_%s.wav" % (n, v.lower().replace(" ", "")))
    est = 0.36 * len(said.split()) + 0.3; have = length(wav) if os.path.isfile(wav) and os.path.getsize(wav) > 2000 else None
    if have is not None and not (REDO and have > max(1.9 * est, est + 2.0)): continue
    sp, p = CAST.get(v, DEFAULT); best = None
    for k in range(3):
        raw = wav[:-4] + "_raw.wav"; take = wav[:-4] + "_take.wav"
        try:
            tts.tts_to_file(text=said, speaker=sp, language="en", file_path=raw)
            f = FLT + (",asetrate=%d,aresample=24000,atempo=%.4f" % (24000 * p, 1 / p) if abs(p - 1) > 0.01 else "")
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-af", f, "-ac", "1", "-ar", "22050", take], check=True); os.remove(raw)
        except Exception as e: print("FAILED", n, v, e, flush=True); continue
        L = length(take)
        if best is None or abs(L - est) < abs(best[0] - est): best = (L, open(take, "rb").read())
        os.remove(take)
        if 0.5 * est <= L <= max(1.6 * est, est + 1.2): break
    if best: open(wav, "wb").write(best[1]); done += 1; print("OK", n, v, round(best[0], 1), "s (expected about", round(est, 1), ")", flush=True)
print("DONE", done)
