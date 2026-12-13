# Gimkit: The Movie - build files

A non-commercial hobby fan film built entirely from Python in Blender 4.5: nine 9-minute episodes.

    bash 3d/setup.sh                 # once per machine: copies files into place, installs bpy 4.5
    bash 3d/build.sh 3               # build episode 3 -> /home/user/gimkit_movie/out/gimkit_movie_ep3.blend
    bash 3d/build.sh 3 --only rush   # build only some shots, quickly, into gimkit_movie_ep3_test.blend
    bash 3d/review.sh 3 r1           # a still every 5 s, tiled into /home/user/gimkit_movie/rev/ep3_r1/sheet0..2.jpg

- `gimkit_movie/movie/ep1.py`, `ep2.py`: episodes 1 and 2 (shots written with hand-keyed cameras).
- `gimkit_movie/movie/epN_body.py` (3-9): one episode each, run by `gk_ep.py` (`shot()` = hand-keyed camera, `scene()` = automatic coverage).
- `gk_anim.py` stage and animation, `gk_resolve.py` collision pass, `gk_direct.py` camera director, `gk_sets*.py` sets, `gk_new.py` / `models/` characters.
- `gimkit_movie/epN/audio/`: the mixed soundtrack with voices (`.flac`) and the voice schedule the cameras and mouths follow.
