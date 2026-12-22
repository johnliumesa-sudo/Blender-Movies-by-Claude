"""synth.py - sound effects and instrument voices made with numpy (no samples, no downloads). Every function returns a mono float array at RATE."""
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

def oink():
    t = t_axis(0.35)
    f = 210 - 60 * t / 0.35
    saw = ((np.cumsum(f) / RATE) % 1.0) * 2 - 1
    return fade(saw * (0.6 + 0.4 * np.sin(2 * np.pi * 48 * t)) * 0.6, 0.01, 0.08)

def thud_pad(seconds):
    k = thud()
    out = np.zeros(int(seconds * RATE))
    out[:len(k)] = k[:len(out)]
    return out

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





def midi(n):
    return 440.0 * 2 ** ((n - 69) / 12)

def tone(freq, seconds, shape="sine"):
    return sweep(freq, freq, seconds, shape)

def put(track, sound, at, volume=1.0):
    i = max(0, int(at * RATE))
    sound = sound[:max(0, len(track) - i)]
    track[i:i + len(sound)] += sound * volume

def bell_hit(freq=2100.0, seconds=0.35):
    t = t_axis(seconds)
    x = sum(np.sin(2 * np.pi * freq * k * t) * a for k, a in ((1.0, 1.0), (2.41, 0.5), (3.9, 0.3), (5.2, 0.15)))
    return fade(decay(x, 14) * 0.3, 0.001, 0.05)

def chime(seconds=1.6):
    out = np.zeros(int(seconds * RATE))
    for i, n in enumerate((76, 80, 83, 88)):
        put(out, fade(decay(tone(midi(n), 1.0) + 0.3 * tone(midi(n) * 3, 1.0), 4) * 0.4, 0.002, 0.2), 0.12 * i)
    return out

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

def sparkle(seconds=2.5):
    out = np.zeros(int(seconds * RATE))
    for i in range(22):
        put(out, bell_hit(midi(84 + int(rng.integers(0, 17))), 0.4), seconds * i / 26 + rng.uniform(0, 0.05), 0.6)
    return out

def crowd(seconds=6.0):
    n = noise(seconds, 40)
    return fade(n * (0.6 + 0.4 * np.sin(2 * np.pi * 0.3 * t_axis(seconds))), 0.5, 0.8)

def fireworks(seconds=5.0):
    out = np.zeros(int(seconds * RATE))
    rng = np.random.default_rng(5)
    for k in range(int(seconds * 2.4)):
        b = boom()[:int(0.6 * RATE)] * 0.5; c = noise(0.6, 1) * np.exp(-6 * t_axis(0.6)) * 0.5; b = b + c[:len(b)]
        i = int(rng.uniform(0, seconds - 0.8) * RATE)
        out[i:i + len(b)] += b[:len(out) - i]
    return out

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

def drum_hit():
    return fade(decay(sweep(110, 55, 0.35), 9) * 1.0 + noise(0.35, 3)[:int(0.35 * RATE)] * np.exp(-30 * t_axis(0.35)) * 0.3, 0.001, 0.05)
