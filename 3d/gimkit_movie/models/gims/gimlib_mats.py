"""Procedural, matte materials for the gim family (Cycles).  No image files: every pattern is
either shader maths on the mesh UVs or a small image generated with numpy at build time.

UV convention used by the accessory library for cloth strips:  u = arc length along the strip in
world units, v = 0..1 across the strip (or world units for free-form cloth, see each material)."""
import math
import numpy as np
import bpy

_CACHE = {}


def srgb(c, a=1.0):
    """'#rrggbb' or (r,g,b) in sRGB 0..1  ->  linear RGBA tuple."""
    if isinstance(c, str):
        c = c.lstrip("#")
        c = tuple(int(c[i:i + 2], 16) / 255.0 for i in (0, 2, 4))
    def f(x):
        return x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4
    return (f(c[0]), f(c[1]), f(c[2]), a)


def _key(*k):
    return tuple(tuple(x) if isinstance(x, (list, tuple)) else x for x in k)


class NG:
    """Tiny node-graph builder."""

    def __init__(self, name):
        self.m = bpy.data.materials.new(name)
        self.m.use_nodes = True
        self.nt = self.m.node_tree
        self.nt.nodes.clear()
        self.out = self.nt.nodes.new("ShaderNodeOutputMaterial")
        self._uv = None

    def node(self, kind, props=None, **ins):
        n = self.nt.nodes.new("ShaderNode" + kind)
        for k, v in (props or {}).items():
            setattr(n, k, v)
        for k, v in ins.items():
            self.set(n, k, v)
        return n

    def set(self, n, k, v):
        key = int(k[1:]) if (k[0] == "_" and k[1:].isdigit()) else k.replace("_", " ")
        sock = n.inputs[key]
        if isinstance(v, bpy.types.NodeSocket):
            self.nt.links.new(v, sock)
        else:
            sock.default_value = v

    def uv(self):
        if self._uv is None:
            n = self.node("UVMap")
            sep = self.node("SeparateXYZ", Vector=n.outputs[0])
            self._uv = (sep.outputs[0], sep.outputs[1], n.outputs[0])
        return self._uv

    def math(self, op, a, b=None, c=None, clamp=False):
        n = self.node("Math", {"operation": op, "use_clamp": clamp})
        self.set(n, "_0", a)
        if b is not None:
            self.set(n, "_1", b)
        if c is not None:
            self.set(n, "_2", c)
        return n.outputs[0]

    def mix(self, fac, a, b):
        n = self.node("Mix", {"data_type": "RGBA"})
        self.set(n, "_0", fac)
        self.set(n, "_6", a)
        self.set(n, "_7", b)
        return n.outputs[2]

    def noise(self, scale, detail=2.0, rough=0.5, vec=None, dims="3D"):
        n = self.node("TexNoise", {"noise_dimensions": dims}, Scale=scale, Detail=detail, Roughness=rough)
        if vec is not None:
            self.set(n, "Vector", vec)
        return n

    def objcoord(self):
        return self.node("TexCoord").outputs["Object"]

    def bump(self, height, strength=0.3, dist=0.01, normal=None):
        n = self.node("Bump", Strength=strength, Distance=dist, Height=height)
        if normal is not None:
            self.set(n, "Normal", normal)
        return n.outputs[0]

    def principled(self, **ins):
        p = self.node("BsdfPrincipled", **ins)
        self.nt.links.new(p.outputs[0], self.out.inputs[0])
        return p

    def step(self, edge, x):
        return self.math("GREATER_THAN", x, edge)

    def band(self, x, lo, hi):
        """1 inside [lo,hi]."""
        return self.math("MULTIPLY", self.math("GREATER_THAN", x, lo), self.math("LESS_THAN", x, hi))


def cached(fn):
    def w(*a, **k):
        key = _key(fn.__name__, *a, *sorted(k.items()))
        m = _CACHE.get(key)
        if m is None or m.name not in bpy.data.materials:
            m = fn(*a, **k)
            _CACHE[key] = m
        return m
    w.__name__ = fn.__name__
    w.__doc__ = fn.__doc__
    return w


# ----------------------------------------------------------------------------- skin & eyes
@cached
def skin(col, rough=0.52, mottled=None, mottled_amount=0.0):
    """Soft matte vinyl skin of a gim.  mottled=(colour) adds sparse blotches (the Fogged)."""
    g = NG("gim_skin")
    base = srgb(col)
    ins = dict(Roughness=rough, Specular_IOR_Level=0.35, Sheen_Weight=0.12, Sheen_Roughness=0.5)
    p = g.principled(**ins)
    if mottled is None:
        p.inputs["Base Color"].default_value = base
    else:
        oc = g.objcoord()
        n1 = g.noise(3.2, 3.0, 0.55, oc)
        blot = g.math("MULTIPLY", g.node("MapRange", From_Min=0.60, From_Max=0.74, Value=n1.outputs[0]).outputs[0],
                      mottled_amount)
        n2 = g.noise(1.4, 2.0, 0.5, oc)
        shade = g.node("MapRange", From_Min=0.3, From_Max=0.7, To_Min=0.86, To_Max=1.06, Value=n2.outputs[0]).outputs[0]
        c0 = g.node("MixRGB", {"blend_type": "MULTIPLY"}, Fac=1.0, Color1=base, Color2=shade)
        g.nt.links.new(shade, c0.inputs["Color2"])
        c = g.mix(blot, c0.outputs[0], srgb(mottled))
        g.nt.links.new(c, p.inputs["Base Color"])
    return g.m


@cached
def eye_gloss():
    """Glossy black eye - the only shiny surface on a gim, as in the references."""
    g = NG("gim_eye")
    g.principled(Base_Color=(0.0025, 0.0025, 0.003, 1), Roughness=0.24, Specular_IOR_Level=0.30,
                 Coat_Weight=0.22, Coat_Roughness=0.10)
    return g.m


@cached
def eye_highlight():
    g = NG("gim_eye_hl")
    g.principled(Base_Color=(1, 1, 1, 1), Roughness=0.3, Emission_Color=(1, 1, 1, 1), Emission_Strength=1.2)
    return g.m


@cached
def glow(col, strength=4.0, base=None):
    """Self-lit surface (Glitch eyes / cracks, Fogged eye glow)."""
    g = NG("gim_glow")
    c = srgb(col)
    g.principled(Base_Color=srgb(base) if base else c, Roughness=0.4, Emission_Color=c, Emission_Strength=strength)
    return g.m


@cached
def glow_eye(col, strength=5.0, rim=0.55):
    """Self-lit eye (Glitch): bright core, slightly dimmer rim.  u = radial eye coordinate."""
    g = NG("gim_glow_eye")
    c = srgb(col)
    u, v, _ = g.uv()
    k = g.node("MapRange", {"interpolation_type": "SMOOTHSTEP"}, From_Min=0.35, From_Max=1.0, To_Min=strength,
               To_Max=strength * rim, Value=u).outputs[0]
    p = g.principled(Base_Color=c, Roughness=0.4, Emission_Color=c)
    g.nt.links.new(k, p.inputs["Emission Strength"])
    return g.m


@cached
def fog_eye(col="#8b63e6", strength=3.0):
    """The Fogged's eye: a dull glassy oval with a purple glow smouldering in its core."""
    g = NG("gim_fog_eye")
    c = srgb(col)
    u, v, _ = g.uv()
    k = g.node("MapRange", {"interpolation_type": "SMOOTHSTEP"}, From_Min=0.15, From_Max=0.95, To_Min=strength,
               To_Max=0.02, Value=u).outputs[0]
    dark = tuple(x * 0.10 for x in c[:3]) + (1.0,)
    p = g.principled(Base_Color=dark, Roughness=0.22, Emission_Color=c, Coat_Weight=0.4, Coat_Roughness=0.15)
    g.nt.links.new(k, p.inputs["Emission Strength"])
    return g.m


@cached
def matte(col, rough=0.6, sheen=0.0, metallic=0.0, spec=0.4):
    g = NG("gim_matte")
    g.principled(Base_Color=srgb(col), Roughness=rough, Sheen_Weight=sheen, Metallic=metallic, Specular_IOR_Level=spec)
    return g.m


@cached
def metal(col, rough=0.28):
    g = NG("gim_metal")
    n = g.noise(90.0, 2.0, 0.5, g.objcoord())
    r = g.node("MapRange", To_Min=rough * 0.8, To_Max=rough * 1.25, Value=n.outputs[0]).outputs[0]
    g.principled(Base_Color=srgb(col), Metallic=1.0, Roughness=r)
    return g.m


@cached
def lens(tint="#ffffff", gloss=0.10):
    """Spectacle lens: almost invisible, with a soft reflection - cheap and noise free."""
    g = NG("gim_lens")
    tr = g.node("BsdfTransparent", Color=srgb(tint))
    gl = g.node("BsdfGlossy", Color=(1, 1, 1, 1), Roughness=0.06)
    lw = g.node("LayerWeight", Blend=0.25)
    fac = g.math("ADD", g.math("MULTIPLY", lw.outputs["Facing"], 0.25), gloss)
    mx = g.node("MixShader", Fac=fac)
    g.nt.links.new(tr.outputs[0], mx.inputs[1])
    g.nt.links.new(gl.outputs[0], mx.inputs[2])
    g.nt.links.new(mx.outputs[0], g.out.inputs[0])
    return g.m


@cached
def ghost(col, alpha=0.55, emit=0.35):
    """Translucent block (the Fogged's static specks)."""
    g = NG("gim_ghost")
    c = srgb(col)
    lw = g.node("LayerWeight", Blend=0.35)
    a = g.math("ADD", g.math("MULTIPLY", lw.outputs["Facing"], 0.3), alpha, clamp=True)
    g.principled(Base_Color=c, Roughness=0.35, Alpha=a, Emission_Color=c, Emission_Strength=emit)
    return g.m


# ----------------------------------------------------------------------------- cloth
def _cloth_bump(g, fine=420.0, strength=0.12, wrinkle=0.0):
    oc = g.objcoord()
    n = g.noise(fine, 2.0, 0.6, oc)
    h = n.outputs[0]
    b = g.bump(h, strength, 0.004)
    if wrinkle > 0:
        n2 = g.noise(9.0, 3.0, 0.55, oc)
        b = g.bump(n2.outputs[0], wrinkle, 0.03, b)
    return b


@cached
def cloth(col, rough=0.85, sheen=0.35, wrinkle=0.0, fine=420.0, strength=0.12):
    """Plain woven cotton / felt: matte with a faint weave and optional soft wrinkles."""
    g = NG("gim_cloth")
    p = g.principled(Base_Color=srgb(col), Roughness=rough, Sheen_Weight=sheen, Sheen_Roughness=0.6,
                     Specular_IOR_Level=0.25)
    g.nt.links.new(_cloth_bump(g, fine, strength, wrinkle), p.inputs["Normal"])
    return g.m


@cached
def gingham(col="#d83a3a", white="#f7f1e8", check=0.030):
    """Real woven gingham: the product of a stripe set in u and one in v gives three tones
    (white, half-tone, full colour).  UVs are in world units; check = size of one square."""
    g = NG("gim_gingham")
    u, v, _ = g.uv()
    su = g.math("LESS_THAN", g.math("FRACT", g.math("DIVIDE", u, 2.0 * check)), 0.5)
    sv = g.math("LESS_THAN", g.math("FRACT", g.math("DIVIDE", v, 2.0 * check)), 0.5)
    both = g.math("MULTIPLY", su, sv)
    either = g.math("SUBTRACT", g.math("ADD", su, sv), g.math("MULTIPLY", both, 2.0))
    c_full, c_w = srgb(col), srgb(white)
    c_half = tuple(0.50 * a + 0.50 * b for a, b in zip(c_full, c_w))
    # the half-tone squares are a 1:1 weave of coloured and white thread: fine hatch
    hatch = g.math("LESS_THAN", g.math("FRACT", g.math("MULTIPLY", g.math("ADD", u, v), 1.0 / (check * 0.22))), 0.5)
    c_mid = g.mix(g.math("MULTIPLY", hatch, 0.0), c_half, c_full)
    c1 = g.mix(either, c_w, c_mid)
    c2 = g.mix(both, c1, c_full)
    p = g.principled(Base_Color=c2, Roughness=0.86, Sheen_Weight=0.3, Specular_IOR_Level=0.25)
    # thread relief: fine sine weave
    k = 1.0 / (check * 0.11)
    w = g.math("MULTIPLY", g.math("SINE", g.math("MULTIPLY", u, k * 6.2832)),
               g.math("SINE", g.math("MULTIPLY", v, k * 6.2832)))
    b = g.bump(w, 0.10, 0.003)
    n2 = g.noise(11.0, 3.0, 0.55, g.objcoord())
    b = g.bump(n2.outputs[0], 0.10, 0.03, b)
    g.nt.links.new(b, p.inputs["Normal"])
    return g.m


def _stripe_colour(g, v, base, stripes):
    """stripes: sequence of (v0, v1, colour) in normalised v."""
    c = srgb(base)
    out = None
    for (v0, v1, col) in stripes:
        m = g.band(v, v0, v1)
        out = g.mix(m, out if out is not None else c, srgb(col))
    return out


@cached
def knit(col, stripes=(), cols_per_unit=40.0, rows=10.0, depth=0.9, fuzz=0.25):
    """Chunky stocking-stitch knit.  u = world units along the strip, v = 0..1 across.
    Each stitch is a 'V' made of two rounded yarn legs; rows run along u."""
    g = NG("gim_knit")
    u, v, _ = g.uv()
    U = g.math("MULTIPLY", u, cols_per_unit)
    V = g.math("MULTIPLY", v, rows)
    fu = g.math("SUBTRACT", g.math("FRACT", V), 0.5)               # across one column of Vs (-.5..5)
    afu = g.math("ABSOLUTE", fu)
    w = g.math("ADD", U, g.math("MULTIPLY", afu, 1.25))            # chevron coordinate
    fw = g.math("ABSOLUTE", g.math("SUBTRACT", g.math("FRACT", w), 0.5))    # 0 centre of yarn .. 0.5 groove
    yarn = g.math("SQRT", g.math("MAXIMUM", g.math("SUBTRACT", 1.0, g.math("POWER", g.math("MULTIPLY", fw, 2.0), 2.0)), 0.0))
    legs = g.math("MULTIPLY", g.node("MapRange", From_Min=0.0, From_Max=0.10, Value=afu).outputs[0],
                  g.node("MapRange", From_Min=0.5, From_Max=0.40, Value=afu).outputs[0])
    h = g.math("MULTIPLY", yarn, g.math("ADD", g.math("MULTIPLY", legs, 0.75), 0.25))
    base = _stripe_colour(g, v, col, stripes) if stripes else srgb(col)
    nz = g.noise(55.0, 2.0, 0.6, g.objcoord())
    tone = g.node("MapRange", From_Min=0.25, From_Max=0.75, To_Min=0.82, To_Max=1.12, Value=nz.outputs[0]).outputs[0]
    shade = g.math("MULTIPLY", g.math("ADD", g.math("MULTIPLY", h, 0.40), 0.66), tone)
    cm = g.node("MixRGB", {"blend_type": "MULTIPLY"}, Fac=1.0)
    if isinstance(base, bpy.types.NodeSocket):
        g.nt.links.new(base, cm.inputs["Color1"])
    else:
        cm.inputs["Color1"].default_value = base
    g.nt.links.new(shade, cm.inputs["Color2"])
    p = g.principled(Base_Color=cm.outputs[0], Roughness=0.95, Sheen_Weight=0.6, Sheen_Roughness=0.7,
                     Specular_IOR_Level=0.15)
    b = g.bump(h, depth, 0.012)
    if fuzz > 0:
        n2 = g.noise(900.0, 2.0, 0.7, g.objcoord())
        b = g.bump(n2.outputs[0], fuzz, 0.003, b)
    g.nt.links.new(b, p.inputs["Normal"])
    return g.m


@cached
def rib(col, stripes=(), ribs_per_unit=95.0, depth=0.55, terry=False):
    """Rib-knit elastic (sweatbands, jacket hems).  u along (world units), v 0..1 across."""
    g = NG("gim_rib")
    u, v, _ = g.uv()
    base = _stripe_colour(g, v, col, stripes) if stripes else srgb(col)
    s = g.math("ABSOLUTE", g.math("SINE", g.math("MULTIPLY", u, ribs_per_unit * math.pi)))
    h = g.math("POWER", s, 0.6)
    if terry:
        nz = g.noise(650.0, 2.0, 0.7, g.objcoord())
        h = g.math("ADD", g.math("MULTIPLY", h, 0.35), nz.outputs[0])
    shade = g.math("ADD", g.math("MULTIPLY", h, 0.22), 0.80)
    cm = g.node("MixRGB", {"blend_type": "MULTIPLY"}, Fac=1.0)
    if isinstance(base, bpy.types.NodeSocket):
        g.nt.links.new(base, cm.inputs["Color1"])
    else:
        cm.inputs["Color1"].default_value = base
    g.nt.links.new(shade, cm.inputs["Color2"])
    p = g.principled(Base_Color=cm.outputs[0], Roughness=0.93, Sheen_Weight=0.5, Sheen_Roughness=0.7,
                     Specular_IOR_Level=0.15)
    g.nt.links.new(g.bump(h, depth, 0.006), p.inputs["Normal"])
    return g.m


@cached
def leather(col, stitch=True, thread="#c9a577", rough=0.58):
    """Belt leather with grain; optional twin stitch rows along the edges (v = 0..1 across)."""
    g = NG("gim_leather")
    u, v, _ = g.uv()
    oc = g.objcoord()
    n = g.noise(140.0, 3.0, 0.6, oc)
    n2 = g.noise(7.0, 2.0, 0.5, oc)
    tone = g.node("MapRange", From_Min=0.3, From_Max=0.7, To_Min=0.80, To_Max=1.12, Value=n2.outputs[0]).outputs[0]
    cm = g.node("MixRGB", {"blend_type": "MULTIPLY"}, Fac=1.0, Color1=srgb(col))
    g.nt.links.new(tone, cm.inputs["Color2"])
    colr = cm.outputs[0]
    b = g.bump(n.outputs[0], 0.18, 0.004)
    if stitch:
        row = g.math("ADD", g.band(v, 0.09, 0.14), g.band(v, 0.86, 0.91))
        dash = g.math("LESS_THAN", g.math("FRACT", g.math("MULTIPLY", u, 120.0)), 0.62)
        st = g.math("MULTIPLY", row, dash)
        colr = g.mix(st, colr, srgb(thread))
        b = g.bump(st, 0.5, 0.004, b)
    p = g.principled(Base_Color=colr, Roughness=rough, Specular_IOR_Level=0.35)
    g.nt.links.new(b, p.inputs["Normal"])
    return g.m


@cached
def stitched(col, thread="#f3e6cf", rows=(0.3, 0.55, 0.8), dash=85.0, rough=0.86, row_w=0.035, sheen=0.3):
    """Canvas with stitch rows at the given normalised v positions (cap brims, hems)."""
    g = NG("gim_stitched")
    u, v, _ = g.uv()
    row = None
    for r in rows:
        m = g.band(v, r - row_w * 0.5, r + row_w * 0.5)
        row = m if row is None else g.math("ADD", row, m)
    d = g.math("LESS_THAN", g.math("FRACT", g.math("MULTIPLY", u, dash)), 0.6)
    st = g.math("MULTIPLY", row, d)
    c = g.mix(g.math("MULTIPLY", st, 0.75), srgb(col), srgb(thread))
    p = g.principled(Base_Color=c, Roughness=rough, Sheen_Weight=sheen, Specular_IOR_Level=0.25)
    b = _cloth_bump(g, 420.0, 0.12)
    b = g.bump(st, 0.45, 0.003, b)
    g.nt.links.new(b, p.inputs["Normal"])
    return g.m


@cached
def hair(col, strands=260.0, depth=0.55, rough=0.5, var=0.22):
    """Combed hair: fine strand relief running along u (v = across the flow, world units)."""
    g = NG("gim_hair")
    u, v, uvv = g.uv()
    mp = g.node("Mapping", Vector=uvv)
    mp.inputs["Scale"].default_value = (2.2, strands, 1.0)
    n = g.noise(1.0, 3.0, 0.6, mp.outputs[0], "2D")
    mp2 = g.node("Mapping", Vector=uvv)
    mp2.inputs["Scale"].default_value = (0.9, strands * 0.13, 1.0)
    n2 = g.noise(1.0, 2.0, 0.5, mp2.outputs[0], "2D")
    tone = g.node("MapRange", From_Min=0.25, From_Max=0.75, To_Min=1.0 - var, To_Max=1.0 + var * 0.6,
                  Value=g.math("ADD", g.math("MULTIPLY", n.outputs[0], 0.5), g.math("MULTIPLY", n2.outputs[0], 0.5))).outputs[0]
    cm = g.node("MixRGB", {"blend_type": "MULTIPLY"}, Fac=1.0, Color1=srgb(col))
    g.nt.links.new(tone, cm.inputs["Color2"])
    p = g.principled(Base_Color=cm.outputs[0], Roughness=rough, Specular_IOR_Level=0.3, Sheen_Weight=0.15)
    b = g.bump(n.outputs[0], depth, 0.004)
    b = g.bump(n2.outputs[0], depth * 0.6, 0.012, b)
    g.nt.links.new(b, p.inputs["Normal"])
    return g.m


# ----------------------------------------------------------------------------- generated images
def _image(name, px):
    """px: float array [h, w, 4] in sRGB display values (row 0 = bottom)."""
    h, w = px.shape[:2]
    img = bpy.data.images.new(name, w, h, alpha=True)
    img.pixels.foreach_set(px.astype(np.float32).ravel())
    img.pack()
    return img


def flag_emblem_pixels(n=192):
    """Little flag on a pole: red/white stripes, blue canton with a white star, white keyline."""
    px = np.zeros((n, n, 4), dtype=np.float64)
    yy, xx = np.mgrid[0:n, 0:n]
    x = (xx + 0.5) / n
    y = (yy + 0.5) / n
    white = np.array([0.96, 0.95, 0.92, 1.0])
    red = np.array([0.80, 0.16, 0.17, 1.0])
    blue = np.array([0.16, 0.24, 0.50, 1.0])
    # waving flag: x 0.2..0.92, y 0.42..0.90 with a sine wave
    wave = 0.035 * np.sin((x - 0.2) * 9.0)
    fy = (y - wave - 0.42) / 0.48
    fx = (x - 0.20) / 0.72
    inside = (fx > 0) & (fx < 1) & (fy > 0) & (fy < 1)
    outline = (fx > -0.05) & (fx < 1.05) & (fy > -0.075) & (fy < 1.075)
    pole = (np.abs(x - 0.17) < 0.035) & (y > 0.06) & (y < 0.96)
    px[outline | pole] = white
    stripe = (np.floor(fy * 5.0) % 2) == 0
    px[inside & stripe] = red
    px[inside & ~stripe] = white
    canton = inside & (fx < 0.46) & (fy > 0.4)
    px[canton] = blue
    # star
    cx, cy = 0.23, 0.70
    ang = np.arctan2(fy - cy, (fx - cx) * 1.5)
    rad = np.hypot((fx - cx) * 1.5, fy - cy)
    k = np.abs(((ang - math.pi / 2) % (2 * math.pi / 5)) - math.pi / 5)
    rs = 0.19 * math.cos(math.pi / 5) / np.cos(k - 0.0) * 0.62 / np.maximum(np.cos(math.pi / 5 - k) / math.cos(math.pi / 5) * 0.62 + 0.38, 1e-3)
    star = canton & (rad < 0.2 * (0.42 + 0.58 * (k / (math.pi / 5)) ** 1.6))
    px[star] = white
    core = (np.abs(x - 0.17) < 0.018) & (y > 0.08) & (y < 0.94)
    px[core] = np.array([0.20, 0.27, 0.52, 1.0])
    return px


@cached
def cape_cloth(col="#c8302f", stripe="#27397a", emblem=True, emblem_u=0.10, emblem_v=0.46, emblem_size=0.34):
    """Cape: woven cloth with two hem stripes and a flag emblem.
    UV: u 0..1 across the cape (left to right), v 0 (top) .. 1 (hem)."""
    g = NG("gim_cape")
    u, v, uvv = g.uv()
    st = g.math("ADD", g.band(v, 0.835, 0.868), g.band(v, 0.900, 0.916))
    edge = g.math("ADD", g.band(u, 0.045, 0.075), g.band(u, 0.925, 0.955))
    st = g.math("MAXIMUM", st, g.math("MULTIPLY", edge, g.math("LESS_THAN", v, 0.868)))
    c = g.mix(st, srgb(col), srgb(stripe))
    if emblem:
        key = "gim_flag_emblem"
        img = bpy.data.images.get(key) or _image(key, flag_emblem_pixels())
        mp = g.node("Mapping", Vector=uvv)
        # emblem occupies u0..u0+size, v0..v0+size; v runs downward
        e = emblem_size
        mp.inputs["Location"].default_value = (-emblem_u / e, 1.0 + emblem_v / e, 0)
        mp.inputs["Scale"].default_value = (1 / e, -1 / e, 1)
        tex = g.node("TexImage", {"image": img, "extension": "CLIP", "interpolation": "Cubic"}, Vector=mp.outputs[0])
        c = g.mix(tex.outputs["Alpha"], c, tex.outputs["Color"])
    p = g.principled(Base_Color=c, Roughness=0.86, Sheen_Weight=0.35, Specular_IOR_Level=0.25)
    g.nt.links.new(_cloth_bump(g, 380.0, 0.14, 0.06), p.inputs["Normal"])
    return g.m


@cached
def wire(col="#101014", alpha=1.0):
    """Unlit ink used for the wireframe sheets."""
    g = NG("gim_wire")
    e = g.node("Emission", Color=srgb(col), Strength=1.0)
    g.nt.links.new(e.outputs[0], g.out.inputs[0])
    return g.m
