"""
SECRET AGENT TURKEY 4: NOT SO SECRET SERVICE - a 9-minute sequel, for Blender 4.5+.

REQUIRES, in the same folder: ice_kit.py, film4_shots.py, film2.py, film.py,
film_scenes.py, chase_scene.py and turkey_model.py.

Dog flies to the South Pole to meet Tuxedo, the penguin agent. Polar bears are tunnelling
towards Klaus Industries' North Pole Complex, and it is nearly Christmas.

  Inside Blender:  set SHOT below to a number or a name, Run Script,
                   then Numpad 0 for the camera view and Space to play.
  One shot:        blender --python film4.py -- --shot bear_base
  Every shot:      blender --background --python film4.py -- --all shots4/
  List the shots:  blender --background --python film4.py -- --list
"""

import importlib
import os
import sys

import bpy

SHOT = 1                            # which shot to build when run from Blender
FILM_TITLE = "NOT SO SECRET SERVICE"
RENDER_FOLDER = "//../renders_final4/frames/"
FPS = 24

_folders = [os.path.dirname(os.path.abspath(__file__))] if "__file__" in globals() else []
_folders += [os.path.dirname(bpy.path.abspath(t.filepath)) for t in bpy.data.texts if t.filepath]
_folders += [os.path.dirname(bpy.data.filepath)] if bpy.data.filepath else []
for _folder in _folders + [os.getcwd()]:
    if os.path.isfile(os.path.join(_folder, "ice_kit.py")):
        if _folder not in sys.path:
            sys.path.insert(0, _folder)
        break
else:
    raise SystemExit("film4.py needs ice_kit.py and the other film files in the same folder.")

import ice_kit as K                 # noqa: E402

ACTS = []
for _name in ("film4_shots",):
    try:
        ACTS.append(importlib.import_module(_name))
    except ModuleNotFoundError as error:
        if error.name != _name:
            raise

import models_lib                   # noqa: E402  real modelled characters (see models_lib_MAP.md)
models_lib.install(K, *ACTS)

# SHOTS-TABLE-START
SHOTS = [  # (name, film seconds, builder, story window or None)
    ("cold_open", 24, "film4_shots", None),
    ("title", 6, "film4_shots", None),
    ("meet", 26, "film4_shots", None),
    ("incognito", 18, "film4_shots", None),
    ("sweep", 34, "film4_shots", None),
    ("speech", 30, "film4_shots", None),
    ("kidnap", 26, "film4_shots", None),
    ("getaway", 12, "film4_shots", None),
    ("pursuit", 16, "film4_shots", None),
    ("in_flight", 36, "film4_shots", None),
    ("road_north", 14, "film4_shots", None),
    ("bread_bombs", 34, "film4_shots", None),
    ("border", 30, "film4_shots", None),
    ("forest", 16, "film4_shots", None),
    ("sneak", 38, "film4_shots", None),
    ("lair", 32, "film4_shots", None),
    ("showdown", 30, "film4_shots", None),
    ("missile", 22, "film4_shots", None),
    ("homecoming", 38, "film4_shots", None),
    ("medals", 24, "film4_shots", None),
    ("stinger", 12, "film4_shots", None),
    ("credits", 22, "film4_shots", None),
]
assert sum(s[1] for s in SHOTS) == 540, "the film must add up to 9 minutes"
# SHOTS-TABLE-END


def shot_start(index):
    return sum(shot[1] for shot in SHOTS[:index])


def find_shot(which):
    for index, (name, *_) in enumerate(SHOTS):
        if str(which) == name or str(which) == str(index + 1):
            return index
    raise SystemExit(f'No shot "{which}". Use 1-{len(SHOTS)} or one of: ' + ", ".join(s[0] for s in SHOTS))


def build_shot(which):
    index = find_shot(which)
    name, seconds, act, window = SHOTS[index]
    builder = getattr(sys.modules.get(act), "shot_" + name, None)
    if builder is None:
        raise SystemExit(f"{act}.py has no shot_{name}")
    K.f1.clear_everything()
    for world in list(bpy.data.worlds):                     # a keyframed sky must not leak into the next shot
        bpy.data.worlds.remove(world)
    K.f1.CAPTIONS = "characters"
    scene = bpy.context.scene
    scene.name = f"{index + 1:02d}_{name}"
    scene.render.fps = FPS
    scene.render.resolution_x, scene.render.resolution_y = 1920, 1080
    for engine in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
        try:
            scene.render.engine = engine
            break
        except TypeError:
            pass
    shot = K.Shot(name, seconds, window)
    builder(shot)
    shot.finish()
    K.f1.cartoon_look()
    K.no_shadow_text()
    scene.frame_start, scene.frame_end = 1, round(seconds * FPS)
    scene.frame_set(1)
    return index, name


def save_shot(folder, index, name):
    os.makedirs(folder, exist_ok=True)
    path = os.path.abspath(os.path.join(folder, f"{index + 1:02d}_{name}.blend"))
    scene = bpy.context.scene
    scene.render.filepath = RENDER_FOLDER + f"{index + 1:02d}_{name}/"
    scene.render.image_settings.file_format = "PNG"
    scene.sync_mode = "AUDIO_SYNC"
    track = os.path.join(os.path.dirname(os.path.abspath(folder)), "audio", "soundtrack4.wav")
    if os.path.isfile(track):
        editor = scene.sequence_editor_create()
        strips = getattr(editor, "strips", None) or editor.sequences
        strip = strips.new_sound("Soundtrack", track, 1, 1 - round(shot_start(index) * FPS))
        strip.sound.filepath = "//../audio/soundtrack4.wav"
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                space = area.spaces[0]
                space.shading.type = "MATERIAL"
                space.shading.use_scene_lights = True
                space.shading.use_scene_world = True
                space.region_3d.view_perspective = "CAMERA"
    bpy.context.preferences.filepaths.save_version = 0      # no .blend1 backups
    bpy.ops.wm.save_as_mainfile(filepath=path, compress=True)
    print(f"Saved {path}")


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if "--list" in args:
        clock = 0
        for i, (name, seconds, *_) in enumerate(SHOTS):
            print(f"{i + 1:2d}  {clock // 60}:{clock % 60:02d}  {seconds:3d}s  {name}")
            clock += seconds
    elif "--all" in args:
        folder = args[args.index("--all") + 1]
        for i in range(len(SHOTS)):
            save_shot(folder, *build_shot(i + 1))
    else:
        which = args[args.index("--shot") + 1] if "--shot" in args else SHOT
        index, name = build_shot(which)
        if "--save" in args:
            save_shot(args[args.index("--save") + 1], index, name)
