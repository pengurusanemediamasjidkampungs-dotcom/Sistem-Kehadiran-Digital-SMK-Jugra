#!/usr/bin/env bash
# e-Hadir SMK Jugra — pelancar ujian tempatan (Linux/macOS)
set -e
cd "$(dirname "$0")"
if command -v python3 >/dev/null 2>&1; then
  exec python3 server.py "$@"
elif command -v python >/dev/null 2>&1; then
  exec python server.py "$@"
else
  echo "RALAT: Python 3 tidak ditemui. Sila pasang Python 3 dahulu." >&2
  exit 1
fi
