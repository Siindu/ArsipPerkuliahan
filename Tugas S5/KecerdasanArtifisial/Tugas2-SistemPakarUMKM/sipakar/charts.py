"""
SIPAKAR-HANDMADE — Grafik Membership Function
===============================================
Menghasilkan grafik matplotlib untuk:
  - 6 variabel input (MF input masing-masing)
  - Output (MF output Mamdani + agregasi)
  - MF monoton Tsukamoto
"""

import numpy as np
import matplotlib
matplotlib.use("Agg")  # backend non-interaktif agar kompatibel dengan Streamlit
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from sipakar.membership import membership, MF_PARAMS, MF_OUTPUT_PARAMS
from sipakar.tsukamoto  import monoton_turun, monoton_naik, TSUKAMOTO_MF
from sipakar.variables  import VARIABLES

# Palet warna untuk Rendah, Sedang, Tinggi
COLOR_MAP = {
    "Rendah": "#2196F3",   # biru
    "Sedang": "#FF9800",   # oranye
    "Tinggi": "#F44336",   # merah
}

X_RANGE = np.linspace(0, 100, 500)


def _plot_mf_set(ax, var_id: str, params_dict: dict, title: str,
                 highlight_x: float = None):
    """
    Menggambar kurva MF untuk satu set parameter (satu variabel / output).

    Parameters
    ----------
    ax           : matplotlib Axes
    var_id       : label untuk title
    params_dict  : {'Rendah': mf_def, 'Sedang': mf_def, 'Tinggi': mf_def}
    title        : judul subplot
    highlight_x  : jika diberikan, tampilkan garis vertikal dan derajat keanggotaan
    """
    patches = []
    for label, mf_def in params_dict.items():
        y = membership(mf_def, X_RANGE)
        color = COLOR_MAP.get(label, "gray")
        ax.plot(X_RANGE, y, color=color, linewidth=2, label=label)
        ax.fill_between(X_RANGE, y, alpha=0.1, color=color)
        patches.append(mpatches.Patch(color=color, label=label))

    if highlight_x is not None:
        ax.axvline(x=highlight_x, color="black", linestyle="--", linewidth=1.2,
                   label=f"x={highlight_x:.1f}")
        # Titik pada setiap kurva
        for label, mf_def in params_dict.items():
            deg = float(membership(mf_def, highlight_x))
            ax.plot(highlight_x, deg, "o", color=COLOR_MAP.get(label, "gray"),
                    markersize=6, zorder=5)

    ax.set_title(title, fontsize=11, pad=6)
    ax.set_xlabel("Nilai Input (0–100)", fontsize=9)
    ax.set_ylabel("Derajat Keanggotaan", fontsize=9)
    ax.set_xlim(0, 100)
    ax.set_ylim(-0.05, 1.1)
    ax.legend(loc="upper right", fontsize=8)
    ax.grid(True, alpha=0.3)
    ax.set_xticks(range(0, 101, 10))


def plot_input_mf(input_values: dict = None) -> plt.Figure:
    """
    Membuat figure dengan 6 subplot, satu per variabel input.

    Parameters
    ----------
    input_values : {'X1': float, ...} opsional; jika diberikan tampilkan garis vertikal.

    Returns
    -------
    matplotlib.Figure
    """
    fig, axes = plt.subplots(2, 3, figsize=(16, 9))
    fig.suptitle("SIPAKAR-HANDMADE — Membership Function Variabel Input",
                 fontsize=14, fontweight="bold", y=1.01)

    var_meta = {v["id"]: v["name"] for v in VARIABLES}

    for idx, (var_id, params_dict) in enumerate(MF_PARAMS.items()):
        ax    = axes[idx // 3][idx % 3]
        name  = var_meta.get(var_id, var_id)
        hx    = input_values.get(var_id) if input_values else None
        types = {lbl: d["type"] for lbl, d in params_dict.items()}
        type_str = " | ".join(
            f"{lbl}: {t.replace('_', ' ').title()}" for lbl, t in types.items()
        )
        _plot_mf_set(ax, var_id, params_dict,
                     title=f"{var_id} — {name}\n({type_str})",
                     highlight_x=hx)

    fig.tight_layout()
    return fig


def plot_output_mf(mamdani_result: dict = None) -> plt.Figure:
    """
    Menggambar MF output Mamdani beserta kurva agregasi (jika tersedia).

    Parameters
    ----------
    mamdani_result : dict hasil mamdani_inference (opsional)

    Returns
    -------
    matplotlib.Figure
    """
    fig, ax = plt.subplots(figsize=(10, 5))
    fig.suptitle("SIPAKAR-HANDMADE — Membership Function Output (Mamdani)",
                 fontsize=13, fontweight="bold")

    # Gambar MF output
    for label, mf_def in MF_OUTPUT_PARAMS.items():
        y = membership(mf_def, X_RANGE)
        color = COLOR_MAP.get(label, "gray")
        ax.plot(X_RANGE, y, color=color, linewidth=1.8, label=f"MF {label}",
                linestyle="--", alpha=0.6)

    # Gambar agregasi jika ada
    if mamdani_result and mamdani_result.get("has_active_rule"):
        agg_x = mamdani_result["aggregated_x"]
        agg_y = mamdani_result["aggregated_y"]
        ax.fill_between(agg_x, agg_y, alpha=0.35, color="#9C27B0", label="Agregasi")
        ax.plot(agg_x, agg_y, color="#9C27B0", linewidth=1.5, label="Kurva Agregasi")

        # Garis centroid
        crisp = mamdani_result["output"]
        if crisp is not None:
            ax.axvline(x=crisp, color="darkred", linewidth=2, linestyle="-",
                       label=f"Centroid = {crisp:.2f}")

    ax.set_xlabel("Prioritas Perbaikan (0–100)", fontsize=10)
    ax.set_ylabel("Derajat Keanggotaan", fontsize=10)
    ax.set_xlim(0, 100)
    ax.set_ylim(-0.05, 1.1)
    ax.legend(loc="upper right", fontsize=9)
    ax.grid(True, alpha=0.3)
    ax.set_xticks(range(0, 101, 10))

    fig.tight_layout()
    return fig


def plot_tsukamoto_mf() -> plt.Figure:
    """
    Menggambar MF output monoton Tsukamoto.

    Returns
    -------
    matplotlib.Figure
    """
    fig, ax = plt.subplots(figsize=(10, 5))
    fig.suptitle("SIPAKAR-HANDMADE — MF Output Monoton (Tsukamoto)",
                 fontsize=13, fontweight="bold")

    z = X_RANGE

    for label, params in TSUKAMOTO_MF.items():
        a, b   = params["a"], params["b"]
        color  = COLOR_MAP.get(label, "gray")
        z_valid = np.linspace(params["z_min"], params["z_max"], 500)

        if params["type"] == "monoton_turun":
            y = monoton_turun(z_valid, a, b)
            linestyle = "--"
        else:
            y = monoton_naik(z_valid, a, b)
            linestyle = "-"

        ax.plot(z_valid, y, color=color, linewidth=2.5, label=f"{label} ({params['type'].replace('_',' ')})",
                linestyle=linestyle)
        ax.fill_between(z_valid, y, alpha=0.1, color=color)

    ax.set_xlabel("Prioritas Perbaikan z (0–100)", fontsize=10)
    ax.set_ylabel("Derajat Keanggotaan μ(z)", fontsize=10)
    ax.set_xlim(0, 100)
    ax.set_ylim(-0.05, 1.1)
    ax.legend(loc="center right", fontsize=9)
    ax.grid(True, alpha=0.3)
    ax.set_xticks(range(0, 101, 10))

    ax.annotate("Monoton Turun → z kecil ketika α tinggi",
                xy=(22, 0.5), fontsize=8, color=COLOR_MAP["Rendah"])
    ax.annotate("Monoton Naik → z besar ketika α tinggi",
                xy=(60, 0.3), fontsize=8, color=COLOR_MAP["Tinggi"])

    fig.tight_layout()
    return fig


def plot_comparison_bar(results: dict) -> plt.Figure:
    """
    Bar chart perbandingan output ketiga metode.

    Parameters
    ----------
    results : {'Mamdani': float|None, 'Tsukamoto': float|None, 'Sugeno': float|None}
              Nilai bisa juga dict hasil inferensi (akan diambil 'output'-nya).

    Returns
    -------
    matplotlib.Figure
    """
    # Normalisasi input
    vals = {}
    for key in ["Mamdani", "Tsukamoto", "Sugeno"]:
        v = results.get(key)
        if isinstance(v, dict):
            v = v.get("output")
        vals[key] = v

    fig, ax = plt.subplots(figsize=(8, 5))
    fig.suptitle("Perbandingan Output Ketiga Metode Fuzzy",
                 fontsize=12, fontweight="bold")

    methods = list(vals.keys())
    values  = [vals[m] if vals[m] is not None else 0 for m in methods]
    colors  = ["#2196F3", "#FF9800", "#9C27B0"]
    bars    = ax.bar(methods, values, color=colors, alpha=0.8, edgecolor="black",
                     linewidth=0.8, width=0.5)

    for bar, val, m in zip(bars, values, methods):
        actual_val = vals[m]
        label_txt  = f"{actual_val:.2f}" if actual_val is not None else "N/A"
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 1.5,
                label_txt, ha="center", va="bottom", fontsize=12, fontweight="bold")

    # Zona kategori
    ax.axhspan(0,  40, alpha=0.04, color="#2196F3")
    ax.axhspan(40, 65, alpha=0.04, color="#FF9800")
    ax.axhspan(65, 100, alpha=0.04, color="#F44336")
    ax.text(102,  20, "Rendah", fontsize=8, color="#2196F3", va="center")
    ax.text(102,  52, "Sedang", fontsize=8, color="#FF9800", va="center")
    ax.text(102,  82, "Tinggi", fontsize=8, color="#F44336", va="center")

    ax.set_ylim(0, 115)
    ax.set_xlim(-0.5, 2.6)
    ax.set_ylabel("Prioritas Perbaikan Pemasaran (0–100)", fontsize=10)
    ax.set_xlabel("Metode Inferensi Fuzzy", fontsize=10)
    ax.grid(axis="y", alpha=0.3)
    ax.set_axisbelow(True)

    fig.tight_layout()
    return fig

