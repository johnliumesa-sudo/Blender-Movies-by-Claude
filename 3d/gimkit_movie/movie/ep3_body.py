# Episode 3 "Hometown": ch.5 Home Side, ch.6 Day Off. Starts on hand-off 2->3, ends on 3->4.
SET_LIST = [("TOWN", g2.town, (0, 0, 0)), ("HOME", g2.home, (300, 0, 0)), ("DINER", g2.diner, (600, 0, 0))]
EXN = [e[0] for e in gc.EXTRAS]; NMN = [e[0] for e in gc.NAMED]
GIMS = [gc.JACK_GIM, gc.WILL_GIM, gc.EMMA_GIM] + gc.NAMED + [g for g in gc.NAMED2 if g[0] in ("DJLoop", "BakerCrumb", "PostgimZip")] + gc.EXTRAS[:30]
# ==== SHOTS
S.render.resolution_x = 1920; S.render.resolution_y = 804; cam.data.sensor_fit = "HORIZONTAL"        # director 12/24: every episode 1920x804 (2.39:1)
_KR = {}
def _kr_lights(setk):
    if setk not in _KR:
        out = []
        for nm, size, col in (("Key", 2.5, (1.0, 0.93, 0.82)), ("Rim", 1.5, (0.8, 0.88, 1.0))):
            L = bpy.data.objects.new("%s_%s" % (nm, setk), bpy.data.lights.new("%s_%s" % (nm, setk), "AREA")); L.data.size = size; L.data.color = col; L.data.energy = 0.0
            S.collection.objects.link(L); L.rotation_mode = "QUATERNION"; out.append(L)
            L.data.keyframe_insert("energy", frame=1)
        _KR[setk] = out
    return _KR[setk]
KR_E = {"day": (260, 420), "dusk": (180, 360), "night": (90, 260), "indoor": (60, 160), "dawn_in": (50, 130), "game": (220, 380)}
_shot0 = shot
def shot(name, secs, setk, cam, acts, look, lines=(), who=None, after=None, who_after=None):
    """ep3 fix 12/24: every shot gets a key light from the lens side and a rim light behind its subjects, on only during the shot."""
    r = _shot0(name, secs, setk, cam, acts, look, lines, who=who, after=after, who_after=who_after)
    if (ONLY and name not in ONLY) or not cam: return r
    O_ = Vector(ORG[setk]); ks = [k for k in cam if k]; ce = sum((Vector(k[1]) for k in ks), Vector()) / len(ks); tg = sum((Vector(k[2]) for k in ks), Vector()) / len(ks)
    d = ce - tg; d.z = 0; d = d.normalized() if d.length > 1e-3 else Vector((0, -1, 0)); side = Vector((-d.y, d.x, 0))
    ek, er = KR_E.get(look, (180, 300)); key, rim = _kr_lights(setk)
    for L, pos, e in ((key, tg + (d * 0.8 + side * 0.9).normalized() * 3.2 + Vector((0, 0, 2.6)), ek), (rim, tg - d * 3.0 - side * 0.8 + Vector((0, 0, 2.4)), er)):
        L.location = O_ + pos; L.rotation_quaternion = ((tg + Vector((0, 0, 0.5))) - pos).to_track_quat("-Z", "Y")
        for f in (ST.f0, ST.f1): L.keyframe_insert("location", frame=f); L.keyframe_insert("rotation_quaternion", frame=f)
        for f, v in ((ST.f0 - 1, 0.0), (ST.f0, e), (ST.f1, e), (ST.f1 + 1, 0.0)):
            if f >= 1: L.data.energy = v; L.data.keyframe_insert("energy", frame=f)
    return r
# ---- checked coverage (round-2 camera fixes): every hold is ray-tested against the set, the other actors and the fog before it is used
FOGS = []                                                       # (set-local centre, radius) of fog cubes the lens must keep clear of
def _hd(A, n, t): p = A[n].pos(t); return Vector((p.x, p.y, p.z + (1.2 if n == "SlimeKing" else 0.55)))
def _clear(setk, A, t, cp, names, lens):
    """How badly is a camera at cp (set-local) blocked from the heads of names at time t? 0 = clean."""
    O_ = Vector(ORG[setk]); dg = DG(); pen = 0.0; th = 18.0 / lens
    if cp.z < 0.3: return 9.0
    for n in A:
        dl = (_hd(A, n, t) - cp).length
        if dl < 1.2: pen += 1.5
    for n in names:
        h = _hd(A, n, t)
        sd = (h - cp).cross(Vector((0, 0, 1))); sd = sd.normalized() * 0.42 if sd.length > 1e-3 else Vector((0.42, 0, 0))
        for tg in (h, h + Vector((0, 0, -0.3)), h + Vector((0, 0, 0.25)), h + sd, h - sd):
            dv = tg - cp; L = dv.length; dn = dv / L; o = cp + O_; rem = L - 0.4
            for _ in range(8):
                if rem <= 0: break
                hit, loc, nrm, idx, ob, mw = S.ray_cast(dg, o, dn, distance=rem)
                if not hit: break
                if not _charobj(ob): pen += 1.0; break
                st = (loc - o).length + 0.04; o = loc + dn * 0.04; rem -= st
        seg = h - cp; L2 = max(seg.length_squared, 1e-6)
        for m in A:
            if m == n: continue
            c = _hd(A, m, t); c.z -= 0.15; u = (c - cp).dot(seg) / L2
            if 0.03 < u < 0.95 and (cp + seg * u - c).length < 0.58: pen += 0.6
        for fp, fr_ in FOGS:
            u = (fp - cp).dot(seg) / L2
            if 0.0 < u < 0.95 and (cp + seg * u - fp).length < fr_: pen += 0.6
    c = sum((_hd(A, n, t) for n in names), Vector()) / len(names); fw = (c - cp).normalized(); rt = fw.cross(Vector((0, 0, 1)))
    if rt.length > 1e-3:
        rt.normalize(); up = rt.cross(fw); cd_ = (c - cp).length
        for m in A:                                              # somebody who is not the subject sitting in the foreground of the frame
            if m in names: continue
            dvm = _hd(A, m, t) - cp; z = dvm.dot(fw)
            if 0.2 < z < cd_ * 0.85 and abs(dvm.dot(rt) / z / th) < 1.15 and abs(dvm.dot(up) / z / (th * 9 / 16)) < 1.3: pen += 0.9 if z < 3.0 else 0.35
        for fp, fr_ in FOGS:                                     # fog cubes close in front of the lens
            dvm = fp - cp; z = dvm.dot(fw)
            if (fp - cp).length < fr_ + 0.5 or (0.0 < z < 2.6 and abs(dvm.dot(rt)) < z * th + fr_ and abs(dvm.dot(up)) < z * th * 0.6 + fr_): pen += 0.8
        for lat in (-0.8, -0.6, -0.4, -0.2, 0.0, 0.2, 0.4, 0.6, 0.8):   # posts, trunks and stalls standing between the lens and the group
            for u_ in (-0.25, 0.3):
                dn = (fw + rt * lat * th + up * u_ * th * 9 / 16).normalized(); o = cp + O_; rem = cd_ * 0.72
                for _ in range(6):
                    hit, loc, nrm, idx, ob, mw = S.ray_cast(dg, o, dn, distance=rem)
                    if not hit: break
                    if not _charobj(ob): pen += 0.22; break
                    st = (loc - o).length + 0.04; o = loc + dn * 0.04; rem -= st
                    if rem <= 0: break
        for lat in (-0.85, 0.0, 0.85):
            for u_ in (-0.8, 0.0, 0.8):
                dn = (fw + rt * lat * th + up * u_ * th * 9 / 16).normalized()
                hit, loc, nrm, idx, ob, mw = S.ray_cast(dg, cp + O_, dn, distance=2.0)
                if hit and not _charobj(ob): pen += 0.5
    return pen
def view(setk, A, names, t0, t1, ang=None, d=None, h=0.8, lens=40, spk=None, tz=0.5, wob=0.2, side=1, tag=""):
    """Two camera keys framing names over [t0, t1] from compass angle ang (default: in front of them), distance fitted to the group, checked clear."""
    names = [n for n in names if n in A]; tm = (t0 + t1) / 2; th = 18.0 / lens
    def cen(t): return sum((A[n].pos(t) for n in names), Vector()) / len(names)
    def facing(a):
        f = 0.0
        for n in names:
            cs = math.cos(A[n].yaw(tm) - a)
            if cs < -0.25: f += 2.5 if n == spk else (0.5 if len(names) < 4 else 0.2)
            elif cs < 0.25 and n == spk: f += 0.4
        return f
    if ang is None:
        v = Vector((0, 0, 0))
        for n in names: y = A[n].yaw(tm); v += (3.0 if n == spk else 1.0) * Vector((math.cos(y), math.sin(y), 0))
        a0 = math.atan2(v.y, v.x) if v.length > 0.3 else -pi / 2
        angs = [a0 + side * s_ for s_ in (0.4, -0.4, 0.1, 0.75, -0.75, 1.1, -1.1, 1.45, -1.45)]
    else: angs = [ang + s_ for s_ in (0.0, 0.2, -0.2, 0.45, -0.45, 0.75, -0.75, 1.1, -1.1)]
    best = None
    for i, a in enumerate(angs):
        fwd = Vector((math.cos(a), math.sin(a), 0)); rt = Vector((-math.sin(a), math.cos(a), 0))
        lat = max(abs((A[n].pos(t) - cen(t)).dot(rt)) for n in names for t in (t0, t1)); dep = max((A[n].pos(t) - cen(t)).dot(fwd) for n in names for t in (t0, t1))
        d0 = d or max(3.9, (lat + 1.3) / (th * 0.88) + 0.5 * dep); fc = facing(a)
        for dk in (1.0, 0.85, 1.2):
            for dh in (0.0, 0.45, 0.9):
                off = fwd * d0 * dk + Vector((0, 0, h + dh)); cost = 0.06 * i + 0.3 * dh + 0.2 * abs(dk - 1) + fc; ln = lens
                o_ = cen(tm) + Vector((0, 0, 0.6)); dv = cen(tm) + off - o_; L_ = dv.length; dn = dv / L_; o2 = o_ + Vector(ORG[setk]); rem = L_ + 0.3; hitd = None
                for _ in range(8):                              # a wall between the group and the camera: come in front of it and widen the lens
                    hit, loc, nrm, idx, ob, mw = S.ray_cast(DG(), o2, dn, distance=rem)
                    if not hit: break
                    if not _charobj(ob): hitd = L_ + 0.3 - rem + (loc - o2).length; break
                    st = (loc - o2).length + 0.04; o2 = loc + dn * 0.04; rem -= st
                    if rem <= 0: break
                if hitd is not None:
                    k_ = max(0.2, (hitd - 0.35) / L_); off = Vector((off.x * k_, off.y * k_, off.z)); ln = max(18.0, lens * max(k_, 0.5)); cost += 0.5 * max(0.0, 0.55 - k_) + 0.1
                if best and cost >= best[0]: continue
                ts_ = (t0 + 0.05, tm, t1 - 0.05) if t1 - t0 < 3.5 else (t0 + 0.05, t0 + (t1 - t0) * 0.25, tm, t0 + (t1 - t0) * 0.75, t1 - 0.05)
                pen = sum(_clear(setk, A, t, cen(t) + off, names, ln) for t in ts_) / len(ts_)
                if best is None or pen + cost < best[0]: best = (pen + cost, off, rt, pen, a, ln)
                if pen == 0: break
            if best[3] == 0 and best[0] < 0.06 * (i + 1): break
        if best[3] == 0 and best[0] < 0.06 * (i + 1): break
    sc, off, rt, pen, a, lens = best
    if pen > 0.35: print("VIEW %s %.1f-%.1f %s pen=%.2f ang=%.2f" % (tag, t0, t1, ",".join(names)[:60], pen, a), flush=True)
    c0, c1 = cen(t0), cen(t1); tzv = Vector((0, 0, tz))
    return [(t0, tuple(c0 + off), tuple(c0 + tzv), lens), (t1, tuple(c1 + off + rt * wob), tuple(c1 + tzv), lens)]
def cover(name, secs, setk, look, A, lines=(), wide=None, plan=None, after=None, who=None, wd=None, wh=1.1, wlens=32, maxhold=7.0, wnames=None, ch=0.8):
    """Like scene(), but every hold comes from view(): W = the principals from compass angle `wide`, a name = that speaker close, a tuple = those actors.
    plan (optional) = [(t0, "W" | name | (names...), {view kwargs})] replaces the automatic cutting."""
    if ONLY and name not in ONLY: return shot(name, secs, setk, [], A, look, lines, who=who, after=after)
    separate(name, A); ST.O = Vector(ORG[setk]); ST.resolve(name, A, secs)
    ls = sorted(lines, key=lambda l: l[0]); sc_ = SCHED.get(name)
    if sc_ and len(sc_) == len(ls): ls = [(sc_[i][0], ch_, tx) for i, (t, ch_, tx) in enumerate(ls)]
    princ = wnames or [n for n in A if n in VMAP.values()] or list(A)
    def near(n, t, k=2):
        if n not in A: return (n,)
        p = A[n].pos(t); o = sorted((m for m in princ if m != n), key=lambda m: (A[m].pos(t) - p).length)
        return tuple([n] + [m for m in o[:k] if (A[m].pos(t) - p).length < 3.2])
    if plan is None:
        plan = [(0.0, "W", {})]; last = None; k = 0
        for i, (tl, ch_, tx) in enumerate(ls):
            n = _who(ch_, who)
            if n not in A: continue
            s0 = max(tl - 0.2, 0.0)
            if s0 - plan[-1][0] < 1.6:
                if len(plan) == 1 and s0 < 1.6: continue
                if n == last: continue
            if n == last and s0 - plan[-1][0] < 5.0: continue
            k += 1; kind = near(n, s0) if (k % 3 == 0 or n == last) else n
            plan.append((s0, kind, {"spk": n})); last = n
    out = []
    for j, (s0, kind, kw) in enumerate(plan):                   # split holds that run too long: second half on another framing
        s1 = plan[j + 1][0] if j + 1 < len(plan) else secs; out.append((s0, kind, kw))
        if s1 - s0 > maxhold and not kw.get("long") and kind != "K":
            sp = kw.get("spk"); mid = s0 + (s1 - s0) * 0.5
            if kind == "W": alt = near(sp or princ[0], mid, 3) if len(princ) > 1 else princ[0]
            elif isinstance(kind, str): alt = near(kind, mid) if len(near(kind, mid)) > 1 else "W"
            else: alt = sp if sp else "W"
            out.append((mid, alt, {"spk": sp} if sp else {}))
    keys_ = []; side = 1
    for j, (s0, kind, kw) in enumerate(out):
        s1 = out[j + 1][0] if j + 1 < len(out) else secs; kw = {k_: v for k_, v in kw.items() if k_ != "long"}
        if j: s0 += 0.03
        if kind == "K": ks = [(s0 if i_ == 0 else k_[0],) + tuple(k_[1:]) for i_, k_ in enumerate(kw["keys"])]
        elif kind == "W":
            c = sum((A[n].pos(s0) for n in princ), Vector()) / len(princ); nm = [n for n in princ if (A[n].pos(s0) - c).length < 9.0] or princ
            a_ = dict(ang=wide, d=wd, h=wh, lens=wlens); a_.update(kw); ks = view(setk, A, nm, s0, s1, tag=name, **a_)
        elif isinstance(kind, str): a_ = dict(h=ch, lens=45, side=side, spk=kind); a_.update(kw); ks = view(setk, A, [kind], s0, s1, tag=name, **a_); side = -side
        else: a_ = dict(h=ch + 0.1, lens=40, side=side); a_.update(kw); ks = view(setk, A, list(kind), s0, s1, tag=name, **a_); side = -side
        if keys_: keys_.append(None)
        keys_.extend(ks)
    ST.no_direct = True
    try: return shot(name, secs, setk, cut(keys_), A, look, lines, who=who, after=after)
    finally: ST.no_direct = False
TW = SETS["TOWN"][1]; HM = SETS["HOME"][1]; DN = SETS["DINER"][1]
if hasattr(g2, "set_day") and "day_text" in TW: g2.set_day(TW, "FRIDAY", work=False)      # ep3 = Friday, the Day Off (NOTES day plan, script v3); text is not keyable, one value per episode
KG = ["JackGim", "WilliamGim", "EmmaGim"]; FOLK = EXN[:30]
def town_base(lamp_e=6.0, night=False):
    for g in TW["lamps"]: glowk(g, 0, lamp_e); ekey(own(g), ST.f1, lamp_e)
    lights(TW["lights"], 220 if night else 70)
    for f in range(ST.f0, ST.f1 + 1, 12): keyv(TW["bolt"], "rotation_euler", f, (0, 0, f * 0.03)); keyv(TW["bolt"], "location", f, (0, 0, 1.75 + 0.08 * math.sin(f * 0.05)))
def stroll(A, names, seed, t_end, lanes=(-1.7, -1.0, 1.0, 1.7), x_range=(-30, 30)):
    r = random.Random(seed)
    for i, n in enumerate(names):
        d = 1 if r.random() < 0.5 else -1; y = lanes[i % len(lanes)] + r.uniform(-0.2, 0.2); x0 = r.uniform(*x_range); sp = r.uniform(0.7, 1.1)
        A[n] = Act(x0, y, E if d > 0 else W_).go(0, t_end, x0 + d * sp * t_end, y, "walk")
def pix_on():
    for i, p in enumerate(TW["pix"]):
        keyv(p, "scale", 1, (0, 0, 0)); keyv(p, "scale", ST.f0, (1, 1, 1)); keyv(p, "scale", ST.f1, (1, 1, 1)); keyv(p, "scale", ST.f1 + 1, (0, 0, 0))
def dark_edge():
    glowk(TW["edge_lamp"], 0, 0.0); glowk(TW["edge_lamp"], 99, 0.0)
FW = []
def burst(t, x, y, z, col, n=10):
    """A firework: a glowing core and a ring of sparks that fly out and vanish (inside after=)."""
    r = random.Random(int(t * 100 + x)); R0 = SETS["TOWN"][0]
    for k in range(n):
        a = 2 * pi * k / n; s = gc.prim("sphere", (0.17,) * 3, (x, y, z), gs.glow(col, 22), R0)
        f0 = ST.fr(t); f1 = ST.fr(t + 1.2)
        for f, v in ((1, (0, 0, 0)), (f0 - 1, (0, 0, 0)), (f0, (1, 1, 1)), (f1, (0.4, 0.4, 0.4)), (f1 + 1, (0, 0, 0))): keyv(s, "scale", f, v)
        keyv(s, "location", f0, (x, y, z)); keyv(s, "location", f1, (x + 2.2 * math.cos(a), y + 0.6 * r.uniform(-1, 1), z + 2.2 * math.sin(a) - 0.5))

def podium(secs, x=0.3, y=-2.0):
    """ep3 fix 12/24: a low wooden crate stage in front of the fountain, so the Mayor stands above the crowd (only during this shot)."""
    R0 = SETS["TOWN"][0]; wd = gc.mat((0.55, 0.36, 0.2), 0.8); trim = gc.mat((0.8, 0.25, 0.22), 0.6)
    for o in (gc.prim("cube", (0.62, 0.5, 0.15), (x, y, 0.15), wd, R0), gc.prim("cube", (0.64, 0.02, 0.06), (x, y - 0.51, 0.22), trim, R0)): appear(o, 0, secs)
# =================================================================== CHAPTER 5: HOME SIDE
# 1. hand-off 2->3: the dead lamp at the edge of the map, nobody in frame
def pix_drift():                                                 # ep3 fix 12/24: small pixels, each on its own bob and spin (was one rigid magenta cluster)
    r = random.Random(12)
    for i, p in enumerate(TW["pix"]):
        b = p.location.copy(); ph = r.uniform(0, 6.3); sp = r.uniform(0.6, 1.3); k = r.uniform(0.35, 0.55)
        keyv(p, "scale", 1, (0, 0, 0)); keyv(p, "scale", ST.f0 - 1 if ST.f0 > 1 else 1, (0, 0, 0)); keyv(p, "scale", ST.f1 + 1, (0, 0, 0))
        for f in range(ST.f0, ST.f1 + 1, 6):
            t = (f - ST.f0) / 24.0; keyv(p, "scale", f, (k, k, k))
            keyv(p, "location", f, (b.x + 0.12 * math.sin(t * sp + ph), b.y + 0.12 * math.cos(t * sp * 0.8 + ph), b.z + 0.1 * math.sin(t * sp * 1.4 + ph)))
            keyv(p, "rotation_euler", f, (t * sp * 0.7 + ph, t * sp * 0.4, ph))
        keyv(p, "location", ST.f1 + 1, tuple(b))
def a(): town_base(6.0, night=True); dark_edge(); pix_drift()
shot("dark_lamp", 5, "TOWN", [(0, (34.2, -1.9, 1.05), (38.5, 0, 1.55), 35), (5, (32.6, -0.9, 1.3), (38.5, 0, 1.5), 30)], {}, "night", after=a)    # ep3 fix 12/24: lamp and pixels readable; slow pull back along the street
# 2. morning at the Dottersons': Dot wakes the kids
A = stand({"JackGim": (5.1, 4.9, So, "sit_slump", 0.15), "WilliamGim": (6.2, 4.9, So, "sit_slump", 0.15), "EmmaGim": (7.3, 4.9, So, "sit_slump", 0.15),
           "Dot": (1.0, 0.6, N)})
A["Dot"].go(1.0, 4.0, 4.6, 4.0, "run").hop(4.3, 0.35).hop(5.2, 0.35).face(4.2, N)
A["JackGim"].pose(6.5, "startle").pose(7.4, "stand").hop(6.4, 0.3)
A["WilliamGim"].pose(9.5, "stand"); A["EmmaGim"].pose(8.5, "stand")
cover("morning", 16, "HOME", "dawn_in", A, [(5.0, "DOT", "Wake up! Wake up! The new hires are awake!"), (8.6, "JACK", "We are now."),
      (11.0, "DOT", "Mama made energy porridge. It glows!"), (13.8, "WILLIAM", "Porridge should not glow.")], wide=-pi / 2 - 0.3, wnames=KG)
# 3. energy porridge
A = stand({"Mama": (1.6, 3.4, E), "Pops": (2.4, 4.3, So), "Dot": (3.2, 3.6, W_ + 0.3), "JackGim": (2.0, 2.5, N), "WilliamGim": (2.8, 2.5, N), "EmmaGim": (3.3, 2.9, W_ + 0.6)})
A["Mama"].go(0.5, 2.0, 2.0, 3.2, "walk").face(2.2, So).hop(3.0, 0.12).go(3.5, 4.5, 1.6, 3.4, "walk").face(4.6, E)
A["JackGim"].hop(9.5, 0.3).pose(10, "cheer").pose(13, "stand"); A["WilliamGim"].look(15, 18, 0.0, -0.4)
cover("porridge", 24, "HOME", "dawn_in", A, [(1.0, "MAMA", "Eat up. Nobody leaves my table empty."), (4.5, "EMMA", "Thank you, Mrs. Dotterson."),
      (7.0, "MAMA", "Mama. Everyone calls me Mama."), (9.6, "JACK", "This tastes like a level up."), (12.5, "POPS", "That is the energy. Do not spill it."),
      (15.2, "WILLIAM", "It is counting down in the bowl."), (18.0, "POPS", "Everything here counts down. That is why we work."), (21.6, "DOT", "Jack has zero! I checked!")], wide=pi / 2 - 0.45, wh=1.6, ch=1.2, wnames=KG + ["Mama"])
# 4. the energy rule
A = stand({"Pops": (2.4, 4.3, So), "Mama": (1.6, 3.4, E), "Dot": (3.2, 3.6, W_ + 0.3), "JackGim": (2.0, 2.5, N), "WilliamGim": (2.8, 2.5, N), "EmmaGim": (3.3, 2.9, W_ + 0.6)})
A["Pops"].go(4, 6, 2.4, 3.9, "walk"); A["JackGim"].pose(10.5, "scared").pose(13, "stand"); A["EmmaGim"].look(14, 19, -0.5)
cover("energy_rule", 20, "HOME", "dawn_in", A, [(0.6, "POPS", "Energy is money. Energy is food."), (3.4, "POPS", "Run out, and you fade. Grey. Quiet."),
      (6.6, "WILLIAM", "So it is a currency and a health bar."), (9.4, "JACK", "And we have none of either."), (12.4, "MAMA", "Then you earn some. Chef Byte needs hands."),
      (15.6, "EMMA", "We do not have hands."), (17.6, "MAMA", "Neither does Chef. Go on.")], wide=pi / 2 - 0.45, wh=1.6, ch=1.2, wnames=KG + ["Pops"])
# 5. walk to the diner, Dot leading
A = {}; stroll(A, FOLK[:16], 31, 14)
A.update({"Dot": Act(14, -0.6, W_).go(0, 14, 1, -0.6, "walk").hop(5, 0.25).hop(10, 0.25), "JackGim": Act(15.2, -0.2, W_).go(0.3, 14, 2.2, -0.2, "walk"),
          "WilliamGim": Act(15.6, -1.1, W_).go(0.5, 14, 2.6, -1.1, "walk"), "EmmaGim": Act(16.2, -0.6, W_).go(0.4, 14, 3.2, -0.6, "walk")})
scene("walk_diner", 14, "TOWN", "day", A, [(2.0, "DOT", "That is the bakery. That is the hat shop. That is my friend."), (6.2, "JACK", "Which one is your friend?"),
      (8.0, "DOT", "All of them!"), (10.4, "EMMA", "Everyone is so slow and happy."), (12.6, "WILLIAM", "Statistically, suspicious.")], view=-pi / 2 + 0.5, after=lambda: town_base(1.5))
# 6. Chef Byte hires them
A = stand({"ChefByte": (7.7, 3.2, W_), "JackGim": (4.4, 2.6, N), "WilliamGim": (5.2, 2.6, N), "EmmaGim": (6.0, 2.6, N), "Dot": (3.4, 2.2, N + 0.4)})
A["ChefByte"].go(2, 4, 5.2, 3.6, "walk").hop(9, 0.15); A["JackGim"].pose(16, "cheer").pose(18, "stand")
cover("diner_hire", 22, "DINER", "indoor", A, [(0.8, "DOT", "Chef! I brought you workers!"), (3.4, "CHEF", "Workers. Hm. You ever flipped a burger?"),
      (6.6, "JACK", "In a game, a thousand times."), (8.8, "CHEF", "This is a game. Different rules."), (11.6, "WILLIAM", "What does it pay?"),
      (13.4, "CHEF", "Ten energy a plate. Drop one, I keep it."), (16.6, "JACK", "We are going to be rich."), (19.2, "EMMA", "We are going to be fine. Probably.")], wide=-0.5, ch=0.9)
# 7. the lunch rush goes wrong
A = stand({"ChefByte": (7.7, 3.0, W_ + 0.4), "JackGim": (3.2, 3.2, E), "WilliamGim": (6.0, 3.2, W_), "EmmaGim": (2.6, 1.8, E), "Coinz": (2.6, 1.05, E, "sit", 0.22),
           "Towngim1": (5.2, 1.05, W_, "sit", 0.22) if "Towngim1" in GIM else (5.2, 1.05, W_), "Astro": (7.8, 1.05, W_, "sit", 0.22), "Pumpkin": (3.1, 3.8, N, "sit", 0.42), "Boo": (4.1, 3.8, N, "sit", 0.42)})
A.pop("Towngim1", None)
A["JackGim"].go(1, 2.5, 4.4, 2.0, "run").go(3, 4.5, 3.0, 1.4, "run").tumble(0).hop(5.0, 0.45).pose(5.4, "scared").go(6, 8, 6.0, 2.4, "run").hop(12, 0.3).pose(12.4, "fall").pose(14, "stand")
A["EmmaGim"].go(2, 4, 5.0, 1.6, "walk").go(6, 8, 7.4, 1.6, "walk").go(15, 17, 3.0, 1.8, "walk")
A["WilliamGim"].look(4, 10, 0.6).pose(18, "think")
A["ChefByte"].hop(13, 0.2).pose(13.2, "startle").pose(15, "stand")
cover("rush", 30, "DINER", "indoor", A, [(0.8, "CHEF", "Order up! Three shakes, two burgers, one quiz fries!"), (4.6, "JACK", "Got it, got it, got it!"),
      (7.0, "COINZ", "Waiter! I ordered the burger, not the floor."), (10.2, "EMMA", "Jack, left foot. Your other left."), (13.4, "CHEF", "That is two plates. I keep them."),
      (16.8, "JACK", "We are going to be poor."), (19.2, "WILLIAM", "Stop. Everyone stop running."), (22.0, "WILLIAM", "We are doing this wrong. It is a routing problem."),
      (26.0, "EMMA", "Explain it in words a person uses.")], wide=-0.7, wh=1.5, wlens=26, wnames=["ChefByte"] + KG, ch=0.9)
# 8. William's system
A = stand({"ChefByte": (6.9, 2.9, So + 0.55), "JackGim": (3.0, 3.1, E), "WilliamGim": (5.0, 2.6, So), "EmmaGim": (8.3, 2.9, W_), "Coinz": (2.6, 1.05, E, "sit", 0.22), "Astro": (7.8, 1.05, W_, "sit", 0.22)})
A["JackGim"].go(6.1, 7.9, 3.1, 1.6, "run").go(8.4, 10.3, 3.0, 3.1, "walk").go(13.8, 15.6, 3.1, 1.6, "run").go(16.3, 18.4, 3.0, 3.1, "walk")      # ep3 fix 12/24: loops off-beat from Emma
A["EmmaGim"].go(7.4, 9.1, 8.5, 1.9, "walk").go(9.7, 11.6, 8.3, 2.9, "walk").go(15.3, 17.2, 8.5, 1.9, "walk")
A["WilliamGim"].pose(0.8, "point").pose(3.0, "stand").pose(3.8, "point").pose(6.0, "stand").look(7.0, 11.0, 0.6).look(14.0, 17.0, -0.6).pose(19.2, "think")
A["ChefByte"].look(11.0, 12.0, -0.5).hop(12.2, 0.12).pose(19.0, "cheer").pose(21.0, "stand")
cover("system", 22, "DINER", "indoor", A, [(0.6, "WILLIAM", "Jack takes the left booths. Emma, the right."), (3.6, "WILLIAM", "I stand here and call the orders."),
      (6.4, "JACK", "So you stand still and we run."), (8.6, "WILLIAM", "Yes. That is the elegant part."), (12.0, "CHEF", "Huh. Nobody has dropped anything in a minute."),
      (15.4, "EMMA", "One minute is our record."), (18.6, "CHEF", "Kid. You have a head for kitchens.")], wide=-pi / 2 + 0.3, wh=1.5, wlens=26, wnames=["ChefByte"] + KG, ch=0.9,
      plan=[(0, "K", dict(keys=[(0, (0.55, 0.45, 1.75), (5.6, 3.2, 0.45), 32), (3.4, (0.6, 0.5, 1.75), (5.4, 3.1, 0.45), 32)])), (3.4, "WilliamGim", dict(ang=-pi / 2 + 0.1, d=3.4, lens=45)), (6.2, "K", dict(keys=[(6.2, (0.55, 0.45, 1.75), (5.4, 2.6, 0.45), 30), (11.8, (0.75, 0.45, 1.8), (5.9, 2.6, 0.45), 30)])),
            (11.8, "ChefByte", dict(ang=-pi / 2 + 0.35, d=3.3, lens=45, h=0.9)), (15.2, "K", dict(keys=[(15.2, (0.6, 0.45, 1.75), (5.9, 2.7, 0.45), 30), (18.4, (0.7, 0.5, 1.75), (6.1, 2.8, 0.45), 30)])),
            (18.4, ("ChefByte", "WilliamGim"), dict(ang=-pi / 2 + 0.25, h=1.0, lens=38))])      # ep3 fix 12/24: one side of the counter, three setups
# 9. pay day
A = stand({"Coinz": (4.2, 2.2, N), "JackGim": (3.6, 3.2, So), "WilliamGim": (4.4, 3.4, So), "EmmaGim": (5.2, 3.2, So), "ChefByte": (6.6, 2.5, W_ + 0.6)})
A["Coinz"].hop(1.5, 0.2); A["JackGim"].hop(7.5, 0.35).pose(7.8, "cheer").pose(10, "stand"); A["EmmaGim"].hop(8.0, 0.25)
def a():
    for k, (x, y) in enumerate(((3.6, 3.2), (4.4, 3.4), (5.2, 3.2))):
        b = gc.prim("cube", (0.06, 0.02, 0.11), (x, y, 1.25), gs.glow((1.0, 0.85, 0.2), 6), SETS["DINER"][0], rot=(0, 0.5, 0)); appear(b, 4.5 + 0.4 * k, 9.5)
cover("pay", 16, "DINER", "indoor", A, [(0.4, "COINZ", "Best service I ever had after the worst service I ever had."), (4.6, "COINZ", "Thirty energy each. Do not spend it on hats."),
      (8.4, "JACK", "We are going to spend it on hats."), (10.8, "WILLIAM", "Thirty is enough for three porridges and change."), (13.8, "EMMA", "Thank you. Really.")], wide=pi - 0.5, after=a)
# 10. Sprocket late again, carrying festival crates
A = {}; stroll(A, FOLK[:12], 32, 18)
A.update({"Sprocket": Act(-12, 0.6, E).go(0, 5, -2, 0.6, "run").hop(5.2, 0.4).pose(5.5, "scared").pose(7, "stand").go(14, 18, 14, 0.8, "run"),
          "JackGim": Act(1.5, -0.4, W_), "WilliamGim": Act(2.3, -0.9, W_), "EmmaGim": Act(1.6, -1.4, W_)})
A["JackGim"].look(0, 5, 0.6)
scene("sprocket_late", 18, "TOWN", "day", A, [(1.0, "SPROCKET", "Coming through! Bunting! Very urgent bunting!"), (6.0, "JACK", "Sprocket! What is the rush?"),
      (8.0, "SPROCKET", "Tomorrow is Bolt Day. No games. No players. Day off!"), (11.6, "EMMA", "A whole day off?"), (13.4, "SPROCKET", "The best day! I am late for it already!")],
      view=-pi / 2 - 0.4, after=lambda: town_base(1.5))
# 11. Pops at the corner shop: what a day off is
A = stand({"Pops": (21, 3.6, So), "JackGim": (20.2, 1.4, N), "WilliamGim": (21.0, 1.2, N), "EmmaGim": (21.8, 1.4, N), "Dot": (22.6, 2.4, W_)})
A["Dot"].hop(12, 0.3).hop(13, 0.3)
cover("dayoff", 20, "TOWN", "dusk", A, [(0.6, "POPS", "Once a week the server sleeps. No players log in."), (4.2, "POPS", "No game faces. No eyebrows. We just live."),
      (8.0, "WILLIAM", "So it is a weekend. For a video game."), (11.0, "DOT", "There are fireworks! And a race! And hats!"), (14.6, "JACK", "Best. Job. Ever."),
      (17.0, "EMMA", "We should be looking for a way home.")], wide=0.35, wlens=30, after=lambda: town_base(3.5))
# 12. setting up the festival at dusk
A = {}; r_ = random.Random(4)
for i, n in enumerate(FOLK[:18]):
    x = -16 + i * 1.8; tx = x + r_.uniform(-1, 1); tx = tx if abs(tx) > 2.4 else math.copysign(2.6, tx or 1)
    y0 = 3.2 if abs(x) < 4.5 else r_.choice((-3.2, 3.2)); A[n] = Act(x, y0, N if i % 2 else So).go(1 + r_.uniform(0, 3), 6 + r_.uniform(0, 4), tx, r_.uniform(-1.5, 1.5), "walk").hop(12 + r_.uniform(0, 4), r_.uniform(0.15, 0.32))
A["Sprocket"] = Act(-6, 0.3, E).go(0, 6, -2.2, 1.9, "run").go(8, 13, -4, 1, "run").go(14, 19, 6, -1.9, "run")
A["MayorPip"] = Act(0.3, -2.0, So, "stand", 0.33).look(2.0, 6.0, 0.7).pose(2.2, "point").pose(4.4, "stand").look(10.4, 13.0, -0.6).pose(10.6, "point").pose(12.6, "stand").hop(7.6, 0.12).look(7.4, 9.6, -0.5).hop(15.0, 0.15)    # ep3 fix 12/24: was inside the fountain
cover("setup", 19, "TOWN", "dusk", A, [(2.0, "MAYOR", "Lanterns left! Bunting right! Confetti, wait for it!"), (7.0, "SPROCKET", "Which right? Your right or my right?"),
      (10.4, "MAYOR", "The festival right, Sprocket!"), (14.0, "SPROCKET", "Got it. No idea. Got it.")], wide=-pi / 2 + 0.3, wh=1.6, wlens=28, after=lambda: (town_base(4.5), podium(19)), wnames=["MayorPip", "Sprocket"],
      plan=[(0, "K", dict(keys=[(0, (2.5, -4.8, 1.95), (-0.9, 0.3, 0.7), 22), (1.8, (2.35, -4.75, 1.95), (-1.0, 0.3, 0.7), 22)])), (1.8, "MayorPip", dict(ang=-pi / 2 + 0.25, d=3.6)),
            (6.8, "K", dict(keys=[(6.8, (2.4, -4.8, 1.9), (-1.2, 0.4, 0.7), 22), (10.2, (2.1, -4.7, 1.9), (-1.6, 0.5, 0.7), 22)])), (10.2, "MayorPip", dict(ang=-pi / 2 + 0.25, d=3.6)),
            (13.6, "K", dict(keys=[(13.6, (2.0, -4.8, 1.85), (0.0, 0.2, 0.7), 24), (19.0, (2.7, -4.6, 1.85), (2.2, 0.0, 0.7), 24)]))])      # ep3 fix 12/24: keyed wides, Mayor lower foreground, one side      # ep3 fix 12/24: no axis reversals
# 13. Dot and Jack at bedtime
A = stand({"JackGim": (5.1, 4.9, So, "sit", 0.15), "Dot": (4.4, 4.2, E), "WilliamGim": (6.2, 4.9, So, "sit", 0.15), "EmmaGim": (7.3, 4.6, N)})
A["Dot"].hop(3, 0.2).hop(15, 0.25); A["EmmaGim"].look(0, 24, 0.0, 0.3)
cover("bedtime", 24, "HOME", "night", A, [(0.6, "DOT", "Jack. Jack. What are players like?"), (3.4, "JACK", "Players? Loud. Fast. They never read the rules."),
      (6.8, "DOT", "Are you a player?"), (8.4, "JACK", "I am the best player in my whole school."), (11.4, "WILLIAM", "Third best. I keep the spreadsheet."),
      (14.4, "DOT", "When I grow up I want to be a player."), (17.6, "JACK", "Kid, when you grow up, you will be better than me."), (21.4, "DOT", "Nobody is better than you.")], wide=-pi / 2 - 0.4)
# 14. Emma at the window
A = stand({"EmmaGim": (5.9, 3.8, N), "WilliamGim": (3.6, 2.8, E + 0.4)})
A["WilliamGim"].go(0.3, 2.2, 4.5, 3.7, "walk").face(2.3, -0.55); A["EmmaGim"].face(2.4, pi + 0.6)
cover("window", 20, "HOME", "night", A, [(0.8, "WILLIAM", "You are counting something."), (2.6, "EMMA", "Hours. My mom gets home from her shift at midnight."),
      (6.4, "WILLIAM", "Time here runs slower. I timed the moon."), (9.4, "EMMA", "How much slower?"), (11.0, "WILLIAM", "One day here is about nine minutes there."),
      (14.6, "EMMA", "Then we still have time."), (16.4, "WILLIAM", "We do. Jack is just spending it on hats.")], wide=-pi / 2)

# =================================================================== CHAPTER 6: DAY OFF
# 15. Bolt Day opens
A = {}; crowd(A, FOLK[:26], 15, (-8, 8, -4.7, -2.9), face=N, cheer_at=(4, 15))
A.update(trio(-2.4, -1.6, N + 0.3)); A["Dot"] = Act(-3.4, -1.4, N); A["MayorPip"] = Act(0.3, -2.0, So, "stand", 0.33); A["Sprocket"] = Act(3.0, -1.4, N)
A["MayorPip"].pose(3, "cheer").pose(6, "stand")
def a(): town_base(2.0); podium(26); burst(4, -4, 3, 6, (1.0, 0.8, 0.3)); burst(4.6, 4, 3, 6.5, (0.4, 0.9, 1.0))
scene("bolt_day", 26, "TOWN", "day", A, [(1.0, "MAYOR", "Citizens of Gimtopia! Happy Bolt Day!"), (5.6, "SPROCKET", "Confetti! Now! Was that now?"),
      (9.0, "JACK", "There is a whole festival. For a day off."), (12.2, "DOT", "Every week! Every single week!"), (16.0, "WILLIAM", "This is a very well-run server."),
      (19.4, "EMMA", "Look at them. Nobody is wearing a game face."), (23.0, "JACK", "No eyebrows. Just vibes.")], view=-pi / 2 - 0.2, dist=8, after=a)
# 16. the Mayor's speech
A = {}; crowd(A, FOLK[:26], 16, (-8, 8, -4.7, -2.9), face=N)
A.update(trio(-2.4, -1.6, N + 0.3)); A["MayorPip"] = Act(0.3, -2.0, So, "stand", 0.33); A["NanaGloop"] = Act(4.4, -2.6, N)
A["MayorPip"].pose(6, "point").pose(9, "stand").hop(17, 0.2).pose(17.2, "cheer").pose(20, "stand")
cover("speech", 22, "TOWN", "day", A, [(0.6, "MAYOR", "One year ago, the server crashed for an hour."), (4.0, "MAYOR", "And we survived! Mostly! Ahem."),
      (7.2, "MAYOR", "Today, we celebrate not crashing!"), (10.0, "NANA", "He gives this speech every week."), (12.6, "EMMA", "Does it ever change?"),
      (14.2, "NANA", "The number of years."), (16.4, "MAYOR", "Let the games, that are not games, begin!")], wide=-pi / 2 + 0.45, wh=1.7, wlens=28, wnames=["MayorPip", "EmmaGim", "NanaGloop", "JackGim"], after=lambda: (town_base(2.0), podium(22)))
# 17. DJ Loop
A = {}; crowd(A, FOLK[:24], 17, (-5, 5, -1.5, 1.5), face=None, cheer_at=(1, 5, 9, 13, 17)); A["DJLoop"] = Act(0, 2.5, So, "cheer")
A.update(trio(5.6, -0.6, W_ + 0.4, "cheer")); A["JackGim"].hop(3, 0.3).hop(7, 0.3); A["WilliamGim"].pose(0, "stand").pose(12, "cheer")
cover("dj", 18, "TOWN", "day", A, [(0.6, "LOOP", "Bolt Day! Hands up! Okay, nobody has hands. Eyes up!"), (5.0, "JACK", "This guy is amazing."),
      (7.4, "WILLIAM", "I do not dance. I oscillate."), (10.6, "EMMA", "That is dancing, William."), (13.0, "LOOP", "New kids! Show me your bounce!")], wide=-pi / 2 + 0.6, wh=1.7, wlens=28, after=lambda: town_base(2.0))
# 18. the hat stall
A = stand({"Coinz": (-6, 3.4, So), "JackGim": (-6.8, 1.6, N), "WilliamGim": (-6.0, 1.4, N), "EmmaGim": (-5.2, 1.6, N), "Dot": (-4.4, 1.9, W_ + 0.6)})
A["JackGim"].hop(4, 0.2).look(5, 9, 0.5).hop(14, 0.25).pose(20, "cheer").pose(22, "stand")
cover("hats", 28, "TOWN", "day", A, [(0.6, "COINZ", "Hats! Skins! Everything thirty energy!"), (3.4, "JACK", "Everything? Like, everything?"),
      (5.6, "WILLIAM", "Everything we own is thirty energy, Jack."), (8.6, "JACK", "Then everything is a fair price."), (11.0, "EMMA", "We need that for food."),
      (13.4, "DOT", "Get the crown one! Get the crown one!"), (16.4, "COINZ", "Crown is ninety. Crowns are always ninety."), (19.4, "JACK", "Fine. Just looking. Looking is free?"),
      (22.4, "COINZ", "Looking is two."), (24.4, "WILLIAM", "He is not joking. Check your counter.")], wide=-0.2, wlens=30, after=lambda: town_base(2.0))
# 19. the race is announced
A = {}; crowd(A, FOLK[:20], 19, (-14, -6, -3.6, -2.6), face=E)
A.update(stand({"MayorPip": (-10, 0.6, So), "JackGim": (-11.0, -1.0, N), "WilliamGim": (-10.2, -1.2, N), "EmmaGim": (-9.2, -1.6, N), "CaptainFlag": (-8.4, -0.6, W_)}))
A["JackGim"].hop(9, 0.3).go(11, 13, -12, 0.0, "walk").face(13.5, E); A["WilliamGim"].go(13, 15, -12, -0.9, "walk").face(15.5, E)
cover("race_call", 18, "TOWN", "day", A, [(0.6, "MAYOR", "The Bolt Dash! From the bakery to the fountain!"), (4.4, "FLAG", "Winner gets fifty energy. Losers get exercise."),
      (8.0, "JACK", "Fifty! I am in."), (10.0, "EMMA", "Jack, you have run once. This morning. Into a wall."), (13.4, "WILLIAM", "I am in too."), (15.0, "JACK", "You? You walk like a calculator.")],
      wide=0.4, wh=1.4, wlens=30, after=lambda: town_base(2.0))
# 20. the race
A = {}; crowd(A, FOLK[:20], 20, (-14, 6, -3.8, -3.0), face=N, cheer_at=(3, 14, 26))
racers = ["JackGim", "Astro", "Orbit", "Glorb", "Rocketeer"]
for i, n in enumerate(racers):
    st_ = (0.0, 0.55, 0.2, 0.95, 0.4)[i]; sp_ = (0.0, 0.9, -0.5, 1.6, 0.4)[i]      # ep3 fix 12/24: launch beats 0-0.95 s apart, uneven paces, crouch-and-spring starts
    A[n] = Act(-25 - (0.0, 0.35, -0.15, 0.5, 0.1)[i], -1.6 + i * 0.6 + (0.0, 0.08, -0.06, 0.1, -0.04)[i], E + (-0.15, 0.1, 0.0, 0.2, -0.08)[i]).look(0.4 + 0.1 * i, 1.2 + st_, 0.25 * (-1) ** i)
    A[n].hop(1.75 + st_, 0.16 + 0.04 * (i % 3), 0.45).go(2.0 + st_, 9.0 + sp_ + i * 0.3, -9.0 + 0.5 * i - 0.6 * (i % 2), -1.6 + i * 0.6, "run").go(9.6 + sp_ + i * 0.3, 27.4 + i * 0.5, -2.6, -1.6 + i * 0.6, "run")      # finish short of the fountain rim (floorcheck)
A["JackGim"] = Act(-25.2, -1.6, E).hop(1.55, 0.22, 0.45).go(1.8, 7.6, -15, -1.6, "run").go(8, 13, -12, -2.0, "run").hop(13.2, 0.4).go(14, 27, -1.6, -1.6, "run")    # ep3 fix 12/24: own lane (shared Astro's)
A["WilliamGim"] = Act(-25, 0.6, E).go(2.0, 6, -23, 0.6, "walk").face(6.2, E - 0.25).go(7, 26, -1.4, 1.4, "run").pose(26.6, "stand")
A["EmmaGim"] = Act(-1.0, 2.8, So, "cheer")      # ep3 fix 12/24: was standing in the kerb (floorcheck)
A["Pumpkin"].pose(0, "stand")
cover("race", 32, "TOWN", "day", A, [(0.6, "FLAG", "Ready! Set! Dash!"), (5.0, "JACK", "See you at the finish, slowpoke!"), (9.0, "WILLIAM", "The street curves. I do not."),
      (13.4, "JACK", "Who put a bench there?"), (17.4, "EMMA", "William is cutting across the plaza!"), (21.0, "JACK", "That is cheating!"),
      (23.4, "WILLIAM", "That is a hypotenuse!"), (27.6, "FLAG", "Winner! The one with the glasses!")],
      plan=[(0, tuple(racers) + ("WilliamGim",), dict(ang=-0.45, h=1.3, lens=30)), (4.8, "JackGim", dict(ang=-0.5, d=3.6)), (8.8, "WilliamGim", dict(d=3.6, spk="WilliamGim")), (13.0, ("JackGim", "Astro"), dict(ang=-0.6, lens=35)),
            (17.2, "EmmaGim", {}), (20.6, "JackGim", dict(ang=-0.4, d=3.6)), (23.2, "WilliamGim", dict(ang=0.6, d=3.6)), (27.2, ("WilliamGim", "EmmaGim", "JackGim"), dict(ang=-pi / 2 - 0.3, h=1.2, lens=32))], after=lambda: town_base(2.0))
# 21. after the race
A = stand({"WilliamGim": (-1.4, 1.4, So), "JackGim": (-1.6, -1.0, N, "scared"), "EmmaGim": (-0.6, 2.0, So), "CaptainFlag": (-2.6, 1.6, E)})
A["JackGim"].pose(3, "stand")
def a():
    town_base(2.0); b = gc.prim("cube", (0.07, 0.02, 0.13), (-1.4, 1.4, 1.3), gs.glow((1.0, 0.85, 0.2), 7), SETS["TOWN"][0], rot=(0, 0.5, 0)); appear(b, 3.0, 18)
cover("race_after", 18, "TOWN", "day", A, [(0.6, "JACK", "Rematch. Straight line. No geometry."), (3.6, "WILLIAM", "Everything is geometry, Jack."), (6.4, "FLAG", "Fifty energy, son. Spend it wisely."),
      (9.6, "WILLIAM", "I will. Porridge for three days."), (12.6, "EMMA", "Or one crown."), (14.4, "WILLIAM", "I am not buying Jack a crown.")], wide=pi + 0.5, wh=1.3, after=a)
# 22. the best thing that ever happened
A = stand({"JackGim": (10.2, 2.7, So, "sit", 0.25), "WilliamGim": (10.8, 2.7, So, "sit", 0.25), "EmmaGim": (11.6, 1.8, W_)})
A["JackGim"].hop(10, 0.15).pose(10.2, "cheer").pose(12, "sit"); A["EmmaGim"].look(14, 24, 0.4)
cover("best_thing", 24, "TOWN", "dusk", A, [(0.8, "JACK", "No homework. No bus. Porridge that glows."), (4.6, "JACK", "Getting stuck here is the best thing that ever happened to me."),
      (9.4, "WILLIAM", "You lost a race to a calculator today."), (12.0, "JACK", "Best day ever. Ask me tomorrow."), (15.6, "EMMA", "Jack. My mom thinks we are at the library."),
      (19.4, "JACK", "We will go home. Just not yet.")], wide=-pi / 2 - 0.45, after=lambda: town_base(5.0))
# 23. Emma's quiet
A = stand({"JackGim": (10.2, 2.7, So, "sit", 0.25), "WilliamGim": (10.8, 2.7, So, "sit", 0.25), "EmmaGim": (12.4, 0.9, E)})
A["JackGim"].pose(6, "stand").go(6.5, 9.5, 11.6, 1.2, "walk").face(9.8, E)
scene("emma_quiet", 28, "TOWN", "dusk", A, [(1.0, "EMMA", "You keep saying not yet."), (3.4, "JACK", "Because it is cool here. Admit it."), (6.8, "EMMA", "It is cool. It is also not home."),
      (10.4, "JACK", "Home is a test on Friday and Tyler at my locker."), (14.4, "EMMA", "Home is my mom checking my room when she gets back."),
      (18.4, "EMMA", "If I am not there, she will be scared."), (21.4, "JACK", "Okay. Okay. We find the way home. I promise."), (25.6, "EMMA", "Good.")], view=-pi / 2 - 0.4, after=lambda: town_base(5.0))
# 24. fireworks
A = {}; crowd(A, FOLK[:26], 24, (-9, 9, -3.5, -2.2), face=N, cheer_at=(2, 8, 14, 22))
A.update(trio(-1.2, -1.6, N + 0.2)); A["Dot"] = Act(-2.2, -1.6, N); A["NanaGloop"] = Act(3.4, -3.0, N)
def a():
    town_base(6.0, night=True)
    for t, x, z, c in ((1, -5, 7, (1.0, 0.4, 0.4)), (3, 3, 8, (0.4, 0.9, 1.0)), (5.5, -1, 9, (1.0, 0.85, 0.3)), (8, 6, 7.5, (0.7, 0.5, 1.0)), (11, -6, 8, (0.4, 1.0, 0.5)),
                       (14, 0, 10, (1.0, 0.6, 0.2)), (17, 4, 8, (1.0, 0.4, 0.8)), (20, -3, 9, (0.4, 0.9, 1.0)), (24, 1, 11, (1.0, 0.9, 0.5)), (26, -5, 8, (1.0, 0.5, 0.4))):
        burst(t, x, 6, z, c, 12)
cover("fireworks", 30, "TOWN", "night", A, [(3.0, "DOT", "Ooooh."), (6.4, "WILLIAM", "Pretty. And inefficient."), (9.6, "EMMA", "Shh. Just watch them."),
      (16.0, "JACK", "Emma. Thanks for keeping us honest."), (19.6, "EMMA", "Somebody has to."), (23.6, "DOT", "The big one! The big one!")],
      plan=[(0, "K", dict(keys=[(0, (2.3, -4.7, 1.3), (0.6, 4, 3.6), 20), (5.8, (2.1, -4.7, 1.3), (0.6, 4, 3.8), 20)])), (5.8, ("WilliamGim", "JackGim", "EmmaGim", "Dot"), dict(ang=pi / 2 + 0.5, h=1.0)), (12.3, "K", dict(keys=[(12.3, (2.3, -4.7, 1.3), (0.6, 4, 3.8), 20), (15.6, (2.1, -4.7, 1.3), (0.6, 4, 4.0), 20)])),
            (15.6, ("JackGim", "EmmaGim"), dict(ang=pi / 2 - 0.4, h=0.9, spk="JackGim")), (21.2, "K", dict(keys=[(21.2, (2.3, -4.7, 1.3), (0.6, 4, 3.8), 20), (23.3, (2.1, -4.7, 1.3), (0.6, 4, 3.9), 20)])), (23.3, "Dot", {}),
            (26.0, "K", dict(keys=[(26.0, (2.3, -4.7, 1.3), (0.6, 4, 3.9), 20), (30, (2.1, -4.7, 1.3), (0.6, 4, 4.3), 20)]))], after=a)
# 25. Nana gathers them at the fountain (hand-off 3->4)
A = stand({"NanaGloop": (3.4, -3.0, N), "JackGim": (-0.6, -2.2, N), "WilliamGim": (0.6, -2.2, N), "EmmaGim": (-1.6, -2.4, N), "Dot": (-2.4, -2.0, N)})
A["NanaGloop"].go(2, 6, 0, -2.0, "walk").face(6.2, So)
A["JackGim"].go(8, 11, 0, -3.6, "walk").face(11.2, N); A["WilliamGim"].go(8.4, 11.4, 1.2, -3.4, "walk").face(11.6, N)
A["EmmaGim"].go(8.2, 11.2, -1.2, -3.4, "walk").face(11.4, N); A["Dot"].go(9, 12, 2.0, -3.0, "walk").face(12.2, N * 0.9)
def a(): town_base(6.0, night=True)
cover("gather", 26, "TOWN", "night", A, [(1.0, "NANA", "Children. Come and sit by the fountain."), (6.6, "NANA", "You have seen our happy day. Now you should hear how this place began."),
      (12.6, "DOT", "The old story! Nana never tells the old story!"), (16.4, "NANA", "Because it is not a happy one, little Dot."), (20.6, "JACK", "We are listening.")],
      plan=[(0, "W", dict(ang=-pi / 2 + 0.9, h=1.4)), (2.0, "NanaGloop", dict(d=3.6)), (6.4, "NanaGloop", dict(side=-1)), (9.5, "W", dict(ang=pi / 2 + 1.0, h=1.5)), (12.5, "Dot", {}), (16.3, "NanaGloop", {}), (19.0, "K", dict(keys=[(19.0, (3.35, 0.56, 1.85), (0.4, -3.08, 0.5), 32), (26, (3.49, 0.44, 1.85), (0.4, -3.08, 0.5), 32)]))], after=a)
