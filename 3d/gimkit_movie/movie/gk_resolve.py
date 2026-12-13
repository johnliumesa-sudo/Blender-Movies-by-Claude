"""Collision pass for a shot: nobody walks through anybody or through the furniture.
Every actor's scripted path is sampled 10 times a second (with eased starts and stops), then
  1. walks that cross a solid prop (crate, desk, stall, post, tree ...) are bent round its outline,
  2. walks that cross a standing character go round them in an arc,
  3. anything still overlapping (two movers, crowds) is pushed apart, the faster one giving way.
The result replaces the actor's path (Act._dense), so feet, facing and cameras follow the real route."""
import bpy, math
import numpy as np
from mathutils import Vector
DT = 0.1
_OBS = {}
def char_names(H, G):
    out = set()
    for c in list(H.values()) + list(G.values()):
        st = [c["root"]]
        while st: o = st.pop(); out.add(o.name); st.extend(o.children)
    return out
def obstacles(O, skip):
    """Solid props of the set at origin O: (x0, x1, y0, y1, z0, z1, object) in set-local coordinates."""
    key = (round(O.x), round(O.y), round(O.z))
    if key in _OBS: return _OBS[key]
    bpy.context.view_layer.update(); out = []
    for ob in bpy.data.objects:
        if ob.type != "MESH" or ob.name in skip or ob.animation_data or ob.name == "SkyDome": continue
        p = ob
        while p.parent: p = p.parent
        if p.type == "CAMERA" or p.animation_data: continue
        cs = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
        x0 = min(c.x for c in cs) - O.x; x1 = max(c.x for c in cs) - O.x; y0 = min(c.y for c in cs) - O.y; y1 = max(c.y for c in cs) - O.y
        z0 = min(c.z for c in cs) - O.z; z1 = max(c.z for c in cs) - O.z
        if max(abs(x0), abs(x1), abs(y0), abs(y1)) > 140: continue
        w, h = x1 - x0, y1 - y0
        if max(w, h) > 4.0 or max(w, h) < 0.15 or z1 - z0 < 0.2: continue
        out.append((x0, x1, y0, y1, z0, z1, ob))
    _OBS[key] = out; print("obstacles", key, len(out), flush=True); return out
def _solid(ob, O, a, b, r):
    """Does the straight walk a -> b (set-local) actually hit this object's mesh at body height?"""
    try: inv = ob.matrix_world.inverted()
    except Exception: return True
    d = Vector((b[0] - a[0], b[1] - a[1], 0)); L = d.length
    if L < 1e-4: return True
    dn = d / L; side = Vector((-dn.y, dn.x, 0))
    for lat in (0.0, r * 0.6, -r * 0.6):
        for hz in (0.15, 0.35, 0.55, 0.75, 0.95):
            o = Vector((a[0], a[1], a[2] + hz)) + O + side * lat - dn * 0.3
            lo = inv @ o; ld = (inv.to_3x3() @ dn); ll = ld.length
            if ll < 1e-9: continue
            hit = ob.ray_cast(lo, ld / ll, distance=(L + 0.6) * ll)[0]
            if hit: return True
    return False
def _runs(mask):
    out = []; k = 0; n = len(mask)
    while k < n:
        if mask[k]:
            j = k
            while j + 1 < n and mask[j + 1]: j += 1
            out.append((k, j)); k = j + 1
        else: k += 1
    return out
def _box_s(pt, x0, x1, y0, y1):
    x = min(max(pt[0], x0), x1); y = min(max(pt[1], y0), y1); w, h = x1 - x0, y1 - y0
    d = [(y - y0, 0), (x1 - x, 1), (y1 - y, 2), (x - x0, 3)]; e = min(d)[1]
    return [x - x0, w + (y - y0), w + h + (x1 - x), 2 * w + h + (y1 - y)][e]
def _box_p(s, x0, x1, y0, y1):
    w, h = x1 - x0, y1 - y0; s %= 2 * (w + h)
    if s < w: return x0 + s, y0
    if s < w + h: return x1, y0 + (s - w)
    if s < 2 * w + h: return x1 - (s - w - h), y1
    return x0, y1 - (s - 2 * w - h)
def resolve(stage, name, acts, seconds):
    H, G = stage.H, stage.G
    names = [n for n in acts if n in H or n in G]
    if not names or all(getattr(acts[n], "_dense", None) is not None for n in names): return
    T = int(math.ceil(seconds / DT)) + 3; N = len(names)
    P = np.zeros((N, T, 3))
    for i, n in enumerate(names):
        a = acts[n]
        for k in range(T): p = a.pos_eased(k * DT); P[i, k] = (p.x, p.y, p.z)
    R = np.array([stage.radius(n) for n in names])
    def speed(i): v = np.linalg.norm(np.diff(P[i, :, :2], axis=0), axis=1) / DT; return np.append(v, v[-1])
    moved = 0
    # ---- 1. solid props
    obs = obstacles(stage.O, stage.charset())
    for _pass in range(2):
        for i in range(N):
            V = speed(i)
            if V.max() < 0.05: continue
            x, y, z = P[i, :, 0], P[i, :, 1], P[i, :, 2]
            lox, hix, loy, hiy = x.min() - 1, x.max() + 1, y.min() - 1, y.max() + 1
            for (x0, x1, y0, y1, z0, z1, ob) in obs:
                if x1 < lox or x0 > hix or y1 < loy or y0 > hiy: continue
                m = R[i] * 0.85 + 0.06; bx0, bx1, by0, by1 = x0 - m, x1 + m, y0 - m, y1 + m
                ins = (x > bx0) & (x < bx1) & (y > by0) & (y < by1) & (z + 0.9 > z0) & (z + 0.25 < z1)
                if not ins.any() or ins[0] or ins[-1] or (ins & (V < 0.05)).any(): continue
                for a_, b_ in _runs(ins):
                    E, X = P[i, a_ - 1], P[i, b_ + 1]
                    if not _solid(ob, stage.O, E, X, R[i]): continue
                    per = 2 * ((bx1 - bx0) + (by1 - by0)); sE = _box_s(E, bx0, bx1, by0, by1); sX = _box_s(X, bx0, bx1, by0, by1)
                    d = (sX - sE) % per
                    if d > per / 2: d -= per
                    n_ = b_ - a_ + 2
                    for k in range(a_, b_ + 1):
                        P[i, k, 0], P[i, k, 1] = _box_p(sE + d * (k - a_ + 1) / n_, bx0, bx1, by0, by1)
                    moved += 1
    # ---- 2. standing characters
    for i in range(N):
        V = speed(i)
        if V.max() < 0.05: continue
        for j in range(N):
            if i == j: continue
            need = (R[i] + R[j]) * 1.0
            dxy = P[i, :, :2] - P[j, :, :2]; dist = np.hypot(dxy[:, 0], dxy[:, 1])
            ins = (dist < need) & (np.abs(P[i, :, 2] - P[j, :, 2]) < 0.5)
            if not ins.any(): continue
            for a_, b_ in _runs(ins):
                if a_ == 0 or b_ >= T - 1 or (V[a_:b_ + 1] < 0.05).any(): continue
                cj = P[j, a_ - 1:b_ + 2, :2]
                if np.linalg.norm(cj.max(axis=0) - cj.min(axis=0)) > 0.15: continue
                c = cj.mean(axis=0); E = P[i, a_ - 1, :2] - c; X = P[i, b_ + 1, :2] - c
                tE = math.atan2(E[1], E[0]); tX = math.atan2(X[1], X[0]); d = (tX - tE + math.pi) % (2 * math.pi) - math.pi; n_ = b_ - a_ + 2
                rE, rX = max(np.hypot(*E), need * 1.03), max(np.hypot(*X), need * 1.03)
                for k in range(a_, b_ + 1):
                    w = (k - a_ + 1) / n_; th = tE + d * w; rad = max(need * 1.03, rE + (rX - rE) * w) if False else need * 1.03 + (min(rE, rX) - need * 1.03) * abs(2 * w - 1) ** 2
                    P[i, k, 0] = c[0] + rad * math.cos(th); P[i, k, 1] = c[1] + rad * math.sin(th)
                moved += 1
    # ---- 3. everything else: push apart, the mover gives way
    if N > 1:
        Vall = np.stack([speed(i) for i in range(N)]); need = (R[:, None] + R[None, :]) * 0.97; eye = np.eye(N, dtype=bool)
        ang = np.arange(N) * 2.4; seed = np.stack([np.cos(ang), np.sin(ang)], axis=1)
        def push(k, scale=1.0):
            X = P[:, k, :2].copy(); z = P[:, k, 2]; zok = np.abs(z[:, None] - z[None, :]) < 0.5; v = Vall[:, k] + 0.02; share = v[:, None] / (v[:, None] + v[None, :])
            for _ in range(4):
                D = X[:, None, :] - X[None, :, :]; dist = np.hypot(D[..., 0], D[..., 1]); ov = need * scale - dist; hit = (ov > 0) & zok & ~eye
                if not hit.any(): break
                tiny = dist < 1e-4; D[tiny] = (seed[:, None, :] - seed[None, :, :])[tiny]; dist = np.where(tiny, np.hypot(D[..., 0], D[..., 1]) + 1e-9, dist)
                X += ((D / dist[..., None]) * (ov * share * hit)[..., None]).sum(axis=1)
            return X
        Dsp = np.zeros((N, T, 2))
        for k in range(T): Dsp[:, k] = push(k) - P[:, k, :2]
        if np.abs(Dsp).max() > 1e-4:
            moved += int((np.abs(Dsp).sum(axis=2) > 1e-3).any(axis=1).sum())
            ker = np.ones(7) / 7
            for i in range(N):
                if np.abs(Dsp[i]).max() < 1e-4: continue
                for c in (0, 1):
                    pad = np.concatenate([np.full(3, Dsp[i, 0, c]), Dsp[i, :, c], np.full(3, Dsp[i, -1, c])]); P[i, :, c] += np.convolve(pad, ker, mode="valid")
            for k in range(T): P[:, k, :2] = push(k, 0.93)
    for i, n in enumerate(names):
        a = acts[n]; a._dense = [Vector(P[i, k]) for k in range(T)]; a._dt = DT
    if moved: print("resolve", name, moved, flush=True)
