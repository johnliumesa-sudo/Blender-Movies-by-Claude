"""Adapter: the new character models (models/gims, models/human_topo, models/pets, models/golem)
behind the old staging interface (gk_cast.build_gims / build_humans, gk_assets.make_pet / make_golem).
Imported at the end of gk_cast; set GK_OLD=1 in the environment to fall back to the old models."""
import os, sys, math
import bpy
from mathutils import Vector

M = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "models")
for d in ("gims", "human_topo", "pets", "golem"):
    p = os.path.abspath(os.path.join(M, d))
    if p not in sys.path: sys.path.append(p)


def _load(modname, path):
    import importlib.util
    spec = importlib.util.spec_from_file_location(modname, path); m = importlib.util.module_from_spec(spec)
    sys.modules[modname] = m; spec.loader.exec_module(m); return m

_mods = {}
def mod(key):
    """The four model packages each have a model.py; load them under distinct names."""
    if key not in _mods:
        _mods[key] = _load("gkm_" + key, os.path.abspath(os.path.join(M, key, "model.py")))
    return _mods[key]


def hexc(c):
    if isinstance(c, str): return c
    return "#%02x%02x%02x" % tuple(int(max(0, min(1, x)) * 255 + 0.5) for x in c[:3])

# ------------------------------------------------------------------ gims
SHOW = {"JackGim", "WilliamGim", "EmmaGim", "ChefByte", "NanaGloop", "Sprocket", "MayorPip", "Dot", "CaptainFlag", "Glitch"}
KIND = {"cap": "cap", "toque": "toque", "tophat": "top_hat", "glasses": "glasses", "bowtie": "bow_tie", "bun": "hair_bun", "cape": "cape",
        "headphones": "headphones", "hood": "hood", "hair_tufts": "hair_messy", "hair_cap": "hair_neat", "ponytail": "hair_ponytail",
        "toolbelt": "tool_belt", "visor": "visor", "scarf": "knit_scarf", "medal": "sticker", "beanie": "cap", "helmet": "cap",
        "brim_hat": "top_hat", "grad_cap": "top_hat", "santa": "cap", "headset": "headphones", "star": "sticker", "satchel": "tool_belt"}
COLOURED = {"cap", "top_hat", "glasses", "bow_tie", "cape", "headphones", "hood", "hair_messy", "hair_neat", "hair_ponytail", "visor", "knit_scarf", "headband"}


def _acc_from_old(acc):
    out, seen = [], set()
    for a in acc:
        fn, args = a, ()
        if getattr(a, "__name__", "") == "<lambda>" and a.__closure__:
            cells = dict(zip(a.__code__.co_freevars, (c.cell_contents for c in a.__closure__)))
            fn, args = cells.get("fn", a), tuple(cells.get("a", ()))
        name = getattr(fn, "__name__", "")
        if name == "band":
            z = args[1] if len(args) > 1 else 0.2
            kind = "headband" if z > 0 else "knit_scarf"
        else:
            kind = KIND.get(name)
        if not kind: continue
        if kind in seen and kind not in ("sticker",): continue
        seen.add(kind); d = {"kind": kind}
        if kind in COLOURED and args and isinstance(args[0], tuple): d["color"] = hexc(args[0])
        if kind == "glasses": d["metallic"] = False
        out.append(d)
    hats = [d for d in out if d["kind"] in ("cap", "top_hat", "toque")]
    for d in hats[1:]: out.remove(d)                            # one hat per head
    return out


def gim_spec(n, col, acc, kw):
    g = mod("gims")
    if n in SHOW:
        sp = dict(g.SHOWCASE[n])
    elif n.startswith("Fogged"):
        sp = dict(g.SHOWCASE["Fogged"]); sp["body"] = hexc(col)
        sp["accessories"] = [d for d in _acc_from_old(acc)]
        sp["brows"] = {"angle": 0.36, "gap": 0.014, "thick": 0.024, "length": 0.105}
    else:
        sp = {"body": hexc(col), "accessories": _acc_from_old(acc)}
        if kw.get("brows"): sp["brows"] = {"angle": 0.36, "gap": 0.014, "thick": 0.024, "length": 0.105}
    sp["scale"] = (kw.get("sc") or sp.get("scale") or 1.0) * GSCALE           # GSCALE: gims slightly smaller so a row of them never interpenetrates
    sp["name"] = n
    return sp


def build_gims(specs, park=(0, -400, 0)):
    g = mod("gims"); out = {}
    for n, c, acc, *kw in specs:
        kw = kw[0] if kw else {}
        try:
            h = g.build_gim(gim_spec(n, c, acc, kw))
        except Exception as e:                                  # an accessory that does not fit: plain gim
            print("gim fallback", n, e, flush=True)
            h = g.build_gim({"name": n, "body": hexc(c)})
        h.root.location = park; h.reset()
        out[n] = dict(kind="gim2", root=h.root, g=h, x0=0, sc=h.root.scale[0])
    return out

# ------------------------------------------------------------------ humans
SK = dict(a="#f6cfb0", b="#dfb294", c="#b98a63", d="#7d5640")
HAIR = dict(brown="#7d5642", black="#22201f", blond="#c9a55a", red="#a3502b", grey="#9a9a9c", dark="#3b2a1f")
GSCALE = float(os.environ.get("GK_GSCALE", "0.82"))
H_OLD = 1.0   # set by calibrate(): world height of an old sc=1.0 human


def _kid(height, skin, hair, style, top, bottom, shoes, acc=(), build=1.0, **extra):
    sp = {"height": height, "build": build, "skin": SK[skin],
          "hair": {"style": style, "color": HAIR.get(hair, hair)}, "top": top, "bottom": bottom,
          "shoes": dict({"type": "sneakers", "sole": "#ecece9", "lace": "#f0f0ee", "sock": "#e8e8e8"}, **shoes),
          "accessories": list(acc)}
    sp.update(extra); return sp


def human_specs():
    ht = mod("human_topo")
    S = {"Jack": dict(ht.JACK), "William": dict(ht.WILLIAM)}
    S["William"]["top"] = {"type": "tee", "color": "#253260", "trim": "#1f2a52"}
    S["William"]["bottom"] = {"type": "trousers", "color": "#c2ae80", "cuff": "plain"}
    S["Emma"] = _kid(1.50, "a", "#73452a", "ponytail", {"type": "hoodie", "color": "#c8383a", "trim": "#f2f0ea", "zip": False, "hood": 0.0},
                     {"type": "jeans", "color": "#1f2a44", "cuff_color": "#2f3b58"}, {"color": "#f2f2f0", "accent": "#c8383a"},
                     face={"eye_size": 1.06, "nose": 0.85, "jaw": 0.92}, eyes={"iris": "#3d6b4a"})
    S["Tyler"] = _kid(1.60, "a", "#7f5530", "spiky", {"type": "tee", "color": "#253260", "trim": "#d0d0d0"},
                      {"type": "jeans", "color": "#59643f"}, {"color": "#8c8c8c", "accent": "#202020"}, build=1.15)
    S["Lily"] = _kid(1.22, "a", "#7d5642", "ponytail", {"type": "tee", "color": "#ffd040", "trim": "#e8b830"},
                     {"type": "jeans", "color": "#4d73b3"}, {"color": "#f06aa0", "accent": "#ffffff"}, face={"eye_size": 1.1, "nose": 0.8})
    S["MsOrtiz"] = _kid(1.66, "c", "#4c3320", "bun", {"type": "sweater", "color": "#f2f2f2", "trim": "#e0e0e0"},
                        {"type": "trousers", "color": "#2e2e33"}, {"color": "#1a1a1a", "sole": "#222222", "accent": "#1a1a1a"},
                        acc=[{"type": "glasses", "color": "#2a6e66"}], face={"eye_size": 0.92})
    S["Mom"] = _kid(1.64, "a", "#7d5642", "ponytail", {"type": "tee", "color": "#4fb3b3", "trim": "#3f9a9a"},
                    {"type": "trousers", "color": "#4fb3b3"}, {"color": "#f2f2f2"}, face={"eye_size": 0.92})
    S["Principal"] = _kid(1.74, "d", "grey", "short", {"type": "sweater", "color": "#2f3447", "trim": "#23283a"},
                          {"type": "trousers", "color": "#2f3447"}, {"color": "#1a1414", "sole": "#1a1a1a", "accent": "#1a1414"},
                          acc=[{"type": "glasses", "color": "#151515"}], build=1.15, face={"eye_size": 0.88})
    S["Janitor"] = _kid(1.70, "b", "grey", "short", {"type": "sweater", "color": "#5a7366", "trim": "#4a6356"},
                        {"type": "trousers", "color": "#5a7366"}, {"color": "#3f3226", "accent": "#3f3226"}, build=1.1, face={"eye_size": 0.9})
    tops = ["#4cb36a", "#f299bf", "#f08c26", "#9966cc", "#4dbfbf", "#f2d94d", "#80bf59", "#e6e6eb", "#f06666", "#4d80e6", "#fafafa", "#8c4db3"]
    styles = ["short", "ponytail", "spiky", "bun", "short", "spiky", "ponytail", "short", "ponytail", "spiky", "bun", "short"]
    skins = "dacbadcbcada"; hairs = ["black", "blond", "dark", "black", "red", "black", "dark", "black", "dark", "blond", "black", "dark"]
    for i in range(12):
        S["Student%d" % (i + 1)] = _kid(1.40 + 0.03 * (i % 5), skins[i], hairs[i], styles[i],
                                        {"type": ("tee", "hoodie", "sweater")[i % 3], "color": tops[i], "trim": tops[i], "zip": False},
                                        {"type": ("jeans", "trousers", "jeans")[i % 3], "color": ("#33405c", "#5c5547", "#3d4a63")[i % 3]},
                                        {"color": ("#f0f0f0", "#333333")[i % 2]}, detail="extra")
    return S


def calibrate():
    """World height of the old human rig at sc=1, so new humans keep the size the sets were built for."""
    global H_OLD
    import gk_cast as gc, gk_assets as gk
    sp, sc = gc.HUMANS["Jack"]
    import ice_kit as K
    H_OLD = 1.85                                               # old rig: head top at ~1.66 + hair, measured below if possible
    return H_OLD


OLD_SC = {"Jack": 0.72, "William": 0.69, "Emma": 0.72, "Tyler": 0.78, "MsOrtiz": 0.88, "Lily": 0.56, "Mom": 0.9, "Principal": 0.93, "Janitor": 0.9}
WORLD_SCALE = float(os.environ.get("GK_HSCALE", "0.88"))     # new metres -> set units (calibrated against the old Jack)


def build_humans(names, park=(0, -400, 0)):
    ht = mod("human_topo"); S = human_specs(); out = {}
    for n in names:
        sp = S.get(n)
        if sp is None: raise KeyError(n)
        c = ht.build_human(sp, name=n)
        arm = c["armature"]; arm.location = park; arm.scale = (WORLD_SCALE,) * 3
        out[n] = dict(kind="rig", root=arm, x0=0, sc=OLD_SC.get(n, 0.7), face=c["face"], new=True, h=c)   # h: the whole human (meshes, parts, body)
    return out

# ------------------------------------------------------------------ pets and golem
def make_pet(name, x0, y, kind):
    p = mod("pets").build_pet(kind, location=(x0, y, 0), scale=1.0)
    arm = p["armature"]; arm.name = name
    return dict(kind="pet2", root=arm, pet=p, x0=x0, sc=1.0)


def make_golem(x0, y, sc=1.9):
    g = mod("golem").build_golem(location=(x0, y, 0), scale=1.0, name="Golem")
    arm = g["armature"] if isinstance(g, dict) else g.armature
    arm.scale = (sc * 0.62,) * 3
    return dict(kind="rig", root=arm, x0=x0, sc=sc, golem=True, g=g)


def install():
    if os.environ.get("GK_OLD") == "1": return
    import gk_cast as gc, gk_assets as gk
    gc.build_gims = build_gims; gc.build_humans = build_humans
    gk.make_pet = make_pet; gk.make_golem = make_golem
