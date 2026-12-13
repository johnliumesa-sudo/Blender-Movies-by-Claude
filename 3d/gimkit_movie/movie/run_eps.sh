#!/bin/bash
# usage: ./run_eps.sh 3 4 ...   (episode numbers; 1 and 2 are rebuilt only — their voices are already made)
M=/home/user/gimkit_movie; V=/tmp/claude-0/-home-user/7f6576db-c966-5bad-80e2-8bb7840de492/scratchpad/v45/bin/python
cd $M/movie
for n in "$@"; do
  echo "=== ep$n $(TZ=America/Phoenix date +%H:%M)"
  if [ $n -le 2 ]; then $V ep$n.py $M/out/gimkit_movie_ep$n.blend 2>&1 | grep "SAVED\|Error" ; else ./make_ep.sh $n all 2>&1 | tail -8; fi
done
echo "=== done $(TZ=America/Phoenix date +%H:%M)"
