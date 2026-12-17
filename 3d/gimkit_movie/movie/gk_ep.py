"""Episode runner for Gimkit: The Movie (episodes 3+). One .blend, one 9-minute (540 s) timeline.
    python gk_ep.py N out.blend [--only shot1,shot2]        (bpy 4.5)
Reads epN_body.py. Everything above the line starting '# ==== SHOTS' is run first and must define:
    SET_LIST = [("KEY", builder, (ox, oy, oz)), ...]   builder(O) -> (root, handles); keep origins 200+ apart
    GIMS     = [gim specs]                 e.g. [gc.JACK_GIM, gc.WILL_GIM, gc.EMMA_GIM] + gc.NAMED + gc.EXTRAS
    HUMANS   = ["Jack", ...]               (may be [])
    PETS     = ["dagon", "axolotl", "finx"] subset (actors are named Dagon, Axolotl, Finx)
    BOSSES   = ["SlimeKing", "Golem"] subset
Everything after it is the shots, written with the helpers in this file. See EPISODE_GUIDE.md."""
import bpy, sys, os, math, random, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, "/home/user")
from mathutils import Vector
EP = int(sys.argv[1]); OUT = sys.argv[2]; ONLY = set(sys.argv[4].split(",")) if len(sys.argv) > 4 and sys.argv[3] == "--only" else None
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene; S.name = "Ep%d" % EP; S.render.fps = 24
S.render.engine = "CYCLES"; S.cycles.samples = 48; S.cycles.use_denoising = True; S.view_settings.view_transform = "Standard"
S.world = bpy.data.worlds.new("World"); S.world.use_nodes = True
sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN")); S.collection.objects.link(sun); sun.data.angle = 0.05
cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera")); S.collection.objects.link(cam); S.camera = cam; cam.data.clip_end = 600; cam.rotation_mode = "XYZ"
import gk_assets as gk, gk_cast as gc, gk_sets as gs, gk_sets2 as g2, gk_anim as ga, gk_direct as gd
gs.cinema(S)                                                    # 2048x858 scope, 24 fps
from gk_anim import Act
gs.init_mats(); pi = math.pi; N, E, W_, So = pi / 2, 0.0, pi, -pi / 2
_src = open(os.path.join(HERE, "ep%d_body.py" % EP)).read(); _i = _src.index("# ==== SHOTS"); _pre, _body = _src[:_i], "\n" * _src[:_i].count("\n") + _src[_i:]
PETS, BOSSES, HUMANS = [], [], []
exec(compile(_pre, "ep%d_body.py" % EP, "exec"), globals())
ORG = {k: o for k, fn, o in SET_LIST}; SETS = {}
for k, fn, o in SET_LIST: SETS[k] = fn(o); gs.collect(k, SETS[k][0]); print("set", k, flush=True)   # one collection per set
HUM = gc.build_humans(HUMANS); GIM = gc.build_gims(GIMS)
for p in PETS: GIM[p.capitalize()] = gk.make_pet(p.capitalize(), 0, -400, p)
if "SlimeKing" in BOSSES: GIM["SlimeKing"] = gk.make_slime_king(0, -400)
if "Golem" in BOSSES: HUM["Golem"] = gk.make_golem(0, -400)
print("cast", len(HUM), len(GIM), flush=True)
ST = ga.Stage(S, HUM, GIM)
KG = ["JackGim", "WilliamGim", "EmmaGim"]; PETN = [p.capitalize() for p in PETS]

# ------------------------------------------------------------------ helpers
def wv(setk, p): o = ORG[setk]; return (o[0] + p[0], o[1] + p[1], o[2] + p[2])
def keyv(o, path, f, v):
    setattr(o, path, v); o.keyframe_insert(path, frame=max(1, f))
def ekey(m, f, strength):
    b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Strength"].default_value = strength; b.inputs["Emission Strength"].keyframe_insert("default_value", frame=max(1, f))
def lights(objs, e):                                            # light energy, constant through the current shot (call inside after=)
    for o in objs:
        for f in (ST.f0, ST.f1): o.data.energy = e; o.data.keyframe_insert("energy", frame=f)
def own(o):
    if not o.get("own"): o.data.materials[0] = o.data.materials[0].copy(); o["own"] = 1
    return o.data.materials[0]
def glowk(o, t, e): ekey(own(o), ST.fr(t), e)                   # emission strength of an object's (own copy of its) material at shot time t
def hold(o, path, v):                                           # constant through the current shot
    for f in (ST.f0, ST.f1): keyv(o, path, f, v)
def at(o, path, t, v): keyv(o, path, ST.fr(t), v)               # key a property at shot time t
def appear(o, t0, t1):                                          # object visible only during [t0, t1] of this shot (scale keys)
    sc = tuple(o.scale) if max(o.scale) > 0.001 else (1, 1, 1)
    for f, v in ((1, (0, 0, 0)), (ST.fr(t0) - 1, (0, 0, 0)), (ST.fr(t0), sc), (ST.fr(t1), sc), (ST.fr(t1) + 1, (0, 0, 0))): keyv(o, "scale", f, v)
def trio(x, y, yaw, pose="stand", dx=1.2, z=0.0):
    return {"JackGim": Act(x, y, yaw, pose, z=z), "WilliamGim": Act(x + dx, y, yaw, pose, z=z), "EmmaGim": Act(x - dx, y, yaw, pose, z=z)}
def group_go(A, names, t0, t1, x, y, gait="walk", spread=0.8, along="x"):
    for i, n in enumerate(names):
        o = (i - (len(names) - 1) / 2) * spread; d = 0.15 * i
        A[n].go(t0 + d, t1 + d, x + (0 if along == "x" else o) - (0.5 * i if along == "x" else 0), y + (o if along == "x" else -0.4 * (i % 2)), gait)
def crowd(A, names, seed, box_, face=None, pose="stand", cheer_at=()):
    """Stand a crowd in a set-local box (x0, x1, y0, y1), jittered grid; optional cheering hops at given times."""
    r = random.Random(seed); n = len(names); cols = max(1, int(math.ceil(math.sqrt(n * (box_[1] - box_[0]) / max(0.1, box_[3] - box_[2]))))); rows = int(math.ceil(n / cols))
    for i, nm in enumerate(names):
        x = box_[0] + (i % cols + 0.5) / cols * (box_[1] - box_[0]) + r.uniform(-0.15, 0.15); y = box_[2] + (i // cols + 0.5) / rows * (box_[3] - box_[2]) + r.uniform(-0.15, 0.15)
        A[nm] = Act(x, y, face if face is not None else r.uniform(-pi, pi), pose)
        for t in cheer_at: A[nm].hop(t + r.uniform(0, 0.5), r.uniform(0.15, 0.35))
VO = []                                                         # (film seconds, CHAR, text, shot)
VMAP = dict(JACK="JackGim", WILLIAM="WilliamGim", EMMA="EmmaGim", SPROCKET="Sprocket", CHEF="ChefByte", COINZ="Coinz", DOT="Dot", MAMA="Mama", POPS="Pops", MAYOR="MayorPip", NANA="NanaGloop",
            FLAG="CaptainFlag", QUIZ="QuizmasterQ", GLITCH="Glitch", ELDER="ElderKilo", RAM="JudgeRam", MEG="CouncilorMeg", DOC="DocPatch", PING="OfficerPing", ZIP="PostgimZip", PIXEL="MissPixel",
            CRUMB="BakerCrumb", LOOP="DJLoop", SLIME="SlimeKing", GOLEM="Golem", DAGON="Dagon", AXOLOTL="Axolotl", FINX="Finx", TYLER="Tyler", ORTIZ="MsOrtiz", LILY="Lily", MOM="Mom", PRINCIPAL="Principal", JANITOR="Janitor")
def dur(text): return max(1.0, 0.36 * len(text.split()) + 0.3)
SHOTS = []; SCHED = {}
_sp = os.path.join(HERE, "..", "ep%d" % EP, "audio", "ep%d_sched.json" % EP)
if os.path.isfile(_sp):
    for i_, t_, d_, ch_, sh_ in json.load(open(_sp)): SCHED.setdefault(sh_, []).append((t_, d_))
def shot(name, secs, setk, cam, acts, look, lines=(), who=None, after=None, who_after=None):
    """cam keys and act positions are set-local. lines: (t, CHAR, text). who: CHAR -> actor name overrides. after(): extra keys, runs with ST.f0/ST.f1 of this shot."""
    SHOTS.append((name, secs)); t_film = (ST.f - 1) / 24.0
    for t, ch, tx in lines: VO.append((t_film + t, ch, tx, name))
    if ONLY and name not in ONLY:
        ST.f += secs * 24; return
    ST.O = Vector(ORG[setk]); m = dict(VMAP); m.update(who or {})
    sc_ = SCHED.get(name); voice = []
    for i_, (t, ch, tx) in enumerate(sorted(lines, key=lambda l: l[0])):
        st_, d_ = sc_[i_] if sc_ and len(sc_) == len(lines) else (t, dur(tx)); mm_ = dict(m)
        if who_after and t >= who_after[0]: mm_.update(who_after[1])
        if ch in mm_: voice.append((mm_[ch], st_, d_))
    separate(name, acts)
    gs.show_set(setk, ST.f)                                     # only this shot's set renders
    ST.shot(name, secs, [(t, wv(setk, p), wv(setk, q), ln) for t, p, q, ln in cam], acts, look, voice)
    gd.focus(ST, cam, acts)
    if after: after()
    print("shot", name, ST.f0, ST.f1, flush=True)
def _radius(n):
    c = GIM.get(n) or HUM.get(n) or {}; k = c.get("kind")
    if n in ("Golem", "SlimeKing"): return 1.25
    if k == "pet2": return 0.33
    if n in HUM: return 0.38
    return 0.62 * (c.get("sc") or 1.0)
def separate(name, acts, rounds=4):
    """No two characters may interpenetrate: every path point of every actor is pushed clear of the others
    (at that moment) by the overlap, unless one of them is airborne / on another level (z differs by > 0.5)."""
    names = [n for n in acts if (n in GIM or n in HUM)]; moved = 0
    for _ in range(rounds):
        hit = False
        for i, a in enumerate(names):
            A_ = acts[a]
            for k, (t, p) in enumerate(A_.path):
                for b in names[:i] + names[i + 1:]:
                    q = acts[b].pos(t)
                    if abs(p.z - q.z) > 0.5: continue
                    d = Vector((p.x - q.x, p.y - q.y, 0)); need = (_radius(a) + _radius(b)) * 0.98
                    if d.length < need:
                        if d.length < 1e-4: d = Vector((math.cos(i * 2.4), math.sin(i * 2.4), 0))
                        push = d.normalized() * (need - d.length) * (0.5 if i > names.index(b) else 0.5)
                        p = p + push; hit = True; moved += 1
                A_.path[k] = (t, p)
        if not hit: break
    if moved: print("separate", name, moved, flush=True)
def cut(keys): return [k for k in keys if k]                  # None marks a hard cut (the keys either side must be 0.03 s apart)
def credit(lines, t0, t1, size=0.06, y=-0.11):                  # text riding in front of the lens: lines = [(text, relative size)], visible t0..t1 of the CURRENT... call inside after=
    for i, (s_, k) in enumerate(lines):
        o = gs.text(s_, (0, y - i * size * 1.6, -1.2), size * k, cam, gc.mat((1, 1, 1), 0.5, emit=3.0), rot=(0, 0, 0), extrude=0.0)
        o.visible_shadow = False; sc = (1, 1, 1)
        sh = gs.text(s_, (0.0035 * k, -0.0035 * k, -0.003), size * k, o, gc.mat((0, 0, 0), 1.0), rot=(0, 0, 0), extrude=0.0); sh.location = (0.07 * size * k, -0.07 * size * k, -0.002); sh.data.size = size * k; sh.visible_shadow = False
        for f, v in ((1, (0, 0, 0)), (ST.fr(t0) - 1, (0, 0, 0)), (ST.fr(t0), sc), (ST.fr(t1), sc), (ST.fr(t1) + 1, (0, 0, 0))): keyv(o, "scale", f, v)
def flag_text(parent, s_, loc, size, col, rot, t0, t1, e=2.5):  # glowing sign text visible t0..t1 of the current shot (call inside after=)
    o = gs.text(s_, loc, size, parent, gs.glow(col, e), rot=rot)
    for f, v in ((1, (0, 0, 0)), (ST.fr(t0) - 1, (0, 0, 0)), (ST.fr(t0), (1, 1, 1)), (ST.fr(t1), (1, 1, 1)), (ST.fr(t1) + 1, (0, 0, 0))): keyv(o, "scale", f, v)
    return o


# ------------------------------------------------------------------ auto coverage (episodes 3-9)
from mathutils import Matrix
def DG(): return bpy.context.evaluated_depsgraph_get()
_CH = set()
def _charobj(ob):
    if not _CH:
        for c in list(HUM.values()) + list(GIM.values()):
            stack = [c["root"]]
            while stack:
                o = stack.pop(); _CH.add(o.name); stack.extend(o.children)
    return ob is not None and ob.name in _CH
import gk_sets3 as g3
HEAD = {}
def _hz(n):
    if n in HUM: return 1.15 if n != "Golem" else 2.4
    k = GIM.get(n, {}).get("kind")
    return {"pet2": 0.35, "slime": 1.2}.get(k, 0.55)
def _who(ch, who=None):
    m = dict(VMAP); m.update(who or {}); return m.get(ch, ch)
def scene(name, secs, setk, look, A, lines=(), view=None, dist=None, lens=35, who=None, after=None, wide_every=3, close=1.0, keys=None, high=0.0):
    """Shot with automatic coverage: an establishing wide on the principals, then a cut to each new speaker
    (a three-quarter close shot from in front of them, alternating sides), back to the wide every few lines.
    view: compass angle (rad) the wide camera sits at, seen from the group's centre (default: in front of the group).
    keys: explicit camera keys (skip auto). Moving actors are followed: each camera hold is keyed at its start and end."""
    if ONLY and name not in ONLY: return shot(name, secs, setk, [], A, look, lines, who=who, after=after)
    separate(name, A)                                           # resolve overlaps first, so the cameras frame where people really stand
    ST.O = Vector(ORG[setk]); ST.resolve(name, A, secs)         # ... and walk round each other and the furniture
    if keys is not None:
        return shot(name, secs, setk, keys, A, look, lines, who=who, after=after)
    lines0 = lines; lines = sorted(lines, key=lambda l: l[0]); sc_ = SCHED.get(name)
    if sc_ and len(sc_) == len(lines): lines = [(sc_[i][0], ch, tx) for i, (t, ch, tx) in enumerate(lines)]     # cut to each speaker when the voice really starts
    princ = [n for n in A if n in VMAP.values() or n in ("Golem", "SlimeKing")] or list(A)
    def centre(t):
        ps = [A[n].pos(t) for n in princ]; c = sum(ps, Vector()) / len(ps)
        r = max([(p - c).length for p in ps] + [0.6]); return c, r
    def front(t):
        v = Vector((0, 0, 0))
        for n in princ: y = A[n].yaw(t); v += Vector((math.cos(y), math.sin(y), 0))
        return math.atan2(v.y, v.x) if v.length > 0.3 else -pi / 2
    def wide(t0, t1):
        c0, r = centre(t0); c1, _ = centre(t1); a = view if view is not None else front(t0) + 0.35
        d = dist or max(4.0, r * 2.4 + 2.5); hz = sum(_hz(n) for n in princ) / len(princ)
        off = Vector((math.cos(a) * d, math.sin(a) * d, 1.4 + d * 0.25 + high))
        return [(t0, tuple(c0 + off), tuple(c0 + Vector((0, 0, hz))), lens), (t1, tuple(c1 + off + Vector((0.25 * math.cos(a + 1.57), 0.25 * math.sin(a + 1.57), 0))), tuple(c1 + Vector((0, 0, hz))), lens)]
    def closeup(n, t0, t1, side):
        p0 = A[n].pos(t0); p1 = A[n].pos(t1); y = A[n].yaw(t0); hz = _hz(n); d = (4.4 if n not in HUM else 4.0) * close * (1.5 if n in ("Golem", "SlimeKing") else 1.0)
        a = y + side * 0.5; off = Vector((math.cos(a) * d, math.sin(a) * d, 0.55 + hz * 0.3))
        return [(t0, tuple(p0 + off + Vector((0, 0, hz * 0.5))), tuple(p0 + Vector((0, 0, hz))), 52), (t1, tuple(p1 + off + Vector((0, 0, hz * 0.5))), tuple(p1 + Vector((0, 0, hz))), 52)]
    def _rad(n):
        k = GIM.get(n, {}).get("kind")
        return 1.3 if n in ("Golem", "SlimeKing") else 0.42 if n in HUM else 0.35 if k == "pet2" else 0.62
    def blocked(t_, cam, tgt, skip):
        """Does any actor (other than skip) stand between the camera and the subject, or swallow the camera?"""
        cam = Vector(cam); tgt = Vector(tgt); seg = tgt - cam; L2 = max(seg.length_squared, 1e-6); n_hit = 0
        for n in A:
            c = A[n].pos(t_) + Vector((0, 0, _hz(n) * 0.75)); r = _rad(n)
            if (c - cam).length < r + 0.35: n_hit += 3; continue
            if n in skip: continue
            u = max(0.0, min(1.0, (c - cam).dot(seg) / L2))
            if u > 0.92: continue
            if (cam + seg * u - c).length < r: n_hit += 1
        return n_hit
    def safe(tgt, pos, lens_, t_=0.0, skip=(), maxrot=1.7):
        """Pull the camera in front of any set geometry between it and the subject, and swing round until no other actor blocks the view."""
        tgt = Vector(tgt); best = None; O_ = Vector(ORG[setk]); dg = DG()
        def clutter(cp):
            """How much set dressing sits between this camera and the area round the subject (posts, counters, fountains ...)."""
            v = tgt - cp; L_ = v.length
            if L_ < 0.3: return 9
            fw = v / L_; rt = Vector((-fw.y, fw.x, 0)); rt = rt.normalized() if rt.length > 1e-3 else Vector((1, 0, 0)); n_ = 0
            for lat, up_ in ((0, 0), (0.6, 0), (-0.6, 0), (1.3, 0), (-1.3, 0), (0, 0.5), (0, -0.45), (0.9, -0.4), (-0.9, -0.4)):
                q = tgt + rt * lat + Vector((0, 0, up_)); dv = q - cp; Lq = dv.length; dq = dv / Lq; o = cp + O_; rem = Lq * 0.8
                for _ in range(6):
                    hit, loc, nrm, idx, ob, mw = S.ray_cast(dg, o, dq, distance=rem)
                    if not hit: break
                    if not _charobj(ob): n_ += 1; break
                    step = (loc - o).length + 0.03; o = loc + dq * 0.03; rem -= step
                    if rem <= 0: break
            return n_
        for dz in (0.0, 1.3):
          for da in (0.0, 0.25, -0.25, 0.5, -0.5, 0.8, -0.8, 1.0, -1.0, 1.3, -1.3, 1.6, -1.6):      # never swing round behind the subject
            if abs(da) > maxrot: continue
            d = Vector(pos) - tgt; d = Matrix.Rotation(da, 3, "Z") @ d; d.z += dz; L = d.length; dn = d.normalized()
            hit, loc, nrm, idx, ob, mw = S.ray_cast(dg, tgt + O_ + dn * 0.05, dn, distance=L)
            if hit: loc = loc - O_
            while hit and _charobj(ob):
                o2 = loc + dn * 0.02; rem = L - (o2 - tgt).length
                if rem <= 0: hit = False; break
                hit, loc, nrm, idx, ob, mw = S.ray_cast(dg, o2 + O_, dn, distance=rem)
                if hit: loc = loc - O_
            Lh = ((loc - tgt).length - 0.35) if hit else L
            sc_ = Lh / L; cp = tgt + dn * Lh; bl = blocked(t_, cp, tgt, skip); cl_ = clutter(cp)
            score = sc_ - 0.6 * bl - 0.22 * cl_ - 0.04 * abs(da) - 0.06 * dz
            if best is None or score > best[0]: best = (score, tuple(cp), max(16.0, lens_ * max(sc_, 0.4)) if sc_ < 0.98 else lens_)
            if sc_ > 0.7 and bl == 0 and cl_ == 0: break
          if best[0] > 0.6: break
        return best[1], best[2]
    def fixk(ks, skip=(), maxrot=1.7):
        out = []
        for (t_, p_, q_, l_) in ks:
            p2, l2 = safe(q_, p_, l_, t_, skip, maxrot); out.append((t_, p2, q_, l2))
        return out
    segs = []; t = 0.0; last = None; k = 0
    first = lines[0][0] if lines else secs
    segs.append(("W", 0.0, max(first, min(secs, 2.5))))
    for i, (tl, ch, tx) in enumerate(lines):
        n = _who(ch, who)
        if n not in A: continue
        k += 1
        nxt = next((l[0] for l in lines[i + 1:] if _who(l[1], who) != n), secs)
        s0 = max(tl - 0.2, segs[-1][2] if segs else 0.0); s1 = min(secs, max(nxt - 0.2, s0 + 2.0))
        if s1 - s0 < 1.5 or n == last: continue
        segs.append(("W" if k % wide_every == 0 else n, s0, s1)); last = n
    if segs[-1][2] < secs: segs.append(("W", segs[-1][2], secs))
    keys_ = []; side = 1
    for j, (kind, s0, s1) in enumerate(segs):
        s1 = min(s1, secs)
        if s1 - s0 < 0.2: continue
        ks = fixk(wide(s0, s1), set(princ)) if kind == "W" else fixk(closeup(kind, s0, s1, side), {kind}, 1.0)
        side = -side
        if keys_:
            prev_t = keys_[-1][0]; ks[0] = (max(ks[0][0], prev_t + 0.03),) + ks[0][1:]
            if ks[1][0] <= ks[0][0]: ks[1] = (ks[0][0] + 0.05,) + ks[1][1:]
            keys_.append(None)
        keys_.extend(ks)
    return shot(name, secs, setk, cut(keys_), A, look, lines0, who=who, after=after)
def stand(spec, pose="stand"):
    """{'JackGim': (x, y, yaw[, pose[, z]])} -> {name: Act}"""
    out = {}
    for n, v in spec.items():
        x, y, yaw = v[:3]; out[n] = Act(x, y, yaw, v[3] if len(v) > 3 else pose, z=v[4] if len(v) > 4 else 0.0)
    return out

exec(compile(_body, "ep%d_body.py" % EP, "exec"), globals())

assert sum(s[1] for s in SHOTS) == 540, sum(s[1] for s in SHOTS)
ST.finish(); gs.finish_sets()
json.dump(dict(shots=SHOTS, vo=VO), open(os.path.join(os.path.dirname(os.path.abspath(OUT)), "ep%d_cues.json" % EP), "w"), indent=1)
MIX = os.path.join(HERE, "..", "ep%d" % EP, "audio", "ep%d_mix.wav" % EP)
if os.path.isfile(MIX) and not ONLY:
    se = S.sequence_editor_create(); st_ = (se.strips if hasattr(se, "strips") else se.sequences).new_sound("Soundtrack+Voices", os.path.abspath(MIX), 1, 1); st_.sound.pack()
S.render.image_settings.file_format = "FFMPEG"; S.render.ffmpeg.format = "MPEG4"; S.render.ffmpeg.codec = "H264"; S.render.ffmpeg.audio_codec = "AAC"; S.render.filepath = "//gimkit_movie_ep%d_" % EP
S.sync_mode = "AUDIO_SYNC"; S.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(OUT), compress=True); print("SAVED", OUT, "frames", S.frame_end, "objects", len(bpy.data.objects))
