#!/bin/bash
# New music + re-mixed voices + rebuilt .blend for one episode (voices must already exist):  ./remake_ep.sh N
set -e; N=$1; M=/home/user/gimkit_movie; V=/tmp/claude-0/-home-user/7f6576db-c966-5bad-80e2-8bb7840de492/scratchpad/v45/bin/python
cd $M/movie
python3 gk_audio.py $M/out/ep${N}_cues.json $M/ep$N/audio $N
python3 gk_mix.py $M/out/ep${N}_cues.json $M/ep$N/audio $N | cut -c1-300
if [ $N -le 2 ]; then $V ep$N.py $M/out/gimkit_movie_ep$N.blend 2>&1 | grep "SAVED\|Error\|Traceback" -A6
else $V gk_ep.py $N $M/out/gimkit_movie_ep$N.blend 2>&1 | grep "SAVED\|Error\|Traceback" -A6; fi
