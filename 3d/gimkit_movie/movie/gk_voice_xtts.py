"""Voice an episode with Coqui XTTS v2 and check every take with a local speech-to-text model (nothing is sent anywhere).
    /home/user/vtts/bin/python gk_voice_xtts.py CUES.json|voice_script.md voices_dir [--audition] [--only 3,17] [--redo]
Each line: up to TAKES takes; a take is kept only if (a) it transcribes back to the script (word error <= 10 %),
(b) its length is believable for the words (no babble, no swallowed words) and (c) it fits before the next line's cue.
The best take is written as NNN_char.wav (24 kHz mono, trimmed); voices_dir/takes.json records every line's result.
--audition: for the main cast, try several studio voices on test lines, measure word error, pitch and speaker-embedding
distance, and choose a set whose voices are far apart; the choice is written to voices_dir/cast.json and used afterwards.
Credits are never spoken: lines of the SFX voice and "Directed by" text are skipped."""
import os, re, sys, json, subprocess
os.environ["COQUI_TOS_AGREED"] = "1"
import numpy as np, soundfile as sf
import torch; torch.set_num_threads(int(os.environ.get("XTTS_THREADS", "4")))
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from gk_audit import wer
#        voice                 pitch  speed  temperature     (pitch = tape-speed factor: >1 raises pitch and formants, i.e. younger/smaller)
CAST = {"JACK": ("Tammie Ema", 1.05, 1.05, 0.65), "WILLIAM": ("Gitta Nikolina", 1.02, 0.98, 0.55), "EMMA": ("Ana Florence", 1.07, 1.02, 0.65), "TYLER": ("Andrew Chipper", 1.08, 0.95, 0.6),
        "ORTIZ": ("Claribel Dervla", 1.0, 1.0, 0.6), "MOM": ("Gracie Wise", 1.0, 1.05, 0.55), "QUIZ": ("Dionisio Schuyler", 0.97, 1.08, 0.7), "SYSTEM": ("Alison Dietlinde", 0.94, 0.95, 0.3),
        "PA": ("Brenda Stern", 1.0, 1.0, 0.6), "CHEF": ("Damien Black", 0.95, 1.0, 0.6), "COINZ": ("Royston Min", 1.1, 1.1, 0.65), "DOT": ("Sofia Hellen", 1.2, 1.0, 0.6),
        "SPROCKET": ("Filip Traverse", 1.12, 1.08, 0.6), "MAMA": ("Tammy Grit", 1.0, 1.0, 0.6), "POPS": ("Baldur Sanjin", 0.95, 0.92, 0.6), "MAYOR": ("Viktor Menelaos", 1.05, 1.0, 0.65),
        "NANA": ("Henriette Usha", 0.9, 0.9, 0.55), "VIRUS": ("Torcull Diarmuid", 0.8, 0.88, 0.4), "LILY": ("Annmarie Nele", 1.22, 1.0, 0.6), "GLITCH": ("Zacharie Aimilios", 0.85, 1.0, 0.6),
        "ELDER": ("Ludvig Milivoj", 0.9, 0.9, 0.55), "MEG": ("Asya Anara", 1.0, 1.0, 0.6), "RAM": ("Gilberto Mathias", 0.95, 1.0, 0.6), "FLAG": ("Viktor Eka", 1.0, 1.0, 0.6),
        "PRINCIPAL": ("Badr Odhiambo", 0.95, 0.95, 0.55), "SLIME": ("Kazuhiko Atallah", 0.75, 0.9, 0.6), "GOLEM": ("Suad Qasim", 0.7, 0.85, 0.5), "DOC": ("Gitta Nikolina", 1.0, 1.0, 0.6),
        "PING": ("Craig Gutsy", 1.0, 1.0, 0.6), "ZIP": ("Xavier Hayasaka", 1.1, 1.1, 0.65), "PIXEL": ("Sofia Hellen", 1.0, 1.0, 0.6), "CRUMB": ("Wulf Carlevaro", 0.95, 1.0, 0.6), "LOOP": ("Luis Moray", 1.08, 1.0, 0.6),
        "JANITOR": ("Abrahan Mack", 0.95, 0.95, 0.55), "DAGON": ("Andrew Chipper", 1.3, 1.0, 0.6), "AXOLOTL": ("Lilya Stainthorpe", 1.25, 1.0, 0.6), "FINX": ("Maja Ruoho", 1.2, 1.0, 0.6)}
DEFAULT = ("Aaron Dreschner", 1.0, 1.0, 0.6)
# audition: candidates, pitch factor, target median pitch band in Hz after the pitch factor (child/teen/adult ranges)
AUDITION = {"JACK": (["Tammie Ema", "Nova Hogarth", "Maja Ruoho", "Lilya Stainthorpe"], 1.05, (215, 300)), "WILLIAM": (["Gitta Nikolina", "Daisy Studious", "Szofi Granger", "Uta Obando"], 1.02, (200, 290)),
            "EMMA": (["Ana Florence", "Sofia Hellen", "Annmarie Nele", "Alexandra Hisakawa"], 1.07, (225, 320)), "TYLER": (["Andrew Chipper", "Craig Gutsy", "Xavier Hayasaka", "Filip Traverse"], 1.08, (120, 200)),
            "ORTIZ": (["Claribel Dervla", "Tammy Grit", "Rosemary Okafor", "Brenda Stern"], 1.0, (160, 240))}
TEST = ["I had a twelve answer streak going, and then the door opened.", "You remembered that? Okay. Nobody touch anything."]
TAKES = int(os.environ.get("XTTS_TAKES", "4")); SR = 24000
SAY = {"Gimkit": "Gimkit", "gims": "gimms", "gim": "gimm", "Gimtopia": "Gim-topia", "Finx": "Finks", "Shh!": "Shhh.", "Aaaah!": "Aaah!", "Aaaaah!": "Aaaah!", "I, yeah.": "I... yeah.", "Am not.": "Am not!", "Deal.": "Deal!"}     # spellings the model reads more reliably

def clean(text):
    said = re.sub(r"\*\([^)]*\)\*", " ", text); said = re.sub(r"\([^)]*\)", " ", said); said = re.sub(r"Directed by [^.]*\.", " ", said)
    return " ".join(re.sub(r"[*_`\\]", "", said).replace("—", ", ").split())
def spoken(text):
    text = re.sub(r"\b([A-Za-z])-(?=\1)", "", text, flags=re.I)                 # written stutters ("H-hi") are read as spelled letters, so they are spoken plain
    for a, b in SAY.items(): text = re.sub(r"(?<![A-Za-z])%s(?![A-Za-z])" % re.escape(a), b, text) if a[-1].isalpha() else text.replace(a, b)
    if len(re.findall(r"[A-Za-z]+", text)) <= 2 and not text.rstrip().endswith((".", "!", "?")): text = text.rstrip() + "."
    return text
def read_lines(src):
    """-> [(number, voice, text, cue seconds or None, seconds available before the next cue or None)]"""
    out = []
    if src.endswith(".json"):
        vo = sorted(json.load(open(src))["vo"], key=lambda c: c[0])
        for i, (t, ch, tx, shot) in enumerate(vo):
            gap = (vo[i + 1][0] - t - 0.12) if i + 1 < len(vo) else None; out.append((i + 1, ch, clean(tx), t, gap))
    else:
        for line in open(src):
            m = re.match(r"\|\s*(\d+)\s*\|\s*(\d+):(\d+)\s*\|\s*([^|]+?)\s*\|\s*(.*?)\s*\|\s*$", line)
            if m: out.append((int(m.group(1)), m.group(4).strip("* "), clean(m.group(5)), int(m.group(2)) * 60 + int(m.group(3)), None))
        for k in range(len(out) - 1): out[k] = out[k][:4] + (max(0.5, out[k + 1][3] - out[k][3] - 0.12),)
    return [o for o in out if o[1] != "SFX" and re.search(r"[A-Za-z]", o[2])]
def trim(x, thr=10 ** (-42 / 20.0)):
    h = 240; n = len(x) // h
    if n < 2: return x
    e = np.sqrt(np.mean(x[:n * h].reshape(n, h) ** 2, axis=1)); k = np.nonzero(e > thr * max(1e-9, np.max(np.abs(x))) / 0.5)[0]
    if len(k) == 0: return x
    a, b = max(0, k[0] * h - 480), min(len(x), (k[-1] + 1) * h + 1200); y = x[a:b].copy(); y[:120] *= np.linspace(0, 1, 120); y[-600:] *= np.linspace(1, 0, 600); return y
def pitch_shift(x, p):
    """Tape-speed pitch change that keeps the length: resample by p, then time-stretch back with ffmpeg atempo."""
    if abs(p - 1) < 0.01: return x
    a, b = "/tmp/_gkv_in_%d.wav" % os.getpid(), "/tmp/_gkv_out_%d.wav" % os.getpid(); sf.write(a, x, SR, subtype="PCM_16")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", a, "-af", "asetrate=%d,aresample=%d,atempo=%.4f" % (round(SR * p), SR, 1 / p), "-ac", "1", b], check=True)
    y, _ = sf.read(b, dtype="float64"); os.remove(a); os.remove(b); return y
def f0_median(x, sr=SR):
    """Median pitch of the voiced frames (autocorrelation, 70-450 Hz)."""
    n = int(0.04 * sr); out = []
    for i in range(0, len(x) - n, n // 2):
        s = x[i:i + n] * np.hanning(n)
        if np.sqrt(np.mean(s ** 2)) < 0.02: continue
        ac = np.correlate(s, s, "full")[n - 1:]; lo, hi = int(sr / 450), int(sr / 70); k = lo + int(np.argmax(ac[lo:hi]))
        if ac[k] > 0.45 * ac[0]: out.append(sr / k)
    return float(np.median(out)) if out else 0.0
def expect_secs(text):
    w = re.findall(r"[A-Za-z']+", text); syl = sum(max(1, len(re.findall(r"[aeiouy]+", x.lower()))) for x in w); pauses = len(re.findall(r"[.,!?;:]", text))
    return 0.2 * syl + 0.22 * pauses + 0.25

class Voice:
    def __init__(self):
        from TTS.api import TTS; from faster_whisper import WhisperModel
        self.m = TTS("tts_models/multilingual/multi-dataset/xtts_v2").synthesizer.tts_model; self.stt = WhisperModel(os.environ.get("GK_STT", "small.en"), device="cpu", compute_type="int8", cpu_threads=4)
    def emb(self, speaker): return self.m.speaker_manager.speakers[speaker]["speaker_embedding"].flatten().numpy()
    def say(self, text, speaker, pitch=1.0, speed=1.0, temp=0.6, seed=0):
        torch.manual_seed(seed); sp = self.m.speaker_manager.speakers[speaker]
        o = self.m.inference(spoken(text), "en", sp["gpt_cond_latent"], sp["speaker_embedding"], temperature=temp, speed=speed, repetition_penalty=6.0, top_k=40, top_p=0.8, enable_text_splitting=False)
        return pitch_shift(trim(np.asarray(o["wav"], dtype=np.float64)), pitch)
    def hear(self, x, prompt="Gimkit, gim, gims, Finx Queen, Jack, William, Emma, Tyler, Ms Ortiz."):
        from scipy.signal import resample_poly
        segs, _ = self.stt.transcribe(resample_poly(x, 2, 3).astype(np.float32), language="en", beam_size=5, initial_prompt=prompt, condition_on_previous_text=False); return " ".join(s.text.strip() for s in segs)

def audition(V, out):
    res = {}; rows = []
    for ch, (cands, p, band) in AUDITION.items():
        res[ch] = []
        for sp in cands:
            if sp not in V.m.speaker_manager.speakers: continue
            ws, fs = [], []
            for k, t in enumerate(TEST):
                x = V.say(t, sp, p, CAST[ch][2], CAST[ch][3], seed=11 + k); ws.append(wer(t, V.hear(x))); fs.append(f0_median(x)); sf.write(os.path.join(out, "audition_%s_%s_%d.wav" % (ch.lower(), sp.split()[0].lower(), k)), x, SR, subtype="PCM_16")
            f0 = float(np.mean(fs)); res[ch].append(dict(sp=sp, wer=float(np.mean(ws)), f0=f0, ok=bool(np.mean(ws) <= 0.10 and band[0] <= f0 <= band[1])))
            rows.append((ch, sp, np.mean(ws), f0, band)); print("AUD", ch, sp, "wer %.2f f0 %.0f band %s" % (np.mean(ws), f0, band), flush=True)
    # choose one voice per character: clean transcription, pitch in band if possible, and as far from the already chosen voices as possible
    chosen = {}
    for ch in AUDITION:
        pool = [c for c in res[ch] if c["ok"]] or [c for c in res[ch] if c["wer"] <= 0.10] or res[ch]
        def far(c):
            e = V.emb(c["sp"]); d = [1 - float(np.dot(e, V.emb(s)) / (np.linalg.norm(e) * np.linalg.norm(V.emb(s)))) for s in chosen.values()]; f = [abs(c["f0"] - x["f0"]) for k2, x in pick.items()]
            return (min(d) if d else 1.0) + 0.004 * (min(f) if f else 50)
        pick = {k2: next(c for c in res[k2] if c["sp"] == v) for k2, v in chosen.items()}; best = max(pool, key=far); chosen[ch] = best["sp"]
    json.dump(dict(chosen=chosen, measured=res), open(os.path.join(out, "cast.json"), "w"), indent=1); print("CAST", chosen, flush=True); return chosen

def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]; src, out = args[0], args[1]; os.makedirs(out, exist_ok=True)
    only = None
    for k, a in enumerate(sys.argv):
        if a == "--only": only = set(int(x) for x in sys.argv[k + 1].split(","))
    args = [a for a in args if not re.fullmatch(r"[\d,]+", a)]; src, out = args[0], args[1]
    V = Voice(); cast = dict(CAST)
    if "--audition" in sys.argv: audition(V, out)
    cj = os.path.join(out, "cast.json")
    if os.path.isfile(cj):
        for ch, sp in json.load(open(cj))["chosen"].items(): cast[ch] = (sp,) + CAST[ch][1:]
    tj = os.path.join(out, "takes.json"); log = json.load(open(tj)) if os.path.isfile(tj) else {}
    for n, v, text, cue, gap in read_lines(src):
        if only and n not in only: continue
        wav = os.path.join(out, "%03d_%s.wav" % (n, v.lower().replace(" ", "")))
        if os.path.isfile(wav) and "--redo" not in sys.argv and not only: continue
        sp, p, spd, temp = cast.get(v, DEFAULT); exp = expect_secs(text); best = None; tried = []
        for k in range(TAKES):
            sp_k = spd * (1.0 if k < 2 else 1.1) * (1.12 if best and gap and best[3] > gap else 1.0)
            try: x = V.say(text, sp, p, min(1.35, sp_k), max(0.2, temp - 0.1 * k) if k < 3 else 0.75, seed=1000 * n + k + int(os.environ.get("GK_SEED", "0")))
            except Exception as e: print("FAILED", n, v, repr(e)[:120], flush=True); continue
            d = len(x) / SR; heard = V.hear(x); w = wer(text, heard); pace_ok = 0.45 * exp <= d <= 1.9 * exp + 0.4; fit_ok = gap is None or d <= gap * 1.25   # up to 25 % can be taken back by the mixer's tempo change
            score = (w > 0.10) * 10 + w + (not pace_ok) * 3 + (not fit_ok) * 2 + abs(d - exp) / max(exp, 0.5) * 0.2; tried.append(dict(take=k, secs=round(d, 2), wer=round(w, 3), pace_ok=bool(pace_ok), fit_ok=bool(fit_ok), heard=heard))
            if best is None or score < best[0]: best = (score, x, k, d, w, pace_ok, fit_ok, heard)
            if w <= 0.10 and pace_ok and fit_ok: break
        if best is None: continue
        sf.write(wav, best[1], SR, subtype="PCM_16")
        log[str(n)] = dict(voice=v, speaker=sp, text=text, take=best[2], secs=round(best[3], 2), expect=round(exp, 2), gap=gap, wer=round(best[4], 3), pace_ok=bool(best[5]), fit_ok=bool(best[6]), heard=best[7], takes=tried)
        print("OK" if best[4] <= 0.10 and best[5] and best[6] else "WEAK", n, v, "take", best[2], "%.2fs" % best[3], "wer %.2f" % best[4], "|", best[7][:70], flush=True); json.dump(log, open(tj, "w"), indent=1)
    bad = [k for k, r in log.items() if r["wer"] > 0.10 or not r["pace_ok"] or not r["fit_ok"]]; print("DONE", len(log), "lines; still failing:", sorted(int(b) for b in bad))
if __name__ == "__main__": main()
