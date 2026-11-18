# SMART ROOM LIGHTING SYSTEM
### Sistem Prediksi dan Kendali Lampu Kamar Otomatis Berbasis IoT Menggunakan Decision Tree Classification

Proyek ini dikembangkan untuk memenuhi kriteria evaluasi **Ujian Tengah Semester (UTS) Mata Kuliah Kecerdasan Artifisial**, Program Studi Sistem Komputer, Institut Teknologi dan Bisnis (ITB) STIKOM Bali.

---

## 1. Deskripsi dan Tujuan Sistem

Proyek ini bertujuan mengimplementasikan sistem kendali pencahayaan ruangan pintar (*Smart Room Lighting*) yang memadukan konsep *Internet of Things* (IoT) dan algoritma *Machine Learning* sederhana (*Decision Tree Classification*). Sistem dirancang untuk mengklasifikasikan kejadian suara di sekitar ruangan guna membantu efisiensi penggunaan energi listrik tanpa mengorbankan kenyamanan penghuni.

Sistem membedakan secara tegas antara dua ranah logika:
1. **Fungsi Machine Learning (Klasifikasi Suara)**: Mengklasifikasikan pola sinyal suara menjadi 3 kelas target (`Aktivitas Dalam`, `Gangguan Luar`, dan `Tidak Ada Aktivitas`).
2. **Fungsi Sistem Kendali (Controller Non-ML)**: Mengelola status sakelar lampu (*Finite State Machine*), membaca sensor jarak ultrasonik pintu masuk, mendeteksi perintah manual tepukan ganda (*double clap*), serta menjalankan batas waktu keheningan (*timer timeout*).

---

## 2. Komponen Perangkat Keras dan Fungsinya

Rancangan sistem berbasis perangkat keras IoT mencakup:
* **ESP32**: Mikrokontroler utama dengan modul I2S dan GPIO untuk pemrosesan logika kendali dan komunikasi data sensor.
* **Sensor Ultrasonik HC-SR04**: Ditempatkan di area kusen pintu untuk mendeteksi keberadaan objek yang melintas pada jarak $\le 5$ cm sebagai pemicu awal penyalaan lampu.
* **Mikrofon Digital 1 (INMP441 - Dalam Ruangan)**: Menangkap intensitas amplitudo dan frekuensi kejadian suara di dalam kamar.
* **Mikrofon Digital 2 (INMP441 - Luar Ruangan/Pintu)**: Menangkap kebisingan koridor atau lingkungan luar kamar untuk mendeteksi gangguan luar.
* **Modul Relay / LED**: Aktuator pemutus dan penyambung daya lampu ruangan (disimulasikan dengan LED indikator).

---

## 3. Dataset dan Pembagian Data

Dataset terdiri dari **12 baris data sintetis terkalibrasi** yang ditetapkan dalam perhitungan manual UTS:

| ID | RMS_Dalam | RMS_Luar | Frekuensi_Aktivitas_Dalam | Kelas Aktual | Pembagian Data |
|:---:|:---:|:---:|:---:|:---:|:---:|
| **D01** | Tinggi | Rendah | Tinggi | Aktivitas Dalam | Data Latih (Training) |
| **D02** | Tinggi | Rendah | Tinggi | Aktivitas Dalam | Data Latih (Training) |
| **D03** | Tinggi | Tinggi | Tinggi | Aktivitas Dalam | Data Latih (Training) |
| **D04** | Tinggi | Rendah | Tinggi | Aktivitas Dalam | **Data Uji (Testing)** |
| **D05** | Rendah | Tinggi | Rendah | Gangguan Luar | Data Latih (Training) |
| **D06** | Rendah | Tinggi | Rendah | Gangguan Luar | Data Latih (Training) |
| **D07** | Tinggi | Tinggi | Rendah | Gangguan Luar | Data Latih (Training) |
| **D08** | Rendah | Tinggi | Rendah | Gangguan Luar | **Data Uji (Testing)** |
| **D09** | Rendah | Rendah | Rendah | Tidak Ada Aktivitas | Data Latih (Training) |
| **D10** | Rendah | Rendah | Rendah | Tidak Ada Aktivitas | Data Latih (Training) |
| **D11** | Tinggi | Rendah | Rendah | Tidak Ada Aktivitas | Data Latih (Training) |
| **D12** | Rendah | Rendah | Rendah | Tidak Ada Aktivitas | **Data Uji (Testing)** |

### Definisi Fitur dan Target:
- **`RMS_Dalam`**: Kategori intensitas daya/amplitudo (*Root Mean Square*) dari mikrofon dalam kamar (*Rendah* / *Tinggi*).
- **`RMS_Luar`**: Kategori intensitas daya/amplitudo (*Root Mean Square*) dari mikrofon luar kamar dekat pintu (*Rendah* / *Tinggi*).
- **`Frekuensi_Aktivitas_Dalam`**: Jumlah kejadian lonjakan suara yang melampaui ambang batas RMS dalam jendela waktu 10 detik (*event count over threshold*). *Catatan Penting*: Definisi fitur ini **bukan** frekuensi spektral FFT dan **bukan** *Zero Crossing Rate* (ZCR).
- **Kelas Target**:
  1. `Aktivitas Dalam`: Percakapan atau aktivitas fisik penghuni di dalam ruangan.
  2. `Gangguan Luar`: Kendaraan melintas, langkah kaki di lorong luar, atau kebisingan luar pintu.
  3. `Tidak Ada Aktivitas`: Ruangan dalam kondisi tenang/hening.

---

## 4. Rumus dan Hasil Perhitungan Information Gain

Model dilatih menggunakan algoritma **Decision Tree** dengan kriteria **Entropy (Shannon Entropy)** pada 9 data pelatihan (proporsi kelas seimbang: masing-masing 3 sampel).

### Rumus Perhitungan:
$$Entropy(S) = -\sum_{i=1}^{c} p_i \log_2(p_i)$$

$$Gain(S, A) = Entropy(S) - \sum_{v \in Values(A)} \frac{|S_v|}{|S|} Entropy(S_v)$$

### Hasil Perhitungan:
* **Entropy Awal $S$ (9 Data Latih)**:
  $$Entropy(S) = -\left( \frac{3}{9}\log_2\frac{3}{9} + \frac{3}{9}\log_2\frac{3}{9} + \frac{3}{9}\log_2\frac{3}{9} \right) = \log_2(3) \approx \mathbf{1.58496}$$

* **Information Gain Setiap Atribut**:
  * **$Gain(S, \text{Frekuensi\_Aktivitas\_Dalam}) = \mathbf{0.91830}$**
  * **$Gain(S, \text{RMS\_Luar}) = \mathbf{0.68499}$** *(nilai presisi Python: 0.68498, selisih pembulatan desimal ke-5)*
  * **$Gain(S, \text{RMS\_Dalam}) = \mathbf{0.37888}$**

* **Atribut Terpilih sebagai Root Node**: **`Frekuensi_Aktivitas_Dalam`** karena menghasilkan penurunan ketidakpastian (*Information Gain*) paling maksimal.

---

## 5. Struktur Pohon Keputusan

Berdasarkan nilai Information Gain tertinggi, struktur pohon keputusan tereduksi adalah:

```text
[Frekuensi_Aktivitas_Dalam]
   |-- Tinggi  --> [Aktivitas Dalam]
   |-- Rendah  --> [RMS_Luar]
                     |-- Tinggi  --> [Gangguan Luar]
                     |-- Rendah  --> [Tidak Ada Aktivitas]
```

Visualisasi grafis struktur pohon keputusan beresolusi tinggi tersimpan pada berkas:
[`outputs/pohon_keputusan.png`](file:///c:/ArsipPerkuliahan/Tugas%20S5/KecerdasanArtifisial/UTS-MechineLearning/outputs/pohon_keputusan.png).

---

## 6. Aturan Operasional Sistem Kendali (*Controller*)

Sistem kendali bekerja dengan mematuhi aturan operasional berikut:

1. **Ketika Lampu OFF**:
   * Deteksi objek pada area pintu ($\le 5$ cm) $\rightarrow$ **Lampu MENYALA (ON)**.
   * Perintah manual tepukan ganda (*double clap*, jeda 180–800 ms) $\rightarrow$ **Lampu MENYALA (ON)**.
   * Suara biasa (apapun hasil klasifikasi ML) $\rightarrow$ **Lampu TETAP OFF** (suara biasa tidak boleh menyalakan lampu).
2. **Ketika Lampu ON**:
   * Prediksi ML `Aktivitas Dalam` $\rightarrow$ **Reset timer keheningan** kembali ke 0 detik.
   * Prediksi ML `Gangguan Luar` $\rightarrow$ **Timer TIDAK di-reset** (timer terus berjalan).
   * Prediksi ML `Tidak Ada Aktivitas` $\rightarrow$ **Timer terus berjalan**.
   * Jika tidak terdapat aktivitas dalam ruangan selama batas waktu keheningan $\rightarrow$ **Lampu DIMATIKAN OTOMATIS (OFF)**.
   * Perintah manual tepukan ganda (*double clap*) $\rightarrow$ **Lampu DIMATIKAN MANUAL (OFF)**.
3. **Konfigurasi Waktu Timer**:
   * **Mode Simulasi**: $15$ detik (digunakan untuk pengujian cepat dan transparan pada terminal).
   * **Mode Operasional**: $900$ detik / $15$ menit (sesuai spesifikasi nyata ruangan).

---

## 7. Struktur Folder Proyek

```text
UTS-MechineLearning/
├── data/
│   └── dataset_suara.csv          # Dataset tabular 12 baris (D01–D12)
├── models/
│   └── decision_tree_model.pkl    # Model biner berekstensi .pkl hasil pelatihan
├── outputs/
│   └── pohon_keputusan.png        # Gambar diagram pohon keputusan (300 DPI)
├── src/
│   ├── controller.py              # Logika kendali state machine, timer, & double clap
│   ├── simulator.py               # Skrip simulasi pengujian 8 skenario operasional
│   └── train_model.py             # Skrip pelatihan Decision Tree & validasi Information Gain
├── README.md                      # Laporan dokumentasi komprehensif proyek
├── requirements.txt               # Daftar pustaka dependensi Python
└── .gitignore                     # Aturan pengabaian cache dan virtual environment
```

---

## 8. Petunjuk Menjalankan Program

Pastikan berada pada direktori kerja `UTS-MechineLearning/`. Seluruh skrip telah dikonfigurasi menggunakan penanganan path absolut dinamis sehingga aman dijalankan dari direktori mana pun.

### 1. Menjalankan Pelatihan Model:
```bash
python src/train_model.py
```
*Tindakan: Memuat dataset, menghitung Entropy & Information Gain, melatih Decision Tree, mengevaluasi 3 data uji, memperbarui model ke `models/decision_tree_model.pkl`, dan menyimpan gambar diagram ke `outputs/pohon_keputusan.png`.*

### 2. Menjalankan Simulasi Sistem Terpadu:
```bash
python src/simulator.py
```
*Tindakan: Memuat model dari `models/decision_tree_model.pkl`, menguji 8 skenario operasional secara dinamis dengan validasi assertion internal, serta mencetak laporan status lampu dan timer ke terminal.*

---

## 9. Hasil Evaluasi Model

Evaluasi model dilakukan secara independen terhadap 3 sampel data pengujian (Testing Set):

| ID | Fitur (`Frekuensi`, `RMS_Luar`, `RMS_Dalam`) | Kelas Aktual | Prediksi Model | Status |
|:---:|:---:|:---:|:---:|:---:|
| **D04** | Tinggi, Rendah, Tinggi | Aktivitas Dalam | **Aktivitas Dalam** | Sesuai (100%) |
| **D08** | Rendah, Tinggi, Rendah | Gangguan Luar | **Gangguan Luar** | Sesuai (100%) |
| **D12** | Rendah, Rendah, Rendah | Tidak Ada Aktivitas | **Tidak Ada Aktivitas** | Sesuai (100%) |

* **Akurasi Pengujian**: **100.00%** pada 3 sampel uji.
* **Precision / Recall / F1-Score**: 1.00 di seluruh kelas target.

> **Catatan Kritis Evaluasi Akademik:**  
> Skor akurasi 100% pada data uji di atas **bukan merupakan bukti bahwa sistem memiliki keandalan 100% pada dunia nyata**. Evaluasi ini hanya merefleksikan bahwa model berhasil mempelajari pemisahan kategori pada lingkup data uji yang terbatas (3 sampel testing sintetis). Pada kondisi ruangan nyata, variasi intensitas desibel, akustik ruangan, gema, dan derau latar akan menimbulkan ambiguitas data yang lebih kompleks.

---

## 10. Keterbatasan Penelitian dan Sistem

1. **Sifat Data Uji**: Dataset 12 baris merupakan **data simulasi sintetis terkalibrasi** untuk keperluan studi kasus dan perhitungan manual akademik UTS, bukan rekaman mentah sensor fisik di lapangan.
2. **Karakteristik Sensor Ultrasonik**: Sensor HC-SR04 hanya mendeteksi ada/tidaknya objek yang melintas dalam batas jarak 5 cm di depan sensor, tetapi tidak memiliki kemampuan menentukan arah vektor gerak (apakah seseorang sedang melangkah masuk atau keluar kamar).
3. **Karakteristik Mikrofon Ganda**: Penempatan dua mikrofon (dalam dan luar) hanya dimanfaatkan untuk membandingkan dominasi intensitas energi relatif, bukan untuk melokalisasi posisi koordinat sumber suara secara presisi (*Sound Source Localization*).
4. **Ruang Lingkup MVP**: Sistem kendali diuji secara mendalam pada lingkungan simulasi perangkat lunak Python. Pengujian rangkaian perangkat keras fisik (ESP32, modul relay, dan mikrofon I2S) direncanakan sebagai tahap pengembangan lanjutan di luar batas ruang lingkup MVP ini.
