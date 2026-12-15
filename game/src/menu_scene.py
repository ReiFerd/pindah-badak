import math
from pathlib import Path
import pygame


#<summary> Path menuju folder assets/sprites tempat hasil render PyCairo (.png) tersimpan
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
    #<summary> Memuat seluruh aset .png menu dan menentukan posisi awal tiap elemen
    def __init__(
        self,
        width: int = 720,
        height: int = 720,
        is_muted: bool = False,
        session_time_limit: float = 300.0,
        quiz_time_limit: float = 30.0,
        max_mistakes: int = 3,
    ):
        self.width = width
        self.height = height
        self.time = 0.0

        # Memuat aset latar, judul, badge skor terbaik, dan dekorasi
        self.bg_sky = self._load_sprite("bg_sky.png")
        self.title_wood = self._load_sprite("title_wood.png")
        self.label_highscore = self._load_sprite("label_highscore.png")
        self.sun_img = self._load_sprite("sun.png")
        self.cloud_img = self._load_sprite("cloud.png")
        self.gear_img = self._load_sprite("btn_settings.png")

        # Memuat 4 aset pohon prosedural L-System (2 pohon belakang skala penuh, 2 pohon depan sedikit lebih kecil)
        self.tree_1 = self._load_sprite("tree_1.png")
        self.tree_2 = pygame.transform.rotozoom(self._load_sprite("tree_2.png"), 0, 0.88)
        self.tree_3 = pygame.transform.rotozoom(self._load_sprite("tree_3.png"), 0, 0.88)
        self.tree_4 = self._load_sprite("tree_4.png")

        # Font bawaan Pygame untuk skor dinamis dan teks popup
        self.score_font = pygame.font.Font(None, 28)
        self.popup_title_font = pygame.font.Font(None, 36)
        self.popup_head_font = pygame.font.Font(None, 26)
        self.popup_body_font = pygame.font.Font(None, 23)

        # State pengaturan permainan yang dapat diakses dari main.py
        self.settings_open = False
        self.credit_open = False
        self.is_muted = is_muted
        self.session_time_limit = float(max(1, int(session_time_limit)))
        self.quiz_time_limit = float(max(1, int(quiz_time_limit)))
        self.max_mistakes = max(1, int(max_mistakes))

        # State input teks aktif di dalam popup pengaturan
        self.active_field: str | None = None
        self.input_buffer = ""
        self._cursor_is_ibeam = False

        # Area (Rect) elemen UI popup pengaturan bertema batu
        self.popup_rect = pygame.Rect(150, 145, 420, 430)
        self.close_btn_rect = pygame.Rect(self.popup_rect.right - 44, self.popup_rect.top + 14, 30, 30)
        self.done_btn_rect = pygame.Rect(self.popup_rect.centerx - 65, self.popup_rect.bottom - 52, 130, 36)
        self.mute_checkbox_rect = pygame.Rect(182, 222, 24, 24)
        self.mute_row_rect = pygame.Rect(182, 218, 220, 32)

        self.input_rects = {
            "session_time": pygame.Rect(446, 306, 94, 32),
            "max_mistakes": pygame.Rect(446, 404, 94, 32),
            "quiz_time": pygame.Rect(446, 448, 94, 32),
        }

        # Area (Rect) elemen UI popup kredit biru tua solid tanpa outline
        self.credit_popup_rect = pygame.Rect(110, 130, 500, 460)
        self.credit_close_btn_rect = pygame.Rect(
            self.credit_popup_rect.right - 44, self.credit_popup_rect.top + 14, 30, 30
        )
        self.credit_done_btn_rect = pygame.Rect(
            self.credit_popup_rect.centerx - 65, self.credit_popup_rect.bottom - 54, 130, 36
        )

        # Posisi & sudut rotasi matahari dan ikon gear
        self.sun_pos = (625, 95)
        self.sun_angle = 0.0
        self.gear_pos = (48, 48)
        self.gear_angle = 0.0
        self.gear_rect = self.gear_img.get_rect(center=self.gear_pos)

        # Daftar awan bergerak di bawah papan judul (y ~ 157) dan di bawah matahari (y ~ 165)
        self.clouds = [
            {"x": 95.0, "y": 195.0, "speed": 18.0, "scale": 0.80},
            {"x": 250.0, "y": 182.0, "speed": 24.0, "scale": 0.90},
            {"x": 430.0, "y": 200.0, "speed": 16.0, "scale": 0.85},
            {"x": 610.0, "y": 186.0, "speed": 26.0, "scale": 0.92},
        ]

        # Susunan vertikal tombol menu dengan ruang badge label_highscore.png di bawah tiap mode
        self.buttons = [
            MenuButton(self._load_sprite("btn_mulai.png"), (360, 222), "MULAI"),
            MenuButton(self._load_sprite("btn_tantangan.png"), (360, 314), "TANTANGAN"),
            MenuButton(self._load_sprite("btn_waktu.png"), (360, 406), "KEJAR_WAKTU"),
            MenuButton(self._load_sprite("btn_credit.png"), (360, 500), "KREDIT"),
            MenuButton(self._load_sprite("btn_keluar.png"), (360, 566), "KELUAR"),
        ]

    #<summary> Helper untuk memuat file sprite .png dengan transparansi alpha
    def _load_sprite(self, filename: str) -> pygame.Surface:
        return pygame.image.load(str(SPRITES_DIR / filename)).convert_alpha()

    #<summary> Mengubah kursor mouse menjadi ikon teks saat hover di kotak input
    def _set_text_cursor(self, enable_ibeam: bool):
        if self._cursor_is_ibeam == enable_ibeam:
            return
        self._cursor_is_ibeam = enable_ibeam
        try:
            cursor = pygame.SYSTEM_CURSOR_IBEAM if enable_ibeam else pygame.SYSTEM_CURSOR_ARROW
            pygame.mouse.set_cursor(cursor)
        except pygame.error:
            pass

    #<summary> Mengambil teks nilai saat ini dari field pengaturan tertentu
    def _get_field_str(self, field_name: str) -> str:
        if field_name == "session_time":
            return str(int(self.session_time_limit))
        if field_name == "max_mistakes":
            return str(int(self.max_mistakes))
        if field_name == "quiz_time":
            return str(int(self.quiz_time_limit))
        return "1"

    #<summary> Menyimpan angka dari input_buffer jika valid (> 0), atau mengembalikan ke nilai sebelumnya
    def _commit_active_input(self):
        if self.active_field is None:
            return

        if self.input_buffer.isdigit():
            val = int(self.input_buffer)
            if val > 0:
                if self.active_field == "session_time":
                    self.session_time_limit = float(val)
                elif self.active_field == "max_mistakes":
                    self.max_mistakes = val
                elif self.active_field == "quiz_time":
                    self.quiz_time_limit = float(val)

        self.active_field = None
        self.input_buffer = ""

    #<summary> Menutup popup pengaturan dan mereset kursor ke panah normal
    def _close_settings(self):
        self._commit_active_input()
        self.settings_open = False
        self._set_text_cursor(False)

    #<summary> Mengembalikan nama tombol jika ada tombol menu yang diklik, atau menangani popup
    def handle_event(self, event: pygame.event.Event) -> str | None:
        # 1. Jika popup kredit sedang terbuka
        if self.credit_open:
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                self.credit_open = False
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                pos = event.pos
                if (
                    self.credit_close_btn_rect.collidepoint(pos)
                    or self.credit_done_btn_rect.collidepoint(pos)
                    or not self.credit_popup_rect.collidepoint(pos)
                ):
                    self.credit_open = False
            return None

        # 2. Jika popup pengaturan sedang terbuka
        if self.settings_open:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self._close_settings()
                elif self.active_field is not None:
                    if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                        self._commit_active_input()
                    elif event.key == pygame.K_BACKSPACE:
                        self.input_buffer = self.input_buffer[:-1]
                    elif event.unicode.isdigit():
                        # Mencegah angka 0 di awal sehingga nilai tidak pernah menjadi 0
                        if self.input_buffer == "" and event.unicode == "0":
                            return None
                        if len(self.input_buffer) < 4:
                            self.input_buffer += event.unicode
                return None

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                pos = event.pos

                # Cek apakah salah satu kotak input angka diklik
                clicked_field = None
                for field_name, rect in self.input_rects.items():
                    if rect.collidepoint(pos):
                        clicked_field = field_name
                        break

                if clicked_field is not None:
                    if self.active_field != clicked_field:
                        self._commit_active_input()
                        self.active_field = clicked_field
                        self.input_buffer = self._get_field_str(clicked_field)
                    return None

                # Klik di luar kotak input akan menyimpan perubahan angka yang sedang diketik
                self._commit_active_input()

                if self.mute_row_rect.collidepoint(pos):
                    self.is_muted = not self.is_muted
                    return None

                if (
                    self.close_btn_rect.collidepoint(pos)
                    or self.done_btn_rect.collidepoint(pos)
                    or not self.popup_rect.collidepoint(pos)
                ):
                    self._close_settings()
                    return None

            return None

        # 3. Klik ikon gear membuka popup pengaturan
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.gear_rect.collidepoint(event.pos):
                self.settings_open = True
                return None

        # 4. Klik tombol-tombol menu utama
        for btn in self.buttons:
            if btn.is_clicked(event):
                if btn.name == "KREDIT":
                    self.credit_open = True
                    return None
                return btn.name
        return None

    #<summary> Memperbarui semua animasi menu (matahari, gear, awan, dan hover tombol) tiap frame
    def update(self, dt: float, mouse_pos: tuple[int, int]):
        self.time += dt

        # Matahari berputar pelan terus-menerus
        self.sun_angle = (self.sun_angle - 18.0 * dt) % 360

        # Awan bergerak dari kiri ke kanan lalu mengulang lagi dari kiri
        for cloud in self.clouds:
            cloud["x"] += cloud["speed"] * dt
            if cloud["x"] > self.width + 110:
                cloud["x"] = -110.0

        # Jika popup pengaturan aktif, cek hover kotak input untuk mengganti kursor menjadi ikon teks
        if self.settings_open:
            hovering_input = any(rect.collidepoint(mouse_pos) for rect in self.input_rects.values())
            self._set_text_cursor(hovering_input)
            return

        self._set_text_cursor(False)

        if self.credit_open:
            return

        # Ikon gear berputar saat kursor berada di atasnya
        if self.gear_rect.collidepoint(mouse_pos):
            self.gear_angle = (self.gear_angle - 90.0 * dt) % 360

        # Update animasi hover tiap tombol
        for btn in self.buttons:
            btn.update(dt, mouse_pos)

    #<summary> Menggambar seluruh elemen layar menu dari lapisan paling belakang ke paling depan
    def draw(
        self,
        screen: pygame.Surface,
        high_score: int,
        tantangan_high_score: int = 0,
        waktu_high_score: int = 0,
    ):
        # 1. Latar langit
        screen.blit(self.bg_sky, (0, 0))

        # 2. Matahari berputar
        rotated_sun = pygame.transform.rotozoom(self.sun_img, self.sun_angle, 1.0)
        screen.blit(rotated_sun, rotated_sun.get_rect(center=self.sun_pos))

        # 3. Awan bergerak di bawah papan judul & matahari (layer di bawah papan judul dan tombol)
        for cloud in self.clouds:
            scaled_cloud = pygame.transform.rotozoom(self.cloud_img, 0, cloud["scale"])
            screen.blit(scaled_cloud, scaled_cloud.get_rect(center=(int(cloud["x"]), int(cloud["y"]))))

        # 4. Pohon L-System bertumpuk di sisi kiri & kanan bawah (di luar area kolom tombol tengah)
        self._draw_bottom_trees(screen)

        # 5. Ikon pengaturan (gear)
        rotated_gear = pygame.transform.rotozoom(self.gear_img, self.gear_angle, 1.0)
        self.gear_rect = rotated_gear.get_rect(center=self.gear_pos)
        screen.blit(rotated_gear, self.gear_rect)

        # 6. Papan judul "Pindah Badak!" mengambang naik-turun
        float_y = math.sin(self.time * 2.5) * 6.0
        title_rect = self.title_wood.get_rect(center=(360, int(122 + float_y)))
        screen.blit(self.title_wood, title_rect)

        # 7. Tombol MULAI, TANTANGAN, KEJAR_WAKTU, KREDIT, dan KELUAR (layer di atas awan & pohon)
        for btn in self.buttons:
            btn.draw(screen)

        # 8. Badge label_highscore.png + angka skor dinamis di bawah tiap tombol mode
        self._draw_highscore_badge(screen, high_score, 265)
        self._draw_highscore_badge(screen, tantangan_high_score, 357)
        self._draw_highscore_badge(screen, waktu_high_score, 449)

        # 9. Popup pengaturan atau popup kredit jika aktif
        if self.settings_open:
            self._draw_settings_popup(screen)
        elif self.credit_open:
            self._draw_credit_popup(screen)

    #<summary> Menggambar 4 pohon L-System bertumpuk di bawah layar tanpa menyentuh area tombol tengah
    def _draw_bottom_trees(self, screen: pygame.Surface):
        bottom_y = self.height

        # Kelompok pohon kiri (batas kanan maksimal x = 231, aman dari tombol x >= 236)
        screen.blit(self.tree_1, self.tree_1.get_rect(midbottom=(85, bottom_y)))
        screen.blit(self.tree_2, self.tree_2.get_rect(midbottom=(125, bottom_y)))

        # Kelompok pohon kanan (batas kiri minimal x = 489, aman dari tombol x <= 484)
        screen.blit(self.tree_4, self.tree_4.get_rect(midbottom=(self.width - 85, bottom_y)))
        screen.blit(self.tree_3, self.tree_3.get_rect(midbottom=(self.width - 125, bottom_y)))

    #<summary> Menggambar asset label_highscore.png beserta angka skor dinamis secara rata tengah
    def _draw_highscore_badge(self, screen: pygame.Surface, score: int, center_y: int):
        score_str = str(score)
        shadow_surf = self.score_font.render(score_str, True, (25, 45, 75))
        score_surf = self.score_font.render(score_str, True, (255, 238, 70))

        gap = 8
        total_width = self.label_highscore.get_width() + gap + score_surf.get_width()
        start_x = (self.width - total_width) // 2

        badge_rect = self.label_highscore.get_rect(midleft=(start_x, center_y))
        score_rect = score_surf.get_rect(midleft=(badge_rect.right + gap, center_y))

        screen.blit(self.label_highscore, badge_rect)
        screen.blit(shadow_surf, (score_rect.x + 2, score_rect.y + 2))
        screen.blit(score_surf, score_rect)

    #<summary> Menggambar popup kredit sederhana berlatar biru tua solid tanpa outline
    def _draw_credit_popup(self, screen: pygame.Surface):
        backdrop = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        backdrop.fill((10, 16, 28, 130))
        screen.blit(backdrop, (0, 0))

        # Background biru tua solid tanpa outline
        pygame.draw.rect(screen, (20, 42, 78), self.credit_popup_rect, border_radius=12)

        # Judul & tombol tutup (X)
        cx = self.credit_popup_rect.centerx
        title_surf = self.popup_title_font.render("KREDIT", True, (255, 235, 110))
        screen.blit(title_surf, title_surf.get_rect(center=(cx, 162)))

        pygame.draw.rect(screen, (34, 64, 114), self.credit_close_btn_rect, border_radius=6)
        x_surf = self.popup_body_font.render("X", True, (240, 245, 255))
        screen.blit(x_surf, x_surf.get_rect(center=self.credit_close_btn_rect.center))

        subtitle_surf = self.popup_body_font.render(
            "Pindah Badak! - Edukasi 5 Spesies Badak", True, (185, 210, 245)
        )
        screen.blit(subtitle_surf, subtitle_surf.get_rect(center=(cx, 192)))

        # Daftar bagian informasi utama
        sections = [
            (
                "Tim Pengembang - Kelompok 3 Grafika Komputer",
                [
                    "Reihansyah",
                    "Agustio",
                    "Felix",
                ],
                222,
            ),
            (
                "Dosen Pengampu Mata Kuliah",
                [
                    "Gama Wisnu Fajarianto S.Kom., M.Kom.",
                ],
                306,
            ),
            (
                "Musik Latar",
                ["Musik Latar Oleh Reihansyah"],
                352,
            ),
            (
                "Sumber Data Kuis",
                [
                    "COMBINE Database, AnAge (HAGR), & animal-fun-facts",
                ],
                395,
            ),
            (
                "Sumber Gambar Badak",
                [
                    "Wikimedia Commons, KSDAE Kemenhut, & YABI",
                ],
                445,
            ),
            (
                "Teknologi",
                [
                    "Python  |  pygame-ce  |  PyCairo  |  Pygbag",
                ],
                490,
            ),
        ]

        for heading, lines, start_y in sections:
            head_surf = self.popup_head_font.render(heading, True, (255, 235, 110))
            screen.blit(head_surf, head_surf.get_rect(center=(cx, start_y)))

            for idx, line in enumerate(lines):
                body_surf = self.popup_body_font.render(line, True, (238, 244, 255))
                screen.blit(
                    body_surf,
                    body_surf.get_rect(center=(cx, start_y + 24 + idx * 22)),
                )

        # Tombol Tutup di bawah popup (tanpa outline)
        pygame.draw.rect(screen, (34, 64, 114), self.credit_done_btn_rect, border_radius=8)
        done_surf = self.popup_body_font.render("TUTUP", True, (240, 245, 255))
        screen.blit(done_surf, done_surf.get_rect(center=self.credit_done_btn_rect.center))

    #<summary> Menggambar popup pengaturan sederhana bertema batu dengan latar agak transparan dan outline solid
    def _draw_settings_popup(self, screen: pygame.Surface):
        # Lapisan gelap tipis di belakang popup
        backdrop = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        backdrop.fill((20, 24, 30, 110))
        screen.blit(backdrop, (0, 0))

        # Panel batu abu-abu sedikit transparan
        panel_surf = pygame.Surface((self.popup_rect.width, self.popup_rect.height), pygame.SRCALPHA)
        pygame.draw.rect(panel_surf, (108, 113, 120, 230), panel_surf.get_rect(), border_radius=12)
        screen.blit(panel_surf, self.popup_rect.topleft)

        # Outline solid di tepi panel batu
        pygame.draw.rect(screen, (46, 50, 56), self.popup_rect, 4, border_radius=12)

        # Judul popup & tombol tutup (X)
        title_surf = self.popup_title_font.render("PENGATURAN", True, (245, 247, 250))
        screen.blit(title_surf, title_surf.get_rect(center=(self.popup_rect.centerx, self.popup_rect.top + 30)))

        pygame.draw.rect(screen, (82, 86, 94), self.close_btn_rect, border_radius=6)
        pygame.draw.rect(screen, (46, 50, 56), self.close_btn_rect, 2, border_radius=6)
        x_surf = self.popup_body_font.render("X", True, (245, 247, 250))
        screen.blit(x_surf, x_surf.get_rect(center=self.close_btn_rect.center))

        pygame.draw.line(
            screen,
            (72, 76, 84),
            (self.popup_rect.left + 24, 202),
            (self.popup_rect.right - 24, 202),
            2,
        )

        # Checkbox Mute
        pygame.draw.rect(screen, (235, 238, 242), self.mute_checkbox_rect, border_radius=4)
        pygame.draw.rect(screen, (46, 50, 56), self.mute_checkbox_rect, 2, border_radius=4)
        if self.is_muted:
            cx, cy = self.mute_checkbox_rect.center
            pygame.draw.lines(
                screen,
                (38, 42, 48),
                False,
                [(cx - 6, cy), (cx - 1, cy + 5), (cx + 7, cy - 5)],
                3,
            )

        mute_label = self.popup_body_font.render("Mute Audio", True, (245, 247, 250))
        screen.blit(mute_label, mute_label.get_rect(midleft=(self.mute_checkbox_rect.right + 12, self.mute_checkbox_rect.centery)))

        pygame.draw.line(
            screen,
            (72, 76, 84),
            (self.popup_rect.left + 24, 262),
            (self.popup_rect.right - 24, 262),
            2,
        )

        # Headline: Kejar Waktu
        kw_head = self.popup_head_font.render("Kejar Waktu", True, (255, 238, 120))
        screen.blit(kw_head, (182, 276))

        kw_label = self.popup_body_font.render("Batas Waktu (detik)", True, (240, 242, 245))
        screen.blit(kw_label, kw_label.get_rect(midleft=(182, self.input_rects["session_time"].centery)))
        self._draw_number_input(screen, "session_time")

        pygame.draw.line(
            screen,
            (72, 76, 84),
            (self.popup_rect.left + 24, 354),
            (self.popup_rect.right - 24, 354),
            2,
        )

        # Headline: Tantangan
        t_head = self.popup_head_font.render("Tantangan", True, (255, 238, 120))
        screen.blit(t_head, (182, 368))

        err_label = self.popup_body_font.render("Batas Kesalahan", True, (240, 242, 245))
        screen.blit(err_label, err_label.get_rect(midleft=(182, self.input_rects["max_mistakes"].centery)))
        self._draw_number_input(screen, "max_mistakes")

        qtime_label = self.popup_body_font.render("Waktu Pertanyaan (detik)", True, (240, 242, 245))
        screen.blit(qtime_label, qtime_label.get_rect(midleft=(182, self.input_rects["quiz_time"].centery)))
        self._draw_number_input(screen, "quiz_time")

        # Tombol Tutup di bagian bawah popup
        pygame.draw.rect(screen, (82, 86, 94), self.done_btn_rect, border_radius=8)
        pygame.draw.rect(screen, (46, 50, 56), self.done_btn_rect, 2, border_radius=8)
        done_surf = self.popup_body_font.render("TUTUP", True, (245, 247, 250))
        screen.blit(done_surf, done_surf.get_rect(center=self.done_btn_rect.center))

    #<summary> Menggambar kotak input angka yang dapat diketik pemain
    def _draw_number_input(self, screen: pygame.Surface, field_name: str):
        rect = self.input_rects[field_name]
        is_active = self.active_field == field_name

        bg_color = (255, 255, 255) if is_active else (225, 228, 234)
        border_color = (255, 220, 75) if is_active else (46, 50, 56)

        pygame.draw.rect(screen, bg_color, rect, border_radius=6)
        pygame.draw.rect(screen, border_color, rect, 2, border_radius=6)

        text_str = self.input_buffer if is_active else self._get_field_str(field_name)
        if is_active and int(self.time * 2) % 2 == 0:
            text_str += "|"

        text_surf = self.popup_body_font.render(text_str, True, (30, 34, 40))
        screen.blit(text_surf, text_surf.get_rect(center=rect.center))
