from pathlib import Path
from PIL import Image
import cairo
import procedural_cairo as pc

OUTPUT_DIR = Path(__file__).resolve().parent.parent / "game" / "assets" / "sprites"


def cairo_surface_to_pil(surface: cairo.ImageSurface) -> Image.Image:
    width = surface.get_width()
    height = surface.get_height()
    data = surface.get_data()
    return Image.frombuffer("RGBA", (width, height), data, "raw", "BGRA", 0, 1)


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    assets = {
        # Latar belakang
        "bg_sky.png": pc.draw_sky_background(720, 720),

        # Tombol menu
        "btn_mulai.png": pc.draw_menu_button("NORMAL", width=230, height=54),
        "btn_tantangan.png": pc.draw_menu_button("TANTANGAN", width=230, height=54),
        "btn_waktu.png": pc.draw_menu_button("KEJAR WAKTU", width=230, height=54),
        "btn_credit.png": pc.draw_menu_button("CREDIT", width=230, height=54),
        "btn_keluar.png": pc.draw_menu_button(
            "KELUAR", width=180, height=48, bg_color=(0.95, 0.45, 0.35)
        ),

        # Judul & label
        "title_wood.png": pc.draw_wood_banner("Pindah Badak!", width=360, height=70),
        "label_highscore.png": pc.draw_highscore_badge("SKOR TERBAIK"),

        # Elemen dekorasi & ikon
        "sun.png": pc.draw_sun(size=180),
        "btn_settings.png": pc.draw_gear_icon(size=56),
        "cloud.png": pc.draw_cloud(width=180, height=90),

        # Elemen Quiz
        "quiz_bg.png": pc.draw_quiz_bg(width=560, height=420),
        "btn_opsi_a.png": pc.draw_quiz_option("a", width=240, height=155),
        "btn_opsi_b.png": pc.draw_quiz_option("b", width=240, height=155),
        "btn_opsi_c.png": pc.draw_quiz_option("c", width=240, height=155),
        "btn_opsi_d.png": pc.draw_quiz_option("d", width=240, height=155),
        "btn_back.png": pc.draw_back_btn(width=42, height=32),
        "quiz_question_box.png": pc.draw_quiz_question(width=540, height=70),
        "score_board.png": pc.draw_score_board(width=140, height=64),

        "tree_1.png": pc.draw_lsystem_tree(width=240, height=220, iterations=3, angle_deg=45.0, seed=10),
        "tree_2.png": pc.draw_lsystem_tree(width=240, height=220, iterations=4, angle_deg=40.5, seed=20),
        "tree_3.png": pc.draw_lsystem_tree(width=240, height=220, iterations=3, angle_deg=43.5, seed=22),
        "tree_4.png": pc.draw_lsystem_tree(width=240, height=220, iterations=4, angle_deg=44.5, seed=15),
    }

    for filename, surface in assets.items():
        img = cairo_surface_to_pil(surface)
        out_path = OUTPUT_DIR / filename
        img.save(out_path, format="PNG")
        print(f"Generated: {out_path}")


if __name__ == "__main__":
    main()
