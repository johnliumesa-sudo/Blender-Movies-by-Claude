"""T12 as real Gimkit Classic (allnighter/GAMES.md, "Gimkit Classic"): Classic is a question screen plus a shop, cash in $.
dress(c, f0, f1, t_answer) turns the arena's board into a Classic question screen for the T12 frames:
  - the question "WHICH PLANET HAS RINGS?" across the top, the player's cash ($) in the corner,
  - four coloured answer tiles (2 x 2: A red, B blue, C yellow, D green) with the answers on them,
  - at t_answer the right tile (B, Saturn) flares, the others dim, and a "+$100" pop rises off it; the cash ticks up,
  - a small upgrade-shop panel beside the screen listing Classic's four real upgrades (Money Per Question, Streak Bonus,
    Multiplier, Insurance) with tier pips; no prices (GAMES.md marks prices unconfirmed).
The invented parts of the arena set are hidden for the shot: the floor answer pads and their letters, the energy-bolt
pickups and the old upgrade booth. No Gimkit logos or copied art: plain shapes and text only."""
import math
import gk_sets as gs
from gk_cast import prim

TILES = (("A", "MARS", (0.90, 0.22, 0.22)), ("B", "SATURN", (0.22, 0.45, 0.95)), ("C", "VENUS", (0.98, 0.75, 0.15)), ("D", "EARTH", (0.25, 0.72, 0.35)))
RIGHT = 1
UPGRADES = ("MONEY PER QUESTION", "STREAK BONUS", "MULTIPLIER", "INSURANCE")


def _key_scale(o, f, v):
    o.scale = v; o.keyframe_insert("scale", frame=f)


def _show(o, f0, f1, a=None, b=None):
    """Visible only from a to b (frames, default the whole shot); zero scale everywhere else on the timeline."""
    sc = tuple(o.scale); a = f0 if a is None else a; b = f1 if b is None else b
    for f, v in ((f0 - 13, (0, 0, 0)), (a - 1, (0, 0, 0)), (a, sc), (b, sc), (b + 1, (0, 0, 0))): _key_scale(o, max(1, f), v)
    if a <= f0 - 13: _key_scale(o, max(1, f0 - 13), sc)


def _hide_in_shot(o, f0, f1):
    sc = tuple(o.scale)
    for f, v in ((f0 - 14, sc), (f0 - 13, (0, 0, 0)), (f1 + 12, (0, 0, 0)), (f1 + 13, sc)): _key_scale(o, max(1, f), v)


def _emis(m, f, e):
    b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Strength"].default_value = e; b.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)


def dress(c, f0, f1, t_answer):
    import bpy
    H = c.H; R = H["panel"].parent; fa = f0 + int(round(t_answer * 24)); y = 5.53
    # the invented bits of the arena: floor pads + letters (all at y 2.6, low), bolts, the old booth
    for o in list(R.children):
        n = o.name.split(".")[0]
        if (abs(o.location.y - 2.6) < 0.05 and o.location.z < 0.4) or n == "Bolt" or n == "Shop": _hide_in_shot(o, f0, f1)
    H["q_sub"].data.body = ""
    q = H["q_text"]; q.location = (0, 5.55, 3.98); q.data.size = 0.27
    def tx(s, x, z, size, col, e=2.6, a=None, b=None, parent=R):
        o = gs.text(s, (x, y - 0.012, z), size, parent, gs.glow(col, e) if e else gs.mat(col, 0.5), rot=(math.pi / 2, 0, 0)); _show(o, f0, f1, a, b); return o
    tx("$ 1,250", 2.45, 4.3, 0.2, (0.55, 1.0, 0.55), 3.0, f0, fa + 5); tx("$ 1,350", 2.45, 4.3, 0.2, (0.55, 1.0, 0.55), 3.5, fa + 6, f1)
    for i, (L, ans, col) in enumerate(TILES):
        x = -1.55 if i % 2 == 0 else 1.55; z = 3.3 if i < 2 else 2.62
        m = gs.glow(col, 1.6).copy(); t = prim("cube", (1.45, 0.025, 0.3), (x, y + 0.03, z), m, R, bevel=0.05); _show(t, f0, f1)
        _emis(m, f0, 1.6); _emis(m, fa, 1.6); _emis(m, fa + 4, 7.0 if i == RIGHT else 0.25)
        dark = i == 2; tc = (0.12, 0.1, 0.05) if dark else (1, 1, 1)
        tx(L, x - 1.15, z, 0.24, tc, 0 if dark else 3.0); tx(ans, x + 0.12, z, 0.3, tc, 0 if dark else 3.0)
    # the cash pop: rises and fades off tile B
    pop = tx("+$100", 2.2, 3.3, 0.42, (0.55, 1.0, 0.45), 5.0, fa, min(f1, fa + 30))
    pop.location.y = y - 0.25
    for f, z, s in ((fa, 3.3, 0.4), (fa + 4, 3.5, 1.15), (fa + 8, 3.55, 1.0), (min(f1, fa + 30), 3.62, 1.0)):
        pop.location.z = z; pop.keyframe_insert("location", index=2, frame=f); pop.scale = (s, s, s); pop.keyframe_insert("scale", frame=f)
    # a small upgrade-shop panel, standing to the right of the screen and turned toward the players
    sh = bpy.data.objects.new("ClassicShop", None); c.S.collection.objects.link(sh); sh.parent = R; sh.location = (4.55, 4.9, 0); sh.rotation_euler = (0, 0, 0.45)
    bd = prim("cube", (0.95, 0.05, 0.85), (0, 0.05, 1.75), gs.mat((0.36, 0.22, 0.55), 0.5), sh, bevel=0.04); _show(bd, f0, f1)
    for sx in (-0.7, 0.7): p = prim("cyl", (0.05, 0.05, 0.45), (sx, 0.08, 0.45), gs.MAT["iron"], sh); _show(p, f0, f1)
    def stx(s, x, z, size, col, e=2.4):
        o = gs.text(s, (x, -0.01, z), size, sh, gs.glow(col, e), rot=(math.pi / 2, 0, 0), align="LEFT" if x < 0 else "CENTER"); _show(o, f0, f1); return o
    stx("SHOP", 0, 2.42, 0.2, (1.0, 0.85, 0.35), 3.0)
    for k, u in enumerate(UPGRADES):
        z = 2.12 - k * 0.32; stx(u, -0.85, z, 0.1, (1, 1, 1))
        for j in range(10):                                           # ten tiers each; the first few already bought
            pip = prim("cube", (0.028, 0.01, 0.045), (0.3 + j * 0.06, -0.01, z - 0.12), gs.glow((0.55, 1.0, 0.55) if j < (3, 2, 1, 1)[k] else (0.35, 0.3, 0.45), 2.0 if j < (3, 2, 1, 1)[k] else 0.3), sh); _show(pip, f0, f1)
    gs.area(sh, (0, -1.2, 2.2), 1.2, 60, (0.8, 0.7, 1.0), rot=(1.2, 0, 0), name="T12_ShopGlow")
