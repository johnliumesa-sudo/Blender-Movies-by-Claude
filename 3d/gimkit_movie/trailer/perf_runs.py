"""Trailer performances: T09_chase, T15_dot_runs, T16_kids_run. One act_<shot>(T) per shot returns {actor: Act}; T is the shot length in seconds and
positions are set-local. Optional fx_<shot>(c, T) runs after the shot is keyed, for things the actors move (c.H = the set's
handles, c.HUM / c.GIM = the cast, c.ST = the stage; key with c.ST.key or keyframe_insert at c.ST.fr(t)).
The Act API (go / pose / look / eyes / expr / blink / calm / do / after) is documented on gk_anim.Act."""
import math
from gk_anim import Act
import gk_life as life
pi = math.pi; N, E, W, So = pi / 2, 0.0, pi, -pi / 2
KG = ("JackGim", "WilliamGim", "EmmaGim")


# ---- T09_chase: camera flies backwards; the three sprint at the lens
def act_T09_chase(T):
    return {"JackGim": Act(2.3, -1.55, W).go(0, T, -3.0, -1.75, "run"), "EmmaGim": Act(3.3, -2.35, W).go(0, T, -1.8, -2.45, "run"), "WilliamGim": Act(4.3, -1.75, W).go(0, T, -1.0, -1.6, "run").hop(1.2, 0.3), "ChefByte": Act(-0.9, 2.2, So - 0.5, "startle").hop(0.6, 0.25),
            "Pops": Act(2.6, 1.9, So - 0.3, "stand").look(0.3, T, -0.6), "Mama": Act(6.5, 0.6, W, "stand")}


# ---- T15_dot_runs: Dot runs at the lens, the fog surging behind
def act_T15_dot_runs(T): return {"Dot": Act(35.6, 0.1, W).go(0, T, 30.6, -0.35, "run")}


# ---- T16_kids_run: three abreast, flat out
def act_T16_kids_run(T): return {"JackGim": Act(31.4, 0.3, W).go(0, T, 28.4, 0.1, "run"), "EmmaGim": Act(32.2, 1.25, W).go(0, T, 29.3, 1.05, "run"), "WilliamGim": Act(32.6, -0.8, W).go(0, T, 29.8, -0.95, "run")}
