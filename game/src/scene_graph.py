
#<summary> Modul base class SceneNode untuk sistem transformasi hirarki (Scene Graph)
from __future__ import annotations
import math
import pygame


#<summary> Node dasar dalam Scene Graph yang menyimpan posisi, rotasi lokal, parent, dan children
class SceneNode:
    #<summary> Inisialisasi transformasi lokal dan daftar child node
    def __init__(self, x: float = 0.0, y: float = 0.0, angle: float = 0.0):
        self.local_pos = pygame.math.Vector2(x, y)
        self.local_angle = angle
        self.parent: SceneNode | None = None
        self.children: list[SceneNode] = []

    #<summary> Menambahkan child node dan mengatur relasi parent-nya
    def add_child(self, child: SceneNode):
        if child.parent is not None:
            child.parent.remove_child(child)
        child.parent = self
        self.children.append(child)

    #<summary> Melepas child node dari parent saat ini
    def remove_child(self, child: SceneNode):
        if child in self.children:
            self.children.remove(child)
            child.parent = None

    #<summary> Menghitung posisi dan rotasi dunia (world transform) secara rekursif dari parent
    def get_world_transform(self) -> tuple[pygame.math.Vector2, float]:
        if self.parent is None:
            return self.local_pos.copy(), self.local_angle

        parent_pos, parent_angle = self.parent.get_world_transform()
        rad = math.radians(parent_angle)
        cos_a = math.cos(rad)
        sin_a = math.sin(rad)

        rotated_x = self.local_pos.x * cos_a - self.local_pos.y * sin_a
        rotated_y = self.local_pos.x * sin_a + self.local_pos.y * cos_a

        world_pos = pygame.math.Vector2(
            parent_pos.x + rotated_x,
            parent_pos.y + rotated_y,
        )
        world_angle = parent_angle + self.local_angle
        return world_pos, world_angle

    #<summary> Helper untuk langsung mengambil posisi dunia node
    def get_world_position(self) -> pygame.math.Vector2:
        pos, _ = self.get_world_transform()
        return pos

    #<summary> Memperbarui logika node ini dan seluruh child-nya secara rekursif
    def update(self, dt: float):
        for child in list(self.children):
            child.update(dt)

    #<summary> Menggambar node ini dan seluruh child-nya ke layar dengan proyeksi kamera
    def draw(self, screen: pygame.Surface, camera: SceneNode):
        for child in self.children:
            child.draw(screen, camera)
