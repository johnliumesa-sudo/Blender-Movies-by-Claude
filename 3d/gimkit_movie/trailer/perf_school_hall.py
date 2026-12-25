"""Trailer performances: T01_school, T02_lab_door. One act_<shot>(T) per shot returns {actor: Act}; T is the shot length in seconds and
positions are set-local. Optional fx_<shot>(c, T) runs after the shot is keyed, for things the actors move (c.H = the set's
handles, c.HUM / c.GIM = the cast, c.ST = the stage; key with c.ST.key or keyframe_insert at c.ST.fr(t)).
The Act API (go / pose / look / eyes / expr / blink / calm / do / after) is documented on gk_anim.Act."""
import math
from gk_anim import Act
import gk_life as life
pi = math.pi; N, E, W, So = pi / 2, 0.0, pi, -pi / 2
KG = ("JackGim", "WilliamGim", "EmmaGim")


# ---- T01_school: slow push past the notice board; three kids walk to school
def act_T01_school(T): return {"Jack": Act(-1.0, -9.6, N).go(0, T, -0.8, -5.4, "walk"), "William": Act(0.3, -10.6, N).go(0, T, 0.35, -5.9, "walk"), "Emma": Act(1.35, -8.6, N).go(0, T, 1.1, -4.6, "walk")}


# ---- T02_lab_door: creep along the lockers to the KEEP OUT door
def act_T02_lab_door(T): return {"Jack": Act(24.55, 2.85, N, "point"), "Emma": Act(23.55, 2.35, N - 0.75, "stand").look(0, T, -0.4), "William": Act(25.45, 2.45, W - 0.45, "stand").look(1.0, T, 0.3)}
