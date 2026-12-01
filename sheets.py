"""Music sheet sample loader for the dynamic Sonic Deck synthesizer.
Reads .yaml/.yml music sheets from ./music_sheets so users can add new sample musics
(chords, melodies, basslines, drum patterns, tempo, and mood tags) cleanly."""
import random
import re
from pathlib import Path
import yaml

SHEETS_DIR = Path(__file__).parent / "music_sheets"

CHORD_PRESETS = {
    "Amaj9": {"bass": "A1", "pad": ["A3", "C#4", "E4", "G#4", "B4"], "keys": ["E4", "G#4", "B4", "C#5", "E5"]},
    "F#m9": {"bass": "F#1", "pad": ["F#3", "A3", "C#4", "E4", "G#4"], "keys": ["C#4", "E4", "G#4", "A4", "C#5"]},
    "Dmaj9": {"bass": "D2", "pad": ["D3", "F#3", "A3", "C#4", "E4"], "keys": ["A4", "C#5", "D5", "E5", "F#5"]},
    "Cmaj9": {"bass": "C2", "pad": ["C3", "E3", "G3", "B3", "D4"], "keys": ["G4", "B4", "C5", "D5", "E5"]},
    "Am9": {"bass": "A1", "pad": ["A2", "C3", "E3", "G3", "B3"], "keys": ["E4", "G4", "A4", "B4", "C5"]},
    "Fmaj9": {"bass": "F1", "pad": ["F2", "A2", "C3", "E3", "G3"], "keys": ["C4", "E4", "F4", "G4", "A4"]},
    "Dm9": {"bass": "D2", "pad": ["D3", "F3", "A3", "C4", "E4"], "keys": ["A4", "C5", "D5", "E5", "F5"]},
    "G6add9": {"bass": "G1", "pad": ["G2", "B2", "D3", "E3", "A3"], "keys": ["D4", "E4", "G4", "A4", "B4"]},
    "Em9": {"bass": "E2", "pad": ["E3", "G3", "B3", "D4", "F#4"], "keys": ["B4", "D5", "E5", "F#5", "G5"]},
    "Bbmaj9": {"bass": "Bb1", "pad": ["Bb2", "D3", "F3", "A3", "C4"], "keys": ["F4", "A4", "Bb4", "C5", "D5"]},
    "Gm9": {"bass": "G1", "pad": ["G2", "Bb2", "D3", "F3", "A3"], "keys": ["D4", "F4", "G4", "A4", "Bb4"]},
    "Cm9": {"bass": "C2", "pad": ["C3", "Eb3", "G3", "Bb3", "D4"], "keys": ["G4", "Bb4", "C5", "D5", "Eb5"]},
    "Abmaj7": {"bass": "Ab1", "pad": ["Ab2", "C3", "Eb3", "G3", "Bb3"], "keys": ["Eb4", "G4", "Ab4", "C5", "Eb5"]},
}

DRUM_PRESETS = {
    "Lofi Boom-Bap": {"kicks": [0, 6, 10], "snares": [4, 12], "hats": [0, 2, 4, 6, 8, 10, 12, 14]},
    "Minimal Chill": {"kicks": [0, 10], "snares": [4, 12], "hats": [0, 4, 8, 12, 14]},
    "Dreamy Waltz (3/4)": {"kicks": [0, 6], "snares": [4, 8], "hats": [0, 2, 4, 6, 8, 10]},
    "Brisk Groove": {"kicks": [0, 3, 8, 10], "snares": [4, 12], "hats": [0, 1, 2, 3, 4, 6, 8, 9, 10, 12, 14, 15]},
}


def format_melody_line(melody):
    """Format a 16-step melody array into a compact string using '.' for rests."""
    steps = list(melody or [])[:16]
    while len(steps) < 16:
        steps.append(None)
    return " ".join(str(n) if n else "." for n in steps)


def parse_melody_line(text):
    """Parse a space/comma-separated 16-step melody string ('.' or '-' means rest)."""
    tokens = [t.strip() for t in re.split(r"[\s,]+", text.strip()) if t.strip()]
    out = []
    for tok in tokens[:16]:
        if tok in (".", "-", "_", "rest", "null", "~"):
            out.append(None)
        else:
            out.append(tok)
    while len(out) < 16:
        out.append(None)
    return out


def generate_lofi_melody(chord_name, rng=None):
    """Generate a sparse, melodic 16-step lofi phrase from a chord preset's keys."""
    r = rng or random
    preset = CHORD_PRESETS.get(chord_name) or CHORD_PRESETS["Am9"]
    notes = preset["keys"]
    out = []
    for step in range(16):
        if step in (0, 4, 8, 12) or (step % 2 == 0 and r.random() < 0.42):
            out.append(r.choice(notes))
        else:
            out.append(None)
    return out


def sheet_to_yaml(sheet_data):
    """Serialize a sheet dictionary cleanly to YAML for copying or exporting."""
    clean = {k: v for k, v in sheet_data.items() if not k.startswith("_")}
    return yaml.safe_dump(clean, sort_keys=False, allow_unicode=True)

FALLBACK_SHEET = {
    "id": "sanctuary_dusk",
    "title": "Sanctuary Dusk",
    "artist": "Formicapunk Synth",
    "mood": "ambient",
    "subreddits": ["ambientmusic", "slowliving", "slowweb"],
    "bpm": 74,
    "meter": "4/4",
    "swing": 0.06,
    "cutoff": 820,
    "arp_mode": "up",
    "instruments": {
        "pad": "warm_pad",
        "bass": "sub_sine",
        "keys": "rhodes_ep",
        "melody": "flute_air",
    },
    "volumes": {
        "pad": 50,
        "bass": 100,
        "beat": 100,
        "keys": 100,
        "melody": 100,
    },
    "drums": {"kicks": [0, 6, 10], "snares": [4, 12], "hats": [0, 2, 4, 6, 8, 10, 12, 14]},
    "bars": [
        {
            "name": "Amaj9",
            "bass": "A1",
            "pad": ["A3", "C#4", "E4", "G#4", "B4"],
            "keys": ["E4", "G#4", "B4", "C#5", "E5"],
            "melody": ["E5", None, "C#5", None, "B4", "G#4", None, "E4", None, "A4", "B4", None, "C#5", None, "B4", None],
        },
        {
            "name": "F#m9",
            "bass": "F#1",
            "pad": ["F#3", "A3", "C#4", "E4", "G#4"],
            "keys": ["C#4", "E4", "G#4", "A4", "C#5"],
            "melody": ["C#5", None, "A4", None, "G#4", "E4", None, "C#4", None, "F#4", "G#4", None, "A4", None, "E4", None],
        },
    ],
}

_DEFAULT_INSTRUMENTS = {
    "pad": "warm_pad",
    "bass": "sub_sine",
    "keys": "rhodes_ep",
    "melody": "soft_lead",
}

_DEFAULT_VOLUMES = {
    "pad": 50,
    "bass": 100,
    "beat": 100,
    "keys": 100,
    "melody": 100,
}

_DEFAULTS = {
    "artist": "Custom Sheet",
    "mood": "custom",
    "views": [],
    "subreddits": [],
    "bpm": 96,
    "meter": "4/4",
    "swing": 0.04,
    "cutoff": 950,
    "arp_mode": "up",
}


def load_sheets():
    """Load all valid .yaml/.yml music sheets from ./music_sheets, sorted by filename."""
    SHEETS_DIR.mkdir(parents=True, exist_ok=True)
    paths = sorted(list(SHEETS_DIR.glob("*.yaml")) + list(SHEETS_DIR.glob("*.yml")))
    sheets = []
    for path in paths:
        try:
            data = yaml.safe_load(path.read_text(encoding="utf-8"))
        except Exception:
            continue
        if not isinstance(data, dict) or not data.get("bars"):
            continue
        data.setdefault("id", path.stem)
        data.setdefault("title", path.stem.replace("_", " ").title())
        for key, val in _DEFAULTS.items():
            data.setdefault(key, list(val) if isinstance(val, list) else val)
        inst = data.get("instruments") if isinstance(data.get("instruments"), dict) else {}
        data["instruments"] = {k: inst.get(k, v) for k, v in _DEFAULT_INSTRUMENTS.items()}
        vols = data.get("volumes") if isinstance(data.get("volumes"), dict) else {}
        data["volumes"] = {k: max(0, min(100, int(vols.get(k, v)))) for k, v in _DEFAULT_VOLUMES.items()}
        data["_file"] = path.name
        sheets.append(data)
    return sheets or [FALLBACK_SHEET]


def save_sheet(sheet_data):
    """Save a music sheet dictionary as YAML to ./music_sheets/<slug>.yaml."""
    SHEETS_DIR.mkdir(parents=True, exist_ok=True)
    raw_id = sheet_data.get("id") or sheet_data.get("title") or "custom_sheet"
    slug = re.sub(r"[^a-z0-9_]+", "_", raw_id.lower()).strip("_") or "custom_sheet"
    sheet_data["id"] = slug
    direct = SHEETS_DIR / f"{slug}.yaml"
    if direct.exists():
        target = direct
    else:
        existing = list(SHEETS_DIR.glob("*.yaml")) + list(SHEETS_DIR.glob("*.yml"))
        target = SHEETS_DIR / f"{len(existing) + 1:02d}_{slug}.yaml"
    clean = {k: v for k, v in sheet_data.items() if not k.startswith("_")}
    target.write_text(yaml.safe_dump(clean, sort_keys=False, allow_unicode=True), encoding="utf-8")
    return target
