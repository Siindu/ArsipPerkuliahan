"""
SIPAKAR-HANDMADE — Inferensi Tsukamoto
=========================================
Langkah-langkah Metode Tsukamoto:
  1. Fuzzifikasi input (AND = MIN seperti Mamdani).
  2. Setiap aturan memiliki konsekuen dengan MF MONOTON.
  3. Untuk setiap aturan aktif:
       - Hitung derajat aktivasi α (MIN anteseden).
       - Cari nilai crisp z_i dari MF output monoton sedemikian sehingga μ(z_i) = α.
       - Ini dilakukan dengan inversi fungsi MF output.
  4. Output akhir = Rata-rata Terbobot:
       z* = Σ (α_i · z_i) / Σ α_i

Karena Tsukamoto mensyaratkan MF output yang MONOTON, kita menggunakan
dua fungsi monoton:
  - Monoton NAIK  (Rendah → Tinggi)  : S-shaped / sigmoid kanan
  - Monoton TURUN (Tinggi → Rendah)  : S-shaped / sigmoid kiri (Z-shaped)

Mapping konsekuen → fungsi monoton:
  - 'Rendah'  → Monoton Turun  (semakin besar α → z semakin kecil)
  - 'Tinggi'  → Monoton Naik   (semakin besar α → z semakin besar)
  - 'Sedang'  → Monoton Naik   (z terbatas di area tengah)

Untuk menghindari keharusan mendefinisikan tiga fungsi berbeda yang semuanya
harus benar-benar monoton, pendekatan yang umum dalam Tsukamoto adalah:
  - Mendefinisikan satu fungsi naik (Z → 100) untuk Tinggi.
  - Mendefinisikan satu fungsi turun (0 → Z) untuk Rendah.
  - Mendefinisikan fungsi naik terbatas (Z_low → Z_high) untuk Sedang.

Parameter fungsi S-shape (sigmoidnya di x ∈ [0, 100]):
  Rendah : Monoton turun — μ(z) = 1 jika z ≤ a, 0 jika z ≥ b
           Implementasi: (b - z) / (b - a)  untuk a ≤ z ≤ b
  Sedang : Monoton naik  — μ(z) = 0 jika z ≤ a, 1 jika z ≥ b
           Implementasi: (z - a) / (b - a)  untuk a ≤ z ≤ b   [area tengah]
  Tinggi : Monoton naik  — μ(z) = 0 jika z ≤ a, 1 jika z ≥ b
           Implementasi: (z - a) / (b - a)  untuk a ≤ z ≤ b

Inversi fungsi monoton:
  Rendah  : z = b - α * (b - a)
  Sedang  : z = a + α * (b - a)
  Tinggi  : z = a + α * (b - a)
"""

import numpy as np
from sipakar.rules import evaluate_all_rules, any_rule_active

# ---------------------------------------------------------------------------
# Parameter MF Output Monoton untuk Tsukamoto
# ---------------------------------------------------------------------------
# Rentang output: 0–100
#   Rendah  : Monoton TURUN → z yang kecil (masalah kecil) ketika α tinggi
#             μ(z) = (b - z) / (b - a),  a=0, b=45
#   Sedang  : Monoton NAIK  → nilai tengah
#             μ(z) = (z - a) / (b - a),  a=30, b=70
#   Tinggi  : Monoton NAIK  → z yang besar (masalah besar) ketika α tinggi
#             μ(z) = (z - a) / (b - a),  a=55, b=100

TSUKAMOTO_MF = {
    "Rendah": {
        "type"     : "monoton_turun",
        "a"        : 0.0,   # z → 1 ketika z ≤ 0
        "b"        : 45.0,  # z → 0 ketika z ≥ 45
        "z_min"    : 0.0,
        "z_max"    : 45.0,
    },
    "Sedang": {
        "type"     : "monoton_naik",
        "a"        : 30.0,  # z → 0 ketika z ≤ 30
        "b"        : 70.0,  # z → 1 ketika z ≥ 70
        "z_min"    : 30.0,
        "z_max"    : 70.0,
    },
    "Tinggi": {
        "type"     : "monoton_naik",
        "a"        : 55.0,  # z → 0 ketika z ≤ 55
        "b"        : 100.0, # z → 1 ketika z ≥ 100
        "z_min"    : 55.0,
        "z_max"    : 100.0,
    },
}


# ---------------------------------------------------------------------------
# Fungsi MF Monoton (untuk visualisasi)
# ---------------------------------------------------------------------------

def monoton_turun(z: np.ndarray, a: float, b: float) -> np.ndarray:
    """
    Fungsi monoton turun linear.
    μ(z) = 1  jika z ≤ a
           (b - z) / (b - a)  jika a < z < b
           0  jika z ≥ b
    """
    z = np.asarray(z, dtype=float)
    result = np.zeros_like(z)
    result[z <= a] = 1.0
    mask = (z > a) & (z < b)
    if b != a:
        result[mask] = (b - z[mask]) / (b - a)
    return result


def monoton_naik(z: np.ndarray, a: float, b: float) -> np.ndarray:
    """
    Fungsi monoton naik linear.
    μ(z) = 0  jika z ≤ a
           (z - a) / (b - a)  jika a < z < b
           1  jika z ≥ b
    """
    z = np.asarray(z, dtype=float)
    result = np.zeros_like(z)
    result[z >= b] = 1.0
    mask = (z > a) & (z < b)
    if b != a:
        result[mask] = (z[mask] - a) / (b - a)
    return result


# ---------------------------------------------------------------------------
# Inversi MF Monoton → mendapatkan z dari α
# ---------------------------------------------------------------------------

def invert_monoton(label: str, alpha: float) -> float:
    """
    Mengembalikan nilai crisp z yang memenuhi μ(z) = alpha.

    Parameters
    ----------
    label : 'Rendah' | 'Sedang' | 'Tinggi'
    alpha : derajat keanggotaan yang dicari inversnya (0 ≤ α ≤ 1)

    Returns
    -------
    float: nilai crisp z

    Penurunan inversi:
      Monoton Turun (Rendah):
        μ(z) = (b - z) / (b - a)  → α = (b - z) / (b - a)
        → z = b - α * (b - a)
      Monoton Naik (Sedang, Tinggi):
        μ(z) = (z - a) / (b - a)  → α = (z - a) / (b - a)
        → z = a + α * (b - a)
    """
    mf  = TSUKAMOTO_MF[label]
    a   = mf["a"]
    b   = mf["b"]
    # Klip alpha ke [0, 1] agar tidak ada hasil di luar domain
    alpha = float(np.clip(alpha, 0.0, 1.0))

    if mf["type"] == "monoton_turun":
        # z = b - α * (b - a)
        z = b - alpha * (b - a)
    else:  # monoton_naik
        # z = a + α * (b - a)
        z = a + alpha * (b - a)

    # Klip ke rentang valid fungsi
    z = float(np.clip(z, mf["z_min"], mf["z_max"]))
    return z


# ---------------------------------------------------------------------------
# Fungsi Utama Tsukamoto
# ---------------------------------------------------------------------------

def tsukamoto_inference(fuzzified: dict) -> dict:
    """
    Menjalankan inferensi Tsukamoto lengkap.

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
                'activation' : float — α
                'z_i'        : float — nilai crisp dari inversi MF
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
                "Hasil Tsukamoto tidak dapat dihitung (output = None)."
            ),
        }

    # Kumpulkan α_i dan z_i dari aturan yang aktif
    total_alpha = 0.0
    weighted_sum = 0.0

    for item in activated_rules:
        alpha = item["activation"]
        rule  = item["rule"]

        # Hitung z_i dari inversi MF output monoton
        z_i = invert_monoton(rule["then"], alpha)

        rule_details.append({
            "rule"      : rule,
            "activation": alpha,
            "z_i"       : z_i,
        })

        if alpha > 1e-9:
            total_alpha   += alpha
            weighted_sum  += alpha * z_i

    # Rata-rata terbobot (Weighted Average)
    if total_alpha < 1e-9:
        return {
            "output"         : None,
            "category"       : None,
            "activated_rules": rule_details,
            "has_active_rule": False,
            "warning"        : (
                "⚠ Total bobot aturan = 0. Hasil Tsukamoto tidak dapat dihitung."
            ),
        }

    # z* = Σ (α_i · z_i) / Σ α_i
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


def format_tsukamoto_result(result: dict, verbose: bool = False) -> str:
    """Format hasil Tsukamoto ke string yang mudah dibaca."""
    lines = ["── Metode Tsukamoto ────────────────────────────"]

    if not result["has_active_rule"]:
        lines.append(f"  {result['warning']}")
        return "\n".join(lines)

    output = result["output"]
    cat    = result["category"]
    lines.append(f"  Hasil Rata-rata Terbobot       : {output:.4f}")
    lines.append(f"  Kategori Prioritas             : {cat}")

    if verbose:
        lines.append("  Aturan yang Aktif (α, z_i):")
        for item in result["activated_rules"]:
            alpha = item["activation"]
            if alpha > 1e-9:
                r   = item["rule"]
                z_i = item["z_i"]
                lines.append(
                    f"    Rule {r['no']:>2}: α={alpha:.4f}, z_i={z_i:.4f} → {r['then']}"
                )

    return "\n".join(lines)

