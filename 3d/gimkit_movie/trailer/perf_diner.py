"""Trailer performances: T10_booth, T11_shakes. One act_<shot>(T) per shot returns {actor: Act}; T is the shot length in seconds and
positions are set-local. Optional fx_<shot>(c, T) runs after the shot is keyed, for things the actors move (c.H = the set's
handles, c.HUM / c.GIM = the cast, c.ST = the stage; key with c.ST.key or keyframe_insert at c.ST.fr(t)).
The Act API (go / pose / look / eyes / expr / blink / calm / do / after) is documented on gk_anim.Act."""
import math
from gk_anim import Act
import gk_life as life
pi = math.pi; N, E, W, So = pi / 2, 0.0, pi, -pi / 2
KG = ("JackGim", "WilliamGim", "EmmaGim")


# ---- T10_booth: diner booth, everyone jumps
def act_T10_booth(T): return {"JackGim": Act(4.3, 1.05, 0.25, "sit_cheer", z=0.22).hop(0.3, 0.18), "WilliamGim": Act(6.12, 1.05, W - 0.25, "sit", z=0.22), "Dot": Act(5.22, 0.42, N, "happy", z=0.22).hop(0.55, 0.2)}


# ---- T11_shakes: tight on Dot and Emma laughing over the shakes
def act_T11_shakes(T): return {"Dot": Act(5.22, 0.42, N, "cheer", z=0.22).hop(0.25, 0.15), "EmmaGim": Act(6.06, 0.72, N + 0.25, "happy", z=0.22).hop(0.5, 0.15)}
