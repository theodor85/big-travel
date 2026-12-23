"""Window, timing, and architecture constants."""

from __future__ import annotations

import tomllib
from pathlib import Path

TITLE = "Big Travel"

# Logical frame (before stretch to window).
INTERNAL_WIDTH = 320
INTERNAL_HEIGHT = 240
TILE_SIZE = 16

# Client window; internal surface is stretched to fill.
WINDOW_WIDTH = 960
WINDOW_HEIGHT = 720

FPS = 60
INVENTORY_SLOTS = 3
CRAFT_GRID_SIZE = 9

# Satiety: drain one unit on this interval; full satiety regen 1 HP on the other.
SATIETY_DRAIN_SECONDS = 40.0
SATIETY_FULL_HP_REGEN_SECONDS = 30.0

# Campfire from a dropped log: heal nearby, then spread to one nearest log.
CAMPFIRE_BURN_SECONDS = 40.0
CAMPFIRE_HEAL_SECONDS = 10.0
CAMPFIRE_RADIUS_TILES = 3

# Water tiles: walk-through; lose HP after this many seconds touching water.
WATER_DAMAGE_SECONDS = 10.0
WATER_DAMAGE = 1

# Back-compat aliases used by early main stub.
WIDTH = WINDOW_WIDTH
HEIGHT = WINDOW_HEIGHT

BACKGROUND_COLOR = (24, 28, 36)
ACCENT_COLOR = (90, 180, 255)
TEXT_COLOR = (230, 235, 245)

START_LOCATION_ID = "forest"


def _project_root() -> Path:
    # src/big_travel/settings.py -> project root
    return Path(__file__).resolve().parents[2]


def _load_toml_config() -> dict:
    path = _project_root() / "config.toml"
    if not path.is_file():
        return {}
    with path.open("rb") as f:
        data = tomllib.load(f)
    return data if isinstance(data, dict) else {}


_CONFIG = _load_toml_config()

# From config.toml: 0 = off, 1 = on (no HP loss / satiety spend when on).
USE_CHEATS = int(_CONFIG.get("USE_CHEATS", 0)) != 0
