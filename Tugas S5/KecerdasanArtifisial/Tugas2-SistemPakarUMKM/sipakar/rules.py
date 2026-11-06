"""
SIPAKAR-HANDMADE — Fuzzy Rule Base
====================================
Mendefinisikan 24 aturan fuzzy yang unik untuk inferensi Mamdani, Tsukamoto,
dan Sugeno.

Format setiap aturan:
  {
    "no"       : int,              # nomor aturan (1–24)
    "if"       : {                 # kondisi anteseden
        "X1": str | None,          # 'Rendah' | 'Sedang' | 'Tinggi' | None (don't care)
        "X2": str | None,
        ...
        "X6": str | None,
    },
    "then"     : str,              # konsekuen: 'Rendah' | 'Sedang' | 'Tinggi'
    "group"    : str,              # 'Rendah' | 'Sedang' | 'Tinggi'
    "rationale": str,              # alasan aturan (dokumentasi)
  }

Prinsip desain aturan:
  - Masalah tinggi pada beberapa aspek krusial → prioritas Tinggi.
  - Campuran Sedang → prioritas Sedang atau Tinggi tergantung kombinasi.
  - Prioritas Rendah hanya jika kondisi pemasaran secara umum baik.
  - Tidak ada aturan duplikat (kondisi + konsekuen identik).
  - Variabel None berarti don't care (tidak mempengaruhi aktivasi aturan tersebut).

Karena dari 729 kemungkinan kombinasi 3^6 hanya 24 yang dicakup,
kondisi yang tidak terpicu akan menghasilkan fallback = 0.0 (tidak ada output).
Situasi ini ditangani transparan di modul inferensi.
"""

# ---------------------------------------------------------------------------
# 24 Aturan Fuzzy
# ---------------------------------------------------------------------------
# Dikelompokkan: 6 aturan Prioritas Rendah, 9 aturan Sedang, 9 aturan Tinggi.

RULES = [
    # ==================================================
    # KELOMPOK A — PRIORITAS RENDAH (6 aturan)
    # Kondisi: seluruh atau hampir seluruh aspek pemasaran baik.
    # ==================================================
    {
        "no": 1,
        "if": {
            "X1": "Rendah", "X2": "Rendah", "X3": "Rendah",
            "X4": "Rendah", "X5": "Rendah", "X6": "Rendah",
        },
        "then"     : "Rendah",
        "group"    : "Rendah",
        "rationale": "Semua aspek pemasaran dalam kondisi sangat baik; prioritas perbaikan sangat rendah. "
                     "Mencakup kondisi batas bawah (input mendekati 0) karena semua nilai masuk himpunan Rendah.",
    },
    {
        "no": 2,
        "if": {
            "X1": "Rendah", "X2": "Rendah", "X3": "Rendah",
            "X4": "Rendah", "X5": "Rendah", "X6": None,
        },
        "then"     : "Rendah",
        "group"    : "Rendah",
        "rationale": "Promosi, jangkauan, daya tarik, harga, dan target baik; loyalitas diabaikan (don't care).",
    },
    {
        "no": 3,
        "if": {
            "X1": "Rendah", "X2": "Rendah", "X3": "Rendah",
            "X4": None,     "X5": "Rendah", "X6": "Rendah",
        },
        "then"     : "Rendah",
        "group"    : "Rendah",
        "rationale": "Lima aspek utama baik; harga diabaikan — prioritas perbaikan masih rendah.",
    },
    {
        "no": 4,
        "if": {
            "X1": "Rendah", "X2": "Rendah", "X3": "Rendah",
            "X4": "Rendah", "X5": None,     "X6": "Rendah",
        },
        "then"     : "Rendah",
        "group"    : "Rendah",
        "rationale": "Promosi, jangkauan, daya tarik, harga, loyalitas baik; target diabaikan.",
    },
    {
        "no": 5,
        "if": {
            "X1": "Sedang", "X2": "Rendah", "X3": "Rendah",
            "X4": "Rendah", "X5": "Rendah", "X6": "Rendah",
        },
        "then"     : "Rendah",
        "group"    : "Rendah",
        "rationale": "Promosi sedikit bermasalah tetapi aspek lain sangat baik; prioritas perbaikan masih rendah.",
    },
    {
        "no": 6,
        "if": {
            "X1": "Rendah", "X2": "Sedang", "X3": "Rendah",
            "X4": "Rendah", "X5": "Rendah", "X6": "Rendah",
        },
        "then"     : "Rendah",
        "group"    : "Rendah",
        "rationale": "Jangkauan sedikit bermasalah tetapi seluruh aspek lain sangat baik; prioritas rendah.",
    },

    # ==================================================
    # KELOMPOK B — PRIORITAS SEDANG (9 aturan)
    # Kondisi: ada beberapa aspek dengan masalah sedang atau satu masalah besar.
    # ==================================================
    {
        "no": 7,
        "if": {
            "X1": "Sedang", "X2": "Sedang", "X3": "Rendah",
            "X4": "Rendah", "X5": "Rendah", "X6": "Rendah",
        },
        "then"     : "Sedang",
        "group"    : "Sedang",
        "rationale": "Dua aspek (promosi dan jangkauan) bermasalah sedang; perlu perhatian.",
    },
    {
        "no": 8,
        "if": {
            "X1": "Sedang", "X2": "Rendah", "X3": "Sedang",
            "X4": "Rendah", "X5": "Sedang", "X6": "Rendah",
        },
        "then"     : "Sedang",
        "group"    : "Sedang",
        "rationale": "Promosi, daya tarik, dan target bermasalah sedang; prioritas perbaikan sedang.",
    },
    {
        "no": 9,
        "if": {
            "X1": "Tinggi", "X2": "Rendah", "X3": "Rendah",
            "X4": "Rendah", "X5": "Rendah", "X6": "Rendah",
        },
        "then"     : "Sedang",
        "group"    : "Sedang",
        "rationale": "Hanya promosi yang sangat bermasalah; aspek lain baik — prioritas sedang karena promosi krusial.",
    },
    {
        "no": 10,
        "if": {
            "X1": "Rendah", "X2": "Tinggi", "X3": "Rendah",
            "X4": "Rendah", "X5": "Rendah", "X6": "Rendah",
        },
        "then"     : "Sedang",
        "group"    : "Sedang",
        "rationale": "Jangkauan sangat buruk saja; aspek lain baik — prioritas sedang karena jangkauan penting.",
    },
    {
        "no": 11,
        "if": {
            "X1": "Sedang", "X2": "Sedang", "X3": "Sedang",
            "X4": "Rendah", "X5": "Rendah", "X6": "Rendah",
        },
        "then"     : "Sedang",
        "group"    : "Sedang",
        "rationale": "Tiga aspek utama pemasaran (promosi, jangkauan, daya tarik) sedang bermasalah.",
    },
    {
        "no": 12,
        "if": {
            "X1": "Rendah", "X2": "Rendah", "X3": "Sedang",
            "X4": "Sedang", "X5": "Sedang", "X6": "Rendah",
        },
        "then"     : "Sedang",
        "group"    : "Sedang",
        "rationale": "Daya tarik, harga, dan target sedang bermasalah — kombinasi yang perlu ditangani.",
    },
    {
        "no": 13,
        "if": {
            "X1": "Rendah", "X2": "Rendah", "X3": "Rendah",
            "X4": "Tinggi", "X5": "Rendah", "X6": "Rendah",
        },
        "then"     : "Sedang",
        "group"    : "Sedang",
        "rationale": "Harga saja yang sangat bermasalah; aspek lain baik — prioritas sedang.",
    },
    {
        "no": 14,
        "if": {
            "X1": "Sedang", "X2": "Rendah", "X3": "Rendah",
            "X4": "Rendah", "X5": "Sedang", "X6": "Sedang",
        },
        "then"     : "Sedang",
        "group"    : "Sedang",
        "rationale": "Promosi, target pasar, dan loyalitas bermasalah sedang — perlu perhatian menyeluruh.",
    },
    {
        "no": 15,
        "if": {
            "X1": "Rendah", "X2": "Sedang", "X3": "Rendah",
            "X4": "Sedang", "X5": "Rendah", "X6": "Sedang",
        },
        "then"     : "Sedang",
        "group"    : "Sedang",
        "rationale": "Jangkauan, harga, dan loyalitas bermasalah sedang; kombinasi yang memerlukan perbaikan.",
    },

    # ==================================================
    # KELOMPOK C — PRIORITAS TINGGI (9 aturan)
    # Kondisi: banyak aspek bermasalah besar atau semua bermasalah.
    # ==================================================
    {
        "no": 16,
        "if": {
            "X1": "Tinggi", "X2": "Tinggi", "X3": "Tinggi",
            "X4": "Tinggi", "X5": "Tinggi", "X6": "Tinggi",
        },
        "then"     : "Tinggi",
        "group"    : "Tinggi",
        "rationale": "Semua aspek pemasaran sangat bermasalah; prioritas perbaikan sangat tinggi.",
    },
    {
        "no": 17,
        "if": {
            "X1": "Tinggi", "X2": "Tinggi", "X3": "Tinggi",
            "X4": "Sedang", "X5": "Sedang", "X6": "Sedang",
        },
        "then"     : "Tinggi",
        "group"    : "Tinggi",
        "rationale": "Tiga aspek utama pemasaran (promosi, jangkauan, daya tarik) sangat buruk — prioritas tinggi.",
    },
    {
        "no": 18,
        "if": {
            "X1": "Tinggi", "X2": "Sedang", "X3": "Tinggi",
            "X4": "Rendah", "X5": "Tinggi", "X6": "Sedang",
        },
        "then"     : "Tinggi",
        "group"    : "Tinggi",
        "rationale": "Promosi, daya tarik, dan target sangat buruk; kombinasi kritis untuk penjualan produk.",
    },
    {
        "no": 19,
        "if": {
            "X1": "Sedang", "X2": "Tinggi", "X3": "Sedang",
            "X4": "Tinggi", "X5": "Tinggi", "X6": "Sedang",
        },
        "then"     : "Tinggi",
        "group"    : "Tinggi",
        "rationale": "Jangkauan, harga, dan target sangat bermasalah; promosi dan loyalitas sedang — prioritas tinggi.",
    },
    {
        "no": 20,
        "if": {
            "X1": "Tinggi", "X2": "Tinggi", "X3": "Sedang",
            "X4": "Sedang", "X5": "Tinggi", "X6": "Tinggi",
        },
        "then"     : "Tinggi",
        "group"    : "Tinggi",
        "rationale": "Promosi, jangkauan, target, dan loyalitas sangat buruk — masalah pemasaran komprehensif.",
    },
    {
        "no": 21,
        "if": {
            "X1": "Sedang", "X2": "Sedang", "X3": "Tinggi",
            "X4": "Tinggi", "X5": "Sedang", "X6": "Tinggi",
        },
        "then"     : "Tinggi",
        "group"    : "Tinggi",
        "rationale": "Daya tarik, harga, dan loyalitas sangat buruk; kombinasi menyebabkan konversi rendah.",
    },
    {
        "no": 22,
        "if": {
            "X1": "Tinggi", "X2": "Tinggi", "X3": "Rendah",
            "X4": "Rendah", "X5": "Sedang", "X6": "Tinggi",
        },
        "then"     : "Tinggi",
        "group"    : "Tinggi",
        "rationale": "Promosi, jangkauan, loyalitas sangat buruk; meski produk dan harga baik, pemasaran lumpuh.",
    },
    {
        "no": 23,
        "if": {
            "X1": "Sedang", "X2": "Sedang", "X3": "Sedang",
            "X4": "Sedang", "X5": "Sedang", "X6": "Sedang",
        },
        "then"     : "Tinggi",
        "group"    : "Tinggi",
        "rationale": "Semua aspek bermasalah sedang; akumulasi masalah menyeluruh menghasilkan prioritas tinggi.",
    },
    {
        "no": 24,
        "if": {
            "X1": "Tinggi", "X2": "Tinggi", "X3": "Sedang",
            "X4": "Rendah", "X5": "Sedang", "X6": "Sedang",
        },
        "then"     : "Tinggi",
        "group"    : "Tinggi",
        "rationale": "Promosi dan jangkauan sangat buruk; daya tarik, target, dan loyalitas sedang; harga masih baik. "
                     "Kombinasi kritis menyebabkan kesulitan menjangkau konsumen baru.",
    },
]


# ---------------------------------------------------------------------------
# Fungsi Helper untuk Rule Base
# ---------------------------------------------------------------------------

def get_rules_by_group(group: str) -> list:
    """Mengembalikan aturan dengan konsekuen tertentu."""
    return [r for r in RULES if r["group"] == group]


def evaluate_rule_activation(rule: dict, fuzzified: dict) -> float:
    """
    Menghitung derajat aktivasi satu aturan (AND = MIN).

    Parameters
    ----------
    rule       : dict aturan dari RULES
    fuzzified  : hasil fuzzify_all — {'X1': {'Rendah': ..., ...}, ...}

    Returns
    -------
    float: derajat aktivasi [0, 1]; 0 jika tidak ada variabel yang cocok.
    """
    degrees = []
    for var_id, label in rule["if"].items():
        if label is None:
            continue  # don't care — tidak diperhitungkan
        deg = fuzzified.get(var_id, {}).get(label, 0.0)
        degrees.append(deg)

    if not degrees:
        return 0.0

    return min(degrees)  # AND = MIN


def evaluate_all_rules(fuzzified: dict) -> list:
    """
    Mengevaluasi semua aturan dan mengembalikan derajat aktivasinya.

    Returns
    -------
    list of dict:
        {
          'rule'      : dict  — aturan asli,
          'activation': float — derajat aktivasi,
        }
    """
    results = []
    for rule in RULES:
        activation = evaluate_rule_activation(rule, fuzzified)
        results.append({"rule": rule, "activation": activation})
    return results


def any_rule_active(activated_rules: list, threshold: float = 1e-9) -> bool:
    """Cek apakah setidaknya satu aturan aktif di atas threshold."""
    return any(r["activation"] > threshold for r in activated_rules)
