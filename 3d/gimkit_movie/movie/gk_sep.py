"""No two characters interpenetrate: push every path point of every actor clear of the others at that moment."""
import math
from mathutils import Vector
def radius(n, GIM, HUM):
    c = GIM.get(n) or HUM.get(n) or {}; k = c.get("kind")
    if n in ("Golem", "SlimeKing"): return 1.25
    if k == "pet2": return 0.33
    if n in HUM: return 0.38
    return 0.62 * (c.get("sc") or 1.0)
def separate(name, acts, GIM, HUM, rounds=4):
    names = [n for n in acts if (n in GIM or n in HUM)]; moved = 0
    for _ in range(rounds):
        hit = False
        for i, a in enumerate(names):
            A_ = acts[a]
            for k, (t, p) in enumerate(A_.path):
                for b in names[:i] + names[i + 1:]:
                    q = acts[b].pos(t)
                    if abs(p.z - q.z) > 0.5: continue
                    d = Vector((p.x - q.x, p.y - q.y, 0)); need = (radius(a, GIM, HUM) + radius(b, GIM, HUM)) * 0.98
                    if d.length < need:
                        if d.length < 1e-4: d = Vector((math.cos(i * 2.4), math.sin(i * 2.4), 0))
                        p = p + d.normalized() * (need - d.length) * 0.5; hit = True; moved += 1
                A_.path[k] = (t, p)
        if not hit: break
    if moved: print("separate", name, moved, flush=True)
