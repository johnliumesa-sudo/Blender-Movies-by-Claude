# Episode 5 "The Way Home": ch.9 The Council, ch.10 Gearing Up. Starts on hand-off 4->5, ends on 5->6.
import gk_sets3 as g3
SET_LIST = [("TOWN", g2.town, (0, 0, 0)), ("COUNCIL", g3.council, (300, 0, 0)), ("SHOP", g3.shop, (600, 0, 0)), ("HOME", g2.home, (900, 0, 0)), ("GATE", g2.gate, (1200, 0, 0))]
EXN = [e[0] for e in gc.EXTRAS]
# 2.39:1 (temp-ep5 1224, per Nightshade): true 1920x804 output, horizontal sensor fit, so the lens keeps the same horizontal field of view as the old 1080 band.
S.render.resolution_x, S.render.resolution_y = 1920, 804; S.render.use_border = False; S.render.use_crop_to_border = False
S.camera.data.sensor_fit = "HORIZONTAL"; S.camera.data.sensor_width = 36.0
GIMS = [gc.JACK_GIM, gc.WILL_GIM, gc.EMMA_GIM] + gc.NAMED + [g for g in gc.NAMED2 if g[0] in ("ElderKilo", "JudgeRam", "CouncilorMeg", "OfficerPing", "PostgimZip", "BakerCrumb")] + gc.EXTRAS[:24] + gc.EXTRAS2[:4]
# ==== SHOTS
import gk_fx as fx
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
    names = [n for n in names if n in A]; tm = (t0 + t1) / 2; th = 18.0 / lens; lens0 = lens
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
                hitd = None; L_ = 1.0
                for tq in (t0, tm, t1):                         # a wall between the group and the camera at any moment of the hold: come in front of it and widen the lens
                    o_ = cen(tq) + Vector((0, 0, 0.6)); dv = cen(tq) + off - o_; L_ = dv.length; dn = dv / L_; o2 = o_ + Vector(ORG[setk]); rem = L_ + 0.5
                    for _ in range(8):
                        hit, loc, nrm, idx, ob, mw = S.ray_cast(DG(), o2, dn, distance=rem)
                        if not hit: break
                        if not _charobj(ob): hd_ = L_ + 0.5 - rem + (loc - o2).length; hitd = hd_ if hitd is None else min(hitd, hd_); break
                        st = (loc - o2).length + 0.04; o2 = loc + dn * 0.04; rem -= st
                        if rem <= 0: break
                if hitd is not None:
                    k_ = max(0.2, (hitd - 0.7) / L_); off = Vector((off.x * k_, off.y * k_, off.z)); ln = max(18.0, lens * max(k_, 0.5)); cost += 0.5 * max(0.0, 0.55 - k_) + 0.1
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
    return [(t0, tuple(c0 + off), tuple(c0 + tzv), lens), (t1, tuple(c1 + off + rt * (wob if lens == lens0 else 0.0)), tuple(c1 + tzv), lens)]
def cover(name, secs, setk, look, A, lines=(), wide=None, plan=None, after=None, who=None, wd=None, wh=1.1, wlens=32, maxhold=7.0, wnames=None, ch=0.8, kcam=None):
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
        if kcam and isinstance(kind, str) and kind in kcam: ks = kcam[kind](A, s0, s1)
        elif kind == "K": ks = [(s0 if i_ == 0 else k_[0],) + tuple(k_[1:]) for i_, k_ in enumerate(kw["keys"])]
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
def _room(setk, x0, x1, y1, h, col):
    """Close a three-walled set: a front wall with a door and a ceiling the lights ignore, so no camera angle shows sky indoors."""
    R0 = SETS[setk][0]; wm = gs.noise_mat(col, tuple(c * 0.92 for c in col), 4, 0.8, 0.05)
    for a_, b_ in (((x0, -0.1, 0), (-1.0, 0, h)), ((1.0, -0.1, 0), (x1, 0, h)), ((-1.0, -0.1, 2.0), (1.0, 0, h))): w = gs.box(R0, a_, b_, wm, 0); w.visible_shadow = False
    d = gs.box(R0, (-1.0, -0.06, 0), (1.0, 0.03, 2.0), gc.mat((0.4, 0.26, 0.18), 0.6), 0.02); d.visible_shadow = False
    ce = gc.prim("cube", ((x1 - x0) / 2, y1 / 2, 0.05), ((x0 + x1) / 2, y1 / 2, h + 0.05), gs.MAT["white"], R0, bevel=0); ce.visible_shadow = False; ce.visible_diffuse = False; ce.visible_glossy = False
def fixed_cam(who, pos, lens=55, tz=0.55):
    """A hand-placed camera (set-local pos) that keeps actor(s) `who` in frame: for spots where no front angle is free (the council table, the shop counter)."""
    names = [who] if isinstance(who, str) else list(who)
    def f(A, s0, s1):
        c0 = sum((A[n].pos(s0) for n in names), Vector()) / len(names); c1 = sum((A[n].pos(s1) for n in names), Vector()) / len(names)
        return [(s0, pos, (c0.x, c0.y, c0.z + tz), lens), (s1, (pos[0] * 0.94, pos[1] + 0.1, pos[2]), (c1.x, c1.y, c1.z + tz), lens)]
    return f
KC = {"JackGim": fixed_cam("JackGim", (-3.6, 4.7, 1.05), 50), "EmmaGim": fixed_cam("EmmaGim", (-3.9, 4.2, 1.0), 50), "WilliamGim": fixed_cam("WilliamGim", (3.7, 4.7, 1.05), 50)}
KCW = dict(KC); KCW["W"] = fixed_cam(KG, (3.9, 4.6, 1.2), 34)
KCL = dict(KC); KCL["WilliamGim"] = fixed_cam("WilliamGim", (-3.6, 4.9, 1.1), 50)
KS = {"JackGim": fixed_cam("JackGim", (-3.6, 7.9, 1.9), 50), "EmmaGim": fixed_cam("EmmaGim", (-3.8, 7.8, 1.8), 50), "WilliamGim": fixed_cam("WilliamGim", (5.3, 7.0, 1.5), 50)}
_room("COUNCIL", -7, 7, 12, 4.5, (0.55, 0.45, 0.65)); _room("SHOP", -6, 6, 9, 3.4, (0.42, 0.3, 0.62)); bpy.context.view_layer.update()
def _shop_dress():                                              # temp-ep5 1224: purple walls (the upgrade-shop reference is a purple panel), so yellow Coinz reads; a step he stands on; tags face the counter-side lenses
    R0 = SETS["SHOP"][0]; wm_ = gs.noise_mat((0.42, 0.3, 0.62), (0.36, 0.25, 0.55), 5, 0.75, 0.05)
    for o in R0.children:
        if o.type == "MESH" and o.dimensions.z > 3.3 and min(o.dimensions.x, o.dimensions.y) < 0.2: o.data.materials[0] = wm_
    gs.box(R0, (-0.45, 6.95, 0), (1.05, 7.9, 0.69), gc.mat((0.35, 0.22, 0.15), 0.6), 0.03)
    for o in SH_["prices"].values(): o.rotation_euler.z += math.pi
SH_ = SETS["SHOP"][1]; _shop_dress()
TW = SETS["TOWN"][1]; CO = SETS["COUNCIL"][1]; SH = SETS["SHOP"][1]; HM = SETS["HOME"][1]; GT = SETS["GATE"][1]; TR = SETS["TOWN"][0]
KG = ["JackGim", "WilliamGim", "EmmaGim"]; FOLK = EXN[:24]
def town_base(lamp_e=1.5):
    for g in TW["lamps"]: glowk(g, 0, lamp_e); ekey(own(g), ST.f1, lamp_e)
    lights(TW["lights"], 70)
    for f in range(ST.f0, ST.f1 + 1, 12): keyv(TW["bolt"], "rotation_euler", f, (0, 0, f * 0.03)); keyv(TW["bolt"], "location", f, (0, 0, 1.75 + 0.08 * math.sin(f * 0.05)))
def grey_now(name, grey=(0.45, 0.45, 0.5)):
    """A gim the fog touched in episode 4: grey for the whole film from here on."""
    g = GIM[name]["g"]
    for o in [g.body_obj] + list(g.feet):
        if not o.get("own"):
            m = o.material_slots[0].material.copy(); o.material_slots[0].link = "OBJECT"; o.material_slots[0].material = m; o["own"] = 1
        b = next(n for n in o.material_slots[0].material.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value = (*[x ** 2.2 for x in grey], 1)
grey_now("Towngim3")
FOG = fx.fog_bank(TR, (30, 40, -8, 8, 0, 4), 160, seed=4)
FOGS[:] = [(Vector(o.location), max(0.35, max(o.dimensions) * 0.6)) for o in FOG[0]]
def fog_show():
    for o in FOG[0] + FOG[1]: appear(o, 0, 999)
    fx.flicker(FOG[1], ST.f0, ST.f1, seed=ST.f0)
def counter(setk, pos, steps, size=0.34, col=(1.0, 0.95, 0.3)):
    """Floating hologram energy counter: steps = [(t, value), ...]; each value shows until the next step."""
    R = SETS[setk][0]
    for i, (t, v) in enumerate(steps):
        o = g3.text("%d" % v, pos, size, R, g3.glow(col, 3.5)); appear(o, t, steps[i + 1][0] - 0.01 if i + 1 < len(steps) else (ST.f1 - ST.f0) / 24.0)
def seat(i): x, y, z = CO["seats"][i]; return (x, y, math.atan2(4.0 - y, -x), "stand", z)
COUNCIL = {"MayorPip": seat(0), "JudgeRam": seat(1), "ElderKilo": seat(2), "CouncilorMeg": seat(3), "NanaGloop": seat(4)}
def hall(extra=None, t_map=None):
    lights(CO["lights"], 500); glowk(CO["table_glow"], 0, 1.5)
    for f in range(ST.f0, ST.f1 + 1, 12): keyv(CO["map"], "rotation_euler", f, (0, 0, f * 0.01))
    if extra: extra()


# ---- temp-ep5 1224: local acting + lighting layer (episode-5 only; gk_anim untouched)
def alive(A, secs, seed):
    """Break frozen holds: every standing gim gets its own weight shifts (roll/pitch leans that ease in and settle) and glances,
    at its own random times, kept clear of the acting already written (tilts, hops, looks, walks)."""
    for i, (n, a) in enumerate(sorted(A.items())):
        if n not in GIM: continue
        r = random.Random(seed * 97 + i * 13); tl = [x[0] for x in a.tilts if x[0] >= 0]; hp = [h[0] for h in a.hops]
        t = r.uniform(0.2, 1.4)
        while t < secs - 0.8:
            if not a.gait(t)[0] and not a.gait(t + 1.2)[0] and all(abs(t - x) > 1.1 for x in tl) and all(abs(t - x) > 0.7 for x in hp):
                sd = r.choice((-1, 1)); a.tilt(t, r.uniform(-0.02, 0.05), sd * r.uniform(0.045, 0.085)); a.tilt(t + r.uniform(0.9, 1.5), r.uniform(-0.01, 0.02), sd * r.uniform(0.0, 0.02))
            t += r.uniform(1.7, 2.9)
        t = r.uniform(0.8, 2.5)
        while t < secs - 0.8:
            d = r.uniform(0.5, 1.1)
            if not a.gait(t)[0] and not any(l[0] - 0.3 < t + d and t < l[1] + 0.3 for l in a.looks):
                a.look(t, t + d, r.uniform(-0.55, 0.55), r.uniform(-0.12, 0.15))
            t += r.uniform(2.2, 4.0)
def shotlight(setk, loc, tgt, e, col=(1.0, 0.9, 0.8), size=1.5):
    """An area light for the current shot only (call inside after=): key / rim placed for this shot's cameras."""
    L = bpy.data.lights.new("ep5_shotlight", "AREA"); L.size = size; L.color = col; o = bpy.data.objects.new("ep5_shotlight", L); S.collection.objects.link(o)
    o.location = Vector(ORG[setk]) + Vector(loc); o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    o.visible_camera = False; o.visible_glossy = False
    for f, v in ((1, 0.0), (ST.f0 - 1, 0.0), (ST.f0, e), (ST.f1, e), (ST.f1 + 1, 0.0)):
        if f >= 1: L.energy = v; L.keyframe_insert("energy", frame=f)

# =================================================================== CHAPTER 9: THE COUNCIL
# 1. dawn at the fountain (hand-off 4->5 held), the kids decide
A = {}; crowd(A, FOLK[:12], 5, (-7.4, -2.6, -4.0, -1.0), face=0.35); crowd(A, FOLK[12:24], 6, (2.6, 7.4, -4.0, -1.0), face=pi - 0.35)
A.update(stand({"MayorPip": (0, -1.05, So, "stand", 0.4), "EmmaGim": (-1.2, -3, N), "JackGim": (0, -3, N), "WilliamGim": (1.2, -3, N), "Towngim3": (3, -1, W_)}))
for i, n in enumerate(FOLK[:24]): A[n].go(4 + 0.2 * i, 12 + 0.2 * i, 26 + (i % 6) * 0.8, 3.6 + (i // 6) * 0.5, "walk")
A["MayorPip"].go(3, 5, 0, -2.4, "walk").go(5, 13, 27, 3.2, "walk"); A["Towngim3"].go(4, 8, 6, -1.2, "sneak")
A["JackGim"].face(9, E + 0.4); A["EmmaGim"].face(9.4, E); A["WilliamGim"].face(9.2, W_)
def a(): town_base(); fog_show()
cover("dawn_decide", 16, "TOWN", "dawn", A, [(8.4, "WILLIAM", "Noon. That gives us four hours to practise what we say."), (12.2, "EMMA", "We just say the truth."), (14.4, "JACK", "Right. The truth.")],
      wnames=KG, plan=[(0, "K", dict(keys=[(0, (0, -7.5, 9), (0, -1.5, 0.5), 28), (7.9, (0.6, -7.2, 8.2), (0, -1.8, 0.5), 28)])), (7.9, "WilliamGim", {}), (11.9, "EmmaGim", {}), (13.8, tuple(KG), dict(ang=0.9, spk="JackGim"))], after=a)
# 2. into the chamber
A = {n: Act(*v) for n, v in COUNCIL.items()}
A.update({"JackGim": Act(0, 0.75, N).go(0.5, 7, 0, 1.9, "walk"), "WilliamGim": Act(1.25, 0.75, N).go(0.8, 7.3, 1.25, 1.8, "walk"), "EmmaGim": Act(-1.25, 0.75, N).go(0.6, 7.2, -1.25, 1.8, "walk")})
for n in KG: A[n].look(7.5, 18, 0.0, 0.35)
cover("chamber", 18, "COUNCIL", "indoor", A, [(2.0, "WILLIAM", "It is bigger on the inside."), (5.0, "EMMA", "Everybody is looking at us."), (9.6, "ELDER", "Come closer, children. The table will not bite."),
      (13.6, "RAM", "The table, no. I make no promises.")], wide=-pi / 2 + 0.3, wh=1.6, wlens=24, kcam=KC, after=hall)
# 3. the council opens
A = {n: Act(*v) for n, v in COUNCIL.items()}; A.update(trio(0, 1.6, N, dx=1.1))
A["MayorPip"].hop(15.6, 0.15)
cover("council_open", 22, "COUNCIL", "indoor", A, [(0.8, "ELDER", "This council is now in session. Judge Ram, the report."), (5.0, "RAM", "Fog on the east edge. Two citizens grey. Lamps failing."),
      (10.0, "MEG", "And the fog arrived the same week these three did."), (14.4, "MAYOR", "Which is a coincidence! Probably! Is it?"), (18.4, "ELDER", "Let them speak.")], wide=-pi / 2 - 0.35, wh=1.8, wlens=24, wnames=list(COUNCIL), kcam=KC, after=hall)
# 4. the kids tell their story
A = {n: Act(*v) for n, v in COUNCIL.items()}; A.update(trio(0, 1.6, N, dx=1.1))
A["EmmaGim"].go(0.4, 2, -0.9, 2.3, "walk").face(2.2, N); A["JackGim"].look(14, 24, -0.6, -0.3)
cover("our_story", 24, "COUNCIL", "indoor", A, [(1.4, "EMMA", "We are not from Gimtopia. We are from outside. From a school."), (6.4, "EMMA", "There was a lab, and a machine, and a light."),
      (10.8, "WILLIAM", "And then we were here. Shaped like this."), (14.6, "MEG", "Outside. Through a door."), (17.8, "ELDER", "Like the old story."), (20.8, "JACK", "It is just a story, though. Right?")], wide=0.5, wh=1.2, wlens=30, wnames=KG, kcam=KCW, after=hall)
# 5. uproar
A = {n: Act(*v) for n, v in COUNCIL.items()}; A.update(trio(0, 1.6, N, dx=1.1))
A["JudgeRam"].hop(0.6, 0.25).pose(1, "point"); A["MayorPip"].pose(4, "scared"); A["CouncilorMeg"].hop(6, 0.15)
for n in KG: A[n].pose(2, "scared").pose(9, "stand")
cover("uproar", 18, "COUNCIL", "indoor", A, [(0.6, "RAM", "Outsiders! The storm came in behind them!"), (4.2, "MAYOR", "Order! Order! Somebody order, please!"), (7.6, "MEG", "Ram, they are children."),
      (10.4, "RAM", "They are a door, Meg. And doors swing both ways."), (14.4, "ELDER", "Enough. Fear does not measure anything.")], wide=-pi / 2 + 0.5, wh=2.0, wlens=24, wnames=list(COUNCIL), kcam=KC, after=hall)
# 6. William maps the fog
A = {n: Act(*v) for n, v in COUNCIL.items()}; A.update(trio(0, 1.6, N, dx=1.1))
A["WilliamGim"].go(1, 4, 0.8, 2.7, "walk").face(4.2, N).look(4.5, 26, 0, -0.2); A["ElderKilo"].look(6, 26, 0, -0.3)
def a():
    def m():
        o = CO["fogmap"]; at(o, "scale", 0, (1, 1, 1)); at(o, "scale", 8, (1, 1, 1)); at(o, "scale", 18, (1.9, 1.5, 1.1)); at(o, "scale", 26, (2.1, 1.7, 1.15)); glowk(o, 8, 2.0); glowk(o, 18, 5.0)
        counter("COUNCIL", (0, 4.0, 2.6), [(14, 3)], 0.5, (0.8, 0.4, 1.0))
    hall(m)
cover("fog_math", 26, "COUNCIL", "indoor", A, [(1.0, "WILLIAM", "May I? I have been timing it. One lamp every hour."), (6.0, "WILLIAM", "The core is here. The fog is here. The gap closes like this."),
      (11.6, "WILLIAM", "Three days. Maybe less."), (15.0, "MEG", "And when it reaches the core?"), (18.0, "ELDER", "Then the server forgets us. Every gim. Every street."), (22.8, "MAYOR", "Three days. I need to sit down. I am sitting down.")],
      wide=-pi / 2 - 0.5, wh=1.7, wlens=24, kcam=KC, after=a)
# 7. the only exit
A = {n: Act(*v) for n, v in COUNCIL.items()}; A.update(trio(0, 1.6, N, dx=1.1))
def a(): hall(lambda: (glowk(CO["map"], 0, 1.2), glowk(CO["map"], 8, 4.0)))
cover("exit", 22, "COUNCIL", "indoor", A, [(0.8, "ELDER", "There is one way out of Gimtopia. The portal in the core."), (5.4, "NANA", "The founders built it. Only they ever used it."),
      (9.6, "EMMA", "So we go to the core, we go home."), (12.4, "RAM", "Through every work map. Through the fog. Past the guardian."), (17.0, "JACK", "We play games for a living. Kind of. We can do it.")], wide=-pi / 2 - 0.6, wh=1.5, wlens=24, kcam=KC, after=a)
# 8. Jack almost tells
A = {n: Act(*v) for n, v in COUNCIL.items()}; A.update(trio(0, 1.6, N, dx=1.1))
A["JackGim"].go(1, 3, 0, 2.4, "walk").face(3.2, N).look(9, 15, 0.5, -0.4).look(15, 24, 0, 0.1); A["EmmaGim"].look(5, 24, 0.8)
cover("almost", 24, "COUNCIL", "indoor", A, [(3.4, "JACK", "There is something else. In the lab, the machine had a button."), (8.6, "ELDER", "Yes?"),
      (10.4, "JACK", "And it... it was red. Very red."), (14.0, "RAM", "That is not information."), (16.6, "JACK", "No. Sorry. Never mind."), (20.4, "EMMA", "Jack.")], wide=0.7, wh=1.2, wlens=30, wnames=KG, kcam=KCW, after=hall)
# 9. the vote
A = {n: Act(*v) for n, v in COUNCIL.items()}; A.update(trio(0, 1.6, N, dx=1.1))
for i, n in enumerate(("ElderKilo", "CouncilorMeg", "NanaGloop", "MayorPip")): A[n].hop(6 + 1.2 * i, 0.2)
A["JudgeRam"].hop(14, 0.12); A["MayorPip"].hop(18, 0.3)
cover("vote", 22, "COUNCIL", "indoor", A, [(0.8, "ELDER", "We vote. Do we help the children reach the core?"), (5.6, "MEG", "Yes."), (7.0, "NANA", "Yes."), (8.4, "MAYOR", "Yes! Is it my turn? Yes."),
      (11.4, "RAM", "Hm. If they reach the core, the door closes behind them."), (14.4, "RAM", "Yes."), (16.8, "ELDER", "Then Gimtopia will lend you what it can.")], wide=-pi / 2 + 0.15, wh=2.2, wlens=24, wnames=list(COUNCIL), kcam=KC, after=hall)
# 10. Nana's blessing
A = {n: Act(*v) for n, v in COUNCIL.items()}; A.update(trio(0, 1.6, N, dx=1.1))
A["NanaGloop"].go(0.5, 6, 1.6, 2.8, "walk").face(6.2, W_ + 0.6)
cover("blessing", 24, "COUNCIL", "indoor", A, [(6.6, "NANA", "The founders faded because they went alone. Do not go alone."), (12.0, "WILLIAM", "We have each other."), (14.0, "NANA", "Then keep it that way. Whatever you learn on the road."),
      (19.0, "EMMA", "We will.")], wide=-pi / 2 - 0.4, wh=1.6, wlens=24, kcam=KCL,
      plan=[(0, "K", dict(keys=[(0, (-3.4, 0.8, 1.7), (0.9, 4.6, 0.8), 24), (6.4, (-3.0, 1.0, 1.6), (0.9, 4.2, 0.8), 24)])), (6.4, "NanaGloop", {}), (11.8, "WilliamGim", {}), (13.8, "NanaGloop", dict(side=-1)), (18.8, "EmmaGim", {}),
            (20.6, "K", dict(keys=[(20.6, (-3.2, 0.9, 1.6), (0.9, 3.4, 0.7), 28), (24, (-3.0, 1.0, 1.6), (0.9, 3.4, 0.7), 28)]))], after=hall)
# 11. Coinz's offer  (temp-ep5 1224: eye-level coverage from the north side of the Coinz-kids line, clear of the table and of each other; was high cameras on the floor)
A = {n: Act(*v) for n, v in COUNCIL.items()}; A.update({"JackGim": Act(0, 1.6, N), "WilliamGim": Act(0.95, 2.15, N + 0.2), "EmmaGim": Act(-0.7, 1.0, N - 0.15)})
A["Coinz"] = Act(-5.6, 1.2, E).go(0.2, 3.1, -3.0, 1.4, "walk").face(3.3, E + 0.05)
for n, t_, y_ in (("EmmaGim", 1.0, W_ + 0.15), ("JackGim", 1.25, W_ + 0.3), ("WilliamGim", 1.6, W_ + 0.45)): A[n].face(t_, y_)     # heads turn one after another
A["Coinz"].hop(5.3, 0.08, 0.3).pose(5.6, "happy").pose(9.6, "stand"); A["JackGim"].tilt(10.0, -0.12).tilt(11.0, 0.0)
A["Coinz"].tilt(1.0, 0.12).tilt(2.2, -0.05).tilt(3.4, 0.0).pose(6.4, "point").tilt(7.2, 0.1).tilt(8.6, -0.06).tilt(9.6, 0.0).tilt(11.6, 0.2).tilt(13.4, 0.05).hop(15.0, 0.1, 0.3).tilt(15.6, -0.15).tilt(17.2, 0.0)
A["Coinz"].face(8.0, E + 0.3).face(11.0, E + 0.1).face(15.4, E + 0.45)
A["JackGim"].pose(14.9, "scared").pose(16.3, "stand"); A["EmmaGim"].tilt(15.0, 0.0, 0.12).tilt(16.6, 0.0, 0.0).hop(16.8, 0.06, 0.3); A["WilliamGim"].tilt(14.6, 0.15).tilt(17.0, 0.05)
A["WilliamGim"].look(12.0, 14.2, 0.3, -0.35).pose(14.4, "sad"); A["EmmaGim"].look(14.8, 18, -0.5, -0.2); A["JackGim"].look(15.2, 18, -0.6, -0.1)
def _two(t0, t1, a_, b_, lens=30): return dict(keys=[(t0, a_[0], a_[1], lens), (t1, b_[0], b_[1], lens)])
def a_co():
    hall(); glowk(CO["table_glow"], 0, 0.6)                    # the table no longer burns out the foreground
    shotlight("COUNCIL", (-1.4, 0.4, 3.0), (-1.4, 1.6, 0.5), 450, (1.0, 0.82, 0.6))       # warm rim from behind the group (cameras look south from the north side)
    shotlight("COUNCIL", (-3.2, 4.2, 2.0), (-1.4, 1.4, 0.6), 80, (0.75, 0.82, 1.0), 1.5)  # soft cool key from the camera side
alive(A, 18, 11)
cover("coinz_offer", 18, "COUNCIL", "indoor", A, [(1.0, "COINZ", "Lend? Ha. You will need boots, shields, maps."), (5.4, "COINZ", "Best gear in Gimtopia. Coinz Upgrades. Cash only."), (10.2, "JACK", "Cash?"),
      (11.6, "COINZ", "Energy, kid. How much you got?"), (14.6, "WILLIAM", "Zero. We have zero.")], wnames=KG + ["Coinz"],
      plan=[(0, "K", _two(0, 5.1, ((-4.3, 4.7, 1.5), (-1.7, 1.4, 0.45)), ((-4.0, 4.5, 1.45), (-1.3, 1.4, 0.45)), 26)),
            (5.1, "K", _two(5.13, 9.9, ((-1.0, 3.3, 1.1), (-3.0, 1.4, 0.5)), ((-1.45, 2.8, 1.0), (-3.0, 1.4, 0.5)), 30)),
            (9.9, "K", _two(9.93, 11.4, ((-1.6, 2.9, 1.05), (0.1, 1.6, 0.45)), ((-1.5, 2.85, 1.05), (0.1, 1.6, 0.45)), 28)),
            (11.4, "K", _two(11.43, 14.3, ((-1.5, 2.75, 0.95), (-3.0, 1.4, 0.5)), ((-1.2, 3.1, 1.05), (-3.0, 1.4, 0.5)), 34)),
            (14.3, "K", _two(14.33, 18, ((-2.9, 3.7, 1.2), (0.0, 1.6, 0.45)), ((-3.1, 3.4, 1.15), (-0.2, 1.6, 0.45)), 26))], after=a_co)
# 12. outside the hall
A = stand({"JackGim": (26.4, 1.9, So), "WilliamGim": (27.7, 1.9, So), "EmmaGim": (25.1, 1.9, So)})
A["Sprocket"] = Act(20, 0.0, E).go(0, 4, 26.0, -0.3, "run").face(4.2, N)
A["EmmaGim"].go(9.5, 11, 25.2, 1.3, "walk").face(11.2, E - 0.5); A["JackGim"].face(13, W_ + 0.9)
cover("outside", 20, "TOWN", "day", A, [(1.0, "SPROCKET", "Did they say yes? They said yes!"), (5.6, "SPROCKET", "I am coming too. If Cog is out there, I am finding him."),
      (10.4, "EMMA", "Jack. What was the red button thing?"), (13.4, "JACK", "Nothing. I panicked. Big room."), (16.6, "EMMA", "Okay.")], wide=-pi / 2 - 0.3, wlens=30, after=lambda: (town_base(), fog_show()))
# 13. broke
A = trio(10, 1.2, So); A["Sprocket"] = Act(11.6, 2.0, W_)
for n in KG: A[n].look(1, 6, 0, -0.5)
def a(): town_base(); fog_show(); counter("TOWN", (10, 1.2, 2.2), [(6, 0)], 0.42)
cover("broke", 16, "TOWN", "day", A, [(1.0, "WILLIAM", "Total energy: zero."), (4.0, "SPROCKET", "Then you do what every gim does. You work."), (9.2, "JACK", "Like, a job?"), (11.2, "SPROCKET", "Like five jobs. Three days, remember?")],
      wide=-pi / 2 + 0.3, after=a)

# =================================================================== CHAPTER 10: GEARING UP
# 14. the shop  (temp-ep5 1224: kids walk in down the aisles between the pedestals, toward a lens behind the counter; items visible)
A = {"JackGim": Act(-0.7, 0.6, N), "WilliamGim": Act(0.6, 0.5, N), "EmmaGim": Act(0.0, 0.2, N), "Coinz": Act(0.3, 7.4, So, z=0.5)}
A["JackGim"].go(0.9, 3.0, -3.0, 1.7, "walk").go(3.0, 5.6, -3.0, 3.9, "walk").face(5.8, N + 0.25).look(3.2, 5.6, -0.5, 0.25)
A["WilliamGim"].go(1.4, 3.6, 3.0, 1.7, "walk").go(3.6, 6.4, 3.0, 3.9, "walk").face(6.6, N - 0.3).look(4.0, 6.2, 0.5, 0.25)
A["EmmaGim"].go(1.1, 5.9, 0.8, 4.5, "walk").face(6.1, N).look(6.4, 12.6, 0.0, 0.2).look(12.8, 15.6, 0.7, 0.25)
A["JackGim"].hop(6.3, 0.12, 0.3).tilt(6.6, 0.15).tilt(8.0, 0.0).hop(8.6, 0.08, 0.3); A["WilliamGim"].look(9.6, 12.4, -0.2, 0.2).pose(9.4, "think").tilt(10.4, 0.12).tilt(12.0, 0.0).pose(12.4, "stand")
A["EmmaGim"].tilt(12.9, 0.16).pose(14.3, "scared").tilt(14.4, -0.12).hop(14.5, 0.1, 0.3).tilt(15.6, 0.0).pose(16.0, "stand"); A["Coinz"].tilt(1.0, 0.1).tilt(2.6, 0.0).hop(16.5, 0.1, 0.3).tilt(17.4, 0.12).tilt(19.0, 0.0)
A["Coinz"].face(1.0, So + 0.3).face(6.0, So - 0.2).face(16.0, So).pose(16.6, "happy")
def a():
    lights(SH["lights"], 500)
    for nm, o in SH["items"].items():
        z0 = o.location.z; ph_ = hash(nm) % 7
        for f in range(ST.f0, ST.f1 + 1, 12): keyv(o, "location", f, (o.location.x, o.location.y, z0 + 0.06 * math.sin(f * 0.06 + ph_))); keyv(o, "rotation_euler", f, (o.rotation_euler.x, o.rotation_euler.y, f * 0.02))
def shop_lights():
    shotlight("SHOP", (0.0, 0.4, 3.2), (0.0, 5.2, 0.9), 260, (1.0, 0.85, 0.65), 1.2)      # warm rim on the kids from the door side (counter-side lenses)
    shotlight("SHOP", (0.3, 8.8, 2.8), (0.3, 7.4, 1.0), 220, (0.7, 0.85, 1.0), 1.0)       # cool rim behind Coinz
    shotlight("SHOP", (-2.4, 5.6, 2.4), (0.0, 4.6, 0.6), 110, (1.0, 0.95, 0.9), 2.5)      # key from the counter side
_a_shop = a
def a(): _a_shop(); shop_lights()
alive(A, 22, 14)
cover("shop", 22, "SHOP", "indoor", A, [(1.0, "COINZ", "Welcome, welcome. Touch nothing you cannot afford."), (6.4, "JACK", "Speed boots. One hundred twenty."), (9.6, "WILLIAM", "Shield, two hundred. Map, sixty."),
      (13.0, "EMMA", "Mega Bolt, nine hundred ninety nine?"), (16.4, "COINZ", "That one is for show. Like my smile.")], wide=-pi / 2 + 0.2, wh=1.6, wlens=24, kcam=KS,
      plan=[(0, "K", dict(keys=[(0, (-1.8, 6.4, 2.4), (0.0, 1.2, 0.35), 28), (6.2, (-1.5, 6.35, 2.1), (0.0, 3.9, 0.4), 26)])), (6.2, "JackGim", {}), (9.4, "WilliamGim", {}), (12.8, "EmmaGim", {}),
            (16.2, "K", dict(keys=[(16.23, (-1.6, 5.35, 1.5), (0.3, 7.4, 1.15), 34), (19.3, (-1.35, 5.45, 1.45), (0.3, 7.4, 1.15), 38)])),
            (19.3, "K", dict(keys=[(19.33, (-1.0, 0.5, 2.9), (0.6, 6.4, 0.8), 26), (22, (-0.8, 0.8, 2.75), (0.6, 6.4, 0.8), 27)]))], after=a)
# 15. haggling
A = trio(0, 4.6, N); A["Coinz"] = Act(0, 7.5, So, z=0.5)
A["JackGim"].go(0.5, 2, 0, 5.4, "walk"); A["Coinz"].pose(8, "point")
def a(): lights(SH["lights"], 500); glowk(SH["till"], 0, 3); glowk(SH["till"], 10, 8)
cover("haggle", 16, "SHOP", "indoor", A, [(0.6, "JACK", "What if we paid you later? Like, after saving the world?"), (6.0, "COINZ", "Later is not a currency."),
      (9.2, "COINZ", "Three hundred eighty energy for the set. Come back with it."), (13.4, "WILLIAM", "Three hundred eighty. Noted.")], wide=-pi / 2 - 0.6, wh=1.4, wlens=28, kcam=KS,
      plan=[(0, "JackGim", {}), (4.6, "K", dict(keys=[(4.6, (-3.6, 2.0, 1.5), (0.3, 6.4, 0.9), 30), (5.8, (-3.5, 2.1, 1.5), (0.3, 6.4, 0.9), 30)])), (5.8, "Coinz", {}), (9.0, "Coinz", dict(side=-1, d=5.0)), (13.2, "WilliamGim", {})], after=a)
# 16. job 1: the bakery
A = {"BakerCrumb": Act(-27, 3.4, So), "JackGim": Act(-25, 1.0, W_).go(1, 3, -27.6, 1.6, "run").go(5, 8, -24, 1.6, "run").go(9, 12, -27.4, 1.6, "run").go(13, 16, -24, 1.4, "run"),
     "EmmaGim": Act(-28.4, 2.6, E), "WilliamGim": Act(-26, 2.6, W_)}
A["JackGim"].hop(8.2, 0.25)
def a(): town_base(); counter("TOWN", (-26, 2.0, 2.4), [(0, 0), (8, 20), (13, 45)])
cover("bakery", 18, "TOWN", "day", A, [(0.6, "CRUMB", "Loaves to the diner! Hot! Do not drop them!"), (6.0, "JACK", "Not dropping! Not dropping!"), (10.4, "EMMA", "Jack, those are the burnt ones."),
      (13.6, "CRUMB", "Good hustle. Twenty five each.")], wide=-pi / 2 + 0.5, wlens=28, after=a)
# 17. job 2: parcels
A = {"PostgimZip": Act(-12, 2.0, So), "EmmaGim": Act(-12, 1.2, E).go(1, 6, 4, 1.4, "run").go(8, 13, -12, 0.6, "run"), "WilliamGim": Act(-13, 2.4, E).go(1.4, 7, 2, 2.0, "walk"),
     "JackGim": Act(-11, -1.0, N)}
def a(): town_base(); counter("TOWN", (-12, 0.4, 2.4), [(0, 45), (6, 85), (13, 135)])
scene("parcels", 18, "TOWN", "day", A, [(0.4, "ZIP", "Forty parcels, forty doors, one hour."), (4.6, "EMMA", "Fastest route?"), (6.6, "WILLIAM", "Left, left, right, skip the fountain, left."),
      (12.0, "ZIP", "You are hired forever. Fifty each.")], view=-pi / 2 - 0.2, dist=9, after=a)
# 18. job 3: the pet park supply store
A = {"JackGim": Act(-20.5, 2.6, N).go(2, 6, -19, 2.8, "walk").pose(6.2, "scared").go(7, 10, -22, 2.0, "run"), "WilliamGim": Act(-21.6, 2.2, N), "EmmaGim": Act(-19.6, 2.2, W_)}
for n in ("WilliamGim", "EmmaGim"): A[n].hop(7, 0.2)
def a(): town_base(); counter("TOWN", (-20.5, 1.4, 2.4), [(0, 135), (14, 215)])
cover("petstore", 18, "TOWN", "day", A, [(0.6, "WILLIAM", "We clean the pet pens. How bad can it be?"), (6.4, "JACK", "Something in there sneezed fire!"), (9.6, "EMMA", "Wild pets. Beyond the gate. Sprocket said."),
      (13.6, "WILLIAM", "Eighty energy. Worth it.")], wide=-pi / 2 + 0.4, wlens=28, after=a)
# 19. the tally
A = trio(-4.5, 0.4, So); A["Sprocket"] = Act(-2.2, 1.0, So - 0.5)
for n in KG: A[n].hop(7.2, 0.3)
def a(): town_base(); counter("TOWN", (-4.5, 0.4, 1.9), [(0, 215), (3, 290), (5, 340), (6.8, 385)], 0.5)
cover("tally", 14, "TOWN", "dusk", A, [(0.4, "WILLIAM", "Plus the diner. Plus the dishes. Plus Sprocket's crates."), (7.4, "JACK", "Three eighty five! We are rich!"), (10.4, "WILLIAM", "We are exactly five energy rich.")],
      wide=-pi / 2 - 0.15, wh=0.9, wlens=28, plan=[(0, "W", dict(tz=1.1)), (5.0, "W", dict(ang=-pi / 2 + 0.35, tz=1.1)), (9.0, "JackGim", {}), (10.6, "WilliamGim", {})], after=a)
# 20. buying  (temp-ep5 1224: each item flies to one kid and puffs into inventory; lens behind the counter; no unison line-up)
A = {"JackGim": Act(-2.9, 4.6, N + 0.3), "WilliamGim": Act(-0.9, 4.85, N + 0.1), "EmmaGim": Act(1.2, 4.7, N - 0.25), "Coinz": Act(0.3, 7.4, So, z=0.5)}
A["WilliamGim"].tilt(0.4, 0.14).tilt(1.6, 0.0).hop(2.6, 0.06, 0.3); A["JackGim"].hop(1.2, 0.07, 0.3).hop(2.0, 0.07, 0.3); A["EmmaGim"].tilt(3.0, 0.0, 0.1).tilt(4.4, 0.0, 0.0)
A["Coinz"].hop(4, 0.2).pose(12, "cheer").pose(14.5, "stand")
GIVE = (("SPEED BOOTS", "JackGim", 6.0), ("SHIELD", "WilliamGim", 9.0), ("MAP", "EmmaGim", 12.0))   # boots -4.5, shield -1.5, map +1.5: each kid stands by his own
A["JackGim"].hop(7.5, 0.3, 0.45).pose(7.95, "happy").pose(9.4, "stand")            # the item lands: each kid takes it differently
A["WilliamGim"].tilt(10.3, -0.12).hop(10.5, 0.1, 0.35).pose(10.9, "think").tilt(11.4, 0.0).pose(12.6, "stand")
A["EmmaGim"].tilt(13.4, 0.0, 0.15).hop(13.5, 0.18, 0.4).pose(13.9, "happy").tilt(14.4, 0.0, 0.0).pose(15.2, "stand")
A["Coinz"].tilt(6.2, 0.12).tilt(7.0, 0.0).tilt(18.6, 0.15).tilt(19.8, -0.05).tilt(21.0, 0.0)
for n, d_ in (("JackGim", 0.0), ("WilliamGim", 0.12), ("EmmaGim", 0.25)):     # everyone's eyes follow each item, a few frames apart
    for nm, kid, t0 in GIVE:
        x_ = SH["items"][nm].location.x; k_ = A[n].pos(0); yaw_ = math.atan2(SH["items"][nm].location.y - k_.y, x_ - k_.x) - A[n].yaw(0)
        A[n].look(t0 - 0.3 + d_, t0 + 0.8 + d_, max(-0.9, min(0.9, ga.wrap(yaw_))), 0.1)
A["EmmaGim"].look(15.4, 18.0, -0.4, 0.1); A["JackGim"].pose(23.0, "happy")
def a():
    lights(SH["lights"], 500); glowk(SH["till"], 0, 3); glowk(SH["till"], 3, 9); glowk(SH["till"], 4, 3)
    for nm, kid, t0 in GIVE:
        o = SH["items"][nm]; p0 = tuple(o.location); k_ = A[kid].pos(t0 + 1.4); p1 = (k_.x, k_.y, 1.3)        # pops just above the head, never inside it
        at(o, "location", 0, p0); at(o, "location", t0, p0)
        for u in (0.25, 0.5, 0.75): at(o, "location", t0 + 1.4 * u, tuple(p0[i] + (p1[i] - p0[i]) * (u * u * (3 - 2 * u)) + (0.7 * math.sin(math.pi * u) if i == 2 else 0) for i in range(3)))
        at(o, "location", t0 + 1.4, p1)
        for f, v in ((1, (1, 1, 1)), (ST.fr(t0), (1, 1, 1)), (ST.fr(t0 + 0.4), (1.5, 1.5, 1.5)), (ST.fr(t0 + 1.35), (1.5, 1.5, 1.5)), (ST.fr(t0 + 1.5), (2.1, 2.1, 2.1)), (ST.fr(t0 + 1.65), (0, 0, 0))): keyv(o, "scale", f, v)
        for f in (ST.f1 + 1,): keyv(o, "scale", f, (1, 1, 1)); keyv(o, "location", f, p0)          # back on its pedestal for later shots
    counter("SHOP", (0, 6.0, 2.2), [(0, 385), (3, 5)], 0.4)
_a_buy = a
def a(): _a_buy(); shop_lights()
alive(A, 26, 20)
cover("buy", 26, "SHOP", "indoor", A, [(0.6, "WILLIAM", "Three hundred eighty. Counted twice."), (3.4, "COINZ", "Pleasure doing business."), (6.2, "COINZ", "Speed boots. Shield. Map."),
      (15.6, "EMMA", "Where do they go? We do not have pockets."), (18.6, "COINZ", "Inventory, kid. It is a server. Everything is in your inventory."), (23.0, "JACK", "Cool. Cool cool cool.")], wide=-pi / 2 + 0.5, wh=1.4, wlens=28, kcam=KS,
      plan=[(0, "K", dict(keys=[(0, (0.6, 6.5, 1.4), (-0.9, 4.85, 0.45), 30), (3.2, (0.4, 6.5, 1.35), (-1.1, 4.8, 0.45), 32)])), (3.2, "K", dict(keys=[(3.23, (-1.6, 5.35, 1.5), (0.3, 7.4, 1.15), 34), (6.0, (-1.35, 5.45, 1.45), (0.3, 7.4, 1.15), 38)])),
            (6.0, "K", dict(keys=[(6.03, (-1.4, 6.5, 1.4), (-3.6, 3.6, 0.45), 26), (9.0, (-1.7, 6.5, 1.35), (-3.2, 4.0, 0.4), 28)])),
            (9.0, "K", dict(keys=[(9.03, (0.4, 6.5, 1.4), (-1.2, 3.9, 0.45), 28), (12.0, (0.2, 6.5, 1.35), (-1.0, 4.3, 0.4), 30)])),
            (12.0, "K", dict(keys=[(12.03, (-0.4, 6.5, 1.4), (1.35, 3.9, 0.45), 28), (15.3, (-0.2, 6.5, 1.35), (1.2, 4.3, 0.4), 30)])), (15.3, "EmmaGim", {}),
            (17.9, "K", dict(keys=[(17.93, (-0.9, 5.2, 1.6), (0.3, 7.4, 1.15), 36), (22.9, (-0.7, 5.35, 1.55), (0.3, 7.4, 1.15), 40)])),
            (22.9, "K", dict(keys=[(22.93, (-1.2, 6.5, 1.35), (-2.9, 4.6, 0.45), 30), (26, (-1.4, 6.5, 1.3), (-2.9, 4.6, 0.45), 32)]))], after=a)
# 21. Captain Flag's drill  (temp-ep5 1224: each kid runs it their own way: Jack fast and overshooting, William late and careful, Emma steady)
A = {"CaptainFlag": Act(0, 2.6, So, "point")}; A.update({"JackGim": Act(0, -1.6, N), "WilliamGim": Act(1.45, -1.75, N + 0.15), "EmmaGim": Act(-1.4, -1.5, N - 0.1)})
A["JackGim"].go(5.7, 7.9, -2.6, -2.9, "run").go(8.2, 10.0, -2.5, 0.6, "run").hop(11.0, 0.45, 0.45).go(14.6, 16.6, -0.1, -1.7, "run").face(16.9, N).tilt(17.0, -0.15).tilt(17.6, 0.0)
A["EmmaGim"].go(6.1, 8.8, -4.0, -2.6, "run").go(9.3, 11.9, -4.0, 0.4, "run").hop(12.9, 0.32, 0.42).go(15.0, 17.8, -1.5, -1.5, "run").face(18.1, N + 0.1)
A["WilliamGim"].go(6.7, 9.9, 2.1, -2.6, "run").go(10.6, 13.4, 2.1, 0.4, "run").hop(14.1, 0.2, 0.36).tilt(14.8, 0.18).tilt(15.6, 0.0).go(16.0, 19.2, 1.4, -1.8, "run").face(19.5, N - 0.15).tilt(19.6, 0.15, 0.05).tilt(21.0, 0.0)
A["CaptainFlag"].pose(6, "stand").face(8, W_).face(14, So).tilt(0.6, 0.12).tilt(2.0, 0.0).pose(3.8, "point").tilt(4.0, 0.15).tilt(5.4, 0.0).tilt(19.0, 0.14).tilt(20.6, -0.04).pose(23.0, "point").hop(23.2, 0.1, 0.3).tilt(23.6, 0.16).tilt(25.4, 0.0)
alive(A, 28, 29)
cover("drill", 28, "TOWN", "day", A, [(0.6, "FLAG", "You want to cross the work maps? Then you move like workers."), (4.0, "FLAG", "Sprint! Turn! Jump! Again!"), (19.0, "FLAG", "The fog does not care if you are tired."),
      (23.0, "FLAG", "It only cares if you are slow.")],
      plan=[(0, "W", dict(ang=-0.35, h=1.5, lens=28)), (2.6, "CaptainFlag", {}), (5.6, "K", dict(keys=[(5.63, (-7.6, -0.9, 1.5), (-1.2, -1.6, 0.5), 30), (9.3, (-7.1, -0.7, 1.45), (-1.6, -1.0, 0.5), 30)])),   # down the street axis, clear of the houses (9.3, tuple(KG), dict(ang=pi / 2 - 0.9, h=1.0)), (12.8, tuple(KG), dict(ang=0.9, h=0.9)),
            (15.0, tuple(KG), dict(ang=-pi / 2 + 0.4, h=1.0)), (18.6, "CaptainFlag", dict(side=-1)), (22.6, "W", dict(ang=-0.5, h=1.5, lens=28))], after=lambda: (town_base(), fog_show()))
# 22. Jack showboats and trips
A = {"CaptainFlag": Act(0, 2.6, So)}; A.update(trio(0, -1.6, N, dx=1.4))
A["JackGim"].go(1, 3, 2.6, 0.4, "run").hop(3, 0.6).tilt(3.8, 0.7).tilt((3.8) + 0.6, 0.0).pose(5.2, "stand"); A["EmmaGim"].hop(4.5, 0.1); A["WilliamGim"].pose(4, "scared").pose(6, "stand")
cover("trip", 18, "TOWN", "day", A, [(0.4, "JACK", "Watch this. Speed boots plus a flip."), (6.0, "FLAG", "Showing off is a good way to fall off."), (10.4, "EMMA", "Are you okay?"),
      (12.2, "JACK", "Totally planned. Totally.")], wide=-0.5, wh=1.2, wlens=30, after=lambda: (town_base(), fog_show()))
# 23. the last dinner  (temp-ep5 1224: six round the table on a 1.15 m circle, each facing in; was crowded, Emma inside Mama)
DR = 1.3   # temp-ep5 1224 r3: ring 1.15 -> 1.3 so neighbours (60 deg apart) no longer touch
def _ring(a_): return (2.4 + DR * math.cos(a_), 3.4 + DR * math.sin(a_), a_ + pi, "sit")
A = {n: Act(*_ring(math.radians(d))) for n, d in (("Dot", 90), ("Pops", 30), ("WilliamGim", -30), ("JackGim", -90), ("EmmaGim", -150), ("Mama", 150))}
_DIN = {"Dot": 90, "Pops": 30, "WilliamGim": -30, "JackGim": -90, "EmmaGim": -150, "Mama": 150}
def _ots(n, ang, r, z, t0, t1, l0=40, l1=43):
    """temp-ep5 1224 r3: one line of action. Kids sit on the south half, the family on the north half; every camera stays EAST of the
    kids-family axis (x > 2.4), so the family always reads screen-right and the kids screen-left. Camera on bearing ang (deg) from the table."""
    a_ = math.radians(_DIN[n]); hx, hy = 2.4 + DR * math.cos(a_), 3.4 + DR * math.sin(a_); b_ = math.radians(ang)
    p0 = (2.4 + (r + 0.25) * math.cos(b_), 3.4 + (r + 0.25) * math.sin(b_), z + 0.05); p1 = (2.4 + r * math.cos(b_), 3.4 + r * math.sin(b_), z)
    return dict(keys=[(t0 + 0.03, p0, (hx, hy, 0.42), l0), (t1, p1, (hx, hy, 0.42), l1)])
A["Pops"].tilt(0.8, 0.15).tilt(2.2, 0.0).tilt(19.4, 0.12).tilt(21.0, 0.0); A["Mama"].tilt(5.8, -0.1, 0.06).tilt(7.4, 0.0); A["Dot"].tilt(10.4, 0.18).tilt(13.0, 0.06)
A["JackGim"].pose(14.2, "sad").tilt(14.4, 0.12).tilt(16.0, 0.0).pose(19.8, "sit"); A["EmmaGim"].tilt(16.0, 0.1, -0.06).tilt(17.6, 0.0)
A["Dot"].look(8, 10.2, 0.5, -0.2); alive(A, 24, 33)
def _din_light():
    """temp-ep5 1224 r3: tame the hot back wall and corner lamp; key from the camera (east) side, warm low rim from the west."""
    lights(HM["lights"][:1], 25); lights(HM["lights"][1:], 80); glowk(HM["lampobj"], 0, 0.7); [glowk(b_, 0, 0.35) for b_ in HM["bowls"]]
    shotlight("HOME", (5.0, 2.9, 2.4), (2.4, 3.4, 0.4), 110, (1.0, 0.9, 0.78), 1.8); shotlight("HOME", (0.9, 3.0, 1.6), (2.4, 3.4, 0.5), 70, (1.0, 0.72, 0.45), 1.0)
cover("dinner", 24, "HOME", "dusk", A, [(1.0, "POPS", "Eat. Heroes run on energy, and energy runs on soup."), (6.0, "MAMA", "When I was champion, I never left without a hot meal."),
      (10.6, "DOT", "Will you come back? After you go home?"), (14.4, "JACK", "Dot..."), (16.2, "EMMA", "We will visit. Somehow."), (19.6, "POPS", "The door is always open. That is how doors should be.")],
      wide=-0.5, ch=0.85, after=_din_light,
      plan=[(0, "K", dict(keys=[(0, (6.3, 2.3, 2.15), (2.2, 3.5, 0.35), 26), (5.8, (5.9, 2.6, 1.95), (2.2, 3.5, 0.35), 28)])),   # establishing from the east
            (5.8, "K", _ots("Mama", -40, 2.6, 1.3, 5.8, 10.4)), (10.4, "K", _ots("Dot", -62, 2.55, 1.28, 10.4, 14.2)),        # family singles over the kids' shoulders (from the south-east)
            (14.2, "K", _ots("JackGim", 52, 2.6, 1.3, 14.2, 16.0)), (16.0, "K", _ots("EmmaGim", 24, 2.7, 1.3, 16.0, 19.4)),   # kid singles over Pops' shoulder (from the north-east)
            (19.4, "K", dict(keys=[(19.43, (6.1, 2.5, 2.0), (2.3, 3.45, 0.4), 30), (24, (5.6, 2.75, 1.85), (2.3, 3.45, 0.4), 34)]))])   # back to the wide, slow push: one table, one family
# 24. Dot's gift
A = {"Dot": Act(5.4, 4.0, W_).go(0.4, 3, 3.6, 3.0, "walk").face(3.2, W_), "JackGim": Act(2.6, 3.0, E)}
A["Dot"].hop(12.8, 0.2); A["JackGim"].hop(14, 0.15)
cover("gift", 22, "HOME", "night", A, [(3.6, "DOT", "Jack. This is my lucky sticker. From Bolt Day."), (8.4, "JACK", "I cannot take your lucky sticker."), (11.0, "DOT", "You need it more. You are the worst at sleeping."),
      (15.4, "JACK", "Thanks, Dot. I will bring it back."), (18.6, "DOT", "Promise?"), (20.2, "JACK", "Promise.")], wide=-pi / 2 + 0.3, after=lambda: lights(HM["lights"], 120) if "lights" in HM else None)
# 25. the morning walk to the gate
A = trio(-8, 0.4, E); A["Sprocket"] = Act(-6.4, -0.6, E)
group_go(A, KG, 1, 20, 6, 0.6, "walk", 1.0); A["Sprocket"].go(1, 20, 8, -0.4, "walk")
A["Mama"] = Act(-6, 2.4, So); A["Pops"] = Act(-5, 2.4, So); A["Dot"] = Act(-5.6, 1.8, So).hop(4, 0.25).hop(7, 0.25)
scene("leave_town", 22, "TOWN", "dawn", A, [(1.0, "DOT", "Bye Jack! Bye William! Bye Emma!"), (5.4, "MAMA", "Come home grey and I will scrub you myself."), (10.6, "SPROCKET", "Gate is this way. Backstage. Keep up."),
      (15.6, "WILLIAM", "Inventory check. Boots. Shield. Map. Five energy."), (19.6, "EMMA", "And each other.")], view=-pi / 2 - 0.4, dist=10, after=lambda: (town_base(), fog_show()))
# 26. the gate (hand-off 5->6)
A = {"Sprocket": Act(1.8, -0.9, N).go(0, 5, 2.5, 7.75, "walk").face(5.2, So - 0.2)}                      # temp-ep5 1224: start past the low crates (kids walked through them)
# temp-ep5 1224 r3: kids start clear of the low crate row (y -3, now behind the opening camera); each walks on its own timing to a loose
# diagonal group (spread across the hold-2 eye-line so nobody hides anybody), then steps up to the line late, so the line-up hold is short.
A.update({"JackGim": Act(0, -0.8, N), "WilliamGim": Act(1.05, -1.15, N), "EmmaGim": Act(-1.15, -1.0, N)})
A["JackGim"].go(0.6, 6.7, 0.0, 6.2, "walk").face(7.0, N); A["WilliamGim"].go(0.95, 6.9, 0.8, 5.15, "walk").face(7.4, N + 0.1); A["EmmaGim"].go(1.3, 7.5, -0.8, 7.25, "walk").face(7.8, N - 0.08)
A["EmmaGim"].go(17.3, 18.6, -1.65, 7.2, "walk"); A["JackGim"].go(17.7, 19.2, -0.25, 7.5, "walk"); A["WilliamGim"].go(18.0, 20.1, 1.15, 7.3, "walk")
_GC = (-1.5, 2.4)   # final camera position: everyone turns to it, one after another
for n, t_, (x_, y_) in (("EmmaGim", 19.6, (-1.65, 7.2)), ("JackGim", 20.3, (-0.25, 7.5)), ("WilliamGim", 21.2, (1.15, 7.3))): A[n].face(t_, math.atan2(_GC[1] - y_, _GC[0] - x_))
A["WilliamGim"].pose(9.2, "scared").pose(10.6, "stand").hop(22.0, 0.05, 0.3); A["JackGim"].hop(12.2, 0.14, 0.35).tilt(12.8, 0.12).tilt(14.0, 0.0); A["EmmaGim"].tilt(11.6, 0.0, 0.1).tilt(13.0, 0.0, 0.0).hop(20.6, 0.06, 0.3)
A["JackGim"].tilt(22.6, 0.14).tilt(23.4, 0.06); A["EmmaGim"].tilt(22.9, 0.1, -0.05); A["WilliamGim"].tilt(23.2, 0.12, 0.04)   # r3: lean toward the light, staggered: anticipation of the step through
A["Sprocket"].tilt(1.0, 0.0).hop(12.6, 0.08, 0.3).tilt(13.0, 0.1).tilt(14.2, 0.0)
def a():
    for i, d in enumerate(GT["door"]):
        x0 = d.location.x; keyv(d, "location", 1, tuple(d.location))
        for t, dx in ((9.0, 0), (12.0, (-1.45 if i == 0 else 1.45))): keyv(d, "location", ST.fr(t), (x0 + dx, d.location.y, d.location.z))
    glowk(GT["door_glow"], 0, 3); glowk(GT["door_glow"], 9, 3); glowk(GT["door_glow"], 12, 2.2); hold(GT["broom"], "location", (-7.4, 9.35, 0.0)); hold(GT["broom"], "rotation_euler", (0.25, 0, 0)); lights(GT["lights"][:4], 1500); lights(GT["lights"][4:], 400)
_a_gate = a
def a():
    _a_gate(); shotlight("GATE", (-2.6, 3.6, 2.6), (0.2, 7.4, 0.5), 260, (0.85, 0.9, 1.0), 2.5)   # cool key from the camera side against the warm door
alive(A, 24, 26)
cover("gate_out", 24, "GATE", "backstage", A, [(1.0, "SPROCKET", "Last chance to stay where it is warm."), (8.6, "JACK", "Open it."), (12.6, "SPROCKET", "Beyond here the maps are half loaded. Wild pets. Fog."),
      (17.2, "WILLIAM", "Statistically, we will be fine."), (19.8, "EMMA", "Did you calculate that?"), (21.6, "WILLIAM", "No.")],
      plan=[(0, "K", dict(keys=[(0, (-4.4, -2.6, 1.6), (0.2, 1.2, 0.2), 26), (8, (-3.4, 1.8, 1.4), (0.0, 9.0, 1.2), 26)])),   # r3: starts inside the crate row (crates behind camera, feet clear)   # temp-ep5 1224: crane follow toward the gate (was a 180-degree whip over empty floor)
 (8.0, "K", dict(keys=[(8.03, (-4.6, 4.8, 1.3), (0.9, 8.0, 1.0), 26), (14.5, (-4.3, 5.1, 1.25), (0.9, 8.2, 1.0), 26)])),   # same side of the line as the opening (was a ~90-degree jump)
            (14.5, "K", dict(keys=[(14.53, (-2.1, 1.5, 1.05), (0.15, 7.4, 0.55), 30), (24, (-1.5, 2.4, 1.0), (0.15, 7.4, 0.55), 32)]))], after=a)   # r3: stays on the opening's (x<0) side of the line; slow push   # hand-off: lens 35->32, x +0.3 so all four fit
