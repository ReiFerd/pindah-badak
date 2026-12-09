
#<summary> Layar gameplay utama Pindah Badak: Scene Graph crane, kuis pilihan ganda, kamera, dan skor
from pathlib import Path
import pygame

from src.entities import BlockNode, CameraNode, CraneNode, TowerNode
from src.game_state import GameState
from src.quiz_data import RHINO_CATALOG, QuizManager, QuizQuestion
from src.scene_graph import SceneNode
from src.procedural import ParticleSystem


#<summary> Path folder sprites tempat 5 gambar .jfif badak disimpan
SPRITES_DIR = Path(__file__).resolve().parent.parent / "assets" / "sprites"

#<summary> Konstanta warna, ukuran badak, dan parameter gameplay
SKY_BLUE = (135, 206, 235)
RHINO_TARGET_WIDTH = 180
MIN_OVERLAP_RATIO = 0.30
MAX_OVERHANG_RATIO = 0.49
CAMERA_TRIGGER_STACK = 4
INITIAL_QUIZ_TIME = 10.0
QUIZ_TIME_BONUS = 5.0
MAX_FAILED_ANSWERS = 3
TIME_ATTACK_DURATION = 180.0  # 3 menit


#<summary> Class utama layar permainan
class GameScene:
    #<summary> Inisialisasi Scene Graph, aset badak, kuis, font, dan UI
    def __init__(self, width: int = 720, height: int = 720):
        self.width = width
        self.height = height

        self.font_hud = pygame.font.Font(None, 30)
        self.font_hud_big = pygame.font.Font(None, 38)
        self.font_quiz_title = pygame.font.Font(None, 28)
        self.font_quiz_body = pygame.font.Font(None, 27)
        self.font_option = pygame.font.Font(None, 24)
        self.font_badge = pygame.font.Font(None, 22)
        self.font_hud_small = pygame.font.Font(None, 18)
        self.font_title = pygame.font.Font(None, 54)

        # Cache gambar badak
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

        # Sistem partikel visual; dibatasi agar efek tetap ringan.
        self.particle_system = ParticleSystem(max_particles=80)

        # Pengelola kuis
        self.quiz_manager = QuizManager()

        # Mode permainan
        self.game_mode = "CHALLENGE"

        # Timer masing-masing mode
        self.quiz_time_limit = INITIAL_QUIZ_TIME
        self.quiz_timer = self.quiz_time_limit
        self.time_attack_remaining = TIME_ATTACK_DURATION

        # Penghitung kegagalan
        self.failed_answers = 0
        self.max_failed_answers = MAX_FAILED_ANSWERS
        self.game_over_reason: str | None = None

        self.current_question: QuizQuestion = self.quiz_manager.next_question()
        self.selected_option: str | None = None
        self.quiz_feedback_state: str | None = None
        self.quiz_feedback_timer = 0.0

        # Timer jeda dan feedback skor
        self.settle_timer = 0.0
        self.feedback_banner_text = ""
        self.feedback_banner_timer = 0.0

        self._init_ui_rects()

    #<summary> Mengatur posisi dan ukuran elemen UI
    def _init_ui_rects(self):
        self.btn_menu_hud = pygame.Rect(16, 16, 98, 36)

        self.quiz_card_rect = pygame.Rect(70, 155, 580, 155)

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

        self.preview_card_rect = pygame.Rect(
            self.width - 210, self.height - 165, 192, 148
        )

        self.btn_retry = pygame.Rect(
            self.width // 2 - 175, 420, 165, 52
        )
        self.btn_gameover_menu = pygame.Rect(
            self.width // 2 + 10, 420, 165, 52
        )

    #<summary> Memuat seluruh gambar badak
    def _load_all_rhinos(self):
        for rhino_id, info in RHINO_CATALOG.items():
            surf = self._load_rhino_jfif(
                info["sprite"], RHINO_TARGET_WIDTH
            )
            self.rhino_surfaces[rhino_id] = surf

            pw, ph = surf.get_size()
            scale = min(160 / pw, 95 / ph)
            preview_size = (
                max(1, int(pw * scale)),
                max(1, int(ph * scale)),
            )
            self.rhino_previews[rhino_id] = pygame.transform.smoothscale(
                surf, preview_size
            )

    #<summary> Memuat gambar badak dengan format JPEG
    def _load_rhino_jfif(
        self, filename: str, target_width: int
    ) -> pygame.Surface:
        path = SPRITES_DIR / filename

        if path.exists():
            with open(path, "rb") as file_obj:
                raw_img = pygame.image.load(
                    file_obj, "rhino.jpg"
                ).convert_alpha()

            orig_w, orig_h = raw_img.get_size()
            target_height = max(
                1, int(round(orig_h * (target_width / orig_w)))
            )
            return pygame.transform.smoothscale(
                raw_img, (target_width, target_height)
            )

        # Placeholder jika gambar tidak ditemukan
        placeholder = pygame.Surface(
            (target_width, 120), pygame.SRCALPHA
        )
        placeholder.fill((255, 255, 255))
        pygame.draw.rect(
            placeholder, (120, 120, 130),
            placeholder.get_rect(), 3
        )
        label = self.font_badge.render(
            filename, True, (40, 40, 50)
        )
        placeholder.blit(
            label,
            label.get_rect(center=(target_width // 2, 60))
        )
        return placeholder

    #<summary> Mengatur ulang seluruh elemen permainan
    def reset(self, state: GameState):
        state.reset()
        self.tower.reset()
        self.camera.reset()

        self.crane.drop_block()
        self.crane.set_difficulty(0)

        if self.falling_block is not None:
            self.world_root.remove_child(self.falling_block)
            self.falling_block = None

        # Bersihkan efek partikel dari sesi sebelumnya.
        self.particle_system.clear()

        self.quiz_manager = QuizManager()

        # Reset seluruh timer
        self.quiz_time_limit = INITIAL_QUIZ_TIME
        self.quiz_timer = self.quiz_time_limit
        self.time_attack_remaining = TIME_ATTACK_DURATION

        self.failed_answers = 0
        self.game_over_reason = None

        self._prepare_next_quiz(state)

        self.feedback_banner_text = ""
        self.feedback_banner_timer = 0.0

    #<summary> Mengambil pertanyaan baru
    def _prepare_next_quiz(self, state: GameState):
        self.current_question = self.quiz_manager.next_question()
        self.selected_option = None
        self.quiz_feedback_state = None
        self.quiz_feedback_timer = 0.0

        self.quiz_timer = self.quiz_time_limit
        state.phase = "QUIZ"

    #<summary> Memasang badak pada crane
    def _spawn_rhino_on_crane(
        self, rhino_id: str, state: GameState
    ):
        surface = self.rhino_surfaces[rhino_id]
        block = BlockNode(rhino_id=rhino_id, surface=surface)

        self.crane.set_difficulty(self.tower.count)
        self.crane.load_block(block)

        state.phase = "SWING"

    #<summary> Memproses input permainan sesuai fase
    def handle_event(
        self, event: pygame.event.Event, state: GameState
    ):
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

    #<summary> Menangani jawaban pilihan A/B/C/D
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
                self.failed_answers += 1
                self.quiz_feedback_timer = 0.70

    #<summary> Menjatuhkan badak dari crane
    def _handle_swing_event(
        self, event: pygame.event.Event, state: GameState
    ):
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

    #<summary> Menangani tombol Main Lagi dan Kembali ke Menu
    def _handle_gameover_event(
        self, event: pygame.event.Event, state: GameState
    ):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.btn_retry.collidepoint(event.pos):
                self.reset(state)
            elif self.btn_gameover_menu.collidepoint(event.pos):
                state.go_to_menu()

        elif event.type == pygame.KEYDOWN and event.key in (
            pygame.K_SPACE, pygame.K_r
        ):
            self.reset(state)

    #<summary> Memperbarui timer, Scene Graph, dan logika gameplay
    def update(self, dt: float, state: GameState):
        self.world_root.update(dt)

        # Perbarui seluruh partikel aktif.
        self.particle_system.update(dt)

        if self.feedback_banner_timer > 0.0:
            self.feedback_banner_timer = max(
                0.0, self.feedback_banner_timer - dt
            )

        # TIME ATTACK:
        # Timer global berjalan pada semua fase gameplay.
        if (
            self.game_mode == "TIME_ATTACK"
            and state.phase != "GAME_OVER"
        ):
            self.time_attack_remaining = max(
                0.0, self.time_attack_remaining - dt
            )

            if self.time_attack_remaining <= 0.0:
                self.game_over_reason = "TIME_UP"
                state.trigger_game_over()
                return

        # Fase QUIZ
        if state.phase == "QUIZ":
            if self.quiz_feedback_state is not None:
                self.quiz_feedback_timer -= dt

                if self.quiz_feedback_timer <= 0.0:
                    if self.quiz_feedback_state == "CORRECT":
                        self._spawn_rhino_on_crane(
                            self.current_question.rhino_id, state
                        )

                    elif self.failed_answers >= self.max_failed_answers:
                        state.trigger_game_over()

                    else:
                        self._prepare_next_quiz(state)

            elif self.game_mode == "CHALLENGE":
                # Timer pertanyaan hanya berjalan pada Challenge Mode.
                self.quiz_timer = max(0.0, self.quiz_timer - dt)

                if self.quiz_timer <= 0.0:
                    self.failed_answers += 1

                    if self.failed_answers >= self.max_failed_answers:
                        state.trigger_game_over()
                    else:
                        self._prepare_next_quiz(state)

            # Pada Time Attack, tidak ada timer untuk setiap soal.

        # Fase FALL
        elif state.phase == "FALL" and self.falling_block is not None:
            self._check_falling_block_collision(state)

        # Fase SETTLE
        elif state.phase == "SETTLE":
            self.settle_timer -= dt

            if self.settle_timer <= 0.0:
                self._prepare_next_quiz(state)

    #<summary> Memeriksa keseimbangan badak saat jatuh
    def _check_falling_block_collision(self, state: GameState):
        block = self.falling_block
        assert block is not None

        if block.has_missed:
            screen_top = self.camera.world_to_screen(
                pygame.math.Vector2(0, block.top)
            ).y

            if screen_top > self.height + 30:
                self.world_root.remove_child(block)
                self.falling_block = None
                state.trigger_game_over()

            return

        # Menentukan bidang pendaratan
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

        if block.bottom >= target_y:
            if self.tower.count == 0:
                overlap_left = max(block.left, target_left)
                overlap_right = min(block.right, target_right)
                overlap_width = overlap_right - overlap_left

                is_landing_safe = (
                    overlap_width >= block.width * MIN_OVERLAP_RATIO
                )

            else:
                max_overhang = target_width * MAX_OVERHANG_RATIO
                terlalu_ke_kanan = (
                    block.left > (target_left + max_overhang)
                )
                terlalu_ke_kiri = (
                    block.right < (target_right - max_overhang)
                )

                is_landing_safe = not (
                    terlalu_ke_kanan or terlalu_ke_kiri
                )

            if is_landing_safe:
                block.local_pos.y = target_y - block.height / 2.0
                self.tower.stack_block(block)
                self.falling_block = None

                state.stacked_count = self.tower.count

                # Efek debu muncul di titik badak menyentuh permukaan tumpukan.
                block_screen_pos = self.camera.world_to_screen(block.get_world_position())
                impact_position = (
                    block_screen_pos.x,
                    block_screen_pos.y + block.height / 2.0 - 4.0,
                )
                self.particle_system.emit_dust(impact_position, count=8)

                # Perhitungan skor
                offset_x = abs(
                    block.get_world_position().x - target_center_x
                )

                if self.tower.count > 1 and offset_x <= 16.0:
                    points = 150
                    self.feedback_banner_text = "SEMPURNA! +150"
                    # Kilauan tambahan menandai pendaratan sempurna.
                    self.particle_system.emit_sparkles(
                        (block_screen_pos.x, block_screen_pos.y), count=10
                    )
                else:
                    points = 100
                    self.feedback_banner_text = f"+{points}"

                state.add_score(points)
                self.feedback_banner_timer = 1.0

                # Bonus waktu Challenge ditambahkan ke sisa waktu saat
                # pemain menjawab benar, bukan ke batas waktu awal soal.
                # Timer berhenti selama fase crane dan penyusunan badak.
                if self.game_mode == "CHALLENGE":
                    self.quiz_time_limit = self.quiz_timer + QUIZ_TIME_BONUS

                # Pergerakan kamera
                if self.tower.count >= CAMERA_TRIGGER_STACK:
                    self.camera.move_up(block.height)

                state.phase = "SETTLE"
                self.settle_timer = 0.50

            else:
                block.has_missed = True

                # Serpihan muncul ketika badak pertama kali dinyatakan meleset.
                missed_screen_pos = self.camera.world_to_screen(block.get_world_position())
                self.particle_system.emit_fragments(
                    (missed_screen_pos.x, missed_screen_pos.y + block.height / 2.0),
                    count=8,
                )

                direction = (
                    1.0
                    if block.get_world_position().x >= target_center_x
                    else -1.0
                )
                block.angular_velocity = direction * 180.0

    #<summary> Menggambar seluruh tampilan gameplay
    def draw(
        self,
        screen: pygame.Surface,
        state: GameState,
        mouse_pos: tuple[int, int]
    ):
        screen.fill(SKY_BLUE)

        self.world_root.draw(screen, self.camera)

        # Render partikel di atas objek gameplay.
        self.particle_system.draw(screen)

        if state.phase == "SWING":
            self._draw_swing_hint(screen)

        if self.feedback_banner_timer > 0.0:
            self._draw_feedback_banner(screen)

        if state.phase == "QUIZ":
            self._draw_quiz_overlay(screen, mouse_pos)

        self._draw_hud(screen, state, mouse_pos)

        if state.phase == "GAME_OVER":
            self._draw_gameover_overlay(screen, state, mouse_pos)

    #<summary> Menggambar HUD skor di kanan atas dan timer Time Attack di kiri atas
    def _draw_hud(
        self,
        screen: pygame.Surface,
        state: GameState,
        mouse_pos: tuple[int, int]
    ):
        # Tombol Menu tetap berada di kiri atas.
        menu_hovered = self.btn_menu_hud.collidepoint(mouse_pos)
        btn_color = (
            (42, 92, 148) if menu_hovered else (30, 72, 120)
        )

        pygame.draw.rect(
            screen, btn_color, self.btn_menu_hud, border_radius=8
        )
        pygame.draw.rect(
            screen, (255, 255, 255), self.btn_menu_hud,
            2, border_radius=8
        )

        menu_txt = self.font_hud.render(
            "MENU", True, (255, 255, 255)
        )
        screen.blit(
            menu_txt, menu_txt.get_rect(center=self.btn_menu_hud.center)
        )

        # Panel skor tetap di kanan atas dengan padding yang lebih lega.
        # Panel dibuat lebih pendek agar tidak memasuki area ayunan crane.
        score_panel = pygame.Rect(
            self.width - 236, 5, 220, 60
        )

        pygame.draw.rect(
            screen, (24, 58, 98), score_panel, border_radius=10
        )
        pygame.draw.rect(
            screen, (255, 255, 255), score_panel,
            2, border_radius=10
        )

        score_surf = self.font_hud.render(
            f"SKOR: {state.score}", True, (255, 238, 70)
        )
        screen.blit(
            score_surf,
            (score_panel.x + 12, score_panel.y + 4)
        )

        # Rekor dan jumlah badak dibuat dua kolom agar tidak saling berhimpitan.
        stats_font = self.font_hud_small
        best_surf = stats_font.render(
            f"REKOR: {state.high_score}", True, (225, 240, 255)
        )
        rhino_surf = stats_font.render(
            f"BADAK: {state.stacked_count}", True, (225, 240, 255)
        )

        available_width = score_panel.width - 24
        while (
            best_surf.get_width() + rhino_surf.get_width() + 12 > available_width
            and stats_font.get_height() > 14
        ):
            stats_font = pygame.font.Font(
                None, max(14, stats_font.get_height() - 1)
            )
            best_surf = stats_font.render(
                f"REKOR: {state.high_score}", True, (225, 240, 255)
            )
            rhino_surf = stats_font.render(
                f"BADAK: {state.stacked_count}", True, (225, 240, 255)
            )

        stats_y = score_panel.y + 37
        screen.blit(
            best_surf,
            (score_panel.x + 12, stats_y)
        )
        screen.blit(
            rhino_surf,
            (score_panel.right - 12 - rhino_surf.get_width(), stats_y)
        )

        # Timer Time Attack ditempatkan di baris atas, di antara tombol Menu
        # dan panel skor, sehingga tidak menutupi objek badak yang diayun.
        if self.game_mode == "TIME_ATTACK":
            self._draw_time_attack_timer(screen)

    #<summary> Menggambar timer keseluruhan Time Attack di area atas tengah-kiri
    def _draw_time_attack_timer(self, screen: pygame.Surface):
        timer_rect = pygame.Rect(132, 5, 172, 60)
        timer_color = (
            (190, 65, 65)
            if self.time_attack_remaining <= 30.0
            else (24, 58, 98)
        )

        pygame.draw.rect(
            screen, timer_color, timer_rect, border_radius=10
        )
        pygame.draw.rect(
            screen, (255, 255, 255), timer_rect,
            2, border_radius=10
        )

        remaining = max(
            0, int(self.time_attack_remaining + 0.999)
        )
        minutes, seconds = divmod(remaining, 60)

        label = self.font_hud_small.render(
            "TIME ATTACK", True, (225, 240, 255)
        )
        time_text = self.font_hud.render(
            f"{minutes:02d}:{seconds:02d}",
            True,
            (255, 238, 70),
        )

        screen.blit(
            label,
            label.get_rect(
                center=(timer_rect.centerx, timer_rect.y + 15)
            )
        )
        screen.blit(
            time_text,
            time_text.get_rect(
                center=(timer_rect.centerx, timer_rect.y + 42)
            )
        )

    #<summary> Menggambar panduan menjatuhkan badak
    def _draw_swing_hint(self, screen: pygame.Surface):
        hint_bg = pygame.Rect(
            self.width // 2 - 195, self.height - 46, 390, 32
        )

        pygame.draw.rect(
            screen, (24, 58, 98), hint_bg, border_radius=16
        )

        hint_txt = self.font_badge.render(
            "Klik Layar atau Tekan SPASI untuk Menjatuhkan Badak",
            True,
            (255, 255, 255),
        )

        screen.blit(
            hint_txt, hint_txt.get_rect(center=hint_bg.center)
        )

    #<summary> Menggambar feedback skor
    def _draw_feedback_banner(self, screen: pygame.Surface):
        txt = self.font_hud_big.render(
            self.feedback_banner_text, True, (255, 242, 85)
        )
        shadow = self.font_hud_big.render(
            self.feedback_banner_text, True, (25, 45, 75)
        )

        pos = txt.get_rect(center=(self.width // 2, 115))

        screen.blit(shadow, (pos.x + 2, pos.y + 2))
        screen.blit(txt, pos)

    #<summary> Menggambar tampilan kuis dan pilihan jawaban
    def _draw_quiz_overlay(
        self,
        screen: pygame.Surface,
        mouse_pos: tuple[int, int]
    ):
        dim = pygame.Surface(
            (self.width, self.height), pygame.SRCALPHA
        )
        dim.fill((12, 32, 56, 115))
        screen.blit(dim, (0, 0))

        q = self.current_question
        rhino_name = RHINO_CATALOG[q.rhino_id]["name"]

        # Card kuis
        pygame.draw.rect(
            screen, (250, 252, 255),
            self.quiz_card_rect, border_radius=16
        )
        pygame.draw.rect(
            screen, (36, 92, 152),
            self.quiz_card_rect, 4, border_radius=16
        )

        header_x = self.quiz_card_rect.x + 16
        header_y = self.quiz_card_rect.y - 16

        # Timer dan indikator kegagalan memiliki posisi tetap di sisi kanan.
        timer_rect = pygame.Rect(
            self.quiz_card_rect.right - 232,
            header_y,
            102,
            32,
        )

        # Lebar header mengikuti panjang nama badak, tetapi tidak boleh
        # memasuki area timer dan indikator kegagalan.
        header_label = f"KUIS: {rhino_name.upper()}"
        header_font = self.font_quiz_title
        header_txt = header_font.render(
            header_label, True, (255, 255, 255)
        )
        max_header_width = timer_rect.x - header_x - 12
        available_text_width = max_header_width - 24

        if header_txt.get_width() > available_text_width:
            adjusted_size = max(
                18,
                int(header_font.get_height() * available_text_width / header_txt.get_width()),
            )
            header_font = pygame.font.Font(None, adjusted_size)
            header_txt = header_font.render(
                header_label, True, (255, 255, 255)
            )

        header_width = min(
            max_header_width,
            max(180, header_txt.get_width() + 24),
        )
        header_rect = pygame.Rect(
            header_x, header_y, header_width, 32
        )

        pygame.draw.rect(
            screen, (36, 92, 152),
            header_rect, border_radius=12
        )
        screen.blit(
            header_txt,
            header_txt.get_rect(center=header_rect.center)
        )

        # Challenge menampilkan timer pertanyaan.
        # Time Attack menggunakan label bebas waktu.

        failure_rect = pygame.Rect(
            timer_rect.right + 8,
            header_rect.y,
            106,
            32,
        )

        if self.game_mode == "CHALLENGE":
            remaining_seconds = max(
                0, int(self.quiz_timer + 0.999)
            )

            timer_color = (
                (190, 65, 65)
                if self.quiz_timer <= 3.0
                else (36, 92, 152)
            )

            timer_label = f"{remaining_seconds} DETIK"

        else:
            timer_color = (36, 92, 152)
            timer_label = "BEBAS WAKTU"

        pygame.draw.rect(
            screen, timer_color, timer_rect, border_radius=12
        )

        timer_font = self.font_badge
        timer_txt = timer_font.render(
            timer_label, True, (255, 255, 255)
        )
        if timer_txt.get_width() > timer_rect.width - 10:
            adjusted_size = max(
                15,
                int(timer_font.get_height() * (timer_rect.width - 10) / timer_txt.get_width()),
            )
            timer_font = pygame.font.Font(None, adjusted_size)
            timer_txt = timer_font.render(
                timer_label, True, (255, 255, 255)
            )

        screen.blit(
            timer_txt, timer_txt.get_rect(center=timer_rect.center)
        )

        pygame.draw.rect(
            screen, (36, 92, 152),
            failure_rect, border_radius=12
        )

        failure_txt = self.font_badge.render(
            f"GAGAL {self.failed_answers}/{self.max_failed_answers}",
            True,
            (255, 255, 255),
        )

        screen.blit(
            failure_txt,
            failure_txt.get_rect(center=failure_rect.center)
        )

        # Teks pertanyaan
        lines = self._wrap_text(
            self.font_quiz_body,
            q.question,
            self.quiz_card_rect.width - 44,
        )

        total_h = len(lines) * 30
        start_y = self.quiz_card_rect.centery - total_h // 2 + 6

        for i, line in enumerate(lines):
            line_surf = self.font_quiz_body.render(
                line, True, (28, 42, 62)
            )

            screen.blit(
                line_surf,
                line_surf.get_rect(
                    centerx=self.quiz_card_rect.centerx,
                    y=start_y + i * 30,
                )
            )

        # Pilihan jawaban A/B/C/D
        for key in ("A", "B", "C", "D"):
            rect = self.option_rects[key]
            hovered = (
                rect.collidepoint(mouse_pos)
                and self.quiz_feedback_state is None
            )

            bg_color = (
                (232, 244, 255) if hovered else (255, 255, 255)
            )
            border_color = (
                (42, 110, 180) if hovered else (80, 125, 170)
            )

            # Feedback jawaban
            if (
                self.selected_option == key
                and self.quiz_feedback_state == "CORRECT"
            ):
                bg_color = (195, 245, 200)
                border_color = (38, 150, 62)

            elif (
                self.selected_option == key
                and self.quiz_feedback_state == "WRONG"
            ):
                bg_color = (255, 205, 205)
                border_color = (198, 46, 46)

            pygame.draw.rect(
                screen, bg_color, rect, border_radius=12
            )
            pygame.draw.rect(
                screen, border_color, rect, 3, border_radius=12
            )

            badge_rect = pygame.Rect(
                rect.x + 10, rect.centery - 16, 32, 32
            )

            pygame.draw.rect(
                screen, border_color, badge_rect, border_radius=8
            )

            badge_txt = self.font_option.render(
                key, True, (255, 255, 255)
            )

            screen.blit(
                badge_txt,
                badge_txt.get_rect(center=badge_rect.center)
            )

            opt_lines = self._wrap_text(
                self.font_option,
                q.options[key],
                rect.width - 60,
            )

            opt_total_h = len(opt_lines) * 22
            opt_start_y = rect.centery - opt_total_h // 2

            for i, line in enumerate(opt_lines):
                opt_surf = self.font_option.render(
                    line, True, (25, 38, 55)
                )

                screen.blit(
                    opt_surf,
                    (badge_rect.right + 10, opt_start_y + i * 22)
                )

        # Preview gambar badak
        pygame.draw.rect(
            screen, (255, 255, 255),
            self.preview_card_rect, border_radius=14
        )
        pygame.draw.rect(
            screen, (36, 92, 152),
            self.preview_card_rect, 3, border_radius=14
        )

        preview_img = self.rhino_previews[q.rhino_id]

        img_rect = preview_img.get_rect(
            center=(
                self.preview_card_rect.centerx,
                self.preview_card_rect.y + 60,
            )
        )

        screen.blit(preview_img, img_rect)

        caption = self.font_badge.render(
            rhino_name, True, (30, 58, 95)
        )

        screen.blit(
            caption,
            caption.get_rect(
                center=(
                    self.preview_card_rect.centerx,
                    self.preview_card_rect.bottom - 20,
                )
            ),
        )

    #<summary> Menggambar layar Game Over
    def _draw_gameover_overlay(
        self,
        screen: pygame.Surface,
        state: GameState,
        mouse_pos: tuple[int, int]
    ):
        dim = pygame.Surface(
            (self.width, self.height), pygame.SRCALPHA
        )
        dim.fill((10, 22, 40, 165))
        screen.blit(dim, (0, 0))

        panel = pygame.Rect(
            self.width // 2 - 210, 210, 420, 290
        )

        pygame.draw.rect(
            screen, (248, 251, 255), panel, border_radius=18
        )
        pygame.draw.rect(
            screen, (36, 92, 152), panel, 4, border_radius=18
        )

        title_text = (
            "WAKTU HABIS!"
            if self.game_over_reason == "TIME_UP"
            else "GAME OVER"
        )

        title = self.font_title.render(
            title_text, True, (205, 52, 52)
        )

        screen.blit(
            title, title.get_rect(center=(self.width // 2, 260))
        )

        info1 = self.font_hud_big.render(
            f"Skor Akhir: {state.score}",
            True,
            (28, 48, 74),
        )

        info2 = self.font_hud.render(
            f"Skor Terbaik: {state.high_score}",
            True,
            (42, 92, 148),
        )

        info3 = self.font_hud.render(
            f"Total Badak Tertumpuk: {state.stacked_count}",
            True,
            (65, 85, 108),
        )

        screen.blit(
            info1, info1.get_rect(center=(self.width // 2, 318))
        )
        screen.blit(
            info2, info2.get_rect(center=(self.width // 2, 355))
        )
        screen.blit(
            info3, info3.get_rect(center=(self.width // 2, 385))
        )

        # Tombol Main Lagi
        retry_color = (
            (48, 165, 82)
            if self.btn_retry.collidepoint(mouse_pos)
            else (36, 142, 68)
        )

        pygame.draw.rect(
            screen, retry_color, self.btn_retry, border_radius=10
        )

        retry_txt = self.font_hud.render(
            "MAIN LAGI", True, (255, 255, 255)
        )

        screen.blit(
            retry_txt,
            retry_txt.get_rect(center=self.btn_retry.center)
        )

        # Tombol Kembali ke Menu
        menu_color = (
            (48, 102, 162)
            if self.btn_gameover_menu.collidepoint(mouse_pos)
            else (34, 82, 136)
        )

        pygame.draw.rect(
            screen, menu_color,
            self.btn_gameover_menu, border_radius=10
        )

        menu_txt = self.font_hud.render(
            "KE MENU", True, (255, 255, 255)
        )

        screen.blit(
            menu_txt,
            menu_txt.get_rect(center=self.btn_gameover_menu.center)
        )

    #<summary> Helper pembungkus teks multi-baris
    def _wrap_text(
        self,
        font: pygame.font.Font,
        text: str,
        max_width: int
    ) -> list[str]:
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
