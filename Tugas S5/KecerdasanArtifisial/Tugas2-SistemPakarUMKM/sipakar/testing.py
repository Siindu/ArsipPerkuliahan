"""
SIPAKAR-HANDMADE — Pengujian Program
=======================================
Skenario pengujian yang tercakup:
  1. UMK kondisi pemasaran sangat baik (semua nilai rendah, mendekati 0).
  2. UMK kondisi pemasaran sedang (nilai sekitar 40–60).
  3. UMK dengan beberapa aspek bermasalah besar.
  4. UMK hampir semua aspek bermasalah besar (nilai tinggi, mendekati 100).
  5. Batas 0 (input minimum).
  6. Batas 100 (input maksimum).
  7. Nilai di area overlap membership function.
  8. Kondisi tidak ada aturan aktif (input sangat spesifik, luar cakupan 24 aturan).
  9. Validasi tidak ada pembagian nol atau NaN.
"""

from __future__ import annotations
import numpy as np
from sipakar.membership import fuzzify_all
from sipakar.mamdani    import mamdani_inference
from sipakar.tsukamoto  import tsukamoto_inference
from sipakar.sugeno     import sugeno_inference

# ---------------------------------------------------------------------------
# Definisi Skenario Pengujian
# ---------------------------------------------------------------------------

TEST_SCENARIOS = [
    {
        "id"   : "S1",
        "name" : "Kondisi Pemasaran Sangat Baik",
        "desc" : "Semua aspek pemasaran hampir tidak bermasalah.",
        "inputs": {"X1":  5, "X2":  5, "X3":  5, "X4":  5, "X5":  5, "X6":  5},
        "expected_range": "Rendah",
    },
    {
        "id"   : "S2",
        "name" : "Kondisi Pemasaran Sedang",
        "desc" : "Semua aspek bermasalah sedang; tidak ekstrem ke mana pun.",
        "inputs": {"X1": 50, "X2": 50, "X3": 50, "X4": 50, "X5": 50, "X6": 50},
        "expected_range": "Tinggi",  # Aturan 23 → Tinggi
    },
    {
        "id"   : "S3",
        "name" : "Beberapa Aspek Bermasalah",
        "desc" : "Promosi dan jangkauan bermasalah tinggi; aspek lain sedang.",
        "inputs": {"X1": 80, "X2": 85, "X3": 45, "X4": 30, "X5": 60, "X6": 40},
        "expected_range": "Tinggi",
    },
    {
        "id"   : "S4",
        "name" : "Hampir Semua Aspek Bermasalah Besar",
        "desc" : "Seluruh aspek pemasaran sangat buruk.",
        "inputs": {"X1": 90, "X2": 92, "X3": 88, "X4": 85, "X5": 93, "X6": 87},
        "expected_range": "Tinggi",
    },
    {
        "id"   : "S5",
        "name" : "Batas Minimum (Input = 0)",
        "desc" : "Semua input di batas bawah 0.",
        "inputs": {"X1":  0, "X2":  0, "X3":  0, "X4":  0, "X5":  0, "X6":  0},
        "expected_range": "Rendah",
    },
    {
        "id"   : "S6",
        "name" : "Batas Maksimum (Input = 100)",
        "desc" : "Semua input di batas atas 100.",
        "inputs": {"X1": 100, "X2": 100, "X3": 100, "X4": 100, "X5": 100, "X6": 100},
        "expected_range": "Tinggi",
    },
    {
        "id"   : "S7",
        "name" : "Area Overlap Membership Function",
        "desc" : "Input di zona overlap antar-himpunan fuzzy (~35–45).",
        "inputs": {"X1": 40, "X2": 38, "X3": 42, "X4": 36, "X5": 44, "X6": 39},
        "expected_range": "Sedang/Tinggi",
    },
    {
        "id"   : "S8",
        "name" : "Kondisi Tidak Ada Aturan Aktif",
        "desc" : "Kombinasi input ekstrem berselang-seling yang tidak tercakup dalam 24 rule base; menguji penanganan transparan tanpa menghasilkan nilai palsu atau error NaN/pembagian nol.",
        "inputs": {"X1":  0, "X2": 100, "X3":  0, "X4": 100, "X5":  0, "X6": 100},
        "expected_range": "N/A (Transparan)",
    },
]


# ---------------------------------------------------------------------------
# Runner Pengujian
# ---------------------------------------------------------------------------

def _categorize(value: float | None) -> str:
    if value is None:
        return "N/A"
    if value < 40:
        return "Rendah"
    elif value < 65:
        return "Sedang"
    else:
        return "Tinggi"


def run_scenario(scenario: dict) -> dict:
    """
    Menjalankan satu skenario pengujian dengan ketiga metode.

    Returns
    -------
    dict:
        'scenario'       : dict
        'fuzzified'      : dict
        'mamdani'        : dict (hasil inferensi)
        'tsukamoto'      : dict
        'sugeno'         : dict
        'validation'     : dict (cek NaN, None, div-zero)
    """
    inputs    = scenario["inputs"]
    fuzzified = fuzzify_all(inputs)

    mamdani   = mamdani_inference(fuzzified)
    tsukamoto = tsukamoto_inference(fuzzified)
    sugeno    = sugeno_inference(fuzzified)

    # Validasi output
    def _safe(val):
        if val is None:
            return True   # None boleh (tidak ada aturan aktif)
        return not (np.isnan(val) or np.isinf(val))

    validation = {
        "mamdani_ok"  : _safe(mamdani["output"]),
        "tsukamoto_ok": _safe(tsukamoto["output"]),
        "sugeno_ok"   : _safe(sugeno["output"]),
    }
    validation["all_ok"] = all(validation.values())

    return {
        "scenario" : scenario,
        "fuzzified": fuzzified,
        "mamdani"  : mamdani,
        "tsukamoto": tsukamoto,
        "sugeno"   : sugeno,
        "validation": validation,
    }


def run_all_tests() -> list:
    """Menjalankan semua skenario dan mengembalikan daftar hasil."""
    return [run_scenario(sc) for sc in TEST_SCENARIOS]


# ---------------------------------------------------------------------------
# Format Laporan Pengujian (Teks)
# ---------------------------------------------------------------------------

def format_test_report(results: list) -> str:
    lines = []
    sep = "=" * 65

    lines.append(sep)
    lines.append("  LAPORAN PENGUJIAN SIPAKAR-HANDMADE")
    lines.append(sep)

    for res in results:
        sc  = res["scenario"]
        mam = res["mamdani"]
        tsu = res["tsukamoto"]
        sug = res["sugeno"]
        val = res["validation"]

        lines.append(f"\n[{sc['id']}] {sc['name']}")
        lines.append(f"  Deskripsi : {sc['desc']}")
        lines.append(f"  Input     : {sc['inputs']}")
        lines.append(f"  Ekspektasi: {sc['expected_range']}")
        lines.append("")

        # Tabel singkat
        def fmt_out(r):
            out = r["output"]
            cat = r["category"]
            if out is None:
                return "  N/A    | N/A"
            return f"  {out:6.2f} | {cat}"

        lines.append("  ┌─────────────┬────────────┬────────────┐")
        lines.append("  │   Metode    │   Output   │ Kategori   │")
        lines.append("  ├─────────────┼────────────┼────────────┤")

        for label, r in [("Mamdani  ", mam), ("Tsukamoto", tsu), ("Sugeno   ", sug)]:
            out_val = r["output"]
            cat_val = r["category"] or "N/A"
            if out_val is None:
                out_str = "  N/A   "
            else:
                out_str = f" {out_val:7.2f}"
            lines.append(f"  │ {label}   │{out_str}   │ {cat_val:10s} │")

        lines.append("  └─────────────┴────────────┴────────────┘")

        # Validasi
        status = "✓ PASS" if val["all_ok"] else "✗ FAIL (NaN/Inf terdeteksi)"
        lines.append(f"  Validasi  : {status}")

        # Peringatan jika ada aturan tidak aktif
        for label, r in [("Mamdani", mam), ("Tsukamoto", tsu), ("Sugeno", sug)]:
            if r.get("warning"):
                lines.append(f"  ⚠ {label}: {r['warning']}")

    lines.append(f"\n{sep}")
    lines.append("  RINGKASAN VALIDASI")
    lines.append(sep)
    all_pass = all(r["validation"]["all_ok"] for r in results)
    lines.append(f"  Total skenario : {len(results)}")
    lines.append(f"  Status keseluruhan : {'✓ SEMUA LULUS' if all_pass else '✗ ADA YANG GAGAL'}")
    lines.append(sep)

    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Jalankan jika dieksekusi langsung
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    results = run_all_tests()
    print(format_test_report(results))

