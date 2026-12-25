"""The Portraits scene: every character in one row, each with its own backdrop, three-point light and camera (1600x1600).
    python portraits.py --list                     names by group, read from the cast files
    python portraits.py out.blend [name|group ...] build the scene (default: humans gims pets creatures; "extras" also works)
Frame N shows character N: its camera is bound to a timeline marker with the character's name and only its own lights and
backdrop are on, so rendering frames 1..count gives the whole set. Add --test NAME ... for small check renders."""
import sys, os, math, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import shots
VIRUS_GIMS = ("Fogged1", "Fogged2", "Fogged3", "Fogged4", "Glitch")
def names():
    """Name lists straight from the cast files: gk_new.human_specs (humans), gk_cast (gims), the pet and creature models."""
    import gk_cast as gc, gk_new
    lead = [g[0] for g in (gc.JACK_GIM, gc.WILL_GIM, gc.EMMA_GIM)]
    return dict(humans=list(gk_new.human_specs()), gims=lead + [g[0] for g in gc.NAMED + gc.NAMED2], extras=[g[0] for g in gc.EXTRAS + gc.EXTRAS2],
                pets=["Dagon", "Axolotl", "Finx"], creatures=["SlimeKing", "SlimeKingHealed", "Golem", "Virus"])
BACK = dict(humans=(0.30, 0.42, 0.55), gims=(0.93, 0.80, 0.60), extras=(0.72, 0.80, 0.88), pets=(0.62, 0.78, 0.66), creatures=(0.20, 0.17, 0.28))
def bounds(obs):
    import bpy
    dg = bpy.context.evaluated_depsgraph_get(); P = []
    for o in obs:
        if o.type not in ("MESH", "CURVE", "FONT") or o.hide_render: continue
        e = o.evaluated_get(dg); P += [e.matrix_world @ shots.Vector(v) for v in e.bound_box]
    return [min(p[i] for p in P) for i in range(3)], [max(p[i] for p in P) for i in range(3)]
GAP = 60.0
def scene(pairs):
    """pairs = [(name, group)] -> context with the finished scene."""
    import bpy
    c = shots.start(); gc, gk, ga, Act, Vector, S = shots.gc, shots.gk, shots.ga, shots.Act, shots.Vector, c.S; import gk_new
    S.name = "Portraits"; c.HUM, c.GIM = {}, {}; c.cams = bpy.data.collections.new("CAM_Portraits"); S.collection.children.link(c.cams); acts, obs, bad = {}, {}, []
    for i, (n, g) in enumerate(pairs):
        X = i * GAP; before = set(bpy.data.objects)
        try:
            if g == "humans": shots.humans(c, [n]); acts[n] = Act(X, 0, 0, "stand")
            elif g in ("gims", "extras"): shots.gims(c, [n]); acts[n] = Act(X, 0, 0, "stand" if n in VIRUS_GIMS else "happy")
            elif g == "pets": c.GIM[n] = gk.make_pet(n, 0, 0, n.lower()); acts[n] = Act(X, 0, 0, "stand")
            elif n.startswith("SlimeKing"):
                k = shots.king_model(c, (X, 0, 0), 0.0, 3.77, jaw=0.35, brow=(0.0, 0.5 if n == "SlimeKing" else 0.0))
                if n != "SlimeKing": sys.modules["gkm_slime"].set_state(k, "healed", 1.0)
            elif n == "Golem": gk.make_golem(X, 0)
            else: gk_new._load("gkm_virus", os.path.abspath(os.path.join(HERE, "..", "models", "virus", "model.py"))).build_virus("Virus", (X, 0, 0))
        except Exception: import traceback; traceback.print_exc(); bad.append(n)
        obs[n] = [o for o in bpy.data.objects if o not in before]
    ST = shots.stage(c); ST.O = Vector((0, 0, 0)); ST.shot("tmp", 0.25, [], acts, "indoor"); S.timeline_markers.remove(S.timeline_markers["tmp"]); bpy.data.objects.remove(S.objects["SkyDome"]); S.objects["Sun"].data.animation_data_clear(); S.objects["Sun"].data.energy = 0
    S.frame_set(5); bpy.context.view_layer.update()
    for o in bpy.data.objects:                                   # hold the pose of frame 5 for the whole scene
        for idb in (o, o.data if o.type != "EMPTY" else None):
            ad = getattr(idb, "animation_data", None)
            if ad and ad.action: freeze(idb, 5)
    w = S.world.node_tree
    if w.animation_data: w.animation_data_clear()
    b = w.nodes["Background"]; b.inputs["Color"].default_value = (0.75, 0.82, 1.0, 1); b.inputs["Strength"].default_value = 0.12
    N_ = len(pairs)                                              # one frame per character
    for i, (n, g) in enumerate(pairs):
        if n in bad: continue
        f = i + 1; mine = rig(c, n, g, obs[n]); cam = mine.pop(0); S.timeline_markers.new(n, frame=f).camera = cam
        for o in mine:
            for fr_, v in ((0, True), (f, False), (f + 1, True)): o.hide_render = v; o.keyframe_insert("hide_render", frame=fr_)
    bpy.data.objects.remove(c.cam); S.render.resolution_x = S.render.resolution_y = 1600; S.render.image_settings.file_format = "PNG"; S.render.filepath = "//portraits/portrait_"; S.frame_start = 1; S.frame_end = N_; S.frame_set(1); S.camera = S.timeline_markers[0].camera; print("PORTRAITS", N_, "failed:", bad or "none", flush=True); return c
def freeze(idb, f):
    """Flatten an action to its value at frame f (one key per curve)."""
    for fc in idb.animation_data.action.fcurves:
        v = fc.evaluate(f)
        while len(fc.keyframe_points) > 1: fc.keyframe_points.remove(fc.keyframe_points[-1], fast=True)
        fc.keyframe_points[0].co = (1, v); fc.update()
def rig(c, n, grp, obs):
    """Backdrop, lights and camera for one character already standing on its spot. Returns [camera, light..., backdrop]."""
    import bpy
    Vector = shots.Vector; S = c.S; lo, hi = bounds(obs); H = hi[2] - lo[2]
    if grp == "humans": ctr = Vector((obs[0].matrix_world.translation.x if obs else 0, 0, hi[2] - 0.29 * H)); ctr.x = (lo[0] + hi[0]) / 2; ext = 0.68 * H; lens = 85     # head to waist
    else: ctr = Vector(((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, (lo[2] + hi[2]) / 2)); ext = 1.22 * max(H, 0.92 * max(hi[1] - lo[1], hi[0] - lo[0])); lens = 70
    a = math.radians(-32); d = ext / 2 / math.tan(math.atan(18 / lens)); e = math.radians(5 if grp == "humans" else 9); pos = ctr + Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))) * d
    cd = bpy.data.cameras.new("Cam_" + n); cam = bpy.data.objects.new("Cam_" + n, cd); c.cams.objects.link(cam); cam.rotation_mode = "XYZ"; cd.lens = lens; cd.sensor_width = 36; shots.aim(cam, pos, ctr); cd.clip_start = 0.03; cd.clip_end = 58; cd.dof.use_dof = True; cd.dof.focus_distance = d - 0.10 * ext; cd.dof.aperture_fstop = 4.0
    f = (ctr - pos).normalized(); rt = f.cross(Vector((0, 0, 1))).normalized(); k = ext; col = BACK[grp]; bg = shots.gs.noise_mat(col, tuple(v * 0.94 for v in col), 0.6, 0.95); r_ = 1.75 * k
    v, fc = [], []; prof = [(-3 * k, 0)] + [(2.2 * k + r_ * math.sin(q * pi_ / 16), r_ * (1 - math.cos(q * pi_ / 16))) for q in range(9)] + [(2.2 * k + r_, 5 * k)]; fh = Vector((f.x, f.y, 0)).normalized()     # seamless sweep
    for (u, z) in prof:
        for w in (-4 * k, 4 * k): p = Vector((ctr.x, ctr.y, 0)) + fh * u + rt * w; v.append((p.x, p.y, lo[2] + z))
    for i in range(len(prof) - 1): fc.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2))
    me = bpy.data.meshes.new("Sweep"); me.from_pydata(v, [], fc); me.shade_smooth(); me.materials.append(bg); sw = bpy.data.objects.new("Sweep_" + n, me); S.collection.objects.link(sw)
    U = Vector((0, 0, 1)); dark = grp == "creatures"; L = lambda nm, o, en, cl, sz: shots.light(c, "AREA", tuple(ctr + o * k), tuple(ctr), en * k * k, cl, sz * k, name=nm + "_" + n)
    return [cam, L("Key", -f * 1.35 - rt * 1.15 + U * 0.95, 85 if dark else 62, (1.0, 0.93, 0.84), 0.75), L("Fill", -f * 1.5 + rt * 1.5 + U * 0.15, 15, (0.78, 0.88, 1.0), 1.6),
            L("Rim", f * 1.15 + rt * 1.0 + U * 1.15, 170 if dark else 95, (0.7, 0.75, 1.0) if dark else (0.86, 0.93, 1.0), 0.55), L("Back", f * 1.4 - rt * 1.3 + U * 0.7, 34, (1.0, 0.82, 0.62), 0.6), sw]
pi_ = math.pi
def pick(want):
    G = names(); want = want or ["humans", "gims", "pets", "creatures"]; return [(n, g) for g, l in G.items() for n in l if {"all", g, n} & set(want)]
if __name__ == "__main__":
    a = sys.argv[1:]; shots.start()
    if not a or a[0] == "--list":
        for g, l in names().items(): print("%s (%d): %s" % (g, len(l), " ".join(l)))
        sys.exit()
    import bpy
    tst = a[a.index("--test") + 1:] if "--test" in a else []; c = scene(pick(a[1:a.index("--test")] if tst else a[1:]))
    for n in tst:
        S = c.S; S.render.resolution_x = S.render.resolution_y = 400; S.render.image_settings.file_format = "JPEG"; S.cycles.samples = 8; S.frame_set(S.timeline_markers[n].frame); S.render.filepath = os.path.abspath(a[0].replace(".blend", "") + "_%s.jpg" % n); bpy.ops.render.render(write_still=True); print("TEST", n, flush=True)
    if not tst: bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a[0]), compress=True); print("SAVED", a[0])
