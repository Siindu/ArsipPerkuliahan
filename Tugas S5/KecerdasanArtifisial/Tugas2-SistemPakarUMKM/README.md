# SIPAKAR-HANDMADE (Console Edition)

> **Sistem Pakar Analisis Permasalahan Pemasaran UMK Dompet & Tas Kulit Handmade**  
> Implementasi Fuzzy Logic: **Mamdani**, **Tsukamoto**, dan **Sugeno (Orde 0)**  
> Format: Program Python Tunggal Berbasis Terminal / Konsol (`main.py`)

---

## 1. Deskripsi Program

**SIPAKAR-HANDMADE** adalah sistem pendukung keputusan untuk menganalisis permasalahan pemasaran pada Usaha Mikro dan Kecil (UMK) pengrajin dompet dan tas kulit handmade.

Program ini mengumpulkan data evaluasi melalui **22 indikator** yang dikelompokkan ke dalam **6 variabel input**, lalu memprosesnya secara paralel menggunakan 3 metode inferensi fuzzy:
1. **Mamdani**: Implikasi MIN, Agregasi MAX, dan Defuzzifikasi Centroid (Center of Gravity).
2. **Tsukamoto**: Konsekuen fungsi monoton naik/turun dan Defuzzifikasi Rata-rata Terbobot (*Weighted Average*).
3. **Sugeno (Orde 0)**: Konsekuen berupa nilai konstanta crisp ($k_{\text{Rendah}}=20$, $k_{\text{Sedang}}=50$, $k_{\text{Tinggi}}=85$) dan Defuzzifikasi Rata-rata Terbobot.

Output akhir sistem adalah satu nilai: **Prioritas Perbaikan Pemasaran (0–100)**:
- **Rendah** ($0 \le z < 40$)
- **Sedang** ($40 \le z < 65$)
- **Tinggi** ($65 \le z \le 100$)

---

## 2. Cara Menjalankan Program

Program ini dibuat menggunakan **Python standar** (hanya modul bawaan `math`), sehingga **tidak memerlukan instalasi library eksternal tambahan** (tanpa pip install).

```bash
# Jalankan langsung dengan Python:
python main.py
```

Setelah dijalankan, menu interaktif akan muncul:
```text
=================================================================
          SIPAKAR-HANDMADE — FUZZY LOGIC SYSTEM          
 Sistem Pakar Analisis Pemasaran Dompet & Tas Kulit UMK  
        Metode: Mamdani | Tsukamoto | Sugeno (Orde 0)    
=================================================================
Menu Pilihan:
  [1] Input Manual 22 Indikator Pemasaran
  [2] Uji Cepat Menggunakan Skenario Kasus Bawaan
  [3] Tentang Sistem & Metode Fuzzy
  [4] Keluar Program
=================================================================
```

---

## 3. Variabel Input dan 22 Indikator

Seluruh variabel memiliki rentang **0–100** di mana **semakin tinggi skor, semakin besar tingkat permasalahannya**.

| Variabel | Jumlah Indikator | Aspek yang Dinilai |
|---|:---:|---|
| **X1: Promosi** | 5 | Konsistensi konten, variasi medsos, respons audiens, kelengkapan info, fitur digital |
| **X2: Jangkauan Pemasaran** | 3 | Luas wilayah pemasaran, perolehan konsumen baru, efektivitas media digital |
| **X3: Daya Tarik Produk** | 4 | Kualitas foto, keunikan desain handmade, visual tekstur kulit/jahitan, storytelling proses |
| **X4: Penetapan Harga** | 3 | Kalkulasi biaya produksi, kesesuaian harga-kualitas, keluhan harga dari calon pembeli |
| **X5: Ketepatan Target Pasar** | 3 | Kejelasan segmentasi sasaran, kesesuaian media/konten, kesesuaian produk-kebutuhan |
| **X6: Loyalitas Pelanggan** | 4 | Repeat order, pemanfaatan feedback, kecepatan respons keluhan, retensi hubungan pelanggan |

### Skala Penilaian Likert (5 Tingkat):
- `1` = **Sangat Baik** (Skor Masalah = 0)
- `2` = **Baik** (Skor Masalah = 25)
- `3` = **Cukup** (Skor Masalah = 50)
- `4` = **Kurang** (Skor Masalah = 75)
- `5` = **Sangat Kurang** (Skor Masalah = 100)
- `B` = **Belum Diketahui** (Dikeluarkan dari rata-rata pembagi variabel)

---

## 4. Bentuk Fungsi Keanggotaan (Membership Function)

| Variabel | Himpunan Rendah | Himpunan Sedang | Himpunan Tinggi |
|---|---|---|---|
| **X1 Promosi** | Trapezoidal $(0, 0, 25, 45)$ | Triangular $(25, 50, 75)$ | Gaussian $(\text{mean}=85, \sigma=15)$ |
| **X2 Jangkauan** | Triangular $(0, 0, 35)$ | Gaussian $(\text{mean}=50, \sigma=18)$ | Gen. Bell $(a=20, b=2.5, c=90)$ |
| **X3 Daya Tarik** | Gaussian $(\text{mean}=10, \sigma=18)$ | Gen. Bell $(a=20, b=2.0, c=50)$ | Trapezoidal $(60, 78, 100, 100)$ |
| **X4 Penetapan Harga** | Gen. Bell $(a=18, b=2.0, c=10)$ | Trapezoidal $(25, 38, 62, 75)$ | Triangular $(60, 100, 100)$ |
| **X5 Target Pasar** | Trapezoidal $(0, 0, 25, 45)$ | Triangular $(25, 50, 75)$ | Gaussian $(\text{mean}=85, \sigma=15)$ |
| **X6 Loyalitas** | Triangular $(0, 0, 35)$ | Gen. Bell $(a=20, b=2.0, c=50)$ | Trapezoidal $(60, 78, 100, 100)$ |

---

## 5. Basis Aturan Fuzzy (24 Aturan Unik)

- **Prioritas Rendah (Aturan 1–6)**: Kondisi pemasaran secara keseluruhan sangat baik atau hanya ada satu masalah kecil minor.
- **Prioritas Sedang (Aturan 7–15)**: Terdapat beberapa aspek dengan masalah sedang atau satu aspek utama bermasalah besar.
- **Prioritas Tinggi (Aturan 16–24)**: Banyak aspek bermasalah besar atau akumulasi masalah menyeluruh di semua aspek.

---

## 6. Contoh Hasil Pengujian Skenario Akademis

| Skenario Pengujian | Input ($X_1 - X_6$) | Mamdani | Tsukamoto | Sugeno | Kategori |
|---|:---:|:---:|:---:|:---:|:---:|
| **Kondisi Sangat Baik** | $5, 5, 5, 5, 5, 5$ | 18.44 | 6.90 | 20.01 | **Rendah** |
| **Kondisi Sedang (Semua)** | $50, 50, 50, 50, 50, 50$ | 82.08 | 98.72 | 85.00 | **Tinggi** |
| **Beberapa Aspek Bermasalah** | $80, 85, 45, 30, 60, 40$ | 79.47 | 72.83 | 85.00 | **Tinggi** |
| **Kondisi Sangat Buruk** | $90, 92, 88, 85, 93, 87$ | 80.51 | 82.98 | 85.00 | **Tinggi** |
| **Batas Minimum (0)** | $0, 0, 0, 0, 0, 0$ | 18.44 | 6.67 | 20.00 | **Rendah** |
| **Batas Maksimum (100)** | $100, 100, 100, 100, 100, 100$ | 80.50 | 82.22 | 85.00 | **Tinggi** |
| **Tanpa Aturan Aktif** | $0, 100, 0, 100, 0, 100$ | N/A | N/A | N/A | **N/A (Transparan)** |

---

## 7. Catatan Akademis: Mengapa Hasil Ketiga Metode Berbeda?

Meskipun menggunakan input crisp dan basis aturan yang sama persis:
1. **Mamdani** memotong bentuk kurva kontinu dan menghitung titik berat integral (Centroid), sehingga hasilnya mempertimbangkan seluruh sebaran area output.
2. **Tsukamoto** menginversi fungsi monoton per aturan menjadi nilai crisp $z_i$, lalu merata-ratakannya secara terbobot.
3. **Sugeno** langsung memetakan konsekuen ke konstanta diskret tetap (20, 50, 85) lalu merata-ratakannya secara terbobot.
Perbedaan ini lumrah dalam teori sistem fuzzy dan mencerminkan karakteristik defuzzifikasi masing-masing metode.
