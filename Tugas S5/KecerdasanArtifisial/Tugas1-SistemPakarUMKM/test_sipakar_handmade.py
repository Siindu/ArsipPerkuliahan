"""
test_sipakar_handmade.py
Pengujian Unit untuk SIPAKAR-HANDMADE

Pengujian mencakup:
  1. Semua 30 aturan dapat dievaluasi.
  2. Forward Chaining menemukan diagnosis yang sesuai.
  3. Backward Chaining membuktikan diagnosis yang sesuai.
  4. Kedua metode menghasilkan diagnosis dan aturan aktif yang konsisten.
  5. F13 = None tidak mengaktifkan aturan yang membutuhkan F13 = True/False.
  6. Sistem menangani kondisi tanpa diagnosis dengan benar.
  7. Skor diagnosis dihitung dengan benar.
  8. Peringkat yang sama ditampilkan dengan benar (dense ranking).
  9. Input yang tidak valid ditolak.
 10. F19 = Tidak tetap diproses sesuai basis pengetahuan.

Skenario uji:
  - Skenario A : Semua fakta = True  (semua kondisi "Tidak" tidak terpenuhi)
  - Skenario B : Semua fakta = False, F13 = False
  - Skenario C : Campuran yang dirancang memicu diagnosis tertentu
  - Skenario D : F13 = None (Belum diketahui)
  - Skenario E : Tidak ada diagnosis (semua jawaban menguntungkan)
  - Skenario F : Peringkat sama
  - Skenario G : F19 = Tidak, F17 = True untuk memicu R30
"""

import unittest

from sipakar_handmade import (
    BASIS_PENGETAHUAN,
    DIAGNOSIS_INFO,
    URUTAN_DIAGNOSIS,
    PERTANYAAN,
    evaluasi_aturan,
    forward_chaining,
    backward_chaining,
    backward_chaining_satu,
    hitung_peringkat,
    uji_konsistensi,
    konversi_jawaban,
    buat_rekomendasi_kondisional,
)


# =============================================================================
# HELPER — Pembuat Fakta Dasar
# =============================================================================

def buat_fakta(semua=True, override=None):
    """
    Membuat dict fakta dengan nilai default yang sama untuk semua fakta.

    Args:
        semua    : True / False — nilai default semua fakta
        override : dict kode_fakta -> nilai untuk menimpa nilai default

    Returns:
        dict kode_fakta -> nilai
    """
    fakta = {}
    for p in PERTANYAAN:
        kode = p["kode"]
        if kode == "F13":
            # F13 defaultnya mengikuti nilai semua (True -> True, False -> False)
            fakta[kode] = semua
        else:
            fakta[kode] = semua

    if override:
        fakta.update(override)

    return fakta


# =============================================================================
# TEST CLASS 1 — Struktur Basis Pengetahuan
# =============================================================================

class TestStrukturBasisPengetahuan(unittest.TestCase):
    """Memverifikasi struktur dan kelengkapan basis pengetahuan."""

    def test_jumlah_aturan_tepat_30(self):
        """Harus ada tepat 30 aturan dalam basis pengetahuan."""
        self.assertEqual(len(BASIS_PENGETAHUAN), 30)

    def test_kode_aturan_unik(self):
        """Setiap kode aturan harus unik."""
        kode_list = [a["kode"] for a in BASIS_PENGETAHUAN]
        self.assertEqual(len(kode_list), len(set(kode_list)),
                         "Terdapat duplikat kode aturan.")

    def test_kode_aturan_r01_sampai_r30(self):
        """Kode aturan harus R01 hingga R30."""
        kode_set = {a["kode"] for a in BASIS_PENGETAHUAN}
        for i in range(1, 31):
            self.assertIn(f"R{i:02d}", kode_set,
                          f"Aturan R{i:02d} tidak ditemukan.")

    def test_setiap_aturan_punya_lima_field(self):
        """Setiap aturan harus memiliki field kode, kondisi, dan diagnosis."""
        for a in BASIS_PENGETAHUAN:
            self.assertIn("kode", a)
            self.assertIn("kondisi", a)
            self.assertIn("diagnosis", a)

    def test_aturan_menggunakan_fakta_terdaftar(self):
        """Semua fakta dalam kondisi aturan harus terdaftar di PERTANYAAN."""
        kode_fakta_valid = {p["kode"] for p in PERTANYAAN}
        for a in BASIS_PENGETAHUAN:
            for kode_fakta, _ in a["kondisi"]:
                self.assertIn(kode_fakta, kode_fakta_valid,
                              f"Fakta {kode_fakta} di {a['kode']} tidak terdaftar.")

    def test_setiap_diagnosis_memiliki_lima_aturan(self):
        """Setiap diagnosis harus memiliki tepat 5 aturan pendukung."""
        hitungan = {}
        for a in BASIS_PENGETAHUAN:
            d = a["diagnosis"]
            hitungan[d] = hitungan.get(d, 0) + 1

        for kode_diag in URUTAN_DIAGNOSIS:
            self.assertEqual(
                hitungan.get(kode_diag, 0), 5,
                f"{kode_diag} memiliki {hitungan.get(kode_diag, 0)} aturan, bukan 5."
            )

    def test_jumlah_fakta_tepat_20(self):
        """Harus ada tepat 20 fakta dalam PERTANYAAN."""
        self.assertEqual(len(PERTANYAAN), 20)

    def test_kode_fakta_f01_sampai_f20(self):
        """Kode fakta harus F01 hingga F20."""
        kode_set = {p["kode"] for p in PERTANYAAN}
        for i in range(1, 21):
            self.assertIn(f"F{i:02d}", kode_set,
                          f"Fakta F{i:02d} tidak ditemukan.")

    def test_f13_memiliki_tiga_pilihan(self):
        """F13 harus memiliki tiga pilihan: Ya, Tidak, Belum diketahui."""
        for p in PERTANYAAN:
            if p["kode"] == "F13":
                self.assertIn("Belum diketahui", p["pilihan"])
                self.assertEqual(len(p["pilihan"]), 3)
                return
        self.fail("F13 tidak ditemukan dalam PERTANYAAN.")

    def test_fakta_lain_dua_pilihan(self):
        """Semua fakta selain F13 harus memiliki dua pilihan: Ya dan Tidak."""
        for p in PERTANYAAN:
            if p["kode"] != "F13":
                self.assertEqual(len(p["pilihan"]), 2,
                                 f"{p['kode']} memiliki bukan 2 pilihan.")


# =============================================================================
# TEST CLASS 2 — Evaluasi Aturan
# =============================================================================

class TestEvaluasiAturan(unittest.TestCase):
    """Memverifikasi logika evaluasi kondisi aturan."""

    def test_aturan_aktif_jika_semua_kondisi_terpenuhi(self):
        """Aturan harus aktif jika semua kondisi fakta cocok."""
        aturan = {"kondisi": [("F01", False), ("F03", False)], "diagnosis": "D01"}
        fakta  = {"F01": False, "F03": False}
        self.assertTrue(evaluasi_aturan(aturan, fakta))

    def test_aturan_tidak_aktif_jika_satu_kondisi_gagal(self):
        """Aturan tidak aktif jika minimal satu kondisi tidak cocok."""
        aturan = {"kondisi": [("F01", False), ("F03", False)], "diagnosis": "D01"}
        fakta  = {"F01": True, "F03": False}
        self.assertFalse(evaluasi_aturan(aturan, fakta))

    def test_f13_none_tidak_memenuhi_kondisi_false(self):
        """
        F13 = None (Belum diketahui) tidak boleh memenuhi kondisi yang
        membutuhkan F13 = False.
        """
        aturan = {"kondisi": [("F11", False), ("F13", False)], "diagnosis": "D04"}
        fakta  = {"F11": False, "F13": None}
        self.assertFalse(evaluasi_aturan(aturan, fakta))

    def test_f13_none_tidak_memenuhi_kondisi_true(self):
        """
        F13 = None (Belum diketahui) tidak boleh memenuhi kondisi yang
        membutuhkan F13 = True.
        """
        # Walaupun tidak ada aturan yang membutuhkan F13=True,
        # logikanya tetap harus konsisten.
        aturan = {"kondisi": [("F13", True)], "diagnosis": "D04"}
        fakta  = {"F13": None}
        self.assertFalse(evaluasi_aturan(aturan, fakta))

    def test_kondisi_ya_terpenuhi(self):
        """Kondisi True terpenuhi jika fakta = True."""
        aturan = {"kondisi": [("F14", True)], "diagnosis": "D05"}
        fakta  = {"F14": True}
        self.assertTrue(evaluasi_aturan(aturan, fakta))

    def test_kondisi_tidak_terpenuhi_jika_fakta_ya(self):
        """Kondisi False tidak terpenuhi jika fakta = True."""
        aturan = {"kondisi": [("F14", False)], "diagnosis": "D05"}
        fakta  = {"F14": True}
        self.assertFalse(evaluasi_aturan(aturan, fakta))


# =============================================================================
# TEST CLASS 3 — Forward Chaining
# =============================================================================

class TestForwardChaining(unittest.TestCase):
    """Memverifikasi Forward Chaining pada berbagai skenario."""

    def test_skenario_a_semua_ya_tidak_ada_diagnosis(self):
        """
        Skenario A: Semua jawaban = Ya.
        Tidak ada aturan yang terpenuhi (semua aturan membutuhkan kondisi Tidak).
        Khusus R05 membutuhkan F01=Ya + F02=Tidak + F04=Tidak, namun F02=Ya.
        Khusus R24/R25 membutuhkan F14=Ya + kondisi Tidak lainnya, namun semua Tidak.
        Khusus R30 membutuhkan F17=Ya + kondisi Tidak lainnya, namun F19=Ya/F20=Ya.
        -> Tidak ada diagnosis.
        """
        fakta = buat_fakta(semua=True)
        hasil = forward_chaining(fakta)
        self.assertEqual(len(hasil["diagnosis"]), 0,
                         "Seharusnya tidak ada diagnosis jika semua Ya.")
        self.assertEqual(len(hasil["aturan_aktif"]), 0)

    def test_skenario_b_semua_tidak_menghasilkan_semua_diagnosis(self):
        """
        Skenario B: Semua jawaban = Tidak (termasuk F13 = False).
        Semua aturan yang kondisinya murni Tidak harus aktif.
        R05 tidak aktif (butuh F01=Ya).
        R24, R25 tidak aktif (butuh F14=Ya).
        R30 tidak aktif (butuh F17=Ya).
        Semua 6 diagnosis harus ditemukan.
        """
        fakta = buat_fakta(semua=False)
        hasil = forward_chaining(fakta)

        # Semua 6 diagnosis harus ada
        for d in URUTAN_DIAGNOSIS:
            self.assertIn(d, hasil["diagnosis"],
                          f"{d} seharusnya ditemukan pada skenario semua Tidak.")

    def test_skenario_b_skor_maksimal_d01(self):
        """
        Skenario B semua Tidak: D01 harus mendapat skor 4.
        R01, R02, R03, R04 aktif (semua kondisinya Tidak).
        R05 tidak aktif (butuh F01=Ya).
        """
        fakta = buat_fakta(semua=False)
        hasil = forward_chaining(fakta)
        skor_d01 = hasil["diagnosis"]["D01"]["skor"]
        self.assertEqual(skor_d01, 4,
                         f"Skor D01 seharusnya 4, bukan {skor_d01}.")
        self.assertIn("R01", hasil["diagnosis"]["D01"]["aturan"])
        self.assertIn("R02", hasil["diagnosis"]["D01"]["aturan"])
        self.assertIn("R03", hasil["diagnosis"]["D01"]["aturan"])
        self.assertIn("R04", hasil["diagnosis"]["D01"]["aturan"])
        self.assertNotIn("R05", hasil["diagnosis"]["D01"]["aturan"])

    def test_skenario_c_diagnosis_d01_terpilih(self):
        """
        Skenario C: Memicu D01 melalui R05 (F02=Tidak, F01=Ya, F04=Tidak).
        """
        fakta = buat_fakta(semua=True, override={
            "F01": True,
            "F02": False,
            "F04": False,
        })
        hasil = forward_chaining(fakta)
        self.assertIn("D01", hasil["diagnosis"])
        self.assertIn("R05", hasil["diagnosis"]["D01"]["aturan"])

    def test_skenario_d_f13_none_tidak_aktifkan_r17_r18(self):
        """
        Skenario D: F13 = None (Belum diketahui).
        R17 (F11=Tidak, F13=Tidak) dan R18 (F12=Tidak, F13=Tidak)
        TIDAK boleh aktif karena F13 = None bukan False.
        """
        fakta = buat_fakta(semua=False, override={"F13": None})
        hasil = forward_chaining(fakta)

        aturan_aktif = hasil["aturan_aktif"]
        self.assertNotIn("R17", aturan_aktif,
                         "R17 tidak boleh aktif jika F13 = None.")
        self.assertNotIn("R18", aturan_aktif,
                         "R18 tidak boleh aktif jika F13 = None.")

    def test_skenario_e_tidak_ada_diagnosis(self):
        """
        Skenario E: Jawaban dirancang agar tidak ada diagnosis.
        Semua kondisi Tidak tidak dipenuhi (semua fakta=Ya kecuali
        yang perlu untuk menghindari aturan khusus).
        """
        # Semua Ya -> tidak ada aturan "IF X=Tidak" yang terpenuhi
        fakta = buat_fakta(semua=True)
        hasil = forward_chaining(fakta)
        self.assertEqual(len(hasil["diagnosis"]), 0)
        self.assertEqual(len(hasil["aturan_aktif"]), 0)

    def test_skenario_g_r30_aktif(self):
        """
        Skenario G: R30 (F17=Ya, F19=Tidak, F20=Tidak) harus aktif.
        """
        fakta = buat_fakta(semua=True, override={
            "F17": True,
            "F19": False,
            "F20": False,
        })
        hasil = forward_chaining(fakta)
        self.assertIn("D06", hasil["diagnosis"])
        self.assertIn("R30", hasil["diagnosis"]["D06"]["aturan"])

    def test_f19_tidak_diproses_sesuai_basis_pengetahuan(self):
        """
        F19 = Tidak harus diproses sesuai basis pengetahuan.
        R29: F17=Tidak, F19=Tidak -> D06
        R30: F17=Ya,   F19=Tidak, F20=Tidak -> D06
        """
        # R29 harus aktif
        fakta_r29 = buat_fakta(semua=True, override={"F17": False, "F19": False})
        hasil_r29 = forward_chaining(fakta_r29)
        self.assertIn("R29", hasil_r29.get("aturan_aktif", []))

        # R30 harus aktif
        fakta_r30 = buat_fakta(semua=True, override={
            "F17": True, "F19": False, "F20": False
        })
        hasil_r30 = forward_chaining(fakta_r30)
        self.assertIn("R30", hasil_r30.get("aturan_aktif", []))

    def test_semua_30_aturan_dapat_dievaluasi(self):
        """
        Semua 30 aturan harus dapat dievaluasi tanpa error.
        Gunakan fakta semua False (F13=False) untuk memastikan evaluasi berjalan.
        """
        fakta = buat_fakta(semua=False)
        for aturan in BASIS_PENGETAHUAN:
            try:
                hasil = evaluasi_aturan(aturan, fakta)
                self.assertIsInstance(hasil, bool)
            except Exception as e:
                self.fail(f"Evaluasi {aturan['kode']} gagal dengan error: {e}")


# =============================================================================
# TEST CLASS 4 — Backward Chaining
# =============================================================================

class TestBackwardChaining(unittest.TestCase):
    """Memverifikasi Backward Chaining pada berbagai skenario."""

    def test_bc_skenario_b_semua_tidak_membuktikan_semua_diagnosis(self):
        """
        Skenario B (semua Tidak, F13=False):
        Backward Chaining harus membuktikan semua 6 diagnosis.
        """
        fakta = buat_fakta(semua=False)
        hasil = backward_chaining(fakta, target="semua")
        for d in URUTAN_DIAGNOSIS:
            self.assertIn(d, hasil["diagnosis"],
                          f"BC seharusnya membuktikan {d}.")

    def test_bc_skenario_a_semua_ya_tidak_ada_diagnosis(self):
        """
        Skenario A (semua Ya):
        Backward Chaining tidak boleh membuktikan diagnosis apapun.
        """
        fakta = buat_fakta(semua=True)
        hasil = backward_chaining(fakta, target="semua")
        self.assertEqual(len(hasil["diagnosis"]), 0)

    def test_bc_target_tunggal_d01(self):
        """
        Backward Chaining target tunggal D01.
        Dengan F01=Tidak, F03=Tidak -> R01 harus terbukti.
        """
        fakta = buat_fakta(semua=True, override={"F01": False, "F03": False})
        hasil = backward_chaining_satu("D01", fakta)
        self.assertTrue(hasil["terbukti"])
        self.assertIn("R01", hasil["aturan"])

    def test_bc_f13_none_tidak_aktifkan_r17_r18(self):
        """
        Backward Chaining: F13 = None tidak boleh membuktikan R17 dan R18.
        """
        fakta = buat_fakta(semua=False, override={"F13": None})
        hasil = backward_chaining_satu("D04", fakta)

        aturan_terbukti = hasil["aturan"]
        self.assertNotIn("R17", aturan_terbukti,
                         "R17 tidak boleh aktif jika F13 = None.")
        self.assertNotIn("R18", aturan_terbukti,
                         "R18 tidak boleh aktif jika F13 = None.")

    def test_bc_satu_diagnosis_tidak_terbukti(self):
        """
        Backward Chaining target D01 tidak terbukti jika semua fakta = Ya.
        """
        fakta = buat_fakta(semua=True)
        hasil = backward_chaining_satu("D01", fakta)
        self.assertFalse(hasil["terbukti"])
        self.assertEqual(hasil["skor"], 0)
        self.assertEqual(hasil["aturan"], [])

    def test_bc_detail_aturan_berisi_semua_kondisi(self):
        """
        Detail penelusuran BC harus mencakup semua kondisi setiap aturan.
        """
        fakta = buat_fakta(semua=False)
        hasil = backward_chaining_satu("D01", fakta)
        self.assertEqual(len(hasil["detail_aturan"]), 5,
                         "D01 harus memiliki 5 aturan untuk ditelusuri.")

        for detail in hasil["detail_aturan"]:
            self.assertIn("kode", detail)
            self.assertIn("kondisi_detail", detail)
            self.assertIn("terbukti", detail)

    def test_bc_r24_r25_membutuhkan_f14_ya(self):
        """
        R24 (F14=Ya, F15=Tidak, F03=Tidak) dan R25 (F14=Ya, F16=Tidak, F03=Tidak)
        hanya aktif jika F14=Ya.
        """
        # Aktif
        fakta_aktif = buat_fakta(semua=True, override={
            "F14": True, "F15": False, "F03": False, "F16": False
        })
        hasil_aktif = backward_chaining_satu("D05", fakta_aktif)
        self.assertIn("R24", hasil_aktif["aturan"])
        self.assertIn("R25", hasil_aktif["aturan"])

        # Tidak aktif jika F14=Tidak
        fakta_nonaktif = buat_fakta(semua=True, override={
            "F14": False, "F15": False, "F03": False
        })
        hasil_nonaktif = backward_chaining_satu("D05", fakta_nonaktif)
        self.assertNotIn("R24", hasil_nonaktif["aturan"])
        self.assertNotIn("R25", hasil_nonaktif["aturan"])


# =============================================================================
# TEST CLASS 5 — Konsistensi FC dan BC
# =============================================================================

class TestKonsistensiMetode(unittest.TestCase):
    """Memverifikasi bahwa FC dan BC menghasilkan hasil yang sama."""

    def _periksa_konsistensi(self, fakta, nama_skenario):
        hasil_fc  = forward_chaining(fakta)
        hasil_bc  = backward_chaining(fakta, target="semua")
        hasil_uji = uji_konsistensi(hasil_fc, hasil_bc)

        self.assertTrue(
            hasil_uji["konsisten"],
            f"[{nama_skenario}] FC dan BC tidak konsisten: "
            f"{hasil_uji['perbedaan']}"
        )

    def test_konsistensi_skenario_a_semua_ya(self):
        self._periksa_konsistensi(buat_fakta(semua=True), "Skenario A - Semua Ya")

    def test_konsistensi_skenario_b_semua_tidak(self):
        self._periksa_konsistensi(buat_fakta(semua=False), "Skenario B - Semua Tidak")

    def test_konsistensi_skenario_d_f13_none(self):
        fakta = buat_fakta(semua=False, override={"F13": None})
        self._periksa_konsistensi(fakta, "Skenario D - F13 None")

    def test_konsistensi_skenario_g_r30(self):
        fakta = buat_fakta(semua=True, override={
            "F17": True, "F19": False, "F20": False
        })
        self._periksa_konsistensi(fakta, "Skenario G - R30 Aktif")

    def test_konsistensi_campuran_1(self):
        """Campuran fakta acak yang memicu beberapa diagnosis."""
        fakta = buat_fakta(semua=True, override={
            "F01": False, "F02": False, "F03": False, "F04": False,
            "F05": False, "F06": False,
        })
        self._periksa_konsistensi(fakta, "Campuran 1 - Promosi & Jangkauan Buruk")

    def test_konsistensi_campuran_2(self):
        """Campuran fakta yang memicu D04 dan D06."""
        fakta = buat_fakta(semua=True, override={
            "F11": False, "F12": False, "F13": False,
            "F17": False, "F18": False, "F19": False, "F20": False,
        })
        self._periksa_konsistensi(fakta, "Campuran 2 - Harga & Loyalitas")

    def test_konsistensi_campuran_3(self):
        """Campuran fakta yang memicu D03 dan D05."""
        fakta = buat_fakta(semua=True, override={
            "F07": False, "F08": False, "F09": False, "F10": False,
            "F14": False, "F15": False, "F16": False,
        })
        self._periksa_konsistensi(fakta, "Campuran 3 - Produk & Target Pasar")


# =============================================================================
# TEST CLASS 6 — Pemeringkatan
# =============================================================================

class TestPemeringkatan(unittest.TestCase):
    """Memverifikasi logika perhitungan skor dan peringkat."""

    def test_urutan_skor_tertinggi_pertama(self):
        """Diagnosis dengan skor tertinggi harus berada di posisi pertama."""
        diagnosis = {
            "D01": {"label": "L1", "skor": 3, "aturan": []},
            "D02": {"label": "L2", "skor": 5, "aturan": []},
            "D03": {"label": "L3", "skor": 1, "aturan": []},
        }
        hasil = hitung_peringkat(diagnosis)
        self.assertEqual(hasil[0]["kode"], "D02")
        self.assertEqual(hasil[1]["kode"], "D01")
        self.assertEqual(hasil[2]["kode"], "D03")

    def test_peringkat_sama_jika_skor_sama(self):
        """
        Dua diagnosis dengan skor sama harus mendapat peringkat yang sama.
        """
        diagnosis = {
            "D01": {"label": "L1", "skor": 3, "aturan": []},
            "D02": {"label": "L2", "skor": 3, "aturan": []},
            "D03": {"label": "L3", "skor": 5, "aturan": []},
        }
        hasil = hitung_peringkat(diagnosis)

        peringkat_map = {item["kode"]: item["peringkat"] for item in hasil}
        self.assertEqual(peringkat_map["D01"], peringkat_map["D02"],
                         "D01 dan D02 harus memiliki peringkat yang sama.")
        self.assertEqual(peringkat_map["D03"], 1)
        self.assertEqual(peringkat_map["D01"], 2)

    def test_tidak_ada_pemecah_seri_acak(self):
        """
        Dua diagnosis dengan skor sama harus selalu mendapat peringkat sama,
        bukan satu lebih tinggi dari yang lain secara tidak deterministik.
        """
        diagnosis = {
            "D04": {"label": "L4", "skor": 2, "aturan": []},
            "D05": {"label": "L5", "skor": 2, "aturan": []},
        }
        # Jalankan beberapa kali — harus selalu sama
        for _ in range(10):
            hasil = hitung_peringkat(diagnosis)
            peringkat_list = [item["peringkat"] for item in hasil]
            self.assertEqual(
                peringkat_list[0], peringkat_list[1],
                "Peringkat dua diagnosis berskor sama harus selalu sama."
            )

    def test_daftar_kosong_tidak_error(self):
        """hitung_peringkat dengan dict kosong harus mengembalikan list kosong."""
        hasil = hitung_peringkat({})
        self.assertEqual(hasil, [])

    def test_skor_dihitung_dari_jumlah_aturan_aktif(self):
        """
        Skor diagnosis harus sama dengan jumlah aturan yang aktif.
        Skenario B: D01 memiliki 4 aturan aktif (R01-R04), bukan R05.
        """
        fakta = buat_fakta(semua=False)
        hasil = forward_chaining(fakta)
        d01   = hasil["diagnosis"]["D01"]
        self.assertEqual(d01["skor"], len(d01["aturan"]),
                         "Skor harus sama dengan jumlah aturan aktif.")

    def test_skor_maksimum_lima(self):
        """
        Skor tidak boleh lebih dari 5 (karena setiap diagnosis hanya punya 5 aturan).
        """
        fakta = buat_fakta(semua=False)
        hasil = forward_chaining(fakta)
        for kode, data in hasil["diagnosis"].items():
            self.assertLessEqual(data["skor"], 5,
                                 f"Skor {kode} melebihi 5.")

    def test_tidak_ada_diagnosis_tanpa_aturan_terpenuhi(self):
        """
        Sistem tidak boleh memberikan diagnosis jika tidak ada aturan yang terpenuhi.
        """
        fakta = buat_fakta(semua=True)
        hasil = forward_chaining(fakta)
        self.assertEqual(len(hasil["diagnosis"]), 0)


# =============================================================================
# TEST CLASS 7 — Konversi Jawaban (Validasi Input)
# =============================================================================

class TestKonversiJawaban(unittest.TestCase):
    """Memverifikasi konversi dan validasi input pengguna."""

    PILIHAN_2 = ["Ya", "Tidak"]
    PILIHAN_3 = ["Ya", "Tidak", "Belum diketahui"]

    def test_ya_menghasilkan_true(self):
        self.assertIs(konversi_jawaban("Ya", self.PILIHAN_2), True)
        self.assertIs(konversi_jawaban("ya", self.PILIHAN_2), True)
        self.assertIs(konversi_jawaban("Y", self.PILIHAN_2), True)
        self.assertIs(konversi_jawaban("y", self.PILIHAN_2), True)

    def test_tidak_menghasilkan_false(self):
        self.assertIs(konversi_jawaban("Tidak", self.PILIHAN_2), False)
        self.assertIs(konversi_jawaban("tidak", self.PILIHAN_2), False)
        self.assertIs(konversi_jawaban("T", self.PILIHAN_2), False)
        self.assertIs(konversi_jawaban("t", self.PILIHAN_2), False)

    def test_belum_diketahui_menghasilkan_none_hanya_untuk_f13(self):
        self.assertIsNone(konversi_jawaban("Belum diketahui", self.PILIHAN_3))
        self.assertIsNone(konversi_jawaban("belum", self.PILIHAN_3))
        self.assertIsNone(konversi_jawaban("B", self.PILIHAN_3))
        self.assertIsNone(konversi_jawaban("b", self.PILIHAN_3))

    def test_belum_diketahui_tidak_valid_untuk_dua_pilihan(self):
        """'Belum diketahui' tidak boleh diterima untuk fakta selain F13."""
        hasil = konversi_jawaban("Belum diketahui", self.PILIHAN_2)
        self.assertEqual(hasil, "TIDAK_VALID")

    def test_input_tidak_valid_ditolak(self):
        """Input yang tidak dikenal harus mengembalikan 'TIDAK_VALID'."""
        self.assertEqual(konversi_jawaban("mungkin",  self.PILIHAN_2), "TIDAK_VALID")
        self.assertEqual(konversi_jawaban("1",        self.PILIHAN_2), "TIDAK_VALID")
        self.assertEqual(konversi_jawaban("",         self.PILIHAN_2), "TIDAK_VALID")
        self.assertEqual(konversi_jawaban("   ",      self.PILIHAN_2), "TIDAK_VALID")
        self.assertEqual(konversi_jawaban("iya",      self.PILIHAN_2), "TIDAK_VALID")
        self.assertEqual(konversi_jawaban("nggak",    self.PILIHAN_2), "TIDAK_VALID")

    def test_spasi_di_sekitar_input_diterima(self):
        """Input dengan spasi di awal/akhir harus tetap diterima."""
        self.assertIs(konversi_jawaban("  Ya  ", self.PILIHAN_2), True)
        self.assertIs(konversi_jawaban("  Tidak  ", self.PILIHAN_2), False)


# =============================================================================
# TEST CLASS 8 — Skenario Komprehensif
# =============================================================================

class TestSkenarioKomprehensif(unittest.TestCase):
    """Skenario pengujian terintegrasi yang mencakup kombinasi fakta berbeda."""

    def test_skenario_hanya_d04_dengan_f13_tidak(self):
        """
        Hanya D04 yang dipicu: F11=Tidak, F12=Tidak, F13=Tidak, F04=Tidak.
        R16, R17, R18, R19, R20 harus aktif (skor=5).
        Fakta lain = Ya agar diagnosis lain tidak terpicu.
        Hati-hati: F04=Tidak juga bisa memicu D01 (R02, R04) dan D03 (R14).
        Kita buat skenario minimal hanya memicu D04.
        """
        # F04=Ya agar R02/R04 D01 dan R14 D03 tidak aktif
        # F05=Ya agar D02 tidak aktif
        # F07=Ya, F08=Ya agar D03 tidak aktif
        # F14=Tidak, F15=Tidak jika F04=Ya: R09 D02 masih butuh F05=Tidak
        fakta = buat_fakta(semua=True, override={
            "F04": True,
            "F11": False,
            "F12": False,
            "F13": False,
        })
        hasil_fc = forward_chaining(fakta)
        # Pastikan D04 ada
        self.assertIn("D04", hasil_fc["diagnosis"])
        # Skor D04 harus 3 (R16, R17, R18); R19 butuh F04=Tidak, R20 butuh F04=Tidak
        self.assertEqual(hasil_fc["diagnosis"]["D04"]["skor"], 3)
        # Pastikan konsisten
        hasil_bc = backward_chaining(fakta, target="semua")
        hasil_uji = uji_konsistensi(hasil_fc, hasil_bc)
        self.assertTrue(hasil_uji["konsisten"])

    def test_skenario_f13_none_menghasilkan_r16_r19_r20_saja(self):
        """
        Jika F13=None, F11=Tidak, F12=Tidak, F04=Tidak:
        R17 dan R18 tidak aktif.
        R16 (F11=Tidak, F12=Tidak), R19 (F11=Tidak, F04=Tidak),
        R20 (F12=Tidak, F04=Tidak) harus aktif.
        """
        fakta = buat_fakta(semua=True, override={
            "F11": False,
            "F12": False,
            "F13": None,
            "F04": False,
        })
        hasil = forward_chaining(fakta)
        aturan = hasil["diagnosis"].get("D04", {}).get("aturan", [])
        self.assertIn("R16", aturan)
        self.assertIn("R19", aturan)
        self.assertIn("R20", aturan)
        self.assertNotIn("R17", aturan)
        self.assertNotIn("R18", aturan)
        self.assertEqual(hasil["diagnosis"]["D04"]["skor"], 3)

    def test_skenario_d06_semua_aturan_aktif(self):
        """
        D06 dengan skor 5:
        R26: F17=Tidak, F18=Tidak
        R27: F17=Tidak, F20=Tidak
        R28: F18=Tidak, F20=Tidak
        R29: F17=Tidak, F19=Tidak
        R30: F17=Ya, F19=Tidak, F20=Tidak — tidak bisa bersamaan dengan R26-R29
        -> Skor maksimum D06 jika semua False = 4 (R26, R27, R28, R29), bukan 5.
        -> Untuk mendapat skor 5, perlu skenario khusus yang tidak logis secara
           bersamaan. Kita verifikasi skor=4 untuk semua Tidak.
        """
        fakta = buat_fakta(semua=False)
        hasil = forward_chaining(fakta)
        skor_d06 = hasil["diagnosis"]["D06"]["skor"]
        # Dengan semua=False, F17=False -> R30 tidak aktif (butuh F17=Ya)
        # R26, R27, R28, R29 aktif -> skor = 4
        self.assertEqual(skor_d06, 4,
                         "Skor D06 dengan semua Tidak seharusnya 4 (R26-R29 aktif).")
        self.assertNotIn("R30", hasil["diagnosis"]["D06"]["aturan"])

    def test_skenario_r30_aktif_skor_d06_1(self):
        """
        R30 saja yang aktif untuk D06 (F17=Ya, F19=Tidak, F20=Tidak).
        Fakta lain = Ya agar R26-R29 tidak aktif.
        Skor D06 = 1.
        """
        fakta = buat_fakta(semua=True, override={
            "F17": True,
            "F19": False,
            "F20": False,
        })
        hasil = forward_chaining(fakta)
        self.assertIn("D06", hasil["diagnosis"])
        self.assertIn("R30", hasil["diagnosis"]["D06"]["aturan"])
        self.assertEqual(hasil["diagnosis"]["D06"]["skor"], 1)

    def test_peringkat_sama_ditampilkan_benar(self):
        """
        Skenario F: Dua diagnosis dengan skor sama harus memiliki peringkat yang sama.
        """
        # Buat diagnosis buatan dengan skor sama
        from sipakar_handmade import hitung_peringkat
        diagnosis = {
            "D01": {"label": "L1", "skor": 2, "aturan": ["R01", "R02"]},
            "D02": {"label": "L2", "skor": 2, "aturan": ["R06", "R07"]},
            "D03": {"label": "L3", "skor": 3, "aturan": ["R11", "R12", "R13"]},
        }
        hasil = hitung_peringkat(diagnosis)
        # D03 peringkat 1, D01 dan D02 peringkat 2
        peringkat = {item["kode"]: item["peringkat"] for item in hasil}
        self.assertEqual(peringkat["D03"], 1)
        self.assertEqual(peringkat["D01"], peringkat["D02"])
        self.assertEqual(peringkat["D01"], 2)

    def test_kombinasi_semua_diagnosis_konsisten(self):
        """
        Berbagai kombinasi fakta harus menghasilkan FC dan BC yang konsisten.
        """
        import itertools

        # Beberapa kombinasi fakta untuk diuji
        kombinasi = [
            # (kode_fakta, nilai)
            {"F01": False, "F02": False, "F03": False},
            {"F05": False, "F06": False, "F15": False},
            {"F07": False, "F08": False, "F09": False, "F10": False},
            {"F11": False, "F12": False, "F13": False},
            {"F14": False, "F15": False, "F16": False},
            {"F17": False, "F18": False, "F19": False, "F20": False},
        ]

        for override in kombinasi:
            fakta = buat_fakta(semua=True, override=override)
            hasil_fc  = forward_chaining(fakta)
            hasil_bc  = backward_chaining(fakta, target="semua")
            hasil_uji = uji_konsistensi(hasil_fc, hasil_bc)
            self.assertTrue(
                hasil_uji["konsisten"],
                f"Tidak konsisten untuk override: {override}. "
                f"Perbedaan: {hasil_uji['perbedaan']}"
            )


# =============================================================================
# TEST CLASS 9 — Rekomendasi Kondisional
# Memverifikasi bahwa rekomendasi yang dihasilkan sesuai dengan jawaban fakta.
# =============================================================================

class TestRekomendasiKondisional(unittest.TestCase):
    """Memverifikasi mekanisme rekomendasi kondisional berdasarkan fakta pengguna."""

    # ------------------------------------------------------------------
    # Pengujian 1: Singkatan input y, t, b
    # ------------------------------------------------------------------
    def test_singkatan_y_diterjemahkan_true(self):
        """Input 'y' (huruf kecil) harus menghasilkan True."""
        self.assertIs(konversi_jawaban("y", ["Ya", "Tidak"]), True)

    def test_singkatan_t_diterjemahkan_false(self):
        """Input 't' (huruf kecil) harus menghasilkan False."""
        self.assertIs(konversi_jawaban("t", ["Ya", "Tidak"]), False)

    def test_singkatan_b_diterjemahkan_none_untuk_f13(self):
        """Input 'b' (huruf kecil) harus menghasilkan None khusus untuk F13."""
        self.assertIsNone(konversi_jawaban("b", ["Ya", "Tidak", "Belum diketahui"]))

    # ------------------------------------------------------------------
    # Pengujian 2: 'b' hanya untuk F13
    # ------------------------------------------------------------------
    def test_singkatan_b_tidak_valid_untuk_fakta_dua_pilihan(self):
        """Input 'b' tidak boleh diterima untuk fakta selain F13 (2 pilihan)."""
        hasil = konversi_jawaban("b", ["Ya", "Tidak"])
        self.assertEqual(hasil, "TIDAK_VALID")

    # ------------------------------------------------------------------
    # Pengujian 3: F13=None tidak aktifkan aturan
    # (Sudah dicakup di TestForwardChaining, ditambahkan di sini secara eksplisit)
    # ------------------------------------------------------------------
    def test_f13_none_tidak_aktifkan_r17_dan_r18(self):
        """
        F13 = None (Belum diketahui) tidak boleh mengaktifkan R17 dan R18
        yang mensyaratkan F13 = Tidak.
        """
        fakta = buat_fakta(semua=False, override={"F13": None})
        hasil = forward_chaining(fakta)
        aturan_aktif = hasil["aturan_aktif"]
        self.assertNotIn("R17", aturan_aktif,
                         "R17 tidak boleh aktif jika F13 = None.")
        self.assertNotIn("R18", aturan_aktif,
                         "R18 tidak boleh aktif jika F13 = None.")

    # ------------------------------------------------------------------
    # Pengujian 4: F18=Tidak -> rekomendasi memperoleh umpan balik
    # ------------------------------------------------------------------
    def test_f18_tidak_menghasilkan_rekomendasi_peroleh_umpan_balik(self):
        """
        F18 = Tidak -> rekomendasi harus meminta/memperoleh umpan balik,
        BUKAN mengelola umpan balik yang sudah ada.
        """
        fakta = buat_fakta(semua=False)  # F18=False, F17=False
        rec   = buat_rekomendasi_kondisional("D06", fakta)
        # Harus ada rekomendasi yang mengandung kata kunci 'meminta'
        ada_peroleh = any("meminta" in r.lower() or "memperoleh" in r.lower()
                          for r in rec)
        self.assertTrue(ada_peroleh,
                        "Rekomendasi peroleh umpan balik tidak ditemukan.")
        # Tidak boleh ada rekomendasi yang mengandung 'manfaatkan umpan balik'
        ada_kelola = any("manfaatkan umpan balik" in r.lower() for r in rec)
        self.assertFalse(ada_kelola,
                         "Rekomendasi kelola umpan balik tidak boleh muncul "
                         "jika F18 = Tidak.")

    # ------------------------------------------------------------------
    # Pengujian 5: F18=Ya -> rekomendasi mengelola umpan balik
    # ------------------------------------------------------------------
    def test_f18_ya_menghasilkan_rekomendasi_kelola_umpan_balik(self):
        """
        F18 = Ya -> rekomendasi harus mengelola umpan balik yang sudah ada,
        BUKAN meminta umpan balik baru.
        """
        # F17=False untuk memastikan D06 terpicu (via R26/R27/R29)
        fakta = buat_fakta(semua=True, override={"F17": False, "F18": True})
        rec   = buat_rekomendasi_kondisional("D06", fakta)
        # Harus ada rekomendasi yang mengandung 'manfaatkan umpan balik'
        ada_kelola = any("manfaatkan umpan balik" in r.lower() for r in rec)
        self.assertTrue(ada_kelola,
                        "Rekomendasi manfaatkan umpan balik tidak ditemukan.")
        # Tidak boleh ada rekomendasi meminta ulasan/umpan balik
        ada_peroleh = any("meminta ulasan" in r.lower() for r in rec)
        self.assertFalse(ada_peroleh,
                         "Rekomendasi meminta ulasan tidak boleh muncul "
                         "jika F18 = Ya.")

    # ------------------------------------------------------------------
    # Pengujian 6: F19=Tidak -> rekomendasi siapkan mekanisme, bukan tanggapi
    # ------------------------------------------------------------------
    def test_f19_tidak_menghasilkan_rekomendasi_siapkan_mekanisme(self):
        """
        F19 = Tidak -> rekomendasi harus menyarankan menyiapkan mekanisme
        penanganan keluhan, bukan menganggap keluhan sudah diabaikan.
        """
        fakta = buat_fakta(semua=False)  # F19=False
        rec   = buat_rekomendasi_kondisional("D06", fakta)
        ada_siapkan = any("siapkan mekanisme" in r.lower() or
                          "mekanisme penanganan" in r.lower()
                          for r in rec)
        self.assertTrue(ada_siapkan,
                        "Rekomendasi siapkan mekanisme penanganan keluhan "
                        "tidak ditemukan.")
        # Tidak boleh ada frase yang mengasumsikan keluhan sudah pernah diterima
        ada_tanggapi = any("tanggapi keluhan" in r.lower() for r in rec)
        self.assertFalse(ada_tanggapi,
                         "Rekomendasi 'tanggapi keluhan' tidak boleh muncul "
                         "seolah keluhan sudah pernah diterima.")

    # ------------------------------------------------------------------
    # Pengujian 7: F20=Ya -> rekomendasi pertahankan upaya
    # ------------------------------------------------------------------
    def test_f20_ya_menghasilkan_rekomendasi_pertahankan_upaya(self):
        """
        F20 = Ya -> rekomendasi harus mempertahankan upaya yang sudah dilakukan.
        """
        fakta = buat_fakta(semua=True, override={"F17": False, "F20": True})
        rec   = buat_rekomendasi_kondisional("D06", fakta)
        ada_pertahankan = any("pertahankan upaya" in r.lower() for r in rec)
        self.assertTrue(ada_pertahankan,
                        "Rekomendasi pertahankan upaya tidak ditemukan.")
        # Tidak boleh ada rekomendasi membangun hubungan dari awal
        ada_mulai = any("mulai membangun" in r.lower() for r in rec)
        self.assertFalse(ada_mulai,
                         "Rekomendasi 'mulai membangun' tidak boleh muncul "
                         "jika F20 = Ya.")

    # ------------------------------------------------------------------
    # Pengujian 8: F20=Tidak -> rekomendasi mulai membangun hubungan
    # ------------------------------------------------------------------
    def test_f20_tidak_menghasilkan_rekomendasi_mulai_bangun_hubungan(self):
        """
        F20 = Tidak -> rekomendasi harus menyarankan mulai membangun
        komunikasi dan hubungan dengan pelanggan.
        """
        fakta = buat_fakta(semua=False)  # F20=False
        rec   = buat_rekomendasi_kondisional("D06", fakta)
        ada_mulai = any("mulai membangun" in r.lower() for r in rec)
        self.assertTrue(ada_mulai,
                        "Rekomendasi mulai membangun hubungan tidak ditemukan.")
        # Tidak boleh ada rekomendasi 'pertahankan upaya'
        ada_pertahankan = any("pertahankan upaya" in r.lower() for r in rec)
        self.assertFalse(ada_pertahankan,
                         "Rekomendasi 'pertahankan upaya' tidak boleh muncul "
                         "jika F20 = Tidak.")

    # ------------------------------------------------------------------
    # Pengujian 9: FC dan BC tetap konsisten setelah revisi
    # ------------------------------------------------------------------
    def test_fc_bc_tetap_konsisten_setelah_revisi(self):
        """
        Forward Chaining dan Backward Chaining harus tetap menghasilkan
        diagnosis dan aturan aktif yang sama setelah penambahan
        rekomendasi kondisional (yang tidak mengubah logika inferensi).
        """
        skenario = [
            buat_fakta(semua=True),
            buat_fakta(semua=False),
            buat_fakta(semua=False, override={"F13": None}),
            buat_fakta(semua=True, override={
                "F17": True, "F19": False, "F20": False
            }),
            buat_fakta(semua=True, override={
                "F01": False, "F02": False, "F03": False, "F04": False,
            }),
        ]
        for fakta in skenario:
            hasil_fc  = forward_chaining(fakta)
            hasil_bc  = backward_chaining(fakta, target="semua")
            hasil_uji = uji_konsistensi(hasil_fc, hasil_bc)
            self.assertTrue(
                hasil_uji["konsisten"],
                f"FC dan BC tidak konsisten: {hasil_uji['perbedaan']}"
            )

    # ------------------------------------------------------------------
    # Pengujian 10: 30 aturan tidak berubah
    # ------------------------------------------------------------------
    def test_30_aturan_tidak_berubah(self):
        """Seluruh 30 aturan IF-THEN harus tetap sama persis setelah revisi."""
        # Verifikasi jumlah
        self.assertEqual(len(BASIS_PENGETAHUAN), 30)

        # Verifikasi kode aturan lengkap R01-R30
        kode_set = {a["kode"] for a in BASIS_PENGETAHUAN}
        for i in range(1, 31):
            self.assertIn(f"R{i:02d}", kode_set,
                          f"Aturan R{i:02d} hilang setelah revisi.")

        # Verifikasi setiap diagnosis masih memiliki tepat 5 aturan
        hitungan = {}
        for a in BASIS_PENGETAHUAN:
            d = a["diagnosis"]
            hitungan[d] = hitungan.get(d, 0) + 1
        for kode_diag in URUTAN_DIAGNOSIS:
            self.assertEqual(
                hitungan.get(kode_diag, 0), 5,
                f"{kode_diag} memiliki {hitungan.get(kode_diag,0)} aturan, bukan 5."
            )

        # Verifikasi kondisi aturan kunci tidak berubah
        aturan_by_kode = {a["kode"]: a for a in BASIS_PENGETAHUAN}

        # R17: F11=Tidak, F13=Tidak -> D04
        r17 = aturan_by_kode["R17"]
        self.assertEqual(r17["diagnosis"], "D04")
        self.assertIn(("F11", False), r17["kondisi"])
        self.assertIn(("F13", False), r17["kondisi"])

        # R24: F14=Ya, F15=Tidak, F03=Tidak -> D05
        r24 = aturan_by_kode["R24"]
        self.assertEqual(r24["diagnosis"], "D05")
        self.assertIn(("F14", True), r24["kondisi"])
        self.assertIn(("F15", False), r24["kondisi"])
        self.assertIn(("F03", False), r24["kondisi"])

        # R30: F17=Ya, F19=Tidak, F20=Tidak -> D06
        r30 = aturan_by_kode["R30"]
        self.assertEqual(r30["diagnosis"], "D06")
        self.assertIn(("F17", True), r30["kondisi"])
        self.assertIn(("F19", False), r30["kondisi"])
        self.assertIn(("F20", False), r30["kondisi"])

    # ------------------------------------------------------------------
    # Pengujian tambahan: Rekomendasi kondisional D01-D05
    # ------------------------------------------------------------------
    def test_d01_rekomendasi_hanya_untuk_fakta_bermasalah(self):
        """
        D01: Rekomendasi hanya muncul untuk fakta yang bernilai Tidak.
        Fakta Ya tidak menghasilkan rekomendasi perbaikan.
        """
        # F01=Tidak, F04=Tidak; F02=Ya, F03=Ya, F06=Ya
        fakta = buat_fakta(semua=True, override={"F01": False, "F04": False})
        rec   = buat_rekomendasi_kondisional("D01", fakta)
        # Harus ada rekomendasi untuk F01 dan F04
        ada_konsistensi = any("konsistensi promosi" in r.lower() for r in rec)
        ada_informasi   = any("informasi produk" in r.lower() for r in rec)
        self.assertTrue(ada_konsistensi)
        self.assertTrue(ada_informasi)
        # Tidak boleh ada rekomendasi untuk F02/F03/F06 (sudah Ya)
        ada_platform = any("lebih dari satu platform" in r.lower() for r in rec)
        self.assertFalse(ada_platform,
                         "Rekomendasi platform tidak boleh muncul jika F02=Ya.")

    def test_d04_f13_none_menghasilkan_rekomendasi_kumpulkan_info(self):
        """
        D04 dengan F13=None -> rekomendasi harus menyarankan mengumpulkan
        informasi respons calon pembeli, bukan menyarankan penyesuaian harga.
        """
        fakta = buat_fakta(semua=True, override={
            "F11": False, "F12": False, "F13": None
        })
        rec = buat_rekomendasi_kondisional("D04", fakta)
        ada_kumpulkan = any("kumpulkan informasi" in r.lower() for r in rec)
        self.assertTrue(ada_kumpulkan,
                        "Rekomendasi kumpulkan informasi tidak ditemukan "
                        "saat F13=None.")
        # Tidak boleh ada rekomendasi penyesuaian harga
        ada_sesuaikan = any("penyesuaian harga" in r.lower() for r in rec)
        self.assertFalse(ada_sesuaikan,
                         "Rekomendasi penyesuaian harga tidak boleh muncul "
                         "saat F13=None.")

    def test_d06_f17_ya_f19_tidak_f20_tidak_campuran_rekomendasi(self):
        """
        Skenario R30: F17=Ya, F19=Tidak, F20=Tidak.
        Rekomendasi harus:
        - Pertahankan pola hubungan (F17=Ya)
        - Siapkan mekanisme penanganan keluhan (F19=Tidak)
        - Mulai membangun hubungan (F20=Tidak)
        """
        fakta = buat_fakta(semua=True, override={
            "F17": True, "F18": True,
            "F19": False, "F20": False
        })
        rec = buat_rekomendasi_kondisional("D06", fakta)
        # F17=Ya -> pertahankan pembelian ulang
        ada_pertahankan_f17 = any(
            "melakukan pembelian ulang" in r.lower() for r in rec
        )
        self.assertTrue(ada_pertahankan_f17)
        # F19=Tidak -> siapkan mekanisme
        ada_siapkan = any("siapkan mekanisme" in r.lower() or
                          "mekanisme penanganan" in r.lower() for r in rec)
        self.assertTrue(ada_siapkan)
        # F20=Tidak -> mulai membangun
        ada_mulai = any("mulai membangun" in r.lower() for r in rec)
        self.assertTrue(ada_mulai)
        # F18=Ya -> manfaatkan umpan balik
        ada_manfaatkan = any("manfaatkan umpan balik" in r.lower() for r in rec)
        self.assertTrue(ada_manfaatkan)

    def test_rekomendasi_kosong_jika_semua_fakta_ya(self):
        """
        Untuk D01, jika semua fakta relevan = Ya, tidak ada rekomendasi
        perbaikan yang dihasilkan (tidak ada yang perlu diperbaiki).
        """
        fakta = buat_fakta(semua=True)
        rec   = buat_rekomendasi_kondisional("D01", fakta)
        self.assertEqual(rec, [],
                         "D01 tidak boleh menghasilkan rekomendasi "
                         "jika semua fakta relevan = Ya.")


# =============================================================================
# ENTRY POINT PENGUJIAN
# =============================================================================

if __name__ == "__main__":
    unittest.main(verbosity=2)
