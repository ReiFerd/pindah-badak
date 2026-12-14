# Pindah Badak

**Pindah Badak** adalah gim *stack builder* dan kuis edukasi berbasis Python (`pygame-ce` dan `pygbag`) yang mengenalkan 5 spesies badak yang masih hidup di dunia (*Rhinocerotidae*). Aset grafis gim ini dibuat melalui pendekatan *procedural modelling* menggunakan PyCairo, lalu di-*bake* menjadi sprite ringan agar siap dijalankan di browser.

---

## Struktur Workspace

```text
pindah-badak/
├── tools/
│   ├── procedural_cairo.py
│   └── build_assets.py
├── game/
│   ├── main.py
│   ├── assets/
│   │   ├── sprites/
│   │   └── audio/
│   └── src/
│       ├── __init__.py
│       ├── scene_graph.py
│       ├── entities.py
│       ├── game_state.py
│       ├── menu_scene.py
│       ├── game_scene.py
│       ├── tantangan_scene.py
│       └── kejarWaktu_scene.py
└── requirements.txt
```

### Penjelasan Direktori & Berkas

#### 1. Akar Proyek & Utilitas Lokal (`tools/`)
Bagian ini digunakan pada tahap pengembangan lokal dan **tidak** ikut dibundel ke dalam hasil *build* web oleh Pygbag.

| Path | Deskripsi |
| :--- | :--- |
| `requirements.txt` | Daftar dependensi Python yang dibutuhkan proyek (`pygame-ce`, `pycairo`, `pillow`, dan `pygbag`). |
| `tools/` | Direktori skrip bantu lokal untuk pembuatan dan pengolahan aset sebelum gim dijalankan atau di-*build*. |
| `tools/procedural_cairo.py` | Modul fungsi *procedural modelling* berbasis PyCairo untuk menggambar bentuk dan grafis vektor secara terprogram. |
| `tools/build_assets.py` | Skrip *asset pipeline* yang merender keluaran PyCairo melalui Pillow dan menyimpannya sebagai sprite siap pakai di `game/assets/sprites/*.png`. |

#### 2. Direktori Gim & Aset (`game/`)
Direktori utama aplikasi yang menjadi folder target saat menjalankan perintah *build* web (`pygbag game`).

| Path | Deskripsi |
| :--- | :--- |
| `game/main.py` | Titik masuk (*entry point*) utama aplikasi. Wajib bernama `main.py` dan berada di akar folder `game/` agar dikenali oleh Pygbag. |
| `game/assets/sprites/` | Menyimpan berkas gambar sprite hasil *baking* dari PyCairo dalam format `.png`. |
| `game/assets/audio/` | Menyimpan aset efek suara dan musik latar. Wajib menggunakan format `.ogg` demi kompatibilitas penuh pada *build* web Pygbag. |

#### 3. Kode Sumber Inti (`game/src/`)
Berisi arsitektur *scene graph*, entitas gim, logika permainan, serta pengaturan setiap layar (*scene*).

| Path | Deskripsi |
| :--- | :--- |
| `game/src/__init__.py` | Berkas inisialisasi paket Python agar seluruh modul di dalam `src/` dapat diimpor secara modular. |
| `game/src/scene_graph.py` | Mendefinisikan kelas dasar `SceneNode` serta sistem transformasi hierarki (posisi, rotasi, dan relasi induk-anak antarobjek). |
| `game/src/entities.py` | Mendefinisikan entitas utama permainan, meliputi `TowerNode`, `BlockNode`, `CraneNode`, dan `CameraNode`. |
| `game/src/game_state.py` | Mengelola status dan logika inti gim, termasuk mekanisme *stack builder*, perhitungan skor, dan fisika ayunan *crane*. |
| `game/src/menu_scene.py` | Mengatur antarmuka dan navigasi menu utama (pemilihan mode permainan dan akses ke fitur gim). |
| `game/src/game_scene.py` | Mengelola jalannya layar permainan utama pada mode normal. |
| `game/src/tantangan_scene.py` | Mengelola layar mode **Tantangan**, termasuk skenario misi khusus atau integrasi kuis badak. |
| `game/src/kejarWaktu_scene.py` | Mengelola layar mode **Kejar Waktu** (*time attack*) dengan mekanisme permainan berbatas waktu. |

---

## Panduan Instalasi & Menjalankan Proyek

1. **Buat virtual environment (`.venv`):**
   * **Windows:**
     ```bash
     python -m venv .venv
     ```
   * **Linux / macOS:**
     ```bash
     python3 -m venv .venv
     ```

2. **Aktifkan virtual environment (`.venv`):**
   * **Windows (Command Prompt / CMD):**
     ```cmd
     .venv\Scripts\activate
     ```
   * **Windows (PowerShell):**
     ```powershell
     .venv\Scripts\Activate.ps1
     ```
   * **Linux / macOS:**
     ```bash
     source .venv/bin/activate
     ```
   > **Catatan:** Pastikan awalan `(.venv)` sudah muncul di baris terminal sebelum lanjut ke langkah berikutnya.

3. **Instalasi dependensi:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Generate / *baking* aset sprite secara lokal:**
   ```bash
   python tools/build_assets.py
   ```

5. **Menjalankan gim secara langsung di jendela desktop:**
   * **Windows:**
     ```bash
     python game\main.py
     ```
   * **Linux / macOS:**
     ```bash
     python game/main.py
     ```
6. **Menjalankan atau mem-build versi web dengan Pygbag:**
   ```bash
   pygbag game
   ```
   Setelah server lokal berjalan, buka `http://localhost:8000` di browser untuk memainkan gim.

---

## Informasi Bank Soal Kuis

Kuis edukasi di dalam gim mencakup **103 soal pilihan ganda** yang terbagi untuk 5 spesies badak (*Rhinocerotidae*):

| No | Spesies | Nama Ilmiah | Jumlah Soal |
| :---: | :--- | :--- | :---: |
| 1 | Badak Putih | *Ceratotherium simum* | 26 |
| 2 | Badak Hitam | *Diceros bicornis* | 23 |
| 3 | Badak Sumatera | *Dicerorhinus sumatrensis* | 23 |
| 4 | Badak India | *Rhinoceros unicornis* | 19 |
| 5 | Badak Jawa | *Rhinoceros sondaicus* | 12 |
| | **Total** | | **103** |

---

## Sumber Data & Kredit Dataset

Data yang digunakan untuk menyusun pertanyaan dan fakta kuis mengenai 5 spesies badak (*Rhinocerotidae*) pada repositori ini bersumber dari beberapa basis data ilmiah dan repositori terbuka berikut. Seluruh hak cipta dan kredit atas data mentah tetap dimiliki oleh masing-masing penulis dan pengelola asli.

### 1. COMBINE (Coalesced Mammal Database of Intrinsic and Extrinsic Traits)
Digunakan sebagai referensi utama untuk data sifat biologis dan ekologis mamalia yang selaras dengan taksonomi IUCN Red List.

- **Tautan:** [https://doi.org/10.6084/m9.figshare.13028255](https://doi.org/10.6084/m9.figshare.13028255)
- **Lisensi:** [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
- **Sitasi:**
  > Soria, C., Pacifici, M., Stephen, S., Di Marco, M., & Rondinini, C. (2021). *COMBINE: a Coalesced Mammal Database of Intrinsic and Extrinsic Traits* (Version 4) [Dataset]. figshare. https://doi.org/10.6084/m9.figshare.13028255

### 2. AnAge: The Animal Ageing and Longevity Database
Digunakan sebagai referensi data kuantitatif terkait umur maksimal (*longevity*), masa kehamilan, kematangan seksual, dan bobot tubuh pada spesies badak.

- **Tautan:** [https://genomics.senescence.info/download.html#anage](https://genomics.senescence.info/download.html#anage)
- **Sitasi:**
  > Human Ageing Genomic Resources (HAGR). *AnAge: The Animal Ageing and Longevity Database*. Diakses pada Desember 2026 dari https://genomics.senescence.info/download.html#anage

### 3. animal-fun-facts-dataset
Digunakan sebagai referensi tambahan untuk menyusun fakta unik dan pertanyaan trivia ringan mengenai badak.

- **Tautan:** [https://github.com/ekohrt/animal-fun-facts-dataset](https://github.com/ekohrt/animal-fun-facts-dataset)
- **Sitasi:**
  > ekohrt. *animal-fun-facts-dataset* [GitHub repository]. Diakses pada Desember 2026 dari https://github.com/ekohrt/animal-fun-facts-dataset

> **Catatan Penggunaan:** Data dari sumber-sumber di atas telah disaring khusus untuk famili *Rhinocerotidae* (5 spesies badak yang masih hidup), diterjemahkan, dan diadaptasi ke dalam format pertanyaan kuis pilihan ganda untuk keperluan edukasi.

---

## Sumber Gambar

Seluruh referensi visual spesies badak berasal dari dokumentasi terbuka dan lembaga konservasi berikut:

| Spesies | Sumber | Tautan |
| :--- | :--- | :--- |
| Badak India | Wikimedia Commons | [Indian_rhinoceros_(Rhinoceros_unicornis)_1.jpg](<https://commons.wikimedia.org/wiki/File:Indian_rhinoceros_(Rhinoceros_unicornis)_1.jpg>) |
| Badak Hitam | Wikimedia Commons | [Diceros_bicornis_-_profile_-_Etosha_2014.jpg](https://commons.wikimedia.org/wiki/File:Diceros_bicornis_-_profile_-_Etosha_2014.jpg) |
| Badak Putih | Wikimedia Commons | [Adult_White_Rhinoceros_(Ceratotherium_simum_simum)_(CWPG).jpg](<https://commons.wikimedia.org/wiki/File:Adult_White_Rhinoceros_(Ceratotherium_simum_simum)_(CWPG).jpg>) |
| Badak Jawa | KSDAE Kementerian Kehutanan | [Galeri Foto KSDAE](https://ksdae.kehutanan.go.id/galeri/foto/48747c5a-ba26-46e6-b98a-8124bea50a0e/) |
| Badak Sumatera | Yayasan Badak Indonesia (YABI) | [Ulang Tahun Badak Sumatera Andatu ke-6 Tahun](https://badak.or.id/ulang-tahun-badak-sumatera-andatu-ke-6-tahun/) |
