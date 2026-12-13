"""Procedural composer for the Gimkit movie: every music bed is its own tune.
compose(seconds, style, seed) -> mono float array. Styles: town, arcade, sneaky, mystery, tension, chase, wonder.
Each seed picks its own key, tempo, chord progressions, motifs and song form (intro, A, A', B, break, key change),
so no two beds share a melody and no bed loops the same eight bars throughout."""
import sys, math
import numpy as np
sys.path.insert(0, "/home/user")
from make_audio import RATE, fade, decay, noise, sweep
from make_audio6 import midi, tone, put, kick, hat, pluck, pad, bell_hit

MAJ = [0, 2, 4, 5, 7, 9, 11]; MIN = [0, 2, 3, 5, 7, 8, 10]; DOR = [0, 2, 3, 5, 7, 9, 10]; LYD = [0, 2, 4, 6, 7, 9, 11]; MIX = [0, 2, 4, 5, 7, 9, 10]
STYLES = {
    #        scales        bpm        progressions (scale degrees, one chord per bar)                      lead    arp   drums    bass   pad  swing
    "town": dict(sc=[MAJ, MIX], bpm=(100, 120), pr=[[0, 5, 3, 4], [0, 3, 4, 0], [0, 4, 5, 3], [3, 4, 0, 5], [0, 2, 3, 4]], lead=["square", "saw"], arp=0.5, drums="back", bass="bounce", pad=0.7, swing=0.12),
    "arcade": dict(sc=[MAJ, MIX, DOR], bpm=(138, 160), pr=[[0, 4, 5, 3], [5, 3, 0, 4], [0, 0, 3, 4], [0, 6, 3, 4], [5, 4, 3, 4]], lead=["saw", "square"], arp=1.0, drums="four", bass="eighth", pad=0.4, swing=0.0),
    "sneaky": dict(sc=[MIN, DOR], bpm=(76, 94), pr=[[0, 0, 3, 4], [0, 5, 3, 4], [0, 3, 0, 4], [0, 6, 5, 4]], lead=["sine", "square"], arp=0.0, drums="tick", bass="walk", pad=0.0, swing=0.22),
    "mystery": dict(sc=[MIN, DOR, LYD], bpm=(56, 70), pr=[[0, 5, 3, 4], [0, 6, 5, 6], [0, 3, 5, 4], [0, 2, 5, 4]], lead=["bell"], arp=0.25, drums="none", bass="long", pad=1.6, swing=0.0),
    "tension": dict(sc=[MIN], bpm=(122, 138), pr=[[0, 0, 5, 4], [0, 1, 0, 6], [0, 5, 6, 4], [0, 0, 1, 1]], lead=["saw"], arp=0.6, drums="pulse", bass="ostinato", pad=1.2, swing=0.0),
    "chase": dict(sc=[MIN, DOR], bpm=(158, 174), pr=[[0, 5, 2, 6], [0, 6, 5, 4], [0, 3, 6, 4], [5, 6, 0, 0]], lead=["saw", "square"], arp=1.0, drums="four", bass="eighth", pad=0.3, swing=0.0),
    "wonder": dict(sc=[MAJ, LYD], bpm=(80, 98), pr=[[3, 0, 5, 4], [0, 4, 5, 3], [0, 2, 3, 0], [3, 4, 2, 5], [0, 5, 1, 4]], lead=["sine", "bell"], arp=0.6, drums="none", bass="long", pad=1.3, swing=0.0),
}
RHY = [  # motif rhythms: note starts in eighths within a two-bar (16 eighths) phrase
    [0, 2, 3, 4, 6, 8, 10, 11, 12], [0, 1, 2, 4, 6, 7, 8, 12, 14], [0, 3, 4, 6, 8, 11, 12, 14], [0, 2, 4, 5, 6, 8, 10, 12, 13, 14],
    [0, 4, 6, 7, 8, 12], [1, 2, 3, 4, 8, 9, 10, 11, 12], [0, 2, 4, 6, 8, 9, 10, 12], [0, 3, 6, 8, 11, 14], [0, 1, 4, 5, 8, 9, 12, 14]]
RHY3 = [[0, 2, 4, 6, 8, 10], [0, 3, 4, 6, 9, 10], [0, 2, 3, 6, 8, 9, 10], [0, 4, 5, 6, 10]]   # in 3/4: 12 eighths per two bars

def _deg(scale, root, d):
    return root + scale[d % 7] + 12 * (d // 7)
def _chord(scale, root, d):
    return (_deg(scale, root, d), _deg(scale, root, d + 2), _deg(scale, root, d + 4))
def _voice(n, shape, secs):
    if shape == "bell":
        a = bell_hit(midi(n), min(1.4, secs + 0.5)) * 0.9; b = pluck(n, secs, "sine", 4) * 0.5; m = max(len(a), len(b)); o = np.zeros(m); o[:len(a)] += a; o[:len(b)] += b; return o
    return pluck(n, secs, shape, 5)
def _motif(r, scale, root, prog2, rhy, top, per_bar):
    """A two-bar phrase: (eighth index, midi note, length in eighths). Steps mostly by scale step, lands on chord tones on strong beats."""
    notes = []; d = int(r.choice([0, 2, 4])) + 7
    for k, e in enumerate(rhy):
        bar = 0 if e < per_bar else 1; cd = prog2[bar]; strong = e % 4 == 0
        if strong or r.rand() < 0.3:
            cands = [cd + o for o in (0, 2, 4, 7, 9)]; d = min(cands, key=lambda c: abs(c + 7 * round((d - c) / 7) - d)); d = d + 7 * round((notes[-1][3] - d) / 7) if notes else d + 7
        else: d += int(r.choice([-2, -1, -1, 1, 1, 2]))
        d = max(5, min(top, d)); nxt = rhy[k + 1] if k + 1 < len(rhy) else 2 * per_bar
        notes.append((e, _deg(scale, root, d), max(1, min(4, nxt - e)), d))
    return notes
def compose(seconds, style="town", seed=0):
    P = STYLES[style]; r = np.random.RandomState(1000 + seed * 7919 % 100000)
    scale = P["sc"][r.randint(len(P["sc"]))]; root = 48 + int(r.randint(0, 12)); bpm = r.uniform(*P["bpm"]); beat = 60.0 / bpm; e8 = beat / 2
    waltz = style in ("wonder", "mystery") and r.rand() < 0.45; per_bar = 6 if waltz else 8; bar = per_bar * e8
    lead = P["lead"][r.randint(len(P["lead"]))]; arp_shape = ["square", "sine", "saw"][r.randint(3)]
    progs = [P["pr"][i] for i in r.permutation(len(P["pr"]))[:3]]
    RH = RHY3 if waltz else RHY
    def section(prog, hi):
        m1 = _motif(r, scale, root + 12, prog[0:2], RH[r.randint(len(RH))], 16 if hi else 13, per_bar)
        m2 = _motif(r, scale, root + 12, prog[2:4], RH[r.randint(len(RH))], 16 if hi else 13, per_bar)
        return dict(prog=prog, m=[m1, m2])
    A, B, C = section(progs[0], False), section(progs[1], True), section(progs[2 % len(progs)], False)
    form = ["intro", "A", "A2", "B", "A2", "brk", "C", "B", "A3", "brk", "B2", "A2", "C", "B"]
    out = np.zeros(int(seconds * RATE) + RATE * 3); at = 0.0; si = 0; shift = 0; nbars = 0
    while at < seconds - bar:
        kind = form[si % len(form)] if si < len(form) else ["A2", "B", "C", "brk", "B2", "A3"][int(r.randint(6))]; si += 1
        if si > 6 and kind in ("B2", "A3") and shift == 0: shift = int(r.choice([2, 3, -2]))           # key change later in the bed
        sec = {"A": A, "B": B, "C": C}.get(kind[0], A); reps = 1 if kind in ("intro", "brk") else 2
        full = kind not in ("intro", "brk"); var = kind.endswith("2") or kind.endswith("3")
        for rep in range(reps):
            for bi in range(4):
                if at >= seconds - bar * 0.5: break
                cd = sec["prog"][bi]; ch = _chord(scale, root + shift, cd); b0 = at; nbars += 1; fill = full and bi == 3 and rep == reps - 1
                # ---- pad
                if P["pad"] and (bi % 2 == 0): put(out, pad(tuple(n + 12 for n in ch), min(bar * 2, max(0.6, seconds - at))), b0, P["pad"] * (1.0 if full else 1.3))
                # ---- bass
                bn = ch[0] - 12; kindb = P["bass"]
                if kindb == "long": put(out, pluck(bn, bar * 0.95, "sine", 1.2), b0, 1.5)
                elif kindb == "bounce":
                    for q in range(0, per_bar, 2): put(out, pluck(bn + (7 if q % 4 == 2 else 0), beat * 0.8, "square", 3.5), b0 + q * e8, 1.1 if full else 0.7)
                elif kindb == "eighth" and full:
                    for q in range(per_bar): put(out, pluck(bn + (12 if q % 4 == 3 else 0), e8 * 0.85, "saw", 7), b0 + q * e8, 0.95)
                elif kindb == "eighth": put(out, pluck(bn, bar * 0.9, "saw", 2), b0, 1.0)
                elif kindb == "walk":
                    for q, st_ in zip(range(0, per_bar, 2), (0, 2, 4, 5)): put(out, pluck(_deg(scale, root + shift - 12, cd + st_), beat * 0.7, "sine", 4), b0 + q * e8 + (0 if q % 4 == 0 else 0), 1.5)
                elif kindb == "ostinato":
                    for q in range(per_bar): put(out, pluck(bn + (1 if q in (6, 7) and bi % 2 else 0), e8 * 0.5, "saw", 6), b0 + q * e8, 0.9 + 0.5 * min(1.0, at / max(1.0, seconds)))
                # ---- arpeggio
                if P["arp"] and (full or kind == "brk"):
                    pat = [0, 1, 2, 1] if nbars % 2 else [0, 2, 1, 2]
                    for q in range(per_bar):
                        if kind == "brk" and q % 2: continue
                        put(out, pluck(ch[pat[q % 4]] + 12, e8 * 0.9, arp_shape, 9), b0 + q * e8 + (P["swing"] * e8 if q % 2 else 0), 0.42 * P["arp"])
                # ---- drums
                d = P["drums"]
                if d != "none" and kind != "intro":
                    for q in range(per_bar):
                        t = b0 + q * e8 + (P["swing"] * e8 if q % 2 else 0)
                        if d == "four":
                            if q % 2 == 0 and kind != "brk": put(out, kick(), t, 0.8)
                            if q % 2 == 1: put(out, hat(q == per_bar - 1), t, 0.8)
                            if q % 8 == 4 and full: put(out, fade(decay(noise(0.12), 22) * 0.35, 0.001, 0.03), t, 1.0)
                        elif d == "back":
                            if q in (0, 5) and kind != "brk": put(out, kick(), t, 0.7)
                            if q % 4 == 2 and full: put(out, fade(decay(noise(0.1), 26) * 0.3, 0.001, 0.03), t, 0.9)
                            if q % 2 == 1: put(out, hat(), t, 0.6)
                        elif d == "tick":
                            if q % 4 == 3 or (q == 6 and bi == 3): put(out, hat(), t, 0.6)
                        elif d == "pulse":
                            if q % 2 == 0: put(out, kick(), t, 0.5 + 0.5 * min(1.0, at / max(1.0, seconds * 0.8)))
                        if fill and q >= per_bar - 3 and d in ("four", "back"): put(out, fade(decay(noise(0.07), 40) * 0.3, 0.001, 0.02), t, 0.8)
                # ---- melody
                if full or (kind == "brk" and bi >= 2):
                    mot = sec["m"][(bi // 2) % 2]
                    for (e, n, ln, d_) in mot:
                        if (e < per_bar) != (bi % 2 == 0): continue
                        if var and r.rand() < 0.22: n += int(r.choice([-2, 2, 3, -3, 12 if kind.endswith("3") else 0]))
                        if var and r.rand() < 0.1: continue
                        ee = e % per_bar; t = b0 + ee * e8 + (P["swing"] * e8 if ee % 2 else 0)
                        put(out, _voice(n + shift, lead, ln * e8 * 1.15), t, 0.85)
                        if lead != "bell" and style in ("town", "arcade", "wonder") and ee % 4 == 0: put(out, bell_hit(midi(n + shift + 12), 0.25), t, 0.18)
                at += bar
    out = out[:int(seconds * RATE)]
    if style == "tension": out += (np.sin(2 * np.pi * 55 * np.arange(len(out)) / RATE) * 0.07) * np.linspace(0.2, 1.0, len(out))
    return fade(out, 0.4, min(2.0, seconds * 0.2))
