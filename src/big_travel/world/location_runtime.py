"""Runtime state of the single active location."""

from __future__ import annotations

import random
from dataclasses import dataclass
from typing import Any

from big_travel import settings
from big_travel.entities.item import Item
from big_travel.loading.location_parser import LocationData

TREE_DROPS = ("stick", "log")


@dataclass(frozen=True)
class TilePos:
    x: int
    y: int


@dataclass
class Campfire:
    """A burning log: walk-through, timed, remembered in session/saves."""

    tile_x: int
    tile_y: int
    remaining: float


@dataclass(frozen=True)
class ExitMarker:
    """One exit tile on the map, already resolved through binds."""

    x: int
    y: int
    symbol: str
    target_location_id: str
    entry: str


class LocationRuntime:
    """Tiles and markers for the currently loaded location."""

    def __init__(self, data: LocationData) -> None:
        self.data = data
        self.width = data.width
        self.height = data.height
        self.solid: list[list[bool]] = [
            [False] * self.width for _ in range(self.height)
        ]
        self.entries: dict[str, TilePos] = {}
        self.items: list[Item] = []
        self.exits: list[ExitMarker] = []
        self.edge_binds: dict[str, dict[str, Any]] = {
            key: value
            for key, value in data.binds.items()
            if key.startswith("edge.") and isinstance(value, dict)
        }
        # Player-placed walls (session + disk saves); separate from map legend solids.
        self.built_solids: set[tuple[int, int]] = set()
        # Remaining map trees: solid until chopped.
        self.trees: set[tuple[int, int]] = set()
        # Walk-through water tiles from the map legend.
        self.water: set[tuple[int, int]] = set()
        # Walk-through flax plants; harvested tiles become empty.
        self.flax: set[tuple[int, int]] = set()
        self.campfires: list[Campfire] = []
        self._next_drop_id = 1
        self._build_from_data()

    @property
    def pixel_width(self) -> int:
        return self.width * settings.TILE_SIZE

    @property
    def pixel_height(self) -> int:
        return self.height * settings.TILE_SIZE

    def is_solid(self, tx: int, ty: int) -> bool:
        # Outside the map is solid, except on edges that have a transition bind
        # so the player can walk off into the next location.
        if ty < 0:
            return "edge.top" not in self.edge_binds
        if ty >= self.height:
            return "edge.bottom" not in self.edge_binds
        if tx < 0:
            return "edge.left" not in self.edge_binds
        if tx >= self.width:
            return "edge.right" not in self.edge_binds
        return self.solid[ty][tx]

    def is_tree(self, tx: int, ty: int) -> bool:
        """True if a still-standing map tree occupies this tile."""
        return (tx, ty) in self.trees

    def is_water(self, tx: int, ty: int) -> bool:
        """True if this map tile is walk-through water."""
        return (tx, ty) in self.water

    def is_flax(self, tx: int, ty: int) -> bool:
        """True if a still-standing flax plant occupies this tile."""
        return (tx, ty) in self.flax

    def harvest_flax(self, tx: int, ty: int) -> str | None:
        """Pick flax: tile becomes empty, drop a flax ear. Return item id."""
        if not self.is_flax(tx, ty):
            return None
        self.flax.discard((tx, ty))
        self.spawn_dropped_item("flax_ear", tx, ty)
        return "flax_ear"

    def chop_tree(self, tx: int, ty: int) -> str | None:
        """Fell a tree: tile becomes empty, drop stick or log. Return drop id."""
        if not self.is_tree(tx, ty):
            return None
        self.trees.discard((tx, ty))
        self.solid[ty][tx] = False
        drop_id = random.choice(TREE_DROPS)
        self.spawn_dropped_item(drop_id, tx, ty)
        return drop_id

    def can_build_solid(self, tx: int, ty: int) -> bool:
        """True if a player-built wall may be placed on this tile."""
        if tx < 0 or ty < 0 or tx >= self.width or ty >= self.height:
            return False
        if self.solid[ty][tx]:
            return False
        if any(exit_marker.x == tx and exit_marker.y == ty for exit_marker in self.exits):
            return False
        if any(
            (not item.collected)
            and item.tile_x == tx
            and item.tile_y == ty
            for item in self.items
        ):
            return False
        if self.has_campfire(tx, ty):
            return False
        if self.is_flax(tx, ty):
            return False
        return True

    def has_campfire(self, tx: int, ty: int) -> bool:
        """True if a burning campfire occupies this tile."""
        return any(fire.tile_x == tx and fire.tile_y == ty for fire in self.campfires)

    def log_at(self, tx: int, ty: int) -> Item | None:
        """Uncollected log on this tile, or None."""
        for item in self.items:
            if item.collected or item.item_id != "log":
                continue
            if item.tile_x == tx and item.tile_y == ty:
                return item
        return None

    def light_log_at(self, tx: int, ty: int) -> bool:
        """Turn a log on this tile into a campfire. Return False if none."""
        log = self.log_at(tx, ty)
        if log is None:
            return False
        log.collected = True
        self.campfires.append(
            Campfire(tx, ty, remaining=float(settings.CAMPFIRE_BURN_SECONDS))
        )
        return True

    def place_built_solid(self, tx: int, ty: int) -> bool:
        """Mark tile solid and remember it for session/save. Return False if blocked."""
        if not self.can_build_solid(tx, ty):
            return False
        self.solid[ty][tx] = True
        self.built_solids.add((tx, ty))
        return True

    def entry_pixel(self, entry_name: str) -> tuple[float, float]:
        """Top-left pixel position for a named entry spawn."""
        pos = self.entries.get(entry_name)
        if pos is None:
            # Fallback: first known entry, then top-left empty-ish tile.
            if self.entries:
                pos = next(iter(self.entries.values()))
            else:
                pos = TilePos(1, 1)
        return float(pos.x * settings.TILE_SIZE), float(pos.y * settings.TILE_SIZE)

    def spawn_dropped_item(self, item_id: str, tile_x: int, tile_y: int) -> Item:
        """Place a storable item dropped by the player (session-remembered)."""
        drop_id = self._next_drop_id
        self._next_drop_id += 1
        item = Item(item_id, tile_x, tile_y, drop_id=drop_id)
        self.items.append(item)
        return item

    def snapshot(self) -> dict[str, Any]:
        collected = [item.key for item in self.items if item.collected and not item.is_dropped]
        upgrades = [
            item.key for item in self.items if item.collected and item.is_upgrade
        ]
        dropped = [
            {
                "item_id": item.item_id,
                "tile_x": item.tile_x,
                "tile_y": item.tile_y,
                "drop_id": item.drop_id,
            }
            for item in self.items
            if item.is_dropped and not item.collected
        ]
        built = [
            {"tile_x": tx, "tile_y": ty}
            for tx, ty in sorted(self.built_solids)
        ]
        chopped = [
            {"tile_x": tx, "tile_y": ty}
            for tx, ty in self._chopped_tree_tiles()
        ]
        harvested_flax = [
            {"tile_x": tx, "tile_y": ty}
            for tx, ty in self._harvested_flax_tiles()
        ]
        campfires = [
            {
                "tile_x": fire.tile_x,
                "tile_y": fire.tile_y,
                "remaining": fire.remaining,
            }
            for fire in self.campfires
        ]
        return {
            "collected_items": collected,
            "collected_upgrades": upgrades,
            "dropped_items": dropped,
            "built_solids": built,
            "chopped_trees": chopped,
            "harvested_flax": harvested_flax,
            "campfires": campfires,
        }

    def _chopped_tree_tiles(self) -> list[tuple[int, int]]:
        """Map tree tiles that are gone in this runtime (for session snapshots)."""
        chopped: list[tuple[int, int]] = []
        for y, row in enumerate(self.data.rows):
            for x, ch in enumerate(row):
                info = self.data.legend.get(ch)
                if info is None or info.get("kind") != "tree":
                    continue
                if (x, y) not in self.trees:
                    chopped.append((x, y))
        return chopped

    def _harvested_flax_tiles(self) -> list[tuple[int, int]]:
        """Map flax tiles that are gone in this runtime (for session snapshots)."""
        harvested: list[tuple[int, int]] = []
        for y, row in enumerate(self.data.rows):
            for x, ch in enumerate(row):
                info = self.data.legend.get(ch)
                if info is None or info.get("kind") != "flax":
                    continue
                if (x, y) not in self.flax:
                    harvested.append((x, y))
        return harvested

    def apply_snapshot(self, snapshot: dict[str, Any] | None) -> None:
        if not snapshot:
            return
        collected = set(snapshot.get("collected_items") or [])
        for item in self.items:
            if item.key in collected:
                item.collected = True

        max_drop_id = 0
        for raw in snapshot.get("dropped_items") or []:
            if not isinstance(raw, dict):
                continue
            item_id = str(raw.get("item_id", "item"))
            tile_x = int(raw["tile_x"])
            tile_y = int(raw["tile_y"])
            drop_id = int(raw.get("drop_id", self._next_drop_id))
            max_drop_id = max(max_drop_id, drop_id)
            self.items.append(
                Item(item_id, tile_x, tile_y, drop_id=drop_id)
            )
        if max_drop_id >= self._next_drop_id:
            self._next_drop_id = max_drop_id + 1

        for raw in snapshot.get("chopped_trees") or []:
            if not isinstance(raw, dict):
                continue
            tile_x = int(raw["tile_x"])
            tile_y = int(raw["tile_y"])
            if (tile_x, tile_y) not in self.trees:
                continue
            self.trees.discard((tile_x, tile_y))
            self.solid[tile_y][tile_x] = False

        for raw in snapshot.get("harvested_flax") or []:
            if not isinstance(raw, dict):
                continue
            tile_x = int(raw["tile_x"])
            tile_y = int(raw["tile_y"])
            self.flax.discard((tile_x, tile_y))

        for raw in snapshot.get("built_solids") or []:
            if not isinstance(raw, dict):
                continue
            tile_x = int(raw["tile_x"])
            tile_y = int(raw["tile_y"])
            if tile_x < 0 or tile_y < 0 or tile_x >= self.width or tile_y >= self.height:
                continue
            self.solid[tile_y][tile_x] = True
            self.built_solids.add((tile_x, tile_y))

        self.campfires = []
        for raw in snapshot.get("campfires") or []:
            if not isinstance(raw, dict):
                continue
            tile_x = int(raw["tile_x"])
            tile_y = int(raw["tile_y"])
            remaining = float(raw.get("remaining", settings.CAMPFIRE_BURN_SECONDS))
            if tile_x < 0 or tile_y < 0 or tile_x >= self.width or tile_y >= self.height:
                continue
            if remaining <= 0:
                continue
            self.campfires.append(Campfire(tile_x, tile_y, remaining=remaining))

    def _build_from_data(self) -> None:
        for y, row in enumerate(self.data.rows):
            for x, ch in enumerate(row):
                info = self.data.legend.get(ch)
                if info is None:
                    continue
                kind = info.get("kind", "empty")
                if kind == "solid":
                    self.solid[y][x] = True
                elif kind == "tree":
                    self.solid[y][x] = True
                    self.trees.add((x, y))
                elif kind == "water":
                    self.water.add((x, y))
                elif kind == "flax":
                    self.flax.add((x, y))
                elif kind == "spawn":
                    entry = str(info.get("entry", "default"))
                    self.entries[entry] = TilePos(x, y)
                elif kind == "medkit":
                    heal = int(info.get("heal", 1))
                    self.items.append(
                        Item("medkit", x, y, heal_amount=heal)
                    )
                elif kind == "food":
                    satiety = int(info.get("satiety", 1))
                    self.items.append(
                        Item("food", x, y, satiety_amount=satiety)
                    )
                elif kind == "upgrade":
                    self.items.append(
                        Item("upgrade", x, y, is_upgrade=True)
                    )
                elif kind == "item":
                    item_id = str(info.get("id", "item"))
                    heal = int(info.get("heal", 0))
                    satiety = int(info.get("satiety", 0))
                    self.items.append(
                        Item(
                            item_id,
                            x,
                            y,
                            heal_amount=heal,
                            satiety_amount=satiety,
                        )
                    )
                elif kind == "exit":
                    bind = self.data.binds.get(ch)
                    if not isinstance(bind, dict):
                        continue
                    target = str(bind.get("location", ""))
                    if not target:
                        continue
                    entry = str(bind.get("entry", "default"))
                    self.exits.append(
                        ExitMarker(
                            x=x,
                            y=y,
                            symbol=ch,
                            target_location_id=target,
                            entry=entry,
                        )
                    )
