from typing import Tuple
import pygame
from src.config import MAX_OFFSET_RATIO, RHINO_HEIGHT, RHINO_WIDTH
from src.graphics.cairo_renderer import CairoRenderer


class RhinoUnit:
    """Individual Rhino transport block unit."""

    rhino_surface = None

    def __init__(self, x: float, y: float, width: int = RHINO_WIDTH, height: int = RHINO_HEIGHT):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.vy = 0.0
        self.is_falling = False
        self.is_stacked = False

        if RhinoUnit.rhino_surface is None:
            RhinoUnit.rhino_surface = CairoRenderer.render_rhino_surface(self.width, self.height)

    @property
    def center_x(self) -> float:
        return self.x + self.width / 2.0

    @property
    def top_y(self) -> float:
        return self.y

    @property
    def bottom_y(self) -> float:
        return self.y + self.height

    def update(self, dt: float, gravity: float) -> None:
        if self.is_falling:
            self.vy += gravity * dt
            self.y += self.vy * dt

    def check_alignment(self, support_center_x: float, support_width: float) -> Tuple[bool, float]:
        """
        Verify alignment with lower base/platform.
        Fails if center offset exceeds MAX_OFFSET_RATIO (49%) of support width.
        """
        offset = abs(self.center_x - support_center_x)
        max_allowed_offset = support_width * MAX_OFFSET_RATIO
        is_safe = offset <= max_allowed_offset
        return is_safe, offset

    def draw(self, surface: pygame.Surface) -> None:
        surface.blit(RhinoUnit.rhino_surface, (int(self.x), int(self.y)))
