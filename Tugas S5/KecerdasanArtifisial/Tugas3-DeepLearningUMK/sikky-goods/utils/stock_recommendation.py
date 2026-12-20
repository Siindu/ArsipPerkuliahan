"""
Stock Recommendation Engine untuk Sikky Goods.

Menghitung rekomendasi jumlah produksi mingguan berdasarkan:
    Recommended Production = Forecast Demand + Safety Stock - Available Stock

Apabila hasil perhitungan negatif, rekomendasi produksi ditetapkan menjadi 0.
"""

from dataclasses import dataclass
import math


@dataclass
class StockRecommendationResult:
    """Hasil perhitungan rekomendasi stok mingguan beserta status kecukupan stok."""

    forecast_demand: int
    available_stock: int
    safety_stock: int
    raw_recommendation: int
    recommended_production: int
    is_stock_insufficient_for_demand: bool
    is_stock_insufficient_with_safety: bool
    warning_message: str | None
    explanation: str


def calculate_stock_recommendation(
    forecast_demand_7d: float,
    available_stock: float,
    safety_stock: int,
) -> StockRecommendationResult:
    """
    Menghitung jumlah produksi mingguan yang direkomendasikan.

    Parameters
    ----------
    forecast_demand_7d : float
        Total prediksi permintaan produk selama 7 hari ke depan.
    available_stock : float
        Jumlah stok produk yang tersedia saat ini.
    safety_stock : int
        Jumlah stok pengaman yang ditetapkan pengguna.
    """
    # Bulatkan permintaan ke atas agar kebutuhan stok tetap aman bagi usaha kecil
    forecast_units = max(0, int(math.ceil(forecast_demand_7d)))
    available_units = max(0, int(round(available_stock)))
    safety_units = max(0, int(safety_stock))

    # Rumus inti: Recommended Production = Forecast Demand + Safety Stock - Available Stock
    raw_rec = forecast_units + safety_units - available_units
    recommended_production = max(0, raw_rec)

    insufficient_for_demand = available_units < forecast_units
    insufficient_with_safety = available_units < (forecast_units + safety_units)

    if insufficient_for_demand:
        shortage = forecast_units - available_units
        warning_message = (
            f"Peringatan: Stok saat ini ({available_units} unit) TIDAK MENCUKUPI untuk memenuhi "
            f"estimasi permintaan 7 hari ke depan ({forecast_units} unit). "
            f"Terdapat potensi kekurangan minimal {shortage} unit sebelum memperhitungkan safety stock."
        )
    elif insufficient_with_safety:
        warning_message = (
            f"Perhatian: Stok saat ini ({available_units} unit) dapat memenuhi estimasi permintaan "
            f"({forecast_units} unit), tetapi masih di bawah batas aman setelah ditambah safety stock "
            f"({forecast_units + safety_units} unit)."
        )
    else:
        warning_message = None

    if recommended_production > 0:
        explanation = (
            f"Untuk memenuhi estimasi permintaan mingguan sebesar **{forecast_units} unit** "
            f"dan menjaga cadangan pengaman (**safety stock**) sebesar **{safety_units} unit**, "
            f"total kebutuhan stok adalah **{forecast_units + safety_units} unit**. "
            f"Karena stok tersedia saat ini berjumlah **{available_units} unit**, usaha disarankan "
            f"memproduksi atau menyiapkan tambahan **{recommended_production} unit** pada minggu ini."
        )
    else:
        surplus = available_units - (forecast_units + safety_units)
        explanation = (
            f"Stok tersedia saat ini (**{available_units} unit**) sudah mencukupi untuk menutup "
            f"estimasi permintaan mingguan (**{forecast_units} unit**) beserta safety stock "
            f"(**{safety_units} unit**), dengan kelebihan stok sekitar **{surplus} unit**. "
            f"Oleh karena hasil perhitungan bernilai negatif ({raw_rec}), rekomendasi produksi ditetapkan menjadi **0 unit**."
        )

    return StockRecommendationResult(
        forecast_demand=forecast_units,
        available_stock=available_units,
        safety_stock=safety_units,
        raw_recommendation=raw_rec,
        recommended_production=recommended_production,
        is_stock_insufficient_for_demand=insufficient_for_demand,
        is_stock_insufficient_with_safety=insufficient_with_safety,
        warning_message=warning_message,
        explanation=explanation,
    )
