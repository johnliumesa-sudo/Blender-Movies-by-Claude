"""Voices for SECRET AGENT TURKEY 3 with Edge TTS (pip install edge-tts; needs ffmpeg and numpy).

    python make_voices3.py
reads the VOICE tables (via make_voice_script3's numbering), writes audio/voices3/NNN_voice.wav and
audio/soundtrack3_voiced.wav: every line at its timecode, music and effects lowered under speech.
"""
import ast, asyncio, os, re, subprocess, wave
import numpy as np
import edge_tts

HERE = os.path.dirname(os.path.abspath(__file__))
RATE = 22050
PROXY = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy")
CAST = {  # voice, rate, pitch
    "NARRATOR": ("en-GB-RyanNeural", "-4%", "-2Hz"), "DOG": ("en-US-GuyNeural", "+4%", "+0Hz"),
    "TUXEDO": ("en-GB-ThomasNeural", "+0%", "-6Hz"), "KLAUS": ("en-US-ChristopherNeural", "-4%", "-12Hz"),
    "PIP": ("en-US-AnaNeural", "+12%", "+6Hz"), "FROST": ("en-US-EricNeural", "-12%", "-28Hz"),
    "BEAR": ("en-US-RogerNeural", "-8%", "-22Hz"), "BEAR 2": ("en-US-SteffanNeural", "-8%", "-24Hz"),
    "BEAR 3": ("en-AU-WilliamNeural", "-8%", "-22Hz"), "BEAR 4": ("en-CA-LiamNeural", "-10%", "-26Hz"),
    "BEAR 5": ("en-US-BrianNeural", "-10%", "-24Hz"), "ELF": ("en-US-JennyNeural", "+14%", "+18Hz"),
    "AGENT": ("en-US-AndrewNeural", "-4%", "-4Hz"),
}
src = open(os.path.join(HERE, "film3.py")).read()
table = src[src.index("SHOTS = ["):src.index("# SHOTS-TABLE-END")]
shots = [(m.group(1), int(m.group(2)), m.group(3)) for m in re.finditer(r'\("(\w+)", (\d+), "(\w+)", None\)', table)]


def literal(path, name):
    for node in ast.parse(open(path).read()).body:
        if isinstance(node, ast.Assign) and any(getattr(t, "id", None) == name for t in node.targets):
            return ast.literal_eval(node.value)
    return {}


LINES = {}
for act in sorted({s[2] for s in shots}):
    LINES.update(literal(os.path.join(HERE, act + ".py"), "VOICE"))
cues, number, start = [], 0, 0
for name, secs, _ in shots:
    for t, voice, text in sorted(LINES.get(name, (name, []))[1]):
        if not 0 <= t < secs:
            continue
        number += 1
        if voice == "SFX":
            continue
        said = re.sub(r"\*\([^)]*\)\*", " ", text)
        said = re.sub(r"Directed by [^.]*\.", " ", said)            # names are not sent to the speech service
        said = re.sub(r"[*_`]", "", said).replace("—", ", ").strip()
        if re.search(r"[A-Za-z]", said):
            cues.append((number, start + t, voice, said))
    start += secs
total = start
out = os.path.join(HERE, "audio", "voices3")
os.makedirs(out, exist_ok=True)


async def speak(sem, number, voice, said):
    path = os.path.join(out, f"{number:03d}_{voice.lower().replace(' ', '')}.mp3")
    if os.path.isfile(path) and os.path.getsize(path) > 500:
        return
    name, rate, pitch = CAST.get(voice, CAST["ELF"])
    async with sem:
        for attempt in range(4):
            try:
                await edge_tts.Communicate(said, name, rate=rate, pitch=pitch, proxy=PROXY).save(path)
                if os.path.getsize(path) > 500:
                    return
            except Exception as error:
                last = error
            await asyncio.sleep(2 * (attempt + 1))
        print("FAILED", number, voice, said[:40], last)


async def everything():
    sem = asyncio.Semaphore(4)
    await asyncio.gather(*(speak(sem, n, v, s) for n, _, v, s in cues))

asyncio.run(everything())


def load(number, voice, tempo=1.0):
    mp3 = os.path.join(out, f"{number:03d}_{voice.lower().replace(' ', '')}.mp3")
    if not os.path.isfile(mp3) or os.path.getsize(mp3) < 500:
        return None
    wav = mp3[:-4] + ".wav"
    flt = "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse"
    if tempo > 1.01:
        flt += f",atempo={tempo:.3f}"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", mp3, "-af", flt, "-ac", "1", "-ar", str(RATE), wav], check=True)
    with wave.open(wav) as f:
        return np.frombuffer(f.readframes(f.getnframes()), dtype=np.int16).astype(np.float64) / 32768


with wave.open(os.path.join(HERE, "audio", "soundtrack3.wav")) as f:
    bed = np.frombuffer(f.readframes(f.getnframes()), dtype=np.int16).astype(np.float64) / 32768
voices, duck, placed, squeezed = np.zeros(len(bed)), np.zeros(len(bed)), 0, 0
for i, (number, at, voice, said) in enumerate(cues):
    clip = load(number, voice)
    if clip is None:
        continue
    gap = (cues[i + 1][1] - at) if i + 1 < len(cues) else 99
    if len(clip) / RATE > gap + 0.25:                               # too long for its slot: speak faster
        clip = load(number, voice, min(1.45, len(clip) / RATE / max(gap + 0.15, 0.4)))
        squeezed += 1
    peak = np.max(np.abs(clip)) or 1
    a = int(at * RATE)
    clip = (clip / peak * 0.85)[:len(bed) - a]
    voices[a:a + len(clip)] += clip
    duck[max(0, a - 2000):a + len(clip) + 4000] = 1
    placed += 1
duck = np.convolve(duck, np.ones(3000) / 3000, mode="same")
mix = np.tanh((bed * (1 - 0.6 * duck) + voices) * 1.1) * 0.95
with wave.open(os.path.join(HERE, "audio", "soundtrack3_voiced.wav"), "wb") as f:
    f.setnchannels(1); f.setsampwidth(2); f.setframerate(RATE)
    f.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())
for name in os.listdir(out):                                        # keep the wav clips, drop the mp3 downloads
    if name.endswith(".mp3"):
        os.remove(os.path.join(out, name))
print(f"{placed} of {len(cues)} lines voiced, {squeezed} sped up to fit, {total} s")
