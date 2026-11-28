"""Parse crafting recipe DSL (.btrecipe) into Recipe data."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Recipe:
    """Shapeless recipe: exact multiset of ingredients → one result item."""

    id: str
    name: str = ""
    ingredients: tuple[str, ...] = ()
    result: str = ""


def recipes_dir(assets_root: Path) -> Path:
    return assets_root / "recipes"


def parse_recipe(path: Path) -> Recipe:
    """Load and parse one .btrecipe file."""
    text = path.read_text(encoding="utf-8")
    header: dict[str, str] = {}
    ingredients: list[str] = []
    section: str | None = None

    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue

        lower = line.lower()
        if lower == "ingredients:":
            section = "ingredients"
            continue

        # Header keys (`id:`, `result:`, …) are allowed before or after ingredients.
        if ":" in line and not line.lower().startswith("ingredients"):
            key, _, value = line.partition(":")
            key_l = key.strip().lower()
            if key_l and " " not in key_l:
                header[key_l] = value.strip()
                section = None
                continue

        if section is None:
            continue

        if section == "ingredients":
            ingredients.extend(_parse_ingredient_line(line))

    recipe_id = header.get("id", "").strip()
    result = header.get("result", "").strip()
    if not recipe_id:
        raise ValueError(f"{path}: missing id")
    if not result:
        raise ValueError(f"{path}: missing result")
    if not ingredients:
        raise ValueError(f"{path}: empty ingredients")

    return Recipe(
        id=recipe_id,
        name=header.get("name", "").strip(),
        ingredients=tuple(ingredients),
        result=result,
    )


def load_recipes(assets_root: Path) -> list[Recipe]:
    """Parse every *.btrecipe under assets/recipes/ (sorted by filename)."""
    folder = recipes_dir(assets_root)
    if not folder.is_dir():
        return []
    recipes: list[Recipe] = []
    for path in sorted(folder.glob("*.btrecipe")):
        recipes.append(parse_recipe(path))
    return recipes


def _parse_ingredient_line(line: str) -> list[str]:
    """`stick` or `stone 2` → list of item ids (repeated by count)."""
    parts = line.split()
    if not parts:
        return []
    item_id = parts[0]
    count = 1
    if len(parts) >= 2:
        try:
            count = int(parts[1])
        except ValueError as exc:
            raise ValueError(f"bad ingredient count in: {line!r}") from exc
    if count < 1:
        raise ValueError(f"ingredient count must be >= 1: {line!r}")
    return [item_id] * count
