import os
import pygame
from src.config import (
    COLOR_BG_SKY,
    COLOR_PANEL_BG,
    COLOR_PANEL_BORDER,
    COLOR_TEXT_ACCENT,
    COLOR_TEXT_PRIMARY,
    FALL_GRAVITY,
    GROUND_Y,
    PLATFORM_HEIGHT,
    PLATFORM_WIDTH,
    PLATFORM_X,
    RHINO_HEIGHT,
    RHINO_WIDTH,
    SCREEN_HEIGHT,
    SCREEN_WIDTH,
)
from src.education.facts_manager import EducationManager
from src.gameplay.crane import Crane
from src.gameplay.rhino import RhinoUnit
from src.graphics.procedural_env import ProceduralEnvironment


class GameEngine:
    """Coordinates input, simulation, precision offset rules, and UI presentation."""

    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Pindah Badak! - Simulasi Translokasi & Konservasi")
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.clock = pygame.time.Clock()
        self.font_large = pygame.font.SysFont("sans-serif", 28, bold=True)
        self.font_mid = pygame.font.SysFont("sans-serif", 20, bold=True)
        self.font_small = pygame.font.SysFont("sans-serif", 16)

        data_path = os.path.join("assets", "data", "education_data.json")
        self.edu_manager = EducationManager(data_path)
        self.environment = ProceduralEnvironment(SCREEN_WIDTH, SCREEN_HEIGHT, GROUND_Y)
        self.crane = Crane()

        self.reset_game()

    def reset_game(self) -> None:
        self.stacked_rhinos: list[RhinoUnit] = []
        self.active_rhino: RhinoUnit | None = None
        self.game_over = False
        self.game_over_reason = ""
        self.score = 0
        self.edu_manager.reset()
        self._spawn_rhino_on_crane()

    def _spawn_rhino_on_crane(self) -> None:
        rx, ry = self.crane.get_rhino_spawn_position(RHINO_WIDTH, RHINO_HEIGHT)
        self.active_rhino = RhinoUnit(rx, ry)

    def handle_input(self) -> bool:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return False
                if event.key == pygame.K_SPACE:
                    if not self.game_over and self.active_rhino and not self.active_rhino.is_falling:
                        self.active_rhino.is_falling = True
                if event.key == pygame.K_r and self.game_over:
                    self.reset_game()
        return True

    def update(self, dt: float) -> None:
        self.crane.update(dt)

        if self.active_rhino:
            if not self.active_rhino.is_falling:
                # Follow crane claw position
                rx, ry = self.crane.get_rhino_spawn_position(RHINO_WIDTH, RHINO_HEIGHT)
                self.active_rhino.x = rx
                self.active_rhino.y = ry
            else:
                self.active_rhino.update(dt, FALL_GRAVITY)
                self._check_landing()

    def _check_landing(self) -> None:
        if not self.active_rhino:
            return

        target_y = GROUND_Y - PLATFORM_HEIGHT - RHINO_HEIGHT if not self.stacked_rhinos else (
            self.stacked_rhinos[-1].top_y - RHINO_HEIGHT
        )

        if self.active_rhino.y >= target_y:
            self.active_rhino.y = target_y
            self.active_rhino.vy = 0.0
            self.active_rhino.is_falling = False

            if not self.stacked_rhinos:
                support_center = PLATFORM_X + PLATFORM_WIDTH / 2.0
                support_width = PLATFORM_WIDTH
            else:
                support_center = self.stacked_rhinos[-1].center_x
                support_width = self.stacked_rhinos[-1].width

            is_aligned, offset = self.active_rhino.check_alignment(support_center, support_width)

            if is_aligned:
                self.active_rhino.is_stacked = True
                self.stacked_rhinos.append(self.active_rhino)
                self.score += 1
                self.edu_manager.advance_fact()
                self._spawn_rhino_on_crane()
            else:
                self.game_over = True
                self.game_over_reason = f"Tumpukan goyah! Offset {offset:.1f}px melampaui batas toleransi 49%."

    def _render_education_panel(self) -> None:
        fact = self.edu_manager.get_current_fact()
        panel_rect = pygame.Rect(30, 20, SCREEN_WIDTH - 60, 95)
        pygame.draw.rect(self.screen, COLOR_PANEL_BG, panel_rect, border_radius=8)
        pygame.draw.rect(self.screen, COLOR_PANEL_BORDER, panel_rect, width=2, border_radius=8)

        topic_surf = self.font_mid.render(f"Fokus Edukasi: {fact['topic']}", True, COLOR_TEXT_ACCENT)
        self.screen.blit(topic_surf, (panel_rect.x + 14, panel_rect.y + 10))

        # Basic text wrap
        words = fact["text"].split(" ")
        line = ""
        y_offset = panel_rect.y + 38
        for word in words:
            test_line = f"{line} {word}".strip()
            if self.font_small.size(test_line)[0] < panel_rect.width - 28:
                line = test_line
            else:
                text_surf = self.font_small.render(line, True, COLOR_TEXT_PRIMARY)
                self.screen.blit(text_surf, (panel_rect.x + 14, y_offset))
                y_offset += 20
                line = word
        if line:
            text_surf = self.font_small.render(line, True, COLOR_TEXT_PRIMARY)
            self.screen.blit(text_surf, (panel_rect.x + 14, y_offset))

    def _render_hud(self) -> None:
        score_surf = self.font_large.render(f"Badak Tertata: {self.score}", True, COLOR_TEXT_PRIMARY)
        self.screen.blit(score_surf, (30, 125))

        hint_surf = self.font_small.render("[SPASI] Lepas Crate | Presisi Offset Maksimal 49%", True, (60, 60, 60))
        self.screen.blit(hint_surf, (30, 160))

        if self.game_over:
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            overlay.fill((20, 20, 20, 180))
            self.screen.blit(overlay, (0, 0))

            over_surf = self.font_large.render("TRANSLOKASI GAGAL (GAME OVER)", True, (255, 90, 80))
            reason_surf = self.font_mid.render(self.game_over_reason, True, (240, 240, 240))
            restart_surf = self.font_small.render("Tekan [R] untuk mencoba kembali simulasi", True, (200, 220, 255))

            self.screen.blit(over_surf, (SCREEN_WIDTH // 2 - over_surf.get_width() // 2, 260))
            self.screen.blit(reason_surf, (SCREEN_WIDTH // 2 - reason_surf.get_width() // 2, 310))
            self.screen.blit(restart_surf, (SCREEN_WIDTH // 2 - restart_surf.get_width() // 2, 360))

    def render(self) -> None:
        self.screen.fill(COLOR_BG_SKY)
        self.environment.draw(self.screen)

        # Draw base sanctuary platform
        pygame.draw.rect(
            self.screen,
            (110, 80, 50),
            (PLATFORM_X, GROUND_Y - PLATFORM_HEIGHT, PLATFORM_WIDTH, PLATFORM_HEIGHT),
            border_radius=4,
        )
        pygame.draw.rect(
            self.screen,
            (70, 50, 30),
            (PLATFORM_X, GROUND_Y - PLATFORM_HEIGHT, PLATFORM_WIDTH, PLATFORM_HEIGHT),
            width=2,
            border_radius=4,
        )

        for rhino in self.stacked_rhinos:
            rhino.draw(self.screen)

        if self.active_rhino:
            self.active_rhino.draw(self.screen)

        self.crane.draw(self.screen)
        self._render_education_panel()
        self._render_hud()

        pygame.display.flip()

    def run(self) -> None:
        running = True
        while running:
            dt = self.clock.tick(60) / 1000.0
            running = self.handle_input()
            if not self.game_over:
                self.update(dt)
            self.render()

        pygame.quit()
