"""
Sikky Goods – Social Media-Driven Demand Forecasting and Stock Recommendation System

Aplikasi Streamlit berbasis Deep Learning (Multivariate LSTM) untuk membantu usaha kecil
menganalisis aktivitas media sosial (TikTok) dan data penjualan harian, memprediksi
permintaan produk 7 hari ke depan, serta menghitung rekomendasi stok mingguan.
"""

import hashlib
from pathlib import Path
from typing import Any, Dict, Tuple

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st

from models.lstm_model import (
    TrainingResult,
    get_lstm_explanation,
    train_and_evaluate_lstm,
)
from utils.forecasting import ForecastResult, forecast_next_7_days
from utils.preprocessing import (
    REQUIRED_COLUMNS,
    PreparedDataset,
    load_and_validate_csv,
    prepare_lstm_datasets,
)
from utils.stock_recommendation import calculate_stock_recommendation

BASE_DIR = Path(__file__).resolve().parent
SAMPLE_DATA_PATH = BASE_DIR / "data" / "sample_data.csv"

st.set_page_config(
    page_title="Sikky Goods - Demand Forecasting & Stock Recommendation",
    page_icon="📦",
    layout="wide",
)


def compute_source_signature(
    source_mode: str,
    file_bytes: bytes | None,
    lookback: int,
    epochs: int,
) -> str:
    """Membuat signature unik agar pelatihan hanya dijalankan ulang saat data/parameter berubah."""
    hasher = hashlib.md5()
    hasher.update(source_mode.encode("utf-8"))
    if file_bytes is not None:
        hasher.update(file_bytes)
    hasher.update(f"|lb={lookback}|ep={epochs}".encode("utf-8"))
    return hasher.hexdigest()


def run_pipeline(
    df_clean: pd.DataFrame,
    prep_info: Dict[str, Any],
    lookback: int,
    epochs: int,
) -> Tuple[PreparedDataset, TrainingResult, ForecastResult]:
    """Menjalankan preprocessing sequence, training LSTM, evaluasi, dan prediksi 7 hari."""
    prepared = prepare_lstm_datasets(
        df=df_clean,
        lookback=lookback,
        forecast_horizon=7,
        preprocessing_info=prep_info,
    )
    train_result = train_and_evaluate_lstm(
        prepared=prepared,
        epochs=epochs,
    )
    forecast_result = forecast_next_7_days(
        model=train_result.model,
        prepared=prepared,
    )
    return prepared, train_result, forecast_result


def render_social_media_chart(df: pd.DataFrame) -> plt.Figure:
    """Membuat grafik perkembangan views, likes, product clicks, dan sales menggunakan Matplotlib."""
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 6.5), sharex=True)

    # Panel 1: Popularitas konten (Views & Likes)
    color_views = "#1f77b4"
    color_likes = "#ff7f0e"
    ax1.plot(df["date"], df["views"], color=color_views, linewidth=1.8, label="Views")
    ax1.set_ylabel("Views", color=color_views, fontsize=10)
    ax1.tick_params(axis="y", labelcolor=color_views)
    ax1.grid(True, linestyle="--", alpha=0.35)
    ax1.set_title("Perkembangan Aktivitas Media Sosial vs Ketertarikan Produk", fontsize=12, fontweight="bold")

    ax1_twin = ax1.twinx()
    ax1_twin.plot(
        df["date"],
        df["likes"],
        color=color_likes,
        linewidth=1.5,
        linestyle="--",
        label="Likes",
    )
    ax1_twin.set_ylabel("Likes", color=color_likes, fontsize=10)
    ax1_twin.tick_params(axis="y", labelcolor=color_likes)

    lines_1, labels_1 = ax1.get_legend_handles_labels()
    lines_2, labels_2 = ax1_twin.get_legend_handles_labels()
    ax1.legend(lines_1 + lines_2, labels_1 + labels_2, loc="upper left", frameon=True)

    # Panel 2: Ketertarikan produk & Penjualan (Product Clicks, Add to Cart, Sales)
    ax2.plot(df["date"], df["product_clicks"], color="#2ca02c", linewidth=1.8, label="Product Clicks")
    ax2.plot(df["date"], df["add_to_cart"], color="#9467bd", linewidth=1.5, linestyle=":", label="Add to Cart")
    ax2.plot(df["date"], df["sales"], color="#d62728", linewidth=1.6, alpha=0.85, label="Sales (Aktual)")
    ax2.set_ylabel("Jumlah (Unit / Interaksi)", fontsize=10)
    ax2.set_xlabel("Tanggal", fontsize=10)
    ax2.grid(True, linestyle="--", alpha=0.35)
    ax2.legend(loc="upper left", frameon=True)

    ax2.xaxis.set_major_formatter(mdates.DateFormatter("%Y-%m-%d"))
    fig.autofmt_xdate(rotation=30)
    fig.tight_layout()
    return fig


def render_loss_chart(history: Dict[str, list[float]]) -> plt.Figure:
    """Membuat grafik perbandingan Training Loss dan Validation Loss."""
    fig, ax = plt.subplots(figsize=(8, 3.6))
    epochs_axis = range(1, len(history.get("loss", [])) + 1)
    ax.plot(epochs_axis, history.get("loss", []), label="Training Loss (MSE)", linewidth=1.8)
    if "val_loss" in history:
        ax.plot(epochs_axis, history["val_loss"], label="Validation Loss (MSE)", linewidth=1.8, linestyle="--")
    ax.set_title("Kurva Pelatihan Model Multivariate LSTM", fontsize=11, fontweight="bold")
    ax.set_xlabel("Epoch")
    ax.set_ylabel("Loss (MSE Skala Ternormalisasi)")
    ax.grid(True, linestyle="--", alpha=0.35)
    ax.legend(loc="upper right")
    fig.tight_layout()
    return fig


def render_forecast_chart(df_clean: pd.DataFrame, forecast_df: pd.DataFrame) -> plt.Figure:
    """Membuat grafik perbandingan data historis terbaru dan prediksi permintaan 7 hari ke depan."""
    history_window = df_clean.tail(45).copy()

    fig, ax = plt.subplots(figsize=(10, 4.5))
    ax.plot(
        history_window["date"],
        history_window["sales"],
        color="#4c78a8",
        linewidth=1.8,
        label="Penjualan Aktual (Sales)",
    )
    ax.plot(
        history_window["date"],
        history_window["estimated_demand"],
        color="#72b7b2",
        linewidth=1.5,
        linestyle="--",
        label="Estimasi Permintaan Historis",
    )

    # Tandai hari stockout bila ada pada periode historis yang ditampilkan
    stockout_rows = history_window[history_window["stockout"] == 1]
    if not stockout_rows.empty:
        ax.scatter(
            stockout_rows["date"],
            stockout_rows["sales"],
            color="#e45756",
            s=55,
            zorder=5,
            label="Hari Stockout (Stok Habis)",
        )

    # Sambungkan titik terakhir estimasi permintaan ke prediksi hari pertama agar grafik kontinu
    bridge_dates = [history_window["date"].iloc[-1]] + list(forecast_df["date"])
    bridge_values = [history_window["estimated_demand"].iloc[-1]] + list(forecast_df["predicted_demand"])

    ax.plot(
        bridge_dates,
        bridge_values,
        color="#f58518",
        linewidth=2.3,
        marker="o",
        markersize=5,
        label="Prediksi Permintaan 7 Hari (LSTM)",
    )

    ax.axvline(
        x=history_window["date"].iloc[-1],
        color="gray",
        linestyle=":",
        linewidth=1.2,
        label="Batas Data Historis",
    )

    ax.set_title("Perbandingan Data Historis dan Prediksi Permintaan 7 Hari Ke Depan", fontsize=12, fontweight="bold")
    ax.set_xlabel("Tanggal")
    ax.set_ylabel("Jumlah Produk (Unit)")
    ax.grid(True, linestyle="--", alpha=0.35)
    ax.legend(loc="upper left", frameon=True)
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y-%m-%d"))
    fig.autofmt_xdate(rotation=30)
    fig.tight_layout()
    return fig


def main() -> None:
    st.title("Sikky Goods")
    st.subheader("Social Media-Driven Demand Forecasting and Stock Recommendation System")
    st.caption(
        "Sistem prediksi permintaan 7 hari berbasis Multivariate LSTM menggunakan data "
        "aktivitas TikTok dan penjualan harian (diunggah/disiapkan via CSV, tidak terhubung langsung ke API TikTok)."
    )

    # --- Sidebar: Pengaturan Input Data & Parameter ---
    with st.sidebar:
        st.header("Pengaturan Data & Model")

        data_source = st.radio(
            "Pilih Sumber Data",
            options=["Gunakan Sample Dataset", "Upload Dataset CSV"],
            index=0,
        )

        uploaded_file = None
        if data_source == "Upload Dataset CSV":
            uploaded_file = st.file_uploader(
                "Unggah file CSV harian",
                type=["csv"],
                help="File CSV harus memuat seluruh kolom wajib sesuai format.",
            )

        with st.expander("Format Kolom CSV Wajib"):
            st.markdown(
                "\n".join([f"- `{col}`" for col in REQUIRED_COLUMNS])
            )
            if SAMPLE_DATA_PATH.exists():
                st.download_button(
                    label="Unduh Contoh CSV",
                    data=SAMPLE_DATA_PATH.read_bytes(),
                    file_name="sample_data_sikky_goods.csv",
                    mime="text/csv",
                )

        st.divider()
        st.subheader("Parameter Pelatihan LSTM")
        lookback = st.slider(
            "Lookback Window (Hari)",
            min_value=7,
            max_value=21,
            value=14,
            step=1,
            help="Jumlah hari historis yang dibaca model untuk memprediksi 7 hari berikutnya.",
        )
        epochs = st.slider(
            "Maksimum Epochs",
            min_value=15,
            max_value=100,
            value=45,
            step=5,
            help="Pelatihan dilengkapi EarlyStopping agar berhenti otomatis saat validation loss konvergen.",
        )

        st.divider()
        st.subheader("Parameter Stok")
        safety_stock = st.number_input(
            "Safety Stock (Unit)",
            min_value=0,
            max_value=1000,
            value=20,
            step=5,
            help="Stok pengaman tambahan untuk mengantisipasi lonjakan permintaan atau keterlambatan produksi.",
        )

        retrain_clicked = st.button("Latih Ulang Model & Prediksi", type="primary", width="stretch")

    # --- Muat dan Validasi Data ---
    is_sample = data_source == "Gunakan Sample Dataset"

    if is_sample:
        if not SAMPLE_DATA_PATH.exists():
            st.error(f"File sample dataset tidak ditemukan di: {SAMPLE_DATA_PATH}")
            st.stop()
        source_bytes = SAMPLE_DATA_PATH.read_bytes()
        raw_source: Any = SAMPLE_DATA_PATH
        st.info(
            "**Informasi Data Contoh (Sample Dataset):** Data yang sedang digunakan merupakan **data sintetis "
            "untuk keperluan demonstrasi dan akademik**, bukan data transaksi bisnis maupun analitik TikTok yang sebenarnya. "
            "Aplikasi ini tidak terhubung secara langsung dengan TikTok."
        )
    else:
        if uploaded_file is None:
            st.info("Silakan unggah file CSV pada panel sebelah kiri, atau pilih **Gunakan Sample Dataset** untuk mencoba aplikasi.")
            st.stop()
        source_bytes = uploaded_file.getvalue()
        uploaded_file.seek(0)
        raw_source = uploaded_file
        st.caption("Sumber data: File CSV yang diunggah manual (tidak terhubung langsung ke API TikTok).")

    try:
        df_clean, prep_info = load_and_validate_csv(raw_source)
    except ValueError as err:
        st.error(f"Terjadi kesalahan pada format dataset CSV: {err}")
        st.stop()

    # --- Jalankan / Cache Pipeline Training & Forecasting di Session State ---
    signature = compute_source_signature(data_source, source_bytes, lookback, epochs)
    need_run = (
        retrain_clicked
        or "pipeline_signature" not in st.session_state
        or st.session_state["pipeline_signature"] != signature
    )

    if need_run:
        with st.spinner("Memproses data, melatih Multivariate LSTM, dan menghitung prediksi 7 hari..."):
            try:
                prepared, train_result, forecast_result = run_pipeline(
                    df_clean=df_clean,
                    prep_info=prep_info,
                    lookback=lookback,
                    epochs=epochs,
                )
            except ValueError as err:
                st.error(f"Data belum mencukupi untuk pemodelan LSTM: {err}")
                st.stop()

            st.session_state["pipeline_signature"] = signature
            st.session_state["prepared"] = prepared
            st.session_state["train_result"] = train_result
            st.session_state["forecast_result"] = forecast_result

    prepared: PreparedDataset = st.session_state["prepared"]
    train_result: TrainingResult = st.session_state["train_result"]
    forecast_result: ForecastResult = st.session_state["forecast_result"]

    # Peringatan global jika dataset terlalu kecil
    if prepared.is_small_dataset:
        st.warning(
            f"**Peringatan Ukuran Dataset:** Dataset hanya berisi {len(prepared.df_clean)} hari "
            f"({prepared.preprocessing_info['train_sequences']} sequence training). "
            "Jumlah ini tergolong kecil untuk pelatihan model Deep Learning yang bermakna, sehingga "
            "model tidak dapat diklaim memiliki akurasi tinggi. Gunakan hasil prediksi sebagai referensi awal."
        )

    # Hitung rekomendasi stok secara real-time mengikuti parameter safety_stock
    available_stock = float(prepared.df_clean["stock"].iloc[-1])
    rec_result = calculate_stock_recommendation(
        forecast_demand_7d=forecast_result.total_demand_7d,
        available_stock=available_stock,
        safety_stock=int(safety_stock),
    )

    # --- Dashboard 4 Bagian Utama ---
    tab_overview, tab_social, tab_forecast, tab_stock = st.tabs(
        [
            "A. Overview",
            "B. Social Media Analysis",
            "C. Demand Forecasting & Evaluasi",
            "D. Stock Recommendation",
        ]
    )

    # ==========================================================
    # A. OVERVIEW
    # ==========================================================
    with tab_overview:
        st.header("A. Ringkasan Bisnis & Dataset")

        total_sales = int(round(prepared.df_clean["sales"].sum()))
        total_views = int(round(prepared.df_clean["views"].sum()))
        total_clicks = int(round(prepared.df_clean["product_clicks"].sum()))
        current_stock = int(round(available_stock))

        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Total Penjualan Historis", f"{total_sales:,} unit")
        col2.metric("Total Views TikTok", f"{total_views:,}")
        col3.metric("Total Product Clicks", f"{total_clicks:,}")
        col4.metric("Stok Tersedia Saat Ini", f"{current_stock:,} unit")

        st.subheader("Ringkasan Kondisi Permintaan")
        info = prepared.preprocessing_info
        avg_sales = float(prepared.df_clean["sales"].mean())
        avg_est_demand = float(prepared.df_clean["estimated_demand"].mean())
        stockout_days = info["stockout_days"]

        summary_col1, summary_col2 = st.columns(2)
        with summary_col1:
            st.markdown(
                f"""
                - **Rentang Tanggal:** `{info['start_date']}` s.d. `{info['end_date']}` ({info['valid_rows']} hari)
                - **Rata-rata Penjualan Harian:** {avg_sales:.1f} unit/hari
                - **Rata-rata Estimasi Permintaan Harian:** {avg_est_demand:.1f} unit/hari
                - **Jumlah Hari Stockout (Stok Habis):** {stockout_days} hari
                """
            )
        with summary_col2:
            st.markdown(
                f"""
                - **Missing Values Ditangani:** {info['missing_values_imputed']} nilai
                - **Tanggal Duplikat Digabung:** {info['duplicate_dates_merged']} baris
                - **Pembagian Kronologis Sequence:** Train = {info['train_sequences']}, Val = {info['val_sequences']}, Test = {info['test_sequences']}
                - **Rekomendasi Produksi Minggu Ini:** **{rec_result.recommended_production} unit**
                """
            )

        if stockout_days > 0:
            st.info(
                f"Terdeteksi **{stockout_days} hari stockout** dalam data historis. Pada hari-hari tersebut, "
                "nilai `sales = 0` tidak diartikan sebagai permintaan nol; sistem menggunakan `add_to_cart` "
                "dan `product_clicks` untuk mengestimasi permintaan laten saat stok habis."
            )

        st.subheader("Pratinjau Data (10 Hari Terakhir)")
        preview_cols = [
            "date",
            "views",
            "likes",
            "comments",
            "shares",
            "product_clicks",
            "add_to_cart",
            "sales",
            "estimated_demand",
            "stock",
            "stockout",
        ]
        st.dataframe(
            prepared.df_clean[preview_cols].tail(10).assign(
                date=lambda d: d["date"].dt.strftime("%Y-%m-%d")
            ),
            width="stretch",
            hide_index=True,
        )

    # ==========================================================
    # B. SOCIAL MEDIA ANALYSIS
    # ==========================================================
    with tab_social:
        st.header("B. Analisis Aktivitas Media Sosial & Ketertarikan Produk")
        st.write(
            "Grafik berikut membandingkan popularitas konten TikTok (`views`, `likes`) "
            "dengan ketertarikan terhadap produk (`product_clicks`, `add_to_cart`) serta penjualan aktual (`sales`)."
        )

        fig_social = render_social_media_chart(prepared.df_clean)
        st.pyplot(fig_social)
        plt.close(fig_social)

        df_s = prepared.df_clean
        ctr = (df_s["product_clicks"].sum() / max(1.0, df_s["views"].sum())) * 100.0
        atc_rate = (df_s["add_to_cart"].sum() / max(1.0, df_s["product_clicks"].sum())) * 100.0
        corr_views_clicks = df_s["views"].corr(df_s["product_clicks"])
        corr_clicks_demand = df_s["product_clicks"].corr(df_s["estimated_demand"])

        st.subheader("Ringkasan Perbandingan Popularitas vs Ketertarikan Produk")
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Click-Through Rate (Clicks/Views)", f"{ctr:.2f}%")
        c2.metric("Add-to-Cart Rate (Cart/Clicks)", f"{atc_rate:.1f}%")
        c3.metric(
            "Korelasi Views -> Clicks",
            f"{corr_views_clicks:.2f}" if not np.isnan(corr_views_clicks) else "N/A",
        )
        c4.metric(
            "Korelasi Clicks -> Demand",
            f"{corr_clicks_demand:.2f}" if not np.isnan(corr_clicks_demand) else "N/A",
        )

        if not np.isnan(corr_views_clicks) and corr_views_clicks >= 0.5:
            st.success(
                "Popularitas konten (`views`) memiliki hubungan positif yang cukup kuat dengan "
                "`product_clicks`. Kenaikan penayangan konten cenderung diikuti oleh meningkatnya minat pengunjung terhadap produk."
            )
        else:
            st.info(
                "Hubungan langsung antara `views` dan `product_clicks` pada hari yang sama tergolong moderat/lemah, "
                "yang dapat disebabkan oleh efek jeda waktu (lag antar hari) atau perbedaan kualitas konten dalam mendorong klik produk."
            )

    # ==========================================================
    # C. DEMAND FORECASTING & EVALUASI
    # ==========================================================
    with tab_forecast:
        st.header("C. Prediksi Permintaan 7 Hari & Evaluasi Model")

        with st.expander("Penjelasan Arsitektur Multivariate LSTM & Alasan Pemilihannya", expanded=False):
            st.markdown(get_lstm_explanation())

        st.subheader("1. Evaluasi Model (Test Set Kronologis)")
        metrics = train_result.metrics
        eval_df = pd.DataFrame(
            [
                {
                    "Metode": "Multivariate LSTM",
                    "MAE (Unit/Hari)": round(metrics["lstm_mae"], 2),
                    "RMSE (Unit/Hari)": round(metrics["lstm_rmse"], 2),
                },
                {
                    "Metode": "Baseline Sederhana (Rata-rata Penjualan 7 Hari Sebelumnya)",
                    "MAE (Unit/Hari)": round(metrics["baseline_mae"], 2),
                    "RMSE (Unit/Hari)": round(metrics["baseline_rmse"], 2),
                },
            ]
        )

        m_col1, m_col2, m_col3 = st.columns([1.4, 1, 1])
        with m_col1:
            st.dataframe(eval_df, width="stretch", hide_index=True)
        with m_col2:
            delta_mae = metrics["baseline_mae"] - metrics["lstm_mae"]
            st.metric(
                "MAE Multivariate LSTM",
                f"{metrics['lstm_mae']:.2f} unit",
                delta=f"{delta_mae:+.2f} vs baseline",
            )
        with m_col3:
            delta_rmse = metrics["baseline_rmse"] - metrics["lstm_rmse"]
            st.metric(
                "RMSE Multivariate LSTM",
                f"{metrics['lstm_rmse']:.2f} unit",
                delta=f"{delta_rmse:+.2f} vs baseline",
            )

        st.caption(
            f"Pelatihan berhenti pada epoch ke-{train_result.epochs_run}. "
            "Catatan: Nilai MAE dan RMSE sangat bergantung pada kualitas, jumlah, serta karakteristik dataset yang digunakan."
        )

        with st.expander("Lihat Kurva Training vs Validation Loss"):
            fig_loss = render_loss_chart(train_result.history)
            st.pyplot(fig_loss)
            plt.close(fig_loss)

        st.divider()
        st.subheader("2. Hasil Prediksi Permintaan 7 Hari Berikutnya")

        f_col1, f_col2 = st.columns(2)
        f_col1.metric("Total Estimasi Permintaan 7 Hari", f"{forecast_result.total_demand_7d:.1f} unit")
        f_col2.metric("Rata-rata Permintaan Harian (Prediksi)", f"{forecast_result.avg_daily_forecast:.1f} unit/hari")

        fig_forecast = render_forecast_chart(prepared.df_clean, forecast_result.forecast_df)
        st.pyplot(fig_forecast)
        plt.close(fig_forecast)

        st.markdown("**Tabel Prediksi Permintaan Harian (7 Hari Ke Depan)**")
        display_forecast_df = forecast_result.forecast_df.copy()
        display_forecast_df["date"] = display_forecast_df["date"].dt.strftime("%Y-%m-%d")
        display_forecast_df = display_forecast_df.rename(
            columns={
                "date": "Tanggal",
                "day_index": "Urutan Hari",
                "predicted_demand": "Estimasi Permintaan (Unit)",
                "predicted_demand_int": "Pembulatan (Unit)",
            }
        )
        st.dataframe(display_forecast_df, width="stretch", hide_index=True)

        st.markdown("**Analisis Perubahan Permintaan:**")
        st.write(forecast_result.trend_summary)
        st.info(forecast_result.stockout_note)

    # ==========================================================
    # D. STOCK RECOMMENDATION
    # ==========================================================
    with tab_stock:
        st.header("D. Stock Recommendation Engine")
        st.write(
            "Komponen ini menghitung jumlah produk yang perlu disiapkan atau diproduksi "
            "untuk minggu berikutnya berdasarkan hasil prediksi permintaan LSTM, stok tersedia, "
            "serta parameter *safety stock*."
        )

        st.latex(
            r"\text{Recommended Production} = \text{Forecast Demand} + \text{Safety Stock} - \text{Available Stock}"
        )
        st.caption("Jika hasil perhitungan bernilai negatif, maka rekomendasi produksi ditetapkan menjadi 0 unit.")

        s_col1, s_col2, s_col3, s_col4 = st.columns(4)
        s_col1.metric("Prediksi Permintaan (7 Hari)", f"{rec_result.forecast_demand} unit")
        s_col2.metric("Safety Stock", f"{rec_result.safety_stock} unit")
        s_col3.metric("Stok Tersedia (Available)", f"{rec_result.available_stock} unit")
        s_col4.metric(
            "Rekomendasi Produksi Mingguan",
            f"{rec_result.recommended_production} unit",
        )

        if rec_result.is_stock_insufficient_for_demand and rec_result.warning_message:
            st.error(rec_result.warning_message)
        elif rec_result.is_stock_insufficient_with_safety and rec_result.warning_message:
            st.warning(rec_result.warning_message)
        else:
            st.success("Stok saat ini mencukupi untuk memenuhi estimasi permintaan mingguan dan safety stock.")

        st.subheader("Ringkasan Perhitungan")
        calc_df = pd.DataFrame(
            [
                {"Komponen": "1. Forecast Demand (7 Hari)", "Nilai (Unit)": rec_result.forecast_demand},
                {"Komponen": "2. Safety Stock (Pengaman)", "Nilai (Unit)": rec_result.safety_stock},
                {
                    "Komponen": "Total Kebutuhan Stok (1 + 2)",
                    "Nilai (Unit)": rec_result.forecast_demand + rec_result.safety_stock,
                },
                {"Komponen": "3. Available Stock (Stok Tersedia)", "Nilai (Unit)": rec_result.available_stock},
                {
                    "Komponen": "Recommended Production (max(0, 1 + 2 - 3))",
                    "Nilai (Unit)": rec_result.recommended_production,
                },
            ]
        )
        st.dataframe(calc_df, width="stretch", hide_index=True)

        st.markdown("**Penjelasan Rekomendasi:**")
        st.write(rec_result.explanation)


if __name__ == "__main__":
    main()
