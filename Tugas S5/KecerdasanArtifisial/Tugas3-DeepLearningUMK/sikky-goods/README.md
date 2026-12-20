# Sikky Goods – Social Media-Driven Demand Forecasting and Stock Recommendation System

Aplikasi Deep Learning sederhana berbasis Python dan Streamlit untuk membantu usaha kecil menganalisis aktivitas media sosial (TikTok) dan data penjualan harian, memprediksi permintaan produk selama 7 hari ke depan menggunakan **Multivariate Long Short-Term Memory (LSTM)**, serta memberikan rekomendasi jumlah stok mingguan yang perlu disiapkan.

> **Catatan Penting:**
> - Aplikasi ini **tidak terhubung secara langsung dengan API TikTok**. Seluruh data berasal dari file CSV yang diunggah atau disiapkan secara manual.
> - Sample dataset bawaan (`data/sample_data.csv`) merupakan **data sintetis untuk keperluan demonstrasi dan akademik**, bukan data transaksi bisnis atau analitik TikTok yang sebenarnya.

## Fitur Utama

1. **Input Data Fleksibel & Validasi CSV**
   - Mendukung unggah dataset CSV harian maupun penggunaan sample dataset bawaan.
   - Menangani kesalahan format CSV (kolom hilang, format tanggal tidak valid, tipe data non-numerik, serta missing values).
2. **Preprocessing Time-Series yang Aman dari Kebocoran Data**
   - Konversi tanggal ke `datetime`, pengurutan kronologis, imputasi missing values, normalisasi `MinMaxScaler` (di-fit hanya pada data latih), pembentukan *sliding window*, serta pembagian **Train / Validation / Test** secara kronologis tanpa acak.
   - Penanganan kondisi **stockout** (`stockout = 1`) agar penjualan `0` saat stok habis tidak disamakan dengan permintaan nol (`demand = 0`).
3. **Multivariate LSTM & Evaluasi Model**
   - Memproses 9 fitur harian sekaligus (`views`, `likes`, `comments`, `shares`, `product_clicks`, `add_to_cart`, `sales`, `stock`, `stockout`).
   - Evaluasi menggunakan **MAE** dan **RMSE**, dibandingkan terhadap *baseline* sederhana (rata-rata penjualan 7 hari sebelumnya).
4. **Demand Forecasting (7 Hari) & Stock Recommendation Engine**
   - Menampilkan tabel prediksi harian, grafik historis vs prediksi, total estimasi permintaan 7 hari, serta rekomendasi produksi mingguan:
     $$\text{Recommended Production} = \text{Forecast Demand} + \text{Safety Stock} - \text{Available Stock}$$
   - Memberikan peringatan otomatis jika stok tersedia tidak mencukupi untuk memenuhi estimasi permintaan.

## Struktur Project

```text
sikky-goods/
├── app.py
├── data/
│   └── sample_data.csv
├── models/
│   ├── __init__.py
│   └── lstm_model.py
├── utils/
│   ├── __init__.py
│   ├── preprocessing.py
│   ├── forecasting.py
│   └── stock_recommendation.py
├── requirements.txt
└── README.md
```

## Format Kolom Dataset CSV

| Kolom | Keterangan |
|---|---|
| `date` | Tanggal pencatatan harian (disarankan `YYYY-MM-DD`) |
| `views` | Jumlah penayangan konten TikTok |
| `likes` | Jumlah likes |
| `comments` | Jumlah komentar |
| `shares` | Jumlah shares |
| `product_clicks` | Jumlah klik produk |
| `add_to_cart` | Jumlah produk yang dimasukkan ke keranjang |
| `sales` | Jumlah produk yang terjual |
| `stock` | Stok produk tersedia pada hari tersebut |
| `stockout` | Status kehabisan stok (`0` = tersedia, `1` = habis) |

## Cara Instalasi dan Menjalankan Aplikasi Secara Lokal

1. **Masuk ke folder project:**
   ```bash
   cd sikky-goods
   ```

2. **Buat dan aktifkan virtual environment (disarankan Python 3.10–3.12):**
   - Windows (PowerShell):
     ```powershell
     python -m venv .venv
     .\.venv\Scripts\Activate.ps1
     ```
   - macOS / Linux:
     ```bash
     python3 -m venv .venv
     source .venv/bin/activate
     ```

3. **Install seluruh dependensi:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Jalankan aplikasi Streamlit:**
   ```bash
   streamlit run app.py
   ```

5. **Buka di browser:**
   Streamlit akan membuka aplikasi secara otomatis atau menampilkan alamat lokal (umumnya `http://localhost:8501`).
