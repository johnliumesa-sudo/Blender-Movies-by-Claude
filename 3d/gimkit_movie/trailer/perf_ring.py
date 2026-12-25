"""Trailer performances: T05_ring_wakes, T06_faces. One act_<shot>(T) per shot returns {actor: Act}; T is the shot length in seconds and
positions are set-local. Optional fx_<shot>(c, T) runs after the shot is keyed, for things the actors move (c.H = the set's
handles, c.HUM / c.GIM = the cast, c.ST = the stage; key with c.ST.key or keyframe_insert at c.ST.fr(t)).
The Act API (go / pose / look / eyes / expr / blink / calm / do / after) is documented on gk_anim.Act."""
import math
from gk_anim import Act
import gk_life as life
pi = math.pi; N, E, W, So = pi / 2, 0.0, pi, -pi / 2
KG = ("JackGim", "WilliamGim", "EmmaGim")


# ---- T05_ring_wakes: the ring ignites at 0.9 s; three silhouettes
def act_T05_ring_wakes(T): return {"Jack": Act(5.0, 3.12, N, "stand").pose(0.9, "startle").pose(1.6, "scared"), "William": Act(4.0, 2.95, N - 0.2, "stand").pose(1.05, "startle").pose(1.8, "scared"), "Emma": Act(6.0, 2.9, N + 0.2, "stand").pose(1.15, "startle").pose(1.9, "stand")}


# ---- T06_faces: reverse: the light on their faces, then the pull
def act_T06_faces(T): return {"Jack": Act(5.0, 2.75, N, "stand").pose(1.5, "startle"), "William": Act(4.15, 2.35, N - 0.15, "stand").pose(1.7, "startle"), "Emma": Act(5.85, 2.3, N + 0.15, "lean").pose(1.6, "startle")}
