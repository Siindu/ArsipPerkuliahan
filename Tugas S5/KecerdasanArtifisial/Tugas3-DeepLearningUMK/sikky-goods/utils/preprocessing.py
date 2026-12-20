"""
Modul preprocessing data untuk sistem Sikky Goods.

Tahapan yang dilakukan:
1. Validasi struktur dan tipe data CSV.
2. Konversi tanggal ke format datetime dan pengurutan kronologis.
3. Penanganan missing values tanpa kebocoran data masa depan.
4. Estimasi permintaan saat kondisi stockout (agar sales = 0 saat stok habis
   tidak dianggap sebagai demand = 0).
5. Normalisasi fitur dengan MinMaxScaler (hanya fit pada data training).
6. Pembentukan sequence/window time-series untuk input Multivariate LSTM.
7. Pembagian dataset secara kronologis (Train, Validation, Test) tanpa acak.
"""

from dataclasses import dataclass
from typing import Any, Dict, List, Tuple

import numpy as np
import pandas as pd
from sklearn.preprocessing import MinMaxScaler

REQUIRED_COLUMNS: List[str] = [
    "date",
    "views",
    "likes",
    "comments",
    "shares",
    "product_clicks",
    "add_to_cart",
    "sales",
    "stock",
    "stockout",
]

FEATURE_COLUMNS: List[str] = [
    "views",
    "likes",
    "comments",
    "shares",
    "product_clicks",
    "add_to_cart",
    "sales",
    "stock",
    "stockout",
]

NUMERIC_COLUMNS: List[str] = FEATURE_COLUMNS


@dataclass
class PreparedDataset:
    """Menampung seluruh data hasil preprocessing dan scaler untuk pelatihan/evaluasi."""

    df_clean: pd.DataFrame
    X_train: np.ndarray
    y_train: np.ndarray
    X_val: np.ndarray
    y_val: np.ndarray
    X_test: np.ndarray
    y_test: np.ndarray
    y_test_raw: np.ndarray
    baseline_test_raw: np.ndarray
    feature_scaler: MinMaxScaler
    target_scaler: MinMaxScaler
    lookback: int
    forecast_horizon: int
    preprocessing_info: Dict[str, Any]
    is_small_dataset: bool


def load_and_validate_csv(source: Any) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """
    Membaca file CSV dan memvalidasi kolom wajib serta format datanya.

    Parameters
    ----------
    source : str, Path, atau file-like object dari st.file_uploader

    Returns
    -------
    Tuple[pd.DataFrame, Dict[str, Any]]
        DataFrame bersih yang sudah terurut kronologis dan ringkasan preprocessing.
    """
    try:
        df = pd.read_csv(source)
    except pd.errors.EmptyDataError as exc:
        raise ValueError("File CSV kosong dan tidak berisi data.") from exc
    except pd.errors.ParserError as exc:
        raise ValueError(
            "Format file CSV tidak dapat dibaca. Pastikan pemisah kolom menggunakan koma (,)."
        ) from exc
    except UnicodeDecodeError as exc:
        raise ValueError(
            "Encoding file CSV tidak didukung. Gunakan encoding UTF-8."
        ) from exc
    except Exception as exc:
        raise ValueError(f"Gagal membaca file CSV: {exc}") from exc

    if df.empty:
        raise ValueError("Dataset tidak memiliki baris data.")

    # Rapikan nama kolom (hilangkan spasi berlebih di awal/akhir)
    df.columns = [str(col).strip() for col in df.columns]

    missing_cols = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing_cols:
        raise ValueError(
            f"Kolom wajib berikut tidak ditemukan di CSV: {', '.join(missing_cols)}. "
            f"Kolom yang dibutuhkan: {', '.join(REQUIRED_COLUMNS)}"
        )

    # Ambil hanya kolom yang dibutuhkan dalam urutan standar
    df = df[REQUIRED_COLUMNS].copy()

    # 1. Konversi kolom tanggal menjadi datetime
    raw_date_count = len(df)
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    invalid_date_count = int(df["date"].isna().sum())
    df = df.dropna(subset=["date"]).copy()

    if df.empty:
        raise ValueError(
            "Seluruh nilai pada kolom 'date' tidak valid. "
            "Gunakan format tanggal yang jelas seperti YYYY-MM-DD."
        )

    # 2. Konversi kolom numerik dan validasi agar bukan teks seluruhnya
    for col in NUMERIC_COLUMNS:
        non_null_before = int(df[col].notna().sum())
        df[col] = pd.to_numeric(df[col], errors="coerce")
        non_null_after = int(df[col].notna().sum())
        if non_null_before > 0 and non_null_after == 0:
            raise ValueError(
                f"Kolom '{col}' berisi nilai non-numerik dan tidak dapat dikonversi menjadi angka."
            )

    # 3. Urutkan data secara kronologis berdasarkan tanggal
    df = df.sort_values("date").reset_index(drop=True)

    # Gabungkan jika terdapat tanggal duplikat agar interval tetap harian unik
    duplicate_dates = int(df["date"].duplicated().sum())
    if duplicate_dates > 0:
        agg_rules = {
            "views": "sum",
            "likes": "sum",
            "comments": "sum",
            "shares": "sum",
            "product_clicks": "sum",
            "add_to_cart": "sum",
            "sales": "sum",
            "stock": "last",
            "stockout": "max",
        }
        df = df.groupby("date", as_index=False).agg(agg_rules)
        df = df.sort_values("date").reset_index(drop=True)

    # 4. Tangani missing values secara kronologis (forward-fill lalu backward-fill)
    missing_values_count = int(df[NUMERIC_COLUMNS].isna().sum().sum())
    if missing_values_count > 0:
        # Stockout diisi 0 bila kosong agar aman secara konservatif
        df["stockout"] = df["stockout"].ffill().fillna(0)
        other_cols = [c for c in NUMERIC_COLUMNS if c != "stockout"]
        df[other_cols] = df[other_cols].ffill().bfill().fillna(0)

    # Pastikan nilai metrik tidak negatif dan stockout bernilai biner 0 atau 1
    for col in NUMERIC_COLUMNS:
        if col == "stockout":
            df[col] = df[col].round().clip(0, 1).astype(int)
        else:
            df[col] = df[col].clip(lower=0).astype(float)

    info = {
        "raw_rows": raw_date_count,
        "valid_rows": len(df),
        "invalid_dates_removed": invalid_date_count,
        "duplicate_dates_merged": duplicate_dates,
        "missing_values_imputed": missing_values_count,
        "start_date": df["date"].min().strftime("%Y-%m-%d"),
        "end_date": df["date"].max().strftime("%Y-%m-%d"),
    }
    return df, info


def estimate_true_demand(df: pd.DataFrame, train_ratio: float = 0.70) -> Tuple[pd.DataFrame, Dict[str, float]]:
    """
    Membentuk kolom 'estimated_demand' agar kondisi stockout tidak menyesatkan model.

    Saat stockout == 0:
        Permintaan dianggap sama dengan penjualan aktual (sales).
    Saat stockout == 1:
        Penjualan aktual sering turun ke 0 karena barang habis, bukan karena tidak ada minat.
        Maka estimasi permintaan dihitung dari indikator ketertarikan produk (add_to_cart dan
        product_clicks) menggunakan rasio konversi historis dari periode non-stockout pada data latih.
    """
    df_out = df.copy()
    train_cutoff = max(1, int(len(df_out) * train_ratio))
    train_slice = df_out.iloc[:train_cutoff]
    non_stockout_train = train_slice[train_slice["stockout"] == 0]

    # Hitung rasio konversi historis hanya dari data training non-stockout (hindari data leakage)
    if not non_stockout_train.empty and non_stockout_train["add_to_cart"].sum() > 0:
        cart_to_sales = float(
            non_stockout_train["sales"].sum() / non_stockout_train["add_to_cart"].sum()
        )
        cart_to_sales = float(np.clip(cart_to_sales, 0.10, 1.00))
    else:
        cart_to_sales = 0.40

    if not non_stockout_train.empty and non_stockout_train["product_clicks"].sum() > 0:
        click_to_sales = float(
            non_stockout_train["sales"].sum() / non_stockout_train["product_clicks"].sum()
        )
        click_to_sales = float(np.clip(click_to_sales, 0.02, 0.50))
    else:
        click_to_sales = 0.10

    estimated = []
    for _, row in df_out.iterrows():
        if int(row["stockout"]) == 1:
            # Estimasi permintaan laten dari minat keranjang dan klik produk
            demand_from_cart = row["add_to_cart"] * cart_to_sales
            demand_from_clicks = row["product_clicks"] * click_to_sales
            latent = max(demand_from_cart, demand_from_clicks)
            # Gunakan nilai terbesar antara penjualan tercatat dan estimasi minat produk
            estimated.append(float(max(row["sales"], round(latent, 1))))
        else:
            estimated.append(float(row["sales"]))

    df_out["estimated_demand"] = estimated
    conversion_stats = {
        "cart_to_sales_ratio": cart_to_sales,
        "click_to_sales_ratio": click_to_sales,
        "stockout_days": int((df_out["stockout"] == 1).sum()),
    }
    return df_out, conversion_stats


def prepare_lstm_datasets(
    df: pd.DataFrame,
    lookback: int = 14,
    forecast_horizon: int = 7,
    train_ratio: float = 0.70,
    val_ratio: float = 0.15,
    preprocessing_info: Dict[str, Any] | None = None,
) -> PreparedDataset:
    """
    Menyiapkan sequence input-output Multivariate LSTM dan membagi data secara kronologis.

    Tidak ada pengacakan (no shuffling) dalam pemisahan train/validation/test agar
    informasi masa depan tidak pernah bocor ke dalam pelatihan model.
    """
    min_required_rows = lookback + forecast_horizon + 3
    if len(df) < min_required_rows:
        raise ValueError(
            f"Jumlah data ({len(df)} hari) terlalu sedikit untuk lookback {lookback} hari "
            f"dan prediksi {forecast_horizon} hari. Minimal dibutuhkan {min_required_rows} hari data."
        )

    df_demand, conv_stats = estimate_true_demand(df, train_ratio=train_ratio)

    total_sequences = len(df_demand) - lookback - forecast_horizon + 1
    n_train = max(1, int(total_sequences * train_ratio))
    n_val = max(1, int(total_sequences * val_ratio))
    n_test = total_sequences - n_train - n_val

    # Pastikan tiap split minimal memiliki 1 sequence bila dataset sangat pendek
    if n_test < 1:
        n_test = 1
        remaining = total_sequences - n_test
        n_train = max(1, int(remaining * 0.8))
        n_val = max(1, remaining - n_train)
        if n_val < 1 and n_train > 1:
            n_train -= 1
            n_val = 1

    # Batas baris terakhir yang disentuh oleh target training untuk fit scaler (anti data leakage)
    train_max_row = min(len(df_demand), n_train - 1 + lookback + forecast_horizon)

    feature_values = df_demand[FEATURE_COLUMNS].values.astype(np.float32)
    target_values = df_demand[["estimated_demand"]].values.astype(np.float32)

    feature_scaler = MinMaxScaler(feature_range=(0, 1))
    target_scaler = MinMaxScaler(feature_range=(0, 1))

    feature_scaler.fit(feature_values[:train_max_row])
    target_scaler.fit(target_values[:train_max_row])

    scaled_features = feature_scaler.transform(feature_values)
    scaled_target = target_scaler.transform(target_values).flatten()

    # Bentuk window sequence: X = [t-lookback ... t-1], y = [t ... t+horizon-1]
    X_all, y_all, y_raw_all, baseline_raw_all = [], [], [], []
    raw_sales = df_demand["sales"].values.astype(np.float32)
    raw_demand = df_demand["estimated_demand"].values.astype(np.float32)

    for i in range(total_sequences):
        end_input = i + lookback
        end_target = end_input + forecast_horizon

        X_all.append(scaled_features[i:end_input])
        y_all.append(scaled_target[end_input:end_target])
        y_raw_all.append(raw_demand[end_input:end_target])

        # Baseline sederhana: rata-rata penjualan (sales) 7 hari terakhir di akhir jendela input
        recent_window = raw_sales[max(i, end_input - forecast_horizon):end_input]
        baseline_value = float(np.mean(recent_window)) if len(recent_window) > 0 else 0.0
        baseline_raw_all.append(np.full(forecast_horizon, baseline_value, dtype=np.float32))

    X_all = np.array(X_all, dtype=np.float32)
    y_all = np.array(y_all, dtype=np.float32)
    y_raw_all = np.array(y_raw_all, dtype=np.float32)
    baseline_raw_all = np.array(baseline_raw_all, dtype=np.float32)

    # Bagi secara berurutan berdasarkan indeks waktu (kronologis)
    X_train = X_all[:n_train]
    y_train = y_all[:n_train]

    X_val = X_all[n_train : n_train + n_val]
    y_val = y_all[n_train : n_train + n_val]

    X_test = X_all[n_train + n_val :]
    y_test = y_all[n_train + n_val :]
    y_test_raw = y_raw_all[n_train + n_val :]
    baseline_test_raw = baseline_raw_all[n_train + n_val :]

    # Tandai dataset terlalu kecil agar aplikasi memberi peringatan yang jujur
    is_small_dataset = len(df_demand) < 60 or len(X_train) < 20

    merged_info = dict(preprocessing_info or {})
    merged_info.update(
        {
            **conv_stats,
            "total_sequences": total_sequences,
            "train_sequences": len(X_train),
            "val_sequences": len(X_val),
            "test_sequences": len(X_test),
        }
    )

    return PreparedDataset(
        df_clean=df_demand,
        X_train=X_train,
        y_train=y_train,
        X_val=X_val,
        y_val=y_val,
        X_test=X_test,
        y_test=y_test,
        y_test_raw=y_test_raw,
        baseline_test_raw=baseline_test_raw,
        feature_scaler=feature_scaler,
        target_scaler=target_scaler,
        lookback=lookback,
        forecast_horizon=forecast_horizon,
        preprocessing_info=merged_info,
        is_small_dataset=is_small_dataset,
    )
