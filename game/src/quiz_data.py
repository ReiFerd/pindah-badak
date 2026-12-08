#<summary> Modul data kuis dummy yang scalable dan katalog 5 spesies badak beserta nama file .jfif-nya
from dataclasses import dataclass
import random


#<summary> Katalog pemetaan ID badak ke nama tampilan dan nama berkas sprite .jfif
RHINO_CATALOG: dict[str, dict[str, str]] = {
    "sumatera": {
        "name": "Badak Sumatera",
        "sprite": "badak-sumatera.jfif",
    },
    "jawa": {
        "name": "Badak Jawa",
        "sprite": "badak-jawa.jfif",
    },
    "india": {
        "name": "Badak India",
        "sprite": "badak-india.jfif",
    },
    "hitam": {
        "name": "Badak Hitam",
        "sprite": "badak-hitam.jfif",
    },
    "putih": {
        "name": "Badak Putih",
        "sprite": "badak-putih.jfif",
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
        rhino_id="sumatera",
        question="Badak Sumatera dikenal sebagai spesies badak terkecil di dunia dan memiliki ciri fisik unik berupa...",
        options={
            "A": "Bercula dua dan tubuh berambut",
            "B": "Bercula satu dan kulit licin",
            "C": "Bibir kotak sangat lebar",
            "D": "Hidup di padang savana Afrika",
        },
        answer="A",
    ),
    QuizQuestion(
        rhino_id="sumatera",
        question="Habitat alami utama Badak Sumatera (Dicerorhinus sumatrensis) berada di kawasan...",
        options={
            "A": "Gurun pasir berbatu",
            "B": "Hutan hujan tropis Sumatera & Kalimantan",
            "C": "Pegunungan salju Himalaya",
            "D": "Sabana kering Afrika Timur",
        },
        answer="B",
    ),
    QuizQuestion(
        rhino_id="jawa",
        question="Di Indonesia, populasi liar Badak Jawa saat ini hanya bertahan di satu taman nasional, yaitu...",
        options={
            "A": "Taman Nasional Komodo",
            "B": "Taman Nasional Way Kambas",
            "C": "Taman Nasional Ujung Kulon",
            "D": "Taman Nasional Baluran",
        },
        answer="C",
    ),
    QuizQuestion(
        rhino_id="jawa",
        question="Berapa jumlah cula yang dimiliki oleh Badak Jawa (Rhinoceros sondaicus)?",
        options={
            "A": "Tiga cula pendek",
            "B": "Dua cula panjang",
            "C": "Tidak memiliki cula",
            "D": "Satu cula",
        },
        answer="D",
    ),
    QuizQuestion(
        rhino_id="india",
        question="Kulit Badak India memiliki lipatan tebal yang membuatnya tampak seperti mengenakan...",
        options={
            "A": "Baju zirah (pelat lapis baja)",
            "B": "Bulu tebal berwarna putih",
            "C": "Sisik halus seperti ikan",
            "D": "Garis belang hitam putih",
        },
        answer="A",
    ),
    QuizQuestion(
        rhino_id="india",
        question="Badak India (Rhinoceros unicornis) banyak ditemukan di padang rumput basah kawasan...",
        options={
            "A": "Pulau Jawa dan Bali",
            "B": "India Timur Laut dan Nepal",
            "C": "Afrika Selatan dan Namibia",
            "D": "Australia bagian utara",
        },
        answer="B",
    ),
    QuizQuestion(
        rhino_id="hitam",
        question="Ciri khas bibir atas Badak Hitam Afrika yang memudahkannya memetik ranting dan daun adalah berbentuk...",
        options={
            "A": "Lebar dan datar",
            "B": "Bulat tanpa lipatan",
            "C": "Meruncing dan melengkung (kait)",
            "D": "Panjang seperti belalai",
        },
        answer="C",
    ),
    QuizQuestion(
        rhino_id="hitam",
        question="Badak Hitam (Diceros bicornis) berasal dari benua mana dan memiliki berapa cula?",
        options={
            "A": "Asia, bercula satu",
            "B": "Amerika, bercula dua",
            "C": "Asia, bercula dua",
            "D": "Afrika, bercula dua",
        },
        answer="D",
    ),
    QuizQuestion(
        rhino_id="putih",
        question="Badak Putih disebut sebagai spesies badak terbesar di dunia dan memiliki bentuk mulut...",
        options={
            "A": "Lebar dan persegi untuk merumput",
            "B": "Runcing untuk memetik pucuk pohon",
            "C": "Kecil dan memanjang ke bawah",
            "D": "Melengkung seperti paruh",
        },
        answer="A",
    ),
    QuizQuestion(
        rhino_id="putih",
        question="Makanan utama Badak Putih (Ceratotherium simum) di padang savana Afrika adalah...",
        options={
            "A": "Ikan dan hewan air",
            "B": "Rumput pendek (grazer)",
            "C": "Biji-bijian dan buah keras",
            "D": "Serangga dan akar pohon",
        },
        answer="B",
    ),
    QuizQuestion(
        rhino_id="sumatera",
        question="Spesies badak mana yang sudah ada paling lama?",
        options={
            "A": "Badak putih",
            "B": "Badak hitam",
            "C": "Badak India",
            "D": "Badak Sumatera",
        },
        answer="D",
    ),
    QuizQuestion(
        rhino_id="hitam",
        question="Apa nama ilmiah badak hitam?",
        options={
            "A": "Rhinoes Blackus",
            "B": "Thing with horns",
            "C": "Diceriuss Nubalus",
            "D": "Diceros bicornis",
        },
        answer="D",
    ),
    QuizQuestion(
        rhino_id="hitam",
        question="Badak Hitam merupakan salah satu spesies yang terancam punah. Badak ini berasal dari kawasan...",
        options={
            "A": "Afrika Utara",
            "B": "Asia",
            "C": "Afrika Selatan dan Afrika Timur",
            "D": "Australia",
        },
        answer="C",
    ),
    QuizQuestion(
        rhino_id="jawa",
        question="Hewan endemik Indonesia yang terkenal dengan culanya adalah...",
        options={
            "A": "Badak Sumatera",
            "B": "Badak Putih",
            "C": "Badak Nil",
            "D": "Badak Jawa (Rhinoceros sondaicus)",
        },
        answer="D",
    ),
    QuizQuestion(
        rhino_id="india",
        question="Dibandingkan dengan penglihatannya, badak lebih mengandalkan indra ... untuk mengenali lingkungan di sekitarnya.",
        options={
            "A": "Perasa dan pengecap",
            "B": "Penglihatan dan peraba",
            "C": "Penciuman dan pendengaran",
            "D": "Peraba dan pengecap",
        },
        answer="C",
    ),
    QuizQuestion(
        rhino_id="sumatera",
        question="Salah satu ancaman terbesar yang menyebabkan populasi badak di alam liar terus menurun adalah...",
        options={
            "A": "Perubahan warna kulit",
            "B": "Perburuan liar dan hilangnya habitat",
            "C": "Persaingan dengan hewan herbivora",
            "D": "Perubahan pola tidur",
        },
        answer="B",
    ),
    QuizQuestion(
        rhino_id="putih",
        question="Apa makanan Badak Putih Utara?",
        options={
            "A": "Buah-buahan",
            "B": "Daging",
            "C": "Rumput panjang",
            "D": "Cokelat",
        },
        answer="C",
    ),
    QuizQuestion(
        rhino_id="hitam",
        question="Selain menjadi ciri fisik, cula pada badak juga digunakan untuk membantu...",
        options={
            "A": "Mengatur suhu tubuh",
            "B": "Mempertahankan diri dan menghadapi persaingan",
            "C": "Mencerna makanan",
            "D": "Mendengar suara dari kejauhan",
        },
        answer="B",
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
