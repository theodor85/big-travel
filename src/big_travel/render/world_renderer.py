"""Draw active location into the internal 320x240 surface."""

from __future__ import annotations

import pygame

from big_travel import settings
from big_travel.entities.item import Item
from big_travel.entities.player import Player
from big_travel.loading.assets import PlayerSprites
from big_travel.render.camera import Camera
from big_travel.render.item_icons import draw_item_icon
from big_travel.world.location_runtime import LocationRuntime

# Placeholder colors until real tile/sprite art exists.
SKY = (34, 70, 48)
SOLID = (72, 48, 28)
SOLID_EDGE = (40, 26, 14)
TREE_TRUNK = (110, 70, 35)
TREE_TRUNK_EDGE = (70, 42, 18)
TREE_CROWN = (40, 130, 55)
TREE_CROWN_EDGE = (24, 80, 34)
EXIT_DOOR = (160, 100, 40)
EXIT_DOOR_EDGE = (90, 55, 20)
EXIT_KNOB = (230, 200, 80)
PLAYER_BODY = (90, 180, 255)
PLAYER_HEAD = (230, 235, 245)
PLAYER_EYE = (24, 28, 36)
MEDKIT_BOX = (240, 240, 245)
MEDKIT_CROSS = (210, 40, 50)
FOOD_BODY = (70, 170, 70)
FOOD_STEM = (90, 60, 30)
FIRE_LOG = (120, 75, 35)
FIRE_LOG_EDGE = (80, 48, 22)
FIRE_OUTER = (230, 90, 30)
FIRE_INNER = (250, 200, 60)
WATER = (40, 110, 190)
WATER_EDGE = (24, 70, 140)
WATER_SHINE = (110, 180, 230)
FLAX_STEM = (70, 140, 55)
FLAX_HEAD = (210, 185, 70)
FLAX_HEAD_EDGE = (160, 130, 40)

# Optional traveler sprites from AssetLoader.
_player_sprites: PlayerSprites | None = None


def set_player_frames(sprites: PlayerSprites | None) -> None:
    """Give the renderer idle + walk-cycle sprites (or None to use shapes)."""
    global _player_sprites
    _player_sprites = sprites


def render_world(
    surface: pygame.Surface,
    location: LocationRuntime,
    player: Player,
    camera: Camera,
) -> None:
    surface.fill(SKY)

    tile = settings.TILE_SIZE
    cam_x = int(camera.x)
    cam_y = int(camera.y)

    # Visible tile range.
    tx0 = max(0, cam_x // tile)
    ty0 = max(0, cam_y // tile)
    tx1 = min(location.width, (cam_x + camera.view_w) // tile + 1)
    ty1 = min(location.height, (cam_y + camera.view_h) // tile + 1)

    for ty in range(ty0, ty1):
        for tx in range(tx0, tx1):
            if location.is_tree(tx, ty):
                _draw_tree(surface, tx, ty, cam_x, cam_y, tile)
                continue
            if location.is_water(tx, ty):
                _draw_water(surface, tx, ty, cam_x, cam_y, tile)
                continue
            if location.is_flax(tx, ty):
                _draw_flax(surface, tx, ty, cam_x, cam_y, tile)
                continue
            if not location.solid[ty][tx]:
                continue
            rect = pygame.Rect(
                tx * tile - cam_x,
                ty * tile - cam_y,
                tile,
                tile,
            )
            pygame.draw.rect(surface, SOLID, rect)
            pygame.draw.rect(surface, SOLID_EDGE, rect, 1)

    for exit_marker in location.exits:
        _draw_exit(surface, exit_marker.x, exit_marker.y, cam_x, cam_y, tile)

    for item in location.items:
        if item.collected:
            continue
        _draw_item(surface, item, cam_x, cam_y)

    for fire in location.campfires:
        _draw_campfire(surface, fire.tile_x, fire.tile_y, cam_x, cam_y, tile)

    _draw_player(surface, player, cam_x, cam_y)


def _draw_water(
    surface: pygame.Surface,
    tile_x: int,
    tile_y: int,
    cam_x: int,
    cam_y: int,
    tile: int,
) -> None:
    rect = pygame.Rect(
        tile_x * tile - cam_x,
        tile_y * tile - cam_y,
        tile,
        tile,
    )
    pygame.draw.rect(surface, WATER, rect)
    pygame.draw.rect(surface, WATER_EDGE, rect, 1)
    shine = pygame.Rect(rect.left + 3, rect.top + 4, tile - 8, 2)
    pygame.draw.rect(surface, WATER_SHINE, shine)


def _draw_flax(
    surface: pygame.Surface,
    tile_x: int,
    tile_y: int,
    cam_x: int,
    cam_y: int,
    tile: int,
) -> None:
    left = tile_x * tile - cam_x
    top = tile_y * tile - cam_y
    for dx in (4, 8, 12):
        pygame.draw.line(
            surface,
            FLAX_STEM,
            (left + dx, top + tile - 2),
            (left + dx, top + 5),
            1,
        )
        head = pygame.Rect(left + dx - 2, top + 2, 4, 5)
        pygame.draw.ellipse(surface, FLAX_HEAD, head)
        pygame.draw.ellipse(surface, FLAX_HEAD_EDGE, head, 1)


def _draw_tree(
    surface: pygame.Surface,
    tile_x: int,
    tile_y: int,
    cam_x: int,
    cam_y: int,
    tile: int,
) -> None:
    left = tile_x * tile - cam_x
    top = tile_y * tile - cam_y
    trunk = pygame.Rect(left + tile // 2 - 2, top + tile // 2, 4, tile // 2)
    pygame.draw.rect(surface, TREE_TRUNK, trunk)
    pygame.draw.rect(surface, TREE_TRUNK_EDGE, trunk, 1)
    crown = pygame.Rect(left + 1, top + 1, tile - 2, tile // 2 + 2)
    pygame.draw.ellipse(surface, TREE_CROWN, crown)
    pygame.draw.ellipse(surface, TREE_CROWN_EDGE, crown, 1)


def _draw_exit(
    surface: pygame.Surface,
    tile_x: int,
    tile_y: int,
    cam_x: int,
    cam_y: int,
    tile: int,
) -> None:
    rect = pygame.Rect(
        tile_x * tile - cam_x + 2,
        tile_y * tile - cam_y + 1,
        tile - 4,
        tile - 2,
    )
    pygame.draw.rect(surface, EXIT_DOOR, rect, border_radius=1)
    pygame.draw.rect(surface, EXIT_DOOR_EDGE, rect, 1, border_radius=1)
    knob = (rect.right - 4, rect.centery)
    pygame.draw.circle(surface, EXIT_KNOB, knob, 1)


def _draw_campfire(
    surface: pygame.Surface,
    tile_x: int,
    tile_y: int,
    cam_x: int,
    cam_y: int,
    tile: int,
) -> None:
    left = tile_x * tile - cam_x
    top = tile_y * tile - cam_y
    log = pygame.Rect(left + 2, top + tile - 6, tile - 4, 4)
    pygame.draw.ellipse(surface, FIRE_LOG, log)
    pygame.draw.ellipse(surface, FIRE_LOG_EDGE, log, 1)
    flame = pygame.Rect(left + 4, top + 2, tile - 8, tile - 7)
    pygame.draw.ellipse(surface, FIRE_OUTER, flame)
    inner = flame.inflate(-4, -4)
    if inner.width > 0 and inner.height > 0:
        pygame.draw.ellipse(surface, FIRE_INNER, inner)


def _draw_item(
    surface: pygame.Surface,
    item: Item,
    cam_x: int,
    cam_y: int,
) -> None:
    box = pygame.Rect(
        int(item.x) - cam_x,
        int(item.y) - cam_y,
        item.WIDTH,
        item.HEIGHT,
    )
    if item.is_upgrade:
        # Mini hero silhouette (same colors as the player).
        pygame.draw.rect(surface, PLAYER_BODY, box, border_radius=2)
        head_r = 3
        head_cx = box.centerx
        head_cy = box.top + 2
        pygame.draw.circle(surface, PLAYER_HEAD, (head_cx, head_cy), head_r)
        pygame.draw.circle(surface, PLAYER_EYE, (head_cx + 1, head_cy - 1), 1)
        return

    if item.is_storable:
        draw_item_icon(surface, item.item_id, box)
        return

    if item.satiety_amount > 0:
        # Simple green “apple” for food.
        pygame.draw.ellipse(surface, FOOD_BODY, box)
        stem = pygame.Rect(box.centerx - 1, box.top, 2, 3)
        pygame.draw.rect(surface, FOOD_STEM, stem)
        return

    pygame.draw.rect(surface, MEDKIT_BOX, box, border_radius=1)
    # Red cross for medkits (and other healing pickups).
    if item.heal_amount > 0:
        cx, cy = box.centerx, box.centery
        pygame.draw.rect(surface, MEDKIT_CROSS, pygame.Rect(cx - 1, cy - 3, 2, 6))
        pygame.draw.rect(surface, MEDKIT_CROSS, pygame.Rect(cx - 3, cy - 1, 6, 2))


def _draw_player(
    surface: pygame.Surface,
    player: Player,
    cam_x: int,
    cam_y: int,
) -> None:
    if _player_sprites:
        _draw_player_sprite(surface, player, cam_x, cam_y)
        return
    _draw_player_shapes(surface, player, cam_x, cam_y)


def _draw_player_sprite(
    surface: pygame.Surface,
    player: Player,
    cam_x: int,
    cam_y: int,
) -> None:
    assert _player_sprites is not None
    if player.is_walking:
        idx = player.walk_frame % len(_player_sprites.walk)
        frame = _player_sprites.walk[idx]
    else:
        frame = _player_sprites.idle
    if player.facing < 0:
        frame = pygame.transform.flip(frame, True, False)

    # Feet-align inside the player hitbox (sprite may be shorter than HEIGHT).
    dest_x = int(player.x) - cam_x + (player.WIDTH - frame.get_width()) // 2
    dest_y = (
        int(player.y)
        - cam_y
        + (player.HEIGHT - frame.get_height())
        + player.walk_bob_y
    )
    surface.blit(frame, (dest_x, dest_y))


def _draw_player_shapes(
    surface: pygame.Surface,
    player: Player,
    cam_x: int,
    cam_y: int,
) -> None:
    body = pygame.Rect(
        int(player.x) - cam_x,
        int(player.y) - cam_y,
        player.WIDTH,
        player.HEIGHT,
    )
    # Body rectangle + round head + simple facing eye.
    pygame.draw.rect(surface, PLAYER_BODY, body, border_radius=2)

    head_r = 4
    head_cx = body.centerx
    head_cy = body.top + 3
    pygame.draw.circle(surface, PLAYER_HEAD, (head_cx, head_cy), head_r)

    eye_x = head_cx + (2 if player.facing >= 0 else -2)
    eye_y = head_cy - 1
    pygame.draw.circle(surface, PLAYER_EYE, (eye_x, eye_y), 1)
