#!/bin/bash
# Build one episode .blend (camera director on):  bash 3d/build.sh N [--only shotA,shotB]
# Writes /home/user/gimkit_movie/out/gimkit_movie_epN.blend (or _epN_test.blend with --only) and out/build_epN.log
N=$1; shift; M=/home/user/gimkit_movie; V=/home/user/v45/bin/python; cd $M/movie
O=$M/out/gimkit_movie_ep$N.blend; [ -n "$1" ] && O=$M/out/gimkit_movie_ep${N}_test.blend
if [ $N -le 2 ]; then $V ep$N.py $O "$@" > $M/out/build_ep$N.log 2>&1; else $V gk_ep.py $N $O "$@" > $M/out/build_ep$N.log 2>&1; fi
grep "^direct\|SAVED\|Error" $M/out/build_ep$N.log | cut -c1-200; grep -A8 Traceback $M/out/build_ep$N.log | tail -9
