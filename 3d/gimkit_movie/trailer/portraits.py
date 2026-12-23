"""One clean three-point-lit three-quarter portrait (1600x1600) per character, on a plain backdrop, no text.
    python portraits.py --list                     every name, by group (read from the cast files)
    python portraits.py OUTDIR all                 every character
    python portraits.py OUTDIR Jack Dot Finx       some of them;   groups work too: humans gims extras pets creatures
  options: --size 1600  --spp 96
Each character is built alone in a fresh scene, so one failure does not stop the rest (failures are listed at the end)."""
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
def make(n, grp):
    """Build one character at the origin facing +x; returns (objects to frame, head-and-shoulders framing?)."""
    import bpy
    c = shots.start(); gc, gk, ga, Act, Vector = shots.gc, shots.gk, shots.ga, shots.Act, shots.Vector; import gk_new
    before = set(bpy.data.objects); c.HUM, c.GIM = {}, {}; act = None
    if grp == "humans": shots.humans(c, [n]); act = {n: Act(0, 0, 0, "stand")}
    elif grp in ("gims", "extras"):
        shots.gims(c, [n]); act = {n: Act(0, 0, 0, "happy" if n not in VIRUS_GIMS else "stand")}
    elif grp == "pets": c.GIM[n] = gk.make_pet(n, 0, 0, n.lower()); act = {n: Act(0, 0, 0, "stand")}
    elif n.startswith("SlimeKing"):
        k = shots.king_model(c, (0, 0, 0), 0.0, 3.77, jaw=0.35, brow=(0.0, 0.5 if n == "SlimeKing" else 0.0)); K = sys.modules["gkm_slime"]
        if n != "SlimeKing": K.set_state(k, "healed", 1.0)
    elif n == "Golem": gk.make_golem(0, 0)
    else: V = gk_new._load("gkm_virus", os.path.abspath(os.path.join(HERE, "..", "models", "virus", "model.py"))); V.build_virus("Virus", (0, 0, 0))
    obs = [o for o in bpy.data.objects if o not in before]
    if act: ST = ga.Stage(c.S, c.HUM, c.GIM); ST.O = Vector((0, 0, 0)); ST.resolve = lambda *a: None; ST.shot(n, 0.5, [(0, (4, 0, 1), (0, 0, 1), 50)], act, "indoor"); c.S.objects["SkyDome"].hide_render = True; c.cam.animation_data_clear(); c.cam.data.animation_data_clear()
    c.S.objects["Sun"].data.animation_data_clear(); c.S.objects["Sun"].data.energy = 0; c.S.frame_set(6); bpy.context.view_layer.update(); return c, obs
def bounds(obs):
    import bpy
    dg = bpy.context.evaluated_depsgraph_get(); P = []
    for o in obs:
        if o.type not in ("MESH", "CURVE", "FONT") or o.hide_render: continue
        e = o.evaluated_get(dg); P += [e.matrix_world @ shots.Vector(v) for v in e.bound_box]
    return [min(p[i] for p in P) for i in range(3)], [max(p[i] for p in P) for i in range(3)]
def portrait(n, grp, path, size=1600, spp=96):
    import bpy
    t = time.time(); c, obs = make(n, grp); Vector = shots.Vector; S = c.S; lo, hi = bounds(obs); H = hi[2] - lo[2]
    if grp == "humans": z0 = hi[2] - 0.60 * H; ctr = Vector((0, 0, (z0 + hi[2]) / 2 + 0.01 * H)); ext = 0.68 * H; lens = 85         # head to waist
    else: ctr = Vector(((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, (lo[2] + hi[2]) / 2)); ext = 1.22 * max(H, 0.92 * max(hi[1] - lo[1], hi[0] - lo[0])); lens = 70
    cam = c.cam; cd = cam.data; cd.lens = lens; a = math.radians(-32); d = ext / 2 / math.tan(math.atan(18 / lens)); e = math.radians(5 if grp == "humans" else 9)
    pos = ctr + Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))) * d; cam.location = pos; cam.rotation_euler = (ctr - pos).to_track_quat("-Z", "Y").to_euler()
    f = (ctr - pos).normalized(); rt = f.cross(Vector((0, 0, 1))).normalized(); k = ext
    col = BACK[grp]; bg = shots.gs.noise_mat(col, tuple(v * 0.94 for v in col), 0.6, 0.95); r_ = 5 * k                                # seamless sweep: floor curving up into the wall
    v, fc = [], []; prof = [(-6 * k, 0)] + [(2.2 * k + r_ * 0.35 * math.sin(q * pi_ / 16), r_ * 0.35 * (1 - math.cos(q * pi_ / 16))) for q in range(9)] + [(2.2 * k + r_ * 0.35, 9 * k)]
    fh = Vector((f.x, f.y, 0)).normalized()
    for (u, z) in prof:
        for w in (-9 * k, 9 * k): p = Vector((ctr.x, ctr.y, 0)) + fh * u + rt * w; v.append((p.x, p.y, lo[2] + z))
    for i in range(len(prof) - 1): fc.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2))
    me = bpy.data.meshes.new("Sweep"); me.from_pydata(v, [], fc); me.shade_smooth(); me.materials.append(bg); S.collection.objects.link(bpy.data.objects.new("Sweep", me))
    U = Vector((0, 0, 1)); dark = grp == "creatures"; L = lambda nm, o, en, cl, sz: shots.light(c, "AREA", tuple(ctr + o * k), tuple(ctr), en * k * k, cl, sz * k, name=nm)
    L("Key", -f * 1.35 - rt * 1.15 + U * 0.95, 62 if not dark else 85, (1.0, 0.93, 0.84), 0.75); L("Fill", -f * 1.5 + rt * 1.5 + U * 0.15, 15, (0.78, 0.88, 1.0), 1.6)
    L("Rim", f * 1.15 + rt * 1.0 + U * 1.15, 95 if not dark else 170, (0.86, 0.93, 1.0) if not dark else (0.7, 0.75, 1.0), 0.55); L("Back", f * 1.4 - rt * 1.3 + U * 0.7, 34, (1.0, 0.82, 0.62), 0.6)
    b = S.world.node_tree.nodes["Background"]; 
    if S.world.node_tree.animation_data: S.world.node_tree.animation_data_clear()
    b.inputs["Color"].default_value = (0.75, 0.82, 1.0, 1); b.inputs["Strength"].default_value = 0.12
    cd.dof.use_dof = True; cd.dof.focus_distance = d - 0.10 * k; cd.dof.aperture_fstop = 4.0
    S.render.resolution_x = S.render.resolution_y = size; S.render.resolution_percentage = 100; S.cycles.samples = spp; S.render.image_settings.file_format = "PNG" if path.endswith("png") else "JPEG"; S.render.image_settings.quality = 94
    S.render.filepath = os.path.abspath(path); t1 = time.time(); bpy.ops.render.render(write_still=True); print("PORTRAIT", n, "build %.1f s render %.1f s" % (t1 - t, time.time() - t1), flush=True)
pi_ = math.pi
if __name__ == "__main__":
    a = sys.argv[1:]
    def opt(k, dv):
        if k in a: i = a.index(k); v = int(a[i + 1]); del a[i:i + 2]; return v
        return dv
    size = opt("--size", 1600); spp = opt("--spp", 96); shots.start(); G = names()
    if not a or a[0] == "--list":
        for g, l in G.items(): print("%s (%d): %s" % (g, len(l), " ".join(l)))
        sys.exit()
    out = a[0]; want = a[1:] or ["all"]; os.makedirs(out, exist_ok=True); bad = []
    for g, l in G.items():
        for n in l:
            if not ({"all", g, n} & set(want)): continue
            try: portrait(n, g, os.path.join(out, "%s_%s.jpg" % (g, n)), size, spp)
            except Exception as e: import traceback; traceback.print_exc(); bad.append(n)
    print("DONE failed:", bad or "none")
