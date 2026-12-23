"""Per-run memory of visited location state."""

from __future__ import annotations

from typing import Any


class Session:
    """Stores snapshots keyed by location id for the current run."""

    def __init__(self) -> None:
        self._snapshots: dict[str, Any] = {}

    def save_snapshot(self, location_id: str, snapshot: Any) -> None:
        self._snapshots[location_id] = snapshot

    def load_snapshot(self, location_id: str) -> Any | None:
        return self._snapshots.get(location_id)

    def snapshot_items(self) -> list[tuple[str, Any]]:
        """Location id + snapshot pairs (mutable values, for timed world ticks)."""
        return list(self._snapshots.items())

    def export_snapshots(self) -> dict[str, Any]:
        """Copy of all location snapshots (for disk saves)."""
        return {key: value for key, value in self._snapshots.items()}

    def replace_snapshots(self, snapshots: dict[str, Any]) -> None:
        """Replace in-memory session memory (after loading a save)."""
        self._snapshots = dict(snapshots)

    def scrub_after_death(self) -> None:
        """Keep spent upgrades; respawn pickups and clear dropped items everywhere."""
        cleaned: dict[str, Any] = {}
        for location_id, snapshot in self._snapshots.items():
            if not isinstance(snapshot, dict):
                cleaned[location_id] = snapshot
                continue
            upgrades = list(snapshot.get("collected_upgrades") or [])
            cleaned[location_id] = {
                "collected_items": list(upgrades),
                "collected_upgrades": list(upgrades),
                "dropped_items": [],
                # Built walls stay after death (same as until the game is closed / load).
                "built_solids": list(snapshot.get("built_solids") or []),
                # Chopped trees grow back after death (same as map pickups).
                "chopped_trees": [],
                # Harvested flax grows back after death (same as trees).
                "harvested_flax": [],
                "campfires": [],
            }
        self._snapshots = cleaned
