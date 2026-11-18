"""
Skrip Simulator Terpadu Sistem Smart Room Lighting
Smart Room Lighting System - UTS Kecerdasan Artifisial

Mengintegrasikan inferensi Model Decision Tree dengan Logika Kendali Sistem (Controller),
serta menguji seluruh skenario aturan operasional.
"""

import os
import sys
import pickle
import pandas as pd
from typing import Dict, Any

# Menentukan direktori proyek secara absolut independen dari direktori kerja terminal
SRC_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(SRC_DIR)
MODEL_PATH = os.path.join(BASE_DIR, "models", "decision_tree_model.pkl")

if SRC_DIR not in sys.path:
    sys.path.append(SRC_DIR)

from controller import SmartLightingController

def load_ml_model(model_path: str):
    """Memuat bundle model Decision Tree yang telah dilatih dari folder models/."""
    if not os.path.exists(model_path):
        raise FileNotFoundError(
            f"Model file tidak ditemukan pada: {model_path}.\n"
            "Harap jalankan train_model.py terlebih dahulu untuk menghasilkan model."
        )
    with open(model_path, "rb") as f:
        bundle = pickle.load(f)
    return bundle

def predict_audio_event(model_bundle: dict, rms_dalam: str, rms_luar: str, frek_dalam: str) -> str:
    """Melakukan inferensi kelas suara menggunakan model Decision Tree."""
    mapping = model_bundle["mapping"]
    feature_cols = model_bundle["feature_cols"]
    clf = model_bundle["model"]
    
    input_dict = {
        "Frekuensi_Aktivitas_Dalam": mapping[frek_dalam],
        "RMS_Luar": mapping[rms_luar],
        "RMS_Dalam": mapping[rms_dalam]
    }
    input_df = pd.DataFrame([input_dict])[feature_cols]
    pred = clf.predict(input_df)[0]
    return str(pred)

def print_separator(char="=", length=80):
    print(char * length)

def log_event(step_name: str, waktu_s: float, status_lampu: str, status_timer: str, aksi_alasan: str, prediksi_ml: str = "-"):
    print(f"\n[{step_name}] (Waktu Simulasi: {waktu_s:.1f}s)")
    print(f"  |-- Status Lampu       : [{status_lampu}]")
    if prediksi_ml != "-":
        print(f"  |-- Prediksi ML        : [{prediksi_ml}]")
    print(f"  |-- Status Timer       : {status_timer}")
    print(f"  |-- Keterangan / Alasan: {aksi_alasan}")

def run_simulation():
    print_separator("=")
    print("SIMULASI PENGUJIAN SISTEM KENDALI LAMPU PINTAR BERBASIS IOT & DECISION TREE")
    print("UTS Kecerdasan Artifisial - Semester Ganjil 2026/2027")
    print_separator("=")

    # 1. Memuat Model ML dari direktori models/
    bundle = load_ml_model(MODEL_PATH)
    print(f"[STATUS] Model Decision Tree berhasil dimuat dari: {MODEL_PATH}")
    print(f"         Fitur : {bundle['feature_cols']}")
    print(f"         Kelas : {list(bundle['classes'])}")

    # 2. Inisialisasi Controller (Mode Simulasi 15 Detik)
    ctrl = SmartLightingController(mode="simulasi")
    sim_time = 0.0
    print(f"[STATUS] Controller diinisialisasi dalam mode: {ctrl.mode_label}\n")

    print_separator("-")
    print("MEMULAI PENGUJIAN SKENARIO SISTEM")
    print_separator("-")

    # =========================================================================
    # SKENARIO 1: Lampu OFF & Ada Suara Percakapan Biasa (Aktivitas Dalam)
    # Aturan: Suara biasa TIDAK BOLEH menyalakan lampu saat lampu OFF.
    # =========================================================================
    sim_time = 1.0
    suara_pred = predict_audio_event(bundle, rms_dalam="Tinggi", rms_luar="Rendah", frek_dalam="Tinggi")
    res_s1 = ctrl.process_ml_prediction(suara_pred, current_time=sim_time)
    log_event(
        step_name="SKENARIO 1: Suara Percakapan Muncul Saat Lampu OFF",
        waktu_s=sim_time,
        status_lampu=ctrl.get_status(sim_time)["lamp_state"],
        status_timer="Tidak Aktif (Lampu OFF)",
        aksi_alasan=res_s1["reason"],
        prediksi_ml=suara_pred
    )
    assert ctrl.lamp_on == False, "ASSERTION FAILED: Suara biasa tidak boleh menyalakan lampu saat OFF!"

    # =========================================================================
    # SKENARIO 2: Seseorang Masuk Melalui Pintu (Sensor Ultrasonik)
    # Aturan: Deteksi objek melintas (jarak <= 5 cm) -> Lampu DINYALAKAN (ON).
    # =========================================================================
    sim_time = 3.0
    res_s2 = ctrl.trigger_door_sensor(distance_cm=3.2, current_time=sim_time)
    st = ctrl.get_status(sim_time)
    log_event(
        step_name="SKENARIO 2: Seseorang Melintasi Pintu Masuk (Jarak 3.2 cm)",
        waktu_s=sim_time,
        status_lampu=st["lamp_state"],
        status_timer=f"Aktif (Sisa waktu: {st['remaining_seconds']:.1f}s)",
        aksi_alasan=res_s2["reason"]
    )
    assert ctrl.lamp_on == True, "ASSERTION FAILED: Objek melintas harus menyalakan lampu!"

    # =========================================================================
    # SKENARIO 3: Waktu Berjalan 6 Detik, Terjadi Kebisingan Kendaraan di Luar
    # Aturan: Prediksi 'Gangguan Luar' TIDAK BOLEH mereset timer.
    # =========================================================================
    sim_time = 9.0  # 6 detik sejak lampu ON di t=3.0s
    ctrl.update_timer(sim_time)
    suara_pred_luar = predict_audio_event(bundle, rms_dalam="Rendah", rms_luar="Tinggi", frek_dalam="Rendah")
    res_s3 = ctrl.process_ml_prediction(suara_pred_luar, current_time=sim_time)
    st = ctrl.get_status(sim_time)
    log_event(
        step_name="SKENARIO 3: Deru Kendaraan / Bising Koridor Luar Ruangan",
        waktu_s=sim_time,
        status_lampu=st["lamp_state"],
        status_timer=f"Aktif (Berjalan: {st['elapsed_seconds']:.1f}s, Sisa: {st['remaining_seconds']:.1f}s)",
        aksi_alasan=res_s3["reason"],
        prediksi_ml=suara_pred_luar
    )
    assert abs(st["elapsed_seconds"] - 6.0) < 1e-3, "ASSERTION FAILED: Gangguan Luar tidak boleh mereset timer!"

    # =========================================================================
    # SKENARIO 4: Waktu Berjalan 12 Detik, Penghuni Berbicara di Dalam Kamar
    # Aturan: Prediksi 'Aktivitas Dalam' HARUS mereset timer keheningan.
    # =========================================================================
    sim_time = 15.0  # 12 detik sejak lampu ON
    ctrl.update_timer(sim_time)
    suara_pred_dalam = predict_audio_event(bundle, rms_dalam="Tinggi", rms_luar="Rendah", frek_dalam="Tinggi")
    res_s4 = ctrl.process_ml_prediction(suara_pred_dalam, current_time=sim_time)
    st = ctrl.get_status(sim_time)
    log_event(
        step_name="SKENARIO 4: Penghuni Beraktivitas / Berbicara di Dalam Ruangan",
        waktu_s=sim_time,
        status_lampu=st["lamp_state"],
        status_timer=f"Aktif (Berhasil di-reset ke 0s, Sisa: {st['remaining_seconds']:.1f}s)",
        aksi_alasan=res_s4["reason"],
        prediksi_ml=suara_pred_dalam
    )
    assert abs(st["elapsed_seconds"] - 0.0) < 1e-3, "ASSERTION FAILED: Aktivitas Dalam harus mereset timer!"

    # =========================================================================
    # SKENARIO 5: Keheningan Total Berkelanjutan Hingga Melebihi Batas 15 Detik
    # Aturan: Jika tidak ada Aktivitas Dalam selama 15 detik -> Lampu MATI otomatis.
    # =========================================================================
    # Berjalan 10 detik tanpa suara dalam
    sim_time = 25.0  # +10s sejak reset terakhir di t=15.0s
    suara_hening = predict_audio_event(bundle, rms_dalam="Rendah", rms_luar="Rendah", frek_dalam="Rendah")
    ctrl.process_ml_prediction(suara_hening, current_time=sim_time)
    ctrl.update_timer(sim_time)
    st = ctrl.get_status(sim_time)
    log_event(
        step_name="SKENARIO 5A: Ruangan Sunyi Selama 10 Detik",
        waktu_s=sim_time,
        status_lampu=st["lamp_state"],
        status_timer=f"Aktif (Berjalan: {st['elapsed_seconds']:.1f}s, Sisa: {st['remaining_seconds']:.1f}s)",
        aksi_alasan="Kondisi sunyi, timer terus berjalan.",
        prediksi_ml=suara_hening
    )
    assert ctrl.lamp_on == True, "ASSERTION FAILED: Lampu seharusnya belum mati pada 10 detik!"

    # Waktu mencapai +16 detik sejak reset terakhir (t = 31.0s, melebihi timeout 15s)
    sim_time = 31.0
    res_timeout = ctrl.update_timer(sim_time)
    st = ctrl.get_status(sim_time)
    log_event(
        step_name="SKENARIO 5B: Keheningan Mencapai Batas Waktu (16 Detik > 15 Detik)",
        waktu_s=sim_time,
        status_lampu=st["lamp_state"],
        status_timer="Tidak Aktif (Lampu telah mati)",
        aksi_alasan=res_timeout["reason"]
    )
    assert ctrl.lamp_on == False, "ASSERTION FAILED: Lampu harus mati otomatis setelah batas keheningan terlewati!"

    # =========================================================================
    # SKENARIO 6: Perintah Manual Double Clap untuk Menyalakan Lampu
    # Aturan: Pola 2 tepukan beruntun (180ms - 800ms) saat OFF -> Lampu ON.
    # =========================================================================
    sim_time = 35.00
    r_c1 = ctrl.trigger_sound_clap(amplitude=95.0, current_time=sim_time)
    sim_time = 35.35  # jeda 350 ms
    r_c2 = ctrl.trigger_sound_clap(amplitude=92.0, current_time=sim_time)
    st = ctrl.get_status(sim_time)
    log_event(
        step_name="SKENARIO 6: Double Clap Terdeteksi Saat Lampu OFF",
        waktu_s=sim_time,
        status_lampu=st["lamp_state"],
        status_timer=f"Aktif (Sisa: {st['remaining_seconds']:.1f}s)",
        aksi_alasan=f"{r_c1['reason']} -> {r_c2['reason']}"
    )
    assert ctrl.lamp_on == True, "ASSERTION FAILED: Double clap saat OFF harus menyalakan lampu!"

    # =========================================================================
    # SKENARIO 7: Perintah Manual Double Clap untuk Mematikan Lampu
    # Aturan: Pola 2 tepukan beruntun saat ON -> Lampu OFF.
    # =========================================================================
    sim_time = 40.00
    r_c3 = ctrl.trigger_sound_clap(amplitude=90.0, current_time=sim_time)
    sim_time = 40.40  # jeda 400 ms
    r_c4 = ctrl.trigger_sound_clap(amplitude=94.0, current_time=sim_time)
    st = ctrl.get_status(sim_time)
    log_event(
        step_name="SKENARIO 7: Double Clap Terdeteksi Saat Lampu ON",
        waktu_s=sim_time,
        status_lampu=st["lamp_state"],
        status_timer="Tidak Aktif (Lampu telah dimatikan manual)",
        aksi_alasan=f"{r_c3['reason']} -> {r_c4['reason']}"
    )
    assert ctrl.lamp_on == False, "ASSERTION FAILED: Double clap saat ON harus mematikan lampu!"

    # =========================================================================
    # SKENARIO 8: Demonstrasi Konfigurasi Mode Operasional Nyata (15 Menit / 900 Detik)
    # =========================================================================
    print_separator("-")
    print("VERIFIKASI KONFIGURASI MODE OPERASIONAL NYATA (15 MENIT)")
    print_separator("-")
    ctrl_op = SmartLightingController(mode="operasional")
    t_op = 0.0
    # Pintu menyala
    ctrl_op.trigger_door_sensor(distance_cm=4.0, current_time=t_op)
    st_op_start = ctrl_op.get_status(t_op)
    print(f"[Mode Operasional] Lampu ON saat t=0s. Batas waktu keheningan: {st_op_start['timeout_limit_seconds']:.0f} detik (15 Menit).")
    
    # Menit ke-10 (600s): Gangguan Luar
    t_op = 600.0
    ctrl_op.update_timer(t_op)
    ctrl_op.process_ml_prediction("Gangguan Luar", current_time=t_op)
    st_op_mid = ctrl_op.get_status(t_op)
    print(f"[Mode Operasional] Menit ke-10 (600s): Terjadi Gangguan Luar. Sisa waktu timer: {st_op_mid['remaining_seconds']:.0f} detik (Timer tidak ter-reset).")
    
    # Menit ke-14 (840s): Aktivitas Dalam
    t_op = 840.0
    ctrl_op.update_timer(t_op)
    ctrl_op.process_ml_prediction("Aktivitas Dalam", current_time=t_op)
    st_op_reset = ctrl_op.get_status(t_op)
    print(f"[Mode Operasional] Menit ke-14 (840s): Terjadi Aktivitas Dalam. Timer berhasil di-reset kembali ke {st_op_reset['remaining_seconds']:.0f} detik.")
    
    # Menit ke-29.5 (1750s -> 910 detik setelah reset terakhir)
    t_op = 840.0 + 905.0  # 905 detik hening setelah reset
    res_op_timeout = ctrl_op.update_timer(t_op)
    print(f"[Mode Operasional] 905 detik (15.08 menit) hening setelah aktivitas terakhir: {res_op_timeout['reason']}")
    print(f"[Mode Operasional] Status akhir Lampu: {ctrl_op.get_status(t_op)['lamp_state']}")
    assert ctrl_op.lamp_on == False, "ASSERTION FAILED: Pada mode operasional, lampu harus mati setelah 15 menit hening!"

    print_separator("=")
    print("[HASIL PENGUJIAN]: SELURUH SKENARIO BERHASIL MEMENUHI ATURAN OPERASIONAL DENGAN SEMPURNA!")
    print_separator("=")

if __name__ == "__main__":
    run_simulation()
