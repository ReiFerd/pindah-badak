# Pindah Badak! - 2D Educational Stacking Game

Gim edukasi interaktif berbasis Python yang memadukan teknik grafika komputer 2D (Hierarchical Modeling / Scene Graph dan Procedural Generation dengan Pycairo) dengan mekanik penumpukan berpresisi tanpa physics engine eksternal.

## Latar Belakang & Edukasi
Pemain berperan memindahkan badak jawa dari habitat berisiko / berkapasitas jenuh (misalnya Taman Nasional Ujung Kulon / TNUK yang rentan bencana vulkanik Gunung Anak Krakatau dan penyakit) menuju habitat kedua (second habitat, misal wacana Taman Nasional Alas Purwo / TNAP). Setiap perpindahan sukses menyajikan edukasi konservasi satwa langka Indonesia.

## Fitur Utama
1. **Scene Graph (Hierarchical Modeling)**: Relasi poros crane -> tali -> capit -> unit badak.
2. **Procedural Background**: Latar belakang perbukitan dan awan yang digambar secara prosedural dengan Pycairo.
3. **Custom Precision Mechanics**:
   - Ayunan harmonik (pendulum) capit crane.
   - Gravitasi jatuh tanpa external physics engine.
   - Pengecekan offset presisi: jika titik tengah melenceng lebih dari 49% lebar tumpukan bawah, tumpukan runtuh (Game Over).
4. **Modul Edukasi**: Data JSON interaktif memuat fakta daya dukung habitat dan strategi translokasi.

## Cara Instalasi & Menjalankan

1. Buat dan aktifkan virtual environment (`.venv`):
   ```bash
   # Linux / macOS
   python3 -m venv .venv
   source .venv/bin/activate

   # Windows
   python -m venv .venv
   .venv\Scripts\activate
   ```

2. Pasang dependensi:
   ```bash
   pip install -r requirements.txt
   ```

3. Jalankan gim:
   ```bash
   python run.py
   ```

## Kontrol
- `SPASI`: Melepaskan badak dari capit crane.
- `R`: Mengulang permainan (Restart) setelah Game Over.
- `ESC`: Keluar dari permainan.
