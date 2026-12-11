#!/usr/bin/env python3
"""
Eksport perbualan OpenCode kepada Markdown + JSON mentah.
Nama fail: "HH-MM-SS AM/PM Hari DD Bulan YYYY.md" (masa telefon/mesin,
zon masa Asia/Kuala_Lumpur).

Penggunaan:
  python3 build/export-chat-md.py                 # sesi semasa (env) atau sesi terkini
  python3 build/export-chat-md.py <SESSION_ID>    # sesi tertentu (opencode session list)
  python3 build/export-chat-md.py --sanitize      # redaksi data sensitif dalam JSON
  python3 build/export-chat-md.py --outdir ~/Downloads

Nota: eksport mengambil gambar perbualan sehingga saat ia dijalankan.
Jalankan semula selepas jawapan terakhir untuk memasukkan jawapan itu.
Markdown mengandungi mesej Pengguna + teks jawapan Pembantu yang kelihatan;
tool-call dan reasoning dikekalkan dalam JSON mentah sahaja.
"""
import argparse
import json
import os
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

FINAL = Path(__file__).resolve().parent.parent
TZ8 = timezone(timedelta(hours=8))
DAYS = ["Ahad", "Isnin", "Selasa", "Rabu", "Khamis", "Jumaat", "Sabtu"]
MONTHS = ["Januari", "Februari", "Mac", "April", "Mei", "Jun", "Julai",
          "Ogos", "September", "Oktober", "November", "Disember"]


def fmt_full(dt):
    return (f"{dt:%I:%M:%S} {'AM' if dt.hour < 12 else 'PM'}, "
            f"{DAYS[dt.weekday() if dt.weekday() != 6 else 6] if False else DAYS[(dt.weekday() + 1) % 7]}, "
            f"{dt.day} {MONTHS[dt.month - 1]} {dt.year}")
    # weekday(): Isnin=0..Ahad=6 -> indeks DAYS (Ahad dahulu) = (weekday+1)%7


def filename_for(dt):
    return (f"{dt:%I-%M-%S} {'AM' if dt.hour < 12 else 'PM'} "
            f"{DAYS[(dt.weekday() + 1) % 7]} {dt.day} {MONTHS[dt.month - 1]} {dt.year}.md")


def latest_session():
    env_id = os.environ.get("OPENCODE_SESSION_ID")
    if env_id:
        return env_id
    out = subprocess.run(["opencode", "session", "list"], capture_output=True, text=True)
    for line in out.stdout.splitlines():
        parts = line.split()
        if parts and parts[0].startswith("ses_"):
            return parts[0]
    return None


def main():
    ap = argparse.ArgumentParser(description="Eksport chat OpenCode ke Markdown bertimestamp")
    ap.add_argument("session", nargs="?", help="Session ID (lalai: sesi semasa/terkini)")
    ap.add_argument("--outdir", default=str(FINAL), help="Folder output (lalai: folder FINAL ini)")
    ap.add_argument("--sanitize", action="store_true", help="Redaksi data sensitif dalam eksport")
    args = ap.parse_args()

    sid = args.session or latest_session()
    if not sid:
        print("GAGAL: Session ID tidak ditemui. Guna: opencode session list", file=sys.stderr)
        sys.exit(1)

    cmd = ["opencode", "session", "export"]
    if args.sanitize:
        cmd.append("--sanitize")
    cmd.append(sid)
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print(f"GAGAL eksport: {r.stderr[-1000:]}", file=sys.stderr)
        sys.exit(1)
    data = json.loads(r.stdout)
    info = data.get("info", {})
    messages = data.get("messages", [])

    now = datetime.now(TZ8)
    outdir = Path(args.outdir).expanduser()
    outdir.mkdir(parents=True, exist_ok=True)
    fname = filename_for(now)
    md_path = outdir / fname
    json_path = md_path.with_suffix(".json")

    lines = [
        f"# Perbualan OpenCode — {info.get('title', 'Sesi tanpa tajuk')}",
        "",
        f"- **Dieksport pada:** {fmt_full(now)} (Asia/Kuala_Lumpur)",
        f"- **Session ID:** `{sid}`",
        f"- **Folder kerja:** `{info.get('location', {}).get('directory', '-')}`",
        f"- **Model:** {(info.get('model') or {}).get('id', '-')}",
        f"- **Kandungan fail ini:** mesej Pengguna + jawapan Pembantu yang kelihatan sahaja. "
        "Tool-call dan reasoning dikekalkan dalam fail JSON mentah dengan nama yang sama.",
        f"- **Fail JSON mentah:** `{json_path.name}` (boleh diimport semula dengan `opencode session import`)",
        "",
        "---",
        "",
    ]
    n_user = n_asst = 0
    for m in messages:
        mtype = m.get("type")
        if mtype == "user":
            text = (m.get("text") or "").strip()
            who = "Pengguna"
            n_user += 1
        elif mtype == "assistant":
            parts = [p.get("text", "") for p in (m.get("content") or [])
                     if p.get("type") == "text" and (p.get("text") or "").strip()]
            text = "\n".join(parts).strip()
            who = "Pembantu"
            if text:
                n_asst += 1
        else:
            continue
        if not text:
            continue
        created = (m.get("time") or {}).get("created")
        when = fmt_full(datetime.fromtimestamp(created / 1000, TZ8)) if created else "masa tidak diketahui"
        lines.append(f"### [{when}] {who}")
        lines.append("")
        lines.append(text)
        lines.append("")

    md_path.write_text("\n".join(lines), encoding="utf-8")
    json_path.write_text(r.stdout, encoding="utf-8")
    print(f"SIAP: {md_path} ({md_path.stat().st_size/1024:.0f} KB, {n_user} mesej Pengguna, {n_asst} jawapan Pembantu)")
    print(f"      JSON mentah: {json_path} ({json_path.stat().st_size/1024:.0f} KB)")


if __name__ == "__main__":
    main()
