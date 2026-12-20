"""
Modul Demand Forecasting untuk Sikky Goods.

Menghasilkan prediksi permintaan produk 7 hari ke depan dari model Multivariate LSTM
yang telah dilatih, beserta ringkasan tren dan catatan interpretasi terkait stockout.
"""

from dataclasses import dataclass
from typing import Any, Dict

import numpy as np
import pandas as pd

from utils.preprocessing import FEATURE_COLUMNS, PreparedDataset


@dataclass
class ForecastResult:
    """Menampung tabel prediksi 7 hari ke depan, total permintaan, dan penjelasan tren."""

    forecast_df: pd.DataFrame
    total_demand_7d: float
    avg_daily_forecast: float
    recent_avg_sales: float
    recent_avg_demand: float
    trend_summary: str
    stockout_note: str


def forecast_next_7_days(
    model: Any,
    prepared: PreparedDataset,
) -> ForecastResult:
    """
    Memprediksi permintaan produk untuk 7 hari ke depan menggunakan jendela data terbaru.

    Parameters
    ----------
    model : tf.keras.Model
        Model Multivariate LSTM yang telah dilatih.
    prepared : PreparedDataset
        Objek dataset hasil preprocessing yang memuat data bersih dan scaler.
    """
    df_clean = prepared.df_clean
    lookback = prepared.lookback
    horizon = prepared.forecast_horizon

    # Ambil jendela terakhir sepanjang `lookback` hari untuk memprediksi 7 hari berikutnya
    latest_window = df_clean[FEATURE_COLUMNS].tail(lookback).values.astype(np.float32)
    latest_scaled = prepared.feature_scaler.transform(latest_window)
    X_latest = np.expand_dims(latest_scaled, axis=0)  # Shape: (1, lookback, num_features)

    pred_scaled = model.predict(X_latest, verbose=0)
    pred_raw = prepared.target_scaler.inverse_transform(
        pred_scaled.reshape(-1, 1)
    ).flatten()
    pred_raw = np.clip(pred_raw, 0.0, None).astype(float)
    pred_rounded = np.round(pred_raw, 1)

    last_date = df_clean["date"].max()
    future_dates = pd.date_range(
        start=last_date + pd.Timedelta(days=1),
        periods=horizon,
        freq="D",
    )

    forecast_df = pd.DataFrame(
        {
            "date": future_dates,
            "day_index": [f"Hari +{i}" for i in range(1, horizon + 1)],
            "predicted_demand": pred_rounded,
            "predicted_demand_int": np.round(pred_raw).astype(int),
        }
    )

    total_demand_7d = float(np.round(np.sum(pred_raw), 1))
    avg_daily_forecast = float(np.round(np.mean(pred_raw), 1))

    # Bandingkan dengan 7 hari historis terakhir untuk menyusun penjelasan tren
    recent_7d = df_clean.tail(7)
    recent_avg_sales = float(recent_7d["sales"].mean())
    recent_avg_demand = float(recent_7d["estimated_demand"].mean())
    recent_stockouts = int((recent_7d["stockout"] == 1).sum())

    if recent_avg_demand > 0:
        pct_change = ((avg_daily_forecast - recent_avg_demand) / recent_avg_demand) * 100.0
    else:
        pct_change = 0.0

    if pct_change >= 8.0:
        trend_direction = (
            f"Permintaan diprediksi **meningkat sekitar {pct_change:.1f}%** dibandingkan rata-rata "
            f"estimasi permintaan 7 hari terakhir ({recent_avg_demand:.1f} unit/hari menjadi "
            f"{avg_daily_forecast:.1f} unit/hari)."
        )
    elif pct_change <= -8.0:
        trend_direction = (
            f"Permintaan diprediksi **menurun sekitar {abs(pct_change):.1f}%** dibandingkan rata-rata "
            f"estimasi permintaan 7 hari terakhir ({recent_avg_demand:.1f} unit/hari menjadi "
            f"{avg_daily_forecast:.1f} unit/hari)."
        )
    else:
        trend_direction = (
            f"Permintaan diprediksi **relatif stabil ({pct_change:+.1f}%)** dibandingkan rata-rata "
            f"estimasi permintaan 7 hari terakhir ({recent_avg_demand:.1f} unit/hari vs "
            f"{avg_daily_forecast:.1f} unit/hari)."
        )

    # Tambahkan konteks aktivitas media sosial terbaru
    prev_7d = df_clean.iloc[-14:-7] if len(df_clean) >= 14 else df_clean.head(7)
    recent_views = float(recent_7d["views"].mean())
    prev_views = float(prev_7d["views"].mean())
    recent_clicks = float(recent_7d["product_clicks"].mean())
    prev_clicks = float(prev_7d["product_clicks"].mean())

    social_notes = []
    if prev_views > 0 and recent_views > prev_views * 1.15:
        social_notes.append("lonjakan *views* konten TikTok dalam 7 hari terakhir")
    if prev_clicks > 0 and recent_clicks > prev_clicks * 1.15:
        social_notes.append("peningkatan *product clicks* pada periode terakhir")

    if social_notes:
        trend_summary = (
            f"{trend_direction} Pola ini turut dipengaruhi oleh {' dan '.join(social_notes)}."
        )
    else:
        trend_summary = trend_direction

    if recent_stockouts > 0:
        stockout_note = (
            f"Terdapat **{recent_stockouts} hari stockout** dalam 7 hari terakhir. "
            "Penjualan aktual (`sales`) saat stok habis tercatat rendah/0 akibat keterbatasan stok, "
            "bukan karena hilangnya permintaan. Oleh karena itu, angka prediksi ini merepresentasikan "
            "**estimasi permintaan sebenarnya**, bukan sekadar penjualan aktual saat stockout."
        )
    else:
        stockout_note = (
            "Catatan: Prediksi ini menggambarkan **estimasi permintaan produk** berdasarkan "
            "aktivitas media sosial, ketertarikan produk, dan riwayat penjualan. Jika di dataset "
            "terdapat hari *stockout*, model mempertimbangkan sinyal `add_to_cart` dan `product_clicks` "
            "agar `sales = 0` saat stok habis tidak disamakan dengan permintaan nol."
        )

    return ForecastResult(
        forecast_df=forecast_df,
        total_demand_7d=total_demand_7d,
        avg_daily_forecast=avg_daily_forecast,
        recent_avg_sales=recent_avg_sales,
        recent_avg_demand=recent_avg_demand,
        trend_summary=trend_summary,
        stockout_note=stockout_note,
    )
