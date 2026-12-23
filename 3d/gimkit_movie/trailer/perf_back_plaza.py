"""Trailer performances: T07_backstage, T08_clock_out. One act_<shot>(T) per shot returns {actor: Act}; T is the shot length in seconds and
positions are set-local. Optional fx_<shot>(c, T) runs after the shot is keyed, for things the actors move (c.H = the set's
handles, c.HUM / c.GIM = the cast, c.ST = the stage; key with c.ST.key or keyframe_insert at c.ST.fr(t)).
The Act API (go / pose / look / eyes / expr / blink / calm / do / after) is documented on gk_anim.Act."""
import math
from gk_anim import Act
import gk_life as life
pi = math.pi; N, E, W, So = pi / 2, 0.0, pi, -pi / 2
KG = ("JackGim", "WilliamGim", "EmmaGim")


# ---- T07_backstage: they are gims now, tiny in an enormous prop store
def act_T07_backstage(T): return {"JackGim": Act(0.0, 8.2, N).go(0.5, 2.2, 0.0, 9.2, "sneak").look(0.4, T, 0.0, 0.5), "WilliamGim": Act(-1.3, 8.0, N - 0.2).look(0.6, T, 0.5, 0.5), "EmmaGim": Act(1.3, 8.1, N + 0.2).look(0.9, T, -0.5, 0.5)}


# ---- T08_clock_out: the town at dusk, gims heading home, counter readable
def act_T08_clock_out(T):
    w = lambda x, y, dx, yaw=E, dy=0.0: Act(x, y, yaw).go(0, T, x + dx, y + dy, "walk")
    return {"ChefByte": w(2.9, -1.75, -1.9, W, 0.1), "Dot": w(4.0, -1.0, -1.7, W), "Sprocket": w(-1.1, 2.3, -0.9, W), "Mama": w(5.4, -1.9, 3.0), "Pops": w(6.3, -1.0, 3.0), "MayorPip": Act(1.9, 3.5, So - 0.5).look(1, T, 0.4),
            "Coinz": w(6.6, 1.3, -3.6, W), "Astro": w(8.6, -0.3, 3.8), "Pumpkin": w(9.8, 0.7, 3.6), "Towngim1": w(12.8, -0.8, 3.4), "Towngim5": w(14.0, 1.5, -3.0, W), "Towngim9": w(17.0, 0.3, 3.0)}
