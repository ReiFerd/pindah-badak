
import json
import os
import sys
from pathlib import Path


class GameState:
    STORAGE_KEY = "pindah_badak_high_score"

    def __init__(self):
        self.current_screen = "MENU"
        self._save_path = self._get_save_path()
        self.high_score = self._load_high_score()
        self.reset()

    # Menentukan lokasi penyimpanan untuk versi desktop
    def _get_save_path(self) -> Path:
        if sys.platform == "win32":
            base_dir = Path(
                os.environ.get(
                    "APPDATA",
                    str(Path.home() / "AppData" / "Roaming"),
                )
            )
        elif sys.platform == "darwin":
            base_dir = Path.home() / "Library" / "Application Support"
        else:
            base_dir = Path(
                os.environ.get(
                    "XDG_DATA_HOME",
                    str(Path.home() / ".local" / "share"),
                )
            )

        return base_dir / "PindahBadak" / "high_score.json"

    # Membaca dan memvalidasi nilai high score dari JSON
    @staticmethod
    def _parse_high_score(raw_data: str) -> int:
        data = json.loads(raw_data)

        if not isinstance(data, dict):
            return 0

        value = data.get("high_score", 0)

        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            return 0

        return value

    # Memuat high score dari localStorage atau file JSON
    def _load_high_score(self) -> int:
        if sys.platform == "emscripten":
            try:
                from platform import window

                saved_data = window.localStorage.getItem(
                    self.STORAGE_KEY
                )

                if saved_data is None:
                    return 0

                return self._parse_high_score(str(saved_data))

            except Exception:
                return 0

        try:
            if not self._save_path.exists():
                return 0

            raw_data = self._save_path.read_text(encoding="utf-8")
            return self._parse_high_score(raw_data)

        except (OSError, json.JSONDecodeError, TypeError, ValueError):
            return 0

    # Menyimpan high score ke localStorage atau file JSON
    def _save_high_score(self):
        data = json.dumps(
            {"high_score": self.high_score},
            ensure_ascii=True,
        )

        if sys.platform == "emscripten":
            try:
                from platform import window

                window.localStorage.setItem(
                    self.STORAGE_KEY, data
                )

            except Exception:
                pass

            return

        try:
            self._save_path.parent.mkdir(
                parents=True, exist_ok=True
            )

            temporary_path = self._save_path.with_suffix(".tmp")
            temporary_path.write_text(data, encoding="utf-8")
            temporary_path.replace(self._save_path)

        except OSError:
            pass

    # Mengatur ulang data sesi tanpa menghapus high score
    def reset(self):
        self.score = 0
        self.stacked_count = 0
        self.phase = "QUIZ"
        self.is_game_over = False

    # Memulai sesi permainan baru
    def start_game(self):
        self.reset()
        self.current_screen = "PLAYING"

    # Menambah skor dan menyimpan rekor baru secara permanen
    def add_score(self, points: int):
        self.score += points

        if self.score > self.high_score:
            self.high_score = self.score
            self._save_high_score()

    # Menandai sesi permainan berakhir
    def trigger_game_over(self):
        self.is_game_over = True
        self.phase = "GAME_OVER"

    # Kembali ke menu tanpa menghapus high score
    def go_to_menu(self):
        self.current_screen = "MENU"
