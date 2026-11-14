"""Parse location DSL (.btmap) into LocationData."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass
class LocationData:
    """Pure data for one location (no runtime / no pygame)."""

    id: str
    name: str = ""
    legend: dict[str, dict[str, Any]] = field(default_factory=dict)
    rows: list[str] = field(default_factory=list)
    binds: dict[str, Any] = field(default_factory=dict)

    @property
    def width(self) -> int:
        return len(self.rows[0]) if self.rows else 0

    @property
    def height(self) -> int:
        return len(self.rows)


def parse_location(path: Path) -> LocationData:
    """Load and parse a .btmap file into LocationData."""
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()

    header: dict[str, str] = {}
    legend: dict[str, dict[str, Any]] = {}
    rows: list[str] = []
    binds: dict[str, Any] = {}

    section: str | None = None
    i = 0
    while i < len(lines):
        raw = lines[i]
        line = raw.strip()
        i += 1

        if not line:
            continue

        lower = line.lower()
        if lower == "legend:":
            section = "legend"
            continue
        if lower == "map:":
            section = "map"
            continue
        if lower == "binds:":
            section = "binds"
            continue

        if section is None:
            if ":" in line:
                key, _, value = line.partition(":")
                header[key.strip().lower()] = value.strip()
            continue

        if section == "legend":
            _parse_legend_line(line, legend)
        elif section == "map":
            rows.append(line)
        elif section == "binds":
            _parse_bind_line(line, binds)

    if "id" not in header:
        raise ValueError(f"{path}: missing id")
    if not rows:
        raise ValueError(f"{path}: empty map")
    width = len(rows[0])
    if any(len(r) != width for r in rows):
        raise ValueError(f"{path}: map rows must be the same length")
    _validate_map_symbols(path, rows, legend)

    return LocationData(
        id=header["id"],
        name=header.get("name", header["id"]),
        legend=legend,
        rows=rows,
        binds=binds,
    )


def _validate_map_symbols(
    path: Path,
    rows: list[str],
    legend: dict[str, dict[str, Any]],
) -> None:
    """Fail fast if any map cell uses a symbol missing from the legend."""
    known = set(legend)
    for row_index, row in enumerate(rows):
        for col_index, ch in enumerate(row):
            if ch in known:
                continue
            raise ValueError(
                _unknown_symbol_message(path, row_index, col_index, ch, known)
            )


def _unknown_symbol_message(
    path: Path,
    row_index: int,
    col_index: int,
    ch: str,
    known: set[str],
) -> str:
    row_no = row_index + 1
    col_no = col_index + 1
    msg = (
        f"{path.name}: на карте в строке {row_no}, столбце {col_no} "
        f"стоит символ {ch!r} (U+{ord(ch):04X}), которого нет в легенде. "
        f"Добавь его в legend или замени на символ из легенды."
    )
    hint = _lookalike_hint(ch, known)
    if hint:
        msg += f" {hint}"
    return msg


# Cyrillic letters that look like Latin ones (and the reverse pairs).
_LOOKALIKES: dict[str, str] = {
    "А": "A",
    "В": "B",
    "Е": "E",
    "К": "K",
    "М": "M",
    "Н": "H",
    "О": "O",
    "Р": "P",
    "С": "C",
    "Т": "T",
    "Х": "X",
    "а": "a",
    "е": "e",
    "о": "o",
    "р": "p",
    "с": "c",
    "у": "y",
    "х": "x",
}
_LOOKALIKES.update({latin: cyr for cyr, latin in list(_LOOKALIKES.items())})


def _lookalike_hint(ch: str, known: set[str]) -> str:
    twin = _LOOKALIKES.get(ch)
    if twin is None or twin not in known:
        return ""
    return (
        f"Похоже, это другая раскладка: вместо {ch!r} нужна {twin!r}, "
        f"которая есть в легенде."
    )


def _parse_kv_tokens(tokens: list[str]) -> dict[str, str]:
    params: dict[str, str] = {}
    for token in tokens:
        if "=" not in token:
            continue
        key, _, value = token.partition("=")
        params[key.strip()] = value.strip()
    return params


def _parse_legend_line(line: str, legend: dict[str, dict[str, Any]]) -> None:
    parts = line.split()
    if len(parts) < 2:
        raise ValueError(f"bad legend line: {line!r}")
    symbol = parts[0]
    kind = parts[1]
    params = _parse_kv_tokens(parts[2:])
    entry: dict[str, Any] = {"kind": kind}
    entry.update(params)
    legend[symbol] = entry


def _parse_bind_line(line: str, binds: dict[str, Any]) -> None:
    # Examples:
    #   D -> cave entry=from_meadow
    #   edge.left -> meadow entry=default
    if "->" not in line:
        raise ValueError(f"bad bind line: {line!r}")
    left, _, right = line.partition("->")
    key = left.strip()
    right_parts = right.strip().split()
    if not right_parts:
        raise ValueError(f"bad bind line (no target): {line!r}")
    target = right_parts[0]
    params = _parse_kv_tokens(right_parts[1:])
    binds[key] = {"location": target, **params}


def location_path(assets_root: Path, location_id: str) -> Path:
    return assets_root / "locations" / f"{location_id}.btmap"
