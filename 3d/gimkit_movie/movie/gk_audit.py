"""Measured audit of an episode's sound, for builders who cannot hear it.
    /home/user/vtts/bin/python gk_audit.py N [--audio DIR] [--cues JSON] [--out FILE.md] [--spec DIR] [--no-stt] [--label TEXT]
Reads epN_mix.(wav|flac), epN_sched.json and the cues json (shots + lines). Uses, when present in the audio dir,
epN_voice.flac (voice stem: cleaner transcription, onsets, per-line loudness) and beds/NN_*.flac (clean music beds).
Checks (ALLNIGHTER_PLAN section 3):
 a  each line transcribed by a local speech-to-text model and compared with the script (word error > 10 % fails)
 b  each line starts within 2 frames (24 fps) of its cue and does not overlap the next line
 c  integrated loudness about -16 LUFS (+-1), each line within +-3 dB of the median line
 d  true peak <= -1 dBTP (4x oversampled), zero clipped samples
 e  no silence longer than 6 s
 f  every pair of music beds compared (chroma cross-correlation, any lag, any key); matching beds are flagged
Needs numpy, scipy, soundfile, pyloudnorm, and faster-whisper for (a). Nothing leaves the machine."""
import sys, os, re, json, glob, argparse
import numpy as np
import soundfile as sf
from scipy.signal import resample_poly, stft
HERE = os.path.dirname(os.path.abspath(__file__)); FPS = 24.0
WER_MAX, FRAMES_MAX, LUFS_TARGET, LUFS_TOL, LINE_TOL, TP_MAX, SIL_MAX, SIL_DB, BED_SAME, LOOP_SAME = 0.10, 2.0, -16.0, 1.0, 3.0, -1.0, 6.0, -50.0, 0.60, 0.97

# ------------------------------------------------------------------ helpers
def load(p):
    x, r = sf.read(p, dtype="float64"); return (x.mean(axis=1) if x.ndim > 1 else x), r
def db(v): return 20 * np.log10(max(float(v), 1e-12))
_ONES = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
_TENS = "twenty thirty forty fifty sixty seventy eighty ninety".split()
def _num(n):
    n = int(n)
    if n < 20: return _ONES[n]
    if n < 100: return _TENS[n // 10 - 2] + ("" if n % 10 == 0 else " " + _ONES[n % 10])
    if n < 1000: return _ONES[n // 100] + " hundred" + ("" if n % 100 == 0 else " " + _num(n % 100))
    return " ".join(_ONES[int(c)] for c in str(n))
ALIAS = {"gim kit": "gimkit", "gimket": "gimkit", "gym kit": "gimkit", "gimkid": "gimkit", "gimmick": "gimkit", "bye": "buy", "umm": "um", "uhh": "uh", "poll": "pole", "too": "two", "to": "two", "gintopia": "gimtopia", "gymtopia": "gimtopia", "jimtopia": "gimtopia", "gim topia": "gimtopia", "finks": "finx", "fincs": "finx", "phinx": "finx", "gim": "gim", "gym": "gim", "gims": "gims", "gyms": "gims", "ok": "okay", "mister": "mr", "miss": "ms", "mrs": "ms",
         "alright": "all right", "whoa": "woah", "wow": "wow", "yeah": "yeah", "ortiz's": "ortizs", "em": "them", "dont": "dont", "gonna": "going to", "wanna": "want to", "till": "until", "cause": "because"}
def norm(t):
    t = t.lower().replace("’", "'"); t = re.sub(r"\b([a-z])-(?=\1)", "", t).replace("-", " "); t = re.sub(r"\d+", lambda m: " " + _num(m.group()) + " ", t); t = re.sub(r"\b(i)'m\b", r"\1 am", t); t = re.sub(r"\b(you|we|they)'re\b", r"\1 are", t); t = re.sub(r"\b(it|he|she|that|what|there)'s\b", r"\1 is", t); t = re.sub(r"\b(\w+)n't\b", lambda m: {"ca": "can", "wo": "will"}.get(m.group(1), m.group(1)) + " not", t); t = re.sub(r"\b(\w+)'ll\b", r"\1 will", t)
    t = re.sub(r"'", "", t); t = re.sub(r"[^a-z ]+", " ", t); t = re.sub(r"([a-z])\1{2,}", r"\1", t); t = re.sub(r"\b(a+h+|a+r+g+h*|a+)\b", "ah", t); t = re.sub(r"\bs+h+\b", "sh", t); t = re.sub(r"\bwh?oah?\b", "woah", t)
    t = " " + " ".join(t.split()) + " "
    for a, b in ALIAS.items():
        if " " in a: t = t.replace(" " + a + " ", " " + b + " ")
    return " ".join(ALIAS.get(w, w) for w in t.split()).split()
def wer(ref, hyp):
    r, h = norm(ref), norm(hyp)
    if not r: return 0.0 if not h else 1.0
    d = np.arange(len(h) + 1)
    for i in range(1, len(r) + 1):
        p = d.copy(); d[0] = i
        for j in range(1, len(h) + 1): d[j] = min(p[j] + 1, d[j - 1] + 1, p[j - 1] + (r[i - 1] != h[j - 1]))
    return float(d[-1]) / len(r)
def lufs(x, rate):
    """Integrated loudness (BS.1770, gated). Short clips use shorter blocks so every line gets a number."""
    import pyloudnorm as pyln
    if len(x) < int(0.12 * rate): return float("nan")
    bs = 0.4 if len(x) >= int(0.9 * rate) else 0.1
    try:
        v = pyln.Meter(rate, block_size=bs).integrated_loudness(x); return float(v) if np.isfinite(v) else float("nan")
    except Exception: return float("nan")
def true_peak(x): return db(np.max(np.abs(resample_poly(x, 4, 1))))
def clipped(x):
    full = int(np.sum(np.abs(x) >= 32766.5 / 32768.0)); a = np.abs(x); flat = (a[1:-1] > 0.97) & (x[1:-1] == x[:-2]) & (x[1:-1] == x[2:])
    return full, int(np.sum(flat))
def silences(x, rate, thr=SIL_DB, longer=SIL_MAX):
    h = int(0.05 * rate); n = len(x) // h; e = np.sqrt(np.mean(x[:n * h].reshape(n, h) ** 2, axis=1)); q = e < 10 ** (thr / 20); out = []; i = 0
    while i < n:
        if q[i]:
            j = i
            while j < n and q[j]: j += 1
            if (j - i) * 0.05 > longer: out.append((i * 0.05, (j - i) * 0.05))
            i = j
        else: i += 1
    return out
def onset_end(x, rate, a, b, thr_db=-38.0):
    """First and last time the 10 ms level exceeds thr_db between a and b (seconds), or None."""
    i0, i1 = max(0, int(a * rate)), min(len(x), int(b * rate)); h = max(1, int(0.01 * rate)); seg = x[i0:i1]; n = len(seg) // h
    if n < 1: return None
    e = np.sqrt(np.mean(seg[:n * h].reshape(n, h) ** 2, axis=1)); k = np.nonzero(e > 10 ** (thr_db / 20))[0]
    return None if len(k) == 0 else (a + k[0] * 0.01, a + (k[-1] + 1) * 0.01)

# ------------------------------------------------------------------ music bed fingerprints
def chroma(x, rate):
    if rate != 22050: x = resample_poly(x, 22050, rate); rate = 22050
    f, t, Z = stft(x, rate, nperseg=4096, noverlap=2048, padded=False); S = np.abs(Z) ** 2; ok = (f >= 65) & (f <= 2100)
    pc = np.round(12 * np.log2(f[ok] / 440.0) + 69).astype(int) % 12; C = np.zeros((12, S.shape[1]))
    for k in range(12): C[k] = S[ok][pc == k].sum(axis=0)
    C = np.log1p(C / (np.median(C) + 1e-12)); n = C.shape[1] // 2; C = C[:, :n * 2].reshape(12, n, 2).mean(axis=2)       # ~0.19 s per column
    C = C / (np.linalg.norm(C, axis=0, keepdims=True) + 1e-9); return C - C.mean(axis=1, keepdims=True)
COL = 2 * 2048 / 22050.0
def _xc(A, B):
    """Best normalised correlation of excerpt A against every position in B, over the 12 transpositions."""
    n, m = A.shape[1], B.shape[1]
    if m < n: return 0.0
    best = 0.0; eb = np.concatenate([[0], np.cumsum((B ** 2).sum(axis=0))]); wb = np.sqrt(eb[n:] - eb[:-n]) + 1e-9; na = np.linalg.norm(A) + 1e-9
    for s in range(12):
        Ar = np.roll(A, s, axis=0); c = sum(np.correlate(B[k], Ar[k], mode="valid") for k in range(12)); best = max(best, float(np.max(c / (wb * na))))
    return best
def bed_similarity(Ca, Cb, secs=16.0):
    n = int(secs / COL); out = 0.0
    for X, Y in ((Ca, Cb), (Cb, Ca)):
        if X.shape[1] <= n: out = max(out, _xc(X, Y) if Y.shape[1] >= X.shape[1] else _xc(Y, X)); continue
        for st in (0, (X.shape[1] - n) // 2, X.shape[1] - n): out = max(out, _xc(X[:, st:st + n], Y))
    return out
def self_repeat(C, min_lag=8.0, secs=8.0):
    """Does the bed loop? Share of 8 s windows that recur almost exactly (>= LOOP_SAME) somewhere else in the bed."""
    n = int(secs / COL); ml = int(min_lag / COL); hits = tot = 0; top = 0.0
    for st in range(0, C.shape[1] - n, n):
        A = C[:, st:st + n]; na = np.linalg.norm(A) + 1e-9; eb = np.concatenate([[0], np.cumsum((C ** 2).sum(axis=0))]); wb = np.sqrt(eb[n:] - eb[:-n]) + 1e-9
        c = sum(np.correlate(C[k], A[k], mode="valid") for k in range(12)) / (wb * na); c[max(0, st - ml):st + ml] = 0; v = float(c.max()) if len(c) else 0.0
        tot += 1; hits += v >= LOOP_SAME; top = max(top, v)
    return (hits / tot if tot else 0.0), top
def spectral_stats(x, rate):
    f, t, Z = stft(x, rate, nperseg=2048, noverlap=1024, padded=False); P = (np.abs(Z) ** 2).mean(axis=1) + 1e-15
    cen = float((f * P).sum() / P.sum()); flux = np.diff(np.log1p(np.abs(Z) * 50), axis=1); on = float(np.mean(np.maximum(flux, 0).sum(axis=0)))
    return cen, on
def spectrogram_png(x, rate, path, title):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    f, t, Z = stft(x, rate, nperseg=2048, noverlap=1536, padded=False); S = 20 * np.log10(np.abs(Z) + 1e-6); S = np.maximum(S, S.max() - 70)
    fig = plt.figure(figsize=(14, 4)); plt.pcolormesh(t, f, S, shading="auto", cmap="magma"); plt.yscale("symlog", linthresh=400); plt.ylim(40, rate / 2); plt.title(title); plt.xlabel("s"); plt.ylabel("Hz")
    plt.tight_layout(); fig.savefig(path, dpi=70); plt.close(fig)

# ------------------------------------------------------------------ main
def bed_spans(ep, starts, lengths):
    try:
        sys.path.insert(0, HERE); sys.path.insert(0, "/home/user"); import gk_audio
        extra = os.path.join(HERE, "audio_ep%d.py" % ep)
        if os.path.isfile(extra): exec(compile(open(extra).read(), extra, "exec"), gk_audio.__dict__)
        out = []
        for b in gk_audio.plan_beds(ep, starts): out.append((b["first"], b["last"], b["label"], starts[b["first"]], starts[b["last"]] + lengths[b["last"]]))
        return out
    except Exception as e:
        print("bed table not readable:", e); return []

def audit(ep, A, cues_path, out_md, spec=None, stt=True, label=""):
    cues = json.load(open(cues_path)); sched = json.load(open(os.path.join(A, "ep%d_sched.json" % ep)))
    mixp = next(p for p in (os.path.join(A, "ep%d_mix.%s" % (ep, e)) for e in ("flac", "wav")) if os.path.isfile(p)); mix, rate = load(mixp)
    stem_p = os.path.join(A, "ep%d_voice.flac" % ep); stem = None
    if os.path.isfile(stem_p):
        stem, r2 = load(stem_p)
        if r2 != rate: stem = resample_poly(stem, rate, r2)
    starts, lengths, at = {}, {}, 0.0
    for name, secs in cues["shots"]: starts[name], lengths[name] = at, secs; at += secs
    vo = sorted(cues["vo"], key=lambda c: c[0]); total = at; L = []; fails = {}
    def fail(k, msg): fails.setdefault(k, []).append(msg)
    # ---- lines
    rows = []
    for i, t, d, ch, shot in sorted(sched, key=lambda s: starts[s[4]] + s[1]):
        st = starts[shot] + t; cue = vo[i][0]; rows.append(dict(i=i, ch=ch, shot=shot, st=st, d=d, cue=cue, text=vo[i][2]))
    src = stem if stem is not None else mix
    model = None
    if stt:
        try:
            from faster_whisper import WhisperModel; model = WhisperModel(os.environ.get("GK_STT", "small.en"), device="cpu", compute_type="int8", cpu_threads=os.cpu_count() or 4)
        except Exception as e: print("speech-to-text model not available:", repr(e)[:200])
    names = sorted(set(w for r in rows for w in re.findall(r"\b[A-Z][a-z]+\b", r["text"])))
    prompt = "Gimkit, gim, gims, " + ", ".join(names[:40]) + "."
    for k, r in enumerate(rows):
        nxt = rows[k + 1] if k + 1 < len(rows) else None
        if stem is not None:
            prev_end = rows[k - 1]["st"] + rows[k - 1]["d"] if k else 0.0
            oe = onset_end(stem, rate, max(r["st"] - 0.4, min(prev_end + 0.03, r["st"])), min(r["st"] + r["d"] + 0.3, nxt["st"] - 0.02) if nxt and nxt["st"] > r["st"] + 0.3 else r["st"] + r["d"] + 0.3)
            r["on"], r["off"] = oe if oe else (float("nan"), float("nan"))
        else: r["on"], r["off"] = r["st"], r["st"] + r["d"]
        r["dfr"] = (r["on"] - r["cue"]) * FPS if np.isfinite(r["on"]) else float("nan"); r["sfr"] = (r["st"] - r["cue"]) * FPS
        r["ov"] = max(0.0, r["st"] + r["d"] - nxt["st"]) if nxt else 0.0
        a, b = int(max(0, r["st"]) * rate), int((r["st"] + r["d"]) * rate); r["lufs"] = lufs(src[a:b], rate)
        r["heard"], r["wer"] = "", float("nan")
        if model is not None:
            a2, b2 = int(max(0, r["st"] - 0.15) * rate), int((r["st"] + r["d"] + 0.15) * rate); seg = resample_poly(src[a2:b2], 16000, rate).astype(np.float32)
            try:
                segs, _ = model.transcribe(seg, language="en", beam_size=5, initial_prompt=prompt, condition_on_previous_text=False, vad_filter=False)
                r["heard"] = " ".join(s.text.strip() for s in segs); r["wer"] = wer(r["text"], r["heard"])
            except Exception as e: r["heard"] = "(error %s)" % repr(e)[:60]
    lv = np.array([r["lufs"] for r in rows]); med = float(np.nanmedian(lv)) if np.any(np.isfinite(lv)) else float("nan")
    n_wer = sum(1 for r in rows if np.isfinite(r["wer"]) and r["wer"] > WER_MAX); n_late = sum(1 for r in rows if abs(r["sfr"]) > FRAMES_MAX or (np.isfinite(r["dfr"]) and abs(r["dfr"]) > FRAMES_MAX + 1))
    n_ov = sum(1 for r in rows if r["ov"] > 0.005); n_loud = sum(1 for r in rows if np.isfinite(r["lufs"]) and abs(r["lufs"] - med) > LINE_TOL); n_nolv = int(np.sum(~np.isfinite(lv)))
    # ---- whole mix
    I = lufs(mix, rate); tp = true_peak(mix); cf, cflat = clipped(mix); sil = silences(mix, rate)
    # ---- beds
    beds = []; bdir = os.path.join(A, "beds"); mus_p = os.path.join(A, "ep%d_music.flac" % ep)
    spans = bed_spans(ep, starts, lengths); bsrc = "mix slices (voices and effects included)"
    for bi, (first, last, kind, a, b) in enumerate(spans):
        g = sorted(glob.glob(os.path.join(bdir, "%02d_*.flac" % bi)) + glob.glob(os.path.join(bdir, "%02d_*.wav" % bi)))
        if g: x, r3 = load(g[0]); bsrc = "clean bed files"
        else: x, r3 = mix[int(a * rate):int(b * rate)], rate
        C = chroma(x, r3); rep, top = self_repeat(C); cen, on = spectral_stats(x, r3); beds.append(dict(n=bi, first=first, last=last, kind=kind, a=a, b=b, C=C, rep=rep, top=top, cen=cen, on=on, x=x, r=r3))
    pairs = []
    for p in range(len(beds)):
        for q in range(p + 1, len(beds)): pairs.append((bed_similarity(beds[p]["C"], beds[q]["C"]), p, q))
    pairs.sort(reverse=True); same = [x for x in pairs if x[0] >= BED_SAME]; loops = [b for b in beds if b["rep"] >= 0.5]
    kinds = [b["kind"] for b in beds]; dup_kind = sorted(set(k for k in kinds if kinds.count(k) > 1))
    cover = np.zeros(int(total) + 1, bool)
    for b in beds: cover[int(b["a"]):int(b["b"])] = True
    if spec:
        os.makedirs(spec, exist_ok=True); spectrogram_png(resample_poly(mix, 1, 2) if rate > 30000 else mix, rate // 2 if rate > 30000 else rate, os.path.join(spec, "ep%d_mix.png" % ep), "episode %d mix %s" % (ep, label))
        for b in beds: spectrogram_png(b["x"][:int(40 * b["r"])], b["r"], os.path.join(spec, "ep%d_bed%02d_%s.png" % (ep, b["n"], b["kind"])), "bed %d %s (%s..%s) first 40 s" % (b["n"], b["kind"], b["first"], b["last"]))
    # ---- report
    P = lambda ok: "PASS" if ok else "**FAIL**"
    L += ["# Audio audit - episode %d %s" % (ep, label), "", "Mix: `%s`, %.1f s, %d Hz. Lines: %d. Voice stem: %s. Beds measured from: %s. Speech-to-text: %s." % (
        os.path.basename(mixp), len(mix) / rate, rate, len(rows), "yes" if stem is not None else "no (lines measured inside the full mix, music included)", bsrc if beds else "none", (os.environ.get("GK_STT", "small.en") + " (local)") if model else "NOT RUN"), "",
        "| Check | Measured | Limit | Result |", "|---|---|---|---|",
        "| a. lines with word error > 10 %% | %s of %d (mean WER %s) | 0 | %s |" % (n_wer if model else "n/a", len(rows), ("%.1f %%" % (100 * np.nanmean([r["wer"] for r in rows]))) if model else "n/a", P(n_wer == 0) if model else "NOT CHECKED"),
        "| b. lines starting > 2 frames from cue | %d (worst %+.1f frames) | 0 | %s |" % (n_late, max((r["sfr"] for r in rows), key=abs), P(n_late == 0)),
        "| b. lines overlapping the next line | %d (worst %.2f s) | 0 | %s |" % (n_ov, max(r["ov"] for r in rows), P(n_ov == 0)),
        "| c. integrated loudness | %.1f LUFS | -16 +-1 | %s |" % (I, P(abs(I - LUFS_TARGET) <= LUFS_TOL)),
        "| c. lines more than 3 dB from the median line (%.1f LUFS) | %d (range %.1f .. %.1f); %d too short to measure | 0 | %s |" % (med, n_loud, np.nanmin(lv), np.nanmax(lv), n_nolv, P(n_loud == 0)),
        "| d. true peak | %.2f dBTP | <= -1 | %s |" % (tp, P(tp <= TP_MAX)),
        "| d. clipped samples | %d at full scale, %d flat-topped | 0 | %s |" % (cf, cflat, P(cf == 0 and cflat == 0)),
        "| e. silences longer than 6 s (below %d dBFS) | %d %s | 0 | %s |" % (SIL_DB, len(sil), ", ".join("%.0fs@%d:%02d" % (d_, int(a_) // 60, int(a_) % 60) for a_, d_ in sil[:6]), P(not sil)),
        "| f. bed pairs that match (similarity >= %.2f) | %d of %d pairs (highest %.2f) | 0 | %s |" % (BED_SAME, len(same), len(pairs), pairs[0][0] if pairs else 0, P(not same) if beds else "NOT CHECKED"),
        "| f. beds built by the same cue function | %s | none | %s |" % (", ".join(dup_kind) or "none", P(not dup_kind) if beds else "NOT CHECKED"),
        "| f. beds that loop (half or more of their 8 s windows recur exactly) | %d | 0 | %s |" % (len(loops), P(not loops) if beds else "NOT CHECKED"),
        "| seconds of film with no music bed | %d of %d | - | info |" % (int((~cover[:int(total)]).sum()), int(total)), ""]
    if beds:
        L += ["## Music beds", "", "| # | Cue | Shots | Start | Length | Looping windows | Best self-match | Brightness (Hz) | Onset activity |", "|---|---|---|---|---|---|---|---|---|"]
        for b in beds: L.append("| %d | %s | %s .. %s | %d:%02d | %.0f s | %.0f %% | %.2f | %.0f | %.1f |" % (b["n"], b["kind"], b["first"], b["last"], int(b["a"]) // 60, int(b["a"]) % 60, b["b"] - b["a"], 100 * b["rep"], b["top"], b["cen"], b["on"]))
        L += ["", "Bed pairs, most alike first (1.00 = the same recording; any time offset and any key tried):", "", "| Beds | Similarity | Flag |", "|---|---|---|"]
        for s, p, q in pairs[:12]: L.append("| %d %s / %d %s | %.2f | %s |" % (p, beds[p]["kind"], q, beds[q]["kind"], s, "SAME TUNE" if s >= BED_SAME else ""))
        L.append("")
    L += ["## Lines", "", "Start = where the mix put the line; frames = start minus cue at 24 fps%s. Faults in bold." % ("; onset = first sound measured in the voice stem" if stem is not None else ""), "",
          "| # | Voice | Cue | Frames off | %sLength | Overlap | LUFS | WER | Script | Heard |" % ("Onset off | " if stem is not None else ""), "|---|---|---|---|---|---|---|---|---|---|" + ("---|" if stem is not None else "")]
    B = lambda s, bad: ("**%s**" % s) if bad else s
    for r in rows:
        L.append("| %03d | %s | %d:%05.2f | %s | %s%.2f | %s | %s | %s | %s | %s |" % (r["i"] + 1, r["ch"], int(r["cue"]) // 60, r["cue"] % 60, B("%+.1f" % r["sfr"], abs(r["sfr"]) > FRAMES_MAX),
                 (B("%+.1f" % r["dfr"], abs(r["dfr"]) > FRAMES_MAX + 1) + " | ") if stem is not None else "", r["d"], B("%.2f" % r["ov"], r["ov"] > 0.005) if r["ov"] > 0 else "",
                 B("%.1f" % r["lufs"], np.isfinite(r["lufs"]) and abs(r["lufs"] - med) > LINE_TOL), B("%.0f %%" % (100 * r["wer"]), r["wer"] > WER_MAX) if np.isfinite(r["wer"]) else "n/a", r["text"].replace("|", "/"), r["heard"].replace("|", "/")))
    open(out_md, "w").write("\n".join(L) + "\n")
    res = dict(wer=n_wer if model else None, late=n_late, overlap=n_ov, lufs=round(I, 2), loud=n_loud, tp=round(tp, 2), clipped=cf + cflat, silences=len(sil), same=len(same), dup_kind=dup_kind, loops=len(loops), top_pair=round(pairs[0][0], 2) if pairs else None)
    print(json.dumps(res)); return res, rows

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("ep", type=int); ap.add_argument("--audio"); ap.add_argument("--cues"); ap.add_argument("--out"); ap.add_argument("--spec"); ap.add_argument("--no-stt", action="store_true"); ap.add_argument("--label", default="")
    a = ap.parse_args(); M = os.path.dirname(HERE)
    audit(a.ep, a.audio or os.path.join(M, "ep%d" % a.ep, "audio"), a.cues or os.path.join(M, "out", "ep%d_cues.json" % a.ep), a.out or os.path.join(M, "ep%d" % a.ep, "audio", "audit_ep%d.md" % a.ep), a.spec, not a.no_stt, a.label)
