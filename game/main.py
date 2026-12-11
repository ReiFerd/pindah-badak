#<summary> Import asyncio (untuk Pygbag), pygame, GameState, dan seluruh Scene
import asyncio
import pygame
from src.game_scene import GameScene
from src.game_state import GameState
from src.kejarWaktu_scene import KejarWaktuScene
from src.menu_scene import MenuScene
from src.tantangan_scene import TantanganScene


SCREEN_WIDTH = 720
SCREEN_HEIGHT = 720
FPS = 60


async def main():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Pindah Badak!")
    clock = pygame.time.Clock()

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

            if state.current_screen == "MENU":
                clicked = menu_scene.handle_event(event)
                if clicked == "MULAI":
                    state.start_game()
                    game_scene.reset(state)
                elif clicked == "TANTANGAN":
                    state.start_tantangan()
                    tantangan_scene.reset(state)
                elif clicked == "KEJAR_WAKTU":
                    state.start_kejar_waktu()
                    kejar_waktu_scene.reset(state)
                elif clicked == "KELUAR":
                    running = False

            elif state.current_screen == "PLAYING":
                game_scene.handle_event(event, state)

            elif state.current_screen == "TANTANGAN":
                tantangan_scene.handle_event(event, state)

            elif state.current_screen == "KEJAR_WAKTU":
                kejar_waktu_scene.handle_event(event, state)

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
