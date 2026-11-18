"""Disk saves: write / list / read / delete under project saves/."""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

SAVE_VERSION = 1
_TIME_FORMAT = "%Y-%m-%dT%H:%M:%S"
_DISPLAY_FORMAT = "%d.%m.%Y %H:%M"
_FILE_STAMP = "%Y%m%d_%H%M%S"


@dataclass(frozen=True)
class SaveInfo:
    """One save file as shown in the load menu."""

    path: Path
    saved_at: datetime
    location_id: str
    location_name: str

    @property
    def label(self) -> str:
        stamp = self.saved_at.strftime(_DISPLAY_FORMAT)
        name = self.location_name or self.location_id
        return f"{stamp} — {name}"


@dataclass(frozen=True)
class GameSave:
    """Full game state stored in one JSON file."""

    saved_at: datetime
    location_id: str
    location_name: str
    entry_name: str
    player: dict[str, Any]
    session: dict[str, Any]


def saves_dir(project_root: Path) -> Path:
    return project_root / "saves"


def ensure_saves_dir(project_root: Path) -> Path:
    path = saves_dir(project_root)
    path.mkdir(parents=True, exist_ok=True)
    return path


def list_saves(project_root: Path) -> list[SaveInfo]:
    """Newest first. Skips unreadable or foreign files."""
    folder = saves_dir(project_root)
    if not folder.is_dir():
        return []

    infos: list[SaveInfo] = []
    for path in folder.glob("*.json"):
        try:
            raw = _read_json(path)
            saved_at = _parse_saved_at(raw.get("saved_at"))
            infos.append(
                SaveInfo(
                    path=path,
                    saved_at=saved_at,
                    location_id=str(raw.get("location_id", "")),
                    location_name=str(raw.get("location_name", "")),
                )
            )
        except (OSError, ValueError, TypeError, json.JSONDecodeError, KeyError):
            continue

    infos.sort(key=lambda item: item.saved_at, reverse=True)
    return infos


def write_save(
    project_root: Path,
    *,
    location_id: str,
    location_name: str,
    entry_name: str,
    player: dict[str, Any],
    session: dict[str, Any],
    saved_at: datetime | None = None,
) -> SaveInfo:
    """Create a new save file. Never overwrites an existing one."""
    folder = ensure_saves_dir(project_root)
    when = saved_at or datetime.now()
    path = _unique_path(folder, when)
    payload = {
        "version": SAVE_VERSION,
        "saved_at": when.strftime(_TIME_FORMAT),
        "location_id": location_id,
        "location_name": location_name,
        "entry_name": entry_name,
        "player": player,
        "session": session,
    }
    path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return SaveInfo(
        path=path,
        saved_at=when,
        location_id=location_id,
        location_name=location_name,
    )


def read_save(path: Path) -> GameSave:
    raw = _read_json(path)
    if int(raw.get("version", 0)) != SAVE_VERSION:
        raise ValueError(f"unsupported save version in {path}")
    player = raw.get("player")
    session = raw.get("session")
    if not isinstance(player, dict) or not isinstance(session, dict):
        raise ValueError(f"invalid save payload in {path}")
    return GameSave(
        saved_at=_parse_saved_at(raw.get("saved_at")),
        location_id=str(raw["location_id"]),
        location_name=str(raw.get("location_name", "")),
        entry_name=str(raw.get("entry_name", "default")),
        player=player,
        session=session,
    )


def delete_save(path: Path) -> None:
    path.unlink(missing_ok=True)


def _read_json(path: Path) -> dict[str, Any]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"save root must be an object: {path}")
    return data


def _parse_saved_at(value: Any) -> datetime:
    if not isinstance(value, str):
        raise ValueError("missing saved_at")
    return datetime.strptime(value, _TIME_FORMAT)


def _unique_path(folder: Path, when: datetime) -> Path:
    base = f"save_{when.strftime(_FILE_STAMP)}"
    candidate = folder / f"{base}.json"
    if not candidate.exists():
        return candidate
    index = 2
    while True:
        candidate = folder / f"{base}_{index}.json"
        if not candidate.exists():
            return candidate
        index += 1
