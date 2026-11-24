import math
import pygame
from src.config import CRANE_PIVOT_X, CRANE_PIVOT_Y, MAX_SWING_ANGLE, ROPE_LENGTH, SWING_SPEED
from src.graphics.cairo_renderer import CairoRenderer
from src.graphics.scene_graph import SceneNode


class Crane:
    """Crane apparatus using Scene Graph hierarchy (Pivot -> Cable -> Claw -> Unit)."""

    def __init__(self):
        # Scene Graph structure
        self.pivot_node = SceneNode("CranePivot", CRANE_PIVOT_X, CRANE_PIVOT_Y, 0.0)
        self.rope_node = SceneNode("RopeEnd", 0.0, ROPE_LENGTH, 0.0)
        self.claw_node = SceneNode("Claw", 0.0, 12.0, 0.0)
        self.rhino_node = SceneNode("RhinoAttachment", 0.0, 22.0, 0.0)

        self.pivot_node.add_child(self.rope_node)
        self.rope_node.add_child(self.claw_node)
        self.claw_node.add_child(self.rhino_node)

        self.timer = 0.0
        self.claw_surf = CairoRenderer.render_claw_surface(56, 36)

    def update(self, dt: float) -> None:
        self.timer += dt * SWING_SPEED
        # Harmonic swinging pendulum motion
        swing_angle = math.sin(self.timer) * MAX_SWING_ANGLE
        self.pivot_node.rotation = swing_angle

    def get_rhino_spawn_position(self, rhino_width: int, rhino_height: int):
        world_x, world_y, _ = self.rhino_node.get_world_transform()
        return world_x - rhino_width / 2.0, world_y

    def draw(self, surface: pygame.Surface) -> None:
        pivot_x, pivot_y, _ = self.pivot_node.get_world_transform()
        rope_x, rope_y, _ = self.rope_node.get_world_transform()
        claw_x, claw_y, _ = self.claw_node.get_world_transform()

        # Draw structural top bar
        pygame.draw.line(surface, (80, 85, 90), (pivot_x - 140, pivot_y), (pivot_x + 140, pivot_y), 8)
        pygame.draw.circle(surface, (50, 50, 55), (int(pivot_x), int(pivot_y)), 9)

        # Draw swinging cable
        pygame.draw.line(surface, (60, 60, 60), (pivot_x, pivot_y), (rope_x, rope_y), 3)

        # Draw claw
        claw_rect = self.claw_surf.get_rect(center=(int(claw_x), int(claw_y)))
        surface.blit(self.claw_surf, claw_rect)
