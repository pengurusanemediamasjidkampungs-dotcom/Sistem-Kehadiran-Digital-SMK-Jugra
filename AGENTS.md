# AGENTS.md — Panduan Ejen Pengekodan: e-Hadir SMK Jugra

Panduan ini untuk pembantu pengekodan AI yang bekerja dalam repo ini. Baca bersama
`README.md` (SOP & deployment pengguna) dan manual mengikut peranan.

## Identiti projek

- **Sistem:** e-Hadir SMK Jugra (BEA1066) — Sistem Kehadiran Digital PWA, 130 warga
  (116 Guru `G001–G116` + 14 AKP `A001–A014`)
- **Repo GitHub:** https://github.com/pengurusanemediamasjidkampungs-dotcom/Sistem-Kehadiran-Digital-SMK-Jugra.git
- **Branch:** `main` · **Remote:** `origin` (URL bersih tanpa token)
- **Pembangun:** Muhammad Aiman bin Mohamad Rafee (“0xAiman”)
- **Hos production belum dipasang:** PWA mesti dihoskan pada HTTPS; `127.0.0.1` hanya ujian tempatan

## Peraturan integriti (penting)

1. **Sumber data berwibawa** ialah `../Senarai Nama Guru dan AKP Berakhir 3 Nov 2026.xlsx`
   (di luar folder ini, dalam folder projek induk). Kiraan mesti kekal:
   Guru PG **75**, PTG **41**, PPKI flag **12** (kesemuanya PG), AKP **14**.
2. **Jangan sunting terus fail terjana:** `index.html`, `theme.css`, `Users_SEED_130.csv`,
   `manuals-src/*.html` dan semua PDF manual. Sunting skrip bina dalam `build/`, kemudian bina semula:
   - `python3 build/build_final.py` → `index.html`, `theme.css`, `Users_SEED_130.csv`
   - `python3 build/build_manuals.py` → `manuals-src/*.html` + 6 PDF manual peranan
   - Manual gabungan `Manual-Pengguna-e-Hadir-SMK-Jugra.html` dan quotation diedit pada sumbernya
     (`../sumber-sebutharga/quotation-source.html`, **di luar** PWA/repo ini), kemudian jana semula PDF.
3. **Fail asal dalam folder induk projek adalah rujukan** — jangan ubah kecuali diminta pemilik.
4. **Quotation tidak disimpan dalam PWA/repo** (PDF + sumbernya berada di luar folder ini;
   salinan serahan dalam `../fail yang perlu diberi kepada Pengetua/`). Jangan masukkannya semula.
5. **Eksport chat OpenCode bertimestamp** (`HH-MM-SS AM … .md/.json`) kekal di luar Git
   (telah diabaikan dalam `.gitignore`) — ia mengandungi transkrip mentah penuh.
6. **Logo rasmi:** `LOGO_SMK_JUGRA.JPG` dalam folder ini digunakan dalam header PWA
   (gantian tanda `.mk`) dan cover semua manual. Kekalkan laluan relatifnya.

## Struktur folder ini

| Fail / folder | Peranan |
|---|---|
| `index.html` | PWA bersepadu: Portal Staff/Guru, Pentadbir/AKP, Dev. CSS tema GELAP/CERAH/MERAH di dalam fail |
| `Code.gs` | Backend Google Apps Script — serpih sumber yang sama diterbitkan dalam tab Dev portal |
| `theme.css` | Diekstrak automatik daripada `index.html` oleh `build_final.py` |
| `Users_SEED_130.csv` | Seed tab `Users` Sheets: `id,email,name,role,position,createdAt,category,session,ppki` |
| `manifest.webmanifest`, `sw.js`, `icon-192.png`, `icon-512.png` | PWA (cache network-first untuk navigasi) |
| `LOGO_SMK_JUGRA.JPG` | Logo rasmi sekolah (header PWA + cover manual) |
| `server.py`, `start.bat`, `start.sh` | Server ujian tempatan stdlib sahaja |
| `push.bat`, `push.js`, `.env.example`, `.gitignore` | Aliran push GitHub sekali klik (lihat bawah) |
| `manuals-src/` + `*-Manual-Pengguna-*.pdf` | Manual Umum/Guru/Staff/AKP/Pentadbir/Developer |
| `Manual-Pengguna-e-Hadir-SMK-Jugra.html/.pdf` | Manual gabungan terdahulu (arkib) |
| `plan-integrasi-pengimbasan-wajah.md` | Pelan selfie/wajah — **belum dilaksanakan** (+ keputusan platform: tiada keperluan Cloudflare Wrangler/Firebase sekarang) |
| `plan-integrasi-pengesanan-lokasi.md` | Pelan geofence + auto punch-out — **belum dilaksanakan** |
| `build/` | `build_final.py`, `build_manuals.py`, `export-chat-md.py` |

## Model domain ( ringkas )

- **Peranan sistem:** `teacher` (guru/AKP biasa), `admin` (pentadbir — kini G001–G006 + A006),
  `developer` (akaun Dev sahaja, ditetapkan manual). Log masuk rasmi ialah **Gmail/OAuth**
  yang dipetakan kepada ID dalam Direktori/`Users`; ID sahaja bukan kata laluan.
  Kata laluan Google tidak disimpan dalam sistem — jangan sekali-kali meminta/menyimpan password staf.
- **Status semasa:** `Hadir`, `Lewat`, `Urusan Rasmi`, `Kursus / Bengkel`, `CRK`,
  `Cuti Sakit (MC)`, `Cuti Bersebab`, `Tidak Hadir (Tidak Bersebab)`; `Belum Direkod` ialah
  terbitan paparan bagi tiada rekod. Polisi Hadir/Lewat ikut sesi pengguna
  (PG/PPKI/AKP: CMS PG, kini 07:30 AM–02:30 PM; PTG ikut CMS PTG — **sahkan waktu rasmi PTG**).
- **Masa:** semua paparan 12-jam AM/PM + tarikh penuh BM; nilai disimpan `HH:mm` 24-jam
  (CSV/Excel/Laporan menggunakan paparan AM/PM untuk masa masuk/keluar).
- **Takwim:** grid Isnin–Ahad; Staff klik tarikh → butiran rekod sendiri + borang status khas;
  Admin klik tarikh → tarikh laporan monitor.
- **Laporan Penuh (Admin tab 05):** ikut Minggu ISO / Bulan / julat × skop semua atau individu;
  Excel `.xlsx` sebenar (Ringkasan, Rekod Harian, Matriks) dan cetakan PDF A4 landscape.

## Backend (Code.gs)

- Tab Sheets: `Users`, `Attendance`, `CMS_Config`, `TelemetryLogs`.
- `doPost` mengesahkan Google ID Token dengan TokenInfo API, mencari Gmail dalam `Users`,
  menguatkuasakan peranan (`enforceRole`), dan merekod telemetri. Gmail luar yang sah
  tetapi tidak berdaftar direkod sebagai `DENIED` (SECURITY_ALERT).
- Guru hanya menerima rekod sendiri daripada `FETCH_WORKSPACE_DATA`; admin/developer menerima semua.
- Jangan pecahkan kontrak tindakan (`VERIFY_GOOGLE_LOGIN`, `FETCH_WORKSPACE_DATA`,
  `TEACHER_CHECK_IN/OUT/SUBMIT_LEAVE`, `ADMIN_SAVE_USER/BULK_SAVE_USERS/DELETE_USER`,
  `ADMIN_SET_ATTENDANCE`, `ADMIN_SAVE_CMS_CONFIG/PUBLISH_ANNOUNCEMENT`,
  `RECORD_TELEMETRY`, `FETCH_TELEMETRY`, `doGet`) tanpa mengemas kini kedua-dua hujung
  (`push.js` hadapan dalam `index.html` dan `Code.gs`) serta membina semula.

## Cara bina, uji & jalankan

```bash
# Bina semula PWA + seed (juga menjalankan node --check ke atas JS & Code.gs)
python3 build/build_final.py

# Bina semula 6 manual HTML + PDF (perlukan google-chrome)
python3 build/build_manuals.py

# Ujian tempatan — Windows: double-click start.bat
python3 server.py                 # http://127.0.0.1:8000/ (port ditukar automatik jika sibuk)
./start.sh                        # Linux/macOS

# Eksport chat OpenCode semasa ke Markdown bertimestamp 12-jam + JSON mentah
python3 build/export-chat-md.py
```

- Selepas perubahan data/model: sahkan semula kiraan Excel (75 PG / 41 PTG / 12 PPKI / 14 AKP),
  sintaks JS, dan aliran utama (Staff/AKP/Pentadbir/Dev) sebelum commit.
- Kunci `localStorage` bermula `ehadir_jugra_` (lihat `KEYS` dalam `index.html`).
  Reset tempatan hanya memadam rekod/telemetri tempatan, bukan data induk.

## Git & GitHub (push sekali klik)

- Repo tempatan: branch `main`, remote `origin` =
  `https://github.com/pengurusanemediamasjidkampungs-dotcom/Sistem-Kehadiran-Digital-SMK-Jugra.git`
  (URL bersih — token tidak disimpan dalam `.git/config`).
- Kredensial hanya dalam **`.env`** pada PC pembangun (telah diabaikan `.gitignore`):
  `GITHUB_TOKEN` = **PAT classic, skop `repo`** sahaja. `GITHUB_USER`/`GITHUB_REPO` telah
  ditetapkan; pengguna hanya perlu mengisi token, `GIT_NAME` dan `GIT_EMAIL`.
  **Jangan tampal token dalam chat, README, kod atau commit.** Jika terdedah: revoke di GitHub serta-merta.
- Push: double-click **`push.bat`** (atau `push.bat "Mesej commit"`).
  `push.js` menyusun remote bersih daripada `.env`, melindungi `.env` daripada penjejakan,
  commit perubahan, dan menolak; mesej lalai ialah
  `Kemas kini <HH:MM AM/PM>, <Hari DD Bulan YYYY>`.
- Sebelum commit manual: semak `git status`, pastikan `.env` dan eksport chat bertimestamp
  tidak tertera, dan imbas rahsia dalam staging:
  `git grep --cached -I -E "ghp_[A-Za-z0-9_]{20,}|github_pat_|PRIVATE KEY"` mesti kosong.
- GitHub Pages (jika repo awam) menghidangkan root repo ini — `index.html` ialah previewnya.
  Fikirkan privasi sebelum menjadikan repo awam (manual PDF akan boleh dimuat turun sesiapa).

## Belum dilaksanakan (jangan dakwa sudah berfungsi)

- **Pengesanan lokasi/geofence** — pelan: Daftar Masuk sahaja, mod hibrid nasihat+semakan (#1)
  / ketat bersyarat (#3), titik+jejari dalam CMS. Interim semasa wajah belum siap:
  GPS/sistem gagal → **wajib WhatsApp Pengetua** untuk pengesahan, direkod pentadbir melalui UBAH
  sebagai `DISAHKAN_PENGETUA`. Lihat `plan-integrasi-pengesanan-lokasi.md`.
- **Selfie/pengimbasan wajah** — pelan berperingkat: bukti foto → pilot padanan 1:1 dengan
  enrollment sekali gus kelulusan pentadbir → keputusan penuh. Lihat
  `plan-integrasi-pengimbasan-wajah.md`. Tiada Cloudflare Wrangler/Firebase diperlukan sekarang.
- **Auto punch-out** — pelan: tanda pulang pada tamat sesi + 60 minit (ditanda auto untuk
  semakan AKP); mod rasmi memerlukan trigger masa GAS.

## Deployment production (ringkas — penuh dalam README)

1. Import `Users_SEED_130.csv` ke tab `Users` Google Sheet baharu.
   **Pemilikan akaun:** Spreadsheet dan projek Apps Script mesti dimiliki **akaun rasmi
   sekolah** yang ditetapkan Pengetua (keutamaan akaun sistem Google Workspace sekolah
   dengan 2FA/pemulihan dikawal sekolah) — bukan akaun peribadi Dev atau Gmail peribadi
   Pengetua. Dev hanya Editor/pembantu deployment.
2. Tampal `Code.gs` dalam Apps Script → jalankan `initializeDatabase` → deploy Web App
   (*Execute as: Me*, *Who has access: Anyone*). Pilihan dua URL: deployment kedua
   daripada projek sama sebagai URL Pentadbir/AKP (berkongsi spreadsheet sama);
   URL Staff/Guru pada semua peranti, URL Pentadbir hanya pada peranti pentadbir/Dev.
   URL bukan kawalan keselamatan — RBAC backend kekal berkuat kuasa.
3. Cipta OAuth Client ID (Web) dan tambah origin HTTPS hos; (pilihan) Script Property `CLIENT_ID`.
4. Hoskan folder ini pada HTTPS, isi `[⚙ KONFIG GAS/OAUTH]` dalam portal,
   isi Gmail 130 warga dalam Direktori, sahkan masa PTG, dan uji empat peranan melalui PWA telefon sebenar.
