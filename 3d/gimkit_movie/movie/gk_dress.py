"""Second pass over every set: wall, ceiling, background and edge detail (kept off the floor paths the actors and cameras use)."""
import math, random
from gk_cast import prim, mat
PAL = [(0.95, 0.5, 0.3), (0.4, 0.7, 0.5), (0.5, 0.5, 0.9), (0.95, 0.8, 0.3), (0.9, 0.4, 0.6), (0.3, 0.75, 0.8), (0.7, 0.5, 0.85), (0.95, 0.65, 0.4)]
def _s():
    import gk_sets as s; return s
def pennants(R, a, b, n=14, sag=0.25, size=0.16):
    s = _s()
    for i in range(n + 1):
        t = i / n; p = [a[k] + (b[k] - a[k]) * t for k in range(3)]; p[2] -= sag * 4 * t * (1 - t)
        ang = math.atan2(b[1] - a[1], b[0] - a[0])
        prim("cone", (size * 0.5, 0.01, size * 0.6), (p[0], p[1], p[2] - size * 0.6), mat(PAL[i % len(PAL)], 0.8), R, rot=(math.pi, 0, ang), segs=4)
    L = math.dist(a, b); prim("cyl", (0.006, 0.006, L / 2), tuple((a[k] + b[k]) / 2 for k in range(3)), mat((0.2, 0.2, 0.22), 0.8), R,
                              rot=(0, math.pi / 2 - math.atan2(b[2] - a[2], math.hypot(b[0] - a[0], b[1] - a[1])), math.atan2(b[1] - a[1], b[0] - a[0])))
def posters(R, pts, axis, w=0.5, h=0.7, seed=0):
    """thin framed posters; axis 'x' = on a wall facing along x (thin in x), 'y' = thin in y"""
    s = _s(); random.seed(seed)
    for i, (x, y, z) in enumerate(pts):
        c = PAL[(i * 3 + seed) % len(PAL)]; ww = w * random.uniform(0.8, 1.2); hh = h * random.uniform(0.8, 1.2)
        d = (0.012, ww / 2, hh / 2) if axis == "x" else (ww / 2, 0.012, hh / 2)
        prim("cube", d, (x, y, z), mat(c, 0.85), R, bevel=0.004)
        d2 = (0.016, ww * 0.3, hh * 0.18) if axis == "x" else (ww * 0.3, 0.016, hh * 0.18)
        prim("cube", d2, (x, y, z + hh * 0.15), mat(tuple(min(1, v * 1.4 + 0.1) for v in c), 0.85), R, bevel=0.004)
        d3 = (0.016, ww * 0.36, hh * 0.04) if axis == "x" else (ww * 0.36, 0.016, hh * 0.04)
        prim("cube", d3, (x, y, z - hh * 0.25), mat((0.15, 0.15, 0.2), 0.85), R, bevel=0.002)
def ceiling_lights(R, xs, ys, z, lx=0.6, ly=0.15, e=1.2):
    s = _s(); g = s.glow((1.0, 0.98, 0.92), e)
    for x in xs:
        for y in ys:
            prim("cube", (lx, ly, 0.02), (x, y, z - 0.03), g, R, bevel=0.005); prim("cube", (lx + 0.04, ly + 0.04, 0.025), (x, y, z - 0.015), mat((0.75, 0.76, 0.8), 0.6), R, bevel=0.005)
def pipes(R, a, b, r=0.05, c=(0.55, 0.57, 0.62), n=1, gap=0.14):
    L = math.dist(a, b); ang = math.atan2(b[1] - a[1], b[0] - a[0])
    for k in range(n):
        off = (k - (n - 1) / 2) * gap; ox, oy = -math.sin(ang) * off, math.cos(ang) * off
        prim("cyl", (r, r, L / 2), ((a[0] + b[0]) / 2 + ox, (a[1] + b[1]) / 2 + oy, (a[2] + b[2]) / 2), mat(PAL[k % 8] if c is None else c, 0.6), R, rot=(0, math.pi / 2, ang), segs=10)
        for t in (0.15, 0.5, 0.85): prim("cyl", (r * 1.35, r * 1.35, 0.03), (a[0] + (b[0] - a[0]) * t + ox, a[1] + (b[1] - a[1]) * t + oy, a[2]), mat((0.3, 0.3, 0.33), 0.6), R, rot=(0, math.pi / 2, ang), segs=10)
def clouds(R, n, box_, seed=1, sc=1.0, c=(1, 1, 1)):
    random.seed(seed); m = mat(c, 1.0)
    for i in range(n):
        x = random.uniform(box_[0], box_[1]); y = random.uniform(box_[2], box_[3]); z = random.uniform(box_[4], box_[5]); k = sc * random.uniform(0.7, 1.5)
        for j in range(4): prim("sphere", (k * random.uniform(1.2, 2.2), k * random.uniform(0.9, 1.4), k * random.uniform(0.6, 0.9)), (x + (j - 1.5) * k * 1.3, y + random.uniform(-0.4, 0.4) * k, z + random.uniform(-0.2, 0.3) * k), m, R, smooth=True)
def flowers(R, pts, seed=2, z0=0.0):
    random.seed(seed)
    for x, y in pts:
        c = PAL[random.randrange(8)]; h = random.uniform(0.12, 0.25)
        prim("cyl", (0.012, 0.012, h / 2), (x, y, z0 + h / 2), mat((0.3, 0.6, 0.3), 0.8), R, segs=6); prim("sphere", (0.06, 0.06, 0.04), (x, y, z0 + h), mat(c, 0.8), R); prim("sphere", (0.025,) * 3, (x, y, z0 + h + 0.03), mat((1.0, 0.9, 0.3), 0.8), R)
def bush(R, x, y, s=0.5, c=(0.3, 0.6, 0.32)):
    for j in range(3): prim("sphere", (s * 0.7, s * 0.7, s * 0.6), (x + (j - 1) * s * 0.55, y + 0.1 * (j % 2), s * 0.5), mat(c, 0.95), R, smooth=True)
def tree(R, x, y, h=3.0, c=(0.3, 0.62, 0.35)):
    prim("cyl", (0.14 * h / 3, 0.14 * h / 3, h * 0.3), (x, y, h * 0.3), mat((0.45, 0.3, 0.2), 0.9), R, segs=8)
    for j, (dx, dz, r) in enumerate(((0, 0.75, 0.42), (-0.25, 0.62, 0.3), (0.25, 0.6, 0.32), (0, 0.95, 0.26))): prim("sphere", (h * r,) * 3, (x + dx * h, y + 0.1 * (j % 2), h * dz), mat(tuple(v * (0.9 + 0.07 * j) for v in c), 0.95), R, smooth=True)
def bench(R, x, y, rot=0.0):
    s = _s(); b = s.root("Bench", (x, y, 0)); b.parent = R; b.rotation_euler = (0, 0, rot); w = mat((0.55, 0.38, 0.22), 0.8); k = mat((0.2, 0.2, 0.22), 0.6)
    for i in range(3): prim("cube", (0.7, 0.05, 0.02), (0, -0.12 + 0.12 * i, 0.42), w, b, bevel=0.01)
    for i in range(2): prim("cube", (0.7, 0.02, 0.05), (0, 0.2, 0.6 + 0.13 * i), w, b, bevel=0.01)
    for sx in (-0.6, 0.6): prim("cube", (0.03, 0.2, 0.21), (sx, 0, 0.21), k, b, bevel=0.01); prim("cube", (0.03, 0.02, 0.2), (sx, 0.2, 0.58), k, b)
def shelf_items(R, x0, x1, y, z, axis="x", seed=3):
    """a wall shelf with small objects; shelf runs along x (axis x) or along y (axis y; then pass y0,y1 as x0,x1 and x as y)"""
    random.seed(seed); L = x1 - x0; w = mat((0.55, 0.4, 0.26), 0.8)
    P = (lambda t, d=0: ((x0 + t), y + d, z)) if axis == "x" else (lambda t, d=0: (y + d, x0 + t, z))
    prim("cube", (L / 2, 0.11, 0.015) if axis == "x" else (0.11, L / 2, 0.015), P(L / 2), w, R, bevel=0.005)
    t = 0.12
    while t < L - 0.1:
        k = random.randrange(4); c = mat(PAL[random.randrange(8)], 0.75); p = P(t)
        if k == 0: prim("cube", (0.03, 0.08, 0.11) if axis == "x" else (0.08, 0.03, 0.11), (p[0], p[1], z + 0.125), c, R, bevel=0.005)
        elif k == 1: prim("cyl", (0.05, 0.05, 0.07), (p[0], p[1], z + 0.085), c, R, segs=10)
        elif k == 2: prim("sphere", (0.06,) * 3, (p[0], p[1], z + 0.075), c, R)
        else: prim("cone", (0.06, 0.06, 0.08), (p[0], p[1], z + 0.095), c, R, segs=8)
        t += random.uniform(0.1, 0.24)

# ------------------------------------------------------------------ per set
def d_school_ext(R):
    s = _s(); clouds(R, 9, (-70, 70, 30, 90, 22, 40), 4, 3.0)
    for i in range(-5, 6):                                                    # a street of houses behind the school and across the road
        c = PAL[i % 8]; x = i * 11 + 3
        for y, hh in ((40 + 3 * (i % 2), 4.5), (-30 - 2 * (i % 3), 4.0)):
            prim("cube", (3.4, 3.0, hh / 2), (x, y, hh / 2), mat(tuple(0.5 + 0.5 * v for v in c), 0.9), R, bevel=0.05)
            prim("cone", (4.4, 4.0, 1.3), (x, y, hh + 1.3), mat(tuple(v * 0.6 for v in c), 0.9), R, segs=4, rot=(0, 0, math.pi / 4))
            for wx in (-1.6, 0, 1.6): prim("cube", (0.5, 0.03, 0.6), (x + wx, y - 3.02 if y > 0 else y + 3.02, hh * 0.55), mat((0.6, 0.78, 0.92), 0.5), R)
    for i in range(14): tree(R, -58 + i * 9 + (i % 3), 27 + (i % 2) * 4, 3.5 + (i % 3) * 0.8, ((0.3, 0.62, 0.35), (0.36, 0.66, 0.3), (0.26, 0.55, 0.38))[i % 3])
    for i in range(12): tree(R, -56 + i * 10, -25.5 - (i % 2) * 2, 3.2 + (i % 2), (0.32, 0.6, 0.34))
    for sx in (-1, 1):
        for y in range(-11, 0, 1): flowers(R, [(sx * 2.55, y + 0.5), (sx * 2.8, y + 0.15)], y + 20 * sx)
        bench(R, sx * 4.2, -6.5, sx * math.pi / 2); bench(R, sx * 4.2, -3.2, sx * math.pi / 2)
        for k in range(6): bush(R, sx * (6 + k * 2.4), -0.4, 0.55)
    rk = s.root("BikeRack", (10.5, -8.5, 0)); rk.parent = R                                   # bike rack with bikes
    for i in range(5):
        prim("torus", (0.35, 0.35, 0.35), (i * 0.6, 0, 0.3), mat((0.6, 0.62, 0.66), 0.5), rk, rot=(0, math.pi / 2, 0), minor=0.06)
        if i % 2 == 0:
            c = mat(PAL[i], 0.6)
            for wx in (-0.5, 0.5): prim("torus", (0.28, 0.28, 0.28), (i * 0.6 + 0.12, wx, 0.28), mat((0.1, 0.1, 0.1), 0.8), rk, rot=(0, math.pi / 2, 0), minor=0.1)
            prim("cyl", (0.025, 0.025, 0.5), (i * 0.6 + 0.12, 0, 0.5), c, rk, rot=(math.pi / 2, 0, 0)); prim("cube", (0.04, 0.1, 0.03), (i * 0.6 + 0.12, -0.15, 0.7), mat((0.1, 0.1, 0.1), 0.8), rk)
    for i in range(-7, 8):                                                    # fence along the pavement, street lamps
        if abs(i) > 1: prim("cube", (1.9, 0.03, 0.04), (i * 4, -11.3, 0.75), mat((0.2, 0.22, 0.25), 0.6), R); prim("cube", (0.04, 0.04, 0.4), (i * 4 - 1.9, -11.3, 0.4), mat((0.2, 0.22, 0.25), 0.6), R)
    for x in (-30, -18, 18, 30):
        prim("cyl", (0.07, 0.07, 2.4), (x, -13.2, 2.4), mat((0.25, 0.27, 0.3), 0.6), R, segs=8); prim("cube", (0.5, 0.12, 0.05), (x, -13.6, 4.8), mat((0.25, 0.27, 0.3), 0.6), R); prim("cube", (0.3, 0.1, 0.02), (x, -13.8, 4.74), s.glow((1.0, 0.9, 0.6), 1.5), R)
    for i, (x, y) in enumerate(((22, -9), (26.5, -9), (31, -9), (22, -4.5), (31, -4.5))):       # staff car park
        c = mat(PAL[(i * 3) % 8], 0.6); prim("cube", (1.9, 0.9, 0.35), (x, y, 0.5), c, R, bevel=0.15); prim("cube", (1.0, 0.8, 0.3), (x - 0.1, y, 1.05), mat((0.65, 0.8, 0.9), 0.5), R, bevel=0.12)
        for wx in (-1.2, 1.2):
            for wy in (-0.9, 0.9): prim("cyl", (0.32, 0.32, 0.1), (x + wx, y + wy * 0.95, 0.32), mat((0.08, 0.08, 0.08), 0.9), R, rot=(math.pi / 2, 0, 0), segs=14)
    prim("cube", (7.5, 5.2, 0.01), (26.5, -6.8, 0.01), mat((0.3, 0.31, 0.34), 0.9), R)
    pennants(R, (-4, 0.4, 5.2), (4, 0.4, 5.2), 16, 0.5, 0.3)

def d_hallway(R):
    ceiling_lights(R, [2 + 4 * i for i in range(8)], [1.8], 3.2, 0.7, 0.2, 1.0)
    posters(R, [(1.5 + 2.1 * i, 0.02, 2.55) for i in range(15)], "y", 0.55, 0.5, 5); posters(R, [(2.4 + 2.1 * i, 3.58, 2.55) for i in range(14)], "y", 0.55, 0.5, 9)
    for x in (6, 14, 22, 30): pennants(R, (x, 0.05, 3.05), (x, 3.55, 3.05), 9, 0.2, 0.14)
    pipes(R, (0, 0.25, 3.05), (32, 0.25, 3.05), 0.04, (0.8, 0.8, 0.82)); pipes(R, (0, 3.35, 3.08), (32, 3.35, 3.08), 0.03, (0.75, 0.3, 0.3))
    s = _s()
    for x in (10, 26): prim("cube", (0.3, 0.02, 0.1), (x, 1.8, 2.95), s.glow((0.3, 0.95, 0.4), 1.5), R); prim("cube", (0.32, 0.03, 0.12), (x, 1.8, 2.95), mat((0.2, 0.2, 0.22), 0.6), R)
    prim("cube", (16, 0.12, 0.003), (16, 1.8, 0.004), mat((0.3, 0.45, 0.7), 0.6), R)            # floor stripe
    for x in (8.0, 24.0): prim("cyl", (0.3, 0.3, 0.02), (x, 0.03, 2.65), mat((0.97, 0.97, 0.97), 0.6), R, rot=(math.pi / 2, 0, 0), segs=20)

def d_classroom(R):
    ceiling_lights(R, [2.5, 5.0, 7.5], [2.2, 5.4], 3.2, 0.6, 0.18, 1.0)
    for i in range(13):                                                        # alphabet strip above the board
        prim("cube", (0.19, 0.01, 0.13), (2.4 + i * 0.43, 7.96, 2.5), mat(PAL[i % 8], 0.85), R, bevel=0.004)
    pennants(R, (0.1, 0.1, 3.0), (9.9, 0.1, 3.0), 22, 0.25, 0.15); pennants(R, (0.1, 7.9, 3.05), (9.9, 7.9, 3.05), 22, 0.2, 0.15)
    random.seed(8)
    for i, (x, y) in enumerate(((2.0, 2.5), (4.2, 4.6), (6.6, 2.2), (8.1, 5.2), (3.3, 6.6), (7.0, 6.9))):   # paper planets hanging from the ceiling
        z = random.uniform(2.6, 2.9); r = random.uniform(0.1, 0.2)
        prim("cyl", (0.004, 0.004, (3.2 - z) / 2), (x, y, (3.2 + z) / 2), mat((0.3, 0.3, 0.3), 0.8), R, segs=4); prim("sphere", (r,) * 3, (x, y, z), mat(PAL[i], 0.85), R, smooth=True)
        if i % 3 == 1: prim("torus", (r * 1.7, r * 1.7, r * 0.4), (x, y, z), mat((0.9, 0.85, 0.6), 0.85), R, minor=0.1, rot=(0.4, 0, 0))
    posters(R, [(1.0 + 1.3 * i, 0.02, 2.35) for i in range(7)], "y", 0.6, 0.6, 12)
    prim("cyl", (0.22, 0.22, 0.02), (8.9, 7.95, 2.55), mat((0.97, 0.97, 0.97), 0.6), R, rot=(math.pi / 2, 0, 0), segs=20)
    shelf_items(R, 0.3, 2.0, 7.86, 1.9, "x", 4)

def d_lab(R):
    s = _s(); ceiling_lights(R, [2.5, 7.5], [2.0, 6.0], 3.2, 0.5, 0.14, 0.8)
    pipes(R, (0, 0.3, 2.95), (10, 0.3, 2.95), 0.05, None, 3); pipes(R, (0.3, 0, 3.0), (0.3, 8, 3.0), 0.06, (0.6, 0.62, 0.66), 2); pipes(R, (9.7, 0, 3.0), (9.7, 8, 3.0), 0.05, (0.85, 0.6, 0.2), 2)
    for i in range(6):                                                         # cable tray with hanging loops
        prim("torus", (0.25, 0.25, 0.25), (1.5 + i * 1.4, 7.6, 2.8), mat((0.12, 0.12, 0.14), 0.8), R, rot=(math.pi / 2, 0, 0.3 * (i % 2)), minor=0.08)
    posters(R, [(9.98, 1.2 + 1.1 * i, 2.4) for i in range(6)], "x", 0.6, 0.6, 14); posters(R, [(0.02, 2.4 + 1.1 * i, 2.45) for i in range(5)], "x", 0.6, 0.5, 15)
    for i in range(3):                                                         # wall monitors with scrolling-data stripes
        x = 4.0 + i * 1.0; prim("cube", (0.42, 0.03, 0.27), (x, 7.95, 2.45), mat((0.1, 0.1, 0.12), 0.5), R, bevel=0.01); prim("cube", (0.38, 0.035, 0.23), (x, 7.94, 2.45), s.glow(((0.2, 0.9, 0.6), (0.3, 0.6, 1.0), (0.9, 0.7, 0.2))[i], 0.8), R)
    random.seed(15)
    for i in range(7):                                                         # floor cables hugging the walls
        y = 7.0 - i * 0.07; prim("cyl", (0.018, 0.018, 1.7), (5.0, y, 0.02), mat(PAL[i], 0.7), R, rot=(0, math.pi / 2, 0), segs=6)
    for i in range(10): prim("cube", (0.25, 0.008, 0.06), (0.5 + i * 0.95, 0.02, 0.08), mat(((0.95, 0.8, 0.1), (0.1, 0.1, 0.1))[i % 2], 0.7), R)    # hazard strip on the skirting
    shelf_items(R, 6.9, 9.8, 7.86, 1.75, "x", 6); shelf_items(R, 0.9, 3.1, 7.86, 1.75, "x", 7)

def d_arena(R):
    clouds(R, 8, (-40, 40, 14, 45, -4, 12), 6, 2.2, (0.85, 0.8, 1.0))
    for i in range(24):
        a = i * math.pi / 12; r = 8.6 if i % 2 else 8.9
        if abs(math.sin(a)) < 0.9: flowers(R, [(r * math.cos(a), r * 0.78 * math.sin(a))], i)
    for sx in (-1, 1):
        for k in range(3): tree(R, sx * (7.2 + 0.5 * k), 3.6 - k * 3.2, 1.6 + 0.3 * k)
        pennants(R, (sx * 3.4, 5.7, 4.9), (sx * 8.0, 4.0, 3.4), 10, 0.4, 0.22)

def d_backstage(R):
    s = _s(); random.seed(33)
    for i in range(9):                                                        # catwalks + hanging work lamps high above the aisles
        x = -36 + i * 9
        prim("cube", (0.5, 35, 0.04), (x, 5, 9.0), mat((0.25, 0.26, 0.3), 0.7), R)
        for y in range(-24, 38, 6):
            prim("cyl", (0.01, 0.01, 0.9), (x + 2.5, y, 8.0), mat((0.1, 0.1, 0.1), 0.8), R, segs=4); prim("cone", (0.35, 0.35, 0.2), (x + 2.5, y, 7.0), mat((0.2, 0.35, 0.3), 0.6), R, segs=12); prim("sphere", (0.12,) * 3, (x + 2.5, y, 6.85), s.glow((1.0, 0.92, 0.7), 2.5), R)
    for i in range(30):                                                       # signs, barrels, cones and ladders around the far stacks
        a = random.uniform(0, 6.28); r = random.uniform(13, 34); x, y = r * math.cos(a), 4 + r * 0.9 * math.sin(a)
        k = i % 4
        if k == 0:
            for j in range(3): prim("cyl", (0.3, 0.3, 0.42), (x + 0.65 * j, y, 0.42), mat(PAL[(i + j) % 8], 0.7), R, segs=12)
        elif k == 1: prim("cone", (0.22, 0.22, 0.32), (x, y, 0.32), mat((0.95, 0.45, 0.1), 0.7), R, segs=10); prim("cube", (0.25, 0.25, 0.02), (x, y, 0.02), mat((0.95, 0.45, 0.1), 0.7), R)
        elif k == 2:
            for sx in (-0.25, 0.25): prim("cube", (0.03, 0.03, 1.6), (x + sx, y, 1.6), mat((0.85, 0.7, 0.2), 0.7), R, rot=(0.2, 0, 0))
            for j in range(7): prim("cube", (0.25, 0.02, 0.02), (x, y - 0.3 + j * 0.09, 0.4 + j * 0.42), mat((0.85, 0.7, 0.2), 0.7), R)
        else:
            prim("cyl", (0.03, 0.03, 1.0), (x, y, 1.0), mat((0.3, 0.3, 0.33), 0.6), R, segs=6); prim("cube", (0.5, 0.02, 0.3), (x, y, 2.1), mat(PAL[i % 8], 0.8), R, bevel=0.01, rot=(0, 0, a))

def d_gate(R):
    s = _s()
    for x in (-9, -5, 5, 9): prim("cyl", (0.01, 0.01, 1.2), (x, 4, 8.0), mat((0.1, 0.1, 0.1), 0.8), R, segs=4); prim("cone", (0.4, 0.4, 0.22), (x, 4, 6.75), mat((0.2, 0.35, 0.3), 0.6), R, segs=12); prim("sphere", (0.13,) * 3, (x, 4, 6.6), s.glow((1.0, 0.92, 0.7), 2.0), R)
    pipes(R, (-12, 9.8, 7.5), (12, 9.8, 7.5), 0.09, None, 3, 0.25); pipes(R, (-11.8, -8, 6.5), (-11.8, 10, 6.5), 0.08, (0.7, 0.5, 0.25), 2); pipes(R, (11.8, -8, 6.0), (11.8, 10, 6.0), 0.08, (0.35, 0.55, 0.7), 2)
    posters(R, [(-10.5 + 1.5 * i, 9.97, 4.2) for i in range(5)], "y", 0.9, 1.1, 21); posters(R, [(4.5 + 1.5 * i, 9.97, 4.2) for i in range(5)], "y", 0.9, 1.1, 22)
    pennants(R, (-11.9, 9.5, 5.6), (11.9, 9.5, 5.6), 40, 0.6, 0.25)
    for i in range(12): prim("cube", (0.5, 0.01, 0.12), (-5.5 + i * 1.0, 9.98, 3.05), mat(((0.95, 0.8, 0.1), (0.1, 0.1, 0.1))[i % 2], 0.7), R)

def d_town(R):
    s = _s(); clouds(R, 12, (-60, 60, 18, 50, 4, 22), 9, 2.4, (1.0, 0.92, 0.95)); clouds(R, 8, (-60, 60, -50, -18, 2, 18), 10, 2.0, (1.0, 0.9, 0.9))
    for i, (x, y, z, k) in enumerate(((-46, 30, 4, 5), (48, 26, 8, 4), (-30, -34, 2, 4.5), (40, -30, 6, 3.5), (0, 42, 12, 6))):      # neighbouring floating islands with houses
        prim("sphere", (k * 1.6, k * 1.3, k * 0.5), (x, y, z), mat((0.45, 0.78, 0.45), 0.95), R, smooth=True); prim("cone", (k * 1.3, k * 1.0, k * 1.2), (x, y, z - k * 1.1), mat((0.42, 0.35, 0.32), 0.95), R, rot=(math.pi, 0, 0), segs=10)
        for j in range(3):
            c = PAL[(i + j * 3) % 8]; prim("cube", (k * 0.22, k * 0.22, k * 0.2), (x + (j - 1) * k * 0.7, y, z + k * 0.55), mat(tuple(0.5 + 0.5 * v for v in c), 0.9), R, bevel=0.03); prim("cone", (k * 0.34, k * 0.34, k * 0.2), (x + (j - 1) * k * 0.7, y, z + k * 0.95), mat(tuple(v * 0.6 for v in c), 0.9), R, segs=4, rot=(0, 0, math.pi / 4))
    for i, (x, y, z) in enumerate(((-22, 16, 13), (12, 20, 16), (30, -14, 12))):                                                   # balloons
        c = PAL[i * 2]; prim("sphere", (1.5, 1.5, 1.8), (x, y, z), mat(c, 0.8), R, smooth=True); prim("cube", (0.35, 0.35, 0.25), (x, y, z - 2.6), mat((0.55, 0.38, 0.22), 0.9), R, bevel=0.04)
        for a in range(4): prim("cyl", (0.01, 0.01, 0.6), (x + 0.3 * math.cos(a * 1.57), y + 0.3 * math.sin(a * 1.57), z - 2.0), mat((0.2, 0.2, 0.2), 0.8), R, segs=4)
    for i in range(-32, 33, 4):                                                                                                   # planters, mailboxes, hydrants along both kerbs
        for sy in (-3.3, 3.3):
            k = (i // 4 + (1 if sy > 0 else 0)) % 3
            if abs(i) < 5: continue
            if k == 0:
                prim("cube", (0.5, 0.2, 0.15), (i, sy, 0.15), mat((0.6, 0.42, 0.28), 0.9), R, bevel=0.03); flowers(R, [(i - 0.3 + 0.2 * j, sy) for j in range(4)], i + 50, 0.28)
            elif k == 1: prim("cyl", (0.04, 0.04, 0.4), (i, sy, 0.4), mat((0.3, 0.3, 0.33), 0.6), R, segs=6); prim("cube", (0.2, 0.14, 0.13), (i, sy, 0.9), mat(PAL[(i // 4) % 8], 0.7), R, bevel=0.04)
            else: prim("cyl", (0.1, 0.1, 0.25), (i, sy, 0.25), mat((0.85, 0.2, 0.2), 0.7), R, segs=10); prim("sphere", (0.11, 0.11, 0.08), (i, sy, 0.5), mat((0.85, 0.2, 0.2), 0.7), R)
    for i in range(16): tree(R, -38 + i * 5 + (i % 2), 11.5 + (i % 3) * 1.2, 2.4 + (i % 3) * 0.5, ((0.3, 0.62, 0.35), (0.9, 0.6, 0.7), (0.36, 0.66, 0.3))[i % 3])
    for i in range(16): tree(R, -37 + i * 5, -11.5 - (i % 2) * 1.5, 2.2 + (i % 3) * 0.5, ((0.3, 0.62, 0.35), (0.36, 0.66, 0.3), (0.95, 0.75, 0.4))[i % 3])
    for i in range(10):                                                                                                           # market stalls at both street ends
        x = (-34 + i * 1.9) if i < 5 else (25.5 + (i - 5) * 1.9); sy = 3.9 if i % 2 else -3.9
        c = PAL[i % 8]; prim("cube", (0.7, 0.4, 0.4), (x, sy, 0.4), mat((0.6, 0.42, 0.28), 0.9), R, bevel=0.03)
        for px in (-0.65, 0.65): prim("cyl", (0.025, 0.025, 0.9), (x + px, sy, 0.9), mat((0.9, 0.9, 0.9), 0.7), R, segs=6)
        prim("cube", (0.85, 0.55, 0.04), (x, sy, 1.82), mat(c, 0.85), R, rot=(0.2 * (1 if sy > 0 else -1), 0, 0), bevel=0.01)
        for j in range(5): prim("sphere", (0.09,) * 3, (x - 0.45 + 0.22 * j, sy, 0.88), mat(PAL[(i + j) % 8], 0.8), R)
    for x in (-24, -8, 8, 24): pennants(R, (x, -4.5, 3.3), (x, 4.5, 3.3), 16, 0.5, 0.2)

def d_diner(R):
    s = _s(); ceiling_lights(R, [2.2, 4.5, 6.8], [2.4], 2.6, 0.4, 0.4, 0.8)
    posters(R, [(0.02, 0.9 + 0.9 * i, 1.9) for i in range(5)], "x", 0.5, 0.5, 31); posters(R, [(8.98, 0.9 + 0.9 * i, 1.9) for i in range(5)], "x", 0.5, 0.5, 32)
    shelf_items(R, 2.6, 8.6, 5.88, 1.85, "x", 33); shelf_items(R, 2.6, 8.6, 5.88, 2.2, "x", 34)
    pennants(R, (0.1, 0.1, 2.5), (8.9, 0.1, 2.5), 20, 0.15, 0.12)
    for i in range(18): prim("cube", (0.25, 0.01, 0.1), (0.25 + i * 0.5, 5.98, 1.3), mat(((0.85, 0.2, 0.2), (0.97, 0.97, 0.95))[i % 2], 0.7), R)
    prim("cube", (0.9, 0.02, 0.22), (5.6, 5.97, 2.42), s.glow((1.0, 0.4, 0.5), 1.5), R, bevel=0.02)

def d_home(R):
    s = _s()
    posters(R, [(7.98, 1.0 + 0.9 * i, 1.6 + 0.1 * (i % 2)) for i in range(5)], "x", 0.45, 0.45, 41); posters(R, [(1.0 + 0.9 * i, 5.98, 1.7) for i in range(4)], "y", 0.45, 0.5, 42)
    shelf_items(R, 2.0, 4.8, 0.14, 1.75, "x", 43); shelf_items(R, 0.3, 3.6, 5.88, 1.2, "x", 44)
    pennants(R, (0.1, 5.9, 2.3), (7.9, 5.9, 2.3), 18, 0.15, 0.12)
    for (x, y) in ((0.4, 5.5), (7.6, 5.5), (7.6, 1.0)):                                           # pot plants in the corners
        prim("cyl", (0.16, 0.13, 0.16), (x, y, 0.16), mat((0.8, 0.45, 0.3), 0.85), R, segs=12)
        for j in range(5): prim("sphere", (0.07, 0.16, 0.24), (x + 0.08 * math.cos(j * 1.26), y + 0.08 * math.sin(j * 1.26), 0.55), mat((0.3, 0.62, 0.35), 0.9), R, rot=(0.4 * math.sin(j * 1.26), 0.4 * math.cos(j * 1.26), j * 1.26))
    prim("cyl", (0.3, 0.3, 0.1), (4.0, 2.6, 2.25), mat((0.95, 0.8, 0.5), 0.8), R, segs=16); prim("sphere", (0.1,) * 3, (4.0, 2.6, 2.15), s.glow((1.0, 0.9, 0.7), 1.0), R)

DRESS = dict(school_ext=d_school_ext, hallway=d_hallway, classroom=d_classroom, lab=d_lab, arena=d_arena, backstage=d_backstage, gate=d_gate, town=d_town, diner=d_diner, home=d_home)
def wrap(name, fn):
    def f(O, *a, **k):
        R, H = fn(O, *a, **k); DRESS[name](R); return R, H
    return f
