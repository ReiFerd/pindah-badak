
import math
from pathlib import Path
import pygame


SPRITES_DIR = Path(__file__).resolve().parent.parent / "assets" / "sprites"


class MenuButton:
    def __init__(self, image: pygame.Surface, center_pos: tuple[int, int], name: str):
        self.base_image = image
        self.center_pos = center_pos
        self.name = name
        self.scale = 1.0
        self.rect = self.base_image.get_rect(center=self.center_pos)

    def update(self, dt: float, mouse_pos: tuple[int, int]):
        target_scale = 1.08 if self.rect.collidepoint(mouse_pos) else 1.0
        self.scale += (target_scale - self.scale) * min(1.0, dt * 12.0)

    def draw(self, screen: pygame.Surface):
        scaled_img = pygame.transform.rotozoom(self.base_image, 0, self.scale)
        self.rect = scaled_img.get_rect(center=self.center_pos)
        screen.blit(scaled_img, self.rect)

    def is_clicked(self, event: pygame.event.Event) -> bool:
        return (
            event.type == pygame.MOUSEBUTTONDOWN
            and event.button == 1
            and self.rect.collidepoint(event.pos)
        )


class MenuScene:
    def __init__(self, width: int = 720, height: int = 720):
        self.width = width
        self.height = height
        self.time = 0.0

        # Memuat aset menu
        self.bg_sky = self._load_sprite("bg_sky.webp")
        self.title_wood = self._load_sprite("title_wood.webp")
        self.label_highscore = self._load_sprite("label_highscore.webp")
        self.sun_img = self._load_sprite("sun.webp")
        self.cloud_img = self._load_sprite("cloud.webp")
        self.gear_img = self._load_sprite("btn_settings.webp")

        self.score_font = pygame.font.Font(None, 32)
        self.button_font = pygame.font.Font(None, 30)

        # Posisi matahari dan gear
        self.sun_pos = (625, 95)
        self.sun_angle = 0.0
        self.gear_pos = (48, 48)
        self.gear_angle = 0.0
        self.gear_rect = self.gear_img.get_rect(center=self.gear_pos)

        # Awan bergerak
        self.clouds = [
            {"x": 110.0, "y": 555.0, "speed": 26.0, "scale": 1.00},
            {"x": 240.0, "y": 605.0, "speed": 18.0, "scale": 0.85},
            {"x": 490.0, "y": 550.0, "speed": 30.0, "scale": 1.05},
            {"x": 610.0, "y": 610.0, "speed": 20.0, "scale": 0.90},
        ]

        # Tiga tombol utama
        self.buttons = [
            MenuButton(
                self._make_labeled_button("btn_mulai.webp", "CHALLENGE"),
                (360, 325),
                "CHALLENGE",
            ),
            MenuButton(
                self._make_labeled_button("btn_pertanyaan.webp", "TIME ATTACK"),
                (360, 398),
                "TIME_ATTACK",
            ),
            MenuButton(
                self._load_sprite("btn_keluar.webp"),
                (360, 471),
                "KELUAR",
            ),
        ]

    # Memuat sprite
    def _load_sprite(self, filename: str) -> pygame.Surface:
        return pygame.image.load(str(SPRITES_DIR / filename)).convert_alpha()

    # Mengganti tulisan pada aset tombol lama
    def _make_labeled_button(self, filename: str, label: str) -> pygame.Surface:
        button_image = self._load_sprite(filename)
        button_image = button_image.copy()

        background_color = button_image.get_at(
            (18, button_image.get_height() // 2)
        )

        inner_rect = button_image.get_rect().inflate(-24, -16)
        pygame.draw.rect(button_image, background_color, inner_rect)

        label_surface = self.button_font.render(
            label, True, (92, 55, 8)
        )
        label_rect = label_surface.get_rect(
            center=button_image.get_rect().center
        )
        button_image.blit(label_surface, label_rect)

        return button_image

    # Mengembalikan aksi tombol yang diklik
    def handle_event(self, event: pygame.event.Event) -> str | None:
        for button in self.buttons:
            if button.is_clicked(event):
                return button.name

        return None

    # Memperbarui animasi menu
    def update(self, dt: float, mouse_pos: tuple[int, int]):
        self.time += dt

        self.sun_angle = (self.sun_angle - 18.0 * dt) % 360

        if self.gear_rect.collidepoint(mouse_pos):
            self.gear_angle = (self.gear_angle - 90.0 * dt) % 360

        for cloud in self.clouds:
            cloud["x"] += cloud["speed"] * dt
            if cloud["x"] > self.width + 110:
                cloud["x"] = -110.0

        for button in self.buttons:
            button.update(dt, mouse_pos)

    # Menggambar seluruh menu
    def draw(self, screen: pygame.Surface, high_score: int):
        screen.blit(self.bg_sky, (0, 0))

        rotated_sun = pygame.transform.rotozoom(
            self.sun_img, self.sun_angle, 1.0
        )
        screen.blit(rotated_sun, rotated_sun.get_rect(center=self.sun_pos))

        for cloud in self.clouds:
            scaled_cloud = pygame.transform.rotozoom(
                self.cloud_img, 0, cloud["scale"]
            )
            screen.blit(
                scaled_cloud,
                scaled_cloud.get_rect(
                    center=(int(cloud["x"]), int(cloud["y"]))
                ),
            )

        rotated_gear = pygame.transform.rotozoom(
            self.gear_img, self.gear_angle, 1.0
        )
        self.gear_rect = rotated_gear.get_rect(center=self.gear_pos)
        screen.blit(rotated_gear, self.gear_rect)

        float_y = math.sin(self.time * 2.5) * 6.0
        title_rect = self.title_wood.get_rect(
            center=(360, int(165 + float_y))
        )
        screen.blit(self.title_wood, title_rect)

        self._draw_highscore(screen, high_score)

        for button in self.buttons:
            button.draw(screen)

    # Menggambar skor terbaik
    def _draw_highscore(self, screen: pygame.Surface, high_score: int):
        badge_rect = self.label_highscore.get_rect(center=(345, 240))
        screen.blit(self.label_highscore, badge_rect)

        score_str = str(high_score)
        shadow_surf = self.score_font.render(
            score_str, True, (25, 45, 75)
        )
        score_surf = self.score_font.render(
            score_str, True, (255, 238, 70)
        )

        score_rect = score_surf.get_rect(
            midleft=(badge_rect.right + 10, badge_rect.centery)
        )

        screen.blit(shadow_surf, (score_rect.x + 2, score_rect.y + 2))
        screen.blit(score_surf, score_rect)
