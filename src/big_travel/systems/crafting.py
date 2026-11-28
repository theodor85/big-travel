"""Shapeless crafting: exact ingredient multiset → one result on the grid."""

from __future__ import annotations

from collections import Counter

from big_travel.loading.recipe_parser import Recipe


def find_matching_recipe(
    grid: list[str | None],
    recipes: list[Recipe],
) -> Recipe | None:
    """Return the recipe whose ingredients exactly match non-empty grid cells."""
    present = [item_id for item_id in grid if item_id is not None]
    if not present:
        return None
    bag = Counter(present)
    for recipe in recipes:
        if Counter(recipe.ingredients) == bag:
            return recipe
    return None


def try_craft(grid: list[str | None], recipes: list[Recipe]) -> bool:
    """If grid matches a recipe, clear ingredients and place result. Return True."""
    recipe = find_matching_recipe(grid, recipes)
    if recipe is None:
        return False

    first_index: int | None = None
    for index, item_id in enumerate(grid):
        if item_id is not None:
            if first_index is None:
                first_index = index
            grid[index] = None

    if first_index is None:
        return False
    grid[first_index] = recipe.result
    return True


def return_grid_to_inventory(
    grid: list[str | None],
    inventory_add,
) -> list[str]:
    """Move grid items into inventory via ``inventory_add(item_id) -> bool``.

    Returns item ids that did not fit (caller should drop them in the world).
    Cleared cells become None when accepted or when moved to leftovers.
    """
    leftovers: list[str] = []
    for index, item_id in enumerate(grid):
        if item_id is None:
            continue
        if inventory_add(item_id):
            grid[index] = None
        else:
            leftovers.append(item_id)
            grid[index] = None
    return leftovers
