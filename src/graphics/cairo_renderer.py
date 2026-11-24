import array
import math
import cairo
import pygame


class CairoRenderer:
    """Utility class providing Pycairo vector rendering converted to Pygame Surfaces."""

    @staticmethod
    def create_surface(width: int, height: int):
        cairo_surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, width, height)
        cairo_ctx = cairo.Context(cairo_surface)
        return cairo_surface, cairo_ctx

    @staticmethod
    def to_pygame_surface(cairo_surface: cairo.ImageSurface) -> pygame.Surface:
        cairo_surface.flush()
        width = cairo_surface.get_width()
        height = cairo_surface.get_height()
        raw_data = cairo_surface.get_data()
        return pygame.image.frombuffer(raw_data, (width, height), "ARGB")

    @classmethod
    def render_rhino_surface(cls, width: int, height: int) -> pygame.Surface:
        """Procedurally render a stylized rhino crate/unit using Pycairo."""
        cairo_surf, ctx = cls.create_surface(width, height)

        # Body base (rounded container shape)
        ctx.set_source_rgb(0.48, 0.52, 0.55)
        ctx.rectangle(10, 8, width - 20, height - 16)
        ctx.fill()

        # Outline & armor plates
        ctx.set_source_rgb(0.28, 0.32, 0.35)
        ctx.set_line_width(3.0)
        ctx.rectangle(10, 8, width - 20, height - 16)
        ctx.stroke()

        # Plate segmentation lines (characteristic fold lines of Javan Rhinoceros)
        ctx.set_line_width(2.0)
        ctx.move_to(width * 0.45, 8)
        ctx.line_to(width * 0.40, height - 8)
        ctx.stroke()

        ctx.move_to(width * 0.70, 8)
        ctx.line_to(width * 0.65, height - 8)
        ctx.stroke()

        # Horn (single small horn characteristic of Rhinoceros sondaicus)
        ctx.set_source_rgb(0.85, 0.80, 0.68)
        ctx.move_to(width - 15, height * 0.35)
        ctx.line_to(width - 2, height * 0.28)
        ctx.line_to(width - 12, height * 0.50)
        ctx.close_path()
        ctx.fill_preserve()
        ctx.set_source_rgb(0.3, 0.25, 0.2)
        ctx.set_line_width(1.5)
        ctx.stroke()

        # Rhino eye
        ctx.set_source_rgb(0.1, 0.1, 0.1)
        ctx.arc(width - 24, height * 0.35, 2.5, 0, 2 * math.pi)
        ctx.fill()

        # Ears
        ctx.set_source_rgb(0.42, 0.46, 0.49)
        ctx.move_to(width - 32, 8)
        ctx.line_to(width - 30, 2)
        ctx.line_to(width - 26, 8)
        ctx.close_path()
        ctx.fill()

        # Reinforced transport crate corners
        ctx.set_source_rgb(0.7, 0.45, 0.15)
        ctx.rectangle(10, 8, 8, 8)
        ctx.rectangle(width - 18, 8, 8, 8)
        ctx.rectangle(10, height - 16, 8, 8)
        ctx.rectangle(width - 18, height - 16, 8, 8)
        ctx.fill()

        return cls.to_pygame_surface(cairo_surf)

    @classmethod
    def render_claw_surface(cls, width: int = 60, height: int = 40) -> pygame.Surface:
        """Render mechanical transport claw using Pycairo."""
        cairo_surf, ctx = cls.create_surface(width, height)

        # Center mount
        ctx.set_source_rgb(0.25, 0.25, 0.28)
        ctx.rectangle(width // 2 - 8, 0, 16, 12)
        ctx.fill()

        # Left prong
        ctx.set_line_width(4.0)
        ctx.set_source_rgb(0.35, 0.38, 0.42)
        ctx.move_to(width // 2 - 6, 10)
        ctx.line_to(8, 20)
        ctx.line_to(12, height - 4)
        ctx.stroke()

        # Right prong
        ctx.move_to(width // 2 + 6, 10)
        ctx.line_to(width - 8, 20)
        ctx.line_to(width - 12, height - 4)
        ctx.stroke()

        return cls.to_pygame_surface(cairo_surf)
