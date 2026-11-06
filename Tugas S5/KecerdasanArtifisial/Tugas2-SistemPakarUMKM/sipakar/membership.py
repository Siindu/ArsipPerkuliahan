"""
SIPAKAR-HANDMADE — Fungsi Membership
======================================
Implementasi empat bentuk fungsi keanggotaan fuzzy yang digunakan sistem:
  1. Trapezoidal  — trapezoid (a, b, c, d)
  2. Triangular   — segitiga  (a, b, c)
  3. Gaussian     — kurva normal (mean, sigma)
  4. Generalized Bell (GenBell) — kurva lonceng (a, b, c)

Distribusi per variabel input:
  X1 Promosi              : Trapezoidal | Triangular  | Gaussian
  X2 Jangkauan Pemasaran  : Triangular  | Gaussian    | GenBell
  X3 Daya Tarik Produk    : Gaussian    | GenBell     | Trapezoidal
  X4 Penetapan Harga      : GenBell     | Trapezoidal | Triangular
  X5 Ketepatan Target     : Trapezoidal | Triangular  | Gaussian
  X6 Loyalitas Pelanggan  : Triangular  | GenBell     | Trapezoidal

Output (Prioritas Perbaikan):
  Rendah : Trapezoidal
  Sedang : Triangular
  Tinggi : Trapezoidal
"""

import math
import numpy as np
from typing import Union

Number = Union[int, float, np.ndarray]

# ---------------------------------------------------------------------------
# 1. Trapezoidal Membership Function
# ---------------------------------------------------------------------------
# Bentuk:
#         1  |   ___________
#            |  /           \
#         0  |_/             \_____
#               a   b     c   d
#
# μ(x) = 0            jika x ≤ a atau x ≥ d
#       = (x-a)/(b-a) jika a < x < b
#       = 1           jika b ≤ x ≤ c
#       = (d-x)/(d-c) jika c < x < d

def trapezoidal(x: Number, a: float, b: float, c: float, d: float) -> Number:
    """
    Trapezoidal membership function.

    Parameters
    ----------
    x : nilai input (scalar atau array)
    a : titik kiri naik mulai (membership = 0)
    b : titik kiri atas plateau (membership = 1)
    c : titik kanan atas plateau (membership = 1)
    d : titik kanan turun selesai (membership = 0)

    Catatan: a ≤ b ≤ c ≤ d
    """
    x = np.asarray(x, dtype=float)
    result = np.zeros_like(x)

    # Sisi naik: a → b
    mask_rise = (x > a) & (x < b)
    if b != a:
        result[mask_rise] = (x[mask_rise] - a) / (b - a)

    # Plateau: b → c
    mask_top = (x >= b) & (x <= c)
    result[mask_top] = 1.0

    # Sisi turun: c → d
    mask_fall = (x > c) & (x < d)
    if d != c:
        result[mask_fall] = (d - x[mask_fall]) / (d - c)

    return float(result) if result.ndim == 0 else result


# ---------------------------------------------------------------------------
# 2. Triangular Membership Function
# ---------------------------------------------------------------------------
# Bentuk:
#         1  |     /\
#            |    /  \
#         0  |___/    \___
#               a   b   c
#
# μ(x) = 0            jika x ≤ a atau x ≥ c
#       = (x-a)/(b-a) jika a < x ≤ b
#       = (c-x)/(c-b) jika b < x < c

def triangular(x: Number, a: float, b: float, c: float) -> Number:
    """
    Triangular membership function.

    Parameters
    ----------
    x : nilai input (scalar atau array)
    a : titik kiri (membership = 0)
    b : titik puncak (membership = 1)
    c : titik kanan (membership = 0)

    Catatan: a ≤ b ≤ c
    Kasus khusus: jika a < 0 dan b = 0, maka x=0 mendapat μ=1 (puncak di ujung kiri domain).
    """
    x = np.asarray(x, dtype=float)
    result = np.zeros_like(x)

    # Puncak
    result[x == b] = 1.0

    # Sisi naik: a → b  (jika a < b)
    if b > a:
        mask_rise = (x > a) & (x < b)
        result[mask_rise] = (x[mask_rise] - a) / (b - a)

    # Sisi turun: b → c  (jika b < c)
    if c > b:
        mask_fall = (x > b) & (x < c)
        result[mask_fall] = (c - x[mask_fall]) / (c - b)

    return float(result) if result.ndim == 0 else result


# ---------------------------------------------------------------------------
# 3. Gaussian Membership Function
# ---------------------------------------------------------------------------
# Bentuk kurva normal:
#   μ(x) = exp( -0.5 * ((x - mean) / sigma)^2 )
#
# Nilai maksimum = 1 pada x = mean, mendekati 0 di ujung.

def gaussian(x: Number, mean: float, sigma: float) -> Number:
    """
    Gaussian membership function.

    Parameters
    ----------
    x     : nilai input (scalar atau array)
    mean  : pusat kurva (membership = 1)
    sigma : lebar kurva; semakin besar semakin lebar (σ > 0)

    Rumus: μ(x) = exp(-0.5 * ((x - mean) / sigma)^2)
    """
    x = np.asarray(x, dtype=float)
    result = np.exp(-0.5 * ((x - mean) / sigma) ** 2)
    return float(result) if result.ndim == 0 else result


# ---------------------------------------------------------------------------
# 4. Generalized Bell Membership Function
# ---------------------------------------------------------------------------
# Bentuk lonceng yang lebih fleksibel (parameter kemiringan b):
#   μ(x) = 1 / (1 + |(x - c) / a|^(2b))
#
# Semakin besar b → sisi lebih curam (lebih mirip kotak).
# a menentukan lebar setengah, c menentukan pusat.

def gen_bell(x: Number, a: float, b: float, c: float) -> Number:
    """
    Generalized Bell membership function.

    Parameters
    ----------
    x : nilai input (scalar atau array)
    a : setengah-lebar kurva di titik membership = 0.5  (a > 0)
    b : kemiringan kurva (b > 0; semakin besar semakin curam)
    c : pusat kurva (membership = 1 pada x = c)

    Rumus: μ(x) = 1 / (1 + |(x - c) / a|^(2b))
    """
    x = np.asarray(x, dtype=float)
    # Gunakan clip agar tidak ada overflow pada exp besar
    term = np.abs((x - c) / a) ** (2 * b)
    result = 1.0 / (1.0 + term)
    return float(result) if result.ndim == 0 else result


# ===========================================================================
# Parameter Membership Function untuk Setiap Variabel Input
# ===========================================================================
# Semua variabel bertentang 0–100.
# Rentang semantik:
#   Rendah  ~ 0–40  (masalah kecil / tidak ada masalah)
#   Sedang  ~ 25–75 (masalah menengah)
#   Tinggi  ~ 60–100 (masalah besar)
#
# Overlap dirancang ~15–25 unit agar transisi halus.

MF_PARAMS = {
    # ------------------------------------------------------------------ X1
    # X1 Promosi
    # Rendah : Trapezoidal(a=0, b=0, c=25, d=45)
    # Sedang : Triangular(a=25, b=50, c=75)
    # Tinggi : Gaussian(mean=100, sigma=20)  → puncak di kanan, turun ke kiri
    "X1": {
        "Rendah": {"type": "trapezoidal", "params": (0,  0, 25, 45)},
        "Sedang": {"type": "triangular",  "params": (25, 50, 75)},
        "Tinggi": {"type": "gaussian",    "params": (85, 15)},   # mean=85, sigma=15; masih tinggi di 100
    },

    # ------------------------------------------------------------------ X2
    # X2 Jangkauan Pemasaran
    # Rendah : Triangular(a=-1, b=0, c=35)
    #   Catatan: a=-1 agar x=0 mendapat μ=1 (puncak tepat di 0 perlu sisi kiri).
    #   Secara fungsional identik dengan "puncak di 0, turun ke 35".
    # Sedang : Gaussian(mean=50, sigma=18)
    # Tinggi : GenBell(a=20, b=2.5, c=90)
    "X2": {
        "Rendah": {"type": "triangular",  "params": (-1, 0, 35)},
        "Sedang": {"type": "gaussian",    "params": (50, 18)},
        "Tinggi": {"type": "gen_bell",    "params": (20, 2.5, 90)},
    },

    # ------------------------------------------------------------------ X3
    # X3 Daya Tarik Produk
    # Rendah : Gaussian(mean=0, sigma=15)
    # Sedang : GenBell(a=18, b=2, c=50)
    # Tinggi : Trapezoidal(a=60, b=78, c=100, d=100)
    "X3": {
        "Rendah": {"type": "gaussian",    "params": (10, 18)},
        "Sedang": {"type": "gen_bell",    "params": (20, 2, 50)},
        "Tinggi": {"type": "trapezoidal", "params": (60, 78, 100, 100)},
    },

    # ------------------------------------------------------------------ X4
    # X4 Penetapan Harga
    # Rendah : GenBell(a=18, b=2, c=10)
    # Sedang : Trapezoidal(a=25, b=38, c=62, d=75)
    # Tinggi : Triangular(a=60, b=100, c=100)   → puncak di 100
    "X4": {
        "Rendah": {"type": "gen_bell",    "params": (18, 2, 10)},
        "Sedang": {"type": "trapezoidal", "params": (25, 38, 62, 75)},
        "Tinggi": {"type": "triangular",  "params": (60, 100, 100)},
    },

    # ------------------------------------------------------------------ X5
    # X5 Ketepatan Target Pasar (distribusi sama dengan X1)
    # Rendah : Trapezoidal(a=0, b=0, c=25, d=45)
    # Sedang : Triangular(a=25, b=50, c=75)
    # Tinggi : Gaussian(mean=85, sigma=15)
    "X5": {
        "Rendah": {"type": "trapezoidal", "params": (0,  0, 25, 45)},
        "Sedang": {"type": "triangular",  "params": (25, 50, 75)},
        "Tinggi": {"type": "gaussian",    "params": (85, 15)},
    },

    # ------------------------------------------------------------------ X6
    # X6 Loyalitas Pelanggan
    # Rendah : Triangular(a=-1, b=0, c=35)
    #   Catatan: a=-1 agar x=0 mendapat μ=1 secara benar.
    # Sedang : GenBell(a=20, b=2, c=50)
    # Tinggi : Trapezoidal(a=60, b=78, c=100, d=100)
    "X6": {
        "Rendah": {"type": "triangular",  "params": (-1, 0, 35)},
        "Sedang": {"type": "gen_bell",    "params": (20, 2, 50)},
        "Tinggi": {"type": "trapezoidal", "params": (60, 78, 100, 100)},
    },
}

# ===========================================================================
# Parameter Membership Function untuk Output (Prioritas Perbaikan Pemasaran)
# ===========================================================================
# Digunakan oleh Mamdani (himpunan fuzzy output).
# Rentang output: 0–100
#   Rendah : Trapezoidal(0, 0, 25, 45)
#   Sedang : Triangular(30, 50, 70)
#   Tinggi : Trapezoidal(55, 75, 100, 100)

MF_OUTPUT_PARAMS = {
    "Rendah": {"type": "trapezoidal", "params": (0,  0,  25, 45)},
    "Sedang": {"type": "triangular",  "params": (30, 50, 70)},
    "Tinggi": {"type": "trapezoidal", "params": (55, 75, 100, 100)},
}

# ===========================================================================
# Fungsi Dispatcher — Hitung Derajat Keanggotaan
# ===========================================================================

def membership(mf_def: dict, x: Number) -> Number:
    """
    Menghitung derajat keanggotaan x berdasarkan definisi MF.

    Parameters
    ----------
    mf_def : dict dengan kunci 'type' dan 'params'
    x      : nilai input

    Returns
    -------
    float : derajat keanggotaan dalam [0, 1]
    """
    mf_type = mf_def["type"]
    params  = mf_def["params"]

    if mf_type == "trapezoidal":
        return trapezoidal(x, *params)
    elif mf_type == "triangular":
        return triangular(x, *params)
    elif mf_type == "gaussian":
        return gaussian(x, *params)
    elif mf_type == "gen_bell":
        return gen_bell(x, *params)
    else:
        raise ValueError(f"Tipe MF tidak dikenal: {mf_type}")


def fuzzify_input(var_id: str, x: float) -> dict:
    """
    Fuzzifikasi satu variabel: menghitung derajat keanggotaan untuk semua
    himpunan fuzzy (Rendah, Sedang, Tinggi).

    Parameters
    ----------
    var_id : 'X1' .. 'X6'
    x      : nilai crisp input (0–100)

    Returns
    -------
    dict: {'Rendah': float, 'Sedang': float, 'Tinggi': float}
    """
    params = MF_PARAMS[var_id]
    return {
        label: float(membership(mf_def, x))
        for label, mf_def in params.items()
    }


def fuzzify_all(inputs: dict) -> dict:
    """
    Fuzzifikasi semua variabel input sekaligus.

    Parameters
    ----------
    inputs : {'X1': float, 'X2': float, ..., 'X6': float}

    Returns
    -------
    dict: {'X1': {'Rendah': ..., 'Sedang': ..., 'Tinggi': ...}, ...}
    """
    return {var_id: fuzzify_input(var_id, val) for var_id, val in inputs.items()}
