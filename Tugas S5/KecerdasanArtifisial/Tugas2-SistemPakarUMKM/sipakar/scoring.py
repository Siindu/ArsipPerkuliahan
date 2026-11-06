"""
SIPAKAR-HANDMADE — Perhitungan Skor Input
==========================================
Modul ini menangani:
  1. Pengumpulan jawaban Likert per indikator (termasuk status 'belum diketahui').
  2. Kalkulasi nilai variabel sebagai rata-rata aritmetika indikator yang valid.
  3. Validasi kelengkapan data sebelum fuzzy dijalankan.

Skala Likert (tingkat permasalahan):
  Sangat Baik    = 0
  Baik           = 25
  Cukup          = 50
  Kurang         = 75
  Sangat Kurang  = 100
"""

from __future__ import annotations
from typing import Optional
from sipakar.variables import VARIABLES, LIKERT_SCALE, UNKNOWN

LIKERT_VALUES = [score for score, _ in LIKERT_SCALE]


# ---------------------------------------------------------------------------
# Kalkulasi skor satu variabel
# ---------------------------------------------------------------------------

def calc_variable_score(scores: list[Optional[float]]) -> dict:
    """
    Menghitung nilai crisp sebuah variabel dari daftar skor indikatornya.

    Parameters
    ----------
    scores : list skor tiap indikator; None → belum diketahui

    Returns
    -------
    dict:
        'value'      : float | None  — rata-rata (None jika semua unknown)
        'valid_count': int           — jumlah indikator yang dihitung
        'total'      : int           — total indikator variabel
        'unknown_ids': list[int]     — indeks indikator yang unknown (0-based)
        'is_complete': bool          — True jika tidak ada yang unknown
        'is_all_unknown': bool       — True jika semua unknown
    """
    valid_scores = [(i, s) for i, s in enumerate(scores) if s is not None]
    unknown_ids  = [i for i, s in enumerate(scores) if s is None]

    is_complete    = len(unknown_ids) == 0
    is_all_unknown = len(valid_scores) == 0

    value = None
    if not is_all_unknown:
        value = sum(s for _, s in valid_scores) / len(valid_scores)

    return {
        "value"         : value,
        "valid_count"   : len(valid_scores),
        "total"         : len(scores),
        "unknown_ids"   : unknown_ids,
        "is_complete"   : is_complete,
        "is_all_unknown": is_all_unknown,
    }


def calc_all_variables(answers: dict) -> dict:
    """
    Menghitung nilai crisp untuk semua variabel.

    Parameters
    ----------
    answers : {
        'X1': [Optional[float], ...],  # skor tiap indikator X1
        'X2': [...],
        ...
    }

    Returns
    -------
    dict: { 'X1': <hasil calc_variable_score>, 'X2': ..., ... }
    """
    results = {}
    for var in VARIABLES:
        var_id = var["id"]
        results[var_id] = calc_variable_score(answers.get(var_id, []))
    return results


def extract_crisp_inputs(calc_results: dict) -> dict:
    """
    Mengekstrak nilai crisp dari hasil calc_all_variables.
    Hanya mengembalikan variabel yang nilai-nya bukan None.

    Returns
    -------
    dict: { 'X1': float, ... }
    """
    return {
        var_id: res["value"]
        for var_id, res in calc_results.items()
        if res["value"] is not None
    }


def validate_completeness(calc_results: dict) -> dict:
    """
    Memvalidasi apakah semua variabel siap untuk proses fuzzy.

    Returns
    -------
    dict:
        'ready'           : bool  — True jika semua variabel memiliki nilai
        'missing_vars'    : list  — ID variabel yang all_unknown
        'incomplete_vars' : list  — ID variabel dengan sebagian unknown
        'warnings'        : list  — Pesan peringatan teks
    """
    missing_vars    = []
    incomplete_vars = []
    warnings        = []

    for var in VARIABLES:
        var_id = var["id"]
        res    = calc_results.get(var_id, {})

        if res.get("is_all_unknown", True):
            missing_vars.append(var_id)
            warnings.append(
                f"[WAJIB] {var_id} ({var['name']}): Semua indikator belum diketahui. "
                "Lengkapi data ini sebelum analisis dijalankan."
            )
        elif not res.get("is_complete", True):
            incomplete_vars.append(var_id)
            n_unknown = len(res.get("unknown_ids", []))
            n_total   = res.get("total", 0)
            warnings.append(
                f"[INFO] {var_id} ({var['name']}): {n_unknown}/{n_total} indikator belum "
                "diketahui. Rata-rata dihitung dari indikator yang ada. "
                "Hasil mungkin kurang representatif."
            )

    return {
        "ready"          : len(missing_vars) == 0,
        "missing_vars"   : missing_vars,
        "incomplete_vars": incomplete_vars,
        "warnings"       : warnings,
    }


# ---------------------------------------------------------------------------
# Format ringkasan untuk tampilan
# ---------------------------------------------------------------------------

def format_summary(calc_results: dict) -> str:
    """
    Mengembalikan string ringkasan nilai setiap variabel.
    """
    lines = ["=" * 55, "  RINGKASAN NILAI INPUT", "=" * 55]
    for var in VARIABLES:
        var_id = var["id"]
        res    = calc_results.get(var_id, {})
        name   = var["name"]

        if res.get("is_all_unknown"):
            status = "⚠ BELUM LENGKAP (semua indikator unknown)"
            value_str = "—"
        else:
            value = res["value"]
            value_str = f"{value:.2f}"
            if not res["is_complete"]:
                status = (
                    f"⚠ Parsial ({res['valid_count']}/{res['total']} indikator valid)"
                )
            else:
                status = "✓ Lengkap"

        lines.append(f"  {var_id} {name:25s}: {value_str:>6}  [{status}]")
    lines.append("=" * 55)
    return "\n".join(lines)

