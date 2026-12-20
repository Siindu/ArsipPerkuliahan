"""
Model Multivariate LSTM (Long Short-Term Memory) untuk Sikky Goods.

Menggunakan arsitektur LSTM sederhana berbasis TensorFlow/Keras untuk mempelajari
hubungan historis antara aktivitas media sosial (TikTok), interaksi produk,
penjualan, stok, serta status stockout guna memprediksi permintaan 7 hari ke depan.
"""

from dataclasses import dataclass
from typing import Dict, List

import numpy as np
import tensorflow as tf
from sklearn.metrics import mean_absolute_error, mean_squared_error
from tensorflow.keras import Sequential
from tensorflow.keras.callbacks import EarlyStopping
from tensorflow.keras.layers import Dense, Dropout, Input, LSTM
from tensorflow.keras.optimizers import Adam

from utils.preprocessing import PreparedDataset


@dataclass
class TrainingResult:
    """Menyimpan model terlatih, riwayat training, serta metrik evaluasi LSTM vs Baseline."""

    model: tf.keras.Model
    history: Dict[str, List[float]]
    metrics: Dict[str, float]
    epochs_run: int


def build_multivariate_lstm(
    lookback: int,
    num_features: int,
    forecast_horizon: int = 7,
    learning_rate: float = 0.001,
) -> tf.keras.Model:
    """
    Membangun arsitektur Multivariate LSTM yang ringkas dan sesuai untuk dataset harian UMKM.

    Struktur layer:
    - Input: (lookback, num_features)
    - LSTM(32): menangkap pola urutan temporal lintas hari dari banyak fitur sekaligus
    - Dropout(0.2): mencegah overfitting pada dataset berukuran kecil-menengah
    - Dense(16, relu): memetakan representasi fitur temporal ke ruang non-linear
    - Dense(forecast_horizon): menghasilkan estimasi numerik permintaan 7 hari ke depan
    """
    model = Sequential(
        [
            Input(shape=(lookback, num_features)),
            LSTM(32, return_sequences=False),
            Dropout(0.2),
            Dense(16, activation="relu"),
            Dense(forecast_horizon, activation="linear"),
        ]
    )
    model.compile(
        optimizer=Adam(learning_rate=learning_rate),
        loss="mse",
        metrics=["mae"],
    )
    return model


def train_and_evaluate_lstm(
    prepared: PreparedDataset,
    epochs: int = 50,
    batch_size: int = 16,
    seed: int = 42,
) -> TrainingResult:
    """
    Melatih model Multivariate LSTM secara kronologis dan mengevaluasinya pada test set.

    Evaluasi menggunakan MAE dan RMSE serta dibandingkan langsung terhadap baseline
    sederhana (rata-rata penjualan historis periode sebelumnya).
    """
    # Tetapkan seed agar hasil pelatihan lebih konsisten dan dapat direproduksi
    tf.keras.utils.set_random_seed(seed)
    np.random.seed(seed)

    num_features = prepared.X_train.shape[2]
    model = build_multivariate_lstm(
        lookback=prepared.lookback,
        num_features=num_features,
        forecast_horizon=prepared.forecast_horizon,
    )

    effective_batch = min(batch_size, max(1, len(prepared.X_train)))

    early_stopping = EarlyStopping(
        monitor="val_loss",
        patience=10,
        restore_best_weights=True,
    )

    fit_history = model.fit(
        prepared.X_train,
        prepared.y_train,
        validation_data=(prepared.X_val, prepared.y_val),
        epochs=epochs,
        batch_size=effective_batch,
        callbacks=[early_stopping],
        verbose=0,
        shuffle=False,  # Jaga urutan data latih tetap sesuai alur waktu
    )

    # Prediksi pada test set dan kembalikan ke skala unit permintaan asli
    y_pred_scaled = model.predict(prepared.X_test, verbose=0)
    y_pred_flat = prepared.target_scaler.inverse_transform(
        y_pred_scaled.reshape(-1, 1)
    ).reshape(y_pred_scaled.shape)
    # Permintaan produk tidak boleh bernilai negatif
    y_pred_raw = np.clip(y_pred_flat, 0.0, None)

    y_true_flat = prepared.y_test_raw.flatten()
    y_pred_eval = y_pred_raw.flatten()
    baseline_eval = np.clip(prepared.baseline_test_raw.flatten(), 0.0, None)

    lstm_mae = float(mean_absolute_error(y_true_flat, y_pred_eval))
    lstm_rmse = float(np.sqrt(mean_squared_error(y_true_flat, y_pred_eval)))

    baseline_mae = float(mean_absolute_error(y_true_flat, baseline_eval))
    baseline_rmse = float(np.sqrt(mean_squared_error(y_true_flat, baseline_eval)))

    history_dict = {
        key: [float(v) for v in values]
        for key, values in fit_history.history.items()
    }

    metrics = {
        "lstm_mae": lstm_mae,
        "lstm_rmse": lstm_rmse,
        "baseline_mae": baseline_mae,
        "baseline_rmse": baseline_rmse,
    }

    return TrainingResult(
        model=model,
        history=history_dict,
        metrics=metrics,
        epochs_run=len(history_dict.get("loss", [])),
    )


def get_lstm_explanation() -> str:
    """Mengembalikan penjelasan ringkas mengenai cara kerja dan alasan pemilihan Multivariate LSTM."""
    return (
        "**Cara Kerja Multivariate LSTM:**\n"
        "Long Short-Term Memory (LSTM) adalah varian Recurrent Neural Network (RNN) yang memiliki "
        "*memory cell* dan tiga gerbang pengendali (*forget gate*, *input gate*, dan *output gate*). "
        "Mekanisme ini memungkinkan model mengingat pola penting dari beberapa hari sebelumnya "
        "(misalnya lonjakan *views* TikTok yang baru berdampak pada pembelian 1–3 hari kemudian) "
        "sekaligus menyaring fluktuasi harian yang kurang relevan.\n\n"
        "**Alasan Pemilihan:**\n"
        "Permintaan produk usaha kecil yang dipromosikan di media sosial tidak hanya bergantung pada "
        "penjualan kemarin, tetapi juga dipengaruhi oleh interaksi konten (`views`, `likes`, `comments`, `shares`), "
        "minat belanja (`product_clicks`, `add_to_cart`), serta kondisi ketersediaan barang (`stock`, `stockout`). "
        "Dengan pendekatan **Multivariate LSTM**, seluruh sinyal tersebut diproses bersama dalam satu urutan waktu "
        "untuk memprediksi permintaan 7 hari berikutnya."
    )
