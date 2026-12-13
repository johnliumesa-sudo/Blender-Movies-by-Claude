"""Re-voice lines whose clip runs far longer than its text (XTTS babble), and every SPROCKET line with a steadier voice.
    xtts_env/bin/python gk_revoice.py 1 2 ... 9     Up to 3 takes per line; keeps the take closest to the expected length.
Old clips are kept in voicesN_old/. Runs locally."""
import os, re, subprocess, sys, wave, glob, shutil
os.environ["COQUI_TOS_AGREED"] = "1"
import torch; torch.set_num_threads(int(os.environ.get("XTTS_THREADS", "4")))
from TTS.api import TTS
M = "/home/user/gimkit_movie"
src = open(os.path.join(M, "movie", "gk_voice_xtts.py")).read()
CAST = eval(src[src.index("CAST = ") + 7:src.index("DEFAULT = ")]); DEFAULT = ("Aaron Dreschner", 1.0)
CAST["SPROCKET"] = ("Ferran Simen", 1.12)
FLT = "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse"
def length(p):
    with wave.open(p) as f: return f.getnframes() / f.getframerate()
tts = TTS("tts_models/multilingual/multi-dataset/xtts_v2")
for ep in sys.argv[1:]:
    script = os.path.join(M, "ep" + ep, "audio", "voice_script_ep%s.md" % ep); out = os.path.join(M, "ep" + ep, "audio", "voices" + ep); old = out + "_old"; os.makedirs(old, exist_ok=True)
    done = 0
    for line in open(script):
        m = re.match(r"\|\s*(\d+)\s*\|\s*(\d+):(\d+)\s*\|\s*([^|]+?)\s*\|\s*(.*?)\s*\|\s*$", line)
        if not m or m.group(4).strip("* ") == "SFX": continue
        said = re.sub(r"\*\([^)]*\)\*", " ", m.group(5)); said = re.sub(r"Directed by [^.]*\.", " ", said); said = re.sub(r"[*_`\\]", "", said).replace("—", ", ").strip()
        if not re.search(r"[A-Za-z]", said): continue
        n = int(m.group(1)); v = m.group(4).strip("* "); wav = os.path.join(out, "%03d_%s.wav" % (n, v.lower().replace(" ", "")))
        est = 0.36 * len(said.split()) + 0.3; have = length(wav) if os.path.isfile(wav) else 99
        if os.path.isfile(os.path.join(old, os.path.basename(wav))): continue                      # already redone
        if not (v == "SPROCKET" or have > max(1.9 * est, est + 2.0)): continue
        sp, p = CAST.get(v, DEFAULT); best = None
        for k in range(3):
            raw = wav[:-4] + "_raw.wav"; take = wav[:-4] + "_take.wav"
            try:
                tts.tts_to_file(text=said, speaker=sp, language="en", file_path=raw)
                f = FLT + (",asetrate=%d,aresample=24000,atempo=%.4f" % (24000 * p, 1 / p) if abs(p - 1) > 0.01 else "")
                subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-af", f, "-ac", "1", "-ar", "22050", take], check=True); os.remove(raw)
            except Exception as e: print("FAILED", ep, n, v, e, flush=True); continue
            L = length(take)
            if best is None or abs(L - est) < abs(best[0] - est): best = (L, open(take, "rb").read())
            os.remove(take)
            if 0.5 * est <= L <= max(1.6 * est, est + 1.2): break
        if best:
            if os.path.isfile(wav): shutil.copy(wav, os.path.join(old, os.path.basename(wav)))
            open(wav, "wb").write(best[1]); done += 1; print("OK", ep, n, v, round(have, 1), "->", round(best[0], 1), "est", round(est, 1), flush=True)
    print("DONE", ep, done, flush=True)
