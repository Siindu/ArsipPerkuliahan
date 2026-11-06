"""
================================================================================
SIPAKAR-HANDMADE — Sistem Pakar Analisis Pemasaran UMK Handmade
Implementasi Fuzzy Logic: Mamdani, Tsukamoto, dan Sugeno
Format Konsol / Terminal Tunggal (Single-file Python)
================================================================================
"""

import math

# ==============================================================================
# 1. DEFINISI VARIABEL DAN 22 INDIKATOR PEMASARAN
# ==============================================================================

DAFTAR_VARIABEL = [
    {
        "id": "X1",
        "nama": "Promosi",
        "deskripsi": "Tingkat permasalahan kegiatan promosi produk.",
        "indikator": [
            ("X1_1", "Konsistensi kegiatan promosi (frekuensi dan jadwal unggahan konten)"),
            ("X1_2", "Penggunaan platform media sosial (variasi platform yang digunakan)"),
            ("X1_3", "Respons calon konsumen terhadap promosi (interaksi likes/komentar/chat)"),
            ("X1_4", "Kelengkapan informasi produk dalam konten (harga, spesifikasi, ukuran)"),
            ("X1_5", "Pemanfaatan fitur digital (reels, cerita, ads, hashtag)"),
        ],
    },
    {
        "id": "X2",
        "nama": "Jangkauan Pemasaran",
        "deskripsi": "Tingkat permasalahan wilayah dan jangkauan pasar.",
        "indikator": [
            ("X2_1", "Luas wilayah pemasaran yang berhasil dijangkau (lokal hingga nasional)"),
            ("X2_2", "Kemampuan menjangkau calon konsumen baru di luar lingkaran yang dikenal"),
            ("X2_3", "Efektivitas media digital dalam menarik calon konsumen luar daerah"),
        ],
    },
    {
        "id": "X3",
        "nama": "Daya Tarik Produk",
        "deskripsi": "Tingkat permasalahan tampilan visual dan keunikan produk.",
        "indikator": [
            ("X3_1", "Kualitas foto produk (pencahayaan, ketajaman, sudut pandang)"),
            ("X3_2", "Keunikan desain produk (ciri khas motif/model handmade)"),
            ("X3_3", "Kejelasan visual tekstur kulit asli dan kerapian jahitan"),
            ("X3_4", "Kemampuan menampilkan proses pembuatan (storytelling behind-the-scenes)"),
        ],
    },
    {
        "id": "X4",
        "nama": "Penetapan Harga",
        "deskripsi": "Tingkat permasalahan strategi penetapan dan kesesuaian harga.",
        "indikator": [
            ("X4_1", "Kalkulasi biaya produksi dalam menentukan harga jual"),
            ("X4_2", "Kesesuaian harga dengan nilai kualitas produk handmade"),
            ("X4_3", "Penerimaan calon konsumen terhadap harga (keluhan kemahalan)"),
        ],
    },
    {
        "id": "X5",
        "nama": "Ketepatan Target Pasar",
        "deskripsi": "Tingkat permasalahan segmentasi dan kesesuaian sasaran.",
        "indikator": [
            ("X5_1", "Kejelasan segmentasi konsumen sasaran (usia, daya beli, preferensi)"),
            ("X5_2", "Kesesuaian media dan gaya komunikasi dengan target pasar"),
            ("X5_3", "Kesesuaian fungsi dan gaya produk dengan kebutuhan konsumen"),
        ],
    },
    {
        "id": "X6",
        "nama": "Loyalitas Pelanggan",
        "deskripsi": "Tingkat permasalahan retensi dan hubungan pelanggan.",
        "indikator": [
            ("X6_1", "Tingkat pembelian ulang (repeat order) oleh pelanggan lama"),
            ("X6_2", "Pemanfaatan kritik dan saran konsumen untuk evaluasi produk"),
            ("X6_3", "Kecepatan dan keramahan dalam penanganan keluhan"),
            ("X6_4", "Upaya menjaga hubungan baik purna jual (follow-up, loyalty promo)"),
        ],
    },
]

# Skala Likert (0 = Sangat Baik / Masalah Minimal, 100 = Sangat Kurang / Masalah Besar)
SKALA_LIKERT = {
    "1": (0, "Sangat Baik (Skor Masalah = 0)"),
    "2": (25, "Baik (Skor Masalah = 25)"),
    "3": (50, "Cukup (Skor Masalah = 50)"),
    "4": (75, "Kurang (Skor Masalah = 75)"),
    "5": (100, "Sangat Kurang (Skor Masalah = 100)"),
}


# ==============================================================================
# 2. FUNGSI MEMBERSHIP (KEANGGOTAAN)
# ==============================================================================

def triangular(x, a, b, c):
    """
    Fungsi keanggotaan Segitiga (Triangular).
    Mendukung segitiga biasa maupun segitiga batas (ujung kiri/kanan).
    - Puncak batas kiri  (a == b): x <= b bernilai 1.0
    - Puncak batas kanan (b == c): x >= b bernilai 1.0
    """
    if a == b and x <= b:
        return 1.0
    if b == c and x >= b:
        return 1.0
    if x <= a or x >= c:
        return 0.0
    elif a < x <= b:
        return (x - a) / (b - a) if b != a else 1.0
    elif b < x < c:
        return (c - x) / (c - b) if c != b else 1.0
    return 0.0


def trapezoidal(x, a, b, c, d):
    """
    Fungsi keanggotaan Trapesium (Trapezoidal).
    Mendukung trapesium biasa maupun bahu (shoulder) batas.
    - Bahu kiri  (a == b): x <= b bernilai 1.0
    - Bahu kanan (c == d): x >= c bernilai 1.0
    """
    if a == b and x <= b:
        return 1.0
    if c == d and x >= c:
        return 1.0
    if x <= a or x >= d:
        return 0.0
    elif a < x < b:
        return (x - a) / (b - a) if b != a else 1.0
    elif b <= x <= c:
        return 1.0
    elif c < x < d:
        return (d - x) / (d - c) if d != c else 1.0
    return 0.0


def gaussian(x, mean, sigma):
    """Fungsi keanggotaan Gaussian (Kurva Lonceng Normal)"""
    if sigma <= 0:
        return 0.0
    return math.exp(-0.5 * ((x - mean) / sigma) ** 2)


def gen_bell(x, a, b, c):
    """Fungsi keanggotaan Generalized Bell"""
    if a <= 0 or b <= 0:
        return 0.0
    term = abs((x - c) / a) ** (2 * b)
    return 1.0 / (1.0 + term)


# ==============================================================================
# 3. FUZZIFIKASI ENAM VARIABEL INPUT
# ==============================================================================
# Distribusi bentuk fungsi keanggotaan:
# X1 Promosi             : Trapezoidal | Triangular  | Gaussian
# X2 Jangkauan Pemasaran : Triangular  | Gaussian    | Generalized Bell
# X3 Daya Tarik Produk   : Gaussian    | Gen. Bell   | Trapezoidal
# X4 Penetapan Harga     : Gen. Bell   | Trapezoidal | Triangular
# X5 Ketepatan Target    : Trapezoidal | Triangular  | Gaussian
# X6 Loyalitas Pelanggan : Triangular  | Gen. Bell   | Trapezoidal

def fuzzifikasi_variabel(var_id, x):
    """
    Menghitung derajat keanggotaan (μ) untuk kategori Rendah, Sedang, dan Tinggi
    pada nilai crisp x (0–100) sesuai pemetaan bentuk fungsi tiap variabel.
    """
    x = float(x)
    hasil = {}

    if var_id == "X1":  # Promosi
        hasil["Rendah"] = trapezoidal(x, 0, 0, 25, 45)
        hasil["Sedang"] = triangular(x, 25, 50, 75)
        hasil["Tinggi"] = gaussian(x, 85, 15)

    elif var_id == "X2":  # Jangkauan Pemasaran
        hasil["Rendah"] = triangular(x, 0, 0, 35)
        hasil["Sedang"] = gaussian(x, 50, 18)
        hasil["Tinggi"] = gen_bell(x, 20, 2.5, 90)

    elif var_id == "X3":  # Daya Tarik Produk
        hasil["Rendah"] = gaussian(x, 10, 18)
        hasil["Sedang"] = gen_bell(x, 20, 2.0, 50)
        hasil["Tinggi"] = trapezoidal(x, 60, 78, 100, 100)

    elif var_id == "X4":  # Penetapan Harga
        hasil["Rendah"] = gen_bell(x, 18, 2.0, 10)
        hasil["Sedang"] = trapezoidal(x, 25, 38, 62, 75)
        hasil["Tinggi"] = triangular(x, 60, 100, 100)

    elif var_id == "X5":  # Ketepatan Target Pasar
        hasil["Rendah"] = trapezoidal(x, 0, 0, 25, 45)
        hasil["Sedang"] = triangular(x, 25, 50, 75)
        hasil["Tinggi"] = gaussian(x, 85, 15)

    elif var_id == "X6":  # Loyalitas Pelanggan
        hasil["Rendah"] = triangular(x, 0, 0, 35)
        hasil["Sedang"] = gen_bell(x, 20, 2.0, 50)
        hasil["Tinggi"] = trapezoidal(x, 60, 78, 100, 100)

    return hasil


def fuzzifikasi_semua(inputs):
    """Menghitung fuzzifikasi untuk keenam variabel input."""
    return {var_id: fuzzifikasi_variabel(var_id, val) for var_id, val in inputs.items()}


# ==============================================================================
# 4. BASIS ATURAN FUZZY (24 ATURAN PAKAR)
# ==============================================================================

FUZZY_RULES = [
    # --------------------------------------------------------------------------
    # KELOMPOK A — PRIORITAS RENDAH (6 Aturan)
    # Kondisi: Seluruh atau hampir seluruh aspek pemasaran dalam kondisi baik
    # --------------------------------------------------------------------------
    {
        "no": 1,
        "if": {"X1": "Rendah", "X2": "Rendah", "X3": "Rendah", "X4": "Rendah", "X5": "Rendah", "X6": "Rendah"},
        "then": "Rendah",
        "alasan": "Seluruh aspek pemasaran bekerja sangat baik; tidak memerlukan perbaikan prioritas.",
    },
    {
        "no": 2,
        "if": {"X1": "Rendah", "X2": "Rendah", "X3": "Rendah", "X4": "Rendah", "X5": "Rendah"},
        "then": "Rendah",
        "alasan": "Promosi, jangkauan, produk, harga, dan target sangat baik; loyalitas stabil.",
    },
    {
        "no": 3,
        "if": {"X1": "Rendah", "X2": "Rendah", "X3": "Rendah", "X5": "Rendah", "X6": "Rendah"},
        "then": "Rendah",
        "alasan": "Lima pilar pemasaran kuat; aspek penetapan harga berada dalam batas aman.",
    },
    {
        "no": 4,
        "if": {"X1": "Rendah", "X2": "Rendah", "X3": "Rendah", "X4": "Rendah", "X6": "Rendah"},
        "then": "Rendah",
        "alasan": "Promosi, jangkauan, produk, harga, dan loyalitas sangat baik; prioritas perbaikan rendah.",
    },
    {
        "no": 5,
        "if": {"X1": "Sedang", "X2": "Rendah", "X3": "Rendah", "X4": "Rendah", "X5": "Rendah", "X6": "Rendah"},
        "then": "Rendah",
        "alasan": "Hanya promosi sedikit berfluktuasi namun seluruh faktor lain sangat kuat.",
    },
    {
        "no": 6,
        "if": {"X1": "Rendah", "X2": "Sedang", "X3": "Rendah", "X4": "Rendah", "X5": "Rendah", "X6": "Rendah"},
        "then": "Rendah",
        "alasan": "Jangkauan pasar sedang tetapi produk dan loyalitas sangat solid.",
    },

    # --------------------------------------------------------------------------
    # KELOMPOK B — PRIORITAS SEDANG (9 Aturan)
    # Kondisi: Sebagian aspek mengalami masalah sedang atau satu aspek bermasalah
    # --------------------------------------------------------------------------
    {
        "no": 7,
        "if": {"X1": "Sedang", "X2": "Sedang", "X3": "Rendah", "X4": "Rendah", "X5": "Rendah", "X6": "Rendah"},
        "then": "Sedang",
        "alasan": "Promosi dan jangkauan mulai melambat; butuh evaluasi pemasaran berkala.",
    },
    {
        "no": 8,
        "if": {"X1": "Sedang", "X2": "Rendah", "X3": "Sedang", "X4": "Rendah", "X5": "Sedang", "X6": "Rendah"},
        "then": "Sedang",
        "alasan": "Promosi, daya tarik produk, dan target pasar menunjukkan gejala permasalahan sedang.",
    },
    {
        "no": 9,
        "if": {"X1": "Tinggi", "X2": "Rendah", "X3": "Rendah", "X4": "Rendah", "X5": "Rendah", "X6": "Rendah"},
        "then": "Sedang",
        "alasan": "Hanya promosi yang sangat bermasalah sementara aspek operasional lain masih sehat.",
    },
    {
        "no": 10,
        "if": {"X1": "Rendah", "X2": "Tinggi", "X3": "Rendah", "X4": "Rendah", "X5": "Rendah", "X6": "Rendah"},
        "then": "Sedang",
        "alasan": "Jangkauan pasar sangat sempit meski produk dan kepuasan pelanggan baik.",
    },
    {
        "no": 11,
        "if": {"X1": "Sedang", "X2": "Sedang", "X3": "Sedang", "X4": "Rendah", "X5": "Rendah", "X6": "Rendah"},
        "then": "Sedang",
        "alasan": "Tiga elemen utama pemasaran (promosi, jangkauan, visual produk) butuh penyegaran.",
    },
    {
        "no": 12,
        "if": {"X1": "Rendah", "X2": "Rendah", "X3": "Sedang", "X4": "Sedang", "X5": "Sedang", "X6": "Rendah"},
        "then": "Sedang",
        "alasan": "Daya tarik produk, harga, dan kesesuaian target perlu diselaraskan kembali.",
    },
    {
        "no": 13,
        "if": {"X1": "Rendah", "X2": "Rendah", "X3": "Rendah", "X4": "Tinggi", "X5": "Rendah", "X6": "Rendah"},
        "then": "Sedang",
        "alasan": "Penetapan harga bermasalah besar; perlu peninjauan ulang struktur HPP dan harga jual.",
    },
    {
        "no": 14,
        "if": {"X1": "Sedang", "X2": "Rendah", "X3": "Rendah", "X4": "Rendah", "X5": "Sedang", "X6": "Sedang"},
        "then": "Sedang",
        "alasan": "Promosi, target sasaran, dan hubungan pelanggan memerlukan perbaikan bertahap.",
    },
    {
        "no": 15,
        "if": {"X1": "Rendah", "X2": "Sedang", "X3": "Rendah", "X4": "Sedang", "X5": "Rendah", "X6": "Sedang"},
        "then": "Sedang",
        "alasan": "Jangkauan, harga, dan loyalitas mengalami penurunan bertahap; perlu perhatian.",
    },

    # --------------------------------------------------------------------------
    # KELOMPOK C — PRIORITAS TINGGI (9 Aturan)
    # Kondisi: Banyak aspek mengalami masalah besar atau terjadi akumulasi masalah
    # --------------------------------------------------------------------------
    {
        "no": 16,
        "if": {"X1": "Tinggi", "X2": "Tinggi", "X3": "Tinggi", "X4": "Tinggi", "X5": "Tinggi", "X6": "Tinggi"},
        "then": "Tinggi",
        "alasan": "Seluruh aspek pemasaran mengalami krisis berat; intervensi perbaikan darurat.",
    },
    {
        "no": 17,
        "if": {"X1": "Tinggi", "X2": "Tinggi", "X3": "Tinggi", "X4": "Sedang", "X5": "Sedang", "X6": "Sedang"},
        "then": "Tinggi",
        "alasan": "Promosi, jangkauan, dan daya tarik visual sangat buruk; penjualan terhambat parah.",
    },
    {
        "no": 18,
        "if": {"X1": "Tinggi", "X2": "Sedang", "X3": "Tinggi", "X4": "Rendah", "X5": "Tinggi", "X6": "Sedang"},
        "then": "Tinggi",
        "alasan": "Promosi, visual produk, dan target salah sasaran; konversi pembelian sangat rendah.",
    },
    {
        "no": 19,
        "if": {"X1": "Sedang", "X2": "Tinggi", "X3": "Sedang", "X4": "Tinggi", "X5": "Tinggi", "X6": "Sedang"},
        "then": "Tinggi",
        "alasan": "Jangkauan buruk disertai harga dan target sasaran keliru; produk tidak terserap pasar.",
    },
    {
        "no": 20,
        "if": {"X1": "Tinggi", "X2": "Tinggi", "X3": "Sedang", "X4": "Sedang", "X5": "Tinggi", "X6": "Tinggi"},
        "then": "Tinggi",
        "alasan": "Pemasaran digital tidak efektif dan retensi pelanggan hilang; prioritas perbaikan tinggi.",
    },
    {
        "no": 21,
        "if": {"X1": "Sedang", "X2": "Sedang", "X3": "Tinggi", "X4": "Tinggi", "X5": "Sedang", "X6": "Tinggi"},
        "then": "Tinggi",
        "alasan": "Daya tarik produk, harga, dan penanganan konsumen bermasalah; merusak citra merek.",
    },
    {
        "no": 22,
        "if": {"X1": "Tinggi", "X2": "Tinggi", "X3": "Rendah", "X4": "Rendah", "X5": "Sedang", "X6": "Tinggi"},
        "then": "Tinggi",
        "alasan": "Produk bagus tetapi promosi dan jangkauan lumpuh serta pelanggan tidak kembali.",
    },
    {
        "no": 23,
        "if": {"X1": "Sedang", "X2": "Sedang", "X3": "Sedang", "X4": "Sedang", "X5": "Sedang", "X6": "Sedang"},
        "then": "Tinggi",
        "alasan": "Semua aspek bermasalah sedang; akumulasi keseluruhan menuntut perbaikan menyeluruh.",
    },
    {
        "no": 24,
        "if": {"X1": "Tinggi", "X2": "Tinggi", "X3": "Sedang", "X4": "Rendah", "X5": "Sedang", "X6": "Sedang"},
        "then": "Tinggi",
        "alasan": "Promosi dan jangkauan sangat buruk menghambat datangnya konsumen baru.",
    },
]


def evaluasi_aturan(fuzzified):
    """
    Mengevaluasi setiap aturan fuzzy menggunakan operasi MIN untuk relasi AND.
    Mengembalikan daftar aturan dengan derajat aktivasi (alpha) > 0.
    """
    aturan_aktif = []
    for rule in FUZZY_RULES:
        kondisi = rule["if"]
        derajat_anteseden = []

        for var_id, label in kondisi.items():
            deg = fuzzified.get(var_id, {}).get(label, 0.0)
            derajat_anteseden.append(deg)

        alpha = min(derajat_anteseden) if derajat_anteseden else 0.0

        if alpha > 1e-9:
            aturan_aktif.append({
                "no": rule["no"],
                "alpha": alpha,
                "then": rule["then"],
                "alasan": rule["alasan"],
                "if": rule["if"],
            })

    return aturan_aktif


# ==============================================================================
# 5. METODE INFERENSI FUZZY
# ==============================================================================

# ------------------------------------------------------------------------------
# A. METODE MAMDANI (Implikasi MIN, Agregasi MAX, Defuzzifikasi Centroid)
# ------------------------------------------------------------------------------
def inferensi_mamdani(aturan_aktif, step=0.5):
    """
    Inferensi Mamdani:
    1. Tiap aturan memotong fungsi keanggotaan output dengan nilai alpha (clipping MIN).
    2. Hasil clipping diagregasikan menggunakan operasi MAX.
    3. Defuzzifikasi dilakukan dengan metode Centroid: z* = Σ(x · μ(x)) / Σ(μ(x)).
    """
    if not aturan_aktif:
        return None

    numerator = 0.0
    denominator = 0.0

    # Domain output: 0 hingga 100
    n_points = int(100.0 / step) + 1
    for i in range(n_points):
        x = i * step

        # MF output: Rendah (Trapesium), Sedang (Segitiga), Tinggi (Trapesium)
        mu_r = trapezoidal(x, 0, 0, 25, 45)
        mu_s = triangular(x, 30, 50, 70)
        mu_t = trapezoidal(x, 55, 75, 100, 100)

        # Agregasi MAX atas seluruh aturan aktif
        mu_agregasi = 0.0
        for r in aturan_aktif:
            alpha = r["alpha"]
            konsekuen = r["then"]
            if konsekuen == "Rendah":
                clipped = min(alpha, mu_r)
            elif konsekuen == "Sedang":
                clipped = min(alpha, mu_s)
            else:  # Tinggi
                clipped = min(alpha, mu_t)

            if clipped > mu_agregasi:
                mu_agregasi = clipped

        numerator += x * mu_agregasi
        denominator += mu_agregasi

    if denominator <= 1e-9:
        return None

    return numerator / denominator


# ------------------------------------------------------------------------------
# B. METODE TSUKAMOTO (Konsekuen Monoton & Rata-rata Terbobot)
# ------------------------------------------------------------------------------
def inversi_tsukamoto(label, alpha):
    """
    Fungsi inversi untuk konsekuen monoton Tsukamoto:
    - Rendah (Monoton Turun): μ(z) = (45 - z) / 45  =>  z = 45 - (alpha * 45)
    - Sedang (Monoton Naik) : μ(z) = (z - 30) / 40  =>  z = 30 + (alpha * 40)
    - Tinggi (Monoton Naik) : μ(z) = (z - 55) / 45  =>  z = 55 + (alpha * 45)
    """
    alpha = max(0.0, min(1.0, alpha))
    if label == "Rendah":
        return 45.0 - alpha * 45.0
    elif label == "Sedang":
        return 30.0 + alpha * 40.0
    elif label == "Tinggi":
        return 55.0 + alpha * 45.0
    return 50.0


def inferensi_tsukamoto(aturan_aktif):
    """
    Inferensi Tsukamoto:
    1. Tiap aturan dihitung nilai z-nya melalui fungsi monoton konsekuen.
    2. Hasil akhir diperoleh dari Rata-rata Terbobot: z* = Σ(alpha_i · z_i) / Σ(alpha_i).
    """
    if not aturan_aktif:
        return None

    total_alpha = 0.0
    weighted_sum = 0.0

    for r in aturan_aktif:
        alpha = r["alpha"]
        z_i = inversi_tsukamoto(r["then"], alpha)
        r["z_tsukamoto"] = z_i
        total_alpha += alpha
        weighted_sum += alpha * z_i

    if total_alpha <= 1e-9:
        return None

    return weighted_sum / total_alpha


# ------------------------------------------------------------------------------
# C. METODE SUGENO (Orde Nol / Konstanta Crisp & Rata-rata Terbobot)
# ------------------------------------------------------------------------------
KONSTANTA_SUGENO = {
    "Rendah": 20.0,
    "Sedang": 50.0,
    "Tinggi": 85.0,
}

def inferensi_sugeno(aturan_aktif):
    """
    Inferensi Sugeno Orde-0:
    1. Konsekuen berupa nilai konstanta tetap k_i (Rendah=20, Sedang=50, Tinggi=85).
    2. Hasil akhir dihitung dengan Rata-rata Terbobot: z* = Σ(alpha_i · k_i) / Σ(alpha_i).
    """
    if not aturan_aktif:
        return None

    total_alpha = 0.0
    weighted_sum = 0.0

    for r in aturan_aktif:
        alpha = r["alpha"]
        k_i = KONSTANTA_SUGENO[r["then"]]
        r["k_sugeno"] = k_i
        total_alpha += alpha
        weighted_sum += alpha * k_i

    if total_alpha <= 1e-9:
        return None

    return weighted_sum / total_alpha


def kategorikan_prioritas(nilai):
    """Mengelompokkan nilai numerik output (0–100) ke dalam kategori linguistik."""
    if nilai is None:
        return "N/A (Tidak Ada Aturan Aktif)"
    if nilai < 40.0:
        return "Rendah"
    elif nilai < 65.0:
        return "Sedang"
    else:
        return "Tinggi"


# ==============================================================================
# 6. PEMROSESAN DAN PENGHITUNGAN SKOR INPUT
# ==============================================================================

def hitung_skor_variabel(jawaban_indikator):
    """
    Menghitung skor sebuah variabel dari daftar nilai indikatornya.
    Menggunakan rata-rata aritmetika atas indikator yang valid (bukan None).
    Jika seluruh indikator None (Belum Diketahui), kembalikan None.
    """
    valid = [s for s in jawaban_indikator if s is not None]
    if not valid:
        return None
    return sum(valid) / len(valid)


def jalankan_analisis(nilai_input):
    """
    Fungsi inti yang menerima 6 nilai input (0–100) dan menjalankan:
    fuzzifikasi -> evaluasi aturan -> Mamdani -> Tsukamoto -> Sugeno -> perbandingan.
    """
    print("\n" + "=" * 65)
    print("HASIL PERHITUNGAN INPUT VARIABEL (0–100)")
    print("=" * 65)
    for var in DAFTAR_VARIABEL:
        vid = var["id"]
        vname = var["nama"]
        val = nilai_input.get(vid, 0.0)
        print(f"  {vid} {vname:<25}: {val:6.2f} (Skor Masalah)")

    # 1. Fuzzifikasi
    fuzzified = fuzzifikasi_semua(nilai_input)

    print("\n" + "-" * 65)
    print("DERAJAT KEANGGOTAAN (FUZZIFIKASI)")
    print("-" * 65)
    print(f"  {'Variabel':<28} {'μ(Rendah)':<12} {'μ(Sedang)':<12} {'μ(Tinggi)':<12}")
    for var in DAFTAR_VARIABEL:
        vid = var["id"]
        vname = var["nama"]
        d = fuzzified[vid]
        print(f"  {vid + ' ' + vname:<28} {d['Rendah']:<12.4f} {d['Sedang']:<12.4f} {d['Tinggi']:<12.4f}")

    # 2. Evaluasi Aturan
    aturan_aktif = evaluasi_aturan(fuzzified)

    print("\n" + "-" * 65)
    print(f"ATURAN FUZZY YANG AKTIF ({len(aturan_aktif)} dari 24 Aturan)")
    print("-" * 65)
    if not aturan_aktif:
        print("  [PERINGATAN] Tidak ada aturan yang aktif untuk kombinasi input ini.")
        print("  Penanganan transparan: Sistem tidak memberikan hasil palsu / NaN.")
    else:
        for r in aturan_aktif:
            kondisi_str = " ∧ ".join([f"{k}={v}" for k, v in r["if"].items()])
            print(f"  Rule {r['no']:>2} [α = {r['alpha']:.4f}]: IF {kondisi_str} THEN {r['then']}")

    # 3. Inferensi Tiga Metode
    hasil_mamdani = inferensi_mamdani(aturan_aktif)
    hasil_tsukamoto = inferensi_tsukamoto(aturan_aktif)
    hasil_sugeno = inferensi_sugeno(aturan_aktif)

    kat_mamdani = kategorikan_prioritas(hasil_mamdani)
    kat_tsukamoto = kategorikan_prioritas(hasil_tsukamoto)
    kat_sugeno = kategorikan_prioritas(hasil_sugeno)

    # 4. Tabel Perbandingan Hasil
    print("\n" + "=" * 65)
    print("TABEL PERBANDINGAN HASIL TIGA METODE FUZZY")
    print("=" * 65)
    print(f"  {'Metode Inferensi':<20} {'Nilai Output':<15} {'Kategori Prioritas':<20}")
    print("  " + "-" * 57)

    def format_out(val):
        return f"{val:6.2f}" if val is not None else "N/A"

    print(f"  {'Mamdani (Centroid)':<20} {format_out(hasil_mamdani):<15} {kat_mamdani:<20}")
    print(f"  {'Tsukamoto (Monoton)':<20} {format_out(hasil_tsukamoto):<15} {kat_tsukamoto:<20}")
    print(f"  {'Sugeno (Orde Nol)':<20} {format_out(hasil_sugeno):<15} {kat_sugeno:<20}")
    print("  " + "-" * 57)

    # Selisih numerik
    outputs = [v for v in [hasil_mamdani, hasil_tsukamoto, hasil_sugeno] if v is not None]
    if len(outputs) >= 2:
        diff_max = max(outputs) - min(outputs)
        print(f"  Variasi Hasil Antar-Metode (Maks - Min): {diff_max:.2f}")

    # 5. Kesimpulan dan Rekomendasi
    print("\n" + "=" * 65)
    print("KESIMPULAN DAN REKOMENDASI PERBAIKAN PEMASARAN")
    print("=" * 65)

    kategori_terpilih = kat_mamdani if hasil_mamdani is not None else kat_tsukamoto
    print(f"  Prioritas Perbaikan Pemasaran: {kategori_terpilih.upper()}")

    if kategori_terpilih == "Rendah":
        print("  Ulasan: Kondisi pemasaran UMK saat ini berjalan sangat baik.")
        print("  Fokus : Pertahankan konsistensi kualitas promosi dan loyalitas pelanggan.")
    elif kategori_terpilih == "Sedang":
        print("  Ulasan: Terdapat beberapa hambatan pada pemasaran yang perlu penyesuaian.")
        print("  Fokus : Lakukan evaluasi pada aspek dengan nilai skor masalah tertinggi.")
    elif kategori_terpilih == "Tinggi":
        print("  Ulasan: Permasalahan pemasaran tergolong kritis dan mendesak untuk dibenahi.")
        print("  Fokus : Segera susun strategi perbaikan prioritas pada promosi dan jangkauan.")
    else:
        print("  Ulasan: Data input berada di luar kombinasi 24 basis aturan.")

    # Tampilkan aspek paling bermasalah
    sorted_issues = sorted(nilai_input.items(), key=lambda item: item[1], reverse=True)
    nama_dict = {v["id"]: v["nama"] for v in DAFTAR_VARIABEL}
    print("\n  Urutan Aspek Paling Bermasalah (Skor Tertinggi):")
    for rank, (vid, score) in enumerate(sorted_issues, 1):
        print(f"   {rank}. {vid} ({nama_dict[vid]}): {score:.1f}/100")
    print("=" * 65)


# ==============================================================================
# 7. SKENARIO PENGUJIAN AKADEMIS BAWAAN
# ==============================================================================

SKENARIO_UJI = [
    {
        "nama": "Kondisi Pemasaran Sangat Baik",
        "deskripsi": "Semua aspek pemasaran berjalan optimal, hampir tidak ada kendala.",
        "inputs": {"X1": 5.0, "X2": 5.0, "X3": 5.0, "X4": 5.0, "X5": 5.0, "X6": 5.0},
    },
    {
        "nama": "Kondisi Pemasaran Sedang",
        "deskripsi": "Seluruh aspek pemasaran berada di tingkat rata-rata (skor 50).",
        "inputs": {"X1": 50.0, "X2": 50.0, "X3": 50.0, "X4": 50.0, "X5": 50.0, "X6": 50.0},
    },
    {
        "nama": "Kondisi Beberapa Aspek Bermasalah",
        "deskripsi": "Promosi dan jangkauan bermasalah tinggi, aspek lain sedang/baik.",
        "inputs": {"X1": 80.0, "X2": 85.0, "X3": 45.0, "X4": 30.0, "X5": 60.0, "X6": 40.0},
    },
    {
        "nama": "Kondisi Pemasaran Sangat Buruk",
        "deskripsi": "Hampir seluruh aspek pemasaran mengalami kegagalan/masalah berat.",
        "inputs": {"X1": 90.0, "X2": 92.0, "X3": 88.0, "X4": 85.0, "X5": 93.0, "X6": 87.0},
    },
    {
        "nama": "Batas Minimum (Input = 0)",
        "deskripsi": "Uji stabilitas matematis pada nilai batas bawah absolut 0.",
        "inputs": {"X1": 0.0, "X2": 0.0, "X3": 0.0, "X4": 0.0, "X5": 0.0, "X6": 0.0},
    },
    {
        "nama": "Batas Maksimum (Input = 100)",
        "deskripsi": "Uji stabilitas matematis pada nilai batas atas absolut 100.",
        "inputs": {"X1": 100.0, "X2": 100.0, "X3": 100.0, "X4": 100.0, "X5": 100.0, "X6": 100.0},
    },
    {
        "nama": "Uji Transparansi: Kondisi Tanpa Aturan Aktif",
        "deskripsi": "Kombinasi ekstrem berselang-seling untuk menguji penanganan tanpa error NaN.",
        "inputs": {"X1": 0.0, "X2": 100.0, "X3": 0.0, "X4": 100.0, "X5": 0.0, "X6": 100.0},
    },
]


def menu_pengujian():
    """Menampilkan pilihan skenario pengujian bawaan."""
    print("\n" + "=" * 65)
    print("PILIHAN SKENARIO PENGUJIAN AKADEMIS")
    print("=" * 65)
    for idx, sc in enumerate(SKENARIO_UJI, 1):
        print(f"[{idx}] {sc['nama']}")
        print(f"    {sc['deskripsi']}")
    print("[0] Jalankan Semua Skenario Sekaligus")
    print("[K] Kembali ke Menu Utama")

    pilihan = input("\nPilih nomor skenario: ").strip()

    if pilihan.lower() == "k":
        return

    if pilihan == "0":
        for sc in SKENARIO_UJI:
            print("\n" + "#" * 65)
            print(f"MENJALANKAN: {sc['nama'].upper()}")
            print("#" * 65)
            jalankan_analisis(sc["inputs"])
    else:
        try:
            idx = int(pilihan) - 1
            if 0 <= idx < len(SKENARIO_UJI):
                sc = SKENARIO_UJI[idx]
                print("\n" + "#" * 65)
                print(f"MENJALANKAN: {sc['nama'].upper()}")
                print(f"Deskripsi: {sc['deskripsi']}")
                print("#" * 65)
                jalankan_analisis(sc["inputs"])
            else:
                print("[Error] Pilihan nomor skenario tidak valid.")
        except ValueError:
            print("[Error] Input harus berupa angka.")


# ==============================================================================
# 8. INPUT INTERAKTIF 22 INDIKATOR
# ==============================================================================

def input_manual_indikator():
    """
    Mengumpulkan jawaban pengguna untuk 22 indikator dengan opsi Likert 1–5
    atau opsi 'B' (Belum Diketahui).
    """
    print("\n" + "=" * 65)
    print("PENGUMPULAN DATA PEMASARAN UMK (22 INDIKATOR)")
    print("=" * 65)
    print("Skala Penilaian (Skor mengukur tingkat permasalahan):")
    print("  1 = Sangat Baik   (Skor 0   - Tidak bermasalah)")
    print("  2 = Baik          (Skor 25  - Masalah kecil)")
    print("  3 = Cukup         (Skor 50  - Masalah sedang)")
    print("  4 = Kurang        (Skor 75  - Masalah besar)")
    print("  5 = Sangat Kurang (Skor 100 - Masalah sangat parah)")
    print("  B = Belum Diketahui (Dikeluarkan dari perhitungan rata-rata)")
    print("=" * 65)

    nilai_input = {}

    for var in DAFTAR_VARIABEL:
        vid = var["id"]
        vname = var["nama"]
        print(f"\n>>> Variabel {vid}: {vname} ({var['deskripsi']})")

        jawaban_var = []
        for code, label in var["indikator"]:
            while True:
                prompt = f"  [{code}] {label}\n  Pilihan [1-5 / B]: "
                jawaban = input(prompt).strip().upper()

                if jawaban in SKALA_LIKERT:
                    skor = SKALA_LIKERT[jawaban][0]
                    jawaban_var.append(skor)
                    break
                elif jawaban == "B":
                    jawaban_var.append(None)
                    print("     -> Ditandai sebagai 'Belum Diketahui'.")
                    break
                else:
                    print("     [Error] Masukkan angka 1 sampai 5, atau 'B'. Coba lagi.")

        skor_hitung = hitung_skor_variabel(jawaban_var)

        if skor_hitung is None:
            print(f"\n[PERINGATAN KRITIS] Seluruh indikator pada variabel {vid} belum diketahui.")
            print("Data tidak lengkap untuk menjalankan proses fuzzy. Silakan ulangi.")
            return

        nilai_input[vid] = skor_hitung
        print(f"  => Rata-rata Skor {vid} ({vname}): {skor_hitung:.2f}")

    jalankan_analisis(nilai_input)


# ==============================================================================
# 9. FUNGSI UTAMA (MAIN LOOP)
# ==============================================================================

def main():
    """Fungsi utama program SIPAKAR-HANDMADE."""
    while True:
        print("\n" + "=" * 65)
        print("          SIPAKAR-HANDMADE — FUZZY LOGIC SYSTEM          ")
        print(" Sistem Pakar Analisis Pemasaran Dompet & Tas Kulit UMK  ")
        print("        Metode: Mamdani | Tsukamoto | Sugeno (Orde 0)    ")
        print("=" * 65)
        print("Menu Pilihan:")
        print("  [1] Input Manual 22 Indikator Pemasaran")
        print("  [2] Uji Cepat Menggunakan Skenario Kasus Bawaan")
        print("  [3] Tentang Sistem & Metode Fuzzy")
        print("  [4] Keluar Program")
        print("=" * 65)

        pilihan = input("Masukkan pilihan menu [1-4]: ").strip()

        if pilihan == "1":
            input_manual_indikator()
        elif pilihan == "2":
            menu_pengujian()
        elif pilihan == "3":
            print("\n" + "=" * 65)
            print("TENTANG SIPAKAR-HANDMADE")
            print("=" * 65)
            print("Sistem ini mengevaluasi 6 aspek pemasaran melalui 22 indikator:")
            print("  X1: Promosi (5 indikator)")
            print("  X2: Jangkauan Pemasaran (3 indikator)")
            print("  X3: Daya Tarik Produk (4 indikator)")
            print("  X4: Penetapan Harga (3 indikator)")
            print("  X5: Ketepatan Target Pasar (3 indikator)")
            print("  X6: Loyalitas Pelanggan (4 indikator)")
            print("\nTiga Metode Inferensi yang Digunakan:")
            print("  1. Mamdani   : Min-Max implication-aggregation, Defuzzifikasi Centroid.")
            print("  2. Tsukamoto : Konsekuen fungsi monoton naik/turun, Weighted Average.")
            print("  3. Sugeno    : Model orde-0 konstanta (20, 50, 85), Weighted Average.")
            print("\nCatatan Akademis:")
            print("  Sistem menggunakan 24 aturan fuzzy pakar yang dirancang rasional.")
            print("  Skor output (0-100) menentukan Prioritas Perbaikan Pemasaran:")
            print("  - 0  s/d <40 : Prioritas Rendah")
            print("  - 40 s/d <65 : Prioritas Sedang")
            print("  - 65 s/d 100 : Prioritas Tinggi")
            print("=" * 65)
        elif pilihan == "4":
            print("\nTerima kasih telah menggunakan SIPAKAR-HANDMADE. Sampai jumpa!")
            break
        else:
            print("\n[Error] Pilihan menu tidak valid. Masukkan angka 1, 2, 3, atau 4.")


if __name__ == "__main__":
    main()
