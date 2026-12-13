"""
Sound for SECRET AGENT TURKEY 3: UNDERCOVER ON ICE.

    python make_audio3.py        (needs numpy; make_audio.py, film4.py and the ice_act*.py files in the same folder)

writes audio/soundtrack4.wav (9 minutes, lined up with film4.py) and audio/sfx4/*.wav.
Effects come from the SOUND tables in the act files; the music (a holiday techno spy theme) is laid here.
No voices: record those from voice_script3.md.
"""
import ast
import math
import os
import re
import wave

import numpy as np

import make_audio as ma
from make_audio import (RATE, fade, decay, noise, sweep, t_axis, bonk, thud, boom, crash, whoosh, creak, beeps, steps,
                        flap, gobble, splat, engine, rumble, hum, wind, fall, door, click)

HERE = os.path.dirname(os.path.abspath(__file__))
rng = np.random.default_rng(25)


def midi(n):
    return 440.0 * 2 ** ((n - 69) / 12)


def tone(freq, seconds, shape="sine"):
    return sweep(freq, freq, seconds, shape)


def put(track, sound, at, volume=1.0):
    i = max(0, int(at * RATE))
    sound = sound[:max(0, len(track) - i)]
    track[i:i + len(sound)] += sound * volume


# ------------------------------------------------------------ new effects --
def bell_hit(freq=2100.0, seconds=0.35):
    t = t_axis(seconds)
    x = sum(np.sin(2 * np.pi * freq * k * t) * a for k, a in ((1.0, 1.0), (2.41, 0.5), (3.9, 0.3), (5.2, 0.15)))
    return fade(decay(x, 14) * 0.3, 0.001, 0.05)


def jingle(seconds=1.0, rate=8.0):
    """Sleigh bells: a shaken cluster of tiny bells."""
    out = np.zeros(int(seconds * RATE))
    at = 0.0
    while at < seconds - 0.2:
        for _ in range(3):
            put(out, bell_hit(rng.uniform(2600, 4200), 0.18), at + rng.uniform(0, 0.02), rng.uniform(0.4, 0.9))
        at += 1.0 / rate
    return fade(out, 0.005, 0.15)


def sleigh_bells(seconds=4.0):
    return jingle(seconds, 6.0) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.5 * t_axis(seconds))[:int(seconds * RATE)])


def chime(seconds=1.6):
    out = np.zeros(int(seconds * RATE))
    for i, n in enumerate((76, 80, 83, 88)):
        put(out, fade(decay(tone(midi(n), 1.0) + 0.3 * tone(midi(n) * 3, 1.0), 4) * 0.4, 0.002, 0.2), 0.12 * i)
    return out


def alarm_bells(seconds=4.0):
    out = np.zeros(int(seconds * RATE))
    at = 0.0
    while at < seconds - 0.3:
        put(out, bell_hit(1500, 0.3) * 1.5, at)
        put(out, bell_hit(1890, 0.3) * 1.5, at + 0.125)
        at += 0.25
    return fade(out, 0.01, 0.2)


def drill(seconds=4.0):
    t = t_axis(seconds)
    f = 55 + 60 * np.minimum(t / 1.5, 1.0)
    saw = ((np.cumsum(f) / RATE) % 1.0) * 2 - 1
    grind = noise(seconds, 6) * (0.5 + 0.5 * np.sin(2 * np.pi * 31 * t))
    return fade(saw * 0.5 + grind * 0.5 + np.sin(2 * np.pi * 900 * t) * 0.06 * np.minimum(t / 1.5, 1.0), 0.4, 0.5)


def ice_crack(seconds=0.9):
    out = np.zeros(int(seconds * RATE))
    for _ in range(9):
        put(out, fade(decay(noise(0.05), 90), 0.0005, 0.01), rng.uniform(0, seconds * 0.6), rng.uniform(0.4, 1.0))
    put(out, decay(sweep(2400, 500, 0.4), 8) * 0.3, 0.0)
    return out


def slide(seconds=2.0):
    t = t_axis(seconds)
    return fade(noise(seconds, 2) * 0.35 * (0.6 + 0.4 * np.sin(2 * np.pi * 1.1 * t)) + sweep(700, 1500, seconds) * 0.04, 0.2, 0.3)


def growl(seconds=1.1):
    t = t_axis(seconds)
    f = 62 + 14 * np.sin(2 * np.pi * 2.2 * t)
    saw = ((np.cumsum(f) / RATE) % 1.0) * 2 - 1
    return fade(saw * (0.55 + 0.45 * np.sin(2 * np.pi * 27 * t)) * 0.7 + noise(seconds, 12) * 0.2, 0.1, 0.3)


def roar(seconds=1.8):
    t = t_axis(seconds)
    f = 120 - 50 * t / seconds + 10 * np.sin(2 * np.pi * 6 * t)
    saw = ((np.cumsum(f) / RATE) % 1.0) * 2 - 1
    return fade((saw * 0.7 + noise(seconds, 8) * 0.5) * np.sin(np.pi * t / seconds) ** 0.5, 0.08, 0.5)


def snowball():
    return np.concatenate([whoosh(0.22) * 0.5, fade(decay(noise(0.25, 10), 22) * 1.3 + decay(sweep(160, 60, 0.25), 16) * 0.6, 0.001, 0.05)])


def steps_snow(seconds=2.0, rate=3.0):
    out = np.zeros(int(seconds * RATE))
    at = 0.0
    while at < seconds - 0.2:
        crunch = fade(noise(0.16, 3) * np.linspace(1, 0.2, int(0.16 * RATE)) * (0.6 + 0.4 * sweep(40, 25, 0.16, "square")), 0.01, 0.05)
        put(out, crunch, at, rng.uniform(0.5, 0.9))
        at += (1 / rate) * rng.uniform(0.85, 1.15)
    return out


def rocket(seconds=3.0):
    t = t_axis(seconds)
    return fade(noise(seconds, 7) * (0.5 + 0.5 * np.minimum(t / 0.5, 1)) * 0.8 + sweep(90, 220, seconds, "saw") * 0.25, 0.05, 0.8)


def squeak():
    return fade(sweep(1500, 2300, 0.12) * 0.5, 0.005, 0.03)


def cheer(seconds=2.2):
    t = t_axis(seconds)
    out = np.zeros(len(t))
    for _ in range(14):
        f0 = rng.uniform(500, 1100)
        put(out, fade(sweep(f0, f0 * rng.uniform(1.2, 1.6), 0.5) * 0.12, 0.05, 0.2), rng.uniform(0, seconds - 0.6))
    return fade(out + noise(seconds, 5)[:len(t)] * 0.08, 0.1, 0.5)


def ring():
    t = t_axis(0.8)
    return fade((np.sin(2 * np.pi * 440 * t) + np.sin(2 * np.pi * 480 * t)) * 0.3 * (np.sin(2 * np.pi * 22 * t) > 0), 0.01, 0.05)


def radio_static(seconds=1.5):
    t = t_axis(seconds)
    return fade(noise(seconds) * 0.25 * (0.5 + 0.5 * np.sin(2 * np.pi * 3 * t)) + sweep(900, 1300, seconds) * 0.05, 0.02, 0.1)


def wrap(seconds=1.6):
    out = np.zeros(int(seconds * RATE))
    put(out, fade(noise(seconds * 0.7, 2) * 0.4 * (np.sin(2 * np.pi * 9 * t_axis(seconds * 0.7)) > 0), 0.02, 0.05), 0.0)   # paper
    put(out, whoosh(0.25), seconds * 0.7)
    put(out, bell_hit(2800, 0.3), seconds * 0.85)                                                                         # ding
    return out


def sparkle(seconds=2.5):
    out = np.zeros(int(seconds * RATE))
    for i in range(22):
        put(out, bell_hit(midi(84 + int(rng.integers(0, 17))), 0.4), seconds * i / 26 + rng.uniform(0, 0.05), 0.6)
    return out


def cart(seconds=3.0):
    t = t_axis(seconds)
    clack = (np.sin(2 * np.pi * 5.5 * t) > 0.92) * noise(seconds, 2) * 1.2
    return fade(noise(seconds, 25) * 0.9 + clack * 0.6 + np.sin(2 * np.pi * 180 * t) * 0.05, 0.2, 0.4)


def parachute():
    return np.concatenate([fade(noise(0.5, 10) * np.linspace(0, 1, int(0.5 * RATE)) ** 2, 0.01, 0.01), fade(decay(noise(0.5, 14), 7) * 1.4, 0.001, 0.2)])


def sub_ping():
    return fade(decay(tone(1250, 1.4) + 0.3 * tone(1250 * 2, 1.4), 3.5) * 0.4, 0.002, 0.4)


def snowmobile(seconds=4.0):
    t = t_axis(seconds)
    f = 95 + 25 * np.sin(2 * np.pi * 0.4 * t)
    saw = ((np.cumsum(f) / RATE) % 1.0) * 2 - 1
    return fade(saw * (0.6 + 0.4 * np.sin(2 * np.pi * 47 * t)) * 0.45 + noise(seconds, 6) * 0.12, 0.3, 0.5)


def timed(make, default):
    return lambda seconds=None: make(seconds or default)


EFFECTS = {
    "wind": timed(wind, 6), "steps": timed(lambda s: steps(s, 6), 2), "steps_snow": timed(steps_snow, 2),
    "steps_boot": timed(lambda s: steps(s, 2.2, "boot", 0.1), 2), "thud": lambda s=None: thud(), "bonk": lambda s=None: bonk(),
    "boom": lambda s=None: boom(), "crash": lambda s=None: crash(), "whoosh": timed(whoosh, 0.35), "creak": timed(creak, 1.3),
    "click": lambda s=None: click(), "door": lambda s=None: door(), "beeps": lambda s=None: beeps(4), "hum": timed(hum, 6),
    "engine": timed(engine, 4), "rumble": timed(rumble, 3), "fall": timed(fall, 2), "splat": lambda s=None: splat(),
    "gobble": timed(gobble, 0.5), "flap": timed(flap, 1.2), "sting": lambda s=None: ma.sting(), "jingle": timed(jingle, 1.0),
    "sleigh_bells": timed(sleigh_bells, 4), "alarm_bells": timed(alarm_bells, 4), "chime": lambda s=None: chime(),
    "drill": timed(drill, 4), "ice_crack": lambda s=None: ice_crack(), "slide": timed(slide, 2), "growl": timed(growl, 1.1),
    "roar": timed(roar, 1.8), "snowball": lambda s=None: snowball(), "rocket": timed(rocket, 3), "squeak": lambda s=None: squeak(),
    "cheer": timed(cheer, 2.2), "ring": lambda s=None: ring(), "radio_static": timed(radio_static, 1.5), "wrap": timed(wrap, 1.6),
    "sparkle": timed(sparkle, 2.5), "cart": timed(cart, 3), "parachute": lambda s=None: parachute(), "sub_ping": lambda s=None: sub_ping(),
    "snowmobile": timed(snowmobile, 4),
}


# ---- film 4 effects ----
def honk(seconds=None):
    t = ma.t_axis(0.45)
    f = 330 + 60 * np.sin(2 * np.pi * 3 * t)
    x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / RATE)) * 0.5 + 0.3 * np.sin(4 * np.pi * np.cumsum(f) / RATE)
    return fade(x * np.exp(-1.5 * t), 0.01, 0.08)


def quack(seconds=None):
    t = ma.t_axis(0.28)
    f = 520 - 300 * t
    x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / RATE)) * (0.6 + 0.4 * np.sin(2 * np.pi * 30 * t))
    return fade(x * 0.6, 0.005, 0.06)


def crowd(seconds=6.0):
    n = ma.noise(seconds, 40)
    return fade(n * (0.6 + 0.4 * np.sin(2 * np.pi * 0.3 * ma.t_axis(seconds))), 0.5, 0.8)


def peeps(seconds=2.0):
    out = np.zeros(int(seconds * RATE))
    rng = np.random.default_rng(3)
    for k in range(int(seconds * 5)):
        p = fade(ma.sweep(2600, 3400, 0.08) * 0.4, 0.004, 0.02)
        i = int(rng.uniform(0, seconds - 0.1) * RATE)
        out[i:i + len(p)] += p[:len(out) - i]
    return out


def fireworks(seconds=5.0):
    out = np.zeros(int(seconds * RATE))
    rng = np.random.default_rng(5)
    for k in range(int(seconds * 2.4)):
        b = ma.boom()[:int(0.6 * RATE)] * 0.5; c = ma.noise(0.6, 1) * np.exp(-6 * ma.t_axis(0.6)) * 0.5; b = b + c[:len(b)]
        i = int(rng.uniform(0, seconds - 0.8) * RATE)
        out[i:i + len(b)] += b[:len(out) - i]
    return out


def tone_hit(f0, f1_, seconds, amp=0.5):
    return fade(ma.sweep(f0, f1_, seconds) * amp, 0.002, 0.05)


EFFECTS.update({
    "honk": honk, "quack": quack, "crowd": timed(crowd, 6), "crowd_panic": timed(lambda s: crowd(s) * 1.4 + ma.noise(s, 3) * 0.2, 6),
    "peeps": timed(peeps, 2), "fireworks": timed(fireworks, 5), "birds": timed(lambda s: peeps(s) * 0.5, 6),
    "splash": timed(lambda s: ma.noise(s, 6) * 0.3 * (0.5 + 0.5 * np.sin(2 * np.pi * 0.7 * ma.t_axis(s))), 3),
    "boing": lambda s=None: tone_hit(180, 520, 0.35), "slap": lambda s=None: fade(ma.noise(0.08, 1), 0.001, 0.05),
    "scream": timed(lambda s: tone_hit(500, 900, s, 0.4), 1.5), "skid": lambda s=None: tone_hit(1800, 1500, 0.9, 0.3) + ma.noise(0.9, 2)[:int(0.9 * RATE)] * 0.2,
    "brakes": lambda s=None: tone_hit(2200, 1900, 0.7, 0.25), "sniff": timed(lambda s: ma.noise(s, 8) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 3 * ma.t_axis(s)))), 2),
    "tick": timed(lambda s: sum(np.roll(np.pad(fade(ma.noise(0.03, 1), 0.001, 0.02) * 0.4, (0, int(s * RATE))), int(k * RATE)) for k in range(int(s)))[:int(s * RATE)], 5),
    "screech": lambda s=None: tone_hit(2400, 1600, 0.8, 0.45), "snap": lambda s=None: fade(ma.noise(0.12, 1), 0.001, 0.08),
    "rev": timed(lambda s: fade(np.tanh((((np.cumsum(70 + 130 * np.minimum(ma.t_axis(s) / (0.6 * s), 1.0)) / RATE) % 1.0) * 2 - 1) * 2.0) * 0.45
                               * (0.7 + 0.3 * np.sin(2 * np.pi * 31 * ma.t_axis(s))) + ma.noise(s, 25) * 0.15, 0.03, 0.3), 2.5),
    "whistle": timed(lambda s: tone_hit(1500, 600, s, 0.25), 6), "clang": lambda s=None: fade(sum(np.sin(2 * np.pi * f * ma.t_axis(1.2)) for f in (420, 980, 1650)) * np.exp(-3 * ma.t_axis(1.2)) * 0.3, 0.001, 0.2),
})


# ------------------------------------------------------------------ music --
def kick():
    return fade(decay(sweep(140, 42, 0.22), 10) * 1.1, 0.001, 0.04)


def hat(open_=False):
    return fade(decay(noise(0.12 if open_ else 0.04), 30 if open_ else 80) * 0.22, 0.001, 0.02)


def pluck(n, seconds, shape="saw", bright=6):
    f = midi(n)
    return fade(decay(sweep(f, f, seconds, shape) + 0.4 * tone(f * 2, seconds), bright) * 0.3, 0.003, 0.05)


def pad(notes, seconds):
    out = sum(tone(midi(n), seconds) + 0.3 * tone(midi(n) * 1.005, seconds, "saw") for n in notes)
    return fade(out * 0.06, 0.4, 0.6)


# A spy riff in E minor that keeps slipping into "Jingle Bells" (traditional, 1857) played in the minor.
BASS = [40, 40, 43, 40, 45, 46, 45, 43]
SPY = [64, None, 67, 69, None, 70, 69, 67, 64, None, 71, 74, 76, None, 74, 71]
BELLS = [67, 67, 67, None, 67, 67, 67, None, 67, 70, 64, 66, 67, None, None, None,
         69, 69, 69, 69, 69, 67, 67, 67, 67, 66, 66, 67, 66, None, 71, None]


def theme(seconds, bpm=128, drive=1.0, lead=True, bells=True):
    """Holiday techno spy music: four-on-the-floor kick, off-beat hats, sleigh bells on the eighths,
    a walking spy bass, and a lead that trades the spy riff with minor-key Jingle Bells."""
    beat = 60.0 / bpm
    half = beat / 2
    out = np.zeros(int(seconds * RATE))
    i, at = 0, 0.0
    while at < seconds - beat:
        bar = i // 16
        if i % 2 == 0:
            if drive > 0.3:
                put(out, kick(), at, 0.9 * drive)
            put(out, pluck(BASS[(i // 2) % 8], beat * 0.9, "square", 3), at, 1.3)
        else:
            put(out, hat(i % 8 == 7), at, 1.0)
            if drive > 0.6:
                put(out, pluck(BASS[(i // 2) % 8] + 12, half * 0.8, "square", 9), at, 0.6)
        if bells:
            put(out, bell_hit(3300 if i % 2 else 2900, 0.12), at, 0.35 if i % 2 else 0.6)
        if lead:
            line, octave = (BELLS, 12) if bar % 4 >= 2 else (SPY, 12)
            note = line[i % len(line)]
            if note:
                put(out, pluck(note + octave, half * 1.6, "saw", 5), at, 1.0)
                if bar % 4 >= 2:
                    put(out, bell_hit(midi(note + 24), 0.3), at, 0.5)
        if i % 32 == 0:
            put(out, pad((52, 55, 59) if (bar // 2) % 2 == 0 else (50, 54, 57), min(beat * 16, seconds - at)), at, 1.0)
        at += half
        i += 1
    return fade(out, 0.05, 1.5)


def carol(seconds, bpm=76):
    """Warm and quiet: bell arpeggios over soft chords, for when everyone gets a cookie."""
    beat = 60.0 / bpm
    out = np.zeros(int(seconds * RATE))
    chords = [(52, 56, 59, 64), (57, 61, 64, 69), (54, 57, 61, 66), (59, 63, 66, 71)]
    i, at = 0, 0.0
    while at < seconds - beat:
        chord = chords[(i // 8) % 4]
        if i % 8 == 0:
            put(out, pad(chord, min(beat * 4, seconds - at)), at, 1.6)
        n = chord[(0, 2, 1, 3, 2, 3, 1, 2)[i % 8]] + 12
        put(out, fade(decay(tone(midi(n), 1.2) + 0.25 * tone(midi(n) * 3, 1.2), 3.5) * 0.3, 0.003, 0.3), at, 1.0)
        if i % 4 == 0:
            put(out, jingle(0.25, 12), at, 0.25)
        at += beat / 2
        i += 1
    return fade(out, 0.3, 2.0)


# (first shot, last shot, music, volume): the bed plays from the start of the first to the end of the last
BEDS = [
    ("cold_open", "cold_open", lambda s: theme(s, 96, 0.2, lead=False, bells=False), 0.2),
    ("title", "title", lambda s: theme(s, 128, 1.0, bells=False), 0.5),
    ("meet", "incognito", lambda s: theme(s, 104, 0.3, lead=False, bells=False), 0.12),
    ("speech", "speech", lambda s: theme(s, 96, 0.15, lead=False, bells=False), 0.10),
    ("sweep", "sweep", lambda s: theme(s, 100, 0.2, lead=False, bells=False), 0.10),
    ("kidnap", "bread_bombs", lambda s: theme(s, 150, 1.0, bells=False), 0.30),
    ("border", "border", lambda s: theme(s, 90, 0.15, lead=False, bells=False), 0.10),
    ("forest", "lair", lambda s: theme(s, 100, 0.25, lead=False, bells=False), 0.13),
    ("showdown", "missile", lambda s: theme(s, 152, 1.0, bells=False), 0.30),
    ("homecoming", "homecoming", lambda s: theme(s, 112, 0.4, bells=False), 0.16),
    ("medals", "stinger", lambda s: theme(s, 120, 0.5, bells=False), 0.22),
    ("credits", "credits", lambda s: theme(s, 132, 1.0, bells=False), 0.5),
]


def literal(path, name):
    """Read a top-level `NAME = <literal>` from a Python file without importing it."""
    tree = ast.parse(open(path).read())
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(getattr(t, "id", None) == name for t in node.targets):
            return ast.literal_eval(node.value)
    return None


def shot_table():
    src = open(os.path.join(HERE, "film4.py")).read()
    table = src[src.index("SHOTS = ["):src.index("# SHOTS-TABLE-END")]
    return [(m.group(1), int(m.group(2)), m.group(3)) for m in re.finditer(r'\("(\w+)", (\d+), "(\w+)", None\)', table)]


def main():
    shots = shot_table()
    starts, lengths, at = {}, {}, 0.0
    for name, seconds, _ in shots:
        starts[name], lengths[name] = at, seconds
        at += seconds
    total = at
    track = np.zeros(int(total * RATE) + RATE)
    cues, unknown = 0, set()
    for act in sorted({s[2] for s in shots}):
        path = os.path.join(HERE, act + ".py")
        for shot, t, effect, volume, *rest in (literal(path, "SOUND") or []) if os.path.isfile(path) else []:
            seconds = rest[0] if rest else None
            if shot not in starts or effect not in EFFECTS:
                unknown.add((shot, effect))
                continue
            if 0 <= t < lengths[shot]:
                sound = EFFECTS[effect](seconds)
                put(track, fade(sound[:int((lengths[shot] - t) * RATE)], 0.002, 0.08), starts[shot] + t, volume)
                cues += 1
    for first, last, make, volume in BEDS:
        if first in starts and last in starts:
            put(track, make(starts[last] + lengths[last] - starts[first]), starts[first], volume)
    peak = np.max(np.abs(track))
    track = np.tanh(track / max(peak, 1e-6) * 2.2) * 0.9

    def save(path, x):
        with wave.open(path, "wb") as f:
            f.setnchannels(1)
            f.setsampwidth(2)
            f.setframerate(RATE)
            f.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())

    os.makedirs(os.path.join(HERE, "audio", "sfx4"), exist_ok=True)
    save(os.path.join(HERE, "audio", "soundtrack4.wav"), track[:int(total * RATE)])
    for name in ("honk", "quack", "crowd", "peeps", "fireworks", "rocket", "cheer", "screech", "whistle", "clang"):
        sound = EFFECTS[name]()
        save(os.path.join(HERE, "audio", "sfx4", name + ".wav"), sound / max(np.max(np.abs(sound)), 1e-6) * 0.8)
    save(os.path.join(HERE, "audio", "sfx4", "music_theme.wav"), np.tanh(theme(32) * 1.5) * 0.8)
    print(f"soundtrack4: {total:.0f} s, {cues} effect cues, {len(BEDS)} music beds")
    if unknown:
        print("SKIPPED (unknown shot or effect):", sorted(unknown))


if __name__ == "__main__":
    main()
