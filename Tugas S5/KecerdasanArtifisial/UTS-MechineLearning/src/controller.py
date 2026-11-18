"""
Modul Controller Sistem Kendali Lampu Pintar
Smart Room Lighting System - UTS Kecerdasan Artifisial

Memisahkan logika kendali operasional (Finite State Machine, Timer, Double Clap, Sensor Pintu)
dari inferensi model Machine Learning.
"""

from typing import Dict, Any, Optional

class SmartLightingController:
    """
    Sistem kendali logika lampu ruangan otomatis.
    
    Aturan Operasional:
    - Lampu OFF:
        * Deteksi objek pintu (jarak <= 5 cm) -> Lampu ON.
        * Double clap -> Lampu ON.
        * Suara biasa (prediksi ML) -> Lampu TETAP OFF (tidak boleh menyalakan lampu).
    - Lampu ON:
        * Prediksi ML 'Aktivitas Dalam' -> Reset timer aktivitas.
        * Prediksi ML 'Gangguan Luar'   -> Timer TIDAK di-reset (diabaikan).
        * Prediksi ML 'Tidak Ada Aktivitas' -> Timer berjalan terus.
        * Double clap -> Lampu OFF (manual toggle).
        * Timer melebihi batas (15 detik simulasi / 15 menit operasional) -> Lampu MATI otomatis.
    """

    def __init__(self, mode: str = "simulasi"):
        """
        Inisialisasi controller.
        :param mode: 'simulasi' (timeout 15 detik) atau 'operasional' (timeout 900 detik / 15 menit).
        """
        self.mode = mode.lower()
        if self.mode == "operasional":
            self.timeout_limit = 15.0 * 60.0  # 15 menit = 900 detik
            self.mode_label = "Operasional (15 Menit / 900 Detik)"
        else:
            self.timeout_limit = 15.0         # 15 detik untuk demonstrasi/simulasi
            self.mode_label = "Simulasi (15 Detik)"

        self.lamp_on: bool = False
        self.last_activity_time: Optional[float] = None
        
        # Konfigurasi Sensor Pintu (HC-SR04)
        self.door_distance_limit_cm: float = 5.0
        
        # Konfigurasi Deteksi Dua Tepukan (Double Clap)
        # Parameter berbasis waktu (detik) dan ambang batas sinyal
        self.clap_threshold: float = 80.0
        self.min_clap_interval: float = 0.18   # 180 ms
        self.max_clap_interval: float = 0.80   # 800 ms
        self.last_first_clap_time: Optional[float] = None

    def trigger_door_sensor(self, distance_cm: float, current_time: float) -> Dict[str, Any]:
        """
        Menangani masukan sensor jarak ultrasonik pintu.
        """
        is_object_detected = (0 < distance_cm <= self.door_distance_limit_cm)
        action_taken = False
        reason = ""

        if not self.lamp_on:
            if is_object_detected:
                self.lamp_on = True
                self.last_activity_time = current_time
                action_taken = True
                reason = f"Pintu mendeteksi objek melintas ({distance_cm:.1f} cm <= {self.door_distance_limit_cm} cm). Lampu DINYALAKAN."
            else:
                reason = f"Objek di luar jangkauan ({distance_cm:.1f} cm). Lampu tetap OFF."
        else:
            if is_object_detected:
                reason = f"Objek terdeteksi ({distance_cm:.1f} cm), namun lampu sudah dalam keadaan ON."
            else:
                reason = f"Lampu sudah ON. Pembacaan sensor pintu ({distance_cm:.1f} cm)."

        return {
            "source": "SENSOR_PINTU_ULTRASONIK",
            "distance_cm": distance_cm,
            "object_detected": is_object_detected,
            "lamp_state": "ON" if self.lamp_on else "OFF",
            "action_taken": action_taken,
            "reason": reason
        }

    def trigger_sound_clap(self, amplitude: float, current_time: float) -> Dict[str, Any]:
        """
        Menangani deteksi tepukan tangan / double clap berdasarkan amplitudo dan jeda waktu.
        """
        action_taken = False
        reason = ""

        if amplitude >= self.clap_threshold:
            if self.last_first_clap_time is None:
                # Tepukan pertama tercatat
                self.last_first_clap_time = current_time
                reason = f"Tepukan pertama terdeteksi (Amplitudo: {amplitude:.1f}). Menunggu tepukan kedua..."
            else:
                interval = current_time - self.last_first_clap_time
                if self.min_clap_interval <= interval <= self.max_clap_interval:
                    # Pola double clap valid terdeteksi -> ubah status lampu
                    old_state = self.lamp_on
                    self.lamp_on = not self.lamp_on
                    action_taken = True
                    self.last_first_clap_time = None
                    
                    if self.lamp_on:
                        self.last_activity_time = current_time
                        reason = f"DUA TEPUKAN VALID terdeteksi (interval {interval*1000:.0f} ms). Lampu DINYALAKAN."
                    else:
                        self.last_activity_time = None
                        reason = f"DUA TEPUKAN VALID terdeteksi (interval {interval*1000:.0f} ms). Lampu DIMATIKAN."
                elif interval > self.max_clap_interval:
                    # Interval terlalu lama, dianggap sebagai tepukan pertama baru
                    self.last_first_clap_time = current_time
                    reason = f"Jeda antar-tepukan terlalu lama ({interval:.2f} s > {self.max_clap_interval} s). Direset sebagai tepukan pertama."
                else:
                    # Interval terlalu cepat (< min_interval), diabaikan sebagai debouncing/noise
                    reason = f"Jeda terlalu cepat ({interval*1000:.0f} ms < {self.min_clap_interval*1000} ms). Diabaikan."
        else:
            # Periksa jika timeout tepukan pertama telah terlewati
            if self.last_first_clap_time is not None:
                if (current_time - self.last_first_clap_time) > self.max_clap_interval:
                    self.last_first_clap_time = None
            reason = f"Amplitudo suara ({amplitude:.1f}) di bawah ambang tepukan ({self.clap_threshold})."

        return {
            "source": "DETEKSI_DOUBLE_CLAP",
            "amplitude": amplitude,
            "lamp_state": "ON" if self.lamp_on else "OFF",
            "action_taken": action_taken,
            "reason": reason
        }

    def process_ml_prediction(self, prediction: str, current_time: float) -> Dict[str, Any]:
        """
        Menangani hasil klasifikasi suara dari model Machine Learning.
        """
        action_taken = False
        reason = ""

        if not self.lamp_on:
            # Aturan: Suara biasa TIDAK BOLEH menyalakan lampu
            reason = f"Hasil ML: '{prediction}'. Sesuai aturan, suara biasa TIDAK DAPAT menyalakan lampu (Lampu tetap OFF)."
        else:
            # Lampu sedang ON
            if prediction == "Aktivitas Dalam":
                self.last_activity_time = current_time
                action_taken = True
                reason = "Hasil ML: 'Aktivitas Dalam'. Timer keheningan BERHASIL DI-RESET kembali ke 0."
            elif prediction == "Gangguan Luar":
                action_taken = False
                reason = "Hasil ML: 'Gangguan Luar'. Sesuai aturan, gangguan suara luar TIDAK MERESET timer (Timer tetap berjalan)."
            elif prediction == "Tidak Ada Aktivitas":
                action_taken = False
                reason = "Hasil ML: 'Tidak Ada Aktivitas'. Tidak ada reset timer (Timer tetap berjalan)."
            else:
                reason = f"Prediksi '{prediction}' tidak dikenali."

        return {
            "source": "MACHINE_LEARNING_PREDICTION",
            "prediction": prediction,
            "lamp_state": "ON" if self.lamp_on else "OFF",
            "action_taken": action_taken,
            "reason": reason
        }

    def update_timer(self, current_time: float) -> Dict[str, Any]:
        """
        Memperbarui status waktu keheningan ketika lampu sedang ON.
        Jika batas waktu tercapai, lampu akan dimatikan otomatis.
        """
        if not self.lamp_on:
            return {
                "lamp_state": "OFF",
                "timer_active": False,
                "elapsed_time": 0.0,
                "remaining_time": 0.0,
                "timeout_triggered": False,
                "reason": "Lampu OFF: Timer tidak aktif."
            }

        if self.last_activity_time is None:
            self.last_activity_time = current_time

        elapsed = current_time - self.last_activity_time
        remaining = max(0.0, self.timeout_limit - elapsed)
        timeout_triggered = False
        reason = f"Timer aktif: berjalan {elapsed:.1f} s / batas {self.timeout_limit:.1f} s (sisa {remaining:.1f} s)."

        if elapsed >= self.timeout_limit:
            self.lamp_on = False
            self.last_activity_time = None
            timeout_triggered = True
            reason = f"BATAS WAKTU KEHENINGAN TERCAPAI ({elapsed:.1f} s >= {self.timeout_limit:.1f} s). Lampu DIMATIKAN OTOMATIS."

        return {
            "lamp_state": "ON" if self.lamp_on else "OFF",
            "timer_active": self.lamp_on,
            "elapsed_time": elapsed,
            "remaining_time": remaining,
            "timeout_triggered": timeout_triggered,
            "reason": reason
        }

    def get_status(self, current_time: Optional[float] = None) -> Dict[str, Any]:
        """
        Mengembalikan status saat ini dari sistem kendali.
        """
        elapsed = 0.0
        remaining = 0.0
        if self.lamp_on and self.last_activity_time is not None and current_time is not None:
            elapsed = current_time - self.last_activity_time
            remaining = max(0.0, self.timeout_limit - elapsed)

        return {
            "lamp_state": "ON" if self.lamp_on else "OFF",
            "mode": self.mode_label,
            "timeout_limit_seconds": self.timeout_limit,
            "timer_active": self.lamp_on,
            "elapsed_seconds": elapsed,
            "remaining_seconds": remaining
        }
