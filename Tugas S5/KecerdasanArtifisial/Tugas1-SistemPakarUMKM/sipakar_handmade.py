"""
SIPAKAR-HANDMADE
Sistem Pakar Diagnosis Permasalahan Pemasaran
UMK Dompet dan Tas Handmade

Mata Kuliah  : Kecerdasan Artifisial
Metode       : Forward Chaining dan Backward Chaining
Bahasa       : Python (Standar Library)
"""

# =============================================================================
# BAGIAN 1 — DATA PERTANYAAN / FAKTA
# Terdapat 20 fakta: F01 s/d F20.
# Semua fakta memiliki jawaban Ya/Tidak, kecuali F13 (Ya/Tidak/Belum diketahui).
# =============================================================================

PERTANYAAN = [
    {
        "kode"    : "F01",
        "teks"    : (
            "Apakah usaha melakukan promosi produk secara konsisten "
            "melalui media online?"
        ),
        "pilihan" : ["Ya", "Tidak"],
        "catatan" : None,
    },
    {
        "kode"    : "F02",
        "teks"    : (
            "Apakah usaha menggunakan lebih dari satu platform media sosial "
            "untuk mempromosikan produk?"
        ),
        "pilihan" : ["Ya", "Tidak"],
        "catatan" : "Catatan: Marketplace tidak dihitung sebagai platform media sosial.",
    },
    {
        "kode"    : "F03",
        "teks"    : (
            "Apakah promosi produk mendapatkan respons dari calon pembeli "
            "yang menunjukkan minat untuk membeli?"
        ),
        "pilihan" : ["Ya", "Tidak"],
        "catatan" : "Catatan: Like saja tidak dianggap sebagai respons minat beli.",
    },
    {
        "kode"    : "F04",
        "teks"    : (
            "Menurut Anda, apakah informasi produk yang disampaikan melalui "
            "media online sudah cukup lengkap untuk membantu calon pembeli "
            "memahami produk?"
        ),
        "pilihan" : ["Ya", "Tidak"],
        "catatan" : (
            "Contoh informasi: jenis kulit, ukuran, warna, fungsi, harga, "
            "dan cara pemesanan."
        ),
    },
    {
        "kode"    : "F05",
        "teks"    : (
            "Apakah usaha pernah mendapatkan calon pembeli yang berasal dari "
            "luar wilayah sekitar lokasi usaha melalui pemasaran online?"
        ),
        "pilihan" : ["Ya", "Tidak"],
        "catatan" : (
            "Catatan: Calon pembeli harus benar-benar menghubungi atau "
            "menunjukkan minat, bukan hanya melihat konten."
        ),
    },
    {
        "kode"    : "F06",
        "teks"    : (
            "Apakah usaha memanfaatkan fitur yang tersedia pada media sosial "
            "atau marketplace untuk memperkenalkan, menampilkan, atau "
            "memasarkan produk?"
        ),
        "pilihan" : ["Ya", "Tidak"],
        "catatan" : (
            "Contoh: Instagram Stories, Reels, TikTok Video, katalog "
            "marketplace, etalase, atau fitur promosi."
        ),
    },
    {
        "kode"    : "F07",
        "teks"    : (
            "Apakah foto produk yang digunakan dalam pemasaran online sudah "
            "memiliki kualitas yang baik dari segi kejelasan, pencahayaan, "
            "latar belakang, komposisi, dan kualitas pengambilan gambar?"
        ),
        "pilihan" : ["Ya", "Tidak"],
        "catatan" : None,
    },
    {
        "kode"    : "F08",
        "teks"    : (
            "Apakah produk dompet dan tas handmade yang dihasilkan memiliki "
            "keunikan atau ciri khas desain yang membedakannya dari produk "
            "sejenis?"
        ),
        "pilihan" : ["Ya", "Tidak"],
        "catatan" : None,
    },
    {
        "kode"    : "F09",
        "teks"    : (
            "Apakah foto produk menampilkan tekstur bahan kulit dan kualitas "
            "jahitan dengan jelas?"
        ),
        "pilihan" : ["Ya", "Tidak"],
        "catatan" : (
            "Catatan: Fakta ini menilai kejelasan tampilan foto, bukan "
            "kualitas bahan atau jahitan yang sebenarnya."
        ),
    },
    {
        "kode"    : "F10",
        "teks"    : (
            "Apakah usaha menjelaskan atau memperkenalkan proses pembuatan "
            "produk secara handmade kepada calon pembeli melalui media online?"
        ),
        "pilihan" : ["Ya", "Tidak"],
        "catatan" : None,
    },
    {
        "kode"    : "F11",
        "teks"    : (
            "Apakah penetapan harga jual produk mempertimbangkan biaya "
            "produksi dan nilai tambah yang dimiliki produk handmade?"
        ),
        "pilihan" : ["Ya", "Tidak"],
        "catatan" : None,
    },
    {
        "kode"    : "F12",
        "teks"    : (
            "Apakah harga jual produk dinilai sudah kompetitif dibandingkan "
            "dengan harga produk sejenis yang ditawarkan oleh usaha lain?"
        ),
        "pilihan" : ["Ya", "Tidak"],
        "catatan" : None,
    },
    {
        "kode"    : "F13",
        "teks"    : (
            "Apakah calon pembeli pernah memberikan respons yang menunjukkan "
            "bahwa harga produk sesuai dengan kemampuan daya beli mereka?"
        ),
        # F13 memiliki tiga pilihan — nilai None untuk "Belum diketahui"
        "pilihan" : ["Ya", "Tidak", "Belum diketahui"],
        "catatan" : None,
    },
    {
        "kode"    : "F14",
        "teks"    : (
            "Apakah usaha telah menentukan kelompok target pasar secara "
            "spesifik berdasarkan karakteristik calon pembeli yang ingin "
            "dijangkau?"
        ),
        "pilihan" : ["Ya", "Tidak"],
        "catatan" : (
            "Contoh karakteristik: usia, pekerjaan, gaya hidup, minat, "
            "atau kebutuhan."
        ),
    },
    {
        "kode"    : "F15",
        "teks"    : (
            "Apakah platform online dan konten promosi yang digunakan telah "
            "disesuaikan dengan karakteristik kelompok target pasar yang dituju?"
        ),
        "pilihan" : ["Ya", "Tidak"],
        "catatan" : None,
    },
    {
        "kode"    : "F16",
        "teks"    : (
            "Apakah produk dompet dan tas handmade berbahan kulit yang "
            "ditawarkan telah disesuaikan dengan kebutuhan dan preferensi "
            "calon pembeli?"
        ),
        "pilihan" : ["Ya", "Tidak"],
        "catatan" : None,
    },
    {
        "kode"    : "F17",
        "teks"    : (
            "Apakah usaha memiliki pelanggan yang melakukan pembelian ulang "
            "secara rutin atau berulang dalam periode tertentu?"
        ),
        "pilihan" : ["Ya", "Tidak"],
        "catatan" : (
            "Catatan: Penilaian berdasarkan pengamatan pemilik usaha, tanpa "
            "menetapkan ambang jumlah transaksi tertentu."
        ),
    },
    {
        "kode"    : "F18",
        "teks"    : (
            "Apakah usaha pernah menerima umpan balik dari pelanggan mengenai "
            "produk atau pengalaman pembelian mereka?"
        ),
        "pilihan" : ["Ya", "Tidak"],
        "catatan" : (
            "Contoh: komentar, ulasan, kritik, saran, atau penilaian pelanggan."
        ),
    },
    {
        "kode"    : "F19",
        "teks"    : (
            "Apakah usaha memberikan tanggapan terhadap keluhan pelanggan "
            "yang disampaikan mengenai produk atau pelayanan melalui media "
            "komunikasi online?"
        ),
        "pilihan" : ["Ya", "Tidak"],
        "catatan" : (
            "Catatan: Jika belum pernah menerima keluhan, jawaban tetap Tidak. "
            "Hal ini merupakan keterbatasan instrumen."
        ),
    },
    {
        "kode"    : "F20",
        "teks"    : (
            "Apakah usaha melakukan upaya untuk menjaga hubungan dengan "
            "pelanggan agar mereka tetap tertarik melakukan pembelian kembali?"
        ),
        "pilihan" : ["Ya", "Tidak"],
        "catatan" : None,
    },
]

# =============================================================================
# BAGIAN 2 — BASIS PENGETAHUAN: 30 ATURAN IF-THEN
#
# Setiap aturan direpresentasikan sebagai dict dengan field:
#   kode      : kode aturan unik (string)
#   kondisi   : list of (kode_fakta, nilai_yang_diharapkan)
#   diagnosis : kode diagnosis yang dihasilkan jika kondisi terpenuhi
#
# Nilai kondisi:
#   True  -> fakta harus bernilai True  (jawaban "Ya")
#   False -> fakta harus bernilai False (jawaban "Tidak")
#   None  -> TIDAK DIGUNAKAN sebagai kondisi (sesuai spesifikasi F13)
# =============================================================================

BASIS_PENGETAHUAN = [
    # ---- D01: Promosi kurang efektif ----------------------------------------
    {
        "kode"      : "R01",
        "kondisi"   : [("F01", False), ("F03", False)],
        "diagnosis" : "D01",
    },
    {
        "kode"      : "R02",
        "kondisi"   : [("F01", False), ("F04", False)],
        "diagnosis" : "D01",
    },
    {
        "kode"      : "R03",
        "kondisi"   : [("F02", False), ("F03", False)],
        "diagnosis" : "D01",
    },
    {
        "kode"      : "R04",
        "kondisi"   : [("F04", False), ("F06", False)],
        "diagnosis" : "D01",
    },
    {
        "kode"      : "R05",
        "kondisi"   : [("F02", False), ("F01", True), ("F04", False)],
        "diagnosis" : "D01",
    },

    # ---- D02: Jangkauan pemasaran terbatas ----------------------------------
    {
        "kode"      : "R06",
        "kondisi"   : [("F05", False), ("F02", False)],
        "diagnosis" : "D02",
    },
    {
        "kode"      : "R07",
        "kondisi"   : [("F05", False), ("F06", False)],
        "diagnosis" : "D02",
    },
    {
        "kode"      : "R08",
        "kondisi"   : [("F05", False), ("F01", False)],
        "diagnosis" : "D02",
    },
    {
        "kode"      : "R09",
        "kondisi"   : [("F05", False), ("F15", False)],
        "diagnosis" : "D02",
    },
    {
        "kode"      : "R10",
        "kondisi"   : [("F05", False), ("F04", False)],
        "diagnosis" : "D02",
    },

    # ---- D03: Daya tarik produk kurang optimal ------------------------------
    {
        "kode"      : "R11",
        "kondisi"   : [("F07", False), ("F09", False)],
        "diagnosis" : "D03",
    },
    {
        "kode"      : "R12",
        "kondisi"   : [("F08", False), ("F07", False)],
        "diagnosis" : "D03",
    },
    {
        "kode"      : "R13",
        "kondisi"   : [("F08", False), ("F09", False)],
        "diagnosis" : "D03",
    },
    {
        "kode"      : "R14",
        "kondisi"   : [("F07", False), ("F04", False)],
        "diagnosis" : "D03",
    },
    {
        "kode"      : "R15",
        "kondisi"   : [("F08", False), ("F10", False)],
        "diagnosis" : "D03",
    },

    # ---- D04: Penetapan harga kurang tepat ----------------------------------
    {
        "kode"      : "R16",
        "kondisi"   : [("F11", False), ("F12", False)],
        "diagnosis" : "D04",
    },
    {
        "kode"      : "R17",
        "kondisi"   : [("F11", False), ("F13", False)],
        "diagnosis" : "D04",
    },
    {
        "kode"      : "R18",
        "kondisi"   : [("F12", False), ("F13", False)],
        "diagnosis" : "D04",
    },
    {
        "kode"      : "R19",
        "kondisi"   : [("F11", False), ("F04", False)],
        "diagnosis" : "D04",
    },
    {
        "kode"      : "R20",
        "kondisi"   : [("F12", False), ("F04", False)],
        "diagnosis" : "D04",
    },

    # ---- D05: Target pasar belum tepat --------------------------------------
    {
        "kode"      : "R21",
        "kondisi"   : [("F14", False), ("F15", False)],
        "diagnosis" : "D05",
    },
    {
        "kode"      : "R22",
        "kondisi"   : [("F14", False), ("F16", False)],
        "diagnosis" : "D05",
    },
    {
        "kode"      : "R23",
        "kondisi"   : [("F15", False), ("F16", False)],
        "diagnosis" : "D05",
    },
    {
        "kode"      : "R24",
        "kondisi"   : [("F14", True), ("F15", False), ("F03", False)],
        "diagnosis" : "D05",
    },
    {
        "kode"      : "R25",
        "kondisi"   : [("F14", True), ("F16", False), ("F03", False)],
        "diagnosis" : "D05",
    },

    # ---- D06: Loyalitas pelanggan rendah ------------------------------------
    {
        "kode"      : "R26",
        "kondisi"   : [("F17", False), ("F18", False)],
        "diagnosis" : "D06",
    },
    {
        "kode"      : "R27",
        "kondisi"   : [("F17", False), ("F20", False)],
        "diagnosis" : "D06",
    },
    {
        "kode"      : "R28",
        "kondisi"   : [("F18", False), ("F20", False)],
        "diagnosis" : "D06",
    },
    {
        "kode"      : "R29",
        "kondisi"   : [("F17", False), ("F19", False)],
        "diagnosis" : "D06",
    },
    {
        "kode"      : "R30",
        "kondisi"   : [("F17", True), ("F19", False), ("F20", False)],
        "diagnosis" : "D06",
    },
]

# =============================================================================
# BAGIAN 3 — DATA DIAGNOSIS DAN REKOMENDASI
# =============================================================================

DIAGNOSIS_INFO = {
    "D01": {"label": "Promosi kurang efektif"},
    "D02": {"label": "Jangkauan pemasaran terbatas"},
    "D03": {"label": "Daya tarik produk kurang optimal"},
    "D04": {"label": "Penetapan harga kurang tepat"},
    "D05": {"label": "Target pasar belum tepat"},
    "D06": {"label": "Loyalitas pelanggan rendah"},
}

# Urutan diagnosis untuk tampilan yang konsisten
URUTAN_DIAGNOSIS = ["D01", "D02", "D03", "D04", "D05", "D06"]

# =============================================================================
# BAGIAN 3b — FUNGSI REKOMENDASI KONDISIONAL
# Menghasilkan rekomendasi yang relevan berdasarkan nilai fakta aktual.
# Setiap butir rekomendasi hanya ditampilkan jika kondisi faktanya bermasalah.
# Rekomendasi tidak diberikan untuk kondisi yang sudah dinilai baik pengguna.
# =============================================================================

def buat_rekomendasi_kondisional(kode_diagnosis, fakta):
    """
    Menghasilkan daftar rekomendasi relevan untuk suatu diagnosis
    berdasarkan jawaban fakta aktual pengguna.

    Prinsip:
      - Rekomendasi 'perbaiki X' hanya muncul jika fakta X = False.
      - Rekomendasi 'pertahankan X' hanya muncul jika fakta X = True.
      - Fakta None (F13 = Belum diketahui) menghasilkan rekomendasi
        pengumpulan informasi, bukan rekomendasi perbaikan atau
        rekomendasi pertahankan.
      - Tidak ada rekomendasi yang bertentangan atau berulang.

    Args:
        kode_diagnosis : str kode diagnosis ("D01"-"D06")
        fakta          : dict kode_fakta -> True / False / None

    Returns:
        list of str berisi butir rekomendasi yang relevan.
    """
    rekomendasi = []

    if kode_diagnosis == "D01":
        # Fakta relevan: F01, F02, F03, F04, F06
        if fakta.get("F01") is False:
            rekomendasi.append(
                "Tingkatkan konsistensi promosi melalui media online."
            )
        if fakta.get("F04") is False:
            rekomendasi.append(
                "Lengkapi informasi produk (jenis kulit, ukuran, warna, "
                "harga, cara pemesanan)."
            )
        if fakta.get("F02") is False:
            rekomendasi.append(
                "Gunakan lebih dari satu platform media sosial untuk "
                "memperluas jangkauan promosi."
            )
        if fakta.get("F03") is False:
            rekomendasi.append(
                "Buat konten promosi yang lebih informatif dan menarik "
                "agar calon pembeli tertarik merespons."
            )
        if fakta.get("F06") is False:
            rekomendasi.append(
                "Manfaatkan fitur platform (Stories, Reels, TikTok Video, "
                "katalog marketplace) untuk mempromosikan produk."
            )

    elif kode_diagnosis == "D02":
        # Fakta relevan: F05, F01, F02, F04, F06, F15
        # F05=Tidak adalah syarat wajib semua aturan D02
        if fakta.get("F05") is False:
            rekomendasi.append(
                "Kembangkan promosi untuk menjangkau calon pembeli "
                "dari luar wilayah sekitar."
            )
        if fakta.get("F02") is False:
            rekomendasi.append(
                "Perluas kehadiran usaha ke lebih banyak platform "
                "media sosial yang relevan."
            )
        if fakta.get("F06") is False:
            rekomendasi.append(
                "Manfaatkan fitur digital (Stories, Reels, etalase "
                "marketplace) untuk meningkatkan visibilitas produk."
            )
        if fakta.get("F01") is False:
            rekomendasi.append(
                "Lakukan promosi secara lebih konsisten agar produk "
                "lebih mudah ditemukan calon pembeli baru."
            )
        if fakta.get("F15") is False:
            rekomendasi.append(
                "Sesuaikan platform dan konten promosi dengan "
                "karakteristik target pasar yang ingin dijangkau."
            )
        if fakta.get("F04") is False:
            rekomendasi.append(
                "Lengkapi informasi produk agar calon pembeli dari "
                "luar wilayah dapat memahami produk dengan baik."
            )

    elif kode_diagnosis == "D03":
        # Fakta relevan: F07, F08, F09, F10, F04
        if fakta.get("F07") is False:
            rekomendasi.append(
                "Perbaiki kualitas foto produk dari segi kejelasan, "
                "pencahayaan, latar belakang, dan komposisi."
            )
        if fakta.get("F09") is False:
            rekomendasi.append(
                "Tampilkan tekstur bahan kulit dan detail kualitas "
                "jahitan secara jelas dalam foto produk."
            )
        if fakta.get("F08") is False:
            rekomendasi.append(
                "Kembangkan ciri khas desain produk agar lebih mudah "
                "dikenali dan dibedakan dari produk sejenis."
            )
        if fakta.get("F10") is False:
            rekomendasi.append(
                "Perkenalkan proses pembuatan produk secara handmade "
                "melalui foto, video, atau konten di media online."
            )
        if fakta.get("F04") is False:
            rekomendasi.append(
                "Sertakan informasi produk yang lengkap dalam setiap "
                "postingan untuk meningkatkan daya tarik bagi calon pembeli."
            )

    elif kode_diagnosis == "D04":
        # Fakta relevan: F11, F12, F13, F04
        if fakta.get("F11") is False:
            rekomendasi.append(
                "Evaluasi dan hitung biaya produksi secara menyeluruh "
                "sebelum menetapkan harga jual."
            )
            rekomendasi.append(
                "Pertimbangkan nilai tambah produk handmade berbahan kulit "
                "dalam penetapan harga."
            )
        if fakta.get("F12") is False:
            rekomendasi.append(
                "Bandingkan harga produk dengan produk sejenis yang "
                "ditawarkan kompetitor untuk menilai daya saing harga."
            )
        # F13: rekomendasi bergantung status jawaban
        if fakta.get("F13") is False:
            rekomendasi.append(
                "Perhatikan respons calon pembeli terhadap harga dan "
                "pertimbangkan penyesuaian harga sesuai daya beli pasar."
            )
        elif fakta.get("F13") is None:
            # Belum diketahui: sarankan pengumpulan informasi
            rekomendasi.append(
                "Kumpulkan informasi mengenai respons calon pembeli "
                "terhadap harga agar dapat menilai kesesuaian harga "
                "dengan daya beli pasar."
            )
        if fakta.get("F04") is False:
            rekomendasi.append(
                "Sertakan informasi harga secara jelas dalam promosi "
                "agar calon pembeli dapat menilai kesesuaiannya."
            )

    elif kode_diagnosis == "D05":
        # Fakta relevan: F14, F15, F16, F03
        if fakta.get("F14") is False:
            rekomendasi.append(
                "Tentukan karakteristik target pasar secara spesifik "
                "(usia, pekerjaan, gaya hidup, minat, atau kebutuhan)."
            )
        if fakta.get("F15") is False:
            rekomendasi.append(
                "Sesuaikan platform dan konten promosi dengan "
                "karakteristik kelompok target pasar yang dituju."
            )
        if fakta.get("F16") is False:
            rekomendasi.append(
                "Sesuaikan produk dompet dan tas handmade dengan "
                "kebutuhan dan preferensi calon pembeli."
            )
        if fakta.get("F03") is False:
            rekomendasi.append(
                "Evaluasi apakah konten promosi sudah menarik minat "
                "kelompok calon pembeli yang tepat."
            )

    elif kode_diagnosis == "D06":
        # Fakta relevan: F17, F18, F19, F20
        # F17: pembelian ulang
        if fakta.get("F17") is False:
            rekomendasi.append(
                "Evaluasi pengalaman pelanggan dan identifikasi faktor "
                "yang menghambat pembelian ulang."
            )
        else:  # F17 = Ya
            rekomendasi.append(
                "Pertahankan pola hubungan dengan pelanggan yang sudah "
                "melakukan pembelian ulang."
            )

        # F18: umpan balik
        if fakta.get("F18") is False:
            rekomendasi.append(
                "Mulai meminta ulasan atau masukan pelanggan setelah "
                "transaksi untuk memperoleh umpan balik."
            )
        else:  # F18 = Ya
            rekomendasi.append(
                "Manfaatkan umpan balik yang telah diterima untuk "
                "memperbaiki produk dan pelayanan."
            )

        # F19: respons keluhan
        if fakta.get("F19") is False:
            rekomendasi.append(
                "Siapkan mekanisme penanganan keluhan apabila pelanggan "
                "menyampaikannya. Jangan mengasumsikan bahwa keluhan "
                "sudah pernah diterima."
            )
        else:  # F19 = Ya
            rekomendasi.append(
                "Pertahankan respons terhadap keluhan dan tingkatkan "
                "kualitas penyelesaiannya."
            )

        # F20: upaya menjaga hubungan
        if fakta.get("F20") is False:
            rekomendasi.append(
                "Mulai membangun komunikasi dan hubungan dengan pelanggan "
                "setelah transaksi (informasi produk baru, apresiasi, dll.)."
            )
        else:  # F20 = Ya
            rekomendasi.append(
                "Pertahankan upaya yang telah dilakukan untuk menjaga "
                "hubungan dengan pelanggan."
            )

    return rekomendasi


# =============================================================================
# BAGIAN 4 — FUNGSI PENCATATAN JAWABAN
# Mengumpulkan jawaban pengguna dan menyimpannya sebagai fakta (Knowledge Base).
# =============================================================================

def konversi_jawaban(jawaban_teks, pilihan):
    """
    Mengonversi teks jawaban pengguna menjadi nilai logika.

    Returns:
        True  -> "Ya"
        False -> "Tidak"
        None  -> "Belum diketahui"
        "TIDAK_VALID" -> input tidak dikenal
    """
    j = jawaban_teks.strip().lower()
    if j in ("ya", "y"):
        return True
    if j in ("tidak", "t"):
        return False
    # Hanya berlaku untuk F13
    if j in ("belum diketahui", "belum", "b") and "Belum diketahui" in pilihan:
        return None
    return "TIDAK_VALID"


def kumpulkan_jawaban():
    """
    Menampilkan pertanyaan satu per satu dan mencatat jawaban pengguna.

    Returns:
        dict  kode_fakta -> True / False / None
    """
    fakta = {}
    print()
    print("=" * 65)
    print("  SESI INPUT JAWABAN")
    print("  Jawab setiap pertanyaan dengan jujur sesuai kondisi usaha Anda.")
    print("=" * 65)

    for i, pertanyaan in enumerate(PERTANYAAN, start=1):
        kode    = pertanyaan["kode"]
        teks    = pertanyaan["teks"]
        pilihan = pertanyaan["pilihan"]
        catatan = pertanyaan["catatan"]

        # Buat label pilihan sesuai jumlah opsi
        if len(pilihan) == 2:
            label_pilihan = "[Ya/Tidak]"
        else:
            label_pilihan = "[Ya/Tidak/Belum diketahui]"

        print()
        print(f"  Pertanyaan {i:02d} ({kode})")
        print(f"  {teks}")
        if catatan:
            print(f"  {catatan}")
        print(f"  Jawaban {label_pilihan}: ", end="")

        # Validasi input — loop hingga jawaban valid
        while True:
            jawaban_teks = input().strip()
            nilai = konversi_jawaban(jawaban_teks, pilihan)
            if nilai != "TIDAK_VALID":
                fakta[kode] = nilai
                break
            # Tampilkan pesan error sesuai jumlah pilihan
            if len(pilihan) == 2:
                print("  [!] Input tidak valid. Masukkan 'Ya' atau 'Tidak': ", end="")
            else:
                print(
                    "  [!] Input tidak valid. "
                    "Masukkan 'Ya', 'Tidak', atau 'Belum diketahui': ",
                    end="",
                )

    return fakta


# =============================================================================
# BAGIAN 5 — FUNGSI EVALUASI ATURAN
# Memeriksa apakah seluruh kondisi suatu aturan terpenuhi oleh fakta yang ada.
# =============================================================================

def evaluasi_aturan(aturan, fakta):
    """
    Memeriksa apakah semua kondisi sebuah aturan terpenuhi.

    Aturan hanya aktif jika SETIAP kondisi cocok dengan nilai fakta.
    Jika fakta bernilai None (F13 = Belum diketahui) dan aturan
    membutuhkan True atau False, kondisi TIDAK terpenuhi.

    Args:
        aturan : dict aturan dari BASIS_PENGETAHUAN
        fakta  : dict kode_fakta -> nilai (True/False/None)

    Returns:
        True jika semua kondisi terpenuhi, False jika tidak.
    """
    for kode_fakta, nilai_diharapkan in aturan["kondisi"]:
        nilai_aktual = fakta.get(kode_fakta)

        # Jika fakta bernilai None (Belum diketahui) dan aturan
        # membutuhkan True atau False -> kondisi gagal
        if nilai_aktual is None:
            return False

        # Jika nilai aktual tidak sesuai ekspektasi aturan -> kondisi gagal
        if nilai_aktual != nilai_diharapkan:
            return False

    return True


# =============================================================================
# BAGIAN 6 — FUNGSI FORWARD CHAINING
# Menelusuri dari fakta -> aturan -> diagnosis.
# =============================================================================

def forward_chaining(fakta):
    """
    Menjalankan inferensi Forward Chaining.

    Alur:
      1. Ambil seluruh fakta sebagai basis awal.
      2. Periksa setiap aturan R01-R30 secara sistematis.
      3. Jika semua kondisi aturan terpenuhi, aktifkan aturan.
      4. Kelompokkan aturan aktif berdasarkan diagnosis.
      5. Hitung skor setiap diagnosis.

    Returns:
        dict berisi:
          "aturan_aktif"  : list kode aturan yang aktif
          "diagnosis"     : dict kode_diagnosis -> {"label", "skor", "aturan"}
    """
    aturan_aktif    = []      # Kode aturan yang kondisinya terpenuhi
    diagnosis_aktif = {}      # Diagnosis yang terbukti beserta aturan pendukungnya

    # Iterasi seluruh aturan secara sistematis (bukan hardcoding)
    for aturan in BASIS_PENGETAHUAN:
        if evaluasi_aturan(aturan, fakta):
            kode_aturan = aturan["kode"]
            kode_diag   = aturan["diagnosis"]

            aturan_aktif.append(kode_aturan)

            # Inisialisasi entry diagnosis jika belum ada
            if kode_diag not in diagnosis_aktif:
                diagnosis_aktif[kode_diag] = {
                    "label"  : DIAGNOSIS_INFO[kode_diag]["label"],
                    "skor"   : 0,
                    "aturan" : [],
                }

            # Catat aturan dan akumulasi skor
            diagnosis_aktif[kode_diag]["aturan"].append(kode_aturan)
            diagnosis_aktif[kode_diag]["skor"] += 1

    return {
        "aturan_aktif" : aturan_aktif,
        "diagnosis"    : diagnosis_aktif,
    }


# =============================================================================
# BAGIAN 7 — FUNGSI BACKWARD CHAINING
# Menelusuri dari diagnosis target -> aturan pendukung -> fakta.
# =============================================================================

def backward_chaining_satu(kode_diagnosis, fakta):
    """
    Membuktikan satu diagnosis target menggunakan Backward Chaining.

    Alur:
      1. Tentukan diagnosis target (misal D01).
      2. Cari semua aturan yang menghasilkan diagnosis tersebut.
      3. Periksa setiap fakta kondisi aturan.
      4. Jika semua kondisi aturan terpenuhi -> aturan terbukti.
      5. Diagnosis terbukti jika minimal satu aturan berhasil membuktikannya.

    Args:
        kode_diagnosis : kode diagnosis target (misal "D01")
        fakta          : dict kode_fakta -> nilai

    Returns:
        dict berisi:
          "terbukti"      : bool
          "label"         : label diagnosis
          "skor"          : jumlah aturan yang berhasil membuktikan
          "aturan"        : list kode aturan yang terbukti
          "detail_aturan" : list detail penelusuran per aturan
    """
    # Kumpulkan semua aturan yang relevan untuk diagnosis ini
    aturan_relevan = [
        a for a in BASIS_PENGETAHUAN if a["diagnosis"] == kode_diagnosis
    ]

    aturan_terbukti = []
    detail_aturan   = []

    for aturan in aturan_relevan:
        kode_aturan = aturan["kode"]
        kondisi     = aturan["kondisi"]

        # Periksa setiap fakta kondisi aturan — penelusuran mundur
        detail_kondisi  = []
        semua_terpenuhi = True

        for kode_fakta, nilai_diharapkan in kondisi:
            nilai_aktual = fakta.get(kode_fakta)

            # Logika evaluasi sama dengan evaluasi_aturan()
            if nilai_aktual is None:
                terpenuhi = False
            else:
                terpenuhi = (nilai_aktual == nilai_diharapkan)

            if not terpenuhi:
                semua_terpenuhi = False

            detail_kondisi.append({
                "fakta"            : kode_fakta,
                "nilai_diharapkan" : nilai_diharapkan,
                "nilai_aktual"     : nilai_aktual,
                "terpenuhi"        : terpenuhi,
            })

        detail_aturan.append({
            "kode"           : kode_aturan,
            "kondisi_detail" : detail_kondisi,
            "terbukti"       : semua_terpenuhi,
        })

        if semua_terpenuhi:
            aturan_terbukti.append(kode_aturan)

    terbukti = len(aturan_terbukti) > 0

    return {
        "terbukti"      : terbukti,
        "label"         : DIAGNOSIS_INFO[kode_diagnosis]["label"],
        "skor"          : len(aturan_terbukti),
        "aturan"        : aturan_terbukti,
        "detail_aturan" : detail_aturan,
    }


def backward_chaining(fakta, target="semua"):
    """
    Menjalankan Backward Chaining untuk satu atau semua diagnosis.

    Args:
        fakta  : dict kode_fakta -> nilai
        target : kode diagnosis tunggal (misal "D01") atau "semua"

    Returns:
        dict berisi:
          "aturan_aktif" : list kode aturan yang terbukti
          "diagnosis"    : dict kode_diagnosis -> {"label", "skor", "aturan"}
    """
    if target == "semua":
        target_list = URUTAN_DIAGNOSIS
    else:
        target_list = [target]

    aturan_aktif    = []
    diagnosis_hasil = {}

    for kode_diag in target_list:
        hasil = backward_chaining_satu(kode_diag, fakta)
        if hasil["terbukti"]:
            diagnosis_hasil[kode_diag] = {
                "label"  : hasil["label"],
                "skor"   : hasil["skor"],
                "aturan" : hasil["aturan"],
            }
            aturan_aktif.extend(hasil["aturan"])

    # Hapus duplikat pada aturan_aktif, pertahankan urutan
    aturan_unik = []
    for a in aturan_aktif:
        if a not in aturan_unik:
            aturan_unik.append(a)

    return {
        "aturan_aktif" : aturan_unik,
        "diagnosis"    : diagnosis_hasil,
    }


# =============================================================================
# BAGIAN 8 — FUNGSI PEMERINGKATAN
# Mengurutkan diagnosis berdasarkan skor tertinggi dengan peringkat yang sama
# jika skor sama (tidak ada pemecah seri acak).
# =============================================================================

def hitung_peringkat(diagnosis_dict):
    """
    Mengurutkan dan memberi peringkat diagnosis berdasarkan skor.

    Aturan peringkat:
      - Skor lebih tinggi -> peringkat lebih kecil (lebih perlu diperhatikan).
      - Skor sama -> peringkat sama (dense ranking).

    Args:
        diagnosis_dict : dict kode_diagnosis -> {"label", "skor", "aturan"}

    Returns:
        list of dict, diurutkan skor tertinggi -> terendah:
          {"kode", "label", "skor", "aturan", "peringkat"}
    """
    if not diagnosis_dict:
        return []

    # Buat list item untuk diurutkan
    items = []
    for kode, data in diagnosis_dict.items():
        items.append({
            "kode"   : kode,
            "label"  : data["label"],
            "skor"   : data["skor"],
            "aturan" : data["aturan"],
        })

    # Urutkan berdasarkan skor tertinggi; jika skor sama, urutkan kode diagnosis
    items.sort(key=lambda x: (-x["skor"], x["kode"]))

    # Hitung peringkat dense (skor sama = peringkat sama)
    skor_unik_desc = sorted({item["skor"] for item in items}, reverse=True)
    peringkat_map  = {skor: i + 1 for i, skor in enumerate(skor_unik_desc)}

    for item in items:
        item["peringkat"] = peringkat_map[item["skor"]]

    return items


# =============================================================================
# BAGIAN 9 — FUNGSI TAMPILAN HASIL
# Menampilkan ringkasan, diagnosis, skor, peringkat, dan rekomendasi.
# =============================================================================

def tampilkan_ringkasan_jawaban(fakta):
    """Menampilkan ringkasan semua jawaban pengguna sebelum proses diagnosis."""
    print()
    print("=" * 65)
    print("  RINGKASAN JAWABAN")
    print("=" * 65)

    for pertanyaan in PERTANYAAN:
        kode  = pertanyaan["kode"]
        nilai = fakta.get(kode)

        if nilai is True:
            teks_nilai = "Ya"
        elif nilai is False:
            teks_nilai = "Tidak"
        else:
            teks_nilai = "Belum diketahui"

        # Potong teks pertanyaan agar tampilan ringkas
        teks_pendek = pertanyaan["teks"][:55] + "..." \
            if len(pertanyaan["teks"]) > 55 else pertanyaan["teks"]

        print(f"  {kode}: {teks_nilai:<18}  {teks_pendek}")


def tampilkan_aturan_aktif(aturan_aktif):
    """Menampilkan daftar aturan yang aktif."""
    print()
    print("  Aturan yang Aktif:")
    if not aturan_aktif:
        print("    (Tidak ada aturan yang aktif)")
    else:
        # Tampilkan dalam baris per 10 aturan
        baris = [aturan_aktif[i:i+10] for i in range(0, len(aturan_aktif), 10)]
        for baris_aturan in baris:
            print("    " + "  ".join(baris_aturan))


def tampilkan_hasil_diagnosis(label_metode, hasil, fakta):
    """
    Menampilkan hasil diagnosis lengkap termasuk aturan aktif,
    peringkat, skor, dan rekomendasi.

    Args:
        label_metode : "Forward Chaining" atau "Backward Chaining"
        hasil        : dict kembalian dari forward_chaining() / backward_chaining()
        fakta        : dict fakta (tidak diubah)
    """
    print()
    print("=" * 65)
    print(f"  HASIL {label_metode.upper()}")
    print("=" * 65)

    # Tampilkan aturan aktif
    tampilkan_aturan_aktif(hasil["aturan_aktif"])

    # Hitung dan urutkan peringkat
    peringkat_list = hitung_peringkat(hasil["diagnosis"])

    print()
    if not peringkat_list:
        print(
            "  Sistem belum menemukan diagnosis berdasarkan aturan yang tersedia.\n"
            "  Tidak ada permasalahan yang teridentifikasi dari kombinasi jawaban ini."
        )
        return

    print(f"  Ditemukan {len(peringkat_list)} diagnosis:")
    print()

    for item in peringkat_list:
        kode      = item["kode"]
        label     = item["label"]
        skor      = item["skor"]
        aturan    = item["aturan"]
        peringkat = item["peringkat"]

        print(f"  {'-' * 60}")
        print(f"  Peringkat #{peringkat} | {kode} -- {label}")
        print(f"  Skor: {skor}/5 aturan terpenuhi")
        print(f"  Aturan aktif: {', '.join(aturan)}")

        # Rekomendasi kondisional berdasarkan jawaban fakta
        daftar_rec = buat_rekomendasi_kondisional(kode, fakta)
        print(f"  Rekomendasi:")
        if daftar_rec:
            for rec in daftar_rec:
                print(f"    * {rec}")
        else:
            print("    (Tidak ada rekomendasi tambahan yang relevan "
                  "berdasarkan jawaban yang diberikan.)")

    print(f"  {'-' * 60}")


def tampilkan_konsistensi(hasil_uji):
    """Menampilkan laporan konsistensi antara FC dan BC."""
    print()
    print("=" * 65)
    print("  VALIDASI KONSISTENSI FC vs BC")
    print("=" * 65)

    if hasil_uji["konsisten"]:
        print("  [OK] Forward Chaining dan Backward Chaining menghasilkan")
        print("       diagnosis dan aturan aktif yang KONSISTEN.")
    else:
        print("  [GAGAL] KETIDAKKONSISTENAN ditemukan antara FC dan BC:")
        for perbedaan in hasil_uji["perbedaan"]:
            print(f"    - {perbedaan}")


def tampilkan_detail_backward(fakta):
    """
    Menampilkan detail penelusuran Backward Chaining per aturan dan fakta,
    agar alur mundur dapat diamati dengan jelas.
    """
    print()
    print("=" * 65)
    print("  DETAIL PENELUSURAN BACKWARD CHAINING")
    print("=" * 65)

    for kode_diag in URUTAN_DIAGNOSIS:
        hasil = backward_chaining_satu(kode_diag, fakta)
        label  = hasil["label"]
        status = "TERBUKTI" if hasil["terbukti"] else "TIDAK TERBUKTI"

        print()
        print(f"  Tujuan: {kode_diag} -- {label} [{status}]")

        for detail in hasil["detail_aturan"]:
            kode_aturan = detail["kode"]
            terbukti    = "[v]" if detail["terbukti"] else "[x]"
            print(f"    {terbukti} {kode_aturan}:", end="")

            kondisi_parts = []
            for k in detail["kondisi_detail"]:
                nilai_aktual = k["nilai_aktual"]
                if nilai_aktual is True:
                    str_aktual = "Ya"
                elif nilai_aktual is False:
                    str_aktual = "Tidak"
                else:
                    str_aktual = "Belum diketahui"

                nilai_exp = "Ya" if k["nilai_diharapkan"] else "Tidak"
                ok = "OK" if k["terpenuhi"] else "!!"
                kondisi_parts.append(
                    f"{k['fakta']}={str_aktual}(exp:{nilai_exp})[{ok}]"
                )

            print(" | " + ", ".join(kondisi_parts))


# =============================================================================
# BAGIAN 10 — FUNGSI PENGUJIAN KONSISTENSI
# Memastikan Forward Chaining dan Backward Chaining menghasilkan hasil yang sama.
# =============================================================================

def uji_konsistensi(hasil_fc, hasil_bc):
    """
    Membandingkan hasil Forward Chaining dan Backward Chaining.

    Pemeriksaan:
      1. Apakah kode diagnosis sama?
      2. Apakah aturan aktif sama?
      3. Apakah skor diagnosis sama?

    Returns:
        dict berisi:
          "konsisten" : bool
          "perbedaan" : list string deskripsi perbedaan (kosong jika konsisten)
    """
    perbedaan = []

    diag_fc = set(hasil_fc["diagnosis"].keys())
    diag_bc = set(hasil_bc["diagnosis"].keys())

    # Periksa perbedaan kode diagnosis
    hanya_di_fc = diag_fc - diag_bc
    hanya_di_bc = diag_bc - diag_fc

    if hanya_di_fc:
        perbedaan.append(
            f"Diagnosis hanya ditemukan FC (tidak di BC): {sorted(hanya_di_fc)}"
        )
    if hanya_di_bc:
        perbedaan.append(
            f"Diagnosis hanya ditemukan BC (tidak di FC): {sorted(hanya_di_bc)}"
        )

    # Periksa perbedaan skor dan aturan untuk diagnosis yang ada di keduanya
    for kode in diag_fc & diag_bc:
        skor_fc = hasil_fc["diagnosis"][kode]["skor"]
        skor_bc = hasil_bc["diagnosis"][kode]["skor"]
        if skor_fc != skor_bc:
            perbedaan.append(
                f"Skor {kode} berbeda: FC={skor_fc}, BC={skor_bc}"
            )

        aturan_fc = set(hasil_fc["diagnosis"][kode]["aturan"])
        aturan_bc = set(hasil_bc["diagnosis"][kode]["aturan"])
        if aturan_fc != aturan_bc:
            perbedaan.append(
                f"Aturan aktif {kode} berbeda: "
                f"FC={sorted(aturan_fc)}, BC={sorted(aturan_bc)}"
            )

    return {
        "konsisten" : len(perbedaan) == 0,
        "perbedaan" : perbedaan,
    }


# =============================================================================
# FUNGSI UTILITAS ANTARMUKA
# =============================================================================

def tampilkan_header():
    """Menampilkan judul dan identitas sistem."""
    print()
    print("+" + "=" * 63 + "+")
    print("|" + " " * 63 + "|")
    print("|   SIPAKAR-HANDMADE" + " " * 44 + "|")
    print("|   Sistem Pakar Diagnosis Permasalahan Pemasaran" + " " * 15 + "|")
    print("|   UMK Dompet dan Tas Handmade Berbahan Kulit" + " " * 17 + "|")
    print("|" + " " * 63 + "|")
    print("+" + "-" * 63 + "+")
    print("|   Mata Kuliah : Kecerdasan Artifisial" + " " * 25 + "|")
    print("|   Metode      : Forward Chaining & Backward Chaining" + " " * 9 + "|")
    print("|" + " " * 63 + "|")
    print("+" + "=" * 63 + "+")


def tampilkan_petunjuk():
    """Menampilkan penjelasan singkat dan petunjuk penggunaan."""
    print()
    print("  TENTANG SISTEM")
    print("  " + "-" * 60)
    print("  SIPAKAR-HANDMADE membantu pemilik UMK dompet dan tas")
    print("  handmade berbahan kulit mengidentifikasi permasalahan")
    print("  pemasaran produk melalui media online.")
    print()
    print("  PETUNJUK PENGGUNAAN")
    print("  " + "-" * 60)
    print("  1. Jawab 20 pertanyaan sesuai kondisi usaha Anda.")
    print("  2. Gunakan 'Ya' atau 'Tidak' untuk setiap pertanyaan.")
    print("  3. Pertanyaan ke-13 memiliki tiga pilihan jawaban:")
    print("     Ya / Tidak / Belum diketahui.")
    print("  4. Sistem akan mendiagnosis permasalahan pemasaran Anda.")
    print("  5. Anda dapat memilih metode inferensi yang digunakan.")
    print()


def pilih_metode():
    """Meminta pengguna memilih metode inferensi."""
    print()
    print("=" * 65)
    print("  PILIH METODE INFERENSI")
    print("=" * 65)
    print("  [1] Forward Chaining saja")
    print("  [2] Backward Chaining saja")
    print("  [3] Keduanya (Forward + Backward, dengan validasi konsistensi)")
    print()

    while True:
        pilihan = input("  Pilihan [1/2/3]: ").strip()
        if pilihan in ("1", "2", "3"):
            return pilihan
        print("  [!] Pilihan tidak valid. Masukkan 1, 2, atau 3.")


def tanya_tampil_detail_bc():
    """Menanyakan apakah pengguna ingin melihat detail penelusuran BC."""
    print()
    while True:
        jawab = input(
            "  Tampilkan detail penelusuran Backward Chaining? [Ya/Tidak]: "
        ).strip().lower()
        if jawab in ("ya", "y"):
            return True
        if jawab in ("tidak", "t"):
            return False
        print("  [!] Masukkan 'Ya' atau 'Tidak'.")


def tanya_ulang():
    """Menanyakan apakah pengguna ingin melakukan pemeriksaan baru."""
    print()
    while True:
        jawab = input(
            "  Apakah Anda ingin melakukan pemeriksaan baru? [Ya/Tidak]: "
        ).strip().lower()
        if jawab in ("ya", "y"):
            return True
        if jawab in ("tidak", "t"):
            return False
        print("  [!] Masukkan 'Ya' atau 'Tidak'.")


# =============================================================================
# FUNGSI UTAMA — TITIK MASUK PROGRAM
# =============================================================================

def main():
    """Fungsi utama yang menjalankan seluruh alur SIPAKAR-HANDMADE."""
    tampilkan_header()
    tampilkan_petunjuk()

    lanjut = True
    while lanjut:
        # --- Kumpulkan jawaban pengguna ---
        fakta = kumpulkan_jawaban()

        # --- Tampilkan ringkasan jawaban ---
        tampilkan_ringkasan_jawaban(fakta)

        # --- Pilih metode inferensi ---
        metode = pilih_metode()

        hasil_fc = None
        hasil_bc = None

        # -- Forward Chaining --------------------------------------------------
        if metode in ("1", "3"):
            hasil_fc = forward_chaining(fakta)
            tampilkan_hasil_diagnosis("Forward Chaining", hasil_fc, fakta)

        # -- Backward Chaining -------------------------------------------------
        if metode in ("2", "3"):
            hasil_bc = backward_chaining(fakta, target="semua")
            tampilkan_hasil_diagnosis("Backward Chaining", hasil_bc, fakta)

            # Tawarkan tampilan detail penelusuran BC
            if tanya_tampil_detail_bc():
                tampilkan_detail_backward(fakta)

        # -- Validasi Konsistensi (hanya jika kedua metode dipilih) -----------
        if metode == "3" and hasil_fc is not None and hasil_bc is not None:
            hasil_uji = uji_konsistensi(hasil_fc, hasil_bc)
            tampilkan_konsistensi(hasil_uji)

        # --- Tanya apakah ingin ulangi ---
        lanjut = tanya_ulang()

    print()
    print("  Terima kasih telah menggunakan SIPAKAR-HANDMADE.")
    print("  Semoga membantu pengembangan usaha Anda!")
    print()


# =============================================================================
# ENTRY POINT
# =============================================================================

if __name__ == "__main__":
    main()
