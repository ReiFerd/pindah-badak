#<summary> Entitas permainan berbasis Scene Graph: CameraNode, BlockNode, TowerNode, ClawNode, dan CraneNode
from __future__ import annotations
import math
import pygame
from src.scene_graph import SceneNode


#<summary> Node kamera yang memproyeksikan koordinat dunia ke layar serta naik halus mengikuti menara
class CameraNode(SceneNode):
    #<summary> Inisialisasi posisi kamera dan kecepatan interpolasi vertikal
    def __init__(self, smooth_speed: float = 6.0):
        super().__init__(0.0, 0.0, 0.0)
        self.target_y = 0.0
        self.smooth_speed = smooth_speed

    #<summary> Menggeser target kamera ke atas sebesar tinggi blok yang baru mendarat
    def move_up(self, amount: float):
        self.target_y -= amount

    #<summary> Mengatur ulang posisi kamera ke dasar
    def reset(self):
        self.local_pos.update(0.0, 0.0)
        self.target_y = 0.0

    #<summary> Mengonversi koordinat dunia menjadi koordinat layar Pygame
    def world_to_screen(self, world_pos: pygame.math.Vector2) -> pygame.math.Vector2:
        cam_pos = self.get_world_position()
        return pygame.math.Vector2(world_pos.x - cam_pos.x, world_pos.y - cam_pos.y)

    #<summary> Interpolasi halus posisi Y kamera menuju target_y lalu update seluruh child (termasuk crane)
    def update(self, dt: float):
        self.local_pos.y += (self.target_y - self.local_pos.y) * min(1.0, dt * self.smooth_speed)
        super().update(dt)


#<summary> Node objek badak berukuran lebar 180px dengan tinggi proporsional yang bisa diayun, jatuh, dan ditumpuk
class BlockNode(SceneNode):
    #<summary> Inisialisasi sprite badak, identitas spesies, dan properti fisika jatuh
    def __init__(self, rhino_id: str, surface: pygame.Surface, x: float = 0.0, y: float = 0.0):
        super().__init__(x, y, 0.0)
        self.rhino_id = rhino_id
        self.surface = surface
        self.width, self.height = surface.get_size()

        # Gabungkan sprite utama dengan bingkai luar & highlight agar ikut berputar saat meleset
        self._framed_surface = self.surface.copy()
        pygame.draw.rect(
            self._framed_surface, (48, 68, 86), (0, 0, self.width, self.height), 2
        )
        if self.width > 8 and self.height > 8:
            pygame.draw.line(
                self._framed_surface,
                (255, 255, 255),
                (4, 3),
                (self.width - 4, 3),
                2,
            )
            pygame.draw.line(
                self._framed_surface,
                (112, 128, 143),
                (3, self.height - 3),
                (self.width - 3, self.height - 3),
                1,
            )

        # Lapisan visual tambahan untuk memberi kesan ketebalan pada balok.
        # Ukuran surface fisik dan properti collision tetap sama.
        self._backing_surface = pygame.Surface(
            (self.width, self.height), pygame.SRCALPHA
        )
        self._backing_surface.fill((62, 81, 98, 255))
        pygame.draw.rect(
            self._backing_surface,
            (43, 59, 74, 255),
            self._backing_surface.get_rect(),
            3,
            border_radius=5,
        )

        self._shadow_surface = pygame.Surface(
            (self.width, self.height), pygame.SRCALPHA
        )
        self._shadow_surface.fill((24, 39, 54, 75))

        self.velocity_y = 0.0
        self.angular_velocity = 0.0
        self.is_falling = False
        self.has_missed = False

    #<summary> Mendapatkan batas sisi kiri, kanan, atas, dan bawah dalam koordinat dunia
    @property
    def left(self) -> float:
        return self.get_world_position().x - self.width / 2.0

    @property
    def right(self) -> float:
        return self.get_world_position().x + self.width / 2.0

    @property
    def top(self) -> float:
        return self.get_world_position().y - self.height / 2.0

    @property
    def bottom(self) -> float:
        return self.get_world_position().y + self.height / 2.0

    #<summary> Memperbarui fisika jatuh (gravitasi dan rotasi saat meleset)
    def update(self, dt: float):
        if self.is_falling:
            gravity = 1450.0
            self.velocity_y += gravity * dt
            self.local_pos.y += self.velocity_y * dt
            if self.has_missed:
                self.local_angle += self.angular_velocity * dt
        super().update(dt)

    #<summary> Menggambar sprite badak dengan bayangan dan lapisan sisi agar balok terlihat lebih berdimensi
    def draw(self, screen: pygame.Surface, camera: CameraNode):
        world_pos, world_angle = self.get_world_transform()
        screen_pos = camera.world_to_screen(world_pos)

        # Putar seluruh lapisan dengan sudut yang sama agar bingkai dan dekorasi mengikuti objek.
        if abs(world_angle) > 0.5:
            img = pygame.transform.rotozoom(self._framed_surface, -world_angle, 1.0)
            backing = pygame.transform.rotozoom(
                self._backing_surface, -world_angle, 1.0
            )
            shadow = pygame.transform.rotozoom(
                self._shadow_surface, -world_angle, 1.0
            )
        else:
            img = self._framed_surface
            backing = self._backing_surface
            shadow = self._shadow_surface

        rect = img.get_rect(
            center=(int(screen_pos.x), int(screen_pos.y))
        )

        # Bayangan halus dan sisi belakang digeser sedikit ke kanan-bawah.
        shadow_rect = shadow.get_rect(
            center=(rect.centerx + 7, rect.centery + 8)
        )
        backing_rect = backing.get_rect(
            center=(rect.centerx + 4, rect.centery + 5)
        )
        screen.blit(shadow, shadow_rect)
        screen.blit(backing, backing_rect)
        screen.blit(img, rect)

        super().draw(screen, camera)


#<summary> Node menara yang menampung daftar BlockNode yang sudah berhasil ditumpuk serta alas tanah
class TowerNode(SceneNode):
    #<summary> Inisialisasi posisi permukaan tanah dan lebar alas pendaratan
    def __init__(self, ground_y: float = 690.0, screen_width: int = 720):
        super().__init__(0.0, 0.0, 0.0)
        self.ground_y = ground_y
        self.screen_width = screen_width
        self.platform_width = 220
        self.blocks: list[BlockNode] = []

    #<summary> Mengembalikan jumlah badak yang sudah tertumpuk
    @property
    def count(self) -> int:
        return len(self.blocks)

    #<summary> Mengembalikan blok badak paling atas pada menara
    @property
    def top_block(self) -> BlockNode | None:
        return self.blocks[-1] if self.blocks else None

    #<summary> Memindahkan kepemilikan BlockNode ke dalam menara saat berhasil mendarat
    def stack_block(self, block: BlockNode):
        block.is_falling = False
        block.velocity_y = 0.0
        block.local_angle = 0.0
        self.add_child(block)
        self.blocks.append(block)

    #<summary> Mengosongkan tumpukan saat permainan dimulai ulang
    def reset(self):
        for blk in list(self.blocks):
            self.remove_child(blk)
        self.blocks.clear()

    #<summary> Menggambar alas tanah dan seluruh tumpukan badak di dalam menara
    def draw(self, screen: pygame.Surface, camera: CameraNode):
        ground_screen_y = int(camera.world_to_screen(pygame.math.Vector2(0, self.ground_y)).y)

        # Gambar tanah rumput dan landasan awal di dasar menara jika masih terlihat di layar
        if ground_screen_y < screen.get_height() + 60:
            grass_rect = pygame.Rect(0, ground_screen_y, self.screen_width, screen.get_height() - ground_screen_y + 60)
            pygame.draw.rect(screen, (92, 178, 86), grass_rect)
            pygame.draw.rect(screen, (68, 145, 64), (0, ground_screen_y, self.screen_width, 8))

            # Landasan kayu di tengah sebagai penanda area tumpukan pertama
            plat_x = (self.screen_width - self.platform_width) // 2
            plat_rect = pygame.Rect(plat_x, ground_screen_y - 4, self.platform_width, 16)
            pygame.draw.rect(screen, (150, 102, 58), plat_rect, border_radius=4)
            pygame.draw.rect(screen, (95, 62, 32), plat_rect, 2, border_radius=4)

        super().draw(screen, camera)


#<summary> Node capit crane sebagai child dari CraneNode untuk menggenggam dan melepaskan BlockNode
class ClawNode(SceneNode):
    #<summary> Inisialisasi panjang tali dari pivot crane ke posisi capit
    def __init__(self, cable_length: float = 240.0):
        super().__init__(0.0, cable_length, 0.0)
        self.carried_block: BlockNode | None = None

    #<summary> Memasang objek badak ke capit crane sebagai child node
    def attach_block(self, block: BlockNode):
        self.carried_block = block
        # Posisi relatif blok tepat di bawah lengan capit
        block.local_pos.update(0.0, 22.0 + block.height / 2.0)
        block.local_angle = 0.0
        block.is_falling = False
        self.add_child(block)

    #<summary> Melepaskan objek badak dari capit crane dan mengembalikan posisi dunianya
    def release_block(self) -> tuple[BlockNode | None, pygame.math.Vector2]:
        if self.carried_block is None:
            return None, pygame.math.Vector2()

        block = self.carried_block
        world_pos = block.get_world_position()
        self.remove_child(block)
        block.local_angle = 0.0
        self.carried_block = None
        return block, world_pos

    #<summary> Menggambar mekanisme capit crane (menutup saat membawa badak, terbuka saat kosong)
    def draw(self, screen: pygame.Surface, camera: CameraNode):
        # Gambar badak yang dibawa terlebih dahulu agar ujung capit terlihat menggenggam di depannya
        super().draw(screen, camera)

        world_pos = self.get_world_position()
        sp = camera.world_to_screen(world_pos)
        cx, cy = int(sp.x), int(sp.y)

        # Kepala katrol capit
        pygame.draw.circle(screen, (65, 72, 82), (cx, cy), 12)
        pygame.draw.circle(screen, (235, 190, 45), (cx, cy), 6)

        # Lengan capit kiri & kanan
        spread = 36 if self.carried_block is not None else 22
        claw_color = (52, 58, 68)
        left_arm = [(cx - 6, cy + 4), (cx - spread, cy + 20), (cx - spread + 8, cy + 32)]
        right_arm = [(cx + 6, cy + 4), (cx + spread, cy + 20), (cx + spread - 8, cy + 32)]
        pygame.draw.lines(screen, claw_color, False, left_arm, 5)
        pygame.draw.lines(screen, claw_color, False, right_arm, 5)


#<summary> Node crane utama (child dari CameraNode) yang berayun menggunakan rotasi Scene Graph
class CraneNode(SceneNode):
    #<summary> Inisialisasi titik pivot crane di atas layar, panjang tali, dan parameter ayunan
    def __init__(self, screen_width: int = 720, cable_length: float = 240.0):
        # Pivot tetap berada di atas layar, tetapi sedikit lebih rendah agar objek yang dibawa tidak bertumpang tindih dengan HUD.
        super().__init__(screen_width / 2.0, -115.0, 0.0)
        self.time = 0.0
        self.swing_speed = 1.9
        self.max_angle = 36.0

        self.claw = ClawNode(cable_length=cable_length)
        self.add_child(self.claw)

    #<summary> Mengecek apakah crane sedang membawa objek badak
    @property
    def has_block(self) -> bool:
        return self.claw.carried_block is not None

    #<summary> Memasang badak baru ke capit crane
    def load_block(self, block: BlockNode):
        self.claw.attach_block(block)

    #<summary> Melepas badak dari capit crane untuk dijatuhkan
    def drop_block(self) -> tuple[BlockNode | None, pygame.math.Vector2]:
        return self.claw.release_block()

    #<summary> Mengatur kecepatan ayunan agar bisa meningkat secara bertahap seiring skor
    def set_difficulty(self, stacked_count: int):
        self.swing_speed = min(3.4, 1.9 + stacked_count * 0.08)

    #<summary> Memperbarui sudut ayunan pendulum crane dan menjaga blok tetap tegak penuh
    def update(self, dt: float):
        self.time += dt
        self.local_angle = math.sin(self.time * self.swing_speed) * self.max_angle

        # Counter-rotation penuh agar objek badak selalu tegak lurus (0 derajat)
        if self.claw.carried_block is not None:
            self.claw.carried_block.local_angle = -self.local_angle

        super().update(dt)

    #<summary> Menggambar balok penopang atas, tali baja crane, lalu seluruh child (ClawNode & BlockNode)
    def draw(self, screen: pygame.Surface, camera: CameraNode):
        pivot_screen = camera.world_to_screen(self.get_world_position())
        claw_screen = camera.world_to_screen(self.claw.get_world_position())

        # Tali kabel baja dari pivot ke capit
        pygame.draw.line(
            screen,
            (45, 52, 62),
            (int(pivot_screen.x), int(pivot_screen.y)),
            (int(claw_screen.x), int(claw_screen.y)),
            4,
        )

        super().draw(screen, camera)
