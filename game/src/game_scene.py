
#<summary> Layar gameplay utama Pindah Badak: Scene Graph crane, kuis pilihan ganda, kamera, dan skor
from pathlib import Path
import pygame

from src.entities import BlockNode, CameraNode, CraneNode, TowerNode
from src.game_state import GameState
from src.quiz_data import RHINO_CATALOG, QuizManager, QuizQuestion
from src.scene_graph import SceneNode


#<summary> Path folder sprites tempat 5 gambar .jfif badak disimpan
SPRITES_DIR = Path(__file__).resolve().parent.parent / "assets" / "sprites"

#<summary> Konstanta warna, ukuran badak, dan parameter gameplay
SKY_BLUE = (135, 206, 235)
RHINO_TARGET_WIDTH = 180
MIN_OVERLAP_RATIO = 0.30
MAX_OVERHANG_RATIO = 0.49
CAMERA_TRIGGER_STACK = 4


#<summary> Class utama layar permainan yang mengatur kuis, crane Scene Graph, fisika jatuh, dan HUD
class GameScene:
    #<summary> Inisialisasi Scene Graph, aset badak .jfif, kuis, font, dan tata letak UI
    def __init__(self, width: int = 720, height: int = 720):
        self.width = width
        self.height = height

        # Font bawaan Pygame-ce (aman untuk web Pygbag)
        self.font_hud = pygame.font.Font(None, 30)
        self.font_hud_big = pygame.font.Font(None, 38)
        self.font_quiz_title = pygame.font.Font(None, 28)
        self.font_quiz_body = pygame.font.Font(None, 27)
        self.font_option = pygame.font.Font(None, 24)
        self.font_badge = pygame.font.Font(None, 22)
        self.font_title = pygame.font.Font(None, 54)

        # Cache gambar badak ukuran gameplay (lebar 180px) dan ukuran preview pojok kanan bawah
        self.rhino_surfaces: dict[str, pygame.Surface] = {}
        self.rhino_previews: dict[str, pygame.Surface] = {}
        self._load_all_rhinos()

        # Inisialisasi hirarki Scene Graph
        self.world_root = SceneNode()
        self.tower = TowerNode(ground_y=690.0, screen_width=self.width)
        self.camera = CameraNode(smooth_speed=6.0)
        self.crane = CraneNode(screen_width=self.width, cable_length=240.0)

        self.world_root.add_child(self.tower)
        self.world_root.add_child(self.camera)
        self.camera.add_child(self.crane)

        self.falling_block: BlockNode | None = None

        # Pengelola kuis dan status feedback jawaban
        self.quiz_manager = QuizManager()

        # Pengaturan timer dan batas kegagalan kuis
        self.quiz_time_limit = 10.0
        self.quiz_timer = self.quiz_time_limit
        self.failed_answers = 0
        self.max_failed_answers = 3

        self.current_question: QuizQuestion = self.quiz_manager.next_question()
        self.selected_option: str | None = None
        self.quiz_feedback_state: str | None = None
        self.quiz_feedback_timer = 0.0

        # Timer jeda singkat setelah blok mendarat & teks feedback skor melayang
        self.settle_timer = 0.0
        self.feedback_banner_text = ""
        self.feedback_banner_timer = 0.0

        # Tata letak tombol UI HUD, kuis, dan Game Over
        self._init_ui_rects()

    #<summary> Menentukan posisi dan ukuran seluruh elemen UI agar rapi di layar 720x720
    def _init_ui_rects(self):
        # Tombol kembali ke menu di pojok kiri atas
        self.btn_menu_hud = pygame.Rect(16, 16, 98, 36)

        # Card kuis di tengah layar
        self.quiz_card_rect = pygame.Rect(70, 155, 580, 155)

        # Grid 2x2 opsi A, B, C, D tepat di bawah card kuis
        opt_w = 280
        opt_h = 70
        gap_x = 20
        gap_y = 16
        start_x = 70
        row1_y = self.quiz_card_rect.bottom + 18
        row2_y = row1_y + opt_h + gap_y

        self.option_rects: dict[str, pygame.Rect] = {
            "A": pygame.Rect(start_x, row1_y, opt_w, opt_h),
            "B": pygame.Rect(start_x + opt_w + gap_x, row1_y, opt_w, opt_h),
            "C": pygame.Rect(start_x, row2_y, opt_w, opt_h),
            "D": pygame.Rect(start_x + opt_w + gap_x, row2_y, opt_w, opt_h),
        }

        # Kotak pratinjau badak yang ditanyakan di pojok kanan bawah layar
        self.preview_card_rect = pygame.Rect(self.width - 210, self.height - 165, 192, 148)

        # Tombol pada layar Game Over
        self.btn_retry = pygame.Rect(self.width // 2 - 175, 420, 165, 52)
        self.btn_gameover_menu = pygame.Rect(self.width // 2 + 10, 420, 165, 52)

    #<summary> Memuat seluruh berkas .jfif badak dengan lebar 180px dan tinggi proporsional
    def _load_all_rhinos(self):
        for rhino_id, info in RHINO_CATALOG.items():
            surf = self._load_rhino_jfif(info["sprite"], RHINO_TARGET_WIDTH)
            self.rhino_surfaces[rhino_id] = surf

            # Buat versi pratinjau yang pas di dalam kotak pojok kanan bawah
            pw, ph = surf.get_size()
            scale = min(160 / pw, 95 / ph)
            preview_size = (max(1, int(pw * scale)), max(1, int(ph * scale)))
            self.rhino_previews[rhino_id] = pygame.transform.smoothscale(surf, preview_size)

    #<summary> Membaca berkas .jfif secara aman dengan namehint JPEG agar kompatibel di Pygame-ce & Pygbag
    def _load_rhino_jfif(self, filename: str, target_width: int) -> pygame.Surface:
        path = SPRITES_DIR / filename
        if path.exists():
            with open(path, "rb") as file_obj:
                raw_img = pygame.image.load(file_obj, "rhino.jpg").convert_alpha()
            orig_w, orig_h = raw_img.get_size()
            target_height = max(1, int(round(orig_h * (target_width / orig_w))))
            return pygame.transform.smoothscale(raw_img, (target_width, target_height))

        # Placeholder darurat jika berkas .jfif belum dimasukkan ke assets/sprites/
        placeholder = pygame.Surface((target_width, 120), pygame.SRCALPHA)
        placeholder.fill((255, 255, 255))
        pygame.draw.rect(placeholder, (120, 120, 130), placeholder.get_rect(), 3)
        label = self.font_badge.render(filename, True, (40, 40, 50))
        placeholder.blit(label, label.get_rect(center=(target_width // 2, 60)))
        return placeholder

    #<summary> Mengatur ulang seluruh elemen Scene Graph dan kuis saat sesi baru dimulai
    def reset(self, state: GameState):
        state.reset()
        self.tower.reset()
        self.camera.reset()

        # Bersihkan blok yang mungkin masih menempel di crane atau sedang jatuh
        self.crane.drop_block()
        self.crane.set_difficulty(0)

        if self.falling_block is not None:
            self.world_root.remove_child(self.falling_block)
            self.falling_block = None

        self.quiz_manager = QuizManager()

        # Kembalikan waktu dan jumlah kegagalan ke kondisi awal
        self.quiz_time_limit = 10.0
        self.quiz_timer = self.quiz_time_limit
        self.failed_answers = 0

        self._prepare_next_quiz(state)
        self.feedback_banner_text = ""
        self.feedback_banner_timer = 0.0

    #<summary> Menyiapkan soal kuis baru dan mengatur fase permainan ke QUIZ
    def _prepare_next_quiz(self, state: GameState):
        self.current_question = self.quiz_manager.next_question()
        self.selected_option = None
        self.quiz_feedback_state = None
        self.quiz_feedback_timer = 0.0

        # Setiap soal baru mendapatkan batas waktu yang berlaku saat ini
        self.quiz_timer = self.quiz_time_limit
        state.phase = "QUIZ"

    #<summary> Memasang objek badak sesuai hasil kuis ke capit crane dan masuk ke fase SWING
    def _spawn_rhino_on_crane(self, rhino_id: str, state: GameState):
        surface = self.rhino_surfaces[rhino_id]
        block = BlockNode(rhino_id=rhino_id, surface=surface)
        self.crane.set_difficulty(self.tower.count)
        self.crane.load_block(block)
        state.phase = "SWING"

    #<summary> Memproses input klik mouse dan keyboard sesuai fase permainan saat ini
    def handle_event(self, event: pygame.event.Event, state: GameState):
        # Tombol MENU pada HUD selalu aktif di semua fase
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.btn_menu_hud.collidepoint(event.pos):
                state.go_to_menu()
                return

        if state.phase == "QUIZ":
            self._handle_quiz_event(event)
        elif state.phase == "SWING":
            self._handle_swing_event(event, state)
        elif state.phase == "GAME_OVER":
            self._handle_gameover_event(event, state)

    #<summary> Menangani pilihan jawaban A/B/C/D melalui klik mouse atau tombol keyboard A-D
    def _handle_quiz_event(self, event: pygame.event.Event):
        if self.quiz_feedback_state is not None:
            return

        chosen: str | None = None
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for key, rect in self.option_rects.items():
                if rect.collidepoint(event.pos):
                    chosen = key
                    break
        elif event.type == pygame.KEYDOWN:
            key_map = {
                pygame.K_a: "A",
                pygame.K_b: "B",
                pygame.K_c: "C",
                pygame.K_d: "D",
            }
            chosen = key_map.get(event.key)

        if chosen is not None:
            self.selected_option = chosen
            if chosen == self.current_question.answer:
                self.quiz_feedback_state = "CORRECT"
                self.quiz_feedback_timer = 0.55
            else:
                self.quiz_feedback_state = "WRONG"

                # Jawaban salah dihitung sebagai satu kegagalan
                self.failed_answers += 1
                self.quiz_feedback_timer = 0.70

    #<summary> Menangani pelepasan objek badak dari crane dengan SPACE atau klik kiri
    def _handle_swing_event(self, event: pygame.event.Event, state: GameState):
        trigger_drop = (
            (event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE)
            or (
                event.type == pygame.MOUSEBUTTONDOWN
                and event.button == 1
                and not self.btn_menu_hud.collidepoint(event.pos)
            )
        )
        if trigger_drop and self.crane.has_block:
            block, world_pos = self.crane.drop_block()
            if block is not None:
                block.local_pos.update(world_pos.x, world_pos.y)
                block.local_angle = 0.0
                block.velocity_y = 0.0
                block.is_falling = True
                self.world_root.add_child(block)
                self.falling_block = block
                state.phase = "FALL"

    #<summary> Menangani tombol Main Lagi dan Kembali ke Menu saat Game Over
    def _handle_gameover_event(self, event: pygame.event.Event, state: GameState):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.btn_retry.collidepoint(event.pos):
                self.reset(state)
            elif self.btn_gameover_menu.collidepoint(event.pos):
                state.go_to_menu()
        elif event.type == pygame.KEYDOWN and event.key in (pygame.K_SPACE, pygame.K_r):
            self.reset(state)

    #<summary> Memperbarui Scene Graph, timer kuis, deteksi pendaratan, dan pergerakan kamera tiap frame
    def update(self, dt: float, state: GameState):
        # Update seluruh node dalam Scene Graph (TowerNode, FallingBlock, CameraNode -> CraneNode -> ClawNode)
        self.world_root.update(dt)

        if self.feedback_banner_timer > 0.0:
            self.feedback_banner_timer = max(0.0, self.feedback_banner_timer - dt)

        # Timer hanya berjalan ketika pemain sedang menjawab dan belum memilih opsi
        if state.phase == "QUIZ":
            if self.quiz_feedback_state is not None:
                # Tampilkan feedback benar/salah sebentar sebelum berpindah fase
                self.quiz_feedback_timer -= dt

                if self.quiz_feedback_timer <= 0.0:
                    if self.quiz_feedback_state == "CORRECT":
                        # Jawaban benar -> hadirkan badak sesuai kuis pada crane
                        self._spawn_rhino_on_crane(self.current_question.rhino_id, state)

                    elif self.failed_answers >= self.max_failed_answers:
                        # Kegagalan ketiga -> akhiri permainan setelah feedback salah terlihat
                        state.trigger_game_over()

                    else:
                        # Jawaban salah -> lanjut ke soal baru dengan batas waktu yang sama
                        self._prepare_next_quiz(state)

            else:
                # Hitung mundur waktu ketika soal sedang aktif
                self.quiz_timer = max(0.0, self.quiz_timer - dt)

                if self.quiz_timer <= 0.0:
                    # Waktu habis tanpa jawaban dihitung sebagai satu kegagalan
                    self.failed_answers += 1

                    if self.failed_answers >= self.max_failed_answers:
                        state.trigger_game_over()
                    else:
                        self._prepare_next_quiz(state)

        # Cek pendaratan blok badak yang sedang jatuh
        elif state.phase == "FALL" and self.falling_block is not None:
            self._check_falling_block_collision(state)

        # Jeda singkat agar pemain melihat blok mendarat dan kamera naik sebelum kuis berikutnya muncul
        elif state.phase == "SETTLE":
            self.settle_timer -= dt

            if self.settle_timer <= 0.0:
                self._prepare_next_quiz(state)

    #<summary> Mengecek apakah badak yang jatuh seimbang di atas badak bawah (<= 49% meleset) atau Game Over
    def _check_falling_block_collision(self, state: GameState):
        block = self.falling_block
        assert block is not None

        # Jika blok sudah dinyatakan meleset, tunggu jatuh melewati batas bawah layar lalu Game Over
        if block.has_missed:
            screen_top = self.camera.world_to_screen(pygame.math.Vector2(0, block.top)).y
            if screen_top > self.height + 30:
                self.world_root.remove_child(block)
                self.falling_block = None
                state.trigger_game_over()
            return

        # Tentukan bidang pendaratan target (tanah untuk blok pertama, puncak menara untuk blok berikutnya)
        if self.tower.count == 0:
            target_y = self.tower.ground_y
            half_plat = self.tower.platform_width / 2.0
            target_left = self.width / 2.0 - half_plat
            target_right = self.width / 2.0 + half_plat
            target_center_x = self.width / 2.0
        else:
            top_blk = self.tower.top_block
            assert top_blk is not None
            target_y = top_blk.top
            target_left = top_blk.left
            target_right = top_blk.right
            target_width = top_blk.width
            target_center_x = top_blk.get_world_position().x

        # Periksa saat bagian bawah blok mencapai permukaan target
        if block.bottom >= target_y:
            if self.tower.count == 0:
                # Badak pertama mendarat di atas landasan tanah
                overlap_left = max(block.left, target_left)
                overlap_right = min(block.right, target_right)
                overlap_width = overlap_right - overlap_left
                is_landing_safe = overlap_width >= block.width * MIN_OVERLAP_RATIO
            else:
                # Badak ke-2 dst: jika sisi kiri/kanan bergeser > 49% lebar badak bawah -> Game Over
                max_overhang = target_width * MAX_OVERHANG_RATIO
                terlalu_ke_kanan = block.left > (target_left + max_overhang)
                terlalu_ke_kiri = block.right < (target_right - max_overhang)
                is_landing_safe = not (terlalu_ke_kanan or terlalu_ke_kiri)

            if is_landing_safe:
                # Berhasil mendarat! Kunci posisi tepat di atas bidang target
                block.local_pos.y = target_y - block.height / 2.0
                self.tower.stack_block(block)
                self.falling_block = None
                state.stacked_count = self.tower.count

                # Hitung skor (+150 jika sangat presisi, +100 untuk pendaratan normal)
                offset_x = abs(block.get_world_position().x - target_center_x)

                if self.tower.count > 1 and offset_x <= 16.0:
                    points = 150
                    self.feedback_banner_text = "SEMPURNA! +150"
                else:
                    points = 100
                    self.feedback_banner_text = f"+{points}"

                state.add_score(points)
                self.feedback_banner_timer = 1.0

                # Setiap badak berhasil ditumpuk menambah waktu soal berikutnya 6 detik
                self.quiz_time_limit += 6.0

                # Logika Kamera: mulai naik setelah 4 badak pertama tertumpuk,
                # dan naik sebesar tinggi objek badak setiap selesai menjatuhkan 1 blok
                if self.tower.count >= CAMERA_TRIGGER_STACK:
                    self.camera.move_up(block.height)

                state.phase = "SETTLE"
                self.settle_timer = 0.50

            else:
                # Meleset > 49% -> jatuh berputar ke sisi yang meleset lalu memicu Game Over
                block.has_missed = True
                direction = 1.0 if block.get_world_position().x >= target_center_x else -1.0
                block.angular_velocity = direction * 180.0

    #<summary> Menggambar latar biru langit, seluruh Scene Graph, HUD skor, kuis, dan layar Game Over
    def draw(self, screen: pygame.Surface, state: GameState, mouse_pos: tuple[int, int]):
        # 1. Background biru langit
        screen.fill(SKY_BLUE)

        # 2. Render seluruh Scene Graph (TowerNode, FallingBlock, CameraNode -> CraneNode -> ClawNode)
        self.world_root.draw(screen, self.camera)

        # 3. Petunjuk kontrol saat fase ayunan crane
        if state.phase == "SWING":
            self._draw_swing_hint(screen)

        # 4. Teks feedback skor sesaat setelah badak mendarat
        if self.feedback_banner_timer > 0.0:
            self._draw_feedback_banner(screen)

        # 5. Overlay Kuis (Card tengah, opsi A/B/C/D di bawahnya, pratinjau badak kanan bawah)
        if state.phase == "QUIZ":
            self._draw_quiz_overlay(screen, mouse_pos)

        # 6. HUD Skor, High Score, dan tombol Menu di bagian atas
        self._draw_hud(screen, state, mouse_pos)

        # 7. Overlay Game Over
        if state.phase == "GAME_OVER":
            self._draw_gameover_overlay(screen, state, mouse_pos)

    #<summary> Menggambar HUD bagian atas (tombol Menu, Skor saat ini, Skor Terbaik, jumlah badak)
    def _draw_hud(self, screen: pygame.Surface, state: GameState, mouse_pos: tuple[int, int]):
        # Tombol Menu
        menu_hovered = self.btn_menu_hud.collidepoint(mouse_pos)
        btn_color = (42, 92, 148) if menu_hovered else (30, 72, 120)
        pygame.draw.rect(screen, btn_color, self.btn_menu_hud, border_radius=8)
        pygame.draw.rect(screen, (255, 255, 255), self.btn_menu_hud, 2, border_radius=8)
        menu_txt = self.font_hud.render("MENU", True, (255, 255, 255))
        screen.blit(menu_txt, menu_txt.get_rect(center=self.btn_menu_hud.center))

        # Panel skor di kanan atas
        score_panel = pygame.Rect(self.width - 235, 12, 220, 62)
        pygame.draw.rect(screen, (24, 58, 98), score_panel, border_radius=10)
        pygame.draw.rect(screen, (255, 255, 255), score_panel, 2, border_radius=10)

        score_surf = self.font_hud.render(f"SKOR: {state.score}", True, (255, 238, 70))
        best_surf = self.font_badge.render(
            f"TERBAIK: {state.high_score}   |   BADAK: {state.stacked_count}",
            True,
            (225, 240, 255),
        )
        screen.blit(score_surf, (score_panel.x + 12, score_panel.y + 8))
        screen.blit(best_surf, (score_panel.x + 12, score_panel.y + 37))

    #<summary> Menggambar panduan singkat untuk menjatuhkan badak dari crane
    def _draw_swing_hint(self, screen: pygame.Surface):
        hint_bg = pygame.Rect(self.width // 2 - 195, self.height - 46, 390, 32)
        pygame.draw.rect(screen, (24, 58, 98), hint_bg, border_radius=16)
        hint_txt = self.font_badge.render(
            "Klik Layar atau Tekan SPASI untuk Menjatuhkan Badak",
            True,
            (255, 255, 255),
        )
        screen.blit(hint_txt, hint_txt.get_rect(center=hint_bg.center))

    #<summary> Menggambar notifikasi singkat nilai skor saat badak berhasil mendarat
    def _draw_feedback_banner(self, screen: pygame.Surface):
        txt = self.font_hud_big.render(self.feedback_banner_text, True, (255, 242, 85))
        shadow = self.font_hud_big.render(self.feedback_banner_text, True, (25, 45, 75))
        pos = txt.get_rect(center=(self.width // 2, 115))
        screen.blit(shadow, (pos.x + 2, pos.y + 2))
        screen.blit(txt, pos)

    #<summary> Menggambar UI kuis: Card tengah, opsi A/B/C/D grid 2x2 di bawahnya, dan pratinjau badak kanan bawah
    def _draw_quiz_overlay(self, screen: pygame.Surface, mouse_pos: tuple[int, int]):
        # Lapisan gelap tipis agar kuis terbaca jelas namun menara tetap terlihat di belakang
        dim = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        dim.fill((12, 32, 56, 115))
        screen.blit(dim, (0, 0))

        q = self.current_question
        rhino_name = RHINO_CATALOG[q.rhino_id]["name"]

        # 1. Card Kuis di tengah layar
        pygame.draw.rect(screen, (250, 252, 255), self.quiz_card_rect, border_radius=16)
        pygame.draw.rect(screen, (36, 92, 152), self.quiz_card_rect, 4, border_radius=16)

        header_rect = pygame.Rect(
            self.quiz_card_rect.x + 16,
            self.quiz_card_rect.y - 16,
            240,
            32,
        )
        pygame.draw.rect(screen, (36, 92, 152), header_rect, border_radius=12)
        header_txt = self.font_quiz_title.render(f"KUIS: {rhino_name.upper()}", True, (255, 255, 255))
        screen.blit(header_txt, header_txt.get_rect(center=header_rect.center))

        # Tampilkan sisa waktu dan jumlah kegagalan di samping judul kuis
        remaining_seconds = max(0, int(self.quiz_timer + 0.999))
        timer_rect = pygame.Rect(self.quiz_card_rect.right - 232, header_rect.y, 102, 32)
        failure_rect = pygame.Rect(timer_rect.right + 8, header_rect.y, 106, 32)
        timer_color = (190, 65, 65) if self.quiz_timer <= 3.0 else (36, 92, 152)

        pygame.draw.rect(screen, timer_color, timer_rect, border_radius=12)
        timer_txt = self.font_badge.render(f"{remaining_seconds} DETIK", True, (255, 255, 255))
        screen.blit(timer_txt, timer_txt.get_rect(center=timer_rect.center))

        pygame.draw.rect(screen, (36, 92, 152), failure_rect, border_radius=12)
        failure_txt = self.font_badge.render(
            f"GAGAL {self.failed_answers}/{self.max_failed_answers}",
            True,
            (255, 255, 255),
        )
        screen.blit(failure_txt, failure_txt.get_rect(center=failure_rect.center))

        # Bungkus teks pertanyaan agar tidak keluar dari batas card
        lines = self._wrap_text(self.font_quiz_body, q.question, self.quiz_card_rect.width - 44)
        total_h = len(lines) * 30
        start_y = self.quiz_card_rect.centery - total_h // 2 + 6

        for i, line in enumerate(lines):
            line_surf = self.font_quiz_body.render(line, True, (28, 42, 62))
            screen.blit(line_surf, line_surf.get_rect(centerx=self.quiz_card_rect.centerx, y=start_y + i * 30))

        # 2. Opsi A (kiri atas), B (kanan atas), C (bawah A), D (bawah B)
        for key in ("A", "B", "C", "D"):
            rect = self.option_rects[key]
            hovered = rect.collidepoint(mouse_pos) and self.quiz_feedback_state is None

            bg_color = (232, 244, 255) if hovered else (255, 255, 255)
            border_color = (42, 110, 180) if hovered else (80, 125, 170)

            # Pewarnaan feedback benar (hijau) / salah (merah)
            if self.selected_option == key and self.quiz_feedback_state == "CORRECT":
                bg_color = (195, 245, 200)
                border_color = (38, 150, 62)
            elif self.selected_option == key and self.quiz_feedback_state == "WRONG":
                bg_color = (255, 205, 205)
                border_color = (198, 46, 46)

            pygame.draw.rect(screen, bg_color, rect, border_radius=12)
            pygame.draw.rect(screen, border_color, rect, 3, border_radius=12)

            # Badge huruf opsi A/B/C/D
            badge_rect = pygame.Rect(rect.x + 10, rect.centery - 16, 32, 32)
            pygame.draw.rect(screen, border_color, badge_rect, border_radius=8)
            badge_txt = self.font_option.render(key, True, (255, 255, 255))
            screen.blit(badge_txt, badge_txt.get_rect(center=badge_rect.center))

            # Teks jawaban dibungkus rapi
            opt_lines = self._wrap_text(self.font_option, q.options[key], rect.width - 60)
            opt_total_h = len(opt_lines) * 22
            opt_start_y = rect.centery - opt_total_h // 2

            for i, line in enumerate(opt_lines):
                opt_surf = self.font_option.render(line, True, (25, 38, 55))
                screen.blit(opt_surf, (badge_rect.right + 10, opt_start_y + i * 22))

        # 3. Gambar badak yang ditanyakan di pojok kanan bawah layar
        pygame.draw.rect(screen, (255, 255, 255), self.preview_card_rect, border_radius=14)
        pygame.draw.rect(screen, (36, 92, 152), self.preview_card_rect, 3, border_radius=14)

        preview_img = self.rhino_previews[q.rhino_id]
        img_rect = preview_img.get_rect(
            center=(self.preview_card_rect.centerx, self.preview_card_rect.y + 60)
        )
        screen.blit(preview_img, img_rect)

        caption = self.font_badge.render(rhino_name, True, (30, 58, 95))
        screen.blit(
            caption,
            caption.get_rect(center=(self.preview_card_rect.centerx, self.preview_card_rect.bottom - 20)),
        )

    #<summary> Menggambar layar Game Over beserta skor akhir, skor terbaik, dan tombol aksi
    def _draw_gameover_overlay(self, screen: pygame.Surface, state: GameState, mouse_pos: tuple[int, int]):
        dim = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        dim.fill((10, 22, 40, 165))
        screen.blit(dim, (0, 0))

        panel = pygame.Rect(self.width // 2 - 210, 210, 420, 290)
        pygame.draw.rect(screen, (248, 251, 255), panel, border_radius=18)
        pygame.draw.rect(screen, (36, 92, 152), panel, 4, border_radius=18)

        title = self.font_title.render("GAME OVER", True, (205, 52, 52))
        screen.blit(title, title.get_rect(center=(self.width // 2, 260)))

        info1 = self.font_hud_big.render(f"Skor Akhir: {state.score}", True, (28, 48, 74))
        info2 = self.font_hud.render(f"Skor Terbaik: {state.high_score}", True, (42, 92, 148))
        info3 = self.font_hud.render(f"Total Badak Tertumpuk: {state.stacked_count}", True, (65, 85, 108))
        screen.blit(info1, info1.get_rect(center=(self.width // 2, 318)))
        screen.blit(info2, info2.get_rect(center=(self.width // 2, 355)))
        screen.blit(info3, info3.get_rect(center=(self.width // 2, 385)))

        # Tombol Main Lagi
        retry_color = (48, 165, 82) if self.btn_retry.collidepoint(mouse_pos) else (36, 142, 68)
        pygame.draw.rect(screen, retry_color, self.btn_retry, border_radius=10)
        retry_txt = self.font_hud.render("MAIN LAGI", True, (255, 255, 255))
        screen.blit(retry_txt, retry_txt.get_rect(center=self.btn_retry.center))

        # Tombol Kembali ke Menu
        menu_color = (48, 102, 162) if self.btn_gameover_menu.collidepoint(mouse_pos) else (34, 82, 136)
        pygame.draw.rect(screen, menu_color, self.btn_gameover_menu, border_radius=10)
        menu_txt = self.font_hud.render("KE MENU", True, (255, 255, 255))
        screen.blit(menu_txt, menu_txt.get_rect(center=self.btn_gameover_menu.center))

    #<summary> Helper pembungkus teks multi-baris agar pas di dalam lebar kotak UI
    def _wrap_text(self, font: pygame.font.Font, text: str, max_width: int) -> list[str]:
        words = text.split(" ")
        lines: list[str] = []
        current = ""
        for word in words:
            test = f"{current} {word}".strip()
            if font.size(test)[0] <= max_width:
                current = test
            else:
                if current:
                    lines.append(current)
                current = word
        if current:
            lines.append(current)
        return lines
