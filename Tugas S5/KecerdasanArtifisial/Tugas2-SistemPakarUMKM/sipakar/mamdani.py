"""
SIPAKAR-HANDMADE — Inferensi Mamdani
=======================================
Langkah-langkah Metode Mamdani:
  1. Fuzzifikasi input (dilakukan di modul membership).
  2. Evaluasi semua aturan (AND = MIN); agregasi (OR = MAX).
  3. Membangun output agregasi sebagai himpunan fuzzy terpotong.
  4. Defuzzifikasi menggunakan metode Centroid (Center of Gravity).

Output: nilai crisp Prioritas Perbaikan Pemasaran (0–100).

Jika tidak ada aturan yang aktif:
  - Dikembalikan None dan pesan peringatan.
  - Program tidak menghasilkan pembagian dengan nol atau NaN.
"""

import numpy as np
from sipakar.membership import membership, MF_OUTPUT_PARAMS
from sipakar.rules import evaluate_all_rules, any_rule_active

# Rentang diskretisasi output untuk Centroid
OUTPUT_MIN = 0.0
OUTPUT_MAX = 100.0
N_POINTS   = 500   # semakin banyak → semakin akurat, namun lebih lambat


def _get_output_mf_values(x_array: np.ndarray) -> dict:
    """
    Menghitung nilai MF output (Rendah, Sedang, Tinggi) di seluruh x_array.

    Returns
    -------
    dict: {'Rendah': np.ndarray, 'Sedang': np.ndarray, 'Tinggi': np.ndarray}
    """
    return {
        label: membership(mf_def, x_array)
        for label, mf_def in MF_OUTPUT_PARAMS.items()
    }


def _aggregate(activated_rules: list, x_array: np.ndarray) -> np.ndarray:
    """
    Membangun kurva output agregasi.

    Untuk setiap aturan:
      - Potong MF output di tingkat aktivasi (clipping = MIN).
    Agregasi semua aturan:
      - Ambil MAX di setiap titik x.

    Parameters
    ----------
    activated_rules : output dari evaluate_all_rules
    x_array         : array titik-titik x (domain output)

    Returns
    -------
    np.ndarray : nilai agregasi di setiap titik x (shape = len(x_array))
    """
    # Hitung MF output sekali
    output_mf = _get_output_mf_values(x_array)

    # Inisialisasi agregasi dengan nol
    aggregated = np.zeros_like(x_array)

    for item in activated_rules:
        alpha    = item["activation"]   # derajat aktivasi aturan
        label    = item["rule"]["then"] # konsekuen ('Rendah' | 'Sedang' | 'Tinggi')

        if alpha <= 1e-9:
            continue  # aturan tidak aktif, lewati

        # Clipping: potong MF output di nilai alpha
        clipped = np.minimum(output_mf[label], alpha)

        # Agregasi: MAX
        aggregated = np.maximum(aggregated, clipped)

    return aggregated


def _centroid(x_array: np.ndarray, aggregated: np.ndarray) -> float:
    """
    Defuzzifikasi menggunakan metode Centroid (Center of Gravity).

    Rumus:
        z* = Σ [x · μ(x)] / Σ μ(x)

    Jika Σ μ(x) = 0 (kurva agregasi nol di mana-mana), kembalikan None.

    Parameters
    ----------
    x_array    : domain output (array nilai x)
    aggregated : nilai agregasi MF di setiap x

    Returns
    -------
    float | None : nilai crisp output atau None jika tidak valid
    """
    total_mass = np.sum(aggregated)
    if total_mass < 1e-9:
        return None  # Hindari pembagian nol

    centroid = np.sum(x_array * aggregated) / total_mass
    # Klip ke rentang valid
    return float(np.clip(centroid, OUTPUT_MIN, OUTPUT_MAX))


# ---------------------------------------------------------------------------
# Fungsi Utama Mamdani
# ---------------------------------------------------------------------------

def mamdani_inference(fuzzified: dict) -> dict:
    """
    Menjalankan inferensi Mamdani lengkap.

    Parameters
    ----------
    fuzzified : hasil fuzzify_all — {'X1': {'Rendah': ..., ...}, ...}

    Returns
    -------
    dict:
        'output'          : float | None  — nilai crisp output
        'category'        : str | None    — 'Rendah' | 'Sedang' | 'Tinggi' | None
        'activated_rules' : list          — aturan beserta derajat aktivasinya
        'aggregated_x'    : np.ndarray    — domain x untuk visualisasi
        'aggregated_y'    : np.ndarray    — kurva agregasi untuk visualisasi
        'has_active_rule' : bool
        'warning'         : str | None    — pesan jika tidak ada aturan aktif
    """
    # Langkah 1–2: Evaluasi semua aturan
    activated_rules = evaluate_all_rules(fuzzified)
    has_active      = any_rule_active(activated_rules)

    if not has_active:
        # Tidak ada aturan yang terpicu
        x_arr = np.linspace(OUTPUT_MIN, OUTPUT_MAX, N_POINTS)
        return {
            "output"         : None,
            "category"       : None,
            "activated_rules": activated_rules,
            "aggregated_x"   : x_arr,
            "aggregated_y"   : np.zeros(N_POINTS),
            "has_active_rule": False,
            "warning"        : (
                "⚠ Tidak ada aturan yang aktif untuk kombinasi input ini. "
                "Hasil Mamdani tidak dapat dihitung (output = None)."
            ),
        }

    # Langkah 3: Agregasi
    x_arr      = np.linspace(OUTPUT_MIN, OUTPUT_MAX, N_POINTS)
    aggregated = _aggregate(activated_rules, x_arr)

    # Langkah 4: Defuzzifikasi (Centroid)
    crisp_output = _centroid(x_arr, aggregated)

    # Kategori output
    category = None
    if crisp_output is not None:
        if crisp_output < 40:
            category = "Rendah"
        elif crisp_output < 65:
            category = "Sedang"
        else:
            category = "Tinggi"

    return {
        "output"         : crisp_output,
        "category"       : category,
        "activated_rules": activated_rules,
        "aggregated_x"   : x_arr,
        "aggregated_y"   : aggregated,
        "has_active_rule": True,
        "warning"        : None,
    }


def format_mamdani_result(result: dict, verbose: bool = False) -> str:
    """Format hasil Mamdani ke string yang mudah dibaca."""
    lines = ["── Metode Mamdani ──────────────────────────────"]

    if not result["has_active_rule"]:
        lines.append(f"  {result['warning']}")
        return "\n".join(lines)

    output = result["output"]
    cat    = result["category"]
    lines.append(f"  Hasil Defuzzifikasi (Centroid) : {output:.4f}")
    lines.append(f"  Kategori Prioritas             : {cat}")

    if verbose:
        lines.append("  Aturan yang Aktif:")
        for item in result["activated_rules"]:
            alpha = item["activation"]
            if alpha > 1e-9:
                r = item["rule"]
                lines.append(f"    Rule {r['no']:>2}: α={alpha:.4f} → {r['then']}")

    return "\n".join(lines)

