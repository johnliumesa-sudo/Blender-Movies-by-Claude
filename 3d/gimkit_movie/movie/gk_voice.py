"""Voice a film from its voice script with Edge TTS and lay the result on its video.

    python voice_film.py voice_script.md audio/soundtrack.wav audio/voices1 [video_in.mp4 video_out.mp4]
Reads the numbered table rows (| 014 | 1:23 | DOG | line |) and speaks every non-SFX line. A line is
kept only if it fits at natural speed: it may wait up to 0.8 s for the line before it to finish, must
not run past the end of its shot, and never overlaps another line. Lines that do not fit are cut.
Writes <soundtrack>_voiced.wav, <script>_as_voiced.md (the script without the cut lines) and the video.
Needs: pip install edge-tts numpy, and ffmpeg.
"""
import asyncio, os, re, subprocess, sys, wave
import numpy as np
import edge_tts

script, bed_path, out = sys.argv[1:4]
video_in, video_out = (sys.argv[4:6] + [None, None])[:2]
RATE = 22050
PROXY = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy")
CAST = {
    "NARRATOR": ("en-GB-RyanNeural", "-4%", "-2Hz"), "DOG": ("en-US-GuyNeural", "+4%", "+0Hz"),
    "CAT": ("en-US-AnaNeural", "+6%", "+0Hz"), "GUARD": ("en-US-RogerNeural", "-4%", "-10Hz"),
    "AGENT": ("en-US-AndrewNeural", "-4%", "-4Hz"), "COLONEL COO": ("en-US-EricNeural", "-14%", "-30Hz"),
    "STOOL": ("en-US-JennyNeural", "+18%", "+20Hz"), "VOLKOV": ("ru-RU-DmitryNeural", "-6%", "-14Hz"),
    "PETROV": ("ru-RU-DmitryNeural", "+2%", "+14Hz"), "VENDOR": ("en-US-BrianNeural", "+4%", "+4Hz"),
    "PENGUIN": ("en-US-ChristopherNeural", "-16%", "-36Hz"), "BALDWIN": ("en-US-ChristopherNeural", "-8%", "-14Hz"),
    "QUACKERS": ("en-US-AnaNeural", "+12%", "+18Hz"), "PRESIDENT": ("en-US-SteffanNeural", "-6%", "-6Hz"),
    "HONK": ("en-GB-ThomasNeural", "-6%", "-20Hz"), "MOOSE": ("en-CA-LiamNeural", "-18%", "-24Hz"), "FARMER": ("en-US-SteffanNeural", "+0%", "-8Hz"),
}
CAST.update({"MEI": ("en-US-AvaNeural", "+10%", "+12Hz"), "HONG": ("en-HK-SamNeural", "-14%", "-18Hz"), "BAO": ("en-HK-YanNeural", "-8%", "-12Hz"), "JIN": ("en-GB-SoniaNeural", "-4%", "-4Hz"), "WEASEL": ("en-SG-WayneNeural", "+12%", "+22Hz"), "RABBIT": ("en-NZ-MollyNeural", "+8%", "+16Hz")})   # film 6
CAST.update({"INES": ("es-ES-ElviraNeural", "+4%", "+4Hz"), "TORO": ("es-ES-AlvaroNeural", "-12%", "-16Hz"), "BUITRE": ("es-MX-JorgeNeural", "-6%", "-6Hz"), "MAGPIE": ("en-GB-MaisieNeural", "+16%", "+20Hz")})   # film 5
CAST.update({"JACK": ("en-US-AnaNeural", "+6%", "-14Hz"), "WILLIAM": ("en-GB-MaisieNeural", "+2%", "-20Hz"), "EMMA": ("en-US-EmmaNeural", "+4%", "+18Hz"), "TYLER": ("en-US-ChristopherNeural", "+0%", "+22Hz"),
             "ORTIZ": ("en-US-JennyNeural", "+0%", "+0Hz"), "MOM": ("en-US-MichelleNeural", "+4%", "-4Hz"), "QUIZ": ("en-US-GuyNeural", "+10%", "+10Hz"), "SYSTEM": ("en-US-AriaNeural", "-10%", "-20Hz"),
             "PA": ("en-GB-SoniaNeural", "+0%", "+6Hz"), "CHEF": ("en-US-RogerNeural", "-4%", "-8Hz"), "COINZ": ("en-US-EricNeural", "+14%", "+8Hz"), "DOT": ("en-US-AnaNeural", "+4%", "+22Hz")})
CAST.update({"SPROCKET": ("en-AU-WilliamNeural", "+14%", "+16Hz"), "MAMA": ("en-US-MichelleNeural", "-2%", "+2Hz"), "POPS": ("en-US-RogerNeural", "-8%", "-12Hz"), "MAYOR": ("en-GB-ThomasNeural", "+4%", "+14Hz"),
             "NANA": ("en-GB-SoniaNeural", "-16%", "-14Hz"), "VIRUS": ("en-US-ChristopherNeural", "-22%", "-40Hz")})
DEFAULT = ("en-US-BrianNeural", "+0%", "+0Hz")
cues, shot_end, end = [], [], None
for line in open(script):
    h = re.match(r"###.*?(\d+):(\d+)\s*-\s*(\d+):(\d+)", line)
    if h:
        end = int(h.group(3)) * 60 + int(h.group(4))
    m = re.match(r"\|\s*(\d+)\s*\|\s*(\d+):(\d+)\s*\|\s*([^|]+?)\s*\|\s*(.*?)\s*\|\s*$", line)
    if not m or m.group(4).strip("* ") == "SFX":
        continue
    said = re.sub(r"\*\([^)]*\)\*", " ", m.group(5))
    said = re.sub(r"Directed by [^.]*\.", " ", said)                # names are not sent to the speech service
    said = re.sub(r"[*_`\\]", "", said).replace("—", ", ").strip()
    if re.search(r"[A-Za-z]", said):
        cues.append((int(m.group(1)), float(int(m.group(2)) * 60 + int(m.group(3))), m.group(4).strip("* "), said))
        shot_end.append(end)
os.makedirs(out, exist_ok=True)
stem = lambda n, v: os.path.join(out, f"{n:03d}_{v.lower().replace(' ', '')}")


async def speak(sem, number, voice, said):
    path = stem(number, voice) + ".mp3"
    name, rate, pitch = CAST.get(voice, DEFAULT)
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
    mp3 = stem(number, voice) + ".mp3"
    if not os.path.isfile(mp3) or os.path.getsize(mp3) < 500:
        return None
    flt = "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse"
    if tempo > 1.01:
        flt += f",atempo={tempo:.3f}"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", mp3, "-af", flt, "-ac", "1", "-ar", str(RATE), mp3[:-4] + ".wav"], check=True)
    with wave.open(mp3[:-4] + ".wav") as f:
        return np.frombuffer(f.readframes(f.getnframes()), dtype=np.int16).astype(np.float64) / 32768


with wave.open(bed_path) as f:
    assert f.getframerate() == RATE and f.getnchannels() == 1
    bed = np.frombuffer(f.readframes(f.getnframes()), dtype=np.int16).astype(np.float64) / 32768
voices, duck, kept, cursor = np.zeros(len(bed)), np.zeros(len(bed)), set(), 0.0
for i, (number, at, voice, said) in enumerate(cues):
    clip = load(number, voice)
    if clip is None:
        continue
    length = len(clip) / RATE
    start = max(at, cursor)
    limit = (shot_end[i] + 0.4) if shot_end[i] else len(bed) / RATE
    if start - at > 0.8 or start + length > limit:
        continue                                                    # does not fit: cut it
    a = int(start * RATE)
    clip = (clip / (np.max(np.abs(clip)) or 1) * 0.85)[:max(0, len(bed) - a)]
    voices[a:a + len(clip)] += clip
    duck[max(0, a - 2000):a + len(clip) + 4000] = 1
    kept.add(number)
    cursor = start + length + 0.35
duck = np.convolve(duck, np.ones(3000) / 3000, mode="same")
mix = np.tanh((bed * (1 - 0.6 * duck) + voices) * 1.1) * 0.95
voiced = bed_path[:-4] + "_voiced.wav"
with wave.open(voiced, "wb") as f:
    f.setnchannels(1); f.setsampwidth(2); f.setframerate(RATE)
    f.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())
for name in os.listdir(out):
    if name.endswith(".mp3"):
        os.remove(os.path.join(out, name))
rows = []
for line in open(script):
    m = re.match(r"\|\s*(\d+)\s*\|[^|]*\|\s*([^|]+?)\s*\|", line)
    if m and m.group(2).strip("* ") != "SFX" and int(m.group(1)) not in kept:
        continue
    rows.append(line)
open(script[:-3] + "_as_voiced.md", "w").write("".join(rows))
print(f"{len(kept)} of {len(cues)} lines kept, {len(cues) - len(kept)} cut to fit")
if video_in:
  subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", video_in, "-i", voiced, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                "-c:a", "aac", "-b:a", "160k", "-shortest", video_out], check=True)
  print("->", video_out)
