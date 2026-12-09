
"""Sistem partikel prosedural sederhana untuk game Pindah Badak.

Modul ini membuat dan mengatur partikel saat permainan berjalan.
Partikel hanya berfungsi sebagai efek visual dan tidak memengaruhi fisika,
skor, maupun deteksi tabrakan.
"""

from __future__ import annotations

import math
import random
import pygame


Color = tuple[int, int, int]


class Particle:
    """Satu partikel dengan posisi, kecepatan, gravitasi, dan masa hidup."""

    def __init__(
        self,
        position: tuple[float, float],
        velocity: tuple[float, float],
        color: Color,
        size: float,
        lifetime: float,
        gravity: float = 0.0,
        shape: str = "circle",
        angle: float = 0.0,
        angular_velocity: float = 0.0,
    ):
        self.position = pygame.math.Vector2(position)
        self.velocity = pygame.math.Vector2(velocity)
        self.color = color
        self.size = max(1.0, float(size))
        self.lifetime = max(0.01, float(lifetime))
        self.max_lifetime = self.lifetime
        self.gravity = float(gravity)
        self.shape = shape
        self.angle = float(angle)
        self.angular_velocity = float(angular_velocity)

    @property
    def is_alive(self) -> bool:
        """Menunjukkan apakah partikel masih memiliki sisa masa hidup."""
        return self.lifetime > 0.0

    def update(self, dt: float):
        """Memperbarui gerak dan masa hidup partikel."""
        if dt <= 0.0 or not self.is_alive:
            return

        self.velocity.y += self.gravity * dt
        self.position += self.velocity * dt
        self.angle += self.angular_velocity * dt
        self.lifetime = max(0.0, self.lifetime - dt)

    def draw(self, surface: pygame.Surface):
        """Menggambar partikel dengan transparansi berdasarkan sisa masa hidup."""
        if not self.is_alive:
            return

        progress = self.lifetime / self.max_lifetime
        alpha = max(0, min(255, int(255 * progress)))
        x = int(self.position.x)
        y = int(self.position.y)
        color_with_alpha = (*self.color, alpha)
        current_size = max(1, int(self.size * (0.35 + 0.65 * progress)))

        if self.shape == "spark":
            # Dua garis silang untuk menghasilkan kilauan.
            length = max(2, current_size * 2)
            direction_x = math.cos(self.angle)
            direction_y = math.sin(self.angle)
            perpendicular_x = -direction_y
            perpendicular_y = direction_x

            start_1 = (
                int(x - direction_x * length),
                int(y - direction_y * length),
            )
            end_1 = (
                int(x + direction_x * length),
                int(y + direction_y * length),
            )
            start_2 = (
                int(x - perpendicular_x * length * 0.65),
                int(y - perpendicular_y * length * 0.65),
            )
            end_2 = (
                int(x + perpendicular_x * length * 0.65),
                int(y + perpendicular_y * length * 0.65),
            )

            pygame.draw.line(surface, color_with_alpha, start_1, end_1, 2)
            pygame.draw.line(surface, color_with_alpha, start_2, end_2, 2)

        elif self.shape == "fragment":
            # Berlian kecil yang berputar untuk menggambarkan serpihan.
            radius = current_size
            corners = []

            for index in range(4):
                angle = self.angle + index * (math.pi / 2.0)
                corners.append((
                    int(x + math.cos(angle) * radius),
                    int(y + math.sin(angle) * radius),
                ))

            pygame.draw.polygon(surface, color_with_alpha, corners)

        else:
            # Bentuk default berupa debu lingkaran.
            pygame.draw.circle(
                surface,
                color_with_alpha,
                (x, y),
                current_size,
            )


class ParticleSystem:
    """Membuat, memperbarui, dan menggambar kumpulan partikel."""

    def __init__(self, max_particles: int = 80, seed: int | None = None):
        self.particles: list[Particle] = []
        self.max_particles = max(1, int(max_particles))
        self.random = random.Random(seed)
        self._overlay: pygame.Surface | None = None
        self._overlay_size: tuple[int, int] | None = None

    @property
    def particle_count(self) -> int:
        """Jumlah partikel yang masih aktif."""
        return len(self.particles)

    def _add_particle(self, particle: Particle):
        """Menambahkan partikel sambil menjaga batas jumlah partikel."""
        overflow = len(self.particles) + 1 - self.max_particles

        if overflow > 0:
            del self.particles[:overflow]

        self.particles.append(particle)

    def emit_dust(
        self,
        position: tuple[float, float],
        count: int = 8,
    ):
        """Menghasilkan debu kecil yang menyebar ketika badak mendarat."""
        colors: tuple[Color, ...] = (
            (151, 137, 116),
            (178, 164, 141),
            (205, 190, 164),
        )

        for _ in range(max(0, int(count))):
            self._add_particle(Particle(
                position=position,
                velocity=(
                    self.random.uniform(-105.0, 105.0),
                    self.random.uniform(-125.0, -35.0),
                ),
                color=self.random.choice(colors),
                size=self.random.uniform(2.5, 5.0),
                lifetime=self.random.uniform(0.35, 0.60),
                gravity=155.0,
                shape="circle",
            ))

    def emit_sparkles(
        self,
        position: tuple[float, float],
        count: int = 10,
    ):
        """Menghasilkan kilauan keemasan untuk pendaratan sempurna."""
        colors: tuple[Color, ...] = (
            (255, 221, 75),
            (255, 241, 145),
            (255, 190, 55),
        )

        for _ in range(max(0, int(count))):
            angle = self.random.uniform(0.0, math.tau)
            speed = self.random.uniform(45.0, 125.0)
            velocity = (
                math.cos(angle) * speed,
                math.sin(angle) * speed - 25.0,
            )

            self._add_particle(Particle(
                position=position,
                velocity=velocity,
                color=self.random.choice(colors),
                size=self.random.uniform(2.5, 4.5),
                lifetime=self.random.uniform(0.35, 0.60),
                gravity=45.0,
                shape="spark",
                angle=angle,
                angular_velocity=self.random.uniform(-4.0, 4.0),
            ))

    def emit_fragments(
        self,
        position: tuple[float, float],
        count: int = 8,
    ):
        """Menghasilkan serpihan kecil ketika badak gagal ditumpuk."""
        colors: tuple[Color, ...] = (
            (116, 105, 91),
            (145, 128, 105),
            (173, 155, 128),
        )

        for _ in range(max(0, int(count))):
            self._add_particle(Particle(
                position=position,
                velocity=(
                    self.random.uniform(-135.0, 135.0),
                    self.random.uniform(-145.0, -35.0),
                ),
                color=self.random.choice(colors),
                size=self.random.uniform(2.5, 5.0),
                lifetime=self.random.uniform(0.45, 0.75),
                gravity=360.0,
                shape="fragment",
                angle=self.random.uniform(0.0, math.tau),
                angular_velocity=self.random.uniform(-7.0, 7.0),
            ))

    def update(self, dt: float):
        """Memperbarui semua partikel dan menghapus partikel yang sudah habis."""
        if dt <= 0.0 or not self.particles:
            return

        for particle in self.particles:
            particle.update(dt)

        self.particles = [
            particle for particle in self.particles if particle.is_alive
        ]

    def draw(self, screen: pygame.Surface):
        """Menggambar semua partikel pada satu lapisan transparan."""
        if not self.particles:
            return

        screen_size = screen.get_size()

        if self._overlay is None or self._overlay_size != screen_size:
            self._overlay = pygame.Surface(screen_size, pygame.SRCALPHA)
            self._overlay_size = screen_size

        self._overlay.fill((0, 0, 0, 0))

        for particle in self.particles:
            particle.draw(self._overlay)

        screen.blit(self._overlay, (0, 0))

    def clear(self):
        """Menghapus seluruh partikel aktif, misalnya ketika game di-reset."""
        self.particles.clear()
