#!/bin/bash
# One still every 5 s of an episode, labelled with time and shot name, tiled 6x6:  bash 3d/review.sh N tag [blend] [frames]
# -> /home/user/gimkit_movie/rev/epN_tag/sheet0..2.jpg     frames: optional comma list (default: every 120th from 60)
N=$1; TAG=${2:-r1}; M=/home/user/gimkit_movie; V=/home/user/v45/bin/python; B=${3:-$M/out/gimkit_movie_ep$N.blend}
D=$M/rev/ep${N}_$TAG; mkdir -p $D
FR=${4:-$(python3 -c "print(','.join(str(f) for f in range(60, 12960, 120)))")}
$V $M/movie/stills.py $B $D $FR 400 2>&1 | grep -c STILL
python3 - $D $M/out/ep${N}_cues.json <<'PY'
import sys, json, glob, os, subprocess
D, cj = sys.argv[1:3]; c = json.load(open(cj)); at = 0; sh = []
for n, s in c["shots"]: sh.append((at, at + s, n)); at += s
for p in sorted(glob.glob(D + "/f*.jpg")):
    f = int(os.path.basename(p)[1:7]); t = (f - 1) / 24; nm = next((n for a, b, n in sh if a <= t < b), "?")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", p, "-vf", "drawtext=text='%d\\:%02d %s':x=4:y=4:fontsize=15:fontcolor=white:box=1:boxcolor=black@0.6" % (t // 60, t % 60, nm), p[:-4] + "_l.png"], check=True)
ls = sorted(glob.glob(D + "/f*_l.png"))
for i in range(0, len(ls), 36):
    lst = D + "/l.txt"; open(lst, "w").write("".join("file '%s'\n" % x for x in ls[i:i + 36]))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-vf", "tile=6x6", "-frames:v", "1", D + "/sheet%d.jpg" % (i // 36)], check=True)
print("sheets", (len(ls) + 35) // 36, D)
PY
