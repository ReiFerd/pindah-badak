from pathlib import Path
import procedural_cairo as pc

# Mengarah ke stack-builder-project/game/assets/sprites/
OUT_DIR = Path(__file__).resolve().parent.parent / "game" / "assets" / "sprites"


def build_all():
    assets = {
        # Latar belakang
        "bg_sky.webp": pc.draw_sky_background(720, 720),

        # Tombol menu (Nomor 1, 2, 3)
        "btn_mulai.webp": pc.draw_menu_button("MULAI", width=230, height=54),
        "btn_pertanyaan.webp": pc.draw_menu_button("PERTANYAAN", width=230, height=54),
        "btn_keluar.webp": pc.draw_menu_button(
            "KELUAR", width=180, height=48, bg_color=(0.95, 0.45, 0.35)
        ),

        # Judul & label (Nomor 4 & 6)
        "title_wood.webp": pc.draw_wood_banner("Pindah Badak!", width=360, height=70),
        "label_highscore.webp": pc.draw_highscore_badge("SKOR TERBAIK"),

        # Elemen dekorasi & ikon (Nomor 5, 7, 8)
        "sun.webp": pc.draw_sun(size=180),
        "btn_settings.webp": pc.draw_gear_icon(size=56),
        "cloud.webp": pc.draw_cloud(width=180, height=90),
    }

    for filename, surface in assets.items():
        output_path = OUT_DIR / filename
        pc.save_to_webp(surface, output_path)
        print(f"[OK] {filename}")

    print(f"\nSelesai! Semua aset tersimpan di: {OUT_DIR}")


if __name__ == "__main__":
    build_all()
