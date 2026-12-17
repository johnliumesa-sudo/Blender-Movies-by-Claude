"""Soundtrack (music + effects, no voices) and voice script for a Gimkit movie episode.
usage: python gk_audio.py ep1_cues.json out_dir N   -> out_dir/epN_music.wav, epN_fx.wav, beds/NN_theme.flac, soundtrack_epN.wav (music + effects), voice_script_epN.md
All 44.1 kHz mono. gk_mix.py lays the voices on top and sets the levels."""
import sys, os, json, math, wave
try: import scipy, soundfile
except ImportError:                                             # the composer needs scipy + soundfile: re-run under the audio venv
    if __name__ == "__main__" and os.path.isfile("/home/user/vtts/bin/python") and sys.executable != "/home/user/vtts/bin/python": os.execv("/home/user/vtts/bin/python", ["/home/user/vtts/bin/python"] + sys.argv)
    raise
import numpy as np
sys.path.insert(0, "/home/user")
import make_audio as ma
from make_audio import RATE, fade, decay, noise, sweep, bonk, thud, boom, crash, whoosh, creak, beeps, steps, rumble, hum, wind, fall, door, click
from make_audio6 import midi, tone, put, kick, hat, pluck, pad, bell_hit, chime, sparkle, cheer, ring, crowd

def arp_song(seconds, bpm, chords, lead, drive=1.0, shape="square", drums=True, oct_=0):
    """An original bouncy chip-pop loop: bass on the beat, arpeggio on the eighths, a lead line on top."""
    beat = 60.0 / bpm; half = beat / 2; out = np.zeros(int(seconds * RATE) + RATE); i, at = 0, 0.0
    while at < seconds - beat:
        ch = chords[(i // 8) % len(chords)]
        if i % 2 == 0:
            put(out, pluck(ch[0] - 12 + oct_, beat * 0.9, "square", 3), at, 1.2)
            if drums and drive > 0.3: put(out, kick(), at, 0.8 * drive)
        elif drums: put(out, hat(i % 8 == 7), at, 0.8 * drive)
        if drums and i % 8 == 4 and drive > 0.5: put(out, fade(decay(noise(0.12), 22) * 0.35, 0.001, 0.03), at, 1.0)
        put(out, pluck(ch[(i % 4) % len(ch)] + 12 + oct_, half * 0.9, shape, 9), at, 0.45)
        n = lead[i % len(lead)] if lead else None
        if n: put(out, pluck(n + 12 + oct_, half * 1.7, "saw", 5), at, 0.9); put(out, bell_hit(midi(n + 24 + oct_), 0.25), at, 0.25)
        if i % 16 == 0: put(out, pad(ch, min(beat * 8, max(0.5, seconds - at))), at, 0.9)
        at += half; i += 1
    return fade(out[:int(seconds * RATE)], 0.05, 1.5)
C, F, G, Am, Dm, Em = (60, 64, 67), (65, 69, 72), (67, 71, 74), (57, 60, 64), (62, 65, 69), (64, 67, 71)
MAIN = [72, None, 76, 79, None, 76, 77, 79, 81, None, 79, 76, 74, None, 72, None, 69, None, 72, 76, None, 72, 74, 76, 79, None, 77, 74, 72, None, None, None]
GAME = [76, 79, 84, 79, 76, 79, 83, 79, 77, 81, 84, 81, 79, 83, 86, 83]
import gk_music
# Music beds are named by theme (see gk_music.THEMES). The old style names stay usable in the BEDS tables: an episode that
# asks for the same style twice is handed the next theme of that family, then a newly written melody, never the same bed.
school, game, sneaky, mystery, tension, tunnel, wonder = "school", "game", "sneaky", "mystery", "tension", "tunnel", "wonder"
def plan_beds(ep, starts=None):
    """BEDS[ep] -> [dict(first, last, theme, variant, label, vol)], every bed a different tune. Beds whose shots are not in `starts` are dropped."""
    used = {}; out = []
    for first, last, make, vol in BEDS[ep]:
        if starts is not None and (first not in starts or last not in starts): continue
        name = make if isinstance(make, str) else getattr(make, "__name__", "town")
        fam = [name] if name in gk_music.THEMES else gk_music.FAMILY.get(name, [gk_music.ALIASES.get(name, "town")])
        theme = next((t for t in fam if t not in used), None); variant = 0
        if theme is None: theme = fam[0]; variant = used[theme]
        used[theme] = used.get(theme, 0) + 1; out.append(dict(first=first, last=last, theme=theme, variant=variant, label=theme + ("~v%d" % variant if variant else ""), vol=vol))
    return out
def school_bell(): return fade(sum(decay(tone(f, 2.2), 2.5) for f in (880, 1320, 1760)) * 0.12 * (1 + 0.6 * np.sign(tone(22, 2.2))), 0.005, 0.3)
def portal(s=6.0): return fade(sweep(60, 420, s, "saw") * 0.12 * np.linspace(0.2, 1, int(s * RATE)) + hum(s, 90)[:int(s * RATE)] * 0.4, 0.2, 0.3)
def zap(): return fade(decay(sweep(2400, 200, 0.5, "saw"), 5) * 0.4 + decay(noise(0.5), 6) * 0.3, 0.001, 0.1)
def glitchy(s=1.5):
    out = np.zeros(int(s * RATE)); r = np.random.RandomState(4)
    for k in range(int(s * 14)): put(out, fade(tone(r.choice([180, 360, 720, 95, 1440]), 0.05, "square") * 0.25, 0.001, 0.005), k / 14.0)
    return out
def buzz(): return np.concatenate([fade(tone(150, 0.35, "square") * 0.18, 0.01, 0.03), np.zeros(int(0.2 * RATE))] * 3)
def ding(): return fade(decay(tone(1320, 0.8) + tone(1980, 0.8) * 0.5, 4) * 0.3, 0.002, 0.1)
def bus(s=6.0): return fade(hum(s, 48)[:int(s * RATE)] * 0.8 + noise(s, 40)[:int(s * RATE)] * 0.15, 0.8, 1.2)
def whistle(): return fade(sweep(900, 1500, 1.2) * 0.25, 0.05, 0.2)
def birds(s):
    out = np.zeros(int(s * RATE)); r = np.random.RandomState(2)
    for k in range(int(s * 1.2)): f = r.uniform(2200, 3800); put(out, fade(sweep(f, f * r.uniform(0.8, 1.3), 0.12) * 0.07, 0.01, 0.04), r.uniform(0, s - 0.3))
    return out
FX = dict(bonk=bonk, thud=thud, boom=boom, crash=crash, whoosh=whoosh, creak=creak, door=door, click=click, bell=school_bell, portal=portal, zap=zap, glitch=glitchy, buzz=buzz, ding=ding, bus=bus, whistle=whistle,
          cheer=lambda: cheer(2.0), crowd=lambda: crowd(8.0), sparkle=lambda: sparkle(2.0), beeps=lambda: beeps(4), fall=lambda: fall(3.0), steps=lambda: steps(4.0, 3.0, "walk"), run=lambda: steps(2.0, 6.0), chime=lambda: chime(1.6),
          birds=lambda: birds(14.0), rumble=lambda: rumble(6.0), keys=lambda: steps(6.0, 9.0, "run") * 0.25)
BEDS = {1: [("crane_school", "credits_lab", "main", 0.9), ("arrival", "class_start", "jack", 0.4), ("game_cut1", "game_cut1", "arcade", 0.8), ("class_play", "class_play", "william", 0.35), ("game_cut2", "game_cut2", "arcade2", 0.85),
            ("class_end", "class_end", "emma", 0.45), ("lunch_dare", "lunch_dare", "tyler", 0.5), ("lunch_threat", "lunch_threat", "tyler", 0.5), ("afternoon", "afternoon", "wonder", 0.45), ("dusk_ext", "lab_door", "sneaky", 0.8),
            ("lab_reveal", "screen_peek", "mystery", 0.8), ("button", "sucked", "virus", 0.9), ("tunnel", "tunnel", "chase", 0.9), ("landing", "landing", "town", 0.7)]}
CUES = {1: [("crane_school", 0, "birds", 0.8), ("crane_school", 8, "bus", 0.6), ("crane_school", 16.5, "creak", 0.3), ("credits_hall", 12, "chime", 0.3), ("credits_lab", 9, "glitch", 0.25),
            ("arrival", 0, "birds", 0.5), ("arrival", 0.5, "steps", 0.4), ("arrival", 5.0, "bonk", 1.0), ("arrival", 5.1, "ding", 0.5), ("hall_meet", 0, "crowd", 0.35), ("hall_meet", 0.5, "door", 0.4), ("hall_meet", 14.4, "thud", 0.8),
            ("class_start", 0, "bell", 0.7), ("class_start", 4.6, "cheer", 0.7), ("class_start", 19.5, "keys", 0.7), ("game_cut1", 0.5, "chime", 0.6), ("game_cut1", 4.2, "run", 0.5), ("game_cut1", 8.6, "ding", 0.9), ("game_cut1", 8.8, "sparkle", 0.6),
            ("game_cut1", 13.2, "ding", 0.6), ("game_cut1", 14.0, "ding", 0.6), ("class_play", 0, "keys", 0.6), ("class_play", 6, "keys", 0.6), ("class_play", 12, "keys", 0.5), ("class_play", 17.2, "cheer", 0.4), ("class_play", 20, "keys", 0.6),
            ("game_cut2", 0.3, "chime", 0.6), ("game_cut2", 3.2, "run", 0.6), ("game_cut2", 7.6, "ding", 1.0), ("game_cut2", 8.6, "cheer", 0.8), ("game_cut2", 12.6, "glitch", 0.7), ("class_end", 3.6, "cheer", 0.8), ("class_end", 15, "bell", 0.8),
            ("lunch_dare", 0, "crowd", 0.3), ("lunch_dare", 8.5, "steps", 0.5), ("afternoon", 8.6, "steps", 0.5), ("afternoon", 10.8, "door", 0.7), ("afternoon", 12.5, "click", 0.9), ("dusk_ext", 0.5, "bus", 0.7),
            ("sneak_hall", 0.5, "steps", 0.25), ("sneak_hall", 12.0, "crash", 0.9), ("sneak_hall", 12.6, "bonk", 0.6), ("sneak_hall", 19, "steps", 0.25), ("lab_door", 11.8, "beeps", 0.7), ("lab_door", 13.3, "ding", 0.6), ("lab_door", 13.8, "creak", 0.8),
            ("lab_reveal", 0.3, "steps", 0.3), ("lab_reveal", 14.8, "whoosh", 0.9), ("lab_reveal", 17.0, "sparkle", 0.5), ("phone", 0.1, "buzz", 0.9), ("phone", 11, "click", 0.6), ("power_on", 2.4, "beeps", 0.5), ("power_on", 5.0, "zap", 0.5),
            ("power_on", 9, "portal", 0.4), ("screen_peek", 0, "crowd", 0.3), ("screen_peek", 12.8, "glitch", 0.8), ("button", 12.0, "bonk", 0.6), ("button", 13.2, "click", 1.0), ("button", 13.4, "zap", 0.9), ("button", 16, "portal", 0.9),
            ("glitch", 0, "portal", 0.8), ("glitch", 2.4, "run", 0.5), ("glitch", 6, "portal", 0.9), ("glitch", 10.5, "glitch", 0.9), ("glitch", 12, "portal", 1.0), ("glitch", 14, "glitch", 0.7), ("glitch", 18, "portal", 1.0), ("glitch", 20, "rumble", 0.8),
            ("sucked", 0, "portal", 1.0), ("sucked", 3.3, "whoosh", 1.0), ("sucked", 6.9, "whoosh", 1.0), ("sucked", 6, "portal", 1.0), ("sucked", 13.3, "whoosh", 1.0), ("sucked", 13.6, "boom", 1.0), ("sucked", 15.3, "click", 0.5),
            ("tunnel", 0, "fall", 0.6), ("tunnel", 6, "whoosh", 0.6), ("tunnel", 12, "glitch", 0.6), ("tunnel", 17.4, "zap", 1.0), ("tunnel", 17.6, "sparkle", 0.9), ("tunnel", 26, "whoosh", 0.6), ("tunnel", 36, "fall", 0.8),
            ("landing", 1.6, "crash", 1.0), ("landing", 2.0, "thud", 0.9), ("landing", 2.4, "thud", 0.9), ("landing", 2.7, "bonk", 0.6), ("landing", 13.2, "whistle", 0.9), ("landing", 15, "crowd", 0.5), ("landing", 23, "crowd", 0.6), ("landing", 23.2, "run", 0.5), ("landing", 31, "crowd", 0.4)]}
BEDS[2] = [("peek", "caught", sneaky, 0.7), ("gate", "gate", wonder, 0.5), ("town_reveal", "mayor", school, 0.6), ("coinz", "dot", school, 0.3), ("diner", "diner", wonder, 0.35), ("nana", "walk_home", mystery, 0.6),
           ("home", "home", wonder, 0.3), ("window", "window", mystery, 0.5), ("edge", "edge", tension, 0.6)]
CUES[2] = [("peek", 0, "crowd", 0.5), ("peek", 9, "click", 0.6), ("caught", 2.5, "run", 0.7), ("caught", 6.5, "bonk", 0.5), ("caught", 12, "click", 0.5), ("caught", 20, "run", 0.6), ("gate", 0.5, "run", 0.6), ("gate", 4.2, "ding", 0.9),
           ("gate", 18, "rumble", 0.5), ("gate", 18.2, "creak", 0.7), ("gate", 20.5, "sparkle", 0.7), ("town_reveal", 0, "crowd", 0.4), ("town_reveal", 8, "chime", 0.7), ("town_reveal", 16, "crowd", 0.4), ("town_reveal", 26, "crowd", 0.3),
           ("street_walk", 0, "crowd", 0.3), ("street_walk", 0.5, "steps", 0.3), ("street_walk", 12, "crowd", 0.3), ("street_walk", 24, "crowd", 0.3), ("street_walk", 36, "ding", 0.4), ("mayor", 0.5, "whistle", 0.6), ("mayor", 9.5, "cheer", 0.9),
           ("mayor", 17, "cheer", 0.6), ("coinz", 0.5, "ding", 0.5), ("coinz", 9, "ding", 0.6), ("coinz", 12.5, "bonk", 0.4), ("empty", 8, "glitch", 0.3), ("empty", 9.5, "beeps", 0.6), ("empty", 14.5, "run", 0.6), ("dot", 0.5, "run", 0.5),
           ("dot", 19, "bonk", 0.4), ("diner", 0.2, "door", 0.6), ("diner", 0.6, "ding", 0.5), ("diner", 9.2, "click", 0.6), ("diner", 11.5, "sparkle", 0.6), ("diner", 33, "door", 0.6), ("diner", 33.2, "ding", 0.5), ("diner", 58, "ding", 0.3),
           ("nana", 0, "wind", 0.3), ("nana", 8, "chime", 0.3), ("walk_home", 0.5, "steps", 0.3), ("walk_home", 14, "ding", 0.3), ("walk_home", 34, "door", 0.5), ("home", 0.5, "click", 0.4), ("home", 44, "steps", 0.3), ("home", 71.5, "click", 0.8),
           ("window", 2, "steps", 0.2), ("window", 0, "wind", 0.25), ("edge", 0, "wind", 0.5), ("edge", 8.2, "zap", 0.4), ("edge", 12.1, "zap", 0.5), ("edge", 15, "glitch", 0.8), ("edge", 19, "glitch", 0.8), ("edge", 24, "glitch", 0.9), ("edge", 30, "glitch", 1.0), ("edge", 34, "boom", 0.7)]
FX["wind"] = lambda: fade(wind(12.0), 1.0, 2.0)
VOICE_NOTES = {"SPROCKET": "gim prop-hand, fast, friendly, always late", "MAMA": "gim mother, retired champion, firm and warm", "POPS": "gim shopkeeper, dry, slow", "MAYOR": "round nervous gim mayor, grand", "NANA": "elder gim, slow storyteller",
               "VIRUS": "whisper, cold, flat", "JACK": "12, eager gamer, a bit too confident", "WILLIAM": "11, precise mathlete, dry", "EMMA": "12, calm, quick, kind", "TYLER": "13, bully, bored", "ORTIZ": "science teacher, warm but firm", "MOM": "over the phone, tired nurse",
               "QUIZ": "game-show host gim, booming", "SYSTEM": "flat computer voice", "PA": "loudspeaker gim, cheerful end-of-shift", "CHEF": "gim, gruff cook", "COINZ": "gim, fast-talking shopkeeper", "DOT": "little kid gim"}

def main():
    import soundfile as sf
    from scipy.signal import resample_poly
    cues = json.load(open(sys.argv[1])); out = sys.argv[2]; ep = int(sys.argv[3]); os.makedirs(out, exist_ok=True)
    extra = os.path.join(os.path.dirname(os.path.abspath(__file__)), "audio_ep%d.py" % ep)      # per-episode BEDS[ep], CUES[ep], VOICE_NOTES.update(), FX additions
    if os.path.isfile(extra): exec(compile(open(extra).read(), extra, "exec"), globals())
    starts, lengths, at = {}, {}, 0.0
    for name, secs in cues["shots"]: starts[name], lengths[name] = at, secs; at += secs
    fx = np.zeros(int(at * RATE) + RATE); missing = set()
    for shot, t, name, vol in CUES[ep]:
        if shot not in starts: missing.add(shot); continue
        snd = FX[name](); put(fx, fade(snd, 0.002, 0.08), starts[shot] + t, vol)
    fx = fx[:int(at * RATE)]; fx = np.tanh(fx / max(np.max(np.abs(fx)), 1e-6) * 1.6) * 0.8; SR = gk_music.SR; fx = resample_poly(fx, SR, RATE)
    music = np.zeros(int(at * SR)); bdir = os.path.join(out, "beds"); os.makedirs(bdir, exist_ok=True)
    for old in os.listdir(bdir):
        if old.endswith(".flac"): os.remove(os.path.join(bdir, old))
    for bi_, b in enumerate(plan_beds(ep, starts)):
        a0 = starts[b["first"]]; secs = starts[b["last"]] + lengths[b["last"]] - a0; x = gk_music.compose(secs, b["theme"], seed=ep + bi_, variant=b["variant"])
        sf.write(os.path.join(bdir, "%02d_%s.flac" % (bi_, b["label"])), x, SR, subtype="PCM_16")
        i = int(a0 * SR); x = x[:len(music) - i]; music[i:i + len(x)] += x * (0.45 + 0.6 * b["vol"])          # scene level: quiet under dialogue scenes, full in montage
        print("bed %02d %-10s %5.1f s  %s..%s" % (bi_, b["label"], secs, b["first"], b["last"]))
    if missing: print("effect cues for shots not in this cut were skipped:", sorted(missing))
    sf.write(os.path.join(out, f"ep{ep}_music.wav"), music, SR, subtype="PCM_16"); sf.write(os.path.join(out, f"ep{ep}_fx.wav"), fx[:len(music)], SR, subtype="PCM_16")
    track = np.clip(music + 0.6 * fx[:len(music)], -1, 1); sf.write(os.path.join(out, f"soundtrack_ep{ep}.wav"), track, SR, subtype="PCM_16")
    mm = lambda s: "%d:%02d" % (int(s) // 60, int(s) % 60)
    L = [f"# Gimkit: The Movie - Episode {ep} voice script", "", "Times are film time. Every line is numbered; record or generate each one and lay it at its time.", "", "| Voice | Who |", "|---|---|"]
    L += [f"| {k} | {v} |" for k, v in VOICE_NOTES.items() if any(c[1] == k for c in cues["vo"])]
    n = 0; cur = None
    for t, ch, tx, shot in sorted(cues["vo"], key=lambda c: c[0]):
        if shot != cur:
            cur = shot; L += ["", f"### {shot}  {mm(starts[shot])} - {mm(starts[shot] + lengths[shot])}", "", "| # | Time | Voice | Line |", "|---|---|---|---|"]
        n += 1; L.append(f"| {n:03d} | {mm(t)} | {ch} | {tx} |")
    open(os.path.join(out, f"voice_script_ep{ep}.md"), "w").write("\n".join(L) + "\n"); print("audio", round(at), "s; lines", n)
if __name__ == "__main__": main()
