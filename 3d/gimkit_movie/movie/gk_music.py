"""Composer for the Gimkit movie: written themes, arranged for a small synth band (44.1 kHz mono).
    compose(seconds, theme, seed=0, variant=0) -> float array        themes: see THEMES (main, town, arcade, arcade2, jack,
    william, emma, tyler, sneaky, mystery, virus, chase, wonder). Old style names (school, game, tension, tunnel) still work.
Every theme has its own two-bar motif and answer (melody), chord progressions for an A and a B section, bass pattern,
drum groove, accompaniment figure and instruments. A bed is arranged as intro / A / A full / B / A with counter-line /
breakdown / B ... so a long bed never loops eight bars; `seed` moves key and tempo a little, `variant` > 0 writes a new
melody in the same style (used when one episode needs the same style twice, so no bed repeats inside an episode).
Instruments: detuned saw/square leads with filter envelopes and vibrato, FM electric piano, glockenspiel, marimba,
vibraphone, plucked string (Karplus-Strong) harp and pizzicato, string and choir pads, bass, a drum kit, hall reverb.
    python gk_music.py out_dir        renders 20 s of every theme as wav (for spectrograms and the bed-similarity check)"""
import sys, os, functools
import numpy as np
from scipy.signal import butter, lfilter, fftconvolve
SR = 44100
MAJ = [0, 2, 4, 5, 7, 9, 11]; MIN = [0, 2, 3, 5, 7, 8, 10]; DOR = [0, 2, 3, 5, 7, 9, 10]; LYD = [0, 2, 4, 6, 7, 9, 11]; MIX = [0, 2, 4, 5, 7, 9, 10]; LOC = [0, 1, 3, 5, 6, 8, 10]; BLU = [0, 2, 3, 5, 7, 9, 10]

# ------------------------------------------------------------------ sound sources
def hz(n): return 440.0 * 2 ** ((n - 69) / 12.0)
def _t(n): return np.arange(n) / SR
@functools.lru_cache(maxsize=512)
def _bw(kind, fc, fc2, order):
    return butter(order, [min(fc, SR * 0.45) / (SR / 2), min(fc2, SR * 0.45) / (SR / 2)] if kind == "bandpass" else min(fc, SR * 0.45) / (SR / 2), kind)
def lp(x, fc, order=2): b, a = _bw("lowpass", round(fc), 0, order); return lfilter(b, a, x)
def hp(x, fc, order=2): b, a = _bw("highpass", round(fc), 0, order); return lfilter(b, a, x)
def bp(x, f1, f2, order=2): b, a = _bw("bandpass", round(f1), round(f2), order); return lfilter(b, a, x)
def adsr(n, a, d, s, r):
    e = np.full(n, s, dtype=float); na, nd, nr = int(a * SR), int(d * SR), int(r * SR); na = min(na, n); e[:na] = np.linspace(0, 1, na, endpoint=False)
    k = min(nd, n - na); e[na:na + k] = 1 + (s - 1) * np.linspace(0, 1, nd)[:k] if k > 0 else e[na:na + k]; nr = min(nr, n); e[n - nr:] *= np.linspace(1, 0, nr); return e
def phase(f, n, vib=0.0, rate=5.5, delay=0.18):
    t = _t(n); return 2 * np.pi * np.cumsum(f * (1 + vib * np.sin(2 * np.pi * rate * t) * np.clip((t - delay) / 0.25, 0, 1))) / SR
def saw_p(ph): return 2 * ((ph / (2 * np.pi)) % 1.0) - 1
def sq_p(ph, pw=0.5): return np.where((ph / (2 * np.pi)) % 1.0 < pw, 1.0, -1.0)
def fenv(x, f_hi, f_lo, tau):
    """Filter envelope: bright at the attack, darker in the sustain (cross-fade between two low-passed copies)."""
    e = np.exp(-_t(len(x)) / tau); return lp(x, f_hi) * e + lp(x, f_lo) * (1 - e)
_R = np.random.RandomState(7)
def noise(n): return _R.uniform(-1, 1, n)

def i_saw(n, d, v=1.0):                                         # bright brassy lead: three detuned saws + sub
    N = int(d * SR); f = hz(n); x = sum(saw_p(phase(f * r, N, 0.006) + p) for r, p in ((1, 0), (1.007, 2.0), (0.993, 4.0))) / 3 + 0.3 * sq_p(phase(f / 2, N))
    return fenv(x, 2200 + 3800 * v, 1500, 0.22) * adsr(N, 0.012, 0.12, 0.72, min(0.09, d / 3)) * 0.55
def i_square(n, d, v=1.0):                                      # hollow chip lead with vibrato
    N = int(d * SR); f = hz(n); x = sq_p(phase(f, N, 0.008), 0.33) + 0.5 * sq_p(phase(f * 1.005, N, 0.008), 0.5) + 0.25 * np.sin(phase(f * 2, N))
    return fenv(x, 5200, 2400, 0.3) * adsr(N, 0.006, 0.08, 0.6, min(0.06, d / 3)) * 0.4
def i_epiano(n, d, v=1.0):                                      # FM electric piano
    N = int((d + 0.35) * SR); f = hz(n); t = _t(N); ph = 2 * np.pi * f * t
    x = np.sin(ph + (2.2 * v * np.exp(-t * 7) + 0.35) * np.sin(ph)) + 0.18 * np.sin(14 * ph) * np.exp(-t * 28)
    e = np.exp(-t * 2.0); nd = int(d * SR); e[nd:] *= np.linspace(1, 0, N - nd); return x * e * adsr(N, 0.003, 0.01, 1, 0.01) * 0.55
def i_glock(n, d, v=1.0):                                       # glockenspiel (sounds an octave up)
    N = int(max(d, 0.9) * SR); t = _t(N); ph = 2 * np.pi * hz(n + 12) * t; return np.sin(ph + 1.3 * np.exp(-t * 9) * np.sin(3.52 * ph)) * np.exp(-t * 4.5) * adsr(N, 0.001, 0.01, 1, 0.05) * 0.5
def i_marimba(n, d, v=1.0):
    N = int(max(d, 0.5) * SR); t = _t(N); ph = 2 * np.pi * hz(n) * t; x = np.sin(ph) * np.exp(-t * 8) + 0.35 * np.sin(3.98 * ph) * np.exp(-t * 26) + 0.2 * lp(noise(N), 3000) * np.exp(-t * 180)
    return x * adsr(N, 0.001, 0.01, 1, 0.04) * 0.75
def i_vibes(n, d, v=1.0):
    N = int((d + 0.6) * SR); t = _t(N); ph = 2 * np.pi * hz(n) * t; x = (np.sin(ph) + 0.28 * np.sin(4 * ph) * np.exp(-t * 6)) * np.exp(-t * 2.2) * (1 + 0.25 * np.sin(2 * np.pi * 5 * t))
    return x * adsr(N, 0.002, 0.01, 1, 0.25) * 0.6
def i_growl(n, d, v=1.0):                                       # low, bored, slightly overdriven
    N = int(d * SR); f = hz(n); x = np.tanh(2.8 * (saw_p(phase(f, N, 0.004)) + saw_p(phase(f * 1.011, N) + 1.0))); return fenv(x, 4600, 1900, 0.2) * adsr(N, 0.02, 0.1, 0.8, min(0.1, d / 3)) * 0.42
def i_whistle(n, d, v=1.0):
    N = int(d * SR); x = np.sin(phase(hz(n + 12), N, 0.012, 5.0, 0.12)) + 0.05 * bp(noise(N), 2500, 6000); return x * adsr(N, 0.04, 0.05, 0.85, min(0.1, d / 3)) * 0.42
def i_bell(n, d, v=1.0):                                        # glassy inharmonic bell, long ring
    N = int((d + 2.0) * SR); t = _t(N); ph = 2 * np.pi * hz(n) * t; x = np.sin(ph + 1.6 * np.exp(-t * 2.5) * np.sin(1.414 * ph)) + 0.3 * np.sin(2.76 * ph) * np.exp(-t * 4)
    return x * np.exp(-t * 1.6) * adsr(N, 0.002, 0.01, 1, 0.4) * 0.5
def ks(n, d, bright=4500, damp=0.996):                          # Karplus-Strong plucked string, pitch-corrected
    f = hz(n); P = max(2, int(SR / f)); L = int(d * SR * 1.02) + P + 8; x = np.zeros(L); x[:P] = lp(noise(P + 64), bright)[64:]
    a = np.zeros(P + 2); a[0] = 1; a[P] = -0.5 * damp; a[P + 1] = -0.5 * damp; y = lfilter([1.0], a, x); ratio = f * (P + 0.5) / SR
    N = int(d * SR); y = np.interp(np.arange(N) * ratio, np.arange(L), y, right=0.0); return y / (np.max(np.abs(y)) + 1e-9)
def i_harp(n, d, v=1.0): N = max(d, 1.2); return ks(n, N, 5200, 0.997) * adsr(int(N * SR), 0.001, 0.01, 1, 0.2) * 0.6
def i_pizz(n, d, v=1.0): N = max(0.3, min(d, 0.45)); return ks(n, N, 2600, 0.985) * np.exp(-_t(int(N * SR)) * 7) * 0.8
def i_pluck(n, d, v=1.0):                                       # short synth pluck for arpeggios
    N = int(max(d, 0.16) * SR); f = hz(n); x = saw_p(phase(f, N)) + 0.6 * sq_p(phase(f * 1.004, N), 0.4); return fenv(x, 6000, 700, 0.05) * np.exp(-_t(N) * 9) * adsr(N, 0.002, 0.01, 1, 0.03) * 0.5
def i_stab(n, d, v=1.0):                                        # string stab
    N = int(max(d, 0.14) * SR); f = hz(n); x = sum(saw_p(phase(f * r, N) + p) for r, p in ((1, 0), (1.008, 1.3), (0.992, 2.9), (2.0, 0.7))) / 4; return lp(x, 3800) * adsr(N, 0.012, 0.06, 0.55, min(0.07, d / 2)) * 0.6
def i_bass(n, d, v=1.0):
    N = int(d * SR); f = hz(n); x = np.sin(phase(f, N)) + 0.55 * lp(saw_p(phase(f, N)), 520) + 0.2 * lp(sq_p(phase(f * 2, N)), 900) * np.exp(-_t(N) * 12)
    return np.tanh(1.4 * x) * (0.45 + 0.55 * np.exp(-_t(N) * 3.5)) * adsr(N, 0.004, 0.05, 0.85, min(0.05, d / 3)) * 0.7
def i_upright(n, d, v=1.0): N = max(d, 0.4); return (ks(n, N, 1400, 0.992) * 0.8 + 0.5 * np.sin(phase(hz(n), int(N * SR))) * np.exp(-_t(int(N * SR)) * 5)) * adsr(int(N * SR), 0.002, 0.01, 1, 0.06) * 0.8
def i_sub(n, d, v=1.0): N = int(d * SR); return (np.sin(phase(hz(n), N)) + 0.15 * np.sin(phase(hz(n) * 2, N))) * adsr(N, 0.08, 0.1, 0.9, min(0.25, d / 3)) * 0.7
def i_strings(n, d, v=1.0):
    N = int((d + 0.5) * SR); f = hz(n); x = sum(saw_p(phase(f * r, N, 0.004, 5.2) + p) for r, p in ((1, 0), (1.005, 1.1), (0.995, 2.3), (1.009, 3.9), (0.5, 0.4))) / 5
    return lp(x, 2400) * adsr(N, 0.3, 0.2, 0.85, 0.5) * 0.5
def i_choir(n, d, v=1.0):                                       # wordless "ah": detuned saws through three formants
    N = int((d + 0.8) * SR); f = hz(n); x = sum(saw_p(phase(f * r, N, 0.01, 4.6, 0.3) + p) for r, p in ((1, 0), (1.006, 1.7), (0.994, 3.1))) / 3 + 0.05 * noise(N)
    y = bp(x, 520, 760) + 0.6 * bp(x, 950, 1250) + 0.3 * bp(x, 2300, 2900); return y * adsr(N, 0.55, 0.2, 0.9, 0.8) * 1.3
INST = dict(saw=i_saw, square=i_square, epiano=i_epiano, glock=i_glock, marimba=i_marimba, vibes=i_vibes, growl=i_growl, whistle=i_whistle, bell=i_bell, harp=i_harp, pizz=i_pizz, pluck=i_pluck, stab=i_stab,
            bass=i_bass, upright=i_upright, sub=i_sub, strings=i_strings, choir=i_choir)
_CACHE = {}
def note(inst, n, d, v=1.0):
    k = (inst, int(n), round(d, 3), round(v, 1))
    if k not in _CACHE:
        if len(_CACHE) > 3000: _CACHE.clear()
        _CACHE[k] = INST[inst](int(n), max(0.05, d), v)
    return _CACHE[k]
# ---- drum kit
def _mk_kit():
    t = _t(int(0.32 * SR)); kick = np.sin(2 * np.pi * (48 * t + (150 - 48) * 0.035 * (1 - np.exp(-t / 0.035)))) * np.exp(-t * 11) + 0.35 * lp(noise(len(t)), 5000) * np.exp(-t * 220)
    t = _t(int(0.22 * SR)); snare = 0.55 * np.sin(2 * np.pi * 192 * t) * np.exp(-t * 26) + 0.8 * bp(noise(len(t)), 1200, 7500) * np.exp(-t * 19)
    t = _t(int(0.06 * SR)); hat = hp(noise(len(t)), 7500, 4) * np.exp(-t * 85)
    t = _t(int(0.3 * SR)); ohat = hp(noise(len(t)), 6500, 4) * np.exp(-t * 13)
    t = _t(int(0.05 * SR)); rim = (np.sin(2 * np.pi * 1750 * t) + 0.5 * np.sin(2 * np.pi * 2630 * t)) * np.exp(-t * 110)
    t = _t(int(0.18 * SR)); clap = bp(noise(len(t)), 900, 3800) * (np.exp(-((t % 0.011) * 260)) * (t < 0.035) + np.exp(-(t - 0.035).clip(0) * 26) * (t >= 0.035))
    t = _t(int(0.07 * SR)); shaker = bp(noise(len(t)), 4500, 11000) * np.sin(np.pi * t / t[-1]) ** 2
    t = _t(int(0.05 * SR)); tick = np.sin(2 * np.pi * 2300 * t) * np.exp(-t * 130); tock = np.sin(2 * np.pi * 1550 * t) * np.exp(-t * 130)
    t = _t(int(0.3 * SR)); tom = np.sin(2 * np.pi * (95 * t + 60 * 0.06 * (1 - np.exp(-t / 0.06)))) * np.exp(-t * 9)
    t = _t(int(1.6 * SR)); crash = hp(noise(len(t)), 4200, 2) * np.exp(-t * 3.2)
    return dict(K=kick * 0.95, S=snare * 0.7, h=hat * 0.3, o=ohat * 0.28, r=rim * 0.5, c=clap * 0.7, s=shaker * 0.22, t=tick * 0.35, T=tock * 0.35, m=tom * 0.8, C=crash * 0.3)
KIT = _mk_kit()
#          16 steps per 4/4 bar; letters are kit pieces, '.' rest
GROOVES = {"pop": ["K.....K.K.......", "....S.......S...", "h.h.h.h.h.h.h.o."], "four": ["K...K...K...K...", "....c.......c...", "..h...h...h...o.", "s.sss.sss.sss.ss"],
           "break": ["K.....K...K.....", "....S..S.S..S...", "h.h.h.h.h.h.h.h."], "shuffle": ["K.......K.K.....", "....r.......r...", "h.h.h.h.h.h.h.h.", "..s...s...s...s."],
           "half": ["K.........K.....", "........S.......", "h...h...h...h.h."], "tick": ["t.T.t.T.t.T.t.T.", "....r.......r..r"], "snap": ["....c.......c...", "h.....h.h.....h."],
           "heart": ["K..K......K.....", "........r.......", "t...T...t...T.t."], "shimmer": ["........s.......", "..............t.", "s..............."], "drive": ["K.K.K.K.K.K.K.K.", "....S.......S...", "hhhhhhhhhhhhhhoh"], "none": [], "waltz": ["s...s...s...", "K...........", "....r...r..."], "soft": ["K.........K.....", "..s...s...s...s."]}
_IR = None
def reverb(x, wet=1.0):
    global _IR
    if _IR is None:
        n = int(1.9 * SR); r = np.random.RandomState(3); ir = r.randn(n) * np.exp(-_t(n) * 3.4); ir = lp(ir, 6000); ir[:int(0.012 * SR)] = 0; _IR = ir / np.sqrt(np.sum(ir ** 2))
    return fftconvolve(x, _IR)[:len(x)] * wet

# ------------------------------------------------------------------ themes (melodies in scale degrees: 0 = tonic, 7 = octave; (degree, beats))
R = None
THEMES = {
 "main": dict(intro="fill", scale=MAJ, root=60, bpm=126, meter=4, swing=0, groove="pop", bass=("bass", "synco"), comp=("pluck", "arp16"), pad="strings", lead=["saw", "glock"], counter="epiano",
     m=[(4, .5), (4, .5), (7, 1), (9, 1.5), (8, .5), (7, 1), (4, 1), (5, 2)], a=[(5, .5), (5, .5), (7, 1), (9, 1.5), (11, .5), (9, 1), (8, 3)], A=[0, 4, 5, 3, 0, 4, 3, 4], B=[5, 3, 0, 4, 5, 3, 4, 4]),
 "town": dict(intro="fill", scale=MAJ, root=65, bpm=108, meter=4, swing=0.3, groove="shuffle", bass=("upright", "bounce"), comp=("epiano", "stab"), pad="strings", lead=["whistle", "marimba"], counter="vibes",
     m=[(0, 1), (2, .5), (4, .5), (5, 1), (4, 1), (2, 1), (4, .5), (2, .5), (0, 2)], a=[(3, 1), (5, .5), (7, .5), (8, 1), (7, 1), (5, .5), (4, .5), (2, 1), (1, 2)], A=[0, 0, 3, 3, 0, 5, 1, 4], B=[3, 3, 0, 0, 1, 4, 0, 4]),
 "arcade": dict(intro="cold", scale=MAJ, root=57, bpm=150, meter=4, swing=0, groove="four", bass=("bass", "octave"), comp=("pluck", "arp16"), pad=None, lead=["square", "saw"], counter="glock",
     m=[(7, .5), (9, .5), (11, .5), (9, .5), (7, .5), (4, .5), (7, 1), (8, .5), (9, .5), (8, .5), (7, .5), (6, .5), (4, .5), (6, 1)], a=[(5, .5), (7, .5), (9, .5), (7, .5), (5, .5), (3, .5), (5, 1), (4, .5), (6, .5), (8, .5), (9, .5), (11, 1), (7, 1)],
     A=[0, 0, 5, 5, 3, 3, 4, 4], B=[3, 4, 5, 5, 3, 4, 0, 0]),
 "arcade2": dict(intro="fill", scale=MIX, root=62, bpm=162, meter=4, swing=0, groove="break", bass=("bass", "synco"), comp=("stab", "stab"), pad=None, lead=["saw", "square"], counter="pluck",
     m=[(0, .75), (0, .75), (2, .5), (4, 1), (6, 1), (4, .75), (4, .75), (2, .5), (0, 1), (R, 1)], a=[(7, .75), (6, .75), (4, .5), (2, 1), (4, 1), (6, .75), (4, .75), (2, .5), (0, 2)], A=[0, 6, 3, 0, 0, 6, 3, 4], B=[3, 3, 0, 0, 6, 6, 4, 4]),
 "jack": dict(intro="cold", scale=MAJ, root=62, bpm=132, meter=4, swing=0, groove="pop", bass=("bass", "octave"), comp=("epiano", "stab"), pad=None, lead=["saw", "whistle"], counter="marimba",
     m=[(0, .5), (4, .5), (7, 1), (R, .5), (7, .5), (9, .5), (7, .5), (8, 1), (4, 1), (5, .5), (4, .5), (2, 1)], a=[(0, .5), (4, .5), (7, 1), (R, .5), (9, .5), (11, .5), (9, .5), (8, 1.5), (7, .5), (7, 2)], A=[0, 3, 0, 4, 0, 3, 4, 0], B=[5, 3, 1, 4, 5, 3, 4, 4]),
 "william": dict(intro="cold", scale=DOR, root=57, bpm=96, meter=4, swing=0, groove="tick", bass=("upright", "bounce"), comp=("pizz", "pizz"), pad="strings", lead=["marimba", "vibes"], counter="pizz",
     m=[(0, .5), (2, .5), (4, .5), (2, .5), (0, .5), (2, .5), (4, .5), (7, .5), (6, .5), (4, .5), (2, .5), (4, .5), (1, 1), (R, 1)], a=[(0, .5), (2, .5), (4, .5), (2, .5), (3, .5), (5, .5), (7, .5), (9, .5), (8, .5), (7, .5), (5, .5), (4, .5), (0, 2)],
     A=[0, 0, 3, 3, 0, 0, 4, 0], B=[3, 3, 6, 6, 3, 3, 4, 4]),
 "emma": dict(scale=MAJ, root=67, bpm=92, meter=3, swing=0, groove="waltz", bass=("sub", "long"), comp=("harp", "waltz"), pad="strings", lead=["epiano", "glock"], counter="whistle",
     m=[(4, 1), (7, 1), (9, 1), (8, 2), (7, 1)], a=[(5, 1), (7, 1), (4, 1), (2, 3)], A=[0, 5, 3, 4, 0, 5, 3, 0], B=[3, 0, 3, 4, 5, 3, 4, 4]),
 "tyler": dict(intro="fill", scale=BLU, root=52, bpm=84, meter=4, swing=0.33, groove="half", bass=("bass", "walk"), comp=("epiano", "stab"), pad=None, lead=["growl", "growl"], counter="vibes",
     m=[(R, 1), (7, .5), (6, .5), (4, 1.5), (2, .5), (4, .5), (2, .5), (0, 3)], a=[(R, 1), (7, .5), (6, .5), (4, 1), (6, 1), (4, .5), (3, .5), (2, 1), (0, 2)], A=[0, 0, 3, 3, 0, 0, 4, 0], B=[5, 5, 3, 3, 5, 5, 4, 4]),
 "sneaky": dict(intro="fill", scale=MIN, root=55, bpm=92, meter=4, swing=0.3, groove="snap", bass=("upright", "walk"), comp=("pizz", "offbeat"), pad=None, lead=["vibes", "marimba"], counter="pizz",
     m=[(0, .5), (R, .5), (2, .5), (R, .5), (3, .5), (2, .5), (0, 1), (R, 1), (4, .5), (3, .5), (2, .5), (R, .5), (-1, 1)], a=[(0, .5), (R, .5), (2, .5), (R, .5), (3, .5), (4, .5), (5, 1), (R, .5), (4, .5), (3, .5), (2, .5), (0, 2)],
     A=[0, 0, 3, 0, 0, 5, 4, 0], B=[3, 3, 0, 0, 5, 5, 4, 4]),
 "mystery": dict(intro="chord", scale=LYD, root=58, bpm=66, meter=4, swing=0, groove="shimmer", bass=("sub", "long"), comp=("bell", "slowarp"), pad="choir", lead=["bell", "vibes"], counter="harp",
     m=[(4, 2), (3, 1), (6, 1), (4, 3), (R, 1)], a=[(7, 2), (6, 1), (3, 1), (1, 4)], A=[0, 1, 0, 1, 5, 1, 0, 0], B=[5, 5, 1, 1, 5, 1, 0, 0]),
 "virus": dict(intro="chord", scale=LOC, root=50, bpm=72, meter=4, swing=0, groove="heart", bass=("sub", "drone"), comp=("pluck", "glitch"), pad="choir", lead=["bell", "growl"], counter="stab",
     m=[(7, 3), (8, 1), (7, 2), (4, 2)], a=[(7, 1.5), (8, .5), (10, 2), (8, 1), (4, 3)], A=[0, 5, 1, 0, 3, 5, 1, 0], B=[5, 3, 1, 4, 5, 6, 1, 0]),
 "chase": dict(intro="cold", scale=MIN, root=52, bpm=168, meter=4, swing=0, groove="drive", bass=("bass", "ost16"), comp=("stab", "offbeat"), pad=None, lead=["saw", "square"], counter="stab",
     m=[(0, .5), (0, .5), (7, .5), (0, .5), (6, .5), (0, .5), (4, .5), (5, .5), (4, 1), (2, 1), (3, .5), (2, .5), (0, 1)], a=[(0, .5), (0, .5), (7, .5), (0, .5), (8, .5), (0, .5), (7, .5), (6, .5), (4, 1.5), (6, .5), (7, 2)],
     A=[0, 0, 5, 5, 3, 3, 4, 4], B=[5, 6, 0, 0, 5, 6, 4, 4]),
 "wonder": dict(intro="cold", scale=MAJ, root=63, bpm=80, meter=4, swing=0, groove="soft", bass=("sub", "long"), comp=("harp", "harp"), pad="strings", lead=["glock", "whistle"], counter="epiano",
     m=[(0, 1), (4, 1), (8, 1.5), (7, .5), (6, 1), (4, 1), (5, 2)], a=[(1, 1), (5, 1), (9, 1.5), (8, .5), (7, 2), (4, 2)], A=[0, 2, 3, 4, 0, 2, 3, 0], B=[3, 4, 2, 5, 3, 4, 0, 0]),
}
ALIASES = {"school": "town", "game": "arcade", "tension": "virus", "tunnel": "chase"}
# styles an episode may ask for more than once -> themes handed out in this order before a new melody is written (variant)
FAMILY = {"school": ["town", "jack", "william", "emma", "main"], "town": ["town", "jack", "william", "emma"], "game": ["arcade", "arcade2"], "arcade": ["arcade", "arcade2"], "sneaky": ["sneaky", "tyler"],
          "mystery": ["mystery"], "tension": ["virus"], "tunnel": ["chase"], "chase": ["chase"], "wonder": ["wonder", "emma", "main"]}

def deg(scale, root, d): return root + scale[int(d) % 7] + 12 * (int(d) // 7)
def chord(scale, root, c): return [deg(scale, root, c), deg(scale, root, c + 2), deg(scale, root, c + 4)]
def _seq(m, k): return [(None if d is None else d + k, b) for d, b in m]
def _inv(m):
    ax = next(d for d, b in m if d is not None); return [(None if d is None else 2 * ax - d, b) for d, b in m]
def _cad(m, per2):
    m = list(m); i = max(k for k, (d, b) in enumerate(m) if d is not None); d, b = m[i]; m[i] = (7 if d >= 4 else 0, b); return m
def _new_motif(r, like, cds):
    """A new melody on the rhythm of `like`: steps and small leaps, chord tones on the strong beats."""
    out = []; d = int(r.choice([2, 4, 7])); at = 0.0; per = sum(b for _, b in like) / 2
    for d0, b in like:
        if d0 is None and r.rand() < 0.7: out.append((None, b)); at += b; continue
        c = cds[0 if at < per else 1]
        if at % 2 == 0: d = min([c + o for o in (0, 2, 4, 7, 9, 11)], key=lambda x: abs(x - d) + 0.3 * r.rand())
        else: d += int(r.choice([-2, -1, -1, 1, 1, 2, 3]))
        d = max(-1, min(11, d)); out.append((d, b)); at += b
    return out

def compose(seconds, theme="town", seed=0, variant=0):
    theme = ALIASES.get(theme, theme); T = THEMES[theme]; r = np.random.RandomState(4000 + 131 * seed + 977 * variant)
    scale = T["scale"]; root = T["root"] + [0, 2, -2, 3, -3, 1, -1][seed % 7] + (0 if not variant else [5, -4, 7, -5][variant % 4]); bpm = T["bpm"] * (1 + 0.035 * ((seed * 5) % 5 - 2) / 2); beat = 60.0 / bpm
    M = T["meter"]; bar = M * beat; steps = 4 * M; st = beat / 4; sw = T["swing"] * st * 2 if M == 4 else 0
    m, a = T["m"], T["a"]; PA, PB = list(T["A"]), list(T["B"])
    if variant:
        PA = PA[2 * (variant % 3):] + PA[:2 * (variant % 3)]; PA[-1] = 4 if PA[-1] != 0 else 0; m = _new_motif(r, T["m"], PA[0:2]); a = _new_motif(r, T["a"], PA[2:4])
    phrA = [m, a, m, _cad(a, M)]; phrB = [_seq(m, 2), _seq(a, 1), _inv(m), _cad(_seq(a, -1), M)]
    nbars = max(2, int(np.ceil(seconds / bar)))
    # ---- form: list of (section, level) per 8 bars
    if nbars <= 6: form = [("A", 2)]
    elif nbars <= 11: form = [("intro", 0), ("A", 2)]
    else:
        form = [("intro", 0), ("A", 1), ("B", 2), ("A", 2), ("B", 3), ("brk", 0), ("A", 3), ("B", 2), ("A", 2), ("brk", 0), ("B", 3), ("A", 3)]
    ikind = T.get("intro", "chord")
    if ikind == "cold" and form[0][0] == "intro": form = form[1:]
    plan = []                                                   # per bar: (section, level, bar-in-section, chord degree, lead choice)
    k = 0
    while len(plan) < nbars:
        sec, lvl = form[k % len(form)] if k < len(form) else (("A", 2), ("B", 3), ("A", 3), ("brk", 0))[k % 4]; n = {"intro": 1, "brk": 4}.get(sec, 8); prog = PB if sec == "B" else PA
        for b in range(n): plan.append((sec, lvl, b, prog[b % 8], n, k))
        k += 1
    plan = plan[:nbars]
    L = int(nbars * bar * SR) + 3 * SR; bus = {k_: np.zeros(L) for k_ in ("drums", "bass", "comp", "pad", "lead", "ctr")}
    def put(b, x, t, g=1.0):
        i = int(t * SR)
        if i < 0 or i >= L: return
        x = x[:L - i]; bus[b][i:i + len(x)] += x * g
    def stime(s): return s * st + (sw if (M == 4 and s % 4 == 2) else 0.0)
    glitch_r = np.random.RandomState(99 + seed)
    LIFT = [0, 0, 0, 0, 0, 0, 2, 2, 2, 2, -1, -1]              # later sections change key, so a long bed never plays the same eight bars twice
    for bi, (sec, lvl, b, c, nsec, k) in enumerate(plan):
        rt = root + LIFT[k % 12]; orn = np.random.RandomState(31 * k + b + 7 * seed)
        t0 = bi * bar; ch = chord(scale, rt, c); last_of_sec = b == nsec - 1; prog_frac = bi / max(1, nbars - 1)
        # ---- drums
        g = GROOVES["waltz" if M == 3 else T["groove"]] if M == 4 or T["groove"] in ("waltz", "none") else GROOVES["waltz"]
        if sec == "intro" and ikind == "fill":                 # pickup: a drum fill into the first bar of the tune
            for s in range(steps // 2, steps): put("drums", KIT["m" if s % 4 < 2 else ("S" if T["groove"] not in ("snap", "shuffle") else "r")], t0 + stime(s), 0.45 + 0.07 * (s - steps // 2))
            put("drums", KIT["K"], t0, 0.8)
        if sec != "intro" and not (sec == "brk" and T["groove"] not in ("tick", "heart", "snap", "shimmer")):
            for row in g:
                if lvl <= 1 and row is not g[0] and len(g) > 2 and row is g[-1] and T["groove"] in ("four", "shuffle"): continue
                for s in range(steps):
                    p = row[s % len(row)]
                    if p == ".": continue
                    if lvl <= 1 and p in "KS" and T["groove"] in ("pop", "break", "drive") and s % 8 not in (0, 4): continue      # lighter kit in the first A
                    acc = 1.0 if s % 4 == 0 else 0.78
                    if T["groove"] == "heart": acc *= 0.6 + 0.6 * prog_frac
                    put("drums", KIT[p], t0 + stime(s), acc)
            if last_of_sec and lvl >= 2 and T["groove"] in ("pop", "four", "break", "drive", "shuffle", "half"):
                for s in range(steps - 4, steps): put("drums", KIT["S" if s % 2 == 0 else "m"], t0 + stime(s), 0.5 + 0.1 * (s - steps + 4))
            if b == 0 and lvl >= 2 and sec in ("A", "B") and T["groove"] in ("pop", "four", "break", "drive"): put("drums", KIT["C"], t0, 0.8)
        # ---- bass
        bi_, bp_ = T["bass"]; bn = ch[0] - 12
        while bn > 47: bn -= 12
        while bn < 33: bn += 12
        if sec == "intro" and bp_ not in ("drone", "long"): put("bass", note(bi_, bn, bar * 0.9), t0, 0.8)
        elif bp_ == "long" or sec == "brk":
            if (bi // 2) % 2 and M == 4 and sec != "brk": put("bass", note(bi_, bn, bar * 0.55), t0, 1.0); put("bass", note(bi_, bn + 7 if bn + 7 <= 50 else bn - 5, bar * 0.58), t0 + bar / 2, 0.85)      # every second phrase the bass moves
            else: put("bass", note(bi_, bn, bar * 1.08), t0, 1.0)
        elif bp_ == "drone": put("bass", note(bi_, bn, bar * 1.02), t0, 1.0); put("bass", note(bi_, bn + (6 if b % 4 == 3 else 7), bar * 1.02), t0, 0.35)
        elif bp_ == "synco":
            for s, o, ln in ((0, 0, 5), (6, 0, 2), (8, 0, 3), (11, 12, 2), (14, 7, 2)): put("bass", note(bi_, bn + o, ln * st * 0.9), t0 + stime(s), 1.0 if s == 0 else 0.85)
        elif bp_ == "octave":
            for s in range(0, steps, 2): put("bass", note(bi_, bn + (12 if s % 4 == 2 else 0), st * 1.7), t0 + stime(s), 0.95 if s % 4 == 0 else 0.8)
        elif bp_ == "bounce":
            for s, o in (((0, 0), (4, 0), (8, 7), (12, 0)) if b % 4 != 3 else ((0, 0), (4, 7), (8, 12), (12, 7))): put("bass", note(bi_, bn + o - (12 if o == 7 and bn + 7 > 50 else 0), beat * (0.9 if s in (0, 8) else 0.45)), t0 + stime(s), 1.0 if s in (0, 8) else 0.6)
        elif bp_ == "walk":
            nx = plan[bi + 1][3] if bi + 1 < len(plan) else c
            for q, dd in enumerate((c, c + 2, c + 4, nx - 1 if nx <= c else nx + 1)[:M]):
                n_ = deg(scale, rt, dd) - 12
                while n_ > 50: n_ -= 12
                while n_ < 33: n_ += 12
                put("bass", note(bi_, n_, beat * 0.85), t0 + q * beat, 1.0 if q == 0 else 0.85)
        elif bp_ == "ost16":
            for s in range(steps): put("bass", note(bi_, bn + {6: 12, 3: 7, 11: 7, 12: 10, 14: 12}.get(s, 0), st * 0.9), t0 + s * st, 1.0 if s % 4 == 0 else 0.7)
        # ---- accompaniment
        ci, cp = T["comp"]; up = [ch[0], ch[1], ch[2], ch[0] + 12, ch[1] + 12, ch[2] + 12]
        while up[0] < 55: up = [x + 12 for x in up]
        while up[0] > 66: up = [x - 12 for x in up]
        if sec == "intro" or lvl >= 1 or sec == "brk":
            cv = 0.7 if lvl <= 1 else 1.0
            if cp == "arp16" and sec != "brk":
                pat = [0, 2, 3, 2, 1, 2, 3, 4] if bi % 2 == 0 else [0, 1, 3, 1, 2, 3, 4, 3]
                for s in range(0, steps, 1 if lvl >= 2 else 2): put("comp", note(ci, up[pat[s % 8] % 6] + 12, st * 1.5), t0 + stime(s), cv * (0.8 if s % 4 == 0 else 0.55))
            elif cp == "arp16":
                for s in range(0, steps, 4): put("comp", note(ci, up[(s // 4) % 3] + 12, beat), t0 + s * st, 0.6)
            elif cp == "stab":
                for s in ((2, 6, 10, 14) if lvl >= 2 else (6, 14)):
                    for n_ in up[:3]: put("comp", note(ci, n_ + (12 if ci == "stab" else 0), st * 1.6), t0 + stime(s), cv * 0.42)
            elif cp == "offbeat":
                for s in ((2, 6, 10, 14) if sec != "brk" else (6, 14)): put("comp", note(ci, up[(s // 4 + bi) % 3] + 12, st * 1.8), t0 + stime(s), cv * 0.75)
                if ci == "stab" and lvl >= 2:
                    for s in (0, 3, 8, 11):
                        for n_ in up[:3]: put("comp", note(ci, n_ + 12, st * 1.3), t0 + s * st, 0.4)
            elif cp == "pizz":
                for q in range(M):
                    for n_ in (up[:3] if q in (1, 3) else up[:1]): put("comp", note(ci, n_, beat * 0.5), t0 + q * beat + (0 if q % 2 == 0 else 0), cv * (0.6 if q in (1, 3) else 0.8))
            elif cp == "waltz":
                put("comp", note(ci, up[0] - 12, beat * 2.5), t0, cv * 0.8)
                for q in (1, 2):
                    for n_ in up[1:4]: put("comp", note(ci, n_, beat * 1.2), t0 + q * beat, cv * 0.42)
            elif cp == "harp":
                seqn = [up[0] - 12, up[0], up[1], up[2], up[3], up[4], up[3], up[2]]
                for s in range(0, steps, 2): put("comp", note(ci, seqn[(s // 2 + 3 * (k % 3)) % 8] if s else seqn[0], beat * 2), t0 + s * st, cv * (0.75 if s % 8 == 0 else 0.55))
            elif cp == "slowarp":
                for q in range(M): put("comp", note(ci, up[[0, 2, 4, 1, 3, 5][(q + 2 * k) % 6]] + 12, beat * 1.5), t0 + q * beat + 0.5 * beat, cv * 0.4)
            elif cp == "glitch":
                nh = int(2 + 10 * prog_frac)
                for _ in range(nh):
                    s = int(glitch_r.randint(steps * 2)); put("comp", note(ci, up[int(glitch_r.randint(6))] + int(glitch_r.choice([12, 24, 18])), st * 0.4), t0 + s * st / 2, 0.35 + 0.3 * prog_frac)
        # ---- pad
        if T["pad"] and (b % 2 == 0):
            two = bar * 2 if not (bi + 1 < len(plan) and plan[bi + 1][3] != c) else bar
            for n_ in up[:3]: put("pad", note(T["pad"], n_, two), t0, 0.5 if lvl >= 2 else 0.65)
            if T["pad"] == "choir" and lvl >= 2: put("pad", note("choir", up[0] + 12, two), t0, 0.3)
        elif T["pad"] and bi + 0 < len(plan) and plan[bi - 1][3] != c:
            for n_ in up[:3]: put("pad", note(T["pad"], n_, bar), t0, 0.5)
        # ---- melody
        if sec in ("A", "B") or (sec == "brk" and b >= 2):
            ph = (phrB if sec == "B" else phrA)[(b // 2) % 4]; li = T["lead"][0 if (lvl < 3 and sec == "A") or (sec == "B" and lvl == 2) else 1] if sec != "brk" else T["counter"]
            lr = rt + (12 if li in ("saw", "square", "whistle", "epiano", "vibes", "marimba", "glock", "bell", "harp", "pizz", "pluck", "stab") else 0)
            while lr < 58: lr += 12
            while lr > 70: lr -= 12
            if li == "growl": lr -= 12
            if theme == "chase": lr += 12
            at = 0.0; half = b % 2
            for d, bt in ph:
                if d is not None and (at >= M) == bool(half):
                    dd = d
                    if sec == "B" and (at % 2 == 0) and bt >= 1:      # developed phrases: lean on chord tones on strong beats
                        dd = min([c + o for o in (-3, 0, 2, 4, 7, 9, 11, 14)], key=lambda x: abs(x - d))
                    tt = t0 + (at - M * half) * beat; s16 = int(round((at - M * half) * 4))
                    if M == 4 and s16 % 4 == 2: tt += sw
                    if k >= 1 and bt >= 1 and sec != "brk" and orn.rand() < (0.35 if k >= 3 else 0.2):      # ornament on repeats: split a long note with a neighbour tone
                        h2 = bt * beat / 2; d2 = dd + int(orn.choice([-1, 1, 2])); put("lead", note(li, deg(scale, lr, dd), h2 * 0.9, 1.0), tt); put("lead", note(li, deg(scale, lr, d2), h2 * 0.9, 0.8), tt + h2)
                    else: put("lead", note(li, deg(scale, lr, dd), bt * beat * (0.92 if bt >= 1 else 0.85), 1.0 if at % 2 == 0 else 0.8), tt, 1.0 if sec != "brk" else 0.6)
                    if lvl >= 3 and li != "glock" and bt >= 1 and theme not in ("virus", "tyler", "sneaky"): put("ctr", note("glock", deg(scale, lr, dd), 0.6), tt, 0.35)
                at += bt
            # counter-line on the last A and B: long guide tones a third above the chord root
            if lvl >= 3 and T["counter"] and b % 2 == 0: put("ctr", note(T["counter"], up[1] + (12 if T["counter"] in ("whistle", "epiano", "vibes") else 0), min(bar * 1.9, 3.0)), t0 + beat, 0.5)
    if theme == "virus":                                        # rising dread: a slow swell of low detuned strings and a high whine
        n_ = L; t = _t(n_); sw_ = np.clip(t / max(1.0, seconds), 0, 1) ** 1.5
        bus["pad"] += (lp(saw_p(2 * np.pi * hz(root - 12) * 1.003 * t) + saw_p(2 * np.pi * hz(root - 11) * t), 300) * (1 - sw_) + lp(saw_p(2 * np.pi * hz(root) * 1.003 * t) + saw_p(2 * np.pi * hz(root + 6) * t), 3200) * sw_) * 0.14 * (0.3 + 0.7 * sw_) * (0.6 + 0.4 * np.sin(2 * np.pi * (bpm / 60.0) * 2 * t) ** 2) + np.sin(2 * np.pi * (hz(root + 43) + 6 * np.sin(2 * np.pi * 0.13 * t)) * t) * 0.02 * sw_
    if theme == "chase":                                        # noise riser into every eighth bar
        for bi in range(7, nbars, 8):
            n_ = int(bar * SR); x = bp(noise(n_), 1500, 9000) * np.linspace(0, 1, n_) ** 2 * 0.25; put("drums", x, bi * bar)
    bus["bass"] = lp(bus["bass"], 1800); bus["pad"] = hp(bus["pad"], 140); bus["comp"] = hp(bus["comp"], 180); bus["lead"] = hp(bus["lead"], 200)
    want = dict(lead=1.0, bass=0.32 if T["bass"][0] == "sub" else (0.5 if theme in ("tyler", "chase") else 0.62), drums=0.6, comp=0.33 if theme in ("jack", "chase") else 0.5, pad=0.25 if theme in ("town", "emma") else 0.4, ctr=0.3)      # balance: every part is set against the melody
    for k_ in bus:
        act = bus[k_][np.abs(bus[k_]) > 1e-4]
        if len(act) > SR // 2: bus[k_] *= want[k_] / (np.sqrt(np.mean(act ** 2)) + 1e-9)
    dry = bus["drums"] + bus["bass"] + bus["comp"] + bus["pad"] + bus["lead"] + bus["ctr"]
    send = 0.08 * bus["drums"] + 0.3 * bus["comp"] + 0.5 * bus["pad"] + 0.35 * bus["lead"] + 0.5 * bus["ctr"]
    wet = {"mystery": 0.75, "virus": 0.7, "wonder": 0.6, "emma": 0.55, "sneaky": 0.7, "arcade": 0.55, "tyler": 0.55}.get(theme, 0.45)
    if nbars > 6:                                               # ending figure: the last bar lands on the tonic chord
        te = (nbars - 1) * bar; end = np.zeros(L); i = int(te * SR)
        for n_ in chord(scale, root, 0) + [root + 12]:
            x = note(T["comp"][0] if T["comp"][0] in ("epiano", "harp", "bell") else "epiano", n_ + 12 if n_ < 60 else n_, min(bar, 2.0)); x = x[:L - i]; end[i:i + len(x)] += x * 0.25
        dry = dry + end; send = send + end
    out = dry + reverb(send, wet); out = hp(out + 0.7 * hp(out, 4500, 1), 32); N = int(seconds * SR); out = out[:N] if len(out) >= N else np.concatenate([out, np.zeros(N - len(out))])
    fi, fo = int(min(0.25, seconds * 0.1) * SR), int(min(2.0, seconds * 0.15) * SR); out[:fi] *= np.linspace(0, 1, fi); out[N - fo:] *= np.linspace(1, 0, fo) ** 1.5
    out = out / (np.sqrt(np.mean(out ** 2)) + 1e-9) * 0.1                # every bed leaves at the same RMS (-20 dBFS); the mixer sets the final level
    pk = np.max(np.abs(out)); return out * min(1.0, 0.89 / pk) if pk > 0 else out

if __name__ == "__main__":
    import soundfile as sf
    d = sys.argv[1] if len(sys.argv) > 1 else "."; os.makedirs(d, exist_ok=True)
    for name in (sys.argv[2:] or THEMES): x = compose(20.0 if len(sys.argv) < 3 else 40.0, name); sf.write(os.path.join(d, "theme_%s.wav" % name), x, SR, subtype="PCM_16"); print(name, len(x) / SR, "s  peak %.2f" % np.max(np.abs(x)))
