"""Voice a script with Coqui XTTS v2 (runs locally; nothing is sent anywhere).
    xtts_env/bin/python gk_voice_xtts.py voice_script.md voices_dir
Writes NNN_char.wav (22050 Hz mono, silence trimmed) for gk_mix.py. Skips lines already voiced."""
import os, re, subprocess, sys
os.environ["COQUI_TOS_AGREED"] = "1"
import torch; torch.set_num_threads(int(os.environ.get("XTTS_THREADS", "2")))
from TTS.api import TTS
script, out = sys.argv[1:3]
CAST = {"JACK": ("Tammie Ema", 1.04), "WILLIAM": ("Daisy Studious", 0.98), "EMMA": ("Ana Florence", 1.06), "TYLER": ("Andrew Chipper", 1.1),
        "ORTIZ": ("Claribel Dervla", 1.0), "MOM": ("Gracie Wise", 1.0), "QUIZ": ("Dionisio Schuyler", 1.05), "SYSTEM": ("Alison Dietlinde", 0.92),
        "PA": ("Brenda Stern", 1.0), "CHEF": ("Damien Black", 0.95), "COINZ": ("Royston Min", 1.1), "DOT": ("Sofia Hellen", 1.2),
        "SPROCKET": ("Filip Traverse", 1.12), "MAMA": ("Tammy Grit", 1.0), "POPS": ("Baldur Sanjin", 0.95), "MAYOR": ("Viktor Menelaos", 1.05),
        "NANA": ("Henriette Usha", 0.9), "VIRUS": ("Torcull Diarmuid", 0.8), "LILY": ("Annmarie Nele", 1.22), "GLITCH": ("Zacharie Aimilios", 0.85),
        "ELDER": ("Ludvig Milivoj", 0.9), "MEG": ("Asya Anara", 1.0), "RAM": ("Gilberto Mathias", 0.95), "FLAG": ("Viktor Eka", 1.0),
        "PRINCIPAL": ("Badr Odhiambo", 0.95), "SLIME": ("Kazuhiko Atallah", 0.75), "GOLEM": ("Suad Qasim", 0.7), "DOC": ("Gitta Nikolina", 1.0),
        "PING": ("Craig Gutsy", 1.0), "ZIP": ("Xavier Hayasaka", 1.1), "PIXEL": ("Sofia Hellen", 1.0), "CRUMB": ("Wulf Carlevaro", 0.95), "LOOP": ("Luis Moray", 1.08),
        "JANITOR": ("Abrahan Mack", 0.95), "DAGON": ("Andrew Chipper", 1.3), "AXOLOTL": ("Lilya Stainthorpe", 1.25), "FINX": ("Maja Ruoho", 1.2)}
DEFAULT = ("Aaron Dreschner", 1.0)
cues = []
for line in open(script):
    m = re.match(r"\|\s*(\d+)\s*\|\s*(\d+):(\d+)\s*\|\s*([^|]+?)\s*\|\s*(.*?)\s*\|\s*$", line)
    if not m or m.group(4).strip("* ") == "SFX": continue
    said = re.sub(r"\*\([^)]*\)\*", " ", m.group(5)); said = re.sub(r"Directed by [^.]*\.", " ", said)
    said = re.sub(r"[*_`\\]", "", said).replace("—", ", ").strip()
    if re.search(r"[A-Za-z]", said): cues.append((int(m.group(1)), m.group(4).strip("* "), said))
os.makedirs(out, exist_ok=True)
tts = TTS("tts_models/multilingual/multi-dataset/xtts_v2")
FLT = "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse"
for n, v, said in cues:
    wav = os.path.join(out, "%03d_%s.wav" % (n, v.lower().replace(" ", "")))
    if os.path.isfile(wav) and os.path.getsize(wav) > 2000: continue
    sp, p = CAST.get(v, DEFAULT); raw = wav[:-4] + "_raw.wav"
    try:
        tts.tts_to_file(text=said, speaker=sp, language="en", file_path=raw)
        f = FLT + (",asetrate=%d,aresample=24000,atempo=%.4f" % (24000 * p, 1 / p) if abs(p - 1) > 0.01 else "")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-af", f, "-ac", "1", "-ar", "22050", wav], check=True); os.remove(raw)
        print("OK", n, v, flush=True)
    except Exception as e: print("FAILED", n, v, e, flush=True)
print("DONE", len(cues))
