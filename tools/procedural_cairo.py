import cairo

import math
from pathlib import Path
import cairo
from PIL import Image


def save_to_webp(surface: cairo.ImageSurface, output_path: Path):
    """Menyimpan Cairo surface menjadi file .webp transparan."""
    surface.flush()
    w, h = surface.get_width(), surface.get_height()
    img = Image.frombuffer("RGBA", (w, h), surface.get_data(), "raw", "BGRa", 0, 1)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(output_path, format="WEBP", quality=90)


def draw_centered_text(ctx: cairo.Context, text: str, width: float, height: float, font_size: int, color=(1, 1, 1)):
    """Helper sederhana untuk menulis teks tepat di tengah kotak."""
    ctx.select_font_face("Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(font_size)
    ext = ctx.text_extents(text)
    x = (width - ext.width) / 2 - ext.x_bearing
    y = (height - ext.height) / 2 - ext.y_bearing
    ctx.move_to(x, y)
    ctx.set_source_rgb(*color)
    ctx.show_text(text)


# --- LATAR BELAKANG: BIRU LANGIT (720x720) ---
def draw_sky_background(width=720, height=720):
    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, width, height)
    ctx = cairo.Context(surface)

    grad = cairo.LinearGradient(0, 0, 0, height)
    grad.add_color_stop_rgb(0.0, 0.35, 0.72, 0.96)  # Biru langit atas
    grad.add_color_stop_rgb(1.0, 0.72, 0.90, 1.00)  # Biru cerah bawah
    ctx.rectangle(0, 0, width, height)
    ctx.set_source(grad)
    ctx.fill()
    return surface


# --- NOMOR 1, 2, 3: TOMBOL MENU (MULAI, PERTANYAAN, KELUAR) ---
def draw_menu_button(text: str, width=240, height=56, bg_color=(1.0, 0.78, 0.18)):
    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, width, height)
    ctx = cairo.Context(surface)

    # Badan tombol
    ctx.rectangle(4, 4, width - 8, height - 8)
    ctx.set_source_rgb(*bg_color)
    ctx.fill_preserve()

    # Garis tepi putih
    ctx.set_source_rgb(1.0, 1.0, 1.0)
    ctx.set_line_width(4)
    ctx.stroke()

    # Teks tombol
    draw_centered_text(ctx, text, width, height, font_size=24, color=(0.25, 0.16, 0.05))
    return surface


# --- NOMOR 4: PAPAN KAYU JUDUL "Pindah Badak!" ---
def draw_wood_banner(title="Pindah Badak!", width=380, height=76):
    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, width, height)
    ctx = cairo.Context(surface)

    # Warna dasar kayu cokelat
    ctx.rectangle(4, 4, width - 8, height - 8)
    ctx.set_source_rgb(0.52, 0.30, 0.14)
    ctx.fill_preserve()

    # Bingkai kayu lebih gelap
    ctx.set_source_rgb(0.32, 0.18, 0.07)
    ctx.set_line_width(5)
    ctx.stroke()

    # Garis serat kayu horizontal sederhana
    ctx.set_source_rgb(0.42, 0.24, 0.10)
    ctx.set_line_width(2)
    for y_line in [22, 38, 54]:
        ctx.move_to(14, y_line)
        ctx.line_to(width - 14, y_line)
        ctx.stroke()

    # Paku di keempat sudut papan
    ctx.set_source_rgb(0.82, 0.82, 0.84)
    for px, py in [(16, 16), (width - 16, 16), (16, height - 16), (width - 16, height - 16)]:
        ctx.arc(px, py, 4, 0, 2 * math.pi)
        ctx.fill()

    # Pengaturan font & posisi tengah untuk teks judul
    ctx.select_font_face("Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(34)
    ext = ctx.text_extents(title)
    tx = (width - ext.width) / 2 - ext.x_bearing
    ty = (height - ext.height) / 2 - ext.y_bearing

    # Buat jalur (path) teks agar bisa diberi outline + isi kuning cerah
    ctx.move_to(tx, ty)
    ctx.text_path(title)

    # Isi teks warna kuning emas cerah
    ctx.set_source_rgb(1.0, 0.88, 0.12)
    ctx.fill_preserve()

    # Garis tepi teks cokelat gelap supaya tulisan tajam dan menonjol
    ctx.set_source_rgb(0.24, 0.12, 0.03)
    ctx.set_line_width(2.0)
    ctx.stroke()

    return surface


# --- NOMOR 5: MATAHARI ---
def draw_sun(size=180):
    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, size, size)
    ctx = cairo.Context(surface)
    cx, cy = size / 2, size / 2
    radius = 38

    # 8 Sinar segitiga mengelilingi matahari
    ctx.set_source_rgb(1.0, 0.78, 0.10)
    for i in range(8):
        angle = i * (2 * math.pi / 8)
        ctx.save()
        ctx.translate(cx, cy)
        ctx.rotate(angle)
        ctx.move_to(0, -radius - 32)   
        ctx.line_to(-12, -radius - 8)  
        ctx.line_to(12, -radius - 8)   
        ctx.close_path()
        ctx.fill()
        ctx.restore()

    # Lingkaran inti matahari
    ctx.arc(cx, cy, radius, 0, 2 * math.pi)
    ctx.set_source_rgb(1.0, 0.86, 0.20)
    ctx.fill_preserve()
    ctx.set_source_rgb(0.95, 0.68, 0.05)
    ctx.set_line_width(4)
    ctx.stroke()
    return surface


# --- NOMOR 6: LABEL SKOR TERBAIK ---
def draw_highscore_badge(text="SKOR TERBAIK", font_size=22):
    # Hitung ukuran teks terlebih dahulu menggunakan surface sementara
    tmp_surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, 1, 1)
    tmp_ctx = cairo.Context(tmp_surface)
    tmp_ctx.select_font_face("Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    tmp_ctx.set_font_size(font_size)
    ext = tmp_ctx.text_extents(text)

    padding = 10
    width = math.ceil(ext.width) + (padding * 2)
    height = math.ceil(ext.height) + (padding * 2)

    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, width, height)
    ctx = cairo.Context(surface)
    ctx.select_font_face("Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(font_size)

    x = padding - ext.x_bearing
    y = padding - ext.y_bearing

    # 1. Drop shadow halus
    ctx.move_to(x + 2, y + 2.5)
    ctx.text_path(text)
    ctx.set_source_rgba(0.15, 0.0, 0.0, 0.45)
    ctx.fill()

    # 2. Outline putih agar kontras di atas background langit biru
    ctx.move_to(x, y)
    ctx.text_path(text)
    ctx.set_source_rgba(1.0, 1.0, 1.0, 0.95)
    ctx.set_line_width(3.0)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.stroke_preserve()

    # 3. Warna teks gradasi merah
    grad = cairo.LinearGradient(0, y + ext.y_bearing, 0, y + ext.y_bearing + ext.height)
    grad.add_color_stop_rgb(0.0, 1.0, 0.25, 0.20)
    grad.add_color_stop_rgb(1.0, 0.78, 0.05, 0.05)
    ctx.set_source(grad)
    ctx.fill()

    return surface

# --- NOMOR 7: IKON PENGATURAN (GEAR) ---
def draw_gear_icon(size=56):
    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, size, size)
    ctx = cairo.Context(surface)
    cx, cy = size / 2, size / 2

    # 8 Gigi roda di sekeliling lingkaran
    ctx.set_source_rgb(0.30, 0.35, 0.42)
    for i in range(8):
        angle = i * (2 * math.pi / 8)
        ctx.save()
        ctx.translate(cx, cy)
        ctx.rotate(angle)
        ctx.rectangle(-4, -23, 8, 10)
        ctx.fill()
        ctx.restore()

    # Lingkaran utama gear
    ctx.arc(cx, cy, 16, 0, 2 * math.pi)
    ctx.fill()

    # Lubang tengah gear (dihapus jadi transparan)
    ctx.set_operator(cairo.OPERATOR_CLEAR)
    ctx.arc(cx, cy, 7, 0, 2 * math.pi)
    ctx.fill()
    ctx.set_operator(cairo.OPERATOR_OVER)
    return surface


# --- NOMOR 8: AWAN ---
def draw_cloud(width=180, height=90):
    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, width, height)
    ctx = cairo.Context(surface)

    # Gabungan 4 lingkaran membentuk gumpalan awan
    circles = [
        (50, 56, 26),
        (85, 42, 34),
        (122, 48, 28),
        (145, 60, 20),
    ]
    ctx.set_source_rgba(1.0, 1.0, 1.0, 0.95)
    for cx, cy, r in circles:
        ctx.arc(cx, cy, r, 0, 2 * math.pi)
        ctx.fill()

    # Alas datar di bagian bawah awan
    ctx.rectangle(50, 56, 95, 26)
    ctx.fill()
    return surface


if __name__ == "__main__":
    OUT_DIR = Path(__file__).resolve().parent.parent / "game" / "assets" / "sprites"

    save_to_webp(draw_sky_background(720, 720), OUT_DIR / "bg_sky.webp")
    save_to_webp(draw_menu_button("MULAI", width=230, height=54), OUT_DIR / "btn_mulai.webp")
    save_to_webp(draw_menu_button("PERTANYAAN", width=230, height=54), OUT_DIR / "btn_pertanyaan.webp")
    save_to_webp(draw_menu_button("KELUAR", width=180, height=48, bg_color=(0.95, 0.45, 0.35)), OUT_DIR / "btn_keluar.webp")
    save_to_webp(draw_wood_banner("Pindah Badak!", width=360, height=70), OUT_DIR / "title_wood.webp")
    save_to_webp(draw_sun(180), OUT_DIR / "sun.webp")
    save_to_webp(draw_highscore_badge("SKOR TERBAIK"), OUT_DIR / "label_highscore.webp")
    save_to_webp(draw_gear_icon(56), OUT_DIR / "btn_settings.webp")
    save_to_webp(draw_cloud(180, 90), OUT_DIR / "cloud.webp")

    print("Semua aset menu berhasil dibuat di:", OUT_DIR)
