"""
Kode asli AnFreq Studio dari notebook Colab (sel ke-2), tanpa perubahan rumus.
Disesuaikan hanya: theme/css dipindah ke launch() (Gradio 6), dan launch()
dipanggil dari anfreq_app.py agar tampil di jendela aplikasi.
"""
import matplotlib
matplotlib.use("Agg")

import gradio as gr
import pandas as pd
import numpy as np
import scipy.stats as stats
import matplotlib.pyplot as plt

# Tabel Empiris Gumbel Yn dan Sn (Standar Hidrologi Indonesia)
YN_TABLE = {
    10: 0.4952, 11: 0.4996, 12: 0.5035, 13: 0.5070, 14: 0.5100, 15: 0.5128, 16: 0.5157, 17: 0.5181, 18: 0.5202, 19: 0.5220,
    20: 0.5236, 21: 0.5252, 22: 0.5268, 23: 0.5283, 24: 0.5296, 25: 0.5300, 26: 0.5311, 27: 0.5321, 28: 0.5332, 29: 0.5343,
    30: 0.5362, 40: 0.5436, 50: 0.5485, 60: 0.5521, 70: 0.5548, 80: 0.5569, 90: 0.5586, 100: 0.5600
}

SN_TABLE = {
    10: 0.9496, 11: 0.9676, 12: 0.9833, 13: 0.9971, 14: 1.0095, 15: 1.0206, 16: 1.0316, 17: 1.0411, 18: 1.0493, 19: 1.0565,
    20: 1.0628, 21: 1.0696, 22: 1.0754, 23: 1.0811, 24: 1.0864, 25: 1.0915, 26: 1.0961, 27: 1.1004, 28: 1.1047, 29: 1.1086,
    30: 1.1124, 40: 1.1413, 50: 1.1607, 60: 1.1747, 70: 1.1854, 80: 1.1938, 90: 1.2007, 100: 1.2065
}

def get_yn_sn(n_val):
    keys = sorted(YN_TABLE.keys())
    if n_val in YN_TABLE:
        return YN_TABLE[n_val], SN_TABLE[n_val]
    if n_val < keys[0]:
        return YN_TABLE[keys[0]], SN_TABLE[keys[0]]
    if n_val > keys[-1]:
        return 0.5772, 1.28255
    yn = float(np.interp(n_val, keys, [YN_TABLE[k] for k in keys]))
    sn = float(np.interp(n_val, keys, [SN_TABLE[k] for k in keys]))
    return yn, sn

# Storage internal hasil kalkulasi
current_cache = {}

def analisa_hidrologi_lengkap(file_obj, teks_input):
    global current_cache

    # 1. Parsing Data Input
    try:
        if file_obj is not None:
            df_in = pd.read_csv(file_obj.name)
            col = df_in.select_dtypes(include=[np.number]).columns[0]
            data = df_in[col].dropna().values
        elif teks_input.strip():
            lines = teks_input.strip().split('\n')
            data = np.array([float(x.strip()) for x in lines if x.strip()])
        else:
            return pd.DataFrame(), pd.DataFrame(), pd.DataFrame(), None, gr.Dropdown(choices=[]), "⚠️ **Peringatan**: Mohon masukkan data curah hujan.", pd.DataFrame()
    except Exception as e:
        return pd.DataFrame(), pd.DataFrame(), pd.DataFrame(), None, gr.Dropdown(choices=[]), f"⚠️ **Error**: {str(e)}", pd.DataFrame()

    if len(data) < 10:
        return pd.DataFrame(), pd.DataFrame(), pd.DataFrame(), None, gr.Dropdown(choices=[]), "⚠️ **Peringatan**: Jumlah data curah hujan minimal harus 10 tahun pengamatan.", pd.DataFrame()

    n = len(data)
    x_bar = np.mean(data)
    s_x = np.std(data, ddof=1)

    log_data = np.log10(data)
    y_bar = np.mean(log_data)
    s_y = np.std(log_data, ddof=1)
    cs_y = (n * np.sum((log_data - y_bar)**3)) / ((n - 1) * (n - 2) * (s_y**3))

    # Parameter Statistik
    df_stat = pd.DataFrame({
        "Parameter Statistik": ["Jumlah Data (N)", "Rata-rata (Mean Xbar)", "Simpangan Baku (Std Dev Sx)", "Rata-rata Log (Ybar)", "Simpangan Baku Log (Sy)", "Koefisien Kemencengan Log (Cs)"],
        "Nilai": [n, round(x_bar, 2), round(s_x, 2), round(y_bar, 4), round(s_y, 4), round(cs_y, 4)]
    })

    # 2. Curah Hujan Rancangan (4 Distribusi)
    return_periods = [2, 5, 10, 20, 25, 50, 100]
    yn_emp, sn_emp = get_yn_sn(n)

    r_normal, r_lognormal, r_gumbel, r_lp3 = [], [], [], []

    for T in return_periods:
        p = 1 - 1/T
        k_norm = stats.norm.ppf(p)

        # Normal & Log Normal
        r_normal.append(x_bar + k_norm * s_x)
        r_lognormal.append(10 ** (y_bar + k_norm * s_y))

        # Gumbel
        yt = -np.log(-np.log(p))
        k_gumbel = (yt - yn_emp) / sn_emp
        r_gumbel.append(x_bar + k_gumbel * s_x)

        # Log-Pearson Type III
        yt_lp3 = stats.pearson3.ppf(p, skew=cs_y, loc=y_bar, scale=s_y)
        r_lp3.append(10 ** yt_lp3)

    df_rekap = pd.DataFrame({
        "Kala Ulang (Tahun)": [f"T = {t}" for t in return_periods],
        "Normal (mm)": [round(v, 2) for v in r_normal],
        "Log Normal (mm)": [round(v, 2) for v in r_lognormal],
        "Log-Pearson III (mm)": [round(v, 2) for v in r_lp3],
        "Gumbel (mm)": [round(v, 2) for v in r_gumbel],
        "Nilai Maksimum (mm)": [round(max(a, b, c, d), 2) for a, b, c, d in zip(r_normal, r_lognormal, r_lp3, r_gumbel)]
    })

    # 3. Uji Kesesuaian Smirnov-Kolmogorov
    data_sorted = np.sort(data)
    log_sorted = np.log10(data_sorted)
    d_kritis = stats.ksone.ppf(0.95, n) if n <= 35 else 1.36 / np.sqrt(n)
    f_emp = np.arange(1, n + 1) / n

    d_norm = np.max(np.abs(f_emp - stats.norm.cdf((data_sorted - x_bar) / s_x)))
    d_lognorm = np.max(np.abs(f_emp - stats.norm.cdf((log_sorted - y_bar) / s_y)))
    f_teo_gumbel = np.exp(-np.exp(-((data_sorted - x_bar)/s_x * sn_emp + yn_emp)))
    d_gumbel = np.max(np.abs(f_emp - f_teo_gumbel))
    d_lp3 = np.max(np.abs(f_emp - stats.pearson3.cdf(log_sorted, skew=cs_y, loc=y_bar, scale=s_y)))

    dists_info = [
        ("Normal", d_norm, d_norm < d_kritis, r_normal),
        ("Log Normal", d_lognorm, d_lognorm < d_kritis, r_lognormal),
        ("Log-Pearson III", d_lp3, d_lp3 < d_kritis, r_lp3),
        ("Gumbel", d_gumbel, d_gumbel < d_kritis, r_gumbel)
    ]

    df_sk = pd.DataFrame({
        "Metode Distribusi": [d[0] for d in dists_info],
        "Δ D Maks (Hitung)": [round(d[1], 4) for d in dists_info],
        "D Kritis (α=5%)": [round(d_kritis, 3)] * 4,
        "Status Uji Smirnov-Kolmogorov": ["✅ Lolos / Diterima" if d[2] else "❌ Tidak Lolos" for d in dists_info]
    })

    current_cache = {
        "periods": return_periods,
        "data_dist": {d[0]: d[3] for d in dists_info}
    }

    # 4. Rekomendasi Distribusi
    passed_dists = [d for d in dists_info if d[2]]
    if passed_dists:
        best_dist = min(passed_dists, key=lambda x: x[1])
        teks_keputusan = (
            f"### 💧 Rekomendasi Distribusi Terbaik\n"
            f"Berdasarkan **Uji Smirnov-Kolmogorov**, metode **{best_dist[0]}** terpilih sebagai pilihan paling presisi. "
            f"Metode ini memiliki nilai simpangan terkecil (**Δ D_max = {round(best_dist[1], 4)}** < **D_kritis = {round(d_kritis, 3)}**)."
        )
        recommended_name = best_dist[0]
    else:
        best_dist = min(dists_info, key=lambda x: x[1])
        teks_keputusan = (
            f"### ⚠️ Rekomendasi Alternatif\n"
            f"Tidak ada metode yang memenuhi batas D_kritis secara sempurna. "
            f"Metode dengan simpangan terkecil adalah **{best_dist[0]}** (Δ D_max = {round(best_dist[1], 4)})."
        )
        recommended_name = best_dist[0]

    # 5. Plot Grafik Perbandingan
    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.plot(return_periods, r_normal, marker='o', linewidth=2, label='Normal', color='#0284c7')
    ax.plot(return_periods, r_lognormal, marker='s', linewidth=2, label='Log Normal', color='#0d9488')
    ax.plot(return_periods, r_lp3, marker='^', linewidth=2, label='Log-Pearson III', color='#d97706')
    ax.plot(return_periods, r_gumbel, marker='d', linewidth=2, label='Gumbel', color='#2563eb')
    ax.set_title('Kurva Curah Hujan Rancangan Periode Ulang', fontsize=12, fontweight='bold', pad=12)
    ax.set_xlabel('Kala Ulang T (Tahun)', fontsize=10, fontweight='bold')
    ax.set_ylabel('Curah Hujan Rancangan (mm)', fontsize=10, fontweight='bold')
    ax.set_xticks(return_periods)
    ax.grid(True, linestyle='--', alpha=0.6)
    ax.legend(frameon=True, facecolor='white', framealpha=0.9)
    plt.tight_layout()

    df_selected = update_tabel_terpilih(recommended_name)

    dropdown_update = gr.Dropdown(
        choices=["Normal", "Log Normal", "Log-Pearson III", "Gumbel"],
        value=recommended_name,
        interactive=True
    )

    return df_stat, df_rekap, df_sk, fig, dropdown_update, teks_keputusan, df_selected

def update_tabel_terpilih(nama_distribusi):
    if not current_cache or nama_distribusi not in current_cache.get("data_dist", {}):
        return pd.DataFrame()

    periods = current_cache["periods"]
    vals = current_cache["data_dist"][nama_distribusi]

    df_out = pd.DataFrame({
        "Kala Ulang (Tahun)": [f"T = {t}" for t in periods],
        f"Curah Hujan Rancangan Final [{nama_distribusi}] (mm)": [round(v, 2) for v in vals]
    })
    return df_out

# Custom CSS & Animations
custom_css = """
.gradio-container {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
}
.gr-button-primary {
    background: linear-gradient(135deg, #0284c7 0%, #1d4ed8 100%) !important;
    border: none !important;
    box-shadow: 0 4px 12px rgba(2, 132, 199, 0.35) !important;
}
.gr-button-primary:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 18px rgba(2, 132, 199, 0.45) !important;
}
.rain-banner {
    background: linear-gradient(135deg, #0f172a 0%, #1e3a8a 50%, #0369a1 100%);
    padding: 28px;
    border-radius: 16px;
    color: white;
    margin-bottom: 22px;
    box-shadow: 0 10px 20px rgba(0,0,0,0.2);
    position: relative;
    overflow: hidden;
}
.guide-box {
    background: #f0f9ff;
    border-left: 5px solid #0284c7;
    padding: 16px;
    border-radius: 8px;
    margin-bottom: 20px;
}
"""

html_header = """
<div class="rain-banner">
    <div style="position: absolute; right: 20px; top: -10px; opacity: 0.15;">
        <svg width="180" height="180" viewBox="0 0 24 24" fill="white">
            <path d="M12,2A7,7 0 0,0 5,9C5,14.25 12,22 12,22C12,22 19,14.25 19,9A7,7 0 0,0 12,2M12,4A5,5 0 0,1 17,9C17,11.88 14.12,16.19 12,18.88C9.88,16.19 7,11.88 7,9A5,5 0 0,1 12,4Z"/>
        </svg>
    </div>
    <div style="display: flex; align-items: center; gap: 15px;">
        <div style="font-size: 42px; background: rgba(255,255,255,0.15); padding: 10px 16px; border-radius: 14px; backdrop-filter: blur(5px);">
            🌧️
        </div>
        <div>
            <h1 style="margin: 0; color: #ffffff; font-size: 28px; font-weight: 800; letter-spacing: 0.5px;">AnFreq Studio</h1>
            <p style="margin: 6px 0 0 0; color: #bae6fd; font-size: 14px; font-weight: 400;">
                Aplikasi Analisis Frekuensi Curah Hujan untuk Perencanaan Drainase
            </p>
        </div>
    </div>
</div>
"""

html_footer = """
<div style="text-align: center; margin-top: 35px; padding: 22px; border-top: 1px solid #e2e8f0; background: #f8fafc; border-radius: 12px; color: #475569; font-size: 13px;">
    <p style="margin: 0; font-weight: 600; font-size: 14px; color: #1e293b;">
        🌧️ AnFreq Studio • Didesain & Dikembangkan oleh <span style="color: #0284c7; font-weight: 700;">Dr. Dian Pranata</span>
    </p>
    <p style="margin: 6px 0 0 0; font-size: 12px; color: #64748b;">
        Teknik Sipil - UKI Toraja
    </p>
</div>
"""

# Layout Utama Gradio
THEME = gr.themes.Soft(primary_hue="blue", neutral_hue="slate")

with gr.Blocks(title="AnFreq Studio") as demo:
    gr.HTML(html_header)

    # Petunjuk Penggunaan Utama (Tampil Langsung)
    with gr.Column(elem_classes=["guide-box"]):
        gr.Markdown(
            """
            ### 📖 Petunjuk Penggunaan Aplikasi:
            1. **Ketentuan Data**: Gunakan data **Curah Hujan Maksimum Harian Tahunan** (*Annual Maximum Daily Rainfall*) dengan panjang data **MINIMAL 10 TAHUN** pengamatan berturut-turut.
            2. **Metode Input**: Unggah file **CSV** atau masukkan angka langsung pada kolom teks (satu nilai per baris).
            3. **Proses**: Klik tombol **`⚡ Jalankan Analisis Hidrologi`** untuk menghitung statistik, 4 distribusi, dan Uji Smirnov-Kolmogorov.
            4. **Hasil Final**: Pilih distribusi terbaik hasil rekomendasi sistem pada menu *dropdown* di bagian bawah untuk melihat tabel angka curah hujan rancangan final.
            """
        )

    with gr.Tabs():
        with gr.TabItem("📊 Analisis Frekuensi Curah Hujan"):
            with gr.Row():
                with gr.Column(scale=1):
                    gr.Markdown("### 📥 Input Data Hidrologi")
                    gr.Info(
                        "📌 **Syarat Input**: Data WAJIB berupa **Curah Hujan Maksimum Harian Tahunan** (satuan **mm/hari**) "
                        "dengan panjang data **MINIMAL 10 TAHUN**."
                    )
                    file_input = gr.File(label="Upload File CSV", file_types=[".csv"])
                    text_input = gr.Textbox(
                        label="Atau Tempel Data Manual (1 Angka per Baris)",
                        value="105\n92\n96\n110\n120\n115\n125\n98\n100\n113",
                        lines=10
                    )
                    btn_process = gr.Button("⚡ Jalankan Analisis Hidrologi", variant="primary", size="lg")

                with gr.Column(scale=2):
                    out_stat = gr.Dataframe(label="1️⃣ Parameter Statistik Data Hujan")
                    out_rekap = gr.Dataframe(label="2️⃣ Rekapitulasi Curah Hujan Rancangan (mm)")
                    out_sk = gr.Dataframe(label="3️⃣ Uji Kesesuaian Smirnov-Kolmogorov")
                    out_plot = gr.Plot(label="4️⃣ Kurva Perbandingan Periode Ulang")

            gr.Markdown("---")
            out_keputusan = gr.Markdown()

            with gr.Row():
                pilih_distribusi = gr.Dropdown(
                    label="Pilih Distribusi Utama Perencanaan Drainase",
                    choices=["Normal", "Log Normal", "Log-Pearson III", "Gumbel"],
                    interactive=True
                )

            out_tabel_terpilih = gr.Dataframe(label="📌 Tabel Curah Hujan Rancangan Final (Digunakan Untuk Perhitungan Debit Flood Peak Q_rencana)")

        with gr.TabItem("📖 Panduan & Standar Metode"):
            gr.Markdown(
                """
                ### 📚 Landasan Teori & Standar Hidrologi Drainase

                * 💧 **Distribusi Normal**: Sesuai untuk data dengan Koefisien Kemencengan ($C_s \\approx 0$) dan Kurtosis ($C_k \\approx 3$).
                * 💧 **Distribusi Log Normal**: Menggunakan transformasi logaritma data hujan ($Y = \\log X$).
                * 💧 **Distribusi Gumbel**: Menggunakan faktor reduksi empiris ($Y_n$ dan $S_n$) berdasarkan jumlah data sampel ($N$).
                * 💧 **Distribusi Log-Pearson Tipe III**: Sangat fleksibel dan umum dipakai untuk standar perencanaan drainase perkotaan di Indonesia.
                * 📊 **Uji Smirnov-Kolmogorov**: Membandingkan selisih peluang empiris dan teoritis terhadap simpangan batas kritis $D_{kritis}$ pada taraf nyata $\\alpha = 5\\%$.
                """
            )

    gr.HTML(html_footer)

    # Event Handlers
    btn_process.click(
        fn=analisa_hidrologi_lengkap,
        inputs=[file_input, text_input],
        outputs=[out_stat, out_rekap, out_sk, out_plot, pilih_distribusi, out_keputusan, out_tabel_terpilih]
    )

    pilih_distribusi.change(
        fn=update_tabel_terpilih,
        inputs=[pilih_distribusi],
        outputs=[out_tabel_terpilih]
    )

