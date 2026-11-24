import math
from typing import List, Optional, Tuple
import pygame


class SceneNode:
    """Hierarchical Scene Graph Node for 2D Computer Graphics transformations."""

    def __init__(self, name: str, offset_x: float = 0.0, offset_y: float = 0.0, rotation: float = 0.0):
        self.name = name
        self.offset_x = offset_x
        self.offset_y = offset_y
        self.rotation = rotation  # in radians
        self.children: List["SceneNode"] = []
        self.parent: Optional["SceneNode"] = None

    def add_child(self, child: "SceneNode") -> None:
        child.parent = self
        self.children.append(child)

    def remove_child(self, child: "SceneNode") -> None:
        if child in self.children:
            child.parent = None
            self.children.remove(child)

    def get_world_transform(self) -> Tuple[float, float, float]:
        """Calculates world (x, y, angle) by cascading down hierarchical transformations."""
        if self.parent is None:
            return self.offset_x, self.offset_y, self.rotation

        parent_x, parent_y, parent_rot = self.parent.get_world_transform()
        cos_rot = math.cos(parent_rot)
        sin_rot = math.sin(parent_rot)

        # Rotate local offset by parent's world orientation
        rotated_x = self.offset_x * cos_rot - self.offset_y * sin_rot
        rotated_y = self.offset_x * sin_rot + self.offset_y * cos_rot

        world_x = parent_x + rotated_x
        world_y = parent_y + rotated_y
        world_rot = parent_rot + self.rotation
        return world_x, world_y, world_rot
