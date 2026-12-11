# Plan Integrasi Pengesanan Lokasi — e-Hadir SMK Jugra (BEA1066)

> **Status:** Perancangan sahaja — **belum dilaksanakan** dalam sistem.
> **Keputusan sesi perbincangan:** 11 Disember 2026 (pengguna memilih mod hibrid di bawah).
> **Bergantung pada:** `plan-integrasi-pengimbasan-wajah.md` (selfie pengganti GPS — **kemudian sahaja**).
> **Interim (sehingga pengimbasan wajah siap):** GPS gagal / sistem gagal berfungsi → **wajib WhatsApp/hubungi Pengetua** untuk pengesahan kehadiran (Seksyen 4.0). Bukan selfie, bukan rekod dibuat sendiri oleh staf.

Dokumen ini merakamkan keputusan reka bentuk pengesanan lokasi semasa Daftar Masuk
dan peraturan **auto punch-out** bagi staf yang terlupa Daftar Keluar.

---

## 1. Keputusan yang Dipersetujui

| Perkara | Keputusan |
|---|---|
| **Mod penguatkuasaan lokasi** | **Hibrid #1 + #3** — lalai **#1 Nasihat + tanda semakan** (rekod diterima, ditanda status lokasi untuk semakan AKP). **#3 Sekatan keras** hanya apabila pengesahan pengganti gagal/ditolak, atau apabila pentadbir mengaktifkan **Mod Ketat** dalam CMS |
| **Skop masa** | Koordinat lokasi diambil semasa **Daftar Masuk sahaja** pada fasa pertama. Daftar Keluar tidak mengambil GPS pada fasa ini |
| **GPS gagal / ketepatan rendah** | **Interim sekarang: wajib WhatsApp/hubungi Pengetua untuk sahkan kehadiran** (Seksyen 4.0) — kerana pengimbasan wajah belum diintegrasikan, selfie **tidak** digunakan sebagai ganti pada tahap ini. Selepas modul selfie siap & diuji (pelan wajah Fasa 1), selfie menjadi pengganti utama dan WhatsApp kekal untuk kes sistem gagal berfungsi |
| **Sistem gagal berfungsi / lewat merekod kerana sistem** | **Wajib WhatsApp/hubungi Pengetua** pada masa kejadian untuk pengesahan; rekod hanya dimasukkan/dibetulkan oleh pentadbir melalui UBAH dengan catatan pengesahan Pengetua. Staf tidak mengesahkan kehadiran sendiri |
| **Terlupa Daftar Keluar** | Sistem **auto tanda pulang 1 jam selepas tamat waktu sesi** dan menandakan rekod itu sebagai auto punch-out untuk semakan AKP (lihat Seksyen 5) |

> Tafsiran istilah: “#1” dan “#3” merujuk pilihan mod geofence dalam sesi perbincangan
> (1 = nasihat/tanda semakan; 3 = hard block). Gabungan kedua-duanya dipilih supaya
> staf tidak terkunci di pagar kerana GPS lemah, tetapi cubaan tanpa bukti lokasi
> dan tanpa pengesahan pengganti (WhatsApp Pengetua sekarang; selfie kemudian)
> tetap tidak diterima secara automatik.

---

## 2. Prinsip Reka Bentuk

1. **Hanya pada saat-saat punch** — koordinat diambil semasa klik Daftar Masuk sahaja.
   Tiada penjejakan berterusan, tiada `watchPosition` sepanjang hari.
2. **GPS pelayar sebahagian daripada bukti** — koordinat yang dihantar klien boleh
   dipalsukan melalui aplikasi/devtools. Sistem menganggapnya bukti sokongan bersama
   masa + status + pengesahan Pengetua melalui WhatsApp (interim) / selfie (kemudian),
   bukan bukti mutlak.
3. **Staf tidak sepatutnya terkunci kerana teknologi** — kegagalan GPS/WhatsApp/selfie
   menghasilkan status “perlu semakan”, bukan kehilangan hak merekod secara senyap.
4. **Semua keputusan ditanda dalam rekod** — AKP boleh melihat dan mengaudit sebab
   sesuatu rekod diterima/ditanda/diauto-tutup.
5. **Privasi lokasi** — koordinat hanya dipaparkan kepada pentadbir yang dibenarkan,
   hanya pada rekod punch berkenaan, dengan dasar simpanan yang dinyatakan sekolah.

---

## 3. Teknologi & Konfigurasi

### 3.1 Kaedah teknikal (PWA sedia ada, tiada platform baharu)

- **Browser Geolocation API** — `navigator.geolocation.getCurrentPosition()` diambil
  pada klik Daftar Masuk dengan `enableHighAccuracy: true` dan timeout yang ditetapkan
  (cth. 10 saat).
- Memerlukan **HTTPS** (atau `127.0.0.1` semasa ujian) dan kebenaran lokasi pengguna.
- Jarak dikira dengan formula **Haversine** antara koordinat staf dan koordinat
  titik daftar sekolah + jejari geofence.
- Backend `Code.gs` membuat semakan sanity sahaja (format koordinat sah, masa selaras);
  pengiraan jarak boleh dibuat di klien dan disemak semula di backend dengan titik
  konfigurasi dalam `CMS_Config` supaya klien tidak boleh mencipta titik sekolah sendiri.
- **Tidak memerlukan Cloudflare Wrangler atau Firebase** untuk fungsi ini
  (lihat keputusan platform dalam `plan-integrasi-pengimbasan-wajah.md`, Seksyen 1).

### 3.2 Konfigurasi CMS baharu (dicadangkan)

| Key dalam `CMS_Config` | Contoh nilai awal untuk diuji | Keterangan |
|---|---|---|
| `schoolLat` / `schoolLng` | *(perlu ukur di pagar/pejabat)* | Koordinat titik daftar utama sekolah |
| `geofenceRadiusM` | *(uji 100 / 200 / 300)* | Jejari kawasan yang dikira “dalam sekolah”; dipilih selepas ujian lapangan |
| `locationMode` | `ADVISORY` / `STRICT` | ADVISORY = #1 (lalai); STRICT = #3 untuk semua punch |
| `requireWhatsAppFallback` | `TRUE` | **Interim sekarang:** GPS gagal/sistem gagal → wajib WhatsApp Pengetua |
| `requireSelfieFallback` | `FALSE` (→ `TRUE` kemudian) | Diaktifkan hanya selepas modul selfie pelan wajah siap & diuji |
| `principalWhatsApp` | *(nombor rasmi sekolah — jangan letak nombor peribadi dalam kod)* | Nombor/akaun WhatsApp rasmi untuk pengesahan; lalai dipaparkan dalam app sebagai panduan staf |
| `locationTimeoutSec` | `10` | Had menunggu GPS sebelum jatuh ke laluan WhatsApp Pengetua (interim) / selfie (kemudian) |
| `autoPunchOutEnabled` | `TRUE` | Dayakan auto punch-out Seksyen 5 |
| `autoPunchOutAfterMinutes` | `60` | Tanda pulang automatik = tamat sesi + 60 minit |

### 3.3 Menentukan titik & jejari (kerja lapangan, bukan anggaran pejabat)

1. Pentadbir/Dev berdiri di **tempat stafecho biasa punch** (pintu pagar utama /
   pejabat pentadbiran — titik yang dipersetujui sekolah, bukan tengah padang).
2. Rekodkan koordinat dengan telefon (GPS halaman ujian khas / portal semasa mod ujian).
3. Uji di empat penjuru kawasan sekolah dan di luar pagar (jalan utama) untuk memilih
   jejari yang membezakan “di sekolah” daripada “di luar” tanpa menolak staf di bangunan.
4. Simpan titik + jejari dalam CMS; titik boleh diubah pentadbir kemudian tanpa deploy semula.

---

## 4. Aliran Daftar Masuk dengan Lokasi (Fasa 1)

### 4.0 Pengesahan Pengetua melalui WhatsApp — aturan interim (sekarang)

> Selagi sistem pengimbasan wajah **belum** diintegrasikan, **selfie tidak digunakan
> sebagai pengganti GPS**. Gantinya: staf **wajib WhatsApp/hubungi Pengetua** untuk
> mengesahkan kehadiran pada masa kejadian. Rekod hanya dimasukkan/dibetulkan oleh
> pentadbir selepas pengesahan itu — staf tidak boleh mengesahkan diri sendiri.

**Keadaan yang mencetuskan aturan ini:**

- GPS ditolak, gagal, timeout, atau ketepatan terlalu rendah semasa Daftar Masuk
- Sistem gagal berfungsi (app/GAS/rangkaian) sehingga Daftar Masuk tidak dapat direkod
- Kelewatan merekod **disebabkan kegagalan sistem** yang menyebabkan kehadiran
  perlu disahkan pentadbir (sila membezakan dengan Lewat biasa: staf yang berjaya
  punch Lewat melalui sistem tidak perlu WhatsApp semata-mata kerana status Lewat)

**Proses:**

1. Staf WhatsApp Pengetua **serta-merta pada masa kejadian** (bukan hujung hari),
   dengan templat:
   `Assalamualaikum Tuan/Puan Pengetua. Saya [Nama Penuh], ID [Gxxx], sesi [PG/PTG]. Masa cuba punch: [HH:MM AM/PM]. Lokasi saya: [pagar/pejabat/lain]. Sebab: [GPS gagal/sistem ralat — sertakan tangkap layar jika ada]. Mohon pengesahan kehadiran.`
2. Pengetua membalas mengesahkan atau tidak (tiket masa WhatsApp itu menjadi bukti sokongan).
   Hantar sahaja mesej **belum** dikira kehadiran — perlu balasan pengesahan Pengetua.
3. Pentadbir (Pengetua `G001` atau AKP/PK yang merekod bagi pihak Pengetua) memasukkan/
   membetulkan rekod melalui **UBAH** dalam Monitor, dengan catatan piawai:
   `[Disahkan Pengetua via WhatsApp <tarikh, masa> — <sebab>]`
   dan menetapkan status lokasi `DISAHKAN_PENGETUA`.
4. Jika Pengetua tidak dapat dihubungi dalam tingkap masa sekolah, rekod kekal
   **Belum Direkod / Perlu Semakan** dan AKP membuat susulan — staf tidak menanda
   kehadiran sendiri. (Pegawai ganti jika Pengetua bercuti/tiada ialah perkara yang
   perlu ditetapkan sekolah — lihat Seksyen 8.)
5. Bukti kekal ialah ringkasan dalam rekod sistem (masa pengesahan + sebab).
   Tangkap layar perbualan peribadi **tidak** dimuat naik ke Sheets/Drive;
   jika sekolah memerlukan fail bukti, ia disimpan dalam folder rasmi sekolah
   yang terhad mengikut dasar privasi sekolah.

Selepas modul selfie pelan wajah siap dan diuji, selfie menjadi pengganti utama
untuk GPS gagal; WhatsApp Pengetua dikekalkan khusus untuk kes **sistem gagal
berfungsi sepenuhnya** (apabila selfie dalam app juga tidak dapat dibuat).

```text
Staf log masuk Gmail
  -> Klik DAFTAR MASUK
  -> Sistem ambil GPS (timeout 10s, ketepatan tinggi)
       |
       ├─ GPS berjaya & ketepatan boleh diterima
       │     -> Kira jarak ke titik sekolah
       │     -> Status lokasi dilabel dalam rekod:
       │          DALAM KAWASAN              (jarak <= jejari)
       │          DALAM LINGKUP KETEPATAN    (jarak <= jejari + nilai accuracy GPS)
       │          DI LUAR KAWASAN            (jarak > jejari + accuracy)
       │     -> Mod ADVISORY (#1): rekod DITERIMA, status lokasi disimpan
       │          untuk semakan AKP. Mod STRICT (#3): DI LUAR disekat.
       │
       └─ GPS gagal / ditolak / timeout / accuracy terlalu besar
             -> INTERIM SEKARANG: WAJIB WhatsApp Pengetua (Seksyen 4.0)
                    Pengetua sahkan -> pentadbir rekodkan melalui UBAH
                    bertanda "DISAHKAN_PENGETUA" dengan catatan masa+sebab
                    Tiada pengesahan -> kekal Belum Direkod / Perlu Semakan (#3)
             -> KEMUDIAN (selepas pelan wajah siap): WAJIB SELFIE live camera
                    Selfie berjaya -> rekod DITERIMA bertanda "Perlu Semakan"
                    Selfie gagal -> WhatsApp Pengetua (laluan di atas)
```

### 4.1 Kategori status lokasi dalam rekod

| Status lokasi | Maksud | Tindakan AKP |
|---|---|---|
| `DALAM_KAWASAN` | Koordinat dalam jejari (atau dalam lingkup ketepatan berhampiran sempadan) | Tiada tindakan |
| `DI_LUAR_KAWASAN` | Jarak jelas melebihi jejari + accuracy | Semak: staf di program luar? terlupa? data lokasi salah? Sahkan melalui catatan |
| `DISAHKAN_PENGETUA` | **Interim sekarang:** GPS/sistem gagal, kehadiran disahkan Pengetua melalui WhatsApp | Catatan rekod mengandungi masa pengesahan + sebab; pentadbir yang merekodkan melalui UBAH |
| `SELFI_PENGGANTI` | GPS gagal tetapi selfie diambil (**hanya selepas modul wajah siap**) | Semak selfie dalam Drive; sahkan jika wajah/orang betul |
| `TIDAK_DISAHKAN` | GPS gagal dan belum ada pengesahan Pengetua/selfie (kekal Belum Direkod atau override pentadbir) | Semak manual; sahkan dengan catatan |

### 4.2 Data yang ditambah pada setiap rekod Daftar Masuk

Cadangan lajur baharu pada tab `Attendance` (diselaraskan dalam `Code.gs` dan eksport):

```text
checkInLat, checkInLng, checkInAccuracyM, distanceM, locationStatus,
confirmedBy, confirmationChannel, confirmTime       (interim: PENGETUA / WHATSAPP)
selfieFileId                                          (kemudian, selepas pelan wajah)
```

Rekod tempatan (`localStorage`) menyimpan medan yang sama supaya mod tempatan dan
mod GAS mempunyai bentuk data yang sama. Koordinat disimpan sebagai angka (bukan
teks paparan) supaya jarak boleh dikira semula jika titik/jejari sekolah berubah.

### 4.3 Perkara yang tidak diambil pada fasa ini

- Tiada GPS semasa Daftar Keluar (diputuskan dalam perbincangan; boleh ditambah kemudian)
- Tiada penjejakan berterusan sepanjang hari
- Tiada pengiraan jarak di klien sebagai satu-satunya kebenaran (backend semak konfigurasi)
- Selfie **tidak** diperlukan pada peringkat interim — penggantinya ialah pengesahan WhatsApp Pengetua (4.0)

---

## 5. Auto Punch-Out (terlupa Daftar Keluar)

### 5.1 Peraturan yang dipersetujui

> Jika staf telah Daftar Masuk tetapi **terlupa Daftar Keluar**, sistem akan
> **auto tanda pulang 1 jam selepas tamat waktu sesi persekolahan** bagi sesi staf itu.

| Sesi staf | Tamat sesi (CMS) | Auto punch-out (+60 minit) |
|---|---|---|
| PG / PPKI / AKP | Pulang PG — kini **02:30 PM** | **03:30 PM** |
| PTG | Pulang PTG — kini lalai **06:30 PM** *(sahkan waktu rasmi)* | **07:30 PM** |

Masa auto ini **pasti sama setiap hari** bagi sesi yang sama. Itu disengajakan:
tanda tangan “masa keluar sama setiap hari” ialah isyarat sistem bahawa staf itu
**tidak punch-out**, dan AKP perlu membuat susulan — auto punch-out bukan bukti
staf benar-benar pulang pada masa itu.

### 5.2 Ciri-ciri auto punch-out

1. Hanya untuk rekod **Hadir/Lewat yang mempunyai Daftar Masuk** dan tiada Daftar Keluar.
   Rekod status khas (Urusan/Kursus/CRK/MC/Cuti Bersebab) tidak disentuh.
2. Masa keluar auto disimpan sebagai `HH:mm` biasa (cth. `15:30`) supaya formula/
   laporan kekal mudah, tetapi rekod ditanda jelas:
   - Catatan ditambah: `[Auto punch-out 03:30 PM — tiada Daftar Keluar direkod]`
   - Bendera data: `autoCheckout = true` (tempatan) / medan penanda dalam `remark` (Sheets)
   - Telemetri direkodkan: kategori `SYSTEM`, peristiwa `AUTO_PUNCH_OUT`, hasil `SUCCESS`
3. Staf yang masih bertugas melebihi masa auto (cth. program petang) mesti Daftar
   Keluar sebelum masa auto, atau meminta AKP membetulkan selepas itu dengan catatan.
   Pembetulan masa auto hanya oleh pentadbir melalui UBAH — jejak asal dikekalkan dalam catatan.
4. Jika Daftar Masuk dibuat **selepas** masa auto sesi itu (cth. hadir program malam),
   auto punch-out hari yang sama **tidak** terpakai; rekod itu perlu ditutup manual/AKP.
5. Tiada auto punch-out menjadikan staf “hadir” — rekod tanpa Daftar Masuk kekal
   **Belum Direkod** sehingga AKP mengklasifikasikannya (SOP susulan harian).

### 5.3 Bagaimana auto punch-out dilaksanakan

| Mod | Mekanisme |
|---|---|
| **Tempatan (ujian)** | Fungsi pendamaian (*reconcile*) dijalankan apabila app dibuka: mana-mana rekod hari ini/terdahulu yang melepasi masa auto dan masih tiada check-out akan ditutup serta-merta dengan tanda auto. Berfungsi walaupun app ditutup semalaman kerana ia berjalan pada pembukaan seterusnya. |
| **GAS (rasmi)** | **Time-driven trigger** dalam Apps Script (`autoPunchOutJob`) yang dijadualkan berkala, mengimbas rekod hari berkenaan: menutup rekod melepasi masa auto, merekod telemetri `AUTO_PUNCH_OUT`. Pendamaian pantas juga dijalankan semasa `FETCH_WORKSPACE_DATA` sebagai jaring keselamatan. Trigger mesti dipasang sekali oleh Dev dalam editor Apps Script (pencetus berasaskan masa), bukan bergantung pada telefon staf yang dibuka. |

> Nota penting: pelayar/PWA yang ditutup tidak boleh “menunggu” dan menandakan sesuatu
> pada masa auto. Sebab itu mod rasmi memerlukan trigger masa backend; mod tempatan
> hanya boleh mendamaikan semasa app dibuka semula.

### 5.4 Paparan kepada staf & AKP

- **Portal Staff:** selepas Daftar Masuk, terminal memaparkan peringatan:
  “Anda akan auto punch-out pada **03:30 PM** jika terlupa Daftar Keluar — sila punch-out sebelum itu.”
- **Monitor AKP:** rekod auto ditanda dalam catatan/status; jumlah auto punch-out
  boleh dipaparkan dalam pecahan/dashboard Dev (Section AKP/Pentadbir) supaya pola
  berulang bagi individu dapat disusuli dengan kaunseling, bukan hukuman automatik.
- **Eksport CSV:** masa keluar auto kekal dalam lajur Keluar; catatan membezakan
  auto daripada punch manual.

---

## 6. Fasa Pelaksanaan yang Dicadangkan

| Fasa | Kandungan | Gate untuk ke fasa seterusnya |
|---|---|---|
| **L0 — Auto punch-out dahulu** | Peraturan Seksyen 5 dalam mod tempatan + trigger GAS; tanda auto dalam rekod/telemetri; peringatan pada terminal staff | Rekod terlupa keluar dari semalam ditutup dengan tanda auto yang betul; rekod khas tidak disentuh |
| **L1 — Tetapkan titik & jejari** | Ukur koordinat pagar/pejabat, uji penjuru kampus dan luar pagar, tetapkan `schoolLat/Lng` + `geofenceRadiusM` dalam CMS | Keputusan jejari bertulis daripada ujian lapangan (bukan anggaran) |
| **L2 — Rakam lokasi mod bayangan** | GPS semasa Daftar Masuk; status lokasi dikira & disimpan; mod ADVISORY #1 sahaja (tiada sekatan); dashboard AKP menunjukkan agihan status lokasi | ≥ seminggu data di pagar sebenar: kadar “Di Luar” palsu dan accuracy GPS direkodkan |
| **L3a — WhatsApp Pengetua (interim, boleh dahulu)** | SOP 4.0 berkuat kuasa (templat mesej, nombor rasmi, status `DISAHKAN_PENGETUA`, catatan piawai UBAH) — **tidak bergantung pada modul wajah** | Staf yang GPS/sistem gagal berjaya disahkan Pengetua dan direkodkan pentadbir dengan jejak audit yang betul |
| **L3b — Selfie pengganti + mod ketat** | Selepas pelan wajah Fasa 1 siap: selfie apabila GPS gagal; aktifkan pilihan Mod Ketat #3 dalam CMS untuk tarikh/peristiwa tertentu. WhatsApp Pengetua dikekalkan untuk sistem gagal berfungsi sepenuhnya | Selfie berjaya di Android + iPhone; laluan WhatsApp masih berfungsi jika selfie gagal |
| **L4 — Penilaian & putuskan** | Kajian semula kadar status lokasi/auto punch-out; putuskan sama ada GPS perlu juga untuk Daftar Keluar | Pentadbiran putuskan polisi muktamad berdasarkan data L2–L3 |

> L0 (auto punch-out) tidak bergantung pada GPS/selfie dan boleh dilaksanakan awal
> selepas pentadbir bersetuju — ia berasingan daripada pelan pengimbasan wajah.

## 7. Ujian yang Perlu Diluluskan

- [ ] GPS di pagar utama, pejabat, bangunan jauh dan di luar pagar (jalan) — status lokasi betul
- [ ] Kebenaran lokasi ditolak (interim) → staf WhatsApp Pengetua dengan templat 4.0 → Pengetua sahkan → pentadbir merekod melalui UBAH dengan catatan `[Disahkan Pengetua via WhatsApp …]`; **selfie tidak diminta pada peringkat ini**
- [ ] Sistem gagal berfungsi semasa punch → laluan WhatsApp Pengetua yang sama; mesej sahaja tanpa balasan pengesahan tidak dikira hadir
- [ ] (Kemudian, selepas pelan wajah) GPS ditolak → aliran selfie; selfie gagal → WhatsApp Pengetua → hard-block jika kedua-duanya gagal
- [ ] Accuracy GPS rendah (≤20m) dan tinggi (>150m) kedua-duanya dilabel dengan betul
- [ ] Mod STRICT CMS menyekat “Di Luar” dan membenarkan “Dalam Kawasan”
- [ ] Terlupa Daftar Keluar: auto pada tamat sesi + 60 minit untuk PG dan PTG; tanda auto kelihatan dalam Monitor, CSV dan telemetri
- [ ] Rekod status khas tidak diubah oleh auto punch-out
- [ ] Staf yang Daftar Masuk selepas masa auto tidak ditutup secara songsang
- [ ] Android Chrome dan iPhone Safari (HTTPS): kebenaran lokasi, timeout dan paparan jarak berfungsi

## 8. Perkara yang Masih Perlu Diputuskan Sekolah

- [ ] Koordinat tepat titik daftar sekolah dan jejari yang dipilih selepas ujian lapangan
- [ ] Kriteria Mod Ketat #3 diaktifkan (tarikh peperiksaan/audit tertentu sahaja, atau kekal ADVISORY)
- [ ] Waktu rasmi tamat sesi PTG (mempengaruhi masa auto punch-out PTG)
- [ ] Nombor WhatsApp rasmi sekolah untuk pengesahan + pegawai ganti jika Pengetua bercuti/tiada, serta had masa maklum-balas yang munasabah
- [ ] Tempoh simpanan koordinat lokasi dan siapa boleh melihatnya (selaras dasar privasi selfie/wajah)
- [ ] Sama ada Daftar Keluar akan ditambah GPS pada fasa kemudian

## 9. Rujukan

- Keputusan platform (Cloudflare/Firebase): `plan-integrasi-pengimbasan-wajah.md` Seksyen 1
- Selfie/pengimbasan wajah: `plan-integrasi-pengimbasan-wajah.md` Seksyen 2
- SOP harian & klasifikasi status: `README.md` + `Manual-Pengguna-e-Hadir-SMK-Jugra.pdf`
