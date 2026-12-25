"""Trailer performances: T12_arena. One act_<shot>(T) per shot returns {actor: Act}; T is the shot length in seconds and
positions are set-local. Optional fx_<shot>(c, T) runs after the shot is keyed, for things the actors move (c.H = the set's
handles, c.HUM / c.GIM = the cast, c.ST = the stage; key with c.ST.key or keyframe_insert at c.ST.fr(t)).
The Act API (go / pose / look / eyes / expr / blink / calm / do / after) is documented on gk_anim.Act."""
import math
from gk_anim import Act
import gk_life as life
pi = math.pi; N, E, W, So = pi / 2, 0.0, pi, -pi / 2
KG = ("JackGim", "WilliamGim", "EmmaGim")


# ---- T12_arena: live game: a sprint and a leap on to answer pad B
def act_T12_arena(T):
    return {"JackGim": Act(-3.4, -1.6, N - 0.4).go(0, 1.3, -1.35, 1.75, "run").hop(1.3, 0.5, 0.45).go(1.3, 1.75, -1.2, 2.5, "run", z=0.24), "EmmaGim": Act(1.6, -2.6, N).go(0.2, 1.7, -0.4, 1.4, "run"), "WilliamGim": Act(-0.6, -2.9, N + 0.2).go(0.35, 2.0, -1.9, 1.2, "run"),
            "QuizmasterQ": Act(0.3, 4.6, So, "happy", z=0.1).hop(0.8, 0.3), "Astro": Act(3.6, 2.4, N, "stand", z=0.24).hop(1.0, 0.2), "Pumpkin": Act(-3.6, 2.5, N, "stand", z=0.24), "Rocketeer": Act(3.9, -1.2, N + 0.6).go(0, 2.2, 1.3, 1.6, "run")}
