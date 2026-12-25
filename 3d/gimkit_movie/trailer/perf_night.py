"""Trailer performances: T14_dot_sees, T17_fogged, T18_stand, T19_quiet. One act_<shot>(T) per shot returns {actor: Act}; T is the shot length in seconds and
positions are set-local. Optional fx_<shot>(c, T) runs after the shot is keyed, for things the actors move (c.H = the set's
handles, c.HUM / c.GIM = the cast, c.ST = the stage; key with c.ST.key or keyframe_insert at c.ST.fr(t)).
The Act API (go / pose / look / eyes / expr / blink / calm / do / after) is documented on gk_anim.Act."""
import math
from gk_anim import Act
import gk_life as life
pi = math.pi; N, E, W, So = pi / 2, 0.0, pi, -pi / 2
KG = ("JackGim", "WilliamGim", "EmmaGim")


# ---- T14_dot_sees: close on Dot looking up
def act_T14_dot_sees(T): return {"Dot": Act(35.0, -0.1, So - 0.62, "scared").look(0, T, 0.6, 0.35)}


# ---- T17_fogged: purple eyes come out of the smoke
def act_T17_fogged(T): return {"Fogged1": Act(35.6, 0.1, W + 0.12, "stand").go(0, T, 35.1, 0.05, "sneak")}


# ---- T18_stand: the three turn and hold their ground, warm town behind
def act_T18_stand(T): return {"JackGim": Act(29.8, 0.1, 0.0, "stand").look(0, T, 0, 0.45), "WilliamGim": Act(29.1, 1.15, -0.25, "scared").look(0, T, -0.2, 0.45), "EmmaGim": Act(29.2, -0.98, 0.25, "angry").look(0, T, 0.2, 0.45)}


# ---- T19_quiet: still, silent: Dot alone under the day counter
def act_T19_quiet(T): return {"Dot": Act(0.95, 3.55, N + 0.2, "sad").look(0, T, 0.1, 0.45)}
