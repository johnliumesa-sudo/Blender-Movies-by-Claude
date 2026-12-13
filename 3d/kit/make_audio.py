"""
Sound for SECRET AGENT TURKEY: synthesised sound effects and a simple music bed.

Run with any Python that has numpy (Blender's own Python works):
    python make_audio.py
It reads the shot list from film.py (same folder) and writes
    audio/soundtrack.wav   the whole 9-minute track, lined up with the film
    audio/sfx/*.wav        each sound effect on its own, to reuse or replace

If the film has been re-cut, pass the cut so the sounds follow the picture:
    python make_audio.py edit_timeline.json soundtrack_edit.wav
(edit_timeline.json lists, for each strip in the edit: the shot name, the frame
it starts on, how many frames into the shot it starts, and its length.)

There are no voices here - record those from voice_script.md and lay them over this.
"""
import json
import math
import os
import sys
import re
import wave

import numpy as np

RATE = 22050
HERE = os.path.dirname(os.path.abspath(__file__))
rng = np.random.default_rng(7)


def shots():
    """(name, start second, pace, story start) for every shot in film.py."""
    src = open(os.path.join(HERE, "film.py")).read()
    table = src[src.index("SHOTS = ["):src.index("assert sum(s[1]")]
    out, start = {}, 0.0
    for m in re.finditer(r'\("(\w+)", (\d+), \w+, (None|\(([\d.]+), ([\d.]+)\))\)', table):
        name, secs = m.group(1), int(m.group(2))
        t0, t1 = (0.0, float(secs)) if m.group(3) == "None" else (float(m.group(4)), float(m.group(5)))
        out[name] = (start, (t1 - t0) / secs, t0, secs)
        start += secs
    return out, start


def t_axis(seconds):
    return np.arange(int(seconds * RATE)) / RATE


def fade(x, attack=0.01, release=0.05):
    n = len(x)
    a, r = min(int(attack * RATE), n // 2), min(int(release * RATE), n // 2)
    env = np.ones(n)
    if a:
        env[:a] = np.linspace(0, 1, a)
    if r:
        env[-r:] = np.linspace(1, 0, r)
    return x * env


def noise(seconds, smooth=1):
    x = rng.standard_normal(int(seconds * RATE))
    if smooth > 1:
        x = np.convolve(x, np.ones(smooth) / smooth, mode="same") * math.sqrt(smooth)
    return x


def sweep(f0, f1, seconds, shape="sine"):
    t = t_axis(seconds)
    freq = f0 + (f1 - f0) * t / max(seconds, 1e-6)
    phase = 2 * np.pi * np.cumsum(freq) / RATE
    wave_ = np.sin(phase)
    if shape == "square":
        wave_ = np.sign(wave_) * 0.6
    elif shape == "saw":
        wave_ = ((phase / (2 * np.pi)) % 1.0) * 2 - 1
    return wave_


def decay(x, rate):
    return x * np.exp(-rate * np.arange(len(x)) / RATE)


# ------------------------------------------------------------ the sounds --
def bonk():
    return fade(decay(sweep(320, 70, 0.3), 9) + 0.5 * decay(noise(0.3, 4), 40), 0.002, 0.05)


def thud():
    return fade(decay(sweep(110, 40, 0.35), 10) + 0.4 * decay(noise(0.35, 12), 25), 0.002, 0.08)


def boom():
    return fade(decay(sweep(90, 28, 1.4), 3) * 1.4 + decay(noise(1.4, 20), 5) * 0.7, 0.002, 0.3)


def crash():
    body = decay(noise(1.2, 3), 4) + 0.8 * decay(sweep(140, 45, 1.2), 5)
    for at in (0.12, 0.3, 0.42, 0.6, 0.85):                    # bits landing
        i = int(at * RATE)
        k = bonk() * 0.6
        body[i:i + len(k)] += k[:len(body) - i]
    return fade(body, 0.002, 0.2)


def whoosh(seconds=0.35):
    x = noise(seconds, 3) * np.sin(np.pi * t_axis(seconds) / seconds) ** 2
    return fade(x * sweep(300, 1400, seconds) * 0.5 + x * 0.5)


def creak(seconds=1.3):
    t = t_axis(seconds)
    f = 170 + 60 * np.sin(2 * np.pi * 1.3 * t) + 25 * np.sin(2 * np.pi * 9 * t)
    saw = ((np.cumsum(f) / RATE) % 1.0) * 2 - 1
    return fade(saw * (0.5 + 0.5 * np.sin(2 * np.pi * 23 * t)) * 0.5, 0.05, 0.2)


def whistle(seconds=1.2):
    t = t_axis(seconds)
    f = 2600 + 120 * np.sin(2 * np.pi * 28 * t)
    return fade(np.sin(2 * np.pi * np.cumsum(f) / RATE) * 0.6 + noise(seconds) * 0.05, 0.02, 0.08)


def alarm(seconds):
    t = t_axis(seconds)
    f = 620 + 260 * (0.5 + 0.5 * np.sin(2 * np.pi * 0.8 * t))    # wee-oo
    return fade(np.sign(np.sin(2 * np.pi * np.cumsum(f) / RATE)) * 0.25
                + np.sin(2 * np.pi * np.cumsum(f) / RATE) * 0.4, 0.3, 1.5)


def beeps(count=4):
    one = np.concatenate([fade(sweep(1250, 1250, 0.12, "square")), np.zeros(int(0.1 * RATE))])
    return np.tile(one, count)


def step(kind="run"):
    if kind == "tiptoe":
        return fade(decay(sweep(1500, 900, 0.05), 60) * 0.5, 0.001, 0.02)
    if kind == "tin":
        return fade(decay(sweep(900, 500, 0.09), 30) + 0.3 * decay(noise(0.09), 50), 0.001, 0.03)
    if kind == "boot":
        return fade(decay(noise(0.12, 10), 30) + 0.6 * decay(sweep(120, 70, 0.12), 25), 0.001, 0.04)
    return fade(decay(noise(0.07, 6), 45) * 0.8, 0.001, 0.03)


def steps(seconds, rate=6.0, kind="run", wobble=0.25):
    out = np.zeros(int(seconds * RATE))
    at = 0.0
    while at < seconds - 0.15:
        one = step(kind) * rng.uniform(0.7, 1.0)
        i = int(at * RATE)
        out[i:i + len(one)] += one[:len(out) - i]
        at += (1.0 / rate) * rng.uniform(1 - wobble, 1 + wobble)
    return out


def flap(seconds, rate=9.0):
    t = t_axis(seconds)
    return fade(noise(seconds, 5) * np.maximum(0, np.sin(2 * np.pi * rate * t)) ** 3 * 0.9, 0.02, 0.1)


def snore(seconds, voices=1):
    t = t_axis(seconds)
    out = np.zeros(len(t))
    for v in range(voices):
        period = 2.6 + 0.5 * v
        breath = np.maximum(0, np.sin(2 * np.pi * (t / period + 0.37 * v))) ** 2
        rasp = ((t * (38 + 9 * v)) % 1.0) * 2 - 1
        out += noise(seconds, 14) * breath * 0.5 + rasp * breath * 0.25
    return fade(out / max(1, voices ** 0.5), 0.3, 0.5)


def snort():
    return fade(noise(0.9, 8) * np.maximum(0, np.sin(2 * np.pi * 34 * t_axis(0.9))) * 1.6, 0.02, 0.2)


def gobble(seconds=0.6):
    t = t_axis(seconds)
    f = 700 + 500 * np.abs(np.sin(2 * np.pi * 11 * t)) - 250 * t / seconds
    voice = np.sin(2 * np.pi * np.cumsum(f) / RATE) + 0.4 * np.sin(4 * np.pi * np.cumsum(f) / RATE)
    return fade(voice * (0.5 + 0.5 * np.sin(2 * np.pi * 11 * t)) * 0.6, 0.01, 0.08)


def oink():
    t = t_axis(0.35)
    f = 210 - 60 * t / 0.35
    saw = ((np.cumsum(f) / RATE) % 1.0) * 2 - 1
    return fade(saw * (0.6 + 0.4 * np.sin(2 * np.pi * 48 * t)) * 0.6, 0.01, 0.08)


def splat():
    return fade(decay(noise(0.7, 16), 5) * np.linspace(1, 0.3, int(0.7 * RATE)) + 0.5 * thud_pad(0.7), 0.01, 0.2)


def thud_pad(seconds):
    k = thud()
    out = np.zeros(int(seconds * RATE))
    out[:len(k)] = k[:len(out)]
    return out


def engine(seconds):
    t = t_axis(seconds)
    f = 46 + 10 * np.minimum(t / 2.0, 1.0)
    saw = ((np.cumsum(f) / RATE) % 1.0) * 2 - 1
    put = np.maximum(0, np.sin(2 * np.pi * 13 * t)) ** 2
    return fade(saw * (0.5 + 0.5 * put) * 0.6 + noise(seconds, 20) * 0.15, 0.3, 0.4)


def rumble(seconds):
    return fade(noise(seconds, 40) * (0.7 + 0.3 * np.sin(2 * np.pi * 5 * t_axis(seconds))) * 1.6, 0.2, 1.0)


def hum(seconds, freq=60.0):
    t = t_axis(seconds)
    return fade(np.sin(2 * np.pi * freq * t) * 0.25 + np.sin(2 * np.pi * freq * 2 * t) * 0.1
                + noise(seconds, 30) * 0.08, 0.5, 0.5)


def wind(seconds):
    slow = np.interp(t_axis(seconds), np.linspace(0, seconds, int(seconds) + 2),
                     rng.uniform(0.4, 1.0, int(seconds) + 2))
    return fade(noise(seconds, 26) * slow, 0.8, 0.8)


def crickets(seconds):
    t = t_axis(seconds)
    chirp = (np.sin(2 * np.pi * 4300 * t) * (np.sin(2 * np.pi * 34 * t) > 0)
             * (np.sin(2 * np.pi * 1.7 * t) > 0.2))
    return fade(chirp * 0.12, 0.5, 0.5)


def fall(seconds=3.0):
    return fade(sweep(1500, 180, seconds) * np.linspace(0.6, 0.15, int(seconds * RATE))
                + noise(seconds, 6) * 0.2, 0.02, 0.6)


def door():
    return np.concatenate([creak(0.25) * 0.5, thud() * 0.8])


def click():
    return fade(decay(sweep(2400, 1800, 0.03), 80), 0.001, 0.01)


NOTES = {"E2": 82.4, "G2": 98.0, "A2": 110.0, "B2": 123.5, "D3": 146.8, "E3": 164.8, "Bb2": 116.5,
         "G3": 196.0, "A3": 220.0, "B3": 246.9, "D4": 293.7, "E4": 329.6, "Bb3": 233.1}


def music(seconds, bpm=132, lead=True):
    """A sneaky spy riff: walking bass, off-beat hi-hat, and a twangy lead line."""
    beat = 60.0 / bpm
    out = np.zeros(int(seconds * RATE))
    bass = ["E2", "E2", "G2", "E2", "A2", "Bb2", "A2", "G2"]
    tune = ["E3", None, "G3", "A3", None, "Bb3", "A3", "G3", "E3", None, "B3", "D4", "E4", None, "D4", "B3"]
    i, at = 0, 0.0
    while at < seconds - beat:
        n = int(at * RATE)
        note = fade(decay(sweep(NOTES[bass[i % 8]], NOTES[bass[i % 8]], beat * 0.9, "square"), 3) * 0.5, 0.005, 0.05)
        out[n:n + len(note)] += note[:len(out) - n]
        hat = fade(decay(noise(0.05), 70) * 0.25, 0.001, 0.02)
        h = int((at + beat / 2) * RATE)
        out[h:h + len(hat)] += hat[:max(0, len(out) - h)]
        if lead and tune[i % 16]:
            f = NOTES[tune[i % 16]] * 2
            pluck = fade(decay(sweep(f, f, beat * 0.8, "saw") + 0.5 * sweep(f * 2, f * 2, beat * 0.8), 6) * 0.3, 0.003, 0.05)
            out[n:n + len(pluck)] += pluck[:len(out) - n]
        at += beat
        i += 1
    return fade(out, 0.05, 1.2)


def sting():
    f = [NOTES["E3"] * 2, NOTES["G3"] * 2, NOTES["B3"] * 2, NOTES["E4"] * 2]
    out = np.concatenate([fade(decay(sweep(x, x, 0.22, "saw"), 5) * 0.5) for x in f[:3]]
                         + [fade(decay(sweep(f[3], f[3], 1.6, "saw") + sweep(f[3] / 2, f[3] / 2, 1.6, "square") * 0.5, 2) * 0.5, 0.005, 0.5)])
    return out


# --------------------------------------------------------- the cue sheet --
# (shot, story time, sound, volume). Times use each shot's own story clock, as in film.py.
CUES = [
    ("title", 0.3, sting(), 0.8),
    ("farm_night", 0.0, wind(20), 0.25), ("farm_night", 0.0, crickets(20), 0.6),
    ("barn_sleep", 0.0, snore(25, 3), 0.5), ("barn_sleep", 17.6, gobble(0.3), 0.5),
    ("meet_dog", 1.0, snore(19, 3), 0.35),
    ("the_map", 1.5, snore(13, 3), 0.3), ("the_map", 3.8, whoosh(), 0.9),
    ("plan_1", 0.2, click(), 0.8), ("plan_2", 6.6, click(), 0.8), ("plan_3", 10.6, click(), 0.8),
    ("plan_4", 14.1, click(), 0.8), ("plan_4", 14.6, whoosh(0.5), 0.5),
    ("flashback_walk", 2.5, steps(3.6, 3.2, "tiptoe"), 0.7), ("flashback_walk", 6.2, thud(), 0.5),
    ("flashback_walk", 7.8, steps(2.6, 4.0, "tiptoe"), 0.7),
    ("flashback_bush", 12.6, whoosh(0.25), 0.4), ("flashback_bush", 15.2, whoosh(0.25), 0.4),
    ("flashback_bush", 18.2, whoosh(0.3), 0.9), ("flashback_bush", 18.45, thud(), 0.9),
    ("flashback_fly", 21.5, steps(2.5, 8, "run"), 0.7), ("flashback_fly", 23.9, flap(1.1, 11), 0.8),
    ("flashback_fly", 25.0, bonk(), 1.0), ("flashback_fly", 26.4, thud(), 0.8),
    ("wake_buddy", 0.0, snore(8, 3), 0.4), ("wake_buddy", 4.7, click(), 0.8), ("wake_buddy", 5.32, click(), 0.8),
    ("wake_buddy", 5.94, click(), 0.8), ("wake_buddy", 8.05, gobble(), 0.8), ("wake_buddy", 8.6, snore(16, 2), 0.3),
    ("wake_buddy", 15.6, whoosh(), 0.7),
    ("sneak", 0.0, snore(10, 3), 0.35), ("sneak", 1.0, steps(8.6, 3.0, "tiptoe"), 0.7), ("sneak", 10.0, snort(), 1.0),
    ("sneak", 13.6, snore(11, 3), 0.35), ("sneak", 14.2, steps(8.2, 3.0, "tiptoe"), 0.7), ("sneak", 21.5, creak(1.0), 0.6),
    ("corner", 3.5, wind(26), 0.2), ("corner", 3.5, crickets(26), 0.4), ("corner", 5.0, steps(15, 1.7, "boot", 0.1), 0.5),
    ("corner", 13.5, gobble(0.25), 0.4), ("corner", 25.5, steps(4.4, 8, "run"), 0.7),
    ("dash", 0.0, wind(25), 0.2), ("dash", 0.6, steps(2.6, 8), 0.7), ("dash", 7.5, steps(2.6, 8), 0.7),
    ("dash", 15.1, steps(2.8, 8), 0.7), ("dash", 21.5, steps(3.4, 8), 0.7),
    ("discovered", 0.4, steps(3.4, 3.0, "tiptoe"), 0.7), ("discovered", 4.0, click(), 1.0), ("discovered", 4.05, gobble(), 0.9),
    ("discovered", 4.25, gobble(0.5), 0.7), ("discovered", 5.6, steps(3.0, 9), 0.7), ("discovered", 6.2, whistle(), 0.8),
    ("discovered", 7.8, steps(6.0, 8), 0.7), ("discovered", 8.3, steps(5.6, 5, "boot"), 0.6),
    ("security_hq", 0.0, snore(1.5, 3), 0.7), ("security_hq", 0.0, hum(8, 55), 0.3), ("security_hq", 1.4, beeps(5), 0.5),
    ("security_hq", 2.5, steps(3.5, 6, "boot"), 0.7), ("security_hq", 4.6, crash(), 0.6), ("security_hq", 3.4, door(), 0.6),
    ("barn_wakes", 1.0, gobble(), 0.6), ("barn_wakes", 1.2, gobble(0.5), 0.5), ("barn_wakes", 1.45, gobble(0.7), 0.6),
    ("barn_wakes", 1.7, gobble(0.4), 0.5), ("barn_wakes", 1.35, door(), 0.9), ("barn_wakes", 1.6, steps(3.3, 9), 0.7),
    ("barn_wakes", 5.2, thud(), 0.7), ("barn_wakes", 6.6, snore(3.4, 1), 0.9),
    ("assemble", 1.0, crash(), 1.0), ("assemble", 1.2, steps(5.5, 12, "boot"), 0.7), ("assemble", 3.4, steps(3.5, 5, "boot"), 0.5),
    ("assemble", 9.0, steps(4.0, 14, "boot"), 0.8),
    ("aerial_1", 0.0, wind(6), 0.5), ("aerial_1", 0.0, rumble(6), 0.3), ("aerial_2", 6.0, wind(6), 0.5),
    ("aerial_2", 6.0, rumble(6), 0.3), ("aerial_3", 12.0, wind(6), 0.5), ("aerial_3", 12.0, rumble(6), 0.3),
    ("chase_silos", 0.0, steps(16, 9), 0.6), ("chase_silos", 0.9, steps(15, 6, "boot"), 0.5), ("chase_silos", 4.1, bonk(), 1.0),
    ("chase_silos", 4.15, thud(), 0.8),
    ("chase_doors", 0.0, steps(12.5, 9), 0.5), ("chase_doors", 12.4, crash(), 0.9), ("chase_doors", 13.4, steps(2.6, 3, "tiptoe"), 0.7),
    ("chase_conveyor", 0.0, hum(27, 48), 0.5), ("chase_conveyor", 1.5, steps(26, 5, "boot"), 0.4),
    ("chase_conveyor", 10.5, thud(), 0.7), ("chase_conveyor", 14.0, whoosh(1.2), 0.6), ("chase_conveyor", 27.2, door(), 0.7),
    ("chase_tractor", 0.0, steps(1.6, 9), 0.7), ("chase_tractor", 1.6, flap(0.8, 12), 0.8), ("chase_tractor", 2.4, engine(11), 0.7),
    ("chase_tractor", 5.0, splat(), 0.5), ("chase_tractor", 13.4, crash(), 1.0), ("chase_tractor", 14.4, steps(3.6, 9), 0.6),
    ("chase_crates", 0.0, steps(9, 9), 0.6), ("chase_crates", 1.3, steps(18, 6, "boot"), 0.5), ("chase_crates", 9.0, crash(), 1.0),
    ("chase_crates", 19.5, bonk(), 1.0), ("chase_crates", 19.6, thud(), 0.9), ("chase_crates", 21.0, steps(9, 9), 0.6),
    ("chase_hay", 0.0, steps(2.4, 6, "boot"), 0.5), ("chase_hay", 3.0, steps(5, 3, "tiptoe"), 0.7), ("chase_hay", 9.4, thud(), 0.8),
    ("chase_hay", 11.0, gobble(0.4), 0.6), ("chase_hay", 11.0, steps(6, 10), 0.7), ("chase_hay", 11.6, steps(5, 6, "boot"), 0.5),
    ("chase_mud", 0.0, steps(1.6, 9), 0.6), ("chase_mud", 3.6, splat(), 1.0), ("chase_mud", 4.5, splat(), 1.0),
    ("chase_mud", 5.4, splat(), 1.0), ("chase_mud", 8.6, oink(), 0.9), ("chase_mud", 9.3, oink(), 0.7),
    ("chase_barrels", 0.0, steps(2.6, 9), 0.6), ("chase_barrels", 4.0, bonk(), 0.8), ("chase_barrels", 4.1, rumble(7.5), 0.9),
    ("chase_barrels", 4.6, steps(8, 7, "boot"), 0.6), ("chase_barrels", 6.9, crash(), 0.7),
    ("chase_roof", 0.0, steps(8.4, 9, "tin"), 0.7), ("chase_roof", 0.9, steps(8.5, 5, "tin"), 0.5), ("chase_roof", 8.4, flap(1.0, 11), 0.8),
    ("chase_roof", 9.4, thud(), 0.8), ("chase_roof", 12.8, whoosh(0.5), 0.6), ("chase_roof", 13.3, crash(), 0.9),
    ("chase_fence", 0.0, steps(5.4, 9), 0.6), ("chase_fence", 1.0, steps(7, 6, "boot"), 0.5), ("chase_fence", 5.4, flap(3.4, 11), 0.8),
    ("chase_fence", 7.95, thud(), 0.9), ("chase_fence", 8.65, thud(), 0.9), ("chase_fence", 8.8, steps(3.0, 9), 0.5),
    ("corn_hide", 0.0, crickets(25), 0.6), ("corn_hide", 0.0, wind(25), 0.25), ("corn_hide", 0.6, steps(7.8, 3, "tiptoe"), 0.6),
    ("corn_hide", 14.2, steps(6.6, 3, "tiptoe"), 0.6),
    ("trapdoor", 0.0, crickets(15), 0.6), ("trapdoor", 1.0, steps(5.8, 3.5, "tiptoe"), 0.6), ("trapdoor", 12.0, creak(1.4), 0.8),
    ("trapdoor", 14.5, door(), 0.9), ("trapdoor", 15.4, gobble(0.5), 0.8), ("trapdoor", 15.5, fall(3.2), 0.6),
    ("trapdoor", 19.3, thud(), 0.7), ("trapdoor", 20.0, crickets(5), 0.5),
    ("chute", 0.0, wind(12), 1.0), ("chute", 0.0, fall(3.0), 0.4), ("chute", 5.6, gobble(0.4), 0.6),
    ("base", 0.0, hum(35, 62), 0.3), ("base", 0.2, steps(2.8, 11, "tiptoe"), 0.3), ("base", 3.2, boom(), 1.0),
    ("base", 12.0, click(), 0.9), ("base", 22.0, beeps(2), 0.3),
    ("epilogue", 0.0, snore(8, 3), 0.5), ("epilogue", 0.0, crickets(8), 0.3),
]


def main():
    table, total = shots()
    # Where each shot appears in the film: [(start s, seconds into the shot, length s), ...]
    segments = {name: [(start, 0.0, float(secs))] for name, (start, pace, t0, secs) in table.items()}
    out_name = "soundtrack.wav"
    if len(sys.argv) > 1:
        cut = json.load(open(sys.argv[1]))
        segments = {name: [] for name in table}
        for strip in cut["strips"]:
            segments[strip["shot"]].append((strip["start"] / 24.0, strip["offset"] / 24.0, strip["length"] / 24.0))
        total = cut["frames"] / 24.0
        out_name = sys.argv[2] if len(sys.argv) > 2 else "soundtrack_edit.wav"
    track = np.zeros(int(total * RATE) + RATE)

    def places(shot, story):
        """Every (film time, seconds left in that strip) at which a story moment is on screen."""
        _, pace, t0, _ = table[shot]
        into = (story - t0) / pace
        return [(start + into - offset, offset + length - into)
                for start, offset, length in segments[shot] if offset - 0.05 <= into < offset + length]

    def when(shot, story):
        found = places(shot, story)
        return found[0][0] if found else None

    def lay(sound, at, volume):
        i = max(0, int(at * RATE))
        sound = sound[:max(0, len(track) - i)]
        track[i:i + len(sound)] += sound * volume

    for shot, story, sound, volume in CUES:
        for at, room in places(shot, story):
            lay(fade(sound[:int(room * RATE)], 0.002, 0.08), at, volume)

    # Long beds that run across several shots.
    siren_on, siren_off = when("discovered", 7.4), when("chase_fence", 24.0)
    if siren_on is not None and siren_off is not None and siren_off > siren_on:
        lay(alarm(siren_off - siren_on), siren_on, 0.22)
    chase_on = segments["assemble"][0][0] if segments["assemble"] else None
    chase_off = when("chase_fence", 26.0)
    if chase_on is not None and chase_off is not None and chase_off > chase_on:
        lay(music(chase_off - chase_on, 152), chase_on, 0.32)
    for name in ("flashback_walk", "flashback_bush", "flashback_fly"):
        for start, _, length in segments[name]:
            lay(music(length, 120, lead=False), start, 0.25)
    for start, _, length in segments["credits"]:
        lay(music(length, 132), start, 0.45)
    lay(music(4.5, 132), 1.6, 0.35)

    peak = np.max(np.abs(track))
    track = np.tanh(track / max(peak, 1e-6) * 2.2) * 0.9      # gentle limiter
    os.makedirs(os.path.join(HERE, "audio", "sfx"), exist_ok=True)

    def save(path, x):
        with wave.open(path, "wb") as f:
            f.setnchannels(1)
            f.setsampwidth(2)
            f.setframerate(RATE)
            f.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())

    save(os.path.join(HERE, "audio", out_name), track[:int(total * RATE)])
    library = dict(bonk=bonk(), thud=thud(), boom=boom(), crash=crash(), whoosh=whoosh(), creak=creak(), whistle=whistle(),
                   alarm=alarm(8), beeps=beeps(), footsteps_run=steps(4), footsteps_tiptoe=steps(4, 3, "tiptoe"),
                   footsteps_boots=steps(4, 5, "boot"), footsteps_roof=steps(4, 8, "tin"), wing_flap=flap(2), snoring=snore(8, 3),
                   snort=snort(), gobble=gobble(), oink=oink(), splat=splat(), tractor=engine(8), rumble=rumble(6),
                   room_hum=hum(8), wind=wind(10), crickets=crickets(10), falling=fall(), door=door(), click=click(),
                   music_spy_theme=music(30), music_chase=music(30, 152), music_sting=sting())
    for name, sound in library.items():
        save(os.path.join(HERE, "audio", "sfx", name + ".wav"), sound / max(np.max(np.abs(sound)), 1e-6) * 0.8)
    print(f"soundtrack: {total:.0f} s, {len(CUES)} cues, {len(library)} separate effects")


if __name__ == "__main__":
    main()
