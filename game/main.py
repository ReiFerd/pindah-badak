
#<summary> Import asyncio (untuk Pygbag), pygame, GameState, MenuScene, dan GameScene
import asyncio
import pygame
from src.game_scene import GameScene
from src.game_state import GameState
from src.menu_scene import MenuScene


#<summary> Pengaturan ukuran layar 720x720 dan target frame rate 60 FPS
SCREEN_WIDTH = 720
SCREEN_HEIGHT = 720
FPS = 60


#<summary> Fungsi utama yang mengelola perpindahan antara Menu Utama dan Layar Permainan
async def main():
    #<summary> Inisialisasi jendela Pygame, clock, state, MenuScene, dan GameScene
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Pindah Badak!")
    clock = pygame.time.Clock()

    state = GameState()
    menu_scene = MenuScene(SCREEN_WIDTH, SCREEN_HEIGHT)
    game_scene = GameScene(SCREEN_WIDTH, SCREEN_HEIGHT)
    running = True

    #<summary> Loop utama: baca event, update scene aktif, lalu render ke layar
    while running:
        dt = min(clock.tick(FPS) / 1000.0, 0.05)
        mouse_pos = pygame.mouse.get_pos()

        #<summary> Memproses event keluar jendela dan interaksi sesuai layar aktif
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            if state.current_screen == "MENU":
                clicked = menu_scene.handle_event(event)

                # Pilihan mode dari halaman pemilihan mode akan memulai gameplay.
                if clicked in ("CHALLENGE", "TIME_ATTACK"):
                    state.start_game()
                    game_scene.reset(state)
                    game_scene.game_mode = clicked

                elif clicked == "KELUAR":
                    running = False

            elif state.current_screen == "PLAYING":
                game_scene.handle_event(event, state)

        #<summary> Update dan render layar sesuai nilai state.current_screen
        if state.current_screen == "MENU":
            menu_scene.update(dt, mouse_pos)
            menu_scene.draw(screen, state.high_score)
        elif state.current_screen == "PLAYING":
            game_scene.update(dt, state)
            game_scene.draw(screen, state, mouse_pos)

        pygame.display.flip()
        await asyncio.sleep(0)

    pygame.quit()


#<summary> Titik masuk eksekusi program
if __name__ == "__main__":
    asyncio.run(main())
