#!/bin/bash
# Set up a fresh cloud session to build Gimkit: The Movie episodes. Run once from the repo root:  bash 3d/setup.sh
set -e; R=$(cd "$(dirname "$0")" && pwd)
cp $R/kit/*.py /home/user/
mkdir -p /home/user/gimkit_movie && cp -r $R/gimkit_movie/. /home/user/gimkit_movie/
mkdir -p /root/.claude/uploads/7f6576db-c966-5bad-80e2-8bb7840de492
cp $R/assets/gim_model_.blend /root/.claude/uploads/7f6576db-c966-5bad-80e2-8bb7840de492/00b11873-gim_model_.blend
for n in 1 2 3 4 5 6 7 8 9; do a=/home/user/gimkit_movie/ep$n/audio; [ -f $a/ep${n}_mix.wav ] || ffmpeg -v error -y -i $a/ep${n}_mix.flac $a/ep${n}_mix.wav; done
[ -x /home/user/v45/bin/python ] || { python3.11 -m venv /home/user/v45; /home/user/v45/bin/pip install -q "bpy==4.5.*" "numpy<2"; }
/home/user/v45/bin/python -c "import bpy; print('bpy', bpy.app.version_string)"
echo SETUP_OK
