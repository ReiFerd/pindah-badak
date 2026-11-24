import math
import random
import cairo
import pygame
from src.graphics.cairo_renderer import CairoRenderer


class ProceduralEnvironment:
    """Procedural vector landscape generator (TNUK & TNAP coastal hills and clouds)."""

    def __init__(self, width: int, height: int, ground_y: int):
        self.width = width
        self.height = height
        self.ground_y = ground_y
        self.bg_surface = self._generate_environment()

    def _generate_environment(self) -> pygame.Surface:
        cairo_surf, ctx = CairoRenderer.create_surface(self.width, self.height)

        # Sky gradient
        sky_pat = cairo.LinearGradient(0, 0, 0, self.ground_y)
        sky_pat.add_color_stop_rgb(0.0, 0.65, 0.85, 0.98)
        sky_pat.add_color_stop_rgb(1.0, 0.88, 0.95, 0.98)
        ctx.set_source(sky_pat)
        ctx.rectangle(0, 0, self.width, self.height)
        ctx.fill()

        # Distant volcano / mountain (Representing Anak Krakatau or Ijen ridge)
        ctx.set_source_rgb(0.55, 0.68, 0.74)
        ctx.move_to(self.width * 0.15, self.ground_y - 20)
        ctx.line_to(self.width * 0.38, self.ground_y - 210)
        ctx.line_to(self.width * 0.44, self.ground_y - 210)
        ctx.line_to(self.width * 0.65, self.ground_y - 20)
        ctx.close_path()
        ctx.fill()

        # Procedural Hills - Layer 1 (Distant forest canopy)
        ctx.set_source_rgb(0.38, 0.62, 0.46)
        ctx.move_to(0, self.ground_y)
        step = 40
        for x in range(0, self.width + step, step):
            y = (self.ground_y - 120) + math.sin(x * 0.012) * 35 + math.cos(x * 0.024) * 20
            ctx.line_to(x, y)
        ctx.line_to(self.width, self.ground_y)
        ctx.close_path()
        ctx.fill()

        # Procedural Hills - Layer 2 (Near tropical rainforest canopy)
        ctx.set_source_rgb(0.24, 0.48, 0.32)
        ctx.move_to(0, self.ground_y)
        for x in range(0, self.width + step, step):
            y = (self.ground_y - 70) + math.sin(x * 0.018 + 1.2) * 25 + math.sin(x * 0.04) * 12
            ctx.line_to(x, y)
        ctx.line_to(self.width, self.ground_y)
        ctx.close_path()
        ctx.fill()

        # Procedural Clouds
        random.seed(42)
        ctx.set_source_rgba(1.0, 1.0, 1.0, 0.65)
        for _ in range(6):
            cx = random.uniform(50, self.width - 50)
            cy = random.uniform(40, 160)
            r = random.uniform(22, 42)
            ctx.arc(cx, cy, r, 0, 2 * math.pi)
            ctx.arc(cx + r * 0.8, cy + 2, r * 0.7, 0, 2 * math.pi)
            ctx.arc(cx - r * 0.8, cy + 4, r * 0.65, 0, 2 * math.pi)
            ctx.fill()

        # Ground / Sanctuary base soil
        ctx.set_source_rgb(0.35, 0.28, 0.22)
        ctx.rectangle(0, self.ground_y, self.width, self.height - self.ground_y)
        ctx.fill()

        # Top grass layer
        ctx.set_source_rgb(0.28, 0.55, 0.25)
        ctx.rectangle(0, self.ground_y, self.width, 14)
        ctx.fill()

        return CairoRenderer.to_pygame_surface(cairo_surf)

    def draw(self, surface: pygame.Surface) -> None:
        surface.blit(self.bg_surface, (0, 0))
