#<summary> Layar mode Tantangan Pindah Badak: timer per soal & batas kesalahan dari pengaturan
from pathlib import Path
import pygame

from src.entities import BlockNode, CameraNode, CraneNode, TowerNode
from src.game_state import GameState
from src.quiz_data import RHINO_CATALOG, QuizManager, QuizQuestion
from src.scene_graph import SceneNode


#<summary> Path folder sprites tempat aset .png dan 5 gambar badak disimpan
SPRITES_DIR = Path(__file__).resolve().parent.parent / "assets" / "sprites"

#<summary> Konstanta warna, ukuran badak, aturan fisika, dan nilai default mode Tantangan
SKY_BLUE = (135, 206, 235)
RHINO_TARGET_WIDTH = 180
MIN_OVERLAP_RATIO = 0.40
MAX_OVERHANG_RATIO = 0.49
CAMERA_TRIGGER_STACK = 3

QUIZ_TIME_LIMIT = 30.0
MAX_MISTAKES = 3


#<summary> Class utama layar mode Tantangan
class TantanganScene:
    #<summary> Inisialisasi Scene Graph, aset .png UI, aset badak .jfif, timer kuis, dan tata letak UI
    def __init__(self, width: int = 720, height: int = 720):
        self.width = width
        self.height = height

        # Font bawaan Pygame-ce (aman untuk web Pygbag)
        self.font_hud = pygame.font.Font(None, 26)
        self.font_hud_big = pygame.font.Font(None, 38)
        self.font_quiz_title = pygame.font.Font(None, 28)
        self.font_quiz_body = pygame.font.Font(None, 23)
        self.font_option = pygame.font.Font(None, 24)
        self.font_badge = pygame.font.Font(None, 20)
        self.font_title = pygame.font.Font(None, 54)

        # Muat aset UI .png dan aset badak .jfif
        self.ui_sprites: dict[str, pygame.Surface] = {}
        self._load_ui_sprites()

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

        # Pengelola kuis, timer per soal, dan batas kesalahan (dapat diubah dari menu pengaturan)
        self.quiz_manager = QuizManager()
        self.current_question: QuizQuestion = self.quiz_manager.next_question()
        self.selected_option: str | None = None
        self.quiz_feedback_state: str | None = None  # "CORRECT", "WRONG", atau "TIMEOUT"
        self.quiz_feedback_timer = 0.0

        self.quiz_time_limit = QUIZ_TIME_LIMIT
        self.max_mistakes = MAX_MISTAKES
        self.question_timer = self.quiz_time_limit
        self.mistakes = 0

        # Timer jeda singkat setelah blok mendarat & teks feedback skor melayang
        self.settle_timer = 0.0
        self.feedback_banner_text = ""
        self.feedback_banner_timer = 0.0
        self.swing_hint_dismissed = False

        # Tata letak tombol UI HUD, kuis, dan Game Over
        self._init_ui_rects()

    #<summary> Memuat seluruh aset UI statis .png yang dipakai di layar mode Tantangan
    def _load_ui_sprites(self):
        self.ui_sprites["btn_back"] = self._load_png("btn_back.png", (42, 32))
        self.ui_sprites["score_board"] = self._load_png("score_board.png", (140, 64))
        self.ui_sprites["quiz_bg"] = self._load_png("quiz_bg.png", (560, 420))
        self.ui_sprites["quiz_question_box"] = self._load_png("quiz_question_box.png", (540, 70))

        for huruf in ("a", "b", "c", "d"):
            self.ui_sprites[f"btn_opsi_{huruf}"] = self._load_png(
                f"btn_opsi_{huruf}.png", (240, 155)
            )

        # Variasi ukuran dari aset .png yang ada untuk status bar tantangan, pratinjau, hint, dan Game Over
        self.ui_sprites["status_box"] = pygame.transform.smoothscale(
            self.ui_sprites["quiz_question_box"], (290, 52)
        )
        self.ui_sprites["preview_box"] = pygame.transform.smoothscale(
            self.ui_sprites["quiz_question_box"], (192, 148)
        )
        self.ui_sprites["hint_box"] = pygame.transform.smoothscale(
            self.ui_sprites["quiz_question_box"], (385, 34)
        )
        self.ui_sprites["gameover_panel"] = pygame.transform.smoothscale(
            self.ui_sprites["quiz_bg"], (440, 275)
        )

    #<summary> Membaca berkas .png dari folder sprites dengan fallback aman
    def _load_png(self, filename: str, fallback_size: tuple[int, int]) -> pygame.Surface:
        path = SPRITES_DIR / filename
        if path.exists():
            return pygame.image.load(str(path)).convert_alpha()

        placeholder = pygame.Surface(fallback_size, pygame.SRCALPHA)
        placeholder.fill((235, 225, 245, 230))
        pygame.draw.rect(placeholder, (90, 40, 115), placeholder.get_rect(), 3)
        return placeholder

    #<summary> Menentukan posisi dan ukuran seluruh elemen UI agar pas dengan dimensi aset .png
    def _init_ui_rects(self):
        self.btn_menu_hud = self.ui_sprites["btn_back"].get_rect(topleft=(16, 16))
        self.status_box_rect = self.ui_sprites["status_box"].get_rect(
            centerx=self.width // 2, top=12
        )
        self.score_board_rect = self.ui_sprites["score_board"].get_rect(
            topright=(self.width - 16, 12)
        )
        self.quiz_bg_rect = self.ui_sprites["quiz_bg"].get_rect(
            centerx=self.width // 2, top=102
        )
        self.quiz_card_rect = self.ui_sprites["quiz_question_box"].get_rect(
            centerx=self.quiz_bg_rect.centerx, top=self.quiz_bg_rect.top + 12
        )

        opt_w, opt_h = self.ui_sprites["btn_opsi_a"].get_size()
        gap_x = 40
        gap_y = 8
        start_x = self.quiz_bg_rect.left + (self.quiz_bg_rect.width - (opt_w * 2 + gap_x)) // 2
        row1_y = self.quiz_card_rect.bottom + 8
        row2_y = row1_y + opt_h + gap_y

        self.option_rects: dict[str, pygame.Rect] = {
            "A": pygame.Rect(start_x, row1_y, opt_w, opt_h),
            "B": pygame.Rect(start_x + opt_w + gap_x, row1_y, opt_w, opt_h),
            "C": pygame.Rect(start_x, row2_y, opt_w, opt_h),
            "D": pygame.Rect(start_x + opt_w + gap_x, row2_y, opt_w, opt_h),
        }

        self.preview_card_rect = pygame.Rect(self.width - 210, self.height - 165, 192, 148)
        self.gameover_panel_rect = self.ui_sprites["gameover_panel"].get_rect(
            center=(self.width // 2, 350)
        )

    #<summary> Memuat seluruh berkas .jfif badak dengan lebar 180px dan tinggi proporsional
    def _load_all_rhinos(self):
        for rhino_id, info in RHINO_CATALOG.items():
            surf = self._load_rhino_jfif(info["sprite"], RHINO_TARGET_WIDTH)
            self.rhino_surfaces[rhino_id] = surf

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

        placeholder = pygame.Surface((target_width, 120), pygame.SRCALPHA)
        placeholder.fill((255, 255, 255))
        pygame.draw.rect(placeholder, (120, 120, 130), placeholder.get_rect(), 3)
        label = self.font_badge.render(filename, True, (40, 40, 50))
        placeholder.blit(label, label.get_rect(center=(target_width // 2, 60)))
        return placeholder

    #<summary> Mengatur ulang seluruh elemen Scene Graph, timer, dan kesalahan sesuai pengaturan saat sesi dimulai
    def reset(
        self,
        state: GameState,
        quiz_time_limit: float | None = None,
        max_mistakes: int | None = None,
    ):
        state.reset()
        self.tower.reset()
        self.camera.reset()

        self.crane.drop_block()
        self.crane.set_difficulty(0)

        if self.falling_block is not None:
            self.world_root.remove_child(self.falling_block)
            self.falling_block = None

        if quiz_time_limit is not None:
            self.quiz_time_limit = float(max(1, int(quiz_time_limit)))
        if max_mistakes is not None:
            self.max_mistakes = max(1, int(max_mistakes))

        self.mistakes = 0
        self.quiz_manager = QuizManager()
        self._prepare_next_quiz(state)
        self.feedback_banner_text = ""
        self.feedback_banner_timer = 0.0
        self.swing_hint_dismissed = False

    #<summary> Menyiapkan soal kuis baru dan mereset timer sesuai durasi pengaturan
    def _prepare_next_quiz(self, state: GameState):
        self.current_question = self.quiz_manager.next_question()
        self.selected_option = None
        self.quiz_feedback_state = None
        self.quiz_feedback_timer = 0.0
        self.question_timer = self.quiz_time_limit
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

    #<summary> Menangani pilihan jawaban A/B/C/D; jawaban salah menambah kesalahan +1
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
                self.mistakes += 1
                self.quiz_feedback_state = "WRONG"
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
            self.swing_hint_dismissed = True
            block, world_pos = self.crane.drop_block()
            if block is not None:
                block.local_pos.update(world_pos.x, world_pos.y)
                block.local_angle = 0.0
                block.velocity_y = 0.0
                block.is_falling = True
                self.world_root.add_child(block)
                self.falling_block = block
                state.phase = "FALL"

    #<summary> Menangani klik di mana saja di layar (atau tombol SPACE/R) untuk mengulang saat Game Over
    def _handle_gameover_event(self, event: pygame.event.Event, state: GameState):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self.reset(state)
        elif event.type == pygame.KEYDOWN and event.key in (pygame.K_SPACE, pygame.K_r):
            self.reset(state)

    #<summary> Memperbarui Scene Graph, timer kuis, batas kesalahan, dan kamera tiap frame
    def update(self, dt: float, state: GameState):
        self.world_root.update(dt)

        if self.feedback_banner_timer > 0.0:
            self.feedback_banner_timer = max(0.0, self.feedback_banner_timer - dt)

        if state.phase == "QUIZ":
            if self.quiz_feedback_state is None:
                self.question_timer = max(0.0, self.question_timer - dt)
                if self.question_timer <= 0.0:
                    self.mistakes += 1
                    self.quiz_feedback_state = "TIMEOUT"
                    self.quiz_feedback_timer = 0.75
            else:
                self.quiz_feedback_timer -= dt
                if self.quiz_feedback_timer <= 0.0:
                    if self.quiz_feedback_state == "CORRECT":
                        self._spawn_rhino_on_crane(self.current_question.rhino_id, state)
                    elif self.mistakes >= self.max_mistakes:
                        state.trigger_game_over()
                    else:
                        self._prepare_next_quiz(state)

        elif state.phase == "FALL" and self.falling_block is not None:
            self._check_falling_block_collision(state)

        elif state.phase == "SETTLE":
            self.settle_timer -= dt
            if self.settle_timer <= 0.0:
                self._prepare_next_quiz(state)

    #<summary> Mengecek pendaratan badak di atas menara (sama seperti mode normal)
    def _check_falling_block_collision(self, state: GameState):
        block = self.falling_block
        assert block is not None

        if block.has_missed:
            screen_top = self.camera.world_to_screen(pygame.math.Vector2(0, block.top)).y
            if screen_top > self.height + 30:
                self.world_root.remove_child(block)
                self.falling_block = None
                state.trigger_game_over()
            return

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
                is_landing_safe = overlap_width >= block.width * MIN_OVERLAP_RATIO
            else:
                max_overhang = target_width * MAX_OVERHANG_RATIO
                terlalu_ke_kanan = block.left > (target_left + max_overhang)
                terlalu_ke_kiri = block.right < (target_right - max_overhang)
                is_landing_safe = not (terlalu_ke_kanan or terlalu_ke_kiri)

            if is_landing_safe:
                block.local_pos.y = target_y - block.height / 2.0
                self.tower.stack_block(block)
                self.falling_block = None
                state.stacked_count = self.tower.count

                offset_x = abs(block.get_world_position().x - target_center_x)
                if self.tower.count > 1 and offset_x <= 16.0:
                    points = 150
                    self.feedback_banner_text = "SEMPURNA! +150"
                else:
                    points = 100
                    self.feedback_banner_text = f"+{points}"

                state.add_score(points)
                self.feedback_banner_timer = 1.0

                if self.tower.count >= CAMERA_TRIGGER_STACK:
                    self.camera.move_up(block.height)

                state.phase = "SETTLE"
                self.settle_timer = 0.50
            else:
                block.has_missed = True
                direction = 1.0 if block.get_world_position().x >= target_center_x else -1.0
                block.angular_velocity = direction * 180.0

    #<summary> Menggambar latar biru langit, seluruh Scene Graph, HUD Tantangan, kuis, dan Game Over
    def draw(self, screen: pygame.Surface, state: GameState, mouse_pos: tuple[int, int]):
        screen.fill(SKY_BLUE)
        self.world_root.draw(screen, self.camera)

        if state.phase == "SWING" and not self.swing_hint_dismissed:
            self._draw_swing_hint(screen)

        if self.feedback_banner_timer > 0.0:
            self._draw_feedback_banner(screen)

        if state.phase == "QUIZ":
            self._draw_quiz_overlay(screen, mouse_pos)

        self._draw_hud(screen, state, mouse_pos)

        if state.phase == "GAME_OVER":
            self._draw_gameover_overlay(screen, state)

    #<summary> Menggambar HUD atas: btn_back, status Waktu & Kesalahan, dan score_board
    def _draw_hud(self, screen: pygame.Surface, state: GameState, mouse_pos: tuple[int, int]):
        back_pos = self.btn_menu_hud.topleft
        if self.btn_menu_hud.collidepoint(mouse_pos):
            back_pos = (back_pos[0] - 2, back_pos[1])
        screen.blit(self.ui_sprites["btn_back"], back_pos)

        screen.blit(self.ui_sprites["status_box"], self.status_box_rect)

        timer_color = (205, 42, 62) if self.question_timer <= 5.0 else (56, 24, 74)
        mistake_color = (
            (205, 42, 62)
            if (self.mistakes > 0 and self.mistakes >= self.max_mistakes - 1)
            else (89, 41, 115)
        )

        timer_surf = self.font_hud.render(f"WAKTU: {self.question_timer:04.1f}s", True, timer_color)
        mistake_surf = self.font_hud.render(
            f"SALAH: {self.mistakes}/{self.max_mistakes}", True, mistake_color
        )

        screen.blit(
            timer_surf,
            timer_surf.get_rect(left=self.status_box_rect.left + 16, centery=self.status_box_rect.centery - 3),
        )
        screen.blit(
            mistake_surf,
            mistake_surf.get_rect(right=self.status_box_rect.right - 16, centery=self.status_box_rect.centery - 3),
        )

        bar_max_w = self.status_box_rect.width - 24
        ratio = min(1.0, self.question_timer / max(1.0, self.quiz_time_limit))
        bar_w = int(bar_max_w * ratio)
        if bar_w > 0:
            bar_surf = pygame.Surface((bar_w, 5))
            bar_surf.fill((225, 55, 75) if self.question_timer <= 5.0 else (245, 40, 195))
            screen.blit(bar_surf, (self.status_box_rect.left + 12, self.status_box_rect.bottom - 10))

        screen.blit(self.ui_sprites["score_board"], self.score_board_rect)

        score_surf = self.font_hud.render(f"SKOR: {state.score}", True, (255, 238, 70))
        best_surf = self.font_badge.render(f"TERBAIK: {state.tantangan_high_score}", True, (255, 245, 225))
        screen.blit(
            score_surf,
            score_surf.get_rect(centerx=self.score_board_rect.centerx, top=self.score_board_rect.top + 12),
        )
        screen.blit(
            best_surf,
            best_surf.get_rect(centerx=self.score_board_rect.centerx, top=self.score_board_rect.top + 37),
        )

        stack_text = f"Badak: {state.stacked_count}"
        stack_shadow = self.font_badge.render(stack_text, True, (25, 45, 75))
        stack_surf = self.font_badge.render(stack_text, True, (255, 255, 255))
        stack_rect = stack_surf.get_rect(
            centerx=self.score_board_rect.centerx, top=self.score_board_rect.bottom + 4
        )
        screen.blit(stack_shadow, (stack_rect.x + 1, stack_rect.y + 1))
        screen.blit(stack_surf, stack_rect)

    #<summary> Menggambar panduan singkat sekali di tengah layar saat fase ayunan pertama
    def _draw_swing_hint(self, screen: pygame.Surface):
        hint_rect = self.ui_sprites["hint_box"].get_rect(
            center=(self.width // 2, self.height // 2)
        )
        screen.blit(self.ui_sprites["hint_box"], hint_rect)
        hint_txt = self.font_badge.render(
            "Klik Layar atau Tekan SPASI untuk Menjatuhkan Badak",
            True,
            (56, 24, 74),
        )
        screen.blit(hint_txt, hint_txt.get_rect(center=hint_rect.center))

    #<summary> Menggambar notifikasi singkat nilai skor saat badak berhasil mendarat
    def _draw_feedback_banner(self, screen: pygame.Surface):
        txt = self.font_hud_big.render(self.feedback_banner_text, True, (255, 242, 85))
        shadow = self.font_hud_big.render(self.feedback_banner_text, True, (25, 45, 75))
        pos = txt.get_rect(center=(self.width // 2, 115))
        screen.blit(shadow, (pos.x + 2, pos.y + 2))
        screen.blit(txt, pos)

    #<summary> Menggambar UI kuis full aset .png: quiz_bg, quiz_question_box, btn_opsi_a..d, dan pratinjau badak
    def _draw_quiz_overlay(self, screen: pygame.Surface, mouse_pos: tuple[int, int]):
        dim = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        dim.fill((12, 32, 56, 115))
        screen.blit(dim, (0, 0))

        q = self.current_question
        rhino_name = RHINO_CATALOG[q.rhino_id]["name"]

        screen.blit(self.ui_sprites["quiz_bg"], self.quiz_bg_rect)

        if self.quiz_feedback_state == "TIMEOUT":
            header_text = f"WAKTU HABIS! SALAH ({self.mistakes}/{self.max_mistakes})"
            header_color = (255, 110, 110)
        else:
            header_text = f"KUIS TANTANGAN: {rhino_name.upper()}"
            header_color = (255, 255, 255)

        header_shadow = self.font_quiz_title.render(header_text, True, (25, 18, 45))
        header_txt = self.font_quiz_title.render(header_text, True, header_color)
        header_pos = header_txt.get_rect(centerx=self.quiz_bg_rect.centerx, bottom=self.quiz_bg_rect.top - 8)
        screen.blit(header_shadow, (header_pos.x + 2, header_pos.y + 2))
        screen.blit(header_txt, header_pos)

        screen.blit(self.ui_sprites["quiz_question_box"], self.quiz_card_rect)

        lines = self._wrap_text(self.font_quiz_body, q.question, self.quiz_card_rect.width - 32)
        line_h = 22
        total_h = len(lines) * line_h
        start_y = self.quiz_card_rect.centery - total_h // 2
        for i, line in enumerate(lines):
            line_surf = self.font_quiz_body.render(line, True, (56, 24, 74))
            screen.blit(
                line_surf,
                line_surf.get_rect(centerx=self.quiz_card_rect.centerx, top=start_y + i * line_h),
            )

        for key in ("A", "B", "C", "D"):
            rect = self.option_rects[key]
            hovered = rect.collidepoint(mouse_pos) and self.quiz_feedback_state is None

            screen.blit(self.ui_sprites[f"btn_opsi_{key.lower()}"], rect)

            overlay_color = None
            if self.selected_option == key and self.quiz_feedback_state == "CORRECT":
                overlay_color = (55, 200, 90, 95)
            elif self.quiz_feedback_state == "WRONG":
                if self.selected_option == key:
                    overlay_color = (230, 60, 60, 95)
                elif key == q.answer:
                    overlay_color = (55, 200, 90, 95)
            elif self.quiz_feedback_state == "TIMEOUT":
                overlay_color = (230, 60, 60, 55)
            elif hovered:
                overlay_color = (255, 255, 255, 65)

            if overlay_color is not None:
                tint = pygame.Surface(rect.size, pygame.SRCALPHA)
                tint.fill(overlay_color)
                screen.blit(tint, rect.topleft)

            opt_lines = self._wrap_text(self.font_option, q.options[key], rect.width - 32)
            opt_line_h = 24
            opt_total_h = len(opt_lines) * opt_line_h
            text_area_center_y = rect.top + 96
            opt_start_y = text_area_center_y - opt_total_h // 2
            for i, line in enumerate(opt_lines):
                opt_surf = self.font_option.render(line, True, (56, 24, 74))
                screen.blit(
                    opt_surf,
                    opt_surf.get_rect(centerx=rect.centerx, top=opt_start_y + i * opt_line_h),
                )

        screen.blit(self.ui_sprites["preview_box"], self.preview_card_rect)

        preview_img = self.rhino_previews[q.rhino_id]
        img_rect = preview_img.get_rect(
            center=(self.preview_card_rect.centerx, self.preview_card_rect.y + 60)
        )
        screen.blit(preview_img, img_rect)

        caption = self.font_badge.render(rhino_name, True, (56, 24, 74))
        screen.blit(
            caption,
            caption.get_rect(center=(self.preview_card_rect.centerx, self.preview_card_rect.bottom - 20)),
        )

    #<summary> Menggambar layar Game Over mode Tantangan
    def _draw_gameover_overlay(self, screen: pygame.Surface, state: GameState):
        dim = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        dim.fill((10, 22, 40, 165))
        screen.blit(dim, (0, 0))

        screen.blit(self.ui_sprites["gameover_panel"], self.gameover_panel_rect)

        title = self.font_title.render("GAME OVER", True, (205, 42, 62))
        screen.blit(title, title.get_rect(center=(self.width // 2, 255)))

        info1 = self.font_hud_big.render(f"Skor Akhir: {state.score}", True, (56, 24, 74))
        info2 = self.font_hud.render(
            f"Skor Terbaik Tantangan: {state.tantangan_high_score}", True, (89, 41, 115)
        )
        info3 = self.font_hud.render(
            f"Kesalahan: {self.mistakes}/{self.max_mistakes}  |  Badak: {state.stacked_count}",
            True,
            (89, 41, 115),
        )
        retry_hint = self.font_badge.render(
            "Klik di mana saja pada layar untuk bermain lagi", True, (130, 52, 165)
        )

        screen.blit(info1, info1.get_rect(center=(self.width // 2, 312)))
        screen.blit(info2, info2.get_rect(center=(self.width // 2, 348)))
        screen.blit(info3, info3.get_rect(center=(self.width // 2, 378)))
        screen.blit(retry_hint, retry_hint.get_rect(center=(self.width // 2, 432)))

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
