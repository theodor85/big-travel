"""Playable character."""

from __future__ import annotations

from big_travel import settings
from big_travel.entities.inventory import Inventory


class Player:
    # Fits sprite art (~1 tile wide, ~1.5 tiles tall).
    WIDTH = 16
    HEIGHT = 24

    # Walk cycle advances by distance so steps match movement (no slide).
    WALK_PIXELS_PER_FRAME = 6.0

    BASE_MAX_HP = 3
    BASE_MAX_SATIETY = 3

    def __init__(
        self,
        x: float = 0.0,
        y: float = 0.0,
        hp: int | None = None,
        satiety: int | None = None,
    ) -> None:
        self.x = x
        self.y = y
        self.max_hp = self.BASE_MAX_HP
        self.max_satiety = self.BASE_MAX_SATIETY
        self.jump_bonus_tiles = 0
        self.hp = self.max_hp if hp is None else hp
        self.satiety = self.max_satiety if satiety is None else satiety
        self.inventory = Inventory()
        self.vx = 0.0
        self.vy = 0.0
        self.on_ground = False
        self.facing = 1  # 1 right, -1 left
        self.fall_distance = 0.0
        self._satiety_drain_timer = 0.0
        self._full_satiety_regen_timer = 0.0
        self._campfire_regen_timer = 0.0
        self._water_timer = 0.0
        self._walk_distance = 0.0
        self.walk_frame = 0
        self.walk_frame_count = 1  # set from loaded sprites

    def set_walk_frame_count(self, count: int) -> None:
        """How many walk frames the current sprites use."""
        self.walk_frame_count = max(1, count)
        self.walk_frame %= self.walk_frame_count

    def update_animation(self, dt: float) -> None:
        """Advance walk frames from horizontal distance traveled on the ground."""
        moving = abs(self.vx) > 1.0 and self.on_ground
        if not moving:
            self._walk_distance = 0.0
            self.walk_frame = 0
            return
        self._walk_distance += abs(self.vx) * dt
        n = self.walk_frame_count
        while self._walk_distance >= self.WALK_PIXELS_PER_FRAME:
            self._walk_distance -= self.WALK_PIXELS_PER_FRAME
            self.walk_frame = (self.walk_frame + 1) % n

    @property
    def is_walking(self) -> bool:
        return abs(self.vx) > 1.0 and self.on_ground

    @property
    def walk_bob_y(self) -> int:
        """Tiny bob on contact-ish frames (every half-cycle)."""
        if not self.is_walking or self.walk_frame_count < 2:
            return 0
        half = self.walk_frame_count // 2
        if self.walk_frame % half == 0:
            return 1
        return 0

    @property
    def center_x(self) -> float:
        return self.x + self.WIDTH / 2

    @property
    def center_y(self) -> float:
        return self.y + self.HEIGHT / 2

    @property
    def is_alive(self) -> bool:
        return self.hp > 0 and self.satiety > 0

    def place_at_tile_top_left(self, tile_x: float, tile_y: float) -> None:
        """Stand inside the spawn tile, feet near the bottom of the cell."""
        self.x = tile_x + (settings.TILE_SIZE - self.WIDTH) / 2
        self.y = tile_y + (settings.TILE_SIZE - self.HEIGHT)
        self.vx = 0.0
        self.vy = 0.0
        self.fall_distance = 0.0

    def take_damage(self, amount: int) -> None:
        """Lose HP, unless cheats are on."""
        if settings.USE_CHEATS or amount <= 0:
            return
        self.hp = max(0, self.hp - amount)

    def drain_satiety(self, amount: int = 1) -> None:
        """Spend satiety, unless cheats are on."""
        if settings.USE_CHEATS or amount <= 0:
            return
        self.satiety = max(0, self.satiety - amount)

    def heal(self, amount: int) -> None:
        """Add HP, but never above max_hp."""
        if amount <= 0:
            return
        self.hp = min(self.max_hp, self.hp + amount)

    def feed(self, amount: int) -> None:
        """Add satiety, but never above max_satiety."""
        if amount <= 0:
            return
        self.satiety = min(self.max_satiety, self.satiety + amount)

    def restore_full_health(self) -> None:
        self.hp = self.max_hp
        self._water_timer = 0.0

    def restore_full_satiety(self) -> None:
        self.satiety = self.max_satiety
        self._satiety_drain_timer = 0.0
        self._full_satiety_regen_timer = 0.0

    def upgrade_health(self) -> None:
        """Spend a power point: +1 max HP and refill."""
        self.max_hp += 1
        self.hp = self.max_hp

    def upgrade_satiety(self) -> None:
        """Spend a power point: +1 max satiety and refill."""
        self.max_satiety += 1
        self.restore_full_satiety()

    def upgrade_jump(self) -> None:
        """Spend a power point: +1 tile jump and +1 tile safe fall."""
        self.jump_bonus_tiles += 1

    def upgrade_inventory(self) -> None:
        """Spend a power point: +1 inventory slot."""
        self.inventory.expand()

    def to_dict(self) -> dict:
        """Serialize full runtime state for a disk save."""
        return {
            "x": self.x,
            "y": self.y,
            "vx": self.vx,
            "vy": self.vy,
            "hp": self.hp,
            "max_hp": self.max_hp,
            "satiety": self.satiety,
            "max_satiety": self.max_satiety,
            "jump_bonus_tiles": self.jump_bonus_tiles,
            "on_ground": self.on_ground,
            "facing": self.facing,
            "fall_distance": self.fall_distance,
            "satiety_drain_timer": self._satiety_drain_timer,
            "full_satiety_regen_timer": self._full_satiety_regen_timer,
            "water_timer": self._water_timer,
            "inventory": self.inventory.to_dict(),
        }

    def apply_dict(self, data: dict) -> None:
        """Restore full runtime state from a disk save."""
        self.x = float(data["x"])
        self.y = float(data["y"])
        self.vx = float(data.get("vx", 0.0))
        self.vy = float(data.get("vy", 0.0))
        self.max_hp = int(data["max_hp"])
        self.max_satiety = int(data["max_satiety"])
        self.jump_bonus_tiles = int(data.get("jump_bonus_tiles", 0))
        self.hp = int(data["hp"])
        self.satiety = int(data["satiety"])
        self.on_ground = bool(data.get("on_ground", False))
        self.facing = int(data.get("facing", 1))
        self.fall_distance = float(data.get("fall_distance", 0.0))
        self._satiety_drain_timer = float(data.get("satiety_drain_timer", 0.0))
        self._full_satiety_regen_timer = float(
            data.get("full_satiety_regen_timer", 0.0)
        )
        self._water_timer = float(data.get("water_timer", 0.0))
        inv = data.get("inventory")
        if isinstance(inv, dict):
            self.inventory.apply_dict(inv)
        else:
            self.inventory = Inventory()
