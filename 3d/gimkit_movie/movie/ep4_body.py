# Episode 4 "The Old Story": ch.7 Legends, ch.8 First Fog. Starts on hand-off 3->4, ends on 4->5.
import gk_sets3 as g3
SET_LIST = [("TOWN", g2.town, (0, 0, 0)), ("LEGEND", g3.legend, (300, 0, 0)), ("HOME", g2.home, (600, 0, 0))]
EXN = [e[0] for e in gc.EXTRAS]
GIMS = [gc.JACK_GIM, gc.WILL_GIM, gc.EMMA_GIM] + gc.NAMED + [g for g in gc.NAMED2 if g[0] in ("Glitch", "Fogged1", "Fogged2", "OfficerPing", "DocPatch", "PostgimZip")] + gc.EXTRAS[:24] + gc.EXTRAS2[:4]
# ==== SHOTS
S.render.resolution_y = 804; cam.data.sensor_fit = "HORIZONTAL"     # Nightshade 24 Dec: every episode 1920x804 (2.39:1), horizontal sensor fit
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
            if (fp - cp).length < fr_ * 1.6 + 0.35: pen += 6.0   # the lens inside a fog cube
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
TW = SETS["TOWN"][1]; LG = SETS["LEGEND"][1]; HM = SETS["HOME"][1]; TR = SETS["TOWN"][0]
KG = ["JackGim", "WilliamGim", "EmmaGim"]; FOLK = EXN[:24]
def _diorama():
    """ep4 fix (temp-ep4): close the paper diorama with side wings and a top valance, so the set's edges and the void never show."""
    R = SETS["LEGEND"][0]; wall = gs.noise_mat((0.22, 0.27, 0.46), (0.18, 0.22, 0.4), 6, 0.95, 0.1); rng = random.Random(11)
    for x0, x1 in ((-8.15, -8.0), (8.0, 8.15)): gs.box(R, (x0, -3, -0.1), (x1, 10.1, 6.2), wall, 0)
    gs.box(R, (-8.15, -3, 6.0), (8.15, 10.1, 6.2), wall, 0); gs.box(R, (-8.15, -3.0, -0.1), (8.15, -2.0, 0.0), gs.noise_mat((0.93, 0.86, 0.7), (0.85, 0.76, 0.6), 8, 0.95, 0.15), 0)
    for k in range(22):
        sx = -7.95 if k % 2 else 7.95; gc.prim("sphere", (0.045,) * 3, (sx, rng.uniform(0, 9.5), rng.uniform(2.2, 5.6)), gs.glow((1.0, 0.95, 0.7), 4), R)
    bpy.context.view_layer.update()
    for c in [c for c in R.children if c.type == "MESH" and abs(c.location.y - 4.01) < 0.005 and abs(c.location.z - 0.7) < 0.005]: c.scale = (0, 0, 0)   # founders' sticks poked out under the island
    for f_ in LG["founders"]:                                   # the founders' eyes ride with their cut-outs (they were left behind when a founder moved)
        for o in [c for c in R.children if c.type == "MESH" and abs(c.location.y - 3.98) < 0.005 and abs(c.location.z - 1.1) < 0.005 and abs(c.location.x - f_.location.x) < 0.1]:
            mw = o.matrix_world.copy(); o.parent = f_; o.matrix_world = mw
    pl = []
    for k in range(8):                                          # paper players: pale cut-outs on sticks that slide in from the page edges
        x = (-1 if k % 2 else 1) * (6.5 + rng.uniform(0, 1)); y = rng.uniform(2.6, 7.4)
        d_ = gc.prim("cyl", (0.16, 0.16, 0.012), (x, y, 0.17), gc.mat((0.97, 0.95, 0.9), 0.9), R, rot=(N, 0, 0), segs=16)   # stands on its rim on the page
        pl.append(d_); d_.scale = (0, 0, 0)
    return pl
LPLAYERS = _diorama()
def town_base(lamp_e=6.0, night=False):
    for g in TW["lamps"]: glowk(g, 0, lamp_e); ekey(own(g), ST.f1, lamp_e)
    lights(TW["lights"], 45 if night else 70)                  # ep4 fix: night was 220 (brighter than day, the street read as daylight)
    for f in range(ST.f0, ST.f1 + 1, 12): keyv(TW["bolt"], "rotation_euler", f, (0, 0, f * 0.03)); keyv(TW["bolt"], "location", f, (0, 0, 1.75 + 0.08 * math.sin(f * 0.05)))
_RIM = {}
def rim(name, e=90.0):
    """A cool rim/kicker parented above and behind a gim, on only for the current shot (navy Ping vanished into the night)."""
    if name not in _RIM:
        L = bpy.data.objects.new("rim_" + name, bpy.data.lights.new("rim_" + name, "POINT")); S.collection.objects.link(L); L.data.color = (0.65, 0.78, 1.0); L.data.shadow_soft_size = 0.3
        L.parent = GIM[name]["root"]; L.location = (0, 0, 1.25); L.data.energy = 0.0; L.data.keyframe_insert("energy", frame=1); _RIM[name] = L
    L = _RIM[name]
    for f, v in ((ST.f0 - 1, 0.0), (ST.f0, e), (ST.f1, e), (ST.f1 + 1, 0.0)): L.data.energy = v; L.data.keyframe_insert("energy", frame=max(1, f))
def drain2(name, t, grey=(0.45, 0.45, 0.5)):
    """A gim touched by the fog loses its colour from shot time t on (stays grey for the rest of the film)."""
    g = GIM[name]["g"]
    for o in [g.body_obj] + list(g.feet):
        if not o.get("own"):
            m = o.material_slots[0].material.copy(); o.material_slots[0].link = "OBJECT"; o.material_slots[0].material = m; o["own"] = 1
        m = o.material_slots[0].material; b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); c0 = tuple(b.inputs["Base Color"].default_value)
        f = ST.fr(t); b.inputs["Base Color"].default_value = c0; b.inputs["Base Color"].keyframe_insert("default_value", frame=max(1, f - 1))
        b.inputs["Base Color"].default_value = (*[x ** 2.2 for x in grey], 1); b.inputs["Base Color"].keyframe_insert("default_value", frame=f + 30)
FOG = fx.fog_bank(TR, (30, 40, -8, 8, 0, 4), 160, seed=4)
for o in FOG[0]:                                                # ep4 fix: a low ground fog (the bank was a wall of big cubes hanging in the sky)
    o.location.z = 0.1 + o.location.z * 0.28; o.scale = tuple(v * 0.72 for v in o.scale)
for o in FOG[1]: o.location.z = 0.2 + o.location.z * 0.45
def _soft_fog():
    """ep4: soft, see-through, noise-faded fog puffs instead of hard grey cubes (gk_fx untouched)."""
    m = bpy.data.materials.new("ep4_fog_soft"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.42, 0.42, 0.47, 1); b.inputs["Roughness"].default_value = 1.0
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 2.2; nz.inputs["Detail"].default_value = 4.0
    lw = nt.nodes.new("ShaderNodeTexCoord"); fr = nt.nodes.new("ShaderNodeLayerWeight"); fr.inputs["Blend"].default_value = 0.6
    mu = nt.nodes.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu2 = nt.nodes.new("ShaderNodeMath"); mu2.operation = "MULTIPLY"; mu2.inputs[1].default_value = 0.55
    nt.links.new(lw.outputs["Object"], nz.inputs["Vector"]); nt.links.new(nz.outputs["Fac"], mu.inputs[0]); nt.links.new(fr.outputs["Facing"], mu.inputs[1])
    inv = nt.nodes.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0; nt.links.new(fr.outputs["Facing"], inv.inputs[1])
    nt.links.new(nz.outputs["Fac"], mu.inputs[0]); nt.links.new(inv.outputs[0], mu.inputs[1]); nt.links.new(mu.outputs[0], mu2.inputs[0]); nt.links.new(mu2.outputs[0], b.inputs["Alpha"])
    for o in FOG[0]:
        o.data.materials.clear(); o.data.materials.append(m); o.scale = tuple(v * 1.35 for v in o.scale)
        sd = o.modifiers.new("soft", "SUBSURF"); sd.levels = 2; sd.render_levels = 2
        for pg in o.data.polygons: pg.use_smooth = True
_soft_fog()
FOGP = [(Vector(o.location), max(0.35, max(o.dimensions) * 0.6)) for o in FOG[0]]
def fogs(dx=None): FOGS[:] = [] if dx is None else [(p + Vector((dx, 0, 0)), r) for p, r in FOGP]
def fog_show(t0=0.0, flick=True):
    for o in FOG[0] + FOG[1]: appear(o, t0, 999)
    if flick: fx.flicker(FOG[1], ST.fr(t0), ST.f1, seed=ST.f0)
def storm(t0, t1=999):
    for i, o in enumerate(LG["storm"]): appear(o, t0 + 0.08 * i, t1)
    for o in LG["storm_eyes"]: appear(o, t0 + 2.0, t1)

# =================================================================== CHAPTER 7: LEGENDS
# 1. at the fountain (hand-off 3->4 held, then Nana begins)
A = stand({"NanaGloop": (0, -2.0, So), "JackGim": (0, -3.6, N), "WilliamGim": (1.2, -3.4, N), "EmmaGim": (-1.2, -3.4, N), "Dot": (2.0, -3.0, N * 0.9)})
A["Dot"].hop(9.6, 0.2); A["NanaGloop"].look(14, 20, 0.0, 0.4)
cover("fountain", 22, "TOWN", "night", A, [(1.2, "NANA", "Before the town, before the games, there was one island."), (6.0, "NANA", "One small light, floating in the dark."),
      (9.8, "DOT", "The first server!"), (11.6, "NANA", "Hush, Dot. Who is telling this?"), (14.2, "DOT", "You are, Nana."), (16.4, "NANA", "Good. Then listen.")],
      plan=[(0, "K", dict(keys=[(0, (3.49, 0.44, 1.85), (0.4, -3.08, 0.5), 32), (5.0, (3.35, 0.56, 1.85), (0.4, -3.08, 0.5), 32)])), (5.0, "NanaGloop", {}), (9.6, "Dot", {}), (11.4, ("NanaGloop", "Dot"), dict(spk="NanaGloop")), (14.5, "Dot", dict(side=-1)), (16.2, "NanaGloop", dict(side=-1))], after=lambda: town_base(6.0, night=True))
# 2. the legend diorama: the first island
def a():
    lights(LG["lights"], 900); glowk(LG["core"], 0, 1.0); glowk(LG["core"], 6, 5.0)
    for o in LG["storm"] + LG["storm_eyes"] + [LG["lock"]]: appear(o, 999, 1000)
    r_ = random.Random(21)
    for i, f_ in enumerate(LG["founders"]):                    # ep4 fix: pop-up page - each founder lies flat on the island and swings up (overshoot, settle), no longer rising through it
        t = 7.6 + i * 0.55 + r_.uniform(0, 0.3); x = f_.location.x
        for dt, z, rx in ((-99, 0.87, 0.0), (0, 0.87, 0.0), (0.12, 0.86, -0.12), (0.45, 1.06, N * 1.18), (0.7, 1.05, N * 0.92), (0.95, 1.05, N * 1.03), (1.2, 1.05, N)):
            fr_ = 1 if dt < -50 else ST.fr(t + dt); keyv(f_, "location", fr_, (x, 4.0, z)); keyv(f_, "rotation_euler", fr_, (rx, 0, 0))
        tt = t + 1.2 + r_.uniform(0.2, 0.8)
        while tt < 20.5:                                        # paper flutter: each sways on its own rhythm, never frozen
            keyv(f_, "rotation_euler", ST.fr(tt), (N + r_.uniform(-0.12, 0.08), r_.uniform(-0.14, 0.14), 0)); tt += r_.uniform(0.9, 1.7)
ST.no_direct = True
shot("legend_island", 20, "LEGEND", [(0, (-0.5, -3, 2.7), (0, 5, 1.0), 35), (12.5, (0.5, 0.6, 1.6), (0, 4.2, 1.0), 38), (20, (-0.3, 1.1, 1.5), (0, 4.2, 1.05), 40)], {}, "void",   # one eased push-in
     [(1.0, "NANA", "The founders woke on that island. Five of them."), (6.0, "NANA", "They had no names. No faces. Just a little energy each."),
      (11.4, "NANA", "So they built. Houses, then roads, then games."), (16.0, "NANA", "And the players came, and the island grew.")], after=a)
# 2b. the players come and the island grows
def a():
    lights(LG["lights"], 700); glowk(LG["core"], 0, 2.0); glowk(LG["core"], 20, 6.0)
    for o in LG["storm"] + LG["storm_eyes"] + [LG["lock"]]: appear(o, 999, 1000)
    r_ = random.Random(44)
    for i, f_ in enumerate(LG["founders"]):                    # each founder its own rhythm: anticipation dip, rise with a rock, settle
        t = 1.0 + r_.uniform(0, 1.6); x0 = f_.location.x
        while t < 21:
            h = r_.uniform(0.16, 0.32); rk = r_.choice((-1, 1)) * r_.uniform(0.12, 0.25)
            for dt, z, ry in ((0, 1.05, 0), (0.25, 0.99, -rk * 0.3), (0.55, 1.05 + h, rk), (0.9, 1.05 + h * 0.8, rk * 0.5), (1.25, 1.03, -rk * 0.25), (1.5, 1.05, 0)):
                keyv(f_, "location", ST.fr(t + dt), (x0, 4.0, z)); keyv(f_, "rotation_euler", ST.fr(t + dt), (N, ry, 0))
            t += 1.5 + r_.uniform(1.2, 3.4)
    for k, d_ in enumerate(LPLAYERS):                           # players come from everywhere, one at a time
        t0 = 0.8 + k * 1.3 + r_.uniform(0, 0.6); p1 = d_.location.copy(); p2 = Vector((p1.x * 0.38, p1.y, 0.17))
        keyv(d_, "scale", 1, (0, 0, 0)); keyv(d_, "scale", ST.fr(t0) - 1, (0, 0, 0)); keyv(d_, "scale", ST.fr(t0), (1, 1, 1)); keyv(d_, "scale", ST.f1 + 1, (0, 0, 0))
        for j in range(5):
            u = j / 4.0; w = u * u * (3 - 2 * u); keyv(d_, "location", ST.fr(t0 + 2.6 * u), (p1.x + (p2.x - p1.x) * w, p1.y, 0.17 + (0.08 if j % 2 else 0)))
        keyv(d_, "rotation_euler", ST.fr(t0 + 2.6), (N, 0.15 * (1 if k % 2 else -1), 0)); keyv(d_, "rotation_euler", ST.fr(t0 + 3.1), (N, 0, 0))
    at(LG["island"], "scale", 0, (0.8, 0.8, 0.8)); at(LG["island"], "scale", 20, (1.15, 1.15, 1.0))
ST.no_direct = True
shot("legend_players", 22, "LEGEND", [(0, (-2.6, -0.6, 2.8), (0, 5, 1.0), 32), (22, (2.6, -0.2, 2.6), (0, 5, 1.1), 32)], {}, "void",
     [(1.0, "NANA", "Players came from everywhere. Every answer they gave made a little energy."), (7.4, "NANA", "And energy made streets, and streets made a town."),
      (12.6, "NANA", "The founders worked the games by day, and by night they had the island to themselves."), (18.6, "NANA", "That is where days off come from.")], after=a)
# 3. the storm arrives
def a():
    lights(LG["lights"], 600); glowk(LG["core"], 0, 5.0); glowk(LG["core"], 10, 1.2); storm(3.0); appear(LG["lock"], 999, 1000)
    for i, o in enumerate(LG["storm"]):
        p0 = o.location.copy(); keyv(o, "location", ST.fr(3), p0); keyv(o, "location", ST.fr(20), (p0.x * 0.5, p0.y - 2.0, p0.z - 0.8))
        keyv(o, "rotation_euler", ST.fr(3), tuple(o.rotation_euler)); keyv(o, "rotation_euler", ST.fr(20), (o.rotation_euler.x + 2.0, o.rotation_euler.y + 1.0, o.rotation_euler.z))
ST.no_direct = True
shot("legend_storm", 22, "LEGEND", cut([(0, (0, -1.5, 1.6), (0, 6, 2.2), 30), (10, (-0.8, -1.0, 1.4), (0, 7, 2.6), 30), None, (10.03, (0.5, 0.4, 0.9), (0, 7, 2.7), 28), (22, (0.2, 0.9, 0.9), (0, 7, 2.9), 28)]), {}, "void",
     [(1.4, "NANA", "Then one night, someone opened a door to the outside."), (6.8, "NANA", "And something came through it. A storm of static."),
      (12.0, "NANA", "It wanted the island quiet. No players. No noise. Nothing."), (17.2, "VIRUS", "Only quiet.")], after=a)
# 4. the founders lock it in the core
def a():
    lights(LG["lights"], 800); storm(0, 12); appear(LG["lock"], 9.0, 999); glowk(LG["core"], 0, 1.2); glowk(LG["core"], 9, 6.0)
    for i, o in enumerate(LG["storm"]):
        p0 = o.location.copy(); keyv(o, "location", ST.fr(1), p0); keyv(o, "location", ST.fr(9), (0, 5, 1.3)); keyv(o, "scale", ST.fr(9), (1, 1, 1)); keyv(o, "scale", ST.fr(10), (0.05, 0.05, 0.05))
    for i, f_ in enumerate(LG["founders"]):
        keyv(f_, "location", ST.fr(2), tuple(f_.location)); keyv(f_, "location", ST.fr(7), (1.3 * math.cos(i * 1.256), 5 + 1.3 * math.sin(i * 1.256), 1.05))
ST.no_direct = True
shot("legend_lock", 22, "LEGEND", [(0, (2.4, 0.4, 2.4), (0, 5, 1.2), 35), (22, (-2.2, 0.8, 2.2), (0, 5, 1.2), 35)], {}, "void",
     [(1.0, "NANA", "The founders gave every bit of energy they had."), (5.6, "NANA", "They pulled the storm into the core and locked it there."),
      (10.4, "NANA", "And they faded. Grey. Quiet. All five."), (15.0, "NANA", "Their last words were a warning.")], after=a)
# 4b. what is left: the founders, grey
def a():
    lights(LG["lights"], 500); appear(LG["lock"], 0, 999); glowk(LG["core"], 0, 6.0); glowk(LG["core"], 20, 3.0)
    for o in LG["storm"] + LG["storm_eyes"]: appear(o, 999, 1000)
    for i, f_ in enumerate(LG["founders"]): keyv(f_, "location", ST.fr(0), (1.3 * math.cos(i * 1.256), 5 + 1.3 * math.sin(i * 1.256), 1.05))
ST.no_direct = True
shot("legend_after", 20, "LEGEND", cut([(0, (0, -0.6, 2.6), (0, 5, 1.1), 35), (10.5, (0.8, 0.2, 2.3), (0, 5, 1.1), 35), None, (10.53, (0.4, 0.6, 2.7), (0, 5, 1.1), 50), (20, (-0.3, 1.0, 2.6), (0, 5, 1.1), 50)]), {}, "void",
     [(1.0, "NANA", "Five grey stones still stand around the core."), (5.6, "NANA", "Nobody has seen them since. Nobody has needed to."), (11.0, "NANA", "The lock has held for a very long time."),
      (16.0, "VIRUS", "A very long time.")], after=a)
ST.no_direct = False
# 5. the warning
A = stand({"NanaGloop": (0, -2.0, So), "JackGim": (0, -3.6, N), "WilliamGim": (1.2, -3.4, N), "EmmaGim": (-1.2, -3.4, N), "Dot": (2.0, -3.0, N * 0.9)})
A["JackGim"].look(9, 16, 0.6, -0.3); A["EmmaGim"].look(11, 18, -0.6)
cover("warning", 24, "TOWN", "night", A, [(0.6, "NANA", "Never open a door to the outside. The storm is listening."), (5.8, "WILLIAM", "A door to the outside. Like a portal?"),
      (9.0, "NANA", "Like a portal."), (10.6, "EMMA", "Jack. The machine in the lab."), (13.0, "JACK", "That is a story. It is just a story."),
      (16.0, "NANA", "Stories are how we remember the true things."), (20.4, "DOT", "That was scary. Can we have cocoa?")], wide=-0.25, wh=1.4, after=lambda: town_base(6.0, night=True))
# 6. walking home
A = {}; A.update({"JackGim": Act(2.8, -0.8, E).go(0, 20, 16, -0.8, "walk"), "EmmaGim": Act(2.4, -1.5, E).go(0.3, 20, 15, -1.5, "walk"), "WilliamGim": Act(2.2, -0.6, E).go(0.6, 20, 14.2, -0.6, "walk"),
          "Dot": Act(3.4, -1.8, E).go(0, 20, 17, -1.8, "walk").hop(5, 0.25)})          # ep4 fix: they started inside the fountain (floor check)
scene("walk_home", 20, "TOWN", "night", A, [(1.0, "EMMA", "You touched it first. The button."), (3.6, "JACK", "Everybody touched it. Tyler dared us."),
      (6.6, "WILLIAM", "Technically I only touched the door frame."), (9.4, "JACK", "Nobody opened a storm. We fell into a game."), (13.0, "EMMA", "Then why do you keep looking east?"),
      (16.6, "JACK", "I am not. I am looking at... a tree.")], view=-pi / 2 - 0.3, after=lambda: town_base(6.0, night=True))
# 6b. cocoa at the Dottersons'
A = {"Mama": Act(1.4, 3.4, E, "sit"), "Pops": Act(3.4, 3.4, W_, "sit"), "Dot": Act(2.4, 4.3, So, "sit"), "JackGim": Act(2.0, 2.5, N, "sit"), "WilliamGim": Act(2.8, 2.5, N, "sit"), "EmmaGim": Act(1.4, 2.6, E + 0.3, "sit")}
A["Dot"].hop(3.0, 0.15); A["JackGim"].look(12, 24, -0.4, -0.3)
cover("cocoa", 24, "HOME", "night", A, [(1.0, "DOT", "Cocoa! Nana's story was the scary one."), (4.6, "POPS", "Nana tells it every Bolt Day. Every year a bit scarier."),
      (9.2, "MAMA", "It is a story about being careful. That is all."), (13.4, "WILLIAM", "Has anybody ever opened a door to the outside?"), (17.4, "POPS", "Not in my lifetime."),
      (20.6, "MAMA", "Bed. All of you.")], wide=-0.5, ch=1.2, after=lambda: lights(HM["lights"], 60) if "lights" in HM else None)
# 6c. bunks
A = {"WilliamGim": Act(5.1, 4.9, So, "sit", 0.2), "JackGim": Act(6.2, 4.9, So, "sit", 0.2), "EmmaGim": Act(7.3, 4.9, So, "sit", 0.2)}
A["JackGim"].face(9, W_ + 0.4).face(14, So)
cover("bunks", 20, "HOME", "night", A, [(1.0, "WILLIAM", "If the story is true, the lock is in the core."), (5.4, "EMMA", "And the core is where the exit is, Sprocket said."),
      (9.6, "WILLIAM", "So the exit and the storm are in the same place. Great design."), (14.4, "EMMA", "Jack? You are quiet."), (17.0, "JACK", "Just tired. Night.")],
      wide=-pi / 2, after=lambda: lights(HM["lights"], 110) if "lights" in HM else None)
# 6d. Jack slips out
A = {"JackGim": Act(6.2, 4.9, So, "sit", 0.2).pose(2, "stand").go(2.5, 3.2, 6.0, 4.0, "sneak", z=0.0).go(3.2, 9, 1.3, 1.5, "sneak").face(9.4, 0.6), "WilliamGim": Act(5.1, 4.9, So, "sit", 0.2), "EmmaGim": Act(7.3, 4.9, So, "sit", 0.2)}
cover("slip_out", 14, "HOME", "night", A, [(10.4, "JACK", "Just a look. Just one look.")], wide=-pi / 2 - 0.3,
      plan=[(0, "W", {}), (3.4, "K", dict(keys=[(3.4, (2.6, 0.5, 0.75), (5.6, 3.8, 0.5), 32), (9.2, (2.5, 0.5, 0.75), (1.4, 1.6, 0.5), 32)])), (9.2, "JackGim", {})], after=lambda: lights(HM["lights"], 110) if "lights" in HM else None)
# 7. Jack can't sleep: looking out at the east edge
A = stand({"JackGim": (16, 1.0, E), "Dot": (17.4, -0.2, N)})
A["JackGim"].go(2, 7, 22, 1.0, "walk"); A["Dot"].go(9, 12, 23.1, 0.2, "walk").face(12.2, W_ + 0.35)
A["JackGim"].hop(12.3, 0.08, 0.3).look(12.5, 15.0, 0.0, 0.25).face(15.6, E - 0.4).face(19.4, E - 0.55).look(21.5, 24, 0.4, 0.0).face(23.6, E)   # flinch at the blink, turn to Dot, glance back east
A["Dot"].hop(15.5, 0.12).look(16.0, 18.5, -0.4, 0.1).face(20.5, W_ + 0.25).hop(21.0, 0.08)
def a():
    town_base(5.0, night=True)
    for t, e in ((0, 9), (12, 9), (12.35, 0.1), (12.8, 14), (13.1, 0.2), (13.5, 12), (16, 12), (16.3, 0.05), (17.2, 0.05), (17.6, 10), (25, 10)): glowk(TW["edge_lamp"], t, e)   # brighter, slower stutter
ST.no_direct = True                                             # keep the hand-laid holds below (the auto director re-aimed the lamp POV at a shopfront)
scene("cant_sleep", 26, "TOWN", "night", A, [(3.0, "JACK", "It is just a story."), (9.6, "DOT", "Jack? You are supposed to be asleep."), (12.6, "JACK", "Did that lamp just blink?"),
      (15.4, "DOT", "Lamps do not blink. Lamps are lamps."), (19.0, "JACK", "Yeah. Go back to bed, Dot. I am coming.")], view=-pi / 2 + 0.7, after=a, keys=cut([                         # ep4 fix: hand-laid coverage (auto close-ups cropped Jack and one hold sat inside a house)
      (0, (14.5, -3.2, 1.2), (16.0, 1.0, 0.55), 35), (7.0, (20.5, -3.0, 1.15), (22.0, 1.0, 0.6), 35), None,
      (7.03, (24.6, -2.2, 1.0), (22.4, 0.8, 0.6), 40), (12.4, (24.4, -2.3, 1.0), (22.5, 0.7, 0.6), 38), None,
      (12.43, (19.6, -0.6, 1.0), (30.0, 1.6, 1.0), 30), (19.0, (20.0, -0.5, 0.98), (30.0, 1.4, 1.0), 33), None,
      (19.03, (22.4, -3.0, 1.05), (22.5, 0.6, 0.6), 38), (26, (22.6, -2.8, 1.0), (22.5, 0.6, 0.6), 40)]))
ST.no_direct = False
# 8. title-less chapter turn: the moon and the dark edge
fogs(0)
def a(): town_base(4.0, night=True); glowk(TW["edge_lamp"], 0, 0.0); fog_show(4.0)
shot("edge_night", 14, "TOWN", [(0, (24, -4, 1.4), (38, 0, 1.6), 28), (14, (26, -3.5, 1.3), (38, 0, 1.6), 30)], {}, "night", [(6.0, "VIRUS", "Someone opened the door."), (10.0, "VIRUS", "Thank you.")], after=a)

# =================================================================== CHAPTER 8: FIRST FOG
# 8b. Officer Ping's night patrol
A = {"OfficerPing": Act(14, 1.8, E).go(1, 14, 28, 1.8, "walk").look(2.8, 4.0, 0.7, 0.35).look(5.0, 6.3, 0.6, 0.3).look(10.5, 11.6, -0.5, 0.2)
     .face(14.3, E - 0.25).hop(14.35, 0.1, 0.3).look(14.6, 20, 0.1, 0.25).face(17.2, E).pose(17.4, "point").pose(19.0, "stand")}   # ep4 fix: Ping checks each lamp, flinches at the blink, then points at it
def a():
    town_base(5.0, night=True)
    for t, e in ((0, 10), (14, 10), (14.4, 0.1), (14.9, 14), (15.3, 0.2), (15.7, 11), (16.4, 0.05), (17.2, 0.05), (17.6, 10)): glowk(TW["edge_lamp"], t, e)   # brighter, slower stutter
    rim("OfficerPing")
cover("patrol", 20, "TOWN", "night", A, [(3.0, "PING", "Lamp nine, fine. Lamp ten, fine."), (8.6, "PING", "Quietest night of the year. Love it."), (15.0, "PING", "Lamp eleven, you are blinking at me.")],
      wide=-0.9, wlens=30, plan=[                                # ep4 fix: hand-laid dolly/pan/over-shoulder (the auto view pointed at the road and cut Ping)
          (0, "K", dict(keys=[(0, (17.5, -1.0, 1.0), (14.2, 2.2, 0.6), 35), (14.2, (30.0, -0.6, 1.0), (28.0, 2.2, 0.6), 38)])),
          (14.2, "K", dict(keys=[(14.2, (22.2, 1.1, 1.5), (34.0, 0.6, 0.5), 36), (20, (22.8, 1.05, 1.45), (34.0, 0.6, 0.55), 39)]))], after=a)
# 9. the fog creeps in along main street
def a():
    town_base(5.0, night=True); fog_show(0.0)
    for i, o in enumerate(FOG[0]):
        p0 = o.location.copy(); keyv(o, "location", ST.fr(0), p0); keyv(o, "location", ST.fr(20), (p0.x - 6, p0.y, p0.z))
    for k, sg in enumerate(("TOWN HALL", "DOTTERSON'S CORNER SHOP")):
        s_ = TW["shop"][sg].get("sign")
        if s_:
            for t, e in ((0, 3), (6 + k, 3), (6.2 + k, 0), (6.6 + k, 3), (9 + k, 0.2), (9.5 + k, 3), (20, 0.4)): glowk(s_, t, e)
fogs(-6)
A = {"Towngim1": Act(20, -1.0, E).go(3, 12, 27, -1.0, "walk")} if "Towngim1" in GIM else {}
cover("fog_creeps", 20, "TOWN", "night", A, [(8.0, "VIRUS", "So many little lights."), (13.0, "VIRUS", "So much noise.")],
      plan=[(0, "K", dict(keys=[(0, (13, -1.4, 3.1), (30, 0, 1.5), 28), (11, (15, -1.0, 2.8), (30, 0, 1.4), 28)]))] + ([(11, "Towngim1", dict(d=3.6, lens=40))] if A else []), after=a)
# 10. Towngim3 walks into it and loses its colour
A = {"Towngim3": Act(22, -1.2, E).go(1, 8, 29.0, -1.2, "walk").pose(8.5, "scared").pose(12, "stand").face(13, W_).go(14, 20, 25, -1.2, "sneak")}
def a(): town_base(5.0, night=True); fog_show(0.0); drain2("Towngim3", 9.0)
cover("grey", 20, "TOWN", "night", A, [], plan=[(0, ("Towngim3",), dict(ang=-pi / 2 + 0.6, d=3.3, lens=28)), (8.2, "Towngim3", dict(ang=pi - 0.9)), (13.5, ("Towngim3",), dict(ang=pi + 0.5, d=3.6, lens=35))], after=a)
# 11. Fogged gims lurch out
A = {"Fogged1": Act(34, 0.4, W_, "stand").go(2, 14, 26, 0.4, "sneak"), "Fogged2": Act(35, -1.6, W_, "stand").go(3, 14, 27, -1.6, "sneak"), "Towngim3": Act(25, -1.2, W_, "scared").go(6, 12, 18, -1.6, "run")}
def a(): town_base(5.0, night=True); fog_show(0.0)
cover("lurch", 16, "TOWN", "night", A, [(4.0, "VIRUS", "Go. Make them quiet."), (9.0, "VIRUS", "One light at a time.")],
      plan=[(0, ("Fogged1", "Fogged2"), dict(ang=pi + 0.3, h=0.7, lens=35)), (5.5, ("Towngim3",), dict(ang=pi - 0.4, d=4.5, lens=40)), (11.0, ("Fogged1", "Fogged2"), dict(ang=pi - 0.5, h=0.6, lens=40))], after=a)
# 12. the kids wake to the alarm
A = stand({"JackGim": (18.2, -2.4, N), "WilliamGim": (16.9, -2.45, N), "EmmaGim": (19.5, -2.45, N), "Dot": (18.2, -2.6, N), "Mama": (16.0, -1.7, E), "Pops": (20.6, -1.8, W_)})   # ep4 fix: Mama and Pops stood in the hedge (floor check)
A["JackGim"].go(0, 3, 18.4, -0.6, "run").face(3.2, E); A["WilliamGim"].go(0.3, 3.3, 17.2, 0.6, "run").face(3.5, E); A["EmmaGim"].go(0.2, 3.2, 17.2, -1.7, "run").face(3.4, E)
A["Dot"].go(1, 4, 19.0, -2.5, "run").face(4.1, E).pose(4.2, "scared"); A["Mama"].go(1, 4, 16.3, -1.5, "walk").face(4.2, E); A["Pops"].go(1, 4, 20.3, -1.6, "walk").face(4.2, E)
def a():
    town_base(5.0, night=True); fog_show(0.0)
    for f in range(ST.f0, ST.f1, 12):
        for L in TW["lights"][:6]: L.data.energy = 220 if (f // 12) % 2 else 80; L.data.keyframe_insert("energy", frame=f)
cover("alarm", 22, "TOWN", "night", A, [(0.6, "POPS", "That is the alarm bell. It has not rung in my lifetime."), (5.0, "DOT", "What is that? Over by the edge?"),
      (8.0, "MAMA", "Fog. Grey fog. Children, inside. Now."), (11.0, "JACK", "No. Somebody is in there."), (13.4, "EMMA", "Jack, wait for us!"), (16.0, "WILLIAM", "This is the opposite of inside.")],
      wide=0.5, wlens=28, wh=1.9, ch=1.45, after=a)               # ep4 fix: cameras above head height, so foreground heads stop blocking the frame
# 13. into the street, Officer Ping holds the line
A = {"OfficerPing": Act(24, 0, W_, "point"), "JackGim": Act(18, -0.6, E).go(0, 4, 22.4, -0.6, "run").pose(4.2, "stand"), "WilliamGim": Act(17.4, 0.4, E).go(0.4, 4.4, 21.8, 0.4, "run"),
     "EmmaGim": Act(17.0, -1.4, E).go(0.2, 4.2, 21.6, -1.4, "run"), "Towngim3": Act(26, -1.2, W_, "scared").go(2, 8, 20, -2.2, "run").pose(8.2, "scared"),
     "Fogged1": Act(28, 0.4, W_).go(0, 20, 26.5, 0.4, "sneak"), "Fogged2": Act(29, -1.6, W_).go(0, 20, 27.5, -1.6, "sneak")}
def a(): town_base(5.0, night=True); fog_show(0.0)
cover("the_line", 22, "TOWN", "night", A, [(0.8, "PING", "Stay back! Nobody past the lamp!"), (4.6, "JACK", "That gim. It was blue an hour ago."),
      (7.8, "WILLIAM", "It has lost its colour. And its energy reading."), (11.2, "EMMA", "Are you okay? Can you hear me?"), (14.4, "PING", "They cannot hear you. Not anymore."),
      (18.0, "JACK", "The story. The storm. It is real.")], wide=-pi / 2 + 0.2, wlens=28, after=a)
# 13b. Doc Patch checks the grey gim
A = {"DocPatch": Act(18, -2.6, E).go(0, 3, 19.4, -2.2, "run").face(3.2, E), "Towngim3": Act(20, -2.2, W_, "scared"), "EmmaGim": Act(21.6, -1.4, W_), "WilliamGim": Act(21.8, -0.2, W_)}
A["DocPatch"].hop(10, 0.1)
def a(): town_base(5.0, night=True); fog_show(0.0)
cover("doc", 22, "TOWN", "night", A, [(1.0, "DOC", "Let me through. Doctor. Let me through."), (5.6, "DOC", "No fever. No injury. Energy reading..."), (10.4, "DOC", "Nothing. Not low. Nothing."),
      (14.0, "WILLIAM", "Can you fix it?"), (16.4, "DOC", "I fix things that are broken. This is just... quiet.")], wide=pi / 2 - 0.2, wlens=30,
      plan=[(0, "W", {}), (5.4, ("DocPatch", "Towngim3"), dict(ang=pi / 2 + 0.3)), (10.2, "DocPatch", dict(ang=0.9)), (13.8, "WilliamGim", {}), (16.2, ("DocPatch", "Towngim3"), dict(ang=pi / 2 - 0.4)), (19.0, "DocPatch", dict(ang=1.0))], after=a)
# 14. Sprocket sees Glitch
A = {"Sprocket": Act(21, 1.6, E).go(0, 3, 24, 1.6, "run").pose(3.2, "stand").pose(9, "scared").go(16, 19, 26.2, 1.4, "walk"), "Glitch": Act(31, 1.0, W_, "stand").face(12, W_ + 0.3).go(18, 21, 34, 1.4, "walk"),
     "JackGim": Act(22.4, -0.6, E).look(10, 21, 0.6)}
def a(): town_base(5.0, night=True); fog_show(0.0)
cover("cog", 22, "TOWN", "night", A, [(1.0, "SPROCKET", "Is everybody okay? I heard the bell!"), (6.0, "SPROCKET", "Wait. Who is that?"), (10.2, "SPROCKET", "Cog?"),
      (12.4, "SPROCKET", "Cog! It is me! It is your brother!"), (16.4, "GLITCH", "No brother. No noise."), (19.0, "SPROCKET", "Cog, come back!")], wide=-pi / 2 - 0.5, wlens=28,
      plan=[(0, "W", {}), (5.8, "K", dict(keys=[(5.8, (21.0, 0.3, 1.0), (29, 1.5, 0.7), 40), (10.0, (21.4, 0.3, 1.0), (29, 1.5, 0.7), 40)])), (10.0, "Sprocket", dict(ang=-1.0)), (12.2, ("Sprocket", "JackGim"), dict(ang=-pi / 2 - 0.2)), (16.7, "Glitch", {}), (18.9, "Sprocket", dict(ang=-0.9))], after=a)
# 15. Jack drags Sprocket back
A = {"Sprocket": Act(26.2, 1.4, E, "scared").go(4, 7, 22, 0.6, "run"), "JackGim": Act(22.4, -0.6, E).go(2, 4, 25.6, 1.0, "run").go(4.2, 7.2, 21.4, 0.2, "run").face(7.5, E),
     "EmmaGim": Act(21.6, -1.4, E), "WilliamGim": Act(21.8, 0.4, E), "Fogged1": Act(26.5, 0.4, W_).go(0, 16, 25.4, 0.4, "sneak")}
def a(): town_base(5.0, night=True); fog_show(0.0)
cover("drag_back", 16, "TOWN", "night", A, [(0.6, "JACK", "Sprocket! Get out of there!"), (5.0, "SPROCKET", "That was my brother. That was Cog."), (8.6, "EMMA", "Your brother is in the fog?"),
      (11.2, "SPROCKET", "He went missing a whole season ago. Everybody said he logged out.")], wide=-pi / 2 - 0.9, wlens=30, after=a)
# 15b. the town wakes
A = {}; crowd(A, FOLK[:12], 9, (9.6, 14.2, -3, 2), face=E); r_ = random.Random(77)       # ep4 fix: each townsgim wakes in its own time and way
for n in FOLK[:12]:
    t = r_.uniform(0.3, 4.5); A[n].face(0, E + r_.uniform(-0.5, 0.5)).hop(r_.uniform(0.2, 1.8), r_.uniform(0.38, 0.6), 0.5)
    k = r_.randrange(4)
    if k == 0: A[n].hop(t, r_.uniform(0.3, 0.45), 0.45).pose(t + 0.5, "scared")                  # jumps, then shakes
    elif k == 1: A[n].pose(t, "scared").go(t + 0.4, t + 1.4, A[n].pos(0).x - r_.uniform(0.4, 0.8), A[n].pos(0).y, "walk")   # backs off
    elif k == 2: A[n].look(t, t + 2.5, r_.uniform(-0.8, 0.8), 0.1).pose(t + 2.6, "scared")    # looks round for the others first
    else: A[n].face(t, E + r_.uniform(-1.2, 1.2)).face(t + 1.2, E).pose(t + 1.5, "scared")
A["OfficerPing"] = Act(16.2, 1.2, W_ + 0.3).pose(1.6, "point").pose(5.0, "stand").face(5.2, W_); A["PostgimZip"] = Act(15.3, -0.7, E).pose(2.5, "scared").pose(7.6, "stand").hop(7.8, 0.18).look(8.4, 9.6, -0.6, 0.2).look(10.2, 12.4, 0.9, 0.1).pose(12.6, "scared")
def a(): town_base(5.0, night=True); fog_show(0.0); rim("OfficerPing", 70.0)
cover("town_wakes", 15, "TOWN", "night", A, [(2.0, "PING", "Everybody stay behind the lamp line!"), (8.0, "ZIP", "What is it? Is it a game? Is it a glitch?")],
      plan=[(0, "K", dict(keys=[(0, (19.8, -3.6, 1.6), (13.4, -0.2, 0.6), 28), (6.0, (19.3, -3.3, 1.5), (13.3, -0.2, 0.6), 30)])),      # the crowd, Ping on the right
            (6.0, "K", dict(keys=[(6.0, (18.5, -2.4, 0.95), (15.3, -0.7, 0.55), 45), (15, (18.0, -2.1, 0.9), (15.1, -0.6, 0.55), 48)]))], after=a)
# 16. the Mayor arrives and panics
A = {"MayorPip": Act(12, -0.4, E).go(0, 4, 19.6, -0.4, "run").hop(4.2, 0.3).pose(4.5, "scared").pose(10, "stand").pose(13, "scared"), "OfficerPing": Act(21, 1.4, W_),
     "JackGim": Act(21.4, 0.2, W_), "EmmaGim": Act(21.6, -1.4, W_), "WilliamGim": Act(22.2, -0.4, W_), "Sprocket": Act(22, 1.0, W_ + 0.3)}
def a(): town_base(5.0, night=True); fog_show(0.0)
cover("mayor_panic", 22, "TOWN", "night", A, [(1.0, "MAYOR", "What is happening? Who rang my bell?"), (4.8, "PING", "Fog on the east edge, Mayor. Two gone grey."),
      (8.0, "MAYOR", "Grey? On my street? Before Bolt Day cleanup?"), (11.6, "WILLIAM", "Sir. It is moving about one lamp every hour."), (15.4, "MAYOR", "Then we need a meeting! An emergency meeting!"),
      (19.2, "SPROCKET", "At dawn. Everybody at the fountain.")], wide=-pi / 2 - 0.2, wlens=30, wh=1.9, ch=1.45, wnames=["OfficerPing", "JackGim", "EmmaGim", "WilliamGim", "Sprocket"], after=a)   # ep4 fix: over the heads
# 17. Jack alone with the truth
A = stand({"JackGim": (21.4, 0.2, E), "EmmaGim": (19.8, -1.4, E)}); A["EmmaGim"].go(3.5, 5.2, 21.3, -1.3, "walk").face(5.3, E + 0.7); A["JackGim"].face(8.4, E - 0.6)
A["JackGim"].look(0, 6, 0.0, -0.3)
def a(): town_base(5.0, night=True); fog_show(0.0)
cover("truth", 22, "TOWN", "night", A, [(1.0, "JACK", "A door to the outside. The storm is listening."), (5.4, "EMMA", "You are thinking about the lab."),
      (8.6, "JACK", "I pressed it twice, Emma. The big red one."), (12.0, "EMMA", "We all walked in there. Tyler dared all of us."), (15.6, "JACK", "But I pressed it."),
      (18.4, "EMMA", "Then tomorrow we tell them. Together.")], wide=0.0, plan=[(0, "W", {}), (0.8, "JackGim", {}), (5.2, "EmmaGim", {}), (8.4, ("JackGim", "EmmaGim"), dict(ang=-0.2, spk="JackGim")), (11.8, "EmmaGim", dict(side=-1)), (15.4, "JackGim", dict(side=-1)), (18.2, ("JackGim", "EmmaGim"), dict(ang=0.3, spk="EmmaGim"))], wh=1.9, ch=1.45, after=a)
# 18. dawn: the whole town at the fountain (hand-off 4->5); ep4 fix: the closing move is a low crane-up, not a top-down grid
fogs()
A = {}; crowd(A, FOLK[:12], 5, (-7.4, -2.6, -4.0, -1.0), face=0.35); crowd(A, FOLK[12:24], 6, (2.6, 7.4, -4.0, -1.0), face=pi - 0.35)
r_ = random.Random(31)                                          # ep4 fix: break the grid rows - loose clusters, each gim facing, fidgeting and reacting on its own
for n in FOLK[:24]:
    p_ = A[n].path[0][1]; side = 1 if p_.x < 0 else -1; x = p_.x + r_.uniform(-0.5, 0.5); y = p_.y + r_.uniform(-0.45, 0.45) + 0.3 * math.sin(p_.x * 1.7)
    A[n] = Act(x, y, math.atan2(-1.05 - y, -x) + r_.uniform(-0.35, 0.35))
    for t in sorted(r_.uniform(0.5, 30) for _ in range(r_.randrange(2, 4))):
        k = r_.randrange(3)
        if k == 0: A[n].look(t, t + r_.uniform(1.2, 2.5), r_.uniform(-0.9, 0.9), r_.uniform(-0.1, 0.2))
        elif k == 1: A[n].hop(t, r_.uniform(0.1, 0.22))
        else: A[n].face(t, math.atan2(-1.05 - y, -x) + r_.uniform(-0.6, 0.6))
A.update(stand({"MayorPip": (0, -1.05, So, "stand", 0.4), "EmmaGim": (-1.2, -3, N), "JackGim": (0, -3, N), "WilliamGim": (1.2, -3, N), "Towngim3": (3, -1, W_)}))
def a(): town_base(1.5); fog_show(0.0)
cover("dawn_meeting", 31, "TOWN", "dawn", A, [(2.0, "MAYOR", "Citizens. Please. Remain calm. I am remaining calm."), (7.4, "MAYOR", "The fog is three streets away. Maybe two."),
      (11.6, "JACK", "Mister Mayor. We have to tell you something."), (15.4, "MAYOR", "Not now, young gim. The council meets at noon."), (19.6, "EMMA", "It is about where we came from."),
      (23.4, "MAYOR", "Noon! Everybody! Town hall!")],
      wnames=["MayorPip"] + KG, plan=[(0, "W", dict(ang=-pi / 2 - 0.9, h=1.5, lens=30)), (1.8, "MayorPip", {}), (7.2, ("MayorPip",) + tuple(KG), dict(ang=-pi / 2 + 0.9, h=1.5, spk="MayorPip")), (11.4, "JackGim", {}), (15.2, "MayorPip", dict(side=-1)),
            (19.4, "EmmaGim", {}), (23.2, "K", dict(keys=[(23.2, (-10.5, -1.4, 2.0), (0, -1.8, 0.6), 26), (31, (-10.0, -1.5, 2.6), (0, -1.8, 0.5), 26)]))], after=a)
