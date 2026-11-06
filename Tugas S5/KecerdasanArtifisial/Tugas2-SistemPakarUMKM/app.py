"""
SIPAKAR-HANDMADE
Sistem Pakar Analisis Permasalahan Pemasaran UMK Dompet & Tas Kulit Handmade

Antarmuka Streamlit — Versi 2.0 (Fuzzy Logic)
===============================================
Menjalankan:
  streamlit run app.py
"""

import streamlit as st
import numpy as np
import pandas as pd

# ---------------------------------------------------------------------------
# Import modul SIPAKAR
# ---------------------------------------------------------------------------
from sipakar.variables  import VARIABLES, LIKERT_SCALE, UNKNOWN
from sipakar.scoring    import calc_all_variables, extract_crisp_inputs, validate_completeness
from sipakar.membership import fuzzify_all, MF_PARAMS, MF_OUTPUT_PARAMS
from sipakar.rules      import RULES
from sipakar.mamdani    import mamdani_inference, format_mamdani_result
from sipakar.tsukamoto  import tsukamoto_inference, format_tsukamoto_result, TSUKAMOTO_MF
from sipakar.sugeno     import sugeno_inference, format_sugeno_result, SUGENO_CONSTANTS
from sipakar.charts     import (
    plot_input_mf, plot_output_mf, plot_tsukamoto_mf, plot_comparison_bar
)
from sipakar.testing    import run_all_tests, format_test_report, TEST_SCENARIOS

# ---------------------------------------------------------------------------
# Konfigurasi Halaman
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="SIPAKAR-HANDMADE",
    page_icon="🧵",
    layout="wide",
    initial_sidebar_state="expanded",
)

# CSS kustom
st.markdown("""
<style>
    .metric-card {
        background: #f8f9fa;
        border-left: 4px solid #1976D2;
        padding: 10px 15px;
        border-radius: 4px;
        margin: 5px 0;
    }
    .result-high   { background: #FFEBEE; border-left: 4px solid #F44336; }
    .result-medium { background: #FFF3E0; border-left: 4px solid #FF9800; }
    .result-low    { background: #E3F2FD; border-left: 4px solid #2196F3; }
    .rule-active   { color: #2E7D32; font-weight: bold; }
    .rule-inactive { color: #9E9E9E; }
    .section-header {
        font-size: 1.1em;
        font-weight: 700;
        color: #1A237E;
        border-bottom: 2px solid #1A237E;
        padding-bottom: 4px;
        margin-top: 20px;
    }
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Sidebar — Navigasi
# ---------------------------------------------------------------------------
with st.sidebar:
    st.image("https://img.icons8.com/fluency/96/leather-bag.png", width=80)
    st.title("SIPAKAR-HANDMADE")
    st.caption("Sistem Pakar Pemasaran UMK Dompet & Tas Kulit Handmade")
    st.markdown("---")
    page = st.radio(
        "🧭 Navigasi",
        [
            "📋 Analisis Utama",
            "📊 Membership Function",
            "📏 Fuzzy Rule Base",
            "🧪 Pengujian",
            "ℹ️ Tentang Sistem",
        ],
        label_visibility="collapsed",
    )
    st.markdown("---")
    st.caption("Versi 2.0 — Fuzzy Logic\n(Mamdani · Tsukamoto · Sugeno)")


# ===========================================================================
# Halaman 1 — Analisis Utama
# ===========================================================================
if page == "📋 Analisis Utama":
    st.title("📋 Analisis Permasalahan Pemasaran UMK")
    st.markdown(
        "Jawab **22 indikator** di bawah ini untuk mengevaluasi kondisi pemasaran UMK Anda. "
        "Pilih kondisi yang paling mendekati situasi nyata; semua skor menggambarkan **tingkat permasalahan** "
        "(0 = tidak ada masalah, 100 = masalah sangat besar)."
    )

    answers_raw = {}  # {var_id: [skor_atau_None, ...]}

    # -----------------------------------------------------------------------
    # Form input indikator
    # -----------------------------------------------------------------------
    with st.form("input_form"):
        for var in VARIABLES:
            var_id   = var["id"]
            var_name = var["name"]
            var_desc = var["desc"]

            with st.expander(f"**{var_id} — {var_name}**  ·  {var_desc}", expanded=True):
                scores_this_var = []
                for ind in var["indicators"]:
                    ind_id   = ind["id"]
                    ind_text = ind["text"]
                    opts     = ind["opts"]

                    # Opsi: "Belum Diketahui" + 5 pilihan Likert
                    display_opts = ["⬜ Belum Diketahui"] + [
                        f"{'⭕' if s==0 else '🟢' if s==25 else '🟡' if s==50 else '🟠' if s==75 else '🔴'} "
                        f"{label_txt} — {ctx}"
                        for (s, label_txt), ctx in zip(LIKERT_SCALE, opts)
                    ]

                    sel = st.radio(
                        label=f"**{ind_id}** · {ind_text}",
                        options=display_opts,
                        horizontal=False,
                        index=0,
                        key=f"radio_{ind_id}",
                    )

                    # Ambil nilai dari pilihan
                    if sel.startswith("⬜"):
                        scores_this_var.append(None)
                    else:
                        # Cari skor berdasarkan posisi dalam display_opts
                        idx = display_opts.index(sel) - 1  # kurangi 1 karena "Belum Diketahui"
                        scores_this_var.append(LIKERT_SCALE[idx][0])

                answers_raw[var_id] = scores_this_var

        submitted = st.form_submit_button(
            "🔍 Jalankan Analisis Fuzzy",
            use_container_width=True,
            type="primary",
        )

    # -----------------------------------------------------------------------
    # Kalkulasi dan Inferensi
    # -----------------------------------------------------------------------
    if submitted:
        calc_results = calc_all_variables(answers_raw)
        validation   = validate_completeness(calc_results)

        # Tampilkan peringatan
        if validation["warnings"]:
            for w in validation["warnings"]:
                if "[WAJIB]" in w:
                    st.error(w)
                else:
                    st.warning(w)

        if not validation["ready"]:
            st.error(
                "⚠ Analisis tidak dapat dijalankan karena satu atau lebih variabel "
                "tidak memiliki data sama sekali. Silakan isi minimal satu indikator "
                "untuk setiap variabel."
            )
            st.stop()

        crisp_inputs = extract_crisp_inputs(calc_results)
        fuzzified    = fuzzify_all(crisp_inputs)

        mamdani_res   = mamdani_inference(fuzzified)
        tsukamoto_res = tsukamoto_inference(fuzzified)
        sugeno_res    = sugeno_inference(fuzzified)

        # ==================================================================
        # Tampilan Hasil
        # ==================================================================
        st.markdown("---")
        st.header("📊 Hasil Analisis")

        # -- 1. Nilai Input Variabel
        st.subheader("1. Nilai Enam Variabel Input")
        cols = st.columns(6)
        for i, var in enumerate(VARIABLES):
            vid  = var["id"]
            name = var["name"]
            res  = calc_results[vid]
            val  = res["value"]
            with cols[i]:
                label = f"{vid}"
                if val is not None:
                    st.metric(label=label, value=f"{val:.1f}", help=name)
                else:
                    st.metric(label=label, value="N/A", help=name)
                st.caption(name)

        # -- 2. Fuzzifikasi
        st.subheader("2. Derajat Keanggotaan (Fuzzifikasi)")
        fuzz_data = []
        for var in VARIABLES:
            vid  = var["id"]
            name = var["name"]
            val  = crisp_inputs.get(vid)
            if val is None:
                continue
            degr = fuzzified[vid]
            fuzz_data.append({
                "Variabel": f"{vid} — {name}",
                "Nilai Input": f"{val:.2f}",
                "μ(Rendah)": f"{degr['Rendah']:.4f}",
                "μ(Sedang)": f"{degr['Sedang']:.4f}",
                "μ(Tinggi)": f"{degr['Tinggi']:.4f}",
            })
        st.dataframe(pd.DataFrame(fuzz_data), use_container_width=True, hide_index=True)

        # -- 3. Aktivasi Aturan
        st.subheader("3. Aktivasi Fuzzy Rules")
        rule_rows = []
        for item in mamdani_res["activated_rules"]:
            r     = item["rule"]
            alpha = item["activation"]
            cond_parts = []
            for vid, lbl in r["if"].items():
                if lbl is not None:
                    cond_parts.append(f"{vid}={lbl}")
            cond_str = " ∧ ".join(cond_parts)
            rule_rows.append({
                "No.": r["no"],
                "Kondisi (IF)": cond_str,
                "Konsekuen (THEN)": r["then"],
                "α (Aktivasi)": f"{alpha:.4f}",
                "Aktif?": "✅" if alpha > 1e-9 else "—",
            })
        df_rules = pd.DataFrame(rule_rows)
        # Highlight aturan yang aktif
        def _style_active(row):
            if row["Aktif?"] == "✅":
                return ["background-color: #E8F5E9"] * len(row)
            return [""] * len(row)
        styled = df_rules.style.apply(_style_active, axis=1)
        st.dataframe(styled, use_container_width=True, hide_index=True)

        n_active = sum(1 for item in mamdani_res["activated_rules"] if item["activation"] > 1e-9)
        st.caption(f"Aturan aktif: **{n_active}** dari **{len(RULES)}** aturan")

        if n_active == 0:
            st.warning(
                "⚠ Tidak ada aturan yang aktif untuk kombinasi input ini. "
                "Lihat seksi 'Keterbatasan Sistem' di halaman Tentang untuk penjelasan lebih lanjut."
            )

        # -- 4. Hasil Ketiga Metode
        st.subheader("4. Hasil Inferensi Fuzzy")

        col1, col2, col3 = st.columns(3)

        def _card_class(cat):
            if cat == "Tinggi":  return "result-high"
            if cat == "Sedang": return "result-medium"
            return "result-low"

        def _emoji(cat):
            return {"Rendah": "🟢", "Sedang": "🟡", "Tinggi": "🔴"}.get(cat, "⚫")

        for col, label, res in [
            (col1, "Mamdani",   mamdani_res),
            (col2, "Tsukamoto", tsukamoto_res),
            (col3, "Sugeno",    sugeno_res),
        ]:
            with col:
                out = res["output"]
                cat = res["category"]
                css = _card_class(cat)
                em  = _emoji(cat)
                if out is not None:
                    st.markdown(
                        f'<div class="metric-card {css}">'
                        f'<h4>{label}</h4>'
                        f'<h2>{out:.2f}</h2>'
                        f'<p>{em} Prioritas <b>{cat}</b></p>'
                        f'</div>',
                        unsafe_allow_html=True,
                    )
                else:
                    st.markdown(
                        f'<div class="metric-card">'
                        f'<h4>{label}</h4>'
                        f'<h2>N/A</h2>'
                        f'<p>⚫ Tidak ada aturan aktif</p>'
                        f'</div>',
                        unsafe_allow_html=True,
                    )
                if res.get("warning"):
                    st.caption(res["warning"])

        # -- 5. Tabel Perbandingan
        st.subheader("5. Tabel Perbandingan Ketiga Metode")
        compare_rows = []
        for label, res in [("Mamdani", mamdani_res), ("Tsukamoto", tsukamoto_res), ("Sugeno", sugeno_res)]:
            out = res["output"]
            compare_rows.append({
                "Metode"       : label,
                "Output (0–100)": f"{out:.4f}" if out is not None else "N/A",
                "Kategori"     : res["category"] or "N/A",
                "Aturan Aktif" : str(sum(1 for it in res["activated_rules"] if it.get("activation", 0) > 1e-9)),
                "Status"       : "✅ OK" if out is not None else "⚠ No Active Rule",
            })
        st.dataframe(pd.DataFrame(compare_rows), use_container_width=True, hide_index=True)

        # Selisih
        outputs = {
            "Mamdani"  : mamdani_res["output"],
            "Tsukamoto": tsukamoto_res["output"],
            "Sugeno"   : sugeno_res["output"],
        }
        valid_out = {k: v for k, v in outputs.items() if v is not None}
        if len(valid_out) >= 2:
            keys = list(valid_out.keys())
            diff_rows = []
            for i in range(len(keys)):
                for j in range(i + 1, len(keys)):
                    d = abs(valid_out[keys[i]] - valid_out[keys[j]])
                    diff_rows.append({
                        "Pasangan Metode": f"{keys[i]} vs {keys[j]}",
                        "Selisih Absolut" : f"{d:.4f}",
                    })
            st.caption("Perbedaan numerik antar-metode:")
            st.dataframe(pd.DataFrame(diff_rows), use_container_width=True, hide_index=True)

        st.info(
            "**Mengapa ketiga metode menghasilkan nilai berbeda?**  \n"
            "Meskipun menggunakan input dan rule base yang sama, metode berbeda dalam cara "
            "merepresentasikan dan menghitung output:  \n"
            "• **Mamdani** menggunakan defuzzifikasi centroid dari kurva agregasi (terintegrasi).  \n"
            "• **Tsukamoto** menginversi MF monoton per aturan lalu merata-ratakan berbobot.  \n"
            "• **Sugeno** menggunakan konstanta tetap per kategori dan merata-ratakan berbobot.  \n"
            "Perbedaan terbesar terjadi ketika banyak aturan aktif dengan kategori campuran."
        )

        # -- 6. Rekomendasi
        st.subheader("6. Rekomendasi Prioritas Perbaikan")
        cats = [r["category"] for r in [mamdani_res, tsukamoto_res, sugeno_res] if r["category"]]
        if cats:
            from collections import Counter
            majority = Counter(cats).most_common(1)[0][0]
            recs = {
                "Rendah": "✅ Kondisi pemasaran relatif baik. Pertahankan konsistensi dan lanjutkan strategi yang sudah berjalan.",
                "Sedang": "⚠️ Terdapat beberapa aspek pemasaran yang perlu diperbaiki. Prioritaskan variabel dengan nilai input tertinggi.",
                "Tinggi": "🚨 Pemasaran memerlukan perbaikan segera dan komprehensif. Fokus pada aspek dengan masalah terbesar terlebih dahulu.",
            }
            st.markdown(f"**Konsensus Ketiga Metode: Prioritas {majority}**")
            st.markdown(recs.get(majority, ""))

            # Aspek yang paling bermasalah
            top_issues = sorted(
                [(v["id"], v["name"], crisp_inputs.get(v["id"], 0)) for v in VARIABLES if v["id"] in crisp_inputs],
                key=lambda x: -x[2]
            )
            st.markdown("**Aspek dengan masalah terbesar (urut):**")
            for rank, (vid, name, val) in enumerate(top_issues, 1):
                bar_width = int(val)
                bar_color = "#F44336" if val >= 65 else "#FF9800" if val >= 40 else "#4CAF50"
                st.markdown(
                    f"{rank}. **{vid} — {name}**: `{val:.1f}` "
                    f"{'🔴' if val>=65 else '🟡' if val>=40 else '🟢'}"
                )

        # -- 7. Grafik Agregasi Mamdani
        st.subheader("7. Visualisasi Kurva Agregasi Mamdani")
        fig_out = plot_output_mf(mamdani_res)
        st.pyplot(fig_out)

        # -- 8. Grafik MF Input (dengan nilai saat ini)
        st.subheader("8. Visualisasi Membership Function Input")
        fig_in = plot_input_mf(crisp_inputs)
        st.pyplot(fig_in)

        # -- 9. Bar chart perbandingan
        st.subheader("9. Perbandingan Output Ketiga Metode")
        fig_bar = plot_comparison_bar({
            "Mamdani"  : mamdani_res,
            "Tsukamoto": tsukamoto_res,
            "Sugeno"   : sugeno_res,
        })
        st.pyplot(fig_bar)

        # -- 10. Detail Tsukamoto
        with st.expander("🔍 Detail Perhitungan Tsukamoto (z_i per aturan)"):
            if tsukamoto_res["has_active_rule"]:
                tsu_rows = []
                for item in tsukamoto_res["activated_rules"]:
                    alpha = item["activation"]
                    if alpha > 1e-9:
                        r = item["rule"]
                        tsu_rows.append({
                            "Rule": r["no"],
                            "Konsekuen": r["then"],
                            "α (aktivasi)": f"{alpha:.4f}",
                            "z_i (crisp dari inversi)": f"{item['z_i']:.4f}",
                            "α × z_i": f"{alpha * item['z_i']:.4f}",
                        })
                if tsu_rows:
                    st.dataframe(pd.DataFrame(tsu_rows), use_container_width=True, hide_index=True)
                total_a = sum(it["activation"] for it in tsukamoto_res["activated_rules"] if it["activation"] > 1e-9)
                st.markdown(f"**Σ α = {total_a:.4f}**  |  **z* = {tsukamoto_res['output']:.4f}**")
            else:
                st.warning(tsukamoto_res.get("warning", "Tidak ada aturan aktif."))

        # -- 11. Detail Sugeno
        with st.expander("🔍 Detail Perhitungan Sugeno (k_i × α per aturan)"):
            if sugeno_res["has_active_rule"]:
                sug_rows = []
                for item in sugeno_res["activated_rules"]:
                    alpha = item["activation"]
                    if alpha > 1e-9:
                        r = item["rule"]
                        sug_rows.append({
                            "Rule": r["no"],
                            "Konsekuen": r["then"],
                            "k_i (konstanta)": f"{item['k_i']:.1f}",
                            "α (aktivasi)": f"{alpha:.4f}",
                            "α × k_i": f"{item['weight']:.4f}",
                        })
                if sug_rows:
                    st.dataframe(pd.DataFrame(sug_rows), use_container_width=True, hide_index=True)
                total_a = sum(it["activation"] for it in sugeno_res["activated_rules"] if it["activation"] > 1e-9)
                st.markdown(f"**Σ α = {total_a:.4f}**  |  **z* = {sugeno_res['output']:.4f}**")
            else:
                st.warning(sugeno_res.get("warning", "Tidak ada aturan aktif."))


# ===========================================================================
# Halaman 2 — Membership Function
# ===========================================================================
elif page == "📊 Membership Function":
    st.title("📊 Visualisasi Membership Function")
    st.markdown(
        "Halaman ini menampilkan bentuk fungsi keanggotaan untuk setiap variabel "
        "input dan output sistem SIPAKAR-HANDMADE."
    )

    tab1, tab2, tab3 = st.tabs(["Input (6 Variabel)", "Output Mamdani", "Output Tsukamoto (Monoton)"])

    with tab1:
        st.subheader("Membership Function Variabel Input")
        st.markdown(
            "Distribusi bentuk MF:\n"
            "- **X1 Promosi**: Trapezoidal | Triangular | Gaussian\n"
            "- **X2 Jangkauan**: Triangular | Gaussian | Gen. Bell\n"
            "- **X3 Daya Tarik**: Gaussian | Gen. Bell | Trapezoidal\n"
            "- **X4 Harga**: Gen. Bell | Trapezoidal | Triangular\n"
            "- **X5 Target**: Trapezoidal | Triangular | Gaussian\n"
            "- **X6 Loyalitas**: Triangular | Gen. Bell | Trapezoidal\n"
        )
        fig = plot_input_mf()
        st.pyplot(fig)

        with st.expander("📋 Parameter Lengkap MF Input"):
            param_rows = []
            var_meta = {v["id"]: v["name"] for v in VARIABLES}
            for var_id, sets in MF_PARAMS.items():
                for label, mf_def in sets.items():
                    param_rows.append({
                        "Variabel"   : f"{var_id} — {var_meta[var_id]}",
                        "Himpunan"   : label,
                        "Tipe MF"    : mf_def["type"].replace("_", " ").title(),
                        "Parameter"  : str(mf_def["params"]),
                    })
            st.dataframe(pd.DataFrame(param_rows), use_container_width=True, hide_index=True)

    with tab2:
        st.subheader("Membership Function Output — Metode Mamdani")
        st.markdown(
            "MF output Mamdani berbentuk himpunan fuzzy:\n"
            "- **Rendah**: Trapezoidal (0, 0, 25, 45)\n"
            "- **Sedang**: Triangular (30, 50, 70)\n"
            "- **Tinggi**: Trapezoidal (55, 75, 100, 100)\n"
        )
        fig_out = plot_output_mf()
        st.pyplot(fig_out)

    with tab3:
        st.subheader("MF Output Monoton — Metode Tsukamoto")
        st.markdown(
            "Tsukamoto memerlukan MF output yang **monoton** agar bisa diinversi:\n"
            "- **Rendah**: Monoton Turun — a=0, b=45\n"
            "- **Sedang**: Monoton Naik  — a=30, b=70\n"
            "- **Tinggi**: Monoton Naik  — a=55, b=100\n\n"
            "Inversi: `z = b - α*(b-a)` (turun) atau `z = a + α*(b-a)` (naik)"
        )
        fig_tsu = plot_tsukamoto_mf()
        st.pyplot(fig_tsu)


# ===========================================================================
# Halaman 3 — Fuzzy Rule Base
# ===========================================================================
elif page == "📏 Fuzzy Rule Base":
    st.title("📏 Fuzzy Rule Base — 24 Aturan")
    st.markdown(
        f"Sistem menggunakan **24 aturan fuzzy unik** dari {3**6:,} kemungkinan kombinasi 3⁶. "
        "Kondisi input yang tidak terpicu oleh aturan manapun akan menghasilkan output = None "
        "dan ditangani secara transparan."
    )

    # Tabel aturan
    group_filter = st.selectbox(
        "Filter berdasarkan Prioritas:",
        ["Semua", "Rendah", "Sedang", "Tinggi"],
    )

    rule_rows = []
    for r in RULES:
        if group_filter != "Semua" and r["group"] != group_filter:
            continue
        cond_parts = []
        for vid, lbl in r["if"].items():
            if lbl is not None:
                cond_parts.append(f"{vid}={lbl}")
            else:
                cond_parts.append(f"{vid}=*")
        cond_str = " ∧ ".join(cond_parts)
        rule_rows.append({
            "No.": r["no"],
            "IF (Anteseden)"  : cond_str,
            "THEN (Konsekuen)": r["then"],
            "Grup Prioritas"  : r["group"],
            "Alasan"          : r["rationale"],
        })
    st.dataframe(pd.DataFrame(rule_rows), use_container_width=True, hide_index=True, height=600)

    st.markdown("---")
    st.subheader("Distribusi Aturan per Kelompok")
    from collections import Counter
    group_counts = Counter(r["group"] for r in RULES)
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("🟢 Prioritas Rendah", f"{group_counts.get('Rendah', 0)} aturan")
    with col2:
        st.metric("🟡 Prioritas Sedang", f"{group_counts.get('Sedang', 0)} aturan")
    with col3:
        st.metric("🔴 Prioritas Tinggi", f"{group_counts.get('Tinggi', 0)} aturan")

    st.markdown("---")
    st.subheader("Simulasi Cepat — Cek Aktivasi Aturan")
    st.markdown("Masukkan nilai input untuk melihat aturan mana yang aktif tanpa menjalankan inferensi penuh.")

    sim_cols = st.columns(6)
    sim_vals = {}
    for i, var in enumerate(VARIABLES):
        with sim_cols[i]:
            v = st.slider(
                f"{var['id']}",
                0, 100, 50,
                key=f"sim_{var['id']}",
                help=var["name"],
            )
            sim_vals[var["id"]] = v

    if st.button("🔎 Cek Aktivasi"):
        from sipakar.rules import evaluate_all_rules
        fuzz_sim = fuzzify_all(sim_vals)
        act_sim  = evaluate_all_rules(fuzz_sim)
        active   = [(item["rule"]["no"], item["activation"], item["rule"]["then"])
                    for item in act_sim if item["activation"] > 1e-9]
        if active:
            st.success(f"**{len(active)} aturan aktif:**")
            for no, alpha, then in sorted(active, key=lambda x: -x[1]):
                st.write(f"  Rule {no}: α = {alpha:.4f} → {then}")
        else:
            st.warning(
                "Tidak ada aturan yang aktif untuk kombinasi input ini. "
                "Ini adalah perilaku yang diharapkan dan transparan — bukan nilai palsu."
            )


# ===========================================================================
# Halaman 4 — Pengujian
# ===========================================================================
elif page == "🧪 Pengujian":
    st.title("🧪 Pengujian Program")
    st.markdown(
        "Halaman ini menjalankan **8 skenario pengujian** menggunakan ketiga metode "
        "dan memvalidasi bahwa tidak ada NaN, Inf, atau pembagian nol."
    )

    if st.button("▶ Jalankan Semua Skenario Pengujian", type="primary"):
        with st.spinner("Menjalankan pengujian..."):
            results = run_all_tests()

        st.success("✅ Pengujian selesai.")

        for res in results:
            sc  = res["scenario"]
            mam = res["mamdani"]
            tsu = res["tsukamoto"]
            sug = res["sugeno"]
            val = res["validation"]

            with st.expander(
                f"**[{sc['id']}] {sc['name']}** — "
                f"{'✅ PASS' if val['all_ok'] else '❌ FAIL'}",
                expanded=True,
            ):
                st.caption(sc["desc"])
                st.write("**Input:**", sc["inputs"])

                col1, col2, col3 = st.columns(3)
                for col, label, r in [(col1,"Mamdani",mam),(col2,"Tsukamoto",tsu),(col3,"Sugeno",sug)]:
                    with col:
                        out = r["output"]
                        cat = r["category"]
                        if out is not None:
                            st.metric(label=label, value=f"{out:.2f}", delta=cat)
                        else:
                            st.metric(label=label, value="N/A", delta="No Rule")
                        if r.get("warning"):
                            st.caption(r["warning"])

                # Bar chart
                fig_bar = plot_comparison_bar({"Mamdani": mam, "Tsukamoto": tsu, "Sugeno": sug})
                st.pyplot(fig_bar)

                st.caption(
                    f"Validasi: Mamdani={'✓' if val['mamdani_ok'] else '✗'} | "
                    f"Tsukamoto={'✓' if val['tsukamoto_ok'] else '✗'} | "
                    f"Sugeno={'✓' if val['sugeno_ok'] else '✗'}"
                )

        # Ringkasan
        all_pass = all(r["validation"]["all_ok"] for r in results)
        if all_pass:
            st.success("🎉 Semua skenario lulus validasi (tidak ada NaN/Inf/div-zero).")
        else:
            st.error("⚠ Ada skenario yang gagal validasi. Lihat detail di atas.")

    else:
        st.info("Klik tombol di atas untuk menjalankan pengujian.")

        # Tampilkan daftar skenario
        st.subheader("Daftar Skenario Pengujian")
        sc_rows = [{
            "ID": s["id"],
            "Nama": s["name"],
            "Deskripsi": s["desc"],
            "Ekspektasi": s["expected_range"],
            "Input": str(s["inputs"]),
        } for s in TEST_SCENARIOS]
        st.dataframe(pd.DataFrame(sc_rows), use_container_width=True, hide_index=True)


# ===========================================================================
# Halaman 5 — Tentang Sistem
# ===========================================================================
elif page == "ℹ️ Tentang Sistem":
    st.title("ℹ️ Tentang SIPAKAR-HANDMADE")

    st.markdown(r"""
## Deskripsi Program
**SIPAKAR-HANDMADE** (*Sistem Pakar Analisis Pemasaran Dompet & Tas Kulit Handmade*)
adalah sistem pendukung keputusan berbasis **Fuzzy Logic** untuk menganalisis permasalahan
pemasaran pada Usaha Mikro dan Kecil (UMK) yang memproduksi dompet dan tas kulit handmade.

Sistem ini merupakan versi kedua dari SIPAKAR, mengembangkan pendekatan
Forward Chaining / Backward Chaining menjadi tiga metode inferensi fuzzy:
**Mamdani**, **Tsukamoto**, dan **Sugeno**.

---
## Variabel Input (6 variabel, 22 indikator)
| ID | Variabel | Jumlah Indikator |
|---|---|---:|
| X1 | Promosi | 5 |
| X2 | Jangkauan Pemasaran | 3 |
| X3 | Daya Tarik Produk | 4 |
| X4 | Penetapan Harga | 3 |
| X5 | Ketepatan Target Pasar | 3 |
| X6 | Loyalitas Pelanggan | 4 |
| **Total** | | **22** |

---
## Perbedaan Mamdani, Tsukamoto, dan Sugeno

| Aspek | Mamdani | Tsukamoto | Sugeno |
|---|---|---|---|
| **Konsekuen** | Himpunan fuzzy | MF monoton | Konstanta |
| **Output aturan** | Himpunan terpotong | Nilai crisp dari inversi MF | Nilai konstanta |
| **Agregasi** | MAX kurva | Rata-rata terbobot z_i | Rata-rata terbobot k_i |
| **Defuzzifikasi** | Centroid | Tidak perlu (z_i sudah crisp) | Tidak perlu (k_i sudah crisp) |
| **Keunggulan** | Interpretasi intuitif | Efisien, selalu crisp | Paling cepat, analitis |
| **Kelemahan** | Paling lambat | Butuh MF monoton | Tidak fleksibel |

---
## Keterbatasan Sistem

> ⚠ **Cakupan Rule Base**: Sistem hanya memiliki **24 aturan** dari **729 kemungkinan** kombinasi
> kategori 6 input. Tidak semua kombinasi input tercakup. Ketika tidak ada aturan yang aktif,
> sistem melaporkan output = None secara transparan — bukan memberikan nilai palsu.

> ⚠ **Klaim Objektivitas**: Sistem ini adalah **alat bantu analisis awal**, bukan penilaian bisnis
> yang mutlak. Hasil bergantung pada keakuratan jawaban indikator yang diberikan pengguna.

> ⚠ **Skala Likert**: Skor Likert yang digunakan bersifat ordinal dan perkiraan. Transformasi
> ke skala 0–100 menggunakan titik tetap {0, 25, 50, 75, 100}.

---
## Cara Menjalankan
```bash
pip install streamlit matplotlib numpy pandas scipy
streamlit run app.py
```
    """)
