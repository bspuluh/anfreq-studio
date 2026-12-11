# -*- mode: python ; coding: utf-8 -*-
# Resep PyInstaller untuk AnFreq Studio.
# Gradio membaca file data (HTML/JS/CSS) dan kode sumber .py miliknya sendiri saat
# berjalan, jadi paket-paket di bawah harus ikut disalin utuh.
from PyInstaller.utils.hooks import collect_data_files, collect_submodules

PAKET_DATA = ["gradio", "gradio_client", "safehttpx", "groovy", "webview"]

datas = []
for paket in PAKET_DATA:
    datas += collect_data_files(paket)

hiddenimports = collect_submodules("webview")

a = Analysis(
    ["anfreq_app.py"],
    pathex=[],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    runtime_hooks=[],
    excludes=["tkinter"],
    noarchive=False,
    # Gradio memerlukan file .py aslinya, bukan hanya bytecode
    module_collection_mode={"gradio": "py"},
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="AnFreqStudio",
    debug=False,
    strip=False,
    upx=False,
    console=False,
)
coll = COLLECT(exe, a.binaries, a.datas, strip=False, upx=False, name="AnFreqStudio")
