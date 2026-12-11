"""
AnFreq Studio - aplikasi desktop.

Menjalankan aplikasi Gradio AnFreq (lihat analisis.py) sebagai server lokal
yang hanya bisa diakses dari komputer ini (127.0.0.1), lalu menampilkannya di
jendela aplikasi sendiri memakai pywebview. Tidak ada link publik (share=False).
Kalau jendela aplikasi gagal dibuka, tampilan dibuka di browser sebagai cadangan.
"""

import os
import socket
import sys
import time
import webbrowser

# Jangan kirim data pemakaian ke server Gradio
os.environ.setdefault("GRADIO_ANALYTICS_ENABLED", "False")

from analisis import demo, custom_css, THEME  # noqa: E402


def cari_port_kosong():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def main():
    port = cari_port_kosong()
    demo.launch(
        server_name="127.0.0.1",
        server_port=port,
        share=False,
        inbrowser=False,
        prevent_thread_lock=True,
        quiet=True,
        theme=THEME,
        css=custom_css,
    )
    # Tema terang dikunci: CSS AnFreq (kotak petunjuk, footer) dirancang untuk tema terang
    url = f"http://127.0.0.1:{port}/?__theme=light"

    try:
        import webview

        webview.create_window("AnFreq Studio", url, width=1320, height=880,
                              min_size=(900, 600))
        webview.start()
    except Exception as e:  # cadangan: buka di browser
        print(f"Jendela aplikasi gagal dibuka ({e}); membuka di browser: {url}", file=sys.stderr)
        webbrowser.open(url)
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            pass
    finally:
        demo.close()


if __name__ == "__main__":
    main()
