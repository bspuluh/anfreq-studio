# AnFreq Studio (aplikasi desktop)

Aplikasi analisis frekuensi curah hujan (Normal, Log Normal, Log-Pearson III,
Gumbel, dan uji Smirnov-Kolmogorov) dari notebook Colab, dibungkus menjadi
aplikasi berjendela sendiri. Tampilannya tetap tampilan Gradio yang sama.

- `analisis.py`: kode asli dari notebook (rumus tidak diubah).
- `anfreq_app.py`: menjalankan Gradio sebagai server lokal (hanya 127.0.0.1,
  tanpa link publik) dan menampilkannya di jendela aplikasi (pywebview).
- `AnFreqStudio.spec`: resep PyInstaller untuk membuat aplikasinya.

## Unduh versi Windows

1. Login ke GitHub, buka tab **Actions** di repository ini.
2. Klik run **Build aplikasi Windows** terbaru yang berstatus hijau.
3. Di bagian **Artifacts**, unduh **AnFreqStudio-windows** (.zip).
4. Ekstrak, buka folder hasil ekstrak, klik dua kali `AnFreqStudio.exe`.
   File `.exe` harus tetap berada di folder yang sama dengan folder `_internal`.

Pembukaan pertama bisa memakan waktu sekitar 30-60 detik; berikutnya sekitar 10 detik.

## Menjalankan dari kode (Mac/Windows/Linux)

Butuh Python 3.12.

```bash
python3.12 -m venv .venv
.venv/bin/pip install -r requirements.txt     # Windows: .venv\Scripts\pip
.venv/bin/python anfreq_app.py                # Windows: .venv\Scripts\python
```

## Catatan perilaku bawaan dari notebook asli

- Upload CSV memakai **kolom angka pertama** di file. Jika kolom pertama berisi
  tahun, yang dianalisis adalah tahunnya. Letakkan curah hujan sebagai kolom angka
  pertama, atau pakai CSV satu kolom.
- D kritis Smirnov-Kolmogorov dihitung dengan `stats.ksone.ppf(0.95, n)`
  (mis. 0,369 untuk n = 10), sedangkan tabel uji dua sisi α = 5% memberi 0,409
  (`stats.kstwo.ppf(0.95, n)`).
