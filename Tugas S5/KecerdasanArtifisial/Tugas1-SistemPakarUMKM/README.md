# SIPAKAR-HANDMADE
## Sistem Pakar Diagnosis Permasalahan Pemasaran UMK Dompet dan Tas Handmade

> **Mata Kuliah:** Kecerdasan Artifisial  
> **Metode Inferensi:** Forward Chaining dan Backward Chaining  
> **Bahasa Pemrograman:** Python (Standar Library)

---

## Deskripsi Sistem

**SIPAKAR-HANDMADE** adalah sistem pakar berbasis aturan (*rule-based expert system*) yang dirancang untuk membantu pemilik Usaha Mikro dan Kecil (UMK) yang memproduksi dompet dan tas *handmade* berbahan kulit dalam mengidentifikasi permasalahan pemasaran produk melalui media online.

Sistem ini mengimplementasikan dua metode inferensi:
- **Forward Chaining** — penelusuran dari fakta menuju diagnosis.
- **Backward Chaining** — penelusuran dari diagnosis target menuju fakta pendukung.

---

## Persyaratan

- Python 3.6 atau lebih baru
- Tidak memerlukan *library* eksternal (hanya menggunakan Python standar)

---

## Instalasi

1. Pastikan Python sudah terpasang:
   ```
   python --version
   ```

2. Unduh atau salin file berikut ke dalam satu direktori:
   - `sipakar_handmade.py`
   - `test_sipakar_handmade.py`

---

## Cara Menjalankan Program

```
python sipakar_handmade.py
```

Program akan menampilkan:
1. Judul dan identitas sistem.
2. Petunjuk penggunaan (mendukung input `Ya`/`Tidak`, angka `1`/`2`/`3`, maupun singkatan `y`/`t`/`b`).
3. 20 pertanyaan yang harus dijawab Ya/Tidak (F13: Ya/Tidak/Belum diketahui).
4. Ringkasan jawaban pemilik usaha.
5. Pilihan metode inferensi (Forward Chaining, Backward Chaining, atau keduanya).
6. Hasil diagnosis beserta skor, peringkat, aturan aktif, dan **rekomendasi kondisional** yang disesuaikan dengan fakta aktual.

---

## Cara Menjalankan Pengujian

```
python -m unittest test_sipakar_handmade -v
```

Atau secara langsung:
```
python test_sipakar_handmade.py
```

Saat ini terdapat **74 pengujian unit** (*all passing*) yang mencakup seluruh aspek basis pengetahuan, evaluasi inferensi, pemeringkatan, serta rekomendasi kondisional.

---

## Basis Pengetahuan

### Fakta (F01–F20)

Sistem mengumpulkan 20 fakta dari jawaban pemilik usaha:

| Kode | Aspek yang Dinilai |
|------|--------------------|
| F01  | Konsistensi promosi online |
| F02  | Variasi platform media sosial |
| F03  | Respons calon pembeli terhadap promosi |
| F04  | Kelengkapan informasi produk |
| F05  | Jangkauan calon pembeli dari luar wilayah |
| F06  | Pemanfaatan fitur digital (Stories, Reels, dll.) |
| F07  | Kualitas foto produk |
| F08  | Keunikan desain produk |
| F09  | Kejelasan detail tekstur kulit dan jahitan pada foto |
| F10  | Penyampaian proses pembuatan handmade |
| F11  | Pertimbangan biaya produksi dalam penetapan harga |
| F12  | Daya saing harga produk |
| F13  | Respons calon pembeli terhadap harga (Ya/Tidak/**Belum diketahui**) |
| F14  | Identifikasi target pasar secara spesifik |
| F15  | Kesesuaian platform dan konten dengan target pasar |
| F16  | Kesesuaian produk dengan kebutuhan pasar |
| F17  | Konsistensi pembelian ulang pelanggan |
| F18  | Penerimaan umpan balik pelanggan |
| F19  | Respons terhadap keluhan pelanggan |
| F20  | Upaya menjaga hubungan dengan pelanggan |

> **Catatan F13:** Jawaban *Belum diketahui* direpresentasikan sebagai `None`.  
> Aturan yang membutuhkan F13 = Ya atau F13 = Tidak **tidak** akan aktif jika F13 = Belum diketahui.

### Diagnosis (D01–D06)

| Kode | Diagnosis |
|------|-----------|
| D01  | Promosi kurang efektif |
| D02  | Jangkauan pemasaran terbatas |
| D03  | Daya tarik produk kurang optimal |
| D04  | Penetapan harga kurang tepat |
| D05  | Target pasar belum tepat |
| D06  | Loyalitas pelanggan rendah |

### Aturan IF-THEN (R01–R30)

Setiap diagnosis didukung oleh 5 aturan (total 30 aturan):

```
D01 — Promosi kurang efektif
  R01: IF F01=Tidak AND F03=Tidak THEN D01
  R02: IF F01=Tidak AND F04=Tidak THEN D01
  R03: IF F02=Tidak AND F03=Tidak THEN D01
  R04: IF F04=Tidak AND F06=Tidak THEN D01
  R05: IF F02=Tidak AND F01=Ya AND F04=Tidak THEN D01

D02 — Jangkauan pemasaran terbatas
  R06: IF F05=Tidak AND F02=Tidak THEN D02
  R07: IF F05=Tidak AND F06=Tidak THEN D02
  R08: IF F05=Tidak AND F01=Tidak THEN D02
  R09: IF F05=Tidak AND F15=Tidak THEN D02
  R10: IF F05=Tidak AND F04=Tidak THEN D02

D03 — Daya tarik produk kurang optimal
  R11: IF F07=Tidak AND F09=Tidak THEN D03
  R12: IF F08=Tidak AND F07=Tidak THEN D03
  R13: IF F08=Tidak AND F09=Tidak THEN D03
  R14: IF F07=Tidak AND F04=Tidak THEN D03
  R15: IF F08=Tidak AND F10=Tidak THEN D03

D04 — Penetapan harga kurang tepat
  R16: IF F11=Tidak AND F12=Tidak THEN D04
  R17: IF F11=Tidak AND F13=Tidak THEN D04
  R18: IF F12=Tidak AND F13=Tidak THEN D04
  R19: IF F11=Tidak AND F04=Tidak THEN D04
  R20: IF F12=Tidak AND F04=Tidak THEN D04

D05 — Target pasar belum tepat
  R21: IF F14=Tidak AND F15=Tidak THEN D05
  R22: IF F14=Tidak AND F16=Tidak THEN D05
  R23: IF F15=Tidak AND F16=Tidak THEN D05
  R24: IF F14=Ya AND F15=Tidak AND F03=Tidak THEN D05
  R25: IF F14=Ya AND F16=Tidak AND F03=Tidak THEN D05

D06 — Loyalitas pelanggan rendah
  R26: IF F17=Tidak AND F18=Tidak THEN D06
  R27: IF F17=Tidak AND F20=Tidak THEN D06
  R28: IF F18=Tidak AND F20=Tidak THEN D06
  R29: IF F17=Tidak AND F19=Tidak THEN D06
  R30: IF F17=Ya AND F19=Tidak AND F20=Tidak THEN D06
```

---

## Metode Inferensi

### Forward Chaining

Forward Chaining bekerja dengan alur **fakta → aturan → diagnosis**:

1. Seluruh jawaban pengguna dimuat sebagai fakta awal.
2. Setiap aturan R01–R30 diperiksa secara sistematis.
3. Aturan yang semua kondisinya terpenuhi dinyatakan **aktif**.
4. Diagnosis dihasilkan berdasarkan aturan yang aktif.
5. Skor diagnosis = jumlah aturan aktif untuk diagnosis tersebut.

### Backward Chaining

Backward Chaining bekerja dengan alur **diagnosis target → aturan → fakta**:

1. Satu diagnosis target ditetapkan (misal: D01).
2. Semua aturan yang menghasilkan diagnosis target dikumpulkan.
3. Setiap fakta kondisi aturan diperiksa terhadap jawaban pengguna.
4. Aturan terbukti jika semua kondisinya terpenuhi.
5. Diagnosis terbukti jika minimal satu aturan berhasil dibuktikan.
6. Proses diulang untuk semua diagnosis.

### Validasi Konsistensi

Jika kedua metode dipilih, sistem secara otomatis memeriksa apakah Forward Chaining dan Backward Chaining menghasilkan:
- Kode diagnosis yang sama.
- Aturan aktif yang sama.
- Skor yang sama.

Jika ditemukan perbedaan, sistem menampilkan informasi kegagalan validasi secara eksplisit.

---

## Perhitungan Skor dan Peringkat

- **Skor** = jumlah aturan untuk suatu diagnosis yang kondisinya terpenuhi.
- **Skor maksimum** = 5 (karena setiap diagnosis memiliki tepat 5 aturan).
- **Peringkat** menggunakan metode *dense ranking*: skor sama → peringkat sama.
- Semua diagnosis yang terbukti ditampilkan (bukan hanya yang tertinggi).

---

## Mekanisme Rekomendasi Kondisional

Berbeda dari sistem rekomendasi statis yang menampilkan semua saran umum untuk suatu diagnosis, **SIPAKAR-HANDMADE** menggunakan logika evaluasi kondisional (`buat_rekomendasi_kondisional`):
- **Sesuai Kondisi Fakta**: Saran perbaikan hanya dimunculkan jika fakta terkait bernilai bermasalah (`Tidak` atau `None`). Contoh: Saran "perbaiki kualitas foto" hanya muncul jika `F07 = Tidak`.
- **Adaptif terhadap Keadaan**:
  - Pada **F18 (Umpan Balik)**: Jika `F18 = Tidak`, sistem menyarankan meminta umpan balik. Jika `F18 = Ya`, sistem menyarankan pengelolaan dan tindak lanjut umpan balik.
  - Pada **F19 (Keluhan)**: Jika `F19 = Tidak`, sistem menyarankan penyiapan SOP/mekanisme penanganan keluhan pelanggan (bukan menegur atau menyalahkan).
  - Pada **F13 (Respons Harga)**: Jika `F13 = None` (Belum diketahui), sistem menyarankan mengumpulkan informasi persepsi harga pelanggan sebelum mengubah penetapan harga.

---

## Struktur Kode

```
sipakar_handmade.py
├── Bagian 1  — Data pertanyaan / fakta (PERTANYAAN)
├── Bagian 2  — Basis pengetahuan 30 aturan (BASIS_PENGETAHUAN)
├── Bagian 3  — Data diagnosis dan urutan (DIAGNOSIS_INFO, URUTAN_DIAGNOSIS)
├── Bagian 3b — Fungsi rekomendasi kondisional (buat_rekomendasi_kondisional)
├── Bagian 4  — Fungsi pencatatan jawaban (kumpulkan_jawaban, konversi_jawaban)
├── Bagian 5  — Fungsi evaluasi aturan (evaluasi_aturan)
├── Bagian 6  — Fungsi Forward Chaining (forward_chaining)
├── Bagian 7  — Fungsi Backward Chaining (backward_chaining, backward_chaining_satu)
├── Bagian 8  — Fungsi pemeringkatan (hitung_peringkat)
├── Bagian 9  — Fungsi tampilan hasil (tampilkan_hasil_diagnosis, dll.)
├── Bagian 10 — Fungsi pengujian konsistensi (uji_konsistensi)
└── main()    — Fungsi utama / titik masuk interaktif program

test_sipakar_handmade.py
├── TestStrukturBasisPengetahuan — Verifikasi 20 fakta dan 30 aturan
├── TestEvaluasiAturan           — Verifikasi logika evaluasi kondisi
├── TestForwardChaining          — Skenario pengujian Forward Chaining
├── TestBackwardChaining         — Skenario pengujian Backward Chaining
├── TestKonsistensiMetode        — Verifikasi konsistensi FC vs BC
├── TestPemeringkatan            — Skor, urutan, dan dense ranking
├── TestKonversiJawaban          — Validasi input pengguna (termasuk y/t/b)
├── TestSkenarioKomprehensif     — Skenario terintegrasi (semua Ya, semua Tidak, dsb.)
└── TestRekomendasiKondisional   — Pengujian ketepatan rekomendasi berbasis fakta
```

---

## Catatan Implementasi

1. **F13 = Belum diketahui** direpresentasikan sebagai `None`, bukan `False`. Aturan R17 dan R18 yang membutuhkan `F13 = False` tidak akan aktif jika `F13 = None`.

2. **F19 = Tidak** karena belum pernah menerima keluhan adalah keterbatasan instrumen yang disengaja, bukan kesalahan program. Sistem tetap memproses `F19 = False` sesuai basis pengetahuan (R29, R30).

3. **R05** (`F02=Tidak AND F01=Ya AND F04=Tidak`) merupakan satu-satunya aturan D01 yang mensyaratkan suatu fakta bernilai `Ya`. Aturan ini tidak aktif pada skenario semua `Tidak`.

4. **R24 dan R25** mensyaratkan `F14=Ya`, sehingga tidak aktif pada skenario semua `Tidak`.

5. **R30** mensyaratkan `F17=Ya`, sehingga tidak aktif pada skenario semua `Tidak`. Skor maksimum D06 pada skenario semua `Tidak` adalah 4.
