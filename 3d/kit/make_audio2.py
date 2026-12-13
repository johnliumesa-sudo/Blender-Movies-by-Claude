"""
Sound for SECRET AGENT TURKEY 2: FROM PIGEON WITH LOVE.

    python make_audio2.py            (needs numpy; make_audio.py and film2.py in the same folder)
writes audio/soundtrack2.wav (9 minutes, lined up with film2.py) and audio/sfx2/*.wav.
No voices: record those from voice_script2.md.
"""
import math
import os
import re
import wave

import numpy as np

import make_audio as ma
from make_audio import (RATE, fade, decay, noise, sweep, t_axis, bonk, thud, boom, crash, whoosh, creak, whistle, beeps,
                        steps, flap, snore, gobble, splat, engine, rumble, hum, wind, crickets, fall, door, click, music, sting)

HERE = os.path.dirname(os.path.abspath(__file__))
rng = np.random.default_rng(11)


def coo(seconds=0.55, pitch=400.0):
    t = t_axis(seconds)
    f = pitch - 40 * t / seconds + 25 * np.sin(2 * np.pi * 15 * t)
    return fade(np.sin(2 * np.pi * np.cumsum(f) / RATE) * (0.6 + 0.4 * np.sin(2 * np.pi * 15 * t)) * 0.5, 0.04, 0.12)


def coos(seconds, rate=1.6):
    out = np.zeros(int(seconds * RATE))
    at = 0.0
    while at < seconds - 0.6:
        one = coo(0.5, rng.uniform(350, 470)) * rng.uniform(0.4, 1.0)
        i = int(at * RATE)
        out[i:i + len(one)] += one
        at += rng.uniform(0.3, 1.2) / rate
    return out


def horn(seconds=0.45):
    t = t_axis(seconds)
    return fade((np.sign(np.sin(2 * np.pi * 440 * t)) + np.sign(np.sin(2 * np.pi * 554 * t))) * 0.25, 0.01, 0.05)


def traffic(seconds):
    out = noise(seconds, 40) * 0.9 + np.sin(2 * np.pi * 70 * t_axis(seconds)) * 0.15
    for at in rng.uniform(0, max(seconds - 1, 0.1), int(seconds / 5)):
        h = horn(rng.uniform(0.2, 0.5)) * rng.uniform(0.15, 0.4)
        i = int(at * RATE)
        out[i:i + len(h)] += h[:len(out) - i]
    return fade(out, 0.6, 0.8)


def rain(seconds):
    return fade(noise(seconds, 2) * 0.5 + noise(seconds, 9) * 0.5, 1.0, 1.0)


def birdsong(seconds):
    out = np.zeros(int(seconds * RATE))
    for at in rng.uniform(0, max(seconds - 0.4, 0.1), int(seconds * 1.4)):
        f0 = rng.uniform(2600, 4200)
        chirp = fade(sweep(f0, f0 * rng.uniform(0.8, 1.3), rng.uniform(0.07, 0.16)) * 0.2, 0.01, 0.03)
        i = int(at * RATE)
        out[i:i + len(chirp)] += chirp[:len(out) - i]
    return fade(out, 0.4, 0.4)


def bell(seconds=4.0, pitch=196.0):
    t = t_axis(seconds)
    tone = sum(np.sin(2 * np.pi * pitch * m * t) * w for m, w in ((1, 1.0), (2.0, 0.6), (2.76, 0.45), (5.4, 0.25), (8.9, 0.12)))
    return fade(tone * np.exp(-1.1 * t) * 0.35, 0.002, 0.4)


def ring(seconds=0.8):
    t = t_axis(seconds)
    return fade(np.sin(2 * np.pi * 1400 * t) * (np.sin(2 * np.pi * 22 * t) > 0) * 0.4 + np.sin(2 * np.pi * 1750 * t) * (np.sin(2 * np.pi * 22 * t) <= 0) * 0.3, 0.01, 0.03)


def ticking(seconds, rate=2.0):
    out = np.zeros(int(seconds * RATE))
    for k in range(int(seconds * rate)):
        c = click() * (0.6 if k % 2 else 0.9)
        i = int(k / rate * RATE)
        out[i:i + len(c)] += c[:len(out) - i]
    return out


def screech(seconds=1.6):
    t = t_axis(seconds)
    f = 2400 - 900 * t / seconds + 60 * np.sin(2 * np.pi * 40 * t)
    return fade(np.sin(2 * np.pi * np.cumsum(f) / RATE) * 0.25 + noise(seconds, 2) * 0.15, 0.2, 0.5)


def zip_line(seconds=4.0):
    return fade(sweep(500, 1500, seconds, "saw") * 0.12 + noise(seconds, 4) * 0.25, 0.1, 0.2)


CUES = [
    ("cold_open", 0.0, crickets(22), 0.5), ("cold_open", 0.0, wind(22), 0.2), ("cold_open", 2.0, flap(4.0, 7), 0.4),
    ("cold_open", 6.3, coo(), 0.8), ("cold_open", 8.9, click(), 0.9), ("cold_open", 11.4, whoosh(0.2), 0.5),
    ("cold_open", 13.4, flap(3.0, 7), 0.4), ("cold_open", 17.6, steps(4.5, 1.8, "boot", 0.1), 0.6),
    ("title", 0.3, sting(), 0.8),
    ("briefing", 0.0, hum(30, 62), 0.3), ("briefing", 9.0, whoosh(0.3), 0.7), ("briefing", 12.2, gobble(0.4), 0.7),
    ("briefing", 22.0, whoosh(0.2), 0.5), ("briefing", 27.0, steps(3.0, 4, "tiptoe"), 0.6),
    ("gadgets", 0.0, hum(20, 62), 0.3), ("gadgets", 3.2, click(), 0.8), ("gadgets", 8.85, splat(), 0.9), ("gadgets", 9.0, whoosh(0.5), 0.7),
    ("gadgets", 12.2, coo(0.6, 300), 0.9), ("gadgets", 13.2, coo(0.6, 280), 0.9), ("gadgets", 10.0, thud(), 0.4),
    ("arrival", 0.0, traffic(24), 0.5), ("arrival", 0.0, engine(6.5), 0.5), ("arrival", 5.6, screech(0.8), 0.3), ("arrival", 7.2, flap(0.8, 10), 0.6),
    ("arrival", 8.0, thud(), 0.5), ("arrival", 9.5, engine(4.0), 0.4), ("arrival", 14.9, horn(0.7), 0.9), ("arrival", 15.05, gobble(0.4), 0.8),
    ("arrival", 18.0, steps(6.0, 4, "tiptoe"), 0.5),
    ("city_awe", 0.0, traffic(16), 0.5), ("city_awe", 0.5, steps(5.0, 4, "tiptoe"), 0.5), ("city_awe", 6.0, gobble(0.5), 0.9),
    ("city_awe", 6.1, sting()[:int(0.7 * RATE)], 0.5), ("city_awe", 10.6, steps(2.0, 3, "tiptoe"), 0.6), ("city_awe", 12.8, steps(3.5, 9), 0.7),
    ("park_wide", 0.0, birdsong(14), 0.7), ("park_wide", 0.0, coos(14), 0.6), ("park_wide", 0.0, traffic(14), 0.15),
    ("undercover_1", 0.0, birdsong(22), 0.6), ("undercover_1", 0.0, coos(3.6), 0.6), ("undercover_1", 0.6, steps(4.0, 3, "tiptoe"), 0.6),
    ("undercover_1", 7.8, coo(0.6, 290), 1.0), ("undercover_1", 8.6, coo(0.6, 270), 1.0), ("undercover_1", 9.4, coo(0.5, 300), 0.9),
    ("undercover_1", 11.0, coos(11), 0.6), ("undercover_1", 12.2, thud(), 0.5), ("undercover_1", 13.45, thud(), 0.5), ("undercover_1", 14.7, thud(), 0.5),
    ("undercover_1", 18.6, coo(0.4, 520), 0.8), ("undercover_1", 19.3, coo(0.4, 540), 0.8),
    ("undercover_2", 0.0, birdsong(22), 0.6), ("undercover_2", 0.0, coos(6), 0.6), ("undercover_2", 2.2, whoosh(0.25), 0.5),
    ("undercover_2", 3.2, steps(3.2, 9), 0.7), ("undercover_2", 6.4, bonk(), 0.9), ("undercover_2", 6.4, flap(2.6, 12), 0.9),
    ("undercover_2", 6.5, coos(2.5, 4), 0.8), ("undercover_2", 11.6, steps(2.0, 3, "tiptoe"), 0.7), ("undercover_2", 13.8, coo(0.7, 250), 1.0),
    ("spies_bench", 0.0, birdsong(22), 0.5), ("spies_bench", 0.0, coos(22, 0.8), 0.4), ("spies_bench", 2.0, flap(2.0, 7), 0.5),
    ("spies_bench", 6.2, click(), 0.9), ("spies_bench", 10.8, coo(0.8, 420), 0.7), ("spies_bench", 12.6, bonk(), 0.6), ("spies_bench", 18.2, whoosh(0.2), 0.6),
    ("rain", 0.0, birdsong(1.5), 0.5), ("rain", 1.5, rain(20.5), 0.55), ("rain", 5.8, splat(), 0.8), ("rain", 6.6, coos(1.8, 3), 0.5),
    ("rain", 9.1, steps(2.6, 3, "tiptoe"), 0.7), ("rain", 12.5, coo(0.8, 240), 1.0), ("rain", 13.7, coo(0.5, 300), 0.8),
    ("rain", 15.6, coo(1.0, 520), 1.0), ("rain", 15.7, gobble(0.5), 0.9), ("rain", 16.4, flap(5.5, 12), 0.9), ("rain", 16.4, coos(5.5, 4), 0.6),
    ("flock_attack", 0.0, rain(12), 0.5), ("flock_attack", 0.0, flap(12, 12), 0.6), ("flock_attack", 0.3, steps(11.5, 9), 0.7),
    ("flock_attack", 1.0, steps(11, 6, "boot"), 0.5), ("flock_attack", 0.0, coos(12, 3), 0.4),
    ("chase_rooftops", 0.0, wind(18), 0.3), ("chase_rooftops", 0.0, steps(4.2, 9), 0.7), ("chase_rooftops", 4.2, whoosh(0.6), 0.7),
    ("chase_rooftops", 5.0, steps(2.2, 9), 0.7), ("chase_rooftops", 7.2, whoosh(0.6), 0.7), ("chase_rooftops", 8.0, steps(8, 9), 0.6),
    ("chase_rooftops", 1.5, steps(9, 5, "boot"), 0.5), ("chase_rooftops", 11.2, whoosh(0.6), 0.6), ("chase_rooftops", 12.0, thud(), 0.9),
    ("chase_rooftops", 0.0, flap(18, 12), 0.35),
    ("chase_clothesline", 0.0, wind(16), 0.3), ("chase_clothesline", 0.0, steps(1.6, 9), 0.7), ("chase_clothesline", 2.0, zip_line(4.4), 0.7),
    ("chase_clothesline", 6.4, thud(), 0.6), ("chase_clothesline", 8.6, creak(0.4), 0.9), ("chase_clothesline", 8.7, fall(1.5), 0.6),
    ("chase_clothesline", 10.1, crash(), 0.9), ("chase_clothesline", 0.0, flap(8, 12), 0.3),
    ("chase_street", 0.0, traffic(20), 0.6), ("chase_street", 0.0, steps(4.0, 9), 0.7), ("chase_street", 4.0, screech(0.9), 0.6),
    ("chase_street", 4.1, horn(0.8), 0.9), ("chase_street", 4.5, horn(0.5), 0.7), ("chase_street", 6.0, flap(0.6, 10), 0.6), ("chase_street", 6.6, thud(), 0.6),
    ("chase_street", 7.2, engine(5.0), 0.5), ("chase_street", 13.2, click(), 1.0), ("chase_street", 13.6, steps(4.2, 1.8, "boot", 0.1), 0.6),
    ("chase_street", 18.0, steps(2.5, 5, "boot"), 0.6), ("chase_street", 6.2, coos(7, 1.2), 0.5),
    ("chase_subway", 0.0, hum(22, 50), 0.4), ("chase_subway", 0.5, rumble(6.0), 0.8), ("chase_subway", 1.2, steps(4.4, 9), 0.7),
    ("chase_subway", 4.6, screech(1.6), 0.5), ("chase_subway", 7.2, thud(), 0.5), ("chase_subway", 9.4, steps(4.6, 5, "boot"), 0.6),
    ("chase_subway", 11.6, beeps(3), 0.4), ("chase_subway", 12.0, rumble(8.0), 0.9), ("chase_subway", 12.5, bonk(), 0.8), ("chase_subway", 12.62, bonk(), 0.7),
    ("chase_subway", 12.74, bonk(), 0.7), ("chase_subway", 12.86, bonk(), 0.6), ("chase_subway", 10.0, flap(2.5, 12), 0.5),
    ("aerial_city", 0.0, wind(8), 0.5), ("aerial_city", 0.0, rumble(8), 0.5), ("aerial_city", 0.0, flap(8, 12), 0.4), ("aerial_city", 0.0, coos(8, 3), 0.3),
    ("chase_fountain", 0.0, crickets(18), 0.3), ("chase_fountain", 0.0, steps(11, 9), 0.6), ("chase_fountain", 1.0, steps(7.6, 6, "boot"), 0.5),
    ("chase_fountain", 8.6, bonk(), 0.9), ("chase_fountain", 9.0, splat(), 1.0), ("chase_fountain", 9.1, splat(), 0.9), ("chase_fountain", 12.0, steps(5, 9), 0.6),
    ("chase_fountain", 12.6, whoosh(0.5), 0.5), ("chase_fountain", 9.5, coos(8, 1.2), 0.5),
    ("chase_construction", 0.0, wind(20), 0.3), ("chase_construction", 0.0, steps(8.6, 9, "tin"), 0.6), ("chase_construction", 3.6, steps(6.6, 3, "tin"), 0.5),
    ("chase_construction", 8.6, flap(0.9, 10), 0.6), ("chase_construction", 9.5, thud(), 0.7), ("chase_construction", 9.0, click(), 1.0),
    ("chase_construction", 9.4, creak(1.0), 0.9), ("chase_construction", 10.3, bonk(), 1.0), ("chase_construction", 10.4, whoosh(1.2), 0.7),
    ("chase_construction", 12.2, whoosh(1.2), 0.6), ("chase_construction", 14.0, whoosh(1.2), 0.5), ("chase_construction", 15.8, whoosh(1.2), 0.4),
    ("chase_museum", 0.0, hum(22, 45), 0.2), ("chase_museum", 0.0, steps(1.2, 9), 0.6), ("chase_museum", 2.0, steps(7.0, 1.8, "boot", 0.1), 0.6),
    ("chase_museum", 8.4, flap(2.2, 7), 0.4), ("chase_museum", 11.0, click(), 0.7), ("chase_museum", 11.7, click(), 0.7), ("chase_museum", 12.4, click(), 0.7),
    ("chase_museum", 13.4, gobble(0.35), 1.0), ("chase_museum", 14.0, steps(4.4, 9), 0.7), ("chase_museum", 14.5, steps(2.2, 6, "boot"), 0.6),
    ("chase_museum", 16.6, crash(), 1.0), ("chase_museum", 17.0, crash(), 0.8), ("chase_museum", 17.5, bonk(), 0.5),
    ("chase_billboard", 0.0, wind(16), 0.4), ("chase_billboard", 0.0, steps(5.6, 9, "tin"), 0.6), ("chase_billboard", 3.0, flap(7, 12), 0.6),
    ("chase_billboard", 3.0, coos(7, 3), 0.4), ("chase_billboard", 6.0, thud(), 0.4), ("chase_billboard", 7.5, steps(3.5, 1.6, "boot", 0.1), 0.5),
    ("chase_billboard", 11.9, steps(3.6, 3, "tiptoe"), 0.6),
    ("tower_climb", 0.0, wind(16), 0.4), ("tower_climb", 0.0, ticking(16, 1.0), 0.5), ("tower_climb", 0.0, steps(2.4, 9), 0.6),
    ("tower_climb", 2.9, flap(1.3, 10), 0.7), ("tower_climb", 4.7, flap(1.3, 10), 0.7), ("tower_climb", 6.5, flap(1.3, 10), 0.7),
    ("tower_climb", 8.3, flap(1.3, 10), 0.7), ("tower_climb", 10.2, flap(0.9, 10), 0.7), ("tower_climb", 8.6, door(), 0.7), ("tower_climb", 11.2, door(), 0.7),
    ("tower_room", 0.0, ticking(28, 1.0), 0.8), ("tower_room", 0.0, hum(28, 90), 0.2), ("tower_room", 3.8, beeps(6), 0.3),
    ("tower_room", 6.4, steps(4.0, 1.6, "boot", 0.1), 0.7), ("tower_room", 6.8, gobble(0.4), 0.8), ("tower_room", 10.0, flap(4.0, 10), 0.5),
    ("tower_room", 11.5, coos(4, 2), 0.5), ("tower_room", 23.0, whoosh(0.6), 0.3),
    ("corn_gambit", 0.0, ticking(24, 1.0), 0.6), ("corn_gambit", 1.0, sting()[:int(1.2 * RATE)], 0.6), ("corn_gambit", 4.2, whoosh(0.3), 0.6),
    ("corn_gambit", 4.5, steps(1.2, 14, "tiptoe"), 0.6), ("corn_gambit", 5.2, flap(3.0, 10), 0.5), ("corn_gambit", 8.3, click(), 0.9),
    ("corn_gambit", 9.0, coo(0.9, 520), 1.0), ("corn_gambit", 12.0, coo(1.0, 300), 1.0), ("corn_gambit", 13.0, flap(3.5, 14), 0.9),
    ("corn_gambit", 13.0, coos(8, 5), 0.7), ("corn_gambit", 15.7, thud(), 0.7), ("corn_gambit", 20.2, whoosh(0.2), 0.5),
    ("tower_bell", 0.0, ticking(2.2, 2.0), 0.8), ("tower_bell", 2.0, creak(0.4), 0.8), ("tower_bell", 2.4, bell(5.5), 1.0), ("tower_bell", 2.4, crash(), 0.9),
    ("tower_bell", 2.6, beeps(2), 0.2), ("tower_bell", 2.5, coos(2.0, 5), 0.6),
    ("heart", 0.0, bell(4.0), 0.5), ("heart", 0.3, flap(4.0, 10), 0.6), ("heart", 0.4, coos(7.6, 3), 0.6), ("heart", 4.0, bell(4.0), 0.4),
    ("debrief", 0.0, hum(24, 62), 0.3), ("debrief", 8.0, whoosh(0.3), 0.7), ("debrief", 15.0, click(), 0.9), ("debrief", 16.2, whoosh(0.2), 0.5),
    ("debrief", 16.4, flap(2.2, 7), 0.4), ("debrief", 18.6, coo(0.7, 250), 0.9),
    ("stinger", 0.0, wind(12), 0.8), ("stinger", 0.0, ring(), 0.8), ("stinger", 1.6, ring(), 0.8), ("stinger", 3.2, ring(), 0.8), ("stinger", 4.8, ring(), 0.8),
    ("stinger", 1.0, steps(4.2, 2.4, "tiptoe", 0.1), 0.7), ("stinger", 6.0, click(), 1.0), ("stinger", 8.6, sting(), 0.7),
]

EFFECTS = dict(coo=coo(), pigeons=coos(8), car_horn=horn(), traffic=traffic(10), rain=rain(10), birdsong=birdsong(10), bell=bell(6),
               phone_ring=ring(), clock_ticking=ticking(8, 1.0), train_screech=screech(), washing_line=zip_line())


def main():
    src = open(os.path.join(HERE, "film2.py")).read()
    table = src[src.index("SHOTS = ["):src.index("# SHOTS-TABLE-END")]
    starts, at, lengths = {}, 0.0, {}
    for m in re.finditer(r'\("(\w+)", (\d+), \w+, None\)', table):
        starts[m.group(1)], lengths[m.group(1)] = at, int(m.group(2))
        at += int(m.group(2))
    total = at
    track = np.zeros(int(total * RATE) + RATE)

    def lay(sound, when, volume):
        i = max(0, int(when * RATE))
        sound = sound[:max(0, len(track) - i)]
        track[i:i + len(sound)] += sound * volume

    for shot, t, sound, volume in CUES:
        if 0 <= t < lengths[shot]:
            lay(fade(sound[:int((lengths[shot] - t) * RATE)], 0.002, 0.08), starts[shot] + t, volume)
    chase_on, chase_off = starts["flock_attack"], starts["tower_room"]
    lay(music(chase_off - chase_on, 152), chase_on, 0.3)                    # the chase
    lay(music(lengths["cold_open"] - 14, 96, lead=False), 14.0, 0.2)        # something is afoot
    lay(music(starts["undercover_1"] - starts["arrival"], 116), starts["arrival"], 0.14)   # arriving in town
    lay(music(lengths["credits"], 132), starts["credits"], 0.45)
    lay(music(4.5, 132), starts["title"] + 1.4, 0.35)
    peak = np.max(np.abs(track))
    track = np.tanh(track / max(peak, 1e-6) * 2.2) * 0.9

    def save(path, x):
        with wave.open(path, "wb") as f:
            f.setnchannels(1)
            f.setsampwidth(2)
            f.setframerate(RATE)
            f.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())

    os.makedirs(os.path.join(HERE, "audio", "sfx2"), exist_ok=True)
    save(os.path.join(HERE, "audio", "soundtrack2.wav"), track[:int(total * RATE)])
    for name, sound in EFFECTS.items():
        save(os.path.join(HERE, "audio", "sfx2", name + ".wav"), sound / max(np.max(np.abs(sound)), 1e-6) * 0.8)
    print(f"soundtrack2: {total:.0f} s, {len(CUES)} cues, {len(EFFECTS)} new effects")


if __name__ == "__main__":
    main()
