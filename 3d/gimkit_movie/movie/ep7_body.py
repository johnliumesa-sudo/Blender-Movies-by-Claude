# Episode 7 "The Slime King": ch.13 The Swamp Map, ch.14 The King's Bridge. Starts on hand-off 6->7, ends on 7->8.
import gk_sets3 as g3
SET_LIST = [("ARENA", gs.arena, (0, 0, 0)), ("SWAMP", g3.swamp, (300, 0, 0)), ("BRIDGE", g3.bridge, (600, 0, 0)), ("BACK", gs.backstage, (900, 0, 0))]
GIMS = [gc.JACK_GIM, gc.WILL_GIM, gc.EMMA_GIM] + [g for g in gc.NAMED if g[0] in ("Sprocket",)] + [g for g in gc.NAMED2 if g[0] == "Glitch"]
PETS = ["dagon", "axolotl", "finx"]; BOSSES = ["SlimeKing"]
# ==== SHOTS
S.render.resolution_x = 1920; S.render.resolution_y = 804; cam.data.sensor_fit = "HORIZONTAL"      # 2.39:1, the film's frame
AR = SETS["ARENA"][1]; SW = SETS["SWAMP"][1]; BR = SETS["BRIDGE"][1]
KG = ["JackGim", "WilliamGim", "EmmaGim"]; ST_ = SW["stones"]
PL = sorted(BR["planks"], key=lambda o: o.location.y); SAG = min(o.location.z for o in PL)
# ---- temp 12-24 (ep7 worker): far-cliff floor tiles that unload in `collapse`; the cliff box is rebuilt round a hole
HOLE = (-2.0, 2.0, 17.8, 21.0); TILE = 0.8; TILES = []
def _chasm_fog():
    """A real fog bank in the chasm (a volume), so the bridge spans fog, not a grey cliff face, and the drop falls into it."""
    R = SETS["BRIDGE"][0]; m = bpy.data.materials.new("ep7_chasm_fog"); m.use_nodes = True; nt = m.node_tree
    for n_ in list(nt.nodes):
        if n_.type == "BSDF_PRINCIPLED": nt.nodes.remove(n_)
    v = nt.nodes.new("ShaderNodeVolumePrincipled"); v.inputs["Color"].default_value = (0.55, 0.45, 0.75, 1); v.inputs["Density"].default_value = 0.55
    v.inputs["Emission Color"].default_value = (0.45, 0.3, 0.7, 1); v.inputs["Emission Strength"].default_value = 0.12
    v.inputs["Emission Strength"].default_value = 0.05
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.4; nz.inputs["Detail"].default_value = 6; nz.inputs["Distortion"].default_value = 0.8; mp = nt.nodes.new("ShaderNodeMapRange"); mp.inputs[1].default_value = 0.42; mp.inputs[2].default_value = 0.66; mp.inputs[3].default_value = 0.0; mp.inputs[4].default_value = 1.3
    nt.links.new(nz.outputs[0], mp.inputs[0])
    tc = nt.nodes.new("ShaderNodeTexCoord"); sz = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Generated"], sz.inputs[0])
    dep = nt.nodes.new("ShaderNodeMath"); dep.operation = "SUBTRACT"; dep.inputs[0].default_value = 1.0; nt.links.new(sz.outputs[2], dep.inputs[1])    # 0 at the top, 1 at the bottom
    pw = nt.nodes.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 1.6; nt.links.new(dep.outputs[0], pw.inputs[0])
    dn = nt.nodes.new("ShaderNodeMath"); dn.operation = "MULTIPLY"; nt.links.new(pw.outputs[0], dn.inputs[0]); nt.links.new(mp.outputs[0], dn.inputs[1])
    d2 = nt.nodes.new("ShaderNodeMath"); d2.operation = "MULTIPLY"; d2.inputs[1].default_value = 0.9; nt.links.new(dn.outputs[0], d2.inputs[0]); nt.links.new(d2.outputs[0], v.inputs["Density"])
    out = next(n_ for n_ in nt.nodes if n_.type == "OUTPUT_MATERIAL"); nt.links.new(v.outputs[0], out.inputs["Volume"])
    tr_ = nt.nodes.new("ShaderNodeBsdfTransparent"); nt.links.new(tr_.outputs[0], out.inputs["Surface"])      # no surface: fog only
    o = g3.box(R, (-14, 4.9, -7.5), (14, 21.5, -0.25), m, 0); o.visible_shadow = False; o.data.materials[0] = m; return o
_chasm_fog()
def _far_cliff():
    R = SETS["BRIDGE"][0]; old = [o for o in R.children if o.type == "MESH" and abs(o.location.y - 19.5) < 0.01 and abs(o.location.x) < 0.01]
    for o in sorted(old, key=lambda o: o.location.z):
        lo = tuple(o.location[i] - o.dimensions[i] / 2 for i in range(3)); hi = tuple(o.location[i] + o.dimensions[i] / 2 for i in range(3)); m = o.data.materials[0]
        x0, x1, y0, y1 = HOLE
        for a, b in (((lo[0], lo[1]), (x0, hi[1])), ((x1, lo[1]), (hi[0], hi[1])), ((x0, lo[1]), (x1, y0)), ((x0, y1), (x1, hi[1]))):
            g3.box(R, (a[0], a[1], lo[2]), (b[0], b[1], hi[2]), m, 0.02 if hi[2] - lo[2] < 1 else 0.2)
        bpy.data.objects.remove(o)
    gone = [o for o in R.children if o.type == "MESH" and HOLE[0] - 0.3 < o.location.x < HOLE[1] + 0.3 and HOLE[2] < o.location.y < HOLE[3] and -0.6 < o.location.z < 3]
    for o in gone: bpy.data.objects.remove(o)
    tm = gs.noise_mat((0.5, 0.47, 0.52), (0.4, 0.38, 0.43), 6, 0.85, 0.2); rng = random.Random(77)
    nx = int(round((HOLE[1] - HOLE[0]) / TILE)); ny = int(round((HOLE[3] - HOLE[2]) / TILE))
    for i in range(nx):
        for j in range(ny):
            x = HOLE[0] + (i + 0.5) * TILE; y = HOLE[2] + (j + 0.5) * TILE
            t = g3.box(R, (x - TILE / 2 + 0.02, y - TILE / 2 + 0.02, -0.3), (x + TILE / 2 - 0.02, y + TILE / 2 - 0.02, 0.02), tm, 0.025)
            t.rotation_euler = (rng.uniform(-0.01, 0.01), rng.uniform(-0.01, 0.01), rng.uniform(-0.015, 0.015)); TILES.append(t)
    fog = gs.glow((0.55, 0.4, 0.75), 0.6) if hasattr(gs, "glow") else None
    for k in range(7): g3.prim("sphere", (rng.uniform(1.0, 1.8),) * 2 + (0.5,), (rng.uniform(-1.5, 1.5), rng.uniform(18, 21), rng.uniform(-5.5, -3.5)), fog, R, segs=10)
    print("far cliff tiles", len(TILES), "removed dressing", len(gone), flush=True)
_far_cliff()
# ---- King skin: purple (fogged) <-> green (cured), wiped crown-down by one keyed value
def _king_skin():
    body = GIM["SlimeKing"]["body"]; m = body.data.materials[0].copy(); body.data.materials[0] = m; nt = m.node_tree; N_ = nt.nodes; L_ = nt.links.new
    b = N_["Principled BSDF"]; at_ = next(n for n in N_ if n.type == "ATTRIBUTE")
    hs = N_.new("ShaderNodeHueSaturation"); hs.inputs["Hue"].default_value = 0.0; hs.inputs["Saturation"].default_value = 1.15; hs.inputs["Value"].default_value = 1.2; L_(at_.outputs["Color"], hs.inputs["Color"])
    sp = N_.new("ShaderNodeSeparateColor"); L_(at_.outputs["Color"], sp.inputs["Color"])
    mk = N_.new("ShaderNodeMath"); mk.operation = "SUBTRACT"; L_(sp.outputs[2], mk.inputs[0]); L_(sp.outputs[1], mk.inputs[1])
    mk2 = N_.new("ShaderNodeMath"); mk2.operation = "MULTIPLY"; mk2.use_clamp = True; mk2.inputs[1].default_value = 6.0; L_(mk.outputs[0], mk2.inputs[0])
    tc = N_.new("ShaderNodeTexCoord"); sz = N_.new("ShaderNodeSeparateXYZ"); L_(tc.outputs["Object"], sz.inputs[0])
    wv_ = N_.new("ShaderNodeValue"); wv_.name = "Wipe"; wv_.outputs[0].default_value = 1.4
    d = N_.new("ShaderNodeMath"); d.operation = "SUBTRACT"; L_(sz.outputs[2], d.inputs[0]); L_(wv_.outputs[0], d.inputs[1])
    f = N_.new("ShaderNodeMath"); f.operation = "MULTIPLY"; f.use_clamp = True; f.inputs[1].default_value = 2.6; L_(d.outputs[0], f.inputs[0])
    ff = N_.new("ShaderNodeMath"); ff.operation = "MULTIPLY"; L_(f.outputs[0], ff.inputs[0]); L_(mk2.outputs[0], ff.inputs[1])
    cured = N_.new("ShaderNodeMix"); cured.data_type = "RGBA"; L_(mk2.outputs[0], cured.inputs["Factor"]); L_(at_.outputs["Color"], cured.inputs[6]); L_(hs.outputs["Color"], cured.inputs[7])   # purple parts -> green
    gm_ = N_.new("ShaderNodeMath"); gm_.operation = "SUBTRACT"; L_(sp.outputs[1], gm_.inputs[0]); L_(sp.outputs[2], gm_.inputs[1])
    gm2 = N_.new("ShaderNodeMath"); gm2.operation = "MULTIPLY"; gm2.use_clamp = True; gm2.inputs[1].default_value = 5.0; L_(gm_.outputs[0], gm2.inputs[0])
    fog_ = N_.new("ShaderNodeMix"); fog_.data_type = "RGBA"; L_(gm2.outputs[0], fog_.inputs["Factor"]); L_(at_.outputs["Color"], fog_.inputs[6]); fog_.inputs[7].default_value = (0.26, 0.07, 0.45, 1)  # green parts -> purple
    mx = N_.new("ShaderNodeMix"); mx.data_type = "RGBA"; L_(f.outputs[0], mx.inputs["Factor"]); L_(fog_.outputs[2], mx.inputs[6]); L_(cured.outputs[2], mx.inputs[7])        # height-only gradient: one clean band
    L_(mx.outputs[2], b.inputs["Base Color"]); L_(mx.outputs[2], b.inputs["Emission Color"])
    ab = N_.new("ShaderNodeMath"); ab.operation = "ABSOLUTE"; L_(d.outputs[0], ab.inputs[0])
    bd = N_.new("ShaderNodeMath"); bd.operation = "MULTIPLY_ADD"; bd.use_clamp = True; bd.inputs[1].default_value = -3.5; bd.inputs[2].default_value = 1.0; L_(ab.outputs[0], bd.inputs[0])
    em = N_.new("ShaderNodeMath"); em.operation = "MULTIPLY_ADD"; em.inputs[1].default_value = 0.9; em.inputs[2].default_value = 0.15; L_(bd.outputs[0], em.inputs[0])
    L_(em.outputs[0], b.inputs["Emission Strength"])
    return wv_.outputs[0]
KING_WIPE = _king_skin()
SK_MOUTH = next(o for o in GIM["SlimeKing"]["body"].children if o.name.startswith("SlimeKing_smile"))
def king_smile(t0, t1):
    at(SK_MOUTH, "scale", t0, (1, 1, 1)); at(SK_MOUTH, "location", t0, tuple(SK_MOUTH.location))
    at(SK_MOUTH, "scale", t1, (1, 1, -1)); at(SK_MOUTH, "location", t1, (SK_MOUTH.location.x, SK_MOUTH.location.y, SK_MOUTH.location.z - 0.1))
def king_wipe(t0, t1):
    """The King turns green from the crown down between shot times t0 and t1 (held purple before, green after, for the whole film)."""
    KING_WIPE.default_value = 1.4; KING_WIPE.keyframe_insert("default_value", frame=ST.fr(t0))
    KING_WIPE.default_value = -1.3; KING_WIPE.keyframe_insert("default_value", frame=ST.fr(t1))
# ---- each shot shows only its own set (the other sets are hidden from render), so no set is ever seen from another
_SETK = {}; _shot0 = shot
def shot(name, secs, setk, *a, **k):
    _SETK[name] = setk; return _shot0(name, secs, setk, *a, **k)
def _hide_other_sets():
    f = 1; prev = None; desc = {k: [SETS[k][0]] + list(SETS[k][0].children_recursive) for k in SETS}; n = 0
    for name, secs in SHOTS:
        cur = _SETK.get(name)
        if cur != prev:
            for k, obs in desc.items():
                for o in obs: o.hide_render = (k != cur); o.keyframe_insert("hide_render", frame=f); n += 1
            prev = cur
        f += secs * 24
    print("set hiding keys", n, flush=True)
def zb(y):
    """Walking height on the bridge at set-local y (planks sag in the middle)."""
    p = min(PL, key=lambda o: abs(o.location.y - y)); return p.location.z + 0.03 if 5 <= y <= 17 else 0.0
def burst(setk, pos, t, col=(1.0, 0.5, 0.15), n=9, reach=1.4, dirn=(0, 1, 0), size=0.07, life=0.9, seed=1):
    R = SETS[setk][0]; r = random.Random(seed)
    for i in range(n):
        o = g3.prim("sphere", (size,) * 3, pos, g3.glow(col, 9), R, segs=8)
        d = Vector(dirn).normalized() * reach + Vector((r.uniform(-0.5, 0.5), r.uniform(-0.5, 0.5), r.uniform(-0.1, 0.6))) * reach * 0.6
        at(o, "location", t, pos); at(o, "location", t + life, tuple(Vector(pos) + d)); appear(o, t, t + life)
def ring(setk, pos, t, col=(0.4, 0.9, 0.3), n=16, reach=3.0, life=1.0, seed=2):
    """A slime shockwave: blobs racing outward along the ground."""
    for i in range(n):
        a_ = i * 2 * pi / n; burst(setk, pos, t, col, 1, reach, (math.cos(a_), math.sin(a_), 0), 0.12, life, seed + i)
def halo(setk, pos, t0, t1, col=(0.5, 1.0, 0.8), r=0.55):
    o = g3.prim("sphere", (r,) * 3, pos, g3.glow(col, 2.5), SETS[setk][0], segs=24); appear(o, t0, t1); return o
def fogpix(setk, centre, t0, t1, n=12, spread=0.8, leave_at=None, seed=4):
    R = SETS[setk][0]; r = random.Random(seed); t1 = min(t1, (ST.f1 - ST.f0 + 1) / 24.0 - 0.02)
    for i in range(n):
        p = (centre[0] + r.uniform(-spread, spread), centre[1] + r.uniform(-spread, spread), centre[2] + r.uniform(-0.2, spread))
        o = g3.prim("cube", (0.06,) * 3, p, g3.glow((0.6, 0.15, 0.9), 6), R); appear(o, t0, t1)
        if leave_at is not None: at(o, "location", leave_at, p); at(o, "location", t1, (p[0] * 3, p[1] + r.uniform(2, 5), p[2] + 3))
SWL = {"dusk": 900, "night": 2600}
def swamp(look="dusk"): lights(SW["lights"], SWL[look])
def swamp_n(): swamp("night")
def bridge(): lights(BR["lights"], 2600)
def K(end, *holds):
    """Camera holds with hard cuts between them: (t0, cam, target, lens[, cam_end, target_end]); each runs to the next one's t0 (the last to end).
    A hold with no end position drifts in very slightly so no frame is dead still."""
    ks = []
    for i, h in enumerate(holds):
        t1 = holds[i + 1][0] if i + 1 < len(holds) else end; p0, q0, ln = h[1], h[2], h[3]
        p1 = h[4] if len(h) > 4 else tuple(Vector(p0) + (Vector(q0) - Vector(p0)) * 0.06); q1 = h[5] if len(h) > 5 else q0
        if i: ks.append(None)
        ks += [(h[0] + (0.03 if i else 0.0), p0, q0, ln), (t1, p1, q1, ln)]
    return cut(ks)
import gk_direct
NAMES = "arena_exit swamp_edge scout stones show_off rescue crates glitch_watch glitch_talk rejoin fog_patch far_side bridge_view king_rises king plead slam wave charge plan dagon_fire crown heal apology crossing collapse landing".split()
LET = set()                                                    # holds where the camera director's re-aim looked better than the hand framing
gk_direct.KEEP |= {(n, i) for n in NAMES for i in range(12)} - LET
HAND = ((0, -6.6, 2.2), (0, 3.0, 1.6), 30)                       # the hand-off 6->7 framing (episode 6 ends on the same)
def shield(setk, pos, t0, t1, col=(0.6, 0.5, 1.0)):
    """William's shield: a thin glowing disc standing across the path (edge-on from the side, so nobody is hidden)."""
    o = g3.prim("sphere", (1.5, 0.06, 1.1), pos, g3.glow(col, 2.5), SETS[setk][0], segs=24); appear(o, t0, t1); return o
CROWN = next(o for o in GIM["SlimeKing"]["body"].children if o.type == "MESH" and o.children and abs(o.location.z - 0.84) < 0.01)
SK_GREEN = (0.4, 0.85, 0.25)
SK_EYES = [o for o in GIM["SlimeKing"]["body"].children if o.type == "MESH" and abs(o.location.x - 0.72) < 0.01]
SK_BROWS = [o for o in GIM["SlimeKing"]["body"].children if o.type == "MESH" and abs(o.location.x - 0.74) < 0.01]
print("slime king eyes", len(SK_EYES), "brows", len(SK_BROWS), flush=True)
def _eye_sock():
    m = SK_EYES[0].data.materials[0]
    if not m.get("own"):
        m = m.copy(); m["own"] = 1
        for e in SK_EYES: e.data.materials[0] = m
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); return [b.inputs[k] for k in ("Base Color", "Emission Color") if k in b.inputs]
def king_mood(t_clean=None, clean=False):
    """Fogged: purple eyes and a scowl. From shot time t_clean (or all shot if clean) the eyes go back to green and the brows relax."""
    PUR, GRN = (0.75, 0.2, 1.0, 1), (0.45, 1.0, 0.4, 1)
    for s_ in _eye_sock():
        s_.default_value = GRN if clean else PUR; s_.keyframe_insert("default_value", frame=ST.f0)
        if t_clean is not None: s_.keyframe_insert("default_value", frame=ST.fr(t_clean)); s_.default_value = GRN; s_.keyframe_insert("default_value", frame=ST.fr(t_clean + 1.5))
    for br in SK_BROWS:
        if "rx0" not in br: br["rx0"] = br.rotation_euler.x
        r0 = br["rx0"]; keyv(br, "rotation_euler", ST.f0, (0.0 if clean else r0, 0, 0))
        if t_clean is not None: keyv(br, "rotation_euler", ST.fr(t_clean), (r0, 0, 0)); keyv(br, "rotation_euler", ST.fr(t_clean + 1.5), (0.0, 0, 0))

ISL = {"JackGim": (1.4, 9.5, So - 0.3), "EmmaGim": (0.5, 8.4, So + 0.5), "WilliamGim": (2.5, 8.8, So - 0.6)}                 # resting places on the mud island
ISLP = {"Finx": (-0.2, 7.2, So), "Dagon": (0.9, 7.2, So), "Axolotl": (3.0, 7.7, So)}
def island(skip=()):
    A = {n: Act(x, y, yw, "sit") for n, (x, y, yw) in ISL.items() if n not in skip}; A.update({n: Act(x, y, yw, "sit") for n, (x, y, yw) in ISLP.items()}); return A

# =================================================================== CHAPTER 13: THE SWAMP MAP
# 1. out of the arena (hand-off 6->7 held)
A = stand({"JackGim": (0, -0.5, N), "WilliamGim": (1.2, -0.5, N), "EmmaGim": (-1.2, -0.5, N)})
A.update({"Finx": Act(-2.3, -0.3, N, "sit"), "Dagon": Act(0.6, 0.7, N, "sit"), "Axolotl": Act(2.3, -0.3, N, "sit")})
# they file up to the door on their own beats (no line-abreast march); Dagon flies above them, never through a head
for n, t0, t1, x, y in (("JackGim", 3.3, 11.6, 6.85, 4.75), ("EmmaGim", 3.9, 12.3, 5.7, 3.7), ("WilliamGim", 4.6, 12.9, 5.35, 5.9)): A[n].go(t0, t1, x, y, "walk")
A["WilliamGim"].face(13.2, W_ + 0.6).look(3.0, 5.6, 0.5, 0.25)          # William reads the sign as he says it, then glances back at the arena
A["Finx"].pose(2.2, "stand").go(2.6, 9.4, 7.15, 3.95, "run").face(9.7, W_ - 0.3).pose(10.1, "sit")
A["Axolotl"].pose(3.2, "stand").go(3.8, 13.2, 6.55, 3.3, "walk"); A["Dagon"].pose(2, "fly").fly(2.3, 3.0, 0.6, 0.9, 1.7).go(3.0, 11.8, 6.35, 5.25, "fly", z=1.2)
A["JackGim"].look(11.9, 13.4, 0.5, 0.15); A["EmmaGim"].look(12.5, 13.6, -0.45, 0.3)                    # last glances back before they go
A["JackGim"].look(0.5, 2.6, 0.35, 0.1); A["EmmaGim"].look(1.1, 2.9, -0.3, 0.0); A["Finx"].pose(1.4, "stand")      # small idle beats inside the held hand-off
DOORLIT = gs.point(SETS["ARENA"][0], (7.25, 4.8, 1.3), 450, (0.75, 0.95, 1.0), 0.6, "ep7_door_rim")
KEYL = gs.area(SETS["ARENA"][0], (1.5, -1.5, 5.0), 5, 220, (1.0, 0.93, 0.82), name="ep7_arena_key"); KEYL.rotation_euler = (Vector((5.5, 4.2, 0.5)) - Vector((1.5, -1.5, 5.0))).to_track_quat("-Z", "Y").to_euler()             # the glowing door rims them as they near it
def a(): lights(AR["lights"], 600); glowk(AR["exit_glow"], 0, 4.0)
scene("arena_exit", 14, "ARENA", "game", A, [(3.0, "WILLIAM", "Clock out door. Very funny, server.")],
      keys=K(14, (0, HAND[0], HAND[1], HAND[2], HAND[0], HAND[1]),
             (2.8, (0.45, -3.35, 1.3), (1.15, 0.45, 0.6), 30, (3.65, -0.75, 1.3), (4.35, 3.05, 0.6)),   # eased 3/4 track behind-right of the group, along their path
             (7.6, (1.6, 2.2, 1.6), (7.3, 4.85, 1.05), 24, (2.4, 2.8, 1.55), (7.3, 4.85, 1.0))), after=a)
# 2. the swamp edge
A = trio(0, 0.3, N, dx=1.1); A.update({"Finx": Act(-2.1, 0.9, N, "sit"), "Axolotl": Act(2.1, 0.8, N, "sit"), "Dagon": Act(0.6, 1.6, N, "sit")})
for n in KG: A[n].look(4, 20, 0, 0.2)
A["WilliamGim"].pose(9, "scared").pose(12, "stand")
scene("swamp_edge", 20, "SWAMP", "dusk", A, [(1.0, "EMMA", "It smells purple."), (3.8, "JACK", "Purple is not a smell."), (6.0, "EMMA", "Then why can I smell it?"),
      (9.6, "WILLIAM", "Something just bubbled. Big bubble. Big."), (14.4, "JACK", "There is a path. Stones. Easy.")],
      keys=K(20, (0, (0.9, -3.6, 3.0), (0, 5, 0.2), 26, (0.7, -3.0, 2.8), (0, 5, 0.2)),
             (3.6, (-2.6, 3.4, 1.0), (-0.5, 0.3, 0.6), 40),
             (5.8, (1.3, 3.5, 0.9), (-1.1, 0.3, 0.6), 50),
             (9.3, (2.1, 3.4, 0.9), (1.1, 0.3, 0.6), 50, (1.9, 3.0, 0.9), (1.1, 0.3, 0.6)),
             (14.2, (-2.4, 5.4, 2.0), (0, 0.7, 0.4), 32)), after=swamp)
# 3. Finx scouts
A = trio(0, 0.3, N, dx=1.1); A["Dagon"] = Act(0.6, 1.6, N, "sit"); A["Axolotl"] = Act(2.1, 0.8, N, "sit")
A["Finx"] = Act(-2.1, 0.9, N)
for k in range(1, 9): A["Finx"].go(0.8 + 0.45 * (k - 1), 0.8 + 0.45 * k, ST_[k][0], ST_[k][1], "run")
for k in range(7, 0, -1): A["Finx"].go(9 + 0.45 * (7 - k), 9 + 0.45 * (8 - k), ST_[k][0], ST_[k][1], "run")
A["Finx"].go(12.2, 13.2, -2.0, 1.0, "run").face(13.6, E - 0.5).pose(14, "happy")
A["EmmaGim"].face(13.4, N + 0.9)
scene("scout", 20, "SWAMP", "dusk", A, [(1.0, "EMMA", "Finx, check the stones for us."), (6.4, "WILLIAM", "She is fast."), (9.6, "JACK", "Show off."),
      (14.4, "EMMA", "All stones safe. Good girl.")],
      keys=K(20, (0, (5.6, 4.8, 2.2), (0, 1.6, 0.4), 30, (5.6, 5.0, 2.2), (0.2, 7.0, 0.3)),
             (4.6, (1.9, 7.4, 0.6), (0.44, 10.2, 0.3), 50),
             (6.2, (2.0, 3.2, 0.9), (1.1, 0.3, 0.6), 50),
             (9.3, (-2.4, 3.8, 0.7), (0.1, 1.0, 0.5), 30),
             (13.9, (-1.7, 4.0, 0.7), (-1.5, 0.7, 0.5), 40)), after=swamp)
# 4. William works out the jumps (William to stone 5, Emma to 4, Jack to 3)
A = trio(0, 0.3, N, dx=1.1); A["Dagon"] = Act(0.6, 1.6, N, "fly", z=0.8); A["Axolotl"] = Act(2.1, 0.8, N); A["Finx"] = Act(-2.0, 1.0, N)
for n, k1, t0 in (("WilliamGim", 5, 7.0), ("EmmaGim", 4, 8.6), ("JackGim", 3, 10.2)):
    for k in range(1, k1 + 1):
        t = t0 + k * 1.2; A[n].go(t, t + 0.55, ST_[k][0], ST_[k][1], "walk").hop(t, 0.35)
A["Finx"].go(5.5, 7.5, ST_[6][0], ST_[6][1], "run").face(7.7, So); A["Axolotl"].go(8, 14, 1.5, 3.2, "walk"); A["Dagon"].go(8, 14, 1.3, 6.4, "fly")
scene("stones", 24, "SWAMP", "dusk", A, [(1.0, "WILLIAM", "Gap one, one point one five. Gap two, the same."), (5.0, "WILLIAM", "Short hops. Land in the middle. Do not run."),
      (14.0, "EMMA", "Nice and slow."), (17.6, "WILLIAM", "This is just a number line with water.")],
      keys=K(24, (0, (1.9, 3.3, 0.9), (1.1, 0.3, 0.6), 45),
             (4.9, (5.3, 1.0, 1.8), (0, 2.6, 0.3), 30),
             (8.6, (4.8, 4.2, 0.8), (0, 3.7, 0.5), 28),
             (13.9, (1.7, 9.0, 1.0), (-0.2, 5.6, 0.6), 40),
             (17.4, (-1.3, 9.5, 0.9), (-0.49, 6.75, 0.6), 45),
             (20.6, (5.6, 3.0, 3.0), (0, 6, 0.3), 28)), after=swamp)
# 5. Jack shows off: a leap off the path, into the bog
P8 = (1.8, 6.3)
A = {"WilliamGim": Act(ST_[5][0], ST_[5][1], N), "EmmaGim": Act(ST_[4][0], ST_[4][1], N), "JackGim": Act(ST_[3][0], ST_[3][1], N - 0.9),
     "Finx": Act(ST_[6][0], ST_[6][1], So, "sit"), "Axolotl": Act(-1.7, 5.0, N, "sit"), "Dagon": Act(-1.3, 6.6, E, "fly", z=0.8)}
A["JackGim"].go(4, 4.6, 1.1, 5.2, "run").hop(4, 0.5).go(5.2, 6, P8[0], P8[1], "run").hop(5.2, 0.7)
A["JackGim"].fly(6.2, 8, P8[0], P8[1], -0.42).pose(6.2, "scared")
A["WilliamGim"].pose(6.4, "scared").face(6.4, E); A["EmmaGim"].face(6.6, E + 0.4)
def a(): swamp(); burst("SWAMP", (P8[0], P8[1], 0.0), 6.2, (0.55, 0.3, 0.65), 10, 0.7, (0, 0, 1), 0.06, 0.8, 7)
scene("show_off", 22, "SWAMP", "dusk", A, [(1.0, "JACK", "Watch this. Double skip."), (3.0, "WILLIAM", "Jack, the numbers say short—"), (6.4, "JACK", "Whoa! Whoa! It is sucking me in!"),
      (10.2, "EMMA", "Stop wriggling! You sink faster!"), (14.4, "JACK", "I am not wriggling, I am swimming!"), (18.0, "WILLIAM", "That is the same thing in a swamp.")],
      keys=K(22, (0, (3.7, 5.2, 0.9), (0.0, 5.3, 0.6), 35),
             (3.9, (4.8, 8.0, 2.0), (0.8, 5.8, 0.3), 30),
             (6.3, (3.5, 7.6, 0.6), (P8[0], P8[1], 0.25), 45),
             (10.2, (3.5, 6.9, 1.1), (-0.2, 5.7, 0.6), 40),
             (14.2, (4.0, 5.9, 0.5), (P8[0], P8[1], 0.25), 50),
             (17.8, (2.0, 8.4, 0.9), (-0.49, 6.75, 0.6), 50)), after=a)
# 6. the rescue
A = {"JackGim": Act(P8[0], P8[1], N - 0.6, "scared", z=-0.42), "EmmaGim": Act(ST_[4][0], ST_[4][1], E + 0.4), "WilliamGim": Act(ST_[5][0], ST_[5][1], E),
     "Dagon": Act(P8[0], P8[1] + 0.7, So, "fly", z=0.9), "Finx": Act(ST_[6][0], ST_[6][1], So, "sit"), "Axolotl": Act(-1.7, 5.0, N)}
A["Dagon"].go(2, 4, P8[0], P8[1] + 0.2, "fly", z=0.35).go(4.5, 8, ST_[3][0] + 0.2, ST_[3][1] + 0.5, "fly", z=0.7)
A["JackGim"].go(4.5, 8, ST_[3][0], ST_[3][1], "walk", z=0.0).pose(8.2, "stand").tilt(8.4, 0.7).tilt((8.4) + 0.6, 0.0)
A["Axolotl"].go(9, 12, ST_[3][0] - 1.0, ST_[3][1] - 0.2, "walk").face(12.2, E)
A["EmmaGim"].face(8.3, So + 0.3); A["WilliamGim"].face(8.6, So + 0.2)
def a(): swamp(); halo("SWAMP", (ST_[3][0] - 0.55, ST_[3][1] - 0.15, 0.25), 13, 16.5, r=0.1)
scene("rescue", 20, "SWAMP", "dusk", A, [(1.0, "EMMA", "Dagon! Grab him! Grab his antenna!"), (6.0, "JACK", "Ow ow ow. Okay. Thank you. Ow."), (10.4, "WILLIAM", "Axolotl, he is all yours."),
      (16.0, "JACK", "I had it under control."), (17.8, "EMMA", "You really did not.")],
      keys=K(20, (0, (2.7, 4.3, 0.9), (-0.2, 5.6, 0.6), 45),
             (2.2, (4.2, 5.0, 0.8), (P8[0], P8[1], 0.7), 40),
             (4.4, (5.8, 5.2, 1.4), (0.9, 5.4, 0.5), 30),
             (8.2, (-1.5, 2.3, 0.8), (ST_[3][0], ST_[3][1], 0.6), 50),
             (11.0, (-2.5, 5.0, 0.9), (-0.49, 6.75, 0.6), 50),
             (13.2, (-0.9, 1.6, 0.7), (-0.2, 4.4, 0.4), 45),
             (15.8, (-2.3, 3.1, 1.0), (0, 5.0, 0.6), 35)), after=a)
# 7. resting on the mud island
A = island()
scene("crates", 18, "SWAMP", "night", A, [(1.0, "WILLIAM", "Halfway. I think. The map is not finished here either."), (5.6, "EMMA", "Do you think Sprocket found his brother?"),
      (10.0, "JACK", "If anybody can find somebody, it is a guy who knows every crate."), (14.4, "EMMA", "That was almost nice, Jack.")],
      keys=K(18, (0, (2.2, 4.4, 1.3), (1.4, 8.6, 0.5), 32),
             (5.3, (2.7, 5.8, 0.9), (0.5, 8.4, 0.6), 50),
             (9.6, (1.5, 6.0, 0.9), (1.4, 9.5, 0.6), 50),
             (14.2, (-0.3, 5.6, 1.3), (0.9, 8.9, 0.6), 40)), after=swamp_n)
# 8. Glitch watches from the fog
A = island(); A["Glitch"] = Act(6, 16, W_ + 0.5).look(2, 18, 0, -0.2)
def a(): swamp_n(); fogpix("SWAMP", (6.3, 16.5, 0.7), 0, 999, 12, 1.1)
scene("glitch_watch", 18, "SWAMP", "night", A, [(5.0, "VIRUS", "There he is. The one who opened the door."), (11.0, "GLITCH", "The button boy.")],
      keys=K(18, (0, (8.8, 19.2, 2.1), (1.4, 8.8, 0.5), 50),
             (5.0, (3.4, 13.2, 0.8), (6, 16, 0.65), 45),
             (10.8, (5.2, 14.8, 1.0), (1.4, 9.4, 0.6), 85),
             (14.2, (4.2, 14.3, 0.7), (6, 16, 0.65), 60)), after=a)
# 9. Glitch speaks to Jack alone
A = island(skip=("JackGim",)); JT = (2.6, 11.6)
A["JackGim"] = Act(1.4, 9.5, So - 0.3, "sit").pose(1, "stand").go(2, 6, JT[0], JT[1], "walk").face(6.2, N - 0.56).pose(9, "scared").pose(16, "stand")
A["Glitch"] = Act(4.6, 14.6, W_ + 0.5).go(4, 7, 3.6, 13.2, "sneak").face(7.2, W_ + 1.0)
def a(): swamp_n(); fogpix("SWAMP", (4.5, 14.3, 0.8), 0, 999, 12, 0.9)
scene("glitch_talk", 22, "SWAMP", "night", A, [(1.0, "JACK", "Hello? Sprocket?"), (7.6, "GLITCH", "You pressed it. Twice."), (10.4, "JACK", "How do you know that?"),
      (13.0, "VIRUS", "I was on the other side of the door, waiting. Thank you."), (17.6, "JACK", "No. I did not mean... It was a dare!")],
      keys=K(22, (0, (0.5, 12.5, 1.0), (1.4, 9.5, 0.6), 35, (1.6, 13.2, 1.0), (2.5, 11.4, 0.6)),
             (7.3, (1.6, 10.5, 1.2), (3.6, 13.2, 0.65), 40),
             (10.2, (3.0, 13.7, 0.8), (JT[0], JT[1], 0.45), 32),
             (12.8, (1.8, 12.7, 0.8), (3.6, 13.2, 0.65), 50),
             (17.4, (4.7, 12.2, 0.8), (JT[0], JT[1], 0.6), 50)), after=a)
# 10. Jack rejoins
A = island(skip=("JackGim", "EmmaGim")); A["WilliamGim"] = Act(2.5, 8.8, W_, "sit")
A["EmmaGim"] = Act(0.5, 8.4, E + 0.9)
A["JackGim"] = Act(JT[0], JT[1], So).go(0.5, 4, 1.3, 9.7, "walk").face(4.2, So - 0.5)
scene("rejoin", 18, "SWAMP", "night", A, [(1.0, "EMMA", "Where did you go?"), (3.0, "JACK", "Nowhere. Bathroom. Swamp bathroom."), (7.0, "EMMA", "You look like you saw a ghost."),
      (10.4, "JACK", "Just a fogged gim. Far away. It is fine."), (14.2, "WILLIAM", "Then we should go. Before it is not far away.")],
      keys=K(18, (0, (2.5, 11.6, 1.5), (0.9, 8.7, 0.5), 35, (2.2, 11.0, 1.4), (0.9, 8.7, 0.5)),
             (2.8, (1.6, 6.2, 0.9), (1.3, 9.7, 0.6), 50),
             (6.8, (2.9, 10.5, 1.3), (0.5, 8.4, 0.6), 45),
             (10.2, (2.2, 6.6, 0.8), (1.3, 9.7, 0.6), 60),
             (15.0, (0.2, 7.4, 0.9), (2.5, 8.8, 0.6), 40)), after=swamp_n)
# 11. the fog patch: single file behind Finx
A = {"JackGim": Act(-0.6, 12.5, N).go(4, 18, -0.5, 15.7, "sneak"), "WilliamGim": Act(-0.6, 13.8, N).go(4, 18, 0.0, 17.0, "sneak"), "EmmaGim": Act(-0.7, 15.1, N).go(4, 18, 0.5, 18.3, "sneak"),
     "Finx": Act(-0.5, 16.4, N).go(3.6, 17.6, 0.7, 19.6, "walk"), "Dagon": Act(-0.6, 13.8, N, "fly", z=0.9).go(4, 18, 0.0, 17.0, "fly"), "Axolotl": Act(-1.6, 12.8, N).go(4.2, 18, -1.5, 16.0, "walk")}
def a(): swamp_n(); fogpix("SWAMP", (0, 17.5, 0.4), 0, 999, 40, 2.4, seed=9)
scene("fog_patch", 22, "SWAMP", "night", A, [(1.0, "WILLIAM", "Fog across the path. No way round."), (5.0, "EMMA", "Finx knows the way. Follow her tail."), (10.0, "JACK", "Do not breathe it. Do not touch it."),
      (15.6, "WILLIAM", "I can feel it trying to make me bored.")],
      keys=K(22, (0, (1.6, 18.8, 1.0), (-0.5, 14.4, 0.6), 35),
             (4.6, (3.7, 18.6, 0.9), (0.0, 16.4, 0.5), 35, (3.7, 18.9, 0.9), (0.3, 17.4, 0.5)),
             (9.6, (-3.3, 15.9, 0.9), (-0.6, 13.9, 0.6), 45, (-3.3, 15.9, 0.9), (-0.5, 15.0, 0.6)),
             (15.2, (-1.6, 19.3, 0.9), (0.0, 16.8, 0.6), 45),
             (18.4, (-2.6, 11.4, 3.2), (0.2, 17.5, 0.4), 30)), after=a)
# 12. the far side
A = stand({"JackGim": (1.4, 22.8, So), "EmmaGim": (0.2, 22.4, So + 0.4), "WilliamGim": (2.6, 22.9, So - 0.3)})
A.update({"Finx": Act(-0.9, 21.9, So, "sit"), "Axolotl": Act(2.3, 21.5, So, "sit"), "Dagon": Act(1.2, 21.4, So, "sit")})
for n in KG: A[n].pose(8.4, "scared").look(8.2, 12, 0, 0.5).pose(12, "stand")
def a(): swamp_n(); fogpix("SWAMP", (0, 17.5, 0.4), 0, 999, 40, 2.4, seed=9)
scene("far_side", 20, "SWAMP", "night", A, [(1.0, "EMMA", "We made it. Everybody here? Everybody coloured?"), (5.0, "WILLIAM", "Still blue. Still me."), (8.2, "JACK", "What was that noise?"),
      (11.6, "WILLIAM", "Something very big. Very wet. And very... royal?")],
      keys=K(20, (0, (0.9, 19.0, 1.1), (1.3, 22.6, 0.6), 35),
             (4.8, (3.0, 20.2, 0.9), (2.6, 22.9, 0.6), 50),
             (8.0, (0.9, 19.7, 0.8), (1.4, 22.8, 0.6), 45),
             (11.4, (1.6, 20.0, 0.9), (2.6, 22.9, 0.6), 55),
             (15.6, (3.3, 18.4, 2.6), (1.4, 22.6, 0.4), 28)), after=a)
# 13. the bridge
A = trio(0, 1.6, N, dx=1.1); A.update({"Finx": Act(-2.2, 1.6, N).go(0.6, 4.6, -2.2, 3.2, "walk"), "Axolotl": Act(2.2, 1.4, N).go(0.8, 5, 2.2, 3.0, "walk"), "Dagon": Act(0, 0.2, N, "fly", z=0.8).go(0.5, 5, 0, 2.2, "fly")})
for n in KG: A[n].go(1, 5, A[n].path[0][1].x, 3.4, "walk").look(6, 18, 0, 0.1)
scene("bridge_view", 18, "BRIDGE", "night", A, [(2.0, "JACK", "A bridge. Over... nothing. Fog all the way down."), (8.0, "WILLIAM", "The core is past this. Q said so."), (12.4, "EMMA", "Then we cross. Carefully.")],
      keys=K(18, (0, (0.3, -2.8, 2.6), (0, 9, 0), 26, (0.3, -1.8, 2.5), (0, 9, 0)),
             (4.4, (0.6, 7.0, 0.7), (0, 3.4, 0.6), 40),
             (7.7, (1.9, 4.9, 0.85), (1.1, 3.4, 0.6), 32),
             (11.9, (-1.9, 4.9, 0.85), (-1.1, 3.4, 0.6), 32),
             (15.0, (7.4, 1.4, 1.9), (0, 5.0, 0.3), 28)), after=bridge)
# 14. the Slime King rises
A = trio(0, 3.4, N, dx=1.1); A.update({"Finx": Act(-2.2, 3.2, N), "Dagon": Act(0, 2.2, N, "fly", z=0.8), "Axolotl": Act(2.2, 3.0, N)})
A["SlimeKing"] = Act(0, 15.0, So, z=zb(15.0)).hop(8.4, 0.45, 0.6).pose(9.5, "cheer").pose(12.2, "stand")
def _rise():
    """Slime comes up between the planks out of the fog: a wide puddle that swells, stretches tall, overshoots, squashes and settles."""
    r_ = GIM["SlimeKing"]["root"]
    for t_, sc in ((0.0, (0.01, 0.01, 0.01)), (0.55, (0.01, 0.01, 0.01)), (0.6, (1.35, 1.35, 0.05)), (1.9, (1.25, 1.25, 0.28)), (3.1, (1.0, 1.0, 0.82)),
                   (3.9, (0.86, 0.86, 1.22)), (4.5, (1.1, 1.1, 0.86)), (5.0, (0.97, 0.97, 1.04)), (5.5, (1.0, 1.0, 1.0))): at(r_, "scale", t_, sc)
    m = bpy.data.materials.new("ep7_plume"); m.use_nodes = True; nt = m.node_tree
    for n_ in list(nt.nodes):
        if n_.type == "BSDF_PRINCIPLED": nt.nodes.remove(n_)
    v = nt.nodes.new("ShaderNodeVolumePrincipled"); v.inputs["Color"].default_value = (0.6, 0.45, 0.85, 1); v.inputs["Emission Color"].default_value = (0.5, 0.25, 0.8, 1); v.inputs["Emission Strength"].default_value = 0.25
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 2.2; nz.inputs["Detail"].default_value = 6; nz.inputs["Distortion"].default_value = 0.6
    mp = nt.nodes.new("ShaderNodeMapRange"); mp.inputs[1].default_value = 0.42; mp.inputs[2].default_value = 0.68; nt.links.new(nz.outputs[0], mp.inputs[0])
    tc = nt.nodes.new("ShaderNodeTexCoord"); sz = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Generated"], sz.inputs[0])
    up = nt.nodes.new("ShaderNodeMath"); up.operation = "SUBTRACT"; up.inputs[0].default_value = 1.0; nt.links.new(sz.outputs[2], up.inputs[1])
    dn = nt.nodes.new("ShaderNodeMath"); dn.operation = "MULTIPLY"; nt.links.new(mp.outputs[0], dn.inputs[0]); nt.links.new(up.outputs[0], dn.inputs[1])
    ln = nt.nodes.new("ShaderNodeVectorMath"); ln.operation = "LENGTH"; nt.links.new(tc.outputs["Object"], ln.inputs[0])            # soft edge: density falls to 0 at the rim
    rf = nt.nodes.new("ShaderNodeMapRange"); rf.inputs[1].default_value = 0.35; rf.inputs[2].default_value = 1.0; rf.inputs[3].default_value = 1.0; rf.inputs[4].default_value = 0.0; nt.links.new(ln.outputs["Value"], rf.inputs[0])
    rr = nt.nodes.new("ShaderNodeMath"); rr.operation = "MULTIPLY"; nt.links.new(dn.outputs[0], rr.inputs[0]); nt.links.new(rf.outputs[0], rr.inputs[1])
    k_ = nt.nodes.new("ShaderNodeMath"); k_.operation = "MULTIPLY"; nt.links.new(rr.outputs[0], k_.inputs[0]); nt.links.new(k_.outputs[0], v.inputs["Density"])
    out = next(n_ for n_ in nt.nodes if n_.type == "OUTPUT_MATERIAL"); nt.links.new(v.outputs[0], out.inputs["Volume"])
    tr_ = nt.nodes.new("ShaderNodeBsdfTransparent"); nt.links.new(tr_.outputs[0], out.inputs["Surface"])      # no surface: fog only
    o = g3.prim("sphere", (1.9, 1.6, 1.6), (0, 15.0, -0.6), m, SETS["BRIDGE"][0], segs=24); o.data.materials[0] = m; o.visible_shadow = False
    for t_, d_, zz in ((0.0, 0.0, -1.6), (0.3, 1.0, -1.2), (3.2, 1.2, -0.3), (5.2, 0.45, 0.1), (7.0, 0.0, 0.3), (13.9, 0.0, 0.3)):
        k_.inputs[1].default_value = d_; k_.inputs[1].keyframe_insert("default_value", frame=ST.fr(t_)); at(o, "location", t_, (0, 15.0, zz))
    appear(o, 0.0, 0.0); o.hide_render = True                  # plume reads as glass in renders: off until the volume bug is solved   # slow surfacing, surge, overshoot, settle
for n, t, back in (("JackGim", 3.7, 0.35), ("WilliamGim", 4.05, 0.25), ("EmmaGim", 4.45, 0.4)):            # each flinches on their own beat and gives ground
    x0 = A[n].path[0][1].x; A[n].pose(t, "scared").fly(t, t + 0.5, x0 + (0.1 if x0 > 0 else -0.1), 3.4 - back, 0)
A["Finx"].pose(3.3, "scared").fly(3.3, 3.7, -2.35, 2.8, 0); A["Axolotl"].pose(4.8, "scared"); A["Dagon"].fly(4.0, 4.5, 0, 1.9, 1.15)
def a(): bridge(); fogpix("BRIDGE", (0, 15, 0.6), 0, 999, 18, 1.2, leave_at=1.0); king_mood(); _rise()
scene("king_rises", 14, "BRIDGE", "night", A, [(9.6, "SLIME", "WHO CROSSES THE KING'S BRIDGE?")],
      keys=K(14, (0, (2.4, 1.0, 1.3), (0, 15, -0.1), 35, (2.2, 1.35, 1.25), (0, 15, 0.1)),
             (5.0, (-0.4, 11.4, -0.1), (0, 15, 0.8), 28),
             (9.3, (0.15, 11.6, 0.75), (0, 15, 0.9), 30, (0.15, 11.2, 0.72), (0, 15, 0.9))), after=a)

# =================================================================== CHAPTER 14: THE KING'S BRIDGE
def king_base(t_clean=None):
    bridge(); king_mood(t_clean)
    if t_clean is None: fogpix("BRIDGE", (0, 15, 2.0), 0, 999, 18, 1.2)
    else: fogpix("BRIDGE", (0, 15, 2.0), 0, t_clean + 3, 18, 1.2, leave_at=t_clean)
def face_off(king_y=15.0):
    A = trio(0, 3.6, N, dx=1.2); A.update({"Finx": Act(-2.5, 3.2, N), "Dagon": Act(1.7, 2.2, N, "fly", z=0.8), "Axolotl": Act(2.4, 3.2, N)})
    A["SlimeKing"] = Act(0, king_y, So, z=zb(king_y)); return A
KC1 = ((0.7, 4.4, 0.8), (0, 6.4, 1.05), 24); KC2 = ((-0.7, 4.4, 0.8), (0, 6.4, 1.05), 24)      # the King at the bridge head, from either side
OTS = ((0.6, 1.9, 1.5), (0, 6.4, 1.0), 38)                                                   # over the kids to the King
# 15. the King
A = face_off(); A["SlimeKing"].pose(3, "cheer").pose(8, "stand")
scene("king", 22, "BRIDGE", "night", A, [(0.6, "SLIME", "I am the Slime King! This bridge is mine! This swamp is mine!"), (6.6, "SLIME", "And the quiet. The quiet is mine too."),
      (11.0, "WILLIAM", "His eyes are purple. Like Q's were."), (14.6, "EMMA", "He is fogged. He is not bad, he is fogged."), (18.6, "JACK", "Can a fogged king step aside?")],
      keys=K(22, (0, (1.9, 12.0, 0.6), (0, 15, 0.9), 35),
             (6.8, (11, 7, 2.5), (0, 9.5, 0), 28, (10.4, 7.4, 2.4), (0, 9.5, 0)),
             (10.6, (2.4, 5.9, 1.0), (1.2, 3.6, 0.6), 50),
             (14.3, (-2.4, 5.9, 1.0), (-1.2, 3.6, 0.6), 50),
             (18.4, (0.5, 6.6, 0.6), (0, 3.6, 0.6), 40)), after=king_base)
# 16. Emma pleads
A = face_off(13.0); A["EmmaGim"].go(1, 4, -0.5, 4.8, "walk")
A["SlimeKing"].go(12, 14, 0, 11.0, "walk", z=zb(11.0))
scene("plead", 20, "BRIDGE", "night", A, [(1.0, "EMMA", "Your Majesty! We just need to get to the core!"), (6.0, "SLIME", "The core wants quiet. You are loud."),
      (10.4, "EMMA", "We will be really quiet! Super quiet!"), (14.6, "SLIME", "Not quiet enough.")],
      keys=K(20, (0, (-0.2, 8.0, 0.9), (-0.5, 4.6, 0.6), 35),
             (5.6, (1.7, 9.6, 0.4), (0, 13, 0.7), 35),
             (10.0, (0.9, 6.9, 0.7), (-0.5, 4.8, 0.6), 50),
             (14.2, (-0.3, 7.6, -0.1), (0, 11, 0.7), 28)), after=king_base)
# 17. round one: the slam
A = face_off(11.0); A["SlimeKing"].go(0.5, 3, 0, 6.4, "walk", z=zb(6.4)).hop(4, 1.0)
for i, n in enumerate(KG): A[n].hop(5.1 + 0.08 * i, 0.9).pose(7, "scared").pose(10, "stand")
A["EmmaGim"].go(1, 3, -1.3, 2.5, "run"); A["Finx"].hop(5.1, 0.6); A["Axolotl"].hop(5.2, 0.5)
def a(): king_base(); ring("BRIDGE", (0, 6.4, 0.15), 5.0, reach=4.0)
scene("slam", 22, "BRIDGE", "night", A, [(1.0, "WILLIAM", "He is coming! Boots! Jump on my count!"), (4.0, "WILLIAM", "Now!"), (8.0, "JACK", "Speed boots! Best purchase ever!"),
      (12.0, "SLIME", "Hop, hop, little frogs. Hop away.")],
      keys=K(22, (0, (5.0, 2.4, 1.4), (0, 6.5, 0.7), 26),
             (3.8, (4.3, 0.6, 2.6), (0, 5.0, 0.5), 26),
             (7.0, (2.0, 5.3, 0.9), (0.2, 3.6, 0.6), 45),
             (12.0,) + OTS,
             (16.6, (-2.7, 7.9, 1.3), (0, 3.8, 0.5), 32)), after=a)
# 18. the slime wave
A = face_off(6.4); A["SlimeKing"].pose(2, "cheer").pose(5, "stand")
A["WilliamGim"].go(2, 3.5, 0, 4.2, "run").face(3.6, N).face(12.0, So).face(15.8, N); A["JackGim"].go(2, 3.5, -0.9, 3.2, "run").face(3.6, N); A["EmmaGim"].go(2, 3.5, 0.9, 3.2, "run").face(3.6, N)
def a():
    king_base(); shield("BRIDGE", (0, 5.0, 0.8), 4.0, 12)
    for k in range(6): burst("BRIDGE", (0, 6.0, 0.6), 4.5 + 0.12 * k, SK_GREEN, 6, 1.0, (0, -1, 0.1), 0.14, 0.7, 30 + k)
scene("wave", 22, "BRIDGE", "night", A, [(1.0, "SLIME", "Slime wave!"), (3.0, "WILLIAM", "Shield! Everybody behind me!"), (8.4, "EMMA", "It is holding!"),
      (12.4, "WILLIAM", "Two hundred energy well spent."), (16.4, "SLIME", "Clever little shield. Clever little gims.")],
      keys=K(22, (0, (-0.5, 2.0, 1.5), (0, 6.4, 1.0), 45),
             (2.8, (-4.8, 4.7, 1.1), (0, 4.7, 0.7), 30),
             (8.2, (1.8, 4.9, 0.9), (0.9, 3.2, 0.6), 35),
             (12.2, (0, 2.0, 1.3), (0, 4.2, 0.5), 35),
             (16.2,) + OTS), after=a)
# 19. Jack charges
A = face_off(6.4); A["JackGim"].go(1, 2.4, 0, 4.6, "run").tilt(2.6, 0.7).tilt((2.6) + 0.6, 0.0).go(2.6, 3.6, 0.2, 2.6, "run", z=0).pose(4, "stand").face(4.2, W_ - 0.5)
A["SlimeKing"].hop(2.2, 0.3); A["EmmaGim"].go(3.2, 4.2, -0.9, 2.9, "run").face(4.3, E + 0.5); A["WilliamGim"].face(15.5, So)
A["Finx"] = Act(-2.6, 2.0, N)
scene("charge", 22, "BRIDGE", "night", A, [(0.6, "JACK", "Enough! Hyaaa!"), (4.4, "EMMA", "Jack! What was that?"), (6.6, "JACK", "I thought if I just—"),
      (8.6, "EMMA", "You never think! You just press things!"), (12.6, "JACK", "What is that supposed to mean?"), (16.0, "WILLIAM", "Guys. Giant slime. Focus.")],
      keys=K(22, (0, (-4.6, 5.0, 1.0), (0, 4.6, 0.7), 30),
             (3.8, (0.9, 4.6, 0.9), (-0.9, 2.9, 0.6), 45),
             (6.7, (-0.3, 4.8, 1.0), (-0.35, 2.75, 0.6), 35),
             (8.7, (0.2, 4.6, 0.9), (-0.9, 2.9, 0.6), 45),
             (12.5, (-1.0, 4.6, 0.9), (0.2, 2.6, 0.6), 55),
             (15.8, (1.2, 0.9, 0.9), (1.2, 3.6, 0.6), 45),
             (19.2, (0.7, 0.5, 1.8), (0, 6.4, 0.9), 30)), after=king_base)
# 20. William's plan
A = stand({"JackGim": (-1.0, 2.4, E - 0.5), "WilliamGim": (0, 3.3, So), "EmmaGim": (1.0, 2.4, W_ + 0.5)}); A.update({"Finx": Act(-1.9, 1.3, N + 0.4, "sit"), "Dagon": Act(0, 1.5, N, "sit"), "Axolotl": Act(1.9, 1.3, N - 0.4, "sit")})
A["SlimeKing"] = Act(0, 6.4, So, z=zb(6.4))
scene("plan", 20, "BRIDGE", "night", A, [(0.6, "WILLIAM", "Look at his crown. There is a crack. Purple."), (4.6, "WILLIAM", "The fog got in there. Like a splinter."), (8.4, "EMMA", "So we fix the crack."),
      (11.2, "JACK", "Dagon dries him out, Finx gets the crown, Axolotl heals it."), (15.6, "EMMA", "That is... actually a good plan."), (17.8, "JACK", "I have them sometimes.")],
      keys=K(20, (0, (0.4, -1.4, 1.3), (0, 3.6, 0.8), 35),
             (4.2, (2.2, 4.4, 1.6), (0, 6.4, 1.6), 60),
             (8.2, (-0.4, 0.1, 0.9), (1.0, 2.4, 0.6), 50),
             (9.8, (0.4, 0.1, 0.9), (-1.0, 2.4, 0.6), 50),
             (13.4, (-0.5, 0.3, 0.9), (1.0, 2.4, 0.6), 55),
             (17.2, (-0.6, 0.2, 0.9), (-1.0, 2.4, 0.6), 55)), after=king_base)
# 21. Dagon's fire
A = face_off(6.4); A["Dagon"].go(1, 3, 0, 4.9, "fly", z=1.0)
A["SlimeKing"].pose(4, "scared")
def a():
    king_base()
    for k in range(5): burst("BRIDGE", (0, 5.1, 1.5), 3.5 + 0.6 * k, seed=40 + k, dirn=(0, 1, -0.2), n=10, reach=1.4)
    burst("BRIDGE", (0, 6.4, 1.4), 7.0, (0.9, 0.9, 0.95), 18, 1.6, (0, 0, 1), 0.12, 2.0, 60)
    sk = GIM["SlimeKing"]["root"]; at(sk, "scale", 0, (1, 1, 1)); at(sk, "scale", 6, (1, 1, 1)); at(sk, "scale", 10, (0.75, 0.75, 0.75))
scene("dagon_fire", 20, "BRIDGE", "night", A, [(1.0, "JACK", "Dagon! Big fire! The biggest!"), (8.0, "SLIME", "Hot! Too hot! I am drying out!"), (12.4, "WILLIAM", "He is shrinking! Steam! It is working!")],
      keys=K(20, (0, (2.2, 4.9, 0.8), (0, 3.6, 0.6), 40),
             (3.4, (4.8, 5.4, 1.3), (0, 5.8, 1.2), 32),
             (7.8,) + KC2,
             (12.2, (1.7, 4.9, 0.8), (1.2, 3.6, 0.5), 35),
             (16.2, (4.6, 0.5, 2.6), (0, 5.2, 0.6), 28)), after=a)
# 22. Finx takes the crown
A = face_off(6.4); A["Finx"].go(1, 2.4, -1.5, 5.4, "run").hop(2.4, 0.9).go(3.6, 5, -2.4, 3.3, "run").face(5.2, E).pose(5.4, "happy")
A["SlimeKing"].pose(3, "scared").pose(8, "stand"); A["EmmaGim"].face(8.6, W_ - 0.4)
def a():
    king_base(); sk = GIM["SlimeKing"]["root"]; at(sk, "scale", 0, (0.75, 0.75, 0.75)); at(sk, "scale", 20, (0.75, 0.75, 0.75))
    c = CROWN; p0 = tuple(c.location); at(c, "location", 0, p0); at(c, "location", 2.6, p0); at(c, "location", 3.2, (0.4, 0.9, 1.4)); at(c, "location", 3.8, (0.6, 3.0, -0.6))
    at(c, "rotation_euler", 2.6, (0, 0, 0)); at(c, "rotation_euler", 3.8, (1.2, 0.3, 0))
scene("crown", 22, "BRIDGE", "night", A, [(1.0, "EMMA", "Finx! The crown! Go!"), (4.4, "SLIME", "My crown! Give it back, you little thief!"), (9.0, "EMMA", "Good girl! Good, good girl!"),
      (13.0, "WILLIAM", "Look. The crack. The fog is leaking out of it.")],
      keys=K(22, (0, (-2.6, 5.4, 0.9), (-1.2, 3.6, 0.6), 50),
             (2.0, (-4.6, 4.2, 0.9), (-0.8, 5.6, 1.0), 30),
             (4.5,) + KC1,
             (8.8, (-3.6, 5.2, 0.7), (-1.8, 3.4, 0.5), 45),
             (12.6, (1.75, 4.9, 0.8), (1.2, 3.6, 0.5), 35),
             (16.6, (-4.6, 0.8, 2.4), (0, 5.2, 0.6), 28)), after=a)
# 23. Axolotl heals the crack
A = face_off(6.4); A["Finx"] = Act(-2.4, 3.3, E, "sit"); A["Axolotl"].go(1, 2.6, 2.5, 4.55, "walk").go(2.6, 5, 0.55, 4.95, "walk").face(5.2, N + 0.3).pose(6, "happy")    # round William's far side
A["JackGim"].pose(15.7, "cheer").hop(15.9, 0.3).look(17.4, 18.6, -0.6, 0.05); A["EmmaGim"].pose(16.3, "happy").hop(16.5, 0.2).look(16.9, 18.2, 0.5, 0.0).hop(18.9, 0.12)
A["WilliamGim"].face(16.0, N + 0.3).pose(16.9, "happy").look(17.8, 19.4, 0.35, 0.2); A["Axolotl"].pose(16.2, "cheer").hop(16.6, 0.12)
A["SlimeKing"].pose(0, "scared").pose(12, "stand")
def a():
    king_base(9.0); sk = GIM["SlimeKing"]["root"]; at(sk, "scale", 0, (0.75, 0.75, 0.75)); at(sk, "scale", 14, (0.75, 0.75, 0.75)); at(sk, "scale", 18, (1, 1, 1))
    at(CROWN, "location", 0, (0.6, 3.0, -0.6)); at(CROWN, "rotation_euler", 0, (1.2, 0.3, 0)); halo("BRIDGE", (0.35, 5.3, 0.35), 6, 14.2, (0.5, 1.0, 0.8), 0.12)
    king_wipe(9.0, 14.2); king_smile(14.6, 15.4)               # relief: the frown turns to a smile as the green reaches his chin                                       # purple -> green from the crown down, in one unbroken push-in
scene("heal", 20, "BRIDGE", "night", A, [(1.0, "WILLIAM", "Go on, little doctor."), (7.6, "EMMA", "It is working. His eyes!"), (12.0, "SLIME", "Oh. Oh my. Oh, my head."),
      (15.6, "JACK", "He is green again!")],
      keys=K(20, (0, (3.7, 4.6, 0.5), (2.2, 3.3, 0.3), 40, (3.7, 4.6, 0.5), (1.0, 4.9, 0.3)),
             (5.6, (2.6, 3.4, 0.6), (0.5, 5.8, 0.7), 40),
             (7.4, (-2.6, 5.4, 0.9), (-1.2, 3.6, 0.6), 50),
             (8.9, (0.95, 2.6, 1.6), (0.15, 6.0, 0.8), 28, (0.9, 3.35, 1.05), (0.2, 5.9, 0.5)),   # over the kids' heads (between Jack and William) into the King: one unbroken take
             (16.0, (-2.9, 5.6, 1.0), (0, 3.6, 0.6), 35)), after=a)
# 24. the apology
A = face_off(6.4); A["SlimeKing"].hop(16.6, 0.2); A["Finx"] = Act(-1.7, 4.8, N).go(14, 16, -1.4, 5.4, "walk"); A["Axolotl"] = Act(1.0, 4.9, N + 0.5, "sit")
def a():
    bridge(); king_mood(clean=True); at(CROWN, "location", 0, (0.6, 3.0, -0.6)); at(CROWN, "location", 15.4, (0.6, 3.0, -0.6)); at(CROWN, "location", 16.4, (0, 0, 0.84))
    at(CROWN, "rotation_euler", 0, (1.2, 0.3, 0)); at(CROWN, "rotation_euler", 15.4, (1.2, 0.3, 0)); at(CROWN, "rotation_euler", 16.4, (0, 0, 0))
scene("apology", 26, "BRIDGE", "night", A, [(1.0, "SLIME", "Children. Pets. I am mortified. Truly. Royally."), (6.0, "SLIME", "A voice told me the swamp would be so peaceful if it were silent."),
      (11.0, "SLIME", "Silent! A swamp! Swamps are supposed to burble!"), (15.6, "EMMA", "Finx, give it back."), (18.6, "SLIME", "Thank you. Cross my bridge with my blessing."),
      (22.6, "SLIME", "And hurry. The bridge is old, and so am I.")],
      keys=K(26, (0,) + OTS,
             (5.0, (2.4, 4.9, 0.9), (0, 3.6, 0.6), 35),
             (9.0,) + KC2,
             (13.0, (-4.4, 5.6, 0.8), (-0.6, 5.9, 0.7), 35),
             (17.0, (-2.5, 5.3, 0.9), (-1.2, 3.6, 0.6), 50),
             (18.7,) + KC1,
             (22.7, (-0.7, 0.6, 1.8), (0, 7, 0.8), 30)), after=a)
# 25. crossing, single file
Y1 = 18.6; ENDS = {"JackGim": (0, Y1), "WilliamGim": (1.25, Y1), "EmmaGim": (-1.25, Y1)}
A = trio(0, 3.6, N, dx=1.2); A["SlimeKing"] = Act(0, 6.4, So, z=zb(6.4)).go(0.5, 3.4, 3.6, 3.9, "walk", z=0).face(3.6, W_).pose(15, "cheer")
for i, n in enumerate(KG):
    t0 = 3.6 + 1.6 * i
    A[n].go(t0, t0 + 2.4, 0, 7, "walk", z=zb(7)).go(t0 + 2.4, t0 + 4.8, 0, 11, "walk", z=zb(11)).go(t0 + 4.8, t0 + 7.2, 0, 15, "walk", z=zb(15)).go(t0 + 7.2, t0 + 9.4, ENDS[n][0], ENDS[n][1], "walk", z=0)
A["Finx"] = Act(-2.5, 3.2, N).go(1.6, 3.4, 0, 5.4, "run", z=0).go(3.4, 5.2, 0, 11, "run", z=zb(11)).go(5.2, 7.4, -0.6, Y1 + 1.0, "run", z=0)
A["Axolotl"] = Act(2.4, 3.2, N).go(8.4, 10.4, 0, 7, "walk", z=zb(7)).go(10.4, 13, 0, 11, "walk", z=zb(11)).go(13, 15.6, 0, 15, "walk", z=zb(15)).go(15.6, 18, 0.7, Y1 + 1.1, "walk", z=0)
A["Dagon"] = Act(1.7, 2.2, N, "fly", z=0.8).go(3, 14, 0, Y1 + 1.6, "fly", z=0.9)
scene("crossing", 20, "BRIDGE", "night", A, [(1.0, "SLIME", "Go, go! Mind the third plank. And the ninth. And most of them."), (8.6, "WILLIAM", "Do not look down."),
      (10.6, "JACK", "I looked down."), (15.4, "SLIME", "Farewell, loud ones! Stay loud!")],
      keys=K(20, (0, (-1.4, 5.7, 1.0), (1.6, 3.9, 0.8), 30),
             (6.4, (0.5, 14.6, 1.1), (0, 9.5, 0.2), 40),
             (10.4, (5.0, 10.0, 3.4), (0, 11.5, 0.2), 30),
             (15.2, (0.6, 5.6, 1.0), (3.6, 3.9, 1.0), 28)), after=lambda: (bridge(), king_mood(clean=True)))
# 26. the collapse: the bridge goes behind them, then the floor tiles under the kids and pets unload into the fog (hand-off 7->8)
TC = {}                                                         # tile -> drop time
def _tile_at(x, y): return min(TILES, key=lambda o: (o.location.x - x) ** 2 + (o.location.y - y) ** 2)
BACKTO = {"JackGim": (0.1, 19.9, 12.05), "WilliamGim": (1.15, 19.6, 11.85), "EmmaGim": (-1.2, 19.75, 11.95), "Finx": (-0.5, 20.45, 12.2), "Axolotl": (0.75, 20.5, 12.3)}
A = {n: Act(x, y, So) for n, (x, y) in ENDS.items()}; A.update({"Finx": Act(-0.6, Y1 + 1.0, So, "sit"), "Axolotl": Act(0.7, Y1 + 1.1, So, "sit"), "Dagon": Act(0, Y1 + 1.6, So, "fly", z=0.9)})
A["EmmaGim"].pose(0.9, "cheer").pose(2.9, "stand"); A["JackGim"].pose(1.3, "happy").pose(3.2, "stand"); A["WilliamGim"].pose(1.1, "happy").pose(3.0, "stand")
for n, d in zip(KG, (0.25, 0.0, 0.4)): A[n].pose(3.4 + d, "scared")
for n, d in (("Finx", 3.3), ("Axolotl", 3.9)): A[n].pose(d, "stand").pose(d + 0.6, "scared")
STEP = {"JackGim": 7.75, "WilliamGim": 8.6, "EmmaGim": 8.05, "Finx": 7.95, "Axolotl": 9.1}
DUR = {"JackGim": 0.9, "WilliamGim": 1.9, "EmmaGim": 1.35, "Finx": 0.6, "Axolotl": 2.1}
for n, (x, y, tdrop) in BACKTO.items():                         # backing away from the edge, each on their own beat
    t0 = STEP[n]; A[n].go(t0, t0 + DUR[n], x, y, "run" if DUR[n] < 1.0 else "walk").face(t0 + 1.6, So + (0.25 if x > 0 else -0.25))
    A[n].hop(tdrop - 0.6, -0.05, 0.3)                           # knees give as the tile drops away (anticipation)
    tl = _tile_at(x, y); TC[tl] = min(TC.get(tl, 99), tdrop - 0.12)
    A[n].pose(tdrop, "fall").tilt(tdrop + 0.2, 0.5 if n in KG else 0.3, 0.25 * (1 if x > 0 else -1)).tilt(tdrop + 1.2, 1.1, 0.5 * (1 if x > 0 else -1))
    g = 3.6 if n in KG else 3.9                                 # toon gravity: z = -g t^2, a slight drift outward
    for k in range(1, 9):
        u = k * 0.22; A[n].fly(tdrop + (k - 1) * 0.22, tdrop + u, x + 0.12 * u * (1 if x >= 0 else -1), y + 0.1 * u, -g * u * u)
A["Dagon"].fly(0.5, 4.0, 0.3, Y1 + 1.4, 1.1).fly(4.0, 8.0, -0.2, Y1 + 1.8, 0.85).fly(8.0, 12.0, 0, 20.1, 1.0).look(9.4, 11.6, 0, -0.5).fly(12.0, 12.5, 0, 20.1, 1.5).pose(12.5, "fly").fly(12.5, 13.4, 0.2, 19.9, -2.0).fly(13.4, 14.4, 0.3, 19.7, -7.5)    # flares up, then dives after them
A["SlimeKing"] = Act(0, 4.2, N).pose(4, "scared").pose(14.3, "stand").hop(14.5, 0.35, 0.5).pose(14.9, "scared")
A["Finx"].hop(9.6, 0.25, 0.3); A["Axolotl"].hop(10.1, 0.15, 0.3)
A["EmmaGim"].look(9.45, 10.6, 0, -0.45); A["WilliamGim"].look(9.9, 11.3, 0.4, -0.35).hop(10.4, 0.1, 0.25); A["JackGim"].look(10.2, 11.0, -0.5, -0.3).hop(10.8, 0.12, 0.25)   # everyone looks down at the shaking floor, in turn
for k, t in enumerate((15.6, 16.7, 17.6)): A["SlimeKing"].hop(t, 0.03 + 0.01 * k, 0.7)                                                   # breathing, not frozen
def a():
    bridge(); king_mood(clean=True)
    for i, p in enumerate(PL):
        t = 2.0 + 0.12 * (len(PL) - i); z0 = p.location.z; at(p, "location", t, tuple(p.location)); at(p, "location", t + 1.6, (p.location.x, p.location.y, z0 - 8)); at(p, "rotation_euler", t + 1.6, (0.6, 0.3, 0.2))
    r = random.Random(5)
    for tl in TILES:                                            # tremble, then unload in a ripple out from under the kids
        c = Vector((0.1, 19.8, 0)); dd = (Vector((tl.location.x, tl.location.y, 0)) - c).length
        td = TC.get(tl, 11.9 + 0.22 * dd + r.uniform(0, 0.2)); p0 = tuple(tl.location); r0 = tuple(tl.rotation_euler)
        at(tl, "location", 0, p0); at(tl, "rotation_euler", 0, r0)
        tt = 9.3 + r.uniform(0, 0.3)
        while tt < td - 0.1:
            at(tl, "location", tt, (p0[0], p0[1], p0[2] + r.uniform(-0.015, 0.02))); at(tl, "rotation_euler", tt, (r0[0] + r.uniform(-0.02, 0.02), r0[1] + r.uniform(-0.02, 0.02), r0[2])); tt += 0.13
        at(tl, "location", td - 0.05, p0); at(tl, "rotation_euler", td - 0.05, r0)
        for k in range(1, 8):
            u = k * 0.25; at(tl, "location", td + u, (p0[0], p0[1], p0[2] - 4.0 * u * u)); at(tl, "rotation_euler", td + u, (r0[0] + 0.5 * u * r.uniform(-1, 1), r0[1] + 0.6 * u * r.uniform(-1, 1), r0[2]))
scene("collapse", 18, "BRIDGE", "night", A, [(1.0, "EMMA", "We made it!"), (3.6, "WILLIAM", "The bridge! It is going!"), (7.6, "JACK", "Back from the edge! Back!"),
      (9.4, "EMMA", "The ground is opening!"), (11.0, "JACK", "Not again!")],
      keys=K(18, (0, (0.6, 15.4, 0.8), (0, Y1, 0.6), 35),
             (3.3, (2.2, 14.6, 1.6), (0.2, 18.4, 0.45), 40),
             (7.4, (0.35, 15.9, 1.3), (0.1, 19.3, 0.55), 30, (0.35, 16.3, 1.3), (0.1, 19.7, 0.5)),
             (10.7, (0.7, 16.3, 3.6), (0.2, 19.8, 0.2), 30, (0.6, 16.7, 3.3), (0.2, 19.8, -3.4)),
             (14.2, (1.1, 8.8, 1.15), (0, 4.2, 0.85), 30, (0.95, 8.3, 1.1), (0, 4.2, 0.85))), after=a)
# 27. backstage landing (hand-off 7->8)
A = {n: Act(x, 14, So, "stand", z=6).fly(0.4, 1.4, x, 14, 0).pose(1.4, "scared").pose(4, "stand") for n, x in zip(KG, (0, 1.2, -1.2))}
A["JackGim"].tilt(1.4, 0.7).tilt((1.4) + 0.6, 0.0)
A.update({"Finx": Act(-2.3, 14.3, So, z=6).fly(0.6, 1.6, -2.3, 14.3, 0).pose(4, "sit"), "Axolotl": Act(2.4, 14.4, So, z=6).fly(0.7, 1.7, 2.4, 14.4, 0).pose(4, "sit"),
          "Dagon": Act(0.6, 15.1, So, "fly", z=4).fly(0.5, 2.5, 0.6, 15.1, 0).pose(2.6, "sit")})
A["Sprocket"] = Act(6, 12, W_).go(6, 10, 3, 13.6, "run").face(10.2, W_ + 0.5)
def a(): lights(SETS["BACK"][1]["lights"], 600) if "lights" in SETS["BACK"][1] else None
scene("landing", 16, "BACK", "backstage", A, [(2.0, "WILLIAM", "Ow. Where are we?"), (4.6, "EMMA", "Backstage. The crates. We fell through the floor of the map."),
      (8.2, "SPROCKET", "There you are! I came the short way. Q told me where Cog is."), (13.0, "JACK", "Where?")],
      keys=K(16, (0, (0.5, 9.4, 1.0), (0, 14, 1.8), 30, (0.5, 9.6, 1.0), (0, 14, 0.6)),
             (2.8, (-2.6, 11.2, 0.9), (-1.2, 14, 0.6), 50),
             (7.0, (1.0, 10.4, 1.0), (5.2, 12.4, 0.6), 40, (1.0, 10.4, 1.0), (3.0, 13.6, 0.6)),
             (11.0, (0.9, 12.0, 0.9), (3.0, 13.6, 0.6), 50),
             (14.2, (4, 10, 1.25), (0, 14, 0.5), 35, (4, 10, 1.2), (0, 14, 0.5))), after=a)
_hide_other_sets()
