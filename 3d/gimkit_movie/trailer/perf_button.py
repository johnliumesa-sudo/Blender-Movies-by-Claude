"""Trailer performances: T03_button_face, T04_press. One act_<shot>(T) per shot returns {actor: Act}; T is the shot length in seconds and
positions are set-local. Optional fx_<shot>(c, T) runs after the shot is keyed, for things the actors move (c.H = the set's
handles, c.HUM / c.GIM = the cast, c.ST = the stage; key with c.ST.key or keyframe_insert at c.ST.fr(t)).
The Act API (go / pose / look / eyes / expr / blink / calm / do / after) is documented on gk_anim.Act."""
import math
from gk_anim import Act
import gk_life as life
pi = math.pi; N, E, W, So = pi / 2, 0.0, pi, -pi / 2
KG = ("JackGim", "WilliamGim", "EmmaGim")


# ---- T03_button_face: push in on Jack, cyan LINK light, clock at 8:41
def act_T03_button_face(T): return {"Jack": Act(4.93, 3.2, N, "stand").look(0, T, 0.0, -0.12)}


# ---- T04_press: insert: the hand goes to the button
def act_T04_press(T): return {"Jack": Act(5.05, 3.12, N, "stand").pose(0.5, "reach")}
