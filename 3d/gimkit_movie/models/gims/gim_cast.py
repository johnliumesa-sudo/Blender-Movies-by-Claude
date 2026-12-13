"""Specs of the showcase gims (pure data; see model.build_gim for the keys)."""

def worker(body, feet, accent):
    """A worker gim in "game face": towelling sweatband with team stripes, sun visor, angry brows."""
    return {
        "body": body, "feet": feet,
        "brows": {"angle": 0.36, "gap": 0.014, "thick": 0.024, "length": 0.105},
        "eyes": {"scale": 0.86, "z": -0.035},
        "accessories": [
            {"kind": "headband", "color": "#f4f2ec", "stripes": (), "terry": True, "z0": 0.158, "pitch": 0.04,
             "width": 0.078, "thick": 0.016, "accent": (-0.95, accent)},
            {"kind": "visor", "color": body},
        ],
    }


SHOWCASE = {
    "ChefByte": {
        "body": "#d3ebe3",
        "accessories": [
            {"kind": "toque"},
            {"kind": "neckerchief"},
        ],
    },
    "NanaGloop": {
        "body": "#c6b0de",
        "accessories": [
            {"kind": "hair_bun"},
            {"kind": "glasses"},
            {"kind": "knit_scarf"},
        ],
    },
    "Sprocket": {
        "body": "#2f9aa8",
        "accessories": [
            {"kind": "cap", "color": "#e8852f", "pitch": -0.16, "roll": -0.10, "yaw": -0.35, "fwd": 0.02, "side": -0.03,
             "brim_len": 0.19},
            {"kind": "tool_belt"},
        ],
    },
    "MayorPip": {
        "body": "#efe2c2",
        "accessories": [
            {"kind": "top_hat"},
            {"kind": "bow_tie"},
        ],
    },
    "Dot": {
        "body": "#a5e3c6", "scale": 0.72,
        "accessories": [
            {"kind": "cap", "color": "#f1f0ea", "alt_color": "#5f7fc0", "yaw": 2.85, "pitch": -0.04, "roll": 0.05,
             "strap": True, "r": 0.205, "h": 0.15, "brim_len": 0.14, "side": 0.02, "brim_color": "#5f7fc0"},
            {"kind": "sticker", "size": 0.060},
        ],
    },
    "CaptainFlag": {
        "body": "#a9d3f0",
        "accessories": [
            {"kind": "headband"},
            {"kind": "cape"},
        ],
    },
    "Townsgim": {"body": "#3ec6cf"},
    "Fogged": {
        "body": "#8b9194", "fx": "fogged",
        "skin": {"rough": 0.62, "mottled": "#6b5a96", "mottled_amount": 0.6},
        "eyes": {"style": "fog", "sink": 0.019, "scale": 0.98, "bulge": 0.006, "strength": 2.2},
        "fogged": {"specks": 16},
    },
    "Glitch": {
        "body": "#2b2b2e", "fx": "glitch",
        "skin": {"rough": 0.6},
        "eyes": {"style": "glow", "color": "#52ecf5", "strength": 4.5, "scale": 1.12, "bulge": 0.004},
    },
    "JackGim": {
        "body": "#4a86c5", "feet": "#3f6fa3",
        "accessories": [
            {"kind": "hood"},
            {"kind": "hair_messy"},
            {"kind": "headphones"},
        ],
    },
    "WilliamGim": {
        "body": "#2f4577", "feet": "#c9b48c",
        "accessories": [
            {"kind": "hair_neat"},
            {"kind": "glasses", "color": "#2a2a30", "metallic": False, "wire": 0.0085, "r": 0.132, "lens_gloss": 0.03},
            {"kind": "polo_collar"},
        ],
    },
    "EmmaGim": {
        "body": "#d8433f", "feet": "#2c3d72",
        "accessories": [
            {"kind": "hair_ponytail"},
            {"kind": "headband", "name": "hem", "color": "#f4f1ea", "stripes": ((0.22, 0.40, "#d8433f"), (0.60, 0.78, "#d8433f")),
             "z0": -0.268, "pitch": 0.0, "width": 0.085, "thick": 0.020, "ribs": 70.0, "clear_feet": True},
            {"kind": "snaps"},
            {"kind": "patch", "letter": "E"},
        ],
    },
    "WorkerBlue": worker("#2f6fe0", "#3d5f8f", ("#d8413a", "#f4f2ec", "#2f6fe0")),
    "WorkerGreen": worker("#3fd13f", "#3f7f52", ("#3fd13f", "#f4f2ec", "#3fd13f")),
    "WorkerOrange": worker("#f0841f", "#8a6f62", ("#f0841f", "#f4f2ec", "#f0841f")),
}
