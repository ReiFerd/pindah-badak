import math
from pathlib import Path
import pygame


#<summary> Path menuju folder assets/sprites tempat hasil render PyCairo (.webp) tersimpan
SPRITES_DIR = Path(__file__).resolve().parent.parent / "assets" / "sprites"


#<summary> Class tombol menu dengan animasi zoom halus saat kursor diarahkan ke tombol
class MenuButton:
    #<summary> Inisialisasi gambar tombol, posisi tengah, dan nama tombol
    def __init__(self, image: pygame.Surface, center_pos: tuple[int, int], name: str):
        self.base_image = image
        self.center_pos = center_pos
        self.name = name
        self.scale = 1.0
        self.rect = self.base_image.get_rect(center=self.center_pos)

    #<summary> Memperbarui animasi skala tombol (membesar saat hover, kembali normal saat dilepas)
    def update(self, dt: float, mouse_pos: tuple[int, int]):
        target_scale = 1.08 if self.rect.collidepoint(mouse_pos) else 1.0
        self.scale += (target_scale - self.scale) * min(1.0, dt * 12.0)

    #<summary> Menggambar tombol ke layar sesuai skala animasinya saat ini
    def draw(self, screen: pygame.Surface):
        scaled_img = pygame.transform.rotozoom(self.base_image, 0, self.scale)
        self.rect = scaled_img.get_rect(center=self.center_pos)
        screen.blit(scaled_img, self.rect)

    #<summary> Mengecek apakah tombol ini diklik kiri oleh mouse
    def is_clicked(self, event: pygame.event.Event) -> bool:
        return (
            event.type == pygame.MOUSEBUTTONDOWN
            and event.button == 1
            and self.rect.collidepoint(event.pos)
        )


#<summary> Class utama yang mengatur seluruh gambar dan animasi di layar Menu Utama
class MenuScene:
    #<summary> Memuat seluruh aset .webp menu dan menentukan posisi awal tiap elemen
    def __init__(self, width: int = 720, height: int = 720):
        self.width = width
        self.height = height
        self.time = 0.0

        # Memuat aset latar, judul, skor, dan dekorasi
        self.bg_sky = self._load_sprite("bg_sky.webp")
        self.title_wood = self._load_sprite("title_wood.webp")
        self.label_highscore = self._load_sprite("label_highscore.webp")
        self.sun_img = self._load_sprite("sun.webp")
        self.cloud_img = self._load_sprite("cloud.webp")
        self.gear_img = self._load_sprite("btn_settings.webp")

        # Font bawaan Pygame untuk angka high_score
        self.score_font = pygame.font.Font(None, 32)

        # Posisi & sudut rotasi matahari dan ikon gear
        self.sun_pos = (625, 95)
        self.sun_angle = 0.0
        self.gear_pos = (48, 48)
        self.gear_angle = 0.0
        self.gear_rect = self.gear_img.get_rect(center=self.gear_pos)

        # Daftar awan yang bergerak melayang secara looping di bagian bawah
        self.clouds = [
            {"x": 110.0, "y": 555.0, "speed": 26.0, "scale": 1.00},
            {"x": 240.0, "y": 605.0, "speed": 18.0, "scale": 0.85},
            {"x": 490.0, "y": 550.0, "speed": 30.0, "scale": 1.05},
            {"x": 610.0, "y": 610.0, "speed": 20.0, "scale": 0.90},
        ]

        # Tiga tombol utama di tengah layar
        self.buttons = [
            MenuButton(self._load_sprite("btn_mulai.webp"), (360, 325), "MULAI"),
            MenuButton(self._load_sprite("btn_pertanyaan.webp"), (360, 398), "PERTANYAAN"),
            MenuButton(self._load_sprite("btn_keluar.webp"), (360, 468), "KELUAR"),
        ]

    #<summary> Helper untuk memuat file sprite .webp dengan transparansi alpha
    def _load_sprite(self, filename: str) -> pygame.Surface:
        return pygame.image.load(str(SPRITES_DIR / filename)).convert_alpha()

    #<summary> Mengembalikan nama tombol jika ada tombol menu yang diklik
    def handle_event(self, event: pygame.event.Event) -> str | None:
        for btn in self.buttons:
            if btn.is_clicked(event):
                return btn.name
        return None

    #<summary> Memperbarui semua animasi menu (matahari, gear, awan, dan hover tombol) tiap frame
    def update(self, dt: float, mouse_pos: tuple[int, int]):
        self.time += dt

        # Matahari berputar pelan terus-menerus
        self.sun_angle = (self.sun_angle - 18.0 * dt) % 360

        # Ikon gear berputar saat kursor berada di atasnya
        if self.gear_rect.collidepoint(mouse_pos):
            self.gear_angle = (self.gear_angle - 90.0 * dt) % 360

        # Awan bergerak dari kiri ke kanan lalu mengulang lagi dari kiri
        for cloud in self.clouds:
            cloud["x"] += cloud["speed"] * dt
            if cloud["x"] > self.width + 110:
                cloud["x"] = -110.0

        # Update animasi hover tiap tombol
        for btn in self.buttons:
            btn.update(dt, mouse_pos)

    #<summary> Menggambar seluruh elemen layar menu dari lapisan paling belakang ke paling depan
    def draw(self, screen: pygame.Surface, high_score: int):
        # 1. Latar langit
        screen.blit(self.bg_sky, (0, 0))

        # 2. Matahari berputar
        rotated_sun = pygame.transform.rotozoom(self.sun_img, self.sun_angle, 1.0)
        screen.blit(rotated_sun, rotated_sun.get_rect(center=self.sun_pos))

        # 3. Awan bergerak
        for cloud in self.clouds:
            scaled_cloud = pygame.transform.rotozoom(self.cloud_img, 0, cloud["scale"])
            screen.blit(scaled_cloud, scaled_cloud.get_rect(center=(int(cloud["x"]), int(cloud["y"]))))

        # 4. Ikon pengaturan (gear)
        rotated_gear = pygame.transform.rotozoom(self.gear_img, self.gear_angle, 1.0)
        self.gear_rect = rotated_gear.get_rect(center=self.gear_pos)
        screen.blit(rotated_gear, self.gear_rect)

        # 5. Papan judul "Pindah Badak!" mengambang naik-turun
        float_y = math.sin(self.time * 2.5) * 6.0
        title_rect = self.title_wood.get_rect(center=(360, int(165 + float_y)))
        screen.blit(self.title_wood, title_rect)

        # 6. Label skor terbaik dan angkanya
        self._draw_highscore(screen, high_score)

        # 7. Tombol MULAI, PERTANYAAN, dan KELUAR
        for btn in self.buttons:
            btn.draw(screen)

    #<summary> Menggambar badge "SKOR TERBAIK:" beserta angka high_score di sebelah kanannya
    def _draw_highscore(self, screen: pygame.Surface, high_score: int):
        badge_rect = self.label_highscore.get_rect(center=(345, 240))
        screen.blit(self.label_highscore, badge_rect)

        score_str = str(high_score)
        shadow_surf = self.score_font.render(score_str, True, (25, 45, 75))
        score_surf = self.score_font.render(score_str, True, (255, 238, 70))

        score_rect = score_surf.get_rect(midleft=(badge_rect.right + 10, badge_rect.centery))
        screen.blit(shadow_surf, (score_rect.x + 2, score_rect.y + 2))
        screen.blit(score_surf, score_rect)
