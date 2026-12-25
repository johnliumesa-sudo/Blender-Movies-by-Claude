"""Gim locomotion for Stage._gim2: fills the feet, bob, squash, lean and accessory drag of the control dict D for a gait.
Reference (NOTES.md, gim walk gif): the body bobs once per step and rocks over the standing foot, feet splay outward and
alternate in quick shuffles, a slight squash on contact. A stance foot moves back exactly as fast as the body moves forward,
so it stays planted. Returns (cycle phase, world metres per cycle)."""
import math
def ease(q): q = max(0.0, min(1.0, q)); return q * q * (3 - 2 * q)

def gait(D, gt, mv, dist, sc, per, a, t):
    run = gt == "run"; A_ = per.amp
    F = 0.21 * (1.3 if run else 0.6 if gt == "sneak" else 1.0) * (0.9 + 0.2 * (per.speed - 0.85) / 0.3)   # half a step, root units
    duty = 0.5 if run else 0.58                              # part of the cycle each foot is down
    stride = 2 * F / duty * sc                               # world metres per full cycle, so a planted foot does not slide
    ph = dist / stride + per.ph[2] / (2 * math.pi)
    if mv <= 0: return ph, stride
    amp = mv; con = 0.0
    for i_ in (0, 1):
        u = (ph + 0.5 * i_) % 1.0
        if u < duty:                                         # stance: heel lands toe-up, rolls flat, pushes off the toe
            q = u / duty; fwd = F * (1 - 2 * q); lift = 0.0; pit = -0.28 * max(0.0, 1 - q / 0.18) + 0.38 * max(0.0, (q - 0.8) / 0.2); yw = 0.30; out = 0.045
            con = max(con, math.exp(-q * 7.0))
        else:                                                # swing: a quick low shuffle forward, toe out
            q = (u - duty) / (1 - duty); e = ease(q); fwd = F * (-1 + 2 * e); lift = (0.10 if not run else 0.15) * math.sin(math.pi * q) ** 0.8
            pit = 0.38 * (1 - q) - 0.28 * q; yw = 0.30 + 0.16 * math.sin(math.pi * q); out = 0.045 + 0.03 * math.sin(math.pi * q)
        D["feet"][i_].update(fwd=fwd * amp, out=out * amp, lift=lift * amp, pitch=pit * amp, roll=0.07 * amp * (lift > 0), yaw=yw * amp)
    aa = 2 * math.pi * (ph % 1.0); mid = 2 * math.pi * duty / 2                         # left foot is mid-stance at aa == mid
    up = 0.5 - 0.5 * math.cos(2 * (aa - mid) + math.pi)                                   # 1 over each standing foot, 0 at each contact
    D["dz"] += ((0.085 if not run else 0.13) * up - 0.02) * amp * (0.85 + 0.3 * (A_ - 0.75))
    D["sq"] += (0.075 * con - 0.035 * up) * amp                                           # squash on contact, stretch at the top
    rock = math.cos(aa - mid)                                                             # +1 over the left foot, -1 over the right
    D["fwd"] += (0.16 if run else 0.05) * mv; D["side"] += 0.14 * amp * A_ * rock; D["twist"] += 0.09 * amp * math.sin(aa - mid)
    D["acc_p"] += -0.35 * mv * math.sin(2 * (aa - mid) - 0.9); D["acc_r"] += 0.28 * mv * math.cos(aa - mid - 0.9)   # accessories lag the body
    return ph, stride
