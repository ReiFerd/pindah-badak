#<summary> Pengelolaan state global permainan, skor aktif, skor terbaik, dan fase gameplay
class GameState:
    #<summary> Inisialisasi layar awal ke MENU dan skor terbaik awal 0
    def __init__(self):
        self.current_screen = "MENU"
        self.high_score = 0
        self.reset()

    #<summary> Mengatur ulang data sesi permainan baru tanpa menghapus high_score
    def reset(self):
        self.score = 0
        self.stacked_count = 0
        self.phase = "QUIZ"  # QUIZ -> SWING -> FALL -> SETTLE -> QUIZ / GAME_OVER
        self.is_game_over = False

    #<summary> Memulai sesi permainan baru dan pindah ke layar PLAYING
    def start_game(self):
        self.reset()
        self.current_screen = "PLAYING"

    #<summary> Menambah skor dan otomatis memperbarui high_score bila terlampaui
    def add_score(self, points: int):
        self.score += points
        if self.score > self.high_score:
            self.high_score = self.score

    #<summary> Menandai sesi permainan berakhir (Game Over)
    def trigger_game_over(self):
        self.is_game_over = True
        self.phase = "GAME_OVER"

    #<summary> Kembali ke layar Menu Utama dengan high_score tetap tersimpan
    def go_to_menu(self):
        self.current_screen = "MENU"
