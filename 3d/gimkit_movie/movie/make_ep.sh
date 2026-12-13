#!/bin/bash
# Full pipeline for one episode (3+):  ./make_ep.sh N [build|audio|all]
#   build = build the .blend only (fast check of the body file; also rewrites the cues json)
#   all   = build (cues) -> soundtrack + voice script -> XTTS voices -> mix + schedule -> rebuild with lip-sync and packed sound
set -e; N=$1; MODE=${2:-all}; M=/home/user/gimkit_movie; V=/tmp/claude-0/-home-user/7f6576db-c966-5bad-80e2-8bb7840de492/scratchpad/v45/bin/python
cd $M/movie; mkdir -p $M/out $M/ep$N/audio
$V gk_ep.py $N $M/out/gimkit_movie_ep$N.blend 2>&1 | grep -v "^Info\|^Read\|^$\|WARN" | tail -${TAIL:-6}
[ "$MODE" = build ] && exit 0
python3 gk_audio.py $M/out/ep${N}_cues.json $M/ep$N/audio $N
XTTS_THREADS=${XTTS_THREADS:-2} /home/user/xtts_env/bin/python gk_voice_xtts.py $M/ep$N/audio/voice_script_ep$N.md $M/ep$N/audio/voices$N 2>&1 | grep "FAILED\|DONE"
python3 gk_mix.py $M/out/ep${N}_cues.json $M/ep$N/audio $N
$V gk_ep.py $N $M/out/gimkit_movie_ep$N.blend 2>&1 | grep "SAVED\|Error\|Traceback" -A5
