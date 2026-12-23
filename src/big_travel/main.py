"""Entry point and main game loop."""

from __future__ import annotations

import sys
from pathlib import Path

import pygame

from big_travel import settings
from big_travel.entities.player import Player
from big_travel.input.controls import Controls
from big_travel.loading.assets import AssetLoader
from big_travel.loading.location_parser import location_path, parse_location
from big_travel.loading.recipe_parser import load_recipes
from big_travel.render.camera import Camera
from big_travel.render.craft_screen import CraftActionKind, CraftScreen
from big_travel.render.death_screen import render_death_screen
from big_travel.render.display import present, window_to_internal
from big_travel.render.hud import render_hud
from big_travel.render.load_menu import LoadMenu, LoadMenuActionKind
from big_travel.render.message_toast import MessageToast
from big_travel.render.upgrade_screen import render_upgrade_screen
from big_travel.render.world_renderer import render_world, set_player_frames
from big_travel.systems.campfire import try_light_log_ahead, update_campfires
from big_travel.systems.flax import try_harvest_flax
from big_travel.systems.interaction import apply_item_pickups
from big_travel.systems.inventory import drop_item_near_player, try_drop_selected
from big_travel.systems.item_use import try_use_held
from big_travel.systems.physics import update_physics
from big_travel.systems.satiety import update_satiety
from big_travel.systems.water import update_water
from big_travel.systems.upgrade import (
    CHOICE_HEALTH,
    CHOICE_INVENTORY,
    CHOICE_JUMP,
    CHOICE_SATIETY,
    apply_upgrade_choice,
)
from big_travel.world.location_runtime import LocationRuntime
from big_travel.world.saves import read_save, write_save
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

    Medkits/food/storables come back. Already-spent upgrade power points stay gone.
    Inventory items clear; upgraded slot count remains.
    """
    session.scrub_after_death()
    location = _load_location(assets_root, location_id)
    location.apply_snapshot(session.load_snapshot(location_id))
    session.save_snapshot(location.data.id, location.snapshot())
    player.restore_full_health()
    player.restore_full_satiety()
    player.inventory.clear_items()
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


def _save_game(
    project_root: Path,
    session: Session,
    location: LocationRuntime,
    location_id: str,
    entry_name: str,
    player: Player,
) -> None:
    session.save_snapshot(location.data.id, location.snapshot())
    write_save(
        project_root,
        location_id=location_id,
        location_name=location.data.name or location_id,
        entry_name=entry_name,
        player=player.to_dict(),
        session=session.export_snapshots(),
    )


def _load_game(
    assets_root: Path,
    session: Session,
    player: Player,
    save_path: Path,
) -> tuple[LocationRuntime, str, str]:
    game = read_save(save_path)
    session.replace_snapshots(game.session)
    location = _load_location(assets_root, game.location_id)
    # Prefer the snapshot that was written for this room at save time.
    location.apply_snapshot(session.load_snapshot(location.data.id))
    player.apply_dict(game.player)
    return location, game.location_id, game.entry_name


def main() -> int:
    pygame.init()
    try:
        window = pygame.display.set_mode((settings.WINDOW_WIDTH, settings.WINDOW_HEIGHT))
        pygame.display.set_caption(settings.TITLE)
        clock = pygame.time.Clock()
        internal = pygame.Surface((settings.INTERNAL_WIDTH, settings.INTERNAL_HEIGHT))

        project_root = _project_root()
        assets_root = project_root / "assets"
        assets = AssetLoader(assets_root)
        player_sprites = assets.load_player_frames()
        set_player_frames(player_sprites)
        session = Session()
        location_id = settings.START_LOCATION_ID
        entry_name = "west"
        location = _load_location(assets_root, location_id)
        session.save_snapshot(location.data.id, location.snapshot())

        player = Player()
        player.set_walk_frame_count(len(player_sprites.walk))
        _place_player(player, location, entry_name)

        camera = Camera(settings.INTERNAL_WIDTH, settings.INTERNAL_HEIGHT)
        controls = Controls()
        load_menu = LoadMenu(project_root)
        craft_screen = CraftScreen(load_recipes(assets_root))
        messages = MessageToast()
        dead = False
        choosing_upgrade = False

        running = True
        while running:
            dt = clock.tick(settings.FPS) / 1000.0
            continue_after_death = False
            upgrade_choice: str | None = None
            pending_load: Path | None = None

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                    continue

                if load_menu.open:
                    internal_pos = None
                    if event.type in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEMOTION):
                        internal_pos = window_to_internal(
                            event.pos, window.get_size()
                        )
                    elif event.type == pygame.MOUSEWHEEL:
                        internal_pos = window_to_internal(
                            pygame.mouse.get_pos(), window.get_size()
                        )
                    action = load_menu.handle_event(event, internal_pos)
                    if action.kind == LoadMenuActionKind.LOAD and action.path is not None:
                        pending_load = action.path
                    continue

                if craft_screen.open:
                    internal_pos = None
                    if event.type in (
                        pygame.MOUSEBUTTONDOWN,
                        pygame.MOUSEBUTTONUP,
                        pygame.MOUSEMOTION,
                    ):
                        internal_pos = window_to_internal(
                            event.pos, window.get_size()
                        )
                    craft_action = craft_screen.handle_event(
                        event, internal_pos, player.inventory
                    )
                    if craft_action == CraftActionKind.DROP_LEFTOVERS:
                        for item_id in craft_screen.pending_drops:
                            drop_item_near_player(player, location, item_id)
                        craft_screen.pending_drops = []
                    if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                        running = False
                    continue

                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    running = False
                    continue

                playing = not dead and not choosing_upgrade
                if playing and event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_F2:
                        _save_game(
                            project_root,
                            session,
                            location,
                            location_id,
                            entry_name,
                            player,
                        )
                        messages.show("Сохранено")
                        continue
                    if event.key == pygame.K_F3:
                        load_menu.open_menu()
                        continue
                    if event.key == pygame.K_e:
                        craft_screen.open_craft()
                        continue
                    if event.key == pygame.K_q:
                        try_drop_selected(player, location)
                        continue
                    if event.key in (pygame.K_1, pygame.K_KP1):
                        if try_harvest_flax(player, location):
                            session.save_snapshot(
                                location.data.id, location.snapshot()
                            )
                            continue
                        if try_light_log_ahead(player, location):
                            session.save_snapshot(
                                location.data.id, location.snapshot()
                            )
                            continue
                        used = try_use_held(player, location)
                        if used.message:
                            messages.show(used.message)
                        if used.ok:
                            session.save_snapshot(
                                location.data.id, location.snapshot()
                            )
                        continue

                if playing and event.type == pygame.MOUSEWHEEL:
                    # Scroll up → previous slot; scroll down → next.
                    player.inventory.select_delta(-event.y)
                    continue

                if (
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
                    elif event.key in (pygame.K_4, pygame.K_KP4):
                        upgrade_choice = CHOICE_INVENTORY

            if pending_load is not None:
                location, location_id, entry_name = _load_game(
                    assets_root, session, player, pending_load
                )
                dead = False
                choosing_upgrade = False
                craft_screen.open = False

            if load_menu.open or craft_screen.open:
                # World paused while a modal is up.
                pass
            elif dead:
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
                player.update_animation(dt)
                picked = apply_item_pickups(player, location)
                if picked.inventory_full and not messages.visible:
                    messages.show("Нет места")
                if picked.upgrade is not None:
                    # Remember spent power points even if the player dies here.
                    session.save_snapshot(location.data.id, location.snapshot())
                    choosing_upgrade = True
                update_campfires(
                    location, player, session, location_id, dt
                )
                update_water(player, location, dt)
                update_satiety(player, dt)
                transition = check_transition(player, location)
                if transition is not None:
                    location, location_id, entry_name = _apply_transition(
                        assets_root, session, location, player, transition
                    )
                if not player.is_alive:
                    dead = True

            messages.update(dt)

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
                player.inventory,
            )
            if choosing_upgrade:
                render_upgrade_screen(internal)
            if dead:
                render_death_screen(internal)
            messages.render(internal)
            if craft_screen.open:
                mouse_internal = window_to_internal(
                    pygame.mouse.get_pos(), window.get_size()
                )
                craft_screen.render(internal, player.inventory, mouse_internal)
            if load_menu.open:
                load_menu.render(internal)
            present(window, internal)
            pygame.display.flip()
    finally:
        pygame.quit()

    return 0


if __name__ == "__main__":
    sys.exit(main())
