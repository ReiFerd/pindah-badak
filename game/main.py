#<summary> Import asyncio (untuk Pygbag), pygame, GameState, dan seluruh Scene
import asyncio
from pathlib import Path
import pygame
from src.game_scene import GameScene
from src.game_state import GameState
from src.kejarWaktu_scene import KejarWaktuScene
from src.menu_scene import MenuScene
from src.tantangan_scene import TantanganScene


SCREEN_WIDTH = 720
SCREEN_HEIGHT = 720
FPS = 60
AUDIO_DIR = Path(__file__).resolve().parent / "assets" / "audio"
OVERLAP_SECONDS = 2.75


#<summary> Memuat BGM.ogg ke RAM, menghitung interval loop, dan langsung memutarnya
def init_bgm() -> tuple[pygame.mixer.Sound | None, pygame.mixer.Channel | None, float]:
    bgm_path = AUDIO_DIR / "BGM.ogg"
    if not bgm_path.exists():
        print(f"File audio tidak ditemukan: {bgm_path}")
        return None, None, 0.0

    try:
        if not pygame.mixer.get_init():
            pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=2048)
        bgm_sound = pygame.mixer.Sound(str(bgm_path))
        bgm_sound.set_volume(0.5)

        total_duration = bgm_sound.get_length()
        loop_interval = max(1.0, total_duration - OVERLAP_SECONDS)

        bgm_channel = bgm_sound.play(loops=0, fade_ms=500)
        return bgm_sound, bgm_channel, loop_interval
    except pygame.error as err:
        print(f"Gagal memutar BGM: {err}")
        return None, None, 0.0


#<summary> Mengatur volume BGM dan seluruh channel aktif agar mute langsung bereaksi
def apply_mute_state(bgm_sound: pygame.mixer.Sound | None, is_muted: bool):
    target_vol = 0.0 if is_muted else 0.5
    if bgm_sound is not None:
        bgm_sound.set_volume(target_vol)
    if pygame.mixer.get_init():
        for i in range(pygame.mixer.get_num_channels()):
            pygame.mixer.Channel(i).set_volume(target_vol)


async def main():
    pygame.mixer.pre_init(frequency=44100, size=-16, channels=2, buffer=2048)
    pygame.init()

    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Pindah Badak!")
    clock = pygame.time.Clock()

    bgm_sound, bgm_channel, loop_interval = init_bgm()
    bgm_timer = 0.0

    state = GameState()
    menu_scene = MenuScene(SCREEN_WIDTH, SCREEN_HEIGHT)
    game_scene = GameScene(SCREEN_WIDTH, SCREEN_HEIGHT)
    tantangan_scene = TantanganScene(SCREEN_WIDTH, SCREEN_HEIGHT)
    kejar_waktu_scene = KejarWaktuScene(SCREEN_WIDTH, SCREEN_HEIGHT)
    running = True

    while running:
        dt = min(clock.tick(FPS) / 1000.0, 0.05)
        mouse_pos = pygame.mouse.get_pos()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            # Pengaman autoplay browser (Pygbag): mulai putar saat klik/tombol pertama jika sempat tertahan
            if (
                bgm_sound is not None
                and (bgm_channel is None or not bgm_channel.get_busy())
                and event.type in (pygame.MOUSEBUTTONDOWN, pygame.KEYDOWN)
            ):
                bgm_channel = bgm_sound.play(loops=0, fade_ms=300)
                bgm_timer = 0.0
                apply_mute_state(bgm_sound, menu_scene.is_muted)

            if state.current_screen == "MENU":
                clicked = menu_scene.handle_event(event)
                apply_mute_state(bgm_sound, menu_scene.is_muted)

                if clicked == "MULAI":
                    state.start_game()
                    game_scene.reset(state)
                elif clicked == "TANTANGAN":
                    state.start_tantangan()
                    tantangan_scene.reset(
                        state,
                        quiz_time_limit=menu_scene.quiz_time_limit,
                        max_mistakes=menu_scene.max_mistakes,
                    )
                elif clicked == "KEJAR_WAKTU":
                    state.start_kejar_waktu()
                    kejar_waktu_scene.reset(
                        state,
                        session_time_limit=menu_scene.session_time_limit,
                    )
                elif clicked == "KELUAR":
                    running = False

            elif state.current_screen == "PLAYING":
                game_scene.handle_event(event, state)

            elif state.current_screen == "TANTANGAN":
                tantangan_scene.handle_event(event, state)

            elif state.current_screen == "KEJAR_WAKTU":
                kejar_waktu_scene.handle_event(event, state)

        # Picu putaran BGM berikutnya lebih awal agar terjadi crossfade halus
        if bgm_sound is not None and bgm_channel is not None and bgm_channel.get_busy():
            bgm_timer += dt
            if bgm_timer >= loop_interval:
                bgm_timer -= loop_interval
                bgm_channel = bgm_sound.play(loops=0, fade_ms=300)
                apply_mute_state(bgm_sound, menu_scene.is_muted)

        if state.current_screen == "MENU":
            menu_scene.update(dt, mouse_pos)
            menu_scene.draw(
                screen,
                state.high_score,
                state.tantangan_high_score,
                state.waktu_high_score,
            )
        elif state.current_screen == "PLAYING":
            game_scene.update(dt, state)
            game_scene.draw(screen, state, mouse_pos)
        elif state.current_screen == "TANTANGAN":
            tantangan_scene.update(dt, state)
            tantangan_scene.draw(screen, state, mouse_pos)
        elif state.current_screen == "KEJAR_WAKTU":
            kejar_waktu_scene.update(dt, state)
            kejar_waktu_scene.draw(screen, state, mouse_pos)

        pygame.display.flip()
        await asyncio.sleep(0)

    pygame.quit()


if __name__ == "__main__":
    asyncio.run(main())
