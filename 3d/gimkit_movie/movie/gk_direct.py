"""gk_direct.py - a camera director for hand-keyed shots. For every camera hold (the keys between two cuts) it scores what
the lens really sees at three moments: are the people the shot is about in frame, unblocked by the set or by other
characters, facing the lens rather than away, not swallowing the camera, and is the centre of the frame empty?
A poor hold is re-aimed at its subjects and orbited / raised / pushed in or out until the score is good.
Holds that already score well are left exactly as written."""
import bpy, math
from mathutils import Vector, Matrix
def _names(s):
    if not getattr(s, "_chn", None):
        out = set()
        for c in list(s.H.values()) + list(s.G.values()):
            st = [c["root"]]
            while st: o = st.pop(); out.add(o.name); st.extend(o.children)
        s._chn = out
    return s._chn
KEEP = set()          # (shot name, hold index) pairs the director must leave alone
def direct(s, name, cam, acts, seconds, log=print):
    if not cam or getattr(s, "no_direct", False): return cam
    S = s.S; dg = bpy.context.evaluated_depsgraph_get(); CH = _names(s); O = Vector(s.O) if hasattr(s, "O") else Vector((0, 0, 0))
    def sethit(a, b, margin=0.12):
        """distance from a to the first piece of set between a and b, or None"""
        d = b - a; L = d.length
        if L < 0.2: return None
        dn = d / L; o = a.copy(); rem = L - margin
        for _ in range(8):
            if rem <= 0: return None
            hit, loc, nrm, idx, ob, mw = S.ray_cast(dg, o, dn, distance=rem)
            if not hit: return None
            if ob.name not in CH: return (loc - a).length
            st = (loc - o).length + 0.04; o = loc + dn * 0.04; rem -= st
        return None
    def hz(n):
        if n in s.H: return s.H[n].get("height", 1.55 * s.H[n].get("sc", 1.0)) * 0.9
        return s.radius(n) * 1.25
    def head(n, t): p = acts[n].pos(t); return Vector((p.x, p.y, p.z + hz(n))) + O
    def ev(pos, tgt, lens, t, subj, w, anchor=None):
        v = tgt - pos; L = v.length
        if L < 0.3: return -1.0
        fw = v / L; rt = fw.cross(Vector((0, 0, 1)))
        if rt.length < 1e-3: return -1.0
        rt.normalize(); up = rt.cross(fw); th = 18.0 / lens; tv = th * S.render.resolution_y / S.render.resolution_x; pen = 0.0
        for n in acts:                                           # somebody swallowing the lens
            c = head(n, t); c.z -= hz(n) * 0.4; d = c - pos
            if d.length < s.radius(n) + 0.55 and d.dot(fw) > -0.2: pen += 0.5
            elif d.length < 1.25 and d.dot(fw) > 0.2 and n not in subj[:1]: pen += 0.22          # a head or shoulder filling the foreground
        for lat in (-0.8, -0.4, 0.0, 0.4, 0.8):                  # posts, railings, furniture right in front of the lens
            for u_ in (-0.6, 0.0, 0.6):
                h_ = sethit(pos, pos + (fw + rt * lat * th + up * u_ * tv) * 1.6, 0.0)
                if h_ is not None: pen += 0.07
        if anchor is not None and sethit(anchor, pos, 0.0) is not None: pen += 1.0      # the lens is behind or inside a wall
        ch = sethit(pos, pos + fw * min(L, 3.0), 0.0)
        if ch is not None and ch < 0.7: pen += 0.5
        if not subj:
            n_ = 0
            for lat, u_ in ((0, 0), (0.25, 0), (-0.25, 0), (0.5, 0), (-0.5, 0), (0, 0.25), (0, -0.25), (0.4, 0.2), (-0.4, 0.2)):
                q = pos + (fw + rt * lat * th * 1.6 + up * u_ * tv * 1.6) * L
                h_ = sethit(pos, q, 0.0)
                if h_ is not None and h_ < 0.45 * L: n_ += 1
            return 1.0 - 0.12 * n_ - pen
        tot = 0.0; wt = 0.0; xs = []; ys = []
        for n in subj:
            h = head(n, t); d = h - pos; z = d.dot(fw); sc_ = 0.0
            if z > 0.35:
                x = d.dot(rt) / z / th; y = d.dot(up) / z / tv
                if abs(x) < 0.72 and -0.75 < y < 0.7:
                    clear = sethit(pos, h) is None and sethit(pos, h - Vector((0, 0, 0.14 * hz(n) / 1.4))) is None \
                        and sethit(pos, h + rt * 0.13) is None and sethit(pos, h - rt * 0.13) is None; seg2 = max(d.length_squared, 1e-6)
                    for m in acts:
                        if m == n or not clear: continue
                        c = head(m, t); c.z -= hz(m) * 0.35; u = (c - pos).dot(d) / seg2
                        if 0.02 < u < 0.9 and (pos + d * u - c).length < s.radius(m) * 0.95: clear = False
                    if clear:
                        yaw = acts[n].yaw(t); tocam = math.atan2(pos.y - h.y, pos.x - h.x); f = math.cos(yaw - tocam)
                        face = 1.0 if f > 0.2 else (0.6 if f > -0.3 else 0.12)
                        frac = hz(n) / 0.9 / (z * 2 * tv); size = 1.0 if (0.22 if len(subj) <= 4 else 0.12) < frac < 1.6 else 0.6
                        body = 1.0 if sethit(pos, h - Vector((0, 0, 0.38 * hz(n)))) is None else 0.85
                        sc_ = (0.35 + 0.65 * face) * size * body * (0.85 if abs(x) > 0.56 else 1.0); xs.append(abs(x)); ys.append(y)
            tot += sc_ * w[n]; wt += w[n]
        if xs and min(xs) > 0.5: pen += 0.3
        if ys and sum(ys) / len(ys) < -0.2: pen += 0.2          # everyone in the bottom of the frame under a blank wall
        if ys and sum(ys) / len(ys) > 0.6: pen += 0.1
        return tot / max(wt, 1e-6) - pen
    def _compose(idx, si, t0, t1, tm, subj, w):
        """Scope composition for singles: the one speaker (or the only person) sits on a vertical third with lead room in
        front of the face and the eyes on the upper third. Skipped if it would push anyone else out of frame."""
        if not subj: return
        ks2 = [out[i] for i in idx]; spk = [n for n in subj if w[n] > 1.5]; one = spk[0] if len(spk) == 1 else (subj[0] if len(subj) == 1 else None)
        if one is None or min(k[3] for k in ks2) < 40: return
        ar = S.render.resolution_y / S.render.resolution_x; nk = []; note = ""
        for (t, p, q, ln) in ks2:
            tt = min(max(t, 0.0), seconds); P = Vector(p); h = head(one, tt); v0 = Vector(q) - P
            if v0.length < 0.3 or (h - P).length < 0.4: return
            fw = v0.normalized(); rt = fw.cross(Vector((0, 0, 1)))
            if rt.length < 1e-3: return
            rt.normalize(); up = rt.cross(fw); th = 18.0 / ln; tv = th * ar; d = h - P; z = d.dot(fw)
            if z < 0.35: return
            x0 = d.dot(rt) / z / th; y0 = d.dot(up) / z / tv; yaw = acts[one].yaw(tt); sx = Vector((math.cos(yaw), math.sin(yaw), 0)).dot(rt)
            xs_ = -0.33 if sx > 0.25 else (0.33 if sx < -0.25 else 0.0); ys_ = 0.3; dx = xs_ - x0; dy = ys_ - y0
            for m in subj:                                       # keep the listener(s) in frame
                if m == one: continue
                e = head(m, tt) - P; zm = e.dot(fw)
                if zm > 0.35 and abs(e.dot(rt) / zm / th) < 0.9 and abs(e.dot(rt) / zm / th + dx) > 0.82: dx = 0.0
            if abs(dx) < 0.04 and abs(dy) < 0.04: nk.append((t, p, q, ln)); continue
            L = v0.length; q2 = P + (fw - rt * (dx * th) - up * (dy * tv)).normalized() * L; nk.append((t, p, tuple(q2), ln)); note = "x %+.2f y %+.2f" % (dx, dy)
        if note:
            for j, i in enumerate(idx): out[i] = nk[j]
            log("direct %s hold %d compose single %s: %s" % (name, si, one, note), flush=True)
    segs = []; cur = [0]
    for i in range(1, len(cam)):
        if cam[i][0] - cam[i - 1][0] <= 0.06: segs.append(cur); cur = [i]
        else: cur.append(i)
    segs.append(cur); out = list(cam)
    for si, idx in enumerate(segs):
        ks = [cam[i] for i in idx]; t0 = max(0.0, ks[0][0]); t1 = min(seconds, ks[-1][0] if len(ks) > 1 else (cam[idx[-1] + 1][0] if idx[-1] + 1 < len(cam) else seconds))
        if t1 - t0 < 0.4: continue
        if (name, si) in KEEP: log("direct %s hold %d kept as written" % (name, si), flush=True); continue
        ts = [t0 + (t1 - t0) * q for q in (0.1, 0.5, 0.9)]
        def at(keys, t):
            if len(keys) == 1 or t <= keys[0][0]: k = keys[0]; return Vector(k[1]), Vector(k[2]), k[3]
            for a, b in zip(keys, keys[1:]):
                if a[0] <= t <= b[0]:
                    w_ = (t - a[0]) / max(b[0] - a[0], 1e-6); return Vector(a[1]).lerp(Vector(b[1]), w_), Vector(a[2]).lerp(Vector(b[2]), w_), a[3] + (b[3] - a[3]) * w_
            k = keys[-1]; return Vector(k[1]), Vector(k[2]), k[3]
        tm = ts[1]; p0, q0, l0 = at(ks, tm); subj = []
        if acts:
            v = q0 - p0; L = max(v.length, 1e-3); fw = v / L; rt = fw.cross(Vector((0, 0, 1))); rt = rt.normalized() if rt.length > 1e-3 else Vector((1, 0, 0)); up = rt.cross(fw); th = 18.0 / l0; tv = th * S.render.resolution_y / S.render.resolution_x
            for n in acts:
                d = head(n, tm) - p0; z = d.dot(fw)
                if z > 0.35 and abs(d.dot(rt) / z / th) < 1.0 and abs(d.dot(up) / z / tv) < 1.0: subj.append(n)
            if not subj: subj = sorted(acts, key=lambda n: (head(n, tm) - q0).length)[:3]; subj = [n for n in subj if (head(n, tm) - q0).length < 5.0]
            if len(subj) > 6: subj = sorted(subj, key=lambda n: (head(n, tm) - q0).length)[:6]
        w = {n: (2.0 if any(a_ < t1 and t0 < b_ for a_, b_ in acts[n].says) else 1.0) for n in subj}
        cen = None
        if subj: cen = sum((head(n, tm) * w[n] for n in subj), Vector()) / sum(w.values()); cen.z -= 0.12
        anc = cen if cen is not None else q0
        if anc is not q0 and sethit(anc + Vector((0, 0, 0.3)), anc, 0.0) is not None: anc = None
        def score(keys): return sum(ev(*at(keys, t), t, subj, w, anc) for t in ts) / len(ts)
        base = score(ks)
        if base >= 0.82: _compose(idx, si, t0, t1, tm, subj, w); continue
        best = (base, ks, "keep")
        ts2 = [ts[0], ts[2]] if t1 - t0 > 3.0 else [ts[1]]
        def score2(keys): return sum(ev(*at(keys, t), t, subj, w, anc) for t in ts2) / len(ts2)
        cands = []
        for rtg in ((False, True) if subj else (False,)):
            for dz in (0.0, 0.45, 0.9, -0.3):
                for sc_ in (1.0, 0.75, 1.35, 1.8, 0.55):
                    for da in (0.0, 0.3, -0.3, 0.6, -0.6, 1.0, -1.0, 1.5, -1.5, 2.2, -2.2, math.pi):
                        if not rtg and da == 0 and dz == 0 and sc_ == 1: continue
                        cands.append((0.03 * abs(da) + 0.05 * abs(dz) + 0.06 * abs(sc_ - 1) + (0.04 if rtg else 0), rtg, dz, sc_, da))
        cands.sort(key=lambda c: c[0])                           # smallest change first; stop at the first clearly good one
        for cost, rtg, dz, sc_, da in cands:
            if 1.0 - cost <= best[0]: break                      # nothing later can beat what we have
            sh = (cen - q0) if rtg else Vector((0, 0, 0)); R = Matrix.Rotation(da, 3, "Z"); nk = []; ok = True
            for (t, p, q, ln) in ks:
                q2 = Vector(q) + sh; p2 = q2 + (R @ (Vector(p) - Vector(q))) * sc_ + Vector((0, 0, dz))
                if p2.z - O.z < 0.25 or sethit(q2, p2, 0.0) is not None: ok = False; break
                nk.append((t, tuple(p2), tuple(q2), ln))
            if not ok: continue
            sc2 = score2(nk) - cost
            if sc2 > best[0]: best = (sc2, nk, "aim=%d turn=%.1f up=%.2f dist=%.2f" % (rtg, da, dz, sc_))
            if best[0] >= 0.86: break
        if best[0] > base + 0.12:
            for j, i in enumerate(idx): out[i] = best[1][j]
            log("direct %s hold %d (%.1f-%.1fs): %.2f -> %.2f %s" % (name, si, t0, t1, base, best[0], best[2]), flush=True)
        elif base < 0.55: log("direct %s hold %d (%.1f-%.1fs): %.2f UNFIXED subjects=%s" % (name, si, t0, t1, base, ",".join(subj)), flush=True)
        _compose(idx, si, t0, t1, tm, subj, w)
    return out

def _fcurves(idb):
    """Every F-curve animating this datablock, whichever way the action stores them (legacy list or 4.4+ layers / slots)."""
    ad = idb.animation_data; act = ad.action if ad else None
    if act is None: return []
    out = []
    try:
        slot = getattr(ad, "action_slot", None)
        for layer in act.layers:
            for strip in layer.strips:
                for cb in strip.channelbags:
                    if slot is None or cb.slot_handle == slot.handle: out.extend(cb.fcurves)
    except Exception: out = []
    return out or list(act.fcurves)
def focus(s, cam, acts, single=45.0, f_single=2.8, f_wide=11.0):
    """Depth of field for the shot just keyed (call right after Stage.shot). For every hold, the person nearest the
    lens axis (speakers preferred) is the focus subject and is followed frame by frame; singles (lens >= `single`)
    get a wide aperture, wides stay deep. Empty holds focus at the keyed look-at distance."""
    from mathutils import Euler
    C = s.S.camera; cd = C.data; cd.dof.use_dof = True
    if not cam or not C.animation_data or not cd.animation_data: return
    fc = {(f.data_path, f.array_index): f for f in _fcurves(C)}; lf = [f for f in _fcurves(cd) if f.data_path == "lens"]
    if not lf or any(("location", i) not in fc or ("rotation_euler", i) not in fc for i in range(3)): return
    lf = lf[0]
    O = Vector(s.O) if hasattr(s, "O") else Vector((0, 0, 0)); FPS = s.S.render.fps
    def hz(n):
        if n in s.H: return s.H[n].get("height", 1.55 * s.H[n].get("sc", 1.0)) * 0.9
        return s.radius(n) * 1.25
    def camat(f):
        loc = Vector([fc[("location", i)].evaluate(f) for i in range(3)]); e = Euler([fc[("rotation_euler", i)].evaluate(f) for i in range(3)], "XYZ")
        return loc, e.to_matrix() @ Vector((0, 0, -1))
    cuts = [0.0] + [cam[i][0] for i in range(1, len(cam)) if cam[i][0] - cam[i - 1][0] <= 0.06] + [(s.f1 - s.f0 + 1) / FPS]
    ppl = [n for n in acts if n in s.H or n in s.G]; last = 6.0
    for t0, t1 in zip(cuts, cuts[1:]):
        a = s.f0 + int(round(t0 * FPS)); b = min(s.f1, s.f0 + int(round(t1 * FPS)) - 1)
        if b < a: continue
        fm = (a + b) // 2; tm = (fm - s.f0) / FPS; loc, fw = camat(fm); best = None
        for n in ppl:
            p = acts[n].pos(tm); d = Vector((p.x, p.y, p.z + hz(n))) + O - loc; z = d.dot(fw)
            if z < 0.3: continue
            off = (d - fw * z).length / z - (0.12 if any(x < t1 and t0 < y for x, y in acts[n].says) else 0.0)
            if off < 0.45 and (best is None or off < best[0]): best = (off, n)
        for f in range(a, b + 1):
            loc, fw = camat(f); t = (f - s.f0) / FPS
            if best:
                p = acts[best[1]].pos(t); dist = max(0.3, (Vector((p.x, p.y, p.z + hz(best[1]))) + O - loc).dot(fw))
            else:
                k0 = max([k for k in cam if k[0] <= t + 1e-6] or [cam[0]], key=lambda k: k[0]); dist = max(0.5, (Vector(k0[2]) - Vector(k0[1])).length)
            cd.dof.focus_distance = dist; cd.dof.aperture_fstop = f_single if lf.evaluate(f) >= single else f_wide
            cd.dof.keyframe_insert("focus_distance", frame=f); cd.dof.keyframe_insert("aperture_fstop", frame=f)
