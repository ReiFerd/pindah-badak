#<summary> Modul data kuis dummy yang scalable dan katalog 5 spesies badak beserta nama file .png-nya
from dataclasses import dataclass
import random

#<summary> Katalog pemetaan ID badak ke nama tampilan dan nama berkas sprite .png
RHINO_CATALOG: dict[str, dict[str, str]] = {
    "sumatera": {
        "name": "Badak Sumatera",
        "sprite": "badak-sumatera.png",
    },
    "jawa": {
        "name": "Badak Jawa",
        "sprite": "badak-jawa.png",
    },
    "india": {
        "name": "Badak India",
        "sprite": "badak-india.png",
    },
    "hitam": {
        "name": "Badak Hitam",
        "sprite": "badak-hitam.png",
    },
    "putih": {
        "name": "Badak Putih",
        "sprite": "badak-putih.png",
    },
}

#<summary> Struktur satu soal pilihan ganda (A/B/C/D) yang terhubung ke satu spesies badak
@dataclass(frozen=True)
class QuizQuestion:
    rhino_id: str
    question: str
    options: dict[str, str]  # Kunci wajib: "A", "B", "C", "D"
    answer: str              # Jawaban benar: "A", "B", "C", atau "D"

#<summary> Bank soal dummy yang mudah ditambah, diubah, atau dipindahkan ke JSON
QUIZ_BANK: list[QuizQuestion] = [
    QuizQuestion(
        rhino_id="putih",
        question="Apa nama ilmiah dari Badak Putih?",
        options={
            "A": "Rhinoceros sondaicus",
            "B": "Ceratotherium simum",
            "C": "Diceros bicornis",
            "D": "Dicerorhinus sumatrensis",
        },
        answer="B",
    ),
    QuizQuestion(
        rhino_id="putih",
        question="Apa nama umum dalam bahasa Inggris untuk spesies Ceratotherium simum?",
        options={
            "A": "Great Indian rhinoceros",
            "B": "Black rhinoceros",
            "C": "White rhinoceros",
            "D": "Greater one-horned rhinoceros",
        },
        answer="C",
    ),
    QuizQuestion(
        rhino_id="putih",
        question="Badak Putih berasal dari wilayah biogeografi (biogeographical realm) mana?",
        options={
            "A": "Afrotropical",
            "B": "Indomalayan",
            "C": "Neotropical",
            "D": "Palearctic",
        },
        answer="A",
    ),
    QuizQuestion(
        rhino_id="putih",
        question="Berapakah berat tubuh dewasa (adult mass) Badak Putih?",
        options={
            "A": "1.450.000 gram (1.450 kg)",
            "B": "850.000 gram (850 kg)",
            "C": "3.600.000 gram (3.600 kg)",
            "D": "2.230.000 gram (2.230 kg)",
        },
        answer="D",
    ),
    QuizQuestion(
        rhino_id="putih",
        question="Berapakah panjang tubuh dewasa (adult body length) Badak Putih?",
        options={
            "A": "2.150,5 mm (sekitar 2,15 meter)",
            "B": "3.393,405 mm (sekitar 3,39 meter)",
            "C": "4.820,25 mm (sekitar 4,82 meter)",
            "D": "1.980,75 mm (sekitar 1,98 meter)",
        },
        answer="B",
    ),
    QuizQuestion(
        rhino_id="putih",
        question="Berapakah berat lahir (birth weight) seekor anak Badak Putih?",
        options={
            "A": "52.500 gram (52,5 kg)",
            "B": "28.000 gram (28 kg)",
            "C": "85.000 gram (85 kg)",
            "D": "19.500 gram (19,5 kg)",
        },
        answer="A",
    ),
    QuizQuestion(
        rhino_id="putih",
        question="Berapakah usia maksimal (max longevity) yang dapat dicapai Badak Putih?",
        options={
            "A": "10.950 hari (30 tahun)",
            "B": "14.600 hari (40 tahun)",
            "C": "18.250 hari (50 tahun)",
            "D": "25.550 hari (70 tahun)",
        },
        answer="C",
    ),
    QuizQuestion(
        rhino_id="putih",
        question="Berapa lama masa kehamilan (gestation length) Badak Putih?",
        options={
            "A": "Sekitar 11 bulan",
            "B": "Sekitar 14 bulan",
            "C": "Sekitar 21 bulan",
            "D": "Sekitar 17 bulan",
        },
        answer="D",
    ),
    QuizQuestion(
        rhino_id="putih",
        question="Pada usia berapakah anak Badak Putih disapih (weaning age)?",
        options={
            "A": "180 hari (6 bulan)",
            "B": "365 hari (1 tahun)",
            "C": "540 hari (1,5 tahun)",
            "D": "730 hari (2 tahun)",
        },
        answer="B",
    ),
    QuizQuestion(
        rhino_id="putih",
        question="Berapakah panjang generasi (generation length) Badak Putih?",
        options={
            "A": "Sekitar 18,8 tahun",
            "B": "Sekitar 11,3 tahun",
            "C": "Sekitar 25,9 tahun",
            "D": "Sekitar 7,5 tahun",
        },
        answer="A",
    ),
    QuizQuestion(
        rhino_id="putih",
        question="Berapakah nilai ragam habitat (habitat breadth) yang dimiliki Badak Putih?",
        options={
            "A": "1 tipe habitat",
            "B": "5 tipe habitat",
            "C": "3 tipe habitat",
            "D": "7 tipe habitat",
        },
        answer="C",
    ),
    QuizQuestion(
        rhino_id="putih",
        question="Berdasarkan ukurannya di antara seluruh hewan darat, Badak Putih menempati peringkat sebagai...",
        options={
            "A": "Hewan darat terbesar pertama di dunia",
            "B": "Hewan darat terbesar keempat di dunia",
            "C": "Hewan darat terbesar kelima di dunia",
            "D": "Hewan darat terbesar kedua di dunia",
        },
        answer="D",
    ),
    QuizQuestion(
        rhino_id="putih",
        question="Bagaimana bentuk bibir Badak Putih yang membantunya memakan hamparan rumput yang luas?",
        options={
            "A": "Lebar dan berbentuk persegi",
            "B": "Runcing dan melengkung ke bawah",
            "C": "Sempit dan memanjang ke depan",
            "D": "Bulat kecil menyerupai paruh",
        },
        answer="A",
    ),
    QuizQuestion(
        rhino_id="putih",
        question="Apa makanan yang biasa dimakan Badak Putih beserta lokasi tumbuhnya?",
        options={
            "A": "Dedaunan tinggi dan ranting di hutan hujan lebat",
            "B": "Rumput hijau pendek yang tumbuh di sabana terbuka",
            "C": "Akar-akaran dan lumut di daerah rawa basah",
            "D": "Buah-buahan liar dan kulit pohon di pegunungan",
        },
        answer="B",
    ),
    QuizQuestion(
        rhino_id="putih",
        question="Berbeda dari spesies badak lainnya, bagaimana sifat sosial Badak Putih?",
        options={
            "A": "Sepenuhnya soliter dan tidak pernah bertemu badak lain kecuali saat kawin",
            "B": "Hidup dalam koloni besar ratusan ekor yang selalu berpindah bersama",
            "C": "Semi-berkelompok (semi-gregarious), di mana betina dan remaja jarang sendirian",
            "D": "Hanya hidup berpasangan seumur hidup antara satu jantan dan satu betina",
        },
        answer="C",
    ),
    QuizQuestion(
        rhino_id="putih",
        question="Apa peran pejantan dominan dalam perilaku sosial Badak Putih?",
        options={
            "A": "Memimpin migrasi kelompok menuju sumber air setiap musim",
            "B": "Membangun sarang dan menjaga anak-anak saat betina mencari makan",
            "C": "Hidup terpisah jauh dari area yang pernah dilewati betina",
            "D": "Berpatroli di wilayah yang dilalui oleh betina dan anak-anaknya",
        },
        answer="D",
    ),
    QuizQuestion(
        rhino_id="putih",
        question="Dalam kondisi terkelola (managed situations), Badak Putih betina akan bereproduksi lebih baik apabila...",
        options={
            "A": "Dipisahkan di kandang individu yang benar-benar sepi",
            "B": "Berada di dalam sebuah kelompok",
            "C": "Hanya ditempatkan berdua dengan pejantan sepanjang tahun",
            "D": "Sering dipindahkan ke lingkungan baru setiap beberapa bulan",
        },
        answer="B",
    ),
    QuizQuestion(
        rhino_id="putih",
        question="Bagaimana struktur dan asal pertumbuhan cula pada badak?",
        options={
            "A": "Bukan tanduk sejati yang menempel pada tengkorak, melainkan tumbuh dari kulit",
            "B": "Tanduk tulang padat yang menyatu langsung dengan tulang tengkorak",
            "C": "Gigi taring yang tumbuh memanjang menembus bagian atas hidung",
            "D": "Tulang rawan keras yang terhubung ke rahang atas melalui sendi",
        },
        answer="A",
    ),
    QuizQuestion(
        rhino_id="putih",
        question="Cula badak tersusun dari serat bahan apa yang juga ditemukan pada rambut dan kuku?",
        options={
            "A": "Kalsium fosfat seperti tulang dan gigi",
            "B": "Kolagen padat seperti tulang rawan telinga",
            "C": "Serat keratin, bahan yang sama dengan rambut dan kuku",
            "D": "Kitin keras seperti cangkang serangga",
        },
        answer="C",
    ),
    QuizQuestion(
        rhino_id="hitam",
        question="Apa nama ilmiah dari Badak Hitam?",
        options={
            "A": "Diceros bicornis",
            "B": "Ceratotherium simum",
            "C": "Rhinoceros unicornis",
            "D": "Dicerorhinus sumatrensis",
        },
        answer="A",
    ),
    QuizQuestion(
        rhino_id="hitam",
        question="Apa nama umum dalam bahasa Inggris untuk spesies Diceros bicornis?",
        options={
            "A": "White rhinoceros",
            "B": "Javan rhinoceros",
            "C": "Sumatran rhinoceros",
            "D": "Black rhinoceros",
        },
        answer="D",
    ),
    QuizQuestion(
        rhino_id="hitam",
        question="Badak Hitam berasal dari wilayah biogeografi (biogeographical realm) mana?",
        options={
            "A": "Indomalayan",
            "B": "Afrotropical",
            "C": "Australasian",
            "D": "Nearctic",
        },
        answer="B",
    ),
    QuizQuestion(
        rhino_id="hitam",
        question="Berapakah berat tubuh dewasa (adult mass) Badak Hitam?",
        options={
            "A": "2.150.000 gram (sekitar 2.150 kg)",
            "B": "540.250 gram (sekitar 540,25 kg)",
            "C": "995.940,54 gram (sekitar 995,94 kg)",
            "D": "1.620.800 gram (sekitar 1.620,8 kg)",
        },
        answer="C",
    ),
    QuizQuestion(
        rhino_id="hitam",
        question="Berapakah panjang tubuh dewasa (adult body length) Badak Hitam?",
        options={
            "A": "3.299,995 mm (sekitar 3,30 meter)",
            "B": "2.120,5 mm (sekitar 2,12 meter)",
            "C": "4.650,75 mm (sekitar 4,65 meter)",
            "D": "1.890,25 mm (sekitar 1,89 meter)",
        },
        answer="A",
    ),
    QuizQuestion(
        rhino_id="hitam",
        question="Berapakah berat lahir (birth weight) seekor anak Badak Hitam?",
        options={
            "A": "18.000 gram (18 kg)",
            "B": "36.500 gram (36,5 kg)",
            "C": "64.000 gram (64 kg)",
            "D": "82.500 gram (82,5 kg)",
        },
        answer="B",
    ),
    QuizQuestion(
        rhino_id="hitam",
        question="Berapakah usia maksimal (max longevity) yang dapat dicapai Badak Hitam?",
        options={
            "A": "9.125 hari (sekitar 25 tahun)",
            "B": "12.775 hari (sekitar 35 tahun)",
            "C": "24.820 hari (sekitar 68 tahun)",
            "D": "17.973,208 hari (sekitar 49,2 tahun)",
        },
        answer="D",
    ),
    QuizQuestion(
        rhino_id="hitam",
        question="Pada usia berapakah Badak Hitam mencapai kematangan (maturity)?",
        options={
            "A": "912,5 hari (sekitar 2,5 tahun)",
            "B": "1.460 hari (sekitar 4 tahun)",
            "C": "2.199,16 hari (sekitar 6 tahun)",
            "D": "3.650 hari (sekitar 10 tahun)",
        },
        answer="C",
    ),
    QuizQuestion(
        rhino_id="hitam",
        question="Berapa lama masa kehamilan (gestation length) Badak Hitam?",
        options={
            "A": "Sekitar 16 bulan",
            "B": "Sekitar 10 bulan",
            "C": "Sekitar 20 bulan",
            "D": "Sekitar 8 bulan",
        },
        answer="A",
    ),
    QuizQuestion(
        rhino_id="hitam",
        question="Pada usia berapakah anak Badak Hitam disapih (weaning age)?",
        options={
            "A": "Sekitar 8 bulan",
            "B": "Sekitar 20 bulan",
            "C": "Sekitar 32 bulan",
            "D": "Sekitar 12 bulan",
        },
        answer="B",
    ),
    QuizQuestion(
        rhino_id="hitam",
        question="Berapakah panjang generasi (generation length) Badak Hitam?",
        options={
            "A": "3.650 hari (10 tahun)",
            "B": "4.745 hari (13 tahun)",
            "C": "8.760 hari (24 tahun)",
            "D": "6.205 hari (17 tahun)",
        },
        answer="D",
    ),
    QuizQuestion(
        rhino_id="hitam",
        question="Berapakah luas daerah jelajah (home range) Badak Hitam?",
        options={
            "A": "2,75 km²",
            "B": "45,60 km²",
            "C": "11,48 km²",
            "D": "88,20 km²",
        },
        answer="C",
    ),
    QuizQuestion(
        rhino_id="hitam",
        question="Berapakah nilai ragam habitat (habitat breadth) yang dimiliki Badak Hitam?",
        options={
            "A": "3 tipe habitat",
            "B": "1 tipe habitat",
            "C": "6 tipe habitat",
            "D": "9 tipe habitat",
        },
        answer="A",
    ),
    QuizQuestion(
        rhino_id="hitam",
        question="Ciri khas bibir Badak Hitam yang memudahkannya saat mencari makan adalah...",
        options={
            "A": "Bibir datar dan melebar untuk menyapu rumput pendek di tanah",
            "B": "Bibir prehensil yang digunakan layaknya jari untuk memilih dan memetik makanan",
            "C": "Bibir keras menyerupai paruh untuk memecah kulit buah berkayu",
            "D": "Bibir tipis dan kaku yang hanya digunakan untuk menyeruput air rawa",
        },
        answer="B",
    ),
    QuizQuestion(
        rhino_id="hitam",
        question="Dengan menggunakan bibir prehensilnya, jenis makanan apa yang biasa dipilih dan dipetik oleh Badak Hitam?",
        options={
            "A": "Rumput pendek di padang terbuka",
            "B": "Akar tanaman air dan lumut sungai",
            "C": "Daun dan ranting yang disukainya",
            "D": "Biji-bijian dan umbi dari dalam tanah",
        },
        answer="C",
    ),
    QuizQuestion(
        rhino_id="hitam",
        question="Bagaimana pola pergerakan dan perilaku sosial Badak Hitam di alam liar?",
        options={
            "A": "Selalu bergerak dalam kawanan besar berisi puluhan ekor sepanjang tahun",
            "B": "Hidup berpasangan tetap antara satu jantan dan satu betina seumur hidup",
            "C": "Hanya berpindah secara berkelompok bersama pejantan dominan setiap musim",
            "D": "Bepergian sendirian, kecuali saat berkembang biak atau membesarkan anak",
        },
        answer="D",
    ),
    QuizQuestion(
        rhino_id="hitam",
        question="Sampai kapan anak (juvenile) Badak Hitam tetap tinggal bersama induknya?",
        options={
            "A": "Hingga disapih sepenuhnya, tepat sebelum anak baru lahir",
            "B": "Hanya selama tiga bulan pertama setelah dilahirkan",
            "C": "Sepanjang hidupnya di dalam kawanan keluarga yang sama",
            "D": "Sampai mencapai usia maksimal dan berhenti bereproduksi",
        },
        answer="A",
    ),
    QuizQuestion(
        rhino_id="sumatera",
        question="Apa nama ilmiah dari Badak Sumatera?",
        options={
            "A": "Rhinoceros sondaicus",
            "B": "Diceros bicornis",
            "C": "Dicerorhinus sumatrensis",
            "D": "Ceratotherium simum",
        },
        answer="C",
    ),
    QuizQuestion(
        rhino_id="sumatera",
        question="Apa nama umum dalam bahasa Inggris untuk spesies Dicerorhinus sumatrensis?",
        options={
            "A": "Sumatran rhinoceros",
            "B": "Javan rhinoceros",
            "C": "Indian rhinoceros",
            "D": "Black rhinoceros",
        },
        answer="A",
    ),
    QuizQuestion(
        rhino_id="sumatera",
        question="Badak Sumatera berasal dari wilayah biogeografi (biogeographical realm) mana?",
        options={
            "A": "Afrotropical",
            "B": "Neotropical",
            "C": "Palearctic",
            "D": "Indomalayan",
        },
        answer="D",
    ),
    QuizQuestion(
        rhino_id="sumatera",
        question="Berapakah berat tubuh dewasa (adult mass) Badak Sumatera?",
        options={
            "A": "680.000 gram (680 kg)",
            "B": "1.260.000 gram (1.260 kg)",
            "C": "2.450.000 gram (2.450 kg)",
            "D": "890.000 gram (890 kg)",
        },
        answer="B",
    ),
    QuizQuestion(
        rhino_id="sumatera",
        question="Berapakah panjang tubuh dewasa (adult body length) Badak Sumatera?",
        options={
            "A": "2.974,995 mm (sekitar 2,97 meter)",
            "B": "1.850,5 mm (sekitar 1,85 meter)",
            "C": "4.120,25 mm (sekitar 4,12 meter)",
            "D": "3.640,75 mm (sekitar 3,64 meter)",
        },
        answer="A",
    ),
    QuizQuestion(
        rhino_id="sumatera",
        question="Berapakah berat lahir (birth weight) seekor anak Badak Sumatera?",
        options={
            "A": "11.500 gram (11,5 kg)",
            "B": "48.000 gram (48 kg)",
            "C": "23.000 gram (23 kg)",
            "D": "65.000 gram (65 kg)",
        },
        answer="C",
    ),
    QuizQuestion(
        rhino_id="sumatera",
        question="Berapakah usia maksimal (max longevity) yang dapat dicapai Badak Sumatera?",
        options={
            "A": "7.300 hari (20 tahun)",
            "B": "9.125 hari (25 tahun)",
            "C": "18.250 hari (50 tahun)",
            "D": "12.775 hari (35 tahun)",
        },
        answer="D",
    ),
    QuizQuestion(
        rhino_id="sumatera",
        question="Pada usia berapakah Badak Sumatera mencapai kematangan (maturity)?",
        options={
            "A": "1.460 hari (sekitar 4 tahun)",
            "B": "2.784,26 hari (sekitar 7,6 tahun)",
            "C": "3.850,5 hari (sekitar 10,5 tahun)",
            "D": "1.095 hari (sekitar 3 tahun)",
        },
        answer="B",
    ),
    QuizQuestion(
        rhino_id="sumatera",
        question="Berapa lama masa kehamilan (gestation length) Badak Sumatera?",
        options={
            "A": "Sekitar 8 bulan",
            "B": "Sekitar 13 bulan",
            "C": "Sekitar 17 bulan",
            "D": "Sekitar 5 bulan",
        },
        answer="A",
    ),
    QuizQuestion(
        rhino_id="sumatera",
        question="Pada usia berapakah anak Badak Sumatera disapih (weaning age)?",
        options={
            "A": "Sekitar 7 bulan",
            "B": "Sekitar 11 bulan",
            "C": "Sekitar 17 bulan",
            "D": "Sekitar 26 bulan",
        },
        answer="C",
    ),
    QuizQuestion(
        rhino_id="sumatera",
        question="Berapakah panjang generasi (generation length) Badak Sumatera?",
        options={
            "A": "4.380 hari (12 tahun)",
            "B": "7.300 hari (20 tahun)",
            "C": "5.475 hari (15 tahun)",
            "D": "9.125 hari (25 tahun)",
        },
        answer="B",
    ),
    QuizQuestion(
        rhino_id="sumatera",
        question="Berapakah luas daerah jelajah (home range) Badak Sumatera?",
        options={
            "A": "3,45 km²",
            "B": "28,50 km²",
            "C": "54,20 km²",
            "D": "11,87 km²",
        },
        answer="D",
    ),
    QuizQuestion(
        rhino_id="sumatera",
        question="Berapakah nilai ragam habitat (habitat breadth) yang dimiliki Badak Sumatera?",
        options={
            "A": "1 tipe habitat",
            "B": "4 tipe habitat",
            "C": "6 tipe habitat",
            "D": "8 tipe habitat",
        },
        answer="A",
    ),
    QuizQuestion(
        rhino_id="putih",
        question='Mengapa Badak Putih kemungkinan besar dinamai "putih" (white)?',
        options={
            "A": "Karena kulit tubuhnya memantulkan cahaya matahari menjadi putih pucat",
            "B": 'Karena salah penafsiran kata "wide" (lebar) yang merujuk pada bibirnya yang lebar dan lurus',
            "C": "Karena badak ini sering berkubang di lumpur kapur berwarna putih",
            "D": "Karena warna cula depannya jauh lebih terang dibandingkan spesies badak lain",
        },
        answer="B",
    ),
    QuizQuestion(
        rhino_id="putih",
        question="Bagaimana status kelimpahan populasi Badak Putih dibandingkan badak lainnya di dunia?",
        options={
            "A": "Merupakan spesies badak dengan jumlah populasi paling sedikit di dunia",
            "B": "Populasinya hanya tersisa di kawasan hutan hujan Asia Tenggara",
            "C": "Jumlah populasinya sama persis dengan populasi Badak Sumatera",
            "D": "Merupakan subspesies badak yang paling melimpah di dunia",
        },
        answer="D",
    ),
    QuizQuestion(
        rhino_id="putih",
        question="Apa nama dua subspesies dari Badak Putih?",
        options={
            "A": "Southern White dan Northern White",
            "B": "Eastern White dan Western White",
            "C": "Savannah White dan Forest White",
            "D": "African White dan Asian White",
        },
        answer="A",
    ),
    QuizQuestion(
        rhino_id="putih",
        question="Berapakah catatan populasi subspesies Southern White pada tahun 2013?",
        options={
            "A": "Sekitar 300 ekor",
            "B": "Sekitar 5.000 ekor",
            "C": "Jauh di atas 20.000 ekor",
            "D": "Kurang dari 2.000 ekor",
        },
        answer="C",
    ),
    QuizQuestion(
        rhino_id="putih",
        question="Bagaimana kondisi terkini subspesies Northern White?",
        options={
            "A": "Berstatus rentan dengan lebih dari 1.000 ekor di alam liar",
            "B": "Berstatus sangat terancam punah dengan hanya dua betina di penangkaran yang diketahui masih hidup",
            "C": "Sudah pulih sepenuhnya dengan populasi stabil di sabana Afrika Selatan",
            "D": "Hanya tersisa dua pejantan liar yang hidup di hutan lindung",
        },
        answer="B",
    ),
    QuizQuestion(
        rhino_id="putih",
        question="Bagaimana perbandingan ukuran tubuh antara Badak Putih jantan dan betina?",
        options={
            "A": "Badak Putih jantan sedikit lebih besar daripada betina",
            "B": "Badak Putih betina jauh lebih besar daripada jantan",
            "C": "Ukuran jantan dan betina selalu sama persis saat dewasa",
            "D": "Badak Putih jantan berukuran setengah dari berat betina",
        },
        answer="A",
    ),
    QuizQuestion(
        rhino_id="putih",
        question="Berapakah perkiraan berat tubuh Badak Putih jantan dan betina dewasa?",
        options={
            "A": "Jantan sekitar 1.134 kg dan betina sekitar 816 kg",
            "B": "Jantan sekitar 1.588 kg dan betina sekitar 1.361 kg",
            "C": "Jantan sekitar 3.175 kg dan betina sekitar 2.722 kg",
            "D": "Jantan sekitar 2.268 kg dan betina sekitar 1.814 kg",
        },
        answer="D",
    ),
    QuizQuestion(
        rhino_id="hitam",
        question="Apa alasan Badak Hitam kemungkinan disebut demikian?",
        options={
            "A": "Karena seluruh permukaan kulit alaminya berwarna hitam legam",
            "B": "Karena hanya aktif berburu makanan pada malam hari yang gelap",
            "C": "Karena mereka sering melumuri tubuhnya dengan lumpur yang sangat gelap",
            "D": "Karena kedua culanya berwarna hitam pekat sejak lahir",
        },
        answer="C",
    ),
    QuizQuestion(
        rhino_id="hitam",
        question="Meskipun disebut badak hitam, bagaimana sebenarnya warna kulit Badak Hitam?",
        options={
            "A": "Bervariasi dari cokelat hingga abu-abu",
            "B": "Merah kecokelatan terang di seluruh tubuh",
            "C": "Kuning pucat dengan bercak gelap di punggung",
            "D": "Hitam kebiruan dengan garis putih di kaki",
        },
        answer="A",
    ),
    QuizQuestion(
        rhino_id="hitam",
        question="Bagaimana ukuran tubuh Badak Hitam jika dibandingkan dengan Badak Putih?",
        options={
            "A": "Jauh lebih besar dan lebih berat dibandingkan Badak Putih",
            "B": "Lebih kecil dibandingkan Badak Putih",
            "C": "Memiliki berat dan tinggi yang sama persis dengan Badak Putih",
            "D": "Lebih tinggi tetapi memiliki panjang tubuh dua kali lipat",
        },
        answer="B",
    ),
    QuizQuestion(
        rhino_id="hitam",
        question="Berapakah kisaran berat tubuh Badak Hitam dewasa?",
        options={
            "A": "Antara 363 hingga 544 kg",
            "B": "Antara 1.814 hingga 2.268 kg",
            "C": "Antara 2.495 hingga 3.084 kg",
            "D": "Antara 848 hingga 1.588 kg, dengan betina berukuran lebih kecil",
        },
        answer="D",
    ),
    QuizQuestion(
        rhino_id="hitam",
        question="Bagaimana cara Badak Hitam mengambil makanannya?",
        options={
            "A": "Menggunakan bibir datar untuk menyapu rumput pendek di tanah",
            "B": "Menggali akar tanaman menggunakan kedua culanya",
            "C": "Menggunakan mulutnya yang runcing untuk meraih daun, ranting, dan vegetasi lainnya",
            "D": "Menggunakan lidahnya yang panjang untuk menjilat getah batang pohon",
        },
        answer="C",
    ),
    QuizQuestion(
        rhino_id="hitam",
        question="Apa kesamaan antara Badak Putih dan Badak Hitam saat mengambil makanan?",
        options={
            "A": "Keduanya mengunyah dahan berkayu menggunakan deretan gigi taring depan",
            "B": "Keduanya tidak memiliki gigi dan menarik makanan dari dahan menggunakan mulutnya",
            "C": "Keduanya hanya memakan buah jatuh yang lembut di permukaan tanah",
            "D": "Keduanya menggunakan kaki depan untuk mematahkan ranting sebelum dimakan",
        },
        answer="B",
    ),
    QuizQuestion(
        rhino_id="sumatera",
        question="Bagaimana peringkat ukuran tubuh Badak Sumatera di antara seluruh spesies badak?",
        options={
            "A": "Merupakan spesies badak terkecil",
            "B": "Merupakan spesies badak terbesar kedua",
            "C": "Merupakan spesies badak terbesar di Asia",
            "D": "Merupakan spesies badak dengan tubuh paling tinggi",
        },
        answer="A",
    ),
    QuizQuestion(
        rhino_id="sumatera",
        question="Berapakah kisaran berat tubuh Badak Sumatera dewasa?",
        options={
            "A": "Antara 227 hingga 408 kg",
            "B": "Antara 1.361 hingga 1.905 kg",
            "C": "Antara 2.041 hingga 2.495 kg",
            "D": "Antara 680 hingga 998 kg",
        },
        answer="D",
    ),
    QuizQuestion(
        rhino_id="sumatera",
        question="Berapakah perkiraan tinggi dan panjang tubuh Badak Sumatera?",
        options={
            "A": "Tinggi sekitar 0,6 meter dengan panjang antara 1,2 hingga 1,8 meter",
            "B": "Tinggi sedikit di atas 1,2 meter dengan panjang antara 2,4 hingga 3,4 meter",
            "C": "Tinggi sekitar 2,1 meter dengan panjang antara 4,3 hingga 5,5 meter",
            "D": "Tinggi sekitar 1,8 meter dengan panjang antara 3,7 hingga 4,6 meter",
        },
        answer="B",
    ),
    QuizQuestion(
        rhino_id="sumatera",
        question="Bagaimana ciri khas cula yang dimiliki oleh Badak Sumatera?",
        options={
            "A": "Hanya memiliki satu cula kecil yang melengkung ke depan",
            "B": "Memiliki tiga cula sejajar dengan ukuran yang sama persis",
            "C": "Memiliki dua cula dengan panjang yang berbeda",
            "D": "Tidak memiliki cula sama sekali pada individu dewasa",
        },
        answer="C",
    ),
    QuizQuestion(
        rhino_id="sumatera",
        question="Keunikan fisik apa yang membedakan Badak Sumatera dari seluruh spesies badak lainnya terkait rambut?",
        options={
            "A": "Memiliki rambut paling banyak di antara semua spesies badak",
            "B": "Satu-satunya spesies badak yang tidak memiliki rambut sama sekali",
            "C": "Hanya memiliki rambut panjang di ujung telinga dan ekornya",
            "D": "Rambutnya akan rontok seluruhnya saat mencapai usia dewasa",
        },
        answer="A",
    ),
    QuizQuestion(
        rhino_id="sumatera",
        question="Bagaimana warna kulit dan bentuk tubuh khas dari Badak Sumatera?",
        options={
            "A": "Berwarna abu-abu kebiruan dengan tubuh ramping dan kaki sangat panjang",
            "B": "Berwarna cokelat gelap dengan tubuh tinggi dan leher memanjang",
            "C": "Berwarna hitam pekat dengan tubuh lebar dan punggung berlipat tebal",
            "D": "Berwarna kemerahan dengan tubuh pendek dan kaki yang gempal (stubby)",
        },
        answer="D",
    ),
    QuizQuestion(
        rhino_id="sumatera",
        question="Apa dua penyebab utama yang membuat populasi Badak Sumatera menurun drastis?",
        options={
            "A": "Perubahan iklim kutub dan wabah penyakit menular",
            "B": "Hilangnya habitat dan perburuan liar",
            "C": "Persaingan makanan dengan gajah dan kekeringan panjang",
            "D": "Letusan gunung berapi dan predator alami di hutan",
        },
        answer="B",
    ),
    QuizQuestion(
        rhino_id="sumatera",
        question="Berapakah perkiraan jumlah populasi Badak Sumatera yang masih tersisa?",
        options={
            "A": "Sekitar 5.000 ekor",
            "B": "Sekitar 1.500 ekor",
            "C": "Sekitar 300 ekor",
            "D": "Sekitar 20.000 ekor",
        },
        answer="C",
    ),
    QuizQuestion(
        rhino_id="sumatera",
        question="Apa nama tiga subspesies dari Badak Sumatera?",
        options={
            "A": "Sumatran Rhinoceros Proper, Bornean Rhinoceros, dan Northern Sumatran Rhinoceros",
            "B": "Javan Rhinoceros, Bornean Rhinoceros, dan Southern Sumatran Rhinoceros",
            "C": "Sumatran Rhinoceros Proper, Malayan Rhinoceros, dan Indian Rhinoceros",
            "D": "Western Sumatran Rhinoceros, Eastern Sumatran Rhinoceros, dan Bornean Rhinoceros",
        },
        answer="A",
    ),
    QuizQuestion(
        rhino_id="sumatera",
        question="Subspesies Badak Sumatera manakah yang diduga punah karena tidak ada spesimen hidup yang ditemukan dalam beberapa tahun terakhir?",
        options={
            "A": "Sumatran Rhinoceros Proper",
            "B": "Bornean Rhinoceros",
            "C": "Southern Sumatran Rhinoceros",
            "D": "Northern Sumatran Rhinoceros",
        },
        answer="D",
    ),
    QuizQuestion(
        rhino_id="jawa",
        question="Apa nama ilmiah dari Badak Jawa?",
        options={
            "A": "Dicerorhinus sumatrensis",
            "B": "Rhinoceros sondaicus",
            "C": "Rhinoceros unicornis",
            "D": "Ceratotherium simum",
        },
        answer="B",
    ),
    QuizQuestion(
        rhino_id="jawa",
        question="Apa nama umum dalam bahasa Inggris untuk spesies Rhinoceros sondaicus?",
        options={
            "A": "Sumatran rhinoceros",
            "B": "Indian rhinoceros",
            "C": "Black rhinoceros",
            "D": "Javan rhinoceros",
        },
        answer="D",
    ),
    QuizQuestion(
        rhino_id="jawa",
        question="Badak Jawa berasal dari wilayah biogeografi (biogeographical realm) mana?",
        options={
            "A": "Indomalayan",
            "B": "Afrotropical",
            "C": "Australasian",
            "D": "Palearctic",
        },
        answer="A",
    ),
    QuizQuestion(
        rhino_id="jawa",
        question="Berapakah berat tubuh dewasa (adult mass) Badak Jawa?",
        options={
            "A": "950.000 gram (950 kg)",
            "B": "2.600.000 gram (2.600 kg)",
            "C": "1.750.000 gram (1.750 kg)",
            "D": "1.120.000 gram (1.120 kg)",
        },
        answer="C",
    ),
    QuizQuestion(
        rhino_id="jawa",
        question="Berapakah panjang tubuh dewasa (adult body length) Badak Jawa?",
        options={
            "A": "2.150,5 mm (sekitar 2,15 meter)",
            "B": "3.149,995 mm (sekitar 3,15 meter)",
            "C": "4.280,25 mm (sekitar 4,28 meter)",
            "D": "1.940,75 mm (sekitar 1,94 meter)",
        },
        answer="B",
    ),
    QuizQuestion(
        rhino_id="jawa",
        question="Pada usia berapakah Badak Jawa mencapai kematangan (maturity)?",
        options={
            "A": "1.278,312 hari (sekitar 3,5 tahun)",
            "B": "2.555,5 hari (sekitar 7 tahun)",
            "C": "730,25 hari (sekitar 2 tahun)",
            "D": "3.650,1 hari (sekitar 10 tahun)",
        },
        answer="A",
    ),
    QuizQuestion(
        rhino_id="jawa",
        question="Berapa lama waktu yang dibutuhkan Badak Jawa betina untuk mencapai usia kematangan (female maturity)?",
        options={
            "A": "Sekitar 1,8 tahun",
            "B": "Sekitar 6 tahun",
            "C": "Sekitar 3,5 tahun",
            "D": "Sekitar 8,5 tahun",
        },
        answer="C",
    ),
    QuizQuestion(
        rhino_id="jawa",
        question="Berapa lama masa kehamilan (gestation length) Badak Jawa?",
        options={
            "A": "Sekitar 10 bulan",
            "B": "Sekitar 12 bulan",
            "C": "Sekitar 21 bulan",
            "D": "Sekitar 16 bulan",
        },
        answer="D",
    ),
    QuizQuestion(
        rhino_id="jawa",
        question="Pada usia berapakah anak Badak Jawa disapih (weaning age)?",
        options={
            "A": "Sekitar 8 bulan",
            "B": "Sekitar 27 bulan",
            "C": "Sekitar 18 bulan",
            "D": "Sekitar 10 bulan",
        },
        answer="C",
    ),
    QuizQuestion(
        rhino_id="jawa",
        question="Berapakah panjang generasi (generation length) Badak Jawa?",
        options={
            "A": "5.400,53 hari (sekitar 14,8 tahun)",
            "B": "2.920,25 hari (sekitar 8 tahun)",
            "C": "8.760,4 hari (sekitar 24 tahun)",
            "D": "3.650,15 hari (sekitar 10 tahun)",
        },
        answer="A",
    ),
    QuizQuestion(
        rhino_id="jawa",
        question="Berapakah nilai ragam habitat (habitat breadth) yang dimiliki Badak Jawa?",
        options={
            "A": "4 tipe habitat",
            "B": "1 tipe habitat",
            "C": "6 tipe habitat",
            "D": "3 tipe habitat",
        },
        answer="B",
    ),
    QuizQuestion(
        rhino_id="jawa",
        question="Berapakah panjang cula yang dimiliki oleh Badak Jawa?",
        options={
            "A": "Hanya sepanjang 80 cm",
            "B": "Hanya sepanjang 120 cm",
            "C": "Hanya sepanjang 5 cm",
            "D": "Hanya sepanjang 25 cm",
        },
        answer="D",
    ),
    QuizQuestion(
        rhino_id="india",
        question="Apa nama ilmiah dari Badak India?",
        options={
            "A": "Rhinoceros sondaicus",
            "B": "Ceratotherium simum",
            "C": "Rhinoceros unicornis",
            "D": "Diceros bicornis",
        },
        answer="C",
    ),
    QuizQuestion(
        rhino_id="india",
        question="Apa nama umum dalam bahasa Inggris untuk spesies Rhinoceros unicornis?",
        options={
            "A": "Indian rhinoceros (juga dikenal sebagai Greater one-horned rhino)",
            "B": "Javan rhinoceros",
            "C": "Sumatran rhinoceros",
            "D": "Black rhinoceros",
        },
        answer="A",
    ),
    QuizQuestion(
        rhino_id="india",
        question="Badak India berasal dari wilayah biogeografi (biogeographical realm) mana?",
        options={
            "A": "Afrotropical",
            "B": "Neotropical",
            "C": "Australasian",
            "D": "Indomalayan",
        },
        answer="D",
    ),
    QuizQuestion(
        rhino_id="india",
        question="Berapakah berat tubuh dewasa (adult mass) Badak India?",
        options={
            "A": "920.000 gram (920 kg)",
            "B": "1.600.000 gram (1.600 kg)",
            "C": "2.450.000 gram (2.450 kg)",
            "D": "1.150.000 gram (1.150 kg)",
        },
        answer="B",
    ),
    QuizQuestion(
        rhino_id="india",
        question="Berapakah panjang tubuh dewasa (adult body length) Badak India?",
        options={
            "A": "2.450,5 mm (sekitar 2,45 meter)",
            "B": "4.890,25 mm (sekitar 4,89 meter)",
            "C": "3.771,695 mm (sekitar 3,77 meter)",
            "D": "2.910,75 mm (sekitar 2,91 meter)",
        },
        answer="C",
    ),
    QuizQuestion(
        rhino_id="india",
        question="Berapakah berat lahir (birth weight) seekor anak Badak India?",
        options={
            "A": "58.000 gram (58 kg)",
            "B": "24.000 gram (24 kg)",
            "C": "92.000 gram (92 kg)",
            "D": "35.000 gram (35 kg)",
        },
        answer="A",
    ),
    QuizQuestion(
        rhino_id="india",
        question="Berapakah berat tubuh anak Badak India saat disapih (weaning weight)?",
        options={
            "A": "320.500 gram (sekitar 320,5 kg)",
            "B": "540.250 gram (sekitar 540,25 kg)",
            "C": "1.250.000 gram (1.250 kg)",
            "D": "885.812 gram (sekitar 885,81 kg)",
        },
        answer="D",
    ),
    QuizQuestion(
        rhino_id="india",
        question="Berapakah usia maksimal (max longevity) yang dapat dicapai Badak India?",
        options={
            "A": "10.950 hari (30 tahun)",
            "B": "17.885 hari (49 tahun)",
            "C": "12.775 hari (35 tahun)",
            "D": "25.550 hari (70 tahun)",
        },
        answer="B",
    ),
    QuizQuestion(
        rhino_id="india",
        question="Pada usia berapakah Badak India mencapai kematangan (maturity)?",
        options={
            "A": "912,5 hari (sekitar 2,5 tahun)",
            "B": "3.650 hari (10 tahun)",
            "C": "2.069,22 hari (sekitar 5,7 tahun)",
            "D": "1.278 hari (sekitar 3,5 tahun)",
        },
        answer="C",
    ),
    QuizQuestion(
        rhino_id="india",
        question="Berapa lama masa kehamilan (gestation length) Badak India?",
        options={
            "A": "Sekitar 16 bulan",
            "B": "Sekitar 10 bulan",
            "C": "Sekitar 21 bulan",
            "D": "Sekitar 12 bulan",
        },
        answer="A",
    ),
    QuizQuestion(
        rhino_id="india",
        question="Berapakah rata-rata jarak waktu antar kelahiran (interbirth interval) pada Badak India?",
        options={
            "A": "365,5 hari (sekitar 1 tahun)",
            "B": "1.460,25 hari (sekitar 4 tahun)",
            "C": "540,75 hari (sekitar 1,5 tahun)",
            "D": "879,123 hari (sekitar 2,4 tahun)",
        },
        answer="D",
    ),
    QuizQuestion(
        rhino_id="india",
        question="Pada usia berapakah anak Badak India disapih (weaning age)?",
        options={
            "A": "Sekitar 7 bulan",
            "B": "Sekitar 15 bulan",
            "C": "Sekitar 24 bulan",
            "D": "Sekitar 30 bulan",
        },
        answer="B",
    ),
    QuizQuestion(
        rhino_id="india",
        question="Berapakah panjang generasi (generation length) Badak India?",
        options={
            "A": "3.650,5 hari (sekitar 10 tahun)",
            "B": "9.855,25 hari (sekitar 27 tahun)",
            "C": "6.851,989 hari (sekitar 18,8 tahun)",
            "D": "4.380,15 hari (sekitar 12 tahun)",
        },
        answer="C",
    ),
    QuizQuestion(
        rhino_id="india",
        question="Berapakah luas daerah jelajah (home range) Badak India?",
        options={
            "A": "4,23 km²",
            "B": "18,75 km²",
            "C": "42,50 km²",
            "D": "0,85 km²",
        },
        answer="A",
    ),
    QuizQuestion(
        rhino_id="india",
        question="Berapakah nilai ragam habitat (habitat breadth) yang dimiliki Badak India?",
        options={
            "A": "5 tipe habitat",
            "B": "8 tipe habitat",
            "C": "4 tipe habitat",
            "D": "2 tipe habitat",
        },
        answer="D",
    ),
    QuizQuestion(
        rhino_id="india",
        question="Berdasarkan indikator 'freshwater = 1', apa arti informasi tersebut bagi habitat Badak India?",
        options={
            "A": "Badak India hanya hidup di wilayah gurun kering tanpa sumber air",
            "B": "Badak India memanfaatkan atau berasosiasi dengan habitat air tawar",
            "C": "Badak India merupakan mamalia laut yang hidup di perairan asin",
            "D": "Badak India menghindari seluruh kawasan sungai dan rawa air tawar",
        },
        answer="B",
    ),
    QuizQuestion(
        rhino_id="india",
        question="Di wilayah mana sajakah Badak India (Greater one-horned rhino) hanya ditemukan saat ini?",
        options={
            "A": "Pulau Jawa dan Pulau Sumatera, Indonesia",
            "B": "Afrika Selatan dan Namibia",
            "C": "Nepal dan India bagian timur laut",
            "D": "Sri Lanka dan India bagian selatan",
        },
        answer="C",
    ),
    QuizQuestion(
        rhino_id="india",
        question="Populasi Badak India telah pulih kembali hingga mencapai sekitar berapa ekor?",
        options={
            "A": "Sekitar 3.700 ekor",
            "B": "Sekitar 300 ekor",
            "C": "Sekitar 12.500 ekor",
            "D": "Sekitar 850 ekor",
        },
        answer="A",
    ),
    QuizQuestion(
        rhino_id="india",
        question="Dalam catatan observasi, di desa dan dekat taman nasional manakah di Nepal seekor Badak India terlihat berjalan dengan tenang?",
        options={
            "A": "Desa Pokhara di dekat Taman Nasional Sagarmatha",
            "B": "Desa Lumbini di dekat Taman Nasional Langtang",
            "C": "Desa Kathmandu di dekat Taman Nasional Rara",
            "D": "Desa Sauraha di dekat Taman Nasional Chitwan",
        },
        answer="D",
    ),
]

#<summary> Pengelola antrean kuis agar soal muncul acak tanpa langsung berulang
class QuizManager:
    #<summary> Inisialisasi daftar soal dari QUIZ_BANK
    def __init__(self, questions: list[QuizQuestion] | None = None):
        self.questions = list(questions) if questions is not None else list(QUIZ_BANK)
        self._deck: list[QuizQuestion] = []
        self._refill_deck()

    #<summary> Mengocok ulang seluruh soal ketika dek soal sudah habis terpakai
    def _refill_deck(self):
        self._deck = list(self.questions)
        random.shuffle(self._deck)

    #<summary> Mengambil satu soal berikutnya dari dek acak
    def next_question(self) -> QuizQuestion:
        if not self._deck:
            self._refill_deck()
        return self._deck.pop()
