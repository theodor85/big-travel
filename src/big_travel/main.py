"""Entry point and main game loop."""

from __future__ import annotations

import sys
from pathlib import Path

import pygame

from big_travel import settings
from big_travel.entities.player import Player
from big_travel.input.controls import Controls
from big_travel.loading.location_parser import location_path, parse_location
from big_travel.render.camera import Camera
from big_travel.render.death_screen import render_death_screen
from big_travel.render.display import present
from big_travel.render.hud import render_hud
from big_travel.render.upgrade_screen import render_upgrade_screen
from big_travel.render.world_renderer import render_world
from big_travel.systems.interaction import apply_item_pickups
from big_travel.systems.physics import update_physics
from big_travel.systems.satiety import update_satiety
from big_travel.systems.upgrade import (
    CHOICE_HEALTH,
    CHOICE_JUMP,
    CHOICE_SATIETY,
    apply_upgrade_choice,
)
from big_travel.world.location_runtime import LocationRuntime
from big_travel.world.session import Session
from big_travel.world.transitions import TransitionRequest, check_transition


def _project_root() -> Path:
    # src/big_travel/main.py -> project root
    return Path(__file__).resolve().parents[2]


def _load_location(assets_root: Path, location_id: str) -> LocationRuntime:
    data = parse_location(location_path(assets_root, location_id))
    return LocationRuntime(data)


def _place_player(player: Player, location: LocationRuntime, entry: str) -> None:
    spawn_x, spawn_y = location.entry_pixel(entry)
    player.place_at_tile_top_left(spawn_x, spawn_y)


def _restart_level(
    assets_root: Path,
    session: Session,
    location_id: str,
    entry: str,
    player: Player,
) -> LocationRuntime:
    """Full reload of the current location; player at entry with full HP/satiety.

    Medkits/food come back. Already-spent upgrade power points stay gone.
    """
    previous = session.load_snapshot(location_id) or {}
    kept_upgrades = set(previous.get("collected_items") or [])

    location = _load_location(assets_root, location_id)
    for item in location.items:
        if item.is_upgrade and item.key in kept_upgrades:
            item.collected = True
    session.save_snapshot(location.data.id, location.snapshot())
    player.restore_full_health()
    player.restore_full_satiety()
    _place_player(player, location, entry)
    return location


def _apply_transition(
    assets_root: Path,
    session: Session,
    current: LocationRuntime,
    player: Player,
    request: TransitionRequest,
) -> tuple[LocationRuntime, str, str]:
    """Snapshot current room, fully load target, restore session snapshot, place player."""
    session.save_snapshot(current.data.id, current.snapshot())
    location = _load_location(assets_root, request.target_location_id)
    location.apply_snapshot(session.load_snapshot(location.data.id))
    _place_player(player, location, request.entry)
    return location, location.data.id, request.entry


def main() -> int:
    pygame.init()
    try:
        window = pygame.display.set_mode((settings.WINDOW_WIDTH, settings.WINDOW_HEIGHT))
        pygame.display.set_caption(settings.TITLE)
        clock = pygame.time.Clock()
        internal = pygame.Surface((settings.INTERNAL_WIDTH, settings.INTERNAL_HEIGHT))

        assets_root = _project_root() / "assets"
        session = Session()
        location_id = settings.START_LOCATION_ID
        entry_name = "west"
        location = _load_location(assets_root, location_id)
        session.save_snapshot(location.data.id, location.snapshot())

        player = Player()
        _place_player(player, location, entry_name)

        camera = Camera(settings.INTERNAL_WIDTH, settings.INTERNAL_HEIGHT)
        controls = Controls()
        dead = False
        choosing_upgrade = False

        running = True
        while running:
            dt = clock.tick(settings.FPS) / 1000.0
            continue_after_death = False
            upgrade_choice: str | None = None
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    running = False
                elif (
                    dead
                    and event.type == pygame.KEYDOWN
                    and event.key in (pygame.K_RETURN, pygame.K_KP_ENTER)
                ):
                    continue_after_death = True
                elif choosing_upgrade and event.type == pygame.KEYDOWN:
                    if event.key in (pygame.K_1, pygame.K_KP1):
                        upgrade_choice = CHOICE_HEALTH
                    elif event.key in (pygame.K_2, pygame.K_KP2):
                        upgrade_choice = CHOICE_SATIETY
                    elif event.key in (pygame.K_3, pygame.K_KP3):
                        upgrade_choice = CHOICE_JUMP

            if dead:
                if continue_after_death:
                    location = _restart_level(
                        assets_root, session, location_id, entry_name, player
                    )
                    dead = False
            elif choosing_upgrade:
                if upgrade_choice is not None:
                    apply_upgrade_choice(player, upgrade_choice)
                    choosing_upgrade = False
            else:
                intent = controls.poll()
                update_physics(player, location, intent, dt)
                picked = apply_item_pickups(player, location)
                if picked is not None and picked.is_upgrade:
                    # Remember spent power points even if the player dies here.
                    session.save_snapshot(location.data.id, location.snapshot())
                    choosing_upgrade = True
                update_satiety(player, dt)
                transition = check_transition(player, location)
                if transition is not None:
                    location, location_id, entry_name = _apply_transition(
                        assets_root, session, location, player, transition
                    )
                if not player.is_alive:
                    dead = True

            camera.follow(
                player.center_x,
                player.center_y,
                location.pixel_width,
                location.pixel_height,
            )

            render_world(internal, location, player, camera)
            render_hud(
                internal,
                player.hp,
                player.max_hp,
                player.satiety,
                player.max_satiety,
            )
            if choosing_upgrade:
                render_upgrade_screen(internal)
            if dead:
                render_death_screen(internal)
            present(window, internal)
            pygame.display.flip()
    finally:
        pygame.quit()

    return 0


if __name__ == "__main__":
    sys.exit(main())
