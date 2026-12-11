# AnFreq Studio (aplikasi desktop)

Aplikasi analisis frekuensi curah hujan (Normal, Log Normal, Log-Pearson III,
Gumbel, dan uji Smirnov-Kolmogorov) dari notebook Colab, dibungkus menjadi
aplikasi berjendela sendiri. Tampilannya tetap tampilan Gradio yang sama.

- `analisis.py`: kode asli dari notebook (rumus tidak diubah).
- `anfreq_app.py`: menjalankan Gradio sebagai server lokal (hanya 127.0.0.1,
  tanpa link publik) dan menampilkannya di jendela aplikasi (pywebview).
- `AnFreqStudio.spec`: resep PyInstaller untuk membuat aplikasinya.

## Unduh aplikasi

Buka halaman **[Releases](../../releases/latest)** (sidebar kanan halaman depan repo).
Tidak perlu login GitHub.

### Windows

1. Unduh **AnFreqStudio-windows.zip**.
2. Klik kanan → **Extract All**, lalu buka folder `AnFreqStudio` hasil ekstrak.
3. Klik dua kali `AnFreqStudio.exe`. File `.exe` harus tetap satu folder dengan folder `_internal`.
4. Jika muncul "Windows protected your PC", klik **More info → Run anyway**.

Pembukaan pertama bisa memakan waktu sekitar 30-60 detik; berikutnya sekitar 10 detik.
Jika aplikasi gagal terbuka, isi error ada di file `%TEMP%\AnFreqStudio.log`.

### Mac (chip Apple M1 ke atas)

1. Unduh **AnFreqStudio-mac.zip**, lalu klik dua kali sampai muncul **AnFreqStudio.app**.
2. Seret **AnFreqStudio.app** ke folder **Applications**.
3. Aplikasi belum ditandatangani Apple, jadi jalankan perintah ini sekali di Terminal:

   ```bash
   xattr -cr /Applications/AnFreqStudio.app
   ```
4. Buka AnFreqStudio dari Launchpad atau folder Applications.

### Merilis versi baru (untuk pengelola repo)

Setiap push ke `main` hanya membuat build uji di tab Actions. Untuk merilis:

```bash
git tag v1.0.1
git push origin v1.0.1
```

Workflow akan membuat Release dengan nama tag tersebut dan melampirkan kedua zip aplikasi.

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
