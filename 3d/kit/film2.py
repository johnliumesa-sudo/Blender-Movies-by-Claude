"""
SECRET AGENT TURKEY 2: FROM PIGEON WITH LOVE - a 9-minute sequel, for Blender 4.5+.

REQUIRES film.py, film_scenes.py, chase_scene.py and turkey_model.py in the same folder.

Dog, now a probationary agent, is sent to the city: the agency's carrier
pigeons have been bought by two rival spies with premium rye breadcrumbs.
He goes undercover as a pigeon. It rains.

  Inside Blender:  set SHOT below to a number or a name, Run Script,
                   then Numpad 0 for the camera view and Space to play.
  One shot:        blender --python film2.py -- --shot rain
  Every shot:      blender --background --python film2.py -- --all shots2/
  List the shots:  blender --background --python film2.py -- --list
"""

import importlib.util
import math
import os
import random
import sys

import bpy
from mathutils import Matrix, Vector

SHOT = 1                            # which shot to build when run from Blender
FILM_TITLE = "FROM PIGEON WITH LOVE"
RENDER_FOLDER = "//../renders_final2/frames/"
FPS = 24


def _load(name):
    folders = []
    if "__file__" in globals():
        folders.append(os.path.dirname(os.path.abspath(__file__)))
    for text in bpy.data.texts:
        if text.filepath:
            folders.append(os.path.dirname(bpy.path.abspath(text.filepath)))
    if bpy.data.filepath:
        folders.append(os.path.dirname(bpy.data.filepath))
    folders.append(os.getcwd())
    for folder in folders:
        path = os.path.join(folder, name + ".py")
        if os.path.isfile(path):
            spec = importlib.util.spec_from_file_location(name, path)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module
    raise SystemExit(f"film2.py needs {name}.py in the same folder.")


f1 = _load("film")                  # the first film: characters, acting, the shot system
fs, cs, tm = f1.fs, f1.cs, f1.tm
Shot, Path, V = f1.Shot, f1.Path, Vector
ramp, pulse, blend, add_turn, off, link = f1.ramp, f1.pulse, f1.blend, f1.add_turn, f1.off, f1.link
turkey_actor, farmer_actor, agent_actor = f1.turkey_actor, f1.farmer_actor, f1.agent_actor
add_lamp, glow_set, add_door = f1.add_lamp, f1.glow_set, f1.add_door
INK, PAPER, RED, YELLOW, CYAN = f1.INK, f1.PAPER, f1.RED, f1.YELLOW, f1.CYAN
METAL, METAL_DARK, RUST, PLANK = f1.METAL, f1.METAL_DARK, f1.RUST, f1.PLANK
DUST, SMOKE, STEAM = f1.DUST, f1.SMOKE, f1.STEAM
SIDES = cs.SIDES

ASPHALT = (0.10, 0.10, 0.11, 1.0)
PAVING = (0.52, 0.52, 0.50, 1.0)
PARK_GRASS = (0.22, 0.48, 0.14, 1.0)
PATH_TAN = (0.70, 0.60, 0.42, 1.0)
WATER = (0.20, 0.50, 0.80, 1.0)
STONE = (0.62, 0.62, 0.60, 1.0)
BRICKS = [(0.50, 0.22, 0.16, 1), (0.62, 0.52, 0.40, 1), (0.36, 0.38, 0.44, 1), (0.55, 0.30, 0.22, 1),
          (0.70, 0.66, 0.58, 1), (0.30, 0.34, 0.30, 1)]
WINDOW_DARK = (0.05, 0.07, 0.12, 1.0)
WINDOW_DAY = (0.45, 0.62, 0.80, 1.0)
TAXI = (0.95, 0.75, 0.05, 1.0)
TRENCH = (0.40, 0.30, 0.16, 1.0)
LEAF = (0.14, 0.40, 0.12, 1.0)
SKY_DAY, SKY_GREY, SKY_DUSK = (0.45, 0.65, 0.95, 1), (0.42, 0.45, 0.50, 1), (0.60, 0.36, 0.34, 1)

f1.LOOKS.update({
    "pigeon": dict(BODY=(0.40, 0.43, 0.50, 1), BREAST=(0.50, 0.42, 0.56, 1), NECK=(0.12, 0.48, 0.36, 1),
                   HEAD=(0.38, 0.41, 0.48, 1), FEATHER_BROWN=(0.44, 0.47, 0.55, 1), COVERT=(0.34, 0.37, 0.44, 1),
                   FEATHER_DARK=(0.10, 0.11, 0.14, 1), FEATHER_TIP=(0.18, 0.19, 0.23, 1),
                   FEATHER_BAR=(0.56, 0.59, 0.66, 1), BEAK=(0.22, 0.22, 0.25, 1), LEGS=(0.85, 0.32, 0.38, 1)),
    "painted": dict(BODY=(0.30, 0.32, 0.36, 1), BREAST=(0.36, 0.37, 0.42, 1), FEATHER_BROWN=(0.34, 0.36, 0.40, 1),
                    COVERT=(0.27, 0.29, 0.33, 1), FEATHER_TIP=(0.45, 0.47, 0.52, 1)),
    "penguin": dict(BODY=(0.03, 0.03, 0.04, 1), BREAST=(0.95, 0.95, 0.93, 1), NECK=(0.03, 0.03, 0.04, 1),
                    HEAD=(0.03, 0.03, 0.04, 1), FEATHER_BROWN=(0.04, 0.04, 0.05, 1), COVERT=(0.03, 0.03, 0.04, 1),
                    FEATHER_DARK=(0.02, 0.02, 0.03, 1), FEATHER_TIP=(0.05, 0.05, 0.06, 1),
                    FEATHER_BAR=(0.06, 0.06, 0.07, 1), BEAK=(0.95, 0.55, 0.1, 1), LEGS=(0.95, 0.55, 0.1, 1)),
})


# ------------------------------------------------------------- characters --
def make_bird(look, scale, snood=False, tail=0.45):
    """A smaller bird built on the turkey: no snood, short tail."""
    tm.SNOOD, tm.TAIL_SIZE = snood, tail
    bird = f1.make_turkey(look, scale)
    tm.SNOOD, tm.TAIL_SIZE = True, 1.0
    return bird


def make_pigeons(count):
    """A flock: one built, the rest copies in slightly different sizes."""
    first = make_bird("pigeon", 0.34)
    flock = [first] + [fs.clone(first) for _ in range(count - 1)]
    rng = random.Random(count)
    for i, bird in enumerate(flock):
        bird.name = f"Pigeon{i + 1}"
        bird.scale = (rng.uniform(0.3, 0.37),) * 3
    return flock


def make_colonel():
    """Colonel Coo: the biggest pigeon, with a peaked cap and medals."""
    coo = make_bird("pigeon", 0.44)
    kit = tm.Parts()
    head = {"Head": 1.0}
    kit.blob((0.68, 0, 1.40), (0.10, 0.10, 0.03), (0.10, 0.20, 0.12, 1), head)
    kit.blob((0.76, 0, 1.385), (0.07, 0.08, 0.012), INK, head)
    kit.blob((0.70, 0, 1.425), (0.03, 0.03, 0.02), YELLOW, head)
    for y in (-0.08, 0.0, 0.08):
        kit.blob((0.42, y, 0.93), (0.025, 0.03, 0.03), YELLOW, {"Body": 1.0})
    kit.to_object("ColonelKit", coo, fs.paint_material())
    coo.name = "ColonelCoo"
    return coo


def make_dog(painted=False):
    dog = f1.make_turkey("painted" if painted else "bronze")
    f1.give_hat(dog)
    dog.name = "Dog"
    return dog


def make_spies():
    """Volkov (tall) and Petrov (short): trench coats, dark hats, sunglasses."""
    saved = (cs.SHIRT, cs.DENIM, cs.STRAW, cs.BOOTS)
    spies = []
    for i, (name, size) in enumerate((("Volkov", 1.12), ("Petrov", 0.84))):
        cs.SHIRT, cs.DENIM = TRENCH, tuple(c * 0.92 for c in TRENCH[:3]) + (1,)
        cs.STRAW, cs.BOOTS = (0.12, 0.12, 0.13, 1), (0.02, 0.02, 0.02, 1)
        spy = cs.build_farmer(net=False)
        kit = tm.Parts()
        head = {"Head": 1.0}
        kit.blob((0.128, 0, 1.607), (0.012, 0.03, 0.008), INK, head)
        for side, _ in SIDES:
            kit.blob((0.122, 0.048 * side, 1.605), (0.02, 0.042, 0.028), INK, head)
            kit.blob((0.06, 0.13 * side, 1.44), (0.09, 0.05, 0.07), TRENCH, {"Chest": 1.0})   # collar
        kit.blob((0, 0, 1.0), (0.19, 0.22, 0.03), (0.3, 0.22, 0.12, 1), {"Hips": 1.0})        # belt
        if i == 1:
            kit.blob((0.02, 0, 1.42), (0.11, 0.13, 0.05), RED, {"Neck": 1.0})                 # red scarf
        kit.to_object("SpyKit", spy, fs.paint_material())
        spy.name, spy.scale = name, (size,) * 3
        spies.append(spy)
    cs.SHIRT, cs.DENIM, cs.STRAW, cs.BOOTS = saved
    return spies


def make_citizens(count=4):
    """Passers-by: the farmer body in city colours, cloned."""
    saved = (cs.SHIRT, cs.DENIM, cs.STRAW)
    looks = [((0.2, 0.45, 0.7, 1), (0.15, 0.15, 0.2, 1), (0.3, 0.2, 0.1, 1)),
             ((0.8, 0.75, 0.2, 1), (0.35, 0.25, 0.2, 1), (0.6, 0.1, 0.1, 1))]
    people = []
    for i in range(min(count, 2)):
        cs.SHIRT, cs.DENIM, cs.STRAW = looks[i]
        people.append(cs.build_farmer(net=False))
    cs.SHIRT, cs.DENIM, cs.STRAW = saved
    while len(people) < count:
        people.append(fs.clone(people[len(people) % 2]))
    for i, person in enumerate(people):
        person.name, person.scale = f"Citizen{i + 1}", ((0.95, 1.03, 0.9, 1.08)[i % 4],) * 3
    return people


def bird_actor(path=None, **kwargs):
    """A pigeon on the ground: a turkey_actor with its tail kept folded."""
    inner = kwargs.pop("extra", None)

    def extra(pose, t):
        pose["tail_fold"] = 1.0
        return (inner(pose, t) or pose) if inner else pose

    return turkey_actor(path, extra=extra, **kwargs)


def flyer(at, heading=0.0, rate=3.4, seed=0.0, extra=None):
    """A bird in the air. `at` (and optionally `heading`) are functions of t."""
    def pose_at(t):
        pose = tm.fly_pose((t * rate + seed) % 1.0)
        f1.turkey_face(pose, 0.2, 0.5)
        pose["tail_fold"] = 0.6
        if extra:
            pose = extra(pose, t) or pose
        pose["at"] = at(t)
        if "heading" not in pose:
            pose["heading"] = heading(t) if callable(heading) else heading
        return pose
    return pose_at


def swarm(shot, flock, centre, spread=2.2, height=2.2, lag=0.35, start=0.0):
    """Send a flock flying after a moving point, each bird weaving round it."""
    for i, bird in enumerate(flock):
        a, r = 2.4 * i, spread * (0.4 + 0.6 * ((i * 7) % 5) / 4)

        def at(t, i=i, a=a, r=r):
            base = centre(max(t - lag - 0.07 * i, start))
            return base + V((r * math.cos(a + 1.7 * t), r * math.sin(a + 1.3 * t),
                             height + 0.5 * math.sin(2.3 * t + i)))

        def heading(t, at=at):
            d = at(t + 0.1) - at(t - 0.1)
            return math.atan2(d.y, d.x)

        shot.actor(bird, flyer(at, heading, seed=0.17 * i))


# ------------------------------------------------------------- the city --
class City:
    """Collects the solid parts of a city set, plus its lit windows and lamps."""

    def __init__(self, night=False, seed=1):
        self.sets, self.glow, self.night = fs.Set(), fs.Set(), night
        self.rng = random.Random(seed)
        self.lamps = []
        self.has_glow = False

    def building(self, x, y, w, d, h, colour=None, lit=0.45, face=-1):
        """A block with rows of windows on the side facing the camera (face=-1: -Y)."""
        s, rng = self.sets, self.rng
        colour = colour or rng.choice(BRICKS)
        s.box((x, y, h / 2), (w, d, h), colour)
        s.box((x, y, h + 0.2), (w + 0.4, d + 0.4, 0.4), tuple(c * 0.7 for c in colour[:3]) + (1,))
        fy = y + face * (d / 2 + 0.03)
        cols, floors = max(1, int(w / 1.7)), max(1, int((h - 1.8) / 1.6))
        for c in range(cols):
            for f in range(floors):
                wx, wz = x - w / 2 + (c + 0.5) * w / cols, 2.4 + f * 1.6
                if self.night and rng.random() < lit:
                    self.glow.box((wx, fy, wz), (0.85, 0.06, 0.95), PAPER)
                    self.has_glow = True
                else:
                    s.box((wx, fy, wz), (0.85, 0.06, 0.95), WINDOW_DARK if self.night else WINDOW_DAY)
                s.box((wx, fy + face * 0.02, wz - 0.52), (1.0, 0.08, 0.08), STONE)
        s.box((x, fy, 1.1), (1.2, 0.08, 2.2), (0.15, 0.10, 0.08, 1))                   # front door

    def row(self, x0, x1, y, depth=8.0, low=8.0, high=20.0, face=-1):
        """A terrace of buildings between x0 and x1."""
        x = x0
        while x < x1:
            w = self.rng.uniform(6, 11)
            self.building(x + w / 2, y, w - 0.3, depth, self.rng.uniform(low, high), face=face)
            x += w

    def skyline(self, y=60.0, x0=-90, x1=90, base=0.0):
        """Tall towers in the distance. `base` is how far down they go."""
        rng, x = self.rng, x0
        while x < x1:
            w, h = rng.uniform(8, 16), rng.uniform(22, 60)
            yy = y + rng.uniform(0, 40)
            colour = tuple(c * 0.6 for c in rng.choice(BRICKS)[:3]) + (1,)
            self.sets.box((x, yy, (h + base) / 2), (w, w, h - base), colour)
            for _ in range(int((h - base) / 3)):
                wx, wz = x + rng.uniform(-w / 2.4, w / 2.4), rng.uniform(4 + base, h - 2)
                if self.night:
                    self.glow.box((wx, yy - w / 2 - 0.05, wz), (1.2, 0.08, 1.4), PAPER)
                    self.has_glow = True
                else:
                    self.sets.box((wx, yy - w / 2 - 0.05, wz), (1.2, 0.08, 1.4), WINDOW_DAY)
            x += w + rng.uniform(1, 6)

    def street(self, y=0.0, x0=-60.0, x1=60.0, width=8.0):
        s = self.sets
        s.box(((x0 + x1) / 2, y, 0.01), (x1 - x0, width, 0.02), ASPHALT)
        x = x0
        while x < x1:
            s.box((x + 1, y, 0.025), (2.0, 0.16, 0.01), PAPER)
            x += 4.5
        for side in (-1, 1):
            s.box(((x0 + x1) / 2, y + side * (width / 2 + 1.5), 0.07), (x1 - x0, 3.0, 0.14), PAVING)

    def lamp_post(self, x, y, base=0.14):
        s = self.sets
        s.stick((x, y, base), (x, y, 4.2), 0.07, 0.05, METAL_DARK, 8)
        s.stick((x, y, 4.2), (x, y - 0.8, 4.4), 0.04, 0.04, METAL_DARK, 6)
        s.box((x, y - 0.9, 4.33), (0.45, 0.3, 0.12), METAL_DARK)
        if self.night:
            self.glow.ball((x, y - 0.9, 4.24), (0.14, 0.14, 0.08), PAPER)
            self.has_glow = True
            self.lamps.append((x, y - 0.9, 4.0))

    def car(self, x, y, colour, turn=0.0, taxi=False, into=None):
        add_car(into or self.sets, x, y, colour, turn, taxi)

    def tree(self, x, y, h=4.5):
        s = self.sets
        s.stick((x, y, 0), (x, y, h * 0.55), 0.16, 0.11, PLANK, 8)
        for dx, dy, dz, r in ((0, 0, 0.75, 1.3), (0.7, 0.2, 0.6, 0.9), (-0.6, -0.3, 0.62, 1.0), (0.1, 0.5, 0.95, 0.9)):
            s.ball((x + dx, y + dy, h * dz), (r, r, r * 0.85), LEAF)

    def bench(self, x, y, turn=0.0):
        s = self.sets
        spin = Matrix.Rotation(turn, 4, "Z")
        at = lambda dx, dy, dz: V((x, y, 0)) + spin @ V((dx, dy, dz))
        s.box(at(0, 0, 0.45), (1.9, 0.5, 0.07), PLANK, turn)
        s.box(at(0, 0.27, 0.8), (1.9, 0.07, 0.5), PLANK, turn)
        for dx in (-0.8, 0.8):
            s.box(at(dx, 0, 0.22), (0.08, 0.5, 0.44), METAL_DARK, turn)

    def fountain(self, x, y):
        s = self.sets
        s.stick((x, y, 0), (x, y, 0.5), 2.6, 2.6, STONE, 28)
        s.stick((x, y, 0.5), (x, y, 0.52), 2.35, 2.35, WATER, 28)
        s.stick((x, y, 0.5), (x, y, 1.6), 0.35, 0.25, STONE, 12)
        s.stick((x, y, 1.6), (x, y, 1.75), 1.0, 1.1, STONE, 20)
        s.stick((x, y, 1.75), (x, y, 1.77), 0.9, 0.9, WATER, 20)
        s.stick((x, y, 1.75), (x, y, 2.5), 0.15, 0.1, STONE, 8)

    def statue(self, x, y):
        s = self.sets
        s.box((x, y, 0.9), (1.4, 1.4, 1.8), STONE)
        s.box((x, y, 1.85), (1.7, 1.7, 0.12), STONE)
        bronze = (0.25, 0.38, 0.30, 1)
        s.stick((x, y, 1.9), (x, y, 3.1), 0.32, 0.26, bronze, 10)                      # a stern general
        s.ball((x, y, 3.3), (0.22, 0.22, 0.25), bronze)
        s.stick((x, y, 3.48), (x, y, 3.56), 0.34, 0.3, bronze, 12)
        s.stick((x - 0.3, y, 2.9), (x + 0.75, y, 3.25), 0.07, 0.06, bronze, 6)         # pointing

    def build(self, name, lamp_power=1800):
        self.sets.build(name)
        if self.has_glow:
            obj = self.glow.build(name + "Lights")
            obj.data.materials.clear()
            obj.data.materials.append(fs.glow_material("City_Glow", (1.0, 0.78, 0.42, 1), 2.4))
        for x, y, z in self.lamps:
            add_lamp((x, y, z), lamp_power, (1.0, 0.82, 0.55))


def add_car(sets, x, y, colour, turn=0.0, taxi=False):
    spin = Matrix.Rotation(turn, 4, "Z")
    at = lambda dx, dy, dz: V((x, y, 0)) + spin @ V((dx, dy, dz))
    sets.box(at(0, 0, 0.6), (4.0, 1.7, 0.7), colour, turn)
    sets.box(at(-0.2, 0, 1.2), (2.1, 1.55, 0.6), colour, turn, taper=(0.75, 0.9))
    sets.box(at(-0.2, 0, 1.2), (2.0, 1.6, 0.4), WINDOW_DARK, turn, taper=(0.8, 1.0))
    for dx in (-1.3, 1.3):
        for dy in (-0.86, 0.86):
            hub, axle = at(dx, dy, 0.36), spin @ V((0, 0.12, 0))
            sets.stick(hub - axle, hub + axle, 0.36, 0.36, INK, 14)
    for dy in (-0.6, 0.6):
        sets.box(at(2.0, dy, 0.62), (0.06, 0.3, 0.16), PAPER, turn)                    # headlights
        sets.box(at(-2.0, dy, 0.62), (0.06, 0.3, 0.16), RED, turn)
    if taxi:
        sets.box(at(-0.2, 0, 1.58), (0.6, 0.3, 0.2), PAPER, turn)
        for dy in (-0.86, 0.86):
            sets.box(at(0, dy, 0.6), (2.6, 0.02, 0.14), INK, turn)


def moving_car(shot, colour, x_at, y, taxi=False, turn=0.0, name="Car"):
    """A car that drives: x_at(t) gives its position along the street."""
    body = fs.Set()
    add_car(body, 0, 0, colour, 0.0, taxi)
    car = body.build(name)
    shot.outlined.objects.link(car)
    car.rotation_euler = (0, 0, turn)
    for frame, t in shot.frames():
        car.location = (x_at(t), y, 0.02 * abs(math.sin(13 * t)))
        car.keyframe_insert("location", frame=frame)
    return car


def city_light(mood="day"):
    if mood == "day":
        return fs.add_lighting(SKY_DAY, 1.0, (0.4, 0.5, -0.75), 4.2)
    if mood == "grey":
        return fs.add_lighting(SKY_GREY, 1.1, (0.2, 0.4, -0.9), 1.6, (0.8, 0.85, 0.95))
    if mood == "dusk":
        return fs.add_lighting(SKY_DUSK, 0.9, (0.75, 0.35, -0.4), 2.6, (1.0, 0.62, 0.4))
    return fs.add_lighting((0.012, 0.018, 0.06, 1), 1.0, (0.3, 0.5, -0.8), 1.4, (0.6, 0.72, 1.0))


def park_set(mood="day", seed=4):
    """The park: lawns, paths, a fountain, a statue, benches - and the city behind."""
    night = mood == "night"
    city = City(night, seed)
    s = city.sets
    fs.add_ground(s, ASPHALT)
    s.box((0, 4, 0.02), (56, 34, 0.04), PARK_GRASS)
    s.box((0, 2, 0.04), (56, 2.4, 0.02), PATH_TAN)                                     # paths
    s.box((0, 4, 0.04), (2.4, 34, 0.02), PATH_TAN)
    s.stick((0, 2, 0.03), (0, 2, 0.06), 4.6, 4.6, PATH_TAN, 32)
    city.fountain(0, 2)
    city.statue(-9, 6.5)
    for x, y, turn in ((6.5, 4.2, 0.0), (-6.5, 4.2, 0.0), (12, -0.2, math.pi), (-13, -0.2, math.pi)):
        city.bench(x, y, turn)
    rng = random.Random(seed)
    for x, y in ((-16, 9), (-21, 3), (15, 10), (21, 5), (9, 14), (-5, 15), (24, 13), (-25, 12), (3, 18), (-14, 17)):
        city.tree(x, y, rng.uniform(4, 6))
    for x in (-19, -10, 10, 19):
        city.lamp_post(x, 3.6, 0.04)
    for x in range(-27, 28, 3):                                                        # railings
        s.stick((x, -13, 0), (x, -13, 1.0), 0.04, 0.04, INK, 5)
    s.stick((-27, -13, 0.95), (27, -13, 0.95), 0.03, 0.03, INK, 4)
    s.box((-20, 5.5, 0.45), (0.5, 0.5, 0.9), (0.15, 0.3, 0.15, 1))                     # bins
    s.box((17, 5.5, 0.45), (0.5, 0.5, 0.9), (0.15, 0.3, 0.15, 1))
    city.row(-48, 48, 28, low=10, high=24)
    city.skyline(55)
    city.build("ParkSet")
    city_light(mood)
    return city


BENCH = V((6.5, 4.2, 0))            # the spies' bench
FLOCK_SPOTS = [(-2.5, -1.5), (-1.2, -2.6), (0.4, -3.0), (1.9, -2.3), (3.0, -1.2), (-3.4, -3.4), (-0.6, -4.4),
               (2.4, -4.0), (4.2, -3.0), (-4.6, -1.8), (1.0, -5.2), (-2.2, -5.6)]


# --------------------------------------------------------- acting helpers --
def wrap_angle(a):
    return (a + math.pi) % (2 * math.pi) - math.pi


def yaw_to(me, heading, target):
    """How far a character at `me`, facing `heading`, must turn its head to see `target`."""
    return max(-2.2, min(2.2, wrap_angle(math.atan2(target[1] - me[1], target[0] - me[0]) - heading)))


def peck(pose, t, seed=0.0, amount=1.0):
    dip = max(0.0, math.sin(2 * math.pi * (0.9 * t + seed))) ** 3 * amount
    add_turn(pose, "Neck1", pitch=-0.9 * dip)
    add_turn(pose, "Body", pitch=-0.25 * dip)


def then(first, second, when, over=0.35):
    """Play one performance, then melt into another (take-offs, landings, swaps)."""
    return lambda t: blend(first(t), second(t), ramp(t, when, when + over))


def pecking_bird(spot, heading, seed, stare=None, busy=None, path=None, **kwargs):
    """A pigeon minding its own business. stare=(target function, amount function)
    makes it stop and look at something; busy(t) scales the pecking."""
    own_look, inner = kwargs.pop("look", None), kwargs.pop("extra", None)

    def look(t):
        if own_look:
            return own_look(t)
        if not stare:
            return 0.0
        here = path.at(t) if path else spot
        return yaw_to(here, path.heading(t) if path else heading, stare[0](t)) * stare[1](t)

    def extra(pose, t):
        pose["tail_fold"] = 1.0
        calm = (1 - stare[1](t)) if stare else 1.0
        peck(pose, t, seed, calm * (busy(t) if busy else 1.0))
        return (inner(pose, t) or pose) if inner else pose

    return turkey_actor(path, at=(spot[0], spot[1], spot[2] if len(spot) > 2 else 0.0), heading=heading,
                        seed=seed, look=look, extra=extra, **kwargs)


def circling(centre, radius, height, speed, phase, rise=None):
    """An air path: round and round a point (which may move), optionally climbing."""
    fixed = None if callable(centre) else V((centre[0], centre[1], centre[2] if len(centre) > 2 else 0.0))
    point = centre if callable(centre) else (lambda t: fixed)

    def at(t):
        a = phase + speed * t
        return point(t) + V((radius * math.cos(a), radius * math.sin(a), height + (rise(t) if rise else 0.0)))

    def heading(t):
        d = at(t + 0.1) - at(t - 0.1)
        return math.atan2(d.y, d.x)

    return at, heading


def seated(extra=None):
    """An `extra` for farmer_actor: sitting on a bench."""
    def act(pose, t):
        pose = blend(pose, dict(fs.SIT, UpperArm_L=(0.9, 0, -1.2), ForeArm_L=(0, -1.5, 0),
                                UpperArm_R=(0.9, 0, 1.2), ForeArm_R=(0, 1.5, 0), Net=(0, 0, 0)), 1.0)
        return (extra(pose, t) or pose) if extra else pose
    return act


def add_newspaper(shot, x, y, lowered=None):
    """A newspaper with two eye holes, held up in front of a seated spy."""
    paper = fs.Set()
    paper.box((0, 0, 0), (0.62, 0.02, 0.46), PAPER)
    for i in range(5):
        paper.box((0, -0.012, 0.16 - 0.07 * i), (0.5, 0.004, 0.02), (0.5, 0.5, 0.5, 1))
    for dx in (-0.07, 0.07):
        paper.box((dx, -0.014, 0.12), (0.05, 0.006, 0.035), INK)
    sheet = paper.build("Newspaper")
    for frame, t in shot.frames():
        down = lowered(t) if lowered else 0.0
        sheet.location = (x, y - 0.42, 1.12 - 0.5 * down)
        sheet.rotation_euler = (-0.25 - 0.9 * down, 0, 0)
        sheet.keyframe_insert("location", frame=frame)
        sheet.keyframe_insert("rotation_euler", frame=frame)
    return sheet


def capsule(shot, at):
    """The tiny glowing message capsule. `at(t)` gives its position."""
    pill = glow_set(lambda s: s.ball((0, 0, 0), (0.06, 0.035, 0.035), PAPER), "Capsule", (1.0, 0.2, 0.1, 1), 6.0)
    for frame, t in shot.frames():
        pill.location = at(t)
        pill.keyframe_insert("location", frame=frame)
    return pill


def add_rain(shot, start, area=(-22, 22, -14, 20), drops=420):
    """Rain from `start` on: one sheet of streaks falling in a loop."""
    rng = random.Random(9)
    streaks = fs.Set()
    for _ in range(drops):
        x, y, z = rng.uniform(area[0], area[1]), rng.uniform(area[2], area[3]), rng.uniform(0, 12)
        streaks.stick((x, y, z), (x + 0.03, y, z + 0.35), 0.008, 0.008, (0.75, 0.82, 0.95, 1), 3)
    rain = streaks.build("Rain")
    for frame in range(1, round(shot.seconds * FPS) + 2):
        t = shot.story((frame - 1) / FPS)
        rain.location = (0, 0, -((t * 14.0) % 6.0) if t >= start else 60.0)
        rain.keyframe_insert("location", frame=frame)
    return rain


def street_set(mood="day", seed=7, cart=None, traffic_light=False):
    """A city street: road, pavements, a terrace of buildings, lamp posts, parked cars."""
    city = City(mood in ("night", "dusk"), seed)
    s = city.sets
    fs.add_ground(s, ASPHALT)
    city.street(0, -70, 70, 8)
    city.row(-66, 66, 11.2, depth=8, low=9, high=22)
    city.skyline(40)
    for x in range(-54, 55, 12):
        city.lamp_post(x, 6.8)
    for x, colour in ((-22, (0.6, 0.1, 0.1, 1)), (-9.5, (0.15, 0.3, 0.6, 1)), (17, (0.2, 0.45, 0.25, 1)), (31, (0.7, 0.7, 0.72, 1))):
        city.car(x, 2.9, colour)
    for x in (-14, 8, 26):                                                             # hydrants
        s.stick((x, 4.5, 0.14), (x, 4.5, 0.7), 0.12, 0.1, RED, 8)
        s.ball((x, 4.5, 0.74), (0.13, 0.13, 0.1), RED)
    for x in (-30, 12):                                                                # bins
        s.stick((x, 6.9, 0.14), (x, 6.9, 0.95), 0.28, 0.32, (0.15, 0.3, 0.2, 1), 10)
    s.stick((0, 4.4, 0.14), (0, 4.4, 2.8), 0.04, 0.04, METAL, 6)                        # bus stop
    s.box((0, 4.38, 2.6), (0.7, 0.04, 0.5), (0.1, 0.3, 0.7, 1))
    if cart is not None:                                                               # hot dog cart
        x, y = cart
        s.box((x, y, 0.75), (1.8, 0.9, 0.9), METAL)
        s.box((x, y, 1.22), (1.9, 1.0, 0.06), METAL_DARK)
        for dx in (-0.6, 0.6):
            s.stick((x + dx, y - 0.5, 0.42), (x + dx, y + 0.5, 0.42), 0.28, 0.28, INK, 12)
        s.stick((x, y, 1.2), (x, y, 2.6), 0.03, 0.03, METAL, 6)
        s.stick((x, y, 2.5), (x, y, 2.95), 1.3, 0.05, RED, 12)                          # umbrella
        s.box((x, y - 0.47, 0.8), (1.5, 0.03, 0.5), PAPER)
    if traffic_light:
        s.stick((3.2, 4.3, 0.14), (3.2, 4.3, 3.4), 0.06, 0.06, INK, 6)
        s.box((3.2, 4.25, 3.1), (0.3, 0.2, 0.8), INK)
    city.build("StreetSet")
    if cart is not None:
        fs.add_text("TURKEY\nDOGS", (cart[0], cart[1] - 0.5, 0.8), 0.17, fs.flat_material("Sign_Ink", INK))
    city_light(mood)
    return city


WALK = 0.14                         # pavement height


def walker(points, look=None, extra=None):
    """A passer-by strolling along the pavement."""
    path = Path([(t, x, y, WALK) for t, x, y in points])
    return path, farmer_actor(path, gait=lambda t: path.distance(t) * 2.4, look=look,
                              extra=lambda pose, t: blend((extra(pose, t) or pose) if extra else pose,
                                                          dict(f1.F_STAND, Net=(0, 0, 0), UpperArm_R=(0, 0, 1.3)), 0.75))


def title_card(shot, lines):
    """White-on-black scribbled title lines: (text, start, y, x, size, colour)."""
    fs.add_lighting((0, 0, 0, 1), 0.0, (0, 0, -1), 0.0)
    shot.camera((0, -10, 1), (0, 0, 1))
    for text, start, y, x, size, colour in lines:
        shot.caption(text, start, shot.t1 + 1, y=y, x=x, size=size, colour=colour, keep=True)


# ================================================================== SHOTS ==
def shot_cold_open(shot):
    """Night in the park. A pigeon makes a delivery to a man on a bench."""
    park_set("night")
    volkov, petrov = make_spies()
    seat = BENCH + V((-0.4, -0.05, 0))
    leave = Path([(0, seat.x, seat.y), (17.0, seat.x, seat.y), (17.8, seat.x, seat.y - 1.4), (22.5, seat.x + 9, 1.8)],
                 facing=-math.pi / 2)

    def volkov_act(pose, t):
        sitting = dict(seated()(dict(pose), t))
        take = pulse(t, 8.4, 10.2, 0.3)
        sitting = blend(sitting, dict(sitting, UpperArm_R=(1.3, 0.4, 1.0), ForeArm_R=(0, 0.6, 0)), take)
        add_turn(sitting, "Head", pitch=-0.25 * pulse(t, 9.6, 11.4, 0.2) + 0.2 * math.sin(9 * t) * pulse(t, 11.4, 12.4, 0.2))
        return blend(sitting, pose, ramp(t, 16.6, 17.4))

    shot.actor(volkov, farmer_actor(leave, extra=volkov_act, look=lambda t: 0.5 * pulse(t, 5.0, 8.0)))
    shot.extra(petrov, dict(f1.F_STAND, at=V((0, 0, -30))))
    paper = add_newspaper(shot, seat.x, seat.y, lowered=lambda t: ramp(t, 5.0, 6.0))
    perch = BENCH + V((0.75, 0.25, 1.05))
    arrive, salute, depart = 6.2, 11.2, 13.4

    def air(t):
        if t < arrive:
            k = ramp(t, 1.0, arrive)
            return V((-14, 14, 9)).lerp(perch, k) + V((0, 0, 2.5 * math.sin(math.pi * k)))
        k = ramp(t, depart, depart + 4.0)
        return perch.lerp(V((24, 16, 11)), k) + V((0, 0, 2.0 * math.sin(math.pi * k)))

    courier = make_pigeons(1)[0]

    def perched(t):
        pose = f1.turkey_stand(t)
        pose["tail_fold"] = 1.0
        f1.turkey_face(pose, -0.3, 0.0)
        f1.turkey_look(pose, 1.2)
        k = pulse(t, salute, salute + 1.4, 0.2)                    # a crisp salute
        pose["Wing1_L"] = tuple(a + (b - a) * k for a, b in zip(pose["Wing1_L"], (0.3, -0.2, 1.0)))
        pose["fold"] = 1 - k
        pose["at"], pose["heading"] = perch, -math.pi / 2
        return pose

    flying = flyer(air, lambda t: -0.6 if t < arrive else 0.5)
    shot.actor(courier, then(then(flying, perched, arrive - 0.3), flying, depart))
    hand = seat + V((0.25, -0.45, 0.95))
    capsule(shot, lambda t: (air(t) + V((0.1, 0, 0.12)) if t < 8.6 else
                             (perch + V((0.1, 0, 0.12))).lerp(hand, ramp(t, 8.6, 9.2)) if t < 12.6 else V((0, 0, -9))))
    shot.camera((5.6, -5.5, 1.5), (6.6, 4.0, 1.1), lens=32)
    shot.cut(1.0, 5.6, (9.5, -1.0, 1.2), lambda t: air(t), lens=35)
    shot.cut(7.4, 10.4, (8.6, 2.2, 1.25), BENCH + V((0.4, 0.1, 1.0)), lens=55)
    shot.cut(10.4, 13.2, (8.4, 3.0, 1.2), perch + V((0, 0, 0.12)), lens=70)
    shot.cut(13.2, 16.4, (4.0, -3.0, 1.0), lambda t: air(t), lens=30)
    shot.cut(17.0, 22.1, (16.5, -1.5, 0.5), off(leave, 0, 0, 1.3), lens=30)


def shot_title(shot):
    title_card(shot, [("SECRET AGENT TURKEY 2", 0.4, 0.28, 0.0, 0.11, YELLOW),
                      ("FROM PIGEON", 1.3, 0.05, -0.1, 0.22, RED),
                      ("WITH LOVE", 2.1, -0.18, 0.15, 0.22, RED),
                      (f"a film by {f1.DIRECTOR}", 3.6, -0.4, 0.0, 0.06, PAPER)])


TABLE = V((0, 0, 0.9))              # the briefing table in the base
AGENT_SPOT = (-2.4, 4.6)


def base_scene(shot, screen_pop=None):
    """The underground base again, with the Agent and two colleagues."""
    f1.base_set()
    fs.add_lighting((0.01, 0.012, 0.02, 1), 1.0, (0.1, 0.25, -1), 1.2, (0.7, 0.8, 1.0))
    agent = fs.make_agent()
    for i, (pos, facing) in enumerate((((-5.4, -2.1), math.pi / 2), ((5.4, -2.1), math.pi / 2))):
        extra = fs.clone(agent)
        shot.actor(extra, agent_actor(pos, facing, "type", 999.0, (0, 0), seed=i))
    if screen_pop is not None:                                    # WANTED: a pigeon, on the big screen
        def poster(s):
            s.box((2.9, 7.74, 3.6), (2.6, 0.04, 2.9), PAPER)
        card = glow_set(poster, "ScreenPoster", (0.95, 0.9, 0.75, 1), 1.6)
        bird = fs.Set()
        grey = (0.35, 0.38, 0.45, 1)
        bird.ball((2.8, 7.7, 3.4), (0.75, 0.03, 0.5), grey)
        bird.ball((3.45, 7.7, 3.95), (0.3, 0.03, 0.3), grey)
        bird.stick((3.7, 7.7, 3.95), (3.95, 7.7, 3.9), 0.07, 0.01, INK, 6)
        bird.ball((3.5, 7.68, 4.0), (0.05, 0.02, 0.05), RED)
        shape = bird.build("ScreenPigeon")
        for obj in (card, shape):
            for frame, size in ((1, 0.0), (shot.frame(screen_pop) - 1, 0.0), (shot.frame(screen_pop), 1.0)):
                obj.scale = (1, size, size)
                obj.location = (0, 0, 3.6 * (1 - size))
                obj.keyframe_insert("scale", frame=max(frame, 1))
                obj.keyframe_insert("location", frame=max(frame, 1))
    return agent


def shot_briefing(shot):
    """Dog's first briefing. He is not told it involves pigeons until it is too late."""
    agent = base_scene(shot, screen_pop=9.0)
    dog = make_dog()
    out = Path([(0, 0, 0, 0.9), (26.6, 0, 0, 0.9), (27.4, 1.4, -1.6, 0.0), (30.5, 9, -4.5, 0.0)], facing=math.pi / 2)

    def dog_act(pose, t):
        k = pulse(t, 22.0, 24.0, 0.2)                              # the salute
        pose["Wing1_R"] = tuple(a + (b - a) * k for a, b in zip(pose["Wing1_R"], (0.3, 0.2, -1.0)))
        pose["fold"] = pose.get("fold", 0.0) * (1 - k)
        add_turn(pose, "Head", roll=0.35 * pulse(t, 15.5, 19.5, 0.3))                  # "...pigeons?"
        return pose

    shot.actor(dog, turkey_actor(out, extra=dog_act, startle=12.2, talk=[(13.0, 14.6), (24.2, 26.0)],
                                 worry=lambda t: -0.6 + 1.4 * pulse(t, 12.2, 21.0) ,
                                 look=lambda t: 0.5 * pulse(t, 2.0, 12.0), glance=lambda t: math.sin(2 * t)))
    pace = Path([(0, *AGENT_SPOT), (3.0, *AGENT_SPOT), (6.0, -0.8, 4.4), (8.0, 1.2, 5.2), (16.0, 1.2, 5.2),
                 (19.0, -1.6, 3.2), (30.5, -1.6, 3.2)], facing=-math.pi / 2)

    def agent_act(pose, t):
        point = pulse(t, 8.6, 12.0, 0.3)                           # gestures at the screen
        pose = blend(pose, dict(pose, UpperArm_L=(0.2, 0, -0.2), Head=(0, 0.5, 0)), point)
        talk = math.sin(3.1 * t) * (pulse(t, 3.0, 8.0) + pulse(t, 16.5, 22.0))
        add_turn(pose, "UpperArm_R", pitch=0.35 * max(0.0, talk))
        add_turn(pose, "ForeArm_R", yaw=0.9 * max(0.0, talk))
        add_turn(pose, "Head", yaw=-0.5 * pulse(t, 24.0, 30.0, 0.4), pitch=0.08 * math.sin(7 * t) * pulse(t, 27.5, 29.5))
        return blend(pose, dict(pose, UpperArm_L=(0, 0, -1.3), UpperArm_R=(pose.get("UpperArm_R", (0, 0, 0))[0], 0, 1.3)), 1 - point)

    shot.actor(agent, farmer_actor(pace, gait=lambda t: pace.distance(t) * 2.2, extra=agent_act,
                                   look=lambda t: yaw_to(pace.at(t), pace.heading(t), (0, 0)) * pulse(t, 16.0, 30.0)))
    shot.label("THE AGENT", pace.at, 1.2, 5.0, size=0.34, arrow=0.3, rise=2.6, character=True)
    shot.label("AGENT DOG\n(probationary)", TABLE, 5.2, 8.6, size=0.26, arrow=0.2, rise=1.25, character=True)
    shot.camera(lambda t: V((0.6, -10.0 + 1.2 * ramp(t, 0, 8), 3.2)), (0, 1.5, 2.2), lens=28)
    shot.cut(3.0, 5.2, (-1.2, 0.6, 1.7), off(pace, 0, 0, 1.6), lens=45)
    shot.cut(5.2, 8.6, (1.9, -1.9, 1.3), (0, 0, 1.55), lens=50)
    shot.cut(9.0, 12.2, (1.2, 0.5, 2.6), (2.9, 7.7, 3.6), lens=40)
    shot.cut(12.2, 16.0, (1.5, -1.5, 1.5), (0, 0, 1.6), lens=65)
    shot.cut(16.5, 22.0, (0.9, -0.2, 1.7), off(pace, 0, 0, 1.6), lens=45)
    shot.cut(22.0, 26.4, (1.8, -1.8, 1.35), (0, 0, 1.55), lens=50)
    shot.cut(27.2, 30.6, (-4.5, -1.0, 1.7), off(pace, 0, 0, 1.6), lens=50)


def shot_gadgets(shot):
    """The disguise: one tin of grey paint."""
    agent = base_scene(shot)
    kit = fs.Set()
    kit.stick((1.0, 0.35, 0.9), (1.0, 0.35, 1.25), 0.2, 0.2, METAL, 14)                 # paint tin
    kit.stick((1.0, 0.35, 1.25), (1.0, 0.35, 1.27), 0.185, 0.185, (0.45, 0.47, 0.52, 1), 14)
    kit.box((1.0, 0.14, 1.07), (0.26, 0.02, 0.16), PAPER)
    kit.box((0.7, -0.6, 0.94), (0.5, 0.36, 0.08), INK)                                  # tiny briefcase
    kit.stick((1.25, -0.2, 0.93), (1.45, -0.3, 0.93), 0.03, 0.03, YELLOW, 6)            # cooing whistle
    kit.stick((1.05, 0.7, 0.9), (1.25, 0.9, 1.4), 0.02, 0.02, PLANK, 5)                 # brush
    kit.build("Gadgets")
    fs.add_text("PIGEON\nGREY", (1.0, 0.125, 1.07), 0.05, fs.flat_material("Sign_Ink", INK))
    dunk = 9.0
    spot = V((0.1, 0.1, 0.9))
    plain, painted = make_dog(), make_dog(True)

    def before(pose, t):
        add_turn(pose, "Neck1", pitch=-0.5 * pulse(t, 3.0, 5.5, 0.3) - 0.9 * pulse(t, dunk - 1.4, dunk, 0.3))
        pose["at"] = spot if t < dunk else V((0, 0, -30))
        return pose

    def after(pose, t):
        k = pulse(t, dunk + 3.0, dunk + 6.0, 0.3)                  # "coo."
        add_turn(pose, "Neck1", pitch=0.3 * math.sin(11 * t) * k)
        pose["at"] = spot if t >= dunk else V((0, 0, -30))
        return pose

    shot.actor(plain, turkey_actor(heading=0.5, extra=before, look=lambda t: 0.6 * math.sin(1.2 * t),
                                   worry=lambda t: 0.3))
    shot.actor(painted, turkey_actor(heading=0.5, extra=after, talk=[(dunk + 3.2, dunk + 5.6)],
                                     worry=lambda t: -0.8, look=lambda t: -0.9 * pulse(t, dunk + 1.0, dunk + 3.0)))
    shot.poof(spot + V((0, 0, 0.5)), dunk - 0.15, count=16, size=0.7, reach=1.5, colour=(0.45, 0.47, 0.52, 1))
    stand = (-1.6, 1.4)

    def agent_act(pose, t):
        show = pulse(t, 1.0, 6.0, 0.4)
        pose = blend(pose, dict(pose, UpperArm_R=(0.9, 0, 1.1), ForeArm_R=(0, 0.6, 0)), show)
        palm = pulse(t, dunk + 0.8, dunk + 5.5, 0.3)               # hand over his face
        return blend(pose, dict(pose, UpperArm_L=(1.2, 0, -1.0), ForeArm_L=(0.4, -2.3, 0), Head=(-0.3, 0, 0)), palm)

    shot.actor(agent, farmer_actor(at=(stand[0], stand[1], 0), heading=-0.6, extra=lambda p, t: agent_act(
        blend(p, dict(p, UpperArm_L=(0, 0, -1.3), UpperArm_R=(0, 0, 1.3)), 1.0), t)))
    shot.camera((3.4, -4.6, 2.0), (0.3, 0.3, 1.3), lens=32)
    shot.cut(1.5, 4.5, (2.6, -1.2, 1.4), (1.0, 0.3, 1.1), lens=55)
    shot.cut(dunk - 1.6, dunk - 0.1, (2.4, -1.4, 1.7), spot + V((0.4, 0.1, 0.6)), lens=50)
    shot.cut(dunk + 1.0, dunk + 3.0, (0.6, -0.9, 1.75), (-1.6, 1.4, 1.65), lens=55)
    shot.cut(dunk + 3.0, dunk + 6.2, (2.2, -1.6, 1.4), spot + V((0, 0, 0.65)), lens=55)


def shot_arrival(shot):
    """The city. Dog arrives the only way he could afford: on the roof of a bus."""
    street_set("day")
    stop, hop, land = 6.0, 7.2, 8.0
    bus_x = lambda t: -46 + 44 * ramp(t, 0.0, stop) * (2 - ramp(t, 0.0, stop)) + 60 * max(0.0, t - 9.5) ** 2 / 8
    body = fs.Set()
    body.box((0, 0, 1.75), (8.5, 2.3, 2.7), (0.85, 0.15, 0.12, 1))
    body.box((0, -1.16, 2.2), (7.6, 0.03, 0.9), WINDOW_DAY)
    body.box((0, 1.16, 2.2), (7.6, 0.03, 0.9), WINDOW_DAY)
    body.box((4.26, 0, 2.2), (0.03, 2.0, 1.0), WINDOW_DAY)
    body.box((0, -1.17, 1.0), (8.5, 0.03, 0.25), PAPER)
    for dx in (-2.8, 2.8):
        for dy in (-1.1, 1.1):
            body.stick((dx, dy - 0.15, 0.5), (dx, dy + 0.15, 0.5), 0.5, 0.5, INK, 14)
    bus = body.build("Bus")
    shot.outlined.objects.link(bus)
    lane = 2.2
    for frame, t in shot.frames():
        bus.location = (bus_x(t), lane, 0.03 * abs(math.sin(12 * t)) * (t < stop - 0.5 or t > 9.6))
        bus.keyframe_insert("location", frame=frame)
    shot.smoke(lambda t: V((bus_x(t) - 4.3, lane - 0.8, 0.5)), puffs=5, life=1.0, rise=0.7, size=0.35,
               drift=(-1.5, 0, 0), colour=INK, gate=lambda t: t < stop - 0.8 or t > 9.5)
    kerb = V((1.0, 5.4, WALK))
    stroll = Path([(0, kerb.x, kerb.y, WALK), (17.6, kerb.x, kerb.y, WALK), (24.5, 12.5, 5.6, WALK)], facing=0.0)
    dog = make_dog(True)

    def ride(pose, t):
        if t < hop:
            pose["at"], pose["heading"] = V((bus_x(t) + 1.0, lane, 3.1 + 0.03 * math.sin(12 * t))), 0.0
            add_turn(pose, "Neck1", pitch=0.15 * math.sin(6 * t))
        elif t < land:
            u = (t - hop) / (land - hop)
            pose = blend(pose, tm.fly_pose((t * 3) % 1), 0.8)
            pose["at"] = V((bus_x(hop) + 1.0, lane, 3.1)).lerp(kerb, u) + V((0, 0, 1.2 * math.sin(math.pi * u)))
            pose["heading"] = 0.6
        return pose

    shot.actor(dog, turkey_actor(stroll, extra=ride, startle=15.0,
                                 look=lambda t: (0.9 * math.sin(1.1 * t) * pulse(t, 8.5, 14.5), 0.55 * pulse(t, 10.0, 14.0)),
                                 worry=lambda t: 0.5 * pulse(t, 8.5, 17.0), lids=lambda t: -0.4 * pulse(t, 10.0, 14.0)))
    honk = 15.0
    moving_car(shot, TAXI, lambda t: 50 - 13 * (t - honk + 3.4), -2.0, taxi=True, turn=math.pi, name="Taxi")
    moving_car(shot, (0.2, 0.3, 0.6, 1), lambda t: -70 + 11 * (t - 9), 2.0, name="BlueCar")
    for i, person in enumerate(make_citizens(4)):
        way = 1 if i % 2 == 0 else -1
        y = 6.6 - 0.8 * (i % 2)
        path, act = walker([(0, -way * (14 + 6 * i), y), (25, way * (16 - 5 * i), y)],
                           look=lambda t, i=i: 0.6 * math.sin(0.7 * t + i))
        shot.actor(person, act)
    shot.camera((1.5, -13.5, 3.2), (1.0, 4.5, 2.6), lens=28)
    shot.cut(0.0, 4.4, lambda t: V((bus_x(t) + 5.5, lane - 3.2, 3.8)), lambda t: V((bus_x(t) + 1.0, lane, 3.6)), lens=35)
    shot.cut(stop + 0.6, land + 0.6, (6.5, -1.5, 1.2), (1.2, 4.2, 2.0), lens=32)
    shot.cut(10.0, 14.2, (1.6, 3.6, 0.35), (1.0, 9.0, 13.0), lens=18)                   # the towers, from down here
    shot.cut(honk - 0.4, honk + 1.8, (3.6, 2.6, 0.9), kerb + V((0, 0, 0.7)), lens=50)
    shot.cut(18.0, 24.1, off(stroll, 4.5, -6.5, 2.6), off(stroll, 0, 0, 0.6), lens=35)


def shot_city_awe(shot):
    """A hot dog cart with an unfortunate sign."""
    cart = (4.0, 6.2)
    street_set("day", cart=cart)
    dog = make_dog(True)
    see, flee = 6.0, 10.5
    path = Path([(0, -9, 5.4, WALK), (see - 0.6, 2.6, 5.3, WALK), (flee, 2.6, 5.3, WALK), (flee + 2.2, 1.2, 5.3, WALK),
                 (flee + 2.4, 1.0, 5.3, WALK), (16.5, 22, 5.0, WALK)], facing=0.0)

    def back_away(pose, t):                                        # he backs off before he bolts
        if see < t < flee + 2.3:
            pose["heading"] = 0.25
        return pose

    shot.actor(dog, turkey_actor(path, startle=see, extra=back_away, tiptoe=False,
                                 look=lambda t: 0.9 * pulse(t, see - 1.2, flee + 2.0, 0.3),
                                 worry=lambda t: 0.2 + 0.8 * ramp(t, see, see + 0.2),
                                 lids=lambda t: -0.5 * pulse(t, see, flee + 2.2), talk=[(see + 0.1, see + 0.9)]))
    shot.dust(path)
    vendor = make_citizens(1)[0]

    def serve(pose, t):
        pose = blend(pose, dict(f1.F_STAND, Net=(0, 0, 0), UpperArm_R=(0.9, 0, 1.1), ForeArm_R=(0, 1.0, 0)), 1.0)
        add_turn(pose, "UpperArm_R", pitch=0.3 * math.sin(3 * t))
        return pose

    shot.actor(vendor, farmer_actor(at=(cart[0] + 0.2, cart[1] + 0.95, WALK), heading=-math.pi / 2, extra=serve,
                                    look=lambda t: yaw_to((cart[0], cart[1] + 1), -math.pi / 2, path.at(t)) * pulse(t, see + 0.8, 14.0)))
    shot.smoke((cart[0] - 0.5, cart[1], 1.3), puffs=5, life=2.0, rise=1.4, size=0.3, drift=(0.2, 0, 0), colour=STEAM)
    moving_car(shot, (0.6, 0.1, 0.1, 1), lambda t: -60 + 12 * t, 2.0, name="RedCar")
    moving_car(shot, TAXI, lambda t: 70 - 12 * (t - 3), -2.0, taxi=True, turn=math.pi, name="Taxi")
    shot.camera((2.0, -6.5, 1.9), (3.2, 5.6, 1.2), lens=30)
    shot.cut(0.0, 3.6, off(path, 3.6, -3.0, 0.8), off(path, 0, 0, 0.65), lens=35)
    shot.cut(see - 0.2, see + 1.6, (3.2, 3.0, 0.95), (cart[0], cart[1] - 0.5, 0.82), lens=60)       # the sign
    shot.cut(see + 1.6, see + 3.4, (4.4, 3.6, 0.95), off(path, 0, 0, 0.72), lens=65)                # his face
    shot.cut(see + 3.4, flee, (1.2, 3.2, 1.5), (cart[0] + 0.2, cart[1] + 0.9, 1.6), lens=50)        # the vendor
    shot.cut(flee + 2.2, 16.6, off(path, 5.0, -6.5, 2.6), off(path, 0, 0, 0.6), lens=35)


COO_SPOT = (2.45, 0.4, 0.52)        # Colonel Coo's place on the fountain rim
SEATS = [BENCH + V((-0.45, -0.05, 0)), BENCH + V((0.5, -0.05, 0))]


def park_cast(shot, stare=None, busy=None, skip=0, seats=True, papers=None):
    """The park regulars. Returns (flock, colonel, volkov, petrov)."""
    flock = make_pigeons(len(FLOCK_SPOTS) - skip)
    rng = random.Random(2)
    headings = [rng.uniform(-math.pi, math.pi) for _ in FLOCK_SPOTS]
    for i, bird in enumerate(flock):
        shot.actor(bird, pecking_bird(FLOCK_SPOTS[i], headings[i], 0.23 * i, stare=stare, busy=busy))
    volkov, petrov = make_spies()
    if seats:
        for spy, seat in ((volkov, SEATS[0]), (petrov, SEATS[1])):
            feed = (lambda pose, t: add_turn(pose, "UpperArm_R", pitch=0.5 * max(0, math.sin(2.2 * t))) or pose) \
                if spy is petrov else None
            shot.actor(spy, farmer_actor(at=seat, heading=-math.pi / 2, extra=seated(feed)))
        add_newspaper(shot, SEATS[0].x, SEATS[0].y, lowered=papers)
    return flock, headings, volkov, petrov


def shot_park_wide(shot):
    """The park: the flock, the bench, and the two men who never turn a page."""
    park_set("day")
    flock, headings, volkov, petrov = park_cast(shot)
    coo = make_colonel()
    shot.actor(coo, pecking_bird(COO_SPOT, -2.2, 0.5, busy=lambda t: 0.0, worry=lambda t: -1.0,
                                 look=None))
    dog = make_dog(True)
    hide = V((-17.2, 8.2, 0))
    shot.actor(dog, turkey_actor(at=hide, heading=-0.4, crouch=lambda t: 0.5 * (1 - pulse(t, 10.5, 13.5, 0.4)),
                                 look=lambda t: 0.5, worry=lambda t: 0.6, glance=lambda t: math.sin(3 * t)))
    for i in range(3):                                             # crumbs for the faithful
        shot.poof(SEATS[1] + V((0.3, -1.6 - 0.3 * i, 0.15)), 1.2 + 2.4 * i, count=5, size=0.12, reach=0.5,
                  colour=(0.8, 0.65, 0.4, 1), life=0.7)
    shot.label("VOLKOV", SEATS[0], 3.4, 7.6, size=0.3, arrow=0.3, rise=2.2, character=True)
    shot.label("PETROV", SEATS[1] + V((0.9, 0, 0)), 4.2, 7.6, size=0.3, arrow=0.3, rise=1.9, character=True)
    shot.label("COLONEL COO", V(COO_SPOT), 8.0, 10.6, size=0.16, arrow=0.12, rise=0.62, character=True)
    shot.camera(lambda t: V((0, -17 + 4 * ramp(t, 0, 3.4), 8.5 - 4.5 * ramp(t, 0, 3.4))), (1.5, 2, 1.0), lens=28)
    shot.cut(3.4, 7.6, (6.3, -1.6, 1.3), BENCH + V((0, 0, 1.25)), lens=40)
    shot.cut(8.0, 10.6, (4.6, -1.4, 0.75), V(COO_SPOT) + V((0, 0, 0.3)), lens=60)
    shot.cut(10.6, 14.1, (-14.2, 5.6, 0.9), hide + V((0, 0, 0.75)), lens=50)


def shot_undercover_1(shot):
    """Dog joins the flock. Twelve pigeons stop eating."""
    park_set("day")
    enter = Path([(0, -11, -1.0), (0.6, -11, -1.0), (4.6, -0.9, -3.6), (30, -0.9, -3.6)], facing=-0.2)
    stares = lambda t: pulse(t, 3.6, 10.6, 0.3)
    flock, headings, volkov, petrov = park_cast(shot, stare=(enter.at, stares), skip=1)
    dog = make_dog(True)

    def act(pose, t):
        bob = pulse(t, 7.6, 10.2, 0.2)                             # a deeply unconvincing head bob
        add_turn(pose, "Neck1", pitch=0.45 * math.sin(10 * t) * bob)
        hard = max(0.0, math.sin(2 * math.pi * 0.8 * t)) ** 2 * pulse(t, 12.0, 16.2, 0.3)
        add_turn(pose, "Neck1", pitch=-1.0 * hard)                 # pecking far too hard
        add_turn(pose, "Body", pitch=-0.5 * hard)
        return pose

    shot.actor(dog, turkey_actor(enter, tiptoe=True, extra=act, talk=[(7.8, 10.0)],
                                 worry=lambda t: 0.9 * pulse(t, 3.6, 11.0) - 0.4 * pulse(t, 12, 16),
                                 glance=lambda t: math.sin(4 * t) * stares(t),
                                 look=lambda t: 0.9 * math.sin(1.6 * t) * pulse(t, 4.6, 7.4) - 1.5 * pulse(t, 17.4, 22.0, 0.4)))
    stool = make_bird("pigeon", 0.26)
    stool.name = "Stool"
    sidle = Path([(0, -6.5, -7.5), (14.5, -6.5, -7.5), (17.2, -2.3, -4.6), (30, -2.3, -4.6)], facing=0.6)
    shot.actor(stool, pecking_bird((0, 0), 0.0, 0.7, path=sidle, busy=lambda t: 1 - ramp(t, 14.0, 15.0),
                                   stare=(enter.at, lambda t: ramp(t, 16.8, 17.6)), worry=lambda t: 0.8,
                                   look=None, tiptoe=True, talk=[(18.6, 20.6)]))
    shot.label("DEFINITELY\nA PIGEON", enter.at, 4.8, 7.4, size=0.24, arrow=0.2, rise=1.45, character=True)
    shot.label("STOOL", sidle.at, 17.6, 21.0, size=0.2, arrow=0.16, rise=0.72, character=True)
    shot.camera((0.5, -12.0, 2.6), (0.4, -2.8, 0.5), lens=32)
    shot.cut(0.6, 3.6, off(enter, 3.2, -2.6, 0.5), off(enter, 0, 0, 0.6), lens=35)
    shot.cut(3.6, 4.8, (-1.6, -7.2, 0.3), (1.2, -2.6, 0.3), lens=40)                    # twelve stares
    shot.cut(7.6, 10.2, (1.6, -5.6, 0.8), (-0.9, -3.6, 0.7), lens=55)
    shot.cut(12.0, 16.4, (2.6, -7.0, 0.5), (-0.4, -3.4, 0.45), lens=40)
    shot.cut(17.2, 22.1, (0.6, -6.6, 0.4), (-1.7, -4.2, 0.45), lens=50)


def shot_undercover_2(shot):
    """Crumbs. Dog goes for them like a turkey, and the flock goes over like skittles."""
    park_set("day")
    crumbs = V((3.4, -0.6, 0))
    throw, strike = 2.0, 6.4
    flock = make_pigeons(len(FLOCK_SPOTS) - 1)
    rng = random.Random(2)
    for i, bird in enumerate(flock):
        x, y = FLOCK_SPOTS[i]
        gather = (crumbs.x + 0.8 * math.cos(2.1 * i), crumbs.y + 0.8 * math.sin(2.1 * i))
        path = Path([(0, x, y), (throw + 0.3 + 0.08 * i, x, y), (throw + 1.8 + 0.1 * i, *gather), (30, *gather)],
                    facing=rng.uniform(-3, 3))
        air, turn = circling(crumbs, 2.2 + 0.25 * i, 0.0, 2.4, 2.1 * i,
                             rise=lambda t, i=i: 2.6 * math.sin(math.pi * min(max((t - strike) / (2.6 + 0.1 * i), 0), 1)))
        land_at = strike + 2.6 + 0.1 * i
        rest = (crumbs.x + (2.4 + 0.25 * i) * math.cos(2.1 * i + 2.4 * land_at),
                crumbs.y + (2.4 + 0.25 * i) * math.sin(2.1 * i + 2.4 * land_at))
        ground = pecking_bird((0, 0), 0.0, 0.2 * i, path=path)
        after = pecking_bird(rest, 2.1 * i, 0.2 * i, busy=lambda t: 0.0,
                             stare=(lambda t: V((crumbs.x - 0.4, crumbs.y, 0)), lambda t: 1.0), worry=lambda t: -0.9)
        shot.actor(bird, then(then(ground, flyer(air, turn, seed=0.1 * i), strike - 0.1, 0.2), after, land_at - 0.2, 0.3))
    volkov, petrov = make_spies()
    shot.actor(volkov, farmer_actor(at=SEATS[0], heading=-math.pi / 2, extra=seated()))
    add_newspaper(shot, SEATS[0].x, SEATS[0].y)
    toss = lambda pose, t: add_turn(pose, "UpperArm_R", pitch=1.0 * pulse(t, throw - 0.5, throw + 0.3, 0.2)) or pose
    shot.actor(petrov, farmer_actor(at=SEATS[1], heading=-math.pi / 2, extra=seated(toss)))
    shot.poof(crumbs + V((0, 0, 0.1)), throw + 0.4, count=8, size=0.14, reach=0.7, colour=(0.8, 0.65, 0.4, 1), life=0.8)
    dog = make_dog(True)
    charge = Path([(0, -0.9, -3.6), (throw + 1.2, -0.9, -3.6), (strike, crumbs.x - 0.5, crumbs.y), (30, crumbs.x - 0.5, crumbs.y)],
                  facing=0.4)

    def gobble(pose, t):
        eat = max(0.0, math.sin(2 * math.pi * 1.6 * t)) ** 2 * pulse(t, strike + 0.2, strike + 2.6, 0.2)
        add_turn(pose, "Neck1", pitch=-0.9 * eat)
        return pose

    shot.actor(dog, turkey_actor(charge, extra=gobble,
                                 worry=lambda t: -0.5 * pulse(t, throw, strike + 2.6) + 0.9 * ramp(t, strike + 3.0, strike + 3.6),
                                 look=lambda t: 1.3 * math.sin(1.4 * t) * ramp(t, strike + 3.2, strike + 4.2) * (1 - ramp(t, 13.0, 14.0)),
                                 glance=lambda t: math.sin(3 * t), lids=lambda t: -0.4 * ramp(t, strike + 3.0, strike + 3.6)))
    shot.dust(charge)
    shot.poof(crumbs + V((0, 0, 0.3)), strike, count=12, size=0.4, reach=1.6, colour=(0.75, 0.78, 0.85, 1))
    coo = make_colonel()
    march = Path([(0, COO_SPOT[0], COO_SPOT[1], COO_SPOT[2]), (11.0, COO_SPOT[0], COO_SPOT[1], COO_SPOT[2]),
                  (11.6, 2.9, -0.2, 0), (13.6, crumbs.x + 0.9, crumbs.y - 0.2, 0), (16.5, crumbs.x + 0.9, crumbs.y - 0.2, 0),
                  (19.0, crumbs.x - 0.6, crumbs.y - 1.3, 0), (21.0, crumbs.x - 1.7, crumbs.y - 0.1, 0), (30, crumbs.x - 1.7, crumbs.y - 0.1, 0)],
                 facing=-2.2)
    shot.actor(coo, pecking_bird((0, 0), 0.0, 0.5, path=march, busy=lambda t: 0.0, worry=lambda t: -1.0,
                                 stare=(charge.at, lambda t: ramp(t, strike, strike + 0.4)), look=None))
    shot.camera((3.2, -9.5, 2.4), (3.0, -0.4, 0.5), lens=30)
    shot.cut(throw - 0.6, throw + 1.0, (8.6, 1.2, 1.3), SEATS[1] + V((0, 0, 1.2)), lens=50)
    shot.cut(throw + 1.2, strike - 0.2, off(charge, 3.5, -1.6, 0.4), off(charge, 0, 0, 0.6), lens=30)
    shot.cut(strike + 3.0, strike + 4.6, (5.2, -2.6, 0.7), crumbs + V((-0.5, 0, 0.7)), lens=60)
    shot.cut(11.0, 13.6, off(march, 2.0, -2.2, 0.35), off(march, 0, 0, 0.3), lens=45)
    shot.cut(13.6, 16.5, (5.6, -3.6, 0.5), crumbs + V((0.2, -0.1, 0.5)), lens=45)       # eye to... chest
    shot.cut(16.5, 22.1, (3.2, -6.5, 1.8), crumbs + V((-0.4, -0.3, 0.4)), lens=35)


def shot_spies_bench(shot):
    """On the bench: a delivery, a telling-off, and a turkey who thinks he is hidden."""
    park_set("day")
    flock, headings, _, _ = (make_pigeons(6), None, None, None)
    for i, bird in enumerate(flock[1:]):
        shot.actor(bird, pecking_bird((SEATS[1].x - 0.6 + 0.8 * i, SEATS[1].y - 1.7 - 0.25 * (i % 2)), 1.5 + i, 0.2 * i))
    volkov, petrov = make_spies()
    drop, take, pet, slap, rise_up, duck = 4.0, 6.0, 10.5, 12.6, 14.0, 18.2

    def v_act(pose, t):
        grab = pulse(t, take, take + 2.4, 0.3)
        pose = blend(pose, dict(pose, UpperArm_L=(1.2, -0.5, -1.0), ForeArm_L=(0, -0.8, 0)), grab)
        hit = pulse(t, slap, slap + 0.5, 0.12)
        pose = blend(pose, dict(pose, UpperArm_L=(0.9, -1.0, -1.0), ForeArm_L=(0, -0.3, 0)), hit)
        add_turn(pose, "Head", pitch=-0.3 * pulse(t, take + 1.0, take + 3.6, 0.3))
        return pose

    def p_act(pose, t):
        stroke = pulse(t, pet, slap + 0.1, 0.3)
        pose = blend(pose, dict(pose, UpperArm_R=(1.2, 0.5, 1.0), ForeArm_R=(0, 0.7 + 0.3 * math.sin(7 * t), 0)), stroke)
        add_turn(pose, "Head", roll=0.25 * stroke)
        flinch = pulse(t, slap, slap + 1.6, 0.1)
        return blend(pose, dict(pose, UpperArm_R=(0.4, 0, 1.3), Spine=(0.15, 0, 0)), flinch)

    shot.actor(volkov, farmer_actor(at=SEATS[0], heading=-math.pi / 2, extra=seated(v_act),
                                    look=lambda t: -0.7 * pulse(t, 1.0, 3.4) - 0.9 * pulse(t, slap - 0.2, slap + 2.5)
                                    + 2.0 * pulse(t, duck - 0.1, duck + 2.4, 0.15)))
    shot.actor(petrov, farmer_actor(at=SEATS[1], heading=-math.pi / 2, extra=seated(p_act),
                                    look=lambda t: 0.7 * pulse(t, 1.0, 3.4) + 0.5 * pulse(t, pet, slap)))
    add_newspaper(shot, SEATS[0].x, SEATS[0].y, lowered=lambda t: ramp(t, 3.0, 3.8))
    perch = (SEATS[0] + SEATS[1]) / 2 + V((0, 0.05, 0.5))
    air = lambda t: V((-10, -6, 7)).lerp(perch, ramp(t, 1.0, drop)) + V((0, 0, 2.0 * math.sin(math.pi * ramp(t, 1.0, drop))))
    sitter = pecking_bird(tuple(perch), -math.pi / 2, 0.1, busy=lambda t: 0.0,
                          look=lambda t: 1.0 * pulse(t, pet, slap), lids=lambda t: 0.8 * pulse(t, pet + 0.4, slap))
    shot.actor(flock[0], then(flyer(air, 0.4), sitter, drop - 0.3))
    hand = SEATS[0] + V((0.3, -0.45, 1.0))
    capsule(shot, lambda t: air(t) + V((0.06, 0, 0.1)) if t < take else
            (perch + V((0.06, 0, 0.1))).lerp(hand, ramp(t, take, take + 0.6)) if t < take + 3.6 else V((0, 0, -9)))
    dog = make_dog(True)
    behind = BENCH + V((0.05, 1.1, 0))
    shot.actor(dog, turkey_actor(at=behind, heading=-math.pi / 2,
                                 crouch=lambda t: 1 - pulse(t, rise_up, duck, 0.5),
                                 extra=lambda pose, t: pose.update(lift=pose["lift"] + 0.55 * pulse(t, rise_up, duck, 0.5)) or pose,
                                 worry=lambda t: 0.6, glance=lambda t: math.sin(5 * t),
                                 look=lambda t: 0.8 * math.sin(2.6 * t)))
    shot.camera((6.6, -2.4, 1.5), BENCH + V((0, 0, 1.15)), lens=35)
    shot.cut(1.0, drop, (9.5, 0.5, 1.2), lambda t: air(t), lens=35)
    shot.cut(take - 0.4, take + 3.4, (5.2, 1.2, 1.4), SEATS[0] + V((0.3, -0.2, 1.05)), lens=40)
    shot.cut(pet, slap + 1.8, (8.0, 1.2, 1.35), SEATS[1] + V((-0.35, -0.1, 1.15)), lens=40)
    shot.cut(rise_up + 0.3, duck + 0.2, (6.4, 0.2, 1.3), BENCH + V((0, 0.6, 1.3)), lens=45)
    shot.cut(duck + 0.2, 22.1, (4.0, 1.5, 1.4), SEATS[0] + V((0, 0, 1.55)), lens=55)


def shot_rain(shot):
    """It rains. The paint runs. Colonel Coo takes a closer look."""
    park_set("grey")
    start, wash, march_in, verdict, alarm_at, lift_off = 1.5, 6.0, 8.5, 12.5, 15.6, 16.4
    add_rain(shot, start)
    spot = V((-0.9, -3.6, 0))
    stares = lambda t: ramp(t, wash + 0.4, wash + 1.2)
    flock = make_pigeons(len(FLOCK_SPOTS) - 1)
    rng = random.Random(2)
    for i, bird in enumerate(flock):
        heading = rng.uniform(-math.pi, math.pi)
        air, turn = circling(spot, 3.0 + 0.3 * i, 1.2, 2.6, 0.9 * i, rise=lambda t, i=i: 0.8 * (t - lift_off) + 0.3 * i)
        ground = pecking_bird(FLOCK_SPOTS[i], heading, 0.23 * i, stare=(lambda t: spot, stares), worry=lambda t: -0.8 * stares(t))
        shot.actor(bird, then(ground, flyer(air, turn, seed=0.1 * i), lift_off + 0.06 * i))
    painted, plain = make_dog(True), make_dog()
    nervous = dict(worry=lambda t: 0.3 + 0.7 * ramp(t, start, wash), glance=lambda t: math.sin(4 * t),
                   look=lambda t: (0.9 * math.sin(1.3 * t) * (1 - ramp(t, march_in, march_in + 1)) + 0.9 * ramp(t, march_in + 1.5, 13),
                                   0.25 * pulse(t, start, start + 2.5) - 0.35 * ramp(t, march_in + 1.5, 13)))
    shot.actor(painted, turkey_actor(heading=0.2, extra=lambda p, t: p.update(at=spot if t < wash else V((0, 0, -30))) or p, **nervous))
    shot.actor(plain, turkey_actor(heading=0.2, startle=alarm_at, talk=[(13.6, 14.6)],
                                   extra=lambda p, t: p.update(at=spot if t >= wash else V((0, 0, -30))) or p, **nervous))
    grey = (0.33, 0.35, 0.40, 1)
    shot.poof(spot + V((0, 0, 0.5)), wash - 0.2, count=14, size=0.5, reach=1.3, colour=grey)
    puddle = fs.Set()
    puddle.stick((0, 0, 0.045), (0, 0, 0.055), 1.0, 1.0, grey, 24)
    pool = puddle.build("PaintPuddle")
    for frame, t in shot.frames():
        size = 1.5 * ramp(t, wash - 2.0, wash + 3.0)
        pool.location, pool.scale = spot, (size, size * 0.8, 1)
        pool.keyframe_insert("scale", frame=frame)
    coo = make_colonel()
    march = Path([(0, COO_SPOT[0], COO_SPOT[1], COO_SPOT[2]), (march_in, COO_SPOT[0], COO_SPOT[1], COO_SPOT[2]),
                  (march_in + 0.6, 2.6, -0.4, 0), (march_in + 3.0, 0.2, -3.5, 0), (30, 0.2, -3.5, 0)], facing=-2.2)

    def order(pose, t):
        k = pulse(t, alarm_at, alarm_at + 1.4, 0.15)               # wings up: "SEIZE HIM"
        for side, s in SIDES:
            pose[f"Wing1_{s}"] = tuple(a + (b - a) * k for a, b in zip(pose[f"Wing1_{s}"], (0.2, 0.0, 0.9 * side)))
        pose["fold"] = pose.get("fold", 0.0) * (1 - k)
        return pose

    shot.actor(coo, pecking_bird((0, 0), 0.0, 0.5, path=march, busy=lambda t: 0.0, worry=lambda t: -1.0,
                                 stare=(lambda t: spot, lambda t: 1.0), extra=order, look=None,
                                 talk=[(verdict, verdict + 2.6), (alarm_at, alarm_at + 1.2)]))
    volkov, petrov = make_spies()
    up = 17.4
    for spy, seat in ((volkov, SEATS[0]), (petrov, SEATS[1])):
        def act(pose, t, spy=spy):
            pose = blend(seated()(dict(pose), t), pose, ramp(t, up, up + 0.6))
            if spy is volkov:
                pose = blend(pose, dict(pose, UpperArm_R=(1.4, 0.2, 1.0), ForeArm_R=(0, 0.1, 0)), ramp(t, up + 0.6, up + 1.1))
            return pose
        shot.actor(spy, farmer_actor(at=seat, heading=-math.pi / 2, extra=act,
                                     look=lambda t, seat=seat: yaw_to(seat, -math.pi / 2, spot) * ramp(t, alarm_at, alarm_at + 0.6)))
    add_newspaper(shot, SEATS[0].x, SEATS[0].y, lowered=lambda t: ramp(t, alarm_at, alarm_at + 0.5))
    shot.camera((0.5, -12.0, 2.6), (0.6, -2.4, 0.8), lens=30)
    shot.cut(start, start + 2.6, (-2.8, -5.6, 0.5), spot + V((0, 0, 0.9)), lens=45)       # the first drops
    shot.cut(wash - 1.4, wash + 1.6, (1.4, -6.0, 0.7), spot + V((0, 0, 0.5)), lens=45)    # the paint goes
    shot.cut(wash + 1.6, march_in, (-3.6, -7.6, 0.3), (0.8, -2.8, 0.3), lens=38)          # the flock stares
    shot.cut(march_in + 0.6, verdict, off(march, 1.6, -2.4, 0.3), off(march, -0.3, 0, 0.3), lens=45)
    shot.cut(verdict, verdict + 3.0, (1.6, -5.4, 0.25), spot + V((0.2, 0, 0.75)), lens=40)   # looking up at him
    shot.cut(alarm_at - 0.2, lift_off + 0.6, (2.2, -5.0, 0.4), (0.2, -3.5, 0.35), lens=55)
    shot.cut(up, 22.1, (4.5, -2.5, 1.4), BENCH + V((0, 0, 1.4)), lens=40)


def shot_flock_attack(shot):
    """The whole park comes after him."""
    park_set("grey")
    add_rain(shot, 0.0)
    run = Path([(0, -0.9, -3.6), (0.5, -0.9, -3.6), (2.6, 6.0, -5.5), (12.5, 44, -6.5)], facing=0.0)
    dog = make_dog()
    shot.actor(dog, turkey_actor(run, worry=lambda t: 1.0, glance=lambda t: -1.0, lids=lambda t: -0.4))
    shot.dust(run)
    swarm(shot, make_pigeons(11), run.at, spread=2.6, height=2.0, lag=0.5)
    coo = make_colonel()
    lead = lambda t: run.at(max(t - 0.9, 0)) + V((0, 0, 2.6 + 0.3 * math.sin(3 * t)))
    shot.actor(coo, flyer(lead, 0.0, rate=3.0))
    volkov, petrov = make_spies()
    for i, spy in enumerate((volkov, petrov)):
        path = Path([(0, SEATS[i].x, SEATS[i].y), (0.6 + 0.4 * i, SEATS[i].x, SEATS[i].y - 1.5), (4.2 + 0.9 * i, 6.0, -5.2 - 0.6 * i),
                     (12.5, 36 - 8 * i, -6.2 - 0.6 * i)], facing=-math.pi / 2)
        shot.actor(spy, farmer_actor(path))
        shot.dust(path)
    shot.camera(off(run, 6.5, -4.0, 1.4), off(run, -1.5, 0.8, 1.2), lens=28)
    shot.cut(0.0, 2.2, (3.0, -11.0, 3.0), (1.5, -3.0, 1.5), lens=30)
    shot.cut(5.0, 7.6, off(run, -1.0, -6.0, 5.5), off(run, -2.5, 0.5, 1.0), lens=30)
    shot.cut(9.6, 12.1, (40, -9.5, 1.0), off(run, 0, 0, 1.0), lens=35)


# ------------------------------------------------------------- the chase --
DROP = -18.0                        # street level, seen from the rooftops
ROOFS = [(-24, 10.0), (12.6, 26.0), (28.8, 52.0)]     # three roofs and the gaps between


def roof_set(mood="dusk", laundry=False):
    """Rooftops at dusk: tanks, vents and aerials, with a long way down in between."""
    city = City(True, 11)
    s = city.sets
    s.box((20, 0, DROP - 0.05), (400, 400, 0.1), ASPHALT)
    for i, (x0, x1) in enumerate(ROOFS):
        colour = BRICKS[(i * 2) % len(BRICKS)]
        s.box(((x0 + x1) / 2, 2, DROP / 2), (x1 - x0, 14, -DROP), colour)
        s.box(((x0 + x1) / 2, 8.8, 0.3), (x1 - x0, 0.4, 0.6), tuple(c * 0.7 for c in colour[:3]) + (1,))
        s.box(((x0 + x1) / 2, 2, 0.01), (x1 - x0 - 0.2, 13.8, 0.02), (0.22, 0.22, 0.24, 1))
    for x, y in ((-14, 6.5), (36, 6.8)):                                                 # water tanks
        for dx, dy in ((-0.9, -0.9), (0.9, -0.9), (-0.9, 0.9), (0.9, 0.9)):
            s.stick((x + dx, y + dy, 0), (x + dx, y + dy, 2.0), 0.07, 0.07, METAL_DARK, 5)
        s.stick((x, y, 2.0), (x, y, 4.4), 1.4, 1.4, PLANK, 14)
        s.stick((x, y, 4.4), (x, y, 5.1), 1.5, 0.1, RUST, 14)
    for x, y in ((-5, 6), (3, 7), (17, 6.5), (22, 7.2), (44, 6.5)):                      # vents and units
        s.box((x, y, 0.5), (1.4, 1.0, 1.0), METAL)
        s.stick((x, y, 1.0), (x, y, 1.5), 0.3, 0.3, METAL_DARK, 10)
    for x in (-19, 15, 47):                                                              # aerials
        s.stick((x, 7.5, 0), (x, 7.5, 4.5), 0.04, 0.02, INK, 5)
        for z in (3.2, 3.8, 4.3):
            s.stick((x - 0.6, 7.5, z), (x + 0.6, 7.5, z), 0.015, 0.015, INK, 4)
    s.box((8, 6.8, 0.6), (2.2, 1.6, 1.2), PLANK)                                         # pigeon loft
    s.box((8, 6.8, 1.35), (2.5, 1.9, 0.5), RUST, taper=(1.0, 0.05))
    if laundry:                                                                          # the building across the alley
        s.box((80, 2, (DROP - 4) / 2), (22, 14, -DROP - 4), BRICKS[4])
        for z in (-7.5, -11.5):
            s.box((68.2, 2, z), (1.8, 3.0, 0.12), METAL_DARK)                            # fire escape
            for dy in (-1.5, 1.5):
                s.stick((67.4, 2 + dy, z), (67.4, 2 + dy, z + 1.0), 0.03, 0.03, METAL_DARK, 4)
        s.box((69.02, 2, -6.4), (0.06, 1.3, 1.8), WINDOW_DARK)                           # the open window
        s.box((60, 2, DROP + 0.8), (3.2, 1.8, 1.6), (0.12, 0.3, 0.2, 1))                 # the dumpster
        s.stick((50.5, 2, 0), (50.5, 2, 2.4), 0.06, 0.06, METAL, 6)                      # line pole
    city.skyline(26, -80, 130, base=DROP)
    city.skyline(-70, -80, 130, base=DROP)
    city.build("RoofSet")
    city_light(mood)
    add_lamp((20, -8, 8), 20000, (1.0, 0.75, 0.5))
    return city


def hop(points, t0, a, b, seconds, height=1.3, y=2.0, z0=0.0, z1=None):
    """Add a jump from x=a to x=b to a list of path points; returns the landing time."""
    z1 = z0 if z1 is None else z1
    points += [(t0, a, y, z0), (t0 + seconds / 2, (a + b) / 2, y, max(z0, z1) + height), (t0 + seconds, b, y, z1)]
    return t0 + seconds


def shot_chase_rooftops(shot):
    """Across the rooftops. Dog can jump the gaps. One of the spies has doubts."""
    roof_set()
    points = [(0, -22, 2, 0)]
    t = hop(points, 4.2, 9.4, 13.2, 0.8)
    t = hop(points, t + 2.2, 25.4, 29.4, 0.8)
    points += [(18.5, 62, 2, 0)]
    run = Path(points)
    dog = make_dog()
    shot.actor(dog, turkey_actor(run, worry=lambda t: 0.9, glance=lambda t: -1.0,
                                 extra=lambda p, t: blend(p, tm.fly_pose((t * 3) % 1), 0.8 * min(1.0, run.at(t).z / 0.5))))
    shot.dust(run)
    swarm(shot, make_pigeons(9), run.at, spread=2.4, height=2.4, lag=0.6)
    volkov, petrov = make_spies()
    shot.actor(volkov, farmer_actor(run.after(1.5)))
    shot.dust(run.after(1.5))
    edge, go = 7.4, 11.2                                           # Petrov thinks about it
    pts = [(0, -27, 2.6, 0), (edge, 9.2, 2.6, 0), (edge + 2.2, 9.2, 2.6, 0), (go - 0.8, 4.5, 2.6, 0)]
    landed = hop(pts, go, 9.4, 12.4, 0.8, height=0.9, y=2.6, z1=-1.0)
    pts += [(landed + 2.0, 12.4, 2.6, -1.0), (landed + 3.0, 13.6, 2.6, 0), (18.5, 26, 2.6, 0)]
    doubts = Path(pts)

    def teeter(pose, t):
        w = math.sin(10 * t) * pulse(t, edge, edge + 2.2, 0.2)
        pose = blend(pose, dict(pose, UpperArm_L=(0, 0, -0.3 + 0.6 * w), UpperArm_R=(0, 0, 0.3 + 0.6 * w),
                                Hips=(-0.2 - 0.15 * w, 0, 0)), pulse(t, edge, edge + 2.2, 0.2))
        hang = pulse(t, landed, landed + 2.2, 0.15)                # didn't quite make it
        return blend(pose, dict(pose, UpperArm_L=(2.8, 0, -1.3), UpperArm_R=(2.8, 0, 1.3), Thigh_L=(0.3, 0, 0),
                                Thigh_R=(-0.2, 0, 0)), hang)

    shot.actor(petrov, farmer_actor(doubts, extra=teeter))
    shot.poof((12.6, 2.6, 0.1), landed, count=7, size=0.4, reach=1.0)
    shot.camera(off(run, 4.5, -9.5, 2.6), off(run, 0.5, 0, 0.9), lens=30)
    shot.cut(3.6, 5.4, (11.3, 1.2, -3.2), off(run, 0, 0, 0.6), lens=22)                 # from down in the gap
    shot.cut(edge, edge + 2.3, (11.8, 0.2, 1.4), off(doubts, 0, 0, 1.3), lens=45)
    shot.cut(8.0, 8.9, (27.2, 0.6, -2.5), off(run, 0, 0, 0.6), lens=22)
    shot.cut(go - 0.2, landed + 2.4, (14.5, -2.5, 0.9), (12.2, 2.6, -0.2), lens=35)
    shot.cut(landed + 2.4, 18.6, (58, -6, 4.5), off(run, -4, 0, 1.0), lens=28)


def shot_chase_clothesline(shot):
    """Down a washing line. It holds a turkey. It does not hold a spy."""
    roof_set(laundry=True)
    top, bottom = V((50.5, 2, 2.3)), V((68.2, 2, -6.3))
    on, off_line, snap = 2.0, 6.4, 8.6
    wire = fs.Set()
    wire.stick((0, 0, 0), top - bottom, 0.02, 0.02, PAPER, 5)
    line = wire.build("WashingLine")
    for frame, t in shot.frames():
        line.location = bottom
        line.rotation_euler = (0, 1.1 * ramp(t, snap, snap + 0.5), 0)
        line.keyframe_insert("rotation_euler", frame=frame)
    slide = lambda t: top.lerp(bottom, ramp(t, on, off_line) ** 1.4)
    approach = Path([(0, 40, 2, 0), (on - 0.4, 49.6, 2, 0)])
    inside = Path([(off_line, 68.3, 2, -7.44), (off_line + 1.6, 68.3, 2, -7.44), (off_line + 2.6, 70.5, 2, -7.3), (16.5, 75, 2, -7.3)])
    dog = make_dog()

    def ride(pose, t):
        if on - 0.4 <= t < off_line:
            pose = blend(pose, tm.fly_pose(0.25), ramp(t, on - 0.4, on))
            add_turn(pose, "Thigh_L", pitch=0.4 * math.sin(9 * t))
            pose["at"] = approach.at(on - 0.4).lerp(slide(t) - V((0, 0, 1.05)), ramp(t, on - 0.4, on))
            pose["heading"] = 0.0
        elif t >= off_line:
            pose["at"], pose["heading"] = inside.at(t), inside.heading(t)
            add_turn(pose, "Body", roll=0.15 * math.sin(30 * t) * pulse(t, off_line + 0.2, off_line + 1.4, 0.2))   # shakes it off
        return pose

    shot.actor(dog, turkey_actor(approach, extra=ride, worry=lambda t: 0.9 * pulse(t, on, off_line) ,
                                 lids=lambda t: -0.5 * pulse(t, on, off_line)))
    colours = [(0.9, 0.9, 0.95, 1), (0.2, 0.4, 0.8, 1), (0.9, 0.8, 0.2, 1), (0.8, 0.2, 0.2, 1), (0.95, 0.55, 0.7, 1)]
    for i, colour in enumerate(colours):                           # the washing
        k = 0.18 + 0.17 * i
        hang = top.lerp(bottom, k)
        item = fs.Set()
        item.box((0, 0, -0.45), (0.7, 0.04, 0.8), colour)
        if i % 2 == 0:
            item.box((0, 0, -0.2), (1.3, 0.04, 0.3), colour)       # sleeves
        cloth = item.build(f"Washing{i}")
        hit = on + (off_line - on) * k ** (1 / 1.4)
        for frame, t in shot.frames():
            fall = max(0.0, t - hit)
            if i == len(colours) - 1 and t >= hit:                 # the pink one comes along
                cloth.location = (slide(t) if t < off_line else inside.at(t) + V((0, 0, 1.75))) + V((0.5, 0, -0.1 if t < off_line else 0))
                cloth.rotation_euler = (0.9, 0, 0.2)
            else:
                cloth.location = hang + V((1.5 * fall, 0.6 * fall * (i % 2 * 2 - 1), -9 * fall * fall))
                cloth.rotation_euler = (3 * fall, 2 * fall, 0)
            cloth.keyframe_insert("location", frame=frame)
            cloth.keyframe_insert("rotation_euler", frame=frame)
    volkov, petrov = make_spies()
    grab = snap - 0.8
    v_run = Path([(0, 30, 2, 0), (grab - 0.3, 49.8, 2, 0), (grab, 50.3, 2, 0)])

    def plunge(pose, t):
        if t >= grab:
            pose = blend(pose, dict(pose, UpperArm_L=(2.9, 0, -1.3), UpperArm_R=(2.9, 0, 1.3)), 1.0)
            fall = max(0.0, t - snap)
            start = top.lerp(bottom, 0.12 * ramp(t, grab, snap)) - V((0, 0, 1.7))
            pose["at"] = V((start.x + 5.5 * min(fall, 1.75), 2, max(start.z - 7.5 * fall * fall, DROP + 1.2)))
            pose["heading"] = 0.0
        return pose

    shot.actor(volkov, farmer_actor(v_run, extra=plunge))
    shot.poof((60, 2, DROP + 1.8), snap + 1.5, count=12, size=0.8, reach=2.4)
    p_run = Path([(0, 26, 2.8, 0), (snap + 1.2, 48.8, 2.8, 0), (snap + 4.6, 48.8, 2.8, 0), (16.5, 40, 6, 0)])
    shrug = lambda pose, t: blend(pose, dict(pose, UpperArm_L=(0, 0, -0.7), UpperArm_R=(0, 0, 0.7), ForeArm_L=(0, -1.0, 0),
                                              ForeArm_R=(0, 1.0, 0)), pulse(t, snap + 2.6, snap + 4.4, 0.3))
    shot.actor(petrov, farmer_actor(p_run, extra=shrug, look=lambda t: 0.3 * pulse(t, snap + 1.2, snap + 4.6)))
    swarm(shot, make_pigeons(7), lambda t: slide(t) if t < off_line else inside.at(t), spread=2.0, height=3.0, lag=0.8)
    shot.camera((57, -15, 0.5), lambda t: (slide(t) if t < off_line else inside.at(t)) + V((-2, 0, -0.5)), lens=28)
    shot.cut(0.0, on, (53.5, -1.5, 1.0), off(approach, 0, 0, 0.7), lens=30)
    shot.cut(on + 1.4, on + 3.2, lambda t: slide(t) + V((3.2, -1.8, -0.6)), lambda t: slide(t) + V((0, 0, -0.5)), lens=35)
    shot.cut(off_line, grab, (65.5, -1.0, -6.4), off(inside, 0, 0, 0.9), lens=40)
    shot.cut(grab, snap + 0.5, (54.5, -3.5, 2.2), (51, 2, 1.6), lens=35)
    shot.cut(snap + 0.5, snap + 2.6, (60, -7, DROP + 5.5), (60, 2, DROP + 1.5), lens=35)
    shot.cut(snap + 2.6, snap + 4.6, (51.5, -1.5, 1.5), off(p_run, 0, 0, 1.3), lens=45)


def shot_chase_street(shot):
    """Rush hour. Dog crosses anyhow and takes a taxi. The spies wait for the green man."""
    street_set("dusk", traffic_light=True)
    cross, board, green = 4.0, 6.6, 13.2
    taxi_x = lambda t: 34 - 30 * ramp(t, 2.0, board - 0.6) * (2 - ramp(t, 2.0, board - 0.6)) - 9.0 * max(0.0, t - board - 0.6) ** 2 / 2
    moving_car(shot, TAXI, taxi_x, -2.0, taxi=True, turn=math.pi, name="Taxi")
    brake = lambda start, stop_x: (lambda t: stop_x - 30 + 30 * ramp(t, start, cross + 0.4) * (2 - ramp(t, start, cross + 0.4)) + 7 * max(0.0, t - green) ** 2 / 2)
    moving_car(shot, (0.15, 0.3, 0.6, 1), brake(1.0, 0.2), 2.0, name="BlueCar")
    moving_car(shot, (0.7, 0.7, 0.72, 1), brake(1.8, -6.0), 2.0, name="SilverCar")
    for x in (0.2 + 2.6, -6.0 + 2.6):
        shot.poof((x, 2.0, 0.3), cross + 0.1, count=6, size=0.4, reach=1.0, colour=SMOKE)
    dash = Path([(0, -22, 5.4, WALK), (cross - 1.0, 3.2, 5.2, WALK), (cross, 3.6, 3.6, 0), (board - 0.6, 3.8, -0.8, 0)])
    dog = make_dog()

    def aboard(pose, t):
        if t >= board - 0.6:
            u = min((t - board + 0.6) / 0.6, 1.0)
            roof = V((taxi_x(t) + 0.2, -2.0, 1.52))
            pose = blend(pose, tm.fly_pose((t * 3) % 1), 0.8 * (1 - u) + 0.0)
            pose["at"] = dash.at(board - 0.6).lerp(roof, u) + V((0, 0, 1.0 * math.sin(math.pi * u)))
            pose["heading"] = math.pi * ramp(t, board - 0.6, board + 0.4)
            f1.turkey_present(pose, 0.6 * ramp(t, board, board + 0.5))
        return pose

    shot.actor(dog, turkey_actor(dash, extra=aboard, worry=lambda t: 0.9 - 1.5 * ramp(t, board, board + 1.0),
                                 lids=lambda t: -0.4 * pulse(t, cross - 0.5, board)))
    shot.dust(dash)
    volkov, petrov = make_spies()
    paths = []
    for i, spy in enumerate((volkov, petrov)):
        x = 2.6 - 1.1 * i
        path = Path([(0, -30 - 3 * i, 5.6, WALK), (cross + 1.6 + 0.5 * i, x, 5.0, WALK), (green + 0.4 + 0.3 * i, x, 5.0, WALK),
                     (green + 4.2 + 0.3 * i, x, -5.2, WALK), (20.5, -22, -5.4, WALK)])
        paths.append(path)
        watch = lambda pose, t, i=i: blend(pose, dict(pose, UpperArm_L=(1.1, 0, -1.0), ForeArm_L=(0, -1.9, 0), Head=(-0.3, 0, 0)),
                                           pulse(t, 8.0 + i, 10.6 + i, 0.3) if i == 0 else 0.0)
        shot.actor(spy, farmer_actor(path, extra=watch, gait=None,
                                     look=lambda t, i=i: -0.9 * pulse(t, board, board + 2.5) + 0.5 * math.sin(1.5 * t + i) * pulse(t, 8.5, green)))
        shot.dust(path)
    signal = V((3.2, 4.12, 3.1))                                   # the pedestrian light
    for colour, lit in (((1.0, 0.1, 0.05, 1), lambda t: t < green), ((0.1, 1.0, 0.2, 1), lambda t: t >= green)):
        lamp = glow_set(lambda s: s.ball((0, 0, 0), (0.1, 0.05, 0.1), PAPER), "Signal", colour, 8.0)
        for frame, t in shot.frames():
            lamp.location = signal + V((0, 0, 0.2 if colour[0] > 0.5 else -0.2))
            lamp.scale = (1, 1, 1) if lit(t) else (0, 0, 0)
            lamp.keyframe_insert("scale", frame=frame)
    flock = make_pigeons(8)
    for i, bird in enumerate(flock):                               # the pigeons wait too, on the lamp post
        perch = V((-6 + 0.45 * i, 5.9, 4.42)) if i < 5 else V((3.2 + 0.3 * (i - 6), 4.3, 3.56))
        air = lambda t, i=i: dash.at(max(t - 0.8 - 0.1 * i, 0)) + V((math.sin(2 * t + i), math.cos(1.7 * t + i), 2.6))
        waiting = pecking_bird(tuple(perch), -math.pi / 2, 0.2 * i, busy=lambda t: 0.0, look=lambda t: -0.8)
        shot.actor(bird, then(flyer(air, 0.0, seed=0.1 * i), waiting, cross + 2.0 + 0.2 * i, 0.5))
    shot.camera((2.5, -14, 3.4), (2.0, 2.5, 1.6), lens=28)
    shot.cut(0.0, cross - 1.0, off(dash, 5.0, -6.0, 2.4), off(dash, 0, 0, 0.6), lens=35)
    shot.cut(cross - 0.2, cross + 1.4, (7.2, 0.4, 0.8), (3.6, 2.4, 0.7), lens=28)        # between the bumpers
    shot.cut(board + 0.3, board + 3.2, lambda t: V((taxi_x(t) - 5.0, -5.0, 1.9)), lambda t: V((taxi_x(t), -2, 1.9)), lens=35)
    shot.cut(8.2, green, (3.1, -1.2, 1.5), (2.0, 5.0, 1.5), lens=40)                     # waiting
    shot.cut(green, green + 1.2, (4.4, 2.6, 2.6), signal, lens=70)


def shot_chase_subway(shot):
    """Down into the subway. Dog catches the train. The pigeons catch its windows."""
    s = fs.Set()
    s.box((0, 0, -3), (140, 60, 0.1), INK)
    s.box((0, 0.5, -0.6), (64, 8, 1.2), PAVING)                                          # platform
    s.box((0, 4.42, -0.02), (64, 0.16, 0.06), YELLOW)
    s.box((0, 6.6, -1.3), (64, 4.2, 0.1), (0.2, 0.18, 0.16, 1))                          # track bed
    for y in (5.9, 7.3):
        s.box((0, y, -1.2), (64, 0.1, 0.1), METAL)
    tile = (0.55, 0.60, 0.56, 1)
    s.box((0, 8.9, 2.0), (64, 0.3, 6.5), tile)
    for z in (0.4, 3.4):
        s.box((0, 8.72, z), (64, 0.06, 0.25), (0.1, 0.35, 0.3, 1))
    for x in range(-28, 29, 8):
        s.box((x, 3.4, 2.0), (0.5, 0.5, 4.0), (0.1, 0.35, 0.3, 1))                       # columns
        s.box((x, 8.7, 2.0), (2.2, 0.06, 0.8), PAPER)                                    # station name boards
    for i in range(10):                                                                  # stairs down, at the left
        s.box((-24.0 + 0.9 * i, -1.5, 4.0 - 0.45 * i - 0.2), (0.9, 3.0, 0.45 * (9 - i) + 0.4), STONE)
    for x in (8, 16):
        s.box((x, 2.2, 0.45), (1.9, 0.5, 0.07), PLANK)
        s.box((x, 2.45, 0.8), (1.9, 0.07, 0.5), PLANK)
    s.box((-9, -2.8, 1.0), (1.2, 0.8, 2.0), (0.7, 0.15, 0.1, 1))                         # ticket machine
    s.build("SubwaySet")
    ink = fs.flat_material("Sign_Ink", INK)
    for x in range(-28, 29, 8):
        fs.add_text("PARK ST", (x, 8.66, 2.0), 0.42, ink)
    glow_set(lambda g: [g.box((x, 2, 4.6), (5.0, 0.3, 0.1), PAPER) for x in range(-24, 25, 12)], "TubeLights",
             (0.95, 1.0, 0.95, 1), 1.6)
    fs.add_lighting((0.01, 0.012, 0.02, 1), 1.0, (0.1, 0.3, -1), 0.5, (0.8, 0.9, 1.0))
    for x in range(-24, 25, 12):
        add_lamp((x, 2, 4.3), 420, (0.9, 1.0, 0.92))

    arrive, leave = 6.0, 12.0
    train_x = lambda t: -74 + 74 * ramp(t, 0.5, arrive) * (2 - ramp(t, 0.5, arrive)) + 9 * max(0.0, t - leave) ** 2
    cars = fs.Set()
    silver = (0.72, 0.74, 0.78, 1)
    for cx in (-12.6, 0.0, 12.6):
        cars.box((cx, 6.6, 1.55), (11.0, 3.0, 3.1), silver)
        cars.box((cx, 5.08, 1.9), (9.6, 0.04, 1.0), WINDOW_DARK)
        cars.box((cx, 5.07, 0.75), (11.0, 0.04, 0.3), (0.1, 0.3, 0.7, 1))
        for dx in (-3.0, 3.0):
            cars.box((cx + dx, 5.06, 1.3), (1.5, 0.05, 2.2), METAL_DARK)                 # doors
    for gx in (-6.3, 6.3):
        cars.box((gx, 6.6, 0.1), (1.7, 2.4, 0.2), METAL_DARK)                            # the bit between the cars
        for dy in (-1.1, 1.1):
            cars.stick((gx - 0.8, 6.6 + dy, 1.1), (gx + 0.8, 6.6 + dy, 1.1), 0.03, 0.03, INK, 4)
    train = cars.build("Train")
    shot.outlined.objects.link(train)
    for frame, t in shot.frames():
        train.location = (train_x(t), 0, 0)
        train.keyframe_insert("location", frame=frame)
    glow = glow_set(lambda g: [g.box((cx, 5.06, 1.9), (9.4, 0.03, 0.85), PAPER) for cx in (-12.6, 0.0, 12.6)], "TrainWindows",
                    (1.0, 0.9, 0.6, 1), 1.2)
    glow.parent = train
    down = Path([(0, -24, -1.5, 4.2), (1.2, -24, -1.5, 4.2), (3.4, -15.2, -1.5, 0), (5.6, 5.6, 2.6, 0), (arrive + 1.2, 6.3, 3.6, 0)])
    dog = make_dog()
    step_on = arrive + 1.2

    def board(pose, t):
        if t >= step_on:
            gap = V((train_x(t) + 6.3, 6.3, 0.2))
            u = min((t - step_on) / 0.5, 1.0)
            pose["at"] = down.at(step_on).lerp(gap, u) + V((0, 0, 0.7 * math.sin(math.pi * u)))
            pose["heading"] = math.pi / 2 - (math.pi) * ramp(t, step_on + 0.6, step_on + 1.4)
            k = pulse(t, leave - 0.4, leave + 3.0, 0.3)                                  # a little wave goodbye
            pose["Wing1_R"] = tuple(a + (b - a) * k for a, b in zip(pose["Wing1_R"], (0.3, 0.2, -0.9 + 0.3 * math.sin(9 * t))))
            pose["fold"] = pose.get("fold", 0.0) * (1 - k)
        return pose

    shot.actor(dog, turkey_actor(down, extra=board, worry=lambda t: 0.9 - 1.6 * ramp(t, leave - 0.5, leave),
                                 look=lambda t: 2.2 * pulse(t, 4.0, 5.6, 0.2), glance=lambda t: -1.0))
    shot.dust(down)
    volkov, petrov = make_spies()
    for i, spy in enumerate((volkov, petrov)):
        late = leave - 1.6 + 0.5 * i
        path = Path([(0, -26 - 2 * i, -1.5, 4.2), (late - 3.4, -24 - i, -1.5, 4.2), (late - 1.4, -15.2, -1.5 + i, 0),
                     (late + 2.2, 4.5 - 2 * i, 3.6, 0), (leave + 3.6, 22 - 5 * i, 3.6, 0), (22.5, 22 - 5 * i, 3.6, 0)])

        def act(pose, t, i=i):
            k = ramp(t, leave + 3.8, leave + 4.6)
            if i == 0:                                             # Volkov: a fist at the tail lights
                return blend(pose, dict(pose, UpperArm_R=(1.6, 0.3, 0.9 + 0.2 * math.sin(10 * t)), ForeArm_R=(0, 1.6, 0)), k)
            return blend(pose, dict(pose, UpperArm_L=(0.4, 0, -0.4 + 0.3 * math.sin(6 * t))), k)   # Petrov waves

        shot.actor(spy, farmer_actor(path, extra=act))
        shot.dust(path)
    splat = leave + 0.5
    for i, bird in enumerate(make_pigeons(6)):                     # nobody told the pigeons about glass
        pane = V((-15.5 + 5.6 * i, 5.0, 1.9 + 0.2 * (i % 2)))
        start = V((-24 - 1.5 * i, -1.5, 5.0 + 0.4 * i))
        air = lambda t, i=i, start=start, pane=pane: start.lerp(V((train_x(splat), 0, 0)) + pane, ramp(t, leave - 2.6, splat))

        def stuck(t, pane=pane):
            pose = tm.fly_pose(0.25)
            f1.turkey_face(pose, 1.0, 0.0, -0.5, 0.6)
            pose["at"] = V((train_x(t), 0, 0)) + pane + V((0, 0, -0.25 * max(0.0, t - splat)))
            pose["heading"], pose["roll"] = math.pi / 2, 0.0
            pose["Body"] = (1.2, 0, 0)
            return pose

        shot.actor(bird, then(flyer(air, 0.9, seed=0.1 * i), stuck, splat - 0.12, 0.12))
        shot.poof(V((train_x(splat), 0, 0)) + pane + V((0, -0.3, 0)), splat, count=5, size=0.25, reach=0.6, colour=(0.75, 0.78, 0.85, 1))
    shot.camera(lambda t: V((2 + 6 * ramp(t, leave, 18), -9.5, 2.4)), lambda t: V((3 + 9 * ramp(t, leave, 18), 4.0, 1.5)), lens=26)
    shot.cut(0.6, 3.6, (-12.5, 1.6, 0.8), off(down, 0, 0, 0.7), lens=30)
    shot.cut(3.6, arrive, (10.5, 1.0, 1.0), off(down, 0, 0, 0.7), lens=35)
    shot.cut(step_on - 0.2, leave - 2.4, (9.8, 1.6, 1.3), lambda t: V((train_x(t) + 6.3, 6.3, 1.0)), lens=45)
    shot.cut(leave - 0.6, splat + 2.0, lambda t: V((train_x(t) - 2.0, 0.6, 1.9)), lambda t: V((train_x(t) + 1.5, 5.0, 1.9)), lens=35)
    shot.cut(leave + 3.8, 22.1, (16, -2.5, 1.5), (19.5, 3.6, 1.5), lens=40)


def shot_aerial_city(shot):
    """High over the city: one train, and every pigeon in town following it."""
    city = City(True, 21)
    s = city.sets
    fs.add_ground(s, ASPHALT)
    rng = random.Random(21)
    for bx in range(-6, 7):
        for by in range(-4, 5):
            if by == 0:
                continue                                           # the railway runs along here
            x, y = bx * 26, by * 22 + (4 if by > 0 else -4)
            for k in range(3):
                w, d, h = rng.uniform(6, 10), rng.uniform(6, 14), rng.uniform(8, 34)
                colour = rng.choice(BRICKS)
                s.box((x - 8 + 8 * k, y, h / 2), (w, d, h), colour)
                s.box((x - 8 + 8 * k, y, h + 0.3), (w * 0.6, d * 0.6, 0.6), tuple(c * 0.6 for c in colour[:3]) + (1,))
                for _ in range(int(h / 4)):
                    city.glow.box((x - 8 + 8 * k + rng.uniform(-w / 2.4, w / 2.4), y - d / 2 - 0.05, rng.uniform(3, h - 1)),
                                  (1.0, 0.08, 1.2), PAPER)
                    city.has_glow = True
    s.box((0, 0, 5.0), (400, 3.4, 0.5), METAL_DARK)                                       # the elevated line
    for x in range(-190, 191, 12):
        s.box((x, 0, 2.4), (0.8, 2.6, 4.8), METAL_DARK)
    city.build("AerialCity")
    city_light("dusk")
    train_x = lambda t: -70 + 17 * t
    cars = fs.Set()
    for cx in (-12.6, 0.0, 12.6):
        cars.box((cx, 0, 6.8), (11.0, 3.0, 3.1), (0.72, 0.74, 0.78, 1))
    train = cars.build("Train")
    glow = glow_set(lambda g: [g.box((cx, -1.52, 7.2), (9.4, 0.03, 0.85), PAPER) for cx in (-12.6, 0.0, 12.6)], "TrainWindows",
                    (1.0, 0.9, 0.6, 1), 2.0)
    glow.parent = train
    for frame, t in shot.frames():
        train.location = (train_x(t), 0, 0)
        train.keyframe_insert("location", frame=frame)
    dog = make_dog()
    shot.actor(dog, turkey_actor(extra=lambda p, t: p.update(at=V((train_x(t) + 6.3, 0, 5.5)), heading=math.pi) or p,
                                 look=lambda t: 0.6 * math.sin(2 * t), worry=lambda t: 0.6))
    swarm(shot, make_pigeons(14), lambda t: V((train_x(t) - 6, 0, 8)), spread=7.0, height=4.0, lag=0.6)
    shot.camera(lambda t: V((train_x(t) + 10, -78, 84)), lambda t: V((train_x(t) + 2, 0, 6)), lens=35)
    shot.cut(4.0, 8.1, lambda t: V((train_x(t) + 22, -13.5, 11.5)), lambda t: V((train_x(t) + 6.3, 0, 6.6)), lens=30)


def shot_chase_fountain(shot):
    """Round the fountain. The spies try going opposite ways."""
    park_set("dusk")
    centre, rim, splash = (0, 2), 2.45, 8.6
    lap = f1.loop_path(centre, rim, rim, 2.0, 1.5, 5.0, start_angle=math.pi,
                       lead_in=[(0, -16, 2.0)], lead_out=[(11.6, 6, -3), (18.5, 34, -5)])
    dog = make_dog()

    def on_rim(pose, t):
        pose["at"] = lap.at(t) + V((0, 0, 0.52 * pulse(t, 1.8, 9.6, 0.25)))
        return pose

    shot.actor(dog, turkey_actor(lap, extra=on_rim, worry=lambda t: 0.8, glance=lambda t: -1.0))
    volkov, petrov = make_spies()
    meet = V((3.3, 2.0, 0))
    wet = [V((1.3, 2.5, -0.1)), V((1.2, 1.2, -0.1))]
    for i, spy in enumerate((volkov, petrov)):
        way = 1 if i == 0 else -1                                  # one each way round
        pts = [(0, -19 - 2 * i, 2.0), (2.6 + 0.4 * i, -3.6, 2.0)]
        for k in range(1, 9):
            a = math.pi - way * (math.pi * k / 8)
            pts.append((2.6 + 0.4 * i + (splash - 3.0 - 0.4 * i) * k / 8, 3.4 * math.cos(a) * (1 - 0.03 * k), 2 + 3.4 * math.sin(a)))
        pts += [(splash + 0.5, wet[i].x, wet[i].y, 0.0), (18.5, wet[i].x, wet[i].y, 0.0)]
        path = Path(pts)

        def soaked(pose, t, i=i):
            k = ramp(t, splash, splash + 0.5)
            pose = blend(pose, dict(fs.SIT, lift=-0.55, UpperArm_L=(0.3, 0, -0.8), UpperArm_R=(0.3, 0, 0.8), Net=(0, 0, 0),
                                    Head=(0.2 if i else -0.2, 0, 0)), k)
            return pose

        shot.actor(spy, farmer_actor(path, extra=soaked))
        shot.dust(path)
    shot.poof((3.3, 2.0, 1.0), splash, count=8, size=0.5, reach=1.2)
    for at in wet:
        shot.poof(at + V((0, 0, 0.7)), splash + 0.4, count=12, size=0.6, reach=2.0, colour=WATER)
    shot.smoke(wet[0] + V((0.2, -0.3, 1.3)), start=splash + 4.0, end=splash + 5.4, puffs=4, life=0.7, rise=1.0, size=0.2,
               drift=(0.5, -0.5, 0), colour=WATER)
    for i, bird in enumerate(make_pigeons(8)):                     # the flock stops for a drink
        a = 2 * math.pi * i / 8
        perch = (0.95 * math.cos(a), 2 + 0.95 * math.sin(a), 1.76)
        air = lambda t, i=i: lap.at(max(t - 0.7 - 0.1 * i, 0)) + V((math.sin(2 * t + i), math.cos(1.6 * t + i), 2.8))
        shot.actor(bird, then(flyer(air, 0.0, seed=0.1 * i), pecking_bird(perch, a + math.pi, 0.2 * i), splash - 1.0 + 0.2 * i, 0.5))
    shot.camera((0.5, -11.5, 3.6), (0.3, 1.6, 0.8), lens=28)
    shot.cut(2.0, 5.0, lambda t: V((0, 2, 5.0)) , off(lap, 0, 0, 0.8), lens=24)           # from the top of the fountain
    shot.cut(splash - 1.4, splash + 0.4, (7.5, -1.5, 1.2), meet + V((0, 0, 1.2)), lens=35)
    shot.cut(splash + 0.4, splash + 3.0, (4.6, -1.8, 1.0), (1.2, 1.9, 0.8), lens=40)
    shot.cut(11.8, 14.6, off(lap, 4.0, -3.0, 0.7), off(lap, 0, 0, 0.6), lens=35)
    shot.cut(splash + 4.0, splash + 6.2, (3.6, -0.6, 1.0), wet[0] + V((0, 0, 0.9)), lens=50)


def shot_chase_construction(shot):
    """A building site. One spy follows Dog along a girder. The other finds the crane lever."""
    city = City(True, 31)
    s = city.sets
    fs.add_ground(s, (0.30, 0.25, 0.18, 1))
    steel = (0.55, 0.16, 0.05, 1)
    xs, ys, levels = (-8, 0, 8, 16), (2, 9), (4.5, 9.0)
    for x in xs:
        for y in ys:
            s.box((x, y, 4.75), (0.4, 0.4, 9.5), steel)
    for z in levels:
        for y in ys:
            s.box((4, y, z), (24.6, 0.5, 0.35), steel)
        for x in xs:
            s.box((x, 5.5, z), (0.4, 7.0, 0.3), steel)
    s.stick((-16, 2, 0.1), (-8.1, 2, 4.6), 0.3, 0.3, PLANK, 6)                            # the ramp up
    s.stick((21, 2, 0), (21, 2, 1.9), 2.6, 0.2, (0.8, 0.7, 0.45, 1), 16)                  # sand heap
    s.box((6, 14, 8), (1.4, 1.4, 16), YELLOW)                                             # tower crane
    s.box((6, 6.5, 16.4), (0.9, 17, 0.9), YELLOW)
    s.box((6, 15.5, 15.4), (2.6, 2.4, 1.6), STONE)
    s.box((4.5, -5.0, 1.0), (1.6, 1.4, 2.0), YELLOW)                                      # control box
    s.stick((4.5, -5.7, 2.0), (4.5, -6.1, 2.7), 0.04, 0.04, INK, 5)
    s.stick((-13, -4, 0), (-13, -4, 1.0), 0.8, 0.8, STONE, 12)                            # cement mixer, cones
    s.stick((-13, -4, 1.0), (-12.3, -4, 2.1), 0.8, 0.5, (0.8, 0.5, 0.1, 1), 12)
    for x, y in ((-10, -2), (-3, -3.5), (12, -3), (17, -1.5)):
        s.stick((x, y, 0), (x, y, 0.7), 0.25, 0.04, (0.95, 0.4, 0.05, 1), 10)
    for x in range(-22, 27, 4):                                                           # hoarding
        s.box((x, 12.5, 1.2), (3.9, 0.1, 2.4), PLANK)
    city.skyline(30)
    city.build("SiteSet")
    fs.add_text("DANGER", (2, 12.42, 1.4), 0.9, fs.flat_material("Sign_Red", RED))
    city_light("night")
    for x, y in ((-12, -8), (10, -8), (22, 6)):
        add_lamp((x, y, 9), 6500, (1.0, 0.92, 0.75))
    release, pivot, rope = 9.4, V((6, 2, 16.0)), 10.6
    swing = lambda t: -0.95 if t < release else -0.95 * math.cos(1.75 * (t - release)) * math.exp(-0.05 * (t - release))
    hook = lambda t: pivot + V((0, rope * math.sin(swing(t)), -rope * math.cos(swing(t))))
    girder = fs.Set()
    girder.box((0, 0, 0), (7.0, 0.5, 0.4), steel)
    for dx in (-2.6, 2.6):
        girder.stick((dx, 0, 0.2), (0, 0, rope), 0.03, 0.03, INK, 4)
    beam = girder.build("SwingingGirder")
    shot.outlined.objects.link(beam)
    for frame, t in shot.frames():
        beam.location = hook(t)
        beam.rotation_euler = (-swing(t), 0, 0)
        beam.keyframe_insert("location", frame=frame)
        beam.keyframe_insert("rotation_euler", frame=frame)
    top = 4.5 + 0.18
    pts = [(0, -24, 2, 0), (2.0, -16, 2, 0.1), (4.0, -8, 2, top), (8.6, 15.6, 2, top)]
    landed = hop(pts, 8.6, 15.6, 20.6, 0.9, height=1.6, y=2, z0=top, z1=1.6)
    pts += [(landed + 0.8, 23.5, 1.5, 0), (20.5, 44, 0, 0)]
    climb = Path(pts)
    dog = make_dog()
    shot.actor(dog, turkey_actor(climb, worry=lambda t: 0.9, glance=lambda t: -1.0,
                                 extra=lambda p, t: blend(p, tm.fly_pose((t * 3) % 1), 0.8 * pulse(t, 8.6, landed, 0.1))))
    shot.dust(climb)
    shot.poof((20.8, 2, 1.6), landed, count=10, size=0.5, reach=1.4, colour=(0.8, 0.7, 0.45, 1))
    volkov, petrov = make_spies()
    scoop = release + 0.9
    v_path = Path([(0, -28, 2, 0), (3.6, -16, 2, 0.1), (5.8, -8, 2, top), (scoop, 6.0, 2, top)])

    def carried(pose, t):
        w = math.sin(9 * t) * pulse(t, 5.8, scoop, 0.3)
        pose = blend(pose, dict(pose, UpperArm_L=(0, 0, -0.25 + 0.5 * w), UpperArm_R=(0, 0, 0.25 + 0.5 * w)), pulse(t, 5.8, scoop, 0.3))
        if t >= scoop:
            pose = blend(pose, dict(f1.F_FALLEN, lift=-0.74, UpperArm_L=(1.5, 0, -1.3), UpperArm_R=(1.5, 0, 1.3)), 1.0)
            pose["at"], pose["heading"] = hook(t) + V((0, 0, 0.35)), 0.0
        return pose

    shot.actor(volkov, farmer_actor(v_path, gait=lambda t: v_path.distance(t) * 1.4, extra=carried))
    p_path = Path([(0, -30, -1, 0), (6.6, 4.5, -6.4, 0), (20.5, 4.5, -6.4, 0)], facing=0.3)

    def lever(pose, t):
        pull = pulse(t, release - 0.9, release + 0.4, 0.25)
        pose = blend(pose, dict(pose, UpperArm_R=(1.3, 0.2, 1.0), ForeArm_R=(0, 0.5, 0)), pull)
        cover = ramp(t, scoop + 0.4, scoop + 1.2)                  # he cannot look
        pose = blend(pose, dict(pose, UpperArm_L=(1.3, 0.3, -1.0), ForeArm_L=(0.3, -2.3, 0), UpperArm_R=(1.3, -0.3, 1.0),
                                ForeArm_R=(0.3, 2.3, 0)), cover)
        pose["heading"] = p_path.heading(min(t, 6.6)) + (math.pi / 2 - p_path.heading(6.6)) * ramp(t, 6.6, 7.4)
        return pose

    shot.actor(petrov, farmer_actor(p_path, extra=lever))
    for i, bird in enumerate(make_pigeons(7)):                     # a row of spectators on the top beam
        perch = (-6 + 3.2 * i, 2, 9.0 + 0.18)
        air = lambda t, i=i: climb.at(max(t - 0.9 - 0.1 * i, 0)) + V((math.sin(2 * t + i), math.cos(1.6 * t + i), 2.8))
        watcher = pecking_bird(perch, -math.pi / 2, 0.2 * i, busy=lambda t: 0.0,
                               look=lambda t: 0.9 * math.sin(1.75 * (t - release)) * ramp(t, scoop, scoop + 0.5))
        shot.actor(bird, then(flyer(air, 0.0, seed=0.1 * i), watcher, 6.0 + 0.3 * i, 0.5))
    shot.camera((4, -17, 4.2), (4.5, 2, 5.0), lens=26)
    shot.cut(1.6, 4.0, (-10.5, -2.5, 0.8), off(climb, 0, 0, 0.6), lens=28)
    shot.cut(5.0, 8.4, off(climb, 5.5, -1.2, 0.5), off(climb, -1.0, 0, 0.6), lens=28)     # along the beam
    shot.cut(release - 1.0, release + 0.3, (6.6, -8.2, 1.8), (4.5, -6.0, 2.2), lens=45)   # the lever
    shot.cut(scoop - 0.3, scoop + 2.4, (12.5, -6.0, 6.0), lambda t: hook(t), lens=30)
    shot.cut(scoop + 2.4, scoop + 4.4, (6.0, -8.6, 1.7), (4.5, -6.4, 1.5), lens=50)
    shot.cut(landed - 0.2, landed + 1.6, (24.5, -2.5, 1.0), (21, 2, 1.5), lens=30)


def add_dinosaur(sets, colour=(0.90, 0.86, 0.75, 1)):
    """A skeleton, nose to tail along X, standing over the origin."""
    spine = [(-6.0, 1.6), (-4.4, 2.3), (-2.8, 3.0), (-1.2, 3.5), (0.4, 3.7), (2.0, 3.9), (3.4, 4.5), (4.4, 5.2)]
    for (x0, z0), (x1, z1) in zip(spine, spine[1:]):
        sets.stick((x0, 0, z0), (x1, 0, z1), 0.13, 0.13, colour, 6)
        sets.ball((x1, 0, z1), (0.2, 0.2, 0.2), colour)
    for i in range(7):                                             # ribs
        x, z = -1.6 + 0.55 * i, 3.4 + 0.07 * i
        for side in (-1, 1):
            sets.stick((x, 0, z), (x, 0.9 * side, z - 0.9), 0.05, 0.04, colour, 5)
            sets.stick((x, 0.9 * side, z - 0.9), (x, 0.45 * side, z - 1.7), 0.04, 0.03, colour, 5)
    sets.box((5.3, 0, 5.3), (1.7, 0.8, 0.7), colour, taper=(0.6, 0.8))                    # skull and jaw
    sets.box((5.4, 0, 4.85), (1.4, 0.6, 0.18), colour)
    for i in range(6):
        sets.stick((4.9 + 0.2 * i, 0.25, 5.0), (4.9 + 0.2 * i, 0.25, 4.82), 0.03, 0.01, PAPER, 4)
    for side in (-1, 1):                                           # legs and little arms
        sets.stick((-1.2, 0.8 * side, 3.4), (-0.6, 0.9 * side, 1.7), 0.14, 0.11, colour, 6)
        sets.stick((-0.6, 0.9 * side, 1.7), (-1.3, 0.9 * side, 0.3), 0.11, 0.09, colour, 6)
        sets.stick((-1.3, 0.9 * side, 0.3), (-0.5, 0.9 * side, 0.08), 0.09, 0.06, colour, 6)
        sets.stick((2.2, 0.5 * side, 3.6), (2.8, 0.55 * side, 2.9), 0.06, 0.04, colour, 5)


HALL_TURKEY = V((6.5, 0.2, 0.9))    # the empty pedestal


def shot_chase_museum(shot):
    """The natural history museum. Dog hides in plain sight, as an exhibit."""
    s = fs.Set()
    s.box((0, 4, -0.06), (80, 50, 0.1), INK)
    for ix in range(-13, 13):                                      # chequered floor
        for iy in range(-3, 6):
            s.box((ix * 2 + 1, iy * 2 + 1, 0.0), (2, 2, 0.04), PAPER if (ix + iy) % 2 else (0.25, 0.22, 0.2, 1))
    cream = (0.52, 0.46, 0.36, 1)
    s.box((0, 12.2, 5), (56, 0.4, 10), cream)
    for x in (-26.2, 26.2):
        s.box((x, 4, 5), (0.4, 17, 10), cream)
    for x in range(-22, 23, 11):
        s.stick((x, 11.4, 0), (x, 11.4, 9.5), 0.55, 0.5, STONE, 14)
    for x, w, colour in ((-16.5, 3.2, (0.2, 0.35, 0.6, 1)), (-5.5, 2.4, (0.6, 0.3, 0.2, 1)), (5.5, 3.6, (0.3, 0.5, 0.3, 1)),
                         (16.5, 2.6, (0.55, 0.45, 0.2, 1))):
        s.box((x, 11.95, 4.5), (w + 0.5, 0.1, 2.9), (0.7, 0.55, 0.15, 1))                 # gilt frames
        s.box((x, 11.9, 4.5), (w, 0.1, 2.4), colour)
    for x in (-8, -2.5, 6.5, 12):                                  # pedestals along the front
        s.box((x, 0.2, 0.45), (1.3, 1.3, 0.9), STONE)
        s.box((x, -0.47, 0.55), (0.8, 0.03, 0.3), (0.7, 0.55, 0.15, 1))
    s.stick((-2.5, 0.2, 0.9), (-2.5, 0.2, 1.7), 0.3, 0.2, (0.2, 0.4, 0.6, 1), 12)         # a vase
    s.ball((12, 0.2, 1.3), (0.4, 0.4, 0.4), (0.5, 0.5, 0.52, 1))                          # a meteorite
    for x in range(-8, 9, 4):                                      # velvet rope round the skeleton
        for y in (1.6, 8.4):
            s.stick((x, y, 0), (x, y, 1.0), 0.05, 0.05, (0.7, 0.55, 0.15, 1), 6)
    for y in (1.6, 8.4):
        s.stick((-8, y, 0.92), (8, y, 0.92), 0.035, 0.035, RED, 5)
    s.build("MuseumSet")
    ink = fs.flat_material("Sign_Ink", INK)
    for x, text in ((-8, "PIGEON\n(common)"), (-2.5, "VASE"), (6.5, "TURKEY\n(very rare)"), (12, "ROCK")):
        fs.add_text(text, (x, -0.5, 0.55), 0.09, ink)
    fs.add_lighting((0.02, 0.02, 0.03, 1), 1.0, (0.2, 0.35, -0.9), 0.9, (1.0, 0.92, 0.8))
    for x in (-16, -5, 6, 17):
        add_lamp((x, 2, 8.5), 1400, (1.0, 0.9, 0.72))
    fall = 16.6
    bones = fs.Set()
    add_dinosaur(bones)
    dino = bones.build("Dinosaur")
    for frame, t in shot.frames():
        k = ramp(t, fall, fall + 0.9)
        dino.location = (0, 5 - 0.6 * k, -2.6 * k)
        dino.rotation_euler = (1.25 * k, 0.25 * k, 0.15 * k)
        dino.keyframe_insert("location", frame=frame)
        dino.keyframe_insert("rotation_euler", frame=frame)
    shot.poof((-0.8, 4.6, 0.8), fall + 0.5, count=16, size=1.1, reach=4.5)
    stuffed = make_pigeons(1)[0]
    shot.extra(stuffed, dict(f1.turkey_stand(), at=V((-8, 0.2, 0.9)), heading=-0.3, tail_fold=1.0))
    sneeze, bolt = 13.4, 14.0
    up = [(0, 1.5, -3.0, 0)]
    done = hop(up, 0.6, 5.2, HALL_TURKEY.x, 0.6, height=0.8, y=0.2, z1=0.9)
    pts = up + [(bolt, HALL_TURKEY.x, 0.2, 0.9), (bolt + 0.4, 5.0, 2.2, 0), (bolt + 2.4, -4.0, 5.0, 0), (bolt + 4.4, -22, 3.0, 0), (22.5, -40, 3, 0)]
    route = Path(pts, facing=0.0)
    dog = make_dog()

    def statue(pose, t):
        still = pulse(t, done + 0.2, bolt, 0.2)                    # noble, stuffed, definitely not breathing
        for side, sn in SIDES:
            pose[f"Wing1_{sn}"] = tuple(a + (b - a) * still for a, b in zip(pose[f"Wing1_{sn}"], (0.6, 0.5 * side, 0.35 * side)))
        pose["fold"] = pose.get("fold", 0.0) * (1 - 0.6 * still)
        add_turn(pose, "Neck1", pitch=0.2 * still)
        add_turn(pose, "Body", roll=0.04 * math.sin(40 * t) * pulse(t, 10.8, sneeze, 0.3))   # the tickle
        if done < t < bolt:
            pose["heading"] = -math.pi / 2
        return pose

    shot.actor(dog, turkey_actor(route, extra=statue, startle=sneeze, talk=[(sneeze, sneeze + 0.4)],
                                 glance=lambda t: 0.9 * math.sin(2.5 * t) * pulse(t, 5.0, 10.0),
                                 worry=lambda t: 0.4 + 0.6 * pulse(t, 6.5, bolt), lids=lambda t: -0.3 * pulse(t, 6.8, 10.0)))
    shot.dust(route)
    shot.poof(HALL_TURKEY + V((0.4, -0.2, 1.3)), sneeze, count=6, size=0.2, reach=0.7, colour=PAPER)
    visitor = make_pigeons(1)[0]
    hat = HALL_TURKEY + V((0.28, 0, 1.12))
    air = lambda t: V((-20, -3, 7)).lerp(hat, ramp(t, 8.0, 10.6)) if t < sneeze else hat.lerp(V((10, -6, 8)), ramp(t, sneeze, sneeze + 2))
    sits = pecking_bird(tuple(hat), -math.pi / 2, 0.3, busy=lambda t: pulse(t, 11.0, sneeze, 0.2))
    fly = flyer(air, 0.0)
    shot.actor(visitor, then(then(fly, sits, 10.4), fly, sneeze - 0.05, 0.15))
    volkov, petrov = make_spies()
    v_path = Path([(0, -27, 0, 0), (2.0, -24, -1.6, 0), (9.0, 13, -2.2, 0), (sneeze + 0.5, 15, -2.0, 0), (fall, -1.2, 4.2, 0), (22.5, -1.2, 4.3, 0)])
    shot.actor(volkov, farmer_actor(v_path, gait=lambda t: v_path.distance(t) * (2.2 if t < sneeze else 1.0),
                                    look=lambda t: 0.9 * math.sin(1.4 * t) * pulse(t, 2.0, sneeze), extra=f1.tumble(fall + 0.1)))
    p_path = Path([(0, -29, 0.5, 0), (3.0, -25, -2.2, 0), (7.0, 6.3, -1.9, 0), (10.2, 6.3, -1.9, 0), (sneeze, 11, -2.6, 0),
                   (sneeze + 0.6, 11, -2.6, 0), (fall + 1.6, 2.5, 1.2, 0), (22.5, 2.5, 1.2, 0)])

    def peer(pose, t):
        lean = pulse(t, 7.2, 10.0, 0.4)                            # reads the label, looks up, moves on
        pose = blend(pose, dict(pose, Spine=(-0.35, 0, 0), Head=(0.45 * pulse(t, 8.4, 9.8, 0.3), 0, 0)), lean)
        return blend(pose, dict(pose, UpperArm_L=(0.5, 0, -0.5), UpperArm_R=(0.5, 0, 0.5)), ramp(t, fall + 1.8, fall + 2.4))

    shot.actor(petrov, farmer_actor(p_path, gait=lambda t: p_path.distance(t) * (2.2 if t < sneeze else 1.0), extra=peer,
                                    look=lambda t: yaw_to(p_path.at(t), p_path.heading(t), HALL_TURKEY) * pulse(t, 6.4, 10.2, 0.4)))
    shot.camera((2.0, -13.0, 3.0), (1.5, 2.5, 2.4), lens=26)
    shot.cut(0.0, 2.0, (9.0, -3.2, 1.4), off(route, 0, 0, 0.6), lens=35)
    shot.cut(2.2, 6.4, (-12, -6.5, 1.6), off(v_path, 2, 0, 1.4), lens=35)
    shot.cut(6.4, 8.4, (8.6, -2.6, 1.3), HALL_TURKEY + V((0, 0, 0.75)), lens=50)          # do not blink
    shot.cut(8.4, 10.2, (7.6, 0.4, 2.1), off(p_path, 0, 0, 1.4), lens=50)                 # over Dog's shoulder
    shot.cut(10.6, bolt, (8.2, -2.2, 1.9), HALL_TURKEY + V((0.15, 0, 1.0)), lens=65)
    shot.cut(bolt, fall - 0.6, off(route, -4.5, -3.0, 0.7), off(route, 0, 0, 0.6), lens=28)
    shot.cut(fall + 2.0, 22.1, (3.5, -3.0, 1.2), (-0.5, 4.0, 0.8), lens=32)


# -------------------------------------------------------------- the finale --
def shot_chase_billboard(shot):
    """A billboard for the countryside. For once, Dog blends right in."""
    city = City(True, 41)
    s = city.sets
    s.box((0, 0, DROP - 0.05), (400, 400, 0.1), ASPHALT)
    s.box((0, 2, DROP / 2), (64, 16, -DROP), BRICKS[2])
    s.box((0, 2, 0.01), (63.8, 15.8, 0.02), (0.22, 0.22, 0.24, 1))
    for x in (-11, 0, 11):                                          # the frame
        s.box((x, 7.2, 5.5), (0.4, 0.4, 11), METAL_DARK)
        s.stick((x, 7.2, 0), (x, 9.5, 6), 0.08, 0.08, METAL_DARK, 5)
    s.box((0, 6.9, 6.6), (25, 0.2, 9.2), (0.45, 0.72, 0.95, 1))                          # sky
    s.box((0, 6.78, 3.4), (25, 0.06, 2.8), (0.30, 0.62, 0.20, 1))                        # field
    for x, w, h in ((-8, 9, 2.6), (2, 12, 3.4), (9.5, 7, 2.2)):
        s.ball((x, 6.8, 4.6), (w / 2, 0.05, h / 2), (0.24, 0.55, 0.18, 1))               # hills
    s.box((-6.5, 6.74, 4.6), (3.0, 0.06, 2.2), (0.6, 0.1, 0.08, 1))                      # barn
    s.box((-6.5, 6.74, 6.05), (3.3, 0.06, 0.9), (0.2, 0.2, 0.22, 1), taper=(0.1, 1.0))
    s.ball((8.5, 6.76, 9.2), (1.1, 0.04, 1.1), (1.0, 0.85, 0.2, 1))                      # sun
    for x in (-2.0, 0.2, 1.9, 5.0):                                                      # a painted fence
        s.box((x, 6.72, 2.7), (0.14, 0.05, 1.0), PAPER)
    s.box((1.5, 6.72, 2.8), (8.0, 0.05, 0.12), PAPER)
    s.box((0, 5.9, 2.0), (25.5, 1.6, 0.12), METAL_DARK)                                  # the catwalk
    for x in range(-12, 13, 3):
        s.stick((x, 5.15, 2.06), (x, 5.15, 2.9), 0.025, 0.025, METAL_DARK, 4)
    s.stick((-12.6, 5.15, 2.9), (12.6, 5.15, 2.9), 0.025, 0.025, METAL_DARK, 4)
    s.stick((-13.4, 5.9, 0), (-12.4, 5.9, 2.0), 0.2, 0.2, METAL_DARK, 5)                 # steps up and down
    s.stick((12.4, 5.9, 2.0), (13.4, 5.9, 0), 0.2, 0.2, METAL_DARK, 5)
    for x in (-20, 22):
        s.box((x, 6.5, 0.5), (1.4, 1.0, 1.0), METAL)
    city.skyline(30, -90, 120, base=DROP)
    city.skyline(-70, -90, 120, base=DROP)
    city.build("BillboardSet")
    white = fs.flat_material("Sign_White", fs.WHITE)
    fs.add_text("VISIT THE", (3.5, 6.7, 9.6), 1.3, white)
    fs.add_text("COUNTRYSIDE", (0, 6.7, 8.0), 1.7, white)
    city_light("night")
    for x in (-8, 0, 8):                                            # floodlights on the board
        add_lamp((x, 3.6, 0.6), 5200, (1.0, 0.95, 0.85), "SPOT", (0, 0.55, 1))
    pose_at, done = 6.0, 11.4
    spot = V((2.6, 6.45, 2.07))
    route = Path([(0, -26, 3, 0), (2.6, -14, 5.9, 0), (3.2, -12.3, 5.9, 2.07), (pose_at - 0.4, spot.x, 5.9, 2.07),
                  (pose_at, *spot), (done, *spot), (done + 0.5, spot.x + 0.5, 5.9, 2.07), (done + 3.2, 12.3, 5.9, 2.07),
                  (done + 3.8, 14, 5.9, 0), (16.5, 26, 4, 0)])
    dog = make_dog()

    def painted_on(pose, t):
        k = pulse(t, pose_at, done, 0.25)                           # flat against the board, in profile
        for side, sn in SIDES:
            pose[f"Wing1_{sn}"] = tuple(a + (b - a) * k for a, b in zip(pose[f"Wing1_{sn}"], (0.9, 0.9 * side, 0.2 * side)))
        add_turn(pose, "Neck1", pitch=0.2 * k)
        if pose_at - 0.2 < t < done + 0.3:
            pose["heading"] = 0.0
        return pose

    shot.actor(dog, turkey_actor(route, extra=painted_on, tiptoe=False,
                                 worry=lambda t: 0.9 * (1 - pulse(t, pose_at, done)) + 0.4,
                                 glance=lambda t: math.sin(2.2 * t) * pulse(t, pose_at + 0.6, done),
                                 lids=lambda t: -0.3 * pulse(t, pose_at, done)))
    shot.dust(route)
    flock = make_pigeons(10)
    sweep = lambda t: V((-30 + 9.5 * (t - 3.0), 4.4, 4.6)) if t < 9.5 else V((31.75 + 4 * (t - 9.5), 4.4, 4.6 + 1.5 * (t - 9.5)))
    swarm(shot, flock, sweep, spread=2.2, height=0.6, lag=0.2)
    volkov, petrov = make_spies()
    for i, spy in enumerate((volkov, petrov)):
        path = Path([(0, -34 - 3 * i, 1.5 - i, 0), (7.5 + i, -4 - 2 * i, 0.6 - i, 0), (10.5 + i, -4 - 2 * i, 0.6 - i, 0),
                     (16.5, 22, 0, 0)])
        shot.actor(spy, farmer_actor(path, gait=lambda t, path=path: path.distance(t) * 1.6,
                                     look=lambda t, i=i: 1.2 * math.sin(1.8 * t + 2 * i) * pulse(t, 6.5, 11.5)))
        f1.give_flashlight(spy)
    shot.camera((1.0, -15.5, 3.0), (0.5, 6, 5.6), lens=26)
    shot.cut(0.0, 3.0, off(route, 4.5, -5.0, 1.6), off(route, 0, 0, 0.6), lens=30)
    shot.cut(pose_at - 0.6, pose_at + 1.8, (5.2, 2.2, 2.6), spot + V((0, 0, 0.75)), lens=40)
    shot.cut(pose_at + 3.0, pose_at + 4.6, (3.8, 4.2, 2.75), spot + V((0.45, 0, 0.72)), lens=85)     # only the eyes move
    shot.cut(8.0, 10.2, (-9, -6.5, 1.5), (-5, 0, 1.5), lens=35)
    shot.cut(done + 0.4, 16.6, off(route, 4.0, -4.5, 0.6), off(route, 0, 0, 0.6), lens=32)


TOWER_H, CLOCK_Z, FACE_Y = 34.0, 26.0, -4.5
LEDGES = [(-3.0, 6.0), (2.5, 12.0), (-2.0, 18.0), (1.5, 23.0)]
HATCH = V((0, FACE_Y - 0.1, CLOCK_Z - 3.0))


def tower_set():
    """The clock tower from outside, at night."""
    city = City(True, 51)
    s = city.sets
    fs.add_ground(s, (0.2, 0.2, 0.21, 1))
    stone = (0.20, 0.19, 0.18, 1)
    s.box((0, 0, TOWER_H / 2), (9, 9, TOWER_H), stone)
    s.box((0, 0, TOWER_H + 3.5), (9.8, 9.8, 7), (0.12, 0.2, 0.18, 1), taper=(0.05, 0.05))
    for z in (6.0, 12.0, 18.0, 23.0, 31.0):
        s.box((0, 0, z - 0.15), (10.8, 10.8, 0.3), tuple(c * 1.25 for c in stone[:3]) + (1,))
    s.stick((0, FACE_Y - 0.06, CLOCK_Z), (0, FACE_Y - 0.26, CLOCK_Z), 3.75, 3.75, INK, 40)        # clock rim
    s.box((0, FACE_Y - 0.4, CLOCK_Z + 1.0), (0.2, 0.06, 2.4), INK)                                  # hands
    s.box((0.8, FACE_Y - 0.4, CLOCK_Z + 0.1), (1.8, 0.06, 0.2), INK)
    for k in range(12):
        a = 2 * math.pi * k / 12
        s.box((2.9 * math.sin(a), FACE_Y - 0.4, CLOCK_Z + 2.9 * math.cos(a)), (0.22, 0.06, 0.5 if k % 3 == 0 else 0.25), INK)
    s.box((0, FACE_Y - 0.03, 1.4), (1.9, 0.1, 2.8), (0.05, 0.04, 0.04, 1))                          # the way in
    s.box((HATCH.x, FACE_Y - 0.44, HATCH.z + 0.45), (0.9, 0.06, 0.9), (0.05, 0.04, 0.04, 1))        # hatch in the face
    for x in (-11, 11):
        city.lamp_post(x, -9, 0.0)
        city.bench(x * 1.3, -11, math.pi)
    for x, y in ((-16, 4), (17, 6), (-20, -12), (22, -14)):
        city.tree(x, y, 5)
    city.row(-70, -16, 26, low=10, high=22)
    city.row(16, 70, 26, low=10, high=22)
    city.skyline(48)
    city.build("TowerSet")
    glow_set(lambda g: g.stick((0, FACE_Y - 0.2, CLOCK_Z), (0, FACE_Y - 0.3, CLOCK_Z), 3.45, 3.45, PAPER, 40), "ClockFace",
             (1.0, 0.92, 0.7, 1), 1.5)
    add_lamp((0, -12, CLOCK_Z), 1800, (1.0, 0.9, 0.7))
    add_lamp((0, -14, 6), 1500, (0.7, 0.8, 1.0))
    fs.add_text("LIFT OUT\nOF ORDER", (2.3, FACE_Y - 0.1, 1.9), 0.22, fs.flat_material("Sign_White", fs.WHITE))
    city_light("night")


def shot_tower_climb(shot):
    """The clock tower. Dog goes up the outside. The spies find the lift is out of order."""
    tower_set()
    y = FACE_Y - 0.75
    pts = [(0, -26, -9, 0), (2.4, -5, y - 0.4, 0)]
    t = 2.4
    last = (-5, 0)
    for x, z in LEDGES:
        t = hop(pts, t + 0.5, last[0], x, 1.3, height=2.2, y=y, z0=last[1], z1=z)
        last = (x, z)
    inside = hop(pts, t + 0.6, last[0], HATCH.x, 0.9, height=1.0, y=y, z0=last[1], z1=HATCH.z)
    pts += [(inside + 0.5, 0, FACE_Y + 1.5, HATCH.z)]
    climb = Path(pts, facing=0.0)
    dog = make_dog()
    air = lambda t: min(1.0, abs(climb.at(t + 0.1).z - climb.at(t - 0.1).z) / 0.25)
    shot.actor(dog, turkey_actor(climb, worry=lambda t: 0.8, glance=lambda t: math.sin(3 * t),
                                 extra=lambda p, t: blend(p, tm.fly_pose((t * 3.4) % 1), 0.85 * air(t))))
    shot.dust(climb)
    volkov, petrov = make_spies()
    paths = []
    for i, spy in enumerate((volkov, petrov)):
        read = 8.0 + 2.6 * i
        path = Path([(0, -32 - 3 * i, -10, 0), (4.6 + 0.8 * i, -1.5 + 2.2 * i, -6.6, 0), (read, -1.5 + 2.2 * i, -6.6, 0),
                     (read + 0.8, 0, -5.2, 0), (read + 1.4, 0, -3.0, 0), (17, 0, 0, 0)], facing=0.4)
        paths.append(path)
        sag = lambda pose, t, read=read: blend(pose, dict(pose, Spine=(-0.3, 0, 0), Head=(-0.45, 0, 0)), pulse(t, read - 2.0, read, 0.4))
        shot.actor(spy, farmer_actor(path, extra=sag, look=lambda t, read=read: 0.5 * pulse(t, read - 3.0, read - 1.8)))
        shot.dust(path)
    add_door(shot, (-0.95, FACE_Y - 0.1, 0), 1.9, 2.8, 0.0, -1.35, f1.near_times(paths, (0, -5.0, 0), 1.6), colour=PLANK)
    flock = make_pigeons(10)
    for i, bird in enumerate(flock):
        at, turn = circling((0, 0), 7.5 + 0.4 * (i % 3), 0.0, 1.5, 0.63 * i,
                            rise=lambda t, i=i: 2.0 + 1.9 * max(0.0, t - 1.5 - 0.15 * i))
        shot.actor(bird, flyer(at, turn, seed=0.1 * i))
    shot.camera((-7, -27, 2.2), lambda t: V((0, -4, 2.0 + 0.92 * climb.at(t).z)), lens=24)
    shot.cut(3.0, 5.0, (6.0, -11.5, 5.0), off(climb, 0, 0, 0.7), lens=35)
    shot.cut(6.6, 8.6, (5.2, -9.0, 1.6), (0.6, -5.5, 1.5), lens=32)                       # the sign
    shot.cut(8.6, 10.4, (-7.5, -12.5, 16.0), off(climb, 0, 0, 0.7), lens=35)
    shot.cut(10.6, 12.6, (4.6, -9.5, 1.7), (1.5, -6.0, 1.5), lens=40)
    shot.cut(inside - 2.6, 16.1, (4.5, -14.0, 22.5), (0, FACE_Y, CLOCK_Z - 1.2), lens=30)


ROOM = 6.0                          # half-width of the clock room
CONSOLE = V((3.4, 3.6, 0))
STAIRS = V((-3.8, -2.6, 0))
BEAMS = [(-1.2, 3.7), (2.4, 3.9)]   # (y, z) of the two roof beams


def clock_room(shot, on_air=None, gears=True):
    """Inside the clock: the lit face, the works, and a transmitter that should not be there."""
    s = fs.Set()
    wood, dark = (0.30, 0.20, 0.12, 1), (0.12, 0.10, 0.09, 1)
    s.box((0, 0, -0.1), (2 * ROOM, 2 * ROOM, 0.2), wood)
    for x in range(-5, 6):
        s.box((x + 0.5, 0, 0.005), (0.04, 2 * ROOM, 0.012), dark)
    for x in (-ROOM - 0.15, ROOM + 0.15):
        s.box((x, 0, 3.5), (0.3, 2 * ROOM, 7), dark)
    s.box((0, ROOM + 0.4, 3.5), (2 * ROOM + 0.6, 0.3, 7), INK)                            # behind the face
    for y, z in BEAMS:
        s.box((0, y, z), (2 * ROOM, 0.3, 0.3), wood)
    s.box((STAIRS.x, STAIRS.y, 0.01), (2.2, 1.6, 0.02), INK)                              # stairwell
    for dx in (-1.1, 1.1):
        s.stick((STAIRS.x + dx, STAIRS.y + 0.8, 0), (STAIRS.x + dx, STAIRS.y + 0.8, 1.0), 0.04, 0.04, METAL_DARK, 5)
    s.stick((STAIRS.x - 1.1, STAIRS.y + 0.8, 1.0), (STAIRS.x + 1.1, STAIRS.y + 0.8, 1.0), 0.04, 0.04, METAL_DARK, 5)
    c = CONSOLE                                                                           # the transmitter
    s.box(c + V((0, 0, 0.7)), (2.0, 1.0, 1.4), (0.22, 0.26, 0.22, 1))
    s.box(c + V((0, -0.3, 1.5)), (2.0, 0.5, 0.4), (0.22, 0.26, 0.22, 1), taper=(1.0, 0.4))
    for dx in (-0.55, 0.55):
        s.stick(c + V((dx, -0.52, 0.95)), c + V((dx, -0.56, 0.95)), 0.28, 0.28, INK, 16)   # tape reels
    s.stick(c + V((0.7, 0.3, 1.4)), c + V((0.7, 0.3, 3.0)), 0.04, 0.02, METAL, 6)
    s.ball(c + V((0.7, 0.2, 3.0)), (0.5, 0.12, 0.5), METAL, rotation=(-40, 0, 0))
    s.stick(c + V((-0.7, 0.3, 1.4)), c + V((-0.7, 0.3, 2.6)), 0.02, 0.01, METAL, 5)
    for i, (x, y) in enumerate(((-4.6, 4.4), (-3.7, 4.7), (-4.2, 3.6))):                   # sacks of crumbs
        s.ball((x, y, 0.45 + 0.02 * i), (0.55, 0.42, 0.45), (0.62, 0.52, 0.34, 1), rotation=(0, 0, 30 * i))
    s.build("ClockRoom")
    fs.add_text("RYE\n(premium)", (-4.2, 3.14, 0.5), 0.13, fs.flat_material("Sign_Ink", INK))
    face = glow_set(lambda g: g.stick((0, ROOM, 3.4), (0, ROOM + 0.1, 3.4), 3.3, 3.3, PAPER, 40), "ClockFaceInside",
                    (1.0, 0.92, 0.7, 1), 2.0)
    marks = fs.Set()
    marks.stick((0, ROOM + 0.12, 3.4), (0, ROOM + 0.16, 3.4), 3.55, 3.55, (0.3, 0.2, 0.1, 1), 40)
    for k in range(12):
        a = 2 * math.pi * k / 12
        marks.box((2.7 * math.sin(a), ROOM - 0.1, 3.4 + 2.7 * math.cos(a)), (0.2, 0.05, 0.45 if k % 3 == 0 else 0.22), INK)
    marks.box((0, ROOM - 0.1, 4.4), (0.18, 0.05, 2.2), INK)
    marks.box((-0.75, ROOM - 0.1, 3.5), (1.6, 0.05, 0.18), INK)
    marks.build("ClockMarks")
    fs.add_lighting((0.01, 0.01, 0.015, 1), 1.0, (0.1, -0.4, -0.9), 0.5, (1.0, 0.9, 0.7))
    add_lamp((0, 3.5, 3.4), 1500, (1.0, 0.9, 0.65))
    add_lamp((-1.0, -4.5, 3.2), 1100, (0.75, 0.82, 1.0))
    if gears:                                                       # the works, turning
        for i, (x, z, r, speed) in enumerate(((-5.6, 4.2, 1.3, 0.5), (-5.6, 2.2, 0.8, -0.81), (5.6, 4.9, 1.0, -0.6), (5.6, 3.3, 0.7, 0.86))):
            wheel = fs.Set()
            wheel.stick((0, -0.1, 0), (0, 0.1, 0), r, r, (0.55, 0.42, 0.15, 1), 20)
            for k in range(int(r * 10)):
                a = 2 * math.pi * k / int(r * 10)
                wheel.box((r * math.cos(a), 0, r * math.sin(a)), (0.22, 0.2, 0.22), (0.55, 0.42, 0.15, 1))
            gear = wheel.build(f"Gear{i}")
            gear.rotation_euler = (0, 0, math.pi / 2)
            for frame, t in shot.frames():
                gear.location = (x, 0.8 if i % 2 else 1.6, z)
                gear.rotation_euler = (speed * t, 0, math.pi / 2)
                gear.keyframe_insert("rotation_euler", frame=frame)
    on_air = on_air or (lambda t: True)
    for i, dx in enumerate((-0.6, -0.2, 0.2, 0.6)):                 # blinking lights
        lamp = add_lamp(CONSOLE + V((dx, -0.75, 1.5)), 0, (1.0, 0.15, 0.1) if i % 2 else (0.2, 1.0, 0.3))
        dot = glow_set(lambda g, dx=dx: g.ball(CONSOLE + V((dx, -0.56, 1.5)), (0.05, 0.03, 0.05), PAPER), "ConsoleLight",
                       (1.0, 0.15, 0.1, 1) if i % 2 else (0.2, 1.0, 0.3, 1), 6.0)
        for frame, t in shot.frames():
            lit = on_air(t) and math.sin(5 * t + 1.7 * i) > -0.2
            lamp.data.energy = 25.0 if lit else 0.0
            dot.scale = (1, 1, 1) if lit else (0, 0, 0)
            lamp.data.keyframe_insert("energy", frame=frame)
            dot.scale and dot.keyframe_insert("scale", frame=frame)


CORNER = V((1.0, 4.3, 0))           # where Dog ends up with his back to the clock
SPY_MARKS = [V((-0.8, 0.6, 0)), V((-2.2, -0.2, 0))]


def perches(count):
    """Places along the two roof beams."""
    spots = []
    for i in range(count):
        y, z = BEAMS[i % 2]
        spots.append(V((-4.6 + 9.2 * (i // 2) / max(1, (count - 1) // 2), y, z + 0.16)))
    return spots


def shot_tower_room(shot):
    """Inside the clock. Dog finds the transmitter. The transmitter's owners find Dog."""
    clock_room(shot)
    enter = Path([(0, 0, 5.2, 1.2), (0.8, 0, 5.2, 1.2), (1.4, 0, 4.0, 0), (3.2, 2.6, 2.5, 0), (8.6, 2.6, 2.5, 0),
                  (11.5, CORNER.x, CORNER.y, 0), (30, CORNER.x, CORNER.y, 0)], facing=-math.pi / 2)
    emerge = 6.4
    dog = make_dog()

    def busy(pose, t):
        add_turn(pose, "Neck1", pitch=-0.6 * max(0.0, math.sin(4.2 * t)) * pulse(t, 3.6, 6.2, 0.3))   # pecks a button
        k = ramp(t, 23.0, 25.0)                                     # a wing goes slowly to the hat
        pose["Wing1_R"] = tuple(a + (b - a) * k for a, b in zip(pose["Wing1_R"], (0.9, 0.9, -1.1)))
        pose["fold"] = pose.get("fold", 0.0) * (1 - 0.6 * k)
        if t > emerge + 0.4:
            pose["heading"] = enter.heading(min(t, 8.6)) + wrap_angle(-2.4 - enter.heading(8.6)) * ramp(t, emerge + 0.4, emerge + 1.2)
        return pose

    shot.actor(dog, turkey_actor(enter, extra=busy, startle=emerge + 0.4, tiptoe=False,
                                 worry=lambda t: 0.2 + 0.8 * pulse(t, emerge, 21.0) - 1.0 * ramp(t, 21.0, 23.0),
                                 look=lambda t: 0.9 * math.sin(2.3 * t) * pulse(t, 15.0, 21.0, 0.5),
                                 glance=lambda t: math.sin(4 * t) * pulse(t, 8.0, 21.0), talk=[(25.6, 27.4)]))
    volkov, petrov = make_spies()
    for i, spy in enumerate((volkov, petrov)):
        up = emerge + 1.3 * i
        path = Path([(0, STAIRS.x, STAIRS.y, -3.2), (up, STAIRS.x, STAIRS.y, -3.2), (up + 1.2, STAIRS.x + 0.2, STAIRS.y, 0),
                     (up + 2.0, STAIRS.x + 1.6, STAIRS.y + 0.6, 0), (12.5 + i, *SPY_MARKS[i]), (30, *SPY_MARKS[i])], facing=0.6)

        def act(pose, t, i=i, up=up):
            if i == 1:                                              # Petrov has just climbed 200 stairs
                puff = pulse(t, up + 1.4, up + 4.8, 0.4)
                pose = blend(pose, dict(pose, Spine=(-0.5, 0, 0), UpperArm_L=(0.6, 0, -1.2), UpperArm_R=(0.6, 0, 1.2),
                                        Head=(-0.2 + 0.1 * math.sin(7 * t), 0, 0)), puff)
                return pose
            talk = max(0.0, math.sin(2.8 * t)) * pulse(t, 13.5, 21.0, 0.5)   # Volkov explains how this ends
            return blend(pose, dict(pose, UpperArm_R=(1.2 + 0.2 * talk, 0.3, 1.0), ForeArm_R=(0, 0.3 + 0.8 * talk, 0)),
                         pulse(t, 13.0, 22.0, 0.5))

        shot.actor(spy, farmer_actor(path, gait=lambda t, path=path: path.distance(t) * 1.7, extra=act,
                                     look=lambda t, path=path: yaw_to(path.at(t), path.heading(t), enter.at(t)) * ramp(t, 8.5, 9.5)))
    flock = make_pigeons(8)
    for i, (bird, perch) in enumerate(zip(flock, perches(8))):
        arrive = 10.0 + 0.45 * i
        air = lambda t, perch=perch, arrive=arrive: V((0, 5.6, 1.6)).lerp(perch, ramp(t, arrive - 2.0, arrive)) + V((0, 0, 1.0 * math.sin(math.pi * ramp(t, arrive - 2.0, arrive))))
        sit = pecking_bird(tuple(perch), -math.pi / 2, 0.2 * i, busy=lambda t: 0.0, worry=lambda t: -0.8,
                           stare=(enter.at, lambda t: 1.0))
        shot.actor(bird, then(flyer(air, -1.2, seed=0.1 * i), sit, arrive - 0.3))
    coo = make_colonel()
    top = CONSOLE + V((-0.2, 0, 1.72))
    c_air = lambda t: V((0, 5.6, 1.8)).lerp(top, ramp(t, 11.0, 13.4)) + V((0, 0, 1.2 * math.sin(math.pi * ramp(t, 11.0, 13.4))))
    shot.actor(coo, then(flyer(c_air, -1.0), pecking_bird(tuple(top), -2.2, 0.5, busy=lambda t: 0.0, worry=lambda t: -1.0,
                                                           stare=(enter.at, lambda t: 1.0)), 13.1))
    shot.camera((-1.5, -9.0, 2.4), (0.5, 2.5, 1.7), lens=26)
    shot.cut(0.0, 1.6, (1.8, 1.8, 1.0), off(enter, 0, 0, 0.7), lens=30)
    shot.cut(3.0, emerge, (0.6, 1.0, 1.3), CONSOLE + V((0, -0.3, 1.2)), lens=40)
    shot.cut(emerge, emerge + 1.3, (-1.2, -0.6, 0.9), STAIRS + V((0, 0, 1.3)), lens=30)   # a hat rises through the floor
    shot.cut(emerge + 1.3, emerge + 2.4, (0.6, 0.9, 0.9), off(enter, 0, 0, 0.75), lens=50)
    shot.cut(10.0, 13.0, (-2.5, -3.5, 1.2), (0.5, 1.5, 3.6), lens=24)                     # the flock arrives
    shot.cut(13.5, 17.0, (0.6, 2.6, 1.5), SPY_MARKS[0] + V((0, 0, 1.75)), lens=45)
    shot.cut(17.0, 21.0, (-0.6, 1.4, 0.9), CORNER + V((0, 0, 0.75)), lens=45)             # nowhere to go
    shot.cut(23.0, 28.1, lambda t: V((0.2 + 0.2 * ramp(t, 23, 28), 2.6 + 0.5 * ramp(t, 23, 28), 0.85)), CORNER + V((0, 0, 0.78)), lens=60)


def shot_corn_gambit(shot):
    """Dog's last resort: one cob of corn from the cornfield branch."""
    clock_room(shot)
    show, toss, taste, order, mob = 1.0, 4.2, 9.0, 12.0, 13.0
    kernels = V((0.2, 2.2, 0))
    dog = make_dog()

    def offer(pose, t):
        k = pulse(t, show - 0.5, toss + 0.6, 0.3)
        pose["Wing1_R"] = tuple(a + (b - a) * k for a, b in zip(pose["Wing1_R"], (0.3, 0.5, -1.15)))
        pose["fold"] = pose.get("fold", 0.0) * (1 - k)
        s2 = pulse(t, 20.6, 23.0, 0.25)                             # returns the salute
        pose["Wing1_L"] = tuple(a + (b - a) * s2 for a, b in zip(pose["Wing1_L"], (0.3, -0.2, 1.0)))
        pose["fold"] = pose["fold"] * (1 - s2)
        return pose

    shot.actor(dog, turkey_actor(at=CORNER, heading=-2.4, extra=offer, worry=lambda t: -0.9, talk=[(1.6, 3.6)],
                                 look=lambda t: 0.7 * pulse(t, 13.0, 20.0, 0.6)))
    cob = glow_set(lambda g: [g.stick((0, 0, -0.2), (0, 0, 0.2), 0.07, 0.04, PAPER, 8)] + [
        g.ball((0.06 * math.cos(k), 0.06 * math.sin(k), -0.15 + 0.045 * k), (0.03, 0.03, 0.03), PAPER) for k in range(8)],
        "CornCob", (1.0, 0.85, 0.15, 1), 2.2)
    hand = CORNER + V((-0.55, -0.35, 1.25))
    for frame, t in shot.frames():
        cob.location = hand + V((0, 0, 0.05 * math.sin(6 * t)))
        size = pulse(t, show, toss, 0.12)
        cob.scale = (size, size, size)
        cob.keyframe_insert("location", frame=frame)
        cob.keyframe_insert("scale", frame=frame)
    shot.poof(hand, show, count=6, size=0.2, reach=0.5, colour=YELLOW)
    for i in range(3):
        shot.poof(kernels + V((0.4 * i - 0.4, 0.2 * (i % 2), 0.25)), toss + 0.25 * i, count=7, size=0.13, reach=0.8, colour=YELLOW, life=0.8)
    volkov, petrov = make_spies()
    homes = [SPY_MARKS[0], SPY_MARKS[1]]
    ends = [V((-3.9, 3.0, 0)), V((-2.2, -0.2, 0))]
    spy_at = []
    for i, spy in enumerate((volkov, petrov)):
        path = Path([(0, *homes[i]), (mob + 0.6, *homes[i]), (mob + 2.6, *ends[i]), (30, *ends[i])], facing=0.9 - 0.3 * i)
        spy_at.append(path)

        def act(pose, t, i=i):
            scoff = pulse(t, 5.2, 8.6, 0.4) if i == 0 else 0.0      # "corn? we pay in rye."
            pose = blend(pose, dict(pose, UpperArm_R=(1.0, 0.2, 1.0), ForeArm_R=(0, 1.0 + 0.4 * math.sin(6 * t), 0)), scoff)
            wave = math.sin(11 * t + i)
            under = ramp(t, mob + 0.4, mob + 1.0)
            if i == 0:                                              # Volkov fights it, and goes down
                pose = blend(pose, dict(pose, UpperArm_L=(0.3, 0, -0.2 + 0.6 * wave), UpperArm_R=(0.3, 0, 0.2 - 0.6 * wave)),
                             under * (1 - ramp(t, mob + 2.6, mob + 3.2)))
                return blend(pose, dict(fs.SIT, lift=-0.72, Net=(0, 0, 0), UpperArm_L=(0.4, 0, -0.9), UpperArm_R=(0.4, 0, 0.9)),
                             ramp(t, mob + 2.6, mob + 3.2))
            return blend(pose, dict(pose, UpperArm_L=(0, 0, -0.15), UpperArm_R=(0, 0, 0.15), Head=(0.3, 0, 0.1 * wave)), under)   # Petrov is thrilled

        shot.actor(spy, farmer_actor(path, gait=lambda t, path=path: path.distance(t) * 1.6, extra=act,
                                     look=lambda t, path=path: yaw_to(path.at(t), path.heading(t), CORNER) * (1 - ramp(t, mob, mob + 0.6))))
    flock = make_pigeons(10)
    on_spy = [(0, 0, 2.08), (0.28, 0.2, 1.62), (-0.28, -0.2, 1.62), (0.1, -0.45, 1.5), (0, 0.5, 1.45)]
    for i, (bird, perch) in enumerate(zip(flock, perches(10))):
        feed = kernels + V((0.9 * math.cos(1.9 * i), 0.7 * math.sin(1.9 * i), 0))
        down_t, up_t = toss + 1.0 + 0.25 * i, mob + 0.1 * i
        target, grip = spy_at[i % 2], on_spy[i // 2]
        scale = 1.12 if i % 2 == 0 else 0.84
        sit = pecking_bird(tuple(perch), -math.pi / 2, 0.2 * i, busy=lambda t: 0.0, stare=(lambda t: hand, lambda t: ramp(t, show, show + 0.5)))
        eat = pecking_bird(tuple(feed), 1.9 * i + 2.0, 0.2 * i)
        drop = lambda t, perch=perch, feed=feed, down_t=down_t: perch.lerp(feed, ramp(t, down_t, down_t + 0.9)) + V((0, 0, 0.6 * math.sin(math.pi * ramp(t, down_t, down_t + 0.9))))
        hit = lambda t, feed=feed, up_t=up_t, target=target, grip=grip, scale=scale: feed.lerp(
            target.at(t) + V(grip) * scale * (0.45 if (target is spy_at[0] and t > mob + 3.0) else 1.0), ramp(t, up_t, up_t + 0.9)) + V((0, 0, 1.2 * math.sin(math.pi * ramp(t, up_t, up_t + 0.9))))

        def cling(t, hit=hit, i=i):
            pose = f1.turkey_stand(t, 0.3 * i)
            pose["tail_fold"] = 1.0
            f1.turkey_face(pose, -0.8, 0.0)
            peck(pose, t, 0.2 * i, 0.6)
            pose["at"], pose["heading"] = hit(t), 1.3 * i
            return pose

        shot.actor(bird, then(then(then(then(sit, flyer(drop, -1.5, seed=0.1 * i), down_t - 0.1, 0.2), eat, down_t + 0.8, 0.2),
                                   flyer(hit, 2.5, seed=0.1 * i), up_t - 0.1, 0.2), cling, up_t + 0.85, 0.2))
    coo = make_colonel()
    top = CONSOLE + V((-0.2, 0, 1.72))
    floor = kernels + V((0.3, -0.9, 0))
    back = CORNER + V((-1.1, -0.9, 0))
    walk = Path([(0, *top), (toss + 1.6, *top), (toss + 2.6, 1.6, 2.6, 0), (toss + 3.6, *floor), (order + 3.0, *floor),
                 (order + 5.6, *back), (30, *back)], facing=-2.2)

    def colonel(pose, t):
        pose["tail_fold"] = 1.0
        add_turn(pose, "Neck1", pitch=-0.9 * pulse(t, taste - 0.7, taste, 0.2))        # one kernel
        k = pulse(t, order, order + 1.2, 0.15) + pulse(t, 20.0, 22.4, 0.25)            # the order; then the salute
        pose["Wing1_L"] = tuple(a + (b - a) * k for a, b in zip(pose["Wing1_L"], (0.3, -0.2, 1.0)))
        pose["fold"] = pose.get("fold", 0.0) * (1 - k)
        return pose

    shot.actor(coo, turkey_actor(walk, extra=colonel, startle=taste, talk=[(taste + 0.6, taste + 2.4), (order, order + 1.0)],
                                 worry=lambda t: -1.0 + 1.6 * pulse(t, taste, taste + 2.5),
                                 look=lambda t: yaw_to(walk.at(t), walk.heading(t), SPY_MARKS[0]) * pulse(t, order - 0.6, order + 3.0, 0.3)
                                 + yaw_to(walk.at(t), walk.heading(t), CORNER) * ramp(t, order + 5.0, order + 6.0)))
    shot.poof(SPY_MARKS[0] + V((0, 0, 1.4)), mob + 0.9, count=10, size=0.4, reach=1.4, colour=(0.75, 0.78, 0.85, 1))
    shot.poof(SPY_MARKS[1] + V((0, 0, 1.2)), mob + 1.0, count=10, size=0.4, reach=1.4, colour=(0.75, 0.78, 0.85, 1))
    shot.camera((-1.5, -9.0, 2.4), (0.0, 2.2, 1.6), lens=26)
    shot.cut(0.4, toss, (-0.4, 2.2, 1.0), hand + V((0.2, 0.1, -0.2)), lens=45)            # behold
    shot.cut(toss, toss + 1.2, (-2.5, -3.5, 1.2), (0.5, 1.5, 3.6), lens=24)               # ten heads turn
    shot.cut(5.4, 8.4, (0.6, 2.6, 1.5), SPY_MARKS[0] + V((0, 0, 1.75)), lens=45)
    shot.cut(taste - 1.0, order, (1.6, 0.2, 0.25), floor + V((0, 0, 0.3)), lens=50)       # the Colonel tries it
    shot.cut(order, mob + 0.4, (0.6, 2.9, 0.4), floor + V((0, 0, 0.35)), lens=45)
    shot.cut(mob + 1.2, mob + 3.0, (-0.2, -2.6, 1.5), SPY_MARKS[1] + V((0, 0, 1.5)), lens=40)   # Petrov has never been happier
    shot.cut(mob + 3.2, 20.0, (-1.6, 0.8, 0.9), ends[0] + V((0, 0, 0.6)), lens=40)
    shot.cut(20.0, 24.1, (-1.4, 1.9, 0.7), (CORNER + back) / 2 + V((0, 0, 0.6)), lens=45)


def shot_tower_bell(shot):
    """Midnight. The clock has a hammer, and the transmitter is right underneath it."""
    strike = 2.4
    clock_room(shot, on_air=lambda t: t < strike)
    pivot = CONSOLE + V((0, 1.9, 5.6))
    arm = fs.Set()
    arm.box((0, 0, -1.9), (0.3, 0.3, 3.8), (0.25, 0.18, 0.1, 1))
    arm.box((0, 0, -3.7), (1.1, 0.9, 0.9), METAL_DARK)
    hammer = arm.build("Hammer")
    for frame in range(1, round(shot.seconds * FPS) + 2):
        t = shot.story((frame - 1) / FPS)
        swing = 1.25 - 0.75 * ramp(t, strike - 0.35, strike) + 0.5 * ramp(t, strike + 0.1, strike + 1.2)
        hammer.location = pivot
        hammer.rotation_euler = (-swing, 0, 0)
        hammer.keyframe_insert("rotation_euler", frame=frame)
    top = CONSOLE + V((0, 0, 1.7))
    for colour, size in ((YELLOW, 0.3), (PAPER, 0.22), (INK, 0.6)):
        shot.poof(top, strike + (0.2 if colour == INK else 0.0), count=12, size=size, reach=2.4, colour=colour, life=0.9)
    shot.smoke(top, start=strike + 0.3, puffs=6, life=2.0, rise=2.2, size=0.5, drift=(0.1, -0.2, 0), colour=INK)
    dog = make_dog()
    shot.actor(dog, turkey_actor(at=CORNER, heading=-2.4, startle=strike, worry=lambda t: -0.5,
                                 look=lambda t: -1.4 * ramp(t, strike, strike + 0.4)))
    coo = make_colonel()
    shot.actor(coo, pecking_bird(tuple(CORNER + V((-1.1, -0.9, 0))), 0.7, 0.5, busy=lambda t: 0.0, startle=strike + 0.05))
    volkov, petrov = make_spies()
    slump = lambda pose, t: blend(pose, dict(fs.SIT, lift=-0.72, Net=(0, 0, 0), UpperArm_L=(0.4, 0, -0.9), UpperArm_R=(0.4, 0, 0.9),
                                              Head=(-0.3 * ramp(t, strike + 0.5, strike + 1.5), 0, 0)), 1.0)
    shot.actor(volkov, farmer_actor(at=V((-3.9, 3.0, 0)), heading=-0.6, extra=slump))
    shot.actor(petrov, farmer_actor(at=V((-2.2, -0.2, 0)), heading=0.6,
                                    extra=lambda pose, t: blend(pose, dict(pose, UpperArm_L=(0, 0, -0.15), UpperArm_R=(0, 0, 0.15)), 1 - ramp(t, strike, strike + 0.5))))
    for i, bird in enumerate(make_pigeons(6)):
        at = (V((-3.9, 3.0, 0)) + V(((0, 0, 0.95), (0.3, 0.2, 0.75), (-0.3, -0.2, 0.75))[i // 2])) if i % 2 == 0 else \
            (V((-2.2, -0.2, 0)) + V(((0, 0, 1.75), (0.24, 0.17, 1.36), (-0.24, -0.17, 1.36))[i // 2]))
        shot.actor(bird, pecking_bird(tuple(at), 1.3 * i, 0.2 * i, busy=lambda t: 0.3, startle=strike + 0.05 * i))
    shot.camera((-1.5, -9.0, 2.4), (0.5, 2.5, 2.0), lens=26)
    shot.cut(0.0, strike - 0.5, (0.5, -1.5, 1.2), pivot + V((0, -0.5, -1.6)), lens=28)
    shot.cut(strike - 0.5, strike + 1.6, (0.2, 0.6, 1.3), top, lens=35)
    shot.cut(strike + 3.0, 8.1, (-0.6, 1.4, 0.9), CORNER + V((-0.5, -0.4, 0.6)), lens=45)


def shot_heart(shot):
    """Outside, the flock has a message of its own."""
    tower_set()
    centre = V((0, FACE_Y - 2.4, CLOCK_Z + 0.4))
    flock = make_pigeons(20)
    for i, bird in enumerate(flock):
        bird.scale = (0.85,) * 3                                    # big enough to read from across the square
        a = 2 * math.pi * i / len(flock)
        hx = 16 * math.sin(a) ** 3
        hz = 13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)
        place = centre + V((0.33 * hx, 0.3 * math.sin(3 * i), 0.33 * hz))
        out = 0.4 + 0.12 * i

        def at(t, place=place, out=out, i=i):
            k = ramp(t, out, out + 2.2)
            return HATCH.lerp(place, k) + V((0, -3.0 * math.sin(math.pi * k), 0.25 * math.sin(3.4 * t + i)))

        shot.actor(bird, flyer(at, lambda t, i=i: -math.pi / 2 + 0.6 * math.sin(0.5 * i), seed=0.13 * i))
    dog = make_dog()
    ledge = V((1.5, FACE_Y - 0.75, 23.0))
    shot.actor(dog, turkey_actor(at=ledge, heading=-math.pi / 2, worry=lambda t: -0.7, look=lambda t: (0.0, 0.45 * ramp(t, 1.5, 3.0))))
    coo = make_colonel()
    shot.actor(coo, pecking_bird(tuple(ledge + V((-1.0, 0, 0))), -math.pi / 2, 0.5, busy=lambda t: 0.0, look=lambda t: -0.6))
    shot.camera(lambda t: V((2.0, -15 - 9 * ramp(t, 1.0, 6.5), 22.5 + 2.0 * ramp(t, 1.0, 6.5))), (0, FACE_Y, CLOCK_Z + 0.2), lens=32)
    shot.cut(0.0, 1.2, (5.5, -9.5, 24.0), ledge + V((-0.5, 0, 0.7)), lens=45)
    shot.caption(FILM_TITLE, 5.2, 8.5, y=-0.4, size=0.1, colour=RED, keep=True)


def shot_debrief(shot):
    """Back at the base: what the spies were actually stealing."""
    reveal, medal, perch_t = 8.0, 15.0, 18.6
    f1.base_set()
    fs.add_lighting((0.01, 0.012, 0.02, 1), 1.0, (0.1, 0.25, -1), 1.2, (0.7, 0.8, 1.0))
    agent = fs.make_agent()
    for i, (pos, facing) in enumerate((((-5.4, -2.1), math.pi / 2), ((5.4, -2.1), math.pi / 2))):
        shot.actor(fs.clone(agent), agent_actor(pos, facing, "type", 999.0, (0, 0), seed=i))
    card = glow_set(lambda g: g.box((2.9, 7.74, 3.6), (3.4, 0.04, 2.9), PAPER), "ScreenPoster", (0.95, 0.9, 0.75, 1), 1.6)
    notes = [fs.add_text(text, (2.9, 7.68, z), size, fs.flat_material("Sign_Ink", INK))
             for text, z, size in (("DECODED:", 4.7, 0.3), ("MON  tuna melt", 4.1, 0.26), ("TUE  tuna melt", 3.6, 0.26),
                                   ("WED  tuna melt", 3.1, 0.26), ("THU  soup (tuna)", 2.6, 0.26))]
    for obj in [card] + notes:
        for frame, size in ((1, 0.0), (shot.frame(reveal) - 1, 0.0), (shot.frame(reveal), 1.0)):
            obj.scale = (size, size, size)
            obj.keyframe_insert("scale", frame=max(frame, 1))
    dog = make_dog()

    def proud(pose, t):
        k = pulse(t, medal + 1.2, medal + 3.4, 0.25)
        pose["Wing1_R"] = tuple(a + (b - a) * k for a, b in zip(pose["Wing1_R"], (0.3, 0.2, -1.0)))
        pose["fold"] = pose.get("fold", 0.0) * (1 - k)
        add_turn(pose, "Body", pitch=0.15 * ramp(t, medal, medal + 0.6))
        return pose

    shot.actor(dog, turkey_actor(at=TABLE, heading=1.2, extra=proud, talk=[(11.0, 12.6), (21.0, 22.4)],
                                 worry=lambda t: -0.4 + 1.2 * pulse(t, reveal, 13.0) - 0.5 * ramp(t, medal, medal + 1),
                                 look=lambda t: 0.6 * pulse(t, 0.5, reveal) + 1.6 * pulse(t, perch_t, 24.0, 0.4)))
    star = glow_set(lambda g: g.ball((0, 0, 0), (0.05, 0.03, 0.05), PAPER), "Medal", (1.0, 0.8, 0.15, 1), 3.0)
    for frame, size in ((1, 0.0), (shot.frame(medal) - 1, 0.0), (shot.frame(medal), 1.0)):
        star.location = TABLE + V((0.12, 0.32, 0.68))
        star.scale = (size, size, size)
        star.keyframe_insert("scale", frame=max(frame, 1))
    pace = Path([(0, 1.2, 5.2), (reveal + 3.0, 1.2, 5.2), (medal - 1.0, 0.2, 1.7), (30, 0.2, 1.7)], facing=-math.pi / 2)

    def agent_act(pose, t):
        point = pulse(t, reveal - 0.6, reveal + 2.6, 0.3)
        pose = blend(pose, dict(pose, UpperArm_L=(0.2, 0, -0.2)), point)
        pin = pulse(t, medal - 0.6, medal + 0.8, 0.3)
        pose = blend(pose, dict(pose, UpperArm_R=(1.0, 0.2, 1.0), ForeArm_R=(0, 0.5, 0), Spine=(-0.25, 0, 0)), pin)
        add_turn(pose, "Head", pitch=-0.2 * pulse(t, 3.0, 6.5, 0.4), yaw=1.5 * ramp(t, perch_t + 1.2, perch_t + 2.4))
        return blend(pose, dict(pose, UpperArm_L=(0, 0, -1.3), UpperArm_R=(pose.get("UpperArm_R", (0, 0, 0))[0], 0, 1.3)), 1 - point - pin)

    shot.actor(agent, farmer_actor(pace, gait=lambda t: pace.distance(t) * 2.2, extra=agent_act))
    coo = make_colonel()
    head = lambda t: pace.at(t) + V((0, 0, 1.78))
    c_air = lambda t: V((0, 0, 5.4)).lerp(head(t), ramp(t, perch_t - 2.4, perch_t)) + V((2.5 * math.sin(math.pi * ramp(t, perch_t - 2.4, perch_t)), 0, 0))
    shot.actor(coo, then(flyer(c_air, 0.6), pecking_bird((0.2, 1.7, 1.78), -math.pi / 2, 0.5, busy=lambda t: 0.0, look=lambda t: 0.0), perch_t - 0.3))
    shot.label("AGENT COO\n(new recruit)", V((0.2, 1.7, 0)), perch_t + 1.0, 23.6, size=0.24, arrow=0.18, rise=2.75, character=True)
    shot.camera((0.6, -9.5, 3.2), (0.3, 1.5, 2.2), lens=28)
    shot.cut(1.0, 6.0, (-0.6, 1.2, 1.7), (1.2, 5.2, 1.65), lens=45)                       # the Agent reads
    shot.cut(reveal - 0.3, reveal + 3.0, (1.6, 1.0, 2.8), (2.9, 7.7, 3.6), lens=40)       # the lunch orders
    shot.cut(reveal + 3.0, 13.2, (1.7, -1.6, 1.4), TABLE + V((0, 0, 0.72)), lens=60)
    shot.cut(medal - 0.8, medal + 3.6, (1.9, -0.9, 1.5), TABLE + V((0.05, 0.3, 0.7)), lens=55)
    shot.cut(perch_t + 0.6, 24.1, (-1.6, -1.0, 1.75), (0.2, 1.7, 1.75), lens=50)          # he does not look up


def shot_stinger(shot):
    """Somewhere very cold, a telephone rings."""
    s = fs.Set()
    fs.add_ground(s, (0.86, 0.90, 0.96, 1))
    rng = random.Random(3)
    ice = (0.62, 0.80, 0.95, 1)
    for _ in range(26):
        x, y = rng.uniform(-26, 26), rng.uniform(4, 30)
        w, h = rng.uniform(1.5, 5), rng.uniform(1, 7)
        s.box((x, y, h / 2), (w, w * 0.8, h), ice, rng.uniform(0, 1.5), taper=(0.6, 0.6))
    for x, y in ((-5, 1.5), (6.5, 2.5), (-9, -1)):
        s.ball((x, y, 0.1), (1.6, 1.2, 0.35), (0.95, 0.97, 1.0, 1))
    stand = V((1.2, 0.2, 0))
    s.box(stand + V((0, 0, 0.45)), (0.7, 0.7, 0.9), ice, taper=(0.8, 0.8))
    s.box((-6.5, 3.5, 1.2), (0.1, 0.1, 2.4), PLANK)
    s.box((-6.5, 3.42, 2.1), (2.6, 0.06, 0.7), PAPER)
    s.build("Antarctica")
    fs.add_text("SOUTH POLE\n(branch office)", (-6.5, 3.36, 2.1), 0.24, fs.flat_material("Sign_Ink", INK))
    fs.add_lighting((0.10, 0.16, 0.36, 1), 1.0, (0.6, 0.3, -0.35), 2.6, (0.8, 0.9, 1.0))
    answer, turn = 6.0, 8.6
    ringer = fs.Set()
    ringer.box((0, 0, 0.06), (0.36, 0.24, 0.12), RED)
    ringer.box((0, 0, 0.17), (0.42, 0.08, 0.07), RED)
    phone = ringer.build("RedPhone")
    for frame in range(1, round(shot.seconds * FPS) + 2):
        t = shot.story((frame - 1) / FPS)
        ring = (math.sin(40 * t) if (t % 1.6) < 0.8 else 0.0) * (t < answer)
        phone.location = stand + V((0, 0, 0.9))
        phone.rotation_euler = (0.07 * ring, 0.07 * ring, 0.3)
        phone.keyframe_insert("rotation_euler", frame=frame)
    penguin = make_bird("penguin", 0.62, tail=0.2)
    tie = tm.Parts()
    for side in (-1, 1):
        tie.blob((0.47, 0.05 * side, 1.03), (0.02, 0.06, 0.04), RED, {"Body": 1.0})
    tie.to_object("BowTie", penguin, fs.paint_material())
    waddle = Path([(0, -4.5, -0.6), (1.0, -4.5, -0.6), (answer - 0.8, 0.45, 0.1), (30, 0.45, 0.1)], facing=0.2)

    def upright(pose, t):
        pose["tail_fold"] = 1.0
        add_turn(pose, "Body", pitch=0.55, roll=0.16 * math.sin(2 * math.pi * waddle.distance(t) / 0.45))
        add_turn(pose, "Neck1", pitch=-0.35)
        add_turn(pose, "Head", pitch=-0.2)
        pose["lift"] = pose.get("lift", 0.0) - 0.05
        k = ramp(t, answer - 0.3, answer + 0.3)                     # flipper to ear
        pose["Wing1_R"] = tuple(a + (b - a) * k for a, b in zip(pose["Wing1_R"], (0.6, 0.9, -0.9)))
        pose["fold"] = pose.get("fold", 0.0) * (1 - 0.5 * k)
        return pose

    shot.actor(penguin, turkey_actor(waddle, extra=upright, tiptoe=True, worry=lambda t: -1.0 * ramp(t, turn, turn + 0.6),
                                     look=lambda t: -1.5 * ramp(t, turn, turn + 1.0), talk=[(answer + 0.6, answer + 1.6)]))
    shot.camera((2.5, -9.0, 1.5), (-0.5, 0.5, 0.9), lens=32)
    shot.cut(0.0, 2.2, (2.6, -2.0, 1.1), stand + V((0, 0, 0.95)), lens=55)                # the phone
    shot.cut(answer - 0.4, turn, (2.6, -2.6, 0.8), (0.5, 0.1, 0.75), lens=50)
    shot.cut(turn, 12.1, lambda t: V((0.5, -2.9 + 0.5 * ramp(t, turn, 12), 0.85)), (0.5, 0.1, 0.85), lens=60)
    shot.caption("DOG WILL RETURN", turn + 1.4, 13, y=-0.38, size=0.09, colour=YELLOW, keep=True)


def shot_credits(shot):
    fs.add_lighting((0, 0, 0, 1), 0.0, (0, 0, -1), 0.0)
    cam = shot.camera((0, -10, 1), (0, 0, 1))
    lines = [  # (text, size, gap above, colour)
        ("SECRET AGENT TURKEY 2", 0.08, 0.0, YELLOW), (FILM_TITLE, 0.13, 0.16, RED),
        ("Directed by", 0.05, 0.36, PAPER), (f1.DIRECTOR.upper(), 0.1, 0.13, RED),
        ("Starring", 0.05, 0.36, PAPER),
        ("DOG  .....  a pigeon (briefly)", 0.06, 0.12, PAPER),
        ("COLONEL COO  .....  a pigeon (professionally)", 0.06, 0.1, PAPER),
        ("STOOL  .....  will talk for crumbs", 0.06, 0.1, PAPER),
        ("VOLKOV  .....  hates stairs", 0.06, 0.1, PAPER),
        ("PETROV  .....  loves pigeons", 0.06, 0.1, PAPER),
        ("THE AGENT  .....  wanted a quiet week", 0.06, 0.1, PAPER),
        ("THE DINOSAUR  .....  did its own stunt", 0.06, 0.1, PAPER),
        ("No pigeons were bribed\nin the making of this film.\n(They were paid in corn.)", 0.045, 0.4, CYAN),
        ("Made with Claude", 0.08, 0.46, YELLOW),
        ("THE END", 0.16, 0.5, RED),
    ]
    roll = link(bpy.data.objects.new("CreditsRoll", None))
    roll.parent = cam
    y = 0.0
    for text, size, gap, colour in lines:
        y -= gap
        holder = link(bpy.data.objects.new("CreditLine", None))
        holder.parent = roll
        holder.location = (0, y, 0)
        shot._text(text, size, colour, holder)
    bottom, top, hold = -0.75, -y, 3.5
    for frame, t in shot.frames():
        k = min(max(t / (shot.seconds - hold), 0.0), 1.0)
        roll.location = (0, bottom + (top - bottom) * k, -2.0)
        roll.keyframe_insert("location", frame=frame)
    shot.caption("(for now)", shot.seconds - 2.6, shot.seconds, y=-0.16, x=0.5, size=0.05, colour=CYAN, keep=True)


# SHOTS-TABLE-START
SHOTS = [  # (name, film seconds, builder, story window or None)
    ("cold_open", 22, shot_cold_open, None),
    ("title", 6, shot_title, None),
    ("briefing", 30, shot_briefing, None),
    ("gadgets", 20, shot_gadgets, None),
    ("arrival", 24, shot_arrival, None),
    ("city_awe", 16, shot_city_awe, None),
    ("park_wide", 14, shot_park_wide, None),
    ("undercover_1", 22, shot_undercover_1, None),
    ("undercover_2", 22, shot_undercover_2, None),
    ("spies_bench", 22, shot_spies_bench, None),
    ("rain", 22, shot_rain, None),
    ("flock_attack", 12, shot_flock_attack, None),
    ("chase_rooftops", 18, shot_chase_rooftops, None),
    ("chase_clothesline", 16, shot_chase_clothesline, None),
    ("chase_street", 20, shot_chase_street, None),
    ("chase_subway", 22, shot_chase_subway, None),
    ("aerial_city", 8, shot_aerial_city, None),
    ("chase_fountain", 18, shot_chase_fountain, None),
    ("chase_construction", 20, shot_chase_construction, None),
    ("chase_museum", 22, shot_chase_museum, None),
    ("chase_billboard", 16, shot_chase_billboard, None),
    ("tower_climb", 16, shot_tower_climb, None),
    ("tower_room", 28, shot_tower_room, None),
    ("corn_gambit", 24, shot_corn_gambit, None),
    ("tower_bell", 8, shot_tower_bell, None),
    ("heart", 8, shot_heart, None),
    ("debrief", 24, shot_debrief, None),
    ("stinger", 12, shot_stinger, None),
    ("credits", 28, shot_credits, None),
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
    name, seconds, builder, window = SHOTS[index]
    f1.clear_everything()
    f1.CAPTIONS = "characters"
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
    shot = Shot(name, seconds, window)
    builder(shot)
    shot.finish()
    f1.cartoon_look()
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
    track = os.path.join(os.path.dirname(os.path.abspath(folder)), "audio", "soundtrack2.wav")
    if os.path.isfile(track):
        editor = scene.sequence_editor_create()
        strips = getattr(editor, "strips", None) or editor.sequences
        strip = strips.new_sound("Soundtrack", track, 1, 1 - round(shot_start(index) * FPS))
        strip.sound.filepath = "//../audio/soundtrack2.wav"
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                space = area.spaces[0]
                space.shading.type = "MATERIAL"
                space.shading.use_scene_lights = True
                space.shading.use_scene_world = True
                space.region_3d.view_perspective = "CAMERA"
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
