"""Mix an episode: voices at their cues over ducked music and effects, to broadcast-style levels; write the lip-sync schedule.
usage: python gk_mix.py cues.json audio_dir N
Reads   audio_dir/epN_music.wav, epN_fx.wav (from gk_audio.py) and voicesN/NNN_char.wav (from gk_voice_xtts.py).
Writes  epN_mix.wav + epN_mix.flac (44.1 kHz mono), epN_voice.flac (voice stem at mix level, for gk_audit.py), epN_sched.json.
Rules (ALLNIGHTER_PLAN section 3):
 - every line starts exactly at its cue; a line too long for its slot is sped up (<= 1.3x), and only as a last resort cut with a fade
 - every line is set to the same loudness (LINE_LUFS) before mixing
 - music drops DUCK_DB under speech (fast down, slower back up), effects drop half as far
 - the whole mix is brought to -16 LUFS and limited so the true peak stays under -1 dBTP with no clipped samples"""
import sys, os, json, glob, subprocess
try: import scipy, soundfile
except ImportError:
    if os.path.isfile("/home/user/vtts/bin/python") and sys.executable != "/home/user/vtts/bin/python": os.execv("/home/user/vtts/bin/python", ["/home/user/vtts/bin/python"] + sys.argv)
    raise
import numpy as np, soundfile as sf
from scipy.signal import resample_poly
from scipy.ndimage import maximum_filter1d, uniform_filter1d
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gk_audit import lufs, true_peak
LINE_LUFS, MUSIC_LUFS, FX_LUFS, TARGET, DUCK_DB, TP_LIMIT, MAX_TEMPO, GAP = -17.0, -21.0, -25.0, -16.0, -11.0, -1.3, 1.3, 0.08

def rd(p, rate):
    x, r = sf.read(p, dtype="float64"); x = x.mean(axis=1) if x.ndim > 1 else x
    if r != rate:
        g = np.gcd(int(rate), int(r)); x = resample_poly(x, rate // g, r // g)
    return x
def set_lufs(x, rate, target):
    for _ in range(3):
        v = lufs(x, rate)
        if not np.isfinite(v): x = x / (np.sqrt(np.mean(x ** 2)) + 1e-9) * 10 ** ((target + 3) / 20); break
        x = x * 10 ** ((target - v) / 20); pk = np.max(np.abs(x))
        if pk <= 0.85: break
        x = np.where(np.abs(x) > 0.6, np.sign(x) * (0.6 + 0.25 * np.tanh((np.abs(x) - 0.6) / 0.25)), x)       # soft knee on a peaky line, then measure again
    return x
def limiter(x, rate, thr_db):
    thr = 10 ** (thr_db / 20); la = int(0.005 * rate); env = maximum_filter1d(np.abs(x), 2 * la + 1); g = np.minimum(1.0, thr / np.maximum(env, 1e-9)); return uniform_filter1d(g, la)
def main():
    cues = json.load(open(sys.argv[1])); A = sys.argv[2]; ep = sys.argv[3]
    info = sf.info(os.path.join(A, f"ep{ep}_music.wav")); RATE = info.samplerate; music = rd(os.path.join(A, f"ep{ep}_music.wav"), RATE); fx = rd(os.path.join(A, f"ep{ep}_fx.wav"), RATE)[:len(music)]
    starts, at = {}, 0.0
    for name, secs in cues["shots"]: starts[name] = (at, at + secs); at += secs
    vo = sorted(cues["vo"], key=lambda c: c[0]); N = len(music); voices = np.zeros(N); duck = np.zeros(N); sched = []; notes = []
    for i, (t, ch, tx, shot) in enumerate(vo):
        g = glob.glob(os.path.join(A, f"voices{ep}", "%03d_*.wav" % (i + 1)))
        if not g: notes.append("line %03d %s has no clip" % (i + 1, ch)); continue
        c = rd(g[0], RATE); nxt = vo[i + 1][0] if i + 1 < len(vo) else at; avail = max(0.3, min(nxt - GAP, starts[shot][1] + 0.5, at) - t); L = len(c) / RATE
        if L > avail:
            tempo = min(MAX_TEMPO, L / avail * 1.01); tmp = os.path.join(A, "_t.wav")
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", g[0], "-af", "atempo=%.4f" % tempo, tmp], check=True); c = rd(tmp, RATE); os.remove(tmp); notes.append("line %03d %s sped up %.2fx (%.2f s in a %.2f s slot)" % (i + 1, ch, tempo, L, avail))
            if len(c) / RATE > avail:
                k = int(avail * RATE); f = int(0.12 * RATE); c = c[:k].copy(); c[-f:] *= np.linspace(1, 0, f); notes.append("line %03d %s CUT at %.2f s to clear the next line" % (i + 1, ch, avail))
        c = set_lufs(c, RATE, LINE_LUFS); a = int(round(t * RATE)); c = c[:max(0, N - a)]; voices[a:a + len(c)] += c
        duck[max(0, a - int(0.10 * RATE)):min(N, a + len(c) + int(0.15 * RATE))] = 1.0; sched.append((i, round(t - starts[shot][0], 3), round(len(c) / RATE, 2), ch, shot))
    duck = uniform_filter1d(uniform_filter1d(duck, int(0.25 * RATE)), int(0.25 * RATE)); dg = 10 ** (DUCK_DB * duck / 20)
    music = music * 10 ** ((MUSIC_LUFS - lufs(music, RATE)) / 20) * dg; fx = fx * 10 ** ((FX_LUFS - lufs(fx, RATE)) / 20) * 10 ** (0.5 * DUCK_DB * duck / 20)
    mix0 = voices + music + fx; G = 1.0; thr = -2.0
    for _ in range(8):
        y = mix0 * G; lg = limiter(y, RATE, thr); y = y * lg; I = lufs(y, RATE); tp = true_peak(y)
        if abs(I - TARGET) <= 0.2 and tp <= TP_LIMIT: break
        if tp > TP_LIMIT: thr -= 0.4
        G *= 10 ** ((TARGET - I) / 20)
    q = np.round(y * 32767) / 32767
    sf.write(os.path.join(A, f"ep{ep}_mix.wav"), q, RATE, subtype="PCM_16"); sf.write(os.path.join(A, f"ep{ep}_mix.flac"), q, RATE, subtype="PCM_16")
    sf.write(os.path.join(A, f"ep{ep}_voice.flac"), voices * G * lg, RATE, subtype="PCM_16")
    json.dump(sched, open(os.path.join(A, f"ep{ep}_sched.json"), "w"))
    print("lines", len(sched), "| loudness %.1f LUFS | true peak %.2f dBTP | limiter threshold %.1f dB, most gain reduction %.1f dB at %.1f s; reduced more than 3 dB for %.2f s in total" % (lufs(q, RATE), true_peak(q), thr, 20 * np.log10(lg.min()), np.argmin(lg) / RATE, np.sum(lg < 0.708) / RATE))
    for n in notes: print(" ", n)
if __name__ == "__main__": main()
