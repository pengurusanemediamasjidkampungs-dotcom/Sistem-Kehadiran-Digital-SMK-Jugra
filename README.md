# e-Hadir SMK Jugra — Sistem Kehadiran Digital Bersepadu (BEA1066)

Sistem dalam **satu fail hadapan** (`index.html`) dengan **3 ruang kerja**, dibina semula
daripada semua fail dalam folder induk ini:

| Fail asal | Peranan dalam binaan ini |
|---|---|
| `Senarai Nama Guru dan AKP Berakhir 3 Nov 2026.xlsx` | **Sumber data berwibawa** — 130 warga dijana semula daripada Excel ini |
| `e-hadir-smk-jugra-unified.html` | Template & reka bentuk asal (tema GELAP/CERAH/MERAH) — dipatch & dibaiki oleh `build/build_final.py` |
| `Backend_Google_Apps_Script__Code.gs_.js` | Asas backend — diperbetul & dilengkapi sebagai `Code.gs` |
| `sistem_kehadiran_guru_digital_skgd_smk_jugra.html` | Ciri berguna dibawa masuk (poster QR + trend dashboard) — **data sampel palsunya tidak digunakan langsung** |

## Uji Sekarang (paling mudah)

### Windows
1. Double-click **`start.bat`**
2. Browser dibuka automatik di **http://127.0.0.1:8000/**
3. Tekan `Ctrl+C` pada tetingkap hitam untuk berhenti.

### Linux / macOS
```bash
./start.sh            # atau: python3 server.py
```
Port lain: `python3 server.py --port 5173` · tanpa buka browser: `--no-browser`

> **Jangan buka `index.html` terus sebagai `file://` untuk ujian penuh** — OAuth Google,
> Service Worker/PWA dan beberapa routing perlukan `http://localhost` (atau `127.0.0.1`).
> Tanpa server, sistem tetap berfungsi dalam mod tempatan asas.

## Kandungan Folder FINAL

| Fail | Fungsi |
|---|---|
| `index.html` | Aplikasi bersepadu siap guna (CSS tema di dalam fail — boleh dihantar/file tunggal) |
| `theme.css` | Design system yang sama, diekstrak automatik daripada `index.html` (rujukan/dev) |
| `Manual-Pengguna-e-Hadir-SMK-Jugra.pdf` / `.html` | Manual bergambar gabungan terdahulu (AKP/Pentadbir, Staff/Guru, Dev) — kekal sebagai rujukan |
| `Umum-` / `Guru-` / `Staff-` / `AKP-` / `Pentadbir-` / `Developer-Manual-Pengguna-e-Hadir-SMK-Jugra.pdf` | **Manual khusus mengikut peranan** (6 PDF A4: Umum 6ms, Guru 7ms, Staff 7ms, AKP 6ms, Pentadbir 7ms, Developer 15ms paling terperinci — seni bina, backend, deployment, indikator, ujian). Sumber HTML dalam `manuals-src/`; bina semula dengan `build/build_manuals.py` |
| ~~`full-quotation-system.pdf`~~ | **Tidak disimpan dalam PWA/repo ini.** Sebut harga penuh oleh Muhammad Aiman bin Mohamad Rafee (0xAiman) disimpan berasingan dalam folder projek `fail yang perlu diberi kepada Pengetua/` (sumber HTML: `../sumber-sebutharga/quotation-source.html` di luar folder FINAL) supaya harga tidak terdedah dalam preview GitHub/PWA |
| `build/export-chat-md.py` | Eksport perbualan OpenCode ke Markdown bertimestamp 12-jam AM/PM (cth. `11-34-47 AM Jumaat 11 Disember 2026.md`) + JSON mentah |
| `AGENTS.md` | Panduan untuk ejen pengekodan AI: struktur projek, peraturan data, cara bina/uji, deployment dan aliran GitHub (`push.bat`) |
| `plan-integrasi-pengimbasan-wajah.md` | **Plan (perancangan, belum dilaksanakan):** keputusan tiada keperluan Cloudflare Wrangler/Firebase sekarang (kekalkan GAS+Sheets), pelan pengimbasan wajah berperingkat (foto bukti → pilot padanan 1:1 → keputusan penuh), enrollment, privasi, storan dan senarai keputusan sekolah |
| `plan-integrasi-pengesanan-lokasi.md` | **Plan (perancangan, belum dilaksanakan, keputusan perbincangan 11 Dis 2026):** geofence Daftar Masuk sahaja mod hibrid nasihat+semakan (#1) / sekatan keras (#3) bersyarat, GPS gagal wajib WhatsApp Pengetua (interim sehingga selfie siap), titik+jejari sekolah dalam CMS, dan **auto punch-out tamat sesi + 1 jam** bagi yang terlupa Daftar Keluar |
| `Code.gs` | Backend Google Apps Script penuh & siap deploy (sama persis dengan kod dalam tab Dev portal) |
| `Users_SEED_130.csv` | 130 baris Users sedia import ke Google Sheets (`id,email,name,role,position,createdAt,category,session,ppki`) |
| `manifest.webmanifest`, `sw.js`, `icon-192.png`, `icon-512.png` | PWA sebenar (boleh “Install app” di Chrome/Android bila dihoskan HTTPS/localhost) |
| `server.py`, `start.bat`, `start.sh` | Server ujian tempatan (stdlib Python sahaja) |
| `build/build_final.py` | Penjana semula `index.html` + `theme.css` + `Users_SEED_130.csv` daripada fail asal — gagal kuat jika data berubah |

## 3 Ruang Kerja

### 01 · Staff / Guru
- Jam masa nyata **12-jam AM/PM** dengan tarikh penuh BM (hari, tarikh, bulan, tahun) + polisi masuk/pulang **mengikut sesi pengguna aktif**
- **Section Takwim** — kalendar bulanan (navigasi bulan lepas/depan, butang Hari Ini): titik warna = status kehadiran sendiri; klik tarikh untuk lihat rekod hari itu & isi tarikh borang status khas
- Daftar Masuk (auto **Hadir/Lewat**) & Daftar Keluar; butang dilumpuhkan ikut status hari ini
- Buletin rasmi (CMS) daripada pentadbir
- Status khas: Urusan Rasmi, Kursus/Bengkel, CRK, Cuti Sakit (MC)
- Log peribadi — hanya rekod ID sendiri (pengasingan data)
- Mod QR: pautan poster `?id=G001&t=<token>` memilih ID & menyemak token secara automatik

### 02 · Pentadbir / AKP
1. **Pemantauan Harian** — KPI 130 warga, pecahan status + trend 7 hari, **Takwim (klik
   tarikh = tarikh laporan monitor)**, penapis kategori (GURU/AKP/PG/PTG/PPKI)/status/carian,
   butang **UBAH** (override admin), eksport **CSV ikut penapis semasa**
2. **Direktori Gmail (130)** — sunting ID termasuk kategori/sesi/PPKI, tampal **Import CSV Pukal**
   (`ID,EMAIL,NAMA,ROLE,JAWATAN`) atau pilih fail `.csv`, muat turun templat Users untuk Sheets
3. **CMS Portal Sekolah** — nama/kod sekolah, masa PG & PTG, terbit pengumuman ke portal guru,
   **poster QR boleh cetak** + jana token baharu
4. **Lapor Insiden ke Dev** — tiket masuk ke strim telemetri Dev (dan GAS, jika dikonfigurasi)
5. **Laporan Penuh (Excel/PDF)** — pilih tempoh ikut **Minggu (nombor minggu ISO, Isnin–Ahad)**, **Bulan (nama bulan, 1 hingga akhir bulan)** atau julat tarikh; skop **semua 130 warga atau seorang individu**. Muat turun **Excel `.xlsx`** sebenar (sheet Ringkasan, Rekod Harian, Matriks) atau **cetak/simpan PDF** A4 landscape yang kemas dengan logo sekolah. Kiraan “Belum Direkod” berasaskan hari bekerja Isnin–Jumaat. Dalam mod GAS laporan merangkumi data Sheets yang telah disegerakkan ke peranti; mod tempatan hanya data peranti itu

### 03 · Dev Full-Suite

Di bahagian paling atas Dev Console terdapat tiga lapisan pemantauan (status dijana
daripada keadaan sebenar dan disemak semula setiap 5 saat serta setiap peristiwa baharu):

- **General Dashboard — Status Sistem:** kad indikator bagi Frontend, Jam Masa Nyata,
  Backend GAS/Sheets, Google OAuth, Storan Tempatan, PWA/Service Worker, CMS Sekolah,
  Penyegerakan Rekod, Telemetri & Audit, dan Takwim. Warna: **Hijau = OK berfungsi**,
  **Oren = Amaran/perlu perhatian**, **Merah = Error**, **Hitam = Idle/tidak dikonfigurasi**
  (contohnya GAS belum dikonfigurasi → mod tempatan berjalan). Badge keseluruhan
  meringkaskan bilangan OK/Amaran/Error/Idle.
- **Section Khas AKP/Pentadbir** (dashboard 6 kad): Pemantauan Harian, Direktori Gmail 130,
  CMS Portal Sekolah, Buletin Pengumuman, Eksport/Import CSV, Lapor Insiden — setiap kad
  dengan status berwarna, metrik semasa dan butang **Buka Fungsi**.
- **Section Khas Staff/Guru** (dashboard 6 kad): Terminal Masa Nyata, Daftar Masuk/Keluar,
  Status Khas, Log Peribadi Aktif, Buletin di Portal Guru, Takwim & QR — dengan butang
  **Buka Fungsi** ke portal guru.

1. **Telemetry & Intrusion Stream** — tapis SUCCESS/DENIED/ERROR, carian, simulasi sekatan
   Gmail luar, tarik log Google Sheets, klik baris untuk JSON Payload Inspector
2. **Backend Code.gs & Schema** — kod penuh; [SALIN] / [MUAT TURUN] (sama dengan fail `Code.gs`)
3. **Diagnostik PWA & Storan** — protokol, status pendaftaran Service Worker sebenar,
   kiraan PG/PTG/PPKI/AKP, rekod belum sync, saiz setiap kunci localStorage, reset data tempatan

### Masa 12-jam AM/PM & Takwim

- **Semua paparan masa UI adalah 12-jam dengan AM/PM** — jam masa nyata (`07:30:15 AM`),
  masuk/keluar dalam log peribadi & monitor admin, toast pengesahan, cap masa telemetri Dev,
  dan ringkasan polisi CMS. Partiannya: `12:00 AM` = tengah malam, `12:00 PM` = tengah hari.
- **Tarikh penuh Bahasa Melayu** di mana-mana: `Jumaat, 11 Disember 2026`.
- **Section Takwim** ada dalam portal Staff (“Takwim Kehadiran”: titik Hijau=Hadir,
  Kuning=Lewat, Biru=Cuti/Urusan, garisan tebal=Hari ini) dan dalam Admin Monitor
  (“Takwim — Pilih Tarikh Laporan”). Navigasi bulan merentas tahun (Disember 2026 → Januari 2027).
- Data `Masuk/Keluar` kekal format `HH:mm` 24-jam dalam storan, Sheets & CSV supaya
  pengiraan Lewat dan sort/import Excel kekal betul — **hanya paparan** ditukar kepada AM/PM.
  Medan input masa CMS/HTML (`<input type="time">`) juga kekal nilai 24-jam;
  ringkasan 12-jamnya dipaparkan sebagai teks di bawah borang CMS.

Tema **GELAP / CERAH / MERAH** di header — pilihan disimpan dalam `localStorage`.
Mod tempatan berfungsi penuh tanpa sebarang konfigurasi; konfigurasi GAS/OAUTH
(butang `[⚙ KONFIG GAS/OAUTH]`) mengaktifkan sync sebenar ke Google Sheets.

## Data 130 Warga (disahkan semula daripada Excel 3 Nov 2026)

| Kumpulan | Bilangan |
|---|---|
| Guru sesi PG | 75 |
| Guru sesi PTG | 41 |
| Guru PPKI (semua dalam sesi PG) | 12 — flag berasingan daripada sesi |
| AKP | 14 (sesi PG) |
| **Jumlah** | **130 (G001–G116, A001–A014)** |

- Jawatan digabung dengan gred, contohnya `Pengetua (DG13 (Memangku))`.
- Peranan `admin` diinferensikan daripada jawatan: **G001–G006** (Pengetua + PK Pentadbiran,
  PK HEM, PK Kokurikulum, PK Petang, PK Pendidikan Khas) dan **A006** Ketua Pembantu Tadbir.
  Peranan lain `teacher`. Akaun Dev: tukar peranan seseorang kepada `developer` dalam Direktori/Sheets.
- Excel tidak menanda sesi AKP — semuanya ditetapkan PG (waktu pejabat). Betulkan dalam
  Direktori/CMS jika ada AKP bertugas petang.
- **Waktu PTG lalai 12:30–18:30 ialah nilai mula dalam CMS — SAHKAN dengan waktu rasmi sekolah**
  dan ubah di tab CMS. Sebelum ini semua guru dinilai dengan 07:30 sehingga guru PTG
  “sentiasa Lewat”; kini status ikut sesi dan boleh diselaraskan pentadbir. PG kekal **07:30–14:30**.

## Pembetulan Kritikal Daripada Fail Asal (hasil audit)

| # | Masalah asal | Pembaikan |
|---|---|---|
| 1 | JS `e-hadir-...-unified.html` mengandungi literal newline dalam `' '` & regex — `node --check` gagal, app **tidak berjalan langsung** | Dibangun semula & lulus `node --check` + ujian DOM 34 semakan |
| 2 | `Backend_...Code.gs_.js` kurang `}` penutup loop pengguna → sintaks ralat | `Code.gs` baharu lulus semakan sintaks |
| 3 | Backend memanggil `handleAdminDeleteUser` & `handleAdminSetAttendance` yang tidak wujud | Kedua-dua fungsi diimplementasi (+ `ADMIN_BULK_SAVE_USERS`, `doGet` health-check) |
| 4 | Sesi **kesemua 116 guru salah** (PG→PTG, PTG→PPKI; PPKI sebenar 12 dilaporkan 41) | Dijana semula daripada Excel: PG 75 · PTG 41 · PPKI 12 |
| 5 | Frontend langsung tidak sync check-in/admin/CMS ke GAS (hanya login + telemetry) | Semua aksi utama kini sync bila GAS+token dikonfigurasi; rekod ditanda `synced`, kegagalan direkod telemetry |
| 6 | Kod Code.gs tertanam dalam HTML ialah stub berbeza daripada fail backend | Satu sumber kebenaran: blok `codegs-plain` dibina daripada fail `Code.gs` yang sama |
| 7 | Polisi lewat 07:30 untuk semua termasuk PTG | Polisi ikut sesi (PG vs PTG boleh laras dalam CMS), backend ikut sesi dalam tab Users |
| 8 | Eksport CSV admin mengabaikan penapis; borang edit Direktori menghilangkan PPKI; parser CSV pukal pecah pada medan berpetik | Eksport ikut penapis (+lajur PPKI), edit kekalkan PPKI, parser CSV berpetik + import fail, baris dilangkau dilaporkan |
| 9 | SKGD asal guna 18 nama sampel rekaan & CDN berat (Tailwind/Chart) | Nama sampel dibuang; ciri QR/trend dibawa masuk versi ultra-ringan (QR lazy-load, trend tanpa Chart.js) |
| 10 | “Diagnostik PWA” hanya menyemak `'serviceWorker' in navigator` | SW didaftar sebenar (`sw.js` network-first + cache aset), manifest & ikon disediakan |

## SOP Penggunaan: Install PWA, Token & Pemantauan Harian

### Kesediaan semasa — jujurnya

| Tahap | Status |
|---|---|
| Ujian/demo satu peranti (mod tempatan, `start.bat`) | **Sedia digunakan sekarang** |
| Pilot beberapa staf dengan pemantauan manual AKP di peranti sama | **Sedia**, dengan syarat SOP di bawah dipatuhi |
| Rasmi 130 warga melalui pautan WhatsApp | **Belum sedia** sehingga 5 perkara di bawah selesai: (1) sistem dihoskan pada **URL HTTPS** (pautan `127.0.0.1` hanya berfungsi pada komputer yang menjalankan server — telefon lain akan membuka IP telefon itu sendiri, bukan komputer sekolah); (2) backend `Code.gs` di-deploy ke Google Sheets; (3) Google OAuth Client ID dicipta & dikonfigurasi; (4) **email Gmail kesemua 130 warga diisi** dalam Direktori/`Users` (seed semasa kosong); (5) waktu rasmi **PTG disahkan** pentadbir dalam CMS |
| Bukti kehadiran berdasarkan lokasi / selfie | **Belum ada — fasa seterusnya** (lihat perenggan terakhir seksyen ini) |

> Tanpa langkah (1)–(4), setiap telefon menyimpan rekod dalam `localStorage` telefon
> masing-masing secara berasingan — AKP tidak akan nampak rekod guru lain. Mod tempatan
> ialah untuk ujian sahaja, bukan rekod kehadiran rasmi.

### Token-token yang wujud (jangan keliru)

| Token | Apa ia? | Bila diperlukan? |
|---|---|---|
| **Google ID Token (OAuth)** | Bukti identiti Gmail, dikeluarkan Google, sah ≈1 jam, disimpan dalam `sessionStorage`. Backend (`verifyGoogleToken`) mengesahkannya dengan Google, menyemak Gmail berdaftar dalam tab `Users`, kemudian menentukan ruang kerja ikut peranan. Token tamat → log masuk semula. | **Wajib dalam mod GAS rasmi.** Tidak diperlukan untuk install PWA, tidak diperlukan dalam mod tempatan |
| **Token QR poster** (`JUGRA-2026-A1`) | Parameter pautan `?t=...&id=...` poster di pintu sekolah. Dalam mod tempatan ia disemak pelayar sama ada poster masih baharu. | Pilihan — kemudahan imbasan. **Bukan** bukti identiti: sesiapa yang log masuk boleh daftar masuk dari mana-mana dalam mod GAS sekarang (sebab itu fasa lokasi/selfie dirancang) |
| Tiada token khas untuk PWA | Install PWA tidak perlukan akaun/token. Selepas dipasang, aplikasi dibuka dari ikon skrin utama seperti app biasa. | — |

### Setup Gmail & kata laluan Google setiap ID (kaedah rasmi sistem)

Prinsip keselamatan: **pentadbir/AKP tidak pernah mencipta, mengumpul, melihat atau
menyimpan kata laluan Google sesiapa.** Kata laluan kekal dengan pemilik akaun di Google;
sistem hanya menyimpan pemetaan `ID → email → peranan` dan menerima ID Token Google yang
tamat tempoh (sessionStorage) selepas pengesahan berjaya. Jangan sekali-kali minta staf
menghantar kata laluan melalui WhatsApp/borang, dan jangan tulis kata laluan dalam
Google Sheets, CSV atau README.

**Persediaan pentadbir (sekali sahaja untuk kesemua 130 warga):**

1. Senaraikan satu Gmail yang boleh dibuka oleh pemiliknya bagi setiap ID
   `G001–G116` / `A001–A014` (Gmail peribadi rasmi, atau email Google Workspace sekolah
   jika disediakan). Email duplikasi antara dua ID tidak dibenarkan.
2. Admin → **02 Direktori Gmail (130)** → cari ID → **EDIT** → isi *Alamat Gmail*,
   semak jawatan/kategori/sesi, pilih peranan (`teacher` guru/AKP biasa,
   `admin` pentadbir — lalai G001–G006 & A006, `developer` hanya akaun Dev) → **SIMPAN**.
   Untuk pukal: tampal/import CSV format `ID,EMAIL,NAMA,ROLE,JAWATAN`.
3. Dalam mod GAS, semakan dibuat dalam tab `Users` (`id,email,name,role,position,...,
   category,session,ppki`): email huruf kecil tanpa ruang, tiada pendua. Muat turun
   templat Users sebagai sandaran.
4. Uji tiga akaun sebelum diedarkan: seorang Pengetua/PK (`admin`), seorang guru
   (`teacher`), seorang AKP dan akaun Dev (`developer`).

**Persediaan setiap guru/staf/AKP/pentadbir (di telefon masing-masing):**

1. Pastikan boleh log masuk Gmail tersebut dan hidupkan
   **2-Step Verification / passkey** di `myaccount.google.com/security`.
2. Buka pautan HTTPS sistem → tekan butang log masuk Google → pilih akaun Gmail yang
   betul → sahkan dengan kata laluan/prompt Google. Sistem mengecam ID dan membuka
   ruang kerja ikut peranan secara automatik.
3. Jika tersalah pilih akaun Google pada peranti yang mempunyai beberapa akaun,
   keluar (butang **[KELUAR]**) dan log masuk semula dengan akaun yang dipetakan.
4. **Lupa kata laluan Google:** pemilik reset sendiri di
   `accounts.google.com/signin/recovery`. Jika email ialah domain Google Workspace
   sekolah, pentadbir Google Workspace sekolah boleh reset melalui Google Admin Console.
   Pentadbir e-Hadir tidak boleh reset kata laluan Google peribadi sesiapa.
5. Pada peranti kongsi, sentiasa **[KELUAR]** selepas digunakan. Install PWA tidak
   memerlukan kata laluan sistem — kunci skrin telefon (PIN/fingerprint peranti) ialah
   lapisan tambahan yang berasingan.

### AKP / Pentadbir — dari terima pautan hingga pantau setiap hari

1. **Terima pautan hosting** (URL HTTPS sekolah yang dihantar Dev/AKP utama melalui WhatsApp).
   Pastikan pautan dibuka dalam **Chrome/Android** atau **Safari/iPhone**, bukan terus dalam WhatsApp.
2. **Pasang PWA:**
   - Android/Chrome: menu **⋮ → Install app / Add to Home screen → Install**.
   - iPhone/Safari: **Share → Add to Home Screen → Add** (Safari tidak papar prompt automatik).
   - Desktop Chrome/Edge: ikon **Install** di hujung bar alamat.
   Install hanya berjaya pada URL HTTPS (atau `127.0.0.1` semasa ujian setempat).
3. **Persediaan pertama (sekali sahaja, bersama Dev):** buka app → `[⚙ KONFIG GAS/OAUTH]`
   isi Client ID + URL GAS → log masuk Gmail rasmi → pastikan masuk ke ruang **Admin**.
   Semak **Dev Console → General Dashboard**: penanda GAS/OAuth sepatutnya hijau.
4. **Pemantauan harian (rutin):**
   - **Awal sesi (sebelum/sempat PG 07:30 AM; PTG ikut CMS):** buka Admin → 01 Pemantauan
     Harian, tarikh hari ini. Semak KPI & Takwim.
   - **Selepas waktu masuk:** penapis Status = **Belum Direkod/Belum Hadir**. Hubungi
     setiap nama tersebut (telefon/WhatsApp kelas) — jangan biarkan senarai “belum” menjadi
     hukuman automatik; sebahagian mungkin terlupa daftar keluar/masuk sahaja.
   - **Klasifikasikan setiap kes melalui butang UBAH** dengan catatan sebab.
     Dalam modal UBAH yang sama pentadbir boleh **betulkan Masa Masuk/Keluar**
     (cth. staf tersalah tekan di luar waktu sekolah/mengajar; masa Keluar tidak
     boleh sebelum Masa Masuk) atau **padam rekod yang tersalah itu** dengan
     butang `[PADAM REKOD INI]` — catatan sebab wajib dan kedua-dua tindakan
     direkodkan dalam telemetri (`ADMIN_SET_ATTENDANCE` / `ADMIN_DELETE_ATTENDANCE`):
     - Ada urusan rasmi di luar → `Urusan Rasmi` / `Kursus / Bengkel` (catat lokasi/tempat)
     - Bersebab diluluskan → `Cuti Sakit (MC)`, `CRK`, atau `Cuti Bersebab` (catat rujukan/kecemasan)
     - Tidak bersebab → `Tidak Hadir (Tidak Bersebab)` **hanya selepas usaha menghubungi
       dan proses sekolah yang sewajarnya** — label ini mempunyai implikasi tatatertib/HR,
       jangan ditanda terburu-buru. KPI “Belum Hadir / Tidak Hadir” mengira kategori ini.
     - Terlupa daftar tetapi hadir → sahkan secara manual (`Hadir`/`Lewat`, catat sebab).
   - **Akhir sesi:** semak semula senarai — yang Hadir tetapi belum Daftar Keluar, dan yang
     masih Belum Direkod. Selesaikan atau tandakan seperti di atas sebelum laporan ditutup.
   - **Mingguan/bulanan:** `EKSPORT CSV` untuk arkib rasmi & audit; `MUAT TURUN TEMPLAT` Users
     sebagai sandaran direktori sebelum mengubah Gmail secara pukal.
5. **Isu teknikal:** tab **04 Lapor Insiden ke Dev** (detail: nama, masa, skrin). Dev akan
   nampaknya dalam Telemetry Stream / `TelemetryLogs`.

### Staff / Guru — dari pautan WhatsApp hingga penggunaan harian

1. **Klik pautan HTTPS** yang dihantar AKP dalam kumpulan WhatsApp sekolah. Jika pautan
   dibuka dalam WhatsApp, pilih **“Buka dalam pelayar” / Open in Chrome** dahulu supaya
   boleh dipasang.
2. **Pasang PWA** seperti langkah AKP di atas (Android: ⋮ → Install app;
   iPhone: Safari → Share → Add to Home Screen). Selepas itu buka daripada ikon
   **“e-Hadir Jugra”** di skrin utama — tidak perlu klik pautan WhatsApp lagi.
3. **Pertama kali:** dalam mod rasmi, log masuk dengan **Gmail yang didaftarkan sekolah**
   (token Google mengesahkan identiti & membuka portal Staff secara automatik).
   Dalam mod tempatan (ujian sahaja), pilih nama sendiri daripada senarai — semua orang
   boleh memilih mana-mana nama, jadi mod ini tidak sesuai untuk rekod rasmi.
4. **Setiap pagi:** imbas QR poster di pagar (pilihan) → app terbuka dengan ID anda →
   isi catatan lokasi jika perlu → **DAFTAR MASUK**. Status Hadir/Lewat dikira ikut sesi
   (PG/PPKI guna 07:30 AM; PTG guna masa PTG dalam CMS).
   Jika log masuk Google tamat (≈1 jam, biasanya semasa dibuka semula keesokannya),
   log masuk semula — rekod semalam tidak terjejas.
5. **Urusan luar / cuti:** gunakan borang **Status Khas** pada hari berkenaan
   (Urusan Rasmi/Kursus/CRK/MC + rujukan). Jangan daftar masuk jika berada di luar untuk
   urusan tersebut — AKP akan mengesahkan melalui UBAH dan catatan.
6. **Setiap petang:** buka app → **DAFTAR KELUAR**. Semak **Takwim** (titik hijau/kuning)
   untuk memastikan hari itu lengkap.
7. **Terlupa daftar masuk/keluar atau tersalah tekan:** jangan ubah rekod sendiri berulang kali.
   Maklumkan AKP (yang akan menyemak & mengemas kini melalui UBAH dengan catatan audit),
   dan/atau guna borang **Lapor Masalah ke Dev** di bahagian bawah Portal Guru
   (kategori Masalah Daftar Masuk/Keluar), serta hantar tangkap layar melalui WhatsApp
   kepada AKP supaya tindakan pantas — dalam mod tempatan laporan Dev hanya tersimpan
   pada telefon anda sehingga diserahkan kepada Dev/AKP.
8. **Tukar telefon / clear data pelayar:** data tempatan akan hilang daripada peranti lama;
   dalam mod GAS rekod rasmi kekal dalam Google Sheets — log masuk semula dengan Gmail sama.

### Fasa seterusnya (belum dibina): lokasi & selfie kehadiran

Keputusan mudah sahaja: **check-in dari mana-mana sekarang masih boleh** dalam mod GAS
selagi log masuk dengan Gmail berdaftar — sistem belum membuktikan pengguna berada di
kawasan sekolah. Fasa seterusnya memerlukan keputusan sekolah terlebih dahulu:

1. **Lokasi (geofencing):** tetapkan titik tengah kawasan pagar + jejari (meter) dalam CMS
   (`±` dalam tetapan). PWA perlukan HTTPS + kebenaran lokasi pengguna; kecekapan GPS dalam
   bangunan/ kawasan lapang berbeza, dan lokasi peranti boleh dipalsukan dengan aplikasi —
   anggap sebagai bukti sokongan, bukan kalis-tipu mutlak. Jika GPS ditolak/gagal, sediakan
   laluan fallback (daftar ditanda “perlu semakan AKP”, bukan disekat terus).
2. **Foto/selfie harian:** pilihan antara (a) foto kehadiran ber-cap masa & koordinat
   disimpan ke Google Drive melalui backend GAS (murah, tetapi bukan pengecaman wajah),
   atau (b) padanan wajah automatik (kos, ketepatan, isu privasi/PDPA & persetujuan staf —
   perlu dasar bertulis + tempoh simpanan/padaman). Cadangan awal: mulakan dengan (a)
   foto + lokasi + masa apabila sistem lokasi stabil, dan nilai (b) kemudian.
3. **Privasi & operasi:** maklumkan warga apa yang dirakam, simpan di mana, berapa lama,
   siapa boleh lihat; uji di telefon sebenar kawasan pagar dengan pelbagai pelayar
   (Android Chrome / iPhone Safari) — iOS mengehadkan beberapa API berbanding Android.

## Deploy ke Google Sheets + Apps Script (Mod Dalam Talian)

> **Siapa pemilik akaun Google Sheets / projek `Code.gs`?** Spreadsheet dan projek
> Apps Script mesti dimiliki **akaun rasmi sekolah** yang ditetapkan oleh Pengetua
> (keutamaan: akaun sistem Google Workspace sekolah yang ditadbir sekolah, dengan 2FA
> dan pemulihan dikawal sekolah) — **bukan akaun peribadi Dev dan bukan Gmail peribadi
> Pengetua**. Pengetua ialah pemilik akaun/penyelia kelulusan; Dev diberi akses
> **Editor** pada Sheet dan projek script untuk deployment/penyelenggaraan, kemudian
> akses itu boleh disemak/ditarik selepas serahan mengikut keputusan sekolah.
> Script berjalan sebagai pemilik (“Execute as: Me”), jadi kuota dan kebenaran
> bergantung pada akaun pemilik ini. Jika sekolah belum ada Workspace, gunakan satu
> akaun Gmail rasmi sekolah yang dipegang pejabat (2FA + recovery dikawal sekolah,
> rekod dalam inventori akaun sekolah) — jangan gunakan akaun peribadi individu.

1. **Cipta Google Sheet baharu menggunakan akaun rasmi sekolah di atas.** Import `Users_SEED_130.csv`:
   *Fail → Import → Upload → “Replace spreadsheet”* **atau** cipta tab `Users`, tampal
   header CSV di baris 1, kemudian import data bermula baris 2. Isi lajur `email`
   apabila Gmail warga diketahui (atau isi kemudian dalam portal Admin → Direktori).
2. Dalam Sheet: **Extensions → Apps Script**. Padam kandungan editor, tampal keseluruhan
   `Code.gs` daripada folder ini, simpan.
3. Jalankan fungsi **`initializeDatabase`** sekali (ruang lingkup dibenarkan) — tab
   `Attendance`, `CMS_Config`, `TelemetryLogs` dicipta automatik. Tab `Users` sedia ada
   tidak akan ditimpa. Tetapkan akaun Dev anda kepada peranan `developer` dalam tab Users.
4. **Deploy → New deployment → Web app**: *Execute as:* **Me**, *Who has access:* **Anyone**
   (pengesahan pengguna dibuat sendiri oleh `verifyGoogleToken` dalam kod).
   Salin URL `/exec` — ini **URL Staff/Guru** untuk portal.
   Pilihan dua URL: dalam projek yang sama, *Deploy → Manage deployments → Add deployment*
   (Web app, tetapan sama) untuk mencipta **URL Pentadbir/AKP** kedua. Kedua-dua
   deployment berkongsi spreadsheet yang sama. URL Pentadbir hanya dikonfigurasi pada
   peranti pentadbir/Dev; URL ialah lapisan kemudahan sahaja — kawalan sebenar ialah RBAC backend.
5. **Google Cloud Console** (untuk log masuk Gmail): cipta *OAuth 2.0 Client ID* jenis
   **Web application**, tambah **Authorized JavaScript origins** host anda
   (contohnya `http://127.0.0.1:8000` untuk ujian tempatan, dan origin HTTPS hos sekolah).
   Pilihan: dalam Apps Script *Settings → Script Properties* tambah `CLIENT_ID` =
   Client ID tersebut untuk semakan `aud` token.
6. Buka portal → `[⚙ KONFIG GAS/OAUTH]` → isi Client ID + **URL Staff/Guru** (semua peranti) →
   **Simpan & Aktifkan** → refresh. Pada peranti pentadbir/Dev sahaja, isi juga
   **URL Pentadbir/AKP** jika deployment kedua dibuat (kosong = guna URL Staff/Guru yang sama).
   Staf biasa tidak perlu dan tidak sepatutnya diberi URL Pentadbir.
   Log masuk Gmail berdaftar: guru → portal Staff, admin → Admin, developer → Dev.
   Gmail luar yang tidak berdaftar disekat dan direkod DENIED dalam TelemetryLogs.
7. Tab **CMS**: sahkan waktu PTG, jana token QR, cetak poster, tampal di pintu sekolah.
8. Hoskan folder ini di HTTPS (cth. GitHub Pages / pelayan sekolah) untuk kegunaan warga.
   Salinan `api.qrserver`-style luaran **tidak** digunakan — QR dijana dalam pelayar.

> Nota keselamatan: dalam mod tempatan (tiada GAS) sesiapa sahaja boleh menukar ruang kerja
> dan memilih ID — itu memang untuk ujian/demo. Untuk kegunaan rasmi sekolah, **wajib**
> gunakan mod GAS+OAuth di atas. Jangan rekodkan kehadiran rasmi daripada mod tempatan.
> Selepas log masuk GAS yang disahkan, **gerbang peranan ruang kerja** berkuat kuasa:
> `teacher` hanya boleh membuka Portal Staff, `admin` boleh membuka Staff + Pentadbir/AKP
> (tetapi **bukan** Dev), dan `developer` sahaja boleh membuka Dev Console; butang ruang
> kerja yang tidak dibenarkan disembunyikan dan cubaan membukanya direkodkan DENIED.
> **Production lock:** apabila URL GAS dikonfigurasi pada peranti, pautan hash/tukar
> ruang kerja tanpa log masuk Gmail yang disahkan juga disekat ke skrin pengesahan
> (kotak “Akses Terus” disembunyikan) — pautan `#view-staff/#view-admin/#view-dev`
> pada hos awam seperti GitHub Pages dengan itu hanya berfungsi selepas log masuk
> mengikut peranan. Penguatkuasaan data sebenar tetap di backend `Code.gs`
> (RBAC mengikut peranan token); hash URL sahaja bukan kawalan keselamatan.

## Push ke GitHub Sekali Klik (`push.bat` + PAT classic dalam `.env`)

Berdasarkan contoh rujukan `git push one touch` dalam folder induk. Fail terlibat dalam folder ini:
`push.bat` (pelancar) · `push.js` (logik) · `.env` (token — **jangan commit/kongsi**) ·
`.env.example` (templat) · `.gitignore` (melindungi `.env` dan eksport chat bertimestamp).

**Persediaan sekali sahaja**

Repo GitHub rasmi projek ini (remote `origin` telah ditetapkan dalam repo tempatan):

```text
https://github.com/pengurusanemediamasjidkampungs-dotcom/Sistem-Kehadiran-Digital-SMK-Jugra.git
```

1. Pastikan repo di atas wujud (kosong tanpa README/commit awal jika belum ada).
2. Cipta **PAT classic**: GitHub → Settings → Developer settings → Personal access tokens →
   Tokens (classic) → Generate new token → skop **`repo`** sahaja → tetapkan tamat tempoh.
   Salin token (`ghp_…`) — paparan hilang selepas keluar halaman.
3. Pada PC anda sahaja, buka `.env` dalam folder ini dan isi **selebihnya sahaja**:
   `GITHUB_TOKEN`, `GIT_NAME`, `GIT_EMAIL`
   (`GITHUB_USER` dan `GITHUB_REPO` telah ditetapkan kepada repo di atas;
   jangan hantar token melalui WhatsApp/chat dan jangan simpan dalam repo).
4. Semak pautan hos: `GITHUB_PAGES=true` akan memaparkan URL Pages selepas push berjaya.

**Setiap kali hendak push:** double-click **`push.bat`**
(atau dari terminal: `push.bat "Mesej commit anda"`).

- Pertama kali: `git init` + commit + push dibuat automatik. Token dihantar melalui
  header `x-access-token` dan **tidak disimpan dalam `.git/config`**; output memaparkannya sebagai `***`.
- Fail `.env` dilindungi `.gitignore` dan dibuang daripada penjejakan jika pernah terjejak.
  Eksport chat OpenCode bertimestamp (`HH-MM-SS AM … .md/.json`) turut diabaikan supaya
  transkrip penuh tidak ter-push.
- Mesej commit lalai ikut format: `Kemas kini <HH:MM AM/PM>, <Hari DD Bulan YYYY>`.
- Jika remote mempunyai commit lain, skrip mencuba `pull --rebase` dahulu.

> **Privasi repo:** repo dibuat **peribadi** sesuai untuk sandaran kod. GitHub Pages
> (akaun percuma) hanya untuk repo awam — jika Pages diaktifkan, semua fail dalam repo
> (termasuk manual; quotation sengaja **tidak** disimpan dalam repo ini) boleh dimuat turun orang awam. Putuskan model
> penerbitan ini dengan pentadbiran sekolah sebelum menjadikan repo awam.
> Jika token pernah terdedah, buang/revoke token itu serta-merta di GitHub dan cipta baharu.

## Penyelesaian Masalah Pantas

| Gejala | Punca / tindakan |
|---|---|
| Butang log masuk Google tidak muncul | Belum isi `[⚙ KONFIG GAS/OAUTH]`, atau hoskan melalui `server.py`/HTTPS (bukan `file://`) |
| Toast “sync GAS gagal” | URL GAS salah/belum deploy, atau token tamat — log semula masuk; rekod kekal tempatan & ditanda belum sync (lihat Dev → Diagnostik) |
| Guru PTG ditanda Lewat luar jangkaan | Laras waktu PTG di CMS (Admin → 03) |
| Import CSV kata “baris dilangkau” | ID tidak wujud dalam 130 warga atau email tiada `@` — semak ID (`G001`…`A014`) |
| Diagnostik SW tunjuk N/A | Anda membuka `file://` — jalankan `start.bat` / `server.py` |
| Data lama sesi salah masih dalam pelayar | Senario ini selesai automatik: migrasi seed baharu mengekalkan email tempatan tetapi memulihkan nama/jawatan/sesi/PPKI daripada data induk |
| Tarikh laporan kosong | Pilih tarikh dalam Admin Monitor; tukar tarikh juga mengemas kini trend 7 hari |

## Bina Semula Selepas Excel Berubah

```bash
pip install openpyxl          # sekali sahaja, untuk membaca .xlsx
python3 build/build_final.py  # di dalam folder FINAL ini
```
Skrip mengesahkan kiraan (**116 guru = 75 PG + 41 PTG, 12 PPKI; 14 AKP**) dan akan
**gagal** jika Excel berubah bentuk — kemas kini semakan dalam skrip dengan sedar,
jangan paksa data baharu masuk tanpa menyemak.

---
SMK Jugra (BEA1066) · Jalan Sultan Abdul Samad, 42700 Banting, Selangor
Sumber data: *Senarai Nama Guru dan AKP Berakhir 3 Nov 2026*
