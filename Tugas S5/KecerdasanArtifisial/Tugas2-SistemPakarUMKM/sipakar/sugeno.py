"""
SIPAKAR-HANDMADE — Inferensi Sugeno (Orde Nol)
================================================
Langkah-langkah Metode Sugeno Orde-0:
  1. Fuzzifikasi input (AND = MIN, sama dengan Mamdani dan Tsukamoto).
  2. Setiap aturan memiliki konsekuen berupa KONSTANTA (bukan himpunan fuzzy).
     - Prioritas Rendah → konstanta k = 20
     - Prioritas Sedang → konstanta k = 50
     - Prioritas Tinggi → konstanta k = 85
  3. Hitung derajat aktivasi α_i tiap aturan (AND = MIN).
  4. Output akhir = Rata-rata Terbobot:
       z* = Σ (α_i · k_i) / Σ α_i

Berbeda dengan Mamdani:
  - Konsekuen bukan himpunan fuzzy melainkan angka tetap (konstanta).
  - Tidak diperlukan defuzzifikasi karena output sudah crisp.
  - Proses lebih cepat dan mudah dihitung secara analitis.

Berbeda dengan Tsukamoto:
  - Tsukamoto menggunakan inversi MF monoton untuk mendapatkan z_i.
  - Sugeno langsung menggunakan konstanta yang sudah ditentukan.

Nilai konstanta dipilih agar representatif:
  - 'Rendah' → 20 : titik tengah area rendah (0–40)
  - 'Sedang' → 50 : titik tengah rentang output (0–100)
  - 'Tinggi' → 85 : titik representatif area tinggi (65–100)
"""

import numpy as np
from sipakar.rules import evaluate_all_rules, any_rule_active

# ---------------------------------------------------------------------------
# Konstanta Sugeno Orde-0 untuk Setiap Kategori Output
# ---------------------------------------------------------------------------
SUGENO_CONSTANTS = {
    "Rendah": 20.0,  # nilai crisp representatif area rendah (0–40)
    "Sedang": 50.0,  # nilai crisp representatif area sedang (40–65)
    "Tinggi": 85.0,  # nilai crisp representatif area tinggi (65–100)
}


# ---------------------------------------------------------------------------
# Fungsi Utama Sugeno
# ---------------------------------------------------------------------------

def sugeno_inference(fuzzified: dict) -> dict:
    """
    Menjalankan inferensi Sugeno Orde-0 lengkap.

    Parameters
    ----------
    fuzzified : hasil fuzzify_all — {'X1': {'Rendah': ..., ...}, ...}

    Returns
    -------
    dict:
        'output'          : float | None
        'category'        : str | None
        'activated_rules' : list[dict]
            Setiap item:
                'rule'       : dict  — aturan asli
                'activation' : float — α_i
                'k_i'        : float — konstanta konsekuen
                'weight'     : float — α_i * k_i
        'has_active_rule' : bool
        'warning'         : str | None
    """
    activated_rules = evaluate_all_rules(fuzzified)
    has_active      = any_rule_active(activated_rules)

    rule_details = []

    if not has_active:
        return {
            "output"         : None,
            "category"       : None,
            "activated_rules": rule_details,
            "has_active_rule": False,
            "warning"        : (
                "⚠ Tidak ada aturan yang aktif untuk kombinasi input ini. "
                "Hasil Sugeno tidak dapat dihitung (output = None)."
            ),
        }

    total_alpha  = 0.0
    weighted_sum = 0.0

    for item in activated_rules:
        alpha = item["activation"]
        rule  = item["rule"]
        k_i   = SUGENO_CONSTANTS[rule["then"]]  # konstanta konsekuen
        weight = alpha * k_i

        rule_details.append({
            "rule"      : rule,
            "activation": alpha,
            "k_i"       : k_i,
            "weight"    : weight,
        })

        if alpha > 1e-9:
            total_alpha  += alpha
            weighted_sum += weight

    # Rata-rata terbobot (Weighted Average)
    # z* = Σ (α_i · k_i) / Σ α_i
    if total_alpha < 1e-9:
        return {
            "output"         : None,
            "category"       : None,
            "activated_rules": rule_details,
            "has_active_rule": False,
            "warning"        : (
                "⚠ Total bobot aturan = 0. Hasil Sugeno tidak dapat dihitung."
            ),
        }

    crisp_output = float(np.clip(weighted_sum / total_alpha, 0.0, 100.0))

    # Kategori
    if crisp_output < 40:
        category = "Rendah"
    elif crisp_output < 65:
        category = "Sedang"
    else:
        category = "Tinggi"

    return {
        "output"         : crisp_output,
        "category"       : category,
        "activated_rules": rule_details,
        "has_active_rule": True,
        "warning"        : None,
    }


def format_sugeno_result(result: dict, verbose: bool = False) -> str:
    """Format hasil Sugeno ke string yang mudah dibaca."""
    lines = ["── Metode Sugeno (Orde-0) ──────────────────────"]

    if not result["has_active_rule"]:
        lines.append(f"  {result['warning']}")
        return "\n".join(lines)

    output = result["output"]
    cat    = result["category"]
    lines.append(f"  Hasil Rata-rata Terbobot (WA)  : {output:.4f}")
    lines.append(f"  Kategori Prioritas             : {cat}")

    if verbose:
        lines.append("  Aturan yang Aktif (α, k_i):")
        for item in result["activated_rules"]:
            alpha = item["activation"]
            if alpha > 1e-9:
                r   = item["rule"]
                k_i = item["k_i"]
                lines.append(
                    f"    Rule {r['no']:>2}: α={alpha:.4f}, k={k_i:.1f} → {r['then']}"
                )

    return "\n".join(lines)

