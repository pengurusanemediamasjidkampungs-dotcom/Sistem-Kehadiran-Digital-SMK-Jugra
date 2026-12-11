#!/usr/bin/env python3
"""
Server ujian tempatan — e-Hadir SMK Jugra (FINAL)

Menghidangkan folder ini di http://127.0.0.1:8000 supaya anda boleh uji
di browser (termasuk PWA/Service Worker & QR yang perlukan HTTP(S),
tidak berfungsi dengan baik pada file://).

Penggunaan:
    python server.py                 # port 8000, buka browser automatik
    python server.py --port 5173     # port lain
    python server.py --no-browser    # jangan buka browser automatik
    python server.py --host 0.0.0.0  # benarkan peranti lain dalam LAN uji (hati-hati)

Hanya guna pustaka piawai Python 3 — tiada pip install diperlukan.
Tekan Ctrl+C untuk berhenti.
"""
import argparse
import mimetypes
import os
import sys
import webbrowser
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent

# MIME tambahan supaya fail sistem dilayan dengan betul oleh browser
mimetypes.add_type("text/javascript", ".gs")
mimetypes.add_type("text/javascript", ".js")
mimetypes.add_type("application/manifest+json", ".webmanifest")
mimetypes.add_type("text/csv", ".csv")


class Handler(SimpleHTTPRequestHandler):
    def end_headers(self):
        # Semasa ujian: jangan cache supaya perubahan fail terus terpapar.
        # (Service Worker app sendiri guna network-first untuk navigasi.)
        self.send_header("Cache-Control", "no-cache, no-store, must-revalidate")
        self.send_header("Pragma", "no-cache")
        self.send_header("Expires", "0")
        super().end_headers()

    def log_message(self, fmt, *args):
        # Log ringkas ke terminal: masa, kaedah, laluan, status
        sys.stdout.write("[%s] %s\n" % (self.log_date_time_string(), fmt % args))
        sys.stdout.flush()


def find_free_port(host, preferred):
    import socket

    for port in [preferred] + list(range(8000, 8100)):
        if preferred == 0:
            with socket.socket() as s:
                s.bind((host, 0))
                return s.getsockname()[1]
        with socket.socket() as s:
            try:
                s.bind((host, port))
                return port
            except OSError:
                continue
    return preferred


def main():
    parser = argparse.ArgumentParser(description="Server ujian e-Hadir SMK Jugra")
    parser.add_argument("--host", default="127.0.0.1", help="Alamat bind (lalai: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=8000, help="Port (lalai: 8000; ditukar automatik jika digunakan)")
    parser.add_argument("--no-browser", action="store_true", help="Jangan buka browser automatik")
    args = parser.parse_args()

    os.chdir(ROOT)
    port = find_free_port(args.host, args.port)
    url = f"http://{args.host}:{port}/"
    if args.host in ("0.0.0.0", "::"):
        display = f"http://127.0.0.1:{port}/ (LAN: http://<IP-PC-anda>:{port}/)"
    else:
        display = url

    print("=" * 64)
    print("  e-Hadir SMK Jugra (BEA1066) — server ujian tempatan")
    print(f"  Folder : {ROOT}")
    print(f"  Buka   : {display}")
    print("  Tekan Ctrl+C untuk berhenti.")
    print("=" * 64)

    server = ThreadingHTTPServer((args.host, port), partial(Handler, directory=str(ROOT)))
    if not args.no_browser:
        try:
            webbrowser.open(url)
        except Exception:
            pass
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer dihentikan.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
