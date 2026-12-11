#<summary> Pengelolaan state global permainan, skor aktif, skor terbaik, dan fase gameplay
class GameState:
    #<summary> Inisialisasi layar awal ke MENU dan skor terbaik awal 0
    def __init__(self):
        self.current_screen = "MENU"
        self.high_score = 0
        self.tantangan_high_score = 0
        self.waktu_high_score = 0
        
        self.reset()

    #<summary> Mengatur ulang data sesi permainan baru tanpa menghapus skor terbaik
    def reset(self):
        self.score = 0
        self.stacked_count = 0
        self.phase = "QUIZ"  # QUIZ -> SWING -> FALL -> SETTLE -> QUIZ / GAME_OVER
        self.is_game_over = False

    #<summary> Memulai sesi mode Normal dan pindah ke layar PLAYING
    def start_game(self):
        self.reset()
        self.current_screen = "PLAYING"

    #<summary> Memulai sesi mode Tantangan dan pindah ke layar TANTANGAN
    def start_tantangan(self):
        self.reset()
        self.current_screen = "TANTANGAN"

    #<summary> Memulai sesi mode Kejar Waktu dan pindah ke layar KEJAR_WAKTU
    def start_kejar_waktu(self):
        self.reset()
        self.current_screen = "KEJAR_WAKTU"

    #<summary> Menambah skor dan memperbarui skor terbaik sesuai mode yang dimainkan
    def add_score(self, points: int):
        self.score += points
        if self.current_screen == "TANTANGAN":
            if self.score > self.tantangan_high_score:
                self.tantangan_high_score = self.score
        elif self.current_screen == "KEJAR_WAKTU":
            if self.score > self.waktu_high_score:
                self.waktu_high_score = self.score
        else:
            if self.score > self.high_score:
                self.high_score = self.score

    #<summary> Menandai sesi permainan berakhir (Game Over)
    def trigger_game_over(self):
        self.is_game_over = True
        self.phase = "GAME_OVER"

    #<summary> Kembali ke layar Menu Utama dengan skor terbaik tetap tersimpan
    def go_to_menu(self):
        self.current_screen = "MENU"
