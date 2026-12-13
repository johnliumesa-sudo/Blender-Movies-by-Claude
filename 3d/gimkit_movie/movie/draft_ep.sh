#!/bin/bash
# ./draft_ep.sh N  -> renders the draft frames (2 jobs x 2 threads) and encodes ep N with its mix
N=$1; M=/home/user/gimkit_movie; V=/tmp/claude-0/-home-user/7f6576db-c966-5bad-80e2-8bb7840de492/scratchpad/v45/bin/python; D=$M/draft/ep$N
mkdir -p $D; cd $M/movie
for p in 0 1; do $V render_draft.py $M/out/gimkit_movie_ep$N.blend $D $p 2 > $D.r$p.log 2>&1 & done; wait
A=$M/ep$N/audio/ep${N}_mix.wav; [ -f $A ] || A=$(ls $M/ep$N/audio/soundtrack_ep$N.wav 2>/dev/null)
ffmpeg -v error -y -framerate 6 -pattern_type glob -i "$D/*.jpg" ${A:+-i $A} -vf "fps=24,format=yuv420p" -c:v libx264 -crf 26 -preset veryfast ${A:+-c:a aac -b:a 128k -shortest} $M/draft/ep$N.mp4 && echo "ENCODED ep$N"
