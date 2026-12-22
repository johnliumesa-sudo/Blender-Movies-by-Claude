"""Join the episode files into ONE .blend: each episode is a scene (Ep1..Ep9); the MOVIE scene plays them back to back
with the soundtracks, so Render > Render Animation on MOVIE renders the whole film.
    python merge_movie.py out.blend ep1.blend ep2.blend ...      (bpy 4.5)"""
import bpy, sys, os
out, eps = sys.argv[1], sys.argv[2:]
bpy.ops.wm.read_factory_settings(use_empty=True)
M = bpy.context.scene; M.name = "MOVIE"; M.render.fps = 24; M.render.resolution_x = 1920; M.render.resolution_y = 1080
se = M.sequence_editor_create(); strips = se.strips if hasattr(se, "strips") else se.sequences
at = 1
for i, path in enumerate(eps):
    with bpy.data.libraries.load(os.path.abspath(path), link=False) as (src, dst): dst.scenes = list(src.scenes)
    sc = dst.scenes[0]; sc.name = "Ep%d" % (i + 1); n = sc.frame_end - sc.frame_start + 1
    st = strips.new_scene("Ep%d" % (i + 1), sc, 1, at); st.scene_input = "CAMERA"
    snd = False
    ose = sc.sequence_editor
    for s_ in ((ose.strips if hasattr(ose, "strips") else ose.sequences) if ose else []):
        if s_.type == "SOUND": snd = True
    sc.sync_mode = "AUDIO_SYNC"; st.volume = 1.0   # the scene strip plays the episode's own packed mix; no second sound strip
    for m in sc.timeline_markers: M.timeline_markers.new("%d:%s" % (i + 1, m.name), frame=at + m.frame - 1)
    print("EP", i + 1, n, "frames at", at, "sound", bool(snd), flush=True); at += n
M.frame_start = 1; M.frame_end = at - 1; M.sync_mode = "AUDIO_SYNC"
M.render.image_settings.file_format = "FFMPEG"; M.render.ffmpeg.format = "MPEG4"; M.render.ffmpeg.codec = "H264"; M.render.ffmpeg.audio_codec = "AAC"; M.render.filepath = "//" + os.path.basename(out)[:-6] + "_"
M.render.engine = "CYCLES"
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(out), compress=True); print("SAVED", out, "frames", M.frame_end, "scenes", len(bpy.data.scenes))
