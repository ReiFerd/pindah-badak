import math
import random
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


# --- NOMOR 1, 2, 3: TOMBOL MENU (MULAI, CREDIT, KELUAR) ---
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
def draw_highscore_badge(text="SKOR TERBAIK", width=200, height=40, font_size=22):
    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, width, height)
    ctx = cairo.Context(surface)

    ctx.select_font_face("Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(font_size)

    # Bayangan teks
    ctx.set_source_rgba(0.15, 0.0, 0.0, 0.45)
    ctx.move_to(12, 30)
    ctx.show_text(text)

    # Teks utama warna merah
    ctx.set_source_rgb(0.95, 0.15, 0.15)
    ctx.move_to(10, 28)
    ctx.show_text(text)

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

def draw_quiz_bg(width=560, height=420):
    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, width, height)
    ctx = cairo.Context(surface)

    ctx.set_source_rgba(1.0, 0.8, 0.8, 0.95)
    ctx.rectangle(0, 0, width, height)
    ctx.fill_preserve()

    ctx.set_source_rgba(0.9, 0.0, 1.0, 0.95)
    ctx.set_line_width(4)
    ctx.stroke()
    return surface

def draw_quiz_option(label: str, width=240, height=155):
    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, width, height)
    ctx = cairo.Context(surface)

    # Kotak jawaban utama (fill putih keunguan, garis tepi ungu tua)
    ctx.rectangle(2, 2, width - 4, height - 4)
    ctx.set_source_rgb(0.93, 0.90, 0.95)
    ctx.fill_preserve()

    ctx.set_source_rgb(0.35, 0.16, 0.45)
    ctx.set_line_width(4)
    ctx.stroke()

    # Kotak abjad di pojok kiri atas (fill putih agak pink, garis tepi pink)
    ctx.rectangle(16, 16, 28, 28)
    ctx.set_source_rgb(1.0, 0.93, 0.98)
    ctx.fill_preserve()

    ctx.set_source_rgb(0.98, 0.12, 0.82)
    ctx.set_line_width(3)
    ctx.stroke()

    # Huruf abjad warna pink di tengah kotak kecil
    ctx.select_font_face("Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(16)
    ctx.set_source_rgb(0.98, 0.12, 0.82)
    ctx.move_to(24.5, 36)
    ctx.show_text(label)

    return surface

def draw_back_btn(width=42, height=32):
    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, width, height)
    ctx = cairo.Context(surface)

    ctx.set_source_rgb(0.95, 0.15, 0.15)
    ctx.set_line_width(5)

    # Garis batang horizontal (kiri ke kanan)
    ctx.move_to(6, height / 2)
    ctx.line_to(width - 6, height / 2)
    ctx.stroke()

    # Kepala panah bentuk "<" menghadap kiri
    ctx.move_to(width * 0.42, 6)
    ctx.line_to(6, height / 2)
    ctx.line_to(width * 0.42, height - 6)
    ctx.stroke()

    return surface

def draw_quiz_question(width=540, height=70):
    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, width, height)
    ctx = cairo.Context(surface)

    # Kotak pertanyaan (fill putih keunguan, garis tepi ungu tua)
    ctx.rectangle(2, 2, width - 4, height - 4)
    ctx.set_source_rgb(0.93, 0.90, 0.95)
    ctx.fill_preserve()

    ctx.set_source_rgb(0.35, 0.16, 0.45)
    ctx.set_line_width(4)
    ctx.stroke()

    return surface

def draw_score_board(width=140, height=64):
    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, width, height)
    ctx = cairo.Context(surface)

    # Warna dasar kayu cokelat
    ctx.rectangle(3, 3, width - 6, height - 6)
    ctx.set_source_rgb(0.52, 0.30, 0.14)
    ctx.fill_preserve()

    # Bingkai kayu lebih gelap
    ctx.set_source_rgb(0.32, 0.18, 0.07)
    ctx.set_line_width(4)
    ctx.stroke()

    # Garis serat kayu horizontal sederhana
    ctx.set_source_rgb(0.42, 0.24, 0.10)
    ctx.set_line_width(1.5)
    for y_line in [14, 23, 32]:
        ctx.move_to(10, y_line)
        ctx.line_to(width - 10, y_line)
        ctx.stroke()

    # Paku di keempat sudut papan
    ctx.set_source_rgb(0.82, 0.82, 0.84)
    for px, py in [(12, 12), (width - 12, 12), (12, height - 12), (width - 12, height - 12)]:
        ctx.arc(px, py, 3, 0, 2 * math.pi)
        ctx.fill()

    return surface


#<summary> Mengembangkan string awal (axiom) berdasarkan aturan produksi L-System sebanyak N iterasi
def generate_lsystem(axiom: str, rules: dict[str, str], iterations: int) -> str:
    #<summary> Inisialisasi string generasi ke-0 menggunakan aksioma awal
    current = axiom
    #<summary> Melakukan string rewriting secara berulang: simbol yang punya aturan diganti, konstanta tetap dipertahankan
    for _ in range(iterations):
        current = "".join(rules.get(ch, ch) for ch in current)
    #<summary> Mengembalikan rangkaian instruksi simbol hasil akhir ekspansi L-System
    return current

#<summary> Menghasilkan sprite pohon savana prosedural menggunakan algoritma L-System dan Turtle Graphics
def draw_lsystem_tree(width=240, height=220, iterations=4, angle_deg=22.5, seed=10):
    #<summary> Inisialisasi random seed deterministik agar variasi pohon konsisten serta kanvas PyCairo transparan
    rng = random.Random(seed)
    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, width, height)
    ctx = cairo.Context(surface)

    #<summary> Definisi aksioma dan aturan produksi (grammar) L-System untuk membentuk struktur percabangan pohon
    axiom = "X"
    rules = {
        "X": "F+[[X]-X]-F[-FX]+X",
        "F": "FF",
    }
    instructions = generate_lsystem(axiom, rules, iterations)

    #<summary> Menghitung panjang segmen batang dan sudut rotasi agar tinggi pohon proporsional terhadap kanvas
    max_steps = max(1, (2 ** (iterations + 1)) - 2)
    step_length = (height * 0.78) / max_steps
    angle_rad = math.radians(angle_deg)

    #<summary> Mengatur posisi awal pangkal pohon di bagian bawah kanvas dan gaya ujung garis membulat
    ctx.translate(width * 0.46, height - 8)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    depth = 0

    #<summary> Menerjemahkan setiap simbol hasil ekspansi L-System menjadi gerakan menggambar vektor
    for cmd in instructions:
        #<summary> Simbol 'F': Menggambar segmen batang/ranting yang menipis tiap kedalaman cabang lalu memajukan posisi
        if cmd == "F":
            ctx.set_line_width(max(1.4, 6.0 - depth * 0.85))
            ctx.set_source_rgb(0.42, 0.25, 0.12)
            ctx.move_to(0, 0)
            ctx.line_to(0, -step_length)
            ctx.stroke()
            ctx.translate(0, -step_length)

        #<summary> Simbol 'X': Menggambar daun hijau dengan variasi kecerahan dan ukuran di ujung ranting
        elif cmd == "X":
            green = rng.uniform(0.58, 0.76)
            radius = rng.uniform(3.0, 4.6)
            ctx.set_source_rgba(0.22, green, 0.26, 0.92)
            ctx.arc(0, 0, radius, 0, 2 * math.pi)
            ctx.fill()

        #<summary> Simbol '+' dan '-': Memutar orientasi arah tumbuh cabang searah atau berlawanan jarum jam
        elif cmd == "+":
            ctx.rotate(angle_rad)

        elif cmd == "-":
            ctx.rotate(-angle_rad)

        #<summary> Simbol '[' dan ']': Menyimpan (push) dan mengembalikan (pop) matriks transformasi untuk membuat cabang
        elif cmd == "[":
            ctx.save()
            depth += 1

        elif cmd == "]":
            ctx.restore()
            depth = max(0, depth - 1)

    return surface
