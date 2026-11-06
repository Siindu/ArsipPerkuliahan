"""
SIPAKAR-HANDMADE — Definisi Variabel, Indikator, dan Deskripsi Penilaian
=========================================================================
Modul ini mendefinisikan seluruh variabel input, indikator, dan label skala Likert
yang digunakan dalam sistem. Setiap indikator memiliki deskripsi kontekstual yang
spesifik, bukan sekadar label generik.

Skala Likert (tingkat permasalahan, bukan kualitas):
  0  = Sangat Baik    → masalah sangat kecil
  25 = Baik           → masalah kecil
  50 = Cukup          → masalah sedang
  75 = Kurang         → masalah besar
  100= Sangat Kurang  → masalah sangat besar
"""

# ---------------------------------------------------------------------------
# Skala Likert — skor menggambarkan tingkat permasalahan
# ---------------------------------------------------------------------------
LIKERT_SCALE = [
    (0,   "Sangat Baik   (0)"),
    (25,  "Baik          (25)"),
    (50,  "Cukup         (50)"),
    (75,  "Kurang        (75)"),
    (100, "Sangat Kurang (100)"),
]

# Nilai sentinel yang menandai indikator "belum diketahui"
UNKNOWN = None

# ---------------------------------------------------------------------------
# Definisi lengkap semua variabel dan indikator
# ---------------------------------------------------------------------------
# Struktur setiap indikator:
#   {
#       "id"   : str,         # kode unik, misal "X1_1"
#       "text" : str,         # pertanyaan / pernyataan indikator
#       "opts" : list[str],   # label opsi dari Sangat Baik → Sangat Kurang
#   }
#
# "opts" berisi deskripsi *kontekstual* untuk setiap level skor (0,25,50,75,100).

VARIABLES = [
    {
        "id"   : "X1",
        "name" : "Promosi",
        "desc" : "Tingkat permasalahan pada kegiatan promosi produk.",
        "indicators": [
            {
                "id"  : "X1_1",
                "text": "Konsistensi kegiatan promosi (frekuensi dan keteraturan unggahan/konten promosi).",
                "opts": [
                    "Promosi dilakukan sangat rutin dan konsisten setiap hari dengan jadwal yang terstruktur.",
                    "Promosi cukup rutin namun kadang ada jeda yang tidak direncanakan.",
                    "Promosi dilakukan tidak menentu, beberapa kali seminggu tanpa pola tetap.",
                    "Promosi jarang dilakukan, hanya sesekali tanpa konsistensi.",
                    "Promosi hampir tidak pernah dilakukan atau sangat sporadis.",
                ],
            },
            {
                "id"  : "X1_2",
                "text": "Penggunaan platform media sosial untuk promosi (jumlah dan variasi platform yang digunakan).",
                "opts": [
                    "Menggunakan banyak platform secara aktif (Instagram, TikTok, Shopee, dll.) dengan konten yang disesuaikan.",
                    "Menggunakan beberapa platform aktif dengan konten yang sebagian besar relevan.",
                    "Hanya menggunakan satu atau dua platform dengan aktivitas yang tidak maksimal.",
                    "Platform yang digunakan jarang diperbarui atau tidak dioptimalkan untuk promosi.",
                    "Tidak menggunakan platform media sosial sama sekali untuk promosi.",
                ],
            },
            {
                "id"  : "X1_3",
                "text": "Respons calon konsumen terhadap promosi (likes, komentar, pertanyaan, atau pesan masuk).",
                "opts": [
                    "Respons sangat tinggi: banyak calon konsumen berinteraksi aktif di setiap konten promosi.",
                    "Respons cukup baik: ada interaksi dari calon konsumen meski tidak selalu tinggi.",
                    "Respons rendah: interaksi calon konsumen jarang, perlu waktu lama untuk mendapat respons.",
                    "Respons sangat jarang: hampir tidak ada calon konsumen yang merespons promosi.",
                    "Tidak ada respons sama sekali dari calon konsumen terhadap promosi yang dilakukan.",
                ],
            },
            {
                "id"  : "X1_4",
                "text": "Kelengkapan informasi produk dalam konten promosi (harga, ukuran, bahan, cara pemesanan).",
                "opts": [
                    "Semua informasi produk tersedia lengkap dan jelas dalam setiap konten promosi.",
                    "Sebagian besar informasi produk tersedia, hanya ada sedikit detail yang kurang.",
                    "Informasi produk hanya mencakup sebagian aspek, banyak detail yang tidak dicantumkan.",
                    "Informasi produk sangat minim, calon konsumen harus bertanya untuk mengetahui detail dasar.",
                    "Konten promosi tidak memuat informasi produk yang bermakna.",
                ],
            },
            {
                "id"  : "X1_5",
                "text": "Pemanfaatan fitur digital untuk mendukung promosi (story, reels, hashtag, iklan berbayar, dll.).",
                "opts": [
                    "Aktif memanfaatkan berbagai fitur digital secara optimal untuk memperluas jangkauan.",
                    "Menggunakan beberapa fitur digital dengan cukup baik namun belum maksimal.",
                    "Hanya menggunakan fitur dasar; fitur-fitur peningkat jangkauan belum dimanfaatkan.",
                    "Jarang memanfaatkan fitur digital; promosi hanya berupa unggahan foto biasa tanpa optimasi.",
                    "Tidak memanfaatkan fitur digital apapun untuk mendukung promosi.",
                ],
            },
        ],
    },
    {
        "id"   : "X2",
        "name" : "Jangkauan Pemasaran",
        "desc" : "Tingkat permasalahan pada luas jangkauan dan efektivitas pemasaran.",
        "indicators": [
            {
                "id"  : "X2_1",
                "text": "Luas wilayah pemasaran yang berhasil dijangkau (lokal, regional, nasional, atau internasional).",
                "opts": [
                    "Pemasaran menjangkau pasar yang sangat luas (nasional atau internasional) secara aktif.",
                    "Pemasaran menjangkau beberapa kota atau provinsi di luar wilayah setempat.",
                    "Pemasaran hanya menjangkau lingkungan kota atau kabupaten tempat usaha berada.",
                    "Pemasaran hanya menjangkau lingkungan sekitar (kecamatan atau kelurahan).",
                    "Pemasaran hanya untuk pelanggan yang berada sangat dekat atau tidak memiliki jangkauan yang berarti.",
                ],
            },
            {
                "id"  : "X2_2",
                "text": "Kemampuan menjangkau calon konsumen baru di luar pelanggan atau lingkungan yang sudah dikenal.",
                "opts": [
                    "Sangat berhasil mendapatkan calon konsumen baru dari luar jaringan yang sudah ada secara rutin.",
                    "Cukup berhasil mendapatkan calon konsumen baru meski tidak selalu konsisten.",
                    "Sesekali mendapatkan calon konsumen baru, namun sebagian besar dari jaringan yang sudah dikenal.",
                    "Sangat jarang mendapatkan calon konsumen baru; hampir semua pembeli adalah pelanggan lama.",
                    "Tidak pernah berhasil menjangkau calon konsumen di luar jaringan yang sudah ada.",
                ],
            },
            {
                "id"  : "X2_3",
                "text": "Efektivitas media digital dalam menjangkau calon konsumen dari berbagai wilayah.",
                "opts": [
                    "Media digital sangat efektif: secara rutin mendapat pembeli atau pertanyaan dari berbagai daerah.",
                    "Media digital cukup efektif: ada calon konsumen dari luar daerah meski tidak sering.",
                    "Media digital kurang efektif: sebagian besar interaksi masih dari wilayah sekitar.",
                    "Media digital tidak efektif: hampir tidak ada calon konsumen dari luar yang merespons.",
                    "Media digital tidak digunakan atau tidak memberikan dampak jangkauan apapun.",
                ],
            },
        ],
    },
    {
        "id"   : "X3",
        "name" : "Daya Tarik Produk",
        "desc" : "Tingkat permasalahan pada daya tarik visual dan presentasi produk.",
        "indicators": [
            {
                "id"  : "X3_1",
                "text": "Kualitas foto produk (pencahayaan, sudut pengambilan, resolusi, latar belakang).",
                "opts": [
                    "Foto produk sangat profesional dengan pencahayaan, komposisi, dan resolusi yang sangat baik.",
                    "Foto produk cukup baik namun ada beberapa aspek visual yang masih bisa ditingkatkan.",
                    "Foto produk terlihat biasa saja; pencahayaan atau komposisi kurang mendukung tampilan produk.",
                    "Foto produk berkualitas rendah; terlihat buram, gelap, atau tidak menarik secara visual.",
                    "Foto produk sangat buruk atau tidak ada foto produk yang layak digunakan.",
                ],
            },
            {
                "id"  : "X3_2",
                "text": "Keunikan desain produk (motif, jahitan, model, warna, atau ciri khas yang membedakan dari kompetitor).",
                "opts": [
                    "Desain produk sangat unik dan khas, mudah dikenali dan menonjol dibanding produk serupa.",
                    "Desain produk memiliki ciri khas yang cukup terlihat meski masih ada kesamaan dengan produk lain.",
                    "Desain produk cukup umum; tidak ada keunikan yang signifikan dibanding produk kompetitor.",
                    "Desain produk sangat mirip dengan produk lain di pasaran; tidak memiliki pembeda yang jelas.",
                    "Desain produk tidak memiliki keunikan apapun; terlihat generik dan tidak berkesan.",
                ],
            },
            {
                "id"  : "X3_3",
                "text": "Kejelasan tekstur kulit dan detail jahitan dalam media promosi (foto/video menampilkan kualitas bahan secara jelas).",
                "opts": [
                    "Tekstur kulit dan detail jahitan terlihat sangat jelas dan menonjolkan kualitas produk secara meyakinkan.",
                    "Tekstur dan detail jahitan cukup terlihat meskipun belum sempurna dalam menampilkan kualitas bahan.",
                    "Tekstur kulit dan jahitan kurang terlihat jelas; konsumen sulit menilai kualitas dari konten yang ada.",
                    "Tekstur dan jahitan hampir tidak terlihat; konten tidak menampilkan detail kualitas produk.",
                    "Tidak ada konten yang menampilkan tekstur atau detail jahitan produk.",
                ],
            },
            {
                "id"  : "X3_4",
                "text": "Kemampuan menampilkan proses pembuatan produk handmade (behind-the-scenes, video proses, storytelling keahlian).",
                "opts": [
                    "Proses pembuatan ditampilkan secara rutin dan menarik, membangun kepercayaan dan nilai tambah produk.",
                    "Proses pembuatan sesekali ditampilkan dengan cukup baik namun tidak konsisten.",
                    "Proses pembuatan jarang ditampilkan; konten lebih fokus pada produk jadi saja.",
                    "Hampir tidak pernah menampilkan proses pembuatan; konsumen tidak mendapat gambaran keahlian pengrajin.",
                    "Tidak pernah menampilkan proses pembuatan produk sama sekali.",
                ],
            },
        ],
    },
    {
        "id"   : "X4",
        "name" : "Penetapan Harga",
        "desc" : "Tingkat permasalahan pada strategi dan penetapan harga produk.",
        "indicators": [
            {
                "id"  : "X4_1",
                "text": "Pertimbangan biaya produksi dalam menentukan harga (harga ditetapkan berdasarkan kalkulasi biaya yang tepat).",
                "opts": [
                    "Harga ditetapkan berdasarkan kalkulasi biaya produksi yang sangat rinci dan akurat.",
                    "Harga cukup mempertimbangkan biaya produksi meski ada komponen biaya yang belum dihitung.",
                    "Harga ditetapkan secara perkiraan kasar tanpa kalkulasi biaya produksi yang mendetail.",
                    "Harga ditetapkan tanpa mempertimbangkan biaya produksi secara sistematis.",
                    "Harga ditetapkan secara acak atau hanya mengikuti harga tetangga tanpa dasar kalkulasi apapun.",
                ],
            },
            {
                "id"  : "X4_2",
                "text": "Kesesuaian harga dengan nilai dan kualitas produk (apakah harga mencerminkan kualitas handmade yang ditawarkan).",
                "opts": [
                    "Harga sangat sesuai dengan nilai dan kualitas produk; konsumen merasakan produk bernilai sebanding.",
                    "Harga cukup sesuai dengan kualitas meski ada konsumen yang merasa kurang proporsional.",
                    "Harga dan kualitas kurang seimbang; konsumen sering mempertanyakan harga yang ditawarkan.",
                    "Harga jauh dari ekspektasi konsumen terhadap kualitas yang mereka terima.",
                    "Harga sama sekali tidak mencerminkan nilai produk; konsumen merasa tidak mendapat value yang wajar.",
                ],
            },
            {
                "id"  : "X4_3",
                "text": "Respons calon konsumen terhadap harga yang ditawarkan (tawar-menawar berlebihan, komplain harga, atau penerimaan baik).",
                "opts": [
                    "Calon konsumen menerima harga dengan sangat baik; jarang ada komplain atau tawar-menawar berlebihan.",
                    "Sebagian besar calon konsumen menerima harga; ada sedikit tawar-menawar namun masih wajar.",
                    "Cukup sering terjadi tawar-menawar atau pertanyaan mengenai harga dari calon konsumen.",
                    "Harga sering dikeluhkan atau banyak calon konsumen mengurungkan niat beli karena harga.",
                    "Harga menjadi penghalang utama; hampir semua calon konsumen keberatan dengan harga yang ditetapkan.",
                ],
            },
        ],
    },
    {
        "id"   : "X5",
        "name" : "Ketepatan Target Pasar",
        "desc" : "Tingkat permasalahan pada ketepatan sasaran dan segmentasi pasar.",
        "indicators": [
            {
                "id"  : "X5_1",
                "text": "Kejelasan dalam menentukan kelompok konsumen sasaran (usia, gaya hidup, daya beli, lokasi, dll.).",
                "opts": [
                    "Target konsumen didefinisikan dengan sangat jelas dan spesifik berdasarkan segmentasi yang terperinci.",
                    "Target konsumen cukup jelas meski belum sepenuhnya terdefinisi secara spesifik.",
                    "Target konsumen hanya didefinisikan secara umum tanpa segmentasi yang berarti.",
                    "Target konsumen sangat kabur; promosi dilakukan tanpa mempertimbangkan segmen konsumen tertentu.",
                    "Tidak ada definisi target konsumen; produk dipasarkan tanpa arah segmentasi apapun.",
                ],
            },
            {
                "id"  : "X5_2",
                "text": "Kesesuaian platform dan konten promosi dengan karakteristik target pasar yang dituju.",
                "opts": [
                    "Platform dan konten promosi sangat sesuai dengan kebiasaan dan preferensi target pasar.",
                    "Platform dan konten cukup sesuai dengan target pasar meski ada aspek yang belum optimal.",
                    "Platform atau konten kurang sesuai; ada ketidakcocokan antara media yang digunakan dan target pasar.",
                    "Platform dan konten promosi tidak sesuai dengan target pasar yang dituju.",
                    "Tidak ada pertimbangan kesesuaian platform dan konten dengan target pasar.",
                ],
            },
            {
                "id"  : "X5_3",
                "text": "Kesesuaian produk dengan kebutuhan dan keinginan calon konsumen target (desain, fungsi, ukuran, harga).",
                "opts": [
                    "Produk sangat sesuai dengan kebutuhan target pasar; ini terbukti dari minat dan pembelian yang tinggi.",
                    "Produk cukup sesuai dengan kebutuhan target pasar meski ada beberapa aspek yang perlu disesuaikan.",
                    "Produk kurang sesuai; ada kesenjangan antara apa yang ditawarkan dengan apa yang dibutuhkan target pasar.",
                    "Produk tidak sesuai dengan kebutuhan target pasar; banyak calon konsumen target tidak tertarik.",
                    "Produk sama sekali tidak memenuhi kebutuhan target pasar yang dituju.",
                ],
            },
        ],
    },
    {
        "id"   : "X6",
        "name" : "Loyalitas Pelanggan",
        "desc" : "Tingkat permasalahan pada loyalitas dan hubungan jangka panjang dengan pelanggan.",
        "indicators": [
            {
                "id"  : "X6_1",
                "text": "Tingkat pembelian ulang oleh pelanggan (apakah pelanggan lama kembali membeli).",
                "opts": [
                    "Pembelian ulang sangat tinggi; sebagian besar pelanggan adalah pelanggan yang sudah pernah membeli.",
                    "Cukup banyak pelanggan yang melakukan pembelian ulang secara berkala.",
                    "Pembelian ulang terjadi namun jarang; hanya sebagian kecil pelanggan yang kembali membeli.",
                    "Sangat jarang terjadi pembelian ulang; hampir semua transaksi berasal dari pembeli baru.",
                    "Tidak ada pembelian ulang; setiap transaksi selalu dari pembeli baru yang belum pernah membeli.",
                ],
            },
            {
                "id"  : "X6_2",
                "text": "Penerimaan dan pemanfaatan masukan pelanggan untuk perbaikan produk atau layanan.",
                "opts": [
                    "Masukan pelanggan selalu diterima, direspons, dan dijadikan dasar perbaikan nyata secara aktif.",
                    "Masukan pelanggan diterima dan direspons; perbaikan dilakukan meski tidak selalu konsisten.",
                    "Masukan pelanggan diterima namun jarang ditindaklanjuti secara nyata.",
                    "Masukan pelanggan jarang direspons atau hanya diakui tanpa tindakan lanjutan.",
                    "Masukan pelanggan diabaikan; tidak ada mekanisme untuk menerima atau menindaklanjuti masukan.",
                ],
            },
            {
                "id"  : "X6_3",
                "text": "Kecepatan dan kualitas penanganan keluhan pelanggan (respons saat ada masalah produk atau pengiriman).",
                "opts": [
                    "Keluhan ditangani dengan sangat cepat, profesional, dan diselesaikan hingga pelanggan puas.",
                    "Keluhan ditangani dengan cukup baik meski kadang ada keterlambatan atau penyelesaian yang kurang tuntas.",
                    "Keluhan ditangani namun lambat atau penyelesaiannya tidak selalu memuaskan pelanggan.",
                    "Keluhan jarang mendapat respons yang memadai; banyak pelanggan merasa diabaikan saat bermasalah.",
                    "Keluhan tidak ditangani sama sekali; pelanggan dibiarkan tanpa solusi saat mengalami masalah.",
                ],
            },
            {
                "id"  : "X6_4",
                "text": "Upaya aktif menjaga hubungan dengan pelanggan (follow-up, ucapan, penawaran khusus, komunitas pelanggan).",
                "opts": [
                    "Hubungan dengan pelanggan dijaga sangat aktif melalui berbagai inisiatif dan komunikasi rutin.",
                    "Hubungan dengan pelanggan cukup terjaga; ada komunikasi berkala meski tidak selalu terstruktur.",
                    "Hubungan dengan pelanggan hanya terjaga saat ada transaksi; tidak ada upaya proaktif di luar itu.",
                    "Hubungan dengan pelanggan hampir tidak dijaga; interaksi hanya terjadi atas inisiatif pelanggan.",
                    "Tidak ada upaya apapun untuk menjaga hubungan dengan pelanggan setelah transaksi selesai.",
                ],
            },
        ],
    },
]

# ---------------------------------------------------------------------------
# Fungsi bantuan
# ---------------------------------------------------------------------------

def get_all_indicators():
    """Mengembalikan list datar semua indikator (dengan field 'var_id' dan 'var_name')."""
    result = []
    for var in VARIABLES:
        for ind in var["indicators"]:
            result.append({**ind, "var_id": var["id"], "var_name": var["name"]})
    return result

def get_variable_by_id(var_id: str):
    """Mengembalikan dict variabel berdasarkan ID-nya."""
    for var in VARIABLES:
        if var["id"] == var_id:
            return var
    return None

