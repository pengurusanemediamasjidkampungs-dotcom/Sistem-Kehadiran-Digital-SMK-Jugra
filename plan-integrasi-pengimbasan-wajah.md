# Plan Integrasi Pengimbasan Wajah — e-Hadir SMK Jugra (BEA1066)

> **Status:** Perancangan sahaja — **belum dilaksanakan** dalam sistem.
> Sistem semasa berfungsi tanpa pengimbasan wajah: log masuk Gmail + Daftar Masuk/Keluar
> + Takwim + pemantauan AKP/Pentadbir.
> **Terakhir dikemas kini:** 11 Disember 2026

Dokumen ini merakamkan keputusan seni bina dan pelan berperingkat untuk menambah
bukti kehadiran berasaskan wajah (dan kemudian lokasi) pada PWA e-Hadir SMK Jugra.

---

## 1. Keputusan Platform: Cloudflare Wrangler CLI / Firebase Perlu atau Tidak?

### 1.1 Jawapan ringkas

**Tidak perlu Cloudflare Wrangler CLI atau Firebase buat masa ini.**

Arkitektur semasa sesuai untuk 130 warga:

```text
PWA telefon
    -> Hos HTTPS statik
    -> Google Apps Script (Code.gs)
    -> Google Sheets + Google Drive
    -> Log masuk Gmail / Google OAuth
```

Cloudflare Wrangler dan Firebase CLI ialah **alat deployment untuk pembangun**,
bukan keperluan pada telefon staf dan bukan sebahagian daripada `start.bat`.

### 1.2 Perbezaan kedua-duanya

| Platform | Kegunaan utama | Perlu sekarang? |
|---|---|---|
| **Cloudflare Pages** | Menghoskan fail PWA secara HTTPS | Pilihan hos yang sesuai, tetapi boleh dibuat melalui dashboard tanpa Wrangler |
| **Cloudflare Wrangler CLI** | Mengurus deployment Cloudflare Workers/Pages melalui terminal atau CI | Tidak wajib. Hanya perlu jika backend dipindahkan kepada Cloudflare Workers |
| **Cloudflare Workers + D1/R2** | Backend API, pangkalan data SQL dan storan objek pada edge | Tidak perlu selagi Google Sheets masih mencukupi |
| **Firebase Hosting** | Menghoskan PWA | Pilihan alternatif, tetapi tidak memberikan kelebihan besar untuk sistem semasa |
| **Firebase Auth/Firestore/Storage** | Login, database realtime dan storan foto | Tidak perlu kerana sistem sudah menggunakan Gmail, GAS dan Sheets |
| **Firebase CLI** | Mengurus Firebase melalui terminal | Tidak wajib untuk menggunakan hosting melalui dashboard |

### 1.3 Yang dikekalkan (keputusan semasa)

- `index.html` sebagai PWA statik
- `Code.gs` sebagai backend
- Google Sheets sebagai pangkalan data
- Google Drive untuk foto pada fasa selfie nanti
- Gmail/Google OAuth untuk pengesahan identiti

### 1.4 Hos HTTPS yang dipilih (salah satu)

Hos ini hanya menghidangkan fail PWA — ia tidak menggantikan Google Apps Script:

- GitHub Pages
- Cloudflare Pages melalui dashboard
- Netlify
- Pelayan sekolah sendiri

### 1.5 Bila Cloudflare Wrangler diperlukan?

Wrangler hanya diperlukan jika sekolah memilih untuk memindahkan backend kepada:

- Cloudflare Workers
- D1 database
- R2 object storage
- Cron/queue Cloudflare
- Deployment automatik melalui terminal/CI

Jika Cloudflare hanya digunakan untuk hos statik melalui dashboard, Wrangler tidak wajib dipasang.

### 1.6 Bila Firebase diperlukan?

Firebase hanya menjadi keperluan apabila sekolah mahu menggantikan sebahagian besar
ekosistem Google Sheets/GAS dengan:

- Firestore sebagai database utama
- Firebase Authentication
- Firebase Cloud Storage untuk foto
- Firebase Cloud Messaging untuk push notification
- Cloud Functions sebagai backend baharu

Itu bermaksud membina semula backend dan mengurus projek Firebase sekolah, termasuk
kemungkinan pelan Blaze berbayar. Ia bukan keperluan untuk menyelesaikan masalah semasa.

### 1.7 Had semasa Google Sheets yang perlu dipantau

Google Sheets dan Apps Script mencukupi untuk ±260 rekod sehari, tetapi perlu dipantau apabila:

- Ramai staf mendaftar serentak pada waktu puncak
- Konflik lock menyebabkan rekod lambat disimpan
- Laporan kompleks menjadi perlahan
- Jumlah foto selfie menjadi terlalu besar
- Sekolah memerlukan push notification atau kemas kini realtime

Sekiranya masalah ini berlaku, barulah dinilai migrasi kepada **satu sahaja** platform
baharu. Jangan gabungkan Cloudflare dan Firebase serentak kerana ia menambah kos,
akaun, keselamatan dan penyelenggaraan.

### 1.8 Kesimpulan platform

1. Hoskan PWA pada HTTPS menggunakan GitHub Pages, Cloudflare Pages atau pelayan sekolah.
2. Kekalkan GAS + Google Sheets untuk versi production pertama.
3. Jangan pasang Wrangler atau Firebase CLI sekarang.
4. Gunakan Google Drive untuk fasa foto/selfie pertama.
5. Nilai semula Cloudflare Workers/D1/R2 atau Firebase hanya selepas sistem asas
   digunakan dan had GAS/Sheets benar-benar dirasai.

Oleh itu, pelancaran production tidak bergantung pada Cloudflare Wrangler atau Firebase.

---

## 2. Pengimbasan Wajah: Sesuai atau Tidak?

Sesuai sebagai **fasa berperingkat selepas** sistem asas production stabil
(pautan HTTPS, GAS dideploy, Gmail kesemua 130 warga dipetakan, waktu PTG disahkan,
SOP pemantauan harian berjalan). Jangan jadikan pengimbasan wajah syarat untuk
pelancaran pertama.

### 2.1 Tiga tahap fungsi yang berbeza

| Pendekatan | Perlu gambar rujukan awal? | Penilaian |
|---|---|---|
| **Foto selfie semasa hadir** | Tidak wajib | Staf merakam gambar semasa daftar masuk. Admin boleh semak secara manual. Menghalang sebahagian penyalahgunaan; mudah dilaksanakan. |
| **Pengesahan wajah 1:1** | **Ya, wajib** | Sistem membandingkan selfie semasa dengan satu gambar rujukan milik akaun yang telah log masuk. **Pendekatan yang disyorkan.** |
| **Kenal pasti wajah 1:N** | Ya, semua wajah disimpan | Sistem mencari pemilik wajah dalam pangkalan 130 orang. Lebih kompleks & berisiko; tidak diperlukan kerana staf sudah log masuk Gmail. **Tidak disyorkan.** |

### 2.2 Data awal (enrollment) yang diperlukan untuk 1:1

1. Staf log masuk menggunakan Gmail sekolahnya sendiri.
2. Staf membuka fungsi **Daftar Wajah**.
3. Sistem mengambil gambar secara terus melalui kamera dengan panduan
   (wajah di tengah skrin, cahaya mencukupi, tanpa cermin mata gelap/penutup berlebihan).
4. Kualiti disemak dalam sistem: wajah dikesan, saiz mencukupi, tidak terlalu gelap/kabur.
5. Gambar rujukan / templat wajah disimpan dengan ID staf (cth. `G014_reference.jpg`).
6. Pentadbir menyemak dan meluluskan pendaftaran.
7. Pendaftaran semula dibenarkan jika penampilan berubah ketara atau gagal berulang.

Pentadbir tidak patut hanya memuat naik gambar fail sekolah sebagai rujukan — gambar
lama mungkin tidak sepadan dengan wajah semasa dan tiada bukti pemiliknya bersetuju hadir.

### 2.3 Di mana data rujukan disimpan

- **Tidak** dalam `index.html` dan **tidak** dalam `localStorage` telefon.
- Foto rujukan: folder Google Drive khas yang tidak dikongsi secara umum,
  dinamakan mengikut ID staf, akses terhad kepada pentadbir/Dev yang dilantik.
- Templat/embedding wajah (jika digunakan): tab khas dalam Google Sheets yang
  hanya boleh dibaca backend `Code.gs` — frontend staf tidak pernah membaca templat.
- Aliran semakan semasa hadir:

```text
Log masuk Gmail -> ID staf dikenal pasti
    -> kamera ambil gambar semasa (bukan galeri)
    -> sistem bandingkan dengan rujukan ID tersebut
    -> keputusan: sepadan / tidak sepadan / perlu semakan
    -> simpan masa, status, gambar dan skor keputusan bersama rekod
```

### 2.4 Isu yang wajib ditangani sebelum pelaksanaan

- **Privasi & persetujuan:** wajah/templat biometrik ialah data peribadi sensitif.
  Perlu tujuan yang dinyatakan, persetujuan staf, siapa boleh melihat gambar,
  tempoh simpanan/pelupusan, proses memadam data apabila staf bertukar/bersara,
  dan nasihat pentadbiran/PPD mengenai PDPA sebelum pendaftaran besar-besaran.
- **Ketepatan & fallback:** kegagalan padanan tidak boleh mengunci staf daripada
  merekod kehadiran. Laluan cadangan: tangkap semula dalam cahaya lebih baik →
  simpan selfie sebagai bukti → tanda rekod **Perlu Semakan Admin** → AKP sahkan.
  Faktor cahaya, tudung, cermin mata, pelitup, sudut telefon menjejaskan padanan.
- **Anti-spoofing:** gambar mesti diambil terus melalui kamera PWA (bukan muat naik
  galeri). Boleh tambah cabaran mudah (gerak kepala/kelip). Hadir fizikal di sekolah
  disokong lagi dengan geofencing GPS kemudian — GPS juga boleh dipalsukan, jadi
  anggap sebagai bukti sokongan, bukan kalis manipulasi.
- **Storan harian:** 130 staf × 2 sesi sehari menghasilkan kuota Drive yang besar.
  Perkara wajib diputuskan: saiz mampat gambar, gambar untuk masuk sahaja atau
  masuk+pulang, tempoh simpanan (cth. 90 hari kemudian dipadam), dan pemantauan kuota.

### 2.5 Teknologi padanan yang dinilai

1. **Pengecaman dalam pelayar telefon (disyorkan untuk dinilai dahulu):**
   model berjalan pada telefon (cth. TensorFlow.js / MediaPipe / ONNX —
   model wajah ringan), gambar semasa ditukar kepada embedding dan dibandingkan
   dengan templat rujukan. Kos panggilan API rendah/tiada; gambar semasa tidak
   dihantar kepada penyedia luar setiap kali. Cabaran: saiz model pertama,
   prestasi telefon berbeza, perlu ujian ketepatan di pagar sebenar.
2. **Perkhidmatan cloud pengesahan wajah:** gambar semasa + rujukan dihantar
   kepada penyedia API untuk dibandingkan. Lazimnya lebih tepat; penyelenggaraan
   diurus penyedia. Cabaran: kos panggilan, gambar dihantar kepada pihak ketiga,
   API key mesti disimpan sebagai rahsia backend (Script Properties), polisi data penyedia.

### 2.6 Pelan berperingkat yang dipersetujui

| Fasa | Kandungan | Syarat keluar (gate) |
|---|---|---|
| **Fasa 0 — Stabilkan asas** | Hos HTTPS, deploy GAS, OAuth, 130 Gmail dipetakan, waktu PTG disahkan, SOP harian AKP berjalan | Ujian log masuk 4 peranan (admin/guru/AKP/Dev) berjaya melalui PWA telefon |
| **Fasa 1 — Bukti foto** | Kamera semasa Daftar Masuk (dan diputuskan sama ada Daftar Keluar), gambar dimampatkan & disimpan ke Drive melalui `Code.gs`, pautan fail direkod bersama status/masa | Admin boleh buka & semak gambar daripada rekod; kuota Drive dipantau |
| **Fasa 2 — Pilot padanan 1:1** | Daftar wajah 10–20 sukarelawan, padanan dalam telefon, ambang skor, laluan “Perlu Semakan” | Kadar padanan berjaya/gagal/perlu-semakan diukur di pagar pagi & petang pada Android + iPhone sebenar |
| **Fasa 3 — Keputusan penuh** | Pilih: teruskan dalam-telefon, beralih spek cloud, atau kekalkan foto sahaja; kemudian rollout berjadual + dasar privasi berkuat kuasa | Keputusan pentadbiran berdasarkan data pilot dan kos |

### 2.7 Perkara yang perlu diputuskan sekolah sebelum Fasa 1 bermula

- [ ] Titik tengah kawasan pagar + jejari geofence jika digabungkan dengan lokasi
- [ ] Gambar diperlukan untuk Masuk sahaja, atau Masuk + Pulang
- [ ] Folder Drive khas, pemilik akaun dan senarai pentadbir yang boleh mengakses
- [ ] Tempoh simpanan & proses pelupusan foto/templat wajah
- [ ] Teks persetujuan staf dan laluan alternatif bagi kes khas
- [ ] Kumpulan pilot Fasa 2 dan kriteria kejayaan yang dipersetujui

---

## 3. Rujukan

- Sistem semasa: `index.html` (3 ruang kerja), `Code.gs`, `Users_SEED_130.csv`
- Panduan guna: `Manual-Pengguna-e-Hadir-SMK-Jugra.pdf` / `.html`
- Panduan deployment & SOP harian: `README.md`
- Data induk: *Senarai Nama Guru dan AKP Berakhir 3 Nov 2026* (116 Guru + 14 AKP)
